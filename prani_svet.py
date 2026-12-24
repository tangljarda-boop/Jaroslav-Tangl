"""
Svět pro „Seznam přání“: pokoj A (velký Jaramod, z vanoce_pokoj.py), pokoj B (dětský pokoj malého Jaramoda), rekvizity a povrchy.
Oba pokoje stojí na stejném místě; jeviste("A"|"B") zapne jen ten, který hraje.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "prani_out"))
import jadro3d                                                 # noqa: E402
import vanoce_scena as VS                                      # noqa: E402 – pokoj A, herci J M A a pomocné funkce
from vanoce_scena import *          # noqa: E402,F403

HERE = os.path.dirname(os.path.abspath(__file__))
TX = HERE + "/prani_textury/"
KONEC = VS.KONEC = jadro3d.KONEC = 60.0
VS.naklon, VS.zhoup = (lambda t: 0.), (lambda t: 0.)            # stromek tentokrát nepadá, gauč se neprohýbá
from prani_hracky import H, HR                                 # noqa: E402

HERCI_A = {o for h in (J, M, A) for o in (h.arm, h.body, h.face)} | {O["Jarpos_vanoce_cepice"], O["Marmodl_vanoce_cepice"], A_VYR}
SPOLECNE = {O[n] for n in ("Podlaha", "Nebe", "Vlocky", "Stromek", "Ozdoby", "Hvezda", "Hvezda_sv")}
POKOJ_A = [o for o in sc.objects if o.type in ("MESH", "LIGHT", "FONT") and o not in HERCI_A and o not in SPOLECNE and o not in HR.values()]
for o in HR.values():
    o.hide_render = True

for n in ("Jara_maly", "Mamka", "Babicka", "Deda"):
    nacti(n)
JM, MAM, BAB, DED = (Muz(n) for n in ("Jara_maly", "Mamka", "Babicka", "Deda"))
CEP[JM] = Bambule(O["Jara_maly_cepice"])
SKUPINA = {J: [J.body, J.face, O["Jarpos_vanoce_cepice"]], M: [M.body, M.face, O["Marmodl_vanoce_cepice"]], A: [A.body, A.face, A_VYR], JM: [JM.body, JM.face, O["Jara_maly_cepice"], O["Jara_maly_licka"]],
           MAM: [MAM.body], BAB: [BAB.body], DED: [DED.body]}


# ============================================================================ povrchy: šum, reliéf, mapa drsnosti, normálová mapa, podpovrchový rozptyl
def uzel(nt, typ, **vst):
    n = nt.nodes.new(typ)
    for a, v in vst.items():
        n.inputs[a.replace("_", " ")].default_value = v
    return n


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def povrch(m, meritko=6., tah=(1, 1, 1), barva=.10, relief=.25, drs=None, detail=2.):
    """01 procedurální šum + reliéf + 03 mapa drsnosti na hotový materiál; tah = protažení šumu (léta dřeva)."""
    nt, b = m.node_tree, bsdf(m)
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = [meritko * x for x in tah]
    su = uzel(nt, "ShaderNodeTexNoise", Detail=detail)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]), nt.links.new(mp.outputs[0], su.inputs["Vector"])
    if barva and not b.inputs["Base Color"].is_linked:
        c = b.inputs["Base Color"].default_value
        mx = nt.nodes.new("ShaderNodeValToRGB")
        mx.color_ramp.elements[0].position, mx.color_ramp.elements[1].position = .32, .68
        mx.color_ramp.elements[0].color, mx.color_ramp.elements[1].color = (*[x * (1 - barva * 1.6) for x in c[:3]], 1), (*[min(1, x * (1 + barva)) for x in c[:3]], 1)
        nt.links.new(su.outputs[0], mx.inputs[0]), nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    if relief:
        bu = uzel(nt, "ShaderNodeBump", Strength=relief, Distance=.01)
        nt.links.new(su.outputs[0], bu.inputs["Height"]), nt.links.new(bu.outputs[0], b.inputs["Normal"])
    if drs:
        mr = uzel(nt, "ShaderNodeMapRange", To_Min=drs[0], To_Max=drs[1])
        mr.inputs[1].default_value, mr.inputs[2].default_value = .3, .7
        nt.links.new(su.outputs[0], mr.inputs[0]), nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


def mapa(jm, soubor, mer, posun=(.5, .5), proj="FLAT", rough=.9, em=0, osy=(0, 1)):
    """Materiál s obrázkem nataženým podle souřadnic objektu; mer = velikost obrázku v metrech, osy = které souřadnice jsou vodorovně a svisle."""
    m = mat(jm, "#FFFFFF", rough)
    nt, b = m.node_tree, bsdf(m)
    tc, im = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexImage")
    im.image, im.projection, im.interpolation = bpy.data.images.load(TX + soubor, check_existing=True), proj, "Smart"
    if proj == "BOX":
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / mer[0],) * 3
        nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0])
    else:
        se, co = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], se.inputs[0])
        for i in (0, 1):
            ma = nt.nodes.new("ShaderNodeMath")
            ma.operation, ma.inputs[1].default_value, ma.inputs[2].default_value = "MULTIPLY_ADD", 1 / mer[i], posun[i]
            nt.links.new(se.outputs[osy[i]], ma.inputs[0]), nt.links.new(ma.outputs[0], co.inputs[i])
        nt.links.new(co.outputs[0], im.inputs[0])
    nt.links.new(im.outputs[0], b.inputs["Base Color"])
    if em:
        nt.links.new(im.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em
    return m


for m in PODL:
    povrch(m, 7, (1.6, .10, 1), .16, .22, (.12, .42))           # naleštěné parkety: 07 rovinný odraz
for m in (DR, DR2, DR3):
    povrch(m, 9, (.25, 1.8, 1.8), .16, .22, (.25, .60))
for m in KAM:
    povrch(m, 14, barva=.18, relief=.6)
for m in (ZED, ZED2, KRE):
    povrch(m, 34, barva=.05, relief=.12)
for m in JE:
    povrch(m, 22, barva=.18, relief=0)
for m in (GAU, GAU2):
    povrch(m, 60, barva=.06, relief=.25)
for jm in ("svetr_jarpos_vanoce", "svetr_marmodl_vanoce", "svetr_jara_maly"):      # 02 normálová mapa pleteniny: jedno „V“ = jedno očko
    m = bpy.data.materials[jm]
    nt = m.node_tree
    uv, mp, im, nm = (nt.nodes.new(x) for x in ("ShaderNodeUVMap", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeNormalMap"))
    uv.uv_map = nm.uv_map = "pletenina"
    mp.inputs["Scale"].default_value = (16, 80, 1)
    im.image = bpy.data.images.load(TX + "pletenina_normal.png", check_existing=True)
    im.image.colorspace_settings.name = "Non-Color"
    nm.inputs["Strength"].default_value = .9
    nt.links.new(uv.outputs[0], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0]), nt.links.new(im.outputs[0], nm.inputs["Color"]), nt.links.new(nm.outputs[0], bsdf(m).inputs["Normal"])
for m in bpy.data.materials:                                   # 06 podpovrchový rozptyl: kůže a vosk
    n = m.name.split(".")[0]
    if n in ("muz_kuze", "zena_kuze", "kluk_tvare"):
        b = bsdf(m)
        b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Scale"].default_value = .22, .018
        b.inputs["Subsurface Radius"].default_value = (1., .35, .2)


def sklo(jm, okraj="#FFE2A8", sila=.5, lesk=.10):
    """Tenké sklo: průhledné, odlesk a svítící okraj podle úhlu pohledu (09 Fresnel)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, gl, em, lw, m1, m2 = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "BsdfGlossy", "Emission", "LayerWeight", "MixShader", "MixShader"))
    gl.inputs["Roughness"].default_value, em.inputs[0].default_value, em.inputs[1].default_value = lesk, srgb(okraj), sila
    lw.inputs["Blend"].default_value = .25
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation, ma.inputs[1].default_value = "MULTIPLY", .55
    nt.links.new(lw.outputs["Fresnel"], m1.inputs[0]), nt.links.new(tr.outputs[0], m1.inputs[1]), nt.links.new(gl.outputs[0], m1.inputs[2])
    nt.links.new(lw.outputs["Facing"], ma.inputs[0]), nt.links.new(ma.outputs[0], m2.inputs[0]), nt.links.new(m1.outputs[0], m2.inputs[1]), nt.links.new(em.outputs[0], m2.inputs[2]), nt.links.new(m2.outputs[0], out.inputs[0])
    return m


def zare(jm, hexcol, sila, sum_m=2.2):
    """10 objemová mlha nahrazená závojem: kruhový přechod do ztracena s pomalu tekoucím šumem (plocha v rovině XZ, poloměr 1)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, mx, tc, gr, su, ma, mb = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader", "TexCoord", "TexGradient", "TexNoise", "Math", "Math"))
    gr.gradient_type, ma.operation, mb.operation = "QUADRATIC_SPHERE", "MULTIPLY", "MULTIPLY"
    su.noise_dimensions, su.inputs["Scale"].default_value, su.inputs["Detail"].default_value = "4D", sum_m, 1.
    em.inputs[0].default_value, mb.inputs[1].default_value = srgb(hexcol), sila
    nt.links.new(tc.outputs["Object"], gr.inputs[0]), nt.links.new(tc.outputs["Object"], su.inputs["Vector"])
    nt.links.new(gr.outputs[1], ma.inputs[0]), nt.links.new(su.outputs[0], ma.inputs[1]), nt.links.new(ma.outputs[0], mb.inputs[0]), nt.links.new(mb.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[0]), nt.links.new(em.outputs[0], mx.inputs[1]), nt.links.new(mx.outputs[0], out.inputs[0])
    o = Obj(jm).poly([(math.cos(2 * math.pi * i / 24), 0, math.sin(2 * math.pi * i / 24)) for i in range(24)], m).done()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o, mb.inputs[1], su.inputs["W"]


def set_uv(o, uv):
    """UV po vrcholech (uv = pole n×2)."""
    la = o.data.uv_layers.new(name="UV")
    la.data.foreach_set("uv", np.asarray(uv, float)[[l.vertex_index for l in o.data.loops]].ravel())


def obr_uv(jm, soubor, rough=.8, em=0., relief=.1):
    """Papír s obrázkem podle UV; rub je čistý papír."""
    m = mat(jm, "#F6EFDC", rough)
    nt, b = m.node_tree, bsdf(m)
    uv, im, ge, mx = (nt.nodes.new("ShaderNode" + x) for x in ("UVMap", "TexImage", "NewGeometry", "Mix"))
    uv.uv_map, mx.data_type = "UV", "RGBA"
    im.image, im.interpolation = bpy.data.images.load(TX + soubor, check_existing=True), "Smart"
    im.extension = "EXTEND"
    A_, B_ = [i for i in mx.inputs if i.type == "RGBA"][:2]
    B_.default_value = srgb("#EFE6D0")
    nt.links.new(uv.outputs[0], im.inputs[0]), nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]), nt.links.new(im.outputs[0], A_)
    v = next(o for o in mx.outputs if o.type == "RGBA")
    nt.links.new(v, b.inputs["Base Color"])
    if em:
        nt.links.new(v, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em
    if relief:
        povrch(m, 90, barva=0, relief=relief)
    return m


# ============================================================================ pokoj B: dětský pokoj, Vánoce 1999
PRED_B = set(sc.objects)
BX, BY = 1.72, 1.50
TAP, PALU = mapa("tapeta", "tapeta.png", (.62, .62), proj="BOX"), [povrch(mat(f"palubka{i}", c, .5), 9, (1.8, 1.8, .2), .16, .2, (.3, .6)) for i, c in enumerate(("#A5713F", "#98663A", "#B07C48"))]
OBL, POV, PRUH = mat("postel_ram", "#6B4F3B", .5), mat("povleceni", "#4A6A8A"), mat("pruh", "#ECDEB9")
povrch(OBL, 9, (.25, 1.8, 1.8), .16, .2, (.3, .6)), povrch(POV, 50, barva=.06, relief=.3)
WX, WZ, WS, WV = -.70, 1.52, .78, .90                           # okno
z = Obj("B_zdi")
z.box((((WX + WS / 2) + BX) / 2, BY + .05, 1.4), (BX - WX - WS / 2, .1, 2.8), TAP).box((((WX - WS / 2) - BX) / 2, BY + .05, 1.4), (BX + WX - WS / 2, .1, 2.8), TAP)
z.box((WX, BY + .05, (WZ - WV / 2) / 2), (WS, .1, WZ - WV / 2), TAP).box((WX, BY + .05, (WZ + WV / 2 + 2.8) / 2), (WS, .1, 2.8 - WZ - WV / 2), TAP)
for sg in (-1, 1):
    z.box((sg * (BX + .05), -3, 1.4), (.1, 9.2, 2.8), TAP)
z.box((0, -3, 2.66), (2 * BX, 9.2, .06), KRE).done()
z = Obj("B_palubky")                                           # palubkové obložení do půl zdi
for i in range(30):
    z.box((-BX + .058 + i * .1155, BY - .012, .44), (.108, .024, .88), PALU[i % 3])
z.box((0, BY - .025, .895), (2 * BX, .05, .035), OBL).done(.003)
w_ = Obj("B_okno")
for dx, dz, sx, sz in ((-WS / 2, 0, .06, WV + .06), (WS / 2, 0, .06, WV + .06), (0, -WV / 2, WS, .06), (0, WV / 2, WS, .06), (0, 0, .035, WV), (0, .10, WS, .035)):
    w_.box((WX + dx, BY, WZ + dz), (sx, .10 if sx > sz else .108, sz), BIL)
w_.box((WX, BY - .07, WZ - WV / 2 - .05), (WS + .18, .18, .04), BIL).cyl((WX - .62, BY - .09, WZ + .60), (WX + .62, BY - .09, WZ + .60), .012, .012, OBL, 6)
ZAV = mat("b_zaves", "#A74737")
for sg in (-1, 1):
    for j in range(4):
        w_.box((WX + sg * (WS / 2 + .15 - j * .060), BY - (.09 if j % 2 else .12), WZ - .06), (.070, .03, 1.30), ZAV, rz=16 * (1 if j % 2 else -1))
w_.done()
hv_ = Obj("B_hvezda_okno")                                     # papírová hvězda svítí v okně
hvezda_tvar(hv_, .15, .065, .04, mat("b_hvezda", "#FF9A3C", em=1.3))
hv_ = hv_.done()
hv_.location = (WX, BY - .12, WZ + .20)
po = Obj("B_postel").box((-.75, 1.10, .20), (1.80, .70, .10), OBL).box((-1.64, 1.10, .42), (.05, .74, .62), OBL).box((.17, 1.10, .32), (.05, .74, .44), OBL)
for x in (-1.62, .15):
    for y in (.78, 1.42):
        po.cyl((x, y, 0), (x, y, .20), .028, .028, OBL, 6)
obrys(po.done(.008), .005)
pe = Obj("B_perina").box((-.75, 1.09, .325), (1.70, .66, .15), PRUH).box((-.58, 1.07, .42), (1.36, .72, .12), POV)
for i in range(5):
    pe.box((-1.10 + i * .28, 1.07, .422), (.045, .726, .124), PRUH)
pe.box((-1.42, 1.10, .46), (.34, .52, .12), BIL, ry=-8)
obrys(pe.done(.035), .005)
no = Obj("B_nocni").box((.42, 1.24, .22), (.36, .34, .44), OBL).box((.42, 1.06, .30), (.30, .012, .15), DR3).box((.42, 1.06, .12), (.30, .012, .15), DR3).ball((.42, 1.045, .30), (.012,) * 3, ZLA, 1).ball((.42, 1.045, .12), (.012,) * 3, ZLA, 1).done(.006)
STIN = mat("b_stinidlo", "#FFB45A", em=1.5)
la_ = Obj("B_lampicka").cyl((.42, 1.24, .44), (.42, 1.24, .47), .065, .055, ZLA, 10).cyl((.42, 1.24, .47), (.42, 1.24, .60), .012, .012, ZLA, 6).cyl((.42, 1.24, .58), (.42, 1.24, .74), .115, .070, STIN, 12).done()
la_.visible_shadow = False
pc = Obj("B_police").box((.42, BY - .11, 1.30), (.74, .20, .026), OBL)
for x in (.12, .72):
    pc.box((x, BY - .06, 1.23), (.022, .11, .11), OBL)
pc.done(.004)
HRA_B = []


def kus(jm, kde, rz=0., s=1., rx=0., ry=0.):
    """Kopie hračky (sdílí síť)."""
    o = HR[jm].copy()
    o.hide_render = False
    sc.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = kde, (rad(rx), rad(ry), rad(rz)), (s,) * 3
    return o


kus("raketa", (.18, BY - .11, 1.313 + .122), 10), kus("medved", (.43, BY - .12, 1.313 + .095), -6), kus("buben", (.67, BY - .11, 1.313 + .053), 0), kus("mic", (-1.35, .55, .072), 40), kus("kostky", (1.40, .42, .071), -30)
pl_ = Obj("B_plakat").box((.42, BY - .010, 1.90), (.50, .016, .66), POV).box((.42, BY - .020, 1.88), (.44, .006, .56), mat("b_noc", "#22345A"))
for i in range(16):
    pl_.ball((.42 + random.uniform(-.2, .2), BY - .024, 1.88 + random.uniform(-.25, .25)), (.006, .003, .006), PRUH, 1)
pl_.done()
kus("raketa", (.42, BY - .05, 1.88), 0, 1.7, ry=24)
re2 = Obj("B_retez")                                           # řetěz z barevných papírových kroužků
RET = [mat(f"b_ret{i}", c) for i, c in enumerate(("#C8322E", "#E8B53A", "#3F8A4A", "#2E5F9E"))]
for y, z0, pr in ((.9, 2.52, .30), (-.2, 2.56, .26)):
    pts = [V((-1.68 + i * .084, y, z0 - pr * (1 - ((i / 40 * 4) % 2 - 1) ** 2))) for i in range(41)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        c, n_ = (a + b) / 2, 8
        d1, d2 = (b - a).normalized(), V((0, 1, 0)) if i % 2 else V((0, 0, 1))
        kr_ = [c + (d1 * math.cos(2 * math.pi * j / n_) + d2 * math.sin(2 * math.pi * j / n_)) * .058 for j in range(n_)]
        s_ = d1.cross(d2) * .014
        for j in range(n_):
            q, q2 = kr_[j], kr_[(j + 1) % n_]
            re2.poly([q - s_, q2 - s_, q2 + s_, q + s_], RET[i % 4])
re2.done()
kb = Obj("B_koberec").box((0, 0, .006), (2.10, 1.40, .012), mapa("b_koberec", "koberec.png", (2.10, 1.40), rough=1.)).done()
kb.location = (0, -.55, 0)
povrch(kb.data.materials[0], 110, barva=0, relief=.5)
TBX, TBY, TBS = 1.06, .78, .80                                 # stromek v dětském pokoji
lm = Obj("B_lameta")                                           # stříbrná lameta
LAM = mat("lameta", "#D8DEE6", .3, metal=.7)
for i in range(120):
    u, a = random.random() ** .8, random.uniform(0, 6.283)
    rr, zz = (.50 * (1 - u) + .10 * u), .42 + 1.35 * u
    q, d = V((rr * math.cos(a), rr * math.sin(a), zz)), random.uniform(.10, .20)
    n_ = V((-math.sin(a), math.cos(a), 0)) * .0035
    lm.poly([q - n_, q + n_, q + n_ * .6 - V((0, 0, d)), q - n_ * .6 - V((0, 0, d))], LAM)
lm = lm.done()
lm.matrix_world = Matrix.Translation((TBX, TBY, 0)) @ Matrix.Scale(TBS, 4)
db = Obj("B_darky")
for x, y, sx, sy, sz, m1, m2, rz in ((.86, .22, .28, .24, .20, H["cervena"], H["krem"], 14), (1.28, .34, .26, .30, .26, H["zelena"], H["zluta"], -10)):
    db.box((x, y, sz / 2), (sx, sy, sz), m1, rz=rz).box((x, y, sz / 2 + .002), (.04, sy + .008, sz + .006), m2, rz=rz).box((x, y, sz / 2 + .002), (sx + .008, .04, sz + .006), m2, rz=rz)
    for sg in (-1, 1):
        db.box(V((x, y, sz + .030)) + Rz(rz) @ V((sg * .045, 0, 0)), (.09, .032, .045), m2, rz=rz, ry=sg * -28)
obrys(db.done(.005), .004)
LB_KLIC = lampa("B_klic", "AREA", (-1.2, -3.3, 2.0), (0, 0, .6), 120, "#FFDDB0", size=.8)
LB_VYPLN = lampa("B_vypln", "AREA", (1.4, -3.2, 1.2), (0, 0, .6), 26, "#B9BCFF", size=1.4)
LB_LAMP = lampa("B_lamp_sv", "POINT", (.42, 1.05, .80), (0, 0, 0), 9, "#FFA24A", shadow_soft_size=.10)
LB_STROM = lampa("B_strom_sv", "POINT", (TBX - .42, TBY - .50, 1.0), (0, 0, 0), 12, "#FFC070", shadow_soft_size=.22)
LB_MESIC = lampa("B_mesic", "AREA", (WX, BY - .08, WZ), (WX + .4, 0, .3), 14, "#6F9BFF", size=.7)
LB_ZADA = lampa("B_zada", "AREA", (.15, 1.25, 2.35), (0, -.6, .4), 0, "#FFB24A", size=1.0)      # zlaté protisvětlo vzpomínky
for l in (LB_KLIC, LB_VYPLN, LB_MESIC, LB_ZADA):
    l.visible_glossy = False
POKOJ_B = [o for o in sc.objects if o not in PRED_B and o.type in ("MESH", "LIGHT")]

# ============================================================================ doplňky pokoje A: dveře do dětského pokoje, botičky, sněžítko na stolku
PRED_A = set(sc.objects)
DVY, DVS = -1.55, .80                                          # dveře v levé stěně
SV_DV = mapa("svetlo_dvere", "dvere.png", (DVS, 2.04), (.5 - DVY / DVS, 0.), em=1.1, osy=(1, 2))
for l_ in list(bsdf(SV_DV).inputs["Base Color"].links):          # jen svítí, stíny pokoje na něj nepadají
    SV_DV.node_tree.links.remove(l_)
bsdf(SV_DV).inputs["Base Color"].default_value = (0, 0, 0, 1)
dv = Obj("A_dvere").box((-ZX + .024, DVY, 1.02), (.06, DVS, 2.04), SV_DV)
for sg in (-1, 1):
    dv.box((-ZX + .025, DVY + sg * (DVS / 2 + .04), 1.04), (.09, .09, 2.08), BIL)
dv.box((-ZX + .025, DVY, 2.10), (.09, DVS + .17, .09), BIL).done(.006)
kd = Obj("A_dvere_kridlo").box((0, .39, 1.0), (.04, .78, 2.0), BIL)
for z0, h_ in ((.50, .62), (1.38, .80)):
    kd.box((.012, .39, z0), (.03, .52, h_), LIS)
kd.ball((.05, .71, 1.0), (.022,) * 3, ZLA, 1)
for i, a in enumerate(np.linspace(0, 6.283, 13)[:-1]):         # věneček na dveřích
    kd.cyl((.035, .39 + .13 * math.cos(a), 1.50 + .13 * math.sin(a)), (.045, .39 + .13 * math.cos(a + .7), 1.50 + .13 * math.sin(a + .7)), .034, .010, JE[i % 3], 5)
kd.box((.06, .39, 1.36), (.02, .13, .05), CER)
kd = kd.done(.006)
kd.location, kd.rotation_euler = (-ZX + .05, DVY - DVS / 2 + .01, 0), (0, 0, rad(-122))
L_DVERE = lampa("A_dvere_sv", "AREA", (-ZX + .12, DVY, 1.1), (.2, -.9, .3), 0, "#FFB55E", size=.7)
L_DVERE.visible_glossy = False
bo_ = Obj("A_boticky")
for x, y, m1, s in ((-1.62, -1.02, CER, 1.), (-1.50, -.99, CER, 1.), (-1.33, -1.06, mat("vc_modra", "#2F66B0"), .82), (-1.22, -1.03, mat("vc_modra", "#2F66B0"), .82)):
    bo_.box((x, y - .03 * s, .035 * s), (.075 * s, .15 * s, .07 * s), m1).cyl((x, y + .015 * s, .06 * s), (x, y + .015 * s, .17 * s), .040 * s, .046 * s, m1, 8).cyl((x, y + .015 * s, .165 * s), (x, y + .015 * s, .195 * s), .054 * s, .054 * s, BIL, 8).box((x, y - .03 * s, .008), (.082 * s, .16 * s, .016), SAZE)
obrys(bo_.done(.008), .004)

STUL = [O[n] for n in ("Stolek", "Venec_stul", "Cukrovi", "Svice_sv")] + svicky
STUL0 = [(o, o.location.copy()) for o in STUL]
KOULE = bpy.data.objects.new("Snezitko", None)                 # sněžítko: podstavec, sníh, stromeček, domek, sklo
sc.collection.objects.link(KOULE)
g = Obj("Kg_podstavec").cyl((0, 0, 0), (0, 0, .018), .078, .074, CER, 16).cyl((0, 0, .018), (0, 0, .040), .070, .064, CER, 16).cyl((0, 0, .040), (0, 0, .046), .066, .066, ZLA, 16)
g.ball((0, 0, .062), (.066, .066, .022), BIL, 2)
for i in range(3):
    g.cyl((-.022, .008, .072 + i * .017), (-.022, .008, .100 + i * .017), .024 - .006 * i, .003, JE[i], 8)
g.box((.024, .010, .088), (.034, .030, .026), DR3).box((.024, -.006, .086), (.010, .003, .012), mat("okenko", "#FFC04A", em=2.6)).box((.013, .010, .107), (.028, .036, .005), CER, ry=-42).box((.035, .010, .107), (.028, .036, .005), CER, ry=42).ball((-.022, .008, .137), (.005,) * 3, mat("okenko", "#FFC04A", em=2.6), 1)
g = g.done()
ks = Obj("Kg_sklo").ball((0, 0, .112), (.080,) * 3, sklo("sklo_koule"), 3).done()
ks.data.shade_smooth()
ks.visible_shadow = False
KG_N = 46
kv = Vlocky(KG_N, mat("vlocka", "#FFFFFF", em=1.1))
kv.me.name = "Kg_vlocky"
kvo = next(o for o in sc.objects if o.type == "MESH" and o.data == kv.me)
kg0 = np.random.default_rng(3).random((KG_N, 5))
for o in (g, ks, kvo):
    o.parent = KOULE
L_KAUST = lampa("Kaustiky", "POINT", (0, 0, 0), (0, 0, 0), 0, "#FFD9A0", shadow_soft_size=.012)      # 08 kaustiky: světlo z koule s vlnitou mřížkou
L_KAUST.data.use_nodes = True
nt = L_KAUST.data.node_tree
em_ = next(n for n in nt.nodes if n.type == "EMISSION")
tc_, su_, ad_, vo_, mr_ = nt.nodes.new("ShaderNodeTexCoord"), uzel(nt, "ShaderNodeTexNoise", Scale=2.2, Detail=1.), nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeMapRange")
vo_.voronoi_dimensions, vo_.feature = "4D", "DISTANCE_TO_EDGE"
vo_.inputs["Scale"].default_value = 3.4
mr_.interpolation_type = "SMOOTHSTEP"
mr_.inputs[1].default_value, mr_.inputs[2].default_value, mr_.inputs[3].default_value, mr_.inputs[4].default_value = 0., .16, 3.4, .22
nt.links.new(tc_.outputs["Normal"], su_.inputs["Vector"]), nt.links.new(tc_.outputs["Normal"], ad_.inputs[0]), nt.links.new(su_.outputs["Color"], ad_.inputs[1])
nt.links.new(ad_.outputs[0], vo_.inputs["Vector"]), nt.links.new(vo_.outputs["Distance"], mr_.inputs[0]), nt.links.new(mr_.outputs[0], em_.inputs["Strength"])
KAUST_W = vo_.inputs["W"]
POKOJ_A += [o for o in sc.objects if o not in PRED_A and o.type in ("MESH", "LIGHT") and o not in POKOJ_B]


def stul(dx, dy, t, kaust=9.):
    """Posune stolek i s věncem, svíčkami a sněžítkem."""
    for o, q in STUL0:
        o.location = q + V((dx, dy, 0))
    snezitko(Matrix.Translation((dx + .02, KOY + dy, STZ)) @ Matrix.Scale(1.35, 4), t, kaust)


def snezitko(X, t, kaust):
    KOULE.matrix_world = X
    a = kg0[:, 0] * 6.283 + t * (.5 + .5 * kg0[:, 3])
    z_ = (kg0[:, 1] - t * (.10 + .08 * kg0[:, 4])) % 1
    rr = .070 * np.sqrt(np.maximum(0, 1 - (2 * z_ - 1) ** 2)) * np.sqrt(kg0[:, 2])
    kv.set(np.stack([rr * np.cos(a), rr * np.sin(a), .045 + .138 * z_], 1), .0010 + .0012 * kg0[:, 3])
    L_KAUST.location, L_KAUST.data.energy = X @ V((0, 0, .125)), .45 * kaust * (1 + .08 * math.sin(t * 3.1))
    KAUST_W.default_value = t * .55


# ============================================================================ rekvizity obou pokojů
def rekv(o):
    REKV.append(o)
    return o


REKV = []
# katalog: dvě poloviny kolem hřbetu (osa Z místní), v zavřeném/otevřeném stavu je otáčí skript; lícem +Y ke čtenáři, −Y ven
KAT_S, KAT_V = .215, .300
KAT = []
for sg in (1, -1):
    n = 6
    ven_ = [(sg * KAT_S * i / n, -.004, zz) for i in range(n + 1) for zz in (-KAT_V / 2, KAT_V / 2)]
    for j, (soubor, y) in enumerate((("katalog_obal.png", -.004), ("katalog_strany.png", .004))):
        me = bpy.data.meshes.new("Katalog")
        vv = [(sg * KAT_S * i / n, y + (.012 * math.sin(math.pi * min(1, i / n * 1.25)) if j else 0), zz) for i in range(n + 1) for zz in (-KAT_V / 2, KAT_V / 2)]
        fc = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
        if (sg > 0) == bool(j):
            fc = [f[::-1] for f in fc]
        me.from_pydata(vv, [], fc)
        o = bpy.data.objects.new(f"Katalog_{sg}_{j}", me)
        sc.collection.objects.link(o)
        # obal čte divák zepředu (+x vpravo), strany čte kluk z druhé strany (+x vlevo)
        set_uv(o, [((.5 + x / (2 * KAT_S)) if not j else (.5 - x / (2 * KAT_S)), .5 + zz / KAT_V) for x, _, zz in vv])
        me.materials.append(obr_uv("mat_" + soubor[:-4], soubor, .35 if not j else .6, em=0 if not j else .001, relief=.05))
        KAT.append((rekv(o), sg))
KAT_EM = bsdf(bpy.data.materials["mat_katalog_strany"]).inputs["Emission Strength"]


def katalog(X, otevri):
    """X = matice hřbetu (místní −Y míří k divákovi); otevri = úhel každé poloviny od roviny (0 = rozevřený naplocho)."""
    for o, sg in KAT:
        o.matrix_world = X @ Matrix.Rotation(rad(sg * otevri), 4, "Z")


L_KAT = lampa("Katalog_sv", "SPOT", (0, 0, 0), (0, 0, 1), 0, "#FFD27A", spot_size=rad(150), spot_blend=1., shadow_soft_size=.10)
REKV.append(L_KAT)
ZAR_K, ZAR_K_S, ZAR_K_W = zare("Zare_katalog", "#FFC24A", 0)
REKV.append(ZAR_K)

# obrázek v rámu: líc (fotka) −Y
OBR_S, OBR_V = .170, .250
ram = Obj("Obrazek_ram")
for sg in (-1, 1):
    ram.box((sg * (OBR_S / 2 + .011), 0, 0), (.022, .022, OBR_V + .044), ZLA).box((0, 0, sg * (OBR_V / 2 + .011)), (OBR_S, .022, .022), ZLA)
ram.box((0, .008, 0), (OBR_S + .02, .008, OBR_V + .02), DR2)
RAM = rekv(obrys(ram.done(.004), .0025))
FOTO = Obj("Obrazek_foto").poly([(-OBR_S / 2, .001, -OBR_V / 2), (OBR_S / 2, .001, -OBR_V / 2), (OBR_S / 2, .001, OBR_V / 2), (-OBR_S / 2, .001, OBR_V / 2)], ZLA).done()
set_uv(FOTO, [(0, 0), (1, 0), (1, 1), (0, 1)])
if os.path.exists(TX + "obrazek.png"):
    FOTO.data.materials[0] = obr_uv("foto", "obrazek.png", .5, em=.25, relief=0)
    FOTO_EM = bsdf(FOTO.data.materials[0]).inputs["Emission Strength"]
else:
    FOTO_EM = bsdf(mat("foto_nic", "#C08030")).inputs["Emission Strength"]
FSKLO = Obj("Obrazek_sklo").poly([(-OBR_S / 2, -.004, -OBR_V / 2), (OBR_S / 2, -.004, -OBR_V / 2), (OBR_S / 2, -.004, OBR_V / 2), (-OBR_S / 2, -.004, OBR_V / 2)], sklo("sklo_foto", sila=0., lesk=.04)).done()
FSKLO.visible_shadow = False
rekv(FOTO), rekv(FSKLO)


def obrazek(X):
    for o in (RAM, FOTO, FSKLO):
        o.matrix_world = X


# dlouhý seznam: pás papíru podél křivky a role na konci
PAS_N, PAS_DS, PAS_S = 230, .02, .20
me = bpy.data.meshes.new("Seznam")
me.from_pydata([(0, 0, 0)] * (2 * PAS_N), [], [(2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i) for i in range(PAS_N - 1)])
PAS = bpy.data.objects.new("Seznam", me)
sc.collection.objects.link(PAS)
set_uv(PAS, [(j, 1 - i * PAS_DS / (PAS_S * 6400 / 320)) for i in range(PAS_N) for j in (0, 1)])
me.materials.append(obr_uv("mat_seznam", "seznam.png", .9, em=.10, relief=.08))
rekv(PAS)
ROLE = rekv(obrys(Obj("Seznam_role").cyl((-PAS_S / 2 - .002, 0, 0), (PAS_S / 2 + .002, 0, 0), 1, 1, mat("papir", "#EFE6D0"), 14).cyl((-PAS_S / 2 - .004, 0, 0), (PAS_S / 2 + .004, 0, 0), .55, .55, mat("papir_tm", "#CDBF9C"), 10).cyl((-PAS_S / 2 - .006, 0, 0), (PAS_S / 2 + .006, 0, 0), .25, .25, DR2, 8).done(), .005))


def seznam(body, sire_osa, r_, otoc):
    """body = lomená čára středu pásu od ruky k roli; sire_osa(u) = směr šířky; pás navíc zmizí v roli o poloměru r_."""
    B = np.array([tuple(b) for b in body], float)
    d = np.linalg.norm(np.diff(B, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    q = np.minimum(np.arange(PAS_N) * PAS_DS, s[-1])
    P = np.stack([np.interp(q, s, B[:, i]) for i in range(3)], 1)
    u = q / s[-1]
    W_ = np.array([sire_osa(x) for x in u]) * PAS_S / 2
    PAS.data.vertices.foreach_set("co", np.stack([P - W_, P + W_], 1).ravel())
    PAS.data.update()
    e = V(B[-1])
    ROLE.matrix_world = Matrix.Translation(e + V((0, 0, r_))) @ Matrix.Rotation(otoc, 4, "X") @ Matrix.Diagonal((1, r_, r_, 1))


# lístek s jediným přáním; líc −Y
LIS_S, LIS_V = .19, .24
LISTEK = Obj("Listek").poly([(-LIS_S / 2, 0, -LIS_V / 2), (LIS_S / 2, 0, -LIS_V / 2), (LIS_S / 2, 0, LIS_V / 2), (-LIS_S / 2, 0, LIS_V / 2)], ZLA).done()
set_uv(LISTEK, [(0, 0), (1, 0), (1, 1), (0, 1)])
LISTEK.data.materials[0] = obr_uv("mat_listek", "prani_jedno.png", .9, em=.12, relief=.06)
rekv(LISTEK)

# prskavka dědy a jiskry vzpomínky
PRSK = rekv(Obj("Prskavka").cyl((0, 0, 0), (0, 0, .11), .003, .003, H["seda"], 5).cyl((0, 0, .11), (0, 0, .26), .006, .006, H["cerna"], 6).done())
JIS_N = 240
JISKRY = Vlocky(JIS_N, mat("jiskra", "#FFC24A", em=5.))
jio = rekv(next(o for o in sc.objects if o.type == "MESH" and o.data == JISKRY.me))
L_PRSK = lampa("Prskavka_sv", "POINT", (0, 0, 0), (0, 0, 0), 0, "#FFD48A", shadow_soft_size=.05)
REKV.append(L_PRSK)
ji0 = np.random.default_rng(11).random((JIS_N, 6))
MLHY = [zare(f"Mlha{i}", c, 0) for i, c in enumerate(("#FFB347", "#FF9A3C", "#FFCF7A"))]
REKV += [m[0] for m in MLHY]

# siluety: tmavý jantar, zlatý okraj podle úhlu pohledu (09), rozplynutí šumem
SIL = {}
for h_, n in ((MAM, "mamka"), (BAB, "babicka"), (DED, "deda")):
    m = next(m for m in bpy.data.materials if m.name.startswith("silueta_" + n))
    nt = m.node_tree
    b = bsdf(m)
    b.inputs["Base Color"].default_value = srgb("#5A2E14")
    b.inputs["Roughness"].default_value = 1.
    lw, mr, tr, mx, tc, su, gt = (nt.nodes.new("ShaderNode" + x) for x in ("LayerWeight", "MapRange", "BsdfTransparent", "MixShader", "TexCoord", "TexNoise", "Math"))
    lw.inputs["Blend"].default_value = .36
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .42, .95, .05, 1.6
    b.inputs["Emission Color"].default_value = srgb("#FFAE3E")
    nt.links.new(lw.outputs["Facing"], mr.inputs[0]), nt.links.new(mr.outputs[0], b.inputs["Emission Strength"])
    su.inputs["Scale"].default_value, su.inputs["Detail"].default_value = 9., 3.
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    nt.links.new(tc.outputs["Generated"], su.inputs["Vector"]), nt.links.new(su.outputs[0], gt.inputs[0]), nt.links.new(gt.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]), nt.links.new(b.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs[0])
    SIL[h_] = (mr.inputs[4], gt.inputs[1], mr.inputs[3])

# dárková krabice pro Arnymoda
KRAB = rekv(obrys(Obj("Krabice").box((0, 0, .15), (.40, .34, .30), CER).box((0, 0, .152), (.055, .348, .306), ZLA).box((0, 0, .152), (.408, .055, .306), ZLA).box((0, 0, .296), (.36, .30, .012), SAZE).done(.006), .005))
VIKO = Obj("Krabice_viko").box((0, 0, .028), (.43, .37, .056), CER).box((0, 0, .029), (.058, .378, .060), ZLA).box((0, 0, .029), (.438, .058, .060), ZLA)
for sg in (-1, 1):
    VIKO.box((sg * .062, 0, .090), (.125, .045, .062), ZLA, ry=sg * -26).box((sg * .070, -.02, .062), (.10, .035, .010), ZLA, rz=sg * 24)
VIKO = rekv(obrys(VIKO.ball((0, 0, .075), (.028,) * 3, ZLA, 1).done(.006), .005))

# 12 filmové tónování ACES; siluety mají mnoho vrstev za sebou, proto víc průhledných odrazů
sc.view_settings.view_transform, sc.view_settings.exposure = "ACES 1.3", .8
sc.cycles.transparent_max_bounces = 28

# ============================================================================ co je vidět
VSE = {"A": POKOJ_A, "B": POKOJ_B}
HRACKY = []                                                    # kopie pro lavinu doplní scéna


def jeviste(co, herci, rekvizity=()):
    """Zapne pokoj, herce a rekvizity; vše ostatní skryje."""
    for k_, L in VSE.items():
        for o in L:
            o.hide_render = k_ != co
    for h_, L in SKUPINA.items():
        for o in L:
            o.hide_render = h_ not in herci
    rek = set(rekvizity)
    for o in REKV + HRACKY:
        o.hide_render = o not in rek
    X = Matrix.Translation((TBX, TBY, 0)) @ Matrix.Scale(TBS, 4) if co == "B" else Matrix.Translation((SX, SY, 0))
    strom.matrix_world = oz.matrix_world = X
    hvezda.matrix_world = X @ Matrix.Translation((0, 0, 2.035))
    L_HV.location = X @ V((0, -.10, 2.05))
