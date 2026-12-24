#!/usr/bin/env python3
"""Sound for story episodes: recorded voices, sound effects made from code, and the score, mixed for YouTube loudness.
   python3 mix.py events.json out.wav voice_dir     (render.sh calls this)"""
import sys, json, os, re, subprocess, concurrent.futures as cf, numpy as np
from scipy.signal import butter, sosfilt
import score, sound as S0
SR = 44100; TAU = 2 * np.pi; R = np.random.default_rng(11); T, env, filt, sweep = S0.T, S0.env, S0.filt, S0.sweep
nz = lambda n: R.standard_normal(n)
db = lambda x: 10 ** (x / 20)


def notes(*p, d): return list(p), d


def many(parts, dur):
    x = np.zeros(int(dur * SR) + SR)
    for a, y in parts: i = int(a * SR); x[i:i + len(y)] += y[:max(0, len(x) - i)]
    return x[:int(dur * SR)]


def thump(f0=95, f1=42, d=.3, k=13): t = T(d); return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 26)) / SR) * np.exp(-t * k) * env(len(t), .002, .05)
def tone(f, d, k): t = T(d); return np.sin(TAU * f * t) * np.exp(-t * k)
def air(lo, hi, d, a=.02, r=.1): n = int(d * SR); return filt(nz(n), (lo, hi), "band") * env(n, a, r)
def swoosh(d, f0, f1, g=1):
    n = int(d * SR); x = nz(n); y = np.zeros(n); B = 24
    for i in range(B): a, b = n * i // B, n * (i + 1) // B; f = f0 * (f1 / f0) ** (i / B); a2 = max(0, a - 800); y[a:b] = filt(x[a2:b], (f * .7, min(f * 1.5, 18000)), "band")[a - a2:]
    return y * np.sin(np.linspace(0, np.pi, n)) ** 1.3 * g
def pop(i=0): t = T(.09); return np.sin(TAU * np.cumsum(420 * 2 ** (min(i, 12) / 12) * (1 + 1.6 * t / .09)) / SR) * np.exp(-t * 42) * env(len(t), .002, .02)
def crunchy(d=.13): n = int(d * SR); return filt(nz(n) * (R.random(n) > .75), (900, 7000), "band") * np.exp(-T(d) * 22)[:n] * 1.6


PLAYED = ("tada", "womp", "bugle", "choir", "pluck", "hit", "drumroll")
key = lambda e: (e["n"], e.get("i", 0) % 5 if e["n"] == "pluck" else round(e.get("d", 0), 2))


def fx(e, vd):
    n = e["n"]; i = e.get("i", 0); d = e.get("d", 1)
    if n == "note": return S0.fx({"n": "note", "i": int(round(i))}) * (.55 if e.get("soft") else 1.15)
    if n in ("step", "whistle", "creak", "gulp", "blub", "rumble", "ding"): return S0.fx(e) * dict(step=1, whistle=1.1, creak=1, gulp=1.2, blub=1.2, rumble=1.15, ding=1.3)[n]
    if n == "splash": return S0.fx(e) * 1.05 * min(1.4, e.get("g", 1))
    if n == "boing": t = T(.34); return np.sin(TAU * np.cumsum(170 + 330 * t / .34 + 60 * np.sin(TAU * 17 * t)) / SR) * np.exp(-t * 7) * env(len(t), .004, .05) * .22
    if n == "ref":
        f = lambda d: (lambda t: (np.sin(TAU * 2900 * t + 5 * np.sin(TAU * 34 * t)) + .5 * np.sin(TAU * 3140 * t) + .25 * filt(nz(len(t)), (2300, 4200), "band")) * (.75 + .25 * np.sin(TAU * 34 * t)) * env(len(t), .012, .04))(T(d)); return many([(0, f(.13)), (.18, f(.42))], .7) * .17
    if n == "stomp": return many([(0, thump(105, 38, .42, 9)), (0, filt(nz(int(.2 * SR)), 420) * np.exp(-T(.2) * 26) * 1.6)], .5) * .85
    if n == "thud": return many([(0, thump(120, 50, .3, 13)), (0, filt(nz(int(.12 * SR)), 900) * np.exp(-T(.12) * 40)), (.09, thump(90, 50, .18, 20) * .4)], .4) * .7
    if n == "land": return thump(170, 80, .16, 24) * .42
    if n == "zip": return swoosh(.24, 900 * 2 ** (min(i, 14) / 16), 4200, .5) + np.pad(sweep(np.linspace(420, 1300, int(.13 * SR)) * 2 ** (min(i, 14) / 16)) * env(int(.13 * SR), .005, .08) * .07, (0, int(.24 * SR) - int(.13 * SR)))
    if n == "pop": return pop(i) * .34
    if n == "kernel": return many([(0, pop(5 + i % 4) * .6), (0, air(1500, 9000, .03, .001, .02) * .5)], .12) * .8
    if n == "popcorn": return many([(max(0, min(d - .15, abs(q))), pop(R.integers(0, 12)) * R.uniform(.15, .5)) for q in R.normal(d * .45, d * .24, 130)], d + .2) * .55 + np.pad(swoosh(d, 300, 1500, .9), (0, int((d + .2) * SR) - int(d * SR)))[:int((d + .2) * SR)]
    if n == "pour": return many([(q, tone(R.uniform(1800, 5200), .025, 170) * R.uniform(.1, .4)) for q in R.uniform(0, d, 260)], d + .1) * .55
    if n == "chomp": return many([(0, crunchy(.12)), (0, thump(190, 90, .1, 30)), (.16, crunchy(.1) * .7)], .3) * .6
    if n == "crunch": return many([(0, crunchy(.12)), (.17, crunchy(.1)), (.33, crunchy(.12) * .8)], .5) * .42
    if n == "pss": t = T(.8); return filt(nz(len(t)), 3800, "high") * np.exp(-t * 3.6) * env(len(t), .01, .2) * .24
    if n == "scratch": t = T(.42); return filt(nz(len(t)) * .8 + np.sign(np.sin(TAU * np.cumsum(700 + 1500 * np.abs(np.sin(TAU * 3.1 * t))) / SR)) * .35, (500, 5200), "band") * (.35 + np.abs(np.sin(TAU * 3.1 * t))) * env(len(t), .003, .06) * .42
    if n == "tick": return many([(0, tone(1900, .05, 90)), (.38, tone(2300, .05, 90)), (.62, S0.bell(1760, .6) * .5)], 1.3) * .32
    if n == "cricket":
        c = lambda: (lambda t: np.sin(TAU * 4300 * t) * (np.sin(TAU * 27 * t) > 0) * env(len(t), .02, .05))(T(.26)); return many([(.05, c()), (.45, c()), (.95, c()), (1.35, c())], 1.8) * .09
    if n == "squeak": t = T(.2); return np.sin(TAU * np.cumsum(1000 + 700 * np.sin(np.pi * t / .2)) / SR) * env(len(t), .01, .06) * .2
    if n == "slip": t = T(.32); return np.sin(TAU * np.cumsum(1500 - 900 * t / .32 + 40 * np.sin(TAU * 30 * t)) / SR) * env(len(t), .01, .1) * .16
    if n == "heart": return many([(0, thump(80, 46, .2, 18)), (.2, thump(70, 42, .24, 16) * .75)], .5) * .8
    if n == "breath": return swoosh(.55, 700, 2600, .32)
    if n in ("wipe", "whoosh"): return swoosh(.6, 350, 3800, .75) if n == "wipe" else swoosh(.5, 500, 2600, .6)
    if n == "page": return many([(0, swoosh(.2, 2500, 6500, .5)), (.14, air(2000, 9000, .07, .002, .05) * .35)], .3)
    if n == "book": return many([(0, swoosh(.16, 600, 1500, .4)), (.16, thump(130, 60, .25, 15) * .8), (.16, air(500, 3000, .12, .001, .1) * .4)], .5)
    if n == "kick": return many([(0, thump(190, 70, .16, 24)), (0, air(800, 4000, .03, .001, .02) * .4)], .2) * .75
    if n == "bonk": return many([(0, tone(430, .3, 17) + .6 * tone(655, .3, 24)), (0, thump(220, 90, .12, 30)), (.03, np.sin(TAU * np.cumsum(300 + 90 * np.sin(TAU * 21 * T(.4))) / SR) * np.exp(-T(.4) * 8) * .35)], .5) * .5
    if n == "net": return swoosh(.35, 1500, 4000, .35)
    if n == "crack": return many([(0, thump(105, 36, .6, 7)), (0, air(180, 1500, .22, .012, .18) * .9)] + [(.06 + q * .055 + R.uniform(0, .03), air(260, 2200, .07, .006, .06) * R.uniform(.25, .7)) for q in range(9)], .9) * .8       # rock breaking and crumbling
    if n in ("ting", "shutter", "blink"): return tone(3520, .7, 8) * .1 + tone(5270, .7, 11) * .05 if n == "ting" else many([(0, air(2500, 12000, .012, .001, .008)), (.05, air(1800, 9000, .016, .001, .012) * .8)], .1) * .5 if n == "shutter" else many([(0, S0.marimba(1568, .2)), (.12, S0.marimba(1976, .2))], .4) * .28
    if n == "sip": t = T(.5); return filt(nz(len(t)), (900, 3600), "band") * (.4 + .6 * np.abs(np.sin(TAU * 13 * t))) * np.linspace(.4, 1, len(t)) * env(len(t), .05, .06) * .3
    if n == "slideup": t = T(.85); return sweep(480 * 3.2 ** (t / .85) * (1 + .012 * np.sin(TAU * 7 * t))) * env(len(t), .03, .08) * .15
    if n == "hiss": t = T(d); return filt(nz(len(t)), 2600, "high") * env(len(t), .03, d * .6) * .2 * (1 + .3 * np.sin(TAU * 9 * t))
    if n == "launch": t = T(1.1); return (filt(nz(len(t)), 1800) * np.exp(-t * 2.2) * .8 + sweep(260 + 1500 * (t / 1.1) ** 1.5) * .16) * env(len(t), .01, .35)
    if n == "ow": return many([(0, filt(nz(int(.7 * SR)), 3500, "high") * np.exp(-T(.7) * 5) * .22), (0, sweep(np.linspace(500, 1500, int(.24 * SR))) * env(int(.24 * SR), .01, .1) * .14)], .8)
    if n == "clunk": return many([(0, sum(a * tone(f, .5, k) for f, a, k in ((182, 1, 9), (297, .7, 12), (431, .5, 17), (766, .3, 26)))), (0, thump(120, 45, .4, 10)), (0, air(500, 5000, .05, .001, .04) * .6)], .6) * .6
    if n == "true": return many([(0, S0.bell(1318.5, .5)), (.1, S0.bell(1975.5, .8))], 1) * .2
    if n == "click": return many([(0, air(1200, 6000, .03, .008, .02) * .5), (.035, tone(900, .1, 40) * env(int(.1 * SR), .003, .02)), (.035, thump(200, 90, .12, 25))], .2) * .75
    if n == "grab": return many([(0, air(700, 6000, .05, .001, .04) * .7), (0, thump(210, 100, .1, 28))], .15) * .7
    if n == "pull": return S0.fx({"n": "creak"})[::-1] * .9
    if n == "flop": return many([(0, swoosh(.12, 700, 1400, .3)), (.1, filt(nz(int(.14 * SR)), 1100) * np.exp(-T(.14) * 24) * .7), (.1, thump(110, 60, .15, 22) * .5)], .3)
    # played by instruments
    if n == "tada": return notes(("trumpet", 0, .12, "C5", 92), ("trumpet", 0, .12, "E5", 86), ("trumpet", .16, .7, "F5", 98), ("trumpet", .16, .7, "A5", 92), ("trombone", .16, .7, "F4", 86), ("glock", .16, .6, "C7", 70), ("drum", .16, .1, "crash", 56), d=1.6)
    if n == "womp": return notes(("trombone", 0, .3, "D4", 86), ("trombone", .34, .3, "C#4", 84), ("trombone", .68, .3, "C4", 82), ("trombone", 1.02, .95, "B3", 84), ("tuba", 1.02, .9, "E2", 60), d=2.2)
    if n == "bugle": return notes(("trumpet", 0, .5, "G4", 72), ("trumpet", .55, .2, "G4", 66), ("trumpet", .8, 1.6, "C5", 76), d=3)
    if n == "choir": return notes(*[("choir", 0, 1.9, q, 92) for q in ("F4", "A4", "C5", "F5")], ("harp", 0, .5, "F5", 60), ("harp", .1, .5, "A5", 60), ("harp", .2, .5, "C6", 60), ("harp", .3, 1, "F6", 60), d=2.6)
    if n == "pluck": return notes(("pizz", 0, .3, ["C4", "D4", "E4", "G4", "A4"][i % 5], 90), d=.6)
    if n == "hit": return notes(("hit", 0, .5, "C4", 100), ("drum", 0, .1, "crash", 100), ("drum", 0, .1, "bigdrum", 110), d=1.8)
    if n == "drumroll": return notes(*[("drum", q * .046, .05, "snare", int(34 + 54 * q * .046 / d)) for q in range(int(d / .046))], d=d)
    if n == "cheer":
        y = S0.load(os.path.join(vd, "70.flac")) if vd and os.path.exists(os.path.join(vd, "70.flac")) else np.zeros(1); return many([(0, y * .5), (.28, y * .34), (.6, y * .2)], 2.4)
    if n not in ("music", "voice", "stop"): print("no sound for", n)
    return np.zeros(1)


# how loud each effect should feel (the loudest fifth of a second, ear-weighted). Voices sit around -18
TARGET = dict(crack=-18.5, scratch=-18, hiss=-22, clunk=-14, launch=-15, click=-16, gulp=-20, page=-23, pss=-21, ow=-21, popcorn=-15, blub=-22, splash=-18, bonk=-15, wipe=-20, blink=-21, whistle=-20, true=-22, chomp=-17, grab=-18, ding=-20, book=-19, zip=-28,
              squeak=-20, whoosh=-20, tada=-18, ref=-19, kick=-18, pour=-20, cheer=-18, womp=-18, slip=-20, kernel=-18, net=-23, slideup=-21, stomp=-18, crunch=-20, shutter=-24, tick=-21, thud=-18, rumble=-22, sip=-21, note=-21, choir=-19, flop=-20, breath=-24,
              boing=-22, hit=-15, creak=-22, land=-23, pull=-21, heart=-20, cricket=-26, ting=-23, drumroll=-21, pop=-25, bugle=-18, step=-34)
HP, SH = butter(2, 120 / (SR / 2), "high", output="sos"), butter(1, 1800 / (SR / 2), "high", output="sos")


def feel(y):
    y = np.asarray(y, float); y = np.concatenate([y if y.ndim == 1 else y.mean(1), np.zeros(9000)]); z = sosfilt(HP, y); z = z + .5 * sosfilt(SH, z); p = np.concatenate([[0], np.cumsum(z ** 2)]); return 10 * np.log10(((p[8820:] - p[:-8820]) / 8820).max() + 1e-12)


def level(y, e):
    if not np.any(y): return y
    return np.asarray(y) * db(TARGET.get(e["n"], -20) - feel(y)) * (.6 + .4 * e.get("g", 1)) * (.6 if e.get("soft") else 1)


LEVEL = dict(sports=-25, party=-20.5, title=-15, triumph=-19.5, danger=-23, hope=-23, quick=-22, star=-22, march=-22, anthem=-21, beach=-25, hush=-28, lonely=-28, empty=-33, sneaky=-26.5, end=-19)


def main():
    d = json.load(open(sys.argv[1])); vd = sys.argv[3] if len(sys.argv) > 3 else None; N = int((d["end"] + .2) * SR); vo, fxs, mu = np.zeros(N), np.zeros((N, 2)), np.zeros((N, 2)); how = {}
    try:
        import voices as V, readthrough as RT; folder = os.path.dirname(os.path.abspath(vd)); L = V.lines(folder); how = {i: f"{t['how']} {x['note']}" for t in V.takes(folder, L) for x in t["x"] for i in x["ids"]}; soft, loud = RT.SOFT, RT.LOUD
    except Exception as e: print("no acting notes:", e); soft = loud = "^$"
    def put(tgt, y, t):
        a = int(t * SR); k = max(0, min(len(y), N - a))
        if k and a >= 0: tgt[a:a + k] += y[:k] if y.ndim == tgt.ndim else np.repeat(y[:k, None], 2, 1)
    miss = 0
    for e in d["events"]:                                  # voices first: everything else makes room for them
        if e["n"] != "voice": continue
        f = next((p for x in (".flac", ".wav", ".mp3", ".m4a") if vd and os.path.exists(p := os.path.join(vd, f"{e['id']}{x}"))), None)
        if not f: miss += 1; continue
        y = S0.load(f); h = how.get(e["id"], ""); g = np.sqrt((y[np.abs(y) > .02] ** 2).mean()) + 1e-6; y = np.tanh(y / g * db(-24.5 if re.search(soft, h) else -16.5 if re.search(loud, h) else -19) * 1.5) / 1.5; put(vo, y, e["t"])
    M = sorted([e for e in d["events"] if e["n"] == "music"], key=lambda e: e["t"]); seg = [(e, (M[i + 1]["t"] if i + 1 < len(M) else d["end"]) - e["t"]) for i, e in enumerate(M) if e["m"] != "stop"]
    E = [e for e in d["events"] if e["n"] not in ("voice", "music")]
    seg = [(e, u) for e, u in seg if u > .05]
    with cf.ThreadPoolExecutor(4) as p:
        full = p.submit(score.timeline, [(e["m"], e["t"], u, e.get("off", 0)) for e, u in seg], d["end"] + .2); played = p.submit(score.bits, {key(e): fx(e, vd) for e in E if e["n"] in PLAYED}); made = {i: p.submit(fx, e, vd) for i, e in enumerate(E) if e["n"] not in PLAYED}
        full, played, made = full.result(), played.result(), {i: q.result() for i, q in made.items()}
    for e, u in seg:
        a, b = int(e["t"] * SR), min(N, int((e["t"] + u + (1.2 if e["m"] == "title" else 0)) * SR)); x = full[a:b].copy(); k = np.abs(x).sum(1) > .002; g = db(LEVEL[e["m"]]) / (np.sqrt((x[k] ** 2).mean()) + 1e-9); q = min(len(x), int((.05 if any(z["m"] == "stop" and abs(z["t"] - e["t"] - u) < .01 for z in M) else .16) * SR)); x[-q:] *= np.linspace(1, 0, q)[:, None]; mu[a:a + len(x)] += x * g
    for i, e in enumerate(E): put(fxs, level(played[key(e)] if e["n"] in PLAYED else made[i], e), e["t"])
    a = np.abs(vo); b = np.maximum.reduceat(a, np.arange(0, N, 441)); g = np.zeros(len(b)); v = 0
    for i, q in enumerate(b): t = 1 if q > .012 else 0; v += (t - v) * (.35 if t > v else .035); g[i] = v
    g = np.interp(np.arange(N), np.arange(len(g)) * 441, g); look = int(.06 * SR); g = np.concatenate([g[look:], np.zeros(look)])
    x = np.repeat(vo[:, None], 2, 1) * 1.0 + mu * (1 - .62 * g)[:, None] + fxs * (1 - .3 * g)[:, None]; x = np.tanh(x * 1.05) / 1.05; tmp = sys.argv[2] + ".tmp.wav"
    if os.environ.get("STEMS"):
        for n, z in (("voice", np.repeat(vo[:, None], 2, 1)), ("music", mu), ("effects", fxs)): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{os.environ['STEMS']}/{n}.wav"], input=z.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", tmp], input=x.astype(np.float32).tobytes(), check=True)
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={-14.2 - I:.2f}dB,alimiter=limit=0.7:attack=2:release=60:level=false", "-ar", "48000", sys.argv[2]], check=True); os.remove(tmp)
    dbs = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9); print(f"mixed {d['end']:.0f} s: {len([1 for e in d['events'] if e['n'] == 'voice']) - miss} voices ({miss} not recorded yet), {len(E)} effects, {len(seg)} pieces of music; before mastering {I:.1f} LUFS; voice {dbs(vo):.1f}, music {dbs(mu):.1f}, effects {dbs(fxs):.1f} dB")


if __name__ == "__main__":
    main()
