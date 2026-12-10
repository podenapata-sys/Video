#!/usr/bin/env python3
"""STEP 1: voice track -> build/voice_master.wav (48 kHz stereo) + build/voice.json (each file's start/end).
Every file is normalized to -16 LUFS (two-pass loudnorm). vo03 (supplier) gets a phone filter: band-pass 300-3400 Hz,
light saturation, slight compression, mono. Silence BEFORE each file: vo01 0.4, vo02 1.2, vo03 0.6, vo04 0.5,
then 1.5 s of total silence, vo05 0, vo06 0.6, vo07 0.6."""
import json, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
ORDER = [("vo01_narrator", 0.4), ("vo02_tanvir", 1.2), ("vo03_supplier", 0.6), ("vo04_narrator", 0.5),
         ("vo05_narrator", 1.5), ("vo06_narrator", 0.6), ("vo07_narrator", 0.6)]
PHONE = ("highpass=f=300:p=2,highpass=f=300:p=2,lowpass=f=3400:p=2,lowpass=f=3400:p=2,"
         "asoftclip=type=tanh:threshold=0.6:output=0.9,acompressor=threshold=-20dB:ratio=3:attack=5:release=80")

def norm(src, extra=""):
    pre = (extra + ",") if extra else ""
    m = subprocess.run(["ffmpeg", "-i", str(src), "-af", pre + "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (pre + f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

parts, info, t = [], [], 0.0
for name, gap in ORDER:
    x = norm(ROOT / f"audio/{name}.mp3", PHONE if name == "vo03_supplier" else "")
    parts.append(np.zeros(int(round(gap * SR)), np.float32)); t += round(gap * SR) / SR
    start = t; parts.append(x); t += len(x) / SR
    info.append({"file": name, "start": round(start, 3), "end": round(t, 3), "dur": round(len(x) / SR, 3)})
v = np.concatenate(parts)
st = np.stack([v, v], 1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le",
                str(ROOT / "build/voice_master.wav")], input=st.tobytes(), check=True)
(ROOT / "build/voice.json").write_text(json.dumps({"total": round(t, 3), "files": info}, indent=1))
print(f"{'file':16} {'start':>8} {'end':>8} {'dur':>7}")
for i in info:
    print(f"{i['file']:16} {i['start']:8.3f} {i['end']:8.3f} {i['dur']:7.3f}")
print(f"voice total {t:.3f} s")
