"""music and sound cues of this reel. Automatic version; change MOOD and add your own cues so that no two videos sound the same"""
from synth import *
# ---------------- MOOD: root notes per scene, scale of the tune, step length, instruments
SCALES = dict(dark=(0, 1, 3, 5, 6, 8, 11), sad=(0, 2, 3, 5, 7, 8, 10), ancient=(0, 1, 4, 5, 7, 8, 10), wonder=(0, 2, 4, 6, 7, 9, 11), cold=(0, 2, 3, 6, 7, 8, 11))
MOOD = dict(scale=SCALES[rnd.choice(list(SCALES))], key=rnd.choice((36, 37, 38, 39, 40, 41)), step=rnd.choice((.36, .40, .44, .48)), lead=rnd.choice((mbox, broken, pizz)), pad=rnd.choice((strings, choir)))
A, FX = np.zeros((N, 2)), np.zeros((N, 2)); sc, key, step, lead, pad = (MOOD[k] for k in ('scale', 'key', 'step', 'lead', 'pad')); names = [s['n'] for s in E.S]; roots = [0, -2, -4, 1, -5, 3, -1, -3]
for i, s in enumerate(E.S):                                               # bed
    a, b = s['t0'], s['t1']; d = round(b-a+1., 2); r = key+roots[i % 8]; put(A, drone(r, d, i % 3), a-.4, .9); put(A, drone(r+12, d, (i+1) % 3), a-.4, .35, .3)
    for q, p in ((3, -.5), (7, .5)): put(A, pad(r+24+q, d) if pad is choir else strings(r+24+q, d, 1100, .4), a-.3, .10, p)
    x = a+.15; j = 0                                                      # pulse: heart, slow drum or none
    while i % 3 and x < b-.3: put(A, heart() if i % 3 == 1 else drum(46 if j % 4 == 0 else 54, 1.3, 4.2), x, .7 if i % 3 == 1 else (.55 if j % 4 == 0 else .3), .2*(-1)**j); x += .92 if i % 3 == 1 else step*1.5; j += 1
walk = 4; t = .5; k = 0                                                   # the tune: a small melody that keeps coming back
motif = [rnd.choice((-2, -1, -1, 1, 1, 2, 3)) for _ in range(8)]
while t < D-1.6:
    walk = max(0, min(13, walk+motif[k % 8]*(1 if (k//8) % 2 else -1))); n = key+36+sc[walk % 7]+12*(walk//7)
    if k % 8 != 6: put(A, lead(n), t, .30, .4*math.sin(k)); put(A, lead(n), t+step*1.5, .07, -.6)
    k += 1; t += step
# ---------------- cues on the picture
w = whoosh(); put(FX, w/np.abs(w).max(), 0, .42); put(FX, drum(40, 2.8, 1.7), .03, 1.3); put(FX, cluster(key+13, 1.8), .02, .25)      # the only whoosh of the reel
for i, s in enumerate(E.S[1:]): x = rev(mbox(key+36+sc[i % 7], 1.1)); put(FX, x*np.linspace(0, 1, len(x)), s['t0']+.06-1.1, .22); put(FX, drum(42, 1.6, 3), s['t0']+.05, .7)
for l in E.L:
    for q in l['words']:
        if q['k']: put(FX, drum(44, 1.4, 3.4), q['t0'], .55); put(FX, mbox(key+48+sc[len(q['w']) % 7]), q['t0'], .22, rnd.uniform(-.5, .5))
for q in (x for x in E.L[-1]['words'] if x['w'].lower().strip('.,!?') in ('save', 'follow')): put(FX, pizz(74, .3), q['t0']+.63, .6); put(FX, mbox(key+48), q['t0']+.65, .4)
finish(A, FX)
