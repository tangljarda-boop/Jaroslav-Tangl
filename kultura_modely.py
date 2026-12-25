"""
Modely pro „Vánoce napůl“: kohout, velbloudi, Tři králové, výtah, česká a španělská půlka stolu, kostel u moře, andělíček do bubliny, dárky, zvoneček, kalendář.
Tvary podle prohlédnutých předloh (Objaverse, fotky), všechno je postavené znovu z plošek. Pohyblivé díly mají vlastní objekty a každý snímek dostanou matici.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_svet import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402

I4 = Matrix.Identity(4)


def kolem(p, R):
    """Otočení R (3×3) kolem bodu p."""
    return T(*p) @ R.to_4x4() @ T(*(-V(p)))


def dilek(jm, stav, tl=.004, bevel=0):
    """Postaví rekvizitu funkcí stav(Obj), přidá obrys a schová ji do záběru, který ji ukáže."""
    g = Obj(jm)
    stav(g)
    return novy(obrys(g.done(bevel), tl) if tl else g.done(bevel))


# ============================================================================ kohout: výška .78 m, nohy v počátku, kouká k −Y
KH = {n: mat("k_" + n, c, d) for n, c, d in (("krk", "#F6A62B", .75), ("krk2", "#E2701E", .75), ("prsa", "#B3341F", .8), ("bok", "#7C2418", .8), ("ocas", "#0F6F73", .4), ("ocas2", "#1B9A93", .4), ("ocas3", "#123C5E", .45), ("hreben", "#E3202E", .55), ("zobak", "#FFC83A", .45), ("noha", "#F0B23C", .55), ("jazyk", "#D9546A", .6))}
OKO_B, OKO_C, OKO_L = mat("k_oko", "#FFFDF4", .6), mat("k_zornice", "#14100E", .6), mat("k_odlesk", "#FFFFFF", em=1.)
HP = V((0, -.055, .40))                                        # kořen krku


def pero(g, P_, s_, m, bok):
    """Zahnuté pero: střednice P_, šířky s_, bok = směr šířky."""
    for (a, w1), (b, w2) in zip(zip(P_, s_), zip(P_[1:], s_[1:])):
        for sg in (-1, 1):
            q = [a, b, b + bok * sg * w2, a + bok * sg * w1]
            g.poly(q if sg < 0 else q[::-1], m)


def _kohout_telo(g):
    n0 = len(g.bm.faces)
    g.ball((0, .035, .33), (.135, .205, .145), KH["prsa"], 2)
    g.bm.faces.ensure_lookup_table()
    for m in (KH["krk2"], KH["bok"], KH["ocas3"]):
        g.mats.append(m)
    for f in g.bm.faces[n0:]:
        c = f.calc_center_median()
        f.material_index = g.mats.index(KH["krk2"] if c.z > .40 else KH["ocas3"] if c.z < .26 and c.y > -.02 else KH["bok"] if c.y > .06 else KH["prsa"])
    for sg in (-1, 1):                                         # stehna, běháky, prsty
        g.cyl((sg * .066, .03, .27), (sg * .070, .035, .135), .058, .024, KH["ocas3"], 8).cyl((sg * .070, .035, .15), (sg * .072, .025, .012), .013, .012, KH["noha"], 6)
        for a in (-32, 0, 32, 180):
            d = Rz(a) @ V((0, -1, 0))
            g.cyl(V((sg * .072, .025, .012)), V((sg * .072, .025, .008)) + d * (.085 if a != 180 else .05), .012, .006, KH["noha"], 5)
        g.cyl((sg * .070, .035, .055), (sg * .070, .075, .06), .008, .001, KH["zobak"], 5)
    rr = random.Random(4)
    for i in range(13):                                        # ocas: vějíř srpovitých per
        u = i / 12
        sm = V((math.sin(rad(-42 + 84 * u)) * .75, .62, 0)).normalized()
        L_, v = rr.uniform(.36, .46), rr.uniform(.40, .52) * (1 - .35 * abs(u - .5))
        ps = [V((0, .185, .40)) + sm * (L_ * (q ** 1.15)) + V((0, 0, v * math.sin(min(1, q * 1.12) * math.pi * .74) ** .9 * 1.05)) for q in (0, .16, .34, .54, .74, .90, 1.)]
        pero(g, ps, [w * .052 for w in (.4, .85, 1., 1., .85, .6, .08)], (KH["ocas"], KH["ocas2"], KH["ocas3"])[i % 3], V((math.cos(rad(-42 + 84 * u)), .0, .25)).normalized())


def _kohout_hlava(g):
    for v, (r1, z1, y1, r0, z0, y0, m1, m2) in enumerate(((.060, .64, -.150, .150, .375, -.045, KH["krk2"], KH["prsa"]), (.058, .66, -.156, .132, .435, -.075, KH["krk"], KH["krk2"]), (.054, .68, -.160, .104, .520, -.110, KH["krk"], KH["krk"]))):
        n = 12                                                 # hříva ze tří pater špičatých per
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            am = (a0 + a1) / 2
            t0, t1 = V((r1 * math.sin(a0), y1 - r1 * math.cos(a0), z1)), V((r1 * math.sin(a1), y1 - r1 * math.cos(a1), z1))
            b0, b1 = V((r0 * .93 * math.sin(a0), y0 - r0 * .93 * math.cos(a0), z0 + .05)), V((r0 * .93 * math.sin(a1), y0 - r0 * .93 * math.cos(a1), z0 + .05))
            g.poly([t0, b0, V((r0 * 1.05 * math.sin(am), y0 - r0 * 1.05 * math.cos(am), z0)), b1, t1], m1 if i % 2 else m2)
    g.ball((0, -.175, .690), (.064, .070, .066), KH["krk"], 2).ball((0, -.200, .690), (.058, .058, .050), KH["hreben"], 2)
    for i, (y, h) in enumerate(((-.232, .050), (-.200, .078), (-.165, .092), (-.128, .078), (-.098, .050))):      # hřeben
        g.cyl((0, y, .735), (0, y + .012, .745 + h), .023, .007, KH["hreben"], 6)
    g.box((0, -.165, .750), (.026, .150, .032), KH["hreben"])
    for sg in (-1, 1):                                         # laloky a ušní terčíky
        g.ball((sg * .022, -.222, .612), (.018, .014, .042), KH["hreben"], 1).ball((sg * .060, -.158, .672), (.010, .016, .022), OKO_B, 1)
    g.cyl((0, -.228, .690), (0, -.318, .668), .030, .003, KH["zobak"], 7)


def _kridlo(sg):
    def stav(g):
        P_ = [V((0, 0, 0)), V((0, .045, .012)), V((0, .11, .006)), V((0, .17, -.018)), V((0, .22, -.05))]
        for v, (m, o_, k_) in enumerate(((KH["ocas3"], 0, 1.), (KH["ocas2"], .010, .80), (KH["krk2"], .020, .56))):
            ps = [p * k_ + V((sg * o_, 0, .012 * v)) for p in P_]
            s_ = [w * .075 * (1 - .10 * v) for w in (.55, 1., 1.05, .8, .12)]
            pero(g, ps, s_, m, V((0, .28, 1)).normalized())
            pero(g, [p + V((sg * .010, 0, 0)) for p in ps], s_, m, V((0, .28, 1)).normalized())
    return stav


class Kohout:
    def __init__(self, i=0):
        self.telo, self.hlava = dilek(f"R_kohout_telo{i}", _kohout_telo), dilek(f"R_kohout_hlava{i}", _kohout_hlava)
        self.zobak = dilek(f"R_kohout_zobak{i}", lambda g: g.cyl((0, 0, 0), (0, -.075, -.004), .024, .003, KH["zobak"], 7).ball((0, -.018, .004), (.014, .024, .006), KH["jazyk"], 1), .003)
        self.kr = {sg: dilek(f"R_kohout_kridlo{i}{sg}", _kridlo(sg), .003) for sg in (-1, 1)}
        self.oci = {sg: dilek(f"R_kohout_oko{i}{sg}", lambda g: g.ball((0, 0, 0), (.028,) * 3, OKO_B, 2), .003) for sg in (-1, 1)}
        self.zor = {sg: novy(Obj(f"R_kohout_zor{i}{sg}").ball((0, -.0205, 0), (.0135, .0105, .0145), OKO_C, 2).ball((sg * -.004, -.0300, .006), (.0036, .002, .0036), OKO_L, 1).done()) for sg in (-1, 1)}
        vic = Obj("tmp")
        vic.ball((0, 0, 0), (.0315,) * 3, KH["hreben"], 2)
        bmesh.ops.bisect_plane(vic.bm, geom=[*vic.bm.verts, *vic.bm.edges, *vic.bm.faces], plane_co=(0, 0, .002), plane_no=(0, 0, 1), clear_inner=True)
        v0 = vic.done()
        self.vic = {}
        for sg in (-1, 1):
            o = v0.copy()
            o.name = f"R_kohout_vicko{i}{sg}"
            sc.collection.objects.link(o)
            self.vic[sg] = novy(o)
        bpy.data.objects.remove(v0)
        self.dily = [self.telo, self.hlava, self.zobak, *self.kr.values(), *self.oci.values(), *self.zor.values(), *self.vic.values()]

    def poza(self, X, hlava=(0, 0, 0), krk=0., zobak=0., mavni=0., oci=(0, 0), vicko=.25, naklon=0., vyska=0.):
        """X = matice (nohy, směr −Y dopředu); hlava = (otočení, sklon, úklon); krk = natažení; zobak 0–1; mavni = zdvih křídel ve stupních; vicko 0–1."""
        X = X @ T(0, 0, vyska) @ kolem((0, .03, .02), Rx(naklon))
        self.telo.matrix_world = X
        H = X @ T(*HP) @ (Rz(hlava[0]) @ Rx(hlava[1]) @ Ry(hlava[2])).to_4x4() @ zv(1 - .10 * krk, 1 - .10 * krk, 1 + .24 * krk) @ T(*-HP)
        self.H = self.hlava.matrix_world = H
        self.zobak.matrix_world = H @ T(0, -.232, .668) @ Rx(38 * zobak + 3).to_4x4()
        for sg in (-1, 1):
            self.kr[sg].matrix_world = X @ T(sg * .128, -.055, .385) @ (Ry(-sg * mavni) @ Rx(14 + .25 * mavni)).to_4x4() @ zv(1.12)
            E = H @ T(sg * .043, -.212, .712) @ Rz(sg * 24).to_4x4()
            self.oci[sg].matrix_world = E
            self.zor[sg].matrix_world = E @ (Rz(oci[0] - sg * 12) @ Rx(oci[1])).to_4x4()
            self.vic[sg].matrix_world = E @ Rx(-62 + 96 * vicko).to_4x4()
        return self.dily


# ============================================================================ velbloud: hřbet 1,5 m, kouká k −Y, nohy na zemi v počátku
VB = {n: mat("v_" + n, c, d) for n, c, d in (("srst", "#D9A05B", .9), ("svetla", "#EBC58C", .9), ("tmava", "#8E5B33", .9), ("nos", "#6B4230", .7), ("zub", "#F7EBD0", .5), ("kopyto", "#4A3428", .8), ("ohlavka", "#C8202E", .6))}
povrch(VB["srst"], 9, barva=.10, relief=.25)


def _vel_telo(g):
    lump(g, (0, .02, 1.16), (.31, .60, .33), VB["srst"], 3, 2, .05)
    lump(g, (0, .08, 1.50), (.21, .27, .27), VB["srst"], 5, 2, .06)
    g.ball((0, -.46, 1.12), (.22, .24, .27), VB["srst"], 2).ball((0, -.60, 1.02), (.13, .10, .17), VB["tmava"], 1)
    g.ball((0, .12, 1.74), (.13, .17, .075), VB["tmava"], 1)
    g.cyl((0, .58, 1.26), (0, .70, .86), .028, .018, VB["srst"], 6).ball((0, .705, .80), (.040, .040, .085), VB["tmava"], 1)


def _vel_stehno(g):
    g.cyl((0, 0, .06), (0, 0, -.52), .115, .060, VB["srst"], 8).ball((0, 0, -.52), (.066, .070, .075), VB["tmava"], 1)


def _vel_holen(g):
    g.cyl((0, 0, 0), (0, 0, -.44), .055, .042, VB["svetla"], 8).ball((0, -.035, -.475), (.082, .115, .052), VB["kopyto"], 1)


def _vel_hlava(g):
    g.ball((0, 0, 0), (.105, .150, .110), VB["srst"], 2).ball((0, -.20, -.030), (.078, .150, .068), VB["svetla"], 2).ball((0, -.305, -.032), (.070, .060, .058), VB["svetla"], 2)
    g.ball((0, .02, .105), (.075, .085, .050), VB["tmava"], 1)
    for i in range(5):                                         # ofina
        g.cyl((-.04 + .02 * i, -.02, .115), (-.055 + .0275 * i, -.075, .165 + .012 * (i % 2)), .020, .003, VB["tmava"], 5)
    for sg in (-1, 1):
        g.cyl((sg * .085, .045, .065), (sg * .160, .060, .150), .036, .008, VB["srst"], 6).cyl((sg * .092, .036, .072), (sg * .150, .046, .138), .020, .004, VB["nos"], 5)
        g.ball((sg * .030, -.352, -.008), (.014, .010, .009), VB["nos"], 1)
        g.box((sg * .016, -.330, -.096), (.026, .012, .042), VB["zub"], rx=8)
    g.cyl((0, -.185, -.026), (0, -.215, -.030), .084, .083, VB["ohlavka"], 12)      # ohlávka se třapci
    for sg in (-1, 1):
        g.box((sg * .097, -.085, -.020), (.010, .230, .020), VB["ohlavka"], rz=sg * -7)
        g.ball((sg * .100, -.190, -.050), (.022, .022, .026), ZLUT, 1).ball((sg * .100, -.190, -.092), (.018, .018, .032), VB["ohlavka"], 1)


def _pokryvka(b1, b2, b3):
    def stav(g):
        n, rady = 10, [(-.34, 0), (-.28, 1), (-.20, 2), (-.10, 0), (.02, 1), (.16, 2), (.28, 1), (.35, 0)]
        F = lambda a, y: V((.345 * math.sin(a), y, 1.15 + (.365 + .34 * math.exp(-((y - .08) / .20) ** 2) * max(0, math.cos(a)) ** 1.6) * math.cos(a)))
        ms = (b1, b2, b3)
        A_ = np.linspace(-1.75, 1.75, 2 * n + 1)
        for (y0, c), (y1, _) in zip(rady, rady[1:]):
            for a0, a1 in zip(A_, A_[1:]):
                g.poly([F(a0, y0), F(a0, y1), F(a1, y1), F(a1, y0)][::-1], ms[c])
        for sg in (-1, 1):                                     # střapce
            for i in range(9):
                y = -.32 + .083 * i
                p = F(sg * 1.75, y)
                g.cyl(p, p - V((0, 0, .055)), .012, .020, ms[(i + 1) % 3], 5).ball(p, (.018,) * 3, ZLUT, 1)
    return stav


class Velbloud:
    NN, NS = 11, 9                                             # prstence krku a jejich strany

    def __init__(self, i, b1, b2, b3):
        self.telo = dilek(f"R_velbloud{i}", _vel_telo, .007)
        self.deka = dilek(f"R_velbloud_deka{i}", _pokryvka(b1, b2, b3), .005)
        self.st = [dilek(f"R_velbloud_st{i}{j}", _vel_stehno, .006) for j in range(4)]
        self.ho = [dilek(f"R_velbloud_ho{i}{j}", _vel_holen, .006) for j in range(4)]
        self.hlava = dilek(f"R_velbloud_hl{i}", _vel_hlava, .006)
        self.celist = dilek(f"R_velbloud_ce{i}", lambda g: g.ball((0, -.14, -.008), (.058, .150, .030), VB["svetla"], 2).box((0, -.255, .024), (.052, .012, .026), VB["zub"]), .005)
        self.oci = [dilek(f"R_velbloud_oko{i}{sg}", lambda g: g.ball((0, 0, 0), (.036,) * 3, OKO_B, 2), .003) for sg in (-1, 1)]
        self.zor = [novy(Obj(f"R_velbloud_zor{i}{sg}").ball((0, -.026, -.002), (.0185, .0135, .0195), OKO_C, 2).ball((-.006, -.0385, .008), (.005, .003, .005), OKO_L, 1).done()) for sg in (-1, 1)]
        self.vic = []
        for sg in (-1, 1):                                     # těžká víčka s řasami
            g = Obj(f"R_velbloud_vicko{i}{sg}").ball((0, 0, 0), (.0405,) * 3, VB["srst"], 2)
            bmesh.ops.bisect_plane(g.bm, geom=[*g.bm.verts, *g.bm.edges, *g.bm.faces], plane_co=(0, 0, .001), plane_no=(0, 0, 1), clear_inner=True)
            for a in range(-3, 4):
                d = Rz(a * 20) @ V((0, -1, 0))
                g.cyl(d * .038, d * .064 + V((0, 0, .006)), .0048, .001, OKO_C, 4)
            self.vic.append(novy(g.done()))
        me = bpy.data.meshes.new(f"R_velbloud_krk{i}")
        NN, NS = self.NN, self.NS
        me.from_pydata([(0, 0, 0)] * (NN * NS), [], [(a * NS + b, a * NS + (b + 1) % NS, (a + 1) * NS + (b + 1) % NS, (a + 1) * NS + b) for a in range(NN - 1) for b in range(NS)])
        me.materials.append(VB["srst"])
        self.krk = bpy.data.objects.new(f"R_velbloud_krk{i}", me)
        sc.collection.objects.link(self.krk)
        novy(obrys(self.krk, .007))
        self.dily = [self.telo, self.deka, *self.st, *self.ho, self.hlava, self.celist, *self.oci, *self.zor, *self.vic, self.krk]

    def poza(self, X, hlava=(0, -1.02, 1.72), smer=(0, 8, 0), celist=(0, 0), vicko=.45, oci=(0, 0), krok=None, houp=0., deka=True):
        """X = matice těla; hlava = temeno krku v prostoru těla; smer = (otočení, sklon, úklon) hlavy; celist = (otevření, do strany); krok = fáze chůze nebo None."""
        X = X @ T(0, 0, .02 * houp)
        self.telo.matrix_world = self.deka.matrix_world = X
        for j, (sx_, y) in enumerate(((-.165, -.40), (.165, -.40), (-.165, .42), (.165, .42))):
            a = b_ = 0.
            if krok is not None:
                f = krok + (.0 if j in (0, 2) else math.pi) + (.0 if j < 2 else .5)      # mimochod: velbloud zvedá obě nohy na jedné straně
                a, b_ = 17 * math.sin(f), 34 * max(0, math.cos(f)) ** 1.5
            P_ = X @ T(sx_, y, 1.03) @ Rx(a - .35 * b_).to_4x4()
            self.st[j].matrix_world, self.ho[j].matrix_world = P_, P_ @ T(0, 0, -.52) @ Rx(b_).to_4x4()
        h = V(hlava)
        H = X @ T(*h) @ (Rz(smer[0]) @ Rx(smer[1]) @ Ry(smer[2])).to_4x4() @ T(0, -.06, .03)
        self.H = self.hlava.matrix_world = H
        self.celist.matrix_world = H @ T(celist[1], -.06, -.070) @ (Rx(5 + 24 * celist[0]) @ Rz(celist[1] * 90)).to_4x4()
        for sg, o, z_, v in zip((-1, 1), self.oci, self.zor, self.vic):
            E = H @ T(sg * .078, -.095, .052) @ Rz(sg * 38).to_4x4()
            o.matrix_world, z_.matrix_world, v.matrix_world = E, E @ (Rz(oci[0] - sg * 16) @ Rx(oci[1])).to_4x4(), E @ (Ry(sg * 8) @ Rx(-50 + 86 * vicko)).to_4x4()
        Hr = (Rz(smer[0]) @ Rx(smer[1] * .7))
        p0, p3 = V((0, -.50, 1.16)), h + Hr @ V((0, .015, -.02))
        p1, p2 = p0 + V((0, -.40, -.10 - .10 * max(0, 1.2 - h.z))), p3 + Hr @ V((0, .10, -.46 if h.z > 1.1 else -.05)) + V((0, 0, 0 if h.z > 1.1 else .25))
        u = np.linspace(0, 1, self.NN)[:, None]
        C = (1 - u) ** 3 * np.array(p0) + 3 * (1 - u) ** 2 * u * np.array(p1) + 3 * (1 - u) * u ** 2 * np.array(p2) + u ** 3 * np.array(p3)
        t_ = np.gradient(C, axis=0)
        t_ /= np.linalg.norm(t_, axis=1)[:, None]
        x_ = np.tile((1., 0., 0.), (self.NN, 1))
        x_ -= t_ * (x_ * t_).sum(1)[:, None]
        x_ /= np.linalg.norm(x_, axis=1)[:, None]
        y_ = np.cross(t_, x_)
        r_ = np.interp(u[:, 0], (0, .25, .6, 1), (.190, .140, .100, .086))
        w_ = 2 * np.pi * np.arange(self.NS) / self.NS
        S = C[:, None] + r_[:, None, None] * (np.cos(w_)[None, :, None] * x_[:, None] * .9 + np.sin(w_)[None, :, None] * y_[:, None] * 1.1)
        self.krk.data.vertices.foreach_set("co", S.ravel())
        self.krk.data.update()
        self.krk.matrix_world = X
        return self.dily if deka else [o for o in self.dily if o is not self.deka]


def zvyka(t, f=1.6):
    """Přežvykování do kolečka pro Velbloud.celist."""
    return .35 + .35 * math.sin(t * f * 6.28), .022 * math.cos(t * f * 6.28)


# ============================================================================ Tři králové: Jarpos převlečený do rouch
ZLAT, HERM, SKV = mat("t_zlato", "#F4B942", .25, metal=.75), mat("t_hermelin", "#FFFDF6", .85), mat("t_skvrna", "#2B2320", .8)
KRALOVE = []


def koruna(jm, h, n, kam_, r_=.128, tvar_="spice"):
    """Koruna na hlavu (souřadnice klidové kostry, osa hlavy kam_)."""
    def stav(g):
        c = V(kam_)
        S = 2 * n
        P_ = [(c + V((r_ * (1 + .08 * q) * math.sin(math.pi * i / n), r_ * 1.16 * (1 + .08 * q) * math.cos(math.pi * i / n), zz))) for q, zz in ((0, 0), (1, h * .45)) for i in range(S)]
        for i in range(S):
            j = (i + 1) % S
            for o_ in (0, -.010):                              # zvenku i zevnitř
                q = [P_[i], P_[j], P_[S + j], P_[S + i]]
                q = [c + V(((p - c).x * (1 + o_ * 8), (p - c).y * (1 + o_ * 8), (p - c).z)) for p in q]
                g.poly(q[::-1] if o_ == 0 else q, ZLAT)
        for i in range(n):
            a, b, d = P_[S + 2 * i], P_[S + (2 * i + 1) % S], P_[S + (2 * i - 1) % S]
            v = c + (a - c) * 1.03 + V((0, 0, h * .75))
            g.poly([d, a, v], ZLAT).poly([a, b, v], ZLAT).poly([d, v, a], ZLAT).poly([a, v, b], ZLAT)
            g.ball(v, (.014,) * 3, (CERV, MOD, ZLUT)[i % 3] if tvar_ == "spice" else HERM, 1)
            m_ = (P_[2 * i] + a) / 2
            g.ball(c + (m_ - c) * 1.02, (.013, .013, .016), (CERV, AZU, LIST[1])[i % 3], 1)
        g.ball(c + V((0, 0, h * .30)), (r_ * .92, r_ * 1.06, h * (.30 if tvar_ == "spice" else .75)), CERV if tvar_ == "spice" else MOD, 1)
    return dilek(jm, stav, .004)


class Kral:
    """Král: tělo Jarpose bez nohou, roucho na kostech, koruna, plášť s hermelínem, dar v rukou."""
    def __init__(self, i, barvy, roucho, plast, lem):
        self.q = q = Muz("Jarpos", kopie=f"kral{i}")
        q.body.data = q.body.data.copy()
        vlastni(q, barvy)
        ix = {n: j for j, n in enumerate(m.name.split("_")[-1] if m else "" for m in q.body.data.materials)}
        b_ = bmesh.new()
        b_.from_mesh(q.body.data)
        naz = [m.name if m else "" for m in q.body.data.materials]
        bmesh.ops.delete(b_, geom=[f for f in b_.faces if "kalhoty" in naz[f.material_index] or ("bila" in naz[f.material_index] and f.calc_center_median().z < .5) or ("cerna" in naz[f.material_index] and f.calc_center_median().z > 1.75)], context="FACES")
        b_.to_mesh(q.body.data)
        b_.free()
        MIRY[q] = MIRY[J]
        novy(q.body, q.face)
        m1, m2, m3 = (mat(f"t_roucho{i}", roucho, .75), mat(f"t_plast{i}", plast, .7), mat(f"t_lem{i}", lem, .35, metal=.5))
        povrch(m2, 30, barva=.08, relief=.25)
        hr, pa = q.hd["chest"], q.hd["hips"]

        def trup(g):
            rot(g, [(.205, -.34), (.215, -.10), (.235, .08), (.19, .20), (.10, .27)], [m1, m1, m1, m1], 12, (0, .01, hr.z + .02))
            bmesh.ops.scale(g.bm, vec=(1, .74, 1), verts=g.bm.verts)
            n = 14                                             # hermelínový límec
            for j in range(n):
                a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
                P_ = lambda r_, z_, a: V((r_ * math.sin(a), .012 - r_ * .80 * math.cos(a), hr.z + z_))
                g.poly([P_(.105, .285, a0), P_(.262, .125, a0), P_(.262, .125, a1), P_(.105, .285, a1)], HERM)
                if j % 2:
                    g.ball(P_(.20, .205, a0), (.010, .010, .018), SKV, 1)
            g.ball((0, -.205, hr.z + .13), (.030, .016, .030), ZLAT, 1)
        self.trup = dilek(f"R_kral_trup{i}", trup, .005)

        def zvon(g):                                           # sukně pláště: přikryje nohy i velbloudí hrb
            rot(g, [(.21, .10), (.25, -.08), (.33, -.34), (.41, -.60), (.425, -.63)], [m2, m2, m2, m3], 14, (0, 0, pa.z))
            bmesh.ops.scale(g.bm, vec=(1, .92, 1), verts=g.bm.verts)
            rot(g, [(.213, .06), (.222, .02)], [m3], 14, (0, 0, pa.z))
        self.zvon = dilek(f"R_kral_zvon{i}", zvon, .005)

        def suknice(g):                                        # stojící: roucho až na zem a špičky bot
            rot(g, [(.20, .10), (.22, -.10), (.27, -.50), (.31, -.86), (.32, -.90)], [m1, m1, m1, m3], 14, (0, 0, pa.z))
            for sg in (-1, 1):
                g.ball((sg * .09, -.29, pa.z - .90), (.05, .10, .035), VB["nos"], 1)
        self.suk = dilek(f"R_kral_suknice{i}", suknice, .005)
        self.ruk = {}
        for s in (".L", ".R"):
            a, b, c = q.hd["upper_arm" + s], q.hd["forearm" + s], q.hd["hand" + s]
            self.ruk["upper_arm" + s] = dilek(f"R_kral_rukA{i}{s}", lambda g: g.cyl(a - (b - a) * .12, b + (b - a) * .10, .082, .072, m1, 9), .004)
            self.ruk["forearm" + s] = dilek(f"R_kral_rukB{i}{s}", lambda g: g.cyl(b - (c - b) * .10, b + (c - b) * .80, .066, .098, m1, 9).cyl(b + (c - b) * .78, b + (c - b) * .86, .100, .102, m3, 9), .004)
        g = Obj(f"R_kral_plast{i}")                            # plášť na zádech
        n = 7
        for j in range(n - 1):
            for u0, u1 in zip(np.linspace(0, 1, 6), np.linspace(0, 1, 6)[1:]):
                f = lambda j, u: V((-.21 - .10 * u + (.42 + .20 * u) * j / (n - 1), .15 + .16 * u + .05 * math.sin(math.pi * j / (n - 1)) + .02 * (j % 2), hr.z + .22 - .92 * u))
                g.poly([f(j, u0), f(j, u1), f(j + 1, u1), f(j + 1, u0)], m3 if u1 > .99 else m2).poly([f(j + 1, u0), f(j + 1, u1), f(j, u1), f(j, u0)], m2)
        self.plast = novy(obrys(g.done(), .004))
        self.kor = koruna(f"R_koruna{i}", (.15, .19, .12)[i], (6, 5, 8)[i], (0, .012, 1.845), tvar_=("spice", "spice", "kule")[i])
        self.dar = dilek(f"R_dar{i}", (lambda g: g.box((0, 0, .06), (.17, .12, .10), VIN).box((0, 0, .125), (.178, .128, .035), ZLAT).box((0, -.064, .10), (.03, .012, .04), ZLAT),
                                       lambda g: rot(g, [(0, 0), (.05, 0), (.03, .03), (.065, .08), (.07, .13), (.03, .19), (.012, .24), (0, .25)], [ZLAT] * 7, 10),
                                       lambda g: rot(g, [(0, 0), (.055, 0), (.07, .06), (.06, .12), (.035, .14), (.045, .17), (0, .19)], [AZB, AZU, AZB, AZU, ZLAT, ZLAT], 10))[i], .004)
        KRALOVE.append(self)

    def poza(self, sedi_=True, **kw):
        """Póza kostry + oblečení; vrací díly k ukázání."""
        q = self.q
        q.poza(**kw)
        for o, b in ((self.trup, "chest"), (self.plast, "chest"), (self.kor, "head"), (self.zvon if sedi_ else self.suk, "hips"), *((o, b) for b, o in self.ruk.items())):
            o.matrix_world = na_kosti(q, b)
        if not sedi_:                                          # suknice visí svisle
            h = q.pos["hips"]
            self.suk.matrix_world = T(h.x, h.y, h.z - q.hd["hips"].z) @ Rz(kw.get("yaw", 0)).to_4x4()
        return [q.body, q.face, self.trup, self.plast, self.kor, self.zvon if sedi_ else self.suk, *self.ruk.values(), self.dar]


# ============================================================================ výtah ve sloupu u pravé stěny (otevírá se k −X)
VX, VY = 3.55, -1.35
OCEL, OCEL2 = mat("w_ocel", "#B9C2CC", .3, metal=.75), mat("w_ocel_tm", "#59636E", .35, metal=.6)
VSV = mat("w_svetlo", "#FFE9C0", em=3.)
g = Obj("R_vytah")
g.box((VX + .72, VY - .98, 1.75), (1.46, .30, 3.5), ZEDE).box((VX + .72, VY + .98, 1.75), (1.46, .30, 3.5), ZEDE).box((VX + .06, VY, 3.02), (.14, 1.68, .96), ZEDE)      # šachta
g.box((VX - .02, VY - .80, 1.30), (.12, .09, 2.60), OCEL2).box((VX - .02, VY + .80, 1.30), (.12, .09, 2.60), OCEL2).box((VX - .02, VY, 2.57), (.12, 1.68, .10), OCEL2)
g.box((VX + 1.42, VY, 1.3), (.04, 1.66, 2.6), OCEL).box((VX + .72, VY - .81, 1.3), (1.40, .04, 2.6), OCEL).box((VX + .72, VY + .81, 1.3), (1.40, .04, 2.6), OCEL).box((VX + .72, VY, 2.56), (1.40, 1.62, .04), VSV).box((VX + .72, VY, .012), (1.44, 1.62, .024), OCEL2)
g.box((VX - .07, VY, 2.86), (.05, .74, .34), TMA).box((VX - .10, VY - 1.02, 1.18), (.03, .13, .24), OCEL)
for i, zz in enumerate((1.13, 1.23)):
    g.cyl((VX - .115, VY - 1.02, zz), (VX - .13, VY - 1.02, zz), .030, .028, VSV if i else AZB, 12)
VYTAH = novy(obrys(g.done(.004), .005))
DVERE = [novy(obrys(Obj(f"R_dvere{i}").box((0, 0, 1.26), (.05, .76, 2.50), OCEL).box((-.028, 0, 1.26), (.006, .60, 2.20), mat("w_dvere", "#CDD5DD", .22, metal=.7)).box((-.03, .30 * (1 if i else -1), 1.2), (.012, .02, .5), OCEL2).done(.006), .004)) for i in (0, 1)]
N_PATRO, S_PATRO = neon("R_patro", tahy("12"), .20, "#FF3B2E", .013)
N_PATRO.rotation_euler, N_PATRO.location = (0, 0, rad(-90)), (VX - .11, VY + .10, 2.76)
SIPKA, S_SIP = neon("R_sipka", [[(-.09, 0), (0, .12), (.09, 0)]], 1., "#FF3B2E", .012)
SIPKA.rotation_euler, SIPKA.location = (0, 0, rad(-90)), (VX - .11, VY - .22, 2.80)
novy(N_PATRO, SIPKA)


def vytah(u):
    """Výtah s dveřmi otevřenými na u (0–1)."""
    for i, o in enumerate(DVERE):
        sg = 1 if i else -1
        o.matrix_world = T(VX + .03, VY + sg * (.385 + .60 * u), 0) @ zv(1, 1 - .55 * u, 1)
    return [VYTAH, *DVERE, N_PATRO, SIPKA]


# ============================================================================ slavnostní stůl přes čáru
SY_, SZ_ = -.86, .74                                           # střed desky a výška
UBC, UBS = povrch(mat("s_ubrus_cz", "#F6F1E6", .85), 60, barva=.03, relief=.12), mat("s_ubrus_es", "#F7B32B", .85)
g = Obj("R_stul").box((0, SY_, SZ_ - .035), (2.70, .56, .045), DR)
for x in (-1.24, 1.24):
    for y in (SY_ - .20, SY_ + .20):
        g.cyl((x, y, 0), (x, y, SZ_ - .05), .032, .042, DR2, 8)
for sg, m, l1 in ((-1, UBC, CER), (1, UBS, CERV)):             # ubrus: česká bílá s červeným lemem, španělská žlutá s barevným
    c = sg * .68
    g.box((c, SY_, SZ_ - .004), (1.345, .60, .012), m)
    for i in range(12):                                        # zvlněný převis
        x0, x1 = sg * (.012 + 1.33 * i / 12), sg * (.012 + 1.33 * (i + 1) / 12)
        y0, y1 = SY_ - .30 - .016 * (i % 2), SY_ - .30 - .016 * ((i + 1) % 2)
        for z0, z1, m1 in ((SZ_ + .002, SZ_ - .20, m), (SZ_ - .20, SZ_ - .235, l1), (SZ_ - .235, SZ_ - .265, m if sg < 0 else MOD)):
            q = [(x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0)]
            g.poly(q if sg > 0 else q[::-1], m1)
    for i in range(6):
        if sg > 0:
            x = .13 + .22 * i
            g.poly([(x + .05 * math.sin(a), SY_ - .3175, SZ_ - .10 + .05 * math.cos(a)) for a in np.linspace(0, -2 * math.pi, 9)[:-1]], (CERV, MOD)[i % 2])
STUL = novy(obrys(g.done(), .004))
SMAZ, SALA, CITR, OLIV = povrch(mat("s_rizek", "#C98A3A", .7), 30, barva=.2, relief=.6), mat("s_salat", "#F3E2A6", .6), mat("s_citron", "#FFE14D", .4), mat("s_oliva", "#4E7A35", .4)
HRAS, MRKE, PORC = mat("s_hrasek", "#5FA83C", .5), mat("s_mrkev", "#F28A2E", .5), mat("s_porcelan", "#FBFAF4", .25)


def _talir(g, r_=.125, lem=None):
    rot(g, [(0, .004), (r_ * .62, .004), (r_, .020), (r_, .026), (r_ * .64, .011), (0, .011)], [PORC, PORC, lem or PORC, lem or PORC, PORC], 18)


def _kapr_salat(g):
    _talir(g, .125, AZU)
    lump(g, (.030, -.012, .026), (.058, .034, .016), SMAZ, 4, 2, .12)
    lump(g, (.045, .030, .026), (.048, .026, .015), SMAZ, 6, 2, .12)
    lump(g, (-.045, .010, .030), (.045, .050, .028), SALA, 7, 2, .10)
    rr = random.Random(1)
    for i in range(14):
        a = rr.uniform(0, 6.28)
        d = rr.uniform(.0, .036)
        g.ball((-.045 + d * math.cos(a), .010 + d * math.sin(a), .054 - d * .25), (.0065,) * 3, (HRAS, MRKE)[i % 2], 1)
    g.cyl((.075, -.055, .018), (.075, -.055, .026), .020, .020, CITR, 10)


TALC = [dilek(f"R_talir_cz{i}", _kapr_salat, .003) for i in range(3)]
PRIB = [dilek(f"R_pribor{i}", (lambda g: g.cyl((0, 0, 0), (0, 0, .10), .0055, .0045, CHR, 6).box((0, 0, .125), (.022, .003, .055), CHR).box((-.008, 0, .165), (.0035, .003, .035), CHR).box((0, 0, .165), (.0035, .003, .035), CHR).box((.008, 0, .165), (.0035, .003, .035), CHR)) if i % 2 == 0 else (lambda g: g.cyl((0, 0, 0), (0, 0, .10), .0055, .0045, CHR, 6).box((0, 0, .155), (.018, .003, .115), CHR)), .002) for i in range(4)]
SOL = dilek("R_sul", lambda g: rot(g, [(0, 0), (.026, 0), (.024, .055), (.018, .068), (.018, .085), (0, .092)], [PORC, PORC, PORC, CHR, CHR], 10).box((0, -.0255, .030), (.022, .002, .022), AZU), .003)
SVICKA = dilek("R_svicka", lambda g: (rot(g, [(0, 0), (.070, 0), (.075, .015), (.03, .02), (.025, .03)], [ZLA] * 4, 14), g.cyl((0, 0, .02), (0, 0, .20), .018, .017, VIN, 10), [g.ball((.055 * math.cos(a), .055 * math.sin(a), .028), (.022, .022, .014), LIST[2], 1) for a in np.arange(7) * .9], [g.ball((.055 * math.cos(a), .055 * math.sin(a), .042), (.009,) * 3, CER, 1) for a in np.arange(7) * .9 + .4]), .003)
PLAMEN = novy(Obj("R_plamen").cyl((0, 0, 0), (0, 0, .020), .004, .011, PLAM, 7).cyl((0, 0, .020), (0, 0, .062), .011, .001, PLAM, 7).done())
KREV, KREV2 = mat("s_kreveta", "#FF7A4A", .35), mat("s_kreveta2", "#FFB08A", .4)


def _kreveta(g, m=1.):
    """Kreveta v rovině XZ, hlava nahoře vpravo."""
    n = 9
    P_ = [V((.115 * math.cos(a), 0, .115 * math.sin(a))) for a in np.linspace(rad(28), rad(250), n)]
    r_ = [.030, .044, .046, .044, .040, .034, .027, .020, .012]
    for i in range(n - 1):
        g.cyl(P_[i] * m, P_[i + 1] * m, r_[i] * m, r_[i + 1] * m * 1.05, (KREV, KREV2)[i % 2], 9)
        if 0 < i < 7:
            for sg in (-1, 1):
                q = P_[i] * .74 + V((0, sg * .018, 0))
                g.cyl(q * m, (P_[i] * .34 + V((.01, sg * .026, -.01))) * m, .007 * m, .003 * m, KREV, 5)
    d = P_[-1]
    for a in (-28, 0, 28):                                     # ocasní vějířek
        e_ = Ry(a) @ V((-.2, 0, -.9)).normalized()
        g.ball((d + e_ * .040) * m, (.018 * m, .008 * m, .036 * m), KREV, 1)
    h = P_[0]
    g.cyl((h + V((-.004, 0, .010))) * m, (h + V((.030, 0, .085))) * m, .036 * m, .006 * m, KREV, 8)
    for sg in (-1, 1):
        g.ball((h + V((.022, sg * .030, .036))) * m, (.013 * m,) * 3, OKO_B, 1).ball((h + V((.029, sg * .038, .038))) * m, (.007 * m,) * 3, OKO_C, 1)
        a = [h + V((.018, sg * .014, .055)), h + V((.085, sg * .05, .13)), h + V((.17, sg * .085, .11)), h + V((.235, sg * .10, .03))]
        for p, q in zip(a, a[1:]):
            g.cyl(p * m, q * m, .0042 * m, .0030 * m, KREV, 5)


KREVETA = dilek("R_kreveta", _kreveta, .003)


def _paella(g):
    rot(g, [(0, 0), (.235, 0), (.265, .050), (.272, .054), (.262, .056), (.232, .022), (0, .022)], [OCEL2, OCEL2, OCEL2, OCEL, OCEL, OCEL], 20)
    for sg in (-1, 1):
        g.cyl((sg * .27, -.05, .045), (sg * .325, -.035, .060), .010, .010, CERV, 6).cyl((sg * .325, -.035, .060), (sg * .325, .035, .060), .010, .010, CERV, 6).cyl((sg * .27, .05, .045), (sg * .325, .035, .060), .010, .010, CERV, 6)
    lump(g, (0, 0, .034), (.232, .232, .020), povrch(mat("s_ryze", "#F2B431", .6), 60, barva=.2, relief=.6), 9, 3, .06)
    rr = random.Random(5)
    for i in range(26):
        a, d = rr.uniform(0, 6.28), .20 * math.sqrt(rr.random())
        g.ball((d * math.cos(a), d * math.sin(a), .054), (.008,) * 3, (HRAS, CERV, OLIV)[i % 3], 1)
    for i in range(6):                                         # slávky a citrony
        a = i * 1.047 + .3
        c = V((.165 * math.cos(a), .165 * math.sin(a), .060))
        if i % 2:
            g.cyl(c, c + V((0, 0, .012)), .030, .028, CITR, 9)
        else:
            g.ball(c, (.032, .018, .014), mat("s_slavka", "#23263A", .3), 1).ball(c + V((0, 0, .008)), (.018, .010, .010), MRKE, 1)


PAELLA = dilek("R_paella", _paella, .003)
KREVP = [novy(KREVETA.copy()) for _ in range(5)]      # krevety zapíchané v rýži
for o in KREVP:
    sc.collection.objects.link(o)
TALE = [dilek(f"R_talir_es{i}", lambda g: (_talir(g, .115, CERV), lump(g, (0, 0, .022), (.058, .052, .016), bpy.data.materials["s_ryze"], 3 + i, 2, .1), g.cyl((.03, -.03, .034), (.03, -.03, .044), .022, .020, CITR, 9)), .003) for i in range(2)]
DZBAN = dilek("R_dzban", lambda g: (rot(g, [(0, 0), (.055, 0), (.082, .055), (.078, .11), (.045, .165), (.055, .205), (.048, .205), (0, .16)], [AZB, AZU, AZB, AZU, AZB, AZB, MRKE], 14), g.cyl((-.075, 0, .075), (-.115, 0, .13), .010, .010, AZU, 6), g.cyl((-.115, 0, .13), (-.052, 0, .18), .010, .010, AZU, 6)), .003)
KYTKA = dilek("R_kytka", lambda g: (rot(g, [(0, 0), (.035, 0), (.05, .05), (.03, .10)], [AZU, AZB, AZU], 10), [(g.cyl((0, 0, .08), (.055 * math.cos(a), .055 * math.sin(a), .17), .004, .003, LIST[0], 4), g.ball((.062 * math.cos(a), .062 * math.sin(a), .185), (.026, .026, .022), (CERV, bpy.data.materials["e_kvet"])[i % 2], 1)) for i, a in enumerate(np.arange(6) * 1.05)]), .003)

# ============================================================================ kostel na pláži s kohoutem na věži
VAP, KDV = povrch(mat("c_vapno", "#FFF3E0", .9), 3, barva=.05, relief=.2), mat("c_dvere", "#1F5FC0", .6)
CSV = mat("c_okno", "#FFC45A", em=2.4)
g = Obj("R_kostel").box((0, 1.3, .95), (2.2, 2.6, 2.3), VAP).box((0, -.12, 2.35), (1.10, .5, 3.1), VAP).box((0, -.12, 3.96), (1.28, .66, .14), STRE)
for sg in (-1, 1):                                             # sedlová střecha z prejzů
    for i in range(7):
        g.box((sg * .60, .18 + .40 * i, 2.42), (1.42, .34, .10), STRE if i % 2 else mat("c_prejz", "#C96A3C", .85), ry=sg * 32)
for zz in (2.55, 3.35):                                        # zvonicová okna se zvony
    g.cyl((0, -.36, zz), (0, -.40, zz), .20, .20, mat("c_stin", "#3A2433"), 14).box((0, -.38, zz - .14), (.40, .04, .28), mat("c_stin", "#3A2433"))
    g.cyl((0, -.42, zz - .16), (0, -.42, zz + .02), .13, .055, ZLAT, 10).ball((0, -.42, zz - .18), (.03,) * 3, ZLAT, 1)
g.cyl((0, -.36, .62), (0, -.42, .62), .34, .34, CSV, 16).box((0, -.39, .20), (.68, .06, .84), CSV)      # rozsvícený vchod
for sg in (-1, 1):
    g.box((sg * .50, -.42, .22), (.34, .05, .90), KDV, rz=sg * -28)
    g.cyl((sg * .82, -.02, 1.35), (sg * .82, -.06, 1.35), .13, .13, CSV, 10).box((sg * .82, -.04, 1.22), (.26, .04, .26), CSV)
    for i in range(7):                                         # světýlka na průčelí
        g.ball((sg * (.62 + .08 * i), -.40 + .06 * i, 1.95 - .10 * math.sin(i * .9) - .03 * i), (.030,) * 3, SVET[i % 4], 1)
KOSTEL = novy(obrys(g.done(), .012))
KOSTEL.location, KOSTEL.rotation_euler = (3.30, 9.3, -.52), (0, 0, rad(-14))
KOST_Z = zare("R_kostel_zar", "#FFC062", .5, .8)
novy(KOST_Z[0])

# ============================================================================ andílek do bubliny, dárky, zvoneček, kalendář, lucerna
BILR, VLAS = mat("n_roucho", "#FDFBFF", .8, em=.10), mat("n_vlasy", "#F2C24B", .7)


def _andel(g):
    rot(g, [(.10, 0), (.085, .06), (.055, .14), (.035, .19), (0, .20)], [ZLAT, BILR, BILR, BILR], 10)
    g.ball((0, -.004, .245), (.056, .054, .056), mat("n_plet", "#F3BE95", .7), 2).ball((0, .014, .262), (.060, .054, .050), VLAS, 1)
    for sg in (-1, 1):
        g.ball((sg * .020, -.055, .248), (.0065, .004, .010), OKO_C, 1).ball((sg * .034, -.048, .230), (.010, .004, .006), KH["jazyk"], 1)
        pero(g, [V((sg * .03, .045, .16)), V((sg * .10, .055, .225)), V((sg * .175, .060, .215)), V((sg * .205, .060, .13))], [.02, .055, .060, .012], BILR, V((sg * .45, 0, .9)).normalized())
        g.cyl((sg * .045, -.01, .165), (sg * .020, -.085, .185), .017, .013, BILR, 6)
    g.cyl((0, -.070, .222), (0, -.175, .232), .006, .008, ZLAT, 7).cyl((0, -.175, .232), (0, -.215, .236), .010, .034, ZLAT, 9)      # trubka


ANDEL = dilek("R_andel", _andel, .003)
SVAT = novy(rot(Obj("R_svatozar"), [(.056, -.004), (.068, 0), (.056, .004), (.047, 0), (.056, -.004)], mat("n_svatozar", "#FFD24A", em=3.), 18).done())
BARD = [(CER, ZLA), (JED, CER), (MOD, ZLUT), (mat("d_fial", "#7A3E9D", .7), ZLA), (mat("d_ruz", "#E8568F", .7), BIL), (mat("d_tyrk", "#1FA39A", .7), ZLUT)]


def _darek(m1, m2, s_=(.20, .18, .16)):
    def stav(g):
        a, b, h = s_
        g.box((0, 0, h * .44), (a, b, h * .88), m1).box((0, 0, h * .92), (a * 1.08, b * 1.08, h * .20), m1).box((0, 0, h * .505), (a * .16, b * 1.095, h * 1.035), m2).box((0, 0, h * .505), (a * 1.095, b * .16, h * 1.035), m2)
        for sg in (-1, 1):
            g.ball((sg * a * .17, 0, h * 1.13), (a * .17, b * .08, h * .13), m2, 1)
        g.ball((0, 0, h * 1.08), (a * .06, b * .06, h * .07), m2, 1)
    return stav


DAREK = [dilek(f"R_darek{i}", _darek(*BARD[i], ((.20, .18, .16), (.15, .15, .22), (.24, .16, .12), (.17, .17, .17), (.22, .20, .13), (.14, .14, .19))[i]), .003) for i in range(6)]
OTAZ, S_OTAZ = neon("R_otaznik", [_arc(.0, .72, .24, .26, 170, -50, 12) + [(0, .42), (0, .26)], [(0, .05), (0, .06)]], .24, "#FF2F6E", .016, 2.4)
novy(OTAZ)
ZVON = dilek("R_zvonek", lambda g: (rot(g, [(0, 0), (.095, 0), (.10, .012), (.072, .045), (.060, .10), (.035, .135), (0, .145)], [ZLAT] * 6, 14), g.cyl((0, 0, .14), (0, 0, .21), .012, .012, DR, 7), g.ball((0, 0, .215), (.022, .022, .016), DR, 1), [g.ball((sg * .045, 0, .165), (.045, .016, .026), CER, 1) for sg in (-1, 1)]), .003)
SRDCE_Z = novy(Obj("R_zvon_srdce").cyl((0, 0, .09), (0, 0, -.004), .004, .004, TMA, 5).ball((0, 0, -.012), (.020,) * 3, ZLAT, 1).done())
KAL = dilek("R_kalendar", lambda g: g.box((0, .012, 0), (.52, .02, .62), DR2).box((0, 0, .235), (.48, .012, .12), CERV), .004, .003)
KAL_P = []                                                     # listy: 24. prosince visí nad 6. lednem
for i, (a_, b_) in enumerate((("6.", "LEDNA"), ("24.", "PROSINCE"))):
    p_ = dilek(f"R_kal_list{i}", lambda g: g.box((0, 0, -.22), (.46, .005, .44), BIL), .002)
    KAL_P.append((p_, novy(napis(f"R_kal_cislo{i}", a_, .25, (0, -.006, -.17), CERV if i == 0 else TMA, parent=p_)), novy(napis(f"R_kal_mesic{i}", b_, .082 if i else .10, (0, -.006, -.36), TMA, parent=p_))))
LUC = dilek("R_lucerna", lambda g: (g.box((0, 0, .012), (.13, .13, .022), TMA), g.box((0, 0, .215), (.13, .13, .02), TMA), g.cyl((0, 0, .225), (0, 0, .27), .07, .012, TMA, 6), [g.box((sx_ * .055, sy_ * .055, .11), (.012, .012, .20), TMA) for sx_ in (-1, 1) for sy_ in (-1, 1)], g.ball((0, 0, .09), (.030, .030, .055), PLAM, 1), rot(g, [(.045, .30), (.05, .305), (.045, .31), (.04, .305), (.045, .30)], TMA, 12)), .003)

# ============================================================================ Roscón de Reyes: královský věnec, dílek, fazole
TESTO, STRID, SLEH = povrch(mat("f_testo", "#C9803A", .4), 14, barva=.18, relief=.25), povrch(mat("f_stridka", "#F3D79B", .9), 40, barva=.12, relief=.5), mat("f_slehacka", "#FFFBF0", .6)
KAND = [mat(f"f_kand{i}", c, .22) for i, c in enumerate(("#E3202E", "#2FA84F", "#F58A1F", "#FFC93A"))]


def _venec(a0, a1, R_=.20, seg=40):
    """Výseč věnce od úhlu a0 do a1 (stupně): dole korpus, šlehačka, nahoře víčko s kandovaným ovocem."""
    def stav(g):
        n = max(3, round(seg * (a1 - a0) / 360))
        A_ = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        vl = lambda a: .005 * math.sin(a * 17)                 # nerovný okraj těsta
        P_ = lambda a, dr, z_: V(((R_ + dr + vl(a)) * math.cos(a), (R_ + dr + vl(a)) * math.sin(a), z_))
        for prof, m in ((((-.078, .0), (-.092, .030), (-.086, .058), (.086, .058), (.092, .030), (.078, .0)), TESTO), (((-.080, .056), (-.090, .070), (-.080, .084), (.080, .084), (.090, .070), (.080, .056)), SLEH), (((-.086, .082), (-.088, .104), (-.055, .140), (.0, .152), (.055, .140), (.088, .104), (.086, .082)), TESTO)):
            for i, (a, b) in enumerate(zip(A_, A_[1:])):
                for (d0, z0), (d1, z1) in zip(prof, prof[1:]):
                    g.poly([P_(a, d0, z0), P_(b, d0, z0), P_(b, d1, z1), P_(a, d1, z1)], m)
            if a1 - a0 < 359:
                for a, sg in ((A_[0], 1), (A_[-1], -1)):       # řez: světlá střídka
                    q = [P_(a, d, z_) for d, z_ in prof]
                    g.poly(q if sg > 0 else q[::-1], SLEH if m is SLEH else STRID)
        bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0004)      # jinak obrys prosvítá mezi ploškami
        rr = random.Random(3)
        for i in range(round((a1 - a0) / 24)):                 # kandované ovoce a cukrové perličky
            a = rad(a0 + 12 + 24 * i)
            if a > rad(a1 - 6):
                break
            c, tz = P_(a, rr.uniform(-.018, .018), .150), math.degrees(a)
            m = KAND[i % 4]
            if i % 3 == 0:
                g.cyl(c - V((0, 0, .008)), c + V((0, 0, .008)), .030, .028, m, 12).cyl(c + V((0, 0, .0085)), c + V((0, 0, .0095)), .020, .019, KAND[3], 12)
            elif i % 3 == 1:
                g.ball(c, (.022, .022, .018), m, 1)
            else:
                g.box(c, (.075, .024, .014), m, rz=tz + 14)
            for _ in range(5):
                a_ = a + rad(rr.uniform(-11, 11))
                g.box(P_(a_, rr.uniform(-.05, .05), .148), (.008, .008, .007), BIL, rz=rr.uniform(0, 90))
    return stav


VENEC = dilek("R_venec", _venec(-68, 248), .004)              # chybí dílek otočený ke kameře
VENEC_C = dilek("R_venec_cely", _venec(0, 360), .004)
DILEK = dilek("R_venec_dilek", _venec(-22, 22), .004)
TAC = dilek("R_tac", lambda g: rot(g, [(0, .004), (.24, .004), (.33, .022), (.33, .030), (.235, .013), (0, .013)], [PORC, PORC, AZU, AZU, PORC], 26), .004)
FAZ, FAZ2 = mat("f_fazole", "#A3262F", .28), mat("f_fazole2", "#F7E9DC", .35)


def _fazole(g):
    vs = bmesh.ops.create_icosphere(g.bm, subdivisions=3, radius=1)["verts"]
    for v in vs:                                               # ledvinka: elipsoid ohnutý kolem břicha
        x, y, z_ = v.co.x * .034, v.co.y * .026, v.co.z * .056
        v.co = V((x + .016 * (1 - (z_ / .040) ** 2) * -1 + .012, y, z_))
    g._m({"verts": vs}, FAZ)
    g.mats.append(FAZ2)
    for f in g.bm.faces:
        c = f.calc_center_median()
        if c.z > .030 and c.x > -.02 or (c.z > .016 and c.x > .016):
            f.material_index = 1
    for sg in (-1, 1):
        g.ball((sg * .0125 - .004, -.0235, .012), (.0112, .0070, .0138), OKO_B, 2).ball((sg * .0125 - .003, -.0300, .012), (.0056, .0030, .0072), OKO_C, 1).ball((sg * .0125 - .005, -.0325, .0155), (.0018,) * 3, OKO_L, 1)
        g.ball((sg * .023 - .004, -.0215, -.002), (.0055, .003, .0035), KH["jazyk"], 1)
    for i in range(7):
        a = rad(205 + 21.7 * i)
        g.ball((.0095 * math.cos(a) - .004, -.0255, .0005 + .0085 * math.sin(a)), (.0019,) * 3, OKO_C, 1)


FAZOLE = dilek("R_fazole", _fazole, .0022)
KOR_K = koruna("R_koruna_k", .11, 5, (0, .008, 1.155), r_=.125)      # papírová koruna pro Kubmoda (souřadnice jeho hlavy)
KOR_A = koruna("R_koruna_a", .075, 5, (0, -.120, .432), r_=.058)      # a malá pro Arnymoda
JAZYK = dilek("R_jazyk", lambda g: g.ball((0, -.09, 0), (.036, .110, .010), KH["jazyk"], 2), .003)
N_DIL = {i: neon(f"R_dil{i}", tahy(f"DÍL {i}"), .19, "#FF4FA0", .0125, 2.2) for i in (2, 3)}
for o_, _ in N_DIL.values():
    novy(o_)

class Listky:
    """Roj plochých lístků, které se ve vzduchu převracejí: útržky papíru, bankovky, účtenky, vločky nugátu."""
    def __init__(self, jm, n, barvy, pomer=.62, em=.12):
        self.n, self.pomer, self.q = n, pomer, np.random.default_rng(n).random((n, 7))
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        for i, c in enumerate(barvy):
            self.me.materials.append(mat(f"{jm.lower()}{i}", c, .7, em=em))
        self.me.polygons.foreach_set("material_index", [i % len(barvy) for i in range(n)])
        self.o = novy(bpy.data.objects.new(jm, self.me))
        sc.collection.objects.link(self.o)

    def set(self, P, r_, t, klid=None):
        """P = středy, r_ = poloviční šířky, klid = 0–1 na lístek: už leží na zemi."""
        m, q = len(P), self.q[:len(P)]
        a, b = q[:, 0] * 6.283 + t * (1.5 + 3 * q[:, 1]), q[:, 2] * 6.283 + t * (4 + 5 * q[:, 3])
        if klid is not None:
            b = b * (1 - klid) + np.pi / 2 * 0 * klid
        u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        v = np.stack([-np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], 1)
        X = np.full((self.n, 4, 3), (0., 0., -50.))
        r_ = np.asarray(r_, float)[:, None]
        for i, (su, sv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            X[:m, i] = P + r_ * (su * u + sv * self.pomer * v)
        self.me.vertices.foreach_set("co", X.ravel())
        self.me.update()


PAPIRY = Listky("R_papiry", 90, ("#E3202E", "#F7F1E4", "#1F9E57", "#FFC93A", "#2F6BE0", "#FF8FBF"))

if __name__ == "__main__":                                     # list modelů
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0"]
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 1080, 1080, 60, 2
    svetla(KLIC=170, KLIC2=170, VYPLN=60)
    KO, VE = Kohout(), Velbloud(0, CERV, ZLUT, LIST[0])
    KR = [Kral(0, {"kuze": "#E8B48C", "vlasy": "#F1EEE8", "vousy": "#F1EEE8", "oboci": "#D9D4CB"}, "#2B4FA8", "#7A1F3D", "#F4B942")]
    x0 = argv[0]
    if x0 == "0":
        scena((), KO.poza(T(-.55, -2.2, 0) @ R4(18), hlava=(10, 0, 0), vicko=.2) + KO.dily, bez=("O_gauc", "O_sedaky", "O_polstar", "O_koberec"))
        kamera((-.45, -4.0, .75), (-.5, -2.2, .48), 34)
    elif x0 == "1":
        X = T(.9, -1.2, 0) @ R4(-38)
        rek = VE.poza(X, celist=zvyka(.2), krok=.6)
        rek += KR[0].poza(hip=tuple(X @ V((0, .06, 1.80))), yaw=-38, bend=2, R=tuple(X @ V((-.18, -.36, 2.02))), L=tuple(X @ V((.18, -.36, 2.02))), Usmev=.6)
        KR[0].dar.matrix_world = X @ T(0, -.44, 2.0)
        scena((), rek, bez=("O_gauc", "O_sedaky", "O_polstar", "O_koberec"))
        kamera((-.6, -4.9, 1.5), (.7, -1.3, 1.45), 47)
    elif x0 == "2":
        PLAMEN.matrix_world = T(-.62, SY_ + .05, SZ_ + .20)
        for o, p in ((TALC[0], (-.95, SY_ - .06)), (TALC[1], (-.32, SY_ - .06)), (SVICKA, (-.62, SY_ + .05)), (SOL, (-.10, SY_ + .14)), (PAELLA, (.62, SY_)), (TALE[0], (.20, SY_ - .12)), (TALE[1], (1.10, SY_ - .12)), (DZBAN, (.98, SY_ + .15)), (KYTKA, (.26, SY_ + .17))):
            o.matrix_world = T(*p, SZ_ + .003)
        for i, o in enumerate(KREVP):
            o.matrix_world = T(.62 + .15 * math.cos(i * 1.256), SY_ + .15 * math.sin(i * 1.256), SZ_ + .12) @ R4(40 * i, 0, 20) @ zv(.62)
        KREVETA.matrix_world = T(1.12, SY_ - .1, 1.12) @ zv(1.6)
        scena((), [STUL, *TALC[:2], SVICKA, PLAMEN, SOL, PAELLA, *KREVP, *TALE, DZBAN, KYTKA, KREVETA])
        kamera((.1, -2.9, 1.55), (.1, SY_, .84), 44)
    elif x0 == "3":
        X = T(VX + .75, VY + .1, 0) @ R4(-90)
        rek = vytah(1.) + VE.poza(X @ T(0, .1, 0) @ zv(.95), hlava=(.05, -.95, 1.55), smer=(12, 6, 0), celist=zvyka(.1))
        scena((), rek)
        kamera((.6, -1.6, 1.4), (VX, VY, 1.45), 60)
    elif x0 == "4":
        rek = [KOSTEL, KOST_Z[0], *KO.poza(T(3.27, 9.19, 3.52) @ R4(-14) @ zv(1.5), hlava=(0, -30, 0), krk=1, zobak=1)]
        scena((), rek, bez=("O_gauc", "O_sedaky", "O_polstar", "O_koberec"))
        kamera((1.9, 2.0, 1.2), (3.2, 9.3, 1.7), 46)
        bod_svetlo((3.0, 7.6, 1.2), 60)
    elif x0 == "5":
        L_ = [(ANDEL, (-.75, 0, 1.2), 1.4), (SVAT, (-.75, 0, 1.2 + .325 * 1.4), 1.4), *[(d, (-.35 + .27 * i, 0, .98), 1.) for i, d in enumerate(DAREK)], (OTAZ, (-.35, 0, 1.35), 1.), (ZVON, (.0, 0, 1.35), 1.3), (SRDCE_Z, (0, 0, 1.35), 1.3), (LUC, (.35, 0, 1.3), 1.), (KAL, (.85, 0, 1.5), 1.), (KAL_P[0][0], (.85, -.01, 1.68), 1.), (KR[0].kor, (.35, -.02, -.2), 1.)]
        for o, p, s_ in L_:
            o.matrix_world = T(p[0], -2.2, p[2]) @ zv(s_)
        scena((), [o for o, *_ in L_] + [KAL_P[0][1], KAL_P[0][2]])
        kamera((0, -4.6, 1.4), (0, -2.2, 1.35), 44)
    elif x0 == "6":
        for o in (TAC, VENEC):
            o.matrix_world = T(.45, SY_, SZ_ + .004)
        FAZOLE.matrix_world = T(.45, SY_ - .19, SZ_ + .10) @ R4(8, 0, 12) @ zv(1.2)
        DILEK.matrix_world = T(.98, SY_ - .02, SZ_ + .02) @ R4(-70) @ T(-.2, 0, 0)
        KOR_K.matrix_world, KOR_A.matrix_world = T(-.30, SY_, SZ_ - 1.155), T(-.62, SY_ + .1, SZ_ - .432)
        N_DIL[2][0].matrix_world = T(.45, SY_ + .32, 1.12)
        scena((), [STUL, TAC, VENEC, FAZOLE, DILEK, KOR_K, KOR_A, N_DIL[2][0]])
        kamera((.35, -2.05, 1.32), (.42, SY_, .86), 40)
    elif x0 == "7":
        a_, b_ = VE, Velbloud(1, AZU, ZLUT, CERV)
        X = T(.95, -1.2, 0) @ R4(-60)
        rek = a_.poza(X, hlava=(0, -1.25, .30), smer=(0, 38, 0), celist=(.3, 0), vicko=.7) + b_.poza(T(2.0, -.9, 0) @ R4(-30), celist=zvyka(.45))
        scena((), rek, bez=("O_gauc", "O_sedaky", "O_polstar", "O_koberec"))
        kamera((.2, -4.9, 1.3), (1.1, -1.3, 1.1), 50)
    r.filepath = f"{os.environ['POSTEL_OUT']}/model{x0}.png"
    bpy.ops.render.render(write_still=True)
