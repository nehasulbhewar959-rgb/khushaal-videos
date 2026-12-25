import sys, os, json, math, random, subprocess, ctypes, difflib, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/work/v8')
from vec import *
from numpy.ctypeslib import ndpointer
cv2.setNumThreads(2)
FPS = 30; SW, SH = 1344, 2352; B0 = H/SH; V8 = '/home/claude/work/v8'
K = ctypes.CDLL(V8+'/kern.so')
def P(a): return a.ctypes.data_as(ctypes.c_void_p)
def pal(st):
    x = np.linspace(0, 1, 1024); o = np.zeros((1024, 3), np.float32); ks = [s[0] for s in st]
    for k in range(3): o[:, k] = np.interp(x, ks, [s[1][2-k] for s in st])
    return np.clip(o, 0, 255).astype(np.uint8).copy()
PAL = dict(
    night=pal([(0, (6, 9, 22)), (.16, (14, 29, 58)), (.42, (42, 84, 130)), (.64, (126, 164, 192)), (.82, (236, 214, 170)), (1, (255, 246, 222))]),
    robe=pal([(0, (14, 3, 8)), (.18, (82, 8, 20)), (.42, (166, 22, 30)), (.64, (226, 108, 48)), (.84, (250, 198, 108)), (1, (255, 236, 190))]),
    beard=pal([(0, (14, 8, 12)), (.25, (92, 58, 44)), (.55, (190, 154, 120)), (.85, (236, 214, 184)), (1, (250, 236, 212))]),
    stone=pal([(0, (8, 6, 13)), (.22, (46, 32, 42)), (.48, (124, 84, 68)), (.74, (224, 164, 106)), (1, (255, 232, 192))]),
    velvet=pal([(0, (4, 9, 18)), (.18, (14, 40, 62)), (.42, (44, 104, 126)), (.68, (150, 178, 160)), (.88, (246, 214, 158)), (1, (255, 240, 208))]),
    redcloak=pal([(0, (26, 2, 8)), (.06, (74, 5, 16)), (.16, (160, 16, 28)), (.34, (222, 52, 42)), (.6, (252, 150, 90)), (1, (255, 226, 180))]),
    box=pal([(0, (18, 2, 8)), (.18, (92, 8, 20)), (.42, (190, 24, 32)), (.66, (240, 92, 62)), (.86, (255, 190, 140)), (1, (255, 232, 200))]),
    gold=pal([(0, (40, 18, 6)), (.2, (120, 66, 20)), (.42, (206, 140, 54)), (.66, (250, 206, 110)), (1, (255, 250, 222))]),
    pine=pal([(0, (4, 12, 12)), (.16, (10, 44, 36)), (.38, (26, 98, 66)), (.54, (110, 160, 92)), (.68, (252, 206, 112)), (1, (255, 250, 220))]),
    fire=pal([(0, (12, 5, 11)), (.16, (58, 13, 24)), (.40, (150, 44, 28)), (.62, (226, 120, 48)), (.82, (252, 196, 104)), (1, (255, 247, 220))]),
    candle=pal([(0, (9, 6, 14)), (.18, (46, 18, 30)), (.44, (132, 62, 40)), (.66, (214, 142, 74)), (.86, (246, 196, 118)), (1, (255, 234, 190))]),
    dawn=pal([(0, (10, 8, 28)), (.18, (36, 28, 78)), (.42, (110, 66, 122)), (.62, (214, 128, 118)), (.80, (253, 206, 140)), (1, (255, 250, 232))]))
BG = dict(night=(20, 8, 6), fire=(10, 5, 14), candle=(12, 6, 10), dawn=(24, 8, 10))      # BGR
FOGC = dict(night=(96, 58, 30), fire=(26, 22, 70), candle=(26, 24, 54), dawn=(120, 74, 80))
CAM = json.load(open(V8+'/cams.json')) if os.path.exists(V8+'/cams.json') else {}
COL = dict(nicholas=('robe', 'beard'), cloak=('redcloak', 'redcloak'), gift=('box', 'gold'), tree=('pine', 'night'), family=('robe', 'velvet'), hearth=('stone', 'stone'))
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
def drawill(n, palette, t, keys, light, lp=1., pp=1., amb=.42, kd=.95, em=0., fog=.30, seed=0., R=900., lz=300., linek=.35, par=.10, dk=1.):
    A = ill(n); out = np.empty((H, W, 3), np.uint8); dep = np.empty((H, W), np.uint8)
    def one(tt, o):
        fx, fy, z = keycam(keys, tt); fx += .0035*math.sin(tt*1.1+seed)+.002*math.sin(tt*2.3+seed*3); fy += .0025*math.cos(tt*.9+seed)+.0015*math.sin(tt*2.0)
        z = max(z, 1.085); s = z*B0; hw = W/2/s/SW; hh = H/2/s/SH                       # keep the page inside the frame
        fx = clamp(fx, min(.5, hw+.026), max(.5, 1-hw-.026)); fy = clamp(fy, min(.5, hh+.020), max(.5, 1-hh-.020))
        tx = (fx-.5)*SW*par*2+26*math.sin(tt*.8+seed); ty = (fy-.5)*SH*par+12*math.cos(tt*.6+seed)
        lx, ly = light(tt) if callable(light) else light
        p = np.array([fx*SW, fy*SH, s, tx, ty, dk*(.10+.30*(z-1)), lp, pp*1.30, lx*SW, ly*SH, lz, amb, kd, em, 118, 200, 255, *BG[palette], fog, *FOGC[palette], linek, tt+seed*7, R], np.float32)
        drawill.pr = (fx*SW, fy*SH, s, tx, ty, dk*(.10+.30*(z-1)))
        K.illus(P(A['tone']), P(A['line']), P(A['order']), P(A['pord']), P(A['depth']), P(A['nrm']), P(A['wm']) if 'wm' in A else None, P(PAL[COL[n][0]]) if n in COL else None, P(PAL[COL[n][1]]) if n in COL else None, SW, SH, P(p), P(PAL[palette]), P(o), P(dep), W, H)
        return fx, fy, z
    c0 = keycam(keys, t); c1 = keycam(keys, t+.02); sp = (abs(c1[0]-c0[0])*SW+abs(c1[1]-c0[1])*SH)*c0[2]*B0+abs(c1[2]/c0[2]-1)*620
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
KEY = 'santa'
def build():
    Sx = json.load(open('/home/claude/work/rit/scripts.json'))[KEY]['lines']; lens = json.load(open(f'/home/claude/work/rit/{KEY}/lens.json'))
    wt = json.load(open(f'/home/claude/work/rit/{KEY}/words.json')); t = .30; L = []
    for i, (ln, d) in enumerate(zip(Sx, lens)):
        ws = [dict(w=w, t0=t+a, t1=t+b) for w, a, b in wt[i]]; keys = {k.lower() for k in ln[2]}
        for w in ws: w['k'] = w['w'].lower().strip('.,!?') in keys
        L.append(dict(t0=t, t1=t+d, words=ws, scene=ln[5], i=i)); t += d+.35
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
def sc_roof(t, D):
    im, dep, c = drawill('roof', 'night', t, cams('roof', D, [(0, .5, .40, 1.30), (.75, .5, .47, 1.02), (2.2, .5, .47, 1.05), (3.0, .5, .60, 1.22), (D, .5, .62, 1.34)]), (.5, .12), lp=1, pp=1, amb=.72, kd=.8, em=.35*(1+.3*math.sin(t*9)), fog=.34, R=1500)
    thr = CAM.get('roof_sky', 60); m = cache('moon', moon_tex); mx, my = toscreen((c[0]*.35+.325, c[1]*.35+.30, 1+(c[2]-1)*.45), .5, .245); R = m.shape[0]//2; k = .74*(1+(c[2]-1)*.45)
    s, cr = surf(); ms = cache('moons', lambda: cairo.ImageSurface.create_for_data(bytearray(m.tobytes()), cairo.FORMAT_ARGB32, m.shape[1], m.shape[0]))
    cr.set_source(rad(mx, my, 900, [(0, (1, .80, .48, .34)), (.42, (.85, .62, .42, .16)), (1, (.3, .4, .7, 0))])); cr.paint()
    cr.save(); cr.translate(mx, my); cr.scale(k, k); cr.set_source_surface(ms, -R, -R); cr.paint_with_alpha(.70); cr.restore(); over(im, arr(s), dep, thr, 14); im = bloom(im, .75); s, cr = surf()
    def path(q): return (-160+q*1400, my+250-470*math.sin(clamp(q, -.6, 1.6)*1.75)+60*math.sin(q*5))
    u = .02+t*.285; team(cr, path, u, t, 1.24); over(im, arr(s))
    F = []                                                                   # stardust wake behind the sleigh
    for i in range(150):
        age = (i*.0137+.02); q = u-.40-age*.42; rr = random.Random(i+int(t*30)//3*0); px, py = path(q); j = 10+70*age
        F.append((px+rr.uniform(-j, j), py+rr.uniform(-j, j)+60*age*age, rr.uniform(1.6, 5.2)*(1-age*.35), 255, max(0, 1-age/2.1)*(.45+.55*math.sin(t*14+i*2.1)**2), 110, 200, 255))
    parts(im, np.array(F, np.float32)); glows(im, 'roof', c, t); twinkle(im, 'roof', c, t, 26, .8); snow(im, t, dep, cam=(c[0]*500, c[1]*900))
    if t < 2.3:
        o = clamp((2.25-t)/.35); up = (1-eout(o))*-120; s, cr = surf(); z = 1+.10*(1-eout(t/.5)); cr.translate(540, 330+up); cr.scale(z, z)
        goldtext(cr, 'THE SECRET OF', 0, -70, 62, 'Cinzel', True, o, 4, 10); goldtext(cr, 'SANTA', 0, 92, 178, 'Cinzel Decorative', True, o, 11, 4, sheen=(t-.35)/.8); over(im, arr(s))
    return im, dep
def sc_nicholas(t, D):
    f = CAM.get('nicholas_light', (.30, .62)); fl = 1+.10*math.sin(t*11)+.06*math.sin(t*17.3)
    im, dep, c = drawill('nicholas', 'candle', t, cams('nicholas', D, [(0, .5, .42, 1.55), (.8, .5, .36, 1.12), (1.9, .5, .36, 1.16), (2.6, .5, .32, 1.55), (D, .5, .32, 1.66)]), lambda q: (f[0]+.05*math.sin(q*1.3), f[1]+.03*math.sin(q*2.1)), lp=clamp(.25+t/1.1), pp=clamp((t-.05)/1.1), amb=.40*fl, kd=.72*fl, em=.0, fog=.16, seed=1, R=760, par=.05)
    im = bloom(im, 1.0); glows(im, 'nicholas', c, t, clamp(t-.4)); dust(im, t, 130, .8); s, cr = surf()
    u = eio((t-.30)/1.7); v = 2026+(326-2026)*u; a = clamp((t-.15)/.25)*clamp((D-.15-t)/.3); face(cr, 'Cinzel', 150, True); cw = 104; y = 1190
    cr.set_source(lin(0, 960, 0, 1340, [(0, (0, 0, 0, .0)), (.5, (.03, .01, .03, .46*a)), (1, (0, 0, 0, 0))])); cr.rectangle(0, 940, W, 420); cr.fill()
    show = v > 999.5
    for k in range(4):                                                        # rolling odometer
        dv = v/10**(3-k); base = math.floor(dv); fr = dv-base; fr = fr if k == 3 else clamp((fr-(1-1.2/10))/(1.2/10)) if fr > .88 else 0.
        if k == 0 and not show: continue
        x = 540+(k-(1.5 if show else 2))*cw; cr.save(); cr.rectangle(x-cw/2, y-128, cw, 150); cr.clip()
        for q in (0, 1): goldtext(cr, str(int(base+q) % 10), x, y+(q-fr)*-150 if q == 0 else y-(1-fr)*-150, 150, 'Cinzel', True, a, 5)
        cr.restore()
    if u > .985: goldtext(cr, 'AD', 540+2*cw+8, y, 56, 'Cinzel', True, a*clamp((t-2.0)/.25), 3)
    face(cr, 'Outfit', 36, True); tx = '1,700 YEARS AGO'; tr = 9; w = sum(adv(cr, q) for q in tx)+tr*(len(tx)-1); x = 540-w/2; n = int(clamp((t-1.2)/.6)*len(tx))
    for q in tx[:n]: cr.move_to(x, y+86); cr.set_source_rgba(1, .95, .84, a); cr.show_text(q); x += adv(cr, q)+tr
    over(im, arr(s)); return im, dep
MY = (29.985, 36.259)
def sc_map(t, D):
    A = cache('m1', lambda: map_raster('/home/claude/work/geo/ne_50m_land.geojson', -14, 52, 6, 69, 54)); B = cache('m2', lambda: map_raster('/home/claude/work/geo/ne_10m_land.geojson', 22, 39, 26, 46, 200))
    u = eio((t+.1)/1.75); u2 = clamp((t-1.65)/max(.1, D-1.65)); ppd = math.exp(math.log(27)+(math.log(205)-math.log(27))*u)*(1+.10*u2); cx = 14+(MY[0]-14)*eio((t+.1)/1.45); cy = merc(46)+(merc(MY[1])+.9-merc(46))*eio((t+.1)/1.45)
    def view(im, lon0, lat1, p0):
        s = ppd/p0; M = np.array([[s, 0, 540-(cx-lon0)*ppd], [0, s, 820-(merc(lat1)-cy)*ppd]], np.float32); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(34, 18, 9))
    k = clamp((ppd-88)/30); im = view(A, -14, 69, 54) if k < 1 else None
    if k > 0: b = view(B, 22, 46, 200); im = b if im is None else cv2.addWeighted(im, 1-k, b, k, 0)
    sp = abs(eio((t+.12)/1.75)-eio((t+.08)/1.75))
    if sp > .02: z = 1+sp*.9; im = cv2.addWeighted(im, .5, cv2.warpAffine(im, cv2.getRotationMatrix2D((540, 820), 0, z), (W, H), borderMode=cv2.BORDER_REPLICATE), .5, 0)
    cl = cache('cloud', lambda: cv2.GaussianBlur((np.clip(sum(cv2.resize(np.random.default_rng(g).random((g*2, g)).astype(np.float32), (W+800, H), interpolation=cv2.INTER_CUBIC)/g for g in (3, 6, 12))*2.0-.62, 0, 1)*96).astype(np.uint8), (0, 0), 9))
    o = int(60+t*70); im = cv2.subtract(im, cv2.cvtColor(cl[:, o:o+W], cv2.COLOR_GRAY2BGR))
    im = cv2.multiply(im, cache('mv', lambda: vigmap(.40, .96)), scale=1/255); s, cr = surf()
    def pt(lon, lat): return 540+(lon-cx)*ppd, 820-(merc(lat)-cy)*ppd
    for tx, lon, lat, lo, hi, sz in (('MEDITERRANEAN  SEA', 18.4, 34.6, 30, 95, 1.05), ('BLACK  SEA', 34.5, 43.3, 30, 70, .8), ('ANATOLIA', 31.0, 38.6, 95, 400, .24)):
        a = clamp((ppd-lo)/20)*clamp((hi-ppd)/20)*.8; x, y = pt(lon, lat)
        if a > 0: cr.select_font_face('Cormorant Garamond', 1, 1); cr.set_font_size(sz*ppd); w = adv(cr, tx); cr.move_to(x-w/2, y); cr.set_source_rgba(*((.16, .07, .04) if tx == 'ANATOLIA' else (.86, .90, .92)), a); cr.show_text(tx)
    cr.new_path(); x, y = pt(*MY); d = clamp((t-1.15)/.42); h = (1-d*d)*-900 if d < 1 else -26*abs(math.sin((t-1.57)*9))*math.exp(-(t-1.57)*5)
    if t > 1.15:
        for k in range(3):
            q = clamp((t-1.57-.28*k)/1.3)
            if 0 < q < 1: cr.save(); cr.translate(x, y); cr.scale(1, .42); cr.arc(0, 0, 20+q*190, 0, 7); cr.restore(); cr.set_line_width(5*(1-q)+1); cr.set_source_rgba(.62, .05, .08, 1-q); cr.stroke()
        cr.save(); cr.translate(x+h*-.12, y); cr.scale(1, .34); cr.arc(0, 0, 34*(.4+.6*d), 0, 7); cr.restore(); cr.set_source_rgba(0, 0, 0, .45*d); cr.fill()
        cr.save(); cr.translate(x, y+h); cr.scale(1.35, 1.35); cr.move_to(0, 0); cr.curve_to(-14, -44, -56, -72, -56, -116); cr.curve_to(-56, -190, 56, -190, 56, -116); cr.curve_to(56, -72, 14, -44, 0, 0); cr.close_path()
        cr.set_source(rad(-18, -136, 120, [(0, (1, .42, .34)), (.45, (.80, .08, .12)), (1, (.32, .02, .07))])); cr.fill_preserve(); cr.set_line_width(4); cr.set_source_rgb(1, .84, .50); cr.stroke()
        cr.arc(0, -116, 25, 0, 7); cr.set_source(lin(-25, -140, 25, -90, GOLDS)); cr.fill(); glint(cr, 0, -116, 20, 1, (.45, .10, .05)); cr.restore()
    q = clamp((t-1.62)/.45)
    if q > 0:
        goldtext(cr, 'MYRA', x, y+176, 158*(1.35-.35*back(q)), 'Cinzel Decorative', True, clamp(q*2), 9, 6, sheen=(t-1.9)/.8)
        cr.set_source_rgba(.10, .03, .04, .82*q); bw = 560*eout((t-1.8)/.4); cr.rectangle(x-bw/2, y+212, bw, 56); cr.fill(); face(cr, 'Outfit', 29, True); tx = "MODERN-DAY TURKEY"; tr = 7; w = sum(adv(cr, c) for c in tx)+tr*(len(tx)-1); xx = x-w/2; aa = clamp((t-2.0)/.3)
        for c in tx: cr.move_to(xx, y+250); cr.set_source_rgba(1, .92, .74, aa); cr.show_text(c); xx += adv(cr, c)+tr
    over(im, arr(s)); im = bloom(im, .5); dust(im, t, 80, .5); return im, None
def sc_cloak(t, D):
    lf = CAM.get('cloak_light', (.5, .60)); fl = 1+.08*math.sin(t*10)+.05*math.sin(t*23)
    im, dep, c = drawill('cloak', 'night', t, cams('cloak', D, [(0, .5, .62, 1.7), (.8, .5, .52, 1.08), (2.0, .5, .52, 1.14), (2.8, .5, .56, 1.42), (D, .5, .56, 1.52)]), lf, lp=clamp(.3+t/1.1), pp=clamp((t-.02)/1.1), amb=.66*fl, kd=.85*fl, em=.4*fl, fog=.36, seed=2, R=800)
    ts = wtime(3, 'never')-T0('cloak'); im = bloom(im, 1.05); glows(im, 'cloak', c, t, clamp(t-.3))
    if t > ts:                                                               # the word stands behind him, in front of the street
        fm = cache('figm', figmask); m, sc, ox, oy = pin(fm[0], fm[1]); q = clamp((t-ts)/.5); s, cr = surf(); fx, fy = fm[2]*sc+ox, fm[3]*sc+oy
        goldtext(cr, 'SECRET', 540, fy, 236*(1.6-.6*eout(q)), 'Cinzel Decorative', True, q, 12, 0, sheen=(t-ts-.4)/.8); L_ = arr(s); k = cv2.subtract(np.full((H, W), 255, np.uint8), m); L_ = cv2.multiply(L_, cv2.merge([k]*4), scale=1/255); over(im, np.ascontiguousarray(L_))
    snow(im, t+7, dep, cam=(c[0]*500, c[1]*900)); return im, dep
def figmask():
    A = ill('cloak'); x0, y0, x1, y1 = CAM.get('cloak_fig', (.385, .605, .55, .85)); X0, X1, Y0, Y1 = int(x0*SW), int(x1*SW), int(y0*SH), int(y1*SH); m = np.zeros((SH, SW), np.uint8)
    q = (cv2.GaussianBlur(A['tone'][Y0:Y1, X0:X1], (0, 0), 3) < CAM.get('cloak_dark', 46)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(q); k = 1+np.argmax(st[1:, 4]); q = (lab == k).astype(np.uint8)*255; q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m[Y0:Y1, X0:X1] = cv2.GaussianBlur(q, (0, 0), 1.6); ys, xs = np.nonzero(m > 128)
    return m, float(np.median(A['depth'][ys, xs]))/255, float(xs.mean()), float(ys.min()+.40*(ys.max()-ys.min()))
def flame(cr, x, y, h, t, a=1., k=0):
    """a living candle flame standing on (x, y)"""
    w = h*.24; dx = h*(.07*math.sin(t*7.3+k)+.05*math.sin(t*15.1+k*2)); hh = h*(1+.07*math.sin(t*11+k)+.04*math.sin(t*23+k)); R = h*3.2
    cr.set_source(rad(x, y-h*.5, R, [(0, (1, .80, .42, .55*a)), (.25, (1, .58, .20, .26*a)), (1, (1, .4, .1, 0))])); cr.arc(x, y-h*.5, R, 0, 7); cr.fill()
    for q, c0, c1 in ((1., (1, .62, .16, .95*a), (1, .36, .05, .55*a)), (.70, (1, .95, .66, a), (1, .78, .30, .9*a))):
        W_, H_ = w*q, hh*q; cr.move_to(x, y); cr.curve_to(x-W_*1.5, y-H_*.18, x-W_*.85+dx*.4, y-H_*.60, x+dx*q, y-H_); cr.curve_to(x+W_*.85+dx*.4, y-H_*.60, x+W_*1.5, y-H_*.18, x, y); cr.close_path(); cr.set_source(lin(x, y, x, y-H_, [(0, c0), (1, c1)])); cr.fill()
    cr.set_source(rad(x, y-h*.06, w*.9, [(0, (.35, .55, 1, .55*a)), (1, (.2, .4, 1, 0))])); cr.arc(x, y-h*.06, w*.9, 0, 7); cr.fill()
def sc_family(t, D):
    lf = CAM.get('family_light', (.5, .6)); fl = 1+.12*math.sin(t*9.5)+.07*math.sin(t*21)+.05*math.sin(t*33)
    im, dep, c = drawill('family', 'candle', t, cams('family', D, [(0, .5, .60, 1.9), (.9, .5, .52, 1.10), (2.2, .5, .52, 1.14), (3.0, .36, .46, 1.60), (4.2, .40, .46, 1.66), (4.9, .64, .46, 1.60), (D, .62, .46, 1.72)]), lambda q: (lf[0]+.012*math.sin(q*9), lf[1]+.01*math.sin(q*12)), lp=clamp(.25+t/1.3), pp=clamp((t-.05)/1.2), amb=.34*fl, kd=.86*fl, em=0., fog=.12, seed=3, R=760, lz=330, par=.035, dk=.42)
    im = bloom(im, .72); glows(im, 'family', c, t, .50*clamp(t-.4)); s, cr = surf(); a = clamp((t+.1)/.5); q = [toscreen(c, *p) for p in ((.532, .683), (.405, .631))]; flame(cr, *q[0], 104*c[2], t, a); flame(cr, *q[1], 82*c[2], t, a, 2.); over(im, arr(s)); dust(im, t, 110, .7, 18); return im, dep
def sc_drop(t, D):
    sh = cache('shaft', Shaft); u = clamp(t/D); v = 1000+3300*u**1.4; cam = 1000*t+3300*D*u**2.4/2.4; warm = u**1.5; cold = (1-u)**2
    im = sh.frame(cam, v/30*.55, warm, cold); s, cr = surf(); fl = 1+.1*math.sin(t*22)
    cr.set_source(lin(0, H, 0, H*.25, [(0, (1, .55, .16, .85*warm*fl)), (.35, (.95, .34, .10, .42*warm*fl)), (1, (.6, .1, .05, 0))])); cr.paint()
    cr.move_to(330, 0); cr.line_to(750, 0); cr.line_to(960, H); cr.line_to(120, H); cr.close_path(); cr.set_source(lin(0, 0, 0, H*.8, [(0, (.62, .78, 1, .42*cold)), (1, (.4, .6, 1, 0))])); cr.fill(); over(im, arr(s))
    rr = random.Random(2); F = []; s, cr = surf()
    for i in range(90):                                                      # speed streaks of gold dust
        x = rr.uniform(120, 960); sp = rr.uniform(.35, 1.25); y = (rr.uniform(0, 2400)-cam*sp) % 2400-240; ln = v*sp/30*1.1; cr.move_to(x, y); cr.line_to(x+(x-540)*.0006*ln, y+ln); cr.set_line_width(rr.uniform(1, 3.4)); cr.set_source_rgba(1, .80, .45, rr.uniform(.12, .55)); cr.stroke()
    def cn(i, near):
        r2 = random.Random(100+i+50*near); a = i*2.399; R = r2.uniform(210, 330) if not near else r2.uniform(330, 520); y = (r2.uniform(0, 2600)-cam*(.10+.10*r2.random()+.5*near)) % 2600-340; return 540+math.cos(a+t*.8)*R, y, r2.uniform(22, 38) if not near else r2.uniform(70, 96), t*r2.uniform(5, 11)+i
    for i in range(13): coin(cr, *cn(i, 0))
    over(im, arr(s)); bg = cache('bag', lambda: bag_sprite(620)); dr = eout(t/.45); by = 760-(1-dr)*1300+26*math.sin(t*3.1); an = 9*math.sin(t*4.2)*(1-.4*u); sc = .92+.10*u
    M = cv2.getRotationMatrix2D((310, 340), an, sc); M[0, 2] += 540-310+14*math.sin(t*5); M[1, 2] += by-340; lay = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR)
    lay[..., :3] = cv2.min(cv2.add(lay[..., :3], cv2.multiply(lay[..., :3], cache('rim', lambda: np.repeat(np.repeat((np.clip(np.linspace(-1.2, 1.1, H), 0, 1)*255).astype(np.uint8)[:, None, None], W, 1), 3, 2)), scale=1.1*warm/255)), np.repeat(lay[..., 3:4], 3, 2)); lay = np.ascontiguousarray(lay); over(im, lay)
    s, cr = surf(); [glint(cr, 540+190*math.cos(i*2.4), by-40+170*math.sin(i*1.9), 46, max(0, math.sin(t*6+i*1.7))**4) for i in range(7)]
    for i in range(4):
        x, y, r, sp = cn(i, 1); coin(cr, x, y, r, sp, .95)
    over(im, arr(s)); im = bloom(im, 1.1+.5*warm); return im, None
def wave(im, x0, y0, x1, y1, t, amp):
    """living flames: the drawn fire sways, more at the tips"""
    x0, x1 = int(clamp(x0, 0, W)), int(clamp(x1, 0, W)); y0, y1 = int(clamp(y0, 0, H)), int(clamp(y1, 0, H))
    if x1-x0 < 40 or y1-y0 < 40: return
    r = im[y0:y1, x0:x1]; h, w = r.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.clip(np.minimum(np.minimum(xx, w-1-xx)/(w*.16), np.minimum(yy, h-1-yy)/(h*.14)), 0, 1); k = amp*e*(1.15-yy/h)
    mx = xx+k*(np.sin(yy*.030+t*8.3+xx*.011)+.6*np.sin(yy*.061+t*13.7)); my = yy+k*.9*np.sin(xx*.035+t*7.1)+k*.6*np.sin(xx*.019-t*11); im[y0:y1, x0:x1] = cv2.remap(r, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def sc_hearth(t, D):
    lf = CAM.get('hearth_light', (.5, .74)); fl = 1+.16*math.sin(t*8.7)+.10*math.sin(t*19)+.07*math.sin(t*31); TI = .42
    im, dep, c = drawill('hearth', 'fire', t, cams('hearth', D, [(0, .5, .45, 1.9), (D, .5, .40, 1.66)]), lambda q: (lf[0]+.02*math.sin(q*8), lf[1]), lp=1, pp=1, amb=.50*fl, kd=.95*fl, em=.3*fl, fog=.10, seed=4, R=1000, lz=260, par=.03)
    x0, y0 = toscreen(c, .312, .672); x1, y1 = toscreen(c, .678, .862); wave(im, x0, y0, x1, y1, t, 8*c[2]); im = np.ascontiguousarray(im)
    F = []; ex, ey = toscreen(c, .49, .80)
    for i in range(120):                                                     # rising embers
        r2 = random.Random(i); per = r2.uniform(1.2, 2.6); a = ((t+r2.uniform(0, 3))/per) % 1; F.append((ex+r2.uniform(-190, 190)*c[2]+60*math.sin(a*5+i)*a, ey+40-a*r2.uniform(500, 1200)*c[2], r2.uniform(2, 5.2)*(1-.6*a), 255, (1-a)**1.2*min(1, a*8), 40, 140, 255))
    parts(im, np.array(F, np.float32)); im = bloom(im, 1.0); glows(im, 'hearth', c, t); s, cr = surf(); hit = max(0, t-TI); on = 1 if t > TI else 0
    for i, (u, v) in enumerate(((.295, .603), (.445, .604), (.595, .606))):  # three stockings drying by the fire, gold lands in the middle one
        x, y = toscreen(c, u, v); mid = i == 1; sw = .035*math.sin(t*2.1+i*1.9)+(on*.20*math.exp(-hit*2.6)*math.sin(hit*13) if mid else on*.05*math.exp(-hit*2)*math.sin(hit*9+i)); S_ = .70*c[2]
        cr.save(); cr.set_source(rad(x-20*S_, y+170*S_, 250*S_, [(0, (0, 0, 0, .50)), (1, (0, 0, 0, 0))])); cr.arc(x-20*S_, y+170*S_, 250*S_, 0, 7); cr.fill(); cr.restore()
        stocking(cr, x, y+(10*math.exp(-hit*5)*on if mid else 0), S_*(1+.0*i), sw, (1, 0, 2)[i], back(hit/.3)*1.5 if mid and on else 0)
    sx, sy = toscreen(c, .445, .606)
    if t < TI+.10:                                                           # the bag falls in
        q = clamp(t/TI); bg = cache('bag', lambda: bag_sprite(620)); by = -260+(sy+150)*q**1.7; z = (.62-.22*q)*c[2]/1.6; cr.save(); cr.rectangle(0, -400, W, sy+400+10); cr.clip(); cr.translate(sx, by); cr.rotate(.25*math.sin(t*9)); cr.scale(z, z); bs = cache('bagsurf', lambda: cairo.ImageSurface.create_for_data(bytearray(np.ascontiguousarray(bg).tobytes()), cairo.FORMAT_ARGB32, bg.shape[1], bg.shape[0], bg.shape[1]*4)); cr.set_source_surface(bs, -bg.shape[1]/2, -bg.shape[0]/2); cr.paint(); cr.restore()
    if on:
        g = clamp(hit/.08)*math.exp(-hit*1.1); cr.set_source(rad(sx, sy, 420*c[2], [(0, (1, .92, .62, .80*g)), (.35, (1, .72, .30, .34*g)), (1, (1, .5, .1, 0))])); cr.arc(sx, sy, 420*c[2], 0, 7); cr.fill()
        for i in range(30):                                                  # coins burst out of the stocking
            r2 = random.Random(40+i); a = -math.pi/2+r2.uniform(-1.15, 1.15); v = r2.uniform(560, 1250); q = hit-r2.uniform(0, .30)
            if 0 < q < 1.7: coin(cr, sx+math.cos(a)*v*q*c[2]*.62, sy+(math.sin(a)*v*q+1050*q*q)*c[2]*.62, r2.uniform(13, 27)*c[2], q*r2.uniform(8, 15), clamp((1.7-q)/.4))
        [glint(cr, sx+math.cos(i*2.1)*(60+18*i)*c[2], sy+math.sin(i*2.7)*(40+16*i)*c[2], 46, max(0, math.sin(t*5+i*1.9))**3) for i in range(9)]
    over(im, arr(s)); return im, dep
def baubles(im, c, t, a):
    B = cache('baub', lambda: np.load(V8+'/tree_b.npy')); s, cr = surf(); q = cv2; COLS = [((1, .30, .24), (.72, .03, .06), (.22, 0, .02)), ((1, .90, .52), (.86, .55, .12), (.32, .15, .02)), ((.80, .93, 1), (.24, .50, .80), (.04, .12, .30))]
    for i, (x, y, r) in enumerate(B):
        g = back((t-.5-.9*(1-y/SH))/.35)*a                                    # they pop on from the bottom to the top
        if g <= .02: continue
        X, Y = toscreen(c, x/SW, y/SH); R = (r*.95+3.5)*c[2]*B0*g*1.12; hi, md, dk = COLS[(0, 1, 0, 2, 1)[i % 5]]
        if not (-60 < X < W+60 and -60 < Y < H+60): continue
        f = .55+.45*math.sin(t*(2+i % 4*.7)+i*1.7); cr.set_source(rad(X, Y, R*3.4, [(0, (*hi, .34*f)), (1, (*md, 0))])); cr.arc(X, Y, R*3.4, 0, 7); cr.fill()
        cr.set_source(rad(X-R*.3, Y-R*.35, R*1.35, [(0, (*hi, 1)), (.45, (*md, 1)), (1, (*dk, 1))])); cr.arc(X, Y, R, 0, 7); cr.fill()
        cr.set_source_rgba(1, 1, 1, .85); cr.arc(X-R*.36, Y-R*.42, R*.17, 0, 7); cr.fill(); cr.set_source_rgba(1, .9, .7, .35); cr.set_line_width(max(1, R*.10)); cr.arc(X, Y, R*.78, .4, 1.5); cr.stroke()
    X, Y = toscreen(c, .512, .150); g = back((t-1.25)/.45)*a                   # the star goes on last
    if g > .02:
        R = 46*c[2]*g; cr.set_source(rad(X, Y, R*5, [(0, (1, .86, .46, .75)), (.4, (1, .66, .24, .22)), (1, (1, .5, .1, 0))])); cr.arc(X, Y, R*5, 0, 7); cr.fill()
        for k in range(10):
            an = -math.pi/2+k*math.pi/5; rr = R if k % 2 == 0 else R*.42; (cr.move_to if k == 0 else cr.line_to)(X+math.cos(an)*rr, Y+math.sin(an)*rr)
        cr.close_path(); cr.set_source(lin(X-R, Y-R, X+R, Y+R, GOLDS)); cr.fill_preserve(); cr.set_source_rgba(.35, .16, .02, .9); cr.set_line_width(2.5); cr.stroke(); glint(cr, X, Y, R*2.6*(.85+.15*math.sin(t*6)), .9*a)
    over(im, arr(s))
def sc_tree(t, D):
    im, dep, c = drawill('tree', 'fire', t, cams('tree', D, [(0, .5, .20, 2.0), (1.3, .5, .55, 1.25), (2.2, .5, .52, 1.04), (3.2, .5, .52, 1.10), (D, .5, .60, 1.30)]), lambda q: (.5+.25*math.sin(q*.9), .35), lp=clamp(.3+t/1.2), pp=clamp((t-.02)/1.1), amb=.58, kd=.55, em=.25, fog=.12, seed=5, R=1300)
    baubles(im, c, t, 1.); im = bloom(im, 1.0); twinkle(im, 'tree', c, t, 46, 1.1, clamp(t-.8)); dust(im, t, 150, .9); return im, dep
def layout(rows):
    s, cr = surf(4, 4); o = []
    for tx, y, sz, tr in rows:
        face(cr, 'Cinzel Decorative', sz, True); ws = [adv(cr, c) for c in tx]; x = 540-(sum(ws)+tr*(len(tx)-1))/2
        for c, w in zip(tx, ws):
            if c != ' ': o.append((c, x+w/2, y, sz))
            x += w+tr
    return o
W1 = [('SAINT', 640, 150, 8), ('NICHOLAS', 840, 150, 4)]; W2 = [('SINTERKLAAS', 770, 124, 2)]; W3 = [('SANTA', 660, 216, 4), ('CLAUS', 890, 216, 4)]
def match(A, B):
    used = set(); m = []
    for a in A:
        c = [(abs(a[1]-b[1])+abs(a[2]-b[2]), j) for j, b in enumerate(B) if j not in used and b[0] == a[0]]
        if c: j = min(c)[1]; used.add(j); m.append((a, B[j]))
        else: m.append((a, None))
    return m+[(None, b) for j, b in enumerate(B) if j not in used]
MITRE = [(-150, 90), (-160, -20), (-120, -120), (-60, -200), (0, -262), (60, -200), (120, -120), (160, -20), (150, 90), (0, 104)]
SHAT = [(-170, 84), (-156, -10), (-118, -104), (-40, -186), (60, -208), (168, -150), (214, -40), (150, -66), (158, 84), (0, 100)]
def sc_names(t, D):
    bk = cache('nbk', lambda: [blurbg('nicholas', 'candle', .60, 4), blurbg('cloak', 'night', .80, 4), blurbg('tree', 'fire', .62, 4)]); t2 = wtime(8, 'sinterklaas')-T0('names')-.12; t3 = wtime(8, 'santa')-T0('names')-.15
    im = cv2.addWeighted(bk[0], 1-eio((t-t2)/.5), bk[1], eio((t-t2)/.5), 0) if t < t3 else cv2.addWeighted(bk[1], 1-eio((t-t3)/.5), bk[2], eio((t-t3)/.5), 0)
    z = 1.04+.05*t/D; im = cv2.warpAffine(im, cv2.getRotationMatrix2D((540, 800), 0, z), (W, H), borderMode=cv2.BORDER_REPLICATE); s, cr = surf(); a, b, c = cache('lay', lambda: (layout(W1), layout(W2), layout(W3)))
    # hat: mitre -> santa hat
    h = eio((t-t3+.1)/.6); hy = 400-30*math.sin(t*1.6); pin = back((t-.05)/.5); cr.save(); cr.translate(540, hy); cr.scale(pin*.92, pin*.92); p = [(x0+(x1-x0)*h, y0+(y1-y0)*h) for (x0, y0), (x1, y1) in zip(MITRE, SHAT)]
    n = len(p); cr.move_to((p[-1][0]+p[0][0])/2, (p[-1][1]+p[0][1])/2)
    for i in range(n):
        q = p[i]; e = p[(i+1) % n]; mx, my = (q[0]+e[0])/2, (q[1]+e[1])/2; k = .97-.25*h
        c1 = cr.get_current_point(); cr.curve_to(c1[0]+(q[0]-c1[0])*k, c1[1]+(q[1]-c1[1])*k, mx+(q[0]-mx)*k, my+(q[1]-my)*k, mx, my)
    cr.close_path(); cr.set_source(rad(-50, -120, 330, [(0, (1-.02*h, .86-.56*h, .62-.36*h)), (.5, (.82, .52-.42*h, .26-.12*h)), (1, (.36, .16-.13*h, .08))])); cr.fill_preserve(); cr.set_line_width(5); cr.set_source_rgb(1, .86, .54); cr.stroke()
    if h < .99:
        cr.move_to(0, -236); cr.line_to(0, 80); cr.move_to(-70, -70); cr.line_to(70, -70); cr.set_line_width(20); cr.set_source_rgba(.55, .05, .10, 1-h); cr.stroke()
    if h > .01:
        for i in range(14): cr.arc(-168+i*26, 92+7*math.sin(i*1.7), 27*h, 0, 7); cr.set_source_rgba(1, .97, .92, h); cr.fill()
        for i in range(8): cr.arc(212+16*math.cos(i*.8), -28+16*math.sin(i*.8), 20*h, 0, 7); cr.fill()
    else: cr.rectangle(-158, 66, 316, 36); cr.set_source(lin(-158, 0, 158, 0, GOLDS)); cr.fill()
    cr.restore()
    def glyph(ch, x, y, sz, al, q=0.):
        cr.save(); cr.translate(x, y); cr.rotate(q); goldtext(cr, ch, 0, 0, sz, 'Cinzel Decorative', True, al, int(sz/20)); cr.restore()
    def morph(A, B, u0, seed):
        for i, (p0, p1) in enumerate(match(A, B)):
            u = eio((u0-i*.018)/.62); r2 = random.Random(seed+i)
            if p0 and p1:
                arc = math.sin(u*math.pi)*r2.choice((-1, 1))*r2.uniform(90, 230); glyph(p0[0], p0[1]+(p1[1]-p0[1])*u, p0[2]+(p1[2]-p0[2])*u+arc, p0[3]+(p1[3]-p0[3])*u, 1, math.sin(u*math.pi*2)*.35*r2.choice((-1, 1)))
            elif p0 and u < 1: glyph(p0[0], p0[1]+(p0[1]-540)*u*.8, p0[2]+260*u*r2.choice((-1, 1)), p0[3]*(1-.4*u), 1-u, u*r2.uniform(-1.5, 1.5))
            elif p1 and u > 0: glyph(p1[0], p1[1]+(p1[1]-540)*(1-u)*.9, p1[2]-320*(1-u)*r2.choice((-1, 1)), p1[3]*(.5+.5*u), u, (1-u)*r2.uniform(-1.6, 1.6))
    if t < t2: [glyph(ch, x, y-(1-back((t-.05-i*.028)/.42))*260, sz, clamp((t-.05-i*.028)/.18)) for i, (ch, x, y, sz) in enumerate(a)]
    elif t < t3: morph(a, b, t-t2, 1)
    else: morph(b, c, t-t3, 9)
    tag = ('BISHOP OF MYRA', 0, t2) if t < t2 else ('THE NETHERLANDS', t2+.35, t3) if t < t3 else ('AMERICA', t3+.45, D); al = clamp((t-tag[1]-.2)/.25)*clamp((tag[2]-t)/.12); face(cr, 'Outfit', 32, True); tr = 11; w = sum(adv(cr, q) for q in tag[0])+tr*(len(tag[0])-1); x = 540-w/2; yy = 1010
    for q in tag[0]: cr.move_to(x, yy); cr.set_source_rgba(1, .92, .78, al); cr.show_text(q); x += adv(cr, q)+tr
    if t > t3+.4: [glint(cr, 540+430*math.cos(i*2.2), 760+230*math.sin(i*1.7), 60, max(0, math.sin(t*4+i*1.3))**4) for i in range(8)]
    over(im, arr(s)); im = bloom(im, .95); dust(im, t, 160, 1.); return im, None
def sc_gift(t, D):
    lf = CAM.get('gift_light', (.6, .3)); fl = 1+.08*math.sin(t*8)+.05*math.sin(t*19)
    im, dep, c = drawill('gift', 'night', t, cams('gift', D, [(0, .5, .25, 1.6), (1.0, .5, .52, 1.06), (2.4, .5, .54, 1.12), (3.3, .5, .72, 1.70), (D, .5, .72, 1.86)]), lf, lp=clamp(.3+t/1.2), pp=clamp((t-.02)/1.15), amb=.62*fl, kd=.8*fl, em=.2*fl, fog=.20, seed=6, R=900)
    im = bloom(im, 1.05); glows(im, 'gift', c, t, clamp(t-.3)); twinkle(im, 'gift', c, t, 14, 1.); snow(im, t+3, dep, cam=(c[0]*500, c[1]*900)); return im, dep
def sc_star(t, D):
    im, dep, c = drawill('star', 'night', t, cams('star', D, [(0, .5, .18, 2.1), (1.3, .5, .46, 1.10), (D, .5, .52, 1.02)]), CAM.get('star_pos', (.5, .16)), lp=clamp(.5+t/.8), pp=clamp(.25+t/.8), amb=.62, kd=.5, em=.2, fog=.22, seed=7, R=1500)
    im = bloom(im, 1.15); x, y = toscreen(c, *CAM.get('star_pos', (.5, .16))); s, cr = surf(); q = 1+.12*math.sin(t*5)
    for a, w, ln in ((0, 10, 660), (math.pi/2, 12, 900), (math.pi/4, 5, 330), (-math.pi/4, 5, 330)):
        for sg in (0, math.pi): cr.save(); cr.translate(x, y); cr.rotate(a+sg); l2 = ln*q; cr.move_to(0, -w); cr.line_to(l2, 0); cr.line_to(0, w); cr.close_path(); cr.set_source(lin(0, 0, l2, 0, [(0, (1, .98, .88, 1)), (.25, (1, .85, .52, .6)), (1, (1, .7, .3, 0))])); cr.fill(); cr.restore()
    over(im, arr(s)); glows(im, 'star', c, t, clamp(t-.2)); twinkle(im, 'star', c, t, 70, .9); snow(im, t+11, dep, 330, cam=(c[0]*500, c[1]*900)); return im, dep
def sc_cta(t, D):
    def room():                                                              # the drawn Christmas room, once, fully lit
        im, dep, c = drawill('tree', 'fire', 9., [(0, .5, .5, 1.09), (99, .5, .5, 1.09)], (.5, .35), lp=1, pp=1, amb=.58, kd=.55, em=.2, fog=.10, seed=5, R=1300, par=0, dk=0); baubles(im, c, 9., 1.); return cv2.GaussianBlur(im, (0, 0), 1.6), c
    bk, bc = cache('cbk', room); t0 = T0('cta'); z = 1.20+.012*t; q0 = 1-eio((t-.0)/1.3); fv = .755-.10*q0; oy = 1920*.5-(H/2+(fv-bc[1])*SH*bc[2]*B0)*z; ox = 540-540*z+10*math.sin(t*.5)
    im = cv2.warpAffine(bk, np.array([[z, 0, ox], [0, z, oy]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); im = cv2.convertScaleAbs(im, alpha=.86); F = []
    for i, (x, y, r) in enumerate(cache('baub', lambda: np.load(V8+'/tree_b.npy'))):     # fairy lights blinking on the tree
        X, Y = toscreen(bc, x/SW, y/SH); X = X*z+ox; Y = Y*z+oy; f = max(0, math.sin(t*(2+i % 5*.5)+i*2.3))**2; c3 = ((60, 80, 255), (90, 200, 255), (255, 190, 120))[i % 3]
        if f > .05: F.append((X, Y, 34+22*f, 255, .55*f, *c3))
    parts(im, np.array(F, np.float32)); s, cr = surf()
    cr.set_source(lin(0, 1230, 0, 1620, [(0, (.05, .01, .02, 0)), (.55, (.05, .01, .02, .50)), (1, (.03, .01, .02, .74))])); cr.rectangle(0, 1230, W, 690); cr.fill(); cr.set_source(lin(0, 0, 0, 620, [(0, (.05, .01, .02, .62)), (1, (.05, .01, .02, 0))])); cr.rectangle(0, 0, W, 620); cr.fill()
    op = back((t-.75)/.7, 1.2) if t > .75 else 0; wig = math.sin(t*34)*7*clamp((t-.2)/.2)*clamp((.78-t)/.1); tf = wtime(12, 'follow')-t0; tm = wtime(12, 'merry')-t0; end = eio((t-tf+.15)/.5)
    op *= .56-.24*eio((t-tm+.2)/.6); y0 = gift(cr, 540+wig, 1335-900*(1-clamp(t/.32)**1.7)+(-34*math.sin(clamp((t-.32)/.26)*math.pi)), 404, op, t, 1.5+.2*math.sin(t*6)); over(im, arr(s)); im = bloom(im, 1.)
    F = []
    if t > .75:
        for i in range(170):                                                 # sparks pouring out of the box
            r2 = random.Random(i); per = r2.uniform(1.3, 2.8); a = ((t-.75+r2.uniform(0, 2.8))/per) % 1
            if t-.75 < a*per*.6: continue
            F.append((540+(r2.uniform(-120, 120))*(1+3.2*a)+30*math.sin(a*6+i), y0-a*r2.uniform(500, 1050), r2.uniform(1.8, 6)*(1-.5*a), 255, (1-a)*min(1, a*7)*(.5+.5*math.sin(t*12+i)**2), 90+r2.random()*60, 190, 255))
        parts(im, np.array(F, np.float32))
    s, cr = surf(); tc = wtime(11, 'comment')-t0; th = wtime(11, 'share')-t0
    if end < 1:
        a = 1-end; q = back((t-.95)/.5); 
        if q > 0 and t < tc-.05+9: goldtext(cr, 'WHAT GIFT', 540, 300-60*end, 104*q, 'Cinzel Decorative', True, a*clamp(q), 7, 2, sheen=(t-1.4)/.8); goldtext(cr, 'DO YOU WANT?', 540, 412-60*end, 80*q, 'Cinzel Decorative', True, a*clamp(q), 6, 0, sheen=(t-1.6)/.8)
        for i, (k, lab, ton) in enumerate((('comment', 'COMMENT', tc), ('share', 'SHARE', th), ('save', 'SAVE', th+.75))):
            u = back((t-1.0-.12*i)/.7, 1.3)
            if t < 1.0+.12*i: continue
            x = 540+(i-1)*300*u; y = y0+(566-y0)*u-120*math.sin(clamp((t-1.0-.12*i)/.7)*math.pi)+9*math.sin(t*2.2+i*1.4); hot = math.exp(-((t-ton-.18)/.32)**2); sz = (1.10+.42*hot)*clamp(u*1.4)
            if hot > .05: glint(cr, x+66, y-62, 74*hot, hot)
            icon(cr, k, x, y, sz, a*clamp(u*2)); face(cr, 'Outfit', 27, True); tr = 5; w = sum(adv(cr, c) for c in lab)+tr*(len(lab)-1); xx = x-w/2
            for c in lab: cr.move_to(xx, y+112+22*hot); cr.set_source_rgba(1, .93, .78, a*clamp((t-1.6)/.3)); cr.show_text(c); xx += adv(cr, c)+tr
    if t > tf-.1:                                                             # follow button gets pressed
        q = back((t-tf+.1)/.4); pr = clamp((t-tf-.85)/.12)-clamp((t-tf-.97)/.2); done = t > tf+.97; sc = q*(1-.10*pr); y = 372+(640-372)*(1-eio((t-tm+.25)/.6))*1.0; cr.save(); cr.translate(540, y+(-40 if t < tm else -40)); cr.scale(sc*(1-.28*eio((t-tm+.25)/.6)), sc*(1-.28*eio((t-tm+.25)/.6)))
        w, h = 470, 118; r = h/2; cr.new_sub_path(); cr.arc(w/2-r, 0, r, -math.pi/2, math.pi/2); cr.arc(-w/2+r, 0, r, math.pi/2, 1.5*math.pi); cr.close_path(); cr.set_source(lin(-w/2, -r, w/2, r, GOLDS if not done else [(0, (.72, .08, .12)), (1, (.44, .03, .08))])); cr.fill_preserve(); cr.set_line_width(4); cr.set_source_rgb(1, .88, .58); cr.stroke()
        face(cr, 'Outfit', 46, True); tx = 'FOLLOW  +' if not done else 'FOLLOWING'; tr = 6; ww = sum(adv(cr, c) for c in tx)+tr*(len(tx)-1); xx = -ww/2
        for c in tx: cr.move_to(xx, 17); cr.set_source_rgb(*((.24, .05, .05) if not done else (1, .93, .78))); cr.show_text(c); xx += adv(cr, c)+tr
        if .85 < t-tf < 1.5: qq = (t-tf-.9)/.6; [glint(cr, math.cos(i*.785)*(240+120*qq), math.sin(i*.785)*(70+120*qq), 40*(1-qq), 1-qq) for i in range(8) if qq > 0]
        cr.restore()
    if t > tm-.1:
        for tx, y, sz, d in (('Merry', 640, 262, 0.), ('Christmas', 856, 250, .45)):
            u = eio((t-tm+.1-d)/.75); face(cr, 'Great Vibes', sz); w = adv(cr, tx); x0 = 540-w/2; cr.save(); cr.rectangle(x0-80, y-sz, (w+160)*u, sz*1.6); cr.clip(); goldtext(cr, tx, 540, y, sz, 'Great Vibes', False, 1, 6, sheen=(t-tm-1.1-d)/.9); cr.restore()
            if 0 < u < 1: glint(cr, x0-80+(w+160)*u, y-70-40*math.sin(u*9), 96, 1)
    over(im, arr(s))
    if t > tm:
        s, cr = surf(); u = (t-tm)*.40-.05; path = lambda q: (-160+q*1420, 330-150*math.sin(q*2.7)); team(cr, path, u, t, .80, (.98, .76, .36)); over(im, arr(s)); F = []
        for i in range(90): age = i*.02; r2 = random.Random(i); px, py = path(u-.36-age*.35); F.append((px+r2.uniform(-30, 30)*age, py+r2.uniform(-30, 30)*age+40*age, r2.uniform(1.5, 4.6), 255, max(0, 1-age/1.8)*(.4+.6*math.sin(t*13+i)**2), 110, 205, 255))
        parts(im, np.array(F, np.float32))
    snow(im, t+5, None, 230, a=.75); dust(im, t, 120, .8); return im, None
def blurbg(n, palette, k, sig=9):
    A = ill(n); o = cv2.LUT(cv2.cvtColor(A['tone'], cv2.COLOR_GRAY2BGR), PAL[palette][np.linspace(0, 1023, 256).astype(int)][None].copy().reshape(256, 1, 3)); o = cv2.resize(o, (W//4, H//4), interpolation=cv2.INTER_AREA)
    if sig > 10:                                                              # lens bokeh: discs instead of a plain blur
        ke = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)).astype(np.float32); f = (o.astype(np.float32)/255)**3; f = cv2.filter2D(f, -1, ke/ke.sum()); o = np.clip((f*1.3)**(1/3)*255, 0, 255).astype(np.uint8)
    else: o = cv2.GaussianBlur(o, (0, 0), sig)
    return cv2.convertScaleAbs(cv2.resize(o, (W, H), interpolation=cv2.INTER_CUBIC), alpha=k)
def vigmap(lo, hi=1.):
    y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; e = np.clip((np.maximum(np.abs(x)*1.0, 0)**6+np.abs(y)**6), 0, 1); return np.repeat(np.clip((hi-(hi-lo)*e)*255, 0, 255).astype(np.uint8)[..., None], 3, 2)
SC = dict(roof=sc_roof, nicholas=sc_nicholas, map=sc_map, cloak=sc_cloak, family=sc_family, drop=sc_drop, hearth=sc_hearth, tree=sc_tree, names=sc_names, gift=sc_gift, star=sc_star, cta=sc_cta)
# ------------------------------------------------------------------ transitions (a different one on every cut)
TR = dict(nicholas='dive', map='ink', cloak='whip', family='depth', drop='fall', hearth='impact', tree='ember', names='split', gift='blizzard', star='pull', cta='flare')
def warp(im, z, x=540, y=860, dx=0, dy=0): M = cv2.getRotationMatrix2D((x, y), 0, z); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def noise(seed): 
    r = np.random.default_rng(seed); n = sum(cv2.resize(r.random((int(g*1.78), g)).astype(np.float32), (W//2, H//2), interpolation=cv2.INTER_CUBIC)*a for g, a in ((5, 1.), (14, .5), (40, .25), (110, .13))); return (n-n.min())/np.ptp(n)
def masked(A, B, n, u, soft, edge, gain=1.):
    m = np.clip((u*(1+2*soft)-soft-n)/soft*.5+.5, 0, 1); o = np.empty_like(A); M = cv2.resize((m*255).astype(np.uint8), (W, H)); K.mixm(P(o), P(A), P(B), P(M), W*H); e = (np.clip(1-np.abs(m-.5)*2, 0, 1)*255*gain).astype(np.uint8); e = cv2.resize(cv2.GaussianBlur(e, (0, 0), 3), (W, H)); return cv2.add(o, cv2.merge([cv2.convertScaleAbs(e, alpha=c/255) for c in edge]))
def transition(kind, A, B, u, dep, t):
    e = eio(u); a = math.sin(u*math.pi)
    if kind == 'dive': return cv2.addWeighted(cv2.blur(warp(A, 1+2.4*e**1.5), (int(1+16*a) | 1,)*2), 1-clamp((u-.35)/.4), warp(B, .62+.38*eout(u)) if u < 1 else B, clamp((u-.35)/.4), 0)
    if kind == 'ink': return masked(A, B, cache('n1', lambda: noise(1)), u, .10, (120, 200, 255), .9)
    if kind == 'whip':
        o = int(e*W); c = np.concatenate([A, B], 1)[:, o:o+W]; return cv2.blur(np.ascontiguousarray(c), (int(1+150*a) | 1, 1))
    if kind == 'depth' and dep is not None: return masked(A, B, 1-cv2.resize(dep, (W//2, H//2)).astype(np.float32)/255*.8-.2*cache('n2', lambda: noise(2)), u, .16, (90, 170, 255), .8)
    if kind == 'fall':
        o = int(e*H); c = np.concatenate([A, B], 0)[o:o+H]; return cv2.blur(np.ascontiguousarray(c), (1, int(1+220*a) | 1))
    if kind == 'impact':
        q = clamp(u/.16) if u < .16 else 1-clamp((u-.16)/.84); src = A if u < .16 else warp(B, 1+.35*(1-eout((u-.16)/.84))); return cv2.addWeighted(src, 1, np.full_like(A, (132, 184, 250)), .86*q*q, 0)
    if kind == 'ember': return masked(A, B, cache('n3', lambda: noise(3)*.6+.4*np.linspace(1, 0, H//2, dtype=np.float32)[:, None]), u, .07, (30, 130, 255), 1.6)
    if kind == 'split':
        o = int(eio(u)*W/2); c = B.copy() if u < 1 else B; c = warp(B, 1.25-.25*eout(u))
        if o < W//2: c[:, :W//2-o] = A[:, o:W//2]; c[:, W//2+o:] = A[:, W//2:W-o]; c[:, max(0, W//2-o-5):W//2-o] = (130, 210, 255); c[:, W//2+o:W//2+o+5] = (130, 210, 255)
        return c
    if kind == 'blizzard':
        n = cache('n4', lambda: cv2.blur((np.random.default_rng(4).random((H//2, W*2)) > .985).astype(np.float32)*255, (61, 5))); o = int(u*W); s = cv2.resize(np.clip(n[:, o:o+W//2]*9*a, 0, 255).astype(np.uint8), (W, H)); src = cv2.addWeighted(A, 1-clamp((u-.35)/.3), B, clamp((u-.35)/.3), 0); src = cv2.addWeighted(src, 1, np.full_like(A, (250, 238, 226)), .72*a*a, 0); return cv2.add(src, cv2.cvtColor(s, cv2.COLOR_GRAY2BGR))
    if kind == 'pull': return cv2.addWeighted(warp(A, 1-.55*e), 1-clamp((u-.25)/.45), warp(B, 2.0-1.0*eout(u)), clamp((u-.25)/.45), 0)
    if kind == 'flare':
        src = cv2.addWeighted(A, 1-clamp((u-.3)/.4), B, clamp((u-.3)/.4), 0); s, cr = surf(); glint(cr, 540, 420, 1500*a, .9*a); lay = cv2.GaussianBlur(cv2.resize(arr(s), (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), 4); src = cv2.add(src, cv2.resize(lay[..., :3], (W, H))); return cv2.addWeighted(src, 1, np.full_like(A, (170, 220, 255)), .5*a**3, 0)
    return cv2.addWeighted(A, 1-u, B, u, 0)
# ------------------------------------------------------------------ captions: chunks, real word timing, two fonts, changing motion
BODY, KWF = 'Outfit', 'Berkshire Swash'; STY = ['pop', 'rise', 'track', 'flip', 'slide', 'blur', 'wave', 'drop']
def chunks():
    C = []
    for l in L:
        cur = []; n = 0
        for i, w in enumerate(l['words']):
            cur.append(w); n += len(w['w'])+1; left = len(l['words'])-i-1
            if (w['w'][-1] in ',.!?' and n > 9) or (n > 26 and left > 1) or left == 0: C.append(cur); cur = []; n = 0
    for i, c in enumerate(C): c_end = C[i+1][0]['t0']-.06 if i+1 < len(C) else D+1; C[i] = dict(w=c, t0=c[0]['t0']-.08, t1=min(c_end, c[-1]['t1']+1.4), st=STY[i % len(STY)])
    return C
CH = [c for c in (chunks() if L else []) if c['w'][0]['w'] != 'Merry']
def caption(cr, t):
    c = next((c for c in CH if c['t0'] <= t < c['t1']), None)
    if not c: return False
    ws = c['w']; M = []
    for w in ws: face(cr, KWF if w['k'] else BODY, 82 if w['k'] else 55, not w['k']); M.append(adv(cr, w['w'])+(42 if w['k'] else 0))
    face(cr, BODY, 55, True); sp = adv(cr, ' ')*1.15; rows = [[]]; x = 0
    for i, m in enumerate(M):
        if x+m > 860 and rows[-1]: rows.append([]); x = 0
        rows[-1].append(i); x += m+sp
    out = clamp((c['t1']-t)/.14); st = c['st']
    for r, row in enumerate(rows):
        y = 1452+(r-(len(rows)-1)/2)*98; x = 540-(sum(M[i] for i in row)+sp*(len(row)-1))/2
        for i in row:
            w = ws[i]; u = t-w['t0']+.07; k = w['k']; e = eout(u/.24)
            if u > 0:
                cr.save(); cr.translate(x+M[i]/2, y); a = clamp(u/.12)*out; b = back(u/.32, 2.2)
                if st == 'pop': cr.scale(.4+.6*b, .4+.6*b)
                elif st == 'rise': cr.translate(0, 52*(1-e))
                elif st == 'flip': cr.scale(1, max(.02, b))
                elif st == 'slide': cr.translate((90 if i % 2 else -90)*(1-e), 0)
                elif st == 'drop': cr.translate(0, -70*(1-b))
                elif st == 'blur': cr.scale(1.5-.5*e, 1.5-.5*e)
                elif st == 'wave': cr.translate(0, -16*math.sin(clamp(u/.5)*math.pi*2)*(1-clamp(u/.5)))
                if k: q = 1+.12*math.sin(clamp((u-.1)/.4)*math.pi); cr.scale(q, q)
                tr = 9*(1-eout(u/.5)) if st == 'track' else 0
                if k: goldtext(cr, w['w'], 0, 6, 82, KWF, False, a, 5, tr, sheen=(u-.25)/.5)
                else:
                    face(cr, BODY, 55, True); q = -M[i]/2-tr*(len(w['w'])-1)/2
                    for ch in w['w']:
                        cr.move_to(q, 0); cr.text_path(ch); cr.set_source_rgba(.05, .01, .03, .75*a); cr.set_line_width(8); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgba(1, .985, .95, a); cr.fill(); q += adv(cr, ch)+tr
                cr.restore()
            x += M[i]+sp
    return True
# ------------------------------------------------------------------ frame
VIG = None
def frame(t, fi):
    global VIG
    if VIG is None:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; v = 1-.46*np.clip((y-.60)/.22, 0, 1)**1.3*(1-.35*np.clip((y-.86)/.14, 0, 1))-.20*np.clip((.10-y)/.10, 0, 1)-.16*np.abs(x)**5; VIG = np.ascontiguousarray((np.clip(v, 0, 1)*255).astype(np.uint8))
        g = np.random.default_rng(9).normal(0, 1, (700, 700)).astype(np.float32); frame.g = np.clip(cv2.GaussianBlur(g, (0, 0), .7)*9.5, -30, 30).astype(np.int8)
        q = np.arange(256)/255.; c = q+.085*np.sin((q-.5)*2*math.pi)*(q*(1-q)*4); lut = np.stack([c*.985+.012*(1-q)**2, c, np.clip(c*1.02, 0, 1)]); frame.l = np.ascontiguousarray(np.clip(lut*255, 0, 255).astype(np.uint8))
    si = max(i for i, s in enumerate(S) if t >= s['t0'] or i == 0); s = S[si]; lt = t-s['t0']; im, dep = SC[s['n']](lt, s['t1']-s['t0'])
    TD = dict(impact=.62, fall=.40, whip=.36).get(TR.get(s['n']), .55)
    if si and lt < TD: p = S[si-1]; A, _ = SC[p['n']](t-p['t0'], p['t1']-p['t0']); im = transition(TR[s['n']], A, im, lt/TD, dep, t)
    if t < .55:                                                              # the single opening jerk + shake
        k = fi; SHX = [0, 34, -40, 26, -18, 12, -8, 5, -3, 1]; SHY = [0, -22, 18, -12, 9, -5, 3, -2, 1, 0]; dx = SHX[k]*1.5 if k < 10 else 0; dy = SHY[k]*1.5 if k < 10 else 0; im = warp(im, 1.05+.20*(1-eout(t/.35)), 540, 700, dx, dy)
        if 0 < fi < 5: im = cv2.addWeighted(im, 1, np.full_like(im, (190, 225, 255)), .55*(1-fi/5), 0)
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
if __name__ == '__main__':
    if sys.argv[1] == 'sheet': sheet([float(x) for x in sys.argv[2].split(',')], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else .25, int(sys.argv[5]) if len(sys.argv) > 5 else 6)
    else: render(int(sys.argv[2]), int(sys.argv[3]) if int(sys.argv[3]) > 0 else int(D*FPS), sys.argv[4])
