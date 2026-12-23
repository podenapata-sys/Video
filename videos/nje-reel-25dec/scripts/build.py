#!/usr/bin/env python3
"""Generate index.html for NJE_Reel_25Dec (1080x1920, 30 fps, 23.0 s). Run from the project root."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
TOTAL = 23.0
DIS = 0.30          # cross-dissolve length
HALF = DIS / 2

# (id, file, cut_in, cut_out, motion, label, big line)
SCENES = [
    ("p01", "p01.jpg", 0.00, 2.85, "push", "SINCE 2008", None),
    ("p02", "p02.jpg", 2.85, 7.45, "pan_lr", "800+ SHIPS", None),
    ("p03", "p03.jpg", 7.45, 9.60, "push", "24/7 TECHNICAL TEAM", None),
    ("p04", "p04.jpg", 9.60, 12.20, "pan_rl", "14 AUTO REMOTE CONTROL GRABS", None),
    ("p05", "p05.jpg", 12.20, 16.00, "pan_lr", "TECHNICIAN INCLUDED", None),
    ("p06", "p06.jpg", 16.00, 20.50, "push", "BUY · RENT · SERVICE", None),
]
CAPS = [
    (0.00, 2.59, "Every ship we unload is a promise kept."),
    (3.14, 7.22, "Since 2008, our team has worked on more than 800 ships."),
    (7.72, 11.97, "Day or night, at sea or in the yard, they keep your cargo moving."),
    (12.44, 15.80, "And a technician comes with every grab, at no extra cost."),
    (16.25, 18.34, "Buy, rent or service a grab:"),
    (18.72, 20.50, "one call is all it takes."),
]
END_IN = 20.50
PAN = 200  # px each side


def f(x):
    return f"{x:.3f}"


photos, grads, labels, caps = [], [], [], []
tl = []
for i, (pid, fn, a, b, motion, label, line) in enumerate(SCENES):
    w0, h0 = Image.open(ROOT / "assets/raw" / fn).size
    s = max(W / w0, H / h0)                       # cover scale: fills the frame, no bars
    iw, ih = round(w0 * s), round(h0 * s)
    left, top = round((W - iw) / 2), round((H - ih) / 2)
    start = 0.0 if i == 0 else a - HALF
    end = (b + HALF) if i < len(SCENES) - 1 else b + HALF
    dur = end - start
    photos.append(
        f'<div id="{pid}" class="clip ph" data-start="{f(start)}" data-duration="{f(dur)}" data-track-index="{i}" style="z-index:{i+1}">'
        f'<img id="{pid}i" src="assets/raw/{fn}" width="{iw}" height="{ih}" style="left:{left}px;top:{top}px" alt="" />'
        + (f'<img id="{pid}b" src="assets/raw/{fn}" width="{iw}" height="{ih}" style="left:{left}px;top:{top}px;filter:blur(6px);'
           f'clip-path:inset({696/h0*100:.2f}% {(1-512/w0)*100:.2f}% {(1-738/h0)*100:.2f}% {440/w0*100:.2f}% round 6px)" alt="" />' if pid == "p02" else '')
        + f'<div class="grad"></div></div>')
    # dissolve in
    if i > 0:
        tl.append(f'tl.fromTo("#{pid}", {{opacity:0}}, {{opacity:1, duration:{DIS}, ease:"none", immediateRender:false}}, {f(a - HALF)});')
    else:
        tl.append(f'tl.set("#{pid}", {{opacity:1}}, 0);')
    SEL = ', #p02b' if pid == 'p02' else ''
    # motion over the clip's visible span
    if motion == "push":
        tl.append(f'tl.fromTo("#{pid}i{SEL}", {{scale:1}}, {{scale:1.10, duration:{f(dur)}, ease:"none", immediateRender:false}}, {f(start)});')
    elif motion == "pan_lr":   # view moves left -> right, so the image slides left
        tl.append(f'tl.fromTo("#{pid}i{SEL}", {{x:{PAN}}}, {{x:{-PAN}, duration:{f(dur)}, ease:"none", immediateRender:false}}, {f(start)});')
    else:                       # pan_rl
        tl.append(f'tl.fromTo("#{pid}i{SEL}", {{x:{-PAN}}}, {{x:{PAN}, duration:{f(dur)}, ease:"none", immediateRender:false}}, {f(start)});')
    # label + big line (one block per scene)
    inner = f'<span class="pill">{label}</span>'
    if line:
        inner += f'<div class="big">{line}</div>'
    labels.append(f'<div id="lab{i}" class="lab">{inner}</div>')
    t_in = a + 0.15
    t_out = b - 0.20 if i < len(SCENES) - 1 else b - 0.20
    tl.append(f'tl.fromTo("#lab{i}", {{autoAlpha:0, y:40}}, {{autoAlpha:1, y:0, duration:0.35, ease:"power2.out", immediateRender:false}}, {f(t_in)});')
    tl.append(f'tl.to("#lab{i}", {{autoAlpha:0, duration:0.2, ease:"power1.in"}}, {f(t_out)});')
    tl.append(f'tl.set("#lab{i}", {{autoAlpha:0}}, {f(t_out + 0.2)});')

for j, (a, b, txt) in enumerate(CAPS):
    caps.append(f'<div id="cap{j}" class="cap"><span>{txt}</span></div>')
    tl.append(f'tl.fromTo("#cap{j}", {{autoAlpha:0, y:10}}, {{autoAlpha:1, y:0, duration:0.15, ease:"power2.out", immediateRender:false}}, {f(a)});')
    tl.append(f'tl.to("#cap{j}", {{autoAlpha:0, duration:0.15, ease:"power1.in"}}, {f(b - 0.15)});')
    tl.append(f'tl.set("#cap{j}", {{autoAlpha:0}}, {f(b)});')

# end card
for k in range(1,6):
    tl.append(f'tl.set("#e{k}", {{autoAlpha:0}}, 0);')
tl.append(f'tl.fromTo("#end", {{opacity:0}}, {{opacity:1, duration:{DIS}, ease:"none", immediateRender:false}}, {f(END_IN - HALF)});')
for k, dly in enumerate([0.15, 0.40, 0.65, 0.90, 1.15]):
    tl.append(f'tl.fromTo("#e{k+1}", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.45, ease:"power3.out", immediateRender:false}}, {f(END_IN + dly)});')
tl.append(f'tl.set({{}}, {{}}, {f(TOTAL)});')

WA = ("M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z")

HTML = f'''<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>NJE Reel 25 Dec</title><style>
@font-face {{ font-family:"Anek Latin"; src:url(fonts/AnekLatin-var-latin.woff2) format("woff2"); font-weight:600 700; font-display:block; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0A1440; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#0A1440; font-family:"Anek Latin","Inter",sans-serif; color:#fff; }}
.ph {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; opacity:0; }}
.ph img {{ position:absolute; display:block; transform-origin:50% 50%; max-width:none; }}
.grad {{ position:absolute; left:0; bottom:0; width:1080px; height:768px; background:linear-gradient(to bottom, rgba(10,20,64,0) 0%, rgba(10,20,64,.6) 100%); }}
.lab {{ position:absolute; left:90px; width:900px; top:940px; z-index:40; visibility:hidden; opacity:0; text-align:left; }}
.pill {{ display:inline-block; background:#F5B400; color:#0A1440; font-weight:700; font-size:38px; line-height:1; letter-spacing:.05em; padding:15px 28px 13px; border-radius:44px; box-shadow:0 8px 22px rgba(10,20,64,.45); }}
.big {{ margin-top:18px; font-weight:700; font-size:70px; line-height:1.1; color:#fff; text-shadow:0 4px 18px rgba(10,20,64,.85), 0 0 3px rgba(10,20,64,.9); text-wrap:balance; }}
.cap {{ position:absolute; left:90px; width:900px; bottom:520px; z-index:41; text-align:center; visibility:hidden; opacity:0; }}
.cap span {{ display:inline-block; max-width:900px; background:rgba(10,20,64,.7); padding:18px 28px; border-radius:16px; font-weight:600; font-size:52px; line-height:1.22; color:#fff; text-wrap:balance; }}
#end {{ position:absolute; left:0; top:0; width:1080px; height:1920px; z-index:50; opacity:0; background:linear-gradient(180deg,#0A1440 0%,#1B2F8C 100%); }}
#stack {{ position:absolute; left:90px; width:900px; top:520px; display:flex; flex-direction:column; align-items:center; text-align:center; }}
#e1 img {{ display:block; width:260px; height:260px; border-radius:50%; box-shadow:0 12px 36px rgba(0,0,0,.35); }}
#e2 {{ margin-top:44px; font-weight:700; font-size:54px; line-height:1.1; color:#fff; white-space:nowrap; letter-spacing:.01em; }}
#e3 {{ margin-top:16px; font-weight:600; font-size:36px; line-height:1.2; color:#F5B400; }}
#e4 {{ margin-top:56px; display:inline-flex; align-items:center; gap:22px; border:4px solid #F5B400; border-radius:28px; padding:22px 38px 20px; background:rgba(10,20,64,.35); }}
#e4 svg {{ width:70px; height:70px; display:block; }}
#e4 span {{ font-weight:700; font-size:60px; line-height:1; color:#fff; white-space:nowrap; }}
#e5 {{ margin-top:44px; font-weight:600; font-size:30px; line-height:1.3; color:#C9D4FF; white-space:nowrap; }}
#hz {{ position:absolute; left:0; bottom:0; width:1080px; height:14px; z-index:90;
  background:repeating-linear-gradient(135deg,#F5B400 0,#F5B400 14px,#0A1440 14px,#0A1440 28px); }}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
{chr(10).join(photos)}
{chr(10).join(labels)}
{chr(10).join(caps)}
<div id="end" class="clip" data-start="{f(END_IN - HALF)}" data-duration="{f(TOTAL - END_IN + HALF)}" data-track-index="10"><div id="stack">
<div id="e1"><img src="brand/logo.png" alt="" /></div>
<div id="e2">NASIMA JAHANGIR ENTERPRISE</div>
<div id="e3">Auto Remote Control Grabs · Since 2008</div>
<div id="e4"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#25D366" d="{WA}"/></svg><span>+880 1834-507951</span></div>
<div id="e5">Office: Agrabad, Chattogram · Grab Yard: Fakirhat</div>
</div></div>
<div id="hz"></div>
<audio id="vo" src="assets/raw/vo.mp3" data-start="0" data-duration="20.544" data-track-index="30"></audio>
<audio id="mus" src="audio/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="31"></audio>
</div>
<script src="media/gsap.min.js"></script>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused:true }});
{chr(10).join(tl)}
window.__timelines["main"] = tl;
</script>
</body></html>
'''
(ROOT / "index.html").write_text(HTML, encoding="utf-8")
print("index.html written")
