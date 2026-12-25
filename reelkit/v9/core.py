"""shared drawing engine for the Krampus reel"""
import sys, os, json, math, random, subprocess, ctypes, difflib, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/work/v8')
from vec import *
from numpy.ctypeslib import ndpointer
cv2.setNumThreads(2)
FPS = 30; SW, SH = 1344, 2352; B0 = H/SH; V8 = '/home/claude/work/v9'
K = ctypes.CDLL('/home/claude/work/v8/kern.so')
def P(a): return a.ctypes.data_as(ctypes.c_void_p)
def pal(st):
    x = np.linspace(0, 1, 1024); o = np.zeros((1024, 3), np.float32); ks = [s[0] for s in st]
    for k in range(3): o[:, k] = np.interp(x, ks, [s[1][2-k] for s in st])
    return np.clip(o, 0, 255).astype(np.uint8).copy()
PAL = dict(
    ice=pal([(0, (3, 5, 11)), (.14, (10, 17, 28)), (.36, (34, 54, 72)), (.60, (100, 130, 148)), (.82, (186, 208, 216)), (1, (244, 252, 255))]),
    steel=pal([(0, (3, 4, 8)), (.18, (14, 20, 32)), (.44, (56, 74, 92)), (.70, (142, 164, 178)), (1, (232, 242, 248))]),
    blood=pal([(0, (5, 2, 5)), (.16, (30, 5, 10)), (.38, (88, 10, 15)), (.62, (164, 28, 25)), (.84, (234, 122, 86)), (1, (255, 226, 200))]),
    bonep=pal([(0, (6, 5, 8)), (.18, (34, 28, 32)), (.42, (98, 82, 76)), (.68, (178, 156, 132)), (.88, (216, 198, 174)), (1, (232, 218, 198))]),
    hell=pal([(0, (5, 2, 5)), (.16, (30, 5, 10)), (.40, (104, 12, 14)), (.62, (204, 62, 22)), (.82, (250, 160, 60)), (1, (255, 240, 200))]),
    warm=pal([(0, (9, 5, 8)), (.18, (46, 20, 18)), (.42, (128, 66, 30)), (.66, (216, 146, 66)), (.86, (250, 206, 124)), (1, (255, 240, 204))]),
    leather=pal([(0, (10, 3, 5)), (.20, (44, 11, 14)), (.46, (104, 28, 24)), (.74, (184, 88, 52)), (.92, (244, 178, 118)), (1, (255, 226, 184))]),
    amber=pal([(0, (10, 5, 6)), (.2, (74, 26, 12)), (.45, (190, 92, 24)), (.7, (252, 180, 76)), (1, (255, 246, 214))]),
    mossy=pal([(0, (3, 7, 8)), (.2, (12, 28, 30)), (.45, (38, 74, 74)), (.7, (118, 156, 148)), (1, (226, 242, 232))]))
BG = dict(ice=(10, 4, 3), steel=(8, 4, 3), blood=(5, 2, 6), hell=(5, 2, 6), warm=(6, 4, 8), mossy=(8, 6, 3))      # BGR
FOGC = dict(ice=(66, 44, 24), steel=(58, 44, 32), blood=(18, 10, 52), hell=(16, 16, 60), warm=(22, 26, 48), mossy=(54, 50, 26))
CAM = json.load(open(V8+'/cams.json')) if os.path.exists(V8+'/cams.json') else {}
COL = {}
LC = dict(warm=(118, 200, 255), blood=(80, 96, 250), hell=(70, 130, 255))
_ill = {}
def ill(n):
    if n not in _ill:
        z = np.load(f'{V8}/{n}.npz'); _ill.clear() if len(_ill) > 3 else None
        _ill[n] = A = {k: np.ascontiguousarray(z[k]) for k in z.files}
        if os.path.exists(f'{V8}/{n}_w.npy'): A['wm'] = np.ascontiguousarray(np.load(f'{V8}/{n}_w.npy'))
        # colour floods the page outward from the light source
        lx, ly = CAM.get(n+'_light', CAM.get(n+'_pos', (.5, .45))); yy, xx = np.mgrid[0:SH//8, 0:SW//8].astype(np.float32); dd = np.hypot((xx*8/SW-lx)*.75, yy*8/SH-ly); nn = cv2.resize(np.random.default_rng(5).random((14, 8)).astype(np.float32), (SW//8, SH//8), interpolation=cv2.INTER_CUBIC)
        q = dd/dd.max()+.16*nn; q = (q-q.min())/np.ptp(q)*.88; A['pord'] = cv2.resize((q*255).astype(np.uint8), (SW, SH), interpolation=cv2.INTER_LINEAR)
    return _ill[n]
def keycam(keys, t):
    """keys [(t, fx, fy, zoom)] with soft in-out moves between them"""
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = eio((t-a[0])/(b[0]-a[0])); return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*u))
    return keys[-1][1:]
def drawill(n, palette, t, keys, light, lp=1., pp=1., amb=.42, kd=.95, em=0., fog=.30, seed=0., R=900., lz=300., linek=.35, par=.10, dk=1., orb=None):
    A = ill(n); out = np.empty((H, W, 3), np.uint8); dep = np.empty((H, W), np.uint8)
    def one(tt, o):
        fx, fy, z = keycam(keys, tt); fx += .0035*math.sin(tt*1.1+seed)+.002*math.sin(tt*2.3+seed*3); fy += .0025*math.cos(tt*.9+seed)+.0015*math.sin(tt*2.0)
        z = max(z, 1.085); s = z*B0; hw = W/2/s/SW; hh = H/2/s/SH                       # keep the page inside the frame
        fx = clamp(fx, min(.5, hw+.026), max(.5, 1-hw-.026)); fy = clamp(fy, min(.5, hh+.020), max(.5, 1-hh-.020))
        tx = (fx-.5)*SW*par*2+26*math.sin(tt*.8+seed); ty = (fy-.5)*SH*par+12*math.cos(tt*.6+seed)
        ox_, oy_ = orb(tt) if orb else (0, 0); tx += ox_; ty += oy_; k3 = dk(tt) if callable(dk) else dk
        lx, ly = light(tt) if callable(light) else light
        p = np.array([fx*SW, fy*SH, s, tx, ty, k3*(.10+.30*(z-1)), lp, pp*1.30, lx*SW, ly*SH, lz, amb, kd, em, *LC.get(palette, (240, 222, 196)), *BG[palette], fog, *FOGC[palette], linek, tt+seed*7, R], np.float32)
        drawill.pr = (fx*SW, fy*SH, s, tx, ty, k3*(.10+.30*(z-1)))
        K.illus(P(A['tone']), P(A['line']), P(A['order']), P(A['pord']), P(A['depth']), P(A['nrm']), P(A['wm']) if 'wm' in A else None, P(PAL[COL[n][0]]) if n in COL else None, P(PAL[COL[n][1]]) if n in COL else None, SW, SH, P(p), P(PAL[palette]), P(o), P(dep), W, H)
        return fx, fy, z
    c0 = keycam(keys, t); c1 = keycam(keys, t+.02); o0 = orb(t) if orb else (0, 0); o1 = orb(t+.02) if orb else (0, 0); sp = abs(o1[0]-o0[0])*.5+(abs(c1[0]-c0[0])*SW+abs(c1[1]-c0[1])*SH)*c0[2]*B0+abs(c1[2]/c0[2]-1)*620
    if sp > 7:                                                  # true motion blur on the fast moves
        nb = int(clamp(sp/5, 3, 9)) | 1; acc = np.zeros((H, W, 3), np.uint16)
        for q in np.linspace(-.014, .014, nb): one(t+q, out); acc += out
        out = (acc//nb).astype(np.uint8); one_cam = c0
    else: one_cam = one(t, out)
    return out, dep, one_cam
def pin(mask, d):
    """warp a page-space mask of a figure standing at depth d into the frame"""
    fx, fy, s, tx, ty, dz = drawill.pr; sc = s*(1+dz*(d-.5)); ox = W/2-(fx+tx*(d-.5)*2)*sc; oy = H/2-(fy+ty*(d-.5)*2)*sc
    return cv2.warpAffine(mask, np.array([[sc, 0, ox], [0, sc, oy]], np.float32), (W, H), flags=cv2.INTER_AREA), sc, ox, oy
def toscreen(cam, u, v):
    s = cam[2]*B0; return (W/2+(u-cam[0])*SW*s, H/2+(v-cam[1])*SH*s)
def over(im, a, dep=None, thr=0., soft=10., al=1.):
    K.over(P(im), P(a), a.strides[0], P(dep) if dep is not None else None, ctypes.c_float(thr), ctypes.c_float(soft), ctypes.c_float(al), W, H)
def parts(im, F, dep=None):
    F = np.ascontiguousarray(F, np.float32)
    if len(F): K.parts(P(im), P(dep) if dep is not None else None, P(F), len(F), W, H)
rs = np.random.default_rng(11)
SN = rs.random((420, 6)).astype(np.float32); DU = rs.random((190, 6)).astype(np.float32)
def snow(im, t, dep=None, n=420, cam=(0, 0), a=1., wind=34.):
    q = SN[:n]; z = q[:, 2]**2.2; r = 1.5+z*8.5; v = 95+z*330
    x = (q[:, 0]*W*1.2+wind*(1+2*z)*t+22*np.sin(t*(.6+q[:, 3])+q[:, 4]*6.28)-cam[0]*(.3+z)) % (W+120)-60; y = (q[:, 1]*H+v*t-cam[1]*(.3+z)) % (H+80)-40
    al = a*(.34+.55*(1-z))*(1-.55*z); F = np.stack([x, y, r, 40+z*225, al, np.full(n, 255), np.full(n, 240), np.full(n, 226)], 1); parts(im, F, dep)
def dust(im, t, n=150, a=1., up=26., col=(120, 205, 255)):
    q = DU[:n]; z = .3+q[:, 2]; x = (q[:, 0]*W+26*np.sin(t*(.3+q[:, 3]*.6)+q[:, 4]*6.28)+10*t*z) % W; y = (q[:, 1]*H-up*t*z*1.4) % H
    al = a*(.25+.75*np.clip(np.sin(t*(1+2*q[:, 3])+q[:, 5]*6.28), 0, 1))*.8; F = np.stack([x, y, 1.6+3.6*q[:, 5]*z, np.full(n, 255.), al, np.full(n, col[0]), np.full(n, col[1]), np.full(n, col[2])], 1); parts(im, F)
def twinkle(im, n, cam, t, k=60, size=1., a=1.):
    s, cr = surf()
    for i, (px, py) in enumerate(ill(n)['pk'][:k]):
        x, y = toscreen(cam, px/SW, py/SH)
        if not (-20 < x < W+20 and -20 < y < H+20): continue
        q = max(0, math.sin(t*(1.6+(i*37 % 10)/6)+i*2.4))**3
        if q > .05: glint(cr, x, y, (13+26*((i*53) % 10)/10)*size*cam[2]*(.5+.5*q), q*a)
    over(im, arr(s))
def glows(im, n, cam, t, al=1.):
    G = CAM.get(n+'_glows', [])                                               # lit windows / lanterns: warm flicker
    if not G: return
    s, cr = surf()
    for i, (u, v, r) in enumerate(G):
        x, y = toscreen(cam, u, v); R = r*W*cam[2]; f = al*(.80+.14*math.sin(t*7+i*2.1)+.08*math.sin(t*17+i))
        cr.set_source(rad(x, y, R, [(0, (1, .80, .40, .62*f)), (.30, (1, .60, .22, .34*f)), (1, (1, .40, .10, 0))])); cr.rectangle(x-R, y-R, 2*R, 2*R); cr.fill()
    over(im, arr(s))
def bloom(im, k=1.):
    sm = cv2.resize(im, (W//4, H//4), interpolation=cv2.INTER_AREA); br = cv2.subtract(sm, (92, 104, 116, 0))
    b1 = cv2.GaussianBlur(br, (0, 0), 3.2); b2 = cv2.resize(cv2.GaussianBlur(cv2.resize(br, (W//12, H//12), interpolation=cv2.INTER_AREA), (0, 0), 5), (W//4, H//4), interpolation=cv2.INTER_CUBIC)
    g = cv2.addWeighted(b1, .55*k, b2, .75*k, 0); return cv2.add(im, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR))
# ------------------------------------------------------------------ type helpers
def face(cr, f, sz, bold=False): cr.select_font_face(f, 0, 1 if bold else 0); cr.set_font_size(sz)
def adv(cr, s): return cr.text_extents(s)[4]
def goldtext(cr, s, x, y, sz, f='Cinzel Decorative', bold=True, a=1., ext=7, track=0, center=True, sheen=None):
    face(cr, f, sz, bold); ws = [adv(cr, c) for c in s]; tw = sum(ws)+track*(len(s)-1); x0 = x-tw/2 if center else x
    def path():
        q = x0
        for c, w in zip(s, ws): cr.move_to(q, y); cr.text_path(c); q += w+track
    if ext:
        for k in range(ext, 0, -1):
            cr.save(); cr.translate(k*.35, k); path(); cr.set_source_rgba(.30-.02*k, .11, .05, a); cr.fill(); cr.restore()
    path(); cr.set_source(lin(0, y-sz*.78, 0, y+sz*.08, [(0, (1, .97, .82, a)), (.38, (.99, .82, .46, a)), (.52, (.80, .50, .18, a)), (.60, (1, .90, .62, a)), (1, (.86, .56, .22, a))])); cr.fill()
    if sheen is not None and -.2 < sheen < 1.2:
        cr.save(); path(); cr.clip(); c = x0+tw*sheen; cr.set_source(lin(c-60, y-40, c+60, y, [(0, (1, 1, 1, 0)), (.5, (1, 1, 1, .85*a)), (1, (1, 1, 1, 0))])); cr.paint(); cr.restore()
    cr.new_path(); return x0, tw
# ------------------------------------------------------------------ timeline with real word times
KEY = 'krampus'
GAP = {2: .45, 7: .35, 10: 1.05}                                        # breathing room after the big moments
def build():
    Sx = json.load(open('/home/claude/work/rit/scripts.json'))[KEY]['lines']; lens = json.load(open(f'/home/claude/work/rit/{KEY}/lens.json'))
    wt = json.load(open(f'/home/claude/work/rit/{KEY}/words.json')); t = .30; L = []
    for i, (ln, d) in enumerate(zip(Sx, lens)):
        ws = [dict(w=w, t0=t+a, t1=t+b) for w, a, b in wt[i]]; keys = {k.lower() for k in ln[2]}
        for w in ws: w['k'] = w['w'].lower().strip('.,!?') in keys
        L.append(dict(t0=t, t1=t+d, words=ws, scene=ln[5], i=i)); t += d+.35+GAP.get(i, 0)
    D = t+1.35; S = []
    for l in L:
        if S and S[-1]['n'] == l['scene']: continue
        S.append(dict(n=l['scene'], t0=l['t0']-.10 if S else 0., l=l))
    for a, b in zip(S, S[1:]): a['t1'] = b['t0']
    S[-1]['t1'] = D
    return L, S, D
L, S, D = build() if os.path.exists(f'/home/claude/work/rit/{KEY}/words.json') else ([], [], 60)
def wtime(i, w, nth=0, d=0.):
    c = [q for q in L[i]['words'] if q['w'].lower().strip('.,!?') == w]; return (c[nth]['t0'] if len(c) > nth else L[i]['t0'])+d
def T0(n): return next(s['t0'] for s in S if s['n'] == n)
# ------------------------------------------------------------------ scenes: f(lt, D) -> img, depth
_c = {}
def cache(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def cams(n, D, default):
    ks = CAM.get(n, default); return [(a if a >= 0 else D+a, b, c, d) for a, b, c, d in ks]
def flame(cr, x, y, h, t, a=1., k=0, gl=1.):
    """a living candle flame standing on (x, y)"""
    w = h*.24; dx = h*(.07*math.sin(t*7.3+k)+.05*math.sin(t*15.1+k*2)); hh = h*(1+.07*math.sin(t*11+k)+.04*math.sin(t*23+k)); R = h*3.2
    cr.set_source(rad(x, y-h*.5, R, [(0, (1, .80, .42, .55*a*gl)), (.25, (1, .58, .20, .26*a*gl)), (1, (1, .4, .1, 0))])); cr.arc(x, y-h*.5, R, 0, 7); cr.fill()
    for q, c0, c1 in ((1., (1, .62, .16, .95*a), (1, .36, .05, .55*a)), (.70, (1, .95, .66, a), (1, .78, .30, .9*a))):
        W_, H_ = w*q, hh*q; cr.move_to(x, y); cr.curve_to(x-W_*1.5, y-H_*.18, x-W_*.85+dx*.4, y-H_*.60, x+dx*q, y-H_); cr.curve_to(x+W_*.85+dx*.4, y-H_*.60, x+W_*1.5, y-H_*.18, x, y); cr.close_path(); cr.set_source(lin(x, y, x, y-H_, [(0, c0), (1, c1)])); cr.fill()
    cr.set_source(rad(x, y-h*.06, w*.9, [(0, (.35, .55, 1, .55*a)), (1, (.2, .4, 1, 0))])); cr.arc(x, y-h*.06, w*.9, 0, 7); cr.fill()
def wave(im, x0, y0, x1, y1, t, amp):
    """living flames: the drawn fire sways, more at the tips"""
    x0, x1 = int(clamp(x0, 0, W)), int(clamp(x1, 0, W)); y0, y1 = int(clamp(y0, 0, H)), int(clamp(y1, 0, H))
    if x1-x0 < 40 or y1-y0 < 40: return
    r = im[y0:y1, x0:x1]; h, w = r.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.clip(np.minimum(np.minimum(xx, w-1-xx)/(w*.16), np.minimum(yy, h-1-yy)/(h*.14)), 0, 1); k = amp*e*(1.15-yy/h)
    mx = xx+k*(np.sin(yy*.030+t*8.3+xx*.011)+.6*np.sin(yy*.061+t*13.7)); my = yy+k*.9*np.sin(xx*.035+t*7.1)+k*.6*np.sin(xx*.019-t*11); im[y0:y1, x0:x1] = cv2.remap(r, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def blurbg(n, palette, k, sig=9):
    A = ill(n); o = cv2.LUT(cv2.cvtColor(A['tone'], cv2.COLOR_GRAY2BGR), PAL[palette][np.linspace(0, 1023, 256).astype(int)][None].copy().reshape(256, 1, 3)); o = cv2.resize(o, (W//4, H//4), interpolation=cv2.INTER_AREA)
    if sig > 10:                                                              # lens bokeh: discs instead of a plain blur
        ke = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)).astype(np.float32); f = (o.astype(np.float32)/255)**3; f = cv2.filter2D(f, -1, ke/ke.sum()); o = np.clip((f*1.3)**(1/3)*255, 0, 255).astype(np.uint8)
    else: o = cv2.GaussianBlur(o, (0, 0), sig)
    return cv2.convertScaleAbs(cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC), alpha=k)
def vigmap(lo, hi=1.):
    y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; e = np.clip((np.maximum(np.abs(x)*1.0, 0)**6+np.abs(y)**6), 0, 1); return np.repeat(np.clip((hi-(hi-lo)*e)*255, 0, 255).astype(np.uint8)[..., None], 3, 2)
def warp(im, z, x=540, y=860, dx=0, dy=0): M = cv2.getRotationMatrix2D((x, y), 0, z); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def noise(seed): 
    r = np.random.default_rng(seed); n = sum(cv2.resize(r.random((int(g*1.78), g)).astype(np.float32), (W//2, H//2), interpolation=cv2.INTER_CUBIC)*a for g, a in ((5, 1.), (14, .5), (40, .25), (110, .13))); return (n-n.min())/np.ptp(n)
def masked(A, B, n, u, soft, edge, gain=1.):
    m = np.clip((u*(1+2*soft)-soft-n)/soft*.5+.5, 0, 1); o = np.empty_like(A); M = cv2.resize((m*255).astype(np.uint8), (W, H)); K.mixm(P(o), P(A), P(B), P(M), W*H); e = (np.clip(1-np.abs(m-.5)*2, 0, 1)*255*gain).astype(np.uint8); e = cv2.resize(cv2.GaussianBlur(e, (0, 0), 3), (W, H)); return cv2.add(o, cv2.merge([cv2.convertScaleAbs(e, alpha=c/255) for c in edge]))
