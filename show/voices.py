#!/usr/bin/env python3
"""Turn the script into spoken lines with Google's Gemini text-to-speech.
  python3 show/voices.py "videos/video 1" test        a short scene with the main voices
  python3 show/voices.py "videos/video 1" all         every line, one request per character
  python3 show/voices.py "videos/video 1" plan        show who says what, without calling Google
The key is never stored here: the workspace adds it to the request by itself."""
import base64, json, os, re, subprocess, sys, time, urllib.error, urllib.request
import numpy as np

API = "https://generativelanguage.googleapis.com/v1beta/"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
SR = 24000
# voice: one of Google's ready-made voices. shift: semitones up or down afterwards, to make it more cartoon-like
CAST = {
 "D.C.": ("Schedar", 0, "a tired, bored middle-aged sports teacher. Flat, dry and slow. Deadpan. Never surprised, never excited"),
 "RHODE ISLAND": ("Leda", 3, "a very small, shy, hopeful cartoon hero. Soft and sincere, a little out of breath. Never whiny"),
 "TEXAS": ("Algenib", -2, "a big, loud, proud cartoon cowboy with a slow Texas drawl. Deep chest voice, very sure of himself"),
 "CALIFORNIA": ("Zubenelgenubi", 0, "a relaxed, super cool Californian surfer and movie star. Unbothered, slightly bored, smooth"),
 "ALASKA": ("Gacrux", -5, "a gigantic gentle giant. Very deep, slow and polite"),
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
CROWD = [("Puck", 2), ("Fenrir", -3), ("Leda", 0), ("Algenib", 1)]
CROWD_STYLE = "one excited person in a cheering cartoon crowd, shouting"


def lines(folder):
    t = open(os.path.join(folder, "step 2 - script.md"), encoding="utf8").read()
    t = t[t.index("## 1."):t.index("## Checked")]
    out = []
    for who, s in re.findall(r"^\*\*([A-Z. ]+):\*\* (.+)$", t, re.M):
        how = re.match(r"\*\((.*?)\)\* ?", s)
        out.append({"id": len(out) + 1, "who": who, "how": how[1] if how else "", "text": re.sub(r"\*\(.*?\)\* ?", "", s)})
    return out


def call(path, body=None):
    q = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(q, timeout=120) as r:
        return json.load(r)


def model():
    names = [m["name"].split("/")[-1] for m in call("models?pageSize=200").get("models", [])]
    tts = [n for n in names if "tts" in n]
    return next((m for m in MODELS if m in tts), tts[0] if tts else None), tts


def speak(m, voice, style, L):
    say = "\n\n".join(f'{i + 1}. {("(" + l["how"] + ") ") if l["how"] else ""}{l["text"]}' for i, l in enumerate(L))
    prompt = (f"Act as {style}. This is a comedy cartoon. Perform only the words of the line"
              f"{'s' if len(L) > 1 else ''} below. Do not read numbers or anything in brackets; brackets say how to act the line."
              f"{' Leave two full seconds of silence between lines.' if len(L) > 1 else ''}\n\n{say if len(L) > 1 else say[3:]}")
    b = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    d = call(f"models/{m}:generateContent", b)
    p = next(p["inlineData"] for p in d["candidates"][0]["content"]["parts"] if "inlineData" in p)
    raw = base64.b64decode(p["data"])
    if raw[:4] == b"RIFF":
        raw = raw[44:]
    return np.frombuffer(raw[:len(raw) // 2 * 2], "<i2").astype(np.float32) / 32768


def trim(x, pad=.04):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); k = np.where(e > max(.006, e.max() * .03))[0]
    if not len(k):
        return x
    p = int(pad * SR); return x[max(0, k[0] - p):k[-1] + p]


def split(x, n):
    """cut one recording into its n lines at the n-1 longest silences"""
    if n == 1:
        return [trim(x)]
    e = np.convolve(np.abs(x), np.ones(1200) / 1200, "same"); quiet = e < max(.006, e.max() * .03); runs = []; a = None
    for i in range(0, len(x), 240):
        if quiet[i] and a is None: a = i
        if not quiet[i] and a is not None: runs.append((i - a, a, i)); a = None
    runs = sorted([r for r in runs if r[1] > SR * .15], reverse=True)[:n - 1]
    if len(runs) < n - 1 or runs[-1][0] < SR * .45:
        return None
    cut = [0] + sorted((a + b) // 2 for _, a, b in runs) + [len(x)]
    return [trim(x[a:b]) for a, b in zip(cut, cut[1:])]


def save(x, path, shift=0):
    f = f"asetrate={SR}*{2 ** (shift / 12):.5f},aresample=48000,atempo={2 ** (-shift / 12):.5f}," if shift else "aresample=48000,"
    x = x / (np.abs(x).max() + 1e-6) * .9
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f + "highpass=f=70", path], input=x.astype(np.float32).tobytes(), check=True)


def main():
    folder, what = sys.argv[1], sys.argv[2]; L = lines(folder); out = os.path.join(folder, "voices"); os.makedirs(out, exist_ok=True)
    by = {}
    for l in L:
        by.setdefault(l["who"], []).append(l)
    if what == "plan":
        for w, x in sorted(by.items(), key=lambda t: -len(t[1])):
            print(f"{w:14} {len(x):3} lines  voice {CAST[w][0] if w in CAST else '+'.join(v for v, _ in CROWD)}")
        miss = [w for w in by if w not in CAST and w != "EVERYONE"]; print("no voice chosen for:", miss or "nobody"); return
    if what == "test":
        want = ["California, you're one player short.", "I'll take the cone.", "...The cone?", "It's taller.", "Stand back. Everything's bigger in Texas."]
        by = {w: [l for l in x if l["text"] in want] for w, x in by.items()}; by = {w: x for w, x in by.items() if x}
    m, tts = model(); print("voice models offered:", tts, "-> using", m)
    for w, x in by.items():
        x = [l for l in x if not os.path.exists(f"{out}/{l['id']}.wav")]
        if not x:
            continue
        for v, sh in (CROWD if w == "EVERYONE" else [CAST[w][:2]]):
            st = CROWD_STYLE if w == "EVERYONE" else CAST[w][2]
            for part in [x[i:i + 9] for i in range(0, len(x), 9)]:
                y = split(speak(m, v, st, part), len(part))
                if y is None:
                    print("  could not split", w, "- asking line by line"); y = [split(speak(m, v, st, [l]), 1)[0] for l in part]
                for l, a in zip(part, y):
                    save(a, f"{out}/{l['id']}{'-' + v if w == 'EVERYONE' else ''}.wav", sh); print(f"  {w}: line {l['id']}, {len(a) / SR:.1f}s")
        if w == "EVERYONE":
            for l in x:
                fs = [f"{out}/{l['id']}-{v}.wav" for v, _ in CROWD]
                subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", f] for f in fs), []), "-filter_complex", "".join(f"[{i}]adelay={i * 35}|{i * 35}[a{i}];" for i in range(len(fs))) + "".join(f"[a{i}]" for i in range(len(fs))) + f"amix={len(fs)}:normalize=0,alimiter=limit=0.9", f"{out}/{l['id']}.wav"], check=True)
                [os.remove(f) for f in fs]


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        print("Google answered", e.code, e.read().decode("utf8", "replace")[:500]); sys.exit(1)
