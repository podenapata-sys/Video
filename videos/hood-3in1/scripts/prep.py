#!/usr/bin/env python3
"""3-in-1 hood prep: 1440x2560/60 fps source -> 1080x1920/30 fps master (lanczos, light denoise, sharpen, small contrast and
saturation lift), muted; original voiceover kept (normalised later); per-word caption times aligned to each spoken line."""
import json
import subprocess
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
A = ROOT / "assets"
SR = 48000
LINES = ["কনকনে ঠান্ডা বাতাস থেকে মুখ, নাক ও কান সুরক্ষিত রাখে, নিয়ে নিন এই 3-in-1 Waterproof কানটুপি।",
         "এই কানটুপি পরাও অনেক সহজ, আর ভেতরটাও অনেক আরামদায়ক।",
         "ঠান্ডা ও সর্দি-কাশি থেকে বেঁচে থাকতে, এখনই স্ক্রিনে দেয়া নম্বরে কল করুন, অথবা আমাদের মেসেজ দিন।"]


def dec(p, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def silences(x, d=0.12, noise=-40):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"silencedetect=n={noise}dB:d={d}", "-f", "null", "-"],
                       input=x.tobytes(), capture_output=True).stderr.decode()
    out, s = [], None
    for ln in r.splitlines():
        if "silence_start" in ln:
            s = float(ln.split("silence_start:")[1])
        elif "silence_end" in ln and s is not None:
            out.append((max(0.0, s), float(ln.split("silence_end:")[1].split()[0])))
            s = None
    if s is not None:
        out.append((s, len(x) / SR))
    return out


def syl(w):
    return max(1, sum(1 for c in w if unicodedata.category(c) == "Lo" or c.isalnum()))


def align(x, words):
    """Words -> (start, end) inside one VO: speech chunks between pauses; each pause snaps to the word boundary whose
    syllable fraction best matches it (DP, punctuation preferred); words inside a chunk spread by syllable weight."""
    L = len(x) / SR
    sil = silences(x)
    head = next((e for s, e in sil if s < 0.03), 0.0)
    tail = next((s for s, e in sil if e >= L - 0.1), L)
    pauses = [(s, e) for s, e in sil if s > head + 0.05 and e < tail - 0.05]
    chunks, cur = [], head
    for s, e in pauses:
        chunks.append((cur, s))
        cur = e
    chunks.append((cur, tail))
    wt = [syl(w) for w in words]
    cum = np.cumsum([0] + wt) / sum(wt)
    speech = sum(b - a for a, b in chunks)
    punct = [w[-1] in "।,?!." for w in words]
    fr, acc = [], 0.0
    for a, b in chunks[:-1]:
        acc += b - a
        fr.append(acc / speech)
    P, K = len(fr), len(words)
    if P >= K:                                          # more pauses than gaps between words: keep the longest
        keep = sorted(sorted(range(P), key=lambda i: pauses[i][1] - pauses[i][0])[-(K - 1):]) if K > 1 else []
        return _spread(merge(chunks, keep), words)
    INF = 1e9
    dp = [[INF] * (K + 1) for _ in range(P + 1)]
    bk = [[0] * (K + 1) for _ in range(P + 1)]
    dp[0][0] = 0.0
    for i in range(1, P + 1):
        for k in range(1, K):
            for j in range(k):
                c = dp[i - 1][j] + abs(cum[k] - fr[i - 1]) + (0 if punct[k - 1] else 0.06)
                if c < dp[i][k]:
                    dp[i][k], bk[i][k] = c, j
    k = min(range(1, K), key=lambda k: dp[P][k]) if P else 0
    cuts = [0] * (P + 1)
    for i in range(P, 0, -1):
        cuts[i] = k
        k = bk[i][k]
    cuts = (cuts if P else [0]) + [K]
    return _spread(chunks, words, cuts)


def merge(chunks, keep):
    out, a = [], chunks[0][0]
    for i in range(len(chunks) - 1):
        if i in keep:
            out.append((a, chunks[i][1]))
            a = chunks[i + 1][0]
    out.append((a, chunks[-1][1]))
    return out


def _spread(chunks, words, cuts=None):
    if cuts is None:
        cuts = list(range(len(chunks))) + [len(words)]
    res = []
    for (a, b), c0, c1 in zip(chunks, cuts[:-1], cuts[1:]):
        grp = words[c0:c1]
        g = [syl(w) for w in grp]
        t = a
        for w, gw in zip(grp, g):
            d = (b - a) * gw / sum(g)
            res.append((round(t, 3), round(t + d, 3)))
            t += d
    return res


def main():
    B.mkdir(exist_ok=True)
    src = A / "source.mov"
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout)
    total = round(total - 0.02, 2)
    vf = "fps=30,hqdn3d=1.2:1.2:4:4,scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,eq=contrast=1.04:saturation=1.08,setsar=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", vf, "-t", f"{total}", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                    "-pix_fmt", "yuv420p", str(B / "master.mp4")], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-t", f"{total}", "-ac", "2", "-ar", str(SR), str(B / "voice.wav")], check=True)
    # word times from Whisper large-v3 (build/whisper.json; music sits under the voice, so pause detection can't split lines).
    # Whisper's spelling is fixed by mapping onto the corrected caption words; "3 -in -1" and "আরাম দায়" are merged.
    segs = json.loads((B / "whisper.json").read_text(encoding="utf-8"))
    words = []
    for li, (sg, text) in enumerate(zip(segs, LINES)):
        ww = [list(w) for w in sg["words"]]
        merged = []
        for w in ww:
            if merged and (w[0].startswith("-") or w[0] in ("দায়।", "দায়")):
                merged[-1][2] = w[2]
            else:
                merged.append(w)
        cw = text.split()
        assert len(merged) == len(cw), (li, len(merged), len(cw), [m[0] for m in merged])
        for c, (_, s0, s1) in zip(cw, merged):
            words.append({"line": li + 1, "w": c, "start": round(s0, 3), "end": round(s1, 3)})
    spans = [(sg["start"], sg["end"]) for sg in segs]
    tl = {"total": total, "lines": [{"n": i + 1, "start": round(a, 3), "end": round(b, 3)} for i, (a, b) in enumerate(spans)], "words": words}
    (B / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("total", total, "lines", tl["lines"])


if __name__ == "__main__":
    main()
