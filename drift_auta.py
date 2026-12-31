"""
Auta pro film „Driftování kousek od Ještědu“: zelené BMW E36 kupé s křídlem, růžová Mazda MX-5 (NA) s vyklápěcími světly a Pepův taxík V8. Low-poly, s kostrou.
Plášť E36 a Miaty je naměřený z volných 3D modelů (drift_auta.json, zdroje uvnitř), obrysy odečtené z výkresů; všechno ostatní je vlastní.
Posádky v autech nejsou, sedají si do nich živé postavy.     Spuštění:  blender -b --factory-startup -P drift_auta.py -- Auto_e36 Auto_miata Taxi_drift
Osy: jede se k −Y, vpravo je −X, metry.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_auta import *            # noqa: E402,F403

DATA.update({n: d for n, d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "drift_auta.json"))).items() if n[0] != "_"})
c_ = lambda q, *b: {"q": q, "body": [[list(p) for p in P] for P in b]}

DATA["Auto_e36"]["obrysy"] = {
    "celni": c_("S", [(0, 1.262), (.2, 1.275), (.4, 1.322), (.6, 1.395), (.69, 1.465), (.705, 1.50), (.525, 2.005), (.49, 2.015), (.3, 1.985), (0, 1.968)]),
    "zadni": c_("S", [(0, 3.35), (.25, 3.343), (.485, 3.318), (.578, 3.79), (.55, 3.83), (.4, 3.88), (.2, 3.91), (0, 3.918)]),
    "ram": c_("B", [(1.54, .868), (1.78, 1.02), (2.02, 1.18), (2.10, 1.218), (2.35, 1.252), (2.85, 1.256), (3.0, 1.24), (3.14, 1.205), (3.29, 1.125), (3.52, .998), (3.53, .95), (3.47, .925), (2.7, .885)]),
    "sklo1": c_("B", [(1.62, .892), (1.79, 1.00), (2.02, 1.155), (2.10, 1.195), (2.35, 1.232), (2.72, 1.236), (2.66, .905), (2.2, .888)]),
    "sklo2": c_("B", [(2.79, .912), (2.84, 1.232), (3.0, 1.218), (3.12, 1.185), (3.27, 1.105), (3.485, .985), (3.49, .955), (3.45, .942)]),
    "s_dvere": c_("B", [(1.455, .29), (1.455, .69), (1.47, .77), (1.54, .855)]), "s_dvere2": c_("B", [(2.595, .295), (2.65, .34), (2.69, .45), (2.715, .75), (2.70, .878)]), "s_prah": c_("B", [(1.455, .29), (2.595, .295)]),
    "s_kapota": c_("S", [(.67, .33), (.69, .45), (.712, .9), (.712, 1.42)]), "s_kapota2": c_("P", [(0, .652), (.40, .652), (.68, .65)]),
    "s_naraz": c_("P", [(0, .462), (.76, .462)]), "s_zad": c_("Z", [(0, .592), (.78, .59)]), "s_kufr": c_("S", [(0, 3.972), (.35, 3.955), (.53, 3.90), (.60, 3.96), (.61, 4.22)]),
    "s_kufr2": c_("Z", [(.02, .635), (.39, .635), (.41, .70), (.455, .80), (.51, .835), (.545, .90)]),
    "svetlo": c_("N", [(-.155, .522), (-.16, .635), (.13, .638), (.13, .522)]), "blinkr": c_("N", [(.136, .522), (.136, .638), (.20, .628), (.25, .598), (.282, .55), (.282, .522)]),
    "maska": c_("P", [(.012, .505), (.012, .61), (.035, .63), (.22, .63), (.25, .605), (.25, .515), (.235, .49), (.04, .485)]),
    "mriz": c_("P", [(0, .345), (.27, .345), (.30, .325), (.30, .235), (.27, .215), (0, .215)]), "vstup": c_("P", [(.42, .345), (.65, .345), (.68, .235), (.42, .225)]),
    "lista": c_("B", [(1.16, .425), (1.16, .462), (3.05, .518), (3.07, .485), (3.0, .468)]),
    "zad": c_("M", [(-.135, .668), (-.12, .76), (-.09, .82), (.12, .82), (.165, .79), (.195, .70), (.195, .668)]), "zad_b": c_("M", [(-.112, .775), (-.092, .815), (.12, .815), (.157, .787), (.168, .775)]),
    "difuzor": c_("Z", [(0, .325), (.60, .325), (.645, .435), (0, .435)]), "klika": c_("B", [(2.47, .752), (2.49, .782), (2.62, .787), (2.65, .768), (2.62, .748), (2.49, .742)])}

DATA["Auto_miata"]["obrysy"] = {
    "s_dvere": c_("B", [(1.465, .29), (1.43, .42), (1.42, .58), (1.44, .70), (1.49, .79)]), "s_dvere2": c_("B", [(2.47, .29), (2.53, .45), (2.565, .65), (2.56, .75), (2.54, .81)]), "s_prah": c_("B", [(1.465, .29), (2.47, .29)]),
    "s_kapota": c_("S", [(0, .19), (.25, .205), (.45, .225), (.62, .27), (.655, .4), (.67, .8), (.675, 1.2), (.685, 1.46)]), "s_naraz": c_("B", [(.285, .61), (.34, .55), (.37, .487), (.47, .482)]),
    "s_zad": c_("Z", [(0, .56), (.78, .556)]), "s_zad2": c_("B", [(3.45, .556), (3.80, .556)]), "s_kufr": c_("S", [(0, 3.30), (.40, 3.29), (.50, 3.33), (.53, 3.42), (.53, 3.78)]),
    "svetlo": c_("P", [(.345, .527), (.345, .565), (.36, .578), (.60, .576), (.615, .555), (.605, .532), (.58, .523)]), "blinkr": c_("N", [(.20, .420), (.20, .447), (.33, .447), (.33, .420)]),
    "mriz": c_("P", [(0, .375), (.30, .375), (.365, .35), (.36, .32), (.30, .285), (.2, .272), (0, .27)]),
    "zad": c_("M", [(-.165, .66), (-.17, .70), (-.145, .74), (-.09, .755), (.10, .753), (.17, .733), (.20, .69), (.195, .65), (.16, .618), (.10, .607), (-.10, .607), (-.145, .622)]),
    "zad_b": c_("M", [(.06, .615), (.06, .747), (.10, .746), (.165, .727), (.193, .69), (.188, .652), (.155, .623), (.10, .613)]),
    "klika": c_("B", [(2.36, .695), (2.37, .717), (2.48, .721), (2.50, .705), (2.48, .693)])}

BRO, BRO2, LEM = mat("drift_bronz", "#A8713A", .26, metal=.85), mat("drift_bronz_tm", "#5E3B1C", .4, metal=.7), mat("drift_lem", "#DDE2EA", .10, metal=.95)
BILA, KLEC, PASC, NEONR = mat("drift_bila", "#F3F1E8", .4), mat("drift_klec", "#C9CCD2", .35, metal=.4), mat("drift_popruh", "#D2342C", .7), mat("drift_neon", "#FF4FB4", em=9)
RAF_B, SED_C, CERV = mat("drift_rafek_b", "#EDE7DC", .22, metal=.25), povrch(mat("drift_sed_kour", "#8E2A34", .9), 55, barva=.15, relief=.3), mat("drift_cervena", "#C4302B", .35)
SVET, KRYT_K = svit("drift_svetlomet", "#FFF1CF", 15, "#FFC873"), sklo_vozu("drift_sklicko", "#F4F8FF", "#AFC6EE", .10)


# ============================================================================ společné díly
def trubky(o, body, r_, m, seg=7):
    for a, b in zip(body, body[1:]):
        o.cyl(a, b, r_, r_, m, seg)
    for p in body[1:-1]:
        o.ball(p, (r_, r_, r_), m, 1)


def na_bok(k, sg, s0, z0, ven=.008):
    """Bod nálepky (a, b) přitisknutý na levý (sg = 1) nebo pravý bok; čte se zvenku."""
    def f(p):
        q = k.bod("B", s0 + sg * p.x, z0 + p.y, ven)
        return V((sg * q.x, q.y, q.z))
    return f


def polep(k, q, P, jm):
    """Barevná fólie vyříznutá přímo v plechu; spáry, kliky a okna nechá být."""
    k.rezni(q, list(zip(P, P[1:] + P[:1])))
    o, ua, ub, d = k.P[q]
    i, f_ = k.cislo(jm), uvnitr(P)
    for f in k.bm.faces:
        if f[k.dil] == 0 and f.normal.dot(d) < -.04:
            c = f.calc_center_median()
            if f_((c - o).dot(ua), (c - o).dot(ub)):
                f[k.dil] = i


def blatnik(o, k, L, s, z, r0, r1, x1, m, nyty=CHR_, a0=-.04, a1=1.04, n=14):
    """Rozšířený lem blatníku na nýtech: od plechu (poloměr r1) k hraně nad kolem (r0, x1)."""
    A_ = [math.pi * (a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    for sg in (-1, 1):
        def b(a, r_, x=None):
            p = (s + r_ * math.cos(a), max(.19, z + r_ * math.sin(a)))
            q = k.bod("B", *p, .006) if x is None else V((x, p[0] - L / 2, p[1]))
            return V((sg * q.x, q.y, q.z))
        for a, c in zip(A_, A_[1:]):
            H = [[b(w, r1), b(w, (r0 + r1) / 2 + .012, x1 - .010), b(w, r0, x1), b(w, r0 - .004, x1 - .10)] for w in (a, c)]
            for i in range(3):
                q = [H[0][i], H[1][i], H[1][i + 1], H[0][i + 1]]
                o.poly(q[::sg], m if i < 2 else CER)
        for a in A_[1:-1:2]:
            p = b(a, r1 - .014)
            o.cyl(p, p + V((sg * .014, 0, .002)), .010, .007, nyty, 6)


def skorepina(o, x, y, z, m, m2, w=.46, sk=14):
    """Závodní sedačka: skořepina s bočnicemi, otvory pro pásy, vložka."""
    M = Matrix.Translation((x, y, z))
    o.box((x, y, z), (w, .50, .09), m, rx=5).box((x, y - .01, z + .045), (w * .66, .44, .04), m2, rx=5)
    for sg in (-1, 1):
        o.box((x + sg * (w / 2 - .02), y - .02, z + .07), (.055, .48, .13), m, rx=5)
    R = Rx(-sk)
    P_ = [(-.24, 0), (.24, 0), (.25, .22), (.22, .42), (.235, .56), (.15, .66), (.13, .83), (-.13, .83), (-.15, .66), (-.235, .56), (-.22, .42), (-.25, .22)]
    b = lambda a, h, d: M @ (V((0, .24, 0)) + R @ V((a * w / .50, d, h)))
    for d0, d1, mm in ((-.035, .035, m),):
        o.poly([b(a, h, d0) for a, h in P_], mm), o.poly([b(a, h, d1) for a, h in P_][::-1], mm)
        for (a, h), (a1, h1) in zip(P_, P_[1:] + P_[:1]):
            o.poly([b(a, h, d1), b(a1, h1, d1), b(a1, h1, d0), b(a, h, d0)], mm)
    for sg in (-1, 1):                                            # bočnice
        o.poly([b(sg * .25, .06, -.03), b(sg * .25, .50, -.03), b(sg * .225, .44, -.17), b(sg * .235, .10, -.17)][::sg], m), o.poly([b(sg * .23, .06, -.03), b(sg * .23, .50, -.03), b(sg * .215, .44, -.165), b(sg * .22, .10, -.165)][::-sg], m2)
        o.box(b(sg * .075, .60, -.038), (.05, .008, .045), CER, rx=-sk)
    o.poly([b(a * .62, h, -.040) for a, h in ((-.24, .02), (.24, .02), (.24, .54), (-.24, .54))], m2), o.poly([b(a, h, -.041) for a, h in ((-.10, .67), (.10, .67), (.095, .80), (-.095, .80))], m2)


def kabina(o, A, L, sed, sed2, knof):
    """Závodní vnitřek: palubka, skořepiny, tunel, řadička a svislá hydraulická ruční brzda."""
    Y, x, zd, s = lambda q: q - L / 2, A["sed_x"], A["sed_z"], A["sedadla"][0]
    s0, z0 = A["palubka"]
    for sg in (-1, 1):
        skorepina(o, sg * x, Y(s), zd, sed, sed2)
    w = A.get("pal_w", 1.36)
    o.box((0, Y(s0 - .22), z0 - .10), (w, .46, .20), PAL, rx=-6).box((0, Y(s0 - .02), z0 - .22), (w - .02, .12, .24), PAL, rx=14)
    o.box((x, Y(s0 - .06), z0 + .012), (.40, .20, .07), PAL, rx=-10).box((x, Y(s0 + .045), z0 - .035), (.28, .01, .085), PRI, rx=-16)
    o.box((0, Y(s0 + .035), z0 - .07), (.24, .02, .12), CER, rx=-12)
    for i in range(3):                                            # přídavné budíky uprostřed
        c = V(((i - 1) * .078, Y(s0 - .03), z0 + .045))
        o.cyl(c, c + V((0, .05, .004)), .036, .036, CER, 12).cyl(c + V((0, .05, .004)), c + V((0, .053, .004)), .030, .030, PRI, 12)
    o.box((0, Y(s0 + .60), zd - .06), (.20, 1.15, .24), PAL)
    o.cyl((0, Y(s0 + .30), zd + .05), (0, Y(s0 + .33), zd + .24), .012, .010, CHR_, 6).ball((0, Y(s0 + .335), zd + .255), (.028, .028, .032), knof, 1)
    o.box((.055, Y(s0 + .50), zd + .07), (.05, .16, .03), CER).cyl((.055, Y(s0 + .49), zd + .06), (.055, Y(s0 + .44), zd + .40), .011, .011, CHR_, 6).cyl((.055, Y(s0 + .455), zd + .30), (.055, Y(s0 + .437), zd + .42), .019, .019, knof, 8)


def volant_(N, k, L, M, kde, mm=CER):
    """Samostatný volant; střed ve vlastním počátku kosti, osa = natočená rovina věnce."""
    o, Mv = Obj(N), Matrix.Translation(kde) @ Rx(114).to_4x4()
    ve = lambda a, r_, h=0.: Mv @ V((r_ * math.cos(a), r_ * math.sin(a), h))
    for i in range(20):
        a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        o.cyl(ve(a, .175), ve(b, .175), .015, .015, PASC if i == 5 or i == 4 else mm, 6)
    for a in (rad(8), rad(172), -math.pi / 2):
        o.cyl(ve(a, .03, .035), ve(a, .168), .014, .012, STR, 5)
    o.cyl(ve(0, 0, .055), ve(0, 0, .005), .042, .050, CER, 10).cyl(ve(0, 0, .05), ve(0, 0, .22), .022, .022, CER, 6)
    return o.done()


# ============================================================================ BMW E36
def e36_navic(o, k, L):
    Y = lambda s: s - L / 2
    for sg in (-1, 1):
        for s, t in ((3.62, "JEŠTĚD DRIFT"), ):
            text(o, t, .055, Matrix(), BILA, na_bok(k, sg, 3.93, .70))
    c = k.bod("P", .001, .20, .002)
    o.box((0, c.y + .07, .150), (1.40, .16, .016), PLA_)          # přední lízátko
    for sg in (-1, 1):
        o.cyl((sg * .52, c.y + .012, .152), (sg * .52, c.y + .06, .225), .006, .006, CHR_, 5)
        o.box((sg * .815, 0 - .10, .165), (.05, 1.92, .030), PLA_)                                     # prahové lišty
    o.poly([(-.40, c.y - .004, .235), (-.34, c.y - .004, .235), (-.34, c.y - .018, .12), (-.40, c.y - .018, .12)], PASC)            # tažné oko
    for x in (-.52, -.40):                                         # výfuk 328i: dvě koncovky vlevo za řidičem jsou u nás vpravo, drift je drift
        o.cyl((x, Y(L - .40), .275), (x, Y(L + .012), .285), .040, .047, CHR_, 14).cyl((x, Y(L - .05), .284), (x, Y(L + .013), .285), .038, .040, SPA, 14)
    ZEL = bpy.data.materials["auto_e36_lak"]                       # křídlo na bronzových nohách
    pr = lambda s, z: V((0, Y(s), z))
    for sg in (-1, 1):
        for x, a, b in ((sg * .40, (4.02, .955), (4.20, 1.245)),):
            q = [V((x, Y(a[0]), a[1])), V((x, Y(a[0] + .15), a[1] - .002)), V((x, Y(b[0] + .10), b[1])), V((x, Y(b[0] - .03), b[1]))]
            for d in (-.009, .009):
                o.poly([p + V((d, 0, 0)) for p in q][::1 if d > 0 else -1], BRO)
            for u, v in zip(q, q[1:] + q[:1]):
                o.poly([u + V((-.009, 0, 0)), v + V((-.009, 0, 0)), v + V((.009, 0, 0)), u + V((.009, 0, 0))], BRO)
        q = [V((sg * .765, Y(s), z)) for s, z in ((4.06, 1.17), (4.42, 1.19), (4.44, 1.37), (4.16, 1.33))]      # koncové desky
        for d in (-.007, .007):
            o.poly([p + V((d, 0, 0)) for p in q][::1 if d > 0 else -1], ZEL)
        for u, v in zip(q, q[1:] + q[:1]):
            o.poly([u + V((-.007, 0, 0)), v + V((-.007, 0, 0)), v + V((.007, 0, 0)), u + V((.007, 0, 0))], BRO)
        o.box((sg * .72, Y(4.28), 1.265), (.002, .01, .01), CER)
    pf = [(4.10, 1.235), (4.14, 1.262), (4.24, 1.275), (4.36, 1.305), (4.40, 1.330), (4.37, 1.295), (4.25, 1.250), (4.14, 1.228)]
    for (a, b), (c, d) in zip(pf, pf[1:] + pf[:1]):
        o.poly([(-.76, Y(a), b), (.76, Y(a), b), (.76, Y(c), d), (-.76, Y(c), d)], PLA_)
    text(o, "KUBA A JARDA", .070, Matrix.Translation((0, Y(4.345), 1.3085)) @ Rx(17).to_4x4(), BILA)
    r_ = .019
    for sg in (-1, 1):                                             # klec
        trubky(o, [(sg * .60, Y(1.62), .34), (sg * .60, Y(1.66), .80), (sg * .49, Y(2.10), 1.185), (sg * .50, Y(2.80), 1.205), (sg * .58, Y(2.86), .80), (sg * .60, Y(2.86), .34)], r_, KLEC)
        trubky(o, [(sg * .50, Y(2.80), 1.195), (sg * .47, Y(3.55), .72)], r_, KLEC)
        trubky(o, [(sg * .60, Y(1.70), .62), (sg * .60, Y(2.86), .46)], r_, KLEC)
    trubky(o, [(-.50, Y(2.80), 1.205), (.50, Y(2.80), 1.205)], r_, KLEC), trubky(o, [(-.49, Y(2.10), 1.185), (.49, Y(2.10), 1.185)], r_, KLEC), trubky(o, [(-.58, Y(2.86), .80), (.58, Y(2.86), .80)], r_, KLEC)
    trubky(o, [(.50, Y(2.80), 1.19), (-.58, Y(2.86), .80)], r_, KLEC)
    o.box((0, Y(1.93 + .12), 1.165), (.24, .02, .06), CER, rx=10)


AUTA["Auto_e36"] = O_(barva="#084A2C", kov=.45, sul=.16, R=.315, sir=.235, nazev="E36 DRIFT", spz=(.408, .737), spz_ven=.022, ramecek=.016, lamely=(9, CER), mriz=(.030, None, .018), vstup=(.022, (0,), .030), stena="cerna",
    pruhy=[(.405, .442, "lista_c", 0, .435, .008), (.512, .572, "lista_c", 3.84, 4.44, .008)], lista=PLA_, lampy=[("P", .405, .580, .054, "prsten_z"), ("P", .553, .580, .054, "prsten_z")], hl=.030,
    blinkr=mat("drift_blinkr", "#F0A03C", .2, metal=.2), sviti_vzadu=[("zled", "zad", (-1, 1, .690, .755)), ("zoranz", "zad_b", (-1, 1, .782, .808))], nika=[(0, .668), (.285, .668), (.285, .806), (0, .806)],
    zrcatka=(.745, .900, .885, .975, 1.62, 1.76), vyfuky=[], znak=(.215, .90), znak_m="#5FA4DD", vicko=(3.62, .76, .070), kolo=O_(rafek=.76, n=16, par=(.21, -.21), w=(.017, .014), x=.060, prohnuti=.004, m=BRO, tm=BRO2, lem=LEM, stred=BRO), trmen=TRC,
    zapust=-.030, brzda_sir=.03, sedadla=(2.28, 0), sed_x=.35, sed_z=.36, palubka=(1.70, .855), ridic=None, navic=[e36_navic], vnitrek=lambda o, A, L: kabina(o, A, L, CER, SED2, BRO),
    pohyblive={"volant": O_(kost=((.35, 1.885 - 4.433 / 2, .825), (0, 0, .2), "karoserie"), stavba=lambda N, k, L, M: volant_(N, k, L, M, (.35, 1.885 - L / 2, .825)))})


# ============================================================================ Mazda MX-5 NA
VIKO = (.385, .625, .245, .505)                                   # víko světlometu: x0, x1, s0, s1
KLOPENI = 37


def miata_rez(k, L):
    x0, x1, s0, s1 = VIKO
    k.vyrez("S", [(x0, s0 - .01), (x1 - .02, s0 + .015), (x1, s0 + .05), (x1, s1), (x0, s1)], "viko")
    k.posun(["viko"], (0, 0, -.17), "cerna")
    k.vyrez("S", [(0, 1.42), (.30, 1.44), (.50, 1.50), (.63, 1.62), (.655, 1.80), (.655, 2.60), (.62, 2.80), (.52, 2.93), (.30, 2.97), (0, 2.98)], "podlaha")
    k.posun(["podlaha"], lambda p: V((p.x * .985, p.y, .30)), "obloz")
    # ---- polep: fialový spodek s tyrkysovou linkou, tři škrábance od drápů, tlapka přes kapotu
    polep(k, "B", [(1.10, .16), (1.10, .33), (1.45, .275), (2.10, .250), (2.55, .30), (2.80, .44), (2.80, .16)], "folie_f"), polep(k, "B", [(1.10, .33), (1.10, .352), (1.45, .297), (2.10, .272), (2.55, .322), (2.80, .468), (2.80, .44), (2.55, .30), (2.10, .250), (1.45, .275)], "folie_t")
    for i in range(3):
        x, d = 2.16 + i * .145, i * .012
        f = lambda dx, w: [(x + dx, .385 + d), (x + dx + .10 + w, .50 + d), (x + dx + .235 + w, .64 + d), (x + dx + .40, .772), (x + dx + .19 - w, .655 + d), (x + dx + .07 - w, .52 + d)]
        polep(k, "B", f(0, .010), "folie_b"), polep(k, "B", f(.035, .012), "folie_f")
    kr = lambda a0, b0, ra, rb, n=16, u0=0, u1=2: [(a0 + ra * math.cos(math.pi * (u0 + (u1 - u0) * i / n)), b0 + rb * math.sin(math.pi * (u0 + (u1 - u0) * i / n))) for i in range(n + (u1 - u0 < 2))]
    polep(k, "S", [(0, .835)] + [(.17 * math.sin(math.pi * i / 12), 1.0 + (-.165 if i < 6 else -.13) * math.cos(math.pi * i / 12) * (1 if i < 6 else 1)) for i in range(1, 12)] + [(0, 1.13)], "folie_b")
    polep(k, "S", kr(.075, .735, .058, .080), "folie_b"), polep(k, "S", kr(.215, .815, .052, .074), "folie_b")


def miata_svetlo(sg):
    x0, x1, s0, s1 = VIKO

    def stavba(N, k, L, M):
        o, Rz_ = Obj(N), Rx(KLOPENI)
        c = pant(k, L)
        def b(u, w, ven=.004):                                    # bod víka
            x = x0 + .004 + (x1 - x0 - .008) * u
            q = k.bod("S", x, s0 + (.005 + .035 * max(0, u - .6)) + (s1 - s0 - .010) * w, ven)
            return V((x, q.y, q.z))
        G = [[b(i / 4, j / 3) for i in range(5)] for j in range(4)]
        for j in range(3):
            for i in range(4):
                o.poly([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], M["lak"])
        ot = lambda p: c + Rx(-KLOPENI) @ (p - c)                 # otevřená poloha: tam se staví krabička, pak se sklopí zpět
        zp = lambda p: c + Rz_ @ (p - c)
        P_, h = [ot(p) for p in G[0]], .150
        dol = [V((p.x, p.y + .012, P_[0].z - h)) for p in P_]
        for i in range(4):
            o.poly([zp(dol[i]), zp(dol[i + 1]), zp(P_[i + 1]), zp(P_[i])], CER)
        for i, sm in ((0, 1), (4, -1)):
            B_ = [ot(G[j][i]) for j in range(4)]
            q = [zp(p) for p in (dol[i], B_[0], B_[1], B_[2], B_[3])]
            o.poly(q if sm > 0 else q[::-1], M["lak"])
        s = V(((x0 + x1) / 2, min(p.y for p in P_) + .001, P_[0].z - h * .52))
        for r_, y, m in ((.071, -.012, CHR_), (.064, -.017, REF), (.050, -.021, SVET)):
            o.cyl(zp(s + V((0, .02, 0))), zp(s + V((0, y, 0))), r_, r_, m, 16)
        o.cyl(zp(s + V((0, -.021, 0))), zp(s + V((0, -.026, 0))), .064, .060, KRYT_K, 16)
        bmesh.ops.transform(o.bm, matrix=Matrix.Diagonal((sg, 1, 1, 1)), verts=o.bm.verts)
        if sg < 0:
            bmesh.ops.reverse_faces(o.bm, faces=o.bm.faces)
        return o.done()
    return stavba


def pant(k, L):
    return V(((VIKO[0] + VIKO[1]) / 2, VIKO[3] - L / 2, .690))


def miata_navic(o, k, L):
    Y, LAK = lambda s: s - L / 2, bpy.data.materials["auto_miata_lak"]
    # ---- čelní rám a sklo
    dol = [(0, 1.335, .853), (.25, 1.35, .851), (.45, 1.395, .846), (.60, 1.455, .836), (.685, 1.52, .822)]
    hor = [(0, 1.875, 1.180), (.22, 1.880, 1.178), (.40, 1.892, 1.170), (.51, 1.910, 1.155), (.565, 1.935, 1.130)]
    p = lambda q, sg: V((sg * q[0], Y(q[1]), q[2]))
    for sg in (-1, 1):
        for i in range(4):
            q = [p(dol[i], sg), p(dol[i + 1], sg), p(hor[i + 1], sg), p(hor[i], sg)]
            o.poly(q[::sg], OKN)
        trubky(o, [p(q, sg) for q in hor], .021, LAK), trubky(o, [p(q, sg) for q in dol], .012, SPA)
        trubky(o, [p(dol[4], sg), p(hor[4], sg)], .024, LAK)
        a, b, c = V((sg * .672, Y(1.60), .815)), V((sg * .580, Y(1.985), 1.115)), V((sg * .655, Y(1.93), .825))                      # trojúhelníkové okénko
        trubky(o, [a, b, c, a], .010, SPA), o.poly([a, b, c], OKN)
    o.box((0, Y(1.905), 1.125), (.21, .02, .055), CER, rx=10)
    n_ = V((0, -math.cos(rad(31)), math.sin(rad(59)))).normalized()                                          # pruh přes horní kraj skla
    M = Matrix.Translation(V((0, Y(1.775), 1.115)) + n_ * .012) @ Rx(31).to_4x4()
    for sg in (-1, 1):
        q = [p((0, 1.712, 1.077), sg), p((.42, 1.735, 1.067), sg), p((.545, 1.795, 1.030), sg), p(hor[4], sg), p(hor[2], sg), p(hor[0], sg)]
        o.poly([v + n_ * .004 for v in q][::sg], PASC)
    text(o, "MŇAU", .085, M, BILA)
    for xa, xb in ((.42, -.12), (-.14, -.60)):                    # stěrače
        o.cyl((xa, Y(1.352 + .10 * abs(xa) ** 2), .866), (xb, Y(1.40 + .16 * abs(xb)), .905 - .05 * abs(xb)), .009, .006, CER, 5)
    # ---- pevná střecha (hardtop) se zadním oknem; boční okna jsou stažená, ať je posádka vidět
    ST = [(1.885, 1.196, .560, 1.140), (2.02, 1.222, .585, 1.158), (2.25, 1.238, .598, 1.168), (2.48, 1.232, .600, 1.162), (2.68, 1.204, .592, 1.132)]
    R_ = [[(0, s, zc), (.30, s + .01, zc - .008), (w * .82, s + .02, zc - .026), (w, s + .03, ze), (w + .012, s + .03, ze - .030)] for s, zc, w, ze in ST]
    SKLO_Z = ([(0, 2.72, 1.190), (.25, 2.725, 1.182), (.45, 2.735, 1.160)], [(0, 3.075, .888), (.28, 3.06, .884), (.51, 3.01, .872)])
    for sg in (-1, 1):
        for A_, B_ in zip(R_, R_[1:]):
            for i in range(4):
                q = [p(A_[i], sg), p(A_[i + 1], sg), p(B_[i + 1], sg), p(B_[i], sg)]
                o.poly(q[::sg], LAK), o.poly([v - V((0, 0, .022)) for v in q][::-sg], SED)
        E_ = R_[-1]
        o.poly([p(E_[0], sg), p(E_[1], sg), p(E_[2], sg), p(SKLO_Z[0][2], sg), p(SKLO_Z[0][1], sg), p(SKLO_Z[0][0], sg)][::sg], LAK)
        for i in (0, 1):
            o.poly([p(SKLO_Z[0][i], sg), p(SKLO_Z[0][i + 1], sg), p(SKLO_Z[1][i + 1], sg), p(SKLO_Z[1][i], sg)][::sg], OKN)
        a, b, c, d = (p(q, sg) for q in (E_[4], (.700, 2.62, .822), (.690, 3.06, .848), SKLO_Z[1][2]))
        e = p(SKLO_Z[0][2], sg)
        o.poly([a, b, c][::sg], LAK), o.poly([a, c, d, e][::sg], LAK), o.poly([p(E_[2], sg), p(E_[3], sg), a, e][::sg], LAK)
        n_ = V((-sg * .020, -.004, 0))
        o.poly([a + n_, b + n_, c + n_][::-sg], SED), o.poly([a + n_, c + n_, d + n_, e + n_][::-sg], SED)
        trubky(o, [p(q, sg) for q in SKLO_Z[1]] + [e], .010, SPA), o.poly([p((0, 3.075, .888), sg), p((.28, 3.06, .884), sg), p((.51, 3.01, .872), sg), c, p((.40, 3.13, .858), sg), p((0, 3.16, .862), sg)][::sg], LAK)
        o.poly([p(q, sg) for q in ((.18, 2.45, 1.240), (.30, 2.45, 1.234), (.27, 2.72, 1.200), (.18, 2.72, 1.196))][::sg], SPA)
    o.box((0, Y(2.72), .56), (1.26, .05, .50), PAL)
    for sg in (-1, 1):
        trubky(o, [(sg * .50, Y(2.66), .34), (sg * .50, Y(2.66), 1.02), (sg * .42, Y(2.66), 1.10), (0, Y(2.66), 1.12)], .024, KLEC), trubky(o, [(sg * .47, Y(2.66), 1.04), (sg * .47, Y(2.93), .84)], .020, KLEC)
    trubky(o, [(-.50, Y(2.66), .84), (.50, Y(2.66), .84)], .020, KLEC)
    # ---- lehký tuning: přední lízátko, prahy, kačení ocásek, rovný výfuk, polep, neony
    N_ = [k.bod("P", x, .235, .012) for x in (.001, .20, .40, .55, .66)]
    for sg in (-1, 1):
        for a, b in zip(N_, N_[1:]):
            q = [V((sg * a.x, a.y - .035, .185)), V((sg * b.x, b.y - .035, .185)), V((sg * b.x, b.y + .06, .212)), V((sg * a.x, a.y + .06, .212))]
            w = [r_ + V((0, 0, -.018)) for r_ in q]
            o.poly(q[::sg], PLA_), o.poly(w[::-sg], PLA_), o.poly([w[0], w[1], q[1], q[0]][::sg], PLA_)
        o.box((sg * .775, Y(1.93), .165), (.05, 1.46, .032), PLA_)
        o.box((sg * .66, Y(1.93), .150), (.022, 1.40, .014), NEONR)
        text(o, "ARNY", .115, Matrix(), BILA, na_bok(k, sg, 1.90, .60)), text(o, "KOČIČÍ TUNING", .046, Matrix(), BILA, na_bok(k, sg, 1.90, .525))
        for i, (a, b, r_) in enumerate(((-.31, .02, .034), (-.36, .045, .014), (-.332, .066, .014), (-.292, .066, .014), (-.262, .045, .014))):      # tlapka
            f = na_bok(k, sg, 1.90, .60)
            o.poly([f(V((a + r_ * math.cos(2 * math.pi * j / 9), b - .02 + r_ * math.sin(2 * math.pi * j / 9)))) for j in range(9)], BILA)
    for s in (.40, 3.40):
        o.box((0, Y(s), .185), (.90, .022, .014), NEONR)
    T = [k.bod("S", x, 3.66, .002) for x in (.001, .16, .32, .45, .56)] + [V((.655, Y(3.62), .815))]
    zv, dl = (.125, .125, .120, .105, .075, .030), (.30, .30, .29, .27, .23, .16)                          # výrazný ducktail místo křídla
    for sg in (-1, 1):
        for i in range(5):
            A_, B_ = (V((sg * q.x, q.y, q.z)) for q in T[i:i + 2])
            C_, D_ = B_ + V((0, dl[i + 1], zv[i + 1])), A_ + V((0, dl[i], zv[i]))
            Am, Bm = A_ + V((0, dl[i] * .5, zv[i] * .32)), B_ + V((0, dl[i + 1] * .5, zv[i + 1] * .32))
            dn = V((0, -.012, -.030))
            for q in ([A_, B_, Bm, Am], [Am, Bm, C_, D_]):
                o.poly(q[::sg], LAK)
            o.poly([D_, C_, C_ + dn, D_ + dn][::sg], PLA_), o.poly([D_ + dn, C_ + dn, B_ + V((0, .06, -.02)), A_ + V((0, .06, -.02))][::sg], LAK)
    blatnik(o, k, L, .815, .30, .318, .405, .905, LAK, a0=.02, a1=.93), blatnik(o, k, L, 3.10, .30, .325, .415, .915, LAK, a0=.05, a1=.98)
    o.cyl((-.42, Y(L - .50), .235), (-.42, Y(L + .035), .285), .050, .064, CHR_, 16).cyl((-.42, Y(L - .06), .278), (-.42, Y(L + .036), .285), .050, .057, SPA, 16)
    c = k.bod("P", .001, .30)
    o.poly([(.44, c.y + .020, .335), (.50, c.y + .032, .335), (.50, c.y + .005, .205), (.44, c.y - .005, .205)], PASC)
    c = V((0, k.bod("P", .001, .47).y - .006, .47))
    o.cyl(c + V((0, .01, 0)), c, .030, .029, CHR_, 14)


_mz = .690
AUTA["Auto_miata"] = O_(barva="#F2388F", kov=.30, sul=.30, R=.290, sir=.240, nazev="MŇAU MX5", spz=(.437, .655), spz_ven=.03, ramecek=.016, mriz=(.026, (0,), .040), stena="cerna", hl=.022, otevrene=True,
    lampy=[("P", .415, .551, .020, "blinkr"), ("P", .535, .551, .020, "halogen")], blinkr=mat("drift_blinkr", "#F0A03C", .2, metal=.2), sviti_vzadu=[("zled", "zad", (-.15, .05, .625, .738))], zrcatka=(.795, .925, .825, .915, 1.86, 1.98), vyfuky=[],
    znak=(.11, .80), znak_r=.026, znak_m="#D9DEE6", spodek=.78, kolo=O_(rafek=.745, n=8, w=(.074, .060), x=.062, prohnuti=.010, m=RAF_B, tm=STR, lem=LEM, stred=PASC), trmen=TRC, zapust=-.058, brzda_sir=.0, sedadla=(2.22, 0), sed_x=.33, sed_z=.335, pal_w=1.22, palubka=(1.63, .835), ridic=None,
    rez=[miata_rez], navic=[miata_navic], dalsi={"viko": SPA, "podlaha": PAL, "obloz": SED_C, "folie_b": BILA, "folie_f": mat("drift_folie_f", "#5A2BA8", .3), "folie_t": mat("drift_folie_t", "#38D8E6", .3)}, vnitrek=lambda o, A, L: kabina(o, A, L, SED_C, BILA, NEONR),
    pohyblive={"volant": O_(kost=((.33, 1.815 - 3.975 / 2, .80), (0, 0, .2), "karoserie"), stavba=lambda N, k, L, M: volant_(N, k, L, M, (.33, 1.815 - L / 2, .80))),
               **{"svetlo_" + s: O_(kost=((sg * .505, VIKO[3] - 3.975 / 2, _mz), (0, 0, .2), "karoserie"), stavba=miata_svetlo(sg)) for s, sg in (("L", 1), ("P", -1))}})


# ============================================================================ Pepův taxík V8: starý dobrý taxík z „Taxi a kapr“, dva roky po večerech
def taxi_drift():
    import taxi_modely as tm                                      # noqa: F401 – konstanty (náprava, poloměr kola)
    nacti("Taxi")
    N, O, D90 = "Taxi_drift", bpy.data.objects, Rz(-90).to_4x4()
    bpy.context.view_layer.update()
    puv = [o for o in bpy.data.collections["Taxi"].objects if o.type in ("MESH", "FONT") and not o.name.startswith("Taxi_kolo") and o.name not in ("Taxi_z1", "Taxi_z2")]
    svety = {o: o.matrix_world.copy() for o in puv}
    NIZ, OB = -.055, []
    for o in puv:
        o.parent = None
        o.matrix_world = Matrix.Translation((0, 0, NIZ)) @ D90 @ svety[o]
        OB.append(o)
    R, sir, X, Yp, Yz, zk = .325, .28, .80, -tm.XP, -tm.XZ, .325
    ZLA, CERN, BILK = (bpy.data.materials[j] for j in ("taxi_lak", "taxi_karo_c", "taxi_karo_b"))
    bsdf(ZLA).inputs["Roughness"].default_value, bsdf(ZLA).inputs["Coat Weight"].default_value = .28, .7
    ORAZ, LITINA, HLINIK, OHEN = bpy.data.materials["int_oranz"], mat("drift_litina", "#C4552B", .45, metal=.3), mat("drift_hlinik", "#CDD3DC", .18, metal=.9), mat("drift_klapka", "#C22B22", .35)
    o = Obj(N + "_detaily")
    # ---- rozšířené blatníky na nýtech (vyztužená karoserie)
    for sg in (-1, 1):
        for c in (Yp, Yz):
            n = 12
            P_ = lambda a, r_, x: V((sg * x, c + r_ * math.cos(a), zk + .02 + r_ * math.sin(a)))
            A_ = [math.pi * (-.06 + 1.12 * i / n) for i in range(n + 1)]
            for a, b in zip(A_, A_[1:]):
                q = [P_(a, .485, .925), P_(b, .485, .925), P_(b, .405, 1.005), P_(a, .405, 1.005)]
                o.poly(q[::sg], PLA_)
                q = [P_(a, .405, 1.005), P_(b, .405, 1.005), P_(b, .395, .90), P_(a, .395, .90)]
                o.poly(q[::sg], CER)
            for a in A_[1::2]:
                p = P_(a, .462, .950)
                o.cyl(p, p + V((sg * .012, 0, .004)), .012, .008, CHR_, 6)
        # ---- osm rovných výfuků: čtyři na každé straně z blatníku
        for i in range(4):
            y = Yp + .56 + i * .115
            trubky(o, [(sg * .82, y - .03, .47), (sg * .95, y, .43), (sg * 1.0, y + .05, .32), (sg * 1.05, y + .15, .28)], .032, HLINIK, 8)
            o.cyl((sg * 1.05, y + .15, .28), (sg * 1.062, y + .178, .275), .036, .038, HLINIK, 10).cyl((sg * 1.050, y + .152, .28), (sg * 1.063, y + .180, .275), .028, .029, SPA, 10)
        o.box((sg * .90, .10, .205), (.06, 1.95, .04), PLA_)
    # ---- V8 s kompresorem trčí z kapoty
    zk_, yk = .985 + NIZ, -1.50
    o.box((0, yk, zk_ - .02), (.74, .72, .10), CER)
    for sg in (-1, 1):                                            # hlavy válců se žebry a svíčkami
        o.box((sg * .235, yk, zk_ + .055), (.17, .62, .10), LITINA, ry=sg * 28)
        for i in range(4):
            o.cyl((sg * .30, yk - .22 + i * .147, zk_ + .06), (sg * .345, yk - .22 + i * .147, zk_ + .035), .012, .010, PASC, 6)
        for i in range(7):
            o.box((sg * .250, yk - .24 + i * .08, zk_ + .108), (.13, .012, .012), HLINIK, ry=sg * 28)
    o.box((0, yk, zk_ + .16), (.26, .56, .16), HLINIK)
    for i in range(8):
        o.box((0, yk - .235 + i * .067, zk_ + .165), (.275, .018, .17), STR)
    o.cyl((0, yk - .30, zk_ + .16), (0, yk - .34, zk_ + .16), .075, .075, CER, 14).cyl((0, yk - .30, zk_ - .02), (0, yk - .34, zk_ - .02), .10, .10, CER, 14)
    for sg in (-1, 1):
        o.box((sg * .088, yk - .325, zk_ + .07), (.012, .035, .185), CER, ry=sg * 8)
    o.box((0, yk, zk_ + .265), (.30, .40, .05), CER)
    dol = [V((-.15, yk + .19, zk_ + .29)), V((.15, yk + .19, zk_ + .29)), V((.15, yk - .19, zk_ + .29)), V((-.15, yk - .19, zk_ + .29))]
    hor = [V((-.21, yk + .20, zk_ + .43)), V((.21, yk + .20, zk_ + .43)), V((.21, yk - .24, zk_ + .43)), V((-.21, yk - .24, zk_ + .43))]
    for i in (0, 1, 3):
        o.poly([dol[i], dol[(i + 1) % 4], hor[(i + 1) % 4], hor[i]][::-1], ORAZ)
    o.poly(hor, ORAZ), o.poly([dol[2], dol[3], hor[3], hor[2]][::-1], CER)
    for i in range(3):                                            # tři škrticí klapky, uchechtnou se při plynu
        x = (i - 1) * .118
        c = V((x, yk - .222, zk_ + .362))
        o.cyl(c, c + V((0, -.012, -.004)), .050, .050, CHR_, 14).cyl(c + V((0, -.010, -.003)), c + V((0, -.016, -.005)), .043, .043, OHEN, 14)
    # ---- křídlo se šachovnicí
    for sg in (-1, 1):
        o.box((sg * .52, 2.02, 1.13), (.022, .20, .42), CER, rx=-10)
        o.poly([(sg * .90, 1.86, 1.27), (sg * .90, 2.30, 1.27), (sg * .90, 2.32, 1.46), (sg * .90, 1.90, 1.42)], ORAZ), o.poly([(sg * .905, 1.86, 1.27), (sg * .905, 2.30, 1.27), (sg * .905, 2.32, 1.46), (sg * .905, 1.90, 1.42)][::-1], ORAZ)
    for i in range(18):
        for j in range(3):
            o.box((-.85 + i * .10, 1.97 + j * .115, 1.345 + .022 * j), (.10, .117, .018), CERN if (i + j) % 2 else BILK, rx=11)
    # ---- klec, ochranný rám s hákem, přídavná světla, tažný popruh
    for sg in (-1, 1):
        trubky(o, [(sg * .70, -.92, .30), (sg * .72, -.88, .90), (sg * .58, -.44, 1.60), (sg * .60, .28, 1.62), (sg * .74, .34, .95), (sg * .74, .34, .30)], .021, ORAZ)
        trubky(o, [(sg * .60, .28, 1.60), (sg * .62, 1.30, .90)], .021, ORAZ)
        trubky(o, [(sg * .42, -2.20, .30), (sg * .42, -2.40, .34), (sg * .42, -2.42, .72), (sg * .42, -2.24, .84)], .026, CHR_)
    trubky(o, [(-.60, .28, 1.62), (.60, .28, 1.62)], .021, ORAZ), trubky(o, [(-.58, -.44, 1.60), (.58, -.44, 1.60)], .021, ORAZ), trubky(o, [(-.60, .28, 1.60), (.74, .34, .95)], .021, ORAZ)
    trubky(o, [(-.42, -2.42, .72), (.42, -2.42, .72)], .026, CHR_), trubky(o, [(-.42, -2.42, .50), (.42, -2.42, .50)], .026, CHR_)
    for x in (-.24, .24):
        o.cyl((x, -2.36, .80), (x, -2.44, .80), .085, .095, CER, 16).cyl((x, -2.44, .80), (x, -2.448, .80), .085, .083, SVET, 16)
    b = [V((x, 2.33 + dy, z)) for x, dy, z in ((.30, 0, .33), (.30, .10, .31), (.30, .13, .25), (.30, .07, .21), (.30, .03, .24))]                       # hák vzadu
    trubky(o, b, .018, PASC)
    # ---- kbelík pro kapra na sedadle spolujezdce (připoutaný)
    kx, ky, kz = -.42, .0, .50 + NIZ
    KB, VODA = mat("drift_kbelik", "#3D7FD0", .45), mat("drift_voda", "#7FC6E8", .06)
    rot_ = [(.125, .0), (.165, .30), (.178, .305), (.178, .325), (.160, .325), (.158, .30)]
    n = 16
    for (r0, z0), (r1, z1) in zip(rot_, rot_[1:]):
        for i in range(n):
            a, b_ = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            o.poly([(kx + r0 * math.cos(a), ky + r0 * math.sin(a), kz + z0), (kx + r0 * math.cos(b_), ky + r0 * math.sin(b_), kz + z0), (kx + r1 * math.cos(b_), ky + r1 * math.sin(b_), kz + z1), (kx + r1 * math.cos(a), ky + r1 * math.sin(a), kz + z1)], KB)
    o.poly([(kx + .157 * math.cos(2 * math.pi * i / n), ky + .157 * math.sin(2 * math.pi * i / n), kz + .27) for i in range(n)], VODA)
    trubky(o, [(kx - .27, .26, kz + .60), (kx - .10, -.155, kz + .27), (kx + .20, -.10, kz + .04)], .014, PASC, 5)
    # ---- hydraulická ručka
    o.cyl((.055, -.30, .50), (.055, -.36, .86), .013, .013, CHR_, 6).cyl((.055, -.345, .78), (.055, -.365, .90), .024, .022, ORAZ, 8).box((.055, -.28, .50), (.06, .18, .05), CER)
    for y, sg, nm in ((-2.32, 1, "P"), (2.335, -1, "Z")):         # značky
        o.box((0, y, .40 + NIZ), (.54, .012, .13), CER)
        text(o, "KAPR V8", .092, Matrix.Translation((0, y - sg * .008, .40 + NIZ)) @ (Rz(0 if sg > 0 else 180) @ Rx(90)).to_4x4(), CERN)
        o.poly([(-.255 * sg, y - sg * .007, .345 + NIZ), (.255 * sg, y - sg * .007, .345 + NIZ), (.255 * sg, y - sg * .007, .455 + NIZ), (-.255 * sg, y - sg * .007, .455 + NIZ)], BILK)
    T_ = o.done()
    vol = O["Taxi_volant"]
    OB.remove(vol)
    kola, brz, w0 = {}, {}, rafek(N + "_kolo", R, sir, O_(rafek=.70, n=5, w=(.085, .070), x=.075, prohnuti=.012, m=CER, tm=PLA_, lem=LEM, stred=ZLA))
    for i, (j, sg, y) in enumerate((("PL", 1, Yp), ("PP", -1, Yp), ("ZL", 1, Yz), ("ZP", -1, Yz))):
        w = w0 if i == 0 else w0.copy()
        if i:
            sc.collection.objects.link(w)
        b = brzda(f"{N}_brzda_{j}", R, .06, TRC, i > 1)
        for q in (w, b):
            q.location, q.rotation_euler = (sg * X, y, R), (0, 0, 0 if sg > 0 else math.pi)
        w.name, kola[j], brz[j] = f"{N}_kolo_{j}", w, b
    bpy.context.view_layer.update()
    ven = lambda j: tuple(kola[j].location)
    kosti = {"koren": ((0, 0, 0), (0, 0, .3), None), "karoserie": ((0, 0, .32), (0, .4, 0), "koren"), "volant": (tuple(vol.matrix_world.translation), (0, 0, .2), "karoserie"), "natoc_L": (ven("PL"), (0, 0, .2), "koren"), "natoc_P": (ven("PP"), (0, 0, .2), "koren"),
             **{"kolo_" + j: (ven(j), (sg * .2, 0, 0), r_) for j, sg, r_ in (("PL", 1, "natoc_L"), ("PP", -1, "natoc_P"), ("ZL", 1, "koren"), ("ZP", -1, "koren"))}}
    for x in OB + [vol]:                                          # jména bez kolize s původním taxíkem
        x.name = x.name.replace("Taxi_", N + "_")
    ob = kostra(N, kosti, {"karoserie": OB + [T_], "volant": [vol], "natoc_L": [brz["PL"]], "natoc_P": [brz["PP"]], "koren": [brz["ZL"], brz["ZP"]], **{"kolo_" + j: [w] for j, w in kola.items()}})
    ob[0]["polomer"], ob[0]["delka"], ob[0]["sirka"], ob[0]["svetlo"] = R, 4.5, 2.0, [.60, -2.22, .68 + NIZ]
    zkontroluj(N, ob, ven, None)
    print(N, "trojúhelníků", sum(len(p.vertices) - 2 for q in ob if q.type == "MESH" for p in q.data.polygons), flush=True)
    uloz(N, ob)


if __name__ == "__main__":
    obrys_material()
    for N in sys.argv[sys.argv.index("--") + 1:]:
        taxi_drift() if N == "Taxi_drift" else auto(N)
