#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p raw
blender -b Look03.blend -t 4 --python-exit-code 1 -o "$PWD/raw/####" -f 32,330
python grade.py
