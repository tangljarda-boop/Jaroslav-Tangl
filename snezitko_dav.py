"""
Dav pro filmy „Silvestr ve světě“ zapečený do lehkých sítí ve třech pózách. Uloží postavy/dav_<díl>/dav_<díl>.blend.
es: sousedi a děti z dřívějších filmů (0 kouká na hodiny s kornoutkem kuliček, 1 jí, 2 jásá), část s párty čepičkou;
jp: tiché rodiny v kimonech (0 nese lucerničku, 1 má sepjaté ruce, 2 dělá „pšššt!“);
sk: průvod v kiltech (0–2 tři fáze kroku s pochodní, 3 jásá s pochodní nad hlavou, 4 točí ohnivou koulí), dudák a Viking; mesh["plamen"] = kde hoří.
Spuštění:  DIL=es|jp|sk blender -b --factory-startup -P snezitko_dav.py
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
TARTANY = {}
if DIL == "sk":
    import snezitko_sk_tvary as TV         # noqa: E402 – tartan, pochodeň, dudy, přilba, štít
    for jm, nit in (("fia", TV.T_FIA), ("zlu", TV.T_ZLU), ("ora", (("#E8702A", 8), ("#17415A", 4), ("#E8702A", 2), ("#F6EFE0", 1), ("#17415A", 4))),
                    ("tyr", (("#1E9C96", 8), ("#14284F", 4), ("#1E9C96", 2), ("#F3C13A", 1), ("#14284F", 4))), ("cer", TV.T_CER), ("zel", TV.T_ZEL), ("mod", TV.T_MOD), ("sed", (("#8E96AC", 8), ("#2B3350", 5), ("#8E96AC", 2), ("#D01A22", 2), ("#2B3350", 3)))):
        TARTANY[jm] = TV.tartan("dav_tartan_" + jm, nit)
    ZRZ, CRN_, SED_, BLO = (("vlasy", "#C2551E"), ("vlasy2", "#D9692A"), ("vlasy_sv", "#E88A3E"), ("vousy", "#B84C1A"), ("oboci", "#8E3A14")), (("vlasy", "#1E1714"), ("vlasy_sv", "#33271F"), ("vousy", "#1E1714"), ("oboci", "#120E0C")), (("vlasy", "#CDCFD6"), ("vousy", "#DADBE0"), ("oboci", "#9A9CA6")), (("vlasy", "#E3BE6A"), ("vousy", "#DDB35A"), ("oboci", "#B58A3A"))
    LV = [("Jarpos_sk", (("tartan", "cer"), ("svetr", "#1F2233"), ("baret", "#1C1C26"), *CRN_)), ("Marmodl_sk", (("tartan", "fia"), ("vesta", "#3E2463"), ("baret", "#8A4FC4"), *ZRZ)), ("Jarpos_sk", (("tartan", "zel"), ("svetr", "#7A4A2C"), ("baret", "#1C7A4E"), *SED_)), ("Kubmod_sk", (("tartan", "ora"), *ZRZ)),
          ("Marmodl_sk", (("tartan", "tyr"), ("vesta", "#12465A"), ("baret", "#1E9C96"), *BLO)), ("Jarpos_sk", (("tartan", "zlu"), ("svetr", "#2B2B36"), ("baret", "#F2B62A"), *ZRZ)), ("Jarpos_sk", (("tartan", "sed"), ("svetr", "#5A4632"), *BLO)), ("Kubmod_sk", (("tartan", "zlu"), *CRN_)), ("Marmodl_sk", (("tartan", "cer"), ("vesta", "#6A1420"), ("baret", "#D01A22"), *SED_)),
          ("Jarpos_sk", (("tartan", "mod"), ("svetr", "#2A3F7A"), ("baret", "#2C66C9"), *BLO))]
    LID = [(n, None if n == "Kubmod_sk" else (.892, .12, .90, .30) if n == "Marmodl_sk" else (.942, .12, .94, .31), None) for n, _ in LV]
    VARIANTY = [v for _, v in LV]
    DUDAK, VIKING = 0, 6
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


def poza_sk(q, p, m, s, v, zp, i):
    """0–2 krok s pochodní, 3 jásot, 4 ruka nad hlavou s řetězem; dudák má ruce na píšťale."""
    kr = (.17, 0, -.17)[p] * v if p < 3 else 0
    spol = dict(hip=(0, 0, m[0] - .012 * (kr != 0)), fL=(s, -kr, m[1] + (.10 * v if p == 1 else 0), 6, 0 if p != 1 else 24), fR=(-s, kr, m[1], -6, 0))
    if i == DUDAK:
        return q.poza(**spol, hlava=(0, -2), L=(.055, -.285, 1.215), R=(-.010, -.315, 1.075), Ld=(-.7, -.7, 0), Rd=(.7, -.7, 0), Lp=(-.5, .5, .2), Rp=(.5, .5, .2), pest=(58, 58), Usmev=.1, Udiv=.12, Lpole=(1, .2, -.2), Rpole=(-1, .1, -.5))
    dr = dict(R=(-.20 * v, -.30 * v, zp * .84), L=(.29 * v, -.10 * v + kr, zp * .58), Rd=(.05, -1, .10), Rp=(1, 0, 0), Ld=(.1, -.2, -1), pest=(20, 84))
    if p == 3:
        dr = dict(R=(-.30 * v, -.16 * v, zp * 1.22), L=(.30 * v, -.16 * v, zp * 1.12), Rd=(-.05, -.95, .3), Rp=(1, 0, 0), Ld=(.3, -.1, 1), pest=(70, 84), Lpole=(.9, .1, -.4), Rpole=(-.9, .1, -.4))
    if p == 4:
        dr = dict(R=(-.13 * v, -.10 * v, zp * 1.36), L=(.36 * v, -.20 * v, zp * .74), Rd=(0, -.3, 1), Rp=(1, -.3, 0), Ld=(.5, -.6, 0), pest=(20, 88), Rpole=(-.9, .1, -.4), Lpole=(.9, .4, -.4))
    q.poza(**spol, hlava=(0, -4 - 8 * (p >= 3)), Usmev=.9, Udiv=(.25, .15, .25, .75, .35)[p], OboNahoru=.4, **dr)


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
    for p in range(5 if DIL == "sk" else 3):
        spol = dict(hip=(0, 0, m[0]), fL=(s, 0, m[1], 8, 0), fR=(-s, 0, m[1], -8, 0))
        if DIL == "sk":
            poza_sk(q, p, m, s, v, zp, i)
        elif DIL == "jp":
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
            if DIL == "sk" and i == VIKING and "_klobouk" in o.name:
                continue
            e = o.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=False, depsgraph=dg)
            me.transform(o.matrix_world)
            n = bpy.data.objects.new("cast", me)
            sc.collection.objects.link(n)
            L.append(n)
        d, plamen = Obj("doplnky"), None
        if DIL == "sk":
            if i == DUDAK:
                TV.dudy(d, TARTANY["cer"])
            elif p == 4:
                plamen = V(q.dlan(".R")) + V((0, 0, .03))
            else:
                c = V(q.dlan(".R"))
                plamen = TV.pochoden(d, c - V((0, 0, .24 * v)), c + V((0, -.03, .46 * v)), v)
            if i == VIKING:
                H = Matrix.Translation(q.pos["head"]) @ q.G["head"].to_4x4() @ Matrix.Translation(-q.hd["head"])
                TV.prilba(d, H @ Matrix.Translation((0, .012, 1.795)), 1., False)
                TV.stit(d, V(q.dlan(".L")) + V((.02, -.07, .06)))
                TV.kozich(d)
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
        if plamen:
            a.data["plamen"] = tuple(plamen)
        for sl in a.material_slots:
            nm = sl.material.name.split(".")[0] if sl.material else ""
            for c, h in VARIANTY[i]:
                if c == "tartan":
                    if nm.endswith("_tartan"):
                        sl.material = TARTANY[h]
                        break
                    continue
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
    P_ = 5 if DIL == "sk" else 3
    for j, o in enumerate(DAV):
        o.location = ((j // P_ - 4.5) * (1.05 if DIL == "sk" else .82), 0, (2 if P_ == 3 else 4.6) - (j % P_) * 2.35)
    W = bpy.data.worlds.new("w")
    sc.world, W.use_nodes = W, True
    bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = srgb("#C9D3E6"), .9
    lampa("S", "SUN", (0, 0, 0), (-.5, .8, -.8), 2.4, "#FFE2C0", angle=.1)
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 1300, 1130, 100, 8
    kam.data.type, kam.data.ortho_scale = "ORTHO", 7.6 if DIL != "sk" else 12.4
    kam.location, kam.rotation_euler = (0, -9, .75), (rad(90), 0, 0)
    r.filepath = sys.argv[-1]
    bpy.ops.render.render(write_still=True)
