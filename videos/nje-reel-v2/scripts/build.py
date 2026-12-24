#!/usr/bin/env python3
"""NJE Reel v2: prep fitted clips (never above native pixels), lay out cards, write index.html. Run from project root."""
import json, subprocess, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/raw/clips"
FIT = ROOT / "assets/fit"
FIT.mkdir(exist_ok=True)
W, H, FPS, TOTAL = 1080, 1920, 30, 26.0
ZX, ZW = 90, 900                  # media / text column
LABEL_Y = 290
CARD_Y0, CARD_Y1 = 380, 1330       # card zone (950 px)
CAP_BOTTOM = 400                   # caption box bottom edge = 400 px from canvas bottom (y 1520 <= 1540)
GAP = 14
XF = 0.30                          # scene cross-fade

CUTS = [0.0, 2.85, 7.50, 14.65, 18.50, 23.25]
words = json.load(open(ROOT / "build/words_refined.json"))

# ---------------------------------------------------------------- media helpers
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().split(",")
    return int(r[0]), int(r[1])

def clipfile(prefix):
    m = sorted(RAW.glob(prefix + "*"))
    assert len(m) == 1, (prefix, m)
    return m[0]

def even(x):
    return int(round(x / 2.0)) * 2

def prep_video(src, dw, dh, need, key, trim=None):
    """Scale DOWN to dw x dh, 30 fps, hold last frame to `need` seconds."""
    out = FIT / f"{key}.mp4"
    meta = FIT / f"{key}.json"
    sig = [dw, dh, round(need, 3), trim]
    if out.exists() and meta.exists() and json.load(open(meta)) == sig:
        return out
    vf = f"scale={dw}:{dh}:flags=lanczos,fps={FPS},tpad=stop_mode=clone:stop_duration={need + 2:.2f},trim=duration={need:.3f},setpts=PTS-STARTPTS,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-t", str(trim)] if trim else []), "-i", str(src), "-vf", vf, "-an", "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-r", str(FPS), str(out)], check=True)
    json.dump(sig, open(meta, "w"))
    return out

def fit(w, h, bw, bh):
    s = min(bw / w, bh / h, 1.0)               # scale DOWN only
    return even(w * s), even(h * s), s

def native_ok(dw, dh, nw, nh, zoom=1.0):
    assert dw * zoom <= nw + 1 and dh * zoom <= nh + 1, ("upscaled!", dw, dh, nw, nh, zoom)

# ---------------------------------------------------------------- justified gallery layout (montage)
def partition(ar, r):
    n = len(ar); pre = [0]
    for a in ar: pre.append(pre[-1] + a)
    INF = 1e9
    dp = [[INF] * (n + 1) for _ in range(r + 1)]; cut = [[0] * (n + 1) for _ in range(r + 1)]
    dp[0][0] = 0
    for k in range(1, r + 1):
        for i in range(k, n + 1):
            for j in range(k - 1, i):
                v = max(dp[k - 1][j], pre[i] - pre[j])
                if v < dp[k][i]: dp[k][i] = v; cut[k][i] = j
    rows = []; i = n
    for k in range(r, 0, -1):
        j = cut[k][i]; rows.append(list(range(j, i))); i = j
    return rows[::-1]

def gallery(items, bw=ZW, bh=CARD_Y1 - CARD_Y0, gap=GAP):
    """items: [(nw, nh)] -> [(x, y, dw, dh)] inside bw x bh; aspect kept, never above native."""
    n = len(items); ar = [w / h for w, h in items]; best = None
    for r in range(1, min(n, 7) + 1):
        rows = partition(ar, r)
        if any(len(x) == 0 for x in rows): continue
        rh = []
        for row in rows:
            avail = bw - gap * (len(row) - 1)
            h = min(avail / sum(ar[i] for i in row), min(items[i][1] for i in row))
            rh.append(h)
        s = min(1.0, (bh - gap * (r - 1)) / sum(rh))
        area = sum((rh[ri] * s) ** 2 * ar[i] for ri, row in enumerate(rows) for i in row)
        if best is None or area > best[0]: best = (area, rows, rh, s)
    _, rows, rh, s = best
    tot = sum(h * s for h in rh) + gap * (len(rows) - 1)
    y = (bh - tot) / 2; out = [None] * n
    for ri, row in enumerate(rows):
        h = rh[ri] * s; widths = [h * ar[i] for i in row]
        x = (bw - sum(widths) - gap * (len(row) - 1)) / 2
        for k, i in enumerate(row):
            out[i] = (x, y, widths[k], h); x += widths[k] + gap
        y += h + gap
    return out

# ---------------------------------------------------------------- captions (sheet wording, Whisper word times)
CAPS = [  # text, first-word index, sheet start, sheet end
    ("Every ship we unload is a promise kept.", 0, 0.00, 2.64),
    ("Since 2008, our team has unloaded more than 800 ships.", 8, 3.06, 7.31),
    ("Day or night, at the jetty or out at sea, our team keeps unloading,", 18, 7.72, 12.35),
    ("so your ship never sits idle.", 32, 12.68, 14.45),
    ("A technician comes with every grab, at no extra cost.", 38, 14.90, 18.30),
    ("Buy, rent or service a grab:", 48, 18.71, 20.89),
    ("one call is all it takes.", 54, 21.31, 23.25),
]
assert sum(len(c[0].split()) for c in CAPS) == len(words) == 60, (sum(len(c[0].split()) for c in CAPS), len(words))
wt = [dict(w) for w in words]
for i in range(1, len(wt)):                      # keep order sane
    if wt[i]["s"] < wt[i - 1]["s"] + 0.08: wt[i]["s"] = round(wt[i - 1]["s"] + 0.12, 3)
for c in CAPS:                                   # first word never before the sheet line start
    wt[c[1]]["s"] = max(wt[c[1]]["s"], c[2])
    if c[1] + 1 < len(wt) and wt[c[1] + 1]["s"] < wt[c[1]]["s"] + 0.08: wt[c[1] + 1]["s"] = round(wt[c[1]]["s"] + 0.12, 3)
def idx(word, nth=0):
    hits = [i for i, w in enumerate(wt) if re.sub(r"\W", "", w["w"]).lower() == word]
    return hits[nth]
T_2008 = wt[idx("2008")]["s"]; T_800 = wt[idx("800")]["s"]
T_NO = wt[idx("no")]["s"]; T_COST_E = wt[idx("cost")]["e"]
T_BUY, T_RENT, T_SERVICE = wt[idx("buy")]["s"], wt[idx("rent")]["s"], wt[idx("service")]["s"]
print("key times", T_2008, T_800, T_NO, T_BUY, T_RENT, T_SERVICE)

html_parts, tl = [], []
def f(x): return f"{x:.3f}"

# ---------------------------------------------------------------- scenes
scenes = []   # html strings per scene container
need_end = lambda i: CUTS[i + 1] + XF + 0.05

# S1 ---------------------------------------------------------------
src = clipfile("S1 - grab"); nw, nh = probe(src)
dw, dh, s = fit(nw, nh, ZW, CARD_Y1 - CARD_Y0)
ZOOM = 1.04
vw, vh = even(dw * ZOOM), even(dh * ZOOM)         # file pixels = card at full 104% zoom (still <= native)
native_ok(vw, vh, nw, nh)
v = prep_video(src, vw, vh, need_end(0) + 0.1, "s1")
cx = ZX + (ZW - dw) / 2; cy = CARD_Y0 + ((CARD_Y1 - CARD_Y0) - dh) / 2
scenes.append(f'<div id="sc1" class="scene"><div id="c1" class="card" style="left:{cx:.1f}px;top:{cy:.1f}px;width:{dw}px;height:{dh}px">'
              f'<video id="v1" class="clip" src="assets/fit/s1.mp4" muted playsinline data-start="0" data-duration="{f(need_end(0)+0.1)}" data-track-index="1" style="width:{dw}px;height:{dh}px"></video></div></div>')
tl.append(f'tl.fromTo("#c1", {{scale:1}}, {{scale:{ZOOM}, duration:{f(CUTS[1]+XF)}, ease:"none", immediateRender:false, transformOrigin:"50% 50%"}}, 0);')

# S2 montage -------------------------------------------------------
TRIM = {"M05": 1.3}   # M05: grain starts streaming from the grab in the second half -> show only the first 1.3 s, then hold the frame
MON = [("M%02d" % i) for i in range(1, 21)]
steps_n = [1, 2, 4, 6, 9, 12, 16, 20]
T0 = 2.95
step_t = [round(T0 + i * ((T_800 - T0) / 7), 3) for i in range(8)]       # last step lands on the word "800"
mfiles = [clipfile(m + " ") for m in MON]
nat = [probe(p) for p in mfiles]
layouts = {n: gallery(nat[:n]) for n in steps_n}
first_step = {}
for k, n in enumerate(steps_n):
    for i in range(n): first_step.setdefault(i, k)
tiles_html = []; mtl = []
S2_END = CUTS[2]
for i, p in enumerate(mfiles):
    k0 = first_step[i]
    big = max((layouts[steps_n[k]][i] for k in range(k0, len(steps_n))), key=lambda r: r[2])   # largest size this tile ever has
    bwi, bhi = even(big[2]), even(big[3])
    nwi, nhi = nat[i]
    native_ok(bwi, bhi, nwi, nhi)
    tid = f"t{i+1:02d}"; t_pop = step_t[k0]
    if p.suffix == ".mp4":
        need = S2_END + XF + 0.05 - t_pop
        prep_video(p, bwi, bhi, need, tid, trim=TRIM.get(MON[i]))
        inner = (f'<video id="v{tid}" class="clip" src="assets/fit/{tid}.mp4" muted playsinline data-start="{f(t_pop)}" data-duration="{f(need)}" '
                 f'data-track-index="{10+i}" style="width:{bwi}px;height:{bhi}px"></video>')
    else:
        jp = FIT / f"{tid}.jpg"
        if not jp.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", f"scale={bwi}:{bhi}:flags=lanczos", "-q:v", "2", str(jp)], check=True)
        inner = f'<img src="assets/fit/{tid}.jpg" width="{bwi}" height="{bhi}" alt="" />'
    tiles_html.append(f'<div id="{tid}" class="tile" style="width:{bwi}px;height:{bhi}px">{inner}</div>')
    for k in range(k0, len(steps_n)):
        x, y, dwk, dhk = layouts[steps_n[k]][i]; sc = dwk / bwi
        assert sc <= 1.01, ("tile grows", tid, sc); sc = min(sc, 1.0)
        rad = 28 / sc
        if k == k0:
            mtl.append(f'tl.fromTo("#{tid}", {{x:{x:.1f}+{dwk/2:.1f}*0.35, y:{y:.1f}+{dhk/2:.1f}*0.35, scale:{sc*0.65:.4f}, opacity:0, borderRadius:{rad:.1f}}}, '
                       f'{{x:{x:.1f}, y:{y:.1f}, scale:{sc:.4f}, opacity:1, borderRadius:{rad:.1f}, duration:0.34, ease:"back.out(1.6)", immediateRender:false}}, {f(step_t[k])});')
        else:
            mtl.append(f'tl.to("#{tid}", {{x:{x:.1f}, y:{y:.1f}, scale:{sc:.4f}, borderRadius:{rad:.1f}, duration:0.30, ease:"power2.inOut"}}, {f(step_t[k])});')
tl_init_tiles = "".join(f'tl.set("#t{i+1:02d}", {{opacity:0, x:0, y:0, scale:0.1}}, 0);' for i in range(20))
cx_mid = ZX + ZW / 2; cy_mid = CARD_Y0 + (CARD_Y1 - CARD_Y0) / 2
scenes.append(f'<div id="sc2" class="scene"><div id="gal" style="position:absolute;left:{ZX}px;top:{CARD_Y0}px;width:{ZW}px;height:{CARD_Y1-CARD_Y0}px">{"".join(tiles_html)}</div>'
              f'<div id="cnt" style="left:{cx_mid-250:.0f}px;top:{cy_mid-110:.0f}px"><span id="cnum">0</span><span id="cplus">+</span></div></div>')
tl.append(tl_init_tiles); tl += mtl
tl.append(f'tl.fromTo("#cnt", {{autoAlpha:0, scale:0.85}}, {{autoAlpha:1, scale:1, duration:0.35, ease:"back.out(1.5)", immediateRender:false}}, {f(T0)});')
tl.append(f'(function(){{var o={{v:0}}; tl.to(o, {{v:800, duration:{f(T_800 - T0)}, ease:"power1.in", onUpdate:function(){{document.getElementById("cnum").textContent=Math.round(o.v);}}, immediateRender:false}}, {f(T0)});}})();')
tl.append(f'tl.set("#cplus", {{opacity:0}}, 0); tl.set("#cplus", {{opacity:1}}, {f(T_800)});')
tl.append(f'tl.fromTo("#cnt", {{scale:1}}, {{scale:1.12, duration:0.14, ease:"power2.out", immediateRender:false}}, {f(T_800)});')
tl.append(f'tl.to("#cnt", {{scale:1, duration:0.2, ease:"power2.inOut"}}, {f(T_800+0.14)});')
tl.append(f'tl.to("#cnt", {{autoAlpha:0, duration:0.3, ease:"power1.in"}}, {f(S2_END-0.45)});')

# S3 split -------------------------------------------------------
dayp, nightp = clipfile("S3 top"), clipfile("S3 bottom")
(dnw, dnh), (nnw, nnh) = probe(dayp), probe(nightp)
hh = ((CARD_Y1 - CARD_Y0) - 24) / 2                 # two cards, 24 px gap
ddw, ddh, _ = fit(dnw, dnh, ZW, hh); ndw, ndh, _ = fit(nnw, nnh, ZW, hh)
native_ok(ddw, ddh, dnw, dnh); native_ok(ndw, ndh, nnw, nnh)
need3 = CUTS[3] - CUTS[2] + XF + 0.05
prep_video(dayp, ddw, ddh, need3, "s3d"); prep_video(nightp, ndw, ndh, need3, "s3n")
dx = ZX + (ZW - ddw) / 2; dy = CARD_Y0
nx = ZX + (ZW - ndw) / 2; ny = CARD_Y0 + hh + 24
scenes.append(f'<div id="sc3" class="scene">'
              f'<div id="c3d" class="card" style="left:{dx:.1f}px;top:{dy}px;width:{ddw}px;height:{ddh}px"><video id="v3d" class="clip" src="assets/fit/s3d.mp4" muted playsinline data-start="{f(CUTS[2])}" data-duration="{f(need3)}" data-track-index="2" style="width:{ddw}px;height:{ddh}px"></video></div>'
              f'<div id="c3n" class="card" style="left:{nx:.1f}px;top:{ny:.1f}px;width:{ndw}px;height:{ndh}px"><video id="v3n" class="clip" src="assets/fit/s3n.mp4" muted playsinline data-start="{f(CUTS[2])}" data-duration="{f(need3)}" data-track-index="3" style="width:{ndw}px;height:{ndh}px"></video></div>'
              f'<div id="tagd" class="tag" style="left:{dx+ddw+26:.0f}px;top:{dy+ddh/2-34:.0f}px"></div>'
              f'<div id="tagn" class="tag" style="left:{nx+ndw+26:.0f}px;top:{ny+ndh/2-34:.0f}px"></div></div>')
def typeon(tid, text, t0, per=0.09):
    out = [f'tl.set("#{tid}", {{opacity:1}}, {f(t0)});']
    for k in range(1, len(text) + 1):
        out.append(f'tl.set("#{tid}", {{textContent:{json.dumps(text[:k])}}}, {f(t0 + (k - 1) * per)});')
    return out
tl.append(f'tl.fromTo("#c3d", {{scale:0.92, opacity:0, y:-30}}, {{scale:1, opacity:1, y:0, duration:0.4, ease:"power3.out", immediateRender:false}}, {f(CUTS[2]+0.2)});')
tl.append(f'tl.fromTo("#c3n", {{scale:0.92, opacity:0, y:30}}, {{scale:1, opacity:1, y:0, duration:0.4, ease:"power3.out", immediateRender:false}}, {f(CUTS[2]+0.75)});')
tl.append(f'tl.set("#c3d", {{opacity:0}}, 0); tl.set("#c3n", {{opacity:0}}, 0); tl.set("#tagd", {{opacity:0}}, 0); tl.set("#tagn", {{opacity:0}}, 0);')
tl += typeon("tagd", "DAY", CUTS[2] + 0.35) + typeon("tagn", "NIGHT", CUTS[2] + 0.9)

# S4 technician --------------------------------------------------
s4 = clipfile("S4 - Suruj"); n4w, n4h = probe(s4)
S4_Y0 = 450
d4w, d4h, _ = fit(n4w, n4h, ZW, CARD_Y1 - S4_Y0); native_ok(d4w, d4h, n4w, n4h)
need4 = CUTS[4] - CUTS[3] + XF + 0.05
prep_video(s4, d4w, d4h, need4, "s4")                           # clip is 0.08 s short: last frame is held
x4 = ZX + (ZW - d4w) / 2
scenes.append(f'<div id="sc4" class="scene"><div id="c4" class="card" style="left:{x4:.1f}px;top:{S4_Y0 + ((CARD_Y1-S4_Y0)-d4h)/2:.1f}px;width:{d4w}px;height:{d4h}px">'
              f'<video id="v4" class="clip" src="assets/fit/s4.mp4" muted playsinline data-start="{f(CUTS[3])}" data-duration="{f(need4)}" data-track-index="4" style="width:{d4w}px;height:{d4h}px"></video></div></div>')

# S5 call to action ----------------------------------------------
s5 = clipfile("S5 - grab"); n5w, n5h = probe(s5)
d5w, d5h, _ = fit(n5w, n5h, ZW, CARD_Y1 - CARD_Y0); native_ok(d5w, d5h, n5w, n5h)
need5 = CUTS[5] - CUTS[4] + XF + 0.05
prep_video(s5, d5w, d5h, need5, "s5")
x5 = ZX + (ZW - d5w) / 2
scenes.append(f'<div id="sc5" class="scene"><div id="c5" class="card" style="left:{x5:.1f}px;top:{CARD_Y0 + ((CARD_Y1-CARD_Y0)-d5h)/2:.1f}px;width:{d5w}px;height:{d5h}px">'
              f'<video id="v5" class="clip" src="assets/fit/s5.mp4" muted playsinline data-start="{f(CUTS[4])}" data-duration="{f(need5)}" data-track-index="5" style="width:{d5w}px;height:{d5h}px"></video></div></div>')

# scene cross-fades (new scene fades in over the old one)
for i in range(2, 6):
    tl.append(f'tl.set("#sc{i}", {{opacity:0}}, 0); tl.to("#sc{i}", {{opacity:1, duration:{XF}, ease:"none"}}, {f(CUTS[i-1])});')
for i in range(1, 5):
    tl.append(f'tl.set("#sc{i}", {{opacity:0}}, {f(CUTS[i] + XF)});')

# ---------------------------------------------------------------- labels
LABELS = [
    ('SINCE 2008', None),
    ('800+ SHIPS UNLOADED', None),
    ('24/7 · JETTY OR OUTER ANCHORAGE', None),
    ('TECHNICIAN INCLUDED', 'NO EXTRA COST'),
    ('<span id="lb1">BUY</span> · <span id="lb2">RENT</span> · <span id="lb3">SERVICE</span>', None),
]
lab_html = []
for i, (txt, sub) in enumerate(LABELS):
    extra = f'<div class="nxc" id="nxc"><span>{sub}</span><i id="ul"></i></div>' if sub else ''
    lab_html.append(f'<div id="lab{i+1}" class="lab"><div class="pill">{txt}</div>{extra}</div>')
    a, b = CUTS[i] + 0.1, CUTS[i + 1] - 0.5
    tl.append(f'tl.set("#lab{i+1}", {{autoAlpha:0}}, 0);')
    tl.append(f'tl.fromTo("#lab{i+1} .pill", {{x:-1300}}, {{x:0, duration:0.35, ease:"back.out(1.7)", immediateRender:false}}, {f(a)});')
    tl.append(f'tl.set("#lab{i+1}", {{autoAlpha:1}}, {f(a)});')
    tl.append(f'tl.to("#lab{i+1} .pill", {{x:-1300, duration:0.30, ease:"power2.in"}}, {f(b)});')
    tl.append(f'tl.set("#lab{i+1}", {{autoAlpha:0}}, {f(b + 0.30)});')
# S4: second line + yellow underline drawn on the words "no extra cost"
tl.append(f'tl.fromTo("#nxc", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.35, ease:"power2.out", immediateRender:false}}, {f(CUTS[3]+0.45)});')
tl.append(f'tl.fromTo("#ul", {{scaleX:0}}, {{scaleX:1, duration:{f(max(0.45, min(0.7, T_COST_E - T_NO)))}, ease:"power2.out", immediateRender:false}}, {f(T_NO)});')
tl.append(f'tl.set("#nxc", {{opacity:0}}, {f(CUTS[4]-0.5)});')
# S5: BUY / RENT / SERVICE one word at a time, each on its spoken word
for k, tt in enumerate([T_BUY, T_RENT, T_SERVICE], 1):
    tl.append(f'tl.set("#lb{k}", {{opacity:0, y:14}}, 0); tl.to("#lb{k}", {{opacity:1, y:0, duration:0.2, ease:"power2.out"}}, {f(tt)});')

# ---------------------------------------------------------------- captions
cap_html = []
for ci, (text, i0, ls, le) in enumerate(CAPS):
    toks = text.split(); n = len(toks)
    spans = "".join(f'<span class="w" id="w{ci}_{k}">{t}</span> ' for k, t in enumerate(toks))
    cap_html.append(f'<div id="cap{ci}" class="cap"><div class="pillc">{spans}</div></div>')
    first = wt[i0]["s"]
    p_in = max(0.0, first - 0.12)
    tl.append(f'tl.set("#cap{ci}", {{autoAlpha:0}}, 0);')
    tl.append(f'tl.fromTo("#cap{ci}", {{autoAlpha:0, y:12}}, {{autoAlpha:1, y:0, duration:0.2, ease:"power2.out", immediateRender:false}}, {f(p_in)});' if p_in > 0 else f'tl.set("#cap{ci}", {{autoAlpha:1}}, 0);')
    tl.append(f'tl.to("#cap{ci}", {{autoAlpha:0, duration:0.15, ease:"power1.in"}}, {f(le)});')
    tl.append(f'tl.set("#cap{ci}", {{autoAlpha:0}}, {f(le+0.15)});')
    for k in range(n):
        w = wt[i0 + k]; nxt = wt[i0 + k + 1]["s"] if k + 1 < n else None
        s_ = w["s"]; e_ = w["e"]
        white_at = (nxt if (nxt is not None and nxt - e_ < 0.15) else e_) if nxt is not None else e_
        white_at = max(white_at, s_ + 0.12)
        wid = f"#w{ci}_{k}"
        tl.append(f'tl.set("{wid}", {{opacity:0, y:20, color:"#F5B400"}}, 0);')
        tl.append(f'tl.to("{wid}", {{opacity:1, y:0, duration:0.18, ease:"power2.out"}}, {f(s_)});')
        tl.append(f'tl.set("{wid}", {{color:"#FFFFFF"}}, {f(white_at)});')
        if re.sub(r"\W", "", toks[k]) == "2008":     # count-up + scale-pop on the word "2008"
            tl.append(f'(function(){{var o={{v:1998}}; var el=document.getElementById("w{ci}_{k}"); tl.fromTo(o, {{v:1998}}, {{v:2008, duration:0.32, ease:"power2.out", immediateRender:false, onUpdate:function(){{el.textContent=Math.round(o.v)+",";}}}}, {f(s_)});}})();')
            tl.append(f'tl.fromTo("{wid}", {{scale:1}}, {{scale:1.12, duration:0.16, ease:"power2.out", immediateRender:false}}, {f(s_)}); tl.to("{wid}", {{scale:1, duration:0.2, ease:"power2.inOut"}}, {f(s_+0.16)});')
        if re.sub(r"\W", "", toks[k]) == "800":
            tl.append(f'tl.fromTo("{wid}", {{scale:1}}, {{scale:1.12, duration:0.16, ease:"power2.out", immediateRender:false}}, {f(s_)}); tl.to("{wid}", {{scale:1, duration:0.2, ease:"power2.inOut"}}, {f(s_+0.16)});')

# ---------------------------------------------------------------- end card
T = CUTS[5]
WA = ("M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z")
end_html = (f'<div id="end"><div id="stack">'
            f'<div id="e1"><img src="brand/logo.png" width="240" height="235" alt="" /></div>'
            f'<div id="e2">NASIMA JAHANGIR ENTERPRISE</div>'
            f'<div id="e3">Auto Remote Control Grabs · Since 2008</div>'
            f'<div id="e4"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#25D366" d="{WA}"/></svg><span>+880 1834-507951</span></div>'
            f'<div id="e5">Office: 109 National House, Agrabad, Chattogram 4100</div>'
            f'<div id="e6">Grab Yard: Fakirhat, near Sagarika Cinema Hall, Chattogram</div></div></div>')
tl.append(f'tl.set("#end", {{autoAlpha:0}}, 0); tl.to("#end", {{autoAlpha:1, duration:0.3, ease:"none"}}, {f(T)});')
tl.append(f'tl.set("#logo", {{opacity:1}}, 0); tl.to("#logo", {{opacity:0, duration:0.3}}, {f(T)});')
tl.append(f'tl.fromTo("#e1", {{autoAlpha:0, scale:0.9}}, {{autoAlpha:1, scale:1, duration:0.6, ease:"power3.out", immediateRender:false}}, {f(T+0.1)});')
for k, dl in enumerate([0.55, 0.67, 0.79, 0.91, 1.03], 2):
    tl.append(f'tl.fromTo("#e{k}", {{autoAlpha:0, y:26}}, {{autoAlpha:1, y:0, duration:0.45, ease:"power3.out", immediateRender:false}}, {f(T+dl)});')
for k in range(1, 7):
    tl.append(f'tl.set("#e{k}", {{autoAlpha:0}}, 0);')
tl.append(f'tl.set({{}}, {{}}, {f(TOTAL)});')

CSS = '''
@font-face { font-family:"Anek Latin"; src:url(fonts/AnekLatin-var-latin.woff2) format("woff2"); font-weight:600 700; font-display:block; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#1E3A8C; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Anek Latin","Inter",sans-serif; color:#fff;
  background:radial-gradient(ellipse 85% 48% at 50% 36%, #4A6BD0 0%, #2F52B8 38%, #1E3A8C 78%); }
.scene { position:absolute; left:0; top:0; width:1080px; height:1920px; }
.card, .tile { position:absolute; overflow:hidden; border-radius:28px; box-shadow:0 18px 44px rgba(6,14,50,.45), 0 4px 12px rgba(6,14,50,.3); background:#0A1440; }
.tile { left:0; top:0; transform-origin:0 0; }
.card video, .tile video, .tile img { display:block; }
#logo { position:absolute; left:50%; top:140px; width:130px; height:127px; margin-left:-65px; z-index:90; border-radius:50%; overflow:hidden; box-shadow:0 6px 20px rgba(6,14,50,.4); }
#logo img { display:block; width:130px; height:127px; }
#hz { position:absolute; left:0; bottom:0; width:1080px; height:14px; z-index:95; background:repeating-linear-gradient(135deg,#F5B400 0,#F5B400 14px,#0A1440 14px,#0A1440 28px); }
.lab { position:absolute; left:90px; width:900px; top:290px; z-index:50; text-align:center; visibility:hidden; overflow:hidden; padding:4px 0 8px; }
.pill { display:inline-block; background:#F5B400; color:#0A1440; font-weight:700; font-size:34px; line-height:1; letter-spacing:.05em; padding:15px 30px 13px; border-radius:44px; box-shadow:0 8px 22px rgba(6,14,50,.4); white-space:nowrap; }
.nxc { display:block; width:fit-content; margin:12px auto 0; font-weight:700; font-size:46px; line-height:1; color:#fff; text-shadow:0 3px 14px rgba(6,14,50,.6); }
.nxc span { display:inline-block; }
#ul { display:block; height:7px; width:100%; margin-top:6px; background:#F5B400; border-radius:4px; transform-origin:0 50%; transform:scaleX(0); }
#cnt { position:absolute; width:500px; z-index:40; text-align:center; visibility:hidden; font-weight:700; font-size:190px; line-height:1; color:#fff; background:rgba(10,20,64,.55); border-radius:36px; padding:14px 0 6px; text-shadow:0 4px 18px rgba(6,14,50,.6); font-variant-numeric:tabular-nums; }
.tag { position:absolute; z-index:45; font-weight:700; font-size:52px; line-height:1; color:#F5B400; letter-spacing:.06em; opacity:0; white-space:nowrap; text-shadow:0 3px 12px rgba(6,14,50,.5); }
.cap { position:absolute; left:90px; width:900px; bottom:400px; z-index:60; text-align:center; visibility:hidden; }
.pillc { display:inline-block; max-width:900px; background:rgba(10,20,64,.8); padding:16px 30px 14px; border-radius:22px; font-weight:700; font-size:54px; line-height:1.2; color:#fff; text-wrap:balance; }
.w { display:inline-block; }
#end { position:absolute; left:0; top:0; width:1080px; height:1920px; z-index:80; visibility:hidden; background:radial-gradient(ellipse 90% 50% at 50% 40%, #3A5CC4 0%, #1E3A8C 70%); }
#stack { position:absolute; left:90px; width:900px; top:430px; display:flex; flex-direction:column; align-items:center; text-align:center; }
#e1 img { display:block; width:240px; height:235px; border-radius:50%; box-shadow:0 14px 40px rgba(6,14,50,.45); }
#e2 { margin-top:46px; font-weight:700; font-size:54px; line-height:1.1; white-space:nowrap; }
#e3 { margin-top:16px; font-weight:600; font-size:36px; line-height:1.2; color:#F5B400; }
#e4 { margin-top:56px; display:inline-flex; align-items:center; gap:22px; border:4px solid #F5B400; border-radius:28px; padding:22px 38px 20px; background:rgba(10,20,64,.4); }
#e4 svg { width:70px; height:70px; display:block; }
#e4 span { font-weight:700; font-size:60px; line-height:1; white-space:nowrap; }
#e5 { margin-top:48px; font-weight:600; font-size:30px; line-height:1.3; color:#C9D4FF; }
#e6 { margin-top:10px; font-weight:600; font-size:30px; line-height:1.3; color:#C9D4FF; max-width:900px; }
'''
HTML = f'''<!doctype html>
<html lang="en" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<title>NJE Reel v2</title><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="{FPS}">
{"".join(scenes)}
{"".join(lab_html)}
{"".join(cap_html)}
{end_html}
<div id="logo"><img src="brand/logo.png" width="130" height="127" alt="" /></div>
<div id="hz"></div>
<audio id="mix" src="build/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="40"></audio>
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
json.dump({"step_t": step_t, "T_800": T_800, "T_2008": T_2008, "words": wt}, open(ROOT / "build/timeline.json", "w"), indent=1)
print("index.html written")
