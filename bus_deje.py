"""Vyčte z animace, co má být slyšet: dopady chodidel, jízdu vozidel a skateboardu a jejich vzdálenost od kamery (pro bus_zvuk.py).
blender -b --factory-startup -P bus_deje.py -- část dílů   → bus_out/deje_část.json; potom python3 bus_deje.py spojí části do bus_hlas/deje.json
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if "--" not in sys.argv:
    vse = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, "bus_out", "deje_*.json")))]
    D = {k: sum((d[k] for d in vse), []) for k in ("jizdy", "kroky", "skate")}
    D["kroky"].sort()
    json.dump(D, open(os.path.join(HERE, "bus_hlas", "deje.json"), "w"), separators=(",", ":"))
    print({k: len(v) for k, v in D.items()})
    sys.exit()

ID, N = int(sys.argv[-2]), int(sys.argv[-1])
sys.argv = sys.argv[:1]
from bus_herci import *                     # noqa: E402,F403
import bus_scena as SC                      # noqa: E402

KDO = {"K": K, "M": M, "J": J, "BE": BE, "BA": BA}
VJ = {id(BUS): "BUS", **{id(b): f"bus{i}" for i, b in enumerate(BUSY)}, **{id(v): n for n, v in AUTA.items()}}
jizdy, kroky, skate_ = [], [], []
for zn, a, b in [z for z in SC.ZABERY if z[0] not in ("a5", "c1", "c2")][ID::N]:
    f0, f1 = math.ceil(a * 24 - 1e-6), math.ceil(b * 24 - 1e-6)
    vozy, nohy, sk = {}, {}, []
    for f in range(f0, f1):
        SC.nastav(f / 24)
        bpy.context.view_layer.update()
        c = kam.matrix_world.translation.copy()
        for v in VOZY:
            if not all(o.hide_render for o in v.dily):
                q = v.arm.matrix_world.inverted() @ c            # kamera v prostoru vozu: vzdálenost ke karoserii
                vozy.setdefault(VJ[id(v)], []).append([f, *(round(x, 3) for x in v.arm.matrix_world.translation.xy), round(math.hypot(max(0, abs(q.x) - 1), max(0, abs(q.y) - v.L / 2)), 2)])
        for jm, q in KDO.items():
            if not LIDE[q][0].hide_render:
                w_ = q.arm.matrix_world
                t_ = w_ @ q.arm.pose.bones["hips"].head
                for s in "LR":
                    nohy.setdefault((jm, s), []).append((f, w_ @ q.arm.pose.bones["foot." + s].head, t_.copy(), (t_ - c).length))
        o = VEC["skate"][0]
        if not o.hide_render:
            p = o.matrix_world.translation
            sk.append([f, round(p.x, 3), round(p.y, 3), round((p - c).length, 2)])
    jizdy += [[jm, zn, r] for jm, r in vozy.items()]
    skate_ += [[zn, sk]] if sk else []
    for (jm, s), r in nohy.items():
        drzi = True
        for (g, p0, h0, _), (f, p1, h1, d) in zip(r, r[1:]):     # dopad = chodidlo se proti tělu zastaví
            v, telo = (p1 - p0).length * 24, (h1 - h0).length * 24
            ted = v < max(.7, .45 * telo)
            if ted and not drzi and f - g == 1:
                kroky.append([round(g / 24, 3), jm, round(d, 2), round(telo, 2)])
            drzi = ted
os.makedirs(os.path.join(HERE, "bus_out"), exist_ok=True)
json.dump(dict(jizdy=jizdy, kroky=kroky, skate=skate_), open(os.path.join(HERE, "bus_out", f"deje_{ID}.json"), "w"))
print("HOTOVO", ID, len(kroky))
