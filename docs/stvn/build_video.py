#!/usr/bin/env python3
"""Assemble the two STVN Race Updates videos from narration + stills + burned-in SRT."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAR = os.path.join(HERE, "narration")
VIS = os.path.join(HERE, "visuals")
BUILD = os.path.join(HERE, "build")
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")
FPS = 24
HOLD = 0.4

VIDEOS = {
    "v1": [
        ("v1-01", "seg01.png"),
        ("v1-02", "terminal-keyed.png"),
        ("v1-03", "card-concentration.png"),
        ("v1-04", "card-wall.png"),
        ("v1-05", "card-provenance.png"),
        ("v1-06", "01-verdict.png"),
        ("v1-07", "card-close.png"),
    ],
    "v2": [
        ("v2-01", "card-title2.png"),
        ("v2-02", "04-ledger.png"),
        ("v2-03", "03-checks.png"),
        ("v2-04", "watch.png"),
        ("v2-05", "card-alerts.png"),
        ("v2-06", "card-close2.png"),
    ],
}

# Captions: one string per spoken sentence-cluster; timing is proportional to length.
CAPTIONS = {
 "v1-01": ["Two Solana tokens can look identical on a chart.",
           "One has real liquidity and revoked authorities.",
           "The other can still be minted by its issuer.",
           "I wanted a tool that tells me which is which \u2014 and I am not a Solana developer."],
 "v1-02": ["So I built MintScope on a 2009 laptop: two cores, three gigabytes of RAM,",
           "and an AI agent as my pair programmer.",
           "Give it a mint address: it reads CoinGecko market data, onchain pool data and Solana chain state,",
           "then writes a risk report."],
 "v1-03": ["The part I thought would be easy was the most useful number:",
           "how much supply sits in the ten largest wallets.",
           "That single check is where most of the damage hides."],
 "v1-04": ["It was my first wall.",
           "Public Solana endpoints refuse the call that returns the largest accounts.",
           "403. Then 429. Then endpoints that would not serve the method at all.",
           "The most important check was the one I could not run myself."],
 "v1-05": ["I could have quietly filled that gap with a third-party number.",
           "Nobody would have noticed.",
           "Instead I made provenance part of the product.",
           "Grade A if I fetched it. Grade B if it came from somewhere else.",
           "And a grade B check can never count as a pass \u2014 it is capped at warning."],
 "v1-06": ["That one decision changed everything downstream.",
           "The report says \u201cnot published\u201d instead of guessing.",
           "The score drops when a critical input is missing.",
           "Every token audited so far is honestly labelled grade B on its own face."],
 "v1-07": ["The gap you refuse to hide is worth more than the number you invent.",
           "That is the whole reason MintScope exists."],
 "v2-01": ["Building with a slow machine and a small budget?",
           "Your limits are not the problem. Hiding them is."],
 "v2-02": ["Every number carries the URL that produced it, the status code, the fetch time and a hash of the body.",
           "When a fetch fails, the row says \u201cnot published\u201d \u2014 and the score is capped."],
 "v2-03": ["That made the product simpler, not weaker.",
           "Nine weighted rules, and a verdict that can never read low risk while liquidity, depth, concentration or authorities warn."],
 "v2-04": ["Then watch mode: it re-audits a watchlist unattended",
           "and only speaks when a score falls more than eight points.",
           "Two cores, three gigabytes, standard-library Python, no GPU.",
           "That is how this laptop still earns its keep."],
 "v2-05": ["And it started finding things.",
           "One token at 55/100, high risk \u2014 liquidity and price impact.",
           "Another at 35, extreme risk.",
           "Those alerts run on a schedule here, unattended."],
 "v2-06": ["Make your tool say what it does not know.",
           "It is the cheapest credibility you will ever buy.",
           "Thanks to Superteam Vietnam for the pit crew this winter."],
}


def dur(p):
    return float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                 "-of", "default=nw=1:nk=1", p], capture_output=True, text=True).stdout.strip())


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,44,&H00FFFFFF,&H000000FF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,1,2.5,0.8,2,80,80,52,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def srt_to_ass(srtpath, asspath):
    """Write an .ass with an explicit 1080p style, so nothing depends on libass defaults."""
    cues, block = [], []
    for line in open(srtpath, encoding="utf-8").read().split("\n"):
        if line.strip() == "":
            if block:
                cues.append(block); block = []
        else:
            block.append(line)
    if block:
        cues.append(block)
    ev = []
    for b in cues:
        if len(b) < 3:
            continue
        a, c = b[1].split(" --> ")
        txt = "\\N".join(b[2:]).replace("{\\N}", "\\N")
        ev.append(f"Dialogue: 0,{ass_time(fa(a))},{ass_time(fa(c))},Default,,0,0,0,,{txt}")
    with open(asspath, "w", encoding="utf-8") as fh:
        fh.write(ASS_HEADER + "\n".join(ev) + "\n")
    return asspath


def fa(x):
    x = x.strip().replace(",", ".")
    h, m, s = x.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def burn(src, srtpath, final):
    """Burn subtitles through an explicit .ass style (libass defaults are 384p and huge)."""
    asspath = os.path.splitext(srtpath)[0] + ".ass"
    srt_to_ass(srtpath, asspath)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", src, "-vf", f"ass={asspath}",
                    "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "23",
                    "-c:a", "copy", final], check=True)


def reburn(tag):
    body = os.path.join(BUILD, tag, "silent.mp4")
    srtpath = os.path.join(HERE, f"{tag}.srt")
    final = os.path.join(HERE, f"{tag}.mp4")
    burn(body, srtpath, final)
    info = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                           "format=duration,size", "-of", "default=nw=1", final],
                          capture_output=True, text=True).stdout
    print(f"re-burned {final}\n{info}")


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def wrap_caption(text, limit=62):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= limit:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def build(tag):
    segs = VIDEOS[tag]
    outdir = os.path.join(BUILD, tag)
    os.makedirs(outdir, exist_ok=True)
    listfile = os.path.join(outdir, "list.txt")
    srt = []
    clock = 0.0
    with open(listfile, "w") as fh:
        for i, (key, img) in enumerate(segs, 1):
            audio = os.path.join(NAR, key + ".mp3")
            still = os.path.join(VIS, img)
            for p in (audio, still):
                if not os.path.exists(p):
                    sys.exit(f"missing {p}")
            d = dur(audio)
            total = round(d + HOLD, 2)
            clip = os.path.join(outdir, f"clip{i:02d}.mp4")
            cmd = [FFMPEG, "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", still,
                   "-i", audio, "-filter_complex",
                   f"[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
                   f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0d1013,format=yuv420p[v];"
                   f"[1:a]apad=pad_dur={HOLD}[a]",
                   "-map", "[v]", "-map", "[a]", "-t", str(total), "-c:v", "libx264",
                   "-preset", "veryfast", "-tune", "stillimage", "-crf", "23",
                   "-c:a", "aac", "-b:a", "128k", "-r", str(FPS), clip]
            subprocess.run(cmd, check=True)
            fh.write(f"file '{clip}'\n")
            print(f"  {key}: {total}s")
            # captions proportional to character length inside this segment
            caps = CAPTIONS[key]
            weights = [len(c) for c in caps]
            tw = sum(weights)
            t0 = clock
            for c, w in zip(caps, weights):
                span = d * w / tw
                srt.append((t0, t0 + span - 0.06, wrap_caption(c)))
                t0 += span
            clock += total
    body = os.path.join(outdir, "silent.mp4")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", listfile, "-c", "copy", body], check=True)
    srtpath = os.path.join(HERE, f"{tag}.srt")
    with open(srtpath, "w", encoding="utf-8") as fh:
        for i, (a, b, txt) in enumerate(srt, 1):
            fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")
    print(f"  wrote {srtpath} ({len(srt)} cues)")
    final = os.path.join(HERE, f"{tag}.mp4")
    burn(body, srtpath, final)
    info = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                           "format=duration,size:stream=codec_name,width,height",
                           "-of", "default=nw=1", final], capture_output=True, text=True).stdout
    print(f"  FINAL {final}\n{info}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["reburn"]:
        for t in (sys.argv[2:] or list(VIDEOS)):
            reburn(t)
        sys.exit(0)
    tags = sys.argv[1:] or list(VIDEOS)
    for t in tags:
        print(f"== building {t}")
        build(t)
