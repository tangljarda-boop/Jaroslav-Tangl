"""
„Vánoce napůl“, díl 1 (YouTube Short 9:16, 60 s): kohout místo anděla, večeře potichu a nahlas, dárky a kohoutí mše, Tři králové na velbloudech ve výtahu.

Spuštění:  blender -b --factory-startup -P kultura_dil1.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=2
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_rezie import *          # noqa: E402,F403

ZAC = [.10, 3.40, 10.45, 16.35, 17.50, 19.95, 24.42, 26.65, 32.75, 34.50, 42.70, 45.25, 47.75, 51.15, 54.60]
priprav_dil(1, ZAC)
C2, C3, C4, C4B, C5, C6, C7, C8, C8B, C9, C9B, C10, C11, C12, C12B, C13, C13B, C14, C15, C16, C17, C18, C19 = 3.36, 5.96, 10.42, 11.62, 12.98, 16.25, 19.92, 24.38, 25.22, 26.62, 27.56, 30.12, 32.66, 34.46, 35.48, 38.78, 40.72, 42.56, 45.14, 47.66, 51.06, 54.52, 59.14
T_SKOK, T_KLOV, T_KOK, T_CINK = 8.52, 9.02, 9.44, 46.02          # kohout vyskočí, klovne do bubliny, zakokrhá; výtah cinkne

KO = Kohout()
VE = [Velbloud(0, CERV, ZLUT, LIST[0]), Velbloud(1, AZU, ZLUT, CERV), Velbloud(2, bpy.data.materials["d_fial"], KRV, bpy.data.materials["e_zluta"])]
KR = [Kral(0, {"kuze": "#E8B48C", "vlasy": "#F1EEE8", "vousy": "#F1EEE8", "oboci": "#D9D4CB"}, "#2B4FA8", "#7A1F3D", "#F4B942"),
      Kral(1, {"kuze": "#DDA078", "vlasy": "#7A3B1C", "vousy": "#8A4520", "oboci": "#5E2C14"}, "#1F7A48", "#E8A52B", "#FFE08A"),
      Kral(2, {"kuze": "#6A3E27", "vlasy": "#1C1412", "vousy": "#1C1412", "oboci": "#15100E"}, "#C8472B", "#5B2A86", "#F4B942")]


def trh(t, *K_):
    """Kohoutí hlava: trhne se do nové polohy a drží; K_ = (čas, (otočení, sklon, úklon))."""
    v = np.array(K_[0][1], float)
    for t0, b in K_[1:]:
        u = ease(min(1, max(0, (t - t0) / .085)))
        v = v * (1 - u) + np.array(b, float) * u
    return tuple(v)


XK1, XR1 = -.42, .37                                           # Kubmod a kohout na gauči


def kohout_sedi(t):
    """Kohout stojí na gauči a prohlíží si diváka i Kubmoda."""
    h = trh(t, (-9, (-80, 2, 0)), (.26, (-10, 0, 0)), (.50, (-6, 7, 3)), (.98, (-58, 0, 0)), (1.62, (-12, -4, -12)), (2.30, (-66, 6, 0)), (2.72, (0, 0, 10)), (3.9, (-30, 0, 0)), (4.7, (20, 0, -10)), (5.4, (0, 4, 0)))
    return dict(X=T(XR1, .02, SED - .008) @ R4(6), hlava=h, krk=.12 + .06 * math.sin(t * 2.2), vicko=max(.16, mrk(t, .36, .44, 1.7, 2.9, 4.4)), oci=(0, 0), zobak=.75 * puls(t, .52, .05, .05, .08) + .6 * puls(t, 2.78, .05, .06, .08))


# ============================================================================ 1) mami, proč máme na gauči kohouta?
def Z1(t):
    scena((K,), [*KO.poza(**kohout_sedi(t))])
    okoli(t, cara=0, cz=0, es=0)
    svetla(CARA=0)
    kamera(k(t, (0, (.20, -.86, 1.20)), (.60, (.24, -.80, 1.19), "l"), (1.10, (-.02, -3.0, 1.16)), (C2, (-.02, -2.72, 1.16), "l")), k(t, (0, (.29, -.16, 1.17)), (.60, (.34, -.16, 1.17), "l"), (1.10, (-.03, .1, 1.03))), k(t, (.6, 38.), (1.1, 46.)), roll=k(t, (.6, 0.), (.85, -4.), (1.1, 0.)), t=t)

    def poza(t):
        z = w(t, 1.18, 99, .20)                                # ukazuje na kohouta
        o = w(t, 2.34, 99, .16)                                # „kohouta?!“ už do kamery
        b = (XK1, .0)
        d = sed_k(XK1, t, side=-7 * (1 - .4 * o), hlava=(62 - 50 * o, -4 - 6 * o), tilt=-5 * o)
        d["L"], d["Ld"], d["Lp"] = smer((XK1 + .11, -.20, SED + .135), (XK1 + .37, -.13, SED + .47), z), smer((-.2, -.9, -.2), (1, -.15, .10 + .05 * math.sin(t * 16)), z), (0, 0, -1)
        d["R"], d["Rd"], d["Rp"] = smer((XK1 - .11, -.20, SED + .135), (XK1 - .30, -.15, SED + .46), o), smer((.2, -.9, -.2), (-.45, -.4, .75), o), (0, -.6, 1) if o > .5 else (0, 0, -1)
        d["pest"], d["prst"] = (20 + 38 * z, 20 - 14 * o), ("L", z)
        d.update(tvar(t, "K", -.25, OboNahoru=.95, Mrk=mrk(t, 1.42), Udiv=max(.30, .95 * usta(t, "K"))))
        return d
    hraj(K, poza, t)
    na_tvar((-.35, -2.3, 1.35), (-.1, 0, 1.0), 11 if t > .8 else 7)


# ============================================================================ 2) čára rozdělí byt
def prechod(t):
    """Marmodl překročí čáru: ušlá dráha."""
    return float(k(t, (4.42, 0.), (5.62, 1.34)))


def Z2(t):
    x0, y0 = -.68, -1.72
    d = prechod(t)
    q = M if x0 + d < 0 else MS
    scena((q, K), [*KO.poza(**kohout_sedi(t))])
    okoli(t, cara=float(k(t, (3.40, .0), (4.32, 1., "o"))), cz=blik(t, 4.20), es=blik(t, 5.02))
    svetla(CARA=9 * w(t, 3.6, 99, .5))
    kamera(k(t, (C2, (0, -4.75, .42)), (4.35, (0, -4.62, 1.30)), (C3, (.10, -4.05, 1.36), "l")), k(t, (C2, (0, -.6, .95)), (4.35, (0, .4, 1.62)), (C3, (.10, .4, 1.52), "l")), 58, ruka=.002, t=t)
    hraj(K, lambda t: sed_k(XK1, t, hlava=(float(k(t, (3.4, 0.), (3.7, 30.), (4.4, 10.), (5.5, 34.))), float(k(t, (3.4, 0.), (3.8, 14.), (4.3, -8.)))), Udiv=.35 * w(t, 3.6, 4.6), OboNahoru=.7, Usmev=.5 * w(t, 4.6, 99)), t)
    dr = lambda s: (x0 + s, y0, 78 * math.sin(math.pi * min(1, max(0, s / 1.34))))

    def poza(t):
        s = prechod(t)
        a = zved(jdi(q, s, dr, delka=.86, mach=.10), KOB)
        x, y, yaw = dr(s)
        b, n = prostor(x, y, yaw)
        u1, u2 = w(t, 3.55, 4.40, .22, .25), w(t, 5.18, 99, .26)      # předvede čáru; po převlečení roztáhne ruce
        a["L"], a["Ld"] = smer(smer(a["L"], b(.42, -.26, 1.22), u1), b(.50, -.22, 1.20), u2), smer(smer((0, 0, -1), n(.75, -.35, .35), u1), n(.8, -.35, .5), u2)
        a["R"], a["Rd"] = smer(a["R"], b(-.50, -.22, 1.20), u2), smer((0, 0, -1), n(-.8, -.35, .5), u2)
        if u1 > .4 or u2 > .4:
            a["Lp"] = n(-.2, -.6, 1)
        if u2 > .4:
            a["Rp"] = n(.2, -.6, 1)
        a["pest"] = (24 - 18 * max(u1, u2), 24 - 18 * u2)
        a["hlava"] = (-yaw * .8, -2)
        a.update(tvar(t, "M", .75, Mrk=mrk(t, 4.1, 5.5)))
        return a
    hraj(q, poza, t)
    T_X = 5.02
    ukaz(dej_jiskry(jiskry(t, T_X, (.0, y0 - .1, 1.1), 80, 1.9, .85, .012), jiskry(t, 4.30, (0, YG - .3, 2.9), 50, 1.2, .8, .012, i0=90)))
    zlata((0, y0 - .5, 1.3), 26 * puls(t, T_X - .04, .06, .04, .35))
    na_tvar((-.2, -3.6, 1.7), (x0 + d, y0, 1.4), 16)


# ============================================================================ 3) neoznámil anděl, ale kohout
def Z3(t):
    kb = V((XK1 + .09, .06, 1.77))
    st0, st1 = V((XR1, .02, SED - .008)), V((.20, .46, .950))      # sedák → opěradlo
    if t < T_SKOK:
        p, nak = st0, 10 * w(t, 8.36, T_SKOK, .12, .02)
    elif t < T_SKOK + .40:
        p, nak = oblouk(t, T_SKOK, T_SKOK + .40, st0, st1), 0
    else:
        p, nak = st1, 0
    kl = puls(t, T_KLOV - .10, .10, .04, .14)                   # klovnutí do bubliny
    kr = w(t, T_KOK, 10.32, .08, .16)                          # kokrhání
    yaw = float(k(t, (T_SKOK, 6.), (T_SKOK + .35, -70.), (9.22, -70.), (9.42, -8.)))
    h = trh(t, (0, (0, 4, 0)), (6.5, (-40, -8, 0)), (7.3, (-62, -14, 0)), (8.05, (-60, -14, 14)), (T_SKOK, (-10, 0, 0)), (9.24, (0, 0, 0)))
    h = (h[0], h[1] + 26 * kl - 46 * kr, h[2])
    kohout = KO.poza(T(*p) @ R4(yaw), hlava=h, krk=.1 + .9 * kr + .3 * kl, zobak=kr * (.8 + .2 * math.sin(t * 40)) + .3 * puls(t, 8.1, .05, .05, .06), mavni=95 * abs(math.sin((t - T_SKOK) * 22)) * w(t, T_SKOK - .05, T_SKOK + .42, .05, .1) + (50 + 30 * math.sin(t * 34)) * kr, naklon=30 * kl + nak - 8 * kr, vicko=max(.2, .95 * kr))
    scena((K,), kohout)
    okoli(t)
    svetla()
    kamera(k(t, (C3, (-.12, -2.70, 1.38)), (T_KLOV, (-.10, -2.45, 1.40), "l"), (T_KOK, (-.04, -2.45, 1.42)), (C4, (.02, -2.05, 1.48), "l")), k(t, (C3, (-.16, .1, 1.40)), (T_KLOV, (-.14, .1, 1.42), "l"), (T_KOK + .1, (-.06, .2, 1.46))), 47, roll=1.6 * kr * math.sin(t * 47), ruka=.002 + .008 * kr, t=t * (1 + 6 * (kr > .1)))

    def poza(t):
        us, lek = w(t, 6.6, T_KLOV, .3, .1), w(t, T_KLOV, 99, .10)
        us_ = w(t, T_KOK + .03, 99, .12)                       # zacpe si uši
        d = sed_k(XK1, t, hlava=(4 * us + 26 * lek, -26 * us - 12 * lek), bend=4 - 4 * lek)
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = smer(d[s], (XK1 + sg * .215, -.06, SED + .60), us_)
            d[s + "d"] = smer((-sg * .2, -.9, -.2), (-sg * .55, .15, .8), us_)
        if us_ > .5:
            d.update(Lp=(-1, 0, .2), Rp=(1, 0, .2), pest=(8, 8), Lpole=(1, .1, -.5), Rpole=(-1, .1, -.5))
        d.update(Usmev=.85 * us - .3 * lek, OboNahoru=.4 + .5 * lek, Udiv=.12 * us + .65 * puls(t, T_KLOV, .06, .3, .1), Mrk=max(mrk(t, 7.2), .9 * us_), Soustredeni=.6 * us_)
        return d
    hraj(K, poza, t)
    # bublina s andílkem; po klovnutí praskne a andílek spadne na gauč
    rek = []
    b = pop(t, 6.16)
    if t < T_KLOV:
        tr = puls(t, 8.0, .10, .35, .12)                       # „anděl“ – zatroubí
        ob = [(ANDEL, 1.62 * pop(t, 6.62), (-.02, -.16 + .012 * math.sin(t * 4)), 8, -24 + 10 * math.sin(t * 2.2)), (SVAT, 1.62 * pop(t, 6.74), (-.02, -.16 + .325 * 1.62 + .012 * math.sin(t * 4 - .5)), 20, 0)]
        rek += bublina(kb, t, b * (1 + .06 * tr), ob, .98, nit=((-.08, -.42), (-.10, -.53)), tecky=w(t, 6.2, 6.55, .1, .08))
    else:
        u = (t - T_KLOV) / .16
        if u < 1:
            BUB.matrix_world = T(*kb) @ zv(.98 * (1 + .35 * u), 1, .98 * (1 + .35 * u) * (1 - u ** 3))
            rek.append(BUB)
        a0, a1 = kb + V((-.02, -.10, -.16)), V((-.10, -.10, SED + .07))
        if t < T_KLOV + .52:
            ANDEL.matrix_world = T(*oblouk(t, T_KLOV, T_KLOV + .52, a0, a1)) @ R4(-24, 0, 330 * (t - T_KLOV)) @ zv(1.62)
        else:
            ANDEL.matrix_world = T(*(a1 + V((0, 0, .05 * abs(math.sin((t - T_KLOV - .52) * 13)) * math.exp(-6 * (t - T_KLOV - .52)))))) @ R4(-60, 88, 0) @ zv(1.62)
        v = ease(min(1, max(0, (t - T_KLOV) / .42)))            # svatozář přeletí na kohouta
        S0, S1 = T(*(kb + V((-.02, -.10, .37)))) @ zv(1.62), KO.H @ T(0, -.165, .905) @ R4(0, 10) @ zv(1.9)
        SVAT.matrix_world = S0.lerp(S1, v) @ T(0, 0, .0) if v < 1 else S1
        SVAT.matrix_world = T(0, 0, .28 * math.sin(math.pi * v)) @ SVAT.matrix_world
        rek += [ANDEL, SVAT]
    rek += dej_jiskry(jiskry(t, T_KLOV, kb + V((.2, -.1, 0)), 60, 1.7, .7, .011), jiskry(t, T_KOK, p + V((0, -.2, .75)), 70, 1.6, .9, .010, i0=80))
    ukaz(rek)
    zlata(p + V((0, -.35, .95)), 10 * kr)
    na_tvar((-.5, -2.2, 1.45), (XK1 + .1, 0, 1.15), 12)


# ============================================================================ 4) rozdíl číslo jedna: večeře (stůl přes čáru)
XJ4, XK4, XJS, XMS = -.38, -.95, .41, 1.02


def prostri(t):
    """Prostřený stůl; vrací rekvizity."""
    for o, x, y, a in ((TALC[0], XJ4, -.80, 15), (TALC[1], XK4, -.76, -20), (SVICKA, -.67, -.93, 0), (SOL, .075, -.93, 0), (PAELLA, .70, -.90, 0), (TALE[0], .32, -.75, 0), (TALE[1], 1.10, -.75, 40), (DZBAN, 1.21, -1.0, 0), (KYTKA, .36, -1.02, 0)):
        o.matrix_world = T(x, y, SZ_ + .003) @ R4(a)
    PLAMEN.matrix_world = T(-.67, -.93, SZ_ + .203) @ zv(1 + .10 * math.sin(t * 17), 1, 1 + .16 * math.sin(t * 11.3))
    for i, o in enumerate(KREVP):
        o.matrix_world = T(.70 + .15 * math.cos(i * 1.256 + .5), -.90 + .15 * math.sin(i * 1.256 + .5), SZ_ + .12) @ R4(72 * i, 0, 20) @ zv(.62)
    return [STUL, *TALC[:2], SVICKA, PLAMEN, SOL, PAELLA, *KREVP, *TALE, DZBAN, KYTKA]


def tise(q, x, t, f0, i0):
    """Česká večeře: krájí a jí jako hodinky, hýbou se jen ruce a oči."""
    f = ((t - f0) / 1.9) % 1
    j = math.sin(math.pi * min(1, f / .45)) ** 2 if f < .45 else 0      # vidlička k puse
    kraj = math.sin(t * 9) * (.45 < f < .9)
    if q is J:
        d = stul_d(J, x, t, bend=11 + 3 * j)
        d["R"] = smer((x - .13, -.60, SZ_ + .075), (x - .13, -.44, 1.16), j)
        d["L"] = (x + .13, -.60 + .012 * kraj, SZ_ + .075)
    else:
        d = stul_k(x, t, bend=12 + 4 * j)
        d["R"] = smer((x - .10, -.53, SZ_ + .065), (x - .11, -.45, 1.02), j)
        d["L"] = (x + .10, -.53 + .010 * kraj, SZ_ + .065)
    d["Rd"], d["Ld"], d["Rp"], d["Lp"], d["pest"] = smer((.25, -.9, -.1), (.55, .35, .55), j), (-.25, -.9, -.1), (.8, 0, -.5), (-.8, 0, -.5), (58, 58)
    d.update(Usmev=-.10, Udiv=.55 * puls(f, .16, .08, .02, .08) + .10 * abs(math.sin(t * 9)) * (.40 < f < .95), Mrk=mrk(t, f0 + .7, f0 + 2.9))
    return d, j


def pribory(t, jj, kj):
    for i, (q, s, j) in enumerate(((J, "R", jj), (J, "L", 0), (K, "R", kj), (K, "L", 0))):
        drz(PRIB[i], q, s, smer((0, -.72, -.62), (.75 if s == "R" else 0, .45, .50), j) if s == "R" else (0, -.72, -.62), mer=1. if q is J else .85)
    return PRIB


def hlucne(q, x, t, z_, stoji=0., **kw):
    """Španělská večeře: mluví rukama i pusou."""
    a, b = math.sin(t * 6.1 + z_), math.sin(t * 7.3 + 2 * z_ + 1)
    d = stul_d(q, x, t, side=5 * a, twist=8 * b)
    d["hip"] = (x, -.05 - .33 * stoji, SED + .088 + .37 * stoji)
    d["bend"] = 10 - 4 * stoji
    zz = 1.06 + .34 * stoji
    d["L"], d["R"] = (x + .30 + .07 * b, -.38 - .22 * stoji + .05 * a, zz + .13 * a), (x - .30 + .06 * a, -.38 - .22 * stoji + .05 * b, zz + .13 * b)
    d.update(Ld=(.5, -.5, .75), Rd=(-.5, -.5, .75), Lp=(-.3, -.5, .8), Rp=(.3, -.5, .8), pest=(8, 8), hlava=(14 * b, -4 + 5 * a), Usmev=.9, OboNahoru=.6 + .3 * a, Udiv=.75 * zvaneni(t, z_), Mrk=mrk(t % 2.7 + 10, 10.9 + .3 * z_))
    if stoji:
        d.update(fL=(x + .12, -.42, .12, 8, 0), fR=(x - .12, -.42, .12, -8, 0))
    d.update(kw)
    return d


def Z4(t):
    if t < C4B:
        scena((K, J, JS, MS), [*prostri(t)], cislo=1)
        g = zaber_cisla(t, 1, C4, C4B)
        svetla(KLIC=60, KLIC2=50)
        okoli(t, cis=g)
        d, _ = tise(J, XJ4, t, 10., 0)
        hraj(J, lambda t: tise(J, XJ4, t, 10., 0)[0], t), hraj(K, lambda t: tise(K, XK4, t, 10., 2)[0], t), hraj(JS, lambda t: hlucne(JS, XJS, t, .3), t), hraj(MS, lambda t: hlucne(MS, XMS, t, 1.7), t)
        ukaz(dej_jiskry(jiskry(t, C4 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))
        return
    stul_cely(t)


def stul_cely(t):
    """Celý stůl: vlevo ticho, vpravo kravál, mezi nimi čára."""
    rek = prostri(t)
    scena((K, J, JS, MS), rek, cislo=1)
    okoli(t)
    svetla(VYPLN=34)
    kamera(k(t, (C4B, (.02, -2.95, 1.70)), (C4B + .40, (.02, -3.80, 1.46), "o"), (C5, (.02, -3.62, 1.40), "l")), k(t, (C4B, (.02, 0, 1.75)), (C4B + .40, (.02, -.6, 1.13), "o")), 64, ruka=.002, t=t)
    P_ = {}
    for q, x, i in ((J, XJ4, 0), (K, XK4, 2)):
        hraj(q, lambda t: tise(q, x, t, 11.7, i)[0], t)
        P_[q] = tise(q, x, t, 11.7, i)[1]
    ukaz(pribory(t, P_[J], P_[K]))
    hraj(JS, lambda t: hlucne(JS, XJS, t, .3), t)
    hraj(MS, lambda t: hlucne(MS, XMS, t, 1.7, Udiv=.9 * usta(t, "M")), t)
    na_tvar((0, -2.9, 1.8), (0, -.2, 1.1), 14)


# ============================================================================ 5) u nás se jí potichu a od stolu se nevstává
def Z5(t):
    rek = prostri(t)
    scena((K, J), rek)
    okoli(t)
    svetla(KLIC=140, KLIC2=60)
    kamera(k(t, (C5, (-.60, -2.42, 1.26)), (14.5, (-.62, -2.22, 1.22), "l"), (C6, (-.64, -1.98, 1.20), "l")), k(t, (C5, (-.67, -.2, 1.02)), (C6, (-.67, -.2, 1.05), "l")), 47, ruka=.0015, t=t)
    vst = float(k(t, (14.62, 0.), (15.02, 1.), (15.36, 1.), (15.95, 0.)))      # Jar se nadzvedne… a zase poslušně dosedne
    pohled = w(t, 15.02, 99, .07)
    P_ = {}

    def tata(t):
        d, j = tise(J, XJ4, min(t, 14.40), 12.6, 0)
        P_[J] = j
        d["hip"] = (XJ4, -.05 - .06 * vst, SED + .088 + .17 * vst)
        d["bend"] = d["bend"] + 10 * vst
        for s in "LR":
            d[s] = smer(d[s], (XJ4 + (.17 if s == "L" else -.17), -.60, SZ_ + .055), min(1, vst * 1.6))
        o = w(t, 15.06, 99, .10)
        d.update(hlava=(-52 * o, -8 * vst + 8 * o), OboNahoru=.3 + .6 * o, Usmev=-.1 + .55 * w(t, 15.5, 99, .3), Mrk=mrk(t, 13.5, 15.42))
        if o:
            d["Udiv"] = 0
        return d

    def syn(t):
        d, j = tise(K, XK4, min(t, 15.0), 12.6, 2)
        P_[K] = j
        ne = w(t, 15.24, 99, .14)                              # zavrtí prstem: ne
        d["L"], d["Ld"], d["Lp"] = smer(d["L"], (XK4 + .20, -.40, 1.03), ne), smer(d["Ld"], (.28 * math.sin(t * 15), -.15, 1), ne), (0, -1, 0) if ne > .4 else d["Lp"]
        d["hlava"], d["prst"] = (56 * pohled, -14 * pohled), ("L", ne)
        d.update(OboDolu=.95 * pohled, Soustredeni=.45 * pohled, Usmev=-.1 - .3 * pohled)
        return d
    hraj(J, tata, t), hraj(K, syn, t)
    p = pribory(t, P_[J], P_[K])
    if vst > .05 or t > 14.6:
        for i in (0, 1):
            PRIB[i].matrix_world = T(XJ4 + (.155 if i else -.155), -.83, SZ_ + .012) @ R4(180, 90)
    if t > 15.24:
        PRIB[3].matrix_world = T(XK4 + .155, -.80, SZ_ + .012) @ R4(180, 90) @ zv(.85)
    ukaz(p)
    bod_svetlo((-.67, -.93, 1.06), 2.2 + .3 * math.sin(t * 13))
    na_tvar((-.7, -1.9, 1.6), (-.67, -.2, 1.12), 8)


# ============================================================================ 6) podej mi sůl
def Z6(t):
    vz = w(t, 19.18, 99, .28)                                  # španělská ruka sůl odnese
    rek = prostri(t)
    scena((K, J, JS), rek)
    okoli(t)
    svetla(KLIC=140, KLIC2=60)
    kamera(k(t, (C6, (.44, -1.98, 1.06)), (C7, (.38, -1.88, 1.05), "l")), (-.53, -.2, 1.02), 53, ruka=.001, t=t)
    nat = w(t, 18.35, 19.42, .30, .3)                           # Kubmod se natahuje

    def tata(t):
        n = w(t, 16.32, 17.42, .22, .3)
        d = stul_d(J, XJ4, t, bend=15 + 5 * n, side=-8 * n, L=(XJ4 + .25, -.60, SZ_ + .055), R=(XJ4 - .23, -.58, SZ_ + .055))
        d["hlava"] = (float(k(t, (C6, 20.), (16.5, -46.), (17.3, -46.), (17.6, 34.), (18.5, 34.), (18.8, -20.), (19.2, 30.), (19.7, 38.))), 6)
        d.update(tvar(t, "J", .05, OboNahoru=.75, Mrk=mrk(t, 17.5, 18.9)))
        return d

    def syn(t):
        d = stul_k(XK4, t, twist=10 * nat, bend=12 + 14 * nat, side=10 * nat)
        d["L"], d["Ld"] = smer((XK4 + .14, -.565, SZ_ + .05), (XK4 + .25, -.66, SZ_ + .17 + .008 * math.sin(t * 40)), nat), smer((-.35, -.9, .05), (.75, -.65, .0), nat)
        d["hlava"], d["pest"] = (float(k(t, (17.3, 0.), (17.55, 44.), (18.3, 40.), (18.6, 52.), (19.6, 40.))), -4 + 6 * nat), (24 - 18 * nat, 24)
        d.update(tvar(t, "K", -.15, OboNahoru=.8, Mrk=mrk(t, 17.9), Soustredeni=.5 * nat))
        return d
    hraj(J, tata, t), hraj(K, syn, t)
    r1 = V((.135, -.90, SZ_ + .105))
    hraj(JS, lambda t: stul_d(JS, .52, t, y=-.16, bend=38, R=tuple(r1.lerp(V((.44, -.48, 1.05)), w(t, 19.52, 99, .34)).lerp(V((.62, -.5, 1.0)), 1 - w(t, 18.92, 99, .26))), Rd=(-.8, -.5, -.05), Rp=(0, -.3, -1), pest=(20, 44), Usmev=.9), t)
    if t > 19.50:
        SOL.matrix_world = T(*(JS.dlan(".R") + V((-.01, -.02, -.06)))) @ R4(10)
    drz(PRIB[0], J, "R", (0, -.72, -.62)), drz(PRIB[1], J, "L", (0, -.72, -.62)), drz(PRIB[2], K, "R", (0, -.72, -.62), mer=.85)
    PRIB[0].matrix_world, PRIB[1].matrix_world = (T(XJ4 + sg * .155, -.83, SZ_ + .012) @ R4(180, 90) for sg in (-1, 1))
    ukaz(PRIB[:3])
    bod_svetlo((-.67, -.93, 1.06), 2.0 + .3 * math.sin(t * 13))
    na_tvar((-.1, -1.9, 1.5), (-.6, -.2, 1.12), 8)


# ============================================================================ 7) ve Španělsku se u jídla křičí
def Z7(t):
    rek = prostri(t)
    scena((JS, MS, A), rek)
    okoli(t)
    svetla(KLIC=60, KLIC2=150, SLUN=120)
    kamera(k(t, (C7, (1.30, -2.55, 1.30)), (22.1, (.80, -2.35, 1.42), "l"), (C8, (.62, -2.05, 1.46), "l")), k(t, (C7, (.66, -.3, 1.14)), (22.1, (.55, -.3, 1.28), "l"), (C8, (.52, -.3, 1.34), "l")), 58, roll=1.6 * math.sin(t * 2.3), ruka=.006, t=t * 2)
    st = float(k(t, (21.5, 0.), (21.95, 1.)))

    def tata(t):
        d = hlucne(JS, XJS, t, .3, st)
        m = math.sin(t * 7)
        d["R"], d["Rd"], d["Rp"], d["pest"] = (XJS - .28 + .07 * m, -.42 - .20 * st, 1.16 + .30 * st + .06 * math.sin(t * 9)), (-.15 + .4 * m, -.35, 1), (.8, -.5, 0), (8, 50)
        d["hlava"] = (16 + 10 * math.sin(t * 3), -6)
        return d
    hraj(JS, tata, t)
    hraj(MS, lambda t: hlucne(MS, XMS, t, 1.7, Udiv=.95 * usta(t, "M"), hlava=(-14 + 12 * math.sin(t * 2.1), -4)), t)
    drz(KREVETA, JS, "R", (.2 * math.sin(t * 7), -.2, 1), otoc=-90, posun=(0, -.02, .10), mer=1.25)
    kocour(lambda t: cici((.70, .60, .868), 6, t, krk=(float(k(t, (20., -26.), (20.8, 24.), (21.6, -28.), (22.4, 26.), (23.2, -20.), (24., 10.))), -6, 0), usi=48, Zornice=.95, Usmev=-.2, Udiv=.3), t)
    u = t - 20.3                                               # rýže a hrášek létají
    q = j0[:46]
    f = (u * 1.25 + q[:, 0]) % 1
    P_ = np.stack([.70 + (q[:, 1] - .5) * 1.3 * f, -.90 + (q[:, 2] - .6) * .8 * f, SZ_ + .06 + (1.5 + 1.3 * q[:, 3]) * f * .62 - 4.9 * (f * .62) ** 2], 1)
    for i, o in enumerate(KONF):
        o.set(P_[i::4], .008 * (P_[i::4, 2] > SZ_ + .03))
    ukaz([KREVETA, *KONF])
    na_tvar((.9, -2.2, 1.7), (.7, -.2, 1.3), 13)


# ============================================================================ 8) KREVETY!!! – a tři vesnice rozsvítí
def Z8(t):
    rek = prostri(t)
    scena((JS,), rek)
    okoli(t)
    svetla(KLIC=60, KLIC2=170, SLUN=130)
    s = w(t, 24.42, 25.4, .06, .2)
    kamera(k(t, (C8, (XJS + .10, -2.15, 1.20)), (24.62, (XJS + .02, -1.62, 1.22), "o"), (C8B, (XJS + .02, -1.54, 1.22), "l")), (XJS - .01, -.45, 1.86), 66, roll=3.0 * s * math.sin(t * 52), ruka=.022 * s, t=t * 15)

    def tata(t):
        d = hlucne(JS, XJS, t, .3, 1., twist=0, side=0)
        d["bend"], d["hlava"] = 16 * s, (0, -14 * s)
        d["R"], d["Rd"], d["Rp"], d["pest"] = (XJS - .13, -.52, 2.02), (.1, -.1, 1), (.3, -1, 0), (4, 50)
        d["L"], d["Ld"], d["Lp"] = (XJS + .42, -.60, 1.52), (.6, -.4, .8), (-.3, -.7, .5)
        d.update(Udiv=1. * max(s, .3), Usmev=.35, OboNahoru=1., Mrk=0)
        return d
    hraj(JS, tata, t)
    KREVETA.matrix_world = T(*(JS.dlan(".R") + V((-.02, -.04, .20)))) @ R4(-14, 5 * math.sin(t * 60) * s, 8) @ zv(1.25)
    ukaz([KREVETA])
    na_tvar((XJS + .3, -1.5, 1.35), (XJS, -.5, 1.65), 9)


def Z8B(t):
    scena((), [KREVETA], bez=("E_palma0", "E_palma2"))
    v = [blik(t, 25.40 + .30 * i) for i in range(3)]
    okoli(t, ves=v)
    svetla()
    kamera(k(t, (C8B, (.16, -.9, 1.62)), (C9, (.20, -.6, 1.64), "l")), (25.6, 74, 3.9), k(t, (C8B, 27.), (C9, 24.)), roll=.8 * math.sin(t * 40) * math.exp(-4 * (t - C8B)))
    KREVETA.matrix_world = T(.50, 1.10, 1.30 + .02 * math.sin(t * 9)) @ R4(-10, 0, -8 + 6 * math.sin(t * 12)) @ zv(1.5)


# ============================================================================ 9) po večeři: u nás dárky
XJ9, YJ9, XK9, YK9 = -1.36, -.92, -.62, -1.18


def Z9(t):
    if t < C9B:
        scena((), (), cislo=2)
        okoli(t, cis=zaber_cisla(t, 2, C9, C9B, (.25, -.10, 1.95), (.10, .30, 2.10)))
        svetla(KLIC=60, KLIC2=50)
        ukaz(dej_jiskry(jiskry(t, C9 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))
        return
    scena((K, J, A), (), bez=("gauc",))
    okoli(t)
    svetla(KLIC=170, STROM=30, KLIC2=60)
    kamera(k(t, (C9B, (-.72, -3.80, 1.0)), (C10, (-.86, -3.46, .95), "l")), (-1.00, -.7, .70), 50, ruka=.004, t=t)
    trh_ = lambda t, f: math.sin(t * 15 + f)

    def tata(t):
        a = trh_(t, 0)
        x, y = XJ9, YJ9
        d = stuj(J, x, y, 14, hip=(x, y, .50), bend=20 + 3 * a, L=(x + .20 + .06 * a, y - .36, .50 + .10 * abs(a)), R=(x - .16 - .06 * a, y - .38, .50 + .10 * abs(a)), Ld=(-.4, -.7, -.4), Rd=(.4, -.7, -.4), Lp=(-.6, 0, -.7), Rp=(.6, 0, -.7), pest=(40, 40),
                 fL=(x + .12, y + .36, .10, 14, 62), fR=(x - .14, y + .36, .10, 8, 62), kolena=(.1, -1, -.8), hlava=(10 * math.sin(t * 3), 10))
        d.update(Usmev=1., Udiv=.45, OboNahoru=.7 + .2 * a, Mrk=mrk(t, 28.6))
        return d

    def syn(t):
        a = trh_(t, 1.7)
        x, y = XK9, YK9
        d = klek(x, y, -10, KOB, bend=14 + 3 * a, L=(x + .15 + .05 * a, y - .27, .34 + .09 * abs(a)), R=(x - .13 - .05 * a, y - .29, .34 + .09 * abs(a)), Ld=(-.4, -.7, -.4), Rd=(.4, -.7, -.4), Lp=(-.6, 0, -.7), Rp=(.6, 0, -.7), pest=(36, 36), hlava=(-8 * math.sin(t * 3.4), 6))
        d.update(Usmev=1., Udiv=.55, OboNahoru=.9, Mrk=mrk(t, 29.1))
        return d
    hraj(J, tata, t), hraj(K, syn, t)
    DAREK[2].matrix_world = T(XJ9 + .02, YJ9 - .44, .22 + .012 * trh_(t, 0)) @ R4(8 + 5 * trh_(t, 0)) @ zv(1.6)
    DAREK[1].matrix_world = T(XJ9 + .02, YJ9 - .44, .002) @ R4(20) @ zv(1.45, 1.45, 1.0)
    DAREK[4].matrix_world = T(XK9 + .01, YK9 - .33, KOB + .15 + .010 * trh_(t, 1.7)) @ R4(-12 + 5 * trh_(t, 1.7)) @ zv(1.3)
    DAREK[5].matrix_world = T(XK9 + .01, YK9 - .33, KOB + .001) @ R4(30) @ zv(1.1, 1.1, .78)
    DAREK[3].matrix_world, DAREK[0].matrix_world = T(-1.95, -1.05, .001) @ R4(24) @ zv(1.5), T(-1.86, -.72, .001) @ R4(-14) @ zv(1.4)
    q = j0[:78]                                                # potrhaný papír lítá na všechny strany
    f = ((t - C9B) * (.75 + .5 * q[:, 4]) + q[:, 0]) % 1
    zd = np.where(q[:, 5:6] > .5, np.array([[XJ9, YJ9 - .45, .42]]), np.array([[XK9, YK9 - .35, .34]]))
    P_ = zd + np.stack([(q[:, 1] - .5) * 1.7 * f, (q[:, 2] - .7) * 1.1 * f, (2.4 + 1.2 * q[:, 3]) * f * .8 - 3.2 * (f * .8) ** 2], 1)
    P_[:, 2] = np.maximum(P_[:, 2], .045)
    PAPIRY.set(P_, .020 + .022 * q[:, 3], t)
    v = pop(t, 28.95)                                          # kocour vykoukne z krabice
    KRAB.matrix_world = T(-.93, -1.88, KOB) @ R4(10)
    kocour(lambda t: cici((-.93, -1.88, KOB + .02 - .34 * (1 - min(1, v))), 6, t, krk=(18 * math.sin(t * 5), 0, 0), Zornice=.9, Usmev=.8), t)
    ukaz([*DAREK, PAPIRY, KRAB])
    na_tvar((-.9, -2.9, 1.3), (-1.0, -1.0, .8), 14)


# ============================================================================ 10) oni jdou do kostela na kohoutí mši
def Z10(t):
    n = w(t, 31.18, 99, .55)                                   # kamera vyjede na věž
    kr = w(t, 31.74, 32.50, .10, .12)
    scena((JS, MS), [KOSTEL, KOST_Z[0], *KO.poza(T(3.25, 9.12, 3.50) @ R4(-58) @ zv(1.75), hlava=(6, -44 * kr, 0), krk=kr, zobak=kr, mavni=(45 + 30 * math.sin(t * 34)) * kr, vicko=.2 + .7 * kr)], bez=("gauc", "E_palma1", "E_palma2", "E_palma0", "O_palma", "O_kvetinac", "B_sunky", "C_"))
    okoli(t)
    svetla(SLUN=0, KLIC=0, KLIC2=0, STROP=0, CARA=0)
    kamera(k(t, (C10, (1.62, 3.05, 1.18)), (31.18, (1.80, 3.55, 1.12), "l"), (31.74, (1.95, 5.05, 3.25)), (C11, (2.02, 5.35, 3.35), "l")), k(t, (C10, (2.75, 7.4, .98)), (31.18, (2.85, 7.4, 1.05), "l"), (31.74, (3.12, 9.2, 4.02)), (C11, (3.14, 9.2, 4.08), "l")), 50, roll=1.2 * kr * math.sin(t * 47), ruka=.002, t=t)
    s = .92 * (t - C10)
    for q, x0, i in ((JS, 2.05, 0), (MS, 2.62, 1)):
        dr = lambda d, x0=x0: (x0 + .16 * d, 5.0 + .97 * d, 170.)
        o = jdi(q, s + .2 * i, dr, delka=.92, mach=.12)
        zz = pz(dr(s)[1])
        d = zved(o, zz)
        x, y, yaw = dr(s + .2 * i)
        b, n_ = prostor(x, y, yaw)
        if q is JS:
            d["R"], d["Rd"] = b(-.34, -.20, .98 + zz), (0, 0, -1)
        else:
            d["L"], d["Ld"] = b(.24, -.24, 1.0 + zz), (0, 0, -1)
        d["hlava"] = (18 if q is JS else -18) * math.sin(t * 1.4) ** 2, -4
        d["pest"] = (50, 50)
        hraj(q, lambda t: d, t)
    LUC.matrix_world = T(*(JS.dlan(".R") - V((0, 0, .32)))) @ R4(20, 6 * math.sin(t * 7))
    ukaz([LUC])
    zavoj(KOST_Z, (3.1, 8.5, .7), 2.2, .55, t * .2)
    ukaz([KOST_Z[0]])
    bod_svetlo(LUC.matrix_world @ V((0, 0, .1)), 14)
    zlata((3.0, 7.4, 1.6), 150)
    na_tvar((1.6, 3.6, 2.6 + 1.6 * n), (3.0, 9., 2.6 + 1.7 * n), 420 + 260 * n, "#FFB27A")
    L_TVAR.data.size = 1.4


# ============================================================================ 11) a kde mají dárky?
def Z11(t):
    x, y = .62, -1.35
    ax = float(k(t, (C11, 1.55), (33.7, 1.02, "o"), (C12, .98, "l")))
    rek = miska((ax, -1.72, KOB), -90, -(ax - 1.1))
    scena((K, A), rek, bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=70, KLIC2=130)
    kamera(k(t, (C11, (.34, -4.05, 1.16)), (C12, (.44, -3.75, 1.16), "l")), (.72, -1.1, 1.12), 49, ruka=.002, t=t)

    def poza(t):
        p = w(t, 33.35, 99, .22)
        b, n = prostor(x, y, 6)
        d = stuj(K, x, y, 6, KOB, hlava=(float(k(t, (C11, 46.), (32.95, 46.), (33.2, -34.), (33.5, 0.))), float(k(t, (C11, 10.), (33.5, -6.)))), tilt=8 * p, ramena=8 * p)
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"] = smer(d[s], b(sg * .30, -.15, .82 + KOB), p), smer((0, 0, -1), n(sg * .75, -.45, .35), p)
        if p > .4:
            d.update(Lp=(0, -.3, 1), Rp=(0, -.3, 1), pest=(8, 8))
        d.update(tvar(t, "K", -.05, OboNahoru=.85, Mrk=mrk(t, 33.1)))
        return d
    hraj(K, poza, t)
    kocour(lambda t: cici((ax, -1.72, KOB + .108), -34, t, krk=(-10, 20 * w(t, 33.6, 99, .3), 0), Zornice=.8, Usmev=.1), t)
    kb = V((x + .02, y + .06, 1.76))
    rek = bublina(kb, t, pop(t, C11 + .02), [(DAREK[0], 1.45 * pop(t, 33.40), (-.09, -.16), 16, 18 * math.sin(t * 2)), (OTAZ, 1.2 * pop(t, 33.70), (.22, -.12), 0, 8 * math.sin(t * 5))], 1.0, nit=((.03, -.42), (.05, -.53)), tecky=w(t, 32.7, 33.3, .05, .08))
    S_OTAZ.default_value = .55                                 # na bílém mraku tmavší růžová, ať je otazník čitelný
    ukaz(rek)
    na_tvar((.2, -3.0, 1.4), (x, y, 1.05), 9)


# ============================================================================ 12) Ježíška nikdy nikdo neviděl
XJ12, XK12 = -1.02, -.42
DARKY12 = ((36.62, 0, (-.30, -.80, .001), 1.7, 14), (37.12, 2, (-1.10, -.78, .001), 1.7, -10), (37.62, 3, (-.62, -.02, SED - .01), 1.6, 20), (38.06, 4, (0, 0, 0), 1.0, 0))      # čas, dárek, místo, velikost, natočení; poslední na hlavě kluka


def Z12(t):
    if t < C12B:
        scena((), (), cislo=3)
        okoli(t, cis=zaber_cisla(t, 3, C12, C12B, (-.25, -.10, 2.35), (-.10, .30, 2.24)))
        svetla(KLIC=60, KLIC2=50)
        ukaz(dej_jiskry(jiskry(t, C12 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))
        return
    scena((K, J), (), bez=("O_polstar",))
    okoli(t)
    svetla(KLIC=120, STROM=26)
    kamera(k(t, (C12B, (-.62, -3.62, 1.16)), (C13, (-.64, -3.25, 1.18), "l")), (-.68, .4, 1.05), 46, ruka=.002, t=t)
    hl = float(k(t, (35.5, 0.), (36.46, 0.), (36.58, -38.), (36.92, -38.), (37.02, 40.), (37.42, 40.), (37.52, -34.), (37.88, -34.), (38.0, 0.)))
    hk = float(k(t, (35.5, 0.), (36.50, 0.), (36.62, -42.), (36.96, -42.), (37.06, 44.), (37.46, 44.), (37.56, -40.), (37.90, -40.), (38.02, 0.)))
    vy = float(k(t, (C12B, 0.), (35.85, 1., "o")))
    na = w(t, 38.14, 99, .18)                                  # podívají se na sebe / na dárek na hlavě
    hraj(J, lambda t: za_gaucem(J, XJ12, t, .60 + .20 * vy, hlava=(hl + 40 * na, -4), Udiv=.25 * w(t, 36.6, 99), OboNahoru=.8, Usmev=.15, Mrk=mrk(t, 36.60, 37.05, 37.55, 38.02)), t)
    hraj(K, lambda t: dict(kluk(XK12, .98, 0, .22 + .10 * vy), hlava=(hk, -6 - 26 * na), L=(XK12 + .13, .74, .915), R=(XK12 - .13, .74, .915), Ld=(-.05, -.95, -.25), Rd=(.05, -.95, -.25), pest=(30, 30), Udiv=.3 * w(t, 36.6, 99) + .3 * na, OboNahoru=.9, Usmev=.3 + .5 * na, Mrk=mrk(t, 36.62, 37.08, 37.58, 38.04)), t)
    zy = 24 * math.sin((t - 36.2) * 19) * w(t, 36.20, 37.6, .1, 1.1)      # zvoneček zvoní sám od sebe
    ZV = T(-.52, -1.75, 1.84) @ R4(0, 0, zy) @ T(0, 0, -.215 * 1.25) @ zv(1.25)
    ZVON.matrix_world, SRDCE_Z.matrix_world = ZV, ZV @ T(0, 0, .09) @ R4(0, 0, -.8 * zy) @ T(0, 0, -.09)
    STUHA.matrix_world = T(-.52, -1.75, 1.84) @ zv(1.2, 1.2, 1.6)
    rek, js = [ZVON, SRDCE_Z, STUHA], []
    for t0, i, p, m, a in DARKY12:
        v = pop(t, t0)
        if v > .01:
            X = K.arm and na_kosti(K) @ T(0, .01, 1.285) if i == 4 else T(*p)
            DAREK[i].matrix_world = X @ R4(a) @ zv(m * max(v, .01))
            rek.append(DAREK[i])
        js.append(jiskry(t, t0, (V(p) + V((0, 0, .2))) if i != 4 else V((XK12, .9, 1.5)), 34, 1.1, .7, .010, i0=34 * (i % 5)))
    u = (t - 36.1) / 2.3                                       # zlatá stopa vždycky těsně uteče pohledům
    if 0 < u < 1.2:
        v = u - np.linspace(0, .16, 60)
        P_ = np.stack([-.65 + 1.15 * np.sin(v * 13.5), .2 + .9 * np.cos(v * 13.5), 1.35 + .35 * np.sin(v * 21)], 1) + (j0[:60, :3] - .5) * .10
        js.append((P_, .013 * np.linspace(1, .1, 60) * (v > 0)))
        zlata(P_[0], 9)
    ukaz(rek + dej_jiskry(*js))
    na_tvar((-.4, -2.4, 1.5), (-.7, .8, 1.15), 15)


# ============================================================================ 13) Tři králové… na velbloudech
MISTA13 = ((1.50, -.05), (.62, .35), (2.38, .35))


def jizda(t):
    return .95 * max(0, t - C13B)


def Z13(t):
    od = t >= C13B
    rek = []
    fz = (t - C13) * 5.4
    for i, ((x, y), v, kr) in enumerate(zip(MISTA13, VE, KR)):
        f = fz + 1.9 * i
        X = T(x, y - jizda(t) * (1 if i == 0 else .85), 0) @ R4(0, 0, 1.4 * math.sin(f))
        rek += v.poza(X, krok=f, houp=math.sin(2 * f), hlava=((.15 if i == 0 and od else 0) + .02 * math.sin(f), -1.02 - .05 * math.sin(f), (1.36 if i == 0 and od else 1.70) + .03 * math.sin(f + 1)), smer=(6 * math.sin(f * .5 + i) - (16 if i == 0 and od else 0), 6, 0), celist=zvyka(t, 1.3 + .15 * i), vicko=.42 + .5 * mrk(t, 41.3 + .2 * i))
        h = X @ V((0, .07, 1.83 + .02 * math.sin(2 * f)))
        rz_ = X.to_3x3()
        a = math.sin(f)
        rek += kr.poza(hip=tuple(h), yaw=0, roll=1.4 * a, bend=4 + 2.5 * math.sin(2 * f), side=-2 * a, L=tuple(h + V((.17, -.40, .24))), R=tuple(h + V((-.17, -.40, .24))), Ld=(-.6, -.6, .2), Rd=(.6, -.6, .2), Lp=(-.4, 0, 1), Rp=(.4, 0, 1), pest=(26, 26), hlava=((0, 14, -14)[i] * w(t, 39.1, 40.3, .3, .3), -3), Usmev=.55, OboNahoru=.35, Mrk=mrk(t, 39.4 + .3 * i, 41.6))
        kr.dar.matrix_world = T(*(h + V((0, -.47, .20)))) @ R4(6 * a) @ zv(1.15)
    # kalendář přeskočí z 24. prosince na 6. ledna
    KAL.matrix_world = B_ = T(1.235, -1.80, 2.235) @ R4(-7, 0, 3 * math.sin(t * 3)) @ zv(max(.01, .66 * pop(t, 38.86)))
    kal = [KAL]
    for i, p_ in enumerate(KAL_P):
        l = 0 if i == 0 else float(k(t, (40.02, 0.), (40.30, 1., "i")))
        p_[0].matrix_world = B_ @ T(0, -.010 - .008 * i, .19) @ Rx(-165 * l).to_4x4()
        kal += p_ if l < .98 else []
    scena((), rek + (kal if not od else []), bez=("gauc", "O_koberec", "O_palma", "O_kvetinac", "B_sunky"))
    okoli(t)
    svetla(KLIC=60, KLIC2=210, SLUN=150, STROP=50)
    if od:
        kamera(k(t, (C13B, (1.52, -4.30, 1.55)), (C13B + .30, (1.50, -5.0, .86), "o"), (C14, (1.50, -5.05, .80), "l")), k(t, (C13B, (1.50, -.6, 2.05)), (C13B + .30, (1.50, -1.0, 1.50), "o"), (C14, (1.50, -1.2, 1.45), "l")), 62, ruka=.004, t=t)
        na_tvar((1.5, -4.2, 1.2), (1.5, -1., 1.9), 42)
    else:
        kamera(k(t, (C13, (1.42, -3.30, 2.42)), (C13B, (1.36, -3.05, 2.42), "l")), (1.34, .1, 2.43), 47, ruka=.002, t=t)
        na_tvar((1.0, -3.2, 2.6), (1.4, .0, 2.5), 22)


# ============================================================================ 14) jak se dostali do dvanáctého patra?
def Z14(t):
    liz = w(t, 44.74, 45.02, .10, .06)                         # velbloud Jara olízne
    X = T(1.30, -.62, 0) @ R4(-90)
    scena((J,), VE[0].poza(X, hlava=(0, -1.06 - .10 * liz, 1.66 + .012 * math.sin(t * 9)), smer=(3 * math.sin(t * 1.7), 4 - 10 * liz, 0), celist=(.9, 0) if liz > .3 else zvyka(t, 1.7), vicko=.42 + .5 * mrk(t, 43.3, 44.2), oci=(20, 0)), bez=("gauc", "O_koberec"))
    okoli(t)
    svetla(KLIC=130, KLIC2=130)
    kamera(k(t, (C14, (-.14, -2.95, 1.60)), (C15, (-.17, -2.52, 1.62), "l")), (-.17, -.6, 1.60), 42, ruka=.0015, t=t)
    x = -.44

    def tata(t):
        d = stuj(J, x, -.62, 90, hlava=(float(k(t, (C14, 0.), (43.5, 0.), (43.75, -46.), (44.6, -46.), (44.74, -8.))), float(k(t, (C14, 0.), (44.74, 0.), (44.9, -10.)))), bend=2)
        d.update(tvar(t, "J", -.12, OboNahoru=.55, Mrk=max(mrk(t, 42.9, 43.62), liz), Soustredeni=.8 * liz))
        return d
    hraj(J, tata, t)
    rek = []
    if liz > .02:
        JAZYK.matrix_world = VE[0].H @ T(0, -.27, -.060) @ Rx(-34 * liz).to_4x4() @ zv(1.1, 1.25 * liz, 1.)
        rek.append(JAZYK)
    ukaz(rek)
    na_tvar((-.1, -2.4, 1.9), (0, -.62, 1.65), 14)


# ============================================================================ 15) výtahem
def Z15(t):
    ot = float(k(t, (T_CINK + .16, 0.), (T_CINK + .62, 1.)))
    rek = vytah(ot)
    S_PATRO.default_value, S_SIP.default_value = 1.8, 2.2 * (math.sin(t * 16) > 0 if t < T_CINK else 1)
    vyk = float(k(t, (T_CINK + .40, 0.), (T_CINK + 1.0, 1., "o")))      # první velbloud vystrčí hlavu ven
    X0, X1 = T(VX + 1.42 - .50 * vyk, VY + .30, .02) @ R4(-90) @ zv(.96), T(VX + 1.20 - .62 * vyk, VY - .47, .02) @ R4(90) @ zv(.96)
    nakl = VE[0].poza(X0, hlava=(-.02, -.80 - .28 * vyk, 1.62), smer=(-10 + 8 * math.sin(t * 2), 4, 0), celist=zvyka(t, 1.7), vicko=.42 + .5 * mrk(t, 46.9))
    nakl += VE[1].poza(X1, hlava=(0, -.72, 1.30), smer=(0, 10, 0), deka=True)
    nakl += KR[2].poza(False, hip=(VX + .68, VY - .02, .94), yaw=-90, bend=-3, hlava=(-12 * vyk, 0), L=(VX + .38, VY - .22, 1.30), R=(VX + .38, VY + .14, 1.30), Ld=(-.3, .3, .6), Rd=(-.3, -.3, .6), Usmev=.4, OboNahoru=.9 * ot, Udiv=.15, Mrk=mrk(t, 46.75, 47.3))
    KR[2].dar.matrix_world = T(VX + .34, VY - .04, 1.32) @ R4(-90)
    scena((MS, A) if ot > .02 else (MS,), rek + (nakl if ot > .02 else []), bez=("gauc",))
    okoli(t)
    svetla(KLIC=40, KLIC2=60, STROP=40)
    L_JID.location, L_JID.data.energy = (1.7, -2.4, 2.7), 130
    L_JID.rotation_euler = (V((VX, VY, 1.2)) - V((1.7, -2.4, 2.7))).to_track_quat("-Z", "Y").to_euler()
    kamera(k(t, (C15, (.62, -1.72, 1.50)), (46.6, (.72, -1.66, 1.42), "l"), (C16, (.95, -1.56, 1.38), "l")), k(t, (C15, (VX, -1.72, 1.52)), (46.6, (VX, -1.58, 1.42))), 57, ruka=.0015, t=t)
    x, y = 2.62, -2.12

    def mama(t):
        d = stuj(MS, x, y, -72, bend=2)
        b, n = prostor(x, y, -72)
        p = w(t, 45.15, 99, .18)
        d["R"], d["Rd"], d["Rp"] = smer(d["R"], b(-.34, .02, 1.22), p), smer((0, 0, -1), n(-.8, .75, .25), p), n(.6, .6, .3)
        d["pest"], d["prst"] = (24, 24 + 34 * p), ("R", p)
        d["hlava"] = (float(k(t, (C15, 6.), (T_CINK + .15, 6.), (T_CINK + .5, -58.))), 0)
        d.update(tvar(t, "M", .35, OboNahoru=.45, Mrk=mrk(t, 45.95, 47.1)))
        return d
    hraj(MS, mama, t)
    if ot > .02:
        kocour(lambda t: cici((VX + .20 - .06 * vyk, VY + .02, .026), -90, t, krk=(8 * math.sin(t * 2), -8, 0), Zornice=.6, Usmev=.5, scale=1.1), t)
    bod_svetlo((VX + .3, VY, 2.35), 22, "#FFE4B8")
    na_tvar((1.5, -2.2, 1.8), (x, y, 1.5), 9)


# ============================================================================ 16) miska s vodou na balkoně
BX, BY = .78, 1.55


def Z16(t):
    pije = w(t, 49.55, 99, .45)
    uj = .10 * max(0, t - 50.0) * (1 + .6 * math.sin(t * 6))
    X = T(BX + 1.62, BY + .05, 0) @ R4(-90)
    chl = math.sin(t * 15) * (t > 49.95)
    rek = VE[0].poza(X, hlava=tuple(V((0, -1.02, 1.70)).lerp(V((.02, -1.26 - uj, .52 + .012 * chl)), pije)), smer=(4 * (1 - pije), 6 + 26 * pije, 0), celist=(.25 + .2 * chl if pije > .9 else zvyka(t)[0], 0), vicko=.42 + .35 * pije, oci=(0, 0))
    rek += miska((BX - uj, BY, 0), -90, -uj)
    KAPL.matrix_world = T(BX - uj, BY, .222) @ zv(1, 1, 1)
    scena((K, A), rek + [KAPL], bez=("gauc", "O_palma", "O_kvetinac", "C_kruh"))
    okoli(t)
    svetla(KLIC=70, KLIC2=190, SLUN=150)
    kamera(k(t, (C16, (.66, -2.05, 1.05)), (C17, (.60, -1.55, .88), "l")), k(t, (C16, (.86, BY, .95)), (C17, (.70, BY, .72), "l")), 54, ruka=.002, t=t)
    x, y = .22, 1.78

    def syn(t):
        b, n = prostor(x, y, 38)
        l = w(t, C16 - .2, 49.35, .1, .3)                      # dolévá ze džbánu
        d = kluk(x, y, 38, 0, bend=10 * l, hlava=(6, 14 * l - 6 * (1 - l)))
        d["L"], d["R"] = smer(d["L"], b(.10, -.27, .66), l), smer(d["R"], b(-.10, -.27, .66), l)
        d["Ld"], d["Rd"] = smer((0, 0, -1), n(-.2, -1, .1), l), smer((0, 0, -1), n(.2, -1, .1), l)
        d["pest"] = (24 + 14 * l, 24 + 14 * l)
        d.update(Usmev=.8, OboNahoru=.5, Udiv=.15, Mrk=mrk(t, 48.6, 50.3))
        return d
    hraj(K, syn, t)
    l = w(t, C16 - .2, 49.35, .1, .25)
    if l > .02:
        c = (K.dlan(".L") + K.dlan(".R")) / 2
        DZBAN.matrix_world = T(*c) @ Rz(38).to_4x4() @ Rx(58 * l).to_4x4() @ T(0, -.03, -.10) @ zv(1.05)
        p0 = DZBAN.matrix_world @ V((0, -.045, .205))
        PROUD.matrix_world = T(*p0) @ zv(1, 1, max(.01, p0.z - .24)) if l > .8 else T(0, 0, -9)
        ukaz([DZBAN, PROUD])
    kocour(lambda t: cici((1.24, .92, 0), 164, t, krk=(6 * math.sin(t), -10, 0), Zornice=.6), t)
    if pije > .9:
        q = j0[:40]
        f = ((t - 50) * 2.2 + q[:, 0]) % 1
        CAKY.set(np.stack([BX - uj + .22 * (q[:, 1] - .5) * (1 + f), BY + .22 * (q[:, 2] - .5) * (1 + f), .25 + (.9 + .6 * q[:, 3]) * f * .4 - 4.9 * (f * .4) ** 2], 1), .009 * (.4 + q[:, 3]))
        ukaz([CAKY])
    KAUST.data.energy, KAUST.location = 9, (BX - .1, BY - .45, .75)      # 08 kaustiky: odlesky z misky běhají po velbloudovi a kocourovi
    na_tvar((.3, -.6, 1.3), (.5, 1.7, .9), 16)


KAPL = novy(Obj("R_hladina").cyl((0, 0, 0), (0, 0, .004), .222, .224, mat("r_hladina", "#59B8E0", .05, em=.16), 22).done())
PROUD = novy(Obj("R_proud").cyl((0, 0, -1), (0, 0, 0), .010, .014, mat("r_hladina", "#59B8E0", .05, em=.16), 7).done())


# ============================================================================ 17) to je Arnyho miska!
def Z17(t):
    zvih = float(k(t, (53.42, 0.), (54.02, 1.)))                # velbloud zvedne hlavu i s kocourem
    X = T(BX + 1.62, BY + .05, 0) @ R4(-90)
    chl = math.sin(t * 15) * (t < 53.3)
    rek = VE[0].poza(X, hlava=tuple(V((.02, -1.26, .52 + .012 * chl)).lerp(V((0, -1.04, 1.64)), zvih)), smer=(0, 32 - 24 * zvih, 0), celist=(.25 + .2 * chl if t < 53.3 else .15 * puls(t, 53.9, .1, .1, .1), 0), vicko=.77 - .45 * zvih + .4 * mrk(t, 54.2), oci=(0, -20 * zvih))
    rek += miska((BX, BY, 0), -90, 0)
    KAPL.matrix_world = T(BX, BY, .215)
    scena((K, A), rek + [KAPL], bez=("gauc", "O_palma", "O_kvetinac", "C_kruh"))
    okoli(t)
    svetla(KLIC=70, KLIC2=190, SLUN=150)
    kamera(k(t, (C17, (.52, -.62, .52)), (53.2, (.56, -.42, .50), "l"), (54.0, (.40, -1.55, 1.25)), (C18, (.40, -1.50, 1.28), "l")), k(t, (C17, (.62, BY - .2, .58)), (53.3, (.64, BY - .2, .55)), (54.0, (.74, BY, 1.52))), 54, ruka=.002, t=t)
    x, y = .02, 1.72

    def syn(t):
        b, n = prostor(x, y, 24)
        p = w(t, 51.25, 53.1, .18, .3)
        v = w(t, 53.6, 99, .25)
        d = kluk(x, y, 24, 0, bend=6 * p, hlava=(26 - 8 * v, 14 * p - 26 * v))
        d["L"], d["Ld"], d["Lp"] = smer(d["L"], b(.25, -.24, .66), p), smer((0, 0, -1), n(.45, -.85, -.35), p), (0, 0, -1)
        d["pest"], d["prst"] = (24 + 34 * p, 24), ("L", p)
        d.update(tvar(t, "K", -.1 + .9 * v, OboNahoru=.7, OboDolu=.3 * p, Mrk=mrk(t, 52.9)))
        return d
    hraj(K, syn, t)
    T_S = 53.10
    a0 = V((.36, .90, 0))
    if t < T_S:
        ot = float(k(t, (52.45, 0.), (52.62, 1.)))             # pomalu se otočí do kamery
        kocour(lambda t: cici(tuple(a0), 150 - 128 * ot, t, krk=(float(k(t, (C17, -10.), (52.4, -14.), (52.65, 0.))), -4, 0), usi=34, Privrene=.75, Zornice=.25, Usmev=-.6, scale=1.12), t)
    else:
        Hs = VE[0].H @ T(0, .035, .115)
        cil = V(Hs.translation)
        if t < T_S + .32:
            p = oblouk(t, T_S, T_S + .32, a0, cil)
            kocour(lambda t: dict(kde=tuple(p), yaw=-120, akce=("Jump", 9), scale=1.12, usi=20, Zornice=.8), t)
        else:
            kocour(lambda t: cici(tuple(cil), -40, t, krk=(-10, -6, 0), Privrene=.35, Zornice=.4, Usmev=.9, scale=1.12), t)
            if t > 53.95:                                      # koruna mu dosedne na hlavu
                u = float(k(t, (53.95, .5), (54.14, 0., "i")))
                KOR_A.matrix_world = T(0, 0, u) @ na_kocce("head")
                ukaz([KOR_A])
                SANTA.hide_render = True
    ukaz(dej_jiskry(jiskry(t, 54.14, tuple(V(VE[0].H.translation) + V((0, -.1, .75))), 50, 1.1, .7, .010)))
    KAUST.data.energy, KAUST.location = 9 * (t < 52.95), (BX - .1, BY - .45, .75)
    na_tvar((.3, -.9, 1.0), (.5, 1.4, .7), 14)


# ============================================================================ 18) a příště: fazole
def Z18(t):
    x0 = .10
    TAC.matrix_world = VENEC.matrix_world = T(x0, SY_, SZ_ + .004)
    v = float(k(t, (56.10, 0.), (56.42, 1., "o")))             # fazole vykoukne z výřezu
    mrkne = puls(t, 57.05, .06, .30, .10)
    FAZOLE.matrix_world = T(x0 + .01, SY_ - .20 - .07 * v, SZ_ + .055 + .035 * v + .008 * math.sin(t * 6) * v) @ R4(6 * math.sin(t * 3), 0, 14 * math.sin(t * 2.2)) @ zv(1.0 + .55 * v)
    d2 = blik(t, 57.72)
    rek = [STUL, TAC, VENEC, FAZOLE] + ([N_DIL[2][0]] if d2 > 0 else [])
    N_DIL[2][0].matrix_world, N_DIL[2][1].default_value = T(x0, SY_ + .40, 1.79) @ zv(1.05), .02 + 2.2 * d2
    scena((JS,), rek, bez=("C_kruh",) + (("C_cesko", "C_spanelsko", "N_hvezda") if d2 > 0 else ()))
    okoli(t)
    svetla(KLIC=110, KLIC2=130)
    kamera(k(t, (C18, (-.42, -2.05, 1.52)), (56.2, (-.05, -1.92, 1.26), "l"), (57.3, (.06, -1.94, 1.22), "l"), (57.75, (.10, -2.26, 1.22)), (C19, (.14, -2.22, 1.22), "l")), k(t, (C18, (x0, SY_, .92)), (56.2, (x0, SY_, .93), "l"), (57.3, (x0, SY_, .95), "l"), (57.75, (x0, SY_, 1.26))), k(t, (57.3, 44.), (57.75, 48.)), ruka=.0015, t=t)
    hraj(JS, lambda t: stul_d(JS, .10, t, y=.02, bend=16, hlava=(-6 * math.sin(t * 1.5), 14), L=(.10 + .30, -.62, SZ_ + .10), R=(.10 - .30, -.62, SZ_ + .10), Ld=(-.2, -.2, 1), Rd=(.2, -.2, 1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(58, 58), Usmev=.95, Udiv=.25 + .2 * math.sin(t * 5), OboNahoru=.8, Mrk=mrk(t, 55.6, 57.9)), t)
    drz(PRIB[0], JS, "R", (.1, -.1, 1), mer=1.1, posun=(0, 0, -.03)), drz(PRIB[1], JS, "L", (-.1, -.1, 1), mer=1.1, posun=(0, 0, -.03))
    ukaz(PRIB[:2] + dej_jiskry(jiskry(t, 56.15, (x0, SY_ - .25, .88), 50, .8, .7, .008), jiskry(t, 57.75, (x0, SY_ + .3, 1.9), 60, 1.1, .8, .010, i0=60)))
    zlata((x0, SY_ - .42, .98), 2.2 * v)
    na_tvar((.0, -1.9, 1.7), (.1, -.7, 1.0), 6)


# ============================================================================ 19) smyčka: kohout zase nakoukne do obrazu
def Z19(t):
    u = float(k(t, (C19 + .06, 1.), (C19 + .30, 0., "o")))
    d = kohout_sedi(0)
    d["X"] = d["X"] @ T(0, 0, -.55 * u)
    d["zobak"] = .75 * puls(t, 59.52, .05, .06, .08)
    d["hlava"] = trh(t, (0, (-20, 6, 0)), (59.46, (4, 7, 3)), (59.80, (-80, 2, 0)))
    d["vicko"] = max(.16, mrk(t, 59.66))
    scena((), KO.poza(**d))
    okoli(t)
    svetla()
    kamera((.20, -.86, 1.20), (.29, -.16, 1.17), 38)
    na_tvar((-.35, -2.3, 1.35), (-.1, 0, 1.0), 7)


ZABERY = [(0, C2, Z1), (C2, C3, Z2), (C3, C4, Z3), (C4, C5, Z4), (C5, C6, Z5), (C6, C7, Z6), (C7, C8, Z7), (C8, C8B, Z8), (C8B, C9, Z8B), (C9, C10, Z9), (C10, C11, Z10), (C11, C12, Z11), (C12, C13, Z12), (C13, C14, Z13), (C14, C15, Z14), (C15, C16, Z15), (C16, C17, Z16), (C17, C18, Z17), (C18, C19, Z18), (C19, 60.0, Z19)]

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    renderuj(zabery(ZABERY), int(a[1]), int(a[2]))
