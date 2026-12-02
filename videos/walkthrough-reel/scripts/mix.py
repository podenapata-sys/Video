#!/usr/bin/env python3
"""Narration (master) + ElevenLabs bgm (assets/bgm.wav, looped with an equal-power crossfade) -> build/mix_<cut>.wav.
Bed sits ~9 dB under the voice in gaps and is ducked a further ~6 dB while the narrator speaks; lifts on the end card;
1 s fade in, 2 s fade out; two-pass loudnorm to -14 LUFS, TP -1.5. Usage: mix.py 55|30"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
SR = 48000
cut = sys.argv[1] if len(sys.argv) > 1 else "55"


def dec(p, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(p), "-vn"] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
tl = json.loads((B / f"timeline_{cut}.json").read_text(encoding="utf-8"))
N = int(round(tl["total"] * SR))
voice = dec(B / f"voice_{cut}.wav")[:N]
voice = np.vstack([voice, np.zeros((N - len(voice), 2), np.float32)])
m = dec(ROOT / "assets/bgm.wav", "highpass=f=90")
xf, bed = int(2.0 * SR), m.copy()
while len(bed) < N:
    r = np.linspace(0, np.pi / 2, xf)[:, None]
    bed = np.vstack([bed[:-xf], bed[-xf:] * np.cos(r) + m[:xf] * np.sin(r), m[xf:]])
bed = bed[:N].copy()
# speech mask from the caption word times (merged, padded)
db = np.full(N, -9.0)
for w in tl["words"]:
    db[int(max(0, w["start"] - 0.15) * SR):int(min(tl["total"], w["end"] + 0.25) * SR)] = -15.0
db[int((tl["talk"] - 0.2) * SR):] = -5.0
k = int(0.25 * SR)
db = np.convolve(np.pad(db, (k, k), mode="edge"), np.ones(k) / k, mode="same")[k:-k]
speech = np.concatenate([voice[int(w["start"] * SR):int(w["end"] * SR)] for w in tl["words"]])
bed = bed / rms(bed) * rms(speech) * (10 ** (db / 20))[:, None]
fi, fo = int(1.0 * SR), int(2.0 * SR)
bed[:fi] *= np.linspace(0, 1, fi)[:, None]
bed[-fo:] *= np.linspace(1, 0, fo)[:, None]
raw = B / f"mix_raw_{cut}.wav"
sf.write(raw, voice + bed, SR, subtype="FLOAT")
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
mm = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
norm = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}:"
        f"measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"{norm},aresample={SR},apad=whole_len={N},atrim=end_sample={N}",
                "-ar", str(SR), "-ac", "2", str(B / f"mix_{cut}.wav")], check=True)
raw.unlink()
print("mix", cut, tl["total"])
