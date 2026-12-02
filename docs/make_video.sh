#!/usr/bin/env bash
# Assemble the demo video from narration audio + stills.
#
# Layout expected:
#   docs/narration/01.mp3 ... 07.mp3   (one file per segment, in order)
#   docs/visuals/seg01.png ... seg07.png
#
# Each segment becomes a clip as long as its narration plus a small hold, then
# the clips are concatenated. Re-running is safe: it rebuilds from scratch.
set -euo pipefail

FFMPEG="${FFMPEG:-ffmpeg}"
FFPROBE="${FFPROBE:-ffprobe}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD="$HERE/build"
OUT="$HERE/mintscope-demo.mp4"
W=1920; H=1080; FPS=30; HOLD=0.5

rm -rf "$BUILD"; mkdir -p "$BUILD"
: > "$BUILD/list.txt"

shopt -s nullglob
for audio in "$HERE"/narration/[0-9][0-9].mp3; do
  n="$(basename "$audio" .mp3)"
  img="$HERE/visuals/seg${n}.png"
  [ -f "$img" ] || { echo "missing $img"; exit 1; }
  dur=$("$FFPROBE" -v error -show_entries format=duration -of default=nw=1:nk=1 "$audio")
  total=$(python3 -c "print(round(float('$dur') + $HOLD, 2))")
  clip="$BUILD/clip${n}.mp4"
  "$FFMPEG" -v error -y -loop 1 -framerate $FPS -i "$img" -i "$audio" \
    -filter_complex "[0:v]scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:color=0x0f1216,format=yuv420p[v];[1:a]apad=pad_dur=${HOLD}[a]" \
    -map "[v]" -map "[a]" -t "$total" -c:v libx264 -preset medium -crf 20 \
    -c:a aac -b:a 128k -r $FPS "$clip"
  echo "file '$clip'" >> "$BUILD/list.txt"
  echo "segment $n: ${total}s"
done

"$FFMPEG" -v error -y -f concat -safe 0 -i "$BUILD/list.txt" -c copy "$OUT"
echo "wrote $OUT"
"$FFPROBE" -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
