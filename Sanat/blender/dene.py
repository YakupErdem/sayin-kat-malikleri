import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv.append("kafa")
import nurten_low as L
from nurten_low import *
bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/nurten_high.blend"); hi = bpy.data.objects["yemeni"]
def st(o, n):
    bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if e.is_boundary]; P = np.array([list(((e.verts[0].co + e.verts[1].co) / 2)) for e in b]) if b else np.zeros((0, 3)); f = P[(P[:, 1] < -.05) & (P[:, 2] > 1.25)] if len(P) else P
    print("ST", n, "yuz", len(bm.faces), "kenar", len(b), "on-ust", len(f), f[:4].round(3).tolist(), "r", F.rim(f).round(3).tolist()[:6] if len(f) else ""); bm.free()
st(hi, "high"); h = F.PARTS["yemeni"][3]; print("ST h", h)

sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; c = cam((-.25, -1.25, 1.30), (0, -.05, 1.24), 70); sc.camera = c; sc.render.resolution_x = 500; sc.render.resolution_y = 430
def R(o, n):
    for q in sc.objects: q.hide_render = q is not o
    sc.render.filepath = f"{PREV}/dene_{n}.png"; bpy.ops.render.render(write_still=True)
hi.rotation_euler = (0, 0, 0); hi.location = (0, 0, 0)
def go(n, b, vx, sm, wrap):
    v, q = F.build("yemeni", h * b); lo = make_obj("lo_" + n, v, q); active(lo); lo.data.shade_smooth(); lo.data.remesh_voxel_size = h * vx; bpy.ops.object.voxel_remesh()
    if sm: apply_mod(lo, 'SMOOTH', factor=.5, iterations=sm)
    if n == "a": R(lo, "vox")
    bpy.ops.object.quadriflow_remesh(target_faces=6000, seed=3); print("ST", n, len(lo.data.polygons)); lo.data.shade_smooth()
    if n == "a": R(lo, "qf")
    apply_mod(lo, 'SHRINKWRAP', target=hi, wrap_method=wrap); lo.data.shade_smooth(); R(lo, n)
lo = retopo("yemeni", hi); R(lo, "x"); import shutil; shutil.copy(f"{PREV}/dene_x.png", f"{PREV}/dene.png")
