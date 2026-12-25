"""Místa pro video „Předsevzetí“: staveniště před svítáním, noční ulice (stavebnice z taxi_ulice) a noční park; obloha s hvězdami."""
from stavba_herci import *          # noqa: F403 – herci a s nimi jadro3d
from taxi_ulice import *            # noqa: F403 – domy, lucerny, stromy, mlha, sněžení

random.seed(77)
sc.cycles.denoising_prefilter = "ACCURATE"
sc.cycles.transparent_max_bounces = 6


def do_mista(jm, f, *a):
    """Postaví f() a všechno, co přitom vzniklo, dá do jedné skupiny, která jde zhasnout najednou."""
    pred = set(sc.collection.objects)
    vr = f(*a)
    c = bpy.data.collections.new(jm)
    sc.collection.children.link(c)
    for o in set(sc.collection.objects) - pred:
        sc.collection.objects.unlink(o)
        c.objects.link(o)
    return vr


# ============================================================================ materiály staveniště
BET = [um(f"s_beton{i}", c) for i, c in enumerate(("#8C94A8", "#7C859B", "#9BA3B5"))]
BLA = [um(f"s_blato{i}", c) for i, c in enumerate(("#A7AFCB", "#9BA3C0", "#B4BCD6"))]
LED = um("s_led", "#35557F", rough=.05)
KON, KON2 = um("s_kontejner", "#2F66A3", rough=.5), um("s_kontejner2", "#25507F", rough=.5)
ZEL, DRV, CIH = um("s_zelezo", "#8A5A45"), [um(f"s_drevo{i}", c) for i, c in enumerate(("#C89B62", "#B48752"))], [um(f"s_cihla{i}", c) for i, c in enumerate(("#B4553C", "#C56A4B", "#9C4836"))]
CEV, CB, BI = um("s_ceventa", "#D8372F"), um("s_cerna", "#1C2130"), um("s_bila", "#EEF2FA")
ORZ, ZLU = um("s_oranz", "#FF7900"), um("s_zluta", "#FFC300")
ZAR, OKN = um("s_zarovka", "#FFC46B", em=7), um("s_okno", "#FFD489", em=1.5)
BLIK, MODR = um("s_blikac", "#FF9A1F", em=2.2), um("s_plot", "#7C8CA8", rough=.4, metal=.6)

KALUZE = [(1.35, .75, .85, .46), (-2.9, .9, .55, .36), (2.5, 8.2, 1.05, .62), (-.9, 6.6, .55, .5), (4.2, 1.5, .6, .4), (3.9, 11.2, .9, .5)]
CESTA = [(3.7, 15.5), (3.6, 12.6), (2.6, 8.0), (1.75, 4.9), (.45, 2.3), (-1.4, 2.4)]


def u_cesty(x, y):
    d = 9.
    for a, b in zip(CESTA, CESTA[1:]):
        A, B, P = V((*a, 0)), V((*b, 0)), V((x, y, 0))
        u = max(0, min(1, (P - A).dot(B - A) / (B - A).length_squared))
        d = min(d, (P - A.lerp(B, u)).length)
    return d


def sum2(x, y):
    return .5 * math.sin(x * 1.3 + y * .7) + .3 * math.sin(x * 2.9 - y * 1.9 + 1) + .2 * math.sin(x * 5.3 + y * 4.1 + 2)


def z_stavba(x, y):
    """Výška sněhu na staveništi: vyšlapaná cesta, koleje bagru, mělké kaluže, závěje u krajů."""
    c = u_cesty(x, y)
    z = .035 * sum2(x, y) * min(1, max(.15, (c - .5) / 1.6)) + .05 * min(1, max(0, (c - .9) / 1.2))
    for sg in (-1, 1):                                         # koleje od brány k bagru
        z -= .07 * math.exp(-((x - 5.1 - sg * .98 + .15 * math.sin(y * .5)) / .34) ** 2) * (5.5 < y < 14.5)
    z += .55 * max(0, min(1, (x - 10.6) / 2)) + .4 * max(0, min(1, (-6.2 - y) / 2))
    for kx, ky, rx, ry in KALUZE:
        q = math.hypot((x - kx) / (rx + .55), (y - ky) / (ry + .55))
        z = z + (-.035 - z) * max(0, min(1, (1.35 - q) / .35))
    return z


def hrouda(o, x, y, r_, v, m=None, z=0.):
    """Hromada sněhu."""
    o.ball((x, y, z), (r_, r_ * .8, v), m or SN[0]).ball((x + r_ * .6, y + r_ * .3, z), (r_ * .55, r_ * .5, v * .6), SN[1])


def zeme_stavba():
    o, K = Obj("Zeme_stavba"), .62
    X, Y = [-14 + K * i for i in range(46)], [-7.5 + K * i for i in range(37)]
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            q = [(x, y, z_stavba(x, y)) for x, y in ((X[i], Y[j]), (X[i + 1], Y[j]), (X[i + 1], Y[j + 1]), (X[i], Y[j + 1]))]
            c = u_cesty(X[i] + K / 2, Y[j] + K / 2)
            kol = Y[j] > 5.2 and min(abs(X[i] + .3 - 5.1 - s * .98) for s in (-1, 1)) < .32
            m = BLA if c < .55 or kol else CHO if c < 1.3 else SN
            o.poly(q[:3], m[(i * 7 + j * 3) % len(m)]).poly([q[0], q[2], q[3]], m[(i * 5 + j * 3 + 1) % len(m)])
    for kx, ky, rx, ry in KALUZE:                              # zamrzlé kaluže – odráží se v nich světla
        n = 11
        o.poly([(kx + rx * (1 + .16 * math.sin(a * 5 + kx)) * math.cos(a * 2 * math.pi / n), ky + ry * (1 + .16 * math.cos(a * 3 + ky)) * math.sin(a * 2 * math.pi / n), -.022) for a in range(n)], LED)
    for x0, x1, y0, y1, m, z in ((-60, 60, 14.6, 15.4, SN[1], .06), (-60, 60, 15.4, 20.4, SIL[0], 0), (-60, 60, 16.3, 16.8, KOL[0], .006), (-60, 60, 18.2, 18.7, KOL[0], .006), (-60, 60, 20.4, 60, SN[2], .1), (14.0, 90, -60, 14.6, SN[2], .5), (-60, -13.5, -60, 14.6, SN[2], .05), (-14, 15, -60, -7, SN[2], .05)):
        o.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)
    return o.done()


def skelet(o):
    """Rozestavěný dům: desky, sloupy, výztuž, zdivo, lešení a žárovky."""
    x0, x1, y0, y1 = -13., -3.5, 8.8, 13.6
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for p in range(4):
        z = .15 + 3.1 * p
        o.box((xm, ym, z), (x1 - x0, y1 - y0, .28), BET[p % 3]).box((xm, y0 + .1, z + .19), (x1 - x0 + .05, .35, .10), SN[0]).box((x1 - .1, ym, z + .19), (.35, y1 - y0, .10), SN[0])
        if p < 3:
            for i in range(5):
                for y in (y0 + .4, y1 - .4):
                    x = x0 + .4 + (x1 - x0 - .8) * i / 4
                    o.box((x, y, z + 1.55), (.34, .34, 2.85), BET[(i + p) % 3])
            for i in range(9):                                 # žárovky na kabelu
                x = x0 + .6 + (x1 - x0 - 1.2) * i / 8
                zz = z + 2.62 - .14 * abs(math.sin(math.pi * i / 2))
                o.ball((x, y0 + .7, zz), (.075, .075, .09), ZAR, 1).cyl((x, y0 + .7, zz + .06), (x, y0 + .7, z + 2.9), .012, .012, CB, 4)
        else:
            for i in range(5):
                for y in (y0 + .4, y1 - .4):
                    x = x0 + .4 + (x1 - x0 - .8) * i / 4
                    o.box((x, y, z + .5), (.34, .34, .9), BET[i % 3])
                    for dx, dy in ((-.1, -.1), (.1, -.1), (-.1, .1), (.1, .1)):
                        o.cyl((x + dx, y + dy, z + .9), (x + dx + .03, y + dy, z + 1.7 + .2 * ((i + dx * 10) % 2)), .018, .018, ZEL, 4)
    for r_ in range(11):                                       # rozestavěná zeď v patře
        for i in range(13 - (r_ > 7) * (r_ - 6) * 2):
            o.box((x1 - .25 - .30 - i * .36 - (r_ % 2) * .18, y0 + .15, 3.55 + r_ * .19), (.335, .22, .17), CIH[(i * 3 + r_) % 3])
    Y = (y0 - 1.0, y0 - .25)
    for p in range(4):                                         # lešení
        z = 2.0 * p
        for i in range(6):
            x = x0 + .2 + (x1 - x0 - .2) * i / 5
            for y in Y:
                o.cyl((x, y, z), (x, y, z + 2.0), .034, .034, MODR, 6)
            if i < 5:
                xx = x + (x1 - x0 - .2) / 10
                L_ = (x1 - x0 - .2) / 5
                o.box((xx, sum(Y) / 2, z + 1.98), (L_, .70, .06), DRV[(i + p) % 2]).box((xx, sum(Y) / 2 - .05, z + 2.04), (L_ * .96, .55, .07), SN[(i + p) % 2]).box((xx, Y[0], z + 2.95), (L_, .04, .10), ORZ if (i + p) % 3 == 0 else DRV[0])
                if (i + p) % 2:
                    o.cyl((x, Y[0], z), (x + L_, Y[0], z + 1.95), .022, .022, MODR, 5)


def kontejner(o):
    """Stavební buňka: svítí se v ní, u dveří visí kalendář ÚTERÝ."""
    x0, x1, y0, y1, z0, z1 = -7.4, -1.7, 5.0, 7.4, .16, 2.78
    o.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), KON)
    n = 30
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        if not (-6.95 < x < -5.45 or -4.9 < x < -3.7 or -3.05 < x < -1.95):
            o.box((x, y0 - .02, (z0 + z1) / 2), (.085, .05, z1 - z0 - .25), KON2)
    for i in range(12):
        o.box((x1 + .02, y0 + (y1 - y0) * (i + .5) / 12, (z0 + z1) / 2), (.05, .085, z1 - z0 - .25), KON2)
    for z in (z0 + .06, z1 - .06):
        o.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0 + .1, y1 - y0 + .1, .14), KON2)
    o.box(((x0 + x1) / 2, (y0 + y1) / 2, z1 + .14), (x1 - x0 + .22, y1 - y0 + .22, .26), SN[0]).box(((x0 + x1) / 2 - .6, (y0 + y1) / 2, z1 + .30), (x1 - x0 - 1.6, y1 - y0 - .4, .14), SN[1])
    for i in range(24):                                        # rampouchy
        x, l = x0 + (x1 - x0) * (i + random.random()) / 24, random.uniform(.10, .38)
        o.cyl((x, y0 - .10, z1 - .02 - l), (x, y0 - .10, z1 + .02), .002, .026, SN[1], 4)
    o.box((-6.2, y0 - .03, 1.62), (1.40, .09, 1.06), BI).box((-6.2, y0 - .06, 1.62), (1.22, .06, .88), OKN).box((-6.2, y0 - .10, 1.62), (.05, .04, .88), BI).box((-6.2, y0 - .13, 1.05), (1.5, .22, .09), SN[0])
    o.box((-4.3, y0 - .03, 1.22), (1.02, .10, 2.10), BI).box((-4.3, y0 - .07, 1.20), (.88, .07, 1.98), KON2).box((-4.3, y0 - .11, 1.65), (.46, .03, .5), OKN).box((-3.98, y0 - .13, 1.15), (.14, .05, .04), MODR).box((-4.3, y0 - .45, .10), (1.3, .8, .16), BET[1])
    o.box((-4.3, y0 - .16, 2.44), (.30, .22, .12), CB).box((-4.3, y0 - .18, 2.37), (.24, .16, .05), ZAR)
    o.box((-2.5, y0 - .05, 1.62), (1.06, .05, 1.16), BI).box((-2.5, y0 - .085, 2.03), (1.06, .03, .34), CEV)      # kalendář
    for x in (-2.8, -2.2):
        o.cyl((x, y0 - .11, 2.12), (x, y0 - .11, 2.30), .022, .022, CB, 6)
    c1 = mat("kal_cerna", "#171C2A")
    return [napis("Kal_1", "ÚTERÝ", .285, (-2.5, y0 - .082, 1.60), c1), napis("Kal_2", "ranní 6:00", .150, (-2.5, y0 - .082, 1.27), mat("kal_cervena", "#C62B27")), napis("Kal_3", "PROSINEC", .165, (-2.5, y0 - .105, 2.03), mat("kal_bila", "#FFFFFF", em=.3)),
            napis("Kal_4", "STAVBYVEDOUCÍ", .105, (-4.3, y0 - .115, 2.10), mat("kal_bila", "#FFFFFF", em=.3))]


def zabrana(o, x, y, rz=0):
    R = lambda a, z, b=0: tuple(V((x, y, z)) + Rz(rz) @ V((a, b, 0)))
    for z in (.45, .82):
        o.box(R(0, z), (1.5, .05, .20), BI, rz)
        for i in range(4):
            o.box(R(-.56 + i * .375, z, -.005), (.16, .052, .20), CEV, rz)
    for a in (-.62, .62):
        o.box(R(a, .45), (.06, .06, .95), MODR, rz).box(R(a, .04), (.10, .55, .07), CB, rz)
        o.cyl(R(a, .93), R(a, .97), .07, .07, CB, 8).ball(R(a, 1.04), (.075, .075, .085), BLIK, 1)


def kuzel(o, x, y):
    o.box((x, y, .025), (.34, .34, .05), ORZ).cyl((x, y, .05), (x, y, .56), .13, .028, ORZ, 9).cyl((x, y, .24), (x, y, .36), .102, .074, BI, 9)


def svetlak(o, x, y, cil, v=3.3):
    """Stavební reflektor na trojnožce; vrátí místo lampy."""
    for a in range(3):
        w = 2 * math.pi * a / 3 + .4
        o.cyl((x + .62 * math.cos(w), y + .62 * math.sin(w), 0), (x, y, v * .52), .022, .022, ZLU, 5)
    o.cyl((x, y, v * .3), (x, y, v), .028, .028, ZLU, 6)
    d = (V(cil) - V((x, y, v))).normalized()
    b = V((-d.y, d.x, 0)).normalized()
    rz = math.degrees(math.atan2(d.y, d.x)) - 90
    for sg in (-1, 1):
        c = V((x, y, v + .10)) + b * sg * .26
        o.box(c, (.42, .16, .32), CB, rz).box(c + d * .085, (.36, .02, .26), LUC, rz)
    return V((x, y, v + .10)) + d * .16


def plot(o):
    def pole(xa, ya, xb, yb):
        A, B = V((xa, ya, 0)), V((xb, yb, 0))
        L_, rz = (B - A).length, math.degrees(math.atan2(yb - ya, xb - xa))
        for z in (.18, 1.15, 2.05):
            o.box((A + B) / 2 + V((0, 0, z)), (L_, .035, .045), MODR, rz)
        o.box((A + B) / 2 + V((0, 0, 2.10)), (L_, .06, .05), SN[0], rz)
        for i in range(int(L_ / .22) + 1):
            p = A.lerp(B, i * .22 / L_)
            o.box(p + V((0, 0, 1.1)), (.016, .016, 1.9), MODR, rz)
        for p in (A, B):
            o.cyl(p, p + V((0, 0, 2.25)), .035, .035, MODR, 6).box(p + V((0, 0, .08)), (.55, .24, .16), BET[1], rz + 90)
    xs = [-3.2, -.9, 1.4]
    for a, b in list(zip(xs, xs[1:])) + [(6.1 + 2.5 * i, 8.6 + 2.5 * i) for i in range(3)]:
        pole(a, 14.0, b, 14.0)
    for i in range(8):
        pole(13.6, 14 - 2.6 * i, 13.6, 14 - 2.6 * (i + 1))
    pole(1.4, 14.0, .5, 11.9), pole(6.1, 14.0, 7.4, 12.0)      # otevřená křídla brány
    for x in (1.4, 6.1):
        for i in range(8):
            o.box((x, 14, .22 + i * .44), (.18, .18, .44), (CEV, BI)[i % 2])
        o.cyl((x, 14, 3.55), (x, 14, 3.62), .13, .13, CB, 8).ball((x, 14, 3.74), (.13, .13, .15), BLIK, 1)
    o.box((3.75, 14, 3.38), (4.9, .10, .52), ZLU)
    return [napis("Brana_t", "STAVBA – VSTUP DO PRÁCE", .30, (3.75, 13.94, 3.38), mat("kal_cerna", "#171C2A"))]


def panelak(o, x, y, w, d, h, svitici=.3):
    o.box((x, y, h / 2), (w, d, h), FAS[int(x) % 6]).box((x, y, h + .15), (w + .3, d + .3, .35), SN[1])
    for p in range(int(h / 2.7)):
        for i in range(int(w / 2.2)):
            xx, z = x - w / 2 + (i + .5) * w / int(w / 2.2), 1.7 + p * 2.7
            o.box((xx, y - d / 2 - .02, z), (1.2, .06, 1.15), (SVIT if random.random() < .5 else SVIT2) if random.random() < svitici else TMA)
        for i in range(int(d / 2.2)):
            yy = y - d / 2 + (i + .5) * d / int(d / 2.2)
            o.box((x - w / 2 - .02, yy, 1.7 + p * 2.7), (.06, 1.2, 1.15), (SVIT if random.random() < .5 else SVIT2) if random.random() < svitici else TMA)


def stavba():
    zeme_stavba()
    o = Obj("Stavba_veci")
    skelet(o)
    kontejner(o)
    plot(o)
    for q in ((.35, 12.6, 20), (7.9, 11.5, -35), (9.4, 1.0, 80)):
        zabrana(o, *q)
    for q in ((2.0, 10.4), (5.5, 10.6), (3.2, 6.7), (7.9, 2.6), (-3.4, 2.9)):
        kuzel(o, *q)
    for x, y, rz in ((5.6, .2, 12), (-4.9, 2.3, -14)):           # palety cihel
        o.box((x, y, .07), (1.25, .9, .12), DRV[0], rz)
        for r_ in range(5):
            for i in range(4):
                for j in range(2):
                    o.box(tuple(V((x, y, .22 + r_ * .17)) + Rz(rz) @ V((-.44 + i * .29, -.2 + j * .4, 0))), (.27, .37, .155), CIH[(i + j + r_) % 3], rz)
        o.box((x, y, 1.03), (1.2, .86, .13), SN[0], rz)
    x, y = -4.3, 3.9                                           # míchačka
    o.cyl((x, y, .85), (x + .30, y - .34, 1.22), .40, .30, ORZ, 10).cyl((x - .22, y + .26, .58), (x, y, .85), .22, .40, ORZ, 10).cyl((x + .30, y - .34, 1.22), (x + .36, y - .41, 1.29), .30, .24, CB, 10)
    o.box((x, y + .1, .32), (.10, .9, .10), MODR, 40).box((x, y, .30), (.7, .10, .10), MODR, 40).cyl((x - .42, y - .1, .22), (x - .36, y - .15, .22), .22, .22, CB, 10).cyl((x + .36, y + .22, .22), (x + .42, y + .17, .22), .22, .22, CB, 10)
    hrouda(o, x - .1, y + .1, .30, .12, z=1.2)
    x, y = 3.6, .1                                             # kolečko
    o.box((x, y, .48), (.62, .86, .30), CEV, 25, 0, 6).box((x, y, .66), (.52, .74, .12), SN[0], 25).cyl((x - .26, y - .62, .2), (x - .18, y - .66, .2), .2, .2, CB, 9)
    for sg in (-1, 1):
        o.cyl((x + sg * .2 + .1, y + .2, .42), (x + sg * .28 + .42, y + 1.0, .62), .022, .022, MODR, 5)
    for q in ((9.6, 3.0, 1.5, 1.0), (8.6, -1.4, 1.2, .8), (-8.2, 1.2, 1.4, .8), (-3.0, 4.35, .55, .42), (10.8, 9.4, 1.7, 1.2), (7.0, -3.6, 1.0, .6), (-1.2, 12.2, .9, .6)):
        hrouda(o, *q)
    o.cyl((-3.0, 4.3, .2), (-2.86, 4.2, 1.35), .022, .022, DRV[0], 6).box((-3.03, 4.32, .28), (.24, .05, .30), MODR, 30)                       # lopata ve sněhu
    x, y = 10.6, 11.6                                          # toi-toi
    o.box((x, y, 1.12), (1.1, 1.1, 2.2), um("s_wc", "#1F9A8A")).box((x, y - .56, 1.08), (.86, .05, 1.9), BI).box((x, y, 2.28), (1.2, 1.2, .16), SN[0]).box((x + .28, y - .6, 1.1), (.08, .04, .16), CB)
    for q in ((-4.4, -1.4, (.6, 3.4, .9)), (8.3, 12.9, (1.5, 5.0, .6))):
        svetlak(o, *q)
    for q in ((15.2, -4.0, 3.4), (15.8, .6, 4.2), (15.4, 4.4, 3.0), (16.0, 9.0, 4.4), (15.3, 12.2, 3.2), (17.6, 6.6, 4.8), (12.2, 21.4, 3.2), (-6.0, 21.6, 3.6)):
        smrk(o, *q)
    for q in ((29, -6, 9, 12, 13), (31, 9, 9, 11, 17), (27, 24, 12, 9, 12), (44, 2, 10, 20, 24), (8, 42, 14, 9, 15), (-10, 44, 12, 9, 19), (24, 46, 11, 9, 22), (-28, 34, 14, 10, 13)):
        panelak(o, *q)
    lucerna(o, .2, 21.0, 1), lucerna(o, 9.2, 21.0, 1), lucerna(o, -9.2, 21.0, 1)
    o.done()
    d = Obj("Stavba_domy")
    x = -17.
    for w, h, f, s, st, dv in ((7.5, 5.3, 1, True, 1., 1), (7.8, 5.0, 2, False, 1., 0), (6.8, 5.4, 5, True, 1.1, 2), (8.2, 4.4, 3, False, 1.1, 1), (6.9, 5.2, 0, True, .9, 0)):
        dum(d, x + w / 2, w, 1, h, f, st, s, dv, .35)
        x += w + .6
    d.done().location.y = 15.4
    sud()


def sud():
    """Sud s ohněm: bok s dírami, kterými je vidět žár."""
    x, y = OHEN[:2]
    o = Obj("Sud")
    PL, ZH = um("s_sud", "#5B3B34", rough=.55, metal=.4), mat("s_zhar", "#FF6A1C", em=2.4)
    o.cyl((x, y, .03), (x, y, .86), .30, .30, PL, 12).cyl((x, y, .84), (x, y, .865), .27, .27, ZH, 12)
    for z in (.30, .58, .85):
        o.cyl((x, y, z - .02), (x, y, z + .02), .315, .315, CB, 12)
    for i in range(12):
        w = 2 * math.pi * (i + .5) / 12
        o.box((x + .296 * math.cos(w), y + .296 * math.sin(w), .20 + .24 * (i % 2)), (.02, .07, .10), ZH, math.degrees(w))
    for i in range(4):
        w = i * 1.7
        o.box((x + .10 * math.cos(w), y + .10 * math.sin(w), .93), (.08, .55, .08), DRV[i % 2], i * 47, 0, 28)
    o.done()


OHEN = (-.62, 3.55, .95)
PLAM = []


def plameny():
    for i, (c, e) in enumerate((("#FF6A14", 2.2), ("#FF9A20", 2.8), ("#FFC652", 3.4), ("#FF7A18", 2.2))):
        PLAM.append(Obj(f"Plamen{i}").cyl((0, 0, 0), (0, 0, .35), .105 - .015 * i, .125 - .015 * i, mat(f"plamen{i}", c, em=e), 6).cyl((0, 0, .35), (0, 0, 1), .125 - .015 * i, .004, mat(f"plamen{i}", c, em=e), 6).done())


def hori(t):
    """Plameny se vlní; vrátí sílu světla ohně."""
    for i, p in enumerate(PLAM):
        v = .40 + .10 * math.sin(t * (9 + i * 2.3) + i * 2) + .06 * math.sin(t * 17 + i)
        w = i * 2.1
        p.matrix_world = T(OHEN[0] + (.09 * math.cos(w) if i != 2 else 0), OHEN[1] + (.09 * math.sin(w) if i != 2 else 0), OHEN[2] - .06) @ R4(9 * math.sin(t * 7 + i * 2), "X") @ R4(9 * math.sin(t * 6 + i), "Y") @ Matrix.Diagonal((1, 1, v * (1.35 if i == 2 else 1.), 1))
    return 1 + .16 * math.sin(t * 13) + .10 * math.sin(t * 23 + 1)


# ============================================================================ noční park
def strom(o, x, y, v, s=0):
    """Holý strom se sněhem na větvích."""
    rr = random.Random(s)
    o.cyl((x, y, -.1), (x + .05 * v, y, v * .45), .055 * v, .038 * v, KMEN, 7)

    def vetev(p, d, l, r_, n):
        q = p + d * l
        o.cyl(p, q, r_, r_ * .6, KMEN, 5)
        if abs(d.z) < .85 and r_ > .012:
            o.cyl(p + V((0, 0, r_)), q + V((0, 0, r_ * .9)), r_ * .8, r_ * .5, SN[0], 4)
        if n:
            for i in range(3 if n > 1 else 2):
                w = rr.uniform(0, 6.28)
                vetev(q, (d + V((math.cos(w), math.sin(w), rr.uniform(.05, .5))) * .75).normalized(), l * rr.uniform(.6, .8), r_ * .55, n - 1)
    for i in range(4):
        w = i * 1.57 + rr.uniform(-.3, .3)
        vetev(V((x + .05 * v, y, v * (.36 + .025 * i))), V((math.cos(w), math.sin(w), .9)).normalized(), v * .24, .024 * v, 2)


def lavicka(o, x, y, sg):
    for z, dy in ((.46, 0), (.46, .16), (.46, -.16), (.74, .26), (.90, .29)):
        o.box((x, y + sg * dy, z), (1.7, .13 if z < .5 else .05, .045 if z < .5 else .12), DRV[0])
    for a in (-.65, .65):
        o.box((x + a, y, .23), (.07, .46, .46), KOV).box((x + a, y + sg * .27, .66), (.07, .06, .62), KOV)
    o.box((x, y, .53), (1.6, .42, .10), SN[0]).box((x, y + sg * .29, .99), (1.66, .10, .07), SN[0])


PARK_LAMPY = [(x, 1.75 if i % 2 else -1.75, 1 if i % 2 else -1) for i, x in enumerate((-7, 1, 9, 17, 25, 33, 41, 49))]


def park():
    o, K = Obj("Park"), .8
    X, Y = [-14 + K * i for i in range(100)], [-13.6 + K * i for i in range(35)]
    h = lambda x, y: .10 * sum2(x, y) * min(1, max(.1, (abs(y) - 1.0) / 2)) + .16 * min(1, max(0, (abs(y) - 1.05) / .5)) + .5 * max(0, (abs(y) - 7) / 6)
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            q = [(x, y, h(x, y)) for x, y in ((X[i], Y[j]), (X[i + 1], Y[j]), (X[i + 1], Y[j + 1]), (X[i], Y[j + 1]))]
            m = CHO if abs(Y[j] + K / 2) < 1.2 else SN
            o.poly(q[:3], m[(i * 7 + j * 3) % len(m)]).poly([q[0], q[2], q[3]], m[(i * 5 + j * 3 + 1) % len(m)])
    for i in range(34):
        sg, x = (-1) ** i, -10 + i * 1.9
        y = sg * random.uniform(3.0, 8.5)
        if i % 3 == 0:
            smrk(o, x, y, random.uniform(2.6, 5.))
        else:
            strom(o, x, y, random.uniform(4., 6.), i)
    for i in range(26):
        smrk(o, -8 + i * 2.7, (-1) ** i * random.uniform(10, 13), random.uniform(4, 6.5))
    for q in PARK_LAMPY:
        lucerna(o, *q)
    for i, (x, sg) in enumerate(((5, -1), (13, 1), (21, -1), (29, 1), (37, -1))):
        lavicka(o, x, sg * 2.0, sg)
    sx, sy = 15.6, -2.5                                        # sněhulák
    o.ball((sx, sy, .42), (.40, .40, .36), SN[0]).ball((sx, sy, .98), (.29, .29, .27), SN[0]).ball((sx, sy, 1.40), (.21, .21, .20), SN[0])
    o.cyl((sx - .18, sy, 1.40), (sx - .44, sy, 1.37), .035, .004, BAREV[0], 6).cyl((sx, sy, 1.56), (sx, sy, 1.60), .24, .24, KOV, 8).cyl((sx, sy, 1.60), (sx, sy, 1.86), .16, .15, KOV, 8)
    for a in (-.07, .07):
        o.ball((sx - .19, sy + a, 1.46), (.026,) * 3, KOV, 1)
    o.done()
    kz = paprsky("Kuzel_park", 2.75, .12, 1.15, "#FFC57A", .20)
    for i, (x, y, sg) in enumerate(PARK_LAMPY):
        c = kz if i == 0 else kz.copy()
        if i:
            sc.collection.objects.link(c)
        c.location = (x, y - sg * .45, 2.98)


# ============================================================================ zastávka na noční ulici
def zastavka(x, y):
    o = Obj("Zastavka")
    MO, ZL = um("z_modra", "#1F58B5"), um("z_zluta", "#FFD22E", em=.4)
    o.cyl((x, y, 0), (x, y, 2.9), .04, .04, MODR, 8).box((x - .02, y, 2.55), (.05, .86, .62), ZL).box((x - .03, y, 2.0), (.05, .60, .34), BI)
    o.box((x + .2, y - 1.3, .46), (.40, 1.5, .06), DRV[0]).box((x + .2, y - 1.3, .54), (.36, 1.4, .09), SN[0])
    o.done()
    napis("Zast_t", "BUS", .34, (x - .055, y, 2.55), mat("kal_cerna", "#171C2A"), (90, 0, -90))
    napis("Zast_t2", "zastávka", .12, (x - .065, y, 2.0), mat("kal_modra", "#1F4FA0"), (90, 0, -90))


# ============================================================================ obloha: dvě nálady, hvězdy a padající hvězdy
def svet(jm, ramp, sila, zare_smer=None, zare=None):
    W = bpy.data.worlds.new(jm)
    W.use_nodes = True
    nt = W.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc, sx, cr = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], cr.inputs[0])
    e = cr.color_ramp.elements
    for p, c in ramp:
        q = e[0] if p == 0 else e[len(e) - 1] if p == 1 else e.new(p)
        q.color = srgb(c)
    vysl = cr.outputs[0]
    if zare:                                                   # záře nad obzorem v jednom směru
        dp, mr, mx = (nt.nodes.new("ShaderNode" + n) for n in ("VectorMath", "MapRange", "Mix"))
        dp.operation, dp.inputs[1].default_value = "DOT_PRODUCT", V(zare_smer).normalized()
        nt.links.new(tc.outputs["Generated"], dp.inputs[0])
        nt.links.new(dp.outputs["Value"], mr.inputs[0])
        mr.inputs[1].default_value, mr.inputs[2].default_value, mr.interpolation_type = .84, 1.0, "SMOOTHERSTEP"
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs[0], mx.inputs[0])
        nt.links.new(vysl, mx.inputs[6])
        mx.inputs[7].default_value = srgb(zare)
        vysl = mx.outputs[2]
    nt.links.new(vysl, bg.inputs[0])
    bg.inputs[1].default_value = sila
    return W


W_STAVBA = svet("Pred_svitanim", ((0., "#7F86BE"), (.08, "#5F74B4"), (.22, "#3A5699"), (.5, "#20397A"), (1., "#142659")), .62, (1, .10, .0), "#D88E93")
W_NOC = svet("Noc", ((0., "#33467F"), (.10, "#22356C"), (.35, "#142350"), (1., "#0B1536")), .50)


def hvezdy():
    n, rr = 460, np.random.default_rng(5)
    a, z = rr.random(n) * 2 * math.pi, .10 + .88 * rr.random(n)
    P = np.stack([np.cos(a) * np.sqrt(1 - z ** 2), np.sin(a) * np.sqrt(1 - z ** 2), z], 1) * 300
    m = mat("hvezda", "#EAF1FF", em=3.2)
    m.cycles.emission_sampling = "NONE"
    R = Roj("Hvezdy", n, m, hruby=False)
    R.set(P, .16 + .62 * rr.random(n) ** 5 + .10 * (z < .5))
    mes = Obj("Mesic").ball((0, 0, 0), (9.5,) * 3, mat("mesic", "#FFF3CF", em=2.4), 3).done()
    mes.data.materials[0].cycles.emission_sampling = "NONE"
    for o in (R.o, mes):
        for v in ("diffuse", "shadow"):
            setattr(o, "visible_" + v, False)
    return R, mes


LETAVICE = []


def letavice():
    for i in range(3):
        o = paprsky(f"Letavice{i}", 34, .55, .02, "#CFE2FF", 3.2)
        o.visible_glossy = True
        o.data.materials[0].cycles.emission_sampling = "NONE"
        h = Obj(f"Letavice_hlava{i}").ball((0, 0, 0), (.85,) * 3, mat("letavice", "#FFFFFF", em=6), 1).done()
        h.parent = o
        h.visible_diffuse = h.visible_shadow = False
        LETAVICE.append(o)


def padaji(t, oci, kdy):
    """Padající hvězdy: kdy = [(čas, azimut°, výška°, směr pádu°, délka letu)], vidí je jen kamera na místě oci."""
    ted = [q for q in kdy if 0 <= t - q[0] < .85][:3]
    for i, o in enumerate(LETAVICE):
        o.hide_render = o.children[0].hide_render = i >= len(ted)
        if i < len(ted):
            t0, az, vy, sm, dr = ted[i]
            u = (t - t0) / .85
            s = Rz(az) @ V((1, 0, 0))
            bok, nah = V((0, 0, 1)).cross(s).normalized(), V((0, 0, 1))
            d = (bok * math.cos(rad(sm)) + nah * math.sin(rad(sm))).normalized()
            p = V(oci) + (s * math.cos(rad(vy)) + nah * math.sin(rad(vy))) * 280 + d * dr * 5 * (u - .5) * (1.2 - .2 * u)
            z = math.sin(math.pi * min(1, u * 1.15 + .04)) ** .7
            o.matrix_world = T(*p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((max(.05, z), max(.05, z), max(.05, z), 1))


# ============================================================================ mlha podle místa
def nastav_mlhu(barva, dosah):
    """Přebarví opar ve všech materiálech, které ho mají (mění se jen při střihu na jiné místo)."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        mx = next((n for n in m.node_tree.nodes if n.type == "MIX_SHADER"), None)
        if mx is None or not mx.inputs[0].is_linked or not mx.inputs[2].is_linked:
            continue
        em, po = mx.inputs[2].links[0].from_node, mx.inputs[0].links[0].from_node
        if em.type != "EMISSION" or po.type != "MATH" or not any(n.type == "CAMERA" for n in m.node_tree.nodes):
            continue                                           # obrys postav má podobné zapojení, ale není to mlha
        em.inputs[0].default_value = srgb(barva)
        po.inputs[0].links[0].from_node.inputs[1].default_value = dosah


def zare(prah=1.25, sila=.6):
    """Záře kolem světel (jen to, co je jasnější než sníh)."""
    g = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, go = (g.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for n, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", prah), ("Strength", sila), ("Size", .55), ("Saturation", 1.0)):
        next(i for i in gl.inputs if i.name == n).default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs[0])
    g.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group, sc.render.use_compositing = g, True
    sc.render.compositor_device = "CPU"                        # stroj nemá grafickou kartu
