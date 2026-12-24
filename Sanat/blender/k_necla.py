"""Necla Hanim, 3 numara: kabarik sari sac, kedi gozu gozluk, leopar sabahlik, tuylu yaka."""
from kisi import *
D = .13; s_ = 1.10; SH = np.array((.160, .004, .935)); EL = SH + np.array((.13, -.004, -.154)) * s_; WR = EL + np.array((.084, -.05, -.138)) * s_
K = Kisi("necla", D, SH, EL, WR, els=.93, ele=.88, tirnak=1, dk=1.45, ag=.92, dudak="B5223A", kapak_boya="6F8FB0", kirpik=.013, IRIS=("2F5A4A", "7FB08A"), MC=1.050,
         kemik=dict(kalca=.52, govde=.66, gogus=.84, kafa=.92 + D, etek=.60, bacak=(.075, .012, .34), ayak=(.075, .012, .10)), govde_z=(.60, .72, .74, .90), ucu=((.150, .0, 1.062 + D), "kafa"), kas_yer=(.066, -.165, 1.272))
def head(P, detail=True):
    M = mir(P); d = ellipsoid(P, (0, .012, 1.205), (.160, .172, .180)); d = smin(d, ellipsoid(P, (0, -.014, 1.090), (.138, .142, .118)), .08); d = smin(d, sphere(M, (.094, -.098, 1.118), .054), .045)
    d = smin(d, ellipsoid(P, (0, -.126, .994), (.036, .036, .036)), .05); d = smin(d, cone(P, (0, .012, 1.04), (0, .012, .80), .062, .058), .04)
    for a, b in (((.030, -.040, .90), (.012, -.056, .82)),): d = smin(d, cone(M, a, b, .010, .008), .02)                    # boyun kirisleri
    d = smin(d, cone(M, (.022, -.162, 1.245), (.100, -.126, 1.255), .013, .010), .035); d = ssub(d, ellipsoid(M, (.066, -.180, 1.190), (.047, .036, .037)), .030); d = smin(d, ellipsoid(P, (0, -.132, 1.055), (.066, .046, .038)), .035)
    n = cone(P, (0, -.156, 1.226), (0, -.216, 1.152), .013, .017); n = smin(n, ellipsoid(P, (0, -.230, 1.146), (.021, .024, .020)), .02); n = smin(n, sphere(M, (.022, -.196, 1.130), .0145), .014); d = smin(d, n, .018); d = ssub(d, sphere(M, (.012, -.218, 1.120), .0068), .008)
    if detail:
        for pts, r, k in (([(.038, -.192, 1.122), (.066, -.182, 1.086), (.074, -.164, 1.050)], [.004, .0065, .003], .013), ([(.036, -.182, 1.154), (.066, -.176, 1.143), (.092, -.154, 1.153)], [.002, .0035, .002], .011), ([(.112, -.138, 1.196), (.130, -.112, 1.208)], [.003, .002], .010), ([(.112, -.138, 1.184), (.132, -.108, 1.182)], [.003, .002], .010), ([(0, -.186, 1.098), (0, -.184, 1.078)], [.004, .003], .009)): d = ssub(d, tube(M, pts, r), k)
        for z in (.955, .925): d = ssub(d, tube(M, [(0, -.055, z), (.040, -.040, z + .010)], [.0028, .002]), .009)                 # boyun cizgileri
    # gerdan / dekolte
    d = smin(d, ellipsoid(P, (0, .014, .765), (.120, .078, .075)), .05); d = smin(d, cone(M, (.018, -.050, .806), (.120, -.020, .818), .010, .008), .02); return d
K.head = head
kulaklar = lambda P: kulak(mir(P), (.150, .012, 1.130), .85)
def hair(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; M = mir(P)
    d = ellipsoid(P, (0, .060, 1.385), (.228, .200, .200)); d = smin(d, ellipsoid(P, (0, .075, 1.225), (.192, .160, .165)), .07); d = smin(d, ellipsoid(P, (.03, -.060, 1.405), (.165, .130, .118)), .06)
    ph = np.arctan2(x * 1.0, -(y - .05)); s = np.sin(ph * 15 + 7.5 * (z - 1.2) + 1.8 * np.sin(z * 11) + 1.0 * vnoise(P, 6, 3)); tp = 1 - .85 * smoothstep(1.52, 1.585, z); d = d - .0085 * s * tp - .0032 * np.sin(ph * 43 + 11 * z + 2 * vnoise(P, 12, 5)) * tp - .003 * vnoise(P, 9, 8)
    d = smax(d, 1.075 - z, .03)
    for o in range(6):                                                    # disa kivrik uclar: ust uste bukleler
        t = o / 5; yy = -.055 + .150 * t; c = curve_pts([(.158 - .020 * t, yy + .02, 1.215), (.186 - .020 * t, yy + .010, 1.110), (.192 - .020 * t, yy, 1.045), (.216 - .022 * t, yy - .006, 1.004), (.250 - .026 * t, yy - .008, 1.012), (.256 - .026 * t, yy - .008, 1.048), (.236 - .026 * t, yy - .006, 1.060)], 24); d = smin(d, tube(M, c, np.interp(np.linspace(0, 1, len(c)), [0, .35, .75, 1], [.026, .025, .017, .006]), .006), .010)
    yz = ellipsoid(P, (0, -.170, 1.110), (.150, .170, .190)); d = smax(d, -yz, .026)
    for o in range(7):                                                    # onde yana yatan buyuk dalga
        t = o / 6; c = curve_pts([(-.128 + .012 * t, -.112 + .014 * t, 1.245 + .020 * t), (-.070, -.166 + .010 * t, 1.306 + .030 * t), (.030, -.176 + .016 * t, 1.348 + .040 * t), (.122, -.128 + .016 * t, 1.332 + .040 * t), (.172, -.060, 1.262 + .034 * t), (.180, -.024, 1.180 + .03 * t)], 22); d = smin(d, tube(P, c, .0135 * (.55 + .55 * np.sin(np.linspace(.3, 2.9, len(c))))), .004)
    return d
teller = []
_r = np.random.RandomState(4)
for i in range(16):
    a = -1.2 + 2.4 * i / 15 + _r.rand() * .1; r0 = .205; p = [(.228 * math.sin(a) * k, .060 - .200 * math.cos(a) * k, z) for k, z in ((1.005, 1.36), (.955, 1.445), (.72, 1.522), (.30, 1.575))]; p[-1] = (p[-1][0] + .03 * math.sin(i * 2.1), p[-1][1] + .02, p[-1][2]); c = curve_pts(p, 14); teller.append(tel(c, .0050 * (.5 + .6 * np.sin(np.linspace(.3, 2.9, len(c))))))
def sac_tel(P): return yerel(P, teller)
def brow(P): pts = curve_pts([(.024, -.184, 1.262), (.056, -.186, 1.290), (.094, -.158, 1.292), (.124, -.122, 1.264)], 15); return tube(P, pts, np.interp(np.linspace(0, 1, len(pts)), [0, .3, 1], [.0050, .0052, .0020]), .003)
# ---------- govde
def core(P):
    d = ellipsoid(P, (0, .012, .895), (.158, .118, .125)); d = smin(d, ellipsoid(mir(P), (.062, -.078, .862), (.074, .070, .066)), .04); d = smin(d, ellipsoid(P, (0, .012, .735), (.122, .098, .105)), .08); d = smin(d, ellipsoid(P, (0, .012, .575), (.190, .158, .150)), .10); return d
def robe(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; th = np.arctan2(x, -y); f = smoothstep(.62, .20, z); R_ = .172 + .062 * f; w = (.003 + .017 * f) * (np.sin(th * 9 + 1.6 * np.sin(th * 2 + .4) + 1.2 * vnoise(P, 5, 2)) + .3 * np.sin(th * 21 + 1)); q = np.sqrt((x / 1.05) ** 2 + (y / .92) ** 2); sk = smax((q - R_ - w) * .9, np.maximum(z - .62, .175 - z), .03); inner = smax(q - R_ - w + .020, .12 - z, .01); sk = smax(sk, -smax(inner, z - .23, .01), .012)
    d = smin(core(P) - .016, sk, .06); d = d - .0050 * np.sin(z * 95 + 7 * vnoise(P, 6, 1) + 3 * x) * np.exp(-((z - .735) / .055) ** 2) - .0055 * vnoise(P, 10, 9) * (1 - f)
    # kruvaze on: sag yaka solun ustune biner
    on = (y < 0); ln = x + .02 - (.715 - z) * .22; ust = np.where(on & (z < .75), np.abs(ln) - .006, .1); d = ssub(d, np.maximum(ust, -(d + .012)), .006); d = np.where(on & (z < .72), d - .0045 * smoothstep(-.004, .010, ln), d)
    # V yaka acikligi
    v = np.abs(x) - .60 * np.maximum(z - .755, 0); ac = np.maximum(np.maximum(v, y - .02), .752 - z); d = smax(d, -np.maximum(ac, -(core(P) + .2)), .010); return smax(d, z - .955 - .05 * np.abs(x), .012)
def kusak(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; b = core(P) - .026; d = smax(b, np.abs(z - .735) - .024 - .002 * np.sin(x * 90), .012); d = d - .0030 * np.sin(z * 260 + 14 * vnoise(P, 6, 4)); d = smin(d, ellipsoid(P, (.045, -.128, .735), (.028, .022, .026)), .010)
    for s, zz, xx in ((1, .56, .085), (-1, .60, .020)): c = curve_pts([(.045, -.132, .728), (.045 + (xx - .045) * .5, -.158, .665), (xx, -.182, zz)], 10); d = smin(d, tube(P, c, np.linspace(.013, .022, len(c)), .004) - .002 * np.sin(z * 150 + x * 200), .008)
    lo = curve_pts([(.045, -.132, .738), (.105, -.142, .772), (.118, -.140, .735), (.050, -.138, .728)], 14); d = smin(d, tube(P, lo, np.full(len(lo), .0125), .004), .008); lo2 = curve_pts([(.045, -.132, .738), (-.015, -.144, .774), (-.030, -.140, .738), (.040, -.138, .728)], 14); return smin(d, tube(P, lo2, np.full(len(lo2), .0125), .004), .008)
def tuy(P, pts, r, k=1.0):
    u = tube(P, pts, r, .02); q = P + .010 * np.stack([vnoise(P, 26, 1), vnoise(P, 26, 2), vnoise(P, 26, 3)], -1); return u - .013 * k * vnoise(q, 34, 6) - .009 * k * vnoise(q, 74, 7)
def yaka_egri(): return curve_pts([(.0, .108, .985), (.092, .090, .980), (.140, .015, .962), (.118, -.070, .905), (.066, -.128, .820), (.022, -.140, .762)], 18)
def yaka(P): M = mir(P); c = yaka_egri(); return tuy(M, c, np.interp(np.linspace(0, 1, len(c)), [0, .3, .8, 1], [.040, .044, .036, .022]))
def sleeve(P): return yen(P, K, (.062, .066, .082), .0075, .30, 0)
def manset(P): c = WR + (EL - WR) * .30; z = Vector(WR - EL).normalized(); u = z.orthogonal().normalized(); w = z.cross(u); pts = [Vector(c) + (u * math.cos(t) + w * math.sin(t)) * .070 for t in np.linspace(0, 2 * math.pi, 15)]; return tuy(P, [tuple(p) for p in pts], np.full(15, .030))
def etek_tuy(P): pts = [((.245) * math.sin(t), -.215 * math.cos(t), .190 + .008 * math.sin(3 * t)) for t in np.linspace(0, 2 * math.pi, 29)]; return tuy(P, pts, np.full(29, .026), .9)
def bacak(P): M = mir(P); d = cone(M, (.075, .012, .36), (.075, .016, .085), .046, .033); return smin(d, ellipsoid(M, (.075, .034, .250), (.036, .040, .080)), .03)
def ayak(P): q = (mir(P) - V(.078, -.030, 0)) @ rot(0, 0, 6); d = smin(ellipsoid(q, (0, -.042, .034), (.036, .066, .022)), cone(q, (0, .046, .110), (0, -.020, .046), .032, .024), .03); return smin(d, ellipsoid(q, (0, .055, .070), (.028, .030, .034)), .02)
def terlik(P):
    q = (mir(P) - V(.078, -.030, 0)) @ rot(0, 0, 6); y, z = q[..., 1], q[..., 2]; h = .012 + .038 * smoothstep(-.03, .07, y); d = smax(ellipsoid(q, (0, -.005, .03), (.042, .108, .3)), np.abs(z - h) - .0085, .006); d = smin(d, cone(q, (0, .068, .044), (0, .060, .006), .020, .013), .012); up = smax(np.abs(ellipsoid(q, (0, -.050, .036), (.043, .070, .030))) - .004, np.maximum(np.maximum(.026 - z, y + .008), -.098 - y), .004); return smin(d, up, .004)
def ponpon(P): q = (mir(P) - V(.078, -.030, 0)) @ rot(0, 0, 6); return tuy(q, [(-.012, -.062, .078), (.012, -.062, .078)], [.030, .030], 1.0)
# ---------- boyalar
yuz_b = ten("E6B08E", None, [(1, (.108, -.140, 1.104), .040, .85, "D8566A"), (0, (0, -.250, 1.148), .026, .35, "CF6A5C"), (1, (.066, -.168, 1.222), .030, .55, "8FA9C4"), (1, (.066, -.170, 1.155), .022, .35, "B27C78"), (0, (-.060, -.176, 1.092), .0062, 1.3, "3E1E18"), (0, (0, -.05, .82), .07, .35, "D98C70")])
def sac_b(P, N, K): Q = P - V(0, 0, K.DZ); r = -ellipsoid(Q, (0, -.170, 1.110), (.150, .170, .190)); w = np.clip(smoothstep(-.050, -.012, r) * (Q[:, 1] < -.02) * .75, 0, 1)[:, None]; return 1 - w * (1 - np.array((.42, .34, .30)))
def leo_b(P, N, K): c = np.ones((len(P), 3)); ln = P[:, 0] + .02 - (.715 - P[:, 2]) * .22; k = (np.abs(ln - .012) < .0045) & (P[:, 1] < 0) & (P[:, 2] < .72); c[k] = (.55, .20, .22); return c
A = K.parca
A("kafa", head, (-.24, -.30, .66), (.24, .24, 1.42), .0030, "kafa", 6400, lambda: H.clay("m_ten"), yuz_b, True, w=lambda P, bw: (lambda k: dict(kafa=k, gogus=1 - k))(smoothstep(.86 + D, .95 + D, P[:, 2])), uv="dikis", uvk=1.5, gizli=lambda P, N: (P[:, 2] < .86) & (P[:, 1] > -.02) | (P[:, 2] - D > 1.30) & (P[:, 1] > -.06))
A("kulak", kulaklar, (.12, -.06, 1.07), (.20, .07, 1.19), .0018, "kafa", 700, lambda: H.clay("m_ten2", fp=0), ten("E0A07E", None), True, ayna=True, uvk=1.0, ext=.004)
A("sac", hair, (-.30, -.25, .96), (.30, .32, 1.64), .0032, "kafa", 7600, lambda: sac_mat("m_sac", "C08A3C", "F0CC78", (150, 150, 9)), sac_b, True, uv="dikis", ext=.008, gizli=lambda P, N: ellipsoid(P - V(0, 0, D), (0, .02, 1.19), (.170, .165, .185)) < 0)
A("teller", sac_tel, (-.24, -.20, 1.30), (.24, .10, 1.66), .0020, "kafa", 1500, lambda: sac_mat("m_tel", "C8944A", "F6DA92", (150, 150, 9)), None, True, ext=.004)
K.yuz_parcalari(brow, lambda: H.clay("m_kas", .6, 0, False, col("5E3420")))
A("sabahlik", robe, (-.32, -.30, .15), (.32, .30, 1.04), .0036, "govde", 7000, lambda: H.cloth("m_leo", "leopar", tile=.40, attr=True, rough=.62, wv=.22), leo_b, w="etekli", uv="dikis", dikis=lambda A_, B_, m: (A_[2] - .185) * (B_[2] - .185) < 0, ext=.007)
A("kusak", kusak, (-.19, -.23, .50), (.19, .16, .82), .0024, "govde", 2200, lambda: saten("m_kusak", "8E2440"), None, w="govde")
A("yaka", yaka, (-.24, -.22, .70), (.24, .19, 1.07), .0026, "govde", 3800, lambda: kurk_mat("m_kurk", "D9688A", "F7C3CE"), None, w="gogus", ext=.008)
A("kol", sleeve, (.07, -.18, .55), (.50, .13, 1.03), .0032, "govde", 1300, lambda: H.cloth("m_leo2", "leopar", tile=.40, attr=True, rough=.62, wv=.22), None, ayna=True, w="kol", uv="kol")
A("manset", manset, (.24, -.20, .52), (.52, .10, .80), .0026, "govde", 1500, lambda: kurk_mat("m_kurk2", "D9688A", "F7C3CE"), None, ayna=True, w="kol", ext=.008)
A("el", lambda P: el(P, K, .010), (.30, -.22, .36), (.58, .06, .74), .0020, "govde", 1300, lambda: H.clay("m_el"), el_boyasi("E6B08E", "D9846C", "B5223A"), ayna=True, w="el", uvk=1.25, ao=False, ext=.004)
A("etektuy", etek_tuy, (-.31, -.29, .13), (.31, .29, .25), .0030, "govde", 2400, lambda: kurk_mat("m_kurk3", "D9688A", "F7C3CE"), None, w=lambda P, bw: dict(etek=np.ones(len(P))), ext=.008)
A("bacak", bacak, (-.14, -.06, .06), (.14, .10, .36), .0030, "govde", 560, lambda: H.clay("m_bacak", attr=False, base=col("DDA583")), None, w="ayak", ao=False)
A("ayak", ayak, (-.14, -.16, .0), (.14, .09, .15), .0024, "govde", 700, lambda: H.clay("m_ayak", attr=False, base=col("E0A584")), None, w="ayak", ao=False, ext=.004)
A("terlik", terlik, (-.15, -.17, -.01), (.15, .10, .10), .0020, "govde", 1100, lambda: saten("m_terlik", "D85C82"), None, w="ayak", ao=False, ext=.004)
A("ponpon", ponpon, (-.17, -.17, .03), (.17, -.03, .15), .0024, "govde", 900, lambda: kurk_mat("m_kurk4", "D9688A", "FAD3DA"), None, w="ayak", ao=False)
def susler(K):
    z = D; g = []; ince = "D8C48A"
    for s in (-1, 1):                                                       # kedi gozu gozluk
        pts = []
        for t in np.linspace(0, 2 * math.pi, 34, endpoint=False):
            cx, cy = math.cos(t), math.sin(t); rx, rz = .054, .043 + .006 * max(cy, 0); kk = max(0, cx) ** 3 * max(0, cy + .25); px = .067 + rx * cx + .020 * kk; pz = 1.186 + rz * cy + .026 * kk; pts.append((s * px, -.198 + .55 * max(0, px - .085) ** 1.35 * 3.2, pz + z))
        g.append(boru(pts, .0056, "7A1F38", 7, True)); g.append(boncuk((s * .137, -.142, 1.236 + z), .0060, "F6E3A8", 8, 5)); g.append(boru([(s * .134, -.142, 1.224 + z), (s * .150, -.090, 1.200 + z), (s * .158, -.020, 1.180 + z), (s * .160, .020, 1.172 + z)], .0040, "7A1F38", 6))
        zc = curve_pts([(s * .148, -.075, 1.190 + z), (s * .176, -.060, 1.085 + z), (s * .148, -.066, 1.000 + z), (s * .112, -.040, .905 + z)], 18); g.append(boru(zc, .0016, "C9A24A", 5))
        for i, p in enumerate(zc): g.append(boncuk(p, .0042 if i % 3 else .0060, ince if i % 3 else "F4EBDD", 6, 4))
    g.append(boru([(-.018, -.200, 1.196 + z), (0, -.206, 1.204 + z), (.018, -.200, 1.196 + z)], .0046, "7A1F38", 7)); gz = birlestir(g, "gozluk")
    k = []
    for s in (-1, 1): k += [boncuk((s * .156, -.004, 1.060 + z), .0075, "E8B23C", 10, 6), boru([(s * .156 + .021 * math.cos(t), -.004, 1.030 + z + .024 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], .0042, "E8B23C", 7, True), boncuk((s * .156, -.006, .996 + z), .0115, "F6EFE2", 10, 7)]
    kp = birlestir(k, "kupe"); inci = []
    for i in range(19):
        t = (i / 18 - .5) * 1.9; x = .098 * math.sin(t); y0 = .012 - .088 * math.cos(t); zz = .868 + D * 1.0 + .052 * (1 - math.cos(t)) ; pp = np.array([[x, yy, zz] for yy in np.linspace(-.20, .06, 240)], np.float32) - V(0, 0, D); d = head(pp); i0 = int(np.argmax(d < .0065));
        if d.min() > .0065: continue
        inci.append(boncuk((x, float(pp[i0, 1]), zz), .0098 - .0022 * abs(t) / 1.25, "F6EFE2", 9, 6))
    return [(gz, .25), (kp, .25), (birlestir(inci, "inci"), .22)]
K.susler = susler; K.sus_w = ["kafa", lambda P, bw: dict(ucu_L=(P[:, 0] > 0).astype(float), ucu_R=(P[:, 0] <= 0).astype(float)), "gogus"]
