"""
Dav pro filmy „Silvestr ve světě“ zapečený do lehkých sítí ve třech pózách. Uloží postavy/dav_<díl>/dav_<díl>.blend.
es: sousedi a děti z dřívějších filmů (0 kouká na hodiny s kornoutkem kuliček, 1 jí, 2 jásá), část s párty čepičkou;
jp: tiché rodiny v kimonech (0 nese lucerničku, 1 má sepjaté ruce, 2 dělá „pšššt!“).
Spuštění:  DIL=es|jp blender -b --factory-startup -P snezitko_dav.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

DIL = os.environ.get("DIL", "es")
LID = [("Soused_deda", (.90, .115, .90, .31), 1), ("Sousedka_babicka", (.82, .11, .82, .29), 0), ("Sousedka_bezkyne", (.892, .12, .90, .30), 2), ("Zak_cepice", None, 0), ("Zak_kudrny", None, 3), ("Zacka_copanky", None, 4),
       ("Zacka_zrzka", None, 0), ("Jarpos_smokink", (.942, .12, .94, .31), 5), ("Marmodl_saty", (.892, .12, .90, .30), 0), ("Marmodl_kabat", (.892, .12, .90, .30), 1)]
BARVY = {"Jarpos_smokink": (("vlasy", "#1C1512"), ("vousy", "#1C1512"), ("oboci", "#15100E")), "Marmodl_saty": (("vlasy", "#191210"), ("vlasy2", "#241A17")), "Marmodl_kabat": (("vlasy", "#5B2A1A"),)}
VARIANTY = [BARVY.get(l[0], ()) for l in LID]
if DIL == "jp":
    CER = (("vlasy", "#17120F"), ("vlasy_sv", "#2B221D"), ("vousy", "#17120F"), ("oboci", "#120E0C"), ("duhovka", "#3A2214"))
    SED_ = (("vlasy", "#CDCFD6"), ("vousy", "#DADBE0"), ("oboci", "#9A9CA6"), ("duhovka", "#3A2214"))
    zena, muz, dite = lambda k_, o1, o2, l_, kv, v: ("Marmodl_jp", (("svetr", k_), ("kimono", k_), ("obi", o1), ("obi2", o2), ("lem", l_), ("kvet", kv), *v)), lambda a, b, v: ("Jarpos_jp", (("svetr", a), ("kalhoty", b), ("jp_lem", b), *v)), lambda a, b: ("Kubmod_jp", (("svetr", a), ("limec", b), *CER))
    LV = [zena("#2F4DA6", "#F08CA8", "#FBF6EA", "#1B2A5E", "#FFD9E6", CER), muz("#74503A", "#432E24", (*CER, ("jp_bila", "#D9C08A"), ("jp_cervena", "#D9C08A"))), dite("#2FA36B", "#12402E"), zena("#7E5CB0", "#EBD9AE", "#5A3F86", "#48306E", "#F3E6FF", SED_), muz("#64837C", "#3E524E", (*SED_, ("jp_bila", "#A9B6C9"), ("jp_cervena", "#A9B6C9"))),
          dite("#F27C9E", "#A8325E"), zena("#1F9690", "#C9362B", "#F4BE4A", "#0F524F", "#FFF1D0", CER), muz("#86303B", "#3E1C24", (*CER, ("jp_bila", "#2B2A3A"), ("jp_cervena", "#2B2A3A"))), ("Mnich_jp", CER)]
    LID = [(n, None if n == "Kubmod_jp" else (.892, .12, .90, .30) if n == "Marmodl_jp" else (.942, .12, .94, .31), None) for n, _ in LV]
    VARIANTY = [v for _, v in LV]
    LAM_, TYC = mat("dav_lampion", "#FF9A4A", .8, 1.7), mat("dav_tycka", "#3A2620", .7)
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


def lucernicka(o, c):
    """Papírová lucernička na tyčce držené v ruce."""
    e = c + V((0, -.20, .16))
    o.cyl(c + V((0, .05, -.04)), e, .008, .007, TYC, 6).cyl(e, e - V((0, 0, .06)), .003, .003, TYC, 3)
    for j, (r0, r1) in enumerate(((.040, .064), (.064, .074), (.074, .074), (.074, .064), (.064, .040))):
        o.cyl(e - V((0, 0, .09 + .034 * j)), e - V((0, 0, .124 + .034 * j)), r0, r1, LAM_, 10)
    return o.cyl(e - V((0, 0, .07)), e - V((0, 0, .09)), .042, .042, TYC, 10).cyl(e - V((0, 0, .26)), e - V((0, 0, .28)), .042, .040, TYC, 10)


def poza_jp(q, p, spol, v, zp):
    """0 drží lucerničku, 1 má sepjaté ruce, 2 prst na rtech."""
    if p == 0:
        q.poza(**spol, hlava=(0, -6), R=(-.15 * v, -.27 * v, zp * .74), L=(.24 * v, -.02, zp * .52), Rd=(.1, -.9, .25), Ld=(.1, -.1, -1), pest=(20, 60), Usmev=.45, OboNahoru=.35)
    elif p == 1:
        q.poza(**spol, hlava=(0, 13), bend=5, L=(.022 * v, -.25 * v, zp * .79), R=(-.022 * v, -.25 * v, zp * .79), Ld=(0, -.25, 1), Rd=(0, -.25, 1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(0, 0), Usmev=.4, Mrk=1., Lpole=(.9, .2, -.5), Rpole=(-.9, .2, -.5))
    else:
        q.poza(**spol, hlava=(0, 5), bend=7, R=(-.030 * v, -.250 * v, zp - .185 * v), L=(.24 * v, -.02, zp * .54), Rd=(.12, .02, 1), Rp=(.3, 1, 0), Ld=(.1, -.1, -1), pest=(20, 92), Usmev=-.2, Udiv=.12, OboNahoru=-.25, Rpole=(-.35, .1, -1))
    for n in (1, 2, 3):                                        # natažený ukazovák
        for c in q.P[f"ukazovak{n}.R"].constraints:
            c.mute = p == 2


DAV = []
for i, (N, m, cep) in enumerate(LID):
    if N not in bpy.data.collections:
        nacti(N)
    q = Muz(N)
    m = m or (.538, .069, .525, .225)
    det = m[0] < .6
    casti = [o for o in bpy.data.collections[N].objects if o.type == "MESH" and not o.hide_render]
    PREB = {}                                                  # stejný kroj v jiných barvách
    s, v = (.085, .60) if det else (.105, 1.)
    zp = dict(Jarpos_smokink=1.60, Soused_deda=1.53, Sousedka_babicka=1.40).get(N, .985 if det else 1.545)      # výška pusy
    for p in range(3):
        spol = dict(hip=(0, 0, m[0]), fL=(s, 0, m[1], 8, 0), fR=(-s, 0, m[1], -8, 0))
        if DIL == "jp":
            poza_jp(q, p, spol, v, zp)
        elif p == 0:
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
        if DIL == "jp" and p == 0:
            lucernicka(d, V(q.dlan(".R")))
        if DIL == "es" and p < 2:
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
        for sl in a.material_slots:
            nm = sl.material.name.split(".")[0] if sl.material else ""
            for c, h in VARIANTY[i]:
                if nm.endswith("_" + c) or nm.startswith(c + "_"):
                    if sl.material not in PREB:
                        PREB[sl.material] = sl.material.copy()
                        b_ = bsdf(PREB[sl.material]).inputs["Base Color"]
                        for l_ in b_.links:                    # vzorek látky by barvu přebil
                            PREB[sl.material].node_tree.links.remove(l_)
                        b_.default_value = srgb(h)
                    sl.material = PREB[sl.material]
                    break
        DAV.append(a)
        print(a.name, len(a.data.vertices))
os.makedirs(f"{HERE}/postavy/dav_{DIL}", exist_ok=True)
bpy.data.libraries.write(f"{HERE}/postavy/dav_{DIL}/dav_{DIL}.blend", set(DAV), compress=True)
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
