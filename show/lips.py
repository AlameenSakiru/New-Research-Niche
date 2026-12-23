#!/usr/bin/env python3
"""python3 show/lips.py "videos/video 1"  -> voices/durations.json (how long each line is) and voices/lips.json (mouth movement, 30 a second).
Lines that are not recorded yet get an estimate, so the picture can be built before the last voices are ready."""
import json, os, re, sys, concurrent.futures as cf, numpy as np
import voices as v
folder = sys.argv[1]; D = os.path.join(folder, "voices"); L = v.lines(folder)
def one(l):
    f = f"{D}/{l['id']}.flac"
    if not os.path.exists(f): return l, None, None
    x = v.load(f); n = 1600; e = np.array([np.sqrt((x[j:j + n] ** 2).mean()) for j in range(0, len(x), n)]); top = np.percentile(e, 93) + 1e-6
    return l, len(x) / 48000, [round(float(min(1, max(0, q / top - .06))), 2) for q in e]
with cf.ThreadPoolExecutor(8) as p: R = list(p.map(one, L))
rate = {}                                       # seconds per letter, measured on the lines each character already has
for l, d, _ in R:
    if d: rate.setdefault(l["who"], []).append(d / len(l["text"]))
dur, lips, miss = {}, {}, []
for l, d, e in R:
    if d: dur[l["id"]] = round(d, 3); lips[l["id"]] = e
    else:
        k = {"D.C.": .115, "TEXAS": .092, "CALIFORNIA": .078}.get(l["who"]) or float(np.median(rate.get(l["who"], [.09])))
        dur[l["id"]] = round(max(.7, len(l["text"]) * k + .18 * len(re.findall(r"[.!?…]+ ", l["text"]))), 3); miss.append(l["id"])
json.dump(dur, open(D + "/durations.json", "w")); json.dump(lips, open(D + "/lips.json", "w"))
print(f"{len(L) - len(miss)} real voices, {len(miss)} estimated; {sum(dur.values()):.0f} seconds of speech in all")
