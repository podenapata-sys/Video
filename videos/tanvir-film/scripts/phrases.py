#!/usr/bin/env python3
"""STEP 2a: pauses (silencedetect -38 dB / 0.3 s on build/voice_master.wav) -> build/pauses.json, then Whisper large-v3 per phrase
(language bn, word timestamps) -> build/words.json, build/phrases.json. faster-whisper 'medium' gave unusable Bangla on the
previous film, so large-v3 is used directly."""
import json, re, subprocess
from pathlib import Path
import numpy as np, whisper
ROOT = Path(__file__).resolve().parent.parent
SR = 16000
src = ROOT / "build/voice_master.wav"
log = subprocess.run(["ffmpeg", "-nostats", "-i", str(src), "-af", "silencedetect=n=-38dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
P = [{"start": round(a, 3), "end": round(b, 3)} for a, b in zip(st, en)]
(ROOT / "build/pauses.json").write_text(json.dumps(P, indent=1))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy(); dur = len(a) / SR
spans, t = [], 0.0
for p in P:
    if p["start"] - t > 0.15: spans.append((max(0, t - 0.05), p["start"] + 0.05))
    t = p["end"]
if dur - t > 0.15: spans.append((max(0, t - 0.05), dur))
m = whisper.load_model("large-v3")
PROMPT = ("অফিসের সবাই। তানভীরের আসল লড়াই। চট্টগ্রাম আউটার অ্যাঙ্কোরেজে। তানভীরের মাথায়। পাঁচ লাখ। একদিকে অফিসের সিইও। "
          "সব মিলিয়ে চরম দুশ্চিন্তায়। ঠিক সেই মুহূর্তেই। নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ। শতভাগ জিরো লিকেজ। অটো রিমোট-কন্ট্রোল। "
          "জাহাজের ডেকে দাঁড়িয়ে। সুনাম। প্রিয়জনদের। কারণ আমরা মানুষের ভরসার জায়গা।")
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
