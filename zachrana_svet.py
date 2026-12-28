"""Scény filmu „Zachránil ho dvakrát“ po osmi krocích: 1 tvary 2 barvy 3 textury 4 materiály 5 světlo 6 mlha 7 sněžení (8 dokončení je v zachrana_titulky.py).
Stavba:  blender -b --factory-startup -P zachrana_svet.py -- postav      → zachrana_out/svet.blend (scény se pak jen načítají)
Osy: x vpravo, y dozadu, z nahoru; hlavní dění je kolem počátku."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: F401,F403
from zachrana_hlina import Dily, Hlina, body_na_siti, d_elip, d_kuzel, koule_sit, mrizka_sit, normaly, nrm, praminky, smin, trubka_sit, vyhlad
from zachrana_muz import lin

F = np.float32
SVET_B = HERE + "/zachrana_out/svet.blend"
RN = np.random.default_rng(21)

# ============================================================================ šum
_rt = np.random.default_rng(3)
_T = np.concatenate([_rt.permutation(256)] * 2)
_G = _rt.normal(size=(256, 3)).astype(F)
_G /= np.linalg.norm(_G, axis=1, keepdims=True)


def sum3(p, sem=0):
    """Hladký šum −1…1 v bodech p (… × 3)."""
    p = np.asarray(p, F)
    i = np.floor(p).astype(np.int32)
    f = p - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    v = 0
    for dx in (0, 1):
        hx = _T[(i[..., 0] + dx + sem * 17) & 255]
        wx = u[..., 0] if dx else 1 - u[..., 0]
        for dy in (0, 1):
            hy = _T[(hx + i[..., 1] + dy) & 255]
            wy = wx * (u[..., 1] if dy else 1 - u[..., 1])
            for dz in (0, 1):
                g = _G[_T[(hy + i[..., 2] + dz) & 255]]
                v = v + wy * (u[..., 2] if dz else 1 - u[..., 2]) * (g[..., 0] * (f[..., 0] - dx) + g[..., 1] * (f[..., 1] - dy) + g[..., 2] * (f[..., 2] - dz))
    return v * 1.7


def fbm(p, okt=4, sem=0, k_=.5):
    p = np.asarray(p, F)
    return sum(k_ ** i * sum3(p * 2 ** i + 7.3 * i, sem + i) for i in range(okt))


def xy(x, y, m, z=.5):
    return np.stack((np.asarray(x) / m, np.asarray(y) / m, np.full(np.shape(x), z)), -1)


# ============================================================================ 6 mlha: společná skupina pro všechny materiály světa
def skupina_mlhy():
    g = bpy.data.node_groups.new("ZMlha", "ShaderNodeTree")
    for io in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Shader", in_out=io, socket_type="NodeSocketShader")
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(g.nodes.new("ShaderNode" + t))
    gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    cd, dv, po, ne, ex, om, si, lp, m2, em, ms = N("CameraData"), N("Math", operation="DIVIDE"), N("Math", operation="POWER"), N("Math", operation="MULTIPLY"), N("Math", operation="EXPONENT"), N("Math", operation="SUBTRACT"), N("Math", operation="MULTIPLY"), N("LightPath"), N("Math", operation="MULTIPLY"), N("Emission"), N("MixShader")
    dv.name, em.name, si.name = "dosah", "svit", "sila"
    dv.inputs[1].default_value, po.inputs[1].default_value, ne.inputs[1].default_value, om.inputs[0].default_value, si.inputs[1].default_value = 30., 2.0, -1., 1., 1.
    L_ = g.links.new
    L_(cd.outputs["View Distance"], dv.inputs[0]), L_(dv.outputs[0], po.inputs[0]), L_(po.outputs[0], ne.inputs[0]), L_(ne.outputs[0], ex.inputs[0]), L_(ex.outputs[0], om.inputs[1])
    L_(om.outputs[0], si.inputs[0]), L_(si.outputs[0], m2.inputs[0]), L_(lp.outputs["Is Camera Ray"], m2.inputs[1]), L_(m2.outputs[0], ms.inputs[0]), L_(gi.outputs[0], ms.inputs[1]), L_(em.outputs[0], ms.inputs[2]), L_(ms.outputs[0], go.inputs[0])
    return g


def zamlz(m):
    """Zapojí mlhu před výstup materiálu (jednou)."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if out.inputs[0].links and out.inputs[0].links[0].from_node.type != "GROUP":
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = bpy.data.node_groups["ZMlha"]
        nt.links.new(out.inputs[0].links[0].from_socket, g.inputs[0]), nt.links.new(g.outputs[0], out.inputs[0])
    return m


# ============================================================================ 2–4 barvy, textury, materiály
class Uzly:
    """Zkratky pro stavbu materiálu."""
    def __init__(self, jm, drs=.8, kov=0., spec=.4):
        self.m = bpy.data.materials.new(jm)
        self.m.use_nodes = True
        self.N, self.L = self.m.node_tree.nodes, self.m.node_tree.links
        self.b = next(n for n in self.N if n.type == "BSDF_PRINCIPLED")
        self.b.inputs["Roughness"].default_value, self.b.inputs["Metallic"].default_value, self.b.inputs["Specular IOR Level"].default_value = drs, kov, spec

    def dej(self, s, q):
        if isinstance(q, bpy.types.NodeSocket):
            self.L.new(q, s)
        else:
            s.default_value = q

    def mat(self, op, a, b_=0., c=0.):
        n = self.N.new("ShaderNodeMath")
        n.operation = op
        for s, q in zip(n.inputs, (a, b_, c)):
            self.dej(s, q)
        return n.outputs[0]

    def mix(self, f, a, c):
        n = self.N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for s, q in zip((n.inputs[0], n.inputs[6], n.inputs[7]), (f, a, c)):
            self.dej(s, (*lin(q), 1) if isinstance(q, str) else q)
        return n.outputs[2]

    def krok(self, q, a, b_, c=0., d=1.):
        n = self.N.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        for s, v in zip(n.inputs, (q, a, b_, c, d)):
            self.dej(s, v)
        return n.outputs[0]

    def sum(self, mer, det=2, kde="Object", tah=(1, 1, 1), typ="Noise", drs=.5):
        t = self.N.new("ShaderNodeTexCoord")
        mp = self.N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = tah
        if kde == "Pozice":
            t = self.N.new("ShaderNodeNewGeometry")
        self.L.new(t.outputs["Position" if kde == "Pozice" else kde], mp.inputs[0])
        n = self.N.new("ShaderNodeTex" + typ)
        n.inputs["Scale"].default_value = mer
        if typ == "Noise":
            n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = det, drs
        self.L.new(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    def at(self, jm, typ="GEOMETRY"):
        n = self.N.new("ShaderNodeAttribute")
        n.attribute_name, n.attribute_type = jm, typ
        return n.outputs

    def nz(self):
        g, s = self.N.new("ShaderNodeNewGeometry"), self.N.new("ShaderNodeSeparateXYZ")
        self.L.new(g.outputs["Normal"], s.inputs[0])
        return s.outputs[2]

    def hrbol(self, vys, sila=.5, dal=.01):
        n = self.N.new("ShaderNodeBump")
        n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = sila, dal
        self.L.new(vys, n.inputs["Height"])
        self.L.new(n.outputs[0], self.b.inputs["Normal"])
        return self

    def barva(self, c):
        self.dej(self.b.inputs["Base Color"], (*lin(c), 1) if isinstance(c, str) else c)
        return self

    def hotovo(self, mlha=True):
        return zamlz(self.m) if mlha else self.m


def materialy_sveta():
    M = {}
    # sníh: zrnitý, s měkkými hrbolky a modrým hloubkovým tónem
    for jm, c1, c2, sila in (("Z_snih", "#F4F8FF", "#DCE8FA", .55), ("Z_snih_rez", "#EAF3FF", "#CDE1FA", .40), ("Z_snih_tm", "#D8E6FA", "#9DBDE8", .60)):
        u = Uzly(jm, .72, spec=.30)
        zr, hr = u.sum(150, 2, "Pozice", drs=.7), u.sum(9, 3, "Pozice")
        u.barva(u.mix(u.krok(u.sum(1.6, 2, "Pozice"), .25, .80), c1, c2))
        u.hrbol(u.mat("ADD", u.mat("MULTIPLY", zr, .16), hr), sila, .045)
        M[jm] = u.hotovo()
    u = Uzly("Z_blok", .72, spec=.30)
    u.b.inputs["Emission Color"].default_value, u.b.inputs["Emission Strength"].default_value = (*lin("#BFD6F8"), 1), .16
    M["Z_blok"] = u.barva(u.mix(u.krok(u.sum(1.3, 2), .3, .75), "#F8FBFF", "#E2ECFB")).hrbol(u.sum(5., 3), .30, .02).hotovo()
    u = Uzly("Z_prach", 1., spec=0.)
    u.b.inputs["Emission Color"].default_value, u.b.inputs["Emission Strength"].default_value = (*lin("#C6DAF8"), 1), .42
    vah = u.N.new("ShaderNodeLayerWeight")
    vah.inputs[0].default_value = .5
    u.dej(u.b.inputs["Alpha"], u.mat("MULTIPLY", u.krok(u.mat("ADD", vah.outputs[1], u.mat("MULTIPLY", u.mat("SUBTRACT", u.sum(2.2, 3), .5), .7)), .92, .30), u.at("sila", "OBJECT")["Fac"]))
    M["Z_prach"] = u.barva("#FFFFFF").hotovo(False)
    u = Uzly("Z_kura", .9, spec=.2)
    h = u.sum(14, 3, "Object", (1, 1, .22))
    c = u.mix(h, "#1E1A19", "#4A403B")
    u.barva(u.mix(u.krok(u.mat("ADD", u.nz(), u.mat("MULTIPLY", h, .5)), .82, 1.0), c, "#EEF4FF"))
    M["Z_kura"] = u.hrbol(h, .7, .03).hotovo()
    u = Uzly("Z_hora", .85, spec=.2)
    h, h2 = u.sum(.09, 6, "Pozice", (1, 1, 2.2), drs=.62), u.sum(.55, 4, "Pozice", (1, 1, 3.))
    sk = u.krok(u.mat("ADD", u.nz(), u.mat("MULTIPLY", u.mat("SUBTRACT", h, .5), 1.1)), .52, .66)
    u.barva(u.mix(sk, u.mix(h2, "#3F4A62", "#8390A8"), u.mix(h, "#F6FAFF", "#DCE8FA")))
    M["Z_hora"] = u.hrbol(u.mat("ADD", h, u.mat("MULTIPLY", h2, .3)), .8, 1.2).hotovo()
    # dřevo stodoly, trámy, sláma, kov
    for jm, c1, c2 in (("Z_prkno", "#5A3219", "#8E5A2F"), ("Z_tram", "#3E2212", "#6B3F20")):
        u = Uzly(jm, .62, spec=.3)
        l_ = u.sum(3.2, 5, "Object", (6, 6, .55), drs=.65)
        t = u.mix(u.krok(l_, .30, .72), c1, c2)
        u.barva(u.mix(u.mat("MULTIPLY", u.krok(l_, .60, .66), u.krok(l_, .72, .66)), t, "#2A150A"))
        M[jm] = u.hrbol(l_, .55, .02).hotovo(False)
    u = Uzly("Z_slama", .55, spec=.4)
    M["Z_slama"] = u.barva(u.at("Barva")["Color"]).hotovo(False)
    M["Z_kov"] = Uzly("Z_kov", .38, .85).barva("#2B2B2E").hotovo(False)
    u = Uzly("Z_plamen")
    u.b.inputs["Emission Color"].default_value, u.b.inputs["Emission Strength"].default_value = (*lin("#FFC45C"), 1), 14.
    M["Z_plamen"] = u.barva("#FFC45C").hotovo(False)
    u = Uzly("Z_sklo", .05)
    u.b.inputs["Transmission Weight"].default_value, u.b.inputs["IOR"].default_value, u.b.inputs["Alpha"].default_value = 0., 1.45, .16
    M["Z_sklo"] = u.barva("#FFE6B8").hotovo(False)
    # žula podstavce a bronz sochy
    u = Uzly("Z_zula", .8, spec=.3)
    z1, z2 = u.sum(60, 3, "Object"), u.sum(5, 4, "Object")
    c = u.mix(u.krok(z1, .35, .65), "#5E646C", "#9AA2AC")
    c = u.mix(u.mat("MULTIPLY", u.krok(z2, .45, .75), .5), c, "#454B54")
    u.barva(u.mix(u.krok(u.mat("ADD", u.nz(), u.mat("MULTIPLY", z2, .35)), 1.02, 1.10), c, "#F2F7FF"))
    M["Z_zula"] = u.hrbol(u.mat("ADD", z1, u.mat("MULTIPLY", z2, 2.)), .55, .02).hotovo()
    u = Uzly("Z_bronz", .34, .92)
    h = u.sum(30, 3, "Object")
    c = u.mix(u.krok(h, .35, .7), "#6B4524", "#A8743C")
    sn = u.krok(u.mat("ADD", u.nz(), u.mat("MULTIPLY", u.sum(18, 2, "Object"), .5)), 1.10, 1.14)
    u.dej(u.b.inputs["Metallic"], u.mat("SUBTRACT", .92, u.mat("MULTIPLY", sn, .92)))
    u.dej(u.b.inputs["Roughness"], u.mat("ADD", .34, u.mat("MULTIPLY", sn, .4)))
    M["Z_bronz"] = u.barva(u.mix(sn, c, "#F4F8FF")).hrbol(h, .35, .006).hotovo()
    # poletující sníh a sněhový prach
    u = Uzly("Z_vlocka", .9)
    u.b.inputs["Emission Color"].default_value, u.b.inputs["Emission Strength"].default_value = (.85, .92, 1, 1), .55
    M["Z_vlocka"] = u.barva("#FFFFFF").hotovo(False)
    return M


# ============================================================================ 1 tvary
KOL = {}


def do_sceny(jm, *obj):
    """Objekty patří do kolekce scény jm; ve filmu se zapíná vždy jen jedna."""
    k_ = KOL.get(jm)
    if k_ is None:
        k_ = KOL[jm] = bpy.data.collections.new("S_" + jm)
        sc.collection.children.link(k_)
    for o in obj:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        k_.objects.link(o)
    return obj[0] if len(obj) == 1 else obj


def sit_obj(jm, P, Q, m, barvy=None, mats=None):
    me = bpy.data.meshes.new(jm)
    me.from_pydata(np.asarray(P, float).tolist(), [], Q if isinstance(Q, list) else np.asarray(Q).tolist())
    for q in (m if isinstance(m, (list, tuple)) else [m]):
        me.materials.append(q)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if mats is not None:
        me.polygons.foreach_set("material_index", np.asarray(mats, np.int32))
    if barvy is not None:
        a = me.color_attributes.new("Barva", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate((np.broadcast_to(barvy, (len(P), 3)), np.ones((len(P), 1))), 1).astype(F).ravel())
    me.update()
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    return o


def pole(jm, vyska, n, dosah, m, stred=(0, 0), husto=.10, y0=None, tvar=None):
    """Terén z výškové funkce: uprostřed hustá síť, k okrajům řídne."""
    u = np.linspace(-1, 1, n)
    s = dosah * (husto * u + (1 - husto) * np.sign(u) * np.abs(u) ** 4)
    x, y = np.meshgrid(s + stred[0], s + stred[1], indexing="ij")
    if y0 is not None:
        y = np.maximum(y, y0)
    P = np.stack((x, y, vyska(x, y)), -1)
    if tvar:
        P = tvar(P)
    P, Q = mrizka_sit(P)
    return sit_obj(jm, P, [q[::-1] for q in Q], m)


def zavej(x, y, sem=0, v=1.):
    """Závěje: velké vlny, menší hřbítky větru a drobné hrbolky."""
    r_ = np.hypot(x, y)
    return v * (.42 * sum3(xy(x, y, 9.), 1 + sem) * np.clip(r_ / 6, .15, 1) + .10 * sum3(xy(x + .3 * y, y, 2.3), 2 + sem) + .030 * fbm(xy(x, y, .55), 2, 3 + sem) + .010 * sum3(xy(x, y, .14), 5 + sem))


def hrouda(sem, r_=1., nu=14, nv=10, ostre=.30):
    """Kus sněhu: hranatější koule se šumem."""
    P, Q = koule_sit((0, 0, 0), 1., nu, nv)
    n = nrm(P)
    osy = nrm(np.random.default_rng(sem).normal(size=(9, 3)))
    pl = np.min(.72 / np.maximum(n @ osy.T, 1e-3), axis=1)      # seříznuté roviny
    R = np.minimum(1.05, pl) * (1 + ostre * .5 * sum3(n * 1.6 + sem, sem))
    return n * R[:, None] * r_, Q


def rozhod(jm, kde, vel, m, sem=0, tvaru=5, nu=12, nv=8):
    """Mnoho hrud v jedné síti. kde = n×3, vel = n."""
    rn = np.random.default_rng(sem)
    H = [hrouda(sem * 7 + i, 1., nu, nv) for i in range(tvaru)]
    PP, QQ, n = [], [], 0
    for i, (p, v) in enumerate(zip(kde, vel)):
        P, Q = H[i % tvaru]
        a = rn.normal(size=(3, 3))
        R = np.linalg.qr(a)[0]
        PP.append(P @ R.T * v * rn.uniform(.8, 1.2, 3) + p)
        QQ += [tuple(q + n for q in f) for f in Q]
        n += len(P)
    return sit_obj(jm, np.concatenate(PP), QQ, m)


def strom(sem, vys=4.2, uroven=4):
    """Holý zimní strom: kmen a čtyři stupně větví."""
    rn = np.random.default_rng(sem)
    PP, QQ, n = [], [], [0]

    def vetev(a, sm, L, r_, u):
        m = 7 if u == uroven else 5
        B, q = [np.array(a, float)], nrm(np.array(sm, float))
        for i in range(m - 1):
            q = nrm(q + rn.normal(0, .13 + .05 * (uroven - u), 3) + np.array([0, 0, .06]))
            B.append(B[-1] + q * L / (m - 1))
        B = np.array(B)
        P, Q = trubka_sit(B, np.linspace(r_, r_ * .42, m), 7 if u > 2 else 4)
        PP.append(P)
        QQ.extend(tuple(i + n[0] for i in f) for f in Q)
        n[0] += len(P)
        if u == 0:
            return
        for j in range(5 if u == uroven else rn.integers(3, 5)):
            t = rn.uniform(.38 if u == uroven else .25, 1.)
            i = min(int(t * (m - 1)), m - 2)
            p = B[i] + (B[i + 1] - B[i]) * (t * (m - 1) - i)
            o = nrm(B[i + 1] - B[i])
            b = nrm(np.cross(o, rn.normal(size=3)))
            uh = rn.uniform(.45, .95)
            vetev(p, o * math.cos(uh) + b * math.sin(uh), L * rn.uniform(.42, .66), r_ * (1 - .55 * t) * .62, u - 1)
    vetev((0, 0, -.15), (rn.normal(0, .06), rn.normal(0, .06), 1), vys * .62, vys * .021, uroven)
    return np.concatenate(PP), QQ


def stromy(jm, sablony, kde):
    """kde = [(x, y, z, otočení, měřítko, šablona)]"""
    for i, (x, y, z, a, s, j) in enumerate(kde):
        o = bpy.data.objects.new(f"{jm}_{i}", sablony[j % len(sablony)])
        sc.collection.objects.link(o)
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, a), (s,) * 3
        do_sceny(jm, o)


# ---- jáma, kde Arny hrabe: tvar 1 = plná hloubka
def jama(x, y, r_=.36, hl=.30):
    d = np.hypot(x, y * 1.15) / r_
    return -hl * np.exp(-d ** 3.2) + .085 * np.exp(-((d - 1.45) / .36) ** 2) * (1 + .5 * sum3(xy(x, y, .16), 9))


DUTINA = np.array([.02, .16, -.74])


def pudorys(p, velka=0.):
    """Dutina kolem zasypaného muže: hlava vlevo, tělo doprava dolů; velká = vejde se celý."""
    d = d_elip(p, DUTINA + [-.06, 0, .06], (.50, .40, .34))
    d = smin(d, d_elip(p, DUTINA + [.40, .02, -.10], (.42, .36, .30)), .10)
    if velka:
        d = smin(d, d_elip(p, DUTINA + [.52, .04, -.52], (.44, .36, .46)), .14)
        d = smin(d, d_elip(p, DUTINA + [.30, .04, -.92], (.42, .34, .34)), .14)
    return d


def rez(velka):
    """Řez sněhem: rovná čelní stěna, nahoře povrch, uvnitř dutina. Tvarový klíč Jama prohlubuje jámu shora."""
    H = Hlina()
    kr = .0165

    def stena(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        nah = z - zavej(x, y).astype(F)
        cel = -y + .012 * sum3(p * 3.1, 4) + .004 * sum3(p * 17., 6)
        d = np.maximum(nah, cel)
        dut = pudorys(p + .05 * np.stack([sum3(p * 4.2, 11 + i) for i in range(3)], -1), velka) + .010 * sum3(p * 14., 8)
        return -smin(-d, dut.astype(F), .035).astype(F)
    H.tvar(stena, "a")
    P, Q = H.sit((-1.45, -.06, -2.80), (1.45, 1.05, .34), kr)
    P = vyhlad(P, Q, 1)
    ven = (P[:, 1] > .98) | (np.abs(P[:, 0]) > 1.40) | (P[:, 2] < -2.75)
    Q = [q for q in Q if not ven[list(q)].all()]
    o = sit_obj("Rez_velky" if velka else "Rez_maly", P, Q, bpy.data.materials["Z_snih_rez"])
    nad = np.clip((P[:, 2] + .46) / .42, 0, 1) ** 1.3 * (P[:, 1] < 1.04)              # sloupec mezi povrchem a stropem dutiny
    K = P.copy()
    K[:, 2] += jama(P[:, 0] - .10, P[:, 1] - .16) * nad
    o.shape_key_add(name="Basis")
    o.shape_key_add(name="Jama").data.foreach_set("co", K.astype(F).ravel())
    return o


def scena_plan(M, sab):
    """Bouřková pláň: závěje, jáma, hroudy, holé stromy v mlze."""
    def vy(x, y):
        st = np.zeros_like(x)
        for a, b, c, d in ((-1.2, -3.2, .35, -.2), (.9, -4.6, .20, -.9), (.2, -2.2, -.1, -.3)):         # rozhrabané stopy v popředí
            t = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
            r_ = np.hypot(x - a - (c - a) * t + .10 * sum3(xy(x, y, .5), 13), y - b - (d - b) * t)
            st = np.minimum(st, -.075 * np.exp(-(r_ / .085) ** 2))
        return zavej(x, y) + jama(x, y) + st
    do_sceny("plan", pole("Plan", vy, 360, 60., M["Z_snih"], husto=.085))
    n = 170
    a, r_ = RN.uniform(0, 2 * np.pi, n), .34 + RN.gamma(1.6, .26, n)
    x, y = r_ * np.cos(a), r_ * np.sin(a)
    v = np.clip(RN.lognormal(-3.35, .55, n), .012, .10)
    do_sceny("plan", rozhod("Plan_hrudy", np.stack((x, y, vy(x, y) + v * .35), 1), v, M["Z_snih"], 3))
    kde = [(-3.4, 7.5, 0, .3, 1.15, 0), (3.6, 6.2, 0, 1.9, 1.3, 1), (-6.5, 11, 0, 2.5, 1.5, 2), (6.8, 12, 0, .7, 1.4, 0), (-1.8, 16, 0, 1.1, 1.6, 1), (2.6, 19, 0, 4., 1.7, 2), (9.5, 18, 0, 3.2, 1.7, 1), (-10, 20, 0, 5., 1.8, 0), (-14, 14, 0, 2., 1.5, 1), (13, 10, 0, 1., 1.4, 2), (-4.2, 26, 0, .2, 1.9, 2), (5.8, 28, 0, 2.2, 2., 0), (-9, 32, 0, 3.7, 2.1, 1), (15, 27, 0, 4.4, 2., 0)]
    stromy("plan", sab, [(x, y, float(vy(np.array(x), np.array(y))), a, s, j) for x, y, _, a, s, j in kde])


def scena_rez(M, sab):
    """Totéž místo v řezu; za řezem pokračuje pláň."""
    for v in (0, 1):
        do_sceny("rez" + "_velky" * v, rez(v))
    vz = lambda x, y: zavej(x, y) + .06 * np.clip((y - 1.) / 3, 0, 1)
    pl = pole("Rez_plan", vz, 260, 60., M["Z_snih"], stred=(0, 1.0), husto=.10, y0=.98)
    st = [(-2.6, 7.0, .3, 1.15, 0), (3.0, 6.4, 1.9, 1.3, 1), (-5.4, 12, 2.5, 1.5, 2), (1.0, 13, .7, 1.4, 0), (6.2, 15, 1.1, 1.6, 1), (-1.6, 20, 4., 1.7, 2)]
    # spadlé kvádry sněhu u paty řezu a na dně dutiny
    x = np.array([.52, .66, .78, .60, .74, .88, .46, .95, .70, .84, .35, -.55, -.66, -.44, .58, .80])
    z = np.array([-1.98, -1.90, -2.02, -1.78, -1.72, -1.86, -2.06, -2.04, -1.60, -1.66, -2.08, -2.06, -2.0, -2.1, -2.12, -2.14])
    kv = rozhod("Rez_kvadry", np.stack((x, np.full(16, -.06) - RN.uniform(0, .10, 16), z), 1), RN.uniform(.05, .13, 16), M["Z_snih_rez"], 6)
    for j in ("rez", "rez_velky"):
        for o in (pl, kv):
            c = o if j == "rez" else o.copy()
            if j != "rez":
                sc.collection.objects.link(c)
            do_sceny(j, c)
        stromy(j, sab, [(x_, y_, float(vz(np.array(x_), np.array(y_))), a, s, k_) for x_, y_, a, s, k_ in st])


# ---- slunečné údolí
def vy_udoli(x, y):
    """Rovina s návějemi, vzadu svah k zaoblenému hřebeni."""
    s = np.clip((y - 9) / 30, 0, 1)
    hreb = 15.5 * s * s * (3 - 2 * s) * (1 + .10 * sum3(xy(x, y, 16.), 31))
    return zavej(x, y, 5, .9) + hreb - .16 * np.clip(y - 39, 0, 40) ** 1.35


def vy_louka(x, y):
    """Rovina u paty hor (záchrana, objetí, socha, skok do kamery)."""
    return zavej(x, y, 5, .8) + .9 * np.clip((y - 7) / 25, 0, 1) ** 1.5 * (4 + 2.4 * sum3(xy(x, y, 14.), 33)) + .035 * np.clip(np.abs(x) - 5, 0, 30)


def hory(jm, x0, x1, y0, y1, vys, sem, nx=340, ny=110):
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij")
    hl = 1 - np.abs(fbm(xy(x, y, (y1 - y0) * .85, sem * 1.7), 4, sem, .40))                                         # ostré hřebeny
    ob = np.sin(np.clip((y - y0) / (y1 - y0), 0, 1) * np.pi * .80) ** .9
    z = vys * ob * (.18 + .95 * np.clip(hl - .28, 0, 1) ** 1.5) - 3
    P, Q = mrizka_sit(np.stack((x, y, z), -1))
    return sit_obj(jm, P, [q[::-1] for q in Q], bpy.data.materials["Z_hora"])


def scena_udoli(M, sab):
    n = 340
    do_sceny("svah", pole("Svah", vy_udoli, n, 75., M["Z_snih"], husto=.085))
    do_sceny("louka", pole("Louka", vy_louka, n, 75., M["Z_snih"], husto=.085))
    do_sceny("louka", hory("Hory_1", -190, 190, 60, 190, 74, 3), hory("Hory_2", -330, 330, 170, 380, 150, 8))
    f = lambda v: (lambda L: [(x, y, float(v(np.array(float(x)), np.array(float(y)))), a, s, j) for x, y, a, s, j in L])
    stromy("svah", sab, f(vy_udoli)([(5.6, 7.5, .4, 1.35, 1), (7.6, 10.5, 2., 1.5, 0), (-7.5, 12, 1.1, 1.4, 2), (10.5, 13, 3., 1.6, 2), (-11, 15.5, 4., 1.6, 1), (13.5, 9, 5., 1.5, 1)]))
    stromy("louka", sab, f(vy_louka)([(-4.6, 8.5, .4, 1.3, 1), (5.2, 9.5, 2., 1.45, 0), (-8.5, 12.5, 1.1, 1.5, 2), (8.8, 14, 3., 1.6, 2), (-12, 17, 4., 1.6, 1), (12.5, 11, 5., 1.5, 1)]))
    # řídký les za hrabáním na svahu
    stromy("svah_les", sab, f(vy_udoli)([(-1.5, 8.2, .4, 1.25, 1), (2.1, 9.6, 2., 1.4, 0), (-2.9, 12.5, 1.1, 1.5, 2), (3.7, 14, 3., 1.6, 2), (.5, 13.2, 4., 1.3, 1), (-4.6, 17, 5., 1.7, 0), (1.9, 18, 1., 1.6, 2), (5.6, 19, 2.4, 1.7, 1), (-1.2, 20, 3.3, 1.6, 0)]))
    # vzdálený lesík: řady malých holých stromků na úpatí
    L = []
    for i in range(230):
        x, y = RN.uniform(-46, 46), RN.uniform(24, 46)
        if sum3(np.array([x / 9, y / 7, 4.]), 41) > -.10:
            L.append((x, y, RN.uniform(0, 6.3), RN.uniform(.38, .75), int(RN.integers(3, 6))))
    stromy("louka", sab, f(vy_louka)(L))
    # rozházené hroudy po lavině
    n = 520
    x, y = RN.normal(0, 3.4, n), RN.normal(1.6, 3.2, n)
    v = np.clip(RN.lognormal(-2.9, .75, n), .02, .42)
    d = np.hypot(x, y)
    x, y, v = x[d > 1.0], y[d > 1.0], v[d > 1.0]
    v = np.where(np.hypot(x, y) < 2.2, np.minimum(v, .09), v)
    do_sceny("louka_hrudy", rozhod("Louka_hrudy", np.stack((x, y, vy_louka(x, y) + v * .25), 1), v, M["Z_snih"], 9))


# ---- stodola
def slama(n, box, delka=(.10, .24), sem=0, leze=.25):
    """Stébla v kvádru: zahnuté proužky. Vrací P, Q, barvy."""
    rn = np.random.default_rng(sem)
    lo, hi = np.array(box[0], float), np.array(box[1], float)
    c = lo + (hi - lo) * rn.random((n, 3))
    a = rn.uniform(0, 2 * np.pi, n)
    sm = np.stack((np.cos(a), np.sin(a), rn.normal(0, leze, n)), 1)
    sm = nrm(sm)
    L = rn.uniform(*delka, n)[:, None]
    w = nrm(np.cross(sm, rn.normal(size=(n, 3)))) * rn.uniform(.0014, .0026, n)[:, None]
    pr = nrm(rn.normal(size=(n, 3))) * L * .10
    P = np.stack((c - sm * L / 2 - w, c - sm * L / 2 + w, c + pr - w, c + pr + w, c + sm * L / 2 - w * .6, c + sm * L / 2 + w * .6), 1).reshape(-1, 3)
    z = np.arange(n)[:, None, None] * 6
    Q = (z + np.array([[0, 1, 3, 2], [2, 3, 5, 4]])).reshape(-1, 4)
    b = np.array([lin(h) for h in ("#E3B757", "#C8923A", "#F2D07C", "#A9742B")])[rn.integers(0, 4, n)] * rn.uniform(.8, 1.15, (n, 1))
    return P, [tuple(q) for q in Q.tolist()], np.repeat(b, 6, 0)


def balik(jm, c, r_, sem):
    """Balík slámy: kvádr obalený stébly a dva provázky."""
    rn = np.random.default_rng(sem)
    r_ = np.array(r_, float)
    D = Dily()
    kv = lambda p: (np.linalg.norm(np.maximum(np.abs(p) - (r_ - .05), 0), axis=-1) - .05 + .02 * sum3(p * 7, sem)).astype(F)
    P, Q = Hlina().tvar(kv, "a").sit(-r_ - .05, r_ + .05, .035)
    D.pridej(P, Q, 0, lin("#B98434"), "a")
    n = 5200
    os_ = rn.integers(0, 3, n)
    zn = rn.choice((-1, 1), n)
    p = rn.uniform(-1, 1, (n, 3)) * r_
    p[np.arange(n), os_] = zn * (r_[os_] + rn.normal(.004, .010, n))
    sm = rn.normal(size=(n, 3)) * [1.6, .5, .5]
    sm[np.arange(n), os_] *= .22
    sm = nrm(sm)
    L = rn.uniform(.10, .26, n)[:, None]
    w = nrm(np.cross(sm, np.eye(3)[os_])) * rn.uniform(.0014, .0028, n)[:, None]
    pr = np.eye(3)[os_] * zn[:, None] * L * rn.uniform(0, .10, n)[:, None]
    T = np.stack((p - sm * L / 2 - w, p - sm * L / 2 + w, p + pr - w, p + pr + w, p + sm * L / 2 - w, p + sm * L / 2 + w), 1).reshape(-1, 3)
    z = np.arange(n)[:, None, None] * 6
    b = np.array([lin(h) for h in ("#E3B757", "#C8923A", "#F2D07C", "#A9742B")])[rn.integers(0, 4, n)] * rn.uniform(.8, 1.2, (n, 1))
    D.pridej(T, [tuple(q) for q in (z + np.array([[0, 1, 3, 2], [2, 3, 5, 4]])).reshape(-1, 4).tolist()], 0, np.repeat(b, 6, 0), "a")
    for x in (-.45, .45):
        x *= r_[0]
        T, w = trubka_sit([(x, -r_[1] - .008, -r_[2]), (x, -r_[1] - .010, r_[2] + .006), (x, r_[1] + .008, r_[2] + .008), (x, r_[1] + .008, -r_[2])], .005, 6)
        D.pridej(T, w, 0, lin("#6E4A2C"), "a")
    o = D.hotovo(jm, [bpy.data.materials["Z_slama"]])
    o.location = c
    return o


def kvadr(c, r_, zk=.008):
    """Kvádr se zkosenými hranami."""
    g = bmesh.new()
    bmesh.ops.create_cube(g, size=2.)
    for v in g.verts:
        v.co = V((v.co.x * r_[0], v.co.y * r_[1], v.co.z * r_[2]))
    bmesh.ops.bevel(g, geom=g.edges[:], offset=min(zk, min(r_) * .45), segments=2, affect="EDGES", profile=.6)
    P, Q = np.array([tuple(v.co) for v in g.verts]) + np.array(c, float), [tuple(v.index for v in f.verts) for f in g.faces]
    g.free()
    return P, Q


def prkna(jm, L, m):
    """L = [(střed, poloměry)]; každé prkno je vlastní objekt kvůli kresbě dřeva."""
    for i, (c, r_) in enumerate(L):
        P, Q = kvadr((0, 0, 0), r_)
        o = sit_obj(f"{jm}_{i}", P, Q, m)
        o.location = c
        do_sceny("stodola", o)


def scena_stodola(M):
    # stěna z prken, trámy, podlaha, ohrada, přes kterou koťata koukají
    prkna("St_zed", [((x, 1.95 + .012 * (i % 3), 1.25), (.098, .022, 1.35)) for i, x in enumerate(np.arange(-2.6, 2.7, .205))], M["Z_prkno"])
    prkna("St_tram", [((-1.55, 1.84, 1.25), (.085, .085, 1.35)), ((1.55, 1.84, 1.25), (.085, .085, 1.35)), ((0, 1.82, 2.02), (2.7, .080, .085)), ((0, 1.86, .55), (2.7, .055, .060)), ((0, .9, 2.55), (.10, 1.3, .11)), ((-1.6, .9, 2.55), (.10, 1.3, .11)), ((1.6, .9, 2.55), (.10, 1.3, .11))], M["Z_tram"])
    P, Q = mrizka_sit(np.stack(np.meshgrid(np.linspace(-3, 3, 90), np.linspace(-2.4, 2.2, 70), [0.], indexing="ij"), -1)[:, :, 0])
    P[:, 2] = .03 * sum3(xy(P[:, 0], P[:, 1], .5), 51) + .02 * sum3(xy(P[:, 0], P[:, 1], .16), 52)
    do_sceny("stodola", sit_obj("St_podlaha", P, [q[::-1] for q in Q], M["Z_slama"], barvy=lin("#8A5A22")))
    P, Q, b = slama(15000, ((-2.2, -1.9, .0), (2.2, 1.7, .045)), sem=3, leze=.10)
    do_sceny("stodola", sit_obj("St_stebla", P, Q, M["Z_slama"], b))
    for i, (c, r_, a) in enumerate((((-1.20, 1.38, .30), (.52, .27, .27), 3), ((.02, 1.42, .30), (.56, .27, .27), -2), ((1.26, 1.38, .30), (.52, .27, .27), 4), ((-.62, 1.52, .82), (.52, .25, .25), -4), ((.66, 1.54, .82), (.52, .25, .25), 3), ((-.58, .40, .17), (.57, .27, .17), 1), ((.58, .40, .17), (.57, .27, .17), -1))):
        o = do_sceny("stodola", balik(f"St_balik{i}", c, r_, i + 1))
        o.rotation_euler = (0, 0, rad(a))
    # lucerna na háku
    D = Dily()
    zl = np.array([0, 0, 0.])
    for z, r1, r2 in ((-.105, .062, .066), (-.085, .066, .060), (.085, .058, .062), (.105, .060, .040), (.140, .034, .022)):
        uh = np.linspace(0, 2 * np.pi, 25)
        T, w = mrizka_sit(np.stack([np.stack((np.sin(uh) * q, -np.cos(uh) * q, np.full(25, z + h)), 1) for q, h in ((.001, -.008), (r1, -.008), (r2, .012), (.001, .012))], 1))
        D.pridej(T, [q[::-1] for q in w], 0, (1, 1, 1), "a")
    for a in range(4):
        a = a * math.pi / 2 + .5
        T, w = trubka_sit([(math.sin(a) * .058, -math.cos(a) * .058, -.09), (math.sin(a) * .060, -math.cos(a) * .060, 0), (math.sin(a) * .056, -math.cos(a) * .056, .09)], .004, 6)
        D.pridej(T, w, 0, (1, 1, 1), "a")
    T, w = trubka_sit([(math.sin(a) * .058, 0, .145 - math.cos(a) * -.075) for a in np.linspace(-1.9, 1.9, 15)], .0032, 6)
    D.pridej(T, w, 0, (1, 1, 1), "a")
    p, w = koule_sit((0, 0, -.022), (.013, .013, .034), 12, 10)
    D.pridej(p, w, 1, (1, 1, 1), "a")
    uh = np.linspace(0, 2 * np.pi, 25)
    T, w = mrizka_sit(np.stack([np.stack((np.sin(uh) * .050, -np.cos(uh) * .050, np.full(25, z)), 1) for z in (-.085, .0, .085)], 1))
    D.pridej(T, [q[::-1] for q in w], 2, (1, 1, 1), "a")
    o = do_sceny("stodola", D.hotovo("Lucerna", [M["Z_kov"], M["Z_plamen"], M["Z_sklo"]]))
    o.location = (-.66, .95, 1.42)
    T, w = trubka_sit([(-.66, .95, 1.64), (-.66, .95, 2.45)], .004, 5)
    do_sceny("stodola", sit_obj("St_retizek", T, w, M["Z_kov"]))


def scena_dira(M):
    """Pohled zdola: rozhrabaný otvor ve sněhu, za ním nebe."""
    def f(p):
        a = np.arctan2(p[..., 1], p[..., 0])
        r_ = np.hypot(p[..., 0], p[..., 1] * .88)
        smer = np.stack((np.cos(a) * 1.7, np.sin(a) * 1.7, p[..., 2] * 1.6), -1)
        o = .62 + .17 * sum3(smer, 71) + .10 * sum3(smer * 2.7, 72) + .05 * sum3(smer * 6., 73) - .45 * p[..., 2]               # dole širší
        return np.maximum(np.maximum(o - r_, p[..., 2] - .05 * sum3(p * 2.5, 74)), -p[..., 2] - .85).astype(F) + .02 * sum3(p * 9., 75).astype(F)
    P, Q = Hlina().tvar(f, "a").sit((-1.9, -2.2, -.92), (1.9, 2.2, .14), .026)
    do_sceny("dira", sit_obj("Dira", vyhlad(P, Q, 1), Q, M["Z_snih"]))


def scena_stopy(M):
    """Stopy tlapek a bot při pohledu shora: důlky s návalem kolem."""
    PP, QQ, n = [], [], 0

    def dulek(x, y, a, rx, ry, hl):
        nonlocal n
        q = np.linspace(0, 2 * np.pi, 15)[:-1]
        z0 = float(vy_louka(np.array(x), np.array(y)))
        P = np.concatenate([np.stack((np.cos(q) * rx * k_, np.sin(q) * ry * k_, np.full(14, h)), 1) for k_, h in ((1.35, -.012), (1.12, .007), (.95, .001), (.60, .0008))] + [np.array([[0, 0, .001]])])
        P = P @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) + [x, y, z0 + .006]
        PP.append(P)
        QQ.extend(tuple(i + n for i in f) for f in [(k_ * 14 + j, k_ * 14 + (j + 1) % 14, k_ * 14 + 14 + (j + 1) % 14, k_ * 14 + 14 + j) for k_ in range(3) for j in range(14)] + [(42 + j, 42 + (j + 1) % 14, 56) for j in range(14)])
        n += len(P)
    for cesta, krok_, rx, ry, sire in (([(-3.2, 5.6), (-1.6, 3.6), (-.9, 1.9), (-.2, .9)], .15, .035, .045, .06), ([(2.8, 4.8), (2.0, 3.0), (1.0, 1.6), (.35, .8)], .16, .035, .045, .06), ([(-2.4, -4.6), (-1.8, -2.6), (-1.0, -1.0)], .34, .055, .13, .12), ([(3.4, -2.6), (2.0, -1.5), (1.1, -.5)], .34, .055, .13, .12)):
        C = np.array(cesta)
        L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))))
        for i, d in enumerate(np.arange(0, L[-1], krok_)):
            x, y = np.interp(d, L, C[:, 0]), np.interp(d, L, C[:, 1])
            j = min(np.searchsorted(L, d, "right") - 1, len(C) - 2)
            sm = nrm(C[j + 1] - C[j])
            b = np.array([-sm[1], sm[0]]) * sire * (1 if i % 2 else -1)
            dulek(x + b[0] + RN.normal(0, .015), y + b[1] + RN.normal(0, .015), math.atan2(-sm[0], sm[1]), rx, ry, 0)
    do_sceny("stopy", sit_obj("Stopy", np.concatenate(PP), QQ, M["Z_snih_tm"]))


def scena_socha(M):
    """Žulový balvan pod sochu (stojí na louce)."""
    f = lambda p: (np.linalg.norm(np.maximum(np.abs(p - np.array([0, 0, .42], F)) - np.array([.66, .50, .50], F), 0), axis=-1) - .07 + .05 * sum3(p * 2.1, 61) + .016 * fbm(p * 7., 3, 62)).astype(F)
    P, Q = Hlina().tvar(f, "a").sit((-.95, -.8, -.25), (.95, .8, 1.15), .021)
    do_sceny("socha", sit_obj("Balvan", vyhlad(P, Q, 1), Q, M["Z_zula"]))


def blok(sem):
    """Kus utrženého sněhu: rovné lomy, omšelé hrany."""
    rn = np.random.default_rng(sem)
    r_ = np.array([1., rn.uniform(.62, .9), rn.uniform(.42, .70)])
    N_ = nrm(np.concatenate((np.eye(3), -np.eye(3), rn.normal(size=(9, 3)))))
    h = np.concatenate((r_, r_, rn.uniform(.80, 1.02, 9) * np.linalg.norm(N_[6:] * r_, axis=1)))

    def f(p):
        d = None
        for n, q in zip(N_, h):
            e = (p @ n - q).astype(F)
            d = e if d is None else -smin(-d, -e, .07)
        return (d + .045 * sum3(p * 2.6, sem) + .022 * sum3(p * 7., sem + 1)).astype(F)
    return Hlina().tvar(f, "a").sit((-1.25,) * 3, (1.25,) * 3, .075)


def kvetak(sem, n=22):
    """Oblak sněhového prachu: květákové boule ve třech velikostech."""
    rn = np.random.default_rng(sem)
    H = Hlina()
    for i in range(n):
        H.elip(rn.normal(size=3) * [.50, .42, .38], (rn.uniform(.26, .46),) * 3, "a", .06)
    f = H.pole
    b = lambda p, m, s_: np.abs(sum3(p * m, s_))
    H2 = Hlina().tvar(lambda p: (f(p) - .30 * b(p, 1.7, sem + 70) - .10 * b(p, 3.9, sem + 71) + .10).astype(F), "a")
    P, Q = H2.sit((-2., -1.8, -1.7), (2., 1.8, 1.7), .042)
    return vyhlad(P, Q, 3), Q


def postav():
    skupina_mlhy()
    M = materialy_sveta()
    sab = []
    for i in range(6):
        P, Q = strom(40 + i, 4.2, 4 if i < 3 else 3)
        o = sit_obj(f"Strom{i}", P, Q, M["Z_kura"])
        sab.append(o.data)
        bpy.data.objects.remove(o)
    scena_plan(M, sab)
    scena_rez(M, sab)
    scena_udoli(M, sab)
    scena_stodola(M)
    scena_socha(M)
    scena_dira(M)
    scena_stopy(M)
    # díly laviny: bloky a oblaka jako šablony
    for i in range(8):
        P, Q = blok(90 + i)
        do_sceny("lavina", sit_obj(f"Blok{i}", P, Q, M["Z_blok"]))
    for i in range(4):
        P, Q = kvetak(5 + i)
        do_sceny("lavina", sit_obj(f"Prach{i}", P, Q, M["Z_prach"]))
    os.makedirs(os.path.dirname(SVET_B), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.data.libraries.write(SVET_B, {*KOL.values(), *M.values(), bpy.data.node_groups["ZMlha"]}, fake_user=True)
    for j, c in KOL.items():
        print("SCÉNA", j, len(c.objects), "objektů", sum(len(o.data.vertices) for o in c.objects if o.type == "MESH"), "vrcholů")


if __name__ == "__main__" and "postav" in sys.argv:
    postav()
