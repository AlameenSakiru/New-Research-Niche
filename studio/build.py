#!/usr/bin/env python3
"""Turn an episode script and your voice recordings into a finished video.

  python3 studio/build.py "launch_kit/episode 1 script - Book of Enoch.md"

Voice:     put studio/voice/01.wav, 02.wav ... (one file per numbered section; mp3 and m4a also work).
           Sections without a recording are timed by word count and left silent, so you can preview early.
Pictures:  optional. Put studio/pictures/05-anything.jpg and it appears during section 5. Short clips work too
           (01-desk.mp4). Film your own lamp, desk and hands: it shows viewers and YouTube a real person made this.
Look:      write "Look: lapis" near the top of the script (oak, lapis, reed, ember, ash or sand). Change it every
           episode. YouTube has cut even hand-made channels whose videos all looked the same.
Options:   --only 1,2     build just those sections        --preview   small and fast
           --out file.mp4 where to save                    --no-room   leave out the quiet fireside sound

Thumbnail: python3 studio/build.py --thumb "ENOCH|the whole book|geez|\u1243\u1208\u1361 \u1260\u1228\u12a8\u1275\u1361 \u12d8\u1204\u1296\u12ad" thumb.jpg
           (big words | small words | clay, geez, coptic, hebrew or hiero | the original text, "/" for a new line)

Needs Python 3 with numpy, pillow and fonttools, plus ffmpeg.
"""
import argparse, glob, hashlib, json, math, os, re, subprocess, sys, tempfile, wave
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
W, H, FPS, LOOP_S, LOOP_FPS, WPM = 1920, 1080, 25, 16, 12.5, 125
# Give every episode its own look, so no two videos on the channel feel like the same template.
# Write "Look: lapis" near the top of the script. Values: table colour, main text, accent, faint text.
LOOKS = {
    "oak":   ((66, 45, 29), (243, 232, 211), (214, 176, 116), (150, 122, 84)),
    "lapis": ((27, 40, 78), (238, 236, 226), (226, 184, 96), (126, 138, 176)),
    "reed":  ((44, 56, 38), (240, 236, 214), (206, 190, 112), (130, 142, 106)),
    "ember": ((78, 27, 20), (246, 230, 212), (232, 160, 92), (170, 108, 84)),
    "ash":   ((52, 53, 56), (236, 234, 230), (222, 150, 84), (134, 132, 130)),
    "sand":  ((196, 166, 122), (52, 32, 18), (122, 48, 22), (124, 98, 66)),
}
LOOK = "oak"
TABLE, CREAM, GOLD, DIM = LOOKS[LOOK]


def set_look(name):
    global LOOK, TABLE, CREAM, GOLD, DIM
    if name not in LOOKS:
        sys.exit(f"Unknown look '{name}'. Choose one of: {', '.join(LOOKS)}")
    LOOK = name
    TABLE, CREAM, GOLD, DIM = LOOKS[name]


F = lambda *n: [os.path.join(HERE, "fonts", x + ".woff") for x in n]
STACK = {
    "serif": F("eb-garamond-latin-400-normal", "eb-garamond-latin-ext-400-normal"),
    "ital": F("eb-garamond-latin-400-italic", "eb-garamond-latin-ext-400-italic"),
    "caps": F("cinzel-latin-600-normal", "cinzel-latin-ext-600-normal"),
    "geez": F("noto-serif-ethiopic-ethiopic-400-normal"),
    "clay": F("noto-sans-cuneiform-cuneiform-400-normal"),
    "coptic": F("noto-sans-coptic-coptic-400-normal"),
    "hebrew": F("noto-serif-hebrew-hebrew-400-normal"),
    "hiero": F("noto-sans-egyptian-hieroglyphs-egyptian-hieroglyphs-400-normal"),
}
ANCIENT = ("geez", "clay", "coptic", "hebrew", "hiero")

# ---------------------------------------------------------------- text
_cov, _font = {}, {}


def runs(t, st, size):
    """Split text into pieces by which font file has each letter (accents live in a second file)."""
    out = []
    for ch in t:
        for p in STACK[st]:
            if p not in _cov:
                _cov[p] = set(TTFont(p).getBestCmap())
            if ord(ch) in _cov[p]:
                break
        else:
            p = STACK[st][0]
        if out and out[-1][0] == p:
            out[-1][1] += ch
        else:
            out.append([p, ch])
    for p, _ in out:
        if (p, size) not in _font:
            _font[p, size] = ImageFont.truetype(p, size)
    return [(_font[p, size], x) for p, x in out]


def width(t, st, size):
    return sum(f.getlength(x) for f, x in runs(t, st, size))


def put(d, x, y, t, st, size, fill, anchor="m"):
    x -= {"m": width(t, st, size) / 2, "r": width(t, st, size), "l": 0}[anchor]
    for f, s in runs(t, st, size):
        d.text((x, y), s, font=f, fill=fill, anchor="ls")
        x += f.getlength(s)


def wrap(t, st, size, maxw):
    def fill(limit):
        lines, cur = [], ""
        for w in t.split():
            if cur and width(cur + " " + w, st, size) > limit:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        return lines + [cur]
    best = fill(maxw)
    for k in (.96, .92, .88, .84, .80):                       # avoid a lonely word on the last line
        if len(best) < 2 or width(best[-1], st, size) > maxw * .24:
            break
        alt = fill(maxw * k)
        if len(alt) == len(best):
            best = alt
    return best


def curly(t):
    t = re.sub(r'(^|[\s(\[])"', "\\1\u201c", t).replace('"', "\u201d")
    return re.sub(r"(^|[\s(\[\u201c])'", "\\1\u2018", t).replace("'", "\u2019")


# ---------------------------------------------------------------- lamp-lit surfaces
def noise(octaves, seed):
    r, a = np.random.default_rng(seed), np.zeros((H, W), np.float32)
    for o in range(octaves):
        n = 2 ** (o + 2)
        g = r.random((n * 9 // 16 + 2, n + 2)).astype(np.float32)
        a += np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC)) / 1.75 ** o
    return (a - a.min()) / (a.max() - a.min())


def surface(kind, text, centre=400, room=560):
    """Clay, parchment or a dark table. Returns a function that lights it with a lamp at any point of a slow circle."""
    b, fine = noise(7, 3), noise(10, 8)
    mask = Image.new("L", (W, H), 0)
    if text:
        d, size = ImageDraw.Draw(mask), 230
        lines = text.split("/")
        while max(width(l, kind, size) for l in lines) > W - 440 or size * 1.35 * len(lines) > room:
            size -= 4
        for i, l in enumerate(lines):
            put(d, W / 2, centre + (i - (len(lines) - 1) / 2) * size * 1.35 + size * .33, l.strip(), kind, size, 255)
    dep = np.asarray(mask.filter(ImageFilter.GaussianBlur(2.6 if kind == "clay" else .8)), np.float32) / 255
    if kind == "clay":
        colour, relief, ink = (190, 133, 82), -dep * 1.35 + b * .8 + fine * .16, .38
    elif kind in ANCIENT:
        colour, relief, ink = (206, 170, 118), b * .55 + fine * .30, .80
    else:
        colour, relief, ink = TABLE, b * .5 + fine * .35, 0
    gx, gy = np.roll(relief, -2, 1) - np.roll(relief, 2, 1), np.roll(relief, -2, 0) - np.roll(relief, 2, 0)
    for g in (gx, gy):                                                          # no seam where the texture wraps round
        g[:3], g[-3:], g[:, :3], g[:, -3:] = 0, 0, 0, 0
    base = (.70 + .42 * b) * (1 - ink * dep)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    floor = .72 if kind == "table" and LOOK == "sand" else .12                       # dark ink needs a page that stays light
    dither = (np.random.default_rng(1).random((H, W, 1)).astype(np.float32) - .5) * 1.6   # stops banding in the dark

    def lit(turn):
        a = 2 * math.pi * turn
        lx, ly = W * (.5 + .27 * math.cos(a)), H * (.10 + .10 * math.sin(a))
        power = .97 + .020 * math.sin(7 * a) + .014 * math.sin(17 * a + 1) + .010 * math.sin(31 * a + 2)
        dx, dy = (xx - lx) / W, (yy - ly) / W
        r = np.sqrt(dx * dx + dy * dy) + .10
        shade = np.clip(1 + (gx * dx + gy * dy) / r * 2.6, .12, 2.0) * np.clip(1.42 - 1.5 * (r - .10), floor, 1.35) * power
        return np.clip((base * shade)[..., None] * np.array(colour, np.float32) + dither, 0, 255).astype(np.uint8)
    return lit


def surface_loop(kind, text, path):
    lit, n = surface(kind, text), int(LOOP_S * LOOP_FPS)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                            str(LOOP_FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt",
                            "yuv420p", "-threads", "2", path], stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(lit(i / n).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("ffmpeg failed while drawing " + kind)


def loop(kind, text=""):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(f"v5|{kind}|{text}|{LOOP_S}|{LOOP_FPS}|{TABLE if kind == 'table' else ''}".encode()).hexdigest()[:12]
    p = os.path.join(CACHE, f"{kind}-{key}.mp4")
    if not os.path.exists(p):
        surface_loop(kind, text, p + ".part.mp4")
        os.replace(p + ".part.mp4", p)
    return p


# ---------------------------------------------------------------- what goes on top
def blank():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def shade_bottom(im, y0, strength=238):
    a = (np.clip((np.arange(H) - y0) / 130, 0, 1) * strength).astype(np.uint8)
    g = np.zeros((H, W, 4), np.uint8)
    g[..., :3], g[..., 3] = (10, 7, 5), a[:, None]
    return Image.alpha_composite(Image.fromarray(g), im)


def draw_map(which):
    # name: (map edges, [(longitude, latitude, label, is the main place, label side)])
    box, marks = {"hermon": ((33.6, 31.05, 37.6, 34.35), [(35.857, 33.416, "Mount Hermon", 1, "r"), (35.652, 33.249, "Dan", 0, "l"),
                  (36.292, 33.513, "Damascus", 0, "r"), (35.235, 31.778, "Jerusalem", 0, "up"), (35.502, 33.894, "Beirut", 0, "sea")])}[which]
    k = min((W - 500) / ((box[2] - box[0]) * math.cos(math.radians(32.7))), (H - 300) / (box[3] - box[1]))
    ox, oy = W / 2, 455
    xy = lambda x, y: (ox + (x - (box[0] + box[2]) / 2) * k * math.cos(math.radians(32.7)), oy - (y - (box[1] + box[3]) / 2) * k)
    big, d = blank()
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    for poly in json.load(open(os.path.join(HERE, "near_east.json"))):
        md.polygon([xy(*p) for p in poly["outer"]], fill=255)
        for h in poly["holes"]:
            md.polygon([xy(*p) for p in h], fill=0)
    for cx, cy, rx, ry in ((35.59, 32.82, .055, .10), (35.49, 31.50, .07, .33)):      # Sea of Galilee, Dead Sea
        a, b = xy(cx - rx, cy + ry), xy(cx + rx, cy - ry)
        md.ellipse([*a, *b], fill=0)
    land = np.asarray(m.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    edge = np.asarray(m.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    fade = np.clip((np.minimum(np.arange(W), W - np.arange(W))[None] - 170) / 170, 0, 1) * np.clip((np.minimum(np.arange(H), 880 - np.arange(H))[:, None] - 40) / 90, 0, 1)
    rgba = np.zeros((H, W, 4), np.float32)
    rgba[..., :3] = (np.array((176, 136, 88)) * land[..., None] + np.array((44, 52, 54)) * (1 - land[..., None])) * (.78 + .3 * noise(8, 5)[..., None])
    rgba[..., :3] += (np.clip(1 - np.abs(edge - .5) * 2, 0, 1) ** 3)[..., None] * 34
    rgba[..., 3] = fade * 245
    big = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(big)
    for lon, lat, name, main, side in marks:
        x, y = xy(lon, lat)
        if main:
            d.polygon([(x - 24, y + 14), (x, y - 27), (x + 24, y + 14)], fill=(92, 28, 14))
            put(d, x - 24, y - 46, name, "caps", 42, (92, 28, 14), "l")
        else:
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(40, 24, 12))
            dx, dy, anchor = {"r": (18, 12, "l"), "up": (0, -20, "m")}.get(side, (-18, 12, "r"))
            put(d, x + dx, y + dy, name, "serif", 36, (243, 232, 211) if side == "sea" else (46, 28, 14), anchor)
    return big


def overlay(kind, a):
    im, d = blank()
    a = a + [""] * 4
    if kind == "title":
        y = 520
        for i, l in enumerate(wrap(a[0], "caps", 104, W - 360)):
            put(d, W / 2, y + i * 122, l, "caps", 104, CREAM)
        put(d, W / 2, y + 122 * len(wrap(a[0], "caps", 104, W - 360)) - 28, a[1], "ital", 58, GOLD)
    elif kind == "chapter":
        put(d, W / 2, 440, a[0], "caps", 64, GOLD)
        d.line([(W / 2 - 90, 482), (W / 2 + 90, 482)], fill=DIM, width=2)
        put(d, W / 2, 590, a[1], "serif", 92, CREAM)
        put(d, W / 2, 662, a[2], "ital", 46, GOLD)
    elif kind == "card":
        put(d, W / 2, 530, a[0], "serif", 78, CREAM)
        put(d, W / 2, 620, a[1], "ital", 54, GOLD)
    elif kind == "quote":
        L = wrap("\u201c" + a[0] + "\u201d", "serif", 70, 1380)
        y = 540 - (len(L) - 1) * 47
        for i, l in enumerate(L):
            put(d, W / 2, y + i * 94, l, "serif", 70, CREAM)
        put(d, W / 2, y + len(L) * 94 + 22, a[1].upper(), "caps", 26, GOLD)
    elif kind in ANCIENT:
        put(d, W / 2, 930, a[1], "serif", 62, (243, 232, 211))
        put(d, W / 2, 1004, a[2].upper(), "caps", 25, (214, 176, 116))
        im = shade_bottom(im, 760)
    elif kind == "map":
        im = draw_map(a[0])
        put(ImageDraw.Draw(im), W / 2, 978, a[1], "ital", 46, GOLD)
    return im


def page_layers(paras, header):
    """One read-along page: each paragraph is its own layer so it can fade in as it is spoken."""
    size, lead, gap, colw = 52, 74, 34, 1270
    L = [wrap(p, "serif", size, colw) for p in paras]
    total = sum(len(x) for x in L) * lead + gap * (len(L) - 1)
    y, out = (H - total) / 2 + size * .8, []
    for i, lines in enumerate(L):
        im, d = blank()
        for l in lines:
            put(d, (W - colw) / 2, y, l, "serif", size, CREAM, "l")
            y += lead
        y += gap
        if i == 0 and header:
            put(d, W / 2, 86, header.upper(), "caps", 23, DIM)
        out.append(im)
    return out


# ---------------------------------------------------------------- script
def parse(path):
    body = curly(open(path, encoding="utf8").read().split("\n---\n")[1])
    secs = []
    for m in re.finditer(r"^## (\d+)\. (.+?)\n(.*?)(?=^## |\Z)", body, re.S | re.M):
        items = []
        for para in re.split(r"\n\s*\n", m[3].strip()):
            para = para.strip()
            c = re.fullmatch(r"\[show (\w+) \|(.*)\]", para, re.S)
            if c:
                items.append(("cue", c[1], [x.strip() for x in c[2].split("|")]))
            elif para:
                items.append(("say", re.sub(r"[*_`]", "", " ".join(para.split()))))
        secs.append((int(m[1]), m[2], items))
    return secs


def words(t):
    return len(t.split())


def timeline(sec, dur):
    """Split one section into scenes: a cue is shown first, then the paragraphs that follow it as pages."""
    num, title, items = sec
    total = sum(words(x[1]) for x in items if x[0] == "say") or 1
    per, scenes, cue, buf = dur / total, [], None, []
    header = title.split(" (")
    header = header[0] + (" \u00b7 " + header[1].rstrip(")") if len(header) > 1 else "")

    def flush():
        nonlocal cue, buf
        if not buf:
            if cue:
                scenes.append([cue, 4.0, []])
                cue = None
            return
        d = sum(words(p) for p in buf) * per
        if cue:
            c = min(d * .6, max(5.0, min(9.0, d * .4))) if d > 7 else d
            scenes.append([cue, c, []])
            cue, d = None, d - c
        else:
            c = 0
        if d > .8:
            t, marks = -c, []
            for p in buf:
                marks.append(max(0.0, t))
                t += words(p) * per
            scenes.append([("page", header), d, list(zip(buf, marks))])
        buf = []

    for it in items:
        if it[0] == "cue":
            flush()
            cue = it
            continue
        parts = [it[1]]
        if words(it[1]) > 85:                                                  # long paragraph: break at a sentence near the middle
            s, half, n = re.split(r"(?<=[.?!])\s+", it[1]), words(it[1]) / 2, 0
            for i, x in enumerate(s):
                n += words(x)
                if n >= half and i < len(s) - 1:
                    parts = [" ".join(s[:i + 1]), " ".join(s[i + 1:])]
                    break
        for p in parts:
            tall = sum(math.ceil(len(x) / 52) * 74 + 34 for x in buf + [p])      # rough height of the page in pixels
            if buf and (sum(words(x) for x in buf) + words(p) > 78 or tall > 720):
                flush()
            buf.append(p)
    flush()
    k = dur / sum(s[1] for s in scenes)
    return [[s[0], s[1] * k, [(p, m * k) for p, m in s[2]]] for s in scenes]


# ---------------------------------------------------------------- putting it together
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])


def scene_video(job):
    i, (what, dur, paras), tmp, size, preset = job
    out = os.path.join(tmp, f"s{i:04d}.mp4")
    layers, picture = [], None
    if what[0] == "page":
        back = loop("table")
        for im, (_, at) in zip(page_layers([p for p, _ in paras], what[1]), paras):
            layers.append((im, at))
    elif what[0] == "picture":
        picture, back = what[1], None
    else:
        kind, a = what[1], what[2]
        back = loop(kind, a[0]) if kind in ANCIENT else loop("table")
        layers.append((overlay(kind, a), .2))
    ins, f = [], []
    n = max(1, round(dur * FPS))
    if picture and picture.lower().endswith((".mp4", ".mov")):
        ins += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", picture]
        f.append(f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,setpts=PTS-STARTPTS[b0]")
    elif picture:
        ins += ["-loop", "1", "-t", f"{dur:.3f}", "-i", picture]
        f.append(f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                 f"zoompan=z='1+0.07*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},vignette=PI/4.5[b0]")
    else:
        ins += ["-stream_loop", "-1", "-i", back]
        f.append(f"[0:v]fps={FPS},setpts=PTS-STARTPTS[b0]")
    for j, (im, at) in enumerate(layers):
        p = os.path.join(tmp, f"s{i:04d}_{j}.png")
        im.save(p, compress_level=1)
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", p]
        f.append(f"[{j+1}:v]format=rgba,fade=t=in:st={at:.2f}:d=0.9:alpha=1[l{j}]")
        f.append(f"[b{j}][l{j}]overlay=0:0[b{j+1}]")
    fo = min(.45, dur / 4)
    f.append(f"[b{len(layers)}]fade=t=in:st=0:d={fo:.2f},fade=t=out:st={dur-fo:.2f}:d={fo:.2f},scale={size},format=yuv420p[v]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(f), "-map", "[v]", "-frames:v", str(n), "-r", str(FPS),
         "-c:v", "libx264", "-preset", preset, "-crf", "22", "-threads", "2", out])
    return out


def fireside(path, seconds, sr=48000):
    """A very quiet room: low rumble and the odd crackle, generated here so there is nothing to license."""
    r, n = np.random.default_rng(4), int(sr * 30)
    x = np.convolve(np.cumsum(r.normal(0, 1, n)) * 1e-3, np.ones(64) / 64, "same")
    x = x - np.convolve(np.pad(x, 6000, mode="edge"), np.ones(12001) / 12001, "valid")[:n]
    x = x / (np.abs(x).max() + 1e-9) * .018
    for _ in range(130):
        k, m = r.integers(0, n - 2400), int(r.integers(120, 1400))
        x[k:k + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 6)) * r.uniform(.004, .022)
    f = 4000
    x[:f] = x[:f] * np.linspace(0, 1, f) + x[-f:] * np.linspace(1, 0, f)            # hide the loop point
    x = np.tile(x[:-f], int(seconds / 29) + 2)[:int(sr * seconds)]
    with wave.open(path, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def thumbnail(spec, out):
    """Big words | small words | script name | original text, for example "ENOCH|the whole book|geez|..." """
    big, small, kind, text = [x.strip() for x in spec.split("|")]
    im = Image.fromarray(surface(kind, text, 330, 520)(.62)).convert("RGBA")
    a = np.zeros((H, W, 4), np.uint8)
    a[..., :3], a[..., 3] = (12, 7, 4), (np.clip((np.arange(H) - 430) / 330, 0, 1) ** .8 * 246).astype(np.uint8)[:, None]
    im = Image.alpha_composite(im, Image.fromarray(a))
    size = 330
    while width(big, "caps", size) > W - 150:
        size -= 6
    y = 930 if small else 985
    for blur, alpha in ((26, 235), (7, 255)):                                     # soft shadow so the word lifts off the page
        sh, d = blank()
        put(d, W / 2, y + 6, big, "caps", size, (0, 0, 0, alpha))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(im)
    put(d, W / 2, y, big, "caps", size, (255, 244, 220))
    put(d, W / 2, 1035, curly(small), "serif", 96, (238, 190, 112))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=93)
    print("saved", out)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--thumb":
        return thumbnail(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "thumbnail.jpg")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--only", default="")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--no-room", action="store_true")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    look = re.search(r"^\W*Look:\W*(\w+)", open(a.script, encoding="utf8").read(), re.M | re.I)
    set_look(look[1].lower() if look else "oak")
    only = {int(x) for x in a.only.split(",") if x}
    secs = [s for s in parse(a.script) if not only or s[0] in only]
    if not secs:
        sys.exit("No sections found. Sections look like '## 1. Opening' between two '---' lines.")
    out = a.out or os.path.splitext(os.path.basename(a.script))[0] + ".mp4"
    size, preset = ("960:540", "ultrafast") if a.preview else (f"{W}:{H}", "veryfast")
    with tempfile.TemporaryDirectory() as tmp:
        scenes, audio = [], []
        for s in secs:
            v = next((p for e in ("wav", "mp3", "m4a") for p in glob.glob(os.path.join(HERE, "voice", f"{s[0]:02d}.{e}"))), None)
            if v:
                d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]))
            else:
                d = sum(words(x[1]) for x in s[2] if x[0] == "say") / WPM * 60
            part = timeline(s, d)
            pics = sorted(p for p in glob.glob(os.path.join(HERE, "pictures", f"{s[0]:02d}-*")) if p.lower().endswith((".jpg", ".jpeg", ".png", ".mp4", ".mov")))
            long = sorted((i for i, x in enumerate(part) if x[0][0] == "page" and x[1] > 8), key=lambda i: -part[i][1])[:len(pics)]
            if len(long) < len(pics):
                print(f"            {len(pics) - len(long)} picture(s) for section {s[0]} left out: not enough long pages to share the time with")
            for i, p in sorted(zip(sorted(long), pics), reverse=True):          # a picture takes the first half of a long page
                w, sd, ps = part[i]
                part[i:i + 1] = [[("picture", p), sd / 2, []], [w, sd / 2, [(q, max(0, m - sd / 2)) for q, m in ps]]]
            part[-1][1] += 1.6                                                  # a breath between sections
            scenes += part
            audio.append((v, d + 1.6))
            print(f"section {s[0]:>2}  {d/60:5.1f} min  {len(part):>3} scenes  {'voice: ' + os.path.basename(v) if v else 'no recording yet'}")
        need = {("table", "")} | {(x[0][1], x[0][2][0]) for x in scenes if x[0][0] == "cue" and x[0][1] in ANCIENT}
        with ProcessPoolExecutor(min(4, os.cpu_count() or 1), initializer=set_look, initargs=(LOOK,)) as ex:
            list(ex.map(loop, *zip(*need)))
        with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex:
            files = list(ex.map(scene_video, [(i, s, tmp, size, preset) for i, s in enumerate(scenes)]))
        total = sum(d for _, d in audio)
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").writelines(f"file '{f}'\n" for f in files)
        ins, f, n = ["-f", "concat", "-safe", "0", "-i", lst], [], 1
        for v, d in audio:
            ins += ["-i", v] if v else ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
            f.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={d:.3f},atrim=0:{d:.3f}[a{n}]")
            n += 1
        chain = "".join(f"[a{i}]" for i in range(1, n)) + f"concat=n={n-1}:v=0:a=1[voice]"
        has_voice = any(v for v, _ in audio)
        level = ";[voice]highpass=f=70,loudnorm=I=-17:TP=-2:LRA=7,aresample=48000[va]" if has_voice else ";[voice]anull[va]"
        if a.no_room:
            mix = level + ";[va]anull[mix]"
        else:
            room = os.path.join(tmp, "room.wav")
            fireside(room, total)
            ins += ["-i", room]
            mix = level + f";[va][{n}:a]amix=inputs=2:normalize=0:duration=first[mix]"
        run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(f) + ";" + chain + mix, "-map", "0:v", "-map", "[mix]",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", out])
    print(f"saved {out}  ({total/60:.1f} min)")


if __name__ == "__main__":
    main()
