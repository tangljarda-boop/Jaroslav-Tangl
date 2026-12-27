"""
Kubmod – blonďatý kluk s hnědýma očima pro „Guláš od Ježíška“ (Jaramod zmenšený na dítě, nové vlasy a oči).
Uloží postavy/kubmod/.       Spuštění:  blender -b --factory-startup -P gulas_modely.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prani_modely import *          # noqa: E402,F403
from mathutils.bvhtree import BVHTree      # noqa: E402
from prani_modely import kluk       # noqa: E402
from salat_modely import Kroj       # noqa: E402

HRNEC = """
.....X...X......
....X...X...X...
.....X...X...X..
....X...X...X...
................
..GGGGGGGGGGGG..
.G.GGGGGGGGGG.G.
.G.GXGGXGGXGG.G.
..GGGGGGGGGGGG..
...GGGGGGGGGG...
...GGGGGGGGGG...
....GGGGGGGG....
................""".split()
# prameny: kořen, střed, špička, šířka (v mírách Jarpose, hlava má střed asi 0, .01, 1.72)
OFINA = [((-.090, -.050, 1.905), (-.132, -.140, 1.880), (-.122, -.160, 1.778), .066), ((-.052, -.055, 1.925), (-.088, -.168, 1.905), (-.060, -.186, 1.784), .074), ((-.012, -.055, 1.930), (-.036, -.180, 1.912), (.004, -.196, 1.768), .080),
         ((.030, -.055, 1.928), (.020, -.180, 1.908), (.062, -.186, 1.780), .078), ((.068, -.050, 1.918), (.074, -.164, 1.898), (.108, -.166, 1.770), .072), ((.098, -.040, 1.900), (.116, -.128, 1.880), (.148, -.112, 1.772), .064)]
VRCH = [((-.030, -.040, 1.905), (-.046, -.090, 1.965), (-.006, -.134, 1.990), .078), ((.035, -.010, 1.905), (.054, -.040, 1.970), (.104, -.076, 1.990), .078), ((.020, .050, 1.900), (.020, .070, 1.985), (.058, .050, 2.040), .070),
        ((-.040, .060, 1.900), (-.058, .092, 1.962), (-.040, .138, 1.990), .074), ((-.070, .010, 1.890), (-.112, .010, 1.938), (-.160, -.012, 1.950), .074), ((.080, .050, 1.890), (.124, .062, 1.932), (.168, .054, 1.936), .074), ((.010, .110, 1.890), (.016, .160, 1.925), (.044, .208, 1.930), .078)]
BOKY = [((.112, .004, 1.888), (.156, -.004, 1.830), (.158, -.022, 1.735), .072), ((.118, -.040, 1.880), (.156, -.064, 1.815), (.146, -.086, 1.716), .068), ((.122, .040, 1.880), (.166, .046, 1.800), (.158, .026, 1.700), .080), ((.110, .110, 1.870), (.144, .130, 1.770), (.128, .132, 1.655), .084)]
ZADA = [((.050, .140, 1.870), (.060, .196, 1.765), (.040, .188, 1.640), .092), ((-.050, .140, 1.870), (-.060, .196, 1.765), (-.078, .180, 1.646), .092), ((.0, .150, 1.880), (.004, .210, 1.790), (-.012, .202, 1.690), .084)]


def tvar(p):
    """Dětský obličej: kratší spodek hlavy a užší brada."""
    z = 1.50 + (p.z - 1.50) * .78 if p.z < 1.66 else p.z - .16 * .22
    return V((p.x * (1 - .20 * ease(min(1, max(0, (1.585 - p.z) / .085)))), p.y, z))


def ucesat(b, f, pr, N="kubmod", vl=("#DDB063", "#F2D48C"), duh="#6A3A18", boty="#D2493D", vse=None):
    """Rozcuchané vlasy z plných pramenů s ofinou; větší duhovky a zorničky, líčka přitisknutá k obličeji."""
    V1, V2 = mat(N + "_vlasy", vl[0]), mat(N + "_vlasy_sv", vl[1])
    s = Kroj(b, (V2,))
    s.ix[V1] = s.jm.index(N + "_vlasy")
    C = V((0, .012, 1.74))
    vse = vse or OFINA + VRCH + ZADA + [tuple(V((sg * p[0], p[1], p[2])) if i < 3 else p for i, p in enumerate(q)) for q in BOKY for sg in (1, -1)]
    for i, (k0, st, sp, w) in enumerate(vse):
        k0, st, sp = V(k0), V(st), V(sp)
        R = []
        for u, sw in ((0, .8), (.33, 1.), (.68, .74)):         # kvadratická křivka, průřez kosočtverec
            q = k0 * (1 - u) ** 2 + (st * 2 - (k0 + sp) / 2) * 2 * u * (1 - u) + sp * u ** 2
            t = (st - k0).lerp(sp - st, u).normalized()
            n = (q - C)
            n = (n - t * n.dot(t)).normalized()
            e = t.cross(n) * w * sw / 2
            R.append([q + e, q + n * w * sw * .36, q - e, q - n * w * sw * .30])
        s.prsten(R, V2 if i % 3 == 1 else V1, "head", sp)
    s.hotovo()
    jm = [m.name.split(".")[0] for m in f.data.materials]
    kus = {n: {i for q in f.data.polygons if jm[q.material_index] == n for i in q.vertices} for n in ("muz_duhovka", "muz_cerna")}
    for sg in (1, -1):
        D = [i for i in kus["muz_duhovka"] if f.data.vertices[i].co.x * sg > 0]
        for kb in f.data.shape_keys.key_blocks:
            c = sum((kb.data[i].co for i in D), V((0, 0, 0))) / len(D)
            for i in D + [i for i in kus["muz_cerna"] if f.data.vertices[i].co.x * sg > 0]:
                d = kb.data[i].co - c
                kb.data[i].co = c + V((d.x * 1.16, d.y, d.z * 1.16))
    f.data.materials[jm.index("muz_duhovka")] = mat(N + "_duhovka", duh)
    b.data.materials[[m.name.split(".")[0] for m in b.data.materials].index("muz_bila")] = mat(N + "_backory", boty)
    HL = b.vertex_groups["head"].index
    for v in b.data.vertices:
        if v.co.z > 1.50 and sum(g.weight for g in v.groups if g.group == HL) > .5:
            v.co = tvar(v.co)
    for kb in f.data.shape_keys.key_blocks:
        for q in kb.data:
            q.co = tvar(q.co)
    for q, kq in zip(f.data.vertices, f.data.shape_keys.key_blocks[0].data):
        q.co = kq.co
    b.data.update()
    te = BVHTree.FromPolygons([v.co for v in b.data.vertices], [p.vertices for p in b.data.polygons if b.data.materials[p.material_index].name.startswith("muz_kuze")])
    pusa = {i for q in f.data.polygons if jm[q.material_index] in ("muz_pusa", "muz_zuby") for i in q.vertices if f.data.vertices[i].co.z < 1.62}
    KB = f.data.shape_keys.key_blocks                          # pusa těsně k nové bradě
    mez = min(h.y - q.y for n in ("Basis", "Usmev", "Udiv") for q in (KB[n].data[i].co for i in pusa) for h in [te.ray_cast(V((q.x, -.40, q.z)), V((0, 1, 0)))[0]] if h) - .002
    for kb in KB:
        for i in pusa:
            kb.data[i].co.y += mez
    for sg in (1, -1):                                         # růžová líčka leží na kůži
        vs = [v for v in pr.data.vertices if v.co.x * sg > 0]
        c = sum((v.co for v in vs), V((0, 0, 0))) / len(vs)
        h, n, *_ = te.ray_cast(V((sg * .088, -.40, 1.597)), V((0, 1, 0)))
        n = n if n.y < 0 else -n
        q = n.to_track_quat("Y", "Z").to_matrix()
        for v in vs:
            d = v.co - c
            v.co = h + q @ V((d.x * 1.05, d.y * .40, d.z * 1.15))


if __name__ == "__main__":
    kluk("Kubmod", HRNEC, "#2A6CA6", "#E9702B", "#DDB063", "#B07F3C", "#7C5638", (1.24, 1.30), santa=False, pihy=False, navic=ucesat)
