"""shared look of a reel: lettering, icons, transitions, animated captions, focus pulls and film look. Scenes live in eng.py"""
import sys
from core import *
import core, inspect, vec, vec9
from vec9 import *
from vec9 import *
_src = inspect.getsource(vec.icon).replace('def icon(', 'def icon9(').replace('(1, .97, .82, a)', '(1, .93, .88, a)').replace('(.99, .80, .42, a)', '(.90, .20, .15, a)').replace('(.80, .48, .16, a)', '(.45, .02, .04, a)').replace('.20, .03, .06, a', '.06, 0, .01, a'); exec(_src)
TIT, SUB, BODY, KWF, ACC = 'Playfair Display', 'Italiana', 'Barlow Condensed SemiBold', 'Playfair Display', 'gold'   # change all of these in every video
GR = dict(gold=[(0, (1, .97, .82)), (.36, (.99, .84, .50)), (.52, (.78, .50, .20)), (.60, (1, .92, .66)), (1, (.70, .44, .16))],
          jade=[(0, (.92, 1, .96)), (.36, (.48, .92, .76)), (.52, (.10, .46, .38)), (.60, (.66, 1, .88)), (1, (.08, .40, .34))],
          violet=[(0, (.98, .94, 1)), (.36, (.78, .62, 1)), (.52, (.36, .18, .62)), (.60, (.90, .80, 1)), (1, (.30, .14, .54))],
          red=[(0, (1, .80, .70)), (.34, (.96, .24, .17)), (.52, (.62, .03, .05)), (.60, (1, .42, .30)), (1, (.48, .01, .03))],
          ice=[(0, (1, 1, 1)), (.36, (.78, .92, .99)), (.52, (.36, .56, .68)), (.60, (.90, .98, 1)), (1, (.36, .54, .66))],
          bone=[(0, (1, .98, .92)), (.38, (.94, .88, .78)), (.52, (.62, .54, .46)), (.60, (.98, .94, .86)), (1, (.60, .50, .42))])
def ftext(cr, s, x, y, sz, f=None, g=None, a=1., ext=8, track=0, sheen=None, glow=0., center=True, bold=False):
    """big gothic lettering: extruded, light-edged"""
    f = f or TIT; g = g or ACC; face(cr, f, sz, bold); ws = [adv(cr, c) for c in s]; tw = sum(ws)+track*(len(s)-1); x0 = x-tw/2 if center else x
    def path():
        q = x0
        for c, w in zip(s, ws): cr.move_to(q, y); cr.text_path(c); q += w+track
    if glow > 0:
        for k in (46, 28, 14): path(); cr.set_line_join(1); cr.set_line_width(k); cr.set_source_rgba(*GR[g][1][1], .09*glow*a); cr.stroke()
    for k in range(ext, 0, -1): cr.save(); cr.translate(k*.4, k); path(); cr.set_source_rgba(.10, .0, .015, a) if g != 'ice' else cr.set_source_rgba(.01, .03, .06, a); cr.fill(); cr.restore()
    path(); cr.set_source(lin(0, y-sz*.72, 0, y+sz*.14, [(o, (*c, a)) for o, c in GR[g]])); cr.fill_preserve(); cr.set_line_width(max(1.2, sz*.010)); cr.set_source_rgba(1, .90, .84, .55*a); cr.stroke()
    if sheen is not None and -.2 < sheen < 1.2:
        cr.save(); path(); cr.clip(); c = x0+tw*sheen; cr.set_source(lin(c-70, y-40, c+70, y, [(0, (1, 1, 1, 0)), (.5, (1, 1, 1, .85*a)), (1, (1, 1, 1, 0))])); cr.paint(); cr.restore()
    cr.new_path(); return x0, tw
def label(cr, s, x, y, sz=34, a=1., tr=8, col=(.94, .90, .84), f=None, center=True, n=None):
    f = f or BODY
    face(cr, f, sz); w = sum(adv(cr, c) for c in s)+tr*(len(s)-1); q = x-w/2 if center else x
    for c in s[:n]: cr.move_to(q, y); cr.text_path(c); cr.set_source_rgba(0, 0, 0, .7*a); cr.set_line_width(7); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgba(*col, a); cr.fill(); q += adv(cr, c)+tr
    return w
def shade(im, f, sc=2, blur=5., k=.86, dep=None, thr=0., soft=14., tint=(10, 3, 2), rim=None):
    """paint silhouettes at half size, soften them, lay them over the drawing as a cast shadow"""
    s, cr = surf(W//sc, H//sc); cr.scale(1/sc, 1/sc); f(cr); a0 = arr(s)[..., 3]; a = cv2.GaussianBlur(a0, (0, 0), blur) if blur else a0; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); m = cv2.convertScaleAbs(a, alpha=k); L_ = cv2.merge([cv2.convertScaleAbs(m, alpha=c/255) for c in tint]+[m]); over(im, np.ascontiguousarray(L_), dep, thr, soft)
    if rim: q = cv2.subtract(a0, cv2.GaussianBlur(np.roll(a0, 5, 0), (0, 0), 3.2)); q = cv2.resize(cv2.GaussianBlur(q, (0, 0), .9), (W, H)); over(im, np.ascontiguousarray(cv2.merge([cv2.convertScaleAbs(q, alpha=c/255*k) for c in rim]+[cv2.convertScaleAbs(q, alpha=.5*k)])), dep, thr, soft)
def fogbank(im, t, a=.5, y0=.35, col=(96, 74, 52), sp=40, seed=1):
    n = cache(f'fog{seed}', lambda: (np.clip(sum(cv2.resize(np.random.default_rng(seed*9+g).random((max(3, int(g*1.2)), g*2)).astype(np.float32), (W, H//2), interpolation=cv2.INTER_CUBIC)*q for g, q in ((3, 1.), (6, .6), (13, .35), (28, .2)))/2.15*2.1-.62, 0, 1)*255).astype(np.uint8))
    n = np.concatenate([n, n[:, ::-1]], 1); o = int(t*sp) % W; yy = cache(f'fy{y0}', lambda: np.repeat((np.clip((np.linspace(0, 1, H//2)-y0)/.4, 0, 1)*255).astype(np.uint8)[:, None], W, 1)); m = cv2.multiply(n[:, o:o+W], yy, scale=a/255); m = cv2.resize(m, (W, H)); over(im, np.ascontiguousarray(cv2.merge([cv2.convertScaleAbs(m, alpha=c/255) for c in col]+[m])))
def embers(im, t, n=140, src=None, a=1., seed=0):
    F = []
    for i in range(n):
        r = random.Random(i+seed*999); per = r.uniform(1.6, 3.6); q = ((t+r.uniform(0, 4))/per) % 1; x0 = r.uniform(0, W) if src is None else src[0]+r.uniform(-src[2], src[2]); y0 = H+40 if src is None else src[1]
        F.append((x0+80*math.sin(q*5+i)*q+40*q, y0-q*r.uniform(700, 1900)*(1 if src is None else .5), r.uniform(1.6, 5.4)*(1-.5*q), 255, a*(1-q)**.8*min(1, q*9)*(.5+.5*math.sin(t*15+i)**2), 30, 110, 255))
    parts(im, np.array(F, np.float32))
def split(im, k):
    """colour split on the hits"""
    k = int(k)
    if k < 1: return im
    o = im.copy(); o[:, k:, 2] = im[:, :-k, 2]; o[:, :-k, 0] = im[:, k:, 0]; return o
def glass(n):
    def mk():
        m = np.zeros((SH, SW), np.uint8); [cv2.fillPoly(m, [np.int32([(u*SW, v*SH) for u, v in p])], 255, cv2.LINE_AA) for p in CAM[n+'_glass']]; d = float(np.median(ill(n)['depth'][m > 128]))/255; return cv2.GaussianBlur(m, (0, 0), 2.2), d
    m, d = cache('gl_'+n, mk); return pin(m, d)[0]
def behind(im, gm, f, blur=2., k=.92, tint=(12, 5, 6), sc=2):
    """a silhouette standing outside, seen only through the glass"""
    s, cr = surf(W//sc, H//sc); cr.scale(1/sc, 1/sc); f(cr); a = arr(s)[..., 3]; a = cv2.GaussianBlur(a, (0, 0), blur) if blur > .3 else a; a = cv2.multiply(cv2.resize(a, (W, H)), gm, scale=k/255); over(im, np.ascontiguousarray(cv2.merge([cv2.convertScaleAbs(a, alpha=c/255) for c in tint]+[a])))
def through(im, gm, f):
    s, cr = surf(); f(cr); over(im, np.ascontiguousarray(cv2.multiply(arr(s), cv2.merge([gm]*4), scale=1/255)))
def dark(im, k): return cv2.convertScaleAbs(im, alpha=clamp(k, 0, 1.6))
def G(n, d): return CAM.get(n, d)
FL = lambda t, a=.1: 1+a*math.sin(t*9.1)+a*.6*math.sin(t*21)+a*.4*math.sin(t*37)
# ------------------------------------------------------------------ helpers any scene can use
def said(w, d=0., nth=0):
    """time at which a word is spoken anywhere in the reel, or None"""
    c = [q for l in L for q in l['words'] if q['w'].lower().strip('.,!?') == w.lower()]; return c[nth]['t0']+d if len(c) > nth else None
def tint(p):
    """accent colour of the look as rgb"""
    return GR[ACC][1][1]
def icon2(cr, kind, x, y, s, a):
    """comment / share / save / follow icon in the accent colour"""
    global _ic
    if _ic is None:
        q = GR[ACC]; f = lambda c: '('+', '.join(f'{v:.2f}' for v in c)+', a)'; _ic = {}
        exec(inspect.getsource(vec.icon).replace('def icon(', 'def _icon(').replace('(1, .97, .82, a)', f(q[0][1])).replace('(.99, .80, .42, a)', f(q[1][1])).replace('(.80, .48, .16, a)', f(q[2][1])), vars(vec) | {}, _ic)
    _ic['_icon'](cr, kind, x, y, s, a)
_ic = None
def pill(cr, t, y, tx, tx2, tt, press=.65, w=560):
    """button that pops up at tt and is tapped `press` seconds later"""
    if t < tt-.12: return
    q = back((t-tt+.12)/.4, 1.5); d = t > tt+press; pr = clamp((t-tt-press+.12)/.12)-clamp((t-tt-press)/.2); z = q*(1-.10*pr); cr.save(); cr.translate(540, y); cr.scale(z, z); h = 142; r = h/2; G_ = GR[ACC]
    cr.new_sub_path(); cr.arc(w/2-r, 0, r, -math.pi/2, math.pi/2); cr.arc(-w/2+r, 0, r, math.pi/2, 1.5*math.pi); cr.close_path(); cr.set_source(lin(-w/2, -r, w/2, r, [(0, (.10, .09, .12)), (1, (.03, .03, .05))] if d else [(0, tuple(.80*v for v in G_[1][1])), (.5, tuple(.86*v for v in G_[1][1])), (1, G_[2][1])])); cr.fill_preserve(); cr.set_line_width(4.5); cr.set_source_rgb(*G_[0][1]); cr.stroke()
    face(cr, BODY, 66); s_ = tx2 if d else tx; xx = -(sum(adv(cr, c) for c in s_)+6*(len(s_)-1))/2
    for c in s_: cr.move_to(xx, 23); cr.set_source_rgb(*(G_[0][1] if d else (.05, .04, .07))); cr.show_text(c); xx += adv(cr, c)+6
    cr.restore()
    if 0 < t-tt-press < .6: qq = (t-tt-press)/.6; [glint(cr, 540+math.cos(i*.785)*(270+150*qq), y+math.sin(i*.785)*(84+130*qq), 46*(1-qq), 1-qq, G_[0][1]) for i in range(8)]
def autofocus(n):
    """rack focus: far to the main figure, then a slow breathe. Overrule with "focus": {"scene": [[t, depth 0..1, blur]]} in cams.json"""
    k = 'af_'+n
    if k not in core._c:
        try: d = ill('k_'+n)['depth'][int(SH*.25):int(SH*.70):8, int(SW*.25):int(SW*.75):8]; f = float(np.percentile(d, 65))/255
        except Exception: f = .6
        core._c[k] = [(0, .05 if f > .5 else 1., .9), (.9, f, .30), (9, f, .42)]
    return core._c[k]
# ------------------------------------------------------------------ transitions: a new one on every cut
TR = {}; TDUR = dict(claws=.62, smoke=.60, wick=.60, blackout=.42, drag=.42, shutters=.55, burn=.70, fog=.70, blink=.44, drip=.72)
CYCLE = ['smoke', 'burn', 'shutters', 'fog', 'drag', 'wick', 'blink', 'smoke', 'burn', 'drag']     # claws, drip, blackout are for horror
FOCUS = {}; STREAK = {}; SC = {}; AUTO = [None]
def scene(n):
    if n not in SC: SC[n] = AUTO[0](n)
    return SC[n]
def mixmask(A, B, M): o = np.empty_like(A); K.mixm(P(o), P(np.ascontiguousarray(A)), P(np.ascontiguousarray(B)), P(np.ascontiguousarray(M)), W*H); return o
def edge(M, col, sig, gain): e = cv2.subtract(cv2.GaussianBlur(cv2.dilate(M, np.ones((5, 5), np.uint8)), (0, 0), sig), cv2.erode(M, np.ones((3, 3), np.uint8))); e = cv2.resize(e, (W, H)); return cv2.merge([cv2.convertScaleAbs(e, alpha=c/255*gain) for c in col])
def transition(kind, A, B, u, dep, t):
    e = eio(u); a = math.sin(u*math.pi)
    if kind == 'claws': M = claws(u, 3); return cv2.add(mixmask(A, warp(B, 1.18-.18*eout(u), 540, 760), cv2.resize(M, (W, H))), edge(M, (40, 40, 255), 5, 1.2*(1-u)))
    if kind == 'smoke': return masked(cv2.addWeighted(A, 1, A, 0, 0), B, cache('n5', lambda: noise(5)), u, .16, (70, 60, 200), .7)
    if kind == 'wick': 
        d = cache('wk', lambda: (lambda q: (q-q.min())/np.ptp(q))(np.hypot((np.arange(W//2)[None]-W*.30)/W*2, (np.arange(H//2)[:, None]-H*.22)/H*2.6).astype(np.float32)+.55*noise(6))); return masked(A, B, d, u, .12, (90, 180, 255), 1.5)
    if kind == 'blackout': q = 0. if u > .34 and u < .60 else 1.; q *= .25 if int(u*24) % 3 == 1 else 1.; return dark(A if u < .45 else B, q)
    if kind == 'drag':
        o = e; dx, dy = int(o*W), int(o*H*.35); c = np.zeros_like(A); x = int(-W*o); M1 = np.float32([[1, 0, -o*W*1.0], [0, 1, o*330]]); M2 = np.float32([[1, 0, (1-o)*W], [0, 1, -(1-o)*330]]); c = cv2.warpAffine(A, M1, (W, H), borderMode=cv2.BORDER_REFLECT); b = cv2.warpAffine(B, M2, (W, H), borderMode=cv2.BORDER_REFLECT); s_ = int((1-o)*W); c[:, s_:] = b[:, s_:]; k = int(1+130*a) | 1
        if k > 3: ker = np.zeros((k, k), np.float32); cv2.line(ker, (0, int(k*.35)+k//4), (k-1, k//4), 1); c = cv2.filter2D(cv2.resize(c, (W//2, H//2)), -1, ker/ker.sum()); c = cv2.resize(c, (W, H))
        return c
    if kind == 'shutters':
        o = B.copy(); n = 6; h = H//n
        for i in range(n):
            q = clamp(u*1.7-i*.12)
            if q < 1: k = max(1, int(h*(1-eio(q)))); y = i*h; st = cv2.convertScaleAbs(cv2.resize(A[y:y+h], (W, k)), alpha=1-.75*q); y2 = y+(h-k)//2; o[y:y+h] = cv2.convertScaleAbs(o[y:y+h], alpha=.35+.65*q); o[y2:y2+k] = st
        return o
    if kind == 'burn': return masked(A, B, cache('n7', lambda: .62*noise(7)+.38*noise(17)), u, .045, (24, 110, 255), 2.4)
    if kind == 'fog':
        s_ = cv2.addWeighted(A, 1-clamp((u-.3)/.4), B, clamp((u-.3)/.4), 0); n = cache('n8', lambda: (np.clip(cv2.resize(noise(8), (W, H))*1.5-.2, 0, 1)*255).astype(np.uint8)); n = np.ascontiguousarray(np.concatenate([n[:, ::-1], n], 1)[:, W-int(u*420):2*W-int(u*420)]); m = cv2.convertScaleAbs(n, alpha=a**.8); L_ = np.ascontiguousarray(cv2.merge([cv2.convertScaleAbs(m, alpha=.72), cv2.convertScaleAbs(m, alpha=.60), cv2.convertScaleAbs(m, alpha=.46), m])); s_ = np.ascontiguousarray(s_); over(s_, L_); return s_
    if kind == 'blink':
        s_ = A if u < .5 else B; o = abs(u-.5)*2; o = eio(o); M = np.zeros((H//2, W//2), np.uint8); cv2.ellipse(M, (W//4, H//4), (int(W*.62), max(1, int(H*.36*o))), 0, 0, 360, 255, -1); M = cv2.GaussianBlur(M, (0, 0), 3+16*o); 
        if o > .985: return s_
        return cv2.multiply(s_, cv2.merge([cv2.resize(M, (W, H))]*3), scale=1/255)
    if kind == 'drip': M = drips(u, 2); M2 = drips(clamp(u*1.0-.10), 2); red = np.full_like(A, (14, 4, 70)); return mixmask(mixmask(A, red, cv2.resize(M, (W, H))), B, cv2.resize(M2, (W, H)))
    return cv2.addWeighted(A, 1-u, B, u, 0)
# ------------------------------------------------------------------ captions
STY = ['stamp', 'shiver', 'type', 'claw', 'fogin', 'hang', 'glitch', 'sink']
def chunks():      # C[i]['y'] can be changed per caption (default 1462) to keep words off faces
    C = []
    for l in L:
        cur = []; n = 0
        for i, w in enumerate(l['words']):
            cur.append(w); n += len(w['w'])+1; left = len(l['words'])-i-1
            if (w['w'][-1] in ',.!?' and n > 9) or (n > 25 and left > 1) or left == 0: C.append(cur); cur = []; n = 0
    for i, c in enumerate(C): c_end = C[i+1][0]['t0']-.06 if i+1 < len(C) else D+1; C[i] = dict(w=c, t0=c[0]['t0']-.08, t1=min(c_end, c[-1]['t1']+1.2), st=STY[i % len(STY)])
    return C
CH = chunks() if L else []
def caption(cr, t):
    c = next((c for c in CH if c['t0'] <= t < c['t1']), None)
    if not c: return False
    ws = c['w']; M = []; BS, KS = 64, 96
    for w in ws: face(cr, KWF if w['k'] else BODY, KS if w['k'] else BS); M.append(adv(cr, w['w'])+(46 if w['k'] else 0))
    face(cr, BODY, BS); sp = adv(cr, ' ')*1.75; rows = [[]]; x = 0
    for i, m in enumerate(M):
        if x+m > 860 and rows[-1]: rows.append([]); x = 0
        rows[-1].append(i); x += m+sp
    out = clamp((c['t1']-t)/.12); st = c['st']
    for r, row in enumerate(rows):
        y = c.get('y', 1462)+(r-(len(rows)-1)/2)*102; x = 540-(sum(M[i] for i in row)+sp*(len(row)-1))/2
        for i in row:
            w = ws[i]; u = t-w['t0']+.07; k = w['k']; e = eout(u/.24)
            if u > 0:
                cr.save(); cr.translate(x+M[i]/2, y); a = clamp(u/.10)*out; b = back(u/.32, 2.2); n = None
                if st == 'stamp': z = 1+.9*(1-e); cr.scale(z, z)
                elif st == 'shiver': d = math.exp(-u*7); cr.translate(9*d*math.sin(u*70), 5*d*math.cos(u*61))
                elif st == 'type': n = int(len(w['w'])*clamp(u/.22)+.99)
                elif st == 'claw': cr.rectangle(-M[i]/2-20, -100, (M[i]+40)*eout(u/.26), 160); cr.clip()
                elif st == 'fogin': cr.scale(1.35-.35*e, 1.35-.35*e); a *= e
                elif st == 'hang': cr.translate(0, -78); cr.rotate(.34*math.exp(-u*4.5)*math.cos(u*13)*(1 if i % 2 else -1)); cr.translate(0, 78)
                elif st == 'glitch': d = u < .16; cr.translate((14 if int(u*60) % 2 else -14)*d, 0)
                elif st == 'sink': cr.translate(0, -44*(1-e)); cr.scale(1, .5+.5*e)
                if k: q = 1+.12*math.sin(clamp((u-.1)/.4)*math.pi); cr.scale(q, q); ftext(cr, w['w'][:n], 0, 10, KS, KWF, ACC, a, 6, 1, (u-.25)/.5, .5)
                else:
                    if st == 'glitch' and u < .16: cr.save(); cr.translate(8, 0); face(cr, BODY, BS); cr.move_to(-M[i]/2, 0); cr.set_source_rgba(1, .1, .1, .8*a); cr.show_text(w['w']); cr.restore()
                    face(cr, BODY, BS); cr.move_to(-M[i]/2, 0); cr.text_path(w['w'][:n]); cr.set_source_rgba(.01, 0, .01, .85*a); cr.set_line_width(9); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgba(.97, .97, .96, a); cr.fill()
                cr.restore()
            x += M[i]+sp
    return True
# ------------------------------------------------------------------ film look: focus pulls, anamorphic streaks, halation
# ------------------------------------------------------------------ film look
def cine(im, dep, n, t):
    if dep is not None:
        F = G('focus', {}).get(n) or FOCUS.get(n) or autofocus(n); f, a = F[-1][1:]
        for p, q in zip(F, F[1:]):
            if t < q[0]: u = eio((t-p[0])/(q[0]-p[0])); f = p[1]+(q[1]-p[1])*u; a = p[2]+(q[2]-p[2])*u; break
        d = cv2.resize(dep, (W//4, H//4), interpolation=cv2.INTER_AREA).astype(np.float32)/255; m = np.clip((np.abs(d-f)-.14)*2.6*a, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 3); sm = cv2.resize(im, (W//4, H//4), interpolation=cv2.INTER_AREA); ke = cache('bokeh', lambda: (lambda k: k/k.sum())(cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)).astype(np.float32))); bl = cv2.resize(cv2.filter2D(sm, -1, ke), (W, H), interpolation=cv2.INTER_LINEAR); M = cv2.resize((m*255).astype(np.uint8), (W, H)); o = np.empty_like(im); K.mixm(P(o), P(np.ascontiguousarray(im)), P(bl), P(M), W*H); im = o
    s8 = cv2.resize(im, (W//8, H//8), interpolation=cv2.INTER_AREA); br = cv2.subtract(s8, (150, 158, 168, 0)); st = cv2.blur(cv2.blur(br, (61, 1)), (31, 1)); st = cv2.multiply(st, STREAK.get(n, (2.4, 1.6, 1.4, 0))); ha = cv2.GaussianBlur(br, (0, 0), 3.5); ha = cv2.multiply(ha, (.10, .16, .95, 0)); return cv2.add(im, cv2.resize(cv2.add(st, ha), (W, H), interpolation=cv2.INTER_LINEAR))
# ------------------------------------------------------------------ frame
VIG = None
def frame(t, fi):
    global VIG
    if VIG is None:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; v = 1-.40*np.clip((y-.62)/.22, 0, 1)**1.3*(1-.35*np.clip((y-.86)/.14, 0, 1))-.30*np.clip((.14-y)/.14, 0, 1)-.26*np.abs(x)**4; VIG = np.ascontiguousarray((np.clip(v, 0, 1)*255).astype(np.uint8))
        g = np.random.default_rng(9).normal(0, 1, (700, 700)).astype(np.float32); frame.g = np.clip(cv2.GaussianBlur(g, (0, 0), .7)*11, -34, 34).astype(np.int8)
        q = np.arange(256)/255.; c = q+.075*np.sin((q-.5)*2*math.pi)*(q*(1-q)*4); lut = np.stack([c*.965+.030*(1-q)**3, c*.985+.010*(1-q)**3, np.clip(c*1.045-.004, 0, 1)]); frame.l = np.ascontiguousarray(np.clip(lut*255, 0, 255).astype(np.uint8))
    si = max(i for i, s in enumerate(S) if t >= s['t0'] or i == 0); s = S[si]; lt = t-s['t0']; im, dep = scene(s['n'])(lt, s['t1']-s['t0']); im = np.ascontiguousarray(im); im = cine(im, dep, s['n'], lt)
    kd = TR.get(s['n'], CYCLE[si % len(CYCLE)]); TD = TDUR.get(kd, .55)
    if si and lt < TD: p = S[si-1]; A, dA = scene(p['n'])(t-p['t0'], p['t1']-p['t0']); A = cine(A, dA, p['n'], t-p['t0']); im = transition(kd, A, np.ascontiguousarray(im), lt/TD, dep, t)
    if t < .55:                                                              # the single opening jerk + shake
        k = fi; SHX = [0, 34, -40, 26, -18, 12, -8, 5, -3, 1]; SHY = [0, -22, 18, -12, 9, -5, 3, -2, 1, 0]; dx = SHX[k]*1.5 if k < 10 else 0; dy = SHY[k]*1.5 if k < 10 else 0; im = warp(im, 1.05+.20*(1-eout(t/.35)), 540, 700, dx, dy); im = split(im, 10*(1-t/.3) if .03 < t < .3 else 0)
        if 0 < fi < 4: im = cv2.addWeighted(im, 1, np.full_like(im, (205, 225, 255)), .45*(1-fi/4), 0)
    cs, cr = surf(); shd = None
    if caption(cr, t): a = arr(cs); q = cv2.resize(a[..., 3], (W//8, H//8), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(cv2.dilate(q, np.ones((5, 9), np.uint8)), (0, 0), 4.5); shd = np.ascontiguousarray(cv2.resize(q, (W, H)))
    im = np.ascontiguousarray(im); r = random.Random(fi); K.finish(P(im), P(VIG), P(shd) if shd is not None else None, P(frame.g), 700, 700, r.randint(0, 699), r.randint(0, 699), P(frame.l), W, H)
    if shd is not None: over(im, arr(cs))
    return im
def sheet(ts, out, sc=.25, cols=6):
    fr = [cv2.resize(frame(t, int(round(t*FPS))), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for t in ts]
    while len(fr) % cols: fr.append(np.zeros_like(fr[0]))
    cv2.imwrite(out, np.vstack([np.hstack(fr[i:i+cols]) for i in range(0, len(fr), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
def render(a, b, out):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): ff.stdin.write(frame(i/FPS, i).tobytes()); (i % 90 == 0) and print(i, flush=True)
    ff.stdin.close(); ff.wait()
def main():
    if sys.argv[1] == 'sheet': sheet([float(x) for x in sys.argv[2].split(',')], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else .25, int(sys.argv[5]) if len(sys.argv) > 5 else 6)
    elif sys.argv[1] == 'times': print({s['n']: (round(s['t0'], 2), round(s['t1'], 2)) for s in S}, round(D, 2))
    else: render(int(sys.argv[2]), int(sys.argv[3]) if int(sys.argv[3]) > 0 else int(D*FPS), sys.argv[4])
