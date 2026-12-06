#!/usr/bin/env python3
"""Corrected subtitle words on Whisper's word times -> build/words.json.
The skit is shouted in Noakhali dialect over music, so only lines heard clearly are subtitled, written in plain Bangla.
Stretches that can't be made out get bracketed scene captions (SCENES) instead.
Each entry: (seg, [(start, end, word), ...]); times come from build/transcript.json and build/gaps.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tr = json.loads((ROOT / "build/transcript.json").read_text(encoding="utf-8"))["segments"]
gp = json.loads((ROOT / "build/gaps.json").read_text(encoding="utf-8"))
words = [w for s in tr for w in s["words"]] + [w for g in gp for w in g["words"]]

def at(t):
    """Whisper word that starts at time t (s)."""
    return min(words, key=lambda w: abs(w["start"] - t))

# (segment id, [(whisper start time of first token, how many whisper tokens it covers, corrected text)])
LINES = [
    (1, [(19.28, 1, "এটা"), (19.52, 1, "কই"), (19.74, 1, "পাইছস?"),
         (20.52, 1, "এটা"), (20.92, 1, "কই"), (21.06, 1, "পাইছস?"),
         (22.16, 1, "এটা"), (22.56, 1, "কই"), (22.70, 1, "পাইছস?")]),
    (2, [(23.16, 1, "এই"), (23.40, 1, "ভাই,"), (23.52, 1, "কী"), (23.68, 1, "হইছে?"),
         (23.86, 1, "ভাই,"), (24.00, 1, "কী"), (24.20, 2, "হইছে?")]),
    (3, [(26.42, 1, "এই,"), (26.74, 1, "তোর"), (26.96, 1, "বাচ্চা?"), (27.28, 1, "কোত্থেকে?")]),
    (4, [(28.00, 1, "এই"), (28.50, 1, "বাচ্চা"), (28.76, 1, "কোত্থেকে?")]),
    (5, [(29.34, 1, "এই"), (29.86, 1, "বাচ্চা"), (30.30, 2, "কোত্থেকে?")]),
    (6, [(45.20, 2, "নাম"), (45.46, 1, "কী?")]),
    (7, [(47.02, 1, "নাম"), (47.38, 1, "কী?"), (47.52, 2, "বাড়ি কোথায়?")]),
    (8, [(60.33, 1, "আপনারা"), (61.01, 1, "সবাই"), (61.33, 1, "সচেতন"), (61.69, 1, "হন।")]),
    (9, [(62.23, 1, "এরকম"), (62.63, 1, "আশেপাশে"), (63.47, 1, "যদি"), (63.63, 1, "বাচ্চা"), (64.01, 1, "ধরা"), (64.23, 1, "কাউকে"), (64.45, 1, "পান,")]),
    (10, [(64.77, 1, "অথবা"), (65.11, 2, "আপনারা"), (65.55, 1, "নিজেদের"), (65.89, 1, "বাচ্চাদের"), (66.33, 1, "একটু"), (66.53, 1, "সাবধানে"), (66.97, 1, "রাখবেন।")]),
    (11, [(67.68, 1, "অনেক"), (68.02, 1, "সময়"), (68.26, 1, "বাচ্চা"), (68.62, 1, "ধরারা")]),
    (14, [(69.00, 1, "এরকম"), (69.52, 2, "ছদ্মবেশে"), (70.08, 1, "এসে")]),
    (12, [(70.32, 1, "এরকম"), (71.18, 1, "উঠিয়ে"), (71.46, 1, "নিয়ে"), (71.64, 1, "যায়।")]),
    (13, [(72.00, 1, "আপনারা"), (72.46, 1, "সবাই"), (72.70, 1, "সচেতন"), (73.20, 1, "থাকবেন।")]),
]
# lines from the second pass (scripts/gaps2.py, 3 s windows) whose word times are approximate: (seg, [(start, end, word), ...])
MANUAL = [
    (20, [(10.75, 11.05, "কই"), (11.05, 11.45, "পাইছস?"), (11.75, 12.05, "কই"), (12.05, 12.40, "পাইছস?")]),
    (21, [(12.75, 13.60, "আম্মা!"), (13.70, 14.60, "আম্মা!"), (14.70, 15.80, "আম্মা!")]),
    (22, [(48.10, 48.45, "বাচ্চা"), (48.45, 48.90, "কোত্থেকে"), (48.90, 49.40, "আনছস?")]),
]
# bracketed scene captions where the dialogue can't be made out: [start, end, text], timed to what the frames show
SCENES = [
    [3.0, 8.8, "(খাবারের লোভ দেখিয়ে বাচ্চাকে কাছে ডাকছে…)"],
    [16.6, 19.2, "(বোরকা খুলতেই বেরিয়ে এল পুরুষ!)"],
    [31.6, 38.5, "(লোকজন ছুটে এসে ধরে ফেলল)"],
    [38.8, 44.9, "(চারপাশে ভিড় জমে গেল)"],
    [49.9, 54.7, "(ছেলেধরা ধরা পড়ল!)"],
    [55.0, 60.1, "(ধরা পড়ে কাঁদছে ছেলেধরা)"],
]
(ROOT / "build/scenes.json").write_text(json.dumps(SCENES, ensure_ascii=False), encoding="utf-8")
out = [{"w": w, "start": a, "end": b, "seg": seg} for seg, toks in MANUAL for a, b, w in toks]
for seg, toks in LINES:
    for t, n, txt in toks:
        first = at(t)
        i = words.index(first)
        last = words[i + n - 1]
        assert abs(first["start"] - t) < 0.05, (t, first)
        out.append({"w": txt, "start": first["start"], "end": min(last["end"], first["start"] + 1.2), "seg": seg})
out.sort(key=lambda x: x["start"])
(ROOT / "build/words.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "words")
