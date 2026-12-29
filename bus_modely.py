"""
Vozidla a věci pro film „Ujíždí mi autobus!“: projíždějící auta, autobusy, skateboard a batohy. Všechno, co jezdí, má kostru.
Uloží postavy/<jméno>/<jméno>.blend a .glb.     Spuštění:  blender -b --factory-startup -P bus_modely.py -- jméno …
Osy: jede se k −Y, vpravo je −X, rozměry v metrech; s = vzdálenost od předního nárazníku. Tvary podle fotek a modelů z internetu, bez značek.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stavba_modely import *          # noqa: E402,F403 – jadro3d, uloz, BVHTree
from jadro3d import sklo                   # noqa: E402 – taxi_modely má vlastní sklo() pro vůz
from stavba_modely import obrys_material          # noqa: E402

SKL, RAM, CHR, GUM = mat("auto_sklo", "#0F1726", .06), mat("auto_ramek", "#14161B", .45), mat("auto_chrom", "#C9CFDA", .22, metal=.7), mat("auto_guma", "#1A1B20", .85)
PLA, DISK, DISK2 = mat("auto_plast", "#1E2127", .6), mat("auto_disk", "#B9C0CC", .3, metal=.5), mat("auto_disk_tm", "#2A2D35", .6)
PAR, BIK, BLI = mat("auto_parabola", "#8C96A6", .15, metal=.4), mat("auto_svetlo", "#FFF0CC", em=14), mat("auto_blinkr", "#FF9A2E", .3, em=.8)
ZAC_, ZAJ, ZAB = mat("auto_zadni", "#A3141A", .2, em=.9), mat("auto_zadni_svit", "#FF3B2A", em=6), mat("auto_zadni_bila", "#F3DDD6", .2, em=.35)
ZNA, ZNM, ZNC = mat("auto_znacka", "#F2F3EE", .5), mat("auto_znacka_eu", "#1C4DA8", .5), mat("auto_znacka_pis", "#15171C", .6)


# ============================================================================ kostra: tuhé díly visí na kostech
def kostra(N, kosti, dily):
    """kosti = {jméno: (počátek, směr, rodič)}, dily = {kost: [objekty]}; díl zůstane tam, kde stojí."""
    ad = bpy.data.armatures.new(N + "_Kostra")
    a = bpy.data.objects.new(N + "_Kostra", ad)
    sc.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    for j, (p, d, r_) in kosti.items():
        b = ad.edit_bones.new(j)
        b.head, b.tail = V(p), V(p) + V(d)
        b.parent = ad.edit_bones[r_] if r_ else None
    bpy.ops.object.mode_set(mode="OBJECT")
    for j, oo in dily.items():
        b = ad.bones[j]
        for o in oo:
            o.parent, o.parent_type, o.parent_bone = a, "BONE", j
            o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    return [a] + [o for oo in dily.values() for o in oo]


def text(o, txt, vel, M, m, na=lambda p: p):
    """Písmo jako plošky přímo v síti stavěného tvaru; na = kam se každý bod přitiskne."""
    t = napis("t", txt, vel, (0, 0, 0), m, (0, 0, 0))
    t.data.extrude, t.data.resolution_u = 0, 2
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in me.polygons:
        o.poly([na(M @ me.vertices[i].co) for i in p.vertices], m)
    bpy.data.objects.remove(t)


# ============================================================================ kolo autobusu
def kolo(N, R, n, sir=.21):
    """Kolo s osou X, vzhled ven je +X; n = počet paprsků (0 = poklice, −1 = plechový disk)."""
    o = Obj(N)
    o.cyl((-sir / 2, 0, 0), (sir / 2, 0, 0), R, R, GUM, 20)
    for sg in (-1, 1):
        o.cyl((sg * sir / 2, 0, 0), (sg * (sir / 2 + .012), 0, 0), R * .96, R * .80, GUM, 20)
    x = sir / 2 + .012
    o.cyl((x - .02, 0, 0), (x + .004, 0, 0), R * .74, R * .72, DISK if n < 1 else DISK2, 20)
    b = lambda r0, r1, w, a, m, h=.022: o.box((x + .012, (r0 + r1) / 2 * R * math.sin(a), (r0 + r1) / 2 * R * math.cos(a)), (h, w, (r1 - r0) * R), m, rx=-math.degrees(a))
    if n > 0:
        for i in range(n):
            b(.12, .71, .034 if n > 11 else .040 if n > 9 else .058 if n > 6 else .085, 2 * math.pi * i / n + (.12 * (-1) ** i if n == 10 else 0), DISK)
        for i in range(20):
            b(.69, .76, 2 * math.pi * R * .75 / 20, 2 * math.pi * i / 20, DISK, .016)
    else:
        for i in range(10):
            b(.44, .60, .030, 2 * math.pi * i / 10, DISK2, .010)
    if n == -2:                                                   # autobus: matice kolem náboje
        for i in range(10):
            b(.24, .32, .035, 2 * math.pi * (i + .5) / 10, CHR, .060)
    return o.cyl((x, 0, 0), (x + .034, 0, 0), R * .17, R * .13, DISK, 10).done()


# ============================================================================ autobus: skutečná okna, vnitřek, skládací dveře
BL, BW, BR, PODL = 8.6, 1.25, .48, .85                            # délka, půl šířky, poloměr kola, výška podlahy
BOSY, BDV = (2.35, 6.35), ((.55, 1.65), (4.20, 5.30))            # nápravy, dveře (vpravo)
BOK_L = [(.50, 1.62), (1.76, 2.84), (2.96, 4.04), (4.16, 5.28), (5.40, 6.48), (6.60, 7.62), (7.74, 8.36)]
BOK_P = [(1.78, 2.86), (2.98, 4.06), (5.44, 6.48), (6.60, 7.62), (7.74, 8.36)]
OKN = (1.52, 2.52)                                                # spodek a vršek bočních oken


def bok_x(z):
    """Půl šířky skříně ve výšce z."""
    return float(np.interp(z, (.32, .50, 1.50, 2.55), (1.225, 1.25, 1.25, 1.205)))


def sedacka(o, x, y, m, m2, z=PODL):
    """Dvojsedák: x = střed, y = opěradlo vzadu."""
    for sg in (-1, 1):
        o.box((x + sg * .215, y - .20, z + .40), (.40, .42, .09), m).box((x + sg * .215, y + .03, z + .72), (.40, .08, .62), m, rx=-8)
        o.box((x + sg * .215, y + .012, z + .93), (.30, .075, .10), m2, rx=-8)
    o.box((x, y - .16, z + .19), (.10, .30, .36), RAM).cyl((x - .40, y + .075, z + 1.00), (x + .40, y + .075, z + 1.00), .014, .014, mat("bus_tyc", "#F2B92A", .4), 6)


def autobus(N="Bus_skolni"):
    CER_, KRE, LIN = mat("bus_dole", "#D8402F", .35), mat("bus_nahore", "#F3E3C3", .4), mat("bus_linka", "#F2B92A", .4)
    VN, VN2, PDL, TYC = mat("bus_vnitrek", "#E9DFCB", .7), mat("bus_vnitrek_dole", "#B9A98E", .7), mat("bus_podlaha", "#4A4F5C", .8), mat("bus_tyc", "#F2B92A", .4)
    SED, SED2 = mat("bus_sedak", "#2F6FA8", .85), mat("bus_sedak_sv", "#F2B92A", .85)
    SVI, LED, LEDP = mat("bus_zarivka", "#FFE9BE", em=5), mat("bus_led", "#FF8A12", em=1.5), mat("bus_led_pozadi", "#14110F", .4)
    SKLO, Y = sklo("bus_sklo", "#FFD9A0", .0, .06), lambda s: s - BL / 2
    K, I, D, G = Obj(N), Obj(N + "_vnitrek"), Obj(N + "_detaily"), Obj(N + "_skla")
    RA = BR + .07

    def spod(s):
        for c in BOSY:
            if abs(s - c) < RA:
                return max(.32, BR + math.sqrt(RA ** 2 - (s - c) ** 2))
        return .32
    # boky: svislé pruhy plechu s dírami pro okna a dveře
    for sg, okna, dv in ((1, BOK_L, ()), (-1, BOK_P, BDV)):
        S = sorted({.12, BL - .10} | {s for w in (*okna, *dv) for s in w} | {round(c + RA * math.sin(math.pi * (i / 10 - .5)), 4) for c in BOSY for i in range(11)})
        for a, b in zip(S, S[1:]):
            m_ = (a + b) / 2
            dira, dvr = any(p < m_ < q for p, q in okna), any(p < m_ < q for p, q in dv)
            Z = [(.32, .50, PLA), (.50, 1.36, CER_), (1.36, 1.42, LIN), (1.42, OKN[0], CER_), (*OKN, None if dira else KRE), (OKN[1], 2.55, KRE)]
            for z0, z1, m in Z:
                if m is None or dvr:
                    continue
                za, zb = max(z0, spod(a)), max(z0, spod(b))
                if za >= z1 and zb >= z1:
                    continue
                q = [(sg * bok_x(za), Y(a), min(za, z1)), (sg * bok_x(zb), Y(b), min(zb, z1)), (sg * bok_x(z1), Y(b), z1), (sg * bok_x(z1), Y(a), z1)]
                K.poly(q[::sg], m)
            if not dvr:                                           # vnitřní obložení
                for z0, z1 in ((1.10 if any(abs(m_ - c) < RA for c in BOSY) else PODL, OKN[0]),) + (() if dira else (OKN,)) + ((OKN[1], 2.60),):
                    q = [(sg * (bok_x(z) - .045), Y(s), z) for s, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
                    I.poly(q[::-sg], VN2 if z1 == OKN[0] else VN)
        for p, q in okna:                                         # rámy, skla, posuvné větračky
            for s_ in (p, q):
                D.box((sg * (bok_x(2.0) - .012), Y(s_), sum(OKN) / 2), (.055, .035, OKN[1] - OKN[0] + .04), RAM, ry=-sg * 2.4)
            for z in OKN:
                D.box((sg * (bok_x(z) - .012), Y((p + q) / 2), z), (.055, q - p + .035, .035), RAM)
            D.box((sg * (bok_x(2.24) - .008), Y((p + q) / 2), 2.24), (.040, q - p, .022), RAM)
            G.poly([(sg * (bok_x(z) - .010), Y(s), z) for s, z in ((p, OKN[0]), (q, OKN[0]), (q, OKN[1]), (p, OKN[1]))][::sg], SKLO)
        for p, q in dv:
            K.poly([(sg * bok_x(z), Y(s), z) for s, z in ((p, 2.55), (q, 2.55), (q, 2.548), (p, 2.548))][::sg], KRE)
    # střecha: oblouk od boku k boku, čela zaoblená
    OBL = [(1.205, 2.55), (1.185, 2.70), (1.09, 2.86), (.82, 2.95), (.42, 2.985), (0, 2.995)]
    OBL = OBL + [(-x, z) for x, z in OBL[-2::-1]]
    CELA = [(.0, .90, .34), (.04, .955, .16), (.12, 1., 0), (BL - .10, 1., 0), (BL - .03, .965, .10), (BL, .92, .24)]      # s, zúžení, o kolik je střecha níž
    R_ = [[(x * w, Y(s), z - (z - 2.50) * d) for x, z in OBL] for s, w, d in CELA]
    for a, b in zip(R_, R_[1:]):
        for i in range(len(OBL) - 1):
            K.poly([a[i], a[i + 1], b[i + 1], b[i]], KRE)
    for i in range(len(OBL) - 1):                                 # strop zevnitř
        q = [(OBL[j][0] * .955, Y(s), OBL[j][1] - .06) for j, s in ((i, .3), (i + 1, .3), (i + 1, BL - .15), (i, BL - .15))]
        I.poly(q[::-1], VN)
    # přední a zadní čelo: tři svislé pásy (roh, střed, roh)
    for kon, cs, mk, mn in ((1, ((.12, 1.), (.04, .955), (.0, .90)), CER_, KRE), (-1, ((BL - .10, 1.), (BL - .03, .965), (BL, .92)), CER_, KRE)):
        okz = (1.30, 2.44) if kon > 0 else (1.55, 2.42)
        for z0, z1, m in ((.32, .56, PLA), (.56, .62, CER_), (.62, .90, RAM if kon > 0 else CER_), (.90, 1.24, CER_), (1.24, okz[0], LIN if kon > 0 else CER_), (*okz, None), (okz[1], 2.50, KRE)):
            vrs = z1 == 2.50                                      # poslední pás končí až pod střechou
            pr = [((1.205 if vrs else bok_x((z0 + z1) / 2)) * w, Y(s), 2.55 - .05 * next(d for q, _, d in CELA if q == s) if vrs else z1) for s, w in cs]
            for i, (a, b) in enumerate(zip(pr, pr[1:])):
                for sg in (-1, 1):
                    mm = m or KRE
                    if m is None and kon > 0 and i == 1:
                        mm = RAM
                    q = [(sg * a[0], a[1], z0), (sg * b[0], b[1], z0), (sg * b[0], b[1], b[2]), (sg * a[0], a[1], a[2])]
                    K.poly(q[::-sg * kon], mm)
            x, y, _ = pr[-1]
            if vrs:                                               # čelo až k oblouku střechy
                K.poly(([(-x, y, z0), (x, y, z0)] + R_[0 if kon > 0 else -1])[::kon], m)
            elif m is not None:
                K.poly([(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)][::kon], m)
            elif kon > 0:                                         # dělené čelní sklo
                for sg in (-1, 1):
                    G.poly([(sg * .02, y + .004, z0), (sg * (x - .01), y + .004, z0), (sg * (x - .01), y + .004, z1), (sg * .02, y + .004, z1)][::sg], SKLO)
                D.box((0, y + .004, (z0 + z1) / 2), (.045, .03, z1 - z0), RAM)
                for z in (z0, z1):
                    D.box((0, y + .004, z), (2 * x, .03, .035), RAM)
            else:                                                 # zadní okno
                for sg in (-1, 1):
                    K.poly([(sg * .98, y, z0), (sg * x, y, z0), (sg * x, y, z1), (sg * .98, y, z1)][::-sg], KRE)
                    D.box((sg * .98, y - .004, (z0 + z1) / 2), (.04, .035, z1 - z0 + .04), RAM)
                for z in (z0, z1):
                    D.box((0, y - .004, z), (2.0, .035, .04), RAM)
                G.poly([(-.98, y - .004, z0), (.98, y - .004, z0), (.98, y - .004, z1), (-.98, y - .004, z1)][::-1], SKLO)
    y0, y1 = Y(0), Y(BL)
    # maska, světla, nárazníky, ukazatel linky
    for sg in (-1, 1):
        for x in (.62, .86):
            D.cyl((sg * x, y0 - .012, .76), (sg * x, y0 - .035, .76), .108, .102, CHR, 14).cyl((sg * x, y0 - .035, .76), (sg * x, y0 - .040, .76), .086, .084, BIK, 14)
        D.box((sg * 1.02, y0 + .010, .76), (.10, .05, .15), BLI, rz=-sg * 24)
        for i, (z, m) in enumerate(((1.16, BLI), (1.00, ZAJ), (.84, ZAC_), (.70, ZAB))):
            D.box((sg * 1.02, y1 + .008, z), (.17, .035, .13), m)
        D.box((sg * 1.02, y1 + .002, .93), (.215, .03, .64), RAM)
        D.box((sg * .60, y0 - .015, 1.62), (.018, .012, .52), RAM, ry=sg * 34).box((sg * .46, y0 - .012, 1.42), (.03, .03, .03), RAM)
        # zrcátka na ramenech
        D.cyl((sg * 1.10, y0 + .06, 2.42), (sg * 1.38, y0 - .16, 2.36), .018, .018, RAM, 6)
        D.box((sg * 1.40, y0 - .16, 2.10), (.20, .10, .44), RAM, rz=sg * 12).box((sg * 1.40, y0 - .108, 2.10), (.16, .006, .38), SKL, rz=sg * 12)
    D.box((0, y0 - .030, .44), (2.20, .10, .20), PLA).box((0, y1 + .030, .44), (2.20, .08, .20), PLA)
    D.box((0, y0 - .086, .44), (.53, .012, .12), ZNA).box((0, y1 + .010, 1.10), (.53, .012, .12), ZNA)
    text(D, "KUB 123", .105, Matrix.Translation((.0, y0 - .094, .438)) @ Rx(90).to_4x4(), ZNC)
    text(D, "KUB 123", .105, Matrix.Translation((.0, y1 + .018, 1.098)) @ (Rz(180) @ Rx(90)).to_4x4(), ZNC)
    for i in range(6):                                            # žebra motoru vzadu
        D.box((0, y1 + .006, .64 + i * .055), (1.35, .016, .022), RAM, rx=-20)
    D.box((0, y0 + .040, 2.665), (1.66, .10, .30), LEDP).box((0, y1 - .020, 2.62), (.62, .06, .24), LEDP)
    text(D, "123 ŠKOLA", .27, Matrix.Translation((0, y0 - .012, 2.66)) @ Rx(90).to_4x4(), LED)
    text(D, "123", .22, Matrix.Translation((0, y1 + .012, 2.615)) @ (Rz(180) @ Rx(90)).to_4x4(), LED)
    for sg, s in ((-1, 2.32), (1, 2.30)):                         # ukazatel z boku za sklem
        D.box((sg * (bok_x(2.4) - .055), Y(s), 2.385), (.03, .80, .22), LEDP)
        text(D, "123 ŠKOLA", .155, Matrix.Translation((sg * (bok_x(2.4) - .036), Y(s), 2.383)) @ (Rz(90 * sg) @ Rx(90)).to_4x4(), LED)
    # značka „děti“ vzadu
    DET = mat("bus_deti", "#FFC21A", .5)
    D.box((.66, y1 + .008, 1.36), (.34, .014, .34), RAM).box((.66, y1 + .014, 1.36), (.31, .012, .31), DET)
    for x, v in ((.72, 1.), (.60, .82)):
        z = 1.225
        D.ball((x, y1 + .022, z + .205 * v), (.028 * v, .004, .028 * v), RAM, 1).box((x, y1 + .022, z + .120 * v), (.055 * v, .006, .105 * v), RAM)
        for sg in (-1, 1):
            D.box((x + sg * .022 * v, y1 + .022, z + .035 * v), (.018 * v, .006, .085 * v), RAM, ry=sg * 16).box((x + sg * .038 * v, y1 + .022, z + .135 * v), (.014 * v, .006, .080 * v), RAM, ry=sg * -34)
    for s in (2.2, 6.2):                                          # střešní poklopy a sníh
        D.box((0, Y(s), 3.005), (.72, .72, .05), VN).box((0, Y(s), 3.032), (.62, .62, .02), VN2)
    rn = random.Random(4)
    for i in range(22):
        x, s = rn.uniform(-.75, .75), rn.uniform(.5, BL - .5)
        D.ball((x, Y(s), 2.965 - abs(x) * .06), (rn.uniform(.30, .50), rn.uniform(.45, .90), rn.uniform(.085, .13)), SN1, 1)
    # podlaha, podběhy, schody, sedačky, tyče, světla, kabina
    for a, b in ((.10, BDV[0][0]), (BDV[0][1], BDV[1][0]), (BDV[1][1], BL - .06)):
        I.box((0, Y((a + b) / 2), PODL - .03), (2.42, b - a, .06), PDL)
    for a, b in BDV:                                              # u dveří je podlaha jen vlevo, vpravo schody
        I.box((.37, Y((a + b) / 2), PODL - .03), (1.68, b - a, .06), PDL)
        for z, x in ((.36, -1.06), (.61, -.78)):
            I.box((x - .02, Y((a + b) / 2), z - .13), (.32, b - a, .24), PDL).box((x - .165, Y((a + b) / 2), z - .02), (.03, b - a, .05), TYC)
        I.poly([(-.48, Y(a), .60), (-.48, Y(b), .60), (-.48, Y(b), PODL), (-.48, Y(a), PODL)][::-1], VN2)
    for c in BOSY:
        for sg in (-1, 1):
            I.box((sg * .94, Y(c), 1.10), (.58, 2 * RA + .06, .03), RAM).box((sg * .66, Y(c), .72), (.03, 2 * RA + .06, .76), RAM)
            for d in (-1, 1):
                I.box((sg * .94, Y(c) + d * (RA + .02), .72), (.58, .03, .76), RAM)
    I.box((0, 0, .34), (2.3, BL - .3, .04), RAM)
    for i, s in enumerate((2.62, 3.42, 4.22, 5.02, 5.92, 6.72, 7.52)):
        sedacka(I, .74, Y(s), SED, SED2)
        if not any(p - .30 < s - .1 < q + .35 for p, q in BDV):
            sedacka(I, -.74, Y(s), SED, SED2)
    for x in (-.43, .43):
        sedacka(I, x * 1.72, Y(8.28), SED, SED2)
    for sg in (-1, 1):
        I.box((sg * .62, Y(4.4), 2.875), (.12, 7.0, .02), SVI)
        I.cyl((sg * .30, Y(1.9), 2.52), (sg * .30, Y(8.0), 2.52), .016, .016, TYC, 6)
        for s in (2.0, 3.8, 5.5, 7.2):
            I.cyl((sg * .30, Y(s), PODL), (sg * .30, Y(s), 2.88), .017, .017, TYC, 6)
    I.box((.62, Y(1.78), 1.45), (1.12, .035, 1.15), VN2)         # přepážka za řidičem
    I.box((0, Y(.315), 1.10), (2.2, .37, .50), RAM).box((.62, Y(.42), 1.36), (.80, .34, .05), PLA, rx=-14).box((.62, Y(.30), 1.44), (.46, .05, .13), LEDP, rx=-20)
    for dx, m in ((-.12, BLI), (0, BIK), (.12, SVI)):
        I.cyl((.62 + dx, Y(.326), 1.445), (.62 + dx, Y(.334), 1.448), .034, .034, m, 10)
    I.box((.62, Y(1.36), PODL + .42), (.50, .50, .12), RAM).box((.62, Y(1.62), PODL + .82), (.48, .10, .74), RAM, rx=-6).cyl((.62, Y(1.36), PODL), (.62, Y(1.36), PODL + .40), .09, .07, RAM, 8)
    V_ = Obj(N + "_volant")                                       # velký plochý volant
    O1, ND = V((.62, Y(.74), 1.62)), (Rx(24) @ V((0, 0, 1)))
    q_ = Rx(24)
    pr = [O1 + q_ @ V((.235 * math.cos(2 * math.pi * i / 18), .235 * math.sin(2 * math.pi * i / 18), 0)) for i in range(18)]
    for a, b in zip(pr, pr[1:] + pr[:1]):
        V_.cyl(a, b, .016, .016, RAM, 6)
    for w in (0, 120, 240):
        V_.cyl(O1, O1 + q_ @ Rz(w) @ V((0, .23, 0)), .013, .011, RAM, 5)
    V_.cyl(O1 - ND * .02, O1 + ND * .015, .055, .045, RAM, 10)
    I.cyl(O1 - ND * .02, O1 - ND * .62, .03, .03, RAM, 6)
    bmesh.ops.remove_doubles(K.bm, verts=K.bm.verts, dist=1e-3)
    bmesh.ops.dissolve_degenerate(K.bm, edges=K.bm.edges, dist=1e-4)
    K, I, D, G, V_ = obrys(K.done(), .012), I.done(), D.done(), G.done(), V_.done()
    G.visible_shadow = False
    # dveře: čtyři křídla, každé na svém krajním čepu
    dvere, kosti = {}, {"koren": ((0, 0, 0), (0, 0, .4), None), "karoserie": ((0, 0, .5), (0, .6, 0), "koren"), "volant": (tuple(O1), tuple(ND * .2), "karoserie")}
    for j, (a, b) in zip(("P", "S"), BDV):
        for n, s, sm in ((1, a, 1), (2, b, -1)):
            o, w = Obj(f"{N}_dvere_{j}{n}"), (b - a) / 2 - .012
            st = lambda u, z0, h, m, du=w, tl=.035: o.box((-bok_x(1.4) + .012, Y(s + sm * u), z0 + h / 2), (tl, du, h), m)
            st(w / 2, .40, .26, CER_), st(w / 2, .66, .035, RAM)
            for u in (.022, w - .022):
                st(u, .40, 2.13, RAM, .044, .042)
            for z in (.40, 2.49):
                st(w / 2, z, .045, RAM, w, .042)
            o.poly([(-bok_x(1.4) + .012, Y(s + sm * u), z) for u, z in ((.03, .69), (w - .03, .69), (w - .03, 2.49), (.03, 2.49))][::-sm], SKLO)
            o.cyl((-bok_x(1.4) + .070, Y(s + sm * (w - .10)), .95), (-bok_x(1.4) + .070, Y(s + sm * (w - .10)), 1.75), .014, .014, TYC, 6)
            dvere[f"dvere_{j}{n}"] = [o.done()]
            kosti[f"dvere_{j}{n}"] = ((-bok_x(1.4) + .012, Y(s), .40), (0, 0, .5), "karoserie")
    kola, w0 = {}, kolo(N + "_kolo", BR, -2, .27)
    for i, (j, sg, c) in enumerate((("kolo_PL", 1, BOSY[0]), ("kolo_PP", -1, BOSY[0]), ("kolo_ZL", 1, BOSY[1]), ("kolo_ZP", -1, BOSY[1]))):
        w = w0 if i == 0 else w0.copy()
        if i:
            sc.collection.objects.link(w)
        w.name, w.location, w.rotation_euler = f"{N}_{j}", (sg * 1.06, Y(c), BR), (0, 0, 0 if sg > 0 else math.pi)
        kola[j] = [w]
        n_ = "natoc_L" if j == "kolo_PL" else "natoc_P" if j == "kolo_PP" else "koren"
        if n_ != "koren":
            kosti[n_] = (tuple(w.location), (0, 0, .3), "koren")
        kosti[j] = (tuple(w.location), (sg * .3, 0, 0), n_)
    bpy.context.view_layer.update()
    ob = kostra(N, kosti, {"karoserie": [K, I, D, G], "volant": [V_], **dvere, **kola})
    ob[0]["polomer"], ob[0]["delka"], ob[0]["sirka"], ob[0]["svetlo"] = BR, BL, 2 * BW, [.74, Y(-.06), .76]
    uloz(N, ob)
    return ob


Bus_skolni = autobus


# ============================================================================ skateboard a batohy
def Skateboard():
    N, DES, POD, KOL = "Skateboard", mat("sk_deska", "#20B2AA", .5), mat("sk_grip", "#23252D", .95), mat("sk_kolecko", "#FF7A2B", .5)
    o = Obj(N)
    P = [(-.265, .052, .050), (-.225, .020, .066), (-.17, 0, .074), (.17, 0, .074), (.225, .020, .066), (.265, .052, .050)]      # y, zdvih, půl šířky
    for dz, m, kon in ((.012, POD, 1), (0, DES, -1)):
        for a, b in zip(P, P[1:]):
            o.poly([(-a[2], a[0], .078 + a[1] + dz), (a[2], a[0], .078 + a[1] + dz), (b[2], b[0], .078 + b[1] + dz), (-b[2], b[0], .078 + b[1] + dz)][::kon], m)
    H = [(-w, y, z) for y, z, w in P] + [(w, y, z) for y, z, w in P[::-1]]
    for a, b in zip(H, H[1:] + H[:1]):
        o.poly([(a[0], a[1], .078 + a[2]), (b[0], b[1], .078 + b[2]), (b[0], b[1], .090 + b[2]), (a[0], a[1], .090 + a[2])][::-1], DES)
    for y in (-.15, .15):
        o.box((0, y, .064), (.050, .055, .028), CHR).cyl((-.066, y, .040), (.066, y, .040), .008, .008, CHR, 6)
    TL = mat("sk_tlapka", "#FFE08A", .6)                          # kočičí tlapka naspodu
    o.ball((0, .035, .0765), (.034, .028, .003), TL, 1)
    for x, y in ((-.036, -.004), (-.013, -.024), (.013, -.024), (.036, -.004)):
        o.ball((x, y, .0765), (.012, .014, .003), TL, 1)
    o, kosti, dily = obrys(o.done(), .004), {"koren": ((0, 0, 0), (0, 0, .1), None), "deska": ((0, 0, .06), (0, .15, 0), "koren")}, {}
    for j, x, y in (("kolo_PL", .062, -.15), ("kolo_PP", -.062, -.15), ("kolo_ZL", .062, .15), ("kolo_ZP", -.062, .15)):
        w = Obj(f"{N}_{j}").cyl((x - .014, y, .040), (x + .014, y, .040), .029, .029, KOL, 12).cyl((x - .016, y, .040), (x + .016, y, .040), .012, .012, CHR, 6).box((x + math.copysign(.015, x), y, .056), (.004, .008, .010), TL).done()
        kosti[j], dily[j] = ((x, y, .040), (math.copysign(.05, x), 0, 0), "deska"), [w]
    a = kostra(N, kosti, {"deska": [o], **dily})
    a[0]["polomer"] = .029
    uloz(N, a)


def batoh(N, sir, hl, vys, barvy, kocici=False):
    """Školní batoh: hřbet je u roviny y = 0 a tělo jde k +y, spodek z = 0; popruhy vepředu mají vlastní kosti."""
    B1, B2, ZIP_, POP = (mat(f"{N.lower()}_{i}", b, .8) for i, b in enumerate(barvy))
    o = Obj(N)
    pr = [(0, .84, .86), (.06, 1., 1.), (.45, 1., 1.), (.78, .93, .92), (.95, .72, .70), (1., .40, .40)]                  # výška, šířka, hloubka (podíly)
    R = [[(x * sir / 2 * a, y * hl * b, z * vys) for x, y in ((-1, .0), (-1, .62), (-.72, 1.), (.72, 1.), (1, .62), (1, .0))] for z, a, b in pr]
    for a, b in zip(R, R[1:]):
        for i in range(6):
            o.poly([a[i], b[i], b[(i + 1) % 6], a[(i + 1) % 6]], B1)
    o.poly(R[0], B1), o.poly(R[-1][::-1], B1)
    bmesh.ops.remove_doubles(o.bm, verts=o.bm.verts, dist=1e-4)
    o.box((0, hl * 1.10, vys * .27), (sir * .74, hl * .34, vys * .40), B2).box((0, hl * 1.29, vys * .44), (sir * .70, .008, .010), ZIP_)      # přední kapsa se zipem
    o.box((0, hl * .74, vys * .80), (sir * .98, .008, .010), ZIP_, rx=30)
    for sg in (-1, 1):
        o.box((sg * sir * .53, hl * .42, vys * .22), (sir * .12, hl * .60, vys * .34), B2)
    o.box((sir * .30, hl * 1.31, vys * .34), (.010, .012, vys * .10), ZIP_)
    o.cyl((-sir * .13, hl * .20, vys * .985), (-sir * .08, hl * .20, vys * 1.10), .008, .008, POP, 5).cyl((-sir * .08, hl * .20, vys * 1.10), (sir * .08, hl * .20, vys * 1.10), .008, .008, POP, 5).cyl((sir * .08, hl * .20, vys * 1.10), (sir * .13, hl * .20, vys * .985), .008, .008, POP, 5)
    if kocici:                                                    # ouška a tvářička na kapse
        for sg in (-1, 1):
            o.cyl((sg * sir * .26, hl * .50, vys * .93), (sg * sir * .32, hl * .50, vys * 1.17), sir * .15, .002, B1, 4)
            o.ball((sg * sir * .15, hl * 1.29, vys * .32), (.007, .004, .010), RAM, 1)
        o.ball((0, hl * 1.29, vys * .25), (.007, .004, .005), mat("batoh_cumak", "#FF9BB0", .6), 1)
    else:                                                         # raketa a lahev v kapse
        o.ball((0, hl * 1.285, vys * .28), (.018, .006, .044), mat("batoh_raketa", "#F6F3EA", .7), 1).box((0, hl * 1.29, vys * .155), (.018, .006, .024), mat("batoh_ohen", "#FF7A2B", em=.4))
        for sg in (-1, 1):
            o.box((sg * .020, hl * 1.285, vys * .19), (.014, .006, .026), mat("batoh_kridlo", "#D8402F", .7), ry=sg * 20)
        o.cyl((sir * .55, hl * .42, vys * .30), (sir * .55, hl * .42, vys * .56), .026, .026, mat("batoh_lahev", "#7FD1E8", .2), 8).cyl((sir * .55, hl * .42, vys * .56), (sir * .55, hl * .42, vys * .62), .016, .014, ZIP_, 8)
    bmesh.ops.recalc_face_normals(o.bm, faces=list(o.bm.faces))
    o = obrys(o.done(), .0045 if sir > .2 else .003)
    kosti, dily = {"koren": ((0, 0, 0), (0, 0, vys), None)}, {"koren": [o]}
    for sg, st in ((1, "L"), (-1, "P")):                          # volné popruhy: oblouk před hřbetem
        q, x = Obj(f"{N}_popruh_{st}"), sg * sir * .27
        L_ = [(x, -.004, vys * .86), (x * 1.06, -vys * .13, vys * .80), (x * 1.12, -vys * .19, vys * .58), (x * 1.10, -vys * .14, vys * .32), (x * 1.05, -.004, vys * .12)]
        for a, b in zip(L_, L_[1:]):
            a, b = V(a), V(b)
            t = (b - a).normalized()
            n = V((1, 0, 0)).cross(t).normalized()
            w, h = sir * .085, .006
            c = [p + V((dx, 0, 0)) + n * dn for p in (a - t * .003, b + t * .003) for dx, dn in ((-w, -h), (w, -h), (w, h), (-w, h))]
            for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                q.poly([c[i] for i in f], POP)
        bmesh.ops.recalc_face_normals(q.bm, faces=list(q.bm.faces))
        q = q.done()
        kosti["popruh_" + st], dily["popruh_" + st] = ((x, 0, vys * .86), (0, -.08, 0), "koren"), [q]
    uloz(N, kostra(N, kosti, dily))


Batoh_kuba = lambda: batoh("Batoh_kuba", .255, .135, .335, ("#1E9BD7", "#1573A8", "#FFD23F", "#173B63"))
Batoh_arny = lambda: batoh("Batoh_arny", .125, .070, .140, ("#E0453A", "#B93028", "#FFD23F", "#5A1E1A"), True)


if __name__ == "__main__":
    obrys_material()
    for q_ in sys.argv[sys.argv.index("--") + 1:]:
        globals()[q_]()
