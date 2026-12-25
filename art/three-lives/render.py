"""Render the film. usage: render.py film [crf] | render.py t1 t2 ... (stills, in seconds)"""
import sys, subprocess, numpy as np, cv2, math
from multiprocessing import Pool
from numba import njit
from orbits import *
FPS, DUR = 60, 15.0
KEYT, KEYS = [0, 3.3, 7.05, 10.9, 15], [-T-5.5, -T, 0, T, T+5]
HOLD, EPS = [.55, .55, .8], .022
INK = np.array([(.80,.70,.57), (1,.17,.09), (1,.52,.07), (.05,.74,.55), (.13,.30,1)], np.float32)

_t = np.linspace(0, DUR, 15001)
def _clock():
    """Film time -> simulation time: slow motion around each picture, never stopped, never reversed."""
    rate = np.zeros_like(_t)
    for i in range(4):
        a, b = KEYT[i], KEYT[i+1]; m = (_t >= a) & (_t <= b)
        l = a+(HOLD[i-1] if i else -2.2); r = b-(HOLD[i] if i < 3 else -3.0)
        u = np.clip((_t-l)/(r-l), 0, 1); sh = np.where(m, np.sin(np.pi*u)**2, 0)
        rate += np.where(m, EPS, 0)+sh*((KEYS[i+1]-KEYS[i])-EPS*(b-a))/np.trapezoid(sh, _t)
    s = np.concatenate([[0], np.cumsum((rate[1:]+rate[:-1])/2)*(_t[1]-_t[0])])
    return s+np.interp(KEYT[2], _t, -s)
_s = _clock()
def clock(t): return float(np.interp(t, _t, _s))

@njit(cache=True, fastmath=True)
def splat(img, S, k, ink, da, db, Ba, Bb, ca, cb, gain):
    for i in range(len(S)):
        q = S[i]
        a = kepler(q[0],q[1],q[2],q[3],q[4],q[5],da); b = kepler(q[0],q[1],q[2],q[3],q[4],q[5],db)
        za = D-(Ba[2,0]*a[0]+Ba[2,1]*a[1]+Ba[2,2]*a[2]); zb = D-(Bb[2,0]*b[0]+Bb[2,1]*b[1]+Bb[2,2]*b[2])
        if za < .6 or zb < .6: continue
        xa = ca[0]+F/za*(Ba[0,0]*a[0]+Ba[0,1]*a[1]+Ba[0,2]*a[2]); ya = ca[1]-F/za*(Ba[1,0]*a[0]+Ba[1,1]*a[1]+Ba[1,2]*a[2])
        xb = cb[0]+F/zb*(Bb[0,0]*b[0]+Bb[0,1]*b[1]+Bb[0,2]*b[2]); yb = cb[1]-F/zb*(Bb[1,0]*b[0]+Bb[1,1]*b[1]+Bb[1,2]*b[2])
        l = math.sqrt((xb-xa)**2+(yb-ya)**2); n = 1+min(90, int(l*.8))
        e = gain*(D/za)**1.5/n**.80                       # streaks keep a little extra light
        for j in range(n):
            t = (j+.5)/n; x = xa+(xb-xa)*t-.5; y = ya+(yb-ya)*t-.5
            x0 = math.floor(x); y0 = math.floor(y)
            if x0 < 1 or y0 < 1 or x0 > img.shape[1]-3 or y0 > img.shape[0]-3: continue
            for yy in range(y0-1, y0+3):
                wy = math.exp(-(yy-y)**2*1.0)
                for xx in range(x0-1, x0+3):
                    w = e*wy*math.exp(-(xx-x)**2*1.0)
                    for c in range(3): img[yy,xx,c] += w*ink[k[i],c]

def load(p="build/dust.npz"):
    global S, K, GAIN, YY, XX, TEXT
    z = np.load(p); S, K = z["S"], z["k"].astype(np.int64); GAIN = .62*(170_000/len(S))
    YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
    TEXT = []
    for i, (a, b) in enumerate([(.35, 2.35), (4.35, 5.85), (12.35, 99)]):
        t = cv2.imread(f"build/text{i}.png", cv2.IMREAD_UNCHANGED)
        if t is not None: TEXT.append((a, b, t[:, :, 2::-1].astype(np.float32)/255, t[:, :, 3:].astype(np.float32)/255))

def frame(t):
    ta, tb = max(0, t-.25/FPS*1.6), min(DUR, t+.25/FPS*1.6)
    sa, sb = clock(ta), clock(tb); (Ba, ca), (Bb, cb) = camera(sa), camera(sb)
    img = np.zeros((H, W, 3), np.float32)
    splat(img, S, K, INK, sa, sb, Ba, Bb, np.array(ca, float), np.array(cb, float), GAIN)
    c = ((ca[0]+cb[0])/2, (ca[1]+cb[1])/2)
    small = cv2.resize(img, (W//4, H//4), interpolation=cv2.INTER_AREA)
    img = img*.92+cv2.resize(cv2.GaussianBlur(small, (0,0), 2.2)*.16+cv2.GaussianBlur(small, (0,0), 14)*.08, (W, H))
    r2 = (XX-c[0])**2+(YY-c[1])**2; p = 1+.05*math.sin(t*5.1)+.03*math.sin(t*12.7)
    star = 3.5*np.exp(-r2/90)+.55*p/(1+r2/420)+.075*p/(1+r2/16000)
    img += star[..., None]*np.array([1, .80, .52], np.float32)
    dim = 1-.62*smooth((t-12.0)/1.2)                      # let the dust recede behind the title
    img = 1-np.exp(-1.25*dim*(img+np.array([.0015,.002,.004], np.float32)))
    img = img**(1/1.75)*min(1, t/.5+.02)*(1-smooth((t-14.55)/.42))
    for a, b, rgb, al in TEXT:
        o = smooth((t-a)/.5)*(1-smooth((t-b)/.4))
        if o > 0 and t < 14.99: al = al*o*(1-smooth((t-14.55)/.42)); img = img*(1-al)+rgb*al
    img += (np.random.default_rng(int(t*FPS)).random((H, W, 1), np.float32)-.5)*.012
    return (np.clip(img, 0, 1)*255+.5).astype(np.uint8)
def still(t): return frame(t).tobytes()

if __name__ == "__main__":
    if sys.argv[1] != "film":
        src = "build/dust.npz"; a = sys.argv[1:]
        if a[0].endswith(".npz"): src, a = a[0], a[1:]
        load(src)
        for v in a: cv2.imwrite(f"build/still_{float(v):05.2f}.png", frame(float(v))[:, :, ::-1])
        sys.exit()
    ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","slow","-crf",sys.argv[2] if len(sys.argv) > 2 else "19","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","build/silent.mp4"], stdin=subprocess.PIPE)
    with Pool(4, initializer=load) as p:
        for i, b in enumerate(p.imap(still, [(i+.5)/FPS for i in range(int(FPS*DUR))], chunksize=4)):
            ff.stdin.write(b)
            if i%100 == 0: print(i, flush=True)
    ff.stdin.close(); sys.exit(ff.wait())
