"""
„Kočka v letadle“, díl 1 (YouTube Short 9:16, 60 s): proč padesát tun nespadne. Ruka z okna = křídlo, motory jen ženou dopředu a Arny kvůli holubovi omylem odstartuje.

Spuštění:  blender -b --factory-startup -P letadla_dil1.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=3
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letadla_rezie import *          # noqa: E402,F403

ZAC = [.15, 5.20, 11.50, 13.05, 15.55, 18.72, 19.50, 20.38, 21.25, 23.80, 30.25, 31.10, 37.30, 42.60, 45.45, 47.85, 51.45]
priprav_dil(1, ZAC)
KX, JX, Y0 = -.40, .62, -.2                                    # kde stojí Kubmod a Jarpos na ploše
RED = (-7.0, 3.0)                                              # kde parkuje červené letadlo


def poj(q, x, y, yaw=0, z=0., **kw):
    """Postoj s rukama v prostoru těla: L, R body, Ld, Rd, Lp, Rp, Lpole, Rpole směry."""
    b, n = prostor(x, y, yaw, z)
    return stuj(q, x, y, yaw, z, **{a: (b(*v) if a in ("L", "R") else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v) for a, v in kw.items()})


# ============================================================================ A) letadlo s kočkou nízko nad dráhou (a na konci smyčka)
def letka(u):
    """Dráha letadla nad ranvejí; v čase 1,6 projede nad objektivem."""
    x = 2.0 + 20. * (u - 1.6)
    z = float(k(u, (-2.6, 9.5), (-.6, 5.2), (1.05, 1.75), (1.6, 2.5), (2.4, 5.)))
    return V((x, 34.4 + 1.3 * math.sin(u * 2.3 + .4) * min(1, max(0, 1.7 - u)), z))


def drahou(u, t):
    scena((A,), ("L", "H"), hejno=13)
    p, yaw, st, _ = po_draze(letka, u)
    L.poza(p, yaw, st * .8 + 3, 15 * math.sin(u * 3.1 + .6), kridelka=12 * math.cos(u * 3.1), vyskovka=8 * math.sin(u * 5), vrtule=t * 2100, plyn=.9)
    arny_v(t, Udiv=.5, Mnau=.0)
    H.poza(L.M @ V((.04, .74, .44)), yaw + 8, nohy=(0, 0), hlava=(14 * math.sin(u * 4), 0, 0), mer=1.2)
    kamera((0, 33.0 + .1 * u, .42), (-14, 34.2, k(u, (-2.6, 1.9), (.9, 2.2), (1.6, 3.6))), 54, roll=3 * math.sin(u * 2), ruka=.02, t=t * 3)
    rr = random.Random(7)
    for i in range(13):
        x, y, a, z0 = -2.6 - 5.4 * rr.random(), 32.0 + 3.9 * rr.random(), rr.uniform(-180, 180), .70 + .5 * rr.random()
        sm_ = (rr.uniform(.2, 1.), (1 if y > 33.6 else -1) * rr.uniform(.5, 1.6), rr.uniform(1.4, 2.2))
        if i == 12:
            x, y, a = -2.0, 32.55, -118                        # jeden přímo u objektivu
        if u < z0:
            f = (t * 1.7 + i * .37) % 1.6
            HJ.stoj(i, (x, y, .01), a + 18 * math.sin(t * 1.3 + i * 2), zob=puls(f, .25, .08, .22, .1) if u < z0 - .25 else 0, hlava=26 * math.sin(t * 2.6 + i * 1.9))
        else:
            v = u - z0
            q = V((x, y, .05)) + V(sm_) * (1.6 * v + 1.3 * v * v)
            HJ.let(i, q, math.degrees(math.atan2(sm_[0], -sm_[1])), 38, 10 * math.sin(i), f=v * 7.5 + i * .3, sila=1.15)
    svetla(.9, 2.2)
    snih(t, .3)


def A1(t):
    drahou(t, t)


def A2(t):
    """Pilot zblízka: je to kočka."""
    scena((A,), ("L", "H"))
    u = t - 1.72
    L.poza((2 + 20 * u, 34 + .8 * math.sin(u * 1.7), 4.5 + 1.2 * u), 90 + 4 * math.sin(u * 1.9), 5 + 4 * math.sin(u * 2.7), 9 * math.sin(u * 2.2 + .5), kridelka=9 * math.cos(u * 2.2), vyskovka=6 * math.sin(u * 3), vrtule=t * 2100, plyn=.9)
    o = w(t, 2.50, 9, .16)                                     # „kočka?!“ – otočí se do kamery
    mn = puls(t, 3.52, .07, .34, .16)
    arny_v(t, hl=(-26 * o + 6 * math.sin(t * 2) * (1 - o), -4 * o, 9 * mn), Udiv=.35 + .5 * o * (1 - mn), Mnau=mn, Zornice=.5 + .5 * o, Mrk=mrk(t, 3.02, 3.20))
    H.poza(L.M @ V((.15, .60, .47)), 90 + 14, roll=L.uhly[2], hlava=(k(t, (1.7, -50), (2.62, -50), (2.75, -34, "o")), 0, k(t, (3.5, 0), (3.62, 14, "o"))), vicka=k(t, (2.9, .35), (3.05, 1.), (3.2, .35)), mer=1.2)
    kamera(L.M @ V((-.72 + .10 * u, -2.10 + .16 * u, 1.16)), L.M @ V((.03, .10, .78)), k(t, (1.72, 50), (2.5, 44), (2.72, 37, "o"), (4.25, 35)), roll=L.uhly[2] * .4 + 3, ruka=.012, t=t * 4)
    svetla(1.25, 1.6, -1)
    snih(t, .55, rych=(20, 0, 0))


def B(t):
    """Přetočení: film běží pozpátku od startu letadla k začátku příběhu."""
    nastav(54.3 - (t - 4.25) / .75 * 15.2)


# ============================================================================ C) Kubmod, model a padesát tun
RCD = [(-2.6, -5.2, 1.1), (-.9, -2.6, 1.15), (.35, -1.2, 1.72), (1.35, .1, 2.02), (.75, 1.5, 2.15), (-1.0, 1.2, 1.9), (-1.75, -.3, 1.45), (-1.15, -.95, 1.22), (KX - .30, Y0 - .30, 1.20)]


def C1(t):
    scena((J, K, P), ("RC", "rc_vys", "lopata", "VRT"))
    u = float(k(t, (4.9, .45), (6.84, 8., "l")))
    ch = w(t, 6.62, 99, .22)                                   # chytá model do ruky
    fn = lambda s: krivka(RCD, float(k(s, (4.9, .45), (6.84, 8., "l"))))
    p, yaw, st, na = po_draze(fn, min(t, 6.78), g=.55)
    db, dn = prostor(KX, Y0, 6)
    d = {**stuj(K, KX, Y0, 6, bend=4 - 6 * ch), **drzi_vys(K, KX, Y0, 6, l=(0, 14 * math.sin(t * 6)), p=(18 * math.sin(t * 5), 10))}
    zv_ = .10 * w(t, 6.9, 7.12, .15, .1) + .10 * w(t, 7.02, 99, .14)
    d["R"], d["Rd"], d["Rp"] = smer(d["R"], db(-.27, -.20, 1.03 + zv_), ch), smer(d["Rd"], dn(-.35, -.55, .75), ch), smer(d["Rp"], dn(0, -.35, .95), ch)
    d["pest"] = (46, 46 - 40 * ch)
    d.update(look=tuple(p) if t < 6.8 else None, hlava=(-16, -8) if t >= 6.8 else (0, 0), tilt=5 * ch, **tvar(t, "K", 1., OboNahoru=.7, Udiv=max(.25, usta(t, "K"))))
    hraj(K, d)
    if t > 6.80:
        r_ = ruka(K, "R")
        p, yaw, st, na = V(r_) + V((0, .02, .045 + .10 * math.exp(-9 * (t - 6.8)) * math.sin((t - 6.8) * 24))), 8., 0, 0
        RC.poza(p + V((0, 0, .02)), 8, 0, 0, vrtule=t * 900, rychle=t < 7.05)
    else:
        RC.poza(p, yaw, st * .6, na, kridelka=na * .3, vrtule=t * 3300)
    uh = puls(t, 5.42, .14, .30, .34)                          # Jarpos uhýbá
    e = poj(J, JX, .15, -8, bend=4 + 26 * uh, side=9 * uh, L=smer((.30, -.06, .93), (.16, -.24, 1.42 - .05 * uh), uh), R=smer((-.30, -.06, .93), (-.12, -.22, 1.40), uh), Ld=smer((0, 0, -1), (-.4, -.1, .9), uh), Rd=smer((0, 0, -1), (.4, -.1, .9), uh), look=tuple(p))
    e["hip"] = (*e["hip"][:2], e["hip"][2] - .24 * uh)
    e.update(tvar(t, "J", .55, Udiv=.7 * uh, OboNahoru=.3 + .6 * uh, Mrk=.8 * uh * (t > 5.6)))
    hraj(J, e)
    pd, f = pepa_lopata(t, .02, 5.0, 200)
    hraj(P, pd)
    dej_hromadu(.98, 5.9, .92)
    VRT.poza((k(t, (5, -6), (7.4, 3.5, "l")), 40, 13), 90, -5, 4, rotor=t * 1500, rychle=True)
    kamera(k(t, (5., (-.05, -4.1, 1.22)), (6.5, (.05, -4.0, 1.20), "l"), (7.35, (-.12, -3.05, 1.18))), k(t, (5., (.08, 0, 1.22)), (6.5, (.08, 0, 1.22)), (7.35, (-.18, 0, 1.16))), 46, roll=k(t, (5, -4), (5.4, 0, "o")), ruka=.01, t=t * 2)
    svetla(1.45, 1.4)
    snih(t, .22)


def jetem(t, x0, v, y=13.3, yaw=-90, **kw):
    x = x0 - v * t
    return JET.poza((x, y, 3.3), yaw, kola=v * t / .55 * 57.3, vetrak=t * 1400, **kw)


def C2(t):
    """Obr projíždí těsně kolem, Kubmod s modelem v ruce."""
    scena((K,), ("JET", "RC", "rc_vys"))
    u = t - 7.35
    jetem(u, 15.6, 8.2)
    x, y, yaw = .05, 4.4, 184
    kou = w(t, 8.95, 99, .18)                                  # ohlédne se na tátu
    d = {**stuj(K, x, y, yaw, bend=-9 * (1 - kou)), **drzi_vys(K, x, y, yaw)}
    q = poj(K, x, y, yaw, R=(-.20, -.24, 1.12 + .03 * math.sin(u * 3)), Rd=(-.2, -.6, .8), Rp=(0, -.3, .95), Rpole=(-.8, .2, -.6))
    d.update({a: q[a] for a in ("R", "Rd", "Rp", "Rpole")}, pest=(46, 6), hlava=(k(t, (7.35, -14), (8.8, 10), (9.1, 78, "o")), k(t, (7.35, -20), (8.8, -26), (9.1, -8, "o"))), twist=22 * kou, **tvar(t, "K", .2, OboNahoru=1., Udiv=max(.45, usta(t, "K"))))
    hraj(K, d)
    RC.poza(ruka(K, "R") + V((0, .02, .06)), yaw + 90 - 180 + 180 + 180, 6, 0, rychle=False)
    ot = .02 * math.sin(t * 47) * w(t, 7.5, 9.4)
    kamera((.62, 2.35 + .12 * u, .50 + ot), (-.10, 9., 2.9 + ot), 66, roll=k(t, (7.35, 9), (7.7, 3, "o"), (9.55, -2)))
    svetla(1.3, .8, -1)
    snih(t, .25)


def C3(t):
    """„Jak to, že to nespadne?!“ – a táta už cinká klíčky."""
    scena((J, K), ("JET", "RC", "rc_vys", "klice"))
    u = t - 9.55
    jetem(u, -1.2, 8.2)
    x, y = .05, 4.4
    z = w(t, 9.72, 99, .20)
    d = poj(K, x, y, 4, L=(.30, -.18, .80 + .26 * z), R=(-.30, -.18, .80 + .26 * z), Ld=(.5, -.3, .8), Rd=(-.5, -.3, .8), Lp=(-.2, -.6, .7), Rp=(.2, -.6, .7), pest=(12, 12), hlava=(5 * math.sin(t * 9) * (usta(t, "K") > .2), -6), bend=-3,
            **tvar(t, "K", 0., OboNahoru=1., Udiv=max(.30, usta(t, "K"))))
    d["hlava"] = (d["hlava"][0] + k(t, (10.98, 0), (11.12, -34, "o")), k(t, (10.98, -6), (11.12, -20, "o")))
    hraj(K, d)
    RC.poza(ruka(K, "R") + V((-.02, 0, .055)), 40, 4, 0, rychle=False)
    vysilacka(T(ruka(K, "L")) @ R4(20, -70), (0, 0), (0, 0))
    hj = w(t, 10.95, 99, .16)
    b, n = prostor(.78, 4.15, 70)
    hraj(J, {**stuj(J, .78 + .5 * (1 - hj), 4.15, 74), **dict(R=(.40 + .5 * (1 - hj), 3.93, 1.33), Rd=(-1, -.10, .05), Rp=(0, -.2, -1), pest=(24, 58), look=(x, y, 1.1)), **tvar(t, "J", .9)})
    kl = ruka(J, "R")
    KLICE.matrix_world = T(V(kl) + V((-.02, -.02, -.035))) @ R4(20 * math.sin(t * 9), 0, 24 * math.sin(t * 25))
    kamera(k(t, (9.55, (.12, 2.72, 1.02)), (11.0, (.10, 2.95, 1.05), "l"), (11.35, (.16, 2.86, 1.12))), (k(t, (10.9, .06), (11.2, .15)), 4.4, k(t, (9.55, 1.02), (10.9, 1.02), (11.2, 1.12))), 46, ruka=.006, t=t * 3)
    svetla(1.45, 1.2)
    snih(t, .2)


# ============================================================================ D–I1) auto FOLLOW ME
VA = 12.


def auto1(t, **kw):
    x = 74 - VA * (t - 11.35)
    X = auto(x, 13.3, 180, VA * t, **{**jizda(t), **kw})
    return X


def u_okna(t, ruka_=(.30, -1.10, 1.22), Rd=(1, -.20, .10), Rp=(0, 0, -1), vys=.86, ven=0., **kw):
    """Kubmod klečí na zadním sedadle u staženého okna, pravá ruka venku."""
    x, y = -.52, -.60 - .10 * ven
    d = dict(hip=(x, y, vys), yaw=72 - 26 * ven, pitch=4, bend=8 + 6 * ven, twist=-14, side=-8 * ven, hlava=(-10, 0), tilt=0, ramena=0, L=(x + .22, -.86, 1.035), Ld=(.9, -.45, -.1), Lp=(0, 0, -1), Lpole=(.2, .6, -.8),
             R=ruka_, Rd=Rd, Rp=Rp, Rpole=(-.6, -.2, -.8), pest=(34, 5), fL=(x - .22, y + .18, .62, 72, 60), fR=(x - .24, y + .02, .62, 72, 60), kolena=(.8, -.1, -.4))
    d.update(kw)
    return d


def D(t):
    """„Vystrč ruku z okna.“ Řidič ukáže palcem dozadu."""
    scena((J, K), (), auto_=True)
    X = auto1(t)
    STRSN.hide_render = False
    p = w(t, 11.95, 12.75, .16)
    d = za_volantem(hlava=(-30 - 22 * w(t, 11.45, 99, .2), 0), twist=-16, **tvar(t, "J", .7))
    d["R"], d["Rd"], d["Rp"] = smer(d["R"], (.10, .06, 1.22), p), smer(d["Rd"], (-.75, -.35, .5), p), smer(d["Rp"], (.2, .6, .4), p)
    hraj(J, d, X)
    hraj(K, sedi(-.50, -.06, .80, pitch=6, bend=10, L=(-.22, .20, 1.12), R=(-.22, -.26, 1.12), Ld=(1, 0, -.1), Rd=(1, 0, -.1), Lp=(0, 0, -1), Rp=(0, 0, -1), fL=(-.62, .06, .60, 90, 60), fR=(-.62, -.14, .60, 90, 60), kolena=(.8, 0, -.4), hlava=(-8, 0), **tvar(t, "K", .8, OboNahoru=.9, Udiv=.2)), X)
    kamera(X @ V(k(t, (11.35, (1.06, -.30, 1.36)), (12.85, (1.0, -.26, 1.35), "l"))), X @ V((-.22, .245, 1.20)), 66, roll=k(t, (11.35, -7), (11.6, 0, "o")), ruka=.006, t=t * 4)
    svetla(1.7, .9, -1, body=[(X @ V((.35, -.05, 1.58)), 9, "#FFD9A8")])
    snih(t, .2, rych=(-VA, 0, 0), bez=v_aute(X))


def v_aute(X):
    Xi = np.array(X.inverted())
    return lambda Q: (lambda q: (abs(q[:, 0] + .3) < 1.7) & (abs(q[:, 1]) < .92) & (q[:, 2] < 1.8))(Q @ Xi[:3, :3].T + Xi[:3, 3])


def E_(t):
    """Ruka letí nahoru a dolů, pak zvedne celého Kubmoda."""
    scena((J, K), (), auto_=True)
    X = auto1(t)
    STRSN.hide_render = False
    vl = .11 * math.sin((t - 13.0) * 7.5) * w(t, 12.9, 14.3, .2, .3)
    z = float(k(t, (14.35, 0.), (14.75, .6, "o"), (15.4, 1.)))
    up = vl + .27 * z
    hraj(J, za_volantem(hlava=(-26 * w(t, 14.6, 99, .3), 0), **tvar(t, "J", .6)), X)
    hraj(K, u_okna(t, (-.30, -1.17, 1.19 + up), (.8, -.55, .15 + 1.6 * vl + .1 * z), (.15, 0, -1), vys=.86 + .20 * z, ven=.75 + .25 * z, hlava=(-14 - 60 * vl * 0, -8 - 60 * vl - 8 * z), **tvar(t, "K", 1., OboNahoru=.9, Udiv=max(.55, usta(t, "K")))), X)
    kamera(X @ V(k(t, (12.85, (2.35, -2.10, 1.20)), (15.4, (1.75, -2.05, 1.28), "l"))), X @ V((-.30, k(t, (12.85, -.92), (15.4, -.98)), k(t, (12.85, 1.20), (14.4, 1.22), (15.4, 1.36)))), 42, roll=4, ruka=.02, t=t * 5)
    svetla(1.35, 1.1)
    snih(t, .4, rych=(-VA, 0, 0), bez=v_aute(X))


RUKA_K = dict(ven=.75, hip=(-.40, -.88, .665), Rpole=(-.2, .1, -1))      # tělo je mimo záběr, paže jde do obrazu zdola


def oci_k(X, c, d=.70, fov=58, dx=.03, dz=.05):
    """Pohled Kubmodových očí na vlastní ruku; co je blíž než ruka, kamera nevidí."""
    q = X.to_3x3()
    jen_ruka(K)
    kamera(V(c) + q @ V((dx, d, dz)), V(c) + q @ V((dx * .3, 0, dz * .3)), fov)


def F_(t):
    """Vločky obtékají dlaň (proud je spočítaný pro stejný náklon): dolů odletí vzduch, nahoru jde ruka."""
    scena((K,), (), auto_=True)
    X = auto1(t)
    up = .006 * math.sin(t * 9) + .05 * w(t, 17.62, 99, .5)
    hraj(K, u_okna(t, (-.33, -1.15, 1.19 + up), (1, -.05, .42), (.42, 0, -1), **RUKA_K, **tvar(t, "K", .9)), X)
    c = V(ruka(K, "R"))
    q = X.to_3x3()
    DLAN.set(t * 5.2, T(c + q @ V((.012, 0, .004))) @ (q @ Rz(180)).to_4x4(), mer=.044, vel=.0036, rozestup=.42)
    oci_k(X, c - V((0, 0, up * .6)), .72, k(t, (15.4, 60), (18.65, 52, "l")), .02 + .05 * (t - 15.4) / 3.2)
    kam.rotation_euler.rotate_axis("Z", rad(-3))
    dej_sipku(SIPD[0], c + q @ V((-.070, .03, .135)), q @ V((-.55, 0, -1)), .115 * pop(t, 16.50), .13 * pop(t, 16.50))
    dej_sipku(SIPH[0], c + q @ V((-.01, .02, -.205)), (0, 0, 1), .155 * pop(t, 17.66), .17 * pop(t, 17.66))
    svetla(1.3, 1.2)


def G_(t):
    """„A když víc?“ – dlaň na štorc, vítr ji srazí dozadu a sníh ze střechy sjede na řidiče."""
    scena((J, K), (), auto_=True)
    uz = 20.38
    n = float(k(t, (18.75, 24), (19.35, 80)))                  # náklon dlaně
    ra = float(k(t, (uz, 0.), (uz + .10, 1., "i")))            # rána dozadu
    tr = .014 * math.sin(t * 60) * w(t, 19.3, uz)
    X = auto1(t, klop=.6 * w(t, uz, uz + .1, .06, .3))
    hraj(J, za_volantem(hlava=(-48 * w(t, 19.45, uz, .15), 0), **tvar(t, "J", .1, OboNahoru=.9)), X)
    q = u_okna(t, smer((-.32, -1.17, 1.20 + tr), (-.78, -1.08, 1.30), ra), smer((math.cos(rad(n)), -.25, math.sin(rad(n))), (-.8, -.35, .4), ra), smer((math.sin(rad(n)), 0, -math.cos(rad(n))), (.1, -.6, .8), ra), ven=.75 - .3 * ra,
               hlava=(k(t, (18.65, -20), (uz, -10), (uz + .12, 46, "o")), 2), **tvar(t, "K", .9 * (1 - ra), OboNahoru=1., Udiv=max(.3 + .4 * ra, usta(t, "K")), Mrk=puls(t, uz, .04, .16, .1)))
    hraj(K, q, X)
    c = V(ruka(K, "R"))
    sl = float(k(t, (uz + .02, 0.), (uz + .42, 1., "i")))      # sníh sjíždí ze střechy dopředu
    STRSN.hide_render = sl >= 1
    STRSN.location = (1.0 * sl, .30 * sl, -.42 * sl * sl)
    b = X.to_3x3()
    PR1.fuk(t, 18.9, uz + .05, c + b @ V((1.0, 0, .02)), b @ V((-1, 0, 0)), 6., .06, .30, .012, 0, .12, .6)      # vločky narážejí do dlaně
    PR2.fuk(t, uz, uz + .10, c + b @ V((-.1, -.1, .1)), b @ V((-.8, -.6, .5)), 5., .8, .7, .030, 5., .1)
    kamera(X @ V(k(t, (18.65, (1.65, -1.95, 1.26)), (uz, (1.35, -1.85, 1.26), "l"), (21.1, (1.6, -2.1, 1.34)))), X @ V((-.32, k(t, (18.65, -1.0), (uz + .3, -.86)), 1.24)), 42, roll=k(t, (uz, 4), (uz + .07, -5, "o"), (uz + .4, 0)), ruka=.012 + .05 * puls(t, uz, .02, .05, .3), t=t * 9)
    svetla(1.4, 1.1)
    snih(t, .4, rych=(-VA, 0, 0), bez=v_aute(X))


def H_(t):
    """Jarpos zasypaný sněhem to suše dopoví."""
    scena((J, K), (), auto_=True)
    X = auto1(t)
    SN[J, True].hide_render = False
    hraj(J, za_volantem(hlava=(-34 + 20 * w(t, 22.5, 99, .3), 2), twist=-10, **tvar(t, "J", 0., OboNahoru=0, Soustredeni=.5, Mrk=max(.22, mrk(t, 21.3, 21.6, 22.4, 23.3)))), X)
    f = .03 * math.sin(t * 38)
    hraj(K, sedi(-.50, -.06, .80, pitch=6, bend=10, L=(-.22, .20, 1.12), R=(-.24 + f, -.16, 1.30), Ld=(1, 0, -.1), Rd=(.2, .2, .9), Lp=(0, 0, -1), Rp=(-.9, .2, .1), fL=(-.62, .06, .60, 90, 60), fR=(-.62, -.14, .60, 90, 60), kolena=(.8, 0, -.4), hlava=(30, 0), pest=(20, 8), **tvar(t, "K", 0., OboNahoru=1., Udiv=.35)), X)
    kamera(X @ V(k(t, (21.1, (1.06, -.30, 1.36)), (23.7, (.94, -.18, 1.36), "l"))), X @ V((-.22, .245, 1.20)), k(t, (21.1, 66), (23.7, 60)), ruka=.004, t=t * 4)
    PR2.fuk(t, 20.7, 22.4, X @ V((.02, .42, 1.62)), (0, 0, -1), .5, .9, .8, .012, 1.4, .13)
    svetla(1.7, .9, -1, body=[(X @ V((.35, -.05, 1.58)), 9, "#FFD9A8")])


def I1(t):
    """Dlaň v popředí, křídlo obra za ní: stejný tvar, stejný náklon."""
    scena((K,), ("JET",), auto_=True)
    X = auto1(t)
    hraj(K, u_okna(t, (-.33, -1.15, 1.19 + .012 * math.sin(t * 8)), (1, -.05, .24), (.24, 0, -1), **RUKA_K, **tvar(t, "K", .9)), X)
    c = V(ruka(K, "R"))
    JET.poza((c.x + k(t, (23.7, -3.2), (25.35, -1.4, "l")), 33.5, 3.3), -90, 0, 0, kola=t * 1500, vetrak=t * 1900)
    oci_k(X, c, .72, k(t, (23.7, 60), (25.35, 54, "l")), .02, k(t, (23.7, .035), (25.35, .02)))
    svetla(1.2, 1.2)
    snih(t, .25, rych=(-VA, 0, 0), bez=v_aute(X))


# ============================================================================ I2–J) křídlo, motory, start
def I2(t):
    """Řez křídla: vločky nahoře chvátají a tlačí míň, dole tlačí víc."""
    scena((), ())
    X = T(-60, 44, 34) @ R4(-15)
    vz = .9 * w(t, 27.6, 99, 1.2)
    X = T(0, 0, vz) @ X
    REZK.hide_render, REZK.matrix_world = False, X
    kamera(X @ V((k(t, (25.35, 1.0), (28.0, .35)), -6.6, -.75)) - V((0, 0, vz * .6)), X @ V((k(t, (25.35, -.15), (28.0, .05)), 0, .02)) - V((0, 0, vz * .6)), k(t, (25.35, 58), (28., 53)), roll=2)
    PROU.set((t - 20) * 4.6, X @ T(0, -.42, 0), vel=.036, rozestup=.42)
    for i, x in enumerate((-1.0, .05, 1.1)):
        dej_sipku(SIPD[i], X @ V((x, -.55, 1.45 - .12 * i)), (0, 0, -1), .50 * pop(t, 26.42 + .07 * i), .55 * pop(t, 26.42 + .07 * i))
        dej_sipku(SIPH[i], X @ V((x, -.55, -1.72 - .10 * i)), (0, 0, 1), 1.25 * pop(t, 27.42 + .07 * i), 1.15 * pop(t, 27.42 + .07 * i))
    svetla(1.0, .8)
    snih(t, .1)


def I3(t):
    """Šipky zvednou celé letadlo."""
    scena((), ("JET",))
    zv_ = float(k(t, (28.55, 0.), (29.4, 1.6, "i"), (30.15, 7.5, "i")))
    JET.poza((-46, 34, 3.3 + zv_), 90, 5 * w(t, 28.6, 99, .8), 1.5 * math.sin(t * 2), klapky=.4, kola=0, vetrak=t * 1800)
    kamera((k(t, (28, -8.), (30.15, -12.)), 31.6, 1.0), (-46, 34, k(t, (28.0, 5.2), (29.3, 6.0), (30.15, 10.5))), k(t, (28, 47), (30.15, 52)), roll=-2)
    for i, sy in enumerate((-1, 1, 0)):
        if sy:
            p = .9 + .1 * math.sin(t * 9)
            dej_sipku(SIPH[i], JET.M @ V((sy * 7.3, -3.2, -3.2 - .55 * zv_)), (0, 0, 1), (1.7 + .5 * min(zv_, 4)) * pop(t, 28.12 + .06 * i) * p, (2.4 + .35 * min(zv_, 4)) * pop(t, 28.12 + .06 * i))
    svetla(1.0, 1.0)
    snih(t, .3)


XH = (41.2, 29.0)                                              # Pepova hromada u dráhy


def J1(t):
    """Motor za Pepovými zády: ženou dopředu… a dozadu odfouknou, co Pepa celý den uplácával."""
    scena((P,), ("JET", "lopata"))
    JET.poza((14.5, 34, 3.3), -90, vetrak=(t - 29) ** 2 * 1500, kola=0)
    od = 31.42                                                 # „ženou dopředu“
    f = float(k(t, (od, 0.), (od + .16, 1., "o")))
    x, y = XH[0] - 1.22 + .45 * f, XH[1] + .42
    b, n = prostor(x, y, 90)
    if t < od:                                                 # uplácává hromadu lopatou, spokojený
        pl = abs(math.sin(t * 7))
        a, c = V(b(.10, -.62, 1.10 - .16 * pl)), V(b(-.20, -.22, 1.20))
        mezi_rukama(LOPATA, a, c, .62)
        q = poj(P, x, y, 90, bend=14, radost=1., hlava=(0, k(t, (30.15, 14), (30.9, 14), (31.1, -4))), zavrene_oci=mrk(t, 30.5))
        q.update(L=tuple(a), R=tuple(c), Ld=n(-.7, -.5, -.2), Rd=n(.4, -.8, -.3), pest=(60, 60))
        hraj(P, q)
        dej_hromadu(*XH, 1.0)
    else:
        SN[P, True].hide_render = False
        q = poj(P, x, y, 90, bend=20 * f * (1 - w(t, 31.85, 99, .2)), L=(.50, -.15, 1.36), R=(-.50, -.15, 1.36), Ld=(.8, -.3, .4), Rd=(-.8, -.3, .4), prekvapeni=1., pest=(8, 8), hlava=(0, -6))
        hraj(P, q)
        drz(LOPATA, (x + .4, y + .75, .03), (.3, .2, 1))
        dej_hromadu(*XH, 1 - w(t, od, 99, .22), vlajka=False)
        PR1.fuk(t, od - .05, od + .75, (XH[0] - .8, XH[1], .5), (1, -.10, .20), 14, .35, .75, .032, 3., .9, 1.0)
        PR2.fuk(t, od - .1, od + .6, (XH[0] - 12, XH[1] + .5, 1.2), (1, 0, .03), 34, .06, .7, .05, 1., .9, .6)
    kamera(k(t, (30.15, (46.4, 27.5, 1.30)), (31.4, (45.6, 27.7, 1.30), "l"), (32.45, (44.6, 28.2, 1.42))), k(t, (30.15, (38, 29.55, 1.75)), (31.4, (38, 29.5, 1.65)), (32.45, (39, 29.45, 1.38))), k(t, (30.15, 46), (32.45, 42)), ruka=.006 + .04 * w(t, od, 31.8), t=t * 14)
    svetla(1.35, 1.4)
    snih(t, .3, vitr=(.9 + 14 * w(t, od, 99, .1), .1))


def J2(t):
    """Rozjezd: skoro tři sta a nos nahoru."""
    scena((), ("JET",))
    u = t - 32.45
    x = -92 + 24 * u + 5.6 * u * u                            # jede proti nám k východu, slunce v zádech
    zv_ = float(k(t, (33.95, 0.), (35.3, 5.2, "i")))
    na = float(k(t, (33.6, 0.), (34.5, 11.)))
    JET.poza((x, 34, 3.3 + zv_ + .9 * math.sin(rad(na))), 90, na, 0, klapky=.35, kola=u * 9000, vetrak=t * 2600)
    kamera((3.5, 30.6, .55), (x if x < -14 else -14 + (x + 14) * .4, 34, 3.4 + zv_ * .8), k(t, (32.45, 30), (34.3, 50), (35.3, 74)), roll=k(t, (34.2, 0), (35.3, -9)), ruka=.02 + .10 * w(t, 34.5, 99, .5), t=t * 13)
    PR1.fuk(t, 32.2, 35.3, (x + 2, 34, .2), (-1, 0, .10), 20, .30, 1.1, .11, .2, 3.4, 1.)
    svetla(1., 1.2)
    snih(t, .3, vitr=(4, 0))


# ============================================================================ K) Arny a holub
CK = V((-5.3, .5, 0))                                          # drzý holub


def sedadlo():
    return L.M @ V((0, .20, .30))


def K1(t):
    """Holubi zobou, Arny se plíží a vyrazí."""
    scena((A,), ("L", "H"), hejno=11)
    L.zem(*RED, 38, rychle=False, vrtule=20)
    ra = 36.28
    x = float(k(t, (35.3, -3.05), (ra, -3.5, "l"), (37.25, -4.85, "i")))
    y = CK.y + .08
    be = t > ra
    A.poza(kde=(x, y - .02, (.05 * abs(math.sin(t * 15)) if be else 0)), yaw=-90, akce=("Walk", (t * (62 if be else 20)) % 24 + 1), telo=(0, 0, 0 if be else -.055, 0), krk=(0, 14 if not be else -6, 0), usi=22, mavni=(9, t * 9), Zornice=1., Mrk=0, Udiv=.3 * be, pitch=6 * math.sin(t * 15) * be)
    H.poza(CK, 118, hlava=(24 * math.sin(t * 2.1), k(t, (35.9, 0), (36.0, 26), (36.12, 26), (36.22, 0)), 0), vicka=.5, mer=1.3)
    rr = random.Random(12)
    for i in range(11):
        px, py, a, z0 = -4.25 - 2.3 * rr.random(), -.55 + 2.6 * rr.random(), rr.uniform(-180, 180), ra + .06 + .45 * rr.random()
        if abs(px - CK.x) < .4 and abs(py - CK.y) < .4:
            py += .9
        if t < z0:
            f = (t * 1.5 + i * .41) % 1.4
            HJ.stoj(i, (px, py, 0), a, zob=puls(f, .2, .07, .25, .1) * (t < ra), hlava=30 * math.sin(t * 2.4 + i * 2))
        else:
            v = t - z0
            s_ = V((-rr.uniform(.2, 1.4), rr.uniform(-.7, 1.2), rr.uniform(1.2, 2.)))
            HJ.let(i, V((px, py, .05)) + s_ * (1.5 * v + 1.6 * v * v), math.degrees(math.atan2(s_.x, -s_.y)), 35, 0, f=v * 7.3 + i * .3, sila=1.1)
    kamera(k(t, (35.3, (-3.75, -2.05, .40)), (36.3, (-3.95, -1.95, .42), "l"), (37.25, (-4.75, -2.05, .52), "i")), k(t, (35.3, (-3.92, .6, .50)), (36.3, (-4.02, .6, .50), "l"), (37.25, (-4.95, .7, .62), "i")), 52, ruka=.006, t=t * 3)
    svetla(1.3, 1.6, -1)
    snih(t, .22)


def K2(t):
    """Čumák na zobák. Klov! Holub hop do kabiny, Arny za ním."""
    scena((A, K), ("L", "H"))
    L.zem(*RED, 38, rychle=False, vrtule=20)
    kl, let_, sk = 37.86, 38.18, 38.72
    n = sedadlo()
    sed_ = L.M @ V((0, -.33, .665))                            # holub sedne na hranu štítku
    hx = CK + V((0, 0, 0))
    ax = V((-4.83, .58, 0))
    if t < let_:
        zo = puls(t, kl, .05, .04, .10)
        H.poza(hx, 90, pitch=10 * zo, predkrk=1.6 * zo, hlava=(k(t, (37.25, -34), (37.5, 0, "o")), 8 * zo, k(t, (37.5, 0), (37.62, 16, "o"), (37.8, 0))), vicka=k(t, (37.25, .55), (37.7, .62)), mer=1.3)
    else:
        u = min(1, (t - let_) / .50)
        q = hx.lerp(sed_, ease(u)) + V((0, 0, .55 * 4 * u * (1 - u)))
        H.poza(q, k(t, (let_, 90), (let_ + .2, 200), (let_ + .5, 218)), pitch=-14 * (u < 1), let=1 if u < 1 else 0, mav=let_mav((t - let_) * 7), ocas=.6 * (u > .7) * (u < 1), nohy=(60, 60) if .1 < u < .85 else (0, 0), hlava=(-120 * (u >= 1), 0, 0), mer=1.3)
    if t < sk:
        au = puls(t, kl + .04, .05, .30, .12)
        vr = 6 * math.sin(t * 26) * w(t, 38.40, sk)            # vrtí zadkem před skokem
        hl_ = t < let_
        A.poza(kde=tuple(ax), yaw=-86 if hl_ else k(t, (let_, -86), (let_ + .25, -140)), akce=("Sed", 60) if hl_ or t < 38.36 else ("Idle", 1), telo=(0, 0, -.05 * w(t, 38.40, 99, .1), 0), zada=(0, 0), krk=(0, k(t, (38.2, 0), (38.4, -26)), 0), hl=(0, -14 * au, 10 * au), Mrk=max(.9 * au, 0), Udiv=.6 * au, Mnau=.5 * au, Zornice=1., usi=24 * au, mavni=(10 + abs(vr), t * 11), roll=vr * .5)
    else:
        u = min(1, (t - sk) / .50)
        q = ax.lerp(n + V((0, 0, .05)), u) + V((.42, .36, .80)) * (4 * u * (1 - u))
        A.poza(kde=tuple(q), yaw=-140 + 20 * u, akce=("Jump", 13), pitch=-26 + 52 * u, usi=20, Zornice=1., mavni=(6, t * 9), Udiv=.4)
    hraj(K, {**stuj(K, -7.9, -2.4, 158), **tvar(t, "K")})
    kamera(k(t, (37.25, (-5.04, -1.62, .38)), (38.2, (-5.05, -1.40, .38), "l"), (38.72, (-3.9, -1.3, .80)), (39.3, (-4.2, -.9, 1.35))), k(t, (37.25, (-5.05, .55, .33)), (38.14, (-5.05, .55, .33)), (38.55, (-5.6, 1.5, .85)), (39.3, (-6.9, 2.9, 1.40))), k(t, (37.25, 47), (38.18, 47), (38.6, 56), (39.3, 40)), ruka=.004, t=t * 3)
    svetla(1.4, 1.5)
    snih(t, .2)


def K3(t):
    """Tlapa na plynu: vrtule se roztočí."""
    scena((A,), ("L", "H"))
    pl = float(k(t, (39.98, .12), (40.12, 1., "i")))
    ot = float(k(t, (40.1, 0.), (40.6, 1.)))
    tr = .004 * ot * math.sin(t * 90)
    L.zem(*RED, 38, z=tr, rychle=ot > .55, vrtule=20 + 5200 * max(0, t - 40.1) ** 2, plyn=pl)
    X = L.M
    y, p, n = L.uhly
    u = min(1, (t - 39.3) / .16)
    q = X @ V((0, .20, .30 + .22 * (1 - u)))
    od = 39.86
    np_ = float(k(t, (39.82, 0), (39.98, 1.)))                 # natáhne se dopředu…
    cil = krivka([(.05, -.12, .06), (.02, -.38, .32), (.12, -.34, .24), (.235, -.125, .02), (.235, -.31, -.02)], float(k(t, (39.50, 0), (39.74, 1.), (39.86, 1.6), (39.98, 3., "i"), (40.12, 4., "i"))))      # …mine holuba a dopadne na páku plynu
    q = X @ V((0, .20 - .08 * np_, .30 + .22 * (1 - u)))
    A.poza(kde=q, yaw=y, pitch=p + 8 * np_, roll=n, akce=("Sed", 60), tlapky={"P.L": tuple(cil), "P.R": (-.05, -.14, .05)}, krk=(k(t, (39.9, 0), (40.1, 16)), k(t, (39.5, -4), (40.05, 14), (40.4, -6)), 0), Zornice=1., Udiv=k(t, (40.15, .1), (40.35, 1.)), usi=26 * ot, Mrk=mrk(t, 40.42, 40.58), mavni=(8, t * 10))
    if t < od:
        H.poza(X @ V((0, -.36, .655)), 38 + 180, roll=0, hlava=(8, 0, 8 * math.sin(t * 5)), vicka=.55, mer=1.2)
    else:
        v = min(1, (t - od) / .5)
        a, b = V((0, -.36, .655)), V((.05, .95, .37))
        H.poza(X @ (a.lerp(b, ease(v)) + V((.18 * math.sin(math.pi * v), 0, .42 * 4 * v * (1 - v)))), 38 + 180 * (1 - ease(v)), let=1 if v < 1 else 0, mav=let_mav((t - od) * 7.5), nohy=(50, 50) if v < .8 else (0, 0), ocas=.5 * (.7 < v < 1), hlava=(0, 0, 0) if v < 1 else (20, 0, 8), vicka=.5, mer=1.2)
    kamera(X @ V(k(t, (39.3, (-.80, -1.55, 1.30)), (39.9, (-.62, -1.35, 1.30), "l"), (39.955, (-.62, -1.35, 1.30), "l"), (39.96, (-.37, -.27, .87)), (40.26, (-.35, -.25, .85)), (40.60, (-1.0, -3.7, .98)), (41.0, (-1.05, -4.0, .98)))), X @ V(k(t, (39.3, (0, .05, .62)), (39.9, (.02, 0, .60)), (39.955, (.02, 0, .60)), (39.96, (.15, -.08, .28)), (40.26, (.16, -.12, .27)), (40.60, (0, -.8, .40)), (41., (0, -.8, .40)))), k(t, (39.3, 48), (39.955, 48), (39.96, 48), (40.26, 44), (40.60, 44), (41., 42)), roll=3, ruka=.004 + .01 * ot, t=t * 12)
    for n_ in ("stitek", "stitek_ram"):                        # detail páky: štítek by stál v cestě
        L.d[n_].hide_render = 39.96 <= t < 40.34
    svetla(1.4, 1.3, body=[(X @ V((-.15, -.20, .80)), 1.6, "#FFE3BC")] if 39.96 <= t < 40.34 else ())
    snih(t, .2)
    if ot > .3:
        PR2.fuk(t, 40.2, 41.6, X @ V((0, 1.0, -.6)), X.to_3x3() @ V((0, 1, .15)), 9, .4, .7, .045, 2., .6)


# ============================================================================ L) „Kdo sedí v tvém letadle?“
def obdiv(q, x, yaw, t, **kw):
    """Koukají za odlétajícím obrem (šikmo nahoru přes kameru)."""
    return {**stuj(q, x, Y0, yaw), "hlava": (18, -20), **kw}


def L1(t):
    scena((J, K, P, A), ("L", "H", "hrnek", "hulka0", "hulka1"))
    x = -4.2 + 1.85 * (t - 41.0)                               # kocour projede mezerou mezi nimi při „Kdo sedí…“
    L.zem(x, 4.0, 90 + 2 * math.sin(t * 1.4), ocas=float(k(t, (43., 1.), (45., .7))), vrtule=t * 1900, kola=x * 340, smerovka=6 * math.sin(t * 2), plyn=.6)
    arny_v(t, hl=(-50 * w(t, 42.2, 44.2, .3), 0, 0), Udiv=.8, Zornice=1., usi=10)
    H.poza(L.M @ V((.02, .80, .44)), 90, pitch=-8, hlava=(-60, 0, 0), vicka=.5, mer=1.2)
    kk = w(t, 42.35, 99, .22)
    tah = .5 + .5 * math.sin(t * 14) if 42.5 < t < 43.3 else 0  # tahá tátu za bundu
    d = {**poj(K, KX, Y0, 14, L=smer((.215, -.05, .53), (.30, .10, .86 + .02 * tah), kk), Ld=smer((0, 0, -1), (.9, .3, .1), kk), Lp=smer((-1, 0, 0), (0, -1, 0), kk), pest=(24 + 36 * kk, 24)), "hlava": (18, -20)}
    if t > 42.35:
        d.update(look=tuple(L.M @ V((0, .1, .7))) if t < 44.55 else None, twist=20 * w(t, 42.35, 44.5, .25), hlava=(0, 0) if t < 44.55 else (34, -22))
    d.update(tvar(t, "K", .2, OboNahoru=1. * kk + .3, Udiv=max(.3 * kk, usta(t, "K"))))
    hraj(K, d)
    b, n = prostor(JX, Y0, -6)
    e = obdiv(J, JX, -6, t, L=b(.20, -.30, 1.16), Ld=n(-.75, -.55, .1), Lp=n(-.35, .2, -.4), pest=(52, 20), side=-3 * tah, **tvar(t, "J", .8))
    hraj(J, e)
    drz(HRNEK, ruka(J, "L") + V((-.02, -.045, -.05)), (0, 0, 1), 100)
    hraj(P, pepa_hulky(t, .02, 6.9, -8, radost=.6, hlava=(10, 0)))
    SN[P, False].hide_render = False
    for o, s in zip(HULKY, "LR"):
        drz(o, ruka(P, s), P.G["hand." + s] @ ZDVIH[s])
    kamera(k(t, (41.0, (.12, -4.15, 1.16)), (45.25, (.10, -3.7, 1.20), "l")), (.10, 0, 1.22), 45, ruka=.006, t=t * 2)
    svetla(1.45, 1.4)
    snih(t, .25)


ZDVIH = {s: P.rest["hand." + s] @ V((0, 0, 0)) for s in "LR"}
for s_ in "LR":                                                # hůlka vyčnívá z pěsti na straně palce
    a_ = P.hd["thumb.01." + s_] - P.hd["hand." + s_] if "thumb.01." + s_ in P.hd else V((0, -1, 0))
    f_ = P.hd[P.PROSTREDNIK + "." + s_] - P.hd["hand." + s_]
    ZDVIH[s_] = (a_ - f_ * (a_.dot(f_) / f_.length_squared)).normalized()


def L2(t):
    """„Nikdo. Proč?“"""
    scena((J, A), ("L", "hrnek"))
    x = float(k(t, (45.25, 1.2), (47.6, -3.4, "l")))           # a letadlo s kočkou mu jede za zády
    L.zem(x, 13.4, -90, ocas=.6, vrtule=t * 1900, kola=-x * 340, plyn=.6)
    arny_v(t, hl=(50, 0, 0), Udiv=.8)
    pit = puls(t, 46.05, .16, .22, .18)
    b, n = prostor(JX, Y0, 0)
    e = {**stuj(J, JX, Y0, 0), "L": smer(b(.20, -.30, 1.20), b(.13, -.20, 1.50), pit), "Ld": n(-.75, -.45, .25), "Lp": n(-.45, .3, -.2), "pest": (52, 20), "hlava": (k(t, (45.25, 16), (46.3, 16), (46.62, -10)), k(t, (45.25, -20), (46.0, -14), (46.62, 6)))}
    e.update(tvar(t, "J", .6, OboNahoru=k(t, (46.5, .2), (46.65, .9)), Udiv=max(0, .85 * usta(t, "J") * (1 - pit))))
    hraj(J, e)
    drz(HRNEK, ruka(J, "L") + V((-.02, -.045, -.05)), n(0, .55 * pit, 1), 100)
    kamera(k(t, (45.25, (.34, -1.78, 1.60)), (47.6, (.40, -1.60, 1.60), "l")), (k(t, (45.25, .50), (47.6, .54)), 0, 1.54), 46, ruka=.004, t=t * 2)
    svetla(1.45, 1.3)
    snih(t, .2)


def start_l(t):
    """Rozjezd a vzlet červeného letadla po dráze zleva doprava."""
    return 2.6 + 6.0 * (t - 50.04), float(k(t, (49.72, 0.), (51.0, 4.2, "i")))


def L3(t):
    """„Protože ten nikdo… právě letí.“"""
    scena((K, A), ("L", "H"))
    x, z = start_l(t)
    na = 8 * math.sin(t * 3.3) * w(t, 49.72, 99, .5)
    if z <= .001:
        L.zem(x, 21, 90, ocas=float(k(t, (47.6, .6), (48.7, .05))), vrtule=t * 2100, kola=x * 340, plyn=1.)
    else:
        L.poza((x, 21, .91 + z), 90, 5 + 7 * w(t, 49.72, 99, .5), na, kridelka=-na, vyskovka=8, vrtule=t * 2100, plyn=1.)
    arny_v(t, Udiv=1.)
    H.poza(L.M @ V((.02, .80, .44)), 90, pitch=-L.uhly[1] * 0, hlava=(-70, 0, 0), vicka=.5, mer=1.2)
    uk = w(t, 49.05, 99, .24)
    b, n = prostor(KX, Y0, 0)
    d = {**stuj(K, KX, Y0, 0), "hlava": (k(t, (47.6, 24), (47.9, 30)), k(t, (47.6, -26), (49.0, -22), (49.3, -10))), "L": smer(b(.215, -.05, .53), b(.31, -.12, .90), uk), "Ld": smer((0, 0, -1), n(.45, .80, .45), uk), "Lp": smer(n(-1, 0, 0), n(-.6, .2, .6), uk), "Lpole": n(.9, -.1, -.7), "pest": (24 + 30 * uk, 24)}
    d.update(tvar(t, "K", 0, OboNahoru=.55, Soustredeni=.0, Udiv=usta(t, "K") * .85), Mrk=max(.18, mrk(t, 48.75, 49.0, 50.7)))
    hraj(K, d)
    kamera(k(t, (47.6, (-.50, -1.75, 1.05)), (51.0, (-.46, -1.66, 1.06), "l")), k(t, (47.6, (-.34, 0, 1.14)), (49.6, (-.30, 0, 1.17)), (51., (-.22, 0, 1.26))), k(t, (47.6, 45), (51., 49)), ruka=.004, t=t * 2)
    svetla(1.45, 1.3)
    snih(t, .2)


def L4(t):
    """Jarpos se ohlédne… a dojde mu to."""
    scena((J, A), ("L", "H", "hrnek"))
    x, z = 14 + 9 * (t - 51), 6.3 + 2.4 * (t - 51)
    L.poza((-12 + x, 24, z), 90, 12, 10 * math.sin(t * 3), vrtule=t * 2100, plyn=1.)
    arny_v(t, Udiv=1.)
    H.poza(L.M @ V((.02, .80, .44)), 90, hlava=(-70, 0, 0), mer=1.2)
    oh = float(k(t, (51.0, 0), (51.22, 1.)))                   # otočí se dozadu
    zp = float(k(t, (51.40, 0), (51.52, 1., "o")))             # a trhne hlavou zpátky do kamery
    b, n = prostor(JX, Y0, 0)
    v = oh * (1 - zp)
    e = {**stuj(J, JX, Y0, 0), "twist": -34 * v, "hlava": (10 - 82 * v, -10 * v - 2 * zp), "L": smer(b(.20, -.30, 1.20), b(.40, -.34, 1.46), zp), "Ld": smer(n(-.75, -.45, .25), n(.45, -.35, .8), zp), "Lp": smer(n(-.45, .3, -.2), n(-.2, -.9, .2), zp), "R": smer(b(-.31, -.08, .93), b(-.40, -.34, 1.46), zp), "Rd": smer(n(0, 0, -1), n(-.45, -.35, .8), zp), "Rp": smer(n(1, 0, 0), n(.2, -.9, .2), zp), "pest": (52 - 44 * zp, 20 - 12 * zp)}
    tr = .008 * math.sin(t * 70) * w(t, 52.1, 99, .1)
    e["hip"] = (e["hip"][0] + tr, *e["hip"][1:])
    kr = w(t, 51.47, 52.35, .07, .25)                          # křik „Arny!“
    e.update(OboNahoru=.2 + .8 * zp + .8 * kr, Udiv=.9 * zp + 1.9 * kr, Usmev=-.5 * kr, Mrk=0)
    hraj(J, e)
    p0 = V(b(.20, -.38, 1.17))
    if t < 51.42:
        drz(HRNEK, ruka(J, "L") + V((-.02, -.045, -.05)), (0, 0, 1), 100)
    else:
        v = t - 51.42
        HRNEK.matrix_world = T(p0 + V((.55 * v, -.9 * v, 2.6 * v - 4.9 * v * v))) @ R4(500 * v, 420 * v)
        KAPKY.fuk(t, 51.42, 51.50, p0 + V((.04, .02, .06)), (.75, .15, 1), 2.3, .5, .8, .009, 9., .03)
    kamera(k(t, (51.0, (.40, -1.75, 1.62)), (51.4, (.40, -1.75, 1.62)), (51.62, (.50, -1.12, 1.62), "o"), (53.3, (.52, -.98, 1.63), "l")), k(t, (51.0, (.52, 0, 1.62)), (53.3, (.60, 0, 1.68))), k(t, (51.0, 42), (51.4, 42), (51.62, 56, "o"), (53.3, 58)), roll=k(t, (51.4, 0), (51.6, 5, "o")), ruka=.004 + .01 * zp, t=t * 6)
    svetla(1.45, 1.3)
    snih(t, .2)


# ============================================================================ M) Mňau!
def M1(t):
    scena((A,), ("L", "H"))
    u = t - 53.3
    L.poza((30 + 14 * u, 30, 14 + 6 * u), 90, 26 + 5 * math.sin(u * 5), 14 * math.sin(u * 4), kridelka=12 * math.cos(u * 4), vyskovka=14, vrtule=t * 2100, plyn=1.)
    mn = puls(t, 53.55, .08, .75, .15)
    arny_v(t, hl=(-24, -4, 7 * math.sin(t * 22) * mn), Mnau=.95 * mn, Udiv=.9, Zornice=1., usi=40 + 8 * math.sin(t * 40))
    H.poza(L.M @ V((.15, .60, .47)), 90 + 20, pitch=-20, roll=L.uhly[2], hlava=(k(t, (54.3, -40), (54.45, -20, "o")), 10, 10), vicka=.62, mer=1.2)
    kamera(L.M @ V((-.80, -1.85, 1.10)), L.M @ V((.04, .12, .80)), k(t, (53.3, 40), (53.7, 33, "o"), (55.2, 36)), roll=-12 + 6 * math.sin(u * 3), ruka=.012, t=t * 6)
    svetla(1.3, 1.5, -1)
    snih(t, .5, rych=(16, 0, 6))


def M2(t):
    """Věž: letadlo s kočkou profrčí v západu slunce kolem okna. Marmodl sáhne po sluchátkách… a jsme zpátky na začátku."""
    scena((M, A), ("L", "H", "hrnek"))
    y = VEZ.y - 6.4 + 11.5 * (t - 55.72)
    L.poza((VEZ.x - 11, y, VEZ.z + 1.85 + .35 * math.sin(t * 4)), 180, 3, -14 + 6 * math.sin(t * 4), vrtule=t * 2100, plyn=1.)
    arny_v(t, hl=(-62, 0, 0), Udiv=1., Mnau=.5, Zornice=1.)
    H.poza(L.M @ V((.02, .80, .44)), 180, hlava=(-60, 0, 0), mer=1.2)
    px, py = VEZ.x + .30, VEZ.y + .02
    b, n = prostor(px, py, 150, VEZ.z)
    pit = float(k(t, (55.2, 1.), (55.78, 1.), (56.02, 0.)))
    ot = w(t, 56.50, 99, .15)                                  # pomalu ke kameře
    sl = w(t, 56.86, 99, .16)                                  # ruka na sluchátko
    e = {**stuj(M, px, py, 150, VEZ.z), "R": smer(b(-.17, -.30, 1.13), b(-.07, -.21, 1.45), pit), "Rd": n(.75, -.45, .25), "Rp": n(.45, .3, -.2),
         "L": smer(b(.25, -.05, .88), b(.17, -.05, 1.62), sl), "Ld": smer((0, 0, -1), n(-.25, .05, 1), sl), "Lp": smer(n(-1, 0, 0), n(-1, -.1, 0), sl), "Lpole": n(1, -.2, -.3), "pest": (24 - 6 * sl, 52),
         "hlava": (k(t, (55.75, -4), (56.0, 14), (56.45, -16), (56.66, -52, "o")), -8 * pit + 3 * ot)}
    e.update(tvar(t, "M", .5 * (1 - ot), Udiv=.8 * ot * (1 - .5 * sl), OboNahoru=k(t, (55.8, 0), (56.0, .7), (56.6, 1.1)), Mrk=max(.75 * pit, mrk(t, 56.62, 56.78))))
    hraj(M, e)
    drz(HRNEK, ruka(M, "R") + V((.01, .02, -.05)), n(0, .5 * pit, 1), 80)
    kamera((VEZ.x + 2.50, VEZ.y + .34, 14.86), (VEZ.x - 1, VEZ.y + .30, 14.72), 50, ruka=.004, t=t * 2)
    svetla(1.5, 1.2, body=[((VEZ.x + 1.2, VEZ.y - .6, 16.1), 34, "#FFD9A0")])
    snih(t, .25, bez=bez_kabiny)


def M3(t):
    drahou(t - 60., t - 60.)


nastav = zabery([(0, 1.72, A1), (1.72, 4.25, A2), (4.25, 5., B), (5., 7.35, C1), (7.35, 9.55, C2), (9.55, 11.35, C3), (11.35, 12.85, D), (12.85, 15.4, E_), (15.4, 18.65, F_), (18.65, 21.1, G_), (21.1, 23.7, H_), (23.7, 25.35, I1), (25.35, 28., I2), (28., 30.15, I3),
                 (30.15, 32.45, J1), (32.45, 35.3, J2), (35.3, 37.25, K1), (37.25, 39.3, K2), (39.3, 41., K3), (41., 45.25, L1), (45.25, 47.6, L2), (47.6, 51., L3), (51., 53.3, L4), (53.3, 55.2, M1), (55.2, 57.4, M2), (57.4, 60., M3)])

if __name__ == "__main__" and "render" in sys.argv:
    renderuj(nastav, *map(int, sys.argv[sys.argv.index("render") + 1:][:2]))
