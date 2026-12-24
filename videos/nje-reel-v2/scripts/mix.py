#!/usr/bin/env python3
"""build/mix.wav (26.0 s, 48 kHz stereo): voiceover unchanged + synthesized sea/ship ambience ~-20 dB under it + end-card music sting."""
import subprocess, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build"; VO = ROOT / "assets/raw/vo.mp3"; MUS = ROOT / "audio/raw_hope.mp3"
def run(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def lufs(p, t=None):
    cmd = ["ffmpeg", "-hide_banner", *(["-t", str(t)] if t else []), "-i", str(p), "-af", "ebur128", "-f", "null", "-"]
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(cmd, capture_output=True, text=True).stderr)[-1])
vo_l = lufs(VO); print("voice LUFS", vo_l)
# ambience: swelling sea (pink noise, low-passed, slow tremolo) + engine hum (62/124 Hz) + faint crane/rigging creak
run("-f", "lavfi", "-i", "anoisesrc=d=26:c=pink:r=48000:a=0.8", "-f", "lavfi", "-i", "anoisesrc=d=26:c=brown:r=48000:a=0.8",
    "-f", "lavfi", "-i", "sine=f=62:d=26:r=48000", "-f", "lavfi", "-i", "sine=f=124:d=26:r=48000", "-f", "lavfi", "-i", "sine=f=311:d=26:r=48000",
    "-filter_complex",
    "[0]lowpass=f=1400,highpass=f=80,tremolo=f=0.11:d=0.55,volume=0.9[sea];[1]lowpass=f=220,volume=1.2[rum];"
    "[2]volume=0.35[h1];[3]volume=0.12[h2];[4]tremolo=f=0.3:d=1,lowpass=f=420,volume=0.01[cr];"
    "[sea][rum][h1][h2][cr]amix=inputs=5:normalize=0,aformat=channel_layouts=stereo,afade=t=in:st=0:d=0.8,afade=t=out:st=22.8:d=0.8[a]",
    "-map", "[a]", str(B / "amb_raw.wav"))
a_l = lufs(B / "amb_raw.wav", 23); g = (vo_l - 20) - a_l; print("amb LUFS", a_l, "gain", g)
run("-i", str(B / "amb_raw.wav"), "-af", f"volume={g:.2f}dB", str(B / "amb.wav"))
# music sting: 2.75 s excerpt from music_B_hope, only on the end card (23.25 - 26.0)
run("-ss", "6.0", "-t", "2.9", "-i", str(MUS), "-af", "afade=t=in:st=0:d=0.2,afade=t=out:st=1.9:d=1.0,aresample=48000,aformat=channel_layouts=stereo,adelay=23250|23250,apad=whole_dur=26", str(B / "mus_raw.wav"))
m_l = lufs(B / "mus_raw.wav"); print("music raw LUFS", m_l)
run("-i", str(B / "mus_raw.wav"), "-af", f"volume={(-17 - (m_l + 10.9)):.2f}dB", str(B / "mus.wav")) if False else None
# music level: ~ -17 LUFS over its own 2.75 s (end card is music only)
import json
cmd = ["ffmpeg", "-hide_banner", "-ss", "23.25", "-i", str(B / "mus_raw.wav"), "-af", "ebur128", "-f", "null", "-"]
ml = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(cmd, capture_output=True, text=True).stderr)[-1]); print("music end-card LUFS", ml)
run("-i", str(B / "mus_raw.wav"), "-af", f"volume={(-17 - ml):.2f}dB", str(B / "mus.wav"))
run("-i", str(VO), "-i", str(B / "amb.wav"), "-i", str(B / "mus.wav"), "-filter_complex",
    "[0]aresample=48000,aformat=channel_layouts=mono,pan=stereo|c0=c0|c1=c0,apad=whole_dur=26[v];[v][1][2]amix=inputs=3:normalize=0,alimiter=limit=0.89:level=disabled,atrim=0:26[o]",
    "-map", "[o]", "-ar", "48000", "-ac", "2", str(B / "mix.wav"))
print("mix LUFS", lufs(B / "mix.wav"))
