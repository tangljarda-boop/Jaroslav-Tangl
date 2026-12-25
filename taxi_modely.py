"""
Modely pro video „Taxi a kapr“: Jaramod (Jarpos v zimním), kapr s taškou, žluté taxi s černo-oranžovým interiérem.
Uloží je do postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b -P taxi_modely.py
Osy: postavy a kapr koukají k −Y, taxi jede k +X (pravá strana, kde nastupuje Jaramod, je −Y).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

random.seed(24)
CERNA, CERNA2, SEDA = mat("int_cerna", "#1B1D21"), mat("int_tmava", "#2D2E33"), mat("int_seda", "#4A4C54")
ORA, ORA2 = mat("int_oranz", "#E46D3F"), mat("int_oranz_tm", "#A8472A")
SNIH = mat("snih", "#EEF1FA")


def do_sbirky(jmeno, objekty):
    c = bpy.data.collections.new(jmeno)
    sc.collection.children.link(c)
    for o in objekty:
        for d in list(o.users_collection):
            d.objects.unlink(o)
        c.objects.link(o)
    return c


def uloz(jmeno, objekty):
    c = do_sbirky(jmeno, objekty)
    d = f"{HERE}/postavy/{jmeno.lower()}"
    os.makedirs(d, exist_ok=True)
    bpy.data.libraries.write(f"{d}/{jmeno.lower()}.blend", {c}, compress=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objekty:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{d}/{jmeno.lower()}.glb", use_selection=True, export_apply=False, export_animations=False)


# ============================================================================ JARAMOD
def jaramod():
    nacti("Jarpos")
    O = bpy.data.objects
    arm, body, face = O["Jarpos_Kostra"], O["Jarpos"], O["Jarpos_Oblicej"]
    odpoj(arm)
    KAB, KAB2, VIN, BEZ = mat("jara_kabat", "#2F4372"), mat("jara_lem", "#223154"), mat("jara_vinova", "#8E2A3E"), mat("jara_velbloudi", "#CDBA98")
    NOS, TVAR, KAL, BOT = mat("jara_nos", "#D8493F"), mat("jara_tvare", "#E08470"), mat("jara_kalhoty", "#3B3F4C"), mat("jara_boty", "#7A5A3E")
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    jm = [m.name for m in me.materials]
    ix = {}
    for m in (KAB, KAB2, VIN, BEZ, NOS, TVAR, KAL, BOT):
        me.materials.append(m)
        ix[m] = len(me.materials) - 1
    vg = {g.name: g.index for g in body.vertex_groups}
    n = lambda f: jm[f.material_index] if f.material_index < len(jm) else ""
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if n(f) == "muz_cerna" or n(f) == "muz_bila" and f.calc_center_median().z > 1.0], context="FACES")
    trup, rukav = set(), set()
    for f in bm.faces:
        c, q = f.calc_center_median(), n(f)
        if q in ("muz_tricko", "muz_tetovani") or q == "muz_kuze" and .3 < abs(c.x) < .69:
            f.material_index = ix[KAB]
            (rukav if abs(c.x) > .19 else trup).update(f.verts)
        elif q == "muz_kuze" and abs(c.x) >= .69:
            f.material_index = ix[VIN]                         # rukavice
        elif q == "muz_kuze" and c.y < -.12 and abs(c.x) < .02 and c.z < 1.72:
            f.material_index = ix[NOS]
        elif q == "muz_kuze" and c.y < -.05 and 1.63 < c.z < 1.715:
            f.material_index = ix[TVAR]
        elif q == "muz_kalhoty":
            f.material_index = ix[KAL]
        elif q == "muz_bila":
            f.material_index = ix[BOT]
    a, b = V((.17, 0, 1.415)), V((.66, 0, 1.36))
    for v in rukav:                                            # nafouknout rukávy kolem osy paže
        sg = 1 if v.co.x > 0 else -1
        p = V((abs(v.co.x), v.co.y, v.co.z))
        t = (p - a).dot(b - a) / (b - a).length_squared
        r_ = p - (a + (b - a) * t)
        p += r_.normalized() * (.026 if t > .3 else .014)
        v.co = (sg * p.x, p.y, p.z)
    for v in trup - rukav:
        f_ = 1 if v.co.z < 1.42 else .35
        v.co.x *= 1 + .13 * f_
        v.co.y *= 1 + .17 * f_
        v.co.z -= .02 * (v.co.z < .95)
    # sukně kabátu: prstenec pod trup, váží se na pánev i stehna, takže se vsedě ohne s nohama
    hrany = [e for e in bm.edges if e.is_boundary and all(v.co.z < .93 for v in e.verts) and all(v in trup for v in e.verts)]
    for m_, z_, w_, roz in ((KAB, .80, .45, 1.06), (KAB2, .755, .6, 1.0)):
        ex = bmesh.ops.extrude_edge_only(bm, edges=hrany)["geom"]
        for v in (q for q in ex if isinstance(q, bmesh.types.BMVert)):
            v.co.x, v.co.y, v.co.z = v.co.x * roz, v.co.y * roz, z_
            v[dl].clear()
            s_ = min(1, max(0, .5 + v.co.x / .16))
            v[dl][vg["hips"]], v[dl][vg["thigh.L"]], v[dl][vg["thigh.R"]] = 1 - w_, w_ * s_, w_ * (1 - s_)
        for f in (q for q in ex if isinstance(q, bmesh.types.BMFace)):
            f.material_index = ix[m_]
        hrany = [q for q in ex if isinstance(q, bmesh.types.BMEdge) and all(abs(v.co.z - z_) < 1e-4 for v in q.verts)]

    def prsten(rady, m, kost, zav=None):
        """Plášť z prstenců bodů; zav = bod, kterým se nahoře uzavře."""
        R = []
        for rd in rady:
            R.append([bm.verts.new(q) for q in rd])
            for v in R[-1]:
                v[dl][vg[kost]] = 1
        N_ = len(R[0])
        for A, B in zip(R, R[1:]):
            for i in range(N_):
                bm.faces.new((A[i], A[(i + 1) % N_], B[(i + 1) % N_], B[i])).material_index = ix[m]
        if zav is not None:
            t_ = bm.verts.new(zav)
            t_[dl][vg[kost]] = 1
            for i in range(N_):
                bm.faces.new((R[-1][i], R[-1][(i + 1) % N_], t_)).material_index = ix[m]
        return R

    def elipsa(rx, ry, z, cy=.012, N_=12, sklon=0., bok=0.):
        return [(rx * math.sin(w), cy - ry * math.cos(w), z + sklon * math.cos(w) + bok * math.sin(w)) for w in (2 * math.pi * (i + .5) / N_ for i in range(N_))]
    # kulich: ohrnutý lem, kopule, bambule; trochu nakřivo
    prsten([elipsa(.147, .172, 1.795, sklon=.035, bok=.012), elipsa(.166, .192, 1.800, sklon=.035, bok=.012), elipsa(.166, .192, 1.870, sklon=.03, bok=.012), elipsa(.150, .176, 1.876, sklon=.03, bok=.012)], BEZ, "head")
    prsten([elipsa(.151, .177, 1.868, sklon=.03, bok=.012), elipsa(.146, .170, 1.93, sklon=.02), elipsa(.108, .125, 1.985, cy=.02), elipsa(.045, .05, 2.012, cy=.028)], VIN, "head", (.0, .03, 2.018))
    po = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.048, matrix=Matrix.Translation((.004, .034, 2.045)))["verts"]
    for v in po:
        v.co += V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * .006
        v[dl][vg["head"]] = 1
    for f in {f for v in po for f in v.link_faces}:
        f.material_index = ix[BEZ]
    # šála: tlustý faset. prstenec + konec přes hruď s třásněmi
    ro = []
    for i in range(7):
        w = 2 * math.pi * i / 6
        ro.append(elipsa(.128 + .034 * math.cos(w), .128 + .034 * math.cos(w), 1.462 + .042 * math.sin(w), cy=-.002, N_=12, sklon=-.018))
    prsten(ro, VIN, "chest")
    for x0, x1, zz, m_ in ((-.078, -.082, 1.17, VIN),):
        P = [[(x + sx * .042, -.172 - .012 * i - dy, z) for sx, dy in ((-1, 0), (1, 0), (1, -.022), (-1, -.022))] for i, (x, z) in enumerate(((-.060, 1.455), (-.074, 1.36), (-.080, 1.26), (x1, zz)))]
        prsten(P, m_, "chest")
        for j in range(5):
            xx = x1 - .036 + j * .018
            prsten([[(xx + sx * .005, -.206 - dy, z) for sx, dy in ((-1, 0), (1, 0), (1, -.012), (-1, -.012))] for z in (zz + .004, zz - .05 - .008 * (j % 2))], BEZ, "chest")
    # knoflíky a zip
    for z_ in (1.34, 1.22, 1.10, .98):
        prsten([[(.05 + .016 * math.cos(w), y_, z_ + .016 * math.sin(w)) for w in (math.pi * i / 3 for i in range(6))] for y_ in (-.138, -.158)], BEZ, "chest" if z_ > 1.25 else "spine" if z_ > 1.05 else "hips", (.05, -.159, z_))
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index >= len(jm)])
    bm.to_mesh(me)
    bm.free()
    for o, j in ((arm, "Jaramod_Kostra"), (body, "Jaramod"), (face, "Jaramod_Oblicej")):
        o.name = j
    # obrys je v materiálu posledním z původních: po přidání dalších musí posun modifikátoru zůstat na něm
    body.modifiers["Obrys"].material_offset = 0
    mo = body.modifiers["Obrys"]
    me.materials.append(bpy.data.materials["obrys"])
    mo.material_offset = len(me.materials) - 1
    uloz("Jaramod", [arm, body, face])


# ============================================================================ KAPR + TAŠKA
# stanice těla: vzdálenost od čumáku, hřbet, břicho, půlšířka [m]
TELO = [(.000, .010, -.014, .014), (.020, .030, -.028, .030), (.062, .058, -.046, .047), (.115, .086, -.060, .058), (.175, .106, -.068, .062), (.240, .098, -.064, .055), (.310, .070, -.048, .040), (.370, .042, -.034, .023), (.415, .032, -.028, .013), (.440, .034, -.030, .009)]
CASTI = {"telo": 0, "zornice_L": 1, "zornice_P": 2, "vicko_L": 3, "vicko_P": 4, "pysk": 5, "vous": 6, "ploutev": 7, "oko_L": 8, "oko_P": 9}


def kapr():
    HRB, HOR, ZLA, BRI = mat("kapr_hrbet", "#4A4426"), mat("kapr_horni", "#7A6430"), mat("kapr_zlata", "#B08F48"), mat("kapr_bricho", "#E3D0A0")
    HOR2, ZLA2 = mat("kapr_horni2", "#8A7238"), mat("kapr_zlata2", "#C39F55")
    PLO, PLO2, PYS = mat("kapr_ploutev", "#CF7533"), mat("kapr_ploutev2", "#A9582B"), mat("kapr_pysk", "#D9A06A")
    BIL, DUH, CER, TLA = mat("kapr_oko", "#F7F4EA", .4), mat("kapr_duhovka", "#D8932F", .5), mat("kapr_zornice", "#14110D", .3), mat("kapr_tlama", "#5A2A22")
    verts, faces, cast = [], [], []

    def pridej(vs, fs, c):
        o_ = len(verts)
        verts.extend(vs)
        cast.extend([CASTI[c]] * len(vs))
        faces.extend(([o_ + i for i in f], m) for f, m in fs)
    # trup: 12úhelníkové průřezy, šupiny = střídání dvou odstínů
    M_ = 12
    P = []
    for y, hz, dz, w in TELO:
        for i in range(M_):
            a = 2 * math.pi * (i + .5) / M_                    # 0 = hřbet
            c, s = math.cos(a), math.sin(a)
            z_ = (hz if c > 0 else -dz) * math.copysign(abs(c) ** .85, c)
            P.append((w * math.copysign(abs(s) ** .8, s), y, z_))
    F = []
    for j in range(len(TELO) - 1):
        for i in range(M_):
            c = math.cos(2 * math.pi * (i + 1) / M_)
            sud = (i + j) % 2
            m = HRB if c > .8 else (HOR2 if sud else HOR) if c > .2 else (ZLA2 if sud else ZLA) if c > -.65 else BRI
            if j < 2 and c > -.65:
                m = HOR if c > .2 else ZLA
            F.append(((j * M_ + i, j * M_ + (i + 1) % M_, (j + 1) * M_ + (i + 1) % M_, (j + 1) * M_ + i), m))
    F.append((tuple(range(len(P) - M_, len(P))), HOR))
    pridej(P, F, "telo")
    # skřele: tmavší oblouk na boku
    for sg in (1, -1):
        L = [(sg * (.0595 - .004 * abs(i - 2)), .098 + .012 * math.cos((i - 2) * .7), .052 - i * .026) for i in range(5)]
        pridej([V(q) for q in L] + [V((q[0] + sg * .004, q[1] + .010, q[2])) for q in L], [((i, i + 1, i + 6, i + 5), HRB) for i in range(4)], "telo")
    # pysky: vystouplý prstenec, uvnitř tmavá tlama
    N_ = 10
    kr = lambda rx, rz, y: [(rx * math.sin(2 * math.pi * i / N_), y, -.004 + rz * math.cos(2 * math.pi * i / N_)) for i in range(N_)]
    pr = kr(.017, .016, .004) + kr(.021, .019, -.010) + kr(.013, .011, -.016) + kr(.010, .008, -.004)
    pridej(pr, [((r_ * N_ + i, r_ * N_ + (i + 1) % N_, (r_ + 1) * N_ + (i + 1) % N_, (r_ + 1) * N_ + i), PYS) for r_ in range(3) for i in range(N_)] + [(tuple(range(3 * N_, 4 * N_)), TLA)], "pysk")
    for sg in (1, -1):                                         # vousky: dva páry
        for x0, l in ((.019, .036), (.013, .022)):
            a, b, c = V((sg * x0, -.004, -.012)), V((sg * (x0 + l * .5), -.008, -.018)), V((sg * (x0 + l * .75), -.004, -.018 - l * .8))
            q = []
            for p, r_ in ((a, .0032), (b, .0026), (c, .0010)):
                q += [p + V((0, r_, 0)), p + V((r_, -r_, 0)), p + V((-r_, -r_, 0))]
            pridej(q, [((r_ * 3 + i, r_ * 3 + (i + 1) % 3, r_ * 3 + 3 + (i + 1) % 3, r_ * 3 + 3 + i), PYS) for r_ in (0, 1) for i in range(3)], "vous")
    # oči: velké, vystouplé, ať je vidět výraz i zepředu
    for sg, J_ in ((1, "L"), (-1, "P")):
        O_, r_ = V((sg * .040, .050, .040)), .0265
        smer = V((sg * .62, -.78, .06)).normalized()
        B = basis(smer, V((0, 0, 1)))                          # sloupce: vpřed, nahoru, bok
        def koule(uhly, rr, dk):
            return [O_ + B @ V((rr * math.cos(u), rr * math.sin(u) * math.cos(w), rr * math.sin(u) * math.sin(w))) for u in uhly for w in (2 * math.pi * i / dk for i in range(dk))]
        K = koule([0.001, .5, 1.0, 1.5, 2.0], r_, 10)
        pridej(K, [((a_ * 10 + i, a_ * 10 + (i + 1) % 10, a_ * 10 + 10 + (i + 1) % 10, a_ * 10 + 10 + i), BIL) for a_ in range(4) for i in range(10)], "oko_" + J_)
        for uh, rr, m in ((.62, 1.035, DUH), (.36, 1.065, CER)):
            K = koule([uh], r_ * rr, 10) + [O_ + B @ V((r_ * rr * 1.02, 0, 0))]
            pridej(K, [((i, (i + 1) % 10, 10), m) for i in range(10)], "zornice_" + J_)
        K = koule([.13], r_ * 1.10, 6)
        K = [q + B @ V((0, r_ * .20, -sg * r_ * .16)) for q in K]
        pridej(K, [(tuple(range(6)), BIL)], "zornice_" + J_)
        # víčko: čtvrtkoule nad okem, při mrknutí se přetočí dolů
        K = [O_ + B @ (V((math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))) * r_ * 1.13) for el in (.62, 1.0, 1.45) for az in (-1.5 + 3.0 * i / 8 for i in range(9))]
        pridej(K, [((a_ * 9 + i, a_ * 9 + i + 1, a_ * 9 + 10 + i, a_ * 9 + 9 + i), HOR) for a_ in range(2) for i in range(8)], "vicko_" + J_)

    def plout(body_, spice, t=.0035, m=(PLO, PLO2)):
        """Ploutev: body u těla + špice, střídavé paprsky, tenký klín."""
        for i in range(len(body_) - 1):
            a, b, c, d = V(body_[i]), V(body_[i + 1]), V(spice[i + 1]), V(spice[i])
            nn = (b - a).cross(d - a).normalized() * t
            pridej([a + nn, b + nn, c + nn * .3, d + nn * .3, a - nn, b - nn, c - nn * .3, d - nn * .3], [((0, 1, 2, 3), m[i % 2]), ((7, 6, 5, 4), m[i % 2]), ((3, 2, 6, 7), m[i % 2]), ((0, 3, 7, 4), m[i % 2]), ((1, 5, 6, 2), m[i % 2])], "ploutev")
    h = lambda y: float(np.interp(y, [q[0] for q in TELO], [q[1] for q in TELO])) - .006
    d_ = lambda y: float(np.interp(y, [q[0] for q in TELO], [q[2] for q in TELO])) + .006
    ys = [.150, .180, .212, .244, .276, .308, .340]           # dlouhá hřbetní ploutev
    plout([(0, y, h(y)) for y in ys], [(0, y + .022, h(y) + v) for y, v in zip(ys, (.020, .062, .054, .046, .040, .034, .018))])
    zz = [.034, .012, -.010, -.030]                            # ocas do vidlice
    plout([(0, .432, z) for z in zz], [(0, .530 - .028 * (i in (1, 2)), z) for i, z in enumerate((.098, .030, -.028, -.094))])
    plout([(0, y, d_(y)) for y in (.318, .342, .366)], [(0, y + .026, d_(y) - v) for y, v in ((.318, .046), (.342, .034), (.366, .018))])
    for sg in (1, -1):
        plout([(sg * .052, .108, -.022), (sg * .055, .116, -.030), (sg * .053, .124, -.038)], [(sg * .104, .152, -.036), (sg * .100, .170, -.058), (sg * .082, .172, -.074)])
        plout([(sg * .028, .200, -.058), (sg * .026, .214, -.058), (sg * .022, .228, -.056)], [(sg * .058, .232, -.094), (sg * .050, .248, -.098), (sg * .036, .258, -.090)])
    me = bpy.data.meshes.new("Kapr")
    me.from_pydata([V(v) for v in verts], [], [f for f, _ in faces])
    ms = []
    for f, (_, m) in zip(me.polygons, faces):
        if m not in ms:
            ms.append(m)
            me.materials.append(m)
        f.material_index = ms.index(m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.attributes.new("cast", "INT", "POINT").data.foreach_set("value", cast)
    k_ = bpy.data.objects.new("Kapr", me)
    sc.collection.objects.link(k_)
    obrys(k_, .0035)
    # taška: igelitka s uchy, uvnitř voda
    T1, T2, VODA = mat("taska", "#8FBBD9"), mat("taska_pruh", "#F2F1EA"), mat("taska_voda", "#4F86A8", .15)
    bm = bmesh.new()
    rady = [(.000, .105, .058), (.012, .125, .070), (.090, .138, .080), (.175, .146, .084), (.215, .148, .085), (.255, .150, .086), (.330, .158, .090)]
    R = []
    for z_, rx, ry in rady:
        rd = []
        for i in range(12):
            a = 2 * math.pi * (i + .5) / 12
            s_, c_ = math.sin(a), math.cos(a)
            rd.append(bm.verts.new((rx * math.copysign(abs(s_) ** .55, s_) + random.uniform(-.004, .004), ry * math.copysign(abs(c_) ** .6, c_) + random.uniform(-.004, .004), z_ + (random.uniform(-.008, .008) if z_ > .3 else 0))))
        R.append(rd)
    for j, (A_, B_) in enumerate(zip(R, R[1:])):
        for i in range(12):
            bm.faces.new((A_[i], A_[(i + 1) % 12], B_[(i + 1) % 12], B_[i])).material_index = int(j in (3,))
    bm.faces.new(R[0][::-1])
    vn = [bm.verts.new((v.co.x * .96, v.co.y * .96, .285)) for v in R[-2]]
    bm.faces.new(vn).material_index = 2
    me = bpy.data.meshes.new("Taska")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in (T1, T2, VODA):
        me.materials.append(m)
    t_ = bpy.data.objects.new("Taska", me)
    sc.collection.objects.link(t_)
    s = t_.modifiers.new("Tloustka", "SOLIDIFY")
    s.thickness, s.offset = .004, 0
    u = Obj("Taska_ucha")                                      # ucha: počátek je v místě, kde je drží ruka (z = .63)
    for sy in (-1, 1):
        L = [V((x_, sy * y_, z_)) for x_, y_, z_ in ((-.112, .078, .315), (-.110, .066, .46), (-.070, .040, .575), (-.030, .016, .630), (.030, .016, .630), (.070, .040, .575), (.110, .066, .46), (.112, .078, .315))]
        for a, b in zip(L, L[1:]):
            u.cyl(a, b, .009, .009, T2, 5)
    u = u.done()
    cep = Obj("Cepicka").cyl((0, 0, -.004), (0, 0, .016), .044, .044, T2, 9).cyl((0, 0, .014), (.012, 0, .075), .038, .017, mat("cepicka", "#C22F35"), 9)
    cep = cep.cyl((.012, 0, .073), (.044, 0, .098), .017, .008, mat("cepicka", "#C22F35"), 7).ball((.052, 0, .094), (.014,) * 3, T2, 1).done()
    uloz("Kapr", [k_, t_, u, cep])


# ============================================================================ TAXI
XP, XZ, RK, ZK = 1.40, -1.36, .335, .335                       # osy kol, poloměr, výška
KLOUB = V((-.03, -.915, 0))                                    # pant pravých zadních dveří


def sklo():
    """Lehce kouřové sklo s decentním leskem. Odraz oblohy se počítá ze směru pohledu, takže nezrní a dovnitř dál svítí naplno."""
    m = bpy.data.materials.new("taxi_sklo")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_ = lambda t: nt.nodes.new("ShaderNode" + t)
    L_ = nt.links.new
    lp, tr, ti, em, ad, a, out = N_("LightPath"), N_("BsdfTransparent"), N_("BsdfTransparent"), N_("Emission"), N_("AddShader"), N_("MixShader"), N_("OutputMaterial")
    ti.inputs[0].default_value = srgb("#B9C3CF")
    tc, sx, cr = N_("TexCoord"), N_("SeparateXYZ"), N_("ValToRGB")
    L_(tc.outputs["Reflection"], sx.inputs[0])                 # odraz: teplý obzor, studená obloha
    L_(sx.outputs["Z"], cr.inputs[0])
    e = cr.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, srgb("#E8B7A0"), .6, srgb("#8FA9DE")
    L_(cr.outputs[0], em.inputs[0])
    lw, pr, so = N_("LayerWeight"), N_("SeparateXYZ"), N_("Math")
    lw.inputs[0].default_value = .22
    L_(tc.outputs["Object"], pr.inputs[0])                     # dva šikmé pruhy lesku přes tabuli
    sm = N_("Math")
    sm.operation, sm.inputs[2].default_value = "MULTIPLY_ADD", 0
    sm.inputs[1].default_value = 1.35
    L_(pr.outputs["Z"], sm.inputs[0])
    L_(pr.outputs["X"], sm.inputs[2])
    so.operation = "PINGPONG"
    so.inputs[1].default_value = .42
    L_(sm.outputs[0], so.inputs[0])
    mr = N_("MapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    for q, v in zip((1, 2, 3, 4), (.29, .33, .025, .10)):
        mr.inputs[q].default_value = v
    L_(so.outputs[0], mr.inputs[0])
    mi, su = N_("Math"), N_("Math")
    mi.operation, mi.inputs[1].default_value = "MULTIPLY", .30
    L_(lw.outputs["Fresnel"], mi.inputs[0])
    L_(mi.outputs[0], su.inputs[0])
    L_(mr.outputs[0], su.inputs[1])
    L_(su.outputs[0], em.inputs[1])
    L_(ti.outputs[0], ad.inputs[0])
    L_(em.outputs[0], ad.inputs[1])
    L_(lp.outputs["Is Camera Ray"], a.inputs[0])
    L_(tr.outputs[0], a.inputs[1])
    L_(ad.outputs[0], a.inputs[2])
    L_(a.outputs[0], out.inputs[0])
    return m


ZRCATKO = (.42, 0, 1.585)


def zrcadlo():
    m = bpy.data.materials.new("taxi_zrcadlo")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    g, o = nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeOutputMaterial")
    g.inputs["Color"].default_value, g.inputs["Roughness"].default_value = (.93, .95, .97, 1), 0
    nt.links.new(g.outputs[0], o.inputs[0])
    return m


def taxi():
    SKLO = sklo()
    ZL, ZLT, CHR, GUM = mat("taxi_lak", "#E1C44E", .38), mat("taxi_lak_tm", "#B8962F", .5), mat("taxi_chrom", "#C9CEDA", .3), mat("taxi_guma", "#202228")
    BIL, CER = mat("taxi_karo_b", "#F2EFE4"), mat("taxi_karo_c", "#1A1B1F")
    # světla mají jasný střed a tmavší okraj, aby bylo vidět, odkud svítí
    SVE = [mat(f"taxi_svetla{i}", c, em=e) for i, (c, e) in enumerate((("#C98F3C", .55), ("#FFD58A", 2.2), ("#FFF3D2", 11)))]
    CRV = [mat("taxi_brzdy0", "#8E1E1E", em=.5), mat("taxi_brzdy1", "#FF4A38", em=3.2)]
    CED, CED2 = mat("taxi_cedule", "#FFE6A0", em=1.9), mat("taxi_cedule_kraj", "#D9A03F", em=.75)

    def bokZ(x):                                               # horní hrana boku
        return float(np.interp(x, [-2.18, -1.62, 1.02, 2.16], [.93, 1.00, 1.00, .88]))

    def spodek(x):
        for c in (XP, XZ):
            if abs(x - c) < .41:
                return ZK + math.sqrt(.41 ** 2 - (x - c) ** 2) * .98
        return .29

    def bokY(z, x):                                            # vypouklý bok, na koncích zaoblený do čela
        y = float(np.interp(z, [.29, .62, 1.0], [.875, .945, .905]))
        return y - .10 * max(0, (abs(x) - 1.75) / .4) ** 2

    def bok(o, xs, sg, m):
        for a, b in zip(xs, xs[1:]):
            H = []
            for x in (a, b):
                z0, z1 = spodek(x), bokZ(x)
                zs = [z0, max(z0 + .02, .62) if z0 < .62 else z0 + (z1 - z0) * .5, z1]
                H.append([(x, sg * bokY(z, x), z) for z in zs])
            for i in range(2):
                q = [H[0][i], H[1][i], H[1][i + 1], H[0][i + 1]]
                o.poly(q if sg < 0 else q[::-1], m)
    oblouk = lambda c: [c + .41 * math.sin(math.pi * (i / 8 - .5)) for i in range(9)]
    PRED = [.97] + oblouk(XP) + [1.98, 2.16]
    ZAD = [-2.18, -1.98] + oblouk(XZ)
    K = Obj("Taxi_karoserie")
    for sg in (-1, 1):
        bok(K, PRED, sg, ZL)
        bok(K, ZAD, sg, ZL)
        bok(K, [-.03, .97], sg, ZL)
        if sg > 0:
            bok(K, [-.95, -.03], sg, ZL)
        K.box((0, sg * .86, .285), (2.0, .06, .05), CER)      # práh
        for c in (XP, XZ):                                     # tmavá vnitřní strana podběhu
            K.box((c, sg * .60, .62), (.80, .05, .5), CER)

    def kapota(xs, dz):
        for a, b in zip(xs, xs[1:]):
            R = [[(x, sy * w_, bokZ(x) + h_ * dz) for sy, w_, h_ in ((-1, bokY(1, x), 0), (-1, .52, 1), (1, .52, 1), (1, bokY(1, x), 0))] for x in (a, b)]
            for i in range(3):
                K.poly([R[0][i], R[0][i + 1], R[1][i + 1], R[1][i]][::-1], ZL)
    kapota([.98, 1.55, 2.16], .055)
    kapota([-2.18, -1.95, -1.60], .045)
    for x, sg in ((2.16, 1), (-2.18, -1)):                     # čelo a záď
        y = bokY(.62, x)
        zt = bokZ(x)
        dz = .055 if sg > 0 else .045
        q = [(x, -bokY(.29, x), .29), (x, bokY(.29, x), .29), (x + sg * .035, y, .62), (x, bokY(1, x), zt), (x, .52, zt + dz), (x, -.52, zt + dz), (x, -bokY(1, x), zt), (x + sg * .035, -y, .62)]
        K.poly(q if sg > 0 else q[::-1], ZL)
    # střecha a sloupky
    ST = [(.50, .66, 1.665), (.10, .70, 1.715), (-.70, .70, 1.715), (-1.16, .66, 1.665)]
    for (a, ya, za), (b, yb, zb) in zip(ST, ST[1:]):
        for y0, y1, h0, h1 in ((-1, -.55, 0, .045), (-.55, .55, .045, .045), (.55, 1, .045, 0)):
            K.poly([(a, y0 * ya, za + h0), (b, y0 * yb, zb + h0), (b, y1 * yb, zb + h1), (a, y1 * ya, za + h1)][::-1], ZL)
            K.poly([(a, y0 * ya, za + h0 - .035), (b, y0 * yb, zb + h0 - .035), (b, y1 * yb, zb + h1 - .035), (a, y1 * ya, za + h1 - .035)], CERNA2)      # čalounění stropu

    def sloup(p0, p1, sx, sy, m=ZL, m2=CERNA2):
        """Sloupek obdélníkového průřezu, zevnitř tmavý."""
        A = [V(p0) + V((dx * sx, dy * sy, 0)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        B = [V(p1) + V((dx * sx, dy * sy, 0)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            ven = (i == 0) == (p0[1] < 0) if i in (0, 2) else None
            K.poly([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], m if ven is not False else m2)
    for sg in (-1, 1):
        sloup((.99, sg * .84, .99), (.50, sg * .66, 1.68), .040, .030)
        sloup((-.03, sg * .87, .99), (-.03, sg * .69, 1.70), .035, .022)
        q = [(-.97, sg * .885, 1.0), (-1.60, sg * .86, 1.0), (-1.19, sg * .66, 1.68), (-.93, sg * .69, 1.70)]
        for dy, m in ((0, ZL), (-.035, CERNA2)):
            z_ = [(x, y + sg * dy, z) for x, y, z in q]
            K.poly(z_ if (sg > 0) != (dy < 0) else z_[::-1], m)
        K.poly([q[1], (q[1][0], q[1][1] - sg * .035, 1.0), (q[2][0], q[2][1] - sg * .035, 1.68), q[2]], CERNA2)
        K.poly([q[0], q[3], (q[3][0], q[3][1] - sg * .035, 1.70), (q[0][0], q[0][1] - sg * .035, 1.0)], CERNA2)
        K.box((-.03 + .5, sg * .885, 1.0), (1.02, .035, .03), CHR)
        K.box((.74, sg * 1.00, 1.08), (.06, .13, .10), ZL).box((.705, sg * 1.00, 1.08), (.012, .11, .08), CHR).box((.80, sg * .93, 1.03), (.03, .10, .02), CER)      # zrcátka
    # čelo: maska, světla, nárazník, značka
    K.box((2.20, 0, .66), (.03, .74, .17), CER)
    for i in range(7):
        K.box((2.22, -.30 + i * .10, .66), (.02, .018, .15), CHR)
    for sg in (-1, 1):
        K.cyl((2.12, sg * .60, .68), (2.215, sg * .60, .68), .125, .120, CHR, 12)
        for r_, x_, m_ in ((.105, 2.222, SVE[0]), (.080, 2.228, SVE[1]), (.046, 2.234, SVE[2])):
            K.cyl((2.20, sg * .60, .68), (x_, sg * .60, .68), r_, r_ * .94, m_, 12)
        K.box((2.175, sg * .70, .50), (.03, .14, .05), ORA)
        K.box((-2.20, sg * .66, .70), (.04, .17, .15), CRV[0]).box((-2.222, sg * .66, .70), (.012, .105, .085), CRV[1]).box((-2.20, sg * .66, .595), (.035, .17, .04), ORA)
    K.box((2.24, 0, .40), (.10, 1.74, .12), CHR).box((-2.26, 0, .40), (.10, 1.74, .12), CHR)
    K.box((2.295, 0, .40), (.012, .50, .115), BIL).box((-2.315, 0, .40), (.012, .50, .115), BIL)
    K.box((0, 0, .24), (3.6, 1.2, .08), CER)
    # sníh na střeše, kapotě a kufru
    for c, sx, sy, h_ in (((-.72, .02, 1.775), .62, 1.02, .05), ((1.45, .02, 1.005), .50, .82, .04), ((-1.93, -.05, 1.005), .30, .98, .05)):
        b_ = [V((c[0] + sx / 2 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)) * random.uniform(.85, 1.05), c[1] + sy / 2 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) * random.uniform(.9, 1.04), c[2] - .02)) for a in (2 * math.pi * i / 11 for i in range(11))]
        t_ = [V((c[0] + (p.x - c[0]) * .82, c[1] + (p.y - c[1]) * .88, c[2] + h_ * random.uniform(.7, 1.1))) for p in b_]
        K.poly(t_, SNIH)
        for i in range(11):
            K.poly([b_[i], b_[(i + 1) % 11], t_[(i + 1) % 11], t_[i]], SNIH)
    # námraza v rozích čelního a zadního okna
    for sg in (-1, 1):
        K.poly([(.975, sg * .80, 1.03), (.975, sg * .52, 1.03), (.88, sg * .765, 1.17)], SNIH).poly([(-1.585, sg * .82, 1.02), (-1.585, sg * .45, 1.02), (-1.47, sg * .77, 1.20)], SNIH)

    def karo(o, x0, x1, sg, z=.80, n_=None):
        n_ = n_ or max(2, round((x1 - x0) / .06))
        d = (x1 - x0) / n_
        for i in range(n_):
            for j in range(2):
                x, zz = x0 + d * (i + .5), z + (j - .5) * .055
                o.box((x, sg * (bokY(zz, x) + .004), zz), (d, .008, .055), CER if (i + j) % 2 else BIL)
    for sg in (-1, 1):
        karo(K, -.03, .97, sg)
        karo(K, 1.80, 2.04, sg)
        karo(K, -2.04, -1.80, sg)
        if sg > 0:
            karo(K, -.95, -.03, sg)
        K.box((.18, sg * .925, .88), (.13, .02, .025), CHR)
    bmesh.ops.remove_doubles(K.bm, verts=K.bm.verts, dist=2e-4)      # spojené plechy: obrys nevylézá ve spárách
    K = K.done()
    obrys(K, .009)
    # pravé zadní dveře – samostatný objekt s pantem vpředu
    D = Obj("Taxi_dvere")
    bok(D, [-.95, -.49, -.04], -1, ZL)
    karo(D, -.95, -.04, -1)
    for a, b in (((-.945, -.885, 1.0), (-.915, -.695, 1.69)), ((-.065, -.885, 1.0), (-.065, -.695, 1.69)), ((-.915, -.695, 1.69), (-.065, -.695, 1.69))):
        D.cyl(a, b, .026, .026, ZL, 4)
    D.box((-.49, -.885, 1.0), (.90, .035, .03), CHR).box((-.80, -.925, .88), (.13, .02, .025), CHR)
    D.box((-.495, -.845, .66), (.88, .03, .66), CERNA).box((-.50, -.825, .74), (.66, .02, .22), ORA).box((-.45, -.805, .87), (.42, .05, .05), CERNA2)
    D = D.done()
    obrys(D, .009)
    sk_dv = Obj("Taxi_sklo_dveri").poly([(-.945, -.880, 1.0), (-.065, -.880, 1.0), (-.065, -.692, 1.69), (-.915, -.692, 1.69)], SKLO).done()
    G = Obj("Taxi_skla")
    G.poly([(.99, -.81, 1.0), (.99, .81, 1.0), (.50, .64, 1.68), (.50, -.64, 1.68)], SKLO).poly([(-1.59, .83, 1.0), (-1.59, -.83, 1.0), (-1.18, -.64, 1.68), (-1.18, .64, 1.68)], SKLO)
    for sg in (-1, 1):
        for a, b, c_, d_ in ((-.02, .97, .48, -.02),) + (((-.97, -.04, -.04, -.93),) if sg > 0 else ()):
            G.poly([(a, sg * .872, 1.0), (b, sg * (.872 if b < .5 else .835), 1.0), (c_, sg * (.692 if b < .5 else .655), 1.69), (d_, sg * .692, 1.69)][::-sg], SKLO)
    G = G.done()
    # interiér
    I = Obj("Taxi_interier")
    I.box((-.15, 0, .30), (2.9, 1.66, .04), CERNA).box((1.16, 0, .62), (.05, 1.66, .62), CERNA)
    I.box((.98, 0, .92), (.36, 1.66, .15), CERNA).box((.81, 0, .86), (.05, 1.62, .20), CERNA2).box((.782, 0, .86), (.012, 1.60, .035), ORA)
    I.box((.785, .42, .945), (.09, .42, .11), CERNA).box((.77, -.02, .82), (.03, .24, .14), CERNA2)
    for y in (.33, .51):                                       # budíky
        I.cyl((.742, y, .945), (.734, y, .945), .044, .044, mat("taxi_budik", "#FFB45E", em=1.3), 12).box((.731, y, .955), (.003, .006, .036), CERNA)
    I.box((.753, -.02, .85), (.006, .18, .035), mat("taxi_radio", "#8FE0FF", em=1.2))
    for sg, zadni in ((1, True), (-1, False)):
        for x in ((.47,) + ((-.49,) if zadni else ())):        # výplně dveří
            I.box((x, sg * .845, .66), (.92, .03, .66), CERNA).box((x, sg * .825, .74), (.70, .02, .22), ORA).box((x + .04, sg * .805, .87), (.44, .05, .05), CERNA2)
    I.box((-1.40, .86, .66), (.90, .03, .66), CERNA).box((-1.40, -.86, .66), (.90, .03, .66), CERNA)

    def sedadlo(x, y, w, z=.50, hl=.50, vys=.60, sklon=12):
        """Sedák a opěradlo: černé boky, oranžový střed s prošitím."""
        I.box((x, y, z - .07), (hl, w, .15), CERNA, ry=-4).box((x + .01, y, z + .008), (hl * .86, w * .62, .03), ORA, ry=-4)
        R = Ry(-sklon)
        p = V((x - hl / 2 + .02, y, z - .02))
        I.box(p + R @ V((-.02, 0, vys / 2)), (.12, w, vys), CERNA, ry=-sklon).box(p + R @ V((.040, 0, vys / 2 + .02)), (.03, w * .62, vys * .84), ORA, ry=-sklon)
        for i in range(1, 5):
            I.box(p + R @ V((.057, 0, .06 + vys * .84 * i / 5)), (.006, w * .60, .010), ORA2, ry=-sklon)
        I.box(p + R @ V((-.083, 0, vys / 2)), (.01, w * .8, vys * .7), CERNA2, ry=-sklon)
    sedadlo(.02, .42, .60)
    sedadlo(.02, -.42, .60)
    sedadlo(-1.02, .40, .80, z=.49, hl=.54, vys=.62, sklon=14)
    sedadlo(-1.02, -.40, .80, z=.49, hl=.54, vys=.62, sklon=14)
    I.box((-1.52, 0, .985), (.22, 1.60, .04), CERNA2)          # plato pod zadním oknem
    I.cyl((.452, 0, 1.60), (.468, 0, 1.69), .011, .011, CERNA2, 5)
    I.box((-.02, 0, .40), (.55, .16, .18), CERNA2)
    I.done(.012)
    PK = Obj("Taxi_paka").cyl((0, 0, -.03), (0, 0, .10), .055, .022, CERNA2, 8).cyl((0, 0, .05), (0, 0, .33), .012, .010, CHR, 6).cyl((0, 0, .315), (0, 0, .345), .018, .030, ORA, 8).ball((0, 0, .36), (.033, .033, .030), ORA, 1).done()
    PK.location = (.36, .06, .47)
    # zpětné zrcátko: opravdu zrcadlí, scéna si ho natáčí
    ZR = Obj("Taxi_zrcatko").box((.022, 0, 0), (.030, .385, .140), CERNA2).poly([(0, -.180, -.057), (0, -.180, .057), (0, .180, .057), (0, .180, -.057)], zrcadlo()).done(.008)
    ZR.location = ZRCATKO
    # volant
    W_ = Obj("Taxi_volant")
    for i in range(14):
        a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
        W_.cyl((0, .175 * math.cos(a), .175 * math.sin(a)), (0, .175 * math.cos(b), .175 * math.sin(b)), .014, .014, CERNA2, 6)
    for a in (-.15, math.pi + .15, 1.5 * math.pi):
        W_.cyl((.01, 0, 0), (0, .165 * math.cos(a), .165 * math.sin(a)), .013, .011, SEDA, 5)
    W_.cyl((.03, 0, 0), (-.018, 0, 0), .05, .042, ORA, 10).cyl((.02, 0, 0), (.22, 0, 0), .02, .02, CERNA2, 6)
    W_ = W_.done()
    W_.location, W_.rotation_euler = (.60, .42, .965), (0, rad(24), 0)
    # vůně stromeček na zrcátku
    S_ = Obj("Taxi_vune").cyl((0, 0, 0), (0, 0, -.055), .0016, .0016, BIL, 4)
    for z0, r_, h_ in ((-.055, .018, .03), (-.074, .025, .034), (-.096, .032, .038)):
        S_.cyl((0, 0, z0 - h_), (0, 0, z0), r_, .004, mat("vune", "#3E8E6B"), 5)
    S_ = S_.cyl((0, 0, -.148), (0, 0, -.134), .006, .006, ORA2, 5).done()
    S_.location = (.45, 0, 1.53)
    # cedule TAXI na střeše
    C = Obj("Taxi_cedule").box((-.18, 0, 1.750), (.20, .62, .085), CER)
    A = [(-.18 + dx * .085, dy * .28, 1.79) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    B = [(-.18 + dx * .045, dy * .25, 1.96) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        q = [V(A[i]), V(A[(i + 1) % 4]), V(B[(i + 1) % 4]), V(B[i])]
        c_ = sum(q, V()) / 4
        ven = (q[1] - q[0]).cross(q[3] - q[0]).normalized() * .003
        C.poly(q, CED2).poly([c_ + (v - c_) * .86 + ven for v in q], CED)
    C = C.poly(B, CED2).done()
    obrys(C, .007)
    C.location.z = .05
    ob = [K, D, G, sk_dv, I and bpy.data.objects["Taxi_interier"], PK, ZR, W_, S_, C]
    sk = math.degrees(math.atan2(.04, .17))
    for n_, txt, vel, loc, rot, rod, m in (
            ("Taxi_t1", "TAXI", .155, (-.18 + .072, 0, 1.922), (90 - sk, 0, 90), None, CER), ("Taxi_t2", "TAXI", .155, (-.18 - .072, 0, 1.922), (90 - sk, 0, -90), None, CER),
            ("Taxi_t3", "TAXI", .21, (.47, -.952, .615), (90, 0, 0), None, CER), ("Taxi_t4", "TAXI", .21, (.47, .952, .615), (90, 0, 180), None, CER),
            ("Taxi_t5", "TAXI", .21, (-.49, .952, .615), (90, 0, 180), None, CER),
            ("Taxi_z1", "KAPR 2412", .082, (2.303, 0, .40), (90, 0, 90), None, CER), ("Taxi_z2", "KAPR 2412", .082, (-2.323, 0, .40), (90, 0, -90), None, CER)):
        ob.append(napis(n_, txt, vel, loc, m, rot, rod))
    for i, (x, y) in enumerate(((XP, -.80), (XP, .80), (XZ, -.80), (XZ, .80))):
        sg = 1 if y > 0 else -1
        w = Obj(f"Taxi_kolo{i}").cyl((0, -.095, 0), (0, .095, 0), RK, RK, GUM, 14).cyl((0, sg * .080, 0), (0, sg * .102, 0), .205, .19, CHR, 10).cyl((0, sg * .10, 0), (0, sg * .112, 0), .09, .075, ZL, 8)
        for j in range(5):
            a = 2 * math.pi * j / 5
            w.box((.145 * math.cos(a), sg * .103, .145 * math.sin(a)), (.05, .006, .035), CER, ry=-math.degrees(a))
        w = w.done()
        obrys(w, .007)
        w.location = (x, y, ZK)
        ob.append(w)
    koren = bpy.data.objects.new("Taxi", None)
    sc.collection.objects.link(koren)
    for o in ob:
        o.parent = koren
    D.location = KLOUB                                         # pant dveří: počátek objektu na kloub
    for o in (D, sk_dv):
        for v in o.data.vertices:
            v.co -= KLOUB
    sk_dv.parent = D
    uloz("Taxi", [koren] + ob)


if __name__ == "__main__":
    jaramod()
    kapr()
    taxi()
    print("MODELY HOTOVE")
