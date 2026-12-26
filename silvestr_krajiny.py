"""
Papírové krajiny na roletách pro „Silvestr po celém světě“: světelné boxy z vrstveného papíru. Každé místo má několik vrstev za sebou, vzadu mlžnější a světlejší,
vpředu sytější a tmavší, světlou hranu střihu, uvnitř vrstevnice a kousky, které žijí (palmy, vlak, vyhlídkové kolo, plachetnice, dým, sníh, plameny…).
Předlohy (maneaba, fale, pagoda, torii, Burdž al-Arab, velbloud s čabrakou, Tower Bridge, tallinnské věže, azorský mlýn, Chichén Itzá, Karlův most) jen pro tvary a poměry.
Místní souřadnice rolety: x −1,75…1,75; y záporně směrem ke kameře; z od 0 (strop) do −2,95 (dole).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gulas_scena import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402

RW, RH = 3.5, 2.95
VSECH, VIDET = [], set()                                       # všechny rekvizity filmu a to, co je zrovna vidět


def novy(*obj):
    for o in obj:
        o.hide_render = True
        VSECH.append(o)
    return obj[0] if len(obj) == 1 else obj


def dilek(jm, stav, tl=.004, bevel=0):
    """Postaví rekvizitu funkcí stav(Obj) a přidá obrys."""
    g = Obj(jm)
    stav(g)
    o = g.done(bevel)
    return novy(obrys(o, tl) if tl else o)


# ============================================================================ barvy a papír
def michej(L_, u):
    """Barva z přechodu [(poloha, hex)] v bodě u."""
    for (a, c), (b, d) in zip(L_, L_[1:]):
        if u <= b:
            v = max(0, (u - a) / (b - a))
            x, y = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (c, d))
            return "#%02X%02X%02X" % tuple(round(p + (q - p) * v) for p, q in zip(x, y))
    return L_[-1][1]


mich = lambda a, b, u: michej([(0, a), (1, b)], u)


def pm(jm, c, em=.30):
    """Barevný papír, zezadu prosvícený."""
    m = mat("z_" + jm, c, .85, em=em)
    m.cycles.emission_sampling = "NONE"
    return m


P_ = lambda c, em=.34: pm(f"{c}{em:.2f}", c, em)
ZLP, ZAR_Z, ZAR_Z2 = mat("z_zlato", "#F2B63C", .3, em=.35, metal=.5), mat("z_zarovka", "#FFE3A0", em=3.2), mat("z_zarovka2", "#FFE3A0", em=3.2)
OKZ, OKZ2, OKR, OKM = P_("#FFCB62", 1.7), P_("#FFE9B4", 1.5), P_("#FF9A5C", 1.4), P_("#9FD0FF", 1.1)
SNEH_P, TMA_P, BIL_P = P_("#F1F5FF", .62), P_("#1B1E3C", .10), P_("#FFF6E2", .55)


# ============================================================================ stavebnice: vrstva, kruh, mrak, voda, okno, dům…
okraj = lambda f, n=44, a=-1.75, b=1.75: [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]
hrb_ = lambda x, c, s, v: v * math.exp(-((x - c) / s) ** 2)


def vrstva(g, B, y, c, em=.34, dol=-RH, lem=.30, pasy=0, krok=.11, do="#101A44", tl=.030):
    """Vrstva krajiny: líc podle horního okraje B, tloušťka papíru, světlá hrana střihu a uvnitř vrstevnice směrem k barvě do."""
    for j in range(pasy + 1):
        c_, yy = mich(c, do, .42 * j / (pasy + 1)), y - .004 * j
        Q = B if j == 0 else [(x, max(dol, z - krok * j * (.85 + .35 * math.sin(x * 3.1 + j * 1.9)))) for x, z in B]
        m, ml = P_(c_, em), P_(mich(c_, "#FFF4DC", lem), em + .10)
        for (a, b), (d, e) in zip(Q, Q[1:]):
            g.poly([(a, yy, dol), (d, yy, dol), (d, yy, e), (a, yy, b)], m).poly([(a, yy - .0015, b - .010), (d, yy - .0015, e - .010), (d, yy - .0015, e), (a, yy - .0015, b)], ml)
            if j == 0:
                g.poly([(a, yy, b), (d, yy, e), (d, yy + tl, e), (a, yy + tl, b)], ml)


def kotouc(g, x, y, z, r_, m, n=18, rz=None):
    return g.poly([(x + r_ * math.cos(2 * math.pi * i / n), y, z + (rz or r_) * math.sin(2 * math.pi * i / n)) for i in range(n)], m)


def deska_(g, x, y, z, w_, h, m, hl=0.):
    """Obdélník čelem ke kameře (střed x, spodek z); s hloubkou je to kvádr."""
    if hl:
        return g.box((x, y + hl / 2, z + h / 2), (w_, hl, h), m)
    return g.poly([(x - w_ / 2, y, z), (x + w_ / 2, y, z), (x + w_ / 2, y, z + h), (x - w_ / 2, y, z + h)], m)


def mesic(g, x, z, r_, nebe, c="#FFF3C8", y=-.030, em=1.0, dulky=True):
    for i, k_ in enumerate((2.5, 1.95, 1.50, 1.20)):           # sbíhající se kruhy z průsvitného papíru
        kotouc(g, x, y + .008 - .002 * i, z, r_ * k_, P_(mich(nebe, c, .06 + .08 * i), .62), 26)
    kotouc(g, x, y - .002, z, r_, P_(c, em), 26)
    if dulky:
        for dx, dz, k_ in ((-.35, .25, .20), (.25, .38, .13), (.32, -.30, .24), (-.25, -.42, .12), (.03, .02, .10), (-.62, -.10, .10), (.62, .16, .09)):
            kotouc(g, x + dx * r_, y - .004, z + dz * r_, r_ * k_, P_(mich(c, "#C99A66", .32), .75), 10)


def mrak(g, x, z, v, c, y=-.046, c2="#FFFFFF"):
    """Vystřižený mrak o dvou vrstvách."""
    for j, (dz, q, u) in enumerate(((0, 1., 0.), (-.06, .80, .20))):
        m, yy = P_(mich(c, c2, u), .52), y - .007 * j
        for dx, h, r_ in ((-.60, .02, .14), (-.34, .11, .20), (.0, .17, .27), (.36, .10, .20), (.62, .02, .13)):
            kotouc(g, x + dx * v * q + .05 * j * v, yy, z + (h + dz) * v, r_ * v * q, m, 14)
        g.poly([(x - .74 * v * q, yy, z + (dz - .10) * v), (x + .80 * v * q, yy, z + (dz - .10) * v), (x + .66 * v * q, yy, z + (dz + .10) * v), (x - .62 * v * q, yy, z + (dz + .10) * v)], m)


def pruh(g, x, z, w_, h, c, y=-.040, em=.55):
    """Protáhlý mráček: čočka."""
    g.poly([(x + w_ / 2 * a, y, z + h * b) for a, b in ((-1, 0), (-.5, -.42), (.1, -.5), (.7, -.3), (1, 0), (.6, .42), (0, .5), (-.6, .32))], P_(c, em))


def voda(g, z0, z1, c0, c1, y, n=8, vl=6.5, amp=.020, em=.36, lem=.22):
    """Papírové vlny s lasturovým okrajem, k divákovi větší."""
    for i in range(n):
        u = i / max(1, n - 1)
        f, zz = vl * (2.1 - 1.2 * u), z0 + (z1 - z0) * u ** 1.3
        vrstva(g, okraj(lambda x: zz + amp * (.25 + u) * (abs(math.sin(x * f + i * 2.1)) - .4), round(26 * (2.1 - 1.2 * u))), y - .010 * i, mich(c0, c1, u), em, lem=lem)


def kere(g, x0, x1, z, r_, c, y, n=12, rady=2, em=.34, zrno=1):
    """Koruny stromů / křoví: řady kruhů, spodní tmavší."""
    q = random.Random(zrno)
    for j in range(rady):
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5 * (j % 2) + .25) / n
            rr = r_ * q.uniform(.8, 1.2)
            kotouc(g, x, y - .005 * j - .001 * (i % 2), z - r_ * .8 * j + q.uniform(-.2, .2) * r_, rr, P_(mich(c, "#0E1C3C", .16 * j + .10 * (i % 2)), em), 9)


def okno(g, x, y, z, w_, h, m=None, ram=None, kriz=True):
    """Rozsvícené okno (střed) s rámem a křížem."""
    if ram:
        deska_(g, x, y - .002, z - h / 2 - .008, w_ + .018, h + .018, ram).box((x, y - .006, z - h / 2 - .010), (w_ + .03, .010, .010), ram)
    deska_(g, x, y - .004, z - h / 2, w_, h, m or OKZ)
    if kriz and w_ > .022:
        g.poly([(x - .0025, y - .006, z - h / 2), (x + .0025, y - .006, z - h / 2), (x + .0025, y - .006, z + h / 2), (x - .0025, y - .006, z + h / 2)], TMA_P).poly([(x - w_ / 2, y - .006, z + h * .10), (x + w_ / 2, y - .006, z + h * .10), (x + w_ / 2, y - .006, z + h * .10 + .005), (x - w_ / 2, y - .006, z + h * .10 + .005)], TMA_P)


def dum(g, x, y, z, w_, h, c, strecha="#B8452F", typ="stit", hs=None, nx=2, nz=2, sv=.75, snih=True, zrno=0, em=.42, komin=True, dvere=True, ram=None):
    """Domek s okny; typ střechy: stit (štít dopředu), stup (stupňovitý štít), valba (střecha šikmo dopředu), rovna."""
    q, hs = random.Random(zrno * 7 + round(x * 100)), hs or w_ * .8
    m, mt, ms, ml = P_(c, em), P_(mich(c, "#1B2458", .32), em), P_(strecha, em), P_(mich(strecha, "#1B1440", .30), em)
    deska_(g, x, y, z, w_, h, m, .03).poly([(x + w_ * .34, y - .001, z), (x + w_ / 2, y - .001, z), (x + w_ / 2, y - .001, z + h), (x + w_ * .34, y - .001, z + h)], mt)
    deska_(g, x, y - .004, z + h - .010, w_ + .012, .012, P_(mich(c, "#FFFFFF", .4), em + .1))
    if komin:
        deska_(g, x + w_ * .24, y + .006, z + h, .030, hs * .92, P_(mich(strecha, "#3A2A40", .4), em), .02)
        if snih:
            deska_(g, x + w_ * .24, y + .002, z + h + hs * .92, .042, .014, SNEH_P, .02)
    if typ == "stit":
        g.poly([(x - w_ / 2, y, z + h), (x + w_ / 2, y, z + h), (x, y, z + h + hs)], m)
        for sg in (-1, 1):                                     # tašky a sníh po hraně štítu
            g.poly([(x + sg * (w_ / 2 + .022), y - .008, z + h - .012), (x + sg * (w_ / 2 - .010), y - .008, z + h - .012), (x, y - .008, z + h + hs - .016), (x, y - .008, z + h + hs + .024)], ms if not snih else SNEH_P)
        okno(g, x, y, z + h + hs * .30, w_ * .17, w_ * .20, q.choice((OKZ, OKZ2, OKR)), ram, False)
    elif typ == "stup":
        for i in range(4):
            deska_(g, x, y, z + h + hs * i / 4, w_ * (1 - .24 * i), hs / 4, m).poly([(x - w_ * (1 - .24 * i) / 2 - .004, y - .003, z + h + hs * (i + 1) / 4 - .008), (x + w_ * (1 - .24 * i) / 2 + .004, y - .003, z + h + hs * (i + 1) / 4 - .008), (x + w_ * (1 - .24 * i) / 2 + .004, y - .003, z + h + hs * (i + 1) / 4 + .004), (x - w_ * (1 - .24 * i) / 2 - .004, y - .003, z + h + hs * (i + 1) / 4 + .004)], SNEH_P if snih else ms)
        okno(g, x, y, z + h + hs * .32, w_ * .20, w_ * .24, q.choice((OKZ, OKZ2, OKR)), ram, False)
    elif typ == "valba":
        a, b = w_ / 2 + .02, w_ * .34
        for i in range(4):                                     # řady tašek
            u, v = i / 4, (i + 1) / 4
            g.poly([(x - a + (a - b) * u, y - .004 - .001 * i, z + h + hs * u - .01), (x + a - (a - b) * u, y - .004 - .001 * i, z + h + hs * u - .01), (x + a - (a - b) * v, y - .001 * i, z + h + hs * v), (x - a + (a - b) * v, y - .001 * i, z + h + hs * v)], (ms, ml)[i % 2])
        if snih:
            g.poly([(x - b - (a - b) * .30, y - .008, z + h + hs * .70), (x - b * .4, y - .008, z + h + hs * .58), (x + b * .3, y - .008, z + h + hs * .72), (x + b + (a - b) * .26, y - .008, z + h + hs * .62), (x + b, y - .008, z + h + hs + .010), (x - b, y - .008, z + h + hs + .010)], SNEH_P)
        g.poly([(x - .030, y - .010, z + h + hs * .10), (x + .030, y - .010, z + h + hs * .10), (x + .030, y - .010, z + h + hs * .42), (x, y - .010, z + h + hs * .62), (x - .030, y - .010, z + h + hs * .42)], m)
        okno(g, x, y - .010, z + h + hs * .28, .026, .034, OKZ, None, False)
    for j in range(nz):
        for i in range(nx):
            if j == 0 and dvere and i == nx // 2:
                g.poly([(x + w_ * ((i + .5) / nx - .5) + a * w_ * .10, y - .004, z + b * h) for a, b in ((-1, 0), (1, 0), (1, .24), (.6, .31), (0, .34), (-.6, .31), (-1, .24))], P_(mich(strecha, "#2A1A30", .35), .3))
                continue
            okno(g, x + w_ * ((i + .5) / nx - .5) * .86, y, z + h * (j + .55) / nz, min(.9 * w_ / nx * .52, .06), min(h / nz * .52, .085), q.choice((OKZ, OKZ, OKZ2, OKR)) if q.random() < sv else P_("#33406E", .25), ram)


def girlanda(g, a, b, prohyb, n, barvy, r_=.017, drat="#241F3C", em=2.0):
    """Provaz se žárovkami prověšený mezi dvěma body."""
    a, b = V(a), V(b)
    p = lambda u: a + (b - a) * u - V((0, 0, 4 * prohyb * u * (1 - u)))
    for i in range(12):
        c, d = p(i / 12), p((i + 1) / 12)
        g.poly([c, d, d + V((0, 0, .006)), c + V((0, 0, .006))], P_(drat, .1))
    for i in range(n):
        c = p((i + .5) / n)
        g.ball(c - V((0, .004, r_)), (r_, r_, r_ * 1.25), P_(barvy[i % len(barvy)], em), 1)


def lampa_p(g, x, y, z, h, c="#FFE1A0", m=None):
    """Pouliční lampa se září."""
    m = m or P_("#20264E", .2)
    deska_(g, x, y, z, .012, h, m, .012)
    kotouc(g, x, y - .003, z + h + .022, .046, P_(mich("#4A4FA8", c, .35), .55), 12)
    kotouc(g, x, y - .006, z + h + .022, .024, P_(c, 2.0), 10)
    deska_(g, x, y - .007, z + h + .044, .030, .008, m)


def panacek(g, x, y, z, v, c, vlasy="#5A3A28", ruce=False, kuze="#F0C4A0"):
    """Malý člověk z papíru."""
    g.poly([(x - .030 * v, y, z), (x + .030 * v, y, z), (x + .018 * v, y, z + .080 * v), (x - .018 * v, y, z + .080 * v)], P_(c, .45))
    kotouc(g, x, y - .002, z + .098 * v, .020 * v, P_(kuze, .5), 9)
    g.poly([(x - .021 * v, y - .004, z + .100 * v), (x + .021 * v, y - .004, z + .100 * v), (x + .014 * v, y - .004, z + .122 * v), (x - .014 * v, y - .004, z + .122 * v)], P_(vlasy, .3))
    if ruce:
        for sg in (-1, 1):
            g.poly([(x + sg * .014 * v, y - .001, z + .074 * v), (x + sg * .022 * v, y - .001, z + .062 * v), (x + sg * .044 * v, y - .001, z + .112 * v), (x + sg * .037 * v, y - .001, z + .116 * v)], P_(c, .45))


# ============================================================================ co se hýbe
def zivy(jm, stav, fce, tl=0):
    """Pohyblivý kousek krajiny: fce(t) vrací místní matici, None = není vidět."""
    o = dilek("Z_" + jm, stav, tl)
    o.visible_diffuse = False

    def f(t, X):
        M_ = fce(t)
        if M_ is None:
            return []
        o.matrix_world = X @ M_
        return [o]
    return f


def odlesk(jm, x, z0, z1, r_, c, y, em=1.2, n=10):
    """Třpyt na vodě: čočky pod světlem, chvějí se."""
    def st(g):
        q = random.Random(jm)
        for i in range(n):
            u = (i + .5) / n
            a, xx, zz = r_ * (.45 + .75 * u) * q.uniform(.55, 1.1), q.uniform(-.3, .3) * r_ * (.4 + u), z0 + (z1 - z0) * u ** 1.2
            g.poly([(xx - a, 0, zz), (xx, 0, zz - .009 - .006 * u), (xx + a, 0, zz), (xx, 0, zz + .009 + .006 * u)], P_(c, em))
    return zivy(jm, st, lambda t: T(x + .020 * math.sin(t * 2.3 + x * 5), y, .004 * math.sin(t * 3.1 + x)) @ zv(1 + .10 * math.sin(t * 4.1 + x * 3), 1, 1))


def palma(jm, x, y, z, h, nakl, zrno=0, listi=("#3BB878", "#24895A", "#17634A"), kmen=("#94603C", "#6E4028")):
    """Palma s článkovaným kmenem a zpeřenými listy, koruna se pohupuje ve větru."""
    def st(g):
        q = lambda u: V((nakl * u ** 1.7, 0, h * u))
        for i in range(12):
            r_ = .050 * (1 - .042 * i) * h ** .4
            g.cyl(q(i / 12), q((i + 1) / 12), r_ * .90, r_ * 1.14, P_(kmen[i % 2], .30), 7)
        v = q(1)
        for i, a in enumerate((202, -22, 176, 6, 150, 30, 124, 54, 100, 78, 226, -46)):
            s_ = .46 * h ** .75 * (1.05 if i % 3 else .90)
            d = V((math.cos(rad(a)), 0, math.sin(rad(a)) * .62 + .16))
            p = lambda u: v + d * s_ * u + V((0, -.010 - .006 * i, -.56 * s_ * u * u))
            for j in range(10):
                u0, u1 = .05 + .095 * j, .05 + .095 * (j + 1)
                A_, B_ = p(u0), p(u1)
                e = B_ - A_
                n_ = V((-e.z, 0, e.x)).normalized()
                dl = s_ * .34 * math.sin(math.pi * min(1., .22 + .80 * u0)) ** .7
                for sg in (-1, 1):
                    g.poly([A_, B_, B_ + e * 1.1 + n_ * sg * dl - V((0, 0, .16 * dl))], P_(listi[(i + (sg > 0)) % 3], .34))
        for a in (-1, 0, 1):
            g.ball(v + V((a * .045, -.075, -.045 - .012 * (a == 0))), (.034,) * 3, P_("#7A4A2A", .25), 1)
    return zivy(jm, st, lambda t: T(x, y, z) @ Ry(1.6 * math.sin(t * 1.5 + zrno * 1.7) + .6 * math.sin(t * 3.7 + zrno)).to_4x4())


def plamen(jm, x, y, z, v=1.):
    """Pochodeň: tyč a neklidný plamen."""
    def st(g):
        for (r_, h, c, em, dy) in ((.050, .150, "#FF5A2A", 1.3, 0), (.036, .110, "#FFA02E", 1.7, -.004), (.020, .066, "#FFF0B0", 2.4, -.008)):
            g.poly([(r_ * v * a, dy, h * v * b) for a, b in ((-.5, .02), (0, -.06), (.5, .02), (.95, .24), (.80, .50), (.34, .72), (.10, 1.0), (-.18, .74), (-.74, .52), (-.95, .24))], P_(c, em))
    return zivy(jm, st, lambda t: T(x, y, z) @ Ry(5 * math.sin(t * 11 + x * 9)).to_4x4() @ zv(1 + .10 * math.sin(t * 17 + x), 1, 1 + .20 * math.sin(t * 13 + x * 7)))


def pochoden(g, x, y, z, h, v=1.):
    deska_(g, x, y, z, .022 * v, h, P_("#7A4A2A", .25), .02)
    for i in range(4):
        deska_(g, x, y - .003, z + h * (.70 + .07 * i), .040 * v, h * .045, P_(("#D9A24A", "#A8702E")[i % 2], .35))


def dym(jm, x, y, z, c, v=1., h=.5, vitr=.12, n=4, rych=.22):
    """Dým z komína: obláčky stoupají a rozplývají se do velikosti nuly."""
    os_ = [dilek(f"Z_{jm}{i}", lambda g: [kotouc(g, dx * .05, -.001 * j, dz * .05, r_ * .05, P_(mich(c, "#FFFFFF", .10 * j), .50), 10) for j, (dx, dz, r_) in enumerate(((0, 0, 1.), (-.8, -.3, .7), (.75, -.25, .75)))], 0) for i in range(n)]

    def f(t, X):
        L_ = []
        for i, o in enumerate(os_):
            u = (t * rych + i / n) % 1
            s_ = v * (.35 + 1.1 * u) * min(1, u * 8) * min(1, (1 - u) * 4)
            if s_ > .02:
                o.matrix_world = X @ T(x + vitr * u ** 1.4 + .02 * math.sin(t * 2 + i * 2), y - .002 * i, z + h * u) @ zv(s_, 1, s_)
                L_.append(o)
        return L_
    return f


def roj_p(jm, n, c, em, r_, draha, hruby=False):
    """Drobnosti ve vzduchu (sníh, okvětní lístky, jiskry): draha(q, t) → místní polohy N×3."""
    R_ = Roj("Z_" + jm, n, P_(c, em), hruby)
    novy(R_.o)
    R_.o.visible_diffuse = False
    q = np.random.default_rng(len(jm) + n).random((n, 6))

    def f(t, X):
        M_ = np.array(X)
        R_.set(draha(q, t) @ M_[:3, :3].T + M_[:3, 3], r_ * (.55 + .9 * q[:, 5]))
        return [R_.o]
    return f


# ============================================================================ PRAHA o půlnoci (roleta „2027“)
def z_noc(g):
    mesic(g, -1.22, -1.18, .15, "#1B2C74")
    for x, z, v, c in ((-1.10, -1.40, .40, "#4457A8"), (.02, -1.22, .28, "#33458F"), (1.42, -.98, .32, "#2C3E86"), (.42, -1.46, .34, "#4457A8")):
        mrak(g, x, z, v, c)
    vrstva(g, okraj(lambda x: -1.96 + hrb_(x, 1.0, .75, .18) + hrb_(x, -.18, .34, .16)), -.055, "#3A4C9E", pasy=2)
    OC = P_("#C9D3F2", .5)                                      # rozhledna na Petříně
    for i in range(6):
        a, b, s_ = i / 6, (i + 1) / 6, lambda u: .050 * (1 - u) ** 1.5 + .010
        for sg in (-1, 1):
            g.cyl((-.18 + sg * s_(a), -.060, -1.81 + .34 * a), (-.18 + sg * s_(b), -.060, -1.81 + .34 * b), .004, .004, OC, 4).cyl((-.18 + sg * s_(a), -.060, -1.81 + .34 * a), (-.18 - sg * s_(b), -.060, -1.81 + .34 * b), .0025, .0025, OC, 3)
    deska_(g, -.18, -.064, -1.49, .042, .032, OKZ).box((-.18, -.062, -1.43), (.006, .006, .08), OC)
    kotouc(g, -.18, -.066, -1.385, .012, P_("#FF4A3A", 2.4), 8)
    X, Z, y = 1.04, -1.80, -.070                                 # Hradčany a chrám svatého Víta
    KA, KB, ME, ST = P_("#F0D092", .52), P_("#CFA660", .46), P_("#57A08F", .46), P_("#42608E", .42)
    deska_(g, X, y, Z, 1.24, .17, KA, .03).poly([(X - .63, y - .003, Z + .165), (X + .63, y - .003, Z + .165), (X + .58, y - .003, Z + .235), (X - .58, y - .003, Z + .235)], ST)
    for i in range(22):
        for j in range(2):
            deska_(g, X - .59 + 1.18 * i / 21, y - .004, Z + .035 + .070 * j, .022, .038, OKZ2 if (i * 7 + j * 3) % 5 else OKR)
    for i in range(8):
        deska_(g, X - .52 + .149 * i, y - .006, Z + .19, .012, .04, ST)
    deska_(g, X + .09, y - .012, Z + .16, .38, .20, KB, .03).poly([(X - .10, y - .014, Z + .36), (X + .28, y - .014, Z + .36), (X + .25, y - .014, Z + .47), (X - .06, y - .014, Z + .47)], ME)
    for i in range(8):
        xx = X - .085 + .050 * i
        g.poly([(xx - .010, y - .018, Z + .30), (xx + .010, y - .018, Z + .30), (xx, y - .018, Z + .44)], KA)
        deska_(g, xx + .025, y - .017, Z + .20, .016, .10, OKZ)
    deska_(g, X - .10, y - .022, Z + .10, .092, .50, KA, .03)
    for h in (.20, .34, .48):
        deska_(g, X - .10, y - .025, Z + h, .100, .010, KB)
    deska_(g, X - .10, y - .026, Z + .37, .034, .085, OKZ), kotouc(g, X - .10, y - .027, Z + .300, .022, P_("#FFF3C8", 1.5), 12)
    g.ball((X - .10, y - .006, Z + .620), (.050, .022, .046), ME, 2).cyl((X - .10, y - .006, Z + .655), (X - .10, y - .006, Z + .690), .020, .018, KA, 8).ball((X - .10, y - .006, Z + .700), (.024, .016, .020), ME, 1).cyl((X - .10, y - .006, Z + .715), (X - .10, y - .006, Z + .800), .007, .001, ZLP, 5)
    for dx in (.245, .315):
        deska_(g, X + dx, y - .022, Z + .12, .052, .40, KA, .03), deska_(g, X + dx, y - .026, Z + .38, .018, .09, OKZ)
        g.cyl((X + dx, y - .008, Z + .52), (X + dx, y - .008, Z + .74), .034, .001, ST, 6)
        for sg in (-1, 1):
            g.cyl((X + dx + sg * .024, y - .010, Z + .51), (X + dx + sg * .024, y - .010, Z + .58), .008, .001, KB, 4)
    for dx in (-.44, -.36):                                    # bílé věže svatého Jiří
        deska_(g, X + dx, y - .010, Z + .14, .040, .22, P_("#F6EFE0", .6), .02), g.cyl((X + dx, y, Z + .36), (X + dx, y, Z + .47), .028, .001, ST, 6)
    kere(g, .30, 1.75, -1.86, .050, "#2C6A78", -.098, 18, 2), kere(g, -.62, .30, -1.95, .045, "#2A5C80", -.080, 12, 2)
    for i, (x, w_, h, c, s_, ty) in enumerate(((-1.62, .24, .26, "#F1D8A8", "#C8543A", "valba"), (-1.38, .20, .34, "#E9B98A", "#A8402E", "stit"), (-1.17, .21, .24, "#F4E6CC", "#C8543A", "valba"), (-.94, .20, .32, "#D99A7E", "#B34A34", "stit"), (-.70, .24, .22, "#EFD9B0", "#C8543A", "valba"), (-.46, .19, .33, "#C9D3B8", "#A8402E", "stit"), (-.23, .24, .25, "#F1D8A8", "#C8543A", "valba"),
                                              (.02, .20, .30, "#E9B98A", "#B34A34", "stit"), (.62, .22, .24, "#F4E6CC", "#C8543A", "valba"), (.86, .20, .32, "#EBC08C", "#A8402E", "stit"), (1.09, .23, .23, "#D9B6A0", "#C8543A", "valba"), (1.33, .20, .31, "#EFD9B0", "#B34A34", "stit"), (1.58, .24, .25, "#E9B98A", "#C8543A", "valba"))):
        dum(g, x, -.112 - .004 * (i % 2), -2.36 + .02 * (i % 3), w_, h, c, s_, ty, nx=2 + (w_ > .21), zrno=i, hs=.15 if ty == "valba" else .13)
    x = .33                                                    # chrám svatého Mikuláše: kopule a zvonice
    deska_(g, x, -.122, -2.36, .30, .34, P_("#F3E3BC", .5), .03), g.ball((x, -.108, -1.99), (.108, .05, .100), ME, 2).cyl((x, -.112, -1.90), (x, -.112, -1.84), .030, .026, P_("#F3E3BC", .5), 8).ball((x, -.112, -1.83), (.032, .02, .026), ME, 1).cyl((x, -.112, -1.81), (x, -.112, -1.73), .006, .001, ZLP, 5)
    for i in range(4):
        deska_(g, x - .10 + .067 * i, -.126, -2.27, .030, .11, OKZ), g.cyl((x - .118 + .079 * i, -.128, -2.03), (x - .118 + .079 * i, -.128, -2.31), .007, .008, BIL_P, 5)
    deska_(g, x + .185, -.120, -2.36, .075, .50, P_("#E8CF9A", .5), .03), g.ball((x + .185, -.106, -1.85), (.042, .02, .036), ME, 1).cyl((x + .185, -.106, -1.82), (x + .185, -.106, -1.72), .010, .001, ME, 5), deska_(g, x + .185, -.124, -1.97, .028, .06, OKZ)
    voda(g, -2.42, -2.60, "#1E3280", "#263E96", -.135, 4)
    KM, KM2 = P_("#D9B77C", .40), P_("#8C6E52", .30)             # Karlův most: oblouky, sochy, lampy a lidé
    y, zd, n = -.185, -2.40, 7
    for i in range(n):
        a, b = -1.75 + .5 * i + .055, -1.75 + .5 * (i + 1) - .055
        A_ = [(a + (b - a) * j / 12, zd - .20 + .15 * math.sin(math.pi * j / 12)) for j in range(13)]
        for (p, q), (r_, s_) in zip(A_, A_[1:]):
            g.poly([(p, y, q), (r_, y, s_), (r_, y, zd), (p, y, zd)], KM).poly([(p, y, q), (r_, y, s_), (r_, y + .05, s_), (p, y + .05, q)], KM2).poly([(p, y - .002, q), (r_, y - .002, s_), (r_, y - .002, s_ + .016), (p, y - .002, q + .016)], P_("#F0D8A4", .5))
        lampa_p(g, (a + b) / 2, y - .004, zd + .04, .12)
        for k_, c in enumerate(("#D8432F", "#2E7BE8", "#FFC43A") if i % 2 else ("#1FA79A", "#F0357F")):
            panacek(g, (a + b) / 2 - .12 + .07 * k_ + (.09 if k_ == 2 else 0), y + .006, zd + .035, .78, c, ruce=(i + k_) % 3 == 0)
    for i in range(n + 1):
        x = -1.75 + .5 * i
        deska_(g, x, y, -2.78, .11, .40, KM, .05).poly([(x - .055, y - .001, -2.78), (x + .055, y - .001, -2.78), (x + .055, y - .001, zd - .16), (x, y - .030, zd - .11), (x - .055, y - .001, zd - .16)], KM2)
        deska_(g, x, y - .006, zd + .03, .050, .05, KM), g.poly([(x - .022, y - .008, zd + .08), (x + .022, y - .008, zd + .08), (x + .012, y - .008, zd + .165), (x - .012, y - .008, zd + .165)], P_("#4A5488", .35)), kotouc(g, x, y - .009, zd + .180, .015, P_("#4A5488", .35), 8), kotouc(g, x, y - .007, zd + .186, .026, ZLP, 10)
    g.box((0, y + .02, zd + .012), (3.5, .06, .045), KM).box((0, y + .02, zd + .038), (3.5, .066, .012), SNEH_P)
    x, zz = -1.40, -2.42                                         # Staroměstská mostecká věž
    KT, KT2 = P_("#A98A66", .40), P_("#6E5848", .32)
    deska_(g, x, y - .05, zz, .27, .62, KT, .06)
    g.poly([(x - .07, y - .052, zz), (x + .07, y - .052, zz), (x + .07, y - .052, zz + .14), (x, y - .052, zz + .235), (x - .07, y - .052, zz + .14)], TMA_P)
    for h, w_ in ((.27, .29), (.44, .29), (.60, .30)):
        deska_(g, x, y - .056, zz + h, w_, .014, KT2)
    for dx in (-.075, .075):
        g.poly([(x + dx - .020, y - .054, zz + .31), (x + dx + .020, y - .054, zz + .31), (x + dx + .020, y - .054, zz + .375), (x + dx, y - .054, zz + .41), (x + dx - .020, y - .054, zz + .375)], OKZ), okno(g, x + dx, y - .053, zz + .52, .034, .07, OKZ)
    g.poly([(x - .10, y - .046, zz + .62), (x + .10, y - .046, zz + .62), (x + .035, y - .046, zz + .90), (x - .035, y - .046, zz + .90)], ST).poly([(x - .066, y - .048, zz + .76), (x - .01, y - .048, zz + .72), (x + .04, y - .048, zz + .78), (x + .066, y - .048, zz + .74), (x + .035, y - .048, zz + .905), (x - .035, y - .048, zz + .905)], SNEH_P)
    for dx in (-.115, .115):
        deska_(g, x + dx, y - .060, zz + .60, .050, .12, KT, .02), g.cyl((x + dx, y - .05, zz + .72), (x + dx, y - .05, zz + .92), .032, .001, ST, 6)
    voda(g, -2.76, -2.90, "#2A44A0", "#16276A", -.225, 4, amp=.024)
    L_ = [odlesk("noc_m", -1.05, -2.74, -2.93, .10, "#FFF3C8", -.268), dym("noc_d1", -1.33, -.10, -1.90, "#8C9AD6", .9), dym("noc_d2", .91, -.10, -1.92, "#8C9AD6", .8)]
    L_ += [odlesk(f"noc_l{i}", -1.0 + .5 * i, -2.74, -2.93, .045, "#FFC46A", -.266, 1.4, 6) for i in range(6)]

    def lodka(h):
        h.poly([(-.26, 0, .0), (.24, 0, 0), (.30, 0, .062), (-.28, 0, .062)], P_("#F6EFE0", .5)).poly([(-.27, -.002, .024), (.265, -.002, .024), (.272, -.002, .034), (-.273, -.002, .034)], P_("#D8432F", .5))
        deska_(h, -.02, -.001, .062, .38, .060, P_("#E9D3A6", .5), .02), deska_(h, -.02, -.003, .122, .42, .010, P_("#2C3C94", .4), .02)
        for i in range(7):
            deska_(h, -.17 + .05 * i, -.004, .074, .032, .034, OKZ)
        girlanda(h, (-.27, -.006, .10), (.28, -.006, .10), -.10, 9, ("#FF6FA8", "#FFD36A", "#7CD8FF"), .010)
    return L_ + [zivy("noc_lod", lodka, lambda t: T(.42 + .20 * math.sin(t * .35), -.250, -2.86 + .006 * math.sin(t * 2.2)) @ Ry(.8 * math.sin(t * 1.9)).to_4x4())]


# ============================================================================ KIRIBATI: atol, laguna, maneaba, výložníková kanoe
def ptak(g, v, c="#1B2040"):
    """Fregatka: dlouhá lomená křídla, vidličnatý ocas a rudý vak."""
    m = P_(c, .15)
    for sg in (-1, 1):
        g.poly([(0, 0, .012 * v), (sg * .070 * v, 0, .062 * v), (sg * .190 * v, 0, .010 * v), (sg * .078 * v, 0, .034 * v), (0, 0, -.016 * v)], m).poly([(0, 0, -.010 * v), (sg * .030 * v, 0, -.095 * v), (sg * .006 * v, 0, -.050 * v)], m)
    kotouc(g, 0, -.002, .012 * v, .014 * v, P_("#F0353A", .9), 8)


def ibisek(g, x, y, z, v, c="#FF4F7C"):
    for i in range(5):
        a = 1.257 * i + .3
        kotouc(g, x + .62 * v * math.cos(a), y, z + .62 * v * math.sin(a), v * .52, P_(c, .62), 9), kotouc(g, x + .40 * v * math.cos(a), y - .002, z + .40 * v * math.sin(a), v * .26, P_(mich(c, "#5A0A30", .30), .5), 7)
    g.poly([(x - .010, y - .004, z), (x + .010, y - .004, z), (x + v * .55, y - .012, z - v * .55), (x + v * .45, y - .012, z - v * .65)], P_("#FFD94A", .9))


def list_(g, x, y, z, dl, a, c, sir=.20):
    """List s žilkou."""
    d, n_ = V((math.cos(rad(a)), 0, math.sin(rad(a)))), V((-math.sin(rad(a)), 0, math.cos(rad(a))))
    p = lambda u, s_: V((x, y, z)) + d * dl * u + n_ * dl * s_
    for sg, cc in ((1, c), (-1, mich(c, "#0E2C3A", .28))):
        g.poly([p(0, 0), p(.28, sg * sir), p(.62, sg * sir * .86), p(1, 0)], P_(cc, .34))


def z_kiribati(g):
    mesic(g, .06, -1.22, .165, "#1F4C96")
    for x, z, v, c in ((-.66, -1.46, .40, "#5FB4C6"), (.74, -1.42, .46, "#52A6C0"), (1.40, -1.24, .34, "#3C82B4"), (-1.34, -1.16, .36, "#3272AC"), (.20, -1.52, .30, "#74C4CC")):
        mrak(g, x, z, v, c)
    for x, w_ in ((-1.02, .46), (-.40, .24), (.62, .30), (1.28, .46)):      # ostrůvky atolu na obzoru
        vrstva(g, [(x - w_ / 2, -1.632), (x - w_ * .3, -1.612), (x, -1.604), (x + w_ * .3, -1.612), (x + w_ / 2, -1.632)], -.056, "#1D7A74", dol=-1.66)
        for i in range(int(w_ / .07)):
            xx, h = x - w_ * .36 + .066 * i, .055 + .022 * ((i * 5) % 3)
            g.poly([(xx - .003, -.057, -1.61), (xx + .003, -.057, -1.61), (xx + .012, -.057, -1.61 + h), (xx + .008, -.057, -1.61 + h)], P_("#155A60", .3))
            for a in (-25, 20, 65, 115, 160, 205):
                g.poly([(xx + .010, -.058, -1.606 + h), (xx + .010 + .034 * math.cos(rad(a)), -.058, -1.606 + h + .026 * math.sin(rad(a))), (xx + .010 + .024 * math.cos(rad(a + 24)), -.058, -1.612 + h + .016 * math.sin(rad(a + 24)))], P_("#155A60", .3))
    voda(g, -1.63, -2.26, "#1C62AC", "#2FC9C2", -.062, 9)
    vrstva(g, okraj(lambda x: -2.32 + .05 * math.sin(x * 2.2) + .016 * abs(math.sin(x * 9)), 60), -.160, "#6FE3D0", .42, lem=.55)
    pl = lambda x: -2.60 + hrb_(x, -1.55, .62, .40) + hrb_(x, 1.62, .52, .34) + .015 * math.sin(x * 5)
    vrstva(g, okraj(lambda x: pl(x) + .055 + .014 * abs(math.sin(x * 13)), 80), -.172, "#F2FFF6", .60, lem=.6)
    vrstva(g, okraj(pl, 60), -.184, "#FBE7B6", .40, pasy=2, krok=.10, do="#C98A4A")
    X, Z, y = -1.02, -2.27, -.206                               # maneaba: obří střecha z pandánu na korálových kvádrech
    deska_(g, X, y, Z, .92, .24, P_("#FFB84A", 1.0)), deska_(g, X, y - .002, Z, .96, .030, P_("#F1E6D0", .5), .03)
    for i in range(6):
        deska_(g, X - .42 + .168 * i, y - .006, Z + .03, .040, .19, P_("#F4EAD8", .5), .02)
    for i in range(3):
        panacek(g, X - .27 + .25 * i, y - .003, Z + .03, 1.0, ("#D8432F", "#1FA79A", "#F0357F")[i], ruce=i == 1, kuze="#B8764A")
    for i in range(7):                                         # došky v řadách, ustupují k hřebeni
        a, b, z0, z1 = .54 - .046 * i, .54 - .046 * (i + 1), Z + .21 + .075 * i, Z + .30 + .075 * i
        c = ("#C98F48", "#A8702E", "#D9A458")[i % 3]
        g.poly([(X - a, y - .030 + .003 * i, z0), (X + a, y - .030 + .003 * i, z0), (X + b, y - .012 + .003 * i, z1), (X - b, y - .012 + .003 * i, z1)], P_(c, .36))
        n = 19 - i
        for j in range(n):
            xx, d = X - a + 2 * a * (j + .5) / n, a / n
            g.poly([(xx - d, y - .032 + .003 * i, z0 + .012), (xx, y - .032 + .003 * i, z0 - .024 - .010 * (j % 2)), (xx + d, y - .032 + .003 * i, z0 + .012)], P_(mich(c, "#5A3216", .22 * (j % 2)), .36))
    g.box((X, y - .012, Z + .77), (.46, .03, .040), P_("#7A4A22", .32))
    girlanda(g, (X - .50, y - .040, Z + .17), (X + .50, y - .040, Z + .17), .035, 14, ("#FF6FA8", "#FFD36A", "#7CD8FF", "#7CF0B0"), .013)
    pochoden(g, -.42, -.215, -2.72, .34), pochoden(g, .74, -.215, -2.70, .36)
    KR = P_("#F0502E", .5)                                      # krab s párty čepičkou
    x, z = .36, -2.70
    kotouc(g, x, -.222, z, .062, KR, 12, .040)
    for sg in (-1, 1):
        for j in range(3):
            g.poly([(x + sg * .045, -.221, z - .012 + .012 * j), (x + sg * (.088 + .006 * j), -.221, z + .010 * j), (x + sg * (.096 + .004 * j), -.221, z - .040 + .012 * j)], KR)
        kotouc(g, x + sg * .088, -.224, z + .052, .026, KR, 9), g.poly([(x + sg * .040, -.223, z + .020), (x + sg * .054, -.223, z + .010), (x + sg * .084, -.223, z + .044), (x + sg * .074, -.223, z + .050)], KR)
        kotouc(g, x + sg * .020, -.226, z + .050, .013, BIL_P, 8), kotouc(g, x + sg * .018, -.228, z + .050, .006, TMA_P, 6)
    g.poly([(x - .026, -.226, z + .034), (x + .026, -.226, z + .034), (x, -.226, z + .110)], P_("#2E9BFF", .8)).poly([(x - .016, -.227, z + .058), (x + .018, -.227, z + .050), (x + .012, -.227, z + .070), (x - .010, -.227, z + .076)], P_("#FFD36A", .9))
    hvezda(g, .050, .024, .006, P_("#FF8A4A", .5), T(-.12, -.215, -2.80)), hvezda(g, .040, .019, .006, P_("#F0557A", .5), T(1.10, -.215, -2.62) @ Ry(20).to_4x4())
    for i, (x, z) in enumerate(((-.62, -2.84), (.12, -2.88), (.62, -2.84), (.95, -2.80), (-.28, -2.90))):      # mušle a kokosy
        kotouc(g, x, -.216, z, .026, P_(("#FFE0E8", "#FFD9B0", "#E8F4FF")[i % 3], .6), 9)
        for a in (-40, 0, 40):
            g.poly([(x, -.218, z - .022), (x + .022 * math.sin(rad(a)) - .003, -.218, z + .020), (x + .022 * math.sin(rad(a)) + .003, -.218, z + .020)], P_("#C98A8A", .4))
    for sg in (-1, 1):                                         # ibiškové křoví v rozích, nejblíž k divákovi
        for i in range(9):
            list_(g, sg * (1.74 - .05 * (i % 3)), -.292 - .003 * i, -2.92 + .05 * (i % 4), .34 + .05 * (i % 3), 90 + sg * (6 + 11 * i), ("#1F8F68", "#17705A", "#2FA97A")[i % 3])
        for j, (dx, z) in enumerate(((.16, -2.60), (.34, -2.76), (.10, -2.80))):
            ibisek(g, sg * (1.75 - dx), -.330, z, .058, ("#FF4F7C", "#FFB02E", "#FF7A4A")[j])

    def kanoe(h):
        D1, D2, PL = P_("#D8432F", .45), P_("#8C2A1E", .4), P_("#FFF1D2", .62)
        h.poly([(-.30, 0, .050), (-.20, 0, .008), (.0, 0, -.006), (.22, 0, .010), (.33, 0, .062), (.20, 0, .040), (-.18, 0, .036)], D1).poly([(-.22, -.010, -.034), (.20, -.010, -.034), (.25, -.010, -.016), (-.26, -.010, -.020)], D2)
        for x in (-.12, .08):
            h.poly([(x, -.005, .036), (x + .012, -.005, .036), (x + .020, -.005, -.022), (x + .008, -.005, -.022)], D2)
        h.poly([(-.06, -.004, .04), (.30, -.004, .30), (.24, -.004, .40), (.10, -.004, .44), (-.02, -.004, .36), (-.07, -.004, .22)], PL)      # račí klepeto
        for i in range(4):
            u = .2 + .2 * i
            h.poly([(-.06 + .36 * u, -.006, .04 + .26 * u), (-.054 + .36 * u, -.006, .046 + .26 * u), (-.055 + .13 * u, -.006, .046 + .40 * u), (-.062 + .13 * u, -.006, .040 + .40 * u)], P_("#F09A4A", .5))
        h.cyl((-.06, -.006, .03), (.32, -.006, .315), .006, .004, D2, 4).cyl((-.06, -.006, .03), (.06, -.006, .455), .006, .004, D2, 4)
        panacek(h, -.17, -.003, .032, .9, "#FFC43A", ruce=True, kuze="#A8683E")
    ryba = lambda h: (h.poly([(-.05, 0, 0), (0, 0, .022), (.045, 0, .004), (0, 0, -.018)], P_("#D7F0FF", .7)), h.poly([(-.045, 0, 0), (-.078, 0, .024), (-.078, 0, -.022)], P_("#7CB8E8", .6)), h.poly([(0, -.002, .012), (-.055, -.002, .062), (.012, -.002, .018)], P_("#A8DCFF", .8)))

    def skok(t):
        u = (t * .62 + .3) % 1.
        return None if u > .42 else T(.62 + .9 * (u - .2), -.150, -2.02 + .30 * math.sin(math.pi * u / .42)) @ Ry(-62 + 300 * u).to_4x4()
    return [odlesk("kir_m", .06, -1.66, -2.30, .085, "#FFF6CC", -.158, 1.2, 13), zivy("kir_k", kanoe, lambda t: T(.22 + .10 * math.sin(t * .5), -.150, -1.94 + .010 * math.sin(t * 1.9)) @ Ry(2.2 * math.sin(t * 1.4)).to_4x4()), zivy("kir_r", ryba, skok),
            zivy("kir_p1", lambda h: ptak(h, 1.), lambda t: T(-.62 + .08 * math.sin(t * .6), -.060, -1.12 + .03 * math.sin(t * .9)) @ Ry(6 * math.sin(t * .8)).to_4x4()), zivy("kir_p2", lambda h: ptak(h, .7), lambda t: T(.62 + .07 * math.sin(t * .5 + 1), -.060, -1.18 + .03 * math.sin(t * .8 + 2)) @ Ry(-8 + 6 * math.sin(t * .7)).to_4x4()),
            palma("kir_a", -1.52, -.235, -2.34, 1.26, .30, 0), palma("kir_b", 1.52, -.230, -2.42, 1.20, -.26, 1), palma("kir_c", 1.70, -.215, -2.36, .92, .05, 2), palma("kir_d", -1.72, -.215, -2.36, .86, -.04, 3), plamen("kir_f1", -.42, -.222, -2.37), plamen("kir_f2", .74, -.222, -2.33)]


# ============================================================================ SAMOA: západ slunce, sopečný ostrov s vodopádem, fale
def z_samoa(g):
    for i, (r_, c) in enumerate(((.66, "#D8607C"), (.55, "#E8786E"), (.44, "#F59A66"), (.34, "#FFBE6A"), (.25, "#FFE59A"))):
        kotouc(g, .02, -.026 - .003 * i, -1.60, r_, P_(c, .72 + .10 * i), 34)
    for x, z, w_, h, c in ((-.95, -1.12, .95, .050, "#7A3694"), (.78, -1.20, .90, .046, "#A2449A"), (-.30, -1.34, .80, .040, "#D8638A"), (1.32, -1.36, .70, .040, "#D8638A"), (.42, -1.46, .60, .034, "#FFB08A"), (-1.30, -1.46, .60, .034, "#E8788A"), (1.05, -1.02, .5, .03, "#6B2F8A")):
        pruh(g, x, z, w_, h, c, -.044)
    vrstva(g, okraj(lambda x: -1.74 + hrb_(x, 1.30, .32, .20) + hrb_(x, .82, .22, .10)), -.050, "#6A3F92", dol=-1.95, pasy=1)      # vzdálený ostrov
    S_ = lambda x: -1.80 + hrb_(x, -.90, .25, .70) + hrb_(x, -.46, .22, .36) + hrb_(x, -1.36, .30, .34) + .022 * math.sin(x * 14) * (x < -.1)
    vrstva(g, okraj(lambda x: S_(x + .10) + .09, 70), -.052, "#4A3A8A", dol=-2.2)
    vrstva(g, okraj(S_, 80), -.060, "#23796A", dol=-2.4, pasy=4, krok=.12, do="#0C2C48")
    kere(g, -1.75, -.12, -1.78, .058, "#2A9068", -.082, 24, 4)
    vo = lambda u, k_: V((-.668 + .016 * u + k_ * (.016 + .060 * u ** 1.4), -.0820, -1.43 - .44 * u))      # vodopád: rozšiřuje se k tůni, v proudu bílé pramínky
    for i in range(8):
        a, b = i / 8, (i + 1) / 8
        g.poly([vo(a, -1.35), vo(b, -1.35 - .15 * (i % 2)), vo(b, 1.35 + .15 * (i % 2)), vo(a, 1.35)], P_("#123F4C", .30)).poly([p_ - V((0, .0010, 0)) for p_ in (vo(a, -1), vo(b, -1), vo(b, 1), vo(a, 1))], P_(("#6CC4E0", "#84D2EA")[i % 2], .60))
        for k_ in (-.62, .05, .66):
            g.poly([p_ - V((0, .0018, 0)) for p_ in (vo(a, k_ - .11), vo(b, k_ - .15), vo(b, k_ + .13), vo(a, k_ + .10))], P_("#E8FAFF", .80))
    for i in range(6):
        kotouc(g, -.725 + .028 * i, -.108, -1.87 - .012 * (i % 2), .032, P_("#E4F8FF", .8), 9)
    voda(g, -1.74, -2.28, "#C9608E", "#1F96AC", -.086, 8, lem=.30)
    pl = lambda x: -2.50 + .10 * math.sin(x * 1.5) + hrb_(x, 1.2, .8, .26) + hrb_(x, -1.7, .4, .18)
    vrstva(g, okraj(lambda x: pl(x) + .05 + .014 * abs(math.sin(x * 12)), 80), -.168, "#FFF2EC", .60, lem=.6)
    vrstva(g, okraj(pl, 60), -.180, "#F8D9A8", .38, pasy=2, krok=.11, do="#B8704A")
    X, y, Z = 1.02, -.215, -2.34                                # fale: ovál z koralového kamene, sloupy, střecha z listí ve vrstvách
    for i in range(12):
        g.ball((X - .60 + .109 * i, y + .01, Z - .02), (.062, .03, .036), P_(("#8A7F92", "#6E6480")[i % 2], .32), 1)
    deska_(g, X, y + .006, Z + .02, 1.14, .34, P_("#FFA94A", .95))
    for i in range(3):                                         # závěsné rohože a lidé
        deska_(g, X - .40 + .40 * i, y + .003, Z + .25, .24, .11, P_("#D9A458", .5))
        panacek(g, X - .30 + .28 * i, y + .001, Z + .02, 1.15, ("#F0357F", "#2E9BFF", "#FFC43A")[i], ruce=i != 1, kuze="#B07044")
    for i in range(8):
        xx = X - .54 + .154 * i
        g.cyl((xx, y - .012, Z), (xx, y - .012, Z + .37), .017, .017, P_("#8A5230", .32), 6)
        for h in (.10, .22, .32):
            deska_(g, xx, y - .032, Z + h, .038, .012, P_("#E0B070", .4))
    for i in range(8):
        a, b = .70 * math.cos(math.asin(min(1, i / 9.5))), .70 * math.cos(math.asin(min(1, (i + 1) / 9.5)))
        z0, c = Z + .35 + .066 * i, ("#D9A048", "#B97F33", "#C98F40")[i % 3]
        g.poly([(X - a, y - .050 + .004 * i, z0), (X + a, y - .050 + .004 * i, z0), (X + b, y - .030 + .004 * i, z0 + .080), (X - b, y - .030 + .004 * i, z0 + .080)], P_(c, .36))
        n = 25 - 2 * i
        for j in range(n):
            xx, d = X - a + 2 * a * (j + .5) / n, a / n
            g.poly([(xx - d, y - .052 + .004 * i, z0 + .012), (xx, y - .052 + .004 * i, z0 - .022 - .010 * (j % 2)), (xx + d, y - .052 + .004 * i, z0 + .012)], P_(mich(c, "#5A3216", .24 * (j % 2)), .36))
    g.box((X, y - .02, Z + .885), (.34, .03, .035), P_("#7A4A22", .3))
    girlanda(g, (-1.10, -.245, -1.58), (X - .62, -.245, -1.96), .13, 15, ("#FF6FA8", "#FFD36A", "#7CD8FF", "#7CF0B0", "#FF9A5C"), .019)
    girlanda(g, (X - .66, y - .060, Z + .33), (X + .66, y - .060, Z + .33), .040, 17, ("#FFD36A", "#FF6FA8", "#7CF0B0"), .013)
    pochoden(g, .28, -.225, -2.70, .36), pochoden(g, -.66, -.225, -2.72, .38)
    g.poly([(-1.42, -.236, -2.62), (-1.28, -.236, -2.70), (-.92, -.236, -2.72), (-.72, -.236, -2.64), (-.95, -.236, -2.655), (-1.25, -.236, -2.645)], P_("#A83E2A", .4)).poly([(-1.30, -.240, -2.75), (-.86, -.240, -2.76), (-.82, -.240, -2.745), (-1.34, -.240, -2.735)], P_("#7A2C20", .35))      # vaka na písku
    for x in (-1.18, -.98):
        g.poly([(x, -.238, -2.65), (x + .012, -.238, -2.65), (x + .020, -.238, -2.75), (x + .008, -.238, -2.75)], P_("#7A2C20", .35))
    for sg in (-1, 1):
        for i in range(10):
            list_(g, sg * (1.75 - .05 * (i % 3)), -.296 - .003 * i, -2.94 + .06 * (i % 4), .36 + .06 * (i % 3), 90 + sg * (4 + 10 * i), ("#1C7F66", "#125A54", "#2A9A74")[i % 3], .17)
        for j, (dx, z) in enumerate(((.14, -2.56), (.36, -2.72), (.12, -2.78), (.50, -2.86))):      # frangipani
            for i in range(5):
                a = 1.257 * i
                kotouc(g, sg * (1.75 - dx) + .036 * math.cos(a), -.336, z + .036 * math.sin(a), .029, BIL_P, 8)
            kotouc(g, sg * (1.75 - dx), -.340, z, .024, P_("#FFC43A", .9), 8)
    return [odlesk("sam_s", .02, -1.77, -2.32, .13, "#FFE08A", -.166, 1.2, 14), zivy("sam_v", lambda h: [deska_(h, (.012 + .004 * i) * (-1) ** i, 0, -.045 * i, .009, .022, P_("#FFFFFF", .95)) for i in range(8)], lambda t: T(-.656, -.0850, -1.475 - .045 * ((t * 3.2) % 1))),
            palma("sam_a", -1.60, -.255, -2.60, 1.16, .14, 4, ("#2E9A70", "#1C6E5C", "#124C50")), palma("sam_b", -1.74, -.245, -2.58, .80, -.02, 5, ("#2E9A70", "#1C6E5C", "#124C50")), palma("sam_c", 1.66, -.200, -2.30, 1.14, -.10, 6, ("#2E9A70", "#1C6E5C", "#124C50")),
            plamen("sam_f1", .28, -.232, -2.33, 1.1), plamen("sam_f2", -.66, -.232, -2.33, 1.1), roj_p("sam_j", 26, "#FFB04A", 2.2, .008, lambda q, t: np.stack([np.where(q[:, 0] < .5, -.66, .28) + .10 * (q[:, 1] - .5) + .05 * np.sin(t * 3 + 9 * q[:, 2]), np.full(26, -.24), -2.26 + ((t * (.25 + .2 * q[:, 3]) + q[:, 4]) % 1) * .62], 1)),
            zivy("sam_p", lambda h: ptak(h, .8, "#3A1F5A"), lambda t: T(-.52 + .10 * math.sin(t * .5), -.060, -1.22 + .03 * math.sin(t * .9)) @ Ry(7 * math.sin(t * .8)).to_4x4())]


# ============================================================================ TOKIO: Fudži, Tokijská věž, neony, pagoda, šinkansen, sakura
def z_tokio(g):
    for i, (r_, c) in enumerate(((.62, "#6A2480"), (.52, "#8C2F86"), (.43, "#B03C88"), (.35, "#FF7A86"))):
        kotouc(g, .98, -.026 - .003 * i, -1.22, r_, P_(c, .62 + .12 * (i == 3)), 34)
    fu = lambda x: -1.13 - (0 if abs(x - .95) < .085 else .86 * (1 - math.exp(-(abs(x - .95) - .085) * 2.1)))
    vrstva(g, okraj(fu, 90, -.75, 1.75), -.050, "#6474C4", .42, dol=-2.3, pasy=4, krok=.16, do="#33246E")
    d = [(.95 + a, fu(.95 + a) - .001) for a in np.linspace(-.30, .30, 25)]
    z_ = [(x, z - (.085 if i % 4 == 0 else .030 if i % 2 else .115) * (1 - abs(x - .95) / .34)) for i, (x, z) in enumerate(d)]
    for (a, b), (c, e), (a2, b2), (c2, e2) in zip(d, d[1:], z_, z_[1:]):
        g.poly([(a2, -.072, b2), (c2, -.072, e2), (c, -.072, e), (a, -.072, b)], SNEH_P if (a + c) / 2 < 1.03 else P_("#C9D3F6", .55))
    q = random.Random(4)
    for i in range(19):                                        # vzdálené město v oparu
        x, w_, h = -1.72 + .19 * i, q.uniform(.12, .19), q.uniform(.34, .74) * (.72 if .5 < -1.72 + .19 * i < 1.5 else 1)
        deska_(g, x, -.080 - .001 * (i % 2), -2.52, w_, h, P_(("#74388E", "#813F96")[i % 2], .48), .01)
        for j in range(int(h / .055)):
            for k_ in (-.3, 0, .3):
                if q.random() < .45:
                    deska_(g, x + k_ * w_, -.083, -2.50 + .055 * j, .016, .020, P_(q.choice(("#FFB6D0", "#FFD9A0", "#C9A8FF")), .9))
        if i % 4 == 1:
            deska_(g, x, -.080, -2.52 + h, .006, .10, P_("#74388E", .48)), kotouc(g, x, -.084, -2.42 + h, .010, P_("#FF4A5A", 2.2), 7)
    for i, (x, w_, h) in enumerate(((-1.62, .26, .86), (-.70, .24, .80), (-.44, .22, 1.02), (-.18, .24, .70), (.08, .22, .90), (.34, .26, .62), (.62, .24, .78), (.92, .26, .56), (1.62, .24, .66))):      # střední řada
        c = ("#3A2468", "#45307C", "#2F2058")[i % 3]
        deska_(g, x, -.112, -2.66, w_, h, P_(c, .42), .03).poly([(x + w_ * .32, -.113, -2.66), (x + w_ / 2, -.113, -2.66), (x + w_ / 2, -.113, -2.66 + h), (x + w_ * .32, -.113, -2.66 + h)], P_(mich(c, "#0E0A2A", .4), .4))
        for j in range(int(h / .075) - 1):
            for k_ in range(4):
                if q.random() < .72:
                    deska_(g, x - w_ * .34 + w_ * .20 * k_, -.115, -2.62 + .075 * j, .026, .038, P_(q.choice(("#FFD36A", "#FF6FB0", "#6FD0FF", "#FFEFC0", "#B48CFF")), 1.1))
        deska_(g, x - w_ * .2, -.110, -2.66 + h, .07, .05, P_("#2A1C50", .35), .02), deska_(g, x + w_ * .22, -.110, -2.66 + h, .05, .035, P_("#5A4490", .35), .02)
    NEO = ("#FF3FA0", "#38D8FF", "#FFC43A", "#22E6C0", "#FF7A2A")
    for i, (x, z, h) in enumerate(((-.70, -2.18, .30), (-.02, -2.06, .34), (.60, -2.22, .30), (1.60, -2.34, .26))):      # svislé neonové poutače
        deska_(g, x, -.150, z, .10, h, P_("#160E30", .2), .03)
        c = NEO[i]
        for a, b, u, v in ((-.045, 0, .006, h), (.039, 0, .006, h)):
            g.poly([(x + a, -.153, z + b), (x + a + u, -.153, z + b), (x + a + u, -.153, z + b + v), (x + a, -.153, z + b + v)], P_(c, 2.0))
        for j in range(3):
            zz, c2 = z + h * (.18 + .31 * j), NEO[(i + j + 1) % 5]
            if (i + j) % 3 == 0:                               # miska rámenu s párou
                g.poly([(x - .028, -.154, zz + .008), (x - .018, -.154, zz - .022), (x + .018, -.154, zz - .022), (x + .028, -.154, zz + .008)], P_(c2, 1.8))
                for dx in (-.012, .006):
                    deska_(g, x + dx, -.154, zz + .014, .005, .022, P_("#FFFFFF", 1.5))
            elif (i + j) % 3 == 1:                             # rybka
                kotouc(g, x + .004, -.154, zz, .022, P_(c2, 1.8), 10, .013), g.poly([(x - .016, -.154, zz), (x - .034, -.154, zz + .016), (x - .034, -.154, zz - .016)], P_(c2, 1.8))
            else:
                hvezda(g, .030, .013, .002, P_(c2, 1.8), T(x, -.156, zz))
    C1, C2 = P_("#F4532E", .66), P_("#FFF4E8", .72)               # Tokijská věž: příhrady, dvě plošiny, žárovky po nohách
    X0, Z0, H, yy = -1.16, -2.72, 2.02, -.165
    s_ = lambda u: .36 * (1 - u) ** 1.95 + .017
    deska_(g, X0, yy + .02, Z0, .40, .13, P_("#E8D8C8", .5), .03)
    for i in range(5):
        okno(g, X0 - .15 + .075 * i, yy + .018, Z0 + .065, .045, .05, OKZ2)
    n = 13
    for i in range(n):
        a, b = i / n, (i + 1) / n
        m = C2 if i in (4, 7, 9, 12) else C1
        za, zb = Z0 + H * a, Z0 + H * b
        for sg in (-1, 1):
            g.cyl((X0 + sg * s_(a), yy, za), (X0 + sg * s_(b), yy, zb), .017 * (1 - .5 * a), .017 * (1 - .5 * b), m, 5)
            if i < 11:
                g.cyl((X0 + sg * s_(a), yy, za), (X0 - sg * s_(b), yy, zb), .007, .007, m, 4)
            if i < 9:
                kotouc(g, X0 + sg * s_(a), yy - .022, za, .010, P_("#FFE9A0", 2.6), 7)
            if i < 5:
                g.cyl((X0 + sg * s_(a) * .45, yy, za), (X0 + sg * s_(b) * .45, yy, zb), .006, .006, m, 4)
        g.box((X0, yy, za), (2 * s_(a) + .02, .03, .014), m)
    for u, w_, h in ((.40, .27, .075), (.71, .11, .055)):
        deska_(g, X0, yy - .030, Z0 + H * u, w_, h, C2, .06)
        for j in range(5):
            deska_(g, X0 - w_ * .38 + w_ * .19 * j, yy - .033, Z0 + H * u + h * .28, w_ * .12, h * .44, OKZ)
        deska_(g, X0, yy - .032, Z0 + H * u - .012, w_ + .03, .012, C1, .06)
    g.cyl((X0, yy, Z0 + H), (X0, yy, Z0 + H + .15), .009, .003, C1, 5), kotouc(g, X0, yy - .01, Z0 + H + .155, .014, P_("#FF5A4A", 2.8), 8)
    X0, Z0, yy = 1.30, -2.80, -.215                              # pagoda o pěti patrech
    R1, R2, G1 = P_("#C8342E", .46), P_("#22405E", .40), P_("#F2B63C", .6)
    deska_(g, X0, yy, Z0, .50, .06, P_("#8A8098", .4), .04)
    for i in range(5):
        z0, w_ = Z0 + .06 + .195 * i, .34 - .042 * i
        deska_(g, X0, yy, z0, w_, .135, R1, .04)
        for j in range(3):
            okno(g, X0 + w_ * .30 * (j - 1), yy, z0 + .062, w_ * .17, .070, OKZ, G1)
        deska_(g, X0, yy - .006, z0, w_ + .05, .012, G1, .04)
        a, zz = w_ * .5 + .115 - .010 * i, z0 + .130
        g.poly([(X0 - a, yy - .034, zz + .032), (X0 - a * .72, yy - .034, zz + .004), (X0, yy - .034, zz - .004), (X0 + a * .72, yy - .034, zz + .004), (X0 + a, yy - .034, zz + .032), (X0 + w_ * .42, yy - .012, zz + .078), (X0 - w_ * .42, yy - .012, zz + .078)], R2)
        g.poly([(X0 - a, yy - .036, zz + .032), (X0 - a * .72, yy - .036, zz + .004), (X0, yy - .036, zz - .004), (X0 + a * .72, yy - .036, zz + .004), (X0 + a, yy - .036, zz + .032), (X0 + a * .72, yy - .036, zz + .015), (X0, yy - .036, zz + .006), (X0 - a * .72, yy - .036, zz + .015)], G1)
        for sg in (-1, 1):
            kotouc(g, X0 + sg * a * .97, yy - .037, zz + .012, .011, P_("#FFB04A", 2.), 7)
    g.cyl((X0, yy, Z0 + 1.06), (X0, yy, Z0 + 1.30), .012, .003, G1, 5)
    for i in range(5):
        kotouc(g, X0, yy - .014, Z0 + 1.10 + .034 * i, .026 - .003 * i, G1, 10, .007)
    kere(g, .96, 1.75, -2.86, .070, "#E86FA0", -.236, 9, 2, .45, 5)
    T1 = P_("#E8402E", .52)                                     # torii
    for sg in (-1, 1):
        g.cyl((.66 + sg * .15, -.236, -2.93), (.66 + sg * .135, -.236, -2.50), .020, .017, T1, 7), deska_(g, .66 + sg * .15, -.258, -2.93, .056, .04, TMA_P)
    deska_(g, .66, -.244, -2.585, .36, .030, T1, .02), g.poly([(.66 - .25, -.248, -2.475), (.66 - .12, -.248, -2.500), (.66 + .12, -.248, -2.500), (.66 + .25, -.248, -2.475), (.66 + .255, -.248, -2.440), (.66 + .12, -.248, -2.462), (.66 - .12, -.248, -2.462), (.66 - .255, -.248, -2.440)], T1).poly([(.66 - .26, -.252, -2.440), (.66 - .12, -.252, -2.464), (.66 + .12, -.252, -2.464), (.66 + .26, -.252, -2.440), (.66 + .262, -.252, -2.424), (.66 + .12, -.252, -2.448), (.66 - .12, -.252, -2.448), (.66 - .262, -.252, -2.424)], TMA_P), deska_(g, .66, -.250, -2.560, .05, .07, G1)
    VI = P_("#8C86A8", .36)                                     # viadukt
    g.box((0, -.176, -2.565), (3.5, .05, .040), VI).box((0, -.204, -2.540), (3.5, .006, .030), P_("#B4AECC", .4))
    for i in range(9):
        deska_(g, -1.6 + .4 * i, -.190, -2.95, .060, .38, VI, .03)
    vrstva(g, okraj(lambda x: -2.80 + .012 * math.sin(x * 5)), -.212, "#33205E", .36, lem=.45)      # ulička se stánky, automaty a lidmi
    for i, (x, c) in enumerate(((-1.42, "#E0352E"), (-.98, "#2E6BE8"), (-.50, "#E0352E"), (-.02, "#1FA79A"))):
        z = -2.88
        deska_(g, x, -.226, z, .30, .23, P_("#5A3426", .34), .01), deska_(g, x, -.229, z + .075, .26, .125, P_("#FFC25A", 1.4))
        g.poly([(x - .19, -.240, z + .225), (x + .19, -.240, z + .225), (x + .14, -.230, z + .300), (x - .14, -.230, z + .300)], P_(mich(c, "#1A0E2E", .35), .42))
        for j in range(5):                                     # závěsy noren
            deska_(g, x - .110 + .055 * j, -.236, z + .165, .048, .062, P_((c, "#FFF1DC")[j % 2], .60))
        for sg in (-1, 1):
            g.ball((x + sg * .165, -.246, z + .185), (.026, .016, .032), P_("#FF5A3A", 1.5), 1)
        panacek(g, x - .05, -.231, z + .070, .80, ("#FFF1DC", "#2E3C94", "#FFF1DC", "#FFC43A")[i], "#241A2E"), panacek(g, x + .09, -.234, z - .005, .95, ("#22C6A0", "#F0357F", "#FFC43A", "#8A55E8")[i], "#241A2E", i % 2 == 0)
    for x, c in ((-1.20, "#38B8FF"), (-.745, "#FF5A8A"), (.26, "#38B8FF")):      # nápojové automaty
        deska_(g, x, -.232, -2.885, .090, .190, P_(c, .75), .01), deska_(g, x, -.235, -2.800, .070, .080, P_("#F4FBFF", 1.6)), deska_(g, x, -.235, -2.865, .070, .028, P_("#1B1440", .2))
        for j in range(6):
            deska_(g, x - .022 + .022 * (j % 3), -.236, -2.792 + .036 * (j // 3), .010, .022, P_(("#FF5A4A", "#FFC43A", "#22C6A0")[(j * 2) % 3], .9))
    for x in (.42, .92):                                       # sakury u chodníku
        g.cyl((x, -.230, -2.90), (x + .01, -.230, -2.70), .012, .008, P_("#4A2A2E", .25), 5)
        kere(g, x - .11, x + .13, -2.665, .050, "#FF9CC4", -.236, 4, 2, .55, 7)
    g.poly([(-1.75, -.300, -.86), (-1.75, -.300, -.76), (-1.34, -.300, -.96), (-1.02, -.300, -1.02), (-1.02, -.300, -1.035), (-1.36, -.300, -.995)], P_("#4A2A2E", .2)).poly([(-1.40, -.301, -.96), (-1.18, -.301, -.80), (-1.17, -.301, -.815), (-1.36, -.301, -.985)], P_("#4A2A2E", .2)).poly([(-1.60, -.301, -.86), (-1.52, -.301, -1.16), (-1.505, -.301, -1.16), (-1.55, -.301, -.87)], P_("#4A2A2E", .2))
    for i in range(46):                                        # rozkvetlá větev
        u = q.random()
        bx, bz = ((-1.75 + .75 * u, -.82 - .20 * u) if i % 3 == 0 else (-1.40 + .24 * u, -.96 + .16 * u) if i % 3 == 1 else (-1.58 + .07 * u, -.90 - .27 * u))
        x, z, r_, c = bx + q.uniform(-.07, .07), bz + q.uniform(-.06, .06), q.uniform(.017, .030), q.choice(("#FFB7D2", "#FFD6E6", "#FF8FBC"))
        for j in range(5):
            kotouc(g, x + r_ * .8 * math.cos(1.257 * j + i), -.312 - .001 * (i % 5), z + r_ * .8 * math.sin(1.257 * j + i), r_ * .62, P_(c, .62), 7)
        kotouc(g, x, -.320, z, r_ * .32, P_("#FF4F86", .8), 6)
    for i, x in enumerate((1.12, 1.36, 1.60)):                 # lampiony
        z = -.98 - .05 * math.sin(math.pi * i / 2)
        deska_(g, x, -.290, z + .07, .004, .30, TMA_P), g.ball((x, -.29, z), (.062, .040, .070), P_(("#F0402E", "#FF8A3A", "#F0402E")[i], 1.0), 2)
        for h in (-.066, .054):
            deska_(g, x, -.332, z + h, .056, .014, G1)
        for h in (-.030, 0, .030):
            deska_(g, x, -.3305, z + h, .100, .003, P_("#8A1E22", .5))
        deska_(g, x, -.300, z - .125, .012, .055, G1)

    def vuz(cislo):
        def st(h):
            B, P1_ = P_("#F7FAFF", .72), P_("#2E6BE8", .8)
            if cislo == 0:
                h.poly([(-.20, 0, 0), (.10, 0, 0), (.27, 0, .020), (.25, 0, .036), (.12, 0, .088), (.06, 0, .100), (-.20, 0, .100)], B).poly([(.10, -.002, .060), (.17, -.002, .060), (.125, -.002, .084), (.09, -.002, .088)], P_("#1B2A4E", .4)).poly([(-.20, -.002, .018), (.20, -.002, .018), (.17, -.002, .032), (-.20, -.002, .032)], P1_)
            else:
                deska_(h, 0, 0, 0, .405, .100, B), deska_(h, 0, -.002, .018, .405, .014, P1_)
            for i in range(6 if cislo else 4):
                deska_(h, -.165 + .060 * i, -.002, .052, .040, .026, OKZ2)
        return st

    def jede(i):
        def f(t):
            x = ((t + .55) * 1.55) % 5.4 - 1.9 - .415 * i
            return T(x, -.208, -2.545) if -1.52 < x < 1.45 else None
        return f

    def kocka(h):                                              # maneki-neko na střeše
        Z_, B = P_("#FFC43A", .9), P_("#FFF6E2", .8)
        kotouc(h, 0, 0, .075, .070, Z_, 14, .078), kotouc(h, 0, -.002, .062, .042, B, 12, .048), kotouc(h, 0, -.004, .172, .062, Z_, 14, .054)
        for sg in (-1, 1):
            h.poly([(sg * .056, -.003, .196), (sg * .046, -.003, .250), (sg * .012, -.003, .222)], Z_).poly([(sg * .048, -.005, .200), (sg * .043, -.005, .232), (sg * .022, -.005, .218)], P_("#FF6F86", .8))
            h.poly([(sg * .040, -.006, .176), (sg * .026, -.006, .188), (sg * .012, -.006, .176), (sg * .026, -.006, .181)], TMA_P)
        deska_(h, 0, -.006, .112, .078, .012, P_("#E8302E", .8)), kotouc(h, 0, -.008, .110, .012, P_("#FFF0A0", 1.4), 8), kotouc(h, 0, -.007, .162, .007, P_("#FF6F86", .9), 6)
    return [zivy("tok_t" + str(i), vuz(i), jede(i)) for i in range(4)] + [zivy("tok_k", kocka, lambda t: T(.34, -.118, -2.04)), zivy("tok_p", lambda h: (h.poly([(-.016, 0, 0), (.016, 0, 0), (.018, 0, .080), (-.018, 0, .080)], P_("#FFC43A", .9)), kotouc(h, 0, -.001, .086, .024, P_("#FFC43A", .9), 10), kotouc(h, 0, -.003, .086, .011, P_("#FF6F86", .8), 7)), lambda t: T(.395, -.124, -1.94) @ Ry(8 + 26 * math.sin(t * 5.2)).to_4x4()),
            roj_p("tok_l", 40, "#FFC2DA", .9, .013, lambda q, t: np.stack([-1.7 + (3.4 * q[:, 0] + .14 * t + .06 * np.sin(t * 1.4 + 9 * q[:, 1])) % 3.4, -.20 - .12 * q[:, 2], -.95 - (q[:, 3] * 1.9 + t * (.10 + .10 * q[:, 4])) % 1.9], 1), True), zivy("tok_m", lambda h: mrak(h, 0, 0, .42, "#C06AA8", 0, "#FFD0E0"), lambda t: T(.62 + .10 * math.sin(t * .25), -.076, -1.56))]


# ============================================================================ DUBAJ: Burdž Chalífa, hotel-plachta, karavana, balon
def velbloud(h, c="#B9793F", deka="#D8432F"):
    """Velbloud z boku: hrb, prohnutý krk, čabraka se střapci (hlava k +X)."""
    B, T_ = P_(c, .40), P_(mich(c, "#3A1C1A", .35), .36)
    for x, m in ((-.070, T_), (.050, T_), (-.098, B), (.078, B)):
        h.poly([(x - .012, -.001 * (m is B), .100), (x + .014, -.001 * (m is B), .100), (x + .008, -.001 * (m is B), .050), (x + .009, -.001 * (m is B), .004), (x + .016, -.001 * (m is B), 0), (x - .008, -.001 * (m is B), 0), (x - .006, -.001 * (m is B), .050)], m)
    h.poly([(-.118, -.004, .128), (-.100, -.004, .098), (.0, -.004, .086), (.090, -.004, .100), (.126, -.004, .120), (.160, -.004, .140), (.178, -.004, .200), (.170, -.004, .214), (.150, -.004, .206), (.140, -.004, .166), (.104, -.004, .160), (.060, -.004, .176), (.020, -.004, .226), (-.012, -.004, .232), (-.050, -.004, .186), (-.100, -.004, .164)], B)
    h.poly([(.146, -.006, .200), (.154, -.006, .222), (.180, -.006, .226), (.216, -.006, .206), (.214, -.006, .192), (.180, -.006, .190)], B).poly([(.152, -.007, .218), (.150, -.007, .236), (.162, -.007, .224)], T_).poly([(-.116, -.003, .150), (-.136, -.003, .090), (-.130, -.003, .088), (-.108, -.003, .130)], T_)
    kotouc(h, .184, -.008, .212, .004, TMA_P, 6)
    h.poly([(-.062, -.008, .124), (.064, -.008, .124), (.050, -.008, .184), (.018, -.008, .230), (-.012, -.008, .236), (-.050, -.008, .188)], P_(deka, .55))
    for z, cc in ((.136, "#FFC43A"), (.158, "#22C6A0"), (.178, "#FFC43A")):
        h.poly([(-.056, -.010, z), (.058, -.010, z), (.056, -.010, z + .008), (-.054, -.010, z + .008)], P_(cc, .65))
    for i in range(7):
        h.poly([(-.058 + .019 * i, -.009, .126), (-.050 + .019 * i, -.009, .126), (-.054 + .019 * i, -.009, .102)], P_("#FFC43A", .65))


def z_dubaj(g):
    kotouc(g, -.62, -.026, -1.06, .15, P_("#4A4A9A", .62), 26), kotouc(g, -.62, -.028, -1.06, .105, P_("#FFEFC0", 1.1), 24), kotouc(g, -.585, -.030, -1.045, .092, P_("#4A4A9A", .62), 24), hvezda(g, .034, .013, .004, P_("#FFEFC0", 1.4), T(-.545, -.036, -1.05))
    for x, z, w_, h, c in ((.35, -1.30, .8, .040, "#B86A90"), (-1.2, -1.36, .7, .036, "#C87888"), (.95, -1.46, .7, .034, "#F09A74"), (-.45, -1.50, .8, .034, "#FFB878")):
        pruh(g, x, z, w_, h, c)
    q = random.Random(6)
    VZ, OK_ = ("#8A6A9E", "#7A5C96", "#A07A9A"), P_("#FFE6A8", 1.2)      # mrakodrapy v písečném oparu
    for i in range(22):
        x, w_, h = -1.70 + .160 * i, q.uniform(.075, .125), q.uniform(.26, .66) * (.62 if abs(x_ := -1.70 + .160 * i) > 1.0 else 1.)
        m, z0 = P_(VZ[i % 3], .52), -2.06
        deska_(g, x, -.052 - .001 * (i % 2), z0, w_, h, m, .01)
        ty = i % 5
        if ty == 0:
            g.poly([(x - w_ / 2, -.052, z0 + h), (x + w_ / 2, -.052, z0 + h), (x + w_ / 2, -.052, z0 + h + .10)], m)
        elif ty == 1:
            g.poly([(x - w_ / 2, -.052, z0 + h), (x + w_ / 2, -.052, z0 + h), (x, -.052, z0 + h + .13)], m)
        elif ty == 2:
            deska_(g, x, -.052, z0 + h, w_ * .5, .06, m), deska_(g, x, -.052, z0 + h + .06, .008, .12, m)
        elif ty == 3:
            kotouc(g, x, -.052, z0 + h, w_ / 2, m, 12)
        for j in range(int(h / .045)):
            if q.random() < .7:
                deska_(g, x + q.choice((-.25, 0, .25)) * w_, -.055, z0 + .02 + .045 * j, .012, .018, OK_)
    for sg in (-1, 1):                                         # Dubajský rám
        deska_(g, .30 + sg * .115, -.066, -2.06, .030, .50, P_("#F2C04A", .7), .02)
    deska_(g, .30, -.066, -1.59, .26, .032, P_("#F2C04A", .7), .02)
    voda(g, -2.02, -2.16, "#C0708C", "#5A5CA8", -.072, 4, lem=.35)
    B1, B2, B3 = P_("#C6DCF6", .62), P_("#8FB2E2", .55), P_("#E9F3FF", .72)      # Burdž Chalífa: stupně ubývají do spirály, svislé světelné linky
    X0, z, n = 1.12, -2.12, 24
    for i in range(n):
        u = i / n
        h = .070 - .0012 * i
        for j, (dx, kk) in enumerate(((-.62, .72), (.62, .72), (0., 1.))):
            st_ = max(0., 1 - max(0., (i - (3 * j + 1)) // 3 * 3) / 26.)
            r_ = .165 * (1 - u) ** .95 * (.70 + .30 * st_) + .008
            xx, yy = X0 + dx * r_ * 1.05, -.112 - .020 * (j == 2)
            g.cyl((xx, yy, z), (xx, yy, z + h), r_ * .56 * kk, r_ * .54 * kk, (B1, B2, B1, B3)[(i + j) % 4], 8)
        if i % 3 == 2:
            g.cyl((X0, -.125, z + h - .008), (X0, -.125, z + h), r_ * 1.10, r_ * 1.10, B3, 10)
        z += h
    g.cyl((X0, -.120, z), (X0, -.120, z + .28), .010, .002, B3, 5), kotouc(g, X0, -.130, z + .28, .012, P_("#FF5A4A", 2.6), 7)
    X0, Z0, yy = -1.44, -2.10, -.110                             # Burdž al-Arab: bílý oblouk, modré pásy plátna, stožár a heliport
    BI, MO = P_("#FFFDF4", .75), P_("#3E9AD8", .60)
    s_ = lambda u: .42 * math.cos(u * math.pi / 2) ** .72
    for i in range(16):
        a, b = i / 16, (i + 1) / 16
        g.poly([(X0, yy, Z0 + .98 * a), (X0 + s_(a), yy, Z0 + .98 * a), (X0 + s_(b), yy, Z0 + .98 * b), (X0, yy, Z0 + .98 * b)], (BI, MO)[i % 2])
        g.poly([(X0 + s_(a) - .012, yy - .006, Z0 + .98 * a), (X0 + s_(a) + .026, yy - .006, Z0 + .98 * a), (X0 + s_(b) + .026, yy - .006, Z0 + .98 * b), (X0 + s_(b) - .012, yy - .006, Z0 + .98 * b)], BI)
    for a, b in ((.06, .30), (.36, .58), (.62, .80)):
        g.poly([(X0, yy - .004, Z0 + .98 * a), (X0, yy - .004, Z0 + .98 * a + .020), (X0 + s_(b), yy - .004, Z0 + .98 * b + .020), (X0 + s_(b), yy - .004, Z0 + .98 * b)], BI)
    deska_(g, X0 - .012, yy - .008, Z0, .034, 1.04, BI, .02), g.cyl((X0 - .012, yy, Z0 + 1.02), (X0 - .012, yy, Z0 + 1.24), .007, .002, BI, 5)
    g.poly([(X0 - .16, yy - .012, Z0 + .80), (X0 - .02, yy - .012, Z0 + .80), (X0 - .02, yy - .012, Z0 + .772), (X0 - .12, yy - .012, Z0 + .780)], BI)
    voda(g, -2.16, -2.24, "#5A6CB8", "#4A5CA8", -.128, 2)
    for i, (c, f, a, b) in enumerate((("#F2B469", 1.5, -2.20, .07), ("#E09A4C", 1.1, -2.34, .09), ("#C67A38", 1.7, -2.56, .08))):      # duny s vlnkami od větru
        vrstva(g, okraj(lambda x: a + b * math.sin(x * f + i * 2.2) + .035 * math.sin(x * f * 2.6 + i), 60), -.150 - .044 * i, c, .42, pasy=3, krok=.075, do="#7A3426", lem=.40)
    for i in range(16):                                        # stopy karavany
        kotouc(g, -1.45 + .13 * i, -.214, -2.505 + .10 * math.sin((-1.45 + .13 * i) * 1.1 + 2.2) + .012 * (i % 2), .012, P_("#A8602E", .35), 6, .006)
    X0, Z0, yy = 1.20, -2.70, -.262                              # beduínský stan s lucernami
    for i in range(6):
        a, b = -.40 + .134 * i, -.40 + .134 * (i + 1)
        zt = lambda x: Z0 + .34 - .30 * abs(x) ** 1.15
        g.poly([(X0 + a * 1.08, yy, Z0), (X0 + b * 1.08, yy, Z0), (X0 + b * .9, yy, zt(b)), (X0 + a * .9, yy, zt(a))], P_(("#C8342E", "#F6E6C8")[i % 2], .45))
    g.poly([(X0 - .09, yy - .004, Z0), (X0 + .09, yy - .004, Z0), (X0, yy - .004, Z0 + .25)], P_("#FFB04A", 1.3)), deska_(g, X0, yy - .002, Z0 + .32, .010, .13, P_("#7A4A2A", .3)), g.poly([(X0, yy - .003, Z0 + .45), (X0 + .09, yy - .003, Z0 + .425), (X0, yy - .003, Z0 + .40)], P_("#22C6A0", .7))
    girlanda(g, (X0 - .52, yy - .012, Z0 + .10), (X0, yy - .012, Z0 + .37), .05, 7, ("#FFD36A", "#FF9A5C"), .015), girlanda(g, (X0, yy - .012, Z0 + .37), (X0 + .52, yy - .012, Z0 + .10), .05, 7, ("#FFD36A", "#FF9A5C"), .015)
    panacek(g, .74, -.222, -2.500, 1.5, "#FFF6E2", "#FFF6E2", True, "#A8683E")      # vůdce karavany
    for i in range(3):                                         # provaz mezi velbloudy
        g.poly([(-.86 + .50 * i, -.221, -2.235 + .02 * i), (-.80 + .50 * i, -.221, -2.27 + .02 * i), (-.80 + .50 * i, -.221, -2.276 + .02 * i), (-.86 + .50 * i, -.221, -2.241 + .02 * i)], P_("#7A3426", .3))
    kotouc(g, .18, -.268, -2.845, .34, P_("#FFB45A", .62), 22, .050), kotouc(g, .18, -.270, -2.845, .27, P_("#C8342E", .55), 22, .038), kotouc(g, .18, -.271, -2.845, .20, P_("#F2C04A", .60), 22, .027)      # koberec a oheň
    for i, x in enumerate((-.06, .05, .31, .42)):
        panacek(g, x, -.276, -2.845, 1.25, ("#FFF6E2", "#2E7BE8", "#8A55E8", "#FFF6E2")[i], ("#FFF6E2", "#1A1430")[i % 2], i == 2, "#A8683E")
    for a in (-24, 24):
        g.box((.18, -.279, -2.838), (.13, .008, .018), P_("#5A3420", .3), ry=a)
    for x in (-.52, -.34):                                     # lucerny v písku
        g.poly([(x - .030, -.270, -2.86), (x + .030, -.270, -2.86), (x + .036, -.270, -2.80), (x, -.270, -2.74), (x - .036, -.270, -2.80)], ZLP), deska_(g, x, -.273, -2.85, .036, .045, P_("#FFD36A", 2.2))

    def balon_(h):
        for i in range(9):
            a, b = -1 + 2 * i / 9, -1 + 2 * (i + 1) / 9
            sf = lambda u: [(.120 * u * math.cos(rad(f)) ** .6, 0, .155 * math.sin(rad(f)) - (.03 if f < 0 else 0)) for f in (-62, -30, 0, 30, 60, 84)]
            A_, B_ = sf(a), sf(b)
            for (p, q_), (r_, s_) in zip(zip(A_, B_), zip(A_[1:], B_[1:])):
                h.poly([p, q_, s_, r_], P_(("#FF5A7A", "#FFD36A", "#38B8FF")[i % 3], .72))
        for sg in (-1, 1):
            h.poly([(sg * .066, .001, -.165), (sg * .070, .001, -.165), (sg * .032, .001, -.235), (sg * .028, .001, -.235)], TMA_P)
        deska_(h, 0, 0, -.275, .066, .045, P_("#A8702E", .4)), panacek(h, -.012, .001, -.245, .5, "#2E7BE8", ruce=True), kotouc(h, 0, -.002, -.196, .012, P_("#FFB04A", 2.4), 7)
    return [odlesk("dub_a", 1.12, -2.04, -2.20, .07, "#D9EAFF", -.142, 1.1, 7), odlesk("dub_b", -1.30, -2.04, -2.20, .08, "#FFFDF4", -.142, 1.1, 7), zivy("dub_b1", balon_, lambda t: T(-.10 + .05 * math.sin(t * .5), -.140, -1.40 + .025 * math.sin(t * .9))),
            *[zivy(f"dub_v{i}", lambda h, i=i: velbloud(h, ("#B9793F", "#C98A4C", "#A86A36", "#BE8246")[i], ("#D8432F", "#2E7BE8", "#8A55E8", "#D8432F")[i]), lambda t, i=i: T(-1.16 + .50 * i + .02 * math.sin(t * .6), -.222, -2.545 + .10 * math.sin((-1.16 + .50 * i) * 1.1 + 2.2) + .008 * abs(math.sin(t * 3.2 + i))) @ Ry(1.4 * math.sin(t * 3.2 + i)).to_4x4() @ zv(1.48, 1, 1.48)) for i in range(4)],
            plamen("dub_f", .18, -.286, -2.825, 1.25), palma("dub_p1", -1.66, -.262, -2.92, .84, .10, 7, ("#3F9E62", "#2B7A54", "#1C5A4A")), palma("dub_p2", 1.70, -.270, -2.92, .92, -.10, 8, ("#3F9E62", "#2B7A54", "#1C5A4A")),
            roj_p("dub_s", 30, "#FFFFFF", 3., .009, lambda q, t: np.stack([1.12 + .15 * (q[:, 0] - .5) * (1 - q[:, 1]), np.full(30, -.170), -2.10 + 1.45 * q[:, 1] - 9 * (np.sin(t * (5 + 6 * q[:, 2]) + 20 * q[:, 3]) < .3)], 1))]


# ============================================================================ LONDÝN: Big Ben a parlament, Tower Bridge s doubledeckerem, vyhlídkové kolo, budka
def z_londyn(g):
    mesic(g, -.18, -1.24, .12, "#22397C")
    for x, z, v, c in ((-.42, -1.36, .44, "#5C74B4"), (.40, -1.20, .34, "#4A62A4"), (.62, -1.52, .40, "#6C84C0"), (-1.42, -1.04, .30, "#3A5296")):
        mrak(g, x, z, v, c)
    q = random.Random(8)
    D1, OK_ = P_("#5468A8", .50), P_("#FFE2A0", 1.1)               # obrysy v mlze: Shard, okurka, svatý Pavel
    g.poly([(-.12, -.052, -2.30), (.12, -.052, -2.30), (.012, -.052, -1.50), (-.004, -.052, -1.54)], D1)
    g.poly([(.30 + .085 * a, -.052, -2.30 + .52 * b) for a, b in ((-1, 0), (1, 0), (1.12, .45), (.80, .82), (0, 1.0), (-.80, .82), (-1.12, .45))], D1)
    for i in range(6):
        g.cyl((.21, -.054, -2.26 + .075 * i), (.39, -.054, -2.20 + .075 * i), .003, .003, P_("#8CA0D8", .6), 3)
    deska_(g, -.52, -.052, -2.30, .40, .26, D1), g.ball((-.52, -.05, -2.00), (.125, .02, .125), D1, 2).cyl((-.52, -.05, -1.88), (-.52, -.05, -1.80), .030, .024, D1, 8).cyl((-.52, -.05, -1.80), (-.52, -.05, -1.70), .008, .002, ZLP, 5)
    for sg in (-1, 1):
        deska_(g, -.52 + sg * .17, -.054, -2.04, .055, .16, D1), g.cyl((-.52 + sg * .17, -.05, -1.88), (-.52 + sg * .17, -.05, -1.81), .026, .002, D1, 6)
    for i in range(14):
        x, w_, h = -1.70 + .26 * i, q.uniform(.14, .22), q.uniform(.14, .40)
        deska_(g, x, -.060, -2.32, w_, h, P_(("#435692", "#4C609E")[i % 2], .46), .01)
        for j in range(int(h / .055)):
            for k_ in (-.28, 0, .28):
                if q.random() < .5:
                    deska_(g, x + k_ * w_, -.063, -2.30 + .055 * j, .018, .024, OK_)
    CI, CI2, STR_, SV = P_("#EBC583", .50), P_("#BE9150", .42), P_("#47749A", .46), P_("#FFD98A", 1.5)      # parlament
    for x0, w_, h in ((.30, .34, .30), (.66, .40, .26)):
        deska_(g, x0, -.092, -2.46, w_, h, CI, .03)
        n = int(w_ / .052)
        for i in range(n):
            xx = x0 - w_ / 2 + w_ * (i + .5) / n
            for j in range(3):
                deska_(g, xx, -.095, -2.43 + .080 * j, .022, .050, SV if (i + j) % 6 else CI2)
            g.poly([(xx + w_ / n / 2 - .007, -.097, -2.46), (xx + w_ / n / 2 + .007, -.097, -2.46), (xx + w_ / n / 2 + .005, -.097, -2.46 + h + .03), (xx + w_ / n / 2, -.097, -2.46 + h + .085), (xx + w_ / n / 2 - .005, -.097, -2.46 + h + .03)], CI2)
        g.poly([(x0 - w_ / 2, -.090, -2.46 + h), (x0 + w_ / 2, -.090, -2.46 + h), (x0 + w_ / 2 - .03, -.090, -2.46 + h + .06), (x0 - w_ / 2 + .03, -.090, -2.46 + h + .06)], STR_)
    deska_(g, .12, -.100, -2.46, .15, .56, CI, .03)               # Viktoriina věž
    for j in range(5):
        for dx in (-.035, .035):
            deska_(g, .12 + dx, -.103, -2.42 + .10 * j, .026, .066, SV)
    for dx in (-.075, .075):
        deska_(g, .12 + dx, -.106, -2.46, .028, .60, CI2, .02), g.cyl((.12 + dx, -.096, -1.86), (.12 + dx, -.096, -1.77), .018, .001, CI2, 5)
    voda(g, -2.44, -2.62, "#3458A0", "#2C6AB0", -.112, 5, lem=.28)
    X0, z0, y = 1.16, -2.64, -.140                               # Big Ben
    deska_(g, X0, y, z0, .34, 1.14, CI, .10)
    for sg in (-1.5, -.5, .5, 1.5):
        deska_(g, X0 + sg * .088, y - .008, z0, .018, 1.12, CI2)
    for j in range(7):
        for dx in (-.088, 0, .088):
            deska_(g, X0 + dx, y - .004, z0 + .10 + .145 * j, .026, .085, SV if (j * 3 + round(dx * 12)) % 4 else CI2)
        deska_(g, X0, y - .010, z0 + .055 + .145 * j, .35, .012, CI2)
    deska_(g, X0, y - .018, z0 + 1.12, .40, .030, CI2, .12), deska_(g, X0, y - .014, z0 + 1.15, .38, .36, CI, .12), deska_(g, X0, y - .022, z0 + 1.50, .42, .030, CI2, .13)
    for r_, yy, m, n in ((.165, -.020, ZLP, 24), (.150, -.024, P_("#20305E", .3), 24), (.140, -.028, P_("#FFF9E0", 1.8), 24), (.052, -.032, P_("#FFE9B0", 1.4), 16)):
        kotouc(g, X0, y + yy, z0 + 1.33, r_, m, n)
    for i in range(12):
        a = rad(30 * i)
        g.poly([(X0 + r_ * math.sin(a + w_), y - .034, z0 + 1.33 + r_ * math.cos(a + w_)) for r_, w_ in ((.110, -.04), (.110, .04), (.134, .035), (.134, -.035))], TMA_P)
    for a, l, w_ in ((30, .080, .018), (0, .126, .012)):         # jedna hodina po půlnoci
        g.box((X0 + math.sin(rad(a)) * l / 2, y - .038, z0 + 1.33 + math.cos(rad(a)) * l / 2), (w_, .004, l), TMA_P, ry=a)
    for sx in (-1, 1):
        for sz in (-1, 1):
            kotouc(g, X0 + sx * .158, y - .020, z0 + 1.33 + sz * .145, .018, ZLP, 8)
        g.cyl((X0 + sx * .185, y + .02, z0 + 1.52), (X0 + sx * .185, y + .02, z0 + 1.66), .018, .001, ZLP, 5)
    zz = z0 + 1.53
    for w1, w2, h, m in ((.185, .110, .16, STR_), (.105, .105, .075, CI), (.130, .012, .27, STR_)):
        g.poly([(X0 - w1, y - .012, zz), (X0 + w1, y - .012, zz), (X0 + w2, y + .01, zz + h), (X0 - w2, y + .01, zz + h)], m)
        if m is CI:
            for i in range(5):
                deska_(g, X0 - .080 + .040 * i, y - .015, zz + .010, .020, .055, SV)
        elif w1 > .15:
            for i in range(3):
                g.poly([(X0 - .10 + .10 * i - .018, y - .016, zz + .030), (X0 - .10 + .10 * i + .018, y - .016, zz + .030), (X0 - .10 + .10 * i, y - .016, zz + .090)], ZLP)
        zz += h
    kotouc(g, X0, y - .02, zz + .02, .016, P_("#FFF3B0", 2.6), 8)
    TK, TK2, LA = P_("#D9C49A", .46), P_("#A8926E", .38), P_("#4AA8E8", .70)      # Tower Bridge
    y, zd = -.200, -2.56
    g.box((-.30, y + .02, zd - .016), (2.90, .05, .034), P_("#5A86B8", .42)).box((-.30, y - .008, zd + .006), (2.90, .006, .012), P_("#F6F0E0", .6))
    for x in (-.62, .02):
        deska_(g, x, y - .010, -2.95, .26, .37, TK2, .05), deska_(g, x, y - .004, zd, .17, .44, TK, .05)
        g.poly([(x - .045, y - .006, zd), (x + .045, y - .006, zd), (x + .045, y - .006, zd + .085), (x, y - .006, zd + .130), (x - .045, y - .006, zd + .085)], TMA_P)
        for j in range(3):
            for dx in (-.040, 0, .040):
                deska_(g, x + dx, y - .008, zd + .165 + .085 * j, .020, .050, SV)
            deska_(g, x, y - .009, zd + .150 + .085 * j, .18, .008, TK2)
        g.poly([(x - .080, y - .004, zd + .44), (x + .080, y - .004, zd + .44), (x + .012, y + .004, zd + .62), (x - .012, y + .004, zd + .62)], STR_).cyl((x, y, zd + .61), (x, y, zd + .69), .005, .001, ZLP, 4)
        for sg in (-1, 1):
            deska_(g, x + sg * .083, y - .014, zd, .034, .47, TK2, .03), g.cyl((x + sg * .083, y, zd + .47), (x + sg * .083, y, zd + .58), .022, .001, STR_, 6)
    for h in (.335, .375):
        deska_(g, -.30, y + .004, zd + h, .50, .016, LA, .02)
    for i in range(9):
        g.cyl((-.52 + .055 * i, y, zd + .345), (-.52 + .055 * (i + 1), y, zd + (.38 if i % 2 else .345)), .003, .003, LA, 3)
    for sg, x0, x1 in ((-1, -.71, -1.62), (1, .11, .96)):         # modrá lana s táhly
        f_ = lambda u: zd + .40 * (1 - u) ** 2.1 + .035
        for i in range(12):
            a, b = i / 12, (i + 1) / 12
            g.cyl((x0 + (x1 - x0) * a, y - .004, f_(a)), (x0 + (x1 - x0) * b, y - .004, f_(b)), .008, .008, LA, 5).cyl((x0 + (x1 - x0) * b, y - .004, f_(b)), (x0 + (x1 - x0) * b, y - .004, zd), .003, .003, LA, 3)
            if i % 2 == 0:
                kotouc(g, x0 + (x1 - x0) * a, y - .016, f_(a) + .012, .009, P_("#FFF0B0", 2.2), 7)
    voda(g, -2.70, -2.90, "#2A5CA6", "#1A3A7A", -.262, 4, amp=.024)
    KC = V((-1.20, -.150, -1.72))                               # nohy vyhlídkového kola
    for sg in (-1, 1):
        g.cyl(KC, KC + V((sg * .26, 0, -.86)), .016, .022, P_("#F4F7FF", .62), 6)
    CE, CE2 = P_("#E02A2E", .60), P_("#A81C22", .5)                # telefonní budka a lampa v popředí
    g.box((0, -.318, -2.90), (3.5, .012, .13), P_("#2C3A70", .34)).box((0, -.330, -2.832), (3.5, .030, .016), P_("#7F93C4", .45))
    for i in range(24):
        deska_(g, -1.70 + .148 * i, -.326, -2.95, .008, .115, P_("#1B2750", .25))
    for i, (x, c) in enumerate(((-1.38, "#D8432F"), (-1.24, "#22C6A0"), (-.86, "#F0357F"), (-.30, "#FFC43A"), (-.16, "#8A55E8"), (.30, "#2E9BFF"), (.88, "#D8432F"))):      # silvestrovský dav v čepičkách
        panacek(g, x, -.316, -2.860, 1.30, c, "#3A2A30", i % 2 == 0)
        g.poly([(x - .022, -.3175, -2.715), (x + .022, -.3175, -2.715), (x, -.3175, -2.655)], P_(("#FFC43A", "#FF5A8A", "#38B8FF")[i % 3], .9))
    x, z, y = 1.38, -2.93, -.345
    deska_(g, x, y, z, .27, .62, CE, .06), deska_(g, x, y - .006, z + .62, .30, .040, CE, .07), g.poly([(x - .13, y - .004, z + .66), (x + .13, y - .004, z + .66), (x + .07, y - .004, z + .715), (x - .07, y - .004, z + .715)], CE), deska_(g, x, y - .008, z + .565, .20, .040, P_("#FFF3D0", 1.4)), deska_(g, x, y - .010, z, .28, .06, CE2)
    for j in range(6):
        for i in range(3):
            deska_(g, x - .065 + .065 * i, y - .008, z + .085 + .078 * j, .052, .064, P_("#FFE9B8", 1.1))
    x = .62
    deska_(g, x, -.325, -2.95, .020, .60, TMA_P, .02), deska_(g, x, -.330, -2.52, .12, .010, TMA_P), g.poly([(x - .030, -.335, -2.35), (x + .030, -.335, -2.35), (x + .046, -.335, -2.24), (x - .046, -.335, -2.24)], P_("#FFE1A0", 2.2)), g.poly([(x - .054, -.336, -2.24), (x + .054, -.336, -2.24), (x, -.336, -2.19)], TMA_P)
    kotouc(g, x, -.322, -2.29, .115, P_("#5A5A8C", .5), 16)

    def kolo(h):
        KO, KA_ = P_("#FF7AB4", 1.2), P_("#FFF1C0", 1.6)
        n = 28
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p, r_ = V((math.cos(a), 0, math.sin(a))), V((math.cos(b), 0, math.sin(b)))
            h.cyl(p * .50, r_ * .50, .010, .010, KO, 4).cyl(p * .455, r_ * .455, .005, .005, KO, 3).cyl(p * (.50 if i % 2 else .455), r_ * (.455 if i % 2 else .50), .003, .003, KO, 3)
            if i % 2 == 0:
                h.cyl((0, 0, 0), p * .455, .0026, .0026, P_("#FFC0DC", .8), 3).ball(p * .545 + V((0, -.012, 0)), (.026, .022, .018), KA_, 1)
        h.cyl((0, .02, 0), (0, -.03, 0), .034, .034, P_("#F4F7FF", .8), 10)

    def bus(h):
        deska_(h, 0, 0, .012, .235, .120, CE, .02)
        for z_, n in ((.030, 5), (.086, 6)):
            for i in range(n):
                deska_(h, -.096 + .192 * i / 5, -.002, z_, .030, .030, P_("#FFF0C0", 1.5))
        deska_(h, 0, -.003, .068, .235, .008, P_("#FFF4DC", .8)), deska_(h, .06, -.004, .068, .06, .010, P_("#FFC43A", .8))
        for x_ in (-.070, .070):
            kotouc(h, x_, -.004, .012, .018, TMA_P, 10), kotouc(h, x_, -.006, .012, .008, P_("#C9D3F2", .5), 8)

    def jizda(t):
        x_ = ((t * .34 + .72) % 1.) * 2.5 - 1.55
        return None if any(abs(x_ - c) < .11 for c in (-.62, .02)) and False else T(x_, -.196, -2.548)
    return [zivy("lon_k", kolo, lambda t: T(*KC) @ Ry(t * 9).to_4x4()), zivy("lon_b", bus, jizda), odlesk("lon_o1", 1.16, -2.72, -2.92, .10, "#FFE9A8", -.306, 1.2, 8), odlesk("lon_o2", -1.20, -2.72, -2.92, .13, "#FF9AC8", -.306, 1.1, 8), odlesk("lon_o3", -.30, -2.72, -2.92, .15, "#8CD0FF", -.306, .9, 8)]


# ============================================================================ AZORY: sopka s kráterem, dvojjezero, mlýn, hortenzie, vorvaň
def z_azory(g):
    mesic(g, 1.18, -1.10, .11, "#1A5090")
    for x, z, v, c in ((-1.10, -1.24, .44, "#4C94C4"), (1.30, -1.38, .40, "#5CA4CC"), (-.78, -1.02, .28, "#2F74AE")):
        mrak(g, x, z, v, c)
    vrstva(g, okraj(lambda x: -1.72 + hrb_(x, -1.35, .30, .20) + hrb_(x, 1.45, .32, .16)), -.042, "#2E7A9E", dol=-2.1, pasy=1)
    S_ = lambda x: (-1.055 - .055 * math.cos(x / .24 * math.pi / 2) if abs(x) < .24 else -1.055 - .92 * (1 - math.exp(-(abs(x) - .24) * 1.45)))      # kráter ve vršku
    vrstva(g, okraj(S_, 90), -.052, "#46AE66", .42, dol=-2.30, pasy=5, krok=.115, do="#0F4A50", lem=.36)
    for i, x in enumerate((-.52, -.34, -.20, -.06, .08, .22, .38, .58)):      # žleby ve svahu
        z = S_(x) - .02
        g.poly([(x - .004, -.0755, z), (x + .006, -.0755, z), (x * 1.42 + .020, -.0755, z - .26), (x * 1.50 - .008, -.0755, z - .38), (x * 1.38 - .010, -.0755, z - .22)], P_("#2A8456", .38))
    kotouc(g, 0, -.0765, -1.105, .19, P_("#8A3A3E", .45), 18, .030), kotouc(g, 0, -.0775, -1.110, .13, P_("#FF8A3A", 1.3), 14, .016)
    kere(g, -1.0, -.30, -1.70, .040, "#2F9A5E", -.084, 12, 2), kere(g, .34, 1.10, -1.72, .040, "#2A8E5A", -.084, 12, 2)
    vrstva(g, okraj(lambda x: -1.88 + .05 * math.sin(x * 2.4 + .6) + .02 * math.sin(x * 6)), -.092, "#5CC06A", .40, dol=-2.4, pasy=1, krok=.12, do="#1A6A4A")
    for sg, x, c, c2 in ((-1, -.34, "#3AA0E8", "#8CD4FF"), (1, .06, "#3CC08A", "#A8F0C8")):      # Lagoa Azul a Lagoa Verde
        kotouc(g, x, -.106, -1.965, .215, P_("#2F8A56", .36), 20, .066), kotouc(g, x, -.108, -1.965, .190, P_(c, .62), 20, .052), kotouc(g, x - .03, -.110, -1.955, .10, P_(c2, .72), 14, .014)
    g.poly([(-.18, -.111, -1.985), (-.10, -.111, -1.985), (-.10, -.111, -1.945), (-.18, -.111, -1.945)], P_("#F1E8D8", .5))
    vrstva(g, okraj(lambda x: -2.08 + .045 * math.sin(x * 2.1 + 2) + hrb_(x, 1.40, .30, .14) + hrb_(x, -1.55, .24, .12)), -.120, "#3FA85C", .38, dol=-2.55, pasy=2, krok=.10, do="#14564A")
    zf = lambda x: -2.08 + .045 * math.sin(x * 2.1 + 2) + hrb_(x, 1.40, .30, .14) + hrb_(x, -1.55, .24, .12)
    q = random.Random(12)
    for i in range(7):                                         # pastviny a živé ploty z hortenzií
        x = -1.30 + .40 * i
        g.poly([(x - .16, -.1335, zf(x - .16) - .03), (x + .16, -.1335, zf(x + .16) - .03), (x + .20, -.1335, zf(x) - .16), (x - .20, -.1335, zf(x) - .16)], P_(("#7CD070", "#59BE68", "#94D878")[i % 3], .42))
        for j in range(10):
            u = j / 9
            kotouc(g, x + .18 + .04 * u + q.uniform(-.01, .01), -.137 - .001 * (j % 2), zf(x + .18) - .02 - .15 * u, .019, P_(q.choice(("#6C8CFF", "#8A7AF0", "#5AB0FF", "#C99AF6")), .62), 8)
        for j in range(8):
            kotouc(g, x - .16 + .046 * j, -.137 - .001 * (j % 2), zf(x) - .165, .020, P_(q.choice(("#6C8CFF", "#8A7AF0", "#5AB0FF", "#C99AF6")), .62), 8)
    for x, dz in ((-1.02, -.10), (-.62, -.09), (.18, -.11), (.98, -.10)):      # strakaté krávy
        z = zf(x) + dz
        g.poly([(x - .044, -.142, z), (x + .040, -.142, z), (x + .046, -.142, z + .044), (x - .046, -.142, z + .048)], BIL_P)
        for dx in (-.038, -.022, .020, .034):
            deska_(g, x + dx, -.141, z - .030, .008, .032, BIL_P)
        kotouc(g, x - .014, -.144, z + .028, .014, TMA_P, 8), kotouc(g, x + .024, -.144, z + .016, .011, TMA_P, 7), kotouc(g, x + .058, -.143, z + .042, .017, BIL_P, 8), kotouc(g, x + .064, -.145, z + .036, .008, P_("#FFA8B4", .6), 6)
    CB, CD = P_("#FFFDF4", .66), P_("#3A3444", .25)                # kostel: bílé zdi, čedičové lemy
    x, z, y = -.82, -2.24, -.150
    deska_(g, x, y, z, .24, .24, CB, .03), g.poly([(x - .13, y - .002, z + .24), (x + .13, y - .002, z + .24), (x, y - .002, z + .36)], CB)
    for sg in (-1, 1):
        deska_(g, x + sg * .112, y - .004, z, .016, .25, CD), g.poly([(x + sg * .135, y - .004, z + .236), (x + sg * .120, y - .004, z + .236), (x, y - .004, z + .350), (x, y - .004, z + .372)], CD)
        deska_(g, x + sg * .062, y - .004, z + .12, .030, .060, OKZ), deska_(g, x + sg * .062, y - .003, z + .112, .042, .076, CD)
    g.poly([(x - .034, y - .004, z), (x + .034, y - .004, z), (x + .034, y - .004, z + .080), (x, y - .004, z + .108), (x - .034, y - .004, z + .080)], P_("#8A3A2A", .4)), deska_(g, x + .185, y, z, .105, .40, CB, .03), g.cyl((x + .185, y + .01, z + .40), (x + .185, y + .01, z + .50), .070, .002, P_("#F2602C", .56), 8)
    for h in (.18, .39):
        deska_(g, x + .185, y - .004, z + h, .115, .012, CD)
    kotouc(g, x + .185, y - .005, z + .300, .026, P_("#FFF0B0", 1.4), 10)
    for i, (x, v) in enumerate(((-.42, 1.), (-.22, .85), (.36, 1.), (.56, .9), (.80, 1.05))):
        dum(g, x, -.150 - .002 * i, -2.26 + .01 * (i % 2), .15 * v, .11 * v, "#FFFDF4", "#F2602C", "valba", .07 * v, 2, 1, .9, False, i, .60)
    x, z, y = 1.36, -1.99, -.128                                 # rudý větrný mlýn na čedičovém podstavci
    g.poly([(x - .085, y, z), (x + .085, y, z), (x + .070, y, z + .12), (x - .070, y, z + .12)], P_("#5A5264", .32)), g.poly([(x - .062, y - .002, z + .12), (x + .062, y - .002, z + .12), (x + .044, y - .002, z + .30), (x - .044, y - .002, z + .30)], P_("#E0402E", .56)), g.poly([(x - .056, y - .003, z + .30), (x + .056, y - .003, z + .30), (x, y - .003, z + .385)], P_("#8A241C", .5)), okno(g, x, y - .004, z + .19, .026, .036, OKZ, BIL_P)
    x, z, y = -1.58, -2.10, -.128                                # maják
    for i in range(5):
        g.cyl((x, y + .01, z + .085 * i), (x, y + .01, z + .085 * (i + 1)), .050 - .004 * i, .046 - .004 * i, (CB, P_("#E0402E", .56))[i % 2], 9)
    deska_(g, x, y - .04, z + .425, .090, .012, CD), g.cyl((x, y + .01, z + .435), (x, y + .01, z + .490), .026, .026, P_("#FFF0A0", 2.4), 8).cyl((x, y + .01, z + .490), (x, y + .01, z + .535), .038, .003, P_("#E0402E", .56), 8)
    voda(g, -2.30, -2.80, "#1F7EC4", "#0E4C92", -.168, 7, lem=.34, amp=.026)
    W1, W2, W3 = P_("#4468B8", .46), P_("#DCE9F8", .60), P_("#33508E", .40)      # vorvaň s úsměvem
    c = V((.66, -.262, -2.60))
    g.ball(c, (.38, .05, .150), W1, 3).ball(c + V((-.04, -.018, -.052)), (.32, .045, .092), W2, 2).cyl(c + V((.30, 0, .02)), c + V((.52, 0, .15)), .060, .022, W1, 7)
    for i in range(7):
        g.poly([(c.x - .26 + .055 * i, c.y - .066, c.z - .050), (c.x - .254 + .055 * i, c.y - .066, c.z - .050), (c.x - .20 + .050 * i, c.y - .066, c.z - .110), (c.x - .206 + .050 * i, c.y - .066, c.z - .110)], P_("#9FB8DC", .5))
    g.poly([c + V((.49, -.02, .13)), c + V((.70, -.02, .22)), c + V((.62, -.02, .30)), c + V((.53, -.02, .24)), c + V((.44, -.02, .33)), c + V((.40, -.02, .24))], W1).poly([c + V((-.06, -.066, -.02)), c + V((.06, -.066, -.03)), c + V((.10, -.066, -.13))], W3)
    kotouc(g, c.x - .235, c.y - .062, c.z + .034, .020, BIL_P, 10), kotouc(g, c.x - .240, c.y - .065, c.z + .034, .010, TMA_P, 8)
    for i in range(6):
        a, b = [c + V((-.34 + .030 * j, -.060, -.012 - .022 * math.sin(math.pi * j / 6))) for j in (i, i + 1)]
        g.poly([a, b, b + V((0, 0, .008)), a + V((0, 0, .008))], TMA_P)
    kotouc(g, c.x - .185, c.y - .064, c.z - .008, .014, P_("#FF9AB0", .6), 8)
    vrstva(g, okraj(lambda x: -2.72 + .030 * (abs(math.sin(x * 4.2)) - .4), 60), -.300, "#1C68B4", .38, lem=.50), vrstva(g, okraj(lambda x: -2.84 + .034 * (abs(math.sin(x * 3.7 + 1)) - .4), 60), -.322, "#0E4080", .34, lem=.45)

    def vrtule(h):
        for i in range(4):
            R_ = Ry(90 * i).to_4x4()
            h.poly([R_ @ V(p) for p in ((-.004, 0, 0), (.004, 0, 0), (.004, 0, .215), (-.004, 0, .215))], CD).poly([R_ @ V(p) for p in ((.006, -.001, .050), (.058, -.001, .066), (.050, -.001, .205), (.006, -.001, .212))], BIL_P)
            for j in range(3):
                h.poly([R_ @ V(p) for p in ((.006, -.002, .085 + .042 * j), (.055, -.002, .090 + .042 * j), (.055, -.002, .095 + .042 * j), (.006, -.002, .090 + .042 * j))], CD)
        kotouc(h, 0, -.003, 0, .012, ZLP, 8)

    def vodotrysk(h):
        for i in range(7):
            a = rad(90 + (i - 3) * 17)
            for j in range(5):
                u, v = j / 5, (j + 1) / 5
                p = lambda s_: V((.24 * s_ * math.cos(a), 0, .30 * s_ * math.sin(a) - .13 * s_ * s_ * (abs(i - 3) / 3 + .25)))
                w_ = .012 * (1 - .6 * u)
                h.poly([p(u) + V((-w_, 0, 0)), p(u) + V((w_, 0, 0)), p(v) + V((w_ * .7, 0, 0)), p(v) + V((-w_ * .7, 0, 0))], P_(("#FFFFFF", "#BFE6FF")[i % 2], .8))
            kotouc(h, *(p(1.05)), .012, P_("#FFFFFF", .9), 7)

    def plachetnice(h):
        h.poly([(-.10, 0, .030), (.11, 0, .030), (.075, 0, 0), (-.075, 0, 0)], P_("#F2602C", .55)).poly([(-.006, -.001, .036), (-.006, -.001, .215), (-.095, -.001, .045)], BIL_P).poly([(.006, -.001, .036), (.006, -.001, .190), (.080, -.001, .045)], P_("#FFD36A", .65)), deska_(h, 0, -.002, .030, .005, .20, CD)
    return [zivy("azo_m", vrtule, lambda t: T(1.36, -.146, -1.72) @ Ry(t * 46).to_4x4()), zivy("azo_v", vodotrysk, lambda t: T(.46, -.268, -2.475) @ zv(1, 1, .72 + .30 * abs(math.sin(t * 2.4)))), zivy("azo_p", plachetnice, lambda t: T(-.36 + .10 * math.sin(t * .5), -.232, -2.55 + .008 * math.sin(t * 2.1)) @ Ry(3 * math.sin(t * 1.6)).to_4x4()),
            dym("azo_d", 0, -.040, -1.12, "#B8D8E8", 1.7, .15, .34, 5, .14), roj_p("azo_t", 26, "#FFFFFF", 1.6, .007, lambda q, t: np.stack([-1.6 + 3.2 * q[:, 0], np.full(26, -.330), -2.36 - .5 * q[:, 1] - 9 * (np.sin(t * (2 + 3 * q[:, 2]) + 20 * q[:, 3]) < .5)], 1))]


# ============================================================================ TALLINN: polární záře, Staré Město pod sněhem, hradby, trh se stromem
def z_tallinn(g):
    q = random.Random(3)
    nebe = lambda z: michej([(0, "#0B1540"), (.35, "#1E3F8A"), (.55, "#2FA09A"), (.7, "#6A5FC0"), (1, "#B9B4EC")], -z / RH)
    for k_, (z0, v, c1, c2, f) in enumerate(((-1.38, .52, "#6CF0B4", "#5A6CE0", 2.1), (-1.22, .40, "#4CE0C8", "#8A5AE0", 2.9))):      # záclony polární záře
        for i in range(120):                                   # svislé paprsky záclony, nahoře se ztrácejí do nebe
            a, b = -1.75 + 3.5 * i / 120, -1.75 + 3.5 * (i + 1) / 120
            zz = [z0 + .10 * math.sin(x * f + k_ * 2) + .045 * math.sin(x * f * 2.7 + 1) for x in (a, b)]
            vv = [v * (.62 + .22 * math.sin(x * 9 + k_) + .16 * math.sin(x * 23 + 2 * k_)) for x in (a, b)]
            for j in range(10):
                u, w_ = j / 10, (j + 1) / 10
                c = mich(mich(c1, c2, u), nebe(z0 + vv[0] * u), .22 + .74 * u + (.10 if i % 2 else 0) * (1 - u))
                g.poly([(a, -.027 - .004 * k_, zz[0] + vv[0] * u), (b, -.027 - .004 * k_, zz[1] + vv[1] * u), (b, -.027 - .004 * k_, zz[1] + vv[1] * w_), (a, -.027 - .004 * k_, zz[0] + vv[0] * w_)], P_(c, .68))
    vrstva(g, okraj(lambda x: -1.76 + hrb_(x, .55, .60, .15) + .02 * math.sin(x * 7)), -.045, "#5A6CB8", .44, dol=-2.3, pasy=1, lem=.6)
    BA, ZL, CB = P_("#2A2A48", .30), P_("#FFC94A", .9), P_("#F6D8C8", .56)      # katedrála Alexandra Něvského
    x, z, y = .56, -1.66, -.058
    deska_(g, x, y, z, .40, .20, CB, .03), deska_(g, x, y - .003, z + .185, .42, .016, BIL_P)
    for i in range(6):
        g.poly([(x - .165 + .066 * i + a * .016, y - .004, z + b) for a, b in ((-1, .03), (1, .03), (1, .105), (0, .135), (-1, .105))], OKZ)
    for dx, r_, h in ((0, .070, .17), (-.145, .044, .10), (.145, .044, .10), (-.075, .036, .12), (.075, .036, .12)):
        zz = z + .20
        g.cyl((x + dx, y, zz), (x + dx, y, zz + h), r_ * .72, r_ * .72, CB, 9), deska_(g, x + dx, y - r_ * .74, zz + h * .30, r_ * .32, h * .46, OKZ)
        rot(g, [(r_ * .72, 0), (r_ * 1.02, r_ * .42), (r_ * .96, r_ * .86), (r_ * .50, r_ * 1.42), (r_ * .12, r_ * 1.80), (0, r_ * 1.95)], BA, 10, (x + dx, y, zz + h))
        g.poly([(x + dx - r_ * .62, y - r_ * .98, zz + h + r_ * .92), (x + dx - r_ * .15, y - r_ * 1.0, zz + h + r_ * .74), (x + dx + r_ * .30, y - r_ * 1.0, zz + h + r_ * .98), (x + dx + r_ * .10, y - r_ * .6, zz + h + r_ * 1.5), (x + dx - r_ * .20, y - r_ * .6, zz + h + r_ * 1.45)], SNEH_P)
        zz += h + r_ * 1.9
        deska_(g, x + dx, y - .006, zz, .006, .060, ZL), deska_(g, x + dx, y - .006, zz + .034, .030, .006, ZL)
    KO, ZE = P_("#E6DCCB", .48), P_("#4E9A86", .46)                # svatý Olaf: nejvyšší špice, radnice se Starým Toomasem
    x, z = -.30, -2.02
    deska_(g, x, -.074, z, .15, .56, KO, .04)
    for j in range(4):
        deska_(g, x, -.078, z + .13 * (j + 1), .16, .010, P_("#B8A98F", .42))
        for dx in (-.032, .032):
            deska_(g, x + dx, -.077, z + .05 + .13 * j, .020, .060, OKZ if (j + (dx > 0)) % 2 else P_("#4A5488", .3))
    g.cyl((x, -.06, z + .56), (x, -.06, z + 1.03), .092, .001, ZE, 8)
    for dx in (-.068, .068):
        g.cyl((x + dx, -.07, z + .56), (x + dx, -.07, z + .68), .020, .001, ZE, 6)
    x, z = .10, -2.06
    deska_(g, x, -.080, z, .30, .20, P_("#D9C7A4", .46), .03), g.poly([(x - .17, -.082, z + .20), (x + .17, -.082, z + .20), (x + .10, -.082, z + .30), (x - .10, -.082, z + .30)], P_("#C2442E", .5)), g.cyl((x + .06, -.07, z + .20), (x + .06, -.07, z + .50), .034, .030, KO, 8).cyl((x + .06, -.07, z + .50), (x + .06, -.07, z + .72), .040, .002, ZE, 8), deska_(g, x + .072, -.080, z + .72, .030, .020, ZL)
    for i in range(4):
        okno(g, x - .10 + .066 * i, -.080, z + .10, .034, .070, OKZ, KO)
    for i, (x, w_, h, c, ty) in enumerate(((-1.62, .22, .32, "#F2C6B4", "stup"), (-1.38, .20, .38, "#F6E0A8", "stit"), (-1.16, .21, .30, "#BFE0CC", "stup"), (-.93, .20, .40, "#F0B8A0", "stit"), (-.70, .21, .32, "#C6D6F0", "stup"), (-.47, .20, .30, "#F6E0A8", "stit"), (.44, .20, .30, "#F2C6B4", "stup"), (.66, .21, .36, "#C6D6F0", "stit"), (.90, .22, .30, "#F6E0A8", "stup"), (1.14, .20, .40, "#BFE0CC", "stit"), (1.37, .22, .32, "#F0B8A0", "stup"), (1.62, .22, .36, "#F2D9B0", "stit"))):
        dum(g, x, -.102 - .003 * (i % 2), -2.30, w_, h, c, "#B8402C", ty, .20, 3 if w_ > .205 else 2, 3, .82, True, i, .50, ram=BIL_P)
    KA, KA2, CE, CE2 = P_("#D8CDB8", .44), P_("#A99C86", .40), P_("#D8432F", .54), P_("#B23424", .48)      # hradby
    deska_(g, 0, -.150, -2.72, 3.5, .46, KA2, .04)
    for i in range(46):                                        # kameny ve zdi
        x, z = q.uniform(-1.7, 1.7), q.uniform(-2.70, -2.32)
        deska_(g, x, -.1515, z, q.uniform(.05, .11), .030, P_(q.choice(("#BDB09A", "#988B78", "#C9BDA6")), .40))
    deska_(g, 0, -.158, -2.40, 3.5, .022, P_("#8A5A3A", .34), .02)      # dřevěný ochoz se stříškou
    for i in range(23):
        deska_(g, -1.70 + .155 * i, -.156, -2.38, .016, .13, P_("#8A5A3A", .34))
    g.poly([(-1.75, -.172, -2.262), (1.75, -.172, -2.262), (1.75, -.150, -2.200), (-1.75, -.150, -2.200)], CE2), vrstva(g, okraj(lambda x: -2.198 + .010 * math.sin(x * 11), 50), -.160, "#F1F5FF", .62, dol=-2.232, lem=.3)
    for x, r_, h, k_ in ((-1.36, .215, 1.02, .52), (-.66, .165, .84, .42), (.60, .165, .90, .44), (1.32, .225, 1.14, .56)):      # kulaté věže
        z0 = -2.90
        g.cyl((x, -.215, z0), (x, -.215, z0 + h), r_, r_ * .95, KA, 13).cyl((x, -.215, z0 + h - .10), (x, -.215, z0 + h), r_ * 1.08, r_ * 1.10, P_("#8A5A3A", .34), 13)
        for i in range(12):
            a, zz = rad(200 + 140 * q.random()), z0 + h * q.uniform(.30, .86)
            g.box((x + r_ * .975 * math.cos(a), -.215 + r_ * .975 * math.sin(a), zz), (.060, .014, .028), P_(q.choice(("#BDB09A", "#EADFCB", "#A89A82")), .42), rz=math.degrees(a) + 90)
        n = 6
        for i in range(n):                                     # prejzy v pásech, sníh dole a na špici
            a, b = i / n, (i + 1) / n
            g.cyl((x, -.215, z0 + h + k_ * a - .006), (x, -.215, z0 + h + k_ * b), r_ * 1.24 * (1 - a) + .012, max(.002, r_ * 1.24 * (1 - b)), (CE, CE2)[i % 2], 13)
        g.cyl((x, -.215, z0 + h - .012), (x, -.215, z0 + h + .045), r_ * 1.30, r_ * 1.16, SNEH_P, 13).cyl((x, -.217, z0 + h + k_ * .76), (x, -.217, z0 + h + k_ * 1.01), r_ * .33, .002, SNEH_P, 9)
        g.cyl((x, -.215, z0 + h + k_), (x, -.215, z0 + h + k_ + .13), .005, .003, TMA_P, 4), g.poly([(x, -.216, z0 + h + k_ + .125), (x + .075, -.216, z0 + h + k_ + .105), (x, -.216, z0 + h + k_ + .080)], P_("#38B8FF", .9))
        for zz, a in ((.42, -10), (.66, 9), (.84, -4)):
            g.box((x + r_ * a * .032, -.215 - r_ * .975, z0 + h * zz), (.040, .02, .080), OKZ), g.box((x + r_ * a * .032, -.215 - r_ * .985, z0 + h * zz - .048), (.056, .02, .010), KA2)
    vrstva(g, okraj(lambda x: -2.60 + .035 * math.sin(x * 2.3 + 1)), -.392, "#E4EBFC", .60, pasy=2, krok=.10, do="#8C9CD8", lem=.5)
    for i, (x, c) in enumerate(((-.62, "#E0352E"), (-.30, "#2E8F62"), (.34, "#2E6BE8"), (.66, "#E0352E"))):      # vánoční trh
        z = -2.70
        deska_(g, x, -.412, z, .25, .20, P_("#8A5A34", .38), .02), deska_(g, x, -.415, z + .075, .20, .090, P_("#FFC25A", 1.5))
        for j in range(6):
            g.poly([(x - .155 + .0517 * j, -.424, z + .165), (x - .155 + .0517 * (j + 1), -.424, z + .165), (x - .110 + .0367 * (j + 1), -.414, z + .245), (x - .110 + .0367 * j, -.414, z + .245)], P_((c, "#FFF6E2")[j % 2], .58))
        g.poly([(x - .115, -.420, z + .240), (x + .115, -.420, z + .240), (x + .095, -.420, z + .272), (x, -.420, z + .284), (x - .095, -.420, z + .270)], SNEH_P)
        for j in range(4):
            kotouc(g, x - .070 + .046 * j, -.417, z + .092, .016, P_(("#D8432F", "#FFD36A", "#8A4A2A")[j % 3], .7), 8)
        panacek(g, x + .02, -.418, z + .074, .72, ("#2E7BE8", "#F0357F", "#FFC43A", "#22C6A0")[i], "#D8432F")
    for i, x in enumerate((-.46, -.12, .16, .50, .86, -.86)):
        panacek(g, x, -.432, -2.80 - .02 * (i % 2), 1.05, ("#D8432F", "#2C3C94", "#1FA79A", "#8A55E8", "#F0A030", "#D8432F")[i], ("#FFF6E2", "#FFC43A", "#D8432F")[i % 3], i % 3 == 0)
    for x, h in ((-1.60, .74), (-1.16, .50), (1.10, .52), (1.58, .78)):      # smrky pod sněhem
        for i in range(4):
            z0, a = -2.94 + h * .21 * i, h * (.25 - .050 * i)
            g.poly([(x - a, -.440 - .004 * i, z0), (x - a * .5, -.440 - .004 * i, z0 - .022), (x, -.440 - .004 * i, z0 + .008), (x + a * .5, -.440 - .004 * i, z0 - .022), (x + a, -.440 - .004 * i, z0), (x, -.440 - .004 * i, z0 + h * .40)], P_(("#1F7558", "#185E4C")[i % 2], .36))
            g.poly([(x - a * .62, -.443 - .004 * i, z0 + h * .150), (x - a * .25, -.443 - .004 * i, z0 + h * .110), (x + a * .10, -.443 - .004 * i, z0 + h * .160), (x + a * .55, -.443 - .004 * i, z0 + h * .175), (x, -.443 - .004 * i, z0 + h * .405)], SNEH_P)

    def stromek(h):
        for i in range(5):
            z0, a = .10 * i, .155 - .027 * i
            h.poly([(-a, -.003 * i, z0), (0, -.003 * i, z0 - .016), (a, -.003 * i, z0), (0, -.003 * i, z0 + .185)], P_(("#23805C", "#1A664E")[i % 2], .42))
        deska_(h, 0, .001, -.05, .030, .05, P_("#6E4028", .3)), hvezda(h, .046, .019, .006, P_("#FFE07A", 2.2), T(0, -.018, .600))
        for i in range(24):
            u = q.random()
            kotouc(h, (q.random() - .5) * .25 * (1 - u), -.020, .02 + .50 * u, .010, P_(("#FF6FA8", "#FFD36A", "#7CD8FF", "#FF5A4A")[i % 4], 2.2), 7)
    return [zivy("tal_s", stromek, lambda t: T(.02, -.426, -2.74) @ zv(1 + .012 * math.sin(t * 7), 1, 1)), dym("tal_d1", -1.33, -.095, -1.72, "#C9D3F2", .9, .40), dym("tal_d2", 1.19, -.095, -1.70, "#C9D3F2", .9, .40), dym("tal_d3", -.42, -.095, -1.80, "#C9D3F2", .7, .34),
            roj_p("tal_v", 110, "#FFFFFF", 1.1, .0115, lambda q_, t: np.stack([-1.72 + (3.44 * q_[:, 0] + .05 * t + .05 * np.sin(t * 1.2 + 9 * q_[:, 1])) % 3.44, -.06 - .42 * q_[:, 2], -.05 - (q_[:, 3] * 2.85 + t * (.16 + .16 * q_[:, 4])) % 2.85], 1))]


# ============================================================================ MEXIKO: Chichén Itzá, sopka, barevné město, kaktusy, papel picado, piňata
def z_mexiko(g):
    for i in range(24):                                        # paprsky za sluncem
        a = 2 * math.pi * i / 24
        g.poly([(.26 + r_ * math.cos(a + w_), -.0245, -1.66 + r_ * math.sin(a + w_)) for r_, w_ in ((.30, -.05), (.30, .05), (.64 if i % 2 else .56, .02), (.64 if i % 2 else .56, -.02))], P_("#F58A4E", .62))
    for i, (r_, c) in enumerate(((.42, "#F2744A"), (.35, "#FF9A4A"), (.28, "#FFC45A"), (.21, "#FFE79A"))):
        kotouc(g, .26, -.026 - .003 * i, -1.66, r_, P_(c, .75 + .1 * i), 30)
    for x, z, w_, h, c in ((-.95, -1.24, .8, .040, "#B83E7A"), (1.20, -1.24, .7, .036, "#D8506A"), (-.30, -1.38, .6, .032, "#F2744A"), (1.35, -1.46, .6, .032, "#FF9A5A")):
        pruh(g, x, z, w_, h, c, -.042)
    po = lambda x: -1.90 + (.62 if abs(x + 1.06) < .055 else .62 * math.exp(-(abs(x + 1.06) - .055) * 2.3))      # Popocatépetl
    vrstva(g, okraj(po, 80, -1.75, .6), -.050, "#8A4A92", .48, dol=-2.3, pasy=3, krok=.13, do="#4A1E5E")
    d = [(-1.06 + a, po(-1.06 + a) - .001) for a in np.linspace(-.20, .20, 17)]
    z_ = [(x, z - (.10 if i % 3 == 0 else .040) * (1 - abs(x + 1.06) / .23)) for i, (x, z) in enumerate(d)]
    for (a, b), (c, e), (a2, b2), (c2, e2) in zip(d, d[1:], z_, z_[1:]):
        g.poly([(a2, -.066, b2), (c2, -.066, e2), (c, -.066, e), (a, -.066, b)], SNEH_P)
    vrstva(g, okraj(lambda x: -1.86 + .06 * math.sin(x * 2.6 + 1) + hrb_(x, 1.6, .4, .12)), -.072, "#A84A86", .46, dol=-2.4, pasy=2, krok=.09, do="#5A1E5A")
    for i, (x, w_, h, c, s_) in enumerate(((-1.64, .22, .28, "#FF7A9A", "#D8432F"), (-1.42, .20, .36, "#38C6C0", "#F0A030"), (-1.20, .22, .28, "#FFC43A", "#D8432F"), (-.98, .20, .34, "#8A6AF0", "#F0A030"), (-.40, .22, .30, "#FF8A4A", "#D8432F"), (-.18, .20, .36, "#4AC87A", "#F0A030"), (.04, .22, .28, "#FF6FA8", "#D8432F"))):      # barevné koloniální domy
        dum(g, x, -.104 - .002 * (i % 2), -2.32, w_, h, c, s_, "rovna", .04, 2, 2, .9, False, i, .56, False, ram=BIL_P)
        for k_ in range(5):                                    # atika a květináče na balkoně
            deska_(g, x - w_ * .40 + w_ * .20 * k_, -.106, -2.32 + h, .022, .022, P_("#FFF1D2", .6))
        g.box((x, -.118, -2.32 + h * .50), (w_ * .84, .012, .010), TMA_P)
        for k_ in range(6):
            kotouc(g, x - w_ * .36 + w_ * .145 * k_, -.126, -2.32 + h * .50 + .014, .014, P_(("#FF3F6A", "#FFD36A", "#FF7ACB")[k_ % 3], .75), 7)
    BI, ZU = P_("#FFF1D2", .60), P_("#F2A03A", .58)                # kostel se dvěma věžemi
    x, z, y = -.70, -2.32, -.112
    deska_(g, x, y, z, .24, .34, BI, .03), g.poly([(x - .12, y - .002, z + .34), (x + .12, y - .002, z + .34), (x + .07, y - .002, z + .40), (x, y - .002, z + .45), (x - .07, y - .002, z + .40)], BI)
    for sg in (-1, 1):
        deska_(g, x + sg * .145, y - .006, z, .085, .46, BI, .03), g.poly([(x + sg * .145 - .022, y - .009, z + .34), (x + sg * .145 + .022, y - .009, z + .34), (x + sg * .145 + .022, y - .009, z + .40), (x + sg * .145, y - .009, z + .425), (x + sg * .145 - .022, y - .009, z + .40)], TMA_P), g.ball((x + sg * .145, y, z + .465), (.040, .02, .046), ZU, 1), deska_(g, x + sg * .145, y - .004, z + .505, .006, .05, ZLP)
        deska_(g, x + sg * .145, y - .010, z + .300, .098, .012, ZU), deska_(g, x + sg * .145, y - .010, z + .155, .098, .010, ZU), kotouc(g, x + sg * .145, y - .008, z + .375, .010, ZLP, 7)
    g.poly([(x - .042, y - .005, z), (x + .042, y - .005, z), (x + .042, y - .005, z + .11), (x, y - .005, z + .155), (x - .042, y - .005, z + .11)], P_("#8A3A2A", .42)), kotouc(g, x, y - .005, z + .275, .040, P_("#FF7ACB", 1.1), 14), kotouc(g, x, y - .007, z + .275, .018, P_("#FFD36A", 1.5), 8)
    vrstva(g, okraj(lambda x: -2.30 + .04 * math.sin(x * 1.8)), -.134, "#EFA254", .42, pasy=2, krok=.10, do="#8A3A3A", lem=.42)
    K1, K2, K3 = P_("#F6CE7A", .50), P_("#CF9644", .44), P_("#8A5A34", .34)      # Chichén Itzá: devět teras, schodiště, chrám, hadí hlavy
    X0, z, y = 1.00, -2.36, -.170
    for i in range(9):
        a, b, h = .70 - .056 * i, .70 - .056 * i - .022, .088
        g.poly([(X0 - a, y + .004 * i, z), (X0 + a, y + .004 * i, z), (X0 + b, y + .004 * i + .006, z + h), (X0 - b, y + .004 * i + .006, z + h)], K1 if i % 2 == 0 else P_("#EBBC64", .48)), g.box((X0, y + .004 * i + .008, z + h), (2 * b + .024, .03, .014), P_("#FFE9B4", .60))
        for j in range(int(2 * a / .11)):                      # zapuštěná pole na terasách
            xx = X0 - a + .075 + .11 * j
            if abs(xx - X0) > .17 and xx < X0 + a - .05:
                deska_(g, xx, y + .004 * i - .002, z + .022, .060, .042, K2)
        z += h
    deska_(g, X0, y + .030, z, .34, .20, K1, .03), g.box((X0, y + .034, z + .205), (.39, .04, .026), P_("#FFE9B4", .60)), g.box((X0, y + .034, z + .150), (.35, .036, .012), K2)
    for dx in (-.085, 0, .085):
        deska_(g, X0 + dx, y + .026, z, .052, .125, K3)
    deska_(g, X0, y + .024, z + .02, .040, .060, P_("#FFB04A", 1.6))
    g.poly([(X0 - .155, y - .050, -2.36), (X0 + .155, y - .050, -2.36), (X0 + .105, y - .004, z), (X0 - .105, y - .004, z)], K2)
    for i in range(20):
        u = i / 20
        g.poly([(X0 + sg * (.125 - .040 * u), y - .053 + .046 * u, -2.36 + (z + 2.36) * u + dz) for sg, dz in ((-1, .004), (1, .004), (1, .022), (-1, .022))], P_("#FFE3A0", .56))
    for sg in (-1, 1):
        g.poly([(X0 + sg * .155, y - .054, -2.36), (X0 + sg * .130, y - .054, -2.36), (X0 + sg * .088, y - .008, z), (X0 + sg * .105, y - .008, z)], K1), g.ball((X0 + sg * .150, y - .062, -2.345), (.036, .040, .030), P_("#D8A24A", .5), 1), kotouc(g, X0 + sg * .146, y - .104, -2.338, .007, P_("#F0353A", 1.2), 6)
    for i in range(4):
        panacek(g, X0 - .52 + .34 * i, y - .060, -2.46, .95, ("#F0357F", "#22C6A0", "#FFC43A", "#2E7BE8")[i], ruce=i % 2 == 0, kuze="#C98A5A")
    vrstva(g, okraj(lambda x: -2.56 + .05 * math.sin(x * 2.2 + 2)), -.250, "#D98242", .40, pasy=2, krok=.09, do="#6E2A34", lem=.42)
    A1, A2, KV = P_("#46B07A", .42), P_("#2E8A66", .38), P_("#FF5A8A", .75)
    x, y = -1.38, -.285                                          # saguaro se žebry, květy a sombrerem
    for (a, b, r_) in (((0, -2.90), (0, -1.62), .095), ((-.215, -2.20), (-.215, -1.86), .056), ((.215, -2.08), (.215, -1.70), .056)):
        g.cyl((x + a[0], y, a[1]), (x + b[0], y, b[1]), r_, r_ * .96, A1, 10).ball((x + b[0], y, b[1]), (r_ * .96, r_ * .96, r_ * .9), A1, 2)
        for k_ in range(5):
            aa = rad(214 + 28 * k_)
            g.cyl((x + a[0] + r_ * math.cos(aa), y + r_ * math.sin(aa), a[1]), (x + b[0] + r_ * .97 * math.cos(aa), y + r_ * .97 * math.sin(aa), b[1]), .006, .006, A2, 4)
        for k_ in range(int((b[1] - a[1]) / .09)):
            g.poly([(x + a[0] + (.3 if k_ % 2 else -.4) * r_ + dx, y - r_ * 1.02, a[1] + .06 + .09 * k_ + dz) for dx, dz in ((-.012, .008), (0, -.003), (.012, .008), (0, .003))], BIL_P)
    for sg, zz in ((-1, -2.20), (1, -2.08)):
        g.cyl((x + sg * .07, y, zz), (x + sg * .215, y, zz), .052, .056, A1, 9).ball((x + sg * .215, y, zz), (.058,) * 3, A1, 2)
        for i in range(5):
            kotouc(g, x + sg * .215 + .022 * math.cos(1.257 * i), y - .050, (-1.86 if sg < 0 else -1.70) + .040 + .022 * math.sin(1.257 * i), .015, KV, 7)
        kotouc(g, x + sg * .215, y - .053, (-1.86 if sg < 0 else -1.70) + .040, .011, P_("#FFE07A", 1.2), 7)
    rot(g, [(0, .150), (.040, .145), (.060, .075), (.066, .030), (.110, .012), (.175, .040), (.185, .060), (.170, .052), (.060, .022)], [P_("#F2C45A", .5), P_("#F2C45A", .5), P_("#F0357F", .7), P_("#F2C45A", .5), P_("#D8A040", .46), P_("#22C6A0", .7), P_("#F2C45A", .5), P_("#F2C45A", .5)], 18, (x, y, -1.575))
    for bx, bz, v in ((-.72, -2.84, 1.), (.40, -2.88, .82)):     # opuncie s plody
        for dx, dz, r_, a in ((0, .10, .085, 0), (-.085, .22, .070, 18), (.080, .235, .066, -16), (-.020, .285, .062, 4), (-.150, .325, .050, 26), (.135, .335, .048, -24), (.040, .385, .046, -6)):
            yy = -.300 - .06 * dz
            kotouc(g, bx + dx * v, yy, bz + dz * v, r_ * v * .80, P_(("#57BE84", "#3FA06E")[round(dz * 40) % 2], .42), 14, r_ * v)
            for k_ in range(5):
                kotouc(g, bx + (dx + r_ * .45 * math.cos(1.257 * k_ + a)) * v, yy - .002, bz + (dz + r_ * .55 * math.sin(1.257 * k_ + a)) * v, .0045, BIL_P, 5)
            if dz > .3:
                kotouc(g, bx + (dx + .010) * v, yy - .004, bz + (dz + r_ * 1.05) * v, .016, P_("#F0357F", .8), 8)
    for bx, v in ((-1.02, .9), (1.52, 1.15), (.92, .75)):        # agáve
        for i in range(13):
            a, l = rad(12 + 156 * i / 12), .27 * v * (.8 + .2 * math.sin(i * 2.2))
            c_, s_ = math.cos(a), math.sin(a)
            for sg, m in ((1, P_("#5AB48E", .42)), (-1, P_("#3A8C78", .38))):
                g.poly([(bx, -.318 - .002 * (6 - abs(6 - i)), -2.93), (bx + l * .45 * c_ - sg * .026 * v * s_, -.318 - .002 * (6 - abs(6 - i)), -2.93 + l * .45 * s_ + sg * .026 * v * c_), (bx + l * c_, -.318 - .002 * (6 - abs(6 - i)), -2.93 + l * s_)][::sg], m)
    LB = P_("#FFFBF0", .72)                                     # cukrové lebky a měsíčky u kraje
    for bx, v in ((-.36, 1.), (1.22, .9)):
        z = -2.80
        kotouc(g, bx, -.345, z, .075 * v, LB, 16), deska_(g, bx, -.345, z - .105 * v, .080 * v, .055 * v, LB)
        for sg in (-1, 1):
            for i in range(6):
                kotouc(g, bx + sg * .030 * v + .017 * v * math.cos(1.047 * i), -.348, z + .017 * v * math.sin(1.047 * i), .010 * v, P_("#FF5A8A", .8), 6)
            kotouc(g, bx + sg * .030 * v, -.351, z, .015 * v, TMA_P, 9), kotouc(g, bx + sg * .046 * v, -.348, z - .046 * v, .009 * v, P_("#38C6C0", .9), 6)
        g.poly([(bx - .008 * v, -.349, z - .036 * v), (bx + .008 * v, -.349, z - .036 * v), (bx, -.349, z - .018 * v)], TMA_P), hvezda(g, .020 * v, .009 * v, .002, P_("#FFC43A", 1.), T(bx, -.351, z + .045 * v))
        for i in range(5):
            deska_(g, bx - .026 * v + .013 * v * i, -.349, z - .092 * v, .003 * v, .024 * v, TMA_P)
    for i in range(34):                                        # girlanda z aksamitníku
        x = -1.72 + .104 * i
        zz = -2.925 + .018 * math.sin(i * 1.3)
        kotouc(g, x, -.352 - .001 * (i % 2), zz, .040, P_(("#FF9A1E", "#FFC43A")[i % 2], .70), 10), kotouc(g, x, -.355, zz, .020, P_(("#F0701E", "#FF9A1E")[i % 2], .60), 8)

    def prapory(z0, faze):
        def st(h):
            n = 9
            zz = lambda x: z0 - .11 * (1 - (x / 1.7) ** 2)
            for i in range(24):
                a, b = -1.70 + 3.4 * i / 24, -1.70 + 3.4 * (i + 1) / 24
                h.poly([(a, .002, zz(a)), (b, .002, zz(b)), (b, .002, zz(b) + .006), (a, .002, zz(a) + .006)], BIL_P)
            for i in range(n):
                x, w_, v = -1.70 + 3.4 * (i + .5) / n, .150, .225
                c, z = ("#FF3FA0", "#FFC43A", "#22C6A0", "#8A5CF0", "#FF7A2A", "#38B8FF")[(i + 2 * faze) % 6], zz(x)
                m, di = P_(c, .85), P_(mich(c, "#3A0F4A", .72), .35)
                h.poly([(x - w_, 0, z), (x + w_, 0, z)] + [(x + w_ - 2 * w_ * j / 8, 0, z - v - (.030 if j % 2 else 0)) for j in range(9)], m)
                kotouc(h, x, -.002, z - .110, .040, di, 12), hvezda(h, .034, .015, .001, m, T(x, -.004, z - .110))      # prostřih: květ, kosočtverce, obloučky
                for dx, dz in ((-.095, -.060), (.095, -.060), (-.095, -.165), (.095, -.165), (0, -.040), (0, -.185)):
                    h.poly([(x + dx - .017, -.002, z + dz), (x + dx, -.002, z + dz - .022), (x + dx + .017, -.002, z + dz), (x + dx, -.002, z + dz + .022)], di)
                for j in range(6):
                    kotouc(h, x - .110 + .044 * j, -.002, z - .212, .010, di, 6)
        return st

    def pinata(h):
        for i, c in enumerate(("#FF3FA0", "#FFC43A", "#22C6A0", "#8A5CF0", "#FF7A2A", "#38B8FF", "#F0353A")):
            a = 2 * math.pi * i / 7
            p, t_ = V((.23 * math.sin(a), -.01, -.30 + .23 * math.cos(a))), V((math.cos(a), 0, -math.sin(a)))
            o_ = V((.085 * math.sin(a), 0, -.30 + .085 * math.cos(a)))
            h.poly([o_ - t_ * .052, p, o_], P_(c, .80)).poly([o_, p, o_ + t_ * .052], P_(mich(c, "#3A0F4A", .30), .65))
            for j in range(3):
                h.poly([p, p + V((-.012 + .012 * j, -.002, -.085 - .012 * (j % 2))), p + V((-.004 + .012 * j, -.002, -.085 - .012 * (j % 2)))], P_(("#FFF6E2", c, "#FFD36A")[j], .9))
        for r_, c in ((.098, "#FFF6E2"), (.076, "#FF3FA0"), (.054, "#FFC43A"), (.032, "#22C6A0")):
            kotouc(h, 0, -.014 - (.1 - r_) * .1, -.30, r_, P_(c, .85), 16)
        deska_(h, 0, .004, -.30, .005, .30, TMA_P)
    return [zivy("mex_v1", prapory(-.965, 0), lambda t: T(0, -.200, 0) @ Rx(3.0 * math.sin(t * 2.1)).to_4x4()), zivy("mex_v2", prapory(-1.235, 1), lambda t: T(0, -.120, 0) @ Rx(2.6 * math.sin(t * 1.8 + 1)).to_4x4()), zivy("mex_p", pinata, lambda t: T(1.34, -.335, -.86) @ Ry(9 * math.sin(t * 2.6)).to_4x4()),
            dym("mex_d", -1.06, -.046, -1.27, "#F2B0B8", 1.9, .34, .24, 4, .16)]


# ============================================================================ PRAHA za oknem: zasněžené střechy, věže Starého Města a Hradčany; ve dne i v noci
VENKU = {}                                                     # materiál → (barva v noci, ve dne, síla v noci, ve dne)


def ven(noc, den_, en=.74, ed=.94):
    m = bpy.data.materials.get(f"m_v{noc}{den_}{en}")
    if m is None:
        m = mat(f"m_v{noc}{den_}{en}", noc, em=en)
        bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
        m.cycles.emission_sampling = "NONE"
        VENKU[m] = (srgb(noc), srgb(den_), en, ed)
    return m


def praha():
    q = random.Random(1348)
    g = Obj("M_praha")
    dal = lambda c, u: mich(c, "#5C63A8", u)                     # noční opar s dálkou
    dald = lambda c, u: mich(c, "#C4D8F0", u)
    ZDI = (("#4A4682", "#F2DCB4"), ("#544478", "#EBC3A0"), ("#40507E", "#D9E0C4"), ("#5A5088", "#F6EAD6"), ("#5E4672", "#E9B98A"), ("#444A8A", "#CFDCEC"))
    OKN = [ven("#FFC46E", "#8FB4D8", 1.9, .55), ven("#FFE4AE", "#A8C6E2", 1.6, .55), ven("#FF9A5C", "#86A8CC", 1.5, .5)]

    def dum3(x, y, w_, d, h, hs, u, typ):
        """Dům: průčelí ke kameře, bok do středu, sněhová střecha s taškami u okapu, vikýře, komíny."""
        (a, b), z0, f = ZDI[q.randrange(6)], h - 5.5, y - d / 2
        mz, mb = ven(dal(a, u), dald(b, u * .7)), ven(dal(mich(a, "#0E1440", .35), u), dald(mich(b, "#7A86B4", .30), u * .7))
        S1, S2 = ven(dal("#A9B8F0", u), dald("#FFFFFF", u * .5), .84, .90), ven(dal("#7C8CD2", u), dald("#C3D3F0", u * .5), .80, .86)
        T1, T2 = ven(dal("#6A3E6A", u), dald("#C8603E", u * .6)), ven(dal("#55335E", u), dald("#A84A30", u * .6))
        TM = ven(dal("#1E2350", u), dald("#5A6C94", u * .6), .5, .7)
        g.poly([(x - w_ / 2, f, z0), (x + w_ / 2, f, z0), (x + w_ / 2, f, h), (x - w_ / 2, f, h)], mz)
        sg = -1 if x > 0 else 1
        g.poly([(x + sg * w_ / 2, f, z0), (x + sg * w_ / 2, y + d / 2, z0), (x + sg * w_ / 2, y + d / 2, h), (x + sg * w_ / 2, f, h)][::sg], mb)
        nx, k_ = max(2, round(w_ / .62)), .16 + .05 * u
        for j in range(4):
            for i in range(nx):
                xx, zz = x + w_ * ((i + .5) / nx - .5), h - .62 - .95 * j
                g.box((xx, f - .02, zz), (2 * k_ + .10, .04, 3 * k_ + .10), S2 if j % 2 else ven(dal("#6C74B8", u), dald("#FFFFFF", u))).box((xx, f - .05, zz), (2 * k_, .03, 3 * k_), q.choice(OKN) if q.random() < .55 else TM).box((xx, f - .10, zz - 1.5 * k_ - .07), (2 * k_ + .16, .14, .05), S1)
        g.box((x, f - .08, h - .03), (w_ + .10, .16, .10), mb)
        if typ == "stit":                                      # štít do ulice
            g.poly([(x - w_ / 2, f, h), (x + w_ / 2, f, h), (x, f, h + hs)], mz).box((x, f - .03, h + hs * .36), (2.4 * k_, .05, 3 * k_), q.choice(OKN))
            for s_ in (-1, 1):
                p = lambda v, yy: (x + s_ * (w_ / 2 + .14) * (1 - v), yy, h - .10 + (hs + .16) * v)
                for v0, v1, m in ((0, .16, T2), (.16, .32, T1), (.32, .46, T2), (.46, 1., S1 if s_ * sg > 0 else S2)):
                    g.poly([p(v0, f - .12), p(v0, y + d / 2), p(v1, y + d / 2), p(v1, f - .12)][::s_], m)
                g.poly([(x + s_ * (w_ / 2 + .14), f - .13, h - .18), (x, f - .13, h + hs - .06), (x, f - .13, h + hs + .08), (x + s_ * (w_ / 2 + .14), f - .13, h - .02)][::s_], S1)
        else:                                                  # hřeben podél ulice: řady tašek u okapu, výš sníh
            p = lambda s_, v: (x + s_ * (w_ / 2 + .10), f - .16 + (d / 2 + .16) * v, h - .04 + (hs + .04) * v)
            for i, (v0, v1, m) in enumerate(((0, .12, T2), (.12, .24, T1), (.24, .36, T2), (.36, .48, T1), (.48, 1., S1))):
                A_, B_, C_, D_ = p(-1, v0), p(1, v0), p(1, v1), p(-1, v1)
                g.poly([A_, B_, C_, D_], m)
            n = round(w_ / .30)
            for i in range(n):                                 # sníh sjíždí po taškách nepravidelně
                s0, s1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
                v = q.uniform(.12, .46)
                P0, P1, P2, P3 = (V(p(s_, v_)) + V((0, -.02, .03)) for s_, v_ in ((s0, v + .05), (s1, v), (s1, .52), (s0, .52)))
                g.poly([P0, P1, P2, P3], S1)
            g.poly([(x + sg * w_ / 2, f, h), (x + sg * w_ / 2, y + d / 2, h), (x + sg * w_ / 2, y, h + hs)][::sg], mb)
            for i in range(max(1, round(w_ / 1.5))):           # vikýře
                xx, v = x + w_ * ((i + .5) / max(1, round(w_ / 1.5)) - .5) + q.uniform(-.1, .1), .34
                y0, zz = f - .16 + (d / 2 + .16) * v, h + hs * v
                g.box((xx, y0 + .25, zz + .20), (.46, .5, .44), mz).box((xx, y0 - .015, zz + .20), (.24, .03, .28), q.choice(OKN))
                for s_ in (-1, 1):
                    g.poly([(xx + s_ * .31, y0 - .08, zz + .38), (xx + s_ * .31, y0 + .6, zz + .38), (xx, y0 + .6, zz + .66), (xx, y0 - .08, zz + .66)][::s_], S1 if s_ * sg > 0 else S2)
        for i in range(q.randrange(1, 4)):                     # komíny s čepicí sněhu
            xx, yy, zz = x + w_ * q.uniform(-.38, .38), y + d * q.uniform(-.10, .25), h + hs * .55
            g.box((xx, yy, zz + .40), (.24, .24, 1.05), T2).box((xx, yy, zz + .90), (.32, .32, .08), T1).box((xx, yy, zz + .98), (.30, .30, .10), S1)

    for rada, (y0, y1, h0, h1, hs0, hs1, sir, u) in enumerate(((8.6, 10.4, -1.9, -1.35, .9, 1.3, 13, .02), (14.0, 16.5, -.55, .10, 1.0, 1.5, 17, .20), (20.5, 23.5, .35, 1.0, 1.1, 1.6, 22, .40), (28., 31., 1.2, 1.9, 1.1, 1.6, 27, .58))):
        x = -sir / 2 - q.random()
        while x < sir / 2:
            w_ = q.uniform(1.7, 2.9) * (1 + .12 * rada)
            dum3(x + w_ / 2, q.uniform(y0, y1), w_, 2.6 + .4 * rada, q.uniform(h0, h1), q.uniform(hs0, hs1), u, q.choice(("stit", "okap", "okap")))
            x += w_ + q.choice((.05, .05, .35))
    S1, S2 = ven("#B4C2F4", "#FFFFFF", .86, 1.), ven("#8C9CDC", "#DCE7F8", .82, .97)
    ZLT_ = ven("#FFD36A", "#F2C04A", 1.5, 1.)
    KA, KB, BR, BR2 = ven("#6A6496", "#C9B696"), ven("#4E4A82", "#A8967C"), ven("#2C3266", "#4A5A7E", .6, .8), ven("#3A4280", "#6A7CA2", .6, .85)

    def spice(x, y, z, r_, h, m=None, seg=8, koule=True):
        g.cyl((x, y, z), (x, y, z + h), r_, .01, m or BR, seg)
        if koule:
            g.ball((x, y, z + h + .05), (.07 + r_ * .10,) * 3, ZLT_, 1)
    for dx in (-.95, .95):                                     # Týnský chrám
        x, y, zt = -4.7 + dx, 25., 4.0
        g.box((x, y, zt - 5), (1.05, 1.05, 10), KA).box((x + .53 * (1 if x < 0 else -1), y, zt - 5), (.02, 1.04, 10), KB)
        for zz in (zt - 1.1, zt - 2.6):
            g.box((x, y - .54, zz), (.20, .03, .80), OKN[0]).box((x, y - .56, zz + .55), (1.12, .10, .08), S2)
        g.box((x, y, zt), (1.25, 1.25, .16), KB)
        spice(x, y, zt + .08, .62, 2.5)
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            spice(x + a * .52, y + b * .52, zt + .08, .17, 1.05, BR2, 6), spice(x + a * .30, y + b * .30, zt + 1.05, .11, .85, BR2, 6)
    g.poly([(-5.2, 24.7, .5), (-4.2, 24.7, .5), (-4.2, 24.7, 2.7), (-4.7, 24.7, 3.9), (-5.2, 24.7, 2.7)], KA).ball((-4.7, 24.6, 2.55), (.22, .05, .22), OKN[1], 1)
    x, y, zt = 5.6, 23., 3.1                                    # Staroměstská mostecká věž
    g.box((x, y, zt - 4), (1.9, 1.9, 8), KA).box((x - .96, y, zt - 4), (.02, 1.88, 8), KB).box((x, y, zt), (2.15, 2.15, .18), KB)
    for zz in (zt - .8, zt - 2.2):
        for dx in (-.42, .42):
            g.box((x + dx, y - .97, zz), (.26, .03, .75), OKN[(zz > 2) * 1])
    g.poly([(x - .95, y - .95, zt + .1), (x + .95, y - .95, zt + .1), (x + .35, y - .1, zt + 2.3), (x - .35, y - .1, zt + 2.3)], S1).poly([(x - .95, y + .95, zt + .1), (x - .95, y - .95, zt + .1), (x - .35, y - .1, zt + 2.3), (x - .35, y + .1, zt + 2.3)], S2)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.cyl((x + a * .92, y + b * .92, zt - .3), (x + a * .92, y + b * .92, zt + .9), .22, .22, KA, 8), spice(x + a * .92, y + b * .92, zt + .9, .27, 1.15, BR, 8)
    ME, ME2 = ven("#4A8C9A", "#7CC4A4"), ven("#3A6E86", "#5CA48C")      # svatý Mikuláš na Malé Straně
    x, y = 2.9, 33.
    g.cyl((x, y, 0), (x, y, 3.4), 1.35, 1.35, KA, 14)
    for i in range(14):
        a = 2 * math.pi * (i + .5) / 14
        g.box((x + 1.34 * math.cos(a), y + 1.34 * math.sin(a), 2.6), (.05, .26, 1.0), OKN[1], rz=math.degrees(a))
    rot(g, [(1.5, 0), (1.55, .10), (1.42, .75), (1.02, 1.42), (.45, 1.85), (.40, 1.9), (.40, 2.35), (.50, 2.4), (.36, 2.75), (.06, 3.05), (.03, 3.8), (0, 3.85)], [S1, ME, ME, ME2, KB, KA, KB, ME, ME2, ZLT_, ZLT_], 14, (x, y, 3.4))
    g.box((x + 2.3, y, 2.4), (.95, .95, 5.2), KA).box((x + 2.3, y - .49, 4.3), (.34, .03, .8), OKN[0]), rot(g, [(.62, 0), (.66, .3), (.40, .8), (.24, .9), (.26, 1.2), (.05, 1.7), (.02, 2.6), (0, 2.6)], [S1, ME, ME2, KA, ME, ZLT_, ZLT_], 10, (x + 2.3, y, 5.0))
    u, y = .62, 40.                                            # Hradčany
    KOP = [ven(dal(c, .45), dald(d, .30), .74, .92) for c, d in (("#2E4A7A", "#8CA88C"), ("#34548A", "#A4BC9C"), ("#A4B4EE", "#F4F9FF"))]
    for i in range(150):                                       # stráň pod Hradem: zasněžené stromy
        x, v = q.uniform(-14, 14), q.random()
        z_, r_ = 1.0 + 2.6 * v * math.exp(-(x / 13) ** 4), q.uniform(.38, .66)
        g.ball((x, y - 1.2 - 2.0 * (1 - v), z_), (r_, r_ * .6, r_ * .85), KOP[i % 2], 1).ball((x - .05, y - 1.35 - 2.0 * (1 - v), z_ + r_ * .42), (r_ * .72, r_ * .5, r_ * .42), KOP[2], 1)
    HA, HB, HS, HK = (ven(dal(c, .22), dald(d, .22), e, .96) for c, d, e in (("#C8A46E", "#F4E2BC", .92), ("#8A6E78", "#D2BC98", .8), ("#9CACEC", "#FFFFFF", .86), ("#4E6EA6", "#8CA4C4", .74)))
    for x0, w_, h, zz in ((-5.2, 6.6, 1.55, 3.5), (4.9, 7.0, 1.60, 3.5), (-.2, 3.6, 1.30, 3.5)):
        g.box((x0, y, zz + h / 2 - .4), (w_, 1.6, h + .8), HA).box((x0, y - .84, zz + h + .02), (w_ + .15, .16, .12), HB)
        g.poly([(x0 - w_ / 2 - .1, y - .9, zz + h + .06), (x0 + w_ / 2 + .1, y - .9, zz + h + .06), (x0 + w_ / 2 - .3, y, zz + h + .80), (x0 - w_ / 2 + .3, y, zz + h + .80)], HS)
        n = round(w_ / .42)
        for i in range(n):
            for j in range(3):
                g.box((x0 + w_ * ((i + .5) / n - .5), y - .82, zz + .22 + .46 * j), (.17, .04, .27), OKN[(i * 5 + j) % 3] if (i * 7 + j * 3) % 5 else HB)
            if i % 3 == 1:
                g.box((x0 + w_ * ((i + .5) / n - .5), y - .55, zz + h + .42), (.22, .4, .36), HA).box((x0 + w_ * ((i + .5) / n - .5), y - .76, zz + h + .42), (.12, .02, .18), OKN[0])
    x, zz, yy = .5, 3.9, y + 1.6                                 # katedrála svatého Víta
    g.box((x + 1.2, yy, zz + 1.5), (5.4, 1.5, 3.4), HA).poly([(x - 1.5, yy - .8, zz + 3.2), (x + 3.9, yy - .8, zz + 3.2), (x + 3.7, yy, zz + 4.4), (x - 1.3, yy, zz + 4.4)], HS)
    for i in range(11):
        xx = x - 1.25 + .49 * i
        g.poly([(xx - .13, yy - .78, zz + 1.5), (xx + .13, yy - .78, zz + 1.5), (xx + .13, yy - .78, zz + 2.6), (xx, yy - .78, zz + 2.9), (xx - .13, yy - .78, zz + 2.6)], OKN[i % 2]).box((xx + .245, yy - .95, zz + 1.7), (.08, .40, 3.0), HB), spice(xx + .245, yy - 1.05, zz + 3.2, .10, .62, HB, 5, False)
    g.box((x, yy - .5, zz + 2.6), (1.05, 1.05, 5.4), HA)
    for h in (1.9, 3.4, 5.2):
        g.box((x, yy - .5, zz + h), (1.18, 1.18, .10), HB)
    g.poly([(x - .22, yy - 1.04, zz + 3.6), (x + .22, yy - 1.04, zz + 3.6), (x + .22, yy - 1.04, zz + 4.5), (x, yy - 1.04, zz + 4.85), (x - .22, yy - 1.04, zz + 4.5)], OKN[0]).ball((x, yy - 1.04, zz + 2.65), (.30, .04, .30), OKN[1], 1)
    rot(g, [(.66, 0), (.70, .28), (.46, .62), (.30, .72), (.32, 1.0), (.40, 1.08), (.24, 1.36), (.12, 1.44), (.03, 2.2), (0, 2.2)], [HS, HK, HK, HA, HK, HK, HK, ZLT_, ZLT_], 9, (x, yy - .5, zz + 5.3))
    for dx in (3.35, 4.25):
        g.box((x + dx, yy - .3, zz + 2.3), (.72, .72, 4.6), HA).box((x + dx, yy - .68, zz + 3.7), (.24, .03, .95), OKN[0]).box((x + dx, yy - .3, zz + 4.6), (.82, .82, .10), HB), spice(x + dx, yy - .3, zz + 4.65, .46, 2.3, HK)
        for a, b in ((-1, -1), (1, -1)):
            spice(x + dx + a * .34, yy - .3 + b * .34, zz + 4.65, .12, .9, HK, 5, False)
    for dx in (-6.4, -5.7):                                    # bílé věže svatého Jiří
        g.box((x + dx, yy - .2, zz + 1.7), (.52, .52, 3.6), ven("#B4B0D0", "#FFF6E6", .84, 1.)), spice(x + dx, yy - .2, zz + 3.5, .36, 1.0, HK), g.box((x + dx, yy - .48, zz + 2.7), (.18, .03, .5), OKN[1])
    x, y, zz = -11.5, 44., 5.2                                   # Petřín s rozhlednou
    for i in range(70):
        a, v = q.uniform(-1, 1), q.random()
        r_ = q.uniform(.5, .9)
        g.ball((x + 6 * a, y - 1.5 * v, 1.2 + (zz - 1.6) * (1 - a * a) * (1 - .5 * v)), (r_, r_ * .6, r_ * .8), KOP[i % 3], 1)
    for i in range(7):
        a, b, s_ = i / 7, (i + 1) / 7, lambda w_: .85 * (1 - w_) ** 1.7 + .13
        for sg in (-1, 1):
            g.cyl((x + sg * s_(a), y - 2, zz + 5 * a), (x + sg * s_(b), y - 2, zz + 5 * b), .055, .055, HB, 4).cyl((x + sg * s_(a), y - 2, zz + 5 * a), (x - sg * s_(b), y - 2, zz + 5 * b), .035, .035, HB, 3)
    g.box((x, y - 2, zz + 5.1), (.62, .62, .5), OKN[0]).cyl((x, y - 2, zz + 5.3), (x, y - 2, zz + 6.2), .10, .02, HB, 5).ball((x, y - 2, zz + 6.3), (.13,) * 3, ven("#FF4A3A", "#E8402E", 2.6, 1.), 1)
    o = g.done()
    o.visible_shadow = o.visible_diffuse = False
    return o


KOURI = [Obj(f"M_dym{i}").ball((0, 0, 0), (.30, .16, .24), ven("#7884C8", "#F2F7FF", .62, .95), 1).ball((-.22, .02, -.06), (.20, .14, .17), ven("#6A76BC", "#DDE8F8", .62, .92), 1).ball((.22, .02, -.05), (.22, .14, .18), ven("#8490D2", "#FFFFFF", .62, .95), 1).done() for i in range(12)]
for o in KOURI:
    o.visible_shadow = o.visible_diffuse = False


def kouri_se(t):
    """Komíny nad městem dýmají."""
    for i, o in enumerate(KOURI):
        x, y, z = ((-2.3, 9.8, .2), (1.6, 15., 1.6), (3.0, 9.6, .1))[i % 3]
        u = (t * .13 + (i // 3) / 4 + (i % 3) * .11) % 1
        s_ = (.45 + 1.5 * u) * min(1, u * 9) * min(1, (1 - u) * 3.2) + .001
        o.matrix_world = T(x + .9 * u ** 1.4 + .10 * math.sin(t * 1.3 + i), y, z + 2.6 * u) @ zv(s_)


KRAJINY = dict(noc=z_noc, kiribati=z_kiribati, samoa=z_samoa, tokio=z_tokio, dubaj=z_dubaj, londyn=z_londyn, azory=z_azory, tallinn=z_tallinn, mexiko=z_mexiko)
