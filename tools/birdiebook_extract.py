"""Digitise the GC Eichenried birdie book hole maps into game rasters."""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

D = '/tmp/claude-0/-home-user-Claude-app/1fac5c94-5c18-554a-bf05-d6ed402ab4cc/scratchpad/eichenried'
LENS = {'A': [387, 186, 375, 304, 286, 428, 399, 171, 486], 'B': [415, 441, 139, 349, 351, 192, 443, 362, 461], 'C': [130, 334, 265, 504, 366, 453, 326, 156, 498]}
PARS = {'A': [4, 3, 4, 4, 4, 5, 4, 3, 5], 'B': [4, 5, 3, 4, 4, 3, 5, 4, 5], 'C': [3, 4, 4, 5, 4, 5, 4, 3, 5]}
PAGE0 = {'A': 5, 'B': 14, 'C': 23}
CELL = 2.0  # metres

PAL = {  # class: list of reference colours
    'white': [(248, 248, 248), (240, 240, 240), (232, 232, 232)],
    'fair': [(136, 208, 72)],
    'semi': [(112, 184, 80)],
    'green': [(184, 224, 120)],
    'fringe': [(160, 216, 104)],
    'bunker': [(248, 240, 48)],
    'path': [(248, 216, 0), (248, 216, 48)],
    'water': [(112, 208, 240)],
    'tree': [(48, 128, 56), (40, 96, 48), (48, 112, 56), (40, 80, 40), (32, 56, 40)],
}
CLS = list(PAL.keys())

def classify(a):
    H, W, _ = a.shape
    best = np.full((H, W), -1); bd = np.full((H, W), 1e9)
    for ci, c in enumerate(CLS):
        for col in PAL[c]:
            d = ((a - np.array(col)) ** 2).sum(axis=2)
            m = d < bd; bd[m] = d[m]; best[m] = ci
    best[bd > 38 ** 2] = -1  # unknown (text, lines, markers)
    return best

def frame(a):
    dark = a.sum(axis=2) < 200
    H, W = dark.shape
    col = dark.sum(axis=0)
    xs = [x for x in range(int(W * .27), W) if col[x] > H * .55]
    x0, x1 = xs[0], xs[-1]
    row = dark[:, x0:x1].sum(axis=1)
    ys = [y for y in range(H) if row[y] > (x1 - x0) * .8]
    return x0, ys[0], x1, ys[-1]

def comps(mask):
    lab, n = ndi.label(mask)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab[sl] == i
        area = int(m.sum())
        cy, cx = ndi.center_of_mass(m)
        out.append({'area': area, 'cx': cx + sl[1].start, 'cy': cy + sl[0].start, 'h': sl[0].stop - sl[0].start, 'w': sl[1].stop - sl[1].start})
    return out

def hole(loop, k):
    page = PAGE0[loop] + k
    a = np.array(Image.open(f'{D}/h-{page:02d}.png').convert('RGB')).astype(int)
    x0, y0, x1, y1 = frame(a)
    a = a[y0 + 4:y1 - 3, x0 + 4:x1 - 3]
    H, W, _ = a.shape
    cl = classify(a)
    idx = {c: i for i, c in enumerate(CLS)}
    # blank the PIN POSITIONS inset: a small box drawn with dark lines and mostly white inside
    dk = a.sum(axis=2) < 250
    runs = []
    for y in range(H):
        row = dk[y]; x = 0
        while x < W:
            if row[x]:
                x2 = x
                while x2 < W and row[x2]: x2 += 1
                if 60 <= x2 - x <= 120: runs.append((y, x, x2))
                x = x2
            else: x += 1
    for (ya, xa, xb) in runs:
        for (yb, xc, xd) in runs:
            if 55 <= yb - ya <= 130 and abs(xa - xc) <= 4 and abs(xb - xd) <= 4:
                box = cl[ya:yb, xa:xb]
                if (box == idx['white']).mean() > .45 and (box == idx['tree']).mean() < .1 and (box == idx['fair']).mean() < .1:
                    cl[max(0, ya - 2):yb + 3, max(0, xa - 2):xb + 3] = idx['white']
    # yellow tee marker: small round yellow blob (bunker or path colour) inside a tee box, lower half of the drawing
    yel = (cl == idx['bunker']) | (cl == idx['path'])
    # tee markers are round yellow dots with a dark outline, much smaller than any bunker
    cands = [c for c in comps(yel) if 25 <= c['area'] <= 200 and abs(c['h'] - c['w']) <= 4 and c['h'] <= 16 and c['cy'] > H * .45]
    # pick the one next to the red/blue tee markers' column: lowest-but-not-last usually; choose the one with most green tee-box around
    def boxness(c):
        y, x = int(c['cy']), int(c['cx'])
        win = cl[max(0, y - 14):y + 15, max(0, x - 14):x + 15]
        return (win == idx['green']).mean()
    cands.sort(key=lambda c: -boxness(c))
    if not cands: raise SystemExit(f'no tee {loop}{k+1}')
    tee = cands[0]
    # green: largest green-coloured component
    gm = cl == idx['green']
    gc = sorted([c for c in comps(gm) if c['cy'] < H * .5], key=lambda c: -c['area'])
    gr = gc[0]
    dpx = math.hypot(gr['cx'] - tee['cx'], gr['cy'] - tee['cy'])
    L = LENS[loop][k]
    s = L / dpx  # metres per pixel
    # world: origin at yellow tee, y up
    wx = lambda px: (px - tee['cx']) * s
    wy = lambda py: (tee['cy'] - py) * s
    # other green blobs are tee boxes
    lab, n = ndi.label(gm)
    green_id = lab[int(gr['cy']), int(gr['cx'])] or np.bincount(lab.ravel())[1:].argmax() + 1
    teebox = gm & (lab != green_id)
    # bunkers: compact yellow blobs (paths and digits are thin and get dropped)
    raw = ndi.binary_opening((cl == idx['bunker']) | (cl == idx['path']), iterations=1)
    lab2, n2 = ndi.label(raw); bunk = np.zeros_like(raw)
    for i, sl in enumerate(ndi.find_objects(lab2), 1):
        m = lab2[sl] == i; h2, w2 = m.shape
        gch = a[sl][..., 1][m].mean()
        if min(h2, w2) >= 6 and m.sum() / (h2 * w2) > .3 and max(h2, w2) / min(h2, w2) < 6 and m.sum() > 40 and ndi.distance_transform_edt(np.pad(m, 1)).max() >= 4.2: bunk[sl] |= m
    # drop the tee markers themselves
    for c in cands[:6]:
        y, x = int(c['cy']), int(c['cx']); bunk[max(0, y - 10):y + 11, max(0, x - 10):x + 11] = False
    light = ndi.binary_opening(cl == idx['water'], iterations=1)
    # ditch outlines (dark blue) count as water only right next to light water (blue digits are text)
    blue = (np.abs(a - np.array([16, 128, 200])).sum(axis=2) < 90)
    water = light | (blue & ndi.binary_dilation(light, iterations=4))
    water = ndi.binary_closing(water, iterations=1)
    tree = cl == idx['tree']
    for nm in ['fair', 'semi', 'green', 'fringe']:
        mk = ndi.binary_opening(cl == idx[nm], iterations=2)
        cl[(cl == idx[nm]) & ~mk] = -1
    # OB posts: small white dots with a grey outline
    grey = (np.abs(a[..., 0] - a[..., 1]) < 12) & (np.abs(a[..., 1] - a[..., 2]) < 12) & (a[..., 0] > 120) & (a[..., 0] < 215)
    obd = []
    wm = a.sum(axis=2) > 690
    labw, nw = ndi.label(wm)
    for i, sl in enumerate(ndi.find_objects(labw), 1):
        m = labw[sl] == i; h2, w2 = m.shape
        if not (4 <= h2 <= 10 and 4 <= w2 <= 10 and abs(h2 - w2) <= 2 and 10 <= m.sum() <= 80 and m.sum() / (h2 * w2) > .55): continue
        y0s, x0s = sl[0].start, sl[1].start
        big = np.zeros((h2 + 12, w2 + 12), bool); big[6:6 + h2, 6:6 + w2] = m
        r1 = ndi.binary_dilation(big, iterations=2) & ~big
        r2 = ndi.binary_dilation(big, iterations=5) & ~ndi.binary_dilation(big, iterations=3)
        def vals(r):
            ys2, xs2 = np.nonzero(r); ys2 = ys2 + y0s - 6; xs2 = xs2 + x0s - 6
            ok = (ys2 >= 0) & (ys2 < H) & (xs2 >= 0) & (xs2 < W)
            return a[ys2[ok], xs2[ok]].sum(axis=1)
        v1, v2 = vals(r1), vals(r2)
        if len(v1) < 8 or len(v2) < 8: continue
        if (v1 < 330).mean() > .45 and (v2 < 330).mean() < .35: obd.append((x0s + w2 / 2, y0s + h2 / 2))
    obd = [(x, y) for x, y in obd if math.hypot(x - tee['cx'], y - tee['cy']) * 1 > 0]
    # rasterise
    cp = CELL / s
    gw, gh = int(W / cp) + 1, int(H / cp) + 1
    def frac(mask):
        out = np.zeros((gh, gw))
        ys, xs = np.nonzero(mask)
        np.add.at(out, ((ys / cp).astype(int), (xs / cp).astype(int)), 1)
        cnt = np.zeros((gh, gw)); yy, xx = np.mgrid[0:H, 0:W]
        np.add.at(cnt, ((yy / cp).astype(int).ravel(), (xx / cp).astype(int).ravel()), 1)
        return out / np.maximum(cnt, 1)
    F = {k2: frac(m) for k2, m in {
        'water': water, 'bunker': bunk, 'green': gm & ~teebox, 'tee': teebox, 'fringe': cl == idx['fringe'],
        'fair': cl == idx['fair'], 'semi': cl == idx['semi'], 'tree': tree, 'white': cl == idx['white'], 'path': cl == idx['path']}.items()}
    code = np.full((gh, gw), '?', dtype='<U1')
    order = [('water', .2, 'w'), ('bunker', .3, 'b'), ('green', .35, 'g'), ('tee', .35, 't'), ('fringe', .35, 'c'), ('fair', .35, 'f'), ('semi', .3, 's'), ('tree', .3, 'T'), ('path', .3, 'p'), ('white', .5, '.')]
    for name, th, ch in reversed(order):
        code[F[name] >= th] = ch
    for name, th, ch in order:   # priority pass
        m = (F[name] >= th) & (code == '?')
        code[m] = ch
    # stronger priority for water/bunker/green
    for name, th, ch in [('fair', .35, 'f'), ('fringe', .35, 'c'), ('green', .35, 'g'), ('bunker', .3, 'b'), ('water', .2, 'w')]:
        code[F[name] >= th] = ch
    # fill unknown cells from neighbours
    for _ in range(6):
        unk = code == '?'
        if not unk.any(): break
        for (dy, dx) in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            sh = np.roll(np.roll(code, dy, 0), dx, 1)
            m = (code == '?') & (sh != '?')
            code[m] = sh[m]
    code[code == '?'] = '.'
    # fringe ring only around the green; semi + paths + tree ground = rough
    near = ndi.binary_dilation(np.isin(code, list('fscgbtw')), iterations=4)
    final = np.full(code.shape, 'r', dtype='<U1')
    final[code == 'f'] = 'f'; final[code == 'g'] = 'g'; final[code == 'c'] = 'c'; final[code == 'b'] = 'b'; final[code == 'w'] = 'w'; final[code == 't'] = 't'
    final[(code == '.') & ~near] = 'd'
    final[(code == 'T')] = 'r'
    # fringe that is not next to the green is fairway-ish collar -> fairway
    gnear = ndi.binary_dilation(final == 'g', iterations=3)
    final[(final == 'c') & ~gnear] = 'f'
    # drop small isolated specks (leftover digits, labels); keep tee boxes and everything near the course
    labf, nf = ndi.label(final != 'd')
    if nf:
        sizes = np.bincount(labf.ravel())
        tr_, tc_ = int((tee['cy']) / cp), int((tee['cx']) / cp)
        for i in range(1, nf + 1):
            if sizes[i] < 40:
                m = labf == i
                rr, cc = np.nonzero(m)
                if np.hypot(rr - tr_, cc - tc_).min() * CELL > 45: final[m] = 'd'
    # centreline from tee to green following the fairway
    tx, ty = tee['cx'], tee['cy']; gx, gy = gr['cx'], gr['cy']
    ax, ay = (gx - tx) / dpx, (gy - ty) / dpx; nx, ny = -ay, ax
    fairpx = (cl == idx['fair']) | (cl == idx['semi'])
    pts = []
    for t in np.linspace(0, 1, 26):
        px, py = tx + (gx - tx) * t, ty + (gy - ty) * t
        acc = []
        for o in np.arange(-60 / s, 60 / s, 1.0):
            qx, qy = int(px + nx * o), int(py + ny * o)
            if 0 <= qx < W and 0 <= qy < H and fairpx[qy, qx]: acc.append(o)
        o = np.mean(acc) if len(acc) > 4 and .12 < t < .9 else 0
        pts.append((px + nx * o, py + ny * o))
    sm = [pts[0]] + [tuple(np.mean(pts[max(0, i - 2):i + 3], axis=0)) for i in range(1, len(pts) - 1)] + [pts[-1]]
    fw = [[round(wx(x), 1), round(wy(y), 1)] for x, y in sm]
    # trees on a 4 m grid
    trees = []
    tp = 5 / s
    for yy in np.arange(0, H, tp):
        for xx in np.arange(0, W, tp):
            win = tree[int(yy):int(yy + tp), int(xx):int(xx + tp)]
            if win.size and win.mean() > .45:
                tx2, ty2 = wx(xx + tp / 2), wy(yy + tp / 2)
                if min(math.hypot(tx2 - q[0], ty2 - q[1]) for q in fw) < 70: trees.append([int(round(tx2)), int(round(ty2))])
    # OB cells: beyond the line of posts, on the posts' side of the centreline
    obw = [(wx(x), wy(y)) for x, y in obd]
    obw = [(x, y) for x, y in obw if math.hypot(x, y) > 18]
    # keep posts that have neighbours (a line of posts), drop single false hits
    obw = [p for p in obw if sum(1 for q in obw if 0 < math.hypot(p[0] - q[0], p[1] - q[1]) < 16) >= 2]
    fwa = np.array(fw)
    def cl_dist(x, y):
        d = np.hypot(fwa[:, 0] - x, fwa[:, 1] - y); i = int(d.argmin())
        j = min(i + 1, len(fwa) - 1); i0 = max(i - 1, 0)
        dx, dy = fwa[j] - fwa[i0]; l = math.hypot(dx, dy) or 1
        side = np.sign(((x - fwa[i][0]) * dy - (y - fwa[i][1]) * dx) / l)
        return d[i], side
    # world coords of raster cell centres
    ox, oy = wx(0), wy(0)
    if obw:
        ob_info = [(x, y) + cl_dist(x, y) for x, y in obw]
        oba = np.array([[o[0], o[1]] for o in ob_info])
        for r in range(gh):
            for c in range(gw):
                x, y = ox + (c + .5) * CELL, oy - (r + .5) * CELL
                dd = np.hypot(oba[:, 0] - x, oba[:, 1] - y); i = int(dd.argmin())
                if dd[i] > 30: continue
                dc, sd = cl_dist(x, y)
                if sd == ob_info[i][3] and dc > ob_info[i][2] + .5 and final[r, c] not in 'gw': final[r, c] = 'o'
    # run-length encode rows
    rows = []
    for r in range(gh):
        row = final[r]; out = []; i = 0
        while i < gw:
            j = i
            while j < gw and row[j] == row[i]: j += 1
            out.append(row[i] + (str(j - i) if j - i > 1 else '')); i = j
        rows.append(''.join(out))
    green = {'x': round(wx(gx), 1), 'y': round(wy(gy), 1), 'rx': round(gr['w'] * s / 2, 1), 'ry': round(gr['h'] * s / 2, 1)}
    res = {'id': loop + str(k + 1), 'par': PARS[loop][k], 'L': L, 'ox': round(ox, 2), 'oy': round(oy, 2), 'w': gw, 'h': gh, 'rle': '|'.join(rows),
           'fw': fw, 'green': green, 'trees': trees, 'ob': [[round(x, 1), round(y, 1)] for x, y in obw], 'mpp': round(s, 3)}
    # preview image
    COL = {'d': (47, 95, 44), 'r': (63, 127, 57), 'f': (90, 171, 76), 'g': (134, 214, 114), 'c': (105, 187, 89), 'b': (236, 220, 171), 'w': (47, 127, 191), 't': (108, 185, 92), 'o': (30, 50, 30)}
    img = Image.new('RGB', (gw, gh))
    img.putdata([COL[ch] for ch in final.ravel()])
    img = img.resize((gw * 4, gh * 4), Image.NEAREST); dr = ImageDraw.Draw(img)
    for x, y in trees: dr.ellipse([( (x - ox) / CELL * 4 - 4, (oy - y) / CELL * 4 - 4), ((x - ox) / CELL * 4 + 4, (oy - y) / CELL * 4 + 4)], fill=(25, 70, 30))
    for x, y in obw: dr.ellipse([((x - ox) / CELL * 4 - 3, (oy - y) / CELL * 4 - 3), ((x - ox) / CELL * 4 + 3, (oy - y) / CELL * 4 + 3)], fill=(255, 255, 255))
    for x, y in fw: dr.point(((x - ox) / CELL * 4, (oy - y) / CELL * 4), fill=(255, 0, 0))
    dr.ellipse([((0 - ox) / CELL * 4 - 5, (oy - 0) / CELL * 4 - 5), ((0 - ox) / CELL * 4 + 5, (oy - 0) / CELL * 4 + 5)], outline=(255, 255, 0), width=2)
    src = Image.open(f'{D}/h-{page:02d}.png').convert('RGB').crop((x0, y0, x1, y1)).resize((gw * 4, int((y1 - y0) / (x1 - x0) * gw * 4)))
    both = Image.new('RGB', (gw * 8 + 10, max(gh * 4, src.size[1])), 'white'); both.paste(src, (0, 0)); both.paste(img, (gw * 4 + 10, 0))
    both.save(f'{D}/cmp-{loop}{k+1}.png')
    return res

if __name__ == '__main__':
    out = {}
    for loop in 'ABC':
        out[loop] = []
        for k in range(9):
            r = hole(loop, k); out[loop].append(r)
            print(r['id'], 'mpp', r['mpp'], 'grid', r['w'], 'x', r['h'], 'rle', len(r['rle']), 'trees', len(r['trees']), 'ob', len(r['ob']), 'green', r['green'])
    json.dump(out, open(f'{D}/eich.json', 'w'), separators=(',', ':'))
    print('bytes', len(json.dumps(out, separators=(',', ':'))))
