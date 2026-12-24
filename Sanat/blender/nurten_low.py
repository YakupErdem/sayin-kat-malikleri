"""Nurten Teyze: 3. asama, retopo (QuadriFlow) + dikis/UV + paketleme + bake. Kullanim: nurten_low.py kafa|govde"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import nurten_form as F, nurten_high as H
G = sys.argv[-1]; SIZE = 2048
TARGET = dict(kafa=1900, yemeni=2100, dugum=520, sac=620, kas=170, kapak=260, elbise=2100, yelek=1900, kol=620, el=1050, bacak=260, ayak=420, taban=260, terlik=420)
SETS = dict(kafa=["kafa", "yemeni", "dugum", "sac", "kas", "kapak"], govde=["elbise", "yelek", "kol", "el", "bacak", "ayak", "taban", "terlik"])

def hidden(name, P, N=None):
    r = F.rim(P); z = P[:, 2]
    if name == "kafa": return ((F._hood(P, .004) < 0) & (r > .040)) | (z < .885)
    if name == "yemeni": return (np.einsum('ij,ij->i', N, P - np.array((0, .02, 1.10))) < 0) & (r > .085) & (P[:, 1] > .045)
    if name == "sac": return (r > .036) | (ellipsoid(P, (0, .012, 1.205), (.1705, .1765, .1785)) < 0)
    if name == "elbise":
        inner = (np.einsum('ij,ij->i', N[:, :2], P[:, :2]) < 0) & (z < .50) & (z > .235)
        return inner | (F.vest_open(P) > .040) & (z > .56) & (z < .80) & (np.linalg.norm(F.mir(P) - V(.205, 0, .80), axis=1) > .11) | (N[:, 2] < -.7) & (z > .24) & (z < .5)
    if name == "yelek": return (np.einsum('ij,ij->i', N[:, :2], P[:, :2]) < 0) & (F.vest_open(P) > .020) & (N[:, 2] > -.75)
    if name == "bacak": return z > .30
    if name == "ayak": return z < .030
    return np.zeros(len(P), bool)

def prune(ob, mask):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(mask[v.index] for v in f.verts)], context='FACES')
    # kucuk kopuk parcalari at
    seen, comps = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            a = st.pop(); c.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        comps.append(c)
    big = max(len(c) for c in comps)
    for c in comps:
        if len(c) < big * .06: bmesh.ops.delete(bm, geom=c, context='VERTS')
    # manifold olmayan tekil uclari temizle
    for _ in range(3):
        bad = [v for v in bm.verts if not v.is_manifold and not v.is_boundary] + [v for v in bm.verts if v.is_boundary and sum(e.is_boundary for e in v.link_edges) > 2]
        if not bad: break
        bmesh.ops.delete(bm, geom=list(set(bad)), context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

TARGET_FULL = dict(kafa=6000, yemeni=6000, dugum=640, sac=1500, kas=460, kapak=1100, elbise=6500, yelek=5200, kol=760, el=1250, bacak=520, ayak=560, taban=300, terlik=760)
def astar_at(lo):
    """yemeninin astari (kafaya bakan ic katman) hic gorunmez: yuz kenarindan 3 cm iceriye kadar birak, gerisini sil"""
    C = np.array([p.center for p in lo.data.polygons]); at = (F._hood(C, 0) < .0163) & (F.rim(C) > .030); bm = bmesh.new(); bm.from_mesh(lo.data); bm.faces.ensure_lookup_table(); n = len(bm.faces)
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(at)[0]], context='FACES'); bm.to_mesh(lo.data); bm.free(); lo.data.update(); prune(lo, np.zeros(len(lo.data.vertices), bool)); bm = bmesh.new(); bm.from_mesh(lo.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=10); bm.to_mesh(lo.data); bm.free(); log("astar silindi", n, "->", len(lo.data.polygons))

def retopo(name, high):
    """temiz manifold (voxel) -> QuadriFlow dortgen akis -> gorunmeyen yuzeyi at -> yuksek modele oturt"""
    h = F.PARTS[name][3]; v, q = F.build(name, h * 1.4); lo = make_obj("lo_" + name, v, q); active(lo); how = "quadriflow"
    lo.data.remesh_voxel_size = h * 1.25; lo.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh(); apply_mod(lo, 'SMOOTH', factor=.5, iterations=2); n0 = len(lo.data.polygons)
    try:
        if name == "yemeni":      # ince kivrim: birkac tohum dene, voxel yuzeyine en sadik kalani sec (en buyuk sapma olculur)
            from mathutils.bvhtree import BVHTree
            src = lo.data.copy(); smp = get_co(lo); smp = smp[(smp[:, 1] < .05) & (smp[:, 2] > 1.05)][::7]; best = None
            for sd, tf in ((11, 9000),):      # 6 tohum olculdu: 11/9000 en iyi (4.63 mm)
                lo.data = src.copy(); active(lo); bpy.ops.object.quadriflow_remesh(target_faces=tf, seed=sd)
                if len(lo.data.polygons) > 16000: continue
                bv = BVHTree.FromPolygons([v.co for v in lo.data.vertices], [tuple(p.vertices) for p in lo.data.polygons]); dv = np.array([bv.find_nearest(q)[3] for q in smp]); sc_ = float(np.sort(dv)[-20:].mean()); log("yemeni tohum", sd, tf, len(lo.data.polygons), "sapma mm", round(sc_ * 1000, 2))
                if best is None or sc_ < best[0]: best = (sc_, lo.data)
            lo.data = best[1]; active(lo); r = {'FINISHED'}
        else: r = bpy.ops.object.quadriflow_remesh(target_faces=TARGET_FULL[name], seed=3)
        if 'FINISHED' not in r or len(lo.data.polygons) > TARGET_FULL[name] * 2.5: how = "decimate"
    except RuntimeError as e: how = "decimate"; log("quadriflow olmadi", name, str(e).strip()[:90])
    if how == "decimate": apply_mod(lo, 'DECIMATE', ratio=min(1, TARGET_FULL[name] * 2 / (n0 * 2)))
    if name == "yemeni": astar_at(lo)
    if name in ("kafa", "sac", "elbise", "yelek", "bacak", "ayak"): prune(lo, hidden(name, get_co(lo), get_no(lo)))
    loc, ro = high.location.copy(), high.rotation_euler.copy(); high.location = (0, 0, 0); high.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    apply_mod(lo, 'SHRINKWRAP', target=high, wrap_method='NEAREST_SURFACEPOINT'); lo.data.shade_smooth(); lo.location, lo.rotation_euler = loc, ro; high.location, high.rotation_euler = loc, ro; bpy.context.view_layer.update()
    quads = sum(len(p.vertices) == 4 for p in lo.data.polygons); log(f"{name}: {how} {len(lo.data.polygons)} yuz, %{100 * quads // max(1, len(lo.data.polygons))} dortgen"); return lo

def unwrap(ob, name):
    active(ob); me = ob.data
    for u in list(me.uv_layers): me.uv_layers.remove(u)
    me.uv_layers.new(name="UVMap"); co = get_co(ob); smart = name in ("el", "dugum", "taban", "terlik", "ayak", "bacak", "kas") or name.startswith("agiz")
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if smart: bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=.004, area_weight=.3)
    else:
        bpy.ops.object.mode_set(mode='OBJECT'); ax = (F.WR - F.SH) / np.linalg.norm(F.WR - F.SH)
        if name == "kapak":
            for e in me.edges:
                a, b = co[e.vertices[0]], co[e.vertices[1]]
                if (a[0] * b[0] <= 0) and a[1] > 0 or (np.linalg.norm(a) - F.EYE_R - .0034) * (np.linalg.norm(b) - F.EYE_R - .0034) < 0 and max(a[2], b[2]) < .004: e.use_seam = True
        else:       # dikis, iki yanindaki yuz farkli tarafta kalan kenarlardan gecer: kopuksuz cizgi olur
            bm = bmesh.new(); bm.from_mesh(me)
            for e in bm.edges:
                e.seam = False
                if len(e.link_faces) != 2: continue
                A, B = [np.array(f.calc_center_median()) for f in e.link_faces]; m = (A + B) / 2
                if name == "kol": pa, pb = A - F.SH, B - F.SH; e.seam = bool(pa[1] * pb[1] <= 0 and ((m[0] - F.SH[0]) * ax[2] - (m[2] - F.SH[2]) * ax[0] > 0)); continue
                s = A[0] * B[0] <= 0 and m[1] > 0
                if name == "yemeni":
                    h = F._hood(np.array([A, B]), 0); s = s or (A[0] * B[0] <= 0 and m[2] < 1.05) or ((h[0] - .0215) * (h[1] - .0215) < 0 and F.rim(np.array([A, B])).max() < .03)      # cene alti (dugumun arkasi) + kenar kivriminin ici
                if name == "elbise": s = s or (A[2] - .215) * (B[2] - .215) < 0
                e.seam = bool(s)
            bm.to_mesh(me); bm.free()
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004)
    bpy.ops.object.mode_set(mode='OBJECT')

def pack(lows):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in lows: o.select_set(True)
    bpy.context.view_layer.objects.active = lows[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in lows:
        k = 1.5 if o.name == "lo_kafa" or "agiz" in o.name else (1.35 if o.name in ("lo_kapak", "lo_kas") else 1.25 if o.name == "lo_el" else 1.0)
        a = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get("uv", a); o.data.uv_layers[0].data.foreach_set("uv", a * k)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.004, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')

def topo():
    sc = reset(); obs = []
    for n in (["kafa", "sac", "elbise"] if "t1" in sys.argv else ["bacak", "ayak", "yemeni", "yelek", "kol", "el", "terlik", "kapak", "kas", "dugum", "taban"]):
        v, q = F.build(n, F.PARTS[n][3] * 1.5); hi = make_obj(n, v, q); l = retopo(n, hi); bpy.data.objects.remove(hi); obs.append(l)
        if n == "kapak": l.location = F.EYE_C; l.rotation_euler = (math.radians(-14), 0, 0)
        w = copy_obj(l, "w_" + n); apply_mod(w, 'WIREFRAME', thickness=.0011, use_replace=True); w.data.materials.clear(); w.data.materials.append(bpy.data.materials.get("tel") or Mat("tel").set(col("1D2A36"), .6)); l.data.materials.append(bpy.data.materials.get("kil") or Mat("kil").set(col("D9CDB8"), .6))
    studio((0, 0, .8), 1.0); shot(f"{PREV}/topoloji_{'1' if 't1' in sys.argv else '2'}.png", cam((-1.0, -3.4, 1.1), (0, 0, .74), 80), (900, 1200), 24)
def main():
    bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/nurten_high.blend"); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'
    for im in bpy.data.images: im.colorspace_settings.name = "Non-Color" if im.name.endswith("_h") else "sRGB"
    pairs = [(n, bpy.data.objects[n], retopo(n, bpy.data.objects[n])) for n in SETS[G]]
    if G == "kafa":
        lipm = H.clay("m_dudak", .42, 0)
        for n in F.MOUTHS:
            h = H.mouth_high(n, lipm); l = copy_obj(h, "lo_agiz_" + n); l.data.materials.clear(); l.data.color_attributes.remove(l.data.color_attributes[0])
            P = get_co(l); prune(l, P[:, 1] > F.surf_y(P[:, 0], P[:, 2]) + .0030); apply_mod(l, 'DECIMATE', ratio=520 / max(521, len(l.data.polygons) * 2)); l.data.shade_smooth(); pairs.append(("agiz_" + n, h, l)); log("agiz", n, len(l.data.polygons))
    lows = [l for _, _, l in pairs]
    for (n, h, l) in pairs: unwrap(l, n)
    pack(lows)
    for l in lows: apply_mod(l, 'TRIANGULATE', keep_custom_normals=False) if False else apply_mod(l, 'TRIANGULATE')
    log("uv paketlendi")
    if os.environ.get("UVDENE"):
        for l in lows:
            if "agiz" in l.name: continue
            l.data.calc_loop_triangles(); u = np.array([x.uv for x in l.data.uv_layers[0].data]); co = get_co(l); T = np.array([t.loops for t in l.data.loop_triangles]); V_ = np.array([t.vertices for t in l.data.loop_triangles]); q = u[T]; g = co[V_]
            ua = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) / 2; ga = np.linalg.norm(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), axis=1) / 2; print("SONUC", l.name, len(set(p.loop_total for p in l.data.polygons)), "px/mm p1,5,50,95", np.percentile(np.sqrt(ua / np.maximum(ga, 1e-12)) * SIZE / 1000, [1, 5, 50, 95]).round(2), "uv payi", ua.sum().round(3))
        bpy.ops.wm.save_as_mainfile(filepath="/private/tmp/claude-501/s/497775533438/scratchpad/uvdene_" + G + ".blend"); sys.exit()
    bm = bpy.data.materials.new("bake"); bm.use_nodes = True; nt = bm.node_tree; ims = {}
    for k in ("A", "N", "R", "O"):
        im = bpy.data.images.new(f"T_Nurten_{G}_{k}", SIZE, SIZE, alpha=False, float_buffer=False); im.colorspace_settings.name = "sRGB" if k == "A" else "Non-Color"
        im.generated_color = dict(A=(.5, .4, .35, 1), N=(.5, .5, 1, 1), R=(.7, .7, .7, 1), O=(1, 1, 1, 1))[k]; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im; ims[k] = nd
    for l in lows: l.data.materials.clear(); l.data.materials.append(bm)
    static = {"kafa", "yemeni", "dugum", "sac", "elbise", "yelek", "kol"}
    allobj = [o for o in sc.objects if o.type == 'MESH']; b = sc.render.bake; b.use_selected_to_active = True; b.use_clear = False; b.margin = 10; b.margin_type = 'EXTEND'; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.normal_space = 'TANGENT'
    sc.world = sc.world or bpy.data.worlds.new("w")
    for n, h, l in pairs:
        ext = .0022 if n.startswith("agiz") else .004 if n in ("kas", "kapak", "sac", "el", "terlik", "ayak") else .007; b.cage_extrusion = ext; b.max_ray_distance = ext * 2.4
        for k, typ, smp in (("A", 'DIFFUSE', 6), ("N", 'NORMAL', 6), ("R", 'ROUGHNESS', 2), ("O", 'AO', 48)):
            for o in allobj: o.hide_render = not (o in (h, l) or (k == "O" and o.name in static and n not in ("kas", "kapak") ))
            for o in bpy.context.selected_objects: o.select_set(False)
            kendi = k == "O" and n == "yemeni"      # ince kumas: golgeyi dusuk modelin kendisinden al, katlar arasi karisma olmasin
            b.use_selected_to_active = not kendi
            if kendi: h.hide_render = True
            h.select_set(not kendi); l.select_set(True); bpy.context.view_layer.objects.active = l; nt.nodes.active = ims[k]; sc.cycles.samples = smp
            bpy.ops.object.bake(type=typ)
        log("bake", n)
    out = {}
    for k in ims: im = ims[k].image; a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); out[k] = a.reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()
    D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Nurten"); os.makedirs(D, exist_ok=True)
    np_image("a", out["A"], f"{D}/T_Nurten_{G}_A.png", True); np_image("n", out["N"], f"{D}/T_Nurten_{G}_N.png", False)
    np_image("m", np.stack([out["O"][..., 0], 1 - out["R"][..., 0], np.zeros((SIZE, SIZE))], -1), f"{D}/T_Nurten_{G}_M.png", False)
    for o in list(sc.objects):
        if not o.name.startswith("lo_"): bpy.data.objects.remove(o)
        else: o.hide_render = False
    log("toplam ucgen", sum(len(o.data.polygons) for o in lows)); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/nurten_low_{G}.blend")
if __name__ == "__main__": (topo if G == "topo" else main)()
