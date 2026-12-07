#!/usr/bin/env python3
"""out/contact-sheet.jpg: one still per scene (midpoint) plus the final end card, from the final render."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "out/nirob-joddha-9x16.mp4")
tl = json.loads((ROOT / "build/timeline.json").read_text(encoding="utf-8"))
shots = [(s["id"], (s["cut"] + s["end"]) / 2 if s["id"] != "s13" else s["cut"] + 1.5) for s in tl["scenes"]]
shots.insert(0, ("hook", 1.2)); shots.append(("end", tl["total"] - 1.0))
tmp = ROOT / "build/contact"; tmp.mkdir(parents=True, exist_ok=True)
tw, th, cols = 270, 480, 8
rows = -(-len(shots) // cols)
sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * (th + 40) + 12), "#141824")
font = ImageFont.truetype(str(ROOT / "fonts/IBMPlexMono-Medium.ttf"), 20)
d = ImageDraw.Draw(sheet)
for i, (sid, t) in enumerate(shots):
    p = tmp / f"{sid}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", str(p)], check=True)
    im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 40)
    sheet.paste(im, (x, y))
    d.text((x, y + th + 6), f"{sid}  {t:5.2f}s", fill="#E6DACB", font=font)
sheet.save(ROOT / "out/contact-sheet.jpg", quality=88)
print("out/contact-sheet.jpg", sheet.size)
