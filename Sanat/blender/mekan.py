"""Sahanlik + kapi + hol: model ve malzemeler. Kapi duzlemi y=0, sahanlik y<0 (kamera tarafi), ev ici y>0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_high as H
FONT = "/System/Library/Fonts/Supplemental/"
RNG = np.random.RandomState(5)

# ------------------------------------------------------------ geometri yardimcilari
def bx(name, c, s, mat, bev=.004, seg=2, rot_=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if bev: apply_mod(o, 'BEVEL', width=bev, segments=seg, limit_method='NONE', harden_normals=False)
    if rot_: o.rotation_euler = [math.radians(a) for a in rot_]
    o.location = c; o.data.materials.append(mat); o.data.shade_smooth(); apply_mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); return o

def lathe(name, prof, c, mat, S=24, axis='Z', close=False):
    vs, fs = [], []
    for r, h in prof:
        for k in range(S): t = k / S * 2 * math.pi; vs.append((r * math.cos(t), r * math.sin(t), h))
    for i in range(len(prof) - 1):
        for k in range(S): fs.append((i * S + k, i * S + (k + 1) % S, (i + 1) * S + (k + 1) % S, (i + 1) * S + k))
    if close: fs += [tuple(range(S))[::-1], tuple(range((len(prof) - 1) * S, len(prof) * S))]
    o = make_obj(name, np.array(vs), fs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
    if axis == 'Y': o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, 0)
    o.location = c; o.data.materials.append(mat); return o

def pipe(name, pts, r, mat, S=12, smooth_n=0, taper=None):
    P = np.array(pts, float) if not smooth_n else curve_pts(pts, smooth_n); vs, fs = [], []; n = len(P); up = None
    for i in range(n):
        d = Vector(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = d.orthogonal().normalized() if up is None else (up - up.dot(d) * d).normalized(); up = u; w = d.cross(u); rr = r * (taper[min(i, len(taper) - 1)] if taper is not None else 1)
        for k in range(S): t = k / S * 2 * math.pi; vs.append(Vector(P[i]) + (u * math.cos(t) + w * math.sin(t)) * rr)
    for i in range(n - 1):
        for k in range(S): fs.append((i * S + k, i * S + (k + 1) % S, (i + 1) * S + (k + 1) % S, (i + 1) * S + k))
    fs += [tuple(range(S))[::-1], tuple(range((n - 1) * S, n * S))]
    o = make_obj(name, np.array([tuple(v) for v in vs]), fs); o.data.materials.append(mat); return o

def profile_frame(name, prof, w, h, y, mat, x0=0, z0=0, bottom=False):
    """kapi pervazi: profili (disa, derinlik) U yolunda gonyeli surukler"""
    path = [(-w / 2, z0), (-w / 2, z0 + h), (w / 2, z0 + h), (w / 2, z0)]; diag = [(-1, 0), (-1, 1), (1, 1), (1, 0)]
    if bottom: diag = [(-1, -1), (-1, 1), (1, 1), (1, -1)]
    vs, fs = [], []; k = len(prof)
    for (px, pz), (dx, dz) in zip(path, diag):
        for a, b in prof: vs.append((x0 + px + dx * a, y - b, pz + dz * a))
    segs = [(0, 1), (1, 2), (2, 3)] + ([(3, 0)] if bottom else [])
    for i, j in segs:
        for q in range(k - 1): fs.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    o = make_obj(name, np.array(vs), fs, smooth=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.append(mat)
    n = sum((p.normal.y) for p in o.data.polygons)
    if n > 0: o.data.flip_normals()
    return o

def text(name, s, c, size, mat, ext=.001, font="Georgia Bold.ttf", rot_=(90, 0, 0), align='CENTER', bev=.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = ext; cu.align_x = align; cu.align_y = 'CENTER'; cu.bevel_depth = bev; cu.resolution_u = 4
    if os.path.exists(FONT + font): cu.font = bpy.data.fonts.load(FONT + font, check_existing=True)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); active(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.rotation_euler = [math.radians(a) for a in rot_]; o.location = c; o.data.materials.append(mat); return o

def cloth_sheet(name, w, d, c, mat, drop=.10, n=34, scallop=.012, wave=.006):
    """dantel ortu: ust yuzey + sarkan kenar"""
    xs = np.linspace(-w / 2 - drop, w / 2 + drop, n); ys = np.linspace(-d / 2 - drop, d / 2 + drop, n); vs, uv = [], []
    for y in ys:
        for x in xs:
            ox, oy = max(abs(x) - w / 2, 0), max(abs(y) - d / 2, 0); px = math.copysign(min(abs(x), w / 2 + .004 + .05 * ox), x); py = math.copysign(min(abs(y), d / 2 + .004 + .05 * oy), y)
            z = -max(ox, oy); f = max(ox, oy) / drop; px += math.copysign(wave * f * math.sin(y * 48), x) if ox >= oy and ox > 0 else 0; py += math.copysign(wave * f * math.sin(x * 48), y) if oy > ox else 0
            vs.append((px, py, z + .003)); uv.append((x, y))
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    o = make_obj(name, np.array(vs), fs); at = o.data.uv_layers.new(name="desen")
    for l in o.data.loops: at.data[l.index].uv = uv[l.vertex_index]
    o.location = c; o.data.materials.append(mat); return o

# ------------------------------------------------------------ malzemeler
def paint(name, c, rough=.35, chip=None, brush=.12, stain=.35, bumpy=.35, scale=1.0):
    m = Mat(name); o = m.coord("Object"); g = m.n("ShaderNodeNewGeometry"); pos = g.outputs["Position"]
    n1 = m.noise(1.7 * scale, 6, .6, pos); n2 = m.noise(14 * scale, 5, .6, pos); n3 = m.noise(90 * scale, 3, .6, pos)
    cc = m.mix(stain, c, m.ramp(n1, [(.32, (.70, .66, .58)), (.62, (1.05, 1.04, 1.02))]), 'MULTIPLY'); cc = m.mix(brush, cc, m.ramp(n2, [(.35, .72), (.65, 1.12)]), 'MULTIPLY')
    h = m.bump(n2, bumpy, .006); h = m.bump(n3, .25, .0012, h)
    if chip is not None:
        k = m.math('MULTIPLY', m.edge(.005), m.ramp(m.noise(30, 4, .7, pos), [(.46, 0), (.56, 1)])); sp = m.ramp(m.noise(4.2, 9, .74, pos), [(.735, 0), (.742, 1)])
        k = m.math('MAXIMUM', k, sp); cc = m.mix(k, cc, chip); h = m.bump(m.math('SUBTRACT', 1.0, k), .5, .0016, h)
    return m.set(cc, m.ramp(n1, [(.3, rough + .14), (.7, rough - .05)]), h)

def wood(name, c1, c2, axis='Z', rough=.38, scale=1.0, wear=True):
    m = Mat(name); g = m.n("ShaderNodeNewGeometry"); pos = g.outputs["Position"]; mp = m.n("ShaderNodeMapping"); s = dict(Z=(9, 9, .75), X=(.75, 9, 9), Y=(9, .75, 9))[axis]; mp.inputs["Scale"].default_value = tuple(a * scale for a in s); m.l(pos, mp.inputs[0])
    n = m.noise(1.3, 5, .55, mp.outputs[0], 1.6); w = m.n("ShaderNodeTexWave", wave_type='RINGS', rings_direction=axis if axis != 'Y' else 'Y'); m.l(mp.outputs[0], w.inputs["Vector"]); w.inputs["Scale"].default_value = 1.05; w.inputs["Distortion"].default_value = 9; w.inputs["Detail"].default_value = 4; w.inputs["Detail Scale"].default_value = 1.2
    mp2 = m.n("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = tuple(a * scale * 16 for a in s); m.l(pos, mp2.inputs[0]); fib = m.noise(1, 3, .6, mp2.outputs[0])
    c = m.mix(m.ramp(w.outputs[1], [(.10, .42), (.90, .92)]), c1, c2); c = m.mix(.5, c, m.ramp(n, [(.3, .70), (.7, 1.15)]), 'MULTIPLY'); c = m.mix(.45, c, m.ramp(fib, [(.35, .62), (.6, 1.08)]), 'MULTIPLY')
    if wear: c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', m.edge(.004), .55), m.ramp(m.noise(24, 4, .7, pos), [(.44, 0), (.60, 1)])), c, tuple(np.clip(np.array(c2) * 1.9 + .02, 0, 1))); c = m.mix(m.math('MULTIPLY', m.cavity(.018), .8), c, tuple(np.array(c1) * .22))
    return m.set(c, m.ramp(fib, [(.3, rough + .16), (.7, rough)]), m.bump(fib, .28, .0012, m.bump(w.outputs[1], .12, .0015)))

def terrazzo(name, base, chips, grout=True, tile=.30):
    m = Mat(name); pos = m.n("ShaderNodeNewGeometry").outputs["Position"]; c = m.mix(.4, base, m.ramp(m.noise(3, 6, .6, pos), [(.3, .82), (.7, 1.08)]), 'MULTIPLY')
    for sc, thr, seed in ((62, .30, 0), (120, .26, 5)):
        mp = m.n("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed, seed * 2, seed); m.l(pos, mp.inputs[0]); vo = m.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = sc; m.l(mp.outputs[0], vo.inputs[0]); sep = m.n("ShaderNodeSeparateColor"); m.l(vo.outputs["Color"], sep.inputs[0])
        cc = m.n("ShaderNodeValToRGB"); cc.color_ramp.interpolation = 'CONSTANT'; m.l(sep.outputs[0], cc.inputs[0]); e = cc.color_ramp.elements
        while len(e) < len(chips): e.new(.5)
        for i, (el, ch) in enumerate(zip(e, chips)): el.position = i / len(chips); el.color = (*ch, 1)
        size = m.math('ADD', thr * .55, m.math('MULTIPLY', sep.outputs[1], thr * .8)); c = m.mix(m.math('MULTIPLY', m.math('LESS_THAN', vo.outputs["Distance"], size), m.math('GREATER_THAN', sep.outputs[2], .22)), c, cc.outputs[0])
    b = m.bump(m.noise(5, 5, .6, pos), .12, .004); r = m.ramp(m.noise(4, 6, .65, pos), [(.35, .20), (.65, .46)])
    if grout:
        sx = m.n("ShaderNodeSeparateXYZ"); m.l(pos, sx.inputs[0]); gs = None
        for ax in (0, 1):
            f = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('DIVIDE', sx.outputs[ax], tile), .5 if ax == 0 else .0)), .5)); gg = m.math('GREATER_THAN', f, .5 - .0035 / tile); gs = gg if gs is None else m.math('MAXIMUM', gs, gg)
        vt = m.n("ShaderNodeTexWhiteNoise"); sn = m.n("ShaderNodeVectorMath", operation='SNAP'); sn.inputs[1].default_value = (tile, tile, 9); ad = m.n("ShaderNodeVectorMath", operation='ADD'); ad.inputs[1].default_value = (tile / 2, 0, 0); m.l(pos, ad.inputs[0]); m.l(ad.outputs[0], sn.inputs[0]); m.l(sn.outputs[0], vt.inputs[0])
        c = m.mix(.5, c, m.ramp(vt.outputs[0], [(0, .84), (1, 1.10)]), 'MULTIPLY'); c = m.mix(gs, c, col("5E554A")); b = m.bump(m.math('SUBTRACT', 1.0, gs), .8, .002, b); r = m.mix(gs, r, (.85, .85, .85))
    c = m.mix(m.math("MULTIPLY", m.cavity(.10, .25, .9), .65), c, (.16, .12, .09)); dirt = m.ramp(m.noise(2.2, 7, .7, pos), [(.52, 0), (.75, .5)]); c = m.mix(dirt, c, (.42, .35, .27), 'MULTIPLY')
    return m.set(c, r, b)

def metal(name, c, rough=.3, scr=.4):
    m = Mat(name); g = m.n("ShaderNodeNewGeometry"); pos = g.outputs["Position"]; n = m.noise(40, 5, .7, pos); cc = m.mix(scr, c, m.ramp(n, [(.35, .55), (.65, 1.1)]), 'MULTIPLY'); cc = m.mix(m.math('MULTIPLY', m.edge(.003), .55), cc, tuple(np.clip(np.array(c) * 1.7 + .05, 0, 1)))
    return m.set(cc, m.ramp(n, [(.3, rough + .2), (.7, rough)]), m.bump(n, .15, .001))

def flat(name, c, rough=.6, b=.25, sc=40): m = Mat(name); n = m.noise(sc, 4, .6, m.n("ShaderNodeNewGeometry").outputs["Position"]); return m.set(m.mix(.3, c, m.ramp(n, [(.35, .75), (.65, 1.1)]), 'MULTIPLY'), rough, m.bump(n, b, .0015))

def image_mat(name, arr, uvname="desen", rough=.85, alpha=None, bump_=.3):
    m = Mat(name); im = np_image(name, arr); t = m.n("ShaderNodeTexImage", image=im); m.l(m.n("ShaderNodeUVMap", uv_map=uvname).outputs[0], t.inputs[0]); n = m.noise(30, 4, .6, m.n("ShaderNodeNewGeometry").outputs["Position"]); c = m.mix(.25, t.outputs[0], m.ramp(n, [(.35, .75), (.65, 1.1)]), 'MULTIPLY'); return m.set(c, rough, m.bump(t.outputs[0], bump_, .002))

def planar_uv(o, fx, fy, name="desen"):
    uv = o.data.uv_layers.new(name=name)
    for l in o.data.loops: p = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (fx(p), fy(p))

# --- cizimler
def rug_art(w=512, h=1024):
    from desen import rgb
    a = np.empty((h, w, 3), np.float32); a[:] = rgb("8E2F33"); X, Y = np.meshgrid(np.arange(w), np.arange(h)); ex = np.minimum(X, w - 1 - X); ey = np.minimum(Y, h - 1 - Y); e = np.minimum(ex, ey)
    for lo, hi, c in ((0, 14, "2B2F45"), (14, 22, "E6D2A4"), (22, 74, "2E4A5E"), (74, 82, "E6D2A4"), (82, 92, "C98A34")): a[(e >= lo) & (e < hi)] = rgb(c)
    s = np.where(ex < ey, Y, X); k = np.abs((s % 64) - 32) + np.abs(e - 48) * 1.3; bd = (e >= 24) & (e < 72); a[bd & (k < 24)] = rgb("C98A34"); a[bd & (k < 15)] = rgb("8E2F33"); a[bd & (k < 7)] = rgb("E6D2A4")
    for cy in range(200, h - 100, 208):
        st = np.floor(np.abs(X - w / 2) / 8) * 8 + np.floor(np.abs(Y - cy) / 8) * 8 * 1.25; inn = e > 92
        for r, c in ((118, "E6D2A4"), (108, "2E4A5E"), (80, "C98A34"), (68, "8E2F33"), (40, "E6D2A4"), (28, "4F7F76"), (12, "C98A34")): a[inn & (st < r)] = rgb(c)
        for dx in (-1, 1): st2 = np.floor(np.abs(X - w / 2 - dx * 122) / 8) * 8 + np.floor(np.abs(Y - cy - 104) / 8) * 8; a[inn & (st2 < 26)] = rgb("4F7F76"); a[inn & (st2 < 10)] = rgb("E6D2A4")
    return a * (1 + (RNG.rand(h, 1, 1) - .5) * .12) * (1 + (RNG.rand(1, w, 1) - .5) * .08)

def lace_art(n=512):
    X, Y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); u, v = (X * 6) % 1 - .5, (Y * 6) % 1 - .5; r = np.hypot(u, v); th = np.arctan2(v, u); f = np.zeros((n, n))
    f = np.maximum(f, np.abs(r - .43) < .035); f = np.maximum(f, (np.abs(r - .30 * (.75 + .25 * np.abs(np.cos(th * 4)))) < .035)); f = np.maximum(f, r < .07); f = np.maximum(f, (np.abs(np.sin(th * 4)) < .16) & (r < .43)); f = np.maximum(f, np.minimum(np.abs(u), np.abs(v)) > .455)
    f = np.maximum(f, (np.maximum(np.abs(u), np.abs(v)) > .47)); return f.astype(np.float32)

def wallpaper_art(n=768):
    from desen import rgb, blob, leaf
    a = np.empty((n, n, 3), np.float32); a[:] = rgb("DCC79C"); X = np.arange(n); a[:, (X % 96) < 40] = rgb("D3BB8B"); a[:, (X % 96) < 3] = rgb("B99A63"); a[:, np.abs((X % 96) - 40) < 2] = rgb("B99A63")
    for i in range(4):
        for j in range(4):
            x, y = 68 + i * 192 - (96 if j % 2 else 0), j * 192 + 60
            for s in (-1, 1): leaf(a, x, y + 6, 44, math.pi / 2 + s * .9, rgb("8A8A58")); leaf(a, x, y - 8, 34, -math.pi / 2 + s * .8, rgb("8A8A58"))
            for k in range(5): t = k * 1.257; blob(a, x + math.cos(t) * 12, y + math.sin(t) * 12, 12, 9, t, rgb("B7674F"), shade=.2, seed=k)
            blob(a, x, y, 6, 6, 0, rgb("E9C67A"))
    return a

W2, DOOR_H, WALL_T = .50, 2.08, .12
def palette_mats():
    M = {}
    M["mint"] = paint("mint", col("7E9F86"), .26, tuple(col("D8CDB4")), .10, .45); M["krem"] = paint("krem_duvar", col("E8DBBB"), .80, tuple(col("B9A888")), .10, .55); M["tavan"] = paint("tavan", col("E4DCC8"), .85, None, .08, .4)
    M["serit"] = paint("serit", col("3F5D50"), .35); M["karo"] = terrazzo("karo", col("CFC2A8"), [col("8C7A66"), col("5C5248"), col("EDE4D2"), col("A65C46"), col("B8A88E"), col("6F7F78")]); M["karo2"] = terrazzo("karo2", col("6A5F56"), [col("CFC2A8"), col("2F2A27"), col("A65C46"), col("EDE4D2")], False)
    M["ceviz"] = wood("ceviz", tuple(col("3E2213")), tuple(col("7C4A2A"))); M["cevizX"] = wood("cevizX", tuple(col("3E2213")), tuple(col("7C4A2A")), 'X'); M["pervaz"] = wood("pervaz", tuple(col("4E2C1A")), tuple(col("8A5632"))); M["pervazX"] = wood("pervazX", tuple(col("4E2C1A")), tuple(col("8A5632")), 'X')
    M["mese"] = wood("mese", tuple(col("8C5F36")), tuple(col("C2935A")), 'X'); M["parke"] = wood("parke", tuple(col("7A4A28")), tuple(col("B07A46")), 'Y', .3)
    M["pirinc"] = metal("pirinc", col("C2933F"), .25); M["demir"] = paint("demir", col("2E3A3A"), .45, tuple(col("7A4A30")), .1, .2); M["sari"] = paint("sari_boru", col("E0A92E"), .42, tuple(col("8A7A60")), .1, .2); M["gri"] = flat("gri", col("8E9290"), .5); M["beyaz"] = flat("beyaz", col("EFE7D6"), .45, .1); M["siyah"] = flat("siyah", col("24211F"), .5); M["koyu"] = flat("koyu", col("1B1614"), .8)
    M["paspas"] = flat("paspas", col("8A5A34"), .98, .9, 160); M["paspas2"] = flat("paspas2", col("2E2A28"), .98, .9, 160); M["toprak"] = flat("toprak", col("B4623E"), .8); M["yaprak"] = flat("yaprak", col("4F7A46"), .5); M["yaprak2"] = flat("yaprak2", col("7BA05A"), .5); M["mavi"] = flat("nazar_mavi", col("1F4E9E"), .12, .05); M["acikmavi"] = flat("nazar_acik", col("7FC0E0"), .12, .05)
    M["kirmizi"] = flat("kirmizi", col("A8383F"), .6); M["kumas1"] = flat("kumas1", col("5B6B52"), .95, .6, 120); M["kumas2"] = flat("kumas2", col("8C6A4C"), .95, .6, 120); M["kumas3"] = flat("kumas3", col("6B2E3A"), .95, .6, 120); M["ayna"] = flat("ayna", col("9FB0B2"), .08, .02); M["kagit"] = flat("kagit", col("F1E8D2"), .85)
    e = Mat("lamba"); e.set(col("F6E7C4"), .3); M["lamba"] = e.m; e = Mat("tv"); e.set(col("18222C"), .15); M["tv"] = e.m; e = Mat("neon"); e.set(col("F2752E"), .3); M["neon"] = e.m
    return M

def ust_duvar(X, d, z0, zk, z1, t, mat):
    """ust duvar tek parca (kapi boslugu dahil): on yuzde ek yeri kalmasin"""
    xs, zs = (-X, -d, d, X), (z0, zk, z1); v = [(x, y, z) for y in (0, t) for z in zs for x in xs]; i = lambda x, z, y=0: y * 12 + z * 4 + x; f = []
    for a in range(3):
        for b in range(2):
            if a == 1 and b == 0: continue
            f.append((i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1))); f.append((i(a, b, 1), i(a, b + 1, 1), i(a + 1, b + 1, 1), i(a + 1, b, 1)))
    f += [(i(1, 0), i(1, 1), i(1, 1, 1), i(1, 0, 1)), (i(2, 0), i(2, 0, 1), i(2, 1, 1), i(2, 1)), (i(1, 1), i(2, 1), i(2, 1, 1), i(1, 1, 1))]
    me = bpy.data.meshes.new("d_ust"); me.from_pydata(v, [], f); me.materials.append(getattr(mat, "m", mat)); o = bpy.data.objects.new("d_ust", me); bpy.context.collection.objects.link(o); return o

def build(M):
    G = dict(sahanlik=[], hol=[], kapi=[]); A = G["sahanlik"].append; I = G["hol"].append; D = G["kapi"].append
    # --- duvarlar (kapi boslugu birakilarak panel panel)
    X0, ZC, HF = 1.75, 2.78, 1.32; dw = W2 + .015
    def wall(nm, x0, x1, z0, z1, mat, y=0, t=WALL_T): return bx(nm, ((x0 + x1) / 2, y + t / 2, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), mat, 0)
    for s in (-1, 1):
        a, b = sorted((s * dw, s * X0)); A(wall("d_alt", a, b, 0, HF, M["mint"], -.006, WALL_T)); A(bx("serit", ((a + b) / 2 + s * .045, -.009, HF), (b - a - .09, .006, .022), M["serit"], .002)); A(bx("supurgelik", ((a + b) / 2 + s * .048, -.016, .055), (b - a - .09, .026, .11), M["karo2"], .005))
    A(ust_duvar(X0, dw, HF, DOOR_H + .015, ZC, WALL_T, M["krem"])); A(bx("zemin", (0, -1.9, -.02), (3.5, 3.84, .04), M["karo"], 0)); A(bx("tavan", (0, -1.9, ZC + .02), (3.5, 3.84, .04), M["tavan"], 0)); A(bx("esik", (0, .045, .006), (2 * dw, .19, .024), M["karo2"], .005))
    prof = [(.0, 0), (.0, .022), (.008, .026), (.022, .026), (.028, .019), (.058, .017), (.064, .024), (.082, .024), (.088, .016), (.088, 0)]
    A(profile_frame("pervaz", prof, 2 * W2, DOOR_H, 0, M["pervaz"]))
    for s in (-1, 1): A(bx("kasa", (s * (W2 + .008), .06, DOOR_H / 2), (.016, .14, DOOR_H), M["pervaz"], .002)); A(bx("citak", (s * (W2 - .006), .118, DOOR_H / 2), (.022, .018, DOOR_H), M["pervaz"], .002))
    A(bx("kasa_u", (0, .06, DOOR_H + .008), (2 * W2 + .03, .14, .016), M["pervazX"], .002)); A(bx("tac", (0, -.022, DOOR_H + .112), (1.24, .052, .034), M["pervazX"], .008))
    # --- tesisat: sari dogalgaz borusu + sayac
    A(pipe("boru", [(.86, -.045, 2.78), (.86, -.045, 1.98), (.86, -.045, 1.95), (.86, -.045, 1.90)], .0135, M["sari"])); A(pipe("boru2", [(.86, -.045, 2.50), (.80, -.045, 2.50), (.30, -.045, 2.50), (-1.7, -.045, 2.50)], .0135, M["sari"]))
    for p in [(.86, 2.50), (.86, 2.66), (.30, 2.50), (-.45, 2.50)]: A(lathe("mans", [(.018, -.016), (.020, -.012), (.020, .012), (.018, .016)], (p[0], -.045, p[1]), M["sari"], 14, 'X' if p[0] != .86 or p[1] == 2.5 else 'Z', True))
    for x in (.05, -.75): A(bx("kelepce", (x, -.024, 2.50), (.016, .046, .034), M["gri"], .003))
    A(bx("sayac", (.86, -.085, 1.76), (.21, .15, .27), M["gri"], .022, 4)); A(bx("sayac_c", (.86, -.163, 1.80), (.15, .012, .09), M["beyaz"], .005)); A(bx("sayac_r", (.86, -.171, 1.80), (.10, .006, .028), M["siyah"], .002)); A(text("rakam", "0 5 3 7 1", (.86, -.1755, 1.80), .021, M["beyaz"], .0004, "Courier New Bold.ttf")); A(text("sk", "DOĞALGAZ", (.86, -.1615, 1.70), .017, M["kirmizi"], .0004, "Arial Bold.ttf")); A(lathe("vana", [(.017, -.02), (.022, 0), (.017, .02)], (.86, -.045, 1.955), M["pirinc"], 14, 'Z', True)); A(bx("vana_kol", (.895, -.075, 1.955), (.075, .012, .016), M["kirmizi"], .004))
    # --- zil, isik otomatigi, isimlik
    A(bx("zil", (-.735, -.014, 1.42), (.070, .018, .105), M["beyaz"], .007, 3)); A(lathe("zil_d", [(.0, .010), (.012, .009), (.017, .004), (.018, 0)], (-.735, -.022, 1.440), M["kirmizi"], 20, 'Y')); A(bx("isimlik", (-.735, -.0255, 1.395), (.054, .003, .020), M["kagit"], .001)); A(text("isim", "N. ŞEN", (-.735, -.0274, 1.395), .0135, M["siyah"], .0003, "Bradley Hand Bold.ttf"))
    A(bx("otomat", (-.735, -.013, 1.22), (.082, .016, .082), M["beyaz"], .007, 3)); A(lathe("otomat_d", [(0, .010), (.017, .009), (.021, .004), (.022, 0)], (-.735, -.020, 1.22), M["neon"], 22, 'Y'))
    # --- tavan lambasi
    A(lathe("lamba_t", [(.0, 0), (.125, 0), (.128, -.012), (.120, -.030), (.0, -.030)], (-.25, -1.05, ZC), M["pirinc"], 28)); A(lathe("lamba_c", [(.112, -.028), (.128, -.060), (.120, -.098), (.085, -.128), (.040, -.142), (0, -.146)], (-.25, -1.05, ZC), M["lamba"], 28))
    # --- nazar boncugu
    nz = (0, -.012, DOOR_H + .30); A(pipe("nip", [(0, -.012, DOOR_H + .40), (0, -.012, DOOR_H + .355)], .0022, M["kirmizi"], 6)); A(lathe("civi", [(0, .012), (.006, .010), (.004, 0)], (0, 0, DOOR_H + .402), M["pirinc"], 10, 'Y'))
    for r, t, k in ((.056, .010, "mavi"), (.036, .0135, "beyaz"), (.024, .0160, "acikmavi"), (.012, .0185, "siyah")): A(lathe("nz", [(0, t), (r * .80, t * .92), (r, t * .45), (r * .96, 0)], (0, -.004, nz[2]), M[k], 30, 'Y'))
    # --- ilan kagitlari
    A(bx("ilan", (-.93, -.003, 1.72), (.20, .003, .27), M["kagit"], 0, rot_=(0, 2.2, 0)))
    for i, (t, s, dz) in enumerate((("DUYURU", .032, .095), ("AİDATLAR", .024, .050), ("AYIN 5'İNE KADAR", .0165, .018), ("ÖDENECEKTİR!", .021, -.014), ("Yönetim", .020, -.080))): A(text("ilan_y", t, (-.93 + dz * .038, -.0052, 1.72 + dz), s, M["kirmizi"] if i in (0, 3) else M["siyah"], .0003, "Bradley Hand Bold.ttf" if i == 4 else "Arial Bold.ttf", (90, 2.2, 0)))
    for x, r in ((-1.02, 30), (-.835, -28)): A(bx("bant", (x + .012, -.0065, 1.848), (.05, .001, .016), M["mese"], 0, rot_=(0, r, 0)))
    # --- paspas
    A(bx("paspas", (0, -.36, .009), (.78, .46, .018), M["paspas"], .006)); A(bx("paspas_k1", (0, -.36, .0115), (.70, .38, .018), M["paspas2"], .004)); A(bx("paspas_k2", (0, -.36, .013), (.675, .355, .018), M["paspas"], .004)); A(text("hg", "HOŞ GELDİNİZ", (0, -.36, .0235), .088, M["paspas2"], .002, "Arial Black.ttf", (0, 0, 0)))
    # --- ayakkabilik + dantel + saksi
    cx = .815; A(bx("ak_g", (cx, -.165, .40), (.40, .27, .74), M["mese"], .006)); A(bx("ak_u", (cx, -.170, .785), (.44, .31, .028), M["mese"], .008))
    for i in range(3): z = .165 + i * .235; A(bx("ak_k", (cx, -.306, z), (.365, .018, .215), M["mese"], .007)); A(bx("ak_ic", (cx, -.3155, z), (.300, .004, .150), M["pervazX"], .004)); A(lathe("ak_t", [(0, .024), (.011, .022), (.014, .014), (.007, .006), (.009, 0)], (cx, -.317, z + .055), M["pirinc"], 16, 'Y'))
    for x in (-.17, .17):
        for y in (-.27, -.07): A(lathe("ayak", [(.014, 0), (.020, .03)], (cx + x, y, 0), M["pervaz"], 10, 'Z', True))
    lm = Mat("dantel"); im = np_image("dantel", np.repeat((.50 + .5 * lace_art())[..., None], 3, 2) * np.array([.97, .93, .84])); t = lm.n("ShaderNodeTexImage", image=im); mp = lm.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.6, 2.6, 1); lm.l(lm.n("ShaderNodeUVMap", uv_map="desen").outputs[0], mp.inputs[0]); lm.l(mp.outputs[0], t.inputs[0]); lm.set(t.outputs[0], .9, lm.bump(t.outputs[0], .8, .0025)); M["dantel"] = lm.m
    A(cloth_sheet("dantel1", .40, .27, (cx, -.170, .800), lm.m, .075))
    A(lathe("saksi", [(0, .006), (.052, 0), (.056, .004), (.074, .108), (.084, .110), (.086, .136), (.076, .138), (.070, .118), (0, .112)], (cx + .02, -.165, .804), M["toprak"], 28))
    for i in range(15):   # deve tabani benzeri yapraklar
        a = i * 2.4; l = .13 + .10 * RNG.rand(); el = 1.15 - .055 * i; b = np.array((cx + .02, -.165, .918)); tip = b + np.array((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * .7, math.sin(el))) * l * 1.5; mid = (b + tip) / 2 + np.array((0, 0, .03)); A(pipe("sap", [b, mid, tip], .0032, M["yaprak2"], 6, 8))
        d = Vector((math.cos(a), math.sin(a) * .7, -.35)).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d); vs, fs = [], []; N = 9
        for k in range(N):
            f = k / (N - 1); w = .052 * math.sin(math.pi * min(1, f * .94 + .05)) ** .75 * (1 - .28 * f); p = Vector(tip) + d * (f * .115 - .01) + up * (-.05 * f * f)
            for q in (-1, -.5, 0, .5, 1): vs.append(tuple(p + sd * w * q + up * (abs(q) * .012 * (1 if abs(q) > .1 else 0)) + up * .003 * math.sin(k * 2.2) * abs(q)))
        for k in range(N - 1):
            for q in range(4): fs.append((k * 5 + q, k * 5 + q + 1, (k + 1) * 5 + q + 1, (k + 1) * 5 + q))
        lf = make_obj("yaprak", np.array(vs), fs); lf.data.materials.append(M["yaprak" if i % 3 else "yaprak2"]); apply_mod(lf, 'SOLIDIFY', thickness=.0022); A(lf)
    # --- merdiven korkulugu (sol on)
    rx = lambda k: -1.45 + k * .12
    for k in range(8): x = rx(k); A(bx("dikme", (x, -1.15, .47), (.016, .016, .90), M["demir"], .002)); 
    for k in range(7):
        x = rx(k) + .06; sp = [(x + .036 * math.cos(t) * (1 - t / 14), -1.15, .56 + .075 * math.sin(t) * (1 - t / 14)) for t in np.linspace(0, 9.4, 26)]; A(pipe("kivrim", sp, .0048, M["demir"], 6)); A(pipe("kivrim2", [(p[0], p[1], .80 - p[2] * .72 + .0) for p in sp], .0048, M["demir"], 6))
    A(bx("alt_lama", (-1.03, -1.15, .10), (.86, .014, .022), M["demir"], .002)); A(bx("ust_lama", (-1.03, -1.15, .905), (.86, .014, .022), M["demir"], .002)); A(bx("kupeste", (-1.05, -1.15, .945), (.98, .062, .050), M["cevizX"], .020, 4)); A(lathe("baba", [(.030, 0), (.034, .02), (.024, .05), (.024, .84), (.034, .88), (.036, .93), (.030, .955), (.022, .965), (.034, .985), (.042, 1.02), (.034, 1.055), (0, 1.068)], (-.585, -1.15, 0), M["ceviz"], 20))
    # ------------------------------------------------------------ KAPI (menteşe sag: x=+W2)
    dy, th = .085, .045; w = 2 * W2 - .012
    D(bx("kanat", (0, dy, DOOR_H / 2), (w, th - .014, DOOR_H - .012), M["ceviz"], .002))
    for s in (-1, 1): D(bx("seren", (s * (w / 2 - .060), dy, DOOR_H / 2), (.120, th, DOOR_H - .012), M["ceviz"], .004))
    for z, h in ((.10, .188), (.93, .150), (DOOR_H - .080, .148)): D(bx("kayit", (0, dy, z), (w - .24, th, h), M["cevizX"], .004))
    pn = [(.0, 0), (.004, .010), (.014, .013), (.022, .006), (.034, .004)]
    for z0, z1 in ((.194, .855), (1.005, DOOR_H - .154)):
        for s in (1, -1):
            for x in (-.19, .19):
                f = profile_frame("cita", [(-a, b) for a, b in pn], .345, z1 - z0, 0, M["ceviz"], x, z0, True); f.location = (0, dy - s * (th / 2 - .0085), 0)
                if s < 0: f.rotation_euler = (0, 0, math.pi); apply_mod(f, 'TRIANGULATE')
                D(f); D(bx("gobek", (x, dy - s * (th / 2 - .006), (z0 + z1) / 2), (.255, .010, z1 - z0 - .090), M["ceviz"], .0045, 3))
        D(bx("orta", (0, dy, (z0 + z1) / 2), (.034, th, z1 - z0), M["ceviz"], .003))
    fy = dy - th / 2
    D(bx("rozet", (-.415, fy - .003, 1.02), (.044, .008, .215), M["pirinc"], .004, 3)); D(pipe("kol", [(-.415, fy - .004, 1.055), (-.415, fy - .050, 1.055), (-.395, fy - .058, 1.055), (-.300, fy - .054, 1.049)], .0095, M["pirinc"], 12, 14)); D(lathe("anahtar", [(0, .004), (.008, .004), (.010, 0)], (-.415, fy - .006, .965), M["siyah"], 14, 'Y')); D(lathe("kilit2", [(0, .012), (.018, .012), (.024, .006), (.025, 0)], (-.415, fy, 1.26), M["pirinc"], 24, 'Y'))
    D(lathe("goz", [(.0, .004), (.007, .004), (.009, .010), (.014, .010), (.016, 0)], (0, fy, 1.50), M["pirinc"], 20, 'Y')); D(lathe("no_p", [(0, .006), (.040, .006), (.046, .003), (.047, 0)], (0, fy, 1.66), M["pirinc"], 32, 'Y')); D(text("no", "5", (0, fy - .0075, 1.66), .066, M["siyah"], .0015, "Georgia Bold.ttf")); D(bx("mektup", (0, fy - .003, .93), (.24, .007, .052), M["pirinc"], .003, 3)); D(bx("mektup_k", (0, fy - .0072, .932), (.20, .003, .026), M["koyu"], .001))
    ry = dy + th / 2; D(bx("ic_rozet", (-.415, ry + .003, 1.02), (.044, .008, .215), M["pirinc"], .004, 3)); D(pipe("ic_kol", [(-.415, ry + .004, 1.055), (-.415, ry + .050, 1.055), (-.395, ry + .056, 1.055), (-.300, ry + .054, 1.049)], .0095, M["pirinc"], 12, 14)); D(bx("zincir_y", (-.40, ry + .005, 1.36), (.12, .010, .026), M["pirinc"], .003)); D(bx("takvim", (.02, ry + .004, 1.60), (.17, .008, .24), M["kagit"], .002)); D(bx("takvim_u", (.02, ry + .009, 1.685), (.17, .006, .07), M["kirmizi"], .002))
    # ------------------------------------------------------------ HOL + salon
    wp = Mat("duvarkagidi"); t = wp.n("ShaderNodeTexImage", image=np_image("duvarkagidi", wallpaper_art()), projection='BOX', projection_blend=.05); mp = wp.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6,) * 3; ps = wp.n("ShaderNodeNewGeometry").outputs["Position"]; wp.l(ps, mp.inputs[0]); wp.l(mp.outputs[0], t.inputs[0]); wp.set(wp.mix(.45, t.outputs[0], wp.ramp(wp.noise(2, 6, .6, ps), [(.3, .72), (.7, 1.06)]), 'MULTIPLY'), .85, wp.bump(t.outputs[0], .15, .002)); M["wp"] = wp.m
    yb = 2.35; IZ = 2.55
    I(bx("i_zemin", (-.2, 2.45, -.02), (3.0, 4.70, .04), M["parke"], 0)); I(bx("i_tavan", (-.2, 2.45, IZ + .02), (3.0, 4.70, .04), M["tavan"], 0)); I(wall("i_on_l", -1.2, -W2 - .016, 0, IZ, M["wp"], WALL_T, .01)); I(wall("i_on_r", W2 + .016, 1.0, 0, IZ, M["wp"], WALL_T, .01)); I(wall("i_on_u", -1.2, 1.0, DOOR_H + .016, IZ, M["wp"], WALL_T, .01))
    I(bx("i_sol", (-1.21, 1.24, IZ / 2), (.02, 2.24, IZ), M["wp"], 0)); I(bx("i_sag", (1.01, 1.24, IZ / 2), (.02, 2.24, IZ), M["wp"], 0))
    ox0, ox1, oh = -.86, -.10, 2.02
    I(wall("ib_l", -1.2, ox0, 0, IZ, M["wp"], yb, .1)); I(wall("ib_r", ox1, 1.0, 0, IZ, M["wp"], yb, .1)); I(wall("ib_u", ox0, ox1, oh, IZ, M["wp"], yb, .1)); I(profile_frame("ib_p", prof, ox1 - ox0, oh, yb, M["pervaz"], (ox0 + ox1) / 2)); I(bx("ib_s", ((ox1 + 1.0) / 2 + .045, yb - .012, .06), (1.0 - ox1 - .09, .022, .12), M["pervazX"], .004)); I(bx("i_ss", (-1.19, 1.24, .06), (.022, 2.2, .12), M["pervaz"], .004))
    # portmanto (arka duvar sagi) + mantolar
    px = .28; I(bx("pm", (px, yb - .02, 1.66), (.52, .036, .16), M["cevizX"], .008))
    for i, x in enumerate((-.18, -.02, .15)): I(pipe("kanca", [(px + x, yb - .035, 1.68), (px + x, yb - .085, 1.665), (px + x, yb - .105, 1.695)], .006, M["pirinc"], 8, 8))
    def coat(nm, x, z, h, w_, mat, sd):
        n, mm = 30, 22; vs = []
        for j in range(mm):
            f = j / (mm - 1); ww = w_ * (.34 + .66 * min(1, f * 3.2) ** .6 + .10 * f)
            for i in range(n): a = i / n * 2 * math.pi; r = 1 + .13 * f ** .7 * math.sin(a * 6 + sd + 2 * f) + .05 * math.sin(a * 11 + sd); vs.append((x + ww / 2 * r * math.cos(a), yb - .115 + .075 * (.4 + .6 * min(1, f * 4)) * r * math.sin(a), z - f * h + .012 * math.sin(a * 3 + sd) * (f > .97)))
        fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(mm - 1) for i in range(n)] + [tuple(range(n)), tuple(range((mm - 1) * n, mm * n))[::-1]]; o = make_obj(nm, np.array(vs), fs); o.data.materials.append(mat); return o
    I(coat("manto1", px - .18, 1.70, .92, .24, M["kumas2"], 1)); I(coat("manto2", px - .01, 1.70, .70, .22, M["kumas3"], 3)); I(coat("manto3", px + .16, 1.70, .98, .23, M["kumas1"], 6))
    # cerceveler + saat
    def frame(x, z, w_, h_, art, y=yb):
        I(profile_frame("cer", [(0, .004), (.004, .016), (.016, .020), (.024, .014), (.028, 0)], w_, h_, y, M["pirinc"], x, z, True)); p = bx("res", (x, y - .003, z + h_ / 2), (w_, .004, h_), M["kagit"], 0); p.data.materials.clear(); planar_uv(p, lambda q: q.x / w_ + .5, lambda q: q.z / h_ + .5); p.data.materials.append(art); I(p)
    frame(.10, 1.90, .24, .30, image_mat("foto_dugun", wedding_art(), bump_=.05)); frame(.44, 1.94, .20, .24, image_mat("foto_manzara", landscape_art(), bump_=.05))
    # hali
    r = bx("hali", (-.28, 1.35, .008), (.80, 1.75, .014), M["kagit"], .004); r.data.materials.clear(); planar_uv(r, lambda p: p.x / .80 + .5, lambda p: p.y / 1.75 + .5); r.data.materials.append(image_mat("hali_m", rug_art(), rough=.97, bump_=.5)); I(r)
    for s in (-1, 1):
        for k in range(34): I(pipe("sacak", [(-.28 - .39 + k * .0236, 1.35 + s * .872, .010), (-.28 - .39 + k * .0236 + .006 * math.sin(k * 3), 1.35 + s * .915, .004)], .0042, M["kagit"], 5))
    # sehpa (sol duvar) + telefon
    I(bx("kon", (-1.06, 1.15, .70), (.27, .62, .030), M["ceviz"], .008)); [I(pipe("kon_a", [(-1.06 + a * .10, 1.15 + b * .27, .69), (-1.06 + a * .115, 1.15 + b * .28, .35), (-1.06 + a * .09, 1.15 + b * .26, 0)], .016, M["ceviz"], 10, 10, np.linspace(1.15, .75, 11))) for a in (-1, 1) for b in (-1, 1)]; I(cloth_sheet("dantel2", .25, .40, (-1.06, 1.15, .716), M["dantel"], .07))
    I(bx("tel", (-1.05, 1.15, .755), (.16, .19, .055), M["kirmizi"], .016, 4)); I(pipe("ahize", [(-1.05, 1.045, .800), (-1.05, 1.065, .828), (-1.05, 1.15, .834), (-1.05, 1.235, .828), (-1.05, 1.255, .800)], .016, M["kirmizi"], 12, 16, [1.5, 1.5, 1.3, .8, .7, .7, .7, .7, .7, .7, .7, .8, 1.3, 1.5, 1.5, 1.5, 1.5]))
    # salon: tv unitesi + dantelli tuplu tv, perde
    ty = 4.35; I(bx("s_ark", (-.3, 4.80, IZ / 2), (3.0, .02, IZ), M["krem"], 0)); I(bx("tvu", (-.56, ty, .33), (1.05, .42, .56), M["mese"], .010)); [I(bx("tvk", (-.56 + s * .26, ty - .215, .33), (.46, .016, .46), M["pervazX"], .008)) for s in (-1, 1)]
    I(bx("tv_g", (-.56, ty + .02, .90), (.72, .40, .56), M["siyah"], .030, 4)); sc_ = bx("tv_e", (-.60, ty - .186, .915), (.54, .020, .42), M["tv"], .009, 4); I(sc_); I(cloth_sheet("dantel3", .56, .30, (-.56, ty + .01, 1.180), M["dantel"], .11)); [I(lathe("tvd", [(0, .014), (.014, .013), (.017, 0)], (-.265, ty - .180, 1.05 - k * .07), M["gri"], 12, 'Y')) for k in range(3)]
    I(lathe("vazo", [(0, 0), (.040, 0), (.062, .05), (.055, .10), (.026, .15), (.036, .18), (.030, .182), (.020, .15), (0, .14)], (-.42, ty, 1.185), M["acikmavi"], 24)); I(bx("tvc", (-.76, ty, 1.255), (.10, .012, .13), M["pirinc"], .004, rot_=(-12, 0, 8)))
    n, m_ = 90, 6; vs = [(-1.7 + i / (n - 1) * 2.8, 4.70 + .035 * math.sin(i * .75) + .012 * math.sin(i * 1.9), .05 + j / (m_ - 1) * 2.35) for j in range(m_) for i in range(n)]; cu = make_obj("perde", np.array(vs), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n - 1)]); cu.data.materials.append(flat("perde", col("B4804C"), .95, .4, 90)); I(cu)
    I(lathe("avize", [(0, 0), (.05, 0), (.05, -.02), (.008, -.03), (.008, -.16), (.03, -.17), (.13, -.27), (.135, -.275), (.125, -.268), (.02, -.17)], (-.25, 1.30, IZ), M["lamba"], 26))
    log("mekan", {k: len(v) for k, v in G.items()}); return G

def wedding_art(w=320, h=400):
    from desen import rgb, blob
    a = np.empty((h, w, 3), np.float32); a[:] = rgb("B9A07A"); Y = np.linspace(0, 1, h)[:, None, None]; a = a * (1.12 - .35 * Y); n = max(w, h); c = np.empty((n, n, 3), np.float32); c[:h, :w] = a; c[h:] = 0; c[:, w:] = 0; T = lambda s: rgb(s)
    blob(c, 108, 330, 74, 120, 0, T("4A382B"), wob=.02); blob(c, 214, 345, 78, 118, 0, T("EDE0C4"), wob=.02); blob(c, 112, 158, 36, 45, 0, T("C99E78"), wob=.01); blob(c, 112, 124, 38, 20, 0, T("33241B"), wob=.03); blob(c, 112, 178, 17, 5, 0, T("33241B")); blob(c, 208, 178, 44, 56, 0, T("EFE4CC"), wob=.03); blob(c, 207, 186, 31, 38, 0, T("D3A985"), wob=.01); blob(c, 208, 157, 32, 13, 0, T("5B3622")); blob(c, 162, 318, 26, 22, 0, T("C9796C"), wob=.18); blob(c, 112, 220, 13, 6, 0, T("8E2F33"))
    for x in (99, 125): blob(c, x, 156, 3.4, 4, 0, T("241812"))
    for x in (196, 218): blob(c, x, 184, 3.2, 4, 0, T("241812"))
    return c[:h, :w]
def landscape_art(w=320, h=384):
    from desen import rgb, blob
    n = max(w, h); c = np.empty((n, n, 3), np.float32); Y = np.linspace(0, 1, n)[:, None, None]; c[:] = rgb("8FB4B8") * (1 - Y) + rgb("EBC58E") * Y
    blob(c, 230, 90, 26, 26, 0, rgb("F4D58E"), wob=.01); blob(c, 80, 300, 190, 120, 0, rgb("6F8B72"), wob=.03); blob(c, 280, 330, 170, 110, 0, rgb("587A66"), wob=.03); blob(c, 160, 440, 260, 110, 0, rgb("3F7C90"), wob=.01); blob(c, 150, 235, 44, 34, 0, rgb("C9B791"), wob=0); c[235:300, 106:194] = rgb("C9B791")
    for x in (90, 206): c[170:300, x - 5:x + 5] = rgb("D8C8A4"); blob(c, x, 166, 6, 20, 0, rgb("55706C"), wob=0)
    return c[:h, :w]

def lights():
    """isik gruplari: her biri lightmap'in bir kanali"""
    L = {}
    L["lamba"] = [area((-.25, -1.05, 2.60), (-.25, -1.05, 0), .22, 34, (1, 1, 1))]; p = bpy.data.lights.new("lp", 'POINT'); p.energy = 12; p.shadow_soft_size = .12; o = bpy.data.objects.new("lp", p); o.location = (-.25, -1.05, 2.50); bpy.context.scene.collection.objects.link(o); L["lamba"].append(o)
    L["gun"] = [area((1.9, -3.2, 2.5), (-.1, 0, 1.0), 1.3, 90, (1, 1, 1))]
    p = bpy.data.lights.new("ip", 'POINT'); p.energy = 20; p.shadow_soft_size = .11; o = bpy.data.objects.new("ip", p); o.location = (-.25, 1.30, 2.22); bpy.context.scene.collection.objects.link(o); L["ev"] = [o]; L["ev"].append(area((.3, 3.5, 2.4), (.0, 3.6, 0), .8, 26))
    L["tv"] = [area((-.60, 4.12, .92), (-.45, 0, 1.0), .46, 20)]
    return L
TINT = dict(lamba=(1, .80, .52), gun=(.62, .78, 1), ev=(1, .72, .42), tv=(.45, .68, 1))

if __name__ == "__main__":
    sc = reset(); M = palette_mats(); G = build(M); L = lights()
    for k, ls in L.items():
        for l in ls: l.data.color = TINT[k]
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .42, .55, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .10
    for nm, mt, e in (("lamba", M["lamba"], 5), ("tv", M["tv"], 3), ("neon", M["neon"], .8)): b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*TINT.get(nm, (1, .4, .1)), 1); b.inputs["Emission Strength"].default_value = e
    c = cam((0, -3.75, 1.30), (0, 0, 1.13), 50); c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.lens = 36 / (2 * math.tan(math.radians(31))); c.data.clip_start = .05
    if "kapali" not in sys.argv:
        piv = Vector((W2 - .006, .085, 0)); Rm = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-84), 4, 'Z') @ Matrix.Translation(-piv)
        for o in G["kapi"]: bpy.context.view_layer.update(); o.matrix_world = Rm @ o.matrix_world
    shot(f"{PREV}/mekan_{'kapali' if 'kapali' in sys.argv else 'acik'}.png", c, (590, 1278), 64)
