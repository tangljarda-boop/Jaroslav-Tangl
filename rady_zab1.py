"""Rada 1: udržet lidi u videa – aréna s obřím telefonem."""
from rady_svety import *          # noqa: F401,F403


def svihy(t, C, d=.26):
    """Přejíždění rukou po displeji: (poloha ve feedu, výška ruky 0–1, dotyk 0–1)."""
    poz, v, do = sum(float(k(t, (z, 0.), (z + d, 1., "o"))) for z in C), 0., 1.
    for z in C:
        if z <= t < z + d:
            v = float(k(t, (z, 0.), (z + d, 1., "o")))
        elif z + d <= t < z + d + .36:
            u = float(k(t, (z + d, 0.), (z + d + .36, 1., "s")))
            v, do = 1 - u, abs(1 - 2 * u)
    return poz, v, do


def obri_ruka(v, do=1., x=.22, z=.05, sm=1.0, rz=0, naklon=0):
    """Obří ruka před displejem: v = posun nahoru, do = dotyk displeje."""
    dej(rekv("ruka"), T((x, RUKA_Y - .16 - .5 * (1 - do), z + 1.05 * v - .95)) @ R4(rz, naklon) @ zv(.86 * sm))


def divaci(pryc=0., t=0., t0=0., n=100, skok=0., sed_=None):
    """Sto diváků na tribuně; pryc = kolik jich odejde od času t0 (odcházejí dolů a doleva)."""
    P, yaw, mer, sd = MISTA.copy(), np.full(100, 52.), np.ones(100), np.zeros(100)
    g = np.random.default_rng(7)
    por = g.permutation(100)
    for q, i in enumerate(por[:int(pryc)]):
        u = min(1., max(0., (t - t0 - q * .9 / max(1, pryc)) / 1.5))
        if u > 0:
            sd[i], yaw[i] = min(1, u * 3), -90
            P[i] += (-3.2 * u - .2, -.0, 0)
            P[i, 2] = P[i, 2] + .10 * abs(math.sin(u * 16)) - max(0, u - .55) * 3
            mer[i] = 1. if u < .75 else max(0, (1 - u) * 4)
    if skok:
        P[:, 2] += skok * np.abs(np.sin(t * 9 + g.random(100) * 6)) * (sd == 0)
    dav().set(P, yaw, mer, sd)


# 6 První věc je, že musíš lidi u videa udržet.
@zaber("telefon", Z(6) - .05, Z(7) - .1, ((-.45, -4.7, 1.45), (-.40, .4, 1.22), 38), k2=((1.0, 0, 0), (1.07, 0, .0)), ost=((-.5, -.2, 1.0), 6), trhni=((S(6, "udržet"), .012),))
def t1a(t):
    z = S(6, "udržet") - .05
    ta = float(k(t, (Z(6), 0.), (z - .25, 1., "l"), (z + .16, .12, "o")))      # hlouček utíká, pak ho Jarpos přitáhne
    x0 = -1.50 - .75 * ta
    n, g = 14, random.Random(3)
    P = [(x0 + .52 * math.sqrt(g.random()) * math.cos(i * 2.4), -.15 + .52 * math.sqrt(g.random()) * math.sin(i * 2.4), .07 * abs(math.sin(t * 15 + i)) * (t < z)) for i in range(n)]
    Q = np.zeros((100, 3))
    Q[:n] = P
    dav().set(Q, -84 if t < z else 84, np.r_[np.full(n, 1.35), np.zeros(100 - n)], 0, 14 if t < z else -10)
    dej(smycka(), T((x0, -.15, .42)) @ R4(0, 0, 6))
    ruce = [V((.22, -.42, 1.02)), V((.46, -.34, 1.06))]
    tah = .16 * w(t, z, 99, .15)
    ruce = [r_ + V((tah, 0, .06 * tah)) for r_ in ruce]
    mezi(provaz(), (x0 + .60, -.18, .44), ruce[0]), mezi(rekv_konec(), ruce[0], ruce[1] + V((.25, .1, -.25)))
    hraj(J, mluv(J, t, .72 + tah, -.15, -62, [(-1, "drz", dict(R=tuple(ruce[0]), L=tuple(ruce[1]), Rd=(-.7, -.7, 0), Ld=(-.7, -.7, 0), pest=(62, 62)))], pohled=lambda t: "kam" if t < Z(6) + 1.0 else (x0, -.2, .5), nalada=.3, bend=-2 - 12 * w(t, z - .1), side=0, tvar=dict(Soustredeni=.6 * w(t, z - .1))))
    kresli("telefon", "feed", poz=1)


@cache
def rekv_konec():
    return tyc("provaz_konec", .022, mat("provaz", "#E8C27A", .9), 8)


# 7 Když někdo jede palcem po telefonu a narazí na tvoje video…
@zaber("telefon", Z(7) - .1, Z(8) - .08, ((1.35, -2.9, 1.75), (.05, 2.2, 2.02), 41), k2=((1.0, 0, 0), (1.1, 0, .01)), ost=((0, 2.1, 2.0), 7))
def t1b(t):
    C = [Z(7) + .15, S(7, "jede") + .1, S(7, "telefonu") + .1, S(7, "tvoje"), S(7, "jede", 2) + .05]
    poz, v, do = svihy(t, C)
    st = S(7, "zastaví")
    if st - .1 < t < C[-1] - .1:
        do = 1 - .6 * w(t, st - .1, 99, .2)
    kresli("telefon", "feed", poz=poz + 1, srdce=.9 * puls(t, st + .15, .12, .5, .2))
    obri_ruka(v, do)
    divaci(0, t)


# 8 A YouTube si to počítá.
@zaber("telefon", Z(8) - .08, Z(9) - .1, ((2.2, -3.2, 1.30), (3.05, 1.6, 1.52), 37), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((3.2, 1.3, 1.2), 5))
def t1c(t):
    n = int((t - Z(8) + .3) * 5.2)
    kresli("citac", "pocitadlo", cislo=f"{max(0, n)}", popis="zastavilo", barva=(124, 240, 180), w_=920, h=380)
    u = (t * 5.2) % 1
    ROBOT().poza(2.75, .55, -4, 0, hlava=(-24 * (int(t * 2.6) % 2) + 6, 0, 0), L=(14, 6), R=(70 + 34 * (u < .4), -10))
    kresli("telefon", "feed", poz=5 + (t - Z(8)) * 1.4)
    for i in range(5):                                              # na počitadle se cvakají korálky
        dej(KORALEK(i), T((3.62 + .16 * i + (.42 if i < n % 6 else 0), .60, 1.02)))
    dej(POCITADLO(), T((3.95, .62, 0)))


@cache
def POCITADLO():
    """Dřevěné počitadlo na stojánku."""
    o = Obj("poc")
    ram(o, -.62, .60, .72, 1.44, 0, .06, .06, DREVO3)
    for z in (.76, 1.02, 1.28):
        o.cyl((-.62, 0, z), (.72, 0, z), .010, .010, KOV, 6)
    for z, m, L in ((.76, TYRKYS, (-.5, -.34, .2, .36, .52)), (1.28, ZLUTA, (-.5, -.34, -.18, .36, .52))):
        for x in L:
            o.cyl((x - .055, 0, z), (x + .055, 0, z), .085, .085, m, 10)
    o.box((-.5, 0, .30), (.07, .30, .60), DREVO2), o.box((.6, 0, .30), (.07, .30, .60), DREVO2)
    return vlastni(pevne(o.done(.004)))


@cache
def KORALEK(i):
    o = Obj(f"koralek{i}")
    o.cyl((-.055, 0, 0), (.055, 0, 0), .09, .09, CERVENA, 10)
    return vlastni(pevne(o.done(.01)))


# 9 Dan má průměr sedmdesát lidí ze sta a sám říká, že je to jen tak tak.
@zaber("telefon", Z(9) - .1, Z(10) - .1, ((-1.55, -4.3, 2.0), (-3.0, 1.6, 1.55), 39), k2=((1.0, 0, 0), (1.07, -.01, 0)), ost=((-2.6, .6, 1.2), 7))
def t1d(t):
    a = S(9, "sedmdesát")
    b = S(9, "jen")
    u = min(1, max(0, (t - a) / 1.6))
    divaci(30, t, a)
    kresli("tabule", "pocitadlo", cislo=f"{100 - int(30 * u)} ze 100", popis="lidí zůstalo", w_=1160, h=380)
    hraj(D, mluv(D, t, -1.55, -.35, -22, [(-1, "bok", {}), (a - .1, "ukaz", dict(na=(-3.6, 1.6, 1.4), strana="R")), (b, "maluj", dict(strana="L", L=tuple(V((-1.12, -.80, 1.22 + .05 * math.sin(t * 13)))) if t > b else (-1.12, -.80, 1.22)))], pohled=lambda t: "kam" if t < a - .2 or t > b - .2 else (-3.6, 2, 1.2), nalada=.4, tvar=dict(OboNahoru=.4, tilt=0)))


# 10 Když je to míň, YouTube podle něj video tolik neukazuje.
@zaber("telefon", Z(10) - .1, Z(11) - .1, ((-1.2, -4.0, 1.7), (.55, 2.0, 1.75), 41), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((.6, 1.6, 1.6), 6), trhni=((S(10, "tolik") + .12, .014),))
def t1e(t):
    z = S(10, "video") - .1
    h = float(k(t, (z - .5, .06), (z, .35, "o"), (z + .25, .35), (z + .6, .62, "o"), (S(10, "tolik") - .1, .62), (S(10, "tolik") + .12, 1., "i")))
    dej(roleta(), T((0, TEL_Y - .10, 3.95)) @ zv(1, 1, 3.72 * h))
    ko = V((.72, TEL_Y - .14, 3.95 - 3.72 * h))
    B = (1.62, 1.05, -28)
    ROBOT().poza(*B, 0, hlava=(-16, -10, 0), L=(14, 6), R=(150 - 95 * h, -14))
    mezi(provaz(), ko, ROBOT().M @ V((-.44, -.42, 1.30 - .75 * h)))
    kresli("telefon", "feed", poz=2)
    kresli("citac", "pocitadlo", cislo=int(1000 * (1 - h) ** 2), popis="zhlédnutí", w_=920, h=380)
    divaci(100, t, z - .6)


# 11 Jedno jeho video má přes dvanáct milionů zhlédnutí a u něj se zastavilo osmdesát šest lidí ze sta.
@zaber("telefon", Z(11) - .1, S(11, "a") - .05, ((1.45, -4.2, 1.6), (1.35, 2.0, 1.80), 41), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((.3, 1.4, 1.6), 6))
def t1f1(t):
    c = float(k(t, (Z(11) + .3, 0.), (S(11, "milionů") + .5, 1., "o")))
    kresli("telefon", "prehravac_v", u=t - Z(11), hlava=int(t * 6) % 2)
    kresli("citac", "pocitadlo", cislo=12_000_000 * c, popis="zhlédnutí", w_=920, h=380)
    hraj(D, mluv(D, t, 1.55, .15, -8, [(-1, "bok", {}), (S(11, "dvanáct"), "ukaz", dict(na=(3.4, 3.0, 2.6), strana="L"))], pohled=lambda t: "kam" if t < S(11, "dvanáct") - .1 else (3.4, 3, 2.5), nalada=.8))


@zaber("telefon", S(11, "a") - .05, Z(12) - .1, ((-1.35, -4.4, 2.1), (-3.0, 1.8, 1.65), 39), k2=((1.0, 0, 0), (1.08, -.01, 0)), ost=((-3.0, .8, 1.2), 7))
def t1f2(t):
    a = S(11, "osmdesát")
    u = min(1, max(0, (t - a) / 1.0))
    divaci(14, t, a - .1, skok=.05 * w(t, a + .5))
    kresli("tabule", "pocitadlo", cislo=f"{100 - int(14 * u + .5)} ze 100", popis="lidí zůstalo", barva=(124, 240, 180), w_=1160, h=380)
    hraj(D, mluv(D, t, -1.55, -.35, -22, [(-1, "vyklad", {}), (a + .35, "jasot", {})], pohled=lambda t: (-3.6, 2, 1.2) if t < a + .3 else "kam", nalada=.9))
    if t > a + .5:
        nadpis("konfety", None, u=t - a - .5, n=150)


# 12 YouTube sám ale žádné přesné číslo neříká, takže to ber jako Danovu zkušenost.
@zaber("telefon", Z(12) - .1, Z(13) - .08, ((1.20, -3.25, 1.50), (1.36, .4, 1.46), 39), k2=((1.0, 0, 0), (1.06, .0, 0)), ost=((.4, .1, 1.4), 3.4))
def t1g(t):
    b = S(12, "Danovu")
    q, r = float(k(t, (Z(12) + .5, 0.), (Z(12) + .85, 1., "o"))), float(k(t, (b - .25, 0.), (b, 1., "o")))      # Dan se vykloní, aby viděl do nápovědy, a na své jméno se narovná
    kresli("telefon", "prehravac_v", u=t - Z(12), hlava=0, dx=45 * q + 105 * r, dy=-30 * q, uhel=-12 * q * (1 - r), ik=0)
    kresli("citac", "pocitadlo", cislo="86 ze 100" if t < b - .1 else "DAN ŘÍKÁ", popis="prý" if t < b - .1 else "jeho zkušenost", barva=(255, 92, 82) if t < b - .1 else (255, 214, 102), ikona=t < b - .1, w_=920, h=380)
    ot_ = V((.42, -.36, 1.08))
    hraj(M, mluv(M, t, .42, .08, 2, [(-1, "drz", dict(vys=1.08, pred=.36, sirka=.30)), (S(12, "takže") - .05, "drz", dict(vys=1.0, pred=.34, sirka=.30))], pohled=lambda t: (.12, -1.2, 1.20) if Z(12) + .4 < t < S(12, "neříká") else "kam", nalada=.3, tvar=dict(Privrene=lambda t: .5 * (Z(12) + .4 < t < S(12, "neříká")), OboNahoru=lambda t: .7 if t > S(12, "neříká") else .3)))
    dej(KN_OTEV(), T(ot_ + V((0, .02, -.08 * w(t, S(12, "takže"))))) @ R4(0, -58) @ zv(.82))
    u = (t - Z(12) - .2) / .55
    if 0 < u < 5:                                                   # listuje a nic nenachází
        dej(KN_LIST(), T(ot_ + V((0, .02, 0))) @ R4(0, -58) @ zv(.82) @ T((0, -.075, 0)) @ Rz(-12 - 156 * min(1, (u % 1) * 1.3)).to_4x4())


@cache
def _kn():
    return kniha()


KN_ZAV, KN_OTEV, KN_LIST = (lambda: _kn()[0]), (lambda: _kn()[1]), (lambda: _kn()[2])


# 13–16 A jak to zvednout? Hlavně začátkem. Máš na to dvě vteřiny. Žádné…
@zaber("telefon", Z(13) - .08, Z(15) - .08, ((-.25, -2.45, 1.50), (.25, .4, 1.45), 32), k2=((1.0, 0, 0), (1.07, .01, 0)), ost=((.2, 0, 1.5), 3.2))
def t1h1(t):
    hraj(J, mluv(J, t, .05, .0, 6, [(-1, "krc", {}), (Z(14) - .05, "prst", dict(strana="L"))], pohled="kam", nalada=.6))
    kresli("telefon", "feed", poz=4)


@zaber("telefon", Z(15) - .08, Z(17) - .06, ((-.55, -3.6, 1.60), (.30, 1.0, 1.72), 38), k2=((1.0, 0, 0), (1.09, .01, .01)), ost=((.4, .4, 1.5), 5))
def t1h2(t):
    z = S(15, "dvě")
    kresli("telefon", "feed", poz=4)
    B = V((1.02, -.22, .92))
    dej(STOPKY2(), T(B) @ R4(-10) @ zv(4.2))
    u = float(k(t, (z, 0.), (z + 1.6, 1., "l")))
    dej(RUCICKA(), T(B + V((0, -.02, .64))) @ R4(-10) @ T((0, -.09, 0)) @ Ry(360 * u).to_4x4())
    hraj(J, mluv(J, t, .05, .15, 10, [(-1, "ukaz", dict(na=(1.0, -.3, 1.5), strana="L")), (Z(16) - .1, "stop", dict(strana="L"))], pohled=lambda t: (1.0, -.3, 1.6) if t < z + .3 else "kam", nalada=.5))
    if Z(15) + .05 < t:
        nadpis("popisek", (1.02, -.40, 2.42), s="2 vteřiny", vel=96, barva=(255, 214, 102), mer=pop(t, z), dy=-10)
    obri_ruka(0, .2, x=-.55, z=.05 - 1.4 * (1 - w(t, z + .1, 99, .35)))


@cache
def STOPKY2():
    return vlastni(rekv("stopky", 2))


@cache
def RUCICKA():
    o = Obj("rucicka")
    o.box((0, 0, .17), (.035, .02, .46), CERVENA), o.cyl((0, .012, 0), (0, -.016, 0), .05, .05, CERVENA, 10)
    return vlastni(pevne(o.done()))


# 17 M: Ahoj, vítejte u dalšího videa.   (a palec ji přejede)
@zaber("telefon", Z(17) - .06, Z(18) - .08, ((.45, -3.45, 1.15), (.05, 2.2, 1.74), 44), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, 2.1, 2.0), 8), trhni=((E(17) + .18, .01),))
def t1i(t):
    z = E(17) + .12
    poz, v, do = svihy(t, [z], .22)
    kresli("telefon", "listuj", a=["vlozka", dict(jm="nuda", i=int(t * 8) % 8, nazev="Ahoj, vítejte|u dalšího videa")], b=["karta", dict(jm="salat", nazev="Zloděj|salátu")], u=poz)
    obri_ruka(v, do if t > z - .15 else 1 - .7 * (1 - w(t, z - .5, 99, .3)), z=.05 - .55 * (1 - w(t, z - .6, 99, .4)))
    n = 16                                                          # diváci v popředí usínají
    Q = np.zeros((100, 3))
    Q[:n] = [(-2.0 + i * .29 + .1 * (i % 2), .55 + .28 * (i % 2), 0) for i in range(n)]
    dav().set(Q, 180, np.r_[np.full(n, 1.5), np.zeros(84)], 0, 16 * w(t, Z(17) + 1.0, z))


# 18 Já dělám třeba animovaná videa s kočkou.
@zaber("telefon", Z(18) - .08, Z(19) - .06, ((-.35, -2.9, 1.50), (.10, .6, 1.42), 34), k2=((1.0, 0, 0), (1.06, .01, 0)), ost=((0, 0, 1.4), 3.6))
def t1j(t):
    z = S(18, "kočkou")
    hraj(J, mluv(J, t, -.42, .10, 8, [(-1, "sem", dict(strana="R")), (S(18, "animovaná"), "vyklad", {}), (z - .15, "ukaz", dict(na=(.62, -.15, .75), strana="L"))], pohled=lambda t: "kam" if t < z - .1 else (.6, -.1, .8), nalada=.8))
    dej(SOKL(), T((.62, -.05, 0)))
    hraj(A, cici(t, (.62, -.05, .66), 4, Usmev=.9, hl=(0, 0, 0), tlapky={"P.R": (-.05, -.18, .30 + .04 * math.sin(t * 9), 0)} if t > z else None))
    kresli("telefon", "vlozka", jm="jde", i=int((t - Z(18)) * 12) % 18, nazev="Kočka|jde po pokoji")


@cache
def SOKL():
    o = Obj("sokl")
    o.cyl((0, 0, 0), (0, 0, .60), .27, .24, mat("a_fial3", "#6A4BE0", .6), 10), o.cyl((0, 0, .60), (0, 0, .66), .30, .30, mat("a_oranz", "#FF8426", .5, em=1.0), 10)
    return vlastni(pevne(o.done()))


# 19 Tak nebudu začínat tím, jak jde po pokoji.
@zaber("telefon", Z(19) - .06, Z(20) - .06, ((-.75, -3.45, 1.15), (.05, 2.2, 1.74), 44), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((0, 2.1, 2.0), 8), trhni=((E(19) - .15, .01),))
def t1k(t):
    z = E(19) - .2
    poz, v, do = svihy(t, [z], .22)
    kresli("telefon", "listuj", a=["vlozka", dict(jm="jde", i=min(17, int((t - Z(19)) * 9)), nazev="Kočka|jde po pokoji")], b=["karta", dict(jm="prani", nazev="Seznam|přání")], u=poz)
    obri_ruka(v, do if t > z - .15 else 1 - .7 * (1 - w(t, z - .5, 99, .3)), z=.05 - .55 * (1 - w(t, z - .6, 99, .4)))
    n = 16
    Q = np.zeros((100, 3))
    Q[:n] = [(-2.3 + i * .29 + .1 * (i % 2), .55 + .28 * (i % 2), 0) for i in range(n)]
    dav().set(Q, 180, np.r_[np.full(n, 1.5), np.zeros(84)], .6, 14)


# 20 Začnu tím, jak padá ze skříně.
@zaber("telefon", Z(20) - .06, Z(21) - .06, ((-.45, -3.45, 1.15), (.05, 2.2, 1.74), 44), k2=((1.0, 0, 0), (1.12, 0, .01)), ost=((0, 2.1, 2.0), 8), trhni=((S(20, "skříně") + .1, .02),))
def t1l(t):
    a = S(20, "padá")
    i = int((t - a) * 12) + 5
    kresli("telefon", "vlozka", jm="pada", i=max(0, min(19, i)), nazev="KOČKA PADÁ|ZE SKŘÍNĚ", srdce=w(t, a + .5), kresba=1)
    obri_ruka(.25, 1 - .75 * w(t, a - .05, 99, .15), z=-.35 - 1.6 * w(t, a + .1, 99, .3))
    n = 16
    z = S(20, "skříně")
    Q = np.zeros((100, 3))
    Q[:n] = [(-2.3 + i * .29 + .1 * (i % 2), .55 + .28 * (i % 2), .16 * abs(math.sin((t - z) * 8 + i)) * (t > z)) for i in range(n)]
    dav().set(Q, 180, np.r_[np.full(n, 1.5), np.zeros(84)], 0, 0)
    if t > z:
        nadpis("srdicka", None, u=t - z, n=26)


# 21–22 A potom délkou. Dan říká do dvaceti vteřin, protože krátké video člověk spíš dokouká do konce.
@zaber("telefon", Z(21) - .06, S(22, "protože") - .05, ((-.15, -3.7, 1.42), (.25, .3, 1.16), 35), k2=((1.0, 0, 0), (1.07, .01, 0)), ost=((.2, -.3, 1.2), 4.5), trhni=((S(22, "vteřin") + .02, .016),))
def t1m(t):
    z = S(22, "vteřin")
    a, b = film()
    X = V((-1.32, -.62, .74))
    u = float(k(t, (Z(21), 0.), (Z(21) + .7, 1., "o")))
    p = max(0., t - z)
    dej(a, T(X + V((-2.6 * (1 - u), 0, 0))))
    if p < .8:                                                      # zbytek pásu odpadne
        dej(b, T(X + V((1.44 + (3.4 * (1 - u)) + .25 * p, -.05 * p, -4.9 * p * p))) @ R4(0, 0, 40 * p) if p else T(X + V((1.44 + 3.4 * (1 - u), 0, 0))))
    s_ = float(k(t, (Z(22) + .2, 0.), (z - .25, 1.), (z, 0., "i")))
    n_ = V((.14, -.68, 1.20))
    M_ = T(n_) @ R4(0, 0, 180)
    kl, kp = NUZKY()
    dej(kl, M_ @ Ry(-13 * s_).to_4x4()), dej(kp, M_ @ Ry(13 * s_).to_4x4())
    hraj(J, mluv(J, t, .84, -.12, -30, [(-1, "vyklad", {}), (Z(22) + .1, "bez", dict(R=(.36 + .05 * s_, -.60, 1.46), Rd=(-.7, -.7, .1), pest=(18, 52)))], pohled=lambda t: "kam" if t < Z(22) + .6 or t > z + .3 else (.1, -.7, 1.1), nalada=.7, tvar=dict(Soustredeni=.6 * w(t, z - .5, z + .1))))
    kresli("telefon", "feed", poz=6)


@cache
def NUZKY():
    """Obří nůžky: dvě poloviny kolem čepu, hroty nahoru (z otočení dolů)."""
    out = []
    for s in (1, -1):
        o = Obj(f"nuzky_obri{s}")
        o.poly([(-.05 * s, 0, -.05), (.05 * s, 0, 0), (.035 * s, 0, .62), (0, 0, .68)], KOV)
        o.box((.025 * s, .012 * s, .30), (.07, .018, .62), KOV), o.cyl((0, -.03, 0), (0, .03, 0), .03, .03, CERNA, 8)
        q = o.done(.003)
        p = trubka(f"nuzky_oko{s}", [(-.13 * s + .10 * math.cos(a * math.pi / 6), 0, -.30 + .15 * math.sin(a * math.pi / 6)) for a in range(12)], .030, mat("nuzky_drz", "#FF7A2A", .5), True)
        c = trubka(f"nuzky_drik{s}", [(0, 0, 0), (-.06 * s, 0, -.12), (-.08 * s, 0, -.17)], .030, mat("nuzky_drz", "#FF7A2A", .5))
        out.append(vlastni(spoj_do(pevne(q), p, c)))
    return out


@zaber("telefon", S(22, "protože") - .05, Z(23) - KARTA - .1, ((.6, -3.45, 1.15), (.05, 2.2, 1.74), 44), k2=((1.0, 0, 0), (1.08, 0, 0)), ost=((0, 2.1, 2.0), 8))
def t1n(t):
    z0, z1 = S(22, "protože"), S(22, "konce") + .1
    u = min(1., max(0., (t - z0) / (z1 - z0)))
    kresli("telefon", "vlozka", jm="pada", i=min(19, int(u * 20)), nazev="KOČKA PADÁ|ZE SKŘÍNĚ", kresba=1, postup=u, srdce=w(t, z1))
    n = 16
    Q = np.zeros((100, 3))
    Q[:n] = [(-2.0 + i * .29 + .1 * (i % 2), .55 + .28 * (i % 2), .14 * abs(math.sin((t - z1) * 8 + i)) * (t > z1)) for i in range(n)]
    dav().set(Q, 180, np.r_[np.full(n, 1.5), np.zeros(84)], 0, 0)
    nadpis("popisek", (0, 2.1, 3.55), s="20 s" if u < 1 else "dokoukáno!", vel=84, barva=(255, 255, 255) if u < 1 else (124, 240, 180), mer=pop(t, z0) if u < 1 else pop(t, z1))
