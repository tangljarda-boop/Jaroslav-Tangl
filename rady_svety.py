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
    for jm, od, na in (("v_tvar_pas", (-4.0, -.35, 1.95), (-4.75, 1.80, 1.50)), ("v_tvar_zk", (-2.9, -1.7, 1.9), (-3.92, -.16, 1.55)), ("v_tvar_tl", (-.05, -1.35, 1.75), (-.32, .05, 1.60))):
        D_(lampa(jm, "AREA", od, na, 0, "#FFEBD0", size=.6))        # dosvit obličeje, zapíná ho jen svůj záběr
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
    o.box((0, 26, 28.6), (96, .1, 1.8), mat("r_nebe12", "#10102E", .95, em=.85))   # spoj stěny nebe se stropem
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
def KOS():
    """Otevřený koš: (tělo s vnitřkem, víko) z téhož staženého modelu, jaký stojí zavřený v sadě."""
    src, out = model("kos")[0], []
    for jm, telo in (("kos_telo", 1), ("kos_viko", 0)):
        b = bmesh.new()
        b.from_mesh(src.data)
        bmesh.ops.delete(b, geom=[p for p in b.faces if (min(v.co.z for v in p.verts) < .7545) != bool(telo)], context="FACES")
        if not telo:
            bmesh.ops.translate(b, vec=(0, 0, -.755), verts=b.verts)
        me = bpy.data.meshes.new(jm)
        b.to_mesh(me), b.free()
        for m in src.data.materials:
            me.materials.append(m)
        o = bpy.data.objects.new(jm, me)
        sc.collection.objects.link(o)
        if telo:                                                    # stěna má tloušťku, aby byl vidět vnitřek
            q = o.modifiers.new("stena", "SOLIDIFY")
            q.thickness, q.offset = .014, -1
        out.append(vlastni(pevne(o)))
    return out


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


# ============================================================================ RADA 4: dílna na visačky (balicí papír, mátová, červená)
VK, VK2, VKR, VMA, VMA2, VCE, VHO, VTM = (mat("d_kraft", "#CFA06A", .9), mat("d_kraft2", "#A9774A", .9), mat("d_krem", "#FFF2DC", .85), mat("d_mata", "#8FE0C6", .75), mat("d_mata2", "#2F9E88", .75), mat("d_cerv", "#E5473B", .65), mat("d_horc", "#F4B52E", .7), mat("d_tma", "#3A2A24", .85))
BVIS = {"k": VK, "c": VCE, "m": VMA2, "h": VHO, "b": VKR}


def tvar_visacky(o, w_, h, m, hl=.016, bod=(0, 0, 0), svisle=False):
    """Visačka se seříznutými rohy, očkem a kroužkem; počátek v očku, tělo do +X (svisle: dolů)."""
    z = h * .32
    P = [(-.045, -h / 2 + z), (-.045 + z, -h / 2), (w_ - .045, -h / 2), (w_ - .045, h / 2), (-.045 + z, h / 2), (-.045, h / 2 - z)]
    f = (lambda x, y, d: (bod[0] + y, bod[1] + d, bod[2] - x)) if svisle else (lambda x, y, d: (bod[0] + x, bod[1] + d, bod[2] + y))
    P_ = P[::-1] if svisle else P
    o.poly([f(x, y, -hl / 2) for x, y in P_], m), o.poly([f(x, y, hl / 2) for x, y in P_[::-1]], m)
    for a, b in zip(P_, P_[1:] + P_[:1]):
        o.poly([f(*a, -hl / 2), f(*a, hl / 2), f(*b, hl / 2), f(*b, -hl / 2)], m)
    a, b = f(0, 0, -hl / 2 - .004), f(0, 0, hl / 2 + .004)
    o.cyl(a, b, .026, .026, CERNA, 8), o.cyl(f(0, 0, -hl / 2 - .007), f(0, 0, -hl / 2 - .003), .017, .017, VKR, 8)


@cache
def VISACKA(i, tx, barva="k", vel=.10, hl=.004):
    """Vodorovná visačka s nápisem (víc řádků přes \\n)."""
    R_ = tx.split("\n")
    w_, h = max(map(len, R_)) * vel * .66 + .17, vel * (1.05 * len(R_) + .75)
    o = Obj(f"vis{i}")
    tvar_visacky(o, w_, h, BVIS[barva])
    q = text(f"vis_t{i}", tx, vel, VKR if barva in "cm" else VTM, hl)
    q.matrix_world = T((.05 + (w_ - .10) / 2, -.008 - hl, 0))      # tenčí písmo leží blíž, jeho stín pak nezalije háčky
    return vlastni(spoj_do(pevne(o.done()), q))


@kulisa("visacky")
def visacky():
    s = "visacky"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#FFE7CB", .46)
    o = Obj("d_zem")
    for i in range(-8, 9):
        for j in range(-6, 5):
            o.box((i * .8, j * .8, -.03), (.785, .785, .06), VKR if (i + j) % 2 else VMA)
    D_(o.done(.006))
    o = Obj("d_zed")
    for i in range(34):
        o.box((-6.6 + i * .4, 3.24, .58), (.385, .08, 1.16), VMA2 if i % 2 else mat("d_mata3", "#37AD96", .75))
    o.box((0, 3.2, 1.18), (13.6, .12, .09), VKR), o.box((0, 3.2, .06), (13.6, .12, .12), VKR)
    for i in range(9):
        o.box((-6.4 + i * 1.6, 3.25, 2.4), (1.585, .06, 2.4), VK if i % 2 else mat("d_kraft3", "#D9AE7A", .9))
    o.box((-6.6, 0, 1.8), (.1, 6.6, 3.6), VMA2), o.box((6.6, 0, 1.8), (.1, 6.6, 3.6), VMA2)
    for x in (-4.4, -1.5, 1.5, 4.4):                                # trámy
        o.box((x, .4, 3.52), (.16, 5.8, .20), VK2)
    o.box((0, 1.5, 3.40), (13.2, .14, .14), VK2), o.box((0, .55, 3.40), (13.2, .14, .14), VK2)
    D_(o.done(.008))
    g = random.Random(8)
    # police s krabicemi: každá má štítek a pásku
    o = Obj("d_police")
    for z in (1.62, 2.18, 2.74):
        o.box((-.1, 3.02, z), (4.3, .36, .05), VK2)
        for x in (-2.1, -.7, .7, 1.95):
            o.box((x, 3.14, z - .12), (.05, .12, .2), VTM)
        x = -2.12
        while x < 1.85:
            b, h = g.uniform(.26, .46), g.uniform(.20, .40)
            c = g.choice([VK, VK, VKR, VMA, VCE, VHO])
            o.box((x + b / 2, 3.0, z + .025 + h / 2), (b - .02, .30, h), c), o.box((x + b / 2, 2.995, z + .025 + h / 2), (.05, .305, h + .004), VK2 if c != VK2 else VKR), o.box((x + b * .5, 2.846, z + .025 + h * .5), (b * .42, .008, h * .32), VKR), o.box((x + b * .5, 2.840, z + .025 + h * .5), (b * .28, .006, .018), CERNA)
            x += b + g.uniform(.01, .05)
    D_(o.done(.004))
    # stůl s nářadím vlevo
    o = Obj("d_stul")
    o.box((-3.7, 2.35, .86), (2.3, .95, .08), VK2)
    for x in (-4.72, -2.68):
        for y in (1.98, 2.72):
            o.box((x, y, .42), (.10, .10, .84), VK2)
    o.box((-3.7, 2.35, .30), (2.1, .80, .05), VK)
    for x, c in ((-4.4, VCE), (-4.05, VHO), (-3.72, VMA2)):         # razítka
        o.cyl((x, 2.15, .90), (x, 2.15, .97), .085, .085, VTM, 10), o.cyl((x, 2.15, .97), (x, 2.15, 1.10), .035, .03, c, 8), o.ball((x, 2.15, 1.14), (.055,) * 3, c, 1)
    o.cyl((-4.75, 2.75, 1.32), (-2.65, 2.75, 1.32), .16, .16, VK, 14), o.cyl((-4.85, 2.75, 1.32), (-2.55, 2.75, 1.32), .03, .03, KOV, 8), o.box((-3.7, 2.60, 1.09), (1.9, .015, .42), VK), o.box((-3.7, 2.42, .905), (1.9, .38, .012), VK)
    for x in (-4.85, -2.55):
        o.box((x, 2.75, 1.10), (.05, .10, .46), VTM)
    D_(o.done(.01))
    for i, (x, c) in enumerate(((-3.25, "#E5473B"), (-3.02, "#2F9E88"), (-2.80, "#F4B52E"))):
        poloz(s, "klubko", x, 2.12, .90, 40 * i, 1.3, obarvi=nabarvi(c))
    poloz(s, "nuzky", -3.50, 2.10, .915, 0, .95, rx=0), poloz(s, "lampicka", -4.55, 2.55, .90, 30, 1.2)
    # tři kartotéky vpravo
    for i, c in enumerate(("#2F9E88", "#E5473B", "#F4B52E")):
        poloz(s, "kartoteka", 2.55 + i * .62, 2.45, 0, 0, (1.42, 1.0, 1.10), obarvi=nabarvi(c, .92))
    poloz(s, "sukulent", 2.55, 2.45, 1.56, 0, 1.0), poloz(s, "krabice2", 3.78, 2.5, 1.56, 12, .62), poloz(s, "krabice2", -5.7, 1.5, 0, 20, 1.2), poloz(s, "krabice2", -5.65, 1.45, .73, -8, .95), poloz(s, "krabice", -5.0, .75, 0, -20, 1.25), poloz(s, "monstera", 5.35, 2.2, 0, 0, 1.15), poloz(s, "krabice2", 5.6, .9, 0, -14, 1.15)
    displej(s, "citacv", 3.18, 3.10, 2.52, 1.72, .72, .06, m=VTM, svit="#FFE2B0", sila=.6, ob=("pocitadlo", dict(cislo=883, popis="zhlédnutí", w_=900, h=376)))
    # velké visačky u stropu a lampy
    o = Obj("d_ozdoby")
    for i in range(17):
        x, y, z = -5.6 + i * .70 + g.uniform(-.1, .1), (1.5, .55)[i % 2], g.uniform(2.62, 3.02)
        if abs(x) < .62 and i % 2:
            continue
        o.cyl((x, y, z), (x, y, 3.36), .006, .006, VKR, 4)
        c = [VCE, VMA2, VHO, VKR, VK2][i % 5]
        tvar_visacky(o, .40, .26, c, .02, (x, y, z), True)
        o.box((x, y - .014, z - .19), (.13, .006, .02), VKR if c != VKR else VTM), o.box((x, y - .014, z - .24), (.13, .006, .02), VKR if c != VKR else VTM)
    for x in (-2.3, .0, 2.3):
        o.cyl((x, 1.05, 2.86), (x, 1.05, 3.45), .010, .010, CERNA, 5), o.cyl((x, 1.05, 2.66), (x, 1.05, 2.86), .24, .05, VCE, 12), o.ball((x, 1.05, 2.665), (.07,) * 3, S_TEPLE, 1)
    D_(o.done())
    for i, x in enumerate((-2.3, .0, 2.3)):
        D_(lampa(f"d_lamp{i}", "POINT", (x, 1.05, 2.55), (0, 0, 0), 36, "#FFC98A", shadow_soft_size=.12))
    # nápis z visaček a podstavec
    for i, (p_, c) in enumerate(zip("VISAČKY", "chmcbhc")):
        o = Obj(f"d_pism{i}")
        tvar_visacky(o, .44, .36, BVIS[c], .03, (-5.25 + i * .45, 3.12, 2.92), True)
        D_(o.done()), napis_do(s, f"d_pis{i}", p_, .27, VTM if c in "hb" else VKR, -5.25 + i * .45, 3.095, 2.70, hl=.008)
    o = Obj("d_kruh")
    o.cyl((0, 0, 0), (0, 0, .02), 1.12, 1.12, VCE, 28), o.cyl((0, 0, .01), (0, 0, .026), 1.0, 1.0, VKR, 28)
    D_(o.done())
    D_(lampa("d_klic", "AREA", (-3.2, -4.2, 3.6), (0, .5, 1.0), 400, "#FFF0D8", size=2.0, shape="DISK")), D_(lampa("d_mata_s", "AREA", (4.2, -3.0, 2.2), (.0, .3, 1.2), 250, "#FFEBD0", size=1.8, shape="DISK")), D_(lampa("d_zada", "AREA", (2.8, 2.6, 3.3), (0, .2, 1.0), 90, "#FFD79A", size=1.4))


KART = lambda i: rekv("kartoteka", i, nabarvi(("#2F9E88", "#E5473B", "#F4B52E")[i], .92))


@cache
def KASARNA():
    """Velké video na podstavci: vpředu obraz, vzadu očka na visačky."""
    o = Obj("vid")
    o.box((0, 0, 1.18), (.92, .22, 1.56), VTM), o.box((0, 0, .20), (.70, .44, .40), VCE), o.box((0, 0, .41), (.80, .50, .05), VKR)
    for i in range(3):
        o.cyl((0, .12, 1.66 - i * .36), (0, .17, 1.66 - i * .36), .03, .03, KOV, 8)
    a = pevne(o.done(.03))
    me = bpy.data.meshes.new("vid_f")
    me.from_pydata([(-.41, -.114, .46), (.41, -.114, .46), (.41, -.114, 1.90), (-.41, -.114, 1.90)], [], [(0, 1, 2, 3)])
    me.materials.append(klic("vid_klic", "#FFE6C0", .5))
    f = bpy.data.objects.new("vid_f", me)
    sc.collection.objects.link(f)
    vlastni(a, f)
    obrazovka("vid", f, [(-.41, -.116, 1.90), (.41, -.116, 1.90), (.41, -.116, .46), (-.41, -.116, .46)])
    return a, f


@cache
def ROJ_VIS(j):
    tx, c = (("viral", "c"), ("for you", "m"))[j]
    return Roj(f"rojv{j}", VISACKA(f"r{j}", tx, c, .075), 75)


@cache
def TRYCHTYR():
    """Násypka od stropu."""
    o = Obj("trychtyr")
    for a, b, n in (((-.55, -.45), (.55, -.45), 0), ((.55, -.45), (.55, .45), 1), ((.55, .45), (-.55, .45), 0), ((-.55, .45), (-.55, -.45), 1)):
        o.poly([(a[0], a[1], .8), (a[0] * .42, a[1] * .42, 0), (b[0] * .42, b[1] * .42, 0), (b[0], b[1], .8)], VCE if n else mat("d_cerv2", "#C93A30", .65))
    o.box((0, -.46, .80), (1.16, .05, .08), VKR), o.box((0, .46, .80), (1.16, .05, .08), VKR), o.box((-.56, 0, .80), (.05, .92, .08), VKR), o.box((.56, 0, .80), (.05, .92, .08), VKR)
    return vlastni(pevne(o.done()))


@cache
def BALONEK(i):
    o = Obj(f"balon{i}")
    m = mat(f"balon{i % 5}", ("#E5473B", "#F4B52E", "#2F9E88", "#F47C9B", "#4C9BE8")[i % 5], .35)
    o.ball((0, 0, .26), (.20, .20, .24), m, 2), o.cyl((0, 0, .0), (0, 0, .05), .035, .01, m, 7)
    return vlastni(pevne(o.done()))


@cache
def VAHA():
    """Velká váha: stojan, rameno (počátek v čepu) a dvě misky (počátek v závěsu)."""
    a = Obj("vaha_s")
    a.cyl((0, 0, 0), (0, 0, .10), .42, .36, VCE, 18), a.cyl((0, 0, .10), (0, 0, 1.86), .055, .045, VHO, 10), a.ball((0, 0, 1.90), (.09,) * 3, VCE, 1)
    b = Obj("vaha_r")
    b.box((0, -.07, 0), (2.12, .06, .09), VHO), b.cyl((0, -.12, 0), (0, 0, 0), .07, .07, VCE, 12)
    for x in (-1.03, 1.03):
        b.ball((x, -.07, 0), (.06,) * 3, VCE, 1)
    M_ = []
    for i in range(2):
        c = Obj(f"vaha_m{i}")
        for j in range(3):
            u = 2 * math.pi * j / 3 + .5
            c.cyl((0, 0, 0), (.36 * math.cos(u), .36 * math.sin(u), -.78), .008, .008, VTM, 5)
        c.cyl((0, 0, -.80), (0, 0, -.76), .30, .42, VHO, 18)
        M_.append(vlastni(pevne(c.done())))
    return vlastni(pevne(a.done(.01))), vlastni(pevne(b.done(.01))), M_


@cache
def KOSTKA(i, tx, barva):
    """Těžká kostka s nápisem na váhu."""
    o = Obj(f"kostka{i}")
    o.box((0, 0, .15), (.66, .30, .29), BVIS[barva])
    q = text(f"kostka_t{i}", tx, min(.17, .80 / len(tx)), VKR if barva in "cm" else VTM, .008)
    q.matrix_world = T((0, -.155, .15))
    return vlastni(spoj_do(pevne(o.done(.03)), q))


@cache
def VLNKA(i, d):
    """Červená vlnovka pod slovem s chybou."""
    return vlastni(trubka(f"vlnka{i}", [(x * d / 14, 0, .018 * (1 if x % 2 else -1)) for x in range(15)], .009, S_REC))


# ============================================================================ RADA 5: pekárna (jahodová, pistáciová, smetanová)
PR, PR2, PP, PP2, PC, PH, PZ = (mat("p_ruz", "#FF9EB5", .75), mat("p_ruz2", "#F0708F", .75), mat("p_pis", "#BFE0A3", .75), mat("p_pis2", "#86B56D", .75), mat("p_smet", "#FFF6E6", .8), mat("p_hned", "#8A5636", .8), mat("p_zlat", "#F2BE57", .5))


@cache
def KOLACEK(i=0, spaleny=False):
    """Košíček s krémem a znakem přehrávání = jedno video."""
    o = Obj(f"kol{i}{spaleny}")
    A_, B_ = (mat("p_uhel", "#3B2B27", .95), mat("p_uhel2", "#55403A", .95)) if spaleny else ((PR2, PC), (PP2, PC), (PH, PZ), (PR2, PZ), (PP2, PR))[i % 5]
    for j in range(12):
        a, b = 2 * math.pi * j / 12, 2 * math.pi * (j + 1) / 12
        m = A_ if j % 2 else B_
        o.poly([(.10 * math.cos(a), .10 * math.sin(a), 0), (.10 * math.cos(b), .10 * math.sin(b), 0), (.145 * math.cos(b), .145 * math.sin(b), .13), (.145 * math.cos(a), .145 * math.sin(a), .13)], m)
    K1 = mat("p_uhel3", "#4A3730", .95) if spaleny else (PC, PR, PC, PP, PR)[i % 5]
    x = .03 if spaleny else 0
    o.cyl((0, 0, .125), (0, 0, .165), .165, .15, K1, 12), o.cyl((x, 0, .165), (x, 0, .205), .125, .11, K1, 11), o.cyl((x * 2, 0, .205), (x * 2, 0, .25), .085, .045, K1, 10)
    a = pevne(o.done())
    p, q = play(f"kol_p{i}{spaleny}", 0, 0, .315, .13, mat("p_uhel4", "#6B3A34", .9) if spaleny else CERVENA, mat("p_uhel5", "#9A8F88", .9) if spaleny else BILA, .035)
    return vlastni(spoj_do(a, pevne(p), pevne(q)))


@cache
def TALIR(i=0):
    o = Obj(f"talir{i}")
    o.cyl((0, 0, 0), (0, 0, .018), .10, .19, PC, 16), o.cyl((0, 0, .018), (0, 0, .022), .19, .185, PR, 16)
    return vlastni(pevne(o.done()))


@cache
def STOJANEK(i=0):
    """Dortový podstavec na nožce."""
    o = Obj(f"stojanek{i}")
    o.cyl((0, 0, 0), (0, 0, .03), .16, .13, PC, 14), o.cyl((0, 0, .03), (0, 0, .24), .035, .03, PC, 8), o.cyl((0, 0, .24), (0, 0, .27), .30, .32, PC, 20), o.cyl((0, 0, .245), (0, 0, .262), .325, .325, PR2, 20)
    return vlastni(pevne(o.done()))


@cache
def ZNACKA(i, ok):
    """Velká fajfka nebo křížek."""
    o = Obj(f"znacka{i}{ok}")
    if ok:
        o.box((-.09, 0, -.03), (.20, .06, .07), mat("z_ano", "#3DC46B", .5, em=.35), ry=45), o.box((.08, 0, .04), (.38, .06, .07), mat("z_ano", "#3DC46B", .5, em=.35), ry=-52)
    else:
        for a in (45, -45):
            o.box((0, 0, 0), (.36, .06, .075), mat("z_ne", "#FF4B3E", .5, em=.45), ry=a)
    return vlastni(pevne(o.done(.012)))


@cache
def POKLOP():
    """Stříbrný poklop s držátkem."""
    o = Obj("poklop")
    B = [(.44, 0), (.44, .10), (.41, .24), (.33, .37), (.20, .46), (.05, .49)]
    for (r0, z0), (r1, z1) in zip(B, B[1:]):
        o.cyl((0, 0, z0), (0, 0, z1), r0, r1, mat("poklop", "#D9DEE6", .28, metal=.65), 18)
    o.cyl((0, 0, 0), (0, 0, .025), .47, .47, KOV, 18), o.ball((0, 0, .54), (.05,) * 3, PZ, 1)
    return vlastni(pevne(o.done()))


@cache
def STUPEN(i):
    """Patro dortového schodiště: výška .22 × (i + 1)."""
    o = Obj(f"stupen{i}")
    for j in range(i + 1):
        c = (PR, PC, PP, PH)[(i + j) % 4]
        o.cyl((0, 0, j * .22), (0, 0, j * .22 + .17), .30, .30, c, 16), o.cyl((0, 0, j * .22 + .165), (0, 0, j * .22 + .22), .315, .30, PC if c != PC else PR2, 16)
    for a in range(7):
        u = a * 2 * math.pi / 7
        o.ball((.24 * math.cos(u), .24 * math.sin(u), (i + 1) * .22 + .015), (.032,) * 3, PR2, 1)
    return vlastni(pevne(o.done()))


@cache
def VOZIK(i, hranate=False):
    """Závodní vozík: jeden má kulatá kola, druhý hranatá."""
    o = Obj(f"vozik{i}")
    o.box((0, 0, .16), (.80, .50, .07), PR2 if i == 0 else PP2)
    for x in (-.27, .27):
        for y in (-.29, .29):
            if hranate:
                o.box((x, y, .12), (.21, .06, .21), VTM, ry=20)
            else:
                o.cyl((x, y - .03, .12), (x, y + .03, .12), .12, .12, VTM, 14), o.cyl((x, y - .035, .12), (x, y + .035, .12), .05, .05, PZ, 8)
    return vlastni(pevne(o.done(.01)))


@kulisa("pekarna")
def pekarna():
    s = "pekarna"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#FFEDE0", .52)
    o = Obj("p_zem")
    for i in range(-9, 10):
        for j in range(-8, 5):
            o.box((i * .7, j * .7, -.03), (.69, .69, .06), PC if (i + j) % 2 else PR)
    D_(o.done(.005))
    o = Obj("p_zed")
    for i in range(27):
        for j in range(5):
            o.box((-5.85 + i * .45, 3.02, .16 + j * .28), (.438, .06, .268), PP if (i + j) % 2 else mat("p_pis3", "#CDE8B5", .75))
    o.box((0, 2.98, 1.47), (12.4, .12, .10), PC)
    for i in range(21):
        o.box((-6.0 + i * .6, 3.04, 2.55), (.6, .06, 2.1), PR if i % 2 else mat("p_ruz3", "#FFB9C9", .75))
    o.box((0, 2.98, 3.55), (12.6, .16, .14), PC), o.box((-6.2, -1, 1.8), (.1, 8.4, 3.6), PR), o.box((6.2, -1, 1.8), (.1, 8.4, 3.6), PR)
    # přední stěna (jen za zády kamery; vidí ji pohled z trouby)
    for i in range(21):
        o.box((-6.0 + i * .6, -5.6, 1.8), (.6, .06, 3.6), PR if i % 2 else PP)
    o.box((-2.2, -5.55, 1.05), (1.1, .06, 2.1), PH), o.box((1.9, -5.55, 1.7), (2.4, .06, 1.5), mat("p_nebe", "#BFE7F7", .8, em=.7)), o.box((1.9, -5.50, 1.7), (.07, .06, 1.5), PC), o.box((1.9, -5.5, .94), (2.6, .12, .08), PC)
    D_(o.done(.005))
    # výloha vlevo s markýzou
    o = Obj("p_vyloha")
    ram(o, -5.35, .95, -2.75, 2.75, 2.96, .10, .10, PC), o.box((-4.05, 2.96, 1.85), (.06, .08, 1.8), PC), o.box((-4.05, 2.90, .92), (2.8, .30, .07), PC)
    for i in range(12):
        x = -5.42 + i * .25
        o.poly([(x, 2.90, 3.02), (x, 2.46, 2.66), (x + .25, 2.46, 2.66), (x + .25, 2.90, 3.02)], PR2 if i % 2 else PC), o.poly([(x, 2.46, 2.66), (x, 2.46, 2.56), (x + .125, 2.46, 2.52), (x + .25, 2.46, 2.56), (x + .25, 2.46, 2.66)], PR2 if i % 2 else PC)
    D_(o.done())
    displej(s, "vyloha", -4.05, 2.985, 1.85, 2.5, 1.72, .01, svit="#DDF1FF", sila=1.0, ob=("obloha", dict(u=.14)))
    # police s koláčky
    o = Obj("p_police")
    for z in (1.86, 2.44):
        o.box((-.35, 2.80, z), (3.7, .38, .06), PC), o.box((-.35, 2.62, z), (3.7, .02, .10), PZ)
        for x in (-2.0, -.35, 1.3):
            o.box((x, 2.92, z - .13), (.06, .10, .22), PZ)
    D_(o.done(.005))
    for i in range(9):
        c = KOLACEK(i % 5).copy()
        c.name = f"p_kol{i}"
        sada(s).objects.link(c)
        c.matrix_world = T((-2.0 + i * .41, 2.78, 1.89)) @ zv(1.15)
    poloz(s, "dort", -1.65, 2.78, 2.47, 0, .95), poloz(s, "dort2", -1.0, 2.78, 2.47, 90, 1.5), poloz(s, "dort3", -.35, 2.78, 2.47, 0, 1.5), poloz(s, "dort", .35, 2.78, 2.47, 40, .95, obarvi=nabarvi("#BFE0A3", .55)), poloz(s, "dort3", 1.0, 2.78, 2.47, 0, 1.4)
    # pult s vitrínou
    o = Obj("p_pult")
    for i in range(12):
        o.box((-2.02 + i * .26, 1.42, .30), (.25, .60, .60), PP2 if i % 2 else PC)
    o.box((-.59, 1.42, .63), (3.24, .70, .06), PZ), o.box((-.59, 1.42, .98), (3.16, .58, .03), PC), o.box((-.59, 1.42, 1.32), (3.24, .66, .05), PC)
    for x in (-2.17, -.59, .99):
        for y in (1.12, 1.72):
            o.box((x, y, .97), (.045, .045, .66), PZ)
    D_(o.done(.01))
    for i in range(6):
        c = KOLACEK((i + 2) % 5).copy()
        c.name = f"p_kolv{i}"
        sada(s).objects.link(c)
        c.matrix_world = T((-1.95 + i * .27, 1.36, 1.0)) @ zv(.8)
    poloz(s, "dort4", -1.8, 1.40, .66, 0, 1.0), poloz(s, "dort3", -1.25, 1.40, .66, 0, 1.0), poloz(s, "dort2", -.8, 1.40, .66, 90, .85), poloz(s, "dort4", -.2, 1.40, .66, 30, 1.0), poloz(s, "dort3", .4, 1.40, .66, 0, 1.0), poloz(s, "dort4", .1, 1.36, 1.0, 60, 1.0), poloz(s, "dort2", .6, 1.38, 1.0, 90, .9)
    # trouba s oknem
    o = Obj("p_trouba")
    x0, x1, yb, yf = 1.75, 3.35, 2.90, 2.02
    T1, T2 = mat("p_tr", "#FFF1DC", .55), mat("p_tr2", "#E9586F", .6)
    o.box(((x0 + x1) / 2, (yb + yf) / 2, .24), (x1 - x0, yb - yf, .48), T2), o.box(((x0 + x1) / 2, (yb + yf) / 2, 1.71), (x1 - x0, yb - yf, .34), T1)
    o.box((x0 + .11, (yb + yf) / 2, 1.01), (.22, yb - yf, 1.06), T1), o.box((x1 - .11, (yb + yf) / 2, 1.01), (.22, yb - yf, 1.06), T1), o.box(((x0 + x1) / 2, yb - .03, 1.01), (1.2, .06, 1.06), mat("p_uvnitr", "#7A3B22", .9))
    ram(o, x0 + .17, .50, x1 - .17, 1.52, yf - .02, .09, .05, T2), o.cyl((x0 + .30, yf - .13, 1.60), (x1 - .30, yf - .13, 1.60), .025, .025, KOV, 8)
    for i in range(5):
        o.box(((x0 + x1) / 2 - .48 + i * .24, 2.45, .62), (.02, .80, .015), KOV)
    for i in range(3):
        o.box(((x0 + x1) / 2, 2.15 + i * .28, .62), (1.16, .02, .015), KOV)
    for x in (x0 + .16, x1 - .16):
        o.cyl((x, yf - .05, 1.72), (x, yf, 1.72), .06, .06, T2, 12)
    o.cyl(((x0 + x1) / 2, 2.6, 1.88), ((x0 + x1) / 2, 2.6, 3.6), .15, .15, KOV, 12), o.box(((x0 + x1) / 2, 2.5, 1.93), (1.3, .6, .10), T2)
    D_(o.done(.015))
    displej(s, "trouba", (x0 + x1) / 2, yf - .012, 1.72, .92, .24, .03, svit="#FFC890", sila=.5, ob=("prouzek", dict(s="TROUBA", barva=(255, 190, 110), w_=700, h=182)))
    D_(lampa("p_trouba_s", "AREA", ((x0 + x1) / 2, 2.45, 1.48), ((x0 + x1) / 2, 2.40, .6), 16, "#FF9A4A", size=.7)), D_(lampa("p_pohled", "AREA", (2.55, 2.06, 1.30), (2.50, .9, 1.15), 0, "#FFB56B", size=.9))
    # stolky, židličky, girlanda, lampy
    o = Obj("p_stolky")
    for x, y in ((-4.5, .8), (4.7, .7)):
        o.cyl((x, y, .70), (x, y, .74), .46, .46, PC, 18), o.cyl((x, y, 0), (x, y, .70), .05, .04, PZ, 8), o.cyl((x, y, 0), (x, y, .04), .28, .22, PZ, 14)
        for a in (-1, 1):
            o.cyl((x + a * .72, y + .1, .42), (x + a * .72, y + .1, .47), .20, .20, PR2, 14), o.cyl((x + a * .72, y + .1, 0), (x + a * .72, y + .1, .42), .035, .035, PZ, 7)
    for x in (-2.6, .0, 2.6):
        o.cyl((x, .9, 3.22), (x, .9, 3.8), .010, .010, PZ, 5), o.cyl((x, .9, 2.98), (x, .9, 3.22), .26, .06, PR2, 14), o.ball((x, .9, 2.985), (.08,) * 3, S_TEPLE, 1)
    for i in range(26):
        x = -6 + i * .48
        z = 3.46 - .22 * math.sin(math.pi * ((i % 13) / 12.))
        o.poly([(x - .13, 1.9, z), (x, 1.9, z - .24), (x + .13, 1.9, z)], (PR2, PC, PP2, PZ)[i % 4]), o.poly([(x + .13, 1.905, z), (x, 1.905, z - .24), (x - .13, 1.905, z)], (PR2, PC, PP2, PZ)[i % 4])
    D_(o.done())
    for i, x in enumerate((-2.6, .0, 2.6)):
        D_(lampa(f"p_lamp{i}", "POINT", (x, .9, 2.5), (0, 0, 0), 34, "#FFD3A0", shadow_soft_size=.12))
    poloz(s, "vaza", -4.5, .8, .74, 0, .9), poloz(s, "vaza", 4.7, .7, .74, 0, .9), poloz(s, "monstera", -5.6, 2.2, 0, 0, 1.0), poloz(s, "hrnec2", 5.0, 2.55, 1.0, 0, 1.0), poloz(s, "komoda", 4.95, 2.6, 0, 0, .95, obarvi=nabarvi("#86B56D", .8)), poloz(s, "strom", 5.7, 1.6, 0, 0, 1.0)
    o = Obj("p_cedule")
    o.box((-.38, 2.955, 3.15), (3.36, .05, .44), PR2), o.box((-.38, 2.935, 3.15), (3.26, .05, .34), PC)
    D_(o.done(.01), *play("p_play", -.35, 2.88, 3.15, .40, CERVENA, BILA, .10))
    napis_do(s, "p_napis", "PEKÁRNA", .25, PH, -1.29, 2.90, 3.15, hl=.03), napis_do(s, "p_napis2", "SHORTS", .25, PH, .55, 2.90, 3.15, hl=.03)
    D_(lampa("p_klic", "AREA", (-3.4, -4.0, 3.6), (0, .4, 1.0), 420, "#FFF3E2", size=2.2, shape="DISK")), D_(lampa("p_vypln", "AREA", (4.4, -3.0, 2.6), (.2, .5, 1.0), 150, "#FFD0DA", size=2.0, shape="DISK")), D_(lampa("p_okno_s", "AREA", (-4.05, 2.6, 2.0), (-1.5, -1, .6), 110, "#E6F4FF", size=1.6))
