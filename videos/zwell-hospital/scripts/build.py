#!/usr/bin/env python3
"""Z Well Specialized Hospital promo -> index.html (HyperFrames 0.9.23, 1080x1920).
8K renders cropped to 9:16 with slow push-ins and crossfades, one motion-graphic per voiceover line (hook, route card,
counters, chips, floor stack, track-record clip, share card, price card, end card), and page-level Bangla captions spread
over each Whisper phrase by spoken-syllable weight. One paused GSAP timeline, seek-safe."""
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PH = json.loads((ROOT / "build/phrases.json").read_text(encoding="utf-8"))
TOTAL = round(PH[-1]["end"] + 1.6, 3)
RED, GRN, GOLD, NAVY = "#E5333B", "#22C55E", "#FFC53D", "#0B1630"
T = lambda x: f"{x:.3f}"
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
html, js = [], []

# line starts (phrase index that opens each spoken line)
LS = {n: PH[i]["start"] for n, i in {1: 0, 2: 3, 3: 5, 4: 6, 5: 7, 6: 8, 7: 10, 8: 11, 9: 12, 10: 13}.items()}

# ---------------- background renders: (start, image, focus) ----------------
SHOTS = [(0.0, "r16"), (LS[2], "r12"), (PH[4]["start"] + 3.0, "r20"), (LS[3], "r14"), (LS[4], "r15"), (LS[5], "r17"),
         (LS[6], "r19"), (PH[9]["start"], "r25"), (LS[7], "r13"), (LS[8], "r24"), (LS[9], "r27"), (LS[10], "r11")]
XF = 0.45
for i, (a, img) in enumerate(SHOTS):
    b = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    st = max(0.0, a - (XF if i else 0))
    d = b - st + (0.05 if i + 1 < len(SHOTS) else 0)
    html.append(f'<img id="bg{i}" class="clip bg" src="build/img/{img}.jpg" alt="" data-start="{T(st)}" data-duration="{T(d)}" data-track-index="1">')
    if i:
        js.append(f'tl.fromTo("#bg{i}", {{opacity:0}}, {{opacity:1, duration:{XF}, ease:"power1.inOut", immediateRender:false}}, {T(st)});')
    sx, ex = (1.02, 1.12) if i % 2 == 0 else (1.12, 1.03)
    js.append(f'tl.fromTo("#bg{i}", {{scale:{sx}}}, {{scale:{ex}, duration:{T(d)}, ease:"none", immediateRender:false}}, {T(st)});')
html.append('<div id="grad"></div>')

# ---------------- helpers ----------------
def show(sel, at, y=40, dur=0.5, ease="power3.out", scale=None):
    sc = f", scale:{scale}" if scale else ""
    sc1 = ", scale:1" if scale else ""
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, y:{y}{sc}}}, {{autoAlpha:1, y:0{sc1}, duration:{dur}, ease:"{ease}"}}, {T(at)});')


def hide(sel, at, dur=0.35):
    js.append(f'tl.to("{sel}", {{autoAlpha:0, y:-30, duration:{dur}, ease:"power2.in"}}, {T(at)});')


def count(el, to, at, dur=0.9):
    js.append(f'count("{el}", {to}, {T(at)}, {dur});')


def end_of(n):
    return LS[n + 1] - 0.35 if n < 10 else TOTAL


# ---------------- L1 hook ----------------
html.append('<div id="hook" class="ov"><small>উত্তর ঢাকার নতুন</small><span>বিশেষায়িত<br>হাসপাতাল</span></div>')
html.append('<div id="own" class="ov pill gold">আপনিও হতে পারেন মালিক</div>')
show("#hook", 0.15, y=60, dur=0.7, ease="back.out(1.6)", scale=0.9)
show("#own", PH[2]["start"] + 0.1, y=30, ease="back.out(2)", scale=0.85)
hide("#hook, #own", end_of(1))

# ---------------- L2 name + route ----------------
html.append('<div id="name" class="ov"><div class="logo"><img src="build/img/logo.png" alt=""></div></div>')
html.append('<div id="route" class="ov card"><div class="rt-h">লোকেশন</div><svg viewBox="0 0 860 300" width="860" height="300">'
            '<path id="rpath" d="M90 230 C 300 230, 420 70, 760 80" fill="none" stroke="#22C55E" stroke-width="10" stroke-linecap="round" '
            'stroke-dasharray="820" stroke-dashoffset="820"/>'
            '<circle cx="90" cy="230" r="26" fill="#fff"/><text x="90" y="241" text-anchor="middle" font-size="30" font-weight="800" fill="#0B1630" font-family="Poppins">M</text>'
            '<g id="rpin"><path d="M760 30 c-28 0 -48 21 -48 47 c0 34 48 78 48 78 s48 -44 48 -78 c0 -26 -20 -47 -48 -47z" fill="#E5333B"/>'
            '<circle cx="760" cy="77" r="17" fill="#fff"/></g></svg>'
            '<div class="rt-a">মিরপুর-১১ মেট্রো</div><div class="rt-b">কালশী মেইন রোড<br><em>১৫০ ফুট চওড়া · মিরপুর-১২</em></div></div>')
show("#name", LS[2] + 0.05, y=40, ease="back.out(1.8)", scale=0.85)
hide("#name", PH[4]["start"] - 0.1)
show("#route", PH[4]["start"] + 0.05)
js.append(f'tl.fromTo("#rpath", {{strokeDashoffset:820}}, {{strokeDashoffset:0, duration:1.6, ease:"power2.inOut", immediateRender:false}}, {T(PH[4]["start"] + 0.4)});')
js.append(f'tl.fromTo("#rpin", {{autoAlpha:0, y:-60}}, {{autoAlpha:1, y:0, duration:0.5, ease:"bounce.out"}}, {T(PH[4]["start"] + 1.8)});')
hide("#route", end_of(2))

# ---------------- L3 / L4 stat cards ----------------
def stats(n, items, times):
    html.append(f'<div id="st{n}" class="ov stats">' + "".join(
        f'<div class="stat" id="s{n}_{k}"><b><span id="c{n}_{k}">{"০" if num else ""}</span>{suf}</b><i>{lab}</i></div>'
        for k, (num, suf, lab) in enumerate(items)) + '</div>')
    js.append(f'tl.set("#st{n}", {{autoAlpha:1}}, {T(LS[n])});')
    for k, ((num, suf, lab), at) in enumerate(zip(items, times)):
        show(f"#s{n}_{k}", at, y=50, ease="back.out(1.6)", scale=0.9)
        if num:
            count(f"#c{n}_{k}", num, at + 0.05)
    hide(f"#st{n}", end_of(n))


p5, p6 = PH[5], PH[6]
stats(3, [(8, "টি", "অপারেশন থিয়েটার"), (2, "টি", "ক্যাথ ল্যাব"), (30, " শয্যা", "ICU · HDU · CCU")],
      [p5["start"] + 0.6, p5["start"] + 2.9, p5["start"] + 4.3])
stats(4, [(3, "টি", "MRI"), (3, "টি", "CT স্ক্যান"), (0, "ফুল-ফ্লোর", "আধুনিক ল্যাবরেটরি")],
      [p6["start"] + 1.4, p6["start"] + 2.7, p6["start"] + 4.0])

# ---------------- L5 chips ----------------
p7 = PH[7]
html.append('<div id="chips" class="ov"><div class="chipx big" id="k0"><b>১০</b> শয্যার NICU</div>'
            '<div class="chipx" id="k1">ডায়ালাইসিস</div><div class="chipx" id="k2">ফিজিওথেরাপি</div><div class="chipx" id="k3">ডেন্টাল ইউনিট</div></div>')
js.append(f'tl.set("#chips", {{autoAlpha:1}}, {T(LS[5])});')
for k, dt in enumerate([0.5, 3.0, 4.0, 5.0]):
    show(f"#k{k}", p7["start"] + dt, y=0, ease="back.out(2.2)", scale=0.6)
hide("#chips", end_of(5))

# ---------------- L6 floor stack + facilities ----------------
bars = "".join(f'<i class="fl" id="fl{k}"></i>' for k in range(14))
bsm = "".join(f'<i class="bs" id="bs{k}"></i>' for k in range(3))
html.append(f'<div id="stack" class="ov card"><div class="tower"><div class="up">{bars}</div><div class="ground"></div><div class="dn">{bsm}</div></div>'
            '<div class="stk-t"><b>১৪</b> তলা<br><span>+ ৩ বেসমেন্ট</span></div></div>')
html.append('<div id="fac" class="ov"><div class="fc" id="f0"><u>H</u>ছাদে হেলিপ্যাড</div><div class="fc" id="f1"><u>+</u>আলাদা জরুরি প্রবেশপথ</div>'
            '<div class="fc" id="f2"><u>P</u>১২০ গাড়ির পার্কিং</div></div>')
show("#stack", LS[6] + 0.05)
js.append(f'tl.fromTo(".fl", {{scaleX:0, autoAlpha:0}}, {{scaleX:1, autoAlpha:1, duration:0.18, stagger:-0.07, ease:"power2.out"}}, {T(LS[6] + 0.3)});')
js.append(f'tl.fromTo(".bs", {{scaleX:0, autoAlpha:0}}, {{scaleX:1, autoAlpha:1, duration:0.2, stagger:0.12, ease:"power2.out"}}, {T(LS[6] + 1.3)});')
hide("#stack", PH[9]["start"] - 0.2)
js.append(f'tl.set("#fac", {{autoAlpha:1}}, {T(PH[9]["start"])});')
for k, dt in enumerate([0.15, 1.3, 3.4]):
    show(f"#f{k}", PH[9]["start"] + dt, y=0, ease="back.out(1.8)", scale=0.7)
hide("#fac", end_of(6))

# ---------------- L7 track record ----------------
html.append(f'<div id="trk" class="ov card"><small>প্রকল্প বাস্তবায়নে</small><b>জেড ওয়েল হোমস</b>'
            f'<video id="pv" class="clip" src="build/projects.mp4" muted playsinline data-start="{T(LS[7])}" data-duration="{T(LS[8] - LS[7])}" '
            f'data-media-start="0" data-track-index="3"></video><em>মিরপুরে একাধিক প্রকল্প আজ বাস্তব</em></div>')
show("#trk", LS[7] + 0.05)
hide("#trk", end_of(7))

# ---------------- L8 share card ----------------
html.append('<div id="share" class="ov card"><div class="sh-h">প্রতিটি শেয়ারে</div>'
            '<div class="tick" id="t0"><i>✓</i>জমির মালিকানা</div><div class="tick" id="t1"><i>✓</i>প্রায় <b>১১৬০</b> বর্গফুট<br>কমার্শিয়াল স্পেস</div></div>')
show("#share", LS[8] + 0.05)
show("#t0", PH[11]["start"] + 1.4, y=0, ease="back.out(2)", scale=0.8)
show("#t1", PH[11]["start"] + 2.6, y=0, ease="back.out(2)", scale=0.8)
hide("#share", end_of(8))

# ---------------- L9 price card ----------------
html.append('<div id="price" class="ov card"><small>বুকিং মাত্র</small><b>৳<span id="pr">০</span></b>'
            '<em>নির্মাণ খরচ <strong>৪৮</strong> মাসিক কিস্তিতে</em></div>')
show("#price", LS[9] + 0.05, ease="back.out(1.5)", scale=0.9)
js.append(f'tl.fromTo(PR, {{v:0}}, {{v:500000, duration:1.1, ease:"power2.out", immediateRender:false, onUpdate:()=>{{document.getElementById("pr").textContent=lakh(PR.v)}}}}, {T(LS[9] + 0.3)});')
hide("#price", end_of(9))

# ---------------- L10 end card ----------------
html.append('<div id="dim"></div><div id="endc" class="ov"><div class="logo big"><img src="build/img/logo.png" alt=""></div>'
            '<div class="ltd">শেয়ার সীমিত</div><div id="call"><div id="ring"></div><small>এখনই কল করুন</small><b>+880 1713-201960</b></div>'
            '<div class="addr">কালশী মেইন রোড, মিরপুর-১২, ঢাকা</div></div>')
js.append(f'tl.fromTo("#dim", {{opacity:0}}, {{opacity:1, duration:0.5, immediateRender:false}}, {T(LS[10])});')
show("#endc .logo", LS[10] + 0.1, y=40, ease="back.out(1.6)", scale=0.85)
show("#endc .ltd", LS[10] + 0.4, y=20)
show("#call", PH[13]["start"] + 1.2, y=60, ease="back.out(1.6)", scale=0.85)
show("#endc .addr", PH[13]["start"] + 1.6, y=20)
js.append(f'tl.set("#endc", {{autoAlpha:1}}, {T(LS[10])});')
js.append(f'tl.fromTo("#ring", {{scale:1, opacity:.9}}, {{scale:1.15, opacity:0, duration:1.0, ease:"power2.out", repeat:2, repeatDelay:.25, immediateRender:false}}, {T(PH[13]["start"] + 1.9)});')
js.append(f'tl.fromTo("#call", {{scale:1}}, {{scale:1.04, duration:0.5, ease:"sine.inOut", yoyo:true, repeat:5, immediateRender:false}}, {T(PH[13]["start"] + 1.9)});')

# ---------------- captions: (display, spoken) pages per phrase ----------------
CAP = {
    (0, 1): [("উত্তর ঢাকায় আসছে", "উত্তর ঢাকায় আসছে"), ("নতুন <y>বিশেষায়িত হাসপাতাল</y>", "নতুন বিশেষায়িত হাসপাতাল")],
    (2,): [("আর আপনিও হতে পারেন এর একজন <y>মালিক</y>", "আর আপনিও হতে পারেন এর একজন মালিক")],
    (3,): [("জেড ওয়েল স্পেশালাইজড হাসপাতাল", "জেড ওয়েল স্পেশালাইজড হাসপাতাল")],
    (4,): [("মিরপুর-১২ এর <y>১৫০ ফুট</y> চওড়া কালশী মেইন রোডে,", "মিরপুর বারোর একশো পঞ্চাশ ফুট চওড়া কালশী মেইন রোডে"),
           ("<y>মিরপুর-১১ মেট্রো</y> স্টেশন থেকে", "মিরপুর এগারো মেট্রো স্টেশন থেকে"), ("মাত্র কয়েক মিনিটের পথ", "মাত্র কয়েক মিনিটের পথ")],
    (5,): [("এখানে থাকছে", "এখানে থাকছে"), ("<y>৮টি</y> অপারেশন থিয়েটার, <y>২টি</y> ক্যাথ ল্যাব,", "আটটি অপারেশন থিয়েটার দুটি ক্যাথ ল্যাব"),
           ("আর <y>৩০ শয্যার</y> ICU, HDU ও CCU", "আর ত্রিশ শয্যার আইসিইউ এইচডিইউ ও সিসিইউ")],
    (6,): [("রোগ নির্ণয়ের জন্য", "রোগ নির্ণয়ের জন্য"), ("<y>৩টি</y> MRI, <y>৩টি</y> CT স্ক্যান,", "তিনটি এমআরআই তিনটি সিটি স্ক্যান"),
           ("আর পুরো একটি ফ্লোর জুড়ে আধুনিক <y>ল্যাবরেটরি</y>", "আর পুরো একটি ফ্লোর জুড়ে আধুনিক ল্যাবরেটরি")],
    (7,): [("নবজাতকদের জন্য", "নবজাতকদের জন্য"), ("<y>১০ শয্যার</y> NICU,", "দশ শয্যার এনআইসিইউ"), ("সাথে ডায়ালাইসিস,", "সাথে ডায়ালাইসিস"),
           ("ফিজিওথেরাপি আর ডেন্টাল ইউনিট", "ফিজিওথেরাপি আর ডেন্টাল ইউনিট")],
    (8,): [("<y>৩টি বেসমেন্টসহ ১৪ তলা</y> ভবন", "তিনটি বেসমেন্টসহ চৌদ্দ তলা ভবন")],
    (9,): [("ছাদে <y>হেলিপ্যাড</y>,", "ছাদে হেলিপ্যাড"), ("জরুরি বিভাগের জন্য", "জরুরি বিভাগের জন্য"), ("আলাদা প্রবেশপথ,", "আলাদা প্রবেশপথ"),
           ("আর <y>১২০টি</y> গাড়ির পার্কিং", "আর একশো বিশটি গাড়ির পার্কিং")],
    (10,): [("প্রকল্পটি বাস্তবায়ন করছে <y>জেড ওয়েল হোমস</y> —", "প্রকল্পটি বাস্তবায়ন করছে জেড ওয়েল হোমস"),
            ("মিরপুরে যাদের একাধিক প্রকল্প", "মিরপুরে যাদের একাধিক প্রকল্প"), ("আজ <y>বাস্তব</y>", "আজ বাস্তব")],
    (11,): [("প্রতিটি শেয়ারে থাকছে", "প্রতিটি শেয়ারে থাকছে"), ("<y>জমির মালিকানা</y>,", "জমির মালিকানা"),
            ("আর প্রায় <y>১১৬০ বর্গফুট</y>", "আর প্রায় এগারোশো ষাট বর্গফুট"), ("কমার্শিয়াল স্পেস", "কমার্শিয়াল স্পেস")],
    (12,): [("বুকিং মাত্র <y>৫ লক্ষ টাকায়</y>,", "বুকিং মাত্র পাঁচ লক্ষ টাকায়"), ("আর নির্মাণ খরচ <y>৪ বছরের</y> মাসিক কিস্তিতে", "আর নির্মাণ খরচ চার বছরের মাসিক কিস্তিতে")],
}


def syl(s):
    return max(1, sum(1 for c in s if unicodedata.category(c) in ("Lo", "Mc") or c.isalnum()))


k = 0
for idx, pages in CAP.items():
    a, b = PH[idx[0]]["start"], PH[idx[-1]]["end"]
    w = [syl(sp) for _, sp in pages]
    t = a
    for (disp, sp), wt in zip(pages, w):
        d = (b - a) * wt / sum(w)
        disp = disp.replace("<y>", '<em>').replace("</y>", "</em>")
        html.append(f'<div class="cap" id="cp{k}">{disp}</div>')
        js.append(f'tl.fromTo("#cp{k}", {{autoAlpha:0, y:18, scale:.96}}, {{autoAlpha:1, y:0, scale:1, duration:0.16, ease:"power2.out"}}, {T(t)});')
        js.append(f'tl.to("#cp{k}", {{autoAlpha:0, duration:0.1}}, {T(t + d - 0.06)});')
        t += d
        k += 1

CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; font-family:"Hind Siliguri","Poppins",sans-serif; color:#fff; }}
.bg {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 45%; }}
#grad {{ position:absolute; inset:0; z-index:5; background:linear-gradient(180deg, rgba(5,10,25,.55) 0%, rgba(5,10,25,0) 26%, rgba(5,10,25,0) 58%, rgba(5,10,25,.82) 100%); }}
.ov {{ position:absolute; z-index:20; visibility:hidden; }}
.card {{ background:rgba(11,22,48,.86); border:2px solid rgba(255,255,255,.18); border-radius:34px; box-shadow:0 24px 60px rgba(0,0,0,.45); }}
#hook {{ left:60px; right:60px; top:250px; text-align:center; font-weight:700; }}
#hook small {{ display:block; font-size:62px; color:#fff; text-shadow:0 4px 18px rgba(0,0,0,.7); }}
#hook span {{ display:block; font-size:132px; line-height:1.08; color:#fff; -webkit-text-stroke:10px {NAVY}; paint-order:stroke fill; text-shadow:0 8px 30px rgba(0,0,0,.6); }}
.pill {{ left:50%; margin-left:-330px; width:660px; top:640px; text-align:center; font-weight:700; font-size:54px; padding:14px 0 8px; border-radius:60px; }}
.gold {{ background:{GOLD}; color:{NAVY}; box-shadow:0 14px 40px rgba(255,197,61,.35); }}
#name {{ left:50%; margin-left:-330px; top:250px; width:660px; }}
.logo {{ background:#fff; border-radius:30px; padding:20px 30px; box-shadow:0 20px 50px rgba(0,0,0,.45); text-align:center; }}
.logo img {{ width:600px; display:block; margin:0 auto; }}
#route {{ left:60px; top:200px; width:960px; height:520px; padding:30px 50px; }}
#route svg {{ position:absolute; left:50px; top:120px; }}
.rt-h {{ font-weight:700; font-size:40px; color:{GRN}; }}
.rt-a {{ position:absolute; left:46px; top:400px; font-weight:700; font-size:40px; }}
.rt-b {{ position:absolute; right:40px; top:300px; width:430px; text-align:right; font-weight:700; font-size:50px; line-height:1.2; }}
.rt-b em {{ font-style:normal; font-size:36px; color:{GOLD}; }}
.stats {{ left:60px; right:60px; top:200px; display:flex; flex-direction:column; gap:26px; }}
.stat {{ visibility:hidden; display:flex; align-items:center; gap:30px; background:rgba(11,22,48,.86); border-left:12px solid {RED}; border-radius:28px; padding:22px 36px 14px; box-shadow:0 18px 44px rgba(0,0,0,.4); }}
.stat b {{ font-family:"Hind Siliguri",sans-serif; font-weight:700; font-size:104px; line-height:1; color:#fff; min-width:270px; }}
.stat i {{ font-style:normal; font-weight:700; font-size:50px; line-height:1.15; color:#E8EEF8; }}
#chips {{ left:60px; right:60px; top:210px; display:flex; flex-wrap:wrap; gap:22px; justify-content:center; }}
.chipx {{ visibility:hidden; background:#fff; color:{NAVY}; font-weight:700; font-size:52px; padding:16px 40px 8px; border-radius:60px; box-shadow:0 14px 34px rgba(0,0,0,.35); }}
.chipx.big {{ background:{RED}; color:#fff; font-size:66px; width:100%; text-align:center; }}
.chipx.big b {{ font-size:90px; }}
#stack {{ left:60px; top:190px; width:960px; height:640px; padding:40px; }}
.tower {{ position:absolute; left:80px; top:40px; width:300px; }}
.up {{ display:flex; flex-direction:column; gap:7px; }}
.fl {{ display:block; height:24px; border-radius:5px; background:linear-gradient(90deg,{GRN},#5EE89A); transform-origin:0 50%; }}
.ground {{ height:8px; margin:10px -30px; background:#fff; border-radius:4px; }}
.dn {{ display:flex; flex-direction:column; gap:7px; }}
.bs {{ display:block; height:24px; border-radius:5px; background:repeating-linear-gradient(90deg,#8A94A8 0 22px,#6B7489 22px 30px); transform-origin:0 50%; }}
.stk-t {{ position:absolute; left:450px; top:170px; font-weight:700; font-size:80px; line-height:1.1; }}
.stk-t b {{ font-size:170px; color:{GRN}; }}
.stk-t span {{ font-size:64px; color:#C9D2E3; }}
#fac {{ left:60px; right:60px; top:220px; display:flex; flex-direction:column; gap:24px; }}
.fc {{ visibility:hidden; display:flex; align-items:center; gap:28px; background:rgba(11,22,48,.86); border-radius:28px; padding:20px 34px 12px; font-weight:700; font-size:58px; box-shadow:0 18px 44px rgba(0,0,0,.4); }}
.fc u {{ text-decoration:none; flex:none; width:92px; height:92px; border-radius:50%; background:{RED}; color:#fff; font-family:"Poppins",sans-serif; font-weight:800; font-size:56px; line-height:92px; text-align:center; padding-top:4px; }}
#trk {{ left:90px; top:180px; width:900px; padding:34px 40px 28px; text-align:center; }}
#trk small {{ display:block; font-weight:700; font-size:42px; color:#C9D2E3; }}
#trk b {{ display:block; font-weight:700; font-size:84px; line-height:1.15; color:{GOLD}; }}
#pv {{ position:relative; display:block; width:820px; height:461px; object-fit:cover; border-radius:22px; margin:18px auto 14px; }}
#trk em {{ font-style:normal; font-weight:700; font-size:44px; }}
#share {{ left:60px; top:230px; width:960px; padding:44px 54px 36px; }}
.sh-h {{ font-weight:700; font-size:58px; color:{GOLD}; margin-bottom:18px; }}
.tick {{ visibility:hidden; display:flex; align-items:flex-start; gap:26px; font-weight:700; font-size:66px; line-height:1.2; margin:16px 0; }}
.tick i {{ font-style:normal; flex:none; width:84px; height:84px; border-radius:50%; background:{GRN}; color:#fff; text-align:center; line-height:92px; font-size:54px; }}
.tick b {{ color:{GRN}; }}
#price {{ left:90px; top:260px; width:900px; padding:40px 40px 34px; text-align:center; border:3px solid {GOLD}; }}
#price small {{ display:block; font-weight:700; font-size:58px; color:#E8EEF8; }}
#price b {{ display:block; font-weight:700; font-size:150px; line-height:1.1; color:{GOLD}; white-space:nowrap; }}
#price em {{ display:block; font-style:normal; font-weight:700; font-size:50px; margin-top:8px; }}
#price strong {{ color:{GRN}; }}
#dim {{ position:absolute; inset:0; z-index:15; background:rgba(5,10,25,.62); opacity:0; }}
#endc {{ left:0; right:0; top:260px; text-align:center; }}
#endc .logo {{ visibility:hidden; display:inline-block; }}
#endc .logo.big img {{ width:720px; }}
.ltd {{ visibility:hidden; margin-top:50px; font-weight:700; font-size:72px; color:{GOLD}; }}
#call {{ visibility:hidden; position:relative; width:900px; margin:40px auto 0; padding:26px 0 18px; border-radius:40px; background:linear-gradient(90deg,#15803D,#166534); box-shadow:0 20px 50px rgba(34,197,94,.4); }}
#ring {{ position:absolute; inset:-4px; border:6px solid {GRN}; border-radius:44px; opacity:0; }}
#call small {{ display:block; font-weight:700; font-size:54px; color:#fff; }}
#call b {{ display:block; font-family:"Poppins",sans-serif; font-weight:800; font-size:88px; line-height:1.15; color:#fff; white-space:nowrap; }}
.addr {{ visibility:hidden; margin-top:34px; font-weight:700; font-size:44px; color:#E8EEF8; }}
.cap {{ position:absolute; left:50px; width:980px; bottom:250px; z-index:40; text-align:center; visibility:hidden; font-weight:700; font-size:70px; line-height:1.3;
  color:#fff; -webkit-text-stroke:11px #000; paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.55); text-wrap:balance; }}
.cap em {{ font-style:normal; color:{GOLD}; }}
"""
HEAD = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>Z Well Specialized Hospital — promo</title><style>
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-bengali-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0964-0965,U+0980-09FE,U+200C-200D,U+2011,U+25CC; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F,U+2713,U+09F3; }}
@font-face {{ font-family:"Poppins"; src:url(fonts/poppins-latin-800-normal.woff2) format("woff2"); font-weight:800; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{T(TOTAL)}" data-width="1080" data-height="1920">
"""
JS = """<script src="media/gsap.min.js"></script>
<script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const BND = "০১২৩৪৫৬৭৮৯";
const bn = n => String(n).replace(/[0-9]/g, d => BND[d]);
const lakh = v => { const n = Math.round(v / 1000) * 1000; const s = String(n); if (s.length <= 3) return bn(s);
  const last3 = s.slice(-3); let rest = s.slice(0, -3); const parts = []; while (rest.length > 2) { parts.unshift(rest.slice(-2)); rest = rest.slice(0, -2); }
  if (rest) parts.unshift(rest); return bn(parts.join(",") + "," + last3); };
const PR = { v: 0 };
function count(sel, to, at, dur) { const o = { v: 0 }; const el = document.querySelector(sel);
  tl.fromTo(o, { v: 0 }, { v: to, duration: dur, ease: "power2.out", immediateRender: false, onUpdate: () => { el.textContent = bn(Math.round(o.v)); } }, at); }
"""
out = HEAD + "\n".join(html) + "\n</div>\n" + JS + "\n".join(js) + f'\ntl.set({{}}, {{}}, {T(TOTAL)});\nwindow.__timelines["main"] = tl;\n</script>\n</body></html>\n'
(ROOT / "index.html").write_text(out, encoding="utf-8")
(ROOT / "build/timeline.json").write_text(json.dumps({"total": TOTAL, "lines": PH}, ensure_ascii=False, indent=1), encoding="utf-8")
print("index.html", TOTAL, "captions", k)
