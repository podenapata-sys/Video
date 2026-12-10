#!/usr/bin/env python3
"""build/sync-report.md from build/timeline.json: anchors, cuts, source ranges, speeds, holds, action landings,
mouth/voice mismatches in the phone call (no lip sync), SFX used/missing."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
SC, M, S = TL["sc"], TL["marks"], TL["scenes"]
SF = json.loads((ROOT / "build/sfx_used.json").read_text())
L = []
L.append("# Sync report — Tanvir film (NASIMA JAHANGIR ENTERPRISE)\n")
L.append(f"Total {TL['total']:.2f} s (voice ends {TL['vo_end']:.2f} s + 6.0 s end-card hold). 30 fps, 1080×1920.\n")
L.append("Voice files on the master: " + ", ".join(f"{k} {a:.2f}–{b:.2f}" for k, (a, b) in TL["voice"].items()) + "\n")
L.append("## Scenes\n")
L.append("| scene | anchor word | word time | pause end | cut | offset (cut − word) | length | source range / speed / holds | in |")
L.append("|---|---|---|---|---|---|---|---|---|")
A = {r[0]: r for r in TL["anchors"]}
for s in S:
    a = A.get(s["id"])
    pr = "; ".join((f"{p['clip']} {p['a']:.2f}–{p['b']:.2f} s @ {p['speed']}×" if "clip" in p else
                    (f"hold first frame {p['hold_first']:.2f} s" if "hold_first" in p else f"hold {p['hold']:.2f} s")) for p in s["prog"])
    if s.get("push"): pr += f"; push-in {s['push'][0]:.3f}→{s['push'][1]:.3f}"
    if s.get("zoom"): pr += f"; scale {int(s['zoom']['s'] * 100)}% from bottom-left"
    if a and a[1] != "(start)":
        L.append(f"| {s['id']} | {a[1]} | {a[2]:.2f} | {a[3] if a[3] else '–'} | {s['cut']:.3f} | {s['cut'] - (a[3] or a[2]):+.3f} | {s['len']:.2f} | {pr} | {s['xin'] or 'cut'} |")
    else:
        lab = {"call_a": "end of vo01 (file)", "call_b1": "start of vo02 (file)", "call_c": "start of vo03 (file)",
               "call_d": "vo03 + 3.8 s"}.get(s["id"], "pause/word inside vo02" if s["id"].startswith("call_b") else "start")
        L.append(f"| {s['id']} | {lab} | – | – | {s['cut']:.3f} | – | {s['len']:.2f} | {pr} | {s['xin'] or 'cut'} |")
L.append("\nEvery anchored cut sits exactly 2 frames (0.067 s) before its anchor (word, or the pause end it snaps to). "
         "All anchors are within ±0.3 s.\n")
L.append("## Action landings\n")
L.append("| moment | lands at | target word | target time | diff |")
L.append("|---|---|---|---|---|")
W = TL["words"]
def wt(t, after): return next(w["start"] for w in W if w["w"].strip(".,।?") == t and w["start"] >= after)
rows = [("s05 counter lands ৳ 5,00,000", M["paanch"], "পাঁচ লাখ", wt("পাঁচ", 42)),
        ("s08 real card flips in (AI card src 4.0 s)", M["card"], "(brief: at 4.0 s of s08)", SC["s08"]["cut"] + 4.0),
        ("s11 thumb press", M["press"], "অটো রিমোট-কন্ট্রোল", wt("অটো", 67)),
        ("s10 grab lifts clean", M["lift"], "জিরো লিকেজ", wt("জিরো", 70)),
        ("s14 laptop closes", M["lid"], "সুনাম", wt("সুনাম", 90)),
        ("s15 hug", M["hug"], "প্রিয়জনদের", wt("প্রিয়জনদের", 96)),
        ("s09 call tap (dial_tone)", M["tap"], "সাথে সাথে কল দেন", wt("সাথে", 65))]
for n, t, w, tt in rows:
    L.append(f"| {n} | {t:.2f} | {w} | {tt:.2f} | {t - tt:+.2f} |")
L.append("\n**s10 note:** the grab only lifts clean at 3.5 s of the 4.03 s clip. With the brief's rule (first frame held 0.8 s, then 0.85×) "
         "the lift lands at %.2f s, on \"একটি দানাও সাগরে ঝরে না\", not on \"জিরো লিকেজ\" (%.2f s). Landing it on \"জিরো লিকেজ\" would need about 2.5× speed "
         "or a 4.7 s freeze, so the clip rule was kept. The \"Zero Leakage\" chip lands on \"জিরো\".\n" % (M["lift"], wt("জিরো", 70)))
L.append("**s09 note:** the narrator says \"সাথে সাথে\" at %.2f s, 0.34 s after the tap; the phone reaches his ear on \"কল দেন\".\n" % wt("সাথে", 65))

# ---- mouth / voice mismatches ----
OPEN = {"s04a_raw": [(0.75, 3.0, "open"), (4.75, 5.0, "slightly open")], "s04b_raw": [(0.0, 3.0, "moving")]}
VIS = {"s04a_raw": "tanvir", "s04b_raw": "supplier"}
def speech(spk):
    seg = []
    for w in W:
        if w.get("spk") != spk: continue
        if seg and w["start"] - seg[-1][1] < 0.25: seg[-1][1] = w["end"]
        else: seg.append([w["start"], w["end"]])
    return seg
SP = {k: speech(k) for k in ("tanvir", "supplier")}
def inter(a, b, segs): return [(max(a, x), min(b, y)) for x, y in segs if min(b, y) - max(a, x) > 0.2]
def minus(a, b, segs):
    out, t = [], a
    for x, y in sorted(segs):
        if y <= t or x >= b: continue
        if x > t: out.append((t, x))
        t = max(t, y)
    if t < b: out.append((t, b))
    return [(p, q) for p, q in out if q - p > 0.25]
mm = []
for s in S:
    if not s["id"].startswith("call"): continue
    t = s["cut"]
    for p in s["prog"]:
        if "clip" not in p:
            t += p.get("hold", p.get("hold_first", 0)); continue
        d = (p["b"] - p["a"]) / p["speed"]; a0, b0 = t, t + d
        f = lambda src: t + (src - p["a"]) / p["speed"]
        if p["clip"] in OPEN:
            who = VIS[p["clip"]]
            other = "supplier" if who == "tanvir" else "tanvir"
            ivs = [(max(a0, f(x)), min(b0, f(y)), k) for x, y, k in OPEN[p["clip"]] if min(b0, f(y)) > max(a0, f(x))]
            for x, y, k in ivs:                                     # mouth moves while this person is silent
                for q0, q1 in minus(x, y, SP[who]):
                    talk = " while the %s is talking" % other if inter(q0, q1, SP[other]) else " during silence"
                    mm.append((q0, q1, s["id"], p["clip"], f"{who.capitalize()}'s mouth is {k}{talk}"))
            closed = minus(a0, b0, [(x, y) for x, y, _ in ivs])     # mouth closed while this person speaks
            for c0, c1 in closed:
                for q0, q1 in inter(c0, c1, SP[who]):
                    if q1 - q0 > 0.25:
                        mm.append((q0, q1, s["id"], p["clip"], f"{who.capitalize()} is speaking but the mouth is closed"))
        elif p["clip"] == "s04_split":
            mm.append((a0, b0, s["id"], p["clip"], "split screen: both faces small, mouths not synced (as agreed in the fallback)"))
        t = b0
L.append("## Mouth vs voice (phone call, no lip sync)\n")
L.append("Every place where a visible mouth does not match the voice. Times are film time (m:ss.ss).\n")
L.append("| from | to | part | footage | what you see |")
L.append("|---|---|---|---|---|")
mmss = lambda x: f"{int(x // 60)}:{x % 60:05.2f}"
for a, b, sid, clip, why in sorted(mm):
    L.append(f"| {mmss(a)} | {mmss(b)} | {sid} | {clip} | {why} |")
L.append("\nRe-used footage: part d (s04a_raw 2.40–7.93 s, as the brief fixes it) repeats frames already used in part b "
         "(s04a_raw 1.86–4.05, 5.25–6.88 s), about 4–12 s apart.\n")

L.append("## Sound effects\n")
L.append("| file | at | source | length | level under voice |")
L.append("|---|---|---|---|---|")
for e in SF["used"]:
    L.append(f"| {e['file']} | {e['at']:.2f} | {e['src']:.2f} s | {e['dur']:.2f} s | {e['db']} dB{' (grows ' + str(e['ramp']) + '→0 dB)' if e.get('ramp') else ''} |")
L.append(f"\nMissing (skipped): {', '.join(SF['missing']) or 'none'}. dial_tone is only 1.0 s long (brief asked 2 s); used whole, never looped.\n")
L.append(f"Music: music_A_tension 0–{M['sil_a']:.2f} s (6-frame fade into the silence); music_B_hope from {M['sil_b']:.2f} s "
         f"(source offset {SF['music_B_offset']:.1f} s so its loudest 4 s sit on s15), 2.5 s fade-out. Ducking −16 dB under speech, −9 dB in pauses.\n")
(ROOT / "build/sync-report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[-60:]))
