"""Hand-designed vector pieces: sleigh team, moon, map, chimney shaft, gold bag, coins, gift box, name morph."""
import math, random, json, os, numpy as np, cv2, cairocffi as cairo
W, H = 1080, 1920
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1-(1-x)**3
def eio(x): x = clamp(x); return 4*x**3 if x < .5 else 1-(-2*x+2)**3/2
def back(x, s=1.7): x = clamp(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def surf(w=W, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def arr(s): s.flush(); return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data())
def lin(x0, y0, x1, y1, st):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in st: g.add_color_stop_rgba(o, *(c if len(c) == 4 else (*c, 1)))
    return g
def rad(x, y, r, st, r0=0):
    g = cairo.RadialGradient(x, y, r0, x, y, r)
    for o, c in st: g.add_color_stop_rgba(o, *(c if len(c) == 4 else (*c, 1)))
    return g
GOLDS = [(0, (.62, .36, .10)), (.3, (.98, .80, .42)), (.5, (1, .97, .82)), (.72, (.95, .70, .30)), (1, (.55, .28, .08))]

# ---------------------------------------------------------------- sleigh team (silhouettes, facing right)
def deer(cr, ph, rim):
    def leg(x, y, a1, a2, l1, l2):
        x1, y1 = x+l1*math.sin(a1), y+l1*math.cos(a1); x2, y2 = x1+l2*math.sin(a2), y1+l2*math.cos(a2)
        cr.move_to(x, y); cr.line_to(x1, y1); cr.set_line_width(7.5); cr.stroke(); cr.move_to(x1, y1); cr.line_to(x2, y2); cr.set_line_width(4.6); cr.stroke()
    s = math.sin(ph); c = math.cos(ph)
    cr.set_line_cap(1); cr.set_line_join(1)
    leg(30, -8, .95+.35*s, .35+.75*s, 21, 25); leg(26, -7, .55+.4*c, -.25+.7*c, 21, 25)
    leg(-34, -10, -.75-.35*s, -1.35-.3*s, 23, 27); leg(-30, -9, -.3-.4*c, -1.1-.3*c, 23, 27)
    def body():
        cr.move_to(38, -4); cr.curve_to(20, 5, -14, 0, -32, -3); cr.curve_to(-46, -5, -48, -20, -40, -27)
        cr.curve_to(-24, -36, 2, -27, 20, -31); cr.curve_to(33, -36, 38, -52, 45, -62); cr.curve_to(49, -69, 57, -70, 61, -65)
        cr.curve_to(66, -60, 74, -55, 78, -51); cr.curve_to(80, -46, 74, -43, 68, -45); cr.curve_to(62, -45, 58, -44, 56, -40)
        cr.curve_to(52, -26, 50, -10, 38, -4); cr.close_path()
        cr.move_to(-41, -25); cr.curve_to(-52, -30, -53, -22, -46, -17); cr.close_path()
        cr.move_to(46, -64); cr.curve_to(36, -72, 33, -70, 41, -60); cr.close_path()
    body(); cr.fill()
    cr.set_line_width(3)
    for dx in (0, 6):
        cr.move_to(50+dx, -66); cr.curve_to(40+dx, -78, 34+dx, -90, 42+dx, -106); cr.stroke()
        for a, b, x2, y2 in ((41, -80, 28, -86), (38, -90, 26, -100), (46, -72, 56, -86)): cr.move_to(a+dx, b); cr.line_to(x2+dx, y2); cr.stroke()
    if rim:
        cr.set_source_rgba(1, .86, .55, .9); cr.set_line_width(1.6)
        cr.move_to(-40, -27); cr.curve_to(-24, -36, 2, -27, 20, -31); cr.curve_to(33, -36, 38, -52, 45, -62); cr.curve_to(49, -69, 57, -70, 61, -65); cr.curve_to(66, -60, 74, -55, 78, -51); cr.stroke()
def sled(cr, rim):
    def sh():
        cr.move_to(-86, -58); cr.curve_to(-100, -52, -92, -30, -80, -10); cr.curve_to(-60, 8, 20, 8, 44, -2); cr.curve_to(66, -12, 64, -40, 78, -44)
        cr.curve_to(60, -52, 44, -36, 34, -30); cr.curve_to(10, -20, -30, -22, -42, -34); cr.curve_to(-56, -50, -66, -64, -86, -58); cr.close_path()
    # sack + santa
    cr.move_to(-78, -40); cr.curve_to(-104, -92, -62, -118, -40, -100); cr.curve_to(-16, -88, -20, -50, -26, -28); cr.close_path(); cr.fill()
    cr.move_to(-26, -22); cr.curve_to(-32, -62, -8, -78, 8, -70); cr.curve_to(26, -60, 24, -36, 26, -22); cr.close_path(); cr.fill()
    cr.arc(6, -82, 13, 0, 7); cr.fill(); cr.move_to(-6, -88); cr.curve_to(0, -112, 16, -112, 22, -88); cr.close_path(); cr.fill()
    cr.move_to(6, -106); cr.curve_to(-6, -112, -16, -104, -20, -94); cr.set_line_width(6); cr.set_line_cap(1); cr.stroke(); cr.arc(-21, -92, 5, 0, 7); cr.fill()
    cr.move_to(14, -56); cr.line_to(44, -58); cr.set_line_width(9); cr.stroke()
    sh(); cr.fill()
    cr.set_line_width(4.5); cr.move_to(-92, 26); cr.curve_to(-40, 32, 40, 32, 72, 24); cr.curve_to(100, 14, 98, -10, 82, -10); cr.stroke()
    for x in (-58, 0, 40): cr.move_to(x, 2); cr.line_to(x+4, 28); cr.stroke()
    if rim:
        cr.set_source_rgba(1, .86, .55, .95); cr.set_line_width(2)
        cr.move_to(-78, -40); cr.curve_to(-104, -92, -62, -118, -40, -100); cr.stroke(); cr.move_to(-92, 26); cr.curve_to(-40, 32, 40, 32, 72, 24); cr.curve_to(100, 14, 98, -10, 82, -10); cr.stroke()
        cr.move_to(-86, -58); cr.curve_to(-66, -64, -56, -50, -42, -34); cr.stroke()
def team(cr, path, u, t, sc=1., col=(.03, .035, .08), rim=True):
    """path(u)->(x,y); leader first, spacing along path; returns sleigh pos"""
    pos = []
    for k in range(4): pos.append(('d', u-k*.082))
    pos.append(('s', u-4*.082-.022))
    pts = []
    for kind, q in pos:
        x, y = path(q); x2, y2 = path(q+.004); a = math.atan2(y2-y, x2-x); pts.append((kind, x, y, a))
    cr.set_source_rgba(1, .85, .5, .75); cr.set_line_width(1.8*sc)   # reins
    cr.move_to(pts[0][1]+34*sc*math.cos(pts[0][3]), pts[0][2]-32*sc)
    for p in pts[1:]: cr.line_to(p[1]+(34 if p[0] == 'd' else 40)*sc, p[2]-(34 if p[0] == 'd' else 58)*sc)
    cr.stroke()
    for k, (kind, x, y, a) in enumerate(pts):
        cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(sc, sc); cr.set_source_rgb(*col)
        deer(cr, t*9+k*1.3, rim) if kind == 'd' else (cr.scale(1.12, 1.12), sled(cr, rim))
        cr.restore()
    return pts[-1][1], pts[-1][2], pts

def moon_tex(R=430, seed=4):
    n = 2*R+4; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx-n/2)/R; Y = (yy-n/2)/R; r = np.sqrt(X*X+Y*Y)
    rg = np.random.default_rng(seed)
    def nz(g, a): return cv2.resize(rg.random((g, g)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)*a
    m = nz(5, 1)+nz(10, .5)+nz(24, .22)+nz(60, .12)+nz(150, .08); m = (m-m.min())/np.ptp(m)
    mar = np.clip((m-.42)/.40, 0, 1)**1.3; v = .98-.40*mar+.08*(m-.5)
    for _ in range(120):
        a = rg.random()*6.283; q = math.sqrt(rg.random())*.93; cx, cy = q*math.cos(a), q*math.sin(a); cr_ = .008+.05*rg.random()**4
        d = np.sqrt((X-cx)**2+(Y-cy)**2)/cr_; k = d < 1.7
        lit = ((X-cx)*-.7+(Y-cy)*-.7)/cr_
        v[k] += (np.exp(-((d-1)/.22)**2)*(.045+.06*lit)-np.clip(1-d, 0, 1)*.05)[k]
    ink = .5+.5*np.sin((Y*64+np.sin(X*3)*2.2+m*3)*math.pi)       # engraved contour hatching in the maria
    v -= .075*np.clip(mar*1.3, 0, 1)*np.clip((ink-.45)*4, 0, 1); limb = np.sqrt(np.clip(1-r*r, 0, 1)); v *= .60+.40*limb**.55
    al = np.clip((1-r)*R/1.6, 0, 1); v = np.clip(v, 0, 1)
    c = np.stack([v*(105+100*v), v*(180+55*v), v*255], -1)
    out = np.dstack([c*al[..., None], al*255]); return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- antique engraved map from real coastlines
def merc(lat): return math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
def map_raster(f, lon0, lon1, lat0, lat1, ppd):
    c = f'/home/claude/work/v8/map_{lon0}_{lat0}_{ppd}.png'
    if os.path.exists(c): return cv2.imread(c)
    y1 = merc(lat1); w = int((lon1-lon0)*ppd); h = int((y1-merc(lat0))*ppd); land = np.zeros((h, w), np.uint8)
    for ft in json.load(open(f))['features']:
        g = ft['geometry']; P = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        for poly in P:
            rs = []
            for ring in poly:
                a = np.array(ring, float)[:, :2]
                if a[:, 0].max() < lon0-4 or a[:, 0].min() > lon1+4 or a[:, 1].max() < lat0-4 or a[:, 1].min() > lat1+4: continue
                la = np.clip(a[:, 1], -80, 84); my = np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
                rs.append(np.stack([(a[:, 0]-lon0)*ppd, (y1-my)*ppd], 1))
            if rs: cv2.fillPoly(land, [np.round(np.clip(r, -30000, 30000)*16).astype(np.int32) for r in rs], 255, cv2.LINE_AA, 4)
    L = land.astype(np.float32)/255; sea = (land < 128).astype(np.uint8)
    d = cv2.distanceTransform(sea, cv2.DIST_L2, 5); di = cv2.distanceTransform(1-sea, cv2.DIST_L2, 5)
    rg = np.random.default_rng(2)
    def nz(g, a): return cv2.resize(rg.random((max(2, h//g), max(2, w//g))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*a
    n = nz(160, .5)+nz(60, .3)+nz(18, .2); yy = np.arange(h, dtype=np.float32)[:, None]
    ph = np.sqrt(d+1)*2.35; wl = np.clip((np.cos(ph*math.pi*.62)-.72)/.28, 0, 1)*np.exp(-d/95)          # water-lines hugging the coast
    hat = np.clip((np.sin((yy+n*26)*math.pi/7)-.80)/.2, 0, 1)*.16
    S = np.stack([44+20*n, 24+14*n, 12+6*n], -1)+(wl[..., None]*.75+hat[..., None])*np.array([170, 175, 150])
    fr = np.zeros((h, w), np.float32); g = 300; am = 1.
    while g > 9: fr += np.abs(nz(g, 1)-.5)*am; g = int(g/1.9); am *= .56
    fr = cv2.GaussianBlur(fr, (0, 0), 1.6); gx = -(cv2.Sobel(fr, cv2.CV_32F, 1, 0, ksize=5)+cv2.Sobel(fr, cv2.CV_32F, 0, 1, ksize=5)); gx = np.clip(gx/(gx.std()*3), -1, 1)
    ink = np.clip((np.sin(((np.arange(w)[None]+yy)*.5+n*40)*math.pi/4)-.35)/.6, 0, 1)*np.exp(-di/16)*.42                       # coast hachures
    T = np.stack([74+34*n, 134+40*n, 186+40*n], -1)*(1+.26*gx[..., None])*(1-ink[..., None]); T *= (.78+.22*np.clip(di/60, 0, 1))[..., None]
    o = S*(1-L[..., None])+T*L[..., None]; edge = np.exp(-((d+di)/2.0)**2); o = o*(1-.9*edge[..., None])+np.array([30, 40, 60])*.9*edge[..., None]
    o = np.clip(o, 0, 255).astype(np.uint8); cv2.imwrite(c, o); return o

# ---------------------------------------------------------------- brick shaft (perspective box, scrolls down)
class Shaft:
    def __init__(s):
        rg = np.random.default_rng(7); th, tw = 1536, 1024; bh, bw = 96, 256
        hgt = np.zeros((th, tw), np.float32); shade = np.zeros((th, tw), np.float32); yy, xx = np.mgrid[0:th, 0:tw]
        row = yy//bh; off = (row % 2)*bw//2; col = ((xx+off) % tw)//bw; r = rg.random((th//bh, tw//bw))
        shade = .55+.45*r[row, col]; ex = np.minimum((xx+off) % bw, bw-(xx+off) % bw); ey = np.minimum(yy % bh, bh-yy % bh); e = np.minimum(ex, ey).astype(np.float32)
        def nz(gy, gx, a): q = rg.random((gy, gx)).astype(np.float32); q = np.pad(q, 1, mode='wrap'); return cv2.resize(q, (tw*(gx+2)//gx, th*(gy+2)//gy), interpolation=cv2.INTER_CUBIC)[th//gy:th//gy+th, tw//gx:tw//gx+tw]*a
        n = nz(48, 32, .5)+nz(192, 128, .3)+nz(768, 512, .2); hgt = np.clip((e-5+5*(n-.5))/9, 0, 1)+.35*n
        gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3)
        lit = np.clip(.62-.55*gy-.18*gx, 0, 1.6); mort = np.clip((e-4)/6, 0, 1)
        eng = .84+.16*(np.sin((yy+6*n)*math.pi/4.5) > -.2)                                                  # engraved horizontal strokes
        v = (shade*mort+.20*(1-mort))*lit*eng*(.75+.5*n); soot = nz(6, 4, 1); v *= .62+.5*soot
        s.tex = np.clip(np.stack([v*92, v*104, v*196], -1), 0, 255).astype(np.uint8)
        # perspective box: back wall x in [300,780]; side walls from screen edge
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32); xb0, xb1 = 292., 788.; cy = 900.
        zf = np.ones_like(X); left = X < xb0; right = X > xb1
        half = (xb1-xb0)/2; cxm = 540.; k = np.maximum(half, np.abs(X-cxm))/half; zf = k                         # nearer = larger scale
        u = np.where(left | right, 0, (X-xb0)*1.05); depth = 1/k; u = np.where(left, 1024-(1-depth)*1500, u); u = np.where(right, 300+(1-depth)*1500, u)
        s.mu = (u % 1023).astype(np.float32); s.mv = ((Y-cy)/zf*1.05).astype(np.float32); s.k = k
        sh = np.where(left | right, .34+.5*(1-depth)*1.2, .62); corner = 1-.55*np.exp(-np.minimum(np.abs(X-xb0), np.abs(X-xb1))/34); s.sh = (sh*corner).astype(np.float32)
    def frame(s, cam, blur, warm, cold):
        im = cv2.remap(s.tex, s.mu, s.mv+cam % 1536, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        if blur > 2: im = cv2.blur(im, (1, int(blur) | 1))
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        g = s.sh*(.55+warm*1.9*yy**2.2+cold*1.0*(1-yy)**2.4)
        r = np.array([.55+cold*.9, .62+cold*.35, .95], np.float32)
        f = im.astype(np.float32); B = g*(.7+cold*1.3*(1-yy)**2); G = g*(.92+cold*.45*(1-yy)**2+.12*warm*yy); R = g*(1-.25*cold*(1-yy)+.25*warm*yy)
        f[..., 0] *= B; f[..., 1] *= G; f[..., 2] *= R; return np.clip(f, 0, 255).astype(np.uint8)

def bag_sprite(S=560):
    s, cr = surf(S, S); cr.translate(S/2, S/2+30); cr.scale(S/600, S/600)
    def body():
        cr.move_to(-58, -98); cr.curve_to(-190, -30, -232, 120, -168, 188); cr.curve_to(-110, 236, 110, 236, 168, 188); cr.curve_to(232, 120, 190, -30, 58, -98); cr.close_path()
    def neck():
        cr.move_to(-60, -100); cr.curve_to(-70, -140, -128, -190, -112, -214); cr.curve_to(-84, -196, -70, -232, -40, -206); cr.curve_to(-18, -236, 14, -236, 32, -206); cr.curve_to(64, -234, 86, -196, 116, -210); cr.curve_to(126, -186, 72, -140, 60, -100); cr.close_path()
    neck(); cr.set_source(lin(-110, 0, 110, 0, [(0, (.24, .07, .07)), (.4, (.66, .25, .16)), (.62, (.50, .16, .12)), (1, (.16, .04, .05))])); cr.fill_preserve(); cr.set_source_rgba(.08, .02, .03, 1); cr.set_line_width(5); cr.stroke()
    body(); cr.set_source(rad(-54, 10, 300, [(0, (.86, .42, .24)), (.35, (.64, .24, .15)), (.75, (.30, .08, .08)), (1, (.13, .03, .05))])); cr.fill_preserve(); cr.set_source_rgba(.08, .02, .03, 1); cr.set_line_width(6); cr.stroke()
    cr.save(); body(); cr.clip(); rnd = random.Random(3); cr.set_line_cap(1)
    for i in range(15):                                  # leather folds
        x = -120+i*17; cr.move_to(x*.42, -96); cr.curve_to(x*.8, -40, x*1.25, 30, x*1.3+rnd.uniform(-12, 12), 90+rnd.uniform(-40, 70)); cr.set_line_width(rnd.uniform(2, 5)); cr.set_source_rgba(.10, .02, .03, .55); cr.stroke()
        cr.move_to(x*.42+5, -92); cr.curve_to(x*.8+6, -40, x*1.25+6, 20, x*1.3+6, 60); cr.set_line_width(2); cr.set_source_rgba(1, .72, .42, .30); cr.stroke()
    for i in range(46):                                  # engraved cross-hatching on the shadow side
        y = -60+i*6.4; cr.move_to(60+.2*i, y); cr.curve_to(110, y+10, 160, y+24, 230, y+16); cr.set_line_width(1.6); cr.set_source_rgba(.06, .01, .03, .5); cr.stroke()
        cr.move_to(-230, y+30); cr.curve_to(-190, y+34, -160, y+24, -140, y+14); cr.stroke()
    cr.restore()
    for i, (dy, w) in enumerate(((-104, 17), (-92, 17))):  # gold cord
        cr.move_to(-66, dy); cr.curve_to(-30, dy+16, 30, dy+16, 66, dy); cr.set_line_width(w); cr.set_source_rgb(.30, .15, .04); cr.stroke_preserve(); cr.set_line_width(w-6); cr.set_source(lin(-66, 0, 66, 0, GOLDS)); cr.stroke()
    for sx in (-1, 1):
        cr.move_to(sx*10, -90); cr.curve_to(sx*60, -60, sx*70, -30, sx*52, 6); cr.set_line_width(9); cr.set_source_rgb(.30, .15, .04); cr.stroke_preserve(); cr.set_line_width(5); cr.set_source_rgb(.98, .78, .40); cr.stroke(); cr.arc(sx*52, 12, 10, 0, 7); cr.set_source_rgb(.98, .80, .44); cr.fill()
    cr.move_to(-70, 70); cr.set_font_size(1); return arr(s).copy()

def coin(cr, x, y, r, sp, a=1.):
    c = math.cos(sp); w = max(.10, abs(c)); th = r*.16*math.sin(sp)
    cr.save(); cr.translate(x, y); cr.save(); cr.translate(th, 0); cr.scale(w, 1); cr.arc(0, 0, r, 0, 7); cr.restore(); cr.set_source_rgba(.42, .22, .05, a); cr.fill()
    cr.save(); cr.scale(w, 1); cr.arc(0, 0, r, 0, 7); g = .5+.5*c; cr.set_source(lin(-r, -r, r, r, [(0, (1, .95, .70, a)), (.45, (.95, .68, .25, a)), (.6, (1, .98, .85, a) if g > .75 else (.98, .76, .34, a)), (1, (.58, .30, .08, a))])); cr.fill()
    cr.arc(0, 0, r*.76, 0, 7); cr.set_line_width(r*.08); cr.set_source_rgba(.45, .24, .06, .8*a); cr.stroke()
    cr.set_line_cap(1); cr.set_line_width(r*.10)
    for i in range(6):
        q = i*math.pi/3; dx, dy = math.sin(q), math.cos(q); cr.move_to(0, 0); cr.line_to(r*.52*dx, r*.52*dy)
        for sg in (-1, 1): cr.move_to(r*.32*dx, r*.32*dy); cr.line_to(r*.32*dx+r*.17*math.sin(q+sg*.9), r*.32*dy+r*.17*math.cos(q+sg*.9))
    cr.stroke(); cr.restore(); cr.restore()
def glint(cr, x, y, r, a, col=(1, .95, .78)):
    if a <= 0: return
    for dx, dy, w in ((1, 0, .055), (0, 1, .055), (.5, .5, .03), (.5, -.5, .03)):
        for sg in (-1, 1):
            cr.move_to(x-dy*r*w, y+dx*r*w); cr.line_to(x+sg*dx*r, y+sg*dy*r); cr.line_to(x+dy*r*w, y-dx*r*w); cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()

# ---------------------------------------------------------------- gift box
def gift(cr, cx, by, w, op, t, glow=1.):
    """by = bottom y; op 0..1 lid opening"""
    h = w*.72; x0 = cx-w/2; y0 = by-h
    cr.save(); cr.translate(cx, by); cr.scale(1, .16); cr.set_source(rad(0, 0, w*.86, [(0, (0, 0, 0, .8)), (.55, (0, 0, 0, .6)), (1, (0, 0, 0, 0))])); cr.arc(0, 0, w*.86, 0, 7); cr.fill(); cr.restore()
    if op > .02:      # light shaft rising out of the box
        for k in range(5):
            sp = (.36+.16*k)*w*(.6+.5*op); hh = 820*op*(1-.07*k); cr.move_to(cx-w*.40, y0+6); cr.line_to(cx-sp-60, y0-hh); cr.line_to(cx+sp+60, y0-hh); cr.line_to(cx+w*.40, y0+6); cr.close_path()
            cr.set_source(lin(0, y0, 0, y0-hh, [(0, (1, .86, .50, .20*glow)), (.35, (1, .74, .34, .09*glow)), (1, (1, .6, .3, 0))])); cr.fill()
        cr.move_to(cx-w*.44, y0+2); cr.line_to(cx-w*.34, y0-w*.09); cr.line_to(cx+w*.34, y0-w*.09); cr.line_to(cx+w*.44, y0+2); cr.close_path(); cr.set_source(lin(0, y0-w*.09, 0, y0, [(0, (1, .86, .52)), (1, (1, .98, .86))])); cr.fill()
    cr.rectangle(x0, y0, w, h); cr.set_source(lin(x0, y0, x0+w, by, [(0, (.80, .13, .15)), (.45, (.60, .06, .10)), (1, (.24, .02, .06))])); cr.fill()
    cr.save(); cr.rectangle(x0, y0, w, h); cr.clip(); cr.set_line_width(1.7)
    for i in range(int(w/7)*2):
        a = i*7; cr.move_to(x0+a, y0); cr.line_to(x0+a-h, by); cr.set_source_rgba(1, .55, .42, .10 if i % 2 else .05); cr.stroke()
    rnd = random.Random(5)
    for i in range(16):
        sx, sy = x0+w*(.09+.84*((i*37) % 100)/100), y0+h*(.14+.76*((i*61) % 100)/100)
        if abs(sx-cx) > w*.10: glint(cr, sx, sy, w*.035, .55, (1, .82, .5))
    cr.set_source(lin(0, y0, 0, y0+h*.24, [(0, (0, 0, 0, .55)), (1, (0, 0, 0, 0))])); cr.rectangle(x0, y0, w, h*.24); cr.fill(); cr.restore()
    rb = w*.075; cr.rectangle(cx-rb, y0, 2*rb, h); cr.set_source(lin(cx-rb, 0, cx+rb, 0, GOLDS)); cr.fill()
    cr.save(); ly = y0-op*w*.80; cr.translate(cx+op*w*.10, ly); cr.rotate(op*.16+(.012*math.sin(t*2.1) if op > .5 else 0)); lw, lh = w*1.10, w*.18    # lid
    cr.rectangle(-lw/2, -lh, lw, lh); cr.set_source(lin(-lw/2, -lh, lw/2, 0, [(0, (.96, .24, .22)), (.5, (.72, .09, .12)), (1, (.32, .03, .07))])); cr.fill()
    if op > .02: cr.rectangle(-lw/2, -7, lw, 7); cr.set_source_rgba(1, .85, .5, .85); cr.fill()
    cr.rectangle(-rb, -lh, 2*rb, lh); cr.set_source(lin(-rb, 0, rb, 0, GOLDS)); cr.fill()
    for sx in (-1, 1):        # bow loops + tails
        cr.move_to(0, -lh); cr.curve_to(sx*w*.10, -lh-w*.26, sx*w*.38, -lh-w*.24, sx*w*.33, -lh-w*.07); cr.curve_to(sx*w*.30, -lh+w*.02, sx*w*.12, -lh+w*.01, 0, -lh); cr.close_path()
        cr.set_source(lin(0, -lh-w*.24, sx*w*.34, -lh, GOLDS)); cr.fill_preserve(); cr.set_source_rgba(.38, .18, .04, .9); cr.set_line_width(3); cr.stroke()
        cr.move_to(sx*w*.05, -lh-w*.03); cr.curve_to(sx*w*.13, -lh-w*.15, sx*w*.27, -lh-w*.15, sx*w*.26, -lh-w*.07); cr.curve_to(sx*w*.22, -lh-w*.02, sx*w*.12, -lh-w*.02, sx*w*.05, -lh-w*.03); cr.close_path(); cr.set_source_rgba(.34, .15, .03, .62); cr.fill()
    cr.arc(0, -lh-w*.025, w*.052, 0, 7); cr.set_source(rad(-w*.015, -lh-w*.04, w*.07, [(0, (1, .97, .8)), (1, (.72, .42, .13))])); cr.fill(); cr.restore()
    return y0

def icon(cr, kind, x, y, s, a):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_width(5.5); cr.set_line_cap(1); cr.set_line_join(1)
    g = lin(-50, -50, 50, 50, [(0, (1, .97, .82, a)), (.5, (.99, .80, .42, a)), (1, (.80, .48, .16, a))])
    if kind == 'comment':
        cr.move_to(-46, -34); cr.curve_to(-46, -50, -36, -54, -24, -54); cr.line_to(24, -54); cr.curve_to(40, -54, 46, -46, 46, -34); cr.line_to(46, 6); cr.curve_to(46, 20, 38, 26, 24, 26); cr.line_to(-4, 26); cr.line_to(-26, 46); cr.line_to(-24, 26); cr.curve_to(-38, 26, -46, 18, -46, 6); cr.close_path()
        cr.set_source(g); cr.fill()
        cr.set_source_rgba(.20, .03, .06, a)
        for i in (-1, 0, 1): cr.arc(i*22, -14, 6.5, 0, 7); cr.fill()
    elif kind == 'share':
        cr.move_to(-54, -4); cr.line_to(54, -46); cr.line_to(12, 50); cr.line_to(-6, 12); cr.close_path(); cr.set_source(g); cr.fill()
        cr.move_to(-6, 12); cr.line_to(54, -46); cr.set_source_rgba(.20, .03, .06, a); cr.stroke()
    else:
        cr.move_to(-32, -52); cr.line_to(32, -52); cr.line_to(32, 50); cr.line_to(0, 22); cr.line_to(-32, 50); cr.close_path(); cr.set_source(g); cr.fill()
        cr.set_source_rgba(.20, .03, .06, a); cr.move_to(-13, -16); cr.line_to(-3, -5); cr.line_to(15, -26); cr.stroke()
    cr.restore()

def stocking(cr, x, y, s, sw, pal=0, bulge=0.):
    """knitted stocking hanging from (x,y); s = scale, sw = swing angle"""
    A = [((.90, .20, .18), (.58, .05, .10), (.22, .01, .06)), ((.96, .80, .48), (.72, .46, .20), (.30, .15, .06)), ((.30, .46, .40), (.10, .26, .24), (.03, .09, .10))][pal]
    cr.save(); cr.translate(x, y); cr.rotate(sw); cr.scale(s, s); cr.set_line_join(1); cr.set_line_cap(1)
    cr.move_to(26, 2); cr.curve_to(20, -26, 44, -26, 38, 4); cr.set_line_width(6); cr.set_source_rgb(.97, .80, .46); cr.stroke()
    def leg():
        b = 14*bulge; cr.move_to(-46, 40); cr.curve_to(-50-b, 110, -48-b, 150, -50, 178); cr.curve_to(-62, 214, -118, 212, -132, 246); cr.curve_to(-142, 284, -104, 300, -66, 296); cr.curve_to(-20, 292, 30, 272, 44, 226); cr.curve_to(52+b, 170, 48+b, 100, 46, 40); cr.close_path()
    leg(); cr.set_source(rad(-20, 110, 240, [(0, A[0]), (.5, A[1]), (1, A[2])])); cr.fill_preserve(); cr.set_source_rgba(.07, .01, .03, 1); cr.set_line_width(5); cr.stroke()
    cr.save(); leg(); cr.clip()
    for r in range(26):                                        # knit stitches
        for c in range(17):
            px, py = -146+c*12.4, 46+r*10.2; cr.move_to(px, py); cr.line_to(px+6.2, py+7); cr.line_to(px+12.4, py)
        cr.set_source_rgba(0, 0, 0, .26); cr.set_line_width(2.2); cr.stroke()
        for c in range(17): px, py = -146+c*12.4, 43.6+r*10.2; cr.move_to(px, py); cr.line_to(px+6.2, py+7); cr.line_to(px+12.4, py)
        cr.set_source_rgba(1, .86, .70, .13); cr.set_line_width(1.6); cr.stroke()
    for cy in (96, 150):                                       # snowflake band
        cr.rectangle(-150, cy-15, 220, 30); cr.set_source_rgba(1, .95, .85, .16); cr.fill()
        for k in range(5):
            cx = -36+k*19; cr.save(); cr.translate(cx, cy)
            for q in range(3): cr.move_to(-7*math.cos(q*math.pi/3), -7*math.sin(q*math.pi/3)); cr.line_to(7*math.cos(q*math.pi/3), 7*math.sin(q*math.pi/3))
            cr.restore(); cr.set_source_rgba(1, .96, .88, .92); cr.set_line_width(2.4); cr.stroke()
    cr.arc(-126, 270, 52, 0, 7); cr.set_source_rgba(1, .93, .80, .80); cr.fill(); cr.arc(56, 268, 46, 0, 7); cr.fill()
    cr.set_source(lin(-60, 0, 60, 0, [(0, (0, 0, 0, .0)), (.55, (0, 0, 0, 0)), (1, (0, 0, 0, .5))])); cr.paint(); cr.restore()
    rnd = random.Random(pal)                                   # fluffy cuff
    for k in range(3):
        for i in range(12): cr.arc(-52+i*9.4, 6+k*15+rnd.uniform(-2, 2), 12+rnd.uniform(-1, 2), 0, 7); v = 1-.10*k-.05*(i > 7); cr.set_source_rgb(v, v*.95, v*.86); cr.fill()
    for i in range(70): px, py = rnd.uniform(-56, 56), rnd.uniform(-6, 44); cr.move_to(px, py); cr.curve_to(px+4, py+3, px+3, py+7, px+7, py+8)
    cr.set_source_rgba(.45, .30, .24, .40); cr.set_line_width(1.5); cr.stroke(); cr.restore()
