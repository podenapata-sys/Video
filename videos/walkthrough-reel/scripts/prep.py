#!/usr/bin/env python3
"""Walkthrough reel prep (approved cut list). Usage: prep.py 55|30
Cuts each segment from assets/22069.mp4 (lanczos 1080x1920 @30, +6% contrast, +4% saturation, slight warmth, light sharpen,
8% crop-zoom on shaky shots), joins the narration with short fades + light denoise, maps Whisper word times onto the
output timeline (caption text = the narrator's words, spelling corrected), freezes the last frame for the end card."""
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
SRC = ROOT / "assets/22069.mp4"
SR = 48000
FPS = 30
# id: (audio start, audio end, video start or None (= audio start), crop zoom, chip, caption)
SEG = {
    1: (0.00, 4.40, None, 1.0, "এক্সটেরিয়র", "বসুন্ধরা এম‑ব্লক একটি সম্পূর্ণ রেডি ফ্ল্যাট, বিল্ডিং আমাদের প্রায় রেডি"),
    2: (59.10, 62.10, None, 1.0, "এন্ট্রান্স", "আমাদের স্টেইনলেস স্টিলের আমরা খুব সুন্দর একটি গেট করেছি"),
    3: (99.65, 103.15, None, 1.08, "মেইন ডোর", "চৌকাঠ এবং সেগুনের পাল্লা দিয়ে ডিজাইন করা"),
    4: (103.45, 105.65, None, 1.08, "লিভিং রুম", "সম্পূর্ণ বিশাল একটা ড্রয়িং ডাইনিং"),
    5: (144.10, 148.75, None, 1.0, "ফ্ল্যাট লেআউট", "চার বেড, চার বাথ, চার বারান্দা, ড্রয়িং ডাইনিং কিচেন।"),
    6: (163.50, 168.25, None, 1.0, "ব্যালকনি ভিউ", "যদি আমরা দেখি, আমাদের সামনে প্রশস্ত রাস্তা এবং লেক সাইড।"),
    7: (172.70, 176.00, 316.20, 1.0, "আলো-বাতাস", "মাস্টার বেডরুমে পর্যাপ্ত আলো বাতাস আসবে।"),
    8: (304.40, 313.15, 299.60, 1.0, "লেক ভিউ", "এই লেকটি আমাদের সামনে থেকে এসে, আমাদের এই পাশ দিয়ে গিয়েছে, আমাদের এই ফ্ল্যাটটা অত্যন্ত নান্দনিক ভিউ ধারণ করে।"),
    9: (335.20, 338.35, None, 1.0, "রুফটপ", "এবং আশেপাশের বসুন্ধরার চমৎকার ভিউ"),
    10: (347.25, 355.10, None, 1.0, "লোকেশন", "একদম তিনশো ফিটের সন্নিকটে, বসুন্ধরা এম ব্লকে চার বেডের বাইশো স্কয়ার ফিটের ফ্ল্যাট।"),
    11: (392.25, 396.05, None, 1.0, "রুফটপ সানসেট", "একটি সুন্দর ভিউ বিকেলবেলা আমরা দেখছি।"),
    12: (355.10, 357.20, None, 1.0, "", "নেওয়ার জন্য যোগাযোগ করতে পারেন।"),
    13: (75.65, 77.65, 89.50, 1.08, "লিফট", "আমাদের লিফটের কাজ প্রায় শেষ।"),
    14: (192.70, 195.20, None, 1.0, "মাস্টার বেডরুম", "মাস্টার বেডরুমের সামনে সুন্দর একটা ওপেন স্পেস আছে।"),
    15: (276.95, 282.35, 139.00, 1.0, "বাথরুম", "এবং সবগুলো বাথরুমে আমাদের গরম পানি ঠান্ডা পানির মিক্সার মেশিন থাকছে।"),
    16: (413.15, 417.95, None, 1.0, "হস্তান্তর", "টাইলসসহ যাবতীয় কাজগুলো আছে, ইনশাআল্লাহ আমরা শেষ করে ফেলতে পারবো আগামী দুই মাসের মধ্যে।"),
}
ORDER = {"75": [1, 2, 13, 3, 4, 5, 6, 7, 14, 15, 8, 9, 10, 11, 16, 12], "55": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "30": [1, 5, 6, 10, 11, 12]}
TOTAL = {"75": None, "55": 55.0, "30": 30.0}   # None = talk + 3.8 s end card


def syl(w):
    return max(1, sum(1 for c in w if unicodedata.category(c) == "Lo" or c.isdigit()))


def main(cut):
    B.mkdir(exist_ok=True)
    tr = json.loads((ROOT / "assets/transcript.json").read_text(encoding="utf-8"))
    allw = [w for s in tr["segments"] if s.get("clean") != "DROP" for w in s["words"]]
    parts, segs, words, t = [], [], [], 0.0
    x_all = None
    for k, n in enumerate(ORDER[cut]):
        a, b, v0, z, chip, cap = SEG[n]
        v0 = a if v0 is None else v0
        d = round(b - a, 3)
        crop = f"crop=iw/{z}:ih/{z}," if z > 1 else ""
        vf = (f"fps={FPS},{crop}scale=1080:1920:flags=lanczos,eq=contrast=1.06:saturation=1.04,colortemperature=temperature=6000:mix=0.25,"
              f"unsharp=5:5:0.45,setsar=1")
        out = B / f"s{cut}_{k:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{v0:.3f}", "-i", str(SRC), "-t", f"{d:.3f}", "-vf", vf, "-an", "-r", str(FPS),
                        "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", str(out)], check=True)
        parts.append(out)
        # caption words: Whisper times inside [a, b], text from the corrected caption, aligned proportionally by syllables
        ws = [w for w in allw if w["start"] >= a - 0.05 and w["start"] < b - 0.05]
        cw = cap.split()
        if len(ws) == len(cw):
            times = [(max(a, w["start"]), min(b, w["end"])) for w in ws]
        else:
            s0 = max(a, ws[0]["start"]) if ws else a
            s1 = min(b, ws[-1]["end"]) if ws else b
            wt = [syl(w) for w in cw]
            cum = np.cumsum([0] + wt) / sum(wt)
            times = [(s0 + (s1 - s0) * cum[i], s0 + (s1 - s0) * cum[i + 1]) for i in range(len(cw))]
        for w, (ws0, ws1) in zip(cw, times):
            words.append({"seg": k, "w": w, "start": round(t + ws0 - a, 3), "end": round(t + ws1 - a, 3)})
        segs.append({"k": k, "id": n, "start": round(t, 3), "end": round(t + d, 3), "chip": chip, "src": [a, b], "video": v0})
        t += d
    talk = round(t, 3)
    total = TOTAL[cut] or round(talk + 3.8, 2)
    lst = B / f"list_{cut}.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", f"tpad=stop_mode=clone:stop_duration={total - talk + 0.5:.3f},trim=duration={total}", "-c:v", "libx264", "-crf", "15",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS), str(B / f"talk_{cut}.mp4")], check=True)
    # narration: each segment with 0.1 s fades (soft 6-frame joins), light denoise
    if x_all is None:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-vn", "-af", "highpass=f=80,afftdn=nf=-30", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        x_all = np.frombuffer(raw, np.float32).copy()
    f = int(0.1 * SR)
    voice = np.zeros(int(total * SR), np.float32)
    o = 0
    for n in ORDER[cut]:
        a, b = SEG[n][0], SEG[n][1]
        seg = x_all[int(a * SR):int(b * SR)].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        voice[o:o + len(seg)] += seg[:len(voice) - o]
        o += len(seg)
    sf.write(B / f"voice_{cut}.wav", np.stack([voice, voice], 1), SR)
    tl = {"cut": cut, "total": total, "talk": talk, "segs": segs, "words": words}
    (B / f"timeline_{cut}.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"cut {cut}: talk {talk}s, total {total}s, {len(segs)} segments, {len(words)} words")
    for s in segs:
        print(f"   {s['id']:2d} {s['start']:6.2f}-{s['end']:6.2f}  {s['chip']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "55")
