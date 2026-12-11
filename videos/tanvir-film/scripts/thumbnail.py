#!/usr/bin/env python3
"""Thumbnails for the Tanvir film.

Grabs the sharpest clean frame of Tanvir's panic reaction (build/fit/s05.mp4,
no overlays), lays the hook text over it in HTML with the film's own fonts and
screenshots it with the pre-installed Playwright Chromium.

Outputs: out/thumbnail-9x16.jpg (1080x1920), out/thumbnail-4x5.jpg (1080x1350,
centre crop of the 9:16 render), out/thumbnail-16x9.jpg (1920x1080).
Text is script/client text only.
"""
import subprocess, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
TH = ROOT / "build/thumb"
OUT = ROOT / "out"
TH.mkdir(parents=True, exist_ok=True)

SRC = ROOT / "build/fit/s05.mp4"
CANDIDATES = [6.6, 6.9, 7.2, 7.5, 7.8, 8.1]

KICKER = "জাহাজের গ্র্যাবে সরিষা লিক"          # subs: "জাহাজের গ্র্যাবে তো প্রচুর সরিষা লিক করছে।"
HEAD_1 = "৫ লাখ টাকার"                         # subs: "পাঁচ লাখ টাকার সরিষা লস।"
HEAD_2 = "সরিষা লস!"
SLOGAN = "Zero Leakage · On Time · Any Time"


def sharpness(p):
    g = np.asarray(Image.open(p).convert("L"), dtype=np.float32)
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def pick_frame():
    best = None
    for t in CANDIDATES:
        p = TH / f"cand_{t:.1f}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(SRC),
                        "-frames:v", "1", str(p)], check=True)
        s = sharpness(p)
        print(f"  t={t:.1f}s sharpness={s:.1f}")
        if best is None or s > best[0]:
            best = (s, t, p)
    bg = TH / "bg.png"
    Image.open(best[2]).convert("RGB").save(bg)
    # soft blurred copy for the 16:9 side fill
    Image.open(bg).filter(ImageFilter.GaussianBlur(40)).save(TH / "bg_blur.png")
    print(f"  picked t={best[1]:.1f}s")
    return best[1]


FONTS = f"""
@font-face{{font-family:Hind;font-weight:700;src:url('{ROOT}/fonts/HindSiliguri-Bold.ttf')}}
@font-face{{font-family:Hind;font-weight:600;src:url('{ROOT}/fonts/HindSiliguri-SemiBold.ttf')}}
@font-face{{font-family:Inter;font-weight:800;src:url('{ROOT}/fonts/inter-latin-800-normal.woff2')}}
@font-face{{font-family:Inter;font-weight:600;src:url('{ROOT}/fonts/inter-latin-600-normal.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#141824;overflow:hidden}}
.kick{{display:inline-block;background:#FF3B1F;color:#fff;font:600 52px/1 Hind;
  padding:18px 30px 10px;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,.45)}}
.h{{font:700 1em/1.18 Hind;color:#fff;text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 40px rgba(0,0,0,.6)}}
.h .r{{display:inline-block;margin-top:.1em;line-height:1.08;padding:.06em .18em 0;color:#141824;background:#FFD23F;border-radius:.08em;text-shadow:none;
  box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.card{{background:#E6DACB;border-radius:24px;display:flex;flex-direction:column;align-items:center;
  box-shadow:0 14px 40px rgba(0,0,0,.5)}}
.card img{{display:block}}
.slog{{font:800 34px/1 Inter;color:#2B3F9E;letter-spacing:.02em}}
"""

HTML_916 = """<!doctype html><html><head><meta charset=utf-8><style>{fonts}
.stage{{position:relative;width:1080px;height:1920px}}
.bg{{position:absolute;left:-50px;top:-170px;width:1181px;height:2100px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:
  linear-gradient(180deg,rgba(20,24,36,.55) 0%,rgba(20,24,36,0) 16%,rgba(20,24,36,0) 44%,rgba(20,24,36,.82) 62%,rgba(20,24,36,.95) 100%)}}
.txt{{position:absolute;left:0;right:0;top:912px;text-align:center}}
.h{{font-size:138px;margin-top:14px}}
.card{{position:absolute;left:150px;width:780px;top:1396px;padding:24px 36px 20px}}
.card img{{width:540px}}
.slog{{margin-top:14px;font-size:31px}}
</style></head><body><div class=stage>
<img class=bg src="file://{bg}"><div class=shade></div>
<div class=txt><span class=kick>{kick}</span>
<div class=h>{h1}<br><span class=r>{h2}</span></div></div>
<div class=card><img src="file://{logo}"><div class=slog>{slog}</div></div>
</div></body></html>"""

HTML_169 = """<!doctype html><html><head><meta charset=utf-8><style>{fonts}
.stage{{position:relative;width:1920px;height:1080px;overflow:hidden}}
.blur{{position:absolute;inset:-40px;width:2000px;height:1160px;object-fit:cover;filter:brightness(.45)}}
.fg{{position:absolute;left:0;top:0;width:1000px;height:1080px;object-fit:cover;object-position:62% 30%;
  -webkit-mask-image:linear-gradient(90deg,#000 78%,transparent 100%)}}
.shade{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(20,24,36,0) 40%,rgba(20,24,36,.75) 60%)}}
.txt{{position:absolute;left:930px;right:60px;top:150px;text-align:left}}
.h{{font-size:150px;margin-top:28px}}
.card{{position:absolute;left:960px;top:800px;padding:26px 36px 22px;width:880px}}
.card img{{width:560px}}
.slog{{margin-top:16px;font-size:30px}}
</style></head><body><div class=stage>
<img class=blur src="file://{blur}"><img class=fg src="file://{bg}"><div class=shade></div>
<div class=txt><span class=kick>{kick}</span>
<div class=h>{h1}<br><span class=r>{h2}</span></div></div>
<div class=card><img src="file://{logo}"><div class=slog>{slog}</div></div>
</div></body></html>"""

SHOT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: 1 });
    await p.goto('file://' + j.html);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: j.png, clip: { x: 0, y: 0, width: j.w, height: j.h } });
    await p.close();
  }
  await b.close();
})();
"""


def main():
    pick_frame()
    kw = dict(fonts=FONTS, bg=TH / "bg.png", blur=TH / "bg_blur.png", logo=ROOT / "brand/logo_trim.png",
              kick=KICKER, h1=HEAD_1, h2=HEAD_2, slog=SLOGAN)
    jobs = []
    for name, tpl, w, h in [("9x16", HTML_916, 1080, 1920), ("16x9", HTML_169, 1920, 1080)]:
        hp = TH / f"thumb_{name}.html"
        hp.write_text(tpl.format(**kw), encoding="utf-8")
        jobs.append({"html": str(hp), "png": str(TH / f"thumb_{name}.png"), "w": w, "h": h})
    js = TH / "shot.cjs"
    js.write_text(SHOT_JS)
    subprocess.run(["node", str(js), json.dumps(jobs)], check=True)

    OUT.mkdir(exist_ok=True)
    im = Image.open(TH / "thumb_9x16.png").convert("RGB")
    im.save(OUT / "thumbnail-9x16.jpg", quality=92, subsampling=0)
    top = (1920 - 1350) // 2
    im.crop((0, top, 1080, top + 1350)).save(OUT / "thumbnail-4x5.jpg", quality=92, subsampling=0)
    Image.open(TH / "thumb_16x9.png").convert("RGB").save(OUT / "thumbnail-16x9.jpg", quality=92, subsampling=0)
    for n in ("9x16", "4x5", "16x9"):
        p = OUT / f"thumbnail-{n}.jpg"
        print(p.relative_to(ROOT), Image.open(p).size, f"{p.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
