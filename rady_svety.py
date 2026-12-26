"""Světy jednotlivých rad: aréna s obřím telefonem, vrátnice, raketová rampa a vesmír, sklad visaček, pekárna, kino a metro."""
from functools import cache

from rady_svet import *          # noqa: F401,F403


def displej(s, jm, x, y, z, w_, h, r_=.1, yaw=0, svit="#9FB8FF", sila=.8, m=None, ob=None):
    """Obrazovka na kulise: klíčovaná deska s okrajem; líc −Y."""
    d = deska_zaobl(jm + "_disp", w_, h, r_, .004, klic(jm + "_klic", svit, sila), 4)
    d.matrix_world = T((x, y, z)) @ R4(yaw)
    do_sady(s, d)
    if m:
        q = deska_zaobl(jm + "_ram", w_ + .16, h + .16, r_ + .08, .14, m, 4)
        q.matrix_world = T((x, y, z)) @ R4(yaw) @ T((0, .075, 0))
        do_sady(s, q)
    obrazovka(jm, d, [(-w_ / 2, -.002, h / 2), (w_ / 2, -.002, h / 2), (w_ / 2, -.002, -h / 2), (-w_ / 2, -.002, -h / 2)])
    if ob:
        VYCHOZI[jm] = ob
    return d


def svisle(jm, B, r_, m):
    """Tyče: seznam dvojic bodů."""
    o = Obj(jm)
    for a, b in B:
        o.cyl(a, b, r_, r_, m, 6)
    return o.done()


# ============================================================================ RADA 1: aréna s obřím telefonem
MISTA = np.array([(-5.15 + c * .31, 1.15 + v * .30, (v + 1) * .16) for v in range(10) for c in range(10)])      # sto míst na tribuně
RUKA_Y, TEL_Y = 1.86, 2.28


@kulisa("telefon")
def arena():
    s = "telefon"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#4A4FC0", .62)
    F1, F2, F3, F4 = mat("a_fial1", "#33227E", .38), mat("a_fial2", "#40309A", .42), mat("a_fial3", "#6A4BE0", .6), mat("a_tma", "#1B1242", .5)
    OR, CY, RU, ZL = mat("a_oranz", "#FF8426", .5, em=1.0), mat("a_cyan", "#22D3FF", .5, em=.95), mat("a_ruz", "#FF3D94", .5, em=.95), mat("a_zlu", "#FFC93C", .5, em=.9)
    o = Obj("a_podlaha")
    for i in range(-9, 9):
        for j in range(-7, 8):
            o.box((i + .5, j + .5, -.03), (.985, .985, .06), F1 if (i + j) % 2 else F2)
    D_(o.done(.01))
    # pódium s telefonem
    o = Obj("a_podium")
    o.cyl((0, 2.35, 0), (0, 2.35, .20), 1.75, 1.62, F4, 28), o.cyl((0, 2.35, .07), (0, 2.35, .12), 1.77, 1.75, OR, 28), o.cyl((0, 2.35, .20), (0, 2.35, .24), 1.50, 1.50, F3, 28)
    D_(o.done())
    q = deska_zaobl("a_telefon", 1.76, 3.62, .24, .20, mat("a_telo", "#101018", .25), 6)
    q.matrix_world = T((0, TEL_Y + .105, 2.05))
    D_(q)
    q = trubka("a_telefon_neon", [(x, TEL_Y + .02, 2.05 + z) for x, z in zaobl(1.80, 3.66, .26, 6)], .028, OR, True)
    D_(q)
    displej(s, "telefon", 0, TEL_Y, 2.05, 1.60, 3.466, .17, ob=("feed", dict(poz=1)))
    D_(lampa("a_telefon_s", "AREA", (0, TEL_Y - .15, 2.0), (0, -2, 1.2), 70, "#9FB8FF", size=1.6))
    # tribuna
    o = Obj("a_tribuna")
    for v in range(10):
        o.box((-3.75, 1.15 + v * .30, (v + 1) * .08), (3.36, .30, (v + 1) * .16), F3 if v % 2 else F2)
        if v % 3 == 0:
            o.box((-3.75, 1.15 + v * .30 - .152, (v + 1) * .16 - .03), (3.30, .012, .03), CY)
    o.box((-5.50, 2.5, .9), (.10, 3.1, 1.8), F4), o.box((-2.0, 2.5, .55), (.08, 3.1, 1.1), F4)
    D_(o.done(.008))
    # počitadlo nad tribunou a druhé vpravo
    displej(s, "tabule", -3.75, 4.35, 3.05, 2.9, .95, .08, m=F4, svit="#FF9C6B", ob=("pocitadlo", dict(cislo="100", popis="diváků", w_=1160, h=380)))
    displej(s, "citac", 3.55, 3.1, 2.55, 2.3, .95, .08, yaw=-14, m=F4, svit="#FF9C6B", ob=("pocitadlo", dict(cislo="SHORTS", popis="aréna", ikona=False, barva=(120, 220, 255), w_=920, h=380)))
    D_(svisle("a_nohy", [((-5.1, 4.45, 0), (-5.1, 4.45, 3.4)), ((-2.4, 4.45, 0), (-2.4, 4.45, 3.4)), ((2.55, 3.45, 0), (2.55, 3.45, 2.9)), ((4.55, 2.95, 0), (4.55, 2.95, 2.9))], .05, KOV))
    # pozadí: svítící panely do oblouku
    B = ["#2B1F7A", "#3A2BA0", "#4C36C4", "#6340D8", "#7B4BE4", "#6340D8", "#4C36C4", "#3A2BA0", "#2B1F7A"]
    for i in range(17):
        a = rad(8 + i * 10.25)
        x, y = 9.4 * math.cos(a), .6 + 7.6 * math.sin(a)
        o = Obj(f"a_panel{i}")
        h = 4.6 + 1.1 * math.sin(i * 1.7)
        o.box((0, 0, h / 2), (1.62, .16, h), mat(f"a_p{i % 9}", B[i % 9], .7))
        for z, m, l in ((.45 + (i % 3) * .5, (CY, RU, OR)[i % 3], 1.1), (h - .5 - (i % 2) * .4, (RU, ZL, CY)[i % 3], .8)):
            o.box((-.1 + .1 * (i % 3), -.095, z), (l, .02, .06), m)
        q = o.done(.01)
        q.matrix_world = T((x, y, 0)) @ R4(math.degrees(a) - 90)
        D_(q)
    # příhrada se světlomety
    o = Obj("a_prihrada")
    for y, z in ((.8, 5.0), (1.2, 5.0), (1.0, 5.35)):
        o.cyl((-6.5, y, z), (6.5, y, z), .035, .035, KOV, 6)
    for i in range(26):
        x = -6.5 + i * .5
        o.cyl((x, .8, 5.0), (x + .25, 1.0, 5.35), .016, .016, KOV, 5), o.cyl((x + .25, 1.0, 5.35), (x + .5, 1.2, 5.0), .016, .016, KOV, 5)
    for i in range(7):
        x = -5.4 + i * 1.8
        o.cyl((x, 1.0, 4.95), (x, .80, 4.55), .13, .19, F4, 10), o.cyl((x, .805, 4.56), (x, .79, 4.53), .165, .165, (OR, CY, RU, ZL)[i % 4], 10)
    D_(o.done())
    # reproduktory, megafon, stopky, popcorn, visící srdíčka a znaky přehrávání
    for x, y, a in ((2.15, 3.55, -8), (5.2, 2.2, -24)):
        o = Obj(f"a_repro{x}")
        o.box((0, 0, .95), (.86, .7, 1.9), F4)
        for z, r_ in ((1.42, .24), (.62, .34)):
            o.cyl((0, -.355, z), (0, -.34, z), r_, r_, mat("a_repro", "#2B2B38", .6), 16), o.cyl((0, -.36, z), (0, -.35, z), r_ * .4, r_ * .4, RU, 10)
        q = o.done(.03)
        q.matrix_world = T((x, y, 0)) @ R4(a)
        D_(q)
    poloz(s, "stopky", 5.5, 2.9, .0, -22, 4.6), poloz(s, "megafon", 2.15, 3.45, 1.92, -30, 1.7), poloz(s, "popcorn", -2.0, .72, 0, 0, 1.8), poloz(s, "popcorn", -5.5, .70, 0, 40, 1.8), poloz(s, "kuzel", 1.95, 1.15, 0, 0, .8)
    for i, (x, y, z, m) in enumerate(((-2.1, 5.2, 4.2, .5), (2.9, 5.0, 4.3, .62), (5.6, 4.2, 3.9, .45), (-5.9, 4.9, 4.4, .55))):
        q = poloz(s, "srdce", x, y, z, 12 - i * 9, 1.)
        k_ = m / max(q.dimensions.x, 1e-3)
        q.matrix_world = T((x, y, z)) @ R4(12 - i * 9) @ zv(k_)
        D_(svisle(f"a_lanko{i}", [((x, y, z + m * .8), (x, y, 6.5))], .008, KOV))
    for i, (x, y, z, v) in enumerate(((.0, 5.6, 4.75, .55), (4.3, 5.2, 4.75, .42), (-4.2, 5.8, 4.9, .42))):
        D_(*play(f"a_play{i}", x, y, z, v, CERVENA, BILA, .12)), D_(svisle(f"a_lankop{i}", [((x, y, z + v / 2), (x, y, 6.6))], .008, KOV))
    # světla
    D_(lampa("a_klic", "AREA", (-3.0, -4.6, 5.2), (0, .8, 1.0), 900, "#FFF0DE", size=2.4, shape="DISK")), D_(lampa("a_prava", "AREA", (5.4, -2.6, 4.2), (.5, 1.2, 1.0), 330, "#FF9A5C", size=1.8, shape="DISK"))
    D_(lampa("a_zada", "AREA", (1.5, 5.6, 5.4), (-.5, .5, 1.0), 420, "#5C8DFF", size=2.0, shape="DISK")), D_(lampa("a_tribuna_s", "AREA", (-3.6, -.8, 4.8), (-3.8, 2.6, .8), 260, "#FFFFFF", size=1.6, shape="DISK")), D_(lampa("a_panely", "AREA", (0, 3.6, 5.6), (0, 8.5, 2.4), 420, "#8F7BFF", size=4))


@cache
def dav():
    return Figurky("dav", 100, .40, 3)


@cache
def smycka():
    """Provaz kolem hloučku."""
    q = trubka("smycka", [(.62 * math.cos(a * math.pi / 9), .62 * math.sin(a * math.pi / 9), 0) for a in range(18)], .024, mat("provaz", "#E8C27A", .9), True)
    return vlastni(spoj_do(q))


@cache
def provaz():
    return tyc("provaz", .022, mat("provaz", "#E8C27A", .9), 8)


@cache
def roleta():
    """Roleta, která zakryje telefon: horní hrana v počátku, výška 1 (natahuje se)."""
    o = Obj("roleta")
    for i in range(14):
        o.box((0, 0, -(i + .5) / 14), (1.72, .05, 1 / 14 * .92), mat("rol1", "#5B4BB8", .8) if i % 2 else mat("rol2", "#3B2F8C", .8))
    o.box((0, -.01, -1.0), (1.76, .09, .022), mat("a_oranz", "#FF8426", .5, em=1.0))
    return vlastni(pevne(o.done()))


@cache
def film():
    """Filmový pás s dílky po pěti vteřinách; počátek vlevo, délka 1 dílku = .36 m."""
    def f(jm, n, zac):
        o = Obj(jm)
        for i in range(n):
            x = (i + .5) * .36
            o.box((x, 0, 0), (.352, .022, .50), CERNA), o.box((x, -.013, 0), (.30, .006, .30), mat("film_ok" if zac else "film_ne", "#7CF0B4" if zac else "#FF8C8C", .6, em=.35))
            for j in range(4):
                for z in (.205, -.205):
                    o.box((x - .135 + j * .09, -.013, z), (.045, .006, .045), BILA)
        q = pevne(o.done())
        L = []
        for i in range(n):
            p = text(f"{jm}_t{i}", f"{(i + 1 + (0 if zac else 4)) * 5}", .15, CERNA, .003)
            p.matrix_world = T(((i + .5) * .36, -.020, 0))
            L.append(p)
        return vlastni(spoj_do(q, *L))
    return f("film_a", 4, True), f("film_b", 8, False)


ROBOT = cache(lambda i=0: Robot(i))


def krychlak(jm, L):
    """Mraky / keře z koulí: seznam (x, y, z, r, materiál)."""
    o = Obj(jm)
    for x, y, z, r_, m in L:
        o.ball((x, y, z), (r_, r_ * .8, r_ * .72), m, 1)
    return o.done()


def napis_do(s, jm, tx, vel, m, x, y, z, yaw=0, hl=.03):
    q = text(jm, tx, vel, m, hl)
    q.matrix_world = T((x, y, z)) @ R4(yaw)
    do_sady(s, q)
    return q


# ============================================================================ RADA 2: vstupní brána, pás s videi a robot hlídač
@kulisa("vstup")
def vstup():
    s = "vstup"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#9FDDEB", .85)
    TY, TY2, ZL, KR, SE, TM = mat("v_tyr", "#17B8A6", .7), mat("v_tyr2", "#0E8C86", .7), mat("v_zlu", "#FFC21F", .65), mat("v_krem", "#FFF3D6", .8), mat("v_seda", "#C9D6D8", .8), mat("v_tma", "#12464C", .7)
    o = Obj("v_zem")
    for i in range(-8, 9):
        for j in range(-6, 9):
            o.box((i * 1.0, j * 1.0, -.03), (.97, .97, .06), KR if (i + j) % 2 else SE)
    o.box((0, -.3, .005), (2.0, 9.0, .012), TY2)
    for i in range(4):                                              # šipky ke vstupu
        o.poly([(-.55, -4.2 + i * 1.15, .014), (0, -3.6 + i * 1.15, .014), (.55, -4.2 + i * 1.15, .014), (.55, -3.95 + i * 1.15, .014), (0, -3.35 + i * 1.15, .014), (-.55, -3.95 + i * 1.15, .014)], ZL)
    D_(o.done(.008))
    # brána: dva pruhované sloupy, tabule a svítící znak
    o = Obj("v_brana")
    for sx in (-1, 1):
        for i in range(8):
            o.box((sx * 1.55, 2.3, .20 + i * .40), (.56, .56, .40), (ZL, TY)[i % 2])
        o.box((sx * 1.55, 2.3, 3.28), (.72, .72, .14), KR), o.ball((sx * 1.55, 2.3, 3.55), (.22, .22, .22), mat("v_koule", "#FFE08A", .4, em=1.0), 1)
    o.box((0, 2.3, 3.05), (3.7, .34, .86), TY2), o.box((0, 2.12, 3.05), (3.5, .03, .70), mat("v_tab", "#0B5D60", .6))
    D_(o.done(.02))
    napis_do(s, "v_napis", "VSTUP PRO TVŮRCE", .30, mat("v_svit", "#FFE27A", .4, em=1.05), 0, 2.09, 3.05)
    D_(*play("v_play", 0, 2.3, 3.86, .62, CERVENA, BILA, .16))
    # plot, za ním dav, stromy a barevné domy
    B = [((x, 2.35, 0), (x, 2.35, 1.15)) for x in [-7.5 + i * .45 for i in range(12)] + [2.2 + i * .45 for i in range(12)]]
    D_(svisle("v_plot", B + [((-7.6, 2.35, z), (-2.0, 2.35, z)) for z in (.45, 1.05)] + [((2.0, 2.35, z), (7.5, 2.35, z)) for z in (.45, 1.05)], .035, KR))
    g = random.Random(6)
    CB = ["#FF8F6B", "#FFD166", "#38C7B8", "#5AA9E6", "#F7F0E0", "#FF6F91"]
    for i in range(15):
        o = Obj(f"v_dum{i}")
        h, b = g.uniform(2.6, 6.0), g.uniform(1.3, 2.0)
        x = -11.5 + i * 1.65
        m = mat(f"v_dm{i % 6}", CB[i % 6], .85)
        o.box((x, 9 + (i % 2) * 1.2, h / 2), (b, 1.4, h), m), o.box((x, 9 + (i % 2) * 1.2, h + .08), (b + .14, 1.54, .16), KR)
        for a in range(int(h / .85)):
            for c in range(3):
                o.box((x + (c - 1) * b * .29, 9 + (i % 2) * 1.2 - .71, .6 + a * .85), (b * .17, .03, .46), mat("v_okno", "#FFF7D1", .5, em=.5) if g.random() < .45 else mat("v_okno2", "#2F7F93", .3))
        D_(o.done(.01))
    ZE, ZE2, KM = mat("v_list", "#3FB56B", .85), mat("v_list2", "#2B9A5C", .85), mat("v_kmen", "#9A6235", .8)
    for i, (x, y, m) in enumerate(((-6.4, 4.6, 1.1), (-4.2, 5.6, 1.3), (4.3, 5.4, 1.25), (6.6, 4.4, 1.05), (-8.6, 5.4, 1.3), (8.8, 5.6, 1.3))):
        o = Obj(f"v_strom{i}")
        o.cyl((x, y, 0), (x, y, 1.3 * m), .13 * m, .09 * m, KM, 7)
        for a, b, c, q in ((0, 0, 1.9, .75), (.42, .1, 1.55, .5), (-.45, -.1, 1.6, .52), (.1, 0, 2.45, .48)):
            o.ball((x + a * m, y + b * m, c * m), (q * m,) * 3, ZE if a >= 0 else ZE2, 1)
        D_(o.done())
    MR = mat("v_mrak", "#FFFFFF", .95, em=.35)
    for i, (x, y, z, m) in enumerate(((-6, 14, 7.6, 1.4), (1.5, 15, 8.8, 1.7), (8, 14, 7.4, 1.3))):
        D_(krychlak(f"v_mrak{i}", [(x + a * m, y, z + b * m, c * m, MR) for a, b, c in ((-1.1, 0, .6), (0, .2, .9), (1.0, -.05, .65), (1.8, -.15, .4))]))
    # vrátnice vpravo
    o = Obj("v_budka")
    o.box((3.25, 1.55, .55), (1.5, 1.3, 1.1), TY), o.box((3.25, 1.55, .12), (1.56, 1.36, .24), TM), o.box((3.25, 1.55, 2.46), (1.8, 1.6, .16), ZL), o.box((3.25, 1.55, 2.60), (1.5, 1.3, .14), TY2)
    for x in (2.55, 3.95):
        for y in (.95, 2.15):
            o.box((x, y, 1.75), (.09, .09, 1.35), KR)
    o.box((3.25, .82, 1.13), (1.64, .22, .07), ZL)
    D_(o.done(.015))
    displej(s, "semafor", 3.25, .73, 2.46, 1.5, .15, .03, svit="#FFE9A0", sila=.3, ob=("prouzek", dict(s="KONTROLA", barva=(255, 214, 102))))
    # pás s rentgenem vlevo
    o = Obj("v_pas")
    o.box((-3.3, .75, .62), (4.6, .86, .16), CERNA), o.box((-3.3, .30, .62), (4.6, .05, .24), ZL), o.box((-3.3, 1.20, .62), (4.6, .05, .24), ZL)
    for i in range(12):
        o.cyl((-5.45 + i * .39, .30, .69), (-5.45 + i * .39, 1.20, .69), .035, .035, KOV, 6)
    for x in (-5.3, -4.0, -2.6, -1.3):
        o.box((x, .42, .28), (.09, .09, .56), TM), o.box((x, 1.08, .28), (.09, .09, .56), TM)
    o.box((-2.9, .75, 1.62), (1.5, 1.24, .34), TY), o.box((-2.9, .18, 1.14), (1.5, .10, .90), TY), o.box((-2.9, 1.32, 1.14), (1.5, .10, .90), TY), o.box((-2.9, .75, 1.84), (1.2, .9, .12), ZL)
    D_(o.done(.012))
    displej(s, "rentgen", -2.9, .12, 1.22, 1.16, .56, .05, svit="#8CFFDE", sila=.5, ob=("pocitadlo", dict(cislo=0, popis="videí za den", ikona=False, barva=(140, 255, 222), w_=720, h=348)))
    napis_do(s, "v_kontrola", "KONTROLA VIDEÍ", .13, BILA, -2.9, .11, 1.62, hl=.01)
    poloz(s, "turniket", 1.15, 1.5, 0, 0, 1.05), poloz(s, "kuzel", -1.25, -.6, 0, 0, 1.), poloz(s, "kuzel", 2.0, -.7, 0, 10, 1.), poloz(s, "monstera", 4.55, .7, 0, 0, 1.1), poloz(s, "monstera", -5.6, 1.7, 0, 60, 1.1), poloz(s, "kaktus", 3.72, .82, 1.165, 0, .8), poloz(s, "kos", 5.35, 1.3, 0, 20, 1.0)
    # vlajky
    o = Obj("v_vlajky")
    for i, x in enumerate((-6.3, 6.4)):
        o.cyl((x, 2.6, 0), (x, 2.6, 4.4), .05, .035, KOV, 6), o.box((x + .62, 2.6, 4.0), (1.15, .02, .70), CERVENA), o.poly([(x + .42, 2.585, 3.80), (x + .86, 2.585, 4.0), (x + .42, 2.585, 4.20)], BILA)
    D_(o.done())
    D_(lampa("v_slunce", "SUN", (-6, -8, 12), (.5, 1, 0), 3.6, "#FFF1D2", angle=.06)), D_(lampa("v_vypln", "AREA", (4.5, -4.5, 3.5), (.4, .6, 1.1), 170, "#FFE0B8", size=3)), D_(lampa("v_hlava", "AREA", (.62, -.95, 1.62), (.80, .30, 1.62), 0, "#FFF0DC", size=.35))


@cache
def ZAVORA():
    """Červenobílá závora: počátek v čepu, míří do +X."""
    o = Obj("zavora")
    for i in range(8):
        o.box((.16 + i * .30, 0, 0), (.30, .07, .13), CERVENA if i % 2 else BILA)
    o.box((-.18, 0, 0), (.36, .14, .22), CERNA)
    return vlastni(pevne(o.done(.008)))


@cache
def KAZETA(i=0):
    """Video jako karta s náhledem (vlastní starší videa)."""
    s_ = ["salat", "prani", "vanoce", "silvestr", "kultura", "postel2", "problem", "stavba", "taxi2", "postel"][i % 10]
    o = Obj(f"kaz{i}")
    o.box((0, .0, 0), (.36, .07, .60), [CERVENA, TYRKYS, ZLUTA][i % 3])
    a = pevne(o.done(.02))
    me = bpy.data.meshes.new(f"kaz_f{i}")
    me.from_pydata([(-.15, -.037, -.255), (.15, -.037, -.255), (.15, -.037, .275), (-.15, -.037, .275)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, p in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = p
    m = bpy.data.materials.new(f"kaz_m{i}")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    q = m.node_tree.nodes.new("ShaderNodeTexImage")
    q.image = bpy.data.images.load(os.path.join(HERE, "rady_textury", s_ + ".jpg"), check_existing=True)
    m.node_tree.links.new(q.outputs["Color"], b.inputs["Base Color"]), m.node_tree.links.new(q.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Roughness"].default_value, b.inputs["Emission Strength"].default_value = .7, .25
    me.materials.append(m)
    f = bpy.data.objects.new(f"kaz_f{i}", me)
    sc.collection.objects.link(f)
    p = Obj(f"kaz_p{i}")
    p.poly([(-.05, -.040, -.06), (.07, -.040, .01), (-.05, -.040, .08)], BILA)
    return vlastni(spoj_do(a, f, p.done()))


@cache
def KRABICE_ROBOT():
    """Převlek za robota z krabic: hlava a trup (počátek hlavy = krk, trupu = pas)."""
    K1, K2 = mat("karton", "#C98F55", .9), mat("karton2", "#A8733F", .9)
    h = Obj("kr_hlava")
    h.box((0, .02, .27), (.44, .02, .02), K2)
    for z, d in ((.02, .02), (.50, .02)):
        h.box((0, .0, z), (.46, .44, d), K1)
    h.box((-.22, 0, .26), (.02, .44, .48), K1), h.box((.22, 0, .26), (.02, .44, .48), K1), h.box((0, .21, .26), (.46, .02, .48), K1)
    h.box((0, -.21, .455), (.46, .02, .09), K1), h.box((0, -.21, .045), (.46, .02, .07), K1)
    for x in (-.10, .10):
        h.cyl((x, 0, .51), (x * 1.3, 0, .70), .010, .010, KOV, 6), h.ball((x * 1.3, 0, .72), (.035,) * 3, CERVENA, 1)
    h.box((.10, -.222, .455), (.10, .006, .05), PAPIR2)
    t = Obj("kr_trup")
    t.box((0, 0, .27), (.56, .40, .54), K1), t.box((0, -.205, .33), (.36, .012, .26), mat("karton_b", "#F4EBD8", .9))
    for x, z, m in ((-.10, .38, CERVENA), (0, .38, ZLUTA), (.10, .38, TYRKYS)):
        t.cyl((x, -.212, z), (x, -.24, z), .032, .032, m, 10)
    for i in range(4):
        t.box((-.10 + i * .066, -.214, .27), (.03, .006, .05 + .02 * (i % 2)), CERNA)
    t.box((-.19, -.208, .10), (.10, .006, .05), PAPIR2)
    return vlastni(pevne(h.done(.006))), vlastni(pevne(t.done(.006)))


@cache
def TAJNY():
    """Tajný informátor: velká figurka v kabátě s kloboukem a novinami."""
    KA, KA2 = mat("kabat", "#B08A5B", .85), mat("kabat2", "#8D6B42", .85)
    o = Obj("tajny")
    o.cyl((0, 0, 0), (0, 0, 1.05), .36, .24, KA, 9), o.cyl((0, 0, .60), (0, 0, .68), .315, .305, KA2, 9), o.ball((0, 0, 1.36), (.215, .20, .24), mat("taj_kuze", "#E8B48C", .8), 1)
    o.cyl((0, 0, 1.03), (0, 0, 1.24), .25, .30, KA2, 9), o.cyl((0, 0, 1.50), (0, 0, 1.53), .36, .36, KA2, 12), o.cyl((0, 0, 1.53), (0, 0, 1.75), .21, .17, KA2, 10), o.cyl((0, 0, 1.53), (0, 0, 1.58), .215, .21, CERNA, 10)
    o.box((-.085, -.195, 1.40), (.13, .03, .09), CERNA), o.box((.085, -.195, 1.40), (.13, .03, .09), CERNA), o.box((0, -.2, 1.42), (.06, .02, .02), CERNA)
    for z in (.84, .48, .28):
        o.ball((0, -.30 + (z - .2) * .05, z), (.025,) * 3, CERNA, 1)
    n = Obj("noviny")
    for x, a in ((-.17, 10), (.17, -10)):
        n.box((x, 0, 0), (.34, .012, .46), PAPIR, rz=a)
        n.box((x, -.012, .16), (.26, .006, .06), CERNA, rz=a)
        for i in range(5):
            n.box((x, -.012, .07 - i * .055), (.26, .006, .018), mat("tisk", "#8A8474", .9), rz=a)
    return vlastni(pevne(o.done(.01))), vlastni(pevne(n.done()))


# ============================================================================ obývák diváka (rada 2)
@kulisa("obyvak")
def obyvak():
    s = "obyvak"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#FFE2B8", .34)
    ZD, ZD2, LI = mat("ob_zed", "#F2B84B", .9), mat("ob_zed2", "#E59F33", .9), mat("ob_lista", "#FFF1D6", .8)
    D_(prkna("ob_podl", -3.6, 3.6, -4.0, 2.1, 20, [mat("ob_p1", "#8C5A3C", .6), mat("ob_p2", "#7A4C31", .6), mat("ob_p3", "#9C6846", .6)], sm=4))
    o = Obj("ob_steny")
    for i in range(24):
        o.box((-3.45 + i * .3, 2.12, 1.5), (.30, .10, 3.0), ZD if i % 2 else ZD2)
    o.box((0, 2.05, .07), (7.2, .06, .14), LI), o.box((0, 2.05, 2.86), (7.2, .08, .10), LI), o.box((-3.6, -1, 1.5), (.1, 6.2, 3), ZD2), o.box((3.6, -1, 1.5), (.1, 6.2, 3), ZD)
    # okno se střídáním dne a noci (obloha je obrazovka)
    ram(o, -2.72, 1.15, -1.28, 2.45, 2.03, .09, .10, LI), o.box((-2.0, 2.03, 1.8), (.05, .06, 1.3), LI), o.box((-2.0, 2.0, 1.10), (1.66, .24, .06), LI)
    D_(o.done(.006))
    displej(s, "okno", -2.0, 2.055, 1.80, 1.40, 1.26, .01, svit="#CFE4FF", sila=1.2, ob=("obloha", dict(u=.3)))
    D_(lampa("ob_okno_s", "AREA", (-2.0, 1.8, 1.8), (-.4, -1, .5), 46, "#DDEBFF", size=1.2))
    for i, x in enumerate((-2.86, -1.14)):
        o = Obj(f"ob_zaves{i}")
        for a in range(4):
            o.cyl((x + (a - 1.5) * .10, 1.94, .95), (x + (a - 1.5) * .09, 1.94, 2.62), .062, .055, TYRKYS, 7)
        D_(o.done())
    poloz(s, "koberec", 0, -.2, .004, 0, 1.1), poloz(s, "kreslo", .0, .60, 0, 0, 1.12), poloz(s, "lampa", -.98, 1.15, 0, 0, 1.0), poloz(s, "knihovna", 2.65, 1.84, 0, 0, 1.0), poloz(s, "komoda", 1.35, 1.72, 0, 0, .9), poloz(s, "monstera", -3.0, .9, 0, 40, 1.05), poloz(s, "lavalampa", 1.0, 1.70, .945, 0, 1.0), poloz(s, "kaktus", 1.72, 1.68, .945, 0, .9)
    D_(lampa("ob_lampa_s", "POINT", (-.98, 1.15, 1.52), (0, 0, 0), 34, "#FFB65C", shadow_soft_size=.15))
    for i, (f, x, z, si) in enumerate((("rady_textury/kultura.jpg", .62, 2.05, .34), ("rady_textury/vanoce.jpg", 1.12, 1.98, .30))):
        plakat(s, f, x, 2.05, z, si, 10 + i)
    o = Obj("ob_stolek")
    o.cyl((-1.05, -.35, .46), (-1.05, -.35, .50), .36, .36, DREVO3, 14), o.cyl((-1.05, -.35, 0), (-1.05, -.35, .46), .05, .05, DREVO2, 8), o.cyl((-1.05, -.35, 0), (-1.05, -.35, .03), .24, .22, DREVO2, 12)
    D_(o.done())
    poloz(s, "popcorn", -1.12, -.30, .50, 0, 1.0), poloz(s, "hrnek", -.90, -.48, .50, 30, .9)
    # televize zády ke kameře vpravo vpředu svítí na diváka
    D_(lampa("ob_tv_s", "AREA", (1.25, -1.75, .95), (0, .5, 1.0), 26, "#9CC4FF", size=.7)), D_(lampa("ob_klic", "AREA", (-2.2, -3.6, 3.0), (0, .4, .9), 210, "#FFE3BE", size=1.8, shape="DISK")), D_(lampa("ob_prava", "AREA", (3.0, -2.0, 2.4), (0, .6, .8), 70, "#FF9F6B", size=1.4, shape="DISK"))


# ============================================================================ RADA 3: raketová rampa za soumraku
@kulisa("rampa")
def rampa():
    s = "rampa"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#8A5AA8", .62)
    BE, BE2, OR, KR, FI, TM = mat("r_bet", "#6D5C86", .85), mat("r_bet2", "#7E6B99", .85), mat("r_ora", "#FF7F3F", .6), mat("r_krem", "#FFE9CF", .8), mat("r_fia", "#4A2F73", .8), mat("r_tma", "#2A1B45", .8)
    # obloha: pruhy soumraku, měsíc a hvězdy
    o = Obj("r_nebe")
    for i, h in enumerate(("#FFB36B", "#FF8E66", "#F0697A", "#C24F8C", "#8A3F93", "#5B3487", "#3A2A72", "#28235C", "#1E1C4C", "#191842", "#15143A", "#121233", "#10102E")):
        o.box((0, 26, -1.0 + i * 2.3), (96, .1, 2.35), mat(f"r_nebe{i}", h, .95, em=.85))
    g = random.Random(12)
    for _ in range(70):
        z = g.uniform(8.5, 19)
        o.ball((g.uniform(-19, 19), 25.6, z), (g.uniform(.03, .075),) * 3, mat("r_hvezda", "#FFF4D8", .4, em=1.2), 1)
    D_(o.done())
    poloz(s, "mesic", -8.2, 23, 9.6, 20, 1.7), D_(lampa("r_mesic", "SPOT", (-12, 12, 13), (-8.2, 23, 11.3), 9000, "#FFF1D0", spot_size=.30, shadow_soft_size=.1))
    # kopce, město a země
    for i, (y, h, c, n) in enumerate(((21, 3.6, "#7A3F86", 9), (17, 2.7, "#5C3478", 11), (13, 1.9, "#46296A", 13))):
        o = Obj(f"r_kopce{i}")
        m = mat(f"r_kop{i}", c, .95)
        P = [(-22 + 44 * j / n, h * g.uniform(.45, 1.)) for j in range(n + 1)]
        for a, b in zip(P, P[1:]):
            o.poly([(a[0], y, -1), (b[0], y, -1), (b[0], y, b[1]), (a[0], y, a[1])], m)
        D_(o.done())
    o = Obj("r_mesto")
    for i in range(26):
        x, h = -15 + i * 1.2, g.uniform(.5, 1.5)
        if abs(x) > 2.5:
            o.box((x, 14.5, h / 2 + 1.0), (.8, .3, h), TM)
            for _ in range(3):
                o.box((x + g.uniform(-.25, .25), 14.33, 1.0 + g.uniform(.15, h)), (.09, .02, .12), S_TEPLE)
    D_(o.done())
    o = Obj("r_zem")
    for i in range(-9, 10):
        for j in range(-5, 8):
            o.box((i * 1.2, j * 1.2, -.04), (1.17, 1.17, .08), BE if (i * 3 + j) % 2 else BE2)
    o.box((0, 11, -.08), (40, 6, .06), mat("r_trava", "#4C3A63", .95))
    D_(o.done(.01))
    # rampa: kruhová deska s výstražnými pruhy, věž a hadice
    o = Obj("r_deska")
    o.cyl((0, 3.2, 0), (0, 3.2, .28), 2.05, 1.85, TM, 24), o.cyl((0, 3.2, .28), (0, 3.2, .34), 1.72, 1.72, KOV, 24)
    for i in range(24):
        a = i * math.pi / 12
        o.box((1.96 * math.cos(a), 3.2 + 1.96 * math.sin(a), .14), (.10, .50, .20), OR if i % 2 else KR, rz=math.degrees(a))
    D_(o.done())
    o = Obj("r_vez")
    for x in (1.55, 2.35):
        for y in (3.4, 4.2):
            o.box((x, y, 2.7), (.10, .10, 5.4), OR)
    for i in range(7):
        z = .4 + i * .78
        for a, b in (((1.55, 3.4), (2.35, 3.4)), ((1.55, 4.2), (2.35, 4.2)), ((1.55, 3.4), (1.55, 4.2)), ((2.35, 3.4), (2.35, 4.2))):
            o.cyl((*a, z), (*b, z), .03, .03, OR, 5)
        o.cyl((1.55, 3.4, z), (2.35, 3.4, z + .78 if i < 6 else z), .022, .022, KR, 5)
    o.box((1.95, 3.8, 5.45), (1.1, 1.1, .10), KR), o.box((1.95, 3.8, 5.62), (.12, .12, .3), KOV), o.ball((1.95, 3.8, 5.86), (.11,) * 3, S_REC, 1)
    D_(o.done())
    # velín s počitadlem, sudy, kužely, tabule
    o = Obj("r_pult")
    o.box((-2.55, .75, .45), (1.7, .75, .90), FI), o.box((-2.55, .66, .97), (1.76, .85, .08), KR, rx=8)
    for i in range(6):
        o.cyl((-3.18 + i * .22, .48, 1.00), (-3.18 + i * .22, .48, 1.05), .055, .055, (CERVENA, ZLUTA, TYRKYS)[i % 3], 10)
    o.box((-2.55, 1.02, 1.0), (.10, .10, .9), KOV)
    D_(o.done(.012))
    displej(s, "velin", -2.55, 1.00, 1.86, 1.75, .74, .06, m=TM, svit="#FFB58A", sila=.6, ob=("pocitadlo", dict(cislo=0, popis="zhlédnutí", w_=900, h=380)))
    for i, (x, y) in enumerate(((3.6, 2.2), (4.15, 2.5), (3.95, 1.9))):
        o = Obj(f"r_sud{i}")
        o.cyl((x, y, 0), (x, y, .86), .27, .27, (CERVENA, TYRKYS, OR)[i], 12), o.cyl((x, y, .27), (x, y, .31), .285, .285, KOV, 12), o.cyl((x, y, .57), (x, y, .61), .285, .285, KOV, 12)
        D_(o.done())
    poloz(s, "kuzel", -1.5, .9, 0, 0, 1.), poloz(s, "kuzel", 1.9, .7, 0, 0, 1.), poloz(s, "kuzel", 2.9, 1.2, 0, 30, 1.), poloz(s, "krabice2", -4.2, 2.1, 0, 14, 1.1), poloz(s, "krabice2", -4.3, 2.15, .67, -10, .9), poloz(s, "kos", 3.0, .15, 0, 0, 1.15), poloz(s, "stativ", -4.1, .5, 0, 20, 1.1), poloz(s, "megafon", 1.95, 3.8, 5.5, 200, 1.0), poloz(s, "satelit", 7.5, 12, 7.0, 30, 1.0, rx=20)
    zarovky(s, [(-6.5, 5.5, 3.4), (-2.8, 5.8, 2.9), (0, 6.2, 3.6)], .10)
    o = Obj("r_strop")                                              # nebe nad hlavou jen pro kameru, světlo nestíní
    o.box((0, 3, 29.4), (96, 50, .1), mat("r_nebe12", "#10102E", .95, em=.85))
    for _ in range(90):
        o.ball((g.uniform(-26, 26), g.uniform(4, 25), 29.2), (g.uniform(.05, .12),) * 3, mat("r_hvezda", "#FFF4D8", .4, em=1.2), 1)
    st = o.done()
    st.visible_diffuse = st.visible_glossy = st.visible_shadow = st.visible_transmission = False
    D_(st, lampa("r_celo", "AREA", (1.2, -5.2, 2.3), (.2, .6, 1.3), 330, "#FFD6C4", size=2.4, shape="DISK"))
    D_(lampa("r_klic", "AREA", (-3.6, -4.6, 4.2), (0, 1.0, 1.2), 1050, "#FFD9B0", size=2.2, shape="DISK")), D_(lampa("r_zapad", "SUN", (4, 20, 6), (0, 0, 0), 1.5, "#FF7E56", angle=.1)), D_(lampa("r_modra", "AREA", (5.0, -1.0, 4.5), (.4, 1.6, 1.0), 300, "#8E7BFF", size=2.0, shape="DISK"))


# ============================================================================ vesmír (rada 3)
@kulisa("vesmir")
def vesmir():
    s = "vesmir"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#1A1650", .75)
    g = random.Random(3)
    o = Obj("ve_hvezdy")
    HV = [mat("ve_h1", "#FFFFFF", .4, em=1.2), mat("ve_h2", "#FFD98A", .4, em=1.2), mat("ve_h3", "#8AD4FF", .4, em=1.2)]
    for _ in range(420):
        o.ball((g.uniform(-34, 34), g.uniform(18, 30), g.uniform(-16, 22)), (g.uniform(.03, .11),) * 3, g.choice(HV), 1)
    D_(o.done())
    o = Obj("ve_mlhovina")
    for i in range(26):
        a = i / 25
        o.ball((-22 + 44 * a, 31, -5 + 12 * a + g.uniform(-2.4, 2.4)), (g.uniform(2.4, 4.6), .4, g.uniform(1.4, 2.6)), mat(f"ve_ml{i % 4}", ("#3A2A86", "#5A2F8F", "#2F2C80", "#7A3A8C")[i % 4], .95, em=.32), 1)
    D_(o.done())
    poloz(s, "mesic", -5.2, 9.0, 1.6, 10, 1.5), poloz(s, "planetka", 5.4, 8.5, -1.6, -15, 1.7), poloz(s, "satelit", 4.2, 6.5, 4.2, 25, 1.0, rx=20), poloz(s, "ufo", -3.4, 5.6, 4.0, 10, .9, ry=12), poloz(s, "kosmonaut", 2.6, 3.4, 1.8, -25, .9, rx=10, ry=-18)
    o = Obj("ve_prstenec")
    P1, P2 = mat("ve_pl", "#FF9D5C", .8), mat("ve_pl2", "#FFC27D", .8)
    o.ball((9.5, 17, 6.8), (2.1, 2.1, 2.1), P1, 2)
    for i in range(36):
        a = i * math.pi / 18
        o.box((9.5 + 3.4 * math.cos(a), 17 + 3.4 * math.sin(a), 6.8 + .9 * math.cos(a)), (.8, .5, .05), P2, rz=math.degrees(a))
    D_(o.done())
    D_(lampa("ve_slunce", "SUN", (-6, -7, 7), (0, 0, 0), 3.4, "#FFF0D6", angle=.05)), D_(lampa("ve_modra", "SUN", (7, 3, -4), (0, 0, 0), 1.1, "#6E7BFF", angle=.2))


@cache
def OBLACKY():
    """Obláčky dýmu a prachu: světlé koule."""
    o = Obj("dym_v")
    o.ball((0, 0, 0), (1, 1, .85), mat("dym", "#EFE3EE", .95, em=.18), 1)
    return Roj("dym", pevne(o.done()), 60)


@cache
def PLAMEN():
    """Plamen motoru: počátek u trysky, míří dolů, délka 1."""
    o = Obj("plamen")
    o.cyl((0, 0, 0), (0, 0, -1.0), .30, .02, mat("pl1", "#FF7A1F", .4, em=1.2), 9), o.cyl((0, 0, .02), (0, 0, -.62), .19, .01, mat("pl2", "#FFE07A", .4, em=1.3), 8)
    return vlastni(pevne(o.done()))


@cache
def CEDULKA(i, tx, barva="#FFE9CF", tm=None):
    """Jmenovka na raketu nebo do ruky."""
    o, n = Obj(f"ced{i}"), max(map(len, tx.split("\n")))
    o.box((0, 0, 0), (1.0, .05, .30 + .15 * tx.count("\n")), mat("ced_" + barva[1:], barva, .8))
    q = text(f"ced_t{i}", tx, min(.23, 1.52 / n), tm or CERNA, .006)
    q.matrix_world = T((0, -.032, 0))
    return vlastni(spoj_do(pevne(o.done(.02)), q))


@cache
def STOPKA():
    """Plácačka STOP."""
    o = Obj("stopka")
    o.cyl((0, 0, -.62), (0, 0, -.18), .022, .022, DREVO3, 8), o.cyl((0, .018, 0), (0, -.018, 0), .235, .235, BILA, 8), o.cyl((0, .022, 0), (0, -.022, 0), .212, .212, CERVENA, 8)
    a = pevne(o.done())
    a.data.transform(Ry(22.5).to_4x4())
    q = text("stopka_t", "STOP", .125, BILA, .004)
    q.matrix_world = T((0, -.028, 0))
    b = Obj("stopka_d")
    b.cyl((0, 0, -.62), (0, 0, -.18), .022, .022, DREVO3, 8)
    return vlastni(spoj_do(a, q))


@cache
def SPAM(i):
    """Vlastní konzerva s nápisem SPAM."""
    o = Obj(f"spam{i}")
    o.cyl((0, 0, 0), (0, 0, .30), .15, .15, mat("spam_m", "#2F5FD0", .5), 12), o.cyl((0, 0, .30), (0, 0, .315), .14, .14, KOV, 12), o.cyl((0, 0, .08), (0, 0, .22), .153, .153, ZLUTA, 12)
    a = pevne(o.done())
    q = text(f"spam_t{i}", "SPAM", .078, CERVENA, .004)
    q.matrix_world = T((0, -.158, .15))
    return vlastni(spoj_do(a, q))
