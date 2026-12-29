"""
Skotské tvary společné pro dav, rekvizity i svět (film „Skotsko: kdo vejde první“): pochodeň, dudy, přilba, kulatý štít a kožich.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

TYC_, HADR, OHOR = mat("sk_tyc", "#7A5230", .8), mat("sk_hadr", "#4A3326", .9), mat("sk_ohor", "#FF7A1E", .8, 2.2)
EBEN, SLON, STR, TRAS = mat("sk_eben", "#1D1A1E", .3), mat("sk_slonovina", "#F4E8CC", .4), mat("sk_stribro", "#C9D0DE", .3, 0), mat("sk_trasen", "#D01A22", .8)
ZEL_, ROH, KUZE_, KOZ, KOZ2 = mat("sk_zelezo", "#8E98AC", .35), mat("sk_roh", "#F1E4C4", .5), mat("sk_kuze", "#7A4A2A", .7), mat("sk_kozich", "#B99C78", 1.), mat("sk_kozich2", "#8E6F50", 1.)
S_CER, S_BIL = mat("sk_stit_cer", "#C42A24", .6), mat("sk_stit_bil", "#F2E7CE", .6)


def tartan(jm, nit, uv="pletenina", metry=1.):
    """Skotská kostka: nitky (barva, šířka v očkách) se zrcadlí, osnova s útkem se mísí napůl; metry = šířka vzoru v jednotkách UV."""
    p = np.array([srgb(c) for c, n in nit for _ in range(n)])
    p = np.concatenate([p, p[::-1]])
    im = bpy.data.images.new(jm, len(p), len(p), float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(((p[None] + p[:, None]) / 2).astype(np.float32).ravel())
    im.pack()
    m = mat(jm, nit[0][0], .95)
    nt = m.node_tree
    tx, uv_, mp = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeMapping")
    tx.image, tx.interpolation, uv_.uv_map, mp.inputs["Scale"].default_value = im, "Closest", uv, (1 / metry,) * 3
    nt.links.new(uv_.outputs[0], mp.inputs[0]), nt.links.new(mp.outputs[0], tx.inputs[0]), nt.links.new(tx.outputs[0], bsdf(m).inputs["Base Color"])
    return m


T_CER = (("#D01A22", 9), ("#0F5A3C", 4), ("#D01A22", 2), ("#1B2A66", 4), ("#F3C13A", 1), ("#1B2A66", 3), ("#D01A22", 5), ("#F6EFE0", 1))
T_ZEL = (("#1C7A4E", 8), ("#17305F", 5), ("#1C7A4E", 2), ("#F3C13A", 1), ("#1C7A4E", 2), ("#17305F", 5), ("#C9252E", 1), ("#17305F", 3))
T_MOD = (("#2C66C9", 9), ("#152347", 4), ("#2C66C9", 2), ("#F6EFE0", 1), ("#2C66C9", 2), ("#152347", 4), ("#D8262E", 2), ("#152347", 2))
T_FIA = (("#8A4FC4", 8), ("#2A1D4A", 4), ("#8A4FC4", 2), ("#F6EFE0", 1), ("#2A1D4A", 4), ("#3FA37A", 2))
T_ZLU = (("#F2B62A", 8), ("#1C1C24", 5), ("#F2B62A", 2), ("#C9252E", 1), ("#1C1C24", 4))


def pochoden(o, a, b, v=1.):
    """Louč: hůl od a do b, nahoře omotaný hadr s doutnajícím okrajem; vrátí, kde hoří."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    o.cyl(a, b, .015 * v, .018 * v, TYC_, 6)
    for i, (u, r_) in enumerate(((0, .030), (.045, .040), (.09, .043), (.135, .038))):
        o.cyl(b - d * (.05 - u) * v, b - d * (.005 - u) * v, r_ * v, (r_ + .004) * v, (HADR, OHOR)[i > 2], 8)
    return b + d * .12 * v


def dudy(o, latka):
    """Skotské dudy pod levou paží dudáka (míry Jarpose, kouká k −y): měch s třásněmi, tři bordunové píšťaly přes rameno, foukačka a melodická píšťala."""
    n0 = len(o.bm.verts) if hasattr(o, "bm") else 0
    o.ball((.215, -.100, 1.150), (.105, .200, .125), latka, 2)
    for i in range(12):
        w = math.pi * (i + .5) / 12
        c = V((.215 + .030, -.100 + .195 * math.cos(w), 1.150 - .118 * math.sin(w)))
        o.cyl(c, c - V((0, 0, .040)), .009, .006, TRAS, 4)
    P = []
    for i, (x, y, h) in enumerate(((.150, .010, .92), (.215, .020, .62), (.275, .012, .62))):      # borduny
        a = V((.200 + .02 * (i - 1), -.02, 1.255))
        b = a + V((x - .20, .13 + y, h)).normalized() * h
        e = (b - a).normalized()
        o.cyl(a, b, .012, .013, EBEN, 7)
        for u, r_, m in ((.10, .020, SLON), (.34, .022, EBEN), (.40, .024, SLON), (.66, .022, EBEN), (.70, .024, SLON), (.96, .030, SLON), (1., .024, EBEN)):
            q = a.lerp(b, u)
            o.cyl(q - e * .016, q + e * .016, r_, r_, m, 8)
        P.append((a.lerp(b, .55), a.lerp(b, .80)))
    for (p, _), (q, _) in zip(P, P[1:]):                       # šňůra se střapci
        for j in range(5):
            u0, u1 = j / 5, (j + 1) / 5
            f = lambda u: p.lerp(q, u) - V((0, 0, .10 * math.sin(math.pi * u)))
            o.cyl(f(u0), f(u1), .007, .007, TRAS, 5)
        c = p.lerp(q, .5) - V((0, 0, .10))
        o.cyl(c, c - V((0, 0, .075)), .010, .022, TRAS, 6)
    o.cyl((.150, -.235, 1.210), (.030, -.205, 1.515), .010, .008, EBEN, 6).cyl((.145, -.234, 1.225), (.125, -.229, 1.275), .016, .014, SLON, 7)      # foukačka do pusy
    o.cyl((.165, -.265, 1.175), (.060, -.330, 1.140), .020, .015, EBEN, 7).cyl((.060, -.330, 1.140), (.000, -.355, .930), .013, .016, EBEN, 7).cyl((.002, -.354, .945), (-.004, -.357, .915), .024, .026, SLON, 8)
    return o


def prilba(o, M, v=1., rohy=True):
    """Přilba: kovaný zvon s obručí a nýty; rohy = dětská s rohy, jinak s křídly jako mají Shetlanďané."""
    q = lambda x, y, z: M @ V((x * v, y * v, z * v))
    R = [(.178, .198, .0), (.182, .202, .045), (.160, .178, .110), (.105, .118, .165), (.035, .040, .195)]
    n = 14
    for (a0, b0, z0), (a1, b1, z1) in zip(R, R[1:]):
        for i in range(n):
            w0, w1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            o.poly([q(a0 * math.sin(w0), -b0 * math.cos(w0), z0), q(a0 * math.sin(w1), -b0 * math.cos(w1), z0), q(a1 * math.sin(w1), -b1 * math.cos(w1), z1), q(a1 * math.sin(w0), -b1 * math.cos(w0), z1)], (KUZE_ if z0 == 0 else ZEL_))
    o.poly([q(.035 * math.sin(2 * math.pi * i / n), -.040 * math.cos(2 * math.pi * i / n), .195) for i in range(n)], ZEL_)
    for i in range(n):
        w = 2 * math.pi * (i + .5) / n
        o.ball(q(.184 * math.sin(w), -.204 * math.cos(w), .022), (.010 * v,) * 3, STR, 1)
    for i in range(8):                                         # žebro přes temeno
        w0, w1 = math.pi * i / 8, math.pi * (i + 1) / 8
        o.cyl(q(0, -.205 * math.cos(w0), .040 + .162 * math.sin(w0)), q(0, -.205 * math.cos(w1), .040 + .162 * math.sin(w1)), .013 * v, .013 * v, KUZE_, 5)
    o.box(M @ V((0, -.208 * v, -.030 * v)), (.030 * v, .012 * v, .075 * v), ZEL_)
    for sg in (-1, 1):
        if rohy:
            B = [(.165, .100, .046), (.255, .125, .040), (.315, .205, .030), (.320, .300, .016), (.300, .350, .002)]
            for (x0, z0, r0), (x1, z1, r1) in zip(B, B[1:]):
                o.cyl(q(sg * x0, 0, z0), q(sg * x1, 0, z1), r0 * v, r1 * v, ROH, 8)
            o.cyl(q(sg * .150, 0, .092), q(sg * .185, 0, .104), .056 * v, .054 * v, KUZE_, 8)
        else:
            for j in range(4):
                a, b = q(sg * .180, .010 + .012 * j, .060 + .004 * j), q(sg * (.215 + .012 * j), .070 + .075 * j, .270 - .045 * j)
                e = q(sg * .200, .060 + .070 * j, .120 - .010 * j)
                o.poly([a, e, b], ROH), o.poly([b, e, a], ROH)
    return o


def stit(o, c, r_=.30):
    """Kulatý dřevěný štít s červenobílými výsečemi a železnou puklicí, kouká k −y."""
    c, n = V(c), 16
    p = lambda i, k_, y: c + V((k_ * r_ * math.sin(2 * math.pi * i / n), y, k_ * r_ * math.cos(2 * math.pi * i / n)))
    for i in range(n):
        o.poly([p(i, .2, -.030), p(i, 1, 0), p(i + 1, 1, 0), p(i + 1, .2, -.030)], (S_CER, S_BIL)[i // 2 % 2])
        o.poly([p(i, 1, 0), p(i, 1, .03), p(i + 1, 1, .03), p(i + 1, 1, 0)], KUZE_)
        o.cyl(p(i, 1, .004), p(i + 1, 1, .004), .012, .012, KUZE_, 5)
    o.poly([p(i, 1, .03) for i in range(n)], TYC_)
    return o.ball(c + V((0, -.030, 0)), (.075, .055, .075), ZEL_, 1)


def kozich(o):
    """Kožešina přes ramena (míry Jarpose)."""
    q = random.Random(3)
    for r_, z, m, n in ((.225, 1.425, KOZ, 15), (.250, 1.360, KOZ2, 17), (.262, 1.290, KOZ, 18)):
        for i in range(n):
            w = 2 * math.pi * (i + .5 * (z < 1.4)) / n
            if math.cos(w) < .80:
                c = V((r_ * 1.12 * math.sin(w), -r_ * .86 * math.cos(w), z))
                o.ball(c, (.062, .050, .070 * q.uniform(.8, 1.3)), m, 1)
    return o


def koule_ohen(o, c, r_=.17):
    """Drátěný koš s hořící náplní."""
    c = V(c)
    for i in range(6):
        w = math.pi * i / 6
        P = [c + V((math.cos(w) * math.sin(a), math.sin(w) * math.sin(a), math.cos(a))) * r_ for a in (2 * math.pi * j / 14 for j in range(15))]
        for a, b in zip(P, P[1:]):
            o.cyl(a, b, .006, .006, EBEN, 4)
    return o.ball(c, (r_ * .80,) * 3, OHOR, 1)
