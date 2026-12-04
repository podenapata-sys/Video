#!/usr/bin/env python3
"""Re-time the scene pack's 46 s GSAP proposal to the 56.8 s Huzaifa VO without touching its animation:
copies 06-source to build/src and replaces __seek with a piecewise-linear map (video time -> original time) whose anchors put
each original line start on the matching VO phrase (build/phrases.json). Also writes build/src/music.js stretched to the new length."""
import json, re, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"
LEAD, TAIL = 0.15, 1.6
ph = json.loads((B / "phrases.json").read_text(encoding="utf-8"))
vo_end = ph[-1]["end"]
# original line start (voiceover-script.md) -> index of the VO phrase that opens that line
LINES = [(4.9, 2), (10.4, 5), (15.7, 8), (18.95, 9), (22.2, 11), (25.45, 12), (29.4, 14), (35.2, 17), (40.5, 20)]
anchors = [(0.0, 0.0)] + [(round(ph[i]["start"] - LEAD, 3), o) for o, i in LINES] + [(round(vo_end + TAIL, 3), 46.0)]
DUR = anchors[-1][0]
src = B / "src"
if src.exists():
    shutil.rmtree(src)
shutil.copytree(ROOT / "assets/scene-pack/06-source", src)
html = (src / "proposal.html").read_text(encoding="utf-8")
html = html.replace("window.__duration = 46;", f"window.__duration = {DUR};")
seek = ("const __A = " + json.dumps(anchors) + ";\n"
        "window.__map = t => { for (let i = 1; i < __A.length; i++) { const [v0, o0] = __A[i - 1], [v1, o1] = __A[i];"
        " if (t <= v1) return o0 + (Math.max(t, v0) - v0) * (o1 - o0) / (v1 - v0); } return 46; };\n"
        "window.__seek = t => { tl.seek(window.__map(t), false); };")
html, n = re.subn(r"window\.__seek = t => \{ tl\.seek\(t, false\); \};", lambda m: seek, html)
assert n == 1
(src / "proposal.html").write_text(html, encoding="utf-8")
mus = (src / "music.js").read_text()
(src / "music.js").write_text(mus.replace("DUR = 46", f"DUR = {DUR}"))
(B / "timeline.json").write_text(json.dumps({"total": DUR, "anchors": anchors, "lines": ph}, ensure_ascii=False, indent=1), encoding="utf-8")
for v, o in anchors:
    print(f"video {v:6.2f}s -> original {o:5.2f}s")
print("duration", DUR)
