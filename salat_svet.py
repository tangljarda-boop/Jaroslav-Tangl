"""
Svět pro „Bramborový salát“: noční kuchyň s lednicí (co="K") a zasněžená vesnice s kostelem (co="V"), herci ve všech převlecích a rekvizity.
Postavy v klidu koukají k −Y. Lednice stojí u zadní stěny a otevírá se k −Y; proti ní jsou dveře do chodby.
Předlohy: retro lednice, kostel, lucerna, mísa a lžíce ze sbírky Objaverse (jen tvary a poměry, vše vymodelované znovu).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "salat_out"))
from taxi_ulice import *          # noqa: E402,F403 – domy, smrky, lucerny, kužel světla a s nimi jadro3d
from taxi_ulice import BAREV, SN, Roj, dum, lucerna, paprsky, smrk      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TX = HERE + "/salat_textury/"
random.seed(24)
rn = np.random.default_rng(24)
O = bpy.data.objects

# ============================================================================ herci: každý převlek je samostatná postava se stejnou kostrou
for n_ in ("Jaramod", "Jarpos_pyzamo", "Jarpos_zlodej", "Marmodl_kabat", "Marmodl_zupan", "Arnymod", "Arny_santa", "Arny_salat"):
    nacti(n_)
JK, JP, JZ, MK, MZ, A = Muz("Jaramod"), Muz("Jarpos_pyzamo"), Muz("Jarpos_zlodej"), Muz("Marmodl_kabat"), Muz("Marmodl_zupan"), Kocour()
for o_, jm_ in ((A.body, "kocka_bila"), (A.face, "kocka_ruzova")):      # mašle jde na Vánoce pryč (jen v načtené kopii)
    bm_ = bmesh.new()
    bm_.from_mesh(o_.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if o_.data.materials[f.material_index].name.split(".")[0] == jm_], context="FACES")
    bm_.to_mesh(o_.data)
    bm_.free()
NOCNI, MASKA, SALA, SANTA = (O[n_] for n_ in ("Arny_nocni", "Arny_maska", "Arny_sala", "Arny_santa"))
for m in bpy.data.materials:
    n_ = m.name.split(".")[0]
    if n_ in ("muz_kuze", "zena_kuze"):                        # 06 podpovrchový rozptyl kůže
        bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = .22, .018
        bsdf(m).inputs["Subsurface Radius"].default_value = (1., .35, .2)
    if n_ == "jara_nos":                                       # od mrazu, ne od rumu
        bsdf(m).inputs["Base Color"].default_value = srgb("#D98C70")
    if n_.startswith("svetr_"):                                # 02 normálová mapa pleteniny
        nt = m.node_tree
        uv, mp, im, nm = (nt.nodes.new(x) for x in ("ShaderNodeUVMap", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeNormalMap"))
        uv.uv_map = nm.uv_map = "pletenina"
        mp.inputs["Scale"].default_value = (16, 80, 1)
        im.image = bpy.data.images.load(HERE + "/prani_textury/pletenina_normal.png", check_existing=True)
        im.image.colorspace_settings.name = "Non-Color"
        nm.inputs["Strength"].default_value = .7
        nt.links.new(uv.outputs[0], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0]), nt.links.new(im.outputs[0], nm.inputs["Color"]), nt.links.new(nm.outputs[0], bsdf(m).inputs["Normal"])

# ============================================================================ materiály kuchyně
ZED, KRE, LIS = povrch(mat("zed", "#35606A"), 30, barva=.06, relief=.12), mat("krem", "#EADFC8"), mat("lista", "#D9C9A8", .6)
DL = [povrch(mat(f"dlazba{i}", c, .2), 5, barva=.10, relief=.10, drs=(.08, .32)) for i, c in enumerate(("#E6DCC6", "#4F7A74"))]      # 07 naleštěná dlažba zrcadlí lednici
SKR, SKR2, DES = povrch(mat("skrinka", "#2F6354", .55), 12, barva=.08, relief=.12, drs=(.35, .65)), mat("skrinka_tm", "#234B40", .6), povrch(mat("deska", "#B07C48", .4), 9, (.25, 1.8, 1.8), .18, .2, (.25, .55))
OBK, SPA, MOS = mat("obklad", "#EFE8DA", .25), mat("spara", "#B9AE9A"), mat("mosaz", "#D9A441", .3, metal=.8)
CER, ZEL, BIL, TMA = mat("k_cervena", "#C4303C", .7), mat("k_zelena", "#2C7A55", .8), mat("k_bila", "#F7F1E4", .6), mat("k_tmava", "#1B1C22", .5)
DR, DR2 = povrch(mat("k_drevo", "#8A5A36", .55), 9, (.25, 1.8, 1.8), .16, .2, (.3, .6)), mat("k_drevo_tm", "#5A3824", .6)
JE = [mat(f"jehlici{i}", c) for i, c in enumerate(("#1E6B45", "#27805A", "#185A3C"))]
SVET = [mat(f"zarovka{i}", c, em=2.) for i, c in enumerate(("#FFB02E", "#FF2A1E", "#2E9BFF", "#3BE05A"))]
LED, LED2, LEDB, CHR = povrch(mat("lednice", "#B8242F", .25), 20, barva=.04, relief=.04, drs=(.15, .35)), mat("lednice_tesneni", "#4B1116"), mat("lednice_vnitrek", "#F4F6F2", .5), mat("chrom", "#D8DDE3", .18, metal=.9)
PLAM = mat("k_plamen", "#FFB04A", em=5.)
SKLOK = sklo("k_sklo", okraj="#CFE8FF", sila=.18)
Z_, YZ, YP, XZ, STR = 0., 1.5, -3.4, 1.9, 2.62                   # zadní a přední stěna, půlšířka, strop

PRED = set(sc.objects)


def konec_mista(vynech=()):
    """Vše, co od minula přibylo, je jedno místo."""
    global PRED
    L = [o for o in sc.objects if o not in PRED and o.type in ("MESH", "LIGHT", "FONT") and o not in vynech]
    PRED = set(sc.objects)
    return L


def rot(o, P, m, seg=20, c=(0, 0, 0)):
    """Rotační tvar z lomené čáry (poloměr, výška) kolem svislé osy; m = materiál nebo seznam podle úseků."""
    R = []
    for r_, z_ in P:
        R.append([o.bm.verts.new((c[0] + r_ * math.cos(2 * math.pi * i / seg), c[1] + r_ * math.sin(2 * math.pi * i / seg), c[2] + z_)) for i in range(seg)] if r_ > 1e-4 else [o.bm.verts.new((c[0], c[1], c[2] + z_))] * seg)
    ms = m if isinstance(m, list) else [m] * (len(P) - 1)
    for q in ms:
        if q not in o.mats:
            o.mats.append(q)
    for j, (A_, B_) in enumerate(zip(R, R[1:])):
        for i in range(seg):
            q = [A_[i], A_[(i + 1) % seg], B_[(i + 1) % seg], B_[i]]
            q = [v for n, v in enumerate(q) if v not in q[:n]]
            if len(q) > 2:
                o.bm.faces.new(q).material_index = o.mats.index(ms[j])
    return o


def girlanda(o, a, b, pruh, n=26, sv=3, dolu=(0, -1)):
    """Chvojí se světýlky mezi dvěma body, prověšené o pruh; dolu = kam trčí jehličí (x, y)."""
    a, b = V(a), V(b)
    for i in range(n):
        u = i / (n - 1)
        q = a.lerp(b, u) - V((0, 0, pruh * 4 * u * (1 - u)))
        for j in range(3):
            d = V((dolu[0] * random.uniform(.02, .08) + random.uniform(-.05, .05), dolu[1] * random.uniform(.02, .08) + random.uniform(-.05, .05) * abs(dolu[0]), random.uniform(-.06, .05)))
            o.cyl(q, q + d, .017, .002, JE[(i + j) % 3], 4)
        if i % sv == 1:
            o.ball(q + V((dolu[0] * .055, dolu[1] * .055, .004)), (.015,) * 3, SVET[(i // sv) % 4], 1)


# ============================================================================ KUCHYŇ: podlaha, stěny, strop
p = Obj("K_podlaha")
for i in range(-6, 6):
    for j in range(-12, 5):
        p.box((i * .36 + .18, j * .36 + .10, -.02), (.352, .352, .04), DL[(i + j) % 2])
p.box((0, -1.3, -.05), (4.4, 6.4, .03), SPA).done()
OX, OZ, OS, OV = -1.18, 1.62, .84, .92                          # okno nad dřezem
z = Obj("K_zed_zadni")
z.box(((OX + OS / 2 + XZ) / 2, YZ + .05, 1.4), (XZ - OX - OS / 2, .1, 2.8), ZED).box(((OX - OS / 2 - XZ) / 2, YZ + .05, 1.4), (OX - OS / 2 + XZ, .1, 2.8), ZED)
z.box((OX, YZ + .05, (OZ - OV / 2) / 2), (OS, .1, OZ - OV / 2), ZED).box((OX, YZ + .05, (OZ + OV / 2 + 2.8) / 2), (OS, .1, 2.8 - OZ - OV / 2), ZED).done()
Obj("K_zed_L").box((-XZ - .05, -1, 1.4), (.1, 5.2, 2.8), ZED).box((-XZ + .01, -1, .45), (.02, 5.2, .90), SKR2).box((-XZ + .02, -1, .92), (.04, 5.2, .05), LIS).done()
ZED_P = Obj("K_zed_P").box((XZ + .05, -1, 1.4), (.1, 5.2, 2.8), ZED).box((XZ - .01, -1, .45), (.02, 5.2, .90), SKR2).box((XZ - .02, -1, .92), (.04, 5.2, .05), LIS).done()
DX, DS, DV = -.30, .94, 2.06                                    # dveře do chodby v přední stěně
z = Obj("K_zed_predni")
z.box(((DX - DS / 2 - XZ) / 2, YP - .05, 1.4), (DX - DS / 2 + XZ, .1, 2.8), ZED).box(((DX + DS / 2 + XZ) / 2, YP - .05, 1.4), (XZ - DX - DS / 2, .1, 2.8), ZED).box((DX, YP - .05, (DV + 2.8) / 2), (DS, .1, 2.8 - DV), ZED)
for sg in (-1, 1):
    z.box((DX + sg * (DS / 2 + .05), YP + .01, DV / 2), (.10, .16, DV), BIL)
z.box((DX, YP + .01, DV + .05), (DS + .20, .16, .10), BIL)
z.box(((DX - DS / 2 - XZ) / 2, YP + .01, .45), (DX - DS / 2 + XZ - .1, .02, .9), SKR2).box(((DX + DS / 2 + XZ) / 2 + .05, YP + .01, .45), (XZ - DX - DS / 2 - .1, .02, .9), SKR2)
z.box((DX + DS / 2 + .20, YP + .015, 1.18), (.075, .02, .105), BIL).box((DX + DS / 2 + .20, YP + .030, 1.19), (.028, .02, .045), KRE).done(.004)
Obj("K_strop").box((0, -1, STR + .03), (4.0, 5.2, .06), KRE).done()
g = Obj("K_dvere_girlanda")
girlanda(g, (DX - .62, YP + .13, DV + .13), (DX + .62, YP + .13, DV + .13), .04, 26, 3, (0, 1))
girlanda(g, (DX - .60, YP + .13, DV + .12), (DX - .60, YP + .13, 1.15), 0, 18, 3, (0, 1)), girlanda(g, (DX + .60, YP + .13, DV + .12), (DX + .60, YP + .13, 1.15), 0, 18, 3, (0, 1))
for sg in (-1, 1):                                             # jmelí ve dveřích
    g.ball((DX + sg * .035, YP + .10, DV - .10), (.05, .02, .022), JE[1], 1).ball((DX + sg * .02, YP + .10, DV - .13), (.012,) * 3, BIL, 1)
g.box((DX, YP + .10, DV - .05), (.03, .03, .05), CER).done()

# chodba se stromečkem za dveřmi
c = Obj("K_chodba").box((DX, -5.75, 1.4), (4, .1, 2.8), mat("chodba", "#C98F55")).box((DX - 1.3, -4.6, 1.4), (.1, 2.4, 2.8), mat("chodba", "#C98F55")).box((DX + 1.3, -4.6, 1.4), (.1, 2.4, 2.8), mat("chodba", "#C98F55")).box((DX, -4.6, -.03), (2.8, 2.4, .06), DR).box((DX, -4.6, 2.65), (2.8, 2.4, .06), KRE)
sx, sy = DX + .52, -5.15
c.cyl((sx, sy, 0), (sx, sy, .3), .04, .04, DR2, 6)
for i in range(5):
    z0, r_ = .22 + .30 * i, .52 - .085 * i
    c.cyl((sx, sy, z0), (sx, sy, z0 + .52), r_, .03, JE[i % 3], 11)
    for a in range(9 - i):
        w_ = 2 * math.pi * (a + .5 * (i % 2)) / (9 - i)
        c.ball((sx + r_ * .95 * math.cos(w_), sy + r_ * .95 * math.sin(w_), z0 + .03), (.030,) * 3, SVET[(a + i) % 4] if a % 2 else CER, 1)
c.ball((sx, sy, 1.98), (.07, .03, .07), SVET[0], 1)
c.done()

# okno: noc, měsíc, sněžení, záclonka, adventní svícen
w_ = Obj("K_okno")
for dx, dz, sx, sz in ((-OS / 2, 0, .06, OV + .06), (OS / 2, 0, .06, OV + .06), (0, -OV / 2, OS, .06), (0, OV / 2, OS, .06), (0, 0, .035, OV), (0, .14, OS, .035)):
    w_.box((OX + dx, YZ, OZ + dz), (sx, .10 if sx > sz else .108, sz), BIL)
w_.box((OX, YZ - .08, OZ - OV / 2 - .05), (OS + .18, .20, .04), BIL).cyl((OX - .56, YZ - .08, OZ + .46), (OX + .56, YZ - .08, OZ + .46), .012, .012, MOS, 6)
for j in range(12):
    w_.box((OX - .50 + j * .091, YZ - (.075 if j % 2 else .105), OZ + .34 + .02 * (j % 2)), (.095, .02, .24), CER if j % 2 else BIL, rz=14 * (1 if j % 2 else -1))
for j in range(5):
    w_.ball((OX - .32 + j * .16, YZ + .07, OZ - OV / 2 + .03), (.11, .06, .045), mat("snih_okno", "#EEF3FF", em=.15), 1)
w_.done()
nb = Obj("K_nebe").poly([(-5, 5.5, -1), (3, 5.5, -1), (3, 5.5, 5), (-5, 5.5, 5)], mat("k_nebe", "#16315F", em=.75)).ball((OX - .42, 5.2, 2.30), (.21, .04, .21), mat("k_mesic", "#EAF2FF", em=4.), 2)
for x, v in ((-3.0, 1.5), (-2.35, 1.0), (-.7, 1.1), (-.2, 1.5)):
    nb.box((x, 4.5, .55 * v), (.75 * v, .2, 1.0 * v), mat("k_dum", "#0F2344", em=.2)).cyl((x, 4.5, 1.05 * v), (x, 4.5, 1.6 * v), .62 * v, .02, mat("k_snih_dalka", "#C9D8F4", em=.22), 4).box((x + .1 * v, 4.38, .72 * v), (.14 * v, .02, .20 * v), PLAM)
nb = nb.done()
nb.visible_shadow = nb.visible_diffuse = False
SNIH_K = Vlocky(120, mat("k_vlocka", "#FFFFFF", em=1.1))
f0 = rn.random((120, 5))
sv = Obj("K_svicen").box((OX, YZ - .10, OZ - OV / 2 - .012), (.52, .07, .03), DR)      # dřevěný sedmiramenný svícen
SVICE = [(OX - .225 + .075 * i, YZ - .10, OZ - OV / 2 + .10 + .055 * (3 - abs(i - 3))) for i in range(7)]
for i, q in enumerate(SVICE):
    sv.cyl((q[0], q[1], OZ - OV / 2), (q[0], q[1], q[2] - .05), .008, .008, DR, 5).cyl((q[0], q[1], q[2] - .05), q, .011, .011, BIL, 6).ball((q[0], q[1], q[2] + .018), (.010, .010, .020), PLAM, 1)
    if i:
        sv.cyl((SVICE[i - 1][0], q[1], SVICE[i - 1][2] - .05), (q[0], q[1], q[2] - .05), .010, .010, DR, 5)
sv.done()

# linka: spodní skříňky, deska, dřez, trouba, obklad, horní skříňka
LX0, LX1 = -1.9, .10
l_ = Obj("K_linka").box(((LX0 + LX1) / 2, 1.20, .47), (LX1 - LX0, .56, .80), SKR2).box(((LX0 + LX1) / 2, 1.24, .04), (LX1 - LX0, .46, .08), TMA)
for i in range(4):
    x = LX0 + .25 + i * .50
    if i == 2:                                                 # trouba
        l_.box((x, .905, .46), (.47, .04, .74), mat("trouba", "#D8DDE3", .3, metal=.5)).box((x, .880, .38), (.37, .02, .36), mat("trouba_sklo", "#0D1016", .1)).cyl((x - .17, .855, .63), (x + .17, .855, .63), .012, .012, CHR, 6)
        for j in range(4):
            l_.cyl((x - .15 + j * .10, .885, .75), (x - .15 + j * .10, .860, .75), .020, .018, TMA, 8)
        continue
    l_.box((x, .905, .39), (.46, .035, .60), SKR).box((x, .885, .39), (.34, .02, .47), SKR2).box((x, .880, .39), (.30, .02, .43), SKR).box((x, .905, .78), (.46, .035, .15), SKR)
    l_.ball((x + (.17 if i % 2 else -.17), .872, .62), (.016,) * 3, MOS, 1).ball((x, .880, .78), (.016,) * 3, MOS, 1)
l_.box(((LX0 + LX1) / 2, 1.185, .90), (LX1 - LX0 + .02, .63, .05), DES)
l_.box((OX, 1.20, .926), (.46, .34, .006), mat("drez", "#8E99A6", .25, metal=.7)).box((OX, 1.20, .930), (.38, .27, .004), mat("drez_dno", "#5E6874", .3, metal=.6)).cyl((OX, 1.42, .92), (OX, 1.42, 1.16), .014, .014, CHR, 7).cyl((OX, 1.42, 1.16), (OX, 1.26, 1.18), .013, .011, CHR, 7).cyl((OX, 1.26, 1.18), (OX, 1.26, 1.12), .011, .011, CHR, 7)
l_.done(.006)
ob = Obj("K_obklad")
for j in range(2):
    for i in range(17):
        x = LX0 + .06 + i * .12
        if x < LX1 and (x < OX - .5 or x > OX + .5 or j == 0):
            ob.box((x, YZ - .008, .99 + j * .12), (.112, .016, .112), OBK if (i * 5 + j * 3) % 7 else CER)
ob.done(.003)
hs = Obj("K_horni").box((-.16, 1.33, 1.82), (.52, .30, .66), SKR2)
for sg in (-1, 1):
    hs.box((-.16 + sg * .13, 1.170, 1.82), (.245, .03, .62), SKR).box((-.16 + sg * .13, 1.152, 1.82), (.165, .02, .50), SKR2).box((-.16 + sg * .13, 1.148, 1.82), (.135, .02, .46), SKR).ball((-.16 + sg * .035, 1.140, 1.62), (.014,) * 3, MOS, 1)
hs.box((-.16, 1.33, 2.17), (.56, .34, .04), SKR).done(.005)
g = Obj("K_girlanda")
girlanda(g, (-.44, 1.15, 1.47), (.12, 1.15, 1.47), .03, 16, 2), girlanda(g, (-1.85, 1.42, 2.22), (-.44, 1.42, 2.22), .08, 40, 3)
g.done()
# věci na lince
n_ = Obj("K_na_lince")
for i, (x, y) in enumerate(((-.30, 1.12), (-.12, 1.20))):       # cukroví a konvice
    if i == 0:
        n_.cyl((x, y, .925), (x, y, .94), .10, .13, BIL, 12)
        for a in range(11):
            r_ = .075 * math.sqrt((a % 7) / 7)
            n_.cyl((x + r_ * math.cos(a * 2.4), y + r_ * math.sin(a * 2.4), .94 + .012 * (a // 4)), (x + r_ * math.cos(a * 2.4), y + r_ * math.sin(a * 2.4), .952 + .012 * (a // 4)), .026, .026, (mat("linec", "#D9A25F"), mat("pernik", "#8A4F2C"))[a % 2], (6, 5, 8)[a % 3])
n_.cyl((-.62, 1.22, .925), (-.62, 1.22, 1.07), .085, .065, CER, 10).cyl((-.62, 1.22, 1.07), (-.62, 1.22, 1.095), .06, .02, CER, 10).ball((-.62, 1.22, 1.105), (.014,) * 3, TMA, 1).cyl((-.69, 1.22, 1.00), (-.77, 1.22, 1.06), .018, .010, CER, 6).cyl((-.67, 1.22, 1.13), (-.57, 1.22, 1.13), .009, .009, TMA, 5)
n_.box((-1.62, 1.12, .935), (.30, .20, .02), DR)               # prkénko se slupkami od brambor
for a in range(9):
    n_.box((-1.70 + .02 * a, 1.08 + .012 * ((a * 5) % 9), .952), (.045, .014, .006), mat("slupka", "#B98F57"), rz=a * 47, ry=20)
n_.ball((-1.55, 1.14, .968), (.035, .028, .026), mat("brambora", "#E6CF8E"), 1).ball((-1.50, 1.08, .965), (.030, .026, .024), mat("brambora", "#E6CF8E"), 1)
n_.done(.002)

# hodiny na zdi: ručičky se točí samy
HOX, HOZ = -.57, 1.90
h_ = Obj("K_hodiny").cyl((HOX, YZ, HOZ), (HOX, YZ - .035, HOZ), .165, .165, CER, 24).cyl((HOX, YZ - .034, HOZ), (HOX, YZ - .040, HOZ), .145, .145, BIL, 24)
for i in range(12):
    a = 2 * math.pi * i / 12
    h_.box((HOX + .122 * math.sin(a), YZ - .042, HOZ + .122 * math.cos(a)), (.010 if i % 3 else .016, .006, .026 if i % 3 else .036), TMA, ry=math.degrees(a))
h_.done(.002)
RUC = [Obj("K_rucicka").box((0, 0, d / 2 - .012), (s, .005, d), TMA).done() for s, d in ((.018, .078), (.012, .112))]


def hodiny(h):
    for o, a in zip(RUC, (h / 12, h % 1)):
        o.matrix_world = Matrix.Translation((HOX, YZ - .048 - .006 * (o is RUC[1]), HOZ)) @ Ry(360 * a).to_4x4()


# regál se zavařeninami a pytel brambor vpravo od lednice
r2 = Obj("K_regal")
for x in (.98, 1.84):
    r2.box((x, 1.32, .95), (.04, .34, 1.90), DR)
for j, zz in enumerate((.42, .84, 1.24, 1.62, 1.90)):
    r2.box((1.41, 1.32, zz), (.86, .34, .03), DR)
    if j < 4:
        x = 1.06
        while x < 1.76:
            r_ = random.uniform(.040, .058)
            h2 = random.uniform(.12, .20)
            c_ = random.choice((("#B8442C", "#C4303C"), ("#6E8B3A", "#D9A441"), ("#7A2238", "#2C7A55"), ("#D98A2E", "#C4303C"), ("#E6CF8E", "#2C7A55")))
            r2.cyl((x + r_, 1.24, zz + .015), (x + r_, 1.24, zz + .015 + h2), r_, r_, mat("z_" + c_[0], c_[0], .2), 8).cyl((x + r_, 1.24, zz + .015 + h2), (x + r_, 1.24, zz + .04 + h2), r_ * 1.12, r_ * 1.05, mat("v_" + c_[1], c_[1]), 8)
            x += 2 * r_ + random.uniform(.02, .06)
r2.done(.004)
g = Obj("K_regal_girlanda")
girlanda(g, (.98, 1.14, 1.95), (1.84, 1.14, 1.95), .05, 22, 3)
g.done()
py = Obj("K_pytel")
JUT, BRA = povrch(mat("juta", "#B08D5B"), 60, barva=.12, relief=.5), povrch(mat("brambory", "#C49A5C"), 16, barva=.14, relief=.3)
rot(py, [(.0, 0), (.17, .0), (.205, .10), (.20, .26), (.16, .36), (.19, .41), (.16, .38), (.0, .33)], JUT, 11, (1.28, .74, 0))
for i in range(12):
    a = i * 2.4
    r_ = .13 * math.sqrt(i / 12)
    py.ball((1.28 + r_ * math.cos(a), .74 + r_ * math.sin(a), .385 + .03 * (1 - i / 12)), (.052, .042, .038), BRA, 1)
for x, y in ((1.02, .50), (1.10, .40), (.96, .62)):
    py.ball((x, y, .036), (.055, .043, .037), BRA, 1)
obrys(py.done(), .004)

# stůl s židlí, svíčkou a kakaem u levé stěny
st = Obj("K_stul").cyl((-1.32, -.95, .70), (-1.32, -.95, .74), .42, .42, DES, 14).cyl((-1.32, -.95, .05), (-1.32, -.95, .70), .045, .055, DR2, 8).cyl((-1.32, -.95, 0), (-1.32, -.95, .05), .24, .20, DR2, 8)
st.cyl((-1.32, -.95, .741), (-1.32, -.95, .748), .30, .30, CER, 14).cyl((-1.32, -.95, .748), (-1.32, -.95, .752), .25, .25, BIL, 14)
for i in range(20):
    a = 2 * math.pi * i / 20
    q = V((-1.32 + .12 * math.cos(a), -.95 + .12 * math.sin(a), .775))
    for j in range(3):
        st.cyl(q, q + V([random.uniform(-.045, .045) for _ in range(3)]), .018, .002, JE[(i + j) % 3], 4)
for a in range(4):
    q = (-1.32 + .12 * math.cos(a * 1.571 + .4), -.95 + .12 * math.sin(a * 1.571 + .4))
    st.cyl((*q, .77), (*q, .85 + .02 * a), .022, .022, CER, 8).ball((*q, .872 + .02 * a), (.010, .010, .020), PLAM, 1)
st.cyl((-1.10, -1.20, .742), (-1.10, -1.20, .83), .036, .042, ZEL, 9).box((-1.05, -1.20, .785), (.028, .012, .045), ZEL).done(.004)
zi = Obj("K_zidle").box((-1.35, -1.72, .45), (.40, .40, .04), DR)
for sx in (-1, 1):
    for sy in (-1, 1):
        zi.cyl((-1.35 + sx * .17, -1.72 + sy * .17, 0), (-1.35 + sx * .16, -1.72 + sy * .16, .45), .018, .020, DR, 6)
    zi.cyl((-1.35 + sx * .17, -1.90, .45), (-1.35 + sx * .17, -1.94, .95), .018, .018, DR, 6)
for zz in (.62, .76, .90):
    zi.box((-1.35, -1.93, zz), (.34, .02, .07), DR)
zi.done(.005)
kb = Obj("K_koberecek").box((.40, -.02, .006), (1.05, .62, .012), CER).box((.40, -.02, .008), (.93, .50, .012), KRE).box((.40, -.02, .010), (.82, .39, .012), ZEL).done()
ko = Obj("K_obrazky").box((-XZ + .02, -.25, 1.62), (.03, .46, .60), DR2).box((-XZ + .035, -.25, 1.62), (.02, .38, .52), KRE)      # kalendář na zdi: 24
ko.box((-XZ + .046, -.25, 1.80), (.006, .38, .14), CER).done(.003)
napis("K_kalendar", "24", .24, (-XZ + .052, -.25, 1.54), CER, (90, 0, 90))
napis("K_kalendar2", "PROSINEC", .055, (-XZ + .052, -.25, 1.80), BIL, (90, 0, 90))

# závěsná lampa nad kuchyní (rozsvítí ji Marmodl)
LAX, LAY = -.30, -1.10
lp = Obj("K_lampa").cyl((LAX, LAY, 2.30), (LAX, LAY, STR), .006, .006, TMA, 4)
rot(lp, [(.03, 2.34), (.10, 2.31), (.20, 2.16), (.19, 2.16), (.095, 2.295), (0, 2.30)], [CER, CER, CER, KRE, KRE], 16, (LAX, LAY, 0))
lp.done()
ZARV = mat("k_zarovka", "#FFF0C8", em=.01)
o_ = Obj("K_zarovka").ball((LAX, LAY, 2.22), (.045, .045, .055), ZARV, 2).done()
o_.visible_shadow = False
ZAR_EM = bsdf(ZARV).inputs["Emission Strength"]

# ============================================================================ lednice
FX0, FX1, FY0, FY1, FZ = .15, .89, .82, 1.48, 1.92               # strany, dvířka, záda, výška
f = Obj("L_skrin")
for c_, s_ in (((FX0 + .02, 1.15, .99), (.04, .66, 1.86)), ((FX1 - .02, 1.15, .99), (.04, .66, 1.86)), ((.52, FY1 - .01, .99), (.74, .02, 1.86)), ((.52, 1.15, FZ - .02), (.74, .66, .04)), ((.52, 1.15, .08), (.74, .66, .04)), ((.52, 1.15, 1.475), (.70, .66, .05))):
    f.box(c_, s_, LED)
f.box((.52, .80, 1.70), (.735, .06, .40), LED).box((.52, .765, 1.70), (.60, .012, .012), CHR).cyl((.24, .735, 1.60), (.24, .735, 1.76), .013, .013, CHR, 7).box((.52, 1.15, .03), (.66, .58, .06), TMA)
f = obrys(f.done(.022), .005)
v_ = Obj("L_vnitrek")
for c_, s_ in (((FX0 + .048, 1.15, .775), (.016, .62, 1.34)), ((FX1 - .048, 1.15, .775), (.016, .62, 1.34)), ((.52, FY1 - .03, .775), (.66, .016, 1.34)), ((.52, 1.15, 1.442), (.66, .62, .016)), ((.52, 1.15, .108), (.66, .62, .016))):
    v_.box(c_, s_, LEDB)
v_.done()
Obj("L_svetlo").box((.52, 1.36, 1.415), (.22, .05, .03), mat("l_zarovka", "#FFF3CF", em=.02)).done()
LZ_EM = bsdf(bpy.data.materials["l_zarovka"]).inputs["Emission Strength"]
POL = (.42, .74, 1.10)                                         # výšky polic
HORNI = [Obj("L_police_horni"), Obj("L_jidlo_horni")]          # horní police se při pohledu z lednice ven schová
s_ = Obj("L_police")
for zz in POL:
    (HORNI[0] if zz > 1 else s_).box((.52, 1.20, zz), (.655, .46, .010), SKLOK).box((.52, .972, zz), (.655, .012, .018), CHR)
s_.box((.52, 1.14, .22), (.62, .50, .16), sklo("l_supliky", "#BFE6D8", .25)).box((.52, .885, .22), (.62, .012, .17), mat("l_supl", "#CFE4DC", .4)).box((.52, .875, .27), (.20, .02, .02), CHR).done()
j_ = Obj("L_jidlo")                                            # co zbylo ze Štědrého dne
ZLU, ORA = mat("j_zluta", "#F2B632", .4), mat("j_oranzova", "#E8762C", .6)
OKUR, SKOK = mat("j_okurka", "#6B8F3C", .4), mat("j_lak", "#C9D08A", .2)
j_.cyl((.29, 1.24, .752), (.29, 1.24, .94), .062, .062, SKOK, 10).cyl((.29, 1.24, .94), (.29, 1.24, .965), .066, .066, ZEL, 10)      # okurky
for a in range(5):
    j_.cyl((.29 + .040 * math.cos(a * 1.257), 1.24 + .040 * math.sin(a * 1.257), .765), (.29 + .036 * math.cos(a * 1.257 + .2), 1.24 + .036 * math.sin(a * 1.257 + .2), .91), .024, .020, OKUR, 6)
j_.box((.74, 1.28, .86), (.09, .09, .22), BIL).box((.74, 1.234, .84), (.092, .004, .08), CER).cyl((.74, 1.28, .97), (.74, 1.28, 1.00), .05, .02, BIL, 4)      # mléko
h_ = HORNI[1].cyl((.36, 1.18, 1.107), (.36, 1.18, 1.122), .10, .13, BIL, 12)      # řízky
RIZ = mat("j_rizek", "#C98A3A")
for a in range(6):
    h_.ball((.36 + .05 * math.cos(a * 2.1) * (a > 0), 1.18 + .05 * math.sin(a * 2.1) * (a > 0), 1.135 + .016 * (a // 2)), (.062, .046, .013), RIZ, 1)
h_.box((.68, 1.20, 1.145), (.20, .12, .07), mat("j_syr", "#F4C64A", .5)).cyl((.62, 1.135, 1.16), (.62, 1.16, 1.16), .014, .014, ORA, 6).cyl((.71, 1.135, 1.13), (.71, 1.16, 1.13), .010, .010, ORA, 6)
HORNI = [o_.done(.003) for o_ in HORNI]
j_.cyl((.33, 1.20, .427), (.33, 1.20, .52), .13, .13, mat("j_dort", "#7A4326"), 14).cyl((.33, 1.20, .52), (.33, 1.20, .545), .132, .125, BIL, 14)      # dort
for a in range(8):
    j_.ball((.33 + .10 * math.cos(a * .785), 1.20 + .10 * math.sin(a * .785), .556), (.016,) * 3, CER, 1)
for a, (x, y, zz) in enumerate(((.60, 1.12, .46), (.68, 1.10, .46), (.645, 1.18, .46), (.64, 1.13, .525), (.72, 1.18, .46))):
    j_.ball((x, y, zz), (.040, .040, .036), ORA, 1).ball((x, y, zz + .037), (.006,) * 3, ZEL, 1)      # mandarinky
j_.done(.003)

DVE = Obj("L_dvere").box((-.37, -.035, .765), (.74, .07, 1.36), LED).box((-.37, .004, .765), (.70, .012, 1.32), LED2).box((-.37, .012, .765), (.66, .012, 1.28), LEDB)
DVE.cyl((-.67, -.105, .92), (-.67, -.105, 1.22), .015, .015, CHR, 8).cyl((-.67, -.07, .94), (-.67, -.105, .94), .012, .012, CHR, 6).cyl((-.67, -.07, 1.20), (-.67, -.105, 1.20), .012, .012, CHR, 6)
for zz in (.24, .66, 1.08):
    DVE.box((-.37, .060, zz), (.62, .10, .012), LEDB).box((-.37, .108, zz + .035), (.62, .008, .055), LEDB)
    for i in range(6):
        x = -.62 + i * .10
        if zz > 1:
            DVE.ball((x, .060, zz + .036), (.022, .022, .028), mat("j_vejce", "#E9C9A6"), 1)
        elif i % 2 == 0:
            c_ = (CER, ZLU, ZEL)[i // 2] if zz > .5 else mat("j_pivo", "#5B3A1E", .2)
            DVE.cyl((x + .03, .060, zz + .006), (x + .03, .060, zz + .17), .032, .032, c_, 8).cyl((x + .03, .060, zz + .17), (x + .03, .060, zz + .24), .030, .011, c_, 8).cyl((x + .03, .060, zz + .24), (x + .03, .060, zz + .262), .014, .014, BIL if zz > .5 else MOS, 7)
DVE = obrys(DVE.done(.012), .005)
MAG = Obj("L_magnet").cyl((0, 0, 0), (0, -.022, 0), .052, .046, CER, 18).cyl((0, -.022, 0), (0, -.026, 0), .036, .036, BIL, 18)      # kulatý magnet s vločkou = „zámek sejfu“
for a in range(3):
    MAG.box((0, -.029, 0), (.058, .006, .007), CER, ry=a * 60)
MAG = obrys(MAG.box((0, -.024, .043), (.008, .010, .016), TMA).done(), .003)
LIST = Obj("L_listek").poly([(-.105, 0, -.105), (.105, 0, -.105), (.105, .0, .105), (-.105, 0, .105)], BIL).done()
set_uv(LIST, [(0, 0), (1, 0), (1, 1), (0, 1)])
LIST.data.materials[0] = obr_uv("mat_cedulka", TX + "cedulka.png", .8, em=.05, relief=.05)
MG2 = Obj("L_magnetky").ball((-.12, -.074, 1.16), (.016, .010, .016), ZEL, 1).ball((-.36, -.074, .60), (.018, .010, .018), ZLU, 1).box((-.33, -.073, .50), (.10, .003, .13), KRE).box((-.33, -.075, .50), (.06, .003, .05), ZEL).done()

L_LED = lampa("L_vnitrni", "POINT", (.52, 1.12, 1.36), (0, 0, 0), 0, "#FFE6AE", shadow_soft_size=.05)
L_LEDV = lampa("L_ven", "AREA", (.50, .90, .95), (.42, -1.6, .85), 0, "#FFDD9A", size=.62)
L_LEDV.data.shape, L_LEDV.data.size_y = "RECTANGLE", 1.15
KUZ = paprsky("L_kuzel", 2.6, .42, 1.05, "#FFE0A0", .10)          # 10 mlhovina ve světle lednice
KUZ.matrix_world = Matrix.Translation((.50, .86, .95)) @ Rx(84).to_4x4() @ Matrix.Diagonal((.75, 1.25, 1, 1))
KUZ_S = next(n for n in KUZ.data.materials[0].node_tree.nodes if n.type == "MAP_RANGE").inputs[4]
L_KAUST, KAUST_W = kaustiky("L_kaustiky", "#FFE9B0")
L_KAUST.location = (.46, .62, .80)


def lednice(u, sila=1., zam=0.):
    """u = otevření dvířek 0–1 (0 = zavřeno), sila = jas světla, zam = natočení magnetu na dvířkách."""
    X = Matrix.Translation((FX1, FY0, 0)) @ Rz(112 * u).to_4x4()
    DVE.matrix_world = MG2.matrix_world = X
    MAG.matrix_world = X @ Matrix.Translation((-.58, -.072, 1.33)) @ Ry(zam).to_4x4()
    LIST.matrix_world = X @ Matrix.Translation((-.26, -.076, 1.24)) @ Ry(-5).to_4x4()
    s = sila * min(1., u * 5)
    L_LED.data.energy, L_LEDV.data.energy, LZ_EM.default_value, KUZ_S.default_value = 9 * s, 46 * s * min(1., u * 1.5), .02 + 5 * s, .085 * s * min(1., u * 1.5)
    L_KAUST.data.energy = 1.1 * s * u


# světla kuchyně
L_MESIC = lampa("K_mesic", "AREA", (OX, YZ - .10, OZ), (OX + 1.0, -1.2, .1), 26, "#6F9BFF", size=.85)
L_VYPLN = lampa("K_vypln", "AREA", (-1.5, -2.9, 2.35), (.2, .2, .7), 44, "#6C8BE0", size=1.8)
L_VYPLN2 = lampa("K_vypln2", "AREA", (1.6, -2.4, 2.2), (-.2, 0, .8), 0, "#FFC58A", size=1.4)
L_GIR = lampa("K_girl_sv", "AREA", (-.55, 1.05, 1.42), (-.55, .6, .5), 7, "#FFB060", size=1.0)
L_SVICE = lampa("K_svice_sv", "POINT", (OX, YZ - .20, OZ - .15), (0, 0, 0), 3.2, "#FFA048", shadow_soft_size=.10)
L_STUL = lampa("K_stul_sv", "POINT", (-1.32, -.95, 1.05), (0, 0, 0), 5, "#FFA048", shadow_soft_size=.06)
L_TVAR = lampa("K_tvar", "AREA", (0, -2, 1.4), (0, 0, 1), 0, "#FFCB96", size=.8)      # odraz světla na tváře, každý záběr si ho postaví
L_CHOD = lampa("K_chodba_sv", "AREA", (DX, -5.2, 2.0), (DX, -3.0, .9), 30, "#FFB765", size=1.0)
L_STROP = lampa("K_strop_sv", "POINT", (LAX, LAY, 2.10), (0, 0, 0), 0, "#FFD59A", shadow_soft_size=.10)
for l in (L_MESIC, L_VYPLN, L_VYPLN2, L_GIR, L_LEDV, L_CHOD, L_TVAR):
    l.visible_glossy = False
POKOJ_K = konec_mista()

# ============================================================================ rekvizity kuchyně
SM, SM2 = mat("smalt", "#F6F0E0", .25), mat("smalt_lem", "#C4303C", .3)
MR, MV = .185, .125                                            # mísa: poloměr nahoře, výška
PROF = [(0, 0), (.080, 0), (.086, .010), (.128, .040), (.166, .082), (.182, MV - .006), (.190, MV), (.186, MV + .006), (.176, MV), (.158, .082), (.120, .046), (.078, .018), (0, .014)]


def misa(jm):
    """Smaltovaná mísa s červeným lemem a puntíky."""
    o = rot(Obj(jm), PROF, [SM] * 5 + [SM2] * 3 + [SM] * 4, 22)
    for i in range(11):
        a = 2 * math.pi * i / 11
        o.ball((.150 * math.cos(a), .150 * math.sin(a), .063), (.013,) * 3, (SM2, ZEL)[i % 2], 1)
    return o


MISA = obrys(misa("Misa").done(), .004)
BARVY = [mat("s_brambor", "#F3DD98", .45), mat("s_brambor2", "#E9CB78", .45), mat("s_mrkev", "#EE7A22", .45), mat("s_hrasek", "#74B03A", .4), mat("s_okurka", "#5E7F2E", .4), mat("s_vejce", "#FFF6E2", .5), mat("s_majka", "#FBF0CB", .22)]
for m in BARVY[:2] + BARVY[-1:]:                               # majonéza trochu prosvítá a leskne se
    bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = .25, .02


def kostka(o, q, s, d):
    """Jedna kostička salátu: brambora, mrkev, hrášek, okurka, vejce."""
    if d == 3:
        o.ball(q, (s * .62,) * 3, BARVY[3], 1)
    else:
        o.box(q, (s * random.uniform(.9, 1.15), s * random.uniform(.9, 1.15), s * random.uniform(.8, 1.05)), BARVY[d], rz=random.uniform(0, 90), rx=random.uniform(-30, 30), ry=random.uniform(-30, 30))


DRUHY = (0, 1, 0, 2, 0, 3, 1, 4, 0, 5, 1, 3, 0, 2, 1, 6)
HLAD = []                                                      # pět výšek salátu v míse: vrchovatá … vylízaná
for u in (1., .72, .46, .22, 0.):
    s_ = Obj(f"Salat_{u}")
    zz = .020 + .100 * u
    rr = float(np.interp(zz, [p_[1] for p_ in PROF[:7:-1]], [p_[0] for p_ in PROF[:7:-1]])) - .004
    if u:
        ko_ = .034 if u == 1 else -.010                        # vrchovatá mísa má kopec, vyjedená důlek
        s_.ball((0, 0, zz - .004), (rr, rr, max(.010, ko_ + .004)), BARVY[6], 2)
        n = 150
        for i in range(n):
            t_ = math.sqrt((i + .5) / n)
            a = i * 2.39996
            kostka(s_, (rr * .95 * t_ * math.cos(a), rr * .95 * t_ * math.sin(a), zz + ko_ * (1 - t_ ** 2) + random.uniform(-.002, .006)), random.uniform(.019, .026), DRUHY[(i * 7) % 16])
    else:
        for i in range(7):
            a = i * 2.4
            s_.ball((.10 * math.cos(a), .10 * math.sin(a), .034), (.022, .014, .005), BARVY[6], 1)
        kostka(s_, (.03, -.02, .026), .02, 3)
    HLAD.append(s_.done())
MISA_K = [MISA] + HLAD


def misa_na(X, uroven):
    """Postaví mísu; uroven = 0 (plná) … 4 (prázdná). Vrací objekty, které mají být vidět."""
    for o in MISA_K:
        o.matrix_world = X
    return [MISA, HLAD[int(uroven)]]


def lzice_tvar(jm, m, s=1., stuha=None):
    """Lžíce: úchop v počátku, nabírá směrem +X, dutina nahoru (+Z)."""
    o = Obj(jm)
    H = [(-.075, .013, .004), (-.03, .008, .004), (.03, .006, .0045), (.062, .009, -.002), (.074, .020, -.006)]
    for (x0, w0, z0), (x1, w1, z1) in zip(H, H[1:]):
        L_ = [o.bm.verts.new((x * s, y * s, (zz + d) * s)) for x, w_, zz in ((x0, w0, z0), (x1, w1, z1)) for y in (-w_, w_) for d in (-.002, .002)]
        for q in ((0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)):
            o.bm.faces.new([L_[i] for i in q])
    o.mats.append(m)
    R = []
    for r_, zz in ((1., .004), (.93, .000), (.62, -.010), (.0001, -.013)):      # miska lžíce, oboustranná
        R.append([o.bm.verts.new(((.100 + .034 * r_ * math.cos(a)) * s, .024 * r_ * math.sin(a) * s, (zz - .004) * s)) for a in (2 * math.pi * i / 12 for i in range(12))])
    for A_, B_ in zip(R, R[1:]):
        for i in range(12):
            o.bm.faces.new((A_[i], A_[(i + 1) % 12], B_[(i + 1) % 12], B_[i]))
    if stuha:
        o.box((-.045 * s, 0, .004 * s), (.020 * s, .030 * s, .016 * s), stuha).box((-.045 * s, .026 * s, -.010 * s), (.014 * s, .030 * s, .006 * s), stuha, rx=-40).box((-.045 * s, -.026 * s, -.010 * s), (.014 * s, .030 * s, .006 * s), stuha, rx=40)
    return obrys(o.done(), .0028 * s)


VEL = (1.6, 2.3, 1.1)                                          # velikost lžíce: Jar, Marmodl, Arnymod
LZICE = [lzice_tvar("Lzice", CHR, VEL[0]), lzice_tvar("Lzice_M", mat("zlata_lzice", "#E9B23C", .22, metal=.8), VEL[1], CER), lzice_tvar("Lzice_A", CHR, VEL[2])]
SOUSTA = []
for i, s in enumerate(VEL):
    s_ = Obj(f"Sousto{i}").ball((.100 * s, 0, .004 * s), (.030 * s, .021 * s, .010 * s), BARVY[6], 1)
    for a in range(9):
        kostka(s_, ((.100 + .020 * math.cos(a * 2.4) * (a % 3) / 2) * s, .014 * math.sin(a * 2.4) * (a % 3) / 2 * s, (.012 + .006 * (a % 2)) * s), .013 * s, DRUHY[a * 3 % 16])
    SOUSTA.append(s_.done())


def lzice_do(i, uchop, smer, nahoru=(0, 0, 1), plna=True):
    """Lžíce i (0 Jar, 1 Marmodl, 2 Arnymod): úchop, směr k misce, kam míří dutina."""
    x = V(smer).normalized()
    z_ = V(nahoru)
    z_ = (z_ - x * z_.dot(x)).normalized()
    X = Matrix.Translation(V(uchop) + x * .035 * VEL[i]) @ Matrix((x, z_.cross(x), z_)).transposed().to_4x4()
    LZICE[i].matrix_world = SOUSTA[i].matrix_world = X
    return [LZICE[i]] + ([SOUSTA[i]] if plna else [])


PATLANI = {}                                                   # majonéza kolem pusy, v klidových souřadnicích hlavy
for h_, B_ in ((JP, ((.050, -.150, 1.600, .015), (-.046, -.152, 1.578, .013), (.018, -.162, 1.560, .011))), (MZ, ((.042, -.122, 1.496, .011), (-.038, -.124, 1.470, .010)))):
    s_ = Obj("Majoneza")
    for x, y, zz, r_ in B_:
        s_.ball((x, y, zz), (r_, .006, r_ * .8), BARVY[6], 1)
    PATLANI[h_] = s_.done()


def na_hlavu(kdo, ob, X=Matrix.Identity(4)):
    """Předmět v klidových souřadnicích hlavy → do světa podle pózy."""
    ob.matrix_world = Matrix.Translation(kdo.pos["head"]) @ kdo.G["head"].to_4x4() @ Matrix.Translation(-kdo.hd["head"]) @ X


# mísa jako čepice pro Arnymoda (drží se hlavy vahou jako čepička)
MISA_C = misa("Misa_cepice").done()
MISA_C.data.transform(Matrix.Translation((0, -.128, .585)) @ Rx(188).to_4x4() @ Matrix.Diagonal((.86, .86, .95, 1)))
MISA_C.data.update()
obrys(MISA_C, .003)
MISA_C.vertex_groups.new(name="head").add(range(len(MISA_C.data.vertices)), 1, "REPLACE")
MISA_C.modifiers.new("Armature", "ARMATURE")
MISA_C.modifiers.move(1, 0)
for o_ in (NOCNI, MASKA, SALA, SANTA, MISA_C):
    o_.parent, o_.modifiers["Armature"].object = A.arm, A.arm

STOLI = Obj("Stolicka").cyl((0, 0, .90), (0, 0, 1.), .20, .21, CER, 16)      # stolička vysoká 1, výšku dává měřítko
for a_ in range(4):
    q = Rz(45 + 90 * a_) @ V((.13, 0, 0))
    STOLI.cyl((q.x * 1.25, q.y * 1.25, 0), (q.x, q.y, .92), .018, .020, DR, 6)
STOLI = STOLI.done()
TALIR = Obj("Talir").cyl((0, 0, 0), (0, 0, .015), .09, .125, BIL, 14)
for a_ in range(3):
    TALIR.ball((.035 * math.cos(a_ * 2.1), .035 * math.sin(a_ * 2.1), .026 + .010 * a_), (.066, .048, .014), RIZ, 1)
TALIR = TALIR.done()
RIZEK = Obj("Rizek").ball((0, 0, 0), (.070, .050, .015), RIZ, 1).done()

# laserová past z vánočního řetězu: (y, výška vlevo, výška vpravo, barva)
LAS = [mat(f"laser{i}", c, em=7.) for i, c in enumerate(("#FF2418", "#2BE04A"))]
PAPRSKY = []
for i, (y0, z0, y1, z1) in enumerate(((-2.55, .35, -2.45, 1.75), (-2.35, 1.95, -2.30, .55), (-1.95, .95, -1.95, 1.30), (-1.50, .30, -1.45, .18), (-1.05, 1.06, -1.05, 1.06), (-.60, 1.90, -.55, .75), (-.25, .16, -.20, .42), (.10, .60, .15, 1.75), (.35, 1.50, .30, 1.15))):
    a_, b_ = V((-XZ + .04, y0, z0)), V((XZ - .04, y1, z1))
    o_ = Obj(f"Paprsek{i}").cyl(a_, b_, .0055, .0055, LAS[i % 2], 5).ball(a_, (.030,) * 3, SVET[(1, 3)[i % 2]], 1).ball(b_, (.030,) * 3, SVET[(1, 3)[i % 2]], 1).done()
    o_.visible_shadow = o_.visible_diffuse = False
    PAPRSKY.append(o_)
L_LAS = lampa("Laser_sv", "AREA", (0, -1.4, 1.9), (0, -1.0, 0), 0, "#FF3A28", size=1.6)
L_LAS.visible_glossy = False
REKV_K = konec_mista()

# ============================================================================ VESNICE O PŮLNOCI: cesta jde podél +Y ke kostelu
for m in bpy.data.materials:                                   # ulici z taxi přebarvit z podvečera na půlnoc
    if m.name.startswith("u_"):
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs[0].default_value, n.inputs[1].default_value = srgb("#24427A"), .42
KOSX, KOSY = 0., 15.


def cesta(y):
    return .55 * math.sin(y * .28 + .4) * min(1, max(0, (KOSY - y) / 8))


def teren(x, y):
    d = abs(x - cesta(y))
    n = .10 * math.sin(x * 1.3 + y * .7) + .08 * math.sin(x * .6 - y * 1.1 + 2) + .05 * math.sin(x * 2.9 + y * 2.3)
    val = .30 * max(0, min(1, (d - .55) / .4))                 # závěje podél prošlapané cesty
    kop = 1.5 * max(0, (abs(x) - 7) / 10) ** 1.4
    return val * (1 + n) + n * .35 * min(1, max(0, d - .5)) + kop


ze = Obj("V_zeme")
SV = [um(f"v_snih{i}", c) for i, c in enumerate(("#EEF3FF", "#DCE6FA", "#C9D7F2"))]
CV = [um(f"v_cesta{i}", c) for i, c in enumerate(("#B9C7E6", "#A9B9DD"))]
gx, gy = np.concatenate([np.linspace(-20, -3.4, 12), np.linspace(-3, 3, 26), np.linspace(3.4, 20, 12)]), np.linspace(-9, 30, 92)
for i in range(len(gx) - 1):
    for j in range(len(gy) - 1):
        q = [(x, y, teren(x, y)) for x, y in ((gx[i], gy[j]), (gx[i + 1], gy[j]), (gx[i + 1], gy[j + 1]), (gx[i], gy[j + 1]))]
        cm, ym = (gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2
        m = CV[(i * i * 3 + j * j * 5 + i * j) % 7 % 2] if abs(cm - cesta(ym)) < .54 and ym < KOSY - 1.4 else SV[(i * 7 + j * 3) % 3]
        ze.poly([q[0], q[1], q[2]], m).poly([q[0], q[2], q[3]], m)
ze.done()

# kostel: loď, věž s cibulí, hodiny, portál (poměry podle předloh, vesnické baroko)
FASK, OKR, STRK, SVK, MED = um("v_fasada", "#D9CBB0"), um("v_okraj", "#F2EAD8"), um("v_strecha", "#5A3440"), um("v_vitraz", "#FFB24A", em=2.6), um("v_med", "#4E8C7E")
ko = Obj("V_kostel")
LW, LD, LH, VW, VH = 5.0, 9.0, 4.3, 2.7, 8.6
ko.box((KOSX, KOSY + 1.8 + LD / 2, LH / 2), (LW, LD, LH), FASK).box((KOSX, KOSY + 1.8 + LD / 2, LH + .05), (LW + .3, LD + .2, .18), OKR)
hr = 3.0
for th, m, ofs in ((.16, STRK, 0), (.26, SV[0], .16)):
    for sg in (-1, 1):
        A_, B_ = (sg * (LW / 2 + .35), LH + .02), (0, LH + hr)
        l2 = math.hypot(A_[0] - B_[0], B_[1] - A_[1])
        nx, nz = sg * (B_[1] - A_[1]) / l2, abs(A_[0]) / l2
        q = [(A_[0] + nx * ofs, A_[1] + nz * ofs), (B_[0] + nx * ofs * 0, B_[1] + ofs * 1.25), (B_[0], B_[1] + (ofs + th) * 1.25), (A_[0] + nx * (ofs + th), A_[1] + nz * (ofs + th))]
        Y0, Y1 = KOSY + 1.7, KOSY + 1.8 + LD + .2
        fr, za = [(KOSX + x, Y0, zz) for x, zz in q], [(KOSX + x, Y1, zz) for x, zz in q]
        ko.poly(fr[::-sg], m)
        for i in range(4):
            e = [fr[i], fr[(i + 1) % 4], za[(i + 1) % 4], za[i]]
            ko.poly(e[::sg], m)
ko.poly([(KOSX - LW / 2, KOSY + 1.8, LH), (KOSX + LW / 2, KOSY + 1.8, LH), (KOSX, KOSY + 1.8, LH + hr)], FASK)
ko.box((KOSX, KOSY + .9, VH / 2), (VW, VW, VH), FASK).box((KOSX, KOSY + .9, .3), (VW + .2, VW + .2, .6), um("v_kamen", "#8D8B8F"))
for zz in (5.2, VH):
    ko.box((KOSX, KOSY + .9, zz), (VW + .28, VW + .28, .20), OKR)
for sx in (-1, 1):
    for y in (-1, 1):
        ko.box((KOSX + sx * VW / 2, KOSY + .9 + y * VW / 2, VH / 2 + .3), (.32, .32, VH - .6), OKR)
rot(ko, [(1.75, VH + .10), (1.68, VH + .5), (1.95, VH + 1.05), (1.62, VH + 1.75), (.72, VH + 2.35), (.52, VH + 2.6), (.60, VH + 3.0), (.55, VH + 3.35), (.16, VH + 3.9), (.05, VH + 4.6), (0, VH + 4.6)], [MED, MED, SV[1], SV[0], MED, OKR, OKR, SV[0], MED, MED], 8, (KOSX, KOSY + .9, 0))
ko.box((KOSX, KOSY + .9, VH + 4.95), (.07, .07, .75), MOS).box((KOSX, KOSY + .9, VH + 5.05), (.42, .07, .07), MOS)


def oblouk_okno(o, x, y, z0, w, h, m, ram, osa="y", sg=-1):
    """Okno s půlkruhem; osa = kam kouká (y nebo x)."""
    P_ = lambda u, v, d: (x + u, y + sg * d, v) if osa == "y" else (x + sg * d, y + u, v)
    for m_, k_, d in ((ram, 1.22, .03), (m, 1., .07)):
        pt = [(-w / 2 * k_, z0 - (.08 if k_ > 1 else 0)), (w / 2 * k_, z0 - (.08 if k_ > 1 else 0))] + [(w / 2 * k_ * math.cos(a), z0 + h + w / 2 * k_ * math.sin(a)) for a in np.linspace(0, math.pi, 8)]
        q = [P_(u, v, d) for u, v in pt]
        ot = (osa == "y" and sg < 0) or (osa == "x" and sg > 0)
        o.poly(q if ot else q[::-1], m_)


FY = KOSY + .9 - VW / 2
oblouk_okno(ko, KOSX, FY, 5.75, .80, 1.05, um("v_zvonice", "#1B2440"), OKR)
ko.ball((KOSX, FY - .02, 6.35), (.26, .12, .26), MOS, 1)
oblouk_okno(ko, KOSX, FY, 2.95, .62, .75, SVK, OKR)
for y in (3.2, 5.3, 7.4, 9.5):
    for sg in (-1, 1):
        oblouk_okno(ko, KOSX + sg * LW / 2, KOSY + y, 1.5, .80, 1.45, SVK, OKR, "x", sg)
for sg in (-1, 1):
    oblouk_okno(ko, KOSX + sg * 1.95, KOSY + 1.8, 1.7, .52, 1.1, SVK, OKR)
oblouk_okno(ko, KOSX, FY - .02, .12, 1.25, 1.55, um("v_portal", "#FFC66E", em=2.2), OKR)
for sg in (-1, 1):                                             # otevřené dveře
    ko.box((KOSX + sg * .86, FY - .36, .95), (.09, .62, 1.75), um("v_dvere", "#6B3A24"), rz=sg * 14)
ko.box((KOSX, FY - .55, .07), (2.3, 1.1, .14), um("v_kamen", "#8D8B8F")).box((KOSX, FY - .95, .03), (2.7, .6, .10), SV[1])
for sg in (-1, 1):                                             # stromky u vchodu
    smrk(ko, KOSX + sg * 1.9, FY - .7, 1.7, True)
HV = (KOSX, FY, 7.62)                                          # hodiny na věži: těsně před půlnocí
ko.cyl((HV[0], HV[1] - .02, HV[2]), (HV[0], HV[1] - .10, HV[2]), .74, .74, OKR, 24).cyl((HV[0], HV[1] - .10, HV[2]), (HV[0], HV[1] - .13, HV[2]), .64, .64, um("v_cifernik", "#FFE9B8", em=1.3), 24)
for i in range(12):
    a = 2 * math.pi * i / 12
    ko.box((HV[0] + .53 * math.sin(a), HV[1] - .14, HV[2] + .53 * math.cos(a)), (.05, .03, .14), TMA, ry=math.degrees(a))
ko.done()
RUV = [Obj("V_rucicka").box((0, 0, d / 2 - .04), (s, .03, d), TMA).done() for s, d in ((.075, .36), (.05, .54))]



def hodiny_vez(h):
    for o, a, d in zip(RUV, (h / 12, h % 1), (.17, .20)):
        o.matrix_world = Matrix.Translation((HV[0], HV[1] - d, HV[2])) @ Ry(360 * a).to_4x4()


for i, (x, y, a, w, h, fs, st_) in enumerate(((-6.6, 9.5, 90, 6.6, 3.3, 4, True), (6.9, 10.5, -90, 7.0, 3.4, 2, False), (-6.4, 1.5, 90, 6.4, 3.2, 2, True), (6.6, 2.4, -90, 6.6, 3.3, 5, True), (-7.6, 17.5, 60, 6.4, 3.4, 0, False), (8.0, 18.5, -60, 6.6, 3.4, 4, True), (-6.8, -6.0, 90, 6.4, 3.3, 3, False), (6.9, -5.6, -90, 6.4, 3.3, 1, True))):
    o_ = Obj(f"V_dum{i}")
    dum(o_, 0, w, 1, h, fs, .9, st_, i % 3, .85, 4.6)
    o_ = o_.done()
    o_.matrix_world = Matrix.Translation((x, y, .05)) @ Rz(a).to_4x4() @ Matrix.Translation((0, -6.9, 0))
d_ = Obj("V_doplnky")
for x, y, v in ((-3.4, 13.0, 2.6), (3.6, 13.4, 2.9), (-4.2, 5.6, 2.2), (4.0, 6.4, 2.0), (-10, 13, 3.6), (10.5, 14, 3.8), (-9, 22, 4.6), (9.5, 24, 4.8), (-13, 20, 5), (13, 20, 5), (3.6, -2.6, 2.1), (-3.7, -3.0, 2.4)):
    smrk(d_, x, y, v, abs(x) < 5 and y > 0)
for i in range(16):                                            # les na obzoru
    smrk(d_, -19 + i * 2.5 + random.uniform(-.6, .6), 28 + random.uniform(-1, 1), random.uniform(4, 6.5))
for i, (x, y) in enumerate(((-1.55, 8.6), (1.75, 4.2), (-1.6, -.4), (1.7, -4.6))):
    o_ = Obj(f"V_lucerna{i}")
    lucerna(o_, 0, 0, 1)
    o_.done().matrix_world = Matrix.Translation((x + cesta(y), y, .10)) @ Rz(90 if x < 0 else -90).to_4x4()
sx, sy = 2.35, 6.6                                             # sněhulák
d_.ball((sx, sy, .62), (.42, .42, .38), SV[0]).ball((sx, sy, 1.18), (.31, .31, .28), SV[0]).ball((sx, sy, 1.60), (.22, .22, .21), SV[0]).cyl((sx - .02, sy - .18, 1.60), (sx - .08, sy - .46, 1.57), .035, .004, BAREV[0], 6).cyl((sx, sy, 1.76), (sx, sy, 1.80), .25, .25, TMA, 8).cyl((sx, sy, 1.80), (sx, sy, 2.08), .17, .16, TMA, 8)
for a in (-.08, .07):
    d_.ball((sx + a, sy - .19, 1.67), (.028,) * 3, TMA, 1)
d_.done()
KUZV = []
for x, y in ((-1.55, 8.6), (1.75, 4.2), (-1.6, -.4), (1.7, -4.6)):
    k_ = paprsky("V_kuzel", 2.75, .12, 1.15, "#FFC57A", .16)
    xx = x + cesta(y) + (.45 if x < 0 else -.45)
    k_.location = (xx, y, 3.08)
    KUZV.append(k_)
    lampa("V_lucerna_sv", "POINT", (xx, y, 2.9), (0, 0, 0), 42, "#FFB765", shadow_soft_size=.10)
LIDI = []                                                      # sousedé s lucernami míří do kostela
for i, (c1, c2, v) in enumerate((("#3A3046", "#8E2437", 1.), ("#2A3F52", "#2C7A55", .94), ("#4A3A30", "#C7B38B", 1.04), ("#33344E", "#C4303C", .62), ("#403048", "#D9B25A", .97))):
    o_ = Obj(f"V_soused{i}")
    K1, K2, PL = um("v_kab" + c1, c1), um("v_cep" + c2, c2), um("v_plet", "#C99B7E")
    for sg in (-1, 1):
        o_.cyl((sg * .08 * v, 0, 0), (sg * .08 * v, 0, .45 * v), .055 * v, .06 * v, TMA, 6)
    o_.cyl((0, 0, .38 * v), (0, 0, 1.36 * v), .25 * v, .13 * v, K1, 9).ball((0, 0, 1.52 * v), (.125 * v, .135 * v, .15 * v), PL, 2).cyl((0, 0, 1.36 * v), (0, 0, 1.44 * v), .15 * v, .13 * v, K2, 9).cyl((0, .01, 1.56 * v), (0, .01, 1.72 * v), .15 * v, .10 * v, K2, 9).ball((0, .01, 1.74 * v), (.05 * v,) * 3, K2, 1)
    o_.cyl((.17 * v, 0, 1.25 * v), (.27 * v, -.16, .95 * v), .05 * v, .045 * v, K1, 6).cyl((-.17 * v, 0, 1.25 * v), (-.24 * v, .02, .80 * v), .05 * v, .045 * v, K1, 6)
    o_.box((.27 * v, -.18, .78 * v), (.10, .10, .13), PLAM).box((.27 * v, -.18, .86 * v), (.13, .13, .03), TMA).box((.27 * v, -.18, .70 * v), (.13, .13, .03), TMA)
    LIDI.append(obrys(o_.done(), .006))
# obloha: kopule s přechodem, hvězdy, měsíc
nb = Obj("V_obloha").ball((0, 8, 0), (60, 60, 45), mat("v_obloha", "#0B1320", em=1.), 3).done()
m = nb.data.materials[0]
nt = m.node_tree
tc, sp, cr = (nt.nodes.new("ShaderNode" + x) for x in ("NewGeometry", "SeparateXYZ", "ValToRGB"))
nt.links.new(tc.outputs["Position"], sp.inputs[0])
dv = nt.nodes.new("ShaderNodeMath")
dv.operation, dv.inputs[1].default_value = "DIVIDE", 45.
nt.links.new(sp.outputs["Z"], dv.inputs[0]), nt.links.new(dv.outputs[0], cr.inputs[0])
e = cr.color_ramp.elements
e[0].color, e[1].color = srgb("#3A5F9E"), srgb("#070D1C")
e.new(.16).color, e.new(.42).color = srgb("#1D3A70"), srgb("#0F1F42")
nt.links.new(cr.outputs[0], bsdf(m).inputs["Emission Color"])
bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
hz = Obj("V_hvezdy")
for i in range(260):
    a, b_ = random.uniform(0, 6.283), random.uniform(.10, 1.35)
    q = V((math.cos(a) * math.cos(b_), math.sin(a) * math.cos(b_), math.sin(b_))) * 40 + V((0, 8, 0))
    hz.ball(q, (random.uniform(.03, .10),) * 3, mat("v_hvezda", "#DDE8FF", em=2.6), 1)
hz.ball((-13, 33, 24), (2.2, .4, 2.2), mat("v_mesic", "#F2F6FF", em=3.2), 3)
hz = hz.done()
for o_ in (nb, hz):
    o_.visible_shadow = o_.visible_diffuse = o_.visible_glossy = False
SNIH_V = Roj("V_snezeni", 420, mat("v_vlocka", "#FFFFFF", em=.9))
g0 = rn.random((420, 6))
L_MSV = lampa("V_mesic_sv", "SUN", (0, 0, 9), (6, -5, 0), 1.1, "#8FB2FF", angle=.05)
L_KOS = lampa("V_kostel_sv", "AREA", (KOSX, FY - .35, 1.2), (KOSX, FY - 5, .4), 130, "#FFB765", size=1.3)
L_VEZ = lampa("V_vez_sv", "SPOT", (KOSX - 3.2, FY - 6, .6), (KOSX, FY, 8.2), 900, "#FFC98A", spot_size=rad(46), spot_blend=.9, shadow_soft_size=.3)
L_VEZ2 = lampa("V_vez_sv2", "SPOT", (KOSX + 4.0, FY - 5, .6), (KOSX, FY, 5.0), 420, "#FFB46A", spot_size=rad(52), spot_blend=.9, shadow_soft_size=.3)
L_PRED = lampa("V_pred", "AREA", (0, 0, 0), (0, 1, 0), 0, "#FFC890", size=1.2)
VESNICE = konec_mista([o_ for o_ in LIDI])
LUCE = []                                                      # lucerny do ruky (dvě) i se světlem
for i in range(2):
    o_ = Obj(f"Lucerna{i}").box((0, 0, -.16), (.085, .085, .12), PLAM).box((0, 0, -.09), (.12, .12, .022), TMA).box((0, 0, -.225), (.12, .12, .022), TMA).cyl((0, 0, -.08), (0, 0, -.045), .05, .02, TMA, 6)
    for a in range(4):
        q = Rz(45 + 90 * a) @ V((.068, 0, 0))
        o_.cyl((q.x, q.y, -.225), (q.x, q.y, -.09), .007, .007, TMA, 4)
    for a in range(8):
        w0, w1 = math.pi * a / 8, math.pi * (a + 1) / 8
        o_.cyl((.045 * math.cos(w0), 0, -.045 + .045 * math.sin(w0)), (.045 * math.cos(w1), 0, -.045 + .045 * math.sin(w1)), .005, .005, TMA, 4)
    LUCE.append((o_.done(), lampa(f"Lucerna_sv{i}", "POINT", (0, 0, 0), (0, 0, 0), 9, "#FFB25A", shadow_soft_size=.05)))
# myšlenková bublina s mísou salátu
BUB = Obj("Bublina")
OBL = mat("bublina", "#F4F8FF", em=.55)
for x, zz, r_ in ((0, 0, .27), (-.22, -.03, .19), (.22, -.02, .20), (-.11, .13, .19), (.12, .14, .18), (0, -.13, .18)):
    BUB.ball((x, .10, zz), (r_, .05, r_ * .82), OBL, 2)
BUB = BUB.done()
BUB.visible_shadow = False
BUBK = [Obj("Bublinka").ball((0, 0, 0), (r_, r_ * .4, r_ * .9), OBL, 2).done() for r_ in (.060, .036)]
PARY = [zare(f"Para{i}", "#DCE8FF", 0, 1.6) for i in range(3)]
REKV_V = konec_mista() + LIDI

# ============================================================================ svět a přepínání míst
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
sc.cycles.use_light_tree = False
sc.cycles.denoising_prefilter, sc.cycles.transparent_max_bounces = "ACCURATE", 12
sc.view_settings.view_transform, sc.view_settings.exposure = "ACES 1.3", .8      # 12 ACES
SKUPINA = {h: [h.body, h.face] for h in (JK, JP, JZ, MK, MZ, A)}
SKUPINA[JP].append(O["Jarpos_pyzamo_cepice"])
KOCOUR = (NOCNI, MASKA, SALA, SANTA, MISA_C)


def jeviste(co, herci, rekvizity=(), kocka=(), z_lednice=False):
    """Zapne místo, herce, rekvizity a kočičí doplňky; vše ostatní skryje."""
    for k_, L in (("K", POKOJ_K), ("V", VESNICE)):
        for o in L:
            o.hide_render = k_ != co or (z_lednice and o in HORNI)
    for h_, L in SKUPINA.items():
        for o in L:
            o.hide_render = h_ not in herci
    vid = set(rekvizity) | (set(kocka) if A in herci else set())
    for o in REKV_K + REKV_V:
        o.hide_render = o not in vid
    for o in KOCOUR:
        o.hide_render = o not in vid
    if co == "K":                                              # do obličejů svítí lednice zezadu od kamery, jinak před dvířky
        L_LEDV.location = (.50, 1.40, 1.40) if z_lednice else (.50, .90, .95)
        if z_lednice:
            L_LED.data.energy *= .15
            L_LEDV.data.energy *= .85
    WB.inputs[0].default_value, WB.inputs[1].default_value = (srgb("#2B4A9A"), .10) if co == "K" else (srgb("#3A5DB0"), .30)
