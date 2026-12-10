#!/usr/bin/env python3
"""Tanvir film — NASIMA JAHANGIR ENTERPRISE -> index.html (1080x1920, HyperFrames 0.9.23, one paused GSAP timeline, seek-safe).
Reads build/timeline.json (scripts/sync.py) and build/fit/<id>.mp4 (scripts/fit.py, HEAD/TAIL 0.5 s).
Usage: build.py [--debug]   (--debug adds a top-right overlay: time, scene, current word, for the sync preview)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEBUG = "--debug" in sys.argv
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL, VO_END, S, WORDS, M = TL["total"], TL["vo_end"], TL["scenes"], TL["words"], TL["marks"]
SC = TL["sc"]
F = 1 / TL["fps"]          # 24 fps: every fade/transition below is a whole number of frames
HEAD = 0.5
CREAM, RED, BLUE, NAVY, GREEN, BRAND, GRAY, BLACK = "#E6DACB", "#FF3B1F", "#2B36F5", "#141824", "#1F9D57", "#2B3F9E", "#6E6E78", "#111111"
CLIENT_NAME_EN = "NASIMA JAHANGIR ENTERPRISE"
CLIENT_NAME_BN = "নাসিমা জাহাঙ্গীর এন্টারপ্রাইজ"
SLOGAN = "Zero Leakage · On Time · Any Time"
TRUST_LINE = "আমরা মানুষের ভরসার জায়গা"
OFFICE = "109, National House, Agrabad, Chattogram"
HOTLINE = "+880 1834-507951"
T = lambda t: f"{t:.3f}"
html, js = [], []
def show(sel, a, b, fx="fade", dur=0.2, extra=""):
    if fx == "fade":
        js.append(f'tl.fromTo("{sel}", {{autoAlpha:0}}, {{autoAlpha:1, duration:{T(dur)}, ease:"power2.out", immediateRender:false}}, {T(a)});')
    if b is not None:
        js.append(f'tl.set("{sel}", {{autoAlpha:0}}, {T(b)});')

# ---------------- scenes ----------------
for i, s in enumerate(S):
    sid, cut, end = s["id"], s["cut"], s["end"]
    start = max(0.0, cut - HEAD)
    mstart = HEAD - (cut - start)
    stop = min(end + HEAD, TOTAL)
    html.append(f'<video id="v{sid}" class="clip vid" src="build/fit/{sid}.mp4" muted playsinline data-start="{T(start)}" '
                f'data-duration="{T(stop - start)}" data-media-start="{T(mstart)}" data-track-index="{i}" style="z-index:{i + 1}"></video>')
    x = s.get("xin", 0)                                     # incoming transition, frames (0 = straight cut)
    if x and i:
        d = x * F
        js.append(f'tl.set("#v{sid}", {{opacity:0}}, {T(start)});')     # hidden through its HEAD lead-in until the dissolve starts
        js.append(f'tl.fromTo("#v{sid}", {{opacity:0}}, {{opacity:1, duration:{T(d)}, ease:"none", immediateRender:false}}, {T(cut - d / 2)});')
    elif i:
        js.append(f'tl.set("#v{sid}", {{opacity:0}}, {T(start)}); tl.set("#v{sid}", {{opacity:1}}, {T(cut)});')
    if s.get("push"):                                       # one slow ease-in-out push on the full-res 1080p frame (sub-pixel, no re-sampling steps)
        p0, p1 = s["push"]
        js.append(f'tl.fromTo("#v{sid}", {{scale:{p0}}}, {{scale:{p1}, duration:{T(end - cut)}, ease:"sine.inOut", immediateRender:false}}, {T(cut)});')

# s07 darkens 30% over the 1.5 s silence, then a straight cut to s08 on vo05's first word
html.append('<div id="dark" class="fx"></div>')
js.append(f'tl.fromTo("#dark", {{opacity:0}}, {{opacity:0.3, duration:0.5, ease:"sine.out", immediateRender:false}}, {T(M["sil_a"])});')
js.append(f'tl.set("#dark", {{opacity:0}}, {T(SC["s08"]["cut"])});')

# ---------------- persistent overlay (s01-s15) ----------------
c16 = SC["s16"]["cut"]
CROSS = ('<svg width="26" height="26" viewBox="0 0 26 26"><circle cx="13" cy="13" r="7" fill="none" stroke="#E6DACB" stroke-opacity=".75" stroke-width="2"/>'
         '<path d="M13 0v26M0 13h26" stroke="#E6DACB" stroke-opacity=".75" stroke-width="2"/></svg>')
html.append(f'<div id="ov" class="ovl"><i class="cx" style="left:36px;top:36px">{CROSS}</i><i class="cx" style="right:36px;top:36px">{CROSS}</i>'
            f'<i class="cx" style="left:36px;bottom:36px">{CROSS}</i><i class="cx" style="right:36px;bottom:36px">{CROSS}</i>'
            f'<div id="pbar"><div id="bar"></div></div></div>')
js.append(f'tl.fromTo("#bar", {{scaleX:0}}, {{scaleX:1, duration:{T(VO_END)}, ease:"none", immediateRender:false}}, 0);')
js.append(f'tl.set("#ov", {{autoAlpha:0}}, {T(c16)});')
CHAP = [("s01", "০১", "সংকট"), ("call_a", "০২", "চাপ"), ("s08", "০৩", "ভরসা"), ("s11", "০৪", "সমাধান"), ("s14", "০৫", "স্বস্তি")]
for j, (sid, num, lab) in enumerate(CHAP):
    a = SC[sid]["cut"]
    b = SC[CHAP[j + 1][0]]["cut"] if j + 1 < len(CHAP) else c16
    html.append(f'<div class="tag" id="tag{j}"><div class="tgi" id="tgi{j}"><b>{num}</b><span>{lab}</span></div></div>')
    js.append(f'tl.set("#tag{j}", {{autoAlpha:1}}, {T(a + 0.1)});')
    js.append(f'tl.fromTo("#tgi{j}", {{xPercent:-101}}, {{xPercent:0, duration:{T(6 * F)}, ease:"power2.out", immediateRender:false}}, {T(a + 0.1)});')
    js.append(f'tl.set("#tag{j}", {{autoAlpha:0}}, {T(b)});')

# ---------------- pills ----------------
html.append('<div class="pill" id="pill1"><span>6:30 PM • Tanvir\'s Desk</span></div>')
js.append(f'tl.fromTo("#pill1", {{autoAlpha:0, y:-12}}, {{autoAlpha:1, y:0, duration:0.25, ease:"power2.out", immediateRender:false}}, {T(0.3)});')
js.append(f'tl.set("#pill1", {{autoAlpha:0}}, {T(SC["s02"]["cut"])});')
html.append('<div class="pill" id="pill2"><span><i class="dot" id="bdot"></i>Ship\'s Grab Leaking Mustard Seed</span></div>')
js.append(f'tl.fromTo("#pill2", {{autoAlpha:0, y:-12}}, {{autoAlpha:1, y:0, duration:0.25, ease:"power2.out", immediateRender:false}}, {T(SC["s02"]["cut"] + 0.2)});')
c_call = SC["call_a"]["cut"]
js.append(f'tl.set("#pill2", {{autoAlpha:0}}, {T(c_call)});')
t0 = SC["s02"]["cut"] + 0.2                                # live dot: smooth sine pulse (no hard blink)
js.append(f'tl.fromTo("#bdot", {{opacity:1}}, {{opacity:0.25, duration:{T(12 * F)}, ease:"sine.inOut", yoyo:true, repeat:{int((c_call - t0) / (12 * F)) - 1}, immediateRender:false}}, {T(t0)});')

# ---------------- s05 loss counter ----------------
pl = M["paanch"]
p0 = pl - 0.9
html.append(f'<div id="loss"><div id="lnum"><span class="tk">৳</span> <span id="lval">0</span></div><div id="lsub">Loss Risk</div></div>')
js.append(f'tl.fromTo("#loss", {{autoAlpha:0, scale:0.85}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.6)", immediateRender:false}}, {T(p0 - 8 * F)});')
js.append('function inr(n){ const s = String(n); if (s.length <= 3) return s; const l = s.slice(-3); let r = s.slice(0, -3); const p = []; '
          'while (r.length > 2) { p.unshift(r.slice(-2)); r = r.slice(0, -2); } if (r) p.unshift(r); return p.join(",") + "," + l; }')
js.append(f'const lc = {{v:0}}; tl.fromTo(lc, {{v:0}}, {{v:500000, duration:0.9, ease:"power3.out", immediateRender:false, onUpdate:() => {{ '
          f'document.getElementById("lval").textContent = inr(Math.round(lc.v / 1000) * 1000); }} }}, {T(p0)});')
js.append(f'tl.fromTo("#lnum", {{scale:1}}, {{scale:1.07, duration:0.1, yoyo:true, repeat:1, ease:"power2.out", immediateRender:false}}, {T(pl)});')
js.append(f'tl.set("#loss", {{autoAlpha:0}}, {T(SC["s06"]["cut"])});')

# ---------------- s06 notification cards ----------------
c6 = SC["s06"]["cut"]
NOTE = [("n1", '<b class="rd"></b><span class="nt">CEO Sir · Calling…</span>'),
        ("n2", '<b class="rd"></b><span class="nt">Boss · Calling…</span>'),
        ("n3", '<span class="nt">Family</span><span class="nb">আজকে আমাদের একসাথে অনুষ্ঠানে যাওয়ার কথা, কখন আসছো?</span>')]
html.append('<div id="notes">' + "".join(f'<div class="note" id="{i}">{c}</div>' for i, c in NOTE) + '</div>')
for j, (i, _) in enumerate(NOTE):
    a = M["notes"] + 0.5 * j
    js.append(f'tl.fromTo("#{i}", {{autoAlpha:0, y:-140}}, {{autoAlpha:1, y:0, duration:0.35, ease:"back.out(1.4)", immediateRender:false}}, {T(a)});')
js.append(f'tl.set("#notes .note", {{autoAlpha:0}}, {T(SC["s07"]["cut"])});')

# ---------------- s08 visiting card ----------------
c8, cardt, c9 = SC["s08"]["cut"], M["card"], SC["s09"]["cut"]
html.append('<div id="blob" class="fx"></div>')
js.append(f'tl.fromTo("#blob", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"sine.out", immediateRender:false}}, {T(c8)});')
js.append(f'tl.to("#blob", {{opacity:0, duration:0.3, ease:"sine.in"}}, {T(cardt)});')
html.append('<div id="cwrap"><div id="cflt"><div id="cglow"></div><div id="card"><img src="brand/business_card_clean.png" alt="NASIMA JAHANGIR ENTERPRISE card" />'
            '<div id="cedge"></div><div id="shine"></div></div></div></div>')
js.append(f'tl.set("#cwrap", {{autoAlpha:1}}, {T(cardt)});')
js.append(f'tl.fromTo(["#card", "#cglow"], {{scale:0.6, rotationY:70, rotation:-13}}, {{scale:1, rotationY:0, rotation:-13, duration:{T(14 * F)}, ease:"expo.out", immediateRender:false}}, {T(cardt)});')
js.append(f'tl.fromTo("#cglow", {{opacity:0.67}}, {{opacity:1, duration:1.0, ease:"sine.inOut", yoyo:true, repeat:{max(1, int((c9 - cardt) / 1.0))}, immediateRender:false}}, {T(cardt + 14 * F)});')
fl = c9 - cardt
js.append(f'tl.fromTo("#cflt", {{y:-6, rotation:-1}}, {{y:6, rotation:1, duration:1.5, ease:"sine.inOut", yoyo:true, repeat:{max(1, int(fl / 1.5) + 1)}, immediateRender:false}}, {T(cardt)});')
js.append(f'tl.fromTo("#shine", {{xPercent:-160}}, {{xPercent:260, duration:0.8, ease:"power2.inOut", immediateRender:false}}, {T(cardt + 14 * F + 0.15)});')
js.append(f'tl.set("#cwrap", {{autoAlpha:0}}, {T(c9)});')
html.append('<div id="occ"><div id="occi">One Call Changes Everything.</div></div>')
js.append(f'tl.set("#occ", {{autoAlpha:1}}, {T(cardt + 0.5)});')
js.append(f'tl.fromTo("#occi", {{yPercent:110}}, {{yPercent:0, duration:{T(10 * F)}, ease:"power3.out", immediateRender:false}}, {T(cardt + 0.5)});')
js.append(f'tl.set("#occ", {{autoAlpha:0}}, {T(c9)});')

# ---------------- green chips ----------------
CHECK = '<svg width="34" height="34" viewBox="0 0 34 34"><circle cx="17" cy="17" r="15" fill="#fff"/><path d="M10 17.5l5 5 9-10" fill="none" stroke="#1F9D57" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
for j, (sid, txt, at) in enumerate([("s10", "Zero Leakage", M["zero"]), ("s12", "On-Deck Supervision", SC["s12"]["cut"]),
                                    ("s13", "24/7 Ready Technical Team", SC["s13"]["cut"])]):
    html.append(f'<div class="chip" id="chip{j}"><span>{CHECK}<em>{txt}</em></span></div>')
    js.append(f'tl.fromTo("#chip{j}", {{autoAlpha:0, scale:0.8}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.7)", immediateRender:false}}, {T(at)});')
    js.append(f'tl.set("#chip{j}", {{autoAlpha:0}}, {T(SC[sid]["end"])});')
html.append(f'<div id="gpan"><span>{CHECK}<em>Zero Leakage • 100% Cargo Safe</em></span></div>')
js.append(f'tl.fromTo("#gpan", {{autoAlpha:0, scale:0.85}}, {{autoAlpha:1, scale:1, duration:{T(8 * F)}, ease:"back.out(1.6)", immediateRender:false}}, {T(M["gpanel"])});')
js.append(f'tl.set("#gpan", {{autoAlpha:0}}, {T(SC["s14"]["end"])});')

# ---------------- subtitles ----------------
PHONE = '<svg class="pico" width="36" height="36" viewBox="0 0 24 24"><path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z" fill="#fff"/></svg>'
sub_rows = []
for n, c in enumerate(TL["subs"]):
    a, b, txt, spk = c["start"], c["end"], c["text"], c.get("spk")
    lab = ""
    if spk == "tanvir": lab = '<i class="lab lt">তানভীর</i>'
    elif spk == "supplier": lab = '<i class="lab ls">সাপ্লায়ার</i>'
    icon = PHONE if spk == "supplier" else ""
    cls = "sub split" if SC[c["scene"]].get("split") else "sub"
    html.append(f'<div class="{cls}" id="sub{n}">{lab}<span class="sb">{icon}{txt}</span></div>')
    # fades are 6 frames; a chunk that directly replaces the previous one (no gap) swaps in place instead of dipping
    prev_end = TL["subs"][n - 1]["end"] if n else -1
    nxt_start = TL["subs"][n + 1]["start"] if n + 1 < len(TL["subs"]) else 1e9
    if a - prev_end > F / 2:
        js.append(f'tl.fromTo("#sub{n}", {{autoAlpha:0, y:8}}, {{autoAlpha:1, y:0, duration:{T(6 * F)}, ease:"power2.out", immediateRender:false}}, {T(a)});')
    else:
        js.append(f'tl.set("#sub{n}", {{autoAlpha:1, y:0}}, {T(a)});')
    if nxt_start - b > F / 2 and b - a > 0.75:
        js.append(f'tl.to("#sub{n}", {{autoAlpha:0, duration:{T(6 * F)}, ease:"power1.in"}}, {T(b - 6 * F)});')
    js.append(f'tl.set("#sub{n}", {{autoAlpha:0}}, {T(b)});')
    sub_rows.append((a, b, spk or "", txt))

# ---------------- end card ----------------
s16 = SC["s16"]
html.append(f'<video id="vs16b" class="clip vid" src="build/fit/s16_blur.mp4" muted playsinline data-start="{T(c16 - HEAD)}" '
            f'data-duration="{T(TOTAL - c16 + HEAD)}" data-media-start="0.000" data-track-index="{len(S)}" style="z-index:{len(S) + 1}"></video>')
js.append(f'tl.set("#vs16b", {{opacity:0}}, 0);')
js.append(f'tl.fromTo("#vs16b", {{opacity:0}}, {{opacity:1, duration:{T(10 * F)}, ease:"power2.out", immediateRender:false}}, {T(c16)});')
PIN = ('<svg class="ico" width="28" height="34" viewBox="0 0 30 36"><path d="M15 34s11-11.2 11-19.5C26 8.1 21.1 3 15 3S4 8.1 4 14.5C4 22.8 15 34 15 34z" '
       'fill="none" stroke="#6E6E78" stroke-width="2.8"/><circle cx="15" cy="14.5" r="4.2" fill="none" stroke="#6E6E78" stroke-width="2.8"/></svg>')
TEL = '<svg class="ico" width="56" height="56" viewBox="0 0 24 24"><path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z" fill="#FF3B1F"/></svg>'
slogan = SLOGAN.replace("·", f'<b style="color:{RED}">·</b>')
items = [
    '<img id="e1" class="ei" src="brand/logo_trim.png" alt="NASIMA JAHANGIR ENTERPRISE logo" />',
    f'<div id="e2" class="ei sl">{slogan}</div>',
    f'<div id="e3" class="ei tr">{TRUST_LINE}</div>',
    '<div id="e4" class="ei rl"></div>',
    f'<div id="e5" class="ei ad">{PIN}<span>{OFFICE}</span></div>',
    f'<div id="e6" class="ei ph">{TEL}<div><i>Hotline</i><span>{HOTLINE}</span></div></div>',
]
html.append(f'<div id="panel">{"".join(f"<div class=ew>{x}</div>" for x in items)}</div>')
pa = c16 + 0.2
js.append(f'tl.fromTo("#panel", {{autoAlpha:0, y:1100}}, {{autoAlpha:1, y:0, duration:{T(12 * F)}, ease:"expo.out", immediateRender:false}}, {T(pa)});')
for k in range(6):
    at = pa + 12 * F + 6 * F + k * 0.35
    if k == 3:
        js.append(f'tl.fromTo("#e4", {{autoAlpha:1, scaleX:0}}, {{scaleX:1, duration:{T(10 * F)}, ease:"power2.out", immediateRender:false}}, {T(at)});')
    else:
        js.append(f'tl.fromTo("#e{k + 1}", {{autoAlpha:0, yPercent:100}}, {{autoAlpha:1, yPercent:0, '
                  f'duration:{T(8 * F)}, ease:"power3.out", immediateRender:false}}, {T(at)});')

# ---------------- debug overlay ----------------
if DEBUG:
    html.append('<div id="dbg"></div>')
    for s_ in S:                                            # flag placeholder footage in the preview
        if s_.get("placeholder"):
            html.append(f'<div class="ph-flag" id="ph{s_["id"]}">PLACEHOLDER — waiting for {"s04a_lipsync.mp4" if s_["id"] == "call_b" else "s04a_new.mp4"}</div>')
            js.append(f'tl.set("#ph{s_["id"]}", {{autoAlpha:1}}, {T(s_["cut"])}); tl.set("#ph{s_["id"]}", {{autoAlpha:0}}, {T(s_["end"])});')
    sc_js = json.dumps([[s["cut"], s["id"]] for s in S])
    wd_js = json.dumps([[w["start"], w["end"], w["w"]] for w in WORDS], ensure_ascii=False)
    js.append(f'const SCN = {sc_js}, WDS = {wd_js}; const dp = {{v:0}};')
    js.append(f'tl.fromTo(dp, {{v:0}}, {{v:{TOTAL}, duration:{TOTAL}, ease:"none", immediateRender:false, onUpdate:() => {{ const t = dp.v; '
              f'let s = SCN[0][1]; for (const c of SCN) if (c[0] <= t + 1e-4) s = c[1]; let w = ""; for (const x of WDS) if (x[0] <= t && t < x[1] + 0.05) w = x[2]; '
              f'document.getElementById("dbg").textContent = t.toFixed(2) + "s  " + s + "  " + w; }} }}, 0);')

CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-Medium.ttf) format("truetype"); font-weight:500; font-display:block; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-SemiBold.ttf) format("truetype"); font-weight:600; font-display:block; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/HindSiliguri-Bold.ttf) format("truetype"); font-weight:700; font-display:block; }}
@font-face {{ font-family:"IBM Plex Mono"; src:url(fonts/IBMPlexMono-Medium.ttf) format("truetype"); font-weight:500; font-display:block; }}
@font-face {{ font-family:"Inter"; src:url(fonts/inter-latin-600-normal.woff2) format("woff2"); font-weight:600; font-display:block; }}
@font-face {{ font-family:"Inter"; src:url(fonts/inter-latin-800-normal.woff2) format("woff2"); font-weight:800; font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:{BLACK}; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:{BLACK}; font-family:"Hind Siliguri", sans-serif; color:#fff; }}
.vid {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 50%; }}
.fx {{ position:absolute; inset:0; opacity:0; pointer-events:none; }}
#dark {{ background:#000; z-index:25; }}
.ovl {{ position:absolute; inset:0; z-index:30; }}
.cx {{ position:absolute; width:26px; height:26px; display:block; }}
.cx svg {{ display:block; }}
#pbar {{ position:absolute; left:0; top:0; width:1080px; height:4px; }}
#bar {{ width:100%; height:100%; background:{RED}; transform-origin:0 50%; transform:scaleX(0); }}
.tag {{ position:absolute; left:76px; top:76px; z-index:31; visibility:hidden; opacity:0; overflow:hidden; }}
.tgi {{ display:flex; align-items:stretch; transform:translateX(-101%); }}
.tag b {{ display:block; background:{BLACK}; color:#fff; font-weight:600; font-size:28px; line-height:1; padding:12px 12px 6px; }}
.tag span {{ display:block; background:{BLACK}; color:#A9A9B2; font-weight:600; font-size:28px; line-height:1; padding:12px 16px 6px 4px; }}
.pill {{ position:absolute; left:0; width:1080px; top:200px; z-index:32; text-align:center; visibility:hidden; opacity:0; }}
.pill span {{ display:inline-flex; align-items:center; gap:14px; background:{NAVY}; color:{CREAM}; font-family:"IBM Plex Mono", monospace; font-weight:500;
  font-size:26px; line-height:1; padding:14px 24px; border-radius:40px; }}
.dot {{ display:block; width:14px; height:14px; border-radius:50%; background:{RED}; }}
#loss {{ position:absolute; left:110px; width:860px; top:1150px; z-index:33; visibility:hidden; opacity:0; background:{RED}; border-radius:20px;
  padding:26px 30px 22px; text-align:center; box-shadow:0 14px 34px rgba(0,0,0,.35); }}
#lnum {{ font-family:"Inter", sans-serif; font-weight:800; font-size:104px; line-height:1.05; color:#fff; white-space:nowrap; font-variant-numeric:tabular-nums; }}
#lnum .tk {{ font-family:"Hind Siliguri", sans-serif; font-weight:700; }}
#lsub {{ font-family:"Inter", sans-serif; font-weight:600; font-size:30px; color:#fff; opacity:.9; letter-spacing:.12em; text-transform:uppercase; margin-top:6px; }}
#notes {{ position:absolute; left:90px; width:900px; top:150px; z-index:33; display:flex; flex-direction:column; gap:16px; }}
.note {{ visibility:hidden; opacity:0; background:#fff; border-radius:16px; padding:20px 26px; box-shadow:0 10px 26px rgba(0,0,0,.35); display:flex; flex-wrap:wrap; align-items:center; gap:10px 14px; }}
.note .rd {{ display:block; width:16px; height:16px; border-radius:50%; background:{RED}; }}
.note .nt {{ font-family:"Inter", sans-serif; font-weight:600; font-size:26px; color:{NAVY}; line-height:1.2; }}
.note .nb {{ flex-basis:100%; font-family:"Hind Siliguri", sans-serif; font-weight:500; font-size:28px; color:{NAVY}; line-height:1.45; }}
#blob {{ z-index:26; }}
#blob::after {{ content:""; position:absolute; left:300px; top:330px; width:580px; height:380px; border-radius:50%; background:rgba(111,168,255,.35); filter:blur(40px); }}
#cwrap {{ position:absolute; left:242px; width:680px; top:318px; z-index:34; visibility:hidden; opacity:0; perspective:1200px; }}
#cflt {{ transform:rotate(0deg); }}
#cflt {{ position:relative; }}
#cglow {{ position:absolute; left:0; top:0; width:680px; height:389px; border-radius:22px; box-shadow:0 0 44px rgba(143,184,255,0.45); opacity:0.67; }}
#card {{ position:relative; width:680px; height:389px; border-radius:22px; overflow:hidden; box-shadow:0 18px 40px rgba(10,20,60,0.45); }}
#card img {{ display:block; width:680px; height:389px; }}
#cedge {{ position:absolute; inset:0; border-radius:22px; box-shadow:inset 0 0 0 2px rgba(255,255,255,.25); }}
#shine {{ position:absolute; top:-40%; left:0; width:30%; height:180%; background:rgba(255,255,255,.18); transform:skewX(-22deg); }}
#occ {{ position:absolute; left:0; width:1080px; top:790px; z-index:34; visibility:hidden; opacity:0; text-align:center; overflow:hidden; padding:6px 0 14px; }}
#occi {{ font-family:"Inter", sans-serif; font-weight:800; font-size:54px; line-height:1.15; color:{CREAM}; text-shadow:0 3px 14px rgba(0,0,0,.6); }}
.chip {{ position:absolute; left:0; width:1080px; top:220px; z-index:33; text-align:center; visibility:hidden; opacity:0; }}
.chip span, #gpan span {{ display:inline-flex; align-items:center; gap:14px; background:{GREEN}; border-radius:44px; padding:16px 30px; box-shadow:0 10px 26px rgba(0,0,0,.3); }}
.chip em, #gpan em {{ font-style:normal; font-family:"Inter", sans-serif; font-weight:800; font-size:30px; color:#fff; line-height:1; }}
#gpan {{ position:absolute; left:0; width:1080px; top:240px; z-index:33; text-align:center; visibility:hidden; opacity:0; }}
#gpan span {{ border-radius:18px; padding:24px 34px; }}
#gpan em {{ font-size:36px; }}
.sub {{ position:absolute; left:80px; width:920px; bottom:320px; z-index:40; text-align:center; visibility:hidden; opacity:0; }}
.sb {{ display:inline-block; max-width:920px; background:{BLACK}; border-radius:6px; padding:12px 22px 8px 26px; box-shadow:inset 4px 0 0 {RED};
  font-weight:600; font-size:46px; line-height:1.5; color:#fff; text-wrap:balance; }}
.sub.split {{ bottom:770px; }}
.pico {{ display:inline-block; vertical-align:-5px; margin-right:12px; }}
.lab {{ display:table; margin:0 auto 8px; font-style:normal; font-weight:600; font-size:24px; line-height:1; padding:9px 14px 5px; border-radius:4px; }}
.lt {{ background:{BLUE}; color:{CREAM}; }}
.ls {{ background:{GRAY}; color:{CREAM}; }}
#panel {{ position:absolute; left:80px; width:920px; top:830px; z-index:50; visibility:hidden; opacity:0; background:{CREAM}; border-radius:24px;
  box-shadow:0 12px 32px rgba(20,24,36,0.35); padding:52px 40px 52px; display:flex; flex-direction:column; align-items:center; gap:26px; text-align:center; }}
.ei {{ visibility:hidden; opacity:0; }}
#e1 {{ width:720px; height:auto; display:block; }}
.sl {{ font-family:"Inter", sans-serif; font-weight:800; font-size:40px; color:{BRAND}; line-height:1.2; }}
.tr {{ font-weight:700; font-size:48px; color:{NAVY}; line-height:1.4; }}
.ew {{ overflow:hidden; display:flex; justify-content:center; }}
.rl {{ height:2px; background:{RED}; width:480px; transform:scaleX(0); }}
.ad {{ display:flex; align-items:center; justify-content:center; gap:12px; font-family:"Inter", sans-serif; font-weight:600; font-size:30px; color:{GRAY}; line-height:1.3; }}
.ph {{ display:flex; align-items:center; justify-content:center; gap:18px; text-align:left; }}
.ph i {{ display:block; font-style:normal; font-family:"IBM Plex Mono", monospace; font-weight:500; font-size:24px; color:{GRAY}; line-height:1.2; }}
.ph span {{ display:block; font-family:"Inter", sans-serif; font-weight:800; font-size:64px; color:{RED}; line-height:1.1; white-space:nowrap; }}
.ico {{ flex:none; display:block; }}
.ph-flag {{ position:absolute; left:80px; top:70px; z-index:99; visibility:hidden; opacity:0; background:#FFD400; color:#111; font:800 34px "Inter", sans-serif; padding:10px 16px; border-radius:6px; }}
#dbg {{ position:absolute; right:80px; top:8px; z-index:99; background:rgba(0,0,0,.75); color:#0f0; font:600 34px "Hind Siliguri", monospace; padding:8px 14px 2px; border-radius:6px; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>Tanvir — {CLIENT_NAME_EN}</title><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{T(TOTAL)}" data-width="1080" data-height="1920" data-fps="{TL["fps"]}">
{chr(10).join(html)}
<audio id="mix" src="build/mix.wav" data-start="0" data-duration="{T(TOTAL)}" data-track-index="40"></audio>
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
