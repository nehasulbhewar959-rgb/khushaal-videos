"""turn bright daylight backgrounds into night: far = dark, keep snow, moon and lit shapes"""
import sys, numpy as np, cv2, json
def go(n, far, lo=.05, hi=.35, keep=None, gamma=1.):
    f = f'/home/claude/work/v9/{n}.npz'; z = dict(np.load(f)); src = z.get('tone0', z['tone']); z['tone0'] = src; t = src.astype(np.float32)/255; d = cv2.GaussianBlur(z['depth'].astype(np.float32), (0, 0), 7)/255; k = np.clip((d-lo)/(hi-lo), 0, 1); m = far+(1-far)*k
    if keep:
        SH, SW = t.shape; yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        for u, v, r, s in keep: q = np.clip((r-np.hypot((xx/SW-u), (yy/SH-v)*SH/SW))/s+.5, 0, 1); m = np.maximum(m, q)
    z['tone'] = np.clip((t**gamma)*m*255, 0, 255).astype(np.uint8); np.savez(f, **z); print(n, 'night')
for a in json.loads(sys.argv[1]): go(**a)
