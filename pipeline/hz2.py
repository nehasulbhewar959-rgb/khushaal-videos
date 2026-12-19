import sys, json, math, numpy as np
from scipy.io import wavfile
sys.path.insert(0, '/home/claude/work')
from eng import render, preview_sheet, mix
from cfg import V

GOLD = (0.97, 0.80, 0.45)
def hx(h): return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
VO_AT = 0.15

def spec_for(vid):
    c = [x for x in V if x[0] == vid][0]
    _, dig, label, part, spot, madefor, often, col, car, src = c
    num = dig.replace(' Hz', '')
    j = json.load(open(f'/home/claude/work/vo/{vid}.json'))
    vo_end = VO_AT + j['dur']; hero = VO_AT + j['num_start']
    L = [(f"It cleanses and rejuvenates your {part}.", {'cleanses', 'rejuvenates', part.split()[-1]}, 'figure', None, f"{num} HZ  ·  {label}"),
         (f"Made for {madefor}.", set(madefor.split()[-1:]), 'wave', None, "ONE TONE  ·  KEEP PLAYING"),
         ("Close your eyes. Just breathe… let it play.", {'breathe…', 'play', 'breathe'}, 'moon', None, "BREATHE IN  ·  BREATHE OUT"),
         (f"Listen {often}.", set(often.split()[-1:]), 'clock', None, "2–3 TIMES  ·  FEEL THE DIFFERENCE"),
         ("Save this for later. Share it with someone who needs it.", {'save', 'share'}, 'plane', None, ""),
         ("How did you feel after listening? Tell me in the comments.", {'feel', 'comments'}, 'bubble', num if len(num) <= 3 else None, ""),
         ("Follow for more — rejuvenate yourself every day.", {'follow', 'rejuvenate'}, 'star', None, "")]
    lines = [(VO_AT, vo_end, f"Listen to this {num} Hz frequency.", {num.lower(), 'hz'})]
    scenes = [(0, 'digits', num, f"{num} HZ")]
    t = vo_end + .2; per = 2.35
    pills = []
    for i, (txt, keys, shp, arg, cap) in enumerate(L):
        d = per + (.4 if len(txt) > 40 else 0)
        lines.append((t, t+d-.1, txt, {k.lower() for k in keys}))
        scenes.append((t-.15, shp, arg, cap))
        if shp == 'bubble': pills.append((t+.3, t+d-.1, "COMMENT", t+1.2))
        if i == len(L)-1: pills.append((t+.3, t+d+.4, "FOLLOWING ✓" , t+1.0))
        t += d
    D = t + .6
    return dict(label=f"{num} HZ  ·  {label}", col=mix(GOLD, hx(col), .3), dur=D, lines=lines, scenes=scenes,
                impact=hero, spot=spot, pills=pills, seed=sum(map(ord, vid)), carriers=car, vid=vid)

def audio(spec, out):
    SR = 48000; D = spec['dur']; n = int(D*SR); t = np.arange(n)/SR
    L, R = spec['carriers']
    fade = np.minimum(1, t/.08)*np.clip((D-.05-t)/.8, 0, 1)
    buf = np.stack([np.sin(2*np.pi*L*t), np.sin(2*np.pi*R*t)], 1)*.2*fade[:, None]
    _, vo = wavfile.read(f"/home/claude/work/vo/{spec['vid']}.wav"); vo = vo.astype(float)/32768
    i = int(VO_AT*SR); m = min(len(vo), n-i)
    buf[i:i+m] = buf[i:i+m]*.6 + vo[:m]*1.3
    buf = np.tanh(buf*1.2)*.9
    wavfile.write(out, SR, (buf*32767).astype(np.int16))

if __name__ == '__main__':
    vid = sys.argv[1]; sp = spec_for(vid)
    if len(sys.argv) > 2:
        preview_sheet(sp, [float(x) for x in sys.argv[2].split(',')], f'/home/claude/work/p2_{vid}.jpg'); print(sp['dur'], sp['impact'])
    else:
        render(sp, f'/home/claude/work/out/{vid}_v2.mp4'); audio(sp, f'/home/claude/work/out/{vid}_a2.wav')
        import subprocess
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/home/claude/work/out/{vid}_v2.mp4', '-i', f'/home/claude/work/out/{vid}_a2.wav',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'/home/claude/work/out/hz_{vid}.mp4'])
        print(sp['dur'])
