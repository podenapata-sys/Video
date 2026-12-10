#!/usr/bin/env python3
"""Brightness/contrast match across cuts inside one location -> build/grade.json (read by fit.py).
For each pair (left, right) the last 6 frames of `left` and the first 6 frames of `right` (section frames, HEAD/TAIL excluded)
are measured on the fitted 1080p clips (luma mean and 10th/90th percentile). The right clip gets
y' = (y - m) * k + m + d so its opening frames match the left clip's closing frames; chains (s05 -> s06 -> s07) accumulate.
Corrections are clamped (|d| <= 12 levels, k 0.9..1.1) and skipped when the jump is under 1.5 levels.
Usage: grade.py [--measure]   (--measure only prints the boundary numbers of the current fit, no changes)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
SC, FPS, HEAD = TL["sc"], TL["fps"], 0.5
PAIRS = [("s01", "s02"), ("s05", "s06"), ("s06", "s07"), ("s08", "s09")]
GP = ROOT / "build/grade.json"

def stats(sid, f0, n=6):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / f"build/fit/{sid}.mp4"), "-vf",
                          f"select='between(n,{f0},{f0 + n - 1})',signalstats,metadata=print:file=/dev/stdout", "-f", "null", "-"],
                         capture_output=True, text=True).stdout
    v = {k: [] for k in ("YAVG", "YLOW", "YHIGH")}
    for line in out.splitlines():
        for k in v:
            if line.startswith(f"lavfi.signalstats.{k}="): v[k].append(float(line.split("=")[1]))
    return {k: sum(x) / len(x) for k, x in v.items()}

def ends(sid):
    h = round(HEAD * FPS); n = round(SC[sid]["len"] * FPS)
    return stats(sid, h + n - 6), stats(sid, h)

GROUPS = [["s01", "s02"], ["s05", "s06", "s07"], ["s08", "s09"], ["s14"]]   # same location, cut to cut

if __name__ == "__main__":
    # Mean luma at a cut mostly follows content (a lit laptop, the card's glow), so it is reported, not forced.
    # What is matched is the shadow level (10th percentile): a clip whose blacks sit > 4 levels off its same-location
    # neighbours gets a contrast pivot on its own highlights (90th percentile): y' = (y - p90) * k + p90.
    res = {}
    for l, r in PAIRS:
        le, _ = ends(l); _, rs = ends(r); res[(l, r)] = (le, rs)
        print(f"{l}->{r}: left end Y {le['YAVG']:.1f} (p10 {le['YLOW']:.0f} p90 {le['YHIGH']:.0f})  right start Y {rs['YAVG']:.1f} "
              f"(p10 {rs['YLOW']:.0f} p90 {rs['YHIGH']:.0f})  mean jump {rs['YAVG'] - le['YAVG']:+.1f}  black-level jump {rs['YLOW'] - le['YLOW']:+.0f}")
    if "--measure" in sys.argv: sys.exit()
    grade = {}
    for g in GROUPS:
        for i, sid in enumerate(g):
            nb, own = [], []
            if i > 0: le, rs = res[(g[i - 1], sid)]; nb.append(le["YLOW"]); own.append(rs)
            if i + 1 < len(g): le, rs = res[(sid, g[i + 1])]; nb.append(rs["YLOW"]); own.append(le)
            if not nb: continue
            p10 = sum(o["YLOW"] for o in own) / len(own); p90 = sum(o["YHIGH"] for o in own) / len(own); tgt = sum(nb) / len(nb)
            if abs(p10 - tgt) > 4 and len(nb) == 2:            # only a clip that differs from both neighbours is the odd one out
                k = max(0.92, min(1.1, (p90 - tgt) / (p90 - p10)))
                grade[sid] = {"m": round(p90, 1), "k": round(k, 3), "d": 0}
                print(f"grade {sid}: black level {p10:.0f} vs neighbours {tgt:.0f} -> k {k:.3f} around {p90:.0f}")
    GP.write_text(json.dumps(grade, indent=1))
    print("grade:", grade)
