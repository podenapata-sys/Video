#!/usr/bin/env python3
"""3-in-1 hood -> index.html: enhanced 1080x1920 master, minimalist word-by-word subtitles (soft shadow, active word in yellow),
subtle product highlight (vignette + slow push + glass chips when the voice names the features), and a clean header card that
replaces the burned-in red phone banner. HyperFrames 0.9.23, one paused GSAP timeline, seek-safe."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
TOTAL = TL["total"]
W = TL["words"]
YEL = "#FFD60A"
KEY = ("3-in-1", "Waterproof", "সহজ,", "আরামদায়ক।", "সুরক্ষিত")
T = lambda x: f"{x:.3f}"
html, js = [], []


def at(word, line):
    return next(w["start"] for w in W if w["line"] == line and w["w"].startswith(word))


html.append(f'<div id="mv"><video id="v" class="clip" src="build/master.mp4" muted playsinline data-start="0" data-duration="{T(TOTAL)}" data-media-start="0" '
            f'data-track-index="1"></video><div id="vig"></div>'
            '<div id="hdr"><div id="hin"><div id="hsub"><i class="emo">📞</i> কল / মেসেজ করুন</div><div id="hnum">01632 932249</div></div></div></div>')
js.append(f'tl.fromTo("#mv", {{scale:1.0}}, {{scale:1.06, duration:{T(TOTAL)}, ease:"none", immediateRender:false}}, 0);')

# header card over the burned-in banner (whole video); pulses when the voice says "call the number on screen"
js.append('tl.set("#hdr", {autoAlpha:1}, 0);')
c0 = at("স্ক্রিনে", 3)
js.append(f'tl.fromTo("#hin", {{scale:1}}, {{scale:1.07, duration:0.35, ease:"sine.inOut", yoyo:true, repeat:5, immediateRender:false}}, {T(c0)});')
js.append(f'tl.fromTo("#hin", {{boxShadow:"0 10px 30px rgba(0,0,0,.30)"}}, {{boxShadow:"0 0 0 10px rgba(255,214,10,.85)", duration:0.35, ease:"sine.inOut", yoyo:true, repeat:5, immediateRender:false}}, {T(c0)});')

# feature chips (glass pills, right side) as the voice names them
CHIPS = [("মুখ", 1, "<i class=\"emo\">🙂</i> মুখ"), ("নাক", 1, "<i class=\"emo\">👃</i> নাক"), ("কান", 1, "<i class=\"emo\">👂</i> কান"),
         ("3-in-1", 1, "<b>3-in-1</b>"), ("Waterproof", 1, "<i class=\"emo\">💧</i> Waterproof")]
html.append('<div id="chips">' + "".join(f'<div class="chip" id="ch{i}">{t}</div>' for i, (_, _, t) in enumerate(CHIPS)) + '</div>')
for i, (wd, ln, _) in enumerate(CHIPS):
    js.append(f'tl.fromTo("#ch{i}", {{autoAlpha:0, x:40}}, {{autoAlpha:1, x:0, duration:0.3, ease:"power2.out"}}, {T(at(wd, ln))});')
js.append(f'tl.to("#chips", {{autoAlpha:0, duration:0.25}}, {T(TL["lines"][0]["end"] - 0.1)});')

# minimalist word-by-word subtitles
pages, cur = [], []
for wd in W:
    n = sum(len(x["w"]) + 1 for x in cur)
    if cur and (n + len(wd["w"]) > 24 or (cur[-1]["w"][-1] in "।,?" and n >= 8) or cur[-1]["line"] != wd["line"]):
        pages.append(cur)
        cur = []
    cur.append(wd)
pages.append(cur)
k = 0
for p, pg in enumerate(pages):
    spans = "".join(f'<span class="w{" key" if x["w"].startswith(KEY) else ""}" id="w{k + i}">{x["w"]}</span> ' for i, x in enumerate(pg))
    html.append(f'<div class="cap" id="pg{p}">{spans.strip()}</div>')
    nxt = pages[p + 1][0]["start"] if p + 1 < len(pages) else None
    p_end = nxt - 0.02 if nxt else TOTAL
    js.append(f'tl.set("#pg{p}", {{autoAlpha:1}}, {T(max(0, pg[0]["start"] - 0.02))});')
    for i, x in enumerate(pg):
        a = x["start"]
        b2 = pg[i + 1]["start"] if i + 1 < len(pg) else min(x["end"] + 0.2, p_end)
        key = x["w"].startswith(KEY)
        js.append(f'tl.fromTo("#w{k + i}", {{autoAlpha:0, y:14}}, {{autoAlpha:1, y:0, duration:0.16, ease:"power2.out"}}, {T(a)});')
        if not key:
            js.append(f'tl.set("#w{k + i}", {{color:"{YEL}"}}, {T(a)}); tl.set("#w{k + i}", {{color:"#FFFFFF"}}, {T(b2)});')
    if nxt:
        js.append(f'tl.set("#pg{p}", {{autoAlpha:0}}, {T(p_end)});')
    k += len(pg)

CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-bengali-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0964-0965,U+0980-09FE,U+200C-200D,U+25CC; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Poppins"; src:url(fonts/poppins-latin-800-normal.woff2) format("woff2"); font-weight:800; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Poppins"; src:url(fonts/poppins-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
@font-face {{ font-family:"Ad Emoji"; src:url(fonts/emoji-subset.ttf) format("truetype"); font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; font-family:"Hind Siliguri", "Poppins", sans-serif; color:#fff; }}
#mv {{ position:absolute; inset:0; transform-origin:50% 40%; }}
#mv video {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
#vig {{ position:absolute; inset:0; z-index:5; pointer-events:none; background:radial-gradient(ellipse 72% 52% at 50% 40%, rgba(0,0,0,0) 55%, rgba(0,0,0,.42) 100%); }}
.emo {{ font-style:normal; font-family:"Ad Emoji", sans-serif; }}
#hdr {{ position:absolute; left:176px; width:728px; top:22px; z-index:30; visibility:hidden; }}
#hin {{ display:flex; flex-direction:column; align-items:center; justify-content:center; gap:4px; min-height:262px; padding:22px 30px 20px; border-radius:30px; background:#FFFFFF; color:#111;
  box-shadow:0 10px 30px rgba(0,0,0,.30); }}
#hsub {{ white-space:nowrap; font-weight:700; font-size:40px; line-height:1.25; color:#444; }}
#hnum {{ font-family:"Poppins", sans-serif; font-weight:800; font-size:94px; line-height:1.05; letter-spacing:0; color:#111; white-space:nowrap; }}
#chips {{ position:absolute; right:44px; top:640px; z-index:20; display:flex; flex-direction:column; align-items:flex-end; gap:16px; }}
.chip {{ visibility:hidden; padding:12px 28px 8px; border-radius:50px; font-weight:700; font-size:46px; line-height:1.25; color:#fff;
  background:rgba(20,20,20,.55); border:2px solid rgba(255,255,255,.35); box-shadow:0 8px 24px rgba(0,0,0,.25); }}
.chip b {{ font-family:"Poppins", sans-serif; font-weight:800; color:{YEL}; }}
.cap {{ position:absolute; left:70px; width:940px; bottom:300px; z-index:25; text-align:center; visibility:hidden; font-weight:700; font-size:64px; line-height:1.3;
  text-wrap:balance; }}
.w {{ display:inline-block; color:#fff; visibility:hidden; text-shadow:0 2px 3px rgba(0,0,0,.85), 0 4px 18px rgba(0,0,0,.65); }}
.w.key {{ color:{YEL}; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>3-in-1 Waterproof Hood</title><style>{CSS}</style></head>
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
print(f"built {TOTAL}s, {k} words, {len(pages)} pages")
