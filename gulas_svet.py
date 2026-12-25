"""
Svět pro „Guláš od Ježíška“: velký prosklený byt nad nočním městem, za sklem sněží, uvnitř svítí neony. Kouty: obývák (střed), kuchyňský ostrůvek (vlevo), jídelní stůl (vpravo).
Postavy v klidu koukají k −Y, prosklená stěna je za nimi. Předlohy (penthousy, neony, hrnce, cibule, skateboard, krabice) jen pro tvary a poměry, vše je vymodelované znovu.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "gulas_out"))
from taxi_ulice import *          # noqa: E402,F403 – částice Roj, kužel světla a s nimi jadro3d
from taxi_ulice import Roj, paprsky      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(24)
rn = np.random.default_rng(24)
O = bpy.data.objects
T = lambda *p: Matrix.Translation(p)

# ============================================================================ herci
for n_ in ("Jarpos_vanoce", "Marmodl_vanoce", "Kubmod", "Arnymod", "Arny_santa", "Kapr"):
    nacti(n_)
from kapr import Kapr              # noqa: E402

J, M, K, A, KAPR = Muz("Jarpos_vanoce"), Muz("Marmodl_vanoce"), Muz("Kubmod"), Kocour(), Kapr()
SANTA, CEP_J, CEP_M = O["Arny_santa"], O["Jarpos_vanoce_cepice"], O["Marmodl_vanoce_cepice"]
for n_ in ("Taska", "Taska_ucha"):                             # kapr je dnes doma ve vaně
    O.remove(O[n_])
for o_ in (A.body, A.face):                                    # mašle jde na Vánoce pryč (jen v načtené kopii)
    bm_ = bmesh.new()
    bm_.from_mesh(o_.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if o_.data.materials[f.material_index].name.split(".")[0] == {A.body: "kocka_bila", A.face: "kocka_ruzova"}[o_]], context="FACES")
    bm_.to_mesh(o_.data)
    bm_.free()
SANTA.parent = SANTA.modifiers["Armature"].object = A.arm
for m in bpy.data.materials:
    n_ = m.name.split(".")[0]
    if n_ in ("muz_kuze", "zena_kuze"):                        # 06 podpovrchový rozptyl kůže
        bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = .22, .018
        bsdf(m).inputs["Subsurface Radius"].default_value = (1., .35, .2)
    if n_.startswith("svetr_"):                                # 02 normálová mapa pleteniny
        nt = m.node_tree
        uv, mp, im, nm = (nt.nodes.new(x) for x in ("ShaderNodeUVMap", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeNormalMap"))
        uv.uv_map = nm.uv_map = "pletenina"
        mp.inputs["Scale"].default_value = (16, 80, 1)
        im.image = bpy.data.images.load(HERE + "/prani_textury/pletenina_normal.png", check_existing=True)
        im.image.colorspace_settings.name = "Non-Color"
        nm.inputs["Strength"].default_value = .7
        nt.links.new(uv.outputs[0], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0]), nt.links.new(im.outputs[0], nm.inputs["Color"]), nt.links.new(nm.outputs[0], bsdf(m).inputs["Normal"])

# ============================================================================ materiály: brusinka, jehličí, zlato a krém proti půlnoční modré
KRE, ZLA, CER, ZEL, BIL, TMA = mat("b_krem", "#E9DABF"), mat("b_zlata", "#E0A63C", .32, metal=.7), mat("b_cervena", "#B8283A", .7), mat("b_zelena", "#2F6A50", .8), mat("b_bila", "#F7F1E4", .6), mat("b_tmava", "#1B1C22", .5)
ZED, RAM, SPA = povrch(mat("b_zed", "#7E3040"), 26, barva=.07, relief=.15), mat("b_ram", "#1C1D24", .45), mat("b_spara", "#241812")
PODL = [povrch(mat(f"b_prkno{i}", c, .2), 7, (.3, 2.2, 1), .16, .02, (.08, .20)) for i, c in enumerate(("#6A4430", "#5A3827", "#754C35"))]      # 07 lesklá podlaha zrcadlí neony
DR, DR2 = povrch(mat("b_drevo", "#9A6540", .5), 9, (.25, 1.8, 1.8), .16, .2, (.3, .6)), mat("b_drevo_tm", "#5A3824", .6)
GAU, GAU2 = povrch(mat("b_gauc", "#D9C7A4"), 60, barva=.06, relief=.35), mat("b_gauc_st", "#B9A27C")
KUCH, KUCH2, DES = povrch(mat("b_kuchyn", "#27406F", .5), 12, barva=.06, relief=.08, drs=(.35, .6)), mat("b_kuchyn_tm", "#1A2C50", .6), povrch(mat("b_deska", "#E6DCC8", .3), 5, barva=.10, relief=.05, drs=(.15, .4))
MED, CHR = mat("b_med", "#D07742", .28, metal=.45), mat("b_chrom", "#D8DDE3", .2, metal=.9)
JE = [mat(f"jehlici{i}", c) for i, c in enumerate(("#2A7A55", "#34906A", "#1F6246"))]
SNH = mat("b_snih", "#EEF3FF", em=.16)
SVET = [mat(f"b_zarovka{i}", c, em=2.4) for i, c in enumerate(("#FFB02E", "#FF5A9E", "#FFE2A8", "#57D8FF"))]
PLAM, ZAROV = mat("b_plamen", "#FFB04A", em=5.), mat("b_zarov", "#FFE0A8", em=4.)
BRA = povrch(mat("b_brambora", "#D2A562"), 16, barva=.14, relief=.35)
bsdf(BRA).inputs["Subsurface Weight"].default_value, bsdf(BRA).inputs["Subsurface Scale"].default_value = .15, .02
XR, YG, YP, STR = 5.0, 2.6, -5.2, 3.5                           # půlšířka, prosklená stěna, přední stěna, strop


# ============================================================================ neony: vlastní písmo z trubiček
def _arc(cx, cy, rx, ry, a0, a1, n=12):
    return [(cx + rx * math.cos(rad(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


HACEK, CARKA = [(-.13, 1.32), (0, 1.17), (.13, 1.32)], [(-.05, 1.15), (.09, 1.34)]
PISM = {"S": (.60, [_arc(.30, .745, .27, .255, 30, 270) + _arc(.30, .245, .28, .245, 90, -145)[1:]]), "T": (.60, [[(0, 1), (.60, 1)], [(.30, 1), (.30, 0)]]), "A": (.64, [[(0, 0), (.32, 1), (.64, 0)], [(.11, .34), (.53, .34)]]),
        "N": (.58, [[(0, 0), (0, 1), (.58, 0), (.58, 1)]]), "Y": (.60, [[(0, 1), (.30, .48), (.60, 1)], [(.30, .48), (.30, 0)]]), "V": (.62, [[(0, 1), (.31, 0), (.62, 1)]]), "E": (.50, [[(.50, 1), (0, 1), (0, 0), (.50, 0)], [(0, .52), (.42, .52)]]),
        "L": (.48, [[(0, 1), (0, 0), (.48, 0)]]), "G": (.66, [_arc(.34, .5, .34, .5, 48, 325, 18) + [(.66, .45), (.40, .45)]]), "U": (.60, [[(0, 1), (0, .30)] + _arc(.30, .30, .30, .30, 180, 360)[1:] + [(.60, 1)]])}
DIA = {"Š": ("S", HACEK, .30), "Ť": ("T", HACEK, .30), "Á": ("A", CARKA, .32), "Ý": ("Y", CARKA, .30)}


def tahy(txt):
    """Text → lomené čáry o výšce písmen 1, vystředěné na šířku."""
    x, L = 0., []
    for z in txt:
        if z == " ":
            x += .42
            continue
        zak, dia, cx = DIA.get(z, (z, None, 0))
        w, P = PISM[zak]
        L += [[(x + a, b) for a, b in p] for p in P] + ([[(x + cx + a, b) for a, b in dia]] if dia else [])
        x += w + .24
    return [[(a - (x - .24) / 2, b) for a, b in p] for p in L]


def neon(jm, tahy_, v, barva, tl, sila=1.9, jadro=.28):
    """Svítící trubičky v rovině XZ: střed bílý, okraj v barvě. Vrací (objekt, vstup síly)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em, lw, mx = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "Emission", "LayerWeight", "ValToRGB"))
    lw.inputs["Blend"].default_value = .5
    c = srgb(barva)
    mx.color_ramp.elements[0].color, mx.color_ramp.elements[1].color = (*[x * (1 - jadro) + jadro for x in c[:3]], 1), c
    mx.color_ramp.elements[0].position, mx.color_ramp.elements[1].position = .04, .34
    nt.links.new(lw.outputs["Facing"], mx.inputs[0]), nt.links.new(mx.outputs[0], em.inputs[0]), nt.links.new(em.outputs[0], out.inputs[0])
    em.inputs[1].default_value = sila
    m.cycles.emission_sampling = "NONE"                        # do místnosti svítí plošná světla, trubičky jen září
    cu = bpy.data.curves.new(jm, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", tl, 1, True
    for p in tahy_:
        s = cu.splines.new("POLY")
        s.points.add(len(p) - 1)
        for q, (a, b) in zip(s.points, p):
            q.co = (a * v, 0, b * v, 1)
    cu.materials.append(m)
    o = bpy.data.objects.new(jm, cu)
    sc.collection.objects.link(o)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False      # do podlahy se zrcadlí širší světelná deska (deska())
    return o, em.inputs[1]


def deska(jm, c, s, barva, sila):
    """Světelná deska vidět jen v odlescích: tenkou trubičku by odlesk v podlaze netrefil. Vrací vstup síly."""
    m = mat(jm, barva, em=sila)
    bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
    m.cycles.emission_sampling = "NONE"
    o = Obj(jm).box(c, s, m).done()
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    return bsdf(m).inputs["Emission Strength"]


def odraz(o, vstup, kolik=.16):
    """Slabý obraz neonu ve skle (zrcadlo přes rovinu okna); hýbe se s ním i jeho síla."""
    d = o.copy()
    d.data = o.data.copy()
    m = o.data.materials[0].copy()
    d.data.materials.clear()
    d.data.materials.append(m)
    sc.collection.objects.link(d)
    d.location.y = 2 * YG - o.location.y
    d.visible_glossy = False
    return next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs[1], kolik, vstup


def hvezda(o, r1, r2, d, m, X=None, n=5):
    """Cípatá hvězda v rovině XZ, tlustá 2·d; X = matice umístění."""
    X = X or Matrix.Identity(4)
    pt = [V(((r1 if a % 2 == 0 else r2) * math.sin(math.pi * a / n), 0, (r1 if a % 2 == 0 else r2) * math.cos(math.pi * a / n))) for a in range(2 * n)]
    for a in range(2 * n):
        for sg in (-1, 1):
            o.poly([X @ q for q in [pt[a], pt[(a + 1) % (2 * n)], V((0, sg * d, 0))][::sg]], m)
    return o


# ============================================================================ byt: podlaha, prosklené stěny, strop
p = Obj("B_podlaha")
for i in range(42):
    y = YP - (i % 3) * .8
    while y < YG:
        p.box((-XR + .12 + i * .24, y + 1.2, -.02), (.234, 2.392, .04), PODL[random.randrange(3)])
        y += 2.4
p.box((0, -1.3, -.06), (10.4, 8.2, .03), SPA).done()
o = Obj("B_ramy")
for i in range(9):
    o.box((-XR + i * 1.25, YG, STR / 2), (.07, .11, STR), RAM)
for i in range(5):
    o.box((-XR, YG - i * 1.25, STR / 2), (.11, .07, STR), RAM)
for z in (.05, 2.72, STR - .05):
    o.box((0, YG, z), (2 * XR, .10, .10 if z != 2.72 else .06), RAM).box((-XR, 0, z), (.10, 5.2, .10 if z != 2.72 else .06), RAM)
o.done(.006)
SKLO = sklo("b_sklo", okraj="#9FC4FF", sila=.10, lesk=.03)     # 09 Fresnel: sklo se u okraje pohledu leskne
Obj("B_sklo").poly([(-XR, YG, 0), (XR, YG, 0), (XR, YG, STR), (-XR, YG, STR)], SKLO).poly([(-XR, -2.4, 0), (-XR, YG, 0), (-XR, YG, STR), (-XR, -2.4, STR)], SKLO).done().visible_shadow = False
o = Obj("B_steny").box((XR + .05, -1.3, STR / 2), (.1, 7.8, STR), ZED).box((0, YP - .05, STR / 2), (2 * XR, .1, STR), ZED).box((-XR - .05, -3.8, STR / 2), (.1, 2.8, STR), ZED)
o.box((0, -1.3, STR + .05), (10.2, 8, .1), KRE)
for i in range(7):                                             # trámy vedou pohled k oknu
    o.box((-4.2 + i * 1.4, -1.3, STR - .07), (.13, 7.7, .16), DR2)
o.done(.01)
LEDP = mat("b_led", "#FFB45A", em=3.2)
o = Obj("B_led")
for i in range(6):                                             # teplé pásky mezi trámy
    o.box((-3.5 + i * 1.4, -1.0, STR - .012), (.05, 5.6, .014), LEDP)
o = o.done()
o.visible_diffuse = False
o = Obj("B_parapet")                                           # sníh naválo venku na římsu
for i in range(46):
    x = -XR + .1 + i * .22
    o.ball((x, YG + .20 + random.uniform(-.03, .05), .04), (random.uniform(.15, .22), .12, random.uniform(.07, .16)), SNH, 1)
o.box((0, YG + .24, -.06), (10.4, .40, .14), RAM).done()

# ============================================================================ noční město
OBZ, NOC = V(srgb("#6A62A6")[:3]), V(srgb("#10172E")[:3])
OKNA = [mat("m_okno0", "#FFC46E", em=1.9), mat("m_okno1", "#FFE4AE", em=1.6), mat("m_okno2", "#A9CDFF", em=1.0)]
OKNO_T = mat("m_okno_tma", "#2C3A66", em=.35)
OKNA_G = mat("m_okno_gulas", "#FFB347", em=0.)                 # rozsvítí se, až se město dozví o guláši
ZEM = -46.


def vez(o, x, y, w, d, h, dil, sv=.38, gul=False):
    """Věžák z kvádru; dil 0–1 = vzdálenost (barva k obzoru); okna jen na stranách ke kameře."""
    c = NOC.lerp(OBZ, dil)
    m = mat(f"m_vez{round(dil * 6)}", "#1B2A4E", em=1.)
    bsdf(m).inputs["Base Color"].default_value, bsdf(m).inputs["Emission Color"].default_value = (0, 0, 0, 1), (*c, 1)
    bsdf(m).inputs["Emission Strength"].default_value = .75
    o.box((x, y, (h + ZEM) / 2), (w, d, h - ZEM), m).box((x, y, h + .12), (w + .3, d + .3, .3), SNH)
    kx, kz = 1.15 + 1.3 * dil, 1.6 + 1.5 * dil
    nx = max(2, int(w / kx))
    for j in range(int(min(h + 22, 40) / kz)):
        z = h - 1.3 - j * kz
        for i in range(nx):
            sviti = random.random() < sv
            if sviti or dil < .3:
                xx = x - w / 2 + w * (i + .5) / nx
                s, v = kx * .27, kz * .30
                o.poly([(xx - s, y - d / 2 - .04, z - v), (xx + s, y - d / 2 - .04, z - v), (xx + s, y - d / 2 - .04, z + v), (xx - s, y - d / 2 - .04, z + v)], (OKNA_G if gul and random.random() < .5 else OKNA[random.choice((0, 0, 1, 2))]) if sviti else OKNO_T)
        sg = -1 if x > 0 else 1                                # bok otočený ke středu
        for i in range(max(2, int(d / kx))):
            if random.random() < sv * .8:
                yy = y - d / 2 + d * (i + .5) / max(2, int(d / kx))
                q = [(x + sg * (w / 2 + .04), yy - kx * .27, z - kz * .3), (x + sg * (w / 2 + .04), yy + kx * .27, z - kz * .3), (x + sg * (w / 2 + .04), yy + kx * .27, z + kz * .3), (x + sg * (w / 2 + .04), yy - kx * .27, z + kz * .3)]
                o.poly(q[::sg], OKNA[random.choice((0, 0, 1, 2))])


mes = Obj("M_mesto")
HX, HY, HH = -.4, 21., 1.7                                     # hospoda naproti, na střeše má neon
vez(mes, HX, HY + 3, 9., 6., HH, .10, .5, True)
for x, y, w, d, h, dil in ((-10.5, 25, 6, 6, 9.5, .12), (9.8, 24, 6.5, 6, 7.5, .12), (-17, 20, 5, 6, 4, .1), (17, 19, 6, 6, 13, .1), (-5.5, 40, 6, 6, 15, .35), (5.0, 42, 7, 7, 11, .35), (14, 44, 7, 7, 19, .4), (-16, 42, 8, 7, 12, .4), (-25, 34, 7, 7, 17, .3), (26, 36, 7, 7, 9, .3),
                          (0, 62, 7, 7, 21, .62), (-10, 66, 8, 7, 14, .66), (9, 68, 7, 7, 26, .68), (20, 66, 8, 8, 15, .66), (-22, 64, 8, 8, 24, .65), (-34, 58, 9, 9, 13, .6), (34, 60, 9, 9, 22, .6), (-3, 90, 9, 8, 13, .92), (13, 92, 9, 8, 17, .92), (-16, 94, 9, 8, 19, .94), (28, 90, 9, 8, 28, .92), (-30, 90, 10, 8, 11, .92)):
    vez(mes, x, y, w, d, h, dil)
for y, h, w in ((16, 6, 5), (6, 3, 6), (-3, 11, 6)):           # město i za levým sklem
    vez(mes, -24, y, w, 7, h, .2)
mes = mes.done()
CEDULE = Obj("M_cedule").box((HX, HY + .10, HH + 1.65), (7.4, .16, 2.9), mat("m_cedule", "#1A1830")).done()
VYV = []                                                       # svislé neony na okolních domech
for x, y, z, w, h, c in ((-7.9, 21.9, 4.2, .7, 4.2, "#FF4FA0"), (7.0, 20.9, 2.6, .7, 3.6, "#46D9FF"), (14.4, 15.9, 5.5, .8, 4.6, "#FFB23E")):
    q = Obj("M_vyvesni").box((x, y, z), (w, .2, h), mat("m_cedule", "#1A1830"))
    mv = mat("m_vyv" + c, c, em=1.7)
    bsdf(mv).inputs["Base Color"].default_value = (0, 0, 0, 1)
    for i in range(4):
        zz = z + h * (.36 - .24 * i)
        if i % 2:
            q.box((x, y - .14, zz), (w * .55, .06, .10), mv).box((x, y - .14, zz - .28), (w * .55, .06, .10), mv)
        else:
            q.cyl((x, y - .11, zz), (x, y - .17, zz), w * .30, w * .30, mv, 8)
    VYV.append(q.done())
for o in [mes, CEDULE] + VYV:
    o.visible_shadow = o.visible_diffuse = False
N_GUL, S_GUL = neon("N_gulas", tahy("GULÁŠ"), 1.55, "#FF2A10", .11, 0., .06)      # neon hospody naproti
N_GUL.location = (HX + .15, HY - .10, HH + .65)
Z_GUL = zare("N_gul_zar", "#FF3A1C", 0, .3)                    # rudá záře ve sněžení kolem nápisu
Z_GUL[0].location, Z_GUL[0].scale = (HX, HY - .4, HH + 1.6), (6.5, 1, 4.2)
nb = Obj("M_obloha").ball((0, 0, -8), (130, 130, 90), mat("m_obloha", "#0B1320", em=1.), 3).done()
m = nb.data.materials[0]
nt = m.node_tree
tc, sp, cr, dv = (nt.nodes.new("ShaderNode" + x) for x in ("NewGeometry", "SeparateXYZ", "ValToRGB", "Math"))
dv.operation, dv.inputs[1].default_value = "DIVIDE", 82.
nt.links.new(tc.outputs["Position"], sp.inputs[0]), nt.links.new(sp.outputs["Z"], dv.inputs[0]), nt.links.new(dv.outputs[0], cr.inputs[0]), nt.links.new(cr.outputs[0], bsdf(m).inputs["Emission Color"])
e = cr.color_ramp.elements
e[0].color, e[1].color = srgb("#7C6AA8"), srgb("#080E20")       # nad městem fialové světlo, nahoře tma
e.new(.10).color, e.new(.34).color = srgb("#3F4E8E"), srgb("#172650")
bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
nb.visible_shadow = nb.visible_diffuse = nb.visible_glossy = False
# sníh: roj ve městě a velké vločky u skla, kam dosvítí neony
SNIH, SNIH_N = Roj("M_snih", 640, mat("m_vlocka", "#FFFFFF", em=.85)), Roj("M_snih_sklo", 150, mat("m_vlocka2", "#FFD2E4", em=1.15))
g0, g1 = rn.random((640, 6)), rn.random((150, 6))


def snezi(t):
    t = t + 20
    P = np.stack([-9 + (g0[:, 0] * 18 + .22 * t + .25 * np.sin(t * .9 + 9 * g0[:, 4])) % 18, YG + .7 + 9.5 * g0[:, 1] ** 1.4, 6.2 - (g0[:, 2] * 10 + t * (.55 + .40 * g0[:, 3])) % 10], 1)
    SNIH.set(P, .014 + .020 * g0[:, 5])
    P = np.stack([-6 + (g1[:, 0] * 12 + .16 * t + .16 * np.sin(t * 1.2 + 9 * g1[:, 4])) % 12, YG + .32 + .8 * g1[:, 1], 3.9 - (g1[:, 2] * 4.6 + t * (.42 + .26 * g1[:, 3])) % 4.6], 1)
    SNIH_N.set(P, .015 + .016 * g1[:, 5])


# ============================================================================ obývák
SOX, SOY, SED = -.55, .20, .47                                  # gauč a výška sedáku
g = Obj("O_gauc").box((SOX, SOY + .04, .24), (2.30, .86, .20), GAU2).box((SOX, SOY + .40, .56), (2.30, .20, .62), GAU2)
for sg in (-1, 1):
    g.box((SOX + sg * 1.09, SOY + .02, .42), (.20, .92, .46), GAU)
obrys(g.done(.04), .007)
g = Obj("O_sedaky")
for sg in (-1, 1):
    g.box((SOX + sg * .49, SOY - .04, .40), (.965, .74, .14), GAU).box((SOX + sg * .49, SOY + .27, .69), (.95, .17, .46), GAU, rx=8)
    for x in (.30, 1.02):
        g.cyl((SOX + sg * x, SOY - .26, 0), (SOX + sg * x, SOY - .26, .14), .018, .028, ZLA, 6)
obrys(g.done(.035), .006)
g = Obj("O_polstare")
for x, m1, rz in ((-.86, CER, 24), (.84, ZEL, -22), (.60, mat("b_horcice", "#D99A34"), -8)):
    g.box((SOX + x, SOY + .10, .66), (.36, .11, .36), m1, rz=rz, rx=-14)
obrys(g.done(.045), .005)
g = Obj("O_koberec")
VIN, JED = mat("b_vinova", "#8E2F3C"), mat("b_jedlova", "#3C6A56")
for i, (r_, m1) in enumerate(((1.52, VIN), (1.40, KRE), (1.32, VIN), (1.29, KRE))):
    g.cyl((-.30, -1.75, .002 + .004 * i), (-.30, -1.75, .010 + .004 * i), r_, r_, m1, 32)
for r1, r2, zz, m1 in ((1.12, .62, .026, JED), (.80, .40, .030, KRE), (.42, .22, .034, VIN)):      # osmicípá hvězda jako na pletených vzorech
    pt = [(-.30 + (r1 if a % 2 == 0 else r2) * math.sin(math.pi * a / 8), -1.75 + (r1 if a % 2 == 0 else r2) * math.cos(math.pi * a / 8), zz) for a in range(16)]
    for a in range(16):
        g.poly([(-.30, -1.75, zz), pt[(a + 1) % 16], pt[a]], m1)
g.done()
KOB = .034                                                     # povrch koberce
sx, sy = SOX - 1.52, SOY + .30                                 # stojací lampa za gaučem
g = Obj("O_lampa").cyl((sx, sy, 0), (sx, sy, .03), .16, .14, TMA, 12).cyl((sx, sy, .03), (sx, sy, 1.62), .013, .013, ZLA, 7).cyl((sx, sy, 1.50), (sx, sy, 1.80), .20, .13, mat("b_stinidlo", "#FFCE86", em=1.7), 12)
g.done()
g = Obj("O_stolek").cyl((0, 0, .335), (0, 0, .38), .50, .50, DR, 18).cyl((0, 0, .345), (0, 0, .36), .505, .505, ZLA, 18).cyl((0, 0, 0), (0, 0, .03), .26, .24, DR2, 10).cyl((0, 0, .03), (0, 0, .335), .045, .06, DR2, 8)
g.cyl((-.32, .20, .38), (-.32, .20, .392), .09, .12, BIL, 12)
for i in range(9):
    a = i * 2.4
    q = (-.32 + .075 * math.cos(a) * (i > 0), .20 + .075 * math.sin(a) * (i > 0), .392 + .010 * (i % 3))
    g.cyl(q, (q[0], q[1], q[2] + .012), .028, .028, (mat("b_linec", "#D9A25F"), mat("b_pernik", "#8A4F2C"))[i % 2], (5, 6, 8)[i % 3])
g.cyl((.36, .16, .38), (.36, .16, .47), .036, .042, CER, 9).cyl((.36, .16, .463), (.36, .16, .472), .037, .037, mat("b_kakao", "#5A3220"), 9).box((.412, .16, .425), (.028, .012, .045), CER)
STOLEK = obrys(g.done(.003), .003)

# stromeček: zubatá patra, sníh na špičkách, žárovky ve spirále a velké baňky v barvách neonů
SX, SY, SV = 1.62, -.42, 2.72
g = Obj("O_stromek").cyl((0, 0, 0), (0, 0, .24), .24, .20, mat("b_kos", "#A9713C"), 12).cyl((0, 0, .20), (0, 0, .60), .05, .045, DR2, 7)
MISTA = []
for i in range(7):
    u = i / 6
    z0, rr, h_, n_ = .40 + 1.72 * u, .84 * (1 - u) + .19 * u, .62 - .18 * u, 17 - i
    sp = [V((rr * (1. if a % 2 == 0 else .74) * math.cos(math.pi * a / n_ + i), rr * (1. if a % 2 == 0 else .74) * math.sin(math.pi * a / n_ + i), z0 + (0 if a % 2 == 0 else .07))) for a in range(2 * n_)]
    vr, st = V((0, 0, z0 + h_)), V((0, 0, z0 + .12))
    for a in range(2 * n_):
        q, q2 = sp[a], sp[(a + 1) % (2 * n_)]
        g.poly([q, q2, vr], JE[(a // 2 + i) % 3]).poly([q2, q, st], JE[2])
        if a % 2 == 0:                                         # poprašek na špičce větve
            g.poly([q + V((0, 0, .012)), q.lerp(q2, .42) + V((0, 0, .012)), q.lerp(vr, .20) + V((0, 0, .012))], SNH).poly([q + V((0, 0, .012)), q.lerp(vr, .20) + V((0, 0, .012)), q.lerp(sp[a - 1], .42) + V((0, 0, .012))], SNH)
    MISTA += [(sp[a], i, a // 2) for a in range(0, 2 * n_, 2)]
STROM = g.done()
g = Obj("O_ozdoby")
BAN = [mat("b_banka0", "#D32341", .2), mat("b_banka1", "#EDB63A", .22, metal=.5), mat("b_banka2", "#FF7FB4", .25), mat("b_banka3", "#F2EEE6", .3)]
for q, i, a in MISTA:
    if (a + i) % 2 == 0:
        r_ = .054 - .004 * i
        g.ball(q + V((0, 0, -r_ * .95)), (r_,) * 3, BAN[(a // 2 + i) % 4], 2).cyl(q + V((0, 0, -.012)), q + V((0, 0, .008)), .013, .013, ZLA, 6)
for i in range(120):
    u = i / 120
    a, rr = u * 2 * math.pi * 6.3, (.80 * (1 - u) + .12 * u) * .84
    g.ball((rr * math.cos(a), rr * math.sin(a), .52 + 1.86 * u), (.0165,) * 3, SVET[i % 4 if i % 3 else 2], 1)
hvezda(g, .17, .075, .045, mat("b_hvezda", "#FFB41E", em=1.5), T(0, 0, SV - .02))
OZDOBY = g.done()


def strom(x=SX, y=SY):
    STROM.location = OZDOBY.location = (x, y, 0)


strom()
g = Obj("O_darky")                                             # pár dárků pro ostatní, daleko od krabičky
for x, y, sx_, sy_, sz, m1, m2, rz in ((2.25, -.95, .34, .30, .26, ZEL, ZLA, 14), (2.30, -.50, .30, .30, .36, CER, BIL, -12), (2.26, -.93, .20, .18, .14, BIL, CER, 34)):
    z0 = .26 if sx_ == .20 else 0
    g.box((x, y, z0 + sz / 2), (sx_, sy_, sz), m1, rz=rz).box((x, y, z0 + sz / 2 + .002), (.045, sy_ + .008, sz + .006), m2, rz=rz).box((x, y, z0 + sz / 2 + .002), (sx_ + .008, .045, sz + .006), m2, rz=rz)
    for sg in (-1, 1):
        g.box(V((x, y, z0 + sz + .032)) + Rz(rz) @ V((sg * .05, 0, 0)), (.10, .035, .05), m2, rz=rz, ry=sg * -28)
DARKY = obrys(g.done(.006), .005)
# neonová kometa (hvězda Ježíška) a její odraz ve skle
hv = [(.36 * (1 if a % 2 == 0 else .45) * math.sin(math.pi * a / 5), .36 * (1 if a % 2 == 0 else .45) * math.cos(math.pi * a / 5)) for a in range(11)]
N_HV, S_HV = neon("N_hvezda", [hv], 1., "#FFB23E", .017)
N_OC, S_OC = neon("N_ocas", [[(-.34 - .02 * i, .02 - .15 * i), (-.72, -.02 - .20 * i), (-1.12 - .06 * i, -.16 - .22 * i), (-1.42 + .10 * i, -.36 - .20 * i)] for i in range(3)], 1., "#FF4FA0", .015)
N_HV.location = N_OC.location = (-.98, YG - .13, 2.42)
Z_HV, S_ZHV, _ = zare("N_hv_zar", "#FF6FA8", .22, .6)
Z_HV.location, Z_HV.scale = (-1.55, YG - .08, 2.28), (1.25, 1, .85)
D_HV = deska("D_hvezda", (-1.55, YG - .10, 2.25), (1.7, .02, .75), "#FF4FA0", 2.6)

# ============================================================================ kuchyňský ostrůvek
KX, KY, KZ = -3.30, .35, .93
g = Obj("K_ostruvek").box((KX, KY, .46), (1.90, .70, .78), KUCH).box((KX, KY + .02, .04), (1.80, .60, .08), TMA).box((KX, KY, KZ - .035), (2.06, .84, .07), DES)
for i in range(4):
    x = KX - .705 + i * .47
    g.box((x, KY - .355, .46), (.43, .02, .66), KUCH).box((x, KY - .366, .46), (.33, .012, .54), KUCH2).box((x, KY - .372, .46), (.30, .012, .51), KUCH).cyl((x - .08, KY - .395, .74), (x + .08, KY - .395, .74), .009, .009, ZLA, 6)
g.box((KX, KY - .40, KZ - .078), (1.94, .02, .014), LEDP)
g.box((KX + .42, KY, KZ + .002), (.60, .50, .008), mat("b_varna", "#101116", .12))
g.done(.008)
g = Obj("K_lampy")
for sg in (-1, 1):
    x = KX + sg * .52
    g.cyl((x, KY, 2.30), (x, KY, STR), .005, .005, TMA, 4)
    rot(g, [(.03, 2.34), (.09, 2.31), (.19, 2.14), (.18, 2.14), (.085, 2.295), (0, 2.30)], [MED, MED, MED, KRE, KRE], 14, (x, KY, 0))
    g.ball((x, KY, 2.20), (.045, .045, .055), ZAROV, 1)
g.done()
g = Obj("K_na_ostruvku")                                       # prkénko, cibule, paprika, talíř s bramborami, bylinky
g.box((KX - .42, KY - .06, KZ + .012), (.42, .28, .024), DR)
for i in range(3):
    rot(g, [(0, 0), (.040, .010), (.054, .036), (.046, .062), (.016, .080), (.007, .098), (0, .106)], povrch(mat("b_cibule", "#C4742E", .4), 9, (3, 3, .4), .14, .1), 9, (KX - .80 + .10 * (i % 2), KY + .16 + .08 * (i // 2), KZ))
for i, (c, x) in enumerate((("#C8321E", 0), ("#8A5A22", .10), ("#3F7A3C", .20))):
    g.cyl((KX - .12 + x, KY + .28, KZ), (KX - .12 + x, KY + .28, KZ + .11), .034, .034, mat("b_koreni" + c, c, .4), 9).cyl((KX - .12 + x, KY + .28, KZ + .11), (KX - .12 + x, KY + .28, KZ + .135), .036, .034, ZLA, 9)
rot(g, [(.07, 0), (.10, .07), (.09, .11), (.08, .10)], mat("b_kvetinac", "#D77A4E"), 9, (KX - .88, KY - .20, KZ))
for i in range(16):
    a = i * 2.4
    g.ball((KX - .88 + .07 * math.cos(a) * (i % 3) / 2, KY - .20 + .07 * math.sin(a) * (i % 3) / 2, KZ + .13 + .05 * (i % 4) / 3), (.034, .030, .020), mat("b_bylinky", "#58A54A"), 1)
g.done(.003)
STOLICKA = obrys(Obj("K_stolicka").box((0, 0, .30), (.44, .34, .05), DR).box((0, -.12, .15), (.36, .04, .28), DR2).box((0, .12, .15), (.36, .04, .28), DR2).done(.006), .004)

# ============================================================================ jídelní stůl a neon Šťastný a veselý
DX, DY, DZ = 3.15, .10, .74
g = Obj("J_stul").box((DX, DY, DZ - .025), (2.00, .90, .05), DR).box((DX, DY, DZ + .002), (1.70, .34, .006), CER).box((DX, DY, DZ + .005), (1.62, .26, .004), KRE)
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        g.cyl((DX + sx_ * .86, DY + sy_ * .34, 0), (DX + sx_ * .90, DY + sy_ * .37, DZ - .05), .026, .038, DR2, 7)
g.done(.006)
g = Obj("J_lavice").box((DX, DY + .86, .45), (1.94, .36, .06), DR)
for sx_ in (-.8, .8):
    g.box((DX + sx_, DY + .86, .21), (.06, .30, .42), DR2)
g.done(.008)
g = Obj("J_svicen")                                            # chvojí a tři svíčky uprostřed stolu
SVICE = [(DX - .30, DY + .02, DZ + .19), (DX, DY + .06, DZ + .24), (DX + .30, DY + .02, DZ + .19)]
for i in range(26):
    q = V((DX - .46 + .92 * i / 25, DY + .03, DZ + .03))
    for j in range(3):
        g.cyl(q, q + V((random.uniform(-.05, .05), random.uniform(-.09, .09), random.uniform(.0, .05))), .015, .002, JE[(i + j) % 3], 4)
    if i % 4 == 1:
        g.ball(q + V((0, random.uniform(-.06, .06), .03)), (.018,) * 3, (CER, ZLA)[i // 4 % 2], 1)
for q in SVICE:
    g.cyl((q[0], q[1], DZ + .01), (q[0], q[1], q[2]), .021, .020, BIL, 8).ball((q[0], q[1], q[2] + .026), (.011, .011, .024), PLAM, 1)
SVICEN = g.done()
N_ST, S_ST = neon("N_stastny", tahy("ŠŤASTNÝ"), .27, "#FF4FA0", .0135)
N_VE, S_VE = neon("N_vesely", tahy("A VESELÝ"), .27, "#1FE08A", .0135)
N_ST.location, N_VE.location = (DX, YG - .13, 2.40), (DX, YG - .13, 1.98)
Z_ST, S_ZST, _ = zare("N_st_zar", "#FF7FA0", .24, .6)
Z_ST.location, Z_ST.scale = (DX, YG - .08, 2.35), (1.30, 1, .70)
D_ST = [deska("D_stastny", (DX, YG - .10, 2.52), (1.5, .02, .30), "#FF4FA0", 2.6), deska("D_vesely", (DX, YG - .10, 2.10), (1.5, .02, .30), "#1FE08A", 2.2)]
g = Obj("N_draty")                                             # neony visí ze stropu na lankách
for x, z in ((-1.02, 2.48), (-1.95, 2.32), (DX - .70, 2.70), (DX + .70, 2.70)):
    g.cyl((x, YG - .13, z), (x, YG - .13, STR), .003, .003, TMA, 3)
g.done()
ODRAZY = [odraz(o, s, m) for o, s, m in ((N_HV, S_HV, .16), (N_OC, S_OC, .16), (N_ST, S_ST, .05), (N_VE, S_VE, .05))]
g = Obj("B_obrazky")                                           # protější stěna: světýlka a pár obrázků (vidět jen zvenku přes sklo)
for x, zz, w_, h_, c in ((-2.1, 1.75, .5, .65, "#E9DABF"), (-1.35, 1.95, .4, .4, "#D99A34"), (-.72, 1.62, .42, .55, "#2F6A50"), (.9, 1.8, .6, .45, "#E9DABF")):
    g.box((x, YP + .02, zz), (w_ + .06, .04, h_ + .06), ZLA).box((x, YP + .045, zz), (w_, .01, h_), mat("b_obr" + c, c, em=.12))
for i in range(40):
    u = i / 39
    g.ball((-3.4 + 5.6 * u, YP + .05, 2.62 - .32 * abs(math.sin(u * math.pi * 3))), (.030,) * 3, SVET[(i % 2) * 2], 1)
g.done()
# police s knihami na brusinkové stěně
g = Obj("J_police")
for z in (1.35, 1.85, 2.35):
    g.box((XR - .13, .2, z), (.24, 2.2, .035), DR)
    y = -.82
    while y < 1.1:
        s, v = random.uniform(.025, .05), random.uniform(.18, .27)
        if random.random() < .82:
            g.box((XR - .13, y + s / 2, z + .018 + v / 2), (.17, s * .94, v), mat(*random.choice((("kn0", "#2F6A50"), ("kn1", "#D99A34"), ("kn2", "#E9DABF"), ("kn3", "#27406F"), ("kn4", "#C8553D")))))
        y += s + (.0 if random.random() < .85 else .16)
g.done(.003)
BYT = [o for o in sc.objects if o.type in ("MESH", "CURVE") and o.name.split("_")[0] in ("O", "K", "J", "B", "M", "N")]

# ============================================================================ rekvizity (střed nebo spodek v počátku)
PRED = set(sc.objects)


def lump(o, c, s_, m, zrno, sub=2, mira=.10):
    """Hrbolatá brambora."""
    rr = random.Random(zrno)
    f = [(V([rr.uniform(-1, 1) for _ in range(3)]).normalized(), rr.uniform(-mira, mira)) for _ in range(9)]
    vs = bmesh.ops.create_icosphere(o.bm, subdivisions=sub, radius=1)["verts"]
    for v in vs:
        n = v.co.normalized()
        k_ = 1 + sum(a * max(0, n.dot(d)) ** 3 for d, a in f)
        v.co = V(c) + V((n.x * s_[0], n.y * s_[1], n.z * s_[2])) * k_
    o._m({"verts": vs}, m)
    return o


# myšlenková bublina: obláček, dvě menší, sluneční paprsky za hrncem a tři tečky
OBL = mat("r_bublina", "#F7F8FF", em=.60)
g = Obj("R_bublina")
for x, zz, r_ in ((0, 0, .30), (-.25, -.03, .21), (.25, -.02, .22), (-.13, .15, .21), (.14, .16, .20), (0, -.14, .20), (-.02, .19, .16)):
    g.ball((x, .13, zz), (r_, .05, r_ * .82), OBL, 2)
BUB = g.done()
BUB.visible_shadow = False
BUBK = [Obj("R_bublinka").ball((0, 0, 0), (r_, r_ * .4, r_ * .9), OBL, 2).done() for r_ in (.062, .038)]
g = Obj("R_paprsky")
for i in range(14):
    a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + .5) / 14
    g.poly([(0, 0, 0), (.27 * math.sin(b), 0, .25 * math.cos(b)), (.27 * math.sin(a), 0, .25 * math.cos(a))], mat("r_paprsek", "#FFB52E", em=1.1))
PAPR = g.done()
TECKY = [Obj("R_tecka").ball((0, 0, 0), (.032, .016, .032), mat("r_tecka", "#5A6A9A", em=.2), 2).done() for _ in range(3)]


def hrnec(jm, telo_, om, zeleny=False):
    """Hrnec s kroužky na bocích, plný guláše."""
    o = rot(Obj(jm), [(0, 0), (.112, 0), (.134, .018), (.140, .120), (.150, .128), (.150, .140), (.131, .140), (.128, .116), (0, .116)], [telo_] * 7 + [om], 18)
    for sg in (-1, 1):
        for i in range(7):
            a, b = math.pi * (i / 7 - .5), math.pi * ((i + 1) / 7 - .5)
            o.cyl((sg * (.140 + .042 * math.cos(a)), .042 * math.sin(a), .098), (sg * (.140 + .042 * math.cos(b)), .042 * math.sin(b), .098), .009, .009, ZLA if telo_ is MED else telo_, 6)
    rr = random.Random(4)
    for i in range(15):                                        # maso, brambory, paprika, petrželka
        a, d = i * 2.4, .108 * math.sqrt((i + .6) / 15)
        m = mat("r_plisen" if zeleny else ("r_maso", "r_bram", "r_maso", "r_paprika", "r_bram")[i % 5], "#6F8F3A" if zeleny else ("#6E2C16", "#EFC66E", "#7C3419", "#DB3A22", "#F2CF80")[i % 5], .45)
        v = rr.uniform(.020, .029) * (.7 if i % 5 == 3 else 1)
        o.box((d * math.cos(a), d * math.sin(a), .121 + rr.uniform(-.002, .006)), (v * 1.25, v, v * .9), m, rz=rr.uniform(0, 90), rx=rr.uniform(-20, 20), ry=rr.uniform(-20, 20))
        if i % 2 and not zeleny:
            o.box((d * math.cos(a + .5), d * math.sin(a + .5), .136), (.011, .007, .003), mat("r_petrzel", "#4F9A3C", .7), rz=i * 40, rx=12)
    for i in range(11 if zeleny else 0):                       # zkažený přetéká přes okraj
        a, d = i * 2 * math.pi / 11 + .2, rr.uniform(.030, .095)
        c = V((.152 * math.cos(a), .152 * math.sin(a), .140))
        o.cyl(c, c - V((0, 0, d)), .017, .011, om, 7).ball(c - V((0, 0, d)), (.015,) * 3, om, 1).ball(c, (.020, .020, .012), om, 1)
    return obrys(o.done(.0015), .0026)


GUL = povrch(mat("r_gulas", "#B4481C", .16), 9, barva=.16, relief=.12)
bsdf(GUL).inputs["Emission Color"].default_value, bsdf(GUL).inputs["Emission Strength"].default_value = srgb("#C4501E"), .16
HRNEC = hrnec("R_hrnec", MED, GUL)
HRNEC_V = hrnec("R_hrnec_velky", mat("r_smalt", "#D8434E", .25), GUL)      # hrnec na ostrůvku
HRNEC_Z = hrnec("R_hrnec_zkazeny", MED, mat("r_zkazeny", "#7ED321", .4, em=.55), True)
PARA_S = []                                                    # stužky páry (kreslená pára do bubliny)
for j in range(3):
    g = Obj("R_para")
    n, m = 9, mat("r_para", "#FFD9A0", em=.8)
    L_ = []
    for i in range(n):
        u = i / (n - 1)
        a = u * 4.2 + j * 2.1
        c, w_ = V((.022 * math.sin(a * 1.3), 0, .19 * u)), .016 * math.sin(math.pi * min(1, u * 1.05 + .08)) + .001
        L_.append((c + V((math.cos(a), math.sin(a), 0)) * w_, c - V((math.cos(a), math.sin(a), 0)) * w_))
    for (a, b), (c, d) in zip(L_, L_[1:]):
        g.poly([a, b, d, c], m)
    PARA_S.append(g.done())
    PARA_S[-1].visible_shadow = False
# telefon, robot, křížek, pečivo, brambory
g = Obj("R_telefon").box((0, 0, 0), (.115, .016, .225), mat("r_mobil", "#23252E", .3)).box((0, -.009, 0), (.102, .003, .205), mat("r_displej", "#3A7BE8", em=.9)).box((0, -.011, .088), (.030, .002, .007), mat("r_mobil", "#23252E", .3))
for i in range(12):
    g.box((-.033 + .033 * (i % 3), -.011, .058 - .036 * (i // 3)), (.022, .002, .022), (SVET + [ZEL])[(i * 3) % 5] if i % 2 else mat("r_ikona", "#FFFFFF", em=.8))
TEL = obrys(g.done(.004), .003)
from prani_hracky import HR        # noqa: E402

for n_, o_ in list(HR.items()):
    if n_ != "robot":
        O.remove(o_)
ROB = HR["robot"]
KRIZ = Obj("R_kriz").box((0, 0, 0), (.30, .022, .052), mat("r_kriz", "#E32036", em=.7), ry=45).box((0, 0, 0), (.30, .024, .052), mat("r_kriz", "#E32036", em=.7), ry=-45).done(.004)
PEC, PEC2 = povrch(mat("r_pecivo", "#D98F3C", .6), 14, barva=.16, relief=.1), mat("r_pecivo_sv", "#F2CF8E", .8)
g = Obj("R_pecivo").ball((.035, .03, .01), (.120, .070, .068), PEC, 2)
for i in (-1, 0, 1):
    g.box((.035 + i * .055, .012, .066 - .012 * abs(i)), (.012, .075, .012), PEC2, rz=24)
for i in range(8):                                             # rohlík
    a, b = math.pi * (.12 + .095 * i), math.pi * (.12 + .095 * (i + 1))
    r0, r1 = .012 + .026 * math.sin(math.pi * i / 8), .012 + .026 * math.sin(math.pi * (i + 1) / 8)
    g.cyl((-.02 - .10 * math.cos(a), -.055, -.075 + .055 * math.sin(a)), (-.02 - .10 * math.cos(b), -.055, -.075 + .055 * math.sin(b)), r0, r1, PEC, 7)
    if 0 < i < 7:
        g.box((-.02 - .10 * math.cos(a), -.088, -.066 + .055 * math.sin(a)), (.006, .005, .006), BIL, rz=i * 30)
PECIVO = obrys(g.done(), .003)
g = Obj("R_brambory")
for i, (x, z, y) in enumerate(((-.075, -.045, 0), (.07, -.05, .01), (0, .05, .015), (-.002, -.055, -.05))):
    lump(g, (x, y, z), (.074, .056, .056), BRA, 11 + i)
BRAMB = obrys(g.done(), .003)


# dopisy: papír v rovině XY, horní okraj k +Y; vstup = kolik řádků (0–6) je napsaných
def dopis(jm, soubor, w, h, em):
    m = mat("r_" + jm, "#FFFFFF", .8)
    nt, b = m.node_tree, bsdf(m)
    uv, sx_, od, na, fl, ad, lt, mx = (nt.nodes.new("ShaderNode" + x) for x in ("UVMap", "SeparateXYZ", "Math", "Math", "Math", "Math", "Math", "Mix"))
    ims = []
    for f in (soubor + "_prazdny.png", soubor + ".png"):
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image, im.extension = bpy.data.images.load(f"{HERE}/gulas_textury/{f}", check_existing=True), "EXTEND"
        nt.links.new(uv.outputs[0], im.inputs[0])
        ims.append(im)
    uv.uv_map, mx.data_type = "UV", "RGBA"
    od.operation, od.inputs[0].default_value = "SUBTRACT", 1.
    na.operation, na.inputs[1].default_value = "MULTIPLY", 6.
    fl.operation, ad.operation, lt.operation = "FLOOR", "ADD", "LESS_THAN"
    nt.links.new(uv.outputs[0], sx_.inputs[0]), nt.links.new(sx_.outputs[1], od.inputs[1]), nt.links.new(od.outputs[0], na.inputs[0]), nt.links.new(na.outputs[0], fl.inputs[0])
    nt.links.new(fl.outputs[0], ad.inputs[0]), nt.links.new(sx_.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], lt.inputs[0])
    A_, B_ = [i for i in mx.inputs if i.type == "RGBA"][:2]
    nt.links.new(lt.outputs[0], mx.inputs[0]), nt.links.new(ims[0].outputs[0], A_), nt.links.new(ims[1].outputs[0], B_)
    v = next(o for o in mx.outputs if o.type == "RGBA")
    nt.links.new(v, b.inputs["Base Color"]), nt.links.new(v, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = em
    n = 8                                                      # list se prohýbá po délce
    P_ = [((x - .5) * w, (j / n - .5) * h, 0) for j in range(n + 1) for x in (0, 1)]
    me = bpy.data.meshes.new("R_" + jm)
    me.from_pydata(P_, [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)])
    me.materials.append(m)
    o = bpy.data.objects.new("R_" + jm, me)
    sc.collection.objects.link(o)
    set_uv(o, [(x, j / n) for j in range(n + 1) for x in (0, 1)])
    return o, lt.inputs[1]


DOP_K, PIS_K = dopis("dopis_kluk", "kluk", .36, .48, .10)
DOP_J, PIS_J = dopis("dopis_jezisek", "jezisek", .36, .48, .30)


def prohni(o, h, kolik):
    """Papír není dokonale rovný: oblouček po délce."""
    for i, v in enumerate(o.data.vertices):
        u = (i // 2) / 8
        v.co.z = kolik * math.sin(math.pi * u)
    o.data.update()


TUZKA = Obj("R_tuzka").cyl((0, 0, .022), (0, 0, .060), .006, .019, mat("r_drevicko", "#EBC48E"), 6).cyl((0, 0, .060), (0, 0, .320), .019, .019, mat("r_tuzka", "#E8AE2C", .4), 6).cyl((0, 0, .320), (0, 0, .345), .020, .020, CHR, 8).cyl((0, 0, .345), (0, 0, .375), .018, .016, mat("r_guma", "#F08A9A"), 8)
TUZKA = obrys(TUZKA.done(), .0026)
SPICKA = Obj("R_spicka").cyl((0, 0, 0), (0, 0, .024), .0012, .0068, mat("r_tuha", "#20222C", .4), 6).done()


# samolepky: placaté tvary s bílým okrajem v rovině XZ, líc k −Y
def nalepka(jm, druh, barva, r_=.045):
    o = Obj("R_nal_" + jm)
    if druh == "hvezda":
        pl = lambda q: [(q * r_ * (1 if a % 2 == 0 else .50) * math.sin(math.pi * a / 5), q * r_ * (1 if a % 2 == 0 else .50) * math.cos(math.pi * a / 5)) for a in range(10)]
    elif druh == "srdce":
        pl = lambda q: [(q * r_ * .062 * 16 * math.sin(a) ** 3, q * r_ * .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (2 * math.pi * i / 18 for i in range(18))]
    else:
        pl = lambda q: [(q * r_ * math.sin(2 * math.pi * a / 18), q * r_ * math.cos(2 * math.pi * a / 18)) for a in range(18)]
    for q, y, m in ((1.22, 0, mat("r_nal_okraj", "#FFFFFF", .4)), (1., -.0014, mat("r_nal_" + barva, barva, .3, em=.12))):
        P_ = pl(q)
        c = V((0, y, 0))
        for i in range(len(P_)):
            a, b = P_[i], P_[(i + 1) % len(P_)]
            o.poly([c, (b[0], y, b[1]), (a[0], y, a[1])], m)
    if druh == "smajl":
        for sg in (-1, 1):
            o.box((sg * r_ * .36, -.0022, r_ * .28), (r_ * .20, .001, r_ * .36), TMA)
        for i in range(6):
            a = rad(210 + 24 * i)
            o.box((r_ * .60 * math.cos(a), -.0022, r_ * .60 * math.sin(a)), (r_ * .28, .001, r_ * .13), TMA, ry=-(math.degrees(a) + 90))
    return o.done()


def oko(jm, r_, zo=.52):
    """Samolepka oko: bílé kolečko a zornička zvlášť."""
    b = nalepka(jm, "kolo", "#FFFFFF", r_)
    b.data.materials[0] = mat("r_oko_okraj", "#2A2430", .4)
    z = Obj("R_zornicka").cyl((0, -.0018, 0), (0, -.0040, 0), r_ * zo, r_ * zo, mat("r_zornicka", "#0E0D12", .6), 14).ball((-r_ * .16, -.0044, r_ * .20), (r_ * .13, .0006, r_ * .13), mat("r_lesk", "#FFFFFF", em=1.), 1).done()
    return b, z


NAL = {n: nalepka(n, d, c) for n, d, c in (("hvezda", "hvezda", "#FFC21E"), ("srdce", "srdce", "#FF3D6E"), ("smajl", "smajl", "#FFD23A"), ("hvezda2", "hvezda", "#3DB8F5"), ("srdce2", "srdce", "#FF8A2A"), ("hvezda3", "hvezda", "#FF4FA0"), ("smajl2", "smajl", "#7ED957"))}
g = Obj("R_arch").box((0, .002, 0), (.24, .002, .32), mat("r_arch", "#FDFBF4", .5))
ARCH = g.done()
ARCH_N = []
for i in range(12):
    n_ = ("hvezda", "srdce", "smajl", "hvezda2", "srdce2", "hvezda3", "smajl2")[(i * 3) % 7]
    d = NAL[n_].copy()
    sc.collection.objects.link(d)
    d.parent, d.location, d.scale = ARCH, (-.075 + .075 * (i % 3), -.001, .115 - .077 * (i // 4 * 0 + i // 3)), (.68,) * 3
    ARCH_N.append(d)

# krabička s víkem, mašlí a visačkou; uvnitř dřevitá vlna
KW, KD, KH = .46, .36, .25
KRT, KRT2 = povrch(mat("r_karton", "#CFA067"), 18, (1, .3, 1), .10, .1), mat("r_karton_tm", "#A87B45")
g = Obj("R_krabice").box((0, 0, .008), (KW - .03, KD - .03, .016), KRT2)     # stěny se v rozích nesmí překrývat, jinak tam jsou černé fleky
for sg in (-1, 1):
    g.box((sg * (KW / 2 - .008), 0, KH / 2), (.016, KD, KH), KRT).box((0, sg * (KD / 2 - .008), KH / 2), (KW - .032, .016, KH), KRT)
g.box((0, -KD / 2 - .002, KH / 2), (.050, .006, KH), CER).box((0, KD / 2 + .002, KH / 2), (.050, .006, KH), CER)
for sg in (-1, 1):
    g.box((sg * (KW / 2 + .002), 0, KH / 2), (.006, .050, KH), CER)
KRAB = obrys(g.done(.002), .004)
g = Obj("R_vlna").box((0, 0, .05), (KW - .034, KD - .034, .05), mat("r_vlna", "#E9C986"))
for i in range(90):
    g.box((random.uniform(-.19, .19), random.uniform(-.14, .14), .078 + random.uniform(0, .022)), (random.uniform(.05, .10), .006, .004), mat(f"r_vlna{i % 3}", ("#F2D89C", "#DDB86E", "#E9C986")[i % 3]), rz=random.uniform(0, 180), rx=random.uniform(-25, 25), ry=random.uniform(-16, 16))
VLNA = g.done()
g = Obj("R_viko").box((0, 0, .030), (KW + .024, KD + .024, .012), KRT)
for sg in (-1, 1):
    g.box((sg * (KW / 2 + .008), 0, .004), (.010, KD + .024, .052), KRT).box((0, sg * (KD / 2 + .008), .004), (KW + .024, .010, .052), KRT)
g.box((0, 0, .037), (.050, KD + .030, .006), CER).box((0, 0, .0382), (KW + .030, .050, .006), CER)      # stuhy ne ve stejné výšce, jinak je křížení černé
VIKO = obrys(g.done(.002), .004)
g = Obj("R_masle").ball((0, 0, .022), (.030, .026, .022), CER, 1)
for sg in (-1, 1):
    g.ball((sg * .068, 0, .034), (.052, .022, .032), CER, 1).box((sg * .060, -.030, .006), (.11, .034, .006), CER, rz=sg * 28)
MASLE = obrys(g.done(), .003)
# obsah krabičky
POT = [obrys(lump(Obj("R_brambora"), (0, 0, 0), s_, BRA, 21 + i).done(), .0024) for i, s_ in enumerate(((.062, .046, .044), (.055, .048, .042), (.066, .045, .042), (.052, .044, .044), (.058, .048, .040), (.060, .042, .042)))]
CIBM = povrch(mat("r_cibule", "#C97830", .35), 9, (3, 3, .4), .16, .12)
CIB = []
for i in range(2):
    g = rot(Obj("R_cibule"), [(0, -.044), (.012, -.042), (.040, -.026), (.050, .0), (.043, .022), (.018, .040), (.008, .058), (.010, .072), (0, .076)], CIBM, 10)
    for j in range(5):
        g.cyl((0, 0, -.042), (.012 * math.cos(j * 1.3), .012 * math.sin(j * 1.3), -.056), .002, .0008, mat("b_vlaska", "#EAD9B0"), 3)
    CIB.append(obrys(g.done(), .0024))
g = Obj("R_koreni").cyl((0, 0, 0), (0, 0, .092), .034, .034, mat("r_paprika_ml", "#C9321C", .35), 10).cyl((0, 0, .092), (0, 0, .118), .036, .033, mat("r_korek", "#C99A62"), 10).box((0, -.0345, .046), (.046, .004, .046), BIL)
hvezda(g, .015, .007, .001, CER, T(0, -.038, .046))
KOR = obrys(g.done(), .0024)
g = Obj("R_obalka").box((0, 0, 0), (.19, .13, .005), mat("r_obalka", "#FFF0CC", .7)).poly([(-.095, .065, .004), (0, -.012, .005), (.095, .065, .004)], mat("r_obalka2", "#F0D9A2", .7)).cyl((0, -.004, .003), (0, -.004, .009), .022, .020, CER, 12)
hvezda(g, .012, .006, .001, ZLA, T(0, -.004, .010) @ Rx(-90).to_4x4())
OBAL = obrys(g.done(), .002)
VISAC = Obj("R_visacka").box((0, 0, 0), (.17, .004, .062), BIL).cyl((.072, -.003, .0), (.072, .003, .0), .006, .006, ZLA, 8).done(.001)
VISAC_T = napis("R_visacka_txt", "KUBMOD", .034, (-.012, -.0045, 0), CER, parent=VISAC)

# Ježíškova hvězda, stuha k hrnci, jiskry, smrad a mouchy
ZLSV = mat("r_zlate_svetlo", "#FFC94A", em=5.)
KOM = hvezda(Obj("R_kometa"), .19, .085, .05, mat("r_kometa", "#FFA914", em=1.5)).done()
LET = hvezda(Obj("R_hvezda_let"), .17, .075, .045, bpy.data.materials["b_hvezda"]).done()      # samolepka, která se v letu změní ve špičku stromku
KOM_Z, S_KOM, W_KOM = zare("R_kometa_zar", "#FFC24A", 1.5, .5)
STUHA = Obj("R_stuha").cyl((0, 0, 0), (0, 0, 1), .007, .007, mat("r_stuha", "#FFD36A", em=1.2), 5).done()
JISK = Roj("R_jiskry", 260, mat("r_jiskra", "#FFD56A", em=4.))
j0 = rn.random((260, 6))
SMRAD = [zare(f"R_smrad{i}", "#8FD43A", 0, 1.4) for i in range(3)]
MOUCHY = Roj("R_mouchy", 6, mat("r_moucha", "#16161A"), False)
KOM.visible_shadow = STUHA.visible_shadow = False
# přilby pro rodiče: hrnec a cedník (v souřadnicích hlavy v klidu)
SMO, SMO2 = mat("r_smalt_m", "#2F62A8", .22), mat("r_smalt_b", "#F4F1E8", .25)
g = rot(Obj("R_prilba_j"), [(.186, 1.835), (.194, 1.828), (.194, 1.842), (.180, 1.850), (.176, 2.030), (.158, 2.045), (0, 2.048)], [SMO2, SMO2, SMO2, SMO, SMO, SMO], 18, (0, .012, 0))
g.cyl((.17, .02, 1.95), (.44, .02, 1.99), .018, .020, TMA, 7).cyl((-.12, -.13, 1.93), (-.12, -.165, 1.93), .03, .03, SMO2, 9)
PRIL_J = obrys(g.done(), .005)
CED = mat("r_cednik", "#C6CDD6", .3, metal=.7)
g = rot(Obj("R_prilba_m"), [(.205, 1.690), (.205, 1.704), (.180, 1.704), (.176, 1.76), (.150, 1.84), (.095, 1.900), (0, 1.918)], CED, 18, (0, .015, 0))
for i in range(3):
    for j in range(12 - 2 * i):
        a, e_ = 2 * math.pi * (j + .5 * (i % 2)) / (12 - 2 * i), (.16, .52, .92)[i]
        n = V((math.cos(e_) * math.cos(a), math.cos(e_) * math.sin(a), math.sin(e_)))
        c = V((0, .015, 1.72)) + V((n.x * .176, n.y * .176, n.z * .198))
        g.cyl(c - n * .004, c + n * .005, .011, .011, TMA, 6)
for sg in (-1, 1):
    for i in range(6):
        a, b = math.pi * (i / 6 - .5), math.pi * ((i + 1) / 6 - .5)
        g.cyl((sg * (.198 + .05 * math.cos(a)), .015 + .05 * math.sin(a), 1.70), (sg * (.198 + .05 * math.cos(b)), .015 + .05 * math.sin(b), 1.70), .008, .008, CED, 5)
PRIL_M = obrys(g.done(), .005)
KAPKA = Obj("R_kapka").cyl((0, 0, .004), (0, 0, .034), .011, .0005, mat("r_pot", "#9FDCFF", .1, em=.35), 8).ball((0, 0, .004), (.011, .011, .011), mat("r_pot", "#9FDCFF", .1, em=.35), 1).done()
KONF = [Roj(f"R_konfety{i}", 46, mat(f"r_konf{i}", c, em=.5), True) for i, c in enumerate(("#FF4F8E", "#FFC53A", "#4FC3FF", "#7BE07F"))]
c0 = rn.random((4, 46, 7))

# kuchyňské náčiní, talíře, vidlička s překvapením
NAB = obrys(rot(Obj("R_naberacka"), [(0, 0), (.050, .012), (.076, .045), (.082, .072), (.074, .072), (.066, .046), (0, .016)], CHR, 14).cyl((.078, 0, .060), (.110, 0, .20), .014, .013, CHR, 7).cyl((.110, 0, .20), (.150, 0, .92), .016, .021, DR, 8).ball((.152, 0, .93), (.026,) * 3, CER, 1).done(), .0035)
NUZ = obrys(Obj("R_nuz").box((0, 0, .11), (.004, .042, .16), CHR).box((0, .004, -.02), (.018, .030, .11), DR2).done(.002), .002)
PULKA = [obrys(rot(Obj("R_pulka"), [(0, .052), (.022, .046), (.046, .024), (.050, 0), (.043, 0), (.040, .001), (.026, .001), (.022, 0), (0, .001)], [CIBM, CIBM, CIBM, BIL, BIL, mat("r_cib_vnitr", "#EFE3F2", .5), BIL, BIL], 12).done(), .002) for _ in range(2)]
TAL = []
for i in range(4):
    g = rot(Obj("R_talir"), [(0, 0), (.080, .002), (.105, .018), (.158, .034), (.160, .040), (.104, .026), (.094, .026), (0, .027)], [SMO2] * 6 + [GUL], 20)
    rr = random.Random(30 + i)
    for j in range(9):
        a, d = j * 2.4, .075 * math.sqrt((j + .5) / 9)
        c = ("#6E2C16", "#EFC66E", "#7C3419", "#DB3A22")[j % 4]
        g.box((d * math.cos(a), d * math.sin(a), .034), (.030, .024, .022), mat(("r_maso", "r_bram", "r_maso", "r_paprika")[j % 4], c, .45), rz=rr.uniform(0, 90), rx=rr.uniform(-15, 15))
    for j in range(2):
        g.box((.118 + .012 * j, .02 - .03 * j, .050 + .01 * j), (.075, .016, .070), PEC2, rz=80 + 12 * j, rx=8)
    TAL.append(obrys(g.done(.002), .0028))
LZ = [obrys(Obj("R_lzice").ball((0, 0, 0), (.022, .009, .030), CHR, 1).cyl((0, 0, .024), (0, .004, .165), .005, .0065, CHR, 6).done(), .0016) for _ in range(3)]
g = Obj("R_vidlicka").cyl((0, 0, .075), (0, .002, .235), .0055, .008, CHR, 6).box((0, 0, .070), (.036, .006, .012), CHR)
for x in (-.0145, -.005, .005, .0145):
    g.cyl((x, 0, .070), (x, 0, .008), .0026, .0018, CHR, 5)
VID = obrys(g.done(), .0016)
KOUS = obrys(lump(Obj("R_kousek"), (0, 0, .016), (.036, .030, .030), mat("r_bram", "#EFC66E", .45), 5, 1, .12).done(), .0022)
MASO = obrys(Obj("R_maso_kus").box((0, 0, 0), (.036, .030, .026), mat("r_maso", "#6E2C16", .45)).done(.002), .0022)      # kousek, který krade Arny
OKO1, ZOR1 = oko("ok1", .0155)
OKO2, ZOR2 = oko("ok2", .0200)

# Franta: brambora se samolepkovýma očima, čepičkou a ubrouskem na dětské židličce
g = lump(Obj("R_franta"), (0, 0, .085), (.066, .058, .086), BRA, 3, 3, .09)
rr = random.Random(8)
for _ in range(16):
    n = V((rr.uniform(-1, 1), rr.uniform(-1, .3), rr.uniform(-.8, .9))).normalized()
    g.ball((n.x * .066, n.y * .058, .085 + n.z * .086), (.0035, .0035, .0035), mat("r_ocko", "#8A6232"), 1)
SAL = [mat("r_sala_z", "#2F8F5B"), BIL]
for i in range(20):                                            # pletená šála a její cípek
    a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
    g.cyl((.061 * math.cos(a), .054 * math.sin(a), .040), (.061 * math.cos(b), .054 * math.sin(b), .040), .0125, .0125, SAL[i // 2 % 2], 6)
for i in range(4):
    g.box((.036 + .002 * i, -.060 - .001 * i, .034 - .012 * i), (.024, .008, .013), SAL[i % 2], rz=24)
FRANTA = obrys(g.done(), .0028)
FR_OK = [oko(f"fr{i}", r_) for i, r_ in enumerate((.0235, .0205))]
g = Obj("R_fr_cepicka").cyl((0, 0, 0), (.006, 0, .040), .040, .024, CER, 10).cyl((.006, 0, .040), (.030, 0, .066), .024, .006, CER, 10).ball((.036, 0, .068), (.012,) * 3, BIL, 1)
for i in range(12):
    a = 2 * math.pi * i / 12
    g.ball((.040 * math.cos(a), .040 * math.sin(a), .002), (.012, .012, .010), BIL, 1)
FR_CEP = obrys(g.done(), .0022)
g = Obj("R_zidlicka").box((0, 0, .062), (.15, .13, .014), DR)
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        g.cyl((sx_ * .060, sy_ * .050, 0), (sx_ * .056, sy_ * .046, .06), .008, .009, DR, 6)
    g.cyl((sx_ * .060, .058, .06), (sx_ * .062, .074, .215), .008, .008, DR, 6)
for zz in (.115, .150, .190):
    g.box((0, .068 + .04 * (zz - .11), zz), (.125, .008, .022), CER if zz > .18 else DR)
ZIDL = obrys(g.done(.002), .0024)

# Arnymodova miska na kolečkách: smaltovaná mísa na skateboardu
TYR = mat("r_tyrkys", "#2FA79B", .25)
g = rot(Obj("R_miska"), [(0, .085), (.150, .088), (.215, .150), (.250, .255), (.262, .262), (.262, .276), (.246, .276), (.238, .258), (.200, .160), (.140, .108), (0, .104)], [TYR, TYR, TYR, SMO2, SMO2, SMO2, SMO2, SMO2, SMO2, SMO2], 22)
g.box((0, 0, .072), (.26, .50, .022), DR)
for sg in (-1, 1):
    g.box((0, sg * .285, .088), (.25, .10, .020), DR, rx=sg * 20).box((0, sg * .17, .048), (.20, .035, .024), CHR)
for a in range(5):                                             # rybičky na smaltu
    w_ = 2 * math.pi * (a + .75) / 5
    c = V((.228 * math.cos(w_), .228 * math.sin(w_), .190))
    g.ball(c, (.030, .030, .016), SMO2, 1)
MISKA = obrys(g.done(.002), .004)
KOLA = [obrys(Obj("R_kolo").cyl((-.022, 0, 0), (.022, 0, 0), .040, .040, mat("r_kolo", "#FF6FA0", .35), 12).cyl((-.026, 0, 0), (.026, 0, 0), .014, .014, CHR, 8).box((.0225, 0, .024), (.002, .010, .018), BIL).box((-.0225, 0, .024), (.002, .010, .018), BIL).done(), .0026) for _ in range(4)]


def miska(kde, yaw=0, ujeto=0., pitch=0):
    """Miska na kolečkách; kolečka se točí podle ujeté dráhy (jede k −Y svého prostoru)."""
    B = T(*kde) @ (Rz(yaw) @ Rx(pitch)).to_4x4()
    MISKA.matrix_world = B
    for o, (x, y) in zip(KOLA, ((-.105, -.17), (.105, -.17), (-.105, .17), (.105, .17))):
        o.matrix_world = B @ T(x, y, .040) @ Rx(math.degrees(ujeto / .040)).to_4x4()
    return [MISKA] + KOLA


# vana s kaprem (česká klasika)
g = rot(Obj("R_vana"), [(0, .10), (.40, .10), (.62, .20), (.74, .56), (.80, .60), (.80, .64), (.72, .64), (.66, .54), (.55, .24), (0, .18)], [SMO2] * 9, 24)
bmesh.ops.scale(g.bm, vec=(1, .54, 1), verts=g.bm.verts)
for x in (-.42, .42):
    for y in (-.17, .17):
        g.cyl((x, y, 0), (x * 1.05, y * 1.05, .14), .020, .032, ZLA, 7)
g.cyl((.86, 0, .50), (.86, 0, .92), .016, .016, ZLA, 8).cyl((.86, 0, .92), (.66, 0, .96), .015, .013, ZLA, 8).cyl((.66, 0, .96), (.66, 0, .91), .013, .013, ZLA, 8)
VANA = obrys(g.done(), .005)
VODA = Obj("R_voda").cyl((0, 0, .50), (0, 0, .53), .64, .655, mat("r_voda", "#5FB9D8", .06, em=.10), 24)
bmesh.ops.scale(VODA.bm, vec=(1, .54, 1), verts=VODA.bm.verts)
for i in range(26):                                            # pěna po krajích
    a = random.uniform(0, 6.283)
    d = random.uniform(.74, .98)
    VODA.ball((.60 * d * math.cos(a), .60 * .54 * d * math.sin(a), .545), (random.uniform(.03, .06),) * 3, mat("r_pena", "#F4FAFF", em=.12), 1)
VODA = VODA.done()
CAKY = Roj("R_caky", 40, mat("r_kapka_v", "#CFEFFF", .1, em=.6), False)
DYCH = zare("R_dych", "#DCE8FF", 0, 1.2)                        # zamlžené sklo u pusy
PARY = [zare(f"R_para_v{i}", "#FFE3C2", 0, 1.6) for i in range(4)]      # 10 pára nad hrncem
ZLATO = zare("R_zlato", "#FFC24A", 0, .5)
REKV = [o for o in sc.objects if o not in PRED and o.type in ("MESH", "FONT")]


# ============================================================================ světla: každé patří k něčemu vidět (lampa, stromek, neon, svíčky, město)
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
WB.inputs[0].default_value, WB.inputs[1].default_value = srgb("#4A4C8E"), .16
L_KLIC = lampa("L_klic", "AREA", (-1.7, -4.2, 2.7), (-.2, -.8, .8), 0, "#FFDDB4", size=1.0)
L_VYPLN = lampa("L_vypln", "AREA", (1.9, -4.4, 1.5), (0, -.6, .8), 0, "#D9C2FF", size=1.6)
L_STROM = lampa("L_strom", "POINT", (SX - .75, SY - .75, 1.35), (0, 0, 0), 0, "#FFC070", shadow_soft_size=.25)
L_LAMPA = lampa("L_lampa", "POINT", (sx, sy, 1.40), (0, 0, 0), 0, "#FFBF78", shadow_soft_size=.16)
L_NEON = lampa("L_neon", "AREA", (-1.5, YG - .3, 2.3), (-.3, -1.4, .7), 0, "#FF5FA8", size=.9)
L_MESTO = lampa("L_mesto", "AREA", (.8, YG - .12, 1.9), (0, -1.5, .8), 0, "#7FA2FF", size=2.6)
L_STROP = lampa("L_strop", "AREA", (0, -.8, STR - .22), (0, -.8, 0), 0, "#FFC98E", size=3.4)
L_KUCH = lampa("L_kuch", "AREA", (KX + .9, -2.6, 2.6), (KX, .7, 1.1), 0, "#FFDDB4", size=.9)
L_KUCH_P = [lampa("L_kuch_p", "POINT", (KX + sg * .52, KY, 2.10), (0, 0, 0), 0, "#FFCF90", shadow_soft_size=.08) for sg in (-1, 1)]
L_JID = lampa("L_jid", "AREA", (DX - 1.1, -2.7, 2.5), (DX, .8, 1.0), 0, "#FFDDB4", size=.9)
L_SVICE = lampa("L_svice", "POINT", (DX, DY - .02, DZ + .42), (0, 0, 0), 0, "#FFB050", shadow_soft_size=.06)
L_NEON2 = lampa("L_neon2", "AREA", (DX, YG - .4, 2.55), (DX, -.6, .7), 0, "#FF7FA6", size=1.5)
L_TVAR = lampa("L_tvar", "AREA", (0, -3, 1.4), (0, 0, 1.2), 0, "#FFCB96", size=.45)
L_ZLATA = lampa("L_zlata", "POINT", (0, 0, 0), (0, 0, 0), 0, "#FFBE4A", shadow_soft_size=.10)
KAUST, KAUST_W = kaustiky("L_kaust", "#8FD8FF")                # 08 kaustiky z vany a sklenic
for l in (L_KLIC, L_VYPLN, L_KUCH, L_JID, L_TVAR, L_MESTO, L_STROP):
    l.visible_glossy = False
SVETLA = [o for o in sc.objects if o.type == "LIGHT"]
sc.cycles.use_light_tree = False
sc.cycles.denoising_prefilter, sc.cycles.transparent_max_bounces = "ACCURATE", 12
sc.view_settings.view_transform, sc.view_settings.exposure = "ACES 1.3", .8      # 12 ACES


def zona(z, **kw):
    """Rozsvítí jeden kout: O = obývák, K = kuchyně, J = jídelna, N = noc jen s neony."""
    E = dict(O=dict(KLIC=190, VYPLN=46, STROM=24, LAMPA=16, NEON=62, MESTO=60, STROP=54), K=dict(KUCH=150, KUCH_P=16, MESTO=52, STROP=44, NEON=30), J=dict(JID=130, SVICE=8, NEON2=62, MESTO=44, STROP=36),
             N=dict(STROM=9, NEON=95, MESTO=90, STROP=3))[z]
    E.update(kw)
    for o in SVETLA:
        o.data.energy = float(E.get(o.name.split(".")[0][2:].upper(), 0))


SKUPINA = {h: [h.body, h.face] for h in (J, M, K, A)}
SKUPINA[K].append(O["Kubmod_licka"])


def jeviste(herci, rekvizity=(), cepice=True):
    """Zapne herce a rekvizity, vše ostatní schová; cepice = vánoční čepice rodičů a kocoura."""
    for h_, L in SKUPINA.items():
        for o in L:
            o.hide_render = h_ not in herci
    for h_, o in ((J, CEP_J), (M, CEP_M), (A, SANTA)):
        o.hide_render = not (h_ in herci and (cepice or h_ is A))
    vid = set(rekvizity)
    for o in REKV:
        o.hide_render = o not in vid
    KAPR.o.hide_render = KAPR.cepice.hide_render = True
