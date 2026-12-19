import sys, json, numpy as np, subprocess, random
from scipy.io import wavfile
sys.path.insert(0, '/home/claude/work')
from eng import render, preview_sheet
from audio import whoosh, riser, boom, chime, tick, pad, reverb, place, SCALES
GOLD = (0.97, 0.80, 0.45); PAUSE = .35
S = json.load(open('/home/claude/work/rit/scripts.json'))
def build(key):
    sc = S[key]; lens = json.load(open(f'/home/claude/work/rit/{key}/lens.json'))
    t = .15; lines, scenes, times = [], [], []
    for i, (ln, d) in enumerate(zip(sc['lines'], lens)):
        txt, _, keys, shp, arg, cap = ln
        lines.append((t, t+d+.15, txt, {k.lower() for k in keys}))
        if shp: scenes.append((max(0, t-.1) if i else 0, shp, arg, cap))
        times.append(t); t += d + PAUSE
    D = t + .9; n = len(times)
    pills = [(times[n-2]+.2, times[n-1]-.1, "COMMENT", times[n-2]+.9), (times[n-1]+.2, D-.3, "FOLLOWING ✓", times[n-1]+.9)]
    notes = []
    spec = dict(label=sc['label'], col=GOLD, dur=D, lines=lines, scenes=scenes, impact=times[0]+sc['impact_word'], pills=pills,
                notes=notes, seed=sc['seed'], flashes=[times[3], times[n-2]], impacts=[times[3], times[n-2]])
    return spec, times
def audio(spec, key, out):
    SR = 48000; D = spec['dur']; n = int(D*SR); buf = np.zeros((n, 2)); rnd = random.Random(spec['seed'])
    root = 110*2**(rnd.randint(0, 11)/12); sc = rnd.choice(SCALES); bed = np.zeros((n, 2))
    for k, deg in enumerate([0, sc[2], sc[3]]): place(bed, pad(root*2**(deg/12), D), 0, .045, pan=(k-1)*.5)
    place(bed, pad(root/2, D, .002), 0, .05)
    tt = .5; bpm = rnd.choice([66, 72, 78]); mult = rnd.choice([2, 4])
    while tt < D-1:
        if rnd.random() < .75: place(bed, chime(root*mult*2**(rnd.choice(sc)/12), 1.4), tt, .3, pan=rnd.uniform(-.6, .6))
        tt += 60/bpm/2
    buf += reverb(bed, rnd, .5, 3.0)
    fx = np.zeros((n, 2)); imp = spec['impact']
    place(fx, whoosh(.9, rnd, False, 2000, 12000), 0, .8); place(fx, riser(max(.2, imp-.05), rnd, 300, 2600), 0, .9)
    place(fx, boom(rnd.uniform(44, 56), 2.0), imp, 1.1); place(fx, chime(rnd.uniform(1300, 1900), 3), imp, .7)
    for (t0, _, _, _) in spec['scenes'][1:]:
        place(fx, whoosh(.5, rnd, False, 600, 8000), t0-.1, .55); place(fx, chime(rnd.uniform(1100, 2200), 1.8), t0+.35, .3, pan=rnd.uniform(-.4, .4))
    for ti in spec['impacts']: place(fx, boom(70, .8), ti, .5)
    for p in spec['pills']: place(fx, tick(1000), p[3], .8)
    buf += reverb(fx, rnd, .3, 2.0)
    _, vo = wavfile.read(f'/home/claude/work/rit/{key}/vo.wav'); vo = vo.astype(float)/32768
    if vo.ndim == 1: vo = np.stack([vo, vo], 1)
    i = int(.15*SR); m = min(len(vo), n-i); duck = np.ones(n); duck[i:i+m] = .7; buf *= duck[:, None]; buf[i:i+m] += vo[:m]*1.4
    buf = np.tanh(buf/np.abs(buf).max()*1.5)*.9
    wavfile.write(out, SR, (buf*32767).astype(np.int16))
if __name__ == '__main__':
    key = sys.argv[1]; spec, times = build(key)
    if len(sys.argv) > 2:
        preview_sheet(spec, [float(x) for x in sys.argv[2].split(',')], f'/home/claude/work/p_r{key}.jpg'); print(spec['dur'])
    else:
        o = '/home/claude/work/out'
        render(spec, f'{o}/r{key}_v.mp4'); audio(spec, key, f'{o}/r{key}_a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/r{key}_v.mp4', '-i', f'{o}/r{key}_a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{o}/ritual_{key}.mp4'])
        print(key, spec['dur'])
