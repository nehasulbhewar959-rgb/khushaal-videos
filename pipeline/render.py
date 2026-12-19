import sys, math, random, subprocess, json
import numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/work')
from hzlib import arc, figure_polys, sample, CHAKRA_Y
from cfg import V

W, H, FPS = 1080, 1920, 30
SERIF, SANS = "Cormorant Garamond", "Montserrat"

def hx(h): return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def mix(a, b, t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def eout(x): x = clamp(x); return 1-(1-x)**3
def win(t, a, b, fi=.3, fo=.3): return clamp((t-a)/fi)*clamp((b-t)/fo) if fo > 0 else clamp((t-a)/fi)

GOLD = (0.96, 0.76, 0.33)

def build(vid):
    c = [x for x in V if x[0] == vid][0]
    _, digits, label, part, spot, madefor, often, col, carriers, src = c
    num = digits.replace(" Hz", "")
    tint = mix(GOLD, hx(col), .30)          # slight colour shift per video
    bright = mix(tint, (1, 1, 1), .35)
    timing = json.load(open(f'/home/claude/work/vo/{vid}.json'))
    vo_end = timing['dur'] + .35             # voice starts at .35s in final timeline
    T = {}
    T['hero'] = .35 + timing['num_start']    # when the number is spoken
    s1 = max(vo_end + .25, 3.0)
    # scenes
    S = [('cleanse', s1, s1+2.6), ('ring', s1+2.6, s1+5.1), ('figure', s1+5.1, s1+7.9),
         ('clock', s1+7.9, s1+10.2), ('plane', s1+10.2, s1+12.4), ('bubble', s1+12.4, s1+14.6),
         ('follow', s1+14.6, s1+16.4)]
    end_sting = S[-1][2] + .35
    DUR = end_sting + 1.9
    return dict(num=num, label=label, part=part, spot=spot, madefor=madefor, often=often,
                tint=tint, bright=bright, T=T, S=S, vo_end=vo_end, end_sting=end_sting, DUR=DUR,
                carriers=carriers, seed=sum(map(ord, vid)))

# ---------- drawing helpers ----------
def font(cr, fam, size, bold=False, italic=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text_c(cr, s, x, y, rgba, track=0):
    if track:
        ws = [cr.text_extents(ch)[4] for ch in s]
        tot = sum(ws) + track*(len(s)-1); xx = x - tot/2
        cr.set_source_rgba(*rgba)
        for ch, w in zip(s, ws):
            cr.move_to(xx, y); cr.show_text(ch); xx += w + track
        return tot
    e = cr.text_extents(s); cr.move_to(x - e[4]/2, y); cr.set_source_rgba(*rgba); cr.show_text(s)
    return e[4]

def words_reveal(cr, words, x, y, t0, t, rgba, per=.13, size=None):
    # italic serif, word-by-word fade + blur-ish (alpha ramp), centered
    sp = cr.text_extents(' ')[4]
    ws = [cr.text_extents(w)[4] for w in words]
    tot = sum(ws) + sp*(len(words)-1); xx = x - tot/2
    for i, (w, wd) in enumerate(zip(words, ws)):
        a = eout((t - t0 - i*per)/.35)
        if a > 0:
            cr.set_source_rgba(rgba[0], rgba[1], rgba[2], rgba[3]*a)
            cr.move_to(xx, y + (1-a)*10); cr.show_text(w)
        xx += wd + sp

def gold_text(cr, s, x, y, size, tint, alpha=1, bold=False, fam="Playfair Display", track=0):
    font(cr, fam, size, bold=bold)
    e = cr.text_extents(s)
    g = cairo.LinearGradient(x - e[2]/2, y - size*.8, x + e[2]/2, y)
    g.add_color_stop_rgba(0, *mix(tint, (0, 0, 0), .35), alpha)
    g.add_color_stop_rgba(.35, *mix(tint, (1, 1, 1), .6), alpha)
    g.add_color_stop_rgba(.6, *tint, alpha)
    g.add_color_stop_rgba(1, *mix(tint, (0, 0, 0), .3), alpha)
    if track:
        ws = [cr.text_extents(ch)[4] for ch in s]; tot = sum(ws)+track*(len(s)-1); xx = x-tot/2
        for ch, w in zip(s, ws):
            cr.move_to(xx, y); cr.text_path(ch); xx += w+track
    else:
        cr.move_to(x - e[4]/2, y); cr.text_path(s)
    cr.set_source(g); cr.fill()

def bulb(cr, x, y, r, col, a):
    cr.set_source_rgba(*mix(col, (1, 1, 1), .4), a); cr.arc(x, y, r, 0, 2*math.pi); cr.fill()

def ig_icon(cr, x, y, s, a, grad=0):
    col = (1, 1, 1)
    if grad > 0:
        g = cairo.LinearGradient(x-s/2, y+s/2, x+s/2, y-s/2)
        g.add_color_stop_rgba(0, 1, .8, .2, a); g.add_color_stop_rgba(.5, .95, .1, .45, a); g.add_color_stop_rgba(1, .5, .2, .95, a)
        src = g
    else: src = cairo.SolidPattern(1, 1, 1, a)
    cr.set_source(src); cr.set_line_width(s*.09)
    r = s*.28; x0, y0 = x-s/2, y-s/2
    cr.new_sub_path(); cr.arc(x0+s-r, y0+r, r, -math.pi/2, 0); cr.arc(x0+s-r, y0+s-r, r, 0, math.pi/2)
    cr.arc(x0+r, y0+s-r, r, math.pi/2, math.pi); cr.arc(x0+r, y0+r, r, math.pi, 1.5*math.pi); cr.close_path(); cr.stroke()
    cr.arc(x, y, s*.22, 0, 2*math.pi); cr.stroke()
    cr.arc(x+s*.27, y-s*.27, s*.05, 0, 2*math.pi); cr.fill()

def moon(cr, x, y, r, a):
    cr.save(); cr.push_group()
    cr.set_source_rgba(1, .97, .9, a); cr.arc(x, y, r, 0, 2*math.pi); cr.fill()
    cr.set_operator(cairo.OPERATOR_CLEAR); cr.arc(x+r*.45, y-r*.3, r*.9, 0, 2*math.pi); cr.fill()
    cr.pop_group_to_source(); cr.paint(); cr.restore()

# ---------- shapes (point sets) ----------
N = 120
def shape_pts(name, cx, cy, P, rnd):
    if name == 'figure':
        return sample(figure_polys(cx, cy, 560), N)
    if name == 'clock':
        return sample([arc(cx, cy, 230, 230, -90, 270, 60), [(cx, cy), (cx, cy-150)], [(cx, cy), (cx+110, cy+40)]], N)
    if name == 'plane':
        s = 1.0
        pl = [[(cx-170, cy+40), (cx+170, cy-120), (cx-40, cy+120), (cx-60, cy+20), (cx-170, cy+40)], [(cx-60, cy+20), (cx+170, cy-120)]]
        return sample(pl, N)
    if name == 'bubble':
        r = 50; x0, y0, x1, y1 = cx-230, cy-170, cx+230, cy+120
        p = arc(x1-r, y0+r, r, r, -90, 0, 8) + arc(x1-r, y1-r, r, r, 0, 90, 8) + [(cx-60, y1), (cx-130, y1+90), (cx-120, y1)] + arc(x0+r, y1-r, r, r, 90, 180, 8) + arc(x0+r, y0+r, r, r, 180, 270, 8) + [(x1-r, y0)]
        return sample([p], N)
    if name == 'ring':
        return sample([arc(cx, cy, 250, 250, -90, 270, 90)], N)
    if name == 'scatter':
        pts = np.array([(cx + rnd.gauss(0, 300), cy + rnd.gauss(0, 380)) for _ in range(N)])
        return pts, np.zeros(N, bool)

def render(vid, out, preview_times=None):
    P = build(vid); rnd = random.Random(P['seed'])
    tint, bright = P['tint'], P['bright']; DUR = P['DUR']; S = P['S']; T = P['T']
    cx, cy = 540, 860
    # stars background
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.6, 1.8), rnd.uniform(0, 6.28), rnd.uniform(.5, 2)) for _ in range(170)]
    streaks = [(rnd.uniform(0, W), rnd.uniform(-H, H), rnd.uniform(300, 900), rnd.uniform(.2, .8)) for _ in range(90)]
    burst = [(rnd.uniform(0, 6.283), rnd.uniform(.4, 1.0), rnd.uniform(.3, 1)) for _ in range(260)]
    shapes = {n: shape_pts(n, cx, cy, P, rnd) for n in ['ring', 'figure', 'clock', 'plane', 'bubble', 'scatter']}
    delays = np.array([rnd.uniform(0, .35) for _ in range(N)])
    swirl = np.array([(rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N)])
    seq = [('ring', S[1][1]), ('figure', S[2][1]), ('clock', S[3][1]), ('plane', S[4][1]), ('bubble', S[5][1]), ('scatter', S[6][1])]
    # impacts for shake: (time, strength)
    impacts = [(.62, 26), (T['hero'], 18), (S[0][1]+1.35, 22), (S[2][1], 10), (S[5][1], 14), (P['end_sting'], 20)]
    whips = [S[1][1], S[2][1], S[3][1], S[4][1]]
    flashes = [(T['hero']-.05, .55), (S[0][1]+1.35, .45), (S[5][1]-.05, .8), (P['end_sting']-.02, .5)]

    vign = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx-540)/700.)**2 + ((yy-860)/1000.)**2)
    glowbg = np.clip(1-d, 0, 1)**2
    for k in range(3): vign[..., 2-k] = (glowbg*tint[k]*34).astype(np.uint8)

    def pts_at(t):
        # find current transition
        prev = None
        for i, (n, ts) in enumerate(seq):
            if t < ts:
                break
            prev = (n, ts)
        if prev is None: return None, 0
        n, ts = prev
        idx = [s[0] for s in seq].index(n)
        A = shapes[seq[idx-1][0]][0] if idx > 0 else shapes['scatter'][0]
        B, conn = shapes[n]
        u = np.clip((t - ts - delays)/.85, 0, 1); u = u*u*(3-2*u)
        bump = np.sin(u*math.pi)[:, None]*swirl*160
        pts = A*(1-u[:, None]) + B*u[:, None] + bump
        settle = clamp((t - ts - .75)/.5)
        return (pts, conn, n), settle

    if preview_times is None:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        times = [i/FPS for i in range(int(DUR*FPS))]
    else: times = preview_times
    frames = []
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for t in times:
        cr = cairo.Context(surf)
        cr.set_source_rgb(0, 0, 0); cr.paint()
        # camera: slow push + shake + whip
        zoom = 1 + .035*((t % 5)/5)
        sx = sy = 0
        for ti, st in impacts:
            if 0 <= t-ti < .45:
                k = (1-(t-ti)/.45)**2*st
                sx += k*math.sin(t*93); sy += k*math.cos(t*71)
        whip = 0
        for tw in whips:
            if -.18 < t-tw < .18: whip = (t-tw)/.18
        cr.translate(540+sx - whip*900*(1-abs(whip)), 960+sy); cr.scale(zoom, zoom); cr.translate(-540, -960)
        # stars
        for (x, y, r, ph, sp) in stars:
            a = .25+.35*(.5+.5*math.sin(t*sp+ph))
            cr.set_source_rgba(*bright, a*.8); cr.arc(x, y, r, 0, 6.283); cr.fill()
        # opening streaks (warp) 0-0.7
        if t < .75:
            cr.set_line_width(1.6)
            for (x, y0, ln, sp) in streaks:
                yy0 = (y0 + t*2600*sp) % (H+ln) - ln
                cr.set_source_rgba(*bright, .35*(1-t/.75)); cr.move_to(x, yy0); cr.line_to(x, yy0+ln*.25); cr.stroke()
        # burst at .6
        if .55 < t < 1.25:
            k = (t-.55)/.7
            cr.set_line_width(2)
            for (ang, ln, sp) in burst:
                r0 = 40 + k*1500*sp; r1 = r0 + 220*ln*(1-k)
                cr.set_source_rgba(*mix(tint, (1, 1, 1), .4), (1-k)*.9)
                cr.move_to(cx+math.cos(ang)*r0, 520+math.sin(ang)*r0); cr.line_to(cx+math.cos(ang)*r1, 520+math.sin(ang)*r1); cr.stroke()
        # top label
        font(cr, SANS, 22)
        la = win(t, .15, DUR-1.5, .4, .4)
        lab = f"{P['num']} HZ  ·  {P['label']}"
        tw_ = text_c(cr, lab, 540, 150, (*mix(bright, (1, 1, 1), .3), .85*la), track=6)
        cr.set_source_rgba(*bright, .5*la); cr.set_line_width(1.5)
        cr.move_to(540-tw_/2-90, 143); cr.line_to(540-tw_/2-30, 143); cr.move_to(540+tw_/2+30, 143); cr.line_to(540+tw_/2+90, 143); cr.stroke()
        # IG + handle + moon
        ia = win(t, .3, DUR-1.6, .4, .3)
        pos = (900, 330) if not (S[2][1] < t < S[4][1]) else (110, 1290)
        moon(cr, 960, 250, 16, .85*ia)

        # ---- HOOK: "Listen to this" + number ----
        hero_t = T['hero']
        if t < P['S'][0][1] + .3:
            ha = clamp((P['S'][0][1]+.3 - t)/.4)
            font(cr, SERIF, 64, italic=True)
            ly = 560 if t < hero_t else 470
            text_c(cr, "Listen to this", 540, ly, (1, 1, 1, ha*win(t, .3, 99, .35, 0)))
            if t > hero_t - .25:
                k = eout((t-hero_t+.25)/.5)
                size = 190 + 70*k
                cr.save(); cr.translate(540, 650); s_ = .6+.4*k; cr.scale(s_, s_)
                gold_text(cr, P['num'], 0, 0, size, tint, alpha=ha*k)
                font(cr, SERIF, 70, italic=True); text_c(cr, "Hz", 0, 150, (*bright, ha*k))
                cr.restore()
                # dotted ring + shockwave ring
                rr = 300
                cr.set_line_width(2); cr.set_dash([2, 9])
                cr.set_source_rgba(*bright, .45*ha*k); cr.arc(540, 640, rr, 0, 6.283); cr.stroke(); cr.set_dash([])
                sw = t-hero_t
                if 0 < sw < .7:
                    cr.set_line_width(10*(1-sw/.7)); cr.set_source_rgba(*mix(tint, (1, 1, 1), .5), 1-sw/.7)
                    cr.arc(540, 640, rr*.9 + sw*900, 0, 6.283); cr.stroke()
                font(cr, SERIF, 52, italic=True)
                words_reveal(cr, "frequency".split(), 540, 1045, hero_t+.35, t, (1, 1, 1, ha))
        # ---- scene texts ----
        sc = S[0]
        if sc[1]-.1 < t < sc[2]+.2:
            a = win(t, sc[1], sc[2], .2, .3)
            font(cr, SERIF, 60, italic=True)
            words_reveal(cr, "It cleanses and rejuvenates".split(), 540, 1180, sc[1], t, (1, 1, 1, a))
            # god rays + bold caps
            gt = t-(sc[1]+1.35)
            if gt > 0:
                ra = a*clamp(gt/.25)
                cr.save(); cr.translate(540, 1280); cr.rotate(t*.25)
                for i in range(16):
                    ang = i*2*math.pi/16
                    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1100)
                    g.add_color_stop_rgba(0, *tint, .35*ra); g.add_color_stop_rgba(1, *tint, 0)
                    cr.set_source(g); cr.move_to(0, 0); cr.arc(0, 0, 1100, ang-.07, ang+.07); cr.close_path(); cr.fill()
                cr.restore()
                k = eout(gt/.35)
                cr.save(); cr.translate(540, 1300); cr.scale(1.4-.4*k, 1.4-.4*k)
                gold_text(cr, f"YOUR {P['part'].upper()}.", 0, 0, 68, mix(tint, (1, 1, 1), .25), alpha=a*k, bold=True, fam=SANS, track=3)
                cr.restore()
        caps = {'ring': ("Made for", P['madefor'].upper()), 'figure': ("Close your eyes.", "JUST BREATHE  ·  LET IT PLAY"),
                'clock': (f"Listen {P['often']}.", "2–3 TIMES  ·  FEEL THE DIFFERENCE"),
                'plane': ("Save this for later…", "SHARE IT WITH SOMEONE WHO NEEDS IT"),
                'bubble': ("How did you feel after listening?", "TELL ME IN THE COMMENTS"),
                'follow': ("Follow for more", "REJUVENATE YOURSELF EVERY DAY")}
        for (n, a0, a1) in S[1:]:
            if a0-.05 < t < a1+.1:
                a = win(t, a0, a1, .15, .25)
                hero, sub = caps[n]
                font(cr, SERIF, 60 if len(hero) < 26 else 52, italic=True)
                words_reveal(cr, hero.split(), 540, 1360, a0+.15, t, (1, 1, 1, a))
                font(cr, SANS, 28, bold=True)
                sa = a*clamp((t-a0-.55)/.3)
                n_ch = int(len(sub)*clamp((t-a0-.55)/.6))
                text_c(cr, sub[:max(n_ch, 0)], 540, 1418, (*mix(tint, (1, 1, 1), .2), sa), track=4)
        # ---- constellation bulbs ----
        st, settle = pts_at(t)
        if st is not None and t < P['end_sting']-.1:
            pts, conn, nm = st
            fa = clamp((P['end_sting']-.1-t)/.3)
            lines_a = settle*.45*fa
            if lines_a > 0 and nm not in ('ring',):
                cr.set_line_width(1.6); cr.set_source_rgba(*bright, lines_a)
                for i in range(N-1):
                    if conn[i]:
                        cr.move_to(*pts[i]); cr.line_to(*pts[i+1])
                cr.stroke()
            for i in range(N):
                tw = .7+.3*math.sin(t*5+i*1.7)
                bulb(cr, pts[i][0], pts[i][1], 4.2 if nm != 'ring' else 5.5, tint, fa*tw)
            # number inside ring / bubble
            if nm in ('ring', 'bubble'):
                k = settle*fa
                gold_text(cr, P['num'], cx, cy+ (60 if nm == 'ring' else 15), 190 if nm == 'ring' else 130, tint, alpha=k)
                if nm == 'ring':
                    font(cr, SANS, 24, bold=True); text_c(cr, P['label'], cx, cy+300, (*bright, .8*k), track=7)
            if nm == 'figure':
                y = cy + CHAKRA_Y[P['spot']]*560 if P['spot'] != 'body' else cy
                k = settle*fa; pulse = .5+.5*math.sin(t*3)
                g = cairo.RadialGradient(cx, y, 0, cx, y, 140 if P['spot'] != 'body' else 380)
                g.add_color_stop_rgba(0, *mix(tint, (1, 1, 1), .5), .9*k); g.add_color_stop_rgba(1, *tint, 0)
                cr.set_source(g); cr.arc(cx, y, 400, 0, 6.283); cr.fill()
                # sunburst rays w/ bulb tips
                cr.set_line_width(1.6)
                for i in range(12):
                    ang = i*math.pi/6 + t*.15
                    r0, r1 = 70, 70 + (90+40*pulse)*k
                    cr.set_source_rgba(*bright, .6*k); cr.move_to(cx+math.cos(ang)*r0, y+math.sin(ang)*r0); cr.line_to(cx+math.cos(ang)*r1, y+math.sin(ang)*r1); cr.stroke()
                    bulb(cr, cx+math.cos(ang)*r1, y+math.sin(ang)*r1, 5, tint, k)
                for i in range(16):
                    ang = i*math.pi/8
                    bulb(cr, cx+math.cos(ang)*52, y+math.sin(ang)*52, 3.5, tint, k)
            if nm == 'plane':
                # dotted trail
                for i in range(18):
                    u = i/18
                    bulb(cr, cx-170-u*260, cy+40+math.sin(u*5+t*2)*60+u*120, 2.5, tint, .6*settle*(1-u)*fa)
        # follow pill
        f0 = S[6][1]
        if f0 < t < P['end_sting']:
            k = eout((t-f0-.2)/.4)*clamp((P['end_sting']-t)/.25)
            on = t > f0+1.0
            w_, h_ = 300, 76; x0, y0 = 540-w_/2, 860-h_/2
            cr.save(); cr.translate(540, 860); s_ = (.7+.3*k)*(1.08 if f0+1.0 < t < f0+1.15 else 1); cr.scale(s_, s_); cr.translate(-540, -860)
            cr.new_sub_path(); r = h_/2
            cr.arc(x0+w_-r, y0+r, r, -math.pi/2, math.pi/2); cr.arc(x0+r, y0+r, r, math.pi/2, 1.5*math.pi); cr.close_path()
            if on:
                g = cairo.LinearGradient(x0, y0, x0+w_, y0); g.add_color_stop_rgba(0, *mix(tint, (1, 1, 1), .4), k); g.add_color_stop_rgba(1, *tint, k)
                cr.set_source(g); cr.fill()
                font(cr, SANS, 30, bold=True); text_c(cr, "Following  ✓", 540, 871, (.1, .08, .05, k))
            else:
                cr.set_source_rgba(*bright, k); cr.set_line_width(3); cr.stroke()
                font(cr, SANS, 30, bold=True); text_c(cr, "Follow", 540, 871, (1, 1, 1, k))
            cr.restore()
        # end card
        es = P['end_sting']
        if t > es:
            k = eout((t-es)/.3)
            cr.save(); cr.translate(540, 900); s_ = 1.25-.25*k; cr.scale(s_, s_)
            cr.set_source_rgba(*bright, .5*k); cr.set_line_width(2)
            r = 40; x0, y0 = -110, -110
            cr.new_sub_path(); cr.arc(x0+220-r, y0+r, r, -math.pi/2, 0); cr.arc(x0+220-r, y0+220-r, r, 0, math.pi/2); cr.arc(x0+r, y0+220-r, r, math.pi/2, math.pi); cr.arc(x0+r, y0+r, r, math.pi, 1.5*math.pi); cr.close_path(); cr.stroke()
            ig_icon(cr, 0, 0, 110, k, grad=1 if t < es+1.2 else 0)
            cr.restore()
        # flashes
        fl = 0
        for tf, st_ in flashes:
            if 0 <= t-tf < .45: fl = max(fl, st_*(1-(t-tf)/.45)**1.5)
        surf.flush()
        img = np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., :3].copy()
        # glow
        small = cv2.resize(img, (W//4, H//4), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 6)
        glow = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        img = cv2.add(img, cv2.addWeighted(glow, 1.1, vign, 1, 0))
        if whip: img = cv2.blur(img, (int(1+60*(1-abs(whip))), 1))
        if fl > 0:
            beige = np.full_like(img, (150, 170, 185))
            img = cv2.addWeighted(img, 1-fl, beige, fl, 0)
        if preview_times is None: ff.stdin.write(img.tobytes())
        else: frames.append(img)
    if preview_times is None:
        ff.stdin.close(); ff.wait()
    return frames, P

if __name__ == '__main__':
    vid = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'preview':
        P = build(vid); ts = [float(x) for x in sys.argv[3].split(',')]
        fr, P = render(vid, None, ts)
        sm = [cv2.resize(f, (270, 480)) for f in fr]
        rows = [np.hstack(sm[i:i+6] + [np.zeros_like(sm[0])]*(6-len(sm[i:i+6]))) for i in range(0, len(sm), 6)]
        cv2.imwrite(f'/home/claude/work/prev_{vid}.jpg', np.vstack(rows))
        print(json.dumps({'DUR': P['DUR'], 'S': P['S'], 'T': P['T']}))
    else:
        render(vid, f'/home/claude/work/out/{vid}_v.mp4')
