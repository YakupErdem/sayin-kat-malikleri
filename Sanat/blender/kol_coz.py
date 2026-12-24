"""Kol acilarini hesaplar: parmak ucu hedefe gelsin, avuc bedene baksin, on kol ve el yelege/elbiseye girmesin.
Kullanim: bl.sh kol_coz.py ad x y z avuc   (Blender ekseni, karakterin sol kolu; sag kol aynasi)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_form as F
a = sys.argv[sys.argv.index("--") + 1:]; ad = a[0]; HEDEF = np.array([float(v) for v in a[1:4]]); AVUC = np.array([float(v) for v in a[4:7]]) if len(a) > 6 else None; YUZ = "yuz" in a
M = np.array([[-1, 0, 0], [0, 0, 1], [0, -1, 0.]]); U = lambda p: np.asarray(p) @ M.T; SH, EL, WR = U(F.SH), U(F.EL), U(F.WR); HF = F.HF
rng = np.random.default_rng(3)
vk, _ = F.build("kol", .008); ax1 = (F.EL - F.SH) / np.linalg.norm(F.EL - F.SH); ax2 = (F.WR - F.EL) / np.linalg.norm(F.WR - F.EL); bis = (ax1 + ax2) / np.linalg.norm(ax1 + ax2); f = smoothstep(-.042, .042, (vk - F.EL) @ bis); on = vk[f > .85]; on = U(on[rng.choice(len(on), 170, False)])
ve, _ = F.build("el", .006); ve = ve[((ve - F.WR) @ HF)[:, 2] > 0]; el = U(ve[rng.choice(len(ve), 170, False)])
q = (ve - F.WR) @ HF; uc = U(F.WR + HF @ np.array((0, 0, np.percentile(q[:, 2], 99)))); ort = U(F.WR + HF @ np.array((0, 0, .055))); boy = U(HF @ np.array((0, 0, 1.))); ince = U(HF @ np.array((0, 1., 0)))
def eul(e):      # Unity: Ry Rx Rz
    e = np.radians(e); cx, cy, cz = np.cos(e).T; sx, sy, sz = np.sin(e).T; o, i = np.zeros_like(cx), np.ones_like(cx); st = lambda r: np.stack([np.stack(k, -1) for k in r], -2)
    return st([[cy, o, sy], [o, i, o], [-sy, o, cy]]) @ st([[i, o, o], [o, cx, -sx], [o, sx, cx]]) @ st([[cz, -sz, o], [sz, cz, o], [o, o, i]])
def govde(P): return np.minimum(F.vest(P), F.dress(P))
def fk(X):
    D1 = eul(X[:, :3]); E2 = SH + np.einsum('nij,j->ni', D1, EL - SH); D2 = D1 @ eul(X[:, 3:6]); W2 = E2 + np.einsum('nij,j->ni', D2, WR - EL); D3 = D2 @ eul(X[:, 6:9])
    A = E2[:, None] + np.einsum('nij,mj->nmi', D2, on - EL); B = W2[:, None] + np.einsum('nij,mj->nmi', D3, el - WR); return D1, D2, D3, E2, W2, A, B
HU = U(HEDEF)
def bedel(X, ayrinti=False):
    D1, D2, D3, E2, W2, A, B = fk(X); P = np.concatenate([A, B], 1); n, m, _ = P.shape; Pb = (P.reshape(-1, 3) @ M).astype(np.float32); d = govde(Pb).reshape(n, m)
    if YUZ: d = np.minimum(d, np.minimum(F.scarf(Pb), F.head(Pb)).reshape(n, m))
    gir = np.maximum(.004 - d, 0); t = W2 + np.einsum('nij,j->ni', D3, uc - WR); uz = np.linalg.norm(t - HU, axis=1); av = np.einsum('nij,j->ni', D3, ince)
    yon = 0
    if AVUC is not None: yon = 1 - av @ U(AVUC / np.linalg.norm(AVUC))
    ax = (WR - EL) / np.linalg.norm(WR - EL); an = np.einsum('nij,j->ni', D2, ax); ust = np.einsum('nij,j->ni', D1, (EL - SH) / np.linalg.norm(EL - SH)); buk = np.degrees(np.arccos(np.clip((an * ust).sum(1), -1, 1)))
    # on kolun kendi ekseninde burulmasi derinin buzulmesine yol acar
    R = np.swapaxes(D1, 1, 2) @ D2; tr = np.degrees(np.arccos(np.clip((np.trace(R, axis1=1, axis2=2) - 1) / 2, -1, 1)))
    c = 900 * uz ** 2 + 60 * gir.mean(1) + 5000 * (gir ** 2).mean(1) + 4 * gir.max(1) + .35 * yon + .3 * np.maximum(buk - 125, 0) / 30 + .4 * (np.maximum(tr - 110, 0) / 40) ** 2 + .25 * (np.linalg.norm(X[:, 6:9], axis=1) / 45) ** 2 + .02 * (np.linalg.norm(X[:, :3], axis=1) / 60) ** 2 + .3 * np.maximum(E2[:, 1] - SH[1] - .0, 0) / .1
    return (c, uz, gir.max(1), (d < 0).mean(1), yon, buk, tr) if ayrinti else c
iyi = None
for tk in range(3):
    mu = np.array([-30, 20, 10, -40, 40, 0, 0, 0, 0.]) + rng.normal(0, 25, 9) * np.array([1] * 6 + [.3] * 3); S_ = np.diag(np.array([35.] * 6 + [18.] * 3) ** 2)
    for it in range(70):
        X = rng.multivariate_normal(mu, S_, 72); X[:, 6:9] = np.clip(X[:, 6:9], -50, 50); c = bedel(X); o = np.argsort(c)[:18]; w = np.log(19) - np.log(np.arange(1, 19)); w /= w.sum(); y = X[o]; mu2 = w @ y; Y = y - mu; S_ = .6 * S_ + .4 * (w[:, None] * Y).T @ Y + np.eye(9) * .05; mu = mu2
        if iyi is None or c[o[0]] < iyi[0]: iyi = (c[o[0]], X[o[0]].copy())
c, uz, g, pay, yon, buk, tr = [np.asarray(v).reshape(-1)[0] for v in bedel(iyi[1][None], True)]; e = [int(round(v)) for v in iyi[1]]
print(f"SONUC {ad} kol {e[:3]} onkol {e[3:6]} el {e[6:9]} | uc hata mm {uz*1000:.0f} giris mm {g*1000-4:.1f} icerde %{pay*100:.0f} avuc {yon:.2f} dirsek {buk:.0f} donme {tr:.0f}")
