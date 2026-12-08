#!/usr/bin/env python3
"""Rebuild only the clips whose still changed, then re-concat and re-burn.

usage: python3 reclip.py v1 2      # rebuild segment 2 of video 1
"""
import os, sys, subprocess
import build_video as b

def main():
    tag = sys.argv[1]
    idxs = [int(x) for x in sys.argv[2:]]
    segs = b.VIDEOS[tag]
    outdir = os.path.join(b.BUILD, tag)
    for i in idxs:
        key, img = segs[i - 1]
        audio = os.path.join(b.NAR, key + ".mp3")
        still = os.path.join(b.VIS, img)
        assert os.path.exists(still), still
        d = b.dur(audio); total = round(d + b.HOLD, 2)
        clip = os.path.join(outdir, f"clip{i:02d}.mp4")
        subprocess.run([b.FFMPEG, "-v", "error", "-y", "-loop", "1", "-framerate", str(b.FPS),
                        "-i", still, "-i", audio, "-filter_complex",
                        f"[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
                        f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0d1013,format=yuv420p[v];"
                        f"[1:a]apad=pad_dur={b.HOLD}[a]",
                        "-map", "[v]", "-map", "[a]", "-t", str(total), "-c:v", "libx264",
                        "-preset", "veryfast", "-tune", "stillimage", "-crf", "23",
                        "-c:a", "aac", "-b:a", "128k", "-r", str(b.FPS), clip], check=True)
        print(f"rebuilt clip{i:02d} ({img}) {total}s")
    body = os.path.join(outdir, "silent.mp4")
    subprocess.run([b.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", os.path.join(outdir, "list.txt"), "-c", "copy", body], check=True)
    b.reburn(tag)

main()
