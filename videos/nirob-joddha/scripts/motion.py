#!/usr/bin/env python3
"""Per-scene motion energy (mean abs frame difference, 24 fps, 90x160 gray) -> build/motion.json, for action-to-word sync."""
import json, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
out = {}
for n in range(1, 14):
    f = ROOT / f"scenes/s{n:02d}.mp4"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32)
    d = np.abs(np.diff(v, axis=0)).mean(axis=(1, 2))
    d = np.convolve(d, np.ones(5) / 5, mode="same")
    out[f"s{n:02d}"] = [round(float(x), 3) for x in d]
    top = np.argsort(d)[::-1][:3]
    print(f"s{n:02d} frames={len(v)} peaks(s)=" + ", ".join(f"{(i + 1) / 24:.2f}({d[i]:.1f})" for i in sorted(top)))
(ROOT / "build/motion.json").write_text(json.dumps(out))
