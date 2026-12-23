#!/usr/bin/env python3
"""A simple video for listening to the voices: whoever speaks stands in the middle, with their line above them.
  python3 show/readthrough.py "videos/video 1" out.mp4            the whole script, with the stage directions
  python3 show/readthrough.py "videos/video 1" out.mp4 12 14 56   only these lines
  add --look sheet.png to get a contact sheet instead of a video"""
import os, re, sys, json, subprocess, tempfile, numpy as np
import voices as v
FPS, SR = 24, 48000
K = {"D.C.": "DC", "RHODE ISLAND": "RI", "TEXAS": "TX", "CALIFORNIA": "CA", "ALASKA": "AK", "FLORIDA": "FL", "MASSACHUSETTS": "MA", "PENNSYLVANIA": "PA", "NEW YORK": "NY", "WYOMING": "WY", "DELAWARE": "DE", "IOWA": "IA", "NEBRASKA": "NE", "HAWAII": "HI", "OHIO": "OH", "NORTH DAKOTA": "ND", "EVERYONE": "ALL"}
FACE = {"D.C.": "flat", "TEXAS": "smug", "CALIFORNIA": "smug", "FLORIDA": "happy", "ALASKA": "happy", "MASSACHUSETTS": "smug", "PENNSYLVANIA": "smug", "NEW YORK": "angry", "DELAWARE": "happy", "IOWA": "happy", "NEBRASKA": "sad", "HAWAII": "flat", "OHIO": "happy", "EVERYONE": "happy"}
MOOD = {"Please pick": "scared", "...The cone": "sad", "That's okay": "sad", "It's the only": "sad", "Um, I": "scared", "Excuse": "scared", "You didn't": "sad", "I know I'm": "sad", "I've... got": "scared", "Ha.": "happy", "I'm picking": "happy", "I pick": "happy", "...the cone": "smug", "...Ow": "sad", "WHY would": "angry", "HEY": "angry", "Out of": "shock", "Who makes": "angry", "Captains go": "sad", "Why are you helping": "sad", "...No": "flat", "Where's the": "shock", "Cut!": "shock", "There's a hole": "sad", "Make us": "sad", "NOOO": "shock", "Where are my": "shock", "WICKED": "shock", "Forget": "scared", "You can SEE": "shock", "Wait for me": "scared", "For once": "sad", "Wait. So": "shock", "AAAAA": "scared", "WHAT": "shock", "Sorry": "sad"}
SOFT, LOUD = r"whisper|quiet|squashed|tiny", r"shout|scream|yell|furious|begging|cheering|chanting|counting"


def script(folder):
    """scenes, stage directions and lines, in order"""
    t = open(os.path.join(folder, "step 2 - script.md"), encoding="utf8").read(); t = t[t.index("## 1."):t.index("## Checked")]; scene = ""; n = 0
    for s in t.splitlines():
        s = s.strip()
        if s.startswith("## "): scene = s[3:]
        elif re.match(r"\*\*[A-Z. ]+:\*\*", s): n += 1; yield scene, "line", n
        elif s.startswith("*") and s.endswith("*"): yield scene, "note", s.strip("*")


def main():
    a = sys.argv[1:]; look = a.pop(a.index("--look") + 1) if "--look" in a else None; a = [x for x in a if x != "--look"]; folder, out = a[:2]; ids = [int(i) for i in a[2:]]
    L = {l["id"]: l for l in v.lines(folder)}; how = {i: f"{t['how']} {x['note']}" for t in v.takes(folder, list(L.values())) for x in t["x"] for i in x["ids"]}
    items, clips, t = [], [], .5
    for scene, kind, x in ([("", "line", i) for i in ids] or script(folder)):
        if kind == "note":
            d = min(4, max(1.3, len(x.split()) * .24)); items.append(dict(a=t, b=t + d, note=x)); t += d + .1; continue
        l, f = L[x], f"{folder}/voices/{x}.flac"
        if not os.path.exists(f): print("missing", x, l["who"], l["text"]); continue
        y = v.load(f); y = y / (np.sqrt((y[np.abs(y) > .02] ** 2).mean()) + 1e-6) * (.07 if re.search(SOFT, how[x]) else .17 if re.search(LOUD, how[x]) else .125); y = np.tanh(y * 1.5) / 1.5
        n = SR // FPS; e = np.array([np.sqrt((y[j:j + n] ** 2).mean()) for j in range(0, len(y), n)]); d = len(y) / SR
        items.append(dict(a=round(t, 3), b=round(t + d + .3, 3), k=K[l["who"]], name=l["who"], s=l["text"], env=[round(float(q), 3) for q in e / (np.percentile(e, 92) + 1e-6)], scene=scene, face=next((m for q, m in MOOD.items() if l["text"].startswith(q)), FACE.get(l["who"], "neutral")), bg="lava" if re.match(r"[3-8]\.", scene) else "field"))
        clips.append((t, y)); t += d + (.55 if ids else .42)
    mix = np.zeros(int((t + 1) * SR), np.float32)
    for q, y in clips: p = int(q * SR); mix[p:p + len(y)] += y
    tmp = tempfile.mkdtemp(); json.dump(dict(fps=FPS, end=t + .4, items=items), open(tmp + "/p.json", "w"))
    if look: subprocess.run(["node", "readthrough.js", tmp + "/p.json", "0", "16", os.path.abspath(look)], cwd=os.path.dirname(os.path.abspath(__file__)), check=True); print(round(t), "s"); return
    n = os.cpu_count(); jobs = [subprocess.Popen(["node", "readthrough.js", tmp + "/p.json", str(i), str(n), f"{tmp}/{i}.mp4"], cwd=os.path.dirname(os.path.abspath(__file__))) for i in range(n)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), tmp + "/a.wav"], input=mix.tobytes(), check=True)
    assert not any(j.wait() for j in jobs); open(tmp + "/l.txt", "w").write("".join(f"file '{tmp}/{i}.mp4'\n" for i in range(n)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + "/l.txt", "-i", tmp + "/a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True); print(f"{t:.0f} seconds, {len(clips)} lines")


if __name__ == "__main__":
    main()
