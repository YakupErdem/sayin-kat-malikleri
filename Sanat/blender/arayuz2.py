"""Ikinci tur arayuz parcalari: vitrin, takim dolabi, vana, takvim, dukkan esyalari, menu simgeleri. Kullanim: arayuz2.py panel|alet|simge"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arayuz_ortak import *
AHS = Mat("ahsap"); _p = AHS.n("ShaderNodeNewGeometry").outputs["Position"]; _m = AHS.n("ShaderNodeMapping"); _m.inputs["Scale"].default_value = (.35, 5.5, 1); AHS.l(_p, _m.inputs[0]); _w = AHS.noise(1.2, 7, .62, _m.outputs[0]); _n = AHS.noise(.5, 6, .6, _p); AHS.set(AHS.mix(.55, AHS.mix(.5, col("8A5632"), AHS.ramp(_w, [(.3, .55), (.5, 1.0), (.72, 1.22)]), 'MULTIPLY'), AHS.ramp(_n, [(.3, .78), (.7, 1.12)]), 'MULTIPLY'), .42, AHS.bump(_w, .22, .02)); AHS = AHS.m
KOYUA = Mat("ahsapk"); _p = KOYUA.n("ShaderNodeNewGeometry").outputs["Position"]; _m = KOYUA.n("ShaderNodeMapping"); _m.inputs["Scale"].default_value = (5.5, .35, 1); KOYUA.l(_p, _m.inputs[0]); _w = KOYUA.noise(1.2, 7, .62, _m.outputs[0]); KOYUA.set(KOYUA.mix(.5, col("5B3524"), KOYUA.ramp(_w, [(.3, .5), (.72, 1.2)]), 'MULTIPLY'), .5, KOYUA.bump(_w, .2, .02)); KOYUA = KOYUA.m
KAD = Mat("kadife"); _p = KAD.n("ShaderNodeNewGeometry").outputs["Position"]; _n = KAD.noise(1.4, 7, .7, _p); _f = KAD.noise(40, 3, .7, _p); KAD.set(KAD.mix(.5, KAD.mix(.5, col("6E2A30"), KAD.ramp(_n, [(.3, .6), (.7, 1.15)]), 'MULTIPLY'), KAD.ramp(_f, [(.3, .8), (.7, 1.1)]), 'MULTIPLY'), .95, KAD.bump(_f, .3, .02)); KAD = KAD.m
KRZ = paint("krz", col("B8322F"), .30, tuple(col("5A3422")), .16, .30, .5, .6); YSL = paint("ysl", col("4C7C6C"), .36, tuple(col("7D7466")), .14, .35, .5, .5); DEM = brushed("demir", col("8E8B84"))
if G == "panel":
    # vitrin: 4 sutun 5 raf, kadife zemin, pirinc etiketler
    plate(9.6, 13.8, .50, AHS, .22, bev=.10); bx("ic", (0, -.35, .42), (8.9, 12.3, .20), KAD, 0)
    for x in (-4.55, 4.55): bx("yan", (x, -.35, .72), (.34, 12.6, .60), KOYUA, .04)
    for k in range(6): bx("raf", (0, 5.80 - k * 2.46, .74), (9.0, .20, .64), AHS, .04); bx("ragolge", (0, 5.80 - k * 2.46 - .13, 1.05), (8.76, .05, .02), PIR, .01)
    bx("tac", (0, 6.45, .74), (9.4, .62, .60), KOYUA, .10); render("vitrin", 1000, 1420, 48, .4)
    # takim dolabi: delikli pano
    plate(9.4, 13.2, .55, YSL, .30, bev=.12); plate(8.7, 12.2, .03, YSL, .20, .54, 0, -.10, .015); P_ = paint("pano", col("C9C6B8"), .5, None, .1, .4); bx("pano", (0, -.45, .57), (8.3, 11.1, .04), P_, 0); dl = []
    for i in range(20):
        for j in range(27): dl.append(lathe("d", [(0, .004), (.040, .004)], (-3.9 + i * .41, -5.80 + j * .41, .592), KOYU, 10))
    join(dl, "delikler"); [screw(x, y, .55, .15, PIR) for x in (-4.4, 4.4) for y in (-6.3, 6.3)]; render("panel_dolap", 980, 1360, 48, .4)
    # vana: kirmizi dokum carkli
    R0 = 2.55; pipe("jant", [(R0 * math.cos(a), R0 * math.sin(a), .55) for a in np.linspace(0, 2 * math.pi, 73)], .30, KRZ, 20)
    for k in range(5): a = math.radians(90 + 72 * k); c, s_ = math.cos(a), math.sin(a); pipe("kol", [(.45 * c, .45 * s_, .50), (1.3 * c - .16 * s_, 1.3 * s_ + .16 * c, .62), (R0 * c, R0 * s_, .55)], .17, KRZ, 14, 18)
    for k in range(10): a = math.radians(18 + 36 * k); lathe("tut", [(0, .13), (.12, .10), (.16, 0)], (R0 * math.cos(a), R0 * math.sin(a), .80), KRZ, 14)
    lathe("gobek", [(0, .92), (.34, .90), (.50, .78), (.56, .55), (.60, .2), (.60, 0)], (0, 0, 0), KRZ, 40); lathe("somun", [(0, 1.16), (.24, 1.15), (.27, 1.08), (.27, .88)], (0, 0, 0), PIR, 6); render("vana", 620, 620, 64, .45, off=(6, 14), blur=13)
    # vana yatagi: boru + gosterge kadrani
    for y in (0,): pipe("boru", [(-5.2, 0, .3), (5.2, 0, .3)], .62, DEM, 28); [lathe("flans", [(.62, -.18), (.95, -.18), (.95, .18), (.62, .18)], (x, 0, .3), DEM, 36, 'X') for x in (-3.4, 3.4)]
    lathe("yatak", [(0, .70), (1.35, .70), (1.55, .60), (1.62, .3), (1.62, 0)], (0, 0, 0), DEM, 48); render("vana_boru", 1080, 340, 48, .4)
    # takvim: koparmali yaprak
    plate(6.2, 8.2, .22, KOYUA, .16, bev=.05); [plate(5.4, 6.3, .04, KAG, .06, .20 + .04 * k, RNG.uniform(-.03, .03), -.55 + RNG.uniform(-.02, .02), .01) for k in range(6)]; plate(5.4, 1.35, .10, KRZ, .08, .40, 0, 2.15, .03); [pipe("hlk", [(x, 2.75, .45), (x, 3.05, .75), (x, 3.35, .70), (x, 3.45, .25)], .06, DEM, 10, 14) for x in (-1.6, -.55, .55, 1.6)]; render("takvim", 660, 860, 48)
if G == "alet":
    # celik burunlu ayakkabi yandan, el feneri, termos, makbuz kocani
    def dolgu(pts, mat, z, kal, bev): o = make_obj("b", np.array([(x, y, z) for x, y in pts]), [tuple(range(len(pts)))], False); o.data.materials.append(mat); apply_mod(o, 'SOLIDIFY', thickness=-kal); apply_mod(o, 'BEVEL', width=bev, segments=5, limit_method='ANGLE', angle_limit=math.radians(50)); apply_mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); return o
    def cr(p, n=8): q = np.array(p, float); m = len(q); return [tuple(.5 * (2 * q[i] + (q[(i + 1) % m] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[(i + 1) % m] - q[(i + 2) % m]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[(i + 1) % m] + q[(i + 2) % m]) * t ** 3)) for i in range(m) for t in np.linspace(0, 1, n, endpoint=False)]
    DERI = flat("deri", col("7A4A2C"), .5, .3, 6); dolgu(cr([(-1.05, -.55), (.2, -.62), (1.15, -.60), (1.30, -.28), (.95, -.02), (.35, .22), (.05, .55), (-.02, 1.05), (-.55, 1.12), (-1.02, 1.05), (-1.0, .3)]), DERI, 0, .55, .20); dolgu(cr([(.62, -.60), (1.18, -.60), (1.34, -.28), (1.0, -.02), (.66, .06), (.56, -.25)]), DEM, .06, .58, .16); dolgu([(-1.15, -.86), (1.36, -.86), (1.38, -.62), (-1.12, -.58)], SIY, .02, .60, .07); [pipe("bag", [(.38 - k * .13, .16 + k * .20, .52), (.18 - k * .13, .10 + k * .22, .63), (-.05 - k * .10, .18 + k * .22, .60)], .045, SED, 8, 10) for k in range(4)]; bx("kay", (-.50, 1.02, .36), (1.0, .16, .5), SED, .05); render("alet_burun", 320, 280, 64, .4)
    q = [lathe("fg", [(0, -1.35), (.26, -1.35), (.30, -1.28), (.30, .25), (.34, .35), (.52, .72), (.56, .78), (.56, 1.02), (.50, 1.06), (.46, 1.02), (.46, .95)], (0, 0, .5), KRZ, 40, 'Y')]; q += [lathe("cam", [(0, .98), (.46, .98)], (0, 0, .5), flat("cam_f", col("FFE9A8"), .1), 36, 'Y'), bx("dg", (0, -.1, .80), (.18, .42, .10), SED, .04)] + [lathe("hal", [(.305, y), (.325, y + .03), (.305, y + .06)], (0, 0, .5), SIY, 32, 'Y') for y in (-1.05, -.92, -.79, -.66)]
    for o in q: active(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o = join(q, "fener"); o.rotation_euler = (0, 0, math.radians(-38)); isk = flat("huz", col("FFD98A"), .9); bpy.context.view_layer.update(); render("alet_fener", 320, 320, 64, .4)
    lathe("byt", [(.86, 0), (.86, .10), (.78, .18), (.70, .10), (.70, 0)], (-.3, .3, 0), PIR, 56); lathe("camb", [(0, .10), (.40, .08), (.70, .02)], (-.3, .3, 0), flat("camb", col("BFD8D2"), .05, .02), 40); pipe("sap", [(.34, -.34, .08), (1.10, -1.10, .08)], .14, KRZ, 14); render("alet_buyutec", 320, 320, 64, .4)
    q = [lathe("gv", [(0, -1.30), (.50, -1.30), (.56, -1.24), (.56, .55), (.50, .66), (.40, .74)], (0, 0, .6), YSL, 40, 'Y'), lathe("kp", [(.42, .70), (.46, .72), (.46, 1.22), (.40, 1.30), (0, 1.30)], (0, 0, .6), DEM, 40, 'Y'), pipe("klp", [(.52, .35, .6), (.98, .28, .6), (1.0, -.62, .6), (.54, -.72, .6)], .085, SIY, 12, 20)] + [lathe("ser", [(.565, y), (.575, y + .02), (.575, y + h), (.565, y + h + .02)], (0, 0, .6), SED, 40, 'Y') for y, h in ((-.95, .10), (-.70, .04))]
    [setattr(o, "rotation_euler", o.rotation_euler) for o in q]; render("alet_termos", 320, 320, 64, .4)
    for k in range(4): o = plate(2.1, 1.35, .05, KAG if k % 2 else KAG2, .04, .10 + k * .055, RNG.uniform(-.04, .04), -.05 + RNG.uniform(-.03, .03), .01); o.rotation_euler = (0, 0, RNG.uniform(-.03, .03))
    plate(2.3, 1.7, .10, KRZ, .06, 0, 0, .05, .02); bx("sirt", (0, .82, .22), (2.3, .26, .34), KRZ, .05); T("MAKBUZ", 0, .30, .34, .30, MUR, .003); [bx("sat", (x, y, .325), (w, .035, .004), MUR, 0) for x, y, w in ((-.2, -.02, 1.3), (-.35, -.22, 1.0), (-.25, -.42, 1.2))]; T("100 TL", .55, -.44, .34, .24, KIR, .003); render("alet_makbuz", 320, 280, 64, .4)
if G == "simge":
    def pl(): plate(1.62, 1.62, .14, EMAY, .36, bev=.07); plate(1.40, 1.40, .02, BEY, .27, .132, bev=.008); plate(1.31, 1.31, .024, EMAY, .24, .133, bev=.008)
    pl(); lathe("b", [(.36, 0), (.36, .05), (.30, .08), (.25, .05), (.25, 0)], (-.10, .12, .15), BEY, 48); lathe("bc", [(0, .02), (.25, .02)], (-.10, .12, .15), AMB, 40); pipe("s", [(.13, -.11, .19), (.40, -.38, .19)], .075, BEY, 12); render("simge_kanit", 190, 190, 64)
    pl(); plate(.66, .84, .05, BEY, .05, .15, .03, 0, .015); bx("srt", (-.33, 0, .19), (.10, .84, .08), AMB, .02); [bx("c", (.08, y, .205), (w, .055, .01), EMAY, 0) for y, w in ((.22, .40), (.06, .40), (-.10, .26))]; T("?", .20, -.22, .205, .30, KIR, .006); render("simge_dedikodu", 190, 190, 64)
    pl(); pipe("ank", [(-.24, -.26, .20), (.18, .20, .20)], .085, BEY, 12); pipe("agz", [(.26 + .22 * math.cos(a), .28 + .22 * math.sin(a), .20) for a in np.linspace(math.radians(95), math.radians(355), 24)], .075, BEY, 12); lathe("dlk", [(.06, .10), (.15, .10), (.16, .04), (.16, 0)], (-.29, -.31, .15), AMB, 24); render("simge_dolap", 190, 190, 64)
    pl(); [plate(.15, .84, .04, BEY, .05, .15, x, 0, .012) for x in (-.30, 0, .30)]; [bx("m", (x, y, .22), (.26, .18, .09), AMB, .03) for x, y in ((-.30, .18), (0, -.20), (.30, .06))]; render("simge_ayar", 190, 190, 64)
    # ziyaretci basligi: yuvarlak emaye cerceve ve kilit
    lathe("cr", [(1.95, 0), (1.95, .16), (1.84, .26), (1.68, .22), (1.62, .10), (1.62, 0)], (0, 0, 0), PIR, 96); render("cerceve", 420, 420, 64, .4)
    lathe("gov", [(0, .30), (.52, .30), (.60, .22), (.60, 0)], (0, -.22, 0), PIR, 48); pipe("hlk", [(-.34, .10, .14), (-.34, .62, .14), (0, .92, .14), (.34, .62, .14), (.34, .10, .14)], .10, DEM, 14, 24); lathe("dl", [(0, .31), (.11, .31)], (0, -.14, 0), KOYU, 24); bx("dl2", (0, -.36, .305), (.10, .32, .01), KOYU, 0); render("kilit", 160, 220, 64, .4)
