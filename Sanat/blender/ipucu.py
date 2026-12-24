"""Ipucu nesneleri: her biri ayri mesh, tek atlas. Orijin nesnenin tabani. 'bak' argumani onizleme, 'bake' doku+FBX."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mekan import *
MODE = sys.argv[-1]
def sdf_obj(name, fn, lo, hi, h, faces, mat, colf=None):
    v, q = mesh_sdf(fn, lo, hi, h); o = make_obj(name, v, q); 
    if colf is not None: set_col(o, colf(get_co(o), get_no(o)))
    if len(o.data.polygons) > faces: apply_mod(o, 'DECIMATE', ratio=faces / len(o.data.polygons))
    o.data.shade_smooth(); o.data.materials.append(mat); return o
def attr_mat(name, rough=.5, bumpy=.25, sc=60, wv=False):
    m = Mat(name); a = m.n("ShaderNodeAttribute", attribute_name="Col"); pos = m.coord(); n = m.noise(sc, 4, .6, pos); c = m.mix(.4, a.outputs[0], m.ramp(n, [(.3, .72), (.7, 1.12)]), 'MULTIPLY'); c = m.mix(m.math('MULTIPLY', m.cavity(.012), .6), c, (.03, .02, .02)); return m.set(c, m.ramp(n, [(.3, rough + .12), (.7, rough - .06)]), m.bump(n, bumpy, .0015))
def shoe(P, L=.145, W=.050, heel=.016, topz=.075, vamp=.5, toe=1.0):
    """ayakkabi: burun -Y"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = np.clip((y + L) / (2 * L), 0, 1); w = W * (.80 + .28 * np.sin(np.pi * np.clip(1 - t * 1.25, 0, 1)) * toe - .10 * np.exp(-((t - .55) / .16) ** 2)); cx = .007 * np.sin(t * 3.1)
    foot = lambda g: np.sqrt(((x - cx) / (w + g)) ** 2 + (np.maximum(np.abs(y) - (L - w), 0) / (w + g)) ** 2) - 1
    sole = smax(foot(.005) * W, np.abs(z - .007) - .007, .003); hl = smax(smax(foot(.003) * W, np.abs(z - heel / 2) - heel / 2, .002), .035 - y, .003); up = heel * smoothstep(.0, .06, y)
    hgt = .034 + (topz - .034) * smoothstep(-.055, .05, y); body = ellipsoid(np.stack([x - cx, y, z - .012], -1), (0, 0, 0), (W * 1.06, L * 1.0, .001 + topz * 1.2)); shell = smax(smax(foot(0) * W, z - (hgt + .010 * np.cos(np.clip(x / W, -1, 1) * 1.5)), .022), .010 - z, .004)
    hole = smax(np.sqrt(((x - cx) / (W * .70)) ** 2 + ((y - .055) / (L * vamp)) ** 2) * W * .7 - W * .7, .024 - z, .006); return np.minimum(np.minimum(sole, hl), smax(shell, -hole, .004))
def pair(name, c_up, c_sole, mat, dx=.066, ang=7, **k):
    f = lambda P: shoe(P, **k); obs = []
    for s in (-1, 1):
        o = sdf_obj(name, f, (-.075, -.17, -.004), (.075, .17, .13), .0032, 1500, mat, lambda P, N: np.where(((P[:, 2] < .0145) & (shoe(P, **k) > -9) & (np.abs(N[:, 2]) < 2) & (P[:, 2] < .0142))[:, None], col(c_sole), np.where(((P[:, 2] < .05) & (N[:, 2] > .3) & (np.hypot(P[:, 0] / .032, (P[:, 1] - .055) / .07) < 1))[:, None], np.array(col(c_up)) * .35 + .02, col(c_up))))
        if s < 0: co = get_co(o); co[:, 0] *= -1; set_co(o, co); o.data.flip_normals()
        o.location = (s * dx, .012 * s, 0); o.rotation_euler = (0, 0, math.radians(-s * ang)); obs.append(o)
    return obs
def cat():
    def f(P):
        M = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); d = ellipsoid(P, (0, .035, .115), (.082, .095, .110)); d = smin(d, ellipsoid(P, (0, -.012, .175), (.056, .056, .085)), .05); d = smin(d, ellipsoid(P, (0, -.040, .285), (.066, .058, .056)), .035); d = smin(d, ellipsoid(M, (.024, -.088, .268), (.022, .018, .017)), .014); d = smin(d, ellipsoid(P, (0, -.098, .280), (.008, .008, .006)), .006)
        d = smin(d, smax(cone(M, (.040, -.030, .325), (.056, -.026, .372), .024, .004), -cone(M, (.042, -.046, .335), (.056, -.040, .366), .012, .003), .004), .012); d = smin(d, cone(M, (.034, -.050, .140), (.032, -.076, .018), .022, .017), .022); d = smin(d, ellipsoid(M, (.032, -.088, .013), (.019, .026, .013)), .012); d = smin(d, ellipsoid(M, (.066, .010, .055), (.036, .070, .052)), .025); d = smin(d, ellipsoid(M, (.070, -.052, .014), (.018, .032, .014)), .012)
        return smin(d, tube(P, curve_pts([(.03, .125, .03), (.12, .110, .020), (.150, .02, .020), (.110, -.055, .022), (.075, -.075, .030)], 16), np.linspace(.020, .012, 17), .004), .012)
    def c(P, N):
        base = np.tile(col("D98A45"), (len(P), 1)); s = np.sin(P[:, 2] * 210 + 6 * vnoise(P, 14, 2) + np.abs(P[:, 0]) * 40) > .45; base[s & (P[:, 1] > -.06)] = col("A85A26"); wh = (ellipsoid(P, (0, -.075, .19), (.045, .06, .085)) < 0) | (ellipsoid(P, (0, -.10, .262), (.042, .035, .026)) < 0) | ((P[:, 2] < .028) & (P[:, 1] < -.03)); base[wh] = col("F3E6CE"); base[np.linalg.norm(P - V(0, -.106, .281), axis=1) < .0085] = col("C9707A"); A = np.abs(P[:, 0])
        e = np.hypot((A - .027) / .0155, (P[:, 2] - .296) / .0135); fr = P[:, 1] < -.075; base[(e < 1.18) & fr] = col("3A2418"); base[(e < 1) & fr] = col("B9C24E"); base[(np.hypot((A - .027) / .0048, (P[:, 2] - .296) / .0125) < 1) & fr] = col("120C0A"); base[(np.hypot((P[:, 0] - np.sign(P[:, 0]) * .027 + .004) / .0034, (P[:, 2] - .3015) / .0034) < 1) & fr] = (1, 1, 1)
        base[(np.abs(P[:, 2] - .2565) < .0012 + A * .06) & (A < .014) & (P[:, 1] < -.095)] = col("5A2E22"); return base
    return [sdf_obj("kedi", f, (-.17, -.14, -.004), (.19, .18, .39), .0024, 11000, attr_mat("m_kedi", .85, .5, 130), c)]
def props():
    M = palette_mats(); A = attr_mat("m_deri", .30); S = attr_mat("m_suet", .8, .4, 140); R = {}
    kr = flat("karton", col("B98A56"), .9, .4, 90); bant = flat("bant", col("D8B676"), .35); bk = flat("sarj", col("2A5C8C"), .5, .15); siy = M["siyah"]; alt = metal("altin", col("E8B23C"), .14, .15); hamur = Mat("hamur"); ps = hamur.coord(); n = hamur.noise(26, 5, .65, ps); hamur.set(hamur.mix(hamur.ramp(n, [(.38, 0), (.62, 1)]), col("9A5420"), col("E9B866")), .55, hamur.bump(n, .7, .005)); hamur = hamur.m
    R["erkek_ayakkabi"] = pair("erkek_ayakkabi", "2A1A14", "120D0B", A)
    R["misafir_ayakkabi"] = []
    for i, (c, s, kw, px, py, a) in enumerate((("B23A48", "3A2018", dict(L=.118, W=.042, topz=.050, vamp=.72, heel=.022), 0, 0, 0), ("E4D3B0", "7A5A3A", dict(L=.120, W=.043, topz=.056, vamp=.66, heel=.030), .27, -.03, 12), ("2F4C66", "E8E2D4", dict(L=.128, W=.046, topz=.075), .02, -.31, -10), ("5E4A72", "2A2030", dict(L=.115, W=.042, topz=.050, vamp=.72, heel=.035), .30, -.33, 5))):
        for o in pair("m", c, s, A if i != 2 else S, .054, 5 + i * 3, **kw): o.matrix_world = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.LocRotScale(o.location, o.rotation_euler, None); R["misafir_ayakkabi"].append(o)
    art = np.empty((512, 512, 3), np.float32); from desen import rgb, blob; art[:] = rgb("B98A56"); art[60:330, 40:472] = rgb("1E2A38"); art[74:316, 54:458] = rgb("2F7FA8"); blob(art, 170, 260, 120, 60, .2, rgb("F2A93B"), wob=.2); blob(art, 330, 180, 150, 70, -.3, rgb("D9566A"), wob=.2); blob(art, 300, 280, 110, 40, .1, rgb("5E8A5A"), wob=.2); art[330:334] = rgb("8A6238")
    tvb = bx("tv_kutusu", (0, 0, .36), (.92, .16, .72), kr, .006); fr = bx("k", (0, -.0815, .36), (.90, .002, .70), kr, 0); fr.data.materials.clear(); planar_uv(fr, lambda p: p.x / .90 + .5, lambda p: p.z / .70 + .5); fr.data.materials.append(image_mat("tvkutu", art, bump_=.02))
    R["tv_kutusu"] = [tvb, fr, text("t", "65 İNÇ", (-.19, -.0835, .20), .17, M["beyaz"], .0006, "Arial Black.ttf"), text("t", "SİNEMA GİBİ", (-.20, -.0835, .095), .062, siy, .0006, "Arial Black.ttf"), text("t", "YENİ", (.30, -.0835, .155), .10, M["kirmizi"], .0006, "Arial Black.ttf", (90, 14, 0)), bx("b", (0, 0, .7205), (.93, .05, .003), bant, 0), bx("b", (.25, -.082, .68), (.05, .003, .09), bant, 0)]
    bv = flat("bavul", col("2F7F78"), .45, .3, 30); B = [bx("bavul", (0, 0, .30), (.42, .22, .54), bv, .035, 5)]; B += [bx("r", (x, -.112, .30), (.026, .010, .46), bv, .005, 2) for x in (-.13, -.065, 0, .065, .13)]; B += [bx("fr", (0, 0, .30), (.424, .012, .544), M["gri"], .005), pipe("tut", [(-.07, 0, .565), (-.07, 0, .72), (-.055, 0, .735), (.055, 0, .735), (.07, 0, .72), (.07, 0, .565)], .009, siy, 10), bx("kl", (.19, -.114, .42), (.03, .012, .05), M["pirinc"], .003)]; B += [lathe("tk", [(0, -.016), (.026, -.016), (.030, -.010), (.030, .010), (.026, .016), (0, .016)], (x, y, .030), siy, 16, 'X') for x in (-.17, .17) for y in (-.075, .075)]
    tr = make_obj("simit", *(lambda R0, r, n, m: (np.array([((R0 + r * math.cos(b)) * math.cos(a), r * math.sin(b) * .82, (R0 + r * math.cos(b)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for b in np.linspace(0, 2 * math.pi, m, endpoint=False)]), [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]))(.150, .060, 48, 16)); P = get_co(tr); k = (np.floor((np.arctan2(P[:, 2], P[:, 0]) / (2 * np.pi) + .5) * 8 + .001).astype(int) % 2); set_col(tr, np.where(k[:, None] > 0, col("F2EBDC"), col("E2574C"))); tr.data.materials.append(attr_mat("m_simit", .28, .1)); tr.location = (.05, -.185, .235); tr.rotation_euler = (math.radians(-14), 0, math.radians(8)); B.append(tr); R["bavul"] = B
    T_ = [lathe("borek", [(0, 0), (.165, 0), (.182, .030), (.188, .032), (.186, .036), (.176, .034), (.160, .006), (0, .006)], (0, 0, 0), metal("tepsi", col("9AA0A2"), .28), 36), lathe("hm", [(0, .034), (.10, .035), (.150, .030), (.166, .018), (.166, .006)], (0, 0, 0), hamur, 36)]
    for k in range(9): a = k * .70; T_.append(pipe("rulo", [(math.cos(a + t) * (.150 - k * .0155), math.sin(a + t) * (.150 - k * .0155), .037 + .002 * math.sin(t * 3 + k)) for t in np.linspace(0, 6.1, 34)], .0098, hamur, 8)) if k < 9 else None
    R["borek"] = T_
    R["altin_bilezik"] = [make_obj("altin_bilezik", *(lambda R0, r, n, m, dz: (np.array([((R0 + r * math.cos(b) * (1 + .5 * (i % 2))) * math.cos(a), (R0 + r * math.cos(b) * (1 + .5 * (i % 2))) * math.sin(a), dz + r * 1.5 * math.sin(b)) for i, a in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False)) for b in np.linspace(0, 2 * math.pi, m, endpoint=False)]), [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]))(.0445 + .0012 * (q % 2), .0040, 44, 8, q * .0125)) for q in range(5)]; [o.data.materials.append(alt) for o in R["altin_bilezik"]]
    sr = flat("matkap_g", col("E08A2A"), .42, .2, 60); R["matkap"] = [bx("matkap", (0, 0, .165), (.052, .165, .066), sr, .018, 4), bx("sap", (0, .045, .085), (.040, .050, .130), sr, .014, 4, (12, 0, 0)), bx("aku", (0, .055, .022), (.066, .105, .044), siy, .010, 3), bx("tetik", (0, .012, .122), (.020, .016, .034), siy, .005), lathe("mandren", [(0, -.045), (.012, -.045), (.022, -.020), (.024, .012), (.024, .030)], (0, -.105, .165), siy, 18, 'Y')]; R["matkap"][-1].rotation_euler = (-math.pi / 2, 0, 0); R["matkap"].append(pipe("uc", [(0, -.140, .165), (0, -.225, .165)], .0042, M["gri"], 8)); R["matkap"].append(bx("et", (.0265, .0, .168), (.002, .10, .030), siy, 0))
    K = []
    for (x, y, z, w, d, h, a) in ((0, 0, 0, .40, .30, .26, 4), (.02, .01, .26, .32, .25, .20, -9), (-.03, 0, .46, .22, .18, .13, 14)):
        q = [bx("kargo_kutulari", (0, 0, h / 2), (w, d, h), kr, .005), bx("b", (0, 0, h + .0008), (w * 1.003, .045, .0025), bant, 0), bx("b", (0, -d / 2 - .0008, h * .78), (.045, .0025, h * .45), bant, 0), bx("et", (w * .22, -d / 2 - .001, h * .42), (w * .36, .002, h * .40), M["kagit"], 0)] + [bx("ck", (w * .22 + (j - 6) * w * .024, -d / 2 - .0023, h * .36), (w * (.006 + .008 * (j * 7 % 3)), .001, h * .16), siy, 0) for j in range(13)] + [text("t", "NURTEN ŞEN", (w * .22, -d / 2 - .0025, h * .54), w * .045, siy, .0003, "Arial Bold.ttf")]
        for o in q: o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.LocRotScale(o.location, o.rotation_euler, None)
        K += q
    R["kargo_kutulari"] = K; R["kedi"] = cat()
    zr = flat("zarf_k", col("E6D3A8"), .9, .3, 90); R["zarf"] = [bx("zarf", (0, 0, 0), (.20, .010, .12), zr, .003)]; fl = make_obj("kap", np.array([(-.1, -.0062, .06), (.1, -.0062, .06), (0, -.0085, -.010)]), [(0, 2, 1)], False); fl.data.materials.append(flat("zarf_kapak", col("D3BC8A"), .9)); apply_mod(fl, 'SOLIDIFY', thickness=.0015); R["zarf"] += [fl, lathe("muhur", [(0, .004), (.012, .0045), (.0165, .003), (.017, 0)], (0, -.0085, -.004), M["kirmizi"], 18, 'Y')]
    gl = flat("cam", col("C8D8D2"), .08, .02); cy = flat("cay", col("9A3414"), .1, .02); R["cay"] = [lathe("cay", [(0, .004), (.052, .004), (.066, .012), (.070, .012), (.056, .0), (0, 0)], (0, 0, 0), M["beyaz"], 28), lathe("bd", [(.020, .010), (.026, .014), (.0265, .035), (.0195, .060), (.022, .080), (.029, .098)], (0, 0, 0), cy, 24), lathe("bd2", [(.0215, .080), (.0305, .100), (.0288, .100), (.021, .082)], (0, 0, 0), gl, 24), lathe("yuz", [(0, .092), (.0265, .092)], (0, 0, 0), cy, 24), pipe("ksk", [(.055, -.035, .014), (.02, -.052, .018), (-.035, -.050, .016)], .0028, M["gri"], 8, 10)]
    log("ipuclari", len(R)); return R
if __name__ == "__main__":
    sc = reset(); R = props(); D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Ipucu"); os.makedirs(D, exist_ok=True); J = {}
    for k, obs in R.items():
        for o in obs:
            active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o = join(obs, "IP_" + k); me = o.data
        uv = me.uv_layers.new(name="Atlas"); me.uv_layers.active = uv; uv.active_render = True; J[k] = o
    if MODE == "bak":
        for i, (k, o) in enumerate(J.items()): o.location = ((i % 4 - 1.5) * .95, -(i // 4) * 1.0, 0); o.scale = (1,) * 3 if k in ("tv_kutusu", "bavul", "kargo_kutulari") else (1.9,) * 3
        studio((0, -1, .3), 2.2); bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(Mat("z").set(col("B9AF9C"), .8)); shot(f"{PREV}/ipuclari.png", cam((0, -9, 5.2), (0, -1.0, .15), 82), (1300, 1000), 32); sys.exit(0)
    obs = list(J.values()); W = dict(altin_bilezik=2.6, kedi=1.7, zarf=1.6, cay=2.2, matkap=1.6, erkek_ayakkabi=1.4, borek=1.6)
    for o in obs: active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    def alls(): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    alls(); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for k, o in J.items(): u = o.data.uv_layers["Atlas"]; a = np.empty(len(o.data.loops) * 2, np.float32); u.data.foreach_get("uv", a); u.data.foreach_set("uv", a * W.get(k, 1.0))
    alls(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.002, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); S = 2048; b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = False; out = {}
    for k, t, smp in (("A", 'DIFFUSE', 10), ("N", 'NORMAL', 6), ("R", 'ROUGHNESS', 4), ("O", 'AO', 64)):
        im = bpy.data.images.new("b" + k, S, S, alpha=False); im.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"; im.generated_color = dict(A=(.4, .35, .3, 1), N=(.5, .5, 1, 1), R=(.7, .7, .7, 1), O=(1, 1, 1, 1))[k]; sc.cycles.samples = smp
        for mt in {m for o in obs for m in o.data.materials if m}: nt = mt.node_tree; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "Atlas"; nt.links.new(u.outputs[0], nd.inputs[0]); nt.nodes.active = nd
        for i, o in enumerate(obs):
            for p in obs: p.hide_render = p is not o
            active(o); bpy.ops.object.bake(type=t)
        a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); out[k] = a.reshape(S, S, 4)[::-1, :, :3].copy(); log("bake", k)
    np_image("a", out["A"], f"{D}/T_ipucu_A.png"); np_image("n", out["N"], f"{D}/T_ipucu_N.png", False); np_image("m", np.stack([out["O"][..., 0], 1 - out["R"][..., 0], np.zeros((S, S))], -1), f"{D}/T_ipucu_M.png", False)
    mt = bpy.data.materials.new("M_ipucu")
    for o in obs:
        [o.data.uv_layers.remove(u) for u in [u for u in o.data.uv_layers if u.name != "Atlas"]]; [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; o.data.materials.clear(); o.data.materials.append(mt); [setattr(p, "material_index", 0) for p in o.data.polygons]; apply_mod(o, 'TRIANGULATE'); o.hide_render = False
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.ops.export_scene.fbx(filepath=f"{D}/Ipuclari.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', use_tspace=True, bake_anim=False); log("ucgen", {k: len(o.data.polygons) for k, o in J.items()})
    # isik veren yuzeyler ayri
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); M = palette_mats(); G = build(M); keep = []
    for n, k in (("lamba_c", "sahanlik"), ("otomat_d", "sahanlik"), ("avize", "hol"), ("tv_e", "hol")):
        o = next(o for o in G[k] if o.name.split(".")[0] == n); active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); c = get_co(o); m = (c.max(0) + c.min(0)) / 2; set_co(o, (c - m) * 1.012 + m); 
        if n == "tv_e": planar_uv(o, lambda p: (p.x + .60) / .54 + .5, lambda p: (p.z - .915) / .42 + .5, "E"); [o.data.uv_layers.remove(u) for u in [u for u in o.data.uv_layers if u.name != "E"]]
        o.name = "ISIK_" + n; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new("M_" + n)); keep.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in keep]; bpy.ops.export_scene.fbx(filepath=f"{D}/../Mekan/SM_isiklar.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', bake_anim=False); log("bitti")
