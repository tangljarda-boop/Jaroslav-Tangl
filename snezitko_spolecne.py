"""
Společné pomůcky světů uvnitř sněžítka (Japonsko, Skotsko): skupiny kulis, skleněná kopule, sníh, světla, dav a pohyby herců.
"""
# shortcut: Mest, Snih, Dav a pohybové pomůcky tu jsou podruhé (poprvé ve snezitko_es_svet.py a snezitko_es_scena.py); sloučit, až bude Španělsko odevzdané.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_byt import *          # noqa: E402,F403

ks, Z_ = D.ks, D.Z_
R_KUP, Z_KUP, R_ZEM = 17., 6., 15.85                           # kopule: poloměr, výška středu, poloměr země uvnitř


def mest(sk, g, bevel=0, obr=0, stin=True):
    """Hotová část světa ve skupině sk."""
    o = g if isinstance(g, bpy.types.Object) else g.done(bevel)
    if o.type == "MESH":
        D.uvm(o)
    if obr:
        obrys(o, obr)
    MESTO.setdefault(sk, []).append(o)
    o.visible_shadow = stin
    return o


def mlha(dosah, barva, u_zeme, svit=.75):
    """6 mlha: dosah v metrech, barva v dálce a barva u světel."""
    n = D.MLHA.nodes
    n["dosah"].inputs[1].default_value, n["barva"].inputs[6].default_value, n["barva"].inputs[7].default_value, n["svit"].inputs[1].default_value = dosah, srgb(barva), srgb(u_zeme), svit
    next(q for q in n if q.type == "VECT_MATH").inputs[1].default_value = (0, -1, -.1)


SV = lambda jm, druh, kde, cil, e, c, **kw: (lambda o: SV_MESTA.update({o: e}) or setattr(o, "visible_glossy", False) or o)(lampa(jm, druh, kde, cil, 0, c, **kw))


def kopule(barva="#BBD4FF"):
    """Skleněná kopule zevnitř s malovanými odlesky oken."""
    m = sklo(DIL + "_kopule", barva, .16, .05)
    for n in [n for n in m.node_tree.nodes if n.type == "BSDF_GLOSSY"]:      # lesk by ve 4 vzorcích zrnil
        m.node_tree.nodes.remove(n)
    for l in [l for l in m.node_tree.links if l.from_socket.name == "Fresnel"]:      # od kraje kopule by úplný odraz udělal ze skla černou stěnu
        s = l.to_socket
        m.node_tree.links.remove(l)
        s.default_value = 0
    o = mest("kopule", rot(Obj("Kopule"), [(R_KUP * math.cos(rad(a)), Z_KUP + R_KUP * math.sin(rad(a))) for a in range(-21, 91, 6)], m, 40), stin=False)
    for q in o.data.polygons:
        q.use_smooth = True
    OD, g = D.sm(DIL + "_odlesk", "#DCEBFF", em=.55, mlh=False), Obj("Odlesky")
    for a0, a1, e0, e1 in ((108, 118, 38, 62), (120, 124, 34, 60), (58, 66, 48, 66), (-62, -52, 40, 62), (-50, -46, 38, 58), (-128, -121, 46, 64)):
        f = lambda u, v: V((0, 0, Z_KUP)) + V((math.cos(rad(a0 + (a1 - a0) * u)) * math.cos(rad(e0 + (e1 - e0) * v)), math.sin(rad(a0 + (a1 - a0) * u)) * math.cos(rad(e0 + (e1 - e0) * v)), math.sin(rad(e0 + (e1 - e0) * v)))) * (R_KUP - .1)
        for i in range(6):
            g.poly([f(0, i / 6), f(1, i / 6), f(1, (i + 1) / 6), f(0, (i + 1) / 6)], OD)
    p = mest("kopule", g, stin=False)
    nt = OD.node_tree                                          # odlesk jen prosvítá
    b, v, x, t = bsdf(OD), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent")
    x.inputs[0].default_value = .16
    nt.links.new(t.outputs[0], x.inputs[1]), nt.links.new(b.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], v.inputs[0])
    for q in (o, p):
        q.visible_diffuse = q.visible_glossy = False


class Snih:
    """Sníh ve sněžítku: vločky krouží v kopuli a pomalu klesají; vir = zatřesení."""
    def __init__(self, n=900):
        m = mat(DIL + "_vlocka", "#FFFFFF", .8, .9)
        m.cycles.emission_sampling = "NONE"
        self.v, self.B = Vlocky(n, m), np.random.default_rng(17).random((n, 6))
        o = sc.collection.objects["Vlocky"]
        o.name, o.visible_glossy = "Snih_mesto", False
        MESTO.setdefault("snih", []).append(o)

    def set(self, t, kde, vir=0., nahoru=0.):
        B, c = self.B, np.array(V(kde))
        a = 2 * np.pi * B[:, 0] + (.05 + .9 * vir) * t * (.5 + B[:, 3])
        r_ = 15 * np.sqrt(B[:, 1])
        P = np.stack([r_ * np.cos(a) + .3 * np.sin(t * .9 + B[:, 3] * 40), r_ * np.sin(a) + .3 * np.sin(t * .8 + B[:, 4] * 40), (B[:, 2] * 17 - (.8 - nahoru) * t * (.7 + .5 * B[:, 5])) % 17], 1)
        s = (.018 + .022 * B[:, 5]) * np.clip(np.linalg.norm(P - c, axis=1) / 5 - .24, 0, 1) * (P[:, 0] ** 2 + P[:, 1] ** 2 + (P[:, 2] - Z_KUP) ** 2 < 16.6 ** 2)
        self.v.set(P, s)


def dav_site(jm):
    """Zapečené postavy z postavy/<jm>/: (člověk, póza) → síť."""
    M_, f = {}, f"{HERE}/postavy/{jm}/{jm}.blend"
    with bpy.data.libraries.load(f) as (a, b):
        b.meshes = [n for n in a.meshes if n.startswith("dav_")]
    for m in b.meshes:
        M_[tuple(map(int, m.name.split(".")[0].split("_")[1:]))] = m
        for x in m.materials:                                  # i na lidi v dálce padá mlha
            if x and "obrys" not in x.name:
                D.mlz(x)
    return M_


# ============================================================================ pohyby herců
od = lambda n, t: t - Z[n][0]
hod = lambda a, b, h, s: V(a).lerp(V(b), s) + V((0, 0, 4 * h * s * (1 - s)))      # oblouk hozené věci
kam_ = lambda P0, P1, u: tuple(smer(a, b, u) if hasattr(a, "__len__") else a + (b - a) * u for a, b in zip(P0, P1))      # mezi dvěma záběry (místo, cíl, úhel)
otr = lambda u, t0, sila: sila * math.exp(-7 * (u - t0)) * math.sin(50 * (u - t0)) if u > t0 else 0.
kk = lambda t, *K: float(k(t, *K))


def zahraj(q, p, t, X=None, ukaz=""):
    """p(t) → póza i s výrazem; Marmodl vlají vlasy."""
    if q in (M, MD):
        vlasy(q, p, t, X), ukazovak(q, ukaz)
    else:
        hraj(q, p(t), X, ukaz)


def prsty(q, s, d=.055):
    """Místo mezi prsty."""
    a, b = V(q.pos["hand." + s]), V(q.dlan("." + s))
    return q.M @ (b + (b - a).normalized() * d)


def kusy(jm, g, n, obr=.002):
    """n kopií jedné drobnosti: jm0, jm1…"""
    o = vec(jm + "0", g, 0, obr)
    for i in range(1, n):
        c = o.copy()
        sc.collection.objects.link(c)
        c.name = f"V_{jm}{i}"
        VECI[f"{jm}{i}"] = c
        do_svetla(c)


def leti(q, t, f=0., **kw):
    """Ve vzduchu: máchá rukama a kope nohama (počátek = chodidla)."""
    v, a = RODINA[q.druh][0] / .942, t * 8 + f
    d = stuj(q, 0, 0, 0, L=((.46 + .05 * math.sin(a)) * v, (-.16 + .16 * math.cos(a)) * v, (1.52 + .16 * math.sin(a)) * v), R=((-.46 + .05 * math.sin(a + 1)) * v, (-.16 - .16 * math.cos(a)) * v, (1.50 - .16 * math.sin(a)) * v), Ld=(.7, -.2, .6), Rd=(-.7, -.2, .6), pest=(4, 4), bend=-4 + 6 * math.sin(a * .7), hlava=(8 * math.sin(a * .6), -6))
    for s, sg in (("L", 1), ("R", -1)):
        c = math.sin(a * .8 + (0 if sg > 0 else 2.6))
        d["f" + s] = (sg * (SIRE[q] + .08 * v), (-.16 * c) * v, (.22 + .10 * c) * v, sg * 14, 30 * c)
    return do_sveta(d, 0, 0, 0, 0, kw)


SNIH_V = Konfety("snih_vnitr", 130, .0019, (SNIH_[0], BIL), 4)      # sníh uvnitř sněžítka v ruce
PRACH = Konfety("prach_snih", 150, .024, (SNIH_[0], BIL), 9)     # zvířený sníh


def zatres(t, t0, G):
    """Zatřesený sníh zůstane uvnitř skla o středu G."""
    SNIH_V.vybuch(t, t0, G, (0, 0, 1), .22, 1.5, -9, .03)
    n = SNIH_V.me.vertices
    co = np.empty(len(n) * 3)
    n.foreach_get("co", co)
    e = co.reshape(-1, 3) - np.array(G)
    n.foreach_set("co", (np.array(G) + e * np.minimum(1, .077 / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6))).ravel()), SNIH_V.me.update()


def dopad_(q, x, y, yaw, t, t0, dop, z0=0., drep=.27, **kw):
    """Pád shora: přiletí s rukama nahoře, ve sněhu podklesne a zvedne se. V sukni jen malý drep, ať kolena neprorazí látku."""
    u = t - t0
    z, v = max(0, dop - u) * 8.5, RODINA[q.druh][0] / .942
    s = kk(u - dop, (-.01, 0.), (.07, 1.), (.42, 0.))
    d = stuj(q, x, y, yaw, z + z0, boky=(0, .06 * s, -drep * s * v), **{**dict(bend=6 + 30 * s, kolena=(0, -1, .1)), **kw})
    if z > 0 or s > .02:
        n = 1 if z > 0 else s
        b, _ = prostor(x, y, yaw, z + z0)
        d["L"], d["R"] = smer(d["L"], b(.46 * v, -.12 * v, 1.35 * v), n), smer(d["R"], b(-.46 * v, -.12 * v, 1.35 * v), n)
    return d


def slurp(q, t, vst, t0, odkud, C, dol=.46, f=0.):
    """Vcucnutí do skla: připlave shora, převrátí se hlavou napřed a natáhne se jako nudle."""
    u = (t - t0) / dol
    if t < vst or u >= 1:
        return
    s, p_ = max(0, u) ** 1.9, kk(t, (vst, 0.), (vst + .30, 1., "o"))
    A_ = V(odkud) + V((.020 * sin(t, 5, f), 0, .48 * (1 - p_) + .015 * sin(t, 7, f)))
    M_ = A_.lerp(C, .45) + V((.05 if odkud[0] > C[0] - .015 else -.05, -.08, .10))
    P = lambda x: A_.lerp(M_, x).lerp(M_.lerp(C, x), x) + V((.030 * math.sin(9 * x + f) * x, 0, 0)) * (1 - x)
    d = (P(min(1, s + .03)) - P(s - .001)).normalized()
    yy = (V((0, 1, 0)) - d * d.y).normalized()                 # obličejem ke kameře
    cil = Matrix((yy.cross(d), yy, d)).transposed().to_quaternion()
    o = R4(26 * sin(t, 4, f), 0, 16 * sin(t, 6, f)).to_quaternion().slerp(cil, kk(u, (-.30, 0.), (.25, 1.)))
    v, st = RODINA[q.druh][0], 1 + 1.5 * min(1, max(0, u) * 1.7)
    n = .225 * (1 - s) ** .5 + .004
    X = T(*P(s)) @ o.to_matrix().to_4x4() @ Matrix.Diagonal((n / st ** .4, n / st ** .4, n * st, 1)) @ T(0, 0, -v * (.6 + .5 * min(1, max(0, u) * 2)))
    r = min(1, max(0, u + .3) * 1.5)
    zahraj(q, lambda t: {**leti(q, t * 1.5, f), **({} if r < .1 else dict(L=(.12, -.12, 1.95 * v / .942 * r + 1.1 * (1 - r)), R=(-.12, -.12, 1.95 * v / .942 * r + 1.1 * (1 - r)), Ld=(0, 0, 1), Rd=(0, 0, 1))), **tvar(t, None, .2, Udiv=1.4, OboNahoru=1.)}, t, X)
