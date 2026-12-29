"""
Madrid uvnitř sněžítka (film „Španělsko: závod s půlnocí“): náměstí Puerta del Sol – cihlový dům Casa de Correos s věží, hodinami a zlatou koulí,
domy s balkony, sklo metra, medvěd s planikou, strom ze světýlek, churrería, neon TÍO ARNY, girlandy, dav, sníh a skleněná kopule, za kterou je vidět
obrovský obývák. Totéž město je zmenšené 1 : 200 uvnitř sněžítka na komodě.
Zkouška:  DIL=es blender -b --factory-startup -P snezitko_es_svet.py -- výstup.png záběr
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_byt import *          # noqa: E402,F403

ks, Z_ = D.ks, D.Z_
R_KUP, Z_KUP, R_ZEM = 17., 6., 15.85                           # kopule: poloměr, výška středu, poloměr náměstí
MINI = T(0, 0, Z_ZEM) @ R4(-50) @ Z4(1 / 200)                  # město → sněžítko (spodek podstavce)
MINI_D = {}                                                    # objekt ve městě → jeho zmenšenina


def mest(sk, g, bevel=0, obr=0, stin=True, mini=True):
    """Hotová část města; mini = je i ve zmenšeném sněžítku."""
    o = g if isinstance(g, bpy.types.Object) else g.done(bevel)
    D.uvm(o)
    if obr:
        obrys(o, obr)
    MESTO.setdefault(sk, []).append(o)
    o.visible_shadow = stin
    if mini:
        c = o.copy()
        sc.collection.objects.link(c)
        SNEZITKA["es"].append((c, MINI @ o.matrix_world))
        MINI_D[o] = c
        c.visible_shadow = c.visible_diffuse = False
        do_svetla(c)
    return o


# ============================================================================ povrchy (červená, zlatá a půlnoční modř)
CIHLA, KAMEN, KAMEN2 = D.pbr("es_cihla", "#B4513F", "cihla", 1.9, 1.2, (.6, .95), .5), D.pbr("es_kamen", "#EBDCC0", "omitka", 2.4, .9, (.55, .9), .1), D.pbr("es_kamen2", "#CDBB9C", "kamen", 1.6, 1., (.6, .95), .15)
DLAZ, BRIDL = D.pbr("es_dlazba", "#8E7C86", "dlazba", 2.1, 1.1, (.20, .55), .22, kaluze=(.32, .47, .60)), D.pbr("es_bridlice", "#4A5676", "tasky", 1.7, 1.1, (.4, .8), .1)
FAS = [D.pbr(f"es_fasada{i}", c, "omitka", 2.6, 1.1, (.7, 1.), .12) for i, c in enumerate(("#E3A24B", "#D9775C", "#EFD7AE", "#C75B4C", "#E8BE6C", "#DDA48C"))]
KOV, ZLT, CRV, BIL_, TMA = D.sm("es_kov", "#1C2233", .4, .5), D.sm("es_zlato", "#F4C04A", .25, .75, .18), D.sm("es_cervena", "#C5172E", .5), D.sm("es_bila", "#F6F0E2", .6), D.sm("es_tma", "#141A2E", .5)
CIF, SVI, SVI2 = D.sm("es_cifernik", "#FFF3D2", .5, em=1.25), D.sm("es_svitidlo", "#FFD28A", em=4.2), D.sm("es_vyloha", "#FFC777", em=1.5)
BRO, KMEN_, LISTI, PLOD = D.sm("es_bronz", "#8A6A46", .38, .6), D.sm("es_kmen", "#6E523B", .8), D.sm("es_listi", "#3F7F57", .7), D.sm("es_plod", "#E2412B", .5, em=.3)
SNE = [D.SN[0], D.SN[1]]
SKLO_M = sklo("es_sklo_metra", "#BFE3FF", .55, .05)
N_CER, N_ZLT, N_TYR, N_RUZ, N_BIL = (D.sm(jm, c, em=e, mlh=False) for jm, c, e in (("neon_cer", "#FF2E44", 4.2), ("neon_zlt", "#FFB52E", 2.7), ("neon_tyr", "#27E0D2", 3.2), ("neon_ruz", "#FF4FA3", 3.6), ("neon_bil", "#FFF1D6", 2.4)))
_ml = D.MLHA.nodes                                             # 6 mlha: půlnoční modř, u domu zlatá
_ml["dosah"].inputs[1].default_value, _ml["barva"].inputs[6].default_value, _ml["barva"].inputs[7].default_value, _ml["svit"].inputs[1].default_value = 46., srgb("#2C3A78"), srgb("#8E5A6E"), .75
next(n for n in _ml if n.type == "VECT_MATH").inputs[1].default_value = (0, -1, -.1)


def neon(sk, P, m, r_=.035, zavri=False):
    """Trubice podle bodů."""
    cu = bpy.data.curves.new("Neon", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r_, 1
    s = cu.splines.new("POLY")
    s.points.add(len(P) - 1)
    for q, p in zip(s.points, P):
        q.co = (*p, 1)
    s.use_cyclic_u = zavri
    cu.materials.append(m)
    o = bpy.data.objects.new("Neon", cu)
    sc.collection.objects.link(o)
    return mest(sk, o, stin=False)


def neon_text(sk, txt, vel, M, m, r_=.03):
    """Obrys písmen z trubic."""
    t = napis("Neon_t", txt, vel, (0, 0, 0), m)
    t.data.fill_mode, t.data.extrude, t.data.bevel_depth, t.data.bevel_resolution, t.data.resolution_u, t.data.space_character = "NONE", 0, r_, 1, 2, 1.10
    t.matrix_world = M
    return mest(sk, t, stin=False)


kruz = lambda cx, cz, a, b, od=0, do=360, n=16: [(cx + a * math.cos(rad(od + (do - od) * i / n)), cz + b * math.sin(rad(od + (do - od) * i / n))) for i in range(n + 1)]


# ============================================================================ Casa de Correos: dům s hodinami
XC_, YC_, W_C, H_C = 0., 8.3, 19., 8.0
HOD = V((0, 8.62, 11.85))                                      # střed ciferníku


def casa():
    g, rr_ = Obj("Casa"), random.Random(3)
    N = V((0, -1, 0))
    PL = V((-W_C / 2, YC_, 0))
    n, b = 9, W_C / 9
    us = [b * (i + .5) for i in range(n)]
    STR_ = range(3, 6)                                         # prostřední tři osy vystupují
    otv, okna = [], []
    for i, u in enumerate(us):
        if i in STR_:
            continue
        for zc, w_, h in ((1.75, 1.05, 1.9), (4.85, 1.0, 1.75), (7.05, .95, .95)):
            otv.append((u - w_ / 2, u + w_ / 2, zc - h / 2, zc + h / 2)), okna.append((u, zc, w_, h))
    # přízemí z kamene, patra z cihel
    D.zed(g, PL, N, W_C, 3.35, [o for o in otv if o[3] < 3.35], KAMEN2)
    q = [(a, b_, c - 3.35, d - 3.35) for a, b_, c, d in otv if c > 3.35]
    D.zed(g, PL + Z_ * 3.35, N, W_C, H_C - 3.35, q, CIHLA)
    for u, zc, w_, h in okna:
        P = PL + V((u, 0, zc))
        D.okno(g, P, N, w_, h, rr_, rr_.random() < .8, sambrana=False)
        for s in (-1, 1):
            ks(g, P, N, s * (w_ / 2 + .11), .04, 0, .22, .08, h + .30, KAMEN)
        ks(g, P, N, 0, .06, h / 2 + .17, w_ + .56, .14, .20, KAMEN), ks(g, P, N, 0, .08, -h / 2 - .10, w_ + .50, .18, .14, KAMEN)
        if 4 < zc < 6:                                         # štítek nad okny prvního patra a balkónek
            A = V((1, 0, 0))
            g.poly([P + A * -(w_ / 2 + .30) + N * .14 + Z_ * (h / 2 + .27), P + A * (w_ / 2 + .30) + N * .14 + Z_ * (h / 2 + .27), P + N * .14 + Z_ * (h / 2 + .62)], KAMEN)
            balkon(g, P + Z_ * (-h / 2 - .02), N, w_ + .7, .55)
    for i in range(n + 1):                                     # kamenné pilastry mezi osami
        if i not in (4, 5):
            ks(g, PL, N, b * i + (.16 if i == 0 else -.16 if i == n else 0), .05, 5.65, .34, .10, 4.65, KAMEN)
    ks(g, PL, N, W_C / 2, .10, 3.38, W_C + .2, .22, .26, KAMEN), ks(g, PL, N, W_C / 2, .10, 6.22, W_C + .1, .14, .14, KAMEN)
    ks(g, PL, N, W_C / 2, .16, 8.12, W_C + .5, .42, .26, KAMEN), ks(g, PL, N, W_C / 2, .24, 8.32, W_C + .8, .62, .16, KAMEN), ks(g, PL, N, W_C / 2, .24, 8.43, W_C + .7, .56, .08, SNE[0])
    for i in range(42):                                        # zubořez pod římsou
        ks(g, PL, N, .30 + i * (W_C - .6) / 41, .20, 7.92, .20, .22, .14, KAMEN)
    # vystouplý střed: brána, balkón s vlajkami, štít se znakem
    WS, NS = b * 3 + .3, YC_ - .55
    PS = V((-WS / 2, NS, 0))
    ot2 = [(WS / 2 - 1.05, WS / 2 + 1.05, 0., 3.0)] + [(WS / 2 + s * b - .5, WS / 2 + s * b + .5, .8, 2.7) for s in (-1, 1)]
    D.zed(g, PS, N, WS, 3.35, ot2, KAMEN2, .4)
    o3 = [(WS / 2 + s * b - .55, WS / 2 + s * b + .55, z0, z1) for s in (-1, 0, 1) for z0, z1 in ((.55, 2.45), (3.2, 4.2))]
    D.zed(g, PS + Z_ * 3.35, N, WS, H_C - 3.35, o3, CIHLA)
    for s in (-1, 1):                                          # boky vystouplé části
        x = s * WS / 2
        g.poly([(x, NS, 0), (x, YC_, 0), (x, YC_, H_C), (x, NS, H_C)][::s], KAMEN)
    for a, b_, c, d in o3 + [(a, b_, c - 3.35, d - 3.35) for a, b_, c, d in ot2[1:]]:
        P = PS + V(((a + b_) / 2, 0, 3.35 + (c + d) / 2))
        D.okno(g, P, N, b_ - a, d - c, rr_, True, sambrana=False)
        for s in (-1, 1):
            ks(g, P, N, s * ((b_ - a) / 2 + .10), .04, 0, .20, .08, d - c + .28, KAMEN)
        ks(g, P, N, 0, .06, (d - c) / 2 + .16, b_ - a + .5, .14, .18, KAMEN)
    ks(g, PS, N, WS / 2, -.38, 1.5, 2.1, .06, 3.0, SVI2)       # osvětlený průjezd s mříží
    for i in range(9):
        ks(g, PS, N, WS / 2 - .92 + .23 * i, -.20, 1.45, .035, .035, 2.9, KOV)
    ks(g, PS, N, WS / 2, -.20, 2.2, 2.1, .04, .06, KOV), ks(g, PS, N, WS / 2, -.20, .5, 2.1, .04, .06, KOV)
    for s in (-1, 1):
        ks(g, PS, N, WS / 2 + s * 1.20, .08, 1.55, .30, .16, 3.1, KAMEN)
    ks(g, PS, N, WS / 2, .08, 3.12, 2.9, .22, .28, KAMEN), g.ball((0, NS - .16, 3.10), (.20, .10, .24), KAMEN, 1)
    for i in range(4):
        ks(g, PS, N, .17 + (WS - .34) * (i / 3), .07, 5.65, .36, .14, 4.65, KAMEN)
    ks(g, PS, N, WS / 2, .16, 8.12, WS + .5, .40, .26, KAMEN), ks(g, PS, N, WS / 2, .26, 8.32, WS + .8, .60, .16, KAMEN)
    balkon(g, PS + V((WS / 2, 0, 3.72)), N, WS - .5, .95, 26)
    a, c, z0, z1 = WS / 2 + .42, NS - .46, 8.40, 10.05         # trojúhelníkový štít
    g.poly([(-a + .5, NS - .06, z0), (a - .5, NS - .06, z0), (0, NS - .06, z1 - .22)], CIHLA)
    for s in (-1, 1):
        D.tram(g, V((s * a, NS - .24, z0 + .06)), V((0, NS - .24, z1 + .02)), .46, .22, KAMEN), D.tram(g, V((s * a, NS - .24, z0 + .21)), V((0, NS - .24, z1 + .17)), .44, .10, SNE[0])
        g.poly([(s * a, NS, z0 + .1), (0, NS, z1 + .1), (0, YC_ + 1.2, z1 + .1), (s * a, YC_ + 1.2, z0 + .1)][::-s], BRIDL)
    erb = [(0, .52), (.34, .46), (.40, .05), (.24, -.30), (0, -.46), (-.24, -.30), (-.40, .05), (-.34, .46)]      # znak s korunou
    g.poly([(x * 1.15, NS - .10, 9.02 + z * 1.12) for x, z in erb][::-1], ZLT), g.poly([(x * .95, NS - .13, 9.02 + z * .92) for x, z in erb][::-1], CRV)
    g.box((0, NS - .15, 9.02), (.66, .02, .05), ZLT).box((0, NS - .15, 9.02), (.05, .02, .80), ZLT).ball((0, NS - .14, 9.66), (.24, .06, .11), ZLT, 1)
    # střecha a věž s hodinami
    g.box((0, 10.1, 8.62), (W_C - .4, 3.2, .5), BRIDL).box((0, 10.1, 8.92), (W_C - .6, 3.0, .12), SNE[0])
    for i in range(11):                                        # kamenné koule na atice
        x = -W_C / 2 + .4 + i * (W_C - .8) / 10
        if abs(x) > WS / 2 + .3:
            g.box((x, YC_ - .20, 8.62), (.30, .30, .34), KAMEN).ball((x, YC_ - .20, 8.96), (.17,) * 3, KAMEN, 1).ball((x, YC_ - .20, 9.06), (.14, .14, .08), SNE[0], 1)
    for sg in (-1, 1):
        g.box((sg * 6.4, 10.6, 9.7), (.8, .6, 1.5), CIHLA).box((sg * 6.4, 10.6, 10.5), (1., .8, .14), KAMEN).box((sg * 6.4, 10.6, 10.62), (.96, .76, .12), SNE[0])
    g.box((0, 10.0, 9.7), (3.7, 2.5, 2.2), KAMEN2).box((0, 10.0, 10.62), (4.0, 2.8, .16), KAMEN)
    g.box((0, 9.95, 11.85), (3.1, 2.3, 2.6), CIHLA)
    for sx in (-1, 1):
        for y in (8.78, 11.1):
            g.box((sx * 1.44, y, 11.85), (.36, .24, 2.6), KAMEN)
        g.box((sx * 1.62, 9.95, 11.85), (.10, 1.2, 1.7), D.OKT)
    g.box((0, 9.95, 13.22), (3.5, 2.7, .18), KAMEN).box((0, 9.95, 13.36), (3.8, 3.0, .14), KAMEN).box((0, 9.95, 13.46), (3.7, 2.9, .07), SNE[0])
    for sx in (-1, 1):
        for y in (8.75, 11.15):
            g.ball((sx * 1.6, y, 13.68), (.17,) * 3, KAMEN, 1)
    R = lambda r_: [(r_ * math.cos(2 * math.pi * i / 28), r_ * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    for r0, r1, y0, y1, m in ((1.24, 1.10, 8.78, 8.62, KAMEN), (1.12, 1.04, 8.64, 8.58, ZLT)):      # obruby ciferníku
        for (x0, z0), (x1, z1), (x2, z2), (x3, z3) in zip(R(r0), R(r0)[1:] + R(r0)[:1], R(r1)[1:] + R(r1)[:1], R(r1)):
            g.poly([(x0, y0, HOD.z + z0), (x1, y0, HOD.z + z1), (x2, y1, HOD.z + z2), (x3, y1, HOD.z + z3)][::-1], m)
    g.poly([(x, 8.63, HOD.z + z) for x, z in R(1.06)][::-1], CIF)
    for i, s in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):      # čtyřka je na skutečných hodinách IIII
        a = rad(30 * i)
        D.text(g, s, .27, T(HOD.x, 8.615, HOD.z) @ R4(90, "X") @ R4(-30 * i) @ T(0, .80, 0), TMA)
    for i in range(60):
        a = rad(6 * i)
        if i % 5:
            g.box((.985 * math.sin(a), 8.612, HOD.z + .985 * math.cos(a)), (.02, .01, .06), TMA, ry=math.degrees(a))
    # kovaná zvonička, zvony a stožár
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        p = [(1.10, 13.45), (1.08, 14.2), (.92, 14.75), (.50, 15.15), (.12, 15.35)]
        for (r0, z0), (r1, z1) in zip(p, p[1:]):
            g.cyl((r0 * math.cos(a), 9.95 + r0 * math.sin(a), z0), (r1 * math.cos(a), 9.95 + r1 * math.sin(a), z1), .055, .05, KOV, 5)
    for z, r_ in ((13.50, 1.13), (14.2, 1.09), (14.75, .93)):
        for i in range(8):
            a, c = 2 * math.pi * (i + .5) / 8, 2 * math.pi * (i + 1.5) / 8
            g.cyl((r_ * math.cos(a), 9.95 + r_ * math.sin(a), z), (r_ * math.cos(c), 9.95 + r_ * math.sin(c), z), .045, .045, KOV, 5)
    g.cyl((0, 9.95, 15.3), (0, 9.95, 17.9), .06, .035, KOV, 6).ball((0, 9.95, 17.95), (.09,) * 3, ZLT, 1).box((0, 9.95, 18.2), (.05, .05, .42), ZLT).box((0, 9.95, 18.22), (.26, .05, .05), ZLT)
    mest("casa", g)


def balkon(g, P, N, s, hl, tyci=9):
    """Kovaný balkónek: kamenná deska, zábradlí a sníh na okraji; P = střed u zdi v úrovni podlahy."""
    ks(g, P, N, 0, hl / 2, -.06, s, hl, .12, KAMEN), ks(g, P, N, 0, hl - .06, .015, s - .04, .12, .035, SNE[0])
    ks(g, P, N, 0, hl - .05, .82, s, .05, .05, KOV), ks(g, P, N, 0, hl - .05, .12, s, .03, .03, KOV)
    for i in range(tyci):
        ks(g, P, N, -s / 2 + .04 + (s - .08) * i / (tyci - 1), hl - .05, .45, .028, .028, .72, KOV)
    for sg in (-1, 1):
        ks(g, P, N, sg * (s / 2 - .03), hl / 2, .82, .05, hl, .05, KOV), ks(g, P, N, sg * (s / 2 - .03), hl / 2, .45, .028, .028, .72, KOV)


# ============================================================================ domy kolem náměstí
VYLOHY = iter(("TURRÓN", "CAFÉ", "UVAS", "LOTERÍA", "FLAMENCO", "JAMÓN", "LIBROS"))
MARK = [D.sm("es_markyza0", "#C5172E", .8), D.sm("es_markyza1", "#2B6F64", .8), D.sm("es_markyza2", "#E0A02E", .8)]


def dum(P0, P1, H, barva, zrno, patro=2.55):
    """Dům s balkony mezi body P0 (vlevo při pohledu z náměstí) a P1: krám s markýzou, okenice, římsa, tašky se sněhem."""
    P0, P1 = V((*P0, 0)), V((*P1, 0))
    A = (P1 - P0).normalized()
    N, W_, rr_ = V((A.y, -A.x, 0)), (P1 - P0).length, random.Random(zrno)
    if N.dot(-P0) < 0:
        raise ValueError("dům kouká ven")
    g, n = Obj("Dum"), max(2, round(W_ / 1.95))
    b = W_ / n
    us, radky = [b * (i + .5) for i in range(n)], [3.1 + patro * j + 1.25 for j in range(int((H - 3.1) / patro))]
    otv = [(u - .46, u + .46, z - .85, z + .85) for u in us for z in radky] + [(.35, W_ - .35, .45, 2.45)]
    D.zed(g, P0, N, W_, H, otv, FAS[barva])
    okn = D.ZAV[zrno % 3]
    for j, z in enumerate(radky):
        for i, u in enumerate(us):
            P = P0 + A * u + Z_ * z
            sv = rr_.random() < .72
            D.okno(g, P, N, .92, 1.7, rr_, sv, sambrana=False)
            for s in (-1, 1):                                  # okenice
                ks(g, P, N, s * .70, .05, 0, .42, .06, 1.72, LISTI if zrno % 2 else D.LAT)
                for q in range(6):
                    ks(g, P, N, s * .70, .085, -.68 + .27 * q, .34, .02, .05, D.RAM_)
            ks(g, P, N, 0, .05, .98, 1.5, .10, .14, D.RAM_)
            balkon(g, P + Z_ * -.86, N, 1.62, .52)
            if rr_.random() < .55:                             # girlanda na zábradlí
                for q in range(7):
                    g.ball(P + A * (-.70 + .233 * q) + N * .56 + Z_ * (-.14 - .10 * math.sin(math.pi * (q % 3.5) / 3.5)), (.045,) * 3, ZAR[(q + i) % 5], 1)
    # krám: výloha, markýza, nápis
    ks(g, P0, N, W_ / 2, -.60, 1.45, W_ - .7, .06, 2.0, SVI2)
    for q in range(int(W_ / .42)):                             # zboží ve výloze
        u = .55 + q * .42
        c = P0 + A * u - N * .34
        if q % 3 == 0:
            g.cyl(c + Z_ * .55, c + Z_ * 1.0, .10, .07, D.BAREV[q % 5], 6).ball(c + Z_ * 1.08, (.10,) * 3, D.BAREV[(q + 2) % 5], 1)
        else:
            g.box(c + Z_ * (.66 + .1 * (q % 2)), (.26, .20, .26), D.BAREV[(q * 2) % 5], rz=q * 25)
        g.ball(c + Z_ * 1.62, (.12, .12, .13), D.BAREV[(q + 1) % 5], 1)
    for q in range(n + 1):
        ks(g, P0, N, .35 + (W_ - .7) * q / n, -.05, 1.45, .07, .08, 2.0, KOV)
    ks(g, P0, N, W_ / 2, .03, .24, W_ - .6, .08, .46, KAMEN2)
    pr, m = int((W_ - .4) / .30), MARK[zrno % 3]
    for q in range(pr):
        u0, u1 = .2 + (W_ - .4) * q / pr, .2 + (W_ - .4) * (q + 1) / pr
        f = lambda u, n_, z: P0 + A * u + N * n_ + Z_ * z
        g.poly([f(u0, .95, 2.36), f(u1, .95, 2.36), f(u1, .03, 2.86), f(u0, .03, 2.86)], (m, BIL_)[q % 2])
        g.poly([f(u0, .95, 2.16), f(u1, .95, 2.16), f(u1, .95, 2.36), f(u0, .95, 2.36)], (m, BIL_)[q % 2])
        g.poly([f(u0, .60, 2.62), f(u1, .60, 2.62), f(u1, .03, 2.93), f(u0, .03, 2.93)], SNE[0])
    ks(g, P0, N, W_ / 2, .04, 3.02, W_ - .3, .10, .34, TMA)
    M_ = Matrix((( A.x, 0, N.x, 0), (A.y, 0, N.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    D.text(g, next(VYLOHY), .30, T(P0 + A * W_ / 2 + N * .10 + Z_ * 2.92) @ M_, SVI)
    # římsa, střecha, komín
    ks(g, P0, N, W_ / 2, .14, H + .06, W_ + .1, .42, .16, D.RAM_), ks(g, P0, N, W_ / 2, .20, H + .18, W_ + .2, .60, .10, KAMEN)
    f = lambda u, n_, z: P0 + A * u + N * n_ + Z_ * z
    g.poly([f(-.05, .5, H + .22), f(W_ + .05, .5, H + .22), f(W_ + .05, -1.7, H + 1.15), f(-.05, -1.7, H + 1.15)], D.TAS[0])
    g.poly([f(-.05, .1, H + .46), f(W_ + .05, .16, H + .43), f(W_ + .05, -1.7, H + 1.30), f(-.05, -1.7, H + 1.30)], SNE[0]), g.poly([f(-.05, .1, H + .33), f(W_ + .05, .16, H + .30), f(W_ + .05, .16, H + .43), f(-.05, .1, H + .46)], SNE[1])
    for s, u in ((1, 0.), (-1, W_)):                           # štíty a boky
        g.poly([f(u, 0, 0), f(u, -1.7, 0), f(u, -1.7, H + 1.15), f(u, 0, H + .25)][::-s], FAS[barva])
    c = f(W_ * (.25 if zrno % 2 else .75), -1.0, H + 1.2)
    g.box(c, (.5, .5, 1.3), CIHLA).box(c + Z_ * .7, (.62, .62, .12), KAMEN).box(c + Z_ * .8, (.58, .58, .10), SNE[0])
    mest(f"dum{zrno}", g)
    return P0, A, N, W_


bod_ = lambda th, r_=13.4: (r_ * math.cos(rad(th)), r_ * math.sin(rad(th)))
DOMY = []


def domy():
    for (a, b), H, c, z in (((41, 15), 8.3, 0, 1), ((14, -12), 5.7, 1, 2), ((-13, -39), 5.7, 4, 3)):      # východ: levý okraj je severnější
        DOMY.append(dum(bod_(a), bod_(b), H, c, z))
    for (a, b), H, c, z in (((165, 139), 8.3, 2, 4), ((192, 166), 5.7, 3, 5), ((219, 193), 5.7, 5, 6)):      # západ: levý okraj je jižnější
        DOMY.append(dum(bod_(a), bod_(b), H, c, z))


# ============================================================================ drobnosti náměstí
def lucerna(g, x, y, H=3.6, ramen=4):
    """Fernandina: litinový kandelábr se zlatými prstenci a pěti lucernami."""
    rot(g, [(0, 0), (.24, 0), (.26, .10), (.17, .22), (.13, .60), (.15, .66), (.07, .80), (.055, H - .5), (.09, H - .42), (.05, H - .3), (.04, H)], KOV, 8, (x, y, 0))
    for z in (.62, 1.5, H - .42):
        g.cyl((x, y, z - .03), (x, y, z + .03), .12 if z < 1 else .085, .12 if z < 1 else .085, ZLT, 8)

    def svitilna(c):
        g.cyl(c, c + V((0, 0, .05)), .06, .09, KOV, 6).cyl(c + V((0, 0, .05)), c + V((0, 0, .36)), .085, .13, SVI, 6).cyl(c + V((0, 0, .36)), c + V((0, 0, .50)), .16, .03, KOV, 6).cyl(c + V((0, 0, .42)), c + V((0, 0, .53)), .11, .03, SNE[0], 6)
    svitilna(V((x, y, H)))
    for i in range(ramen):
        a = 2 * math.pi * (i + .5) / ramen
        d = V((math.cos(a), math.sin(a), 0))
        hadice(g, [V((x, y, H - .55)) + d * u + V((0, 0, z)) for u, z in ((.04, 0), (.22, -.10), (.42, -.04), (.50, .08))], .028, KOV, 5)
        svitilna(V((x, y, H - .47)) + d * .50)


SVETLA_LUC = [(-3.9, 4.6), (3.9, 4.6), (-7.6, -1.4), (7.4, -1.0), (-3.6, -8.8), (4.2, -9.2)]


def namesti():
    g = Obj("Zem")
    g.poly([(R_ZEM * math.cos(2 * math.pi * i / 56), R_ZEM * math.sin(2 * math.pi * i / 56), 0) for i in range(56)], DLAZ)
    for r0, r1 in ((9.6, 9.9), (4.0, 4.2)):                    # světlé kruhy v dlažbě
        for i in range(48):
            a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
            g.poly([(r0 * math.cos(a), r0 * math.sin(a), .004), (r1 * math.cos(a), r1 * math.sin(a), .004), (r1 * math.cos(b), r1 * math.sin(b), .004), (r0 * math.cos(b), r0 * math.sin(b), .004)], KAMEN2)
    mest("zem", g)
    g, q = Obj("Snih_kraj"), random.Random(9)
    H = [[(q.uniform(11.9, 12.7) if j == 0 else (13.2, 14.6, 15.9)[j - 1] + q.uniform(-.2, .2) * (j < 3), 0 if j == 0 else (.16, .34, .20)[j - 1] * q.uniform(.6, 1.4)) for j in range(4)] for _ in range(40)]
    for i in range(40):                                        # závěje u skla
        a, b, U_, V__ = 2 * math.pi * i / 40, 2 * math.pi * (i + 1) / 40, H[i], H[(i + 1) % 40]
        for j in range(3):
            g.poly([(U_[j][0] * math.cos(a), U_[j][0] * math.sin(a), U_[j][1]), (U_[j + 1][0] * math.cos(a), U_[j + 1][0] * math.sin(a), U_[j + 1][1]), (V__[j + 1][0] * math.cos(b), V__[j + 1][0] * math.sin(b), V__[j + 1][1]), (V__[j][0] * math.cos(b), V__[j][0] * math.sin(b), V__[j][1])], SNE[j % 2])
    for _ in range(26):                                        # hromádky na dlažbě
        a, r_, s = q.uniform(0, 6.28), q.uniform(5.2, 12), q.uniform(.25, .7)
        g.ball((r_ * math.cos(a), r_ * math.sin(a), 0), (s, s * .8, .10 * s + .04), SNE[0], 1)
    mest("zem", g)
    g = Obj("Lucerny")
    for x, y in SVETLA_LUC:
        lucerna(g, x, y)
    mest("lucerny", g)
    # medvěd s planikou (El Oso y el Madroño)
    g, c = Obj("Medved"), V((-5.5, -5.0, 0))
    B = lambda p, r_, m=BRO, s=1: g.ball(c + V(p), r_, m, s)
    g.box(c + V((0, 0, .32)), (2.5, 1.6, .64), KAMEN2).box(c + V((0, 0, .72)), (2.2, 1.35, .22), KAMEN).box(c + V((0, 0, .84)), (2.1, 1.25, .05), SNE[0])
    D.text(g, "MADRID", .34, T(c + V((0, -.81, .22))) @ R4(90, "X"), ZLT), D.text(g, "MADRID", .34, T(c + V((0, .81, .22))) @ R4(180) @ R4(90, "X"), ZLT)
    g.cyl(c + V((-.55, 0, .8)), c + V((-.42, 0, 1.9)), .12, .09, KMEN_, 7).cyl(c + V((-.42, 0, 1.9)), c + V((-.60, .10, 2.8)), .09, .06, KMEN_, 6)
    for i in range(12):
        a = i * 2.4
        p = V((-.5 + .52 * math.cos(a) * (.5 + .5 * ((i * 7) % 10) / 10), .52 * math.sin(a) * (.5 + .5 * ((i * 3) % 10) / 10), 2.75 + .42 * math.sin(i * 1.7)))
        B(p, (.36, .34, .27), LISTI), B(p + V((.20 * math.cos(a), .20 * math.sin(a), -.16)), (.065,) * 3, PLOD), B(p + V((0, 0, .19)), (.26, .25, .10), SNE[0])
    B((.28, 0, 1.42), (.34, .32, .52)), B((.18, 0, 2.02), (.27, .26, .34)), B((.06, 0, 2.42), (.21, .19, .20)), B((-.13, 0, 2.40), (.14, .10, .09)), B((-.25, 0, 2.41), (.045, .05, .04), TMA)
    for s in (-1, 1):
        B((.12, s * .14, 2.60), (.065, .04, .075)), B((-.07, s * .10, 2.48), (.022,) * 3, TMA)
        g.cyl(c + V((.12, s * .20, 2.10)), c + V((-.36, s * .12, 2.02)), .10, .075, BRO, 7), g.cyl(c + V((.34, s * .18, 1.2)), c + V((.34, s * .20, .88)), .16, .13, BRO, 7), B((.24, s * .20, .90), (.19, .12, .08))
    mest("medved", g)
    # skleněný vchod do metra
    g, h = Obj("Metro"), Obj("Metro_sklo")
    c, n, m = V((6.4, -5.0, 0)), 9, 7
    f = lambda i, j: c + V((2.7 * math.cos(math.pi * i / n) * (1 - .10 * abs(j / m * 2 - 1)), (j / m - .5) * 3.4, 2.5 * math.sin(math.pi * i / n) ** .8 * (1 - .35 * (j / m) ** 2)))
    for j in range(m + 1):
        for i in range(n):
            g.cyl(f(i, j), f(i + 1, j), .045, .045, D.ZIN, 5)
            if j < m:
                h.poly([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], SKLO_M), g.cyl(f(i, j), f(i, j + 1), .022, .022, D.ZIN, 4)
    g.box(c + V((0, 0, .06)), (5.6, 3.7, .12), KAMEN2).box(c + V((0, .4, .14)), (3.6, 2.2, .05), SVI2)
    for x in (-2.95, 2.95):
        g.cyl(c + V((x, -1.9, 0)), c + V((x, -1.9, 2.4)), .05, .05, KOV, 6)
        p = c + V((x, -1.9, 2.75))
        for y0, m_ in ((-.05, CRV), (.05, CRV)):               # červený kosočtverec
            g.poly([p + V((-.62, y0, 0)), p + V((0, y0, -.42)), p + V((.62, y0, 0)), p + V((0, y0, .42))][::1 if y0 < 0 else -1], m_)
        g.box(p, (1.1, .13, .24), D.sm("es_modra", "#1E4FB8", .5, em=.5))
        D.text(g, "METRO", .20, T(p + V((0, -.075, -.07))) @ R4(90, "X"), BIL_), D.text(g, "METRO", .20, T(p + V((0, .075, -.07))) @ R4(180) @ R4(90, "X"), BIL_)
    mest("metro", g), mest("metro", h, stin=False)
    # strom ze světýlek
    g, c = Obj("Strom_svetel"), V((-7.1, 3.6, 0))
    for i in range(12):
        a = 2 * math.pi * i / 12
        g.cyl(c + V((1.75 * math.cos(a), 1.75 * math.sin(a), 0)), c + V((0, 0, 6.6)), .025, .02, KOV, 4)
    for i in range(330):
        u = i / 330
        a, r_ = u * 2 * math.pi * 13, 1.78 * (1 - u) + .02
        g.ball(c + V((r_ * math.cos(a), r_ * math.sin(a), .15 + 6.4 * u)), (.050,) * 3, ZAR[0] if i % 7 else ZAR[1 + (i // 7) % 4], 1)
    st = [V(((.62 if j % 2 == 0 else .25) * math.sin(math.pi * j / 5), 0, (.62 if j % 2 == 0 else .25) * math.cos(math.pi * j / 5))) for j in range(10)]
    for y0 in (-.10, .10):
        for j in range(10):
            g.poly([c + V((0, y0, 7.0)), c + V((0, 0, 7.0)) + st[j], c + V((0, 0, 7.0)) + st[(j + 1) % 10]][::1 if y0 > 0 else -1], SVI)
    mest("strom", g, stin=False)
    # churrería
    g, c = Obj("Churros"), V((8.2, 1.4, 0))
    B = lambda x, y, z, dx, dy, dz, m_: g.box(c + V((x, y, z)), (dx, dy, dz), m_)
    B(.9, 0, 1.25, 1.2, 2.9, 2.3, SVI2), B(0, 0, .55, 1.7, 3.0, 1.1, CRV), B(-.1, 0, 1.13, 1.9, 3.1, .08, D.LAT), B(1.5, 0, 1.3, .1, 3.0, 2.6, CRV)
    for y in (-1.5, 1.5):
        B(.4, y, 1.3, 2.1, .1, 2.6, CRV)
    for i in range(10):
        y0, y1 = -1.65 + .33 * i, -1.65 + .33 * (i + 1)
        g.poly([c + V((-1.0, y0, 2.35)), c + V((1.6, y0, 2.95)), c + V((1.6, y1, 2.95)), c + V((-1.0, y1, 2.35))], (CRV, BIL_)[i % 2]), g.poly([c + V((-1.0, y0, 2.12)), c + V((-1.0, y0, 2.35)), c + V((-1.0, y1, 2.35)), c + V((-1.0, y1, 2.12))], (CRV, BIL_)[i % 2])
        g.poly([c + V((-.6, y0, 2.50)), c + V((1.6, y0, 3.02)), c + V((1.6, y1, 3.02)), c + V((-.6, y1, 2.50))], SNE[0])
    CHU = D.sm("es_churro", "#D08A3C", .7)
    for i in range(7):                                         # hromádky churros
        for j in range(3):
            g.cyl(c + V((-.45 + .1 * j, -1.1 + .36 * i, 1.20 + .05 * j)), c + V((-.05 + .1 * j, -1.0 + .36 * i, 1.24 + .07 * j)), .045, .045, CHU, 6)
    mest("churros", g)
    neon_text("churros", "CHURROS", .62, T(c + V((-1.02, 0, 2.72))) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), N_ZLT, .032)
    # modrá kachlová cedule a lavičky
    g = Obj("Cedule")
    for P0, A, N, W_, u in ((*DOMY[0], .9), (*DOMY[3], DOMY[3][3] - .9)):
        P = P0 + A * u + Z_ * 3.75
        M_ = Matrix(((A.x, 0, N.x, 0), (A.y, 0, N.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        MO = D.sm("es_kachle", "#2456B0", .25)
        ks(g, P, N, 0, .10, 0, 1.5, .06, .74, BIL_), ks(g, P, N, 0, .14, 0, 1.38, .03, .62, MO)
        D.text(g, "PUERTA", .21, T(P + N * .17 + Z_ * .06) @ M_, BIL_), D.text(g, "DEL SOL", .21, T(P + N * .17 - Z_ * .20) @ M_, BIL_)
    for x, y, a in ((-2.6, -7.2, 0), (2.4, -7.6, 0)):
        for i in range(4):
            g.box((x, y - .18 + .12 * i, .46), (1.7, .09, .05), D.LAT)
        g.box((x, y - .30, .78), (1.7, .05, .30), D.LAT).box((x - .7, y, .23), (.08, .5, .46), KOV).box((x + .7, y, .23), (.08, .5, .46), KOV).box((x, y, .50), (1.6, .40, .05), SNE[0])
    mest("cedule", g)


def girlandy():
    """Lana světýlek: girl_b z rohů průčelí k domům, girl_s napříč nad jižní částí náměstí."""
    for sk, body in (("girl_b", [((-9.3, 7.9, 7.6), (-11.7, 5.4, 7.0), .5), ((9.3, 7.9, 7.6), (11.7, 5.4, 7.0), .5), ((-9.3, 7.9, 7.6), (-12.9, 1.5, 5.4), 1.3), ((9.3, 7.9, 7.6), (12.9, 1.5, 5.4), 1.3), ((-11.7, 5.4, 7.0), (-12.8, -3.0, 5.5), 1.2), ((11.7, 5.4, 7.0), (12.8, -3.0, 5.5), 1.2)]),
                     ("girl_s", [((-12.7, -1.0, 5.6), (12.7, -4.2, 5.6), .9), ((12.7, -1.0, 5.6), (-12.7, -4.2, 5.6), .9), ((-11.6, -6.4, 5.4), (11.6, -6.4, 5.4), .9)])):
        g = Obj("Girlandy")
        for j, (a, b, pr) in enumerate(body):
            a, b = V(a), V(b)
            n = max(5, round((b - a).length / .62))
            P = [a.lerp(b, i / n) - V((0, 0, pr * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
            for i, (p, q) in enumerate(zip(P, P[1:])):
                g.cyl(p, q, .014, .014, KOV, 3)
                g.ball(p - V((0, 0, .10)), (.070, .070, .095), ZAR[0] if (i + j) % 3 else ZAR[1 + (i + j) % 4], 1)
        mest(sk, g, stin=False)


def tio_arny():
    """Neon jako slavný Tío Pepe: kocour v cordobském klobouku a bundičce, s kytarou."""
    P0, A, N, W_ = DOMY[2]
    c, H = P0 + A * W_ / 2 - N * .55, 6.5
    pr = lambda P: [tuple(c + A * x + Z_ * (H + z)) for x, z in P]
    g = Obj("Neon_konstrukce")
    for x in (-2.0, -.7, .7, 2.0):
        g.cyl(c + A * x + Z_ * 5.6, c + A * x + Z_ * (H + 3.6), .035, .035, KOV, 5), g.cyl(c + A * x - N * .8 + Z_ * 5.6, c + A * x + Z_ * (H + 1.8), .025, .025, KOV, 4)
    for z in (.1, 1.8, 3.6):
        g.cyl(c + A * -2.1 + Z_ * (H + z), c + A * 2.1 + Z_ * (H + z), .03, .03, KOV, 5)
    mest("tio", g, stin=False)
    hl = [(-.50, 1.55), (-.56, 2.0), (-.40, 2.28)] + [(.40, 2.28), (.56, 2.0), (.50, 1.55), (.22, 1.30), (-.22, 1.30), (-.50, 1.55)]
    neon("tio", pr(hl), N_ZLT), neon("tio", pr([(-1.15, 2.34), (1.15, 2.34), (1.05, 2.46), (-1.05, 2.46), (-1.15, 2.34)]), N_CER), neon("tio", pr([(-.52, 2.48), (-.48, 2.95), (.48, 2.95), (.52, 2.48)]), N_CER)
    for s in (-1, 1):
        neon("tio", pr([(s * .34, 1.88), (s * .22, 1.95), (s * .10, 1.88)]), N_TYR), neon("tio", pr([(s * .18, 1.58), (s * .72, 1.66)]), N_BIL, .016), neon("tio", pr([(s * .18, 1.52), (s * .72, 1.48)]), N_BIL, .016)
        neon("tio", pr([(s * .20, 1.26), (s * .62, 1.10), (s * .74, .30), (s * .44, .20), (s * .30, .85), (s * .12, 1.20)]), N_CER)
    neon("tio", pr([(-.07, 1.66), (.07, 1.66), (0, 1.58), (-.07, 1.66)]), N_RUZ), neon("tio", pr([(-.16, 1.50), (0, 1.44), (.16, 1.50)]), N_RUZ)
    M_ = Matrix(((A.x, 0, N.x, 0), (A.y, 0, N.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    neon_text("tio", "TÍO", .95, T(c - A * 1.62 + Z_ * (H + 1.15)) @ M_, N_BIL, .032), neon_text("tio", "ARNY", .80, T(c + A * 1.78 + Z_ * (H + .55)) @ M_, N_BIL, .030)


casa(), domy(), namesti(), girlandy(), tio_arny()
NAPIS = neon_text("napis", "NOCHEVIEJA", .98, T(0, 7.15, 7.02) @ R4(90, "X"), N_ZLT, .034)      # zlatý neon přes průčelí
neon("napis", [(-3.5, 7.15, 6.62), (-2.2, 7.15, 6.50), (0, 7.15, 6.46), (2.2, 7.15, 6.50), (3.5, 7.15, 6.62)], N_CER, .034)
mest("napis", Obj("Napis_deska").box((0, 7.32, 6.98), (7.5, .08, 1.42), D.sm("es_deska", "#141226", .6)).box((0, 7.29, 7.70), (7.7, .12, .06), ZLT).box((0, 7.29, 6.26), (7.7, .12, .06), ZLT))

# ============================================================================ pohyblivé části: ručičky, koule, zvony
g_ = Obj("Rucicka_h").box((0, 0, .22), (.10, .03, .60), TMA).ball((0, 0, 0), (.09, .04, .09), ZLT, 1).poly([(-.12, -.02, .46), (.12, -.02, .46), (0, -.02, .66)], TMA)
RUC_H = mest("casa", g_)
g_ = Obj("Rucicka_m").box((0, 0, .36), (.065, .03, .98), TMA).poly([(-.08, -.02, .78), (.08, -.02, .78), (0, -.02, .96)], TMA)
RUC_M = mest("casa", g_)
KOULE = mest("casa", Obj("Koule").ball((0, 0, 0), (.48,) * 3, ZLT, 2))
g_ = rot(Obj("Zvon"), [(0, .52), (.12, .50), (.22, .40), (.27, .10), (.40, -.10), (.36, -.12), (.22, .08), (0, .36)], ZLT, 14).cyl((0, 0, .05), (0, 0, -.18), .02, .05, KOV, 6)
ZVONY = [mest("casa", g_)]
for _ in range(2):
    o_ = ZVONY[0].copy()
    sc.collection.objects.link(o_)
    ZVONY.append(mest("casa", o_))


def presun(o, M):
    """Pohne částí města i její zmenšeninou."""
    o.matrix_world = M
    if o in MINI_D:
        i = next(i for i, (c, _) in enumerate(SNEZITKA["es"]) if c == MINI_D[o])
        SNEZITKA["es"][i] = (MINI_D[o], MINI @ M)


def hodiny(t):
    """Ručičky dojdou na dvanáctou přesně s prvním úderem; zlatá koule sjede po stožáru; velký zvon se kýve při každém úderu."""
    m = float(k(t, (10.7, -1.), (13.4, -.45, "l"), (UDER[0], 0., "l"), (60., .7, "l")))
    presun(RUC_M, T(0, 8.585, HOD.z) @ R4(6 * m, "Y")), presun(RUC_H, T(0, 8.60, HOD.z) @ R4(.5 * m, "Y"))
    presun(KOULE, T(0, 9.95, float(k(t, (11.6, 17.35), (13.1, 15.75, "i"), (13.25, 15.95), (13.4, 15.75)))))
    u = [t - z for z in UDER if 0 <= t - z < 3.]
    kyv = 26 * math.sin(2 * math.pi * 1.1 * u[0]) * math.exp(-1.1 * u[0]) if u else 0
    c = 18 * math.sin(2 * math.pi * 1.7 * (t - 13.6)) * w(t, 13.6, 16.6) if t < 17.4 else 0
    presun(ZVONY[0], T(0, 9.95, 14.55) @ R4(kyv, "X") @ T(0, 0, -.55) @ Z4(1.15))
    for z_, sg in ((ZVONY[1], -1), (ZVONY[2], 1)):
        presun(z_, T(sg * .62, 9.95, 14.25) @ R4(c * sg, "X") @ T(0, 0, -.42) @ Z4(.62))


# ============================================================================ dav
DAV_M = {}
if os.path.exists(f"{HERE}/postavy/dav_es/dav_es.blend"):
    with bpy.data.libraries.load(f"{HERE}/postavy/dav_es/dav_es.blend") as (a_, b_):
        b_.meshes = [n for n in a_.meshes if n.startswith("dav_")]
    for m_ in b_.meshes:
        i_, p_ = map(int, m_.name.split(".")[0].split("_")[1:])
        DAV_M[i_, p_] = m_
        for x_ in m_.materials:                                # i na lidi v dálce padá mlha
            if x_ and "obrys" not in x_.name:
                D.mlz(x_)


class Dav:
    """Lidé na náměstí: stojí čelem k hodinám, při úderech jedí, na konci jásají a skáčou."""
    def __init__(self):
        q, self.L = random.Random(21), []
        for i in range(400):
            x, y = q.uniform(-10.5, 10.5), q.uniform(-10.5, 6.3)
            if math.hypot(x, y) > 11 or abs(x) < 2.2 and -7.0 < y < .4 or any(math.hypot(x - a, y - b) < c for a, b, c in ((-5.5, -5, 1.9), (6.4, -5, 3.4), (-7.1, 3.6, 2.3), (8.2, 1.4, 2.4), *((a, b, .6) for a, b in SVETLA_LUC), (-2.6, -7.2, 1.2), (2.4, -7.6, 1.2))):
                continue
            if any(math.hypot(x - o.x, y - o.y) < .84 for o in (z[1] for z in self.L)):
                continue
            j = q.randrange(10)
            o = bpy.data.objects.new("Dav", DAV_M[j, 0])
            sc.collection.objects.link(o)
            self.L.append((mest("dav", o), V((x, y, 0)), j, 180 + q.uniform(-22, 22), q.random(), q.uniform(.94, 1.05)))
            if len(self.L) > 74:
                break
        self.n = len(self.L)
        for i, (x, y) in enumerate(((-1.7, -4.3), (-.75, -4.7), (.30, -4.4), (1.25, -4.8), (2.0, -4.2), (-1.3, -5.7), (-.2, -5.9), (.85, -5.8), (1.8, -5.9), (-2.0, -6.6), (.35, -6.9), (1.5, -7.0))):
            j = (0, 5, 2, 7, 1, 8, 4, 9, 0, 7, 8, 2)[i]
            o = bpy.data.objects.new("Dav", DAV_M[j, 0])
            sc.collection.objects.link(o)
            self.L.append((mest("dav", o, mini=False), V((x, y, 0)), j, 180 + q.uniform(-14, 14), q.random(), 1.))

    def set(self, t, jen=None, M_=I4, zpet=False, na=None, let=0., poza=None, kam=None):
        """jen(x, y) = koho ukázat; zpet = i lidé hned za rodinou; na = všichni koukají na bod; kam = kamera (kdo by stál těsně u ní, není); let = beztíže; poza = všem stejná; M_ = naklonění světa."""
        uder = [t - z for z in UDER if 0 <= t - z < 3.]
        for i, (o, p, j, yaw, f, v) in enumerate(self.L):
            if jen and not jen(p.x, p.y) or i >= self.n and not zpet or kam and math.hypot(p.x - kam[0], p.y - kam[1]) < 1.9:
                o.hide_render = True
                continue
            if t < UDER[0]:
                poz, z = 0, .02 * abs(math.sin(t * 5 + f * 9))
            elif t < 50.4:
                u = uder[0] - .12 * f if uder else 9
                poz, z = (1, .035 * math.sin(math.pi * min(1, max(0, u) / .3))) if .02 < u < .75 + .5 * f else (0, .02 * abs(math.sin(t * 4 + f * 9)))
            else:
                poz, z = 2, .26 * abs(math.sin(t * 5.2 + f * 6))
            if poza is not None:
                poz, z = poza, z * (poza == 2)
            if na:
                yaw = math.degrees(math.atan2(na[0] - p.x, p.y - na[1]))
            me = DAV_M[j, poz]
            if o.data != me:
                o.data = me
            o.matrix_world = M_ @ T(p.x, p.y, z + let * (.5 + 4.5 * f)) @ R4(yaw + 5 * math.sin(t * 1.3 + f * 9), 70 * let * math.sin(f * 30 + t * .8), 70 * let * math.cos(f * 23 + t * .7)) @ Z4(v)


DAV = Dav() if DAV_M else None
# ============================================================================ skleněná kopule zevnitř, obloha = pokoj
KUP = sklo("es_kopule", "#BBD4FF", .16, .05)
for n_ in [n for n in KUP.node_tree.nodes if n.type == "BSDF_GLOSSY"]:      # lesk by ve 4 vzorcích zrnil
    KUP.node_tree.nodes.remove(n_)
g_ = rot(Obj("Kopule"), [(R_KUP * math.cos(rad(a)), Z_KUP + R_KUP * math.sin(rad(a))) for a in range(-21, 91, 6)], KUP, 40)
KOPULE = mest("kopule", g_, stin=False, mini=False)
for q_ in KOPULE.data.polygons:
    q_.use_smooth = True
KOPULE.visible_diffuse = KOPULE.visible_glossy = False
ODL = D.sm("es_odlesk", "#DCEBFF", em=.55, mlh=False)          # malované odlesky oken na skle
g_ = Obj("Odlesky")
for a0_, a1_, e0_, e1_ in ((108, 118, 38, 62), (120, 124, 34, 60), (58, 66, 48, 66), (-62, -52, 40, 62), (-50, -46, 38, 58), (-128, -121, 46, 64)):
    n_ = 6
    f_ = lambda u, v: V((0, 0, Z_KUP)) + V((math.cos(rad(a0_ + (a1_ - a0_) * u)) * math.cos(rad(e0_ + (e1_ - e0_) * v)), math.sin(rad(a0_ + (a1_ - a0_) * u)) * math.cos(rad(e0_ + (e1_ - e0_) * v)), math.sin(rad(e0_ + (e1_ - e0_) * v)))) * (R_KUP - .1)
    for i_ in range(n_):
        g_.poly([f_(0, i_ / n_), f_(1, i_ / n_), f_(1, (i_ + 1) / n_), f_(0, (i_ + 1) / n_)], ODL)
ODLESKY = mest("kopule", g_, stin=False, mini=False)
ODLESKY.visible_diffuse = ODLESKY.visible_glossy = False
nt_ = ODL.node_tree                                            # odlesk jen prosvítá
b_, o_, x_, t_ = bsdf(ODL), next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL"), nt_.nodes.new("ShaderNodeMixShader"), nt_.nodes.new("ShaderNodeBsdfTransparent")
x_.inputs[0].default_value = .16
nt_.links.new(t_.outputs[0], x_.inputs[1]), nt_.links.new(b_.outputs[0], x_.inputs[2]), nt_.links.new(x_.outputs[0], o_.inputs[0])


OTOC = None                                                    # uzel, kterým se pokoj za sklem točí (když sněžítko padá)


def obloha():
    """Nad městem je vidět rozmazaný obrovský pokoj, nahoře půlnoční modř."""
    global OTOC
    w_ = bpy.data.worlds.new("Svet_mesto")
    w_.use_nodes = True
    nt = w_.node_tree
    bg, out = next(n for n in nt.nodes if n.type == "BACKGROUND"), next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    N = lambda t: nt.nodes.new("ShaderNode" + t)
    tc, mp, im, mx, lp, b2, ms, hs = N("TexCoord"), N("Mapping"), N("TexEnvironment"), N("Mix"), N("LightPath"), N("Background"), N("MixShader"), N("HueSaturation")
    OTOC = mp
    mx.data_type, mx.inputs[0].default_value = "RGBA", .62
    im.image = bpy.data.images.load(PANO, check_existing=True)
    mx.inputs[7].default_value = srgb("#16297A")
    hs.inputs["Saturation"].default_value = 1.15
    L_ = nt.links.new
    L_(tc.outputs["Generated"], mp.inputs[0]), L_(mp.outputs[0], im.inputs[0]), L_(im.outputs[0], hs.inputs["Color"]), L_(hs.outputs[0], mx.inputs[6]), L_(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.25
    b2.inputs[0].default_value, b2.inputs[1].default_value = srgb("#5E6FBC"), .85      # rozptýlené světlo scény
    L_(lp.outputs["Is Camera Ray"], ms.inputs[0]), L_(b2.outputs[0], ms.inputs[1]), L_(bg.outputs[0], ms.inputs[2]), L_(ms.outputs[0], out.inputs[0])
    w_.light_settings.distance = 2.5
    return w_


if os.path.exists(PANO):
    SVETY["mesto"] = obloha()


class Snih:
    """Sníh ve sněžítku: vločky krouží v kopuli a pomalu klesají; vir = zatřesení."""
    def __init__(self, n=900):
        m = mat("es_vlocka", "#FFFFFF", .8, .9)
        m.cycles.emission_sampling = "NONE"
        self.v, self.B = Vlocky(n, m), np.random.default_rng(17).random((n, 6))
        o = sc.collection.objects["Vlocky"]
        o.name, o.visible_glossy = "Snih_mesto", False
        MESTO.setdefault("snih", []).append(o)

    def set(self, t, kde, vir=0., nahoru=0.):
        B, c = self.B, np.array(V(kde))
        a = 2 * np.pi * B[:, 0] + (.05 + .9 * vir) * t * (.5 + B[:, 3])
        r_ = 15 * np.sqrt(B[:, 1])
        P = np.stack([r_ * np.cos(a) + .3 * np.sin(t * .9 + B[:, 3] * 40), r_ * np.sin(a) + .3 * np.sin(t * .8 + B[:, 4] * 40), (B[:, 2] * 17 - (.8 - nahoru) * t * (.7 + .5 * B[:, 5])) % 17], 1)
        s = (.018 + .022 * B[:, 5]) * np.clip(np.linalg.norm(P - c, axis=1) / 5 - .24, 0, 1) * (P[:, 0] ** 2 + P[:, 1] ** 2 + (P[:, 2] - Z_KUP) ** 2 < 16.6 ** 2)
        self.v.set(P, s)


SNIH_M = Snih()
# ============================================================================ 5 světla města
SV = lambda jm, druh, kde, cil, e, c, **kw: (lambda o: SV_MESTA.update({o: e}) or o)(lampa(jm, druh, kde, cil, 0, c, **kw))
for s_ in (-1, 1):                                             # zlaté nasvícení průčelí zdola a věže
    SV(f"Es_fas{s_}", "AREA", (s_ * 5.6, 3.6, .5), (s_ * 4.2, 8.3, 5.0), 620, "#FFB45E", size=1.6)
SV("Es_vez", "SPOT", (0, 2.2, 7.2), (0, 9.3, 12.4), 1400, "#FFC67E", spot_size=rad(56), spot_blend=.5, shadow_soft_size=.4)
SV("Es_mesic", "SUN", (0, 0, 20), (3.5, 5.5, 0), .55, "#7F9BFF", angle=.25)
SV("Es_kruh", "AREA", (0, -1.5, 7.2), (0, -1.5, 0), 420, "#FFCB8A", size=6.5)
SV("Es_celo", "AREA", (0, 6.6, 5.6), (0, -5, .8), 900, "#FFBE74", size=5.)      # záře průčelí na tváře davu
SV("Es_jih", "AREA", (0, -9.5, 5.2), (0, -6.5, 0), 260, "#FFC98C", size=5.)
for i_, (x_, y_) in enumerate(SVETLA_LUC[2:4]):
    SV(f"Es_luc{i_}", "POINT", (x_, y_, 3.9), (0, 0, 0), 120, "#FFC27A", shadow_soft_size=.3)
for o_ in SV_MESTA:
    o_.visible_glossy = False


for m_ in {m for o in LIDE[A] for m in o.data.materials if m}:      # obří kocour za sklem je v oparu
    D.mlz(m_)
VLNA = mest("vlna", rot(Obj("Vlna"), [(.965, 0), (1., .02), (1., -.02), (.965, 0)], D.sm("es_vlna", "#A9CCFF", em=1.0, mlh=False), 40), stin=False, mini=False)


def obri(t, kde=(-9., -40., -24.), yaw=172, vel=112, **kw):
    """Arny za sklem sněžítka: z náměstí je vysoký jako mrakodrap."""
    hrbe(t, T(*kde) @ Z4(vel), (0, 0, 0), yaw, **kw)


def vlna(t, t0, kde, dl=.8, R=5.):
    """Kruh na skle po ťuknutí drápem."""
    u = (t - t0) / dl
    VLNA.hide_render = not 0 < u < 1
    if 0 < u < 1:
        n = (V(kde) - V((0, 0, Z_KUP))).normalized()
        VLNA.matrix_world = T(V((0, 0, Z_KUP)) + n * (R_KUP - .15)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Z4(.4 + R * u ** .6)


def mesto(t, bez=(), kde=(0, -6, 1.5), jen=None, zpet=False, vir=0., nahoru=0., **dav):
    """Zapne město v čase t; kde = kamera (kvůli vločkám), jen = výběr davu."""
    scena("mesto", bez)
    hodiny(t), SNIH_M.set(t, kde, vir, nahoru)
    OTOC.inputs["Rotation"].default_value = (0, 0, rad(-50))
    VLNA.hide_render = True
    if DAV and "dav" not in bez:
        DAV.set(t, jen, zpet=zpet, kam=kde, **dav)


if __name__ == "__main__" and "--" in sys.argv:
    vyst_, co_ = sys.argv[sys.argv.index("--") + 1:][:2]
    t_ = 12.6
    mesto(t_, ("girl_s",) if co_ == "celek" else (), zpet=co_ == "zpet")
    if co_ in ("zpet", "jih"):
        obri(t_), vlna(t_, t_ - .25, (-4, -14, 9))
    if co_ in ("celek", "blizko", "zpet"):
        vlasy(M, lambda t: {**stuj(M, -.72, -2.2, 0 if co_ != "zpet" else 180, L=(.25, -.25, 1.2), pest=(30, 30)), **tvar(t, None, .9)}, t_)
        hraj(J, {**stuj(J, .75, -2.1, 0 if co_ != "zpet" else 180), **tvar(t_, None, .9, tvare=1.)}), hraj(K, {**stuj(K, .02, -2.6, 0 if co_ != "zpet" else 180), **tvar(t_, None, .9, tvare=1.)})
    KAM_ = dict(celek=((.6, -12.6, 1.7), (0, 4, 5.9), 66), blizko=((.05, -5.6, 1.15), (0, 2, 2.35), 56), zpet=((.1, 1.0, 1.35), (0, -4, 1.7), 58), vez=((1.5, -1.5, 9.5), (0, 9, 12.6), 40), vychod=((-4, -1, 2.2), (12, -1.5, 3.6), 66), zapad=((3, -1, 2.2), (-9, 1.0, 3.2), 66), jih=((0, 5, 3.4), (1.5, -8, 2.8), 70))
    if co_ in KAM_:
        kamera(*KAM_[co_]), SNIH_M.set(t_, KAM_[co_][0])
    elif co_ == "mini":
        scena("byt"), hodiny(t_)
        do_rady()
        arny(t_, KOCKA_K, -20), kamera((.10, 1.62, .90), (.165, 2.325, .785), 22)
    svetla(1.9, 1.6)
    r.resolution_percentage, sc.cycles.samples = 50, 8
    r.filepath = vyst_
    bpy.ops.render.render(write_still=True)
