"""
„Vánoce napůl“, díl 3 (YouTube Short 9:16, 60 s): Pan Kakánek proti Ježíškovi, smrk proti palmě, český betlém proti katalánskému a co máme stejné.

Spuštění:  blender -b --factory-startup -P kultura_dil3.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=2
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_dil2 import *          # noqa: E402,F403
from kultura_betlem import *          # noqa: E402,F403

ZAC = [.30, 4.10, 9.62, 10.60, 16.95, 25.55, 27.45, 29.05, 36.75, 44.20, 45.30, 48.40, 50.55, 53.85, 57.50]
priprav_dil(3, ZAC)
HH = (0, 1.50, 2.90, 3.95, 5.06, 6.10, 8.10, 9.55, 10.50, 11.90, 13.36, 14.50, 16.90, 18.74, 20.68, 22.62, 24.18, 25.52, 27.30, 29.00, 30.32, 33.0, 35.0, 36.6, 37.95, 40.76, 44.15, 45.26, 46.25, 48.34, 50.46, 53.75, 57.36, 58.70, 60.0)
SL = 1.12                                                      # zvětšení polena
LAVICKA = dilek("R_lavicka", lambda g: (g.box((0, .36, .375), (.52, .86, .05), CERV), g.box((0, -.074, .375), (.52, .012, .052), ZLAT), [g.cyl((sx_ * .215, y, 0), (sx_ * .195, y, .36), .022, .028, DRE2, 7) for sx_ in (-1, 1) for y in (0, .72)]), .004, .006)
KAKAO = Roj("R_kakao", 70, mat("w3_kakao", "#6B3A1E", .35), False)
novy(KAKAO.o)
JEHL = Listky("R_jehlicky", 80, ("#2A7A55", "#34906A", "#EEF4FF"), .30)
NAPISY = {jm: neon(f"N_{jm.lower()}", tahy(jm), v, c, tl) for jm, v, c, tl in (("PAN", .25, ZLT, .014), ("KAKÁNEK", .25, RUZ, .014), ("VESELÉ", .125, MODR, .0085), ("VÁNOCE", .125, MODR, .0085), ("FELIZ", .125, ORAN, .0085), ("NAVIDAD", .125, ORAN, .0085))}
novy(*(o_ for o_, _ in NAPISY.values()))
ZARP = zare("R_zar_podium", "#FFD27A", 0., .6)
novy(ZARP[0])
TMAV = mat("w3_vicko_tma", "#1C110A", .95)
VICK = []                                                      # víčka polena před objektivem (pohled jeho očima)
for sg_ in (1, -1):
    ob_ = [(x, sg_ * .100 * (1 - (x / .19) ** 2), 0) for x in np.linspace(-.17, .17, 19)]
    VICK.append(novy(Obj(f"R_vicko_k{sg_}").poly((ob_ + [(.17, sg_ * .5, 0), (-.17, sg_ * .5, 0)])[::sg_], TMAV).done()))
    VICK[-1].visible_shadow = VICK[-1].visible_diffuse = VICK[-1].visible_glossy = False
JB = np.empty(len(JS.body.data.vertices) * 3)
JS.body.data.vertices.foreach_get("co", JB)
sund_bryle(JS, ((0, -.040, -.146), 2))
JD = np.empty_like(JB)
JS.body.data.vertices.foreach_get("co", JD)


def bryle_js(u):
    """Sluneční brýle španělského Jara: 0 ve vlasech, 1 na očích."""
    JS.body.data.vertices.foreach_set("co", JB * (1 - u) + JD * u)
    JS.body.data.update()


bryle_js(0)


def vicka(zav):
    """Přivře víčka před kamerou (volat po kamera())."""
    M_ = T(*kam.location) @ kam.rotation_euler.to_matrix().to_4x4()
    for o, sg in zip(VICK, (1, -1)):
        o.matrix_world = M_ @ T(0, -sg * (.135 if sg > 0 else .070) * zav, -.30)
    return VICK


def pan(X, lav=True, **kw):
    """Pan Kakánek na červené lavičce (nebo na zemi)."""
    LAVICKA.matrix_world = X
    return ([LAVICKA] if lav else []) + poleno(X @ T(0, 0, .40 if lav else 0) @ zv(SL), **kw)


def pb(X, *p, lav=True):
    """Bod na polenu → svět."""
    return X @ T(0, 0, .40 if lav else 0) @ zv(SL) @ V(p)


def cislo(t, n, i, z0, z1):
    """Neonové číslo rozdílu (záběr i)."""
    a, b = HH[i:i + 2]
    scena((), (), cislo=n)
    okoli(t, cis=zaber_cisla(t, n, a, b, z0, z1))
    svetla(KLIC=60, KLIC2=50)
    ukaz(dej_jiskry(jiskry(t, a + .08, (0, YG - .4, 2.18), 40, .9, .6, .010)))


def tluce(t, casy, up=.22, dn=.30):
    """Zdvih klacku: 1 nahoře, 0 při úderu v časech casy."""
    v = 0.
    for c in casy:
        v = max(v, float(k(t, (c - up - .12, 0.), (c - .12, 1., "o"), (c, 0., "i"))))
    return v


# ============================================================================ 1–3) mami… to poleno se na mě kouká
XP, YP = .30, -1.35


def P1(t):
    bok = float(k(t, (.62, 0.), (1.24, 1., "s")))              # zorničky pomalu dojedou na kluka
    scena((K,), pan(T(XP, YP, KOB), vicko=(.10, .10), oci=(-36 * bok, 10 * bok)), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=95, KLIC2=140)
    kamera(k(t, (0, (XP, -2.80, .93)), (.12, (XP, -2.81, .93), "l"), (.90, (.06, -3.68, 1.03)), (HH[1], (.06, -3.58, 1.02), "l")), k(t, (0, (XP, -1.35, .855)), (.12, (XP, -1.35, .855)), (.90, (.06, -1.35, .94)), (HH[1], (.06, -1.35, .94), "l")), 40, ruka=.001, t=t)

    def syn(t):
        v = float(k(t, (.06, 0.), (.60, 1., "o")))
        x, y = -.44 + .24 * v, -1.46
        b, n = prostor(x, y, 34)
        d = stuj(K, x, y, 34, KOB, bend=4 + 11 * v, hlava=(18 + 22 * w(t, .98, 1.3, .16, .2), -2), L=b(.17, -.20, .60), R=b(-.15, -.22, .60), Ld=n(-.3, -.8, .3), Rd=n(.3, -.8, .3), pest=(30, 30))
        d.update(tvar(t, "K", -.35, OboNahoru=1., PohledL=.35, Mrk=mrk(t, .84)))
        return d
    hraj(K, syn, t)
    na_tvar((XP - .35, -2.9, 1.35), (XP - .10, -1.35, .90), 7)


def P2(t):
    kl = ((HH[1], -.12), (1.74, -.12), (2.02, .14), (2.36, .14), (2.66, -.11))
    xk, xc = float(k(t, *kl)), float(k(t, *((a + .10, b) for a, b in kl)))
    scena((K,), (), bez=("C_kruh", "gauc"))
    okoli(t)
    svetla(KLIC=100, KLIC2=100)
    kamera((xc, -2.86, .99), (xc, -1.7, 1.02), 44, roll=-2 * (xk - xc) / .1, ruka=.001, t=t)
    hraj(K, lambda t: stuj(K, xk, -1.62, 0, KOB, bend=11, tilt=-40 * xk, hlava=(-60 * xk, -6), **tvar(t, "K", -.45, OboNahoru=1., Mrk=mrk(t, 2.52))), t)
    ukaz(vicka(max(0, float(k(t, (HH[1], .9), (1.62, 0., "o"))), puls(t, 2.16, .07, .03, .09))))
    na_tvar((xk - .3, -2.7, 1.35), (xk, -1.7, 1.0), 6)


def P3(t):
    mr = w(t, 3.24, 3.62, .07, .08)                            # mrkne, když se Kubmod nedívá
    X = T(.36, -1.10, KOB)
    scena((K,), pan(X, vicko=(.10, .10 + .88 * mr), oci=(-4, 0)), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=100, KLIC2=140)
    kamera(k(t, (HH[2], (.09, -3.84, 1.06)), (HH[3], (.10, -3.62, 1.05), "l")), (.10, -1.4, .93), 45, ruka=.001, t=t)
    x, y = -.21, -1.66

    def syn(t):
        b, n = prostor(x, y, -4)
        d = stuj(K, x, y, -4, KOB, bend=-2, hlava=(-4, -12), tilt=5)
        d["L"], d["Ld"], d["Lp"] = b(.235, -.10, .68 + KOB), n(.86, .30, .42), n(-.4, .3, .8)
        d["pest"], d["prst"] = (58, 24), ("L", 1)
        d.update(tvar(t, "K", -.5, OboNahoru=1., Mrk=mrk(t, 3.7)))
        return d
    hraj(K, syn, t)
    if .02 < mr:
        HVEZDICKA.matrix_world = T(*pb(X, .098, -.055, ZP + .085)) @ R4(0, 0, 90 * (t - 3.2)) @ zv(.65 * mr)
        ukaz([HVEZDICKA])
    na_tvar((-.2, -3.0, 1.45), (.08, -1.4, .95), 10)


# ============================================================================ 4–7) nakrm ho, přikryj ho a buš do něj klackem
def P4(t):
    X, T0, T1 = T(.20, -1.30, KOB), 4.46, 4.74
    cil = pb(X, 0, -.02, ZP - .090)
    zv_ = .42 * abs(math.sin((t - T1) * 11)) * (t > T1)
    scena((MS,), pan(X, vicko=(.10 + .5 * w(t, T1 + .02, 99, .1),) * 2, oci=(float(k(t, (3.9, 26.), (T0, 30.), (T1, 0.))), float(k(t, (T0 - .2, 4.), (4.58, 26.), (T1, -14.)))), pusa=1 if 4.14 < t < T1 + .02 else 0, tlak=zv_), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=80, KLIC2=160)
    kamera(k(t, (HH[3], (.50, -3.30, 1.10)), (HH[4], (.46, -3.12, 1.08), "l")), (.49, -1.3, 1.0), 45, ruka=.001, t=t)
    x, y, a = .80, -1.02, -44
    b, n = prostor(x, y, a)

    def mama(t):
        d = stuj(MS, x, y, a, KOB, bend=30, hlava=(0, -4))
        ho = float(k(t, (T0 - .20, 0.), (T0 - .08, -.3), (T0 + .02, 1., "o"), (4.75, .55)))
        d["R"], d["Rd"], d["Rp"] = (.53 - .07 * ho, -1.40 - .02 * ho, .90 + .14 * ho), (-.75, -.45, .45), (.2, .1, 1)
        d["L"], d["Ld"] = b(.20, -.30, .72), n(-.2, -.6, -.7)
        d["pest"] = (26, 34)
        d.update(tvar(t, "M", .85, OboNahoru=.6, Mrk=mrk(t, 4.95)))
        return d
    hraj(MS, mama, min(t, T0))
    p0 = MS.dlan(".R") + V((0, 0, .045))                       # odtud mandarinka vyletí
    hraj(MS, mama, t)
    if t < T1:
        MANDAR.matrix_world = T(*(oblouk(t, T0, T1, p0, cil) if t >= T0 else p0)) @ R4(0, 400 * max(0, t - T0)) @ zv(1.15)
        ukaz([MANDAR])
    na_tvar((.2, -2.9, 1.6), (.5, -1.3, 1.0), 11)


def okraj(X, dk, x=-.18, y=.22):
    """Bod na levém předním rohu přehozu, dk = jak moc už leží."""
    return X @ T(0, 0, .40) @ zv(SL) @ T(0, .80, .02) @ R4(0, -62 * (1 - dk)) @ T(0, -.80, 0) @ V((x, y, ZP + .10))


def P5(t):
    X = T(-.17, -1.32, KOB) @ R4(-52)                          # natočené bokem, ať je vidět přikrývka
    dk = float(k(t, (5.06, .55), (5.18, .60), (5.48, 1., "i")))
    pl = puls(t, 5.70, .08, 0, .08) + puls(t, 5.92, .08, 0, .08)      # poplácá ho jako miminko
    scena((MS,), pan(X, vicko=(float(k(t, (5.3, .12), (5.6, .60))),) * 2, oci=(34, 10), deka_=dk, tlak=.25 * pl), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=85, KLIC2=160)
    kamera(k(t, (HH[4], (.13, -3.62, 1.40)), (HH[5], (.13, -3.38, 1.34), "l")), (.12, -1.05, 1.07), 45, ruka=.001, t=t)
    x, y, a = .20, -.50, 24

    def mama(t):
        d = stuj(MS, x, y, a, KOB, bend=36, pitch=6, hlava=(-14, -8), tilt=8)
        d["R"], d["L"] = tuple(okraj(X, dk, -.13, .23) + V((0, .02, .03 + .07 * pl))), tuple(okraj(X, dk, -.15, .60) + V((.02, .02, .03)))
        d["Rd"], d["Ld"], d["Rp"], d["Lp"] = (-.3, -.9, -.3), (.3, -.9, -.3), (0, 0, -1), (0, 0, -1)
        d["pest"] = (24, 30 - 22 * w(t, 5.55, 99, .1))
        d.update(tvar(t, "M", .95, OboNahoru=.55, Mrk=max(mrk(t, 5.4), .5 * w(t, 5.6, 99, .2))))
        return d
    hraj(MS, mama, t)
    na_tvar((-.2, -3.0, 1.8), (.10, -.9, 1.25), 14)


def P6(t):
    X, UD = T(.04, -1.34, KOB) @ R4(-30), (7.28, 7.66)
    pr = float(k(t, (6.14, 0.), (6.80, 1.)))                   # klacek jde z ruky do ruky nad hlavou polena
    zd = tluce(t, UD) if t < 7.7 else .0
    tl = max(puls(t, u + .01, .02, .04, .20) for u in UD)
    scena((MS, K), pan(X, vicko=(max(.0, .85 * tl),) * 2, oci=(float(k(t, (6.1, -14.), (6.85, 40.))), 24 * (1 - tl)), pusa=2 if t > 7.27 else 0, tlak=.9 * tl) + [KLACEK[0]], bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=100, KLIC2=150)
    tr = sum(puls(t, u, .02, .02, .22) for u in UD)
    kamera(k(t, (HH[5], (.40, -4.10, 1.26)), (HH[6], (.42, -3.78, 1.22), "l")), (.41, -1.1, 1.05), 46, roll=2.5 * tr * math.sin(t * 40), ruka=.001 + .012 * tr, t=t * 6)
    xk, yk, ak = .80, -.84, -60
    dp, dn, dd = V((-.97, -.02, .10)), V((.10, -.04, .99)), V((-.95, .10, -.22))      # směr klacku: podání, nápřah, úder
    p1, p2, p3 = V((.64, -1.0, 1.08)), V((.97, -1.0, 1.17)), V((.67, -.95, 1.08))
    zv_ = float(k(t, (6.84, 0.), (7.14, 1., "o")))

    def syn(t):
        d = stuj(K, xk, yk, ak, KOB, bend=4 - 8 * zd + 8 * tl, hlava=(10, -6))
        h = V(smer(p3, p2, zd)) if t > 7.14 else p1.lerp(p2, zv_)
        d["L"], d["Ld"], d["Lp"] = tuple(h), (-.55, .1, .6), (-.2, .3, -.8)
        d["pest"] = (60, 24)
        d["R"], d["Rd"] = (xk - .22, yk - .06, .90 + .12 * zd), (-.5, -.3, .8)
        d.update(tvar(t, "K", float(k(t, (6.2, -.2), (6.85, 0.), (7.05, .95))), OboNahoru=1. - .5 * w(t, 6.8, 99, .3), Udiv=.35 * w(t, 6.25, 6.95), Mrk=max(mrk(t, 6.6), .8 * tl)))
        return d
    hraj(K, syn, t)
    if t < 6.84:
        A0, s_ = V((.46, -.98, 1.27)).lerp(p1, pr), dp
    else:
        A0, s_ = K.dlan(".L"), (V(smer(dd, dn, zd)) if t > 7.14 else V(smer(dp, dn, zv_)))
    KLACEK[0].matrix_world = T(*A0) @ s_.to_track_quat("Z", "Y").to_matrix().to_4x4()
    x, y, a = -.10, -.66, 26

    def mama(t):
        d = stuj(MS, x, y, a, KOB, bend=8, hlava=(10, 12))
        b, n = prostor(x, y, a)
        u = w(t, 6.86, 99, .25)
        h = A0 + s_ * .42 if t < 6.86 else V((.23, -1.0, 1.12))
        d["L"], d["Ld"], d["Lp"] = smer(h + V((-.05, .02, .02)), b(.05, -.28, 1.22), u), smer((.8, -.2, .1), n(-.12, -.3, .95), u), smer((0, 0, -1), n(-1, 0, 0), u)
        d["R"], d["Rd"], d["Rp"] = smer(b(-.20, -.18, .95), b(-.05, -.28, 1.22), u), smer(n(.3, -.8, -.2), n(.12, -.3, .95), u), n(1, 0, 0)
        d["pest"] = (50 - 38 * u, 12)
        d.update(tvar(t, "M", .95, OboNahoru=.55, Mrk=mrk(t, 6.4, 7.32)))
        return d
    hraj(MS, mama, t)
    ukaz(dej_jiskry(*(jiskry(t, u + .01, (.24, -.92, 1.03), 24, 1.1, .4, .010, i0=30 * i) for i, u in enumerate(UD))))
    na_tvar((.35, -3.3, 1.7), (.45, -.9, 1.1), 15)


def P7(t):
    X, T0, T1 = T(.04, -1.34, KOB) @ R4(-30), 8.70, 9.24
    tl = float(k(t, (8.10, .1), (8.62, 1.), (T0, 1.), (T0 + .08, 0., "o")))
    ven = t - T0
    b0 = pb(X, 0, .80, .30)
    x, y, a = .84, -1.16, -16
    b, n = prostor(x, y, a)
    b1 = V(b(0, -.31, .60 + KOB))
    scena((K,), pan(X @ T(.004 * math.sin(t * 90) * tl, 0, 0), vicko=(.55 * tl if ven < 0 else .10,) * 2, oci=(20, 0), pusa=2 if ven < 0 else 1 if ven < .5 else 0, deka_=1 - .30 * puls(t, T0, .04, .10, .25), tlak=tl) + [DAREK[0]], bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=95, KLIC2=150)
    kamera(k(t, (HH[6], (.36, -3.90, 1.12)), (HH[7], (.42, -3.60, 1.10), "l")), (.42, -1.2, .96), 45, ruka=.001 + .006 * tl, t=t * 5)
    if ven >= 0:
        u = min(1, ven / (T1 - T0))
        p = oblouk(t, T0, T1, b0, b1) if u < 1 else b1 - V((0, 0, .05 * math.exp(-8 * (t - T1)) * math.sin((t - T1) * 22)))
        DAREK[0].matrix_world = T(*p) @ R4(a, 0, 360 * (1 - u)) @ zv(1.1 * min(1, .3 + 3 * u))
        q = j0[:60]
        PAPIRY.set(np.array(b0) + np.stack([(q[:, 1] - .35) * 1.7 * ven, (q[:, 2] - .55) * 1.3 * ven, (1.6 + 1.4 * q[:, 3]) * ven - 3. * ven ** 2], 1), .014 * (ven < .85) + .001 * q[:, 4], t)
        ukaz([PAPIRY])
    else:
        DAREK[0].matrix_world = T(0, 0, -9)
    ukaz(dej_jiskry(jiskry(t, T0 + .02, tuple(b0), 50, 1.4, .7, .010)))

    def syn(t):
        ch = w(t, T1, 99, .08)
        d = stuj(K, x, y, a, KOB, bend=3 + 5 * ch, hlava=(float(k(t, (8.1, -34.), (T0, -36.), (9.0, -14.), (T1, 0.))), float(k(t, (T0, 0.), (8.98, -24.), (T1, 8.)))))
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = b(sg * .150, -.29, .585 + KOB + .20 * (1 - ch)), n(-sg * .25, -.8, .45 * (1 - ch)), n(-sg * .6, 0, .8)
        d["pest"] = (22, 22)
        d.update(Usmev=.5 + .45 * w(t, 8.8, 99), OboNahoru=1., Udiv=.45 * w(t, 8.72, 99, .1), Mrk=mrk(t, 8.4))
        return d
    hraj(K, syn, t)
    na_tvar((.1, -3.1, 1.5), (.5, -1.2, .95), 12)


# ============================================================================ 8) prosím?!
def P8(t):
    T0 = 9.66
    sy = w(t, T0, 99, .05)
    x = -.60
    scena((J,), [HRNEK], bez=("C_kruh", "O_polstar"))
    okoli(t)
    svetla(KLIC=130, STROM=26)

    def tata(t):
        d = sedi(J, x, t, y=.13, bend=7 + 5 * sy, hlava=(0, -3))
        d["R"], d["Rd"], d["Rp"] = smer((x - .075, -.245, 1.19), (x - .20, -.34, 1.08), sy), (.45, -.45, .5), (.8, .1, .1)
        d["L"], d["Ld"], d["Lp"] = smer((x + .15, -.17, .67), (x + .27, -.30, 1.22), sy), smer((-.25, -.9, -.25), (.3, -.5, .8), sy), smer((0, 0, -1), (0, -1, .2), sy)
        d["pest"] = (20 - 12 * sy, 50)
        d.update(tvar(t, "J", -.25, OboNahoru=.35 + .65 * sy, Mrk=.75 * (1 - sy) if t < T0 + .05 else mrk(t, 10.3)))
        d["Udiv"] = max(d["Udiv"], .8 * puls(t, T0, .04, .25, .2))
        return d
    hraj(J, tata, t)
    p = usta_bod(J)
    kamera(k(t, (HH[7], (x + .02, -1.86, 1.34)), (T0, (x + .02, -1.82, 1.34), "l"), (T0 + .12, (x + .01, -1.26, 1.33), "o"), (HH[8], (x + .01, -1.20, 1.33), "l")), (x, p.y + .1, p.z + .07), 46, roll=5 * w(t, T0, 99, .08), ruka=.012 * puls(t, T0 + .04, .05, .3, .3), t=t * 10)
    HRNEK.matrix_world = T(*(J.dlan(".R") + V((.03, -.012, -.035)))) @ R4(180, 26 * (1 - sy))
    u = t - T0
    if u > 0:                                                  # sprška kakaa letí do objektivu
        q = j0[:70]
        f = np.maximum(0, u - .10 * q[:, 0])
        P_ = np.array(p) + np.stack([(q[:, 1] - .5) * 1.1 * f, -(.9 + 1.3 * q[:, 2]) * f, (q[:, 3] - .25) * 1.0 * f - 2.6 * f * f], 1)
        KAKAO.set(P_, (.005 + .008 * q[:, 4]) * (f > 0))
        ukaz([KAKAO])
    na_tvar((x - .4, -1.7, 1.7), (x, -.1, 1.33), 8)


# ============================================================================ 9–12) číslo sedm: u nás Ježíšek, v Katalánsku Pan Kakánek
def P9(t):
    cislo(t, 7, 8, (.22, -.10, 1.98), (.10, .30, 2.10))


def P10(t):
    x, y, AY = -.32, -.92, -1.62
    ax = float(k(t, (HH[9], -1.12), (HH[10], .42, "l")))
    scena((K, A), miska((ax, AY, KOB), 90, ax + 2) + [DAREK[4]], bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=115, KLIC2=70, STROM=24)
    kamera(k(t, (HH[9], (-.27, -4.20, 1.16)), (HH[10], (-.25, -3.96, 1.17), "l")), (-.27, -1.0, 1.05), 48, ruka=.0015, t=t)

    def syn(t):
        b, n = prostor(x, y, 6)
        d = stuj(K, x, y, 6, KOB, bend=1, hlava=(float(k(t, (12.0, 10.), (12.5, 14.), (12.9, -12.))), float(k(t, (12.0, -20.), (12.6, -20.), (12.95, 10.)))), tilt=8)
        d["R"], d["Rd"], d["Rp"] = b(-.055, -.20, .865 + KOB), n(.35, -.1, .9), n(.7, .6, 0)
        d["L"], d["Ld"], d["Lp"] = b(-.02, -.19, .66 + KOB), n(-.95, -.2, .1), n(0, .3, -1)
        d["pest"] = (30, 46)
        d.update(Usmev=.15, OboNahoru=.9, Mrk=mrk(t, 12.3, 13.0), Udiv=.12)
        return d
    hraj(K, syn, t)
    kocour(lambda t: cici((ax, AY, KOB + .108), 58, t, krk=(-40, 0, 0), usi=12, Zornice=.8, Usmev=.8, mavni=(10, t * 8)), t)
    SANTA.hide_render = True
    DAREK[4].matrix_world = T(ax, AY - .01, KOB + .108 + .462) @ R4(58, 3 * math.sin(t * 9), 4 * math.sin(t * 7)) @ zv(.85)
    kb = V((x + .06, y + .12, 1.80))
    ukaz(bublina(kb, t, pop(t, HH[9] + .03), [(OTAZ, 1.35 * pop(t, 12.02), (.17, -.13), 0, 8 * math.sin(t * 5)), (DAREK[2], 1.35 * pop(t, 12.66), (-.11, -.15), 16, 18 * math.sin(t * 2))], 1.05, nit=((-.04, -.42), (-.07, -.53)), tecky=0))
    S_OTAZ.default_value = .55
    na_tvar((x - .2, -3.1, 1.5), (x, y, 1.05), 10)


XPO, YPO = .90, -.85


def P11(t):
    X = T(-XPO, YPO, KOB)
    PODIUM.matrix_world = X
    r1 = w(t, 13.42, 99, .25)
    scena((K, A), [PODIUM, SVAT, HV_B], bez=("gauc", "C_kruh", "C_cislo"))
    okoli(t)
    svetla(KLIC=70, KLIC2=30, STROM=30, MESTO=90)
    sv = float(k(t, (14.36, 0.), (14.50, 1., "i")))            # švih kamery přes čáru doprava
    kamera(k(t, (HH[10], (-XPO + .02, -4.12, 1.02)), (14.36, (-XPO, -3.92, 1.04), "l"), (14.50, (-.25, -4.0, 1.04), "i")), k(t, (HH[10], (-XPO, YPO, 1.0)), (14.36, (-XPO, YPO, 1.0)), (14.50, (.10, YPO, 1.0), "i")), 47, roll=4 * sv, t=t)
    # nikdo tam nestojí: jen svatozář, hvězda a vířící zlaté světlo
    zz = 1.44 + .03 * math.sin(t * 3)
    SVAT.matrix_world = T(-XPO, YPO, zz) @ R4(20 * math.sin(t * 1.3), 26, 6) @ zv(3.0)
    HV_B.matrix_world = T(-XPO, YPO + .05, zz + .30) @ R4(16 * math.sin(t * 2)) @ zv(2.4)
    n, q = 200, j0[:200]
    f = (q[:, 0] + (t - 13.3) * (.55 + .25 * q[:, 1])) % 1
    a = 6.283 * (f * 1.8 + q[:, 2])
    r_ = .17 + .13 * np.sin(f * 3.14) + .05 * q[:, 3]
    ukaz(dej_jiskry((np.stack([-XPO + r_ * np.cos(a), YPO + r_ * np.sin(a), .36 + 1.05 * f], 1), .011 * r1 * np.sin(f * 3.14) * (.4 + q[:, 4]))))
    zavoj(ZARP, (-XPO, YPO + .1, .98), (.42, 1, .85), .55 * r1, t * .3)
    ukaz([ZARP[0]])
    x, y = -1.44, -.20

    def syn(t):
        kr = w(t, 14.02, 99, .16)                              # pokrčí rameny do kamery
        b, n_ = prostor(x, y, 34)
        d = stuj(K, x, y, 34, 0, hlava=(float(k(t, (13.3, 8.), (13.95, 10.), (14.12, -30.))), -8 + 4 * kr), bend=2)
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = smer(b(sg * .215, -.05, .53), b(sg * .27, -.18, .74), kr), smer((0, 0, -1), n_(sg * .7, -.5, .25), kr), smer(n_(-sg, 0, 0), n_(0, -.2, 1), kr)
        d["pest"], d["ramena"] = (20 - 12 * kr, 20 - 12 * kr), 14 * kr
        d.update(Usmev=.25 - .3 * kr, OboNahoru=1., Udiv=.25 * (1 - kr), Mrk=mrk(t, 13.9))
        return d
    hraj(K, syn, t)
    kocour(lambda t: cici((-.44, -1.78, KOB), 148, t, krk=(12 * math.sin(t * 3), -26, 0)), t)
    zlata((-XPO, YPO - .5, 1.4), 16 * r1)
    na_tvar((-1.0, -2.6, 1.6), (-1.42, -.2, 1.05), 12)


def P12(t):
    X = T(XPO, YPO, KOB)
    PODIUM.matrix_world = X
    g = blik(t, 15.40)
    L_ = T(XPO, YPO - .29, KOB + .30) @ zv(SL)
    br = float(k(t, (15.96, 1.), (16.20, 0., "i")))            # sluneční brýle spadnou shora na nos
    kyv = 5 * math.sin((t - 15.4) * 7.5) * g
    L_ = L_ @ R4(kyv, 0, kyv * .4)
    rek = [PODIUM] + poleno(L_, vicko=(.10 if g > .5 else .98,) * 2, oci=(0, 20 * w(t, 15.75, 16.18, .1, .05)), pusa=0)
    if t > 15.94:
        BREJLE_P.matrix_world = L_ @ T(0, -.050, .373 + 1.25 * br)
        rek.append(BREJLE_P)
    for jm, x, z_, t0 in (("PAN", XPO, 2.12, 15.42), ("KAKÁNEK", XPO, 1.79, 15.72)):
        o, s_ = NAPISY[jm]
        o.matrix_world, s_.default_value = T(x, YPO + .62, z_), .03 + 2.1 * blik(t, t0)
        rek.append(o)
    PAPR.matrix_world = T(XPO, YPO + .80, 1.02) @ Ry(t * 26).to_4x4() @ zv(2.5 * w(t, 15.42, 99, .18) + .001)
    scena((K,), rek + ([PAPR] if t > 15.42 else []), bez=("gauc", "C_kruh", "C_cislo", "C_spanelsko", "C_es", "O_palma", "O_kvetinac"))
    okoli(t)
    d_ = .12 + .88 * g
    svetla(KLIC=60 * d_, KLIC2=170 * d_, VYPLN=26 * d_, STROP=34 * d_, SLUN=92 * (.35 + .65 * g), CARA=9, STROM=17 * d_, MESTO=62 * d_)
    kamera(k(t, (HH[11], (.05, -4.05, 1.0)), (14.66, (XPO, -4.10, .98), "o"), (15.40, (XPO, -3.95, .96), "l"), (15.62, (XPO, -3.70, .98)), (HH[12], (XPO, -3.45, 1.02), "l")), k(t, (HH[11], (.30, YPO, 1.0)), (14.66, (XPO, YPO, 1.02), "o"), (HH[12], (XPO, YPO, 1.06), "l")), 47, roll=k(t, (HH[11], 4.), (14.7, 0.)), t=t)
    x, y = .44, -1.98                                          # fanoušek zezadu
    sk = .07 * abs(math.sin((t - 15.4) * 8)) * g

    def syn(t):
        b, n = prostor(x, y, 170)
        d = stuj(K, x, y, 170, KOB + sk)
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = smer(b(sg * .215, -.05, .53 + KOB), b(sg * .26, -.06, 1.12 + KOB + sk), g), smer((0, 0, -1), n(sg * .3, -.1, 1), g), n(0, -1, 0)
        d["pest"] = (12, 12)
        return d
    hraj(K, syn, t)
    u = t - 15.44
    if u > 0:
        q = j0[:90]
        f = np.maximum(0, u - .5 * q[:, 0])
        PAPIRY.set(np.stack([XPO + (q[:, 1] - .5) * 1.7, YPO - .3 + (q[:, 2] - .5) * 1.3, 2.75 - 1.0 * f - .12 * np.sin(f * 5 + 9 * q[:, 3])], 1), .016 + .012 * q[:, 4], t)
        ukaz([PAPIRY])
    gl = puls(t, 16.34, .10, .06, .25)
    if gl > .02:
        HVEZDICKA.matrix_world = L_ @ T(.10, -.085, .405) @ R4(0, 0, 70 * (t - 16.3)) @ zv(.9 * gl)
        ukaz([HVEZDICKA])
    ukaz(dej_jiskry(jiskry(t, 15.42, (XPO, YPO + .3, 1.2), 90, 2.0, .9, .012), jiskry(t, 16.20, tuple(L_ @ V((0, -.1, .38))), 24, .7, .5, .008, i0=100)))
    zlata((XPO, YPO - 1.2, 1.9), 26 * g)
    na_tvar((XPO - .5, -3.4, 1.5), (XPO, YPO, .75), 12 * g + .8)


# ============================================================================ 13–18) kakej, milé polínko
def zpivej(t, i=0):
    """Pusa vedlejších kluků podle hlasu Kubmoda."""
    return min(1., usta(t, "K") * (.9 + .1 * math.sin(t * 9 + i)))


def P13(t):
    X, TK = T(.36, -1.42, KOB), .40
    f = (t - 16.95) / TK
    hop = abs(math.sin(math.pi * f))
    scena((K, K2, K3), pan(X @ T(0, 0, .03 * hop) @ R4(3 * math.sin(math.pi * f)), lav=False, vicko=(.10, .10), oci=(-26 * math.sin(math.pi * f), 14)) + KLACEK, bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=105, KLIC2=160)
    a = float(k(t, (HH[12], -9.), (HH[13], 9., "l")))
    kamera((.36 + 3.55 * math.sin(rad(a)), -1.1 - 3.55 * math.cos(rad(a)), 1.32), (.36, -1.02, .76), 46, t=t)
    for i, (q, x, y, yw, hd, dr) in enumerate(((K, -.15, -1.24, 54, (.035, -1.10, .87), (.62, .42, -.62)), (K2, .85, -1.24, -54, (.67, -1.06, .87), (-.62, .40, -.62)), (K3, .38, -.40, 0, (.27, -.64, .90), (.25, -.62, -.70)))):
        # klacky ťukají do zad na střídačku
        v = tluce(t, [16.95 + TK * n for n in range(i % 2, 6, 2)], .20)
        b, n = prostor(x, y, yw)

        def poza(t):
            z_ = KOB + .05 * hop
            d = stuj(q, x, y, yw, z_, side=5 * math.sin(math.pi * f), hlava=((-26, 26, 0)[i], 4), bend=4)
            if q is not K:
                d = zved(stoj(q, x, y, yw, hip=(x, y, .540), L=b(.215, -.05, .53), R=b(-.215, -.05, .53), fL=(*b(.085, -.012, .069), yw + 10, 0), fR=(*b(-.085, .012, .069), yw - 10, 0)), z_)
                d.update(side=5 * math.sin(math.pi * f), hlava=((-26, 26, 0)[i], 4), bend=4)
            d["R"], d["Rd"], d["Rp"] = smer(V(hd) + V((0, 0, KOB)), V(hd) + V((-.05 if i == 0 else .05, .02, .24)), v), smer(dr, (.1, 0, .9), .5 + .5 * v), (0, .3, -1)
            d["L"], d["Ld"], d["Lp"] = b(.26, -.14, .80 + KOB + .08 * hop), n(.3, -.2, .9), n(-.2, -1, 0)
            d["pest"] = (14, 60)
            d.update(Usmev=.85, OboNahoru=.9, Udiv=.75 * zpivej(t, i), Mrk=mrk(t, 17.5 + .2 * i))
            return d
        hraj(q, poza, t)
        drz(KLACEK[i], q, "R", smer(dr, ((.35, -.35, 0)[i], .05, .95), v))
    na_tvar((.1, -3.4, 1.6), (.36, -1.1, .95), 15)


def P14(t):
    x, y = -.02, -1.42
    scena((K,), (), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=110, KLIC2=110)
    kamera(k(t, (HH[13], (x + .09, -3.62, 1.22)), (HH[14], (x + .09, -3.38, 1.26), "l")), (x + .06, y, 1.33), 47, ruka=.001, t=t)

    def syn(t):
        b, n = prostor(x, y, 3)
        m = w(t, 19.80, 20.60, .14, .2)                        # „malinko“ ukáže prsty
        d = stuj(K, x, y, 3, KOB, bend=5, hlava=(4 * math.sin(t * 2), -14), tilt=9 * math.sin((t - 18.7) * 2.2))
        d["L"], d["R"] = b(.035, -.24, .73 + KOB), smer(b(-.035, -.24, .73 + KOB), b(-.17, -.25, .93 + KOB), m)
        d["Ld"], d["Rd"], d["Lp"], d["Rp"] = n(-.3, -.6, .6), smer(n(.3, -.6, .6), n(.35, -.35, .85), m), n(-1, 0, .1), smer(n(1, 0, .1), n(.9, -.4, 0), m)
        d["pest"] = (56 - 30 * m, 56 - 12 * m)
        d.update(tvar(t, "K", .7, OboNahoru=1., Mrk=max(mrk(t, 19.05, 19.2), .45 * m)))
        return d
    hraj(K, syn, t)
    kb = V((x + .11, y + .12, 1.86))
    ob = [(NUGAT[0], 1.75 * pop(t, 19.32), (-.10, .04), 10, 16 + 5 * math.sin(t * 3)), (NUGAT[1], 1.75 * pop(t, 19.50), (.06, -.11), 10, -10 + 5 * math.sin(t * 2.6)), (MANDAR, 1.3 * pop(t, 19.70), (.20, .10), 0, 0)]
    ukaz(bublina(kb, t, pop(t, HH[13] + .06), ob, 1.12, nit=((-.07, -.42), (-.10, -.53)), tecky=w(t, 18.9, 19.26, .06, .08)))
    na_tvar((x - .2, -2.8, 1.5), (x, y, 1.05), 9)


def P15(t):
    scena((K, K2, K3), KLACEK, bez=("C_kruh", "gauc"))
    okoli(t)
    svetla(KLIC=30, KLIC2=40, VYPLN=11, STROP=10, SLUN=50, STROM=8)
    kamera(k(t, (HH[14], (.36, -2.92, .42)), (HH[15], (.36, -2.62, .44), "l")), k(t, (HH[14], (.36, -1.45, .90)), (HH[15], (.36, -1.45, .95), "l")), 56, roll=3 * math.sin((t - 20.7) * 1.6), t=t)
    ry = .5
    for i, (q, x, y, yw) in enumerate(((K, .36, -1.42, 0), (K2, .69, -1.12, -16), (K3, .03, -1.12, 16))):
        b, n = prostor(x, y, yw)
        v = abs(math.sin(math.pi * (t - 20.70 - .08 * i) / ry)) ** .7      # klacky plácají do dlaní

        def poza(t):
            d = zved(stoj(q, x, y, yw, hip=(x, y, .540), L=b(.215, -.05, .53), R=b(-.215, -.05, .53), fL=(*b(.085, -.012, .069), yw + 10, 0), fR=(*b(-.085, .012, .069), yw - 10, 0)), KOB)
            d.update(bend=17, hlava=(0, 16), tilt=(6 * math.sin(t * 2), -7, 7)[i])
            d["L"], d["Ld"], d["Lp"] = b(.11, -.27, .60), n(-.6, -.7, .1), n(0, 0, 1)
            d["R"], d["Rd"], d["Rp"] = b(-.17, -.24, .65 + .08 * v), n(.6, -.5, .3), n(.2, .2, -1)
            d["pest"] = (16, 60)
            d.update(Usmev=.40, OboNahoru=0, OboDolu=.75, Soustredeni=.35, Udiv=.75 * zpivej(t, i) if q is K else .55 * zpivej(t, i), Mrk=.12)
            return d
        hraj(q, poza, t)
        drz(KLACEK[i], q, "R", n(.92, -.12, -.06 + .42 * v))
    ukaz(vicka(max(.18 * w(t, 21.6, 99, .3), puls(t, 21.24, .06, .02, .08), puls(t, 21.42, .06, .02, .08), puls(t, 22.24, .06, .02, .08))))
    bod_svetlo((.36, -2.05, .35), 5.5, "#FF8E52")
    na_tvar((.36, -2.4, .26), (.36, -1.5, .95), 4.5, "#FF9A5A")


def P16(t):
    X = T(.36, -1.30, KOB) @ R4(-20)
    na = float(k(t, (HH[15], .0), (23.7, 1., "o"), (24.02, 1.06), (HH[16], .72, "i")))      # pomalý nápřah
    tres = .003 * math.sin(t * 95)
    scena((K, A), pan(X @ T(tres, 0, 0), vicko=(0., 0.), oci=(-22, 26), pusa=2) + [KLACEK[0]], bez=("C_kruh", "O_polstar"))
    okoli(t)
    svetla(KLIC=60, KLIC2=120, SLUN=100)
    kamera(k(t, (HH[15], (.12, -3.95, 1.10)), (HH[16], (.12, -3.42, 1.08), "l")), k(t, (HH[15], (.12, -1.2, 1.03)), (HH[16], (.12, -1.2, 1.05), "l")), k(t, (HH[15], 42.), (HH[16], 47.)), roll=k(t, (HH[15], 0.), (HH[16], -5., "l")), ruka=.001, t=t)
    x, y, a = -.10, -1.06, 58

    def syn(t):
        d = stuj(K, x, y, a, KOB, bend=2 - 12 * na, hlava=(-16, 4), side=0)
        d["R"], d["Rd"], d["Rp"] = smer((-.02, -1.24, .86), (-.31, -1.20, 1.17), na), (.2, -.2, .85), (.7, .3, 0)
        d["L"], d["Ld"], d["Lp"] = (x + .21, y - .02, .90), (.7, -.2, .5), (0, .3, -.9)
        d["pest"] = (18, 60)
        d.update(tvar(t, "K", .45, OboDolu=.8, OboNahoru=0, Soustredeni=.5, Mrk=.08))
        return d
    hraj(K, syn, t)
    drz(KLACEK[0], K, "R", smer((.6, -.1, .75), (-.13, -.04, .98), na))
    kocour(lambda t: cici((.13, .02, SED), 4, t, krk=(0, 34, 0), usi=48, Privrene=1., Usmev=-.3), t)      # tohle nechce vidět
    q = j0[:30]                                                # poleno se potí
    f = (q[:, 0] + (t - 22.6) * 1.4) % 1
    e = pb(X, 0, -.01, ZP + .16)
    CAKY.set(np.array(e) + np.stack([np.sign(q[:, 1] - .5) * (.10 + .26 * f), -.05 - .1 * f, .05 + .30 * f - .50 * f * f], 1), .009 * np.sin(3.14 * f) * (.5 + q[:, 2]))
    ukaz([CAKY])
    na_tvar((-.1, -3.2, 1.5), (.10, -1.2, 1.05), 11)


T_TED, FON = 24.27, 24.40
_q = np.random.default_rng(11).random((18, 8))


def leti(i, t):
    """Dárek i z fontány: balistická dráha s dopadem na koberec."""
    q, u = _q[i], t - FON - .045 * i
    if u < 0:
        return None
    a = 6.283 * q[0]
    v0, vz_ = V((math.cos(a) * (.35 + .75 * q[1]), math.sin(a) * (.25 + .5 * q[1]) - .45, 0)), 3.1 + 1.7 * q[2]
    td = (vz_ + math.sqrt(vz_ ** 2 + 2 * 8.2 * .72)) / 8.2      # čas dopadu
    f = min(u, td)
    p = v0 * f + V((0, 0, vz_ * f - 4.1 * f * f))
    if u > td:
        p.z += .07 * abs(math.sin((u - td) * 11)) * math.exp(-5 * (u - td))
    return p, 1 - f / td, q


def P17(t):
    X = T(.26, -1.30, KOB) @ R4(-24)
    b0 = pb(X, 0, .80, .32)
    zas = puls(t, T_TED, .02, .05, .22)
    ven = t - FON
    scena((K, K2, K3), pan(X @ zv(1 + .10 * zas, 1, 1 - .16 * zas), vicko=(.55 if ven < 0 else .08,) * 2, oci=(0, 10), pusa=2 if ven < 0 else 1, deka_=1 - .45 * w(t, FON, 25.1, .05, .3), tlak=max(zas, .5 * w(t, FON, 25.2, .04, .4) * abs(math.sin(t * 22)))) + KLACEK[:1], bez=("C_kruh", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=120, KLIC2=170, SLUN=110)
    kamera(k(t, (HH[16], (.20, -3.4, 1.10)), (24.36, (.20, -3.4, 1.10)), (24.70, (.22, -4.75, 1.22), "o"), (HH[17], (.22, -4.55, 1.26), "l")), k(t, (HH[16], (.16, -1.1, .98)), (24.36, (.16, -1.1, .98)), (24.70, (.22, -1.0, 1.16), "o")), 50, roll=3 * zas * math.sin(t * 50), ruka=.03 * puls(t, T_TED, .02, .10, .5), t=t * 9)
    ra = w(t, 24.52, 99, .16)
    for i, (q, x, y, yw) in enumerate(((K, -.20, -1.04, 58), (K2, .84, -1.42, -30), (K3, -.52, -.50, 24))):
        b, n = prostor(x, y, yw)
        ho = .06 * abs(math.sin((t - 24.5) * 9 + i)) * ra

        def poza(t):
            d = zved(stoj(q, x, y, yw, hip=(x, y, .540), L=b(.215, -.05, .53), R=b(-.215, -.05, .53), fL=(*b(.085, -.012, .069), yw + 10, 0), fR=(*b(-.085, .012, .069), yw - 10, 0)), KOB + ho)
            u0 = float(k(t, (HH[16], 1.), (T_TED, 0., "i"), (24.40, 0.)))
            for s, sg in (("L", 1), ("R", -1)):
                h0 = V(b(sg * .20, -.16, .80)) if i else V((x + .21, y - .02, .90)) if s == "L" else V((.02, -1.06, .97)).lerp(V((-.41, -1.18, 1.17)), u0)
                d[s], d[s + "d"], d[s + "p"] = smer(h0, b(sg * .25, -.05, 1.14 + ho), ra), smer((.4, 0, .6), n(sg * .3, -.1, .95), ra), n(0, -1, 0)
            d["pest"] = ((18 if i == 0 else 60) - (10 if i == 0 else 48) * ra, 60 - (0 if i == 0 else 48) * ra)
            d.update(bend=(8 - 12 * u0) * (i == 0) - 4 * ra, hlava=((-20, 20, -14)[i] * (1 - .6 * ra), -14 * ra), Usmev=.3 + .65 * ra, OboNahoru=ra, OboDolu=.7 * (1 - ra), Udiv=max(.75 * zpivej(t, i) * (1 - ra), .6 * ra), Mrk=.8 * zas * (i == 0))
            return d
        hraj(q, poza, t)
        if i == 0:
            drz(KLACEK[0], K, "R", smer(smer((.95, .22, .06), (-.13, -.04, .98), u0_(t)), (-.3, .1, .95), ra))
    rek = []
    for i, o in enumerate(DARKY + NUGAT):
        L_ = leti(i, t)
        if L_:
            p, zb, q = L_
            o.matrix_world = T(*(b0 + p)) @ R4(360 * q[3] + 300 * zb, 420 * zb * (q[4] - .3), 500 * zb * (q[5] - .3)) @ zv((1.05 + .5 * q[6]) * min(1, .35 + 4 * (t - FON - .045 * i)))
            rek.append(o)
    if t > T_TED - .01 and t < T_TED + .16:                    # komiksová hvězda úderu
        HVEZDICKA.matrix_world = T(.32, -1.12, 1.06) @ R4(0, 0, 20) @ zv(2.6 * (1 - (t - T_TED) / .22))
        rek.append(HVEZDICKA)
    if ven > 0:
        q = j0[:90]
        f = np.maximum(0, ven - .35 * q[:, 0])
        a = 6.283 * q[:, 1]
        P_ = np.array(b0) + np.stack([np.cos(a) * (.3 + .9 * q[:, 2]) * f, np.sin(a) * (.3 + .6 * q[:, 2]) * f - .3 * f, (2.6 + 2.2 * q[:, 3]) * f - 2.9 * f * f], 1)
        PAPIRY.set(P_, (.015 + .012 * q[:, 4]) * (f > 0), t)
        rek.append(PAPIRY)
    ukaz(rek + dej_jiskry(jiskry(t, T_TED, (.30, -1.0, 1.05), 40, 1.6, .5, .012), jiskry(t, FON + .02, tuple(b0), 120, 2.4, 1.0, .013, i0=60)))
    zlata(b0 + V((0, -.4, .7)), 24 * w(t, FON, 25.3, .05, .5))
    na_tvar((.0, -3.6, 1.7), (.2, -1.1, 1.05), 16)


def u0_(t):
    """Klacek při posledním úderu: 1 nápřah, 0 dopad."""
    return float(k(t, (HH[16], 1.), (T_TED, 0., "i")))


HROM = [(-.48, .05, 0, 20, 1.55), (-.36, -.36, 0, -14, 1.7), (-.04, -.50, 0, 8, 1.75), (.30, -.42, 0, -22, 1.6), (.50, -.08, 0, 12, 1.7), (.34, .30, 0, 40, 1.6), (-.32, .34, 0, -30, 1.5), (-.26, -.16, .27, 26, 1.45), (.02, -.28, .29, -10, 1.5), (.28, -.16, .27, 18, 1.45), (-.18, .12, .28, -34, 1.4), (.22, .14, .28, 8, 1.4), (-.17, -.10, .51, 14, 1.15), (.16, -.12, .51, -26, 1.2), (-.66, -.44, 0, 34, 1.2), (.66, -.46, 0, -18, 1.25)]


def P18(t):
    x, y = .28, -1.22
    XL = T(-.10, -.62, KOB) @ R4(14)
    uf = w(t, 25.6, 26.3, .2, .4)
    rek = pan(XL, vicko=(.55, .55), oci=(24, 0), pusa=1 if t < 26.2 else 0, tlak=.3 * uf)
    us = float(k(t, (HH[17], .10), (25.66, 0., "o")))          # hromada se ještě usadí
    for i, (o, (dx, dy, z_, rz, m)) in enumerate(zip(DARKY, HROM)):
        o.matrix_world = T(x + dx, y + dy, KOB + z_ + us * (.3 + z_)) @ R4(rz, 0, 3 * math.sin(i * 2)) @ zv(m)
        rek.append(o)
    scena((K, A), rek, bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=110, KLIC2=160)
    kamera(k(t, (HH[17], (.28, -3.95, 1.06)), (HH[18], (.27, -3.55, 1.04), "l")), (.26, -1.2, .86), 46, ruka=.001, t=t)

    def syn(t):
        b, n = prostor(x, y, 0)
        j = .05 * abs(math.sin((t - 25.5) * 7)) * w(t, 25.9, 26.9)
        d = stuj(K, x, y, 0, KOB + j, bend=-3, hlava=(5 * math.sin(t * 3), -12))
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = b(sg * .245, -.10, 1.11 + KOB + j + .03 * math.sin(t * 12 + sg)), n(sg * .3, -.15, .95), n(0, -1, 0)
        d["pest"] = (8, 8)
        d.update(tvar(t, "K", 1., OboNahoru=1., Mrk=mrk(t, 26.6)))
        return d
    hraj(K, syn, t)
    vy = float(k(t, (26.22, 0.), (26.44, 1.12, "o"), (26.56, 1.)))      # kocour vykoukne z hromady
    kocour(lambda t: cici((x + .29, y - .40, KOB - .40 + .42 * vy), -10, t, krk=(14 * math.sin(t * 2.4), -8, 0), usi=10, Zornice=.95, Usmev=.8), t)
    if vy < .05:
        for o in LIDE[A]:
            o.hide_render = True
    zavoj(PARY[0], tuple(pb(XL, .05, -.12 - .25 * (t - 25.6), ZP - .06)), .14 + .12 * (t - 25.5), .5 * uf, t * .4)
    ukaz([PARY[0][0]] if uf > .02 else [])
    q = j0[:60]
    f = t - 24.6 - .4 * q[:, 0]
    PAPIRY.set(np.stack([x + (q[:, 1] - .5) * 1.5, y - .2 + (q[:, 2] - .5) * 1.0, np.maximum(2.5 - 1.0 * f, -5)], 1), .015 + .010 * q[:, 4], t)
    ukaz([PAPIRY])
    na_tvar((.0, -3.1, 1.6), (.25, -1.2, 1.0), 12)


# ============================================================================ 19) my na to máme zvoneček
def P19(t):
    x, y, TD = -.55, -.92, 28.80
    po = w(t, TD, 99, .06)
    scena((J,), [ZVON, SRDCE_Z, DAREK[3]], bez=("C_kruh", "gauc"))
    okoli(t)
    svetla(KLIC=135, STROM=28, KLIC2=40)
    kamera(k(t, (HH[18], (x - .03, -3.12, 1.46)), (HH[19], (x - .03, -2.94, 1.45), "l")), (x - .04, y, 1.41), 43, ruka=.0008, t=t)
    zy = 26 * math.sin((t - 28.06) * 21) * w(t, 28.06, 28.74, .06, .3)

    def tata(t):
        d = stuj(J, x, y, 4, 0, bend=1, hlava=(float(k(t, (27.4, 0.), (28.0, 0.), (28.2, -14.), (28.7, -14.), (28.86, 16.), (28.98, 0.))), 2))
        d["R"], d["Rd"], d["Rp"] = (x - .22, y - .32, 1.32), (.25, -.55, .75), (.7, -.2, -.5)
        d["L"], d["Ld"], d["Lp"] = smer((x + .23, y - .10, .92), (x + .21, y - .34, 1.13 - .03 * puls(t, TD, .02, .04, .2)), w(t, 28.36, 99, .16)), smer((0, -.2, -1), (-.1, -.9, .2), w(t, 28.36, 99, .16)), smer((-1, 0, 0), (0, 0, 1), w(t, 28.36, 99, .16))
        d["pest"] = (12, 48)
        d.update(tvar(t, "J", -.12 + .5 * po, OboNahoru=.1 + .7 * po, OboDolu=.15 * (1 - po), Mrk=max(.36 * (1 - po), mrk(t, 27.7, 28.45))))
        return d
    hraj(J, tata, t)
    ru = J.dlan(".R") + V((.015, -.02, .01))
    Z_ = T(*ru) @ R4(0, 0, zy) @ T(0, 0, -.125) @ zv(.60)
    ZVON.matrix_world, SRDCE_Z.matrix_world = Z_, Z_ @ T(0, 0, .09) @ R4(0, 0, -.8 * zy) @ T(0, 0, -.09)
    dl = J.dlan(".L") + V((0, -.02, .015))
    u = min(1, max(0, (t - 28.44) / (TD - 28.44)))
    DAREK[3].matrix_world = T(dl.x, dl.y, dl.z + 1.4 * (1 - u * u) - 9 * (u == 0) + .03 * abs(math.sin((t - TD) * 14)) * math.exp(-8 * max(0, t - TD)) * po) @ R4(20 * (1 - u), 0, 0) @ zv(.95)
    ukaz(dej_jiskry(jiskry(t, 28.10, tuple(ru), 26, .6, .6, .007), jiskry(t, TD, tuple(dl + V((0, 0, .1))), 40, .9, .7, .009, i0=40)))
    na_tvar((x - .35, -2.4, 1.75), (x, y, 1.5), 9)


# ============================================================================ 20–24) číslo osm: smrk, stromek ze skříně a palma
def P20(t):
    cislo(t, 8, 19, (-.25, -.10, 2.35), (-.10, .30, 2.24))


def P21(t):
    s_ = float(k(t, (HH[20], 0.), (30.45, 0.), (30.78, .13), (31.10, .13), (31.42, .27), (31.72, .27), (32.02, .42), (32.40, .42), (32.72, .56), (HH[21], .60)))
    skub = sum(puls(t, u, .16, .04, .22) for u in (30.70, 31.34, 31.94, 32.64))
    F = V((.47, -1.86, .90)) + V((.80, -.60, 0)) * (s_ - .60) + V((0, 0, .03 * skub))      # pata kmene v Jarových rukách
    a = V((-.78, .55, -.27)).normalized()
    SMRK.matrix_world = T(*F) @ a.to_track_quat("Z", "Y").to_matrix().to_4x4() @ R4(24 + 3 * skub)
    scena((J, K, A), [SMRK, HV_B], bez=("gauc", "C_kruh", "O_stromek", "O_ozdoby"))
    okoli(t)
    svetla(KLIC=145, KLIC2=70, STROM=8, VYPLN=36)
    kamera(k(t, (HH[20], (.0, -5.18, 1.30)), (HH[21], (.06, -5.10, 1.26), "l")), k(t, (HH[20], (-.04, -1.3, .95)), (HH[21], (.06, -1.3, .96), "l")), 52, roll=1.2 * skub, ruka=.0015, t=t)
    x, y, jw = F.x + .17, F.y + .13, 30

    def tata(t):
        b, n = prostor(x, y, jw)
        d = stuj(J, x, y, jw, KOB, bend=22 + 8 * skub, pitch=4, twist=-16, hlava=(-16, -16 - 8 * skub), side=4)
        d["hip"] = (x, y, .86 + KOB - .03 * skub)
        d["R"], d["Rd"], d["Rp"] = tuple(F + a * .12 + V((0, 0, .065))), (-.5, -.5, -.3), (0, 0, -1)
        d["L"], d["Ld"], d["Lp"] = tuple(F - a * .02 + V((.03, -.05, .02))), (-.8, .1, -.1), (-.1, .4, -.8)
        d["pest"] = (52, 52)
        kr = .16 * math.sin(s_ * 21)
        d["fL"], d["fR"] = (*b(.12, -.22 - kr, .12 + KOB + .05 * max(0, math.sin(s_ * 42))), jw + 8, 0), (*b(-.12, .20 + kr, .12 + KOB), jw - 10, 0)
        d.update(Usmev=-.6 + .3 * (1 - min(1, skub)), OboNahoru=.3, OboDolu=.5 * min(1, skub), Soustredeni=.6 * min(1, skub), Udiv=.35 * min(1, skub), Mrk=.65 * min(1, skub))
        return d
    hraj(J, tata, t)
    P_ = F + a * 1.5
    xk, yk = P_.x - .16, P_.y + .25

    def syn(t):
        d = stuj(K, xk, yk, 52, KOB, bend=14 + 8 * skub, hlava=(-24, -8))
        for s, dx, dy in (("L", .13, .22), ("R", -.01, .02)):      # tlačí zezadu
            d[s], d[s + "d"], d[s + "p"] = (P_.x + dx - .02, P_.y + dy, .72), (.75, -.4, .4), (.5, -.4, -.7)
        d["pest"] = (16, 16)
        d.update(Usmev=.3, OboDolu=.4, Soustredeni=.4, Udiv=.3 * min(1, skub), Mrk=.6 * min(1, skub))
        return d
    hraj(K, syn, t)
    cp = F + a * .98 + V((0, -.02, .30 + .02 * skub))          # kocour se veze na stromku jako král
    kocour(lambda t: cici(tuple(cp), 10, t, krk=(10 * math.sin(t * 1.8), -8, 5 * skub), Privrene=.4, Usmev=.9, mavni=(12, t * 5)), t)
    HV_B.matrix_world = T(*(cp + V((-.01, -.03, .585)))) @ R4(10, 0, 8 * math.sin(t * 3)) @ zv(1.9)
    SANTA.hide_render = True
    q = j0[:80]                                                # jehličí a sníh se sypou
    f = (q[:, 0] + (t - 30.3) * .9) % 1
    P_ = np.array(F) + np.outer(.3 + 1.6 * q[:, 1], np.array(a)) + np.stack([(q[:, 2] - .5) * .7, (q[:, 3] - .5) * .5, .25 - .3 * f - 1.2 * f * f], 1)
    P_[:, 2] = np.maximum(P_[:, 2], KOB + .006)
    JEHL.set(P_, .020 * np.ones(80), t)
    ukaz([JEHL])
    na_tvar((.3, -4.2, 1.8), (.3, -1.7, 1.2), 26)


def P22(t):
    ot = float(k(t, (33.0, 0.), (33.06, 0.), (33.30, 1.08, "o"), (33.42, 1.)))
    vy = float(k(t, (33.40, 0.), (33.98, 1.)))                 # stromek vyjede ze skříně složený
    ro = float(k(t, (34.36, 0.), (34.54, 1.14, "o"), (34.68, .97), (34.80, 1.)))      # a sám se rozloží
    XS = T(.16, -.05, 0)
    XT = T(*V((.20, .20, .10)).lerp(V((.60, -1.18, KOB)), vy)) @ R4(40 * vy)
    scena((MS, A), [*skrin(XS, ot), *umely(XT, max(.0, ro))], bez=("gauc", "C_kruh"))
    okoli(t)
    svetla(KLIC=95, KLIC2=170, VYPLN=34)
    kamera(k(t, (HH[21], (.48, -4.75, 1.30)), (34.30, (.50, -4.55, 1.26), "l"), (34.50, (.50, -4.85, 1.24), "o"), (HH[22], (.50, -4.75, 1.24), "l")), (.50, -.6, 1.12), 50, ruka=.001 + .004 * puls(t, 34.36, .03, .1, .3), t=t * 5)
    x, y, a = 1.02, -1.02, -16

    def mama(t):
        b, n = prostor(x, y, a)
        ta = w(t, 34.42, 99, .16)                              # ta-dá
        dr = w(t, 33.60, 34.36, .20, .06)
        d = stuj(MS, x, y, a, KOB, bend=2, hlava=(float(k(t, (33.0, -30.), (33.9, -30.), (34.6, 6.))), 0))
        p = XT @ V((0, 0, 1.22))
        d["R"], d["Rd"], d["Rp"] = smer(smer(b(-.30, -.20, 1.05), p + V((.06, 0, 0)), dr), b(-.30, -.16, 1.60), ta), smer((-.8, -.1, .2), n(-.5, -.1, .85), ta), smer((0, .8, 0), n(0, -1, 0), ta)
        d["L"], d["Ld"], d["Lp"] = smer(b(.23, -.10, .92), b(.33, -.16, 1.55), ta), smer((0, -.2, -1), n(.5, -.1, .85), ta), smer(n(-1, 0, 0), n(0, -1, 0), ta)
        d["pest"] = (22 - 14 * ta, 22 + 30 * dr - 14 * ta)
        d.update(tvar(t, "M", .85, OboNahoru=.6, Mrk=mrk(t, 33.8, 34.5)))
        return d
    hraj(MS, mama, t)
    kocour(lambda t: cici((-.14, .14, .115), 8, t, krk=(24 * vy, -10, 0), usi=30 * w(t, 33.1, 33.6), Zornice=.95, Udiv=.7 * w(t, 33.1, 33.7), Usmev=0), t)
    u = t - 34.38
    if u > 0:                                                  # obláček prachu
        for i, o in enumerate(PARY[:2]):
            zavoj(o, (.60 + (.35 if i else -.35) * (1 - math.exp(-4 * u)), -1.3, .55 + .3 * u), .30 + .5 * u, .55 * math.exp(-4.5 * u), t * .3 + i)
        ukaz([o[0] for o in PARY[:2]])
    ukaz(dej_jiskry(jiskry(t, 34.42, (.60, -1.3, 1.2), 60, 1.6, .8, .010)))
    na_tvar((.8, -3.8, 1.9), (.95, -1.0, 1.5), 16)


def P23(t):
    bryle_js(0)
    ji = pop(t, 35.98)
    kx, ky, kz = 1.87, .70, 2.10
    HV_PAL.matrix_world = T(kx - .02, ky - .06, kz + .60) @ R4(18 * math.sin(t * 2)) @ zv(1.0)
    scena((JS, A), [HV_PAL, KOULE_PAL], bez=("gauc", "C_kruh"))
    okoli(t)
    svetla(KLIC=60, KLIC2=170, SLUN=120)
    u = float(k(t, (35.10, 0.), (36.02, 1.)))
    kamera(tuple(V((1.86, -1.95, .62)).lerp(V((1.50, -2.95, 1.42)), u)), tuple(V((1.93, .70, .42)).lerp(V((1.56, .40, 1.72)), u)), 50, ruka=.001, t=t)
    x, y, a = 1.10, -.10, 10

    def tata(t):
        b, n = prostor(x, y, a)
        p = w(t, 35.75, 99, .22)
        d = stuj(JS, x, y, a, 0, bend=-2, hlava=(float(k(t, (35.4, 34.), (36.0, 30.), (36.3, 4.))), -4))
        d["L"], d["Ld"], d["Lp"] = smer(b(.23, -.05, .92), b(.40, -.18, 1.52), p), smer((0, 0, -1), n(.8, -.1, .55), p), smer(n(-1, 0, 0), n(-.4, -.7, .5), p)
        d["R"], d["Rd"], d["Rp"] = b(-.24, -.02, 1.02), n(.75, -.35, -.5), n(.3, .6, 0)
        d["pest"] = (8, 30)
        d.update(Usmev=.95, OboNahoru=.6, Mrk=mrk(t, 36.2))
        return d
    hraj(JS, tata, t)
    kocour(lambda t: cici((kx - .02, ky - .08, kz - .02), -6, t, krk=(8 * math.sin(t * 2), 4, 0), Privrene=.7 * w(t, 36.15, 99, .1), Usmev=.9, Zornice=.7), t)
    SANTA.hide_render = True
    ukaz(dej_jiskry(jiskry(t, 35.98, (kx - .1, ky - .3, 1.9), 110, 2.0, .9, .012)))
    zlata((kx - .3, ky - 1.2, 2.2), 20 * min(1, ji))
    na_tvar((1.2, -2.4, 1.9), (1.3, .1, 1.7), 14)


def P24(t):
    cislo(t, 9, 23, (.0, -.10, 2.40), (.0, .30, 2.26))


# ============================================================================ 25–30) číslo devět: betlémy
XBC, XBK, YB = -.66, .70, -.87


def P25(t):
    X = T(XBC, YB, SZ_ + .028)
    scena((K, A), [STUL, *betlem_cz(X, t, (39.30, 39.44, 39.58, 39.74), w(t, 39.86, 99, .1))], bez=("gauc", "C_kruh", "C_cesko", "C_cislo", "N_hvezda"))
    okoli(t)
    svetla(KLIC=110, KLIC2=34, STROM=30, MESTO=70)
    kamera(k(t, (HH[24], (XBC + .02, -1.92, 1.20)), (38.6, (XBC + .01, -2.02, 1.15), "l"), (39.3, (XBC, -2.46, 1.10)), (HH[25], (XBC, -2.40, 1.08), "l")), k(t, (HH[24], (XBC, -.9, 1.10)), (38.6, (XBC, -.9, 1.02)), (39.3, (XBC, -.9, .97))), 43, ruka=.0008, t=t)
    x, y = XBC - .27, -.30

    def syn(t):
        vy = float(k(t, (38.3, 0.), (38.85, 1., "o")))
        d = stuj(K, x, y, 8, .02 + .20 * vy, bend=9, hlava=(8 + 8 * math.sin(t * 1.3), 14), tilt=6)
        d.update(L=(x + .15, y - .22, .83), R=(x - .15, y - .22, .83), Ld=(-.1, -.8, -.2), Rd=(.1, -.8, -.2), Usmev=.75, OboNahoru=1., Udiv=.30 * w(t, 39.2, 99), Mrk=mrk(t, 39.0, 40.3))
        return d
    hraj(K, syn, t)
    ci = w(t, 40.05, 99, .3)
    kocour(lambda t: cici((XBC + .40, -.36, .66), -26, t, krk=(-16 + 6 * math.sin(t * 2), 10 + 16 * ci, 0), usi=8 * ci, Zornice=.95, Usmev=.4), t)
    bod_svetlo((XBC, YB - .10, .95), 1.6 + .2 * math.sin(t * 13), "#FFC070")
    na_tvar((XBC - .3, -2.0, 1.5), (XBC, -.8, 1.0), 6)


def P26(t):
    X = T(XBK, YB, SZ_ + .028)
    BET_KAT.matrix_world = X
    LOPATY.matrix_world = X @ T(-.47, .058, vyska_kat(-.47, .10) + .105) @ Ry(t * 50).to_4x4()
    for o, (x, y) in zip(PALMICKY, ((.07, .16), (-.42, -.02), (.52, .20))):
        o.matrix_world = X @ T(x, y, vyska_kat(x, y) - .01) @ R4(40 * x)
    KX_, KY_ = .45, -.235
    SKALKA.matrix_world, SKALKA_B.matrix_world, KAK_R.matrix_world = X @ T(KX_ - .01, KY_ + .085, .03), X @ T(KX_ - .125, KY_ - .035, .03) @ R4(50) @ zv(.92), X @ T(KX_ + .055, KY_ - .022, .031)
    vi = w(t, 42.98, 99, .10)                                  # všimne si kamery
    oci = (float(k(t, (42.2, .7), (42.98, .7), (43.08, -.05), (43.46, -.05), (43.56, .9), (43.78, .9), (43.88, -.9), (44.08, -.9))), float(k(t, (42.2, .5), (42.98, .5), (43.08, .0), (43.46, 0.), (43.56, .5))))
    vic = float(k(t, (42.2, .62), (42.96, .62), (43.04, 0.))) if t < 43.3 else max(0., mrk(t, 43.42))
    KM = X @ T(KX_, KY_, .031 + .004 * abs(math.sin(t * 30)) * w(t, 43.0, 43.2)) @ R4(6 * w(t, 43.5, 99, .1) * math.sin(t * 5))
    scena((), [STUL, BET_KAT, LOPATY, *PALMICKY, SKALKA, SKALKA_B, KAK_R, *kakanek(KM, oci, vic)], bez=("gauc", "C_kruh", "C_spanelsko", "C_cislo"))
    okoli(t)
    svetla(KLIC=50, KLIC2=170, SLUN=120)
    c = X @ V((KX_, KY_, .085))
    kamera(k(t, (HH[25], (.34, -2.02, 1.22)), (41.5, (.46, -1.90, 1.14), "l"), (42.35, (1.02, -1.70, .98)), (42.92, (c.x - .005, c.y - .50, c.z + .055)), (HH[26], (c.x + .013, c.y - .42, c.z + .040), "l")), k(t, (HH[25], (.36, -.82, .92)), (41.5, (.50, -.84, .90), "l"), (42.35, (1.04, -.98, .87)), (42.92, tuple(c + V((.013, 0, 0))))), k(t, (HH[25], 44.), (41.5, 42.), (42.92, 33.)), ruka=.0004, t=t)
    pu = t - 43.66                                             # obláček
    if 0 < pu < .7:
        zavoj(PARY[0], tuple(X @ V((KX_ + .035 + .03 * pu, KY_ + .02, .055 + .07 * pu))), .022 + .05 * pu, .6 * math.sin(3.14 * pu / .7), t)
        ukaz([PARY[0][0]])
    na_tvar(tuple(kam.location + V((-.25, 0, .22))), tuple(c), 1.2 + 2.4 * (1 - w(t, 42.4, 99, .5)))


SKALKA_B = novy(SKALKA.copy())
sc.collection.objects.link(SKALKA_B)


def P27(t):
    bryle_js(0)
    X = T(XBK, YB, SZ_ + .028)
    BET_KAT.matrix_world = X
    LOPATY.matrix_world = X @ T(-.47, .058, vyska_kat(-.47, .10) + .105) @ Ry(t * 50).to_4x4()
    for o, (x, y) in zip(PALMICKY, ((.07, .16), (-.42, -.02), (.52, .20))):
        o.matrix_world = X @ T(x, y, vyska_kat(x, y) - .01) @ R4(40 * x)
    scena((JS,), [STUL, BET_KAT, LOPATY, *PALMICKY[:1]], bez=("gauc", "C_kruh", "C_spanelsko", "C_cislo", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=70, KLIC2=150, SLUN=120)
    z = float(k(t, (HH[26], 0.), (44.36, 1., "o")))
    kamera(k(t, (HH[26], (XBK, -2.60, 1.16)), (44.36, (XBK, -1.80, 1.20), "o"), (HH[27], (XBK, -1.70, 1.20), "l")), k(t, (HH[26], (XBK, -.6, 1.19)), (44.36, (XBK, -.6, 1.29), "o")), 50, roll=-3 * z, ruka=.012 * puls(t, 44.34, .05, .25, .3), t=t * 10)
    x, y = XBK, -.22

    def tata(t):
        d = stuj(JS, x, y, 0, 0, bend=48, hlava=(4 * math.sin(t * 3), -40))
        d["hip"] = (x, y + .22, .84)
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = (x + sg * .46, -.56, .86), (sg * .1, -.7, -.2), (0, 0, -1)
        d["pest"] = (20, 20)
        d.update(tvar(t, "J", -.4, OboNahoru=1., Mrk=mrk(t, 45.0)))
        d["Udiv"] = max(1.15 * usta(t, "J"), .35)
        return d
    hraj(JS, tata, t)
    na_tvar((x - .4, -1.9, 1.6), (x, -.5, 1.25), 9)


def P28(t):
    x, y = .44, -.86
    scena((MS,), [PAPR], bez=("gauc", "C_kruh", "C_spanelsko", "C_cislo", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=60, KLIC2=170, SLUN=120)
    kamera(k(t, (HH[27], (.30, -2.62, 1.48)), (HH[28], (.29, -2.44, 1.46), "l")), (.30, y, 1.42), 43, ruka=.0008, t=t)

    def mama(t):
        d = stuj(MS, x, y, -8, 0, bend=2, hlava=(float(k(t, (45.2, -24.), (45.7, -20.), (46.0, 4.))), 2), tilt=6)
        d["R"], d["Rd"], d["Rp"] = (x - .22, y - .32, 1.20 + .01 * math.sin(t * 4)), (-.3, -.75, .15), (0, 0, 1)
        d["L"], d["Ld"], d["Lp"] = (x + .06, y - .33, 1.28), (-.85, -.2, .2), (-.6, -.3, .5)
        d["pest"] = (14, 14)
        d.update(tvar(t, "M", .9, OboNahoru=.7, Mrk=mrk(t, 46.05)))
        return d
    hraj(MS, mama, t)
    h = MS.dlan(".R") + V((-.01, -.02, .02))
    ukaz(kakanek(T(*h) @ R4(8 * math.sin(t * 2.4)) @ zv(2.1), (0, 0), max(.0, .55 * w(t, 45.5, 99, .1))))
    PAPR.matrix_world = T(h.x, y + .34, h.z + .13) @ Ry(t * 30).to_4x4() @ zv(1.15 * w(t, 45.36, 99, .2) + .001)
    ukaz(dej_jiskry(jiskry(t, 45.55, tuple(h + V((0, .16, .14))), 40, 1.2, .8, .007)))
    zlata(h + V((0, -.35, .2)), 4)
    na_tvar((x - .4, -2.3, 1.75), (x - .05, y - .1, 1.45), 8)


def P29(t):
    POLICE.matrix_world = T(0, -.60, 1.0)
    cx = float(k(t, (HH[28], -.50), (46.45, -.46, "l"), (48.02, .53), (HH[29], .57, "l")))
    for i, o in enumerate(RADA):
        x = -.60 + .20 * i
        bl = max(0, 1 - abs(cx - x) / .16)                     # figurka se při průjezdu kamery ukloní
        o.matrix_world = T(x, -.62, 1.003) @ R4(12 * math.sin(t * 3 + i), 0, 5 * bl * math.sin(t * 14)) @ zv(2.1)
    scena((), [POLICE, *RADA], bez=("gauc", "C_kruh", "C_cislo", "C_cesko", "C_spanelsko"))
    okoli(t)
    svetla(KLIC=90, KLIC2=90)
    kamera((cx - .04, -1.44, 1.16), (cx, -.6, 1.115), 40, ruka=.0004, t=t)
    ukaz(dej_jiskry(jiskry(t, 48.02, (.60, -.52, 1.16), 40, .8, .6, .006)))
    na_tvar((cx - .25, -1.6, 1.45), (cx, -.6, 1.06), 3.2)


def P30(t):
    x, y = .44, -.86
    kl = float(k(t, (48.98, 0.), (49.14, 1., "i")))            # brýle mu samy sjedou na nos
    bryle_js(kl)
    scena((JS,), [MINI_J], bez=("gauc", "C_kruh", "C_spanelsko", "C_cislo", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=65, KLIC2=170, SLUN=120)
    kamera(k(t, (HH[29], (.27, -2.78, 1.55)), (49.2, (.27, -2.62, 1.55), "l"), (49.36, (.27, -2.40, 1.55), "o"), (HH[30], (.27, -2.31, 1.55), "l")), (.28, y, 1.53), 42, roll=k(t, (49.2, 0.), (49.36, -4., "o")), ruka=.001, t=t)

    def tata(t):
        d = stuj(JS, x, y, -6, 0, bend=2, hlava=(float(k(t, (48.3, -34.), (48.95, -30.), (49.26, 0.))), float(k(t, (48.3, 8.), (48.90, 6.), (48.98, -3.), (49.10, 9., "o"), (49.26, -3.)))))
        d["R"], d["Rd"], d["Rp"] = (x - .29, y - .27, 1.395), (-.05, -.70, .35), (0, 0, 1)
        d["L"], d["Ld"], d["Lp"] = smer((x + .24, y - .08, .95), (x + .12, y - .30, 1.40), w(t, 49.40, 99, .16)), smer((0, 0, -1), (-.70, .35, .55), w(t, 49.40, 99, .16)), smer((-1, 0, 0), (-.5, .6, .2), w(t, 49.40, 99, .16))
        d["pest"], d["prst"] = (24 + 34 * w(t, 49.40, 99, .16), 12), ("L", w(t, 49.40, 99, .16))
        d.update(tvar(t, "J", float(k(t, (48.4, -.3), (49.3, -.1), (50.1, .9))), OboNahoru=1., Mrk=mrk(t, 48.8)))
        return d
    hraj(JS, tata, t)
    h = JS.dlan(".R") + V((.0, -.02, .02))
    MINI_J.matrix_world = T(*h) @ R4(float(k(t, (48.3, 26.), (49.2, 26.), (49.36, 0.)))) @ zv(2.15)
    gl = [puls(t, u, .08, .05, .2) for u in (49.42, 49.56)]
    if gl[0] > .02:
        HVEZDICKA.matrix_world = T(*JS.bod("head", (.07, -.20, 1.72))) @ R4(0, 0, 60 * (t - 49.4)) @ zv(.55 * gl[0])
        ukaz([HVEZDICKA])
    ukaz(dej_jiskry(jiskry(t, 49.12, tuple(JS.bod("head", (0, -.2, 1.70))), 24, .6, .5, .007)))
    na_tvar((x - .4, -2.1, 1.85), (x - .06, y - .1, 1.55), 7)


# ============================================================================ 31) jedno ale máme stejné
def P31(t):
    cara = float(k(t, (52.02, 1.), (52.62, 0., "i")))          # čára se stáhne z podlahy…
    sr = float(k(t, (52.44, 0.), (53.06, 1.)))                 # …a dokreslí se jako srdce
    tep = 1 + .10 * puls(t, 53.10, .07, .02, .2) + .08 * puls(t, 53.40, .07, .02, .2)
    zh = 2.02
    for o, s_ in (SRD_L, SRD_P):
        o.matrix_world = T(0, .95, zh) @ zv(1.02 * tep)
        o.data.bevel_factor_end, s_.default_value = max(1e-4, sr), 2.3
    Z_SRD[0].matrix_world, Z_SRD[1].default_value = T(0, 1.0, zh) @ zv(.95 * tep), .34 * sr
    scena((J, K, MS, A), [SRD_L[0], SRD_P[0], Z_SRD[0]], bez=("C_kruh", "C_cislo", "O_polstar", "N_hvezda"))
    okoli(t, cara=cara)
    svetla(KLIC=120, KLIC2=130, VYPLN=34)
    od = float(k(t, (51.45, 0.), (52.35, 1.)))
    kamera(tuple(V((.04, -2.05, 1.06)).lerp(V((0, -3.95, 1.24)), od)), tuple(V((.02, 0, .92)).lerp(V((0, 0, 1.27)), od)), 48, ruka=.0008, t=t)
    bl = float(k(t, (51.30, 0.), (52.0, 1.)))                  # přisednou k sobě
    xj, xk, xm = -.78 + .16 * bl, -.24 + .02 * bl, .74 - .16 * bl

    def tata(t):
        d = sedi(J, xj, t, y=.13, side=-5 * bl, tilt=-6 * bl, hlava=(22, 4))
        d["L"], d["Ld"], d["Lp"], d["Lpole"] = (xk + .165, .03, .885), (.25, -.75, -.55), (-.3, -.3, -.9), (.1, .9, .25)      # drží kluka kolem ramen
        d["pest"] = (14, 20)
        d.update(Usmev=.8, OboNahoru=.5, Mrk=mrk(t, 51.2, 52.6), PohledL=.2)
        return d

    def mama(t):
        d = sedi(MS, xm, t, y=.13, side=5 * bl, tilt=6 * bl, hlava=(-20 + 14 * bl, 4))
        c = .03 * math.sin((t - 50.5) * 5)
        d["R"], d["Rd"], d["Rp"] = smer((.17 + c, -.25, 1.0), (.20 + c, -.20, .99), bl), (-.75, -.3, -.1), (0, 0, -1)
        d["pest"] = (20, 14)
        d.update(tvar(t, "M", .85, OboNahoru=.55, Mrk=mrk(t, 51.0, 52.3)))
        return d
    hraj(J, tata, t), hraj(MS, mama, t)
    hraj(K, lambda t: sed_k(xk, t, .04, hlava=(10 + 6 * math.sin(t * 1.7), 4 - 22 * w(t, 52.7, 99, .3)), tilt=5, side=-4, L=(.02, -.26, .84), Ld=(.7, -.5, .1), Lp=(0, .2, -1), Usmev=.9, OboNahoru=.7, Udiv=.3 * w(t, 52.8, 99, .2), Mrk=mrk(t, 50.9, 52.0)), t)
    kocour(lambda t: cici((.10, -.06, SED - .005), 0, t, krk=(10 * math.sin((t - 50.5) * 2.5), -6, 4 * math.sin((t - 50.5) * 2.5)), Privrene=1. - w(t, 52.6, 53.2, .15, .15), Usmev=.9, Zornice=.7), t)
    # poletující hřejivé jiskřičky
    q = j0[:70]
    f = (q[:, 0] + (t - 50.4) * .16) % 1
    ukaz(dej_jiskry((np.stack([(q[:, 1] - .5) * 2.0, -.6 + .8 * q[:, 2], .3 + 2.3 * f], 1), .007 * np.sin(3.14 * f) * q[:, 3] * (.4 + .6 * od)), jiskry(t, 53.04, (0, .8, zh), 90, 1.6, .9, .010, i0=100)))
    zlata((0, -.6, 2.2), 10 * sr)
    na_tvar((0, -2.6, 1.7), (.0, 0, 1.15), 13)


# ============================================================================ 32) a dejte ven vodu pro velbloudy
def P32(t):
    x, y, TB = -.06, -1.52, 57.00
    od = w(t, 55.40, 99, .22)
    kb = V((x + .16, y + .14, 1.88))
    jde = float(k(t, (56.18, 0.), (56.72, 1., "o")))           # skutečný velbloud strčí hlavu do záběru
    kou = w(t, 56.80, 99, .16)
    XV = T(2.52 - .92 * jde - .16 * kou, y + .10, KOB) @ R4(-90)
    zv2 = zvyka(t, 2.2)
    rek = VE[0].poza(XV, hlava=(0, -1.02, 1.62 + .10 * kou), smer=(6 * (1 - kou), 4 - 8 * kou, 4 * math.sin(t * 3)), celist=(float(k(t, (56.74, .10), (56.90, .80), (TB, 0., "i"))), 0) if t < TB + .02 else zv2, vicko=.40 + .5 * mrk(t, 57.1), oci=(-10, 0))
    X_ = V((x, y - .31, .40 + KOB))
    MK = miska(tuple(X_ + V((0, 0, .02 + .02 * od))), 0, 0) if od > .02 else []
    if MK:                                                     # voda v misce se houpe
        KAPL.matrix_world = MK[0].matrix_world @ T(0, 0, .220) @ R4(0, 1.6 * math.sin(t * 7), 1.6 * math.cos(t * 6))
        MK = MK + [KAPL]
    scena((K, A), (rek if jde > .01 else []) + MK, bez=("C_kruh", "gauc", "O_palma", "O_kvetinac"))
    okoli(t)
    svetla(KLIC=115, KLIC2=130)
    kamera(k(t, (HH[31], (.10, -3.95, 1.16)), (HH[32], (.12, -3.62, 1.20), "l")), k(t, (HH[31], (.08, y, 1.14)), (HH[32], (.12, y, 1.20), "l")), 48, ruka=.001 + .006 * puls(t, TB, .02, .1, .2), t=t * 3)

    def syn(t):
        b, n = prostor(x, y, 0)
        ru = w(t, 53.80, 55.20, .16, .22)                      # Veselé Vánoce!
        d = stuj(K, x, y, 0, KOB, bend=2 - 4 * ru, hlava=(float(k(t, (56.3, 0.), (56.6, 30.), (57.3, 26.))), float(k(t, (55.4, -8.), (55.9, 2.), (56.5, -20.)))))
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = smer(smer(b(sg * .215, -.05, .53 + KOB), b(sg * .175, -.27, .47 + KOB), od), b(sg * .27, -.08, 1.10 + KOB + .03 * math.sin(t * 11 + sg)), ru)
            d[s + "d"], d[s + "p"] = smer(smer((0, 0, -1), n(-sg * .2, -.9, .2), od), n(sg * .35, -.1, .95), ru), smer(n(-sg * .6, 0, .7), n(0, -1, 0), ru)
        d["pest"] = (30 - 22 * ru, 30 - 22 * ru)
        d.update(tvar(t, "K", .9, OboNahoru=.9, Mrk=max(mrk(t, 54.9, 55.9), .8 * puls(t, TB, .03, .06, .12))))
        d["Udiv"] = max(d["Udiv"], .45 * w(t, 56.6, 99))
        return d
    hraj(K, syn, t)
    kocour(lambda t: cici((.47, -1.95, KOB), -24, t, krk=(-22 * od, -20 * od, 0), Zornice=.6, Usmev=.3 - .8 * od, Privrene=.25 * od), t)      # zase jeho miska
    if t < TB + .02:
        bub = bublina(kb, t, pop(t, 55.34), [], 1.12, nit=((-.13, -.40), (-.17, -.52)), tecky=w(t, 55.42, 55.8, .05, .06))
        d_ = kam.location - kb
        B = T(*kb) @ Rz(math.degrees(math.atan2(d_.x, -d_.y))).to_4x4()
        m = pop(t, 55.90)
        if m > .02:                                            # malý velbloud v bublině pije z misky
            pi = .5 + .5 * math.sin(t * 5)
            bub += VE[1].poza(B @ T(.06, -.06, -.19) @ R4(-62) @ zv(.185 * m), hlava=(.02, -1.22, .62 + .10 * pi), smer=(0, 28, 0), celist=(.2, 0), vicko=.5)
            KOKOS.matrix_world = B @ T(-.165, -.12, -.20) @ zv(.9 * m)
            CAKY.set(np.array([B @ V((-.165 + .05 * math.cos(i * 1.3), -.14, -.10 + .05 * ((t * 1.7 + i * .2) % 1))) for i in range(5)]), .009 * np.ones(5) * m)
            bub += [CAKY, KOKOS]
        ukaz(bub if t > 55.33 else [])
    js = [jiskry(t, TB, tuple(kb), 70, 1.6, .7, .012), jiskry(t, 53.90, (x, y + .3, 1.5), 120, 2.0, 1.1, .011, i0=80)]
    ukaz(dej_jiskry(*js))
    na_tvar((x - .15, -3.0, 1.6), (x + .08, y, 1.15), 11)


# ============================================================================ 33) Feliz Navidad
def P33(t):
    KY_ = -1.02
    rek = miska((0, KY_, KOB), 0, 0)
    for jm, x, z_, t0 in (("VESELÉ", -.52, 2.19, 57.44), ("VÁNOCE", -.52, 1.95, 57.56), ("FELIZ", .52, 2.19, 57.50), ("NAVIDAD", .52, 1.95, 57.87)):
        o, s_ = NAPISY[jm]
        o.matrix_world, s_.default_value = T(x, .80, z_) @ zv(1.26), .03 + 2.1 * blik(t, t0)
        rek.append(o)
    scena((PJ, PS, K, MS, A), rek, bez=("C_kruh", "C_cislo", "O_polstar", "N_hvezda", "C_cesko", "C_spanelsko"))
    sc.cycles.transparent_max_bounces = 26
    okoli(t)
    svetla(KLIC=140, KLIC2=150, VYPLN=36)
    kamera(k(t, (HH[32], (0, -3.25, 1.18)), (57.6, (0, -3.62, 1.20), "o"), (HH[33], (0, -3.50, 1.20), "l")), (0, 0, 1.20), 48, ruka=.002, t=t)
    ru = w(t, 57.46, 99, .16)

    def pul(t):
        d = sedi(PJ, 0, t, y=.13, bend=1, hlava=(0, -6))
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = smer(d[s], (sg * .27, -.10, 1.62 + .03 * math.sin(t * 12 + sg)), ru), smer(d[s + "d"], (sg * .25, -.1, .95), ru), smer((0, 0, -1), (0, -1, 0), ru)
        d["pest"] = (8, 8)
        d.update(tvar(t, "J", 1., OboNahoru=.9, Mrk=mrk(t, 58.3)))
        return d
    hraj(PJ, pul, t), hraj(PS, pul, t)
    hraj(K, lambda t: sed_k(-.60, t, .02, hlava=(8, -10), L=(-.60 + .24, -.10, 1.33 + .03 * math.sin(t * 12)), R=(-.60 - .22, -.10, 1.33 + .03 * math.sin(t * 12 + 2)), Ld=(.3, -.1, .95), Rd=(-.3, -.1, .95), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(8, 8), Usmev=1., OboNahoru=1., Udiv=.35 + .3 * zvaneni(t, 1)), t)

    def mama(t):
        d = sedi(MS, .66, t, y=.13, bend=1, hlava=(-8, -6))
        for s, sg in (("L", 1), ("R", -1)):
            d[s], d[s + "d"], d[s + "p"] = smer(d[s], (.66 + sg * .23, -.10, 1.55 + .03 * math.sin(t * 11 + sg)), ru), smer(d[s + "d"], (sg * .25, -.1, .95), ru), smer((0, 0, -1), (0, -1, 0), ru)
        d["pest"] = (8, 8)
        d.update(Usmev=1., OboNahoru=.8, Udiv=.35 + .3 * zvaneni(t, 2), Mrk=mrk(t, 58.1))
        return d
    hraj(MS, mama, t)
    kocour(lambda t: cici((0, KY_, KOB + .108), 0, t, krk=(8 * math.sin(t * 3), -6, 0), usi=0, Usmev=1., Mnau=.5 * w(t, 57.8, 58.4), Privrene=.8 * w(t, 57.8, 58.4), Zornice=.7, mavni=(14, t * 8)), t)
    q, u = j0[:90], t - 57.40
    f = np.maximum(0, u - .4 * q[:, 0])
    PAPIRY.set(np.stack([(q[:, 1] - .5) * 2.0, -.8 + (q[:, 2] - .5) * 1.4, 2.7 - 1.05 * f - .12 * np.sin(f * 5 + 9 * q[:, 3])], 1), .017 + .014 * q[:, 4], t)
    ukaz([PAPIRY] + dej_jiskry(jiskry(t, 57.52, (-.5, .3, 2.2), 80, 1.8, .9, .012), jiskry(t, 57.88, (.5, .3, 2.2), 80, 1.8, .9, .012, i0=90), jiskry(t, 58.25, (0, .3, 2.4), 80, 1.8, .9, .012, i0=170)))
    zlata((0, -1.0, 2.3), 16)
    na_tvar((0, -2.8, 1.8), (0, 0, 1.25), 15)


# ============================================================================ 34) smyčka: poleno se zase dívá
def P34(t):
    v1, v2 = (float(k(t, (59.02 + d, .98), (59.10 + d, .55), (59.20 + d, .62), (59.32 + d, .10, "o"))) for d in (.0, .22))
    s_ = float(k(t, (59.3, .30), (59.9, 1.)))                  # světla se vrátí na sílu prvního záběru
    scena((), pan(T(XP, YP, KOB), vicko=(v1, v2), oci=(float(k(t, (59.3, -36.), (59.70, -36.), (59.86, 0.))), 10 * (t < 59.7))), bez=("C_kruh",))
    okoli(t)
    svetla(KLIC=95 * s_, KLIC2=140 * s_, VYPLN=26 * (.4 + .6 * s_), STROP=34 * s_, STROM=17 * (.5 + .5 * s_), SLUN=92 * (.5 + .5 * s_), CARA=9, MESTO=62)
    kamera(k(t, (HH[33], (XP - .02, -3.05, .96)), (59.97, (XP, -2.80, .93))), (XP, -1.35, .855), 40, ruka=.001, t=t)
    na_tvar((XP - .35, -2.9, 1.35), (XP - .10, -1.35, .90), 7 * (.25 + .75 * s_))


ZABERY = [(HH[i], HH[i + 1], globals()[f"P{i + 1}"]) for i in range(len(HH) - 1)]

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    renderuj(zabery(ZABERY), int(a[1]), int(a[2]))
