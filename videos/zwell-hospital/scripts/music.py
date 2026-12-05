#!/usr/bin/env python3
"""Copyright-free corporate/cinematic bed synthesised from scratch -> build/music.wav.
Am-F-C-G at 100 bpm: detuned pads, plucked 8th-note arpeggio, soft kick on the beat, offbeat shaker from bar 3, rising
swell into the end card. Deterministic (fixed seed)."""
import sys
import numpy as np, soundfile as sf
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SR, DUR = 48000, float(sys.argv[1]) if len(sys.argv) > 1 else 65.0
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
beat = 60 / 100; bar = 4 * beat
CH = [([57, 60, 64], 45), ([53, 57, 60], 41), ([48, 52, 55], 48), ([55, 59, 62], 43)]
rng = np.random.default_rng(7)
def add(i0, x, pan=0.0):
    i1 = min(N, i0 + len(x))
    if i1 <= i0: return
    L[i0:i1] += x[:i1 - i0] * (1 - pan); R[i0:i1] += x[:i1 - i0] * (1 + pan)
for k in range(int(DUR / bar) + 1):
    tones, bass = CH[k % 4]; t0 = k * bar; s0 = int(t0 * SR)
    t = np.arange(int((bar + .8) * SR)) / SR
    env = np.minimum(1, t / .5) * np.where(t > bar, np.maximum(0, 1 - (t - bar) / .8), 1)
    for m in tones + [tones[0] + 12]:
        f = hz(m); add(s0, .028 * env * (np.sin(2*np.pi*f*1.002*t) + np.sin(2*np.pi*f*.998*t) + .3*np.sin(4*np.pi*f*t)), .3 if m % 2 else -.3)
    tb = np.arange(int(bar * SR)) / SR
    add(s0, .09 * np.minimum(1, tb / .02) * np.exp(-tb * 1.2) * np.sin(2*np.pi*hz(bass)*tb))
    if k >= 1:
        notes = [tones[0] + 12, tones[1] + 12, tones[2] + 12, tones[0] + 24]
        for e, p in enumerate([0, 1, 2, 3, 2, 1, 2, 3]):
            te = np.arange(int(.6 * SR)) / SR; f = hz(notes[p])
            add(int((t0 + e * beat / 2) * SR), .045 * np.exp(-te * 7) * (np.sin(2*np.pi*f*te) + .4*np.sin(4*np.pi*f*te)), -.4 + .8 * (e / 7))
    if k >= 2:
        for b in range(4):
            tk = np.arange(int(.35 * SR)) / SR
            add(int((t0 + b * beat) * SR), .28 * np.exp(-tk * 18) * np.sin(2*np.pi*(52 + 90*np.exp(-tk*35))*tk))
            if k >= 3:
                th = np.arange(int(.08 * SR)) / SR
                add(int((t0 + b * beat + beat / 2) * SR), .035 * np.exp(-th * 60) * rng.standard_normal(len(th)), .2)
x = np.stack([L, R], 1)
t = np.arange(N) / SR
x *= (np.minimum(1, t / 1.0) * np.minimum(1, (DUR - t) / 2.5))[:, None]
x = np.tanh(x * 1.3); x /= np.abs(x).max() / .89
sf.write(ROOT / "build/music.wav", x.astype(np.float32), SR)
print("music", DUR)
