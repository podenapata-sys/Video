// Original background music, synthesised from scratch (no samples, no licences): I–V–vi–IV in C at 96 bpm.
const fs = require('fs');
const SR = 44100, DUR = 46, N = SR * DUR;
const L = new Float32Array(N), R = new Float32Array(N);
const hz = m => 440 * Math.pow(2, (m - 69) / 12);
const beat = 60 / 96, bar = beat * 4;
const chords = [{ t: [60, 64, 67], b: 48 }, { t: [59, 62, 67], b: 43 }, { t: [60, 64, 69], b: 45 }, { t: [60, 65, 69], b: 41 }];
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
function add(i, v, pan) { if (i < 0 || i >= N) return; L[i] += v * (1 - pan) ; R[i] += v * (1 + pan); }

const bars = Math.ceil(DUR / bar);
for (let k = 0; k < bars; k++) {
  const c = chords[k % 4], t0 = k * bar;
  // pad: detuned sine pairs, slow attack, overlaps into the next bar
  for (const m of [...c.t, c.t[0] - 12]) {
    const f = hz(m), amp = m < 55 ? 0.035 : 0.03;
    const s0 = Math.floor(t0 * SR), len = Math.floor((bar + 0.6) * SR);
    for (let j = 0; j < len; j++) {
      const t = j / SR;
      const env = Math.min(1, t / 0.45) * (t > bar ? Math.max(0, 1 - (t - bar) / 0.6) : 1);
      const v = amp * env * (Math.sin(2 * Math.PI * f * 1.0015 * t) + Math.sin(2 * Math.PI * f * 0.9985 * t) + 0.25 * Math.sin(2 * Math.PI * 2 * f * t));
      add(s0 + j, v, m % 2 ? 0.25 : -0.25);
    }
  }
  // pluck arpeggio in eighth notes
  const pat = [0, 1, 2, 3, 2, 1, 0, 2];
  const notes = [...c.t.map(x => x + 12), c.t[0] + 24];
  for (let e = 0; e < 8; e++) {
    const m = notes[pat[e]], f = hz(m), s0 = Math.floor((t0 + e * beat / 2) * SR), len = Math.floor(0.9 * SR);
    const amp = (k === 0 && e < 2) ? 0.02 : 0.055;
    for (let j = 0; j < len; j++) {
      const t = j / SR, env = Math.exp(-t / 0.2) * Math.min(1, t / 0.004);
      add(s0 + j, amp * env * (Math.sin(2 * Math.PI * f * t) + 0.3 * Math.sin(4 * Math.PI * f * t) * Math.exp(-t / 0.08)), e % 2 ? 0.35 : -0.35);
    }
  }
  // bass + soft kick from the reveal (10 s) to the end
  if (t0 >= 9.9) {
    for (const bt of [0, 2]) {
      const s0 = Math.floor((t0 + bt * beat) * SR);
      for (let j = 0; j < Math.floor(beat * 1.8 * SR); j++) {
        const t = j / SR, env = Math.exp(-t / 0.45) * Math.min(1, t / 0.01), f = hz(c.b);
        add(s0 + j, 0.07 * env * (Math.sin(2 * Math.PI * f * t) + 0.5 * Math.sin(4 * Math.PI * f * t)), 0);
      }
      let ph = 0;
      for (let j = 0; j < Math.floor(0.35 * SR); j++) {
        const t = j / SR, f = 45 + 75 * Math.exp(-t / 0.03); ph += 2 * Math.PI * f / SR;
        add(s0 + j, 0.22 * Math.exp(-t / 0.09) * Math.sin(ph), 0);
      }
    }
    // off-beat shaker: high-passed noise
    for (let e = 0; e < 4; e++) {
      const s0 = Math.floor((t0 + e * beat + beat / 2) * SR); let prev = 0;
      for (let j = 0; j < Math.floor(0.08 * SR); j++) {
        const n = rnd(), hp = n - prev; prev = n;
        add(s0 + j, 0.018 * Math.exp(-j / SR / 0.025) * hp, e % 2 ? 0.3 : -0.3);
      }
    }
  }
}
// whooshes on scene changes: low-passed noise swelling into the cut
for (const tc of [4.75, 9.85, 28.9, 34.85, 40.25]) {
  const len = Math.floor(0.9 * SR), s0 = Math.floor((tc - 0.6) * SR); let lp = 0;
  for (let j = 0; j < len; j++) {
    const t = j / SR, x = t / 0.9;
    const env = x < 0.67 ? Math.pow(x / 0.67, 2) : Math.exp(-(x - 0.67) * 12);
    const a = 0.02 + 0.25 * env; lp += a * (rnd() - lp);
    add(s0 + j, 0.22 * env * lp, Math.sin(t * 6) * 0.4);
  }
}
// master: fades, gentle limit, 16-bit WAV
let peak = 0;
for (let i = 0; i < N; i++) {
  const t = i / SR, g = Math.min(1, t / 0.8) * Math.min(1, (DUR - t) / 2.5);
  L[i] = Math.tanh(L[i] * 1.2) * g; R[i] = Math.tanh(R[i] * 1.2) * g;
  peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
}
const norm = 0.89 / peak, buf = Buffer.alloc(44 + N * 4);
buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16);
buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28);
buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { buf.writeInt16LE(Math.round(L[i] * norm * 32767), 44 + i * 4); buf.writeInt16LE(Math.round(R[i] * norm * 32767), 46 + i * 4); }
fs.writeFileSync(process.argv[2] || 'music.wav', buf);
console.log('peak before norm', peak.toFixed(3));
