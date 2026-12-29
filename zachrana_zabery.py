"""Záběry filmu „Zachránil ho dvakrát“: každá funkce dostane (čas filmu, čas záběru, délku) a připraví scénu."""


def zabery(G):
    globals().update(G)
    return {n[2:]: f for n, f in globals().items() if n.startswith("z_")}


# ============================================================================ společné pózy
def lezici(M, hl, u=(-.90, -.05, .30), cil=(.10, -.72, .68), L=None, R=None, kotniky=None, **kw):
    """Muž leží v dutině: hl = místo hlavového kloubu, u = směr od pánve k hlavě, cil = kam míří hruď."""
    u = V(u).normalized()
    hip = V(hl) - u * .615
    q = dict(hip=tuple(hip), **natoc(u, cil), bend=14, twist=8, hlava=(0, 0), L=L, R=R, pest=(38, 34), ramena=0,
             fL=(1.10, .34, -1.30, 90, -80), fR=(1.12, .16, -1.36, 90, -80), kolena=(.3, -.2, 1.), cepice=False)
    if kotniky:
        q.update(kotniky)
    M.poza(**{**q, **kw})


def hvezdy(t, a=1.):
    return a * (sin(t * 2.3) + .6 * sin(t * 3.7 + 1)) / 1.6


def rez_scena(t, u, jama_, velka=False, sila=1.):
    """Řez: nahoře hrabe Arny, dole v dutině leží pán a drží si slamák nad obličejem."""
    j = "rez_velky" if velka else "rez"
    zapni(j)
    o = KOL[j].objects["Rez_velky" if velka else "Rez_maly"]
    o.data.shape_keys.key_blocks["Jama"].value = jama_
    z = -.30 * jama_
    A.poza((.47, .40, .02), -60, mer=AM, **{**hrabe(t, 3.0), "look": (.02 + .05 * sin(t * 6), -.55, -.20 + z * .3)}, tlama=.25)
    OD.set(t, (.14, .20, z + .04), (.75, .25, .7), 1.9, zem=-.02, rozptyl=.38)


def tvar_pana(t, **kw):
    """Vyděšený, ale při vědomí: pohled bloudí, dýchá."""
    m = mrk(t, 3.1, .4) if "mrk" in globals() else 0
    return {**dict(pohled=(8 * sin(t * 1.9), -6 + 5 * sin(t * 1.3)), Smutek=.95, Pusa=.22 + .16 * max(0, sin(t * 3.7)), Koutky=.35, Mrk=m), **kw}


# ============================================================================ první část: bouře
def pan_v_rezu(t, hl=(-.24, .17, -.76), klob=(-.13, .13, -.49), osa=(-.30, -.10, .95), **kw):
    s = .012 * sin(t * 2.4)
    lezici(PAN, hl, u=(-.80, -.06, .50), **{**dict(L=(.17, .03, -.49 + s), Ld=(-.55, .10, .62), Lp=(-.6, .3, -.7), R=(.08, -.06, -.92), Rd=(-.9, -.2, .3), look=(-.10, -1.6, -.30), tilt=-10, snih=.4), **tvar_pana(t), **kw})
    klobouk(0, (klob[0], klob[1], klob[2] + s), osa, 20, .7)


def usta_pana():
    return PAN.bod("head", (0, -.19, 1.60)), PAN.bod("head", (0, -.10, 1.64))


def z_rez1(t, u, d):
    nalada("rez")
    rez_scena(t, u, .20 + .16 * u)
    pan_v_rezu(t)
    OD2.set(t, (-.02, .02, -.38), (0, 0, -1), .10, zem=-1.0, zivot=.8, rozptyl=.10, vel=.75)
    kamera((.05, -5.25 + .10 * u, -.60), (.05, 0, -.66), 32.5)
    svit("klic", (-2.2, -2.6, 2.4), (.2, .2, .2), 150, "#FFF1DC", 1.2)
    usta, _ = usta_pana()
    dech(t + .7, usta, (.25, -.9, .35), 1.2, .40, .10)
    snezi(t, (0, .8, .9), (4, 3.4, 2.6), 420)


def z_tvar(t, u, d):
    nalada("rez", okoli=("#8FB3E6", .55), sl=("#E6EFFF", .8, 14, -152, 44))
    rez_scena(t, u, .40)
    pan_v_rezu(t)
    usta, oci = usta_pana()
    OD2.set(t, (oci.x + .10, .0, -.40), (0, 0, -1), .10, zem=-1.0, zivot=.7, rozptyl=.12, vel=.55)
    kamera((oci.x + .26, -.92 + .06 * u, oci.z + .10), (oci.x + .055, .05, oci.z + .02), 34, 34)
    svit("klic", (.7, -1.3, .1), oci, 9, "#E8F1FF", .7)
    dech(t + .7, usta, (.45, -.6, .45), 1.1, .35, .07)


def z_pul1a(t, u, d):
    zapni("plan")
    nalada("boure")
    A.poza((0, .34, .0), 0, mer=AM, **{**hrabe(t, 3.0, pit=.07), "look": (.04 * sin(t * 5), -1.6, .02)}, tlama=.25 + .15 * sin(t * 6))
    vlast(A, snih=.78)
    OD.set(t, (0, -.02, .02), (0, .8, .7), 1.7, zem=.0, rozptyl=.55)
    kamera((.10, -1.62 + .10 * u, .46), (0, .0, .36), 26)
    svit("klic", (-1.6, -1.6, 1.8), (0, .1, .3), 45, "#FFF1DC", .9)
    snezi(t, (0, 0, .7), (3.4, 3.4, 2.2), 420)


def z_pul1b(t, u, d):
    nalada("rez", okoli=("#8FB3E6", .62), sl=("#E6EFFF", .9, 14, -152, 44))
    rez_scena(t, u, .45)
    pan_v_rezu(t, klob=(-.19, .24, -.47), osa=(-.40, .35, .85), L=(-.03, -.08, -.70 + .008 * sin(t * 5)), Ld=(-.85, -.1, -.1), Lp=(-.1, .5, -.8), look=(.1, -1.6, -.2), pest=(30 + 14 * sin(t * 5), 30))
    usta, oci = usta_pana()
    OD2.set(t, (oci.x + .08, -.02, -.40), (0, 0, -1), .10, zem=-1.0, zivot=.7, rozptyl=.12, vel=.55)
    kamera((oci.x + .30, -.95 + .02 * u, oci.z + .16), (oci.x + .09, .05, oci.z - .01), 23, 38)
    svit("klic", (.7, -1.3, .1), oci, 9, "#E8F1FF", .7)
    dech(t, usta, (.45, -.6, .45), 1.1, .35, .06)


def z_plan(t, u, d):
    zapni("plan")
    nalada("boure", mlha=("#A9BBD2", 21., .97))
    A.poza((0, .34, 0), 20, mer=AM, **hrabe(t, 3.0))
    vlast(A, snih=.78)
    OD.set(t, (0, -.02, .02), (0, .8, .7), 1.9, zem=.0, rozptyl=.55)
    v = ease(u / d)
    kamera((.5 + .4 * v, -7.5 - 7.5 * v, 2.6 + 2.4 * v), (.3, .6 + 3 * v, .75 + .3 * v), 40)
    snezi(t, tuple(V(kam.location) + V((0, 4.2, -1.0))), (7, 7, 6), 1000, vel=.75)


def z_beh1(t, u, d):
    zapni("plan")
    nalada("boure")
    y = 6.6 - 4.6 * u
    A.poza((.10 * sin(y), y, float(zavej(np.array(0.), np.array(y)))), 3 * cos(y), mer=AM, **bezi(6.6 - y, 1.30, look=(0, -3, .5), tlama=.35 + .2 * sin(t * 9)))
    vlast(A, snih=.78)
    OD.set(t, (0, y + .3, .05), (0, .5, .9), 1.8, zem=.0, rozptyl=.6)
    kamera((.15, -1.75, .62), (0, 2.5, .50), 27)
    svit("klic", (-2.4, 1.6, 2.6), (0, 3.0, .4), 110, "#FFF1DC", 1.)
    snezi(t, (0, 1.6, .9), (4.4, 6, 3), 900)


def z_zboku(t, u, d):
    zapni("plan")
    nalada("boure")
    A.poza((-.22, -.18, .02), 104, mer=AM, **{**hrabe(t, 3.0, pit=.08), "look": (.75, .0, .05)}, tlama=.3)
    vlast(A, snih=.78)
    OD.set(t, (-.05, .02, .02), (.25, -.8, .8), 2.1, zem=.0, rozptyl=.5)
    kamera((-1.25 + .10 * u, -1.75, .95), (.05, -.02, .34), 40, 3)
    svit("klic", (-2.0, -1.6, 1.8), (0, -.2, .3), 55, "#FFF1DC", .9)
    snezi(t, (0, .4, .8), (3.6, 4.4, 2.6), 600)


def z_skok1(t, u, d):
    zapni("plan")
    nalada("boure")
    v = min(1, u / .92)
    y, h = 3.0 - 3.75 * v, .82 * 4 * v * (1 - v) * (1 - .15 * v) + .10 * v
    A.poza((0, y, h), 4 * sin(u * 3), mer=AM, **{**SKOK, "pitch": -20 + 34 * v, "look": (0, -3, .55), "ocas": (40 + 14 * sin(u * 9), 8)})
    vlast(A, snih=.78)
    OD.set(t, (0, 3.0, .05), (0, .3, 1), 2.4, zem=.0, rozptyl=.9, do=10.15)
    kamera((.12, -1.95, .50), (0, 1.2, .78), 35, -3)
    svit("klic", (-1.9, 1.0, 2.6), (0, 1.4, .8), 90, "#FFF1DC", 1.)
    snezi(t, (0, 1.0, .9), (4.4, 5, 3), 900)


def z_ruka(t, u, d):
    zapni("plan")
    nalada("boure")
    k_ = ease(min(1, u / .45))
    x0, y0 = 1.35, -.10
    g = float(zavej(np.array(x0), np.array(y0)))
    hl = .5 + .5 * sin(u * 7)
    PAN.poza(hip=(x0 - .47, y0 + .22, g - .34 - .30 * (1 - k_)), **natoc((1, 0, .05), (0, 0, 1)), bend=0, L=(x0 + .02, y0, g + .19 - .30 * (1 - k_)), Ld=(.25 + .15 * hl, .10, 1), Lp=(1, .2, -.2), pest=(14 + 16 * hl, 20), snih=.6, cepice=False, fL=(x0 - 1.3, y0, g - .6, 0, 0), fR=(x0 - 1.3, y0 + .2, g - .6, 0, 0))
    A.poza((x0 + .57, y0 + .16, g), -78, mer=AM, **{**STOJI, "krk": (0, 34, 0), "hl": (4, -16, -12 * hl), "usi": (26, 6), "ocas": (62 + 8 * sin(t * 6), 14), "nohy": {"P.L": (.05, -.17, 0), "P.R": (-.05, -.13, 0)}}, vicka=.75 * ease(min(1, max(0, u - .35) / .3)), tlama=.10)
    vlast(A, snih=.72)
    OD.set(t, (x0, y0, g + .05), (0, 0, 1), 1.1, zem=g, rozptyl=.5, do=16.25)
    kamera((x0 + .10, -2.0 + .08 * u, g + .58), (x0 + .20, .1, g + .385), 35)
    svit("klic", (x0 - 1.4, -1.7, 1.9), (x0 + .2, 0, .35), 55, "#FFEBCF", .9)
    snezi(t, (x0, .2, .8), (3.6, 4., 2.6), 420)


# ============================================================================ stodola: nejmenší z pěti koťat
KOTE = [dict(x=-.53, mer=.80, odstin=(.95, 1.05, 1.15)), dict(x=-.262, mer=.74, odstin=(2.9, 2.2, .9)), dict(x=.268, mer=.77, odstin=(1.55, 2.6, 4.6)), dict(x=.545, mer=.81, odstin=(.42, .46, .52))]


def stodola_svetla(sila=1.):
    nalada("stodola")
    LUC.data.energy = 34 * sila * (1 + .06 * sin(17.3 * sila))
    svit("klic", (-1.5, -1.5, 2.0), (0, .4, .6), 74 * sila, "#FFD3A0", .8)
    svit("doplnek", (1.6, -1.2, 1.2), (0, .4, .6), 20 * sila, "#FFB887", 1.4)
    svit("kontura", (1.5, 1.5, 2.1), (0, .4, .6), 34 * sila, "#FFD9A0", .5)


def kotata(t, kdo=(0, 1, 2, 3), y=.40, z=.345, pohled=None, posun=0.):
    for i in kdo:
        q, K = KOTE[i], KOTATA[i]
        f = i * 1.7
        vlast(K, snih=0, snura=0, odstin=q["odstin"], zornice=.85)
        mr = 1. if (t * .55 + i * .27) % 1 > .95 else 0.
        K.poza((q["x"] + posun * (1 if q["x"] > 0 else -1), y + .03 * (i % 2), z), -8 * (1 if q["x"] > 0 else -1), mer=q["mer"], hlava_mer=1.28,
               **{**SED, "hl": (10 * sin(t * .9 + f), -4 + 5 * sin(t * 1.3 + f), 9 * sin(t * .7 + f)), **({"look": pohled(i) if callable(pohled) else pohled} if pohled else {}), "ocas_b": (55, 24 + 6 * sin(t * 2 + f)), "usi": (6 + 5 * sin(t * 2.2 + f), 2)}, vicka=mr, tlama=.30 * max(0, sin(t * 1.9 + f) - .55))


def malicky(t, x=0., y=.36, z=.345, mer=.52, **kw):
    vlast(A, snih=0, snura=1, zornice=.9)
    A.poza((x, y, z), 0, mer=mer, hlava_mer=1.36, **{**SED, "hl": (7 * sin(t * 1.4), -6, 10 * sin(t * 1.1)), "usi": (4 + 4 * sin(t * 2.4), 2), "tlama": .18, **kw})


def z_pul2a(t, u, d):
    zapni("stodola")
    stodola_svetla()
    if u < 2.2:                                                # pět hlaviček, nejmenší vykoukne poslední
        kotata(t)
        v = min(1, max(0, (u - .75) / .32))
        z = -.34 + .34 * (1 - (1 - v) ** 3) + .05 * sin(pi * min(1, max(0, (u - .98) / .22)))
        malicky(t, z=.345 + z, y=.36 + .04 * v)
        kamera((.05 * sin(u), -2.05 + .10 * u, .92), (.01, .36, .600), 25)
    elif u < 3.4:                                              # pán se nad ně sklání
        v = ease(min(1, (u - 2.2) / .7))
        kotata(t, pohled=(0, -1.0, 1.15))
        malicky(t, look=(0, -.7, 1.5), tlama=.28)
        PAN.poza(hip=(.0, 1.02, .66), yaw=0, bend=30 + 14 * v, look=(0, -.75, .72), L=(.18, .50 - .06 * v, 1.02 - .28 * v), R=(-.18, .50 - .06 * v, 1.02 - .28 * v), Ld=(-.2, -.6, -.7), Rd=(.2, -.6, -.7), Lp=(-.9, 0, -.2), Rp=(.9, 0, -.2), pest=(14, 14), fL=(.14, 1.5, .1, 0, 0), fR=(-.14, 1.5, .1, 0, 0), cepice=False, snih=0, Usmev=.55 + .3 * v, Udiv=.15)
        kamera((.10, -2.10, 1.05), (0, .5, .86), 33)
    elif u < 4.15:                                             # jen ten nejmenší mezi dvěma velkými
        v = ease(min(1, (u - 3.4) / .5))
        kotata(t, (1, 2), posun=-.045, pohled=(0, .1, .5))
        malicky(t, look=(.02, -2, .75), tlama=.32)
        PAN.poza(hip=(.0, 1.10, .60), yaw=0, bend=46, look=(0, .36, .5), L=(.235 - .10 * v, .47, .52), R=(-.235 + .10 * v, .47, .52), Ld=(-.45, -.85, -.1), Rd=(.45, -.85, -.1), Lp=(-.9, .2, .2), Rp=(.9, .2, .2), pest=(18, 18), fL=(.14, 1.5, .1, 0, 0), fR=(-.14, 1.5, .1, 0, 0), cepice=False, snih=0, Usmev=.8)
        kamera((.0, -.95 + .05 * v, .66), (0, .36, .525), 29)
    else:                                                      # přivine ho k tváři
        v = ease(min(1, (u - 4.15) / .45))
        s = 2.5 * sin(t * 3)
        PAN.poza(**{**stoj("H", .04, .62, 8), "bend": 6, "hlava": (10, 10), "tilt": -15 - 3 * v + s, "L": (.030, .190, 1.470), "R": (-.065, .185, 1.345), "Ld": (-1, .20, .12), "Rd": (-.75, .45, .10), "Lp": (.15, 1, .05), "Rp": (.1, .25, 1), "pest": (30, 26), "cepice": False, "snih": 0}, Usmev=.95, Mrk=.55 + .45 * v)
        vlast(A, snih=0, snura=1, zornice=.9)
        A.poza((-.150, .315, 1.385), 34, mer=.50, hlava_mer=1.36, **{**SED, "hl": (-8, -8, 14 + s), "ocas": (-60, 8), "nohy": {"P.L": (.04, -.17, .10, -20), "P.R": (-.04, -.17, .10, -20), "Z.L": (.07, -.05, .0), "Z.R": (-.07, -.05, .0)}}, vicka=.9 * v, tlama=.06)
        kamera((-.10, -.95, 1.66), (-.03, .5, 1.585), 31, -2)


def z_pul2b(t, u, d):
    nalada("rez")
    rez_scena(t, u, .45 + .10 * u)
    pan_v_rezu(t)
    OD2.set(t, (-.02, .02, -.38), (0, 0, -1), .10, zem=-1.0, zivot=.8, rozptyl=.10, vel=.75)
    kamera((.05, -5.25 + .06 * u, -.28), (.05, 0, -.33), 21.5)
    svit("klic", (-2.2, -2.6, 2.4), (.2, .2, .2), 150, "#FFF1DC", 1.2)
    dech(t + .7, usta_pana()[0], (.25, -.9, .35), 1.2, .40, .10)
    snezi(t, (0, .8, .9), (4, 3.4, 2.6), 420)


# ============================================================================ o dva roky později: slunečné údolí a lavina
def zem_s(x, y):
    return float(vy_udoli(np.array(float(x)), np.array(float(y))))


def zem_l(x, y):
    return float(vy_louka(np.array(float(x)), np.array(float(y))))


def na_zemi(q, zem):
    """Pózu z jdi/stoj posadí na terén pod postavou."""
    dz = zem(q["hip"][0], q["hip"][1])
    for j in ("hip", "L", "R", "fL", "fR"):
        a = list(q[j])
        a[2] += dz if j[0] != "f" else zem(a[0], a[1])
        q[j] = tuple(a)
    return q


def rada(t, beh=0., otoc=0., rych=.75, **kw):
    for i, (M, x, y) in enumerate(((PAN, .62, 2.3), (M2, 1.42, 4.0), (M3, 2.10, 5.8), (M4, 2.85, 7.9))):
        d = rych * t + .31 * i
        q = jdi("H", d, lambda e, x=x, y=y, i=i: (x, y + .31 * i - e, otoc * (1 if i % 2 else -1)), delka=1.15 + .5 * beh, zdvih=.07 + .10 * beh, mach=.16 + .16 * beh)
        M.poza(**{**na_zemi(q, zem_s), "snih": .12, **{n: (v(i) if callable(v) else v) for n, v in kw.items()}})


RADA_XY = ((.06, 3.7), (.70, 5.4), (1.36, 7.2), (2.10, 9.3))


def rada(d, beh=0., otoc=0., rozestup=.31, kdo=(0, 1, 2, 3), **kw):
    """Čtyři muži za sebou šikmo do hloubky; d = ušlá dráha."""
    for i in kdo:
        M, (x, y) = (PAN, M2, M3, M4)[i], RADA_XY[i]
        e = d + rozestup * i
        q = jdi("H", e, lambda e, x=x, y=y, i=i: (x, y + rozestup * i - e, otoc * (1 if i % 2 else -1)), delka=1.15 + .5 * beh, zdvih=.07 + .10 * beh, mach=.16 + .16 * beh)
        M.poza(**{**na_zemi(q, zem_s), "snih": .12, **{n: (v(i) if callable(v) else v) for n, v in kw.items()}})


def z_rada(t, u, d):
    zapni("svah")
    nalada("slunce")
    stin(-.9)
    rada(.72 * (u + 1), look=lambda i: (-.4 + .5 * i, -4.0, 1.62), Usmev=lambda i: (.55, .3, .6, .2)[i])
    y = 1.25 - .62 * u
    A.poza((-.40, y, zem_s(-.40, y)), 6, mer=AM, **bezi(u * .62 + .2, .62, panev=(0, 0, -.012 + .008 * sin(u * 20)), pitch=0, hrbet=3, krk=(0, -6, 0), hl=(-12 + 8 * sin(u * 2), 0, 0), ocas=(66, 12), usi=(2, 2), tlama=.2))
    vlast(A, snih=.10)
    svit("doplnek", (-.9, -3.6, .7), (.5, 3, 1.5), 190, "#FFE8CC", 1.4)
    kamera((-.10, -4.35 + .15 * u, .98), (.42, 6, 2.15), 39)
    snezi(t, (0, 0, 1.2), (5, 6, 3.6), 130, vitr=(-.3, .1, -.5), vel=.8)


def z_rada2(t, u, d):
    zapni("svah")
    nalada("slunce")
    stin(-.9)
    ot = ease(min(1, max(0, u - .25) / .45))                   # Arny to pozná první, muži se ohlédnou po něm

    def hlavy(i):                                              # plynule přes rameno, jeden po druhém
        x, y = RADA_XY[i][0], RADA_XY[i][1] - .72 * 2.9
        o = ease(min(1, max(0, u - .20 - .04 * i) / .36))
        a, b = V((.2 + .5 * i - x, -4.0 + 1.2 * i - y)), V((3.2 - x, 9 + 3 * i - y))
        w, r_ = math.atan2(a.x, -a.y) * (1 - o) + rad(84) * o, a.length * (1 - o) + b.length * o
        return x + r_ * math.sin(w), y - r_ * math.cos(w), 1.6 + 3.4 * o
    rada(.72 * 2.9, look=hlavy, Udiv=.9 * ot)
    A.poza((-.40, .10, zem_s(-.40, .10)), 168 - 8 * sin(u * 3), mer=AM, **{**STOJI, "look": (1.2, 38, 13), "usi": (-4, -6), "ocas": (50 + 5 * sin(t * 9), 20), "tlama": .35})
    vlast(A, snih=.10)
    svit("doplnek", (-.9, -3.6, .7), (.5, 3, 1.5), 170, "#FFE8CC", 1.4)
    LAV.set(u * .6, celo=39., rych=8., sire=34., vys=3.4, mer=1.7)
    s = .012 * u
    kamera((-.10 + s * sin(t * 43), -4.05, .98 + s * sin(t * 57)), (.42, 6, 2.35), 41, -1.5)
    snezi(t, (0, 0, 1.2), (5, 6, 3.6), 130, vitr=(-.3, .1, -.5), vel=.8)


def z_lavina1(t, u, d):
    zapni("svah")
    nalada("slunce")
    stin(-1.6)
    rada(1.3 + 2.4 * u, beh=1., rozestup=.55, bend=16, Udiv=1., Pusa=.7, look=lambda i: (.6 * i - .6, -6, 1.6))
    y = 1.35 - 2.7 * u
    A.poza((-.42, y, zem_s(-.42, y)), 5, mer=AM, **bezi(2.7 * u, 1.35, look=(-.3, -6, .8), tlama=.6, usi=(34, 6)))
    vlast(A, snih=.15)
    svit("doplnek", (-.9, -3.8, .7), (.5, 2, 1.5), 170, "#FFE8CC", 1.4)
    LAV.set(u, celo=25., rych=13.5, sire=24., vys=7.5, mer=1.45)
    s = .03 * (u + .3)
    kamera((-.05 + s * sin(t * 41), -4.6, 1.05 + s * sin(t * 53)), (.40, 6, 2.75), 45, 1.5 * sin(t * 37) * s * 10)
    snezi(t, (0, 0, 1.2), (5, 6, 3.6), 500, vitr=(-.3, -3., -.5), vel=1.)


def z_lavina2(t, u, d):
    zapni("svah")
    nalada("slunce")
    p = oblouk(u, -.12, .98, (-.10, 2.3, 1.10), (.60, -.7, .75))
    a = 60 * u
    PAN.poza(hip=tuple(p), yaw=20 - 50 * u, pitch=-18 + a, roll=20 * sin(u * 4), bend=-10, L=tuple(p + V((.62, -.15 + .1 * sin(u * 9), .62))), R=tuple(p + V((-.60, -.10, .66 + .1 * sin(u * 8)))), fL=(p.x + .32, p.y + .35, p.z - .62, 0, 30), fR=(p.x - .22, p.y + .45, p.z - .70, 0, 45), look=tuple(p + V((-.4, -4, .2))), cepice=False, snih=.7, Udiv=1., Pusa=1., pest=(6, 6))
    h = oblouk(u, -.1, 1.02, (-.25, 2.2, 1.95), (-.9, -.9, 1.2))
    klobouk(0, h, (sin(u * 5), .4, cos(u * 5)), 200 * u, .3)
    v = min(1, u / .9)
    y = .4 - 2.4 * v
    A.poza((-.62, y, max(0, zem_s(-.6, y)) + .50 * 4 * v * (1 - v)), 10, mer=AM, **{**SKOK, "pitch": -16 + 26 * v, "look": (0, -6, .9)})
    vlast(A, snih=.6)
    LAV.set(u, celo=4.6, rych=5.6, sire=11., vys=3.6, mer=.72, pred=2.4)
    s = .045
    kamera((.05 + s * sin(t * 43), -4.5, 1.0 + s * sin(t * 57)), (.25 * p.x, 2, .9 + .42 * p.z), 45, 2 * sin(t * 39))


def z_lavina3(t, u, d):
    zapni("svah")
    nalada("slunce")
    LAV.set(u + 1.0, celo=4.4, rych=5.6, sire=11., vys=4.6, mer=.72, pred=2.4)
    kamera((.05 + .03 * sin(t * 43), -4.5, 1.0 + .03 * sin(t * 57)), (.15, 2, 1.35), 45)


# ============================================================================ tma pod sněhem
def tma(t, sila, barva="#7FB2FF"):
    nalada("tma")
    svit("klic", (.55, -.55, .12), (-.25, .12, -.62), 2.9 * sila, barva, .35)
    svit("kontura", (-1.0, -.30, -.35), (-.3, .1, -.62), 1.1 * sila, "#5E93E8", .4)


def z_tma1(t, u, d):
    rez_scena(t, u, .10)
    A.poza(videt=False), OD.set()
    tma(t, 2.3 - .22 * u)
    pan_v_rezu(t, pohled=(10 * sin(t * 1.5), -8 + 6 * sin(t * 1.1)), Udiv=.45, Smutek=.7, Pusa=.18 + .12 * max(0, sin(t * 3)), Mrk=max(0, sin(t * 1.7) * 6 - 5))
    usta, oci = usta_pana()
    OD2.set(t, (oci.x + .10, .0, -.40), (0, 0, -1), .06, zem=-1.0, zivot=1.2, rozptyl=.10, vel=.35)
    kamera((oci.x + .27, -.98 + .05 * u, oci.z + .12), (oci.x + .075, .05, oci.z + .02), 34, 34 - 2 * u)
    dech(t, usta, (.45, -.6, .45), 1.3, .30, .07)


def z_tma2(t, u, d):
    rez_scena(t, u, .10)
    A.poza(videt=False), OD.set()
    sv = ease(max(0, min(1, (u - 1.15) / .7)))
    tma(t, 1.7 + 4.9 * sv, "#%02X%02X%02X" % tuple(round(a + (b - a) * min(1, 3 * sv)) for a, b in ((127, 207), (178, 227), (255, 255))))
    k_ = ease(min(1, u / .75))
    pan_v_rezu(t, klob=(-.13 + .10 * k_, .13 + .05 * k_, -.49 - .05 * k_), osa=(-.30 + .75 * k_, -.10, .95), L=(.17 - .02 * k_, .03 - .05 * k_, -.49 - .33 * k_), Ld=(-.55, .10, .62 - 1.0 * k_), pohled=(6, 8 * k_), Smutek=.9, Pusa=.10, Koutky=.5,
               Mrk=min(1, max(0, (u - .30) / .75)) * (1 - .75 * sv), tilt=-10 - 10 * k_)
    usta, oci = usta_pana()
    if u > 1.1:
        OD2.set(t, (oci.x + .16, .02, -.36), (.1, -.2, -1), .55, zem=-1.0, zivot=.62, rozptyl=.32, vel=1.05)
    kamera((oci.x + .27, -.93, oci.z + .12), (oci.x + .075, .05, oci.z + .02), 34, 30)
    dech(t, usta, (.45, -.6, .45), 1.6, .20 * (1 - k_ * .6), .07)


# ============================================================================ Arny to nevzdá
def z_oklep(t, u, d):
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-.75)
    a = min(1, u / .2) * min(1, (d - u) / .25)
    c = 2 * pi * 4.6 * u
    A.poza((0, .25, zem_l(0, .25)), -14, mer=AM, **{**STOJI, "panev": (.010 * sin(c) * a, 0, -.02), "panev_r": (0, 13 * sin(c) * a, 0), "vrt": 16 * sin(c - .7) * a, "krk": (6 * sin(c - 1.) * a, -6, 0), "hl": (0, -4, 26 * sin(c - 1.4) * a), "usi": {".L": (10 + 26 * sin(c - 1.8) * a, 8), ".R": (10 - 26 * sin(c - 1.8) * a, 8)}, "ocas": (58, 10), "ocas_b": (18 * sin(c - 2.) * a, 7 * sin(c - 2.4) * a), "tlama": .45, "nohy": {"P.L": (.058, -.15, 0), "P.R": (-.058, -.15, 0), "Z.L": (.070, .14, 0), "Z.R": (-.070, .14, 0)}}, vicka=.55 * a)
    vlast(A, snih=.95 * (1 - .8 * ease(u / d)))
    OD.set(t, (0, .2, zem_l(0, .2) + .55), (0, -.1, .4), 1.1, zem=0, rozptyl=1.9, zivot=.75, vel=.75)
    svit("klic", (-1.0, -2.3, 1.2), (0, .2, .5), 60, "#FFEBD2", 1.1)
    kamera((.25, -3.0 + .1 * u, .72), (0, .6, .74), 31)
    snezi(t, (0, 0, 1.0), (4, 5, 3), 160, vitr=(-.3, .1, -.5), vel=.8)


def z_beh2(t, u, d):
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-.9)
    x = -1.6 + 3.9 * u
    y = 1.3
    A.poza((x, y, zem_l(x, y) + .02), 84, mer=AM, **bezi(3.9 * u, 1.35, tlama=.5, look=(x + 4, y - .8, .75)))
    vlast(A, snih=.25)
    OD.set(t, (x - .3, y, zem_l(x, y) + .05), (-.8, -.2, .8), 1.7, zem=0, rozptyl=.6)
    svit("klic", (x + .4, -2.0, 1.4), (x, y, .5), 120, "#FFEBD2", 1.2)
    kamera((x * .82 + .25, -3.5, .95), (x * .90 + .12, 1.6, 1.12), 33)
    snezi(t, (x, 0, 1.0), (5, 5, 3), 160, vitr=(-.3, .1, -.5), vel=.8)


def z_rez2(t, u, d):
    nalada("slunce", okoli=("#8DB8F4", .95), mlha=("#8DB9F0", 60., .8))
    rez_scena(t, u, .80 + .18 * u, True)
    pan_v_rezu(t, hl=(-.24, .19, -.73), Mrk=.15, Usmev=.25, Smutek=.5, look=(.1, -1.2, .1), fL=(.74, .10, -1.40, 60, -30), fR=(.52, .02, -1.62, 60, -20), kolena=(.9, -.5, .7), snih=.45)
    vlast(A, snih=.35)
    svit("klic", (-1.8, -3.0, 1.0), (.1, .1, -.7), 95, "#FFF3E2", 1.4)
    kamera((.12, -5.25 + .10 * u, -.62), (.12, 0, -.68), 32.5)
    snezi(t, (0, .8, .9), (4, 3.4, 2.6), 160, vitr=(-.3, .1, -.5), vel=.8)


def z_dira(t, u, d):
    zapni("dira")
    nalada("slunce", ob=("#1C5FC4", "#0A3FA0", -.02, .9), okoli=("#8DB8F4", 1.0), mlha=("#8DB9F0", 60., 0.))
    K = V((.05, -.55, -2.35))
    v = 1 - (1 - min(1, u / .3)) ** 3
    A.poza((.02, 1.02 - .22 * v, -.02), 0, mer=AM * 1.05, **{**STOJI, "panev": (0, 0, -.05), "panev_r": (18, 0, 0), "hrbet": 34, "krk": (0, 34, 0), "look": tuple(K + V((.25 * sin(u * 5), 0, 0))), "nohy": {"P.L": (.075, -.215, .0, 28), "P.R": (-.075, -.215, .0, 28)}, "usi": (-2, 0), "ocas": (70, 10)}, tlama=.55 + .15 * sin(t * 7))
    vlast(A, snih=.55)
    OD2.set(t, (0, .45, .0), (0, -.4, -.2), .5, zem=-9, rozptyl=.4, zivot=.9, vel=.8)
    kamera(K, (.0, .34, 0), 47, 3 * sin(u * 2))
    svit("klic", (-.6, -.9, -2.2), (0, .5, 0), 60, "#EAF3FF", 1.2)


# ============================================================================ hrabe dál: další muži
KLEK = lambda x, y, yaw, z=0., **kw: {**stoj("H", x, y, yaw), "hip": (*tel(x, y, yaw, (0, 0, 0))[:2], z + .50), "bend": 14, "fL": (*tel(x, y, yaw, (.13, .40, 0))[:2], z + .10, yaw + 4, 75), "fR": (*tel(x, y, yaw, (-.13, .40, 0))[:2], z + .10, yaw - 4, 75), **kw}


def hrabani_rukama(x, y, yaw, t, z=0., f=2.2, **kw):
    """Muž klečí a odhrabuje sníh oběma rukama střídavě."""
    q = KLEK(x, y, yaw, z, bend=34)
    for j, sg, f0 in (("L", 1, 0.), ("R", -1, .5)):
        a = 2 * pi * (t * f + f0)
        q[j] = (*tel(x, y, yaw, (sg * .15, -.56 - .13 * cos(a), 0))[:2], z + .13 + .10 * max(-.6, sin(a)))
        q[j + "d"] = tuple(Rz(yaw) @ V((0, -.7, -.7)))
        q[j + "p"] = tuple(Rz(yaw) @ V((0, .7, -.7)))
    return {**q, "pest": (22, 22), "twist": 6 * sin(2 * pi * t * f), **kw}


def z_ven1(t, u, d):
    """Pán je napůl venku a natahuje ruku k Arnymu."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-1.2)
    v = 1 - (1 - min(1, u / .8)) ** 3
    x, y = .20, .55
    g = zem_l(x, y)
    hl = .5 + .5 * sin(u * 8)
    PAN.poza(hip=(x, y + .10, g - .46 + .24 * v), yaw=-52, pitch=0, bend=16 + 10 * v, twist=-8, L=(x - .16 - .20 * v, y - .44, g + .10 + .24 * v + .02 * hl), R=(x - .34, y + .10, g + .05), Ld=(-.9, .25, .35 + .3 * hl), Rd=(-.8, -.5, -.1), Lp=(-.2, .9, .5), Rp=(0, 0, -1), pest=(16 + 10 * hl, 10),
             fL=(x, y + .3, g - 1.1, 0, 0), fR=(x, y + .3, g - 1.1, 0, 0), look=(-.42, .30, g + .50), cepice=False, snih=.75, Usmev=.7 * v, Smutek=.35, Pusa=.25 * (1 - v), Mrk=mrk(t, 1.9, .3))
    A.poza((-.60, .42, zem_l(-.6, .42)), 66, mer=AM, **{**STOJI, "krk": (0, 10, 0), "hl": (0, 0, -10 * hl), "look": (x + .1, y - .1, g + .56), "usi": (16, 5), "ocas": (62 + 8 * sin(t * 7), 14), "nohy": {"P.L": (.05, -.17, 0), "P.R": (-.05, -.13, 0)}}, vicka=.9 * ease(min(1, max(0, u - .55) / .3)), tlama=.12)
    vlast(A, snih=.45)
    klobouk(0, (.72, -.42, zem_l(.72, -.42) + .10), (.25, -.35, .9), 40, .4)
    OD.set(t, (x, y, g + .05), (0, 0, 1), 1.1, zem=g, rozptyl=.7, do=33.7)
    kamera((-.10, -3.05 + .08 * u, .92), (-.02, .6, .62), 31)
    svit("klic", (-1.0, -2.4, 1.0), (.1, .5, .6), 95, "#FFE9CC", 1.2)
    dech(t, PAN.bod("head", (0, -.19, 1.60)), (-.7, -.5, .3), 1.0, .30, .08)
    snezi(t, (0, 0, 1.0), (4, 5, 3), 140, vitr=(-.3, .1, -.5), vel=.8)


def z_cepice(t, u, d):
    """Ze sněhu kouká čepice a mává palčák; Arny přiběhne a hrabe."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-1.3)
    x, y = .07, -.05
    g = zem_l(x, y)
    m = sin(t * 6.5)
    v = min(1, u / .42)
    M2.poza(hip=(x, y, g - .760 + .03 * u), yaw=-10, bend=0, R=(x, y - .30, g - .4), L=(x + .235 + .04 * m, y - .08, g + .22 + .012 * m), Ld=(.32 * m + .12, -.1, 1), Lp=(-.2, -1, 0), pest=(6 + 8 * m, 20), fL=(x + .1, y, g - 1.7, 0, 0), fR=(x - .1, y, g - 1.7, 0, 0), snih=.85, tilt=5 * m, Mrk=1.)
    if v < 1:
        xa, ya = -2.0 + 1.62 * v, 1.35 - .87 * v
        A.poza((xa, ya, zem_l(xa, ya)), 54, mer=AM, **bezi(1.85 * v, 1.3, tlama=.4, look=(x, y, g + .2)))
    else:
        A.poza((-.38, .48, zem_l(-.38, .48)), 44, mer=AM, **{**hrabe(t, 3.2, pit=.05), "look": (x + .05 * sin(t * 5), y - .5, g + .16)}, tlama=.35)
        OD.set(t, (-.06, .20, g + .04), (-.75, .7, .8), 1.8, zem=g, rozptyl=.5, od=35.42)
    vlast(A, snih=.45)
    kamera((.17, -3.05 + .10 * u, .66), (.075, .3, .44), 29, -2)
    svit("klic", (-1.3, -2.2, 1.6), (0, .3, .4), 45, "#FFE9CC", 1.2)
    snezi(t, (0, 0, 1.0), (4, 5, 3), 140, vitr=(-.3, .1, -.5), vel=.8)


def z_skok2(t, u, d):
    """Skok proti modrému nebi."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    v = u / d
    x = -1.0 + 1.85 * v
    A.poza((x, .55, .42 + 1.05 * 4 * v * (1 - v) * .62), 62, mer=AM, **{**SKOK, "pitch": -24 + 44 * v, "look": (x + 3, -.6, 1.0 - 1.2 * v), "ocas": (44 + 14 * sin(u * 9), 8)})
    vlast(A, snih=.35)
    OD.set(t, (-1.1 + .4 * u, .55, .15), (.4, -.1, 1), 2.6, zem=-1, rozptyl=.9, do=37.35, zivot=1.2)
    kamera((.10 + .5 * x, -2.95, .20), (.75 * x, .55, 1.0), 38, 6 - 9 * v)
    svit("klic", (-1.6, -2.0, 1.2), (0, .5, 1.), 40, "#FFF0DC", 1.)


def z_svah2(t, u, d):
    """Na svahu mezi stromy: dva zachránění sedí vzadu, Arny vyhrabe třetího."""
    zapni("svah", "svah_les", "louka_hrudy")
    nalada("slunce")
    stin(-.8)
    X, Y = .0, .30
    g = zem_s(X, Y)
    v = ease(min(1, max(0, u - 1.35) / .6))
    A.poza((X + .52, Y + .12, zem_s(X + .52, Y + .12)), -48, mer=AM, **{**hrabe(t, 3.2, pit=.05), "look": (X, Y - .3, g + .1 + .35 * v)}, tlama=.35)
    vlast(A, snih=.55)
    OD.set(t, (X + .18, Y - .10, g + .04), (.9, .5, .8), 1.8, zem=g, rozptyl=.5, do=40.0)
    M3.poza(hip=(X - .12, Y + .12, g - 1.02 + .72 * v), yaw=12, bend=8 + 8 * v, L=(X + .16, Y - .34, g - .30 + .37 * v), R=(X - .52, Y - .22, g - .30 + .37 * v), Ld=(.1, -.9, -.2), Rd=(-.2, -.9, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), fL=(X, Y, g - 1.75, 0, 0), fR=(X - .2, Y, g - 1.75, 0, 0), look=(X + .1, Y - 3, g + .9), hlava=(0, -14 * v), snih=.9, Pusa=.75 * v, Udiv=.4 * v, Mrk=1 - v)
    for M, x, y, yaw, f in ((PAN, -.58, 2.0, 18, 0.), (M2, .86, 2.7, -16, 1.3)):
        z0 = zem_s(x, y)
        b = 2.2 * sin(t * 3.4 + f)
        M.poza(**{**stoj("H", x, y, yaw), "hip": (x, y, z0 + .17), "bend": 8 + b, "pitch": -4, "fL": (*tel(x, y, yaw, (.20, -.62, 0))[:2], z0 + .10, yaw + 12, -20), "fR": (*tel(x, y, yaw, (-.20, -.58, 0))[:2], z0 + .10, yaw - 14, -20), "kolena": tuple(Rz(yaw) @ V((0, -.5, 1))),
                  "L": (*tel(x, y, yaw, (.30, -.02, 0))[:2], z0 + .09), "R": (*tel(x, y, yaw, (-.12, -.27, 0))[:2], z0 + .52), "Ld": tuple(Rz(yaw) @ V((.5, -.8, -.2))), "Rd": tuple(Rz(yaw) @ V((.9, .1, .3))), "Lp": (0, 0, -1), "Rp": tuple(Rz(yaw) @ V((0, 1, 0))), "look": (X, Y, g + .5)}, cepice=M is not PAN, snih=.6, Smutek=.5, Pusa=.25 + .1 * sin(t * 3.4 + f))
    kamera((-.30 + .10 * u, -3.9, 1.05), (.13, 1.1, .78), 34, 2)
    svit("klic", (-1.5, -2.0, 1.8), (0, .5, .5), 45, "#FFE9CC", 1.2)
    snezi(t, (0, 0, 1.0), (4, 5, 3), 140, vitr=(-.3, .1, -.5), vel=.8)


def z_shora(t, u, d):
    """Pohled shora: stopy a kopání ze všech stran."""
    zapni("louka", "louka_hrudy", "stopy")
    nalada("slunce")
    A.poza((.10, .52, zem_l(.1, .52)), 8, mer=AM, **hrabe(t, 3.2, pit=.05))
    vlast(A, snih=.45)
    OD.set(t, (.12, .15, .05), (.1, .9, .7), 1.8, zem=0, rozptyl=.6)
    PAN.poza(**hrabani_rukama(-.80, -.25, 66, t, zem_l(-.8, -.3)), snih=.4, cepice=True)
    M2.poza(**hrabani_rukama(.80, -.50, -58, t + .2, zem_l(.8, -.5)), snih=.4)
    q = {**na_zemi(jdi("H", 1.9 * min(1, u / .95), lambda e: (1.62 - .52 * e, 2.9 - .86 * e, -31), delka=1.5, zdvih=.14, mach=.28), zem_l), "bend": 16}
    kl, w = hrabani_rukama(.66, 1.28, -44, t + .35, zem_l(.6, 1.3)), ease(min(1, max(0, (u - .74) / .42)))
    M3.poza(**{j: k(w, (0., q.get(j, kl.get(j)), "l"), (1., kl.get(j, q.get(j)), "l")) for j in {**q, **kl}}, snih=.4)        # dojde a plynule si klekne
    OD2.set(t, (-.35, -.15, .05), (-.5, .6, .7), 1.4, zem=0, rozptyl=.6)
    kamera((.0, -1.9, 6.6 - .25 * u), (.0, .22, .2), 37, -3 + 3 * u)
    snezi(t, (0, 0, 3.4), (4, 4, 4), 260, vitr=(-.3, .1, -.8), vel=1.)


def z_detail(t, u, d):
    """Zblízka: ustaraný Arny hrabe, za ním klečí muži."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-1.0)
    A.poza((0, .34, zem_l(0, .34)), 6, mer=AM, **{**hrabe(t, 3.3, pit=.05), "look": (.10 * sin(t * 2.3), -1.6, .18 + .10 * sin(t * 3.1)), "usi": (30 + 5 * sin(t * 9), 8)}, tlama=.30 + .20 * max(0, sin(t * 5)))
    vlast(A, snih=.55)
    PAN.poza(**hrabani_rukama(-.62, 1.55, 14, t, zem_l(-.6, 1.5), look=(-.3, .7, .2)), snih=.4, cepice=True, Smutek=.6)
    M2.poza(**hrabani_rukama(.74, 1.75, -16, t + .2, zem_l(.7, 1.7), look=(.4, .8, .2)), snih=.4, Smutek=.6)
    OD.set(t, (0, -.04, .04), (0, .7, .8), 1.9, zem=0, rozptyl=.6)
    r1 = 13 if u < 1. else -11
    kamera((.34 - .06 * u, -1.28, .30) if u < 1. else (-.42 + .05 * u, -1.02, .40), (.02, .05, .43), 33, r1)
    svit("klic", (-1.3, -1.6, 1.1), (0, .1, .4), 20, "#FFEBD2", .9)
    svit("doplnek", (-.1, -1.2, .35), (.0, 1.6, 1.0), 70, "#FFE8CC", 1.2)
    dech(t, A.bod("hlava", (0, -.30, .33)), (0, -.8, .4), .7, .22, .05)
    snezi(t, (0, 0, .8), (3, 4, 2.4), 200, vitr=(-.3, .1, -.5), vel=.8)


def z_obeti(t, u, d):
    """Všichni čtyři: hromadné objetí s Arnym uprostřed."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    stin(-1.4)
    s = 1.5 * sin(t * 7)
    A.poza((0, .30, zem_l(0, .3) + .02), 0, mer=AM, **{**SED, "hl": (0, -8, 5 * sin(t * 5)), "usi": (14, 4), "tlama": .30}, vicka=.95)
    vlast(A, snih=.30)
    g = zem_l(0, .6)
    PAN.poza(**{**KLEK(.0, 1.02, 0, g), "bend": 20, "hip": (0, 1.02, g + .60), "L": (.17, .42, g + .52), "R": (-.17, .42, g + .52), "Ld": (-.9, -.35, -.2), "Rd": (.9, -.35, -.2), "Lp": (0, 1, .1), "Rp": (0, 1, .1), "tilt": 6 + s, "look": (0, -1.6, g + .7)}, cepice=False, snih=.3, Usmev=1., Mrk=.9)
    M2.poza(**{**KLEK(-.50, .72, 30, g), "bend": 18, "L": (-.13, .30, g + .62), "R": (-.24, .10, g + .33), "Ld": (.9, -.2, .1), "Rd": (.9, .1, .1), "Lp": (0, 1, 0), "Rp": (0, 1, .2), "tilt": 12 + s, "look": (.05, -1.6, g + .62)}, snih=.3, Usmev=1., Mrk=.4)
    M3.poza(**{**KLEK(.52, .72, -30, g), "bend": 18, "R": (.13, .30, g + .62), "L": (.24, .10, g + .33), "Rd": (-.9, -.2, .1), "Ld": (-.9, .1, .1), "Rp": (0, 1, 0), "Lp": (0, 1, .2), "tilt": -12 - s, "look": (-.05, -1.6, g + .62)}, snih=.3, Usmev=1., Mrk=.3)
    M4.poza(**{**KLEK(.40, 1.62, -8, g), "bend": 10, "hip": (.40, 1.62, g + .86), "R": (.14, 1.12, g + 1.12), "Rd": (-.8, -.5, -.2), "look": (.1, -2., g + .9)}, snih=.3, Usmev=.9)
    kamera((0, -2.95 + .20 * u, .98), (0, .5, .86), 35)
    svit("klic", (-1.3, -2.2, 1.7), (0, .5, .6), 48, "#FFE3BE", 1.2)
    snezi(t, (0, 0, 1.0), (4, 5, 3), 160, vitr=(-.3, .1, -.5), vel=.8)


def z_dech(t, u, d):
    """Zelený kabát: ruka na hrudi, úlevný výdech."""
    zapni("louka", "louka_hrudy")
    nalada("slunce")
    b = sin(u * 5.2)
    q = stoj("H", 0, 0, 14)
    dz = zem_l(0, 0)
    M3.poza(**{**na_zemi(q, zem_l), "bend": -3 - 2.5 * b, "ramena": 4 + 4 * b, "L": (.02, -.235, dz + 1.24 + .012 * b), "Ld": (-.95, .05, .25), "Lp": (.1, 1, 0), "hlava": (-6, -13 - 3 * b), "tilt": -4}, snih=.45, Usmev=.6, Mrk=.75 + .25 * sin(u * 3), Pusa=.25 + .2 * max(0, -b))
    kamera((.12, -1.72 + .05 * u, 1.44), (0, 0, 1.43), 33, -2)
    svit("klic", (-1.2, -1.5, 2.1), (0, 0, 1.4), 26, "#FFE3BE", 1.)
    dech(t, M3.bod("head", (0, -.19, 1.60)), (.35, -.7, .5), .9, .42, .09, 45.9)
    snezi(t, (0, 0, 1.4), (3, 4, 2.4), 160, vitr=(-.3, .1, -.5), vel=.8)


ZLATE = dict(sl=("#FFD7A0", 4.4, 1.6, -72, 20), okoli=("#8DB0EC", .95), ob=("#A9C6EE", "#3E74C8", -.02, .45), mlha=("#C9D6EE", 300., .8))


def z_hlazeni(t, u, d):
    """Pán klečí, hladí Arnyho a pak se dotknou čely."""
    zapni("louka")
    nalada("slunce", **ZLATE)
    v = ease(min(1, max(0, u - 1.15) / .75))
    g = zem_l(0, .3)
    hl = (.5 - .5 * cos(u * 5.4)) * (1 - v)
    A.poza((-.30, .30, g), 80, mer=AM, **{**SED, "hrbet": 30, "krk": (0, -10 + 6 * v, 0), "hl": (0, -8 + 10 * v, 7 * hl), "usi": (10 + 14 * max(v, hl), 4), "ocas_b": (55, 24 + 5 * sin(t * 2))}, vicka=min(1, .30 + .5 * hl + .7 * v), tlama=.05)
    vlast(A, snih=.12)
    teme, tyl, hrud = A.bod("hlava", (0, -.245, .545)), A.bod("krk2", (0, -.160, .420)), A.bod("hrud", (0, -.17, .27))
    q = {**KLEK(.52, .34, -84, g), "hip": (.52, .34, g + .47), "bend": 24 + 40 * v, "hlava": (0, 12 - 2 * v), "tilt": 0, "pest": (20, 14),
         "R": tuple(teme.lerp(tyl, hl * .8 + .9 * v) + V((.10, .05, .035))), "Rd": (-.95, -.10, .10 - .55 * hl - .5 * v), "Rp": (-.15, -.1, -1),
         "L": tuple(hrud + V((.10, -.09, .0))), "Ld": (-.95, .12, .12), "Lp": (-.1, 1, .1)}
    for _ in range(3):                                         # čelo k čelu: posune pánev přesně o zbývající kousek
        PAN.poza(**q, cepice=False, snih=.10, Usmev=.75, Mrk=.30 + .70 * v, Smutek=.2)
        dd = A.bod("hlava", (0, -.318, .506)) - PAN.bod("head", (0, -.125, 1.735))
        q["hip"] = tuple(V(q["hip"]) + V((dd.x, dd.y * .8, max(-.05, dd.z))) * v)
    kamera((.10, -3.20 + .45 * ease(u / d), .86), (.11, .32, .755), 28.5 - 2 * ease(u / d))
    svit("klic", (-.5, -2.2, 1.3), (.1, .3, .7), 34, "#FFDDB0", 1.2)
    snezi(t, (0, .2, .8), (3, 4, 2.4), 170, vitr=(-.2, .1, -.42), vel=.9)


def z_socha(t, u, d):
    """Dnes: bronzový Arny na balvanu, kamera couvá, zleva kouká turista."""
    zapni("louka", "socha")
    nalada("slunce", sl=("#FFF3E2", 3.9, 1.0, -128, 40))
    SOCHA.poza((0, .02, .905), 16, mer=1.75, **{**SED, "hl": (4, -4, 0), "ocas_b": (55, 24)}, tlama=0.)
    vlast(SOCHA, snih=0, snura=1)
    v = ease(min(1, max(0, u - .7) / 2.6))
    stoj_ = stoj("H", -.36, -2.55, 176)
    TUR.poza(**{**na_zemi(stoj_, zem_l), "look": (0, 0, 1.55), "L": tuple(tel(-.36, -2.55, 176, (.24, -.10, .95))), "bend": 1}, snih=.05)
    kamera((.34 - .14 * v, -2.05 - 3.25 * v, 1.62 - .02 * v), (.02, 0, 1.42 - .06 * v), 31 + 5 * v)
    svit("kontura", (1.6, 1.3, 2.4), (0, 0, 1.3), 60, "#FFE7C0", .8)
    snezi(t, (0, -.8, 1.5), (4, 5, 3), 200, vitr=(-.2, .1, -.42), vel=.9)


# ============================================================================ konec: ten nejmenší
def z_stodola2(t, u, d):
    """Pán si prohlédne velká koťata a pak zvedne to nejmenší."""
    zapni("stodola")
    stodola_svetla()
    v = ease(min(1, max(0, u - .85) / .30))                    # ruce sjedou, chytí a zvednou
    w = ease(min(1, max(0, u - 1.18) / .62))
    z = .345 + .40 * w
    kotata(t, (0, 1, 2, 3), pohled=lambda i: k(u, (.62, (.5 * sin(t * 1.1 + i * 1.7), -2.6, .80 + .12 * sin(t * 1.5 + i))), (1.05, (0, -.5, .75 + .5 * w))), posun=-.02)
    malicky(t, z=z, look=(.04 * sin(t * 2), -2, .9 + .5 * w), tlama=.15 + .3 * w, **({} if w < .02 else dict(nohy={"P.L": (.060, -.150, -.03, 40), "P.R": (-.060, -.150, -.03, 40), "Z.L": (.060, -.020, -.10, 50), "Z.R": (-.060, -.020, -.10, 50)}, ocas=(-60, 6))))
    leva, prava = (-.32, .30, .62), (.32, .30, .62)
    ruce = {}
    for j, sg in (("L", 1), ("R", -1)):
        ruce[j] = k(v, (0., (sg * .30, .84, .62)), (.5, (sg * .24, .66, .66)), (1., (sg * .155, .47, z + .15)))
        ruce[j + "d"] = k(v, (0., (-sg * .2, -.9, -.2)), (1., (-sg * .45, -.85, .05)))
        ruce[j + "p"] = k(v, (0., (0., -.1, -1.)), (1., (-sg * .9, .2, .0)))
    PAN.poza(hip=(.0, 1.12, .60 + .06 * w), yaw=0, bend=26 + 4 * v - 16 * w, look=k(u, (.10, leva), (.34, prava), (.52, prava), (.76, (0, .30, z + .1))), tilt=k(u, (.10, 7.), (.34, -7.), (.52, -7.), (.76, 0.)), **ruce, pest=(22, 22), fL=(.14, 1.5, .1, 0, 0), fR=(-.14, 1.5, .1, 0, 0), cepice=False, snih=0, Usmev=.9)
    kamera((.03 * sin(u), -1.62 + .02 * u, .82 + .12 * w), (.0, .36, .66 + .16 * w), 38 - 2 * w)


def z_smich(t, u, d):
    """Pán se směje a drží Arnyho za tlapky na zadních."""
    zapni("louka")
    nalada("slunce", **ZLATE)
    g = zem_l(0, .3)
    k_ = 4 * sin(u * 9)
    X = .15
    A.poza((X, .10, g + .10), -4, mer=AM, **{**dict(panev=(0, .0, .06), panev_r=(-74, 0, 0), hrbet=-6, krk=(0, 40, 0), nohy={"Z.L": (.060, .02, -.08), "Z.R": (-.060, .02, -.08), "P.L": (.195, -.02, .47 + .01 * k_, -60), "P.R": (-.195, -.02, .47 - .01 * k_, -60)}, ocas=(-20, 8), ocas_b=(20 * sin(t * 8), 6 * sin(t * 8 - .6)))}, look=(-.05, -3, .95), tlama=.65, usi=(4, 4), vicka=.15)
    vlast(A, snih=.15)
    PAN.poza(**{**KLEK(-.17, .52, 10, g), "bend": 6, "L": (X + .24, .19, g + .73 + .012 * k_), "R": (X - .30, .14, g + .73 - .012 * k_), "Ld": (.3, -.7, .5), "Rd": (.1, -.7, .5), "Lp": (-1, 0, 0), "Rp": (1, 0, 0), "hlava": (-6, -6 - k_), "tilt": 12 + k_, "pest": (34, 34)}, cepice=False, snih=.1, Usmev=1., Mrk=.75, Pusa=.35 + .15 * sin(u * 18), Zuby=.6)
    kamera((.02, -2.75 + .20 * u, 1.10), (.0, .3, .86), 31)
    svit("klic", (-1.1, -2.1, 1.7), (0, .4, .9), 42, "#FFDDB0", 1.2)
    snezi(t, (0, .2, .9), (3, 4, 2.4), 170, vitr=(-.2, .1, -.42), vel=.9)


def z_skok3(t, u, d):
    """Skok rovnou do kamery, pán se vzadu směje."""
    zapni("louka")
    nalada("slunce", **ZLATE)
    v = min(1, u / .95)
    y, h = 2.7 - 3.55 * v, .60 * 4 * v * (1 - v) * (1 - .1 * v) + .34 * v * v
    A.poza((.02, y, zem_l(0, y) + h), 0, mer=AM, **{**SKOK, "pitch": -20 + 30 * v, "look": (.05, -3, .62), "ocas": (40 + 14 * sin(u * 9), 8), "tlama": .9})
    vlast(A, snih=.12)
    q = stoj("H", -.34, 4.3, 6)
    PAN.poza(**{**na_zemi(q, zem_l), "L": tuple(tel(-.34, 4.3, 6, (.52, -.20, 1.72 + .05 * sin(u * 14)))), "R": tuple(tel(-.34, 4.3, 6, (-.52, -.20, 1.72 - .05 * sin(u * 14)))), "Ld": (.2, 0, 1), "Rd": (-.2, 0, 1), "look": (0, -2, 1.0), "pest": (4, 4)}, snih=.1, Usmev=1., Pusa=.5, Mrk=.4)
    OD.set(t, (0, 2.7, .05), (0, .3, 1), 2.4, zem=0, rozptyl=.9, do=57.15)
    obl = A.bod("hlava", (0, -.34, .47))                       # kamera drží obličej, na konci vyplní obraz
    kamera((.04, -1.75, .60 + .18 * v * v), V((0, 1.5, .82)).lerp(obl, v ** 1.5), 37)
    svit("klic", (-1.5, -1.6, 1.6), (0, .3, .7), 40, "#FFDDB0", 1.)
    snezi(t, (0, 1.0, .9), (4, 5, 3), 260, vitr=(-.2, .1, -.42), vel=.9)
