"""Original horror score for the Krampus reel (own melody), cues locked to the picture. One whoosh only, at the very start."""
import sys, json, math, random, numpy as np
from scipy import signal
from scipy.io import wavfile
import core as E
SR = 48000; D = E.D+.0; N = int(D*SR); rnd = random.Random(1205); rg = np.random.default_rng(1205)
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

def whoosh(d=.95):
    n = int(d*SR); x = rg.standard_normal(n); o = np.zeros(n); h = 1200
    for i in range(0, n-2*h, h):
        c = 700+6200*math.sin(math.pi*i/n)**1.5; o[i:i+2*h] += filt(x[i:i+2*h], [c*.6, min(c*1.5, 20000)], 'band')*np.hanning(2*h)
    return o*np.sin(np.linspace(0, math.pi, n))**1.4

# ---- horror instruments
@memo
def broken(n, d=2.6):
    """a music box that is out of tune and running down"""
    f = midi(n)*(1+rg.uniform(-.006, .006)); t = T(d); w = 1+.004*np.sin(2*np.pi*1.7*t+n)-.010*t/d; p = 2*np.pi*np.cumsum(f*w)/SR; x = np.sin(p)*np.exp(-t*2.2)+.35*np.sin(2.012*p)*np.exp(-t*3.4)+.20*np.sin(4.13*p)*np.exp(-t*8)+.10*np.sin(6.9*p)*np.exp(-t*15); x[:40] *= np.linspace(0, 1, 40); return x*.5
@memo
def cow(f0=310, d=2.6, s=0):
    """big iron bell"""
    t = T(d); r = np.random.default_rng(s); x = sum(np.sin(2*np.pi*f0*m*(1+r.uniform(-.004, .004))*t+r.uniform(0, 6))*np.exp(-t*k)*g for m, k, g in ((1, 1.7, 1), (1.51, 2.4, .7), (2.03, 3.2, .55), (2.74, 4.5, .45), (3.9, 7, .3), (5.4, 11, .22))); x += filt(r.standard_normal(len(t)), [1800, 7000], 'band')*np.exp(-t*70)*.8; return x/3.2
@memo
def rattle(s=0, d=.22):
    """a few iron links"""
    t = T(d); r = np.random.default_rng(s); x = np.zeros(len(t))
    for _ in range(9): f = r.uniform(1500, 6800); o = r.uniform(0, .10); q = np.clip(t-o, 0, None); x += np.sin(2*np.pi*f*q)*np.exp(-q*r.uniform(28, 70))*(t > o)*r.uniform(.3, 1)
    return x/7
@memo
def drone(n, d, k=0):
    f = midi(n); t = T(d); x = sum(signal.sawtooth(2*np.pi*f*(1+.004*(j-1.5))*t+j*1.7) for j in range(4))/4; m = .5+.5*np.sin(2*np.pi*(.11+.03*k)*t+k); a, b = filt(x, 240, o=3), filt(x, 900, o=3); e = np.minimum(1, t/.8)*np.minimum(1, (d-t)/.8); return (a*(1-m)+b*m)*e*.8
@memo
def scrape(d=1.6, f0=520, up=1.35):
    """bow dragged over metal"""
    t = T(d); f = f0*up**(t/d)*(1+.02*np.sin(2*np.pi*6.3*t)+.006*filt(rg.standard_normal(len(t)), 40)*10); p = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(p*m+m)*g for m, g in ((1, 1), (1.42, .8), (2.31, .7), (3.17, .5), (4.6, .35)))/3; return x*np.sin(np.linspace(0, math.pi, len(t)))**1.2*(.7+.3*np.sin(2*np.pi*23*t))
@memo
def cluster(root, d, g=1.):
    return sum(strings(root+k, d, 2300, .8) for k in (0, 1, 6, 7, 13))/3*g
@memo
def riser(d):
    t = T(d); u = t/d; f = 110*2**(2.6*u**1.6); p = 2*np.pi*np.cumsum(f)/SR; x = sum(signal.sawtooth(p*(1+.006*k)+k) for k in range(4))/4; x = filt(x, 3200)+.6*filt(rg.standard_normal(len(t)), [900, 6000], 'band')*u; return x*u**2.4*(.6+.4*np.sin(2*np.pi*np.cumsum(5+14*u)/SR))
@memo
def growl(d=1.3, f0=62):
    t = T(d); f = f0*(1+.25*np.sin(np.pi*t/d))*(1+.05*filt(rg.standard_normal(len(t)), 60)*12); p = 2*np.pi*np.cumsum(f)/SR; x = signal.sawtooth(p)+.8*signal.sawtooth(p*.5+1); x = sum(filt(x, [a*.8, a*1.2], 'band')*g for a, g in ((340, 1.), (720, .8), (1250, .5)))+.10*filt(rg.standard_normal(len(t)), [400, 2600], 'band'); return x*np.sin(np.linspace(0, math.pi, len(t)))**.8*(.65+.35*np.sin(2*np.pi*27*t))
@memo
def hoof(s=0): t = T(.5); return np.sin(2*np.pi*np.cumsum(70*(1+1.2*np.exp(-t*40)))/SR)*np.exp(-t*13)+.45*filt(np.random.default_rng(s).standard_normal(len(t)), [500, 3000], 'band')*np.exp(-t*34)
@memo
def heart(): x = np.zeros(int(.6*SR)); a = drum(48, .4, 11); x[:len(a)] += a; b = drum(43, .35, 13)*.7; x[int(.20*SR):int(.20*SR)+len(b)] += b[:len(x)-int(.20*SR)]; return x
A, FX = np.zeros((N, 2)), np.zeros((N, 2)); t0 = E.T0; W_ = E.wtime
names = [s['n'] for s in E.S]; nxt = {s['n']: s['t1'] for s in E.S}
# ---- bed: root moves by semitones and tritones, broken lullaby on top
ROOT = dict(shadow=38, krampus=37, beast=36, shoes=41, bed=38, basket=35, date=37, parade=33, eyes=34, window=38, cta=38)
for i, n in enumerate(names):
    s, e = t0(n), nxt[n]; d = round(e-s+1.0, 2); r = ROOT[n]; put(A, drone(r, d, i % 3), s-.4, .95 if n != 'shoes' else .35); put(A, drone(r+12, d, (i+1) % 3), s-.4, .38 if n != 'shoes' else .2, .3)
    if n not in ('shoes',): put(A, strings(r+24+3, d, 1100, .5), s-.3, .085, -.5); put(A, strings(r+24+(6 if n in ('beast', 'eyes', 'basket', 'parade') else 7), d, 1100, .5), s-.3, .075, .5)
LUL = [74, 77, 81, 80, 77, 74, 73, 74, 70, 73, 77, 76, 73, 70, 69, 68]                                     # own tune, falling by half steps
q = .42; k = 0; t = .55
while t < D-1.6:
    n = next(x['n'] for x in reversed(E.S) if x['t0'] <= t); v = LUL[k % 16]; g = dict(shadow=.27, krampus=.0, beast=.14, shoes=.40, bed=.30, basket=.16, date=.26, parade=.0, eyes=.13, window=.34, cta=.27)[n]; sl = 1.0 if n != 'window' else 1.35
    if n == 'shoes': v = [77, 81, 84, 81, 86, 84, 81, 79][k % 8]
    if g and k % 8 not in (6,): put(A, broken(v), t, g, .4*math.sin(k)); put(A, broken(v), t+q*1.5, g*.22, -.6)
    k += 1; t += q*sl*(1 if k % 4 else 1.0)
for n in ('beast', 'basket', 'parade', 'cta'):                                                             # slow marching drums
    s, e = t0(n), nxt[n]; x = s+.1; j = 0
    while x < e-.2: put(A, drum(45 if j % 4 == 0 else 52, 1.3, 4.2), x, .62 if j % 4 == 0 else .34, .2*(-1)**j); x += .56 if n != 'parade' else .42; j += 1
for n in ('bed', 'eyes', 'window'):
    s, e = t0(n), nxt[n]; x = s+.35
    while x < e-.4: put(A, heart(), x, .85); x += .92

# ---- picture cues
w = whoosh(); put(FX, w/np.abs(w).max(), 0, .42); put(FX, drum(40, 2.8, 1.7), .03, 1.35); put(FX, cow(196, 3.2, 1), .03, .55); put(FX, cluster(50, 1.8), .02, .34)
def swell(t, n, g=.22): x = rev(broken(n, 1.1)); put(FX, x*np.linspace(0, 1, len(x)), t-1.1, g)
for i, s in enumerate(E.S[1:]): swell(s['t0']+.06, [73, 74, 77, 68, 70, 73, 69, 66, 74, 62][i % 10])
s = W_(1, 'something'); put(FX, riser(1.5), s-1.25, .30); put(FX, growl(1.7, 52), s+.15, .55, -.5); [put(FX, hoof(k), s-.1+k*.47, .75, -.7+k*.2) for k in range(5)]; [put(FX, rattle(k), s+k*.21+rnd.random()*.06, .28, -.6+k*.1) for k in range(9)]
s = t0('krampus'); [put(FX, scrape(.42, 1500+k*240, .55), s+.02+k*.05, .20, -.6+k*.4) for k in range(4)]; s = W_(2, 'krampus'); put(FX, drum(36, 3.0, 1.5), s, 1.5); put(FX, cluster(49, 2.2), s, .50); put(FX, cow(147, 3.4, 2), s, .60); put(FX, growl(1.6, 46), s+.15, .70); [put(FX, strings(x, 1.8, 2600, .9), s, .22, p) for x, p in ((61, -.5), (67, .5), (73, 0))]
s = W_(3, 'goat'); put(FX, drum(50, 1.6, 3), s, .9); put(FX, broken(86), s, .30); s = W_(3, 'demon'); put(FX, drum(38, 2.2, 2), s, 1.25); put(FX, cluster(54, 1.3), s, .34)
s = W_(3, 'dragging') if any(w_['w'].startswith('dragging') for w_ in E.L[3]['words']) else W_(3, 'chains')-.5; [put(FX, rattle(20+k), s-.1+k*.085+rnd.random()*.03, .50*(1-.02*k), -.9+k*.09) for k in range(20)]; put(FX, filt(rg.standard_normal(int(1.5*SR)), [180, 900], 'band')*np.sin(np.linspace(0, math.pi, int(1.5*SR))), s, .35)
s = t0('shoes'); [put(FX, mbox(x, 2.6), s+.12+k*.10, .24, (k-3)*.2) for k, x in enumerate((77, 81, 84, 89, 93))]; [put(FX, coin(k), W_(4, 'gifts')+k*.05, .16, rnd.uniform(-.7, .7)) for k in range(9)]
s = t0('bed'); put(FX, drum(40, 1.6, 3), s+.02, 1.0); put(FX, scrape(1.9, 300, 1.7), s+.4, .22, .4); s = W_(5, 'bells'); [put(FX, cow([233, 311, 208][k % 3], 2.8, 5+k), s-.12+k*.21, .50-.03*k, [-.6, .1, .7][k % 3]) for k in range(8)]
s = t0('basket'); put(FX, filt(rg.standard_normal(int(.5*SR)), [300, 1600], 'band')*np.exp(-T(.5)*5), s, .5); s = W_(6, 'birch'); [put(FX, filt(rg.standard_normal(int(.20*SR)), [1500, 9000], 'band')*np.sin(np.linspace(0, math.pi, int(.20*SR)))**2, s+k*.26, .55, .4*(-1)**k) for k in range(3)]; [put(FX, hoof(30+k), t0('basket')+.4+k*.56, .55, .1) for k in range(int((nxt['basket']-t0('basket'))/.56))]; s = W_(6, 'basket'); put(FX, drum(42, 2, 2.4), s, 1.0); s = W_(6, 'away'); put(FX, growl(1.4, 50), s-.1, .6); put(FX, riser(1.3), s-.6, .22)
s = t0('date'); [put(FX, pizz(70+k, .3), s+.05+k*.07, .42, -.6+k*.1) for k in range(12)]; [put(FX, filt(rg.standard_normal(int(.08*SR)), [300, 2200], 'band')*np.exp(-T(.08)*50), s+.05+k*.07, .55) for k in range(12)]; s = W_(7, 'christmas'); put(FX, scrape(.95, 190, 1.9), s-.75, .36); put(FX, drum(37, 2.6, 1.7), s+.02, 1.4); put(FX, cow(156, 3, 3), s+.02, .5); put(FX, cluster(49, 1.7), s+.02, .36)
s = t0('parade'); e = nxt['parade']; [put(FX, cow(rnd.choice((220, 262, 311, 349, 415)), 1.3, 40+k), s+.15+k*.21+rnd.random()*.05, .17, rnd.uniform(-.9, .9)) for k in range(int((e-s-.4)/.21))]
for k in range(int((e-s)*16)): c = filt(rg.standard_normal(700), [900, 4200], 'band')*np.exp(-np.arange(700)/90); put(FX, c, s+rnd.random()*(e-s), .06+.10*rnd.random()**3, rnd.uniform(-.6, .6))
s = W_(8, 'mask'); put(FX, drum(40, 2, 2.4), s, 1.0); put(FX, growl(1.2, 58), s, .45, .3)
s = W_(9, 'warning'); [put(FX, scrape(.30, 1700+k*250, .6), s-.42+k*.05, .20, .5-.4*k) for k in range(3)]; put(FX, drum(38, 2.6, 1.8), s, 1.3); put(FX, cluster(46, 1.6), s, .36)
s = W_(9, 'dark')-1.5; [put(FX, pizz(98-2*(k % 5), .3), s+k*.13, .20, rnd.uniform(-.9, .9)) for k in range(13)]; s = W_(9, 'finds'); put(FX, riser(1.8), s-1.6, .40); put(FX, drum(35, 3, 1.5), s+.25, 1.5); put(FX, cluster(47, 2.0), s+.25, .5); put(FX, growl(1.5, 44), s+.3, .7)
s = W_(10, 'bells'); [put(FX, cow([262, 196, 311][k % 3], 2.8, 60+k), s-.05+k*.34, .34-.02*k, .7-.2*k) for k in range(6)]; [put(FX, hoof(60+k), s+.5+k*.55, .5, .6-.2*k) for k in range(4)]
s = W_(10, 'santa')+.30; put(FX, filt(rg.standard_normal(int(.55*SR)), [250, 3800], 'band')*np.exp(-T(.55)*7), s-.02, .9); put(FX, drum(36, 3, 1.5), s+.16, 1.45); put(FX, cluster(50, 1.9), s+.16, .46); put(FX, growl(1.5, 48), s+.2, .6)
s = t0('cta'); put(FX, filt(rg.standard_normal(int(.8*SR)), [700, 5200], 'band')*np.sin(np.linspace(0, math.pi, int(.8*SR)))**2*.7, s, .32); put(FX, broken(81), W_(11, 'nice'), .40); s = W_(11, 'naughty'); put(FX, drum(40, 2, 2.2), s, 1.1); [put(FX, scrape(.36, 1400+k*220, .55), s+.05+k*.05, .20, .5) for k in range(4)]
for wd in ('comment', 'share'): put(FX, broken(86), W_(11, wd)+.05, .42); put(FX, pizz(62, .4), W_(11, wd)+.02, .6)
s = W_(12, 'save'); put(FX, drum(46, 1.4, 3.4), s, .9); put(FX, broken(81), s+.62, .4); s = W_(12, 'follow'); put(FX, pizz(74, .3), s+.73, .6); put(FX, cow(233, 2.8, 70), s+.75, .42); s = W_(12, 'legends'); put(FX, drum(37, 3, 1.5), s, 1.3); put(FX, cluster(50, 1.8), s, .36); put(FX, cow(147, 3.4, 71), s+.02, .55); put(FX, growl(1.2, 46), s+.9, .5)
def reverb(x, sec, wet):
    n = int(sec*SR); o = np.zeros_like(x)
    for c in range(2): ir = filt(np.random.default_rng(c).standard_normal(n), 5200)*np.exp(-np.arange(n)/SR*6.2/sec); ir[:int(.012*SR)] = 0; ir /= np.sqrt((ir**2).sum()); o[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x+o*wet
M = reverb(A, 3.4, .50)*.62+reverb(FX, 3.0, .44)*.62
V = np.zeros(N); import soundfile as sf
for l in E.L:
    v, sr = sf.read(f'/home/claude/work/rit/{E.KEY}/l{l["i"]}.wav'); v = signal.resample_poly(v, SR, sr); i = int(l['t0']*SR); k = min(len(v), N-i); V[i:i+k] += v[:k]
V = filt(V, 75, 'high')
act = np.abs(V) > .02; V *= .16/np.sqrt((V[act]**2).mean()); env = filt(np.abs(V), 9, 'low', 1); env = np.maximum.accumulate(np.stack([env]), 0)[0]; hold = signal.lfilter([1], [1, -math.exp(-1/(SR*.28))], np.maximum(env-.012, 0)); duck = 1-.68*np.clip(hold/np.percentile(hold[hold > 0], 40), 0, 1); duck = filt(duck, 5, 'low', 1)
def rms(x): return math.sqrt((x**2).mean())
lo = np.stack([filt(M[:, c], 115) for c in (0, 1)], 1); M = M-.70*lo; M = np.stack([filt(M[:, c], 38, 'high') for c in (0, 1)], 1); hb = np.stack([filt(M[:, c], 160, 'high') for c in (0, 1)], 1); M *= .058/rms(hb); M *= duck[:, None]; fade = np.minimum(1, (D-np.arange(N)/SR)/.9); mix = M*fade[:, None]+V[:, None]; mix = np.tanh(mix*1.05)/1.05; mix /= max(1, np.abs(mix).max()/.97)
va = act; print('voice/music dB while speaking', round(20*math.log10(rms(V[va])/rms((M.mean(1))[va])), 1), 'len', round(D, 2))
wavfile.write('/home/claude/work/out/krampus_mix.wav', SR, (mix*32767).astype(np.int16))
