#!/usr/bin/env python3
"""STEP 2 sync -> build/timeline.json.
Anchors: each scene starts 2 frames before its anchor word; a word that follows a pause snaps to that pause's end (+-0.6 s).
Phone-call block uses the voice-file boundaries (build/voice.json) and the user's no-lip-sync fallback.
Subtitle words use corrected text mapped onto Whisper's word times. Token syntax: "a_b" = one unit shown as "a b";
"word{2}" = one text token spanning 2 Whisper words."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FPS = 24; F = 1 / FPS
W = json.loads((ROOT / "build/words.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "build/pauses.json").read_text())


# Whisper cut phrase 9 at "দুশ" (52.65): its tail was re-transcribed separately (51.0-55.5 s)
W = [w for w in W if not (w["ph"] == 9 and w["start"] >= 52.6)]
for t, (a, b) in [("দুশ্চিন্তায়", (52.66, 53.42)), ("দিশে", (53.42, 54.10)), ("হারা", (54.10, 54.36)), ("হয়ে", (54.36, 54.58)),
                  ("পরেন", (54.58, 54.80)), ("তান্ভির।", (54.80, 55.32))]:
    W.append({"w": t, "start": a, "end": b, "p": 1.0, "ph": 9})
W.sort(key=lambda w: w["start"])

TEXT = {
    0: "অফিসের সবাই যখন দিন শেষে বাড়ি ফেরে।",
    1: "তানভীরের আসল লড়াই শুরু হয় ঠিক তখনই।",
    2: "চট্টগ্রাম আউটার অ্যাঙ্কোরেজে জাহাজের নিজস্ব গ্র্যাব দিয়ে প্রচুর পরিমাণে সরিষা লিক হয়ে সাগরে পড়ে যাচ্ছে।",
    3: "ভাই...",
    4: "শুনুন।",
    5: "জাহাজের গ্র্যাবে তো প্রচুর সরিষা লিক করছে।",
    6: "আপনাদের গ্র্যাব দেওয়া যাবে?",
    7: "ভাই, সরিষা তো খুব মিহি দানা।",
    8: "আমাদের গ্র্যাবে ও কিছুটা লিক হবে, ধরেন প্রতি গ্র্যাবে পাঁচ-দশ{2} কেজির মতো।",
    9: "তানভীরের মাথায় মুহূর্তে হিসাব ঘুরে যায়। প্রতি গ্র্যাবে দশ কেজি মানে প্রায় পাঁচ লাখ টাকার সরিষা লস। "
       "একদিকে অফিসের সিইও ও বসের একের পর এক_কল, অন্যদিকে আজকে পরিবারের সাথে একটি অনুষ্ঠানে যাওয়ার কথা, "
       "সব মিলিয়ে চরম দুশ্চিন্তায় দিশেহারা{2} হয়ে পড়েন তানভীর।",
    10: "ঠিক সেই মুহূর্তেই তানভীরের মনে পড়ে একটি নির্ভরযোগ্য{2} নাম।",
    11: "নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ।",
    12: "এক মুহূর্ত দেরি না করে তিনি সাথে সাথে কল দেন।",
    13: "চট্টগ্রাম আউটার অ্যাঙ্কোরেজে আমাদের অটো রিমোট-কন্ট্রোল{2} গ্র্যাব নিশ্চিত করে শতভাগ{2} জিরো লিকেজ। "
        "সরিষার মতো সূক্ষ্ম দানাদার পণ্যের একটি দানাও{2} সাগরে ঝরে না। জাহাজের ডেকে দাঁড়িয়ে আমাদের গ্র্যাব সুপারভাইজার "
        "সরাসরি কাজ তদারকি{2} করেন। আর যেকোনো{2} সমস্যা হলে সাথে সাথে রওনা হতে ওয়ার্কশপে টুলস নিয়ে চব্বিশ ঘণ্টা প্রস্তুত "
        "থাকে আমাদের টেকনিক্যাল টিম।",
    14: "তাই তানভীরের মতো কর্পোরেট প্রফেশনালরা অফিসে রাখে নিজের সুনাম। আর সময়মতো{2} যোগ দিতে পারেন প্রিয়জনদের আয়োজনে।",
    15: "কারণ আমরা মানুষের ভরসার জায়গা।",
    16: "নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ।",
}
SPK = {3: "tanvir", 4: "tanvir", 5: "tanvir", 6: "tanvir", 7: "supplier", 8: "supplier"}

def pause_end_near(t):
    c = min(P, key=lambda p: abs(p["end"] - t))
    return c["end"] if abs(c["end"] - t) <= 0.6 else None

SUB = []
for ph, txt in TEXT.items():
    ws = [w for w in W if w["ph"] == ph]
    toks = []
    for tk in txt.split():
        m = re.match(r"(.*)\{(\d)\}$", tk)
        toks.append((m.group(1), int(m.group(2))) if m else (tk, 1))
    need = sum(n for _, n in toks)
    if need != len(ws):
        raise SystemExit(f"phrase {ph}: text needs {need} Whisper words, Whisper has {len(ws)}: {[w['w'] for w in ws]}")
    k = 0
    for t, n in toks:
        a, b = ws[k]["start"], ws[k + n - 1]["end"]
        SUB.append({"w": t.replace("_", " "), "start": a, "end": b, "ph": ph, "spk": SPK.get(ph)})
        k += n
    # a phrase's first word starts at its pause end when Whisper pads the start
    first = next(x for x in SUB if x["ph"] == ph)
    pe = pause_end_near(first["start"])
    if pe is not None and pe > first["start"] and ph:
        first["start"] = round(pe, 3)

def word(text, after=0.0):
    return next(w for w in SUB if w["w"].strip('.,।?') == text and w["start"] >= after)
def anchor(text, after=0.0):
    w = word(text, after)
    pe = pause_end_near(w["start"])
    t = pe if pe is not None else w["start"]
    if pe is not None and abs(pe - w["start"]) > 1.0:
        raise SystemExit(f"STOP: {text} transcript {w['start']} vs pause {pe} disagree by > 1 s")
    return w["start"], pe, round(t - 2 * F, 3)

# voice-file boundaries
VJ = json.loads((ROOT / "build/voice.json").read_text())
VB = {v["file"]: (v["start"], v["end"]) for v in VJ["files"]} if isinstance(VJ, dict) and "files" in VJ else {k: tuple(v) for k, v in VJ.items()}
VO_END = max(e for _, e in VB.values())
TOTAL = round(VO_END + 6.0, 3)

ANCH = [  # scene, anchor words, after
    ("s01", None, 0), ("s02", "তানভীরের", 3.0), ("s03", "চট্টগ্রাম", 7.0),
    ("s05", "তানভীরের", 37.0), ("s06", "একদিকে", 44.0), ("s07", "সব", 50.0),
    ("s08", "ঠিক", 56.0), ("s09", "এক", 63.0), ("s11", "চট্টগ্রাম", 67.0), ("s10", "শতভাগ", 70.0),
    ("s12", "জাহাজের", 78.0), ("s13", "আর", 83.0), ("s14", "তাই", 91.0), ("s15", "আর", 96.0), ("s16", "কারণ", 99.0)]
cut, rep = {}, []
for sid, txt, after in ANCH:
    if txt is None:
        cut[sid] = 0.0; rep.append((sid, "(start)", 0.0, None, 0.0)); continue
    wt_, pe, c = anchor(txt, after)
    cut[sid] = c; rep.append((sid, txt, wt_, pe, c))
v1, v2, v3, v4, v5 = (VB[f"vo0{i}_" + ("tanvir" if i == 2 else "supplier" if i == 3 else "narrator")] for i in range(1, 6))
# phone call block, from the voice-file boundaries:
#  a) s04_split 0-1.2 (ring)            b) vo02 0-7.3 s: s04a_lipsync, frame-exact, 1.0x
#  c) rest of vo02: s04_split from 2.0  d) vo03 first 3.8 s: s04b_raw (supplier)
#  e) supplier continues off-screen: s04a_new 0-8.0 (mouth closed), >= 0.8x to fill, then hold, push-in 1.00->1.05
# s04a_raw is no longer used. Missing clips fall back (lipsync -> s04a_new 0-7.3 -> s04_split placeholder).
HAVE = lambda c: (ROOT / f"scenes/{c}.mp4").exists()
B_CLIP = "s04a_lipsync" if HAVE("s04a_lipsync") else "s04a_new" if HAVE("s04a_new") else None
E_CLIP = "s04a_new" if HAVE("s04a_new") else None
cut["call_a"] = round(v1[1], 3)                 # end of vo01
b0 = round(v2[0], 3)                            # start of vo02
cut.update({"call_b": b0, "call_c": round(b0 + 7.3, 3), "call_d": round(v3[0], 3), "call_e": round(v3[0] + 3.8, 3)})
ORDER = ["s01", "s02", "s03", "call_a", "call_b", "call_c", "call_d", "call_e",
         "s05", "s06", "s07", "s08", "s09", "s11", "s10", "s12", "s13", "s14", "s15", "s16"]
S = []
for i, sid in enumerate(ORDER):                  # cuts sit on the 24 fps frame grid
    S.append({"id": sid, "cut": round(round(cut[sid] * FPS) / FPS, 4)})
TOTAL = round(round(TOTAL * FPS) / FPS, 4)
for i, s in enumerate(S):
    s["end"] = S[i + 1]["cut"] if i + 1 < len(S) else TOTAL
    s["len"] = round(s["end"] - s["cut"], 3)
SC = {s["id"]: s for s in S}
L = lambda sid: SC[sid]["len"]
CLIP = lambda c, a, b, r=1.0: {"clip": c, "a": round(a, 3), "b": round(b, 3), "speed": r}
def fill(sid, a, r, clip=None, maxb=None, pre=None):
    """play `clip` from a at speed r for the whole section; hold the last frame if the usable range ends first."""
    clip = clip or sid
    n = L(sid) - (pre or 0)
    b = a + n * r
    prog = [{"hold_first": pre}] if pre else []
    if maxb is not None and b > maxb:
        prog += [CLIP(clip, a, maxb, r), {"hold": round(n - (maxb - a) / r, 3)}]
    else:
        prog.append(CLIP(clip, a, b, r))
    return prog
PROG = {
    "s01": fill("s01", 0.0, 1.5, maxb=8.0),
    "s02": [CLIP("s02", 0.0, 3.0, round(3.0 / L("s02"), 3))] if 3.0 / L("s02") >= 0.75 else fill("s02", 0.0, 0.75, maxb=3.0),
    "s03": [CLIP("s03", 0.0, 4.03, 0.75), CLIP("s02", 3.0, round(3.0 + L("s03") - 4.03 / 0.75, 3), 1.0)],
    "call_a": [CLIP("s04_split", 0.0, L("call_a"), 1.0)],
    "call_b": ([CLIP(B_CLIP, 0.0, L("call_b"), 1.0)] if B_CLIP else
               [CLIP("s04_split", 1.2, 7.93, 1.0), {"hold": round(L("call_b") - 6.73, 3)}]),     # PLACEHOLDER
    "call_c": [CLIP("s04_split", 2.0, 2.0 + L("call_c"), 1.0)],
    "call_d": [CLIP("s04b_raw", 0.0, L("call_d"), 1.0)],            # 3.8 s at 0.99x was interpolated for nothing: play 1:1
    "call_e": (fill("call_e", 0.0, max(0.8, min(1.0, 8.0 / L("call_e"))), clip=E_CLIP, maxb=8.0) if E_CLIP else
               [CLIP("s04_split", 0.0, L("call_e"), 1.0)]),                                      # PLACEHOLDER
    "s05": fill("s05", 0.0, 1.0, maxb=7.93),
    "s06": fill("s06", 0.0, 1.0, maxb=7.93),
    "s07": fill("s07", 0.0, 1.0, maxb=7.93),
    "s08": fill("s08", 0.0, 1.0, maxb=7.93),
    "s09": fill("s09", 1.0, 1.0, maxb=5.0),
}
# s11: press (src 0.45) lands on "অটো": hold the first frame, then 1.0x (0.65x interpolation warped the gloved thumb)
auto_t = word("অটো", 67.0)["start"]
pre11 = round(max(0.0, auto_t - SC["s11"]["cut"] - 0.45), 3)
PROG["s11"] = fill("s11", 0.0, 1.0, maxb=3.3, pre=pre11)
PROG["s10"] = fill("s10", 0.0, 0.85, maxb=4.03, pre=0.8)
PROG["s12"] = fill("s12", 0.5, 1.0, maxb=5.7)
PROG["s13"] = fill("s13", 0.0, 1.0, maxb=7.93)                  # 0.95x interpolation ghosted the toolbox: 1.0x + hold
# s14: lid shut (src 4.9) lands on "সুনাম"
sunam = word("সুনাম", 90.0)["start"]
a14 = round(max(0.0, 4.9 - (sunam - SC["s14"]["cut"])), 3)
PROG["s14"] = fill("s14", a14, 1.0, maxb=5.0)
# s15: hug (src 1.5) lands on "প্রিয়জনদের"
priyo = word("প্রিয়জনদের", 96.0)["start"]
r15 = round(max(0.75, min(1.0, 1.5 / (priyo - SC["s15"]["cut"]))), 3)
PROG["s15"] = fill("s15", 0.0, r15, maxb=7.93)
PROG["s16"] = fill("s16", 0.0, 1.0, maxb=7.93)
XIN = {"s02": 6, "s03": 6, "call_a": 4, "s05": 6, "s06": 6, "s07": 4, "s09": 0, "s11": 6, "s10": 6, "s12": 6, "s13": 6,
       "s14": 12, "s15": 6, "s16": 14}   # frames at 24 fps (6 f = 0.25 s)
for s in S:
    s["prog"] = PROG[s["id"]]
    s["xin"] = XIN.get(s["id"], 0)
    s["split"] = any(p.get("clip") == "s04_split" for p in s["prog"])
    s["placeholder"] = s["id"] in ("call_b", "call_e") and s["split"]
    if s["id"] == "call_b" and not s["split"]: s["push"] = [1.0, 1.06]
    if s["id"] == "call_d": s["push"] = [1.0, 1.05]
    if s["id"] == "call_e" and not s["split"]: s["push"] = [1.0, 1.05]
    if s["id"] == "s11": s["push"] = [1.0, 1.05]
    if s["id"] == "s13": s["zoom"] = {"s": 1.16, "ax": 0.0, "ay": 1.0}

# source time -> film time for a scene's program
def film_t(sid, clip, src):
    s = SC[sid]; t = s["cut"]; pend = 0.0
    for p in s["prog"]:
        if "hold_first" in p: t += p["hold_first"]; continue
        if "hold" in p: t += p["hold"]; continue
        if p["clip"] == clip and p["a"] - 1e-6 <= src <= p["b"] + 1e-6:
            return round(t + (src - p["a"]) / p["speed"], 3)
        t += (p["b"] - p["a"]) / p["speed"]
    return None

paanch = word("পাঁচ", 42.0)["start"]
marks = {"sil_a": v4[1], "sil_b": v5[0], "paanch": paanch, "notes": round(SC["s06"]["cut"] + 0.35, 3),
         "card": film_t("s08", "s08", 4.0), "zero": word("জিরো", 70.0)["start"], "auto": auto_t,
         "lift": film_t("s10", "s10", 3.5), "press": film_t("s11", "s11", 0.45), "sunam": sunam, "priyo": priyo,
         "gpanel": round(SC["s14"]["cut"] + 0.5, 3), "tap": film_t("s09", "s09", 2.6), "lid": film_t("s14", "s14", 4.9),
         "hug": film_t("s15", "s15", 1.5), "tools": film_t("s13", "s13", 1.0)}

# ---------- subtitle chunks ----------
# clauses split at , । ... ? ; a clause > 7 words splits into balanced pieces (never right after a number word);
# a short clause (<= 2 words) joins its neighbour in the same phrase and scene when the result stays <= 7 words.
NUMW = ("পাঁচ", "দশ", "চব্বিশ", "পাঁচ-দশ", "একের", "শতভাগ", "প্রতি")
c16 = SC["s16"]["cut"]
CALL = lambda sid: "call" if sid in ("call_b", "call_c") else sid      # the jump cuts inside part b keep one subtitle flow
def scene_of(t):
    return [s for s in S if s["cut"] <= t + 1e-6][-1]["id"]
clauses, cur = [], []
for w in SUB:
    if w["start"] >= c16 - 0.01: break
    if cur and (cur[-1]["ph"] != w["ph"] or CALL(scene_of(cur[-1]["start"])) != CALL(scene_of(w["start"]))
                or cur[-1]["w"].endswith((",", "।", "...", "?"))):
        clauses.append(cur); cur = []
    cur.append(w)
clauses.append(cur)
same = lambda x, y: x[0]["ph"] == y[0]["ph"] and CALL(scene_of(x[0]["start"])) == CALL(scene_of(y[0]["start"]))
j = []
for cl in clauses:
    if j and same(j[-1], cl) and (len(cl) <= 2 or len(j[-1]) <= 2) and len(j[-1]) + len(cl) <= 7 \
            and not j[-1][-1]["w"].endswith(("...",)):
        j[-1] = j[-1] + cl
    else:
        j.append(cl)
merged = []
for cl in j:
    n = len(cl)
    if n <= 7:
        merged.append(cl); continue
    k = -(-n // 7); size = n / k; idx = 0
    for i in range(k):
        e = n if i == k - 1 else round((i + 1) * size)
        while 0 < e < n and (cl[e - 1]["w"] in NUMW or cl[e - 1]["w"] in ("ও", "আর")): e += 1
        if e > idx: merged.append(cl[idx:e]); idx = e
subs = []
sil_a, sil_b = v4[1], v5[0]
for n, ch in enumerate(merged):
    a = ch[0]["start"]; sid = scene_of(a)
    nxt = merged[n + 1][0]["start"] if n + 1 < len(merged) else c16
    lim = SC[sid]["end"]
    b = min(nxt, lim, max(ch[-1]["end"] + 0.35, a + 0.5 + 0.3 * len(ch)))
    if ch[0]["w"] == "ভাই..." and ch[0]["ph"] == 3:
        b = nxt                                         # keep "ভাই..." on through Tanvir's pause
    if a < sil_a: b = min(b, sil_a)                     # nothing in the 1.5 s silence
    subs.append({"start": round(a, 3), "end": round(b, 3), "text": " ".join(w["w"] for w in ch), "spk": ch[0]["spk"], "scene": sid})

# ---------- SFX (file, film time, source offset, duration, dB under voice, fade-out) ----------
def fx(file, at, dur, db=12, src=0.0, fade=0.3, ramp=None):
    return {"file": file, "at": round(at, 3), "src": src, "dur": dur, "db": db, "fade": fade, **({"ramp": ramp} if ramp else {})}
c = SC
SFX = [
    fx("clock_tick", 0.0, c["s03"]["cut"], db=18, fade=0.4),
    fx("light_click", film_t("s01", "s01", 3.0) - 0.05, 0.35, db=11, src=0.95, fade=0.15),
    fx("light_click", film_t("s01", "s01", 4.27) - 0.05, 0.35, db=12, src=2.0, fade=0.15),
    fx("seeds_splash", c["s03"]["cut"] + 0.2, 2.0, db=13, src=0.8),
    fx("seeds_splash", c["s03"]["cut"] + 4.03 / 0.75 - 0.1, 3.3, db=13, src=0.8, fade=2.0),
    fx("phone_ring", c["call_a"]["cut"], 1.22, db=11, src=0.05, fade=0.2),
    fx("sub_drop", paanch - 0.55, 2.5, db=6),
    fx("phone_vibrate", marks["notes"], 0.9, db=12, fade=0.2),
    fx("phone_vibrate", marks["notes"] + 0.5, 0.9, db=12, fade=0.2),
    fx("notif_ding", marks["notes"] + 1.0 - 0.0, 0.5, db=11, src=0.45, fade=0.25),
    fx("heartbeat", marks["sil_a"] - 3.0, 3.0, db=11, fade=0.02, ramp=-14),
    fx("breath", marks["sil_a"] + 0.2, 1.2, db=12, src=0.1, fade=0.4),
    fx("card_whoosh", marks["card"] - 0.3, 1.2, db=11, src=0.0, fade=0.4),
    fx("dial_tone", marks["tap"], 1.0, db=13, fade=0.3),
    fx("remote_click", marks["press"] - 0.2, 0.6, db=11, fade=0.2),
    fx("steel_thud_b", marks["lift"] - 0.1, 0.9, db=11, src=3.05, fade=0.4),
    fx("walkie_crackle", c["s12"]["cut"] + 0.05, 1.5, db=13, src=0.95, fade=0.3),
    fx("tool_clink", marks["tools"], 1.45, db=12, fade=0.3),
    fx("success_chime", marks["gpanel"], 1.5, db=11),
    fx("laptop_close", marks["lid"] - 0.15, 1.4, db=11, fade=0.3),
    fx("party_ambience", c["s15"]["cut"], c["s15"]["len"] + 1.0, db=14, src=1.0, fade=1.0),
    fx("endcard_whoosh", c16 + 0.2 - 0.25, 1.3, db=10, fade=0.4),
]
tl = {"fps": FPS, "b_clip": B_CLIP, "e_clip": E_CLIP, "total": TOTAL, "vo_end": VO_END, "voice": {k: list(v) for k, v in VB.items()}, "marks": marks,
      "scenes": S, "sc": SC, "words": SUB, "subs": subs, "sfx": SFX, "anchors": rep}
(ROOT / "build/timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{'scene':8} {'anchor':12} {'word':>7} {'pause':>7} {'cut':>8} {'len':>6}  program")
for s in S:
    a = next((r for r in rep if r[0] == s["id"]), None)
    pr = "; ".join((f"{p['clip']} {p['a']:.2f}-{p['b']:.2f} @{p['speed']}" if "clip" in p else
                    f"hold {p.get('hold', p.get('hold_first')):.2f}{' (first)' if 'hold_first' in p else ''}") for p in s["prog"])
    print(f"{s['id']:8} {(a[1] if a else '-'):12} {(a[2] if a else 0):7.2f} {(a[3] if a and a[3] else 0):7.2f} {s['cut']:8.3f} {s['len']:6.2f}  {pr}")
print("marks", marks)
print("TOTAL", TOTAL, "VO_END", VO_END)
for x in subs: print(f"  {x['start']:6.2f}-{x['end']:6.2f} [{x['scene']}] {x['spk'] or ''} {x['text']}")
