#!/usr/bin/env python3
"""Second pass on the unclear stretches: voice band-pass + dynaudnorm, Whisper large-v3 on overlapping 3 s windows (1.5 s hop) with a
Noakhali-dialect prompt. A word is kept only if p >= 0.6 and a matching word appears in an overlapping window within 0.35 s.
Writes build/gaps2.json (kept words) and prints each window's text."""
import json, subprocess
from pathlib import Path
import numpy as np, whisper
ROOT = Path(__file__).resolve().parent.parent
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/src.mp4"), "-af", "highpass=f=300,lowpass=f=3400,dynaudnorm=f=150",
                      "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
m = whisper.load_model("large-v3")
PROMPT = "বাচ্চা কোত্থেকে আনছস? কী হইছে? ধর ধর! ছেলেধরা।"
wins = []
for w0, w1 in [(0.0, 19.5), (30.0, 60.5)]:
    t = w0
    while t < w1 - 1.0:
        t1 = min(w1, t + 3.0)
        r = m.transcribe(a[int(t * SR):int(t1 * SR)], language="bn", word_timestamps=True, condition_on_previous_text=False, temperature=0.0,
                         compression_ratio_threshold=2.0, no_speech_threshold=0.7, initial_prompt=PROMPT)
        ws = [{"w": x["word"].strip(), "start": round(t + x["start"], 2), "end": round(t + x["end"], 2), "p": round(x.get("probability", 0), 2)}
              for g in r["segments"] if g.get("compression_ratio", 0) <= 2.0 for x in g.get("words", []) if x["word"].strip()]
        wins.append(ws)
        print(f"{t:5.1f}-{t1:5.1f}: " + " ".join(f"{x['w']}({x['p']})" for x in ws), flush=True)
        t += 1.5
norm = lambda s: s.strip("।?!,.")
kept = []
for i, ws in enumerate(wins):
    for x in ws:
        if x["p"] < 0.6:
            continue
        others = [y for j in (i - 1, i + 1) if 0 <= j < len(wins) for y in wins[j]]
        if any(norm(y["w"]) == norm(x["w"]) and abs(y["start"] - x["start"]) < 0.35 for y in others):
            if not any(norm(k["w"]) == norm(x["w"]) and abs(k["start"] - x["start"]) < 0.35 for k in kept):
                kept.append(x)
kept.sort(key=lambda x: x["start"])
(ROOT / "build/gaps2.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
print("KEPT:", " ".join(f"{x['w']}@{x['start']}" for x in kept))
