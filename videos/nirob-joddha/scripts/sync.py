#!/usr/bin/env python3
"""STRICT VOICEOVER SYNC -> build/timeline.json (story times include the 3.0 s cold-open hook offset).
Line starts: Whisper first-word time snapped to the nearest pause end (build/pauses.json) within +-0.6 s. s07/s08 start inside a
pause-free phrase, so they use the word time. Cut = line start - 2 frames. Each clip is placed so its action frame (motion peak from
build/motion.json, chosen near the key word, or a visually judged frame) lands on its key word. Subtitle words use the brief's text,
mapped onto Whisper's word times per phrase (by count, or by character weight when counts differ)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
F = 1 / FPS
W = json.loads((ROOT / "build/words.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "build/pauses.json").read_text())
PH = json.loads((ROOT / "build/phrases.json").read_text(encoding="utf-8"))
MOT = json.loads((ROOT / "build/motion.json").read_text())
VO_END = 61.18                      # last speech (silencedetect at -38 dB)
TOTAL = round(VO_END + 0.6 + 6.0, 3)
CLIP = {f"s{n:02d}": d for n, d in zip(range(1, 14), [8.0, 7.92, 7.92, 8.0, 7.92, 8.0, 7.92, 7.92, 7.92, 8.0, 7.92, 8.0, 7.92])}

# corrected text per Whisper phrase (from the brief; follows the audio)
TEXT = [
    "ভোর চারটা।", "শহর তখনো ঘুমিয়ে...", "কিন্তু বন্দরের ঘুম নেই।",
    "ত্রিশ বছর ধরে এই জেটিতে প্রতিটা ভোর দেখেছেন রাফি চাচা।",
    "একসময় এই কাঁধেই বইতে হতো পাথরের বস্তা।", "পিঠ বেঁকে যেত...", "হাতের তালু ফেটে রক্ত ঝরত।",
    "আজ তাঁর পাশে আছে এক নীরব সঙ্গী...", "অটো রিমোট কন্ট্রোল গ্র্যাব।",
    "রোদ, বৃষ্টি, উত্তাল ঢেউ... সে থামে না। এক রিমোটের ইশারায়, জাহাজের বুক থেকে তুলে আনে হাজার টন পণ্য।",
    "প্রতিটা গ্র্যাবে শুধু কয়লা আর পাথর ওঠে না...", "ওঠে হাজারো মানুষের সংসার,", "সন্তানের পড়াশোনা, মায়ের ওষুধ।",
    "দিন শেষে রাফি চাচা আলতো করে হাত রাখেন তার গায়ে...", "যেন পুরনো এক বন্ধুকে বলছেন,", "\"আজও তুই আমাকে একা ছাড়িসনি।\"",
    "সে শুধু লোহার যন্ত্র নয়...", "সে বন্দরের নীরব যোদ্ধা।",
    "আপনার মেরিন কার্গো হ্যান্ডলিং হোক আরও দ্রুত, নিরাপদ এবং আধুনিক।", "নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ...",
    "অটো রিমোট কন্ট্রোল গ্র্যাব সেলস, রেন্টাল এবং সার্ভিসিংয়ে আপনার বিশ্বস্ত সঙ্গী।",
]
assert len(TEXT) == len(PH)

def pause_end_near(t):
    c = min(P, key=lambda p: abs(p["end"] - t))
    return c["end"] if abs(c["end"] - t) <= 0.6 else None

# corrected subtitle words on audio times; a phrase's first word starts at its pause end (Whisper pads the span start)
SUB = []
for i, txt in enumerate(TEXT):
    ws = [w for w in W if w["ph"] == i]
    toks = txt.split()
    pe = pause_end_near(ws[0]["start"]) if i else None
    if pe is not None and pe > ws[0]["start"]:
        ws[0] = dict(ws[0], start=pe)
    if len(ws) == len(toks):
        times = [(w["start"], w["end"]) for w in ws]
    else:
        a, b = ws[0]["start"], ws[-1]["end"]
        wt = [len(t.strip('.,।"')) + 1 for t in toks]
        tot, acc, times = sum(wt), 0, []
        for x in wt:
            times.append((round(a + (b - a) * acc / tot, 3), round(a + (b - a) * (acc + x) / tot, 3)))
            acc += x
    for t, (s, e) in zip(toks, times):
        SUB.append({"w": t, "start": round(s, 3), "end": round(e, 3), "ph": i})

def word_t(phrase, k):
    return [w for w in SUB if w["ph"] == phrase][k]["start"]

# (scene, first words, phrase, word index in phrase, key word label, key phrase, key word index, action mode)
LINES = [
    ("s01", "ভোর চারটা", 0, 0, None, None, None, None),
    ("s02", "ত্রিশ বছর", 3, 0, "রাফি চাচা", 3, 8, ("visual", 5.6, "Rafi stops walking, looks at the ship")),
    ("s03", "একসময়", 4, 0, "পিঠ বেঁকে যেত", 5, 0, ("motion", None, "heaviest step under the sack")),
    ("s04", "হাতের তালু", 6, 0, "ফেটে", 6, 2, ("motion", None, "hands tighten on the rope")),
    ("s05", "আজ তাঁর", 7, 0, "নীরব সঙ্গী", 7, 5, ("motion", None, "grab swings fully into view")),
    ("s06", "রোদ", 9, 0, "উত্তাল ঢেউ", 9, 2, ("motion", None, "big wave crash")),
    ("s07", "এক রিমোটের", 9, 7, "জাহাজের বুক", 9, 10, ("motion", None, "jaws slam into the coal")),
    ("s08", "তুলে আনে", 9, 13, "তুলে আনে", 9, 13, ("motion", None, "thumb presses the joystick")),
    ("s09", "প্রতিটা গ্র্যাবে", 10, 0, "কয়লা আর পাথর", 10, 3, ("motion", None, "coal starts pouring")),
    ("s10", "ওঠে হাজারো", 11, 0, "সন্তানের পড়াশোনা", 12, 0, ("motion", None, "daughter takes the schoolbag")),
    ("s11", "দিন শেষে", 13, 0, "আলতো করে হাত রাখেন", 13, 4, ("motion", None, "Rafi's first pat on the grab")),
    ("s12", "সে শুধু", 16, 0, "নীরব যোদ্ধা", 17, 2, None),
    ("s13", "আপনার মেরিন", 18, 0, "নাসিমা জাহাঙ্গীর", 19, 0, None),
]
rows, scenes = [], []
for sc, fw, ph, k, key, kph, kk, act in LINES:
    wt = [w for w in W if w["ph"] == ph][k]["start"]
    pe = pause_end_near(wt) if k == 0 and ph else None
    start = pe if pe is not None else (0.0 if ph == 0 else wt)
    if pe is not None and abs(pe - wt) > 1.0:
        raise SystemExit(f"STOP: {sc} transcript {wt} vs pause {pe} disagree by > 1 s")
    rows.append((sc, fw, wt, pe, start))
    scenes.append({"id": sc, "first": fw, "line_start": round(start, 3), "word_t": wt, "pause_end": pe,
                   "key": key, "key_t": word_t(kph, kk) if key else None, "act": act})
for i, s in enumerate(scenes):
    s["cut"] = 0.0 if i == 0 else round(s["line_start"] - 2 * F, 3)
for i, s in enumerate(scenes):
    s["end"] = scenes[i + 1]["cut"] if i + 1 < len(scenes) else TOTAL
    s["len"] = round(s["end"] - s["cut"], 3)
    s["line_end"] = scenes[i + 1]["line_start"] if i + 1 < len(scenes) else VO_END

import numpy as np
def local_max(sc):
    d = np.array(MOT[sc])
    thr = np.percentile(d, 50)
    return [((i + 1) / 24, float(d[i])) for i in range(2, len(d) - 2) if d[i] == d[i - 2:i + 3].max() and d[i] >= thr]

# clip placement: source offset o (s), speed r (source s per film s), hold at the end
for s in scenes:
    clip, L = CLIP[s["id"]], s["len"]
    s["speed"], s["hold"] = 1.0, 0.0
    if s["act"] is None:
        o = 0.3 if s["id"] != "s13" else 0.0
        s["action_t"] = None
    else:
        rel = s["key_t"] - s["cut"]                      # key word, seconds after the cut
        mode, vis, _ = s["act"]
        if mode == "visual":
            a = vis
        else:                                            # motion peak whose placement needs the least clamping, then strongest
            cands = local_max(s["id"])
            def err(c):
                o = c[0] - rel
                oc = min(max(o, 0.0), max(0.0, clip - L))
                return (round(abs(o - oc), 2), -c[1])
            a = min(cands, key=err)[0]
        o = a - rel
        s["action_src"] = round(a, 3)
    o = max(0.0, o)
    if o + L > clip:                                    # clip runs short: keep the action placement, slow only if still needed
        if s["act"] is None:
            o = 0.0
            r = max(0.75, clip / L)
            s["speed"] = round(r, 3)
            s["hold"] = round(max(0.0, L - clip / r), 3)
        else:
            s["hold"] = round(L - (clip - o), 3)
    s["offset"] = round(o, 3)
    if s["act"] is not None:
        s["action_t"] = round(s["cut"] + (s["action_src"] - o) / s["speed"], 3)
        s["action_diff"] = round(s["action_t"] - s["key_t"], 3)

# ---- cold-open hook: flash-forward to s11's quote before the story; every story time moves later by HOOK ----
HOOK = 3.0
QPH = 15                                                # "আজও তুই আমাকে একা ছাড়িসনি।"
qw = [w for w in SUB if w["ph"] == QPH]
s11 = next(s for s in scenes if s["id"] == "s11")
VO_AT = 0.30                                            # the quote starts 0.30 s into the hook
hook = {"len": HOOK, "src": "s11", "src_start": round(max(0.0, s11["action_src"] - 0.5), 3),
        "vo": [qw[0]["start"], qw[-1]["end"]], "vo_at": VO_AT, "pat_t": round(min(s11["action_src"], 0.5), 3)}
hook_words = [dict(w, start=round(w["start"] - qw[0]["start"] + VO_AT, 3), end=round(w["end"] - qw[0]["start"] + VO_AT, 3)) for w in qw]
for s in scenes:
    for k in ("cut", "end", "line_start", "line_end", "key_t", "action_t", "word_t", "pause_end"):
        if s.get(k) is not None:
            s[k] = round(s[k] + HOOK, 3)
for w in SUB:
    w["start"] = round(w["start"] + HOOK, 3); w["end"] = round(w["end"] + HOOK, 3)
TOTAL = round(TOTAL + HOOK, 3); VO_END = round(VO_END + HOOK, 3)
tl = {"fps": FPS, "total": TOTAL, "vo_end": VO_END, "hook": hook, "hook_words": hook_words, "scenes": scenes, "words": SUB}
(ROOT / "build/timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{'scene':5} {'first words':18} {'transcript':>10} {'pause end':>9} {'start':>7} {'line end':>8} {'cut':>7}")
for s in scenes:
    print(f"{s['id']:5} {s['first']:18} {s['word_t']:10.2f} {s['pause_end'] if s['pause_end'] is not None else '-':>9} {s['line_start']:7.2f} {s['line_end']:8.2f} {s['cut']:7.3f}")
print()
for s in scenes:
    extra = f" action src {s['action_src']:.2f} -> {s['action_t']:.2f} vs key {s['key_t']:.2f} (diff {s['action_diff']:+.2f})" if s.get("action_t") else ""
    print(f"{s['id']} len {s['len']:.2f} offset {s['offset']:.2f} speed {s['speed']} hold {s['hold']:.2f}{extra}")
print("TOTAL", TOTAL)
