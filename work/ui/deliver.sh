#!/bin/bash
set -eu
cd "$(dirname "$0")"
for id in "$@"; do
  node render.mjs "$id" 0 check
  node render.mjs "$id" 0 final
  node render.mjs "$id" 0 stills
  for item in "$id"-[0-9]*.png;do sips -Z 480 "$item" --out "s$item" >/dev/null;done
  src="../../outputs/broll/$id.mp4"
  duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src")
  ffmpeg -loglevel error -y -i "$src" -vf "fps=16/$duration,scale=285:380,tile=4x4" -frames:v 1 "$id-final.png"
  rdir="review/$id-$(date +%s)"
  python3 ~/.codex/skills/huangbai-broll-maker/scripts/prepare-review.py --video "$src" --out "$rdir" --framing framing.json
done
