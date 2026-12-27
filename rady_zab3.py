"""Rada 4 (tagy: dílna na visačky) a rada 5 (kolik videí denně: pekárna)."""
from rady_zab2 import *          # noqa: F401,F403

pad = lambda u, g=9.8: .5 * g * u * u


def citacv(n, popis="zhlédnutí", **kw):
    kresli("citacv", "pocitadlo", cislo=n, popis=popis, w_=900, h=376, **kw)


# 41 Čtvrtá věc jsou tagy.
@zaber("visacky", Z(41) - .05, Z(42) - .1, ((-.55, -4.2, 1.55), (-.15, 1.3, 1.66), 45), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, 0, 1.4), 8))
def t4a(t):
    z = S(41, "tagy") - .15
    u = pop(t, z)
    s_ = .56 + .14 * min(u, 1)
    if u > .02:
        dej(VISACKA(0, "TAGY", "c", .30), T((-.50, -.575, 1.04)) @ R4(4, 0, 4 * dozniva(t, z, 1., 3, 8)) @ zv(.96 * u))
    hraj(J, mluv(J, t, -.12, .02, 2, [(-1, "vyklad", {}), (z - .1, "drz", dict(vys=1.06, pred=.36, sirka=.46))], pohled="kam", nalada=.8))
    hraj(A, cici(t, (.86, -.12, 0), -16, Usmev=.6))


# 42 To jsou slova, která vyplníš při nahrávání a která divák nevidí.
@zaber("visacky", Z(42) - .1, Z(43) - .1, ((-.35, -3.7, 1.55), (.05, .3, 1.22), 40), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, .0, 1.2), 5))
def t4b(t):
    a, b = S(42, "vyplníš"), S(42, "divák")
    M_ = T((-.12, .25, 0)) @ R4(-62)
    for o in KASARNA():
        dej(o, M_)
    kresli("vid", "foto", jm="prani", w_=492, h=864)
    for i, (z, tx, c) in enumerate(((a - .2, "KOČKA", "c"), (a + .45, "SKŘÍŇ", "h"), (a + 1.1, "LEGRACE", "m"))):
        q = pop(t, z)
        if q > .02:
            dej(VISACKA(20 + i, tx, c, .115, .0008), T(M_ @ V((.475, .02, 1.72 - .36 * i))) @ R4(0, 0, 7 + 14 * dozniva(t, z, 1., 2.2, 7)) @ zv(q))
    hraj(J, mluv(J, t, 1.42, .30, -22, [(-1, "vyklad", {}), (a - .3, "ukaz", dict(na=(.6, -.1, 1.72), strana="R")), (a + .35, "ukaz", dict(na=(.6, -.1, 1.38), strana="R")), (a + 1.0, "ukaz", dict(na=(.6, -.1, 1.02), strana="R")), (b - .1, "ukaz", dict(na=(-1.4, -.2, 1.0), strana="R"))], pohled=lambda t: "kam" if t < a - .4 or b - .5 < t else (.5, -.1, 1.4), nalada=.6))
    for i, (x, y, q) in enumerate(((-1.35, -.32, 0), (-1.72, .22, 1.7), (-1.10, -.82, 3.1))):      # diváci vidí jen obraz
        kde.set3(i, (x, y, .07 * abs(math.sin(4 * t + q)) * (t < b)), 62 - 14 * i + (24 * kolo(t, 12) if t > b + .3 else 0))
    kde.hotovo(3)
    for i, x in enumerate((-1.35, -1.72)):
        if t > S(42, "nevidí") - .15:
            dej(OTAZNIK(i), T((x, (-.32, .22)[i], 1.22)) @ R4(0, 0, 8 * kolo(t, 12)) @ zv(pop(t, S(42, "nevidí") - .15 + .12 * i) * .8))


class Kde:
    """Postupné rozmístění velkých figurek."""

    def __init__(self):
        self.f, self.L = None, []

    def set3(self, i, p, yaw, m=2.7):
        self.L.append((p, yaw, m))

    def hotovo(self, n=0):
        self.f = self.f or Figurky("hoste", 24, sm=5)
        L, self.L = self.L, []
        P = np.zeros((24, 3))
        y, m = np.zeros(24), np.zeros(24)
        for i, (p, a, b) in enumerate(L[:24]):
            P[i], y[i], m[i] = p, a, b
        self.f.set(P, y, m)


kde = Kde()


@cache
def OTAZNIK(i=0, tx="?"):
    return vlastni(cislice(f"otaznik{i}", tx, .42, CERVENA, .035))


# 43 Dan má tagy rozdělené na tři druhy a od každého dává tři nebo čtyři.
@zaber("visacky", Z(43) - .1, Z(44) - .1, ((2.35, -1.9, 1.62), (2.95, 2.2, 1.36), 42), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((2.9, 1.9, 1.4), 6), bez=("kartoteka",))
def t4c(t):
    a, b = S(43, "tři") - .2, S(43, "tři", 1) - .1
    for i in range(3):
        M_ = T((2.55 + i * .62, 2.45, 0)) @ zv(1.42, 1.0, 1.10)
        z = a + i * .34
        v = float(k(t, (z, 0.), (z + .28, .46, "o")))
        for n, o in KART(i).items():
            dej(o, M_ @ T((0, -v if n == "z1" else 0, 0)))
        dej(VISACKA(20 + i, ("PŘESNÉ", "TÉMA", "OBECNÉ")[i], "b", .088), T((2.55 + i * .62 - (.21, .16, .21)[i], 2.03 - v, 1.40)) @ zv(max(.01, pop(t, z + .1))))
        for j in range(4 if i == 1 else 3):                         # z každé zásuvky vyskočí tři nebo čtyři visačky
            u = t - b - .10 * j - .16 * i
            if u > 0:
                h = min(1., u / .30)
                dej(VISACKA(30 + i * 4 + j, "tag", "mch"[i], .062), T((2.47 + i * .62 + .05 * (j - 1), 2.20 - v - .03 * j, 1.42 + (.20 + .11 * j) * (1 - (1 - h) ** 2) - .03 * math.sin(min(u, 1.2) * 9) * math.exp(-3 * u))) @ R4(0, 0, -14 + 9 * j))
    hraj(D, mluv(D, t, 1.62, 1.62, 18, [(-1, "bok", {}), (a - .1, "ukaz", dict(na=(3.0, 1.9, 1.35), strana="L")), (b - .1, "vyklad", {})], pohled=lambda t: "kam" if t < a - .2 or t > b else (3.0, 1.9, 1.3), nalada=.7))


# 44–45 První přesně popisují, co ve videu je. … animovaná kočka, vtipná kočka a kočka padá ze skříně.
@zaber("visacky", Z(44) - .1, Z(46) - .1, ((.28, -3.15, 1.22), (.18, .3, .98), 38), k2=((1.0, 0, 0), (1.09, .01, -.01)), ost=((0, 0, .9), 3.6))
def t4d(t):
    st = STOLEK()
    dej(st, T((.62, .0, 0)))
    H = .74
    z = [S(45, "animovaná") - .1, S(45, "vtipná") - .1, S(45, "kočka", 3) - .1]
    n = sum(t > q for q in z)
    hraj(A, cici(t, (.62, .02, H), -8, krk=(-26 if t < z[0] + .8 else 22 if t < z[1] + .9 else 0, -10 if n < 3 else 6, 0), Udiv=.5 * (n > 0), Privrene=.55 * (n == 3 and t > z[2] + .6), usi=-20 * (n == 3)))
    for i, (tx, c, x, zz, ry) in enumerate((("animovaná\nkočka", "m", -.06, H + .32, 7), ("vtipná\nkočka", "h", .76, H + .40, -9), ("kočka padá\nze skříně", "c", .32, H - .07, 3))):
        u = (t - z[i]) / .22                                        # přiletí a plácne se na kočku
        if u > 0:
            q = min(1., u)
            p = V((x, -.43 if i == 2 else -.30, zz)).lerp(V((x + (.9 if i == 1 else -.9), -1.0, zz + .7)), (1 - q) ** 2)
            dej(VISACKA(50 + i, tx, c, .082), T(p) @ R4(0, 0, ry + (1 - q) * 160 + 10 * dozniva(t, z[i] + .22, 1., 3, 9)))
    hraj(J, mluv(J, t, -.52, .16, 14, [(-1, "prst", dict(strana="R")), (S(45, "mojí") - .1, "ukaz", dict(na=(.55, .0, 1.02), strana="L")), (z[2] + .3, "krc", {})], pohled=lambda t: "kam" if t < S(45, "mojí") - .2 or z[0] - .3 < t < z[0] + .2 or t > z[2] + .2 else (.6, 0, .95), nalada=.8))
    if t > S(45, "padá") - .1:                                      # jak by to vypadalo: jen tužkou
        dej(NACRT(), T((.92, .9, 1.80)) @ R4(0, 0, -4) @ zv(pop(t, S(45, "padá") - .1)))


@cache
def STOLEK():
    o = Obj("stolek")
    o.cyl((0, 0, .70), (0, 0, .74), .36, .36, VCE, 20), o.cyl((0, 0, 0), (0, 0, .70), .05, .045, VHO, 9), o.cyl((0, 0, 0), (0, 0, .05), .26, .20, VHO, 16)
    return vlastni(pevne(o.done()))


@cache
def NACRT():
    """Náčrtek: skříň a padající kočka (panáček z čar)."""
    o = Obj("nacrt")
    o.box((0, .02, 0), (.86, .03, .62), PAPIR2)
    a = pevne(o.done(.01))
    C = lambda i, B, r_=.008: trubka(f"nacrt{i}", [(x, -.004, z) for x, z in B], r_, CERNA)
    L = [C(0, [(-.34, -.24), (-.34, .22), (-.10, .22), (-.10, -.24), (-.34, -.24)]), C(1, [(-.22, .22), (-.22, -.24)], .005), C(2, [(-.40, -.24), (.38, -.24)])]
    L += [C(3, [(.12 + .085 * math.cos(u * .5236), .0 + .06 * math.sin(u * .5236)) for u in range(13)]), C(4, [(.05, .05), (.045, .12), (.09, .06)]), C(5, [(.15, .06), (.19, .12), (.19, .04)]), C(6, [(.04, -.03), (-.01, -.09)]), C(7, [(.10, -.055), (.08, -.12)]), C(8, [(.16, -.05), (.18, -.12)]), C(9, [(.20, .0), (.27, .05), (.25, .12)])]
    L += [C(10 + i, [(.06 + .06 * i, .17), (.06 + .06 * i, .25)], .004) for i in range(3)]
    return vlastni(spoj_do(a, *L))


# 46 Druhé jsou podle tématu, tam by bylo animace, zvířata a humor.
@zaber("visacky", Z(46) - .1, Z(47) - .1, ((-.45, -3.6, 1.52), (.0, .8, 1.46), 42), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, .4, 1.5), 5))
def t4e(t):
    dej(SNURA(), Z4)
    z = [S(46, "animace") - .12, S(46, "zvířata") - .12, S(46, "humor") - .12]
    for i, (tx, c, x) in enumerate((("animace", "m", -1.78), ("zvířata", "h", -.74), ("humor", "c", .30))):
        q = pop(t, z[i])
        if q > .02:
            zz = 2.24 - .14 * math.sin(math.pi * (x + 2.3) / 3.7)
            dej(VISACKA(60 + i, tx, c, .155), T((x, .70, zz - .20)) @ R4(0, 0, 5 * dozniva(t, z[i], 1., 1.6, 6)) @ zv(q)), dej(KOLICEK(i), T((x + .05, .72, zz - .04)))
    hraj(J, mluv(J, t, 1.38, .10, -12, [(-1, "prst", dict(strana="R")), (z[0] - .1, "ukaz", dict(na=(-1.3, .7, 1.95), strana="R")), (z[1] - .1, "ukaz", dict(na=(-.3, .7, 1.95), strana="R")), (z[2] - .1, "ukaz", dict(na=(.5, .7, 1.95), strana="R"))], pohled=lambda t: "kam" if t < z[0] - .1 or t > z[2] + .35 else (-1.0, .7, 1.9), nalada=.8))
    hraj(A, cici(t, (-.80, .42, 0), 14, krk=(0, -26 if t > z[0] else 0, 0), Zornice=.9))


@cache
def SNURA():
    B = [(-2.36, .74, 3.4)] + [(-2.3 + i * .37, .74, 2.26 - .15 * math.sin(math.pi * i / 10)) for i in range(11)] + [(1.46, .74, 3.4)]
    return vlastni(trubka("snura", B, .010, VKR))


@cache
def KOLICEK(i):
    o = Obj(f"kolicek{i}")
    o.box((0, 0, -.03), (.035, .045, .15), DREVO3)
    return vlastni(pevne(o.done(.006)))


# 47 A třetí jsou úplně obecné, třeba viral nebo for you.
@zaber("visacky", Z(47) - .1, Z(48) - .1, ((.05, -3.3, 1.12), (.0, .2, 1.02), 41), k2=((1.0, 0, 0), (1.10, 0, .02)), ost=((0, 0, .6), 3.8))
def t4f(t):
    a = S(47, "viral") - .35
    do = E(47) + .1
    n, g = 75, random.Random(4)
    for j in range(2):
        L = []
        for i in range(n):
            z0 = a + (do - a) * (i + .5 * j) / n * (.85) + (.35 if j else 0)
            h1 = (i / n)                                            # čím později, tím výš a blíž ke středu
            rr, u_ = (.78 - .42 * h1) * math.sqrt(g.random()) + .10, g.uniform(0, 6.28)
            x, y = rr * math.cos(u_), rr * math.sin(u_) * .8 - .02
            if y < 0 and abs(x) < .12:
                x += .16
            zf = .03 + .50 * h1 * max(0., 1 - rr / .95)
            sp, kl, na = g.uniform(0, 360), g.uniform(-28, 28), g.uniform(200, 500)
            u = t - z0
            if u < 0:
                continue
            d = 2.36 - pad(u, 6.5)
            if d > zf:
                L.append(T((x * min(1, u / .5), y * min(1, u / .5), d)) @ R4(sp + na * u, na * u * .7, 0) @ T((-.2, 0, 0)))
            else:
                L.append(T((x, y, zf)) @ R4(sp, -90 + kl, 0) @ T((-.2, 0, 0)))
        ROJ_VIS(j).set(L)
    v = float(k(t, (Z(47) + .2, 1.2), (a - .2, 0., "s")))
    dej(TRYCHTYR(), T((0, 0, 2.30 + v)))
    kr = w(t, a + .3)
    hraj(A, cici(t, (0, 0, 0), 0, krk=(8 * kolo(t, 24) * (1 - kr), -28 * w(t, a - .7, a + 1.0), 0), Udiv=.9 * w(t, a, a + 1.4), Privrene=.6 * w(t, a + 1.7), usi=-30 * w(t, a + 1.7), Zornice=.8))
    hraj(J, mluv(J, t, -1.25, .10, 20, [(-1, "krc", {}), (S(47, "třeba") - .2, "ukaz", dict(na=(0, 0, 2.7), strana="L")), (a + 1.2, "celo", {})], pohled=lambda t: "kam" if t < S(47, "třeba") - .2 else (0, 0, 2.4) if t < a + .6 else (0, 0, .5), nalada=.2))


# 48 Dan slibuje, že ti s tím zhlédnutí vyletí nahoru.
BALP = [(-.24, .05, 1.02), (.0, .10, 1.22), (.25, .02, 1.04), (-.12, -.10, 1.30), (.14, -.08, 1.36)]


def kosik(t, h, kyv, prask=(), Akce={}):
    """Kočka v krabici pod balónky; h = výška krabice, prask = časy prasknutí."""
    M_ = T((.42, .10, h)) @ R4(0, 0, kyv)
    dej(rekv("krabice", 1), M_ @ zv(1.0))
    hraj(A, dict(cici(t, tuple(M_ @ V((0, .02, .10))), 0, **Akce), roll=0))
    for i, p in enumerate(BALP):
        u = t - prask[i] if prask else -1
        P = M_ @ V((p[0] * 1.35, p[1], p[2] + .10 + .02 * math.sin(i)))
        if u < 0:
            dej(BALONEK(i), T(P) @ R4(0, 0, p[0] * 40)), mezi(SPAG(i), M_ @ V((.18 if p[0] > 0 else -.18, .0, .40)), P)
        elif u < .13:
            dej(PRASK(i), T(P + V((0, 0, .24))) @ zv(.5 + 4 * u))
    return M_


SPAG = cache(lambda i: tyc(f"spag{i}", .006, VKR, 4))


@cache
def PRASK(i):
    o = Obj(f"prask{i}")
    for a in range(10):
        u = a * .628
        o.cyl((.12 * math.cos(u), 0, .12 * math.sin(u)), (.34 * math.cos(u), 0, .34 * math.sin(u)), .022, .004, S_TEPLE, 4)
    return vlastni(pevne(o.done()))


def vyska(t):
    a = S(48, "zhlédnutí") - .3
    return float(k(t, (a, 0.), (E(48) + .3, 1.12, "s"))) + .05 * math.sin((t - a) * 3) * w(t, a + 1.2)


@zaber("visacky", Z(48) - .1, Z(49) - .1, ((-.25, -4.1, 1.45), (.52, .8, 1.58), 45), k2=((1.0, 0, 0), (1.05, 0, .01)), ost=((.4, .1, 1.4), 6))
def t4g(t):
    a = S(48, "zhlédnutí") - .3
    kosik(t, .03 + vyska(t), 3 * math.sin(t * 2.2) * w(t, a), Akce=dict(Udiv=.5 * w(t, a, a + 1.), Usmev=.8 * w(t, a + 1.)))
    for i, (tx, c) in enumerate((("viral", "c"), ("for you", "m"))):
        dej(VISACKA(70 + i, tx, c, .075), T((.42 - .16 + .2 * i, -.23, .03 + vyska(t) + .33 - .14 * i)) @ R4(0, 0, 6 - 9 * i))
    citacv(int(883 * (1 + 240 * w(t, a, 99, 2.2) ** 2)))
    hraj(D, mluv(D, t, -.95, .0, 14, [(-1, "sem", {}), (a - .1, "ukaz", dict(na=(.3, .1, 2.4), strana="L")), (a + 1.3, "jasot", {})], pohled=lambda t: "kam" if t < a else (.4, .1, .7 + vyska(t)), nalada=1.))


# 49a Jenže když si otevřeš nápovědu YouTube, zjistíš,
@zaber("visacky", Z(49) - .1, S(49, "že") - .06, ((-.62, -2.6, 1.48), (-.72, .3, 1.38), 36), k2=((1.0, 0, 0), (1.09, 0, 0)), ost=((-.7, -.2, 1.4), 2.9))
def t4h1(t):
    a = S(49, "otevřeš") - .1
    x, y = -.78, .0
    M_ = T((x + .01, y - .40, 1.08)) @ R4(4, -56) @ zv(.82)
    dej(KN_ZAV() if t < a else KN_OTEV(), M_)
    if a + .5 < t < a + .85:
        dej(KN_LIST(), M_ @ R4(0, 0, -170 * (t - a - .5) / .35))
    hraj(M, mluv(M, t, x, y, 4, [(-1, "drz", dict(vys=1.07, pred=.32, sirka=.29))], pohled=lambda t: "kam" if t < a - .1 else (x + .05, y - 1.25, 1.17) if t < S(49, "zjistíš") else "kam", nalada=.2, tvar=dict(Privrene=.5 * (a - .1 < t < S(49, "zjistíš")), OboNahoru=.4 * w(t, S(49, "zjistíš")))))
    ROBOT().poza(.12, .75, -26, 0, hlava=(-6, 10, 0), L=(16, 6), R=(16, -6), m=1.1)


# 49b že od tagů moc čekat nemáš.
@zaber("visacky", S(49, "že") - .06, Z(50) - .1, ((-.25, -4.1, 1.45), (.45, .8, 1.48), 45), k2=((1.0, 0, 0), (1.05, 0, -.01)), ost=((.4, .1, 1.4), 6), trhni=((E(49) + .62, .022),))
def t4h2(t):
    P = [S(49, "od") + .05, S(49, "tagů") + .02, S(49, "moc"), S(49, "čekat"), S(49, "nemáš") - .02]
    H = 1.17
    zd = P[4]
    u = t - zd
    if u < 0:
        h, ky = H - .10 * sum(t > p for p in P[:4]) * .9, 3 * math.sin(t * 2.2) + sum(8 * dozniva(t, p, 1., 2.4, 8) * (-1) ** i for i, p in enumerate(P[:4]) if t > p)
    else:
        h, ky = max(0., H - .36 - pad(u)), 0.
        tl = math.sqrt(2 * (H - .36) / 9.8)
        if u > tl:
            h = .10 * abs(math.sin((u - tl) * 9)) * math.exp(-5 * (u - tl))
    kosik(t, .03 + h, ky, P, Akce=dict(Udiv=1. * w(t, P[0]), Zornice=1., Privrene=.65 * w(t, zd + .8), usi=-24 * w(t, zd)))
    citacv(int(883 + 212000 * (1 - w(t, P[0], 99, 1.4))))
    hraj(M, mluv(M, t, -.92, .02, 18, [(-1, "drz", dict(vys=1.10, pred=.36)), (P[0] - .2, "ukaz", dict(na=(.2, .1, 2.3), strana="L")), (zd + .35, "krc", {})], pohled=lambda t: (.4, .1, 1.2 + .6 * h) if t < zd + .3 else "kam", nalada=.2))
    if t > zd - .1:
        dej(rekv("stativ", 1), T((-2.05, .45, 0)) @ R4(160)), dej(rekv("kamera", 1), T((-2.05, .45, 1.20)) @ R4(160))


# 50 Pomůžou ti hlavně u slov, ve kterých lidé dělají chyby.
@zaber("visacky", Z(50) - .1, Z(51) - .1, ((.0, -3.5, 1.42), (.10, .4, 1.22), 40), k2=((1.0, 0, 0), (1.07, .01, 0)), ost=((0, .1, 1.2), 4.4))
def t4i(t):
    a = S(50, "slov") - .3
    ROBOT().poza(1.42, .55, -24, 0, hlava=(8 + 8 * kolo(t, 24), 4, 0), L=(20, 6), R=(62 + 14 * kolo(t, 12) * (t > a + .8), -14), m=1.1)
    dej(rekv("krabice", 2), T((.72, .02, 0)) @ R4(0) @ zv(1.45)), dej(VISACKA(80, "KOČKA", "c", .125), T((.72 - .30, -.47, .36)))
    for i, (tx, c, d) in enumerate((("kocka", "h", .20), ("kočga", "b", .20), ("kočzka", "k", .24))):
        z = a + i * .34                                             # visačky s chybou vyskočí, pak skočí do správné krabice
        q = pop(t, z)
        if q < .02:
            continue
        P1 = V((-.42 + .04 * i, -.05, 1.74 - .30 * i))
        z2 = S(50, "chyby") - .35 + .22 * i
        p = V(oblouk(t, z2, z2 + .40, tuple(P1), (.62, .02, .52))) if t > z2 else P1
        if t > z2 + .40:
            continue
        M_ = T(p) @ R4(0, 0, 4 * dozniva(t, z, 1., 2, 7) + (70 * (t - z2) / .4 if t > z2 else 0))
        dej(VISACKA(81 + i, tx, c, .15), M_ @ zv(q))
        if t > z + .5 and t < z2:
            dej(VLNKA(i, d), M_ @ T(((.27, .27, .27)[i], -.03, -.10)) @ zv(pop(t, z + .5)))
    hraj(M, mluv(M, t, -1.02, .12, 16, [(-1, "drz", dict(vys=1.05, pred=.30, sirka=.29)), (a - .1, "ukaz", dict(na=(-.1, -.1, 1.5), strana="L")), (S(50, "chyby") - .3, "vyklad", {})], pohled=lambda t: "kam" if t < a or t > S(50, "dělají") else (.0, -.1, 1.5), nalada=.7))
    if t < a - .02:
        dej(KN_OTEV(), T((-.95, -.26, 1.06)) @ R4(16, -58) @ zv(.76 * pop(t, -9, a - .1)))


# 51 Vyplň je, zabere to minutu, ale čas radši věnuj názvu a začátku videa.
@zaber("visacky", Z(51) - .1, Z(52) - KARTA - .1, ((.10, -4.0, 1.55), (.22, .5, 1.30), 42), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((.2, .1, 1.3), 6), trhni=((S(51, "názvu") + .1, .010), (S(51, "začátku") + .1, .014)))
def t4j(t):
    n, z = S(51, "názvu") + .1, S(51, "začátku") + .1
    a, b, mi = VAHA()
    B = T((.62, .35, 0))
    u = float(k(t, (Z(51) - .1, -13.), (n, -13.), (n + .20, 9., "o"), (n + .45, 5.), (z, 5.), (z + .16, 19., "o"), (z + .42, 15.)))      # kladně = vpravo dolů
    dej(a, B), dej(b, B @ T((0, 0, 1.90)) @ R4(0, 0, u))
    K_ = [B @ T((0, -.07, 1.90)) @ R4(0, 0, u) @ V((x, 0, 0)) for x in (-1.03, 1.03)]
    for i in range(2):
        dej(mi[i], T(K_[i]))
    g = random.Random(2)
    for i in range(6):                                              # pár visaček vlevo; při dopadu vyletí
        P = K_[0] + V((g.uniform(-.18, .10), g.uniform(-.16, .12), -.74 + .012 * i))
        v = t - z - .04
        if v > 0:
            P = P + V((g.uniform(-.7, .4) * v, g.uniform(-.5, .0) * v, 3.6 * v - pad(v)))
            P.z = max(.03, P.z)
        dej(VISACKA(90 + i, "tag", "mchmch"[i], .062), T(P) @ R4(60 * i, -84, 0) @ R4(0, 200 * max(0, min(v, .8)), 0))
    for i, (q, tx, c) in enumerate(((n, "NÁZEV", "c"), (z, "ZAČÁTEK", "m"))):
        if t > q - .32:
            y = K_[1].z - .76 + .29 * i
            dej(KOSTKA(i, tx, c), T((K_[1].x, K_[1].y, y + (0 if t > q else pad(q - t, 14)))))
    if S(51, "zabere") - .1 < t < S(51, "ale") + .1:
        nadpis("popisek", (-.42, .3, 2.02), s="1 minuta", vel=80, mer=pop(t, S(51, "minutu") - .1, S(51, "ale") - .05))
    hraj(J, mluv(J, t, -1.16, .05, 14, [(-1, "ukaz", dict(na=(-.4, .3, 1.2), strana="L")), (S(51, "ale") - .1, "stop", dict(strana="R")), (n - .35, "ukaz", dict(na=(1.6, .3, 1.3), strana="L")), (z + .45, "siroko", {})], pohled=lambda t: (-.4, .3, 1.3) if t < S(51, "zabere") else "kam" if t < n - .3 or t > z + .4 else (1.6, .3, 1.2), nalada=.8))


# ============================================================================ RADA 5
# 52–53 Pátá věc tě možná překvapí. Můžeš nahrávat i moc videí.
@zaber("pekarna", Z(52) - .05, Z(54) - .1, ((-.55, -4.2, 1.52), (-.12, 1.3, 1.62), 45), k2=((1.0, 0, 0), (1.10, .0, 0)), ost=((.1, 0, 1.3), 8))
def t5a(t):
    z = S(52, "překvapí") + .1
    a = S(53, "moc") - .1
    dej(PODST(), T((.72, .0, 0)))
    H, L = .80, []
    for lay, n in enumerate((5, 3, 1)):                             # pyramida koláčků, při „moc“ ještě poskočí
        for i in range(n):
            u = 6.283 * i / n
            rr = (.27, .15, 0)[lay]
            L.append((rr * math.cos(u), rr * math.sin(u), H + .03 + lay * .235))
    for i, p in enumerate(L):
        dej(KOLACEK(i % 5) if i < 5 else KOL2(i), T((.72 + p[0], p[1], p[2] + .07 * abs(math.sin((t - a) * 9 - i * .5)) * w(t, a, a + .9))) @ zv(.95))
    h = float(k(t, (z, 0.), (z + .28, .95, "o")))
    if t < z + .30:
        dej(POKLOP(), T((.72 - .5 * h * h, 0, H + .03 + h)) @ R4(0, 0, -50 * h) @ zv(1.0, 1.0, 1.38))
    hraj(J, mluv(J, t, -.22, .0, 8, [(-1, "sem", {}), (z - .5, "bez", dict(L=(.62, -.08, 1.42), Ld=(.7, -.2, .2), Lp=(0, 0, -1), pest=(50, 20))), (z, "bez", dict(L=(.38, -.14, 1.86), Ld=(.2, -.1, 1), pest=(40, 20))), (z + .5, "siroko", {}), (a, "jasot", {}), (a + .9, "vyklad", {})], pohled=lambda t: "kam" if t < z - .4 or t > z + .5 else (.7, 0, 1.2), nalada=.9, tvar=dict(Udiv=.4 * w(t, z, z + .7))))
    hraj(A, cici(t, (1.42, -.10, 0), -34, krk=(10, -24, 0), Udiv=.8 * w(t, z, z + 1.2), Zornice=.6 + .4 * w(t, z)))


@cache
def KOL2(i):
    o = KOLACEK(i % 5).copy()
    o.name = f"kol2_{i}"
    sc.collection.objects.link(o)
    return vlastni(o)


@cache
def PODST():
    o = Obj("podst")
    o.cyl((0, 0, 0), (0, 0, .06), .34, .30, PP2, 18), o.cyl((0, 0, .06), (0, 0, .74), .12, .10, PC, 12), o.cyl((0, 0, .74), (0, 0, .80), .46, .48, PR2, 20), o.cyl((0, 0, .795), (0, 0, .81), .45, .45, PC, 20)
    return vlastni(pevne(o.done()))


@cache
def PULT_DNI():
    """Dlouhý pult se sedmi talířky, na každém den v týdnu."""
    o = Obj("pult_dni")
    for i in range(14):
        o.box((-1.69 + i * .26, 0, .43), (.255, .62, .86), PP if i % 2 else PC)
    o.box((0, 0, .89), (3.76, .74, .07), PZ), o.box((0, -.32, .10), (3.7, .04, .20), PP2)
    L = []
    for i, d in enumerate("PO ÚT ST ČT PÁ SO NE".split()):
        x = -1.44 + i * .48
        o.box((x, -.385, .70), (.30, .02, .20), PC), o.cyl((x, -.06, .925), (x, -.06, .945), .10, .17, PC, 14)
        q = text(f"den{i}", d, .13, PR2 if i > 4 else PH, .004)
        q.matrix_world = T((x, -.40, .70))
        L.append(q)
    return vlastni(spoj_do(pevne(o.done(.006)), *L))


# 54 Podle Dana máš ze začátku dávat jedno denně, ne míň, ale ani víc.
@zaber("pekarna", Z(54) - .1, Z(55) - .1, ((.0, -3.5, 1.62), (.0, .6, 1.24), 41), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((0, .2, 1.1), 5), bez=("p_pult",))
def t5b(t):
    a, m_, v = S(54, "jedno") - .35, S(54, "míň") - .15, S(54, "víc") - .2
    B = V((0, .05, 0))
    dej(PULT_DNI(), T(B))
    for i in range(7):
        q = pop(t, a + i * .15)
        if q < .02:
            continue
        x = -1.44 + i * .48
        if i == 1 and t > m_ - .28:                                 # úterní koláček zmizí v tlapce
            u = min(1., (t - m_ + .28) / .26)
            if u < 1:
                dej(KOL2(20 + i), T((x, -.01 - .34 * u, .95 - .30 * u)) @ zv(q))
            continue
        dej(KOL2(20 + i), T((x, -.01, .95)) @ zv(q))
        if i == 4:
            for j in range(3):
                p = pop(t, v + .09 * j)
                if p > .02:
                    dej(KOL2(30 + j), T((x + (-.13, .13, 0)[j], -.02 - .03 * (j == 2), (1.0, 1.0, 1.28)[j] + pad(max(0, .09 - (t - v - .09 * j))) * 0)) @ R4(0, 0, (-14, 14, 6)[j]) @ zv(.9 * p))
    if t > m_ - .55:                                                # tlapka zespodu
        h = float(k(t, (m_ - .55, 0.), (m_ - .30, .50, "o"), (m_ - .02, .0, "i")))
        if h > .01:
            dej(TLAPKA(), T((-.96, -.30, .56 + h)) @ R4(0, 16))
    for i, z in ((1, m_), (4, v + .28)):
        if t > z:
            dej(ZNACKA(i, False), T((-1.44 + i * .48, -.10, (1.18, 1.74)[i == 4])) @ zv(pop(t, z) * .9))
    hraj(D, mluv(D, t, .28, .62, 0, [(-1, "bez", dict(L=(.72, .22, 1.02), R=(-.20, .22, 1.02), Ld=(.2, -1, -.1), Rd=(-.2, -1, -.1), pest=(10, 10))), (a - .05, "ukaz", dict(na=(-1.2, .0, 1.1), strana="R")), (a + .5, "ukaz", dict(na=(.0, .0, 1.1), strana="R")), (S(54, "denně"), "prst", dict(strana="R")), (v - .1, "stop", dict(strana="R"))], pohled=lambda t: "kam" if t < a or a + 1.1 < t < m_ - .3 or t > v + .5 else (-1.0, 0, 1.0) if t < v - .1 else (.48, 0, 1.2), nalada=.6, tvar=dict(Udiv=.6 * w(t, m_, m_ + .5))))


@cache
def TLAPKA():
    """Kočičí tlapka (jen packa pro gag zpod pultu)."""
    o = Obj("tlapka")
    h = mat("tl_hneda", "#4A3024", .9)
    o.cyl((0, 0, -.6), (0, 0, 0), .055, .062, h, 9), o.ball((0, -.01, .02), (.082, .075, .075), h, 1)
    for x in (-.05, 0, .05):
        o.ball((x, -.045, .065), (.030,) * 3, h, 1)
    return vlastni(pevne(o.done()))


# 55 Když jich tam za den hodíš pět, YouTube musí pro každé hledat diváky.
@zaber("pekarna", Z(55) - .1, Z(56) - .1, ((-.25, -4.3, 1.50), (.05, .9, 1.30), 44), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, 0, 1.2), 7))
def t5c(t):
    a, b = S(55, "pět") - .55, S(55, "musí") - .1
    v = max(0., t - b)
    x = -.25 + (1.35 * math.sin(v * 1.55) if t > b else 0)          # číšník pobíhá od jednoho k druhému
    yaw = 62 * math.cos(v * 1.55) if t > b else 0
    kr = 26 * math.sin(v * 13) if t > b else 0
    rb = ROBOT()
    rb.poza(x, .12, yaw * .55, .03 * abs(math.sin(v * 13)), hlava=(28 * math.sin(v * 4.3), 0, 0) if t > b else (0, 6, 0), L=(88, 26), R=(88, -26), nohy=kr, m=1.18, ry=3 * math.sin(v * 13) * (t > b))
    M_ = rb.M
    kam_ = [(-.56, -.62, .56), (.56, -.62, .56), (-.56, -.62, .60 + .36), (.56, -.62, .60 + .36), (0, .0, 1.42)]
    for i, p in enumerate(kam_):                                    # pět talířů: na rukou a na hlavě
        z = a + i * .13
        if t < z:
            continue
        d = pad(max(0, .30 - (t - z)), 12)
        ky = R4(0, 0, 5 * math.sin(v * 13 + i) * (t > b))
        dej(TALIR(i), M_ @ T(p) @ ky @ T((0, 0, d))), dej(KOL2(40 + i), M_ @ T(p) @ ky @ T((0, 0, d + .02)) @ zv(.86))
    if t > b:
        for i in range(3):
            q = (v * .9 + i / 3) % 1
            dej(KAPKA(i), M_ @ T((.36 * (-1) ** i, -.05, 1.15 + .35 * q - .5 * q * q)) @ zv(1 - q))
    for i, (px, py, ya) in enumerate(((-2.05, .10, 40), (2.0, .15, -40), (-2.75, .75, 30), (2.7, .8, -30), (1.35, .95, -10))):      # hosté se dívají jinam
        kde.set3(i, (px, py, 0), ya + 200 * (abs(x - px) < 1.1 and t > b), 2.55)
    kde.hotovo()


@cache
def KAPKA(i):
    o = Obj(f"kapka{i}")
    o.ball((0, 0, 0), (.035, .035, .045), mat("kapka", "#7CCBFF", .3), 1), o.cyl((0, 0, .02), (0, 0, .09), .028, .002, mat("kapka", "#7CCBFF", .3), 7)
    return vlastni(pevne(o.done()))


# 56 A když je jedno dobré a druhé špatné, na to dobré mu prý nezbude čas a nerozjede se ani jedno.
@zaber("pekarna", Z(56) - .1, Z(57) - .1, ((2.0, -3.8, 2.05), (.08, .5, .80), 41), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, -.2, .7), 6), trhni=((S(56, "nerozjede") + .02, .012),))
def t5d(t):
    d, s_, c, k_ = S(56, "dobré") - .15, S(56, "špatné") - .15, S(56, "nezbude") - .1, S(56, "nerozjede")
    dej(DRAHA(), Z4)
    u = max(0., min(t, c + .55) - s_ - .55)
    x2 = -.55 + .42 * (1 - math.exp(-.35 * u))                      # špatné se sotva hne
    n2 = 2.2 * math.sin(t * 17) * (s_ + .5 < t < c + .4)
    for i, (x, y, z) in enumerate(((-.55, -.90, d), (x2, .72, s_))):
        q = pop(t, z)
        if q < .02:
            continue
        M_ = T((x, y, 0)) @ R4(0, 0, n2 if i else 0) @ zv(q)
        dej(VOZIK(i, i == 1), M_)
        if i == 0:
            dej(rekv("dort", 1), M_ @ T((0, 0, .20)) @ zv(1.22)), dej(PLAYT(0), M_ @ T((0, 0, 1.10)))
        else:
            for j, (a, b, r_) in enumerate(((0, 0, 0), (-.16, .06, 12), (.17, -.05, -16))):
                dej(KOL3(j), M_ @ T((a, b, .20)) @ R4(0, 0, r_) @ zv(1.75 if j == 0 else 1.25))
            KOUR().set([T((x2 + .06 * math.sin(i * 2.4 + t * 2), .72, .95 + ((t * .8 + i / 9) % 1) * .8)) @ zv(.05 + .11 * ((t * .8 + i / 9) % 1)) for i in range(9)])
    ROBOT().poza(x2 - .92, .74, 78, 0, hlava=(-14 + (-40 if c < t < k_ + 1. else 0), 6, 0), L=(96, 4), R=(96, -4), nohy=22 * math.sin(t * 15) * (s_ + .5 < t < c + .4), m=1.05, rx=12 * (s_ + .5 < t < c + .4))
    z = c + .5                                                      # čas vypršel
    dej(rekv("stopky"), T((1.98, 1.05, 1.0)) @ R4(8, 0, 7 * math.sin(t * 40) * w(t, z, z + .6)) @ zv(2.0))
    for i, (x, y) in enumerate(((-.55, -.90), (x2, .72))):
        if t > k_ + .15:
            nadpis("popisek", (x + .75, y, .46), s="0 zhlédnutí", vel=62, barva=(255, 108, 96), mer=pop(t, k_ + .15 + .2 * i))
    hraj(D, mluv(D, t, 1.12, 1.35, 6, [(-1, "bok", {}), (d - .1, "ukaz", dict(na=(-.4, -.9, .8), strana="R")), (s_ - .1, "ukaz", dict(na=(x2, .3, .7), strana="R")), (c, "krc", {}), (k_ + .3, "celo", {})], pohled=lambda t: (-.4, -.3, .7) if d < t < c - .5 else "kam", nalada=.2))


@cache
def DRAHA():
    """Závodní dráha se startem a cílem."""
    o = Obj("draha")
    o.box((.55, -.09, .004), (3.9, 2.7, .010), PH)
    for y in (-1.41, -.09, 1.23):
        o.box((.55, y, .010), (3.9, .05, .012), PC)
    for i in range(14):
        for j in range(2):
            o.box((-.02 + j * .09, -1.32 + i * .19, .012), (.09, .19, .012), CERNA if (i + j) % 2 else BILA), o.box((2.20 + j * .09, -1.32 + i * .19, .012), (.09, .19, .012), CERNA if (i + j) % 2 else BILA)
    return vlastni(pevne(o.done()))


@cache
def PLAYT(i):
    a, b = play(f"playt{i}", 0, 0, 0, .20, CERVENA, BILA, .05)
    return vlastni(spoj_do(pevne(a), pevne(b)))


@cache
def KOL3(i):
    o = KOLACEK(0, True).copy()
    o.name = f"kol3_{i}"
    sc.collection.objects.link(o)
    return vlastni(o)


@cache
def KOUR():
    o = Obj("kour_v")
    o.ball((0, 0, 0), (1, 1, 1), mat("kour", "#6E6460", .95), 1)
    return Roj("kour", pevne(o.done()), 9)


# 57 U jednoho denně bys podle něj měl zůstat, dokud nebudeš mít aspoň sto tisíc odběratelů.
@zaber("pekarna", Z(57) - .1, Z(58) - .1, ((-.10, -4.2, 1.55), (.25, .6, 1.30), 43), k2=((1.0, 0, 0), (1.07, .02, .01)), ost=((.3, .1, 1.2), 6))
def t5e(t):
    a, z = S(57, "jednoho"), S(57, "sto") + .1
    X = lambda i: -1.02 + i * .56
    for i in range(6):
        dej(STUPEN(i), T((X(i), .10, 0)))
    dej(rekv("pohar"), T((X(5), .16, 1.32)) @ zv(1.0 + .10 * puls(t, z, .1, .1, .3)))
    n = 6
    T_ = [a + (z - a) * i / 5 for i in range(6)]
    j = max(0, sum(t >= q for q in T_) - 1)
    P = lambda i: V((X(i) - (.12 if i == 5 else 0), .0, (i + 1) * .22 + .02))
    if t < T_[0]:
        p, sk = P(0) + V((-.75, -.05, -.24)), 0
        if t > T_[0] - .30:
            q = (t - T_[0] + .30) / .30
            p = p.lerp(P(0), q) + V((0, 0, .22 * math.sin(math.pi * q)))
    elif j < 5 and t > T_[j + 1] - .30:
        q = (t - T_[j + 1] + .30) / .30
        p = P(j).lerp(P(j + 1), q) + V((0, 0, .22 * math.sin(math.pi * q)))
    else:
        p = P(j)
    vz = abs(p.z - round((p.z - .02) / .22) * .22 - .02) > .03
    hraj(A, dict(kde=tuple(p), yaw=56 if t < z + .3 else 6, akce=("Jump", 14) if vz else ("Sed", 60), Usmev=.8 * w(t, z), Zornice=.8, Mrk=mrk_pravidelne(t, "A"), scale=.86))
    nadpis("popisek", (X(5), .1, 2.02), s="100 000", vel=88, barva=(255, 214, 102), mer=pop(t, z))
    hraj(D, mluv(D, t, -1.90, .35, 24, [(-1, "prst", dict(strana="R")), (S(57, "zůstat"), "ukaz", dict(na=(1.4, .1, 1.6), strana="L")), (z + .5, "jasot", {})], pohled=lambda t: "kam" if t < a + .6 or t > z + .5 else tuple(p + V((0, 0, .3))), nalada=.8))


# 58 Z YouTube zase říkají, že je jim jedno, kolik jich dáš, hlavně ať nejsou odbytá.
@zaber("pekarna", Z(58) - .1, Z(59) - .1, ((.05, -3.4, 1.45), (.12, .4, 1.18), 39), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, .0, 1.1), 4.2), trhni=((S(58, "odbytá") + .42, .014),))
def t5f(t):
    z, x = S(58, "odbytá") - .1, .78
    dej(PODST(), T((x, .0, 0)))
    sk = S(58, "nejsou") - .1
    for i in range(3):                                              # tři křivá patra
        kl = (3, -5, 8)[i] + 5 * math.sin(t * 9 + i) * w(t, sk, z)
        P = V((x + (.02, -.05, .06)[i], 0, .82 + (.0, .21, .40)[i]))
        u = t - z - .10 * (2 - i)
        ry = kl
        if u > 0 and i:
            cx, zem = x + (.0, -.62, .66)[i], (.0, .10, .08)[i]
            d = P.z - pad(u, 9.8)
            P = V((P.x + (cx - P.x) * min(1, u / .42), -.18 * min(1, u / .42), max(zem - .10, d)))
            ry = kl + (150 if i == 2 else -110) * min(1, u / .42)
            if d < zem - .10:
                P.z, ry = .02 + (.0, .10, .09)[i], (0, -90, 180)[i] + (0, -8, 10)[i]
        dej(PATRO(i), T(P) @ R4(0, 0, ry) @ zv(1, 1, 1 if u < 0 or not i else .9))
    q = t - z - .10
    if q > .38:
        DROBKY().set([T((x + (.55 if i % 2 else -.55) + .34 * math.sin(i * 2.4) * min(1, (q - .38) * 5), -.18 + .24 * math.cos(i * 1.9) * min(1, (q - .38) * 5), .02 + .20 * max(0, math.sin(min(1, (q - .38) * 4) * math.pi)))) @ zv(.6 + .5 * (i % 3)) for i in range(20)])
    ot_ = S(58, "říkají")
    hraj(M, mluv(M, t, -.55, .05, 8, [(-1, "drz", dict(vys=1.07, pred=.33, sirka=.29)), (S(58, "jedno") - .1, "krc", {}), (S(58, "hlavně") - .1, "prst", dict(strana="R")), (z + .15, "celo", {})], pohled=lambda t: (-.42, -1.2, 1.17) if t < ot_ - .1 else "kam" if t < z - .2 or t > z + .45 else (x, -.5, 1.34), nalada=.3, tvar=dict(Privrene=.5 * (t < ot_ - .1), Udiv=.7 * w(t, z + .1, z + .9))))
    if t < S(58, "jedno") - .02:
        dej(KN_OTEV(), T((-.50, -.37, 1.08)) @ R4(8, -57) @ zv(.80 * pop(t, -9, S(58, "jedno") - .1)))


@cache
def PATRO(i):
    """Odbyté patro dortu: křivé, s nerovným krémem."""
    o, R_ = Obj(f"patro{i}"), (.36, .28, .20)[i]
    o.cyl((0, 0, 0), (0, 0, .15), R_, R_ * .96, (PH, PR, PP)[i], 14), o.cyl((0, 0, .145), (0, 0, .205), R_ * 1.04, R_ * .94, (PC, PC, PR2)[i], 14)
    g = random.Random(i)
    for a in range(9):
        u = a * .698
        h = g.uniform(.04, .12)
        o.box((R_ * .99 * math.cos(u), R_ * .99 * math.sin(u), .16 - h / 2), (.05, .05, h), (PC, PC, PR2)[i], rz=math.degrees(u))
    if i == 2:
        o.ball((.03, 0, .24), (.05,) * 3, CERVENA, 1)
    return vlastni(pevne(o.done()))


@cache
def DROBKY():
    o = Obj("drobek_v")
    o.box((0, 0, 0), (.045, .04, .035), PH, rz=20)
    return Roj("drobky", pevne(o.done()), 20)


# 59–60 Mně z toho vychází to samé. Radši jedno pořádné než pět rychlých.
@zaber("pekarna", Z(59) - .1, Z(61) - .1, ((.0, -3.7, 1.50), (.0, .5, 1.22), 41), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, 0, 1.2), 5))
def t5g(t):
    a, b = S(60, "jedno") - .2, S(60, "pět") - .2
    dej(PODST(), T((-1.18, .0, 0)) @ zv(1.0))
    u = pop(t, a)
    if u > .02:
        M_ = T((-1.18, 0, .82)) @ zv(1.0 + .5 * (u - 1) if u > 1 else u)
        dej(rekv("dort", 2), M_ @ zv(1.75)), dej(PLAYT(1), M_ @ T((0, 0, 1.24)) @ zv(1.2))
        if t > a + .15:
            TRPYT().set([M_ @ T((.62 * math.cos(i * .9), -.15, .62 + .55 * math.sin(i * .9))) @ zv(.5 + .5 * abs(math.sin(t * 5 + i))) for i in range(7)])
    dej(LAVKA(), T((1.18, .02, 0)))
    for i in range(5):
        q = pop(t, b + .09 * i)
        if q > .02:
            sp = w(t, b + 1.05 + .06 * i, 99, .15)                  # rychlé koláčky se jeden po druhém scvrknou
            dej(KOL3(i + 5), T((.72 + i * .23, .0, .80)) @ R4(0, 0, (-8, 10, -5, 14, -12)[i]) @ zv(q * (1 + .22 * sp), q * (1 + .22 * sp), q * (1 - .42 * sp)))
    hraj(J, mluv(J, t, .0, .08, 0, [(-1, "sem", dict(strana="R")), (a - .1, "ukaz", dict(na=(-1.1, .0, 1.4), strana="R")), (b - .1, "ukaz", dict(na=(1.1, .0, 1.0), strana="L")), (b + 1.1, "vyklad", {})], pohled=lambda t: "kam" if t < a or a + .5 < t < b - .1 or t > b + .6 else (-1.1, 0, 1.4) if t < b - .1 else (1.1, 0, 1.0), nalada=.8))


@cache
def LAVKA():
    o = Obj("lavka")
    o.box((0, 0, .77), (1.40, .46, .06), PZ)
    for x in (-.6, .6):
        o.box((x, 0, .37), (.07, .36, .74), PC)
    o.box((0, 0, .22), (1.2, .05, .06), PC)
    return vlastni(pevne(o.done(.01)))


@cache
def TRPYT():
    o = Obj("trpyt_v")
    for a in (0, 90):
        o.poly([(-.10, 0, 0), (0, 0, -.018), (.10, 0, 0), (0, 0, .018)] if not a else [(-.018, 0, 0), (0, 0, -.10), (.018, 0, 0), (0, 0, .10)], mat("trpyt", "#FFE48A", .4, em=1.3))
    return Roj("trpyt", pevne(o.done()), 14)


# 61 A měj trpělivost. – pohled zevnitř trouby
TRX = 2.55


@zaber("pekarna", Z(61) - .1, Z(62) - .1, ((TRX, 2.80, 1.02), (TRX, .5, 1.12), 58), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((TRX, 1.4, 1.1), 2.2))
def t5h(t):
    svetlo(bpy.data.objects["p_pohled"], 14)
    dej(KOL2(50), T((TRX - .28, 2.34, .63)) @ R4(180) @ zv(.95))
    hraj(J, mluv(J, t, TRX + .22, 1.10, 186, [(-1, "bez", dict(bend=40, L=(TRX - .10, 1.74, 1.00), R=(TRX + .54, 1.72, 1.02), Ld=(0, .2, 1), Rd=(0, .2, 1), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(4, 4)))], pohled=lambda t: "kam" if t > Z(61) + .5 else (TRX - .2, 2.4, .7), nalada=.5, kyv=0, hip=(TRX + .22, 1.10, .80)))
    dej(rekv("krabice2", 5), T((TRX - .46, 1.40, 0)) @ zv(.95))
    hraj(A, cici(t, (TRX - .46, 1.46, .58), 184, krk=(0, -2, 0), Udiv=.5, Zornice=1.))


# 62 Video může mít po pěti hodinách šest zhlédnutí a za dva dny přes deset tisíc.
@zaber("pekarna", Z(62) - .1, Z(63) - .1, ((TRX - .30, -1.35, 1.42), (TRX - .08, 1.9, 1.22), 39), k2=((1.0, 0, 0), (1.10, .01, 0)), ost=((TRX, 2.0, 1.1), 3.6))
def t5i(t):
    svetlo(bpy.data.objects["p_pohled"], 9)
    a, b, c = S(62, "šest") - .1, S(62, "dva") - .2, S(62, "deset") + .1
    q = float(k(t, (b, 0.), (c + .3, 1., "s")))
    dej(KOL2(51), T((TRX, 2.36, .63)) @ zv(1.05 + 1.45 * q, 1.05 + 1.0 * q, 1.05 + 1.35 * q))
    if t < a - .1:
        kresli("trouba", "prouzek", s="5 HODIN", barva=(255, 190, 110), w_=700, h=182)
    elif t < b:
        kresli("trouba", "prouzek", s="6 zhlédnutí", barva=(255, 120, 100), w_=700, h=182)
    elif t < b + .45:
        kresli("trouba", "prouzek", s="2 DNY", barva=(255, 190, 110), w_=700, h=182)
    else:
        kresli("trouba", "prouzek", s=f"{int(6 + 10240 * float(k(t, (b + .45, 0.), (c + .3, 1., 'o')))):,}".replace(",", " "), barva=(130, 240, 160), w_=700, h=182)
    hraj(J, mluv(J, t, TRX - 1.32, 1.28, 32, [(-1, "bok", {}), (a - .1, "krc", {}), (b, "ukaz", dict(na=(TRX, 2.0, 1.0), strana="L")), (c, "jasot", {})], pohled=lambda t: "kam" if t < a - .3 or a + .3 < t < b - .1 else (TRX, 2.1, 1.1), nalada=.4 + .5 * w(t, c)))
    dej(rekv("krabice2", 5), T((TRX + .92, 1.45, 0)) @ R4(-20) @ zv(.9))
    hraj(A, cici(t, (TRX + .92, 1.45, .55), -30 if t < b else 28, krk=(-24, -4, 0), Zornice=.7 + .3 * q, Udiv=.8 * w(t, c)))


# 63 Nekoukej na něj každých pět minut a nech ho chvíli být.
@zaber("pekarna", Z(63) - .1, Z(64) - KARTA - .1, ((TRX - .75, -2.0, 1.45), (TRX - .42, 1.6, 1.24), 40), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((TRX - .4, 1.5, 1.2), 4))
def t5j(t):
    svetlo(bpy.data.objects["p_pohled"], 9)
    z = S(63, "nech") - .1                                          # utěrka přes okénko
    dej(KOL2(51), T((TRX, 2.36, .63)) @ zv(2.5, 2.05, 2.4))
    kresli("trouba", "prouzek", s="10 246", barva=(130, 240, 160), w_=700, h=182)
    h = float(k(t, (z, 1.), (z + .25, 0., "i")))
    if t > z:
        dej(UTERKA(), T((TRX, 1.90, 1.60 + .5 * h)))
    kou = 10 * w(t, S(63, "pět") - .2, z) * abs(kolo(t, 18))
    hraj(J, mluv(J, t, TRX - .22 + 1.06 * w(t, z - .2, 99, .4), 1.32, 172 - 196 * w(t, z - .2, 99, .3), [(-1, "bez", dict(bend=20, L=(TRX - .40, 1.70, 1.05), R=(TRX - .02, 1.68, 1.05), Ld=(0, .2, 1), Rd=(0, .2, 1), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(4, 4))), (z - .1, "krc", {})], pohled=lambda t: (TRX, 2.2, .9) if t < z - .1 else "kam", nalada=.2, kyv=0))
    hraj(M, mluv(M, t, TRX - 1.28, .92, 26, [(-1, "stop", dict(strana="R", R=(TRX - 1.64, .62, 1.34))), (S(63, "každých") - .1, "ukaz", dict(na=(TRX - .3, 1.3, 1.4), strana="L")), (z - .15, "ukaz", dict(na=(TRX, 1.7, 1.4), strana="L")), (z + .7, "prst", dict(strana="R"))], pohled=lambda t: "kam" if t < S(63, "každých") or t > z + .6 else (TRX - .2, 1.4, 1.4), nalada=.4))


@cache
def UTERKA():
    o = Obj("uterka_2")
    for i in range(8):
        o.box((-.525 + i * .15, .012 * (i % 2), -.52), (.15, .02, 1.04), PC if i % 2 else PP)
    o.box((0, -.01, -1.00), (1.2, .03, .05), PR2)
    q = text("uterka_n", "NEKOUKAT", .185, VTM, .001)
    q.matrix_world = T((0, -.0125, -.46))
    return vlastni(spoj_do(pevne(o.done()), q))
