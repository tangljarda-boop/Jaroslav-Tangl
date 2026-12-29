"""
Svět filmu „Ujíždí mi autobus!“: ulice na kraji Prahy brzo ráno, otočka autobusů a předsíň u Kuby.
Osy: silnice vede podél Y, náš autobus jede k −Y (tam svítá a je vidět Praha) v pruhu x = −1.75; zastávka a Kubův dům na straně −X,
pekárna s neony na straně +X, otočka kolem bodu OT. Domy, mlha a PBR povrchy jsou z bus_domy, stromky a kužely světla z taxi_ulice.
"""
from bus_domy import *            # noqa: F403 – jadro3d, stavebnice, mlha, povrchy a domy

RR = random.Random(12)
PRUH, OT, ROT = 1.75, V((0, -58, 0)), 8.7                      # osa pruhu, střed otočky, poloměr jízdy po otočce
XZ, YZ = -5.35, 0.                                             # zastávka: lavička
XD, YD = -8.8, 9.9                                             # dveře Kubova domu
XP, YP = 7.7, 3.2                                              # pekárna: průčelí a střed
SLUNCE = V((.055, -1, .165)).normalized()                      # odkud svítí ranní slunce (výška 9°)
SVET, KOMINY = {}, []                                          # skupina → objekty; odkud se kouří


# ============================================================================ 2–4 barvy a materiály
ASF, ASF2 = pbr("b_asfalt", "#3B4359", "asfalt", 2.4, 1.6, (.30, .66), .15, kaluze=(.42, .52, .60)), pbr("b_asfalt2", "#2A3042", "asfalt", 1.5, 1.2, (.42, .75), .1)
OBR, CHO, BRE = pbr("b_obrubnik", "#A3ACC4", "beton", 1.3, 1.2, (.5, .9), .2), pbr("b_chodnik", "#8E97B2", "dlazba", 1.7, 1.4, (.28, .72), .25, kaluze=(.8, .60, .67)), pbr("b_brecka", "#A9B6D2", "snih", 1.1, 1.3, (.22, .6), .1, kon=.6)
BIL, ZLU, CER = sm("b_cara", "#DDE4F2", .6), sm("b_zluta", "#F2B632", .6), sm("b_cerna", "#141826", .5)
DRE, DRE2, PLO = pbr("b_drevo", "#B07A48", "prkna", 1.0, 1., (.5, .9), .4), pbr("b_drevo2", "#8A5932", "prkna", 1.0, 1., (.5, .9), .4), sm("b_plot", "#E8E2D2", .8)
KOV2, SKLO, MOD, CRV = sm("b_kov2", "#6E7C98", .35, .5), sklo("b_sklo", "#9CC4FF", .10, .06), sm("b_modra", "#1F5BC4", .5), sm("b_cervena", "#D43A34", .5)
ZDP, ZDP2 = pbr("b_zed", "#41578A", "omitka", 2.6, 1.3, (.7, 1.), .1), pbr("b_zed2", "#31457A", "omitka", 2.6, 1.3, (.7, 1.), .1)
TEP, TEP2, LAM, STU = sm("b_tepla", "#FFC67C", em=1.5), sm("b_tepla2", "#FFE1AC", em=2.2), sm("b_lampa", "#FFD9A0", em=14), sm("b_studena", "#DDF0FF", em=3.2)
N_AZ, N_RU, N_OR, N_ZL, N_ZE = (sm("n_" + j, c, em=e) for j, c, e in (("azur", "#1FE4FF", 5), ("ruzova", "#FF3F9E", 5.5), ("oranz", "#FF7A2E", 6), ("zluta", "#FFD65A", 5), ("zelena", "#4DFFA0", 4.5)))
CHL = [sm(f"b_chleba{i}", c, .7) for i, c in enumerate(("#C9813A", "#E3A857", "#9C5B2A"))]


def hot(sk, o, bevel=0, M=None, stin=True):
    if isinstance(o, Obj):
        o = o.done(bevel)
    if M is not None:
        o.data.transform(M)
    uvm(o).visible_shadow = stin
    SVET.setdefault(sk, []).append(o)
    return o


# ============================================================================ 1 země, silnice, chodníky
def sum2(x, y):
    return .5 * math.sin(x * 1.3 + y * .7) + .3 * math.sin(x * 2.9 - y * 1.9 + 1) + .2 * math.sin(x * 5.3 + y * 4.1 + 2)


from bus_provoz import PRECHODY            # noqa: E402
MEZERY = {-1: ((-9.6, -6.0), (-7.5, 7.5), (8.4, 11.4)), 1: ((-12.8, -6.0), (-1.6, 8.2))}      # kde je v závěji průchod


def vyska(x, y):
    sg, a = (1 if x > 0 else -1), abs(x)
    kopec = max(0, (a - 15) / 40) ** 1.5 * 7 + max(0, (y - 62) / 35) ** 1.5 * 6
    r_ = (V((x, y, 0)) - OT).length
    if y < -44.5 or a > 6.2:
        z = .17 + .07 * sum2(x * .8, y * .8) + kopec
        if x < 0 and a < 9.5:                                  # rovná cestička ke Kubovým dveřím
            z += (.12 - z) * max(0, min(1, (1.9 - abs(y - YD)) / .8))
        return z if r_ > 12.9 or y > -40 else -.08 + .25 * max(0, (r_ - 12.3) / .6) if r_ > 12.3 else -.08
    z = .13
    if 3.7 < a < 4.5:                                          # hrnutá závěj na kraji chodníku
        d = min(max(p - y, y - q) for p, q in MEZERY[sg])
        z += max(0, min(1, d / .7)) * (.34 - 1.1 * abs(a - 4.05)) * (.75 + .25 * sum2(x, y * 1.7))
    return z


def zeme():
    o = Obj("Zeme")
    X = [3.52, 3.70, 3.9, 4.08, 4.28, 4.55, 5.85, 6.25, 7.6, 9.6, 12.5, 16, 21, 28, 38, 52, 70]
    Y = [-105, -92, -82, *(-75 + 1.5 * i for i in range(20)), *(-45 + 1.15 * i for i in range(73)), *(40 + 3.2 * i for i in range(8)), 70, 80, 92, 108]
    for sg in (-1, 1):
        for i in range(len(Y) - 1):
            for j in range(len(X) - 1):
                q = [(sg * x, y, vyska(sg * x, y)) for x, y in ((X[j], Y[i]), (X[j + 1], Y[i]), (X[j + 1], Y[i + 1]), (X[j], Y[i + 1]))][::sg]
                ym = (Y[i] + Y[i + 1]) / 2
                cisto = ym > -45 and (X[j] == 4.55 or X[j] in (3.70, 3.9, 4.08, 4.28) and any(a < ym < b for a, b in MEZERY[sg]))
                m = (OBR,) if j == 0 and ym > -45 else (CHO,) if cisto else SN
                o.poly(q[:3], m[(i * 7 + j * 3) % len(m)]).poly([q[0], q[2], q[3]], m[(i * 5 + j * 3 + 1) % len(m)])
    for y0, y1 in ((-105, -44.5),):                            # pod otočkou a za ní
        for i in range(40):
            for j in range(5):
                a, b = y0 + (y1 - y0) * i / 40, y0 + (y1 - y0) * (i + 1) / 40
                q = [(-3.52 + 1.408 * jj, yy, vyska(-3.52 + 1.408 * jj + .001, yy)) for jj, yy in ((j, a), (j + 1, a), (j + 1, b), (j, b))]
                o.poly(q[:3], SN[(i + j) % 3]).poly([q[0], q[2], q[3]], SN[(i * 3 + j) % 3])
    hot("ulice", o)
    s = Obj("Silnice")
    for i in range(36):
        s.poly([(-3.54, -47.5 + 4 * i, 0), (3.54, -47.5 + 4 * i, 0), (3.54, -43.5 + 4 * i, 0), (-3.54, -43.5 + 4 * i, 0)], ASF)
    K = 56
    kr = lambda r_, i, z: (OT.x + r_ * math.cos(2 * math.pi * i / K), OT.y + r_ * math.sin(2 * math.pi * i / K), z)
    for i in range(K):
        s.poly([kr(5.2, i, .003), kr(12.35, i, .003), kr(12.35, i + 1, .003), kr(5.2, i + 1, .003)], ASF)
        s.poly([kr(5.2, i, .003), kr(5.2, i + 1, .003), kr(5.05, i + 1, .16), kr(5.05, i, .16)], OBR)
        for r0, r1, z0, z1 in ((5.05, 3.6, .16, .34), (3.6, 1.9, .34, .52), (1.9, .01, .52, .60)):
            s.poly([kr(r0, i, z0), kr(r0, i + 1, z0), kr(r1, i + 1, z1), kr(r1, i, z1)], SN[(i * 3 + int(r0)) % 3])
    for i in range(34):                                        # dělicí čára
        y = -43 + 3.4 * i
        if any(y + 1.7 > a - 1.4 and y < b + 1.4 for a, b in PRECHODY):
            continue
        s.poly([(-.07, y, .004), (.07, y, .004), (.07, y + 1.7, .004), (-.07, y + 1.7, .004)], BIL)
    pruh = lambda x0, x1, y0, y1, m=BIL: s.poly([(x0, y0, .005), (x1, y0, .005), (x1, y1, .005), (x0, y1, .005)], m)
    for a, b in PRECHODY:
        for i in range(7):
            pruh(-3.31 + i, -2.79 + i, a, b)
        pruh(-3.35, -.12, b + .95, b + 1.25), pruh(.12, 3.35, a - 1.25, a - .95)      # čáry, před kterými auta zastaví
        for y0, y1 in ((b + 1.25, b + 2.9), (a - 2.9, a - 1.25)):
            pruh(-.07, .07, y0, y1)
    P = [(-3.3 if i % 2 else -2.35, -3.4 + .93 * i) for i in range(9)]         # žlutá cikcak čára zastávky
    for (a, b), (c, d) in zip(P, P[1:]):
        s.poly([(a, b - .07, .005), (c, d - .07, .005), (c, d + .07, .005), (a, b + .07, .005)], ZLU)
    for x0, sir, vyn in ((-3.40, .42, ((-7.2, 8.0),)), (3.40, .42, ((4.6, 8.0), (-12.6, -6.2)))):      # rozježděná břečka u krajů
        P, w = [], [.5, .5]
        for i in range(250):
            y = -45.5 + .43 * i
            ven = max(0, min(1, min(abs(y + 7.9) - 1.7, *(max(a - y, y - b) for a, b in vyn), 1)))      # k přechodu a nápisům se zužuje
            w = [max(.0, min(1., v + RR.uniform(-.30, .30))) for v in w]
            P.append((y, x0 + .08 * sum2(y * .6, x0), *(sir * v * ven * (.45 + .55 * max(0, sum2(y * .33 + 3 * x0, k_))) for k_, v in enumerate(w)), .006 + .016 * ven * RR.random()))
        for (y0, c0, a0, b0, h0), (y1, c1, a1, b1, h1) in zip(P, P[1:]):
            for k_, u0, u1 in ((-1, a0, a1), (1, b0, b1)):
                if u0 + u1 > .02:
                    s.poly([(c0, y0, h0), (c0 + k_ * u0, y0, .0035), (c1 + k_ * u1, y1, .0035), (c1, y1, h1)][::-k_], BRE)
    for x, y, a, b in ((-2.5, 11.5, 1.1, 2.6), (1.2, -14.5, 1.5, 1.9), (2.4, 5.4, .9, 3.1), (-1.0, -24., 1.6, 2.2), (1.9, -33., 1.2, 2.8), (-2.3, 24., 1.4, 2.0)):      # záplaty
        s.poly([(x - a / 2, y - b / 2, .0025), (x + a / 2, y - b / 2, .0025), (x + a / 2, y + b / 2, .0025), (x - a / 2, y + b / 2, .0025)], ASF2)
    for x, y in ((-.9, 9.6), (.95, -17.6), (-.85, -30.)):      # poklopy kanálů
        s.cyl((x, y, -.02), (x, y, .006), .36, .36, KOV2, 14).cyl((x, y, .004), (x, y, .009), .29, .29, ASF2, 14)
        for i in range(-2, 3):
            s.box((x, y + .10 * i, .010), (.40, .035, .006), KOV2)
    for x, y in ((-3.30, 8.8), (3.30, -1.8), (-3.30, -19.), (3.30, 16.)):      # mříže u obrubníku
        s.box((x, y, .001), (.34, .50, .008), CER)
        for i in range(5):
            s.box((x, y - .19 + .095 * i, .006), (.32, .035, .012), KOV2)
    text(s, "BUS", 1.05, T(-2.83, -4.1, .006) @ R4(180), ZLU)
    hot("ulice", s)


# ============================================================================ vybavení ulice
LAMPY = [(-4.02, 15.2, 1), (4.02, 27., -1), (4.02, -3.4, -1), (-4.02, -12.5, 1), (4.02, -22., -1), (-4.02, -32., 1), (4.02, -42., -1), (-4.02, 38., 1), (-9.6, -66.5, 1), (9.8, -70., -1)]


def lampa_ul(o, x, y, sg):
    """Pouliční lampa přes silnici: sloup, rameno, hlava se svítící deskou."""
    o.cyl((x, y, 0), (x, y, .9), .085, .07, KOV2, 8).cyl((x, y, .9), (x, y, 5.5), .055, .042, KOV2, 8).cyl((x, y, 5.45), (x + sg * 1.25, y, 5.86), .034, .028, KOV2, 6)
    o.box((x + sg * 1.42, y, 5.87), (.62, .24, .09), KOV2, ry=-sg * 4).box((x + sg * 1.44, y, 5.815), (.48, .17, .03), LAM, ry=-sg * 4).box((x + sg * 1.42, y, 5.935), (.60, .22, .05), SN[0], ry=-sg * 4)


def strom(o, x, y, v, s=0):
    """Holý strom se sněhem na větvích (jako v nočním parku stavba_mista)."""
    rr = random.Random(s)
    o.cyl((x, y, -.1), (x + .05 * v, y, v * .45), .055 * v, .038 * v, KMEN, 7)

    def vetev(p, d, l, r_, n):
        q = p + d * l
        o.cyl(p, q, r_, r_ * .6, KMEN, 5)
        if abs(d.z) < .85 and r_ > .012:
            o.cyl(p + V((0, 0, r_)), q + V((0, 0, r_ * .9)), r_ * .8, r_ * .5, SN[0], 4)
        for _ in range((0, 2, 3)[n]):
            w = rr.uniform(0, 6.28)
            vetev(q, (d + V((math.cos(w), math.sin(w), rr.uniform(.05, .5))) * .75).normalized(), l * rr.uniform(.6, .8), r_ * .55, n - 1)
    for i in range(4):
        w = i * 1.57 + rr.uniform(-.3, .3)
        vetev(V((x + .05 * v, y, v * (.36 + .025 * i))), V((math.cos(w), math.sin(w), .9)).normalized(), v * .24, .024 * v, 2)


def plot(o, x, a, b, m=PLO, v=.92):
    n = round((b - a) / .27)
    for i in range(n):
        y = a + (b - a) * (i + .5) / n
        o.box((x, y, .15 + v / 2), (.035, .13, v), m).box((x, y, .17 + v), (.06, .15, .05), SN[0])
    for z in (.36, .82):
        o.box((x - .03, (a + b) / 2, z), (.04, b - a, .07), m)
    for y in (a, b):
        o.box((x, y, .62), (.10, .10, 1.16), m).box((x, y, 1.24), (.16, .16, .09), SN[0])


def snehulak(o, x, y, yaw=0):
    M = lambda dx, dy, z: tuple(tel(x, y, yaw, (dx, dy, z)))
    for z, r_ in ((.45, .42), (1.04, .31), (1.50, .225)):
        o.ball(M(0, 0, z), (r_, r_, r_ * .92), SN[0])
    o.cyl(M(0, -.20, 1.50), M(0, -.50, 1.47), .038, .004, sm("b_mrkev", "#F07A2B"), 6).cyl(M(0, 0, 1.67), M(0, 0, 1.71), .26, .26, CER, 8).cyl(M(0, 0, 1.71), M(0, 0, 1.98), .17, .16, CER, 8).cyl(M(0, 0, 1.72), M(0, 0, 1.78), .175, .175, CRV, 8)
    for a in (-.08, .08):
        o.ball(M(a, -.205, 1.56), (.028,) * 3, CER, 1)
    for i in range(5):
        o.ball(M(-.08 + .04 * i, -.215, 1.40 - .02 * math.cos((i - 2) * .8)), (.014,) * 3, CER, 1)
    for s in (-1, 1):
        o.cyl(M(s * .28, 0, 1.10), M(s * .66, -.05, 1.38), .018, .012, KMEN, 5)
    o.cyl(M(0, 0, 1.25), M(0, 0, 1.33), .25, .24, CRV, 10).box(M(.12, -.24, 1.12), (.09, .04, .30), CRV, rz=yaw)


def cedule(o, x, y, yaw, tvar, v=2.35):
    """Dopravní značka: sloupek a svítivá tabule natočená podle yaw (0 = líc k −Y)."""
    o.cyl((x, y, 0), (x, y, v + .35), .03, .03, KOV2, 6)
    M = T(x, y, v) @ R4(yaw) @ T(0, -.04, 0)
    pl = lambda P, m, d=0: o.poly([M @ V((a, -d, b)) for a, b in P], m)
    if tvar == "zastavka":
        o.box((x, y, v), (.52, .05, .52), ZLU, rz=yaw), pl([(-.21, -.21), (.21, -.21), (.21, .21), (-.21, .21)], MOD, .002)
        pl([(-.12, -.08), (.12, -.08), (.12, .11), (.09, .14), (-.09, .14), (-.12, .11)], BIL, .004), pl([(-.09, .01), (.09, .01), (.09, .09), (-.09, .09)], MOD, .006)
        for s in (-1, 1):
            pl([(s * .075 + a, -.10 + b) for a, b in ((-.025, -.02), (.025, -.02), (.025, .02), (-.025, .02))], BIL, .006)
        o.box((x, y, v - .52), (.50, .05, .30), BIL, rz=yaw), text(o, "123", .24, M @ T(0, -.012, -.52) @ R4(90, "X"), CER)
    elif tvar == "prechod":                                    # přechod pro chodce
        o.box((x, y, v), (.60, .05, .60), MOD, rz=yaw), pl([(-.25, -.22), (.25, -.22), (0, .24)], BIL, .004)
        for a in (-.145, -.065, .015, .095):
            pl([(a, -.205), (a + .045, -.205), (a + .055, -.150), (a + .012, -.150)], CER, .007)
        pl([(-.022, -.045), (.030, -.045), (.040, .055), (-.030, .055)], CER, .007), pl([(.004 + .028 * math.cos(i), .092 + .030 * math.sin(i)) for i in range(6)], CER, .007)
        for a, b in ((-.060, -.020), (.050, .012)):
            pl([(a - .012, -.140), (a + .014, -.140), (b + .016, -.045), (b - .014, -.045)], CER, .007)
    elif tvar == "deti":                                       # pozor, děti
        pl([(-.40, -.30), (.40, -.30), (0, .40)], CRV), pl([(-.29, -.235), (.29, -.235), (0, .27)], BIL, .003)
        for a, h in ((-.075, .20), (.075, .25)):
            pl([(a - .025, -.19), (a + .025, -.19), (a + .035, -.19 + h * .7), (a - .035, -.19 + h * .7)], CER, .006), pl([(a + .04 * math.cos(i), -.19 + h * .92 + .04 * math.sin(i)) for i in range(6)], CER, .006)
    elif tvar == "praha":
        o.box((x, y, v), (1.75, .05, .52), ZLU, rz=yaw), text(o, "PRAHA  12", .30, M @ T(-.08, -.012, 0) @ R4(90, "X"), CER)
        pl([(.60, .10), (.80, 0), (.60, -.10)], CER, .012)
    elif tvar == "otocka":
        o.box((x, y, v), (.72, .05, .72), MOD, rz=yaw)
        P = [(.21 * math.cos(rad(a)), .21 * math.sin(rad(a))) for a in range(60, 361, 25)]
        for (a, b), (c, d) in zip(P, P[1:]):
            pl([(a * .84, b * .84), (a * 1.16, b * 1.16), (c * 1.16, d * 1.16), (c * .84, d * .84)], BIL, .004)
        pl([(.10, .02), (.33, .02), (.215, .17)], BIL, .005)
    a, b = dict(zastavka=(.25, .25), prechod=(.29, .29), praha=(.86, .25), otocka=(.35, .35)).get(tvar, (0, 0))
    pl([(a, -b), (-a, -b), (-a, b), (a, b)] if a else [(.40, -.30), (-.40, -.30), (0, .40)], KOV2, -.068 if a else -.01)      # šedá záda


def domy():
    """Domy po obou stranách; Kubův má otevřené dveře, cestičku a schránku."""
    for x0, yaw, D in ((XD, -90, ((9.0, 7.6, 3.4, 1, 0, True, -.9, dict(otevreno=True, ozdoba=True, svitici=1.)), (-13.5, 7.2, 4.95, 0, 1, True, 0, dict(prkna=True)), (-22.6, 7.6, 3.4, 4, 2, False, 0., dict(vikyr=True, ozdoba=True, sokl=1, velke=True)), (-32., 7.0, 5.0, 3, 1, True, 2, {}),
                                    (20., 7.6, 5.0, 2, 0, False, 2, dict(vikyr=True, ozdoba=True, velke=True)), (29.5, 7.0, 3.3, 5, 2, True, 0, dict(prkna=True, sokl=1)), (39., 7.4, 5.0, 1, 1, False, 2, {}), (49., 7.0, 3.4, 0, 0, True, 1, dict(ozdoba=True)))),
                       (7.95, 90, ((-10.4, 7.0, 5.1, 5, 0, True, 1, dict(prkna=True, ozdoba=True)), (-19.4, 7.6, 3.4, 3, 1, False, 2, dict(vikyr=True)), (-28.8, 7.4, 5.0, 2, 2, True, 0, dict(sokl=1, ozdoba=True, velke=True)), (-38.2, 7.2, 3.4, 1, 0, False, 1, dict(vikyr=True, sokl=2)),
                                    (14., 7.0, 5.0, 0, 1, True, 2, dict(prkna=True)), (23.4, 7.8, 3.4, 2, 2, False, 0., dict(vikyr=True, ozdoba=True, sokl=1, velke=True)), (33., 7.0, 5.0, 3, 2, True, 1, dict(sokl=1)), (42.6, 7.2, 3.4, 4, 1, False, 1, dict(vikyr=True))))):
        for i, (y, w_, h, om, tas, stit, dv, kw) in enumerate(D):
            o, M = dum(f"Dum_{x0 < 0:d}_{i}", w_, h, om, tas, i * 7 + (x0 > 0) * 3 + 2, stit, dv, **kw), T(x0, y, 0) @ R4(yaw)
            KOMINY.append(M @ o.komin)
            hot("ulice", o, M=M)
    o = Obj("Kubovo")
    for i in range(6):                                         # odmetená cestička k brance
        o.box((XD + 1.15 + i * .30, YD + .05 * math.sin(i * 2), .135), (.26, 1.15 + .1 * math.sin(i * 3), .06), CHO)
    o.box((-6.25, YD - 1.25, 1.05), (.24, .30, .34), CRV).box((-6.25, YD - 1.25, 1.25), (.28, .34, .07), SN[0]).cyl((-6.25, YD - 1.25, .1), (-6.25, YD - 1.25, .9), .03, .03, KOV2, 6)
    hot("ulice", o)


def zastavka():
    """Prosklená zastávka: lavička, světlo, plakát „Nezapomněl jsi něco?“, jízdní řád."""
    o, x0, x1, y0, y1 = Obj("Zastavka"), -6.05, -4.55, -1.75, 1.95
    for x, y in ((x0, y0), (x0, y1), (x1 + .12, y0), (x1 + .12, y1)):
        o.box((x, y, 1.27), (.07, .07, 2.3), KOV2)
    o.box(((x0 + x1) / 2 - .05, (y0 + y1) / 2, 2.47), (1.85, 4.05, .09), KOV2).box(((x0 + x1) / 2 - .05, (y0 + y1) / 2, 2.57), (1.78, 3.95, .13), SN[0]).box((x1 + .22, (y0 + y1) / 2, 2.40), (.05, 4.05, .20), MOD)
    text(o, "ZASTÁVKA  U  PEKÁRNY", .125, T(x1 + .248, (y0 + y1) / 2, 2.40) @ R4(90) @ R4(90, "X"), BIL)
    o.box(((x0 + x1) / 2, (y0 + y1) / 2, 2.415), (.14, 2.6, .03), STU)
    for z in (.30, 2.36):
        o.box((x0, (y0 + y1) / 2, z), (.05, y1 - y0, .05), KOV2)
    for dy in (-.60, .60):
        o.box((x0, dy + .1, 1.33), (.04, .04, 2.05), KOV2)
    for z, dx in ((.60, -.14), (.60, .02), (.60, .18), (.92, -.30), (1.06, -.32)):      # lavička
        o.box((XZ + dx, YZ + .1, z), (.13 if z < .7 else .04, 2.1, .045 if z < .7 else .11), DRE)
    for y in (-.75, .1, .95):
        o.box((XZ + .02, y, .36), (.40, .06, .46), KOV2)
    o.box((-5.3, y1 + .02, 1.28), (1.22, .16, 1.94), KOV2).box((-5.3, y1 - .07, 1.30), (1.06, .02, 1.72), sm("b_plakat", "#FF5E8A", em=1.05)).box((-5.3, y1 + .11, 1.30), (1.06, .02, 1.72), bpy.data.materials["b_plakat"])
    M = T(-5.3, y1 - .084, 1.30) @ R4(90, "X")
    for z, tx, v in ((.60, "NEZAPOMNĚL", .150), (.42, "JSI NĚCO?", .165)):
        text(o, tx, v, M @ T(0, z, 0), sm("b_plak_pis", "#FFF6D8", em=1.8))
    text(o, "?", 1.05, M @ T(0, -.22, .001), sm("b_plak_ot", "#FFD93B", em=1.6))
    o.box((x0 + .03, -1.12, 1.45), (.02, .60, .84), BIL).box((x0 + .042, -1.12, 1.74), (.01, .54, .16), MOD)
    for i in range(9):
        o.box((x0 + .045, -1.12, 1.60 - .06 * i), (.006, .48, .018), CER)
    o.cyl((-4.75, y0 - .45, .13), (-4.75, y0 - .45, .95), .17, .20, KOV2, 10).cyl((-4.75, y0 - .45, .95), (-4.75, y0 - .45, 1.02), .21, .19, SN[0], 10)      # koš
    hot("ulice", o)
    s = Obj("Zastavka_skla")
    s.box((x0, (y0 + y1) / 2, 1.33), (.012, y1 - y0 - .08, 1.98), SKLO).box(((x0 + x1) / 2 + .05, y0, 1.33), (x1 - x0 - .05, .012, 1.98), SKLO)
    hot("ulice", s, stin=False)
    z = Obj("Znacky")
    cedule(z, -3.92, -4.9, 0, "zastavka"), cedule(z, -4.0, 13.4, 180, "deti"), cedule(z, 4.0, -18.4, 0, "deti"), cedule(z, -4.7, -36.5, 180, "praha", 2.6), cedule(z, -4.3, -43.2, 180, "otocka")
    for (a, b), y in zip(PRECHODY, (-6.25, 5.10)):
        cedule(z, -3.98, b + .30, 180, "prechod"), cedule(z, 3.98, y, 0, "prechod")
    hot("ulice", z)


# ============================================================================ neony: trubice z křivek
def neon(sk, P, m, r_=.026, zavri=False):
    """Trubice podle bodů ve světě."""
    cu = bpy.data.curves.new("Neon", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r_, 1
    s = cu.splines.new("POLY")
    s.points.add(len(P) - 1)
    for q, p in zip(s.points, P):
        q.co = (*p, 1)
    s.use_cyclic_u = zavri
    cu.materials.append(m)
    o = bpy.data.objects.new("Neon", cu)
    sc.collection.objects.link(o)
    return hot(sk, o, stin=False)


def neon_text(sk, txt, vel, M, m, r_=.017):
    """Obrys písmen z trubic."""
    t = napis("Neon_t", txt, vel, (0, 0, 0), m)
    t.data.fill_mode, t.data.extrude, t.data.bevel_depth, t.data.bevel_resolution, t.data.resolution_u, t.data.space_character = "NONE", 0, r_, 1, 2, 1.12
    t.matrix_world = M
    return hot(sk, t, stin=False)


kruz = lambda cx, cz, a, b, od=0, do=360, n=16: [(cx + a * math.cos(rad(od + (do - od) * i / n)), cz + b * math.sin(rad(od + (do - od) * i / n))) for i in range(n + 1)]
OBRAZ = {}                                                     # neonový obraz na střeše: kocour ↔ palec ↔ bublina


def pekarna():
    F = lambda u, v, z: (XP - v, YP + u, z)
    o = Obj("Pekarna")
    B = lambda u, v, z, du, dv, dz, m, **kw: o.box(F(u, v, z), (dv, du, dz), m, **kw)
    B(0, -4.4, 1.9, 9.6, 5.6, 3.8, ZDP), B(0, -1.6, 3.35, 9.6, 3.2, .9, ZDP), B(0, -1.6, .25, 9.6, 3.2, .5, CIH)        # za výlohou je mělký krám
    for u, du in ((-4.55, .5), (1.35, .5), (4.05, 1.5)):
        B(u, -.8, 1.7, du, 1.6, 2.5, CIH)
    B(0, -2.8, 3.86, 9.9, 6.2, .14, TAS[1]), B(0, -2.8, 4.0, 9.8, 6.1, .18, SN[0]), B(0, .05, 3.80, 9.8, .12, .26, U.RAM)
    B(-1.6, -1.62, 1.75, 5.5, .04, 2.6, TEP), B(2.4, -1.62, 1.6, 1.7, .04, 2.4, TEP), B(0, -.8, 2.92, 9., 1.6, .06, TEP2)       # rozsvícený vnitřek
    for z in (1.18, 1.72, 2.26):                               # police s pečivem
        B(-1.6, -1.40, z, 5.2, .40, .05, DRE)
        for i in range(17):
            u = -4.0 + i * .30
            o.ball(F(u, -1.38, z + .10), (.10, .13 if i % 3 else .10, .075 if i % 3 else .10), CHL[(i + int(z * 7)) % 3], 1)
    B(-1.6, -.62, .78, 4.6, .55, .62, DRE2), B(-1.6, -.62, 1.12, 4.7, .62, .06, U.RAM)
    for i in range(9):                                         # koblihy na pultu
        o.ball(F(-3.5 + i * .48, -.60, 1.20), (.11, .11, .07), (CHL[1], sm("b_poleva", "#F7A6C4"), sm("b_cokol", "#5A3423"))[i % 3], 1)
    for u in (-4.32, -1.6, 1.12):
        B(u, .02, 1.6, .09, .10, 2.3, U.RAM)
    B(-1.6, .02, .50, 5.5, .12, .10, U.RAM), B(-1.6, .02, 2.72, 5.5, .12, .10, U.RAM)
    B(2.4, .02, 2.40, 1.36, .12, .10, U.RAM), B(1.76, .02, 1.3, .10, .12, 2.4, U.RAM), B(3.04, .02, 1.3, .10, .12, 2.4, U.RAM), B(2.4, .0, .62, 1.2, .06, .90, U.DVE[0]), B(2.4, .06, 1.12, .9, .04, .05, U.LUC2), B(2.4, .35, .19, 1.5, .8, .13, U.KAM)
    for i in range(12):                                        # pruhovaná markýza se sněhem
        u = -4.28 + i * .49
        m = (sm("b_mark", "#F2703A", .8), PLO)[i % 2]
        o.poly([F(u - .245, .04, 2.98), F(u + .245, .04, 2.98), F(u + .245, 1.05, 2.62), F(u - .245, 1.05, 2.62)], m).poly([F(u - .245, 1.05, 2.62), F(u + .245, 1.05, 2.62), F(u + .16, 1.06, 2.44), F(u - .16, 1.06, 2.44)], m)
    o.poly([F(-4.5, .05, 3.03), F(1.34, .05, 3.03), F(1.34, .62, 2.83), F(-4.5, .62, 2.83)], SN[0])
    for i in range(10):                                        # rampouchy
        u, l = -4.3 + i * .62, RR.uniform(.10, .28)
        o.cyl(F(u, 1.06, 2.44 - l), F(u, 1.06, 2.46), .003, .022, SN[1], 4)
    B(-3.6, 1.35, .62, 1.0, .06, 1.0, CER, rx=0), text(o, "ROHLÍKY", .17, T(*F(-3.6, 1.385, .92)) @ R4(-90) @ R4(90, "X"), BIL), text(o, "TEPLÉ!", .19, T(*F(-3.6, 1.385, .66)) @ R4(-90) @ R4(90, "X"), ZLU)
    for u in (3.7, 4.35):                                      # truhlíky se stromky
        o.cyl(F(u, .45, .13), F(u, .45, .48), .19, .24, CIH, 8)
        for a, b, r_ in ((.45, .95, .26), (.75, 1.25, .20), (1.05, 1.5, .13)):
            o.cyl(F(u, .45, a), F(u, .45, b), r_, .03, JEH2, 7)
    for u in (1.55, 3.45):                                     # nosiče neonového obrazu a trubka výduchu
        o.cyl(F(u, -.35, 3.9), F(u, -.35, 5.7), .035, .035, KOV2, 6), o.cyl(F(u, -.35, 5.0), F(u, -1.6, 4.0), .025, .025, KOV2, 5)
    B(2.5, -.28, 5.15, 2.9, .10, 2.15, CER), B(2.5, -.26, 6.26, 3.0, .20, .08, SN[0])
    o.cyl(F(-3.2, -2.5, 3.9), F(-3.2, -2.5, 4.9), .16, .16, KOV2, 8).cyl(F(-3.2, -2.5, 4.9), F(-3.2, -2.5, 5.02), .26, .10, SN[0], 8)
    hot("ulice", o)
    s = Obj("Pekarna_skla")
    s.box(F(-1.6, 0, 1.62), (.012, 5.4, 2.12), SKLO), s.box(F(2.4, 0, 1.72), (.012, 1.16, 1.26), SKLO)
    hot("ulice", s, stin=False)
    ven = lambda u, v, z: T(*F(u, v, z)) @ R4(-90) @ R4(90, "X")
    neon_text("ulice", "PEKÁRNA", .66, ven(-1.6, .10, 3.38), N_AZ, .021), neon_text("ulice", "U KOCOURA", .30, ven(-1.6, .12, 4.30), N_RU, .015)
    neon_text("ulice", "OTEVŘENO", .17, ven(2.4, .05, 2.13), N_ZE, .009)
    neon("ulice", [F(a, .09, z) for a, z in ((-4.55, 3.02), (-4.55, 3.76), (4.65, 3.76), (4.65, 3.02))], N_RU, .018)
    ram = [F(2.5 + a, -.20, 5.15 + z) for a, z in ((-1.36, -.98), (1.36, -.98), (1.36, .98), (-1.36, .98))]
    neon("ulice", ram, N_RU, .028, True)
    N = lambda jm, P, m, z=False, r_=.034: OBRAZ.setdefault(jm, []).append(neon("obraz", [F(2.5 - a, -.17, 5.15 + b) for a, b in P], m, r_, z))      # u roste doprava při pohledu od zastávky
    N("kocour", [(-.50, .10), (-.56, .78), (-.22, .50), (.22, .50), (.56, .78), (.50, .10), (.42, -.30), (.16, -.56), (-.16, -.56), (-.42, -.30)], N_OR, True)
    for s_ in (-1, 1):
        N("kocour", [(s_ * .22 + .10 * math.cos(rad(a)), .06 + .11 * math.sin(rad(a))) for a in range(0, 360, 45)], N_ZL, True, .026)
        N("kocour", [(s_ * .30, -.20), (s_ * .80, -.12)], N_AZ, False, .018), N("kocour", [(s_ * .30, -.28), (s_ * .80, -.34)], N_AZ, False, .018)
        N("kocour", [(0, -.22), (s_ * .06, -.33), (s_ * .18, -.34)], N_RU, False, .024)
    N("lajk", [(-.62, -.62), (-.62, .10), (-.34, .10), (-.34, -.62)], N_AZ, True, .040)
    N("lajk", [(-.24, -.52), (-.24, .06), (.02, .34), (.06, .74), (.20, .80), (.32, .66), (.26, .20), (.66, .20), (.76, .08), (.70, -.06), (.74, -.18), (.66, -.30), (.68, -.42), (.56, -.52), (.10, -.62)], N_AZ, True, .040)
    N("komentar", [(-.80, .62), (.80, .62), (.92, .50), (.92, -.24), (.80, -.36), (.02, -.36), (-.40, -.74), (-.34, -.36), (-.80, -.36), (-.92, -.24), (-.92, .50)], N_RU, True, .040)
    for a in (-.42, 0, .42):
        N("komentar", [(a + .075 * math.cos(rad(b)), .13 + .075 * math.sin(rad(b))) for b in range(0, 360, 60)], N_ZL, True, .036)


def obraz(jm):
    """Který neonový obraz svítí (None = žádný)."""
    obraz.ted = jm
    for n, oo in OBRAZ.items():
        for o in oo:
            o.hide_render = n != jm


# ============================================================================ otočka autobusů
def otocka():
    o = Obj("Otocka")
    U.smrk(o, 0, OT.y, 5.6, True)
    o.ball((0, OT.y, 6.0), (.24, .24, .24), U.LUC, 1)
    snehulak(o, 2.6, OT.y + 1.6, 160)
    for a in range(0, 360, 24):                                # bílé patníky kolem ostrůvku
        x, y = OT.x + 4.75 * math.cos(rad(a)), OT.y + 4.75 * math.sin(rad(a))
        o.cyl((x, y, .1), (x, y, .62), .055, .05, PLO, 6).cyl((x, y, .46), (x, y, .54), .06, .06, CRV, 6)
    x, y = -13.6, -50.5                                        # trafika s neonem
    o.box((x, y, 1.45), (2.6, 3.4, 2.6), ZDP2).box((x, y, 2.85), (3.2, 4.0, .14), U.STR).box((x, y, 2.99), (3.1, 3.9, .18), SN[0]).box((x + 1.31, y, 1.62), (.05, 2.3, 1.05), TEP).box((x + 1.42, y, 1.05), (.34, 2.5, .07), DRE)
    for i in range(6):
        o.box((x + 1.35, y - .95 + .38 * i, 1.95), (.03, .26, .34), BAREV[i % 5] if i % 2 else BIL)
    for i, (px, py, v) in enumerate(((-15.5, -57, 5.2), (-14.6, -64, 4.6), (-10, -73, 5.6), (-3, -76.5, 5.0), (4.5, -76, 5.8), (11, -73.5, 4.8), (15.2, -66, 5.5), (16.5, -58, 4.9), (15.5, -50.5, 5.3))):
        strom(o, px, py, v, i + 3) if i % 2 else U.smrk(o, px, py, v * .8, i == 4)
    for i in range(22):
        a = rad(180 + 9.5 * i - 10)
        U.smrk(o, OT.x + (22 + 5 * RR.random()) * math.cos(a), OT.y + (22 + 5 * RR.random()) * math.sin(a), RR.uniform(3.2, 5.4))
    plot(o, 13.4, -64, -52, KOV2, 1.0)
    hot("ulice", o)
    neon_text("ulice", "TRAFIKA", .52, T(x + 1.66, y, 3.32) @ R4(90) @ R4(90, "X"), N_ZE, .020)
    neon("ulice", [(x + 1.64, y + a, z) for a, z in ((-1.85, 2.98), (1.85, 2.98), (1.85, 3.66), (-1.85, 3.66))], N_RU, .022, True)


# ============================================================================ drobnosti, dálka, obloha
def zahrady():
    o = Obj("Zahrady")
    for x, a, b in ((-6.35, -36, -28.6), (-6.35, -26.4, -18.6), (-6.35, -17.2, -10.2), (-6.35, -9.2, -3.2), (-6.35, 3.4, 8.9), (-6.35, 11.1, 16), (-6.35, 17.4, 25), (-6.35, 26.6, 46), (6.25, -42, -34.6), (6.25, -33, -25.4), (6.25, -24, -15.6), (6.25, -14.2, -6.9), (6.25, 10.6, 19), (6.25, 20.6, 46)):
        plot(o, x, a, b, (PLO, DRE, KOV2, DRE2)[int(abs(a)) % 4])
    for i, (x, y, v) in enumerate(((-7.6, -5.6, 5.0), (-8.6, 2.4, 5.6), (-7.4, 14.8, 4.6), (-7.5, -17.8, 5.2), (-7.3, -27.4, 4.8), (7.2, -5.4, 4.6), (7.3, -14.9, 5.2), (7.2, -24.0, 5.0), (7.3, -33.6, 5.4), (7.4, 10.2, 5.0), (7.2, 19.0, 4.8), (-7.4, 25.6, 5.4), (7.4, 28.4, 5.2), (-7.4, 35.4, 5.0))):
        strom(o, x, y, v, i)
    for x, y, v, z in ((-7.7, 5.9, 2.6, True), (-7.6, -9.6, 2.2, False), (7.3, -7.4, 2.4, False), (-7.7, -35.6, 2.6, False), (7.4, -43, 3.0, False), (-9.5, -41, 3.6, False), (9.6, -46.5, 3.8, False), (-11.5, -45.5, 4.2, False), (7.3, 12., 2.3, True)):
        U.smrk(o, x, y, v, z)
    snehulak(o, -7.3, 12.6, 80), snehulak(o, 7.3, -21.6, -80)
    for x, y, c in ((-6.0, -11.0, MOD), (-6.0, -20.0, CRV), (6.0, -16.4, ZLU), (6.0, -30.4, MOD), (-6.05, 16.7, ZLU)):       # popelnice
        o.box((x, y, .58), (.48, .52, .90), c).box((x, y, 1.07), (.54, .58, .08), KOV).box((x, y, 1.15), (.50, .54, .09), SN[0])
    for q in LAMPY:
        lampa_ul(o, *q)
    for x, YY in ((-4.02, (38, 15.2, -12.5, -32.)), (4.02, (27, -3.4, -22, -42))):              # dráty mezi lampami
        for a, b in zip(YY, YY[1:]):
            P = [(x, a + (b - a) * i / 8, 5.38 - 1.3 * (i / 8) * (1 - i / 8)) for i in range(9)]
            for p, q in zip(P, P[1:]):
                o.cyl(p, q, .011, .011, KOV, 3)
    hot("ulice", o)


def dalka():
    """Praha proti svítání (Hrad, žižkovský vysílač, paneláky, kostely) a vesnice s kostelem na druhé straně."""
    P1, P2, OKN = sm("b_praha1", "#8E4F7C", 1., mlh=False), sm("b_praha2", "#6E4378", 1., mlh=False), sm("b_praha_ok", "#FFD27A", em=1.6, mlh=False)
    CV = sm("b_praha_cer", "#FF4A3A", em=6, mlh=False)
    for m in (P1, P2):
        bsdf(m).inputs["Emission Color"].default_value, bsdf(m).inputs["Emission Strength"].default_value = bsdf(m).inputs["Base Color"].default_value, .55
        m.cycles.emission_sampling = "NONE"
    o, y = Obj("Praha"), -230.
    Q = lambda P, m, dy=0: o.poly([(x, y + dy, z) for x, z in P], m)
    R_ = lambda x, z0, w, h, m, dy=0: Q([(x - w / 2, z0), (x + w / 2, z0), (x + w / 2, z0 + h), (x - w / 2, z0 + h)], m, dy)
    vez = lambda x, z0, w, h, s, m, dy=0: (R_(x, z0, w, h, m, dy), Q([(x - w * .62, z0 + h), (x + w * .62, z0 + h), (x, z0 + h + s)], m, dy))
    Q([(-150, -4), (150, -4), (150, 7), (95, 12), (60, 9), (30, 15), (0, 20), (-34, 20), (-60, 13), (-100, 9), (-150, 6)], P2, 3)
    R_(-17, 17, 58, 8, P1), R_(-40, 17, 9, 11, P1), Q([(-46, 25), (12, 25), (10, 27.4), (-44, 27.4)], P1)      # Hrad a katedrála
    R_(-15, 24, 19, 11, P1, -.5), vez(-22.5, 24, 4.2, 17, 11, P1, -1), vez(-17.8, 24, 4.2, 17, 11, P1, -1), vez(-10, 24, 5.6, 21, 7.5, P1, -1), vez(4.5, 24, 3, 9, 6, P1, -1)
    for i in range(9):
        Q([(-24 + 2.1 * i, 35), (-23.2 + 2.1 * i, 35), (-23.6 + 2.1 * i, 38)], P1, -1)
    for a in (-1.9, 0, 1.9):                                   # vysílač na Žižkově
        R_(41 + a, 8, 1.3, 38 if a else 56, P1, -1)
    for z in (20, 28, 36):
        R_(41, z, 7.4, 2.6, P1, -2), R_(41, z + .9, 6.6, .55, OKN, -2.2)
    for z in (46, 55, 64):
        o.ball((41, y - 3, z), (.75,) * 3, CV, 1)
    for x, w, h in ((66, 13, 17), (82, 13, 22), (99, 12, 18), (-72, 13, 16), (-90, 14, 21), (-110, 12, 17), (22, 9, 12)):
        R_(x, 5, w, h, P2, -3)
        for i in range(int(w / 1.6)):
            for j in range(int(h / 2.3)):
                if RR.random() < .42:
                    R_(x - w / 2 + 1.1 + 1.6 * i, 6.4 + 2.3 * j, .72, .95, OKN, -3.3)
    for i in range(46):
        R_(RR.uniform(-60, 60), RR.uniform(8, 23), .6, .8, OKN, -3.4)
    for x in (-55, -31, 15, 29, 54):
        vez(x, 12, 3.4, RR.uniform(9, 15), 7, P2, -2)
    hot("ulice", o, stin=False)
    v = Obj("Vesnice")                                         # kostel a domky na kopci za Kubovým domem
    kx, ky, kz = 13., 92., 6.5
    v.box((kx, ky, kz + 6), (4.6, 4.6, 13), U.FAS[3]).box((kx + 1, ky + 7.5, kz + 2.4), (7, 12, 6.4), U.FAS[3])
    for z0, r0, r1, h in ((12.5, 3.7, 1.3, 4.2), (16.7, 1.5, .02, 5.2)):
        v.cyl((kx, ky, kz + z0), (kx, ky, kz + z0 + h), r0, r1, U.STR, 4)
    v.cyl((kx, ky - 2.32, kz + 10), (kx, ky - 2.40, kz + 10), 1.15, 1.15, U.SVIT2, 16)
    for i in range(9):
        x, h = -46 + 11 * i + RR.uniform(-2, 2), RR.uniform(3, 4)
        yy = 88 + RR.uniform(-6, 8)
        z = vyska(x, min(107, yy)) - .3
        v.box((x, yy, z + h / 2), (7, 5, h), U.FAS[i % 6]).cyl((x, yy, z + h), (x, yy, z + h + 2.6), 5.0, .02, SN[0], 4)
        for k_ in (-2, 0, 2):
            v.box((x + k_, yy - 2.52, z + 1.7), (.9, .06, 1.1), U.SVIT if RR.random() < .7 else U.TMA)
    hot("ulice", v)


def obloha():
    """5 světlo: obloha má dvě strany (svítání a modrou noc), rozptýlené světlo je modré, od svítání jde měkká oranžová."""
    W = bpy.data.worlds.new("Obloha")
    sc.world, W.use_nodes = W, True
    nt = W.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t))
    L_ = nt.links.new
    tc, sx, dh, mh, m1, lp, bg2, mx = N("TexCoord"), N("SeparateXYZ"), N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHSTEP"), N("Mix", data_type="RGBA"), N("LightPath"), N("Background"), N("MixShader")
    L_(tc.outputs["Generated"], sx.inputs[0])
    for i, B in enumerate((("#4C69AA", "#3C5A9E", "#2A478C", "#1B3474", "#13265C", "#0C1A44"), ("#F0A57C", "#E88A78", "#B8648C", "#6A4C96", "#2F3B80", "#13265C"))):
        q = N("ValToRGB")
        e = q.color_ramp.elements
        while len(e) < 6:
            e.new(.5)
        for j, p in enumerate((0., .05, .15, .30, .50, .85)):
            e[j].position, e[j].color = p, srgb(B[j])
        L_(sx.outputs["Z"], q.inputs[0]), L_(q.outputs[0], m1.inputs[6 + i])
    dh.inputs[1].default_value = SVIT_SMER
    mh.inputs[1].default_value, mh.inputs[2].default_value = -.25, .92
    L_(tc.outputs["Generated"], dh.inputs[0]), L_(dh.outputs["Value"], mh.inputs[0]), L_(mh.outputs[0], m1.inputs[0]), L_(m1.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value, bg2.inputs[0].default_value, bg2.inputs[1].default_value = 1., srgb("#6D8AD6"), .62
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    L_(lp.outputs["Is Camera Ray"], mx.inputs[0]), L_(bg2.outputs[0], mx.inputs[1]), L_(bg.outputs[0], mx.inputs[2]), L_(mx.outputs[0], out.inputs[0])
    W.light_settings.distance = 2.2
    sv = lampa("Svitani", "SUN", (0, 0, 0), -SLUNCE, 3.4, "#FF9C5E", angle=.045)      # nízké ranní slunce: dlouhé stíny přes silnici
    sv.visible_glossy = False                                  # jinak se mokrá silnice přepálí
    P = SLUNCE * 330
    k_ = Obj("Kotouc").cyl(P, P - SLUNCE * .5, 7.4, 7.4, sm("b_slunce", "#FFD9A0", em=3.4, mlh=False), 28).done()
    h1, h2 = (zare(f"Slunce_z{i}", c, e, 1.)[0] for i, c, e in ((1, "#FFB070", .85), (2, "#FF8A66", .34)))
    for h, v in ((h1, 34), (h2, 105)):
        nt = h.data.materials[0].node_tree                     # hladký přechod bez šumu
        ma = next(n for n in nt.nodes if n.type == "TEX_GRADIENT").outputs[1].links[0].to_node
        nt.links.remove(ma.inputs[1].links[0])
        ma.inputs[1].default_value = .55
        h.location, h.scale = P * (.985 if h is h1 else .95), (v, 1, v)      # ne v jedné rovině, jinak se střídavě ztrácejí
    M1, M2 = sm("b_mrak1", "#E79A86", em=1., mlh=False), sm("b_mrak2", "#8C6FA8", em=1., mlh=False)
    for m, sp, ho in ((M1, "#FFA27C", "#8A5590"), (M2, "#A06C9C", "#3E4588")):      # spodek osvětlený sluncem, vršek ve stínu
        q = m.node_tree
        ge, sx, mr, mi = (q.nodes.new("ShaderNode" + n) for n in ("NewGeometry", "SeparateXYZ", "MapRange", "Mix"))
        mi.data_type = "RGBA"
        mr.inputs[1].default_value, mr.inputs[2].default_value, mi.inputs[6].default_value, mi.inputs[7].default_value = -.75, .55, srgb(sp), srgb(ho)
        q.links.new(ge.outputs["Normal"], sx.inputs[0]), q.links.new(sx.outputs["Z"], mr.inputs[0]), q.links.new(mr.outputs[0], mi.inputs[0])
        bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
        q.links.new(mi.outputs[2], bsdf(m).inputs["Emission Color"])
    rr, mr_ = random.Random(21), Obj("Mraky")
    for i in range(17):                                        # protáhlé mraky nad obzorem, u slunce růžové
        az, el, v = rr.uniform(-1.25, 1.25), rr.uniform(.20, .52), rr.uniform(.6, 1.25)
        c = V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * 330
        for j in range(5):
            mr_.ball(c + V((math.cos(az) * (j - 2) * 15 * v, 0, rr.uniform(-1.5, 1.5))), (rr.uniform(10, 17) * v * (1 - .16 * abs(j - 2)), 6 * v, rr.uniform(1.6, 3.4) * v), M1 if abs(az) < .7 else M2, 1)
    for o in (k_, h1, h2, mr_.done()):
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        SVET["ulice"].append(o)
    m = mat("hvezda", "#EAF1FF", em=2.)
    m.cycles.emission_sampling = "NONE"
    rr = np.random.default_rng(5)
    a, z = rr.random(170) * math.pi, .22 + .75 * rr.random(170)                 # hvězdy jen na noční straně
    H = U.Roj("Hvezdy", 170, m, hruby=False)
    H.set(np.stack([np.cos(a) * np.sqrt(1 - z ** 2), np.sin(a) * np.sqrt(1 - z ** 2), z], 1) * 380, .22 + .7 * rr.random(170) ** 4)
    H.o.visible_diffuse = H.o.visible_glossy = False
    SVET["ulice"].append(H.o)
    return dict(svetlo=bg2, nebe=bg, slunce=sv)


# ============================================================================ 5 lampy: světlo mají jen ty, které jsou blízko děje
def svetla_ulice():
    kz, h0 = U.paprsky("Kuzel", 5.6, .16, 2.1, "#FFC57A", .13), zare("Halo", "#FFC27A", .55, 1.)[0]
    for i, (x, y, sg) in enumerate(LAMPY):
        for q, d in ((kz, 5.80), (h0, 5.72)):
            c = q if i == 0 else q.copy()
            if i:
                sc.collection.objects.link(c)
            c.location = (x + sg * 1.44, y, d)
            if q is h0:
                c.scale = (1.5, 1, 1.5)
            SVET["ulice"].append(c)
    P = [lampa(f"Lampa{i}", "SPOT", (0, 0, 9), (0, 0, 0), 420, "#FFB464", spot_size=rad(118), spot_blend=.9, shadow_soft_size=.16) for i in range(3)]
    ne = [lampa("Neon_az", "AREA", (XP - 1.3, YP - 1.6, 3.5), (0, YP - 1.6, 0), 130, "#2FDCFF", shape="RECTANGLE", size=4.4, size_y=.8), lampa("Neon_ru", "AREA", (XP - .8, YP + 2.5, 5.1), (-1, YP + 1, 0), 120, "#FF4F9E", shape="RECTANGLE", size=2.6, size_y=1.8)]
    vy = lampa("Vyloha", "AREA", (XP - .35, YP - 1.4, 1.7), (0, YP - 1.4, .2), 70, "#FFC98A", shape="RECTANGLE", size=5., size_y=1.8)
    za = lampa("Zast_sv", "AREA", (-5.2, .1, 2.36), (-5.1, .1, 0), 34, "#CFE6FF", shape="RECTANGLE", size=1.0, size_y=2.8)
    dv = lampa("Dvere_sv", "AREA", (XD + .25, YD, 1.5), (XD + 4, YD, .4), 46, "#FFB868", shape="RECTANGLE", size=1.0, size_y=1.8)
    for o in (*ne, vy, za, dv):
        o.visible_camera = o.visible_glossy = False
    return dict(lampy=P, neon=ne, vyloha=vy, zastavka=za, dvere=dv)


def rozsvit(kde, mista=("neon", "vyloha", "zastavka", "dvere")):
    """Tři nejbližší lampy dostanou skutečné světlo; mista = která další světla svítí."""
    kde = V(kde)
    bl = sorted(LAMPY, key=lambda q: (V((q[0], q[1], 0)) - V((kde.x, kde.y, 0))).length)
    for o, (x, y, sg) in zip(SV["lampy"], bl):
        o.location, o.rotation_euler = (x + sg * 1.44, y, 5.72), (0, 0, 0)
    for n in ("neon", "vyloha", "zastavka", "dvere"):
        for o in SV[n] if isinstance(SV[n], list) else [SV[n]]:
            o.hide_render = n not in mista


# ============================================================================ 7 sněžení
class Snezeni:
    def __init__(self, n=1500):
        m = mat("b_vlocka", "#FFFFFF", .8, .7)
        m.cycles.emission_sampling = "NONE"
        self.roj, self.B = U.Roj("Snezi", n, m), np.random.default_rng(8).random((n, 6))
        self.roj.o.visible_diffuse = self.roj.o.visible_glossy = False

    def set(self, t, kde, smer, bez=None, D=22., vel=1.):
        """Vločky ukotvené ve světě kolem kamery; bez(P) = maska míst, kde nesněží (autobus, zastávka)."""
        B, c = self.B, np.array(V(kde) + V(smer).normalized() * D * .42)
        x = (B[:, 0] * D + .55 * t + .25 * np.sin(t * .9 + B[:, 3] * 40) - c[0]) % D - D / 2 + c[0]
        y = (B[:, 1] * D + .2 * t + .25 * np.sin(t * .8 + B[:, 4] * 40) - c[1]) % D - D / 2 + c[1]
        z = (B[:, 2] * D - .95 * t * (.8 + .5 * B[:, 5]) - c[2]) % D - D / 2 + c[2]
        P = np.stack([x, y, z], 1)
        r_ = (.009 + .013 * B[:, 5]) * vel
        r_[(np.linalg.norm(P - np.array(V(kde)), axis=1) < 1.0) | (z < .02) | (x < -4.5) & (x > -6.2) & (y > -1.9) & (y < 2.1) & (z < 2.6)] = 0
        if bez is not None:
            r_[bez(P)] = 0
        self.roj.set(P, r_)


# ============================================================================ předsíň
XH, YH = 60., 40.                                              # střed zadní stěny předsíně; kamera se dívá k +Y


def predsin():
    o = Obj("Predsin")
    B = lambda x, y, z, dx, dy, dz, m, **kw: o.box((XH + x, YH + y, z), (dx, dy, dz), m, **kw)
    h_ = lambda jm, c, **kw: sm("h_" + jm, c, **{"mlh": False, **kw})
    ZED, ZED2, OBL, LIS = h_("zed", "#2F7377"), h_("zed2", "#398486"), h_("oblozeni", "#EFE4CF"), h_("lista", "#FFF7E6")
    PAR, SKR, SKR2, SKV, KOB, KOB2 = [h_(f"parkety{i}", c, rough=.4) for i, c in enumerate(("#B97C48", "#A96E3E", "#C68A55"))], h_("skrin", "#8C4F2E", rough=.6), h_("skrin2", "#A4623A", rough=.6), h_("skrin_in", "#4B2A1C"), h_("koberec", "#C9433E"), h_("koberec2", "#F2C15A")
    for i in range(15):                                        # parkety
        for j in range(6):
            B(-1.96 + .28 * i, -5.6 + 1.05 * j + (.5 if i % 2 else 0), -.02, .274, 1.04, .04, PAR[(i * 2 + j) % 3])
    for i in range(27):                                        # proužkovaná tapeta
        B(-2.0 + .155 * i, .03, 1.80, .156, .06, 1.8, (ZED, ZED2)[i % 2])
    for sg in (-1, 1):
        for i in range(38):
            B(sg * 2.08, -.08 - .155 * i, 1.80, .06, .156, 1.8, (ZED, ZED2)[i % 2])
        B(sg * 2.05, -2.95, .46, .06, 6., .92, OBL), B(sg * 2.02, -2.95, .92, .07, 6., .06, LIS), B(sg * 2.02, -2.95, .07, .06, 6., .14, LIS)
        for i in range(7):
            B(sg * 2.01, -.5 - .82 * i, .50, .04, .62, .60, LIS), B(sg * 2.0, -.5 - .82 * i, .50, .04, .52, .50, OBL)
    B(0, .02, .46, 4.2, .06, .92, OBL), B(0, -.01, .92, 4.2, .07, .06, LIS), B(0, -.01, .07, 4.2, .06, .14, LIS), B(0, -2.9, 2.72, 4.3, 6.1, .06, LIS)
    x0, x1, H = -.72, .72, 2.12                                # skříň uprostřed, křídla dokořán
    B(x0, -.33, H / 2, .05, .62, H, SKR), B(x1, -.33, H / 2, .05, .62, H, SKR), B(0, -.33, H, x1 - x0 + .10, .68, .07, SKR2), B(0, -.33, .06, x1 - x0, .62, .12, SKR2), B(0, -.03, H / 2, x1 - x0, .03, H, SKV)
    for sg in (-1, 1):
        w_, a = .70, rad(14)                                   # křídlo jde od závěsu ven a kousek dopředu
        c = (sg * (.74 + w_ / 2 * math.cos(a)), -.66 - w_ / 2 * math.sin(a))
        B(c[0], c[1], H / 2 + .06, w_, .04, H - .14, SKR2, rz=-sg * 14), B(c[0] - sg * .025 * math.sin(a), c[1] - .025, H / 2 + .06, w_ - .16, .03, H - .34, SKR, rz=-sg * 14)
        o.ball((XH + sg * (.74 + w_ * .9 * math.cos(a)), YH - .70 - w_ * .9 * math.sin(a), 1.05), (.028,) * 3, U.LUC2, 1)
    o.cyl((XH + x0, YH - .30, 1.98), (XH + x1, YH - .30, 1.98), .016, .016, KOV2, 6)
    KAB = [h_(f"kabat{i}", c) for i, c in enumerate(("#3C5FA8", "#D8603C", "#F0C24B", "#6F9A5A", "#8A4A8C", "#D9D3C4"))]
    for i in range(7):                                         # kabáty na ramínkách
        x = x0 + .15 + .19 * i
        m = KAB[i % 6]
        o.cyl((XH + x, YH - .30, 1.98), (XH + x, YH - .30, 1.90), .006, .006, KOV2, 4)
        P = [(-.21, 1.80), (-.05, 1.90), (.05, 1.90), (.21, 1.80), (.20, 1.02 + .10 * (i % 3)), (-.20, 1.02 + .10 * (i % 3))]
        for sg in (-1, 1):
            o.poly([(XH + x + sg * .045, YH - .30 + a, z) for a, z in P][::sg], m)
        for (a, z), (b, y) in zip(P, P[1:] + P[:1]):
            o.poly([(XH + x - .045, YH - .30 + a, z), (XH + x + .045, YH - .30 + a, z), (XH + x + .045, YH - .30 + b, y), (XH + x - .045, YH - .30 + b, y)], m)
    B((x0 + x1) / 2, -.33, .55, x1 - x0, .56, .03, SKR2)
    for i, c in enumerate((CRV, MOD, ZLU, CER, CRV, MOD)):      # boty dole, krabice nahoře
        B(x0 + .12 + .24 * i, -.36, .165, .10, .26, .09, c), B(x0 + .12 + .24 * i, -.29, .28, .088, .11, .17, c), B(x0 + .12 + .24 * i, -.36, .125, .112, .275, .025, CER)
    for x, w_, h, c in ((-.48, .40, .24, KAB[2]), (.0, .46, .18, KAB[0]), (.47, .38, .26, KAB[1])):
        B(x, -.33, H + .04 + h / 2, w_, .40, h, c), B(x, -.33, H + .04 + h * .8, w_ + .02, .42, h * .18, LIS)
    B(1.72, -.03, 1.62, .60, .04, .16, SKR2)                   # věšák, kabáty a šála na zdi
    for x, c, d in ((1.58, KAB[4], .62), (1.86, KAB[3], .70)):
        o.cyl((XH + x, YH - .05, 1.60), (XH + x, YH - .14, 1.64), .012, .012, U.LUC2, 5).cyl((XH + x, YH - .10, 1.62 - d), (XH + x, YH - .10, 1.58), .14, .05, c, 7)
    B(-1.70, -.03, 1.86, .56, .04, .46, U.LUC2), B(-1.70, -.055, 1.86, .48, .02, .38, h_("obraz", "#9ED0D8"))      # rodinný portrét: táta, máma, Kuba a Arny
    for x, z, w_, h, c, v in ((-.15, 1.83, .12, .26, "#2A2A30", "#4A2E1E"), (.0, 1.82, .11, .24, "#F2EFE6", "#5A3420"), (.13, 1.77, .09, .16, "#F59A1F", "#DDB063")):
        B(-1.70 + x, -.068, z - .02, w_, .01, h * .62, h_("p" + c[1:], c)), o.ball((XH - 1.70 + x, YH - .072, z + h * .42), (.040, .006, .046), h_("pletka", "#E8B48E"), 1), B(-1.70 + x, -.080, z + h * .42 + .034, .082, .008, .024, h_("pv" + v[1:], v))
    B(-1.48, -.07, 1.73, .06, .01, .08, h_("pkocka", "#4B2F26"))
    o.cyl((XH - 1.80, YH - .30, 0), (XH - 1.80, YH - .30, .52), .13, .15, MOD, 10)      # stojan na deštníky
    for a, c in ((-.05, CRV), (.05, KAB[2])):
        o.cyl((XH - 1.80 + a, YH - .30 + a, .1), (XH - 1.80 + a * 2, YH - .32, .92), .030, .022, c, 7)
    B(-.05, -2.3, .008, 1.5, 3.2, .016, KOB), B(-.05, -2.3, .013, 1.3, 3.0, .016, KOB2), B(-.05, -2.3, .018, 1.18, 2.88, .016, KOB)
    o.cyl((XH, YH - 1.5, 2.69), (XH, YH - 1.5, 2.60), .012, .012, KOV, 4).cyl((XH, YH - 1.5, 2.46), (XH, YH - 1.5, 2.61), .19, .08, h_("stinidlo", "#FFB65A", em=1.4), 10).ball((XH, YH - 1.5, 2.47), (.05,) * 3, h_("zar", "#FFF1CE", em=9), 1)
    hx, hz = .98, 2.38                                         # hodiny: 6:52
    o.cyl((XH + hx, YH - .01, hz), (XH + hx, YH - .05, hz), .19, .19, LIS, 16).cyl((XH + hx, YH - .05, hz), (XH + hx, YH - .055, hz), .165, .165, h_("cifernik", "#F2E6CC"), 16)
    for i in range(12):
        o.box((XH + hx + .14 * math.sin(rad(30 * i)), YH - .058, hz + .14 * math.cos(rad(30 * i))), (.012, .006, .030), CER, ry=30 * i)
    for a, l, w_ in ((206, .085, .024), (312, .125, .017)):
        o.box((XH + hx + l / 2 * math.sin(rad(a)), YH - .064, hz + l / 2 * math.cos(rad(a))), (w_, .010, l), CER, ry=a)
    hot("predsin", o)
    k_ = lampa("Predsin_l", "AREA", (XH - .05, YH - 2.1, 2.15), (XH, YH - 1.2, 0), 62, "#FFC98C", size=1.1)
    f = lampa("Predsin_f", "AREA", (XH + .9, YH - 5.4, 1.7), (XH, YH, 1.0), 48, "#9FC4FF", size=1.8)
    for q in (k_, f):
        q.visible_camera = q.visible_glossy = False
    SVET["predsin"] += [k_, f]


def misto(kde):
    """Zhasne jeden svět a rozsvítí druhý."""
    for n, oo in SVET.items():
        for o in oo:
            o.hide_render = (n == "predsin") != (kde == "predsin")
    obraz(obraz.ted)
    if kde == "predsin":
        obraz_ = obraz.ted
        obraz(None)
        obraz.ted = obraz_
    SNEZI.roj.o.hide_render = kde == "predsin"
    if kde == "predsin":
        for o in (*SV["lampy"], *SV["neon"], SV["vyloha"], SV["zastavka"], SV["dvere"]):
            o.hide_render = True
    else:
        for o in SV["lampy"]:
            o.hide_render = False
    NEBE["slunce"].hide_render = kde == "predsin"
    NEBE["svetlo"].inputs[1].default_value = .30 if kde == "predsin" else .62


def zare_kamery(prah=1.35, sila=.75, vel=.55):
    """8 záře kolem světel a neonů."""
    g = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, go = (g.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for n, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", prah), ("Strength", sila), ("Size", vel), ("Saturation", 1.0)):
        next(i for i in gl.inputs if i.name == n).default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs[0]), g.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group, sc.render.use_compositing, sc.render.compositor_device = g, True, "CPU"


kam.data.clip_end = 900
sc.cycles.transparent_max_bounces = 10
sc.cycles.use_light_tree = False                             # strom světel při 4 vzorcích vynechával světlo na obličeje (a byl pomalejší)
sc.cycles.denoising_prefilter = "ACCURATE"                    # za sklem by jinak zůstalo zrní
zeme(), domy(), zastavka(), pekarna(), otocka(), zahrady(), dalka(), predsin()
NEBE, SV, SNEZI = obloha(), svetla_ulice(), Snezeni()
obraz("kocour"), misto("ulice"), rozsvit((0, 0, 0))
zare_kamery()
