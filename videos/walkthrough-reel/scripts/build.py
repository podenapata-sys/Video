#!/usr/bin/env python3
"""Walkthrough reel -> index.html for one cut (55|30): jump-cut segments with a 4-frame zoom punch + slow push, top-left location
chips, hook headline, word-by-word subtitles (active word pops + turns yellow; feature words larger yellow, positive words larger
green; sparse emoji), Bakaina.com watermark, and the listing end card. HyperFrames 0.9.23, one paused GSAP timeline, seek-safe."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUT = sys.argv[1] if len(sys.argv) > 1 else "55"
TL = json.loads((ROOT / f"build/timeline_{CUT}.json").read_text(encoding="utf-8"))
TOTAL, TALK, SEGS, W = TL["total"], TL["talk"], TL["segs"], TL["words"]
YEL, GRN = "#FFD60A", "#22C55E"
FEATURE = ("চার", "বেড", "বাথ", "বারান্দা", "ড্রয়িং", "ডাইনিং", "কিচেন", "ভিউ", "ফ্ল্যাট", "স্কয়ার", "গেট", "লেক", "বাইশো", "তিনশো",
           "চৌকাঠ", "সেগুনের", "মাস্টার", "বেডরুমে", "স্টেইনলেস", "বসুন্ধরা", "এম")
POSITIVE = ("সুন্দর", "বিশাল", "প্রশস্ত", "আলো", "বাতাস", "নান্দনিক", "চমৎকার", "রেডি", "সম্পূর্ণ", "পর্যাপ্ত")
EMOJI = {"গেট": "🚪", "চৌকাঠ": "🚪", "ফ্ল্যাট": "🏠", "বিকেলবেলা": "🌇"}
LISTING = {"name": "জেড ওয়েল লেক লোটাস", "loc": "এম-ব্লক, বসুন্ধরা আবাসিক এলাকা", "spec": "৪ বেড • ৫ বাথ • ৪ বারান্দা",
           "size": "২,২০০ বর্গফুট", "price": "মোট মূল্য ২ কোটি ৩ লাখ টাকা", "price2": "(গ্যারেজসহ) • ৯,০০০ টাকা/বর্গফুট",
           "handover": "হস্তান্তর: ২ মাস", "phone": "01713-201960", "page": "Bakaina.com"}
T = lambda x: f"{x:.3f}"
html, js = [], []


def kind(w):
    base = w.strip("।,—‑-")
    if base.startswith(POSITIVE):
        return "pos"
    if base.startswith(FEATURE):
        return "feat"
    return ""


html.append(f'<div id="mv"><video id="v" class="clip" src="build/talk_{CUT}.mp4" muted playsinline data-start="0" data-duration="{T(TOTAL)}" '
            f'data-media-start="0" data-track-index="1"></video></div><div id="topfade"></div>')
for s in SEGS:
    a, b = s["start"], min(s["end"], TALK)
    if s["k"]:
        js.append(f'tl.fromTo("#mv", {{scale:1.06}}, {{scale:1.0, duration:0.133, ease:"power2.out", immediateRender:false}}, {T(a)});')
    if b - a > 3.0:
        js.append(f'tl.fromTo("#mv", {{scale:1.0}}, {{scale:1.05, duration:{T(b - a - 0.14)}, ease:"none", immediateRender:false}}, {T(a + 0.14)});')
    if s["chip"]:
        html.append(f'<div class="chip" id="ch{s["k"]}"><i></i>{s["chip"]}</div>')
        js.append(f'tl.fromTo("#ch{s["k"]}", {{autoAlpha:0, x:-30}}, {{autoAlpha:1, x:0, duration:0.25, ease:"power2.out"}}, {T(a + 0.05)});')
        js.append(f'tl.to("#ch{s["k"]}", {{autoAlpha:0, duration:0.15}}, {T(max(a + 0.4, b - 0.15))});')

# hook headline (0-3 s), taken from the narrator's own words
html.append('<div id="hook"><span>সম্পূর্ণ <b>রেডি ফ্ল্যাট</b></span><small>বসুন্ধরা এম‑ব্লক</small></div>')
js.append('tl.fromTo("#hook", {autoAlpha:0, scale:1.4, y:-20}, {autoAlpha:1, scale:1, y:0, duration:0.4, ease:"back.out(2.4)"}, 0.15);')
js.append('tl.to("#hook", {autoAlpha:0, y:-20, duration:0.25}, 3.0);')

# subtitles: 3-5 words per page
pages, cur = [], []
for wd in W:
    if cur and (len(cur) >= 5 or cur[-1]["seg"] != wd["seg"] or (len(cur) >= 3 and cur[-1]["w"][-1] in "।,")):
        pages.append(cur)
        cur = []
    cur.append(wd)
pages.append(cur)
k = 0
used_emo = set()           # each emoji at most once per video (no spam)
for p, pg in enumerate(pages):
    spans = []
    for i, x in enumerate(pg):
        kd = kind(x["w"])
        hit = next((key for key in EMOJI if x["w"].startswith(key)), None)
        emo = f' <i class="emo">{EMOJI[hit]}</i>' if hit and hit not in used_emo else ""
        if hit:
            used_emo.add(hit)
        spans.append(f'<span class="w {kd}" id="w{k + i}">{x["w"]}{emo}</span>')
    html.append(f'<div class="cap" id="pg{p}">{" ".join(spans)}</div>')
    nxt = pages[p + 1][0]["start"] if p + 1 < len(pages) else None
    p_end = min(nxt - 0.02, pg[-1]["end"] + 0.6) if nxt else min(TALK, pg[-1]["end"] + 0.5)
    js.append(f'tl.set("#pg{p}", {{autoAlpha:1}}, {T(max(0, pg[0]["start"] - 0.02))});')
    for i, x in enumerate(pg):
        a = x["start"]
        b2 = pg[i + 1]["start"] if i + 1 < len(pg) else min(x["end"] + 0.2, p_end)
        kd = kind(x["w"])
        js.append(f'tl.fromTo("#w{k + i}", {{autoAlpha:0, scale:0.85}}, {{autoAlpha:1, scale:1, duration:0.1, ease:"back.out(2)"}}, {T(a)});')
        if not kd:
            js.append(f'tl.set("#w{k + i}", {{color:"{YEL}"}}, {T(a)}); tl.set("#w{k + i}", {{color:"#FFFFFF"}}, {T(b2)});')
    js.append(f'tl.set("#pg{p}", {{autoAlpha:0}}, {T(p_end)});')
    k += len(pg)

# end card (over the frozen last frame), facts exactly from the user's listing
e0 = TALK - 0.3
L = LISTING
html.append(f'<div id="dim"></div><div id="end"><div id="ein">'
            f'<div class="e1" id="e1">{L["name"]}</div><div class="e2" id="e2"><i class="emo">📍</i> {L["loc"]}</div>'
            f'<div class="e3" id="e3">{L["spec"]} <span>|</span> {L["size"]}</div>'
            f'<div class="e4" id="e4">{L["price"]}<small>{L["price2"]}</small></div><div class="e5" id="e5">{L["handover"]}</div>'
            f'<div id="btn"><div id="bin"><i class="emo">💬</i> এখনই মেসেজ করুন</div></div>'
            f'<div class="e6" id="e6"><i class="emo">📞</i> {L["phone"]}</div></div></div>')
js.append(f'tl.fromTo("#dim", {{opacity:0}}, {{opacity:1, duration:0.4, immediateRender:false}}, {T(e0)});')
js.append(f'tl.fromTo("#end", {{autoAlpha:0, y:60}}, {{autoAlpha:1, y:0, duration:0.45, ease:"back.out(1.6)"}}, {T(e0)});')
for i, sel in enumerate(["#e1", "#e2", "#e3", "#e4", "#e5", "#btn", "#e6"]):
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, y:24}}, {{autoAlpha:1, y:0, duration:0.3, ease:"power2.out"}}, {T(e0 + 0.15 + i * 0.12)});')
reps = int((TOTAL - e0 - 1.4) / 0.8)
js.append(f'tl.fromTo("#bin", {{scale:1}}, {{scale:1.06, duration:0.4, ease:"sine.inOut", yoyo:true, repeat:{max(1, reps * 2 - 1)}, immediateRender:false}}, {T(e0 + 1.2)});')

STROKE = "-webkit-text-stroke:12px #000; paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.55);"
CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-bengali-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0964-0965,U+0980-09FE,U+200C-200D,U+2011,U+25CC; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Poppins"; src:url(fonts/poppins-latin-800-normal.woff2) format("woff2"); font-weight:800; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Ad Emoji"; src:url(fonts/emoji-subset.ttf) format("truetype"); font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; font-family:"Hind Siliguri", sans-serif; color:#fff; }}
#mv {{ position:absolute; inset:0; transform-origin:50% 45%; }}
#mv video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
#topfade {{ position:absolute; left:0; top:0; width:1080px; height:360px; background:linear-gradient(180deg, rgba(0,0,0,.42), rgba(0,0,0,0)); }}
.emo {{ font-style:normal; font-family:"Ad Emoji", sans-serif; -webkit-text-stroke:0; }}
.chip {{ position:absolute; left:48px; top:160px; z-index:30; visibility:hidden; display:flex; align-items:center; gap:14px; padding:12px 28px 8px 22px;
  border-radius:40px; background:rgba(15,15,15,.62); border:2px solid rgba(255,255,255,.35); font-weight:700; font-size:44px; line-height:1.25; }}
.chip i {{ width:16px; height:16px; border-radius:50%; background:{YEL}; box-shadow:0 0 0 6px rgba(255,214,10,.25); }}
#hook {{ position:absolute; left:40px; width:1000px; top:270px; z-index:35; text-align:center; visibility:hidden; font-weight:700; }}
#hook span {{ display:block; font-size:104px; line-height:1.15; {STROKE} }}
#hook b {{ color:{YEL}; }}
#hook small {{ display:block; margin-top:6px; font-size:54px; color:#fff; {STROKE} }}
.cap {{ position:absolute; left:60px; width:960px; bottom:290px; z-index:40; text-align:center; visibility:hidden; font-weight:700; font-size:68px; line-height:1.34;
  text-wrap:balance; }}
.w {{ display:inline-block; color:#fff; visibility:hidden; {STROKE} transform-origin:50% 70%; }}
.w.feat {{ color:{YEL}; font-size:78px; }}
.w.pos {{ color:{GRN}; font-size:78px; }}
#wm {{ position:absolute; left:40px; bottom:262px; z-index:50; font-family:"Poppins", sans-serif; font-weight:800; font-size:28px; opacity:.6;
  -webkit-text-stroke:5px #000; paint-order:stroke fill; }}
#dim {{ position:absolute; inset:0; z-index:44; background:rgba(0,0,0,.45); opacity:0; }}
#end {{ position:absolute; left:60px; width:960px; top:300px; z-index:45; visibility:hidden; }}
#ein {{ display:flex; flex-direction:column; align-items:center; gap:14px; padding:44px 40px 40px; border-radius:40px; background:rgba(12,18,28,.78);
  border:2px solid rgba(255,255,255,.18); box-shadow:0 24px 70px rgba(0,0,0,.5); text-align:center; }}
.e1 {{ font-weight:700; font-size:76px; line-height:1.2; color:{YEL}; }}
.e2 {{ font-weight:700; font-size:44px; line-height:1.3; color:#E5E7EB; }}
.e3 {{ font-weight:700; font-size:50px; line-height:1.3; }}
.e3 span {{ color:rgba(255,255,255,.4); }}
.e4 {{ font-weight:700; font-size:62px; line-height:1.25; color:{GRN}; }}
.e4 small {{ display:block; font-size:38px; color:#E5E7EB; }}
.e5 {{ font-weight:700; font-size:42px; line-height:1.3; color:#E5E7EB; }}
#btn {{ position:relative; width:700px; height:130px; margin-top:16px; }}
#bin {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; gap:14px; border-radius:70px; background:#16A34A; font-weight:700;
  font-size:58px; padding-top:6px; box-shadow:0 14px 40px rgba(0,0,0,.45); }}
.e6 {{ font-family:"Poppins", sans-serif; font-weight:800; font-size:66px; line-height:1.2; margin-top:8px; }}
#end > div > div {{ visibility:hidden; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>{LISTING['name']} — walkthrough {CUT}s</title><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920">
{chr(10).join(html)}
<div id="wm">{LISTING['page']}</div>
<audio id="mix" src="build/mix_{CUT}.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="20"></audio>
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
print(f"built cut {CUT}: {TOTAL}s, {k} words, {len(pages)} pages")
