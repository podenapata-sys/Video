#!/usr/bin/env python3
"""Whisper large-v3 per phrase: split audio/voiceover.mp3 at the silencedetect pauses (build/pauses.json), transcribe each phrase with
word timestamps (offset back to film time). faster-whisper 'medium' was tried first and produced unusable Bangla.
Writes build/words.json and build/phrases.json."""
import json, subprocess
from pathlib import Path
import numpy as np, whisper
ROOT = Path(__file__).resolve().parent.parent
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "audio/voiceover.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
P = json.loads((ROOT / "build/pauses.json").read_text())
dur = len(a) / SR
spans, t = [], 0.0
for p in P:
    if p["start"] - t > 0.15:
        spans.append((max(0, t - 0.05), p["start"] + 0.05))
    t = p["end"]
if dur - t > 0.15:
    spans.append((max(0, t - 0.05), dur))
m = whisper.load_model("large-v3")
PROMPT = "ভোর চারটা। শহর তখনো ঘুমিয়ে। রাফি চাচা। অটো রিমোট কন্ট্রোল গ্র্যাব। জাহাজের বুক। নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ।"
words, phrases = [], []
for i, (s0, s1) in enumerate(spans):
    r = m.transcribe(a[int(s0 * SR):int(s1 * SR)], language="bn", word_timestamps=True, condition_on_previous_text=False, temperature=0.0, initial_prompt=PROMPT)
    ws = [{"w": x["word"].strip(), "start": round(s0 + x["start"], 3), "end": round(s0 + x["end"], 3), "p": round(x.get("probability", 0), 2), "ph": i}
          for g in r["segments"] for x in g.get("words", []) if x["word"].strip()]
    words += ws
    txt = " ".join(g["text"].strip() for g in r["segments"])
    phrases.append({"i": i, "start": round(s0, 3), "end": round(s1, 3), "text": txt})
    print(f"{i:2d} {s0:6.2f}-{s1:6.2f} {txt}", flush=True)
(ROOT / "build/words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "build/phrases.json").write_text(json.dumps(phrases, ensure_ascii=False, indent=1), encoding="utf-8")
