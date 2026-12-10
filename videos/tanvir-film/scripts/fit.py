#!/usr/bin/env python3
"""Fit each scene section from build/timeline.json -> build/fit/<id>.mp4 (1080x1920, 24 fps CFR, bt709 tv range, silent).
A section is a program of pieces: {"clip", "a", "b", "speed"} (source range a..b of scenes/<clip>.mp4 at that speed) or
{"hold": seconds} (freeze the previous frame) or {"hold_first": seconds} (freeze the next piece's first frame).
Every piece is first deflickered + lightly temporal-denoised at source resolution (DENOISE; spatial 0 keeps cartoon lines).
Speed changes (not 1.0x) use motion-compensated interpolation (MI, scd=fdiff) unless the piece says "mode":"repeat"
(plain frame repetition). 1.0x pieces pass through frame for frame (source is 24 fps). Then one lanczos resample to
1080x1920 (bt601 -> bt709 matrix, tv range kept) + unsharp 5:5:0.5 and an optional per-scene grade from build/grade.json. Optional per-scene "zoom": {"s":1.16,"ax":0,"ay":1}
scales the frame and keeps the anchor corner (0,1 = bottom-left). Each file carries HEAD s of the first frame before the
section and TAIL s of the last frame after it, so dissolves can overlap. Usage: fit.py [scene ids...]"""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
HEAD = TAIL = 0.5
FPS = TL["fps"]
DENOISE = {"default": "deflicker=mode=pm:size=5,hqdn3d=0:0:3:3",
           "s08": "deflicker=mode=pm:size=5,hqdn3d=0:0:2:2"}   # 3:3 softened s08's moving glow beam; 2:2 keeps it crisp
MI = f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff"
GP = ROOT / "build/grade.json"
GRADE = json.loads(GP.read_text()) if GP.exists() else {}
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
OUT = ROOT / "build/fit"; OUT.mkdir(parents=True, exist_ok=True)
TMP = ROOT / "build/fit/tmp"; TMP.mkdir(exist_ok=True)

def piece(p, i, sid):
    a, b, r = p["a"], p["b"], p["speed"]
    dn = DENOISE.get(sid, DENOISE["default"])
    key = hashlib.md5(json.dumps([p, dn, MI, FPS], sort_keys=True).encode()).hexdigest()[:10]
    o = TMP / f"{sid}_{i}_{key}.mp4"                 # cached: re-grading a scene does not re-interpolate it
    n = round((b - a) / r * FPS)
    if o.exists():
        return o, min(n, int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                                             "stream=nb_read_frames", "-of", "csv=p=0", str(o)], capture_output=True, text=True).stdout.strip() or 0))
    # denoise needs a few frames of context on both sides: decode 0.5 s around the range, trim after
    pre = min(a, 0.5)
    trim = f"trim=start={pre:.4f},setpts=PTS-STARTPTS"
    if abs(r - 1) < 0.005:
        tf = f"{trim},fps={FPS}"
    elif p.get("mode") == "repeat":
        tf = f"{trim},setpts=PTS/{r},fps={FPS}:round=down"
    else:
        tf = f"{trim},setpts=PTS/{r},{MI}"
    n = round((b - a) / r * FPS)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - pre:.4f}", "-t", f"{b - a + pre + 0.5:.4f}", "-i", str(ROOT / f"scenes/{p['clip']}.mp4"),
                    "-vf", f"{dn},{tf},format=yuv420p", "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "10", "-preset", "fast",
                    "-r", str(FPS), str(o)], check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                              "-of", "csv=p=0", str(o)], capture_output=True, text=True).stdout.strip() or 0)
    if got < n:
        print(f"  {sid} piece {i}: {got}/{n} frames from source, last frame cloned")
    return o, got

def fit(s):
    sid = s["id"]
    files, total = [], 0
    pend_first = 0.0
    for i, p in enumerate(s["prog"]):
        if "hold_first" in p:
            pend_first += p["hold_first"]; continue
        if "hold" in p:
            files.append(("hold", round(p["hold"] * FPS))); continue
        o, n = piece(p, i, sid)
        if pend_first:
            files.append(("holdfirst", round(pend_first * FPS), o)); pend_first = 0.0
        files.append(("file", n, o))
    # concat: build one filtergraph
    inputs, chains, labels = [], [], []
    k = 0
    for f in files:
        if f[0] == "file":
            inputs += ["-i", str(f[2])]; chains.append(f"[{k}:v]null[p{len(labels)}]"); labels.append(f"[p{len(labels)}]"); k += 1
        elif f[0] == "holdfirst":
            inputs += ["-i", str(f[2])]
            chains.append(f"[{k}:v]trim=end_frame=1,setpts=N/{FPS}/TB,tpad=stop_mode=clone:stop=" + str(f[1] - 1) + f"[p{len(labels)}]"); labels.append(f"[p{len(labels)}]"); k += 1
    # holds after a file: extend previous label with tpad
    out_labels = []
    li = 0
    for f in files:
        if f[0] in ("file", "holdfirst"):
            out_labels.append(labels[li]); li += 1
        else:
            prev = out_labels.pop()
            nl = f"[h{len(chains)}]"; chains.append(f"{prev}tpad=stop_mode=clone:stop={f[1]}{nl}"); out_labels.append(nl)
    sec_frames = round(s["len"] * FPS)
    z = s.get("zoom")                               # static zoom: one lanczos resample straight to the zoomed 1080p frame
    W, H, zc = 1080, 1920, ""
    if z:
        W, H = round(1080 * z["s"] / 2) * 2, round(1920 * z["s"] / 2) * 2
        x, y = round((W - 1080) * z.get("ax", 0.5)), round((H - 1920) * z.get("ay", 0.5))
        zc = f"crop=1080:1920:{x}:{y},"
    g = GRADE.get(sid)                              # brightness/contrast match: y' = (y - m) * k + m + d
    gf = f"lutyuv=y='clip((val-{g['m']})*{g['k']}+{g['m']}+{g['d']},16,235)'," if g else ""
    head, tail = round(HEAD * FPS), round(TAIL * FPS)
    chains.append("".join(out_labels) + f"concat=n={len(out_labels)}:v=1:a=0,setpts=N/{FPS}/TB,"
                  f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,{zc}{gf}unsharp=5:5:0.5,"
                  f"tpad=start_mode=clone:start={head}:stop_mode=clone:stop={tail + sec_frames},format=yuv420p[v]")
    n_out = head + sec_frames + tail
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", "[v]", "-frames:v", str(n_out),
                    "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", str(FPS // 2), "-r", str(FPS), *TAGS,
                    str(OUT / f"{sid}.mp4")], check=True)
    got = sum(f[1] for f in files)
    print(f"{sid}: program {got} f ({got / FPS:.2f} s) for section {sec_frames} f ({s['len']:.2f} s) "
          f"{'SHORT -> frozen tail' if got < sec_frames else ''}")

want = set(sys.argv[1:])
for s in TL["scenes"]:
    if not want or s["id"] in want:
        fit(s)

# s16 end-card background: a pre-blurred (gaussian sigma 4 px) and 15% darker copy, cross-faded in by opacity
if not want or "s16" in want:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{HEAD:.4f}", "-i", str(OUT / "s16.mp4"),
                    "-vf", "gblur=sigma=4,lutyuv=y='16+(val-16)*0.85':u='128+(val-128)*0.85':v='128+(val-128)*0.85',format=yuv420p",
                    "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-g", str(FPS // 2), "-r", str(FPS), *TAGS,
                    str(OUT / "s16_blur.mp4")], check=True)
    print("s16_blur: done")
