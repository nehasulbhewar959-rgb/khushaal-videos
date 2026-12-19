"""Constellation-star reel engine (/themeofluck: 11/11, 12/12, 11/22 style)."""
import math, random, subprocess, numpy as np, cv2, cairocffi as cairo
from hzlib import arc, glyph, figure_polys, CHAKRA_Y

W, H, FPS = 1080, 1920, 30
CX, CY = 540, 760
POP = "Poppins"

def mix(a, b, t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1-(1-x)**3
def ease(x): x = clamp(x); return x*x*(3-2*x)

# ---------- shapes: list of polylines + corner (sparkle) points ----------
def glyph2(ch):
    if ch == '/': return [[(.45, -.02), (.05, 1.02)]], .5
    if ch == '|': return [[(.1, -.1), (.1, 1.1)]], .2
    return glyph(ch)

def digits(s, cx, cy, h):
    polys, x = [], 0
    for ch in s:
        g, w = glyph2(ch)
        polys += [[(x+px, py) for px, py in p] for p in g]; x += w+.18
    x -= .18
    P = [[(cx+(px-x/2)*h, cy+(py-.5)*h) for px, py in p] for p in polys]
    return P, corners_of(P)

def corners_of(P, step=7):
    cs = []
    for p in P:
        if len(p) <= 6: cs += p
        else: cs += p[::step] + [p[-1]]
    return cs

def shp(name, arg=None):
    cx, cy = CX, CY
    if name == 'digits': return digits(arg, cx, cy, 300 if len(arg) <= 4 else 250)
    if name == 'mirror':
        P, C = digits(arg, cx, cy, 250); P = P + [[(cx, cy-230), (cx, cy+230)]]; return P, C + [(cx, cy-230), (cx, cy+230)]
    if name == 'moon':
        P = [arc(cx, cy, 230, 230, 60, 300, 30) + arc(cx+110, cy, 175, 205, 255, 105, 26)[::1]]
        return P, corners_of(P, 6)
    if name == 'sunrise':
        P = [arc(cx, cy+80, 170, 170, 180, 360, 20), [(cx-380, cy+80), (cx+380, cy+80)]]
        rays = []
        for i in range(7):
            a = math.radians(200+i*23.3); rays.append([(cx+math.cos(a)*210, cy+80+math.sin(a)*210), (cx+math.cos(a)*300, cy+80+math.sin(a)*300)])
        P += rays; return P, corners_of(P, 5)
    if name == 'paper':
        x0, y0, x1, y1 = cx-170, cy-230, cx+170, cy+230
        P = [[(x0, y0), (x1-70, y0), (x1, y0+70), (x1, y1), (x0, y1), (x0, y0)], [(x1-70, y0), (x1-70, y0+70), (x1, y0+70)]]
        P += [[(x0+50, y0+150+k*70), (x1-50, y0+150+k*70)] for k in range(4)]
        return P, [p for q in P for p in q]
    if name == 'fold':
        P = [[(cx-190, cy-120), (cx+190, cy-120), (cx+190, cy+120), (cx-190, cy+120), (cx-190, cy-120)], [(cx-190, cy-120), (cx, cy+20), (cx+190, cy-120)]]
        return P, [p for q in P for p in q]
    if name == 'flame':
        fl = [(cx, cy-260), (cx+70, cy-150), (cx+95, cy-60), (cx+70, cy+20), (cx, cy+55), (cx-70, cy+20), (cx-95, cy-60), (cx-60, cy-150), (cx, cy-260)]
        inner = [(cx, cy-120), (cx+35, cy-40), (cx, cy+10), (cx-35, cy-40), (cx, cy-120)]
        candle = [(cx-55, cy+80), (cx+55, cy+80), (cx+55, cy+300), (cx-55, cy+300), (cx-55, cy+80)]
        P = [fl, inner, candle, [(cx, cy+55), (cx, cy+80)]]; return P, fl + inner[:4] + candle[:4]
    if name == 'twelve':
        pts = [(cx+math.cos(math.radians(200+i*140/11))*330, cy+60+math.sin(math.radians(200+i*140/11))*330) for i in range(12)]
        P = [pts, [(cx, cy+120), (cx, cy+120)]]; return P, pts + [(cx, cy+120)]
    if name == 'star':
        P = [[(cx+math.cos(math.radians(-90+i*144))*240, cy+math.sin(math.radians(-90+i*144))*240) for i in range(6)]]
        return P, P[0][:5]
    if name == 'bubble':
        r = 50; x0, y0, x1, y1 = cx-260, cy-180, cx+260, cy+130
        p = arc(x1-r, y0+r, r, r, -90, 0, 6) + arc(x1-r, y1-r, r, r, 0, 90, 6) + [(cx-60, y1), (cx-140, y1+100), (cx-130, y1)] + arc(x0+r, y1-r, r, r, 90, 180, 6) + arc(x0+r, y0+r, r, r, 180, 270, 6) + [(x1-r, y0)]
        D, C = digits(arg or '', cx, cy-25, 150) if arg else ([], [])
        return [p] + D, corners_of([p], 5) + C
    if name == 'figure':
        P = figure_polys(cx, cy+30, 600); return P, corners_of(P, 5)
    if name == 'wave':
        P = [[(cx-400+800*i/60, cy+120*math.sin(i/60*2*math.pi*2.5)) for i in range(61)]]; return P, P[0][::6]
    if name == 'clock':
        c = arc(cx, cy, 250, 250, -90, 270, 48)
        P = [c, [(cx, cy), (cx, cy-160)], [(cx, cy), (cx+120, cy+50)]]; return P, c[::4] + [(cx, cy-160), (cx+120, cy+50)]
    if name == 'plane':
        P = [[(cx-200, cy+50), (cx+200, cy-140), (cx-50, cy+140), (cx-70, cy+30), (cx-200, cy+50)], [(cx-70, cy+30), (cx+200, cy-140)]]
        return P, [p for q in P for p in q]
    if name == 'fullmoon':
        c = arc(cx, cy, 250, 250, -90, 270, 40); P = [c, arc(cx-70, cy-60, 45, 45, 0, 360, 10), arc(cx+80, cy+60, 30, 30, 0, 360, 8)]
        return P, c[::4]
    if name == 'wallet':
        P = [[(cx-230, cy-150), (cx+230, cy-150), (cx+230, cy+150), (cx-230, cy+150), (cx-230, cy-150)],
             [(cx+60, cy-40), (cx+230, cy-40), (cx+230, cy+50), (cx+60, cy+50), (cx+60, cy-40)], arc(cx+120, cy+5, 18, 18, 0, 360, 8)]
        return P, P[0][:4] + P[1][:4] + [(cx+120, cy+5)]
    if name == 'coin':
        P = [arc(cx, cy, 200, 200, -90, 270, 36), arc(cx, cy, 150, 150, -90, 270, 28)]; D, C = digits('1', cx, cy, 160)
        return P + D, P[0][::4] + C
    if name in ('grapes', 'fruits'):
        P = []; C = []
        if name == 'grapes':
            pos = [(0, -150), (-70, -90), (70, -90), (-110, -10), (0, -20), (110, -10), (-70, 60), (70, 60), (0, 80), (-30, 150), (40, 150), (0, 220)]
            r = 45; P.append([(cx, cy-200), (cx+30, cy-260)])
        else:
            pos = [(math.cos(i*math.pi/6)*230, math.sin(i*math.pi/6)*230) for i in range(12)]; r = 55
        for dx, dy in pos:
            c = arc(cx+dx, cy+dy, r, r, -90, 270, 10); P.append(c); C.append((cx+dx, cy+dy-r))
        return P, C
    if name == 'suitcase':
        P = [[(cx-220, cy-130), (cx+220, cy-130), (cx+220, cy+190), (cx-220, cy+190), (cx-220, cy-130)],
             [(cx-70, cy-130), (cx-70, cy-200), (cx+70, cy-200), (cx+70, cy-130)], [(cx-120, cy-130), (cx-120, cy+190)], [(cx+120, cy-130), (cx+120, cy+190)]]
        return P, [p for q in P for p in q]
    if name == 'chair':
        P = [[(cx-110, cy-250), (cx-110, cy+250)], [(cx-110, cy+20), (cx+130, cy+20), (cx+130, cy+250)], [(cx-110, cy-250), (cx+10, cy-250), (cx+10, cy+20)]]
        return P, [p for q in P for p in q]
    if name == 'door':
        P = [[(cx-170, cy+260), (cx-170, cy-260), (cx+170, cy-260), (cx+170, cy+260)], [(cx-170, cy-260), (cx+60, cy-200), (cx+60, cy+300), (cx-170, cy+260)], arc(cx+20, cy+30, 12, 12, 0, 360, 6)]
        rays = [[(cx+190, cy-150+k*70), (cx+330, cy-180+k*80)] for k in range(5)]
        P += rays; return P, [p for q in P for p in q][::2]
    if name == 'none': return [], []
    raise ValueError(name)

def sample(P, N):
    if not P: return np.zeros((N, 2)), np.zeros(N, bool)
    lens = [sum(math.dist(p[i], p[i+1]) for i in range(len(p)-1)) or 1 for p in P]
    tot = sum(lens); cnt = [max(2, round(N*L/tot)) for L in lens]
    while sum(cnt) > N: cnt[cnt.index(max(cnt))] -= 1
    while sum(cnt) < N: cnt[cnt.index(max(cnt))] += 1
    pts, conn = [], []
    for p, L, c in zip(P, lens, cnt):
        cum = [0]
        for i in range(len(p)-1): cum.append(cum[-1]+math.dist(p[i], p[i+1]))
        for k in range(c):
            d = L*k/(c-1); j = 0
            while j < len(p)-2 and cum[j+1] < d: j += 1
            sg = (cum[j+1]-cum[j]) or 1; u = (d-cum[j])/sg
            pts.append((p[j][0]+(p[j+1][0]-p[j][0])*u, p[j][1]+(p[j+1][1]-p[j][1])*u)); conn.append(k < c-1)
    return np.array(pts), np.array(conn)

# ---------- drawing ----------
def font(cr, size, bold=False, fam=POP):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)

def tracked(cr, s, x, y, rgba, tr):
    ws = [cr.text_extents(c)[4] for c in s]; tot = sum(ws)+tr*(len(s)-1); xx = x-tot/2
    cr.set_source_rgba(*rgba)
    for c, w in zip(s, ws): cr.move_to(xx, y); cr.show_text(c); xx += w+tr
    return tot

def sparkle(cr, x, y, s, col, a):
    if a <= 0 or s <= 0: return
    for ang, L in ((0, 1), (math.pi/2, 1), (math.pi/4, .45), (3*math.pi/4, .45)):
        dx, dy = math.cos(ang)*s*L, math.sin(ang)*s*L
        g = cairo.LinearGradient(x-dx, y-dy, x+dx, y+dy)
        g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(.5, *col, a); g.add_color_stop_rgba(1, *col, 0)
        cr.set_source(g); cr.set_line_width(max(1.2, s*.07)); cr.move_to(x-dx, y-dy); cr.line_to(x+dx, y+dy); cr.stroke()
    cr.set_source_rgba(1, 1, 1, a); cr.arc(x, y, max(1.5, s*.08), 0, 6.283); cr.fill()

def moon_icon(cr, x, y, r, a):
    cr.push_group(); cr.set_source_rgba(1, .97, .9, a); cr.arc(x, y, r, 0, 6.283); cr.fill()
    cr.set_operator(cairo.OPERATOR_CLEAR); cr.arc(x+r*.45, y-r*.3, r*.9, 0, 6.283); cr.fill(); cr.pop_group_to_source(); cr.paint()

def pill(cr, text, k, filled, col):
    font(cr, 24, True); tw = tracked.__defaults__ if False else None
    w = 34 + sum(cr.text_extents(c)[4] for c in text) + 3*(len(text)-1) + 34; h = 64
    x0, y0 = 540-w/2, 1530
    cr.new_sub_path(); r = h/2; cr.arc(x0+w-r, y0+r, r, -math.pi/2, math.pi/2); cr.arc(x0+r, y0+r, r, math.pi/2, 1.5*math.pi); cr.close_path()
    if filled: cr.set_source_rgba(*col, k); cr.fill()
    else: cr.set_source_rgba(*col, k); cr.set_line_width(2.5); cr.stroke()
    tracked(cr, text, 540, y0+42, ((.08, .06, .04) if filled else col) + (k,), 3)

# shake curve measured from the 11/22 reel's flash (px at 1080w, per frame after impact)
SHAKE_X = [9, -22, -9, 6, -4, 5, -3, 3, -2, 1, 0]
SHAKE_Y = [3, -5, -2, 2, -1, 3, -1, 1, 0, 0, 0]

def render(spec, out, preview=None):
    """spec: dict(label, col, dur, lines=[(t0,t1,text,keywords)], scenes=[(t0,shape,arg,caption)],
       impact=t, steps: optional, pills=[(t0,t1,text,filled_at)]"""
    rnd = random.Random(spec.get('seed', 1)); col = spec['col']; bright = mix(col, (1, 1, 1), .45)
    D = spec['dur']; N = 140
    dust = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.5, 1.6), rnd.uniform(0, 6.28), rnd.uniform(.6, 2.2)) for _ in range(190)]
    burst = [(rnd.uniform(0, 6.283), rnd.uniform(.3, 1), rnd.uniform(.4, 1)) for _ in range(240)]
    scenes = spec['scenes']
    built = []
    for (t0, nm, arg, cap) in scenes:
        P, C = shp(nm, arg); pts, conn = sample(P, N); built.append((t0, pts, conn, C, cap, nm))
    cloud = np.array([(CX+rnd.gauss(0, 260), CY+rnd.gauss(0, 330)) for _ in range(N)])
    delays = np.array([rnd.uniform(0, .25) for _ in range(N)]); sw = np.array([(rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(N)])
    imp = spec['impact']; impacts = [imp] + spec.get('impacts', [])
    if preview is None:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        times = [i/FPS for i in range(int(D*FPS))]
    else: times = preview
    frames = []; surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for t in times:
        cr = cairo.Context(surf); cr.set_source_rgb(0, 0, 0); cr.paint()
        fi = int(round(t*FPS)); sx = sy = 0
        for ti in impacts:
            k = fi - int(round(ti*FPS))
            if 0 <= k < len(SHAKE_X): sx += SHAKE_X[k]*1.4; sy += SHAKE_Y[k]*1.4
        z = 1 + .02*math.sin(t*.4)
        if imp-.05 < t < imp+.5: z += .06*(1-eout((t-imp)/.5))   # punch-in on impact
        cr.translate(540+sx, 960+sy); cr.scale(z, z); cr.translate(-540, -960)
        for (x, y, r, ph, sp) in dust:
            cr.set_source_rgba(*bright, .12+.25*(.5+.5*math.sin(t*sp+ph))); cr.arc(x, y, r, 0, 6.283); cr.fill()
        # opening burst (from frame 0)
        if t < .9:
            k = t/.9; cr.set_line_width(2)
            for (ang, ln, sp) in burst:
                r0 = 20+k*1400*sp; r1 = r0+260*ln*(1-k)
                cr.set_source_rgba(*bright, (1-k)**1.5*.85)
                cr.move_to(CX+math.cos(ang)*r0, CY+math.sin(ang)*r0); cr.line_to(CX+math.cos(ang)*r1, CY+math.sin(ang)*r1); cr.stroke()
        # top label + moon
        font(cr, 21, True); la = clamp(t/.3)*clamp((D-.3-t)/.4)
        tw = tracked(cr, spec['label'], 540, 210, (*bright, .8*la), 7)
        cr.set_source_rgba(*bright, .45*la); cr.set_line_width(1.3)
        cr.move_to(540-tw/2-80, 203); cr.line_to(540-tw/2-24, 203); cr.move_to(540+tw/2+24, 203); cr.line_to(540+tw/2+80, 203); cr.stroke()
        moon_icon(cr, 960, 290, 15, .85*la)
        # constellation
        cur = None
        for i, b in enumerate(built):
            if t >= b[0]: cur = i
        if cur is not None:
            t0, B, conn, C, cap, nm = built[cur]
            A = built[cur-1][1] if cur > 0 else cloud
            u = np.clip((t-t0-delays)/.55, 0, 1); u = u*u*(3-2*u)
            mid = np.sin(u*math.pi)[:, None]
            pts = A*(1-u[:, None]) + B*u[:, None] + mid*sw*140
            settle = clamp((t-t0-.45)/.35)
            endfade = clamp((spec.get('shapes_off', D)-t)/.3)
            if nm != 'none':
                cr.set_line_width(1.4); cr.set_source_rgba(*bright, .42*settle*endfade)
                for i in range(N-1):
                    if conn[i]: cr.move_to(*pts[i]); cr.line_to(*pts[i+1])
                cr.stroke()
                for i in range(0, N, 2):
                    tw_ = .55+.45*math.sin(t*4+i)
                    cr.set_source_rgba(*mix(bright, (1, 1, 1), .5), .8*tw_*endfade); cr.arc(pts[i][0], pts[i][1], 1.6, 0, 6.283); cr.fill()
                for j, (x, y) in enumerate(C):
                    s = (14 + 26*(.5+.5*math.sin(t*2.2+j*1.9)))*settle
                    if j % 3 == 0: s *= 1.6
                    sparkle(cr, x, y, s, mix(bright, (1, 1, 1), .3), .95*settle*endfade)
                # special overlays
                if nm == 'figure' and spec.get('spot'):
                    y = CY+30+CHAKRA_Y[spec['spot']]*600 if spec['spot'] != 'body' else CY+30
                    s = (60+40*(.5+.5*math.sin(t*2.5)))*settle
                    sparkle(cr, CX, y, s, (1, 1, 1), settle*endfade)
                if nm == 'twelve':
                    sparkle(cr, CX, CY+120, (90+30*math.sin(t*3))*settle, (1, 1, 1), settle*endfade)
            if cap:
                font(cr, 20, True); ca = settle*clamp((scenes[cur+1][0]-t)/.25 if cur+1 < len(scenes) else 1)
                tracked(cr, cap, 540, CY+340, (*bright, .85*ca), 7)
        # karaoke lines (11/11 style)
        for (a0, a1, text, keys) in spec['lines']:
            if a0-.05 <= t <= a1+.15:
                la = clamp((t-a0+.05)/.15)*clamp((a1+.15-t)/.15)
                words = text.split(); font(cr, 44)
                # wrap into 2 lines
                lines_, curl = [], []
                for w in words:
                    trial = ' '.join(curl+[w]); font(cr, 50, True)
                    if cr.text_extents(trial)[4] > 880 and curl: lines_.append(curl); curl = [w]
                    else: curl.append(w)
                lines_.append(curl)
                nw = len(words); dur = max(.3, (a1-a0)*.8); idx = 0
                for li, lw in enumerate(lines_):
                    y = 1400 + li*66 - (len(lines_)-1)*33
                    widths = []
                    for w in lw:
                        kb = w.strip('.,!?…').lower() in keys; font(cr, 50, kb); widths.append((cr.text_extents(w)[4], kb))
                    font(cr, 50); sp = cr.text_extents(' ')[4]
                    tot = sum(x for x, _ in widths)+sp*(len(lw)-1); xx = 540-tot/2
                    for w, (wd, kb) in zip(lw, widths):
                        on = clamp((t-a0-dur*idx/nw)/.12)
                        font(cr, 50, kb)
                        c = mix((.55, .55, .55), (1, 1, 1), on) if not kb else mix((.6, .55, .45), mix(bright, (1, 1, 1), .6), on)
                        cr.set_source_rgba(*c, la*(.45+.55*on)); cr.move_to(xx, y); cr.show_text(w); xx += wd+sp; idx += 1
        for (p0, p1, text, fill_at) in spec.get('pills', []):
            if p0 <= t <= p1:
                k = eout((t-p0)/.3)*clamp((p1-t)/.25); pill(cr, text, k, t >= fill_at, mix(bright, (1, 1, 1), .5))
        for (n0, n1, text) in spec.get('notes', []):
            if n0 <= t <= n1:
                font(cr, 19, True); tracked(cr, text, 540, 1610, (.75, .72, .66, .7*clamp((t-n0)/.3)*clamp((n1-t)/.3)), 4)
        surf.flush()
        img = np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., :3].copy()
        sm = cv2.GaussianBlur(cv2.resize(img, (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), 5)
        img = cv2.add(img, cv2.resize(sm, (W, H)))
        fl = 0
        for tf, st in [(imp-.03, .85)] + [(x, .5) for x in spec.get('flashes', [])]:
            if 0 <= t-tf < .4: fl = max(fl, st*(1-(t-tf)/.4)**1.6)
        if fl > 0: img = cv2.addWeighted(img, 1-fl, np.full_like(img, (175, 195, 210)), fl, 0)
        if preview is None: ff.stdin.write(img.tobytes())
        else: frames.append(img)
    if preview is None: ff.stdin.close(); ff.wait()
    return frames

def preview_sheet(spec, times, path):
    fr = render(spec, None, times); sm = [cv2.resize(f, (216, 384)) for f in fr]
    while len(sm) % 6: sm.append(np.zeros_like(sm[0]))
    cv2.imwrite(path, np.vstack([np.hstack(sm[i:i+6]) for i in range(0, len(sm), 6)]))
