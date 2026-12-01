#!/usr/bin/env python3
"""Visa reel -> index.html: stabilised, jump-cut talking head with punch-ins, word-by-word captions, and motion-graphic B-roll
(hook + APPROVED stamp with a 1->6 counter, REJECTED cut-away, Dhaka->China route map, document checklist, CTA end card).
HyperFrames 0.9.23: one paused GSAP timeline, fromTo with immediateRender:false, no negative positions, finite repeats."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL, TALK = TL["total"], TL["talk"]
CUTS = TL["cuts"]
LN = {l["n"]: l for l in TL["lines"]}
W = TL["words"]
YEL = "#FFD60A"
T = lambda x: f"{x:.3f}"
html, js, sfx = [], [], []


def cue(prefix, line, default):
    for x in W:
        if x["line"] == line and x["w"].startswith(prefix):
            return x["start"]
    return default


# ------------------------------------------------------------------ talking head: one stabilised jump-cut clip, punch-in alternates at each cut
html.append(f'<div id="talkwrap"><div id="mv"><video id="talk" class="clip" src="build/talk.mp4" muted playsinline data-start="0" data-duration="{T(TALK)}" '
            f'data-media-start="0" data-track-index="1"></video></div></div>')
bounds = [0.0] + CUTS + [TALK]
ZOOM = [1.0, 1.0, 1.13, 1.0, 1.12, 1.06]          # the passport segment (2) stays wide so the visas show
for i in range(len(bounds) - 1):
    a, b = bounds[i], bounds[i + 1]
    z = ZOOM[i]
    js.append(f'tl.fromTo("#mv", {{scale:{z}}}, {{scale:{z + 0.035:.3f}, duration:{T(b - a)}, ease:"none", immediateRender:false}}, {T(a)});')
    if i:
        sfx.append(("whoosh_fast", a - 0.05, 0.10))

# ------------------------------------------------------------------ hook (0-2.2 s): headline over the face
html.append('<div id="hookbg"></div><div id="hook" class="big"><span><i class="emo">✅</i> এই সপ্তাহে <b>৬টি</b> চায়না</span><span>মেডিকেল ভিসা <b>কনফার্ম!</b></span></div>')
js.append('tl.fromTo("#hook", {autoAlpha:0, scale:1.5, y:-20}, {autoAlpha:1, scale:1, y:0, duration:0.45, ease:"back.out(2.4)"}, 0.15);')
js.append('tl.fromTo("#hookbg", {opacity:0}, {opacity:1, duration:0.3, immediateRender:false}, 0.1);')
js.append(f'tl.to("#hook", {{autoAlpha:0, y:-20, duration:0.2}}, {T(CUTS[0] - 0.05)});')
js.append(f'tl.to("#hookbg", {{opacity:0, duration:0.2}}, {T(CUTS[0] - 0.05)});')
sfx.append(("impact_hit", 0.15, 0.35))

# ------------------------------------------------------------------ passport fan: APPROVED stamp + 1->6 counter
p0 = CUTS[0] + 0.35
html.append('<div id="stamp"><div id="stin">APPROVED<small>CHINA MEDICAL VISA</small></div></div>')
html.append('<div id="count"><div id="cnum">' + "".join(f'<span class="cn" id="cn{i}">{d}</span>' for i, d in enumerate("১২৩৪৫৬")) +
            '</div><div id="clab">টি ভিসা কনফার্ম</div></div>')
js.append(f'tl.fromTo("#stamp", {{autoAlpha:0, scale:2.6, rotation:-24}}, {{autoAlpha:1, scale:1, rotation:-12, duration:0.28, ease:"power4.in"}}, {T(p0)});')
js.append(f'tl.fromTo("#stamp", {{x:0}}, {{x:6, duration:0.05, yoyo:true, repeat:3, ease:"none", immediateRender:false}}, {T(p0 + 0.28)});')
sfx.append(("impact_hit", p0 + 0.26, 0.55))
sfx.append(("chime_success", p0 + 0.35, 0.30))
js.append(f'tl.fromTo("#count", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.3, ease:"back.out(2)"}}, {T(p0 + 0.1)});')
for i in range(6):
    t = p0 + 0.15 + i * 0.16
    js.append(f'tl.set("#cn{i}", {{autoAlpha:1}}, {T(t)});')
    if i:
        js.append(f'tl.set("#cn{i - 1}", {{autoAlpha:0}}, {T(t)});')
js.append(f'tl.fromTo("#cnum", {{scale:1.35}}, {{scale:1, duration:0.3, ease:"back.out(3)", immediateRender:false}}, {T(p0 + 0.15 + 5 * 0.16)});')
js.append(f'tl.to(["#stamp", "#count"], {{autoAlpha:0, duration:0.2}}, {T(CUTS[1] - 0.1)});')

# ------------------------------------------------------------------ B-roll 1: REJECTED visa card (line 4)
r0, r1 = LN[4]["start"] + 0.15, LN[4]["end"]
html.append('<div id="rej" class="cut"><div class="bgdark"></div><div class="doc" id="rdoc"><div class="dh">VISA <i class="emo">🇨🇳</i></div><div class="dph"></div>'
            '<div class="dl l1"></div><div class="dl l2"></div><div class="dl l3"></div><div class="dl l4"></div></div>'
            '<div id="rstamp">REJECTED</div><div id="rx"><i class="emo">❌</i></div></div>')
js.append(f'tl.fromTo("#rej", {{autoAlpha:0}}, {{autoAlpha:1, duration:0.18, ease:"none"}}, {T(r0)});')
js.append(f'tl.fromTo("#rdoc", {{y:120, rotation:6, scale:0.9}}, {{y:0, rotation:-3, scale:1, duration:0.5, ease:"power3.out", immediateRender:false}}, {T(r0)});')
rs = cue("রিজেক্ট", 4, r0 + 1.0)
js.append(f'tl.fromTo("#rstamp", {{autoAlpha:0, scale:2.8, rotation:10}}, {{autoAlpha:1, scale:1, rotation:-14, duration:0.24, ease:"power4.in"}}, {T(rs - 0.1)});')
js.append(f'tl.fromTo("#rx", {{autoAlpha:0, scale:0.3}}, {{autoAlpha:1, scale:1, duration:0.3, ease:"back.out(3)"}}, {T(rs + 0.15)});')
js.append(f'tl.to("#rej", {{autoAlpha:0, duration:0.18}}, {T(r1 + 0.02)});')
sfx += [("whoosh_fast", r0 - 0.05, 0.12), ("impact_hit", rs + 0.12, 0.5), ("whoosh_fast", r1, 0.08)]

# ------------------------------------------------------------------ B-roll 2: Dhaka -> China route (start of line 5)
m0 = LN[5]["start"] + 0.1
m1 = cue("এখানে", 5, m0 + 2.6)
P0, P1, P2 = (250, 1250), (520, 520), (830, 760)      # quadratic bezier: Dhaka -> control -> China


def bez(t):
    return ((1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * P1[0] + t * t * P2[0], (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * P1[1] + t * t * P2[1])


html.append(f'<div id="route" class="cut"><div class="bgmap"></div><div id="rtitle">চায়না মেডিকেল ভিসা<br><b>প্রসেসিং</b></div>'
            f'<svg id="rsvg" width="1080" height="1920" viewBox="0 0 1080 1920"><path id="rpath" d="M{P0[0]} {P0[1]} Q{P1[0]} {P1[1]} {P2[0]} {P2[1]}" fill="none" '
            f'stroke="#FFD60A" stroke-width="10" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="1400"/></svg>'
            f'<div class="pin" id="pdk" style="left:{P0[0] - 40}px;top:{P0[1] - 40}px"><i></i><span><i class="emo">🇧🇩</i> ঢাকা</span></div>'
            f'<div class="pin" id="pcn" style="left:{P2[0] - 40}px;top:{P2[1] - 40}px"><i></i><span><i class="emo">🇨🇳</i> চায়না <i class="emo">🏥</i></span></div>'
            f'<div id="plane" style="left:{P0[0] - 45}px;top:{P0[1] - 45}px"><i class="emo">✈️</i></div></div>')
js.append(f'tl.fromTo("#route", {{autoAlpha:0}}, {{autoAlpha:1, duration:0.2, ease:"none"}}, {T(m0)});')
js.append(f'tl.fromTo("#rtitle", {{autoAlpha:0, y:-30}}, {{autoAlpha:1, y:0, duration:0.35, ease:"back.out(2)"}}, {T(m0 + 0.1)});')
js.append(f'tl.fromTo("#pdk", {{autoAlpha:0, scale:0.4}}, {{autoAlpha:1, scale:1, duration:0.3, ease:"back.out(3)"}}, {T(m0 + 0.2)});')
fly0, fly = m0 + 0.45, max(1.2, m1 - m0 - 0.9)
js.append(f'tl.fromTo("#rpath", {{attr:{{"stroke-dashoffset":1400}}}}, {{attr:{{"stroke-dashoffset":0}}, duration:{T(fly)}, ease:"power1.inOut", immediateRender:false}}, {T(fly0)});')
N = 14
for k in range(1, N + 1):
    t0 = k / N
    x, y = bez(t0)
    dx, dy = x - P0[0], y - P0[1]
    js.append(f'tl.to("#plane", {{x:{dx:.0f}, y:{dy:.0f}, duration:{T(fly / N)}, ease:"none"}}, {T(fly0 + (k - 1) * fly / N)});')
js.append(f'tl.fromTo("#pcn", {{autoAlpha:0, scale:0.4}}, {{autoAlpha:1, scale:1, duration:0.3, ease:"back.out(3)"}}, {T(fly0 + fly - 0.15)});')
js.append(f'tl.to("#route", {{autoAlpha:0, duration:0.18}}, {T(m1 - 0.12)});')
sfx += [("whoosh_fast", m0 - 0.05, 0.12), ("pop_notification", fly0 + fly - 0.15, 0.2), ("whoosh_fast", m1 - 0.15, 0.08)]

# ------------------------------------------------------------------ document checklist (rest of line 5 + line 6)
c0, c1 = m1 + 0.1, LN[6]["end"]
ITEMS = ["পাসপোর্ট", "হাসপাতালের ইনভাইটেশন লেটার", "ব্যাংক স্টেটমেন্ট", "ছবি ও আবেদন ফর্ম"]
html.append('<div id="chk"><div id="chh"><i class="emo">📄</i> ডকুমেন্ট রেডি?</div>' +
            "".join(f'<div class="ci" id="ci{i}"><span class="box" id="cb{i}"></span>{t}</div>' for i, t in enumerate(ITEMS)) + '</div>')
js.append(f'tl.fromTo("#chk", {{autoAlpha:0, y:60}}, {{autoAlpha:1, y:0, duration:0.35, ease:"back.out(1.8)"}}, {T(c0)});')
step = (c1 - c0 - 1.0) / len(ITEMS)
for i in range(len(ITEMS)):
    t = c0 + 0.5 + i * step
    js.append(f'tl.fromTo("#ci{i}", {{autoAlpha:0, x:-40}}, {{autoAlpha:1, x:0, duration:0.25, ease:"power2.out"}}, {T(t)});')
    js.append(f'tl.set("#cb{i}", {{backgroundColor:"#16A34A", borderColor:"#16A34A", color:"#FFFFFF"}}, {T(t + 0.35)});')
    js.append(f'tl.fromTo("#cb{i}", {{scale:1.5}}, {{scale:1, duration:0.25, ease:"back.out(3)", immediateRender:false}}, {T(t + 0.35)});')
    sfx.append(("click_ui", t + 0.35, 0.35))
js.append(f'tl.to("#chk", {{autoAlpha:0, duration:0.2}}, {T(c1 + 0.05)});')

# ------------------------------------------------------------------ word-by-word captions (pages of <= 2 lines)
pages, cur = [], []
for wd in W:
    n = sum(len(x["w"]) + 1 for x in cur)
    if cur and (n + len(wd["w"]) > 28 or (cur[-1]["w"][-1] in "।,?" and n >= 10) or cur[-1]["line"] != wd["line"] and n >= 10):
        pages.append(cur)
        cur = []
    cur.append(wd)
pages.append(cur)
k = 0
for p, pg in enumerate(pages):
    spans = "".join(f'<span class="w" id="w{k + i}">{x["w"]}</span> ' for i, x in enumerate(pg))
    html.append(f'<div class="cap" id="pg{p}">{spans.strip()}</div>')
    nxt = pages[p + 1][0]["start"] if p + 1 < len(pages) else None
    p_end = min(nxt - 0.02, pg[-1]["end"] + 0.6) if nxt else min(TALK, pg[-1]["end"] + 0.5)
    js.append(f'tl.set("#pg{p}", {{autoAlpha:1}}, {T(max(0, pg[0]["start"] - 0.02))});')
    for i, x in enumerate(pg):
        a = x["start"]
        b2 = pg[i + 1]["start"] if i + 1 < len(pg) else min(x["end"] + 0.25, p_end)
        js.append(f'tl.fromTo("#w{k + i}", {{autoAlpha:0, scale:0.8}}, {{autoAlpha:1, scale:1, duration:0.12, ease:"back.out(2)"}}, {T(a)});')
        js.append(f'tl.set("#w{k + i}", {{color:"{YEL}"}}, {T(a)}); tl.set("#w{k + i}", {{color:"#FFFFFF"}}, {T(b2)});')
    js.append(f'tl.set("#pg{p}", {{autoAlpha:0}}, {T(p_end)});')
    k += len(pg)

# ------------------------------------------------------------------ CTA end card (last 3 s)
e0 = TALK
html.append('<div id="end" class="cut"><div class="bgend"></div><div id="eflag"><i class="emo">🇨🇳</i> <i class="emo">🏥</i></div>'
            '<div id="eh">চায়না মেডিকেল ভিসা</div><div id="epill">ফ্রি কনসালটেশন</div>'
            '<div id="earrow"><svg viewBox="0 0 60 70" width="62" height="72"><path d="M30 4 V56 M8 36 L30 62 L52 36" fill="none" stroke="#fff" stroke-width="9" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
            '<div id="ebtn"><div id="ebin"><i class="emo">💬</i> এখনই মেসেজ করুন</div></div></div>')
js.append(f'tl.fromTo("#end", {{autoAlpha:0}}, {{autoAlpha:1, duration:0.3, ease:"none"}}, {T(e0 - 0.15)});')
for i, (sel, d) in enumerate((("#eflag", 0.1), ("#eh", 0.2), ("#epill", 0.45), ("#ebtn", 0.7), ("#earrow", 0.85))):
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, y:50, scale:0.9}}, {{autoAlpha:1, y:0, scale:1, duration:0.35, ease:"back.out(2)"}}, {T(e0 + d)});')
reps = int((TOTAL - e0 - 1.2) / 0.8)
js.append(f'tl.fromTo("#ebin", {{scale:1}}, {{scale:1.06, duration:0.4, ease:"sine.inOut", yoyo:true, repeat:{reps * 2 - 1}, immediateRender:false}}, {T(e0 + 1.1)});')
js.append(f'tl.fromTo("#earrow", {{y:0}}, {{y:18, duration:0.35, ease:"sine.inOut", yoyo:true, repeat:{int((TOTAL - e0 - 1.3) / 0.35) - 1}, immediateRender:false}}, {T(e0 + 1.2)});')
sfx += [("whoosh_fast", e0 - 0.2, 0.15), ("pop_notification", e0 + 0.7, 0.25)]
(ROOT / "build/sfx.json").write_text(json.dumps([{"sfx": s, "t": round(max(0.0, t), 3), "gain": g} for s, t, g in sfx]))

STROKE = "-webkit-text-stroke:12px #000; paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.55);"
CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-bengali-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0964-0965,U+0980-09FE,U+200C-200D,U+25CC; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Poppins"; src:url(fonts/poppins-latin-800-normal.woff2) format("woff2"); font-weight:800; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Ad Emoji"; src:url(fonts/emoji-subset.ttf) format("truetype"); font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; font-family:"Hind Siliguri", sans-serif; color:#fff; }}
#talkwrap {{ position:absolute; inset:0; overflow:hidden; }}
#mv {{ position:absolute; inset:0; transform-origin:50% 28%; }}
#mv video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
.emo {{ font-style:normal; font-family:"Ad Emoji", sans-serif; -webkit-text-stroke:0; }}
.big {{ position:absolute; left:40px; width:1000px; text-align:center; font-weight:700; }}
#hookbg {{ position:absolute; left:0; top:0; width:1080px; height:520px; z-index:39; opacity:0; background:linear-gradient(180deg, rgba(0,0,0,.6), rgba(0,0,0,0)); }}
#hook {{ top:110px; z-index:40; visibility:hidden; display:flex; flex-direction:column; align-items:center; }}
#hook span {{ display:block; font-size:78px; line-height:1.2; {STROKE} }}
#hook b {{ color:{YEL}; }}
#stamp {{ position:absolute; left:110px; top:1010px; z-index:41; visibility:hidden; }}
#stin {{ font-family:"Poppins", sans-serif; font-weight:800; font-size:92px; line-height:1; color:#16A34A; border:10px solid #16A34A; border-radius:22px;
  padding:18px 34px 14px; background:rgba(255,255,255,.88); text-align:center; letter-spacing:3px; box-shadow:0 14px 40px rgba(0,0,0,.35); }}
#stin small {{ display:block; font-size:28px; letter-spacing:4px; margin-top:6px; }}
#count {{ position:absolute; right:60px; top:180px; z-index:41; visibility:hidden; display:flex; align-items:center; gap:10px; padding:10px 30px 4px 24px;
  border-radius:30px; background:{YEL}; color:#111; box-shadow:0 14px 36px rgba(0,0,0,.4); }}
#cnum {{ position:relative; width:76px; height:120px; }}
.cn {{ position:absolute; left:0; top:-6px; width:76px; text-align:center; font-weight:700; font-size:116px; line-height:1.1; visibility:hidden; }}
#clab {{ font-weight:700; font-size:50px; line-height:1.2; }}
.cut {{ position:absolute; inset:0; z-index:30; visibility:hidden; overflow:hidden; }}
.bgdark {{ position:absolute; inset:0; background:#2B2F36; }}
.doc {{ position:absolute; left:190px; top:420px; width:700px; height:900px; border-radius:28px; background:#F4F1EA; box-shadow:0 30px 80px rgba(0,0,0,.5); }}
.dh {{ position:absolute; left:50px; top:40px; font-family:"Poppins", sans-serif; font-weight:800; font-size:76px; color:#9B1C1C; letter-spacing:6px; }}
.dph {{ position:absolute; left:50px; top:170px; width:220px; height:270px; border-radius:16px; background:#C9C3B6; }}
.dl {{ position:absolute; height:26px; border-radius:13px; background:#D8D2C4; }}
.l1 {{ left:310px; top:190px; width:330px; }} .l2 {{ left:310px; top:250px; width:260px; }} .l3 {{ left:50px; top:500px; width:590px; }} .l4 {{ left:50px; top:560px; width:470px; }}
#rstamp {{ position:absolute; left:180px; top:900px; z-index:2; visibility:hidden; font-family:"Poppins", sans-serif; font-weight:800; font-size:120px; line-height:1;
  color:#DC2626; border:12px solid #DC2626; border-radius:24px; padding:20px 40px 12px; letter-spacing:4px; background:rgba(255,255,255,.75); }}
#rx {{ position:absolute; left:760px; top:300px; z-index:2; visibility:hidden; font-size:150px; }}
.bgmap {{ position:absolute; inset:0; background:linear-gradient(160deg, #0B3B66 0%, #0E7490 100%); }}
#rtitle {{ position:absolute; left:40px; width:1000px; top:190px; text-align:center; visibility:hidden; font-weight:700; font-size:80px; line-height:1.2; {STROKE} }}
#rtitle b {{ color:{YEL}; font-size:100px; }}
#rsvg {{ position:absolute; left:0; top:0; }}
.pin {{ position:absolute; visibility:hidden; }}
.pin > i {{ position:absolute; left:20px; top:20px; width:40px; height:40px; border-radius:50%; background:{YEL}; border:8px solid #fff; box-shadow:0 0 0 10px rgba(255,214,10,.3); }}
.pin span {{ position:absolute; left:-110px; top:80px; width:300px; text-align:center; font-weight:700; font-size:58px; line-height:1.2; {STROKE} }}
#pcn span {{ left:-160px; top:-110px; width:400px; }}
#plane {{ position:absolute; font-size:84px; line-height:1; transform:rotate(-25deg); }}
#chk {{ position:absolute; left:120px; width:840px; top:960px; z-index:38; visibility:hidden; padding:30px 40px 24px; border-radius:30px; background:rgba(255,255,255,.95);
  color:#111; box-shadow:0 20px 60px rgba(0,0,0,.4); }}
#chh {{ font-weight:700; font-size:54px; line-height:1.25; margin-bottom:12px; color:#0B3B66; }}
.ci {{ display:flex; align-items:center; gap:22px; font-weight:700; font-size:44px; line-height:1.3; padding:8px 0; visibility:hidden; }}
.box {{ display:inline-flex; width:48px; height:48px; flex:none; border-radius:12px; border:5px solid #94A3B8; }}
.cap {{ position:absolute; left:70px; width:940px; bottom:270px; z-index:45; text-align:center; visibility:hidden; font-weight:700; font-size:70px; line-height:1.32; text-wrap:balance; }}
.w {{ display:inline-block; color:#fff; visibility:hidden; {STROKE} transform-origin:50% 70%; }}
.bgend {{ position:absolute; inset:0; background:linear-gradient(165deg, #0B3B66 0%, #0E7490 70%, #0F766E 100%); }}
#eflag {{ position:absolute; left:0; width:1080px; top:420px; text-align:center; font-size:120px; visibility:hidden; }}
#eh {{ position:absolute; left:40px; width:1000px; top:620px; text-align:center; font-weight:700; font-size:104px; line-height:1.2; visibility:hidden; {STROKE} }}
#epill {{ position:absolute; left:240px; width:600px; top:800px; text-align:center; font-weight:700; font-size:64px; line-height:1.3; padding:16px 0 10px;
  border-radius:80px; background:{YEL}; color:#111; visibility:hidden; box-shadow:0 14px 36px rgba(0,0,0,.35); }}
#earrow {{ position:absolute; left:509px; top:1140px; visibility:hidden; }}
#ebtn {{ position:absolute; left:170px; width:740px; top:1240px; height:150px; visibility:hidden; }}
#ebin {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; gap:16px; border-radius:80px; font-weight:700; font-size:64px; color:#fff;
  background:#16A34A; box-shadow:0 16px 44px rgba(0,0,0,.45); padding-top:8px; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>China Medical Visa — 6 approved</title><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920">
{chr(10).join(html)}
<audio id="mix" src="build/mix.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="20"></audio>
</div>
<script src="media/gsap.min.js"></script>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body></html>
"""
(ROOT / "index.html").write_text(out, encoding="utf-8")
print(f"built {TOTAL}s, {k} caption words, {len(pages)} pages, {len(sfx)} sfx")
