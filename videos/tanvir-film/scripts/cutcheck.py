#!/usr/bin/env python3
"""Frame-by-frame QA of a render -> build/qa/qa.json + strips.
1) Every cut: frames cut-2 .. cut+2 (5 frames) -> build/qa/cut_<scene>.jpg, luma mean per frame, the jump at the cut.
2) Every re-timed section (speed != 1.0): per-frame change series -> duplicated frames (judder) and spikes (bad
   interpolation / scene-change frames), plus a strip of the 8 frames around the biggest spike -> build/qa/slow_<scene>.jpg.
3) Whole film: frame-to-frame luma pumping (deviation from a 9-frame moving average) above 2 levels, by timestamp.
Usage: cutcheck.py <render.mp4>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
FPS = TL["fps"]; S = TL["scenes"]
src = sys.argv[1]
QA = ROOT / "build/qa"; QA.mkdir(parents=True, exist_ok=True)
info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src],
                      capture_output=True, text=True).stdout.strip().split(",")
W, H = int(info[0]), int(info[1])
w, h = 180, 320
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
Y = (fr[..., 0] * 0.2126 + fr[..., 1] * 0.7152 + fr[..., 2] * 0.0722)
ymean = Y.mean((1, 2))
diff = np.abs(np.diff(Y, axis=0)).mean((1, 2))          # mean abs change frame k -> k+1
N = len(fr)
tc = lambda k: f"{int(k / FPS // 60)}:{k / FPS % 60:05.2f}"
out = {"frames": N, "cuts": [], "retimed": [], "pumping": []}
def strip(ks, name):
    ims = [Image.fromarray(fr[k]) for k in ks if 0 <= k < N]
    s = Image.new("RGB", (w * len(ims) + 4 * (len(ims) - 1), h), "#000")
    for i, im in enumerate(ims): s.paste(im, (i * (w + 4), 0))
    s.save(QA / name, quality=85)
for s in S[1:]:
    k = round(s["cut"] * FPS)
    ks = list(range(k - 2, k + 3))
    strip(ks, f"cut_{s['id']}.jpg")
    out["cuts"].append({"scene": s["id"], "t": tc(k), "frame": k, "xin": s.get("xin", 0),
                        "luma": [round(float(ymean[x]), 1) for x in ks if x < N],
                        "jump": round(float(ymean[k] - ymean[k - 1]), 1),
                        "change_in_window": [round(float(diff[x]), 1) for x in range(k - 2, k + 2) if x < N - 1]})
for s in S:
    sp = [p for p in s["prog"] if "clip" in p and abs(p["speed"] - 1) > 0.005]
    if not sp: continue
    k0, k1 = round(s["cut"] * FPS), round(s["end"] * FPS)
    t = s["cut"]; rng = []
    for p in s["prog"]:
        if "clip" not in p: t += p.get("hold", p.get("hold_first", 0)); continue
        d = (p["b"] - p["a"]) / p["speed"]
        if abs(p["speed"] - 1) > 0.005: rng.append((round(t * FPS) + 1, round((t + d) * FPS) - 1, p["speed"]))
        t += d
    for a, b, r in rng:
        dd = diff[a:b]
        med = float(np.median(dd)) if len(dd) else 0
        dup = [tc(a + i) for i, x in enumerate(dd) if x < 0.05 and med > 0.3]
        spk = [(a + i, float(x)) for i, x in enumerate(dd) if med > 0 and x > max(4 * med, med + 3)]
        kmax = int(a + np.argmax(dd)) if len(dd) else a
        strip(list(range(kmax - 3, kmax + 5)), f"slow_{s['id']}.jpg")
        out["retimed"].append({"scene": s["id"], "speed": r, "from": tc(a), "to": tc(b), "median_change": round(med, 2),
                               "duplicated_frames": dup, "spikes": [(tc(k), round(v, 1)) for k, v in spk],
                               "biggest_change": tc(kmax)})
cuts = {round(s["cut"] * FPS) for s in S}
for k in range(4, N - 4):
    m = ymean[k - 4:k + 5].mean()
    near_cut = any(abs(k - c) <= 8 for c in cuts)
    if abs(ymean[k] - m) > 2.0 and not near_cut:
        out["pumping"].append((tc(k), round(float(ymean[k] - m), 1)))
(QA / "qa.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"{N} frames ({N / FPS:.2f} s at {FPS} fps)")
for c in out["cuts"]: print(f"cut {c['scene']:7} {c['t']} xin {c['xin']:2}  luma {c['luma']}  jump {c['jump']:+.1f}")
for r in out["retimed"]: print(f"retimed {r['scene']:7} @{r['speed']} {r['from']}-{r['to']} med {r['median_change']} dup {len(r['duplicated_frames'])} spikes {r['spikes']}")
print("pumping (>2 levels, away from cuts):", out["pumping"][:40], "..." if len(out["pumping"]) > 40 else "")
