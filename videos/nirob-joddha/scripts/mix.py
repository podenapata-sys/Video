#!/usr/bin/env python3
"""Music chain + mix -> build/mix.wav (48 kHz stereo, -14 LUFS integrated, TP -1 dBTP).
Music: music2 (Dm, soft) -> music1 (C, ends on G) -> music3 (G, builds), 2 s equal-power crossfades, 2 s fade-out at the end.
Ducking from the voice envelope: music -16 dB under speech, -9 dB in pauses (relative to its bed level), up to -10 dB below
the voice on s12 and the end card. 4 kHz low-pass on the music during s03-s04 only, off exactly at the s05 cut.
Voiceover: 0.2 s fade-in, untouched otherwise until final mastering."""
import json, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL = TL["total"]; SC = {s["id"]: s for s in TL["scenes"]}
HK = TL["hook"]; H = HK["len"]                   # story audio starts at H (cold-open hook before it)
N = int(round(TOTAL * SR))
def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
vo = np.zeros((N, 2), np.float32); v = load(ROOT / "audio/voiceover.mp3"); h0 = int(H * SR); vo[h0:min(N, h0 + len(v))] = v[:N - h0]
vo[h0:h0 + int(0.2 * SR)] *= np.linspace(0, 1, int(0.2 * SR))[:, None]
# music chain
m2, m1, m3 = (load(ROOT / f"audio/music{i}.mp3") for i in (2, 1, 3))
X = 2.0
def place(buf, clip, at, fin, fout_at=None):
    s = int(at * SR); c = clip.copy()
    if fin: c[:int(X * SR)] *= np.sin(np.linspace(0, np.pi / 2, int(X * SR)))[:, None]
    if fout_at is not None:
        e = int(fout_at * SR); c = c[:e + int(X * SR)]
        c[e:] *= np.cos(np.linspace(0, np.pi / 2, len(c) - e))[:, None]
    end = min(len(buf), s + len(c)); buf[s:end] += c[:end - s]
mus = np.zeros((N, 2), np.float32)
place(mus, m2, H + 0.0, False, fout_at=24.5)          # m2 audible 0-26.5
place(mus, m1, H + 24.5, True, fout_at=22.0)          # m1 film 24.5-48.5
place(mus, m3, H + 46.5, True)                        # m3 from 46.5 (crossfade 46.5-48.5), builds into s12/end card
fo = int(2.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
# low-pass 4 kHz on s03-s04 (crossfade 20 ms at both edges)
a, b = SC["s03"]["cut"], SC["s05"]["cut"]
lp = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "lowpass=f=4000:p=2,lowpass=f=4000:p=2",
                     "-f", "f32le", "-"], input=mus.tobytes(), capture_output=True, check=True).stdout
lp = np.frombuffer(lp, np.float32).reshape(-1, 2)[:N]
w = np.zeros(N, np.float32); ia, ib = int(a * SR), int(b * SR); r = int(0.02 * SR)
w[ia:ib] = 1; w[ia:ia + r] = np.linspace(0, 1, r); w[ib - r:ib] = np.linspace(1, 0, r)
mus = mus * (1 - w[:, None]) + lp * w[:, None]
# levels: measure RMS (dB) of voice while speaking and music bed
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
hop = int(0.05 * SR); env = np.array([rms_db(vo[i:i + hop]) for i in range(0, N, hop)])
speak = env > -40
vlev = rms_db(vo[np.repeat(speak, hop)[:N]])
mlev = rms_db(mus[int((H + 1) * SR):int((H + 60) * SR)])
t = np.arange(len(env)) * 0.05
target = np.where(speak, vlev - 16.0, vlev - 9.0)           # music level relative to the voice
s12 = SC["s12"]["cut"]
target = np.where(t >= s12, np.where(speak, vlev - 10.0, vlev - 7.0), target)
target = np.where(t >= TL["vo_end"] + 0.3, vlev - 6.0, target)
# hold speaking state through tiny gaps (< 0.3 s) so the bed doesn't pump
gain_db = target - mlev
k = int(0.25 / 0.05); gain_db = np.convolve(np.pad(gain_db, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="same")[k:-k]
g = np.interp(np.arange(N) / SR, t, 10 ** (gain_db / 20)).astype(np.float32)
bed = mus * g[:, None]
mix = vo + bed
# ---- hook (0..H): the s11 quote with the ducked music under it, flash-forwarded from the story ----
q0 = int((HK["vo"][0] + H - HK["vo_at"]) * SR)        # story sample that lands at hook t=0
L = int(H * SR); fi = int(0.1 * SR)
vseg = vo[q0:q0 + L].copy(); ve = int((HK["vo_at"] + HK["vo"][1] - HK["vo"][0] + 0.12) * SR)
vseg[ve:] = 0; vseg[ve - int(0.05 * SR):ve] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
mseg = bed[q0:q0 + L].copy(); mseg[:fi] *= np.linspace(0, 1, fi)[:, None]
fo2 = int(0.35 * SR); mseg[-fo2:] *= np.linspace(1, 0.3, fo2)[:, None]
# whoosh 2.55 -> 3.0 s: band-passed noise sweeping up, rising envelope, deterministic seed
rng = np.random.default_rng(7); wl = int(0.45 * SR)
nz = rng.standard_normal(wl).astype(np.float32)
fr = np.fft.rfft(nz); f = np.fft.rfftfreq(wl, 1 / SR)
fr *= np.exp(-((np.log(f + 1) - np.log(1800)) ** 2) / 1.2); wh = np.fft.irfft(fr, wl).astype(np.float32)
wh = wh / (np.abs(wh).max() + 1e-9) * np.linspace(0, 1, wl) ** 2.2 * 10 ** ((vlev + 2 - (-3)) / 20)
hook = vseg + mseg; ws = int(2.55 * SR); hook[ws:ws + wl] += np.stack([wh, wh], 1)[:L - ws]
mix[:L] += hook
tmp = ROOT / "build/mix_pre.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(tmp)], input=mix.tobytes(), check=True)
meas = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", str(ROOT / "build/mix.wav")], check=True)
print(f"voice {vlev:.1f} dB, music bed {mlev:.1f} dB; mastered -> build/mix.wav")
