"""Nurten Teyze: 1. asama, yuksek detayli form (SDF yontu). Yuzu -Y'ye bakar, 1 birim = 1 m, orijin ayak alti."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MZ = 1.0
def mir(P): Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); return Q

# ---------- kafa
def head(P, detail=True):
    M = mir(P)
    d = ellipsoid(P, (0, .012, 1.205), (.172, .178, .180))
    d = smin(d, ellipsoid(P, (0, -.012, 1.085), (.170, .152, .122)), .09)
    d = smin(d, sphere(M, (.100, -.102, 1.096), .066), .045)            # yanak
    d = smin(d, ellipsoid(P, (0, -.128, 1.004), (.050, .040, .036)), .045)  # cene
    d = smin(d, ellipsoid(P, (0, -.070, .985), (.112, .098, .046)), .04)    # gidi
    d = smin(d, cone(P, (0, .0, 1.02), (0, .01, .86), .085, .092), .05)      # boyun
    d = smin(d, cone(M, (.022, -.168, 1.238), (.100, -.132, 1.243), .017, .013), .035)  # kas kemeri
    d = ssub(d, ellipsoid(M, (.066, -.182, 1.190), (.047, .036, .036)), .032)  # goz cukuru
    d = smin(d, ellipsoid(P, (0, -.138, 1.058), (.078, .050, .044)), .035)    # agiz tumsegi
    # burun
    n = cone(P, (0, -.158, 1.222), (0, -.214, 1.150), .019, .032)
    n = smin(n, ellipsoid(P, (0, -.222, 1.134), (.044, .038, .036)), .03)
    n = smin(n, sphere(M, (.036, -.190, 1.124), .021), .018)
    d = smin(d, n, .022)
    d = ssub(d, sphere(M, (.017, -.222, 1.098), .0095), .010)              # burun deligi
    if detail:
        for pts, r, k in (
            ([(.050, -.196, 1.122), (.078, -.186, 1.088), (.088, -.168, 1.048)], [.005, .0085, .004], .014),   # gulme cizgisi
            ([(.036, -.186, 1.158), (.066, -.180, 1.146), (.094, -.158, 1.156)], [.002, .004, .002], .012),    # goz alti
            ([(.118, -.140, 1.196), (.136, -.116, 1.206)], [.0035, .002], .010),                                # kaz ayagi
            ([(.118, -.140, 1.184), (.138, -.112, 1.182)], [.0035, .002], .010),
            ([(0, -.176, 1.268), (.040, -.172, 1.272), (.080, -.150, 1.266)], [.003, .0035, .002], .012),      # alin
            ([(0, -.180, 1.008), (.020, -.176, 1.012)], [.003, .002], .010)):
            d = ssub(d, tube(M, pts, r), k)
        d = smin(d, sphere(P, (.084, -.158, 1.052), .0075), .006)            # ben
    return d

# ---------- yemeni
def _hood(P, g):
    d = ellipsoid(P, (0, .020, 1.205), (.176 + g, .186 + g, .184 + g))
    d = smin(d, ellipsoid(P, (0, .004, 1.075), (.176 + g, .150 + g, .118 + g)), .10)
    d = smin(d, ellipsoid(P, (0, .050, .955), (.150 + g, .128 + g, .080 + g)), .09)
    return smin(d, ellipsoid(P, (0, -.066, .985), (.118 + g, .104 + g * .8, .046 + g * .8)), .05)

def rim(P):
    """yuz acikligina uzaklik (konik kesit, puruzsuz oval); eksi = acikligin ici"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    dep = np.maximum(.115 - y, 1e-3); zz = z - 1.128
    e = np.sqrt((x / .600) ** 2 + (zz / np.where(zz > 0, .655, .560)) ** 2)
    return (np.arctan2(e, dep) - np.pi / 4) * .20

def scarf(P):
    r = rim(P); az = np.arctan2(P[..., 0], P[..., 2] - 1.10)
    fold = .0065 * np.sin(r * 2 * np.pi / .046 + 1.6 * np.sin(az * 2.0) + 2.2 * vnoise(P, 7.0, 3)) * smoothstep(.0, .025, r) * (1 - .55 * smoothstep(.10, .24, r))
    fold = fold + .006 * vnoise(P, 9.0, 5)
    out = _hood(P, .030) - fold
    d = smax(out, -(_hood(P, .013)), .008)
    d = smax(d, -r, .012)
    # kenar kivrimi
    d = smin(d, np.sqrt((_hood(P, .026)) ** 2 + (r - .004) ** 2) - .0085, .010)
    return smax(d, .862 - P[..., 2] + .06 * smoothstep(-.02, .12, P[..., 1]) * 0, .012)

def knot(P):
    M = mir(P)
    d = ellipsoid(P, (0, -.172, .930), (.034, .028, .026)) - .003 * np.sin(P[..., 0] * 260)
    t = ellipsoid(M, (.055, -.194, .876), (.030, .012, .070), rot(18, -28, 0))
    t = t - .0045 * np.sin((M[..., 0] - .35 * (.94 - P[..., 2])) * 230)
    w = cone(M, (.02, -.160, .937), (.120, -.085, .965), .021, .018) - .003 * np.sin(P[..., 2] * 330 + P[..., 0] * 60)
    return smin(smin(d, t, .012), w, .012)

# ---------- sac (kina)
def skull_y(x, z, off):
    k = 1 - (x / (.172 + off)) ** 2 - ((z - 1.205) / (.180 + off)) ** 2
    return .012 - (.178 + off) * np.sqrt(np.clip(k, .02, 1))
def hair_strands():
    out = []
    for s in (-1, 1):
        for i in range(6):
            z0 = 1.258 + .0145 * i; off = .003 + .0035 * (i % 2) + .002 * np.sin(i * 2.1 + s)
            pts = []
            for t in np.linspace(0, 1, 13):
                x = s * (.003 + (.150 - .004 * i) * t ** .92); z = z0 + .010 * np.sin(t * 3.1) - (.085 - .004 * i) * t ** 2.1 + .003 * np.sin(t * 9 + i * 1.7)
                pts.append((x, skull_y(x, z, off), z))
            out.append((np.array(pts), .0088))
    return out
def hair(P):
    d = ellipsoid(P, (0, .012, 1.205), (.1735, .1795, .1815)) ; d = smax(d, 1.262 - P[..., 2] + .30 * np.abs(P[..., 0]) * 0 , .004); d = smax(d, P[..., 1] + .06, .004)
    for pts, r in hair_strands():
        rr = r * (.62 + .45 * np.sin(np.linspace(.25, 2.9, len(pts))))
        d = smin(d, tube(P, pts, rr), .0012)
    return d

# ---------- govde: basma elbise
def body_core(P):
    d = ellipsoid(P, (0, .012, .800), (.178, .138, .120))
    d = smin(d, ellipsoid(P, (0, -.018, .585), (.243, .208, .190)), .14)
    d = smin(d, ellipsoid(mir(P), (.072, -.098, .715), (.098, .082, .078)), .06)
    return smin(d, cone(P, (0, .01, .86), (0, .01, .90), .095, .088), .05)

def dress(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    th = np.arctan2(x, -(y + .0))
    f = smoothstep(.56, .22, z)
    R = .232 + .070 * f + .012 * smoothstep(.27, .20, z)
    w = (.004 + .021 * f) * (np.sin(th * 11 + 1.4 * np.sin(th * 3 + .5) + 1.2 * vnoise(P, 5, 2)) + .35 * np.sin(th * 23 + 2))
    q = np.sqrt((x / 1.06) ** 2 + (y / .93) ** 2)
    sk = smax((q - R - w) * .9, np.maximum(z - .60, .205 - z), .030)
    inner = smax(q - R - w + .022, .15 - z, .01)
    sk = smax(sk, -smax(inner, z - .26, .01), .012)
    d = smin(body_core(P), sk, .07)
    d = d - .0045 * vnoise(P, 11, 9) * (1 - f) - .003 * np.sin(z * 120 + 9 * vnoise(P, 6, 1)) * smoothstep(.50, .56, z) * smoothstep(.66, .60, z)
    # yaka
    return smin(d, np.sqrt((np.sqrt(x ** 2 + (y - .005) ** 2) - .098) ** 2 + (z - .888 + .25 * (-y - .04).clip(0)) ** 2) - .014, .012)

# ---------- orgu yelek
def vest_open(P):
    z = P[..., 2]; w = .014 + .55 * np.maximum(z - .735, 0) + .10 * np.maximum(.60 - z, 0)
    return np.where(P[..., 1] < 0, np.abs(P[..., 0]) - w, .2)
def vest(P):
    M = mir(P); z = P[..., 2]
    b = np.minimum(dress(P), body_core(P)) + .0
    b = smin(body_core(P), dress(P), .03)
    d = smax(b - .019, -(b - .002), .006)
    d = smax(d, np.maximum(z - .878, .455 - z + .03 * np.cos(np.arctan2(P[..., 0], -P[..., 1]) * 2)), .012)
    d = smax(d, -vest_open(P), .010)
    d = ssub(d, ellipsoid(M, (.205, .0, .800), (.050, .072, .082), rot(0, -25, 0)), .010)
    # lastikli kenarlar: on pat ve etek
    pat = np.sqrt((vest_open(P) - .013) ** 2 * .8 + (b - .013) ** 2) - .0125
    pat = smax(pat, np.maximum(z - .872, .470 - z), .008)
    return smin(d, np.where(P[..., 1] < .02, pat, .2), .008)

# ---------- kol ve el (sol taraf +x; ayna kopyasi alinir)
SH, EL, WR = np.array((.188, .004, .822)), np.array((.318, .000, .668)), np.array((.402, -.050, .530))
def sleeve(P):
    u = tube(P, [SH, EL, WR + (EL - WR) * .22], [.066, .060, .052], .03)
    ax = (WR - SH) / np.linalg.norm(WR - SH); t = (P - V(*SH)) @ V(*ax)
    near = np.exp(-((t - .20) / .055) ** 2)
    u = u - .0065 * near * np.sin(t * 190 + 5 * vnoise(P, 8, 4)) - .005 * vnoise(P, 14, 6)
    c = WR + (EL - WR) * .22; R = np.array(Vector(WR - EL).to_track_quat('Z', 'Y').to_matrix(), dtype=np.float32)
    q = (P - V(*c)) @ R
    cuff = np.sqrt((np.linalg.norm(q[..., :2], axis=-1) - .049) ** 2 + (np.abs(q[..., 2]) - .008).clip(0) ** 2) - .0085
    return smin(u, cuff, .010)

def hand_frame():
    z = Vector(WR - EL).normalized(); x = Vector((0, -1, 0)); y = z.cross(x).normalized(); x = y.cross(z).normalized()
    return np.array(Matrix((x, y, z)).transposed(), dtype=np.float32)   # yerel: z parmak yonu, x one, y disa/avuc
HF = hand_frame()
FING = [  # (kok, orta, uc, kalinlik) yerel
    ((.031, 0, .070), (.036, .006, .104), (.036, .015, .132), .0150),
    ((.010, 0, .078), (.012, .007, .116), (.011, .018, .146), .0158),
    ((-.012, 0, .075), (-.014, .007, .110), (-.015, .017, .138), .0150),
    ((-.032, 0, .066), (-.037, .006, .092), (-.039, .013, .114), .0135),
    ((.030, .010, .022), (.056, .017, .052), (.062, .020, .082), .0165)]
def hand(P):
    q = (P - V(*WR)) @ HF
    d = box(q, (0, 0, .045), (.040, .019, .040), .018)
    d = smin(d, cone(q, (0, 0, -.075), (0, 0, .010), .037, .030), .03)
    for i, (a, b, c, r) in enumerate(FING):
        f = smin(cone(q, a, b, r, r * .97), cone(q, b, c, r * .97, r * .86), .006)
        d = smin(d, f, .012 if i < 4 else .020)
    for a, b, c, r in FING[:4]: d = ssub(d, cone(q, (a[0] - .008, -.016, b[2] - .006), (a[0] + .008, -.016, b[2] - .006), .0022, .0022), .005)
    return d

# ---------- bacak, patik, terlik
def legs(P):
    M = mir(P); d = cone(M, (.090, .012, .30), (.090, .012, .075), .056, .047)
    return d - .0030 * np.sin(P[..., 2] * 150 + 4 * vnoise(P, 9, 3)) * smoothstep(.22, .15, P[..., 2])
def slipper(P):
    M = mir(P); q = (M - V(.093, -.040, 0)) @ rot(0, 0, 8)
    sole = np.maximum(ellipsoid(q, (0, 0, .020), (.066, .124, .100)), np.abs(q[..., 2] - .017) - .010)
    sole = smax(ellipsoid(q, (0, 0, .020), (.066, .124, .300)), np.abs(q[..., 2] - .017) - .015, .010)
    up = ellipsoid(q, (0, -.030, .034), (.060, .092, .054))
    up = smax(up, -ellipsoid(q, (0, -.012, .030), (.050, .088, .044)), .006); up = smax(up, .024 - q[..., 2], .004)
    up = smax(up, q[..., 1] - .012 + .6 * (q[..., 2] - .05), .008)
    return sole, up
def foot(P):
    M = mir(P); q = (M - V(.093, -.040, 0)) @ rot(0, 0, 8)
    return smin(ellipsoid(q, (0, -.012, .058), (.047, .092, .036)), cone(M, (.090, .012, .128), (.092, .010, .065), .053, .049), .03)

EYE_C, EYE_R = (.066, -.130, 1.190), .0430
def lid_up(P):   # yerel, goz merkezi orijin; ust yarim kabuk
    d = np.abs(np.linalg.norm(P, axis=-1) - (EYE_R + .0034)) - .0026
    d = smax(d, -P[..., 2], .0025)
    return smin(d, np.sqrt((np.linalg.norm(P[..., :2], axis=-1) - (EYE_R + .0040)) ** 2 + P[..., 2] ** 2) - .0040, .003)
def brow(P):     # sag kas +x
    pts = curve_pts([(.020, -.187, 1.243), (.050, -.187, 1.262), (.088, -.163, 1.259), (.116, -.137, 1.238)], 15)
    rr = np.interp(np.linspace(0, 1, len(pts)), [0, .25, .7, 1], [.0085, .0118, .0095, .004])
    d = tube(P, pts, rr, .004)
    return d - .0014 * np.sin(P[..., 0] * 620 + P[..., 2] * 420 + 3 * vnoise(P, 40, 2))

# degistirilebilir agizlar: (yarim genislik, ust egri, alt egri, dudak kalinligi, dis, dil)
MC = (0.0, 1.052)
MOUTHS = dict(
    kapali=(.040, lambda t: .001 - .006 * t ** 2, None, .0062, 0, 0),
    gulus=(.052, lambda t: -.008 + .019 * t ** 2, None, .0060, 0, 0),
    kucuk=(.028, lambda t: .008 * (1 - t ** 2), lambda t: -.010 * (1 - t ** 2), .0062, 0, 0),
    a=(.036, lambda t: .014 * (1 - t ** 2) ** .6, lambda t: -.024 * (1 - t ** 2) ** .5, .0062, 1, 1),
    o=(.021, lambda t: .018 * (1 - t ** 2) ** .5, lambda t: -.020 * (1 - t ** 2) ** .5, .0074, 0, 0),
    e=(.049, lambda t: .011 * (1 - t ** 4) + .005 * t ** 2, lambda t: -.011 * (1 - t ** 2) ** .8 + .005 * t ** 2, .0056, 1, 0),
    kahkaha=(.056, lambda t: .006 + .012 * t ** 2, lambda t: -.036 * (1 - t ** 2) ** .55 + .018 * t ** 2, .0058, 1, 1),
    gergin=(.044, lambda t: .0035 * np.sin(t * 8.5) - .006 * t ** 2, None, .0060, 0, 0),
)
_ys = {}
def surf_y(x, z):
    """kafa on yuzeyi: ikiye bolme ile y"""
    lo, hi = np.full(x.shape, -.27, np.float32), np.full(x.shape, -.02, np.float32)
    for _ in range(18):
        m = (lo + hi) / 2; d = head(np.stack([x, m, z], -1), False); hi = np.where(d < 0, m, hi); lo = np.where(d < 0, lo, m)
    return (lo + hi) / 2
def mouth_fields(P, name):
    w, up, dn, lip, teeth, tongue = MOUTHS[name]
    x, y, z = P[..., 0], P[..., 1], P[..., 2] - MC[1]
    ys = surf_y(x[:, 0, :].ravel(), P[..., 2][:, 0, :].ravel()).reshape(x[:, 0, :].shape)[:, None, :]
    t = np.linspace(-1, 1, 25)
    def line(f): return np.stack([t * w, np.zeros_like(t), f(t)], 1)
    q = np.stack([x, (y - ys) * .9, z], -1)
    rad = lip * (.55 + .55 * (1 - t ** 2) ** .5)
    lu = tube(q + V(0, .0015, 0), line(up), rad)
    if dn is None:
        lo = tube(q + V(0, .0015, .0075), line(lambda t: up(t) * .9 - .0005), rad * .95)
        return smin(lu, lo, .0012), None, None, None
    lo = tube(q + V(0, .0025, 0), line(dn), rad * 1.12)
    tt = np.clip(x / w, -1, 1)
    in2 = np.maximum(np.maximum(z - up(tt), dn(tt) - z), np.abs(x) - w) * .8
    cav = smax(in2 - .001, np.abs(y - ys + .0005) - .0022, .002)
    te = tn = None
    if teeth:
        gap = .0016 * (np.cos(x * 2 * np.pi / .0135) > .93)
        te = smax(smax(in2, (up(tt) - .0115) - z, .002), np.abs(y - ys + .0022) - .0030 + gap, .0022)
    if tongue:
        tn = smax(ellipsoid(np.stack([x, y - ys, z], -1), (0, -.001, dn(np.zeros(1))[0] + .003), (w * .62, .0052, .013)), in2, .002)
    return smin(lu, lo, .002), cav, te, tn

PARTS = dict(
    kafa=(head, (-.24, -.29, .84), (.24, .24, 1.42), .0030),
    yemeni=(scarf, (-.25, -.25, .84), (.25, .27, 1.45), .0032),
    dugum=(knot, (-.17, -.25, .78), (.17, -.02, 1.02), .0022),
    sac=(hair, (-.19, -.21, 1.13), (.19, -.03, 1.40), .0020),
    elbise=(dress, (-.36, -.34, .18), (.36, .34, .93), .0040),
    yelek=(vest, (-.32, -.30, .40), (.32, .27, .91), .0032),
    kol=(sleeve, (.09, -.13, .50), (.46, .10, .92), .0030),
    el=(hand, (.30, -.19, .33), (.54, .06, .66), .0020),
    bacak=(legs, (-.17, -.07, .03), (.17, .09, .33), .0030),
    ayak=(foot, (-.18, -.16, .015), (.18, .09, .15), .0028),
    kas=(brow, (.0, -.215, 1.215), (.135, -.11, 1.29), .0014),
    kapak=(lid_up, (-.055, -.055, -.008), (.055, .055, .054), .0016),
    taban=(lambda P: slipper(P)[0], (-.19, -.19, -.01), (.19, .12, .06), .0026),
    terlik=(lambda P: slipper(P)[1], (-.19, -.19, .015), (.19, .04, .11), .0020),
)
def build(name, h=None):
    fn, lo, hi, hh = PARTS[name]; v, q = mesh_sdf(fn, lo, hi, h or hh); return v, q

if __name__ == "__main__":
    sc = reset()
    grp = dict(kafa="ten", yemeni="yemeni", dugum="yemeni", sac="kina", elbise="basma", yelek="bordo", kol="krem", el="ten", bacak="corap", ayak="amber", taban="ceviz", terlik="bordo")
    for p, c in grp.items():
        v, q = build(p); ob = make_obj(p, v, q); m = Mat(p); ob.data.materials.append(m.set(col(c), .62))
        if p in ("kol", "el"):
            v2 = v.copy(); v2[:, 0] *= -1; o2 = make_obj(p + "_R", v2, q[:, ::-1]); o2.data.materials.append(m.m)
        log(p, len(v), "vert")
    for s in (-1, 1):
        for r, y, c, nm in ((EYE_R, 0, "FBF6EA", "ak"), (.0195, -.0262, "2A1B14", "bebek")):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(s * EYE_C[0], EYE_C[1] + y, EYE_C[2])); o = bpy.context.object
            o.data.shade_smooth(); mm = Mat(nm); o.data.materials.append(mm.set(col(c), .12))
    studio((0, 0, .8), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8))
    a = cam((-.9, -3.6, 1.05), (0, 0, .75), 78); b = cam((0, -2.4, 1.18), (0, 0, 1.13), 110); c = cam((3.2, -1.6, 1.1), (0, 0, .75), 78)
    for n, cc in (("form_genel", a), ("form_yuz", b), ("form_yan", c)): shot(f"{PREV}/{n}.png", cc, (600, 800), 32); log(n)
    # siluet
    for o in sc.objects:
        if o.type == 'MESH' and o.data.materials: pass
