import numpy as np, cv2, sys
SW, SH = 1344, 2352
def pg(P): return np.array([[((x/620)-.0208)/.9583*SW, ((y/1085)-.0156)/.9688*SH] for x, y in P], np.float32)
def poly(ps, f):
    m = np.zeros((SH, SW), np.uint8); [cv2.fillPoly(m, [np.round(pg(p)*16).astype(np.int32)], 255, cv2.LINE_AA, 4) for p in ps]; return cv2.GaussianBlur(m, (0, 0), f)
def save(n, a, b): np.save(f'{n}_w.npy', np.stack([a, b])); print(n)
def nicholas():
    robe = poly([[(318,38),(235,83),(190,180),(128,370),(133,470),(108,570),(0,730),(0,1085),(620,1085),(620,560),(560,470),(470,220),(420,88)]], 4)
    face = poly([[(290,135),(230,165),(195,250),(200,370),(205,420),(180,520),(176,650),(198,740),(240,822),(310,905),(372,860),(422,760),(458,600),(452,480),(437,370),(447,330),(432,220),(370,150)]], 7); can = poly([[(38,430),(118,430),(118,815),(30,815)]], 6)
    beard = poly([[(252,440),(290,418),(360,418),(430,385),(455,480),(458,600),(428,750),(382,850),(310,908),(240,822),(195,730),(177,640),(182,510),(207,408)]], 9); save('nicholas', cv2.subtract(robe, cv2.max(face, can)), beard)
def tree():
    t = poly([[(318,158),(350,250),(395,330),(402,400),(458,525),(420,560),(470,690),(442,720),(482,835),(420,866),(230,868),(193,850),(225,790),(193,720),(240,640),(203,565),(245,520),(233,470),(262,400),(285,330),(290,250)]], 6)
    w = poly([[(50,196),(103,206),(103,752),(48,756)],[(132,218),(196,228),(196,744),(132,744)],[(426,228),(488,216),(488,756),(442,748)],[(516,196),(568,180),(570,762),(516,752)]], 3); save('tree', t, cv2.subtract(w, t))
def gift():
    b = poly([[(259,848),(320,822),(380,778),(500,832),(526,850),(524,966),(437,1024),(261,967)]], 2.5); r = poly([[(311,828),(372,782),(405,780),(498,832),(494,862),(440,890),(388,868),(313,846)],[(314,862),(352,872),(346,994),(312,982)],[(471,880),(491,872),(489,986),(474,997)]], 2); save('gift', b, r)
    z = dict(np.load('gift.npz')); 
    if 'done' not in z:
        s = poly([[(196,100),(320,103),(322,800),(300,830),(262,850),(262,900),(196,898)]], 3).astype(np.float32)/255; k = 1-.52*s; z['tone'] = (z['tone']*k).astype(np.uint8); z['done'] = np.array(1); np.savez('gift.npz', **z)
def cloak():
    import eng8 as E; m = E.figmask()[0]; save('cloak', m, np.zeros_like(m))
def family():
    R = [[(436,222),(478,220),(502,240),(502,282),(472,272),(425,280),(420,262)],[(372,765),(395,735),(432,712),(448,760),(470,740),(486,690),(500,660),(560,655),(592,700),(594,800),(560,832),(500,832),(446,816),(440,790),(410,775)],[(430,1075),(470,980),(560,905),(606,860),(606,1075)]]
    B = [[(14,600),(60,585),(85,625),(112,690),(135,700),(150,690),(168,650),(180,700),(195,745),(205,772),(160,778),(155,805),(120,808),(60,815),(30,780),(14,700)],[(14,815),(80,818),(80,885),(165,930),(210,1000),(207,1075),(14,1075)]]
    save('family', poly(R, 6), poly(B, 6)); z = dict(np.load('family.npz'))
    if 'ff' in z: return
    t = z['tone']; l = z['line']; k = SW/930; q = np.zeros((SH, SW), np.uint8); cv2.ellipse(q, (int(769*k), int(688*k)), (int(11*k), int(15*k)), 0, 0, 360, 255, -1)
    t = cv2.inpaint(t, q, 9, cv2.INPAINT_TELEA); l = np.where(q > 0, 255 if l.mean() > 127 else 0, l).astype(np.uint8)
    d = np.zeros((SH, SW), np.float32); cv2.fillPoly(d, [np.int32(np.array([(738,706),(800,704),(826,760),(830,800),(770,800),(735,770)])*k)], 1.); d = cv2.GaussianBlur(d, (0, 0), 12); z['tone'] = (t*(1-.55*d)).astype(np.uint8); z['line'] = l; z['ff'] = np.array(1); np.savez('family.npz', **z)
def hearth():
    f = np.zeros((SH, SW), np.uint8); cv2.fillPoly(f, [np.int32(np.array([(196,730),(305,722),(418,738),(420,945),(192,922)])/np.array([620,1085])*np.array([SW, SH]))], 255); f = cv2.GaussianBlur(f, (0, 0), 7); save('hearth', 255-f, np.zeros_like(f))
def beard_fix():
    z = dict(np.load('nicholas.npz'))
    if 'bf' in z: return
    b = np.load('nicholas_w.npy')[1].astype(np.float32)/255; t = z['tone'].astype(np.float32); lo = cv2.GaussianBlur(t, (0, 0), 16); d = t-lo
    q = lo*.60+d*1.55+18; z['tone'] = np.clip(t+(q-t)*b, 0, 255).astype(np.uint8); z['bf'] = np.array(1); np.savez('nicholas.npz', **z); print('beard')
def tree2():
    z = np.load('tree.npz'); t = z['tone'].astype(np.float32); w = np.load('tree_w.npy'); a = w[0].astype(np.float32)/255
    core = cv2.erode(w[0], np.ones((75, 75), np.uint8)).astype(np.float32)/255; core = cv2.GaussianBlur(core, (0, 0), 6); lo = cv2.GaussianBlur(t, (0, 0), 9); k = np.clip((150-lo)/40, 0, 1); k = cv2.GaussianBlur(k, (0, 0), 3); a *= np.maximum(core, k)
    win = np.maximum(w[1].astype(np.float32)/255, np.where(np.arange(SW)[None, :] > 940, (w[0].astype(np.float32)/255)*(1-np.maximum(core, k)), 0)); np.save('tree_w.npy', np.stack([a*255, win*255]).astype(np.uint8))
    g = cv2.GaussianBlur(t, (0, 0), 7)-cv2.GaussianBlur(t, (0, 0), 17); g *= (core > .5); P = []
    while len(P) < 74:
        _, v, _, (x, y) = cv2.minMaxLoc(g)
        if v < 6: break
        c = t[max(0, y-9):y+10, max(0, x-9):x+10].mean(); r = 6
        while r < 24 and cv2.mean(t[max(0, y-r):y+r+1, max(0, x-r):x+r+1])[0] > c*.72: r += 1
        P.append((x, y, r)); cv2.circle(g, (x, y), max(30, int(r*2.0)), -99, -1)
    np.save('tree_b.npy', np.array(P)); print('baubles', len(P), sorted(p[2] for p in P)[-12:])
for f in sys.argv[1:]: globals()[f]()
