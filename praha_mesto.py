"""Zasněžená Praha za oknem: střechy a věže Starého Města, Malá Strana, Petřín a Hradčany; ve dne i v noci. Sdílí ji Silvestr i výzva na Instagram."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403


def michej(L_, u):
    """Barva z přechodu [(poloha, hex)] v bodě u."""
    for (a, c), (b, d) in zip(L_, L_[1:]):
        if u <= b:
            v = max(0, (u - a) / (b - a))
            x, y = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (c, d))
            return "#%02X%02X%02X" % tuple(round(p + (q - p) * v) for p, q in zip(x, y))
    return L_[-1][1]


mich = lambda a, b, u: michej([(0, a), (1, b)], u)


# ============================================================================ PRAHA za oknem: zasněžené střechy, věže Starého Města a Hradčany; ve dne i v noci
VENKU = {}                                                     # materiál → (barva v noci, ve dne, síla v noci, ve dne)


def ven(noc, den_, en=.74, ed=.94):
    m = bpy.data.materials.get(f"m_v{noc}{den_}{en}")
    if m is None:
        m = mat(f"m_v{noc}{den_}{en}", noc, em=en)
        bsdf(m).inputs["Base Color"].default_value = (0, 0, 0, 1)
        m.cycles.emission_sampling = "NONE"
        VENKU[m] = (srgb(noc), srgb(den_), en, ed)
    return m


def praha():
    q = random.Random(1348)
    g = Obj("M_praha")
    dal = lambda c, u: mich(c, "#5C63A8", u)                     # noční opar s dálkou
    dald = lambda c, u: mich(c, "#C4D8F0", u)
    ZDI = (("#4A4682", "#F2DCB4"), ("#544478", "#EBC3A0"), ("#40507E", "#D9E0C4"), ("#5A5088", "#F6EAD6"), ("#5E4672", "#E9B98A"), ("#444A8A", "#CFDCEC"))
    OKN = [ven("#FFC46E", "#8FB4D8", 1.9, .55), ven("#FFE4AE", "#A8C6E2", 1.6, .55), ven("#FF9A5C", "#86A8CC", 1.5, .5)]

    def dum3(x, y, w_, d, h, hs, u, typ):
        """Dům: průčelí ke kameře, bok do středu, sněhová střecha s taškami u okapu, vikýře, komíny."""
        (a, b), z0, f = ZDI[q.randrange(6)], h - 5.5, y - d / 2
        mz, mb = ven(dal(a, u), dald(b, u * .7)), ven(dal(mich(a, "#0E1440", .35), u), dald(mich(b, "#7A86B4", .30), u * .7))
        S1, S2 = ven(dal("#A9B8F0", u), dald("#FFFFFF", u * .5), .84, .90), ven(dal("#7C8CD2", u), dald("#C3D3F0", u * .5), .80, .86)
        T1, T2 = ven(dal("#6A3E6A", u), dald("#C8603E", u * .6)), ven(dal("#55335E", u), dald("#A84A30", u * .6))
        TM = ven(dal("#1E2350", u), dald("#5A6C94", u * .6), .5, .7)
        g.poly([(x - w_ / 2, f, z0), (x + w_ / 2, f, z0), (x + w_ / 2, f, h), (x - w_ / 2, f, h)], mz)
        sg = -1 if x > 0 else 1
        g.poly([(x + sg * w_ / 2, f, z0), (x + sg * w_ / 2, y + d / 2, z0), (x + sg * w_ / 2, y + d / 2, h), (x + sg * w_ / 2, f, h)][::sg], mb)
        nx, k_ = max(2, round(w_ / .62)), .16 + .05 * u
        for j in range(4):
            for i in range(nx):
                xx, zz = x + w_ * ((i + .5) / nx - .5), h - .62 - .95 * j
                g.box((xx, f - .02, zz), (2 * k_ + .10, .04, 3 * k_ + .10), S2 if j % 2 else ven(dal("#6C74B8", u), dald("#FFFFFF", u))).box((xx, f - .05, zz), (2 * k_, .03, 3 * k_), q.choice(OKN) if q.random() < .55 else TM).box((xx, f - .10, zz - 1.5 * k_ - .07), (2 * k_ + .16, .14, .05), S1)
        g.box((x, f - .08, h - .03), (w_ + .10, .16, .10), mb)
        if typ == "stit":                                      # štít do ulice
            g.poly([(x - w_ / 2, f, h), (x + w_ / 2, f, h), (x, f, h + hs)], mz).box((x, f - .03, h + hs * .36), (2.4 * k_, .05, 3 * k_), q.choice(OKN))
            for s_ in (-1, 1):
                p = lambda v, yy: (x + s_ * (w_ / 2 + .14) * (1 - v), yy, h - .10 + (hs + .16) * v)
                for v0, v1, m in ((0, .16, T2), (.16, .32, T1), (.32, .46, T2), (.46, 1., S1 if s_ * sg > 0 else S2)):
                    g.poly([p(v0, f - .12), p(v0, y + d / 2), p(v1, y + d / 2), p(v1, f - .12)][::s_], m)
                g.poly([(x + s_ * (w_ / 2 + .14), f - .13, h - .18), (x, f - .13, h + hs - .06), (x, f - .13, h + hs + .08), (x + s_ * (w_ / 2 + .14), f - .13, h - .02)][::s_], S1)
        else:                                                  # hřeben podél ulice: řady tašek u okapu, výš sníh
            p = lambda s_, v: (x + s_ * (w_ / 2 + .10), f - .16 + (d / 2 + .16) * v, h - .04 + (hs + .04) * v)
            for i, (v0, v1, m) in enumerate(((0, .12, T2), (.12, .24, T1), (.24, .36, T2), (.36, .48, T1), (.48, 1., S1))):
                A_, B_, C_, D_ = p(-1, v0), p(1, v0), p(1, v1), p(-1, v1)
                g.poly([A_, B_, C_, D_], m)
            n = round(w_ / .30)
            for i in range(n):                                 # sníh sjíždí po taškách nepravidelně
                s0, s1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
                v = q.uniform(.12, .46)
                P0, P1, P2, P3 = (V(p(s_, v_)) + V((0, -.02, .03)) for s_, v_ in ((s0, v + .05), (s1, v), (s1, .52), (s0, .52)))
                g.poly([P0, P1, P2, P3], S1)
            g.poly([(x + sg * w_ / 2, f, h), (x + sg * w_ / 2, y + d / 2, h), (x + sg * w_ / 2, y, h + hs)][::sg], mb)
            for i in range(max(1, round(w_ / 1.5))):           # vikýře
                xx, v = x + w_ * ((i + .5) / max(1, round(w_ / 1.5)) - .5) + q.uniform(-.1, .1), .34
                y0, zz = f - .16 + (d / 2 + .16) * v, h + hs * v
                g.box((xx, y0 + .25, zz + .20), (.46, .5, .44), mz).box((xx, y0 - .015, zz + .20), (.24, .03, .28), q.choice(OKN))
                for s_ in (-1, 1):
                    g.poly([(xx + s_ * .31, y0 - .08, zz + .38), (xx + s_ * .31, y0 + .6, zz + .38), (xx, y0 + .6, zz + .66), (xx, y0 - .08, zz + .66)][::s_], S1 if s_ * sg > 0 else S2)
        for i in range(q.randrange(1, 4)):                     # komíny s čepicí sněhu
            xx, yy, zz = x + w_ * q.uniform(-.38, .38), y + d * q.uniform(-.10, .25), h + hs * .55
            g.box((xx, yy, zz + .40), (.24, .24, 1.05), T2).box((xx, yy, zz + .90), (.32, .32, .08), T1).box((xx, yy, zz + .98), (.30, .30, .10), S1)

    for rada, (y0, y1, h0, h1, hs0, hs1, sir, u) in enumerate(((8.6, 10.4, -1.9, -1.35, .9, 1.3, 13, .02), (14.0, 16.5, -.55, .10, 1.0, 1.5, 17, .20), (20.5, 23.5, .35, 1.0, 1.1, 1.6, 22, .40), (28., 31., 1.2, 1.9, 1.1, 1.6, 27, .58))):
        x = -sir / 2 - q.random()
        while x < sir / 2:
            w_ = q.uniform(1.7, 2.9) * (1 + .12 * rada)
            dum3(x + w_ / 2, q.uniform(y0, y1), w_, 2.6 + .4 * rada, q.uniform(h0, h1), q.uniform(hs0, hs1), u, q.choice(("stit", "okap", "okap")))
            x += w_ + q.choice((.05, .05, .35))
    S1, S2 = ven("#B4C2F4", "#FFFFFF", .86, 1.), ven("#8C9CDC", "#DCE7F8", .82, .97)
    ZLT_ = ven("#FFD36A", "#F2C04A", 1.5, 1.)
    KA, KB, BR, BR2 = ven("#6A6496", "#C9B696"), ven("#4E4A82", "#A8967C"), ven("#2C3266", "#4A5A7E", .6, .8), ven("#3A4280", "#6A7CA2", .6, .85)

    def spice(x, y, z, r_, h, m=None, seg=8, koule=True):
        g.cyl((x, y, z), (x, y, z + h), r_, .01, m or BR, seg)
        if koule:
            g.ball((x, y, z + h + .05), (.07 + r_ * .10,) * 3, ZLT_, 1)
    for dx in (-.95, .95):                                     # Týnský chrám
        x, y, zt = -4.7 + dx, 25., 4.0
        g.box((x, y, zt - 5), (1.05, 1.05, 10), KA).box((x + .53 * (1 if x < 0 else -1), y, zt - 5), (.02, 1.04, 10), KB)
        for zz in (zt - 1.1, zt - 2.6):
            g.box((x, y - .54, zz), (.20, .03, .80), OKN[0]).box((x, y - .56, zz + .55), (1.12, .10, .08), S2)
        g.box((x, y, zt), (1.25, 1.25, .16), KB)
        spice(x, y, zt + .08, .62, 2.5)
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            spice(x + a * .52, y + b * .52, zt + .08, .17, 1.05, BR2, 6), spice(x + a * .30, y + b * .30, zt + 1.05, .11, .85, BR2, 6)
    g.poly([(-5.2, 24.7, .5), (-4.2, 24.7, .5), (-4.2, 24.7, 2.7), (-4.7, 24.7, 3.9), (-5.2, 24.7, 2.7)], KA).ball((-4.7, 24.6, 2.55), (.22, .05, .22), OKN[1], 1)
    x, y, zt = 5.6, 23., 3.1                                    # Staroměstská mostecká věž
    g.box((x, y, zt - 4), (1.9, 1.9, 8), KA).box((x - .96, y, zt - 4), (.02, 1.88, 8), KB).box((x, y, zt), (2.15, 2.15, .18), KB)
    for zz in (zt - .8, zt - 2.2):
        for dx in (-.42, .42):
            g.box((x + dx, y - .97, zz), (.26, .03, .75), OKN[(zz > 2) * 1])
    g.poly([(x - .95, y - .95, zt + .1), (x + .95, y - .95, zt + .1), (x + .35, y - .1, zt + 2.3), (x - .35, y - .1, zt + 2.3)], S1).poly([(x - .95, y + .95, zt + .1), (x - .95, y - .95, zt + .1), (x - .35, y - .1, zt + 2.3), (x - .35, y + .1, zt + 2.3)], S2)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.cyl((x + a * .92, y + b * .92, zt - .3), (x + a * .92, y + b * .92, zt + .9), .22, .22, KA, 8), spice(x + a * .92, y + b * .92, zt + .9, .27, 1.15, BR, 8)
    ME, ME2 = ven("#4A8C9A", "#7CC4A4"), ven("#3A6E86", "#5CA48C")      # svatý Mikuláš na Malé Straně
    x, y = 2.9, 33.
    g.cyl((x, y, 0), (x, y, 3.4), 1.35, 1.35, KA, 14)
    for i in range(14):
        a = 2 * math.pi * (i + .5) / 14
        g.box((x + 1.34 * math.cos(a), y + 1.34 * math.sin(a), 2.6), (.05, .26, 1.0), OKN[1], rz=math.degrees(a))
    rot(g, [(1.5, 0), (1.55, .10), (1.42, .75), (1.02, 1.42), (.45, 1.85), (.40, 1.9), (.40, 2.35), (.50, 2.4), (.36, 2.75), (.06, 3.05), (.03, 3.8), (0, 3.85)], [S1, ME, ME, ME2, KB, KA, KB, ME, ME2, ZLT_, ZLT_], 14, (x, y, 3.4))
    g.box((x + 2.3, y, 2.4), (.95, .95, 5.2), KA).box((x + 2.3, y - .49, 4.3), (.34, .03, .8), OKN[0]), rot(g, [(.62, 0), (.66, .3), (.40, .8), (.24, .9), (.26, 1.2), (.05, 1.7), (.02, 2.6), (0, 2.6)], [S1, ME, ME2, KA, ME, ZLT_, ZLT_], 10, (x + 2.3, y, 5.0))
    u, y = .62, 40.                                            # Hradčany
    KOP = [ven(dal(c, .45), dald(d, .30), .74, .92) for c, d in (("#2E4A7A", "#8CA88C"), ("#34548A", "#A4BC9C"), ("#A4B4EE", "#F4F9FF"))]
    for i in range(150):                                       # stráň pod Hradem: zasněžené stromy
        x, v = q.uniform(-14, 14), q.random()
        z_, r_ = 1.0 + 2.6 * v * math.exp(-(x / 13) ** 4), q.uniform(.38, .66)
        g.ball((x, y - 1.2 - 2.0 * (1 - v), z_), (r_, r_ * .6, r_ * .85), KOP[i % 2], 1).ball((x - .05, y - 1.35 - 2.0 * (1 - v), z_ + r_ * .42), (r_ * .72, r_ * .5, r_ * .42), KOP[2], 1)
    HA, HB, HS, HK = (ven(dal(c, .22), dald(d, .22), e, .96) for c, d, e in (("#C8A46E", "#F4E2BC", .92), ("#8A6E78", "#D2BC98", .8), ("#9CACEC", "#FFFFFF", .86), ("#4E6EA6", "#8CA4C4", .74)))
    for x0, w_, h, zz in ((-5.2, 6.6, 1.55, 3.5), (4.9, 7.0, 1.60, 3.5), (-.2, 3.6, 1.30, 3.5)):
        g.box((x0, y, zz + h / 2 - .4), (w_, 1.6, h + .8), HA).box((x0, y - .84, zz + h + .02), (w_ + .15, .16, .12), HB)
        g.poly([(x0 - w_ / 2 - .1, y - .9, zz + h + .06), (x0 + w_ / 2 + .1, y - .9, zz + h + .06), (x0 + w_ / 2 - .3, y, zz + h + .80), (x0 - w_ / 2 + .3, y, zz + h + .80)], HS)
        n = round(w_ / .42)
        for i in range(n):
            for j in range(3):
                g.box((x0 + w_ * ((i + .5) / n - .5), y - .82, zz + .22 + .46 * j), (.17, .04, .27), OKN[(i * 5 + j) % 3] if (i * 7 + j * 3) % 5 else HB)
            if i % 3 == 1:
                g.box((x0 + w_ * ((i + .5) / n - .5), y - .55, zz + h + .42), (.22, .4, .36), HA).box((x0 + w_ * ((i + .5) / n - .5), y - .76, zz + h + .42), (.12, .02, .18), OKN[0])
    x, zz, yy = .5, 3.9, y + 1.6                                 # katedrála svatého Víta
    g.box((x + 1.2, yy, zz + 1.5), (5.4, 1.5, 3.4), HA).poly([(x - 1.5, yy - .8, zz + 3.2), (x + 3.9, yy - .8, zz + 3.2), (x + 3.7, yy, zz + 4.4), (x - 1.3, yy, zz + 4.4)], HS)
    for i in range(11):
        xx = x - 1.25 + .49 * i
        g.poly([(xx - .13, yy - .78, zz + 1.5), (xx + .13, yy - .78, zz + 1.5), (xx + .13, yy - .78, zz + 2.6), (xx, yy - .78, zz + 2.9), (xx - .13, yy - .78, zz + 2.6)], OKN[i % 2]).box((xx + .245, yy - .95, zz + 1.7), (.08, .40, 3.0), HB), spice(xx + .245, yy - 1.05, zz + 3.2, .10, .62, HB, 5, False)
    g.box((x, yy - .5, zz + 2.6), (1.05, 1.05, 5.4), HA)
    for h in (1.9, 3.4, 5.2):
        g.box((x, yy - .5, zz + h), (1.18, 1.18, .10), HB)
    g.poly([(x - .22, yy - 1.04, zz + 3.6), (x + .22, yy - 1.04, zz + 3.6), (x + .22, yy - 1.04, zz + 4.5), (x, yy - 1.04, zz + 4.85), (x - .22, yy - 1.04, zz + 4.5)], OKN[0]).ball((x, yy - 1.04, zz + 2.65), (.30, .04, .30), OKN[1], 1)
    rot(g, [(.66, 0), (.70, .28), (.46, .62), (.30, .72), (.32, 1.0), (.40, 1.08), (.24, 1.36), (.12, 1.44), (.03, 2.2), (0, 2.2)], [HS, HK, HK, HA, HK, HK, HK, ZLT_, ZLT_], 9, (x, yy - .5, zz + 5.3))
    for dx in (3.35, 4.25):
        g.box((x + dx, yy - .3, zz + 2.3), (.72, .72, 4.6), HA).box((x + dx, yy - .68, zz + 3.7), (.24, .03, .95), OKN[0]).box((x + dx, yy - .3, zz + 4.6), (.82, .82, .10), HB), spice(x + dx, yy - .3, zz + 4.65, .46, 2.3, HK)
        for a, b in ((-1, -1), (1, -1)):
            spice(x + dx + a * .34, yy - .3 + b * .34, zz + 4.65, .12, .9, HK, 5, False)
    for dx in (-6.4, -5.7):                                    # bílé věže svatého Jiří
        g.box((x + dx, yy - .2, zz + 1.7), (.52, .52, 3.6), ven("#B4B0D0", "#FFF6E6", .84, 1.)), spice(x + dx, yy - .2, zz + 3.5, .36, 1.0, HK), g.box((x + dx, yy - .48, zz + 2.7), (.18, .03, .5), OKN[1])
    x, y, zz = -11.5, 44., 5.2                                   # Petřín s rozhlednou
    for i in range(70):
        a, v = q.uniform(-1, 1), q.random()
        r_ = q.uniform(.5, .9)
        g.ball((x + 6 * a, y - 1.5 * v, 1.2 + (zz - 1.6) * (1 - a * a) * (1 - .5 * v)), (r_, r_ * .6, r_ * .8), KOP[i % 3], 1)
    for i in range(7):
        a, b, s_ = i / 7, (i + 1) / 7, lambda w_: .85 * (1 - w_) ** 1.7 + .13
        for sg in (-1, 1):
            g.cyl((x + sg * s_(a), y - 2, zz + 5 * a), (x + sg * s_(b), y - 2, zz + 5 * b), .055, .055, HB, 4).cyl((x + sg * s_(a), y - 2, zz + 5 * a), (x - sg * s_(b), y - 2, zz + 5 * b), .035, .035, HB, 3)
    g.box((x, y - 2, zz + 5.1), (.62, .62, .5), OKN[0]).cyl((x, y - 2, zz + 5.3), (x, y - 2, zz + 6.2), .10, .02, HB, 5).ball((x, y - 2, zz + 6.3), (.13,) * 3, ven("#FF4A3A", "#E8402E", 2.6, 1.), 1)
    o = g.done()
    o.visible_shadow = o.visible_diffuse = False
    return o


KOURI = [Obj(f"M_dym{i}").ball((0, 0, 0), (.30, .16, .24), ven("#7884C8", "#F2F7FF", .62, .95), 1).ball((-.22, .02, -.06), (.20, .14, .17), ven("#6A76BC", "#DDE8F8", .62, .92), 1).ball((.22, .02, -.05), (.22, .14, .18), ven("#8490D2", "#FFFFFF", .62, .95), 1).done() for i in range(12)]
for o in KOURI:
    o.visible_shadow = o.visible_diffuse = False


def kouri_se(t):
    """Komíny nad městem dýmají."""
    for i, o in enumerate(KOURI):
        x, y, z = ((-2.3, 9.8, .2), (1.6, 15., 1.6), (3.0, 9.6, .1))[i % 3]
        u = (t * .13 + (i // 3) / 4 + (i % 3) * .11) % 1
        s_ = (.45 + 1.5 * u) * min(1, u * 9) * min(1, (1 - u) * 3.2) + .001
        o.matrix_world = Matrix.Translation((x + .9 * u ** 1.4 + .10 * math.sin(t * 1.3 + i), y, z + 2.6 * u)) @ Matrix.Diagonal((s_, s_, s_, 1))
