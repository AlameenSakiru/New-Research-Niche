#!/usr/bin/env python3
"""Look up public YouTube channel facts (age, subs, views, recent uploads).

Reads only pages YouTube's robots.txt leaves open (channel pages and hashtag
pages). It refuses /results and /youtubei/, waits between requests, caches
every page for a day, and stops for an hour if YouTube shows a bot check.

  python3 tools/yt_lookup.py channel @SleeplessHistorian [@another ...]
  python3 tools/yt_lookup.py videos  @SleeplessHistorian [--tab videos|shorts|streams]
  python3 tools/yt_lookup.py hashtag sleephistory
Add --json for machine-readable output.
"""
import argparse, datetime as dt, fcntl, gzip, hashlib, json, os, re, signal, sys, time
import urllib.error, urllib.parse, urllib.request

CACHE = os.environ.get("YT_CACHE", os.path.expanduser("~/.cache/yt_lookup"))
MIN_GAP = float(os.environ.get("YT_GAP", "1.6"))      # seconds between requests, shared by all processes
CACHE_TTL = 24 * 3600
COOLDOWN = 3600
UA = "Mozilla/5.0 (compatible; niche-research/0.1)"
DISALLOWED = ("/api/", "/results", "/youtubei/", "/comment", "/feeds/videos.xml", "/get_video",
              "/live_chat", "/login", "/signup", "/watch_ajax", "/watch_fragments_ajax")
os.makedirs(CACHE, exist_ok=True)
STOP = os.path.join(CACHE, "STOP")


class Blocked(Exception):
    pass


def fetch(path):
    if path.startswith(DISALLOWED):
        raise ValueError(f"robots.txt disallows {path}")
    sep = "&" if "?" in path else "?"
    url = "https://www.youtube.com" + path + sep + "hl=en&gl=US"
    f = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + ".json.gz")
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < CACHE_TTL:
        return json.load(gzip.open(f, "rt", encoding="utf8"))
    if os.path.exists(STOP) and time.time() - os.path.getmtime(STOP) < COOLDOWN:
        raise Blocked("YouTube asked this machine to stop; cooling down for an hour")
    with open(os.path.join(CACHE, "lock"), "a+") as lk:        # one request at a time, spaced out
        fcntl.flock(lk, fcntl.LOCK_EX)
        lk.seek(0)
        last = float(lk.read().strip() or 0)
        time.sleep(max(0, MIN_GAP - (time.time() - last)))
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
                                                       "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=40) as r:
                body = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                final = r.geturl()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (403, 429):
                open(STOP, "w").close()
                raise Blocked(f"HTTP {e.code}")
            raise
        except urllib.error.URLError as e:                      # redirect to the google.com bot check
            open(STOP, "w").close()
            raise Blocked(str(e))
        finally:
            lk.seek(0); lk.truncate(); lk.write(str(time.time()))
    if "youtube.com" not in urllib.parse.urlparse(final).netloc:
        open(STOP, "w").close()
        raise Blocked("redirected to " + final)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", body.decode("utf8", "replace"), re.S)
    d = json.loads(m.group(1)) if m else None
    if d:
        with gzip.open(f, "wt", encoding="utf8") as g:
            json.dump(d, g)
    return d


def find(o, key, out=None):
    out = [] if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                out.append(v)
            find(v, key, out)
    elif isinstance(o, list):
        for x in o:
            find(x, key, out)
    return out


def num(s):
    if not s:
        return None
    s = s.replace(",", "").strip()
    if s.lower().startswith("no "):
        return 0
    m = re.search(r"([\d.]+)\s*([KMB]?)", s, re.I)
    return int(float(m.group(1)) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2).upper()]) if m else None


def age_days(s):
    m = re.search(r"(\d+)\s*(second|minute|hour|day|week|month|year|min|sec|mo|s|h|d|w|m|y)", s or "", re.I)
    if not m:
        return None
    k = m.group(2).lower()
    per = {"second": 1 / 86400, "sec": 1 / 86400, "s": 1 / 86400, "minute": 1 / 1440, "min": 1 / 1440, "m": 1 / 1440,
           "hour": 1 / 24, "h": 1 / 24, "day": 1, "d": 1, "week": 7, "w": 7, "month": 30.4, "mo": 30.4,
           "year": 365, "y": 365}[k]
    return round(int(m.group(1)) * per, 2)


def secs(s):
    if not s or not re.fullmatch(r"[\d:]+", s):
        return None
    t = 0
    for p in s.split(":"):
        t = t * 60 + int(p)
    return t


def base(ch):
    ch = ch.strip().replace("https://www.youtube.com/", "").replace("http://www.youtube.com/", "").strip("/")
    if ch.startswith("channel/"):
        ch = ch[8:]
    if re.fullmatch(r"UC[\w-]{22}", ch):
        return "/channel/" + ch
    return "/" + urllib.parse.quote(ch if ch.startswith("@") else "@" + ch, safe="@/")


def channel(ch):
    d = fetch(base(ch) + "/about")
    if not d:
        return {"query": ch, "error": "not found"}
    ab = (find(d, "aboutChannelViewModel") or [{}])[0]
    md = (find(d, "channelMetadataRenderer") or [{}])[0]
    joined = re.sub(r"^Joined\s+", "", (ab.get("joinedDateText") or {}).get("content", "")) or None
    age = None
    if joined:
        try:
            age = (dt.date.today() - dt.datetime.strptime(joined, "%b %d, %Y").date()).days
        except ValueError:
            pass
    subs, views, vids = num(ab.get("subscriberCountText")), num(ab.get("viewCountText")), num(ab.get("videoCountText"))
    return {"query": ch, "title": md.get("title"), "handle": (ab.get("displayCanonicalChannelUrl") or "").split("/")[-1],
            "id": ab.get("channelId") or md.get("externalId"), "joined": joined, "age_days": age, "subs": subs,
            "views": views, "videos": vids, "country": ab.get("country"),
            "views_per_sub": round(views / subs, 1) if views and subs else None,
            "subs_per_day": round(subs / age, 1) if subs and age else None,
            "description": (ab.get("description") or md.get("description") or "")[:400]}


def videos(ch, tab="videos"):
    d = fetch(f"{base(ch)}/{tab}")
    if not d:
        return []
    out = []
    if tab == "shorts":
        for s in find(d, "shortsLockupViewModel"):
            t = s.get("overlayMetadata", {})
            vid = (find(s, "videoId") or [None])[0]
            out.append({"id": vid, "title": t.get("primaryText", {}).get("content"),
                        "views": num(t.get("secondaryText", {}).get("content")), "age_days": None, "secs": None})
        return out
    for v in find(d, "lockupViewModel"):
        if "VIDEO" not in v.get("contentType", "VIDEO"):
            continue
        lm = v.get("metadata", {}).get("lockupMetadataViewModel", {})
        views = age = None
        for p in find(lm.get("metadata", {}), "metadataParts"):
            for q in p:
                txt = (q.get("text") or {}).get("content", "")
                lab = q.get("accessibilityLabel") or txt
                if "view" in lab.lower() or "watching" in lab.lower():
                    views = num(txt)
                elif "ago" in lab.lower():
                    age = age_days(lab)
        ln = next((b.get("text") for b in find(v, "thumbnailBadgeViewModel") if secs(b.get("text"))), None)
        out.append({"id": v.get("contentId"), "title": lm.get("title", {}).get("content"), "views": views,
                    "age_days": age, "secs": secs(ln)})
    return out


def hashtag(tag):
    d = fetch("/hashtag/" + urllib.parse.quote(tag.lstrip("#").lower().replace(" ", "")))
    if not d:
        return []
    out = []
    for r in find(d, "videoRenderer"):
        own = (r.get("ownerText") or {}).get("runs", [{}])[0]
        out.append({"id": r.get("videoId"), "title": "".join(x["text"] for x in r.get("title", {}).get("runs", [])),
                    "views": num((r.get("viewCountText") or {}).get("simpleText")),
                    "age_days": age_days((r.get("publishedTimeText") or {}).get("simpleText")),
                    "secs": secs((r.get("lengthText") or {}).get("simpleText")),
                    "channel": own.get("text"), "channel_id": (find(own, "browseId") or [None])[0]})
    return out


def show(rows):
    for r in rows:
        ln = f"{r['secs'] // 3600}:{r['secs'] % 3600 // 60:02d}:{r['secs'] % 60:02d}" if r.get("secs") else "-"
        print(f"{r['views'] if r['views'] is not None else '?':>10} views | {r['age_days'] if r['age_days'] is not None else '?':>6}d ago | "
              f"{ln:>8} | {(r['title'] or '')[:95]}" + (f" | {r['channel']} {r['channel_id']}" if r.get("channel") else ""))


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["channel", "videos", "hashtag"])
    ap.add_argument("what", nargs="+")
    ap.add_argument("--tab", default="videos", choices=["videos", "shorts", "streams"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        for w in a.what:
            if a.cmd == "channel":
                c = channel(w)
                if a.json:
                    print(json.dumps(c, ensure_ascii=False))
                elif c.get("error"):
                    print(f"{w}: {c['error']}")
                else:
                    print(f"{c['title']} ({c['handle']}, {c['id']}) | joined {c['joined']} ({c['age_days']} days ago) | "
                          f"{c['subs']} subs | {c['views']} views | {c['videos']} videos | {c['country']} | "
                          f"{c['subs_per_day']} subs/day | {c['views_per_sub']} views per sub")
            else:
                rows = videos(w, a.tab) if a.cmd == "videos" else hashtag(w)
                if a.json:
                    print(json.dumps(rows, ensure_ascii=False))
                else:
                    print(f"== {w} ({len(rows)})"); show(rows)
    except Blocked as e:
        sys.exit(f"STOPPED: {e}")
