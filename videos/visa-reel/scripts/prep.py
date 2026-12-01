#!/usr/bin/env python3
"""Visa reel prep: stabilise the handheld selfie (vidstab), pixelate the customers' passports (3.1-5.5 s), jump-cut the long
pauses, scale to 1080x1920 30 fps (muted) -> build/talk.mp4; cleaned voice -> build/voice.wav; per-word caption times
(pause-aligned per spoken line) mapped to the cut timeline -> build/timeline.json."""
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
END_CARD = 3.0
# kept source spans (s): long pauses trimmed to ~0.25 s, the passport-fan pause kept longer
KEEP = [(0.30, 2.53), (2.93, 4.65), (4.93, 10.53), (10.99, 13.45), (13.78, 22.56), (23.13, 25.22)]
# spoken lines (source span, caption text)
LINES = [((0.30, 4.40), "আলহামদুলিল্লাহ, এই সপ্তাহে আমাদের ছয়টি ভিসা,"),
         ((5.18, 7.10), "চায়না মেডিকেল ভিসা কনফার্ম হয়েছে।"),
         ((7.42, 10.41), "এটা আমাদের জন্য অত্যন্ত খুশির খবর।"),
         ((11.11, 13.33), "অনেক সময় দেখা যায় আমাদের ভিসা রিজেক্ট হয়ে যায়।"),
         ((13.90, 20.04), "তো স্পেশালি আমরা যে প্রসেসিংয়ে কাজ করি, এখানে কোনোভাবে ভিসা রিজেক্ট হওয়ার কোনো সম্ভাবনা নেই,"),
         ((20.36, 22.44), "যদি আপনার সকল ডকুমেন্ট রেডি থাকে।"),
         ((23.25, 25.08), "এখনই যোগাযোগ করুন আমাদের সাথে।")]
PIX = (3.1, 5.5)              # passport fan on screen (source s)
PIX_BOX = (0, 690, 700, 560)  # x, y, w, h in the 720x1280 source (passport fan, below his collar)


def to_out(t):
    """source time -> output time on the jump-cut timeline (None if inside a removed gap)"""
    acc = 0.0
    for a, b in KEEP:
        if t < a:
            return round(acc, 3)
        if t <= b:
            return round(acc + t - a, 3)
        acc += b - a
    return round(acc, 3)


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
    talk = A / "talk.mp4"
    trf = B / "vs.trf"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(talk), "-vf", f"vidstabdetect=shakiness=6:accuracy=12:result={trf}", "-f", "null", "-"], check=True)
    x, y, w, h = PIX_BOX
    sel = "+".join(f"between(t,{a},{b})" for a, b in KEEP)
    vf = (f"[0:v]vidstabtransform=input={trf}:smoothing=24:zoom=4:optzoom=0,split[base][p];"
          f"[p]crop={w}:{h}:{x}:{y},gblur=sigma=9:steps=2,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,Y/70)*min(1,({w}-X)/70)'[px];"
          f"[base][px]overlay={x}:{y}:format=auto:enable='between(t,{PIX[0]},{PIX[1]})',"
          f"select='{sel}',setpts=N/FRAME_RATE/TB,fps=30,scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.4[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(talk), "-filter_complex", vf, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "15",
                    "-preset", "slow", "-pix_fmt", "yuv420p", str(B / "talk.mp4")], check=True)
    # voice: same spans, 12 ms crossfades at each jump cut, cleaned (high-pass, denoise, gentle compression)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(talk), "-af", "highpass=f=85,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3",
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x_all = np.frombuffer(raw, np.float32).copy()
    f = int(0.012 * SR)
    parts = []
    for a, b in KEEP:
        seg = x_all[int(a * SR):int(b * SR)].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        parts.append(seg)
    talk_len = sum(b - a for a, b in KEEP)
    total = round(talk_len + END_CARD, 3)
    v = np.zeros(int(total * SR), np.float32)
    c = np.concatenate(parts)
    v[:len(c)] = c[:len(v)]
    sf.write(B / "voice.wav", np.stack([v, v], 1), SR)
    # caption words: align each line's words to its own audio, then map to the cut timeline
    words = []
    for li, ((a, b), text) in enumerate(LINES):
        seg = x_all[int(a * SR):int(b * SR)]
        ws = text.split()
        for wd, (s0, s1) in zip(ws, align(seg, ws)):
            words.append({"line": li + 1, "w": wd, "start": to_out(a + s0), "end": to_out(a + s1)})
    cuts = []
    acc = 0.0
    for a, b in KEEP[:-1]:
        acc += b - a
        cuts.append(round(acc, 3))
    lines = [{"n": i + 1, "start": to_out(a), "end": to_out(b)} for i, ((a, b), _) in enumerate(LINES)]
    tl = {"total": total, "talk": round(talk_len, 3), "cuts": cuts, "lines": lines, "words": words,
          "pix": [to_out(PIX[0]), to_out(PIX[1])]}
    (B / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("talk", round(talk_len, 2), "total", total, "cuts", cuts)
    for l in lines:
        print("  line", l)


if __name__ == "__main__":
    main()
