"""
„Vánoce napůl“, díl 2 (YouTube Short 9:16, 60 s): fazole a král ve věnci, koledy proti číslům z loterie, pohádky proti pláži a Jar přesně uprostřed.

Spuštění:  blender -b --factory-startup -P kultura_dil2.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=2
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_dil1 import *          # noqa: E402,F403 – prostřený stůl, králové, velbloudi
from kultura_modely import _talir, _venec          # noqa: E402
from kultura_veci import *          # noqa: E402,F403

ZAC = [.42, 2.95, 6.55, 7.62, 17.85, 19.40, 22.95, 28.75, 31.70, 34.30, 36.60, 43.50, 49.10, 52.65]
priprav_dil(2, ZAC)
GS.L_TVAR.visible_glossy = False                            # pomocné světlo se nemá zrcadlit v okně
C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C14, C15, C16, C17, C17B, C18, C19, C20, C21, C22, C23, C24 = 2.90, 6.50, 7.58, 8.90, 10.80, 14.40, 17.75, 19.36, 22.92, 23.98, 26.52, 28.72, 31.64, 34.05, 36.55, 37.72, 38.92, 40.56, 43.32, 46.90, 49.0, 52.5, 54.4, 57.6
DILEK_B = dilek("R_venec_kousnuty", _venec(-22, 6), .004)
TAL_V = dilek("R_talir_v", lambda g: _talir(g, .125, CERV), .003)
SVIC = [novy(SVICKA.copy()) for _ in range(3)]
PLAM_ = [novy(PLAMEN.copy()) for _ in range(3)]
for o_ in (*SVIC, *PLAM_):
    sc.collection.objects.link(o_)


def usta_bod(q):
    """Střed pusy dospělého ve světě."""
    return q.bod("head", (0, -.165, 1.612))


def dilek_v(P_, otoc=0, sklon=0, uklon=0, o=DILEK):
    """Dílek věnce středem v bodě P_, koncem k obličeji."""
    o.matrix_world = T(*P_) @ R4(otoc, sklon, uklon) @ T(-.2, 0, -.07)
    return o


def fazole(P_, t, mer=1., yaw=0, kyv=1.):
    """Fazole s očima; v půlce drobného pohupování."""
    FAZOLE.matrix_world = T(*P_) @ R4(yaw + 6 * kyv * math.sin(t * 3), 0, 10 * kyv * math.sin(t * 2.2)) @ zv(mer)
    return FAZOLE


def stul2(t):
    """Stůl s královským věncem na španělské půlce."""
    rek = [o for o in prostri(t) if o not in (PAELLA, *KREVP, TALE[0])]
    TAC.matrix_world = VENEC.matrix_world = T(.76, -.90, SZ_ + .004) @ R4(14) @ zv(.80)
    return rek + [TAC, VENEC]


# ============================================================================ 1) au! v tom dortu je fazole!
def kousne(t):
    """Póza Jara s dílkem věnce (t = 0 je skus; stejná póza uzavírá smyčku)."""
    k0 = w(t, .30, 99, .10)                                    # po skusu trhne hlavou a dílek jde dolů
    ruka = w(t, 1.12, 1.52, .20, .10)                          # pravačka jde do pusy pro fazoli
    ven = float(k(t, (1.52, 0.), (1.98, 1., "o")))             # a podá ji do kamery
    p0 = V((XJS, -.306, 1.195))                                # pusa sedícího Jara
    m0 = (p0 + V((0, -.135, -.122))).lerp(p0 + V((0, -.070, -.030)), float(k(t, (0, 0.), (.27, 1.))))
    dil = m0.lerp(V((XJS + .19, -.50, .97)), k0)
    d = stul_d(JS, XJS, t, bend=12 - 7 * k0, hlava=(-6 * ven, -6 - 6 * k0 + 6 * ven))
    d["L"] = tuple(dil + V((.115, .0, -.05)))
    d["R"] = smer(dil + V((-.115, 0, -.05)), smer((XJS - .075, -.34, 1.19), (XJS - .150, -.60, 1.15), ven), max(ruka, ven))
    d.update(Ld=(-.35, -.25, .9), Rd=smer((.35, -.25, .9), smer((.55, .55, .55), (.35, -.55, .75), ven), max(ruka, ven)), Lp=(-1, 0, .1), Rp=smer((1, 0, .1), (.6, .5, -.4), max(ruka, ven)), pest=(46, 46 + 6 * max(ruka, ven)))
    if t < .42:
        d.update(Udiv=float(k(t, (0, 1.), (.20, 1.), (.29, .12, "i"), (.36, .12), (.42, .5))), Usmev=.2 * (t < .29), OboNahoru=.4 + .6 * w(t, .31, 99, .06), Mrk=.9 * puls(t, .29, .04, .05, .06))
    else:
        d.update(tvar(t, "J", -.35 + .3 * ven, OboNahoru=1. - .3 * ven, Mrk=mrk(t, 1.9), Soustredeni=.6 * w(t, 1.15, 1.6)))
        if ruka > .3:
            d["Udiv"] = max(d.get("Udiv", 0), .45)
    return d, dil, ven, k0


def S1(t):
    rek = stul2(t)
    scena((JS,), rek)
    okoli(t, cara=1.)
    svetla(KLIC=100, KLIC2=150)
    d, dil, ven, k0 = kousne(t)
    kamera(k(t, (0, (XJS + .02, -1.16, 1.22)), (.28, (XJS + .02, -1.10, 1.22), "l"), (.50, (XJS + .02, -1.46, 1.25), "o"), (1.5, (XJS, -1.42, 1.25), "l"), (2.0, (XJS - .05, -1.32, 1.24)), (C2, (XJS - .06, -1.26, 1.24), "l")), k(t, (0, (XJS + .01, -.25, 1.245)), (1.5, (XJS - .01, -.25, 1.27)), (2.0, (XJS - .06, -.25, 1.27))), 46, roll=k(t, (.28, 0.), (.36, 5., "o"), (.9, 0.)), ruka=.002 + .02 * puls(t, .28, .03, .05, .3), t=t)
    hraj(JS, lambda t: kousne(t)[0], t)
    od = t >= .29
    ukaz([dilek_v(dil, 0, -14 + 18 * k0, 4 - 10 * k0, DILEK_B if od else DILEK)])
    if t > 1.42:                                               # fazole mezi prsty
        ukaz([fazole(JS.dlan(".R") + V((.015, -.02, .055)), t, 1.05 + .10 * ven, -4, .4)])
    q = j0[:40]                                                # drobky a cukr letí po skusu
    u = t - .29
    if u > 0:
        P_ = np.array([XJS, -.36, 1.22]) + np.stack([(q[:, 1] - .5) * 1.5 * u, -(.2 + .7 * q[:, 2]) * u, (.2 + 1.2 * q[:, 3]) * u - 3.2 * u * u], 1)
        for i, o in enumerate(KONF):
            o.set(P_[i::4], (.004 + .007 * q[i::4, 4]) * (u < 1.1))
        ukaz(KONF)
    ukaz(dej_jiskry(jiskry(t, 2.05, tuple(JS.dlan(".R") + V((.01, -.04, .07))), 34, .55, .6, .006)))
    na_tvar((XJS - .35, -1.7, 1.55), (XJS, -.3, 1.25), 7)


# ============================================================================ 2) gratuluju, právě platíš hostinu celé rodině
XM2 = .98
CESTA = [(XM2 - .12, -.66, 1.18), (XM2 - .20, -.80, 1.05), (XM2 - .30, -.95, .86), (.55, -1.05, .764), (.47, -1.14, .760), (.44, -1.185, .735), (.43, -1.20, .66), (.42, -1.21, .14), (.40, -1.24, .070), (.38, -1.32, .050), (.26, -2.2, .050), (.14, -3.2, .050), (.10, -4.4, .012)]


def S2(t):
    vst = 1.
    ro = float(k(t, (C2, .10), (4.26, .16), (5.9, 3.45, "s"), (C3, 3.75, "l")))      # kolik účtenky je venku
    rek = stul2(t)
    p_ = [ease(min(1, max(0, (t - 5.42 - .07 * i) / .22))) for i in range(5)]      # rodina vyskočí zpoza gauče
    hosti = []
    for i, x in enumerate((-.62, .10, .72)):
        z_ = .94 - .62 * (1 - p_[i]) + .05 * math.sin(math.pi * min(1, p_[i])) + .03 * abs(math.sin(t * 6 + i)) * p_[i]
        hosti += KR[i].poza(False, hip=(x, 1.04, z_), yaw=0, bend=3, side=3 * math.sin(t * 5 + i), L=(x + .24, .80, z_ + .62 + .05 * math.sin(t * 9 + i)), R=(x - .24, .80, z_ + .60 + .05 * math.sin(t * 9 + 2 + i)), Ld=(.1, -.2, 1), Rd=(-.1, -.2, 1), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(12, 12), hlava=(4 * math.sin(t * 3 + i), -4), Usmev=.9, OboNahoru=.8, Udiv=.7 * zvaneni(t, i))
        KR[i].dar.matrix_world = T(0, 0, -9)
    hosti += VE[0].poza(T(1.62, 2.05, -.9 * (1 - p_[3])) @ R4(8), hlava=(-.06, -1.0, 1.62), smer=(6 * math.sin(t * 3), 8, 0), celist=zvyka(t, 2.), vicko=.3)
    scena((JS, MS, K), rek + hosti, bez=("O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=90, KLIC2=150, SLUN=110, VYPLN=34)
    kamera(k(t, (C2, (.62, -2.35, 1.46)), (4.2, (.66, -2.22, 1.44), "l"), (5.35, (.36, -3.55, .98)), (C3, (.30, -3.95, .86), "l")), k(t, (C2, (.72, -.3, 1.27)), (4.2, (.74, -.3, 1.26), "l"), (5.35, (.32, -.5, 1.02)), (C3, (.28, -.5, 1.02), "l")), k(t, (4.2, 47.), (5.35, 58.)), ruka=.002, t=t)

    def mama(t):
        tl = abs(math.sin((t - 2.95) * 10.5)) * w(t, 2.95, 3.95, .06, .1)      # potlesk
        h = w(t, 4.05, 99, .20)
        d = stul_d(MS, XM2, t, twist=-10)
        d["hip"], d["bend"] = (XM2, -.38, SED + .088 + .37), 6
        c = V((XM2 - .02, -.66, 1.30))
        d["L"], d["R"] = tuple(c + V((.055 + .13 * tl, 0, -.02))), smer(c + V((-.055 - .13 * tl, 0, -.02)), (XM2 - .10, -.60, 1.24), h)
        d["L"] = smer(d["L"], (XM2 + .30, -.50, 1.14), h)
        d.update(Ld=smer((-.10, -.35, .9), (.5, -.6, .5), h), Rd=smer((.10, -.35, .9), (-.35, -.75, .15), h), Lp=smer((-1, 0, 0), (-.2, -.3, 1), h), Rp=smer((1, 0, 0), (0, 0, -1), h), pest=(6, 6 + 40 * h), fL=(XM2 + .12, -.42, .12, 8, 0), fR=(XM2 - .12, -.42, .12, -8, 0), hlava=(-26 + 8 * w(t, 5.4, 99), 4))
        d.update(tvar(t, "M", .85, OboNahoru=.6, Mrk=mrk(t, 3.3, 5.0)))
        return d

    def tata(t):
        hr = w(t, 4.6, 99, .4)
        d = stul_d(JS, XJS, t, hlava=(float(k(t, (C2, 34.), (4.3, 34.), (4.7, 6.), (5.6, 0.))), float(k(t, (4.4, 0.), (4.8, 26.), (5.7, 22.), (6.0, -2.)))), bend=10 - 6 * hr)
        d.update(Usmev=.3 - 1. * hr, OboNahoru=.5 + .5 * hr, Udiv=.35 * w(t, 5.6, 99, .2), Mrk=mrk(t, 3.7, 5.3, 6.1))
        return d
    hraj(MS, mama, t), hraj(JS, tata, t)
    hraj(K, lambda t: stul_k(-.40, t, hlava=(20, 0), L=(-.26, -.50, 1.10 + .05 * math.sin(t * 9)), R=(-.54, -.50, 1.10 + .05 * math.sin(t * 9 + 1)), Ld=(0, -.1, 1), Rd=(0, -.1, 1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(58, 58), Usmev=.9, OboNahoru=.7, Udiv=.4 * w(t, 5.5, 99)), t)
    drz(PRIB[2], K, "R", (0, -.1, 1), mer=.9), drz(PRIB[3], K, "L", (0, -.1, 1), mer=.9)
    dr = [tuple(MS.dlan(".R") + V((0, -.02, -.02)))] + CESTA[1:]
    konec, sm = UCET.set(dr, .24, ro, (1, 0, 0))
    r_ = 1.25 - .10 * ro
    ROLKA.matrix_world = T(*(konec + sm.normalized().cross(V((1, 0, 0))) * -.045 * r_ * (1 if sm.z > -.5 * sm.length else -1) + V((0, 0, .0)))) @ Rx(-360 * ro / .28).to_4x4() @ zv(1, r_, r_)
    ukaz([UCET.o, ROLKA, PRIB[2], PRIB[3], fazole((XJS - .06, -.80, SZ_ + .055), t, 1.0, 10)])
    na_tvar((.5, -2.4, 1.8), (.7, -.4, 1.35), 13)


# ============================================================================ 3) cože?!
def S3(t):
    z = float(k(t, (C3, 0.), (6.70, 1., "o")))
    scena((JS,), stul2(t))
    okoli(t)
    svetla(KLIC=70, KLIC2=150, SLUN=120)
    kamera(k(t, (C3, (XJS + .03, -1.75, 1.26)), (6.70, (XJS + .01, -1.06, 1.27), "o"), (C4, (XJS + .01, -1.0, 1.27), "l")), (XJS, -.2, 1.30), 47, roll=6 * z, ruka=.016 * puls(t, 6.62, .05, .3, .3), t=t * 12)
    hraj(JS, lambda t: stul_d(JS, XJS, t, bend=4, hlava=(0, -4), L=(XJS + .165, -.17, 1.37), R=(XJS - .165, -.17, 1.37), Ld=(-.40, .15, .90), Rd=(.40, .15, .90), Lp=(-.9, .1, -.4), Rp=(.9, .1, -.4), pest=(12, 12), Lpole=(1, 0, -.25), Rpole=(-1, 0, -.25), Udiv=max(.9 * w(t, 6.56, 99, .06), 1.25 * usta(t, "J")), Usmev=-.05, OboNahoru=1.), t)
    v = float(k(t, (7.12, 0.), (7.30, 1., "o")))               # fazole vykoukne u objektivu
    ukaz([fazole((XJS - .062, -.56, 1.065 + .090 * v), t, .74, 4)])
    na_tvar((XJS + .3, -1.5, 1.5), (XJS, -.3, 1.3), 9)


# ============================================================================ 4–5) číslo čtyři: štěstí na talíři (stůl shora)
def S4(t):
    scena((), (), cislo=4)
    okoli(t, cis=zaber_cisla(t, 4, C4, C5, (.0, -.10, 2.40), (.0, .30, 2.26)))
    svetla(KLIC=60, KLIC2=50)
    ukaz(dej_jiskry(jiskry(t, C4 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))


def S5(t):
    TALC[0].matrix_world = T(-.25, -.86, SZ_ + .003) @ R4(100)
    TAL_V.matrix_world = T(.25, -.86, SZ_ + .003)
    SVICKA.matrix_world, KYTKA.matrix_world = T(-.52, -1.02, SZ_ + .003), T(.50, -.70, SZ_ + .003)
    PLAMEN.matrix_world = T(-.52, -1.02, SZ_ + .203) @ zv(1 + .10 * math.sin(t * 17), 1, 1.1)
    dilek_v((.25, -.86, SZ_ + .092), 60)
    for i, (x, y) in enumerate(((-.25, -1.035), (-.25, -.685), (.25, -1.035), (.25, -.685))):
        PRIB[i].matrix_world = T(x - .09, y, SZ_ + .008) @ R4(90, 0, 0) @ Rx(90).to_4x4() @ T(0, 0, -.0)
    cum = w(t, 9.75, 99, .35)                                  # kocour strčí hlavu nad kapra
    scena((A,), [STUL, TALC[0], TAL_V, SVICKA, PLAMEN, KYTKA, DILEK, *PRIB[:4]])
    okoli(t)
    svetla(KLIC=150, KLIC2=120, VYPLN=60)
    SANTA.hide_render = True                                   # shora mají být vidět uši
    a = float(k(t, (C5, 76.), (C6, 92., "l")))
    h = float(k(t, (C5, 2.36), (C6, 2.10, "l")))
    kam.matrix_world = T(0, -.86, h) @ Rz(a).to_4x4()          # kolmo shora: Česko nahoře, Španělsko dole
    kam.data.angle = rad(48)
    kocour(lambda t: cici((-.27, -.20 - .30 * cum, SED + .02), 0, t, krk=(10 * math.sin(t * 2.5), 16 * cum - 40 * w(t, 10.35, 99, .1), 0), Zornice=.9), t)
    ukaz(dej_jiskry(jiskry(t, 9.34, (-.25, -.86, .84), 34, .6, .8, .007), jiskry(t, 9.42, (.25, -.86, .90), 34, .6, .8, .007, i0=40)))
    na_tvar((.5, -1.9, 2.0), (0, -.86, .8), 12)


# ============================================================================ 6) kapří šupina pod talířem, abychom měli peníze
XK6, XJ6 = -.80, -.24


def S6(t):
    rek = [STUL, SVICKA, PLAMEN, TALC[0], TALC[1], SUPINA]
    zd = float(k(t, (10.86, 0.), (11.30, 1.), (12.86, 1.), (13.14, 0., "i")))      # kluk nadzvedne talíř
    vyb = float(k(t, (13.72, 0.), (14.34, 1., "o")))           # a talíř vyjede na sloupci mincí
    bouch = .012 * math.sin(t * 60) * puls(t, 13.45, .2, .1, .1)
    tx, ty = XK6 + .02, -.80
    TALC[0].matrix_world = T(tx, ty, SZ_ + .004 + .17 * zd + .40 * vyb + bouch) @ R4(15, -14 * zd + 6 * vyb * math.sin(t * 20), 5 * vyb * math.sin(t * 17))
    TALC[1].matrix_world = T(XJ6 - .02, -.80, SZ_ + .003) @ R4(-25)
    SVICKA.matrix_world, PLAMEN.matrix_world = T(-.50, -1.04, SZ_ + .003) @ zv(.8), T(-.50, -1.04, SZ_ + .163) @ zv(.8 + .08 * math.sin(t * 17), .8, .9 + .10 * math.sin(t * 11.3))
    scena((K, J), rek)
    okoli(t)
    svetla(KLIC=150, KLIC2=60)
    kamera(k(t, (C6, (-.54, -2.45, 1.28)), (13.6, (-.57, -2.22, 1.20), "l"), (C7, (-.58, -2.42, 1.28), "l")), k(t, (C6, (-.55, -.3, 1.04)), (13.6, (-.58, -.3, 1.02), "l"), (C7, (-.60, -.3, 1.13), "l")), 47, ruka=.0015 + .006 * vyb, t=t)

    def syn(t):
        d = stul_k(XK6, t, bend=10 + 6 * zd * (1 - vyb))
        z_ = .045 + .17 * zd
        us = w(t, 13.70, 99, .10)
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = smer((tx + sg * .165, ty + .10, SZ_ + z_), (tx + sg * .30, -.42, 1.24), us)
            d[s + "d"] = smer((-sg * .45, -.85, .05), (sg * .4, -.2, .9), us)
            d[s + "p"] = smer((-sg * .5, 0, .8) if zd > .3 else (0, 0, -1), (0, -1, 0), us)
        d["pest"] = (24 - 16 * us, 24 - 16 * us)
        d["hlava"] = (float(k(t, (11.6, 0.), (11.9, 26.), (12.8, 22.), (13.1, 0.))), 10 - 16 * us)
        d.update(Usmev=.35 + .6 * us, OboNahoru=.4 + .6 * us, Udiv=.75 * us, Mrk=mrk(t, 11.2, 12.95))
        return d

    def tata(t):
        n = w(t, 11.55, 13.0, .28, .25)                        # ukáže šupinu a zasune ji pod talíř
        pod = float(k(t, (12.44, 0.), (12.72, 1.)))
        d = stul_d(J, XJ6, t, side=-6 * n, bend=13 + 5 * pod * n)
        d["R"] = smer((XJ6 - .19, -.60, SZ_ + .055), smer((XJ6 - .16, -.66, 1.13), (tx + .20, -.74, SZ_ + .085), pod), n)
        d["Rd"], d["Rp"] = smer((.35, -.9, .05), smer((-.35, -.45, .8), (-.9, -.35, -.12), pod), n), smer((0, 0, -1), smer((-.3, -.9, 0), (0, 0, 1), pod), n)
        d["pest"] = (24, 24 + 14 * n)
        d["hlava"] = (float(k(t, (C6, -20.), (11.9, -6.), (12.4, -10.), (12.7, -34.), (13.6, -34.))), 4 + 6 * pod)
        us = w(t, 13.75, 99, .12)
        d.update(Usmev=.55 + .3 * us, OboNahoru=.4 + .5 * us, Udiv=.5 * us, Mrk=mrk(t, 11.5, 13.3))
        return d
    hraj(K, syn, t), hraj(J, tata, t)
    pod = float(k(t, (12.44, 0.), (12.72, 1.)))
    if t > 11.62:
        if t < 12.80:
            p0 = J.dlan(".R") + V((-.035, -.02, .075 * (1 - pod)))
            SUPINA.matrix_world = T(*p0) @ R4(14 * math.sin(t * 5) * (1 - pod), 70 * (1 - pod), -12 * (1 - pod)) @ zv(1.35 - .15 * pod)
        else:
            SUPINA.matrix_world = T(tx, ty, SZ_ + .004) @ zv(1.2)
    else:
        SUPINA.matrix_world = T(0, 0, -9)
    ukaz(dej_jiskry(jiskry(t, 12.10, tuple(J.dlan(".R") + V((-.03, -.05, .07))), 26, .4, .6, .006), jiskry(t, 13.74, (tx, ty, .95), 60, 1.5, .8, .009, i0=60)))
    if vyb > 0:                                                # sloupec mincí a fontána kolem
        q, u = j0[:150], t - 13.72
        n1 = 70
        zz = SZ_ + .02 + .40 * vyb * (q[:n1, 0])
        a = 6.283 * q[:n1, 1]
        P1 = np.stack([tx + .085 * np.sqrt(q[:n1, 2]) * np.cos(a), ty + .085 * np.sqrt(q[:n1, 2]) * np.sin(a), zz], 1)
        a, f = 6.283 * q[n1:, 1], np.maximum(0, u - .45 * q[n1:, 0])
        v_ = .35 + .6 * q[n1:, 2]
        P2 = np.stack([tx + v_ * np.cos(a) * f, ty + v_ * np.sin(a) * f - .1 * f, SZ_ + .06 + (1.6 + 1.5 * q[n1:, 3]) * f - 4.4 * f * f], 1)
        P2[:, 2] = np.where(f > 0, np.maximum(P2[:, 2], SZ_ + .012), -50)
        lez = P2[:, 2] <= SZ_ + .013
        MINCE.set(np.concatenate([P1, P2]), np.full(150, .026), np.concatenate([.35 * q[:n1, 3], np.where(lez, .1, 12 * f + 6 * q[n1:, 4])]), 6.283 * q[:, 5])
        ukaz([MINCE])
    bod_svetlo((-.50, -1.0, 1.08), 1.6 + .3 * math.sin(t * 13))
    zlata((tx, -1.15, 1.05), 5 * vyb)
    na_tvar((-.6, -1.9, 1.6), (-.55, -.3, 1.12), 9)


# ============================================================================ 7) fazole do věnce… abys o ně přišel
XV7, YV7 = .50, -.88


def S7(t):
    TAC.matrix_world = VENEC_C.matrix_world = T(XV7, YV7, SZ_ + .004)
    druha = t >= 16.36
    scena((JS,) if druha else (MS,), [STUL, TAC, VENEC_C, FAZOLE] + ([] if druha else [KYTKA]))
    okoli(t)
    svetla(KLIC=70, KLIC2=170, SLUN=115)
    if not druha:                                              # fazole se přikrade a skočí do věnce
        KYTKA.matrix_world = T(1.02, -.72, SZ_ + .003)
        top = V((XV7 - .02, YV7 - .19, SZ_ + .155))
        kr = [(14.40, V((.90, -1.05, SZ_ + .058))), (14.72, V((.83, -1.10, SZ_ + .058))), (15.04, V((.73, -1.12, SZ_ + .058))), (15.50, V((.70, -1.125, SZ_ + .058))), (15.86, top)]
        P_ = kr[0][1]
        for (a, p), (b, q) in zip(kr, kr[1:]):
            if t >= a:
                P_ = p.lerp(q, 1) if t >= b else (p if (q - p).length < .05 else oblouk(t, a + .06, b, p, q))
        pada = float(k(t, (15.90, 0.), (16.22, 1.)))
        P_ = V(P_) + V((0, 0, .03 - .13 * pada))
        pohl = float(k(t, (15.06, 0.), (15.16, -34.), (15.26, -34.), (15.34, 34.), (15.44, 34.), (15.50, 0.)))
        fazole(P_, t, 1.12, pohl + 8, .5)
        kamera(k(t, (C7, (.74, -2.30, 1.20)), (15.5, (.66, -2.16, 1.18), "l"), (16.36, (.54, -2.02, 1.24), "l")), k(t, (C7, (.70, -.9, .97)), (15.5, (.63, -.9, .96), "l"), (16.36, (.53, -.9, .98), "l")), 44, ruka=.001, t=t)
        hraj(MS, lambda t: stul_d(MS, .62, t, y=.02, bend=20, hlava=(-6, 8), L=(.62 + .30, -.50, 1.0), R=(.62 - .30, -.50, 1.0), Ld=(-.6, -.2, .7), Rd=(.6, -.2, .7), Usmev=.95, OboNahoru=.5, Udiv=.75 * usta(t, "M"), Mrk=mrk(t, 14.9, 15.7)), t)
        ukaz(dej_jiskry(jiskry(t, 15.96, tuple(top), 30, .7, .6, .007)))
    else:                                                      # peněžence narostou křídla
        FAZOLE.matrix_world = T(0, 0, -9)
        kr_ = float(k(t, (16.52, 0.), (16.74, 1., "o")))
        let = max(0, t - 16.86)
        P0 = V((.62, -1.02, SZ_ + .004))
        P_ = P0 + V((-.02 * let - .10 * math.sin(let * 5) * min(1, let * 2), -.95 * let ** 2, .95 * let + .30 * let ** 2 + .03 * math.sin(t * 34)))
        rek = penezenka(T(*P_) @ R4(6 + 14 * math.sin(let * 5), -18 * min(1, let * 3), 6 * math.sin(t * 9) * min(1, let * 3)) @ zv(1.18), 10 + 42 * math.sin(t * 34) if t > 16.74 else 20)
        for o in KRIDLA:
            o.matrix_world = o.matrix_world @ zv(max(.01, kr_))
        VENEC_C.matrix_world = TAC.matrix_world = T(1.0, -.86, SZ_ + .004)
        ukaz(rek[:1] + (rek[1:] if kr_ > .02 else []))
        kamera(k(t, (16.36, (.52, -2.18, 1.20)), (16.9, (.50, -2.10, 1.20), "l"), (C8, (.44, -2.42, 1.42), "l")), k(t, (16.36, (.52, -.6, 1.06)), (16.9, (.50, -.6, 1.08), "l"), (C8, (.42, -.5, 1.42), "l")), 48, ruka=.002, t=t)

        def tata(t):
            ch = w(t, 17.02, 99, .14)                          # hrábne po ní a mine
            m = w(t, 17.32, 99, .12)
            d = stul_d(JS, XJS, t, bend=14 + 6 * ch * (1 - m), hlava=(float(k(t, (16.4, 0.), (16.6, 12.), (17.0, 12.), (17.3, 4.))), float(k(t, (16.4, 14.), (16.95, 18.), (17.4, -22.)))))
            z_ = 1.12 + .42 * m
            d["L"], d["R"] = smer(d["L"], (XJS + .24 - .10 * m, -.66, z_), ch), smer(d["R"], (XJS - .16 + .06 * m, -.66, z_ + .03), ch)
            d["Ld"], d["Rd"] = smer((-.35, -.9, .05), (-.25, -.55, .75), ch), smer((.35, -.9, .05), (.25, -.55, .75), ch)
            d["Lp"], d["Rp"] = smer((0, 0, -1), (-1, 0, .1), ch), smer((0, 0, -1), (1, 0, .1), ch)
            d["pest"] = (24 - 16 * ch + 40 * m, 24 - 16 * ch + 40 * m)
            d["hip"] = (XJS, -.05 - .20 * ch, SED + .088 + .22 * ch)
            d.update(Usmev=.5 - 1. * ch, OboNahoru=.5 + .5 * ch, Udiv=.30 * w(t, 16.6, 99) + .5 * ch, Mrk=mrk(t, 16.5))
            return d
        hraj(JS, tata, t)
        q, u = j0[:26], np.maximum(0, t - 16.9 - .5 * j0[:26, 0])      # bankovky, které vytrousila
        B_ = np.stack([.60 + (q[:, 1] - .5) * .8 * u - .04, -1.05 - .5 * q[:, 2] * u, SZ_ + .15 + (1.3 + .8 * q[:, 3]) * u - 1.5 * u * u], 1)
        B_[:, 2] = np.where(u > 0, B_[:, 2], -50)
        BANK.set(B_, np.full(26, .034), t)
        ukaz([BANK] + dej_jiskry(jiskry(t, 16.60, (.62, -1.04, SZ_ + .12), 34, .8, .6, .008)))
    na_tvar((.5, -2.0, 1.7), (.5, -.4, 1.2), 10)


# ============================================================================ 8) já mám krále!
XK8 = .34


def S8(t):
    zv_ = float(k(t, (17.80, 0.), (18.36, 1., "o")))           # figurka letí nad hlavu
    rek = [STUL, TAL_V, DILEK_B, FIG_K, PAPR]
    TAL_V.matrix_world = T(XK8, -.82, SZ_ + .003)
    dilek_v((XK8 + .02, -.82, SZ_ + .092), 40, o=DILEK_B)
    scena((K, JS), rek)
    okoli(t)
    svetla(KLIC=80, KLIC2=150)
    kamera(k(t, (C8, (XK8 + .14, -2.02, 1.00)), (18.4, (XK8 + .12, -2.08, 1.02)), (C9, (XK8 + .10, -1.94, 1.02), "l")), k(t, (C8, (XK8 + .13, -.5, 1.04)), (18.4, (XK8 + .13, -.5, 1.24)), (C9, (XK8 + .13, -.5, 1.25), "l")), 50, roll=k(t, (C8, -4.), (C9, 3., "l")), t=t)

    def syn(t):
        d = stul_k(XK8, t, bend=14 - 14 * zv_, hlava=(0, 14 - 34 * zv_))
        d["R"], d["Rd"], d["Rp"] = smer((XK8 - .06, -.60, SZ_ + .17), (XK8 - .075, -.36, 1.44), zv_), smer((.2, -.7, .5), (.05, -.12, 1), zv_), smer((.6, .4, -.4), (.5, -.8, 0), zv_)
        d["L"], d["Ld"], d["Lp"] = smer((XK8 + .16, -.56, SZ_ + .06), (XK8 + .26, -.34, 1.10), zv_), smer((-.3, -.9, .05), (.3, -.3, .9), zv_), (-.6, -.6, 0)
        d["pest"] = (24 + 30 * zv_, 50)
        d.update(tvar(t, "K", .75, OboNahoru=1., Mrk=mrk(t, 18.9)))
        return d
    hraj(K, syn, t)
    hraj(JS, lambda t: stul_d(JS, XK8 + .47, t, bend=20, hlava=(-26, 6), L=(XK8 + .56, -.40, 1.05), R=(XK8 + .38, -.40, 1.05), Ld=(-.35, .25, .9), Rd=(.35, .25, .9), Lp=(-.7, .5, 0), Rp=(.7, .5, 0), pest=(40, 40), Usmev=-.8, OboNahoru=.4, Mrk=mrk(t, 18.5)), t)
    p = K.dlan(".R") + V((.012, -.012, .035))
    FIG_K.matrix_world = T(*p) @ R4(14 * math.sin(t * 2.2), 4) @ zv(1.85)
    PAPR.matrix_world = T(p.x, p.y + .22, p.z + .13) @ Ry(t * 30).to_4x4() @ zv(1.25 * w(t, 18.24, 99, .2) + .001)
    ukaz(dej_jiskry(jiskry(t, 18.34, tuple(p + V((0, -.04, .12))), 70, 1.1, .9, .009)))
    zlata(p + V((0, -.30, .1)), 5 * zv_)
    na_tvar((XK8 - .3, -1.9, 1.3), (XK8, -.4, 1.12), 7)


# ============================================================================ 9) korunu a štěstí na celý rok
XK9_, XM9, XJ9_ = .10, .66, -.50


def S9(t):
    dos = float(k(t, (20.55, .20), (20.96, 0., "i")))          # koruna klesá na hlavu
    ces = float(k(t, (19.95, 0.), (20.50, 1.)))                # předtím ji Marmodl drží u sebe a zvedá
    ru = float(k(t, (21.05, 1.), (21.35, 0.)))
    ko = pop(t, 21.90)
    scena((K, MS, JS, A), [KOR_K, UCET.o], bez=("C_cislo",))
    okoli(t)
    svetla(KLIC=90, KLIC2=150, VYPLN=34)
    kamera(k(t, (C9, (.12, -3.22, .90)), (20.9, (.10, -3.02, .96), "l"), (C10, (.10, -3.26, 1.0), "l")), k(t, (C9, (.10, 0, 1.18)), (C10, (.10, 0, 1.20), "l")), 56, ruka=.0015, t=t)

    def syn(t):
        s = w(t, 21.2, 99, .2)
        d = kluk(XK9_, -.02, 0, SED - .012, hlava=(0, -8 - 6 * s), bend=-2)
        for a, sg in (("L", 1), ("R", -1)):
            d[a], d[a + "d"], d[a + "p"] = smer((XK9_ + sg * .19, -.06, SED + .50), (XK9_ + sg * .33, -.12, SED + .98 + .03 * math.sin(t * 9)), s), smer((-sg * .7, -.3, -.4), (sg * .35, -.1, .9), s), smer((0, -.5, -.8), (0, -1, 0), s)
        d["pest"] = (40 - 32 * s, 40 - 32 * s)
        d.update(Usmev=.9, OboNahoru=.5 + .4 * s, Udiv=.10 + .5 * s, Mrk=max(mrk(t, 19.9), .95 * puls(t, 20.86, .08, .1, .1)))
        return d
    hraj(K, syn, t)
    KOR_K.matrix_world = na_kosti(K) @ T(0, 0, dos)
    kc = KOR_K.matrix_world @ V((0, .008, 1.16))
    kd = V((XM9 - .12, -.74, 1.20)) - kc
    KOR_K.matrix_world, kc = T(*(kd * (1 - ces) + V((0, -.10, .10)) * math.sin(math.pi * ces))) @ KOR_K.matrix_world, kc + kd * (1 - ces) + V((0, -.10, .10)) * math.sin(math.pi * ces)

    def mama(t):
        d = stuj(MS, XM9, -.40, 0, 0, bend=2, twist=-26 * ru * ces, side=6 * ru * ces)
        for s, sg in (("L", 1), ("R", -1)):                    # koruna mezi dlaněmi
            d[s] = smer((XM9 + sg * .22, -.44, .92), kc + V((sg * .150, -.02, -.02)), ru)
            d[s + "d"], d[s + "p"] = smer((0, 0, -1), (-.30 * ces - sg * .15, -.25, .9), ru), smer((-sg, 0, 0), (-sg, .1, 0), ru)
        d["pest"] = (20, 20)
        tl = w(t, 21.4, 99, .2)
        a = abs(math.sin((t - 21.4) * 10.5))
        c = V((XM9 - .10, -.72, 1.26))
        d["L"], d["R"] = smer(d["L"], c + V((.06 + .12 * a, 0, 0)), tl), smer(d["R"], c + V((-.06 - .12 * a, 0, 0)), tl)
        d["Ld"], d["Rd"] = smer(d["Ld"], (-.1, -.35, .9), tl), smer(d["Rd"], (.1, -.35, .9), tl)
        if tl > .5:
            d.update(Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(6, 6))
        d["hlava"] = (-34 * ru * ces - 16 * tl, 10 * (1 - ces) - 6)
        d.update(tvar(t, "M", .8, OboNahoru=.5, Mrk=mrk(t, 19.8, 21.3)))
        return d
    hraj(MS, mama, t)
    hraj(JS, lambda t: stuj(JS, XJ9_, -.62, 16, 0, bend=6, hlava=(14, 8 + 3 * math.sin(t * 2)), L=(XJ9_ + .17, -.72, .82), R=(XJ9_ - .17, -.70, .82), Usmev=-.75, OboNahoru=.35, Mrk=mrk(t, 20.2, 21.7, 22.4)), t)
    n = 150                                                    # účtenka omotaná kolem Jara
    a, zz = np.linspace(0, 6.283 * 2.45, n), np.linspace(1.30, .72, n)
    r_ = .245 + .02 * np.sin(a * 3)
    UCET.set(np.stack([XJ9_ + r_ * np.cos(a - 1.2), -.64 + r_ * .86 * np.sin(a - 1.2), zz], 1), .15, 99, (0, 0, 1))
    kocour(lambda t: cici((-.135, -.06, SED - .005), 6, t, krk=(12 * math.sin(t * 1.7), -8 * ko, 0), Zornice=.6, Usmev=.9 * w(t, 21.9, 99)), t)
    if ko > .02:
        KOR_A.matrix_world = T(0, 0, .10 * (1 - min(1, ko))) @ na_kocce("head")
        ukaz([KOR_A])
        SANTA.hide_render = True
    js = [jiskry(t, 20.96, tuple(K.bod("head", (0, -.05, 1.26))), 60, 1.1, .8, .010), jiskry(t, 21.92, (-.135, -.15, 1.02), 30, .8, .7, .008, i0=60)]
    ukaz(dej_jiskry(*js))
    q, u = j0[:90], t - 21.30                                  # barevné papírky štěstí
    if u > 0:
        f = np.maximum(0, u - .5 * q[:, 0])
        P_ = np.stack([.10 + (q[:, 1] - .5) * 2.0, -.6 + (q[:, 2] - .5) * 1.4, 2.65 - .95 * f - .12 * np.sin(f * 5 + 9 * q[:, 3])], 1)
        PAPIRY.set(P_, .016 + .014 * q[:, 4], t)
        ukaz([PAPIRY])
    zlata((XK9_, -.7, 2.1), 12 * w(t, 20.9, 99, .1))
    na_tvar((0, -2.4, 1.6), (.1, -.2, 1.4), 13)


# ============================================================================ 10–12) číslo pět: koledy × čísla z loterie (stejná řada kluků vlevo a vpravo)
def S10(t):
    scena((), (), cislo=5)
    okoli(t, cis=zaber_cisla(t, 5, C10, C11, (.22, -.10, 1.98), (.10, .30, 2.10)))
    svetla(KLIC=60, KLIC2=50)
    ukaz(dej_jiskry(jiskry(t, C10 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))


def zpiva(t, i, f=1.):
    """Dlouhé samohlásky sboru."""
    return .35 + .45 * max(0, math.sin(t * 4.2 * f + .15 * i)) ** .7


def S11(t):
    x0 = -.74
    kyv = math.sin((t - C11) * 2.6)
    scena((K, K2, K3, A), [*SVIC, *PLAM_], bez=("gauc",))
    okoli(t)
    svetla(KLIC=95, KLIC2=40, STROM=32, MESTO=80)
    kamera(k(t, (C11, (x0 + .05, -3.75, .92)), (C12, (x0 - .02, -3.38, .94), "l")), k(t, (C11, (x0, -.6, 1.0)), (C12, (x0, -.6, .99), "l")), 46, ruka=.0015, t=t)
    for i, (q, x) in enumerate(((K3, x0 - .46), (K, x0), (K2, x0 + .46))):
        y = -.95 - (.16 if i == 1 else 0)

        def poza(t):
            return kluk(x, y, (12, 0, -12)[i], KOB if y < -.9 and abs(x) < 1.3 else KOB, side=5 * math.sin((t - C11) * 2.6), hlava=(0, -12), tilt=4 * math.sin((t - C11) * 2.6), L=(x + .035, y - .24, .66), R=(x - .035, y - .24, .66), Ld=(-.3, -.75, .5), Rd=(.3, -.75, .5), Lp=(-1, 0, .1), Rp=(1, 0, .1), pest=(56, 56),
                        Usmev=.55, Udiv=.25 + zpiva(t, i), OboNahoru=1., Mrk=.97 * puls((t - C11 + .5 * i) % 1.7, .35, .12, .85, .12))
        hraj(q, poza, t)
        c = (q.dlan(".L") + q.dlan(".R")) / 2 + V((0, -.01, .0))
        SVIC[i].matrix_world = T(*c) @ R4(0, 0, 3 * kyv) @ zv(.9)
        PLAM_[i].matrix_world = SVIC[i].matrix_world @ T(0, 0, .20) @ zv(1.4 + .10 * math.sin(t * 17 + i), 1.4, 1.5 + .2 * math.sin(t * 11.3 + 2 * i))
    vy = w(t, 25.55, 99, .2)                                   # kocour zavyje s nimi
    kocour(lambda t: cici((x0 + .24, -1.52, KOB), 10, t, krk=(0, -34 * vy, 0), Mnau=.9 * vy * (.6 + .4 * math.sin(t * 9)), Privrene=.8 * vy, Usmev=0, Zornice=.5), t)
    bod_svetlo((x0, -1.5, 1.05), 5 + .5 * math.sin(t * 13))
    na_tvar((x0 - .3, -2.9, 1.4), (x0, -1.0, 1.0), 10)


def S12(t):
    x0 = .52
    ot = 380 * (t - C12) + 60
    scena((K, K2, K3), buben(t, ot, 1.02, .02) + [KOULE, *KOUL_T], bez=("gauc", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=60, KLIC2=170, SLUN=110)
    kamera(k(t, (C12, (x0 + .20, -3.75, 1.02)), (C13, (x0 + .24, -3.35, 1.08), "l")), k(t, (C12, (x0 + .20, -.5, 1.08)), (C13, (x0 + .22, -.5, 1.10), "l")), 48, ruka=.0015, t=t)
    ch = float(k(t, (27.50, 0.), (28.05, 1., "i")))            # výherní koule vyjede skluzem do misky
    XB_, zc = 1.02, ZB - RB
    B0, B1, B2 = V((XB_, -.10, zc + .02)), V((XB_, -.38, zc - .10)), V((XB_, -.40, zc - .15))
    p = (B0.lerp(B1, ch / .7) if ch < .7 else B1.lerp(B2, (ch - .7) / .3)) if ch > 0 else V((0, 0, -9))
    vz = w(t, 28.18, 99, .2)
    for i, (q, x, y) in enumerate(((K3, .16, -.92), (K, .58, -1.06), (K2, 1.32, -.96))):
        def poza(t):
            d = (klek if i == 2 else kluk)(x, y, (18, 14, -38)[i], 0 if i == 2 else KOB, bend=2, hlava=((-10, 20, -6)[i], (-8, -8, -24)[i]), Usmev=.7, OboNahoru=.9, Udiv=.35 + .25 * math.sin(t * 6 + i), Mrk=mrk(t, 27. + .3 * i))
            b, n = prostor(x, y, (18, 14, -38)[i])
            if i == 0:                                         # povzbuzují pěstmi
                a = .05 * math.sin(t * 12 + i)
                d.update(L=b(.22, -.16, .86 + a), R=b(-.22, -.16, .86 - a), Ld=n(-.2, -.2, 1), Rd=n(.2, -.2, 1), Lp=n(-1, 0, 0), Rp=n(1, 0, 0), pest=(60, 60))
            else:
                d["L"], d["Ld"], d["Lp"] = smer(d["L"], (p.x - .12, -.62, max(p.z, .5) + .05), vz) if ch > 0 else d["L"], smer((0, 0, -1), (.75, .45, -.2), vz), (0, .3, -1)
            return d
        hraj(q, poza, t)
    KOULE.matrix_world = T(*p) @ R4(0, -300 * (1 - ch))
    ukaz(dej_jiskry(jiskry(t, 28.05, tuple(B2 + V((0, -.05, .1))), 40, .9, .7, .009)))
    na_tvar((.4, -2.9, 1.6), (.6, -.9, 1.1), 13)


# ============================================================================ 13) čtyři sta tisíc eur!
def S13(t):
    x, y = .46, -1.05
    sv = blik(t, 29.36) * (1 + .25 * puls(t, 30.60, .06, .1, .5))
    N_VYH.matrix_world, S_VYH.default_value = T(x, y + .95, 1.92) @ zv(.86), .02 + 2.2 * sv
    Z_VYH[0].matrix_world, Z_VYH[1].default_value = T(x, y + 1.0, 2.03) @ zv(1.0, 1, .5), .30 * sv
    scena((K, K2, K3), [KOULE, *KOUL_T, N_VYH, Z_VYH[0]], bez=("gauc", "O_palma", "O_kvetinac", "C_spanelsko", "C_cesko", "N_hvezda"))
    okoli(t)
    svetla(KLIC=60, KLIC2=160, SLUN=120)
    kamera(k(t, (C13, (x - .10, y - 1.50, .92)), (30.5, (x - .02, y - 2.0, .94), "l"), (C14, (x, y - 2.12, .96), "l")), k(t, (C13, (x - .06, y, 1.12)), (30.5, (x, y, 1.28), "l"), (C14, (x, y, 1.30), "l")), 54, roll=1.5 * math.sin((t - C13) * 1.9), t=t)

    def syn(t):
        e = w(t, 30.55, 99, .15)
        d = kluk(x, y, 0, KOB, side=3 * math.sin(t * 3), bend=-3 - 5 * e, hlava=(4 * math.sin(t * 2.4), -12 - 8 * e))
        b, n = prostor(x, y, 0)
        d["R"], d["Rd"], d["Rp"] = b(-.19 - .02 * e, -.12, 1.13 + .10 * e), n(.05, -.35, .9), n(.35, -.9, .3)
        d["L"], d["Ld"], d["Lp"] = b(.30 + .06 * e, -.16, .86 + .22 * e + .03 * math.sin(t * 5)), n(.6, -.4, .6), n(-.2, -.6, .8)
        d["pest"] = (8, 26)
        d.update(tvar(t, "K", .5, OboNahoru=1., Mrk=.95 * puls(t, 30.7, .12, .45, .15)))
        d["Udiv"] = max(d["Udiv"], .55 * e * (t < 31.45))
        return d
    hraj(K, syn, t)
    KOULE.matrix_world = T(*(K.dlan(".R") + V((.0, -.015, .085)))) @ R4(6 * math.sin(t * 3)) @ zv(1.0)
    for q, sg in ((K3, -1), (K2, 1)):
        xx, yy = x + sg * .49, y + .36

        def poza(t):
            a = max(w(t, 29.4, 99, .2) * .5, w(t, 30.6, 99, .12))
            b, n = prostor(xx, yy, -sg * 14)
            d = kluk(xx, yy, -sg * 14, KOB, side=-sg * 4 * math.sin(t * 3))
            for s, s2 in (("L", 1), ("R", -1)):
                d[s], d[s + "d"], d[s + "p"] = smer(d[s], b(s2 * .27, -.10, 1.22 + .04 * math.sin(t * 10 + s2)), a), smer((0, 0, -1), n(s2 * .3, -.1, .95), a), n(0, -1, 0)
            d.update(pest=(8, 8), hlava=(0, -10), Usmev=.8, OboNahoru=1., Udiv=.25 + .5 * a * zpiva(t, sg))
            return d
        hraj(q, poza, t)
    ukaz(dej_jiskry(jiskry(t, 29.40, (x, y + .8, 2.1), 60, 1.3, .9, .011), jiskry(t, 30.62, (x, y + .3, 2.0), 90, 1.8, .9, .012, i0=70)))
    zlata((x, y - .5, 1.95), 12 * sv)
    na_tvar((x - .3, y - 1.9, 1.3), (x, y, 1.05), 9)


# ============================================================================ 14) to je moje číslo! jsme bohatí!
def S14(t):
    sk = t >= 32.92
    x = .46
    if not sk:                                                 # detail: los vedle obličeje
        scena((JS,), [LOS], bez=("gauc", "O_palma", "O_kvetinac"))
        okoli(t)
        svetla(KLIC=70, KLIC2=160, SLUN=120)
        kamera(k(t, (C14, (x + .02, -2.55, 1.50)), (31.86, (x, -2.12, 1.50), "o"), (32.92, (x, -2.02, 1.50), "l")), (x, -.6, 1.52), 43, roll=-3, ruka=.006, t=t * 3)

        def tata(t):
            y = -.70
            los = puls(t, 32.02, .10, .26, .12)                # zkontroluje číslo
            d = stuj(JS, x, y, 0, 0, bend=2, hlava=(0, 2 + 20 * los))
            for s, sg in (("L", 1), ("R", -1)):
                d[s], d[s + "d"], d[s + "p"] = (x + sg * .176, y - .34, 1.215 + .008 * math.sin(t * 34)), (-sg * .25, -.30, .9), (-sg * .8, .5, 0)
            d["pest"] = (22, 22)
            d.update(tvar(t, "J", .85, OboNahoru=1., Mrk=max(mrk(t, 32.45), .45 * los)))
            return d
        hraj(JS, tata, t)
        LOS.matrix_world = T(x, -.70 - .39, 1.305 + .008 * math.sin(t * 34)) @ R4(0, -6, 1.5 * math.sin(t * 9)) @ zv(1.06)
        na_tvar((x + .2, -2.0, 1.75), (x, -.7, 1.5), 9)
        return
    u = t - 32.92                                              # skáče na gauči, prší bankovky
    f = (u / .52) % 1
    v = .30 * 4 * f * (1 - f)
    mk = max(0, 1 - 9 * abs(f - .0)) + max(0, 1 - 9 * abs(f - 1.))      # dosednutí
    x = .34
    scena((JS, MS, A), [LOS, BANK.o])
    okoli(t)
    svetla(KLIC=100, KLIC2=170, VYPLN=40)
    kamera(k(t, (32.92, (.36, -2.55, 1.10)), (33.3, (.40, -3.25, 1.10), "o"), (C15, (.42, -3.05, 1.14), "l")), (.42, 0, 1.42), 58, roll=2.2 * math.sin(t * 6), ruka=.003, t=t)

    def tata(t):
        z_ = SED - .012 + v
        d = zved(stoj(JS, x, .02, 0), z_ - .0)
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = (x + sg * .36, -.08, z_ + 1.80 + .05 * math.sin(t * 20 + sg)), (sg * .3, -.05, 1), (0, -1, 0)
        d["hip"] = (d["hip"][0], d["hip"][1], d["hip"][2] - .09 * mk)
        d.update(pest=(8, 40), hlava=(0, -10), bend=-4 + 10 * mk)
        d.update(tvar(t, "J", 1., OboNahoru=1., Mrk=.7 * mk))
        d["Udiv"] = max(d["Udiv"], .45)
        return d
    hraj(JS, tata, t)
    LOS.matrix_world = T(*(JS.dlan(".R") + V((.0, -.03, .09)))) @ R4(5, 0, 14 * math.sin(t * 12)) @ zv(.92)
    hraj(MS, lambda t: stuj(MS, 1.02, -.55, -24, 0, hlava=(-12, -4), L=(1.02 - .10, -.80, 1.13), R=(1.02 + .06, -.78, 1.07), Ld=(-.95, -.1, .1), Rd=(.9, -.25, .05), Lp=(0, 1, 0), Rp=(0, 1, 0), Lpole=(.8, -.2, -.6), Rpole=(-.8, -.2, -.6), pest=(20, 20), Usmev=-.15, OboDolu=.35, OboNahoru=0, Mrk=mrk(t, 33.5)), t)
    g_ = (u / .52 + .5) % 1
    kocour(lambda t: cici((-.42, .06, SED - .005 + .16 * 4 * g_ * (1 - g_)), 10, t, usi=30, Zornice=.9, Udiv=.5, Usmev=.6), t)
    q = j0[:110]
    fz = (q[:, 0] + u * (.30 + .12 * q[:, 1])) % 1
    BANK.set(np.stack([.35 + (q[:, 2] - .5) * 2.4 + .10 * np.sin(fz * 11 + 9 * q[:, 3]), -1.0 + (q[:, 4] - .5) * 1.7, 3.1 - 3.0 * fz], 1), np.full(110, .050), t)
    ukaz(dej_jiskry(jiskry(t, 32.98, (x, .40, 2.0), 90, 2.0, .9, .012)))
    zlata((x, -.9, 2.2), 22)
    na_tvar((.2, -2.6, 1.6), (.4, -.1, 1.6), 14)


# ============================================================================ 15) to je účet za tu hostinu
def S15(t):
    x, xm, y = .10, .66, -.62
    roz = float(k(t, (34.30, .12), (34.78, 1., "o")))          # papír se rozbalí
    ot = float(k(t, (34.12, 180.), (34.36, 0.)))               # a otočí lícem ke kameře
    sm = w(t, 34.95, 99, .5)
    scena((JS, MS, A), [CELKEM], bez=("gauc", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=85, KLIC2=140)
    kamera(k(t, (C15, (.36, -2.72, 1.42)), (35.78, (.36, -2.42, 1.40), "l"), (35.98, (.34, -3.42, 1.12), "o"), (C16, (.34, -3.36, 1.12), "l")), k(t, (C15, (.38, y, 1.32)), (35.78, (.37, y, 1.34), "l"), (35.98, (.34, y, 1.10), "o")), 46, ruka=.001, t=t)

    def mama(t):
        d = stuj(MS, xm, y, -20, 0, hlava=(float(k(t, (C15, -26.), (34.9, -30.), (35.3, 14.), (36.0, 14.))), 0), bend=2)
        d["R"], d["Rd"], d["Rp"] = (xm - .20, y - .30, 1.40), (-.55, -.5, .55), (-.2, .8, -.5)
        d["pest"] = (24, 44)
        d["L"], d["Ld"] = (xm + .16, y - .10, .98), (-.8, -.3, -.2)
        d.update(tvar(t, "M", .55, OboNahoru=.55, Mrk=mrk(t, 34.6, 35.85)))
        return d

    def tata(t):
        d = stuj(JS, x, y, 6, 0, hlava=(float(k(t, (C15, 10.), (34.5, 26.), (35.4, 26.), (35.75, 0.))), float(k(t, (C15, -8.), (34.6, 6.), (35.7, 4.)))))
        for s, sg in (("L", 1), ("R", -1)):                    # zamrzlé vítězné ruce pomalu klesají
            kl = sm * (.85 if s == "L" else 1.)
            d[s], d[s + "d"] = smer((x + sg * .34, y - .10, 1.86), (x + sg * .27, y - .12, .98), kl), smer((sg * .3, -.05, 1), (sg * .2, -.4, -.8), kl)
        d["pest"] = (10, 10)
        d["ramena"] = -10 * sm
        d.update(Usmev=.95 - 1.6 * sm, Udiv=.45 * (1 - sm), OboNahoru=1. - .5 * sm, OboDolu=0, Mrk=mrk(t, 34.9, 35.35, 35.55, 36.06))
        return d
    hraj(MS, mama, t), hraj(JS, tata, t)
    h = MS.dlan(".R") + V((-.02, -.03, .05))
    CELKEM.matrix_world = T(h.x - .02, h.y - .03, h.z) @ R4(ot - 2, -2, 0) @ zv(.86, 1, .86 * roz) @ T(0, 0, -.32)
    kocour(lambda t: cici((.37, -1.10, KOB), 6, t, krk=(float(k(t, (C15, -20.), (36.08, -20.), (36.20, 0.))), float(k(t, (C15, -30.), (36.08, -30.), (36.20, -6.))), 0), Privrene=.55 * w(t, 36.22, 99, .08), Zornice=.5, Usmev=-.2), t)
    u = t - 34.05                                              # poslední bankovka se snese na hlavu
    b = float(k(t, (34.4, 0.), (35.95, 1., "l")))
    p = V((x + .16 * math.sin(b * 9) * (1 - b), y - .02, 2.55 - (2.55 - 1.985) * b))
    BANK.set(np.array([p]), np.array([.060]), 0 if b >= 1 else t * .8, np.array([1. if b >= 1 else 0.]))
    ukaz([BANK])
    na_tvar((.2, -2.3, 1.7), (.35, y, 1.4), 11)


# ============================================================================ 16–17) číslo šest: u nás pohádky
def S16(t):
    scena((), (), cislo=6)
    okoli(t, cis=zaber_cisla(t, 6, C16, C17, (-.25, -.10, 2.35), (-.10, .30, 2.24)))
    svetla(KLIC=60, KLIC2=50)
    ukaz(dej_jiskry(jiskry(t, C16 + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))


XTV, YTV = -.80, 1.55


def S17(t):
    """Televize přes hlavy: zámek, princezna, za oknem sněží."""
    TELKA.matrix_world, TV_OBR.matrix_world = T(XTV, YTV, .42), T(XTV, YTV + .003, .82)
    STOL_TV.matrix_world, CUKR.matrix_world = T(XTV, YTV + .02, 0), T(XTV - .02, .10, .02)
    scena((K, A), [TELKA, TV_OBR, STOL_TV], bez=("gauc", "O_koberec", "C_cesko", "C_cislo"))
    okoli(t)
    svetla(KLIC=20, KLIC2=14, VYPLN=14, STROM=30, STROP=14)
    kamera(k(t, (C17, (XTV + .10, -2.00, 1.02)), (C17B, (XTV + .06, -1.72, 1.0), "l")), (XTV + .02, YTV, .80), 42, t=t)
    x, y = XTV - .18, -.35
    hraj(K, lambda t: klek(x, y, 180, 0, hlava=(4 * math.sin(t * 2), -4), bend=2), t)
    kocour(lambda t: cici((XTV + .24, -.42, 0), 176, t, krk=(10 * math.sin(t * 1.6), -8, 0)), t)
    bod_svetlo((XTV, YTV - .35, .95), 9 + 2.5 * math.sin(t * 7) + 1.5 * math.sin(t * 17), "#B9A8FF")
    na_tvar((XTV + .4, -.2, 1.9), (XTV - .05, -.4, .7), 5, "#FFC890")


STOL_TV = dilek("R_stolek_tv", lambda g: (g.box((0, 0, .40), (1.10, .36, .035), DRE), [g.cyl((sg * .48, sy * .13, 0), (sg * .48, sy * .13, .39), .018, .022, DRE2, 7) for sg in (-1, 1) for sy in (-1, 1)]), .004, .006)
DEKA_S = deka("R_deka_s", -1.12, .02, hrby([(-.74, -.20, .22, .55, .17), (-.60, -.22, .20, .52, .16), (-.28, -.10, .20, .42, .13)], .50), y1=.16)


def S17B(t):
    dive = float(k(t, (39.90, 0.), (C18, 1., "i")))            # kamera vletí do Kubmodovy bubliny s pláží
    kb = V((-.20, .06, 1.62))
    scena((K, J, A), [DEKA_S, CUKR], bez=("O_polstar",))
    okoli(t)
    blk = 1 + .25 * math.sin(t * 7) + .15 * math.sin(t * 17)
    svetla(KLIC=46, KLIC2=24, VYPLN=16, STROM=26, STROP=18)
    c0, c1 = V((-.52, -2.62, 1.18)), V((kb.x + .0, kb.y - .55, kb.z))
    kamera(k(t, (C17B, tuple(c0)), (39.90, (-.50, -2.42, 1.20), "l"), (C18, tuple(c1), "i")), k(t, (C17B, (-.50, 0, 1.00)), (39.90, (-.48, 0, 1.06), "l"), (C18, tuple(kb), "i")), 46, t=t)

    def tata(t):
        x = -.72
        return dict(sedi(J, x, t, y=.10), pitch=-22, bend=16, hlava=(10 + 3 * math.sin(t), 8), tilt=9, L=(x + .10, -.14, .70), R=(x - .16, -.14, .70), Usmev=.45, OboNahoru=.2, Mrk=.42 + .5 * puls(t, 39.6, .15, .3, .2))

    def syn(t):
        x = -.27
        return sed_k(x, t, .06, pitch=-14, hlava=(-6, 0), tilt=-9, Usmev=.75, OboNahoru=.5, Mrk=.30 + .6 * mrk(t, 39.4), L=(x + .10, -.14, .66), R=(x - .10, -.14, .66))
    hraj(J, tata, t), hraj(K, syn, t)
    CUKR.matrix_world = T(-.47, -.26, .655) @ R4(20)
    kocour(lambda t: dict(kde=(-.98, -.10, .60), yaw=28, akce=("Sed", 60), scale=.9, krk=(-6, 0, 0), Privrene=1., Usmev=.8), t)
    m = pop(t, C17B + .12)
    ob = [(SLUNEC, .165 * pop(t, 39.18), (.06, -.17), 0, 0), (LEHA[0], .27 * pop(t, 39.30), (-.07, -.17), 12, 34)]
    ukaz(bublina(kb, t, m, ob, 1.0, nit=((-.03, -.40), (-.05, -.50)), tecky=w(t, 38.98, 39.2, .05, .06)))
    bod_svetlo((-.55, -1.55, .85), 9 * blk, "#B9A8FF")
    na_tvar((-.5, -2.2, 1.6), (-.5, 0, 1.0), 7, "#FFC890")


# ============================================================================ 18) oni na pláži, s grilem a v čepici
def S18(t):
    XG, YG_ = 1.60, 5.55
    zz = pz(6.2)
    GRIL.matrix_world = T(XG, YG_, pz(YG_))
    LEHA[0].matrix_world, SLUNEC.matrix_world = T(2.42, 6.35, pz(6.35)) @ R4(-14), T(2.95, 7.0, pz(7.0))
    SNEHAK.matrix_world = T(.86, 6.25, pz(6.25)) @ R4(14)
    CEP_SN.matrix_world = SNEHAK.matrix_world @ T(0, 0, .86) @ zv(1.25) @ T(0, -.012, -1.695)
    scena((JS, MS, A), [GRIL, LEHA[0], SLUNEC, SNEHAK, CEP_SN, CEP_S, KLESTE], bez=("gauc", "E_palma0", "E_palma1", "O_palma", "O_kvetinac", "B_sunky", "C_"))
    okoli(t)
    svetla(SLUN=0, KLIC=0, KLIC2=0, STROP=0, CARA=0)
    kamera(k(t, (C18, (1.62, 3.05, .75)), (41.70, (1.66, 2.75, .78), "l"), (42.35, (1.72, 3.05, .92)), (C19, (1.72, 3.20, .96), "l")), k(t, (C18, (1.72, 6.0, .62)), (41.70, (1.72, 6.0, .60), "l"), (42.35, (1.66, 6.0, .84)), (C19, (1.64, 6.0, .88), "l")), k(t, (41.70, 54.), (42.35, 46.)), ruka=.002, t=t)
    x, y = 1.62, 6.16
    z_ = pz(y)

    def tata(t):
        ci = w(t, 42.40, 99, .20)                              # „a v čepici“ – sáhne si na čepici
        a = math.sin(t * 5)
        d = stuj(JS, x, y, 4, z_, bend=6 - 6 * ci, hlava=(4 * a * (1 - ci), 12 - 16 * ci))
        d["R"], d["Rd"], d["Rp"] = (x - .20 + .04 * a, y - .42, z_ + 1.02 + .03 * abs(a)), (.25, -.75, -.45), (.8, 0, -.4)
        d["L"], d["Ld"], d["Lp"] = smer((x + .27, y - .12, z_ + .98), (x + .24, y - .13, z_ + 1.80), ci), smer((-.6, -.4, -.3), (-.6, .0, .7), ci), (-.8, .1, .3)
        d["pest"] = (30, 52)
        d.update(Usmev=.95, OboNahoru=.5 + .4 * ci, Udiv=.15 + .2 * ci, Mrk=mrk(t, 41.4, 42.95))
        return d
    hraj(JS, tata, t)
    drz(KLESTE, JS, "R", (.05, -.62, -.72), posun=(0, -.02, -.02))
    xm, ym = 2.40, 6.42
    zm = pz(6.35)
    d = dict(hip=(xm, ym + .0, zm + .40), yaw=-14, pitch=-34, bend=14, hlava=(-10 + 6 * math.sin(t * 1.4), 16), L=(xm + .30, ym - .12, zm + .50), R=(xm - .22, ym - .16, zm + .92), Ld=(.1, -.9, -.2), Rd=(-.2, -.1, .95), Lp=(0, 0, -1), Rp=(0, -1, 0), pest=(20, 10), fL=(xm - .02, ym - .84, zm + .40, -10, 40), fR=(xm - .22, ym - .80, zm + .40, -18, 40), kolena=(0, -.4, 1),
             Usmev=.9, OboNahoru=.6, Mrk=mrk(t, 41.9))
    d["R"] = (xm - .24 + .05 * math.sin(t * 8), ym - .16, zm + .96)      # mává
    hraj(MS, lambda t: d, t)
    kocour(lambda t: cici((1.12, 5.30, pz(5.30)), -30, t, krk=(-8, -12, 0), Zornice=.9, Usmev=.5), t)
    for i, o in enumerate(PARY[:3]):                           # kouř z grilu
        f = (t * .5 + i / 3) % 1
        zavoj(o, (XG + .12 * math.sin(f * 5 + i) + .10 * f, YG_ + .02, pz(YG_) + .85 + .75 * f), .16 + .24 * f, .30 * math.sin(math.pi * f), t * .3 + i)
    ukaz([o[0] for o in PARY[:3]])
    q = j0[:24]
    f = (t * .9 + q[:, 0]) % 1
    ukaz(dej_jiskry((np.stack([XG + (q[:, 1] - .5) * .4, YG_ + (q[:, 2] - .5) * .3, pz(YG_) + .80 + .7 * f], 1), .006 * (1 - f))))
    bod_svetlo((XG, YG_ - .10, pz(YG_) + 1.02), 16 + 3 * math.sin(t * 15), "#FF8A3C")
    zlata((2.2, 7.6, 1.5), 120)
    na_tvar((1.5, 3.2, 2.2), (1.8, 6.1, .7), 400, "#FFC48A")


# ============================================================================ 19) a já přesně uprostřed
SNEH_K = dilek("R_sneh_kopa", lambda g: [lump(g, c, r_, mat("w2_snih", "#F4F8FF", .8, em=.12), 20 + i, 2, .16) for i, (c, r_) in enumerate((((-.052, -.01, -.005), (.054, .115, .064)), ((-.112, -.03, -.070), (.080, .120, .064)), ((-.170, -.05, -.138), (.060, .100, .052))))], .004)
HRNEK = dilek("R_hrnek", lambda g: (rot(g, [(0, 0), (.042, 0), (.050, .09), (.043, .09), (.040, .075), (0, .075)], [CERV, CERV, BIL, KUZE2, KUZE2], 12), g.cyl((.048, 0, .070), (.075, 0, .058), .008, .008, CERV, 6), g.cyl((.075, 0, .060), (.072, 0, .028), .008, .008, CERV, 6), g.cyl((.074, 0, .030), (.046, 0, .020), .008, .008, CERV, 6)), .003)
KOKOS = dilek("R_kokos", lambda g: (rot(g, [(0, 0), (.045, .010), (.066, .055), (.060, .095), (.050, .095), (.046, .080), (0, .080)], [DRE2, DRE2, DRE2, BIL, BIL, BIL], 12), g.cyl((.018, 0, .07), (.050, -.01, .20), .005, .005, CERV, 6), g.cyl((-.02, .01, .07), (-.045, .01, .17), .0025, .0025, DRE, 5), [g.poly([(-.045, .01, .185), (-.045 + .055 * math.cos(a), .01 + .055 * math.sin(a), .155), (-.045 + .055 * math.cos(a + .79), .01 + .055 * math.sin(a + .79), .155)], (ZLUT, RUZM)[i % 2]) for i, a in enumerate(np.arange(8) * .7854)]), .0025) if (RUZM := mat("w2_ruzova", "#FF5FA8", .7)) else None


def S19(t):
    sn = t >= 45.62
    pad = float(k(t, (45.36, 1.1), (45.62, 0., "i")))
    otr = w(t, 45.70, 99, .15)
    scena((PJ, PS), [HRNEK, KOKOS, DEKA_19] + ([SNEH_K] if t > 45.36 else []), bez=("C_kruh",))
    sc.cycles.transparent_max_bounces = 26
    okoli(t)
    svetla(KLIC=130, KLIC2=130)
    kamera(k(t, (C19, (0, -2.95, 1.12)), (45.3, (0, -2.22, 1.22), "l"), (C20, (0, -2.06, 1.24), "l")), k(t, (C19, (0, 0, .98)), (45.3, (0, 0, 1.08), "l"), (C20, (0, 0, 1.10), "l")), 47, ruka=.0008, t=t)

    def poza(t, pul):
        d = sedi(PJ, 0, t, y=.13, bend=2, pitch=-4, hlava=(0, -2))
        tr = .004 * math.sin(t * 75) * otr if pul == "J" else 0
        d["hip"] = (d["hip"][0] + tr * .4, *d["hip"][1:])
        d.update(L=(.27, -.10, 1.02), R=(-.27, -.10, 1.02), Ld=(-.35, -.75, .45), Rd=(.35, -.75, .45), Lp=(-.9, 0, .2), Rp=(.9, 0, .2), pest=(46, 46), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5))
        d.update(tvar(t, "J", .55, OboNahoru=.5, Mrk=mrk(t, 43.9)))
        if pul == "J":
            d.update(Usmev=.55 - 1.0 * otr, Mrk=max(d["Mrk"], .55 * otr, .9 * puls(t, 45.60, .05, .15, .2)), OboNahoru=.5 + .4 * otr)
        else:
            d.update(Usmev=.55 + .4 * otr)
        return d
    hraj(PJ, lambda t: poza(t, "J"), t), hraj(PS, lambda t: poza(t, "S"), t)
    HRNEK.matrix_world = T(*(PJ.dlan(".R") + V((.03, -.01, -.035)))) @ R4(180)
    KOKOS.matrix_world = T(*(PS.dlan(".L") + V((-.02, -.01, -.045)))) @ zv(1.05)
    zavoj(PARY[0], tuple(PJ.dlan(".R") + V((.03, -.03, .13))), .09, .5, t * .4)
    ukaz([PARY[0][0]])
    if t > 45.36:
        h = PJ.bod("head", (0, .0, 2.03))
        SNEH_K.matrix_world = T(0, h.y, h.z - .02 + pad) @ zv(1.0)
        ukaz(dej_jiskry(jiskry(t, 45.62, (-.12, -.1, h.z), 50, .9, .6, .012)))
    zl = puls(t, 46.15, .08, .06, .22)                         # cinknou brýle na slunci
    if zl > .02:
        b = PS.bod("head", (.055, -.19, 1.72))
        HVEZDICKA.matrix_world = T(*b) @ R4(0, 0, 60 * (t - 46.15)) @ zv(.62 * zl)
        ukaz([HVEZDICKA])
    na_tvar((0, -2.4, 1.6), (0, 0, 1.15), 10)


HVEZDICKA = dilek("R_blysk", lambda g: hvezda(g, .14, .014, .006, mat("w2_blysk", "#FFFFFF", em=4.), None, 4), 0)
DEKA_19 = deka("R_deka_19", -1.10, -.012, hrby([(-.12, -.18, .20, .52, .16), (-.70, -.10, .34, .42, .10)], .50), y1=.10)


# ============================================================================ 20) kocour projede čáru na misce
def S20(t):
    x = float(k(t, (C20, -1.15), (C21, 1.18, "l"))) + .05 * math.sin(t * 5)
    y = -1.95
    pres = x > 0
    scena((A,), miska((x, y, KOB), 90, x + 2), bez=("C_kruh", "C_cislo"))
    okoli(t)
    svetla(KLIC=120, KLIC2=130)
    kamera((x * .82, -4.35, .52), (x * .94, y, .46), 44, roll=k(t, (C20, 3.), (C21, -3., "l")), ruka=.003, t=t * 2)
    kocour(lambda t: cici((x, y, KOB + .108), 62, t, krk=(-46, -4, 0), usi=26, Zornice=.9, Usmev=.9, Udiv=.2, mavni=(12, t * 9)), t)
    T0 = C20 + (C21 - C20) * 1.15 / 2.33
    if pres:                                                   # za čárou má místo čepice korunu
        KOR_A.matrix_world = na_kocce("head")
        ukaz([KOR_A])
        SANTA.hide_render = True
    ukaz([fazole((x - .315, y - .05, KOB + .165 + .02 * abs(math.sin(t * 11))), t, 1.0, 10)] + dej_jiskry(jiskry(t, T0, (0, y - .1, .55), 70, 1.5, .8, .010)))
    zlata((0, y - .4, .7), 18 * puls(t, T0 - .03, .05, .04, .3))
    na_tvar((x, -3.9, 1.2), (x, y, .4), 9)


# ============================================================================ 21) a příště: poleno, které kaká dárky
def S21(t):
    x, y = -.30, -1.15
    scena((K,), (), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=110, KLIC2=60, STROM=24)
    kamera(k(t, (C21, (x + .10, -3.50, 1.22)), (C22, (x + .10, -3.26, 1.24), "l")), (x + .07, y, 1.32), 47, ruka=.0015, t=t)

    def syn(t):
        b, n = prostor(x, y, 6)
        d = kluk(x, y, 6, KOB, bend=9, hlava=(-4 + 4 * math.sin(t * 1.5), -8), tilt=6)
        d["L"], d["Ld"], d["Lp"] = b(.120, -.235, .865), n(-.12, -.05, 1), n(-.75, .65, 0)      # ruka u pusy: tajemství
        d["pest"] = (6, 24)
        d.update(tvar(t, "K", .35, OboNahoru=.9, Mrk=mrk(t, 49.7, 51.0)))
        return d
    hraj(K, syn, t)
    kb = V((x + .10, y + .12, 1.84))
    tl = puls(t, 51.22, .25, .22, .10)
    vyl = float(k(t, (51.66, 0.), (51.98, 1., "o")))
    m = 1.02 * pop(t, 49.85)
    ukaz(bublina(kb, t, pop(t, C21 + .10), [], 1.12, nit=((-.06, -.42), (-.09, -.53)), tecky=w(t, 49.2, 49.8, .06, .08)))
    d_ = kam.location - kb
    B = T(*kb) @ Rz(math.degrees(math.atan2(d_.x, -d_.y))).to_4x4()
    if m > .01:
        ukaz(poleno(B @ T(-.06, -.13, -.20) @ R4(34, 6) @ zv(.50 * m), (.12 + .5 * tl, .12 + .5 * tl), (0, 0), 2 if tl > .3 else 0, 1., tl))
        if vyl > .01:
            p = V((.07, -.05, -.06)).lerp(V((.21, -.16, -.10)), vyl) + V((0, 0, .12 * 4 * vyl * (1 - vyl)))
            DAREK[1].matrix_world = B @ T(*p) @ R4(20, 0, 200 * (1 - vyl)) @ zv(.72 * min(1, vyl * 2))
            ukaz([DAREK[1]])
    na_tvar((x - .2, -2.7, 1.5), (x, y, 1.05), 9)


# ============================================================================ 22) které CO?!
def S22(t):
    scena((PJ, PS), (), bez=("C_kruh",))
    sc.cycles.transparent_max_bounces = 26
    okoli(t)
    svetla(KLIC=130, KLIC2=130)
    z = w(t, 53.04, 99, .10)
    kamera(k(t, (C22, (0, -1.62, 1.30)), (53.0, (0, -1.52, 1.31), "l"), (53.16, (0, -1.02, 1.33), "o"), (C23, (0, -.96, 1.33), "l")), (0, .05, 1.335), 45, roll=-4 * z, ruka=.010 * puls(t, 53.04, .05, .3, .3), t=t * 10)

    def poza(t):
        d = sedi(PJ, 0, t, y=.13, bend=8, pitch=0, hlava=(0, -4 * z))
        d.update(tvar(t, "J", -.6, OboNahoru=.7 + .3 * z, Mrk=mrk(t, 52.8, 54.05)))
        d["Udiv"] = max(1.1 * usta(t, "J"), .55 * z)
        return d
    hraj(PJ, poza, t), hraj(PS, poza, t)
    na_tvar((0, -1.7, 1.7), (0, .05, 1.35), 7)


# ============================================================================ 23) Pan Kakánek a DÍL 3
def S23(t):
    X = T(-.42, -1.45, KOB) @ R4(20)
    ot = float(k(t, (54.75, .98), (54.95, .55), (55.10, .60), (55.30, .06, "o")))      # otevře oči
    tl = puls(t, 55.92, .36, .06, .08)
    vyl = t - 56.36
    d3 = blik(t, 55.42)
    N_DIL[3][0].matrix_world, N_DIL[3][1].default_value = T(-.36, -.95, 1.02) @ zv(1.15), .02 + 2.2 * d3
    rek = poleno(X, (max(ot, .55 * tl, mrk(t, 57.0)), max(ot, .55 * tl, mrk(t, 57.0))), (float(k(t, (55.3, 0.), (55.6, 0.), (57.1, 0.))), 0), 2 if tl > .25 else (1 if vyl > .10 else 0), 1. - .30 * puls(t, 56.34, .06, .12, .25), tl)
    scena((), rek + ([N_DIL[3][0]] if d3 > 0 else []), bez=("gauc", "C_kruh", "C_cesko", "N_hvezda"))
    okoli(t)
    svetla(KLIC=130, KLIC2=50, STROM=28)
    kamera(k(t, (C23, (-.05, -3.75, .74)), (55.3, (-.16, -3.28, .72), "l"), (C24, (-.20, -3.16, .72), "l")), k(t, (C23, (-.34, -1.3, .50)), (55.3, (-.34, -1.3, .66), "l"), (C24, (-.34, -1.3, .67), "l")), 42, roll=.8 * tl * math.sin(t * 50), ruka=.001, t=t)
    if vyl > 0:                                                # prrrt – dárek vyletí zpod deky a dopadne vedle
        b0, b1 = X @ V((0, .80, .30)), V((.16, -1.86, KOB))
        u = min(1, vyl / .62)
        p = oblouk(t, 56.36, 56.98, b0, b1) if u < 1 else b1 + V((0, 0, .06 * abs(math.sin((vyl - .62) * 12)) * math.exp(-7 * (vyl - .62))))
        DAREK[0].matrix_world = T(*p) @ R4(20, 0, 540 * (1 - u)) @ zv(1.25)
        ukaz([DAREK[0]] + dej_jiskry(jiskry(t, 56.38, tuple(b0), 50, 1.4, .7, .010)))
        q = j0[:40]
        PAPIRY.set(np.array(b0) + np.stack([(q[:, 1] - .3) * 1.6 * vyl, (q[:, 2] - .3) * 1.2 * vyl, (1.6 + 1.2 * q[:, 3]) * vyl - 3. * vyl ** 2], 1), .014 * (vyl < .9) + .001 * q[:, 4], t)
        ukaz([PAPIRY])
    zlata((-.36, -1.6, 1.15), 5 * d3)
    na_tvar((-.6, -3.0, 1.2), (-.4, -1.6, .35), 9)


# ============================================================================ 24) smyčka: ještě jeden kousek…
def S24(t):
    rek = stul2(t)
    scena((JS,), rek)
    okoli(t)
    svetla(KLIC=100, KLIC2=150)
    kamera(k(t, (C24, (XJS + .06, -1.66, 1.26)), (59.3, (XJS + .04, -1.50, 1.25), "l"), (59.97, (XJS + .02, -1.16, 1.22))), k(t, (59.3, (XJS + .01, -.25, 1.27)), (59.97, (XJS + .01, -.25, 1.245))), 46, t=t)
    c0 = kousne(0.)
    m0 = c0[1]
    dal = V((XJS + .02, -.52, 1.03))
    pr = float(k(t, (59.42, 0.), (59.94, 1., "s")))
    P_ = dal.lerp(m0, pr) + V((.03 * math.sin((t - 57.7) * 3.4) * (1 - pr), 0, .02 * math.sin((t - 57.7) * 5) * (1 - pr)))

    def tata(t):
        d = dict(c0[0])
        d["L"], d["R"] = tuple(P_ + V((.115, 0, -.05))), tuple(P_ + V((-.115, 0, -.05)))
        kr = w(t, 58.80, 59.40, .16, .16)                      # pokrčí rameny
        d["ramena"] = 12 * kr
        d["hlava"] = smer((float(k(t, (57.6, 0.), (58.0, -16.), (58.5, 14.), (58.78, 0.))), float(k(t, (57.6, 14.), (58.6, 14.), (58.8, -4.)))), c0[0]["hlava"], pr)
        d.update(Udiv=pr, Usmev=float(k(t, (58.7, -.1), (59.0, .55), (59.5, .4), (59.95, .2))), OboNahoru=.4 + .35 * kr, OboDolu=.7 * w(t, 57.7, 58.7, .1, .1), Soustredeni=.6 * w(t, 57.7, 58.7, .1, .1), Mrk=mrk(t, 58.72))
        return d
    hraj(JS, tata, t)
    ukaz([dilek_v(P_, 30 * math.sin((t - 57.7) * 2.6) * (1 - pr), -14, 4)])
    na_tvar((XJS - .35, -1.7, 1.55), (XJS, -.3, 1.25), 7)


ZABERY = [(0, C2, S1), (C2, C3, S2), (C3, C4, S3), (C4, C5, S4), (C5, C6, S5), (C6, C7, S6), (C7, C8, S7), (C8, C9, S8), (C9, C10, S9), (C10, C11, S10), (C11, C12, S11), (C12, C13, S12), (C13, C14, S13), (C14, C15, S14), (C15, C16, S15), (C16, C17, S16), (C17, C17B, S17), (C17B, C18, S17B), (C18, C19, S18), (C19, C20, S19), (C20, C21, S20), (C21, C22, S21), (C22, C23, S22), (C23, C24, S23), (C24, 60.0, S24)]

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    renderuj(zabery(ZABERY), int(a[1]), int(a[2]))
