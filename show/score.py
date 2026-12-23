#!/usr/bin/env python3
"""Original music for the show, written as notes and played by real instrument samples (FluidSynth with the MuseScore General sound set, MIT license).
Every mood is as long as the scene needs. "off" = seconds before the first downbeat, so a chant can land on the beat."""
import hashlib, os, re, struct, subprocess, tempfile, numpy as np
SR = 44100
SF = next((p for p in ("/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "/usr/share/sounds/sf3/MuseScore_General.sf3", "/usr/share/sounds/sf2/default-GM.sf2") if os.path.exists(p)), None)
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
P = dict(piano=0, celesta=8, glock=9, musicbox=10, vibes=11, marimba=12, xylo=13, organ=19, harmonica=22, nylon=24, steel=25, bass=32, slap=36, violin=40, cello=42, trem=44, pizz=45, harp=46, timpani=47, strings=48, slowstr=49, choir=52, hit=55, trumpet=56, trombone=57, tuba=58, muted=59, horn=60, brass=61, sax=65, oboe=68, bassoon=70, clarinet=71, piccolo=72, flute=73, whistle=78, banjo=105, steeldrum=114)
D = dict(kick=36, stick=37, snare=38, clap=39, hat=42, openhat=46, crash=49, ride=51, tamb=54, splash=55, cowbell=56, vibraslap=58, shaker=82, maracas=70, wood=76, woodlo=77, tri=81, trimute=80, tom1=48, tom2=45, tom3=41, bigdrum=36, claves=75)


def m(s):
    a = re.fullmatch(r"([A-G])([#b]?)(-?\d)", s); return NOTE[a[1]] + {"#": 1, "b": -1, "": 0}[a[2]] + 12 * (int(a[3]) + 1)


CH = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "dim": (0, 3, 6), "sus": (0, 5, 7)}


def chord(name, lo):
    """notes of a chord, stacked upward from the first chord note at or above lo"""
    a = re.fullmatch(r"([A-G][#b]?)(.*)", name); r = m(a[1] + "0") % 12; q = sorted({(r + i) % 12 for i in CH[a[2]]}); return [n for n in range(lo, lo + 13) if n % 12 in q][:len(q)]


def root(name, lo): r = m(re.match(r"[A-G][#b]?", name)[0] + "0") % 12; return next(n for n in range(lo, lo + 12) if n % 12 == r)


class Tune:
    def __init__(s, bpm, beats, swing=0): s.bpm, s.beats, s.swing, s.ev = bpm, beats, swing, []
    def add(s, inst, t, d, n, v): s.ev.append((inst, t, d, n, v))
    def line(s, inst, txt, t=0, v=80, up=0, gate=.92):
        for w in txt.split():
            n, _, d = w.partition(":"); d = float(d or 1)
            if n != "r":
                for x in n.split("+"): s.add(inst, t, d * gate, m(x) + up, v)
            t += d
        return t
    def drums(s, name, pat, t=0, step=.25, v=80, times=1):
        for k in range(times):
            for i, c in enumerate(pat):
                if c != ".": s.add("drum", t + (k * len(pat) + i) * step, .1, D[name], min(127, int(v * {"x": 1, "X": 1.25, "o": .6}[c])))


def sports():
    t = Tune(126, 32); ch = "F F C7 F Bb F G7 C7".split()
    for b, c in enumerate(ch):
        r = root(c, 29); t.add("tuba", b * 4, .8, r, 92); t.add("tuba", b * 4 + 2, .8, r + (7 if r + 7 < 45 else -5), 88)
        for q in (1, 3): [t.add("trombone", b * 4 + q, .35, n, 62) for n in chord(c, 53)]; [t.add("horn", b * 4 + q, .35, n, 58) for n in chord(c, 57)]
    t.line("trumpet", "C5:.75 C5:.25 F5 A5 F5 C5:.75 C5:.25 F5 A5:2 G5:.5 A5:.5 Bb5:.5 G5:.5 E5 C5 A5:1.5 G5:.5 F5:2 F5:.5 G5:.5 A5:.5 Bb5:.5 D6 Bb5 C6 A5:.5 F5:.5 C5:2 B4:.5 D5:.5 G5 F5:.5 D5:.5 B4 C5:.5 D5:.5 E5:.5 G5:.5 Bb5 r", v=84, gate=.8)
    t.line("piccolo", "r:4 r:3 C7:.5 A6:.5 G6:.25 A6:.25 G6:.25 E6:.25 C6 r:2 F6:.5 A6:.5 C7 r:2 D7:.5 Bb6:.5 F6 r:2 C7:.5 A6:.5 F6 r:2 r:2 G6:.25 A6:.25 B6:.25 D7:.25 G6 C7:.5 Bb6:.5 G6:.5 E6:.5 C6 r", v=58, gate=.7)
    t.drums("snare", "X.xxx.x.X.xxx.xx", v=58, times=8); t.drums("bigdrum", "X...x...", step=.5, v=82, times=4); t.drums("crash", "X" + "." * 31, step=1, v=62); t.drums("tamb", "..x...x.", step=.5, v=46, times=8); return t


def party():
    t = Tune(181.818, 32); ch = "F F Bb F F Dm Bb C7".split()
    for b, c in enumerate(ch):
        r = root(c, 29)
        for q in range(4): t.add("tuba", b * 4 + q, .7, r + (0, 7, 12, 7)[q] - (12 if r + (0, 7, 12, 7)[q] > 48 else 0), 90)
        for q in (.5, 1.5, 2.5, 3.5): [t.add("trombone", b * 4 + q, .3, n, 66) for n in chord(c, 53)]
        [t.add("brass", b * 4, 1.6, n, 78) for n in chord(c, 60)]
    t.line("trumpet", "F5 F5 A5 C6:1 r A5 C6:2 D6 D6 C6 Bb5 C6 A5 F5:2 F5 F5 A5 C6 D6 C6 A5:2 Bb5 D6 F6 D6 E6 D6 C6 Bb5", v=88, gate=.8); t.line("piccolo", "C7:.5 A6:.5 " * 4 + "D7:.5 Bb6:.5 " * 2 + "C7:.5 A6:.5 " * 2 + "C7:.5 A6:.5 " * 4 + "D7:.5 Bb6:.5 " * 2 + "C7:.5 E7:.5 " * 2, v=50, gate=.6)
    t.drums("bigdrum", "X.X.X.X.", step=.5, v=90, times=8); t.drums("snare", "..x...xx", step=.5, v=72, times=8); t.drums("clap", "..X...X.", step=.5, v=84, times=8); t.drums("tamb", "xxxxxxxx", step=.5, v=44, times=8); t.drums("crash", "X" + "." * 15, step=1, v=74, times=2); return t


def sneaky():
    t = Tune(106, 32); ch = "Dm Dm Gm A7 Dm Bb Gm A7".split()
    for b, c in enumerate(ch):
        r = root(c, 38)
        for q, k in ((0, 0), (1, 7), (2, 0), (3, -5)): t.add("pizz", b * 4 + q, .4, r + k, 78)
        for q in (.5, 1.5, 2.5, 3.5): [t.add("pizz", b * 4 + q, .3, n, 46) for n in chord(c, 57)]
    t.line("bassoon", "D3:.5 r:.5 F3:.5 r:.5 A3:.5 G#3:.5 A3 r:.5 F3:.5 D3:.5 r:.5 A2 r G3:.5 r:.5 Bb3:.5 r:.5 D4:.5 C#4:.5 D4 r:.5 C#4:.5 A3:.5 r:.5 E3 r F3:.5 r:.5 A3:.5 r:.5 D4:.5 C#4:.5 D4 r:.5 D4:.5 Bb3:.5 r:.5 F3 r G3:.5 A3:.5 Bb3:.5 G3:.5 E3 r A2:.5 C#3:.5 E3:.5 G3:.5 A3 r", v=78, gate=.7)
    t.line("clarinet", "r:16 A5:.5 r:.5 A5:.5 r:.5 r:2 r:4 r:2 D5:.25 E5:.25 F5:.25 G5:.25 Bb5 r:2 C#5:.5 A4:.5 r", v=50, gate=.5); t.drums("wood", "x...o...x...o.o.", step=.25, v=50, times=8); t.drums("trimute", "....x.......x...", v=40, times=8); return t


RI = "G4:.5 C5:.5 D5:.5 E5:1.5 r:1 G5:.75 E5:.25 D5 C5:2 A4:.5 C5:.5 D5:.5 E5:1.5 D5:.5 C5:.5 D5:3 r:1"      # Rhode Island's melody


def hush():
    t = Tune(78, 16); t.line("musicbox", RI, v=74, up=12); t.line("celesta", RI, v=36, up=12)
    for b, c in enumerate("C G Am F".split()): [t.add("slowstr", b * 4, 3.9, n, 40) for n in chord(c, 55)]; [t.add("harp", b * 4 + i * .5, 1, n, 42) for i, n in enumerate((chord(c, 48) + chord(c, 60))[:6])]
    return t


def lonely():
    t = Tune(72, 16); t.line("clarinet", RI, v=66)
    for b, c in enumerate("C Em Am F".split()):
        for i, q in enumerate((0, 1, 2, 3)): [t.add("piano", b * 4 + q, .9, n, 40) for n in (chord(c, 48)[:1] if q == 0 else chord(c, 60))]
        t.add("cello", b * 4, 3.8, root(c, 36), 46)
    return t


def danger():
    t = Tune(150, 32); ch = "Cm Cm Ab G7 Cm Cm Fm G7".split()
    for b, c in enumerate(ch):
        r = root(c, 36)
        for q in range(8): t.add("cello", b * 4 + q * .5, .4, r + (0, 0, 12, 0, 7, 0, 8 if c.endswith("m") else 10, 7)[q], 84); t.add("strings", b * 4 + q * .5, .3, r + 12, 52)
        t.add("timpani", b * 4, .8, r if r < 48 else r - 12, 96); t.add("timpani", b * 4 + 2.5, .4, r if r < 48 else r - 12, 74); [t.add("brass", b * 4, .5, n, 84) for n in chord(c, 55)]; [t.add("trem", b * 4, 3.9, n, 46) for n in chord(c, 67)]
    t.line("horn", "C4:1.5 D4:.5 Eb4:2 G4:3 r Ab4:1.5 G4:.5 F4:2 D4:2 G4:2 C5:1.5 Bb4:.5 Ab4:2 G4:3 r F4:1.5 G4:.5 Ab4 F4 G4:2 B3:2", v=88); t.drums("snare", "x.xxx.xxx.xxxxxx", v=46, times=8); t.drums("crash", "X" + "." * 15, step=1, v=70, times=2); t.drums("tom3", "X..x..x.", step=.5, v=78, times=8); return t


def star():
    t = Tune(112, 16, .16); t.line("slap", "E2:.75 E2:.25 r:.5 G2:.5 A2:.5 r:.5 B2:.5 D3:.5 E3:.5 r:.5 D3:.5 B2:.5 A2:.5 G2:.5 E2 " * 2, v=96, gate=.7); t.line("sax", "r:.5 B4:.5 D5:.5 E5:1.5 r G5:.5 E5:.5 D5:.5 B4:.5 E5:1.5 r:.5 r:.5 B4:.5 D5:.5 E5 G5:.5 A5 G5:.5 E5:.5 D5:.5 B4:.5 A4:.5 B4 r:.5", v=88)
    for b in range(4): [t.add("vibes", b * 4 + q, .4, n, 44) for q in (1.5, 3.5) for n in chord("Em7", 62)]
    t.drums("clap", "....x.......x...", v=78, times=4); t.drums("hat", "x.xxx.xxx.xxx.xx", v=50, times=4); t.drums("kick", "X.....x.x.......", v=92, times=4); return t


def quick():
    t = Tune(176, 32); ch = "C C G7 G7 G7 G7 C C".split()
    for b, c in enumerate(ch):
        r = root(c, 36)
        for q in (0, 2): t.add("tuba", b * 4 + q, .6, r + (0 if q == 0 else -5), 86)
        for q in (1, 3): [t.add("banjo", b * 4 + q, .4, n, 60) for n in chord(c, 60)]
    t.line("xylo", "G5:.5 A5:.5 G5:.5 E5:.5 C5 E5 G5:.5 A5:.5 G5:.5 E5:.5 C5:2 F5:.5 G5:.5 F5:.5 D5:.5 B4 D5 F5:.5 G5:.5 F5:.5 D5:.5 B4:2 G5:.5 F#5:.5 G5:.5 A5:.5 B5:.5 A5:.5 G5:.5 F5:.5 E5:.5 F5:.5 G5:.5 F5:.5 D5 B4 C5:.5 E5:.5 G5:.5 E5:.5 C6 G5 C6 G5 C6 r", v=94, gate=.6); t.drums("snare", "..x...xx", step=.5, v=58, times=8); t.drums("bigdrum", "X...x...", step=.5, v=76, times=8); t.drums("wood", "x.x.x.x.", step=.5, v=46, times=8); return t


def anthem():
    t = Tune(84, 16); t.line("horn", "C4 F4:1.5 G4:.5 A4 C5:3 A4 Bb4:1.5 A4:.5 G4 D4 F4:3 r", v=82); t.line("strings", "C5 F5:1.5 G5:.5 A5 C6:3 A5 Bb5:1.5 A5:.5 G5 D5 F5:3 r", v=74)
    for b, c in enumerate("F F Bb F".split()): [t.add("choir", b * 4, 3.9, n, 56) for n in chord(c, 57)]; t.add("cello", b * 4, 3.9, root(c, 36), 66); t.add("timpani", b * 4, 1, root(c, 36), 60)
    t.line("harp", "F3:.25 A3:.25 C4:.25 F4:.25 A4:.25 C5:.25 F5:.25 A5:.25", v=60); return t


def beach():
    t = Tune(104, 16)
    for b, c in enumerate("C F G7 C".split()):
        for q, u in ((0, 0), (1, 1), (1.5, 1), (2.5, 1), (3, 1), (3.5, 1)): [t.add("nylon", b * 4 + q + i * .02, .35, n, 66 if u else 74) for i, n in enumerate(chord(c, 60))]
        t.add("bass", b * 4, 1.4, root(c, 36), 78); t.add("bass", b * 4 + 2.5, 1.2, root(c, 36) + (7 if root(c, 36) < 41 else -5), 70)
    t.line("steeldrum", "E5:.5 G5:.5 r:.5 G5:.5 A5:.5 G5:.5 E5 F5:.5 A5:.5 r:.5 C6:.5 A5:.5 F5:.5 A5 G5:.5 B5:.5 r:.5 D6:.5 B5:.5 G5:.5 F5 E5:.5 G5:.5 C6 G5:.5 E5:.5 C5", v=80, gate=.8); t.drums("shaker", "xoxoxoxoxoxoxoxo", v=48, times=4); t.drums("claves", "x..x..x...x.x...", v=50, times=4); return t


def march():
    t = Tune(132, 16); t.line("piccolo", "C6:.75 D6:.25 E6:.5 E6:.5 F6:.5 E6:.5 D6 E6:.75 F6:.25 G6:.5 G6:.5 A6:.5 G6:.5 F6 G6:.5 E6:.5 C6:.5 E6:.5 D6:.5 B5:.5 G5 C6 C6:.5 C6:.5 C6:2", v=78, gate=.8); t.line("tuba", "C3 G2 C3 G2 C3 E3 G2 G2 C3 G2 G2 B2 C3 G2 C3 r", v=84, gate=.6); t.drums("snare", "X.xxX.xxX.xxXxxx", v=66, times=4); t.drums("bigdrum", "X...X...X...X...", v=84, times=4); return t


def hope():
    t = Tune(96, 32); ch = "C G Am F C G F G".split()
    for b, c in enumerate(ch):
        a = chord(c, 48) + chord(c, 60)
        for q in range(8): t.add("piano", b * 4 + q * .5, .6, (a + a)[(0, 2, 3, 4, 5, 4, 3, 2)[q]], 58 + b * 2)
        [t.add("slowstr", b * 4, 3.95, n, 44 + b * 4) for n in chord(c, 60)]; t.add("cello", b * 4, 3.9, root(c, 36), 56 + b * 3)
        if b > 3: [t.add("horn", b * 4, 3.8, n, 52 + b * 2) for n in chord(c, 55)]; t.add("timpani", b * 4, 1, root(c, 36), 60 + b * 3)
    t.line("violin", RI, v=78, up=12); t.line("violin", RI, 16, v=88, up=12); t.line("flute", RI, 16, v=70, up=12); t.drums("hat", "x.x.x.x.", 16, .5, 34, 4); t.drums("tom3", "......xxxxxxxxxx", 28, .25, 60); return t


def triumph():
    t = Tune(144, 32); ch = "C G Am F C G F G".split()
    for b, c in enumerate(ch):
        r = root(c, 36)
        for q in range(8): t.add("cello", b * 4 + q * .5, .4, r + (12 if q % 2 else 0), 82)
        for q in range(16): t.add("strings", b * 4 + q * .25, .22, (chord(c, 67) + [chord(c, 67)[0] + 12])[q % 4], 56)
        [t.add("brass", b * 4 + q, .7, n, 78) for q in (0, 1.5, 3) for n in chord(c, 55)]; t.add("timpani", b * 4, .9, r, 92); t.add("timpani", b * 4 + 3, .5, r, 74); [t.add("choir", b * 4, 3.9, n, 60) for n in chord(c, 60)]
    t.line("trumpet", RI, v=98); t.line("horn", RI, v=88); t.line("trumpet", RI, 16, v=102); t.line("violin", RI, 16, v=88, up=12); t.line("piccolo", RI, 16, v=60, up=24); t.drums("snare", "x.xxx.xxX.xxx.xx", v=60, times=8); t.drums("bigdrum", "X...X...", step=.5, v=92, times=8); t.drums("crash", "X" + "." * 15, step=1, v=84, times=2); return t


def empty():
    t = Tune(60, 16); [t.add("slowstr", 0, 15.8, n, 42) for n in (36, 43, 51)]; t.line("bassoon", "r:4 G2:3 r:1 r:4 C2:3 r:1", v=54); t.drums("wood", "x...", step=.5, v=34, times=8); return t


def title():
    t = Tune(132, 8); t.drums("snare", "xxxxxxxx", 0, .125, 78); t.line("trumpet", "r C5:.33 C5:.33 C5:.34 F5 A5:.5 C6:2.2", v=104, gate=.9); t.line("trombone", "r C4:.33 C4:.33 C4:.34 A3+C4 C4+F4:.5 F3+A3+C4:2.2", v=94); t.line("tuba", "r:2 F2 C2:.5 F1:2.2", v=104); t.line("hit", "r:3.5 F4:1", v=80); t.line("glock", "r:3.5 C7:.25 F7:.25 A7:.25 C8:1", v=80); t.drums("crash", "X", 3.5, 1, 100); t.drums("bigdrum", "X.X", 2, .75, 100); return t


def end():
    t = sports(); t.beats = 32; return t


TUNES = {f.__name__: f for f in (sports, party, sneaky, hush, lonely, danger, star, quick, anthem, beach, march, hope, triumph, empty, title, end)}
ONCE = {"title"}


def var(x):
    b = [x & 127]
    while x > 127: x >>= 7; b.insert(0, x & 127 | 128)
    return bytes(b)


PAN = {"trombone": 80, "horn": 48, "trumpet": 58, "piccolo": 84, "violin": 44, "strings": 60, "cello": 76, "clarinet": 52, "bassoon": 74, "harp": 40, "glock": 86}


def midi(parts):
    """one MIDI file for many tunes: parts = [(tune, start second, seconds, off, play once)]"""
    TPS = 1920; ev = []                                     # ticks a second (960 a beat at 120 beats a minute)
    for t, t0, dur, off, once in parts:
        spb = 60 / t.bpm; ins = sorted({e[0] for e in t.ev if e[0] != "drum"}); chan = {n: i + (i > 8) for i, n in enumerate(ins)}; chan["drum"] = 9; stop = t0 + dur; at = max(0, int((t0 - .004) * TPS))
        for n, c in chan.items():
            if n != "drum": ev.append((at, 0, bytes([0xC0 | c, P[n]])))
            ev += [(at, 0, bytes([0xB0 | c, 10, PAN.get(n, 64)])), (at, 0, bytes([0xB0 | c, 91, 58]))]
        reps = 1 if once else int(np.ceil((dur - off) / (t.beats * spb)) + 1); E = [(e[0], e[1] + k * t.beats, e[2], e[3], e[4]) for k in range(reps) for e in t.ev]
        if off > .2: E += [("drum", (-off + i * off / 6) / spb, .1, D["snare"], 40 + i * 10) for i in range(6)]
        for i, a, d, n, v in E:
            if t.swing and abs(a * 2 % 1) < .01 and int(a * 2) % 2: a += t.swing
            s = t0 + off + a * spb
            if s >= stop - .02 or s < t0 - .001: continue
            c = chan[i]; T0 = int(s * TPS); ev += [(T0, 2, bytes([0x90 | c, n & 127, int(v)])), (max(T0 + 20, int(min(s + d * spb, stop) * TPS)), 1, bytes([0x80 | c, n & 127, 0]))]
    b = b"\x00\xff\x51\x03" + (500000).to_bytes(3, "big"); last = 0
    for a, _, e in sorted(ev, key=lambda e: (e[0], e[1])): b += var(a - last) + e; last = a
    b += b"\x00\xff\x2f\x00"; return b"MThd" + struct.pack(">IHHH", 6, 0, 1, 960) + b"MTrk" + struct.pack(">I", len(b)) + b


def play(data, dur):
    d = os.path.join(tempfile.gettempdir(), "score-cache"); os.makedirs(d, exist_ok=True); f = os.path.join(d, hashlib.md5(data + str(SF).encode()).hexdigest())
    if not os.path.exists(f + ".wav"):
        open(f + ".mid", "wb").write(data); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", str(SR), "-o", "synth.reverb.room-size=0.55", "-o", "synth.polyphony=256", "-F", f + ".part.wav", SF, f + ".mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); os.replace(f + ".part.wav", f + ".wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f + ".wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); n = int(dur * SR); return x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2))])


def timeline(parts, total):
    """the whole score in one go: parts = [(mood, start, seconds, off)]"""
    return play(midi([(TUNES[n](), a, d, off, n in ONCE) for n, a, d, off in parts]), total)


def bits(specs):
    """short played effects, all recorded in one go: {key: (notes, seconds)} -> {key: sound}"""
    parts, at, where = [], .1, {}
    for k, (N, d) in specs.items():
        t = Tune(60, d)
        for i, a, l, n, v in N: t.add(i, a, l, D[n] if i == "drum" else m(n), v)
        parts.append((t, at, d, 0, True)); where[k] = (at, d); at += d + .7
    if not parts: return {}
    x = play(midi(parts), at + .5); return {k: x[int(a * SR):int((a + d + .5) * SR)] for k, (a, d) in where.items()}


if __name__ == "__main__":
    import sys; out = sys.argv[1]; os.makedirs(out, exist_ok=True); N = sys.argv[2:] or list(TUNES); x = timeline([(n, i * 15, 14 if n != "title" else 3, 0) for i, n in enumerate(N)], len(N) * 15)
    for i, n in enumerate(N): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{out}/{n}.mp3"], input=x[i * 15 * SR:(i * 15 + 14) * SR].astype(np.float32).tobytes(), check=True)
