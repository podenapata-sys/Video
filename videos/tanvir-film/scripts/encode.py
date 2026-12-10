#!/usr/bin/env python3
"""Encode once from the master render (out/master/render-master.mp4, CRF 10) + build/mix.wav:
  out/master/tanvir-film-9x16-crf16.mp4     H.264 High, CRF 16, preset slow, 24 fps CFR, GOP 48 (fixed 2 s), yuv420p, bt709, +faststart
  out/master/tanvir-film-9x16-fb20M.mp4      same, 2-pass ~20 Mbps (Facebook upload: leaves headroom for its re-compression)
  out/tanvir-film-9x16.mp4                   git copy, same settings, 2-pass sized to stay under 95 MB
Audio: build/mix.wav (already -14 LUFS / TP -1.4) -> AAC-LC 320 kb/s 48 kHz, so the audio is encoded exactly once too."""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
FPS, TOTAL = TL["fps"], TL["total"]
M = ROOT / "out/master/render-master.mp4"
tag = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space,pix_fmt",
                      "-of", "csv=p=0", str(M)], capture_output=True, text=True).stdout.strip()
# the renderer's RGB->YUV step: honour its tag; untagged/601 sources get converted to the bt709 matrix
inm = "bt709" if "bt709" in tag else "bt601"
VF = (f"scale=in_color_matrix={inm}:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos,fps={FPS},format=yuv420p")
COMMON = ["-map", "0:v:0", "-map", "1:a:0", "-vf", VF, "-c:v", "libx264", "-profile:v", "high", "-preset", "slow",
          "-g", str(2 * FPS), "-keyint_min", str(2 * FPS), "-sc_threshold", "0", "-r", str(FPS), "-fps_mode", "cfr",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
          "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", f"{TOTAL:.4f}", "-movflags", "+faststart"]
IN = ["-i", str(M), "-i", str(ROOT / "build/mix.wav")]
def run(args): subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)
def two_pass(rate, out, maxrate=None):
    log = str(ROOT / "build/x264pass")
    extra = ["-b:v", rate] + (["-maxrate", maxrate, "-bufsize", maxrate] if maxrate else [])
    run([*IN, *COMMON, *extra, "-pass", "1", "-passlogfile", log, "-an", "-f", "mp4", "/dev/null"])
    run([*IN, *COMMON, *extra, "-pass", "2", "-passlogfile", log, str(out)])
print("master tag:", tag, "-> matrix in", inm)
run([*IN, *COMMON, "-crf", "16", str(ROOT / "out/master/tanvir-film-9x16-crf16.mp4")])
two_pass("20M", ROOT / "out/master/tanvir-film-9x16-fb20M.mp4", maxrate="25M")
size = (ROOT / "out/master/tanvir-film-9x16-crf16.mp4").stat().st_size
git = ROOT / "out/tanvir-film-9x16.mp4"
if size < 95e6:
    subprocess.run(["cp", str(ROOT / "out/master/tanvir-film-9x16-crf16.mp4"), str(git)], check=True)
else:
    vk = int((93e6 * 8 / TOTAL - 330e3) / 1000)                    # fill ~93 MB
    two_pass(f"{vk}k", git)
for f in [ROOT / "out/master/tanvir-film-9x16-crf16.mp4", ROOT / "out/master/tanvir-film-9x16-fb20M.mp4", git]:
    print(f.name, f"{f.stat().st_size / 1e6:.1f} MB")
