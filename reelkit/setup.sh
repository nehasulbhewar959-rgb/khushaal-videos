#!/bin/bash
# one-time setup in a new chat:  bash setup.sh [target folder, default /home/claude/work]
set -e
K="$(cd "$(dirname "$0")" && pwd)"; ROOT="${1:-/home/claude/work}"; mkdir -p "$ROOT"/{out,aud,draw/ss,rit} ~/.fonts
cp -r "$K"/{v8,v9,starter,draw,rit,geo,tools} "$K"/*.py "$K"/*.md "$K"/voice_ref.wav "$ROOT"/
gunzip -kf "$ROOT"/geo/ne_10m_land.geojson.gz
[ "$ROOT" = /home/claude/work ] || grep -rl /home/claude/work "$ROOT" --include=*.py --include=*.sh | xargs sed -i "s#/home/claude/work#$ROOT#g"
cp -n "$K"/fonts/*.ttf ~/.fonts/ 2>/dev/null || true; fc-cache -f || true
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC "$ROOT"/v8/kern.c -o "$ROOT"/v8/kern.so -lm
FLAG=""; [ -n "$VIRTUAL_ENV" ] || FLAG="--break-system-packages"
if ! python3 -c "import torch,diffusers,peft,qwen_tts,faster_whisper,spandrel,cairocffi,skimage,cv2,timm" 2>/dev/null; then
  pip install -q $FLAG -r "$K"/requirements.txt; pip install -q $FLAG --no-deps controlnet_aux==0.0.10
fi
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
python3 -c "import cv2, cairocffi, torch; print('tools ready, torch', torch.__version__)"
echo "SETUPDONE $ROOT   next: python3 $ROOT/models.py  (about 9 GB)"
