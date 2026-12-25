"""Hand-drawn vector pieces for the Krampus reel: shadows, horns, bells, chain, advent calendar, eyes, list, claws, drips."""
import sys, math, random, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/work/v8')
from vec import W, H, clamp, eout, eio, back, surf, arr, lin, rad, glint

REDS = [(0, (.36, .01, .03)), (.3, (.86, .10, .09)), (.5, (1, .56, .42)), (.72, (.80, .06, .07)), (1, (.30, .0, .03))]
ICE = [(0, (.40, .58, .70)), (.4, (.90, .97, 1)), (.6, (.66, .84, .94)), (1, (.26, .42, .54))]

def spline(P, closed=True, n=14):
    P = np.array(P, float); m = len(P); o = []
    for i in range(m if closed else m-1):
        a, b, c, d = (P[(i-1) % m], P[i], P[(i+1) % m], P[(i+2) % m]) if closed else (P[max(0, i-1)], P[i], P[i+1], P[min(m-1, i+2)])
        for u in np.linspace(0, 1, n, endpoint=False): o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    if not closed: o.append(P[-1])
    return np.array(o)
def poly(cr, Q, close=True):
    cr.move_to(*Q[0]); [cr.line_to(*p) for p in Q[1:]]
    if close: cr.close_path()
def fur(cr, P, ln=26, step=13, seed=1, down=.75, n=14):
    """closed blob with shaggy tufts hanging along its outline"""
    Q = spline(P, True, n); d = np.roll(Q, -1, 0)-Q; L = np.hypot(*d.T); s = np.concatenate([[0], np.cumsum(L)]); k = int(s[-1]/step); u = np.linspace(0, s[-1], k, endpoint=False)
    X = np.interp(u, s, np.append(Q[:, 0], Q[0, 0])); Y = np.interp(u, s, np.append(Q[:, 1], Q[0, 1])); r = random.Random(seed); area = np.sum(X*np.roll(Y, -1)-np.roll(X, -1)*Y); sg = 1 if area > 0 else -1
    cr.move_to(X[0], Y[0])
    for i in range(k):
        j = (i+1) % k; dx, dy = X[j]-X[i], Y[j]-Y[i]; h = math.hypot(dx, dy)+1e-6; nx, ny = dy/h*sg, -dx/h*sg; q = ln*r.uniform(.35, 1.15); tx, ty = X[i]+dx*.5+nx*q*.75, Y[i]+dy*.5+ny*q*.55+q*down
        cr.line_to(tx, ty); cr.line_to(X[j], Y[j])
    cr.close_path()
def horn(cr, pts, w0, w1=2, ridges=0, col=None):
    Q = spline(pts, False, 16); d = np.gradient(Q, axis=0); h = np.hypot(*d.T)[:, None]+1e-6; nrm = np.stack([d[:, 1], -d[:, 0]], 1)/h; w = np.linspace(1, 0, len(Q))[:, None]**.8*(w0-w1)/2+w1/2
    poly(cr, np.concatenate([Q+nrm*w, (Q-nrm*w)[::-1]]));
    return Q, nrm, w
def limb(cr, pts, ws):
    """tapered limb through joints"""
    for (a, b), (wa, wb) in zip(zip(pts, pts[1:]), zip(ws, ws[1:])):
        an = math.atan2(b[1]-a[1], b[0]-a[0]); nx, ny = -math.sin(an), math.cos(an); cr.move_to(a[0]+nx*wa/2, a[1]+ny*wa/2); cr.line_to(b[0]+nx*wb/2, b[1]+ny*wb/2); cr.line_to(b[0]-nx*wb/2, b[1]-ny*wb/2); cr.line_to(a[0]-nx*wa/2, a[1]-ny*wa/2); cr.close_path(); cr.fill(); cr.arc(*b, wb/2, 0, 7); cr.fill(); cr.arc(*a, wa/2, 0, 7); cr.fill()
def claw(cr, x, y, an, s=1., spread=.34, n=4, curl=.5):
    for i in range(n):
        a = an+(i-(n-1)/2)*spread; L = (86-9*abs(i-(n-1)/2))*s; p1 = (x+math.cos(a)*L*.55, y+math.sin(a)*L*.55); p2 = (p1[0]+math.cos(a+curl)*L*.62, p1[1]+math.sin(a+curl)*L*.62); limb(cr, [(x, y), p1, p2], [20*s, 14*s, 2*s])
def krampus_side(cr, t, col=(0, 0, 0), walk=1.):
    """hunched beast walking to the right, feet on y=0, about 1050 high"""
    cr.set_source_rgb(*col); s = math.sin(t*4.2)*walk; c = math.cos(t*4.2)*walk; by = -10*abs(math.cos(t*4.2))*walk; cr.save(); cr.translate(0, by)
    def leg(x, ph, k):
        a = ph*.38; hip = (x, -390); kn = (x+70*math.cos(.5+a)+30, -235+20*ph); hk = (kn[0]-105+55*ph, -125-12*max(0, ph)); ft = (hk[0]+42+18*ph, -14-by-34*max(0, k)); limb(cr, [hip, kn, hk, ft], [150, 92, 44, 34]); fur(cr, [(hip[0]-78, hip[1]), (kn[0]-70, kn[1]+10), (hk[0]-26, hk[1]-10), (hk[0]+24, hk[1]-6), (kn[0]+44, kn[1]+16), (hip[0]+84, hip[1])], 34, 15, 3); cr.fill()
        cr.move_to(ft[0]-24, ft[1]-14); cr.line_to(ft[0]+20, ft[1]-14); cr.line_to(ft[0]+44, ft[1]+16); cr.line_to(ft[0]-30, ft[1]+16); cr.close_path(); cr.fill()
    leg(-50, -s, c); leg(18, s, -c)
    Q = spline([(-120, -400), (-230, -330), (-320, -380), (-330, -500+20*s)], False); cr.set_line_width(20); cr.set_line_cap(1); poly(cr, Q, False); cr.stroke(); fur(cr, [(-350, -490+20*s), (-330, -560+20*s), (-302, -500+20*s), (-324, -466+20*s)], 26, 11, 4, 0); cr.fill()
    cr.move_to(-128, -760); cr.line_to(-330, -800); cr.line_to(-292, -470); cr.line_to(-120, -430); cr.close_path(); cr.fill(); cr.set_line_width(16); cr.move_to(-340, -802); cr.line_to(-120, -758); cr.stroke()    # basket
    fur(cr, [(-140, -390), (-172, -540), (-140, -700), (-40, -806), (70, -800), (128, -700), (112, -560), (100, -430), (30, -350), (-70, -340)], 44, 14, 5); cr.fill()
    # head thrust forward
    hy = 8*math.sin(t*4.2+.6); cr.save(); cr.translate(0, hy)
    fur(cr, [(20, -720), (2, -820), (44, -900), (112, -916), (150, -880), (150, -800), (120, -730), (60, -690)], 30, 12, 6); cr.fill()
    poly(cr, spline([(100, -900), (160, -884), (226, -858), (252, -834), (236, -816), (186, -812), (150, -800), (110, -800)])); cr.fill()
    jaw = 14+10*math.sin(t*5); poly(cr, spline([(104, -806), (160, -790+jaw*.4), (214, -776+jaw), (208, -756+jaw), (150, -744+jaw*.6), (96, -740)])); cr.fill()
    for x, y, d in ((176, -812, 1), (200, -814, 1), (222, -818, 1), (180, -782+jaw*.5, -1), (200, -778+jaw*.8, -1)): cr.move_to(x-7, y); cr.line_to(x+7, y); cr.line_to(x+1, y+22*d); cr.close_path(); cr.fill()
    Q = spline([(150, -780), (226, -760), (262, -700), (246, -640), (276, -604+10*s)], False); [(cr.arc(*p, 13*(1-i/len(Q)*.75), 0, 7), cr.fill()) for i, p in enumerate(Q)]     # tongue
    poly(cr, [(40, -850), (-60, -890), (-20, -812), (36, -800)]); cr.fill()                                                                                                 # ear
    horn(cr, [(84, -900), (70, -1010), (-20, -1096), (-138, -1090), (-196, -1000), (-160, -930)], 66); cr.fill(); horn(cr, [(124, -900), (142, -1000), (92, -1110), (-10, -1160), (-110, -1140)], 56); cr.fill(); cr.restore()
    # arms: near one raises the birch bundle, far one reaches with claws
    el = (196, -590+12*s); hd = (300, -676+22*s); limb(cr, [(60, -700), el, hd], [104, 62, 36]); claw(cr, *hd, -.5, .7, .4, 4, 1.1); r = random.Random(4)
    for i in range(15): a = -1.18+r.uniform(-.17, .17)+.05*s; L = r.uniform(230, 340); x, y = hd[0]+r.uniform(-10, 10), hd[1]+40; cr.move_to(x-math.cos(a)*70, y-math.sin(a)*70); cr.curve_to(x, y, x+math.cos(a)*L*.6, y+math.sin(a)*L*.6, x+math.cos(a+r.uniform(-.15, .15))*L, y+math.sin(a+r.uniform(-.1, .1))*L); cr.set_line_width(r.uniform(5, 9)); cr.stroke()
    h2 = (214, -400-26*s); limb(cr, [(40, -640), (120, -480), h2], [90, 56, 32]); claw(cr, *h2, .75, .95, .42, 4, .55)
    cr.restore()
def santa_side(cr, t, col=(0, 0, 0), detail=False):
    """Santa with sack and staff walking right, feet on y=0, about 900 high"""
    cr.set_source_rgb(*col); s = math.sin(t*4.2); c = math.cos(t*4.2); by = -8*abs(c); cr.save(); cr.translate(0, by)
    for k in (-1, 1):
        a = s*k; x = 10+58*a; limb(cr, [(8, -250), (x*.6+14, -120), (x, -26-by-22*max(0, c*k))], [96, 74, 60]); fy = -by-22*max(0, c*k); cr.move_to(x-32, fy-44); cr.line_to(x+30, fy-44); cr.curve_to(x+80, fy-34, x+84, fy, x+76, fy); cr.line_to(x-34, fy); cr.close_path(); cr.fill()
    poly(cr, spline([(-150, -190), (-150, -330), (-120, -480), (-70, -590), (20, -620), (96, -560), (146, -430), (156, -300), (150, -190), (0, -170)])); cr.fill()
    poly(cr, spline([(10, -630), (-70, -668), (-180, -640), (-262, -520), (-262, -380), (-176, -300), (-80, -330), (-20, -470)])); cr.fill()           # sack
    limb(cr, [(-20, -560), (-60, -470), (-70, -590)], [80, 60, 40])
    cr.arc(52, -676, 66, 0, 7); cr.fill(); poly(cr, spline([(14, -650), (30, -560), (84, -470), (134, -520), (140, -600), (122, -660)])); cr.fill()         # head, beard
    cr.arc(120, -678, 15, 0, 7); cr.fill(); poly(cr, spline([(-22, -716), (0, -790), (60, -846), (30, -850), (-60, -800), (-104+8*s, -716), (-70, -740), (-16, -760), (118, -712), (112, -694)], True, 8)); cr.fill(); cr.arc(-104+8*s, -700, 24, 0, 7); cr.fill()
    cr.rectangle(-20, -724, 146, 34); cr.fill(); hd = (232, -470+12*s); limb(cr, [(40, -540), (150, -430), hd], [84, 60, 44]); cr.set_line_width(15); cr.set_line_cap(1); cr.move_to(250-30*s*.2, -by); cr.line_to(226, -770); cr.curve_to(222, -860, 320, -870, 322, -800); cr.curve_to(322, -760, 280, -756, 276, -786); cr.stroke()
    if detail:                                             # fur trim, beard and sack catch the light
        L_ = (.62, .66, .72); cr.set_source_rgb(*L_); fur(cr, [(-152, -214), (-60, -196), (60, -196), (152, -214), (150, -176), (0, -160), (-152, -176)], 9, 9, 3, .3); cr.fill(); fur(cr, [(20, -640), (70, -668), (134, -646), (142, -590), (120, -510), (84, -452), (50, -520)], 11, 9, 4); cr.fill(); fur(cr, [(-22, -722), (60, -730), (128, -720), (126, -692), (50, -700), (-22, -694)], 8, 8, 5, .2); cr.fill(); cr.arc(-104+8*s, -700, 23, 0, 7); cr.fill()
        poly(cr, spline([(4, -622), (-70, -656), (-176, -628), (-252, -514), (-250, -386), (-172, -312), (-92, -340), (-40, -470)])); cr.set_source(rad(-190, -540, 230, [(0, (.36, .28, .24)), (.6, (.15, .10, .10)), (1, (.05, .03, .04))])); cr.fill(); cr.rectangle(-150, -420, 306, 26); cr.set_source_rgb(.03, .02, .03); cr.fill()
    cr.restore()
def krampus_front(cr, t, rise=1., hands=1., col=(0, 0, 0), eyes=0., seed=3):
    """looming front silhouette: horns, ears, shaggy shoulders, raised claws. y=0 at the chest line, head top near -620"""
    cr.set_source_rgb(*col); b = 6*math.sin(t*2.1)
    fur(cr, [(-400, 900), (-390, 420), (-404, 120), (-330, -70), (-170, -150), (0, -176), (170, -150), (330, -70), (404, 120), (390, 420), (400, 900)], 64, 17, seed); cr.fill()
    cr.save(); cr.translate(0, b)
    fur(cr, [(-128, -230), (-150, -350), (-104, -456), (0, -492), (104, -456), (150, -350), (128, -230), (60, -120), (0, -86), (-60, -120)], 34, 12, seed+1); cr.fill()
    for g in (-1, 1):
        poly(cr, [(g*120, -390), (g*262, -430), (g*214, -346), (g*128, -318)]); cr.fill()
        horn(cr, [(g*74, -450), (g*120, -560), (g*230, -640), (g*340, -600), (g*372, -486), (g*318, -410)], 82, 3); cr.fill()
        if hands > 0:
            hy = 60-250*hands+14*math.sin(t*3+g); hd = (g*(470-40*hands), hy); limb(cr, [(g*340, 40), (g*(500-10*hands), 150-60*hands), hd], [150, 96, 58]); fur(cr, [(g*300, 60), (g*(450), 190-60*hands), (g*(560-10*hands), 170-60*hands), (g*(505-30*hands), 40-110*hands), (g*(455-20*hands), 60-90*hands), (g*400, -20)], 46, 15, seed+5); cr.fill(); claw(cr, *hd, -math.pi/2+g*.12, 1.35, .32, 5, g*-.35)
    if eyes > 0: eyepair(cr, 0, -350, 58, eyes, t)
    cr.restore()
def eyepair(cr, x, y, w, a, t, look=0., op=1., col=(1, .16, .06), slant=.34):
    """two burning slit eyes, w = half distance"""
    if a <= 0: return
    for g in (-1, 1):
        cr.save(); cr.translate(x+g*w, y); cr.rotate(g*slant); R = w*.62; f = a*(.86+.14*math.sin(t*13+g))
        cr.set_source(rad(0, 0, R*4.2, [(0, (*col, .62*f)), (.35, (*col, .20*f)), (1, (*col, 0))])); cr.arc(0, 0, R*4.2, 0, 7); cr.fill()
        o = max(.03, op)*R*.52; cr.move_to(-R, 0); cr.curve_to(-R*.4, -o*1.25, R*.4, -o*1.25, R, 0); cr.curve_to(R*.4, o, -R*.4, o, -R, 0); cr.close_path()
        cr.set_source(rad(look*R*.3, 0, R, [(0, (1, .97, .70, a)), (.32, (1, .66, .18, a)), (.75, (*col, a)), (1, (.4, .01, .02, a))])); cr.fill()
        cr.save(); cr.translate(look*R*.35, 0); cr.scale(.16, 1); cr.arc(0, 0, o*.95, 0, 7); cr.restore(); cr.set_source_rgba(.05, 0, 0, a); cr.fill(); cr.restore()
def bell(cr, x, y, s, an, lit=1.):
    """old iron cow bell swinging from (x,y)"""
    cr.save(); cr.translate(x, y); cr.rotate(an); cr.scale(s, s); cr.set_line_width(13); cr.set_source(lin(-10, 0, 10, 0, [(0, (.10, .05, .04)), (.5, (.36, .20, .13)), (1, (.07, .03, .03))])); cr.move_to(0, -420); cr.line_to(0, 8); cr.stroke()
    cr.arc(0, 26, 22, 0, 7); cr.set_line_width(10); cr.set_source_rgb(.42, .34, .28); cr.stroke()
    cr.save(); cr.translate(math.sin(an*-3)*24, 214); cr.arc(0, 0, 22, 0, 7); cr.set_source(rad(-7, -7, 26, [(0, (.86, .74, .56)), (1, (.16, .10, .08))])); cr.fill(); cr.restore()
    cr.move_to(-46, 44); cr.curve_to(-64, 50, -74, 90, -80, 130); cr.curve_to(-86, 170, -98, 190, -112, 204); cr.curve_to(-50, 226, 50, 226, 112, 204); cr.curve_to(98, 190, 86, 170, 80, 130); cr.curve_to(74, 90, 64, 50, 46, 44); cr.close_path()
    cr.set_source(lin(-110, 0, 110, 0, [(0, (.10, .07, .07)), (.22, (.50*lit, .40*lit, .30*lit)), (.36, (.98*lit, .84*lit, .60*lit)), (.52, (.46*lit, .33*lit, .22*lit)), (.86, (.12, .07, .06)), (1, (.40*lit, .12*lit, .10*lit))])); cr.fill_preserve(); cr.set_source_rgb(.04, .02, .02); cr.set_line_width(5); cr.stroke()
    for k in range(3): yy = 84+k*44; w = 72+k*13; cr.move_to(-w, yy); cr.curve_to(-w*.4, yy+15, w*.4, yy+15, w, yy); cr.set_line_width(3); cr.set_source_rgba(.06, .02, .02, .6); cr.stroke()
    cr.restore()
def chain(cr, P, w=26, t=0., lit=1.):
    """iron chain along a point list"""
    d = np.hypot(*np.diff(P, axis=0).T); s = np.concatenate([[0], np.cumsum(d)]); st = w*1.55; n = int(s[-1]/st)
    for i in range(n):
        u = (i+.5)*st; x = np.interp(u, s, P[:, 0]); y = np.interp(u, s, P[:, 1]); x2 = np.interp(u+4, s, P[:, 0]); y2 = np.interp(u+4, s, P[:, 1]); cr.save(); cr.translate(x, y); cr.rotate(math.atan2(y2-y, x2-x))
        fl = i % 2; cr.save(); cr.scale(1, .34 if fl else .62); cr.arc(0, 0, w, 0, 7); cr.restore(); cr.set_line_width(w*.52); cr.set_source_rgb(.03, .02, .03); cr.stroke_preserve(); cr.set_line_width(w*.34)
        cr.set_source(lin(0, -w*.7, 0, w*.7, [(0, (.80*lit, .86*lit, .92*lit)), (.35, (.36*lit, .40*lit, .46*lit)), (.7, (.12, .11, .14)), (1, (.46*lit, .08*lit, .08*lit))])); cr.stroke(); cr.restore()
def claws(u, seed=0):
    """mask 0..255: four claw tears racing down the screen, then ripping wide open"""
    m = np.zeros((H//2, W//2), np.uint8); r = random.Random(seed); g = eout(clamp(u/.42)); op = eio(clamp((u-.38)/.62))
    for i in range(4):
        x0 = 170+i*88+(-30 if i in (0, 3) else 0); y0 = -40+30*abs(i-1.5); x1 = x0-190+i*8; y1 = 1010; P = []
        for k in range(41): q = k/40; P.append((x0+(x1-x0)*q+16*math.sin(q*5+i), y0+(y1-y0)*q))
        P = np.array(P); n = max(2, int(41*g)); Q = P[:n]; q = np.linspace(0, 1, 41)[:n]; w = (15*np.sin(np.clip(q/max(g, .05), 0, 1)*math.pi*.92+.2)**.8+2)*(1+0*q); jag = np.array([r.uniform(-4, 4) for _ in range(n)]); w = w+op*460+jag*(1+6*op)
        L = np.stack([Q[:, 0]-w, Q[:, 1]+w*.18], 1); R = np.stack([Q[:, 0]+w, Q[:, 1]-w*.18], 1); cv2.fillPoly(m, [np.round(np.concatenate([L, R[::-1]])*8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    return m
def drips(u, seed=2):
    """mask 0..255: thick ink running down from the top"""
    m = np.zeros((H//2, W//2), np.uint8); r = np.random.default_rng(seed); w = W//2; x = np.arange(w, dtype=np.float32); y = np.full(w, -60+1150*eio(u)**1.1, np.float32)+14*np.sin(x*.03); y0 = y.copy()
    for i in range(17):
        cx = r.uniform(0, w); s = r.uniform(11, 26); ln = r.uniform(90, 420)*math.sin(clamp(u*1.05)*math.pi)**.8*(1+.5*r.random()); d = np.abs(x-cx)/s; b0 = float(y0.mean()); y = np.maximum(y, np.where(d < 1, b0+ln-s*1.3*(1-np.sqrt(np.clip(1-d*d, 0, 1))), 0)); y = np.maximum(y, y0+70*np.exp(-(d/1.9)**2))
    yy = np.arange(H//2, dtype=np.float32)[:, None]; return (np.clip((y[None]-yy)/2+.5, 0, 1)*255).astype(np.uint8)
def parchment(w, h, seed=5):
    """aged paper texture, BGRA with torn edge"""
    r = np.random.default_rng(seed); n = sum(cv2.resize(r.random((max(2, int(g*h/w)), g)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*a for g, a in ((4, 1.), (12, .5), (40, .28), (140, .2), (400, .14))); n = (n-n.min())/np.ptp(n)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy)); j = cv2.resize(r.random((h//14, w//14)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*17+cv2.resize(r.random((h//4, w//4)).astype(np.float32), (w, h))*5
    a = np.clip((e-j)/1.6, 0, 1); sh = .52+.42*n; sh *= .55+.45*np.clip((e-j)/90, 0, 1)**.6; fib = 1-.06*(np.sin(yy*.9+n*40) > .6); v = sh*fib; o = np.dstack([v*118*a, v*176*a, v*222*a, 255*a]); return np.ascontiguousarray(np.clip(o, 0, 255).astype(np.uint8))
