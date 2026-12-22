"""Golden motion-graphics reel engine: hand-designed animated line-art scenes (no AI images),
texture (grain + halftone), glow, animated typography, varied transitions, one jerk/shake/whoosh at start."""
import sys, json, math, random, subprocess, numpy as np, cv2, cairocffi as cairo
from scipy.io import wavfile
sys.path.insert(0, '/home/claude/work')
from audio import whoosh, riser, boom, chime, pluck, pad, reverb, place, SCALES, tick

W, H, FPS = 1080, 1920, 30
PAUSE = .35
GOLD = (.80, .89, 1.0); GOLD2 = (.93, .97, 1.0); AMBER = (.42, .6, .95)
KW1 = (.95, .55, .18); KW2 = (1, .95, .75); KW3 = (1.0, .78, .36)
SHX = [0, 32, -36, 22, -15, 10, -6, 4, -2, 1, 0]
SHY = [0, -18, 15, -10, 7, -4, 3, -2, 1, 0, 0]

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1-(1-x)**3
def eio(x): x = clamp(x); return x*x*(3-2*x)

# ------------------------------------------------------------ geometry helpers
def bez(p0, p1, p2, p3, n=24):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],
             (1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in np.linspace(0, 1, n)]
def arcp(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx+rx*math.cos(math.radians(a)), cy+ry*math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def T(pts, cx, cy, s, rot=0):
    c, si = math.cos(rot), math.sin(rot)
    return [(cx+(x*c-y*si)*s, cy+(x*si+y*c)*s) for x, y in pts]

def stroke_partial(cr, pts, frac, width, col, alpha):
    if frac <= 0 or len(pts) < 2: return None
    L = [0]
    for i in range(1, len(pts)): L.append(L[-1]+math.dist(pts[i-1], pts[i]))
    tgt = L[-1]*clamp(frac); cr.move_to(*pts[0]); end = pts[0]
    for i in range(1, len(pts)):
        if L[i] <= tgt: cr.line_to(*pts[i]); end = pts[i]
        else:
            u = (tgt-L[i-1])/max(1e-6, L[i]-L[i-1]); end = (pts[i-1][0]+(pts[i][0]-pts[i-1][0])*u, pts[i-1][1]+(pts[i][1]-pts[i-1][1])*u)
            cr.line_to(*end); break
    cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*col, alpha); cr.stroke()
    return end

def spark(cr, x, y, r, a, col=GOLD2):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 1, .9, a); g.add_color_stop_rgba(.25, *col, a*.7); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 6.283); cr.fill()

def glow_disc(cr, x, y, r, a, col=AMBER):
    a *= .55
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 6.283); cr.fill()

def dotted_ring(cr, cx, cy, r, n, a, rot=0, size=3):
    for i in range(n):
        ang = rot+i*2*math.pi/n
        cr.set_source_rgba(*GOLD2, a); cr.arc(cx+r*math.cos(ang), cy+r*math.sin(ang), size, 0, 6.283); cr.fill()

def tick_ring(cr, cx, cy, r, n, a, rot=0):
    cr.set_line_width(2)
    for i in range(n):
        ang = rot+i*2*math.pi/n; L = 14 if i % 5 == 0 else 7
        cr.move_to(cx+r*math.cos(ang), cy+r*math.sin(ang)); cr.line_to(cx+(r+L)*math.cos(ang), cy+(r+L)*math.sin(ang))
    cr.set_source_rgba(*GOLD, a*.6); cr.stroke()

# ------------------------------------------------------------ designed shapes (unit ~ 1 = 100px)
def ear_paths():
    helix = bez((-.2, 2.6), (2.4, 2.9), (2.6, -2.6), (-.4, -2.7), 50) + bez((-.4, -2.7), (-2.0, -2.8), (-2.3, -1.2), (-1.6, -.2), 30)
    anti = bez((1.4, 1.6), (2.0, .2), (1.6, -1.8), (.1, -1.8), 40) + bez((.1, -1.8), (-.9, -1.8), (-1.1, -.9), (-.5, -.4), 20)
    concha = bez((-.3, .2), (.9, -.3), (1.0, 1.0), (.1, 1.2), 30) + bez((.1, 1.2), (-.6, 1.3), (-.9, .6), (-.4, .4), 20)
    lobe = bez((-.2, 2.6), (-1.2, 2.6), (-1.3, 3.6), (-.2, 3.7), 24) + bez((-.2, 3.7), (.8, 3.8), (1.0, 3.0), (.6, 2.5), 20)
    tragus = bez((-1.3, .4), (-1.6, .9), (-1.5, 1.5), (-1.0, 1.6), 16)
    return [helix, anti, concha, lobe, tragus]

def fetus_paths():
    head = arcp(.3, -1.4, 1.05, 1.05, 0, 360, 60)
    back = bez((1.25, -.9), (2.4, .4), (1.9, 2.4), (.2, 2.6), 40) + bez((.2, 2.6), (-1.0, 2.7), (-1.6, 1.8), (-1.2, 1.0), 24)
    leg = bez((-1.2, 1.0), (-.4, 1.4), (.5, 1.2), (.4, .4), 24)
    arm = bez((-.3, -.5), (-.9, .1), (-.6, .8), (0, .6), 20)
    cord = bez((-.2, .9), (-1.2, .3), (-1.6, -.6), (-2.2, -1.2), 24)
    return [head, back, leg, arm, cord]

def eye_closed():
    lid = bez((-2, 0), (-1, 1.0), (1, 1.0), (2, 0), 40)
    lashes = []
    for i in range(7):
        t = .15+i*.7/6; x = -2+4*t; y = (1-(2*t-1)**2)*.75
        lashes.append([(x, y), (x+(x*.12), y+.45)])
    brow = bez((-2.1, -1.0), (-1, -1.6), (1, -1.6), (2.2, -1.1), 40)
    return [lid, brow] + lashes

def head_profile():
    return [bez((.9, 3.2), (.8, 2.2), (1.6, 1.9), (1.7, 1.4), 20) + bez((1.7, 1.4), (2.3, 1.2), (1.8, .8), (2.0, .5), 12)
            + bez((2.0, .5), (2.4, .2), (1.9, -.1), (2.1, -.5), 12) + bez((2.1, -.5), (2.6, -.9), (1.9, -1.3), (1.8, -1.8), 14)
            + bez((1.8, -1.8), (1.6, -3.6), (-1.6, -3.9), (-2.0, -1.6), 40) + bez((-2.0, -1.6), (-2.3, .2), (-1.6, 1.4), (-1.4, 3.2), 30)]

def tree(depth=7, seed=3):
    rnd = random.Random(seed); out = []
    def br(x, y, ang, L, d, t0):
        x2, y2 = x+L*math.cos(ang), y+L*math.sin(ang)
        out.append(((x, y), (x2, y2), t0, d))
        if d > 1:
            for k in (-1, 1):
                br(x2, y2, ang+k*rnd.uniform(.28, .55), L*rnd.uniform(.68, .8), d-1, t0+1)
            if rnd.random() < .3: br(x2, y2, ang+rnd.uniform(-.15, .15), L*.6, d-1, t0+1)
    br(0, 3.2, -math.pi/2, 1.5, depth, 0)
    roots = []
    def rt(x, y, ang, L, d, t0):
        x2, y2 = x+L*math.cos(ang), y+L*math.sin(ang); roots.append(((x, y), (x2, y2), t0, d))
        if d > 1:
            for k in (-1, 1): rt(x2, y2, ang+k*rnd.uniform(.3, .6), L*.7, d-1, t0+1)
    rt(0, 3.2, math.pi/2, .8, 5, 0)
    return out, roots

def door():
    return [[(-1.6, 3), (-1.6, -1.5)] + arcp(0, -1.5, 1.6, 1.6, 180, 360, 30) + [(1.6, -1.5), (1.6, 3)],
            [(-1.25, 3), (-1.25, -1.4)] + arcp(0, -1.4, 1.25, 1.25, 180, 360, 26) + [(1.25, -1.4), (1.25, 3)]]

def plane():
    return [[(-2, .5), (2, -1.4), (-.5, 1.5), (-.7, .3), (-2, .5)], [(-.7, .3), (2, -1.4)]]

def bookmark():
    return [[(-1, -1.6), (1, -1.6), (1, 1.8), (0, 1.0), (-1, 1.8), (-1, -1.6)]]

# ------------------------------------------------------------ detailed drawings (lineart + depth fill)
ART = {}
def art(k):
    if k not in ART:
        z = np.load(f'/home/claude/work/draw/{k}.npz')
        ART[k] = dict(la=z['la'].astype(np.float32)/255, fill=z['fill'].astype(np.float32)/255, order=z['order'].astype(np.float32),
                      sy=z['sy'], sx=z['sx'], so=z['so'])
        h, w = ART[k]['la'].shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
        ART[k]['vig'] = np.clip((1.02-r)/.3, 0, 1)**1.4
    return ART[k]
LINE = np.array([255, 222, 190], np.float32); HI = np.array([255, 250, 240], np.float32); AMB = np.array([215, 140, 70], np.float32)
def blit(a, k, cx, cy, p, alpha=1., fillk=.3):
    A = art(k); h, w = A['la'].shape; x0, y0 = int(cx-w/2), int(cy-h/2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
    if X1 <= X0 or Y1 <= Y0 or alpha <= 0: return
    sl = (slice(Y0-y0, Y1-y0), slice(X0-x0, X1-x0))
    rev = np.clip((p-A['order'][sl])/.006, 0, 1)
    vg = A['vig'][sl]; lv = A['la'][sl]*rev*alpha*vg; fv = A['fill'][sl]*clamp((p-.45)/.55)*fillk*.5*alpha*vg
    col = lv[..., None]*(LINE+(HI-LINE)*np.clip(lv*1.4-.5, 0, 1)[..., None])*1.0 + fv[..., None]*AMB
    al = np.clip(np.maximum(lv*.9, fv*.6), 0, 1)[..., None]
    reg = a[Y0:Y1, X0:X1].astype(np.float32)
    reg[..., :3] = np.minimum(255, reg[..., :3]*(1-al*.7)+col); reg[..., 3] = np.maximum(reg[..., 3], al[..., 0]*255)
    a[Y0:Y1, X0:X1] = reg.astype(np.uint8)
    if 0 < p < 1:   # glowing pen tips on the strokes being drawn
        i1 = np.searchsorted(A['so'], p); i0 = np.searchsorted(A['so'], p-.004)
        for i in np.linspace(i0, max(i0, i1-1), min(5, max(0, i1-i0))).astype(int):
            x, y = int(A['sx'][i])+x0, int(A['sy'][i])+y0
            if 0 <= x < W and 0 <= y < H:
                cv2.circle(a, (x, y), 7, (255, 250, 235, 255), -1, cv2.LINE_AA)

# ------------------------------------------------------------ scenes
class Ctx:
    def __init__(s, rnd): s.rnd = rnd

def draw_paths(cr, paths, cx, cy, s, frac, width=5, col=GOLD, alpha=1, stagger=.25, rot=0):
    n = len(paths); ends = []
    for i, p in enumerate(paths):
        f = clamp((frac - i*stagger/max(1, n-1)*1.0)/(1-stagger)) if n > 1 else frac
        e = stroke_partial(cr, T(p, cx, cy, s, rot), f, width, col, alpha)
        if e is not None and 0 < f < 1: ends.append(e)
    for e in ends: spark(cr, e[0], e[1], 26, .9*alpha)

def waves(cr, cx, cy, t, a, side=-1, n=4, rmax=480, col=(.55, .85, 1.0)):
    for i in range(n):
        ph = ((t*.7+i/n) % 1); r = 80+ph*rmax; al = (1-ph)**1.4*a
        a0, a1 = (150, 210) if side < 0 else (-30, 30)
        cr.set_line_width(4); cr.set_source_rgba(*col, al)
        cr.new_sub_path(); cr.arc(cx, cy, r, math.radians(a0), math.radians(a1)); cr.stroke()

def sc_ear(cr, lt, D, S):
    k = eout((lt+.9)/1.5); cx, cy = 600, 760
    glow_disc(cr, cx, cy, 520, .22); tick_ring(cr, cx, cy, 470, 72, .6*k, lt*.05)
    waves(cr, 250, 700, lt, .8*k)
    morph = clamp((lt-(D-2.0))/1.8) if S.get('morph') else 0
    S['art'].append(('ear', 540, 780, clamp((lt+.9)/3.2), 1-eio(clamp(morph*2.2)), .3))
    if morph > .3: S['art'].append(('fetus', 540, 780, clamp((morph-.3)*1.5), eio(clamp((morph-.3)*3)), .32))
    for i in range(30):
        a = S['r'][i]; x = cx+math.cos(a*6.28+lt*.2)*(300+90*math.sin(a*9)); y = cy+math.sin(a*6.28+lt*.2)*(420+60*math.cos(a*7))
        cr.set_source_rgba(*GOLD2, .5*k); cr.arc(x, y, 2.2, 0, 6.283); cr.fill()

def sc_womb(cr, lt, D, S):
    k = eout(lt/1.2); cx, cy = 540, 780
    glow_disc(cr, cx, cy, 560, .3)
    dotted_ring(cr, cx, cy, 505, 72, .6*k, lt*.15, 2.5)
    beat = max(0, math.sin(lt*7))**8
    S['art'].append(('womb', cx, cy, clamp(lt/2.4), .85+.15*beat, .32))
    for j in range(3):
        ang = lt*.9+j*2.09; spark(cr, cx+505*math.cos(ang), cy+505*math.sin(ang), 30, .9*k)

def sc_type(cr, lt, D, S):
    k = eout(lt/.35); cx, cy = 540, 760
    glow_disc(cr, cx, cy, 600, .25*k)
    word = S['word']
    cr.select_font_face(TITLEF, 0, 1); size = 170 if len(word) < 9 else 118
    cr.set_font_size(size*(1.25-.25*k)); e = cr.text_extents(word)
    x = cx-e[4]/2; y = cy+e[3]/3
    g = cairo.LinearGradient(x, y-e[3], x+e[4], y)
    for o, c in ((0, AMBER), (.4, (1, .95, .75)), (.7, GOLD), (1, AMBER)): g.add_color_stop_rgb(o, *c)
    jit = 6 if (S.get('glitch') and int(lt*30) % 7 < 2) else 0
    if jit:
        cr.move_to(x-jit, y); cr.text_path(word); cr.set_source_rgba(1, .2, .3, .5); cr.fill()
        cr.move_to(x+jit, y); cr.text_path(word); cr.set_source_rgba(.2, .8, 1, .5); cr.fill()
    cr.move_to(x, y); cr.text_path(word); cr.set_source(g); cr.fill()
    cr.set_line_width(2); cr.set_source_rgba(*GOLD, .6*k)
    w = e[4]*.6*k; cr.move_to(cx-w/2, y+60); cr.line_to(cx+w/2, y+60); cr.stroke()

def sc_voice(cr, lt, D, S):
    k = eout(lt/1.2); cx, cy = 540, 760
    glow_disc(cr, cx, cy, 520, .25)
    S['art'].append(('mom', 540, 830, clamp(lt/2.6), 1, .3))
    # her voice: sound waves flowing from her lips down into the belly
    pts = [(560-i*4.5, 330+i*6.2+18*math.sin(i*.45-lt*7)*k) for i in range(90)]
    stroke_partial(cr, pts, k, 4, (.6, .85, 1), .85)
    for i in range(5):
        ph = (lt*.7+i/5) % 1; spark(cr, 560-ph*400, 330+ph*560, 14, (1-ph)*.8)

def sc_sleep(cr, lt, D, S):
    k = eout(lt/1.2); cx, cy = 540, 820
    S['art'].append(('eye', 540, 860, clamp(lt/2.6), 1, .28))
    glow_disc(cr, 880, 250, 200, .25)
    moon = arcp(880, 250, 85, 85, 60, 300, 40) + arcp(922, 250, 67, 78, 255, 105, 30)
    stroke_partial(cr, moon, k, 5, GOLD2, 1)
    waves(cr, 170, cy, lt, .9*k); waves(cr, 910, cy, lt+.3, .9*k, side=1)
    for i in range(3):
        ph = (lt*.5+i/3) % 1; cr.select_font_face("Cormorant Garamond", 1, 1); cr.set_font_size(60+30*ph)
        cr.set_source_rgba(*GOLD2, (1-ph)*.7*k); cr.move_to(700+ph*90, 330-ph*150); cr.show_text("z")

def sc_seed(cr, lt, D, S):
    k = eout(lt/1.2); cx, cy = 560, 800
    S['art'].append(('head', 540, 800, clamp(lt/2.6), 1, .28))
    sx, sy = 585, 560
    glow_disc(cr, sx, sy, 140*(.6+.4*k), .7)
    seed = arcp(sx, sy, 22, 34, 0, 360, 30); stroke_partial(cr, seed, k, 5, GOLD2, 1)
    # sound waves travelling from outside into the head
    for i in range(6):
        ph = ((lt*.6+i/6) % 1); x = 1000-ph*(1000-sx)
        cr.set_line_width(3); cr.set_source_rgba(.6, .85, 1, .8*(1-ph)*k)
        cr.new_sub_path(); cr.arc(x, sy, 40, math.radians(140), math.radians(220)); cr.stroke()

def sc_grow(cr, lt, D, S):
    cx, cy = 540, 640; br, roots = S['tree']; g = clamp(lt/(D*.85))*8
    glow_disc(cr, cx, cy+480, 300, .4)
    S['art'].append(('tree', 540, 760, clamp(lt/(D*.8)), 1, .26))

def sc_identity(cr, lt, D, S):
    cx = 540; ys = [430, 760, 1090]; labels = ["THOUGHTS", "BELIEFS", "IDENTITY"]
    for i, (y, lab) in enumerate(zip(ys, labels)):
        k = eout((lt-i*.7)/.6)
        if k <= 0: continue
        r = 70+20*i
        glow_disc(cr, cx, y, r*2.2, .35*k)
        cr.set_line_width(4); cr.set_source_rgba(*GOLD, k); cr.new_sub_path(); cr.arc(cx, y, r*k, -math.pi/2, -math.pi/2+6.283*k); cr.stroke()
        dotted_ring(cr, cx, y, r+22, 24, .5*k, lt*(.3 if i % 2 else -.3), 2)
        cr.select_font_face("Montserrat", 0, 1); cr.set_font_size(30)
        ws = [cr.text_extents(c)[4] for c in lab]; tw = sum(ws)+6*(len(lab)-1); x = cx+r+50
        cr.set_source_rgba(*GOLD2, k)
        for c, w in zip(lab, ws): cr.move_to(x, y+11); cr.show_text(c); x += w+6
        if i > 0:
            stroke_partial(cr, [(cx, ys[i-1]+70+20*(i-1)), (cx, y-r)], k, 3, GOLD, .8)

def sc_door(cr, lt, D, S):
    k = eout(lt/1.0); cx, cy = 540, 720; o = eio((lt-.6)/1.6)
    glow_disc(cr, cx, cy+100, 420*(.4+.6*o), .8*o, GOLD2)
    # light shafts through the gap
    for i in range(9):
        a = -.5+i*.125
        cr.move_to(cx, cy+100); cr.line_to(cx+math.sin(a)*1300, cy+100+math.cos(a)*1300)
    cr.set_line_width(26); cr.set_source_rgba(1, .85, .5, .07*o); cr.stroke()
    draw_paths(cr, door(), cx, cy, 150, k, 5, GOLD)
    # door leaf swinging (perspective)
    lw = 240*(1-o*.85)
    cr.set_source_rgba(.15, .08, .03, .95); cr.rectangle(cx-188, cy-200, lw, 650); cr.fill()
    cr.set_line_width(3); cr.set_source_rgba(*GOLD, .9); cr.rectangle(cx-188, cy-200, lw, 650); cr.stroke()

def sc_road(cr, lt, D, S):
    k = eout(lt/1.4); cx, hy = 540, 720
    glow_disc(cr, cx, hy, 420, .7*k, GOLD2)
    sun = arcp(cx, hy, 150, 150, 180, 360, 40); stroke_partial(cr, sun, k, 5, GOLD2, 1)
    for i in range(11):
        a = math.radians(180+i*18); r0, r1 = 180, 180+80*k*(1+.2*math.sin(lt*3+i))
        cr.move_to(cx+math.cos(a)*r0, hy+math.sin(a)*r0); cr.line_to(cx+math.cos(a)*r1, hy+math.sin(a)*r1)
    cr.set_line_width(3); cr.set_source_rgba(*GOLD, .8*k); cr.stroke()
    cr.set_line_width(3); cr.set_source_rgba(*GOLD, 1); cr.move_to(60, hy); cr.line_to(1020, hy); cr.stroke()
    # sound wave becomes road
    pts = []
    for i in range(80):
        u = i/79; y = 1500-u*(1500-hy); x = cx + (1-u)*60*math.sin(u*28-lt*5)*(1-u)
        pts.append((x - (1-u)*380, y));
    stroke_partial(cr, pts, k, 4, (.6, .85, 1), .9)
    pts2 = [(x+2*(1-((y-hy)/(1500-hy)))*0+760*((y-hy)/(1500-hy)), y) for x, y in pts]
    stroke_partial(cr, pts2, k, 4, GOLD, .9)

def sc_save(cr, lt, D, S):
    k = eout(lt/1.0); cx, cy = 540, 740
    glow_disc(cr, cx, cy, 480, .35)
    draw_paths(cr, bookmark(), cx-170, cy, 110, k, 6, GOLD2)
    u = eio((lt-.6)/2.0)
    draw_paths(cr, plane(), cx+160+u*120, cy-u*140, 80, k, 5, GOLD)
    for i in range(10):
        ph = i/10; x = cx+160+u*120-ph*260; y = cy-u*140+ph*160
        cr.set_source_rgba(*GOLD2, .6*(1-ph)*k); cr.arc(x, y, 3, 0, 6.283); cr.fill()
    tick_ring(cr, cx, cy, 420, 90, .5*k, lt*.05)

def sc_art(cr, lt, D, S):
    k = eout(lt/1.2); cx, cy = 540, 780; fx = S.get('fx', [])
    glow_disc(cr, cx, cy, 560, .3)
    if 'ring' in fx:
        tick_ring(cr, cx, cy, 500, 90, .6*k, lt*.05); dotted_ring(cr, cx, cy, 540, 72, .5*k, -lt*.1, 2.2)
        for j in range(3):
            ang = lt*.8+j*2.09; spark(cr, cx+500*math.cos(ang), cy+500*math.sin(ang), 26, .8*k)
    if 'waves' in fx:
        waves(cr, 120, cy, lt, .8*k); waves(cr, 960, cy, lt+.3, .8*k, side=1)
    S['art'].append((S['key'], cx, cy, clamp(lt/min(3.0, D*.85)), .62 if S['key'] in ('moon', 'ocean') else 1, .22))

SCENES = dict(art=sc_art, ear=sc_ear, womb=sc_womb, type=sc_type, voice=sc_voice, sleep=sc_sleep, seed=sc_seed,
              grow=sc_grow, identity=sc_identity, door=sc_door, road=sc_road, save=sc_save)

# ------------------------------------------------------------ texture / background
def make_bg(rnd):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx-540)/700)**2+((yy-800)/1000)**2)
    base = np.clip(1-r, 0, 1)**1.6
    bg = np.zeros((H, W, 3), np.float32)
    bg[..., 0] = 14+48*base; bg[..., 1] = 7+22*base; bg[..., 2] = 5+12*base   # deep purple-brown
    # halftone dot grid (gold, very faint) + grain
    ht = np.zeros((H, W), np.float32)
    for y in range(0, H, 14):
        for x in range(0, W, 14):
            rr = 1.6*base[y, x]
            if rr > .3: cv2.circle(ht, (x+(7 if (y//14) % 2 else 0), y), int(rr+.5), 1, -1)
    bg += ht[..., None]*np.array([70, 52, 30], np.float32)*.6
    grain = np.random.default_rng(5).normal(0, 7, (H, W)).astype(np.float32)
    bg += grain[..., None]
    return np.clip(bg, 0, 255).astype(np.uint8)

def dust_layer(t, rnd_pts, scale=1.0):
    layer = np.zeros((H//2, W//2, 3), np.uint8)
    for x, y, z, ph in rnd_pts:
        X = (x*W/2 + 20*math.sin(t*.4+ph)) % (W/2); Y = (y*H/2 - t*12/z) % (H/2)
        a = (.4+.4*math.sin(t*2+ph))/z
        cv2.circle(layer, (int(X), int(Y)), max(1, int(2.5/z)), (float(255*a), float(215*a), float(170*a)), -1, cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(layer, (0, 0), 1.2), (W, H))

# ------------------------------------------------------------ typography
BODY = ("Outfit", 46); KWF = ("Great Vibes", 92); TITLEF = "Cinzel Decorative"
ANIMS = ['pop', 'blur', 'type', 'slide', 'wave', 'track', 'pop', 'wave', 'blur', 'slide', 'type', 'track', 'pop', 'wave']
def setf(cr, kw, sc=1.):
    if kw: cr.select_font_face(KWF[0], 0, 0); cr.set_font_size(KWF[1]*sc)
    else: cr.select_font_face(BODY[0], 0, 1); cr.set_font_size(BODY[1]*sc)
def kwgrad(cr, x, y, w, a):
    g = cairo.LinearGradient(x, y-60, x+w, y)
    for o, c in ((0, KW1), (.45, KW2), (1, KW3)): g.add_color_stop_rgba(o, *c, a)
    return g
def glyphs(cr, txt, x, y, kw, a, sc=1., track=0., vis=None, wave=None, t=0):
    setf(cr, kw, sc); n = len(txt) if vis is None else vis
    for i, ch in enumerate(txt[:n]):
        dy = 0 if wave is None else wave(i)
        la = a if wave is None else a*clamp(1-abs(dy)/40)
        w = cr.text_extents(ch)[4]
        cr.move_to(x+2, y+4+dy); cr.text_path(ch); cr.set_source_rgba(0, 0, 0, .55*la); cr.fill()
        if kw:
            cr.move_to(x, y+dy); cr.text_path(ch); cr.set_source_rgba(*KW3, .25*la); cr.set_line_width(6); cr.stroke()
            cr.move_to(x, y+dy); cr.text_path(ch); cr.set_source(kwgrad(cr, x, y, w, la)); cr.fill()
        else:
            cr.move_to(x, y+dy); cr.text_path(ch); cr.set_source_rgba(1, .98, .95, la); cr.fill()
        x += w+track
    return x
def wwidth(cr, w, kw, track=0.):
    setf(cr, kw); return sum(cr.text_extents(c)[4] for c in w)+track*(len(w)-1)

def caption(cr, ln, t, nxt):
    words = ln['text'].split(); keys = {k.lower().strip('.,!?…') for k in ln['keys']}
    style = ANIMS[ln.get('i', 0) % len(ANIMS)]
    iskw = [w.lower().strip('.,!?…') in keys for w in words]
    setf(cr, False); sp = cr.text_extents(' ')[4]*1.1
    wid = [wwidth(cr, w, k) for w, k in zip(words, iskw)]
    rows, cur, cw = [], [], 0
    for i, wd in enumerate(wid):
        if cw+wd > 880 and cur: rows.append(cur); cur, cw = [], 0
        cur.append(i); cw += wd+sp
    rows.append(cur)
    dur = max(.3, ln['t1']-ln['t0']); tot = sum(len(w) for w in words); acc = [0]
    for w in words: acc.append(acc[-1]+len(w))
    out_k = clamp((nxt-t)/.2); oy = (1-out_k)*-20
    lt = t-ln['t0']
    for ri, row in enumerate(rows):
        y = 1450+ri*92-(len(rows)-1)*46+oy
        rw = sum(wid[i] for i in row)+sp*(len(row)-1); x = 540-rw/2
        for i in row:
            w, kw = words[i], iskw[i]
            ts = ln['t0']+dur*.88*acc[i]/tot; u = (t-ts+.05)
            if style == 'track':
                ts = ln['t0']; u = t-ts+.05
            on = eout(u/.28)
            if on <= 0 and style != 'type': x += wid[i]+sp; continue
            a = on*out_k
            if style == 'pop':
                s1 = 1+.55*(1-eout(u/.22))-.08*math.sin(clamp(u/.35)*math.pi)
                cx_ = x+wid[i]/2; setf(cr, kw, s1); ww = sum(cr.text_extents(c)[4] for c in w)
                glyphs(cr, w, cx_-ww/2, y, kw, a, s1)
            elif style == 'blur':
                for k_ in range(4, 0, -1):
                    spread = (1-on)*k_*7
                    glyphs(cr, w, x-spread, y, kw, a*.18, 1., spread/3)
                glyphs(cr, w, x, y, kw, a*on)
            elif style == 'type':
                ch = int(clamp((t-ln['t0']+.05)/(dur*.9))*tot) - acc[i]
                if ch <= 0: x += wid[i]+sp; continue
                ex = glyphs(cr, w, x, y, kw, out_k, vis=min(len(w), ch))
                if ch < len(w) or (i == len(words)-1 and int(t*3) % 2 == 0 and ch >= len(w) and t < nxt-.3):
                    cr.rectangle(ex+3, y-40, 4, 48); cr.set_source_rgba(*GOLD2, .9*out_k); cr.fill()
            elif style == 'slide':
                d = (1 if i % 2 else -1)*(1-on)*140
                glyphs(cr, w, x+d, y, kw, a)
            elif style == 'wave':
                glyphs(cr, w, x, y, kw, out_k*clamp(u/.1), wave=lambda j, u=u: -38*math.sin(clamp((u-j*.03)/.32)*math.pi)*(1 if u-j*.03 < .32 else 0) if u-j*.03 > 0 else 40)
            elif style == 'track':
                tr = (1-eout(u/.9))*26
                cx_ = x+wid[i]/2; glyphs(cr, w, x-tr*(len(w)-1)/2*(1 if True else 0), y, kw, a, 1., tr)
            if kw and style != 'type' and 0 < u < .6:   # keyword flare
                fl = math.sin(clamp(u/.6)*math.pi)
                g = cairo.RadialGradient(x+wid[i]/2, y-25, 0, x+wid[i]/2, y-25, wid[i]*.8)
                g.add_color_stop_rgba(0, *KW2, .35*fl*out_k); g.add_color_stop_rgba(1, *KW3, 0)
                cr.set_source(g); cr.arc(x+wid[i]/2, y-25, wid[i]*.8, 0, 6.283); cr.fill()
            if kw and u > .2:   # underline sweep
                f = eout((u-.2)/.4); cr.set_line_width(2.5); cr.set_source_rgba(*KW3, .7*out_k)
                cr.move_to(x, y+14); cr.line_to(x+wid[i]*f, y+14); cr.stroke()
            x += wid[i]+sp

# ------------------------------------------------------------ build + render
TRANS = ['iris', 'burn', 'zoom', 'swipe', 'glitch', 'dissolve']

def build(key):
    Sx = json.load(open('/home/claude/work/rit/scripts.json'))[key]
    lens = json.load(open(f'/home/claude/work/rit/{key}/lens.json'))
    t = .3; lines = []
    for ln, d in zip(Sx['lines'], lens):
        lines.append(dict(t0=t, t1=t+d, text=ln[0], keys={k.lower() for k in ln[2]}, scene=ln[5], i=len(lines)))
        t += d+PAUSE
    D = t+.9
    scenes = []
    for ln in lines:
        sc = ln['scene']
        if scenes and scenes[-1]['spec'] == sc: scenes[-1]['t1'] = ln['t1']
        else: scenes.append(dict(spec=sc, t0=ln['t0'] if scenes else 0, t1=ln['t1']))
    for i in range(len(scenes)-1): scenes[i]['t1'] = scenes[i+1]['t0']
    scenes[-1]['t1'] = D
    for i, s in enumerate(scenes): s['trans'] = 'jerk' if i == 0 else TRANS[(i-1) % len(TRANS)]
    return lines, scenes, D

def draw_scene(sc, t, rnd_r, tree_data):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    name, *arg = sc['spec'].split(':')
    S = dict(r=rnd_r, tree=tree_data, art=[])
    if name == 'type': S['word'] = arg[0]; S['glitch'] = 'g' in arg[1:]
    if name == 'ear' and 'morph' in arg: S['morph'] = True
    if name == 'art': S['key'] = arg[0]; S['fx'] = arg[1:]
    lt = t-sc['t0']; D = sc['t1']-sc['t0']
    # gentle camera drift inside the design
    z = 1+.05*clamp(lt/max(1, D))
    SCENES[name](cr, lt, D, S)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    for k, x, y, p, al, fk in S['art']: blit(a, k, x, y, p, al, fk)
    M = cv2.getRotationMatrix2D((540, 960), 0, z)
    return cv2.warpAffine(a, M, (W, H))

def compose(bg, layer, dust, glow_amt):
    m = layer[..., 3:4].astype(np.float32)/255
    rgb = layer[..., :3].astype(np.float32)
    img = bg.astype(np.float32)*(1-m*.85) + rgb
    img = np.clip(img, 0, 255).astype(np.uint8)
    sm = cv2.resize(layer[..., :3], (W//4, H//4), interpolation=cv2.INTER_AREA)
    g1 = cv2.GaussianBlur(sm, (0, 0), 4); g2 = cv2.GaussianBlur(sm, (0, 0), 16)
    glow = cv2.addWeighted(g1, 1.2, g2, 1.6, 0)
    img = cv2.add(img, (cv2.resize(glow, (W, H))*glow_amt).astype(np.uint8))
    img = cv2.add(img, dust)
    # gold grade + texture: subtle grain over the whole frame
    return img

def render(key, out, preview=None):
    lines, scenes, D = build(key)
    rnd = random.Random(42); rnd_r = [rnd.random() for _ in range(60)]
    tree_data = tree(7, 5); bg = make_bg(rnd)
    dpts = [(rnd.random(), rnd.random(), rnd.uniform(.6, 2.5), rnd.uniform(0, 6.28)) for _ in range(120)]
    grain = [np.random.default_rng(i).normal(0, 9, (H//2, W//2)).astype(np.float32) for i in range(4)]
    yy = np.linspace(0, 1, H)[:, None]
    vig = (1-np.clip((yy-.62)/.38, 0, 1)**1.5*.6).astype(np.float32)[..., None]
    if preview is None:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        times = [i/FPS for i in range(int(D*FPS))]
    else: times = preview
    frames = []; TD = .35
    for t in times:
        fi = int(round(t*FPS))
        si = max(i for i, s in enumerate(scenes) if t >= s['t0'] or i == 0)
        sc = scenes[si]; lt = t-sc['t0']
        dust = dust_layer(t, dpts)
        img = compose(bg, draw_scene(sc, t, rnd_r, tree_data), dust, .65+.12*math.sin(t*2.4))
        # transition from previous scene
        if si > 0 and lt < TD:
            prev = compose(bg, draw_scene(scenes[si-1], t, rnd_r, tree_data), dust, .9)
            u = eio(lt/TD); tr = sc['trans']
            if tr == 'iris':
                m = np.zeros((H, W), np.uint8); cv2.circle(m, (540, 760), int(u*1300), 255, -1, cv2.LINE_AA)
                m = cv2.GaussianBlur(m, (0, 0), 12)[..., None].astype(np.float32)/255
                img = (img*m+prev*(1-m)).astype(np.uint8)
                ring = np.zeros_like(img); cv2.circle(ring, (540, 760), int(u*1300), (255, 220, 170), 6, cv2.LINE_AA); img = cv2.add(img, ring)
            elif tr == 'burn':
                leak = np.zeros_like(img, np.float32); leak[...] = (255, 215, 170)
                a = math.sin(u*math.pi)
                img = cv2.addWeighted((prev if u < .5 else img), 1, leak.astype(np.uint8), .85*a, 0)
            elif tr == 'zoom':
                s1 = 1+u*.8; M = cv2.getRotationMatrix2D((540, 760), 0, s1); p2 = cv2.warpAffine(prev, M, (W, H))
                s2 = .7+.3*u; M2 = cv2.getRotationMatrix2D((540, 760), 0, s2); n2 = cv2.warpAffine(img, M2, (W, H))
                img = cv2.addWeighted(p2, 1-u, n2, u, 0)
            elif tr == 'swipe':
                off = int(u*H); comp = np.zeros_like(img); comp[:H-off] = prev[off:]; comp[H-off:] = img[:off] if off else comp[H-off:]
                img = cv2.blur(comp, (1, int(1+60*math.sin(u*math.pi))))
            elif tr == 'glitch':
                base = prev if u < .5 else img
                b, g, r = cv2.split(base); sh = int(30*math.sin(u*math.pi))
                img = cv2.merge([np.roll(b, -sh, 1), g, np.roll(r, sh, 1)])
                for _ in range(6):
                    y0 = random.randint(0, H-80); h_ = random.randint(10, 60); img[y0:y0+h_] = np.roll(img[y0:y0+h_], random.randint(-80, 80), 1)
            else:
                img = cv2.addWeighted(prev, 1-u, img, u, 0)
                img = cv2.add(img, (cv2.GaussianBlur(img, (0, 0), 20)*math.sin(u*math.pi)*.6).astype(np.uint8))
        # opening: black frame then hard jerk + shake + flash (once)
        if si == 0:
            if fi == 0: img = np.zeros_like(img)
            else:
                k = fi-1; z = 1+.45*(1-eout(lt/.3))
                sx = SHX[k]*1.8 if k < len(SHX) else 0; sy = SHY[k]*1.8 if k < len(SHY) else 0
                M = cv2.getRotationMatrix2D((540, 760), (SHX[k]*.05 if k < len(SHX) else 0), z); M[0, 2] += sx; M[1, 2] += sy
                img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
                if lt < .15: img = cv2.addWeighted(img, .45, np.full_like(img, (255, 240, 225)), .55*(1-lt/.15), 0)
        # captions
        cs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(cs)
        for li, ln in enumerate(lines):
            nxt = lines[li+1]['t0']-.05 if li+1 < len(lines) else D
            if ln['t0']-.05 <= t < nxt: caption(cr, ln, t, nxt)
        for pi, (txt, ts) in enumerate((("SAVE THIS", lines[-2]['t0']+.6), ("FOLLOW  +", lines[-1]['t0']+.4))):
            if t <= ts: continue
            a = eout((t-ts)/.3); pop = 1+.25*(1-eout((t-ts)/.25))
            cr.select_font_face("Montserrat", 0, 1); cr.set_font_size(26*pop)
            tw = sum(cr.text_extents(c)[4] for c in txt)+4*(len(txt)-1); w_, h_ = tw+100, 64*pop; x0, y0 = 540-w_/2, 1590+pi*88-(h_-64)/2
            cr.new_sub_path(); r = h_/2; cr.arc(x0+w_-r, y0+r, r, -math.pi/2, math.pi/2); cr.arc(x0+r, y0+r, r, math.pi/2, 1.5*math.pi); cr.close_path()
            if pi == 1: cr.set_source_rgba(*GOLD, .9*a); cr.fill_preserve(); cr.set_source_rgba(.08, .04, .02, a)
            else: cr.set_source_rgba(*GOLD, a); cr.set_line_width(3); cr.stroke(); cr.set_source_rgba(*GOLD, a)
            cr.new_path(); xx_ = 540-tw/2
            for c in txt: cr.move_to(xx_, y0+h_/2+9*pop); cr.show_text(c); xx_ += cr.text_extents(c)[4]+4
        cs.flush(); arr = np.ndarray((H, W, 4), np.uint8, cs.get_data())
        img = (img.astype(np.float32)*vig).astype(np.uint8)
        m = arr[..., 3:4].astype(np.float32)/255
        img = (img*(1-m)+arr[..., :3]*m)
        gr = cv2.resize(grain[fi % 4], (W, H))[..., None]
        img = np.clip(img+gr, 0, 255).astype(np.uint8)
        if preview is None: ff.stdin.write(img.tobytes())
        else: frames.append(img)
    if preview is None: ff.stdin.close(); ff.wait()
    return frames, lines, scenes, D

def audio(key, lines, scenes, D, out):
    SR = 48000; n = int(D*SR); buf = np.zeros((n, 2)); rnd = random.Random(sum(map(ord, key))*5)
    root = 110*2**(rnd.randint(0, 11)/12); sc = rnd.choice(SCALES); bed = np.zeros((n, 2))
    for k, deg in enumerate([0, sc[2], sc[3], sc[4]]): place(bed, pad(root*2**(deg/12), D), 0, .045, pan=(k-1.5)*.4)
    place(bed, pad(root/2, D, .002), 0, .07)
    tt = .5; bpm = rnd.choice([68, 74, 80]); pat = [rnd.choice(sc)+12*rnd.choice([1, 1, 2]) for _ in range(8)]; i = 0
    while tt < D-.8:
        place(bed, pluck(root*2**(pat[i % 8]/12)), tt, .45, pan=rnd.uniform(-.5, .5)); tt += 60/bpm/2; i += 1
    buf += reverb(bed, rnd, .5, 3.2)
    fx = np.zeros((n, 2))
    place(fx, whoosh(.9, rnd, False, 1200, 12000), 0, 1.0); place(fx, boom(44, 2.4), 1/FPS, 1.3)   # ONE whoosh + hit at the start
    soft = {'iris': lambda: chime(rnd.uniform(1400, 2000), 2.2), 'burn': lambda: riser(.4, rnd, 600, 3000)*.6,
            'zoom': lambda: boom(rnd.uniform(70, 95), .8), 'swipe': lambda: tick(1800)*1.5,
            'glitch': lambda: tick(3200)*2, 'dissolve': lambda: chime(rnd.uniform(900, 1300), 2.5)}
    for s in scenes[1:]: place(fx, soft[s['trans']](), s['t0']-.05, .5, pan=rnd.uniform(-.3, .3))
    buf += reverb(fx, rnd, .25, 1.8)
    _, vo = wavfile.read(f'/home/claude/work/rit/{key}/vo.wav'); vo = vo.astype(float)/32768
    if vo.ndim == 1: vo = np.stack([vo, vo], 1)
    i0 = int(.3*SR); m = min(len(vo), n-i0)
    duck = np.ones(n); duck[i0:i0+m] = .6; buf *= duck[:, None]; buf[i0:i0+m] += vo[:m]*1.55
    buf = np.tanh(buf/np.abs(buf).max()*1.5)*.9
    wavfile.write(out, SR, (buf*32767).astype(np.int16))

if __name__ == '__main__':
    key = sys.argv[1]
    if len(sys.argv) > 2:
        fr, *_ = render(key, None, [float(x) for x in sys.argv[2].split(',')])
        sm = [cv2.resize(f, (216, 384)) for f in fr]
        while len(sm) % 6: sm.append(np.zeros_like(sm[0]))
        cv2.imwrite(f'/home/claude/work/p_mg3{key}.jpg', np.vstack([np.hstack(sm[i:i+6]) for i in range(0, len(sm), 6)]))
    else:
        o = '/home/claude/work/out'
        _, lines, scenes, D = render(key, f'{o}/m3{key}_v.mp4')
        audio(key, lines, scenes, D, f'{o}/m3{key}_a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/m3{key}_v.mp4', '-i', f'{o}/m3{key}_a.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{o}/mg3_{key}.mp4'])
        print(D)
