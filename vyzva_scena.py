"""Výzva na Instagram „Vymysli nám příběh!“ (15 s, 9:16): Kuba vyzve diváka, Markéta ukáže, kam psát, a Jarda slíbí rozanimovat komentáře s nejvíc lajky. Arny zatím lajkuje sám sebe.
Spuštění: POSTEL_OUT=složka [ST=časy] blender -b --factory-startup -P vyzva_scena.py -- <část> <částí>
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vyzva_svet import *          # noqa: E402,F403
from vyzva_cas import *           # noqa: E402,F403

jadro3d.KONEC = KS.KONEC = KONEC
KS.USTA.clear()                                                # pusy podle nového hlasu
for c_ in "KMJA":
    KS.USTA[c_] = np.zeros(int(KONEC * FPS) + 3)
for i_, (kdo_, _) in enumerate(VETY):
    a_ = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/L{i_:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    e_ = np.sqrt(np.convolve(a_ ** 2, np.ones(120) / 120, "same"))[::100]
    e_, n_ = np.minimum(1, e_ / np.sort(e_)[int(.9 * len(e_))]), round(ZAC[i_] * FPS)
    KS.USTA[kdo_][n_:n_ + len(e_)] = np.maximum(KS.USTA[kdo_][n_:n_ + len(e_)], e_)
s_ = math.sin
ZALUDNENI = ("lampy",)                                         # lustr by visel přes Hrad


def zacni(t, kdo, co=(), bez=()):
    nalada(.55)
    SV_BOX.data.energy = 0
    A.arm.scale = (1, 1, 1)
    scena(kdo, co, tuple(bez) + ZALUDNENI)
    dym(t)


def sedi(q, x, t, y=1.33, **kw):
    """Dospělý sedí na gauči, chodidla na zemi, ruce na kolenou."""
    sg = 1 if q is J else .93
    d = dict(hip=(x, y, SED + .115), yaw=0, pitch=-6, bend=8 + .6 * s_(t * 1.9 + x), hlava=(0, 0), L=(x + .17, y - .36, .66), R=(x - .17, y - .36, .66), Ld=(-.15, -.9, -.35), Rd=(.15, -.9, -.35), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=(.8, .3, -.4), Rpole=(-.8, .3, -.4), pest=(18, 18), fL=(x + .13 * sg, y - .50, .12, 7, 0), fR=(x - .13 * sg, y - .50, .12, -7, 0), kolena=(0, -1, .5))
    d.update(kw)
    return d


def zena(t, p, **obl):
    vlasy(lambda t_: {**p(t_), **obl}, t)


# ============================================================================ A: divák je na dně krabice a rodina ho objevila
def a(t):
    zacni(t, (J, M, K, A), ("box",), ("stolek", "polstare"))
    x, y = XG, .30
    krabice(T(x, y, .0), [-38 - 6 * s_(t * 3 + i) * math.exp(-t * 2) for i in range(4)])
    C = V((x + .01, y - .100, .050))
    SV_BOX.location, SV_BOX.data.energy = (x, y - .02, .20), 1.5
    jo = float(k(t, (.26, 0.), (.40, 1., "o"), (2., 1.)))      # „Hej, ty!“
    dal = float(k(t, (0, 0.), (.35, 1., "o"), (3, 1.)))
    hraj(K, {**klek(K, x - .03, y + .60, 0, bend=26 + 6 * dal + 5 * jo, L=(.16, -.34, .235), R=(-.16, -.34, .235), look=C, tilt=5 * s_(t * 4), pest=(20, 20)), **tvar(t, "K", 1., Udiv=.45 * jo, OboNahoru=.4 + .6 * jo, Mrk=0)})
    hraj(J, {**stuj(J, x - .47, y + .80, 22, bend=40 + 5 * dal, look=C, tilt=-5), **tvar(t, None, .5 + .5 * jo, Udiv=.35 * jo, OboNahoru=.3 + .5 * jo)})
    zena(t, lambda t_: stuj(M, x + .45, y + .86, -22, bend=38 + 5 * dal, look=C, tilt=6), Usmev=.5 + .5 * jo, Udiv=.3 * jo, OboNahoru=.3 + .5 * jo, Mrk=mrkani(t, .9))
    arny(t, (x + .225, y + .37, .13), -14, krk=(0, 26, 0), hl=(0, 16, 6 * s_(t * 3)), Zornice=.3 + .5 * jo, Usmev=.5)
    kamera(C, (x + .01, y + .30, 1.02), 88 - 7 * dal, roll=1.5 * s_(t * 2.2))
    svetla(1.35, .8, vyska=-.5)


# ============================================================================ B: Kuba přistrčí krabici divákovi, vykoukne z ní Arny
def b(t):
    je = t > T_ARNY - .05
    zacni(t, (J, M, K) + ((A,) if je else ()), ("box", "srd"))
    for o in SVET["stolek"]:
        o.hide_render = o.name.startswith("Casopisy")
    x, u = XG - .01, t - STRIHY[1][1]
    pos = float(k(t, (1.45, 0.), (1.80, 1., "o"), (9, 1.)))    # krabice se přisune k divákovi
    bum = float(k(t, (T_ARNY - .05, 0.), (T_ARNY + .08, 1., "o"), (9, 1.)))
    tr = w(t, 1.90, T_ARNY, .10, .05) * s_(2 * math.pi * 9 * t)      # něco se v ní vrtí
    kb = V((x, .50 - .16 * pos, .385 + .035 * puls(t, T_ARNY, .05, .02, .20)))
    Mb = T(kb) @ R4(-4 + 2.5 * tr, 0, 1.5 * tr)
    krabice(Mb, [-6 - 4 * tr - b_ * bum for b_ in (108, 122, 104, 122)])
    hraj(K, {**stuj(K, x, .94 - .05 * pos, 0, bend=14 * (1 - bum) + 3, look=(x, -2.6, 1.15), tilt=4 * s_(t * 4.5), ramena=8 * bum),
             "L": tuple(V(tuple(Mb @ V((BW / 2 + .012, .06, .17)))).lerp(V((x + .31, .74, 1.02 + .03 * s_(t * 9))), bum)), "R": tuple(V(tuple(Mb @ V((-BW / 2 - .012, .06, .17)))).lerp(V((x - .31, .74, 1.02 - .03 * s_(t * 9))), bum)),
             "Ld": tuple(V((-.10, -.9, -.2)).lerp(V((.3, -.25, 1)), bum)), "Rd": tuple(V((.10, -.9, -.2)).lerp(V((-.3, -.25, 1)), bum)), "Lp": tuple(V((-1, 0, 0)).lerp(V((0, -1, .2)), bum)), "Rp": tuple(V((1, 0, 0)).lerp(V((0, -1, .2)), bum)),
             "Lpole": (.9, .3, -.5), "Rpole": (-.9, .3, -.5), "pest": (5, 5), **tvar(t, "K", 1., Udiv=.3 + .4 * bum, OboNahoru=.6 + .4 * bum, Mrk=mrkani(t, 1.5))})
    kam_ = (x, .30, .75) if t < T_ARNY + .55 else (x, -2.4, 1.1)
    hraj(J, {**sedi(J, XG + .54, t, look=kam_, tilt=-4), **tvar(t, None, .5 + .5 * bum, Udiv=.5 * bum, OboNahoru=.4 + .5 * bum, Mrk=mrkani(t, .35))})
    zena(t, lambda t_: sedi(M, XG - .54, t_, look=kam_, tilt=5), Usmev=.5 + .5 * bum, Udiv=.45 * bum, OboNahoru=.4 + .5 * bum, Mrk=mrkani(t, .9))
    if je:                                                     # Arny vyskočí jako čertík: natáhne se a dopruží
        arny(t, kb + V((0, 0, -.035)), -3, krk=(0, -2, 0), hl=(0, 2, 7 * s_(t * 3)), Zornice=.75, Usmev=.8, Mrk=mrkani(t, .6), usi=8 * bum)
        v = float(k(t, (T_ARNY - .05, .30), (T_ARNY + .07, 1.16, "o"), (T_ARNY + .19, .94), (T_ARNY + .30, 1.), (9, 1.)))
        A.arm.scale = (1 / math.sqrt(v) if v > .8 else 1, 1 / math.sqrt(v) if v > .8 else 1, v)
    letici_srdce(t, T_ARNY, (x, 2.05, .95), n=16, sir=.72, vys=1.0, seme=6, v=1.3, kraj=.3)
    kamera((x + .04 * s_(u), -2.10 - .22 * bum, 1.02), (x, .4, .84), k(u, (0, 44.), (.5, 40., "o"), (2.5, 38.5, "l")), roll=.5 * tr)
    svetla(1.45, 1.1)


# ============================================================================ C: Markéta pošle příběhy psát diváky
XC_ = XG - .03
MISTA = [(-.25, .30, 1.91), (.27, .26, 1.88), (.29, .10, 1.60), (-.29, .10, 1.63), (.24, -.05, 1.12), (.01, .42, 2.08), (-.27, .05, 1.36)]      # kam bubliny doletí (x od osy, y, z)


def letici_srdce(t, t0, od, n=18, sir=.34, vys=1.0, seme=3, v=1., kraj=0.):
    """Srdíčka stoupají ze zdroje, kolébají se a zmizí; kraj = jak moc se vyhnou středu (obličeji)."""
    q = np.random.default_rng(seme).random((n, 5))
    for i, o in enumerate(SRDCE):
        u = (t - t0 - .09 * i) if i < n else -1
        zije = 0 < u < 1.5
        o.hide_render = not zije
        if zije:
            c, d = u / 1.5, q[i]
            d[0] = .5 + .5 * ((2 * d[0] - 1) * (1 - kraj) + kraj * (1 if i % 2 else -1))
            o.matrix_world = T(V(od) + V(((d[0] - .5) * 2 * sir * min(1, c * 2.5) + .03 * s_(u * 6 + 9 * d[1]), -.10 * d[2] - .10 * c, vys * c * (.6 + .6 * d[3])))) @ R4(25 * s_(u * 4 + 6 * d[4]), 0, 18 * s_(u * 5 + 5 * d[1])) @ Z4(v * (.55 + .7 * d[2]) * min(1, u * 7) * min(1, (1 - c) * 5) + 1e-4)


def c(t):
    zacni(t, (J, M, K, A), ("mob", "bub", "srd"))
    u = t - STRIHY[2][1]
    dolu = w(t, T_DOLU, T_BUB + .30, .16, .30)
    bum = float(k(t, (T_BUB - .02, 0.), (T_BUB + .10, 1., "o"), (T_BUB + .45, .35), (99, .35)))

    def p(t_):
        v, q = t_ - STRIHY[2][1], w(t_, T_DOLU, T_BUB + .30, .16, .30)
        takt = s_((t_ - T_DOLU) * 15) * q
        L0, L1 = V((.24, -.30, 1.20 + .05 * s_(t_ * 5))), V((.20, -.36, .98 + .05 * takt))
        D0, D1 = V((-.15, -.55, .75)), V((-.10, -.25, -1))
        return stuj(M, XC_, .42, 3 * s_(t_ * 1.2), bend=3 + 1.5 * s_(t_ * 2.3) + 3 * q, twist=3 * s_(t_ * 1.6), hlava=(4 * s_(t_ * 2.0), -1 + 3 * s_(t_ * 3.3) + 5 * q), tilt=5 * s_(t_ * 1.7),
                    L=tuple(L0.lerp(L1, q)), Ld=tuple(D0.lerp(D1, q)), Lp=tuple(V((-.4, -.3, .8)).lerp(V((-.5, .9, 0)), q)), Lpole=(.85, .3, -.5), R=(-.15, -.33, 1.10 + .02 * s_(t_ * 2.6) - .03 * bum), Rd=(.12, -.28, .95), Rp=(.25, .95, .1), Rpole=(-.85, .3, -.5), pest=(14, 30))
    zena(t, p, **tvar(t, "M", .8, OboNahoru=.5 + .4 * usta(t, "M"), Mrk=mrkani(t, 1.35)))
    mb = V(ruka(M, "R")) + V((.012, -.022, .030))
    Mm = T(mb) @ R4(-10, -14 - 6 * bum, 5)
    VECI["mob"].matrix_world = Mm @ Z4(1.0 + .10 * bum * (1 + s_(t * 40)) * .5)
    for i in range(7):                                         # bubliny vystřelí z displeje a zakotví kolem ní
        t0 = T_BUB + .055 * i
        o = V((XC_, .20, 0)) + V(MISTA[i])
        g = float(k(t, (t0, 0.), (t0 + .34, 1., "o"), (99, 1.)))
        pos = mb.lerp(o, g) + V((0, -.16 * s_(math.pi * g), .05 * s_(math.pi * g) + .010 * s_(t * 3 + i * 2) * g))
        bublina(i, T(pos) @ R4(-7 * s_(i * 2.1), 0, 5 * s_(t * 2.2 + i) + 30 * (1 - g)) @ Z4(max(1e-4, .62 * float(k(t, (t0, 0.), (t0 + .30, 1.10), (t0 + .42, 1.), (99, 1.))))), KOMENTY[i][1])
    letici_srdce(t, T_BUB, mb + V((0, -.02, .05)), sir=.40, vys=.9, kraj=.85)
    hraj(J, {**sedi(J, XG + .46, t, look=(XC_, .3, 1.3)), **tvar(t, None, .8, OboNahoru=.5 + .4 * bum, Udiv=.5 * bum)})
    hraj(K, {**sed_gauc(K, XG - .50, t, look=(XC_, .3, 1.3)), **tvar(t, None, .9, OboNahoru=.5 + .4 * bum, Udiv=.7 * bum)})
    arny(t, (XG - .02, 1.60, .895), 0, hl=(0, 5, 0))
    kamera((XC_ + .04 * s_(u * .8), -1.34 + .03 * u - .10 * bum, 1.50), (XC_, .45, 1.44), k(t, (STRIHY[2][1], 46.), (STRIHY[2][1] + .3, 42., "o"), (T_BUB, 41., "l"), (T_BUB + .25, 48., "o"), (99, 48.)), roll=.6 * s_(t * 38) * puls(t, T_BUB, .02, .03, .22))
    svetla(1.4, 1.15, 1 if t < 99 else -1)


# ============================================================================ D: Jarda slibuje – a komentář s nejvíc lajky ožije
def kapri_draha(x):
    """Z bubliny vpravo, nad Jardovou hlavou doleva a pak rovnou do objektivu (hladká křivka body)."""
    B = [(0, -.02, 1.16), (0, -.02, 1.19), (.24, -.10, 1.32), (.23, -.02, 1.66), (-.04, .06, 1.84), (-.25, -.06, 1.62), (-.18, -.34, 1.38), (.16, -1.30, 1.36), (.60, -2.6, 1.40)]
    B = [V(q) + V((x, 0, 0)) for q in B]

    def f(u):
        v = min(5.999, max(0., u) / 1.14 * 6)
        i, c = int(v), v - int(v)
        a, b, c_, d_ = B[i:i + 4]
        return tuple(.5 * (2 * b + (c_ - a) * c + (2 * a - 5 * b + 4 * c_ - d_) * c ** 2 + (3 * b - a - 3 * c_ + d_) * c ** 3))
    return f


def d(t):
    u, x = t - STRIHY[3][1], XG - .02
    ziv = t >= T_KAPR
    zacni(t, (J, M, K, A) + ((KAPR,) if ziv else ()), ("bub", "srd") + (("rak", "helma", "obl") if ziv else ()))
    nej = float(k(t, (slovo(3, 2), 0.), (T_KAPR - .25, 1.), (99, 1.)))
    jas = w(t, T_KAPR, 99, .10)
    tk = float(k(t, (T_KAPR, 0.), (T_KAPR + .14, 1., "o"), (99, 1.)))
    bu = V((x, .02, 1.19 + .010 * s_(t * 3)))
    L0, R0 = V((.20, -.29, 1.08)), V((-.20, -.29, 1.08))

    def p():
        return stuj(J, x, .44, 3 * s_(t * 1.1), bend=3 + 1.5 * s_(t * 2.1) - 4 * jas, twist=2 * s_(t * 1.7), hlava=(4 * s_(t * 2.1), 2 + 3 * s_(t * 3.1) - 7 * jas), tilt=4 * s_(t * 1.5), ramena=6 * jas,
                    L=tuple(L0.lerp(V((.44, -.22, 1.52)), tk)), R=tuple(R0.lerp(V((-.44, -.22, 1.52)), tk)), Ld=tuple(V((-.10, -.12, 1)).lerp(V((.3, -.2, 1)), tk)), Rd=tuple(V((.10, -.12, 1)).lerp(V((-.3, -.2, 1)), tk)),
                    Lp=tuple(V((-.3, -1, 0)).lerp(V((-.1, -1, 0)), tk)), Rp=tuple(V((.3, -1, 0)).lerp(V((.1, -1, 0)), tk)), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(12, 12))
    hraj(J, {**p(), **tvar(t, "J", .9, OboNahoru=.4 + .5 * jas)})
    for i in range(1, 7):                                      # ostatní komentáře se vznášejí po pokoji
        o = V((x, .55, .06)) + V((MISTA[i][0] * 1.22, MISTA[i][1] + .1, MISTA[i][2] - .06)) + V((.02 * s_(t * 1.3 + i), 0, .025 * s_(t * 1.9 + 2 * i)))
        bublina(i, T(o) @ R4(-9 * s_(i * 2.1), 0, 6 * s_(t * 1.8 + i)) @ Z4(.66 * (1 - .25 * jas)), KOMENTY[i][1] + int(37 * u))
    bublina(0, T(bu) @ R4(0, -4, 2 * s_(t * 2)) @ Z4(max(1e-4, (.92 + .16 * nej) * float(k(t, (0, 1.), (T_KAPR - .06, 1.), (T_KAPR + .04, 1.3), (T_KAPR + .09, 0.), (99, 0.))))), int(1300 + 8699 * nej ** 1.6), 1 + .25 * abs(s_(t * 11)) * (nej < 1))
    if ziv:
        kapr_leti(t, T_KAPR + .03, kapri_draha(x))
        letici_srdce(t, T_KAPR - .02, bu, n=14, sir=.42, vys=.8, seme=5, kraj=.6)
    else:
        letici_srdce(t, slovo(3, 2), bu + V((.0, .03, .07)), n=16, sir=.30, vys=.55, seme=8, v=.7, kraj=.7)
    kp = kapri_draha(x)(max(0, t - T_KAPR)) if ziv else tuple(bu)
    hraj(K, {**sed_gauc(K, XG - .52, t, look=kp), **tvar(t, None, 1., OboNahoru=.6 + .4 * jas, Udiv=.8 * jas)})
    zena(t, lambda t_: sedi(M, XG + .50, t_, look=kp), Usmev=.9, Udiv=.5 * jas, OboNahoru=.5 + .4 * jas, Mrk=mrkani(t, .4))
    arny(t, (XG - .02, 1.60, .895), 0)
    kamera((x - .04 * s_(u * .9), -1.42 - .22 * tk, 1.45), (x, .45, 1.43), k(u, (0, 47.), (.30, 43., "o"), (2.2, 41., "l"), (T_KAPR - STRIHY[3][1] + .25, 50.), (9, 50.)), roll=.8 * s_(t * 41) * puls(t, T_KAPR, .02, .03, .25))
    svetla(1.4, 1.15, -1)


# ============================================================================ E: Arny si dává lajky sám
LAJKY = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
XA_, YA_ = XG - .175, .36


def arny_bub(t):
    """Arnyho vlastní komentář stojí vedle něj na stolku."""
    n = sum(t >= a_ for a_ in TUKY)
    od = min([t - a_ for a_ in TUKY if t >= a_] or [9.])
    Mb = T(XG + .105, YA_ - .03, .745) @ R4(-9, 0, 1.5 * s_(t * 2) - 3 * math.exp(-od * 14)) @ Z4(.86)
    bublina(7, Mb, 1 + n, 1 + .7 * math.exp(-od * 11))
    return Mb, n, od


def e(t):
    u = t - STRIHY[4][1]
    zacni(t, (J, M, K, A), ("bub7", "srd"))
    for o in SVET["stolek"]:
        o.hide_render = o.name.startswith("Casopisy")
    Mb, n, od = arny_bub(t)
    c_ = Mb @ V((-.005, -.045, -.052))
    kdy = [a_ for a_ in TUKY if a_ > t]
    bl = max([puls(t, a_ - .07, .065, .02, .07) for a_ in TUKY])  # tlapka: těsně před srdíčkem → ťuk
    konec = w(t, TUKY[-1] + .10, 99, .20)
    cil = c_ + V((.0, -.055 * (1 - bl), .012 * (1 - bl)))
    k0 = V((XA_, YA_, .385))
    R_ = Rz(14).transposed()
    tl = V(R_ @ (cil - k0))
    kl = V((.052, -.115, 0))
    tl = tl.lerp(kl, konec)
    na = float(k(t, (slovo(4, 1), 0.), (slovo(4, 1) + .22, 1.), (99, 1.)))      # od bubliny ke kameře
    arny(t, k0, 14, tlapky={"P.L": (*tl, -38 * (1 - konec))}, krk=(26 * (1 - na) - 10 * na, 4 - 6 * na, 0), hl=(22 * (1 - na) - 6 * na, 6 * (1 - na) - 4 * na, -8 * na * konec), Privrene=.50, Usmev=(.3 + .9 * na) * (1 - .6 * usta(t, "A")), Zornice=.35, Mrk=puls(t, E(4) + .06, .09, .10, .10),
         zada=(3, 0))
    for i, o in enumerate(SRDCE):                              # každé ťuknutí pustí srdíčko
        v = t - TUKY[i] if i < len(TUKY) else -1
        o.hide_render = not 0 < v < .9
        if 0 < v < .9:
            o.matrix_world = T(c_ + V((.07 + .04 * v + .05 * s_(i * 2.3), .05, .10 + .36 * v ** .8))) @ R4(20 * s_(i + v * 5), 0, 16 * s_(i * 2 + v * 6)) @ Z4((.55 + .12 * (i % 3)) * min(1, v * 9) * min(1, (.9 - v) * 5) + 1e-4)
    A0 = (XA_, YA_, .85)
    nec = w(t, slovo(4, 2), 99, .25)
    hraj(J, {**sedi(J, XG + .50, t, look=A0 if t < E(4) - .1 else (XG, -1, 1.0)), **tvar(t, None, .2, Privrene=.0, OboNahoru=.8 * nec, Mrk=max(mrkani(t, .5), .45 * nec))})
    zena(t, lambda t_: sedi(M, XG - .50, t_, look=A0, tilt=6 * nec), Usmev=.7, OboNahoru=.4 + .5 * nec, Mrk=mrkani(t, 1.1))
    hraj(K, {**sed_gauc(K, XG + .02, t, look=A0), **tvar(t, None, 1., Udiv=.5 * nec, OboNahoru=.7)})
    kamera((XG - .01, -1.12 + .05 * u, .86), (XG - .01 - .02 * na, .36, .705), k(u, (0, 45.), (.28, 41.5, "o"), (2.6, 41., "l")))
    svetla(1.4, 1.15)


# ============================================================================ F: všichni zvou k psaní, srdíčko přistane Arnymu na čumáku
TEXT = "Tvůj příběh…"


def f(t):
    u = t - STRIHY[5][1]
    zacni(t, (J, M, K, A, KAPR), ("velka", "srd", "rak", "helma", "obl"))
    for o in SVET["stolek"]:
        o.hide_render = o.name.startswith("Casopisy")
    n = int(np.clip((t - 13.28) / .062, 0, len(TEXT)))
    VECI["velka_t"].data.body = TEXT[:n] + ("|" if n < len(TEXT) or (t * 2.6) % 1 < .55 else " ")
    VEL.matrix_world = T(XG, .95, 1.93 + .010 * s_(t * 2.4)) @ R4(0, 4, 1.2 * s_(t * 1.9)) @ Z4(max(1e-4, pop(t, STRIHY[5][1] + .04)))
    takt = s_((t - 13.1) * 11)
    ma_ = w(t, 13.2, 99, .25)
    hraj(J, {**sedi(J, XG + .54, t, look=(XG, -2.6, 1.2), tilt=3 * s_(t * 3)), "L": (XG + .70, 1.00, 1.00 + .26 * ma_), "Ld": (.15 + .35 * takt, -.3, 1), "Lp": (0, -1, .1), "Lpole": (.9, .2, -.5), **tvar(t, None, 1., Udiv=.45 + .15 * takt, OboNahoru=.6)})
    zena(t, lambda t_: {**sedi(M, XG - .54, t_, look=(XG, -2.6, 1.2), tilt=-4 * s_(t_ * 2.6)), "R": (XG - .70, 1.00, 1.00 + .24 * ma_), "Rd": (-.15 + .35 * s_((t_ - 13) * 11), -.3, 1), "Rp": (0, -1, .1), "Rpole": (-.9, .2, -.5)}, Usmev=1., Udiv=.45, OboNahoru=.6, Mrk=mrkani(t, 2.1))
    hop = abs(s_((t - 13.1) * 8.5)) * ma_
    hraj(K, {**sed_gauc(K, XG + .01, t, look=(XG, -2.6, 1.1)), "hip": (XG + .01, 1.28, SED + .07 + .05 * hop), "L": (XG + .25, 1.10, 1.02 + .10 * hop), "R": (XG - .23, 1.10, 1.02 + .10 * hop), "Ld": (.2, -.2, 1), "Rd": (-.2, -.2, 1), "Lp": (0, -1, 0), "Rp": (0, -1, 0), **tvar(t, None, 1., Udiv=.75, OboNahoru=.8)})
    k0 = V((XG - .02, .36, .385))
    sed_ = float(k(t, (T_NOS - .06, 0.), (T_NOS + .03, 1., "o"), (99, 1.)))
    arny(t, k0, 2, hl=(0, -3 + 5 * sed_, 5 * s_(t * 1.5) * (1 - sed_)), Privrene=.5 * (1 - sed_), Usmev=.9 * (1 - sed_), Zornice=.35 + .35 * sed_, usi=14 * sed_, Mrk=0.)
    bpy.context.view_layer.update()
    nos = (A.arm.matrix_world @ A.P["head"].matrix @ A.arm.data.bones["head"].matrix_local.inverted()) @ V((0, -.232, .395))
    q = float(k(t, (STRIHY[5][1], 0.), (T_NOS, 1., "o"), (99, 1.)))
    pm = V((XG + .62, -.2, 1.05)).lerp(nos, q) + V((.16 * s_(q * 9), 0, .12 * s_(q * 13))) * (1 - q)
    kd = lambda v: (XG - 1.35 + 2.2 * v, 1.95 - .10 * s_(v * 2), 1.56 + .10 * s_(v * 5))      # kapr proletí nad hlavami
    kapr_leti(t, STRIHY[5][1] + .25, kd, .8)
    letici_srdce(t, 13.2, (XG, 2.05, 1.0), n=17, sir=.72, vys=1.0, seme=11, kraj=.35)
    SRDCE[17].hide_render = False                              # jedno srdíčko přistane Arnymu na čumáku
    SRDCE[17].matrix_world = T(pm + V((0, -.022, -.004))) @ R4(0, 0, 14 * s_(t * 9) * (1 - sed_)) @ Z4(.72 + .25 * puls(t, T_NOS, .04, .02, .18))
    kamera((XG, -2.98 + .09 * u, 1.18), (XG, .6, 1.10), k(u, (0, 46.), (.32, 43.5, "o"), (2, 42.5, "l")))
    svetla(1.4, 1.15)


if __name__ == "__main__":
    A_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:][:2]]
    renderuj(zabery([(a_, b_, globals()[n]) for n, a_, b_ in ZABERY]), *A_)
