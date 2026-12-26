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
from silvestr_krajiny import *          # noqa: E402,F403 – papírové krajiny na roletách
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
        kw = dict(cile=druh, dol=2.8, g=.04, ocas=.12, tl=.032) if not isinstance(druh, str) else dict(p=dict(dol=1.8), v=dict(dol=2.5, g=.30, ocas=.62, tl=.011), k=dict(cile=KRUHY, dol=1.7, tl=.010, ocas=.10))[druh]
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
RY, ZTOP = YG - .32, 3.44                                      # poloha před oknem, strop
SOUHV = (((-1.62, -.56), (-1.54, -.47), (-1.46, -.52), (-1.40, -.63), (-1.42, -.78), (-1.28, -.82), (-1.23, -.68)), ((1.20, -.80), (1.29, -.66), (1.39, -.79), (1.48, -.62), (1.60, -.74)))      # Velký vůz a Kasiopeja


class Roleta:
    """Světelný box s vrstvenou krajinou, zlatým rámem, běžícími žárovkami a neonem; u = 0 srolovaná nad stropem, 1 stažená."""
    def __init__(self, jm, nebe, stav, nadpis, cas, b1, b2, v1=.36):
        g = Obj("Z_" + jm)
        n, q = 20, random.Random(jm)
        for i in range(n):                                     # nebe z papírových pruhů, okraj do vlnek, na hraně střihu světlo
            c = michej(nebe, i / (n - 1))
            m, ml = P_(c, .62), P_(mich(c, "#FFF4DC", .16), .70)
            z0, z1, f, k_ = -RH * i / n, -RH * (i + 1) / n, q.uniform(1.6, 2.6), q.uniform(0, 6)
            B = [(-RW / 2 + RW * j / 40, z1 - .030 * math.sin(f * (-RW / 2 + RW * j / 40) + k_) - .016 * abs(math.sin(7 * RW * j / 40 + k_))) for j in range(41)]
            y = -.0010 * (n - i)
            g.poly([(RW / 2, y, z0 + (.5 if i == 0 else .06)), (-RW / 2, y, z0 + (.5 if i == 0 else .06))] + [(x, y, z) for x, z in B], m)
            for (a, b), (c_, d) in zip(B, B[1:]):
                g.poly([(a, y - .0004, b), (c_, y - .0004, d), (c_, y - .0004, d + .007), (a, y - .0004, b + .007)], ml)
        for i in range(90):                                    # hvězdičky: cípaté zlaté, žárovičky a drobný prach
            x, z = q.uniform(-1.68, 1.68), -.03 - 1.30 * q.random() ** 1.3
            if i % 3 or (abs(x) < 1.22 and -1.0 < z):          # za nápisem jen drobný prach, ať se dobře čte
                kotouc(g, x, -.0235, z, q.uniform(.004, .008), P_("#FFF1C4", .9), 6)
            else:
                hvezda(g, *((.030, .008) if i % 2 else (.052, .012)), .003, ZLP if i % 2 else ZAR_Z, T(x, -.026, z), 4)
        for S_ in SOUHV:                                       # souhvězdí spojená zlatou nitkou
            for (a, b), (c, d) in zip(S_, S_[1:]):
                e = V((c - a, 0, d - b)).normalized() * .024
                g.cyl((a + e.x, -.024, b + e.z), (c - e.x, -.024, d - e.z), .0022, .0022, ZLP, 3)
            for a, b in S_:
                hvezda(g, .026, .010, .004, ZAR_Z, T(a, -.027, b), 5)
        self.zive = stav(g)
        for sg in (-1, 1):                                     # rám: zlatý profil, tmavá drážka, vnitřní lišta, rohové vějíře a běžící žárovky
            g.box((sg * RW / 2, -.030, -RH / 2 + .25), (.050, .090, RH + .5), ZLP).box((sg * (RW / 2 - .048), -.040, -RH / 2 + .25), (.046, .050, RH + .5), P_("#1A1440", .12)).box((sg * (RW / 2 - .078), -.046, -RH / 2 + .25), (.014, .062, RH + .5), ZLP)
            for i in range(28):
                g.ball((sg * (RW / 2 - .048), -.070, -.06 - i * .105), (.017,) * 3, (ZAR_Z, ZAR_Z2)[i % 2], 1)
            for j, (r_, c) in enumerate(((.30, ZLP), (.27, P_("#2A1E5E", .30)), (.21, ZLP), (.185, P_("#3B2A80", .34)), (.12, ZLP), (.095, P_("#FF9A5C", .8)))):
                x0, z0 = sg * (RW / 2 - .085), -RH + .02
                g.poly([(x0, -.350 - .002 * j, z0)] + [(x0 - sg * r_ * math.cos(math.pi / 2 * a / 8), -.350 - .002 * j, z0 + r_ * math.sin(math.pi / 2 * a / 8)) for a in range(9)], c)
            for a in range(1, 8):
                b = math.pi / 2 * a / 8
                g.cyl((sg * (RW / 2 - .085) - sg * .12 * math.cos(b), -.364, -RH + .02 + .12 * math.sin(b)), (sg * (RW / 2 - .085) - sg * .27 * math.cos(b), -.364, -RH + .02 + .27 * math.sin(b)), .0035, .0035, ZLP, 3)
        g.box((0, -.20, -RH - .005), (RW + .04, .37, .030), ZLP).box((0, -.392, -RH - .012), (RW + .04, .020, .062), DR2)
        for i in range(34):
            g.ball((-1.70 + .103 * i, -.408, -RH - .012), (.015,) * 3, (ZAR_Z, ZAR_Z2)[i % 2], 1)
        g.cyl((-RW / 2 - .10, -.20, -RH - .055), (RW / 2 + .10, -.20, -RH - .055), .040, .040, DR2, 9)
        for sg in (-1, 1):
            g.ball((sg * (RW / 2 + .13), -.20, -RH - .055), (.06,) * 3, ZLP, 1)
        self.o = novy(g.done())
        self.o.visible_shadow = True
        self.o.visible_diffuse = False
        (a, sa), (b, sb) = neon(f"Z_{jm}_n", tahy(nadpis), v1, b1, .023, 1.9, .16), neon(f"Z_{jm}_c", tahy(cas), .30, b2, .021, 1.9, .16)
        novy(a, b)
        self.neony, self.v1 = [(a, sa, -.235 - v1), (b, sb, -.345 - v1 - .30)], v1
        self.z = zare(f"Z_{jm}_zar", b1, .16, .5)
        novy(self.z[0])
        self.b1, self.b2 = b1, b2

    def set(self, u, jas=1., x=0., y=RY, nakl=0., t=0., svit=True):
        """svit=False: jen krajina bez neonu (když by nápis překážel nebo se kryl s vedlejší roletou)."""
        z = ZTOP + (1 - u) * (RH + .25)
        X = T(x, y, z) @ Ry(nakl).to_4x4()
        self.X, self.o.matrix_world = X, X
        for m, f_ in ((ZAR_Z, 0), (ZAR_Z2, math.pi)):          # žárovky se střídají
            bsdf(m).inputs["Emission Strength"].default_value = 2.0 + 1.6 * math.sin(t * 9 + f_)
        L_ = [self.o] + [o for f_ in self.zive for o in f_(t, X)]
        if not svit:
            return L_
        for o, s_, zz in self.neony:
            o.matrix_world = X @ T(0, -.37, zz)
            s_.default_value = .03 + 1.9 * jas * (1 + .05 * math.sin(t * 31))
        self.z[0].matrix_world = X @ T(0, -.33, -.52) @ zv(1.7, 1, .72)
        self.z[1].default_value = .20 * jas
        return L_ + [self.z[0]] + [o for o, *_ in self.neony]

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
    ("noc", "noc", KRAJINY["noc"], ("2027", "0:00", RUZ, ZLT, .46)), ("kiribati", "trop", KRAJINY["kiribati"], ("KIRIBATI", "11:00", TYR, ZLT)), ("samoa", "samoa", KRAJINY["samoa"], ("SAMOA", "12:00", ZLT, RUZ, .42)),
    ("tokio", "tokio", KRAJINY["tokio"], ("TOKIO", "16:00", RUZ, MODR, .42)), ("dubaj", "dubaj", KRAJINY["dubaj"], ("DUBAJ", "21:00", ZLT, TYR, .42)), ("tallinn", "tallinn", KRAJINY["tallinn"], ("TALLINN", "23:00", MODR, ZLT, .38)),
    ("londyn", "londyn", KRAJINY["londyn"], ("LONDÝN", "1:00", RUZ, MODR, .38)), ("azory", "azory", KRAJINY["azory"], ("AZORY", "2:00", TYR, ORAN, .42)), ("mexiko", "mexiko", KRAJINY["mexiko"], ("MEXIKO", "7:00", RUZ, ZLT, .40)))}
# krabice u stropu, ze které rolety padají: sametově modrá světelná tabule s přáním
_g = Obj("B_truhlik").box((0, RY - .20, STR - .03), (RW + .5, .62, .06), DR2).box((0, RY - .50, 3.395), (RW + .5, .035, .21), P_("#1E2A7A", .24))
for z_ in (3.290, 3.496):
    _g.box((0, RY - .512, z_), (RW + .5, .050, .016), ZLP)
for i in range(38):
    for z_ in (3.311, 3.476):
        _g.ball((-1.94 + .105 * i, RY - .530, z_), (.0135,) * 3, (ZAR_Z, ZAR_Z2)[i % 2], 1)
for sg in (-1, 1):
    hvezda(_g, .075, .030, .012, ZLP, T(sg * 1.36, RY - .530, 3.393)), hvezda(_g, .050, .020, .010, ZLP, T(sg * 1.56, RY - .530, 3.393)), hvezda(_g, .034, .014, .010, ZLP, T(sg * 1.71, RY - .530, 3.393))
TRUHLIK = _g.done()
PRANI = [napis(f"B_prani{i}", x_, .170, (x, RY - .522, 3.388), P_("#FFD36A", 1.5)) for i, (x_, x) in enumerate((("ŠŤASTNÝ", -.565), ("NOVÝ ROK", .600)))]      # mezerou mezi slovy vede trám
# světýlka na šňůrách vedou pohled po trámech k oknu, mezi nimi visí papírové koule a hvězdy
_g = Obj("B_svetylka")
_b = [mat(f"s_zar{i}", c, .4, em=2.6) for i, c in enumerate(("#FFD79A", "#FFB45A", "#FFE9C4"))]
for m in _b:
    m.cycles.emission_sampling = "NONE"
for j, x in enumerate((-2.1, -1.26, -.42, .42, 1.26, 2.1)):
    for k_ in range(4):
        a, b = V((x, 1.15 - 1.15 * k_, 3.40)), V((x + .10 * (-1) ** (j + k_), 1.15 - 1.15 * (k_ + 1), 3.40))
        p_ = lambda u: a + (b - a) * u - V((0, 0, .62 * u * (1 - u)))
        for i in range(10):
            _g.cyl(p_(i / 10), p_((i + 1) / 10), .0045, .0045, DR2, 3)
        for i in range(8):
            c = p_((i + .5) / 8)
            _g.cyl(c, c - V((0, 0, .030)), .011, .011, P_("#241F3C", .1), 5).ball(c - V((0, 0, .052)), (.022, .022, .028), _b[(i + j + k_) % 3], 1)
SVETYLKA = _g.done()
_g = Obj("B_lampiony")
for i, (x, y, z_, r_, c) in enumerate(((-1.50, .95, 3.05, .19, "#F0357F"), (-1.02, .10, 3.18, .125, "#F2B63C"), (1.52, .85, 3.06, .19, "#1FA7B8"), (1.06, .0, 3.17, .130, "#7A55E8"), (-.86, -.85, 3.27, .105, "#2E7BE8"), (.86, -.90, 3.27, .105, "#F0357F"), (-1.95, .2, 2.96, .16, "#1FA7B8"), (1.98, .25, 2.98, .16, "#F2B63C"))):
    n = 18                                                     # papírová koule skládaná z plátků
    m1, m2 = P_(c, .50), P_(mich(c, "#1A1040", .35), .36)
    P = [(r_ * math.sin(math.pi * a / 9) + .004, -r_ * math.cos(math.pi * a / 9)) for a in range(10)]
    for a in range(n):
        for (r0, h0), (r1, h1) in zip(P, P[1:]):
            f = [2 * math.pi * (a + d_) / n for d_ in (0, .5, 1)]
            q_ = [[(x + r3 * k_ * math.cos(b), y + r3 * k_ * math.sin(b), z_ + h3) for b, k_ in zip(f, (.86, 1., .86))] for r3, h3 in ((r0, h0), (r1, h1))]
            _g.poly([q_[0][0], q_[0][1], q_[1][1], q_[1][0]], m1).poly([q_[0][1], q_[0][2], q_[1][2], q_[1][1]], m2)
    _g.cyl((x, y, z_ + r_), (x, y, STR), .004, .004, ZLP, 4).cyl((x, y, z_ + r_ - .01), (x, y, z_ + r_ + .02), .022, .016, ZLP, 8)
    for a in range(7):                                         # střapec
        _g.cyl((x, y, z_ - r_), (x + .020 * math.cos(a * .9), y + .020 * math.sin(a * .9), z_ - r_ - .11), .004, .003, ZLP, 3)
for x, y, z_, r_ in ((-.30, .35, 3.24, .13), (.34, .30, 3.23, .13), (0., -.75, 3.30, .11), (-1.45, -.55, 3.20, .13), (1.48, -.6, 3.20, .13)):      # svítící hvězdy
    for i in range(4):
        hvezda(_g, r_, r_ * .40, r_ * .22, P_(("#FFE08A", "#FFC43A")[i % 2], .95), T(x, y, z_) @ Rz(45 * i).to_4x4(), 6)
    _g.cyl((x, y, z_ + r_), (x, y, STR), .003, .003, ZLP, 3)
LAMPIONY = _g.done()
for o in (TRUHLIK, *PRANI, SVETYLKA, LAMPIONY):
    o.visible_diffuse = False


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


# ============================================================================ byt převlečený na Silvestra: strop a stěny do půlnoční modré
M_PRAHA = praha()                                              # místo paneláků zasněžené Staré Město a Hradčany
_st = O["B_steny"]
_st.data.materials.append(mat("s_strop", "#262B5E", .8)), _st.data.materials.append(povrch(mat("s_zed", "#233066"), 26, barva=.07, relief=.15))
for f in _st.data.polygons:
    f.material_index = len(_st.data.materials) - (2 if f.center.z > STR - .2 and abs(f.normal.z) > .5 else 1)
bsdf(LEDP).inputs["Base Color"].default_value = srgb("#1E1840")
bsdf(LEDP).inputs["Emission Color"].default_value, bsdf(LEDP).inputs["Emission Strength"].default_value = srgb("#8A4FD8"), .30      # pásky ve stropě jen tlumeně, hlavní jsou světýlka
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
    for m, (a, b, c, d) in VENKU.items():
        bsdf(m).inputs["Emission Color"].default_value, bsdf(m).inputs["Emission Strength"].default_value = [x + (y - x) * u for x, y in zip(a, b)], c + (d - c) * u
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
STALE = [o for o in BYT if o.name.split("_")[0] in ("B", "M") and o.name.split(".")[0] not in ("M_cedule", "B_obrazky", "M_mesto", "M_vyvesni")] + [TRUHLIK, *PRANI, SVETYLKA, LAMPIONY, M_PRAHA, *KOURI]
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
    snezi(t), kouri_se(t)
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
