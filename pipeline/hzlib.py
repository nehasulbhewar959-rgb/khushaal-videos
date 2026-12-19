import math, random
import numpy as np

def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

# single-stroke glyphs, box w x 1 (y down)
def glyph(ch):
    W = 0.62
    if ch == '0': return [arc(W/2, .5, W/2, .5, -90, 270, 40)], W
    if ch == '1': return [[(.08, .22), (.3, 0), (.3, 1)]], .42
    if ch == '2': return [arc(W/2, .27, W/2, .27, 200, 360, 16) + arc(W/2, .27, W/2, .27, 0, 40, 4) + [(0, 1), (W, 1)]], W
    if ch == '3': return [arc(W/2, .25, W/2*.92, .25, 200, 450, 22) + arc(W/2, .74, W/2, .26, -90, 160, 22)], W
    if ch == '4': return [[(W*.78, 1), (W*.78, 0), (0, .7), (W, .7)]], W
    if ch == '5': return [[(W*.92, 0), (W*.12, 0), (W*.05, .44)] + arc(W/2, .68, W/2, .32, -130, 150, 24)], W
    if ch == '6': return [[(W*.82, .02)] + arc(W/2, .7, W/2, .3, 205, 565, 36)], W
    if ch == '7': return [[(0, 0), (W, 0), (W*.3, 1)]], W
    if ch == '8': return [arc(W/2, .24, W/2*.86, .24, 90, 450, 26), arc(W/2, .74, W/2, .26, -90, 270, 30)], W
    if ch == '9': return [arc(W/2, .3, W/2, .3, 25, 385, 36) + [(W*.2, 1)]], W
    if ch == '.': return [arc(.07, .95, .05, .05, 0, 360, 6)], .2
    if ch == 'H': return [[(0, 0), (0, 1)], [(W*.85, 0), (W*.85, 1)], [(0, .5), (W*.85, .5)]], W*.85
    if ch == 'z': return [[(0, .42), (W*.62, .42), (0, 1), (W*.62, 1)]], W*.62
    if ch == ' ': return [], .25
    raise ValueError(ch)

def text_polys(s, cx, cy, h):
    polys, x = [], 0
    for ch in s:
        g, w = glyph(ch)
        polys += [[(x + px, py) for px, py in p] for p in g]
        x += w + .16
    x -= .16
    return [[(cx + (px - x/2) * h, cy + (py - .5) * h) for px, py in p] for p in polys]

def wave_polys(cx, cy, w, amp, cycles=2.5, phase=0):
    n = 80
    return [[(cx - w/2 + w*i/n, cy + amp*math.sin(2*math.pi*cycles*i/n + phase)) for i in range(n+1)]]

def figure_polys(cx, cy, s):
    # meditating figure, s = height scale
    P = lambda pts: [(cx + x*s, cy + y*s) for x, y in pts]
    head = arc(0, -.40, .085, .095, -90, 270, 20)
    body = [(-.05, -.30), (-.17, -.24), (-.22, -.05), (-.24, .14), (-.30, .26), (-.44, .34),
            (-.30, .42), (0, .44), (.30, .42), (.44, .34), (.30, .26), (.24, .14), (.22, -.05), (.17, -.24), (.05, -.30)]
    arml = [(-.17, -.22), (-.27, -.02), (-.30, .16), (-.16, .26), (-.04, .24)]
    armr = [(.17, -.22), (.27, -.02), (.30, .16), (.16, .26), (.04, .24)]
    spine = [(0, -.30), (0, .38)]
    return [P(head), P(body), P(arml), P(armr), P(spine)]

CHAKRA_Y = {'root': .36, 'sacral': .24, 'solar': .10, 'heart': -.06, 'throat': -.24,
            'third': -.42, 'crown': -.56, 'head': -.40, 'body': .02}

def mandala_polys(cx, cy, r):
    p12 = [[(cx + r*math.cos(math.radians(-90 + 30*i)), cy + r*math.sin(math.radians(-90 + 30*i))) for i in range(13)]]
    r2 = r*.62
    hexa1 = [[(cx + r2*math.cos(math.radians(-90 + 120*i)), cy + r2*math.sin(math.radians(-90 + 120*i))) for i in range(4)]]
    hexa2 = [[(cx + r2*math.cos(math.radians(90 + 120*i)), cy + r2*math.sin(math.radians(90 + 120*i))) for i in range(4)]]
    inner = [arc(cx, cy, r*.28, r*.28, -90, 270, 24)]
    return p12 + hexa1 + hexa2 + inner

def sample(polys, N):
    lens = []
    for p in polys:
        L = sum(math.dist(p[i], p[i+1]) for i in range(len(p)-1))
        lens.append(L)
    tot = sum(lens)
    counts = [max(2, int(round(N*L/tot))) for L in lens]
    while sum(counts) > N: counts[counts.index(max(counts))] -= 1
    while sum(counts) < N: counts[counts.index(max(counts))] += 1
    pts, conn = [], []
    for p, L, c in zip(polys, lens, counts):
        cum = [0]
        for i in range(len(p)-1): cum.append(cum[-1] + math.dist(p[i], p[i+1]))
        for k in range(c):
            d = L*k/(c-1) if c > 1 else 0
            j = 0
            while j < len(p)-2 and cum[j+1] < d: j += 1
            seg = cum[j+1]-cum[j] or 1
            t = (d-cum[j])/seg
            pts.append((p[j][0] + (p[j+1][0]-p[j][0])*t, p[j][1] + (p[j+1][1]-p[j][1])*t))
            conn.append(k < c-1)
    return np.array(pts), np.array(conn)
