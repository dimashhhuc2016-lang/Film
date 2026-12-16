#!/usr/bin/env bash
set -euo pipefail
input=${1:-graded}
python board.py "$input"
ffmpeg -v error -y -framerate 24 -start_number 1 -i "$input/%04d.png" -i Furnace.wav -t 15 -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf 'scale=out_color_matrix=bt709,hqdn3d=0.7:0.6:2.4:2.0' -c:a aac -b:a 256k -movflags +faststart Last-Oath-720p.mp4
