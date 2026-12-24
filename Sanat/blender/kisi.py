"""Butun komsular icin ortak karakter hatti: form (SDF yontu) -> yuksek model + malzeme -> retopo/UV/bake -> iskelet/FBX.
Her komsu k_<ad>.py icinde bir Kisi tanimidir. Kafa parcalari yerel eksende yazilir (goz z~1.19), DZ kadar yukari tasinir.
Kullanim: bl.sh kisi.py <ad> form|high|agiz|kafa|govde|rig [poz]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_form as F, nurten_high as H
import importlib
SIZE = 2048
mir = F.mir

# ------------------------------------------------------------------ ortak yontu parcalari
def yerel(P, ogeler, k=.0, dis=.05):
    """cok sayida kucuk parca: her biri yalniz kendi kutusunda hesaplanir. oge = (merkez, yaricap, fn)"""
    d = np.full(P.shape[:-1], dis, np.float32); A, B = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    for c, r, fn in ogeler:
        c = np.asarray(c, np.float32)
        if np.any(c + r < A) or np.any(c - r > B): continue
        m = np.all(np.abs(P - c) < r, axis=-1)
        if not m.any(): continue
        e = fn(P[m]); d[m] = np.minimum(d[m], e) if k == 0 else smin(d[m], e, k)
    return d

def tel(pts, rr, k=0.0):
    """tek tel/bukle: yerel() ogesi"""
    pts = np.asarray(pts, float); c = (pts.min(0) + pts.max(0)) / 2; r = float(np.max(pts.max(0) - pts.min(0)) / 2 + np.max(rr) + .012); return c, r, (lambda P, a=pts, b=rr: tube(P, a, b, k))

def kulak(M, c, s=1.0, don=18):
    """kulak: kepce, kivrim, meme. M aynali koordinat"""
    q = (M - V(*c)) @ rot(6, 0, don) / s
    d = ellipsoid(q, (.010, .004, .0), (.013, .030, .043)); d = smin(d, ellipsoid(q, (.007, -.006, -.040), (.010, .014, .015)), .012)
    d = ssub(d, ellipsoid(q, (.022, .0, .002), (.011, .017, .025)), .008)
    h = curve_pts([(.014, -.024, .010), (.019, -.018, .036), (.020, .008, .043), (.020, .029, .024), (.018, .028, -.006), (.015, .012, -.032)], 18); d = smin(d, tube(q, h, np.linspace(.0052, .0060, len(h))), .006)
    a = curve_pts([(.019, .010, .024), (.020, .014, .004), (.017, .004, -.020)], 8); return smin(d, tube(q, a, np.full(len(a), .0040)), .006) * s

def el_cercevesi(EL, WR):
    z = Vector(WR - EL).normalized(); x = Vector((0, -1, 0)); y = z.cross(x).normalized(); x = y.cross(z).normalized(); return np.array(Matrix((x, y, z)).transposed(), dtype=np.float32)

def el(P, K, tirnak=0.0):
    q = ((P - V(*K.WR)) @ K.HF) / K.els
    d = box(q, (0, 0, .045), (.040 * K.ele, .019 * K.ele, .040), .018); d = smin(d, cone(q, (0, 0, -.075), (0, 0, .010), .037 * K.ele, .030 * K.ele), .03)
    for i, (a, b, c, r) in enumerate(F.FING):
        r = r * K.ele; f = smin(cone(q, a, b, r, r * .97), cone(q, b, c, r * .97, r * .86), .006); d = smin(d, f, .012 if i < 4 else .020)
        if tirnak: e = np.array(c); dr = (np.array(c) - np.array(b)); dr /= np.linalg.norm(dr); d = smin(d, ellipsoid(q, tuple(e + dr * (.006 + tirnak * .5) + np.array((0, -.004, 0))), (.0072, .0040, .008 + tirnak)), .002)
    for a, b, c, r in F.FING[:4]: d = ssub(d, cone(q, (a[0] - .008, -.016, b[2] - .006), (a[0] + .008, -.016, b[2] - .006), .0022, .0022), .005)
    return d * K.els

def yen(P, K, r=(.066, .060, .052), kivrim=.0065, bitis=.22, manset=.049, cu=None, ek=None):
    """uzun kollu yen; dirsekte kirisik, ucta manset"""
    SH, EL, WR = K.SH, K.EL, K.WR; s = np.linalg.norm(WR - EL) / .163; e = WR + (EL - WR) * bitis; u = tube(P, [SH, EL, e], r, .03); ax = (WR - SH) / np.linalg.norm(WR - SH); t = (P - V(*SH)) @ V(*ax); L = float(np.dot(WR - SH, ax)); m = float(np.dot(EL - SH, ax))
    near = np.exp(-((t - m) / .060) ** 2); u = u - kivrim * near * np.sin(t * 175 / s + 5 * vnoise(P, 8, 4)) - kivrim * .75 * vnoise(P, 14, 6) - kivrim * .5 * np.exp(-((t - L * .72) / .05) ** 2) * np.sin(t * 150 + 4 * vnoise(P, 7, 9))
    if ek is not None: u = ek(P, u, t)
    if manset:
        R = np.array(Vector(WR - EL).to_track_quat('Z', 'Y').to_matrix(), dtype=np.float32); q = (P - V(*e)) @ R; w, h = cu or (.0085, .008); u = smin(u, np.sqrt((np.linalg.norm(q[..., :2], axis=-1) - manset) ** 2 + (np.abs(q[..., 2]) - h).clip(0) ** 2) - w, .010)
    return u

# ------------------------------------------------------------------ kisi tanimi
class Kisi:
    def __init__(s, ad, DZ, SH, EL, WR, **kw):
        s.ad, s.DZ = ad, DZ; s.SH, s.EL, s.WR = [np.array(v, float) for v in (SH, EL, WR)]; s.HF = el_cercevesi(s.EL, s.WR); s.els = 1.0; s.ele = 1.0
        s.EYE_C, s.EYE_R, s.IRIS = (.066, -.130, 1.190), .0430, ("6E4522", "B98240"); s.kapak_boya = "D08B6E"; s.kapak_egim = -14; s.kirpik = 0
        s.MC = 1.052; s.dudak = "BE5B55"; s.dk = 1.0; s.ag = 1.0; s.altin_dis = False; s.goz_don = 5
        s.kemik = dict(kalca=.42, govde=.56, gogus=.74, kafa=.92 + DZ, etek=.50, bacak=(.09, .012, .32), ayak=(.09, .012, .09)); s.govde_z = (.50, .62, .64, .80); s.ucu = None; s.kas_yer = (.066, -.170, 1.252)
        s.head = None; s.P = {}; s.sira = []; s.susler = lambda K: []; s.ten_boya = None; s.ek_mat = {}
        for k, v in kw.items(): setattr(s, k, v)
    def parca(s, ad, fn, lo, hi, h, takim, yuz, mat, boya=None, kafa=False, ayna=False, gizli=None, uv="smart", w="kafa", uvk=1.0, ao=True, ext=.006, dikis=None, tam=False):
        if kafa: g = fn; fn = lambda P, g=g: g(P - V(0, 0, s.DZ)); lo, hi = (lo[0], lo[1], lo[2] + s.DZ), (hi[0], hi[1], hi[2] + s.DZ)
        s.P[ad] = dict(fn=fn, lo=lo, hi=hi, h=h, takim=takim, yuz=yuz, mat=mat, boya=boya, kafa=kafa, ayna=ayna, gizli=gizli, uv=uv, w=w, uvk=uvk, ao=ao, ext=ext, dikis=dikis, tam=tam); s.sira.append(ad)
    def build(s, ad, h=None): p = s.P[ad]; return mesh_sdf(p["fn"], p["lo"], p["hi"], h or p["h"])
    # --- standart parcalar
    def yuz_parcalari(s, kas, kas_mat, h=.0014):
        s.parca("kas", kas, (.0, -.235, 1.205), (.150, -.10, 1.31), h, "kafa", 460, kas_mat, kafa=True, ayna=True, w="kas", uvk=1.3, ao=False, ext=.004)
        s.P["kapak"] = dict(fn=lambda P: s.lid(P), lo=(-.056, -.056, -.008), hi=(.056, .060, .058), h=.0016, takim="kafa", yuz=1100, mat=lambda: H.clay("m_kapak", .55, .15, False, col(s.kapak_boya)), boya=None, kafa=False, ayna=True, gizli=None, uv="kapak", w="kapak", uvk=1.35, ao=False, ext=.004, dikis=None); s.sira.append("kapak")
    def lid(s, P):
        R = s.EYE_R; d = np.abs(np.linalg.norm(P, axis=-1) - (R + .0034)) - .0026; d = smax(d, -P[..., 2], .0025); d = smin(d, np.sqrt((np.linalg.norm(P[..., :2], axis=-1) - (R + .0040)) ** 2 + P[..., 2] ** 2) - .0040, .003)
        if s.kirpik:
            for a in np.radians((-52, -34, -16, 2, 20, 38, 54)): u = np.array((math.sin(a), -math.cos(a), 0)); d = smin(d, cone(P, tuple(u * (R + .004)), tuple(u * (R + .004 + s.kirpik) + np.array((0, 0, s.kirpik * .55))), .0026, .0009), .002)
        return d
    # --- agiz
    def surf_y(s, x, z):
        lo, hi = np.full(x.shape, -.31, np.float32), np.full(x.shape, -.02, np.float32)
        for _ in range(18): m = (lo + hi) / 2; d = s.head(np.stack([x, m, z], -1), False); hi = np.where(d < 0, m, hi); lo = np.where(d < 0, lo, m)
        return (lo + hi) / 2
    def agiz_tanim(s, n): w, up, dn, lip, te, to = F.MOUTHS[n]; g = s.ag; return w * g, (lambda t: up(t) * g), (None if dn is None else (lambda t: dn(t) * g)), lip * s.dk, te, to
    def mouth_high(s, name, mat, h=.0011):
        w, up, dn, lip, teeth, tongue = s.agiz_tanim(name); lo, hi = (-w - .014, -.245, s.MC - .056), (w + .014, -.135, s.MC + .036)
        def fn(P):
            x, y, z = P[..., 0], P[..., 1], P[..., 2] - s.MC; ys = s.surf_y(x[:, 0, :].ravel(), P[..., 2][:, 0, :].ravel()).reshape(x[:, 0, :].shape)[:, None, :]; t = np.linspace(-1, 1, 25); line = lambda f: np.stack([t * w, np.zeros_like(t), f(t)], 1); q = np.stack([x, (y - ys) * .9, z], -1); rad = lip * (.55 + .55 * (1 - t ** 2) ** .5); lu = tube(q + V(0, .0015, 0), line(up), rad)
            if dn is None: return smin(lu, tube(q + V(0, .0015, .0075), line(lambda t: up(t) * .9 - .0005), rad * .95), .0012)
            l2 = tube(q + V(0, .0025, 0), line(dn), rad * 1.12); tt = np.clip(x / w, -1, 1); in2 = np.maximum(np.maximum(z - up(tt), dn(tt) - z), np.abs(x) - w) * .8; d = np.minimum(smin(lu, l2, .002), smax(in2 - .001, np.abs(y - ys + .0005) - .0022, .002))
            if teeth: gap = .0016 * (np.cos(x * 2 * np.pi / .0135) > .93); d = np.minimum(d, smax(smax(in2, (up(tt) - .0115) - z, .002), np.abs(y - ys + .0022) - .0030 + gap, .0022))
            if tongue: d = np.minimum(d, smax(ellipsoid(np.stack([x, y - ys, z], -1), (0, -.001, dn(np.zeros(1))[0] + .003), (w * .62, .0052, .013)), in2, .002))
            return d
        v, q = mesh_sdf(fn, lo, hi, h); P = v.copy(); ys = s.surf_y(P[:, 0].astype(np.float32), P[:, 2].astype(np.float32)); c = np.tile(col(s.dudak), (len(P), 1))
        if dn is not None:
            x, z = P[:, 0], P[:, 2] - s.MC; t = np.clip(x / w, -1, 1); line = np.linspace(-1, 1, 41); dl = np.min(np.hypot(x[:, None] - line * w, z[:, None] - up(line)), 1); dl = np.minimum(dl, np.min(np.hypot(x[:, None] - line * w, z[:, None] - dn(line)), 1)); ins = (z < up(t)) & (z > dn(t)) & (np.abs(x) < w) & (dl > lip * .82 * (.55 + .55 * np.sqrt(1 - t * t))); c[ins] = col("3A1214")
            if teeth:
                k = ins & (z > up(t) - .0125) & (P[:, 1] < ys - .0012); c[k] = col("F1E4C6")
                if s.altin_dis: c[k & (x > .0135 * .5) & (x < .0135 * 1.5)] = col("E2A93A")
            if tongue: c[ins & (((x / (w * .64)) ** 2 + ((z - dn(np.zeros(1))[0] - .003) / .0135) ** 2) < 1)] = col("CF6A66")
        v[:, 2] += s.DZ; ob = make_obj("agiz_" + name, v, q); set_col(ob, c); ob.data.materials.append(mat); return ob
    # --- goz
    def goz_dokusu(s, n=512):
        from desen import rgb
        X, Y = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, (np.arange(n) + .5) / n * 2 - 1); r = np.hypot(X, Y); th = np.arctan2(Y, X); a = np.empty((n, n, 3), np.float32); a[:] = rgb("F6EEDC"); a = a * (1 - .16 * smoothstep(.55, 1, r))[..., None] + np.array([.05, 0, 0]) * smoothstep(.6, 1, r)[..., None]; R = .47; e = n * .5
        def lay(mask, c): nonlocal a; mask = np.clip(mask, 0, 1)[..., None]; a = a * (1 - mask) + np.asarray(c) * mask
        k = .5 + .5 * np.sin(th * 23 + 3 * np.sin(th * 5)); ir = rgb(s.IRIS[0]) * (1 - k[..., None] * .35) + rgb(s.IRIS[1]) * (k * .55 * smoothstep(.2, .42, r))[..., None]; lay((R - r) * e / 1.5 + .5, ir); lay(((R - r) * e / 1.5 + .5) * smoothstep(.38, .47, r), rgb(s.IRIS[0]) * .42); lay((.255 - r) * e / 1.5 + .5, rgb("140C0A")); lay((.085 - np.hypot(X + .15, Y + .17)) * e / 1.5 + .5, (1, 1, 1)); lay(((.040 - np.hypot(X - .15, Y - .15)) * e / 1.5 + .5) * .7, (1, .95, .85)); return np.clip(a, 0, 1)
    def eye_obj(s, sg):
        R = s.EYE_R; bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=R, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0)); bpy.ops.object.transform_apply(rotation=True); o = bpy.context.object; o.name = "goz_L" if sg > 0 else "goz_R"; o.data.shade_smooth(); uv = o.data.uv_layers[0]; co = get_co(o)
        for l in o.data.loops: p = co[l.vertex_index]; q = (p[0], p[2]) if p[1] < 0 else (.98 * R, 0); uv.data[l.index].uv = (.5 + q[0] * .5 / (R * 1.02), .5 + q[1] * .5 / (R * 1.02))
        nm = "goz_" + s.ad; m = Mat("goz"); t = m.n("ShaderNodeTexImage", image=bpy.data.images.get(nm) or np_image(nm, s.goz_dokusu(), f"{TEX}/{nm}.png")); m.set(t.outputs[0], .09); o.data.materials.append(m.m); o.location = (sg * s.EYE_C[0], s.EYE_C[1], s.EYE_C[2] + s.DZ); o.rotation_euler = (0, 0, math.radians(sg * s.goz_don)); return o
    def eyeC(s): return (s.EYE_C[0], s.EYE_C[1], s.EYE_C[2] + s.DZ)

# ------------------------------------------------------------------ ten boyasi: kizariklik, burun, goz alti
def g(P, c, r): return np.exp(-((np.linalg.norm(P - V(*c), axis=-1) / r) ** 2))
def ten(taban, kizar, lekeler=(), alin=None):
    """lekeler: (simetrik?, merkez, yaricap, guc, renk) yerel kafa ekseninde"""
    def f(P, N, K):
        Q = P - V(0, 0, K.DZ); M = mir(Q); c = np.tile(col(taban), (len(P), 1))
        def to(w, h): nonlocal c; w = np.clip(w, 0, 1)[:, None]; c = c * (1 - w) + col(h) * w
        for sy, m, r, gc, h in lekeler: to(gc * g(M if sy else Q, m, r), h)
        return c
    return f
def el_boyasi(taban, uc, tirnak):
    def f(P, N, K):
        q = ((P - V(*K.WR)) @ K.HF) / K.els; c = np.tile(col(taban), (len(P), 1))
        def to(w, h): nonlocal c; w = np.clip(w, 0, 1)[:, None]; c = c * (1 - w) + col(h) * w
        for a, b, e, r in F.FING: to(.55 * g(q, e, .020), uc); to(.30 * g(q, b, .014), uc)
        for (a, b, e, r) in F.FING:
            dr = np.array(e) - np.array(b); dr /= np.linalg.norm(dr); u = (q - V(*e)) @ V(*dr)
            if K.tirnak: to(.95 * smoothstep(.0085, .0110, u) * (np.linalg.norm(q - V(*e), axis=1) < .05), tirnak)
            else: n = np.array(e) + np.array((0, -.0118, .004)); to(.75 * (g(q, n, .0088) > .55), tirnak)
        return c
    return f

# ------------------------------------------------------------------ sac, kurk, saten malzemesi
def sac_mat(name, c1, c2, olc=(120, 120, 14), kir=.7):
    m = Mat(name); o = m.coord(); mp = m.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = olc; m.l(o, mp.inputs[0]); n = m.noise(1.0, 3, .6, mp.outputs[0]); ge = m.noise(7, 3, .5, o); c = m.mix(m.ramp(n, [(.30, .18), (.70, .88)]), col(c1), col(c2)); c = m.mix(.35, c, m.ramp(ge, [(.3, .80), (.7, 1.10)]), 'MULTIPLY'); a = m.n("ShaderNodeAttribute", attribute_name="Col"); c = m.mix(1, c, a.outputs[0], 'MULTIPLY')
    pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]; c = m.mix(m.ramp(pt, [(.42, .85), (.5, 0)]), c, tuple(np.array(col(c1)) * .28)); c = m.mix(m.ramp(pt, [(.52, 0), (.60, .35)]), c, tuple(np.clip(np.array(col(c2)) * 1.5, 0, 1))); return m.set(c, .52, m.bump(n, kir, .0022))
def kurk_mat(name, c1, c2):
    m = Mat(name); o = m.coord(); n = m.noise(150, 5, .75, o, 1.2); n2 = m.noise(18, 4, .6, o); c = m.mix(m.ramp(n, [(.36, 0), (.64, 1)]), col(c1), col(c2)); c = m.mix(.4, c, m.ramp(n2, [(.3, .72), (.7, 1.12)]), 'MULTIPLY'); a = m.n("ShaderNodeAttribute", attribute_name="Col"); c = m.mix(1, c, a.outputs[0], 'MULTIPLY'); return m.set(c, .96, m.bump(n, .9, .004))
def saten(name, c, attr=True, rough=.34):
    m = Mat(name); o = m.coord(); cc = m.mix(0, col(c), col(c))
    if attr: a = m.n("ShaderNodeAttribute", attribute_name="Col"); cc = m.mix(1, cc, a.outputs[0], 'MULTIPLY')
    n = m.noise(9, 4, .6, o); cc = m.mix(.4, cc, m.ramp(n, [(.3, .72), (.7, 1.14)]), 'MULTIPLY'); pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]; cc = m.mix(m.ramp(pt, [(.42, .6), (.49, 0)]), cc, (.30, .28, .36), 'MULTIPLY'); cc = m.mix(m.ramp(pt, [(.51, 0), (.57, .22)]), cc, (1, .97, .92), 'SCREEN'); w = H.weave(m, o, .0024); return m.set(cc, rough, m.bump(w, .18, .0006, m.bump(m.noise(30, 4, .6, o, .8), .25, .003)))
def deri(name, c, rough=.38):
    m = Mat(name); o = m.coord(); a = m.n("ShaderNodeAttribute", attribute_name="Col"); cc = m.mix(1, tuple(col(c)), a.outputs[0], 'MULTIPLY'); vo = m.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260; m.l(o, vo.inputs["Vector"]); n = m.noise(14, 5, .65, o); cc = m.mix(.45, cc, m.ramp(n, [(.32, .62), (.68, 1.14)]), 'MULTIPLY'); pt = m.n("ShaderNodeNewGeometry").outputs["Pointiness"]; cc = m.mix(m.ramp(pt, [(.52, 0), (.60, .5)]), cc, tuple(np.clip(np.array(col(c)) * 2.1 + .04, 0, 1))); return m.set(cc, m.ramp(n, [(.3, rough + .18), (.7, rough)]), m.bump(vo.outputs["Distance"], .22, .0008))

# ------------------------------------------------------------------ dusuk poligonlu tepe renkli susler
def _ob(ad, vs, fs, cs): o = make_obj(ad, np.array([tuple(v) for v in vs]), fs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); set_col(o, np.array(cs)); return o
def boru(pts, r, renk, S=8, kapali=False, ad="boru"):
    P = [Vector(p) for p in np.asarray(pts, float)]; n = len(P); r = np.ones(n) * r; vs, fs, cs = [], [], []; up = None; c = col(renk) if isinstance(renk, str) else renk
    for i in range(n):
        d = (P[(i + 1) % n if kapali else min(i + 1, n - 1)] - P[(i - 1) % n if kapali else max(i - 1, 0)]).normalized(); u = d.orthogonal().normalized() if up is None else (up - up.dot(d) * d).normalized(); up = u; w = d.cross(u)
        for k in range(S): t = k / S * 2 * math.pi; vs.append(P[i] + (u * math.cos(t) + w * math.sin(t)) * r[i]); cs.append(c)
    for i in range(n if kapali else n - 1):
        j = (i + 1) % n; o = 0
        if kapali and i == n - 1: o = min(range(S), key=lambda q: (vs[i * S] - vs[q]).length)
        for k in range(S): fs.append((i * S + k, i * S + (k + 1) % S, j * S + (k + 1 + o) % S, j * S + (k + o) % S))
    if not kapali: fs += [tuple(range(S))[::-1], tuple(range((n - 1) * S, n * S))]
    return _ob(ad, vs, fs, cs)
def boncuk(c, r, renk, S=10, R=6, ol=(1, 1, 1), parla=.35):
    vs, fs, cs = [], [], []; cc = col(renk)
    for j in range(R + 1):
        a = math.pi * j / R
        for k in range(S): t = 2 * math.pi * k / S; n = Vector((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a))); vs.append(Vector(c) + Vector((n.x * r * ol[0], n.y * r * ol[1], n.z * r * ol[2]))); cs.append(np.clip(cc * (1 + parla * max(0, n.z * .7 - n.y * .5)), 0, 1))
    for j in range(R):
        for k in range(S): fs.append((j * S + k, (j + 1) * S + k, (j + 1) * S + (k + 1) % S, j * S + (k + 1) % S))
    o = _ob("boncuk", vs, fs, cs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free(); return o
def pul(c, n, r, renk, prof=((0, .003), (.8, .003), (1, .0012), (1.02, -.001)), S=14, ek=None):
    """yuzeye oturan yassi disk (dugme, madalya): n normali"""
    q = Vector(n).to_track_quat('Z', 'Y').to_matrix(); vs, fs, cs = [], [], []; cc = col(renk)
    for i, (a, h) in enumerate(prof):
        for k in range(S): t = k / S * 2 * math.pi; vs.append(Vector(c) + q @ Vector((a * r * math.cos(t), a * r * math.sin(t), h))); cs.append(cc * (ek[i] if ek else 1))
    for i in range(len(prof) - 1):
        for k in range(S): fs.append((i * S + k, i * S + (k + 1) % S, (i + 1) * S + (k + 1) % S, (i + 1) * S + k))
    o = _ob("pul", vs, fs, cs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free(); return o
def yuzeye(fn, x, z, y0=-.45, dy=.0008):
    """onden bakinca yuzey noktasi ve normali"""
    Y = np.arange(y0, .1, dy, dtype=np.float32); d = fn(np.stack([np.full_like(Y, x), Y, np.full_like(Y, z)], -1)); i = int(np.argmax(d < 0)); y = float(Y[i]); e = .003; f = lambda a, b, c: float(fn(np.array([[a, b, c]], np.float32))[0]); n = Vector((f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e))).normalized(); return Vector((x, y, z)), n
def birlestir(obs, ad): return join(obs, ad) if len(obs) > 1 else obs[0]

# ------------------------------------------------------------------ 2. yuksek model
def build_high(K, only=None, kaba=1.0):
    from concurrent.futures import ThreadPoolExecutor
    hi = {}; L = [k for k in K.sira if not only or k in only]
    with ThreadPoolExecutor(5) as ex: ag = dict(zip(L, ex.map(lambda p: K.build(p, K.P[p]["h"] * kaba), L)))      # yontular yan yana hesaplanir
    log("yontu bitti")
    for p in L:
        s = K.P[p]; v, q = ag[p]; ob = make_obj(p, v, q); ob.data.materials.append(s["mat"]()); P = get_co(ob); c = s["boya"](P, get_no(ob), K) if s["boya"] else np.ones((len(P), 3)); set_col(ob, c)
        if p == "kapak": ob.location = K.eyeC(); ob.rotation_euler = (math.radians(K.kapak_egim), 0, 0)
        hi[p] = ob
    log("yuksek model", K.ad, sum(len(o.data.vertices) for o in hi.values()), "tepe"); return hi
def onizle(K, hi, agiz="kapali"):
    hi["agiz"] = K.mouth_high(agiz, H.clay("m_dudak", .42, 0))
    for p in K.sira:
        if K.P[p]["ayna"] and p in hi: o = H.mirror(hi[p], p + "_R"); o.rotation_euler = hi[p].rotation_euler
    for i, (o, r) in enumerate(K.susler(K)): o.data.materials.append(H.vcol_mat("m_sus%d" % i, r))
    K.eye_obj(1); K.eye_obj(-1)
def yer(): bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8))
def cekim(K, on, ad, cozu=1.0, smp=32):
    z = 1.13 + K.DZ; boy = z + .42; r = lambda w, h: (int(w * cozu), int(h * cozu))
    shot(f"{PREV}/{on}_yuz.png", cam((-.40, -2.5, z + .07), (0, 0, z - .01), 95), r(800, 900), smp); shot(f"{PREV}/{on}_genel.png", cam((-1.0, -4.0, boy * .62), (0, 0, boy * .485), 78 * 1.5 / boy), r(700, 1000), smp); shot(f"{PREV}/{on}_yan.png", cam((3.6, -1.9, boy * .62), (0, 0, boy * .485), 78 * 1.5 / boy), r(700, 1000), smp)
    ims = [bpy.data.images.load(f"{PREV}/{on}_{k}.png", check_existing=False) for k in ("genel", "yan", "yuz")]; A = [np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4)[::-1, :, :3] for i in ims]; h = max(a.shape[0] for a in A); A = [np.vstack([a, np.zeros((h - a.shape[0], a.shape[1], 3))]) for a in A]; np_image("bir", np.hstack(A), f"{PREV}/{on}.png"); [os.remove(f"{PREV}/{on}_{k}.png") for k in ("genel", "yan", "yuz")]

# ------------------------------------------------------------------ 3. dusuk model
def prune(ob, mask):
    from nurten_low import prune as p; p(ob, mask)
def retopo(K, name, high):
    s = K.P[name]; h = s["h"]; v, q = K.build(name, h * 1.4); lo = make_obj("lo_" + name, v, q); active(lo); how = "quadriflow"; lo.data.remesh_voxel_size = h * 1.25; lo.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh(); apply_mod(lo, 'SMOOTH', factor=.5, iterations=2); n0 = len(lo.data.polygons)
    if s.get("tam"): how = "decimate"
    try:
        r = {'YOK'} if s.get("tam") else bpy.ops.object.quadriflow_remesh(target_faces=s["yuz"], seed=3)
        if 'FINISHED' not in r or len(lo.data.polygons) > s["yuz"] * 2.5: how = "decimate"
    except RuntimeError as e: how = "decimate"
    if how == "decimate": apply_mod(lo, 'DECIMATE', ratio=min(1, s["yuz"] * 1.15 / len(lo.data.polygons)))
    if s["gizli"]: prune(lo, s["gizli"](get_co(lo), get_no(lo)))
    loc, ro = high.location.copy(), high.rotation_euler.copy(); high.location = (0, 0, 0); high.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); apply_mod(lo, 'SHRINKWRAP', target=high, wrap_method='NEAREST_SURFACEPOINT'); lo.data.shade_smooth(); lo.location, lo.rotation_euler = loc, ro; high.location, high.rotation_euler = loc, ro; bpy.context.view_layer.update()
    log(f"{name}: {how} {n0} -> {len(lo.data.polygons)}"); return lo
def unwrap(K, ob, name):
    active(ob); me = ob.data; s = K.P.get(name); mod = s["uv"] if s else "smart"
    for u in list(me.uv_layers): me.uv_layers.remove(u)
    me.uv_layers.new(name="UVMap"); co = get_co(ob)
    if mod == "smart": bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(68), island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); return
    if mod == "kapak":
        for e in me.edges:
            a, b = co[e.vertices[0]], co[e.vertices[1]]
            if (a[0] * b[0] <= 0) and a[1] > 0 or (np.linalg.norm(a) - K.EYE_R - .0034) * (np.linalg.norm(b) - K.EYE_R - .0034) < 0 and max(a[2], b[2]) < .004: e.use_seam = True
    else:
        bm = bmesh.new(); bm.from_mesh(me)
        for e in bm.edges:
            e.seam = False
            if len(e.link_faces) != 2: continue
            A, B = [np.array(f.calc_center_median()) for f in e.link_faces]; m = (A + B) / 2
            if mod == "kol": ax = (K.WR - K.SH) / np.linalg.norm(K.WR - K.SH); e.seam = bool((A - K.SH)[1] * (B - K.SH)[1] <= 0 and ((m[0] - K.SH[0]) * ax[2] - (m[2] - K.SH[2]) * ax[0] > 0)); continue
            e.seam = bool(A[0] * B[0] <= 0 and m[1] > 0) or bool(s["dikis"] and s["dikis"](A, B, m))
        bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
def pack(K, lows):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in lows: o.select_set(True)
    bpy.context.view_layer.objects.active = lows[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in lows: k = 1.5 if "agiz" in o.name else K.P[o.name[3:]]["uvk"]; a = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get("uv", a); o.data.uv_layers[0].data.foreach_set("uv", a * k)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.003, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def gpu():
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, "use", d.type == 'METAL') for d in p.devices]; sc.cycles.device = 'GPU'; return sc
def klasor(K): D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", K.ad.capitalize()); os.makedirs(D, exist_ok=True); return D
def low(K, G):
    bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/{K.ad}_high.blend"); sc = gpu()
    for im in bpy.data.images: im.colorspace_settings.name = "Non-Color" if im.name.endswith("_h") else "sRGB"
    adlar = [n for n in K.sira if K.P[n]["takim"] == G]; pairs = [(n, bpy.data.objects[n], retopo(K, n, bpy.data.objects[n])) for n in adlar]
    if G == "kafa":
        lm = H.clay("m_dudak", .42, 0)
        for n in F.MOUTHS:
            h = K.mouth_high(n, lm); l = copy_obj(h, "lo_agiz_" + n); l.data.materials.clear(); l.data.color_attributes.remove(l.data.color_attributes[0]); P = get_co(l); prune(l, P[:, 1] > K.surf_y(P[:, 0], P[:, 2] - K.DZ) + .0030); apply_mod(l, 'DECIMATE', ratio=min(1, 520 / max(521, len(l.data.polygons) * 2))); l.data.shade_smooth(); pairs.append(("agiz_" + n, h, l))
    lows = [l for _, _, l in pairs]; [unwrap(K, l, n) for n, h, l in pairs]; pack(K, lows); [apply_mod(l, 'TRIANGULATE') for l in lows]; log("uv paketlendi")
    bm = bpy.data.materials.new("bake"); bm.use_nodes = True; nt = bm.node_tree; ims = {}
    for k in ("A", "N", "R", "O"):
        im = bpy.data.images.new(f"T_{G}_{k}", SIZE, SIZE, alpha=False); im.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"; im.generated_color = dict(A=(.5, .4, .35, 1), N=(.5, .5, 1, 1), R=(.7, .7, .7, 1), O=(1, 1, 1, 1))[k]; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; ims[k] = nd
    for l in lows: l.data.materials.clear(); l.data.materials.append(bm)
    static = {n for n in K.sira if K.P[n]["ao"]}; allobj = [o for o in sc.objects if o.type == 'MESH']; b = sc.render.bake; b.use_selected_to_active = True; b.use_clear = False; b.margin = 10; b.margin_type = 'EXTEND'; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.normal_space = 'TANGENT'; sc.world = sc.world or bpy.data.worlds.new("w")
    for n, h, l in pairs:
        ext = .0022 if n.startswith("agiz") else K.P[n]["ext"]; b.cage_extrusion = ext; b.max_ray_distance = ext * 2.4
        for k, typ, smp in (("A", 'DIFFUSE', 6), ("N", 'NORMAL', 6), ("R", 'ROUGHNESS', 2), ("O", 'AO', 40)):
            for o in allobj: o.hide_render = not (o in (h, l) or (k == "O" and o.name in static and n in static))
            for o in bpy.context.selected_objects: o.select_set(False)
            h.select_set(True); l.select_set(True); bpy.context.view_layer.objects.active = l; nt.nodes.active = ims[k]; sc.cycles.samples = smp; bpy.ops.object.bake(type=typ)
    log("bake bitti"); out = {}
    for k in ims: im = ims[k].image; a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); out[k] = a.reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()
    D = klasor(K); on = f"{D}/T_{K.ad}_{G}"; np_image("a", out["A"], on + "_A.png", True); np_image("n", out["N"], on + "_N.png", False); np_image("m", np.stack([out["O"][..., 0], 1 - out["R"][..., 0], np.zeros((SIZE, SIZE))], -1), on + "_M.png", False)
    for o in list(sc.objects):
        if not o.name.startswith("lo_"): bpy.data.objects.remove(o)
        else: o.hide_render = False
    log("toplam ucgen", sum(len(o.data.polygons) for o in lows)); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/{K.ad}_low_{G}.blend")

# ------------------------------------------------------------------ 4. iskelet
def rig(K, poz=False):
    sc = reset(); D = klasor(K); A_ = K.ad.capitalize()
    for gg in ("kafa", "govde"):
        with bpy.data.libraries.load(f"{ROOT}/{K.ad}_low_{gg}.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith("lo_")]
        for o in b.objects: sc.collection.objects.link(o)
    O = {o.name[3:]: o for o in sc.objects}; mk, mg, mv, me_ = [bpy.data.materials.new(f"M_{A_}_{x}") for x in ("Kafa", "Govde", "Susler", "Goz")]
    for n, o in O.items(): o.data.materials.clear(); o.data.materials.append(mk if n.startswith("agiz") or K.P[n]["takim"] == "kafa" else mg)
    def baked(o): active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    adlar = {}
    for n in K.sira:
        adlar[n] = n
        if n == "kapak": O[n].location = K.eyeC(); O[n].rotation_euler = (0, 0, 0)
        baked(O[n])
        if K.P[n]["ayna"]: O[n + "_R"] = H.mirror(O[n], "lo_" + n + "_R"); adlar[n + "_R"] = n
    sus = [];
    for i, (o, r) in enumerate(K.susler(K)): o.data.materials.append(mv); O["sus%d" % i] = o; sus.append("sus%d" % i)
    for s, n in ((1, "goz_L"), (-1, "goz_R")): e = K.eye_obj(s); baked(e); e.data.materials.clear(); e.data.materials.append(me_); O[n] = e
    SH, EL, WR, HF = K.SH, K.EL, K.WR, K.HF; s_ = K.els; fk = WR + HF @ (np.array((0, 0, .072)) * s_); tk = WR + HF @ (np.array((.030, .010, .022)) * s_); ix = WR + HF @ (np.array((.031, 0, .070)) * s_); B_ = K.kemik
    B = {"kok": ((0, 0, 0), None), "kalca": ((0, .01, B_["kalca"]), "kok"), "govde": ((0, .015, B_["govde"]), "kalca"), "gogus": ((0, .015, B_["gogus"]), "govde"), "kafa": ((0, .015, B_["kafa"]), "gogus"), "etek": ((0, 0, B_["etek"]), "kalca"), "biyik": ((0, -.17, K.MC + K.DZ + .03), "kafa")}
    for s, t in ((1, "L"), (-1, "R")):
        m = lambda p: (s * p[0], p[1], p[2]); kz = lambda p: (s * p[0], p[1], p[2] + K.DZ)
        B[f"kol_{t}"] = (m(SH), "gogus"); B[f"onkol_{t}"] = (m(EL), f"kol_{t}"); B[f"el_{t}"] = (m(WR), f"onkol_{t}"); B[f"parmak_{t}"] = (m(fk), f"el_{t}"); B[f"isaret_{t}"] = (m(ix), f"el_{t}"); B[f"bas_{t}"] = (m(tk), f"el_{t}"); B[f"bacak_{t}"] = (m(B_["bacak"]), "kalca"); B[f"ayak_{t}"] = (m(B_["ayak"]), f"bacak_{t}"); B[f"goz_{t}"] = (kz(K.EYE_C), "kafa"); B[f"kapak_{t}"] = (kz(K.EYE_C), "kafa"); B[f"kas_{t}"] = (kz(K.kas_yer), "kafa")
        if K.ucu: B[f"ucu_{t}"] = (m(K.ucu[0]), K.ucu[1])
    arm = bpy.data.armatures.new(A_ + "_iskelet"); rg = bpy.data.objects.new(A_ + "_iskelet", arm); sc.collection.objects.link(rg); active(rg); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, _) in B.items(): b = arm.edit_bones.new(n); b.head = p; b.tail = (p[0], p[1], p[2] + .06); b.roll = 0
    for n, (_, q) in B.items():
        if q: arm.edit_bones[n].parent = arm.edit_bones[q]
    bpy.ops.object.mode_set(mode='OBJECT')
    def weights(ob, W):
        for n, w in W.items():
            w = np.asarray(w, float) * np.ones(len(ob.data.vertices)); gr = ob.vertex_groups.new(name=n)
            for i in np.nonzero(w > .004)[0]: gr.add([int(i)], float(w[i]), 'REPLACE')
    def norm(W): s = sum(W.values()) + 1e-9; return {k: v / s for k, v in W.items()}
    z0, z1, z2, z3 = K.govde_z
    def body_w(P): z = P[:, 2]; gg = smoothstep(z0, z1, z); c = smoothstep(z2, z3, z); return dict(kalca=(1 - gg), govde=gg * (1 - c), gogus=gg * c)
    for n, o in O.items():
        if n.startswith("agiz") or n.startswith("goz_"): continue
        P = get_co(o); one = np.ones(len(P)); t = "R" if n.endswith("_R") else "L"; Q = P * np.array((-1 if t == "R" else 1, 1, 1)); w = K.sus_w[int(n[3:])] if n.startswith("sus") else K.P[adlar[n]]["w"]
        if callable(w): W = w(P, body_w)
        elif w in ("kafa", "gogus", "govde_", "biyik"): W = {w.rstrip("_"): one}
        elif w in ("kas", "kapak"): W = {f"{w}_{t}": one}
        elif w == "govde": W = body_w(P)
        elif w == "etekli": W = body_w(P); e = smoothstep(B_["etek"] + .02, B_["etek"] - .16, P[:, 2]); W = {k: v * (1 - e) for k, v in W.items()}; W["etek"] = e
        elif w == "kol": ax1 = (EL - SH) / np.linalg.norm(EL - SH); ax2 = (WR - EL) / np.linalg.norm(WR - EL); s1 = (Q - SH) @ ax1; bis = (ax1 + ax2) / np.linalg.norm(ax1 + ax2); f = smoothstep(-.042, .042, (Q - EL) @ bis); c = smoothstep(.030, -.045, s1) * .75; W = {f"kol_{t}": (1 - f) * (1 - c), f"onkol_{t}": f, "gogus": (1 - f) * c}
        elif w == "el":
            q = ((Q - WR) @ HF) / s_; a = smoothstep(-.050, -.005, q[:, 2]); fi = smoothstep(.060, .084, q[:, 2]); th = smoothstep(.030, .046, q[:, 0] + .25 * q[:, 1]) * smoothstep(.098, .080, q[:, 2]) * (q[:, 2] > .012); isx = smoothstep(.0195, .0225, q[:, 0]); fi = fi * (1 - th); W = {f"onkol_{t}": 1 - a, f"el_{t}": a * (1 - fi) * (1 - th), f"parmak_{t}": a * fi * (1 - isx), f"isaret_{t}": a * fi * isx, f"bas_{t}": a * th}
        elif w in ("bacak", "ayak"):
            W = {}; zz = P[:, 2]; ay = B_["ayak"][2]; kl = smoothstep(B_["bacak"][2] - .02, B_["bacak"][2] + .10, zz) if w == "bacak" else 0 * one
            if w == "bacak": W["kalca"] = kl
            lr = smoothstep(-.02, .02, P[:, 0]) if w == "bacak" else (P[:, 0] > 0).astype(float)
            for s, tt in ((lr, "L"), (1 - lr, "R")): k = smoothstep(ay + .06, ay, zz) if w == "bacak" else one; W[f"bacak_{tt}"] = s * (1 - k) * (1 - kl); W[f"ayak_{tt}"] = s * k * (1 - kl)
        weights(o, norm({k: v * one for k, v in W.items()}))
    def attach(o): m = o.modifiers.new("Armature", 'ARMATURE'); m.object = rg; o.parent = rg
    for n, o in O.items():
        if n not in sus and "Col" in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes["Col"])
        if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    kf = join([O[n] for n in adlar if K.P[adlar[n]]["takim"] == "kafa"], A_ + "_Kafa"); gv = join([O[n] for n in adlar if K.P[adlar[n]]["takim"] == "govde"], A_ + "_Govde"); grup = [kf, gv]
    if sus: grup.append(join([O[n] for n in sus], A_ + "_Susler"))
    for o in grup: attach(o)
    for n, o in O.items():
        if n.startswith("agiz") or n.startswith("goz_"): o.name = ("Agiz_" + n[5:]) if n.startswith("agiz") else ("Goz_" + n[4:]); weights(o, {("kafa" if n.startswith("agiz") else n): np.ones(len(o.data.vertices))}); attach(o)
    log("ucgen", sum(len(p.vertices) - 2 for o in sc.objects if o.type == 'MESH' for p in o.data.polygons), "kemik", len(B))
    for o in sc.objects:
        if o.type == 'MESH': bad = sum(1 for v in o.data.vertices if not v.groups); assert bad == 0, (o.name, bad)
    np_image("gz", K.goz_dokusu(), f"{D}/T_{K.ad}_Goz.png"); bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/{K.ad}_rig.blend")
    for o in sc.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=f"{D}/{A_}.fbx", use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, colors_type='LINEAR', primary_bone_axis='Y', secondary_bone_axis='X')
    if not poz: return
    for m, gg in ((mk, "kafa"), (mg, "govde")):
        m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        for s, c in (("A", "Base Color"), ("N", "Normal")):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{D}/T_{K.ad}_{gg}_{s}.png")
            if s == "N": t.image.colorspace_settings.name = "Non-Color"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
            else: nt.links.new(t.outputs[0], b.inputs[c])
        b.inputs["Roughness"].default_value = .7
    mv.use_nodes = True; a = mv.node_tree.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"; mv.node_tree.links.new(a.outputs[0], mv.node_tree.nodes["Principled BSDF"].inputs[0]); me_.use_nodes = True; t = me_.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images["goz_" + K.ad]; me_.node_tree.links.new(t.outputs[0], me_.node_tree.nodes["Principled BSDF"].inputs[0]); me_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .1
    for o in sc.objects:
        if o.name.startswith("Agiz_"): o.hide_render = o.name != "Agiz_kahkaha"
    from mathutils import Euler
    def R(b, x=0, y=0, z=0): pb = rg.pose.bones[b]; Q = arm.bones[b].matrix_local.to_3x3(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (Q.inverted() @ Euler([math.radians(v) for v in (x, y, z)]).to_matrix() @ Q).to_quaternion()
    for t in "LR": R(f"kapak_{t}", K.kapak_egim)
    studio((0, 0, .8), 1.0); yer(); z = 1.13 + K.DZ; boy = z + .42; c = cam((-.9, -4.0, boy * .62), (0, 0, boy * .485), 78 * 1.5 / boy); shot(f"{PREV}/_r1.png", c, (600, 850), 28)
    R("kol_L", 0, 18, -20); R("onkol_L", -20, 95, 30); R("kol_R", -50, 30, 0); R("onkol_R", -75, 0, -20); R("parmak_R", -80); R("kafa", 6, 9, -14); R("gogus", 4, -5, 6); R("kapak_R", 14); R("kas_L", 0, 14, 0); shot(f"{PREV}/_r2.png", c, (600, 850), 28)
    ims = [bpy.data.images.load(f"{PREV}/_r{k}.png", check_existing=False) for k in (1, 2)]; np_image("bir", np.hstack([np.array(i.pixels[:]).reshape(850, 600, 4)[::-1, :, :3] for i in ims]), f"{PREV}/{K.ad}_rig.png"); [os.remove(f"{PREV}/_r{k}.png") for k in (1, 2)]

def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-2:]; K = importlib.import_module("k_" + a[0]).K; mod = a[1]
    if mod in ("form", "high"):
        sc = reset(); hi = build_high(K, None, 1.6 if mod == "form" else 1.0)
        if mod == "high": bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/{K.ad}_high.blend")
        onizle(K, hi, "gulus"); studio((0, 0, .85), 1.05); yer(); cekim(K, f"{K.ad}_{mod}", K.ad, .62 if mod == "form" else 1.0, 20 if mod == "form" else 40)
    elif mod == "agiz":
        sc = reset(); hi = build_high(K, ["kafa", "kas", "kapak", "biyik"]); lm = H.clay("m_dudak", .42, 0); [setattr(H.mirror(hi[p], p + "_R"), "rotation_euler", hi[p].rotation_euler) for p in ("kas", "kapak")]; K.eye_obj(1); K.eye_obj(-1); z = 1.13 + K.DZ; studio((0, 0, z), .8); c = cam((-.25, -2.0, z + .03), (0, 0, z), 150); ms = []; A = []
        for n in F.MOUTHS: [setattr(o, "hide_render", True) for o in ms]; ms.append(K.mouth_high(n, lm)); shot(f"{PREV}/_a.png", c, (380, 420), 16); i = bpy.data.images.load(f"{PREV}/_a.png", check_existing=False); A.append(np.array(i.pixels[:]).reshape(420, 380, 4)[::-1, :, :3])
        np_image("g", np.vstack([np.hstack(A[:4]), np.hstack(A[4:])]), f"{PREV}/{K.ad}_agiz.png"); os.remove(f"{PREV}/_a.png")
    elif mod in ("kafa", "govde"): low(K, mod)
    elif mod == "rig": rig(K, "poz" in a)
if __name__ == "__main__": main()
