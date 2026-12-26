"""Rada 2 (nový účet: vstupní brána, obývák) a rada 3 (raketová rampa, vesmír)."""
from rady_zab1 import *          # noqa: F401,F403

HLIDAC = (3.25, 1.62, .62)
kolo = lambda t, n: math.sin(2 * math.pi * (math.floor(t * 12 + 1e-6) % n) / n)      # kývání ve smyčce n obrázků (stavy se opakují → méně kreslení)


def hlidac(t, hlava=0, **kw):
    """Robot ve vrátnici."""
    d = dict(hlava=(hlava, 0, 0), L=(18, 8), R=(18, -8))
    d.update(kw)
    ROBOT().poza(HLIDAC[0], HLIDAC[1], 0, HLIDAC[2], **d)


def zavora(uhel):
    dej(ZAVORA(), T((-1.22, 1.98, 1.06)) @ R4(0, 0, -uhel))


def dav_za(t, skok=0., n=22):
    """Diváci za závorou."""
    Q = np.zeros((100, 3))
    Q[:n] = [(-1.05 + .21 * (i % 11) + .1 * (i // 11), 2.9 + .34 * (i // 11), skok * abs(math.sin(t * 9 + i * 1.7))) for i in range(n)]
    dav().set(Q, 0, np.r_[np.full(n, 2.6), np.zeros(100 - n)], 0, 0)


# 23 Druhá věc je nový účet.
@zaber("vstup", Z(23) - .05, Z(24) - .1, ((-.75, -4.3, 1.35), (.25, 1.4, 1.72), 42), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((-.1, -.4, 1.2), 7))
def t2a(t):
    z = S(23, "nový")
    zavora(0), dav_za(t), hlidac(t, -30)
    u = pop(t, z - .1)
    dr = V((-.30, -.985, 1.09))
    if u > .02:
        dej(CEDULKA(0, "NOVÝ ÚČET", "#FFF3D6", CERVENA), T(dr) @ R4(4) @ zv(.74 * u))
    hraj(J, mluv(J, t, -.32, -.45, 4, [(-1, "vyklad", {}), (z - .15, "drz", dict(vys=1.06, pred=.36, sirka=.345))], pohled="kam", nalada=.8))
    hraj(A, cici(t, (.42, -.55, 0), 10, Usmev=.7))


# 24a Když si založíš kanál a ještě ten den tam nahraješ deset videí,
@zaber("vstup", Z(24) - .1, S(24, "tak") - .05, ((-2.35, -3.2, 1.75), (-3.05, .9, 1.12), 40), k2=((1.0, 0, 0), (1.06, .01, 0)), ost=((-3, .6, 1.0), 6))
def t2b1(t):
    svetlo(bpy.data.objects["v_tvar_pas"], 60)
    a, b = Z(24) + .4, S(24, "videí") + .2
    v = 6.6 / (b - a)
    n = 0
    for i in range(10):
        x = -5.75 - i * .44 + v * (t - a) * 1.12
        if x > -1.1:
            q = min(1., (x + 1.1) / 1.0)                            # na konci pásu padá na hromadu
            dej(KAZETA(i), T((-1.05 + .35 * q + .12 * (i % 3), .75 - .25 * (i % 2), .72 - .6 * q * q + .04 * i)) @ R4(20 * i, 80 * q))
        elif x > -6.3:
            dej(KAZETA(i), T((x, .75, .74)) @ R4(8, -8) @ T((0, 0, .30)))
        n += x > -2.9
    kresli("rentgen", "pocitadlo", cislo=str(n), popis="videí za den", ikona=False, barva=(140, 255, 222) if n < 4 else (255, 209, 102) if n < 8 else (255, 92, 82), w_=720, h=348)
    hraj(J, mluv(J, t, -4.75, 1.80, 8, [(-1, "drz", dict(vys=1.05, pred=.42, sirka=.20))] + [(a + i * .42, ("vyklad", "drz")[i % 2], dict(vys=1.05, pred=.42) if i % 2 else {}) for i in range(1, 8)], pohled=lambda t: (-3.4, .7, .9) if t < b - .5 else "kam", nalada=.8))
    ROBOT().poza(-.62, 1.75, -58, 0, hlava=(8 * math.sin(t * 7), 6, 0), L=(20, 6), R=(20, -6))


@cache
def LUPA():
    return rekv("lupa")


# 24b tak si YouTube může myslet, že jsi robot,
@zaber("vstup", S(24, "tak") - .05, S(24, "a", 2) - .06, ((.25, -2.75, 1.42), (.28, .4, 1.20), 38), k2=((1.0, 0, 0), (1.09, .01, .01)), ost=((.4, .2, 1.3), 3.5))
def t2b2(t):
    z = S(24, "robot")
    hv, tr = KRABICE_ROBOT()
    svetlo(bpy.data.objects["v_hlava"], 9)
    d = mluv(J, t, .80, .30, -14, [(-1, "klid", dict(L=(1.36, .12, 1.02), R=(.42, .02, 1.02), pest=(10, 10))), (z - .1, "krc", {})], pohled=None, nalada=.1, kyv=0, hlava=(-8, 2))
    hraj(J, d)
    dej(hv, T(J.pos["head"]) @ J.G["head"].to_4x4() @ T((0, .0, -.03)))
    dej(tr, T((.80, .30, .96)) @ R4(-14))
    nk = w(t, S(24, "může"), 99, .4)
    ROBOT().poza(-.42, .12, 42, 0, hlava=(14, -4 - 6 * nk, 0), L=(96, 8), R=(20, -14), rx=6 * nk, m=1.08)
    dej(LUPA(), T((.12, -.22, .98 + .04 * nk)) @ R4(38, 0, 8) @ zv(1.25))
    hraj(A, cici(t, (1.42, .15, 0), -24, krk=(-20, -20, 0), Udiv=.4))


# 24c a skoro nikomu je neukáže.
@zaber("vstup", S(24, "a", 2) - .06, Z(25) - .1, ((-.5, -2.9, 1.65), (.05, 2.2, 1.55), 43), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, 1.9, 1.3), 7), trhni=((S(24, "neukáže") + .1, .014),))
def t2b3(t):
    z = S(24, "neukáže") + .1
    zavora(float(k(t, (z - .35, 78.), (z, 0., "i"))))
    dav_za(t, .07 * (t < z))
    kresli("semafor", "prouzek", s="STOP" if t > z - .3 else "KONTROLA", barva=(255, 70, 70) if t > z - .3 else (255, 214, 102))
    hlidac(t, -36, R=(110 if t > z - .3 else 20, -10))
    for i in range(10):
        dej(KAZETA(i), T((-.75 + .16 * i, .85 - .1 * (i % 2), .02 + .03 * (i % 3))) @ R4(9 * i - 40, -62 + 4 * (i % 4)) @ T((0, 0, .30)))


# 25 Dan to má prý od někoho, kdo v YouTube dělá,
@zaber("vstup", Z(25) - .1, S(25, "a") - .06, ((4.35, -3.0, 1.50), (4.55, .5, 1.28), 36), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((4.5, -.2, 1.4), 3.6))
def t2c1(t):
    ka, no = TAJNY()
    nk = w(t, Z(25) + .5, 99, .4)
    dej(ka, T((5.02, -.20, 0)) @ R4(-22 - 24 * nk, 0, -5 * nk)), dej(no, T((5.02 - .22 * nk, -.62, 1.02 - .10 * nk)) @ R4(-14 - 20 * nk))
    hraj(D, mluv(D, t, 4.12, -.15, 22, [(-1, "bok", {}), (Z(25) + .6, "bez", dict(L=(4.42, -.33, 1.62), Ld=(-.5, .2, .9), Lp=(-.6, .6, 0), pest=(10, 20), bend=6, side=5))], pohled=lambda t: "kam" if t < Z(25) + .45 or t > S(25, "dělá") else (5.0, -.3, 1.45), nalada=.4, tvar=dict(Udiv=.35 * w(t, S(25, "kdo")), OboNahoru=.6)))


# … a pak to sám párkrát vyzkoušel.
@zaber("vstup", S(25, "a") - .06, Z(26) - .1, ((-1.9, -3.0, 1.55), (-2.5, .8, 1.25), 38), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((-2.6, .5, 1.1), 5))
def t2c2(t):
    svetlo(bpy.data.objects["v_tvar_zk"], 42)
    a = S(25, "pak")
    b = S(25, "vyzkoušel")
    n = 0
    for i in range(3):                                              # třikrát po jednom videu: ne, ne, ano
        x = -5.0 + 4.6 * (t - a + .3) - i * 1.55
        if -5.6 < x < -1.15:
            dej(KAZETA(i + 3), T((x, .75, .74)) @ R4(8, -8) @ T((0, 0, .30)))
        n += x > -2.9
    kresli("rentgen", "znak", ok=(n == 0) or n >= 3, prazdny=n == 0)
    hraj(D, mluv(D, t, -3.92, -.16, 16, [(-1, "drz", dict(vys=1.05, pred=.42)), (b + .1, "jasot", {})], pohled=lambda t: (-2.6, .2, 1.2) if t < b else "kam", nalada=.7))
    ROBOT().poza(-.85, 1.75, -52, 0, hlava=(4, 6, 0), L=(20, 6), R=(20 + 90 * (n >= 3), -10))


# 26 Na obou svých velkých kanálech byl nejdřív asi tři měsíce jen jako divák a nahrávat začal až potom.
@zaber("obyvak", Z(26) - .1, Z(27) - .1, ((.35, -3.6, 1.42), (-.25, .7, 1.12), 38), k2=((1.0, 0, 0), (1.09, 0, 0)), ost=((0, .3, 1.0), 5))
def t2d(t):
    a, b = Z(26) + .2, S(26, "nahrávat") - .1
    u = min(1., max(0., (t - a) / (b - a)))
    kresli("okno", "obloha", u=(u * 3 + .3) % 1 if u < 1 else .3)
    m = min(2, int(u * 3))
    if t < b:
        nadpis("popisek", (.0, .5, 1.86), s=f"{m + 1}. měsíc", vel=78, barva=(255, 255, 255), mer=pop((t - a) - (b - a) * m / 3, 0))
    for i in range(3):                                              # krabice od pizzy přibývají
        if u > (i + .4) / 3:
            dej(rekv("pizzy", i), T((.98, -.05, .42 * i * .98)) @ R4(8 * i - 6) @ zv(1, 1, pop(u * 3, i + .4) if u * 3 < i + 1.2 else 1))
    q = b + .15
    if t < q:
        hraj(D, sed(D, 0, .46, 2, .46, L=(.205, .0, .90), R=(-.165, .0, .90), bend=-6, look=(.4, -2.4, .9), Usmev=.4, Mrk=mrk_pravidelne(t, "D"), Udiv=.4 * (int(t * 4) % 5 == 0), OboNahoru=.4, tilt=6 * math.sin(math.floor(t) * 2)))
        dej(rekv("popcorn", 1), T((.02, -.02, .72)))
    else:
        hraj(D, mluv(D, t, -.10, -.35, 14, [(-1, "drz", {}), (q, "vyklad", {})], pohled=lambda t: "kam", nalada=.9))
        dej(rekv("stativ", 1), T((.72, -.95, 0)) @ R4(150)), dej(rekv("kamera", 1), T((.72, -.95, 1.20)) @ R4(150))


# 27 Ty tak dlouho čekat nemusíš, stačí dva až tři týdny.
@zaber("vstup", Z(27) - .1, Z(28) - .1, ((.05, -3.05, 1.45), (.12, .3, 1.30), 36), k2=((1.0, 0, 0), (1.06, .005, 0)), ost=((.1, -.2, 1.3), 4))
def t2e(t):
    a, b = S(27, "dva"), S(27, "týdny")
    dej(TYDNY(), T((.78, .10, 0)) @ R4(-10))
    n = int(7 * 2 * min(1, max(0, (t - a + .35) / .75))) + int(7 * min(1, max(0, (t - b + .25) / .4)))
    KRIZKY().set([T((.78, .10, 0)) @ R4(-10) @ T((-.42 + .14 * (i % 7), -.045, 1.52 - .26 * (i // 7))) for i in range(n)])
    hraj(J, mluv(J, t, -.38, .12, 6, [(-1, "stop", dict(strana="R")), (S(27, "stačí"), "ukaz", dict(na=(.6, 0, 1.4), strana="L"))], pohled=lambda t: "kam" if t < a - .1 or t > b + .2 else (.7, 0, 1.4), nalada=.7))


@cache
def TYDNY():
    """Nástěnný kalendář na stojanu: tři týdny po sedmi dnech."""
    o = Obj("tydny")
    for x in (-.45, .45):
        o.cyl((x, .06, 0), (x * .8, .04, 1.95), .025, .025, DREVO3, 6)
    o.cyl((0, .55, 0), (0, .06, 1.9), .025, .025, DREVO3, 6)
    o.box((0, 0, 1.32), (1.16, .05, 1.02), BILA), o.box((0, -.012, 1.76), (1.16, .05, .15), CERVENA)
    for i in range(21):
        o.box((-.42 + .14 * (i % 7), -.028, 1.52 - .26 * (i // 7)), (.125, .008, .235), mat("tyd1", "#DDF3EE", .8) if i // 7 < 2 else mat("tyd2", "#FFE9A8", .8))
    a = pevne(o.done(.004))
    q = text("tydny_t", "2–3 TÝDNY", .095, BILA, .004)
    q.matrix_world = T((0, -.042, 1.76))
    return vlastni(spoj_do(a, q))


@cache
def KRIZKY():
    o = Obj("krizek_v")
    for a in (45, -45):
        o.box((0, 0, 0), (.022, .012, .15), CERVENA, ry=a)
    return Roj("krizky", pevne(o.done()), 21)


@cache
def BUBLINY(i):
    """Bublina s komentářem."""
    tx, c = [("Haha!", "#FF8F6B"), ("Super!", "#38C7B8"), ("Ještě!", "#5AA9E6"), ("Ta kočka!", "#FFC21F")][i]
    q = deska_zaobl(f"bub{i}", .62, .30, .10, .05, mat(f"bub_{i}", c, .7), 3)
    o = Obj(f"bub_o{i}")
    o.poly([(-.16, -.02, -.13), (-.02, -.02, -.13), (-.18, -.02, -.24)], mat(f"bub_{i}", c, .7))
    p = text(f"bub_t{i}", tx, .125 if len(tx) < 8 else .10, BILA, .005)
    p.matrix_world = T((0, -.034, 0))
    return vlastni(spoj_do(pevne(q), o.done(), p))


@cache
def SRDCE():
    q = rekv("srdce")
    return Roj("srdce_roj", q, 30)


def srdce_let(t, t0, bod, n=14, sm=3, v=1.0, sirka=.5):
    """Srdíčka vylétají z bodu nahoru."""
    if t <= t0:
        return
    g, L = random.Random(sm), []
    for i in range(n):
        z, x, vx, vy, m = g.random() * .9, g.uniform(-1, 1) * sirka, g.uniform(-.5, .5), g.uniform(.8, 1.5) * v, g.uniform(.35, .8)
        u = t - t0 - z
        if 0 < u < 1.7:
            L.append(T(V(bod) + V((x * min(1, u * 2) + .08 * math.sin(u * 6 + i), -.1 * u, vy * u))) @ R4(25 * math.sin(u * 5 + i)) @ zv(m * min(1, u * 6) * min(1, (1.7 - u) * 4)))
    SRDCE().set(L)


# 28a Koukej na videa, dávej lajky, piš komentáře,
@zaber("obyvak", Z(28) - .1, S(28, "prostě") - .06, ((-.35, -2.7, 1.32), (.10, .5, 1.12), 38), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, .2, 1.1), 3.6))
def t2f1(t):
    a, b = S(28, "lajky"), S(28, "komentáře")
    kl = .06 * puls(t, a - .05, .06, .03, .1)
    hraj(J, sed(J, 0, .46, 4, .46, R=(-.07, -.10 + kl, .87), Rd=(.1, -.45, 1), Rp=(0, 1, .4), L=(.12, -.14, .84 + kl), Ld=(-.7, .1, .6), Lp=(-.3, 1, 0), pest=(24, 30), bend=8, look=(.0, -.35, .84) if t < b + .25 else tuple(kam.location), Usmev=.6, OboNahoru=.3, Udiv=.85 * CAS.usta(t, "J") / 3, Mrk=mrk_pravidelne(t, "J")))
    v_ruce(TEL_M(), J, "R", T((.03, -.03, .09)) @ zv(1.45))
    kresli("mobil", "feed", poz=(t - Z(28)) * 1.2)
    hraj(A, cici(t, (.60, .34, .72), -18, krk=(40, 14, 0), Zornice=.9))
    srdce_let(t, a - .05, (.0, .98, 1.05), 16, 3, 1.0, .95)
    for i, (x, z) in enumerate(((-.80, 1.45), (.84, 1.49), (-.60, 1.80), (.58, 1.81))):
        m = pop(t, b - .15 + .13 * i)
        if m > .02:
            dej(BUBLINY(i), T((x, -.12, z + .02 * math.sin(t * 3 + i))) @ R4(-x * 10) @ zv(m * .9))


TEL_M = cache(lambda: telefon("mobil"))


# 28b prostě ať je vidět, že tam je živý člověk.
@zaber("vstup", S(28, "prostě") - .06, Z(29) - .1, ((-.55, -3.7, 1.45), (1.02, 1.2, 1.52), 43), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((.2, .4, 1.3), 5))
def t2f2(t):
    z = S(28, "živý")
    zavora(float(k(t, (z + .1, 0.), (z + .45, 82., "o"))))
    dav_za(t, .10 * w(t, z + .3))
    hlidac(t, -34, R=(20 + 130 * w(t, z + .1, 99, .2), -12))
    kresli("semafor", "prouzek", s="KONTROLA" if t < z else "ČLOVĚK", barva=(255, 214, 102) if t < z else (110, 240, 150))
    hraj(J, mluv(J, t, .05, .35, 4, [(-1, "vyklad", {}), (z - .1, "sem", {}), (z + .75, "mavni", dict(strana="L"))], pohled="kam", nalada=.9))
    b = .5 + .5 * abs(math.sin(math.floor(t * 12) / 12 * 6.2)) ** 6
    m = pop(t, S(28, "vidět") - .1)
    if m > .02:
        dej(rekv("srdce", 1), T((.10, -.02, 1.24)) @ zv(m * (.55 + .30 * b)))


@cache
def TLACITKO():
    """Velké tlačítko s palcem nahoru; vrací podstavec a píst."""
    p = Obj("tl_podst")
    p.cyl((0, 0, 0), (0, 0, .34), .34, .30, BILA, 16), p.cyl((0, 0, .34), (0, 0, .37), .27, .27, CERNA, 16)
    q = Obj("tl_pist")
    q.cyl((0, 0, 0), (0, 0, .12), .235, .215, CERVENA, 16)
    q.box((-.075, 0, .124), (.05, .14, .012), BILA), q.box((.03, 0, .124), (.13, .15, .012), BILA), q.box((.005, .09, .124), (.05, .10, .012), BILA, rz=-18)
    return vlastni(pevne(p.done(.01))), vlastni(pevne(q.done(.004)))


# 29 Klidně můžeš začít hned pod tímhle videem.
@zaber("vstup", Z(29) - .1, Z(30) - KARTA - .1, ((.12, -3.35, 1.10), (.26, .2, .74), 42), k2=((1.0, 0, 0), (1.07, 0, -.018)), ost=((0, -.2, 1.1), 3.8), trhni=((S(29, "pod") + .3, .01),))
def t2g(t):
    svetlo(bpy.data.objects["v_tvar_tl"], 26)
    z = S(29, "pod") + .3
    a, b = TLACITKO()
    st = float(k(t, (z - .06, 0.), (z, 1., "i"), (z + .25, .15)))
    M_ = T((.42, -.72, 0)) @ zv(.8)
    dej(a, M_), dej(b, M_ @ T((0, 0, .36 - .07 * st)))
    zv_ = float(k(t, (z - .42, 0.), (z - .1, 1., "o"), (z, 0., "i")))
    hraj(A, cici(t, (.97, -.78, 0), -84, krk=(-14, 10 + 6 * st, 0), tlapky={"P.R": (-.03, -.44, .40 + .28 * zv_ - .06 * st, 20)}, telo=(0, -.10, .0), Usmev=.9, Privrene=.5 * w(t, z)))
    hraj(J, mluv(J, t, -.32, .05, 8, [(-1, "vyklad", {}), (S(29, "hned") - .1, "bez", dict(R=(-.42, -.46, .92), Rd=(0, -.25, -1), pest=(18, 62), prst=("R", 1)))], pohled=lambda t: "kam" if t < z - .1 or t > z + .6 else (.4, -.6, .5), nalada=.9))
    srdce_let(t, z, (.42, -.60, .42), 18, 5, 1.1, .7)
    zavora(82), dav_za(t, 0)


# ============================================================================ RADA 3
P0 = V((0, 3.2, .34))                                               # kde stojí raketa


def raketa(z=0., x=0., rx=0., ry=0., m=1.38, yaw=0., i=0, plamen=0., bod=None):
    """Raketa na rampě; plamen = délka ohně."""
    M_ = T((bod if bod is not None else P0) + V((x, 0, z))) @ R4(yaw, rx, ry) @ zv(m)
    dej(rekv("raketa", i), M_)
    if plamen > .02:
        dej(PLAMEN(), M_ @ T((0, 0, .16)) @ zv(1.5, 1.5, plamen))
    return M_


def dym(t, t0, bod, n=40, sm=1, sila=1., dl=2.4, zem=True):
    """Obláčky od trysky: vyrazí do stran po zemi, rostou a řídnou."""
    if t <= t0:
        return []
    g, L = random.Random(sm), []
    for i in range(n):
        z, a, v, r_ = g.random() * .9 * dl * .5, g.uniform(0, 6.28), g.uniform(.7, 2.0) * sila, g.uniform(.16, .40) * sila ** .5
        u = t - t0 - z
        if 0 < u < dl:
            q = 1 - math.exp(-1.7 * u)
            m = r_ * min(1, u * 5 + .2) * (1 + .8 * u) * max(0., 1 - (u / dl) ** 3)
            L.append(T(V(bod) + V((math.cos(a) * v * q * 1.2, math.sin(a) * v * q * .7, (.10 if zem else -.8 * q * v) + .35 * u * u * .3))) @ R4(a * 57) @ zv(m))
    return L


# 30–31 Třetí věc. Někdy se video prostě nechytne, i když je dobré.
@zaber("rampa", Z(30) - .05, Z(32) - .1, ((-1.15, -4.3, 1.45), (-.55, 2.0, 1.92), 45), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((-.8, .6, 1.4), 8), trhni=((S(31, "nechytne") - .1, .012), (S(31, "nechytne") + .72, .016)))
def t3a(t):
    z = S(31, "nechytne") - .1
    p = float(k(t, (z, 0.), (z + .25, 1., "o"), (z + .55, .7), (z + .62, 0.)))
    h = float(k(t, (z + .05, 0.), (z + .40, .42, "o"), (z + .72, 0., "i")))
    kl = 7 * w(t, z + .70, 99, .15) + 2 * dozniva(t, z + .72, 1., 2.0, 5)
    raketa(h, plamen=p * (.55 + .25 * (int(t * 12) % 2)), ry=kl * .6 - 2 * h)
    OBLACKY().set((dym(t, z, P0 + V((0, 0, .1)), 34, 1, 1.0, 2.2) + dym(t, z + .66, P0 + V((0, 0, .1)), 16, 4, .8, 2.4))[:60])
    kresli("velin", "pocitadlo", cislo=int(3 * w(t, z + .3)), popis="zhlédnutí", w_=900, h=380)
    hraj(J, mluv(J, t, -1.55, .10, 14, [(-1, "prst", dict(strana="L")), (z - .55, "bez", dict(R=(-2.02, .02, 1.12), Rd=(-.4, .8, -.4), pest=(18, 40), side=0)), (z + .15, "ukaz", dict(na=(0, 3.2, 3.0), strana="L")), (z + .95, "krc", {})], pohled=lambda t: "kam" if t < z - .6 or t > z + 1.1 else (-2.3, .6, 1.0) if t < z else (0, 3.2, 2.6), nalada=.7 - 1.0 * w(t, z + .7), tvar=dict(OboDolu=.6 * w(t, z + .7))))


@cache
def FRANCOUZAK():
    """Klíč pro robota."""
    o = Obj("francouz")
    o.box((0, 0, .22), (.06, .03, .46), KOV), o.box((-.055, 0, .50), (.05, .035, .14), KOV), o.box((.055, 0, .50), (.05, .035, .14), KOV), o.box((0, 0, .43), (.16, .035, .05), KOV)
    return vlastni(pevne(o.done(.006)))


# 32 Dan říká, že to YouTube nemá u krátkých videí pořád úplně vychytané a že TikTok i Instagram jsou v tom dál.
@zaber("rampa", Z(32) - .1, Z(33) - .1, ((.75, -3.7, 1.65), (.05, 3.0, 2.25), 47), k2=((1.0, 0, 0), (1.05, 0, .01)), ost=((-.4, 2.6, 1.8), 8))
def t3b(t):
    raketa(0, ry=4)
    q = kolo(t, 6)
    ROBOT().poza(-1.02, 1.62, 28, .0, hlava=(10, -16 + 4 * q, 0), L=(118 + 14 * q, 0), R=(24, -8), m=1.12)
    dej(FRANCOUZAK(), ROBOT().M @ T((.38, -.52, .82 + .03 * q)) @ R4(0, -40, 14 * q) @ zv(1.1))
    g = random.Random(int(t * 12) % 12)
    if int(t * 12) % 6 < 4:                                         # jiskry od klíče
        JISKRY().set([ROBOT().M @ T((.38 + g.uniform(-.25, .25), -.70 + g.uniform(-.1, .1), 1.30 + g.uniform(-.22, .22))) @ R4(0, 0, g.uniform(0, 180)) for _ in range(9)])
    for i, (tx, sl, h, y) in enumerate((("TikTok", "TikTok", 4.55, 5.0), ("Instagram", "Instagram", 3.55, 6.0))):
        z = S(32, sl) - .15
        u = (t - z) / 2.3
        if 0 < u < 1.15:
            x = -7.5 + 15 * u
            P = V((x, y, h + .15 * math.sin(t * 4 + i) + .5 * u))
            dej(rekv("letadlo", i), T(P) @ R4(90, 0, 0) @ Rx(-6).to_4x4() @ zv(1.5))
            dej(CEDULKA(2 + i, tx, "#FFF3D6"), T(P + V((-2.55, 0, .02 + .06 * math.sin(t * 7)))) @ zv(2.3)), mezi(tyc_l(i), P + V((-.8, 0, .1)), P + V((-1.40, 0, .05)))
    hraj(D, mluv(D, t, 1.75, .15, -16, [(-1, "bok", {}), (S(32, "vychytané") - .4, "maluj", dict(strana="R")), (S(32, "TikTok") - .2, "ukaz", dict(na=(1.0, 5, 4.6), strana="R"))], pohled=lambda t: (-1.0, 2, 1.3) if S(32, "nemá") < t < S(32, "TikTok") - .3 else (.5 + (t - S(32, "TikTok")) * 1.5, 5, 4.4) if t > S(32, "TikTok") - .3 else "kam", nalada=.4))


tyc_l = cache(lambda i: tyc(f"tazne{i}", .012, BILA))


@cache
def JISKRY():
    o = Obj("jiskra_v")
    o.box((0, 0, .05), (.014, .014, .10), mat("jiskra", "#FFE08A", .4, em=1.3))
    return Roj("jiskry", pevne(o.done()), 12)


@cache
def STOVKA():
    """Strop „100 zhlédnutí“, pod kterým se raketa zasekne."""
    o = Obj("stovka")
    for i in range(14):
        o.box((-2.6 + i * .4, 0, 0), (.4, .30, .30), CERVENA if i % 2 else BILA)
    for x in (-2.6, 2.6):
        o.cyl((x, 0, .1), (x, 0, 5), .03, .03, KOV, 6)
    a = pevne(o.done(.01))
    b = Obj("stovka_t")
    b.box((0, -.17, .62), (1.7, .08, .80), CERNA)
    q = text("stovka_n", "100", .62, S_ZLATA, .03)
    q.matrix_world = T((0, -.235, .62))
    return vlastni(spoj_do(a, pevne(b.done(.03)), q))


# 33 Když ti kanál už nějakou dobu běží a nové video se zasekne pod stovkou zhlédnutí, ještě to neznamená, že je špatné.
@zaber("rampa", Z(33) - .1, Z(34) - .1, ((-1.0, -4.9, 1.55), (-.35, 3.0, 2.72), 52), k2=((1.0, 0, 0), (1.06, .0, .0)), ost=((0, 3, 2.8), 10), trhni=((S(33, "zasekne"), .02), (S(33, "zasekne") + .5, .008)))
def t3c(t):
    z, t_ = S(33, "zasekne"), t
    dej(STOVKA(), T((0, 3.2, 5.15)))
    a = t > Z(33) + .5
    if t > z + 1.6:                                                 # vznášení ve smyčce (stavy se opakují)
        t = z + 1.6 + (math.floor((t - z - 1.6) * 12) % 6) / 12
    h = float(k(t, (Z(33) + .6, 0.), (z, 1.62, "i"))) if t < z else 1.62 - .30 * abs(math.sin((t - z) * 5.2)) * math.exp(-1.6 * (t - z)) - .04 * (1 + kolo(t, 6))
    raketa(h, m=1.12, plamen=(.75 + .3 * (int(t * 12) % 2)) * a, ry=2.2 * math.sin(t * 11) * (t > z))
    t = t_
    OBLACKY().set(dym(t, Z(33) + .5, P0 + V((0, 0, .1)), 40, 2, 1.1, 2.5)[:60])
    kresli("velin", "pocitadlo", cislo=int(min(97 + (t > z + .8) + (t > z + 1.7), 97 * max(0, (t - Z(33) - .6) / (z - Z(33) - .6)) ** 1.5 if t < z else 99)), popis="zhlédnutí", w_=900, h=380)
    hraj(J, mluv(J, t, -1.15, .0, 10, [(-1, "bok", {}), (Z(33) + .6, "ukaz", dict(na=(0, 3.2, 3.6), strana="L")), (z + .05, "celo", {}), (S(33, "ještě") - .1, "stop", dict(strana="L")), (S(33, "špatné") - .3, "vyklad", {})], pohled=lambda t: (0, 3.2, 3.8) if Z(33) + .5 < t < S(33, "ještě") - .2 else "kam", nalada=.4))


# 34 Danovi se to stává taky, a to má přes sto tisíc odběratelů.
@zaber("rampa", Z(34) - .1, Z(35) - .1, ((.55, -2.9, 1.45), (.45, .2, 1.35), 36), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((.4, 0, 1.4), 3.4))
def t3d(t):
    z = S(34, "sto")
    raketa(0)
    hraj(D, mluv(D, t, .42, .10, 4, [(-1, "vyklad", {}), (S(34, "stává"), "krc", {}), (z - .35, "bez", dict(L=(.74, -.24, 1.38), Ld=(.1, -.3, 1), Lp=(-.8, -.2, .1), R=(.16, -.12, 1.02), pest=(40, 30)))], pohled=lambda t: "kam" if t < z - .2 or t > z + .7 else (.8, -.2, 1.7), nalada=.5))
    m = pop(t, z - .3)
    if m > .02:
        dej(rekv("pohar"), T((.76, -.30, 1.40)) @ zv(1.0 * m))
        nadpis("popisek", (1.32, -.3, 1.98), s="100 000+", vel=88, barva=(255, 214, 102), mer=pop(t, z)), nadpis("popisek", (1.32, -.3, 1.80), s="odběratelů", vel=54, mer=pop(t, z + .15))


# 35 Jedno jeho video z cest mělo za dva dny čtyřicet sedm zhlédnutí.
@zaber("rampa", Z(35) - .1, Z(36) - .1, ((-1.6, -3.9, 1.6), (-1.0, 2.4, 1.78), 43), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((-1, 2.0, 1.5), 9))
def t3e(t):
    a, b = Z(35) + .7, S(35, "čtyřicet")
    M_ = raketa(0)
    dej(rekv("kufr"), T(P0 + V((-1.05, -.72, 0))) @ R4(-18) @ zv(1.5)), dej(rekv("fotak"), T(P0 + V((-1.05, -.72, .345))) @ R4(-10) @ zv(1.5))
    dej(CEDULKA(5, "VIDEO Z CEST", "#FFF3D6"), M_ @ T((0, -.66, 1.10)) @ zv(1.25))
    u = max(0., min(2., (t - a) / (b - a) * 2))
    n = .5 - .5 * math.cos(u * 2 * math.pi)                         # dvakrát noc
    nadpis("noc", None, u=n)
    kresli("velin", "pocitadlo", cislo=int(47 * min(1, max(0, (t - Z(35)) / (b + .3 - Z(35))))), popis="zhlédnutí", w_=900, h=380)
    x = -4.2 + 7.5 * (t - S(35, "čtyřicet") + .4) / 2.6             # klubko se kutálí jako v opuštěném městečku
    if t > S(35, "čtyřicet") - .4:
        dej(rekv("klubko"), T((x, 1.1, .27 + .22 * abs(math.sin(x * 2.1)))) @ R4(0, 0, x * 190) @ zv(3.4) @ T((0, 0, -.075)))
    hraj(D, mluv(D, t, .95, .55, -20, [(-1, "bok", {}), (b - .3, "celo", {})], pohled=lambda t: (-1.0, 2.6, 1.8), nalada=-.2, tvar=dict(OboDolu=.5)))


# 36a Tak ho smazal, změnil název,
@zaber("rampa", Z(36) - .1, S(36, "nahrál") - .06, ((2.55, -3.1, 1.55), (2.45, .4, 1.12), 38), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((2.5, 0, 1.1), 4), trhni=((S(36, "smazal") + .12, .012),), bez=("kos",))
def t3f1(t):
    z, v, n = S(36, "smazal") + .12, S(36, "změnil") - .05, S(36, "název") + .18
    telo, viko = KOS()
    u = max(0., t - z)
    hup = T((3.0, .15, 0)) @ R4(0, 0, 5 * math.exp(-6 * u) * math.sin(24 * u) * (t > z))        # koš se po dopadu zakolébá i s raketou
    dej(telo, hup @ zv(1.15)), dej(viko, T((3.27, -.19, .305)) @ R4(-14, 72) @ zv(1.15))
    # raketa: letí obloukem, zapíchne se čumákem dolů (ploutve se opřou o okraj), pak ven a na nohy
    x, y, h, fi = k(t, (z - .44, (2.80, -.25, 1.72, 0.)), (z - .22, (3.04, .02, 1.94, 128.), "o"), (z - .11, (3.0, .15, 1.62, 176.), "l"), (z, (3.0, .15, 1.01, 184.), "i"),
                    (v, (3.0, .15, 1.01, 184.)), (v + .22, (3.0, .05, 1.62, 172.), "o"), (v + .36, (3.06, -.22, 1.62, 90.), "l"), (v + .50, (2.74, -.45, 1.516, 0.), "l"))
    M_ = T((x, y, h)) @ R4(0, 0, fi) @ T((0, 0, -.546)) @ zv(.42)
    if z < t < v:
        M_ = hup @ T((-3.0, -.15, 0)) @ M_
    dej(rekv("raketa", 1), M_)
    s_ = float(k(t, (n - .16, 0.), (n + .14, 180., "s")))           # cedulka se otočí na nový název a vyroste
    q = M_ @ T((0, -.66, 1.10))
    p = q.translation.lerp(V((2.74, -.80, 1.14)), s_ / 180) + V((0, -.16 * math.sin(math.radians(s_)), 0))
    dej(CEDULKA(6, "VIDEO Z CEST", "#FFF3D6") if s_ < 90 else CEDULKA(7, "SPAL JSEM\nNA LETIŠTI!", "#FFD166"),
        T(p) @ R4(0, 0, fi) @ Rx(s_ if s_ < 90 else s_ - 180).to_4x4() @ zv(.525 + .395 * s_ / 180))
    hraj(D, mluv(D, t, 2.16, .02, 8, [(-1, "drz", dict(vys=1.24, sirka=.2)), (z - .38, "bez", dict(L=(2.76, -.18, 1.28), R=(2.46, -.32, 1.30), Ld=(.7, -.4, .2), Rd=(.7, -.4, .2))),
                                      (v - .06, "bez", dict(L=(2.82, -.02, 1.44), R=(2.62, -.16, 1.36), Ld=(.7, .3, .3), Rd=(.7, .2, .3), pest=(40, 40))), (v + .14, "bez", dict(L=(2.82, -.08, 1.90), R=(2.58, -.20, 1.80), Ld=(.6, .2, .6), Rd=(.6, .1, .6), pest=(40, 40))),
                                      (v + .38, "drz", dict(L=(2.84, -.42, 1.02), R=(2.42, -.44, 1.02), pest=(20, 20)))],
                 pohled=lambda t: (3.0, .1, 1.2) if t < v else (2.9, -.3, 1.5) if t < n + .2 else "kam", nalada=.5))


# 36b nahrál ho jiný den znovu
@zaber("rampa", S(36, "nahrál") - .06, S(36, "a", 1) - .02, ((-.4, -3.6, 1.25), (-.35, 3.0, 2.25), 50), k2=((1.0, 0, 0), (1.08, 0, 0)), ost=((-.3, 3, 2), 10))
def t3f2(t):
    z = S(36, "znovu")
    M_ = raketa(.03 * math.sin(t * 40) * (t > z), plamen=.35 * w(t, z, 99, .3) * (1 + .3 * (int(t * 12) % 2)))
    dej(CEDULKA(7, "SPAL JSEM\nNA LETIŠTI!", "#FFD166"), M_ @ T((0, -.66, 1.10)) @ zv(1.25))
    OBLACKY().set(dym(t, z, P0 + V((0, 0, .1)), 30, 7, 1.0, 2.4)[:60])
    hraj(D, mluv(D, t, -1.62, .10, 22, [(-1, "bez", dict(R=(-2.05, .02, 1.12), Rd=(-.4, .8, -.4), pest=(18, 30))), (z - .1, "bez", dict(R=(-2.05, .06, 1.04), Rd=(-.4, .8, -.6), pest=(18, 60)))], pohled=(0, 3.2, 2.6), nalada=.7))
    hraj(A, dict(kde=tuple(M_ @ V((0, 0, 2.52))), yaw=0, akce=("Sed", 60), mavni=(7, t * 2), scale=1.15, Udiv=.4, Zornice=1., Usmev=.5))
    kresli("velin", "pocitadlo", cislo=0, popis="zhlédnutí", w_=900, h=380)


def start_kam(t):
    t0 = S(36, "a", 1) - .02
    u = t - t0
    h = 1.2 * u + 5.2 * u * u
    return (-2.2 + .5 * u, -4.4, 1.1 + .45 * h), (0, 3.2, 2.0 + h * .96), 48


# 36c a najednou z toho bylo skoro šest milionů: start skutečnou kamerou
@zaber("rampa", S(36, "a", 1) - .02, S(36, "bylo") - .05, start_kam, plna=True, k2=((1, 0, 0), (1.0, 0, 0)), trhni=tuple((S(36, "a", 1) + .12 * i, .012) for i in range(8)))
def t3f3(t):
    u = t - S(36, "a", 1) + .02
    h = 1.2 * u + 5.2 * u * u
    M_ = raketa(h, plamen=1.1 + .4 * (int(t * 24) % 2), ry=1.5 * math.sin(t * 19))
    OBLACKY().set((dym(t, S(36, "a", 1) - .5, P0 + V((0, 0, .1)), 44, 8, 1.6, 3.0) + [T(P0 + V((.3 * math.sin(i * 2.1), .2 * math.cos(i * 1.7), h - .5 - i * .42))) @ zv(.26 + .05 * i) for i in range(12) if h - .5 - i * .42 > .2])[:60])
    hraj(A, dict(kde=tuple(M_ @ V((0, 0, 2.52))), yaw=0, akce=("Sed", 60), scale=1.15, Udiv=1., Zornice=1., usi=30, OboNahoru=0))


def vesmir_kam(t):
    u = (t - S(36, "bylo") + .05) / (Z(37) - S(36, "bylo"))
    return (1.4 - 2.4 * u, -6.0 + .5 * u, -.5 + 1.2 * u), (.25 - .3 * u, 0, .55 + .25 * u), 42, 6 - 10 * u


@zaber("vesmir", S(36, "bylo") - .05, Z(37) - .1, vesmir_kam, plna=True, k2=((1, 0, 0), (1.0, 0, 0)), svit=.5)
def t3f4(t):
    u = t - S(36, "bylo") + .05
    B = V((-2.8 + 2.2 * min(1, u / .9) ** .6 + .18 * u, 0, -2.75 + 1.65 * min(1, u / .9) ** .6 + .14 * u))
    M_ = raketa(0, m=.82, bod=B, plamen=.9 + .35 * (int(t * 24) % 2), ry=24 + 3 * math.sin(t * 4), yaw=8 * math.sin(t * 2))
    hraj(A, dict(kde=tuple(M_ @ V((0, 0, 2.52))), yaw=8, pitch=0, roll=22, akce=("Sed", 60), scale=1.1, Usmev=1., Zornice=.9, mavni=(16, t * 9)))
    c = float(k(t, (S(36, "bylo"), .02), (S(36, "milionů") + .25, 1., "o")))
    nadpis("popisek", None, s=O_tis(5_900_000 * c), vel=150, barva=(255, 214, 102), dx=-210, dy=-360, mer=pop(t, S(36, "bylo")) * (1 + .12 * puls(t, S(36, "milionů") + .2, .08, .04, .2)))
    nadpis("popisek", None, s="zhlédnutí", vel=64, dx=-210, dy=-245, mer=pop(t, S(36, "bylo") + .1))


O_tis = lambda n: f"{int(round(n / 1000) * 1000):,}".replace(",", " ")


# 37 Proto radí, že když se video do dvou dnů nehne, máš ho smazat a zkusit to znovu.
@zaber("rampa", Z(37) - .1, Z(38) - .1, ((-.1, -3.1, 1.48), (.0, .3, 1.42), 38), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, 0, 1.4), 3.6))
def t3g(t):
    L = [(S(37, "dvou"), "2 dny nic", (255, 255, 255)), (S(37, "smazat"), "smazat", (255, 110, 100)), (S(37, "znovu"), "a znovu", (124, 240, 180))]
    for (z, s_, c), x in zip(L, (-1.12, 0, 1.12)):
        nadpis("popisek", (x, -.2, 2.16), s=s_, vel=74, barva=c, mer=pop(t, z - .05), uhel=-x * 3)
    hraj(D, mluv(D, t, 0, .05, 2, [(-1, "vyklad", {}), (L[0][0] - .1, "mavni", dict(strana="R", pest=(18, 24))), (L[1][0] - .1, "stop", dict(strana="R")), (L[2][0] - .1, "siroko", {})], pohled="kam", nalada=.6))
    raketa(0)


# 38 Ale bacha na to.
@zaber("rampa", Z(38) - .1, Z(39) - .08, ((.15, -2.35, 1.48), (.12, .2, 1.42), 36), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((.1, -.2, 1.45), 2.8), trhni=((Z(38) + .12, .014),))
def t3h1(t):
    raketa(0)
    u = float(k(t, (Z(38) - .1, -1.2), (Z(38) + .14, 0., "o")))
    hraj(M, mluv(M, t, .05 + u, -.05, 4, [(-1, "bez", dict(L=(.40 + u, -.40, 1.40), Ld=(0, -.2, 1), Lp=(-.2, -1, 0), R=(-.24 + u, -.05, 1.0), Rd=(.5, -.5, -.4), Rpole=(-1, .3, 0), pest=(60, 40)))], pohled="kam", nalada=-.1, tvar=dict(OboDolu=.55)))
    dej(STOPKA(), T((.41 + u, -.48, 1.70)) @ R4(-4, 0, 3 * dozniva(t, Z(38) + .14, 1., 3, 6)) @ zv(1.0))


# 39 Člověk, který měl Shorts v YouTube na starosti, před tím varoval, protože systém to může brát jako spam.
@zaber("rampa", Z(39) - .08, Z(40) - .1, ((.30, -4.0, 1.55), (.28, 1.0, 1.28), 41), k2=((1.0, 0, 0), (1.08, .01, 0)), ost=((.3, .4, 1.1), 6), trhni=((S(39, "spam") + .02, .014),))
def t3h2(t):
    raketa(0)
    z = S(39, "spam")
    hraj(M, mluv(M, t, -1.02, .15, 14, [(-1, "drz", dict(vys=1.05, pred=.30, sirka=.29)), (S(39, "protože") - .1, "ukaz", dict(na=(.9, .6, .9), strana="L")), (z + .1, "krc", {})], pohled=lambda t: (-.75, -1.1, 1.17) if Z(39) + .3 < t < S(39, "varoval") - .3 else (.9, .5, .9) if S(39, "protože") < t < z + .2 else "kam", nalada=.1, tvar=dict(Privrene=lambda t: .5 * (Z(39) + .3 < t < S(39, "varoval") - .3))))
    if t < S(39, "protože") + .08:
        dej(KN_OTEV(), T((-.94, -.24, 1.06)) @ R4(14, -58) @ zv(.76 * pop(t, -9, S(39, "protože"))))
    for i, x in enumerate((.18, .84, 1.50)):                        # tři stejné rakety → tři konzervy
        a = z - .30 + .12 * i
        if t < a:
            dej(rekv("raketa", 1 + i), T((x, .25, .0)) @ zv(.36))
        else:
            dej(SPAM(i), T((x, .25, .0)) @ zv(2.5 * pop(t, a)))
    p = max(0, t - z - .15)
    g = random.Random(9)
    ROBOT().poza(2.28, .85, -26, 0, hlava=(-26 + 10 * kolo(t, 18), 6, 0), L=(14, 6), R=(50 + 70 * w(t, z - .35, 99, .2), -8))
    if p > 0:                                                       # a hned se jich sype víc
        L = []
        for i in range(16):
            zz, x, y = g.random() * .5, g.uniform(-.4, 2.0), g.uniform(-.55, .0)
            q = max(0, p - zz)
            h = max(.02 + .0 * i, 3.4 - 4.9 * q * q)
            L.append(T((x, y - .35, h)) @ R4(g.uniform(0, 360), 90 if h < .05 else 200 * q) @ zv(1.0))
        SPAMY().set(L)


@cache
def SPAMY():
    return Roj("spamy", SPAM(9), 16)


# 40 Já bych si to nechal jen pro video, kterému fakt věřím, a rozhodně bych to nedělal pořád.
@zaber("rampa", Z(40) - .1, Z(41) - KARTA - .1, ((-.15, -2.95, 1.42), (.12, .3, 1.22), 37), k2=((1.0, 0, 0), (1.07, .0, 0)), ost=((.1, 0, 1.3), 3.4))
def t3i(t):
    a, b = S(40, "kterému") - .1, S(40, "rozhodně") - .1
    M_ = T((.50, -.02, .0)) @ R4(-8) @ zv(.56)
    dej(rekv("raketa", 1), M_)
    ob = dict(L=(.62, -.44, 1.02), R=(.16, -.46, 1.18), Ld=(-.6, -.6, .3), Rd=(.8, -.4, .2), Lp=(-.3, .9, 0), Rp=(.2, .9, 0), pest=(20, 20), side=-6)
    hraj(J, mluv(J, t, -.10, .10, 10, [(-1, "sem", dict(strana="R")), (a, "bez", dict(ob, L=(.30, -.42, 1.02), R=(.16, -.50, 1.22), tilt=12)), (b, "stop", dict(strana="R"))], pohled=lambda t: "kam" if t < a or t > b - .1 else (.6, -.5, 1.2), nalada=.8))
    hraj(A, cici(t, (1.18, -.12, 0), -16, Usmev=.8, krk=(20, -12, 0)))
    raketa(0, x=-.2, i=0)
