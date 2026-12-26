"""
„Šest rad na Shorts“ – 7–8 minut, 16:9, 24 sn./s. Jarpos vypráví Danovy rady, Marmodl kontroluje nápovědu YouTube, Arnymod odmítá spadnout ze skříně.

  blender -b --factory-startup -P rady_scena.py -- nahled zaber1,studio [snímků] [díl/dílů]     rychlé náhledy
  … -- plan [jména] [díl/dílů]         spočítá, co je potřeba vykreslit            … -- kresli [jména]     vykresluje (procesů může běžet víc najednou)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rady_zab4 import *          # noqa: E402,F403

KN_Z = KN_ZAV()
TEL = TEL_M()
KT = {n: [cislice(f"kn{n}_a", f"RADA {n}", .135, S_ZLATA, .0015), cislice(f"kn{n}_b", "KOČKA PADÁ ZE SKŘÍNĚ", .049, BILA, .0006), cislice(f"kn{n}_c", f"POKUS Č. {n}", .062, BILA, .0006)] for n in range(1, 7)}
LANKO, PRUT, RYBA, VETRAK, VAZA = tyc("lanko", .005, BILA), rekv("prut"), rekv("ryba"), rekv("vetrak"), rekv("vaza")
KACHNA, ZEBRIK = rekv("kachna"), rekv("zebrik")
_o = Obj("papir_vzor")
_o.box((0, 0, 0), (.21, .004, .297), PAPIR)
for _i in range(5):
    _o.box((-.01, -.003, .10 - _i * .045), (.15, .002, .012), mat("kniha_pismo", "#5A5346", .9))
PAPIRY = Roj("papiry", pevne(_o.done()), 16)
VYSTRAH = lambda t, a, b: a <= t < b


def na_skrini(t, yaw=8, **kw):
    d = cici(t, SK, yaw)
    d.update(kw)
    hraj(A, d)


# ---------------------------------------------------------------------------- úvod: studio
def u1_kam(t):
    u = float(k(t, (.35, 0.), (1.45, 1., "s")))
    a, b = V((-1.62, -.15, 2.12)), V((-.10, -3.15, 1.30))
    c, d = V((-2.05, 1.25, 2.26)), V((-1.35, .7, 1.30))
    return tuple(a.lerp(b, u) + V((0, 0, .25 * math.sin(math.pi * u)))), tuple(c.lerp(d, u)), 30 + 8 * u


@zaber("studio", 0, 2.5, u1_kam, plna=True, k2=((1, 0, 0), (1.015, 0, 0)))
def u1(t):
    kresli("monitor", "pocitadlo", cislo=7, popis="zhlédnutí", w_=1280, h=720)
    p = float(k(t, (.10, 0.), (.45, 1.), (.75, 1.), (1.0, 0.)))      # tlapka zkusí hloubku a zase nic
    na_skrini(t, 6, krk=(0, 20 - 8 * w(t, 1.1), 0), telo=(0, -.05, 0), tlapky={"P.R": (-.05, -.17 - .16 * p, .02 + .05 * math.sin(p * 3) - .10 * p, 0)} if p > .02 else None, Zornice=1., Mrk=mrk(t, 1.30), Usmev=.6)
    hraj(J, mluv(J, t, -.92, .10, 28, [(-1, "telefon", dict(strana="R", R=(-1.20, -.10, 1.62))), (1.75, "telefon", dict(strana="R", R=(-1.22, -.16, 1.40)))], pohled=lambda t: (-2.1, 1.2, 2.2) if t < 1.6 else "kam", tvar=dict(Udiv=lambda t: .5 if t < .5 else .85 * CAS.usta(t, "J") / 3)))
    v_ruce(TEL, J, "R", T((0, -.022, .03)))


@zaber("studio", 2.5, Z(2) - .1, ((.35, -1.95, 1.50), (-.22, .1, 1.42), 30), k2=((1.0, 0, 0), (1.07, -.01, -.01)), ost=((-.3, .05, 1.5), 3.2))
def u2(t):
    kresli("monitor", "pocitadlo", cislo=7, popis="zhlédnutí", w_=1280, h=720)
    kresli("mobil", "pocitadlo", cislo=7, popis="zhlédnutí", w_=540, h=1170)
    hraj(J, mluv(J, t, -.30, .15, 8, [(-1, "telefon", dict(strana="L", L=(-.02, -.36, 1.30), Ld=(.08, -.12, 1), Lp=(.05, -1, .05), pest=(8, 24))), (Z(1) + .1, "krc", {}), (Z(1) + 1.15, "sem", dict(strana="R"))], pohled="kam", nalada=.25))
    if t < Z(1) + .1:
        v_ruce(TEL, J, "L", T((0, -.022, .03)))


@zaber("studio", Z(2) - .1, Z(3) - .12, ((.30, -.62, 1.40), (.98, 1.35, 1.10), 33), k2=((1.0, 0, 0), (1.09, .01, 0)), ost=((.9, 1.4, 1.1), 4), bez=("zidle",))
def u3(t):
    kresli("monitor", "moje_videa", u=(t - Z(2) - .5) / 3.6)
    z = S(2, "vůbec")
    hraj(A, cici(t, (.22, 1.30, .765), 62 - 40 * w(t, z), krk=(26 * w(t, Z(2) + .3, z), 8 * w(t, S(2, "další")), 0), tlapky={"P.L": (.05, -.18, .10 + .1 * abs(math.sin(t * 9)), -20)} if VYSTRAH(t, S(2, "chytla"), S(2, "a")) else None))
    hraj(J, sed(J, 1.62, .72, 158, .47, look=(.92, 1.5, 1.1) if t < z else tuple(kam.location), Usmev=.5 - .7 * w(t, S(2, "další")), OboDolu=.6 * w(t, S(2, "další")), Mrk=mrk_pravidelne(t, "J"), Udiv=.8 * CAS.usta(t, "J") / 3, hlava=(0, 6 * w(t, S(2, "další")))))


@zaber("studio", Z(3) - .12, S(3, "Dan") - .15, ((.86, 1.72, 1.42), (1.02, .1, 1.08), 42), k2=((1.0, 0, .01), (1.08, 0, 0)), ost=((1.0, .5, 1.2), 2.2), bez=("monitor", "lampicka", "ovladac", "kachna", "sluchatka", "klavesnice", "kaktus"))
def u4(t):
    z = S(3, "pustil")
    hraj(J, sed(J, .98, .52, 180, .47, L=(.84, .90, .80), R=(1.14, .92, .80 + .10 * puls(t, z - .1, .12, .02, .08)), Ld=(0, 1, -.1), Rd=(0, 1, -.1), bend=10 + 5 * w(t, z - .3), look=(1.0, 1.6, 1.12 + .3 * (1 - w(t, z - .6))), Udiv=.8 * CAS.usta(t, "J") / 3, OboNahoru=.3 + .5 * w(t, z), Usmev=.2 + .3 * w(t, z), Mrk=mrk_pravidelne(t, "J"), tilt=8 * w(t, Z(3) + .3, z)))
    hraj(A, cici(t, (1.70, .32, .50), 196, krk=(-14 + 22 * w(t, z), -8, 0), Zornice=1.))


@zaber("studio", S(3, "Dan") - .15, Z(4) - .1, ((.92, -.15, 1.28), (.92, 1.5, 1.12), 34), k2=((1.0, 0, 0), (1.12, 0, 0)), ost=((.92, 1.4, 1.1), 5), bez=("zidle",))
def u5(t):
    a, b = S(3, "sedmdesát"), E(3)
    c = float(k(t, (S(3, "Shorts"), 0.), (b - .15, 1., "o")))
    kresli("monitor", "prehravac", u=t - S(3, "Dan"), zhl=75_000_000 * c, hlava=int(t * 6) % 2 if t < a else 0)
    hraj(A, cici(t, (.36, 1.02, .765), 178, krk=(-22, -6, 0)))


@zaber("studio", Z(4) - .1, Z(5) - .15, ((.10, -2.35, 1.52), (.12, 0, 1.47), 25), k2=((1.02, 0, 0), (1.06, 0, 0)), ost=((.1, -.3, 1.5), 2.8))
def u6(t):
    z = S(4, "šest")
    hraj(J, mluv(J, t, -.12, -.12, 6, [(-1, "klid", {}), (Z(4) + .02, "mavni", dict(strana="L", L=(.16, -.36, 1.56), pest=(2, 24)))], pohled="kam", nalada=.7))
    p = float(k(t, (z - .12, 0.), (z + .08, 1., "o")))
    hraj(A, cici(t, (.56, -.30, 1.03), 6, tlapky={"P.R": (-.05 - .17 * p, -.17 + .04 * p, .06 + .44 * p, -20 * p)}, krk=(0, -6 * p, 6 * p), Usmev=.8))


@zaber("studio", Z(5) - .15, S(5, "a") - .05, ((-.35, -2.75, 1.38), (.15, 0, 1.22), 31), k2=((1.0, 0, 0), (1.06, .005, 0)), ost=((0, -.1, 1.3), 3.2))
def u7(t):
    kresli("monitor", "prehravac", u=6.2, zhl=75_000_000)
    hraj(J, mluv(J, t, .05, .05, -4, [(-1, "bok", {}), (Z(5) + .15, "vyklad", {}), (S(5, "po"), "sem", dict(strana="R"))], pohled="kam", nalada=.6))


@zaber("studio", S(5, "a") - .05, Z(6) - KARTA - .1, ((1.05, -3.05, 1.42), (.75, .5, 1.12), 34), k2=((1.0, 0, 0), (1.08, 0, 0)), ost=((.8, .3, 1.2), 4), trhni=((S(5, "YouTube") - .02, .012),), bez=("zidle",))
def u8(t):
    kresli("monitor", "prehravac", u=7.5, zhl=75_000_000)
    z, n = S(5, "YouTube"), S(5, "neshodne")
    dopad = float(k(t, (z - .42, 0.), (z - .02, 1., "i")))
    hraj(J, mluv(J, t, .22, .35, -14, [(-1, "sem", {}), (S(5, "přidám"), "ukaz", dict(na=(1.3, .5, 1.1), strana="L")), (S(5, "protože"), "krc", {})], pohled=lambda t: "kam" if t < z - .5 or t > n + .2 else (1.35, .5, 1.45), nalada=.4))
    zv_ = .52 * (1 - dopad)
    hraj(M, mluv(M, t, 1.46, .42, -8 + 8 * w(t, n), [(-1, "drz", dict(vys=1.34, pred=.34, sirka=.27)), (z - .42, "drz", dict(vys=1.02, pred=.40, sirka=.27)), (z + .5, "bok", {}), (n - .2, "zkriz", {})], pohled=lambda t: (.3, .3, 1.6) if t > z + .5 else (1.35, 0, .9), nalada=.5, tvar=dict(OboDolu=.5 * w(t, n - .1))))
    if t < z - .02:
        dej(KN_Z, T((1.42, .02, 1.16 + zv_ * .6)) @ R4(-6, -6))
    else:
        dej(KN_Z, T((1.30, 1.16, .84)) @ R4(8, -90))
    p = float(k(t, (z - .02, 0.), (z + .14, 1., "o"), (z + .34, 0., "i")))
    hraj(A, cici(t, (.52, 1.22, .765 + .22 * p), 24, krk=(-20, 0, 0), Udiv=.8 * p, Zornice=1. if t > z else .5, usi=20 * p))


# ---------------------------------------------------------------------------- kapitoly: klapka a další pokus
def karta(n, t0):
    """Klapka před objektivem: cvakne a zmizí dolů."""
    def f(t):
        u = t - t0
        x = float(k(u, (0., -.62), (.16, 0., "o"), (1.02, 0.), (1.26, -.75, "i")))
        if u > 1.26:
            return
        B = pred_kamerou(.0, x - .03, 1.02) @ R4(0, 0, -3 + 2 * w(u, .5))
        a = float(k(u, (.16, 26.), (.40, 30.), (.50, 0., "i")))
        dej(KL, B), dej(KLR, B @ T((-.31, 0, .264)) @ Ry(-a).to_4x4())
        for o, z in zip(KT[n], (.125, -.03, -.165)):
            dej(o, B @ T((0, -.0135, z)))
    return f


CK = ((-.72, -2.75, 1.42), (-1.92, .9, 1.42), 40)
_K = lambda n: Z({1: 6, 2: 23, 3: 30, 4: 41, 5: 52, 6: 64}[n]) - KARTA


@zaber("studio", _K(1) - .1, Z(6) - .05, CK, k2=((1.0, 0, 0), (1.05, -.01, .0)), ost=((-1.6, .7, 1.4), 7), trhni=((_K(1) + .5, .008),))
def karta1(t):
    t0 = _K(1) - .1
    karta(1, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62)
    hraj(J, mluv(J, t, -1.12, .28, 40, [(-1, "bok", {}), (t0 + 1.25, "ukaz", dict(na=(-2.1, .4, .25), strana="R")), (t0 + 2.0, "vyklad", dict(bend=-2)), (t0 + 3.15, "krc", {}), (t0 + 3.75, "klid", dict(bend=4))], pohled=lambda t: "kam" if t > t0 + 3.6 else (-2.1, 1.2, 2.25), nalada=.8 - 1.0 * w(u, 3.0), tvar=dict(Udiv=.5 * w(u, 2.0, 2.8))))
    z = w(u, 2.35, 3.25, .3, .2)
    na_skrini(t, 10, krk=(-12, 12 - 30 * z, 0), Mnau=z, Mrk=max(z, mrk_pravidelne(t, "A")), Usmev=.3)


@zaber("studio", _K(2) - .1, Z(23) - .05, CK, k2=((1.0, 0, 0), (1.05, -.01, -.01)), ost=((-1.6, .7, 1.4), 7), trhni=((_K(2) + .4, .008), (_K(2) + 2.45, .012)))
def karta2(t):
    t0 = _K(2) - .1
    karta(2, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62)
    z = 2.45                                                        # kocour chňapne
    ch = float(k(u, (z - .12, 0.), (z, 1., "o")))
    ryb = V((-2.02 + .05 * math.sin(u * 5), .80, 2.24 + .05 * math.sin(u * 7)))
    if u < z:
        a, b = V((-1.22, -.06, 1.12)), V((-2.02, .72, 2.72))
        dej(PRUT[""], na_usecku((0, -.81, .40), (0, .71, 1.9), a, b))
        mezi(LANKO, b, ryb + V((0, 0, .16)))
        dej(RYBA, T(ryb) @ R4(20 * math.sin(u * 4), 0) @ Rx(82).to_4x4())
        hraj(J, mluv(J, t, -1.05, .05, 36, [(-1, "drz", dict(L=(-1.12, -.16, 1.20), R=(-1.30, .02, 1.06), pest=(58, 58)))], pohled=tuple(ryb), nalada=.8))
    else:
        v = u - z                                                   # prut vyletí nahoru za rybou
        if v < .5:
            dej(PRUT[""], T((-1.7 - 1.2 * v, .5 + v, 1.6 + 5.0 * v - 3 * v * v)) @ R4(40, 0, 300 * v) @ T((0, 0, -1.2)))
        r_ = V((SK[0] + .10, SK[1] - .23, 2.10))
        dej(RYBA, T(r_) @ R4(90, 0, 8 * math.sin(u * 16) * (u < 3.6)))
        hraj(J, mluv(J, t, -1.05, .05, 36, [(-1, "drz", dict(vys=1.3)), (t0 + z, "jasot", dict(hip=(-1.05, .05, .97))), (t0 + z + .55, "drz", dict(vys=1.10, sirka=.12)), (t0 + 3.55, "klid", dict(bend=7))], pohled=lambda t: (-1.3, -.2, 1.1) if VYSTRAH(t - t0, z + .5, 3.2) else "kam" if t - t0 > 3.7 else (-2.1, 1.1, 2.2), nalada=-.2, tvar=dict(OboNahoru=.9, Udiv=.55 * w(u, z, z + .5))))
    na_skrini(t, 6, krk=(6 * math.sin(u * 4) * (u < z), 6 * (1 - ch) + 16 * ch, 0), telo=(0, -.10 * ch, 0), tlapky={"P.R": (-.05, -.17 - .18 * ch * (u < z + .2), .02 + .28 * ch * (u < z + .2), -20 * ch)} if u < z + .2 else None, Zornice=1., Usmev=.9 * w(u, z), Mrk=mrk(u, 3.2, 3.5))


@zaber("studio", _K(3) - .1, Z(30) - .05, CK, k2=((1.0, 0, 0), (1.05, -.01, -.01)), ost=((-1.6, .7, 1.4), 7), trhni=((_K(3) + .4, .008),))
def karta3(t):
    t0 = _K(3) - .1
    karta(3, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62)
    f = w(u, 1.45, 99, .5)
    B = T((-1.32, -.06, 1.18)) @ R4(-142, -18, 0)                    # větrák míří na kocoura
    dej(VETRAK[""], B), dej(VETRAK["lopatky"], B @ T((0, -.035, .365)) @ Ry(u * u * 260 % 360).to_4x4() @ T((0, .035, -.365)))
    hraj(J, mluv(J, t, -1.02, -.12, 36, [(-1, "drz", dict(L=(-1.18, -.24, 1.16), R=(-1.42, .02, 1.16)))], pohled=lambda t: "kam" if t > t0 + 3.6 else (-2.1, 1.1, 2.2), nalada=.9 - 1.1 * w(u, 3.0), tvar=dict(OboDolu=.5 * w(u, 3.0))))
    L = []
    g = random.Random(5)
    for i in range(16):                                              # papíry ze stolu letí kolem kočky
        z0, v = 1.55 + i * .11, g.uniform(2.2, 3.2)
        q = u - z0
        if q > 0:
            x = .3 - v * q - 1.2 * q * q * .4
            L.append(T((x, .62 + .5 * g.random() - .3 * q, 1.0 + 1.5 * g.random() + .35 * math.sin(q * 6 + i))) @ R4(q * 260 + i * 40, q * 330 + i * 70, q * 200))
    if L:
        PAPIRY.set(L)
    na_skrini(t, 24, krk=(8, -8 * f, 0), usi=26 * f, Mrk=1. if u > 1.9 else mrk_pravidelne(t, "A"), Usmev=.5 + .5 * f, ocas=(0, -28 * f), mavni=(10, math.floor(t * 12) / 12 * (4 + 8 * f)))


@zaber("studio", _K(4) - .1, Z(41) - .05, ((-.60, -3.25, 1.45), (-1.90, .9, 1.22), 46), k2=((1.0, 0, 0), (1.05, -.01, .01)), ost=((-1.8, .8, 1.4), 8), trhni=((_K(4) + .4, .008), (_K(4) + 2.35, .03)), dvojky=False)
def karta4(t):
    t0 = _K(4) - .1
    karta(4, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62)
    dej(ZEBRIK, T((-1.42, .62, 0)) @ R4(-70, -14))
    z0, z1 = 1.95, 2.45                                              # Jarpos skočí sám a dopadne na terč
    if u < z0:
        hraj(J, sed(J, -2.62, 1.30, 0, 1.955, fL=(-2.50, .86, 1.62, 6, 30), fR=(-2.74, .86, 1.62, -6, 30), L=(-2.42, 1.10, 2.10), R=(-2.84, 1.10, 2.10), bend=8 + 24 * w(u, 1.55, 99, .35), look=(-2.3, .4, .3), Usmev=.4, OboNahoru=.8, Mrk=mrk(u, 1.5)))
    elif u < z1:
        s_ = (u - z0) / (z1 - z0)
        p = oblouk(u, z0, z1, (-2.62, 1.05, 2.05), (-2.05, .40, .46))
        hraj(J, lezi(J, p.x, p.y, p.z - .13, 90 * s_, pitch=-10 - 78 * s_, L=tuple(p + V((.5, 0, .5))), R=tuple(p + V((-.5, 0, .5))), fL=(p.x + .3, p.y - .5, p.z - .3, 60 * s_, -40), fR=(p.x + .1, p.y - .6, p.z - .2, 60 * s_, -40), Udiv=1., OboNahoru=1.))
    else:
        o_ = .10 * abs(dozniva(u, z1, 1., 2.6, 6))
        hraj(J, lezi(J, -2.02, .40, .20 + o_, 90, hlava=(24 * w(u, 3.0), 0), Mrk=1. if u < 2.95 else mrk(u, 3.5), Usmev=-.3, Udiv=.35 * (u < 2.9), L=(-2.30, .02, .34 + o_), R=(-2.30, .78, .34 + o_)))
    na_skrini(t, -2, krk=(-30 + 34 * w(u, 1.95, 2.9, .3, .25), 26 * w(u, 2.0, 3.0), 0), Zornice=1. if u > 2 else .5, Udiv=.5 * w(u, 2.35, 2.9), Mrk=mrk(u, 3.35))


@zaber("studio", _K(5) - .1, Z(52) - .05, CK, k2=((1.0, 0, 0), (1.05, -.01, -.01)), ost=((-1.6, .7, 1.4), 7), trhni=((_K(5) + .4, .008), (_K(5) + 2.62, .012), (_K(5) + 3.38, .018)))
def karta5(t):
    t0 = _K(5) - .1
    karta(5, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62)
    z0, z1, z2, z3 = 2.22, 2.72, 3.02, 3.48                          # váza dolů do náruče, kachna na hlavu
    pv = V((-1.86, 1.16, 1.955))
    if u < z0:
        p, r_ = pv + V((.05 * w(u, 1.7, 99, .5), -.10 * w(u, 1.7, 99, .5), 0)), 0
    elif u < z1:
        p, r_ = oblouk(u, z0, z1, pv + V((.05, -.12, 0)), (-1.52, -.02, 1.06)), 50 * (u - z0)
    else:
        p, r_ = V((-1.52, -.02, 1.06 - .04 * puls(u, z1, .05, .04, .12))), 0
    dej(VAZA, T(p) @ R4(0, 0, r_))
    pk = V((-1.66, 1.12, 1.955))
    if u < z2:
        dej(KACHNA, T(pk) @ R4(30))
    elif u < z3:
        dej(KACHNA, T(oblouk(u, z2, z3, pk + V((.04, -.12, 0)), (-1.20, .12, 1.95))) @ R4(30, 260 * (u - z2)))
    else:
        dej(KACHNA, T(oblouk(u, z3, z3 + .55, (-1.20, .12, 1.95), (-.72, -.30, .10))) @ R4(30 + 300 * (u - z3), 420 * (u - z3)))
    hraj(J, mluv(J, t, -1.18, .22, 34, [(-1, "bok", {}), (t0 + 1.9, "stop", dict(strana="R", R=(-1.55, -.02, 1.75))), (t0 + 2.42, "drz", dict(L=(-1.38, -.10, 1.14), R=(-1.66, .08, 1.14)))], pohled=lambda t: "kam" if t - t0 > 3.85 else (-1.9, 1.1, 2.1) if t - t0 < z1 or t - t0 > z1 + .25 else (-1.5, 0, 1.1), nalada=.2,
              tvar=dict(Mrk=lambda t: 1. if VYSTRAH(t - t0, z3, z3 + .22) else 0., Udiv=lambda t: .8 if VYSTRAH(t - t0, 1.85, z1) or t - t0 > z3 else 0., OboNahoru=.8)))
    a, b = w(u, 1.62, z0 + .05, .2, .15), w(u, z2 - .3, z2 + .05, .15, .15)
    na_skrini(t, 24 + 6 * b, krk=(18, 14, 0), tlapky={"P.L": (.05 + .08 * a + .12 * b, -.20 - .14 * a - .12 * b, .12 * (a + b), 0)} if a + b > .02 else None, Usmev=.8, Privrene=.6 * w(u, z3))


@zaber("studio", _K(6) - .1, Z(64) - .05, ((-.72, -2.95, 1.36), (-1.92, .9, 1.12), 44), k2=((1.0, 0, 0), (1.05, -.015, .01)), ost=((-1.6, .7, 1.2), 7), trhni=((_K(6) + .4, .008),))
def karta6(t):
    t0 = _K(6) - .1
    karta(6, t0)(t)
    u = t - t0
    KAM_(-.10, .55, -62, naklon=26 * w(u, 1.6, 99, .5))
    d_ = .012 * math.sin(math.floor(u * 6) / 6 * 2.6)
    hraj(J, lezi(J, -2.02, .40, .20, 90, hlava=(16, 0), Mrk=1., Usmev=.15, Udiv=.3 + .3 * (math.floor(u * 6) % 8 < 4), L=(-2.14, .20, .52 + d_), R=(-2.16, .56, .52 + d_), Ld=(-.6, .5, -.2), Rd=(-.6, -.5, -.2)))
    na_skrini(t, 0, krk=(-10 + 14 * w(u, 2.6, 3.4), 22 * (1 - w(u, 2.6, 3.4)), 0), Mrk=mrk(u, 3.1), Usmev=.2)
    dej(KACHNA, T((-1.72, .46, .215)) @ R4(200))
    if u > 1.7:
        nadpis("popisek", None, s="o 3 hodiny později", vel=84, barva=(255, 214, 102), mer=pop(u, 1.7), dx=330, dy=330)
    for i in range(3):                                              # chrápe
        q = (u - 1.9 - .45 * i) % 1.8 / 1.8
        if u > 1.9 + .45 * i:
            nadpis("popisek", (-2.62, .30, .62), s="Z", vel=70 + 14 * i, barva=(214, 226, 255), dx=-20 + 46 * q + 26 * i, dy=-20 - 150 * q, uhel=14 - 24 * q, mer=min(1., q * 5), alfa=min(1., (1 - q) * 2.5))


if __name__ == "__main__":
    main()
