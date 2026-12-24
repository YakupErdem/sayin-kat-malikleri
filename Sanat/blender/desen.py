"""Elle cizilmis gibi tekrarli kumas desenleri (numpy)."""
from kit import *
R = np.random.RandomState(19)

def canvas(n, c): a = np.empty((n, n, 3), np.float32); a[:] = c; return a
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def blob(a, cx, cy, rx, ry, ang, color, soft=1.2, shade=.0, wob=.06, seed=0, n=None):
    """kenari hafif titrek, dondurulmus elips; sariyla tekrar eder"""
    n = a.shape[0]; m = int(max(rx, ry) * 1.35 + 4)
    xs = np.arange(int(cx) - m, int(cx) + m); ys = np.arange(int(cy) - m, int(cy) + m)
    X, Y = np.meshgrid(xs - cx, ys - cy); c, s = math.cos(ang), math.sin(ang)
    u, v = (X * c + Y * s) / rx, (-X * s + Y * c) / ry
    th = np.arctan2(v, u); r = np.sqrt(u * u + v * v) * (1 + wob * np.sin(th * 3 + seed) + wob * .6 * np.sin(th * 5 + seed * 2.3))
    al = np.clip((1 - r) * min(rx, ry) / soft + .5, 0, 1)[..., None]
    colr = color * (1 + shade * (u * .6 + .1))[..., None] if shade else color
    ix = np.ix_(ys % n, xs % n); a[ix] = a[ix] * (1 - al) + np.clip(colr, 0, 1) * al

def rose(a, x, y, s, base, seed):
    r = np.random.RandomState(seed)
    for k in range(7):
        t = k / 7 * 2 * np.pi + r.rand() * .3
        blob(a, x + math.cos(t) * s * .52, y + math.sin(t) * s * .52, s * .52, s * .42, t, base * (.80 + .16 * r.rand()), shade=.25, seed=seed + k)
    for k in range(5):
        t = k / 5 * 2 * np.pi + .5
        blob(a, x + math.cos(t) * s * .24, y + math.sin(t) * s * .24, s * .36, s * .27, t, np.clip(base * (1.05 + .1 * r.rand()) + .05, 0, 1), shade=.2, seed=seed + k * 3)
    blob(a, x, y, s * .22, s * .18, .4, base * .62, seed=seed)
    blob(a, x + s * .03, y - s * .03, s * .10, s * .08, .9, np.clip(base * 1.25 + .08, 0, 1), seed=seed)

def leaf(a, x, y, l, t, c):
    blob(a, x + math.cos(t) * l * .5, y + math.sin(t) * l * .5, l * .55, l * .21, t, c, shade=.3, wob=.03)
    blob(a, x + math.cos(t) * l * .5, y + math.sin(t) * l * .5, l * .44, l * .025, t, c * 1.35, wob=0)

def daisy(a, x, y, s, c, core):
    p = R.rand() * 6
    for k in range(8):
        t = p + k / 8 * 2 * np.pi; blob(a, x + math.cos(t) * s * .58, y + math.sin(t) * s * .58, s * .42, s * .20, t, c * (.92 + .08 * R.rand()), shade=.08)
    blob(a, x, y, s * .26, s * .26, 0, core, shade=-.2)

def scatter(n, cnt, mind):
    pts = []
    for _ in range(20000):
        p = R.rand(2) * n
        if all(np.hypot(*(np.minimum(abs(p - q), n - abs(p - q)))) > mind for q in pts): pts.append(p)
        if len(pts) >= cnt: break
    return pts

def basma(n=1536):
    a = canvas(n, rgb("2F4862")); k = n / 1536
    for p in scatter(n, 420, 46 * k): blob(a, *p, 5.5 * k, 5.5 * k, 0, rgb("8FA3AE"), wob=.1)
    big = scatter(n, 13, 335 * k)
    for i, (x, y) in enumerate(big):
        c = [rgb("D4606A"), rgb("E08C7A"), rgb("C94B58")][i % 3]; s = (104 + 22 * R.rand()) * k; t0 = R.rand() * 6
        for j in range(5): t = t0 + j * 1.26 + R.rand() * .3; leaf(a, x + math.cos(t) * s * .75, y + math.sin(t) * s * .75, s * .95, t, [rgb("5F8458"), rgb("7C9A5C"), rgb("4C7058")][j % 3])
        rose(a, x, y, s, c, i * 7 + 3)
        for j in range(3):
            t = t0 + .6 + j * 2.1; daisy(a, x + math.cos(t) * s * 1.72, y + math.sin(t) * s * 1.72, 34 * k, rgb("F0E2C2"), rgb("E0A23C"))
    return np.clip(a, 0, 1)

def yemeni_print(n=1024):
    a = canvas(n, rgb("F1E7D2")); k = n / 1024
    for i, (x, y) in enumerate(scatter(n, 26, 165 * k)):
        c = [rgb("C8545C"), rgb("4E7E9A"), rgb("D99A3A")][i % 3]; t = R.rand() * 6
        for j in range(2): leaf(a, x, y, 48 * k, t + j * 2.4, rgb("7F9B6B"))
        for j in range(5): tt = t + j * 1.257; blob(a, x + math.cos(tt) * 14 * k, y + math.sin(tt) * 14 * k, 11 * k, 8.5 * k, tt, c)
        blob(a, x, y, 6 * k, 6 * k, 0, rgb("F3D27A"))
    return a

# --- orgu: her ilmek bir V; renk ilmek bazinda (gercek orgu motifi mantigi)
def knit(cols, rows, px=20, motif=None):
    """motif(c, r) -> renk. doner: renk (sRGB), yukseklik"""
    W, H = cols * px, rows * px
    X, Y = np.meshgrid((np.arange(W) + .5) / px, (np.arange(H) + .5) / px)
    hgt = np.zeros((H, W), np.float32); out = np.zeros((H, W, 3), np.float32)
    cm = np.array([[motif(c, r) for c in range(cols)] for r in range(rows)], np.float32)
    cm *= (1 + (np.random.RandomState(3).rand(rows, cols, 1) - .5) * .13)
    for side in (-1, 1):
        for dr in (-1, 0, 1):
            cx = np.floor(X); fx = X - cx - .5
            row = np.floor(Y) + dr; fy = Y - row - .5
            u = fx * side; ax = .245 + .20 * (-fy)          # V bacagi ekseni
            d = np.abs(u - ax) / .235; l = np.abs(fy) / .92
            h = np.sqrt(np.clip(1 - d ** 2 - l ** 4, 0, 1)) * (1 - .18 * fy)
            ply = .10 * np.sin((fy * 3.2 + (u - ax) * 2.6) * 2 * np.pi)
            h = np.where(h > 0, h + ply * h, 0)
            ok = h > hgt; hgt = np.where(ok, h, hgt)
            c = cm[(row.astype(int)) % rows, cx.astype(int) % cols]
            out[ok] = c[ok]
    sh = (.42 + .66 * np.clip(hgt, 0, 1))[..., None]
    return np.clip(out * sh, 0, 1), np.clip(hgt, 0, 1.1) / 1.1

def vest_motif(cols, rows):
    B, C, M, G, D = rgb("A8383F"), rgb("EEDDB8"), rgb("DE9F3C"), rgb("4F7F76"), rgb("6E2230")
    def f(c, r):                    # r=0 ust
        k = rows - 1 - r            # etekten yukari
        if k < 4: return D
        if k in (5, 18): return C
        if k in (6, 17): return M if (c // 1) % 2 else B
        if 7 <= k <= 16:            # koc boynuzu / baklava bandi
            y = k - 11.5; x = (c % 14) - 6.5; d = abs(x) + abs(y) * 1.15
            if d < 1.8: return M
            if d < 3.4: return D
            if d < 5.4: return C
            return G
        if k in (22,) and c % 6 == 0: return C
        if k > 22 and (k - 25) % 8 == 0 and (c + (4 if ((k - 25) // 8) % 2 else 0)) % 8 == 0: return C
        return B
    return f

# ---------------------------------------------------------------- yeni komsularin kumaslari
def leopar(n=1024):
    a = canvas(n, rgb("D9A05C")); k = n / 1024
    for p in scatter(n, 900, 24 * k): blob(a, *p, 13 * k, 9 * k, R.rand() * 6, rgb("CE9350"), wob=.1)
    for i, (x, y) in enumerate(scatter(n, 118, 78 * k)):
        s = (27 + 11 * R.rand()) * k; t0 = R.rand() * 6; blob(a, x, y, s * .82, s * .66, t0, rgb("B06E35"), wob=.12, seed=i)
        m = 3 + R.randint(3)
        for j in range(m): t = t0 + j * 6.283 / m + R.rand() * .35; blob(a, x + math.cos(t) * s * .86, y + math.sin(t) * s * .72, s * (.42 + .22 * R.rand()), s * .25, t + 1.57, rgb("2E1B14"), wob=.14, seed=i + j)
    return np.clip(a, 0, 1)
def pijama(n=512):
    a = canvas(n, rgb("EFE6D2")); X = np.arange(n) % 128
    for lo, hi, c in ((0, 30, "7FA0B8"), (4, 26, "8FB0C6"), (60, 68, "B4545A"), (92, 97, "7FA0B8")): a[:, (X >= lo) & (X < hi)] = rgb(c)
    return a * (1 + (R.rand(n, 1, 1) - .5) * .06)
def ekose(n=768):
    X, Y = np.meshgrid(np.arange(n), np.arange(n)); T = np.array([rgb("A9433A"), rgb("2B3440"), rgb("E8D8B4"), rgb("D69A3C")])
    def serit(v): v = v % 192; return np.select([v < 70, v < 88, v < 118, v < 136, (v > 160) & (v < 166)], [0, 1, 0, 1, 2], 0)
    u, w = serit(X), serit(Y); tw = ((X + Y) // 3) % 2 == 0; a = np.where(tw[..., None], T[u], T[w]); return np.clip(a * (.94 + .12 * (((X + Y) // 3) % 2))[..., None], 0, 1).astype(np.float32)
def hawaii(n=1536):
    a = canvas(n, rgb("1F7A7E")); k = n / 1536
    for i, (x, y) in enumerate(scatter(n, 22, 250 * k)):
        t0 = R.rand() * 6; l = 210 * k
        for j in range(9): t = t0 + (j - 4) * .34; leaf(a, x, y, l * (1 - .05 * abs(j - 4)), t, [rgb("2F9A72"), rgb("56B274")][j % 2])
    for i, (x, y) in enumerate(scatter(n, 17, 300 * k)):
        c = [rgb("E9573F"), rgb("F2A33C"), rgb("F6E3C4")][i % 3]; t0 = R.rand() * 6; s = 92 * k
        for j in range(5): t = t0 + j * 1.2566; blob(a, x + math.cos(t) * s * .72, y + math.sin(t) * s * .72, s * .70, s * .50, t, c * (.88 + .16 * R.rand()), shade=-.22, seed=i * 5 + j, wob=.07)
        for j in range(5): t = t0 + j * 1.2566; blob(a, x + math.cos(t) * s * .45, y + math.sin(t) * s * .45, s * .34, s * .07, t, c * .62, wob=0)
        blob(a, x, y, s * .17, s * .17, 0, rgb("8E2A2A")); t = t0 + .6; blob(a, x + math.cos(t) * s * .4, y + math.sin(t) * s * .4, s * .42, s * .055, t, rgb("F7D774"), wob=0); blob(a, x + math.cos(t) * s * .82, y + math.sin(t) * s * .82, s * .10, s * .10, 0, rgb("F7D774"))
    return np.clip(a, 0, 1)
def kot(n=512):
    X, Y = np.meshgrid(np.arange(n), np.arange(n)); tw = ((X + Y) % 8) < 3; a = np.where(tw[..., None], rgb("6E8CA6"), rgb("3B5874")); return np.clip(a * (1 + (R.rand(1, n, 1) - .5) * .22) * (1 + (R.rand(n, 1, 1) - .5) * .12), 0, 1).astype(np.float32)
def saat_kulesi(): pass
YENI = dict(leopar=leopar, pijama=pijama, ekose=ekose, hawaii=hawaii, kot=kot)
if __name__ == "__main__" and "yeni" in sys.argv:
    for k, f in YENI.items(): np_image(k, f(), f"{TEX}/{k}.png")
    import itertools; A = [YENI[k]()[:512, :512] for k in YENI]; np_image("d", np.hstack(A), f"{PREV}/desen_yeni.png")
