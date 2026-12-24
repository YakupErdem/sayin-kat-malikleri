import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
sc = reset(); D = f"{ROOT}/../SayinKatMalikleri/Assets/Yazi"; m = Mat("m").set(col("2A2320"), .8)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.1)); bpy.context.object.data.materials.append(Mat("p").set(col("EFE4CB"), .9))
for i, (f, s, t) in enumerate((("KatMaliki-Kalin", .9, "SAYIN KAT MALİKLERİ"), ("KatMaliki-Kalin", .62, "ABCÇDEFGĞHIİJKLMNOÖPQRSŞ"), ("KatMaliki-Kalin", .62, "TUÜVWXYZ 0123456789 ₺%&?!"), ("KatMaliki", .5, "“Kocam evde yok evladım, aidatı o verir…”"), ("KatMaliki", .5, "Şu börekten bir dilim alsana, düğün kasası boşaldı!"))):
    c = bpy.data.curves.new("t", 'FONT'); c.body = t; c.size = s; c.align_x = 'CENTER'; c.font = bpy.data.fonts.load(f"{D}/{f}.ttf"); c.materials.append(m); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.location = (0, 1.9 - i * 1.0, 0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
c = cam((0, 0, 20), (0, 0, 0), 50); c.data.type = 'ORTHO'; c.data.ortho_scale = 13; shot(f"{PREV}/yazi.png", c, (1300, 560), 8)
