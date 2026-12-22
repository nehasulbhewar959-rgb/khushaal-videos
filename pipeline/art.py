"""Build detailed line-art drawings: lineart extraction -> skeleton stroke order -> npz for mg.py reveal."""
import sys, numpy as np, cv2
from PIL import Image
from collections import deque
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
sys.path.insert(0, '/home/claude/work')
from tools_lineart import Lineart

DET = Lineart.from_pretrained('lllyasviel/Annotators')
from transformers import pipeline
DEPTH = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')

def build(name, src, w, crop=None, mode='len', thr=.16, edge=.12):
    img = cv2.imread(src)
    if crop:
        h0, w0 = img.shape[:2]; x0, y0, x1, y1 = crop
        img = img[int(y0*h0):int(y1*h0), int(x0*w0):int(x1*w0)]
    h = int(w*img.shape[0]/img.shape[1])
    big = cv2.resize(img, (1024, int(1024*img.shape[0]/img.shape[1])), interpolation=cv2.INTER_CUBIC)
    la = DET(Image.fromarray(big[..., ::-1]), coarse=False, detect_resolution=1024, image_resolution=1024)
    la = np.asarray(la).astype(np.float32).mean(2)/255
    la = cv2.resize(la, (w, h), interpolation=cv2.INTER_AREA)
    la = np.clip((la-.08)/.75, 0, 1)**.9
    # soft edge vignette so drawing has no rectangular border
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex = np.minimum(xx, w-1-xx)/(edge*w); ey = np.minimum(yy, h-1-yy)/(edge*h)
    la *= np.clip(np.minimum(ex, ey), 0, 1)**1.5
    # depth-shaded volume fill (gives the drawing 3D depth)
    dep = np.asarray(DEPTH(Image.fromarray(big[..., ::-1]))['depth']).astype(np.float32)
    dep = cv2.resize(dep, (w, h)); dep = (dep-dep.min())/(np.ptp(dep)+1e-6)
    lum = cv2.resize(cv2.cvtColor(big, cv2.COLOR_BGR2GRAY), (w, h)).astype(np.float32)/255
    m = cv2.GaussianBlur(la, (0, 0), 9) > .06
    m = ndi.binary_fill_holes(ndi.binary_closing(m, np.ones((15, 15)), 2))
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 10)
    fill = np.clip(m*(.35+.65*dep**1.3)*(.45+.55*lum), 0, 1)*np.clip(np.minimum(ex, ey), 0, 1)
    # stroke order on skeleton
    sk = skeletonize(la > thr)
    lab, n = ndi.label(sk, np.ones((3, 3)))
    sizes = ndi.sum(sk, lab, range(1, n+1))
    order = np.full((h, w), np.inf, np.float32)
    comps = np.argsort(-sizes) if mode == 'len' else None
    if mode == 'bottomup':
        ys = ndi.maximum(yy, lab, range(1, n+1)); comps = np.argsort(-np.asarray(ys))
    if mode == 'center':
        com = ndi.center_of_mass(sk, lab, range(1, n+1)); comps = np.argsort([(c[0]-h*.45)**2+(c[1]-w/2)**2 for c in com])
    total = float(sk.sum()); done = 0.
    objs = ndi.find_objects(lab)
    for ci in comps:
        sl = objs[ci]; sub = lab[sl] == ci+1; pts = np.argwhere(sub)
        if mode == 'bottomup': start = tuple(pts[np.argmax(pts[:, 0])])
        else: start = tuple(pts[np.argmin(pts[:, 0]*3+pts[:, 1])])
        dist = np.full(sub.shape, -1, np.int32); dist[start] = 0; q = deque([start])
        while q:
            y, x = q.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y+dy, x+dx
                    if 0 <= ny < sub.shape[0] and 0 <= nx < sub.shape[1] and sub[ny, nx] and dist[ny, nx] < 0:
                        dist[ny, nx] = dist[y, x]+1; q.append((ny, nx))
        L = max(1, dist.max()); cnt = sub.sum()
        o = order[sl]; o[sub] = (done + dist[sub]/L*cnt)/total; done += cnt
    # spread order to all ink pixels from nearest skeleton pixel
    idx = ndi.distance_transform_edt(~np.isfinite(order), return_distances=False, return_indices=True)
    full = order[idx[0], idx[1]]
    sy, sx = np.nonzero(np.isfinite(order)); so = order[sy, sx]; srt = np.argsort(so)
    np.savez_compressed(f'/home/claude/work/draw/{name}.npz', la=(la*255).astype(np.uint8), fill=(fill*255).astype(np.uint8), order=full.astype(np.float16),
                        sy=sy[srt].astype(np.int16), sx=sx[srt].astype(np.int16), so=so[srt].astype(np.float32))
    v = np.clip(la*1.3+fill*.35, 0, 1); prev = np.dstack([v*.36, v*.78, v]); prev = (prev*255).astype(np.uint8)
    cv2.imwrite(f'/home/claude/work/draw/prev_{name}.jpg', prev)
    print(name, w, h, n, int(total))

if __name__ == '__main__':
    J = dict(
        ear=('ear_3.png', 860, (.05, 0, 1, .92), 'len'),
        fetus=('fetus_2.png', 760, None, 'center'),
        womb=('womb_3.png', 860, None, 'center'),
        mom=('mom_1.png', 860, (.07, .02, .97, 1), 'len'),
        eye=('eyec_0.png', 940, (.03,.03,.97,.97), 'len'),
        head=('head_3.png', 860, None, 'len'),
        tree=('tree_1.png', 1000, None, 'bottomup'),
    )
    for k in sys.argv[1].split(','):
        if '=' in k:
            k, src = k.split('='); build(k, src, 900, (.03, .03, .97, .97), 'center' if k == 'moon' else 'len')
        else:
            s, w, c, m = J[k]; build(k, s, w, c, m)
