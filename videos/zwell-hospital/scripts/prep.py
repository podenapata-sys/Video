#!/usr/bin/env python3
"""Crop the 8K renders to 9:16 (1215x2160, JPG q90) in build/img/, cropped around each shot's crop centre, plus a project-drone clip
from the corporate intro and the hospital logo."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D, O = ROOT / "assets/drive", ROOT / "build/img"
O.mkdir(parents=True, exist_ok=True)
# name -> (source, crop centre x 0..1)
SHOTS = {"r16": ("r16.jpg", .30), "r12": ("r12.jpg", .30), "r20": ("r20.jpg", .40), "r14": ("r14.jpg", .26), "r15": ("r15.jpg", .42),
         "r17": ("r17.jpg", .62), "r19": ("r19.jpg", .52), "r13": ("r13.jpg", .40), "r24": ("r24.jpg", .45), "r27": ("r27.jpg", .38),
         "r11": ("r11.jpg", .50), "r25": ("r25.jpg", .40)}
for k, (src, cx) in SHOTS.items():
    vf = f"crop=ih*9/16:ih:(iw-ih*9/16)*{cx}:0,scale=1215:2160:flags=lanczos"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(D / src), "-vf", vf, "-q:v", "3", str(O / f"{k}.jpg")], check=True)
    print(k)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(D / "logo-zwell-hospital.png"), "-vf", "scale=900:-1", str(O / "logo.png")], check=True)
