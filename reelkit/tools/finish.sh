#!/bin/bash
# join parts, add the mix at -14 LUFS, encode for Instagram/YouTube:  bash tools/finish.sh MIX.wav OUT.mp4 part1.mp4 part2.mp4 ...
set -e
A="$1"; O="$2"; shift 2; L=$(mktemp); for p in "$@"; do echo "file '$p'" >> $L; done
F=$(ffmpeg -hide_banner -i "$A" -af loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c "
import json,sys; m=json.load(sys.stdin); print(f\"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=false\")")
ffmpeg -v error -y -f concat -safe 0 -i $L -i "$A" -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 21 -maxrate 11M -bufsize 16M -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -af "$F,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact "$O"; ls -la "$O"
