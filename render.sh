#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p frames graded
blender -b Oath.blend -t 4 -o "$PWD/frames/####" -s 1 -e 334 -a
python sound.py
python finish.py frames graded
bash export.sh graded
