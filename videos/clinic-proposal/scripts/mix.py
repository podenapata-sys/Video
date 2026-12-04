#!/usr/bin/env python3
"""Mix -> build/mix.wav: Huzaifa VO (master) + the pack's synthesised bed (high-passed 100 Hz) 9 dB under the voice in pauses,
14 dB under speech, 5 dB under on the CTA tail; -14 LUFS, TP -1.5."""
import json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
SR = 48000
def dec(p, af="anull"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-af", af, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
fit = lambda x, n: np.vstack([x[:n], np.zeros((max(0, n - len(x)), 2), np.float32)])
rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
tl = json.loads((B / "timeline.json").read_text(encoding="utf-8"))
N = int(round(tl["total"] * SR))
voice = fit(dec(ROOT / "assets/vo.mp3"), N)
bed = fit(dec(B / "music.wav", "highpass=f=100"), N)
db = np.full(N, -9.0)
for l in tl["lines"]:
    db[int(max(0, l["start"] - 0.1) * SR):int((l["end"] + 0.1) * SR)] = -14.0
db[int((tl["lines"][-1]["end"] + 0.15) * SR):] = -5.0
k = int(0.25 * SR)
db = np.convolve(np.pad(db, (k, k), mode="edge"), np.ones(k) / k, mode="same")[k:-k]
speech = np.concatenate([voice[int(l["start"] * SR):int(l["end"] * SR)] for l in tl["lines"]])
bed = bed / rms(bed[int(SR):-int(3 * SR)]) * rms(speech) * (10 ** (db / 20))[:, None]
raw = B / "mix_raw.wav"
sf.write(raw, voice + bed, SR, subtype="FLOAT")
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
mm = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
norm = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
        f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"{norm},aresample={SR},apad=whole_len={N},atrim=end_sample={N}",
                "-ar", str(SR), "-ac", "2", str(B / "mix.wav")], check=True)
raw.unlink()
print("mix.wav", tl["total"])
