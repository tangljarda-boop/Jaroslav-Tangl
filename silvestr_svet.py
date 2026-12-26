"""
Svět pro „Silvestr po celém světě“: prosklený byt z „Guláše od Ježíška“ převlečený na silvestrovskou párty. Přes okno padají doma vyrobené rolety s osmi zeměmi,
pod stropem se točí disko koule s mapou světa (souš Natural Earth, volné dílo) a venku i na roletách bouchá ohňostroj.
Předlohy (rolety, disko koule, Burdž Chalífa, Big Ben, Tokijská věž, tallinnské hradby, fale, pyramida) jen pro tvary a poměry, vše je vymodelované znovu.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "silvestr_out"))
import gulas_scena as GS          # noqa: E402 – pomůcky pro režii (pózy, jiskry, konfety)
from gulas_scena import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402
from vanoce_modely import pletenina          # noqa: E402

random.seed(27)
rn = np.random.default_rng(27)
sm = lambda a, b, x: float(np.clip((x - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((x - a) / (b - a), 0, 1)))

# ============================================================================ herci: dopoledne pyžamo a župan, večer vesta a flitry
PRED_ = set(sc.objects)
for n_ in ("Jarpos_pyzamo", "Jarpos_smokink", "Marmodl_zupan", "Marmodl_saty"):
    nacti(n_)
    if "Studio" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["Studio"])
JP, JS, MP, MS = Muz("Jarpos_pyzamo"), Muz("Jarpos_smokink"), Muz("Marmodl_zupan"), Muz("Marmodl_saty")
MIRY.update({JP: MIRY[J], JS: MIRY[J], MP: MIRY[M], MS: MIRY[M]})
for m in bpy.data.materials:                                   # 06 podpovrchový rozptyl kůže i pro nové převleky
    if m.name.split(".")[0] in ("muz_kuze", "zena_kuze"):
        bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = .22, .018
        bsdf(m).inputs["Subsurface Radius"].default_value = (1., .35, .2)
FLITR = next(m for m in MS.body.data.materials if m.name.startswith("svetr_"))      # flitry: drobné zrcátko na každou šupinku
bsdf(FLITR).inputs["Metallic"].default_value, bsdf(FLITR).inputs["Roughness"].default_value = .75, .28
nt = FLITR.node_tree
tc_, vo_, mx_, bu_ = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeBump")
vo_.inputs["Scale"].default_value, bu_.inputs["Strength"].default_value, bu_.inputs["Distance"].default_value = 85, .7, .01
mx_.color_ramp.elements[0].color, mx_.color_ramp.elements[1].color = srgb("#B9791A"), srgb("#FFDE7A")
for a, b in ((tc_.outputs["Object"], vo_.inputs["Vector"]), (vo_.outputs["Color"], mx_.inputs[0]), (mx_.outputs[0], bsdf(FLITR).inputs["Base Color"]), (vo_.outputs["Color"], bu_.inputs["Height"]), (bu_.outputs[0], bsdf(FLITR).inputs["Normal"])):
    nt.links.new(a, b)
RAKETA = """
.......X........
......XXX.......
......XXX....G..
.....XXXXX......
.....XGGGX......
.G...XGGGX......
.....XXXXX......
.....XXXXX......
....XXXXXXX...G.
...XXXXXXXXX....
...XX.GGG.XX....
......GGG.......
.......G........
................
..G.........G...
................""".split()
PYZ = pletenina("svetr_kubmod_pyzamo", [], "#2C3C94", "#FFB72E", (RAKETA * 5))      # Budulínek: raketové pyžamo
bsdf(PYZ).inputs["Roughness"].default_value = .9
for i, m in enumerate(K.body.data.materials):
    if m and m.name.startswith("svetr_kubmod") and m is not PYZ:
        K.body.data.materials[i] = PYZ
    elif m and m.name.startswith("kubmod_kalhoty"):
        K.body.data.materials[i] = mat("kubmod_pyzamo_kalhoty", "#2C3C94")
    elif m and m.name.startswith("lem_kubmod"):
        K.body.data.materials[i] = mat("kubmod_pyzamo_lem", "#FFB72E")
NOCNI = O["Jarpos_pyzamo_cepice"]

# ============================================================================ písmo: chybějící písmena a číslice
PISM.update({"K": (.58, [[(0, 0), (0, 1)], [(.56, 1), (0, .40)], [(.16, .56), (.58, 0)]]), "O": (.68, [_arc(.34, .5, .34, .5, 90, 450, 20)]), "I": (.06, [[(.03, 0), (.03, 1)]]),
             "R": (.56, [[(0, 0), (0, 1), (.30, 1)] + _arc(.30, .76, .25, .24, 90, -90, 8)[1:] + [(0, .52)], [(.28, .52), (.56, 0)]]), "M": (.72, [[(0, 0), (.04, 1), (.36, .38), (.68, 1), (.72, 0)]]),
             "B": (.56, [[(.28, .53), (0, .53), (0, 1), (.28, 1)] + _arc(.28, .765, .22, .235, 90, -90, 8)[1:], [(0, .53), (0, 0), (.30, 0)] + _arc(.30, .265, .26, .265, -90, 90, 8)[1:]]),
             "D": (.60, [[(0, 0), (0, 1), (.20, 1)] + _arc(.20, .5, .40, .5, 90, -90, 12)[1:] + [(0, 0)]]), "J": (.46, [[(.46, 1), (.46, .26)] + _arc(.23, .26, .23, .26, 0, -170, 9)[1:]]),
             "X": (.60, [[(0, 1), (.60, 0)], [(.60, 1), (0, 0)]]), "Z": (.58, [[(0, 1), (.58, 1), (0, 0), (.58, 0)]]), "!": (.10, [[(.05, 1), (.05, .30)], [(.05, .06), (.05, 0)]]),
             ":": (.10, [[(.05, .72), (.05, .64)], [(.05, .32), (.05, .24)]]), "0": (.58, [_arc(.29, .5, .29, .5, 90, 450, 20)]), "1": (.30, [[(0, .76), (.24, 1), (.24, 0)]]),
             "2": (.56, [_arc(.28, .72, .27, .28, 165, -30, 11) + [(0, 0), (.56, 0)]]), "3": (.56, [_arc(.26, .75, .26, .25, 150, -90, 10) + _arc(.26, .25, .29, .25, 90, -150, 11)[1:]]),
             "5": (.56, [[(.52, 1), (.06, 1), (.03, .56)] + _arc(.26, .31, .29, .31, 100, -150, 13)]), "6": (.56, [[(.46, 1)] + _arc(.28, .30, .28, .30, 150, 510, 18)]), "7": (.54, [[(0, 1), (.54, 1), (.18, 0)]]),
             "8": (.56, [_arc(.28, .76, .23, .24, -90, 270, 16) + _arc(.28, .26, .28, .26, 90, 450, 16)[1:]]), "9": (.56, [[(.12, 0)] + _arc(.28, .70, .28, .30, -30, 330, 18)])})
MODR, RUZ, ZLT, TYR, ORAN, FIAL = "#38B8FF", "#FF3FA0", "#FFC43A", "#22E6C0", "#FF7A2A", "#A26BFF"

# ============================================================================ společné: rekvizity schované, dokud je záběr neukáže
VSECH, VIDET = [], set()


def novy(*obj):
    for o in obj:
        o.hide_render = True
        VSECH.append(o)
    return obj[0] if len(obj) == 1 else obj


def dilek(jm, stav, tl=.004, bevel=0):
    """Postaví rekvizitu funkcí stav(Obj) a přidá obrys."""
    g = Obj(jm)
    stav(g)
    o = g.done(bevel)
    return novy(obrys(o, tl) if tl else o)


# ============================================================================ ohňostroj
class Ohen:
    """Jedna světlice: čárky letí ze středu, brzdí je vzduch, táhne tíha a za hlavičkou zůstává ohnutý ocásek."""
    F = np.array([(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)])

    def __init__(self, jm, n, zrno=0):
        q = np.random.default_rng(zrno)
        i = np.arange(n) + .5
        z, a = 1 - 2 * i / n, math.pi * (1 + 5 ** .5) * i
        self.d = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1) + q.normal(0, .07, (n, 3))
        self.s, self.n = .82 + .22 * q.random(n), n
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -90)] * (5 * n), [], (self.F[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3).tolist())
        self.em = []
        for c in range(2):
            m = bpy.data.materials.new(f"{jm}_{c}")
            m.use_nodes = True
            m.node_tree.nodes.clear()
            o_, e_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"), m.node_tree.nodes.new("ShaderNodeEmission")
            m.node_tree.links.new(e_.outputs[0], o_.inputs[0])
            m.cycles.emission_sampling = "NONE"
            self.me.materials.append(m)
            self.em.append(e_)
        self.me.polygons.foreach_set("material_index", [0, 0, 0, 1, 1, 1] * n)
        self.o = novy(bpy.data.objects.new(jm, self.me))
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False
        self.z, self.zs, _ = zare(jm + "_zar", "#FFFFFF", 0, .4)
        self.zc = next(x for x in self.z.data.materials[0].node_tree.nodes if x.type == "EMISSION").inputs[0]
        novy(self.z)

    def set(self, u, kde, R, barva, dol=1.7, g=.16, plocho=1., tl=.016, ocas=.26, sila=3., cile=None, zar=.5):
        """u = čas od výbuchu; cile = body (relativně, v násobku R), kam mají jiskry doletět. Vrací (objekty k ukázání, okamžitý jas 0–1)."""
        if not 0 <= u < dol:
            return [], 0.
        d = self.d * self.s[:, None] if cile is None else cile[np.arange(self.n) % len(cile)]
        d = d * np.array([1, plocho, 1])
        f = lambda x: (1 - np.exp(-3.4 * x)) / (1 - math.exp(-3.4 * 1.2))
        p = lambda x: np.array(kde) + d * R * f(x) - np.array([0, 0, .5 * g * R * x * x * 2])
        a, b = p(u), p(max(0., u - ocas * min(1, .35 + u)))
        v = u / dol
        w_ = tl * R * max(.12, 1 - v ** 2.2)
        e = a - b
        L_ = np.linalg.norm(e, axis=1, keepdims=True)
        e = np.where(L_ > 1e-5, e / np.maximum(L_, 1e-5), np.array([0, 0, 1.]))
        s1 = np.cross(e, np.array([.3, .9, .2]))
        s1 /= np.maximum(np.linalg.norm(s1, axis=1, keepdims=True), 1e-5)
        s2, h = np.cross(e, s1), a - e * w_ * 1.6
        X = np.stack([b, h + s1 * w_, h + (-.5 * s1 + .87 * s2) * w_, h + (-.5 * s1 - .87 * s2) * w_, a + e * w_ * .6], 1)
        self.me.vertices.foreach_set("co", X.ravel())
        self.me.update()
        jas = (1 - v ** 3) * (1 - .45 * sm(.55, .9, v) * (math.sin(u * 61) > 0))
        c = srgb(barva)
        for e_, x, bile in zip(self.em, (.85, 1.6), (.0, .45)):
            e_.inputs[0].default_value, e_.inputs[1].default_value = (*[y * (1 - bile) + bile for y in c[:3]], 1), sila * x * jas + .02
        self.zc.default_value = c
        zv_ = zar * (.35 * jas + 1.3 * math.exp(-9 * u))
        zavoj((self.z, self.zs, self.zs), tuple(np.array(kde) - np.array([0, 0, g * R * u * u])), R * 1.45, zv_, zv_)
        return [self.o] + ([self.z] if zv_ > .004 else []), jas * (.55 + .9 * math.exp(-6 * u))


PALBA = [Ohen(f"H_ohen{i}", 120, i) for i in range(9)]          # venku za oknem
PALBA_M = [Ohen(f"H_ohenm{i}", 46, 40 + i) for i in range(5)]      # drobné na roletách a u disko koule
STOPY = Roj("H_stopy", 220, mat("h_stopa", "#FFD890", em=2.4))      # světlé stopy stoupajících raket
novy(STOPY.o)
g2 = rn.random((220, 4))
RODI = lampa("L_ohen", "AREA", (0, YG - .1, 2.1), (0, -1.2, .6), 0, "#FFFFFF", size=3.0)
RODI.visible_glossy = False


def palba(t, vybuchy, y=17., sila_svetla=170.):
    """Ohňostroj nad městem: vybuchy = [(čas, x, z, R, barva, druh)], druh: "p" koule, "v" zlatá vrba, "k" kruh, nebo pole cílů (nápis). Rozsvítí i pokoj. Vrací objekty."""
    L_, P, R_, sv = [], [], [], np.zeros(3)
    volne = iter(PALBA)
    for t0, x, z, R, barva, druh in vybuchy:
        kw = dict(cile=druh, dol=2.8, g=.04, ocas=.12, tl=.032) if not isinstance(druh, str) else dict(p=dict(dol=1.8), v=dict(dol=2.5, g=.30, ocas=.62, tl=.011), k=dict(cile=KRUHY, dol=1.7))[druh]
        if 0 <= t - t0 < kw["dol"]:
            o = next(volne, None)
            if o:
                a, j_ = o.set(t - t0, (x, y, z), R, barva, **kw)
                L_ += a
                sv += np.array(srgb(barva)[:3]) * j_ * R / 4
        elif -.75 < t - t0 < 0:                                # raketa stoupá, za ní jiskří stopa
            u = 1 + (t - t0) / .75
            v = np.clip(u - .30 * g2[:24, 0] * (1 - .4 * u), 0, 1)
            P.append(np.stack([x + .35 * np.sin(v * 5 + x) * (1 - v) + .10 * (g2[:24, 1] - .5), np.full(24, y), -8 + (z + 8) * (1 - (1 - v) ** 1.7) - .4 * g2[:24, 2] * (u - v)], 1))
            R_.append(.075 * (1 - g2[:24, 0]) + .012)
    if P:
        STOPY.set(np.concatenate(P)[:220], np.concatenate(R_)[:220])
        L_.append(STOPY.o)
    e = float(sv.max())
    RODI.data.energy, RODI.data.color = sila_svetla * min(1.6, e), tuple(sv / max(e, 1e-6)) if e > 0 else (1, 1, 1)
    return L_


KRUHY = np.array([(math.cos(a) * r1, .25 * math.sin(a) * r1, math.sin(a) * r1) for r1, n in ((1., 30), (.55, 18)) for a in (2 * math.pi * i / n for i in range(n))])


def napis_z_jisker(txt, v=1.):
    """Body podél tahů nápisu: cíle jisker, ze kterých se nápis v letu složí."""
    P = []
    for p in tahy(txt):
        for (a, b), (c, d) in zip(p, p[1:]):
            n = max(1, round(math.hypot(c - a, d - b) / .115))
            P += [((a + (c - a) * i / n) * v, 0, (b + (d - b) * i / n - .5) * v) for i in range(n)]
    P = np.array(P)
    return P[np.random.default_rng(3).permutation(len(P))]


ROK27 = napis_z_jisker("2027")

# ============================================================================ rolety: papírové krajiny na plátně, nahoře neon s názvem země a naším časem
RW, RH, RY, ZTOP = 3.5, 2.95, YG - .32, 3.44                   # šířka, výška, poloha před oknem, strop


def michej(L_, u):
    """Barva z přechodu [(poloha, hex)] v bodě u."""
    for (a, c), (b, d) in zip(L_, L_[1:]):
        if u <= b:
            v = (u - a) / (b - a)
            x, y = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (c, d))
            return "#%02X%02X%02X" % tuple(round(p + (q - p) * v) for p, q in zip(x, y))
    return L_[-1][1]


def pm(jm, c, em=.30):
    """Barevný papír, zezadu prosvícený."""
    return mat("z_" + jm, c, .85, em=em)


ZLP, ZAR_Z = mat("z_zlato", "#F2B63C", .3, em=.35, metal=.5), mat("z_zarovka", "#FFE3A0", em=3.2)


def kopec(g, body, z0, m, y):
    """Vrstva krajiny vystřižená z papíru: horní okraj podle bodů (x, z), dole rovně."""
    for (a, b), (c, d) in zip(body, body[1:]):
        g.poly([(a, y, z0), (c, y, z0), (c, y, d), (a, y, b)], m).poly([(a, y, b), (c, y, d), (c, y + .02, d), (a, y + .02, b)], m)


def strom_p(g, x, z, h, nakl, y=-.06, m=0.):
    """Palma z papíru: kmen do oblouku a lomené listy."""
    KM, L1, L2 = pm("kmen", "#8A5636"), pm("list", "#2FA36B"), pm("list2", "#1F7F5C")
    q = lambda u: V((x + nakl * u ** 1.6, y, z + h * u))
    for i in range(7):
        g.cyl(q(i / 7), q((i + 1) / 7), .045 * (1 - .06 * i), .052 * (1 - .06 * i), KM, 6)
    v = q(1)
    for i, a in enumerate((-20, 18, 60, 104, 142, 176, 205)):
        d, s_ = V((math.cos(rad(a)), -.25, math.sin(rad(a)) * .55 + .12)), .46 * h / 1.3
        p = [v + d * s_ * u + V((0, -.02 * i, -.52 * s_ * u * u)) for u in (0, .35, .7, 1.05)]
        for (b, w1), (c, w2) in zip(zip(p, (.02, .075, .06)), zip(p[1:], (.075, .06, .004))):
            for sg in (-1, 1):
                k1, k2 = b + V((0, .02, sg * w1)), c + V((0, .02, sg * w2))
                g.poly([b, c, k2, k1] if sg < 0 else [b, k1, k2, c], (L1, L2)[(i + (sg > 0)) % 2])
    for a in (-1, 1):
        g.ball(v + V((a * .04, -.05, -.05)), (.035,) * 3, KM, 1)


def more_p(g, z, m1="#1C6FA8", m2="#2C93C4", y=-.03):
    for i in range(4):
        n = 14
        kopec(g, [(-RW / 2 + RW * j / n, z - .20 * i + .022 * (-1) ** j) for j in range(n + 1)], -RH, pm(f"more{i}{m1}", michej([(0, m2), (1, m1)], i / 3)), y - .022 * i)


def z_noc(g):
    for x, w_, h, c in ((-1.45, .5, 1.25, "#1C2A5E"), (-.95, .42, .85, "#24357A"), (-.5, .45, 1.05, "#1C2A5E"), (0, .5, .75, "#24357A"), (.5, .42, 1.0, "#1C2A5E"), (.98, .46, .8, "#24357A"), (1.45, .5, 1.3, "#1C2A5E")):
        g.box((x, -.04, -RH + h / 2), (w_, .05, h), pm("dum" + c, c, .5))
        for i in range(int(h / .2)):
            for j in (-1, 0, 1):
                if random.random() < .5:
                    g.box((x + j * w_ * .28, -.07, -RH + .14 + i * .2), (.06, .01, .08), OKNA[0])


def z_kiribati(g):
    more_p(g, -1.62)
    P1, P2 = pm("pisek", "#F6DDA2"), pm("pisek2", "#E9C27E")
    kopec(g, [(-1.75, -1.95), (-1.35, -1.83), (-.95, -1.87), (-.55, -2.05), (.0, -2.42), (.6, -2.55), (1.75, -2.6)], -RH, P1, -.12)
    kopec(g, [(-1.75, -2.6), (0, -2.52), (.55, -2.18), (.95, -1.98), (1.35, -1.93), (1.75, -1.99)], -RH, P2, -.14)
    strom_p(g, -1.30, -1.9, 1.15, .30, -.16), strom_p(g, 1.36, -2.0, 1.0, -.26, -.18), strom_p(g, -1.62, -1.95, .8, .10, -.13)
    g.cyl((.70, -.02, -1.05), (.70, -.04, -1.05), .19, .19, pm("mesic", "#FFF3C8", .9), 14)
    B1, B2 = pm("lod", "#D8432F"), pm("plachta", "#FFF4DC", .5)       # plachetnice s vahadlem
    g.box((.15, -.13, -1.83), (.46, .04, .05), B1).box((.15, -.15, -1.93), (.36, .03, .03), B1).poly([(.12, -.15, -1.78), (.42, -.15, -1.76), (.16, -.15, -1.36)], B2).cyl((.13, -.14, -1.82), (.15, -.14, -1.34), .008, .008, B1, 4)


def z_samoa(g):
    more_p(g, -1.70, "#0F5E8C", "#23A0B8")
    kopec(g, [(-1.75, -1.32), (-1.3, -1.10), (-.8, -1.38), (-.2, -1.72), (0, -1.8)], -1.9, pm("sopka_z", "#1E6B57"), -.02)
    kopec(g, [(-1.75, -2.20), (-.6, -2.12), (.5, -2.02), (1.75, -1.92)], -RH, pm("pisek", "#F6DDA2"), -.12)
    ST, ST2, KU = pm("doska", "#D9A048"), pm("doska2", "#B97F33"), pm("kmen", "#8A5636")      # fale: oválná střecha z listí na sloupcích
    cx, zz = .92, -1.42
    for i in range(6):
        g.cyl((cx - .50 + .20 * i, -.16, -2.02), (cx - .50 + .20 * i, -.16, zz), .020, .020, KU, 6)
    for i, (a, b, z0, z1) in enumerate(((.72, .60, 0, .16), (.62, .46, .15, .30), (.48, .24, .29, .44))):
        g.poly([(cx - a, -.20 + .01 * i, zz + z0), (cx + a, -.20 + .01 * i, zz + z0), (cx + b, -.14, zz + z1), (cx - b, -.14, zz + z1)], (ST, ST2)[i % 2])
        for j in range(11):
            x = cx - a + 2 * a * (j + .5) / 11
            g.poly([(x - a / 11, -.205 + .01 * i, zz + z0 + .01), (x, -.205 + .01 * i, zz + z0 - .06), (x + a / 11, -.205 + .01 * i, zz + z0 + .01)], (ST, ST2)[i % 2])
    g.box((cx, -.17, -2.04), (1.16, .10, .05), KU)
    strom_p(g, -1.38, -2.2, 1.25, .22, -.16), strom_p(g, -.98, -2.2, .85, -.12, -.18)
    for x, z in ((-.35, -2.32), (.1, -2.42)):                   # ibišky v písku
        for i in range(5):
            g.ball((x + .05 * math.cos(1.257 * i), -.15, z + .05 * math.sin(1.257 * i)), (.036, .012, .036), pm("ibisek", "#FF4F7C", .6), 1)


def z_tokio(g):
    F1, F2 = pm("fudzi", "#5B6FB8", .45), pm("snih_p", "#F4F7FF", .55)
    kopec(g, [(-.1, -2.0), (.55, -1.30), (.72, -1.10), (.98, -1.10), (1.15, -1.32), (1.8, -1.95)], -2.3, F1, -.02)
    g.poly([(.55, -.045, -1.30), (.68, -.045, -1.40), (.78, -.045, -1.28), (.88, -.045, -1.42), (1.0, -.045, -1.30), (1.15, -.045, -1.32), (.98, -.045, -1.10), (.72, -.045, -1.10)], F2)
    for i, (x, w_, h) in enumerate(((-1.6, .3, .75), (-.62, .32, .72), (-.25, .3, .95), (.12, .32, .62), (.5, .34, .82), (.92, .32, .6), (1.3, .36, .9), (1.65, .3, .66))):
        c = ("#31265E", "#43307A")[i % 2]
        g.box((x, -.07, -RH + h / 2 + .05), (w_, .05, h), pm("tdum" + c, c, .5))
        for j in range(int(h / .16)):
            g.box((x, -.10, -RH + .16 + j * .16), (w_ * .72, .008, .05), pm(f"tokno{(i + j) % 3}", (RUZ, MODR, "#FFD36A")[(i + j) % 3], 1.1))
    C1, C2 = pm("vez_c", "#F2502C", .6), pm("snih_p", "#F4F7FF", .55)      # Tokijská věž
    X0, Z0, H = -1.12, -RH + .05, 2.0
    s_ = lambda u: .34 * (1 - u) ** 1.9 + .020
    for i in range(9):
        a, b = i / 9, (i + 1) / 9
        m = C2 if i in (3, 6, 8) else C1
        for sg in (-1, 1):
            g.cyl((X0 + sg * s_(a), -.13, Z0 + H * a), (X0 + sg * s_(b), -.13, Z0 + H * b), .020, .018, m, 5)
            if i < 7:
                g.cyl((X0 + sg * s_(a), -.13, Z0 + H * a), (X0 - sg * s_(b), -.13, Z0 + H * b), .010, .010, m, 4)
        g.box((X0, -.13, Z0 + H * a), (2 * s_(a) + .03, .04, .022), m)
    g.box((X0, -.15, Z0 + H * .40), (.30, .10, .10), C2).box((X0, -.15, Z0 + H * .72), (.12, .08, .07), C2).cyl((X0, -.13, Z0 + H), (X0, -.13, Z0 + H + .14), .010, .004, C1, 5)


def z_dubaj(g):
    for i, (c, y0, a) in enumerate((("#E8A65A", -.03, -1.86), ("#D98A42", -.10, -2.10), ("#C47234", -.16, -2.40))):
        kopec(g, [(-1.75 + 3.5 * j / 14, a + .12 * math.sin(j * .75 + i * 1.7) + .05 * math.sin(j * 1.9 + i)) for j in range(15)], -RH, pm(f"duna{i}", c), y0)
    B1, B2 = pm("burdz", "#B9D3F2", .55), pm("burdz2", "#86A9DC", .5)      # Burdž Chalífa: trojlisté stupně ubývají do spirály
    X0, z = 1.10, -2.0
    for i in range(13):
        h, r_ = .115 - .003 * i, .215 * (1 - i / 14.5) ** 1.05 + .012
        for j in range(3):
            q = r_ * (1 - .16 * ((i + j) % 3 == 0))
            a = rad(90 + 120 * j + 12)
            g.cyl((X0 + q * .52 * math.cos(a), -.10 - q * .4 * abs(math.sin(a)), z), (X0 + q * .52 * math.cos(a), -.10 - q * .4 * abs(math.sin(a)), z + h), q * .55, q * .52, (B1, B2)[(i + j) % 2], 7)
        z += h
    g.cyl((X0, -.10, z), (X0, -.10, z + .30), .014, .002, B1, 5)
    P1 = pm("plachta", "#FFF4DC", .5)                          # hotel-plachta
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        w_ = lambda u: .30 * math.cos(u * math.pi / 2) ** .8 + .01
        g.poly([(-1.42, -.08, -1.95 + .85 * a), (-1.42 + w_(a), -.12, -1.95 + .85 * a), (-1.42 + w_(b), -.12, -1.95 + .85 * b), (-1.42, -.08, -1.95 + .85 * b)], (P1, B1)[i % 2])
    g.cyl((-1.42, -.09, -1.97), (-1.42, -.09, -1.0), .014, .008, B2, 5)
    V1, V2 = pm("velbl", "#8A4E26"), pm("velbl2", "#D8432F", .5)      # velbloudí karavana
    for i in range(3):
        x, zz = -.62 + .46 * i, -2.12 - .02 * i
        g.ball((x, -.19, zz + .20), (.11, .04, .06), V1, 1).ball((x, -.19, zz + .27), (.045, .035, .045), V1, 1).cyl((x + .09, -.19, zz + .21), (x + .15, -.19, zz + .33), .020, .016, V1, 5).ball((x + .175, -.19, zz + .335), (.040, .022, .022), V1, 1).box((x, -.195, zz + .235), (.09, .085, .05), V2)
        for sg in (-.07, -.03, .04, .08):
            g.cyl((x + sg, -.19, zz + .18), (x + sg, -.19, zz + .02), .012, .009, V1, 4)


def z_londyn(g):
    for i, (x, w_, h) in enumerate(((-.9, .5, .62), (-.45, .42, .8), (.0, .45, .58), (.42, .4, .74))):
        c = ("#3A4A86", "#2C3A70")[i % 2]
        g.box((x, -.05, -RH + h / 2 + .35), (w_, .04, h), pm("ldum" + c, c, .45))
    kopec(g, [(-1.75 + 3.5 * j / 14, -2.52 + .02 * (-1) ** j) for j in range(15)], -RH, pm("temze", "#2A5C9A"), -.10)
    CI, CI2, STR_ = pm("kamen", "#E2B872", .45), pm("kamen2", "#B98A48", .4), pm("strecha", "#3E6A8E", .45)      # Big Ben
    X0, z0 = 1.12, -2.58
    g.box((X0, -.12, z0 + .60), (.36, .14, 1.20), CI)
    for sg in (-1, 0, 1):
        g.box((X0 + sg * .14, -.195, z0 + .60), (.035, .02, 1.16), CI2)
    for zz in (.02, .42, .82, 1.19):
        g.box((X0, -.12, z0 + zz), (.40, .17, .035), CI2)
    g.box((X0, -.12, z0 + 1.41), (.43, .18, .42), CI).box((X0, -.12, z0 + 1.63), (.47, .20, .04), CI2)
    for r_, y_, m in ((.185, -.212, CI2), (.165, -.218, pm("cifer", "#FFF8DC", 1.6))):
        g.cyl((X0, -.20, z0 + 1.41), (X0, y_, z0 + 1.41), r_, r_, m, 16)
    for a, l in ((30, .085), (0, .135)):                        # jedna hodina po půlnoci
        g.box((X0 + math.sin(rad(a)) * l / 2, -.224, z0 + 1.41 + math.cos(rad(a)) * l / 2), (.016, .006, l), pm("rucicka", "#20233A", .1), ry=a)
    for z1, w1, w2, h in ((1.65, .21, .13, .22), (1.87, .10, .10, .10), (1.97, .13, .012, .32)):
        A_, B_ = [(X0 + a * w1, -.12 + b * w1 * .5, z0 + z1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(X0 + a * w2, -.12 + b * w2 * .5, z0 + z1 + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            g.poly([A_[i], A_[(i + 1) % 4], B_[(i + 1) % 4], B_[i]], STR_)
    KO = pm("kolo", "#FF6FA8", 1.0)                            # vyhlídkové kolo
    c = V((-1.18, -.12, -1.72))
    for i in range(20):
        a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        p, q = c + V((math.cos(a), 0, math.sin(a))) * .50, c + V((math.cos(b), 0, math.sin(b))) * .50
        g.cyl(p, q, .014, .014, KO, 5)
        if i % 2 == 0:
            g.cyl(c, p, .004, .004, KO, 3).ball(p + V((0, -.02, 0)), (.030,) * 3, pm("kabina", "#FFE9B0", 1.4), 1)
    for sg in (-1, 1):
        g.cyl(c, c + V((sg * .24, 0, -.80)), .018, .022, pm("snih_p", "#F4F7FF", .55), 5)


def z_azory(g):
    more_p(g, -1.98, "#0E4E8A", "#2A7FC0")
    Z1, Z2 = pm("sopka1", "#3FA35A", .4), pm("sopka2", "#2C7F4C", .4)
    kopec(g, [(-1.75, -1.85), (-1.2, -1.50), (-.62, -1.22), (-.30, -1.05), (-.18, -1.12), (.18, -1.12), (.30, -1.05), (.66, -1.25), (1.2, -1.55), (1.75, -1.9)], -2.2, Z1, -.02)
    for a, b, c in ((-1.2, -.62, -1.62), (.3, .9, -1.45), (-.4, .2, -1.55)):
        g.poly([(a, -.045, c - .35), ((a + b) / 2, -.045, c), (b, -.045, c - .35)], Z2)
    kopec(g, [(-1.75, -1.98), (-1.0, -1.90), (-.2, -1.99), (.6, -1.88), (1.3, -1.96), (1.75, -1.9)], -2.25, Z2, -.045)
    for x in (-1.0, -.55, .5, .95, 1.3):                        # bílé domky
        g.box((x, -.075, -1.98), (.13, .04, .10), pm("snih_p", "#F4F7FF", .55)).poly([(x - .085, -.10, -1.93), (x + .085, -.10, -1.93), (x, -.10, -1.85)], pm("vez_c", "#F2502C", .6))
    W1, W2 = pm("velryba", "#3B5FA8", .4), pm("velryba2", "#D9E6F6", .5)      # vorvaň
    c = V((.62, -.16, -2.42))
    g.ball(c, (.40, .06, .15), W1, 2).ball(c + V((-.05, -.02, -.05)), (.33, .055, .09), W2, 1).cyl(c + V((.34, 0, .02)), c + V((.52, 0, .16)), .05, .02, W1, 6).poly([c + V((.50, -.01, .14)), c + V((.70, -.01, .24)), c + V((.58, -.01, .30))], W1).poly([c + V((.50, -.01, .14)), c + V((.50, -.01, .32)), c + V((.58, -.01, .30))], W1).ball(c + V((-.24, -.06, .03)), (.014,) * 3, pm("rucicka", "#20233A", .1), 1)
    for i in range(5):
        a = rad(90 + (i - 2) * 22)
        g.cyl(c + V((-.18, 0, .14)), c + V((-.18 + .20 * math.cos(a), 0, .14 + .22 * math.sin(a))), .012, .003, pm("plachta", "#FFF4DC", .5), 4)


def z_tallinn(g):
    S1 = pm("snih_p", "#F4F7FF", .55)
    kopec(g, [(-1.75, -1.55), (-.9, -1.42), (0, -1.62), (.9, -1.40), (1.75, -1.58)], -2.2, pm("tkopec", "#3E4F92", .45), -.02)
    KA, KA2, CE, CE2, OK = pm("hradba", "#D8CDB8", .42), pm("hradba2", "#A99C86", .4), pm("kuzel", "#D8432F", .5), pm("kuzel2", "#A82E22", .45), pm("okno_z", "#FFC45A", 1.8)
    g.box((0, -.08, -2.42), (3.5, .06, .62), KA2)              # hradba s cimbuřím
    for i in range(18):
        g.box((-1.66 + i * .195, -.09, -2.07), (.11, .08, .10), KA2).box((-1.66 + i * .195, -.09, -2.01), (.12, .09, .025), S1)
    for x, r_, h, k_ in ((-1.30, .24, 1.05, .55), (-.62, .19, .85, .46), (.62, .19, .90, .48), (1.28, .25, 1.18, .60)):      # kulaté věže s červenými kužely
        z0 = -RH + .1
        g.cyl((x, -.18, z0), (x, -.18, z0 + h), r_, r_ * .95, KA, 11).cyl((x, -.18, z0 + h - .06), (x, -.18, z0 + h), r_ * 1.10, r_ * 1.12, KA2, 11)
        g.cyl((x, -.18, z0 + h), (x, -.18, z0 + h + k_), r_ * 1.22, .004, CE, 11).cyl((x, -.18, z0 + h - .005), (x, -.18, z0 + h + .03), r_ * 1.25, r_ * 1.20, S1, 11)
        g.cyl((x, -.18, z0 + h + k_ * .80), (x, -.18, z0 + h + k_ * 1.0), r_ * .26, .004, S1, 11).cyl((x, -.18, z0 + h + k_), (x, -.18, z0 + h + k_ + .10), .006, .004, CE2, 4)
        for zz, a in ((.45, -8), (.72, 9)):
            g.box((x + r_ * a * .03, -.18 - r_ * .985, z0 + h * zz), (.050, .02, .10), OK)
    kopec(g, [(-1.75 + 3.5 * j / 14, -2.58 + .05 * math.sin(j * 1.3)) for j in range(15)], -RH, S1, -.46)
    for x, h in ((-.98, .55), (-.05, .66), (.24, .44), (.95, .56)):      # zasněžené smrčky
        for i in range(3):
            z0 = -2.62 + h * .27 * i
            g.cyl((x, -.36, z0), (x, -.36, z0 + h * .42), h * (.24 - .06 * i), .004, pm("smrk", "#1F6B52", .35), 7).cyl((x, -.36, z0 + h * .22), (x, -.36, z0 + h * .425), h * (.125 - .03 * i), .004, S1, 7)


def z_mexiko(g):
    kopec(g, [(-1.75, -1.75), (-1.2, -1.60), (-.4, -1.80), (.6, -1.62), (1.75, -1.82)], -2.3, pm("mhory", "#8A3F7E", .5), -.02)
    kopec(g, [(-1.75, -2.18), (-.5, -2.10), (.6, -2.16), (1.75, -2.08)], -RH, pm("mzem", "#D98A42"), -.05)
    P1, P2 = pm("pyr", "#F0C46C", .45), pm("pyr2", "#C98F3E", .42)      # stupňovitá pyramida se schodištěm
    X0, z = .98, -2.18
    for i in range(7):
        w_ = .70 - .078 * i
        g.box((X0, -.14, z + .055), (2 * w_, .16 - .01 * i, .11), (P1, P2)[i % 2])
        z += .11
    g.box((X0, -.14, z + .085), (.32, .12, .17), P1).box((X0, -.14, z + .18), (.37, .14, .03), P2).box((X0, -.205, z + .07), (.09, .01, .13), pm("rucicka", "#20233A", .1))
    g.poly([(X0 - .15, -.27, -2.18), (X0 + .15, -.27, -2.18), (X0 + .10, -.215, z), (X0 - .10, -.215, z)], P1)
    for i in range(8):
        g.box((X0, -.262 + .006 * i, -2.14 + .095 * i), (.27 - .008 * i, .02, .018), P2)
    A1, A2 = pm("agave", "#3FA36B", .4), pm("agave2", "#2B7F6A", .4)
    for x, h in ((-1.25, .75), (-.72, .42)):                    # saguaro a agáve
        if h > .5:
            g.cyl((x, -.16, -2.5), (x, -.16, -2.5 + 1.15), .085, .080, A1, 8).ball((x, -.16, -1.35), (.080, .080, .06), A1, 1)
            for sg, z0 in ((-1, -1.95), (1, -1.80)):
                g.cyl((x, -.16, z0), (x + sg * .22, -.16, z0), .05, .05, A2, 7).ball((x + sg * .22, -.16, z0), (.055,) * 3, A2, 1).cyl((x + sg * .22, -.16, z0), (x + sg * .22, -.16, z0 + .32), .052, .046, A2, 7).ball((x + sg * .22, -.16, z0 + .32), (.046, .046, .04), A2, 1)
        else:
            for i in range(9):
                a = rad(20 + 140 * i / 8)
                g.poly([(x - .05, -.18, -2.42), (x + h * .9 * math.cos(a), -.16, -2.42 + h * math.sin(a)), (x + .05, -.18, -2.42)], (A1, A2)[i % 2])
    for r_, z0 in ((0, -1.02), (1, -1.12)):                     # vystřihované praporky
        for i in range(9):
            x = -1.6 + i * .40 + .1 * r_
            c = (RUZ, "#FFC43A", "#22C6A0", "#A26BFF", "#FF7A2A")[(i + 2 * r_) % 5]
            zz = z0 - .10 * math.sin(math.pi * (i + .5) / 9) - (0 if r_ == 0 else 0)
            if r_ == 0:
                g.poly([(x - .16, -.08, zz), (x + .16, -.08, zz), (x + .16, -.08, zz - .20), (x + .08, -.08, zz - .25), (x, -.08, zz - .20), (x - .08, -.08, zz - .25), (x - .16, -.08, zz - .20)][::-1], pm("prap" + c, c, .8))


class Roleta:
    """Plátno s krajinou, zlatým lemem, žárovkami a neonem; u = 0 srolovaná nad stropem, 1 stažená."""
    def __init__(self, jm, nebe, stav, nadpis, cas, b1, b2, v1=.36):
        g = Obj("Z_" + jm)
        n = 14
        for i in range(n):                                     # nebe z papírových pruhů s cik-cak okrajem
            m = mat(f"z_nebe_{jm}{i}", michej(nebe, i / (n - 1)), .9, em=.62)
            z0, z1 = -RH * i / n, -RH * (i + 1) / n
            p = [(-RW / 2 + RW * j / 10, .0 - .0015 * (n - i), z1 - .035 * (j % 2)) for j in range(11)]
            g.poly([(RW / 2, -.0015 * (n - i), z0 + (.5 if i == 0 else 0)), (-RW / 2, -.0015 * (n - i), z0 + (.5 if i == 0 else 0))] + p, m)
        q = random.Random(jm)
        for i in range(34):                                    # hvězdičky
            x, z = q.uniform(-1.65, 1.65), q.uniform(-1.35, -.04)
            hvezda(g, *((.030, .009) if i % 4 else (.050, .013)), .004, ZLP if i % 3 else ZAR_Z, T(x, -.026, z), 4)
        stav(g)
        for sg in (-1, 1):
            g.box((sg * RW / 2, -.02, -RH / 2 + .25), (.05, .05, RH + .5), ZLP)
            for i in range(15):
                g.ball((sg * RW / 2, -.055, -.10 - i * .20), (.026,) * 3, ZAR_Z, 1)
        g.cyl((-RW / 2 - .10, -.03, -RH - .02), (RW / 2 + .10, -.03, -RH - .02), .040, .040, DR2, 9)
        for sg in (-1, 1):
            g.ball((sg * (RW / 2 + .13), -.03, -RH - .02), (.06,) * 3, ZLP, 1)
        self.o = novy(g.done())
        self.o.visible_shadow = True
        self.o.visible_diffuse = False
        (a, sa), (b, sb) = neon(f"Z_{jm}_n", tahy(nadpis), v1, b1, .023, 1.9, .16), neon(f"Z_{jm}_c", tahy(cas), .30, b2, .021, 1.9, .16)
        novy(a, b)
        self.neony, self.v1 = [(a, sa, -.16 - v1), (b, sb, -.28 - v1 - .30)], v1
        self.z = zare(f"Z_{jm}_zar", b1, .16, .5)
        novy(self.z[0])
        self.b1, self.b2 = b1, b2

    def set(self, u, jas=1., x=0., y=RY, nakl=0., t=0.):
        z = ZTOP + (1 - u) * (RH + .25)
        X = T(x, y, z) @ Ry(nakl).to_4x4()
        self.X, self.o.matrix_world = X, X
        for o, s_, zz in self.neony:
            o.matrix_world = X @ T(0, -.34, zz)
            s_.default_value = .03 + 1.9 * jas * (1 + .05 * math.sin(t * 31))
        self.z[0].matrix_world = X @ T(0, -.30, -.52) @ zv(1.7, 1, .72)
        self.z[1].default_value = .20 * jas
        return [self.o, self.z[0]] + [o for o, *_ in self.neony]

    def ohne(self, t, t0, perioda=.52, sila=2.6, mista=((-1.22, -1.02), (1.24, -.92), (-.30, -1.22), (1.30, -.22), (-1.34, -.30))):
        """Blikající ohňostroj z LED proužků: od času t0 bouchají světlice jedna za druhou."""
        L_ = []
        for i, o in enumerate(PALBA_M):
            u = t - t0 - i * perioda * .62
            if u < 0:
                continue
            n = math.floor(u / (perioda * 3.1))
            x, z = mista[(i + n) % len(mista)]
            a, _ = o.set(u - n * perioda * 3.1, tuple(self.X @ V((x, -.20, z))), .40 + .05 * ((i + n) % 3), (self.b1, "#FFE08A", self.b2, RUZ, TYR)[(i + n) % 5], dol=1.05, plocho=.22, tl=.030, sila=sila, zar=.22, ocas=.20)
            L_ += a
        return L_


NEBE = dict(noc=[(0, "#0B1440"), (.5, "#1C2E7C"), (1, "#4A4FA8")], trop=[(0, "#0C1B52"), (.35, "#1F4C96"), (.6, "#2E8FB0"), (1, "#7FD3C0")], samoa=[(0, "#1B1450"), (.4, "#6B2F8A"), (.6, "#E8617C"), (1, "#FFC07A")],
            tokio=[(0, "#160E3E"), (.45, "#4B1F78"), (.7, "#C03A90"), (1, "#FF8FA8")], dubaj=[(0, "#0F1748"), (.45, "#3C3F8E"), (.62, "#D9707A"), (1, "#FFB45A")], londyn=[(0, "#0C1638"), (.6, "#2B4482"), (1, "#7F93C4")],
            azory=[(0, "#0A1F4C"), (.5, "#1F5E9A"), (1, "#7CC4DC")], tallinn=[(0, "#0B1540"), (.35, "#1E3F8A"), (.55, "#2FA09A"), (.7, "#6A5FC0"), (1, "#B9B4EC")], mexiko=[(0, "#2A0F4A"), (.4, "#8E2A78"), (.62, "#F2614A"), (1, "#FFC45A")])
ROL = {a: Roleta(a, NEBE[b], c, *d) for a, b, c, d in (
    ("noc", "noc", z_noc, ("2027", "0:00", RUZ, ZLT, .46)), ("kiribati", "trop", z_kiribati, ("KIRIBATI", "11:00", TYR, ZLT)), ("samoa", "samoa", z_samoa, ("SAMOA", "12:00", ZLT, RUZ, .42)),
    ("tokio", "tokio", z_tokio, ("TOKIO", "16:00", RUZ, MODR, .42)), ("dubaj", "dubaj", z_dubaj, ("DUBAJ", "21:00", ZLT, TYR, .42)), ("tallinn", "tallinn", z_tallinn, ("TALLINN", "23:00", MODR, ZLT, .38)),
    ("londyn", "londyn", z_londyn, ("LONDÝN", "1:00", RUZ, MODR, .38)), ("azory", "azory", z_azory, ("AZORY", "2:00", TYR, ORAN, .42)), ("mexiko", "mexiko", z_mexiko, ("MEXIKO", "7:00", RUZ, ZLT, .40)))}
TRUHLIK = Obj("B_truhlik").box((0, RY - .03, STR - .06), (RW + .5, .34, .14), DR2).done(.01)      # krabice u stropu, ze které rolety padají


def pad(t, t0, dl=.30):
    """Pád rolety: volný pád a dva odskoky na provaze."""
    u = (t - t0) / dl
    if u <= 0:
        return 0.
    if u < 1:
        return u * u
    v = t - t0 - dl
    return 1 - .055 * math.exp(-9 * v) * abs(math.sin(v * 17))


# ============================================================================ disko koule = zeměkoule
SOUSE = np.unpackbits(np.load(f"{HERE}/silvestr_textury/souse.npy"))[:180 * 360].reshape(180, 360)
KOR = .40


def _glob(g):
    M1 = [mat(f"g_more{i}", c, .10, em=e, metal=1.) for i, (c, e) in enumerate((("#2E6FD0", .10), ("#5FA6F2", .18), ("#1F4FA8", .06), ("#BFE0FF", .34)))]
    S1 = [mat(f"g_sous{i}", c, .12, em=e, metal=1.) for i, (c, e) in enumerate((("#F2B02E", .30), ("#FFD36A", .55), ("#D98E1C", .22)))]
    g.ball((0, 0, 0), (KOR * .965,) * 3, mat("g_jadro", "#10142A", .4), 3)
    q = random.Random(4)
    N_ = 26
    for i in range(N_):
        la0, la1 = -90 + 180 * i / N_, -90 + 180 * (i + 1) / N_
        lm = (la0 + la1) / 2
        n = max(5, round(2 * N_ * math.cos(rad(lm))))
        for j in range(n):
            lo0, lo1 = -180 + 360 * j / n, -180 + 360 * (j + 1) / n
            a, b = SOUSE[max(0, int(la0 + 90)):int(math.ceil(la1 + 90)), int(lo0 + 180):max(int(lo0 + 180) + 1, int(lo1 + 180))], .86
            r_ = KOR * (1 + q.uniform(-.004, .004))
            dl, ds = (lo1 - lo0) / 2 * b, (la1 - la0) / 2 * b
            P = []
            for sa, so in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
                x, y = rad(lm + sa * ds), rad((lo0 + lo1) / 2 + so * dl)
                P.append(V((math.cos(x) * math.sin(y), -math.cos(x) * math.cos(y), math.sin(x))) * r_)
            c = sum(P, V()) / 4
            nk = Matrix.Rotation(rad(q.uniform(-3, 3)), 3, V((q.random(), q.random(), q.random())).normalized())
            zem = a.mean() > .42
            g.poly([c + nk @ (p - c) for p in P], (S1 if zem else M1)[q.randrange(3 if zem else 4)])


GLOB = novy((lambda g: (_glob(g), g.done())[1])(Obj("G_glob")))
GLOB_Z = novy(Obj("G_zaves").cyl((0, 0, KOR), (0, 0, KOR + .07), .05, .035, ZLA, 10).cyl((0, 0, KOR + .05), (0, 0, KOR + 1.6), .007, .007, CHR, 5).done())
PULN, S_PULN = neon("G_pulnoc", [_arc(0, 0, 1, 1, -84, 84, 30)], KOR * 1.10, RUZ, .009, 2.2)      # čára půlnoci: oblouk poledníku, pod kterým se koule točí
novy(PULN)
GLOB_D = [deska(f"D_glob{i}", c, s, b, e) for i, (c, s, b, e) in enumerate((((-2.2, -3.6, 1.0), (.9, .9, .9), RUZ, 9), ((2.3, -3.2, 2.0), (.8, .8, 1.2), MODR, 9), ((.2, -4.6, 3.2), (1.0, .4, .4), "#FFF0C8", 14), ((-1.6, -2.2, 3.4), (.6, .6, .2), ZLT, 12), ((1.0, -5.0, .8), (1.2, .2, .5), TYR, 6)))]
GLOB_DO = [novy(O[f"D_glob{i}"]) for i in range(5)]


def disko(jm):
    """Světlo disko koule: bodová lampa, jejíž paprsky procházejí mřížkou zrcátek; vrací (lampa, vstup otočení)."""
    o = lampa(jm, "POINT", (0, 0, 0), (0, 0, 0), 0, "#FFFFFF", shadow_soft_size=.01)
    o.data.use_nodes = True
    nt = o.data.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    tc, mp, vo, mr, hs = (nt.nodes.new("ShaderNode" + x) for x in ("TexCoord", "Mapping", "TexVoronoi", "MapRange", "HueSaturation"))
    vo.inputs["Scale"].default_value, mr.interpolation_type = 5.2, "SMOOTHSTEP"
    for i, v in ((1, .20), (2, .13), (3, 0.), (4, 9.)):
        mr.inputs[i].default_value = v
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 1.2, 1.6
    for a, b in ((tc.outputs["Normal"], mp.inputs["Vector"]), (mp.outputs[0], vo.inputs["Vector"]), (vo.outputs["Distance"], mr.inputs[0]), (mr.outputs[0], em.inputs["Strength"]), (vo.outputs["Color"], hs.inputs["Color"]), (hs.outputs[0], em.inputs[0])):
        nt.links.new(a, b)
    return o, mp.inputs["Rotation"]


L_DISKO, DISKO_R = disko("L_disko")


def glob(t, kde, ot, sila=0., z=1.):
    """Koule na závěsu; ot = natočení (délka, která je právě vepředu), sila = energie odlesků po pokoji."""
    GLOB.matrix_world = T(*kde) @ R4(-ot) @ Rx(14).to_4x4() @ zv(z)
    GLOB_Z.matrix_world = T(*kde) @ zv(z)
    PULN.matrix_world = T(*kde) @ Rz(-90).to_4x4() @ zv(z)
    L_DISKO.location, L_DISKO.data.energy = kde, sila
    DISKO_R.default_value = (.24, 0, rad(-ot) * .5)
    return [GLOB, GLOB_Z, PULN] + GLOB_DO


# ============================================================================ byt převlečený na Silvestra: město níž, ať je vidět nebe; strop a stěny do půlnoční modré
for o in [O["M_mesto"], *VYV]:
    o.location.z -= 9.5
_st = O["B_steny"]
_st.data.materials.append(mat("s_strop", "#262B5E", .8)), _st.data.materials.append(povrch(mat("s_zed", "#233066"), 26, barva=.07, relief=.15))
for f in _st.data.polygons:
    f.material_index = len(_st.data.materials) - (2 if f.center.z > STR - .2 and abs(f.normal.z) > .5 else 1)
bsdf(LEDP).inputs["Emission Color"].default_value, bsdf(LEDP).inputs["Emission Strength"].default_value = srgb("#FFB23E"), 1.5
SLUNCE = novy(Obj("M_slunce").ball((-7.5, 60, 13.5), (3.4,) * 3, mat("m_slunce", "#FFE9A8", em=5.), 3).done())
_g = Obj("M_mraky")
for x, z, v in ((4.5, 12.5, 1.), (-14, 17, 1.2), (12, 18.5, 1.3), (-2, 20, .8)):
    for dx, dz, r_ in ((0, 0, 1.5), (-1.7, -.35, 1.1), (1.6, -.3, 1.2), (.6, .7, 1.0)):
        _g.ball((x + dx * v, 58, z + dz * v), (r_ * v, .5, r_ * .72 * v), mat("m_mrak", "#FFFFFF", em=.85), 1)
MRAKY = novy(_g.done())
for o in (SLUNCE, MRAKY):
    o.visible_shadow = o.visible_diffuse = False

# ============================================================================ město ve dne
OBL_R = next(n for n in O["M_obloha"].data.materials[0].node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
OBL_N = [tuple(e.color) for e in OBL_R]
OBL_D = [srgb(c) for c in ("#FFE9CF", "#BFE0FA", "#86C2F4", "#4E97E0")]
VEZE = [(m, tuple(bsdf(m).inputs["Emission Color"].default_value)) for m in bpy.data.materials if m.name.startswith("m_vez")]
OKN_N = [(m, bsdf(m).inputs["Emission Strength"].default_value) for m in OKNA + [OKNO_T]]
SNH_N = bsdf(SNH).inputs["Emission Strength"].default_value


def den(u):
    """0 = noc nad městem, 1 = jasné zimní dopoledne."""
    for e, a, b in zip(OBL_R, OBL_N, OBL_D):
        e.color = [x + (y - x) * u for x, y in zip(a, b)]
    for i, (m, a) in enumerate(VEZE):
        b = srgb(("#E7C9A4", "#D5B79C", "#C9C3C4", "#BCC8DA", "#C3D4EA", "#CFE0F2", "#D9E8F6")[int(m.name.split(".")[0][-1]) % 7])
        bsdf(m).inputs["Emission Color"].default_value = [x + (y - x) * u for x, y in zip(a, b)]
        bsdf(m).inputs["Emission Strength"].default_value = .75 + .20 * u
    for m, v in OKN_N:
        bsdf(m).inputs["Emission Strength"].default_value = v * (1 - .7 * u)
    bsdf(SNH).inputs["Emission Strength"].default_value = SNH_N + .75 * u


# ============================================================================ světla: každé patří k něčemu vidět (roleta, stromek, disko koule, ohňostroj, lampička, okno)
L_ROL = lampa("L_rol", "AREA", (0, RY - .55, 2.35), (0, -1.6, .8), 0, "#FFFFFF", size=2.6)      # září rolety do pokoje (protisvětlo)
L_DEN = lampa("L_den", "AREA", (.6, YG - .10, 2.0), (0, -1.8, .5), 0, "#FFF1DA", size=3.0)
L_BOD = lampa("L_bod", "POINT", (0, 0, 1), (0, 0, 0), 0, "#FFC070", shadow_soft_size=.10)
L_KLIC2 = lampa("L_klic2", "AREA", (1.9, -4.3, 2.5), (.3, -.6, .8), 0, "#FFC890", size=1.0)
for l in (L_ROL, L_DEN, L_KLIC2):
    l.visible_glossy = False
SVETLA += [L_ROL, L_DEN, L_BOD, L_KLIC2, RODI, L_DISKO]


def svetla(rol=None, **kw):
    """Osvětlení záběru; rol = roleta, jejíž barvou svítí protisvětlo; kw = energie podle jmen světel."""
    E = dict(KLIC=120, KLIC2=60, VYPLN=26, STROM=14, STROP=26, ROL=75)
    E.update(kw)
    for o in SVETLA:
        o.data.energy = float(E.get(o.name.split(".")[0][2:].upper(), 0))
    if rol:
        a, b = srgb(rol.b1), srgb(rol.b2)
        L_ROL.data.color = [.35 + .65 * (x * .6 + y * .4) for x, y in zip(a[:3], b[:3])]


def bod_svetlo(poz, e, barva="#FFC070"):
    L_BOD.location, L_BOD.data.energy, L_BOD.data.color = poz, e, srgb(barva)[:3]


# ============================================================================ co je kdy vidět
STALE = [o for o in BYT + [TRUHLIK] if o.name.split("_")[0] in ("B", "M") and o.name.split(".")[0] not in ("M_cedule", "B_obrazky")]
STALE += [o for o in sc.objects if o.type in ("MESH", "CURVE") and o.name.split("_")[0] == "O" and o.name.split(".")[0] in ("O_strom", "O_ozdoby", "O_svetylka", "O_darky")]
for o in sc.objects:                                           # vše ostatní z minulých filmů pryč
    if o.type in ("MESH", "CURVE", "FONT") and o not in STALE and o not in VSECH:
        o.hide_render = True
VSECH += STALE
LIDE = {JP: [JP.body, JP.face], JS: [JS.body, JS.face], MP: [MP.body, MP.face], MS: [MS.body, MS.face], K: [K.body, K.face, O["Kubmod_licka"]], A: [A.body, A.face]}
for L_ in LIDE.values():
    VSECH += L_


def scena(herci, rek=(), bez=()):
    """Zapne byt, herce a rekvizity; bez = začátky jmen kusů bytu, které v záběru překážejí."""
    VIDET.clear()
    VIDET.update(o for o in STALE if not any(o.name.startswith(n) for n in bez))
    for h_ in herci:
        VIDET.update(LIDE[h_])
    ukaz(rek)
    for o in VSECH:
        if o not in VIDET:
            o.hide_render = True
        elif o.hide_render:
            o.hide_render = False


def ukaz(L_):                                                  # noqa: F811 – přidá věci do rozběhnutého záběru
    for o in L_:
        o = getattr(o, "o", o)
        VIDET.add(o)
        o.hide_render = False


def okoli(t, u=0.):
    """Co žije pořád: sníh za oknem, denní doba (u = 1 dopoledne)."""
    snezi(t)
    den(u)
    SLUNCE.hide_render = MRAKY.hide_render = u < .5
    KAUST_W.default_value = t * .35


for o in (JISK, *KONF, SNIH, SNIH_N):
    o = getattr(o, "o", o)
    if o not in VSECH:
        VSECH.append(o)
STALE += [SNIH.o, SNIH_N.o]

if __name__ == "__main__":                                     # zkušební pohledy: jména rolet, „glob“, „palba“, „den“
    argv = sys.argv[sys.argv.index("--") + 1:]
    r.resolution_percentage, sc.cycles.samples = 34, 2
    os.makedirs(os.environ["POSTEL_OUT"], exist_ok=True)
    for co in argv:
        t = 1.35
        okoli(t, float(co == "den"))
        kamera((0, -4.6, 1.45), (0, .5, 1.62), 46)
        if co in ROL:
            R_ = ROL[co]
            scena((), R_.set(1., t=t), bez=("O_",))
            ukaz(R_.ohne(t, 0.))
            svetla(R_)
        elif co == "glob":
            scena((), ROL["noc"].set(1., t=t))
            ukaz(glob(t, (0, -1.6, 2.35), 15, 240.))
            svetla(ROL["noc"], KLIC=30, KLIC2=0, VYPLN=8, STROP=4, ROL=60)
            L_DISKO.data.energy = 260
            kamera((0, -4.1, 1.35), (0, -1.6, 2.1), 46)
        elif co == "palba":
            scena(())
            svetla(KLIC=0, KLIC2=0, VYPLN=6, STROP=0, ROL=0, STROM=8, MESTO=40)
            ukaz(palba(2., [(1.0, 0, 6.4, 3.6, "#FFD36A", ROK27), (1.55, -4.5, 7., 3.2, RUZ, "p"), (1.25, 4.6, 6.5, 3.4, MODR, "p"), (.7, 0., 4.5, 3.2, ZLT, "v"), (1.75, 2.0, 9.0, 2.2, TYR, "k"), (2.3, -2, 9, 3, RUZ, "p")]))
            kamera((0, -3.3, 1.5), (0, 2.6, 2.35), 56)
        else:
            scena(())
            svetla(KLIC=60, KLIC2=0, VYPLN=40, STROP=0, ROL=0, DEN=420, STROM=0)
        r.filepath = f"{os.environ['POSTEL_OUT']}/svet_{co}.png"
        bpy.ops.render.render(write_still=True)
