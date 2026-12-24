"""Mekan bake: benzersiz UV'ye renk/normal/parlaklik + 4 kanalli isik haritasi (R lamba, G gun, B ev, A tv). Kullanim: mekan_bake.py sahanlik|hol|kapi|isik_sahanlik|isik_hol|isik_kapi"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mekan import *
DA = next((a for a in sys.argv if a in ("necla", "sukru", "kaan", "riza")), None)
if DA: import daire as DR
JOB = sys.argv[-1]; PART = JOB.replace("isik_", ""); LIGHT = JOB.startswith("isik_")
RES = dict(sahanlik=4096, hol=2048, kapi=2048)[PART]; LRES = dict(sahanlik=2048, hol=1024, kapi=512)[PART]
D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Mekan", *([DA.capitalize()] if DA else [])); os.makedirs(D, exist_ok=True)
CAM = np.array((0, -3.75, 1.30))
def solo(o): active(o)
def prep():
    """uv: kameraya yakinlik ve gorunurluge gore olcekli adalar"""
    M_ = palette_mats(); E_ = {}
    if DA: G, E_, _ = DR.kur(DA, M_)
    else: G = build(M_)
    J = {}
    for k, obs in G.items():
        obs = [o for o in obs if o]
        for o in obs:
            if o.data.users > 1: o.data = o.data.copy()
            active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        J[k] = obs
        if k == "kapi": [o.__setitem__("kapi", 1) for o in obs]
    if DA and PART == "hol" and E_: isik_fbx(G, E_)
    return J
def isik_fbx(G, E_):
    """isik veren yuzeyler: sisirilmis ayri kopyalar"""
    keep = []; S_ = {o.name.split(".")[0]: o for o in G["sahanlik"]}; GR = dict(E_, otomat_d=[S_["otomat_d"]], **({"lamba_c": [S_["lamba_c"]]} if "lamba_c" in S_ else {}))
    for n, obs in GR.items():
        C = []
        for o in obs:
            c = copy_obj(o, "k_" + n); active(c); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); co = get_co(c); m = (co.max(0) + co.min(0)) / 2; boy = max(co.max(0) - co.min(0)); no = get_no(c); set_co(c, co + no * min(.0022, boy * .03)); [c.data.uv_layers.remove(u) for u in list(c.data.uv_layers)]; C.append(c)
        j = join(C, "ISIK_" + n) if len(C) > 1 else C[0]; j.name = "ISIK_" + n; j.data.materials.clear(); j.data.materials.append(bpy.data.materials.new("M_" + n)); [setattr(p, "material_index", 0) for p in j.data.polygons]; u = j.data.uv_layers.new(name="E"); 
        if n == "tv_e" and DA == "sukru": planar_uv_(j)
        keep.append(j)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in keep]; bpy.ops.export_scene.fbx(filepath=f"{D}/SM_isiklar.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', bake_anim=False); [bpy.data.objects.remove(o) for o in keep]
def planar_uv_(o):
    uv = o.data.uv_layers["E"]
    for l in o.data.loops: p = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = ((p.x + .60) / .54 + .5, (p.z - .915) / .42 + .5)
def make_uv(obs):
    ob = join(obs, "SM_" + PART); active(ob); me = ob.data
    while len(me.uv_layers) >= 8: me.uv_layers.remove(me.uv_layers[-1])
    uv = me.uv_layers.new(name="Atlas"); me.uv_layers.active = uv; uv.active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=.2, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # kameraya donuk olmayan / uzak yuzeyler daha az doku alir (sabit kamera)
    bm = bmesh.new(); bm.from_mesh(me); ul = bm.loops.layers.uv["Atlas"]; seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        isl, st = [], [f0]; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f)
            for l in f.loops:
                g = l.link_loop_radial_next
                if g is l or g.face in seen: continue
                if (l[ul].uv - g.link_loop_next[ul].uv).length < 1e-5 and (l.link_loop_next[ul].uv - g[ul].uv).length < 1e-5: seen.add(g.face); st.append(g.face)
        A = sum(f.calc_area() for f in isl) + 1e-9; c = sum((f.calc_center_median() * f.calc_area() for f in isl), Vector()) / A; n = sum((f.normal * f.calc_area() for f in isl), Vector()); v = Vector(CAM) - c; dist = v.length; fc = max((f.normal.dot(v.normalized()) for f in isl))
        k = min(1.35, 3.75 / dist); half = .52 * max(dist, .5) if PART != "hol" else 9
        if fc <= .02 and PART != "kapi": k *= .10
        elif PART == "sahanlik" and abs(c.x) > 1.25 and A < .5: k *= .3
        if PART == "sahanlik" and A > 3: k *= .62 if n.normalized().z < -.5 else .80
        for f in isl:
            for l in f.loops: l[ul].uv *= k
    bm.to_mesh(me); bm.free(); active(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0012, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); return ob
def add_target(ob, im):
    for m in ob.data.materials:
        nt = m.node_tree; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "Atlas"; nt.links.new(uvn.outputs[0], nd.inputs[0])
        for x in nt.nodes: x.select = False
        nd.select = True; nt.nodes.active = nd
def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3].copy()
def denoise(im, r):   # kenar koruyan basit yumusatma
    return im
sc = reset(); BL = f"{ROOT}/mekan_{DA + '_' if DA else ''}{PART}.blend"
if not LIGHT:
    J = prep(); ob = make_uv(J[PART]); log("uv", len(ob.data.polygons))
    for k, obs in J.items():
        if k != PART: [setattr(o, "hide_render", True) for o in obs]
    bpy.ops.object.select_all(action='DESELECT'); b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.margin = 8; b.margin_type = 'EXTEND'; b.use_clear = True
    # AO komsu yuzeylerle birlikte hesaplansin diye sahne tam
    out = {}
    for k, t, smp in (("A", 'DIFFUSE', 10), ("N", 'NORMAL', 8), ("R", 'ROUGHNESS', 4)):
        im = bpy.data.images.new("b" + k, RES, RES, alpha=False); im.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"; im.generated_color = (.4, .35, .3, 1) if k == "A" else (.5, .5, 1, 1) if k == "N" else (.7, .7, .7, 1)
        add_target(ob, im); active(ob); sc.cycles.samples = smp; bpy.ops.object.bake(type=t); out[k] = pixels(im); log("bake", k)
    if DA: yr = lambda a: a.reshape(RES // 2, 2, RES // 2, 2, 3).mean((1, 3)); out["N"], out["R"] = yr(out["N"]), yr(out["R"])
    q = len(out["R"]); np_image("a", out["A"], f"{D}/T_{PART}_A.png"); np_image("n", out["N"], f"{D}/T_{PART}_N.png", False); np_image("m", np.stack([np.ones((q, q)), 1 - out["R"][..., 0], np.zeros((q, q))], -1), f"{D}/T_{PART}_M.png", False)
    # sade kopya: tek malzeme, tek uv -> fbx
    c = copy_obj(ob, "SM_" + PART); [c.data.uv_layers.remove(u) for u in [u for u in c.data.uv_layers if u.name != "Atlas"]]; c.data.materials.clear(); c.data.materials.append(bpy.data.materials.new("M_" + PART)); [setattr(p, "material_index", 0) for p in c.data.polygons]
    apply_mod(c, 'TRIANGULATE'); ob.name = "yuksek"; c.name = "SM_" + PART; bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c
    if PART == "kapi": c.location = (-(W2 - .006), -.085, 0); bpy.ops.object.transform_apply(location=True)
    bpy.ops.export_scene.fbx(filepath=f"{D}/SM_{PART}.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', use_space_transform=True, bake_space_transform=True, mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False); bpy.data.objects.remove(c)
    log("ucgen", sum(len(p.vertices) - 2 for p in ob.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=BL)
else:
    bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, "use", d.type == 'METAL') for d in p.devices]; sc.cycles.device = 'GPU'
    ob = bpy.data.objects["yuksek"]; [setattr(o, "hide_render", False) for o in sc.objects]; L = DR.isiklar(DR.isik_tarif(DA)) if DA else lights(); piv = Vector((W2 - .006, .085, 0)); Rm = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-84), 4, 'Z') @ Matrix.Translation(-piv)
    if PART == "hol":                       # kapi acikken pisir
        for o in sc.objects:
            if DA:
                if o.get("kapi"): o.matrix_world = Rm @ o.matrix_world
            elif o.type == 'MESH' and o is not ob and any(m and m.name.startswith("ceviz") for m in o.data.materials) and abs(o.bound_box[0][1]) < .4 and max(v[1] for v in o.bound_box) < .2 and max(v[2] for v in o.bound_box) > .0 and o.name.split(".")[0] in ("kanat", "seren", "kayit", "cita", "gobek", "orta"): o.matrix_world = Rm @ o.matrix_world
    b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = True; sc.cycles.samples = 192; sc.cycles.max_bounces = 6; sc.cycles.use_denoising = True; sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    im = bpy.data.images.new("lm", LRES, LRES, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"; add_target(ob, im); ch = []
    for k in ("lamba", "gun", "ev", "tv"):
        for q, ls in L.items(): [setattr(l, "hide_render", q != k) for l in ls]
        if k == "gun": sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .10
        else: sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
        active(ob); bpy.ops.object.bake(type='DIFFUSE'); a = pixels(im); ch.append(a.mean(-1)); log("isik", k, "ort", round(float(a.mean()), 3), "p99", round(float(np.percentile(a, 99)), 2))
    LM = np.stack(ch, -1); enc = np.sqrt(np.clip(LM / 4.0, 0, 1)); h, w = enc.shape[:2]
    im2 = bpy.data.images.new("lmo", w, h, alpha=True); im2.colorspace_settings.name = "Non-Color"; im2.alpha_mode = 'CHANNEL_PACKED'; im2.pixels.foreach_set(enc[::-1].astype(np.float32).ravel()); im2.filepath_raw = f"{D}/T_{PART}_L.png"; im2.file_format = 'PNG'; im2.save(); log("bitti")
