import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/nurten_rig.blend"); sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
D = os.path.join(ROOT, "..", "SayinKatMalikleri", "Assets", "Sanat", "Nurten"); m = bpy.data.materials["M_Nurten_Kafa"]; m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{D}/T_Nurten_kafa_A.png"); m.node_tree.nodes.active = t
for o in sc.objects:
    if o.name.startswith("Agiz_"): o.hide_render = o.name != "Agiz_kapali"
    if o.name == "Nurten_Susler" and "oyasiz" in sys.argv: o.hide_render = True
s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'TEXTURE'; s.show_cavity = True; s.show_backface_culling = True
c = cam((-.25, -1.25, 1.30), (0, -.05, 1.24), 70); shot_ = f"{PREV}/yakin.png"; sc.camera = c; sc.render.resolution_x = 1000; sc.render.resolution_y = 900; sc.render.filepath = shot_; bpy.ops.render.render(write_still=True)
