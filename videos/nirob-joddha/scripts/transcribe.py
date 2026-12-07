#!/usr/bin/env python3
"""faster-whisper 'medium' (bn) word timestamps for audio/voiceover.mp3 -> build/words.json; silencedetect -> build/pauses.json."""
import json, re, subprocess
from pathlib import Path
from faster_whisper import WhisperModel
ROOT = Path(__file__).resolve().parent.parent
VO = str(ROOT / "audio/voiceover.mp3")
import numpy as np
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
AUD = np.frombuffer(raw, np.float32).copy()
m = WhisperModel("medium", device="cpu", compute_type="int8")
segs, info = m.transcribe(AUD, language="bn", word_timestamps=True, vad_filter=True, beam_size=5,
                          initial_prompt="ভোর চারটা। রাফি চাচা। অটো রিমোট কন্ট্রোল গ্র্যাব। নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ।")
words = []
for s in segs:
    for w in s.words:
        if w.word.strip():
            words.append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 2)})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}", flush=True)
(ROOT / "build/words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
log = subprocess.run(["ffmpeg", "-i", VO, "-af", "silencedetect=noise=-38dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
pauses = [{"start": a, "end": b} for a, b in zip(st, en)]
(ROOT / "build/pauses.json").write_text(json.dumps(pauses, indent=1), encoding="utf-8")
print("words", len(words), "pauses", len(pauses))
