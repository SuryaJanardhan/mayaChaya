#!/usr/bin/env bash
set -euo pipefail

frames_dir=${1:-cloud/ranger-moment}
output=${2:-previews/ranger-moment.mp4}
mkdir -p "$(dirname "$output")"

ffmpeg -hide_banner -loglevel error -y \
  -framerate 24 -start_number 1 -i "$frames_dir/frame_%04d.png" \
  -f lavfi -i 'anoisesrc=color=brown:duration=5:amplitude=0.15' \
  -f lavfi -i 'sine=frequency=150:duration=0.18' \
  -filter_complex '[1:a]volume=0.12[amb];[2:a]volume=0.8,afade=t=out:st=0.04:d=0.14,adelay=3750[hit];[amb][hit]amix=inputs=2:duration=longest[a]' \
  -map 0:v -map '[a]' -t 5 \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 128k -movflags +faststart "$output"
