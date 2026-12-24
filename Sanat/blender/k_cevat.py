"""Cevat Bey, kacak eski yonetici: yanik ten, yana taranmis sac, alinda gunes gozlugu, hawaii gomlek, altin zincir."""
from kisi import *
D = .150; s_ = 1.12; SH = np.array((.190, .006, .958)); EL = SH + np.array((.13, -.004, -.154)) * s_; WR = EL + np.array((.084, -.05, -.138)) * s_
K = Kisi("cevat", D, SH, EL, WR, els=1.04, ele=1.02, tirnak=0, dk=.95, ag=1.05, dudak="B4604E", kapak_boya="B86C44", IRIS=("4C5A32", "A2A25A"), MC=1.046, altin_dis=True, kapak_egim=-10,
         kemik=dict(kalca=.54, govde=.68, gogus=.85, kafa=.92 + D, etek=.58, bacak=(.085, .012, .48), ayak=(.088, .012, .10)), govde_z=(.60, .74, .76, .92), ucu=((.060, -.120, .900), "gogus"), kas_yer=(.066, -.168, 1.252))
def head(P, detail=True):
    M = mir(P); d = ellipsoid(P, (0, .012, 1.210), (.162, .174, .178)); d = smin(d, ellipsoid(P, (0, -.014, 1.084), (.152, .146, .118)), .08); d = smin(d, sphere(M, (.098, -.104, 1.108), .054), .045); d = smin(d, ellipsoid(P, (0, -.142, .996), (.046, .040, .036)), .04); d = smin(d, ellipsoid(P, (0, -.066, .962), (.090, .080, .036)), .035); d = smin(d, cone(P, (0, .012, 1.02), (0, .012, .80), .074, .076), .04)
    d = smin(d, cone(M, (.020, -.166, 1.242), (.102, -.130, 1.250), .017, .012), .034); d = ssub(d, ellipsoid(M, (.066, -.182, 1.190), (.047, .036, .035)), .030); d = smin(d, ellipsoid(P, (0, -.136, 1.054), (.074, .048, .040)), .035)
    n = cone(P, (0, -.158, 1.226), (0, -.232, 1.144), .015, .024); n = smin(n, ellipsoid(P, (0, -.244, 1.136), (.026, .030, .024)), .02); n = smin(n, sphere(M, (.028, -.198, 1.124), .0180), .016); d = smin(d, n, .018); d = ssub(d, sphere(M, (.015, -.222, 1.106), .0080), .009)
    if detail:
        for pts, r, k in (([(.044, -.196, 1.120), (.080, -.182, 1.084), (.092, -.160, 1.034)], [.005, .009, .004], .013), ([(.036, -.186, 1.155), (.066, -.180, 1.142), (.095, -.156, 1.152)], [.003, .0048, .003], .012), ([(.114, -.140, 1.198), (.138, -.110, 1.214)], [.0035, .002], .010), ([(.114, -.140, 1.184), (.140, -.106, 1.182)], [.0035, .002], .010), ([(0, -.184, 1.278), (.050, -.176, 1.282), (.094, -.146, 1.274)], [.0035, .004, .002], .012), ([(0, -.196, 1.000), (0, -.192, .985)], [.006, .004], .010)): d = ssub(d, tube(M, pts, r), k)
    Q = P + V(0, 0, D); g = core(Q) + .004; d = smin(d, smax(g, P[..., 2] - .86, .03), .045); d = smin(d, ellipsoid(M, (.052, -.066, .752), (.058, .052, .048)), .03); return ssub(d, tube(P, [(0, -.128, .800), (0, -.130, .700)], [.004, .004]), .02) if detail else d
K.head = head
kulaklar = lambda P: kulak(mir(P), (.152, .014, 1.142), 1.10, 26)
tL = []
for i in range(26):                                                          # yandan yana taranan inatci teller
    t = i / 25; y0 = -.105 + .200 * t; pts = []
    for a in np.linspace(-1.12, 1.10, 13):
        r1, r2 = .172 + .002 * math.sin(i * 1.7), .190 + .0035 * (i % 2); pts.append((r1 * math.sin(a) * -1, y0 + .020 * math.sin(a * 1.6 + i * .5) - .014 * math.cos(a), 1.210 + r2 * math.cos(a) * math.sqrt(max(.2, 1 - ((y0 - .012) / .195) ** 2)) + .001 * math.sin(i)))
    tL.append(tel(np.array(pts), .0062 * np.interp(np.linspace(0, 1, 13), [0, .15, .8, 1], [.9, 1, .75, .35])))
def hair(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = ellipsoid(P, (0, .022, 1.205), (.175, .184, .180)); d = d - .0045 * np.sin((z * .9 + y * .5) * 150 + 1.5 * vnoise(P, 9, 6)) - .0018 * np.sin(z * 340 + y * 80); on = y + .055 + .35 * np.maximum(1.23 - z, 0); d = smax(d, -on, .010); d = smax(d, 1.065 - z + .10 * (y - .05), .012); d = smax(d, z - 1.285 - .05 * smoothstep(.05, .17, y), .012); d = ssub(d, ellipsoid(mir(P), (.170, .010, 1.138), (.036, .034, .058)), .010); return smin(d, yerel(P, tL, .0010), .004)
bL = [tel(curve_pts([(.004 + .040 * (i / 13), -.208 + .20 * (.040 * i / 13), 1.090 - .004 * (i / 13)), (.018 + .044 * (i / 13), -.206 + .25 * (.044 * i / 13), 1.079), (.030 + .044 * (i / 13), -.198 + .30 * (.044 * i / 13), 1.070 - .002 * (i / 13))], 6), .0040 * np.array([.5, .9, 1, 1, .8, .5, .25])) for i in range(14)]
def biyik(P): return yerel(mir(P), bL, .0008)
def brow(P): pts = curve_pts([(.020, -.186, 1.244), (.052, -.188, 1.268), (.090, -.162, 1.270), (.120, -.130, 1.246)], 15); d = tube(P, pts, np.interp(np.linspace(0, 1, len(pts)), [0, .3, .7, 1], [.0065, .0098, .0080, .003]), .004); return d - .0013 * np.sin(P[..., 0] * 600 + P[..., 2] * 420 + 3 * vnoise(P, 40, 2))
# ---------- govde
def core(P):
    d = ellipsoid(P, (0, .012, .905), (.176, .130, .125)); d = smin(d, ellipsoid(P, (0, -.030, .735), (.178, .162, .140)), .10); d = smin(d, ellipsoid(P, (0, .006, .620), (.172, .140, .090)), .07); return smin(d, cone(P, (-.155, .008, .966), (.155, .008, .966), .058, .058), .05)
def gomlek(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; f = smoothstep(.78, .58, z); d = core(P) - .016 - .022 * f - .0055 * vnoise(P, 9, 4) - .0042 * np.sin(z * 82 + 5 * vnoise(P, 6, 2) + 3 * x) - .010 * f * np.sin(np.arctan2(x, -y) * 7 + 1.2 * vnoise(P, 5, 2)); d = smax(d, np.maximum(z - 1.040, .560 - z + .02 * np.cos(np.arctan2(x, -y) * 2)), .012); d = smax(d, -smax(core(P) - .010 * f, z - .74, .02), .006) if False else d
    v = np.where(y < 0, np.abs(x) - .010 - .52 * np.maximum(z - .795, 0) - .20 * np.maximum(.62 - z, 0), .2); d = smax(d, -np.maximum(v, -(core(P) + .060)), .008); pat = np.where(y < 0, smax(np.abs(v - .012) - .011, np.abs(d + .001) - .0055, .004), .1); return smin(d, smax(pat, np.maximum(z - .93, .575 - z), .006), .004)
def yaka(P):
    M = mir(P); x, y, z = M[..., 0], M[..., 1], M[..., 2]; b = core(P) - .018; lx = .010 + .52 * np.maximum(z - .795, 0); gen = .066 * smoothstep(.850, .905, z) * (1 - .3 * smoothstep(.95, 1.02, z)); d = smax(np.abs(b - .0085) - .0062, np.maximum(np.abs(x - lx - gen * .5) - gen * .5, .860 - z), .005); d = np.where(y < .02, d, .1); d = smax(d, z - 1.030, .008); return smin(d, tube(M, curve_pts([(.112, -.030, 1.030), (.096, .045, 1.046), (0, .084, 1.052)], 10), np.linspace(.024, .026, 11), .01), .02)
def sleeve(P):
    e = SH + (EL - SH) * .80; u = tube(P, [SH, e], [.080, .086], .03); ax = (EL - SH) / np.linalg.norm(EL - SH); q = (P - V(*SH)); t = q @ V(*ax); r = np.linalg.norm(q - t[..., None] * V(*ax), axis=-1); an = np.arctan2(q[..., 1], q[..., 0]); u = u - .0060 * np.sin(an * 5 + 2 * vnoise(P, 6, 2)) * smoothstep(.05, .16, t) - .004 * vnoise(P, 11, 6); L = float(np.linalg.norm(e - SH)); u = smax(u, t - L - .03, .006); return smax(u, -smax(r - .070, L - .015 - t, .008), .005)
def kolten(P): d = tube(P, [SH + (EL - SH) * .45, EL, EL + (WR - EL) * .45, WR], [.052, .047, .046, .036], .03); return d
def pant(P):
    M = mir(P); x, y, z = M[..., 0], M[..., 1], M[..., 2]; d = smin(ellipsoid(P, (0, .006, .590), (.170, .142, .090)), cone(M, (.088, .008, .52), (.094, .010, .105), .088, .082), .04); d = d - .0070 * np.sin(z * 72 + 5 * vnoise(P, 6, 3) + 1.6 * np.arctan2(x - .09, y)) * smoothstep(.42, .15, z) - .0045 * vnoise(P, 10, 5) - .0035 * np.exp(-((x - .092) / .007) ** 2) * (y < 0) * smoothstep(.56, .48, z); return smax(d, .078 - z, .008)
def ayakkabi(P):
    q = (mir(P) - V(.094, -.050, 0)) @ rot(0, 0, 9); y, z = q[..., 1], q[..., 2]; d = smax(ellipsoid(q, (0, 0, .02), (.056, .130, .3)), np.abs(z - .009) - .009, .005); d = smin(d, smax(ellipsoid(q, (0, .075, .01), (.046, .046, .3)), np.abs(z - .012) - .012, .004), .004); up = smax(ellipsoid(q, (0, -.004, .024), (.052, .122, .060)), .016 - z, .004); up = ssub(up, ellipsoid(q, (0, .040, .080), (.036, .068, .046)), .006); d = smin(d, up, .003); d = smin(d, smax(ellipsoid(q, (0, -.040, .060), (.043, .016, .024)), -ellipsoid(q, (0, -.040, .052), (.034, .03, .018)), .003), .004); k = np.abs(np.hypot(q[..., 0] / .034, (y + .050) / .052) - 1) * .036; return ssub(d, np.maximum(k - .0018, .030 - z), .003)
def bilek(P): return cone(mir(P), (.090, .012, .16), (.092, .012, .045), .042, .040)
def _kil(P): return vnoise(P * np.array((1, 1, .35)), 200, 3)
def yuz_f(P, N, K):
    c = ten("B96A3E", None, [(1, (.106, -.145, 1.102), .044, .55, "A8472E"), (0, (0, -.268, 1.138), .034, .85, "C4432E"), (1, (.066, -.150, 1.200), .056, .50, "D89A6E"), (0, (0, -.17, 1.040), .050, .25, "7E5A48"), (0, (0, -.17, 1.33), .06, .35, "C97F50")])(P, N, K); Q = P - V(0, 0, K.DZ); kl = (Q[:, 2] < .835) & (Q[:, 1] < -.02) & (np.abs(Q[:, 0]) < .055 + .25 * np.maximum(.82 - Q[:, 2], 0)) & (_kil(P) > .20); c[kl] = col("6E3C26"); return c
A = K.parca; hw = lambda n: (lambda: H.cloth(n, "hawaii", tile=.46, attr=True, rough=.70, wv=.25))
A("kafa", head, (-.24, -.32, .615), (.24, .24, 1.42), .0030, "kafa", 6400, lambda: H.clay("m_ten"), yuz_f, True, w=lambda P, bw: (lambda k: dict(kafa=k, gogus=1 - k))(smoothstep(.83 + D, .94 + D, P[:, 2])), uv="dikis", uvk=1.4, gizli=lambda P, N: (P[:, 2] - D < .85) & (P[:, 1] > -.01))
A("kulak", kulaklar, (.10, -.08, 1.05), (.24, .10, 1.23), .0020, "kafa", 800, lambda: H.clay("m_ten2", fp=0), ten("B0623A", None), True, ayna=True, ext=.004)
A("sac", hair, (-.20, -.18, 1.04), (.20, .24, 1.42), .0022, "kafa", 4200, lambda: sac_mat("m_sac", "2A1A12", "5A3A26", (40, 210, 60)), None, True, uv="smart", ext=.005, gizli=lambda P, N: ellipsoid(P - V(0, 0, D), (0, .012, 1.206), (.160, .171, .176)) < 0)
A("biyik", biyik, (-.10, -.23, 1.05), (.10, -.15, 1.11), .0013, "kafa", 700, lambda: sac_mat("m_biyik", "22150F", "4E3222", (120, 210, 60)), None, True, w="biyik", uvk=1.2, ext=.003)
K.yuz_parcalari(brow, lambda: sac_mat("m_kas", "22150F", "5A3A26", (80, 80, 190)))
A("gomlek", gomlek, (-.28, -.27, .53), (.28, .24, 1.07), .0034, "govde", 6000, hw("m_hawaii"), None, w="govde", uv="dikis", ext=.007)
A("yaka", yaka, (-.17, -.20, .84), (.17, .14, 1.10), .0024, "govde", 1900, hw("m_hawaii2"), None, tam=True, w="gogus", uv="smart", ext=.005)
A("kol", sleeve, (.10, -.12, .76), (.40, .13, 1.07), .0030, "govde", 1100, hw("m_hawaii3"), None, ayna=True, w="kol", uv="smart")
A("kolten", kolten, (.18, -.12, .58), (.50, .07, .96), .0028, "govde", 900, lambda: H.clay("m_kolten"), lambda P, N, K: np.where((_kil(P) > .40)[:, None], col("6A3A24"), col("B96A3E")), ayna=True, w="kol", ao=False)
A("el", lambda P: el(P, K), (.32, -.24, .36), (.64, .08, .77), .0023, "govde", 1250, lambda: H.clay("m_el"), el_boyasi("B96A3E", "A04E36", "E0A98A"), ayna=True, w="el", uvk=1.25, ao=False, ext=.004)
A("pantolon", pant, (-.22, -.17, .06), (.22, .18, .69), .0034, "govde", 2600, lambda: H.cloth("m_keten", base=col("E9DFCB"), attr=True, wv=.7, wrinkle=.6), None, w="bacak", uv="smart", gizli=lambda P, N: P[:, 2] > .62)
A("bilek", bilek, (-.15, -.05, .03), (.15, .07, .17), .0030, "govde", 220, lambda: H.clay("m_bilek", attr=False, base=col("AE623A")), None, w="ayak", ao=False)
A("ayakkabi", ayakkabi, (-.19, -.20, -.01), (.19, .11, .11), .0022, "govde", 1500, lambda: deri("m_mokasen", "8A4A26"), None, w="ayak", ao=False, ext=.004)
def susler(K):
    z = D; g = []
    for s in (-1, 1):                                                        # alina kaldirilmis gunes gozlugu
        c = np.array((s * .064, -.176, 1.326 + z)); nn = Vector((s * .26, -1, .52)).normalized(); u = Vector((1, 0, 0)); u = (u - u.dot(nn) * nn).normalized(); w = nn.cross(u); w = -w if w.z < 0 else w; pts = [Vector(c) + u * (.049 * math.copysign(abs(math.cos(t)) ** .8, math.cos(t))) + w * (.034 * math.copysign(abs(math.sin(t)) ** .75, math.sin(t)) + .006 * math.cos(t) * s) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]; g.append(boru(pts, .0050, "1E1A18", 7, True)); vs = [Vector(c) + nn * .007] + [Vector(c) + (p - Vector(c)) * .97 + nn * .001 for p in pts]; fs = [(0, 1 + i, 1 + (i + 1) % 26) for i in range(26)]; cs = [np.array(col("3A3F46"))] + [np.array(col("0E0F12")) * (1 + 3.2 * max(0, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]; g.append(_cam(vs, fs, cs)); g.append(boru([(s * .110, -.150, 1.326 + z), (s * .150, -.090, 1.290 + z), (s * .168, .0, 1.225 + z), (s * .166, .030, 1.198 + z)], .0040, "1E1A18", 6))
    g.append(boru([(-.018, -.196, 1.328 + z), (0, -.201, 1.334 + z), (.018, -.196, 1.328 + z)], .0046, "1E1A18", 7)); gz = birlestir(g, "gunes"); zc = []
    fn = lambda P: np.minimum(K.P["kafa"]["fn"](P), 9)
    for i in range(35):
        t = i / 34 * 2 - 1; x = .088 * math.sin(t * 1.35) / math.sin(1.35); zz = .842 + .115 * abs(t) ** 1.7; p, n = yuzeye(fn, x, zz, -.35); zc.append(p + n * .0035)
    zn = [boncuk(p, .0052, "E8B23C", 7, 5) for p in zc]; o = zc[17]; zn += [pul(o + Vector((0, -.004, -.022)), (0, -1, .1), .0185, "E8B23C", ((0, .004), (.55, .004), (.64, .002), (.88, .002), (1, .0035), (1.02, -.001)), 18, (1.2, 1.1, .6, .7, 1.1, .7))]
    d = []
    for zz in (.735, .690, .645): p, n = yuzeye(gomlek, .020, zz); d.append(pul(p + n * .001, n, .0085, "F1E7D2", ((0, .0022), (.5, .0022), (.75, .0036), (1, .002), (1.02, -.001)), 12, (.6, .75, 1.1, .9, .6)))
    ax = Vector(WR - EL).normalized(); c0 = Vector(EL + (WR - EL) * .86); u = ax.orthogonal().normalized(); w = ax.cross(u); sa = [boru([c0 + (u * math.cos(t) + w * math.sin(t)) * .042 for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], .0072, "D9A93E", 7, True)]; no = Vector((.55, -.75, .35)); no = (no - no.dot(ax) * ax).normalized(); sa.append(pul(c0 + no * .046, no, .024, "E8B23C", ((0, .0065), (.72, .0065), (.78, .0095), (1.0, .0080), (1.05, -.004)), 20, (6, 1.3, 1.2, 1, .7)))
    return [(gz, .12), (birlestir(zn, "zincir"), .22), (birlestir(d, "dugme"), .3), (birlestir(sa, "saat"), .22)]
def _cam(vs, fs, cs): from kisi import _ob as f; return f("cam", vs, fs, cs)
K.susler = susler; K.sus_w = ["kafa", "gogus", "govde", lambda P, bw: dict(onkol_L=np.ones(len(P)))]
