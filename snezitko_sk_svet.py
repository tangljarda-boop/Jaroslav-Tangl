"""
Skotsko uvnitř sněžítka (film „Skotsko: kdo vejde první“): edinburská ulička s barevnými krámky a hradem na skále, přístav Stonehaven s loďkami
a majákem, kamenná chaloupka s červenými dveřmi a krbem, průvod v kiltech, plameny pochodní, polární záře a Vysočina.
Zkouška:  DIL=sk blender -b --factory-startup -P snezitko_sk_svet.py -- výstup.png záběr
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_spolecne import *          # noqa: E402,F403
import snezitko_sk_tvary as TV          # noqa: E402

mlha(56., "#24407E", "#8E5148", .72)
# ============================================================================ 2–4 povrchy (pískovec, břidlice, mokrá dlažba, tartan)
KAM, KAM2, KAM3 = D.pbr("skt_kamen", "#CDB48F", "kamen", 1.5, 1.2, (.6, .95), .3), D.pbr("skt_kamen2", "#8E889C", "kamen", 1.5, 1.2, (.6, .95), .2), D.pbr("skt_kamen3", "#B0917B", "kamen", 1.5, 1.2, (.6, .95), .3)
SKA, BRI, OMI = D.pbr("skt_skala", "#6A6888", "omitka", 3.2, 1.6, (.6, .95), .1), D.pbr("skt_bridlice", "#4C587C", "tasky", 1.5, 1.2, (.35, .75), .1), D.pbr("skt_omitka", "#EFE8DA", "omitka", 2.2, 1., (.7, 1.), .1)
DLA = D.pbr("skt_dlazba", "#7C7890", "dlazba", 2.1, 1.1, (.14, .5), .22, kaluze=(.32, .45, .58))
DRE, DRE2, PRK = D.pbr("skt_drevo", "#8A5E40", "prkna", 1.3, 1.1, (.55, .9), .35), D.pbr("skt_drevo2", "#4E372C", "prkna", 1.3, 1.1, (.6, .95), .3), D.pbr("skt_podlaha", "#B07E50", "prkna", 1.5, .6, (.2, .5), .3)
KOV, ZLT, TMA, BIL_, CRV = D.sm("skt_kov", "#1C2233", .4, .4), D.sm("skt_zlato", "#F2BE4A", .28, .7, .15), D.sm("skt_tma", "#16203A", .5), D.sm("skt_bila", "#F6F0E2", .6), D.sm("skt_cervena", "#C81E28", .35)
SVI, SVI2, SVI3 = D.sm("skt_lampa", "#FFCB7E", em=4.0), D.sm("skt_vyloha", "#FFC06A", em=1.45), D.sm("skt_okno_hrad", "#FFB04A", em=2.4)
LED, VRE, VRE2, JEH = D.sm("skt_led", "#A9CCF2", .07), D.sm("skt_vres", "#9A62C0", .9), D.sm("skt_vres2", "#6E4694", .9), D.sm("skt_jehlici", "#2A6152", .9)
N_CER, N_MOD, N_ZEL, N_ZLT = (D.sm("sktn_" + jm, c, em=e, mlh=False) for jm, c, e in (("cer", "#FF3344", 4.0), ("mod", "#3FA8FF", 3.4), ("zel", "#3BE08A", 2.8), ("zlt", "#FFB52E", 2.7)))
TAR = [D.mlz(TV.tartan(f"skt_tartan{i}", n, "UV", .50)) for i, n in enumerate((TV.T_CER, TV.T_ZEL, TV.T_MOD, TV.T_FIA, TV.T_ZLU))]
SNE = D.SN
KRAM = {jm: D.sm("skt_kram_" + jm, c, .45) for jm, c in (("KILTS", "#C4232C"), ("TEA ROOM", "#17938C"), ("WHISKY", "#D98A1C"), ("PIPES", "#2B53B4"), ("HAGGIS", "#7E3C9C"), ("BOOKS", "#2C8F58"))}
NEONY = {"KILTS": N_CER, "WHISKY": N_ZLT, "PIPES": N_MOD}


def neon_text(sk, txt, vel, M, m, r_=.03):
    """Obrys písmen z trubic."""
    t = napis("Neon_t", txt, vel, (0, 0, 0), m)
    t.data.fill_mode, t.data.extrude, t.data.bevel_depth, t.data.bevel_resolution, t.data.resolution_u, t.data.space_character = "NONE", 0, r_, 1, 2, 1.10
    t.matrix_world = M
    return mest(sk, t, stin=False)


def neon(sk, P, m, r_=.03, zavri=False):
    """Trubice podle bodů."""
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
    return mest(sk, o, stin=False)


def osy(P, A, N):
    """Matice: x podél zdi, y vzhůru, z ven ze zdi (pro nápisy)."""
    return T(*P) @ Matrix(((A.x, 0, N.x, 0), (A.y, 0, N.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


# ============================================================================ zem, dlažba, nábřeží a moře
X_MOL, Y_MOL, Z_MORE = 5.6, -3.4, -.55                          # hrana nábřeží na východě, břeh u rybářských domků, hladina
voda_ = lambda x, y: x > X_MOL and y < Y_MOL
_vln = lambda x, y: .5 + .5 * math.sin(x * 1.3 + 2 * math.sin(y * .7)) * math.cos(y * 1.1 - x * .4)


def hrb(x, y):
    """Výška sněhu: ulice, dvorek a nábřeží jsou rovné, jinde hrboly, u skla závěj."""
    if voda_(x, y):
        return -1.5
    klid = min(max(0, abs(x) - 4.0) / 1.5, 1) if y > -5 else 0. if x > -2 else min(1, max(0, (math.hypot(x + 5, (y + 9.5) * 1.1) - 8.6) / 2))
    klid *= min(1, max(0, math.hypot(max(0, abs(x + 10.) - 2.9), max(0, abs(y + 4.2) - 2.6)) - .3) / 1.4)      # pod chaloupkou je rovno
    return .14 * _vln(x, y) * klid + .10 * max(0, math.hypot(x, y) - 13.6) ** 2 * (y > -13)


def zeme():
    g, n = Obj("Snih_zem"), 72
    R = [0, 1.6, 3.2, 4.2, 5.2, 6.2, 7.4, 8.6, 9.8, 11, 12.2, 13.4, 14.6, R_ZEM]
    f = lambda i, r_: (lambda x, y: (x, y, hrb(x, y)))(r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n))
    for r0, r1 in zip(R, R[1:]):
        for i in range(n):
            g.poly([f(i, r0), f(i, r1), f(i + 1, r1), f(i + 1, r0)] if r0 else [f(0, 0), f(i, r1), f(i + 1, r1)], SNE[(i * 7 + int(r1 * 3)) % 3 > 1])
    mest("zem", g)
    g, q = Obj("Dlazba"), random.Random(5)                     # ulička s odklizeným sněhem a nábřeží
    kraj = lambda y, sg: sg * (2.75 + .22 * math.sin(y * 1.9 + sg) + .10 * math.sin(y * 4.3))
    Y = [-14.2 + 1.0 * i for i in range(24)]
    for a, b in zip(Y, Y[1:]):
        g.poly([(kraj(a, -1), a, .012), (kraj(a, 1), a, .012), (kraj(b, 1), b, .012), (kraj(b, -1), b, .012)], DLA)
    for (x0, x1, y0, y1) in ((2.0, X_MOL, -14.6, Y_MOL + .1), (X_MOL, 14.9, Y_MOL, -2.4)):
        g.poly([(x0, y0, .018), (x1, y0, .018), (x1, y1, .018), (x0, y1, .018)], DLA)
    for i in range(20):                                        # chodníky z velkých desek
        for sg in (-1, 1):
            y = -4.6 + .68 * i
            g.box((sg * 3.28, y, .05), (.82, .655, .10), (KAM2, KAM3)[q.random() < .25])
    mest("zem", g)
    g = Obj("Zavejky")
    for i in range(64):
        sg, y = (-1) ** i, -13.5 + 22.5 * q.random()
        x = kraj(y, sg) + sg * q.uniform(.0, .30)
        if not (sg > 0 and y < Y_MOL):
            s = q.uniform(.16, .42)
            g.ball((x, y, .02), (s, s * 1.3, s * .34), SNE[i % 5 == 0], 1)
    mest("zem", g)
    g = Obj("Molo")                                            # zeď nábřeží, pacholata, lana
    for i in range(16):
        y = -14.5 + .72 * i
        if y < Y_MOL + .2:
            g.box((X_MOL - .16, y, -.02), (.46, .70, .16), KAM).box((X_MOL - .10, y, -.70), (.30, .72, 1.25), (KAM2, KAM3)[i % 3 == 0])
            if i % 2:
                g.box((X_MOL - .16, y, .075), (.44, .66, .05), SNE[0])
    for i in range(13):
        x = X_MOL + .4 + .72 * i
        g.box((x, Y_MOL + .16, -.02), (.70, .46, .16), KAM).box((x, Y_MOL + .10, -.70), (.72, .30, 1.25), (KAM2, KAM3)[i % 3 == 0])
    for y in (-13.0, -10.4, -7.4, -4.8):
        c = V((X_MOL - .30, y, .06))
        g.cyl(c, c + V((0, 0, .34)), .085, .075, KOV, 8).cyl(c + V((0, 0, .34)), c + V((0, 0, .42)), .13, .11, KOV, 8).ball(c + V((0, 0, .44)), (.11, .11, .04), SNE[0], 1)
        for a in range(3):
            g.cyl(c + V((0, 0, .08 + .045 * a)), c + V((0, 0, .11 + .045 * a)), .105, .105, LAT_, 10)
    for i in range(7):                                         # dřevěné molo do vody
        g.box((X_MOL + .35 + .62 * i, -11.7, .02), (.56, 1.3, .07), DRE)
        if i % 2:
            for sg in (-1, 1):
                g.cyl((X_MOL + .35 + .62 * i, -11.7 + sg * .62, -1.5), (X_MOL + .35 + .62 * i, -11.7 + sg * .62, .55), .07, .06, DRE2, 7).ball((X_MOL + .35 + .62 * i, -11.7 + sg * .62, .57), (.08, .08, .05), SNE[0], 1)
    mest("pristav", g)


LAT_ = D.sm("skt_lano", "#D9BC83", .9)


class More:
    """Hladina z trojúhelníků, která se vlní; sploucnutí po ní pošle kruhy."""
    def __init__(self):
        n, m = 27, 30
        X, Y = np.meshgrid(np.linspace(X_MOL - .3, 15.9, n), np.linspace(-15.6, Y_MOL + .3, m), indexing="ij")
        q = np.random.default_rng(2)
        self.X, self.Y = X.ravel() + q.normal(0, .06, n * m), Y.ravel() + q.normal(0, .06, n * m)
        F = [t for i in range(n - 1) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1)) if math.hypot(self.X[i * m + j], self.Y[i * m + j]) < 16.2]
        self.me = bpy.data.meshes.new("More")
        self.me.from_pydata(np.stack([self.X, self.Y, 0 * self.X], 1).tolist(), [], F)
        self.me.materials.append(D.sm("skt_more", "#12507E", .10, .25))
        o = bpy.data.objects.new("More", self.me)
        sc.collection.objects.link(o)
        mest("pristav", o, stin=False)

    def vyska(self, x, y, t, zbl=None):
        z = .040 * np.sin(1.7 * x + 1.5 * t) + .034 * np.sin(2.3 * y - 1.9 * t + .6 * x) + .022 * np.sin(3.9 * x + 3.1 * y + 2.7 * t)
        if zbl and t > zbl[2]:                                 # kruhy od místa dopadu
            u = t - zbl[2]
            r_ = np.hypot(x - zbl[0], y - zbl[1])
            z = z + .34 * math.exp(-1.7 * u) * np.cos(4.2 * (r_ - 3.4 * u)) * np.exp(-((r_ - 3.0 * u) / (.7 + .8 * u)) ** 2)
        return z

    def set(self, t, zbl=None):
        self.me.vertices.foreach_set("co", np.stack([self.X, self.Y, Z_MORE + self.vyska(self.X, self.Y, t, zbl)], 1).astype(np.float32).ravel())
        self.me.update()


# ============================================================================ ulička: domy s krámky a stupňovitými štíty
def zbozi(g, f, jm, u, q):
    """Co je ve výloze na místě u (metry podél krámu)."""
    c = f(u, -.36, .62)
    if jm == "KILTS":
        t = TAR[int(u * 7) % 5]
        g.box(c + V((0, 0, .62)), (.30, .30, .62), t, rz=q.uniform(-20, 20)).cyl(c, c + V((0, 0, .34)), .02, .02, KOV, 5).ball(c + V((0, 0, 1.06)), (.09, .09, .12), DRE, 1)
    elif jm == "WHISKY":
        for i in range(3):
            p, v = c + V((q.uniform(-.12, .12), q.uniform(-.12, .12), .30 * (i % 2))), q.choice(("#C46A1C", "#E0952A", "#2F7A4A"))
            m = D.sm("skt_lahev" + v[1:3], v, .12, em=.25)
            g.cyl(p, p + V((0, 0, .22)), .055, .055, m, 7).cyl(p + V((0, 0, .22)), p + V((0, 0, .33)), .050, .018, m, 7).cyl(p + V((0, 0, .33)), p + V((0, 0, .37)), .022, .022, ZLT, 6).box(p + V((0, 0, .11)), (.115, .115, .09), BIL_)
    elif jm == "TEA ROOM":
        g.cyl(c, c + V((0, 0, .02)), .17, .17, BIL_, 10).cyl(c + V((0, 0, .02)), c + V((0, 0, .15)), .13, .12, q.choice((D.sm("skt_dort1", "#F28AA8", .6), D.sm("skt_dort2", "#7A4326", .6), BIL_)), 10).ball(c + V((0, 0, .19)), (.035,) * 3, CRV, 1)
        g.ball(c + V((0, 0, .72)), (.13, .13, .12), KRAM["TEA ROOM"], 1).cyl(c + V((0, 0, .50)), c + V((0, 0, .60)), .15, .15, DRE, 8)
    elif jm == "BOOKS":
        for i in range(5):
            g.box(c + V((0, 0, .04 + .075 * i)), (.30, .22, .068), D.BAREV[(i + int(u * 5)) % 5], rz=q.uniform(-25, 25))
    else:
        g.box(c + V((0, 0, .16)), (.30, .26, .32), TAR[int(u * 5) % 5], rz=q.uniform(-25, 25)).ball(c + V((0, 0, .44)), (.15, .13, .13), D.BAREV[int(u * 9) % 5], 1)


def dum(P0, P1, H, zed_, jm, zrno, patro=2.25, D_=3.6):
    """Úzký kamenný dům štítem do ulice: krám s barevným dřevěným průčelím, okna, stupňovitý štít, komín s hrnci."""
    P0, P1 = V((*P0, 0)), V((*P1, 0))
    A = (P1 - P0).normalized()
    N, W_, q = V((A.y, -A.x, 0)), (P1 - P0).length, random.Random(zrno)
    assert N.dot(-P0) > 0, "dům kouká ven"
    f = lambda u, n_, z: P0 + A * u + N * n_ + Z_ * z
    K_ = lambda *a: ks(g, P0, N, *a)
    g, n, B = Obj("Dum"), max(2, round(W_ / 1.5)), KRAM[jm]
    us, radky = [W_ / n * (i + .5) for i in range(n)], [3.42 + patro * j + 1.0 for j in range(max(1, int((H - 3.4) / patro)))]
    D.zed(g, P0, N, W_, H, [(u - .40, u + .40, z - .74, z + .74) for u in us for z in radky] + [(.28, W_ - .28, .0, 2.80)], zed_)
    for z in radky:
        for u in us:
            P = f(u, 0, z)
            D.okno(g, P, N, .80, 1.48, q, q.random() < .74, sambrana=False)
            K_(u, .03, z + .84, 1.10, .10, .20, KAM), K_(u - .47, .02, z, .12, .06, 1.5, KAM), K_(u + .47, .02, z, .12, .06, 1.5, KAM)
    # krám
    K_(W_ / 2, -.80, 1.4, W_ - .56, .06, 2.8, SVI2), K_(W_ / 2, -.45, .03, W_ - .56, .8, .06, DRE)
    dv = W_ * (.5 if zrno % 3 else .26)
    n2 = int((W_ - .9) / .40)
    for i in range(n2):
        u = .50 + (W_ - 1.0) * (i + .5) / n2
        if abs(u - dv) > .62:
            zbozi(g, f, jm, u, q)
            g.ball(f(u, -.36, 2.45), (.055, .055, .07), SVI, 1)
    for a, b in ((.28, dv - .52), (dv + .52, W_ - .28)):        # podezdívka, sloupky a příčle výlohy
        if b - a > .3:
            K_((a + b) / 2, .02, .27, b - a, .14, .54, B), K_((a + b) / 2, .10, .27, (b - a) * .84, .03, .32, ZLT), K_((a + b) / 2, .105, .27, (b - a) * .84 - .05, .035, .27, B), K_((a + b) / 2, .0, 2.12, b - a, .06, .06, B)
            m = max(1, round((b - a) / .85))
            for i in range(m + 1):
                K_(a + (b - a) * i / m, .0, 1.66, .06, .08, 2.26, B)
    for s in (-1, 1):
        K_(dv + s * .52, .05, 1.4, .13, .16, 2.8, B)
    K_(dv, -.12, 1.05, .92, .07, 2.10, B), K_(dv, -.08, 1.40, .62, .04, 1.05, SVI2), K_(dv, -.06, 1.40, .04, .05, 1.05, B), K_(dv, -.06, 1.40, .62, .05, .04, B), K_(dv + .34, -.05, .98, .05, .08, .12, ZLT)
    for u in (.16, W_ - .16):
        K_(u, .08, 1.45, .28, .22, 2.9, B), K_(u, .20, 1.45, .16, .03, 2.3, ZLT), K_(u, .205, 1.45, .12, .035, 2.24, B)
    K_(W_ / 2, .12, 3.03, W_ - .04, .24, .46, B), K_(W_ / 2, .16, 3.29, W_ + .06, .38, .08, ZLT), K_(W_ / 2, .16, 3.37, W_ + .04, .38, .09, SNE[0])
    D.text(g, jm, .36 if len(jm) < 7 else .31, osy(f(W_ / 2, .25, 2.90), A, N), ZLT)
    a = f(.0 if zrno % 2 else W_, 0, 3.95) + A * (.30 if zrno % 2 else -.30)      # vývěsní štít
    b = a + N * .85
    g.cyl(a, b, .022, .018, KOV, 5).cyl(a - Z_ * .28, b, .014, .014, KOV, 4)
    c = a + N * .50 - Z_ * .38
    for s in (-1, 1):
        g.poly([c + N * (.29 * x) + Z_ * (.30 * z) + A * (s * .025) for x, z in ((-1, -.7), (-.6, -1), (.6, -1), (1, -.7), (1, 1), (-1, 1))][::s], B)
        g.cyl(c + A * (s * .028), c + A * (s * .040), .17, .17, ZLT, 12), g.ball(c + A * (s * .045), (.10, .10, .10), CRV if jm != "KILTS" else BIL_, 1)
    # římsa, stupňovitý štít
    K_(W_ / 2, .05, 3.50, W_ + .04, .16, .10, KAM), K_(W_ / 2, .06, H - .02, W_ + .06, .20, .14, KAM)
    nst, dz = 5, .46
    for j in range(nst):
        hw, z = W_ / 2 * (1 - j / nst), H + dz * j
        K_(W_ / 2, -.17, z + dz / 2, 2 * hw, .40, dz, zed_)
        k_ = W_ / 2 / nst
        for s in (-1, 1):
            K_(W_ / 2 + s * (hw - k_ / 2), -.17, z + dz + .035, k_ + .06, .48, .07, KAM), K_(W_ / 2 + s * (hw - k_ / 2), -.17, z + dz + .11, k_ + .02, .46, .10, SNE[0])
    K_(W_ / 2, .04, H + .95, .72, .08, 1.02, KAM), K_(W_ / 2, .07, H + .95, .50, .06, .80, SVI2), K_(W_ / 2, .10, H + .95, .045, .05, .80, BIL_), K_(W_ / 2, .10, H + .95, .50, .05, .045, BIL_)
    # střecha a boky
    Hs = H + dz * nst - .25
    for s, u in ((1, -.10), (-1, W_ + .10)):
        P = [f(u, -.30, H - .10), f(u, -D_, H - .10), f(W_ / 2, -D_, Hs), f(W_ / 2, -.30, Hs)]
        g.poly(P[::s], BRI)
        m = 9
        kr = [.16 + .07 * math.sin(i * 2.1 + zrno) + .04 * math.sin(i * 4.7) for i in range(m + 1)]
        w_ = lambda i, v: P[0].lerp(P[1], i / m).lerp(P[3].lerp(P[2], i / m), v) + Z_ * .09
        for i in range(m):
            g.poly([w_(i, kr[i]), w_(i + 1, kr[i + 1]), w_(i + 1, 1), w_(i, 1)][::s], SNE[0])
        g.poly([f(u + s * .10, 0, 0), f(u + s * .10, -D_, 0), f(u + s * .10, -D_, H), f(u + s * .10, 0, H)][::-s], zed_)
    g.poly([f(0, -D_, 0), f(W_, -D_, 0), f(W_, -D_, H), f(W_ / 2, -D_, Hs), f(0, -D_, H)], zed_)
    c = f(W_ / 2, -D_ + .7, Hs + .35)                          # komín s řadou hrnců
    g.box(c, (.52 + .7 * abs(N.x), .52 + .7 * abs(N.y), 1.5), zed_).box(c + Z_ * .78, (.64 + .7 * abs(N.x), .64 + .7 * abs(N.y), .12), KAM)
    for i in range(3):
        p = c + N * (.34 * (i - 1)) + Z_ * .84
        g.cyl(p, p + Z_ * .34, .10, .085, D.TAS[0], 7).cyl(p + Z_ * .34, p + Z_ * .38, .10, .10, SNE[0], 7)
    mest(f"dum{zrno}", g)
    if jm in NEONY:
        neon_text(f"dum{zrno}", jm, .46, osy(f(W_ / 2, .16, 3.42 + patro - .12), A, N), NEONY[jm], .026)


DOMY = [((-3.72, -5.3), (-3.72, -.8), 6.0, KAM, "KILTS", 1), ((-3.72, -.8), (-3.72, 3.5), 8.0, KAM3, "TEA ROOM", 2), ((-3.72, 3.5), (-3.72, 7.9), 6.2, KAM2, "PIPES", 3),
        ((3.72, .5), (3.72, -4.0), 6.4, KAM3, "WHISKY", 4), ((3.72, 4.6), (3.72, .5), 8.2, KAM2, "BOOKS", 5), ((3.72, 8.7), (3.72, 4.6), 6.4, KAM, "HAGGIS", 6)]


def lampy():
    """Litinové lampy a tartanové vlaječky přes ulici."""
    g = Obj("Lampy")
    for x, y in ((-2.95, -4.4), (2.95, -1.6), (-2.95, 1.8), (2.95, 5.2), (4.7, -6.0), (4.7, -11.0), (-6.6, -9.4)):
        rot(g, [(0, 0), (.17, 0), (.18, .08), (.11, .20), (.085, .55), (.10, .60), (.050, .72), (.042, 2.55), (.075, 2.62), (.035, 2.70), (.03, 2.82)], KOV, 8, (x, y, 0))
        g.box((x, y, 2.40), (.52, .035, .035), KOV)
        c = V((x, y, 2.82))
        g.cyl(c, c + V((0, 0, .05)), .07, .10, KOV, 6).cyl(c + V((0, 0, .05)), c + V((0, 0, .42)), .095, .150, SVI, 6).cyl(c + V((0, 0, .42)), c + V((0, 0, .58)), .185, .04, KOV, 6).cyl(c + V((0, 0, .47)), c + V((0, 0, .62)), .13, .03, SNE[0], 6).ball(c + V((0, 0, .65)), (.03,) * 3, ZLT, 1)
    mest("lampy", g)
    g = Obj("Vlajecky")
    k_ = 0
    for y0, y1, z, pr in ((-4.6, -3.2, 4.9, .55), (-1.2, -1.9, 5.3, .60), (2.4, 1.4, 5.1, .55), (5.6, 6.6, 5.0, .60)):
        a, b, n = V((-3.6, y0, z)), V((3.6, y1, z + .2)), 17
        P = [a.lerp(b, i / n) - V((0, 0, 4 * pr * (i / n) * (1 - i / n))) for i in range(n + 1)]
        for p, r_ in zip(P, P[1:]):
            g.cyl(p, r_, .010, .010, KOV, 3)
            c, d, e = p.lerp(r_, .08), p.lerp(r_, .92), p.lerp(r_, .5) - V((0, 0, .44))
            k_ += 1
            for s in (1, -1):
                g.poly([c + V((0, s * .004, 0)), d + V((0, s * .004, 0)), e + V((0, s * .004, 0))][::s], TAR[k_ % 5])
    mest("vlajky", g, stin=False)


# ============================================================================ hrad na skále a ohnivá cesta k němu
Cx, Cy, H_SK = .0, 13.5, 6.4
f_sk = lambda z: float(np.interp(z, (0, 1.6, 3.2, 4.9, H_SK), (1., .95, .84, .78, .70)))


def celo_skaly(x, z):
    """Souřadnice y na přední straně skály."""
    return Cy - 4.7 * f_sk(z) * math.sqrt(max(0, 1 - ((x - Cx) / (8.0 * f_sk(z))) ** 2))


REKA = []


def hrad():
    g, q, n = Obj("Skala"), random.Random(8), 26
    Zs = [0, .8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6, H_SK]
    P = [[(Cx + 8.0 * f_sk(z) * (1 + q.uniform(-.05, .05)) * math.cos(2 * math.pi * i / n), Cy + 4.7 * f_sk(z) * (1 + q.uniform(-.05, .05)) * math.sin(2 * math.pi * i / n), z + q.uniform(-.14, .14) * (0 < z < H_SK)) for i in range(n)] for z in Zs]
    for j, (a, b) in enumerate(zip(P, P[1:])):
        for i in range(n):
            u, w_ = (i, (i + 1) % n) if (i + j) % 2 else ((i + 1) % n, i)
            for t in (([a[i], a[(i + 1) % n], b[(i + 1) % n]], [a[i], b[(i + 1) % n], b[i]])):
                e = (V(t[1]) - V(t[0])).cross(V(t[2]) - V(t[0]))
                g.poly(t, SNE[0] if e.length and e.normalized().z > .52 else SKA)
    g.poly([(x, y, H_SK) for x, y, _ in P[-1]], SNE[0])
    for i in range(16):                                        # sníh na římsách a keře vřesu
        x, z = q.uniform(-6.4, 6.4), q.uniform(.6, 5.6)
        y = celo_skaly(x, z)
        g.ball((x, y + .10, z), (q.uniform(.3, .8), .32, .13), SNE[0], 1)
        if i % 2:
            g.ball((x + .5, y - .02, z - .1), (.24, .20, .18), (VRE, VRE2)[i % 4 == 1], 1)
    mest("skala", g)
    g = Obj("Hrad")

    def zubit(c, sx, sy, z, m, v=.34):
        """Cimbuří po obvodu obdélníku."""
        for sg in (-1, 1):
            for L_, o_, osa in ((sx, sy, 0), (sy, sx, 1)):
                k_ = max(2, int(L_ / v / 2))
                for i in range(k_ + 1):
                    d = -L_ / 2 + L_ * i / k_
                    p = (c[0] + (d if osa == 0 else sg * o_ / 2), c[1] + (sg * o_ / 2 if osa == 0 else d), z + .13)
                    g.box(p, (v * .72, v * .72, .30), m).box((p[0], p[1], p[2] + .18), (v * .70, v * .70, .07), SNE[0])

    def vez(x, y, sx, sy, z0, h, m, okna=2):
        g.box((x, y, z0 + h / 2), (sx, sy, h), m).box((x, y, z0 + h - .10), (sx + .16, sy + .16, .16), KAM)
        zubit((x, y), sx + .06, sy + .06, z0 + h, m)
        for j in range(okna):
            for u in ((-.25, .25) if sx > 1.6 else (0,)):
                zz = z0 + h * (.40 + .30 * j)
                g.box((x + u * sx, y - sy / 2 - .012, zz), (.20, .04, .40), SVI3).box((x + u * sx, y - sy / 2 - .02, zz + .24), (.30, .06, .07), KAM)
    B = H_SK - .15
    r0 = 2.1                                                   # půlměsícová bašta
    for i in range(18):
        a0, a1 = math.pi + math.pi * i / 18, math.pi + math.pi * (i + 1) / 18
        p = lambda a, z, r_=r0: (-1.6 + r_ * math.cos(a), 11.9 + r_ * .92 * math.sin(a), z)
        g.poly([p(a0, B - 1.2, r0 + .22), p(a1, B - 1.2, r0 + .22), p(a1, B + 1.7), p(a0, B + 1.7)], KAM3 if i % 2 else KAM)
        if i % 2:
            g.box(p((a0 + a1) / 2, B + 1.86, r0 - .10), (.30, .24, .34), KAM, rz=math.degrees((a0 + a1) / 2) + 90).box(p((a0 + a1) / 2, B + 2.06, r0 - .10), (.28, .22, .07), SNE[0], rz=math.degrees((a0 + a1) / 2) + 90)
        if i % 4 == 1:
            g.box(p((a0 + a1) / 2, B + .95, r0 + .10), (.24, .10, .32), SVI3, rz=math.degrees((a0 + a1) / 2) + 90)
    g.poly([(-1.6 + r0 * math.cos(math.pi + math.pi * i / 18), 11.9 + r0 * .92 * math.sin(math.pi + math.pi * i / 18), B + 1.66) for i in range(19)], SNE[0])
    g.box((0, 12.7, B + .55), (9.6, .5, 1.3), KAM2)              # hradby
    for i in range(17):
        x = -4.6 + .575 * i
        g.box((x, 12.55, B + 1.32), (.30, .40, .28), KAM2).box((x, 12.55, B + 1.50), (.29, .38, .07), SNE[0])
    vez(2.2, 13.4, 3.2, 1.7, B, 3.3, KAM, 2), vez(4.6, 13.2, 1.2, 1.2, B, 2.5, KAM3), vez(-4.4, 13.1, 1.4, 1.3, B, 2.2, KAM3), vez(-2.2, 13.9, 1.7, 1.6, B, 3.9, KAM2, 3), vez(.3, 14.2, 1.3, 1.3, B, 4.9, KAM, 3)
    g.box((3.4, 12.50, B + 2.72), (.62, .08, .62), BIL_).cyl((3.4, 12.47, B + 2.72), (3.4, 12.44, B + 2.72), .25, .25, SVI2, 14).box((3.4, 12.42, B + 2.80), (.03, .03, .20), TMA).box((3.4, 12.42, B + 2.82), (.03, .03, .22), TMA, ry=4)      # hodiny těsně před půlnocí
    for x, y, h in ((-4.4, 13.1, 2.2), (4.6, 13.2, 2.5)):        # kuželové stříšky věžiček
        g.cyl((x, y, B + h + .2), (x, y, B + h + 1.35), .62, .02, BRI, 8).cyl((x, y, B + h + .55), (x, y, B + h + 1.38), .44, .02, SNE[0], 8)
    a = V((.3, 14.2, B + 5.0))                                 # vlajka se svatoondřejským křížem
    g.cyl(a, a + V((0, 0, 1.9)), .035, .025, KOV, 5)
    MO, m = D.sm("skt_vlajka", "#1F5FC0", .7, em=.35), 8
    v_ = lambda u, z, s=0.: a + V((.05 + 1.5 * u, .10 * math.sin(6 * u) + s, 1.05 + .80 * z))
    for i in range(m):
        u0, u1 = i / m, (i + 1) / m
        for s in (1, -1):
            g.poly([v_(u0, 0, -.004 * s), v_(u1, 0, -.004 * s), v_(u1, 1, -.004 * s), v_(u0, 1, -.004 * s)][::s], MO)
            for z0, z1 in ((u0, u1), (1 - u0, 1 - u1)):
                e = .10
                g.poly([v_(u0, max(0, z0 - e), -.012 * s), v_(u1, max(0, z1 - e), -.012 * s), v_(u1, min(1, z1 + e), -.012 * s), v_(u0, min(1, z0 + e), -.012 * s)][::s], D.sm("skt_kriz", "#F4F6FF", .7, em=.5))
    mest("hrad", g)
    body = [V((-3.6, 0, 2.3)), V((3.7, 0, 3.3)), V((-3.4, 0, 4.4)), V((3.0, 0, 5.2)), V((.4, 0, 6.0))]      # klikatá cesta pochodní nahoru k hradu
    for p in body:
        p.y = celo_skaly(p.x, p.z) - .10
    PL = D.sm("skt_reka", "#FF9A32", em=3.6, mlh=False)
    PL2 = D.sm("skt_reka2", "#FFD98A", em=4.4, mlh=False)
    k_ = 0
    for a, b in zip(body, body[1:]):
        m = int((b - a).length / .21)
        for i in range(m):
            c = a.lerp(b, i / m) + V((q.uniform(-.05, .05), 0, q.uniform(-.05, .05)))
            c.y = celo_skaly(c.x, c.z) - .16
            if k_ % 12 == 0:
                g = Obj(f"Reka{k_ // 12}")
                REKA.append(g)
            REKA[-1].cyl(c, c + V((0, 0, .15)), .052, .004, (PL, PL2)[k_ % 3 == 0], 5).cyl(c - V((0, 0, .05)), c, .02, .052, PL, 5)
            k_ += 1
    for i, g in enumerate(REKA):
        REKA[i] = mest("reka", g, stin=False)


Y_BR, R_BR = 7.7, 1.25                                          # brána na konci ulice: líc a půlka průchodu
BRANA_OHNE = [(-1.72, Y_BR - .34, 2.02, 1.0), (1.72, Y_BR - .34, 2.02, 1.0)]


def brana():
    """Kamenná brána pod hradem: průjezd, dvě okrouhlé věžičky, erb a kozlíky s ohněm."""
    g, n, H, X = Obj("Brana"), 12, 3.1, 2.0
    ob = [(-R_BR, 0)] + [(-R_BR * math.cos(math.pi * i / n), 1.25 + R_BR * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(R_BR, 0)]
    for (x0, z0), (x1, z1) in zip(ob, ob[1:]):
        g.poly([(x0, Y_BR, z0), (x1, Y_BR, z1), (x1, Y_BR + 1.25, z1), (x0, Y_BR + 1.25, z0)], KAM2)      # klenba průjezdu
        if x1 > x0:
            g.poly([(x0, Y_BR, z0), (x0, Y_BR, H), (x1, Y_BR, H), (x1, Y_BR, z1)][::-1], KAM)
    for s in (-1, 1):
        g.poly([(s * R_BR, Y_BR, 0), (s * X, Y_BR, 0), (s * X, Y_BR, H), (s * R_BR, Y_BR, H)][::s], KAM)
        g.box((s * 3.0, Y_BR + .35, .85), (2.0, .5, 1.7), KAM2).box((s * 3.0, Y_BR + .35, 1.74), (2.0, .6, .10), KAM).box((s * 3.0, Y_BR + .35, 1.83), (2.0, .54, .10), SNE[0])      # zídky k domům
        rot(g, [(.62, 0), (.55, .25), (.52, 3.35), (.64, 3.45), (.64, 3.75), (.50, 3.75)], [KAM2, KAM, KAM, KAM, KAM], 12, (s * 2.15, Y_BR + .25, 0))
        rot(g, [(.72, 3.72), (.02, 5.0)], BRI, 12, (s * 2.15, Y_BR + .25, 0)), rot(g, [(.50, 4.16), (.02, 5.06)], SNE[0], 12, (s * 2.15, Y_BR + .25, 0))
        for z in (1.5, 2.75):
            g.box((s * 2.15, Y_BR - .27, z), (.13, .08, .52), SVI3)
        c = V((s * 1.72, Y_BR - .34, 2.0))                     # kozlík s ohněm
        g.cyl(c + V((0, .34, -.35)), c + V((0, 0, -.12)), .022, .022, KOV, 5).cyl(c - V((0, 0, .16)), c + V((0, 0, .05)), .07, .15, KOV, 8)
        P = V((s * 2.15, Y_BR + .25, 5.0))                     # praporky na věžičkách
        g.cyl(P, P + V((0, 0, .8)), .016, .012, KOV, 4)
        for q in (1, -1):
            g.poly([P + V((.02, q * .004, .78)), P + V((.62, q * .004, .60)), P + V((.02, q * .004, .40))][::q], TAR[0 if s > 0 else 1])
    for i in range(n):                                         # klenáky
        a = math.pi * (i + .5) / n
        g.box((-(R_BR + .11) * math.cos(a), Y_BR - .03, 1.25 + (R_BR + .11) * math.sin(a)), (.24, .12, .33), (KAM2, KAM3)[i % 2], ry=math.degrees(a) - 90)
    g.box((0, Y_BR + .02, H + .02), (3.4, .34, .12), KAM2)
    for i in range(6):
        g.box((-1.32 + .53 * i, Y_BR + .10, H + .24), (.32, .30, .34), KAM).box((-1.32 + .53 * i, Y_BR + .10, H + .44), (.31, .29, .07), SNE[0])
    g.poly([(-R_BR, Y_BR + 1.24, 0), (R_BR, Y_BR + 1.24, 0), (R_BR, Y_BR + 1.24, 2.6), (-R_BR, Y_BR + 1.24, 2.6)], D.sm("skt_nadvori", "#B4561E", .9, em=.55))      # ohně na nádvoří
    c = V((0, Y_BR - .10, 2.86))                                # erb: svatoondřejský kříž
    g.poly([c + V(p) for p in ((-.30, 0, .30), (-.30, 0, -.10), (0, 0, -.42), (.30, 0, -.10), (.30, 0, .30))][::1], ZLT)
    g.poly([c + V(p) for p in ((-.25, -.02, .25), (-.25, -.02, -.08), (0, -.02, -.35), (.25, -.02, -.08), (.25, -.02, .25))], D.sm("skt_vlajka", "#1F5FC0", .7, em=.35))
    for s in (-1, 1):
        g.poly([c + V(p) for p in ((-.25 * s, -.03, .25), (-.17 * s, -.03, .25), (.21 * s, -.03, -.14), (.15 * s, -.03, -.20), (-.25 * s, -.03, .16))][::s], BIL_)
    mest("brana", g)


# ============================================================================ přístav: loďky, maják, rybářské domky, sítě
def lodka(jm, barva, L=3.0, vel=1.):
    """Rybářská loďka; počátek na čáře ponoru uprostřed, příď k +x."""
    g, n = Obj(jm), 9
    BA = D.sm("skt_lod_" + jm, barva, .45)
    w_ = lambda u: .52 * math.sin(math.pi * min(1, u * .62 + .30)) ** .8 * (1 - max(0, u - .55) ** 2 * 3.9)
    f = lambda u, s, z: V(((u - .5) * L, s * w_(u) * (1 if z > .2 else .86 if z > -.1 else .45), z + (.26 * max(0, u - .5) ** 1.6 * 2 if z > .2 else 0)))
    Z = (-.30, -.02, .34, .46)
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        for s in (-1, 1):
            for (a, b), m in zip(zip(Z, Z[1:]), (CRV, BA, BIL_)):
                g.poly([f(u0, s, a), f(u1, s, a), f(u1, s, b), f(u0, s, b)][::s], m)
        g.poly([f(u0, -1, .30), f(u1, -1, .30), f(u1, 1, .30), f(u0, 1, .30)], DRE)
    g.poly([f(0, -1, -.30), f(0, 1, -.30), f(0, 1, .46), f(0, -1, .46)], BA)
    g.box((-.55, 0, .72), (.86, .62, .84), BIL_).box((-.55, 0, 1.17), (1.02, .76, .07), BA).box((-.55, 0, 1.23), (.96, .70, .06), SNE[0]).box((-.11, 0, .84), (.03, .48, .34), SVI2).box((-.55, -.32, .84), (.50, .03, .32), SVI2).box((-.55, .32, .84), (.50, .03, .32), SVI2)
    g.cyl((.35, 0, .3), (.35, 0, 2.5), .035, .025, DRE2, 6).cyl((.35, 0, 1.2), (-.75, 0, 2.1), .02, .02, DRE2, 5)
    P = [V((1.55, 0, .75)), V((.35, 0, 2.5)), V((-1.45, 0, .62))]
    for a, b in zip(P, P[1:]):
        for i in range(9):
            c = a.lerp(b, (i + .5) / 9) - V((0, 0, .10 * math.sin(math.pi * (i + .5) / 9)))
            g.ball(c, (.034, .034, .042), ZAR[i % 5], 1)
            g.cyl(a.lerp(b, i / 9), a.lerp(b, (i + 1) / 9), .006, .006, KOV, 3)
    for s in (-1, 1):
        for i in range(3):
            g.ball(V(((i - 1) * .75, s * .54, .10)), (.10, .05, .10), KOV, 1)
    o = mest("pristav", g)
    LODKY.append((o, vel))
    return o


LODKY, LOD_KDE = [], [(7.7, -5.1, 14, 1.), (11.2, -7.1, 205, 1.05), (8.6, -13.2, -20, .95)]


def pristav():
    for (jm, c) in (("modra", "#2C66C9"), ("cervena", "#C9252E"), ("zelena", "#1E8F6A")):
        lodka(jm, c)
    g, c = Obj("Majak"), (12.6, -4.4, -.2)
    q = random.Random(3)
    for i in range(12):
        a = 2 * math.pi * i / 12
        g.ball((c[0] + 1.0 * math.cos(a), c[1] + .85 * math.sin(a), -.35), (.55, .5, .5), SKA, 1).ball((c[0] + .95 * math.cos(a), c[1] + .80 * math.sin(a), .05), (.40, .36, .12), SNE[0], 1)
    rot(g, [(.80, 0), (.72, .95), (.65, 1.75), (.58, 2.55), (.52, 3.35)], [BIL_, CRV, BIL_, CRV], 14, c)
    rot(g, [(.52, 3.35), (.78, 3.42), (.78, 3.50), (.40, 3.50)], KOV, 14, c), rot(g, [(.40, 3.50), (.40, 4.02)], SVI, 12, c), rot(g, [(.52, 4.02), (.40, 4.30), (.06, 4.50), (0, 4.62)], CRV, 12, c), rot(g, [(.44, 4.20), (.36, 4.36), (.05, 4.56), (0, 4.64)], SNE[0], 12, c)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p = V((c[0] + .74 * math.cos(a), c[1] + .74 * math.sin(a), c[2] + 3.5))
        g.cyl(p, p + V((0, 0, .32)), .014, .014, KOV, 4)
    for z in (1.1, 2.1):
        g.box((c[0] - .20, c[1] - .66, c[2] + z), (.24, .12, .36), SVI2)
    mest("pristav", g)
    g = Obj("Domky")                                           # řada barevných rybářských domků
    for i, (x0, x1, h, b) in enumerate(((7.4, 9.0, 2.5, "#8FB9D6"), (9.0, 10.5, 2.9, "#F0D9A0"), (10.5, 11.9, 2.45, "#E59A8A"))):
        m, y0, y1, xm = D.sm(f"skt_domek{i}", b, .8), -2.35, -.4, (x0 + x1) / 2
        g.box((xm, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), m)
        for s, (ya, yb) in ((1, (y0 - .18, (y0 + y1) / 2)), (-1, (y1 + .18, (y0 + y1) / 2))):
            g.poly([(x0 - .04, ya, h - .05), (x1 + .04, ya, h - .05), (x1 + .04, yb, h + .95), (x0 - .04, yb, h + .95)][::s], BRI)
            g.poly([(x0 - .02, ya + .22 * s, h + .20), (x1 + .02, ya + .26 * s, h + .22), (x1 + .02, yb, h + 1.05), (x0 - .02, yb, h + 1.05)][::s], SNE[0])
        for x in (x0, x1):
            g.poly([(x, y0, h), (x, y1, h), (x, (y0 + y1) / 2, h + .98)], m), g.poly([(x, y1, h), (x, y0, h), (x, (y0 + y1) / 2, h + .98)], m)
        g.box((x0 + .42, y0 - .02, .95), (.62, .06, 1.9), (CRV, KRAM["BOOKS"], KRAM["PIPES"])[i]).box((x1 - .45, y0 - .02, 1.15), (.56, .06, .62), SVI2).box((x1 - .45, y0 - .05, 1.15), (.04, .05, .62), BIL_).box((x1 - .45, y0 - .05, 1.15), (.56, .05, .04), BIL_).box((xm, y0 - .02, h - .45), (.42, .06, .48), SVI2)
        g.box((x1 - .25, -1.38, h + 1.15), (.34, .42, .8), KAM2).box((x1 - .25, -1.38, h + 1.58), (.38, .46, .08), SNE[0])
    mest("pristav", g)
    g = Obj("Naradi")                                          # vrše na humry, sudy, bedny s rybami, sítě, kotva
    for i, (x, y, z, r_) in enumerate(((4.9, -13.6, 0, 10), (4.2, -13.9, 0, -14), (4.55, -13.75, .46, 4), (4.9, -4.2, 0, 20))):
        c = V((x, y, z + .02))
        g.box(c + V((0, 0, .03)), (.72, .46, .06), DRE, rz=r_)
        for j in range(4):
            P = [c + Rz(r_) @ V(((-.33 + .22 * j), .22 * math.cos(math.pi * k_ / 6), .06 + .36 * math.sin(math.pi * k_ / 6))) for k_ in range(7)]
            for a, b in zip(P, P[1:]):
                g.cyl(a, b, .012, .012, DRE2, 4)
        for k_ in range(1, 6, 2):
            a, b = c + Rz(r_) @ V((-.33, .22 * math.cos(math.pi * k_ / 6), .06 + .36 * math.sin(math.pi * k_ / 6))), c + Rz(r_) @ V((.33, .22 * math.cos(math.pi * k_ / 6), .06 + .36 * math.sin(math.pi * k_ / 6)))
            g.cyl(a, b, .007, .007, KRAM["BOOKS"], 3)
    for x, y in ((4.5, -4.5), (4.95, -12.3), (3.2, -14.0), (4.37, -8.2)):
        g.cyl((x, y, 0), (x, y, .32), .20, .245, DRE, 10).cyl((x, y, .32), (x, y, .64), .245, .20, DRE, 10).ball((x, y, .66), (.20, .20, .07), SNE[0], 1)
        for z in (.12, .52):
            g.cyl((x, y, z - .02), (x, y, z + .02), .232, .232, KOV, 10)
    c = V((4.35, -8.2, 0))                                     # kotva opřená o sud
    g.cyl(c + V((.55, 0, .02)), c + V((.10, 0, 1.0)), .045, .04, KOV, 6).cyl(c + V((.04, -.28, .86)), c + V((.24, .28, .90)), .03, .03, KOV, 5)
    for s in (-1, 1):
        g.cyl(c + V((.56, 0, .04)), c + V((.42, s * .30, .16)), .045, .035, KOV, 6).cyl(c + V((.42, s * .30, .16)), c + V((.32, s * .42, .36)), .035, .01, KOV, 6)
    mest("pristav", g)


KUZEL = None


def paprsek():
    """Světelný kužel majáku."""
    m = bpy.data.materials.new("skt_paprsek")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o_, e, t_, x, gr, tc = (nt.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "BsdfTransparent", "MixShader", "MapRange", "TexCoord"))
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    lw, mo, mu = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    lw.inputs[0].default_value, mo.operation, mu.operation = .5, "SUBTRACT", "MULTIPLY"
    mo.inputs[0].default_value = 1.
    e.inputs[0].default_value, e.inputs[1].default_value = srgb("#FFE9B8"), 1.0
    gr.inputs[1].default_value, gr.inputs[2].default_value, gr.inputs[3].default_value, gr.inputs[4].default_value = 0, 13, .42, 0
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs["X"], gr.inputs[0]), nt.links.new(gr.outputs[0], mu.inputs[0]), nt.links.new(lw.outputs["Facing"], mo.inputs[1]), nt.links.new(mo.outputs[0], mu.inputs[1]), nt.links.new(mu.outputs[0], x.inputs[0]), nt.links.new(t_.outputs[0], x.inputs[1]), nt.links.new(e.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], o_.inputs[0])
    m.cycles.emission_sampling = "NONE"
    g = Obj("Paprsek")
    f = lambda i, q: (q, (.16 + 1.19 * q / 13) * math.cos(2 * math.pi * i / 24), (.16 + 1.19 * q / 13) * math.sin(2 * math.pi * i / 24))
    for i in range(24):
        g.poly([f(i, .1), f(i, 13), f(i + 1, 13), f(i + 1, .1)], m)
    o = mest("paprsek", g, stin=False)
    for q in o.data.polygons:
        q.use_smooth = True
    o.visible_diffuse = o.visible_glossy = False
    return o


# ============================================================================ chaloupka: červené dveře, náledí, uvnitř krb a křeslo
X0C, X1C, YD, YB, XD = -12.5, -7.5, -6.2, -2.2, -9.7             # zdi, přední a zadní stěna, osa dveří
SD, HD = 1.06, 2.10                                            # šířka a výška dveří


def chalupa():
    g, go, N = Obj("Chalupa"), Obj("Chalupa_okna"), V((0, -1, 0))
    P0, W_, H = V((X0C, YD, 0)), X1C - X0C, 2.55
    ud = XD - X0C
    D.zed(g, P0, N, W_, H, [(ud - SD / 2, ud + SD / 2, 0, HD), (.72, 1.66, .92, 1.92), (W_ - 1.42, W_ - .52, .92, 1.92)], OMI, .30)
    q = random.Random(4)
    for u in (1.19, W_ - .97):
        D.okno(go, P0 + V((u, .10, 1.42)), N, .92, 1.0, q, True, truhlik=True, sambrana=False)
        for s in (-1, 1):
            ks(g, P0, N, u + s * .62, .05, 1.42, .28, .05, 1.06, CRV), ks(g, P0, N, u + s * .62, .08, 1.42, .18, .03, .90, D.sm("skt_cervena2", "#9A141E", .4))
        ks(g, P0, N, u, .05, 2.04, 1.2, .10, .16, KAM2)
    for s in (-1, 1):                                          # kamenné ostění dveří a rohy
        for j in range(6):
            ks(g, P0, N, ud + s * (SD / 2 + .10 + .03 * (j % 2)), .03, .20 + .36 * j, .22 + .06 * (j % 2), .10, .33, (KAM2, KAM3)[j % 3 == 1])
        for j in range(7):
            ks(g, P0, N, W_ / 2 + s * (W_ / 2 - .08), .02, .18 + .365 * j, .24 + .10 * (j % 2), .08, .34, (KAM2, KAM3)[j % 3 == 0])
    ks(g, P0, N, ud, .04, HD + .13, SD + .52, .14, .26, KAM2), ks(g, P0, N, ud, .10, HD + .29, SD + .60, .28, .07, KAM), ks(g, P0, N, ud, .10, HD + .36, SD + .56, .26, .08, SNE[0])
    for x, a in ((X0C, 1), (X1C, -1)):                         # boční štíty a zadní zeď
        g.poly([(x, YD, 0), (x, YB, 0), (x, YB, H), (x, (YD + YB) / 2, 4.35), (x, YD, H)][::-a], OMI)
    g.poly([(X1C, YB, 0), (X0C, YB, 0), (X0C, YB, H), (X1C, YB, H)], OMI)
    ym, zr = (YD + YB) / 2, 4.45
    for s, y in ((1, YD - .38), (-1, YB + .38)):                 # střecha pod sněhovou peřinou
        a, b = [V((X0C - .25, y, 2.42)), V((X1C + .25, y, 2.42))], [V((X0C - .25, ym, zr)), V((X1C + .25, ym, zr))]
        g.poly([a[0], a[1], b[1], b[0]][::s], BRI), g.poly([a[0] - V((0, 0, .10)), a[1] - V((0, 0, .10)), b[1] - V((0, 0, .10)), b[0] - V((0, 0, .10))][::-s], DRE2)
        g.poly([a[0] - V((0, 0, .10)), a[1] - V((0, 0, .10)), a[1], a[0]][::s], DRE2)
        m = 14
        kr = [.10 + .06 * math.sin(i * 2.3 + s) + .03 * math.sin(i * 5.1) for i in range(m + 1)]
        w_ = lambda i, v, o=.16: a[0].lerp(a[1], i / m).lerp(b[0].lerp(b[1], i / m), v) + V((0, 0, o))
        for i in range(m):
            g.poly([w_(i, kr[i]), w_(i + 1, kr[i + 1]), w_(i + 1, 1.0), w_(i, 1.0)][::s], SNE[0]), g.poly([w_(i, kr[i] - .02, .01), w_(i + 1, kr[i + 1] - .02, .01), w_(i + 1, kr[i + 1]), w_(i, kr[i])][::s], SNE[1])
            if i % 2 and s > 0:                                # rampouchy
                c = a[0].lerp(a[1], (i + .4) / m) - V((0, 0, .08))
                g.cyl(c, c - V((0, 0, .18 + .12 * (i % 3))), .022, .002, LED, 5)
    for x in (X0C + .35, X1C - .35):
        g.box((x, ym, zr + .25), (.62, .74, 1.2), KAM2).box((x, ym, zr + .88), (.74, .86, .12), KAM).box((x, ym, zr + .97), (.70, .82, .10), SNE[0])
        for d in (-.18, .18):
            g.cyl((x, ym + d, zr + .95), (x, ym + d, zr + 1.28), .10, .08, D.TAS[0], 7)
    g.box((XD, YD - .30, .05), (1.5, .62, .12), KAM).box((XD, YD - .02, .02), (SD, .5, .06), KAM2)      # schod a práh
    c = V((XD + .86, YD - .20, 1.92))                          # lucerna u dveří
    g.cyl(c + V((0, .16, .22)), c + V((0, 0, .22)), .016, .016, KOV, 5).cyl(c + V((0, 0, .10)), c + V((0, 0, .22)), .09, .02, KOV, 6).cyl(c - V((0, 0, .12)), c + V((0, 0, .10)), .055, .080, SVI, 6).cyl(c - V((0, 0, .15)), c - V((0, 0, .12)), .07, .07, KOV, 6)
    g.box((XD, YD - .68, 2.50), (1.46, .06, .34), DRE2), D.text(g, "HOGMANAY", .24, osy(V((XD, YD - .72, 2.50)), V((1, 0, 0)), N), ZLT)      # cedule visí před okapem, ať ji nezapadá sníh
    for s in (-1, 1):
        g.cyl((XD + s * .60, YD - .68, 2.66), (XD + s * .60, YD - .60, 2.92), .010, .010, KOV, 4)
    mest("chalupa", g), mest("chalupa_okna", go)
    g = Obj("Dvorek")                                          # pěšina, náledí, zídky, dříví, vřes, závěj
    for i in range(9):
        y = -7.0 - .78 * i
        if i != 1:
            g.box((XD + .06 * (-1) ** i, y, .012), (1.10 + .14 * (i % 2), .70, .05), (KAM2, KAM3)[i % 3 == 1], rz=3 * (-1) ** i)
    g.poly([(XD + (.82 + .08 * math.sin(3 * a)) * math.cos(a), -7.72 + (.62 + .06 * math.sin(2 * a + 1)) * math.sin(a), .046) for a in (2 * math.pi * i / 20 for i in range(20))], LED)
    for x0, x1, y in ((-13.2, -11.2, -9.7), (-8.1, -6.9, -9.7)):
        for j in range(3):
            for i in range(int((x1 - x0) / .36)):
                g.ball((x0 + .18 + .36 * i + .16 * (j % 2), y + .03 * (-1) ** i, .13 + .21 * j), (.21, .19, .13), (KAM2, KAM3, SKA)[(i * 2 + j) % 3], 1)
        g.box(((x0 + x1) / 2, y, .68), (x1 - x0, .40, .10), SNE[0])
    for i in range(3):
        for j in range(4 - i):
            c = V((-8.0, -6.50 - .02 * i, .13 + .21 * i))
            g.cyl(c + V((-.36 + .24 * j + .12 * i, -.22, 0)), c + V((-.36 + .24 * j + .12 * i, .22, 0)), .115, .115, DRE2, 8).cyl(c + V((-.36 + .24 * j + .12 * i, -.225, 0)), c + V((-.36 + .24 * j + .12 * i, -.222, 0)), .09, .09, DRE, 8)
    g.box((-8.0, -6.5, .80), (.60, .46, .08), SNE[0])
    for i in range(12):
        x, y = ((-12.7, -7.1), (-13.2, -10.7), (-6.6, -10.4), (-7.0, -7.4))[i % 4]
        x, y, s = x + q.uniform(-.4, .4), y + q.uniform(-.4, .4), q.uniform(.16, .32)
        g.ball((x, y, s * .5), (s, s, s * .8), (VRE, VRE2)[i % 2], 1).ball((x, y, s * 1.1), (s * .7, s * .7, s * .3), SNE[0], 1)
    mest("chalupa", g)
    g, c = Obj("Snehulak"), V((-11.7, -8.1, .02))                # sněhulák v kiltu
    for z, r_ in ((.34, .40), (.92, .29), (1.36, .20)):
        g.ball(c + V((0, 0, z)), (r_, r_, r_ * .92), SNE[0], 2)
    R = [(.30, .78), (.34, .70), (.44, .46), (.47, .36)]
    rot(g, R, TAR[1], 18, tuple(c)), rot(g, [(.31, .76), (.33, .80), (.29, .83)], KOV, 14, tuple(c))
    g.cyl(c + V((0, -.19, 1.36)), c + V((0, -.40, 1.33)), .035, .004, D.sm("skt_mrkev", "#F08A2A", .7), 6)
    for s in (-1, 1):
        g.ball(c + V((s * .075, -.175, 1.44)), (.024,) * 3, KOV, 1).cyl(c + V((s * .24, 0, 1.0)), c + V((s * .62, -.10, 1.22)), .018, .010, DRE2, 4)
    for i in range(3):
        g.ball(c + V((0, -.285, .84 + .10 * i)), (.022,) * 3, KOV, 1)
    g.cyl(c + V((0, 0, 1.52)), c + V((.01, 0, 1.56)), .17, .18, KOV, 12).cyl(c + V((.01, 0, 1.56)), c + V((.04, 0, 1.64)), .25, .16, KRAM["PIPES"], 12).ball(c + V((.03, 0, 1.67)), (.045,) * 3, CRV, 1)
    mest("chalupa", g)


def dvere():
    """Křídlo dveří zavěšené na levé straně (při pohledu zvenku), počátek v pantu u země."""
    g, w_ = Obj("Dvere"), SD - .03
    for i in range(5):
        g.box((w_ * (i + .5) / 5, 0, HD / 2), (w_ / 5 - .008, .055, HD - .03), CRV)
    for z in (.30, 1.05, 1.80):
        g.box((w_ / 2, .036, z), (w_ - .06, .03, .13), CRV).box((.24, -.034, z), (.46, .014, .055), KOV)
    g.ball((w_ - .10, -.065, 1.0), (.036,) * 3, ZLT, 1).ball((w_ - .10, .065, 1.0), (.036,) * 3, ZLT, 1).cyl((w_ - .10, -.06, 1.0), (w_ - .10, .06, 1.0), .014, .014, ZLT, 6)
    c = V((w_ / 2, -.075, 1.52))                               # věnec s tartanovou mašlí
    for i in range(16):
        a = 2 * math.pi * i / 16
        g.ball(c + V((.20 * math.sin(a), 0, .20 * math.cos(a))), (.062, .048, .062), (JEH, KRAM["BOOKS"])[i % 2], 1)
        if i % 3 == 0:
            g.ball(c + V((.20 * math.sin(a), -.05, .20 * math.cos(a))), (.022,) * 3, CRV, 1)
    for s in (-1, 1):
        g.poly([c + V(p) for p in ((0, -.065, -.20), (s * .17, -.075, -.11), (s * .17, -.070, -.29))][::s], TAR[0]), g.poly([c + V(p) for p in ((0, -.06, -.21), (s * .035, -.065, -.44), (s * .12, -.065, -.42))][::s], TAR[0])
    g.cyl(c + V((0, 0, -.46)), c + V((0, -.02, -.60)), .036, .036, ZLT, 8)
    return mest("dvere", g)


def pokoj():
    """Uvnitř chaloupky: krb, ušák, stromeček, hodiny, tartanový koberec a lahve na polici."""
    g = Obj("Pokoj")
    a, b, c, d, H = X0C + .28, X1C - .28, YD + .30, YB - .18, 2.42
    g.poly([(a, c, .05), (b, c, .05), (b, d, .05), (a, d, .05)], PRK), g.poly([(a, c, H), (a, d, H), (b, d, H), (b, c, H)], DRE)
    ZE1, ZE2 = D.sm("skt_tapeta", "#2F6E5C", .85), D.sm("skt_tapeta2", "#37806A", .85)
    nx = 20
    for i in range(nx):                                        # pruhovaná tapeta, dole dřevěné obložení
        x0, x1 = a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx
        g.poly([(x0, d, .9), (x1, d, .9), (x1, d, H), (x0, d, H)][::-1], (ZE1, ZE2)[i % 2]), g.box(((x0 + x1) / 2, d + .02, .46), (x1 - x0 - .015, .05, .88), DRE2)
    for x, s in ((a, 1), (b, -1)):
        for i in range(16):
            y0, y1 = c + (d - c) * i / 16, c + (d - c) * (i + 1) / 16
            g.poly([(x, y0, .9), (x, y1, .9), (x, y1, H), (x, y0, H)][::-s], (ZE1, ZE2)[i % 2]), g.box((x - s * .02, (y0 + y1) / 2, .46), (.05, y1 - y0 - .015, .88), DRE2)
    g.box(((a + b) / 2, d - .02, .92), (b - a, .07, .05), DRE), g.box((a + .02, (c + d) / 2, .92), (.07, d - c, .05), DRE), g.box((b - .02, (c + d) / 2, .92), (.07, d - c, .05), DRE)
    for (x0, x1, z0, z1) in ((a, XD - SD / 2, 0, H), (XD + SD / 2, b, 0, H), (XD - SD / 2, XD + SD / 2, HD, H)):      # vnitřní líc přední zdi (okna zevnitř tmavá)
        g.poly([(x0, c, z0), (x1, c, z0), (x1, c, z1), (x0, c, z1)][::-1], ZE1)
    for u in (1.19, X1C - X0C - .97):
        x = X0C + u
        g.box((x, c + .02, 1.42), (.86, .05, .96), D.OKT)
        for s in (-1, 1):
            g.box((x + s * .50, c + .07, 1.42), (.30, .07, 1.20), TAR[0])
        g.box((x, c + .08, 2.06), (1.4, .06, .06), ZLT)
    for i in range(4):                                         # trámy
        g.box((a + .5 + 1.15 * i, (c + d) / 2, H - .07), (.14, d - c, .14), DRE2)
    # krb
    kx, ky = KRB
    g.box((kx, ky, .60), (1.70, .50, 1.20), KAM2).box((kx, ky - .26, .47), (.98, .04, .80), TMA).box((kx, ky - .02, 1.24), (1.96, .64, .10), DRE2).box((kx, ky + .06, 1.80), (1.30, .36, 1.10), KAM2)
    for i in range(18):
        s, j = (-1) ** i, i // 2
        g.box((kx + s * (.66 - .015 * (j % 2)), ky - .265, .10 + .118 * j), (.36, .06, .105), (KAM, KAM3, KAM2)[(i + j) % 3])
    for i in range(7):
        g.box((kx - .51 + .17 * i, ky - .28, .96 + .03 * math.sin(math.pi * i / 6)), (.155, .08, .22), (KAM, KAM3)[i % 2])
    g.box((kx, ky - .42, .05), (1.5, .40, .07), KAM)
    for i in range(3):
        g.cyl((kx - .28 + .10 * i, ky - .34, .13 + .06 * (i % 2)), (kx + .26 - .06 * i, ky - .26, .14 + .07 * (i == 1)), .055, .05, DRE2, 7)
    for s in (-1, 1):
        g.cyl((kx + s * .80, ky - .08, 1.29), (kx + s * .80, ky - .08, 1.50), .035, .03, ZLT, 8).cyl((kx + s * .80, ky - .08, 1.50), (kx + s * .80, ky - .08, 1.68), .022, .022, BIL_, 7)
    for i in range(3):                                         # punčochy na římse, hodiny, obraz jezera s příšerou
        x = kx - .42 + .42 * i
        g.box((x, ky - .33, 1.08), (.11, .05, .22), TAR[i]).box((x + .035, ky - .335, .955), (.18, .055, .08), TAR[i])
    g.cyl((kx, ky - .10, 1.29), (kx, ky - .16, 1.29), .001, .001, ZLT, 3)
    g.box((kx + .02, ky - .13, 1.92), (.78, .04, .56), ZLT).box((kx + .02, ky - .155, 1.92), (.68, .02, .46), D.sm("skt_obraz", "#5D86B8", .6)).box((kx + .02, ky - .168, 1.79), (.68, .012, .20), D.sm("skt_obraz2", "#2D557E", .5))
    for x, r_ in ((-.14, .045), (-.02, .055), (.10, .045)):
        g.cyl((kx + x, ky - .172, 1.88), (kx + x, ky - .180, 1.88), r_, r_, JEH, 9)
    g.cyl((kx + .19, ky - .176, 1.86), (kx + .23, ky - .176, 2.03), .024, .020, JEH, 6).ball((kx + .255, ky - .178, 2.04), (.042, .012, .026), JEH, 1)
    # police s lahvemi a knihami
    for z in (1.25, 1.62, 1.99):
        g.box((b - .16, d - .55, z), (.28, .95, .035), DRE)
        for i in range(7):
            y = d - .95 + .13 * i
            if (i + int(z * 10)) % 3:
                g.box((b - .16, y, z + .14), (.18, .060 + .02 * (i % 2), .24 - .03 * (i % 2)), D.BAREV[(i * 2 + int(z * 9)) % 5])
            else:
                m = D.sm("skt_lahevC4", "#C46A1C", .12, em=.25)
                g.cyl((b - .16, y, z + .018), (b - .16, y, z + .20), .045, .045, m, 7).cyl((b - .16, y, z + .20), (b - .16, y, z + .30), .035, .014, m, 7)
    mest("pokoj", g)
    g = Obj("Koberec")
    g.box((XD - .2, -4.0, .062), (2.9, 1.9, .02), TAR[0])
    for i in range(24):
        for s in (-1, 1):
            g.box((XD - .2 + s * 1.49, -4.92 + .08 * i, .058), (.09, .03, .012), BIL_)
    mest("pokoj", g)
    g, c = Obj("Stromek"), V((X1C - .95, YB - .95, .03))
    g.cyl(c, c + V((0, 0, .3)), .05, .05, DRE2, 6).cyl(c, c + V((0, 0, .20)), .20, .23, TAR[0], 10)
    for i in range(4):
        z = .28 + .42 * i
        g.cyl(c + V((0, 0, z)), c + V((0, 0, z + .62)), .58 - .12 * i, .02, JEH, 10)
    for i in range(30):
        u = (i + .5) / 30
        a, r_, z = i * 2.4, (.56 - .44 * u) * .96, .34 + 1.45 * u
        g.ball(c + V((r_ * math.cos(a), r_ * math.sin(a), z)), (.030,) * 3, ZAR[i % 5] if i % 2 else (CRV, ZLT, N_MOD)[i % 3], 1)
    for i in range(5):
        a = 2 * math.pi * i / 5
        g.poly([c + V((0, -.02 * s, 2.18)) + V((.11 * math.sin(a + o_), 0, .11 * math.cos(a + o_))) * k_ for s, o_, k_ in ((1, -.5, .45), (1, 0, 1), (1, .5, .45), (1, 1.0, .0))], ZLT)
    mest("pokoj", g)


KRB = (-10.95, YB - .42)                                         # krb u zadní stěny vlevo


def hory():
    """Vysočina v několika vrstvách za sklem a měsíc."""
    for R, h, c, sn, s, em in ((96, 30, "#4A62A8", 1, 3, .30), (72, 17, "#38509A", 1, 7, .26), (50, 8.5, "#2B3F86", 0, 5, .22)):
        g, q, n = Obj("Hory"), random.Random(s), 40
        m, m2 = D.sm(f"skt_hory{s}", c, .9, em=em, mlh=False), D.sm(f"skt_hory_snih{s}", "#CFDCFF", .9, em=.40, mlh=False)
        H_ = [h * (.35 + .65 * q.random()) * (1.1 if i % 2 else .62) for i in range(n)]
        p = lambda i, z, r_=0: ((R - r_) * math.cos(2 * math.pi * i / n), (R - r_) * math.sin(2 * math.pi * i / n), z)
        for i in range(n):
            a, b = H_[i], H_[(i + 1) % n]
            g.poly([p(i, -8), p(i + 1, -8), p(i + 1, b), p(i, a)], m)
            if sn and a > h * .55:                             # zasněžený vrcholek s cípy
                l, r_ = H_[(i - 1) % n], b
                f = lambda u: V(p(i, a, .4)).lerp(V(p(i + (1 if u > 0 else -1), r_ if u > 0 else l, .4)), abs(u))
                g.poly([f(0), f(-.34), f(-.20) - V((0, 0, h * .10)), f(-.09) - V((0, 0, h * .03)), V(p(i, a, .4)) - V((0, 0, h * .20)), f(.10) - V((0, 0, h * .04)), f(.20) - V((0, 0, h * .11)), f(.34)], m2)
        mest("hory", g, stin=False)


def zare():
    """Polární záře: zvlněné zelené a fialové závěsy, dole ostré, nahoře se ztrácejí."""
    for k_, (th0, th1, R, z0, h, c0, c1, s) in enumerate(((40, 142, 88, 34, 30, "#3CF0A0", "#7A5CFF", 1.), (66, 166, 100, 46, 34, "#38E0C8", "#C05CFF", 2.3), (205, 300, 92, 36, 26, "#3CF0A0", "#4F7CFF", 4.))):
        m = bpy.data.materials.new(f"skt_zare{k_}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        o_, e, t_, x, uv, sx, ra = (nt.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "BsdfTransparent", "MixShader", "UVMap", "SeparateXYZ", "ValToRGB"))
        cr = ra.color_ramp
        for p_, c, a in ((0., c0, 0.), (.10, c0, .62), (.45, c0, .30), (.75, c1, .16), (1., c1, 0.)):
            el = cr.elements[0] if p_ == 0 else cr.elements[-1] if p_ == 1. else cr.elements.new(p_)
            el.color = (*srgb(c)[:3], a)
        e.inputs[1].default_value = .85
        no, mu = nt.nodes.new("ShaderNodeTexWave"), nt.nodes.new("ShaderNodeMath")
        no.inputs["Scale"].default_value, no.inputs["Distortion"].default_value, mu.operation = 2.6, 3.0, "MULTIPLY"
        L_ = nt.links.new
        L_(uv.outputs[0], sx.inputs[0]), L_(sx.outputs["Y"], ra.inputs[0]), L_(ra.outputs[0], e.inputs[0]), L_(uv.outputs[0], no.inputs[0]), L_(ra.outputs[1], mu.inputs[0]), L_(no.outputs[1], mu.inputs[1])
        ad = nt.nodes.new("ShaderNodeMapRange")
        ad.inputs[3].default_value, ad.inputs[4].default_value = .45, 1.
        L_(no.outputs[1], ad.inputs[0]), L_(ad.outputs[0], mu.inputs[1])
        kraj = mu.outputs[0]
        for a_, b_ in ((0, 3.4), (16.1, 12.7)):                 # oba konce závěsu se ztrácejí do ztracena, jinak je v obloze useknutá hrana
            mr, kr = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMath")
            mr.interpolation_type, mr.inputs[1].default_value, mr.inputs[2].default_value, kr.operation = "SMOOTHSTEP", a_, b_, "MULTIPLY"
            L_(sx.outputs["X"], mr.inputs[0]), L_(kraj, kr.inputs[0]), L_(mr.outputs[0], kr.inputs[1])
            kraj = kr.outputs[0]
        L_(kraj, x.inputs[0]), L_(t_.outputs[0], x.inputs[1]), L_(e.outputs[0], x.inputs[2]), L_(x.outputs[0], o_.inputs[0])
        m.cycles.emission_sampling = "NONE"
        n, me = 46, bpy.data.meshes.new("Zare")
        VR_, F, UV_ = [], [], []
        for i in range(n + 1):
            a = rad(th0 + (th1 - th0) * i / n)
            r_ = R + 7 * math.sin(i * .42 + s) + 3 * math.sin(i * .97 + 2 * s)
            zz = z0 + 4 * math.sin(i * .23 + s)
            VR_ += [(r_ * math.cos(a), r_ * math.sin(a), zz), (1.03 * r_ * math.cos(a), 1.03 * r_ * math.sin(a), zz + h * (.75 + .25 * math.sin(i * .61 + s)))]
        for i in range(n):
            F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
            UV_ += [(i * .35, 0), ((i + 1) * .35, 0), ((i + 1) * .35, 1), (i * .35, 1)]
        me.from_pydata(VR_, [], F)
        me.uv_layers.new(name="UV").data.foreach_set("uv", np.array(UV_, np.float32).ravel())
        me.materials.append(m)
        o = bpy.data.objects.new("Zare", me)
        sc.collection.objects.link(o)
        mest("zare", o, stin=False)
        o.visible_diffuse = o.visible_glossy = False


zeme()
MORE = More()
for d_ in DOMY:
    dum(*d_)
lampy(), hrad(), pristav(), chalupa(), pokoj(), hory(), zare()
KUZEL, DVERE = paprsek(), dvere()
brana()
for txt_, v_, z_, m_ in (("HAPPY", .64, 5.05, N_CER), ("HOGMANAY", .46, 4.25, N_ZLT)):      # neon na boku palírny nad přístavem
    neon_text("dum4", txt_, v_, osy(V((5.45, -4.17, z_)), V((1, 0, 0)), V((0, -1, 0))), m_, .018).data.space_character = 1.24 if txt_ == "HAPPY" else 1.38
for s_ in (-1, 1):
    neon("dum4", [(5.45 + s_ * x_, -4.17, 3.05 + z_) for x_, z_ in ((.02, -.55), (.03, -.10), (.20, .0), (.26, .16), (.16, .30), (.0, .33))], N_ZEL, .022)      # bodlák
    neon("dum4", [(5.45 + s_ * .02, -4.17, 2.62), (5.45 + s_ * .26, -4.17, 2.86), (5.45 + s_ * .46, -4.17, 2.80), (5.45 + s_ * .30, -4.17, 2.68), (5.45 + s_ * .02, -4.17, 2.50)], N_ZEL, .020)
for i_ in range(5):
    neon("dum4", [(5.45 + .05 * (i_ - 2), -4.17, 3.42), (5.45 + .13 * (i_ - 2), -4.17, 3.80 - .035 * abs(i_ - 2))], N_CER, .022)
kopule()
g_, q_ = Obj("Stromy"), random.Random(6)
for x_, y_, v_ in ((-13.4, -3.4, 2.7), (-11.4, .2, 3.4), (-9.4, 3.2, 3.0), (-10.8, 6.2, 3.6), (-8.4, 8.0, 2.8), (9.8, 3.6, 3.2), (11.6, 1.6, 2.7), (8.8, 7.4, 3.4), (-14.0, -7.8, 2.2)):
    z_ = hrb(x_, y_)
    g_.cyl((x_, y_, z_), (x_, y_, z_ + v_ * .3), .10, .08, DRE2, 6)
    for i_ in range(4):
        z0_, r_ = z_ + v_ * (.14 + .20 * i_), v_ * (.27 - .055 * i_)
        g_.cyl((x_, y_, z0_), (x_, y_, z0_ + v_ * .30), r_, .02, JEH, 9).cyl((x_, y_, z0_ + v_ * .09), (x_, y_, z0_ + v_ * .31), r_ * .68, .02, SNE[0], 9)
mest("stromy", g_)


# ============================================================================ obloha: noc na severu, hvězdy, měsíc
MESIC_S = V((-.55, .78, .52)).normalized()


def obloha():
    w_ = bpy.data.worlds.new("Svet_sk")
    w_.use_nodes = True
    nt = w_.node_tree
    bg, out = next(n for n in nt.nodes if n.type == "BACKGROUND"), next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    N = lambda t_, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t_))
    L_ = nt.links.new
    tc, sx, ra, dt, m2, vo, hv, a2, a3, lp, b2, ms = N("TexCoord"), N("SeparateXYZ"), N("ValToRGB"), N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHERSTEP"), N("TexVoronoi"), N("MapRange"), N("Mix", data_type="RGBA", blend_type="ADD"), N("Mix", data_type="RGBA", blend_type="ADD"), N("LightPath"), N("Background"), N("MixShader")
    L_(tc.outputs["Generated"], sx.inputs[0]), L_(sx.outputs["Z"], ra.inputs[0]), L_(tc.outputs["Generated"], dt.inputs[0]), L_(tc.outputs["Generated"], vo.inputs["Vector"])
    cr = ra.color_ramp
    for p, c in ((0., "#5B6FB4"), (.10, "#3F5CB0"), (.28, "#24459A"), (.55, "#142C70"), (1., "#0A174A")):
        e = cr.elements[0] if p == 0 else cr.elements[-1] if p == 1 else cr.elements.new(p)
        e.color = srgb(c)
    dt.inputs[1].default_value = MESIC_S
    m2.inputs[1].default_value, m2.inputs[2].default_value, m2.inputs[4].default_value = math.cos(rad(20)), math.cos(rad(3)), .45
    vo.inputs["Scale"].default_value = 60.
    hv.inputs[1].default_value, hv.inputs[2].default_value, hv.inputs[3].default_value, hv.inputs[4].default_value = .035, .10, 1.3, 0.
    L_(dt.outputs["Value"], m2.inputs[0]), L_(vo.outputs["Distance"], hv.inputs[0])
    a2.inputs[7].default_value, a3.inputs[7].default_value = srgb("#8FA2F0"), srgb("#FFF6E0")
    L_(m2.outputs[0], a2.inputs[0]), L_(ra.outputs[0], a2.inputs[6]), L_(hv.outputs[0], a3.inputs[0]), L_(a2.outputs[2], a3.inputs[6]), L_(a3.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = .95
    b2.inputs[0].default_value, b2.inputs[1].default_value = srgb("#6A80CC"), .78      # rozptýlené světlo scény
    L_(lp.outputs["Is Camera Ray"], ms.inputs[0]), L_(b2.outputs[0], ms.inputs[1]), L_(bg.outputs[0], ms.inputs[2]), L_(ms.outputs[0], out.inputs[0])
    w_.light_settings.distance = 2.5
    return w_, b2.inputs[1]


SVETY["mesto"], ROZPTYL = obloha()
g_ = Obj("Mesic")
g_.poly([(6.4 * math.cos(2 * math.pi * i / 36), 6.4 * math.sin(2 * math.pi * i / 36), 0) for i in range(36)], D.sm("skt_mesic", "#FFF2D0", 1., em=1.02, mlh=False))
for x_, y_, r_ in ((-1.8, 1.6, 1.3), (1.6, 2.2, .9), (.6, -1.9, 1.5), (-2.4, -2.0, .8), (3.0, -.6, .7)):
    g_.poly([(x_ + r_ * math.cos(2 * math.pi * i / 14), y_ + r_ * math.sin(2 * math.pi * i / 14), .1) for i in range(14)], D.sm("skt_mesic2", "#DCCBA0", 1., em=.86, mlh=False))
o_ = mest("mesic", g_, stin=False)
o_.matrix_world = T(*(MESIC_S * 150)) @ (-MESIC_S).to_track_quat("Z", "Y").to_matrix().to_4x4()
SNIH_M = Snih()
# ============================================================================ 5 světla: studený měsíc proti ohni
SV("Sk_mesic", "SUN", (0, 0, 20), (3.2, -7.5, 0), 1.2, "#A9BEFF", angle=.12)
SV("Sk_nebe", "AREA", (0, -4, 11), (0, 0, 0), 560, "#9FB4FF", size=11)
SV("Sk_ulice", "AREA", (0, 1.4, 4.6), (0, 1.4, 0), 300, "#FFC07A", size=5.4, shape="RECTANGLE", size_y=11.)
SV("Sk_hrad", "SPOT", (0, 6.4, .6), (0, 13.2, 7.0), 2600, "#FFB46A", spot_size=rad(78), spot_blend=.7, shadow_soft_size=.6)
SV("Sk_hrad2", "SPOT", (-6.5, 8.6, 1.), (1.0, 13.4, 7.5), 1500, "#9A6CFF", spot_size=rad(70), spot_blend=.7, shadow_soft_size=.6)
SV("Sk_pristav", "AREA", (7.6, -6.4, 5.4), (6.6, -7.4, 0), 230, "#FFCB8E", size=5.)
SV("Sk_dvere", "AREA", (XD + .2, -9.2, 3.1), (XD, YD, 1.0), 95, "#FFC98A", size=1.6)
SV_POKOJ = [SV("Sk_pokoj", "AREA", (XD, -4.1, 2.30), (XD, -4.1, 0), 62, "#FFD9A6", size=1.8), SV("Sk_krb", "AREA", (KRB[0], KRB[1] - .70, .55), (KRB[0] + .8, -5.2, .9), 70, "#FF8A3A", size=.8)]
OHNIVA = SV("Sk_pochodne", "AREA", (0, -1.5, 3.4), (0, -1.5, 0), 900, "#FF9A45", size=4.6, shape="RECTANGLE", size_y=9.)
ZTL = [(bsdf(m).inputs["Emission Strength"], bsdf(m).inputs["Emission Strength"].default_value) for m in (SVI, SVI2, *D.OKS, N_CER, N_MOD, N_ZLT)]


# ============================================================================ plameny
def _ohen_mat(jm, c, em, rub):
    """Svítící barva; rub = je vidět jen odvrácená strana, takže světlejší jádro plamene prosvítá před ní."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o_, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(c), em
    if rub:
        x, t_, ge = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(ge.outputs["Backfacing"], x.inputs[0]), nt.links.new(t_.outputs[0], x.inputs[1]), nt.links.new(e.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], o_.inputs[0])
    else:
        nt.links.new(e.outputs[0], o_.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


OH_MAT = [_ohen_mat("skt_ohen0", "#FF5A14", 2.6, True), _ohen_mat("skt_ohen1", "#FF9E24", 3.4, True), _ohen_mat("skt_ohen2", "#FFE79A", 4.2, False)]


class Plameny:
    """Mihotavé low-poly plameny v jedné síti: tři vrstvy (oranžová, zlatá, světlé jádro)."""
    def __init__(self, n=96, seg=6):
        Bz = ((0, .52), (.14, 1.), (.38, .86), (.66, .46))
        B, self.W = [], []
        for j, (kr, kh, dz) in enumerate(((1., 1., 0.), (.66, .72, .015), (.36, .46, .03))):
            for z, r_ in Bz:
                for i in range(seg):
                    a = 2 * math.pi * (i + .5 * (j % 2)) / seg
                    B.append((kr * r_ * math.cos(a), kr * r_ * math.sin(a), kh * z + dz))
            B.append((0, 0, kh + dz))
        k_ = 4 * seg + 1
        F, M_ = [], []
        for v in range(n):
            for j in range(3):
                o0 = v * 3 * k_ + j * k_
                for a in range(3):
                    for i in range(seg):
                        F.append((o0 + a * seg + i, o0 + a * seg + (i + 1) % seg, o0 + (a + 1) * seg + (i + 1) % seg, o0 + (a + 1) * seg + i))
                        M_.append(j)
                for i in range(seg):
                    F.append((o0 + 3 * seg + i, o0 + 3 * seg + (i + 1) % seg, o0 + 4 * seg))
                    M_.append(j)
                F.append(tuple(o0 + i for i in range(seg))[::-1])
                M_.append(j)
        self.n, self.B, self.f = n, np.array(B), np.random.default_rng(3).random(n) * 40
        self.me = bpy.data.meshes.new("Plameny")
        self.me.from_pydata([(0, 0, -50)] * (n * 3 * k_), [], F)
        for m in OH_MAT:
            self.me.materials.append(m)
        self.me.polygons.foreach_set("material_index", M_)
        self.o = bpy.data.objects.new("Plameny", self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, t, L):
        """L = [(x, y, z, velikost, náklon x, náklon y)]; velikost 1 = pochodeň (30 cm)."""
        n = self.n
        P = np.zeros((n, 6))
        P[:, 2] = -50
        if len(L):
            Q = np.array([(*q, 0, 0)[:6] for q in L[:n]], float)
            P[:len(Q)] = Q
        self.o.hide_render = not len(L)
        s, f, B = P[:, 3:4], self.f[:, None], self.B[None]
        z = np.broadcast_to(B[..., 2], (n, self.B.shape[0]))
        h = 1 + .16 * np.sin(17 * t + f) + .09 * np.sin(29 * t + 2 * f)
        u = z ** 1.35
        x = B[..., 0] * .066 * s * (1 + .10 * np.sin(21 * t + 3 * f)) + s * u * (.050 * np.sin(11 * t + f + 3.6 * z) + .30 * P[:, 4:5])
        y = B[..., 1] * .066 * s * (1 + .10 * np.sin(21 * t + 3 * f)) + s * u * (.050 * np.cos(9 * t + 2 * f + 3.2 * z) + .30 * P[:, 5:6])
        self.me.vertices.foreach_set("co", (np.stack([x, y, z * .30 * s * h], 2) + P[:, None, :3]).astype(np.float32).ravel())
        self.me.update()


PLAM = Plameny()


class Stopy:
    """Ohnivé stopy za točícími se koulemi: trubice podél skutečné dráhy, k ocasu se zužuje."""
    K_, S_ = 30, 6

    def __init__(self, n=7):
        self.n, F, M_ = n, [], []
        k_, s = self.K_, self.S_
        for v in range(n):
            for j in range(2):
                o0 = (2 * v + j) * k_ * s
                for a in range(k_ - 1):
                    for i in range(s):
                        F.append((o0 + a * s + i, o0 + a * s + (i + 1) % s, o0 + (a + 1) * s + (i + 1) % s, o0 + (a + 1) * s + i))
                        M_.append(j)
        self.me = bpy.data.meshes.new("Stopy")
        self.me.from_pydata([(0, 0, -50)] * (n * 2 * k_ * s), [], F)
        self.me.materials.append(OH_MAT[0]), self.me.materials.append(OH_MAT[2])
        self.me.polygons.foreach_set("material_index", M_)
        self.o = bpy.data.objects.new("Stopy", self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, t, drahy, delka=.34, r_=.135):
        """drahy = [funkce času → místo]; delka = kolik vteřin zpátky je stopa vidět."""
        self.o.hide_render = not drahy
        V_ = np.zeros((self.n * 2, self.K_, self.S_, 3))
        V_[..., 2] = -50
        for i, dr in enumerate(drahy[:self.n]):
            P = np.array([tuple(dr(t - delka * k_ / (self.K_ - 1))) for k_ in range(self.K_)])
            e = np.gradient(P, axis=0)
            e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6)
            a = np.cross(e, np.array([.13, .21, .97]))
            a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)
            b = np.cross(e, a)
            u = 1 - np.arange(self.K_) / (self.K_ - 1)
            for j, kr in enumerate((1., .48)):
                rr_ = r_ * kr * u ** .85 * (1 + .16 * np.sin(np.arange(self.K_) * 1.9 + t * 40 + i))
                for q in range(self.S_):
                    w_ = 2 * math.pi * q / self.S_
                    V_[2 * i + j, :, q] = P + (a * math.cos(w_) + b * math.sin(w_)) * rr_[:, None]
        self.me.vertices.foreach_set("co", V_.astype(np.float32).ravel())
        self.me.update()


STOPY = Stopy()


# ============================================================================ lidé v kiltech
DAV_M = dav_site("dav_sk") if os.path.exists(f"{HERE}/postavy/dav_sk/dav_sk.blend") else {}
N_LIDI = max(i for i, _ in DAV_M) + 1 if DAV_M else 0
DUDAK, VIKING = 0, 6


class Lidi:
    """Zásoba postav; set() dostane seznam (kdo, x, y, natočení, póza, výška, velikost ohně)."""
    def __init__(self, n=54):
        self.L, self.M, self.ohne = [], [I4] * n, []              # postavy, jejich místa a plameny pochodní
        for i in range(n):
            o = bpy.data.objects.new("Lide", DAV_M[i % N_LIDI, 0])
            sc.collection.objects.link(o)
            self.L.append(mest("dav", o))

    def set(self, t, S_):
        """Rozestaví lidi a vrátí plameny jejich pochodní."""
        P = []
        for i, o in enumerate(self.L):
            o.hide_render = i >= len(S_)
            if o.hide_render:
                continue
            j, x, y, yaw, p, z, oh = S_[i]
            me = DAV_M[j % N_LIDI, p]
            if o.data != me:
                o.data = me
            f = (i * .618) % 1
            M_ = T(x, y, z) @ R4(yaw, 1.2 * math.sin(t * 2.1 + 6 * f)) @ Z4(.96 + .08 * f)
            o.matrix_world = self.M[i] = M_
            if oh > .02 and "plamen" in me and p != 4:
                P.append((*(M_ @ V(me["plamen"])), oh))
        self.ohne = P
        return P


LIDI = Lidi() if DAV_M else None
KROK = (0, 1, 2, 1)


def pochod(t, n=36, v=.95, y0=8.7, y1=-4.2, dudaci=True, odkud=0., oh=None):
    """Průvod ulicí dolů k −y: pět proudů, vpředu dudáci; oh(x, y) = velikost plamene."""
    S_, d = [], y0 - y1
    for i in range(n):
        f, sl = (i * .618) % 1, i % 5
        x = (-2.05, -1.02, .02, 1.05, 2.08)[sl] + .24 * (f - .5)
        s = ((i // 5) * d / math.ceil(n / 5) + .34 * (sl % 2) + .30 * f + v * t + odkud) % d
        y = y0 - s
        x *= min(1., .46 + .62 * max(0., Y_BR - y) / 3.)
        j = DUDAK if dudaci and i // 5 == 0 and sl in (1, 3) else 1 + (i * 7 + 2 * (i // 5)) % (N_LIDI - 1)
        p = KROK[int(t * 5.2 + 4 * f) % 4]
        S_.append((j, x, y, 0, p, .035 * abs(math.sin(t * 8.2 + 6 * f)), 1. if oh is None else oh(x, y)))
    return S_


divaci = lambda t, mista, na, poza=0, oh=0., hop=0.: [(1 + (i * 5) % (N_LIDI - 1), x, y, math.degrees(math.atan2(na[0] - x, y - na[1])) + 8 * math.sin(i * 2.4), poza(i) if callable(poza) else poza, hop * .09 * abs(math.sin(t * 9 + i * 1.7)), oh) for i, (x, y) in enumerate(mista)]
CHODNIK = [(-3.2, -3.6), (3.25, -3.0), (-3.3, -2.5), (3.3, -1.0), (-3.2, -.6), (3.3, .4), (-3.3, .9), (3.2, 2.2), (-3.2, 2.8), (3.3, 3.6), (-3.3, 4.6), (3.2, 5.9), (-3.2, 6.3), (3.2, 7.0), (-2.6, 6.9)]


def dvere_na(u):
    """0 zavřeno … 1 dokořán (dovnitř)."""
    DVERE.matrix_world = T(XD - SD / 2 + .015, YD + .06, .06) @ R4(104 * u)


def sk(t, bez=(), kde=(0, -6, 1.5), otevreno=0., uvnitr=False, noc=1., lide=(), plameny=(), stopy=(), ohen=0., zbl=None, vir=0., nahoru=0., reka=0):
    """Zapne Skotsko v čase t: otevreno = dveře chaloupky, noc = jas pouličních světel, ohen = záře průvodu, reka = kolik kusů ohnivé cesty k hradu už hoří."""
    for o in JINE_SV:
        o.data.energy = 0
    scena("mesto", (*bez, *(() if uvnitr or otevreno > .01 else ("pokoj",)), *(("chalupa_okna",) if uvnitr else ())))
    SNIH_M.set(t, kde, vir, nahoru)
    P = LIDI.set(t, list(lide)) if LIDI else []
    PLAM.set(t, [*P, *plameny, *BRANA_OHNE]), STOPY.set(t, list(stopy))
    MORE.set(t, zbl)
    for (o, v), (x, y, yaw, _) in zip(LODKY, LOD_KDE):
        z = Z_MORE + float(MORE.vyska(np.array(x), np.array(y), t, zbl))
        o.matrix_world = T(x, y, z + .12) @ R4(yaw, 4 * math.sin(t * 1.3 + x), 3 * math.sin(t * 1.7 + y)) @ Z4(v)
    KUZEL.matrix_world = T(12.6, -4.4, 3.56) @ R4(t * 75)
    dvere_na(otevreno)
    for i, o in enumerate(REKA):
        o.hide_render = i >= reka
    for s, e in ZTL:
        s.default_value = e * (.06 + .94 * noc)
    ROZPTYL.default_value = .78 * (.60 + .40 * noc)
    for jm, k_ in (("Sk_ulice", noc), ("Sk_pristav", .25 + .75 * noc), ("Sk_dvere", noc), ("Sk_hrad", .15 + .85 * noc), ("Sk_hrad2", .4 + .6 * noc)):
        O[jm].data.energy = SV_MESTA[O[jm]] * k_
    OHNIVA.data.energy = SV_MESTA[OHNIVA] * ohen * (1 + .10 * math.sin(t * 19) + .07 * math.sin(t * 31))
    for o in SV_POKOJ:
        o.data.energy = SV_MESTA[o] * ((1 if o.name == "Sk_pokoj" else 1 + .16 * math.sin(t * 17) + .10 * math.sin(t * 27)) if uvnitr or otevreno > .01 else 0)


JINE_SV = []                                                    # světla předsíně, ve Skotsku zhasnutá
KRB_OHEN = lambda s=1.: [(KRB[0] - .16, KRB[1] - .33, .20, 1.25 * s), (KRB[0] + .02, KRB[1] - .34, .22, 1.65 * s), (KRB[0] + .19, KRB[1] - .31, .20, 1.15 * s)]

if __name__ == "__main__" and "--" in sys.argv:
    vyst_, co_ = sys.argv[sys.argv.index("--") + 1:][:2]
    t_ = 5.
    KAM_ = dict(ulice=((0, -8.6, 1.5), (0, 2, 3.3), 62), hrad=((0, -5.6, 2.3), (0, 9, 4.6), 58), pristav=((-.6, -11.6, 1.6), (6.6, -5.6, 1.5), 64), more=((3.2, -13.6, 2.2), (9.6, -5.8, .8), 60), chalupa=((-8.7, -12.6, 1.5), (-9.9, -5.6, 1.9), 60),
                pokoj=((-9.3, -5.7, 1.45), (-10.0, -2.4, 1.20), 66), ven=((XD, -2.62, 1.30), (XD, -7, 1.10), 56), shora=((3., -14., 9.), (-1.0, 1.0, 1.5), 62), pruvod=((0, -6.4, 1.9), (0, 3, 2.6), 62))
    P_ = KAM_[co_]
    if co_ in ("pruvod", "hrad"):
        sk(t_, (), P_[0], noc=.25, lide=pochod(t_), ohen=1., reka=99)
    elif co_ in ("pokoj", "ven"):
        sk(t_, (), P_[0], otevreno=1. if co_ == "ven" else 0., uvnitr=True, plameny=KRB_OHEN())
    else:
        sk(t_, (), P_[0], lide=divaci(t_, CHODNIK, (0, -3)))
    if co_ in ("ulice", "chalupa", "pristav"):
        x_, y_ = {"ulice": (0, -3.4), "chalupa": (-9.7, -8.6), "pristav": (3.0, -8.4)}[co_]
        vlasy(M, lambda t: {**stuj(M, x_ - 1.0, y_, 0), **tvar(t, None, .9)}, t_)
        hraj(J, {**stuj(J, x_ + .1, y_, 0), **tvar(t_, None, .9)}), hraj(K, {**stuj(K, x_ + .95, y_ - .3, 0), **tvar(t_, None, .9)})
    kamera(*P_), svetla(1.8, 1.5)
    r.resolution_percentage, sc.cycles.samples = 50, 8
    r.filepath = vyst_
    bpy.ops.render.render(write_still=True)
