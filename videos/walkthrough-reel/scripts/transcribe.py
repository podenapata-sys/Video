#!/usr/bin/env python3
"""Whisper large-v3 Bangla transcription with word timestamps, in ~28 s chunks cut at the quietest point (avoids repetition loops).
Writes assets/transcript.json (segments with words, avg_logprob, raw text) and assets/transcript.srt."""
import json
import subprocess
from pathlib import Path

import numpy as np
import whisper

ROOT = Path(__file__).resolve().parent.parent
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/22069.mp4"), "-af", "highpass=f=80", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
win = int(0.3 * SR)
e2 = np.convolve(a ** 2, np.ones(win) / win, mode="same")
chunks, s, n = [], 0, len(a)
while n - s > 28 * SR:
    lo, hi = s + 18 * SR, s + 28 * SR
    cut = lo + int(np.argmin(e2[lo:hi]))
    chunks.append((s, cut))
    s = cut
chunks.append((s, n))
m = whisper.load_model("large-v3")
segs = []
for i, (s0, s1) in enumerate(chunks):
    r = m.transcribe(a[s0:s1], language="bn", word_timestamps=True, condition_on_previous_text=False, temperature=(0.0, 0.2, 0.4),
                     compression_ratio_threshold=2.2, no_speech_threshold=0.5,
                     initial_prompt="এই প্রজেক্টে ফ্ল্যাট, লিভিং রুম, ড্রয়িং, ডাইনিং, কিচেন, বাথরুম, ব্যালকনি, লিফট, পার্কিং, ফ্লোর, ভিউ, স্কয়ার ফিট।")
    off = s0 / SR
    for g in r["segments"]:
        words = [{"w": w["word"].strip(), "start": round(off + w["start"], 2), "end": round(off + w["end"], 2), "p": round(w.get("probability", 0), 2)}
                 for w in g.get("words", []) if w["word"].strip()]
        segs.append({"start": round(off + g["start"], 2), "end": round(off + g["end"], 2), "text": g["text"].strip(),
                     "avg_logprob": round(g["avg_logprob"], 2), "no_speech": round(g["no_speech_prob"], 2), "words": words})
    print(f"chunk {i + 1}/{len(chunks)} {off:6.1f}s  segs={len(segs)}", flush=True)
(ROOT / "assets/transcript.json").write_text(json.dumps({"language": "bn", "model": "whisper-large-v3", "segments": segs}, ensure_ascii=False, indent=1), encoding="utf-8")
fmt = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
(ROOT / "assets/transcript.srt").write_text("\n".join(f"{i + 1}\n{fmt(g['start'])} --> {fmt(g['end'])}\n{g['text']}\n" for i, g in enumerate(segs)), encoding="utf-8")
print("done", len(segs))
