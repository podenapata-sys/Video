#!/usr/bin/env python3
"""Fit each scene section from build/timeline.json -> build/fit/<id>.mp4 (1080x1920, 30 fps, silent).
A section is a program of pieces: {"clip", "a", "b", "speed"} (source range a..b of scenes/<clip>.mp4 at that speed) or
{"hold": seconds} (freeze the previous frame) or {"hold_first": seconds} (freeze the next piece's first frame).
Slowdowns (< 0.99x) are frame-interpolated with minterpolate (mci) at source resolution; everything else is retimed and
resampled to 30 fps. Then lanczos upscale to 1080x1920 + unsharp 5:5:0.5. Optional per-scene "zoom": {"s":1.16,"ax":0,"ay":1}
scales the frame and keeps the anchor corner (0,1 = bottom-left). Each file carries HEAD s of the first frame before the
section and TAIL s of the last frame after it, so dissolves can overlap. Usage: fit.py [scene ids...]"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
HEAD = TAIL = 0.5
OUT = ROOT / "build/fit"; OUT.mkdir(parents=True, exist_ok=True)
TMP = ROOT / "build/fit/tmp"; TMP.mkdir(exist_ok=True)

def piece(p, i, sid):
    o = TMP / f"{sid}_{i}.mp4"
    a, b, r = p["a"], p["b"], p["speed"]
    if r < 0.99:
        tf = f"setpts=(PTS-STARTPTS)/{r},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    else:
        tf = f"setpts=(PTS-STARTPTS)/{r},fps=30"
    n = round((b - a) / r * 30)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(ROOT / f"scenes/{p['clip']}.mp4"),
                    "-vf", tf + ",format=yuv420p", "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast", str(o)], check=True)
    return o, n

def fit(s):
    sid = s["id"]
    files, total = [], 0
    pend_first = 0.0
    for i, p in enumerate(s["prog"]):
        if "hold_first" in p:
            pend_first += p["hold_first"]; continue
        if "hold" in p:
            files.append(("hold", round(p["hold"] * 30))); continue
        o, n = piece(p, i, sid)
        if pend_first:
            files.append(("holdfirst", round(pend_first * 30), o)); pend_first = 0.0
        files.append(("file", n, o))
    # concat: build one filtergraph
    inputs, chains, labels = [], [], []
    k = 0
    for f in files:
        if f[0] == "file":
            inputs += ["-i", str(f[2])]; chains.append(f"[{k}:v]null[p{len(labels)}]"); labels.append(f"[p{len(labels)}]"); k += 1
        elif f[0] == "holdfirst":
            inputs += ["-i", str(f[2])]
            chains.append(f"[{k}:v]trim=end_frame=1,setpts=N/30/TB,tpad=stop_mode=clone:stop=" + str(f[1] - 1) + f"[p{len(labels)}]"); labels.append(f"[p{len(labels)}]"); k += 1
    # holds after a file: extend previous label with tpad
    out_labels = []
    li = 0
    for f in files:
        if f[0] in ("file", "holdfirst"):
            out_labels.append(labels[li]); li += 1
        else:
            prev = out_labels.pop()
            nl = f"[h{len(chains)}]"; chains.append(f"{prev}tpad=stop_mode=clone:stop={f[1]}{nl}"); out_labels.append(nl)
    sec_frames = round(s["len"] * 30)
    z = s.get("zoom")
    zf = ""
    if z:
        W, H = round(720 * z["s"] / 2) * 2, round(1280 * z["s"] / 2) * 2
        x, y = round((W - 720) * z.get("ax", 0.5)), round((H - 1280) * z.get("ay", 0.5))
        zf = f"scale={W}:{H}:flags=lanczos,crop=720:1280:{x}:{y},"
    head, tail = round(HEAD * 30), round(TAIL * 30)
    chains.append("".join(out_labels) + f"concat=n={len(out_labels)}:v=1:a=0,setpts=N/30/TB,{zf}"
                  f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,"
                  f"tpad=start_mode=clone:start={head}:stop_mode=clone:stop={tail + sec_frames},format=yuv420p[v]")
    n_out = head + sec_frames + tail
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", "[v]", "-frames:v", str(n_out),
                    "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", "15", str(OUT / f"{sid}.mp4")], check=True)
    got = sum(f[1] for f in files)
    print(f"{sid}: program {got} f ({got / 30:.2f} s) for section {sec_frames} f ({s['len']:.2f} s) "
          f"{'SHORT -> frozen tail' if got < sec_frames else ''}")

want = set(sys.argv[1:])
for s in TL["scenes"]:
    if not want or s["id"] in want:
        fit(s)
