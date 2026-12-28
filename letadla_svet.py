"""
Letiště Mňaukov pro sérii „Kočka v letadle“. Staví se po krocích zadání; proměnná KROK (1–8) zastaví stavbu po daném kroku:
1 Modeling  2 Base color  3 Textures  4 Materials  5 Lighting  6 Fog  7 Snowfall  8 Post-processing
Osy světa: dráha podél X (y 22…46), jih (−Y) = hangáry a terminál, sever (+Y) = vesnice, les a hory, slunce zapadá na západoseverozápadě.
"""
from letadla_herci import *          # noqa: F403
from letadla_modely import ciste_sklo, deska, disk, kridlo, mix, obrys_material, plast, tlapka, trubka          # noqa: F401
from mathutils import noise

obrys_material()
KROK = int(os.environ.get("KROK", 8))
S = V((-.955, .200, .215)).normalized()                        # směr ke slunci (odkud svítí)
S_K = V((-.975, .185, .118)).normalized()                      # kde je vidět kotouč: v sedle hor nad dráhou
S_h = V((S.x, S.y, 0)).normalized()
RR = random.Random(11)

# palety z internetu: 1 Golden Hour (figma.com), 2 Glacier Blush a 3 Twilight Lagoon (media.io); první = zenit … poslední = obzor
NALADA = {
    1: dict(strana=("#214675", "#614E72", "#FF785E", "#FF9E4A", "#FFC345"), proti=("#214675", "#3F5C93", "#8A7FB4", "#D98FA0", "#FFB08C"), slunce=("#FFB061", 3.6), fil=("#9FB2EA", .62), opar=("#8C86B8", "#FFB27C"), dosah=760., mraky=("#6A5C94", "#F07A6C", "#FFD08A"), jas=1.0, alpy=("#FF8A55", 2.7)),
    2: dict(strana=("#8D7AA8", "#C79DBB", "#F7C9D4", "#FFD6A5", "#F4E7E4"), proti=("#6F78B4", "#8D7AA8", "#C6A5C6", "#F7C9D4", "#F4D9DC"), slunce=("#FFD6A5", 3.2), fil=("#B9B6EE", .78), opar=("#B7A3CC", "#FFD0B4"), dosah=820., mraky=("#9A8CC0", "#F0B6C8", "#FFF1DC"), jas=1.0, alpy=("#FFA98C", 2.0)),
    3: dict(strana=("#21384F", "#45677C", "#94536D", "#D96A70", "#F6A96E"), proti=("#182A40", "#21384F", "#34526B", "#45677C", "#7D6F8C"), slunce=("#8FB2E6", .55), fil=("#5F84BE", .62), opar=("#33506C", "#A8627A"), dosah=300., mraky=("#2A4159", "#6C5470", "#E07C74"), jas=.95, alpy=("#D96A70", .55)),
}


def nova_skupina():
    """06 Fog: jeden společný uzel mlhy pro všechny materiály světa; barva se směrem ke slunci mění ze studené v teplou."""
    g = bpy.data.node_groups.new("Mlha", "ShaderNodeTree")
    for n, io, ty in (("Shader", "INPUT", "NodeSocketShader"), ("Shader", "OUTPUT", "NodeSocketShader")):
        g.interface.new_socket(n, in_out=io, socket_type=ty)
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(g.nodes.new("ShaderNode" + t))
    gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    cd, ge = N("CameraData"), N("NewGeometry")
    dv, po, ne, ex, om = N("Math", operation="DIVIDE"), N("Math", operation="POWER"), N("Math", operation="MULTIPLY"), N("Math", operation="EXPONENT"), N("Math", operation="SUBTRACT")
    dt, mr, mx, em, ms = N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHSTEP"), N("Mix", data_type="RGBA"), N("Emission"), N("MixShader")
    L_ = g.links.new
    dv.name, mx.name, em.name, dt.name, ms.name = "dosah", "barva", "svit", "slunce", "smes"
    po.inputs[1].default_value, ne.inputs[1].default_value, om.inputs[0].default_value = 1.25, -1., 1.
    L_(cd.outputs["View Distance"], dv.inputs[0]), L_(dv.outputs[0], po.inputs[0]), L_(po.outputs[0], ne.inputs[0]), L_(ne.outputs[0], ex.inputs[0]), L_(ex.outputs[0], om.inputs[1])
    L_(ge.outputs["Incoming"], dt.inputs[0])
    dt.inputs[1].default_value = -S_K
    mr.inputs[1].default_value, mr.inputs[2].default_value = .15, 1.
    L_(dt.outputs["Value"], mr.inputs[0]), L_(mr.outputs[0], mx.inputs[0]), L_(mx.outputs[2], em.inputs[0])
    L_(om.outputs[0], ms.inputs[0]), L_(gi.outputs[0], ms.inputs[1]), L_(em.outputs[0], ms.inputs[2]), L_(ms.outputs[0], go.inputs[0])
    return g


MLHA = nova_skupina()


def mlz(m):
    """Zapojí mlhu před výstup materiálu."""
    if KROK < 6:
        return m
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if out.inputs[0].links and out.inputs[0].links[0].from_node.type != "GROUP":
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = MLHA
        nt.links.new(out.inputs[0].links[0].from_socket, g.inputs[0]), nt.links.new(g.outputs[0], out.inputs[0])
    return m


def sm(jm, hexcol, rough=.85, metal=0., em=0., tex=None, mlh=True):
    """Materiál světa po krocích: 2 barva, 3 textura (měřítko, barva, reliéf, tah), 4 drsnost a kov, 6 mlha."""
    if jm in bpy.data.materials:
        return bpy.data.materials[jm]
    m = mat(jm, hexcol, rough if KROK >= 4 else 1., em, metal if KROK >= 4 else 0.)
    if tex and KROK >= 3:
        k_, ba, re, *q = tex
        povrch(m, k_, q[0] if q else (1, 1, 1), ba, re, (max(.05, rough - .28), min(1, rough + .16)) if KROK >= 4 else None)
    return mlz(m) if mlh else m


SNIH, SNIH2, SNIH3 = sm("lz_snih", "#F1F4FC", .7, tex=(.9, .05, .5)), sm("lz_snih2", "#DDE5F5", .75, tex=(1.4, .05, .4)), sm("lz_snih3", "#C6D2EA", .8)
ASF, ASF2, BET1, BET2, BET3 = sm("lz_asfalt", "#4A5064", .62, tex=(1.1, .14, .35)), sm("lz_asfalt2", "#3C4154", .5, tex=(.7, .12, .3)), sm("lz_beton1", "#9A9CAC", .72, tex=(1.6, .08, .30)), sm("lz_beton2", "#8E90A2", .66, tex=(1.3, .10, .30)), sm("lz_beton3", "#A6A6B4", .76, tex=(1.9, .07, .30))
CARA, CZL, CCER, SPARA = sm("lz_cara", "#F4F2EA", .6), sm("lz_cara_zl", "#FFC32E", .6), sm("lz_cara_cer", "#E2483C", .6), sm("lz_spara", "#5B5E72", .9)
PLE, PLE2, PLE3, PLT, OCL = sm("lz_plech", "#7FA0BE", .42, .35, tex=(6, .06, .15)), sm("lz_plech2", "#5E7F9F", .46, .35), sm("lz_plech3", "#D8DEE8", .4, .2), sm("lz_plech_tm", "#33475F", .5, .3), sm("lz_ocel", "#77839A", .35, .7)
ZDI, ZDI2, CIH = sm("lz_zdivo", "#EFE3D2", .85, tex=(2.4, .05, .25)), sm("lz_zdivo2", "#D8C5B2", .85), sm("lz_cihla", "#B65C48", .85, tex=(3, .12, .4))
TEP, TEP2, STU, TMA_ = sm("lz_tepla", "#FFB354", em=1.15), sm("lz_tepla2", "#FFCB7E", em=.95), sm("lz_studena", "#BFE0FF", em=1.5), sm("lz_tma", "#1B2030", .6)
SKT = sm("lz_sklo_t", "#2B4362", .10, .0)
JEH, JEH2, JEH3, KME = sm("lz_jehlici", "#2C5A55", .9, tex=(5, .12, .4)), sm("lz_jehlici2", "#3B7168", .9), sm("lz_jehlici3", "#23474C", .9), sm("lz_kmen", "#5C4238", .9)
SKA, SKA2, SKA3, LES1, LES2 = sm("lz_skala", "#6A6E95", .9, tex=(.05, .10, .0)), sm("lz_skala2", "#565A82", .9), sm("lz_skala3", "#7E7FA6", .9), sm("lz_les", "#3C5A6E", .95), sm("lz_les2", "#466880", .95)
HSN, HSN2 = sm("lz_hsnih", "#F4F3FA", .8), sm("lz_hsnih2", "#D9DDF0", .8)
VCE, VCE2, VZL, VTY, VTY2, VBI, VDR, VDR2, VGU, VMO = sm("lz_cervena", "#D9362B", .45), sm("lz_vinova", "#8F2B3A", .5), sm("lz_zluta", "#FFC345", .45), sm("lz_tyrkys", "#17908F", .45), sm("lz_tyrkys2", "#0F6468", .5), sm("lz_bila", "#F6F4EE", .5), sm("lz_drevo", "#A8673A", .7, tex=(3, .14, .3, (1, 8, 1))), sm("lz_drevo2", "#7C4A2B", .7), sm("lz_guma", "#1D1E24", .85), sm("lz_modra", "#2F6FB0", .45)
VOR = sm("lz_oranz", "#F47B2C", .5)
SVC, SVZ, SVM, SVB, SVJ = sm("lz_sv_cer", "#FF3A2A", em=7), sm("lz_sv_zel", "#3DFF86", em=6), sm("lz_sv_mod", "#4E8BFF", em=7), sm("lz_sv_bil", "#FFF2D2", em=8), sm("lz_sv_jan", "#FFB43A", em=7)
PIS, PISB = sm("lz_pismo", "#1E2740", .7), sm("lz_pismo_b", "#FFF6E2", .5, em=.5)
for m_ in (TEP, TEP2, STU, SVC, SVZ, SVM, SVB, SVJ, PISB):
    m_.cycles.emission_sampling = "NONE"                       # malá světla jen svítí do oka, scénu osvětlují lampy

SVET = {}                                                      # jméno skupiny → objekty (kvůli schovávání)


def hot(sk, g, bevel=0, stin=True):
    o = g.done(bevel)
    if bevel:
        zapec(o)
    o.visible_shadow = stin
    SVET.setdefault(sk, []).append(o)
    return o


def pis(sk, txt, vel, loc, m=PIS, rot=(90, 0, 0), ext=.02):
    o = napis("N_" + txt[:12], txt, vel, loc, m, rot)
    o.data.extrude = ext
    SVET.setdefault(sk, []).append(o)
    return o


def ctv(g, x0, y0, x1, y1, z, m):
    g.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)


def hrudka(g, x, y, r_, v, m=None, z=0., rr=RR):
    """Hromádka sněhu: zploštělá hranatá koule."""
    n0 = len(g.bm.verts)
    g.ball((x, y, z), (r_ * rr.uniform(.85, 1.2), r_ * rr.uniform(.8, 1.15), v), m or rr.choice((SNIH, SNIH, SNIH2)), 1)
    g.bm.verts.ensure_lookup_table()
    for q in g.bm.verts[n0:]:
        q.co.x += rr.uniform(-.13, .13) * r_
        q.co.y += rr.uniform(-.13, .13) * r_
        q.co.z = max(z - .04, q.co.z + rr.uniform(-.10, .10) * v)


# ============================================================================ 1 Modeling: země, dráha, odbavovací plocha
def zeme():
    g = Obj("Z_snih")                                          # zasněžené pole s vlnami
    X = [-420, -330, -260, -200, -150, -110, -80, -60, -44, -30, -16, 0, 16, 30, 44, 60, 80, 110, 150, 200, 260, 330, 420]
    Y = [-120, -90, -70, -56, -46, 47.2, 50, 55, 62, 72, 86, 104, 128, 160, 200, 250]
    vy = lambda x, y: -.05 if y < 47.5 and y > -50 and abs(x) < 290 else .30 * noise.noise(V((x * .05, y * .06, 3))) * min(1, max(abs(y - 34) - 13, abs(x) - 262, 0) / 14) + max(0, y - 90) * .018
    P = [[g.bm.verts.new((x + (RR.uniform(-3, 3) if 55 < y < 250 else 0), y + (RR.uniform(-2, 2) if 60 < y < 240 else 0), vy(x, y))) for x in X] for y in Y]
    for A, B in zip(P, P[1:]):
        for i in range(len(X) - 1):
            g.bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])).material_index = mix(g, (SNIH, SNIH2)[(i * 7 + len(g.bm.faces) // 3) % 2])
    hot("zeme", g)
    g = Obj("Z_draha")
    ctv(g, -262, 21.4, 262, 46.6, 0, ASF2), ctv(g, -262, 22.2, 262, 45.8, .004, ASF)
    for y in (23.0, 44.6):
        ctv(g, -258, y, 258, y + .45, .008, CARA)
    for i in range(-21, 22):
        ctv(g, i * 12 - 3.2, 33.72, i * 12 + 3.2, 34.28, .008, CARA)
    for sg in (-1, 1):                                         # prahy, čísla, dotyková zóna
        for j in range(12):
            ctv(g, min(sg * 254, sg * 243), 24.2 + 1.68 * j, max(sg * 254, sg * 243), 25.2 + 1.68 * j, .008, CARA)
        for x, n_ in ((190, 3), (165, 2), (140, 1)):
            for q in range(n_):
                for y in (27.2 + 1.7 * q, 39.4 - 1.7 * q):
                    ctv(g, min(sg * x, sg * (x - 11)), y, max(sg * x, sg * (x - 11)), y + 1.0, .008, CARA)
        for y in (28.4, 37.4):
            ctv(g, min(sg * 118, sg * 98), y, max(sg * 118, sg * 98), y + 2.3, .008, CARA)
    rr = random.Random(5)
    for _ in range(46):                                        # stopy pneumatik v dotykové zóně
        x, y, l = rr.choice((-1, 1)) * rr.uniform(70, 150), 34 + rr.choice((-2.4, 2.4, -.4, .4)) + rr.uniform(-.5, .5), rr.uniform(8, 26)
        ctv(g, x, y, x + l, y + .30, .010, sm("lz_stopa", "#333749", .7))
    # pojezdová dráha rovnoběžně s dráhou a dvě spojky
    ctv(g, -205, 9.0, 205, 17.6, .0, ASF2)
    for x in (-150, 0 + 96, 150, -84):
        ctv(g, x - 5, 17.4, x + 5, 21.6, .001, ASF2)
        for y0, y1 in ((17.6, 19.0), (19.6, 20.2)):
            for q in range(4):
                ctv(g, x - 4.4 + 2.3 * q, y0 + .35, x - 4.4 + 2.3 * q + 1.5, y0 + .55, .010, CZL)
    ctv(g, -205, 13.20, 205, 13.42, .010, CZL)
    for y in (9.35, 17.1):
        ctv(g, -205, y, 205, y + .12, .010, CZL)
    hot("zeme", g)
    pis("zeme", "09", 9.0, (-228, 34, .014), CARA, (0, 0, -90), .001), pis("zeme", "27", 9.0, (228, 34, .014), CARA, (0, 0, 90), .001)
    # sníh po okrajích dráhy a pojezdu
    g = Obj("Z_zaveje")
    for y0, y1, dx, r0 in ((20.7, 21.0, 2.3, .8), (47.2, 48.0, 2.6, 1.0), (18.0, 18.3, 2.6, .6)):
        x = -200.
        while x < 200:
            if not (y0 < 21.5 and any(abs(x - q) < 6.6 for q in (-150, 96, 150, -84))):
                hrudka(g, x, RR.uniform(y0, y1), r0 * RR.uniform(.7, 1.5), RR.uniform(.18, .5) * (1.2 if y0 > 40 else .8))
            x += dx * RR.uniform(.6, 1.3)
    hot("zeme", g)
    # odbavovací plocha z betonových panelů
    g = Obj("Z_plocha")
    rr = random.Random(8)
    for i in range(-15, 15):
        for j in range(8):
            ctv(g, i * 5, -30 + j * 4.9, i * 5 + 5, -30 + j * 4.9 + 4.9, .0, rr.choice((BET1, BET1, BET2, BET3)))
    for i in range(-15, 16):
        ctv(g, i * 5 - .035, -30, i * 5 + .035, 9.0, .006, SPARA)
    for j in range(9):
        ctv(g, -75, -30 + j * 4.9 - .035, 75, -30 + j * 4.9 + .035, .006, SPARA)
    ctv(g, -205, -46, -75, 9.0, -.004, ASF), ctv(g, 75, -46, 205, 9.0, -.004, ASF), ctv(g, -75, -50, 75, -30, -.004, ASF)
    for r0, x0 in ((9., -14.), (9., 52.)):                     # vodicí čáry stání
        P = [(x0 + r0 * math.cos(rad(a)) - r0, 13.3 - r0 + r0 * math.sin(rad(a))) for a in range(0, 91, 9)][::-1]
        P = P + [(x0, 13.3 - r0 - 22)]
        for a, b in zip(P, P[1:]):
            d = (V((*b, 0)) - V((*a, 0))).normalized()
            n = V((-d.y, d.x, 0)) * .09
            g.poly([V((*a, .010)) - n, V((*b, .010)) - n, V((*b, .010)) + n, V((*a, .010)) + n][::-1], CZL)
    for x in (-24, 6, 38):
        ctv(g, x, -25, x + .16, 5, .010, CCER)
    hot("zeme", g)
    # kaluže a olejové skvrny (lesk), sníh nafoukaný na ploše
    g = Obj("Z_kaluze")
    KAL = sm("lz_kaluz", "#39425A", .06, mlh=True)
    for x, y, a, b in ((-6, -11, 2.6, 1.1), (5.5, 3.2, 3.0, .9), (-16, 4.5, 2.2, .9), (24, -7, 2.8, 1.2), (-27, -13, 2.2, 1.0), (2.2, -19, 2.4, .9), (30, 6.8, 2.5, .8)):
        n = 11
        g.poly([(x + a * RR.uniform(.7, 1.1) * math.cos(2 * math.pi * i / n), y + b * RR.uniform(.7, 1.1) * math.sin(2 * math.pi * i / n), .009) for i in range(n)], KAL)
    hot("zeme", g)
    g = Obj("Z_naveje")
    for _ in range(130):
        x, y = RR.uniform(-74, 74), RR.uniform(-29, 8)
        if abs(x) < 15 and -20 < y < 7:                        # kde hrají postavy, je uklizeno
            continue
        n, a = 7, RR.uniform(.3, 1.2)
        g.poly([(x + a * RR.uniform(.6, 1.2) * math.cos(2 * math.pi * i / n), y + a * .55 * RR.uniform(.6, 1.2) * math.sin(2 * math.pi * i / n), .013) for i in range(n)], SNIH2)
    hot("zeme", g)


def svetla_drahy():
    """Návěstidla: bílé okraje, jantarový konec, zelený práh, červený konec, modrá pojezdová dráha."""
    g = Obj("Navestidla")
    pata = lambda x, y, m, v=.34: g.cyl((x, y, 0), (x, y, v), .05, .04, VZL, 6).ball((x, y, v + .07), (.10, .10, .11), m, 1)
    for i in range(-17, 18):
        for y in (21.9, 46.1):
            pata(i * 15, y, SVJ if abs(i) > 13 else SVB)
    for sg in (-1, 1):
        for j in range(9):
            pata(sg * 260, 23.4 + 2.65 * j, SVZ if j % 2 else SVC)
        for i in range(1, 7):                                  # přibližovací řada
            for j in range(-2, 3):
                x = sg * (262 + 14 * i)
                g.cyl((x, 34 + j * 1.5, 0), (x, 34 + j * 1.5, 1.1), .05, .05, VCE, 5).ball((x, 34 + j * 1.5, 1.2), (.14, .14, .14), SVB, 1)
    for i in range(-15, 16):
        for y in (8.7, 17.9):
            if y > 10 and any(abs(i * 13 - q) < 6 for q in (-150, 96, 150, -84)):
                continue
            pata(i * 13, y, SVM, .26)
    for x in (-128, -126, -124, -122):                         # PAPI: sestupová světla
        g.box((x, 19.6, .45), (.9, .5, .35), VOR).box((x - .46, 19.6, .47), (.04, .36, .22), SVB if x < -125 else SVC)
    hot("navestidla", g)


def smrk(g, x, y, v, z=0., rr=RR):
    g.cyl((x, y, z - .3), (x, y, z + v * .22), .045 * v, .035 * v, KME, 5)
    a0 = rr.uniform(0, 3)
    for i in range(4):
        z0, r0 = z + v * (.13 + .20 * i), v * (.27 - .055 * i) * rr.uniform(.92, 1.08)
        z1 = z0 + v * .34
        N = 7
        O_ = [g.bm.verts.new((x + r0 * rr.uniform(.85, 1.12) * math.cos(a0 + i + 2 * math.pi * j / N), y + r0 * rr.uniform(.85, 1.12) * math.sin(a0 + i + 2 * math.pi * j / N), z0 + v * .02 * (j % 2))) for j in range(N)]
        S1 = [g.bm.verts.new(q.co.lerp(V((x, y, z1)), .46)) for q in O_]
        t_ = g.bm.verts.new((x, y, z1))
        for j in range(N):
            j2 = (j + 1) % N
            g.bm.faces.new((O_[j], O_[j2], S1[j2], S1[j])).material_index = mix(g, (JEH, JEH2, JEH3)[(i + j) % 3])
            g.bm.faces.new((S1[j], S1[j2], t_)).material_index = mix(g, SNIH if (i + j) % 4 else SNIH2)
        g.bm.faces.new(O_[::-1]).material_index = mix(g, JEH3)


def les():
    g = Obj("Les")
    rr = random.Random(21)
    n = 0
    while n < 250:
        x, y = rr.uniform(-300, 300), rr.uniform(58, 235)
        hust = noise.noise(V((x * .017, y * .02, 7)))
        if hust < -.05 or (y < 74 and abs(x + 40) < 60 and rr.random() < .75) or (-130 < x < -30 and 100 < y < 175):
            continue
        smrk(g, x, y, rr.uniform(5.5, 11.5) * (1 + .25 * hust), max(0, y - 90) * .018, rr)
        n += 1
    for _ in range(60):                                        # stromy za hangáry a po stranách
        x, y = rr.uniform(-120, 120), rr.uniform(-84, -56)
        smrk(g, x, y, rr.uniform(7, 13), 0, rr)
    for _ in range(46):
        x, y = rr.choice((-1, 1)) * rr.uniform(275, 380), rr.uniform(-40, 200)
        if abs(y - 34) > 26:
            smrk(g, x, y, rr.uniform(7, 13), 0, rr)
    hot("les", g)


def vesnice():
    """Zasněžená vesnice s kostelem pod horami, okna svítí."""
    g = Obj("Vesnice")
    rr = random.Random(3)
    for i in range(20):
        x, y = -126 + (i % 7) * 15 + rr.uniform(-4, 4), 108 + (i // 7) * 21 + rr.uniform(-4, 4)
        z = max(0, y - 90) * .018
        w, d, h, a = rr.uniform(6, 9), rr.uniform(5, 7), rr.uniform(3, 4.6), rr.uniform(-24, 24)
        fa, R_ = rr.choice((ZDI, ZDI2, sm("lz_dum1", "#E8B98A"), sm("lz_dum2", "#C97B63"), sm("lz_dum3", "#8FA6BF"))), Rz(a)
        g.box((x, y, z + h / 2), (w, d, h), fa, a)
        P = lambda u, v, s: V((x, y, z)) + R_ @ V((u, v, 0)) + V((0, 0, s))
        for sg in (-1, 1):
            g.poly([P(-w / 2 - .5, sg * (d / 2 + .6), h - .3), P(w / 2 + .5, sg * (d / 2 + .6), h - .3), P(w / 2 + .5, 0, h + d * .55), P(-w / 2 - .5, 0, h + d * .55)], SNIH)
            g.poly([P(sg * w / 2, -d / 2, h), P(sg * w / 2, d / 2, h), P(sg * w / 2, 0, h + d * .48)], fa)
        for u in (-w * .28, 0, w * .28):
            if rr.random() < .8:
                g.box(tuple(P(u, -d / 2 - .03, h * .52)), (.9, .08, 1.2), TEP, a)
        g.box(tuple(P(w * .24, d * .12, h + d * .5)), (.7, .7, 1.5), CIH, a)
    x, y, z = -72, 178, 1.6                                    # kostel
    g.box((x, y, z + 3.2), (8, 15, 6.4), ZDI)
    for sg in (-1, 1):
        g.poly([(x + sg * 4.8, y - 8, z + 6.2), (x + sg * 4.8, y + 8, z + 6.2), (x, y + 8, z + 11), (x, y - 8, z + 11)], SNIH)
    g.poly([(x - 4, y - 7.5, z + 6.4), (x + 4, y - 7.5, z + 6.4), (x, y - 7.5, z + 10.4)], ZDI)
    g.box((x, y - 9, z + 6), (4.6, 4.6, 12), ZDI).cyl((x, y - 9, z + 12), (x, y - 9, z + 20), 3.4, .1, VCE2, 8).ball((x, y - 9, z + 20.4), (.4, .4, .4), VZL, 1).cyl((x, y - 11.36, z + 9.6), (x, y - 11.44, z + 9.6), 1.1, 1.1, TEP2, 14)
    hot("vesnice", g)


def hory():
    """Prstenec hor s vyhlazeným sedlem tam, kde zapadá slunce."""
    g = Obj("Hory")
    RAD_, n = (205, 245, 292, 345, 402, 465, 535, 612, 700, 800, 920), 176
    az = math.atan2(S_K.y, S_K.x)
    P = []
    for j, q in enumerate(RAD_):
        R = []
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (j % 2)) / n
            r_ = q * (1 + .035 * noise.noise(V((i * .9, j * 1.7, 1))))
            x, y = r_ * math.cos(a), 34 + r_ * math.sin(a)
            u = max(0, min(1, (q - 215) / 420))
            d = abs((a - az + math.pi) % (2 * math.pi) - math.pi)
            A = (150 + 105 * noise.noise(V((math.cos(a) * 2.1, math.sin(a) * 2.1, 4)))) * (1 - .62 * math.exp(-(d / .20) ** 2)) * (.45 if math.sin(a) < -.35 else 1)
            hr = noise.ridged_multi_fractal(V((x * .0052, y * .0052, 2.5)), 1.0, 2.1, 5, 1.0, 2.0)
            z = 2 + u ** 1.25 * A * (.18 + .52 * hr) + 9 * u * noise.noise(V((x * .03, y * .03, 0)))
            R.append(g.bm.verts.new((x, y, z if j else -1)))
        P.append(R)
    rr = random.Random(9)
    for j, (A, B) in enumerate(zip(P, P[1:])):
        for i in range(n):
            i2 = (i + 1) % n
            for t_ in (((A[i], A[i2], B[i]), (A[i2], B[i2], B[i])) if j % 2 == 0 else ((A[i], A[i2], B[i2]), (A[i], B[i2], B[i]))):
                f = g.bm.faces.new(t_)
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
                c = f.calc_center_median()
                les_ = 30 + 16 * noise.noise(c * .02)
                m = (LES1, LES2)[rr.random() < .4] if c.z < les_ else rr.choice((SKA, SKA2, SKA3)) if f.normal.z < .60 + .10 * noise.noise(c * .03) and c.z > les_ + 6 else (HSN, HSN2)[rr.random() < .3]
                f.material_index = mix(g, m)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    if sum(f.normal.z for f in g.bm.faces) < 0:
        bmesh.ops.reverse_faces(g.bm, faces=g.bm.faces)
    return hot("hory", g, stin=False)


# ============================================================================ budovy
def oblouk_(x0, sx, y0, r_, h, n=12, d=0.):
    """Body obloukové střechy hangáru v rovině YZ."""
    return [V((x0, y0 - (r_ + d) * math.cos(math.pi * i / n), max(0., (h + d) * math.sin(math.pi * i / n) ** .72))) for i in range(n + 1)]


HAN = dict(x0=-50., x1=-27., y=-2., r=8.2, h=7.6)              # průletový hangár


def hangar_a():
    """Obloukový hangár otevřený na obou koncích, uvnitř dílna."""
    x0, x1, y0, r_, h = (HAN[q] for q in ("x0", "x1", "y", "r", "h"))
    g = Obj("Hangar_A")
    N, m_ = 12, 16
    X = np.linspace(x0, x1, m_ + 1)
    for d, mt, ven in ((.0, (PLE3, PLE3), 0), (.28, (PLE, PLE2), 1)):
        R = [[g.bm.verts.new(q) for q in oblouk_(x, 0, y0, r_, h, N, d + (.10 if ven and i % 2 else 0))] for i, x in enumerate(X)]
        for i, (A, B) in enumerate(zip(R, R[1:])):
            for j in range(N):
                f = (A[j], A[j + 1], B[j + 1], B[j])
                m = SNIH if ven and 3 <= j <= 8 and (i * 5 + j * 3) % 11 else STU if not ven and j in (3, 8) and i % 4 == 1 else mt[i % 2]
                g.bm.faces.new(f if ven else f[::-1]).material_index = mix(g, m)
    for x in (x0, x1):                                         # čelní lem s výstražnými pruhy
        A, B = oblouk_(x, 0, y0, r_, h, 24, -.02), oblouk_(x, 0, y0, r_, h, 24, .62)
        for j in range(24):
            for q in (.16, -.16):
                g.poly([p + V((q, 0, 0)) for p in (A[j], A[j + 1], B[j + 1], B[j])][::1 if q > 0 else -1], (VZL, TMA_)[j % 2])
            g.poly([A[j] + V((.16, 0, 0)), A[j] - V((.16, 0, 0)), A[j + 1] - V((.16, 0, 0)), A[j + 1] + V((.16, 0, 0))], VZL)
            g.poly([B[j] + V((.16, 0, 0)), B[j] - V((.16, 0, 0)), B[j + 1] - V((.16, 0, 0)), B[j + 1] + V((.16, 0, 0))][::-1], SNIH if 5 < j < 18 else VZL)
    for i in range(1, 7):                                      # nosné oblouky a zářivky
        x = x0 + (x1 - x0) * i / 7
        trubka(g, oblouk_(x, 0, y0, r_, h, N, -.16), .075, VCE, 5)
        if i % 2:
            for y in (-3.2, 3.2):
                g.box((x, y0 + y, 6.0), (2.6, .30, .10), SVB).cyl((x, y0 + y, 6.0), (x, y0 + y, 6.9), .02, .02, TMA_, 4)
    ctv(g, x0 - 1, y0 - r_, x1 + 1, y0 + r_, .012, sm("lz_podlaha", "#8C95A8", .28, tex=(1.2, .10, .15)))
    ctv(g, x0, y0 - 3.4, x1, y0 - 3.25, .018, CZL), ctv(g, x0, y0 + 3.25, x1, y0 + 3.4, .018, CZL)
    # dílna podél zdí
    for i, x in enumerate((-47, -43.5, -40)):
        y = y0 - 6.5
        g.box((x, y, .92), (3.0, .9, .10), VDR).box((x, y, .45), (2.8, .75, .8), VMO if i % 2 else VCE)
        for q in range(4):
            g.box((x - 1.0 + .66 * q, y + .39, .45), (.56, .03, .62), PLE3).box((x - 1.0 + .66 * q, y + .42, .62), (.26, .02, .04), TMA_)
        g.box((x, y - .55, 2.0), (3.0, .06, 1.5), VDR2)        # nářaďová stěna
        for q in range(7):
            g.box((x - 1.2 + .4 * q, y - .49, 2.0 + .22 * (q % 3)), (.07, .04, .62), (VCE, OCL, VZL, VTY)[q % 4], ry=(-1) ** q * 8).box((x - 1.2 + .4 * q, y - .47, 2.32 + .22 * (q % 3)), (.20, .04, .10), OCL)
        g.box((x + .8, y, 1.12), (.5, .35, .30), VZL).cyl((x - .6, y, .97), (x - .6, y, 1.30), .14, .14, VTY, 9)
    for x, y, m in ((-34.5, -8.0, VCE), (-33.7, -8.4, VMO), (-34.1, -7.3, VZL), (-30.2, 5.0, VMO), (-29.5, 4.4, VCE)):
        g.cyl((x, y, 0), (x, y, 1.0), .34, .34, m, 12).cyl((x, y, .32), (x, y, .37), .36, .36, OCL, 12).cyl((x, y, .66), (x, y, .71), .36, .36, OCL, 12)
    for i in range(3):                                         # regál s krabicemi
        x = -46.5 + 3.4 * i
        for z in (.15, 1.15, 2.15):
            g.box((x, y0 + 6.8, z), (3.0, .9, .07), OCL)
            for q in range(4):
                if RR.random() < .85:
                    g.box((x - 1.1 + .72 * q, y0 + 6.8, z + .30), (.58, .6, RR.uniform(.35, .55)), RR.choice((VDR, VTY, VOR, ZDI2, VMO)))
        for sx in (-1.5, 1.5):
            for sy in (-.42, .42):
                g.box((x + sx, y0 + 6.8 + sy, 1.35), (.06, .06, 2.7), OCL)
    g.box((-36.2, y0 + 6.6, 1.5), (1.4, .10, 1.0), VBI) and g.box((-36.2, y0 + 6.52, 1.5), (1.2, .04, .8), VTY)
    g.cyl((-31.5, y0 - 6.8, 0), (-31.5, y0 - 6.8, 2.6), .06, .06, VZL, 6).cyl((-32.1, y0 - 6.4, 0), (-32.1, y0 - 6.4, 2.6), .06, .06, VZL, 6)
    for z in (.4, .85, 1.3, 1.75, 2.2):
        g.cyl((-31.5, y0 - 6.8, z), (-32.1, y0 - 6.4, z), .035, .035, VZL, 5)
    hot("hangar_a", g)
    # vývěsní štíty a prapor
    g = Obj("Hangar_A_stit")
    g.box((x1 + .35, y0, 8.75), (.25, 6.4, 1.25), VCE).box((x1 + .36, y0, 8.75), (.27, 6.0, .95), VCE2)
    hot("hangar_a", g, .02)
    pis("hangar_a", "HANGÁR 1", .92, (x1 + .52, y0, 8.74), PISB, (90, 0, 90))


def hangar_b():
    """Velký hangár na jihu čelem k ploše; pootevřená vrata, uvnitř svítí."""
    x0, x1, y0, y1, h = -30., -4., -50., -31., 8.6
    g = Obj("Hangar_B")
    n = 13
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        zv = lambda x: h + 2.6 * (1 - abs((x - (x0 + x1) / 2) / ((x1 - x0) / 2)))
        g.poly([(a, y0, zv(a)), (b, y0, zv(b)), (b, y1 + .6, zv(b)), (a, y1 + .6, zv(a))], SNIH if i % 6 else SNIH2)
        g.poly([(a, y1, 7.2), (b, y1, 7.2), (b, y1, zv(b)), (a, y1, zv(a))], (VTY, VTY2)[i % 2])
        g.poly([(a, y0, 0), (a, y0, zv(a)), (b, y0, zv(b)), (b, y0, 0)], PLE2)
    for x, sg in ((x0, -1), (x1, 1)):
        for i in range(9):
            a, b = y0 + (y1 - y0) * i / 9, y0 + (y1 - y0) * (i + 1) / 9
            for d, m in ((0, (VTY, VTY2)[i % 2]), (-sg * .2, PLE3)):
                q = [(x + d, a, 0), (x + d, b, 0), (x + d, b, h), (x + d, a, h)]
                g.poly(q if (sg > 0) == (d == 0) else q[::-1], m)
    for i, (a, b) in enumerate(((x0, x0 + 4.6), (x0 + 1.6, x0 + 6.2), (x1 - 4.6, x1), (x1 - 6.2, x1 - 1.6))):      # posuvná vrata
        for q in range(5):
            u, w = a + (b - a) * q / 5, a + (b - a) * (q + 1) / 5
            g.box(((u + w) / 2, y1 + .12 + .22 * (i % 2), 3.6), (w - u, .14 + .05 * (q % 2), 7.2), PLE3 if q % 2 else PLE)
        g.box(((a + b) / 2, y1 + .24 + .22 * (i % 2), .5), (b - a, .06, .8), VZL).box(((a + b) / 2, y1 + .24 + .22 * (i % 2), 5.2), (b - a - .8, .06, 1.0), SKT)
    ctv(g, x0, y0, x1, y1 + 1, .014, sm("lz_podlaha", "#8C95A8", .28))
    for x in (-23, -17, -11):
        for y in (-46, -38):
            g.box((x, y, 7.6), (2.8, .4, .10), SVB)
    for i in range(9):
        g.box((-27.5 + RR.uniform(0, 3), -48 + 1.7 * i, .5), (1.1, 1.1, 1.0), RR.choice((VDR, VDR2, VOR, VMO)), RR.uniform(-12, 12))
    g.box((-6.6, -44, 1.4), (2.0, 5, 2.8), VCE), g.box((-6.6, -44, 2.2), (2.05, 4.6, .10), OCL)
    hot("hangar_b", g)
    pis("hangar_b", "MŇAU AIR", 1.75, ((x0 + x1) / 2 + 1.1, y1 + .10, 8.75), PISB, (90, 0, 180))
    g = Obj("Hangar_B_tl")
    tlapka(g, ((x0 + x1) / 2 + 7.6, y1 + .12, 8.75), (-1, 0, 0), (0, 0, 1), 1.05, VTY2, VBI)
    hot("hangar_b", g)


def terminal():
    x0, x1, y0, y1 = 6., 52., -50., -34.
    g = Obj("Terminal")
    g.box(((x0 + x1) / 2, (y0 + y1) / 2, 4.2), (x1 - x0, y1 - y0, 8.4), ZDI).box(((x0 + x1) / 2, (y0 + y1) / 2 + .6, 8.75), (x1 - x0 + 2.4, y1 - y0 + 3, .7), VOR).box(((x0 + x1) / 2, (y0 + y1) / 2 + .6, 9.2), (x1 - x0 + 2.2, y1 - y0 + 2.8, .28), SNIH)
    n = 14
    for i in range(n):                                         # prosklené průčelí s postavičkami cestujících
        a, b = x0 + 1 + (x1 - x0 - 2) * i / n, x0 + 1 + (x1 - x0 - 2) * (i + 1) / n
        for z0, z1, m in ((.5, 3.5, TEP if i % 3 else TEP2), (4.3, 7.6, TEP2 if i % 4 else TEP)):
            g.poly([(b - .12, y1 + .04, z0), (a + .12, y1 + .04, z0), (a + .12, y1 + .04, z1), (b - .12, y1 + .04, z1)], m)
            if RR.random() < .62:
                x, h_ = RR.uniform(a + .6, b - .6), RR.uniform(1.25, 1.75)
                g.box((x, y1 + .07, z0 + h_ * .42), (.44, .02, h_ * .84), PLT).ball((x, y1 + .07, z0 + h_ * .95), (.17, .02, .19), PLT, 1)
        g.box((a, y1 + .10, 4.0), (.16, .22, 7.4), PLT)
    g.box(((x0 + x1) / 2, y1 + .12, 3.9), (x1 - x0 - 1.6, .24, .55), VTY)
    # hodiny a věžička
    g.box((x0 + 4, y1 - 2, 10.6), (3.2, 3.2, 3.6), ZDI).box((x0 + 4, y1 - 2, 12.5), (3.8, 3.8, .35), VTY).box((x0 + 4, y1 - 2, 12.76), (3.6, 3.6, .2), SNIH)
    g.cyl((x0 + 4, y1 - .40, 10.8), (x0 + 4, y1 - .30, 10.8), 1.15, 1.15, TEP2, 18).box((x0 + 4, y1 - .24, 11.2), (.10, .04, .85), PIS).box((x0 + 3.72, y1 - .24, 10.8), (.62, .04, .12), PIS)
    for i in range(3):                                         # přístřešek a dveře k ploše
        g.box((x0 + 12 + 12 * i, y1 + 1.4, 3.75), (4.4, 2.8, .18), VOR).box((x0 + 12 + 12 * i, y1 + 1.4, 3.9), (4.2, 2.6, .14), SNIH)
        for sg in (-1, 1):
            g.cyl((x0 + 12 + 12 * i + sg * 2, y1 + 2.6, 0), (x0 + 12 + 12 * i + sg * 2, y1 + 2.6, 3.7), .07, .07, PLT, 6)
    hot("terminal", g)
    g = Obj("Terminal_deska").box(((x0 + x1) / 2 + 2, y1 + 1.35, 10.7), (24.5, .16, 2.5), VTY2)
    for q in (-10, -3.4, 3.4, 10):
        g.box(((x0 + x1) / 2 + 2 + q, y1 + 1.2, 9.6), (.14, .14, 1.4), PLT)
    hot("terminal", g)
    pis("terminal", "LETIŠTĚ MŇAUKOV", 2.0, ((x0 + x1) / 2 + 2, y1 + 1.6, 10.7), PISB, (90, 0, 180), .10)


VEZ = V((36., 1.6, 13.2))                                      # podlaha kabiny věže


def vez():
    g = Obj("Vez")
    x, y, z = VEZ
    n = 8
    R = lambda r_, z_, a0=.5: [V((x + r_ * math.cos(2 * math.pi * (i + a0) / n), y + r_ * math.sin(2 * math.pi * (i + a0) / n), z_)) for i in range(n)]
    def plaste(A, B, m, vn=None):
        for i in range(n):
            q = [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]]
            g.poly(q if not vn else q[::-1], m[i % len(m)] if isinstance(m, (list, tuple)) else m)
    plaste(R(2.5, 0), R(2.1, 4), (ZDI, ZDI2)), plaste(R(2.1, 4), R(1.8, 10.6), (ZDI, ZDI2)), plaste(R(1.84, 8.4), R(1.80, 9.3), VCE), plaste(R(1.95, 6.2), R(1.90, 7.1), VCE)
    plaste(R(1.8, 10.6), R(3.5, 12.6), VTY2), plaste(R(3.5, 12.6), R(3.7, 13.1), VTY), g.poly(R(3.6, 13.19), PLT)
    # ochoz se zábradlím
    plaste(R(4.35, 12.95), R(4.35, 13.12), VOR), g.poly(R(4.35, 13.12), PLE3), g.poly(R(4.35, 12.95)[::-1], PLT)
    for zz, r0 in ((13.75, .035), (14.15, .045)):
        P = R(4.25, zz)
        trubka(g, P + [P[0]], r0, VZL, 5)
    for p in R(4.25, 13.1):
        g.cyl(p, p + V((0, 0, 1.05)), .04, .04, VZL, 5)
    # parapet, sloupky, střecha
    A, B, C, D = R(3.35, 13.1), R(3.42, 14.05), R(3.78, 16.55), R(3.12, 13.1)
    plaste(A, B, VBI), plaste(R(3.22, 13.1), R(3.29, 14.05), PLE3, 1), plaste(R(3.29, 14.05), B, VDR)
    for a, b in zip(B, C):
        g.cyl(a, b, .055, .055, VTY2, 6)
    plaste(R(4.25, 16.5), R(4.25, 16.85), VCE), plaste(R(4.25, 16.85), R(2.2, 17.55), (SNIH, SNIH2)), g.poly(R(2.2, 17.55), SNIH), g.poly(R(4.25, 16.5)[::-1], VBI)
    g.cyl((x, y, 17.5), (x, y, 21.0), .07, .04, VBI, 6).ball((x, y, 21.1), (.17, .17, .20), SVC, 1).cyl((x + 1.1, y + .6, 17.4), (x + 1.1, y + .6, 19.6), .03, .02, OCL, 5).cyl((x - 1.2, y + .3, 17.4), (x - 1.2, y + .3, 19.0), .03, .02, OCL, 5)
    g.box((x, y - 2.45, 1.15), (1.3, .2, 2.3), VTY).box((x, y - 2.52, 1.5), (.7, .16, .8), TEP2)
    for i in range(5):
        g.box((x, y - 2.14 + .05 * i, 3.6 + 1.55 * i), (.55, .30, .8), TEP2)
    hot("vez", g)
    sk = ciste_sklo("lz_vez_sklo", "#CFE6FF", .10)
    g = Obj("Vez_skla")
    for i in range(n):
        g.poly([B[i], B[(i + 1) % n], C[(i + 1) % n], C[i]], sk)
    hot("vez", g, stin=False)
    # vnitřek: pult s obrazovkami, radar, mikrofon, židle
    g = Obj("Vez_pult")
    for i in range(1, 7):                                      # pult podél severních oken
        a = math.pi * i / 7
        c, b_ = V((x + 2.62 * math.cos(a), y + 2.62 * math.sin(a), 0)), 90 + math.degrees(a)
        g.box(c + V((0, 0, 13.98)), (1.16, .72, .07), VDR, b_).box(c + V((0, 0, 13.6)), (1.10, .60, .72), VTY2, b_)
        d = V((math.cos(a), math.sin(a), 0))
        if i in (2, 5):
            g.box(c + d * .16 + V((0, 0, 14.24)), (.66, .05, .42), TMA_, b_).box(c + d * .13 + V((0, 0, 14.24)), (.60, .02, .36), STU, b_)
        for q in range(5):
            g.box(c - d * .20 + V((-math.sin(a), math.cos(a), 0)) * (-.36 + .18 * q) + V((0, 0, 14.03)), (.09, .09, .03), (VCE, VZL, VTY, VBI, VOR)[(q + i) % 5], b_)
    hot("vez", g, .006)
    ctv(g := Obj("Vez_podlaha"), x - 2.4, y - 2.4, x + 2.4, y + 2.4, 13.205, VDR2)
    g.box((x, y - 2.9, 14.6), (1.4, .10, 1.6), VDR2).box((x, y - 2.84, 14.6), (1.2, .04, 1.4), VBI)      # nástěnka
    for i, (dx, dz, m) in enumerate(((-.35, .35, VZL), (.05, .40, VCE), (.40, .25, VTY), (-.25, -.20, VOR), (.25, -.25, VMO))):
        g.box((x + dx, y - 2.81, 14.6 + dz), (.28, .02, .34), m, ry=6 * (-1) ** i)
    hot("vez", g)


HELI = V((17., -15., 0))


def heliport():
    g = Obj("Heliport")
    x, y = HELI.x, HELI.y
    kr = lambda r_, z, m, N=26: g.poly([(x + r_ * math.cos(2 * math.pi * i / N), y + r_ * math.sin(2 * math.pi * i / N), z) for i in range(N)], m)
    g.cyl((x, y, 0), (x, y, .10), 6.4, 6.3, BET2, 26)
    kr(5.9, .104, CZL), kr(5.5, .108, ASF2), kr(3.7, .112, CARA), kr(3.35, .116, ASF2)
    for q in (-1, 1):
        ctv(g, x + q * 1.15 - .28, y - 1.9, x + q * 1.15 + .28, y + 1.9, .121, CARA)
    ctv(g, x - 1.15, y - .28, x + 1.15, y + .28, .122, CARA)
    for i in range(12):
        a = 2 * math.pi * i / 12
        g.cyl((x + 6.1 * math.cos(a), y + 6.1 * math.sin(a), .1), (x + 6.1 * math.cos(a), y + 6.1 * math.sin(a), .20), .10, .08, TMA_, 7).ball((x + 6.1 * math.cos(a), y + 6.1 * math.sin(a), .23), (.08, .08, .06), SVZ, 1)
    hot("heliport", g)


def drobnosti():
    """Technika a vybavení plochy: cisterna, tahač s vozíky, schody, osvětlovací stožáry, kužely, plot, radar, sněhulák v letecké kukle."""
    g = Obj("Technika")
    kola = lambda x, y, r_=.42, w=.3, os="y": g.cyl((x, y - w / 2, r_), (x, y + w / 2, r_), r_, r_, VGU, 12).cyl((x, y - w / 2 - .02, r_), (x, y + w / 2 + .02, r_), r_ * .5, r_ * .5, PLE3, 8)
    # cisterna
    X, Y = -20., -22.
    g.box((X, Y, .85), (6.6, 1.7, .22), TMA_).cyl((X + 1.0, Y, 1.95), (X - 3.1, Y, 1.95), .98, .98, VBI, 14).cyl((X - .6, Y, 1.95), (X - 1.4, Y, 1.95), 1.0, 1.0, VOR, 14).box((X + 2.35, Y, 1.65), (1.6, 1.8, 1.7), VOR).box((X + 2.55, Y, 2.05), (1.24, 1.84, .62), SKT).box((X + 3.2, Y, .95), (.12, 1.7, .4), TMA_).box((X + 2.35, Y, 2.62), (.7, .35, .16), SVJ)
    for dx in (-2.3, -1.4, 2.3):
        for sy in (-.8, .8):
            kola(X + dx, Y + sy)
    # tahač se zavazadly
    X, Y = 8., -26.5
    g.box((X, Y, .62), (2.2, 1.2, .5), VZL).box((X - .5, Y, 1.05), (.9, 1.1, .5), VZL).box((X - .15, Y, 1.75), (1.2, 1.15, .07), VZL)
    for sx in (-.65, .40):
        for sy in (-.5, .5):
            g.cyl((X + sx, Y + sy, .9), (X + sx, Y + sy, 1.75), .03, .03, TMA_, 5)
    for sx in (-.75, .75):
        for sy in (-.55, .55):
            kola(X + sx, Y + sy, .28, .18)
    rr = random.Random(2)
    for q in range(2):
        x = X - 2.7 - 2.6 * q
        g.box((x, Y, .42), (2.1, 1.3, .10), PLE2).cyl((x + 1.0, Y, .38), (x + 1.6, Y, .42), .03, .03, TMA_, 5)
        for sx in (-.7, .7):
            for sy in (-.55, .55):
                kola(x + sx, Y + sy, .20, .14)
        for i in range(9):
            a, b, c = rr.uniform(.42, .62), rr.uniform(.22, .30), rr.uniform(.34, .48)
            g.box((x - .66 + .62 * (i % 3), Y - .36 + .36 * ((i // 3) % 2) + .1, .72 + .38 * (i // 6)), (a, b, c), rr.choice((VCE, VTY, VMO, VOR, VDR2, VCE2, VZL)), rr.uniform(-8, 8))
    # schody k letadlu
    X, Y = 44., -20.
    for i in range(9):
        g.box((X + .42 * i, Y, .25 + .32 * i), (.42, 1.5, .10), PLE3)
    for sy in (-.78, .78):
        trubka(g, [(X, Y + sy, 1.2), (X + 3.4, Y + sy, 3.8), (X + 4.6, Y + sy, 3.8)], .035, VTY, 5)
        g.poly([(X - .1, Y + sy, .1), (X + 3.7, Y + sy, 2.95), (X + 3.7, Y + sy, 2.55), (X + .4, Y + sy, .1)], VTY), g.cyl((X + 3.5, Y + sy, .3), (X + 3.5, Y + sy, 2.8), .06, .06, PLT, 5)
    g.box((X + 4.1, Y, 2.82), (1.1, 1.5, .10), PLE3)
    # stožáry s reflektory
    for x, y in ((-24.5, 7.4), (24.5, 7.4), (-3, -29.5), (56, -6), (-56, -18)):
        g.cyl((x, y, 0), (x, y, 11), .16, .10, PLE2, 7).box((x, y, .25), (.8, .8, .5), BET3).box((x, y, 11.1), (2.6, .2, .2), PLT)
        for q in (-1, -.33, .33, 1):
            sg = 1 if y < 0 else -1
            g.box((x + q * 1.1, y + sg * .22, 11.05), (.5, .24, .42), PLT, rx=sg * 28).box((x + q * 1.1, y + sg * .36, 10.98), (.42, .03, .34), SVB, rx=sg * 28)
    # kužely, zábrany, bedny, pytel zrní pro holuby
    for x, y in ((-9.5, 6.9), (-7.0, 7.4), (11.5, 6.8), (13.5, 7.3), (-20.5, -5.5), (23.5, -5), (21, 3.0), (-22, 2.5)):
        g.box((x, y, .025), (.36, .36, .05), VOR).cyl((x, y, .05), (x, y, .60), .14, .03, VOR, 9).cyl((x, y, .26), (x, y, .39), .105, .076, VBI, 9)
    for x, y, a, m in ((-23, -8, 10, VDR), (-23.9, -8.4, -14, VDR2), (-23.4, -8.2, 4, VDR), (26.5, -3.5, 20, VDR), (27.6, -3.2, -8, VMO)):
        z = 1.35 if (x, a) == (-23.4, 4) else .45
        g.box((x, y, z), (.95, .95, .9), m, a).box((x, y, z), (.99, .99, .12), VDR2, a)
    # plot v poli, radar, meteobudka
    for i in range(-40, 40):
        x = i * 5
        g.cyl((x, 60, -.2), (x, 60, 1.9), .05, .05, PLE2, 5)
    for z in (.7, 1.25, 1.8):
        g.box((0, 60, z), (400, .04, .04), PLE2)
    g.cyl((70, 57, 0), (70, 57, 6.5), .9, .55, VBI, 8).cyl((70, 57, 2.4), (70, 57, 3.6), .86, .76, VCE, 8).cyl((70, 57, 6.5), (70, 57, 7.3), .3, .3, PLT, 8)
    g.box((-34, 52, 1.3), (.9, .9, 1.0), VBI).box((-34, 52, 1.9), (1.2, 1.2, .16), SNIH)
    for sx in (-.35, .35):
        for sy in (-.35, .35):
            g.cyl((-34 + sx, 52 + sy, 0), (-34 + sx, 52 + sy, .9), .04, .04, VBI, 5)
    hot("drobnosti", g)
    # sněhulák v letecké kukle
    g = Obj("Snehulak")
    X, Y = -11.2, 6.2
    g.ball((X, Y, .34), (.42, .42, .38), SNIH, 2).ball((X, Y, .90), (.31, .31, .29), SNIH, 2).ball((X, Y, 1.32), (.21, .21, .20), SNIH, 2)
    g.cyl((X, Y - .19, 1.32), (X + .02, Y - .42, 1.29), .035, .006, VOR, 6)
    for sg in (-1, 1):
        g.ball((X + sg * .075, Y - .185, 1.385), (.024, .02, .024), TMA_, 1).cyl((X + sg * .28, Y, .98), (X + sg * .62, Y - .10, 1.22 if sg > 0 else .80), .018, .012, KME, 5).ball((X + sg * .205, Y, 1.32), (.03, .07, .09), VDR2, 1)
        for a in range(10):
            w0, w1 = 2 * math.pi * a / 10, 2 * math.pi * (a + 1) / 10
            c = V((X + sg * .075, Y - .165, 1.475))
            g.cyl(c + V((.055 * math.cos(w0), -.02, .055 * math.sin(w0))), c + V((.055 * math.cos(w1), -.02, .055 * math.sin(w1))), .013, .013, VZL, 5)
    rot(g, [(.215, 1.40), (.205, 1.48), (.150, 1.545), (.0, 1.57)], VDR2, 12, (X, Y, 0))
    for z in (.78, .90, 1.02):
        g.ball((X, Y - .30, z), (.028, .02, .028), TMA_, 1)
    trubka(g, [(X + .24 * math.cos(w), Y + .24 * math.sin(w), 1.12) for w in np.linspace(0, 2 * math.pi, 11)], .05, VCE, 6)
    g.box((X + .12, Y - .27, .95), (.10, .04, .32), VCE, ry=8)
    hot("snehulak", g)


# ============================================================================ věci, které se hýbou
RUKAV_X = V((-16.5, 7.3, 0))


class Zive:
    """Větrný rukáv, radar, obrazovka radaru, majáky."""
    def __init__(self):
        g = Obj("Rukav_stozar").cyl((*RUKAV_X[:2], 0), (*RUKAV_X[:2], 5.2), .07, .05, VBI, 7).box((*RUKAV_X[:2], .15), (.6, .6, .3), BET3)
        for z in (1.0, 2.2, 3.4):
            g.cyl((*RUKAV_X[:2], z), (*RUKAV_X[:2], z + .6), .075, .07, VCE, 7)
        hot("drobnosti", g)
        self.r = []
        for i in range(6):
            r0, r1 = .36 - .035 * i, .36 - .035 * (i + 1)
            q = Obj(f"Rukav{i}").cyl((0, 0, 0), (.44, 0, 0), r0, r1, (VOR, VBI)[i % 2], 9).done()
            self.r.append(zapec(obrys(q, .010)))
        g = Obj("Radar_misa").box((0, 0, .45), (4.6, .16, 1.3), VOR)
        for i in range(8):
            g.box((-2.0 + .57 * i, -.10, .45), (.06, .06, 1.3), VBI)
        g.box((0, -.10, .1), (4.4, .06, .06), VBI).box((0, -.10, .8), (4.4, .06, .06), VBI).cyl((0, 0, -.3), (0, 0, .2), .16, .16, PLT, 8).cyl((0, 0, .2), (0, -1.0, .35), .05, .05, PLT, 5).box((0, -1.0, .38), (.5, .2, .2), PLT)
        self.radar = hot("drobnosti", g)
        # radarová obrazovka na pultu věže
        g = Obj("Radar_obraz")
        c = T(VEZ.x, VEZ.y + 2.45, 14.02) @ R4(0, -62)
        g.cyl((0, 0, 0), (0, 0, .05), .46, .44, TMA_, 22)
        zel, zel2 = sm("lz_radar", "#0F5B4A", em=.7, mlh=False), sm("lz_radar2", "#5CF2B4", em=2.2, mlh=False)
        N = 22
        g.poly([(.40 * math.cos(2 * math.pi * i / N), .40 * math.sin(2 * math.pi * i / N), .053) for i in range(N)], zel)
        for r_ in (.14, .27, .395):
            for i in range(N):
                a, b = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
                g.poly([(r_ * math.cos(a), r_ * math.sin(a), .055), (r_ * math.cos(b), r_ * math.sin(b), .055), ((r_ - .008) * math.cos(b), (r_ - .008) * math.sin(b), .055), ((r_ - .008) * math.cos(a), (r_ - .008) * math.sin(a), .055)], zel2)
        g.box((0, 0, .055), (.80, .006, .002), zel2).box((0, 0, .055), (.006, .80, .002), zel2)
        o = hot("vez", g)
        o.matrix_world = self.c = c
        g = Obj("Radar_rucicka")
        for i in range(7):
            a, b = rad(-6 * i), rad(-6 * (i + 1))
            g.poly([(0, 0, .058), (.395 * math.cos(b), .395 * math.sin(b), .058), (.395 * math.cos(a), .395 * math.sin(a), .058)], sm(f"lz_radar_r{i}", "#5CF2B4", em=1.8 * (1 - i / 7) ** 1.6 + .1, mlh=False))
        self.ruc = hot("vez", g)
        self.bod = hot("vez", Obj("Radar_bod").ball((0, 0, .062), (.028, .028, .008), sm("lz_radar_b", "#FF5A3C", em=5, mlh=False), 1))
        self.maj = [SVC]

    def set(self, t, vitr=1., bod=(.1, .2)):
        M = T(RUKAV_X.x, RUKAV_X.y, 5.05) @ R4(18 + 7 * math.sin(t * 1.1))
        pad = 34 * (1 - vitr) + 5
        for i, o in enumerate(self.r):
            a = pad * .55 + (4 + 3 * i) * math.sin(t * 7.5 - i * 1.05) * (.6 + .4 * vitr)
            M = M @ (Matrix.Translation((.44, 0, 0)) if i else T(.10, 0, 0)) @ Matrix.Rotation(rad(a if i else pad * .4), 4, "Y") @ Matrix.Rotation(rad(3.5 * math.sin(t * 6 - i)), 4, "Z")
            o.matrix_world = M
        self.radar.matrix_world = T(70, 57, 7.4) @ R4(t * 95)
        self.ruc.matrix_world = self.c @ R4(-t * 150)
        self.bod.matrix_world = self.c @ T(*bod, 0)
        self.bod.hide_render = (t * 1.6) % 1 > .62


# ============================================================================ 5 Lighting: obloha, slunce, mraky
def obloha():
    W = bpy.data.worlds.new("Obloha")
    sc.world = W
    W.use_nodes = True
    nt = W.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t))
    L_ = nt.links.new
    tc, sx, r1, r2, dh, mh, m1 = N("TexCoord"), N("SeparateXYZ"), N("ValToRGB"), N("ValToRGB"), N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHSTEP"), N("Mix", data_type="RGBA")
    ds, ms_, m2, lp, bg2, mx = N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHERSTEP"), N("Mix", data_type="RGBA"), N("LightPath"), N("Background"), N("MixShader")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    L_(tc.outputs["Generated"], sx.inputs[0]), L_(sx.outputs["Z"], r1.inputs[0]), L_(sx.outputs["Z"], r2.inputs[0])
    for q in (r1, r2):
        e = q.color_ramp.elements
        while len(e) < 6:
            e.new(.5)
        for i, p in enumerate((0., .045, .13, .26, .46, .85)):
            e[i].position = p
    L_(tc.outputs["Generated"], dh.inputs[0]), L_(dh.outputs["Value"], mh.inputs[0]), L_(mh.outputs[0], m1.inputs[0]), L_(r2.outputs[0], m1.inputs[6]), L_(r1.outputs[0], m1.inputs[7])
    dh.inputs[1].default_value = S_h
    mh.inputs[1].default_value, mh.inputs[2].default_value = -.35, .85
    L_(tc.outputs["Generated"], ds.inputs[0]), L_(ds.outputs["Value"], ms_.inputs[0]), L_(ms_.outputs[0], m2.inputs[0]), L_(m1.outputs[2], m2.inputs[6]), L_(m2.outputs[2], bg.inputs[0])
    ds.inputs[1].default_value = S_K
    ms_.inputs[1].default_value, ms_.inputs[2].default_value, ms_.inputs[4].default_value = .86, 1., .85
    L_(lp.outputs["Is Camera Ray"], mx.inputs[0]), L_(bg2.outputs[0], mx.inputs[1]), L_(bg.outputs[0], mx.inputs[2]), L_(mx.outputs[0], out.inputs[0])
    sl = lampa("Slunce", "SUN", (0, 0, 0), -S, 3.0, "#FFB061", angle=.035)
    al = lampa("Zar_hor", "SUN", (0, 0, 0), (.62, .72, -.30), 2.6, "#FF8E5A", angle=.05)      # alpské žhnutí: svítí jen na hory
    c_ = bpy.data.collections.new("Jen_hory")
    for o in SVET["hory"]:
        c_.objects.link(o)
    al.light_linking.receiver_collection = c_
    k_ = Obj("Kotouc").cyl(S_K * 1500, S_K * 1502, 66, 66, sm("lz_kotouc", "#FFE9A8", em=1.3, mlh=False), 28).done()
    for a in ("diffuse", "glossy", "shadow"):
        setattr(k_, "visible_" + a, False)
    k_.data.materials[0].cycles.emission_sampling = "NONE"
    return dict(bg=bg, fil=bg2, r=(r1, r2), zar=m2, slunce=sl, alpy=al, kotouc=k_, W=W)


def mrak_mat():
    """Mrak: barva podle toho, jestli se ploška dívá ke slunci (teplá) nebo od něj (studená)."""
    m = bpy.data.materials.new("lz_mrak")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em, ge, dt, mr, cr, tr, mx, cd = (nt.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "NewGeometry", "VectorMath", "MapRange", "ValToRGB", "BsdfTransparent", "MixShader", "CameraData"))
    dt.operation = "DOT_PRODUCT"
    dt.inputs[1].default_value = (S * .85 + V((0, 0, .45))).normalized()
    nt.links.new(ge.outputs["Normal"], dt.inputs[0]), nt.links.new(dt.outputs["Value"], mr.inputs[0]), nt.links.new(mr.outputs[0], cr.inputs[0]), nt.links.new(cr.outputs[0], em.inputs[0]), nt.links.new(em.outputs[0], out.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = -.9, .95
    cr.color_ramp.elements.new(.5)
    return m, cr, em


MRAK, MRAK_R, MRAK_E = mrak_mat()


def chuch(g, c, R_, n, rr, pl=.36, sub=2):
    """Chuchvalec mraku z několika zploštělých hranatých koulí."""
    for i in range(n):
        u = (i + .5) / n - .5
        v = math.cos(u * math.pi) ** .6
        q = V(c) + V((u * 2 * R_ * 1.05, rr.uniform(-.25, .25) * R_, rr.uniform(-.05, .30) * R_ * pl * v))
        a = R_ * rr.uniform(.34, .62) * (.45 + .75 * v)
        n0 = len(g.bm.verts)
        g.ball(q, (a, a * .8, a * pl * rr.uniform(.85, 1.25)), MRAK, sub)
        g.bm.verts.ensure_lookup_table()
        for w in g.bm.verts[n0:]:
            d = noise.noise(w.co * (2.6 / R_))
            w.co += (w.co - q) * .22 * d
            if w.co.z < q.z - a * pl * .35:                    # rovná spodní hrana
                w.co.z = q.z - a * pl * .35 + (w.co.z - q.z + a * pl * .35) * .3


def mraky():
    g = Obj("Mraky")
    rr = random.Random(17)
    for i in range(34):                                        # pásy nad obzorem kolem dokola
        a, r_ = rr.uniform(0, 2 * math.pi), rr.uniform(1050, 1350)
        el = rr.choice((.16, .22, .27, .34, .42, .55)) + rr.uniform(-.02, .02)
        c = V((math.cos(a) * r_, 34 + math.sin(a) * r_, r_ * el))
        R_ = rr.uniform(80, 190) * (1.25 if el < .3 else .9)
        k_ = Obj("x")
        chuch(k_, (0, 0, 0), R_, rr.randint(5, 9), rr, rr.uniform(.16, .26), 2)
        k_.bm.transform(T(c) @ R4(math.degrees(a) + 90 + rr.uniform(-8, 8)))
        me = bpy.data.meshes.new("t")
        k_.bm.to_mesh(me), k_.bm.free()
        g.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    mix(g, MRAK)
    o = hot("mraky", g, stin=False)
    o.visible_diffuse = False
    return o


def nalada(d, NEBE):
    """Barvy dne podle dílu (paleta) – obloha, slunce, výplň, mlha, mraky."""
    n = NALADA[d]
    for q, b in zip(NEBE["r"], (n["strana"], n["proti"])):
        bb = list(b)[::-1]
        for e, c in zip(q.color_ramp.elements, [bb[0], bb[0], bb[1], bb[2], bb[3], bb[4]]):
            e.color = srgb(c)
    NEBE["bg"].inputs[1].default_value = n["jas"]
    NEBE["zar"].inputs[7].default_value = srgb({1: "#FFE7A6", 2: "#FFF3E2", 3: "#F6A96E"}[d])
    NEBE["fil"].inputs[0].default_value, NEBE["fil"].inputs[1].default_value = srgb(n["fil"][0]), n["fil"][1]
    NEBE["slunce"].data.color, NEBE["slunce"].data.energy = srgb(n["slunce"][0])[:3], n["slunce"][1]
    NEBE["alpy"].data.color, NEBE["alpy"].data.energy = srgb(n["alpy"][0])[:3], n["alpy"][1]
    NEBE["kotouc"].hide_render = d == 3
    N = MLHA.nodes
    N["dosah"].inputs[1].default_value = n["dosah"]
    N["barva"].inputs[6].default_value, N["barva"].inputs[7].default_value = srgb(n["opar"][0]), srgb(n["opar"][1])
    N["svit"].inputs[1].default_value = .95
    for e, c in zip(MRAK_R.color_ramp.elements, n["mraky"]):
        e.color = srgb(c)
    MRAK_E.inputs[1].default_value = 1.0


# ============================================================================ 7 Snowfall
class Snih:
    """Vločky kolem kamery ukotvené ve světě; při rychlém letu se protáhnou do čárek podle relativní rychlosti."""
    T_ = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)

    def __init__(self, n=1500):
        self.n = n
        rr = np.random.default_rng(6)
        self.B = rr.random((n, 6))
        pl_ = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
        self.me = bpy.data.meshes.new("Snih")
        self.me.from_pydata([(0, 0, 0)] * (6 * n), [], [[i + 6 * a for i in q] for a in range(n) for q in pl_])
        m = mat("lz_vlocka", "#FFFFFF", .8, .55)
        m.cycles.emission_sampling = "NONE"
        self.me.materials.append(m)
        self.o = bpy.data.objects.new("Snih", self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False

    def set(self, t, kde, smer, hust=1., vitr=(.9, .1), pad=1.0, D=26., rych=(0, 0, 0), vel=1., bez=None, blizko=1.1):
        """kde, smer = kamera; rych = rychlost kamery (m/s) kvůli protažení; bez(P) = maska míst, kde nesněží (kabina, hangár)."""
        B, c = self.B, np.array(V(kde) + V(smer).normalized() * D * .42)
        x = (B[:, 0] * D + vitr[0] * t + .30 * np.sin(t * .9 + B[:, 3] * 40) - c[0]) % D - D / 2 + c[0]
        y = (B[:, 1] * D + vitr[1] * t + .30 * np.sin(t * .8 + B[:, 4] * 40) - c[1]) % D - D / 2 + c[1]
        z = (B[:, 2] * D - pad * t * (.8 + .5 * B[:, 5]) - c[2]) % D - D / 2 + c[2]
        P = np.stack([x, y, z], 1)
        r_ = (.012 + .016 * B[:, 5]) * vel
        r_[B[:, 3] * 1. > hust] = 0
        d = np.linalg.norm(P - np.array(V(kde)), axis=1)
        r_[(d < blizko) | (P[:, 2] < .02)] = 0
        if bez is not None:
            r_[bez(P)] = 0
        v = np.array([vitr[0], vitr[1], -pad]) - np.array(rych, float)
        s_ = np.linalg.norm(v)
        L = max(0, s_ * .45 / FPS - .03) / 2
        w = v / max(s_, 1e-6)
        q = self.T_ @ w
        Vt = P[:, None] + self.T_[None] * r_[:, None, None] + (np.sign(q) * L)[None, :, None] * w[None, None] * (r_ > 0)[:, None, None]
        self.me.vertices.foreach_set("co", Vt.ravel())
        self.me.update()


def zare(prah=1.7, sila=.8, vel=.55):
    """08 Post-processing: záře světel, mírně teplejší světla a studenější stíny."""
    g = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, go = (g.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for n, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", prah), ("Strength", sila), ("Size", vel), ("Saturation", 1.0)):
        next(i for i in gl.inputs if i.name == n).default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs[0]), g.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group, sc.render.use_compositing, sc.render.compositor_device = g, True, "CPU"
    return gl


kam.data.clip_end = 4000
zeme(), svetla_drahy(), les(), vesnice(), hory(), hangar_a(), hangar_b(), terminal(), vez(), heliport(), drobnosti()
ZIV = Zive()
NEBE = obloha()
mraky()
for m_ in list(bpy.data.materials):                            # stroje dostanou mlhu také (letí daleko)
    if m_.name.startswith(("lt_", "vr_", "hol_")) and m_.use_nodes:
        mlz(m_)
sc.cycles.use_light_tree = False                                # skoro dvakrát rychlejší snímek, obraz stejný (změřeno)
SNIH_V = Snih() if KROK >= 7 else None
if KROK >= 8:
    zare()
