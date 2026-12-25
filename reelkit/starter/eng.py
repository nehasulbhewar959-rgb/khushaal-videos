"""scenes of this reel. Every scene has an automatic version, so it renders at once; write your own sc_NAME for each one to make it special (see v9/eng9.py and v8/eng8.py)"""
import sys; sys.path.insert(0, '/home/claude/work/REEL')
import fx; from fx import *
# ---------------- the look: new fonts, colours and transitions in every video
fx.TIT, fx.SUB, fx.BODY, fx.KWF, fx.ACC = 'Playfair Display', 'Italiana', 'Barlow Condensed SemiBold', 'Playfair Display', 'gold'
PALS = ['warm', 'ice', 'amber', 'mossy', 'steel', 'leather', 'blood']                      # one colour world per scene (names: core.PAL, or add your own with pal())
AIR = ['dust', 'snow', 'embers', 'fog']                                                      # what floats in front of the camera
fx.TR.update({})                                                                             # {'scene': 'burn'} sets the cut INTO a scene
J = json.load(open('/home/claude/work/rit/scripts.json'))[core.KEY]; TITLE = J.get('title', ['', '']); SIGN = J.get('sign', '')
CAMS = [lambda D: [(0, .5, .47, 1.62), (.9, .5, .47, 1.24), (D, .5, .44, 1.40)],             # punch out, slow push in
        lambda D: [(0, .5, .74, 1.36), (D*.55, .5, .40, 1.22), (D, .5, .34, 1.34)],          # crane up
        lambda D: [(0, .30, .46, 1.36), (D*.6, .60, .44, 1.28), (D, .66, .42, 1.40)],        # truck right
        lambda D: [(0, .5, .40, 1.95), (1.1, .5, .46, 1.30), (D, .5, .50, 1.12)],            # detail, then reveal
        lambda D: [(0, .68, .50, 1.34), (D*.6, .40, .46, 1.30), (D, .36, .42, 1.46)],        # truck left
        lambda D: [(0, .5, .30, 1.36), (D*.5, .5, .52, 1.26), (D, .5, .60, 1.42)]]           # crane down
def auto(n):
    i = [s['n'] for s in S].index(n); p = PALS[i % len(PALS)]; air = AIR[i % len(AIR)]; k = 'k_'+n; keys = CAMS[i % len(CAMS)]; sg = 1 if i % 2 else -1
    def f(t, D):
        fl = FL(t, .04); lx, ly = G(k+'_light', (.5, .32)); lp = 1.25*eout(t/1.5)+.02 if i else 1.; pp = clamp((t-.45)/1.5)*1.05 if i else 1.       # the page draws itself line by line, then the colour floods in
        im, dep, c = drawill(k, p, t, cams(k, D, keys(D)), lambda q: (lx+.10*math.sin(q*.8+i), ly+.05*math.cos(q*.7)), lp=lp, pp=pp, amb=.42*fl, kd=.50*fl, em=0., fog=.24, seed=i, R=1300, dk=1.7, orb=lambda q: (sg*52*math.sin(q*.8-.6), 30*math.cos(q*.65)))
        im = bloom(im, .6); glows(im, k, c, t, .6*fl*pp); twinkle(im, k, c, t, 40, 1., pp)
        if air == 'snow': snow(im, t, dep, 260, cam=(c[0]*500, c[1]*900), a=.8)
        elif air == 'embers': embers(im, t, 110, a=.8, seed=i)
        elif air == 'fog': fogbank(im, t, .38, .45, (92, 74, 56), 50, i)
        else: dust(im, t, 130, .9)
        if i == 0 and t < 2.5 and TITLE[1]:                                                  # hook title
            o = clamp((2.45-t)/.3); s, cr = surf(); cr.set_source(lin(0, 0, 0, 900, [(0, (0, 0, .01, .80*o)), (.55, (0, 0, .01, .62*o)), (1, (0, 0, 0, 0))])); cr.rectangle(0, 0, W, 900); cr.fill(); z = 1+.05*(1-eout(t/.45)); cr.translate(540, 372-60*(1-eout(o))); cr.scale(z, z); label(cr, TITLE[0], 0, -100, 54, o, 9, (.96, .95, .92), fx.SUB); face(cr, fx.TIT, 100); sz = min(260, 960/max(1, adv(cr, TITLE[1]))*100); ftext(cr, TITLE[1], 0, sz*.40, sz, None, None, o, 12, 2, (t-.35)/.8, .9); over(im, arr(s))
        return im, dep
    return f
fx.AUTO[0] = auto
def sc_cta(t, D):
    """comment, share, SAVE THIS, FOLLOW, each on its spoken word"""
    t0 = T0('cta'); v = lambda w, d: (said(w) or t0+d)-t0; tc, th, tv, tf = v('comment', .3), v('share', .8), v('save', .9), v('follow', 2.0); first = next(s['n'] for s in S if s['n'] != 'cta'); both = said('comment') is not None or said('share') is not None; end = eio((t-tv+.25)/.55) if both else 1.
    bk = cache('ctabg', lambda: blurbg('k_'+first, PALS[0], .60, 12)); im = np.ascontiguousarray(warp(bk, 1.14+.02*t, 540, 860)); embers(im, t, 120, a=.8); s, cr = surf()
    for i, (k, lab, ton) in enumerate((('comment', 'COMMENT', tc), ('share', 'SHARE', th))):
        u = back((t-ton+.2)/.45, 1.5)*(1-end)
        if both and t > ton-.2 and u > .02: x = 540+(i-.5)*400; y = 800; hot = math.exp(-((t-ton-.18)/.30)**2); icon2(cr, k, x, y, (1.9+.5*hot)*clamp(u*1.2), clamp(u*2)); label(cr, lab, x, y+170, 46, clamp(u*1.5), 7)
    if end > .5:
        pill(cr, t, 720, 'SAVE THIS', 'SAVED', tv, .62, 480); pill(cr, t, 900, 'FOLLOW +', 'FOLLOWING', tf, .75, 560)
        if SIGN: face(cr, fx.TIT, 100); sz = min(170, 900/max(1, adv(cr, SIGN))*100); ftext(cr, SIGN, 540, 1190, sz, None, None, clamp((t-tf-.5)/.3), 10, 1, (t-tf-.8)/.9, .9)
    over(im, arr(s)); return im, None
fx.SC['cta'] = sc_cta
# ---------------- your own scenes:  def sc_NAME(t, D): ... return image, depth      then  fx.SC['NAME'] = sc_NAME
if __name__ == '__main__': main()
