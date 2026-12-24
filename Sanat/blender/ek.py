"""Kapi zinciri ve yoneticinin ayagi: tepe renkli, kucuk iki parca."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipucu as IP
from ipucu import *
from mathutils import Matrix
sc = reset(); D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Ipucu")
def vcol(o, c, amt=.18):
    P = get_co(o); set_col(o, np.clip(np.array(col(c)) * (1 - amt + 2 * amt * vnoise(P, 60, 5))[:, None] if False else np.tile(np.array(col(c)), (len(P), 1)) * (1 + amt * np.sin(P[:, 0] * 90 + P[:, 2] * 130))[:, None], 0, 1)); o.data.materials.clear(); return o
mt = bpy.data.materials.new("M_ek"); M = palette_mats()
# zincir: orijin kapi kenari, +x yonunde .58 m, hafif sarkik
obs = []; N = 17; L = .58
for i in range(N):
    t = (i + .5) / N; x = t * L; z = -.05 * math.sin(math.pi * t); pts = [(.026 * math.cos(a) * (1 if True else 0), .011 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; pts.append(pts[0]); o = pipe("z", pts, .0042, M["pirinc"], 8, 24); o.rotation_euler = (math.radians(90 * (i % 2)), math.radians(-math.cos(math.pi * t) * -15), 0); o.location = (x, 0, z); active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); obs.append(vcol(o, "C79A45", .1))
z = join(obs, "EK_zincir")
# ayak: bagcikli ayakkabi, bordo corap, duble pacali gri kumas pantolon. Bacak kameranin altina kadar uzanir (burun +Y: iceri bakar)
SH = lambda P: shoe(P * np.array((1, -1, 1)), L=.158, W=.057, topz=.082, vamp=.34)
def ayakkabi(P):
    d = SH(P); x, y, z_ = P[..., 0], P[..., 1], P[..., 2]
    return d - .0016 * np.exp(-((y - .085 - .9 * x * x / .05) / .004) ** 2) * (z_ > .02)            # burun dikisi
a = sdf_obj("a", ayakkabi, (-.085, -.18, -.004), (.085, .18, .13), .0030, 3000, mt, lambda P, N: np.where((P[:, 2] < .0145)[:, None], col("120D0B"), np.where((P[:, 2] < .019)[:, None], col("8C6A44"), np.tile(col("2C1A14"), (len(P), 1)) * (1 + .5 * np.clip(N[:, 2], 0, 1) * np.exp(-((P[:, 1] - .11) / .04) ** 2))[:, None])))
bag = []
for k in range(4):
    yy = .048 - k * .017; zz = .060 + k * .0075
    b = pipe("bag", [(-.020, yy, zz), (-.008, yy - .003, zz + .0065), (.008, yy - .006, zz + .0065), (.020, yy - .009, zz)], .0026, M["siyah"], 8, 8); active(b); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); apply_mod(b, "DECIMATE", ratio=.12); bag.append(vcol(b, "D8C7A6", .05))
def corap(P):
    d = tube(P, [(0, -.045, .05), (-.008, -.075, .085), (-.030, -.19, .108)], [.043, .041, .040], .03); return d - .0012 * np.sin(np.arctan2(P[..., 0], P[..., 1] + .08) * 26)
c = sdf_obj("c", corap, (-.10, -.26, .02), (.08, .02, .18), .0034, 1000, mt, lambda P, N: np.where((np.mod(P[:, 2] - .5 * P[:, 1], .030) < .008)[:, None], col("C9A25E"), np.tile(col("7A2E33"), (len(P), 1))))
BP = curve_pts([(-.030, -.165, .105), (-.040, -.30, .118), (-.045, -.62, .165), (-.030, -.98, .235), (.000, -1.45, .300), (.040, -2.05, .37), (.080, -2.85, .44)], 60); BR = np.interp(np.linspace(0, 1, len(BP)), [0, .10, .30, .42, .55, .75, 1], [.062, .063, .074, .080, .088, .100, .112])
_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(BP, axis=0), axis=1))]
def bacak_uv(P):
    """eksen boyunca s, cevre acisi, eksene uzaklik, yaricap"""
    sh = P.shape[:-1]; Q = P.reshape(-1, 3).astype(np.float64); best = np.full(len(Q), 9.); s = np.zeros(len(Q)); r = np.zeros(len(Q)); an = np.zeros(len(Q))
    for k in range(len(BP) - 1):
        ba = BP[k + 1] - BP[k]; l2 = ba @ ba; h = np.clip((Q - BP[k]) @ ba / l2, 0 if k else -.6, 1); v = Q - BP[k] - h[:, None] * ba; d = np.linalg.norm(v, axis=1); m = d < best
        t = ba / np.sqrt(l2); yan = np.cross(t, (0, 0, 1)); yan /= np.linalg.norm(yan); ust = np.cross(yan, t)
        best[m] = d[m]; s[m] = _s[k] + h[m] * np.sqrt(l2); r[m] = BR[k] + (BR[k + 1] - BR[k]) * np.clip(h[m], 0, 1); an[m] = np.arctan2(v[m] @ yan, v[m] @ ust)
    return s.reshape(sh), an.reshape(sh), best.reshape(sh), r.reshape(sh)
def kirisik(s, an, P):
    b = .0085 * np.exp(-((s - .12) / .13) ** 2) * np.sin(s * 88 + 2.2 * np.sin(an + .6) + 1.5 * vnoise(P, 9, 3))                 # paca ustunde yigilma
    d = .0110 * np.exp(-((s - .93) / .16) ** 2) * np.sin(s * 62 + 2.6 * np.cos(an - .4)) * (.35 + .65 * np.abs(np.sin(an * .5)))  # diz
    e = .0085 * vnoise(P * np.array((1., .45, 1.)), 6, 7)
    ut = .0075 * np.exp(-(an / .13) ** 2) * np.clip((s - .1) / .2, 0, 1)                                                           # utu cizgisi
    return b + d + e + ut
def pantolon(P):
    s, an, d, r = bacak_uv(P); g = d - r * (1 + .05 * np.cos(2 * an)) - kirisik(s, an, P)
    dub = np.clip(1 - np.abs(s - .022) / .030, 0, 1); g = g - .0050 * smoothstep(0, .25, dub); g = smax(g, -(s + .004), .004)   # duble paca
    ic = d - (r - .010); return smax(g, -np.maximum(ic, s - .05), .003)
def pan_col(P, N):
    s, an, d, r = bacak_uv(P); k = kirisik(s, an, P); base = np.tile(np.array(col("6B6A72")), (len(P), 1))
    dik = np.exp(-((np.abs(an) - 1.6) / .022) ** 2); g = np.clip(.88 + 24 * k, .55, 1.18) * (1 - .45 * dik) * np.where(np.abs(s - .054) < .004, .55, 1) * (1 + .05 * vnoise(P, 24, 2)); return np.clip(base * g[:, None], 0, 1)
p = sdf_obj("p", pantolon, (-.13, -2.95, .03), (.27, -.03, .62), .0078, 9000, mt, pan_col)
for o in [a] + bag:                       # ayak disa doner, burun hafif kalkik: kapiyi topuk ve yan taraf tutar
    o.data.transform(Matrix.Translation((0, -.06, .0)) @ Matrix.Rotation(math.radians(-38), 4, 'Z') @ Matrix.Rotation(math.radians(9), 4, 'X') @ Matrix.Scale(1.18, 4) @ Matrix.Translation((0, .06, 0)))
q = join([a, c, p] + bag, "EK_ayak")
# hasir tabure: tornali ayak, iki sira cita, orgu oturak (borek tepsisinin alti)
TH = .44; ob = []
for sx in (-1, 1):
    for sy in (-1, 1):
        l = lathe("tay", [(.0, 0), (.016, 0), (.019, .02), (.015, .06), (.021, .13), (.023, .20), (.017, .24), (.024, .27), (.022, .36), (.024, .445), (.020, .452), (0, .452)], (0, 0, 0), M["mese"], 20); l.rotation_euler = (sy * .075, -sx * .075, 0); l.location = (sx * .150, sy * .150, 0); active(l); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); ob.append(vcol(l, "8A5632", .10))
for h, w in ((.115, .142), (.255, .132)):
    for k in range(4):
        c_, s_ = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2); hh = h + (.03 if k % 2 else 0); pts = [(c_ * a_ - s_ * w, s_ * a_ + c_ * w, hh) for a_ in np.linspace(-w, w, 7)]; r = pipe("cita", pts, .0095, M["mese"], 10, 6); active(r); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); ob.append(vcol(r, "9A6238", .10))
def orgu(P):
    x, y, zz = P[..., 0], P[..., 1], P[..., 2] - .415; q_ = np.stack([np.abs(x) - .150, np.abs(y) - .150, np.abs(zz + .10 * (x * x + y * y) - .0) - .012], -1); d = np.linalg.norm(np.maximum(q_, 0), axis=-1) + np.minimum(q_.max(-1), 0) - .014
    u = np.where(np.abs(x) > np.abs(y), y, x); return d - .0028 * np.abs(np.sin(u * math.pi / .0125))
ot = sdf_obj("ot", orgu, (-.19, -.19, .36), (.19, .19, .46), .0032, 3600, mt, lambda P, N: (np.tile(col("C9A25E"), (len(P), 1)) * (.62 + .46 * np.abs(np.sin(np.where(np.abs(P[:, 0]) > np.abs(P[:, 1]), P[:, 1], P[:, 0]) * math.pi / .0125)))[:, None] * (1 - .35 * np.exp(-((np.abs(P[:, 0]) - np.abs(P[:, 1])) / .006) ** 2))[:, None])); ob.append(ot)
tb = join(ob, "EK_tabure")
for o in (z, q, tb):
    o.data.materials.clear(); o.data.materials.append(mt); [setattr(k, "material_index", 0) for k in o.data.polygons]; o.data.shade_smooth()
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    o.data.uv_layers.new(name="UVMap")
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (z, q, tb)]; bpy.ops.export_scene.fbx(filepath=f"{D}/Ekler.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', bake_anim=False, colors_type='LINEAR'); log("ek bitti", len(z.data.polygons), len(q.data.polygons), len(tb.data.polygons))
