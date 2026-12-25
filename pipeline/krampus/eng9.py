"""Krampus reel: drawn engravings + motion graphics, black / blood red / icy blue"""
import sys; sys.path.insert(0, '/home/claude/work/v9')
from core import *
import core, inspect, vec, vec9
from vec9 import *
_src = inspect.getsource(vec.icon).replace('def icon(', 'def icon9(').replace('(1, .97, .82, a)', '(1, .93, .88, a)').replace('(.99, .80, .42, a)', '(.90, .20, .15, a)').replace('(.80, .48, .16, a)', '(.45, .02, .04, a)').replace('.20, .03, .06, a', '.06, 0, .01, a'); exec(_src)
TIT, SUB, BODY, KWF = 'Pirata One', 'IM FELL English SC', 'Barlow Condensed SemiBold', 'Pirata One'
GR = dict(red=[(0, (1, .80, .70)), (.34, (.96, .24, .17)), (.52, (.62, .03, .05)), (.60, (1, .42, .30)), (1, (.48, .01, .03))],
          ice=[(0, (1, 1, 1)), (.36, (.78, .92, .99)), (.52, (.36, .56, .68)), (.60, (.90, .98, 1)), (1, (.36, .54, .66))],
          bone=[(0, (1, .98, .92)), (.38, (.94, .88, .78)), (.52, (.62, .54, .46)), (.60, (.98, .94, .86)), (1, (.60, .50, .42))])
def ftext(cr, s, x, y, sz, f=TIT, g='red', a=1., ext=8, track=0, sheen=None, glow=0., center=True, bold=False):
    """big gothic lettering: extruded, light-edged"""
    face(cr, f, sz, bold); ws = [adv(cr, c) for c in s]; tw = sum(ws)+track*(len(s)-1); x0 = x-tw/2 if center else x
    def path():
        q = x0
        for c, w in zip(s, ws): cr.move_to(q, y); cr.text_path(c); q += w+track
    if glow > 0:
        for k in (46, 28, 14): path(); cr.set_line_join(1); cr.set_line_width(k); cr.set_source_rgba(.95, .06, .05, .10*glow*a) if g == 'red' else cr.set_source_rgba(.45, .80, 1, .08*glow*a); cr.stroke()
    for k in range(ext, 0, -1): cr.save(); cr.translate(k*.4, k); path(); cr.set_source_rgba(.10, .0, .015, a) if g != 'ice' else cr.set_source_rgba(.01, .03, .06, a); cr.fill(); cr.restore()
    path(); cr.set_source(lin(0, y-sz*.72, 0, y+sz*.14, [(o, (*c, a)) for o, c in GR[g]])); cr.fill_preserve(); cr.set_line_width(max(1.2, sz*.010)); cr.set_source_rgba(1, .90, .84, .55*a); cr.stroke()
    if sheen is not None and -.2 < sheen < 1.2:
        cr.save(); path(); cr.clip(); c = x0+tw*sheen; cr.set_source(lin(c-70, y-40, c+70, y, [(0, (1, 1, 1, 0)), (.5, (1, 1, 1, .85*a)), (1, (1, 1, 1, 0))])); cr.paint(); cr.restore()
    cr.new_path(); return x0, tw
def label(cr, s, x, y, sz=34, a=1., tr=8, col=(.94, .90, .84), f=BODY, center=True, n=None):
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

def sc_shadow(t, D):
    l = G('k_wall_light', (.913, .521)); mu, mv = G('k_wall_moon', (.39, .209)); tk = wtime(1, 'something'); th = wtime(1, 'horns'); red = eio((t-tk+.1)/1.0); jit = 1-.6*(t > tk)*(t < tk+1.1)*(math.sin(t*47)*math.sin(t*13.7) > .35); fl = FL(t, .05)
    PAL['wallmix'] = cv2.addWeighted(PAL['ice'], 1-.72*red, PAL['blood'], .72*red, 0); BG['wallmix'] = BG['ice']; FOGC['wallmix'] = FOGC['ice']
    im, dep, c = drawill('k_wall', 'wallmix', t, cams('k_wall', D, [(0, .5, .50, 1.16), (.9, .5, .50, 1.07), (tk-.3, .47, .52, 1.12), (tk+1.1, .45, .43, 1.20), (D, .43, .39, 1.42)]), lambda q: (mu+.02*math.sin(q), mv+.05), lp=1, pp=1, amb=.58*fl, kd=.42*fl, em=.0, fog=.30, R=1500, dk=1.5, orb=lambda q: (46*math.sin(q*.75-.6), 30*math.cos(q*.6)))
    x, y = toscreen(c, mu, mv); s, cr = surf(); cr.set_source(rad(x, y, 620*c[2], [(0, (.90, .96, 1, .20*(1-red))), (.12, (.66, .80, .92, .15*(1-red))), (1, (.4, .6, .9, 0))])); cr.paint(); cr.set_source(rad(x, y, 760*c[2], [(0, (1, .26, .16, .40*red)), (.3, (.9, .10, .07, .20*red)), (1, (.6, 0, 0, 0))])); cr.paint(); over(im, arr(s))
    u = eio((t-tk+.15)/1.9); thr = G('k_wall_sky', 30)
    if t > tk-.15:                                                           # the giant rises behind the roofs, in front of the moon
        kx, ky, kz = G('k_wall_beast', (.375, .42, .80)); X, Y = toscreen(c, kx, ky); z = kz*c[2]*(1+.10*u); Y += 900*(1-u)*kz
        shade(im, lambda cr: (cr.translate(X+10*math.sin(t*1.3), Y), cr.scale(z, z), krampus_front(cr, t, 1, eio((t-th)/1.0))), 2, 1.6, .97, dep, thr, 9, (14, 4, 8), rim=(50, 46, 190)); s, cr = surf(); cr.translate(X+10*math.sin(t*1.3), Y); cr.scale(z, z); eyepair(cr, 0, -350+6*math.sin(t*2.1), 60, clamp((t-th+.1)/.25), t, 0, eout((t-th+.1)/.3)); over(im, arr(s), dep, thr, 9)
    fogbank(im, t, .42, .50, (92, 70, 50) if red < .5 else (52, 34, 84), 60, 6)
    gx, gy, k = G('k_wall_feet', (.42, .815, .43)); X, Y = toscreen(c, gx, gy); z = c[2]*k; px = X-70*z+170*z*eout(t/2.6)+26*z*t
    shade(im, lambda cr: (cr.translate(px, Y-4), cr.transform(cairo.Matrix(z, 0, -.25*z, -1.35*z, 0, 0)), santa_side(cr, t)), 2, 5, .62)      # long shadow on the cobbles
    s, cr = surf(); cr.save(); cr.translate(px, Y); cr.scale(z, z); santa_side(cr, t, (.27, .02, .035), True); cr.restore(); lay = arr(s); m = lay[..., 3]; r_ = cv2.subtract(m, np.roll(m, (4, 3), (0, 1))); over(im, lay); r_ = cv2.GaussianBlur(r_, (0, 0), 1.0); col = (255, 236, 214) if red < .5 else (90, 110, 255); im = cv2.add(im, cv2.merge([cv2.convertScaleAbs(r_, alpha=q/255*.95) for q in col]))
    im = np.ascontiguousarray(im) if jit == 1 else np.ascontiguousarray(dark(im, jit)); im = bloom(im, .85); glows(im, 'k_wall', c, t, fl*jit); snow(im, t, dep, 420, cam=(c[0]*500, c[1]*900), wind=90)
    if t < 2.45:
        o = clamp((2.4-t)/.3); s, cr = surf(); z = 1+.05*(1-eout(t/.45)); cr.translate(540, 372-60*(1-eout(o))); cr.scale(z, z); label(cr, 'THE DARK SIDE OF', 0, -100, 54, o, 9, (.94, .97, 1), SUB); ftext(cr, 'Santa', 0, 120, 310, TIT, 'red', o, 13, 4, (t-.35)/.8, 1.); over(im, arr(s))
    return im, dep
def sc_krampus(t, D):
    tk = wtime(2, 'krampus')-T0('krampus'); e = G('k_face_eyes', [(.4, .4, .05), (.6, .4, .05)]); fl = FL(t, .07); on = clamp((t-.25)/.35)
    COL['k_face'] = ('bonep', 'hell'); im, dep, c = drawill('k_face', 'blood', t, cams('k_face', D, [(0, .5, .40, 2.6), (.9, .5, .46, 1.20), (tk+.1, .5, .46, 1.16), (tk+.5, .5, .48, 1.07), (D, .5, .47, 1.20)]), lambda q: (.5+.35*math.sin(q*1.4), .30), lp=clamp(.35+t/.9), pp=clamp((t+.1)/.9), amb=.40*fl, kd=.62*fl, em=.0, fog=.10, seed=1, R=1000, par=.06, dk=lambda q: 1.0+3.4*eio((q-tk-.1)/1.3), orb=lambda q: (40*math.sin(q*1.7), 16*math.cos(q*1.3)))
    s, cr = surf()
    for u, v, w in e: x, y = toscreen(c, u, v); R = w*W*c[2]; f = on*(.85+.15*math.sin(t*17)); cr.set_source(rad(x, y, R*3.6, [(0, (1, .86, .40, .95*f)), (.12, (1, .55, .12, .85*f)), (.30, (1, .18, .05, .42*f)), (1, (1, .05, .02, 0))])); cr.arc(x, y, R*3.6, 0, 7); cr.fill(); glint(cr, x, y, R*4.2*(.7+.3*math.sin(t*5)), .55*f, (1, .55, .35))
    over(im, arr(s)); im = bloom(im, .9); mx, my = toscreen(c, *G('k_face_mouth', (.5, .62))); F = []
    for i in range(70):                                                      # breath freezing in the cold
        r = random.Random(i); q = ((t*.62+r.random()*.35) % 1.0); F.append((mx+r.uniform(-60, 60)+r.uniform(-260, 260)*q, my+40+260*q*r.random()-60*q, 20+130*q, 255, .085*math.sin(q*math.pi)*on, 210, 190, 176))
    parts(im, np.array(F, np.float32)); embers(im, t, 90, a=.8); snow(im, t+4, None, 160, a=.7)
    if t > tk-.05:
        s, cr = surf(); n = 'Krampus'; y = 1500; face(cr, TIT, 300); ws = [adv(cr, q) for q in n]; x = 540-sum(ws)/2
        cr.set_source(lin(0, 1150, 0, 1640, [(0, (0, 0, 0, 0)), (.55, (.02, 0, .01, .74)), (1, (0, 0, 0, .2))])); cr.rectangle(0, 1150, W, 490); cr.fill()
        for i, q in enumerate(n):
            u = (t-tk-i*.045)/.24; x2 = x+ws[i]/2; x += ws[i]
            if u > 0: z = 1+1.5*(1-eout(u)); cr.save(); cr.translate(x2, y-90); cr.rotate((1-eout(u))*(.5 if i % 2 else -.5)); cr.scale(z, z); ftext(cr, q, 0, 90, 300, TIT, 'red', clamp(u*2), 14, 0, (t-tk-.6)/.7-i*.10 if t > tk+.5 else None, 1.); cr.restore()
        over(im, arr(s)); im = split(im, 16*math.exp(-(t-tk)*7))
    return im, dep
def sc_beast(t, D):
    tg = wtime(3, 'goat')-T0('beast'); td = wtime(3, 'demon')-T0('beast'); tc = wtime(3, 'chains')-T0('beast'); a1 = clamp((t-tg+.25)/.35); a2 = clamp((t-td+.25)/.35); fl = FL(t, .05)
    PAL['L9'] = cv2.addWeighted(PAL['steel'], 1-a1, PAL['ice'], a1, 0); PAL['R9'] = cv2.addWeighted(PAL['steel'], 1-a2, PAL['blood'], a2, 0); COL['k_beast'] = ('L9', 'R9'); A = ill('k_beast')
    if 'wm' not in A:
        xx = np.arange(SW, dtype=np.float32)[None]; yy = np.arange(SH, dtype=np.float32)[:, None]; m = np.clip((xx-SW*G('k_beast_mid', .5)+(yy-SH*.5)*.10+18*np.sin(yy*.02)+9*np.sin(yy*.07))/16+.5, 0, 1); A['wm'] = np.ascontiguousarray(np.stack([(1-m)*255, m*255]).astype(np.uint8))
    im, dep, c = drawill('k_beast', 'steel', t, cams('k_beast', D, [(0, .5, .80, 1.7), (.95, .5, .5, 1.06), (tc-.8, .5, .5, 1.12), (tc+.1, .5, .62, 1.50), (D, .5, .64, 1.60)]), lambda q: (.5+.45*math.sin(q*.8+.6), .25), lp=clamp(.3+t/1.2), pp=clamp((t-.0)/1.0), amb=.72*fl, kd=.50*fl, em=.0, fog=.30, seed=2, R=1100, dk=1.6, orb=lambda q: (-92*math.cos(math.pi*clamp(q/D)), 14*math.sin(q)))
    ex, ey = toscreen(c, *G('k_beast_eye', (.4848, .2377))); s, cr = surf(); eyepair(cr, ex, ey, 33*c[2], clamp((t-.35)/.4), t, 0, 1.2); over(im, arr(s)); im = bloom(im, .8); fogbank(im, t, .55, .52); snow(im, t+2, dep, 380, cam=(c[0]*500, c[1]*900), wind=-70); s, cr = surf(); o = clamp((tc-.35-t)/.3)
    x0, _ = toscreen(c, G('k_beast_mid', .5), .5)
    if a1 > 0 and o > 0: ln = eout((t-tg+.25)/.7); cr.set_source(lin(0, 960-900*ln, 0, 960+900*ln, [(0, (.8, .1, .1, 0)), (.5, (1, .86, .80, .85*o)), (1, (.8, .1, .1, 0))])); cr.rectangle(x0-1.5, 960-900*ln, 3, 1800*ln); cr.fill()
    for tx, tt, g, sx in (('Goat', tg, 'ice', -1), ('Demon', td, 'red', 1)):
        u = (t-tt+.10)/.40
        if u > 0 and o > 0: e = eout(u); x = 540+sx*(278+340*(1-e)); cr.save(); cr.translate(x, 340); cr.scale(1, .62); cr.set_source(rad(0, 0, 330, [(0, (.01, .01, .02, .74*clamp(u)*o)), (.6, (.01, .01, .02, .45*clamp(u)*o)), (1, (0, 0, 0, 0))])); cr.arc(0, 0, 330, 0, 7); cr.fill(); cr.restore(); label(cr, 'HALF', x, 262, 52, clamp(u)*o, 14, (.86, .94, 1) if sx < 0 else (1, .74, .66), SUB); ftext(cr, tx, x, 400, 176, TIT, g, clamp(u*1.6)*o, 9, 2, (t-tt-.35)/.6, .8)
    over(im, arr(s))
    if t > tc-.75:                                                           # iron chains drag across the lens
        u = eout((t-tc+.75)/.9); s, cr = surf(); q = np.linspace(0, 1, 40); sg = 1-u
        for k, (yy, sp, w, ph) in enumerate(((1130, 1.0, 60, 0), (300, .8, 40, 1.7))):
            x = -160+q*1400-1500*sg*(1 if k == 0 else -1); y = yy+(190-60*k)*np.sin(q*math.pi)+40*np.sin(t*3.1*sp+q*5+ph)+(-260 if k else 120)*(q-.5); chain(cr, np.stack([x, y], 1), w, t, .95)
        over(im, arr(s))
    return im, dep
def sc_shoes(t, D):
    l = G('k_shoes_light', (.2, .5)); fl = FL(t, .09); tg = wtime(4, 'gifts')-T0('shoes'); COL['k_shoes'] = ('leather', 'blood')
    im, dep, c = drawill('k_shoes', 'warm', t, cams('k_shoes', D, [(0, .22, .52, 2.4), (1.0, .5, .50, 1.07), (tg-.55, .5, .50, 1.12), (tg+.25, .68, .52, 1.72), (D, .68, .52, 1.84)]), lambda q: (l[0]+.015*math.sin(q*9), l[1]+.01*math.sin(q*13)), lp=clamp(.3+t/1.0), pp=clamp((t-.0)/.95), amb=.56*fl, kd=.52*fl, em=.0, fog=.05, seed=3, R=1100, par=.05, orb=lambda q: (52*math.cos(math.pi*clamp(q/D)), 0))
    x0, y0 = toscreen(c, *G('k_shoes_f0', (.07, .27))); x1, y1 = toscreen(c, *G('k_shoes_f1', (.36, .63))); wave(im, x0, y0, x1, y1, t, 10*c[2]); im = np.ascontiguousarray(im); X, Y = toscreen(c, *G('k_shoes_mouth', (.778, .52))); k = c[2]*1.74; s, cr = surf()
    cr.save(); cr.move_to(X-80*k, Y-500*k); cr.line_to(X-80*k, Y+2*k); cr.curve_to(X-60*k, Y+26*k, X+40*k, Y+26*k, X+76*k, Y-10*k); cr.line_to(X+80*k, Y-500*k); cr.close_path(); cr.clip()
    for i, dx in enumerate((-40, 34, -2)):                                   # presents pop out of the boot
        u = back((t-tg+.22-i*.09)/.45, 1.9)
        if t < tg-.22+i*.09: continue
        cr.save(); cr.translate(X+dx*k, Y+(30+190*(1-u))*k); cr.rotate((-.22, .26, .02)[i]*u+.02*math.sin(t*3+i)); cr.scale(k, k)
        if i == 0:                                                           # candy cane
            for w, col in ((21, (.06, .01, .02)), (15, (.98, .95, .90))): cr.move_to(0, 0); cr.line_to(0, -130); cr.curve_to(0, -178, 58, -178, 56, -134); cr.set_line_width(w); cr.set_line_cap(1); cr.set_source_rgb(*col); cr.stroke()
            for q in range(9): yy = -8-q*17; cr.move_to(-7, yy+5); cr.line_to(7, yy-5); cr.set_line_width(6); cr.set_source_rgb(.84, .06, .08); cr.stroke()
            for q in range(3): an = math.pi-.2-q*.85; cr.move_to(28+22*math.cos(an), -142-22*math.sin(an)*.95); cr.line_to(28+36*math.cos(an-.2), -142-36*math.sin(an-.2)*.95); cr.stroke()
        elif i == 1:                                                         # star biscuit
            cr.translate(4, -92)
            for q in range(10): an = -math.pi/2+q*math.pi/5; r = 46 if q % 2 == 0 else 23; (cr.move_to if q == 0 else cr.line_to)(math.cos(an)*r, math.sin(an)*r)
            cr.close_path(); cr.set_line_join(1); cr.set_line_width(12); cr.set_source_rgb(.30, .12, .05); cr.stroke_preserve(); cr.set_source(rad(-10, -12, 60, [(0, (1, .82, .48)), (1, (.72, .38, .14))])); cr.fill(); cr.rectangle(-5, 40, 10, 90); cr.fill(); [(cr.arc(26*math.cos(q*1.257-1.57), 26*math.sin(q*1.257-1.57), 5, 0, 7), cr.set_source_rgb(1, .97, .92), cr.fill()) for q in range(5)]
        else: gift(cr, 0, 0, 82, 0, t)
        cr.restore()
    cr.restore(); u = t-tg
    if u > 0: g_ = math.exp(-u*1.2); cr.set_source(rad(X, Y-90*k, 330*k, [(0, (1, .82, .44, .40*g_)), (1, (1, .5, .1, 0))])); cr.arc(X, Y-90*k, 330*k, 0, 7); cr.fill(); [glint(cr, X+math.cos(i*2.1)*(30+9*i)*k, Y-90*k+math.sin(i*2.7)*(34+8*i)*k, 34*k*.6, max(0, math.sin(t*5+i*1.9))**3) for i in range(9)]
    over(im, arr(s)); im = bloom(im, 1.0); glows(im, 'k_shoes', c, t, fl); embers(im, t, 60, (*toscreen(c, .2, .60), 90*c[2]), .9); dust(im, t, 150, .9, 22); return im, dep
def sc_bed(t, D):
    tb = wtime(5, 'bells')-T0('bed'); tn = wtime(5, 'naughty')-T0('bed'); fl = 1-.35*(t < .5)*(math.sin(t*60) > 0); wx, wy = G('k_bed_light', (.35, .36))
    im, dep, c = drawill('k_bed', 'ice', t, cams('k_bed', D, [(0, .62, .66, 2.2), (.95, .5, .50, 1.07), (tb-.1, .47, .51, 1.13), (tb+.9, .42, .56, 1.42), (D, .41, .57, 1.52)]), (wx, wy), lp=clamp(.35+t/1.0), pp=clamp((t+.05)/.95), amb=.62*fl, kd=.34*fl, em=.0, fog=.10, seed=4, R=1300, par=.03, dk=.3)
    gm = glass('k_bed'); X, Y = toscreen(c, *G('k_bed_fig', (.35, .66))); rise = eio((t-tn+.15)/1.5); z = c[2]*G('k_bed_k', .50)*(.84+.16*rise); X += 9*math.sin(t*1.5); Y += 640*(1-rise)*z
    if rise > 0:
        def f(cr):
            cr.translate(X, Y); cr.scale(z, z); krampus_front(cr, t, 1, 0); q = eout((t-tb+.05)/.35)
            if q > 0:
                for g in (-1, 1): hd = (g*(250+8*math.sin(t*2+g)), 60+420*(1-q)); limb(cr, [(g*330, 520), (g*300, 260+200*(1-q)), hd], [120, 90, 60]); claw(cr, *hd, -math.pi/2+g*.10, 1.7, .33, 5, g*-.25)
        behind(im, gm, f, 2.2, .94); through(im, gm, lambda cr: (cr.translate(X, Y), cr.scale(z, z), eyepair(cr, 0, -350+6*math.sin(t*2.1), 58, clamp((t-tb)/.2), t, 0, eout((t-tb)/.28))))
    im = bloom(im, .8); dust(im, t, 90, .5, 10, (255, 230, 200))
    if t > tb-.35:                                                           # iron bells swing across the top
        u = back((t-tb+.35)/.5, 1.2); s, cr = surf()
        for i, (bx, s_, ph) in enumerate(((170, 1.05, 0), (560, .78, 1.3), (900, 1.15, 2.3))):
            an = .36*math.sin((t-tb)*8.2+ph); by = 60*s_-520*(1-u); bell(cr, bx, by, s_, an)
            for k in range(3):
                q = ((t-tb)*1.5+k/3+ph*.2) % 1
                if t > tb: cr.save(); cr.translate(bx-math.sin(an)*170*s_, by+170*s_); cr.new_sub_path(); cr.arc(0, 0, (120+230*q)*s_, .35, math.pi-.35); cr.set_line_width(5*(1-q)+.6); cr.set_source_rgba(.80, .92, 1, .5*(1-q)); cr.stroke(); cr.restore()
        over(im, arr(s))
    return im, dep
def callout(cr, x, y, x2, y2, tx, u, g='ice', sz=92, sub=None):
    """hairline runs from the drawing to a gothic label"""
    if u <= 0: return
    q = eout(u/.45); s = 1 if x2 > x else -1; r = 13+22*(1-eout(u/.6)); cr.set_line_width(3); cr.set_source_rgba(1, .90, .86, .95); cr.arc(x, y, r, 0, 7); cr.stroke(); cr.arc(x, y, 5, 0, 7); cr.set_source_rgba(1, .25, .18, 1); cr.fill()
    ex, ey = x+(x2-x)*q, y+(y2-y)*q; cr.move_to(x, y); cr.line_to(ex, ey); cr.set_source_rgba(1, .90, .86, .9); cr.stroke()
    if u > .3: a = clamp((u-.3)/.25); face(cr, TIT, sz); w = adv(cr, tx); cr.save(); cr.rectangle(x2-w/2-30, y2-sz*1.1, (w+60)*eout((u-.3)/.5), sz*1.7); cr.clip(); ftext(cr, tx, x2, y2-20, sz, TIT, g, a, 7, 1, (u-.8)/.6, .7); cr.rectangle(x2-w/2, y2+2, w, 3); cr.set_source_rgba(1, .90, .86, .9); cr.fill(); cr.restore()
def birch(cr, x, y, z, t):
    """bundle of birch switches tied with cord, hanging from the fist at (x, y)"""
    cr.save(); cr.translate(x, y); cr.rotate(.10*math.sin(t*2.6)-.12); cr.scale(z, z); r = random.Random(6); cr.set_line_cap(1)
    for i in range(34):
        a = math.pi/2+r.uniform(-.23, .23); L = r.uniform(270, 430); x0 = r.uniform(-17, 17); dx, dy = math.cos(a)*L, math.sin(a)*L; v = r.uniform(.45, 1)
        for w, col in ((r.uniform(9, 12), (.02, .01, .02)), (r.uniform(4, 7), (.62*v, .60*v, .56*v))): cr.move_to(x0, -70); cr.curve_to(x0*.6, 40, x0+dx*.5, dy*.5, x0+dx, dy); cr.set_line_width(w); cr.set_source_rgb(*col); cr.stroke()
        for q in (.55, .75, .9): bx, by = x0+dx*q, dy*q; cr.move_to(bx, by); cr.rel_line_to(r.uniform(-26, 26), r.uniform(24, 60)); cr.set_line_width(2.6); cr.set_source_rgb(.34*v, .30*v, .30*v); cr.stroke()
    for k in range(5): cr.move_to(-27, 30+k*8); cr.curve_to(-8, 40+k*8, 8, 40+k*8, 27, 30+k*8); cr.set_line_width(8); cr.set_source_rgb(.10, .01, .02); cr.stroke_preserve(); cr.set_line_width(4.6); cr.set_source_rgb(.86, .12, .10); cr.stroke()
    cr.restore()
def sc_basket(t, D):
    t0 = T0('basket'); ts = wtime(6, 'birch')-t0; tb = wtime(6, 'basket')-t0; ta = wtime(6, 'away')-t0; fl = FL(t, .04); P1, P2 = G('k_basket_sticks', (.804, .65)), G('k_basket_basket', (.34, .70))
    im, dep, c = drawill('k_basket', 'mossy', t, cams('k_basket', D, [(0, .62, .36, 2.1), (.85, .5, .50, 1.06), (tb-.55, .52, .50, 1.13), (tb+.25, .42, .60, 1.55), (ta, .42, .60, 1.62), (D, .50, .46, 1.10)]), G('k_basket_light', (.42, .22)), lp=clamp(.3+t/1.0), pp=clamp((t-.0)/.95), amb=.80*fl, kd=.75*fl, em=.05, fog=.40, seed=5, R=1300, dk=1.5, orb=lambda q: (70*math.sin(q*1.0-1.2), 18*math.cos(q*.8)))
    s, cr = surf(); x, y = toscreen(c, *P1); birch(cr, x, y, .62*c[2], t); over(im, arr(s)); im = bloom(im, .85); fogbank(im, t+3, .62, .45, (84, 78, 52), 55, 2); snow(im, t+9, dep, 420, cam=(c[0]*500, c[1]*900), wind=60); s, cr = surf()
    if t < tb-.40: callout(cr, x-10, y+150*c[2], 700, 330, 'Birch Sticks', t-ts+.05, 'ice', 128)
    elif t < ta-.1: callout(cr, *toscreen(c, *P2), 420, 420, 'The Basket', t-tb+.10, 'red', 150)
    over(im, arr(s)); q = clamp((t-ta+.1)/max(.3, D-ta)); return (dark(im, 1-.50*q) if q > 0 else im), dep
# --- advent calendar -------------------------------------------------
CW, CH_, GX, GY, DS = 232, 330, 206, 288, .80
ORDER = [17, 3, 22, 11, 8, 14, 1, 19, 24, 6, 13, 2, 25, 20, 10, 23, 15, 9, 4, 18, 12, 21, 7, 16, 5]
def cell(i): return 540+(i % 5-2)*GX, 900+(i//5-2)*GY
def small(cr, k, t):
    """tiny golden picture behind an opened door"""
    cr.set_source(rad(0, 10, 150, [(0, (1, .82, .44)), (.5, (.78, .40, .14)), (1, (.20, .07, .05))])); cr.paint(); cr.set_source_rgb(.18, .05, .04)
    if k == 1: cr.rectangle(-16, -10, 32, 76); cr.fill(); flame(cr, 0, -12, 52, t)
    elif k == 2:
        for j in range(10): an = -math.pi/2+j*math.pi/5; r = 56 if j % 2 == 0 else 23; (cr.move_to if j == 0 else cr.line_to)(math.cos(an)*r, math.sin(an)*r+4)
        cr.close_path(); cr.fill()
    elif k == 3: cr.save(); cr.scale(.62, .62); cr.translate(0, -92); bell(cr, 0, 0, 1, .12*math.sin(t*5), .55); cr.restore()
    else:
        for y, w in ((-52, 34), (-14, 52), (28, 70)): cr.move_to(0, y-34); cr.line_to(w, y+34); cr.line_to(-w, y+34); cr.close_path(); cr.fill()
        cr.rectangle(-9, 60, 18, 22); cr.fill()
def door(cr, i, op, t, red=0.):
    x, y = cell(i); n = ORDER[i]; r = random.Random(i); w, h = CW, CH_
    def arch(m=0): cr.new_path(); cr.move_to(-w/2+m, h/2-m); cr.line_to(-w/2+m, -h/2+70); cr.curve_to(-w/2+m, -h/2+m, -44, -h/2+m-14, 0, -h/2+m-14); cr.curve_to(44, -h/2+m-14, w/2-m, -h/2+m, w/2-m, -h/2+70); cr.line_to(w/2-m, h/2-m); cr.close_path()
    cr.save(); cr.translate(x, y); cr.scale(DS, DS); arch(-13); cr.set_source(lin(-w/2, -h/2, w/2, h/2, [(0, (.30, .34, .40)), (.5, (.15, .17, .22)), (1, (.06, .07, .10))])); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .8); cr.set_line_width(4); cr.stroke()
    arch(0); cr.save(); cr.clip()
    if op > 0:
        if n == 25:
            cr.set_source(rad(0, 0, 190, [(0, (.62*red+.04, .03, .03)), (.55, (.26*red+.02, .01, .02)), (1, (.03, 0, .01))])); cr.paint(); cr.save(); cr.translate(0, 118); cr.scale(.335, .335); cr.translate(0, 60*(1-red)); krampus_front(cr, t, 1, 0, (.035, 0, .008)); eyepair(cr, 0, -350+6*math.sin(t*2.1), 60, red, t, 0, eout((red-.35)/.5)); cr.restore()
        else: small(cr, (n-1) % 4+1, t)
        cr.set_source(lin(-w/2, 0, -w/2+50, 0, [(0, (0, 0, 0, .6)), (1, (0, 0, 0, 0))])); cr.paint()
    cr.restore()
    k = math.cos(op*1.72) if op < .92 else math.cos(op*1.72)                  # the leaf turns on its left hinge
    cr.save(); cr.translate(-w/2, 0); cr.transform(cairo.Matrix(k, -.10*math.sin(op*1.72), 0, 1, 0, 0)); cr.translate(w/2, 0); arch(0); v = .75+.35*max(0, k)-.35*(op > 0)*(1-abs(k)); b = (.30, .055, .06) if n == 25 else [(.10, .16, .22), (.13, .12, .16), (.08, .13, .17)][i % 3]
    cr.set_source(lin(-w/2, -h/2, w/2, h/2, [(0, tuple(q*2.0*v for q in b)), (.5, tuple(q*1.25*v for q in b)), (1, tuple(q*.6*v for q in b))])); cr.fill_preserve(); cr.set_line_width(5); cr.set_source_rgb(.02, .02, .03); cr.stroke(); arch(0); cr.save(); cr.clip()
    for q in range(1, 5): cr.move_to(-w/2+q*w/5, -h); cr.line_to(-w/2+q*w/5+r.uniform(-2, 2), h); cr.set_line_width(3.4); cr.set_source_rgba(0, 0, 0, .7); cr.stroke(); cr.move_to(-w/2+q*w/5+3, -h); cr.line_to(-w/2+q*w/5+3, h); cr.set_line_width(1.2); cr.set_source_rgba(.75, .85, .95, .22); cr.stroke()
    for q in range(34): gx, gy = r.uniform(-w/2, w/2), r.uniform(-h/2, h/2); cr.move_to(gx, gy); cr.curve_to(gx+2, gy+14, gx-2, gy+26, gx+r.uniform(-2, 2), gy+r.uniform(30, 60)); cr.set_line_width(1.3); cr.set_source_rgba(0, 0, 0, .36); cr.stroke()
    for yy in (-64, 70): cr.rectangle(-w/2, yy-9, w*.70, 18); cr.set_source(lin(0, yy-9, 0, yy+9, [(0, (.50, .54, .60)), (.4, (.18, .19, .23)), (1, (.05, .05, .07))])); cr.fill(); [(cr.arc(-w/2+22+j*44, yy, 4.6, 0, 7), cr.set_source_rgb(.72, .76, .82), cr.fill()) for j in range(4)]
    cr.restore()
    if k > 0: ftext(cr, str(n), 8, 40, 128, TIT, 'red' if n == 25 else 'bone', 1, 5)
    cr.restore()
    cr.move_to(-w/2-22, h/2+14); cr.curve_to(-w/4, h/2-r.uniform(12, 26), w/4, h/2-r.uniform(6, 22), w/2+22, h/2+14); cr.line_to(w/2+18, h/2+32); cr.curve_to(w/4, h/2+40, -w/4, h/2+38, -w/2-18, h/2+32); cr.close_path(); cr.set_source(lin(0, h/2-14, 0, h/2+40, [(0, (.97, .99, 1)), (.6, (.70, .80, .88)), (1, (.32, .42, .52))])); cr.fill(); cr.restore()
def sc_date(t, D):
    t0 = T0('date'); tf = wtime(7, '25th')-t0; tk = wtime(7, 'christmas')-t0; i5 = ORDER.index(25); x5, y5 = cell(i5)
    wall = cache('wall9', lambda: calwall()); q = eio((t-tf-.05)/1.05); z = math.exp(math.log(1.0+.04*t)*(1-q)+math.log(3.45)*q)*(1+.05*clamp((t-tk)/1.5)); cx = 540+(x5-540)*q; cy = 900+(y5+34-900)*q; oy = 780+60*(1-q)
    M = np.array([[z*1.25, 0, 540-(cx+135)*z], [0, z*1.25, oy-(cy+240)*z]], np.float32); im = cv2.warpAffine(wall, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); s, cr = surf(); cr.translate(540, oy); cr.scale(z, z); cr.translate(-cx, -cy); op = eio((t-tk+.35)/.75); red = clamp((t-tk+.05)/.45)
    for i, n in enumerate(ORDER):
        x, y = cell(i); X, Y = 540+(x-cx)*z, oy+(y-cy)*z
        if not (-220*z < X < W+220*z and -220*z < Y < H+220*z) or i == i5: continue
        door(cr, i, eout((t+.05-n*.035)/.30), t)
    door(cr, i5, op, t, red); over(im, arr(s)); im = cv2.multiply(im, cache('dv', lambda: vigmap(.30, 1.)), scale=1/255); im = bloom(im, .8)
    if red > 0: s, cr = surf(); X, Y = 540+(x5-cx)*z, oy+(y5-cy)*z; cr.set_source(rad(X, Y, 900, [(0, (1, .10, .06, .50*red*FL(t, .1))), (.4, (.9, .04, .04, .18*red)), (1, (.6, 0, 0, 0))])); cr.paint(); over(im, arr(s))
    snow(im, t+1, None, 300, a=.9, wind=50); s, cr = surf(); a = clamp((t-tk+.02)/.18); cr.set_source(lin(0, 1110, 0, 1330, [(0, (.01, .01, .02, 0)), (1, (.01, .01, .02, .80*q))])); cr.rectangle(0, 1110, W, 810); cr.fill()
    if a > 0: ftext(cr, 'Christmas Night', 540, 1300, 168*(1+.35*(1-eout((t-tk)/.3))), TIT, 'red', a, 12, 0, (t-tk-.5)/.8, 1.)
    u = clamp((t-tf+.1)/.25)*clamp((tk-.12-t)/.15) if t < tk else 0
    if u > 0: ftext(cr, 'December 25', 540, 1300, 168, TIT, 'bone', u, 10, 2, (t-tf-.3)/.7, 0.)
    over(im, arr(s)); return im, None
def calwall():
    w, h = 1080, 1920; r = np.random.default_rng(5); n = cv2.resize(r.random((240, 27)).astype(np.float32), (h, w), interpolation=cv2.INTER_CUBIC).T if False else cv2.resize(r.random((h//7, 14)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); f = cv2.resize(r.random((h//3, 60)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); yy = np.arange(h, dtype=np.float32)[:, None]; pl = 96; e = np.minimum(yy % pl, pl-yy % pl); v = (.30+.26*n+.20*f)*np.clip(e/7, .12, 1)*(.8+.3*np.sin((yy % pl)/pl*3.1)); v = v*(1-.18*(np.sin(yy*1.1+n*22) > .55)); return np.clip(np.dstack([v*112, v*84, v*62]), 0, 255).astype(np.uint8)
def torch(cr, x, y, x2, y2, z, t, k):
    """burning torch from the hand (x,y) up to the head (x2,y2)"""
    an = math.atan2(y2-y, x2-x); cr.set_line_cap(1)
    for w, col in ((15*z, (.02, .01, .01)), (8*z, (.36, .17, .08))): cr.move_to(x, y); cr.line_to(x2, y2); cr.set_line_width(w); cr.set_source_rgb(*col); cr.stroke()
    cr.save(); cr.translate(x2, y2); cr.rotate(an+math.pi/2); cr.scale(z, z); cr.move_to(-15, 30); cr.line_to(-22, -22); cr.line_to(22, -22); cr.line_to(15, 30); cr.close_path(); cr.set_source(lin(-22, 0, 22, 0, [(0, (.10, .04, .03)), (.4, (.62, .28, .12)), (1, (.08, .03, .02))])); cr.fill(); cr.restore()
    for j, (dx, h) in enumerate(((-9, 100), (9, 118), (0, 160))): flame(cr, x2+dx*z, y2-12*z, h*z, t*1.25+j, .92, k*1.7+j, .42 if j == 2 else 0.)
def candle(cr, x, y, s, t, lit, k=0):
    """dripping wax candle in an iron dish, base centre at (x,y); returns the wick tip"""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.save(); cr.scale(1, .24); cr.arc(0, 0, 92, 0, 7); cr.restore(); cr.set_source(lin(-92, 0, 92, 0, [(0, (.05, .04, .05)), (.35, (.50, .42, .36)), (1, (.06, .05, .07))])); cr.fill(); cr.save(); cr.translate(0, -7); cr.scale(1, .22); cr.arc(0, 0, 70, 0, 7); cr.restore(); cr.set_source_rgb(.05, .03, .04); cr.fill()
    cr.move_to(-34, -8); cr.line_to(-32, -214); cr.curve_to(-20, -226, 20, -222, 32, -212); cr.line_to(34, -8); cr.curve_to(16, 4, -16, 4, -34, -8); cr.close_path(); w = .30+.70*lit; cr.set_source(lin(0, -220, 0, 0, [(0, (1*w, .80*w, .50*w)), (.25, (.86*w, .62*w, .40*w)), (1, (.30, .22, .22))])); cr.fill_preserve(); cr.set_source_rgb(.05, .02, .03); cr.set_line_width(3.5); cr.stroke()
    r = random.Random(2)
    for i in range(6): dx = -28+i*11; L = r.uniform(30, 130); cr.move_to(dx-6, -212); cr.curve_to(dx-7, -212+L*.6, dx-8, -212+L, dx, -206+L); cr.curve_to(dx+8, -212+L, dx+6, -212+L*.6, dx+5, -212); cr.close_path(); cr.set_source_rgba(1*w, .86*w, .62*w, .85); cr.fill_preserve(); cr.set_source_rgba(.20, .08, .05, .6); cr.set_line_width(1.4); cr.stroke()
    for i in range(26): yy = -200+i*7.6; cr.move_to(12, yy); cr.line_to(31, yy+3); cr.set_line_width(1.6); cr.set_source_rgba(.08, .03, .04, .42); cr.stroke()
    cr.move_to(0, -218); cr.curve_to(2, -230, -3, -238, 2, -248); cr.set_line_width(4.5); cr.set_source_rgb(*((1, .5, .2) if lit > .05 else (.10, .06, .06))); cr.stroke(); cr.restore(); return x+2*s, y-236*s
def sc_parade(t, D):
    t0 = T0('parade'); ta = wtime(8, 'austria')-t0; tm = wtime(8, 'mask')-t0; fl = FL(t, .09)
    im, dep, c = drawill('k_parade', 'hell', t, cams('k_parade', D, [(0, .5, .30, 1.75), (1.1, .5, .52, 1.06), (tm-.35, .5, .53, 1.12), (tm+.45, .47, .72, 1.86), (D, .47, .72, 2.02)]), lambda q: (.5+.3*math.sin(q*1.1), .66), lp=clamp(.3+t/1.1), pp=clamp((t-.0)/1.0), amb=.70*fl, kd=.70*fl, em=.1, fog=.26, seed=6, R=1100, dk=1.7, orb=lambda q: (74*math.cos(math.pi*clamp(q/D)), 20*math.sin(q)))
    for u0, v0, u1, v1 in G('k_parade_fire', []): x0, y0 = toscreen(c, u0, v0); x1, y1 = toscreen(c, u1, v1); wave(im, x0, y0, x1, y1, t, 9*c[2])
    s, cr = surf(); [torch(cr, *toscreen(c, a_, b_), *toscreen(c, c_, d_), .62*c[2]*q_, t, i) for i, (a_, b_, c_, d_, q_) in enumerate(G('k_parade_torch', []))]; im = np.ascontiguousarray(im); over(im, arr(s)); im = bloom(im, 1.0); glows(im, 'k_parade', c, t, fl); embers(im, t, 190, a=1.); snow(im, t+5, dep, 200, a=.7); s, cr = surf(); u = t-ta+.15; o = clamp((tm-.25-t)/.25)
    if u > 0 and o > 0:
        q = back(u/.45, 1.4); cr.save(); cr.translate(540, 250); cr.scale(q, q); cr.set_source_rgba(.02, 0, .01, .0); ftext(cr, 'Austria', 0, 60, 214, TIT, 'bone', o, 11, 3, (u-.4)/.8, 0.); w = 330*eout((u-.2)/.5)
        for y, col in ((104, (.86, .08, .10)), (120, (.96, .95, .92)), (136, (.86, .08, .10))): cr.rectangle(-w/2, y, w, 16); cr.set_source_rgba(*col, o); cr.fill()
        label(cr, 'EVERY DECEMBER, STILL TODAY', 0, 212, 38, o*clamp((u-.35)/.3), 8); cr.restore()
    over(im, arr(s)); return im, dep
EY = [(.50, .47, 26), (.22, .42, 17), (.80, .40, 19), (.36, .37, 12), (.66, .36, 13), (.12, .55, 24), (.90, .56, 26), (.28, .60, 30), (.74, .62, 32), (.44, .33, 9), (.58, .31, 9), (.06, .36, 13), (.94, .34, 14), (.52, .63, 34)]
def sc_eyes(t, D):
    t0 = T0('eyes'); tm = wtime(9, 'monster')-t0; tw = wtime(9, 'warning')-t0; td = wtime(9, 'dark')-t0; tf = wtime(9, 'finds')-t0; k = 1-.38*eio((t-td+1.2)/1.2); near = eio((t-tf+.5)/1.0)
    im, dep, c = drawill('k_woods', 'ice', t, cams('k_woods', D, [(0, .46, .62, 2.3), (1.35, .47, .52, 1.10), (tw, .47, .52, 1.18), (tf-.4, .47, .52, 1.30), (tf+.6, .46, .54, 1.75), (D, .46, .55, 1.95)]), G('k_woods_light', (.5, .3)), lp=clamp(.3+t/1.2), pp=clamp((t-.0)/1.1), amb=.70*k, kd=.75*k, em=.1, fog=.46, seed=7, R=1300, dk=lambda q: 3.0-1.1*eio(q/1.6)+1.4*eio((q-tf+.4)/1.0), orb=lambda q: (64*math.sin(q*.9), 22*math.cos(q*.7)))
    fogbank(im, t, .75, .38, (92, 70, 48), 46, 3); s, cr = surf(); ts = td-1.5
    for i, (u, v, w) in enumerate(EY):
        a = (t-ts-i*.13)/.35
        if a > 0: bl = 1-clamp(1-abs(((t*.55+i*.37) % 1.9)-.1)/.09); x, y = toscreen(c, u, v); eyepair(cr, x, y, w*c[2]*1.1, clamp(a)*(1 if i else 1-near), t+i, clamp((540-x)/400, -1, 1), eout(a)*bl*(1+.35*near))
    over(im, arr(s))
    if near > 0:                                                             # it steps out of the fog and looks at you
        z = (.55+.62*near); y = 1130+230*(1-near)
        shade(im, lambda cr: (cr.translate(540, y), cr.scale(z, z), krampus_front(cr, t, 1, near)), 2, 3.0, .96*clamp(near*1.6), rim=(150, 122, 96)); fogbank(im, t*1.4, .62*near, .50, (70, 52, 38), 60, 5); s, cr = surf(); cr.translate(540, y); cr.scale(z, z); eyepair(cr, 0, -350+6*math.sin(t*2.1), 58, clamp(near*1.4), t, 0, eout(near*1.2)*(1+.2*math.sin(t*3))); over(im, arr(s))
    im = bloom(im, .9); snow(im, t+3, dep, 260, a=.8); s, cr = surf()
    if tm-.1 < t < tw+.25:
        a = clamp((t-tm+.1)/.2)*clamp((tw+.2-t)/.2); ftext(cr, 'Monster', 540, 380, 250, TIT, 'ice', a, 12, 2, (t-tm-.3)/.8, .6)
        for i in range(3):                                                   # and is clawed out
            u = eout((t-tw+.42-i*.05)/.22)
            if u > 0: x0, y0 = 860-i*40+60*(i-1), 190+i*52; x1 = x0-700*u; y1 = y0+130*u; cr.move_to(x0, y0-3); cr.curve_to((x0+x1)/2, (y0+y1)/2-16, x1, y1, x1, y1); cr.curve_to((x0+x1)/2, (y0+y1)/2+16, x0, y0+6, x0, y0-3); cr.set_source_rgba(.92, .06, .06, a); cr.fill()
    if t > tw-.05 and t < td-.15: a = clamp((td-.2-t)/.25); u = (t-tw+.05)/.3; z = 1+.8*(1-eout(u)); cr.save(); cr.translate(540, 330); cr.scale(z, z); ftext(cr, 'Warning', 0, 50, 264, TIT, 'red', clamp(u*2)*a, 13, 2, (t-tw-.4)/.8, 1.); cr.restore()
    over(im, arr(s)); im = split(im, 13*math.exp(-abs(t-tw)*8) if t > tw-.05 else 0); im = split(im, 15*math.exp(-abs(t-tf-.3)*7) if t > tf+.2 else 0); return im, dep
def sc_window(t, D):
    t0 = T0('window'); tb = wtime(10, 'bells')-t0; tq = wtime(10, 'sure')-t0; ts = wtime(10, 'santa')-t0+.30; out = clamp((t-ts)/.16); lit = 1-out; fl = FL(t, .07)*(1-.35*(tq < t < ts)*(math.sin(t*41) > .3)); lx = G('k_window_light', (.5, .7))
    PAL['w9'] = cv2.addWeighted(PAL['warm'], lit, PAL['ice'], out, 0); BG['w9'] = BG['ice']; FOGC['w9'] = FOGC['ice']; COL['k_window'] = ('ice', 'ice'); A = ill('k_window')
    if 'wm' not in A:
        m = np.zeros((SH, SW), np.uint8); [cv2.fillPoly(m, [np.int32([(u*SW, v*SH) for u, v in p])], 255, cv2.LINE_AA) for p in G('k_window_glass', [[(.2, .1), (.8, .1), (.8, .6), (.2, .6)]])]; A['wm'] = np.ascontiguousarray(np.stack([cv2.GaussianBlur(m, (0, 0), 2.5), np.zeros_like(m)]))
    im, dep, c = drawill('k_window', 'w9', t, cams('k_window', D, [(0, .40, .86, 2.3), (1.0, .5, .55, 1.07), (tb, .5, .57, 1.12), (tq+.2, .48, .62, 1.27), (D, .47, .645, 1.40)]), lx, lp=clamp(.35+t/1.0), pp=clamp((t+.0)/1.0), amb=(.60*lit+.42*out)*fl, kd=(.80*lit+.10*out)*fl, em=0., fog=.10, seed=8, R=1000, par=.04, dk=.4)
    gm = glass('k_window'); gx, gy, gk = G('k_window_fig', (.5, .55, .62)); x, y = toscreen(c, gx, gy); u = eio((t-tb+.2)/1.8); near = eio((t-tq)/1.4); z = gk*c[2]*(.62+.38*u+.25*near); px = x+(1-u)*560*c[2]; py = y+330*z*(1-near)*.5
    if t > tb-.3: behind(im, gm, lambda cr: (cr.translate(px, py), cr.scale(z, z), krampus_front(cr, t, 1, eio((t-ts-.05)/.5))), 2.6-1.6*near, .90*clamp((t-tb+.3)/.6), (10, 4, 5))
    e = clamp((t-ts-.18)/.12)
    if e > 0: through(im, gm, lambda cr: (cr.translate(px, py), cr.scale(z, z), eyepair(cr, 0, -350+6*math.sin(t*2.1), 60, e, t, 0, eout((t-ts-.18)/.2)*(1-.97*clamp(1-abs(t-ts-.95)/.07))*(1+.25*eio((t-ts-1.0)/.3)))))
    s, cr = surf()
    over(im, arr(s)); im = bloom(im, .85); s, cr = surf()
    bx, by = toscreen(c, *G('k_window_candle', (.40, .945))); wx_, wy_ = candle(cr, bx, by, 1.28*c[2], t, lit)
    if lit > 0: flame(cr, wx_, wy_, 128*c[2]*(lit**.5)*(1-.45*(tq < t < ts)*abs(math.sin(t*19))), t*(1+1.5*(t > tq)), lit, 0)
    if out > 0:
        for k in range(22):                                                  # smoke curls off the dead wick
            r = random.Random(k); q = (t-ts)*1.1-k*.045
            if q > 0: cr.arc(wx_+34*math.sin(q*5+k*.2)*q, wy_-420*q, (8+46*q), 0, 7); cr.set_source_rgba(.70, .78, .84, .10*clamp(1.4-q)); cr.fill()
    over(im, arr(s)); im = np.ascontiguousarray(dark(im, 1-.30*out)); snowm = im.copy(); snow(snowm, t+6, None, 260, a=.9, wind=120); K.mixm(P(im), P(im.copy()), P(snowm), P(np.ascontiguousarray(gm)), W*H); return im, dep
def sc_cta(t, D):
    t0 = T0('cta'); tn = wtime(11, 'nice')-t0; tg = wtime(11, 'naughty')-t0; tc = wtime(11, 'comment')-t0; th = wtime(11, 'share')-t0; tv = wtime(12, 'save')-t0; tf = wtime(12, 'follow')-t0; tl = wtime(12, 'legends')-t0
    bk = cache('cb9', lambda: blurbg('k_face', 'blood', .62, 7)); z = 1.14+.015*t; end = eio((t-tv+.25)/.55); fc = cache('cface', lambda: (COL.__setitem__('k_face', ('bonep', 'hell')), drawill('k_face', 'blood', 9., [(0, .5, .555, 1.22), (99, .5, .555, 1.22)], (.5, .30), lp=1, pp=1, amb=.42, kd=.60, em=0., fog=.05, seed=1, R=1000, par=0, dk=1.6))[1])
    im = cv2.addWeighted(cv2.convertScaleAbs(bk, alpha=.85), 1-end, fc[0], end, 0) if end < 1 else fc[0]; z = 1.02+.020*t+.10*(1-end); im = cv2.warpAffine(im, cv2.getRotationMatrix2D((540, 620), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    if end > 0:                                                              # his eyes burn above the buttons
        s, cr = surf(); f = end*(.85+.15*math.sin(t*15)); bl = 1-clamp(1-abs(t-tl-.95)/.10)
        for u_, v_, w_ in G('k_face_eyes', []): x, y = toscreen(fc[2], u_, v_); x, y = 540+(x-540)*z, 620+(y-620)*z; R = w_*W*1.3; cr.set_source(rad(x, y, R*3.8, [(0, (1, .86, .40, .95*f*bl)), (.12, (1, .55, .12, .85*f*bl)), (.30, (1, .18, .05, .42*f)), (1, (1, .05, .02, 0))])); cr.arc(x, y, R*3.8, 0, 7); cr.fill(); glint(cr, x, y, R*4.4*(.7+.3*math.sin(t*4)), .6*f*bl, (1, .55, .35))
        cr.set_source(lin(0, 760, 0, 1250, [(0, (.02, 0, .01, 0)), (1, (.02, 0, .01, .80*end))])); cr.rectangle(0, 760, W, 1160); cr.fill(); over(im, arr(s)); im = np.ascontiguousarray(im)
    im = np.ascontiguousarray(im); fogbank(im, t, .5, .5, (30, 16, 70), 50, 4); embers(im, t, 160, a=.9)
    un = eio(t/.8); pw, ph = 860, 1010; pp = cache('parch', lambda: parchment(pw, ph)); y0 = 250-1500*end; hh = int(60+(ph-60)*un)
    if end < 1:
        s, cr = surf(); cr.translate(540-pw/2, y0); ps = cache('ps', lambda: cairo.ImageSurface.create_for_data(bytearray(pp.tobytes()), cairo.FORMAT_ARGB32, pw, ph, pw*4)); cr.rectangle(-20, -20, pw+40, hh+20); cr.clip(); cr.set_source_surface(ps, 0, 0); cr.paint(); r = random.Random(3)
        cr.set_source_rgba(.16, .05, .03, .92); face(cr, TIT, 150); tx = 'Which list?'; w = adv(cr, tx); cr.move_to(pw/2-w/2, 176); cr.show_text(tx); cr.rectangle(120, 214, pw-240, 4); cr.fill(); cr.rectangle(pw/2-2, 250, 4, 660); cr.fill()
        for sx, tx, col in ((pw*.265, 'Nice', (.06, .20, .32)), (pw*.735, 'Naughty', (.58, .03, .05))):
            face(cr, TIT, 122); w = adv(cr, tx); cr.move_to(sx-w/2, 366); cr.set_source_rgb(*col); cr.show_text(tx)
            for j in range(7):                                               # handwritten entries
                yy = 456+j*66; x = sx-140; L_ = r.uniform(170, 280); n = int(L_/11); q = clamp((t-.55-j*.10)/.45); cr.move_to(x, yy)
                for m in range(int(n*q)): cr.rel_curve_to(3, r.uniform(-24, -6), 8, r.uniform(-10, 10), 11, r.uniform(-3, 3)-0)
                cr.set_line_width(3.2); cr.set_source_rgba(.17, .07, .05, .78); cr.stroke()
        for tt, sx, col in ((tn, pw*.265, (.10, .34, .54)), (tg, pw*.735, (.80, .03, .05))):
            u = eout((t-tt+.05)/.45)
            if u > 0:                                                        # the quill rings the word
                cr.save(); cr.translate(sx, 330); cr.scale(1, .40); cr.new_sub_path()
                for m in range(int(70*u)+1): an = -2.4+m/70*7.0; rr = 188+9*math.sin(m*.4)-m*.12; (cr.move_to if m == 0 else cr.line_to)(math.cos(an)*rr, math.sin(an)*rr)
                cr.restore(); cr.set_line_width(9); cr.set_line_cap(1); cr.set_source_rgba(*col, .95); cr.stroke()
        u = clamp((t-tg-.05)/.5)
        if u > 0:                                                            # claw marks torn through the naughty side
            for i in range(4): q = eout((u-i*.08)/.5); x = pw*.60+i*74; y = 420; cr.move_to(x, y); cr.curve_to(x+16, y+200*q, x-6, y+360*q, x-40, y+500*q); cr.curve_to(x-22, y+350*q, x-10, y+200*q, x, y); cr.set_source_rgba(.03, 0, .01, .96); cr.fill_preserve(); cr.set_line_width(4); cr.set_source_rgba(.70, .04, .04, .9); cr.stroke()
        cr.reset_clip(); yb = hh-8; cr.rectangle(-34, yb-22, pw+68, 46); cr.set_source(lin(0, yb-22, 0, yb+24, [(0, (.42, .28, .16)), (.35, (.94, .78, .54)), (1, (.24, .12, .07))])); cr.fill(); cr.rectangle(-34, -22, pw+68, 46); cr.set_source(lin(0, -22, 0, 24, [(0, (.42, .28, .16)), (.35, (.94, .78, .54)), (1, (.24, .12, .07))])); cr.fill()
        for yy in (yb, 0): [(cr.arc(xx, yy, 26, 0, 7), cr.set_source(rad(xx-8, yy-8, 34, [(0, (1, .50, .40)), (.5, (.62, .05, .06)), (1, (.16, 0, .02))])), cr.fill()) for xx in (-44, pw+44)]
        over(im, arr(s))
    s, cr = surf()
    for i, (k, lab, ton) in enumerate((('comment', 'COMMENT', tc), ('share', 'SHARE', th))):
        u = back((t-ton+.2)/.45, 1.5)*(1-end)
        if t > ton-.2 and u > .02: x = 540+(i-.5)*380; y = 1010; hot = math.exp(-((t-ton-.18)/.30)**2); cr.set_source(rad(x, y, 210, [(0, (.02, 0, .01, .80*u)), (.6, (.02, 0, .01, .55*u)), (1, (0, 0, 0, 0))])); cr.arc(x, y, 210, 0, 7); cr.fill(); icon9(cr, k, x, y-16, (1.5+.42*hot)*clamp(u*1.2), clamp(u*2)); label(cr, lab, x, y+128, 42, clamp(u*1.5), 7, (1, .92, .88))
    def pill(y, tx, tx2, tt, press, g0, g1, w=560):
        q = back((t-tt+.12)/.4, 1.5)
        if t < tt-.12: return
        d = t > tt+press; pr = clamp((t-tt-press+.12)/.12)-clamp((t-tt-press)/.2); z = q*(1-.10*pr); cr.save(); cr.translate(540, y); cr.scale(z, z); h = 142; r = h/2; cr.new_sub_path(); cr.arc(w/2-r, 0, r, -math.pi/2, math.pi/2); cr.arc(-w/2+r, 0, r, math.pi/2, 1.5*math.pi); cr.close_path(); cr.set_source(lin(-w/2, -r, w/2, r, g1 if d else g0)); cr.fill_preserve(); cr.set_line_width(4.5); cr.set_source_rgb(1, .80, .74); cr.stroke(); lt = d == (g1 is REDS); face(cr, BODY, 66); s_ = tx2 if d else tx; ww = sum(adv(cr, c) for c in s_)+6*(len(s_)-1); xx = -ww/2
        for c in s_: cr.move_to(xx, 23); cr.set_source_rgb(1, .95, .92) if (g1 if d else g0) is not ICE else cr.set_source_rgb(.05, .10, .16); cr.show_text(c); xx += adv(cr, c)+6
        cr.restore()
        if 0 < t-tt-press < .6: qq = (t-tt-press)/.6; [glint(cr, 540+math.cos(i*.785)*(270+150*qq), y+math.sin(i*.785)*(84+130*qq), 46*(1-qq), 1-qq, (1, .6, .5)) for i in range(8)]
    if end > .5:
        a = clamp((t-tv-.05)/.3); BR = [(0, (.62, .05, .06)), (.5, (.36, .01, .03)), (1, (.16, 0, .02))]; RD = [(0, (.96, .22, .17)), (.5, (.78, .05, .07)), (1, (.46, .01, .04))]; pass
        pill(906, 'SAVE THIS', 'SAVED', tv, .62, ICE, BR, 480); pill(1070, 'FOLLOW +', 'FOLLOWING', tf, .75, RD, BR, 560); ftext(cr, 'Dark Legends', 540, 1306, 178, TIT, 'red', clamp((t-tl+.55)/.3), 11, 1, (t-tl)/.9, 1.)
    over(im, arr(s)); im = bloom(im, .7); snow(im, t+5, None, 220, a=.75); return im, None
def krampus_front_icon(cr, t, tl):
    cr.save(); cr.scale(.70, .70); cr.translate(0, 330); s = 1; cr.set_source(rad(0, -330, 620, [(0, (.85, .06, .05, .62)), (.5, (.55, .02, .03, .30)), (1, (.3, 0, 0, 0))])); cr.arc(0, -330, 620, 0, 7); cr.fill(); cr.rectangle(-700, -760, 1400, 900); cr.clip(); krampus_front(cr, t, 1, 0); bl = 1-clamp(1-abs(t-tl-.95)/.10); eyepair(cr, 0, -350+6*math.sin(t*2.1), 58, 1, t, .5*math.sin(t*1.1), bl); cr.restore()
SC = dict(shadow=sc_shadow, krampus=sc_krampus, beast=sc_beast, shoes=sc_shoes, bed=sc_bed, basket=sc_basket, date=sc_date, parade=sc_parade, eyes=sc_eyes, window=sc_window, cta=sc_cta)
# ------------------------------------------------------------------ transitions: a new one on every cut
TR = dict(krampus='claws', beast='smoke', shoes='wick', bed='blackout', basket='drag', date='shutters', parade='burn', eyes='fog', window='blink', cta='drip')
TDUR = dict(claws=.62, smoke=.60, wick=.60, blackout=.42, drag=.42, shutters=.55, burn=.70, fog=.70, blink=.44, drip=.72)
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
def chunks():
    C = []
    for l in L:
        cur = []; n = 0
        for i, w in enumerate(l['words']):
            cur.append(w); n += len(w['w'])+1; left = len(l['words'])-i-1
            if (w['w'][-1] in ',.!?' and n > 9) or (n > 25 and left > 1) or left == 0: C.append(cur); cur = []; n = 0
    for i, c in enumerate(C): c_end = C[i+1][0]['t0']-.06 if i+1 < len(C) else D+1; C[i] = dict(w=c, t0=c[0]['t0']-.08, t1=min(c_end, c[-1]['t1']+1.2), st=STY[i % len(STY)])
    return C
CH = chunks() if L else []
for _c9 in CH:
    if _c9['w'][0]['w'] == 'They' and _c9['w'][-1]['w'].startswith('Krampus'): _c9['w'] = _c9['w'][:-1]; _c9['y'] = 1290
    if _c9['w'][-1]['t1'] < T0('krampus'): _c9['y'] = 1596
    if T0('parade')-.1 < _c9['w'][0]['t0'] < T0('eyes')-.2: _c9['y'] = 1130 if _c9['w'][0]['t0'] < wtime(8, 'mask')-.45 else 1600
    if T0('bed')-.1 < _c9['w'][0]['t0'] < T0('basket')-.2: _c9['y'] = 1560
    if T0('window')-.1 < _c9['w'][0]['t0'] < T0('cta')-.2: _c9['y'] = 372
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
                if k: q = 1+.12*math.sin(clamp((u-.1)/.4)*math.pi); cr.scale(q, q); ftext(cr, w['w'][:n], 0, 10, KS, KWF, 'red', a, 6, 1, (u-.25)/.5, .5)
                else:
                    if st == 'glitch' and u < .16: cr.save(); cr.translate(8, 0); face(cr, BODY, BS); cr.move_to(-M[i]/2, 0); cr.set_source_rgba(1, .1, .1, .8*a); cr.show_text(w['w']); cr.restore()
                    face(cr, BODY, BS); cr.move_to(-M[i]/2, 0); cr.text_path(w['w'][:n]); cr.set_source_rgba(.01, 0, .01, .85*a); cr.set_line_width(9); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgba(.97, .97, .96, a); cr.fill()
                cr.restore()
            x += M[i]+sp
    return True
# ------------------------------------------------------------------ film look: focus pulls, anamorphic streaks, halation
FOCUS = dict(shadow=[(0, .55, .0), (1.2, .55, .30), (3.4, .60, .30), (9, .25, .40)], krampus=[(0, .9, .9), (.6, .9, .40), (9, .9, .6)], beast=[(0, 1., 1.), (.9, .64, .45), (9, .62, .55)], shoes=[(0, 1., .9), (1., .68, .30), (9, .78, .55)], bed=[(0, .4, .0), (1., .4, .20), (9, .33, .30)],
             basket=[(0, 1., .9), (.9, .52, .35), (9, .45, .40)], parade=[(0, 1., 1.), (1.1, .62, .30), (9, .86, .55)], eyes=[(0, 1., 1.), (1.3, .35, .40), (9, .30, .45)], window=[(0, .4, .9), (1.0, .34, .25), (9, .10, .25)])
STREAK = dict(krampus=(.5, .7, 2.2, 0), parade=(.5, 1.0, 2.2, 0), shoes=(.5, 1.0, 2.0, 0), date=(.6, .6, 1.9, 0), cta=(.5, .6, 2.0, 0))
def cine(im, dep, n, t):
    if dep is not None and n in FOCUS:
        F = G('focus', {}).get(n, FOCUS[n]); f, a = F[-1][1:]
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
    si = max(i for i, s in enumerate(S) if t >= s['t0'] or i == 0); s = S[si]; lt = t-s['t0']; im, dep = SC[s['n']](lt, s['t1']-s['t0']); im = np.ascontiguousarray(im); im = cine(im, dep, s['n'], lt)
    kd = TR.get(s['n']); TD = TDUR.get(kd, .55)
    if si and lt < TD: p = S[si-1]; A, dA = SC[p['n']](t-p['t0'], p['t1']-p['t0']); A = cine(A, dA, p['n'], t-p['t0']); im = transition(kd, A, np.ascontiguousarray(im), lt/TD, dep, t)
    if t < .55:                                                              # the single opening jerk + shake
        k = fi; SHX = [0, 34, -40, 26, -18, 12, -8, 5, -3, 1]; SHY = [0, -22, 18, -12, 9, -5, 3, -2, 1, 0]; dx = SHX[k]*1.5 if k < 10 else 0; dy = SHY[k]*1.5 if k < 10 else 0; im = warp(im, 1.05+.20*(1-eout(t/.35)), 540, 700, dx, dy); im = split(im, 10*(1-t/.3) if .03 < t < .3 else 0)
        if 0 < fi < 4: im = cv2.addWeighted(im, 1, np.full_like(im, (120, 110, 255)), .45*(1-fi/4), 0)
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
    elif sys.argv[1] == 'times': print({s['n']: (round(s['t0'], 2), round(s['t1'], 2)) for s in S}, round(D, 2))
    else: render(int(sys.argv[2]), int(sys.argv[3]) if int(sys.argv[3]) > 0 else int(D*FPS), sys.argv[4])
