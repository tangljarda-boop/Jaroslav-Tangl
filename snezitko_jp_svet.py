"""
Japonsko uvnitř sněžítka (film „Japonsko: 108 úderů a zlozvyky“): zasněžený chrámový dvůr v noci – zvonice s bronzovým zvonem a kládou na lanech,
dům s verandou, papírovými stěnami a stolkem kotacu, červená brána torii, pagoda, kamenné lucerny, borovice, bambus, můstek, lampiony, tiché rodiny
s lucerničkami a v dálce Fudži s měsícem.      Zkouška:  DIL=jp blender -b --factory-startup -P snezitko_jp_svet.py -- výstup.png záběr
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils.geometry import tessellate_polygon          # noqa: E402
from snezitko_spolecne import *          # noqa: E402,F403

mlha(52., "#33428C", "#7A5E92", .72)
# ============================================================================ povrchy (rumělka, starozlatá, vaječná skořápka, indigo a sníh)
DRE, DRE2, VER = D.pbr("jp_drevo", "#8E6040", "prkna", 1.3, 1.1, (.55, .9), .35), D.pbr("jp_drevo2", "#53372C", "prkna", 1.3, 1.1, (.6, .95), .3), D.pbr("jp_veranda", "#C28A55", "prkna", 1.5, .6, (.16, .42), .3)
KAM, KAM2, TAS = D.pbr("jp_kamen", "#A3AAC2", "kamen", 1.5, 1.2, (.6, .95), .25), D.pbr("jp_kamen2", "#7A83A2", "kamen", 1.2, 1.2, (.6, .95), .25), D.pbr("jp_tasky", "#4B5677", "tasky", 1.5, 1.2, (.35, .75), .1)
OMT = D.pbr("jp_omitka", "#EADFC6", "omitka", 2.2, 1., (.7, 1.), .1)
CRV, CRV2, ZLT, TMA, LAK = D.sm("jp_cerv", "#E2452B", .42), D.sm("jp_cerv2", "#B32E1E", .5), D.sm("jp_zlato", "#F4BE4A", .28, .7, .15), D.sm("jp_tma", "#1C2038", .5), D.sm("jp_lak", "#5A1720", .18)
PAP, PAP2, BRO, BRO2 = D.sm("jp_papir", "#FFE4B4", .8, em=.95), D.sm("jp_papir2", "#FFEFD2", .85, em=.42), D.sm("jp_bronz", "#8C7A4E", .34, .7), D.sm("jp_bronz2", "#6B6A4C", .42, .65)
LAM, SVI, LANO, TATA, TATO = D.sm("jp_lampion", "#FF4B2A", .7, em=1.35), D.sm("jp_svetlo", "#FFC163", em=3.4), D.sm("jp_lano", "#D9BC83", .9), D.sm("jp_tatami", "#C6B878", .9), D.sm("jp_tatami_lem", "#2F4A3C", .8)
BAM, BAM2, JEH, KMN = D.sm("jp_bambus", "#6FA556", .5), D.sm("jp_bambus2", "#4C8448", .6), D.sm("jp_jehlici", "#2C6650", .9), D.pbr("jp_kmen", "#6A4A3A", "kura", .9, 1.2, (.7, 1.), .35)
LED, BIL_, IND = D.sm("jp_led", "#8FB4E8", .10), D.sm("jp_bila", "#FBF6EA", .7), D.sm("jp_indigo", "#24397E", .7)
SNE = D.SN
PISMO_JP = bpy.data.fonts.load("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", check_existing=True)


def kandzi(g, txt, vel, M, m, na=lambda p: p, svisle=False):
    """Japonský nápis jako plošky přímo v síti; svisle = znaky pod sebou."""
    t = napis("t", "\n".join(txt) if svisle else txt, vel, (0, 0, 0), m, (0, 0, 0))
    t.data.font, t.data.extrude, t.data.resolution_u, t.data.space_line = PISMO_JP, 0, 1, 1.0
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in me.polygons:
        g.poly([na(M @ me.vertices[i].co) for i in p.vertices], m)
    bpy.data.objects.remove(t)


_sum = lambda x, y: math.sin(x * 1.3 + 2 * math.sin(y * .7)) * math.cos(y * 1.1 - x * .4)
hrb = lambda x, y: .10 * (1 + _sum(x, y)) * min(1, max(0, (math.hypot(x, y + 1) - 7.5) / 3)) + .10 * max(0, math.hypot(x, y) - 12.6) ** 2      # sníh se zvedá ke sklu


# ============================================================================ střecha s vytočenými rohy
def strecha_jp(g, c, a, b, r_, h, zd=.38, prof=1.55, nu=7, ns=10, zebra=.40, krokve=True, snih=.10, tas=TAS, u0=.13):
    """Prohnutá střecha: okap 2a × 2b, hřeben 2r podél x, výška h; žebra tašek, sníh a pod okapem krokve."""
    c = V(c)

    def bod(st, s, u, o=0.):
        ex, ey = ((s * a, -b), (a, s * b), (-s * a, b), (-a, -s * b))[st]
        hx = {0: s * r_, 1: r_, 2: -s * r_, 3: -r_}[st]
        z = h * u ** prof + zd * abs(s) ** 3.4 * (1 - u) ** 2
        return c + V((ex + (hx - ex) * u, ey * (1 - u), z + o))
    for st in range(4):
        for i in range(ns):
            for j in range(nu):
                s0, s1, v0, v1 = -1 + 2 * i / ns, -1 + 2 * (i + 1) / ns, j / nu, (j + 1) / nu
                g.poly([bod(st, s0, v0), bod(st, s1, v0), bod(st, s1, v1), bod(st, s0, v1)], tas)
                if j < 3:
                    g.poly([bod(st, s0, v0, -.13), bod(st, s0, v1, -.13), bod(st, s1, v1, -.13), bod(st, s1, v0, -.13)], DRE2)
            g.poly([bod(st, s0, 0, -.13), bod(st, s1, 0, -.13), bod(st, s1, 0), bod(st, s0, 0)], DRE2)
        if snih:                                               # sněhová peřina s nerovným krajem
            n2 = ns * 2
            kraj = lambda i: u0 + .05 * math.sin(i * 2.1 + st) + .03 * math.sin(i * 4.7)
            for i in range(n2):
                s0, s1, k0, k1 = -1 + 2 * i / n2, -1 + 2 * (i + 1) / n2, kraj(i) if 0 < i else u0, kraj(i + 1) if i + 1 < n2 else u0
                f = lambda s, k_, u, o: bod(st, s, k_ + (1 - k_) * u, o)
                for u, v in ((0, .35), (.35, .7), (.7, 1.)):
                    g.poly([f(s0, k0, u, snih), f(s1, k1, u, snih), f(s1, k1, v, snih), f(s0, k0, v, snih)], SNE[0])
                g.poly([f(s0, k0, -.02, .015), f(s1, k1, -.02, .015), f(s1, k1, 0, snih), f(s0, k0, 0, snih)], SNE[1])
        if zebra:
            L, rl = (a, r_) if st % 2 == 0 else (b, 0)
            n = int(2 * L / zebra)
            for i in range(1, n):
                x = -L + 2 * L * i / n
                um = min(1., (L - abs(x)) / max(L - rl, 1e-6)) * (.40 if snih else 1.)
                P = [bod(st, max(-1, min(1, x / (L + (rl - L) * u))), u, .015) for u in (um * j / 3 for j in range(4))]
                for p, q in zip(P, P[1:]):
                    g.cyl(p, q, .045, .045, tas, 5)
                g.ball(P[0], (.062,) * 3, KAM2, 1)
        if krokve:
            L = a if st % 2 == 0 else b
            for i in range(1, int(2 * L / .42)):
                s = -1 + 2 * i / int(2 * L / .42)
                p, q = bod(st, s, .012, -.19), bod(st, s, .30, -.17)
                g.cyl(p, q, .036, .036, DRE, 4)
    for sg in (-1, 1):                                         # nároží a hřeben
        for st, s in (((0, sg), (2, -sg)) if r_ or sg > 0 else ((0, sg), (2, -sg))):
            P = [bod(st, s, u, .07) for u in (0, .15, .35, .6, .8, 1.)]
            for p, q in zip(P, P[1:]):
                g.cyl(p, q, .085, .085, KAM2, 6)
                if snih:
                    g.cyl(p + V((0, 0, .08)), q + V((0, 0, .08)), .075, .075, SNE[0], 5)
            g.cyl(P[0], P[0] + (P[0] - P[1]).normalized() * .16 + V((0, 0, .12)), .08, .03, KAM2, 6)
    if r_:
        p, q = c + V((-r_ - .15, 0, h + .10)), c + V((r_ + .15, 0, h + .10))
        g.box((p + q) / 2, (2 * r_ + .3, .26, .30), KAM2).box((p + q) / 2 + V((0, 0, .20)), (2 * r_ + .2, .34, .14), SNE[0])
        for e, sg in ((p, -1), (q, 1)):
            g.box(e + V((sg * .02, 0, .14)), (.16, .34, .46), KAM2).box(e + V((sg * .02, 0, .42)), (.10, .16, .18), KAM2)
    return g


# ============================================================================ zem, kamenná cesta, rybníček s můstkem
def zeme():
    g = Obj("Snih_zem")
    n, R = 48, [0, 1.6, 3.2, 4.8, 6.4, 8, 9.6, 11, 12.4, 13.6, 14.7, R_ZEM]
    f = lambda i, r_: (r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), hrb(r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n)))
    for r0, r1 in zip(R, R[1:]):
        for i in range(n):
            g.poly([f(i, r0), f(i, r1), f(i + 1, r1), f(i + 1, r0)] if r0 else [f(0, 0), f(i, r1), f(i + 1, r1)], SNE[(i * 7 + int(r1 * 3)) % 3 > 1])
    mest("zem", g)
    g, q = Obj("Cesta"), random.Random(5)
    for P in ([(-3.6, -13.0), (-3.6, -6.0), (-3.8, -2.0), (-4.4, 1.6)], [(-3.7, -3.0), (-1.4, -1.9), (.8, -.6), (3.4, .9), (6.6, 1.35)]):
        for a, b in zip(P, P[1:]):
            a, b = V((*a, 0)), V((*b, 0))
            e = (b - a).normalized()
            s, m = V((-e.y, e.x, 0)), round((b - a).length / .72)
            for i in range(m):
                p = a.lerp(b, (i + .5) / m)
                d = q.uniform(-.25, .25)
                for sg in (-1, 1):
                    if q.random() < .94:
                        w_ = .72 - sg * d
                        c = p + s * sg * (.80 - w_ / 2 + .05)
                        g.box((c.x, c.y, .012 + q.uniform(0, .018)), (.62, w_, .07), (KAM, KAM2)[q.random() < .3], rz=math.degrees(math.atan2(e.y, e.x)) + q.uniform(-3, 3))
                        if q.random() < .35:
                            g.ball((c.x + q.uniform(-.2, .2), c.y + q.uniform(-.2, .2), .035), (q.uniform(.14, .28), q.uniform(.10, .22), .045), SNE[0], 1)
    mest("zem", g, .012)
    g = Obj("Rybnicek")                                        # zamrzlý rybníček s kameny a červený obloukový můstek
    C, ob = V((1.0, -4.6, 0)), lambda i, k_: (1.0 + (2.5 * k_ + .22 * math.sin(i * 2.3)) * math.cos(2 * math.pi * i / 18), -4.6 + (1.55 * k_ + .16 * math.sin(i * 1.7)) * math.sin(2 * math.pi * i / 18))
    g.poly([(*ob(i, 1.), .016) for i in range(18)], LED)
    for i in range(18):
        x, y = ob(i, 1.06)
        g.ball((x, y, .05), (q.uniform(.18, .32), q.uniform(.16, .28), q.uniform(.12, .22)), KAM2 if i % 3 else KAM, 1).ball((x, y, .14), (.20, .18, .10), SNE[0], 1)
    mest("zahrada", g)
    g, n = Obj("Mustek"), 12
    m_ = lambda u, x, z=0.: V((1.0 + x, -4.6 - 2.1 + 4.2 * u, .12 + 1.02 * math.sin(math.pi * u) + z))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for sg in (-1, 1):
            g.cyl(m_(a, sg * .62, -.05), m_(b, sg * .62, -.05), .075, .075, CRV2, 6), g.cyl(m_(a, sg * .62, .62), m_(b, sg * .62, .62), .045, .045, CRV, 6), g.cyl(m_(a, sg * .62, .36), m_(b, sg * .62, .36), .026, .026, CRV, 5)
            g.cyl(m_(a, sg * .62, .67), m_(b, sg * .62, .67), .035, .035, SNE[0], 5)
        p = m_((a + b) / 2, 0)
        g.box(p, (1.24, .335, .05), CRV2, rx=math.degrees(math.atan2(m_(b, 0).z - m_(a, 0).z, 4.2 / n))).box(p + V((0, 0, .045)), (.92, .335, .05), SNE[0], rx=math.degrees(math.atan2(m_(b, 0).z - m_(a, 0).z, 4.2 / n)))
    for u in (0, .25, .5, .75, 1.):
        for sg in (-1, 1):
            p = m_(u, sg * .62)
            g.cyl(p - V((0, 0, .12)), p + V((0, 0, .70)), .052, .052, CRV, 8).ball(p + V((0, 0, .77)), (.062, .062, .078), ZLT, 1).cyl(p + V((0, 0, .82)), p + V((0, 0, .90)), .022, .004, ZLT, 6)
    mest("zahrada", g)


# ============================================================================ brána torii
XT, YT = -3.6, -5.6


def torii():
    g = Obj("Torii")
    hr = lambda x: 4.60 + .34 * (abs(x) / 3.1) ** 2.6
    for sg in (-1, 1):
        g.cyl((XT + sg * 2.22, YT, 0), (XT + sg * 2.02, YT, 4.36), .225, .195, CRV, 12).cyl((XT + sg * 2.22, YT, 0), (XT + sg * 2.20, YT, .55), .262, .255, TMA, 12).cyl((XT + sg * 2.22, YT, -.05), (XT + sg * 2.22, YT, .12), .36, .34, KAM, 10)
        g.cyl((XT + sg * 2.035, YT, 4.18), (XT + sg * 2.02, YT, 4.36), .27, .29, TMA, 12)
    g.box((XT, YT, 3.42), (5.35, .17, .32), CRV)
    for sg in (-1, 1):
        g.box((XT + sg * 1.86, YT, 3.62), (.22, .24, .10), TMA)
    for i in range(12):
        x0, x1 = -3.0 + .5 * i, -2.5 + .5 * i
        for dz0, dz1, sy, m in ((0, .20, .17, CRV), (.20, .40, .23, CRV), (.40, .50, .30, TMA)):
            P = [(x, y, z) for x, y, z in ((x0, -sy, hr(x0) + dz0 - .22), (x1, -sy, hr(x1) + dz0 - .22), (x1, -sy, hr(x1) + dz1 - .22), (x0, -sy, hr(x0) + dz1 - .22))]
            A_ = [V((XT + x, YT + y, z)) for x, y, z in P]
            B_ = [V((XT + x, YT - y, z)) for x, y, z in P]
            g.poly(A_, m), g.poly(B_[::-1], m), g.poly([A_[3], A_[2], B_[2], B_[3]], m), g.poly([A_[1], A_[0], B_[0], B_[1]], m)
            if i in (0, 11):
                j = (0, 3) if i == 0 else (1, 2)
                g.poly([A_[j[0]], A_[j[1]], B_[j[1]], B_[j[0]]], m)
    g.box((XT, YT, 3.93), (.86, .10, .74), ZLT).box((XT, YT - .058, 3.93), (.70, .02, .58), TMA)
    kandzi(g, "大晦日", .225, T(XT, YT - .075, 3.93) @ R4(90, "X"), ZLT)
    n = 22                                                     # posvátné lano šimenawa s papírovými blesky
    l_ = lambda u: V((XT - 1.95 + 3.9 * u, YT - .20, 3.18 - .42 * 4 * u * (1 - u)))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        r_ = .055 + .055 * math.sin(math.pi * (a + b) / 2)
        for f in (0, math.pi):
            o = lambda u, f=f: l_(u) + V((0, .5 * r_ * math.cos(u * 30 + f), .5 * r_ * math.sin(u * 30 + f)))
            g.cyl(o(a), o(b), r_ * .62, r_ * .62, LANO, 5)
    for u in (.2, .4, .6, .8):
        p, x = l_(u) - V((0, .02, .08)), .0
        for j in range(4):
            sg = (-1) ** j
            g.poly([p + V((x - .055, 0, -.12 * j)), p + V((x + .055, 0, -.12 * j)), p + V((x + .055 + sg * .05, -.01, -.12 * j - .13)), p + V((x - .055 + sg * .05, -.01, -.12 * j - .13))], BIL_)
            x += sg * .05
        g.cyl(p + V((-.02, 0, .06)), p + V((-.02, 0, -.08)), .012, .012, LANO, 4)
    mest("torii", g)
    g = Obj("Snih_torii")                                      # sníh na bráně: jednou sjede tátovi na hlavu
    for i in range(12):
        x0, x1 = -3.05 + .508 * i, -2.542 + .508 * i
        z0, z1, v0, v1 = hr(x0) + .28, hr(x1) + .28, .20 + .05 * math.sin(i * 1.7), .20 + .05 * math.sin((i + 1) * 1.7)
        P = [((x0, -.33, z0), (x1, -.33, z1)), ((x0, -.30, z0 + v0 * .8), (x1, -.30, z1 + v1 * .8)), ((x0, 0, z0 + v0), (x1, 0, z1 + v1)), ((x0, .30, z0 + v0 * .8), (x1, .30, z1 + v1 * .8)), ((x0, .33, z0), (x1, .33, z1))]
        for (a, b), (c, d) in zip(P, P[1:]):
            g.poly([a, b, d, c], SNE[0])
        g.poly([P[0][0], P[4][0], P[4][1], P[0][1]], SNE[1])
        for j, k_ in ((0, 0), (11, 1)):
            if i == j:
                g.poly([p[k_] for p in P], SNE[0])
    return mest("torii", g)


# ============================================================================ zvonice: zvon bonšó a kláda šumoku na lanech
XZ, YZ, ZZ = -4.4, 4.6, 1.42                                   # osa zvonu a výška jeho okraje
R_ZV, UDERNA = .66, 1.90                                       # poloměr zvonu, výška úderu


def zvonice():
    g = Obj("Zvonice")
    for i, (a, z0, z1) in enumerate(((3.05, 0, .20), (2.75, .20, .42))):
        g.box((XZ, YZ, (z0 + z1) / 2), (2 * a, 2 * a, z1 - z0), KAM if i else KAM2)
    for i in range(9):                                         # schůdek, hrany a sníh na podezdívce
        a = 2 * math.pi * i / 9 + .4
        g.ball((XZ + 2.55 * math.cos(a), YZ + 2.45 * math.sin(a), .43), (.42, .34, .07), SNE[0], 1)
    g.box((XZ, YZ - 3.25, .10), (1.9, .50, .20), KAM)
    sl = lambda sx, sy, z: V((XZ + sx * (1.92 - .13 * z / 4), YZ + sy * (1.92 - .13 * z / 4), z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.cyl(sl(sx, sy, .42), sl(sx, sy, 4.05), .175, .160, CRV, 10).cyl(sl(sx, sy, .40), sl(sx, sy, .62), .25, .22, KAM, 8).cyl(sl(sx, sy, .62), sl(sx, sy, .80), .19, .19, ZLT, 10)
            g.box(sl(sx, sy, 4.02), (.46, .46, .16), CRV2).box(sl(sx, sy, 3.86), (.34, .34, .12), CRV)
    for z, v, m in ((3.62, .24, CRV), (4.20, .26, CRV2)):
        for sg in (-1, 1):
            a = 1.92 - .13 * z / 4
            g.box((XZ, YZ + sg * a, z), (2 * a + .9, .17, v), m).box((XZ + sg * a, YZ, z), (.17, 2 * a + .9, v), m)
            for e in (-1, 1):
                g.box((XZ + e * (a + .45), YZ + sg * a, z), (.03, .19, v + .02), ZLT).box((XZ + sg * a, YZ + e * (a + .45), z), (.19, .03, v + .02), ZLT)
    g.box((XZ, YZ, 4.12), (3.9, .30, .32), DRE).box((XZ, YZ, 4.12), (.30, 3.9, .28), DRE)      # nosník zvonu
    for x in (-.42, .42):
        g.box((XZ + x, YZ - 1.0, 4.36), (.13, 4.6, .15), DRE)
    for i in range(5):                                         # malované konzoly pod střechou
        for sg in (-1, 1):
            x = -1.44 + .72 * i
            g.box((XZ + x, YZ + sg * 1.82, 4.42), (.24, .40, .12), ZLT).box((XZ + x, YZ + sg * 1.90, 4.52), (.34, .52, .10), CRV)
    strecha_jp(g, (XZ, YZ, 4.62), 3.35, 3.35, 1.15, 2.15, .55, 1.5, zebra=.42)
    for sg in (-1, 1):
        lampion(g, V((XZ + sg * 1.30, YZ - 2.05, 3.16)), .23, "祭")
        g.cyl((XZ + sg * 1.30, YZ - 2.05, 3.44), (XZ + sg * 1.30, YZ - 2.05, 3.62), .008, .008, TMA, 4)
    mest("zvonice", g)
    P = [(.60, .00), (.66, .00), (.665, .07), (.625, .16), (.60, .45), (.585, .80), (.575, 1.15), (.56, 1.34), (.50, 1.50), (.36, 1.62), (.16, 1.68), (0, 1.69)]
    g = rot(Obj("Zvon"), P, BRO, 28)
    g = rot(g, [(.60, .0), (.57, .3), (.54, 1.0), (.50, 1.35), (0, 1.5)], TMA, 28)
    for z, r_ in ((.30, .622), (.52, .606), (1.00, .590), (1.30, .572)):
        g = rot(g, [(r_ - .01, z - .035), (r_ + .012, z - .025), (r_ + .012, z + .025), (r_ - .01, z + .035)], BRO2, 28)
    for i in range(4):                                         # svislé pásy, 4 pole po 27 hrbolcích = 108
        a = rad(45 + 90 * i)
        for d in (-.05, .05):
            for z0, z1 in ((.17, .98), (1.02, 1.36)):
                g.cyl((.60 * math.cos(a + d), .60 * math.sin(a + d), z0), (.578 * math.cos(a + d), .578 * math.sin(a + d), z1), .012, .012, BRO2, 4)
        for r0 in range(3):
            for c0 in range(9):
                b = rad(90 * i - 34 + 68 * c0 / 8)
                g.ball((.585 * math.cos(b), .585 * math.sin(b), 1.075 + .082 * r0), (.021, .021, .021), BRO, 1)
    for i in range(16):                                        # lotosový terč, kam bije kláda
        a = 2 * math.pi * i / 16
        g.ball((.085 * math.cos(a), -.605, .48 + .085 * math.sin(a)), (.026, .022, .026), ZLT, 1)
    g.cyl((0, -.58, .48), (0, -.63, .48), .068, .060, ZLT, 12)
    for a, b, c in (((-.16, 0, 1.62), (-.13, 0, 1.86), .055), ((.16, 0, 1.62), (.13, 0, 1.86), .055), ((-.13, 0, 1.86), (.13, 0, 1.86), .055), ((0, 0, 1.86), (0, 0, 2.66), .035)):
        g.cyl(a, b, c, c, BRO2, 7)
    kandzi(g, "除夜", .24, T(0, 0, .74) @ R4(90, "X"), ZLT, lambda p: V((.601 * math.sin(p.x / .60), -.601 * math.cos(p.x / .60), p.z)))
    ZV = mest("zvonice", g)
    g = Obj("Klada").cyl((0, 0, 0), (0, -2.75, 0), .150, .150, DRE, 12).cyl((0, .03, 0), (0, -.14, 0), .158, .165, DRE2, 12).cyl((0, -2.62, 0), (0, -2.80, 0), .162, .150, DRE2, 12)
    for y in (-.55, -2.20):
        for d in (-.05, .05):
            g.cyl((0, y + d - .02, 0), (0, y + d + .02, 0), .172, .172, LANO, 10)
    g.cyl((0, -1.55, -.14), (0, -1.55, -1.15), .018, .018, LANO, 6).cyl((0, -1.55, -1.10), (0, -1.55, -1.30), .035, .055, CRV, 7)
    KL = mest("zvonice", g)
    LA = [mest("zvonice", Obj("Lano").cyl((0, 0, 0), (0, 0, 1), .020, .020, LANO, 5)) for _ in range(4)]
    return ZV, KL, LA


def mezi(o, a, b):
    """Jednotkový válec natáhne mezi dva body."""
    a, b = V(a), V(b)
    o.matrix_world = T(*a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (b - a).length, 1))


KLID = -.62                                                    # klidová mezera mezi kládou a zvonem
DUTI = lambda t, z: math.exp(-1.5 * (t - z)) if t >= z else 0.      # dozvuk úderu


def rozhoupani(t):
    """Posun klády od místa úderu (0 = dotek zvonu)."""
    if GEJZIR[0] - .2 <= t < GEJZIR[1] + .5:                   # ráz na ráz
        return -.42 + .42 * math.cos(2 * math.pi * (t - UDER[-1]) / .36) if t < GEJZIR[1] else kk(t, (GEJZIR[1], -.4), (GEJZIR[1] + .5, KLID))
    if t >= T_108 - 1.9:
        return kk(t, (T_108 - 1.9, KLID), (T_108 - 1.05, -1.65, "o"), (T_108 - .52, -1.72), (T_108, 0., "i"), (T_108 + .5, -.75, "o"), (T_108 + 1.2, KLID))
    s = KLID
    for z in UDER:
        if z - .75 <= t < z + 1.0:
            s = kk(t, (z - .75, KLID), (z - .30, KLID - .55, "o"), (z, 0., "i"), (z + .35, KLID - .20, "o"), (z + 1.0, KLID))
    return s


def zvoni(t, sila=1.):
    """Kláda i zvon v čase t; vrací matici klády (místo, kam se dá sednout)."""
    s = rozhoupani(t)
    uz = [z for z in (*UDER, T_108) if t >= z]
    u = t - uz[-1] if uz else 9
    ot = (2.2 if uz and uz[-1] == T_108 else 1.) * sila * math.exp(-1.3 * u) if uz else 0.
    if GEJZIR[0] <= t < GEJZIR[1]:
        ot, u = 1.2, t - GEJZIR[0]
    ZVON.matrix_world = T(XZ, YZ, ZZ + 1.86) @ R4(2.6 * ot * math.sin(2 * math.pi * 1.4 * u), "X") @ T(.006 * ot * math.sin(u * 90), 0, -1.86)
    L_, y0 = 2.25, YZ - R_ZV - .02
    zdv = L_ - math.sqrt(max(.1, L_ ** 2 - s * s))
    X = T(XZ, y0 + s, UDERNA + zdv)
    KLADA.matrix_world = X
    for i, y in enumerate((-.55, -2.20)):
        for j, x in enumerate((-.42, .42)):
            mezi(LANA[2 * i + j], X @ V((x * .30, y, .10)), (XZ + x, y0 + KLID + y + .3, 4.30))
    return X


# ============================================================================ drobná architektura zahrady
def lampion(g, c, r_, txt=None):
    """Papírový lampion čóčin: žebrované bříško, černé věnce a třáseň."""
    c, n, m = V(c), 9, 12
    R = [(r_ * (.50 + .50 * math.sin(math.pi * i / n) ** .65) * (1 if i % 2 else .955), r_ * (-1.12 + 2.24 * i / n)) for i in range(n + 1)]
    rot(g, R, LAM, m, c)
    for s in (-1, 1):
        g.cyl(c + V((0, 0, s * r_ * 1.10)), c + V((0, 0, s * r_ * 1.30)), r_ * .52, r_ * .50, TMA, 10)
    g.cyl(c - V((0, 0, r_ * 1.30)), c - V((0, 0, r_ * 1.85)), r_ * .06, r_ * .10, ZLT, 5)
    if txt:
        kandzi(g, txt, r_ * .95, T(*c) @ R4(90, "X"), TMA, lambda p: V((p.x, c.y - math.sqrt(max(1e-4, (r_ * 1.02) ** 2 - (p.x - c.x) ** 2)), p.z)))
    return g


def toro(g, x, y, v=1.):
    """Kamenná lucerna tóró se sněhovou čepicí."""
    z = hrb(x, y)
    b = lambda r0, r1, z0, z1, m, n=6: g.cyl((x, y, z + z0 * v), (x, y, z + z1 * v), r0 * v, r1 * v, m, n)
    b(.42, .38, 0, .13, KAM2), b(.30, .24, .13, .24, KAM), b(.135, .115, .24, .96, KAM, 10), b(.17, .17, .56, .64, KAM2, 10), b(.16, .33, .96, 1.10, KAM), b(.33, .33, 1.10, 1.17, KAM2)
    b(.17, .17, 1.17, 1.50, SVI)
    for i in range(6):
        a = 2 * math.pi * (i + .5) / 6
        g.cyl((x + .215 * v * math.cos(a), y + .215 * v * math.sin(a), z + 1.17 * v), (x + .215 * v * math.cos(a), y + .215 * v * math.sin(a), z + 1.50 * v), .040 * v, .040 * v, KAM, 4)
        c = V((x, y, z + 1.50 * v))
        p, q = (V((math.cos(2 * math.pi * j / 6), math.sin(2 * math.pi * j / 6), 0)) for j in (i, i + 1))
        o = lambda e, r_, h: c + e * r_ * v + V((0, 0, h * v))
        for (r0, h0), (r1, h1), m in (((.50, .09), (.36, .08), KAM), ((.36, .08), (.10, .32), KAM), ((.45, .13), (.32, .15), SNE[0]), ((.32, .15), (.09, .39), SNE[0])):
            g.poly([o(p, r0, h0), o(q, r0, h0), o(q, r1, h1), o(p, r1, h1)], m)
        g.poly([o(q, .50, .09), o(p, .50, .09), o(p, .30, 0), o(q, .30, 0)], KAM2), g.poly([o(p, .50, .09), o(q, .50, .09), o(q, .45, .13), o(p, .45, .13)], SNE[1])
    b(.06, .10, 1.84, 1.92, KAM), g.ball((x, y, z + 2.0 * v), (.085 * v, .085 * v, .11 * v), KAM, 1), g.ball((x, y, z + 2.09 * v), (.075 * v, .075 * v, .05 * v), SNE[0], 1)


def borovice(g, x, y, v, seme):
    """Tvarovaná borovice: pokroucený kmen a obláčky jehličí se sněhem."""
    q, z = random.Random(seme), hrb(x, y)
    p, P = V((x, y, z - .1)), []
    e = V((q.uniform(-.5, .5), q.uniform(-.4, .4), 1))
    for i in range(6):
        n = p + V((e.x * (1 if i % 2 else -1) * .9, e.y * (1 if i % 3 else -1), 1)).normalized() * v * .17
        g.cyl(p, n, v * (.052 - .006 * i), v * (.046 - .006 * i), KMN, 7)
        P.append(n)
        p = n
    for i, c in enumerate(P[1:]):
        for sg in (1, -1) if i < 4 else (0,):
            a = q.uniform(-.7, .7) + (0 if sg > 0 else math.pi) + i
            r_ = v * (.30 - .040 * i) * q.uniform(.85, 1.1)
            d = c + V((math.cos(a) * r_ * 1.05 * abs(sg), math.sin(a) * r_ * .8 * abs(sg), v * q.uniform(.0, .06)))
            if sg:
                g.cyl(c, d - V((0, 0, .03 * v)), v * .020, v * .012, KMN, 5)
            for j in range(3):
                b = a + j * 2.1
                o = d + V((math.cos(b) * r_ * .38, math.sin(b) * r_ * .38, .012 * v * j))
                g.ball(o, (r_ * .66, r_ * .60, r_ * .26), JEH, 1), g.ball(o + V((0, 0, r_ * .15)), (r_ * .58, r_ * .52, r_ * .19), SNE[0], 1)


def bambus(g, x, y, n, seme):
    q = random.Random(seme)
    for i in range(n):
        bx, by = x + q.uniform(-1.3, 1.3), y + q.uniform(-.9, .9)
        z, h, a = hrb(bx, by), q.uniform(4.2, 6.6), q.uniform(0, 6.28)
        o = V((math.cos(a), math.sin(a), 0)) * q.uniform(.5, 1.5)
        f = lambda u: V((bx, by, z)) + o * u ** 2.4 + V((0, 0, h * (u - .10 * u ** 3)))
        N_ = 9
        for j in range(N_):
            g.cyl(f(j / N_), f((j + .97) / N_), .055 - .003 * j, .054 - .003 * j, (BAM, BAM2)[i % 2], 6)
            if j > 3:
                for k_ in range(3):
                    b = q.uniform(0, 6.28)
                    e, p = V((math.cos(b), math.sin(b), -.35)), f((j + .5 + .2 * k_) / N_)
                    s = V((-e.y, e.x, 0)) * .075
                    g.poly([p, p + e * .26 + s, p + e * .62, p + e * .26 - s], BAM2 if k_ else BAM)
        g.ball(f(1.), (.24, .20, .10), SNE[0], 1)


def pagoda(x, y, m=1.):
    g = Obj("Pagoda")
    z, s = 0, 2.05 * m
    g.box((x, y, .30), (5.6 * m, 5.6 * m, .6), KAM)
    z = .6
    for i in range(4):
        a, h = s * (1 - .13 * i), (2.0 - .16 * i) * m
        g.box((x, y, z + h / 2), (2 * a, 2 * a, h), OMT)
        for sx in (-1, 1):
            for sy in (-1, 1):
                g.cyl((x + sx * a, y + sy * a, z), (x + sx * a, y + sy * a, z + h), .12 * m, .12 * m, CRV, 7)
        for st in range(4):
            Q = T(x, y, z) @ R4(90 * st)
            for u in (-.36, .36):
                p = Q @ V((u * a * 1.05, -a - .02, h * .52))
                g.box(p, (a * .52, .04, h * .60) if st % 2 == 0 else (.04, a * .52, h * .60), PAP)
                for w_ in (-.33, 0, .33):
                    e = Q @ V(((u + w_ * .5) * a * 1.05, -a - .05, h * .52))
                    g.box(e, (.05, .03, h * .60) if st % 2 == 0 else (.03, .05, h * .60), CRV2)
            for zz, v in ((h * .10, .14), (h * .90, .20)):
                p = Q @ V((0, -a - .02, zz))
                g.box(p, (2 * a, .12, v) if st % 2 == 0 else (.12, 2 * a, v), CRV)
            if i:                                              # zábradlí ochozu
                for zz in (.18, .40):
                    p = Q @ V((0, -a - .42 * m, zz * m))
                    g.box(p, (2 * a + .84 * m, .05, .05) if st % 2 == 0 else (.05, 2 * a + .84 * m, .05), CRV)
        strecha_jp(g, (x, y, z + h), a + 1.30 * m, a + 1.30 * m, 0, 1.05 * m, .42 * m, 1.35, 4, 6, 0, False, .10, u0=.16)
        z += h + .62 * m
    z += .2
    g.cyl((x, y, z), (x, y, z + 3.0 * m), .07 * m, .03 * m, ZLT, 8)
    for i in range(7):
        g.cyl((x, y, z + (.5 + .26 * i) * m), (x, y, z + (.58 + .26 * i) * m), (.30 - .026 * i) * m, (.30 - .026 * i) * m, ZLT, 10)
    g.ball((x, y, z + 2.75 * m), (.12 * m, .12 * m, .20 * m), ZLT, 1)
    mest("pagoda", g)


# ============================================================================ dům: veranda engawa, stěny šódži, pokoj s tatami
XD0, XD1, YV, YS, YB, ZP = 2.2, 12.2, 2.4, 3.9, 7.9, .55       # x od–do, kraj verandy, papírová stěna, zadní stěna, podlaha
XR0, XR1 = 4.7, 9.7                                            # pokoj


def soji(g, P, ax, w_, h, nx=3, nz=5, pap=PAP, spod=.42):
    """Posuvná stěna: tmavý rám, papír prosvícený zevnitř, dole prkénko. P = střed dole, ax = směr šířky."""
    P, ax = V(P), V(ax).normalized()
    n = V((ax.y, -ax.x, 0))                                    # ven
    def b(u, z, su, sz, d, m, o=0.):
        c = P + ax * u + n * o + V((0, 0, z))
        A_, B_ = ax * su / 2, V((0, 0, sz / 2))
        F = [c + n * d / 2 - A_ - B_, c + n * d / 2 + A_ - B_, c + n * d / 2 + A_ + B_, c + n * d / 2 - A_ + B_]
        G = [p - n * d for p in F]
        g.poly(F, m), g.poly(G[::-1], m)
        for i in range(4):
            g.poly([F[i], G[i], G[(i + 1) % 4], F[(i + 1) % 4]], m)
    b(0, (h + spod) / 2, w_ - .06, h - spod, .012, pap)
    for u in (-w_ / 2 + .03, w_ / 2 - .03):
        b(u, h / 2, .06, h, .05, DRE2)
    for z in (.04, spod, h - .035):
        b(0, z, w_ - .08, .07, .048, DRE2)
    b(0, spod / 2, w_ - .10, spod - .08, .024, DRE)
    for i in range(1, nx + 1):
        b(-w_ / 2 + w_ * i / (nx + 1), (h + spod) / 2, .022, h - spod, .036, DRE2)
    for i in range(1, nz + 1):
        b(0, spod + (h - spod) * i / (nz + 1), w_ - .10, .022, .036, DRE2)


OBRYS_J = [(-.10, 1.93), (-.16, 1.78), (-.12, 1.62), (-.22, 1.56), (-.46, 1.80), (-.62, 1.90), (-.70, 1.78), (-.52, 1.58), (-.30, 1.34), (-.25, 1.00), (-.33, .62), (-.50, .30), (-.62, .14), (-.44, .06), (-.27, .32), (-.08, .72),
           (.08, .72), (.27, .32), (.44, .06), (.62, .14), (.50, .30), (.33, .62), (.25, 1.00), (.30, 1.34), (.52, 1.58), (.70, 1.78), (.62, 1.90), (.46, 1.80), (.22, 1.56), (.12, 1.62), (.16, 1.78), (.10, 1.93)]      # táta s rozhozenými pažemi


OBRYS_A = [(-0.55, 0.72), (-0.64, 0.82), (-0.665, 1.0), (-0.645, 1.04), (-0.62, 0.9), (-0.56, 0.84), (-0.56, 0.98), (-0.59, 1.1), (-0.56, 1.25), (-0.5, 1.14), (-0.42, 1.14), (-0.36, 1.25), (-0.33, 1.1), (-0.36, 0.98), (-0.36, 0.72)]      # a kocour s ocasem


def v_obrysu(u, z, O_):
    c = False
    for (a, b), (d, e) in zip(O_, O_[1:] + O_[:1]):
        if (b > z) != (e > z) and u < (d - a) * (z - b) / (e - b) + a:
            c = not c
    return c


def stena_s_dirou(g, x, yc, z0, w_, h):
    """Papírová stěna napříč verandou s dírou ve tvaru táty; dřevěná mřížka je v díře vylámaná."""
    m_ = .93                                                   # obrys se vejde do stěny
    O_ = [(u * m_, z * m_ + .02) for u, z in OBRYS_J]
    b = lambda u, z, d=0.: V((x + d, yc + u, z0 + z))
    r_ = [(-w_ / 2, 0), (w_ / 2, 0), (w_ / 2, h), (-w_ / 2, h)]
    tri = tessellate_polygon([[V((u, z, 0)) for u, z in o] for o in (r_, O_, OBRYS_A)])
    VS = r_ + O_ + OBRYS_A
    for f in tri:
        g.poly([b(*VS[i]) for i in f], PAP2), g.poly([b(*VS[i], .006) for i in f][::-1], PAP2)
    q = random.Random(3)
    for (a0, a1), (b0, b1) in zip(O_, O_[1:] + O_[:1]):        # potrhané cáry papíru ohnuté ven
        n = max(1, round(math.hypot(b0 - a0, b1 - a1) / .09))
        for i in range(n):
            p, r2 = V((a0, a1)).lerp(V((b0, b1)), i / n), V((a0, a1)).lerp(V((b0, b1)), (i + 1) / n)
            s = (p + r2) / 2
            k_ = q.uniform(.86, .97)
            c = V((s.x * k_, s.y * k_ + (1 - k_) * 1.0))
            g.poly([b(*p), b(*r2), b(*c, q.uniform(.05, .13))], PAP2)
    nx, nz = 6, 8
    for svisle, n, d1, d2 in ((True, nx, h, w_), (False, nz, w_, h)):
        for i in range(n + 1):
            c, k_ = -w_ / 2 + w_ * i / nx if svisle else h * i / nz, 24
            tl = .05 if i in (0, n) else .024
            zac = None
            for j in range(k_ + 1):
                e = j / k_ * d1 - (0 if svisle else w_ / 2)
                ven = j < k_ and not any(v_obrysu(*((c, e + d1 / k_ / 2) if svisle else (e + d1 / k_ / 2, c)), o) for o in (O_, OBRYS_A))
                if ven and zac is None:
                    zac = e
                if not ven and zac is not None:
                    s, dl = (zac + e) / 2, e - zac
                    g.box(b(c, s, -.02) if svisle else b(s, c, -.02), (.034, tl, dl) if svisle else (.034, dl, tl), DRE2)
                    zac = None
    return g


def dum():
    g, q = Obj("Dum"), random.Random(8)
    XS, W_ = (XD0 + XD1) / 2, XD1 - XD0
    for i in range(6):                                         # leštěná prkna verandy
        g.box((XS, YV + .125 + .25 * i, ZP - .035), (W_, .238, .07), VER)
    g.box((XS, YV + .02, ZP - .16), (W_, .10, .18), DRE).box((XS, YV + .30, .22), (W_, .04, .44), TMA)
    for i in range(9):
        x = XD0 + .15 + (W_ - .3) * i / 8
        g.cyl((x, YV + .10, 0), (x, YV + .10, ZP - .1), .06, .06, DRE2, 6).cyl((x, YV + .10, -.02), (x, YV + .10, .10), .14, .12, KAM, 8)
    for x in (XD0 + .08, XR0, XR1, XD1 - .08):
        g.box((x, YV + .09, (ZP + 2.80) / 2), (.15, .15, 2.80 - ZP), DRE)
    g.box((XS, YV + .09, 2.80), (W_ + .5, .17, .22), DRE).box((XS, YS, 2.62), (W_, .14, .12), DRE).box((XS, YS, 2.84), (W_, .06, .36), OMT)
    for i in range(41):                                        # řezaná příčka nad stěnami
        g.box((XD0 + .25 * i, YS - .05, 2.84), (.028, .03, .34), DRE2)
    for i in (0, 1, 6, 7):
        soji(g, (XD0 + 1.25 * (i + .5), YS + .02 * (i % 2), ZP), (1, 0, 0), 1.24, 2.02)
    g.box((XD0, (YS + YB) / 2, 1.72), (.12, YB - YS, 2.4), OMT).box((XD1, (YS + YB) / 2, 1.72), (.12, YB - YS, 2.4), OMT).box((XS, YB + .06, 1.72), (W_, .12, 2.4), OMT)
    strecha_jp(g, (XS, 5.15, 2.98), W_ / 2 + 1.05, 4.05, 3.6, 2.7, .34, 1.45, 7, 18, .42)
    g.box((XS, 1.72, .13), (1.7, .62, .26), KAM).ball((XS + .62, 1.62, .27), (.26, .18, .05), SNE[0], 1)      # nášlapný kámen a sandály na něm
    for i, m in enumerate((CRV, IND, ZLT)):
        for s in (-1, 1):
            g.box((XS - .52 + .40 * i + s * .075, 1.70, .285), (.10, .26, .03), LANO, rz=3 * s).box((XS - .52 + .40 * i + s * .075, 1.76, .315), (.09, .05, .03), m)
    for sg in (-1, 1):                                         # kadomacu: bambus, borové větvičky a sláma
        x, y = XS + sg * 1.55, 1.75
        g.cyl((x, y, 0), (x, y, .42), .20, .19, LANO, 12)
        for zz in (.08, .34):
            g.cyl((x, y, zz - .02), (x, y, zz + .02), .205, .205, CRV2, 12)
        for a, h in ((90, 1.15), (210, .98), (330, .82)):
            c = V((x + .075 * math.cos(rad(a)), y + .075 * math.sin(rad(a)), .30))
            g.cyl(c, c + V((0, 0, h)), .070, .070, BAM, 9).poly([c + V((.071 * math.cos(b), .071 * math.sin(b), h + .10 * math.sin(b))) for b in (2 * math.pi * j / 9 for j in range(9))], BIL_)
        for i in range(12):
            a = 2 * math.pi * i / 12
            c = V((x + .15 * math.cos(a), y + .15 * math.sin(a), .42))
            g.poly([c, c + V((.13 * math.cos(a - .3), .13 * math.sin(a - .3), .17)), c + V((.18 * math.cos(a), .18 * math.sin(a), .34)), c + V((.13 * math.cos(a + .3), .13 * math.sin(a + .3), .17))], JEH)
        g.ball((x, y - .19, .46), (.05, .05, .05), CRV, 1).ball((x + .10, y - .17, .43), (.035,) * 3, ZLT, 1)
    for i in range(5):
        lampion(g, V((XD0 + 1.0 + 2.0 * i, YV - .42, 2.36)), .20, "福" if i % 2 == 0 else None), g.cyl((XD0 + 1.0 + 2.0 * i, YV - .42, 2.62), (XD0 + 1.0 + 2.0 * i, YV - .42, 2.86), .007, .007, TMA, 4)
    mest("dum", g)
    g = Obj("Soji_zav")
    for i in range(2, 6):
        soji(g, (XD0 + 1.25 * (i + .5), YS + .02 * (i % 2), ZP), (1, 0, 0), 1.24, 2.02)
    mest("soji_zav", g)
    g = Obj("Soji_cela")
    soji(g, (XD1 - .02, (YV + YS) / 2 + .05, ZP), (0, 1, 0), YS - YV - .12, 2.06, 5, 7, PAP2, .10)
    mest("soji_cela", g)
    mest("soji_dira", stena_s_dirou(Obj("Soji_dira"), XD1 - .02, (YV + YS) / 2 + .05, ZP, YS - YV - .12, 2.06))
    # pokoj: tatami, výklenek tokonoma se svitkem a rýžovými koláči kagami moči, zlaté posuvné dveře
    g, XS = Obj("Pokoj"), (XR0 + XR1) / 2
    for i in range(3):
        for j in range(3):
            c = (XR0 + .835 + 1.665 * i, YS + .68 + 1.33 * j, ZP - .02)
            g.box(c, (1.65, 1.32, .05), TATA).box((c[0], c[1] - .63, c[2] + .004), (1.65, .06, .05), TATO).box((c[0], c[1] + .63, c[2] + .004), (1.65, .06, .05), TATO)
    g.box((XS, (YS + YB) / 2, 3.0), (XR1 - XR0, YB - YS, .04), DRE)
    for i in range(6):
        g.box((XR0 + .4 + .85 * i, (YS + YB) / 2, 2.95), (.07, YB - YS, .07), DRE2)
    for x in (XR0, XR1):
        g.box((x, (YS + YB) / 2, 1.77), (.08, YB - YS, 2.45), OMT).box((x, (YS + YB) / 2, 2.52), (.11, YB - YS, .09), DRE2)
    g.box((XR0 + 1.02, YB - .30, ZP + .07), (1.95, .60, .16), LAK).box((XR0 + 1.02, YB - .02, 1.8), (1.95, .05, 2.4), D.sm("jp_vyklenek", "#7C9A7C", .9)).box((XR0 + 2.04, YB - .32, 1.77), (.14, .14, 2.45), DRE).box((XR0 + 1.02, YB - .60, 2.60), (1.95, .06, .34), OMT)
    g.box((XR0 + .78, YB - .055, 1.72), (.62, .012, 1.50), BIL_).box((XR0 + .78, YB - .065, 1.72), (.48, .012, 1.22), PAP2)      # svitek
    for z in (.95, 2.48):
        g.cyl((XR0 + .42, YB - .07, z), (XR0 + 1.14, YB - .07, z), .026, .026, LAK, 8)
    kandzi(g, "除夜", .42, T(XR0 + .78, YB - .076, 1.76) @ R4(90, "X"), TMA, svisle=True)
    c = V((XR0 + 1.52, YB - .32, ZP + .15))                    # kagami moči
    g.box(c + V((0, 0, .10)), (.34, .34, .20), DRE).box(c + V((0, 0, .21)), (.44, .44, .03), DRE).ball(c + V((0, 0, .29)), (.17, .17, .085), BIL_, 2).ball(c + V((0, 0, .41)), (.125, .125, .065), BIL_, 2).ball(c + V((0, 0, .51)), (.058, .058, .052), D.sm("jp_mandarinka", "#FF9A2E", .5), 2).poly([c + V((0, 0, .56)), c + V((.06, -.02, .60)), c + V((.10, 0, .585)), c + V((.05, .02, .57))], BAM2)
    ZLS, SLU = D.sm("jp_zlata_stena", "#EDB84A", .38, .35, .10), D.sm("jp_slunce", "#E0402A", .6, em=.15)      # zlatá malba: slunce, vlny, borovice a jeřáb
    g.box((XR1 - 1.42, YB - .04, 1.62), (2.80, .05, 2.10), ZLS)
    yb = YB - .072
    for x in (XR1 - 2.80, XR1 - 1.42, XR1 - .04):
        g.box((x, yb, 1.62), (.055, .03, 2.12), LAK)
    g.poly([(XR1 - 1.95 + .36 * math.cos(a), yb, 2.15 + .36 * math.sin(a)) for a in (2 * math.pi * i / 22 for i in range(22))], SLU)
    for i in range(4):
        for j in range(8):
            cx, cz = XR1 - 2.72 + .37 * j + .185 * (i % 2), .60 + .13 * i
            for r_, m in ((.185, IND), (.135, BIL_), (.085, IND)):
                g.poly([(min(XR1 - .06, cx + r_ * math.cos(a)), yb - .002 - .0015 * (4 - i) - .0004 * (.2 - r_) * 10, cz + r_ * math.sin(a)) for a in (math.pi * k_ / 8 for k_ in range(9))], m)
    for x, z, s in ((-.55, 1.62, .34), (-.95, 1.42, .28), (-.30, 1.36, .30), (-.62, 1.98, .26)):
        g.poly([(XR1 + x + s * 1.05 * math.cos(a), yb - .003, z + s * .42 * math.sin(a)) for a in (2 * math.pi * k_ / 12 for k_ in range(12))], JEH)
    g.cyl((XR1 - .50, yb + .01, 1.02), (XR1 - .62, yb + .01, 1.95), .030, .015, KMN, 5)
    j_ = lambda P: g.poly([(XR1 - 1.35 + x, yb - .004, 1.62 + z) for x, z in P], BIL_)      # letící jeřáb
    j_([(-.30, .02), (.02, -.04), (.30, .06), (.02, .06)]), j_([(-.02, .05), (.10, .05), (-.10, .42)]), j_([(-.06, 0), (.06, 0), (.18, -.30)])
    g.poly([(XR1 - 1.67, yb - .005, 1.63), (XR1 - 1.62, yb - .005, 1.66), (XR1 - 1.62, yb - .005, 1.61)], SLU)
    g.box((XS, (YS + YB) / 2 + .1, 2.62), (.50, .50, .36), D.sm("jp_svitidlo", "#F2B56A", .8, em=.24)).box((XS, (YS + YB) / 2 + .1, 2.82), (.54, .54, .03), DRE2).box((XS, (YS + YB) / 2 + .1, 2.42), (.54, .54, .03), DRE2)      # papírové svítidlo
    for dx in (-.255, -.085, .085, .255):                      # dřevěná mřížka svítidla
        for sg in (-1, 1):
            g.box((XS + dx, (YS + YB) / 2 + .1 + sg * .255, 2.62), (.018, .012, .38), DRE2).box((XS + sg * .255, (YS + YB) / 2 + .1 + dx, 2.62), (.012, .018, .38), DRE2)
    mest("pokoj", g)


# ============================================================================ lampiony na šňůrách, hory
def girlandy():
    g = Obj("Lampiony")
    for j, (a, b, pr) in enumerate((((-5.7, -5.6, 3.9), (-8.6, 2.0, 4.1), .7), ((-1.5, -5.6, 3.9), (.6, 1.6, 4.0), .7), ((-7.7, 4.6, 4.4), (-11.8, .4, 3.8), .5))):
        a, b = V(a), V(b)
        n = max(3, round((b - a).length / 1.25))
        P = [a.lerp(b, i / n) - V((0, 0, pr * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(P, P[1:])):
            g.cyl(p, q, .012, .012, TMA, 3)
            if i:
                lampion(g, p - V((0, 0, .34)), .20)
    for x, y in ((.6, 1.6), (-8.6, 2.0), (-11.8, .4)):
        g.cyl((x, y, 0), (x, y, 4.15), .07, .055, DRE2, 7).ball((x, y, 4.18), (.10, .10, .07), SNE[0], 1)
    mest("lampiony", g, stin=False)


def fudzi():
    F1, F2 = D.sm("jp_fudzi", "#5267B4", .9, em=.34, mlh=False), D.sm("jp_fudzi_snih", "#D9E4FF", .9, em=.42, mlh=False)
    P = [(66, -4), (47, 7), (32, 18), (20, 29.5), (11, 38), (7.0, 42.5), (4.6, 41.6)]
    C, q = (30, 118, 0), random.Random(2)
    g = rot(Obj("Fudzi"), P, F1, 30, C)
    n = 30
    r_ = lambda z: float(np.interp(z, [p[1] for p in P[:-1]], [p[0] for p in P[:-1]])) + .35
    dol = [31.5 - (6.5 if i % 2 else 0) + q.uniform(-2.2, 2.2) for i in range(n)]
    b = lambda i, z: (C[0] + r_(z) * math.cos(2 * math.pi * i / n), C[1] + r_(z) * math.sin(2 * math.pi * i / n), z)
    for i in range(n):
        for u in range(3):
            za, zb = (lambda j: dol[j % n] + (42.5 - dol[j % n]) * u / 3), (lambda j: dol[j % n] + (42.5 - dol[j % n]) * (u + 1) / 3)
            g.poly([b(i, za(i)), b(i + 1, za(i + 1)), b(i + 1, zb(i + 1)), b(i, zb(i))], F2)
    K1, K2 = D.sm("jp_kopce", "#3A4A98", .9, em=.26, mlh=False), D.sm("jp_kopce2", "#2C3A80", .9, em=.22, mlh=False)      # vrstvy kopců v oparu
    for R, h, m, s in ((74, 9, K1, 1), (52, 6.5, K2, 5)):
        q = random.Random(s)
        n = 44
        H_ = [h * (.45 + .55 * q.random()) for _ in range(n)]
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            g.poly([(R * math.cos(a0), R * math.sin(a0), -6), (R * math.cos(a1), R * math.sin(a1), -6), (R * math.cos(a1), R * math.sin(a1), H_[(i + 1) % n]), (R * math.cos(a0), R * math.sin(a0), H_[i])], m)
    mest("fudzi", g, stin=False)


zeme()
SNIH_TORII = torii()
ZVON, KLADA, LANA = zvonice()
pagoda(-10.2, 10.0, .92)
dum(), girlandy(), fudzi()
g_ = Obj("Zahrada")
for x_, y_, v_ in ((-1.55, -3.4, 1.), (-5.6, -2.2, 1.), (-1.35, 1.35, 1.05), (-7.9, .9, 1.), (2.2, -.35, .95), (4.3, -2.6, .85)):
    toro(g_, x_, y_, v_)
for x_, y_, v_, s_ in ((-9.6, -3.4, 4.6, 1), (-12.4, 5.4, 5.2, 2), (-.6, 5.6, 4.6, 3), (5.4, -6.4, 3.8, 4), (10.8, -4.6, 5.0, 5), (-8.4, -9.6, 4.8, 6), (1.4, -10.6, 4.2, 7), (13.4, .6, 3.6, 8), (-.4, 10.4, 5.4, 9)):
    borovice(g_, x_, y_, v_, s_)
q_ = random.Random(6)
for i_ in range(16):                                           # keře a kameny pod sněhem
    x_, y_ = q_.choice(((-8.2, -5.8), (-1.0, -8.2), (3.9, -5.0), (8.6, -2.2), (-6.9, -5.0), (.9, 3.2), (11.6, -1.0), (6.9, -4.4)))
    x_, y_, s_ = x_ + q_.uniform(-.9, .9), y_ + q_.uniform(-.8, .8), q_.uniform(.32, .62)
    g_.ball((x_, y_, hrb(x_, y_) + s_ * .35), (s_, s_ * .9, s_ * .62), (JEH, KAM2)[i_ % 3 == 0], 1).ball((x_, y_, hrb(x_, y_) + s_ * .68), (s_ * .9, s_ * .8, s_ * .42), SNE[0], 1)
mest("zahrada", g_)
g_ = Obj("Bambus")
bambus(g_, -13.0, -1.6, 11, 1), bambus(g_, 12.6, -7.4, 9, 2), bambus(g_, 1.2, 8.6, 8, 3)
mest("zahrada", g_)
kopule()


# ============================================================================ obloha: indigová noc, měsíc a hvězdy
MESIC_S = V((.02, .86, .50)).normalized()


def obloha():
    w_ = bpy.data.worlds.new("Svet_jp")
    w_.use_nodes = True
    nt = w_.node_tree
    bg, out = next(n for n in nt.nodes if n.type == "BACKGROUND"), next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    N = lambda t_, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t_))
    L_ = nt.links.new
    tc, sx, ra, dt, m2, vo, hv, a2, a3, lp, b2, ms = N("TexCoord"), N("SeparateXYZ"), N("ValToRGB"), N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHERSTEP"), N("TexVoronoi"), N("MapRange"), N("Mix", data_type="RGBA", blend_type="ADD"), N("Mix", data_type="RGBA", blend_type="ADD"), N("LightPath"), N("Background"), N("MixShader")
    L_(tc.outputs["Generated"], sx.inputs[0]), L_(sx.outputs["Z"], ra.inputs[0]), L_(tc.outputs["Generated"], dt.inputs[0]), L_(tc.outputs["Generated"], vo.inputs["Vector"])
    cr = ra.color_ramp
    for p, c in ((0., "#8A6FA8"), (.10, "#6466AE"), (.28, "#35459A"), (.55, "#1C2A72"), (1., "#0D1650")):
        e = cr.elements[0] if p == 0 else cr.elements[-1] if p == 1 else cr.elements.new(p)
        e.color = srgb(c)
    dt.inputs[1].default_value = MESIC_S
    m2.inputs[1].default_value, m2.inputs[2].default_value, m2.inputs[4].default_value = math.cos(rad(24)), math.cos(rad(3)), .55
    vo.inputs["Scale"].default_value = 60.
    hv.inputs[1].default_value, hv.inputs[2].default_value, hv.inputs[3].default_value, hv.inputs[4].default_value = .035, .10, 1.3, 0.
    L_(dt.outputs["Value"], m2.inputs[0]), L_(vo.outputs["Distance"], hv.inputs[0])
    a2.inputs[7].default_value, a3.inputs[7].default_value = srgb("#8FA2F0"), srgb("#FFF6E0")
    L_(m2.outputs[0], a2.inputs[0]), L_(ra.outputs[0], a2.inputs[6]), L_(hv.outputs[0], a3.inputs[0]), L_(a2.outputs[2], a3.inputs[6]), L_(a3.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = .95
    b2.inputs[0].default_value, b2.inputs[1].default_value = srgb("#6C7AC8"), .80      # rozptýlené světlo scény
    L_(lp.outputs["Is Camera Ray"], ms.inputs[0]), L_(b2.outputs[0], ms.inputs[1]), L_(bg.outputs[0], ms.inputs[2]), L_(ms.outputs[0], out.inputs[0])
    w_.light_settings.distance = 2.5
    return w_


SVETY["mesto"] = obloha()
g_, m_ = Obj("Mesic"), D.sm("jp_mesic", "#FFEFC4", 1., em=1.02, mlh=False)      # měsíc; Japonci na něm vidí zajíce, který tluče moči
g_.poly([(9.3 * math.cos(2 * math.pi * i / 40), 9.3 * math.sin(2 * math.pi * i / 40), 0) for i in range(40)], m_)
ZAJ = D.sm("jp_zajic", "#D9BC86", 1., em=.80, mlh=False)
for P_ in ([(-3.6, -4.6), (-.6, -5.2), (1.2, -3.6), (1.0, -1.2), (-.4, .4), (-2.8, .2), (-4.4, -1.8)], [(-2.6, .0), (-.6, .2), (.4, 1.8), (-.2, 3.4), (-2.0, 3.6), (-3.2, 2.0)], [(-1.9, 3.2), (-1.1, 3.3), (-.9, 7.2), (-1.7, 7.6), (-2.3, 5.4)], [(-.9, 3.2), (-.2, 2.9), (1.4, 6.2), (.9, 6.9), (-.3, 5.2)],
           [(.4, -1.6), (3.0, -.4), (3.2, -1.2), (.8, -2.6)], [(3.0, 3.6), (3.5, 3.6), (3.6, -2.4), (2.9, -2.4)], [(1.8, 3.4), (5.0, 3.4), (5.0, 4.9), (1.8, 4.9)], [(2.2, -2.6), (5.0, -2.6), (4.4, -5.6), (2.8, -5.6)]):
    g_.poly([(x * .92, y * .92, .15) for x, y in P_], ZAJ)
o_ = mest("fudzi", g_, stin=False)
o_.matrix_world = T(*(MESIC_S * 150)) @ (-MESIC_S).to_track_quat("Z", "Y").to_matrix().to_4x4()
SNIH_M = Snih()
# ============================================================================ 5 světla: chladný měsíc proti teplému papíru
SV("Jp_mesic", "SUN", (0, 0, 20), (-2.2, -8., 0), 1.1, "#A6BAFF", angle=.12)
SV("Jp_nebe", "AREA", (-1, -5, 11), (0, 0, 0), 620, "#A9B8FF", size=11)
SV("Jp_dum", "AREA", (7.2, 2.9, 2.35), (6.6, -3.5, .2), 420, "#FFBE74", size=6., shape="RECTANGLE", size_y=.9)
SV("Jp_veranda", "AREA", (7.2, 1.0, 2.7), (7.2, 3.6, .9), 170, "#FFD09A", size=8., shape="RECTANGLE", size_y=.8)
SV("Jp_pokoj", "AREA", (7.2, 5.4, 2.85), (7.2, 5.4, 0), 190, "#FFD6A0", size=2.6)
SV("Jp_zvon", "SPOT", (-3.2, -.6, 2.3), (XZ, YZ, 2.6), 760, "#FFC27A", spot_size=rad(62), spot_blend=.6, shadow_soft_size=.5)
SV("Jp_krov", "AREA", (XZ, YZ - .6, 4.05), (XZ, YZ - .9, 0), 210, "#FFB866", size=2.4)
SV("Jp_torii", "AREA", (XT, YT - 1.9, 5.6), (XT, YT + .4, 2.6), 150, "#FFB27A", size=3.4)


# ============================================================================ tiché rodiny s lucerničkami
DAV_M = dav_site("dav_jp") if os.path.exists(f"{HERE}/postavy/dav_jp/dav_jp.blend") else {}


class Rodiny:
    """Lidé na dvoře: 0 drží lucerničku a kouká ke zvonu, 1 má sepjaté ruce, 2 dělá „pšššt!“."""
    def __init__(self):
        q, self.L = random.Random(4), []
        for x, y in ((-6.6, -4.4), (-7.3, -3.6), (-6.4, -.9), (-7.0, 0.), (-1.9, -1.2), (-1.2, -.4), (-1.9, .5), (-6.9, 1.5), (-1.6, 2.6), (-1.0, 3.5), (-8.3, 3.0), (-8.6, 4.4), (-.9, -6.6), (-.2, -7.2), (-6.2, -7.0), (-6.9, -7.7), (-1.6, -9.2), (-5.4, -9.6), (.6, 2.9), (-9.2, -.6)):
            j = len(self.L) % (max(i for i, _ in DAV_M) + 1)
            o = bpy.data.objects.new("Rodina", DAV_M[j, 0])
            sc.collection.objects.link(o)
            self.L.append((mest("dav", o), V((x, y, hrb(x, y))), j, q.random(), q.uniform(.95, 1.04)))

    def set(self, t, jen=None, poza=None, na=(XZ, YZ), kam=None, mista=None, hop=1e9):
        """jen(x, y) = koho ukázat; na = kam koukají; kam = kamera, u které nikdo nestojí; mista = jiné rozestavení; hop = kdy všichni nadskočí."""
        for i, (o, p, j, f, v) in enumerate(self.L):
            o.hide_render = bool(mista and i >= len(mista))
            if o.hide_render:
                continue
            if mista:
                p = V((*mista[i], hrb(*mista[i])))
            o.hide_render = bool(jen and not jen(p.x, p.y) or kam and math.hypot(p.x - kam[0], p.y - kam[1]) < 1.6)
            z_ = .10 * max(0, 1 - ((t - hop - .09 - .05 * f) / .09) ** 2)
            po_ = poza if poza is not None else int(f > .55)
            if o.data != DAV_M[j, po_]:
                o.data = DAV_M[j, po_]
            yaw = math.degrees(math.atan2(na[0] - p.x, p.y - na[1]))
            o.matrix_world = T(p.x, p.y, p.z + z_) @ R4(yaw + (8 * f - 4) + 2 * math.sin(t * .8 + f * 9), 1.5 * math.sin(t * 1.1 + f * 20) * (po_ == 1)) @ Z4(v)


RODINY = Rodiny() if DAV_M else None


def jp(t, bez=(), kde=(0, -6, 1.5), dira=False, otevreno=False, vir=0., nahoru=0., **dav):
    """Zapne Japonsko v čase t; dira = papírová stěna už má díru ve tvaru táty, otevreno = je vidět do pokoje."""
    scena("mesto", (*bez, "soji_cela" if dira else "soji_dira", "soji_zav" if otevreno else "pokoj"))
    SNIH_M.set(t, kde, vir, nahoru)
    SNIH_TORII.matrix_world = T(XT, YT, 0)
    if t > T_LAVINA:
        SNIH_TORII.hide_render = True
    if "Jp_pokoj" in O:
        O["Jp_pokoj"].data.energy = SV_MESTA[O["Jp_pokoj"]] if otevreno else 0
    if RODINY and "dav" not in bez:
        RODINY.set(t, kam=kde, **dav)
    return zvoni(t)


if __name__ == "__main__" and "--" in sys.argv:
    vyst_, co_ = sys.argv[sys.argv.index("--") + 1:][:2]
    t_ = dict(zvon=37.18, dira=24., pokoj=28.).get(co_, 5.)
    KAM_ = dict(celek=((-3.1, -12.6, 1.5), (-2.9, 0, 3.3), 64), zvon=((-4.1, -2.6, 1.5), (XZ, YZ, 2.6), 60), klada=((-1.2, .2, 1.9), (XZ, YZ - 1.4, 2.3), 56), dum=((6.2, -4.6, 1.5), (6.9, 3, 1.8), 60), veranda=((3.0, .3, 1.35), (9.5, 3.3, 1.3), 58), dira=((9.5, 3.15, 1.62), (12.2, 3.15, 1.55), 56), pokoj=((7.2, 2.3, 1.75), (7.2, 6.4, 1.30), 62), zahrada=((-1.8, -7.6, 2.2), (3.6, 1.0, 1.5), 62),
                shora=((9., -13., 9.), (-1.5, 1.5, 1.5), 58), fudzi=((-1.6, -2.2, 1.7), (1.4, 8, 3.4), 56), torii=((-3.6, -1.2, 1.5), (-3.6, -8, 2.7), 62))
    P_ = KAM_[co_]
    jp(t_, (), P_[0], dira=co_ == "dira", otevreno=co_ == "pokoj")
    if co_ in ("celek", "zvon", "fudzi"):
        y_ = {"celek": -7.2, "zvon": .6, "fudzi": 1.}[co_]
        vlasy(M, lambda t: {**stuj(M, -2.7 if co_ == "celek" else -3.5, y_, 0), **tvar(t, None, .9)}, t_)
        hraj(J, {**stuj(J, -4.4 if co_ == "celek" else -5.2, y_, 0), **tvar(t_, None, .9)}), hraj(K, {**stuj(K, -3.55 if co_ == "celek" else -4.35, y_ - .5, 0), **tvar(t_, None, .9)})
    kamera(*P_), svetla(1.8, 1.5)
    r.resolution_percentage, sc.cycles.samples = 50, 8
    r.filepath = vyst_
    bpy.ops.render.render(write_still=True)
