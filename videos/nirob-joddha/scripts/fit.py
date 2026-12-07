#!/usr/bin/env python3
"""Render each scene's fitted section from build/timeline.json -> build/fit/sNN.mp4 (1080x1920, 30 fps, silent).
Each file carries HEAD s before the cut and TAIL s after the scene end (frozen frames where the source runs out), so dissolves
can overlap. The hold zoom (1.0->1.04) is animated in the composition."""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
HEAD = TAIL = 0.3
out = ROOT / "build/fit"; out.mkdir(exist_ok=True)
for s in TL["scenes"]:
    r, o = s["speed"], s["offset"]
    src0 = o - HEAD * r                       # source time at the start of the file
    pre = max(0.0, -src0)                     # frozen frames before the source starts
    n = round((s["len"] + HEAD + TAIL) * 30)
    vf = (f"setpts=(PTS-STARTPTS)/{r},fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,"
          f"tpad=start_mode=clone:start_duration={pre:.3f}:stop_mode=clone:stop_duration=30,format=yuv420p")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, src0):.3f}", "-i", str(ROOT / f"scenes/{s['id']}.mp4"), "-vf", vf,
           "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "15", str(out / f"{s['id']}.mp4")]
    subprocess.run(cmd, check=True)
    print(s["id"], f"{n} frames, src {max(0, src0):.2f}s, speed {r}, pre-freeze {pre:.2f}s, hold {s['hold']:.2f}s")
# cold-open hook: s11 from just before Rafi's pat, hook length + TAIL (cut to s01 under the flash)
H = TL["hook"]
n = round((H["len"] + TAIL) * 30)
vf = "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration=5,format=yuv420p"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{H['src_start']:.3f}", "-i", str(ROOT / f"scenes/{H['src']}.mp4"), "-vf", vf,
                "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-g", "15", str(out / "hook.mp4")], check=True)
print("hook", f"{n} frames from {H['src']} @ {H['src_start']:.2f}s")
