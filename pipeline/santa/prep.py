"""illustration -> crisp engraving tone + ink lines + drawing order + depth + relief normals"""
import sys, numpy as np, cv2, torch
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
sys.path.insert(0, '/home/claude/work')
torch.set_num_threads(2)
SW, SH = 1344, 2352
_m = {}
def models():
    if _m: return _m
    from spandrel import ModelLoader
    import glob
    _m['sr'] = ModelLoader().load_from_file(glob.glob('/root/.cache/huggingface/hub/models--leonelhs--realesrgan/snapshots/*/realesr-general-x4v3.pth')[0]).model.eval()
    from transformers import pipeline
    _m['dep'] = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')
    from tools_lineart import Lineart
    _m['la'] = Lineart.from_pretrained('lllyasviel/Annotators')
    return _m
def prep(name, src, gamma=1.0, flip=False):
    M = models(); im = cv2.imread(src); hh, ww = im.shape[:2]; cx, cy = int(ww*.022), int(hh*.016); im = cv2.resize(im[cy:hh-cy, cx:ww-cx], (ww, hh), interpolation=cv2.INTER_LANCZOS4)   # trim the drawn border
    if flip: im = im[:, ::-1].copy()
    x = torch.from_numpy(im[..., ::-1].copy()).float().permute(2, 0, 1)[None]/255
    with torch.no_grad(): y = M['sr'](x)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1]
    big = cv2.resize((y*255).astype(np.uint8), (SW, SH), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    lo, hi = np.percentile(g, 1.5), np.percentile(g, 99.3); t = np.clip((g-lo)/(hi-lo), 0, 1)
    t = np.clip(t+.45*(t-cv2.GaussianBlur(t, (0, 0), 2.2)), 0, 1)**gamma
    pil = Image.fromarray(big[..., ::-1])
    la = np.asarray(M['la'](pil, coarse=False, detect_resolution=1344, image_resolution=1344)).astype(np.float32)
    la = cv2.resize(la.mean(2) if la.ndim == 3 else la, (SW, SH))/255; la = np.clip((la-.10)/.7, 0, 1)
    ridge = np.clip((t-cv2.GaussianBlur(t, (0, 0), 5))*3.2-.12, 0, 1)*np.clip(t*2, 0, 1); line = np.clip(np.maximum(la, ridge*.8), 0, 1)
    d = np.asarray(M['dep'](pil)['depth']).astype(np.float32); d = cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC); d = np.clip((d-np.percentile(d, .5))/(np.percentile(d, 99.5)-np.percentile(d, .5)), 0, 1)
    ds = cv2.GaussianBlur(cv2.medianBlur((d*255).astype(np.uint8), 9), (0, 0), 5)
    if name in ('roof', 'star'):                              # open sky (dark + far) sits behind smoke, clouds and hills
        sky = cv2.GaussianBlur(((cv2.GaussianBlur(t, (0, 0), 14) < .17) & (d < .45)).astype(np.float32), (0, 0), 5); np.save(f'/home/claude/work/v8/{name}_sky.npy', (sky*255).astype(np.uint8)); f = ds.astype(np.float32); ds = np.clip(np.where(f < 60, 60*.7+f*.3, f)*(1-sky)+sky*0, 0, 255).astype(np.uint8)
    h = cv2.GaussianBlur(d, (0, 0), 7)*260+cv2.GaussianBlur(t, (0, 0), 1.6)*5.5
    nx = -cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8; ny = -cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8; nz = np.ones_like(nx); n = np.sqrt(nx*nx+ny*ny+1); nrm = np.stack([nx/n, ny/n, nz/n], -1)
    # drawing order: long contours first, sweeping over the page, each stroke drawn along its length
    sk = skeletonize(line > .30); lab, k = ndi.label(sk, np.ones((3, 3))); idx = np.arange(1, k+1); size = np.asarray(ndi.sum(sk, lab, idx)); com = np.asarray(ndi.center_of_mass(sk, lab, idx))
    rg = np.random.default_rng(3); rank = np.argsort(np.argsort(-size))/max(1, k); sweep = com[:, 0]/SH*.55+np.abs(com[:, 1]/SW-.5)*.5
    base = .50*rank+.40*sweep+.10*rg.random(k); base = np.argsort(np.argsort(base))/k*.90
    yy, xx = np.mgrid[0:SH, 0:SW]; mny = np.asarray(ndi.minimum(yy, lab, idx)); mxy = np.asarray(ndi.maximum(yy, lab, idx)); mnx = np.asarray(ndi.minimum(xx, lab, idx)); mxx = np.asarray(ndi.maximum(xx, lab, idx))
    ys, xs = np.nonzero(sk); c = lab[ys, xs]-1; along = ((ys-mny[c])+(xs-mnx[c]))/np.maximum(1, (mxy-mny+mxx-mnx)[c]); length = np.clip(size[c]/900, .02, .10)
    o = np.full((SH, SW), -1, np.float32); o[ys, xs] = base[c]+along*length
    i2 = ndi.distance_transform_edt(o < 0, return_distances=False, return_indices=True); o = np.clip(o[i2[0], i2[1]], 0, 1)
    po = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (SW//8, SH//8), interpolation=cv2.INTER_AREA), (0, 0), 9), (SW, SH)); nzz = cv2.resize(rg.random((42, 24)).astype(np.float32), (SW, SH), interpolation=cv2.INTER_CUBIC)
    po = po+.35*nzz+.25*(1-t); po = (po-po.min())/np.ptp(po)*.80
    # brightest emissive spots (lights, flames, windows, stars) for twinkle
    b = cv2.GaussianBlur(t, (0, 0), 4); pk = (b == ndi.maximum_filter(b, 41)) & (b > .80); py, px = np.nonzero(pk); order = np.argsort(-b[py, px])[:90]
    np.savez(f'/home/claude/work/v8/{name}.npz', tone=(t*255).astype(np.uint8), line=(line*255).astype(np.uint8), order=(o*65535).astype(np.uint16), pord=(po*255).astype(np.uint8), depth=ds, nrm=(nrm*127).astype(np.int8), pk=np.stack([px[order], py[order]], 1).astype(np.int32))
    print(name, k, len(order), flush=True)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        p = a.split(':'); prep(p[0], p[1], float(p[2]) if len(p) > 2 else 1.0, len(p) > 3)
