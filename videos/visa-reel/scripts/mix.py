#!/usr/bin/env python3
"""Mix -> build/mix.wav: cleaned voice (master); ElevenLabs "Approved and On Time" bed (high-passed at 120 Hz) 8 dB under the voice in
pauses, 12 dB under while he speaks, 4 dB under on the CTA card; 1 s fade in, 1.5 s fade out; light SFX; -14 LUFS, TP -1.5."""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
SFX = ROOT.parent.parent / "kits/reel-kit/assets/sfx"
SR = 48000


def dec(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
tl = json.loads((B / "timeline.json").read_text(encoding="utf-8"))
N = int(round(tl["total"] * SR))
voice = dec(B / "voice.wav")[:N]
voice = np.vstack([voice, np.zeros((N - len(voice), 2), np.float32)])
raw_bed = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/music.m4a"), "-vn", "-af", "highpass=f=120", "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout     # high-pass keeps the bed's low end off the voice
bed = np.frombuffer(raw_bed, np.float32).reshape(-1, 2)[:N].copy()
bed = np.vstack([bed, np.zeros((N - len(bed), 2), np.float32)])
db = np.full(N, -8.0)
for l in tl["lines"]:
    db[int(max(0, l["start"] - 0.1) * SR):int((l["end"] + 0.1) * SR)] = -12.0
db[int(tl["talk"] * SR):] = -4.0
k = int(0.25 * SR)
db = np.convolve(np.pad(db, (k, k), mode="edge"), np.ones(k) / k, mode="same")[k:-k]
speech = np.concatenate([voice[int(l["start"] * SR):int(l["end"] * SR)] for l in tl["lines"]])
bed = bed / rms(bed) * rms(speech) * (10 ** (db / 20))[:, None]
fi, fo = int(1.0 * SR), int(1.5 * SR)
bed[:fi] *= np.linspace(0, 1, fi)[:, None]
bed[-fo:] *= np.linspace(1, 0, fo)[:, None]
fx = np.zeros((N, 2), np.float32)
for c in json.loads((B / "sfx.json").read_text()):
    x = dec(SFX / f"{c['sfx']}.wav")
    x = x / (np.abs(x).max() or 1) * c["gain"] * 0.35
    o = int(round(c["t"] * SR))
    n = min(len(x), N - o)
    if n > 0:
        fx[o:o + n] += x[:n]
raw = B / "mix_raw.wav"
sf.write(raw, voice + bed + fx, SR, subtype="FLOAT")
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
mm = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
norm = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
        f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"{norm},aresample={SR},apad=whole_len={N},atrim=end_sample={N}",
                "-ar", str(SR), "-ac", "2", str(B / "mix.wav")], check=True)
raw.unlink()
print("mix.wav", tl["total"], "s")
