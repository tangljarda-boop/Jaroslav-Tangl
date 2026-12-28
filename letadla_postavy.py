"""
Letištní oblečení pro sérii „Kočka v letadle“: Jarpos pilot, Kubmod malý letec, Marmodl dispečerka z věže, Pepa z obsluhy dráhy (šedá mikina zůstává), výstroj pro Arnymoda.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P letadla_postavy.py -- pilot | letec | vez | pepa | kocour
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gulas_modely import *          # noqa: E402,F403 – kluk, ucesat, Kroj a s nimi celé šití
from gulas_modely import ucesat     # noqa: E402
from silvestr_modely import *       # noqa: E402,F403
from silvestr_modely import plat    # noqa: E402
from salat_modely import BEZ_J, BEZ_M, DOLE_J, DOLE_M, HLADKA, KRK_J, KRK_M, PAZE_J, PAZE_M, TRUP_J, TRUP_M, bez_masle, na_kocku, pas_kolem      # noqa: E402
from stavba_modely import REF, limec, obrys_material, pasy                  # noqa: E402

KUZ, KUZ2, BER, MOS = "#7C4A2B", "#4E2C1B", "#F3E6CC", mat("let_mosaz", "#E2B04A", .3, metal=.7)      # kůže, tmavší kůže, beránek, mosaz


def kruh(c, r_, n, vz=(0, -1, 0), N_=12):
    """Mnohoúhelník kolem středu c kolmý na směr vz (skla brýlí)."""
    q = V(vz).to_track_quat("Z", "Y").to_matrix()
    return [tuple(V(c) + q @ V((r_ * math.cos(2 * math.pi * i / N_), r_ * math.sin(2 * math.pi * i / N_), n))) for i in range(N_)]


def bryle(s, c, r_, roz, sklon, ram, sklo_, kost, tl=.010):
    """Letecké brýle: dva mosazné kroužky se skly natočenými do stran a můstkem; c = střed mezi skly."""
    for sg in (-1, 1):
        vz = Rx(sklon) @ Rz(sg * 16) @ V((0, -1, 0))
        q = vz.to_track_quat("Z", "Y").to_matrix()
        o_ = V(c) + V((sg * roz, 0, 0))
        s.tor(o_, q @ V((r_, 0, 0)), q @ V((0, r_ * .92, 0)), tl, ram, {kost: 1}, 12, 6)
        if sklo_:
            p = kruh(o_ - vz * .002, r_, 0, vz)
            plat(s, p, sklo_, kost, .004)
    s.kvadr(tuple(V(c) + V((0, -.004, 0))), (roz * .55, .012, .010), ram, kost, rx=sklon)


def pilot():
    a, b, f = svetr("Jarpos", "Jarpos_pilot", ("muz_tricko",), lambda n, c: n == "muz_bila" and c.z > 1, PAZE_J, TRUP_J, (.13, .17), None, KUZ, KUZ2, KRK_J, DOLE_J, HLADKA + HLADKA)
    KOZ, TM, BERA = bpy.data.materials["svetr_jarpos_pilot"], mat("pilot_kuze_tm", KUZ2, .6), mat("pilot_beranek", BER, 1.)
    SAL, ZIP, KAL, BOT, RUK = mat("pilot_sala", "#FBF8F1", .9), mat("pilot_zip", "#C9CED8", .3, metal=.6), mat("pilot_kalhoty", "#39435F"), mat("pilot_boty", "#4A2E1E", .6), mat("pilot_rukavice", "#3A2418", .6)
    bsdf(KOZ).inputs["Roughness"].default_value = .55
    s = Kroj(b, [KOZ, TM, BERA, SAL, ZIP, KAL, BOT, RUK, MOS])
    s.barva(lambda n, c: n.startswith("lem") and c.z < 1.40, TM)                              # pletené náplety dole a na rukávech
    s.barva(lambda n, c: n.startswith("svetr") and c.z > 1.405 and abs(c.x) < .30, TM)        # sedlo přes ramena
    s.barva(lambda n, c: n == "muz_kalhoty", KAL)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BOT)
    s.barva(lambda n, c: n == "muz_kuze" and abs(c.x) > .665, RUK)
    y = -.166
    plat(s, [(-.070, y + .040, 1.500), (0, y - .004, 1.255), (.070, y + .040, 1.500)], SAL, "chest", .012)                       # šála v rozparku
    plat(s, [(-.052, y + .022, 1.470), (.018, y + .022, 1.490), (.034, y - .010, 1.300), (.004, y - .016, 1.262)], SAL, "chest", .012)      # přeložené cípy
    plat(s, [(-.020, y + .014, 1.488), (.058, y + .016, 1.462), (.006, y - .026, 1.275), (-.022, y - .020, 1.330)], SAL, "chest", .012)
    for sg in (-1, 1):                                                                        # beránkové klopy
        p = [(sg * .062, y + .050, 1.515), (sg * .006, y - .012, 1.225), (sg * .070, y - .010, 1.290), (sg * .150, y + .026, 1.420), (sg * .140, y + .056, 1.495)]
        plat(s, p[::sg], BERA, "chest", .026)
        plat(s, [(sg * .056, y - .006, 1.085), (sg * .134, y + .004, 1.085), (sg * .134, y + .004, 1.045), (sg * .095, y - .004, 1.030), (sg * .056, y - .006, 1.045)][::sg], TM, "spine", .012)      # chlopně kapes
        s.koule((sg * .095, y - .010, 1.050), (.010, .007, .010), MOS, "spine")
        s.kvadr((sg * .165, .004, 1.508), (.095, .050, .012), TM, "shoulder" + (".L" if sg > 0 else ".R"), ry=sg * 14)
        for i in range(2):
            s.kvadr((sg * (.150 + .030 * i), .004, 1.519 - .0075 * i), (.010, .046, .008), MOS, "shoulder" + (".L" if sg > 0 else ".R"), ry=sg * 14)
    s.prsten([elipsa(rx, ry, z, .016, 14, sklon=sk) for rx, ry, z, sk in ((.100, .098, 1.488, .014), (.116, .118, 1.530, .022), (.158, .158, 1.512, .022), (.182, .176, 1.462, .014), (.150, .150, 1.440, .008))], BERA, "chest")
    predek(s, ZIP, 1.225, .925, y - .006, y + .002, .012)
    for sg in (-1, 1):                                                                        # křidélka pilota
        plat(s, [(.098 + sg * .008, y - .004, 1.196), (.098 + sg * .044, y + .000, 1.210), (.098 + sg * .040, y - .002, 1.190), (.098 + sg * .010, y - .006, 1.182)][::sg], MOS, "chest", .006)
    s.koule((.098, y - .008, 1.192), (.011, .007, .012), MOS, "chest")
    s.hotovo()
    uloz("Jarpos_pilot", [a, b, f])


def letec():
    """Kubmod: tyrkysová bunda s beránkem, kožená kukla s klapkami přes uši, brýle na čele a oranžová šála."""
    PR = [((-.095, -.085, 1.835), (-.120, -.165, 1.830), (-.112, -.166, 1.755), .062), ((-.050, -.100, 1.845), (-.074, -.186, 1.838), (-.046, -.188, 1.752), .066), ((-.008, -.100, 1.850), (-.026, -.194, 1.842), (.010, -.194, 1.742), .066),
          ((.034, -.100, 1.848), (.026, -.190, 1.838), (.064, -.188, 1.752), .066), ((.078, -.090, 1.840), (.086, -.174, 1.834), (.108, -.168, 1.752), .062)]

    def navic(b, f, pr):
        ucesat(b, f, pr, N="kubmod_letec", vse=PR, boty="#E9702B")
        KU, KT, BE, SA, RUK, SKL, ZIP = mat("kukla_kuze", "#8A4E2B", .55), mat("kukla_kuze_tm", KUZ2, .6), mat("kukla_beranek", BER, 1.), mat("letec_sala", "#F07A2B", .95), mat("letec_rukavice", "#E9702B", .95), mat("kukla_sklo", "#BFE6F2", .12), mat("letec_zip", "#F2C14A", .4)
        s = Kroj(b, [KU, KT, BE, SA, RUK, SKL, ZIP, MOS])
        s.barva(lambda n, c: n.startswith("muz_kuze") and abs(c.x) > .665, RUK)
        C = .012
        # kopule kukly: vepředu nad ofinou, vzadu až na krk
        P = ((1., 1.780, .062), (1.02, 1.820, .040), (.98, 1.870, .022), (.80, 1.920, .010), (.46, 1.955, .004), (.16, 1.968, 0))
        s.prsten([elipsa(.160 * r_, .184 * r_, z, C, 16, sklon=sk) for r_, z, sk in P], KU, "head", (0, C, 1.971))
        s.prsten([elipsa(.170 + d, .194 + d, z, C, 16, sklon=.062) for d, z in ((-.012, 1.758), (.004, 1.762), (.004, 1.796), (-.012, 1.800))], BE, "head")      # beránkový okraj
        for sg in (-1, 1):                                     # klapky přes uši s podšívkou a řemínkem
            for dx, w_, h_, z0, m in ((.150, .118, .150, 1.690, BE), (.164, .100, .132, 1.694, KU)):
                P_ = [(sg * dx, C - w_ / 2, z0 + h_ / 2 + .02), (sg * dx, C + w_ / 2, z0 + h_ / 2 + .02), (sg * dx, C + w_ / 2, z0 - h_ * .2), (sg * dx, C + w_ * .2, z0 - h_ / 2), (sg * dx, C - w_ * .3, z0 - h_ / 2), (sg * dx, C - w_ / 2, z0 - h_ * .1)]
                for sx in ((.012, 0),):
                    A = [s.bm.verts.new((q[0] + sg * sx[0], q[1], q[2])) for q in P_]
                    B = [s.bm.verts.new((q[0] - sg * .006, q[1], q[2])) for q in P_]
                    for v in A + B:
                        v[s.dl][s.vg["head"]] = 1
                    for q in [A, B[::-1]] + [[A[i], B[i], B[(i + 1) % 6], A[(i + 1) % 6]] for i in range(6)]:
                        s.bm.faces.new(q).material_index = s.ix[m]
            s.koule((sg * .180, C - .012, 1.690), (.008, .020, .020), MOS, "head")
            s.kvadr((sg * .158, C - .030, 1.590), (.010, .022, .070), KT, "head", ry=sg * -8)
        s.prsten([elipsa(.166 + d, .190 + d, z, C, 16, sklon=.030) for d, z in ((0, 1.832), (.008, 1.834), (.008, 1.858), (0, 1.860))], KT, "head")      # pásek brýlí
        bryle(s, (0, -.196, 1.866), .044, .052, -16, MOS, SKL, "head", .0105)
        # beránkový límec, šála, zip a kapsy bundy
        y = -.166
        s.prsten([elipsa(rx, ry, z, .010, 14, sklon=sk) for rx, ry, z, sk in ((.100, .098, 1.462, .010), (.122, .122, 1.500, .016), (.168, .162, 1.486, .016), (.186, .174, 1.440, .010), (.150, .146, 1.424, .006))], BE, "chest")
        sala(s, 1.488, .112, SA, SA, -.186)
        predek(s, ZIP, 1.36, .93, y - .006, y - .006, .016)
        for sg in (-1, 1):
            s.kvadr((sg * .100, y - .002, 1.050), (.080, .016, .085), KT, "spine", ry=sg * 4)
            s.kvadr((sg * .100, y - .010, 1.086), (.086, .016, .026), BE, "spine", ry=sg * 4)
        s.hotovo()
    kluk("Kubmod_letec", None, "#1C8C93", "#E9702B", "#DDB063", "#B07F3C", "#4A4E63", (1.24, 1.30), santa=False, pihy=False, navic=navic, rady=HLADKA + HLADKA)


def vez():
    """Marmodl v uniformě řídící věže: sako se zlatými proužky, košile, tyrkysový šátek, sluchátka s mikrofonem."""
    a, b, f = svetr("Marmodl", "Marmodl_vez", ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.10, .14), None, "#263766", "#263766", KRK_M, DOLE_M, HLADKA + HLADKA)
    SAK, KLO, KOS, SAT, KAL, BOT = bpy.data.materials["svetr_marmodl_vez"], mat("vez_klopa", "#34487F", .7), mat("vez_kosile", "#F8F6F0", .9), mat("vez_satek", "#1FA3A0", .7), mat("vez_kalhoty", "#1D2A50"), mat("vez_boty", "#15161C", .35)
    SLU, SLU2 = mat("vez_sluchatka", "#2A2C36", .5), mat("vez_polstar", "#F07A2B", .8)
    s = Kroj(b, [SAK, KLO, KOS, SAT, KAL, BOT, SLU, SLU2, MOS])
    bez_masle(f)
    s.barva(lambda n, c: n.startswith("lem") and c.z < 1.30, SAK)
    s.barva(lambda n, c: n.startswith("lem") and c.z >= 1.30, KOS)
    s.barva(lambda n, c: n in ("zena_dzinsy", "zena_dzinsy_manzeta"), KAL)
    s.barva(lambda n, c: n in ("zena_ruzova_svetla", "zena_magenta", "zena_bila") and c.z < .3, BOT)
    y = -.150
    plat(s, [(-.062, y + .040, 1.385), (0, y - .002, 1.135), (.062, y + .040, 1.385)], KOS, "chest", .010)
    for sg in (-1, 1):
        p = [(sg * .058, y + .034, 1.392), (sg * .004, y - .010, 1.120), (sg * .052, y - .010, 1.200), (sg * .104, y + .014, 1.330)]
        plat(s, p[::sg], KLO, "chest", .014)
    s.koule((0, y + .010, 1.352), (.030, .018, .020), SAT, "chest")                             # šátek uvázaný na uzel
    s.tor((0, .004, 1.378), (.088, 0, 0), (0, .086, .012), .017, SAT, {"neck": .4, "chest": .6})
    for sg in (-1, 1):
        plat(s, [(sg * .008, y + .002, 1.350), (sg * .056, y + .008, 1.330), (sg * .040, y - .002, 1.292), (sg * .004, y - .006, 1.330)][::sg], SAT, "chest", .010)
    for z_ in (1.095, 1.035, .975):
        s.koule((0, y - .010, z_), (.013, .008, .013), MOS, "spine" if z_ > 1.0 else "hips")
    P = [V(q) for q in PAZE_M]
    o_ = (P[2] - P[1]).normalized()
    for sg, st in ((1, ".L"), (-1, ".R")):                     # zlaté proužky na rukávech, nárameníky
        e = o_.cross(V((0, 1, 0))).normalized()
        for d in (.050, .076, .102):
            c = P[2] - o_ * d
            s.tor((sg * c.x, c.y, c.z), (sg * e.x * .058, 0, e.z * .058), (0, .058, 0), .0065, MOS, {"forearm" + st: 1}, 10, 4)
        s.kvadr((sg * .150, .004, 1.392), (.080, .050, .012), KLO, "shoulder" + st, ry=sg * 30)
        for i in range(3):
            s.kvadr((sg * (.132 + .020 * i), .004, 1.411 - .0115 * i), (.007, .046, .008), MOS, "shoulder" + st, ry=sg * 30)
    s.kvadr((-.078, y - .002, 1.215), (.050, .008, .030), KOS, "chest", rx=-4), s.kvadr((-.078, y - .007, 1.222), (.044, .004, .008), SAT, "chest", rx=-4)      # jmenovka
    # sluchátka: most přes hlavu, mušle na uších, mikrofon u pusy
    M_ = [(.166 * math.cos(w), .026, 1.600 + .186 * math.sin(w)) for w in (math.pi * i / 10 for i in range(11))]
    for p, q in zip(M_, M_[1:]):
        c, d = (V(p) + V(q)) / 2, V(q) - V(p)
        s.kvadr(tuple(c), (d.length * 1.08, .030, .014), SLU, "head", ry=-math.degrees(math.atan2(d.z, d.x)))
    for sg in (-1, 1):
        s.koule((sg * .152, .018, 1.585), (.020, .044, .052), SLU2, "head", 2), s.koule((sg * .170, .018, 1.585), (.018, .034, .042), SLU, "head", 2)
    for p, q in (((.166, -.010, 1.560), (.140, -.095, 1.505)), ((.140, -.095, 1.505), (.078, -.152, 1.488))):
        c, d = (V(p) + V(q)) / 2, V(q) - V(p)
        R_ = d.to_track_quat("X", "Z").to_euler()
        s.kvadr(tuple(c), (d.length, .008, .008), SLU, "head", rz=math.degrees(R_.z), ry=math.degrees(R_.y))
    s.koule((.070, -.156, 1.487), (.016, .012, .012), SLU2, "head")
    s.hotovo()
    uloz("Marmodl_vez", [a, b, f])


def pepa():
    """Pepamodl z models/pepamodl: šedá mikina i čepice zůstávají, přibyla rozepnutá reflexní vesta, chrániče sluchu, rukavice a boty."""
    with bpy.data.libraries.load(f"{HERE}/models/pepamodl/pepamodl_rig.blend") as (q, w):
        w.objects = ["kostra", "pepamodl", "pepamodl_obrys"]
    arm, body, ob_ = w.objects
    for o in w.objects:
        sc.collection.objects.link(o)
        o.animation_data_clear()
    bpy.data.materials["obrys"].name = "pepa_linka_oci"        # jiný „obrys“, než mají ostatní postavy
    obrys_material()
    body.data.shape_keys.animation_data_clear()
    for q in arm.pose.bones:
        q.bone.use_inherit_rotation = True
        for c in list(q.constraints):
            q.constraints.remove(c)
        q.rotation_mode, q.rotation_quaternion, q.location = "QUATERNION", (1, 0, 0, 0), (0, 0, 0)
    arm.name, body.name, ob_.name = "Pepamodl_Kostra", "Pepamodl", "Pepamodl_obrys"
    VES, RUK, BOT = mat("pepa_vesta", "#D9EE1F", .8), mat("pepa_rukavice", "#F07A2B", .9), mat("pepa_boty", "#6B4A32")
    CHR, CHR2 = mat("pepa_chranice", "#E33B2E", .4), mat("pepa_chranice_tm", "#23252C", .6)
    jm = [m.name for m in body.data.materials]
    body.data.materials[jm.index("boty_bile")] = BOT
    body.data.materials.append(RUK)
    for p in body.data.polygons:
        if jm[p.material_index] == "kuze" and abs(p.center.x) > .53:
            p.material_index = len(body.data.materials) - 1
    me = bpy.data.meshes.new("Pepamodl_bunda")
    ob = bpy.data.objects.new("Pepamodl_bunda", me)
    sc.collection.objects.link(ob)
    for g in body.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    bm = bmesh.new()
    bm.from_mesh(body.data, use_shape_key=False)
    for _ in list(bm.verts.layers.shape):
        bm.verts.layers.shape.remove(bm.verts.layers.shape[0])
    dl = bm.verts.layers.deform.verify()
    kapuce, hotovo = set(), set()                              # samostatné kusy kolem krku (kapuce, výstřih) do vesty nepatří
    for f0 in bm.faces:
        if f0 in hotovo:
            continue
        kus, fr = {f0}, [f0]
        while fr:
            for h_ in (h for e_ in fr.pop().edges for h in e_.link_faces):
                if h_ not in kus:
                    kus.add(h_), fr.append(h_)
        hotovo |= kus
        if min(v.co.z for f in kus for v in f.verts) > 1.22 and max(abs(v.co.x) for f in kus for v in f.verts) < .185:
            kapuce |= kus

    def beru(f):
        c, q = f.calc_center_median(), jm[f.material_index] if f.material_index < len(jm) else ""
        return q == "mikina_seda" and f not in kapuce and abs(c.x) < .30 and .85 < c.z < 1.46
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not beru(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    for co, no in (((.172, 0, 0), (1, 0, 0)), ((-.172, 0, 0), (-1, 0, 0)), ((0, 0, .945), (0, 0, -1)), ((0, 0, 1.415), (0, 0, 1))):      # rovný střih: průramky, dolní a horní lem
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=co, plane_no=no, dist=1e-5, clear_outer=True)
    for v in bm.verts:
        s_, h = V((v.co.x, v.co.y * 1.3, 0)), min(1, max(0, (v.co.z - 1.30) / .10))      # na ramenou vesta leží, dole odstává
        v.co += (s_.normalized() * (.026 - .020 * h) if s_.length > 1e-4 else V()) + V((-math.copysign(.012 * h, v.co.x), 0, .010 * h))
    ix = {}
    for i, m in enumerate((VES, REF, CHR, CHR2)):
        me.materials.append(m)
        ix[m] = i
    for f in bm.faces:
        f.material_index = 0
    pasy(bm, list(bm.faces), [(V((0, 0, z)), V((0, 0, 1))) for z in (1.00, 1.055, 1.13, 1.185)] + [(V((x, 0, 0)), V((1, 0, 0))) for x in (-.125, -.085, -.052, .052, .085, .125)],
         lambda c: 1.00 < c.z < 1.055 or 1.13 < c.z < 1.185 or (c.z > 1.185 and .085 < abs(c.x) < .125), 1)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0 and abs(f.calc_center_median().x) < .052], context="FACES")      # vepředu rozepnutá
    H_ = body.vertex_groups["head"].index

    def nov(q):
        v = bm.verts.new(q)
        v[dl][H_] = 1
        return v

    def kus_(vs, mm):
        for v in vs:
            v[dl][H_] = 1
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = ix[mm]
    M_ = [(.142 * math.cos(w), .004, 1.690 + .200 * math.sin(w)) for w in (math.pi * i / 10 for i in range(11))]
    for p, q in zip(M_, M_[1:]):                               # chrániče sluchu přes čepici
        c, d = (V(p) + V(q)) / 2, V(q) - V(p)
        kus_(bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Ry(-math.degrees(math.atan2(d.z, d.x))).to_4x4() @ Matrix.Diagonal((d.length * 1.08, .032, .012, 1)))["verts"], CHR2)
    for sg in (-1, 1):
        for x, r_, m in ((.136, (.018, .042, .050), CHR2), (.152, (.022, .038, .046), CHR)):
            kus_(bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=Matrix.Translation((sg * x, .004, 1.655)) @ Matrix.Diagonal((*r_, 1)))["verts"], m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials["obrys"])
    ob.parent = arm
    ob.modifiers.new("Armature", "ARMATURE").object = arm
    t = ob.modifiers.new("Tloustka", "SOLIDIFY")
    t.thickness, t.offset = .010, 1
    m_ = ob.modifiers.new("Obrys", "SOLIDIFY")
    m_.thickness, m_.offset, m_.use_flip_normals, m_.use_rim, m_.material_offset = .008, 1, True, False, 4
    uloz("Pepamodl_letiste", [arm, body, ob_, ob])


def kocour():
    """Arnymod jako ostraha dráhy: oranžová vesta, bílá šála, letecké brýle na oči i na čelo."""
    nacti("Arny_vystroj"), nacti("Arnymod")
    v = O["Arny_vystroj"]
    bm = bmesh.new()
    bm.from_mesh(v.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if v.data.materials[f.material_index].name.startswith("arny_helma")], context="FACES")
    bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context="VERTS")
    bm.to_mesh(v.data)
    bm.free()
    v.name = "Arny_vesta"
    for c in list(v.users_collection):
        c.objects.unlink(v)
    KR, SKL, PAS = mat("arny_bryle", "#E2B04A", .3, metal=.6), mat("arny_sklo", "#BFE6F2", .1), mat("arny_pasek", "#3A2418", .6)
    BIL, CER = mat("arny_bila_sala", "#FBF6EA", .95), mat("arny_prouzek", "#D8322E", .95)

    def na(R_, c0):
        def bod(p):
            return tuple(V(c0) + R_ @ (V(p) - V((0, -.120, .400))))

        def g(o):
            H_ = lambda z, k_: [bod((math.copysign(abs(math.sin(w)) ** .7, math.sin(w)) * .103 * k_, -.120 - math.copysign(abs(math.cos(w)) ** .8, math.cos(w)) * .102 * k_, z)) for w in (2 * math.pi * (i + .5) / 16 for i in range(16))]
            pas_kolem(o, [H_(.388, 1.), H_(.390, 1.05), H_(.412, 1.05), H_(.414, 1.)], PAS)
            for sg in (-1, 1):
                vz = R_ @ Rz(sg * 20) @ V((0, -1, 0))
                q, c = vz.to_track_quat("Z", "Y").to_matrix(), V(bod((sg * .053, -.226, .401)))
                N_, K_ = 14, 6
                pas_kolem(o, [[tuple(c + q @ V(((.0455 + .0095 * math.cos(p)) * math.cos(w), (.0455 + .0095 * math.cos(p)) * math.sin(w), .0125 * math.sin(p)))) for w in (2 * math.pi * i / N_ for i in range(N_))] for p in (2 * math.pi * j / K_ for j in range(K_ + 1))], KR)
                o.poly([tuple(c + q @ V((x, y, .006))) for x, y in ((-.030, .012), (-.012, .030), (-.004, .027), (-.027, .004))], SKL)      # odlesk
            p0, p1 = V(bod((-.012, -.238, .402))), V(bod((.012, -.238, .402)))
            o.cyl(p0, p1, .006, .006, KR, 6)
        return g

    def sala_k(o):
        pas_kolem(o, [elipsa(.088 + .022 * math.cos(w), .090 + .022 * math.cos(w), .292 + .022 * math.sin(w), -.108, 12, .012) for w in (2 * math.pi * i / 6 for i in range(7))], BIL)
        o.ball((.062, -.030, .300), (.026, .020, .022), BIL, 1)
    oci = na_kocku("Arny_bryle", "head", na(I3, (0, -.120, .400)))
    celo = na_kocku("Arny_bryle_celo", "head", na(Rx(-30), (0, -.128, .444)))
    sal = na_kocku("Arny_sala_bila", "neck", sala_k)
    for o in (oci, celo, sal):
        obrys(o, .0035)
        o.modifiers.move(o.modifiers.find("Armature"), 0)
    for o in (O["Arnymod_Kostra"], O["Arnymod"], O["Arnymod_Oblicej"]):
        for c in list(o.users_collection):
            c.objects.unlink(o)
    uloz("Arny_letec", [v, oci, celo, sal])


if __name__ == "__main__":
    globals()[sys.argv[sys.argv.index("--") + 1]]()
