#!/usr/bin/env python3
"""নীরব যোদ্ধা / THE SILENT LIFTER -> index.html (1080x1920, HyperFrames 0.9.23, one paused GSAP timeline, seek-safe).
Reads build/timeline.json (scripts/sync.py) and the fitted clips build/fit/sNN.mp4 (scripts/fit.py, HEAD/TAIL 0.3 s).
Usage: build.py            -> index.html (final)
       build.py --debug    -> index.html with a top-right debug overlay (time, scene, current word) for the sync preview."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEBUG = "--debug" in sys.argv
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL, VO_END, S, WORDS = TL["total"], TL["vo_end"], TL["scenes"], TL["words"]
SC = {s["id"]: s for s in S}
F = 1 / 30
HEAD = 0.3
CREAM, RED, BLUE, NAVY, GRAY, BLACK = "#E6DACB", "#FF3B1F", "#2B36F5", "#141824", "#6E6E78", "#111111"
CLIENT_NAME_EN = "NASIMA JAHANGIR ENTERPRISE"
CLIENT_NAME_BN = "নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ"
SERVICES_LINE = "অটো রিমোট কন্ট্রোল গ্র্যাব · সেলস · রেন্টাল · সার্ভিসিং"
ADDRESS = "109, National House, Agrabad, Chattagram"
PHONE = "01834-507951"
CTA_TEXT = "এখনই যোগাযোগ করুন"
TITLE, SUBTITLE_EN = "নীরব যোদ্ধা", "THE SILENT LIFTER"
T = lambda t: f"{t:.3f}"
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

def wt(text, after=0.0):
    """start time of the first subtitle word equal to text (at or after `after`)."""
    return next(w["start"] for w in WORDS if w["w"].strip('.,।"') == text and w["start"] >= after)

html, js = [], []

# ---------------- scenes ----------------
DISSOLVE = {"s03": 18, "s05": 18, "s11": 14}           # incoming scene -> frames, centred on the cut
HK, HW = TL["hook"], TL["hook_words"]
H = HK["len"]
# cold-open hook: s11 flash-forward (0 -> H), slow push-in; s01 hard-cuts in at H under a cream flash
html.append(f'<video id="vhook" class="clip vid" src="build/fit/hook.mp4" muted playsinline data-start="0" data-duration="{T(H + HEAD)}" '
            f'data-media-start="0" data-track-index="0" style="z-index:0"></video>')
js.append(f'tl.fromTo("#vhook", {{scale:1}}, {{scale:1.06, duration:{T(H)}, ease:"sine.out", immediateRender:false}}, 0);')
for i, s in enumerate(S):
    sid, cut, end = s["id"], s["cut"], s["end"]
    start, mstart = cut - HEAD, 0.0
    dur = min(end + HEAD, TOTAL) - start
    html.append(f'<video id="v{sid}" class="clip vid" src="build/fit/{sid}.mp4" muted playsinline data-start="{T(start)}" '
                f'data-duration="{T(dur)}" data-media-start="{T(mstart)}" data-track-index="{i + 1}" style="z-index:{i + 1}"></video>')
    if sid in DISSOLVE:
        d = DISSOLVE[sid] * F
        js.append(f'tl.fromTo("#v{sid}", {{opacity:0}}, {{opacity:1, duration:{T(d)}, ease:"none", immediateRender:false}}, {T(cut - d / 2)});')
    else:
        js.append(f'tl.set("#v{sid}", {{opacity:0}}, {T(start)}); tl.set("#v{sid}", {{opacity:1}}, {T(cut)});')
    if s["hold"] > 0:                                     # slow 1.0 -> 1.04 zoom over the frozen last frame
        h0 = end - s["hold"]
        js.append(f'tl.fromTo("#v{sid}", {{scale:1}}, {{scale:1.04, duration:{T(s["hold"])}, ease:"sine.inOut", immediateRender:false}}, {T(h0)});')

# cream flash on s02 -> s03 (18 frames, peak 40%)
c3 = SC["s03"]["cut"]
html.append('<div id="flash" class="fx"></div>')
js.append(f'tl.fromTo("#flash", {{opacity:0}}, {{opacity:0.4, duration:0.3, ease:"sine.in", immediateRender:false}}, {T(c3 - 0.3)});')
js.append(f'tl.to("#flash", {{opacity:0, duration:0.3, ease:"sine.out"}}, {T(c3)});')
# film flicker over s03-s04: deterministic opacity flutter (scene brightness 0.92-1.0), stops exactly at the s05 cut
c5 = SC["s05"]["cut"]
html.append('<div id="flick" class="fx"></div>')
t, k = c3, 0
while t < c5 - 1e-6:
    val = 0.04 + 0.04 * (((k * 7919) % 13) / 12.0)       # 0.04 .. 0.08 black -> 0.92 .. 0.96 brightness
    js.append(f'tl.set("#flick", {{opacity:{val:.3f}}}, {T(t)});')
    t += 2 * F; k += 1
js.append(f'tl.set("#flick", {{opacity:0}}, {T(c5)});')
# dip to ink navy s12 -> s13 (12 frames)
c13 = SC["s13"]["cut"]
html.append('<div id="dip" class="fx"></div>')
js.append(f'tl.fromTo("#dip", {{opacity:0}}, {{opacity:1, duration:0.2, ease:"sine.in", immediateRender:false}}, {T(c13 - 0.2)});')
js.append(f'tl.to("#dip", {{opacity:0, duration:0.2, ease:"sine.out"}}, {T(c13)});')

# ---------------- persistent overlay (s01-s12) ----------------
CROSS = ('<svg width="26" height="26" viewBox="0 0 26 26"><circle cx="13" cy="13" r="7" fill="none" stroke="#6E6E78" stroke-width="2"/>'
         '<path d="M13 0v26M0 13h26" stroke="#6E6E78" stroke-width="2"/></svg>')
html.append(f'<div id="ov" class="ovl"><i class="cx" style="left:36px;top:36px">{CROSS}</i><i class="cx" style="right:36px;top:36px">{CROSS}</i>'
            f'<i class="cx" style="left:36px;bottom:36px">{CROSS}</i><i class="cx" style="right:36px;bottom:36px">{CROSS}</i>'
            f'<div id="pbar"><div id="bar"></div></div>'
            f'<div id="sq"><i style="background:{RED}"></i><i style="background:{BLUE}"></i><i style="background:{GRAY}"></i></div></div>')
js.append(f'tl.fromTo("#bar", {{scaleX:0}}, {{scaleX:1, duration:{T(VO_END - H)}, ease:"none", immediateRender:false}}, {T(H)});')

# ---------------- hook overlay (0 -> H) ----------------
html.append('<div id="hvig" class="fx"></div>')
js.append(f'tl.set("#hvig", {{opacity:1}}, 0); tl.set("#hvig", {{opacity:0}}, {T(H)});')
html.append('<div id="hookcap"><div class="hl hl1"><span>৩০ বছরের সঙ্গী…</span></div><div class="hl hl2"><span>কার সাথে কথা বলছেন রাফি চাচা?</span></div></div>')
js.append(f'tl.fromTo("#hookcap .hl1", {{autoAlpha:0, scale:0.86}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.8)", immediateRender:false}}, 0.033);')
js.append(f'tl.fromTo("#hookcap .hl2", {{autoAlpha:0, scale:0.86}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.8)", immediateRender:false}}, 0.133);')
js.append(f'tl.fromTo("#hookcap .hl2 span", {{scale:1}}, {{scale:1.05, duration:0.18, yoyo:true, repeat:1, ease:"sine.inOut", immediateRender:false}}, {T(HW[-1]["end"] + 0.1)});')
js.append(f'tl.to("#hookcap", {{clipPath:"inset(0 0 100% 0)", duration:0.25, ease:"power2.in"}}, {T(H - 0.45)});')
js.append(f'tl.set("#hookcap", {{autoAlpha:0}}, {T(H)});')
hq = " ".join(w["w"] for w in HW)
html.append(f'<div class="sub quote" id="hsub"><span class="sb">{hq}</span></div>')
js.append(f'tl.fromTo("#hsub", {{autoAlpha:0, y:8}}, {{autoAlpha:1, y:0, duration:0.12, ease:"power2.out", immediateRender:false}}, {T(HW[0]["start"])});')
js.append(f'tl.set("#hsub", {{autoAlpha:0}}, {T(min(HW[-1]["end"] + 0.5, H - 0.4))});')
html.append('<div id="hchip"><span>▶ শুরু থেকে দেখুন</span></div>')
js.append(f'tl.fromTo("#hchip", {{autoAlpha:0, x:-30}}, {{autoAlpha:1, x:0, duration:0.2, ease:"power2.out", immediateRender:false}}, {T(H - 1.4)});')
js.append(f'tl.set("#hchip", {{autoAlpha:0}}, {T(H)});')
html.append('<div id="hflash" class="fx"></div>')
js.append(f'tl.fromTo("#hflash", {{opacity:0}}, {{opacity:0.6, duration:0.1, ease:"sine.in", immediateRender:false}}, {T(H - 0.1)});')
js.append(f'tl.to("#hflash", {{opacity:0, duration:0.2, ease:"sine.out"}}, {T(H)});')
js.append(f'tl.set("#ov", {{autoAlpha:0}}, {T(c13)});')
CHAP = [("s01", "০১", "ভোর"), ("s03", "০২", "স্মৃতি"), ("s05", "০৩", "নীরব সঙ্গী"), ("s09", "০৪", "জীবিকা"), ("s11", "০৫", "গোধূলি")]
for j, (sid, num, lab) in enumerate(CHAP):
    a = SC[sid]["cut"]
    b = SC[CHAP[j + 1][0]]["cut"] if j + 1 < len(CHAP) else c13
    html.append(f'<div class="tag" id="tag{j}"><b>{num}</b><span>{lab}</span></div>')
    js.append(f'tl.fromTo("#tag{j}", {{autoAlpha:1, clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 0% 0 0)", duration:{T(6 * F)}, ease:"power2.out", immediateRender:false}}, {T(a + (0.15 if j == 0 else 0))});')
    js.append(f'tl.set("#tag{j}", {{autoAlpha:0}}, {T(b)});')

# ---------------- title card (s01) ----------------
t0 = WORDS[0]["start"] + 0.4
html.append(f'<div id="title" class="ttl" style="top:{420 - 90}px"><div class="tin"><div class="tt big">{TITLE}</div></div>'
            f'<div class="tline" id="tl1"></div><div class="tsub" id="tsub">{SUBTITLE_EN}</div></div>')
js.append(f'tl.set("#title", {{autoAlpha:1}}, {T(t0)});')
js.append(f'tl.fromTo("#title .tt", {{yPercent:105}}, {{yPercent:0, duration:{T(10 * F)}, ease:"power3.out", immediateRender:false}}, {T(t0)});')
js.append(f'tl.fromTo("#tl1", {{width:0}}, {{width:360, duration:0.5, ease:"power2.out", immediateRender:false}}, {T(t0 + 0.2)});')
js.append(f'tl.fromTo("#tsub", {{autoAlpha:0, y:10}}, {{autoAlpha:1, y:0, duration:0.35, ease:"power2.out", immediateRender:false}}, {T(t0 + 0.45)});')
js.append(f'tl.to("#title", {{autoAlpha:0, duration:{T(12 * F)}, ease:"none"}}, {T(t0 + 3.0)});')
sub_block = (t0, t0 + 1.5)

# ---------------- subtitles ----------------
cuts = [s["cut"] for s in S]
def scene_of(t):
    return [s for s in S if s["cut"] <= t + 1e-6][-1]["id"]
chunks, cur = [], []
for w in WORDS:
    if w["start"] >= c13 - 0.01:
        break
    brk = False
    if cur:
        prev = cur[-1]
        if prev["ph"] != w["ph"]:
            brk = True                                    # pause boundary
        elif scene_of(prev["start"]) != scene_of(w["start"]):
            brk = True                                    # never across a scene cut
        elif prev["w"].endswith((",", "।", "...")) and not (prev["w"].strip(",।.") == "হাজার" and w["w"].startswith("টন")):
            brk = True
        elif len(cur) >= 6 and not (prev["w"] == "হাজার"):
            brk = True
    if brk:
        chunks.append(cur); cur = []
    cur.append(w)
chunks.append(cur)
# merge tiny 1-word chunks into the next one in the same phrase and scene (keeps chunks readable)
merged = []
for ch in chunks:
    if merged and len(merged[-1]) == 1 and merged[-1][0]["ph"] == ch[0]["ph"] and scene_of(merged[-1][0]["start"]) == scene_of(ch[0]["start"]) and len(ch) <= 5:
        merged[-1] = merged[-1] + ch
    else:
        merged.append(ch)
chunks = merged
MEMORY = {"s03", "s04"}
QUOTE_PH = next(w["ph"] for w in WORDS if w["w"].startswith('"আজও'))
sub_rows = []
for n, ch in enumerate(chunks):
    a = ch[0]["start"]
    sid = scene_of(a)
    scene_end = SC[sid]["end"]
    nxt = chunks[n + 1][0]["start"] if n + 1 < len(chunks) else c13
    b = min(nxt, scene_end)
    if a >= sub_block[0] and a < sub_block[1]:
        a = sub_block[1]                                  # hidden during the title's first 1.5 s
        if a >= b:
            continue
    quote = ch[0]["ph"] == QUOTE_PH
    if quote:
        b = min(ch[-1]["end"] + 0.15 + 0.5, scene_end)
    txt = " ".join(w["w"] for w in ch)
    cls = "sub" + (" mem" if sid in MEMORY else "") + (" quote" if quote else "")
    html.append(f'<div class="{cls}" id="sub{n}"><span class="sb">{txt}</span></div>')
    js.append(f'tl.fromTo("#sub{n}", {{autoAlpha:0, y:8}}, {{autoAlpha:1, y:0, duration:0.12, ease:"power2.out", immediateRender:false}}, {T(a)});')
    js.append(f'tl.set("#sub{n}", {{autoAlpha:0}}, {T(b)});')
    sub_rows.append((a, b, txt))

# ---------------- emphasis ----------------
# s05 label on "অটো রিমোট কন্ট্রোল গ্র্যাব", beside the grab, clear of the grab and Rafi
la = wt("অটো")
html.append('<div id="glab"><span>অটো রিমোট কন্ট্রোল গ্র্যাব</span></div>')
js.append(f'tl.fromTo("#glab", {{autoAlpha:0, scale:0.8}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.6)", immediateRender:false}}, {T(la)});')
js.append(f'tl.set("#glab", {{autoAlpha:0}}, {T(SC["s05"]["end"])});')
# s08 counter 0 -> 1000 in 1.0 s, landing exactly on "টন"
ton = wt("টন")
html.append('<div id="cnt"><div id="cnum">০</div><div id="cton">টন</div></div>')
js.append(f'tl.set("#cnt", {{autoAlpha:1}}, {T(ton - 1.0)});')
js.append(f'const cp = {{v:0}}; tl.fromTo(cp, {{v:0}}, {{v:1000, duration:1.0, ease:"power2.out", immediateRender:false, onUpdate:() => {{ '
          f'document.getElementById("cnum").textContent = String(Math.round(cp.v)).replace(/[0-9]/g, d => "০১২৩৪৫৬৭৮৯"[d]); }} }}, {T(ton - 1.0)});')
js.append(f'tl.fromTo("#cton", {{autoAlpha:0}}, {{autoAlpha:1, duration:0.15, immediateRender:false}}, {T(ton)});')
js.append(f'tl.fromTo("#cnum", {{scale:1}}, {{scale:1.08, duration:0.1, yoyo:true, repeat:1, ease:"power2.out", immediateRender:false}}, {T(ton)});')
js.append(f'tl.set("#cnt", {{autoAlpha:0}}, {T(SC["s08"]["end"])});')
# s12 title returns on "নীরব যোদ্ধা"
ny = wt("নীরব", SC["s12"]["cut"])
html.append(f'<div id="title2" class="ttl" style="top:1335px"><div class="tin"><div class="tt mid">{TITLE}</div></div></div>')
js.append(f'tl.set("#title2", {{autoAlpha:1}}, {T(ny)});')
js.append(f'tl.fromTo("#title2 .tt", {{yPercent:105}}, {{yPercent:0, duration:{T(10 * F)}, ease:"power3.out", immediateRender:false}}, {T(ny)});')
js.append(f'tl.set("#title2", {{autoAlpha:0}}, {T(c13)});')

# ---------------- end card ----------------
pa = wt("নাসিমা", c13)
js.append(f'tl.fromTo("#vs13", {{filter:"blur(0px) brightness(1)"}}, {{filter:"blur(4px) brightness(0.8)", duration:0.4, ease:"power2.out", immediateRender:false}}, {T(pa)});')
PIN = ('<svg class="ico" width="30" height="36" viewBox="0 0 30 36"><path d="M15 34s11-11.2 11-19.5C26 8.1 21.1 3 15 3S4 8.1 4 14.5C4 22.8 15 34 15 34z" '
       'fill="none" stroke="#141824" stroke-width="2.6"/><circle cx="15" cy="14.5" r="4.2" fill="none" stroke="#141824" stroke-width="2.6"/></svg>')
TEL = ('<svg class="ico" width="48" height="48" viewBox="0 0 48 48"><path d="M14 6l6 10-4 4c2 5 7 10 12 12l4-4 10 6-3 7c-1 2-3 3-5 2C21 40 8 27 5 14c-1-2 0-4 2-5z" '
       'fill="none" stroke="#141824" stroke-width="3" stroke-linejoin="round"/></svg>')
items = [
    '<img id="e1" class="ei" src="logo.png" alt="logo" />',
    f'<div id="e2" class="ei en">{CLIENT_NAME_EN}</div>',
    f'<div id="e3" class="ei bn">{CLIENT_NAME_BN}</div>',
    f'<div id="e4" class="ei sv">{SERVICES_LINE}</div>',
    '<div id="e5" class="ei rl"></div>',
    f'<div id="e6" class="ei ad">{PIN}<span>{ADDRESS}</span></div>',
    f'<div id="e7" class="ei ph">{TEL}<span>{PHONE}</span></div>',
    f'<div id="e8" class="ei"><div id="pill">{CTA_TEXT}</div></div>',
]
html.append(f'<div id="panel">{"".join(items)}</div>')
js.append(f'tl.fromTo("#panel", {{autoAlpha:0, y:900}}, {{autoAlpha:1, y:0, duration:{T(12 * F)}, ease:"expo.out", immediateRender:false}}, {T(pa)});')
for k in range(8):
    at = pa + 0.4 + k * 0.35
    if k == 4:
        js.append(f'tl.fromTo("#e5", {{autoAlpha:1, width:0}}, {{width:480, duration:0.4, ease:"power2.out", immediateRender:false}}, {T(at)});')
    else:
        js.append(f'tl.fromTo("#e{k + 1}", {{autoAlpha:0, clipPath:"inset(100% 0 0 0)", y:24}}, {{autoAlpha:1, clipPath:"inset(0% 0 0 0)", y:0, '
                  f'duration:0.35, ease:"power3.out", immediateRender:false}}, {T(at)});')
p_on = pa + 0.4 + 7 * 0.35 + 0.4
still = TOTAL - 2.0
reps = max(1, int((still - p_on) / 1.2))
js.append(f'tl.fromTo("#pill", {{scale:1}}, {{scale:1.04, duration:0.6, ease:"sine.inOut", yoyo:true, repeat:{reps * 2 - 1}, immediateRender:false}}, {T(still - reps * 1.2)});')

# ---------------- debug overlay ----------------
if DEBUG:
    html.append('<div id="dbg"></div>')
    sc_js = json.dumps([[s["cut"], s["id"]] for s in S])
    wd_js = json.dumps([[w["start"], w["end"], w["w"]] for w in WORDS], ensure_ascii=False)
    js.append(f'const SCN = {sc_js}, WDS = {wd_js}; const dp = {{v:0}};')
    js.append(f'tl.fromTo(dp, {{v:0}}, {{v:{TOTAL}, duration:{TOTAL}, ease:"none", immediateRender:false, onUpdate:() => {{ const t = dp.v; '
              f'let s = t < SCN[0][0] ? "HOOK" : SCN[0][1]; for (const c of SCN) if (c[0] <= t + 1e-4) s = c[1]; let w = ""; for (const x of WDS) if (x[0] <= t && t < x[1] + 0.05) w = x[2]; '
              f'document.getElementById("dbg").textContent = t.toFixed(2) + "s  " + s + "  " + w; }} }}, 0);')

CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-Medium.ttf) format("truetype"); font-weight:500; font-display:block; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-SemiBold.ttf) format("truetype"); font-weight:600; font-display:block; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-Bold.ttf) format("truetype"); font-weight:700; font-display:block; }}
@font-face {{ font-family:"IBM Plex Mono"; src:url(fonts/IBMPlexMono-Medium.ttf) format("truetype"); font-weight:500; font-display:block; }}
@font-face {{ font-family:"Sora"; src:url(fonts/sora-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:{BLACK}; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:{BLACK}; font-family:"Hind Siliguri", sans-serif; color:#fff; }}
.vid {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 50%; }}
.fx {{ position:absolute; inset:0; opacity:0; pointer-events:none; }}
#flash {{ background:{CREAM}; z-index:20; }}
#flick {{ background:#000; z-index:21; }}
#dip {{ background:{NAVY}; z-index:22; }}
#hvig {{ z-index:19; background:radial-gradient(ellipse at 50% 45%, rgba(20,24,36,0) 55%, rgba(20,24,36,.55) 100%); }}
#hflash {{ background:{CREAM}; z-index:45; }}
#hookcap {{ position:absolute; left:60px; width:960px; top:250px; z-index:42; display:flex; flex-direction:column; align-items:center; gap:14px; text-align:center; }}
.hl {{ visibility:hidden; opacity:0; }}
.hl span {{ display:inline-block; font-weight:700; line-height:1.3; padding:14px 30px 6px; border-radius:8px; }}
.hl1 span {{ background:{NAVY}; color:{CREAM}; font-size:52px; }}
.hl2 span {{ background:{RED}; color:#fff; font-size:64px; box-shadow:0 8px 24px rgba(0,0,0,.35); text-wrap:balance; max-width:960px; }}
#hchip {{ position:absolute; left:56px; top:64px; z-index:42; visibility:hidden; opacity:0; }}
#hchip span {{ display:inline-block; background:{CREAM}; color:{NAVY}; font-weight:600; font-size:30px; line-height:1; padding:12px 18px 6px; border-left:6px solid {RED}; }}
.ovl {{ position:absolute; inset:0; z-index:30; }}
.cx {{ position:absolute; width:26px; height:26px; display:block; }}
.cx svg {{ display:block; }}
#pbar {{ position:absolute; left:0; top:0; width:1080px; height:4px; }}
#bar {{ width:100%; height:100%; background:{RED}; transform-origin:0 50%; transform:scaleX(0); }}
#sq {{ position:absolute; left:56px; bottom:92px; display:flex; gap:8px; }}
#sq i {{ display:block; width:10px; height:10px; }}
.tag {{ position:absolute; left:56px; top:64px; z-index:31; visibility:hidden; opacity:0; display:flex; align-items:stretch; }}
.tag b {{ display:block; background:{BLACK}; color:#fff; font-weight:600; font-size:28px; line-height:1; padding:12px 12px 6px; }}
.tag span {{ display:block; background:{CREAM}; color:{GRAY}; font-weight:600; font-size:28px; line-height:1; padding:12px 16px 6px; }}
.ttl {{ position:absolute; left:0; width:1080px; z-index:35; visibility:hidden; display:flex; flex-direction:column; align-items:center; }}
.tin {{ overflow:hidden; padding:0 30px; }}
.tt {{ font-weight:700; color:{CREAM}; -webkit-text-stroke:6px {NAVY}; paint-order:stroke fill; line-height:1.35; text-align:center; }}
.tt.big {{ font-size:132px; }}
.tt.mid {{ font-size:96px; }}
.tline {{ height:6px; background:{RED}; width:0; margin-top:4px; }}
.tsub {{ font-family:"IBM Plex Mono", monospace; font-weight:500; font-size:26px; letter-spacing:0.2em; color:{GRAY}; margin-top:22px; visibility:hidden;
  background:rgba(230,218,203,.0); }}
.sub {{ position:absolute; left:80px; width:920px; bottom:320px; z-index:40; text-align:center; visibility:hidden; opacity:0; }}
.sb {{ display:inline-block; max-width:920px; background:{BLACK}; border-radius:6px; padding:12px 22px 8px 26px; box-shadow:inset 4px 0 0 {RED};
  font-weight:600; font-size:48px; line-height:1.5; color:#fff; text-wrap:balance; }}
.sub.mem .sb {{ background:rgba(20,24,36,.85); }}
.sub.quote .sb {{ transform:skewX(-6deg); }}
#glab {{ position:absolute; left:70px; top:520px; z-index:36; visibility:hidden; opacity:0; transform-origin:0% 50%; }}
#glab span {{ display:inline-block; background:{CREAM}; border:2px solid {NAVY}; color:{NAVY}; font-weight:700; font-size:40px; line-height:1.3; padding:10px 22px 4px; border-radius:6px; }}
#cnt {{ position:absolute; right:70px; top:1010px; z-index:36; visibility:hidden; text-align:right; }}
#cnum {{ font-weight:700; font-size:120px; line-height:1.1; color:{RED}; transform-origin:100% 60%; }}
#cton {{ font-weight:600; font-size:40px; line-height:1; color:{CREAM}; opacity:.85; margin-top:-6px; visibility:hidden; }}
#panel {{ position:absolute; left:90px; width:900px; top:420px; z-index:50; visibility:hidden; background:{CREAM}; border-radius:24px;
  box-shadow:0 12px 32px rgba(20,24,36,0.35); padding:54px 40px 50px; display:flex; flex-direction:column; align-items:center; gap:18px; text-align:center; }}
.ei {{ visibility:hidden; }}
#e1 {{ width:460px; height:auto; display:block; }}
.en {{ font-family:"Sora", sans-serif; font-weight:700; font-size:46px; letter-spacing:0.04em; color:{NAVY}; line-height:1.15; margin-top:10px; }}
.bn {{ font-weight:700; font-size:44px; color:{RED}; line-height:1.3; }}
.sv {{ font-weight:600; font-size:30px; color:{BLUE}; line-height:1.4; }}
.rl {{ height:2px; background:{RED}; width:0; }}
.ad {{ display:flex; align-items:center; justify-content:center; gap:12px; font-weight:500; font-size:30px; color:{GRAY}; line-height:1.5; max-width:760px; }}
.ad span {{ text-wrap:balance; }}
.ph {{ display:flex; align-items:center; justify-content:center; gap:16px; font-weight:700; font-size:66px; color:{RED}; line-height:1.2; }}
.ico {{ flex:none; display:block; }}
#pill {{ display:inline-block; background:{BLUE}; color:{CREAM}; font-weight:600; font-size:32px; line-height:1.3; padding:16px 48px 10px; border-radius:60px; margin-top:6px; }}
#dbg {{ position:absolute; right:20px; top:20px; z-index:99; background:rgba(0,0,0,.75); color:#0f0; font:600 34px "Hind Siliguri", monospace; padding:8px 14px 2px; border-radius:6px; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>নীরব যোদ্ধা — {CLIENT_NAME_EN}</title><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{T(TOTAL)}" data-width="1080" data-height="1920">
{chr(10).join(html)}
<audio id="mix" src="build/mix.wav" data-start="0" data-duration="{T(TOTAL)}" data-track-index="20"></audio>
</div>
<script src="media/gsap.min.js"></script>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {T(TOTAL)});
window.__timelines["main"] = tl;
</script>
</body></html>
"""
(ROOT / "index.html").write_text(out, encoding="utf-8")
(ROOT / "build/subs.json").write_text(json.dumps(sub_rows, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"built {'DEBUG ' if DEBUG else ''}index.html: {TOTAL}s, {len(sub_rows)} subtitle chunks")
for a, b, t in sub_rows:
    print(f"  {a:6.2f}-{b:6.2f} [{scene_of(a)}] {t}")
