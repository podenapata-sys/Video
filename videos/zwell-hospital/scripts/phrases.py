#!/usr/bin/env python3
"""Split the VO at pauses (silencedetect -35 dB, 0.25 s) and transcribe each phrase on its own with Whisper large-v3 -> build/phrases.json."""
import json, subprocess
from pathlib import Path
import numpy as np, whisper
ROOT = Path(__file__).resolve().parent.parent
SR = 16000
vo = str(ROOT / "assets/vo.mp3")
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", vo, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", vo, "-af", "silencedetect=n=-35dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(l.split("silence_start:")[1]) for l in log.splitlines() if "silence_start" in l]
en = [float(l.split("silence_end:")[1].split()[0]) for l in log.splitlines() if "silence_end" in l]
spans, cur = [], 0.0
for s, e in zip(st, en):
    if s > cur + 0.1:
        spans.append((cur, s))
    cur = e
if len(a) / SR - cur > 0.1:
    spans.append((cur, len(a) / SR))
m = whisper.load_model("large-v3")
out = []
for s, e in spans:
    seg = a[int(max(0, s - 0.1) * SR):int((e + 0.1) * SR)]
    r = m.transcribe(seg, language="bn", condition_on_previous_text=False, temperature=0.0,
                     initial_prompt="জেড ওয়েল স্পেশালাইজড হাসপাতাল, মিরপুর, কালশী, মেট্রো, অপারেশন থিয়েটার, ক্যাথ ল্যাব, আইসিইউ, এমআরআই, সিটি স্ক্যান, এনআইসিইউ, বেসমেন্ট, হেলিপ্যাড।")
    out.append({"start": round(s, 2), "end": round(e, 2), "text": r["text"].strip()})
    print(f"{s:6.2f}-{e:6.2f}  {r['text'].strip()}", flush=True)
(ROOT / "build/phrases.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
