"""Ogrenci Kaan, 8 numara: kivircik sac bulutu, boynunda kulaklik, dev kapusonlu, sort, tek tek corap."""
from kisi import *
D = .195; s_ = 1.18; SH = np.array((.172, .006, 1.000)); EL = SH + np.array((.13, -.004, -.154)) * s_; WR = EL + np.array((.084, -.05, -.138)) * s_
K = Kisi("kaan", D, SH, EL, WR, els=1.02, ele=.92, tirnak=0, dk=.92, ag=.95, dudak="C06E62", kapak_boya="DDA17E", kapak_egim=-6, IRIS=("4A3020", "9A6A38"), MC=1.050,
         kemik=dict(kalca=.62, govde=.72, gogus=.90, kafa=.92 + D, etek=.62, bacak=(.080, .012, .54), ayak=(.080, .012, .10)), govde_z=(.64, .78, .82, .98), ucu=((.046, -.140, 1.000), "gogus"), kas_yer=(.066, -.166, 1.250))
def head(P, detail=True):
    M = mir(P); d = ellipsoid(P, (0, .012, 1.205), (.158, .170, .176)); d = smin(d, ellipsoid(P, (0, -.014, 1.090), (.134, .138, .114)), .08); d = smin(d, sphere(M, (.088, -.098, 1.104), .050), .045); d = smin(d, ellipsoid(P, (0, -.128, 1.000), (.038, .034, .032)), .045); d = smin(d, cone(P, (0, .012, 1.02), (0, .012, .80), .062, .062), .035); d = smin(d, cone(P, (0, -.050, .945), (0, -.048, .925), .013, .012), .02)
    d = smin(d, cone(M, (.022, -.162, 1.240), (.098, -.128, 1.246), .013, .010), .035); d = ssub(d, ellipsoid(M, (.066, -.180, 1.190), (.047, .036, .036)), .032); d = smin(d, ellipsoid(P, (0, -.134, 1.056), (.066, .044, .038)), .035)
    n = cone(P, (0, -.156, 1.222), (0, -.208, 1.152), .014, .022); n = smin(n, ellipsoid(P, (0, -.218, 1.140), (.030, .028, .026)), .025); n = smin(n, sphere(M, (.026, -.190, 1.128), .0165), .016); d = smin(d, n, .020); d = ssub(d, sphere(M, (.014, -.214, 1.108), .0078), .009)
    if detail:
        for pts, r, k in (([(.044, -.188, 1.114), (.066, -.180, 1.086)], [.003, .004], .013), ([(.036, -.184, 1.154), (.066, -.178, 1.141), (.094, -.156, 1.152)], [.003, .0050, .003], .012), ([(0, -.186, 1.100), (0, -.184, 1.080)], [.0045, .003], .009)): d = ssub(d, tube(M, pts, r), k)
        d = smin(d, sphere(P, (-.090, -.150, 1.066), .006), .006); d = smin(d, sphere(P, (.040, -.150, 1.290), .0055), .006)       # sivilce
    return d
K.head = head
kulaklar = lambda P: kulak(mir(P), (.148, .010, 1.130), 1.18, 34)
# --- bukle bulutu: kafa derisine dagitilmis yuvarlanan bukleler
_r = np.random.RandomState(21); bukle = []; N_ = 230
for i in range(N_):
    zt = 1 - (i + .5) / N_ * 1.32; ph = i * 2.39996; r = math.sqrt(max(0, 1 - zt * zt)); n = np.array((r * math.sin(ph), -r * math.cos(ph), zt))
    if n[1] < -.30 and n[2] < .40: continue                                 # yuz acik
    if n[2] < -.10 and n[1] < .15: continue                                 # kulak onu
    c = np.array((0, .022, 1.225)) + n * np.array((.186, .192, .192)) * (1.0 + .10 * _r.rand()); ax = Vector(n + (_r.rand(3) - .5) * 1.1).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); R0 = .020 + .013 * _r.rand(); q0 = _r.rand() * 6; tur = 1.5 + .5 * _r.rand(); yon = 1 if _r.rand() > .5 else -1
    pts = [c + np.array((u * math.cos(q0 + yon * t) + w * math.sin(q0 + yon * t))) * R0 * (1.10 - .72 * t / (tur * 6.283)) + np.array(ax) * (.030 * t / (tur * 6.283) - .008) for t in np.linspace(0, tur * 6.283, 13)]; bukle.append(tel(pts, (.0125 + .0045 * _r.rand()) * np.interp(np.linspace(0, 1, 13), [0, .2, .8, 1], [.55, 1, .95, .35])))
def hair(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = ellipsoid(P, (0, .026, 1.225), (.178, .180, .182)); d = smax(d, -ellipsoid(P, (0, -.185, 1.105), (.152, .175, .180)), .02); d = smax(d, 1.075 - z, .02); d = d - .006 * vnoise(P, 24, 3); e = yerel(P, bukle, .0022); return smin(d, e, .006)
def brow(P): pts = curve_pts([(.024, -.180, 1.246), (.054, -.182, 1.262), (.090, -.158, 1.260), (.118, -.128, 1.240)], 15); d = tube(P, pts, np.interp(np.linspace(0, 1, len(pts)), [0, .25, .7, 1], [.0070, .0105, .0085, .0035]), .004); return d - .0012 * np.sin(P[..., 0] * 560 + P[..., 2] * 480 + 3 * vnoise(P, 40, 2))
# ---------- govde
def core(P):
    d = ellipsoid(P, (0, .010, .950), (.158, .115, .130)); d = smin(d, ellipsoid(P, (0, .004, .800), (.140, .108, .140)), .10); return smin(d, cone(P, (-.145, .008, 1.010), (.145, .008, 1.010), .054, .054), .05)
def hoodie(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = smin(core(P) - .026, ellipsoid(P, (0, .004, .765), (.196, .160, .130)), .08); kat = smoothstep(.93, .80, z) * smoothstep(.655, .70, z); d = d - .0100 * kat * np.sin(z * 62 + 3.2 * vnoise(P, 4.5, 1) + 2.0 * np.abs(x) * 6) - .006 * vnoise(P, 8, 9) - .0028 * vnoise(P, 19, 4); d = smax(d, np.maximum(z - 1.060, .650 - z), .016)
    lb = smax(np.abs(np.sqrt((x / 1.10) ** 2 + (y / .90) ** 2) - .166) - .020, np.abs(z - .650) - .032, .012); lb = lb - .0028 * np.sin(np.arctan2(x, -y) * 62); d = smin(d, lb, .030)                      # lastikli etek
    bx_ = np.maximum(np.abs(x) - .098 + .30 * np.maximum(z - .735, 0), np.abs(z - .742) - .052); d = np.where(y < 0, smin(d, smax(d - .0125, bx_, .010), .004), d)              # kanguru cep
    return smax(d, -smax(np.sqrt((x / 1.1) ** 2 + (y / .9) ** 2) - .132, z - .640, .01), .008)
def kapuson(P):
    M = mir(P); c = curve_pts([(0, -.128, 1.018), (.066, -.118, 1.048), (.124, -.040, 1.092), (.128, .060, 1.100), (.070, .140, 1.080), (0, .158, 1.070)], 20); d = tube(M, c, np.interp(np.linspace(0, 1, len(c)), [0, .3, .6, 1], [.030, .040, .052, .056]), .02); d = smin(d, ellipsoid(P, (0, .150, 1.020), (.130, .070, .092)), .06); d = d - .0065 * np.sin(np.arctan2(P[..., 0], P[..., 1]) * 7 + 22 * P[..., 2] + 2 * vnoise(P, 7, 3)) - .004 * vnoise(P, 15, 6); ic_ = tube(M, c, np.interp(np.linspace(0, 1, len(c)), [0, .3, .6, 1], [.012, .018, .026, .028]), .02); d = ssub(d, cone(P, (0, .006, .98), (0, .010, 1.16), .078, .092), .016); return d
def baski(P): return None
def sleeve(P): return yen(P, K, (.070, .070, .062), .0095, .16, .046, (.0130, .022), lambda P, u, t: u - .006 * np.sin(t * 74 + 4 * vnoise(P, 6, 2)) * smoothstep(.10, .24, t))
def sort(P):
    M = mir(P); x, y, z = M[..., 0], M[..., 1], M[..., 2]; d = smin(ellipsoid(P, (0, .006, .640), (.158, .128, .070)), cone(M, (.082, .008, .600), (.098, .006, .420), .082, .096), .04); d = d - .0085 * np.sin(np.arctan2(x - .09, y) * 5 + 1.5 * vnoise(P, 6, 5)) * smoothstep(.60, .42, z) - .004 * vnoise(P, 12, 7); d = smax(d, .395 - z, .008); return smax(d, -smax(cone(M, (.095, .006, .50), (.100, .006, .30), .072, .084), z - .46, .02), .008)
def bacak(P): M = mir(P); d = cone(M, (.088, .010, .50), (.084, .012, .330), .052, .044); d = smin(d, ellipsoid(M, (.085, -.022, .345), (.036, .032, .042)), .02); d = smin(d, cone(M, (.084, .012, .33), (.080, .012, .110), .044, .034), .02); return smin(d, ellipsoid(M, (.084, .036, .245), (.036, .036, .080)), .03)
def corap(P): M = mir(P); q = (M - V(.088, -.042, 0)) @ rot(0, 0, 10); d = smin(ellipsoid(q, (0, -.010, .052), (.042, .098, .036)), cone(M, (.080, .012, .215), (.082, .010, .060), .043, .043), .03); z = P[..., 2]; d = d - .0030 * np.sin(z * 150 + 5 * vnoise(P, 9, 3)) * smoothstep(.20, .10, z) - .0018 * np.sin(np.arctan2(M[..., 0] - .08, M[..., 1] - .012) * 24) * (z > .19); return smax(d, z - .222, .006)
def terlik(P):
    q = (mir(P) - V(.088, -.042, 0)) @ rot(0, 0, 10); y, z = q[..., 1], q[..., 2]; d = smax(ellipsoid(q, (0, 0, .02), (.062, .134, .3)), np.abs(z - .014) - .014 - .004 * smoothstep(-.02, .1, y), .007); d = d + .0022 * (np.sin(y * 260) > .3) * (np.abs(z - .014) < .009); up = smax(np.abs(ellipsoid(q, (0, -.030, .034), (.056, .200, .052))) - .0075, np.maximum(.020 - z, np.abs(y + .034) - .040 - .012 * (z > .05)), .006); return smin(d, up, .005)
def kulaklik(P):
    M = mir(P); b = curve_pts([(0, .236, 1.122), (.104, .204, 1.150), (.178, .096, 1.160), (.184, -.030, 1.136), (.160, -.118, 1.090)], 16); d = tube(M, b, np.interp(np.linspace(0, 1, len(b)), [0, .7, 1], [.0135, .0135, .0100]), .004)
    q = (M - V(.124, -.158, 1.052)) @ rot(-72, 14, 34); c = np.hypot(q[..., 0], q[..., 1]); k = smax(c - .058, np.abs(q[..., 2]) - .019, .008); k = smin(k, np.sqrt((c - .040) ** 2 + (q[..., 2] + .020) ** 2) - .0155, .004); k = ssub(k, np.maximum(np.abs(c - .030) - .0018, .012 - q[..., 2]), .003); k = ssub(k, np.maximum(c - .012, .015 - q[..., 2]), .003); return smin(d, k, .006)
yuz_b = ten("E3AB86", None, [(1, (.104, -.140, 1.100), .040, .45, "D77A62"), (0, (0, -.240, 1.140), .030, .45, "D0705A"), (1, (.066, -.170, 1.146), .024, .55, "A87C82"), (0, (0, -.17, 1.072), .040, .35, "A98A78"), (0, (0, -.15, .99), .036, .30, "A98A78"), (0, (-.090, -.157, 1.066), .008, .9, "D2513F"), (0, (.040, -.157, 1.290), .0075, .9, "D2513F")] + [(0, (x, y, z), .0042, .7, "B4714C") for x, y, z in ((.075, -.158, 1.122), (.092, -.148, 1.112), (.084, -.152, 1.132), (-.072, -.160, 1.124), (-.094, -.146, 1.116), (-.082, -.154, 1.134), (.020, -.222, 1.166), (-.016, -.220, 1.172), (.104, -.138, 1.128), (-.106, -.136, 1.130))])
def hoodie_b(P, N, K):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; c = np.ones((len(P), 3)); on = y < 0; T_ = np.array(col("D9A23B")); kr = np.array(col("F3E8CF")) / T_; ky = np.array(col("2C4A5E")) / T_
    def b(m, r): c[m & on] = r
    u, w = x, z - .905                                                       # gogus baskisi: uykulu yarim gunes / kahve fincani
    b(np.hypot(u, w) < .062, ky); b(np.hypot(u, w) < .056, kr); b((np.abs(u + .004) < .026 - .12 * np.maximum(-w - .0, 0)) & (w < .006) & (w > -.030), ky); b((np.abs(np.hypot(u - .026, w + .010) - .012) < .0035) & (u > .018), ky)
    for s in (-.012, 0.0, .012): b((np.abs(u + .004 - s - .003 * np.sin(w * 260)) < .0022) & (w > .014) & (w < .036), ky)
    return c
def corap_b(P, N, K): L = P[:, 0] > 0; z = P[:, 2]; c = np.where(L[:, None], np.array((1, 1, 1.)), np.array(col("B4454C")) / col("EFE6D2")); s1 = L & ((np.abs(z - .195) < .006) | (np.abs(z - .175) < .006)); c[s1] = np.array(col("2F6F8C")) / col("EFE6D2"); s2 = ~L & (np.sin(z * 210) > .55) & (z > .06); c[s2] = np.array(col("E9C25A")) / col("EFE6D2"); return c
A = K.parca; hm = lambda n: (lambda: H.cloth(n, base=col("D9A23B"), attr=True, wv=.65, wrinkle=.30, rough=.95))
A("kafa", head, (-.24, -.30, .74), (.24, .24, 1.42), .0030, "kafa", 5600, lambda: H.clay("m_ten"), yuz_b, True, w=lambda P, bw: (lambda k: dict(kafa=k, gogus=1 - k))(smoothstep(.82 + D, .92 + D, P[:, 2])), uv="dikis", uvk=1.5, gizli=lambda P, N: (P[:, 2] - D < .80) | (ellipsoid(P - V(0, 0, D), (0, .022, 1.225), (.176, .178, .180)) < 0) & (ellipsoid(P - V(0, 0, D), (0, -.185, 1.105), (.160, .185, .190)) > .01) & (P[:, 2] - D > 1.10))
A("kulak", kulaklar, (.10, -.08, 1.05), (.24, .10, 1.23), .0020, "kafa", 800, lambda: H.clay("m_ten2", fp=0), ten("E09E7C", None), True, ayna=True, ext=.004)
A("sac", hair, (-.27, -.25, 1.02), (.27, .30, 1.50), .0030, "kafa", 9500, lambda: sac_mat("m_sac", "2E1A12", "7A4A2A", (90, 90, 30)), None, True, uv="smart", ext=.008, gizli=lambda P, N: ellipsoid(P - V(0, 0, D), (0, .020, 1.215), (.160, .164, .168)) < 0)
K.yuz_parcalari(brow, lambda: sac_mat("m_kas", "2A1810", "6B4028", (60, 60, 160)))
A("kapusonlu", hoodie, (-.26, -.24, .60), (.26, .24, 1.09), .0034, "govde", 5600, hm("m_hood"), hoodie_b, w="govde", uv="dikis", ext=.008, gizli=lambda P, N: (N[:, 2] < -.6) & (P[:, 2] < .68) & (np.hypot(P[:, 0], P[:, 1]) < .13))
A("kapuson", kapuson, (-.21, -.19, .90), (.21, .25, 1.18), .0032, "govde", 3000, hm("m_kapuson"), None, w="gogus", uv="smart", ext=.007)
A("kol", sleeve, (.06, -.20, .62), (.52, .13, 1.11), .0034, "govde", 1700, hm("m_kol"), None, ayna=True, w="kol", uv="kol")
A("el", lambda P: el(P, K), (.32, -.24, .38), (.62, .08, .78), .0022, "govde", 1250, lambda: H.clay("m_el"), el_boyasi("E3AB86", "D4826A", "F2CDB6"), ayna=True, w="el", uvk=1.25, ao=False, ext=.004)
A("sort", sort, (-.24, -.17, .37), (.24, .17, .73), .0034, "govde", 2300, lambda: H.cloth("m_sort", base=col("35506E"), attr=True, wv=.35, rough=.72), lambda P, N, K: np.where(((np.abs(P[:, 0]) > .150) & (np.abs(P[:, 1]) < .022))[:, None], np.array(col("EFE6D2")) / col("35506E"), 1.0), w="bacak", uv="smart", ext=.007)
A("bacak", bacak, (-.16, -.08, .18), (.16, .10, .48), .0030, "govde", 700, lambda: H.clay("m_bacak"), lambda P, N, K: (lambda n: np.where((n > .42)[:, None], col("B98565"), col("DDA27E")))(vnoise(P * np.array((1, 1, .22)), 130, 3)), w="bacak", ao=False)
A("corap", corap, (-.16, -.17, .01), (.16, .10, .235), .0026, "govde", 900, lambda: H.cloth("m_corap", base=col("EFE6D2"), attr=True, wv=.9), corap_b, w="ayak", ao=False)
A("terlik", terlik, (-.20, -.20, -.01), (.20, .11, .10), .0022, "govde", 1200, lambda: H.clay("m_terlik", .45, 0, False, col("2B2F36")), None, w="ayak", ao=False, ext=.004)
A("kulaklik", kulaklik, (-.23, -.25, .96), (.23, .27, 1.21), .0022, "govde", 1800, lambda: H.clay("m_kulaklik", .38, 0), lambda P, N, K: (lambda M: np.where((np.linalg.norm(M - V(.124, -.158, 1.052), axis=1) < .062)[:, None], np.where((((M - V(.124, -.158, 1.052)) @ rot(-72, 14, 34))[:, 2] < -.006)[:, None], col("26282C"), col("C9413F")), col("E9E2D2")))(mir(P)), w="gogus", ext=.004)
def susler(K):
    g = []
    for s, zz in ((1, .905), (-1, .880)):
        c = curve_pts([(s * .034, -.150, 1.012), (s * .044, -.180, .975), (s * .052, -.176, zz + .02), (s * .050, -.174, zz)], 14); g.append(boru(c, .0052, "F1E7D2", 7)); g.append(boru([c[-1], c[-1] - np.array((0, 0, .020))], .0066, "B9BDC0", 8))
    return [(birlestir(g, "bagcik"), .6)]
K.susler = susler; K.sus_w = [lambda P, bw: dict(gogus=smoothstep(.985, 1.010, P[:, 2]), ucu_L=(1 - smoothstep(.985, 1.010, P[:, 2])) * (P[:, 0] > 0), ucu_R=(1 - smoothstep(.985, 1.010, P[:, 2])) * (P[:, 0] <= 0))]
