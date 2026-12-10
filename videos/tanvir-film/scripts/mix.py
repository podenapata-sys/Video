#!/usr/bin/env python3
"""Music + SFX + voice -> build/mix.wav (48 kHz stereo, -14 LUFS integrated, TP -1 dBTP).
music_A_tension 0 -> start of the 1.5 s silence (6-frame fade); music_B_hope from the first word of vo05 to the end, its loudest
part on s15, 2.5 s fade-out. Ducking from the voice envelope: -16 dB under speech, -9 dB in pauses. SFX from build/timeline.json
"sfx" list: each trimmed, 0.1 s fade-in / 0.3 s fade-out, set N dB under the voice level."""
import json, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL = TL["total"]; N = int(round(TOTAL * SR))
V = TL["voice"]                                       # {name: [start, end]}

def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-map", "0:a:0", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)

vo = np.zeros((N, 2), np.float32); v = load(ROOT / "build/voice_master.wav"); vo[:min(N, len(v))] = v[:N]
hop = int(0.05 * SR); env = np.array([rms_db(vo[i:i + hop]) for i in range(0, N, hop)])
speak = env > -40
# hold speaking state over gaps < 0.3 s
k = 6
sp = speak.copy()
for i in range(len(sp)):
    if not sp[i] and speak[max(0, i - k):i].any() and speak[i + 1:i + 1 + k].any(): sp[i] = True
vlev = rms_db(vo[np.repeat(speak, hop)[:N]])
t = np.arange(len(env)) * 0.05

sil_a = V["vo04_narrator"][1]; sil_b = V["vo05_narrator"][0]           # the 1.5 s silence
mus = np.zeros((N, 2), np.float32)
A = load(ROOT / "audio/music_A_tension.mp3"); la = int(sil_a * SR)
a = A[:la].copy(); fo = int(6 / TL["fps"] * SR); a[-fo:] *= np.linspace(1, 0, fo)[:, None]; mus[:la] += a
B = load(ROOT / "audio/music_B_hope.mp3")
# loudest 4 s window of B (after its first 10 s) lands on the s15 key moment
s15 = TL["sc"]["s15"]["cut"] + 1.5
bl = int(4 * SR); en_b = np.array([rms_db(B[i:i + bl]) for i in range(10 * SR, len(B) - bl, SR // 2)])
loud = 10 + np.argmax(en_b) * 0.5
b_off = loud - (s15 - sil_b)                                            # B source time at vo05 start
b_off = max(0.0, b_off)
bs = int(b_off * SR); seg = B[bs:bs + (N - int(sil_b * SR))].copy()
fi = int(0.3 * SR); seg[:fi] *= np.linspace(0, 1, fi)[:, None]
mus[int(sil_b * SR):int(sil_b * SR) + len(seg)] += seg
fo = int(2.5 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
mlevA = rms_db(A[:la]); mlevB = rms_db(seg)
mlev = np.where(t < sil_a, mlevA, mlevB)
target = np.where(sp, vlev - 16.0, vlev - 9.0)
target = np.where(t >= TL["vo_end"] + 0.3, vlev - 6.0, target)          # end card: music carries
gain_db = target - mlev
k = 5; gain_db = np.convolve(np.pad(gain_db, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="same")[k:-k]
g = np.interp(np.arange(N) / SR, t, 10 ** (gain_db / 20)).astype(np.float32)
bed = mus * g[:, None]

# ---- SFX ----
fx = np.zeros((N, 2), np.float32)
used, missing = [], []
for e in TL["sfx"]:
    p = ROOT / "sfx" / f"sfx_{e['file']}.wav"
    if not p.exists():
        cand = []
        if not cand: missing.append(e["file"]); continue
        p = cand[0]
    c = load(p)
    c = c[int(e.get("src", 0) * SR):int((e.get("src", 0) + e["dur"]) * SR)].copy()
    lev = rms_db(c[np.abs(c).max(1) > 10 ** (-40 / 20)]) if len(c) else -90
    c *= 10 ** ((vlev - e["db"] - lev) / 20)
    if e.get("ramp"):                                   # growing level: ramp dB -> 0 dB across the clip
        c *= (10 ** (np.linspace(e["ramp"], 0, len(c)) / 20)).astype(np.float32)[:, None]
    fi, fo = int(0.1 * SR), int(e.get("fade", 0.3) * SR)
    fi = min(fi, len(c)); c[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = min(fo, len(c)); c[len(c) - fo:] *= np.linspace(1, 0, fo)[:, None]
    s = int(e["at"] * SR); end = min(N, s + len(c)); fx[s:end] += c[:end - s]
    used.append(e)
mix = vo + bed + fx
tmp = ROOT / "build/mix_pre.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(tmp)], input=mix.tobytes(), check=True)
meas = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.4:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.4:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", str(ROOT / "build/mix.wav")], check=True)
tmp.unlink()
(ROOT / "build/sfx_used.json").write_text(json.dumps({"used": used, "missing": missing, "music_B_offset": round(b_off, 2)}, indent=1))
print(f"voice {vlev:.1f} dB, A {mlevA:.1f} B {mlevB:.1f} (B from {b_off:.1f}s, loudest at {loud:.1f}s); sfx {len(used)} used, missing {missing}")
