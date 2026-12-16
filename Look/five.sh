#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p raw
blender -b Look.blend -t 4 --python-exit-code 1 -o "$PWD/raw/####" -f 32,114,192,269,330
python clean.py
