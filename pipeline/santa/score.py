"""Original Christmas-mystery score (own melody), cues locked to the picture. One whoosh only, at the very start."""
import sys, json, math, random, numpy as np
from scipy import signal
from scipy.io import wavfile
import eng8 as E
SR = 48000; D = E.D+.0; N = int(D*SR); rnd = random.Random(1224); rg = np.random.default_rng(1224)
def T(d): return np.arange(int(d*SR))/SR
def midi(n): return 440*2**((n-69)/12)
def filt(x, f, kind='low', o=2): return signal.sosfilt(signal.butter(o, np.array(f)/(SR/2), kind, output='sos'), x)
def put(B, x, t, g=1., pan=0.):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(B): return
    x = x[:len(B)-i]; l, r = math.cos((pan+1)*math.pi/4)*1.414, math.sin((pan+1)*math.pi/4)*1.414; B[i:i+len(x), 0] += x*g*l; B[i:i+len(x), 1] += x*g*r
_k = {}
def memo(f):
    def w(*a):
        k = (f.__name__,)+a
        if k not in _k: _k[k] = f(*a)
        return _k[k]
    return w
@memo
def mbox(n, d=2.4):
    f = midi(n); t = T(d); x = np.sin(2*np.pi*f*t)*np.exp(-t*2.4)+.30*np.sin(2*np.pi*f*2.003*t)*np.exp(-t*3.6)+.16*np.sin(2*np.pi*f*4.07*t)*np.exp(-t*8)+.07*np.sin(2*np.pi*f*6.8*t)*np.exp(-t*16); x[:40] *= np.linspace(0, 1, 40); return x*.5
@memo
def pizz(n, d=.9):
    f = midi(n); L = int(SR/f); b = filt(rg.standard_normal(L), min(3800, f*9)); b -= b.mean(); y = np.zeros(int(d*SR)); y[:L] = b; a = np.zeros(L+2); a[0] = 1; a[L] = -.4965; a[L+1] = -.4965; y = signal.lfilter([1], a, y); y = filt(y, 2600); return y/np.abs(y).max()*np.exp(-T(d)*3.2)*.7
@memo
def strings(n, d, br=1500, trem=0.):
    f = midi(n); t = T(d); x = np.zeros(len(t))
    for k in range(5): vib = 1+.0035*np.sin(2*np.pi*(5+.25*k)*t+k); x += signal.sawtooth(2*np.pi*np.cumsum(f*(1+.0022*(k-2))*vib)/SR+k*1.3)
    x = filt(x/5, br, o=3); e = np.minimum(1, t/min(.7, d*.4))*np.minimum(1, (d-t)/min(.9, d*.45)); return x*e*(1-trem*.5*(1+np.sin(2*np.pi*9*t)))*.5
@memo
def choir(n, d):
    f = midi(n); t = T(d); x = sum(signal.sawtooth(2*np.pi*np.cumsum(f*(1+.003*(k-1))*(1+.004*np.sin(2*np.pi*(4.6+.3*k)*t+k*2)))/SR+k) for k in range(3))/3; y = sum(filt(x, [a*.86, a*1.16], 'band')*g for a, g in ((640, 1.), (1080, .7), (2600, .18))); return y*np.minimum(1, t/1.1)*np.minimum(1, (d-t)/1.3)*1.0
@memo
def drum(f=52, d=1.8, k=3.2): t = T(d); return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*26)))/SR)*np.exp(-t*k)+.10*filt(rg.standard_normal(len(t)), 900)*np.exp(-t*30)
@memo
def sleigh(s=0):
    t = T(.32); r = np.random.default_rng(s); x = np.zeros(len(t))
    for _ in range(14): f = r.uniform(4300, 9800); o = r.uniform(0, .025); q = np.clip(t-o, 0, None); x += np.sin(2*np.pi*f*q)*np.exp(-q*r.uniform(18, 34))*(t > o)*r.uniform(.4, 1)
    return x/14
@memo
def coin(s=0):
    t = T(.7); r = np.random.default_rng(s); f = r.uniform(2700, 4300); return sum(np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m, k in ((1, 9), (1.48, 12), (2.13, 17), (2.9, 26)))*.25
def rev(x): return x[::-1].copy()
A, FX = np.zeros((N, 2)), np.zeros((N, 2)); t0 = E.T0
# ---- form: bars follow the scenes; harmony changes with the story
q = 60/138; bar = 3*q
Dm, Bb, Gm, A7, F_, C_, D_, Bm, G_ = (50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (50, [62, 66, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])
SEC = [('roof', [Dm, Dm, Bb, A7]), ('nicholas', [Dm, Bb, Gm, A7]), ('map', [Dm, F_, C_, A7]), ('cloak', [Gm, Dm, Bb, A7]), ('family', [Dm, Gm, Bb, A7]), ('drop', [Dm, Bb, Gm, A7]), ('hearth', [F_, C_, Bb, C_]), ('tree', [F_, C_, Bb, C_]), ('names', [Dm, Bb, F_, A7]), ('gift', [Gm, Dm, Bb, A7]), ('star', [D_, G_, Bm, G_]), ('cta', [D_, Bm, G_, A7])]
MEL = [[81, None, 77, 76, 77, 74], [82, None, 79, 77, 79, 74], [79, None, 74, 77, 74, 70], [76, 73, 76, 81, None, 73]]
MAJ = [[81, 78, 81, 86, None, 81], [83, 79, 83, 86, 83, 79], [78, 74, 78, 81, 78, 74], [76, 73, 76, 85, 81, 76]]
def fit(n, ch): c = [x+12*o for x in ch[1] for o in (0, 1, 2)]; return min(c, key=lambda v: abs(v-n))
ends = [t0(n) for n, _ in SEC][1:]+[D]
for (n, ch), e in zip(SEC, ends):
    s = t0(n); L = e-s; nb = max(1, round(L/bar)); b = L/nb; st = b/6
    for i in range(nb):
        c = ch[i % 4]; t = s+i*b; root, tri = c; mj = n in ('star', 'cta'); m = (MAJ if mj else MEL)[i % 4]; thin = n in ('family', 'gift')
        for k in range(3): put(A, strings(tri[k]-(12 if n == 'family' else 0), round(b+.7, 2), 1300 if not mj else 2300, .55 if n in ('roof', 'drop') else 0.), t-.15, .105 if not mj else .15, (k-1)*.6)
        put(A, strings(root-(0 if root > 44 else -0), round(b+.6, 2), 620), t-.1, .24, -.1)
        for k, v in enumerate(m):                                              # music-box melody, harmonised to the bar
            if v is None or (thin and k in (1, 3, 5)): continue
            put(A, mbox(v if (v % 12) in [x % 12 for x in tri] or k % 2 else fit(v, c)), t+k*st, .30 if not thin else .34, .35*math.sin(i*2+k)); put(A, mbox(v), t+k*st+st*1.5, .07, -.5)
        if not thin and n != 'roof':                                           # pizzicato waltz
            put(A, pizz(root), t, .55, -.25)
            for k in (2, 4): [put(A, pizz(x), t+k*st, .20, .25) for x in tri]
        if n in ('tree', 'names', 'star', 'cta', 'hearth'): [put(A, sleigh(k+i*6), t+k*st, .20 if k % 2 == 0 else .10, .3*(-1)**k) for k in range(6)]
        if mj: [put(A, choir(x, round(b+1.2, 2)), t-.2, .13, (x % 3-1)*.7) for x in tri]
        if n in ('names', 'star', 'cta'): put(A, drum(55 if root % 2 else 49), t, .34)
# ---- picture cues
def whoosh(d=.95):
    n = int(d*SR); x = rg.standard_normal(n); o = np.zeros(n); h = 1200
    for i in range(0, n-2*h, h):
        c = 700+6200*math.sin(math.pi*i/n)**1.5; o[i:i+2*h] += filt(x[i:i+2*h], [c*.6, min(c*1.5, 20000)], 'band')*np.hanning(2*h)
    return o*np.sin(np.linspace(0, math.pi, n))**1.4
w = whoosh(); put(FX, w/np.abs(w).max(), 0, .42); put(FX, drum(44, 2.6, 1.9), .03, 1.25); [put(FX, mbox(x, 3.2), .05+k*.02, .5, (k-1)*.5) for k, x in enumerate((74, 81, 86))]
for k in range(16): put(FX, sleigh(50+k), .25+k*.235, .34*(1-k/22), -.7+k*.09)                             # sleigh crossing the moon
def swell(t, n, g=.22): x = rev(mbox(n, 1.0)); put(FX, x*np.linspace(0, 1, len(x)), t-1.0, g)
for i, s in enumerate(E.S[1:]): swell(s['t0']+.08, [74, 77, 81, 74, 69, 77, 81, 74, 79, 86, 86][i % 11]); put(FX, drum(48+(i % 3)*3, 1.4, 3.6), s['t0']+.10, .42)
s = t0('nicholas'); [put(FX, pizz(86+(k % 2)*2, .25), s+.30+1.7*(k/22)**.8, .10) for k in range(22)]; put(FX, mbox(81), s+2.02, .5)
s = t0('map'); put(FX, drum(70, .8, 7), s+1.57, .9); put(FX, mbox(74), s+1.57, .5); put(FX, mbox(81), s+1.66, .4)
s = E.wtime(3, 'never'); put(FX, drum(41, 2.2, 2.2), s, 1.0); [put(FX, strings(x, 2.0, 1500, .6), s, .18) for x in (50, 56, 62)]
s = t0('drop'); e = t0('hearth'); [put(FX, pizz(98-k, .5), s+.15+(e-s-.5)*(1-(1-k/30)**1.6), .20+.004*k, .6*math.sin(k)) for k in range(30)]; [put(FX, coin(k), s+.3+rnd.random()*(e-s-.5), .10+.10*rnd.random(), rnd.uniform(-.8, .8)) for k in range(26)]
r = strings(57, round(e-s, 2), 2400, .7); put(FX, r*np.linspace(0, 1, len(r))**2, s, .5)
e += .40; put(FX, drum(46, 2.6, 1.8), e+.05, 1.2); [put(FX, coin(60+k), e+.06+abs(rnd.gauss(0, .55)), .30, rnd.uniform(-.8, .8)) for k in range(30)]; [put(FX, mbox(x, 3.), e+.05+k*.045, .42, (k-2)*.3) for k, x in enumerate((65, 72, 77, 81, 84))]; e -= .40
for k in range(70): c = filt(rg.standard_normal(700), [900, 4200], 'band')*np.exp(-np.arange(700)/90); put(FX, c, e+rnd.random()*(t0('tree')-e), .05+.09*rnd.random()**3, rnd.uniform(-.5, .5))   # fire crackle
for wd in ('sinterklaas', 'santa'): s = E.wtime(8, wd)-.05; [put(FX, mbox(x), s+k*.055, .34, (k-3)*.2) for k, x in enumerate((74, 77, 81, 86, 89))]; put(FX, drum(47), s+.38, .8)
s = t0('star'); [put(FX, mbox(x, 3.4), s+.10+k*.085, .36, (k-4)*.18) for k, x in enumerate((74, 78, 81, 86, 90, 93, 98))]
s = t0('cta'); [put(FX, pizz(62+k % 2, .3), s+.25+k*.09, .25) for k in range(6)]; [put(FX, mbox(x, 3.), s+.80+k*.05, .36, (k-4)*.2) for k, x in enumerate((74, 78, 81, 86, 90, 93, 98, 102))]; put(FX, drum(50), s+.8, .9)
for wd in ('comment', 'share'): put(FX, mbox(93), E.wtime(11, wd)+.08, .42); put(FX, mbox(98), E.wtime(11, wd)+.16, .36)
s = E.wtime(12, 'follow'); put(FX, pizz(84, .2), s+.87, .5); [put(FX, mbox(x), s+.95+k*.06, .42) for k, x in enumerate((86, 90, 93))]
s = E.wtime(12, 'merry'); [put(FX, mbox(x, 3.6), s+k*.10, .34, .5*math.sin(k)) for k, x in enumerate((81, 86, 90, 93, 98, 93, 98, 102))]; [put(FX, sleigh(90+k), s+k*.22, .32, -.8+k*.13) for k in range(12)]; put(FX, drum(49, 2.8, 1.6), s+.02, 1.0)
# ---- room + mix
def reverb(x, sec, wet):
    n = int(sec*SR); o = np.zeros_like(x)
    for c in range(2): ir = filt(np.random.default_rng(c).standard_normal(n), 5200)*np.exp(-np.arange(n)/SR*6.2/sec); ir[:int(.012*SR)] = 0; ir /= np.sqrt((ir**2).sum()); o[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x+o*wet
M = reverb(A, 2.8, .42)*.62+reverb(FX, 2.4, .36)*.62
sr, v = wavfile.read(f'/home/claude/work/rit/{E.KEY}/vo.wav'); v = v.astype(float)/32768; v = v if v.ndim == 1 else v.mean(1); V = np.zeros(N); i = int(.30*SR); k = min(len(v), N-i); V[i:i+k] = v[:k]; V = filt(V, 75, 'high')
act = np.abs(V) > .02; V *= .16/np.sqrt((V[act]**2).mean()); env = filt(np.abs(V), 9, 'low', 1); env = np.maximum.accumulate(np.stack([env]), 0)[0]; hold = signal.lfilter([1], [1, -math.exp(-1/(SR*.28))], np.maximum(env-.012, 0)); duck = 1-.60*np.clip(hold/np.percentile(hold[hold > 0], 40), 0, 1); duck = filt(duck, 5, 'low', 1)
def rms(x): return math.sqrt((x**2).mean())
lo = np.stack([filt(M[:, c], 115) for c in (0, 1)], 1); M = M-.58*lo; M = np.stack([filt(M[:, c], 38, 'high') for c in (0, 1)], 1); hb = np.stack([filt(M[:, c], 160, 'high') for c in (0, 1)], 1); M *= .072/rms(hb); M *= duck[:, None]; fade = np.minimum(1, (D-np.arange(N)/SR)/.9); mix = M*fade[:, None]+V[:, None]; mix = np.tanh(mix*1.05)/1.05; mix /= max(1, np.abs(mix).max()/.97)
va = act; print('voice/music dB while speaking', round(20*math.log10(rms(V[va])/rms((M.mean(1))[va])), 1), 'len', round(D, 2))
wavfile.write('/home/claude/work/out/santa_mix.wav', SR, (mix*32767).astype(np.int16))
