"""look at and listen to a finished reel:  python3 tools/check.py VIDEO.mp4 [SHEET.jpg]   -> contact sheet (2 frames a second) + what the voice is heard to say over the music"""
import sys, subprocess, numpy as np, cv2
v = sys.argv[1]; o = sys.argv[2] if len(sys.argv) > 2 else '/tmp/check.jpg'
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=2,scale=162:288', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; f = np.frombuffer(p, np.uint8).reshape(-1, 288, 162, 3); k = 16
cv2.imwrite(o, np.vstack([np.hstack([f[i] if i < len(f) else np.zeros_like(f[0]) for i in range(j, j+k)]) for j in range(0, len(f), k)])); print('sheet', o, len(f)/2, 's')
from faster_whisper import WhisperModel
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
s, _ = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=2).transcribe(x, condition_on_previous_text=False); print('HEARD:', ' '.join(q.text.strip() for q in s))
