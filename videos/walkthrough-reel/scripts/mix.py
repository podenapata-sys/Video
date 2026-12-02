#!/usr/bin/env python3
"""Narration only (no bgm supplied) -> build/mix_<cut>.wav, two-pass loudnorm to -14 LUFS, TP -1.5. Usage: mix.py 55|30"""
import json
import subprocess
import sys
from pathlib import Path

B = Path(__file__).resolve().parent.parent / "build"
cut = sys.argv[1] if len(sys.argv) > 1 else "55"
src = B / f"voice_{cut}.wav"
meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
norm = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"{norm},aresample=48000", "-ar", "48000", "-ac", "2", str(B / f"mix_{cut}.wav")], check=True)
print("mix", cut)
