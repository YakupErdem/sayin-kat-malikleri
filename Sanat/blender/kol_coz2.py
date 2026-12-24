"""Her komsu icin temasli kol pozlari. Gercek rig'in govde+kafa agindan mesafe alani cikarir; parmak ucu hedefe degsin, kol hicbir yere girmesin.
Kullanim: blender -b <ad>_rig.blend --python kol_coz2.py   -> $COZ/<ad>.txt"""
import bpy, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ad = os.path.basename(bpy.data.filepath).split("_")[0]; Ad = ad.capitalize(); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); B = {b.name: np.array(arm.matrix_world @ b.head_local) for b in arm.data.bones}
for pb in arm.pose.bones: pb.matrix_basis.identity()
KOL = ("kol_", "onkol_", "el_", "parmak_", "isaret_", "bas_")
V, F, on, el = [], [], [], []
for n in (f"{Ad}_Govde", f"{Ad}_Kafa", f"{Ad}_Susler"):
    o = bpy.data.objects.get(n)
    if not o: continue
    me = o.data; gn = [g.name for g in o.vertex_groups]; P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); w = np.zeros((len(P), len(gn)))
    for v in me.vertices:
        for g in v.groups: w[v.index, g.group] = g.weight
    kol = [i for i, g in enumerate(gn) if g.startswith(KOL)]; a = w[:, kol].sum(1) if kol else np.zeros(len(P))
    e = w[:, [i for i, g in enumerate(gn) if g in ("el_L", "parmak_L", "isaret_L", "bas_L")]].sum(1); k = w[:, [i for i, g in enumerate(gn) if g == "onkol_L"]].sum(1); el.append(P[e > .9]); on.append(P[k > .85])
    t = len(V); V += [tuple(p) for p in P]; F += [tuple(t + i for i in f.vertices) for f in me.polygons if max(a[i] for i in f.vertices) < .25]
T = BVHTree.FromPolygons(V, F); on = np.concatenate(on); el = np.concatenate(el); rng = np.random.default_rng(3); H = .008; lo = np.array((-.36, -.42, B["kalca"][2] - .12)); hi = np.array((.36, .20, B["goz_L"][2] + .28)); N = np.ceil((hi - lo) / H).astype(int); G = np.empty(N, np.float32)
for i in range(N[0]):
    for j in range(N[1]):
        for k in range(N[2]):
            p = Vector(lo + H * np.array((i, j, k))); c, n, _, d = T.find_nearest(p); G[i, j, k] = d if (p - c).dot(n) > 0 else -d
def sdf(P):
    q = (P - lo) / H; q = np.clip(q, 0, N - 1.001); i = q.astype(int); f = q - i; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + G[i[..., 0] + a, i[..., 1] + b, i[..., 2] + c] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
M = np.array([[-1, 0, 0], [0, 0, 1], [0, -1, 0.]]); U = lambda p: np.asarray(p, float) @ M.T
SH, EL, WR = U(B["kol_L"]), U(B["onkol_L"]), U(B["el_L"]); b_ = B["parmak_L"] - B["el_L"]; b_ /= np.linalg.norm(b_); th = B["bas_L"] - B["el_L"]; avc = np.cross(b_, th); avc /= np.linalg.norm(avc); boy, avuc = U(b_), U(avc)
q = (el - B["el_L"]) @ b_; uc = U(B["el_L"] + b_ * np.percentile(q, 98)); on = U(on[rng.choice(len(on), min(170, len(on)), False)]); es = U(el[rng.choice(len(el), min(170, len(el)), False)])
def eul(e):
    e = np.radians(e); cx, cy, cz = np.cos(e).T; sx, sy, sz = np.sin(e).T; o, i = np.zeros_like(cx), np.ones_like(cx); st = lambda r: np.stack([np.stack(k, -1) for k in r], -2)
    return st([[cy, o, sy], [o, i, o], [-sy, o, cy]]) @ st([[i, o, o], [o, cx, -sx], [o, sx, cx]]) @ st([[cz, -sz, o], [sz, cz, o], [o, o, i]])
def fk(X):
    D1 = eul(X[:, :3]); E2 = SH + np.einsum('nij,j->ni', D1, EL - SH); D2 = D1 @ eul(X[:, 3:6]); W2 = E2 + np.einsum('nij,j->ni', D2, WR - EL); D3 = D2 @ eul(X[:, 6:9]); return D1, D2, D3, E2, W2, E2[:, None] + np.einsum('nij,mj->nmi', D2, on - EL), W2[:, None] + np.einsum('nij,mj->nmi', D3, es - WR)
if ad == "nurten": print("AVUC isareti", M.T @ (fk(np.array([[-20, 77, -49, -18, -3, 54, -5, 4, 20.]]))[2][0] @ avuc)); raise SystemExit
def coz(H_, AV=None, BO=None, dw=0):
    HU = U(H_); A_ = None if AV is None else U(np.array(AV, float) / np.linalg.norm(AV)); BO_ = None if BO is None else U(np.array(BO, float) / np.linalg.norm(BO))
    def bedel(X, ay=False):
        D1, D2, D3, E2, W2, A, C = fk(X); P = np.concatenate([A, C], 1); d = sdf(P @ M); gir = np.maximum(.004 - d, 0); t = W2 + np.einsum('nij,j->ni', D3, uc - WR); uz = np.linalg.norm(t - HU, axis=1); yon = 0
        if A_ is not None: yon = yon + 1 - np.einsum('nij,j->ni', D3, avuc) @ A_
        if BO_ is not None: yon = yon + 1 - np.einsum('nij,j->ni', D3, boy) @ BO_
        buk = np.degrees(np.arccos(np.clip((np.einsum('nij,j->ni', D2, (WR - EL) / np.linalg.norm(WR - EL)) * np.einsum('nij,j->ni', D1, (EL - SH) / np.linalg.norm(EL - SH))).sum(1), -1, 1))); R = np.swapaxes(D1, 1, 2) @ D2; tr = np.degrees(np.arccos(np.clip((np.trace(R, axis1=1, axis2=2) - 1) / 2, -1, 1)))
        c = 900 * uz ** 2 + 60 * gir.mean(1) + 5000 * (gir ** 2).mean(1) + 4 * gir.max(1) + .35 * yon + .3 * np.maximum(buk - 125, 0) / 30 + .4 * (np.maximum(tr - 110, 0) / 40) ** 2 + .25 * (np.linalg.norm(X[:, 6:9], axis=1) / 45) ** 2 + .02 * (np.linalg.norm(X[:, :3], axis=1) / 60) ** 2 + .3 * np.maximum(E2[:, 1] - SH[1] - dw, 0) / .1
        return (uz, gir.max(1), yon, buk) if ay else c
    iyi = None
    for tk in range(4):
        mu = np.array([-30, 20, 10, -40, 40, 0, 0, 0, 0.]) + rng.normal(0, 25, 9) * np.array([1] * 6 + [.3] * 3); S = np.diag(np.array([35.] * 6 + [18.] * 3) ** 2)
        for it in range(70):
            X = rng.multivariate_normal(mu, S, 72); X[:, 6:9] = np.clip(X[:, 6:9], -50, 50); c = bedel(X); o = np.argsort(c)[:18]; w = np.log(19) - np.log(np.arange(1, 19)); w /= w.sum(); Y = X[o] - mu; mu = w @ X[o]; S = .6 * S + .4 * (w[:, None] * Y).T @ Y + np.eye(9) * .05
            if iyi is None or c[o[0]] < iyi[0]: iyi = (c[o[0]], X[o[0]].copy())
    return iyi[1], [float(np.asarray(v).reshape(-1)[0]) for v in bedel(iyi[1][None], True)]
def isin(o, d): h = T.ray_cast(Vector(o), Vector(d)); return np.array(h[0]) if h[0] else np.array(o)
z0, z1 = B["kalca"][2], B["kafa"][2]; Z = lambda t: z0 + (z1 - z0) * t; ez = B["goz_L"][2]
on_ = lambda x, z, pay=.012: isin((x, -1, z), (0, 1, 0)) + (0, -pay, 0); yan_ = lambda y, z: isin((1, y, z), (-1, 0, 0)) + (.006, 0, 0)
cene = on_(.02, ez - .125, .010)
H_ = dict(karin=(on_(-.035, Z(.40)), (0, 1, 0), None), kalp=(on_(-.015, Z(.70)), (0, 1, 0), None), cene=(cene, (0, 1, .3), (0, .1, 1), .02), selam=(isin((1, -.075, ez + .075), (-1, 0, 0)) + (.012, -.01, 0), (.2, .6, -.6), (-.75, 0, .65), .05), ahize=(isin((1, -.03, ez + .02), (-1, 0, 0)) + (.035, 0, .02), (-1, 0, 0), (0, -.1, 1), .03), durbun=(np.array((.075, B["goz_L"][1] - .125, ez + .015)), (-1, .2, 0), (-.2, -.2, 1), .03), bel=(yan_(.0, Z(.16)), (-1, 0, 0), (-.2, -.7, -.7)))
with open(os.environ["COZ"] + f"/{ad}.txt", "w") as f:
    for k, v in H_.items(): x, r = coz(*v); f.write(k + " " + " ".join(str(int(round(q))) for q in x) + "\n"); print(f"SONUC {ad} {k} {[int(round(q)) for q in x]} uc {r[0]*1000:.0f}mm giris {r[1]*1000-4:.0f}mm yon {r[2]:.2f} dirsek {r[3]:.0f}", flush=True)
