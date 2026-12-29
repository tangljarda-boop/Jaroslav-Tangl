"""
Dav na náměstí pro filmy „Silvestr ve světě“: sousedi a děti z dřívějších filmů zapečení do lehkých sítí ve třech pózách
(0 kouká vzhůru na hodiny s kornoutkem kuliček, 1 jí, 2 jásá), část s párty čepičkou. Uloží postavy/dav_es/dav_es.blend.
Spuštění:  blender -b --factory-startup -P snezitko_dav.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

LID = [("Soused_deda", (.90, .115, .90, .31), 1), ("Sousedka_babicka", (.82, .11, .82, .29), 0), ("Sousedka_bezkyne", (.892, .12, .90, .30), 2), ("Zak_cepice", None, 0), ("Zak_kudrny", None, 3), ("Zacka_copanky", None, 4),
       ("Zacka_zrzka", None, 0), ("Jarpos_smokink", (.942, .12, .94, .31), 5), ("Marmodl_saty", (.892, .12, .90, .30), 0), ("Marmodl_kabat", (.892, .12, .90, .30), 1)]
BARVY = {"Jarpos_smokink": (("vlasy", "#1C1512"), ("vousy", "#1C1512"), ("oboci", "#15100E")), "Marmodl_saty": (("vlasy", "#191210"), ("vlasy2", "#241A17")), "Marmodl_kabat": (("vlasy", "#5B2A1A"),)}
PB = [mat(f"dav_p{i}", c, .5) for i, c in enumerate(("#D81E3A", "#F2BE45", "#2D6BE0", "#22C7B8", "#FF5C93", "#8E4DE0"))]
BI, HR = mat("dav_bila", "#FBF8F0", .6), mat("dav_hrozen", "#A8CC48", .2, .1)


def kuzel(o, M, c1, c2):
    n, H, R = 10, .20, .078
    p = lambda a, u: M @ V((R * (1 - u) * math.cos(a), R * (1 - u) * math.sin(a), H * u))
    for j in range(4):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            o.poly([p(a, j / 4), p(b, j / 4), p(b, (j + 1) / 4), p(a, (j + 1) / 4)] if j < 3 else [p(a, .75), p(b, .75), p(0, 1)], c2 if (i + 2 * j) % 5 < 2 else c1)
    return o.ball(p(0, 1), (.022,) * 3, c2, 1)


DAV = []
for i, (N, m, cep) in enumerate(LID):
    nacti(N)
    q = Muz(N)
    m = m or (.538, .069, .525, .225)
    det = m[0] < .6
    casti = [o for o in bpy.data.collections[N].objects if o.type == "MESH" and not o.hide_render]
    for o in casti:
        for x in o.data.materials:
            for c, h in BARVY.get(N, ()):
                if x and x.name.split(".")[0].endswith("_" + c):
                    bsdf(x).inputs["Base Color"].default_value = srgb(h)
    s, v = (.085, .60) if det else (.105, 1.)
    zp = dict(Jarpos_smokink=1.60, Soused_deda=1.53, Sousedka_babicka=1.40).get(N, .985 if det else 1.545)      # výška pusy
    for p in range(3):
        spol = dict(hip=(0, 0, m[0]), fL=(s, 0, m[1], 8, 0), fR=(-s, 0, m[1], -8, 0))
        if p == 0:
            q.poza(**spol, hlava=(0, -20), L=(.10 * v, -.24 * v, zp * .74), R=(-.12 * v, -.20 * v, zp * .70), Ld=(-.5, -.7, .3), Rd=(.6, -.6, .2), Lp=(-.6, .4, .5), pest=(50, 40), Usmev=.8, Udiv=.35, OboNahoru=.5)
        elif p == 1:
            q.poza(**spol, hlava=(0, -4), L=(.10 * v, -.24 * v, zp * .74), R=(-.045 * v, -.235 * v, zp - .055 * v), Ld=(-.5, -.7, .3), Rd=(.35, .3, .9), Lp=(-.6, .4, .5), Rp=(.2, 1, 0), pest=(50, 60), Usmev=.3, Udiv=.7, OboNahoru=.6, Rpole=(-.8, .3, -.6))
        else:
            q.poza(**spol, hlava=(0, -16), L=(.30 * v, -.05, zp + .34 * v), R=(-.27 * v, -.10, zp + .38 * v), Ld=(.25, 0, 1), Rd=(-.2, 0, 1), pest=(12, 12), Usmev=1., Udiv=.8, OboNahoru=.9, Mrk=.5 * (i % 2), Lpole=(.9, .2, -.4), Rpole=(-.9, .2, -.4))
        bpy.context.view_layer.update()
        dg, L = bpy.context.evaluated_depsgraph_get(), []
        for o in casti:
            e = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=False, depsgraph=dg)
            me.transform(o.matrix_world)
            n = bpy.data.objects.new("cast", me)
            sc.collection.objects.link(n)
            L.append(n)
        d = Obj("doplnky")
        if cep:
            M = T_(q.pos["head"]) @ q.G["head"].to_4x4() @ T_(-q.hd["head"]) if False else Matrix.Translation(q.pos["head"]) @ q.G["head"].to_4x4() @ Matrix.Translation(-q.hd["head"])
            top = max(v.co.z for o in casti for v in o.data.vertices)
            kuzel(d, M @ Matrix.Translation((.01, .012, (1.225 if det else top) - .035)) @ Matrix.Rotation(rad(8 * (-1) ** i), 4, "Y"), PB[cep % 6], PB[(cep + 1) % 6])
        if p < 2:
            c = V(q.dlan(".L")) + V((0, -.02, .03))
            d.cyl(c - V((0, 0, .03)), c + V((0, 0, .035)), .022, .036, PB[1], 9)
            for j in range(5):
                d.ball(c + V((.018 * math.cos(j * 1.26), .018 * math.sin(j * 1.26), .040)), (.012,) * 3, HR, 1)
        if d.bm.verts:
            L.append(d.done())
        else:
            d.bm.free()
        bpy.ops.object.select_all(action="DESELECT")
        for o in L:
            o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        bpy.ops.object.join()
        a = bpy.context.view_layer.objects.active
        a.name = a.data.name = f"dav_{i}_{p}"
        DAV.append(a)
        print(a.name, len(a.data.vertices))
os.makedirs(f"{HERE}/postavy/dav_es", exist_ok=True)
bpy.data.libraries.write(f"{HERE}/postavy/dav_es/dav_es.blend", set(DAV), compress=True)
if "--" in sys.argv:                                           # zkušební řada
    for c in [x for x in bpy.data.collections if x.name in [l[0] for l in LID]]:
        for o in c.objects:
            o.hide_render = True
    for j, o in enumerate(DAV):
        o.location = ((j // 3 - 4.5) * .82, 0, 2 * 1.0 - (j % 3) * 2.35)
    W = bpy.data.worlds.new("w")
    sc.world, W.use_nodes = W, True
    bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = srgb("#C9D3E6"), .9
    lampa("S", "SUN", (0, 0, 0), (-.5, .8, -.8), 2.4, "#FFE2C0", angle=.1)
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 1300, 1130, 100, 8
    kam.data.type, kam.data.ortho_scale = "ORTHO", 7.6
    kam.location, kam.rotation_euler = (0, -9, .75), (rad(90), 0, 0)
    r.filepath = sys.argv[-1]
    bpy.ops.render.render(write_still=True)
