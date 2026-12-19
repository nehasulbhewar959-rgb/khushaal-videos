import sys, json, math, random, numpy as np
from scipy.io import wavfile
from scipy import signal
sys.path.insert(0, '/home/claude/work')
from render import build

SR = 48000
HZONLY = True
def t_(d): return np.arange(int(d*SR))/SR
def env(n, a, r):
    e = np.ones(n); ka = max(1, int(a*SR)); e[:ka] = np.linspace(0, 1, ka)
    e *= np.exp(-np.arange(n)/SR/max(r, 1e-3)); return e
def place(buf, x, t0, g=1.0, pan=0.0):
    i = int(t0*SR)
    if i >= len(buf): return
    x = x[:len(buf)-i]
    if x.ndim == 1:
        l, r = math.cos((pan+1)*math.pi/4), math.sin((pan+1)*math.pi/4)
        x = np.stack([x*l*1.41, x*r*1.41], 1)
    buf[i:i+len(x)] += x*g
def bp(x, lo, hi):
    b, a = signal.butter(2, [lo/(SR/2), hi/(SR/2)], 'band'); return signal.lfilter(b, a, x)
def lp(x, f):
    b, a = signal.butter(2, f/(SR/2)); return signal.lfilter(b, a, x)

def reverb(x, rnd, wet=.25, length=2.2):
    n = int(length*SR); ir = rnd_noise(rnd, n)*np.exp(-np.arange(n)/SR/(length/5))
    ir = lp(ir, 6000); ir /= np.abs(ir).sum()**.5*8
    out = np.stack([signal.fftconvolve(x[:, k], ir, 'full')[:len(x)] for k in range(2)], 1)
    return x*(1-wet) + out*wet*3
def rnd_noise(rnd, n): return np.array(np.random.default_rng(rnd.randint(0, 1 << 30)).standard_normal(n))

def chime(f, d=1.6, rnd=None):
    t = t_(d); x = sum((.6**k)*np.sin(2*np.pi*f*m*t) for k, m in enumerate([1, 2.01, 3.03, 4.2]))
    return x*env(len(t), .002, d/5)*.25
def whoosh(d, rnd, up=True, lo=300, hi=6000):
    n = int(d*SR); x = rnd_noise(rnd, n)
    sh = np.sin(np.linspace(0, np.pi, n))**2 if not up else np.linspace(0, 1, n)**2.5
    out = np.zeros(n); seg = n//24
    for k in range(24):
        fc = lo + (hi-lo)*(k/24 if up else math.sin(k/24*math.pi))
        s = x[k*seg:(k+1)*seg]
        out[k*seg:(k+1)*seg] = bp(s, max(60, fc*.6), min(20000, fc*1.4))
    return out*sh*.5
def boom(f0=55, d=1.6):
    t = t_(d); f = f0*(1+1.5*np.exp(-t*18)); ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(len(t), .003, .45)*.9
def riser(d, rnd, f0=200, f1=1800):
    t = t_(d); f = f0*(f1/f0)**(t/d); ph = 2*np.pi*np.cumsum(f)/SR
    tone = (np.sin(ph) + .4*np.sin(2*ph))*.12
    return (tone + whoosh(d, rnd, True)*.8)*(t/d)**1.6
def tick(f=2400): t = t_(.12); return np.sin(2*np.pi*f*t)*env(len(t), .0005, .02)*.35
def pluck(f, d=1.2):
    t = t_(d); x = np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)+.1*np.sin(6*np.pi*f*t)
    return x*env(len(t), .004, .35)*.18
def pad(f, d, det=.004):
    t = t_(d); x = sum(np.sin(2*np.pi*f*(1+det*k)*t + k) for k in (-1, 0, 1))/3
    a = np.minimum(1, t/1.5)*np.minimum(1, (d-t)/1.5); return x*a

SCALES = [[0, 2, 4, 7, 9], [0, 3, 5, 7, 10], [0, 2, 3, 7, 8], [0, 4, 5, 7, 11], [0, 2, 5, 7, 9]]

def make(vid):
    P = build(vid); rnd = random.Random(P['seed']*7+1)
    D = P['DUR']; n = int(D*SR); buf = np.zeros((n, 2)); S = P['S']; es = P['end_sting']
    # --- continuous tone (the frequency) ---
    L, R = P['carriers']; t = t_(D)
    fade = np.minimum(1, t/.25)*(np.clip((D-.05-t)/1.0, 0, 1) if HZONLY else np.clip((es-.1-t)/.3, 0, 1))
    tone = np.stack([np.sin(2*np.pi*L*t), np.sin(2*np.pi*R*t)], 1)*.16*fade[:, None]
    buf += tone
    if HZONLY:
        bed_on=False
    # --- unique instrumental bed: key/scale/instrument from seed ---
    root = 110*2**(rnd.randint(0, 11)/12); sc = rnd.choice(SCALES); bpm = rnd.choice([64, 70, 76, 82])
    inst = rnd.choice(['pluck', 'chime', 'both'])
    bed = np.zeros((n, 2))
    for k, deg in enumerate([0, sc[2], sc[3]]):
        p = pad(root*2**(deg/12), es); place(bed, p, 0, .05, pan=(k-1)*.5)
    p = pad(root/2, es, .002); place(bed, p, 0, .06)
    beat = 60/bpm/2; pat = [rnd.choice(sc)+12*rnd.choice([0, 1, 1, 2]) for _ in range(8)]
    k = 0; tt = .6
    while tt < es-.5:
        f = root*2*2**(pat[k % 8]/12)
        if rnd.random() < .8:
            x = pluck(f) if inst == 'pluck' or (inst == 'both' and k % 2) else chime(f*2, 1.2)
            place(bed, x, tt, .55, pan=rnd.uniform(-.6, .6))
        tt += beat; k += 1
    if not HZONLY: buf += reverb(bed, rnd, .45, 3.0)
    # --- SFX (copied structure of the 11/22 reel) ---
    fx = np.zeros((n, 2))
    place(fx, whoosh(.65, rnd, True, 400, 9000), 0, .7)                 # warp streaks
    place(fx, riser(.55, rnd, 300, 2400), .05, .9)                      # riser into burst
    place(fx, boom(rnd.uniform(45, 60)), .6, 1.0); place(fx, whoosh(1.0, rnd, False, 2000, 12000), .6, .6)  # burst
    hero = P['T']['hero']
    place(fx, chime(rnd.uniform(1400, 1900), 2.5), hero-.03, .7); place(fx, boom(70, 1.0), hero, .5)
    place(fx, whoosh(.8, rnd, False, 800, 7000), hero, .45)              # shockwave ring
    s0 = S[0][1]
    for i in range(4): place(fx, tick(rnd.uniform(1800, 3200)), s0+i*.13, .4, pan=rnd.uniform(-.5, .5))
    place(fx, riser(1.2, rnd, 220, 2600), s0+.15, .9)                   # riser into "YOUR ___."
    place(fx, boom(rnd.uniform(40, 55), 2.0), s0+1.35, 1.0); place(fx, chime(rnd.uniform(900, 1300), 3), s0+1.35, .6)
    # bulb ring draw ticks
    a0 = S[1][1]
    for i in range(14): place(fx, tick(1500+i*90), a0+.3+i*.045, .25, pan=math.sin(i)*.6)
    for (nm, a, b) in S[1:]:
        place(fx, whoosh(.45, rnd, False, 500, 8000), a-.22, .65)     # whip transitions
        place(fx, chime(rnd.uniform(1100, 2400), 1.8), a+.15, .35, pan=rnd.uniform(-.4, .4))
    place(fx, whoosh(1.1, rnd, False, 300, 5000), S[4][1]+.1, .5)       # paper plane fly
    place(fx, riser(.5, rnd, 400, 3000), S[5][1]-.5, .5); place(fx, boom(90, .6), S[5][1], .5)  # flash + pop
    place(fx, tick(900), S[6][1]+1.0, .8); place(fx, chime(1800, 1.2), S[6][1]+1.0, .4)        # follow click
    if not HZONLY: buf += reverb(fx, rnd, .3, 2.0)
    # silence dip then the IG sting (from his own reel)
    cut = int((es-.35)*SR)
    if not HZONLY: buf[cut:] *= np.linspace(1, 0, len(buf)-cut)[:, None]**3
    sr2, st = wavfile.read('/home/claude/work/sting1.wav' if rnd.random() < .5 else '/home/claude/work/sting2.wav')
    st = st.astype(float)/32768
    if not HZONLY: place(buf, st, es-.05, .9)
    # --- voice (his existing voice line, untouched) ---
    _, vo = wavfile.read(f'/home/claude/work/vo/{vid}.wav'); vo = vo.astype(float)/32768
    duck = np.ones(n); i0, i1 = int(.35*SR), int((.35+len(vo)/SR)*SR)
    duck[i0:i1] = .55
    buf[:, :] *= duck[:, None]
    place(buf, vo, .35, 1.25)
    pk = np.abs(buf).max(); buf = np.tanh(buf/pk*1.6)*.89
    wavfile.write(f'/home/claude/work/out/{vid}_a.wav', SR, (buf*32767).astype(np.int16))
    return D

if __name__ == '__main__':
    print(make(sys.argv[1]))
