#!/usr/bin/env python3
"""Turn the script into spoken lines with Google's Gemini text-to-speech.
  python3 show/voices.py "videos/video 1" plan           who says what, and what is still missing (does not call Google)
  python3 show/voices.py "videos/video 1" record [WHO,WHO]   record every missing line (or only these characters')
  python3 show/voices.py "videos/video 1" check [ids]    a second AI writes down what it hears, compared with the script
The acting notes are in voices/acting.json: one entry is one recording, and the free allowance is 10 recordings a day for each model.
For a new take of a line, delete voices/<number>.flac (and the whole recording in raw/) and record again.
The key is never stored here: the workspace adds it to the request by itself."""
import base64, concurrent.futures as cf, io, json, os, random, re, subprocess, sys, time, urllib.error, urllib.request, wave
import numpy as np

API = "https://generativelanguage.googleapis.com/v1beta/"
MODEL = "gemini-2.5-flash-preview-tts"      # "Version B" of the voice test: the one that was chosen. Google plans to switch it off on 30 January 2027
EARS = ["gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]
SR = 24000
# voice: one of Google's ready-made voices. shift: semitones up or down afterwards, to make it more cartoon-like
CAST = {
 "D.C.": ("Schedar", 0, "a tired, bored middle-aged sports teacher. Flat, dry and slow. Deadpan. Never surprised, never excited"),
 "RHODE ISLAND": ("Leda", 3, "a very small, shy, hopeful cartoon hero. Soft and sincere, a little out of breath. Never whiny"),
 "TEXAS": ("Algenib", -2, "a big, loud, proud cartoon cowboy with a slow Texas drawl. Deep chest voice, very sure of himself"),
 "CALIFORNIA": ("Zubenelgenubi", 0, "a relaxed, super cool Californian surfer and movie star. Unbothered, slightly bored, smooth"),
 "ALASKA": ("Charon", -5, "a gigantic gentle giant. Very deep, slow and polite"),
 "FLORIDA": ("Fenrir", 2, "a wild, overexcited daredevil. Loud, fast and thrilled by danger"),
 "MASSACHUSETTS": ("Puck", 0, "a loud, fast-talking sports fan with a strong Boston accent"),
 "PENNSYLVANIA": ("Sadaltager", 1, "a smug know-it-all professor who loves correcting people"),
 "NEW YORK": ("Orus", 0, "an impatient New Yorker with a strong New York accent, walking fast"),
 "WYOMING": ("Achernar", 1, "a very quiet, polite person who is used to being ignored"),
 "DELAWARE": ("Laomedeia", 3, "a tiny, very proud person who loves being first"),
 "IOWA": ("Achird", 0, "a cheerful Midwestern farmer with a sudden bright idea"),
 "NEBRASKA": ("Iapetus", -2, "a serious farmer whose life's dream is finally coming true"),
 "HAWAII": ("Umbriel", 0, "a sleepy, completely calm person lying on a beach"),
 "OHIO": ("Sadachbia", 1, "a cheerful person telling his favourite riddle"),
 "NORTH DAKOTA": ("Alnilam", 0, "a confident, marching, slightly clueless man"),
}
CROWD = [("Puck", 2), ("Fenrir", -2), ("Kore", 1)]
CROWD_STYLE = "one excited person in a cheering cartoon crowd, shouting"
used = {}


class Today(Exception):
    pass


def lines(folder):
    t = open(os.path.join(folder, "step 2 - script.md"), encoding="utf8").read()
    t = t[t.index("## 1."):t.index("## Checked")]
    out = []
    for who, s in re.findall(r"^\*\*([A-Z. ]+):\*\* (.+)$", t, re.M):
        how = re.match(r"\*\((.*?)\)\* ?", s)
        out.append({"id": len(out) + 1, "who": who, "how": how[1] if how else "", "text": re.sub(r"\*\(.*?\)\* ?", "", s)})
    return out


def takes(folder, L):
    """the acting notes, joined to the script lines they belong to"""
    out = []
    for t in json.load(open(os.path.join(folder, "voices", "acting.json"), encoding="utf8")):
        x = []
        for start, note, say, beat in ([*l, "", "", 0][:4] if len(l) > 3 else [*l, "", ""][:3] + [0] for l in t["lines"]):
            same = [l for l in L if l["who"] == t["who"] and l["text"].startswith(start)]
            assert same and len({l["text"] for l in same}) == 1, (t["who"], start, [l["text"] for l in same])
            x.append({"ids": [l["id"] for l in same], "text": same[0]["text"], "note": note, "say": say or same[0]["text"], "beat": beat})
        out.append({"who": t["who"], "how": t["how"], "model": t.get("model", MODEL), "cuts": t.get("cuts", {}), "x": x})
    seen = [i for t in out for l in t["x"] for i in l["ids"]]
    miss = [f'{l["id"]} {l["who"]}: {l["text"]}' for l in L if l["id"] not in seen]
    assert not miss and len(seen) == len(set(seen)), ("no acting note for", miss, "twice", [i for i in seen if seen.count(i) > 1])
    return out


def call(path, body=None, stop=0):
    for k in range(6):
        try:
            q = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(q, timeout=240) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            s = e.read().decode("utf8", "replace")
            if e.code == 429:
                if "PerDay" in s:
                    raise Today(" ".join(re.findall(r'"quota(?:Id|Value)": "([^"]+)"', s)) or s[:300])
                w = float((re.search(r"retry in ([\d.]+)s", s) or [0, 15])[1]) + random.random() * 2
                if stop and time.time() + w > stop:
                    raise TimeoutError("minute limit")
                time.sleep(w)
            elif e.code in (500, 502, 503):
                time.sleep(1.5 * (k + 1))
            else:
                raise RuntimeError(f"Google answered {e.code}: {s[:400]}")
    raise RuntimeError("no answer after six tries")


def speak(model, voice, style, how, x, stop=0):
    """one recording that holds every line in x, with a pause after each"""
    if model.startswith("gemini-3.8"):          # directions go in their own field; the text is read word for word
        parts = [{"text": l["say"] + (" <long pause>" if i < len(x) - 1 else ""), "speechMetadata": {"style": f"{l['note'] or how}, {style}"[:300]}} for i, l in enumerate(x)]
    elif model.startswith("gemini-3.1") and any(l["note"] for l in x):   # directions go in square brackets
        parts = [{"text": f"Read aloud as {style}. Square brackets hold acting directions and pauses, never read them out.\n\n" + "\n[long pause] [long pause]\n".join(f"[{l['note'] or how}] {l['say']}" for l in x)}]
    else:                                       # the voices that were chosen: one mood for the whole recording
        parts = [{"text": f"Read aloud as {style}{', ' + how if how else ''}: " + " [pause for two seconds] ".join(l["say"] for l in x)}]
    b = {"contents": [{"role": "user", "parts": parts}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for _ in range(2):
        used[model] = used.get(model, 0) + 1; d = call(f"models/{model}:generateContent", b, stop); c = (d.get("candidates") or [{}])[0]
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p:
                raw = base64.b64decode(p["inlineData"]["data"]); raw = raw[44:] if raw[:4] == b"RIFF" else raw
                return np.frombuffer(raw[:len(raw) // 2 * 2], "<i2").astype(np.float32) / 32768
    raise RuntimeError(f"no sound came back ({c.get('finishReason') or d.get('promptFeedback')})")


def trim(x, pad=.04):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); k = np.where(e > max(.004, e.max() * .03))[0]
    if not len(k):
        return x
    p = int(pad * SR); return x[max(0, k[0] - p):k[-1] + p]


def split(x, say):
    """cut one recording into its lines: long silences are good places, and each piece should last about as long as its words need"""
    n = len(say)
    if n == 1:
        return [trim(x)]
    e = np.convolve(np.abs(x), np.ones(720) / 720, "same"); quiet = e < max(.004, e.max() * .025); runs = []; a = None
    for i in range(0, len(x), 120):
        if quiet[i] and a is None: a = i
        if not quiet[i] and a is not None:
            if i - a > SR * .22 and a > SR * .05: runs.append((a, i))
            a = None
    talk = np.cumsum(~quiet) / SR; K = len(runs)
    if K < n - 1:
        return None
    size = np.array([max(3, len(re.sub(r"[^a-z]", "", s.lower()))) + 3 for s in say], float); size *= talk[-1] / size.sum()
    at = [0] + [(a + b) // 2 for a, b in runs] + [len(x) - 1]; gap = [0] + [min((b - a) / SR, 2.5) for a, b in runs] + [0]
    cost = lambda i, j, l: np.log(max(talk[at[j]] - talk[at[i]], .05) / size[l]) ** 2
    best = {(0, 0): (0, [])}                    # (cut number, lines done) -> (cost so far, cuts)
    for l in range(n):
        for j in range(l + 1, K + 2):
            if (j == K + 1) != (l == n - 1): continue
            c = [(best[i, l][0] + cost(i, j, l) - .9 * gap[j], best[i, l][1] + [j]) for i in range(l, j) if (i, l) in best]
            if c: best[j, l + 1] = min(c, key=lambda q: q[0])
    cut = [0] + [at[j] for j in best[K + 1, n][1]]
    return [trim(x[a:b]) for a, b in zip(cut, cut[1:])]


def save(x, path, shift=0):
    f = f"asetrate={SR}*{2 ** (shift / 12):.5f},aresample=48000,atempo={2 ** (-shift / 12):.5f}," if shift else "aresample=48000,"
    x = x / (np.abs(x).max() + 1e-6) * .9
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f + "highpass=f=70", path], input=x.astype(np.float32).tobytes(), check=True)


def load(path, sr=48000):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)


def words(x, n):
    """the n loud parts of a clip that holds n separate words"""
    y = split(np.asarray(x[::2]), ["word"] * n)          # 48000 -> 24000
    return [load_from(z) for z in y] if y else None


def load_from(z):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "48000", "-f", "f32le", "-"], input=np.asarray(z, np.float32).tobytes(), capture_output=True).stdout, np.float32)


def crowd(files, path, seed, beat=0, n=1):
    """a few voices, copied with small changes in height and timing, sound like fifty. With a beat, every word lands together"""
    r = random.Random(seed); V = [words(load(f), n) if beat else [load(f)] for f in files]; V = [v for v in V if v]; y = np.zeros(int(48000 * (beat * n + 4)), np.float32)
    for w in range(len(V[0])):
        long = int(np.median([len(v[w]) for v in V])); at = int(beat * w * 48000); loud = 1 if not beat else .8 + .2 * w / max(1, n - 1)
        for k in range(15):
            x = V[k % len(V)][w]; tone = 2 ** (r.uniform(-3, 3) / 12); fit = np.clip(len(x) / long, .7, 1.4) * r.uniform(.97, 1.03)
            z = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-af", f"asetrate=48000*{tone:.4f},aresample=48000,atempo={max(.5, fit / tone):.4f}", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True).stdout, np.float32)
            z = z / (np.sqrt((z ** 2).mean()) + 1e-6) * .12; d = at + int(r.uniform(0, (.03 if beat else .07) if k else 0) * 48000); y[d:d + len(z)] += z[:len(y) - d] * loud * (.9 if k < 3 else .55)
    k = np.where(np.abs(y) > .01)[0]; y = np.tanh(y[:k[-1] + 2400] / (np.abs(y).max() + 1e-6) * 1.6) * .9
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-af", "aecho=0.9:0.5:38|61:0.22|0.14,alimiter=limit=0.92", path], input=y.astype(np.float32).tobytes(), check=True)


def record(folder, who=None, seconds=int(os.environ.get("PATIENCE", 50))):
    L = lines(folder); T = takes(folder, L); out = os.path.join(folder, "voices"); raw = os.path.join(os.environ.get("RAW", out), "raw"); os.makedirs(raw, exist_ok=True)
    stop = time.time() + seconds; jobs = []; full = {}; have = lambda l: all(os.path.exists(f"{out}/{i}.flac") for i in l["ids"])
    for t in T:
        if (who and t["who"] not in who.split(",")) or all(map(have, t["x"])): continue
        jobs += [(t, v, sh) for v, sh in CROWD if not all(os.path.exists(f"{raw}/{l['ids'][0]}-{v}.flac") for l in t["x"])] if t["who"] == "EVERYONE" else [(t, *CAST[t["who"]][:2])]

    def one(job):
        t, v, sh = job; every = t["who"] == "EVERYONE"; x = t["x"] if every else [l for l in t["x"] if not have(l)]; say = [l["say"] for l in x]
        if t["model"] in full or time.time() > stop: return None
        try:
            whole = f"{raw}/{t['who'].lower().replace(' ', '-')}-{v}-{x[0]['ids'][0]}.flac"       # a saved recording is cut again, not asked for again
            if not os.path.exists(whole): save(speak(t["model"], v, CROWD_STYLE if every else CAST[t["who"]][2], t["how"], x, stop), whole)
            y = load(whole, SR); y = [trim(y[int(max(0, a - .03) * SR):int((b + .06) * SR)]) for a, b in t["cuts"][v]] if v in t["cuts"] else split(y, say)
            if y is None: return f"{t['who']:13} PROBLEM fewer pauses than lines; the whole recording is in raw/"
            for l, a in zip(x, y):
                if every: save(a, f"{raw}/{l['ids'][0]}-{v}.flac", sh)
                else:
                    for i in l["ids"]: save(a, f"{out}/{i}.flac", sh)
            return f"{t['who']:13} {' | '.join(f'{len(a) / SR:.1f}s ' + l['text'][:24] for l, a in zip(x, y))}"
        except Today as e: full[t["model"]] = str(e); return None
        except TimeoutError: return None
        except RuntimeError as e: return f"{t['who']:13} PROBLEM {e}"
    with cf.ThreadPoolExecutor(6) as p:
        for s in p.map(one, jobs):
            if s: print(s, flush=True)
    for t in T:                                 # join the crowd
        for l in t["x"] if t["who"] == "EVERYONE" else []:
            fs = [f"{raw}/{l['ids'][0]}-{v}.flac" for v, _ in CROWD]
            if all(map(os.path.exists, fs)) and not have(l):
                for i in l["ids"]: crowd(fs, f"{out}/{i}.flac", i, l["beat"], len(re.findall(r"[a-z]+", l["say"].lower())))
    left = [l["id"] for l in L if not os.path.exists(f"{out}/{l['id']}.flac")]
    print("requests used:", used, f"| recorded {len(L) - len(left)} of {len(L)} lines", "| still missing: " + " ".join(map(str, left)) if left else "")
    for m, s in full.items(): print("DAILY LIMIT", m, s)


def plain(s):
    s = s.lower().replace("’", "'"); s = re.sub(r"(.)\1{2,}", r"\1", s)
    for a, b in {"1": "one", "2": "two", "12": "twelve", "13": "thirteen", "50": "fifty", "49": "forty nine", "46th": "forty sixth", "170": "a hundred and seventy", "s's": "esses"}.items(): s = re.sub(rf"\b{a}\b", b, s)
    return re.sub(r"[^a-z ]", "", s.replace("-", " ")).split()


def hear(wav, ask, js=False):
    for m in EARS:
        try:
            d = call(f"models/{m}:generateContent", {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(wav).decode()}}, {"text": ask}]}], "generationConfig": {"temperature": 0, **({"responseMimeType": "application/json"} if js else {})}}, time.time() + 25)
            return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()
        except (Today, TimeoutError, RuntimeError, KeyError): continue
    return ""


def wav(x, sr=16000):
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close(); return b.getvalue()


def check(folder, ids=None, group=14):
    """play the clips to a second AI and compare its words with the script"""
    L = [l for l in lines(folder) if os.path.exists(f"{folder}/voices/{l['id']}.flac") and (not ids or l["id"] in ids)]

    def some(G):
        w = wav(np.concatenate([z for l in G for z in (load(f"{folder}/voices/{l['id']}.flac", 16000), np.zeros(32000, np.float32))]))
        s = hear(w, f"This recording has {len(G)} separate clips with two seconds of silence between them. Return a JSON list with one string per clip: exactly the words you hear in it. Never skip or join clips. If a word is cut off, write the part you hear.", True)
        try: s = [str(q) for q in json.loads(s)]
        except ValueError: s = []
        return list(zip(G, s)) if len(s) == len(G) else [(l, None) for l in G] if len(G) == 1 else some(G[:len(G) // 2]) + some(G[len(G) // 2:])
    with cf.ThreadPoolExecutor(4) as p: R = [q for g in p.map(some, [L[i:i + group] for i in range(0, len(L), group)]) for q in g]
    bad = [(l, s) for l, s in R if s is None or plain(l["text"]) != plain(s)]
    print(f"{len(R) - len(bad)} of {len(R)} clips match the script word for word")
    for l, s in bad: print(f"  {l['id']:3} {l['who'][:12]:12} script: {l['text']!r}  heard: {s!r}")


if __name__ == "__main__":
    folder, what, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if what == "plan":
        L = lines(folder); T = takes(folder, L); by = {}
        for l in L: by.setdefault(l["who"], []).append(l)
        for w, x in sorted(by.items(), key=lambda t: -len(t[1])): print(f"{w:14} {len(x):3} lines, {sum(t['who'] == w for t in T):2} takes, {sum(os.path.exists(f'{folder}/voices/{l["id"]}.flac') for l in x):3} recorded   voice {CAST[w][0] if w in CAST else '+'.join(v for v, _ in CROWD)}")
        print(len(L), "lines")
    elif what == "record": record(folder, *rest[:1])
    elif what == "check": check(folder, {int(i) for i in rest})
