#!/bin/bash
# full render in two halves + sound + loudness:  bash tools/render.sh NAME "Title of the file"
set -e
R=/home/claude/work; N="$1"; T="${2:-$1}"; E=eng.py; [ "$N" = v9 ] && E=eng9.py; MIX="$R/out/${N}_mix.wav"; [ "$N" = v9 ] && MIX="$R/out/krampus_mix.wav"
cd "$R/$N"; mkdir -p /tmp/rk_$N; F=$(python3 -c "import core; print(int(core.D*core.FPS))"); H=$((F/2)); export OMP_NUM_THREADS=1
python3 $E render 0 $H /tmp/rk_$N/a.mp4 > /tmp/rk_$N/a.log 2>&1 & A=$!
python3 $E render $H 0 /tmp/rk_$N/b.mp4 > /tmp/rk_$N/b.log 2>&1; wait $A
bash "$R/tools/finish.sh" "$MIX" "$R/out/$T.mp4" /tmp/rk_$N/a.mp4 /tmp/rk_$N/b.mp4
