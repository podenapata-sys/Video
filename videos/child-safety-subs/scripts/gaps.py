#!/usr/bin/env python3
"""Re-transcribe the windows the full pass skipped (0-19.3 s, 30.4-60.3 s) in short ~5 s pieces, no prompt, so shouted dialogue is not dropped.
Writes build/gaps.json."""
import json, subprocess
from pathlib import Path
import numpy as np, whisper
ROOT = Path(__file__).resolve().parent.parent
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/src.mp4"), "-af", "highpass=f=120,lowpass=f=6000,dynaudnorm", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
m = whisper.load_model("large-v3")
out = []
for w0, w1 in [(0.0, 19.4), (30.2, 60.4)]:
    t = w0
    while t < w1 - 0.5:
        t1 = min(w1, t + 5.0)
        r = m.transcribe(a[int(t * SR):int(t1 * SR)], language="bn", word_timestamps=True, condition_on_previous_text=False,
                         temperature=(0.0, 0.2), no_speech_threshold=0.8, logprob_threshold=-2.0)
        words = [{"w": x["word"].strip(), "start": round(t + x["start"], 2), "end": round(t + x["end"], 2), "p": round(x.get("probability", 0), 2)}
                 for g in r["segments"] for x in g.get("words", []) if x["word"].strip()]
        txt = " ".join(g["text"].strip() for g in r["segments"])
        out.append({"start": t, "end": t1, "text": txt, "words": words})
        print(f"{t:5.1f}-{t1:5.1f}: {txt}", flush=True)
        t = t1
(ROOT / "build/gaps.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
