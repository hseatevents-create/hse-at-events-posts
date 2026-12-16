#!/usr/bin/env python3
"""Turn a post's carousel slides into a faceless 9:16 slideshow Reel: <post>/reel.mp4.

Needs ffmpeg (brew install ffmpeg). Run on your Mac after render.py, then commit the MP4.

Usage:
  python3 reel.py 01-crowd-density      # one post
  python3 reel.py                       # every post folder that has slides
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECS, FADE = 3.5, 0.35  # time per slide, slide-left transition (like swiping the carousel)
# Slide scaled to 90% and placed high: keeps text clear of the Reels buttons (right) and caption (bottom)
W, X, Y = 972, 54, 300


def make(name):
    slides = sorted((ROOT / name / "slides").glob("*.jpg"))
    assert len(slides) >= 2, f"{name}: no slides, run render.py first"
    # background as actually rendered (Chrome lands one step off brand.json), so pad and patch are invisible
    BG = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(slides[0]), "-vf", "format=rgb24,crop=1:1:40:700",
                         "-f", "rawvideo", "-"], capture_output=True, check=True).stdout.hex()
    n, total = len(slides), len(slides) * SECS - (len(slides) - 1) * FADE
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for s in slides:
        args += ["-loop", "1", "-framerate", "30", "-t", str(SECS), "-i", str(s)]
    args += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo"]  # silent track; some players expect audio
    # the cover's "Swipe ->" (bottom right of slide 1) makes no sense in a video: paint it out
    hide = f"drawbox=x=780:y=1220:w=230:h=80:color=0x{BG}:t=fill,"
    f = [f"[{i}:v]format=rgb24,{hide if i == 0 else ''}scale={W}:-2,pad=1080:1920:{X}:{Y}:color=0x{BG},setsar=1,format=yuv420p[v{i}]" for i in range(n)]
    last = "v0"
    for i in range(1, n):
        f.append(f"[{last}][v{i}]xfade=transition=slideleft:duration={FADE}:offset={i * (SECS - FADE):.2f}[x{i}]")
        last = f"x{i}"
    out = ROOT / name / "reel.mp4"
    args += ["-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", f"{n}:a",
             "-c:v", "libx264", "-profile:v", "high", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
             "-g", "60", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k",
             "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(args, check=True)
    # self-check against Instagram's Reels specs: 9:16, H.264, 3 s to 15 min
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                                   "-of", "json", str(out)], capture_output=True, text=True, check=True).stdout)
    v = p["streams"][0]
    dur = float(p["format"]["duration"])
    assert (v["codec_name"], v["width"], v["height"]) == ("h264", 1080, 1920), v
    assert 3 <= dur <= 900 and abs(dur - total) < 0.5, dur
    print(f"{name}: reel.mp4 {dur:.1f}s, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.parent.name for p in ROOT.glob("[0-9]*/slides"))
    for name in names:
        make(name)
