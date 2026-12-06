#!/usr/bin/env python3
"""Child-safety short -> index.html: the upscaled original clip with its own sound, plus bold word-by-word Bangla subtitles
(3-5 words per page, active word pops and turns yellow). Reads build/words.json from scripts/captions.py. Also writes out/captions.srt.
HyperFrames 0.9.23, one paused GSAP timeline, seek-safe."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W = json.loads((ROOT / "build/words.json").read_text(encoding="utf-8"))
SC = json.loads((ROOT / "build/scenes.json").read_text(encoding="utf-8"))   # bracketed scene captions: [start, end, text]
TOTAL = 73.86
YEL = "#FFD60A"
T = lambda t: f"{t:.3f}"

# split each sentence (ends in । ? !) into balanced pages of at most 4 words
sents, cur = [], []
for wd in W:
    if cur and (cur[-1]["seg"] != wd["seg"] or cur[-1]["w"][-1] in "।?!" or wd["start"] - cur[-1]["end"] > 0.7):
        sents.append(cur)
        cur = []
    cur.append(wd)
sents.append(cur)
# fast shouted lines: join a short sentence with the next one in the same segment (up to 6 words) so each page stays readable
j = 0
while j < len(sents) - 1:
    a, b = sents[j], sents[j + 1]
    if a[0]["seg"] == b[0]["seg"] and len(a) + len(b) <= 6 and b[0]["start"] - a[0]["start"] < 1.3:
        sents[j:j + 2] = [a + b]
    else:
        j += 1
pages = []
for s in sents:
    if len(s) <= 6 and s[-1]["start"] - s[0]["start"] < 1.5:
        pages.append(s)
        continue
    n = -(-len(s) // 4)
    size = -(-len(s) // n)
    cuts = list(range(len(s), 0, -size))[::-1]          # smaller page first, longer page holds to the end
    starts = [0] + cuts[:-1] if cuts[0] != 0 else cuts[:-1]
    bounds = sorted(set([0] + [c for c in cuts if 0 < c < len(s)] + [len(s)]))
    pages += [s[bounds[i]:bounds[i + 1]] for i in range(len(bounds) - 1)]

html, js, srt = [], [], []
fmt = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
k = 0
for p, pg in enumerate(pages):
    spans = [f'<span class="w" id="w{k + i}">{x["w"]}</span>' for i, x in enumerate(pg)]
    html.append(f'<div class="cap" id="pg{p}">{" ".join(spans)}</div>')
    nxt = pages[p + 1][0]["start"] if p + 1 < len(pages) else None
    p_end = min(nxt - 0.02, pg[-1]["end"] + 0.6) if nxt else min(TOTAL - 0.05, pg[-1]["end"] + 0.6)
    js.append(f'tl.set("#pg{p}", {{autoAlpha:1}}, {T(max(0, pg[0]["start"] - 0.02))});')
    for i, x in enumerate(pg):
        a = x["start"]
        b = pg[i + 1]["start"] if i + 1 < len(pg) else p_end
        js.append(f'tl.fromTo("#w{k + i}", {{autoAlpha:0, scale:0.8}}, {{autoAlpha:1, scale:1, duration:0.1, ease:"back.out(2.2)"}}, {T(a)});')
        js.append(f'tl.set("#w{k + i}", {{color:"{YEL}", scale:1.08}}, {T(a + 0.1)}); tl.set("#w{k + i}", {{color:"#FFFFFF", scale:1}}, {T(b)});')
    js.append(f'tl.set("#pg{p}", {{autoAlpha:0}}, {T(p_end)});')
    srt.append((pg[0]["start"], p_end, " ".join(x["w"] for x in pg)))
    k += len(pg)

# hook title (top, 0.15-3.0 s)
html.append('<div id="hook"><span><b>সাবধান!</b></span><span>বোরকা পরে ছেলেধরা</span></div>')
js.append('tl.fromTo("#hook", {autoAlpha:0, scale:1.4, y:-20}, {autoAlpha:1, scale:1, y:0, duration:0.4, ease:"back.out(2.4)"}, 0.15);')
js.append('tl.fromTo("#hook b", {scale:1}, {scale:1.1, duration:0.35, ease:"sine.inOut", yoyo:true, repeat:3, immediateRender:false}, 0.6);')
js.append('tl.to("#hook", {autoAlpha:0, y:-20, duration:0.25}, 2.9);')

# scene captions: whole line, smaller, light grey italic, fades in/out
for i, (a, b, txt) in enumerate(SC):
    html.append(f'<div class="scene" id="sc{i}">{txt}</div>')
    js.append(f'tl.fromTo("#sc{i}", {{autoAlpha:0, y:16}}, {{autoAlpha:1, y:0, duration:0.25, ease:"power2.out"}}, {T(a)});')
    js.append(f'tl.to("#sc{i}", {{autoAlpha:0, duration:0.2}}, {T(b - 0.2)});')
    srt.append((a, b, txt))

STROKE = "-webkit-text-stroke:12px #000; paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.6);"
CSS = f"""
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-bengali-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0964-0965,U+0980-09FE,U+200C-200D,U+2011,U+25CC; }}
@font-face {{ font-family:"Hind Siliguri"; src:url(fonts/hind-siliguri-latin-700-normal.woff2) format("woff2"); font-weight:700; font-display:block; unicode-range:U+0000-00FF,U+2000-206F; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; font-family:"Hind Siliguri", sans-serif; color:#fff; }}
#vid {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
.cap {{ position:absolute; left:60px; width:960px; bottom:300px; z-index:40; text-align:center; visibility:hidden; font-weight:700; font-size:70px; line-height:1.34; text-wrap:balance; }}
.scene {{ position:absolute; left:70px; width:940px; bottom:310px; z-index:39; text-align:center; visibility:hidden; font-weight:700; font-size:54px; line-height:1.35;
  color:#E5E7EB; font-style:italic; text-wrap:balance; {STROKE} }}
#hook {{ position:absolute; left:40px; width:1000px; top:230px; z-index:45; text-align:center; visibility:hidden; font-weight:700; }}
#hook span {{ display:block; font-size:104px; line-height:1.2; {STROKE} }}
#hook b {{ display:inline-block; color:{YEL}; font-size:120px; }}
.w {{ display:inline-block; color:#fff; visibility:hidden; {STROKE} transform-origin:50% 70%; }}
"""
out = f"""<!doctype html>
<html lang="bn" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>Child safety — subtitled</title><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920">
<video id="vid" class="clip" src="build/video.mp4" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="0" data-has-audio="true" playsinline></video>
{chr(10).join(html)}
</div>
<script src="media/gsap.min.js"></script>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.set({{}}, {{}}, {TOTAL:.3f});
window.__timelines["main"] = tl;
</script>
</body></html>
"""
(ROOT / "index.html").write_text(out, encoding="utf-8")
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "out/captions.srt").write_text("\n".join(f"{i + 1}\n{fmt(a)} --> {fmt(b)}\n{t}\n" for i, (a, b, t) in enumerate(sorted(srt))), encoding="utf-8")
print(f"{len(W)} words, {len(pages)} pages")
