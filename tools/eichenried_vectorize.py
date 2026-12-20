"""Smooth vector outlines from the game's own Eichenried raster (so drawing matches the physics exactly)."""
import json, re
import numpy as np
from scipy import ndimage as ndi
from skimage import measure

SC = '/tmp/claude-0/-home-user-Claude-app/1fac5c94-5c18-554a-bf05-d6ed402ab4cc/scratchpad'
html = open('/home/user/Claude-app/index.html').read()
m = re.search(r'const EICH_RAS = (\{.*?\});\n', html)
RAS = json.loads(m.group(1))
EX = json.load(open(SC + '/eichenried/eich.json'))  # for the semirough band (visual only)

UP = 4            # sub-cells per 2 m cell -> 0.5 m
CELL = 2.0
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'

def enc_int(v):
    v = (v << 1) ^ (v >> 63)  # zigzag
    out = ''
    while True:
        b = v & 31; v >>= 5
        if v: out += B64[32 + b]
        else: out += B64[b]; break
    return out

def enc_ring(pts):
    s = ''; px = py = 0
    for x, y in pts:
        s += enc_int(x - px) + enc_int(y - py); px, py = x, y
    return s

def decode(R):
    rows = []
    for r in R['rle'].split('|'):
        row = ''
        for ch, n in re.findall(r'([a-z])(\d*)', r): row += ch * (int(n) if n else 1)
        rows.append(row)
    return np.array([list(r) for r in rows])

def rings(mask, ox, oy, sigma=1.9, level=.5, tol=.18, min_area=1.5):
    up = np.kron(mask.astype(float), np.ones((UP, UP)))
    up = np.pad(up, 6)
    f = ndi.gaussian_filter(up, sigma)
    out = []
    for c in measure.find_contours(f, level):
        c = c - 6
        poly = measure.approximate_polygon(c, tolerance=tol / (CELL / UP))
        if len(poly) < 4: continue
        xs = ox + (poly[:, 1] + .5) * (CELL / UP); ys = oy - (poly[:, 0] + .5) * (CELL / UP)
        area = abs(np.dot(xs, np.roll(ys, 1)) - np.dot(ys, np.roll(xs, 1))) / 2
        if area < min_area: continue
        out.append(enc_ring([(int(round(x * 10)), int(round(y * 10))) for x, y in zip(xs, ys)]))
    return ';'.join(out)

def ex_rings(lst):
    out = []
    for r in lst:
        pts = [(r[i], r[i + 1]) for i in range(0, len(r), 2)]
        out.append(enc_ring(pts))
    return ';'.join(out)

VEC = {}
total = 0
for L in 'ABC':
    VEC[L] = []
    for k, R in enumerate(RAS[L]):
        g = decode(R)
        ox, oy = R['ox'], R['oy']
        bunk = g == 'b'
        # bunkers inside the fairway count as fairway underneath, so no rough seam shows around them
        fair = (g == 'f') | (bunk & ndi.binary_dilation(g == 'f', iterations=1))
        v = {
            'r': rings(np.isin(g, list('rfgcbwt')), ox, oy, sigma=2.4, tol=.3, min_area=12),
            'f': rings(fair, ox, oy),
            'c': rings(np.isin(g, list('cg')), ox, oy),
            'g': rings(g == 'g', ox, oy, tol=.14),
            't': rings(g == 't', ox, oy, sigma=1.4, tol=.14),
            'b': rings(bunk, ox, oy, sigma=1.5, tol=.12, min_area=1),
            'w': rings(g == 'w', ox, oy, sigma=1.5, level=.42, tol=.15, min_area=1),
            'o': rings(g == 'o', ox, oy, sigma=2.6, tol=.35, min_area=8),
            's': ex_rings(EX[L][k]['vec']['s']),
        }
        n = sum(len(x) for x in v.values()); total += n
        VEC[L].append(v)
        print(L + str(k + 1), n)
open(SC + '/eich_vec.json', 'w').write(json.dumps(VEC, separators=(',', ':')))
print('total chars', total)
