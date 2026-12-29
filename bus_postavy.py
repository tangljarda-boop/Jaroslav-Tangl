"""
Postavy pro film „Ujíždí mi autobus!“: Kubmod v prošívané bundě, kachním pyžamu a pantoflích, Arnyho batůžek,
čtyři spolužáci a tři sousedé v mikinách (děda, babička, běžkyně). Všechny jsou ušité na kostrách Jarpose, Marmodl a Kubmoda.
Uloží postavy/<jméno>/<jméno>.blend a .glb.     Spuštění:  blender -b --factory-startup -P bus_postavy.py -- jméno …
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letadla_postavy import *          # noqa: E402,F403 – kluk, ucesat, Kroj, svetr a celé šití
from svycarsko_modely import PESINKA, copanky, klobouk, knir, kus, na_hlave, nalady, plocha, zena          # noqa: E402

M_ = bpy.data.materials
POHYB = ((0, 0), (.22, .8), (.5, 1), (.78, .8), (1, 0))           # nafouklý pruh: místo, vyboulení


def uloz_znovu(N, objekty):
    """Uloží postavu, kterou už jednou uložila zděděná funkce (stejné jméno sbírky)."""
    bpy.data.collections.remove(bpy.data.collections[N])
    uloz(N, objekty)


# ============================================================================ střihy
def trup(q):
    """Váhy trupu plynule podle výšky (v mírách Jarpose)."""
    for z0, z1, dole, nahore in ((1.12, 1.28, "spine", "chest"), (.96, 1.12, "hips", "spine")):
        if q.z > z1:
            return {nahore: 1}
        if q.z > z0:
            u = (q.z - z0) / (z1 - z0)
            return {nahore: u, dole: 1 - u}
    return {"hips": 1}


def trup_m(q):
    """Totéž pro Marmodl, má trup o kus níž."""
    return trup(V((q.x, q.y, 1.25 + (q.z - 1.14) * 1.05)))


def prosivana(s, m, paze=PAZE_J, Z=(1.440, .905), n=5, rx=.200, ry=.164, b=.018, vaha=trup, rukavy=True, r_=(.074, .066), ram=.86):
    """Prošívaná bunda: nafouklé pruhy kolem trupu a rukávů."""
    h = (Z[0] - Z[1]) / n
    for i in range(n):
        s.prsten([elipsa((rx + b * d) * (ram + (1 - ram) * t if i == 0 else 1), (ry + b * d) * (ram + .04 + (.96 - ram) * t if i == 0 else 1), Z[0] - h * (i + t), .004, 16) for t, d in POHYB], m, vaha)
    A = [V(p) for p in paze]
    for sg, st in ((1, ".L"), (-1, ".R")) if rukavy else ():
        for a, c, kost, us, rr, kon in ((A[0], A[1], "upper_arm", 3, r_[0], 1.), (A[1], A[2], "forearm", 2, r_[1], .84)):
            e = (c - a).normalized().cross(V((0, 1, 0))).normalized()
            for i in range(us):
                R = []
                for t, d in POHYB:
                    p, q = a.lerp(c, (i + t) / us * kon), rr + .012 * d
                    R.append([(sg * (p.x + e.x * q * math.cos(w)), p.y + q * math.sin(w), p.z + e.z * q * math.cos(w)) for w in (2 * math.pi * j / 10 for j in range(10))])
                s.prsten(R, m, kost + st)


def kapuce(s, m, m2, z, r_=.100):
    """Stažená kapuce: měkký límec kolem krku a váček na zádech; m2 = podšívka."""
    R = [elipsa(r_ * a, r_ * b, z + dz, cy, 14, sklon=-sk) for a, b, dz, cy, sk in ((.92, .90, -.010, .004, .006), (1.02, 1.00, .030, .008, .016), (1.22, 1.22, .052, .018, .030), (1.58, 1.62, .026, .044, .054), (1.66, 1.82, -.036, .056, .062), (1.34, 1.52, -.090, .052, .050))]
    s.prsten(R[:3], m2, "chest"), s.prsten(R[2:], m, "chest")


def mikina(s, m, tk, z, y, zk, kost="hips"):
    """Klokaní kapsa a dvě tkaničky; z = výkres pod krkem, zk = výška kapsy, y = předek trupu."""
    plat(s, [(-.112, y + .010, zk - .070), (.112, y + .010, zk - .070), (.112, y + .010, zk + .005), (.062, y + .004, zk + .072), (-.062, y + .004, zk + .072), (-.112, y + .010, zk + .005)], m, kost, .014)
    for sg in (-1, 1):
        s.kvadr((sg * .034, y - .004, z - .060), (.009, .009, .120), tk, "chest", ry=-sg * 5), s.kvadr((sg * .040, y - .005, z - .126), (.013, .012, .018), tk, "chest")


def kuze(objekty, jm, barva, tmava):
    """Jiný odstín kůže, víček a tváří."""
    for o in objekty:
        for i, m in enumerate(o.data.materials):
            n = m.name.split(".")[0]
            if n in ("muz_kuze", "zena_kuze", "muz_tetovani"):
                o.data.materials[i] = mat(jm + "_kuze", barva)
            elif n in ("muz_vicko", "zena_vicko", "kluk_tvare"):
                o.data.materials[i] = mat(jm + "_kuze_tm", tmava)


def oci(f, jm, duhovka=None, oboci=None, rty=None):
    for i, m in enumerate(f.data.materials):
        n = m.name.split(".")[0]
        for konec, b in (("duhovka", duhovka), ("oboci", oboci), ("rty_v", rty)):
            if b and n.endswith(konec):
                f.data.materials[i] = mat(f"{jm}_{konec}", b)


def stred_oci(f):
    """Střed mezi duhovkami a rozestup očí."""
    j = next(i for i, m in enumerate(f.data.materials) if "duhovka" in m.name)
    P = [f.data.vertices[i].co for q in f.data.polygons if q.material_index == j for i in q.vertices]
    x = sum(abs(p.x) for p in P) / len(P)
    return V((0, min(p.y for p in P), sum(p.z for p in P) / len(P))), x


def zatylek(s, m, vaha="head"):
    """Vlasy i na zátylku."""
    plocha(s, [[(rx * math.sin(w), .012 - ry * math.cos(w), z) for w in (math.radians(96 + 168 * i / 12) for i in range(13))] for z, rx, ry in ((1.735, .147, .168), (1.670, .143, .166), (1.605, .122, .150), (1.550, .100, .130))], m, vaha)


def ohon(s, P, m, kosti, K=7):
    """Culík: prstence podle bodů (x, y, z, poloměr); kosti = jméno kosti pro každý bod."""
    P = [(V(p[:3]), p[3]) for p in P]
    R = []
    for i, (p, r_) in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]).normalized()
        e = t.cross(V((1, 0, 0))).normalized()
        R.append([p + (V((1, 0, 0)) * math.cos(w) + e * math.sin(w)) * r_ for w in (2 * math.pi * j / K for j in range(K))])
    for i, (a, b) in enumerate(zip(R, R[1:])):
        s.prsten([a, b], m, kosti[i], tuple(P[-1][0] + (P[-1][0] - P[-2][0]) * .3) if i == len(R) - 2 else None)


# ============================================================================ KUBMOD
def kachnicky(jm, zaklad="#9CCBEA"):
    """Pyžamová látka: žluté kachničky, 16 × 80 oček, vzor po 16 × 12."""
    px, W, H = 20, 16, 84
    y, x = np.mgrid[0:H * px, 0:W * px] / px
    im = np.empty((H * px, W * px, 4))
    im[...] = srgb(zaklad)
    for sx, sy, sm in ((4, 3, 1), (12, 9, -1)):
        dx, dy = (((x - sx + 8) % 16) - 8) * sm, ((y - sy + 6) % 12) - 6
        e = lambda cx, cy, a, b: ((dx - cx) / a) ** 2 + ((dy - cy) / b) ** 2 < 1
        for tvar_, c in ((e(.2, .6, 2.7, 1.65) | e(-1.7, -1.5, 1.4, 1.4) | ((dx > 1.6) & (dx < 3.6) & (dy < .8) & (dy > 1.4 - dx * .85)), "#FFD23F"), (e(.6, .6, 1.4, .8), "#F2B01E"), (e(-3.4, -1.25, 1.0, .45), "#F07A2B"), (e(-2.0, -1.85, .28, .32), "#1B1C22")):
            im[tvar_] = srgb(c)
    img = bpy.data.images.new(jm, W * px, 80 * px, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(im[:80 * px][::-1].astype(np.float32).ravel())
    img.pack()
    m = mat(jm, zaklad, 1.)
    nt = m.node_tree
    tx, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeUVMap")
    tx.image, uv.uv_map = img, "pletenina"
    nt.links.new(uv.outputs[0], tx.inputs[0]), nt.links.new(tx.outputs[0], bsdf(m).inputs["Base Color"])
    return m


def kachna(s, sg, kost):
    """Hlava kačenky na špičce pantofle."""
    x = sg * .122
    s.koule((x, -.128, .152), (.046, .044, .044), s.zlu, kost, 2)
    s.kvadr((x, -.184, .142), (.050, .046, .012), s.zob, kost, rx=-8), s.kvadr((x, -.180, .130), (.040, .034, .010), s.zob, kost, rx=6)
    for a in (-1, 1):
        s.koule((x + a * .022, -.163, .168), (.010, .008, .012), s.oko, kost)
    s.kvadr((x, -.120, .200), (.010, .022, .030), s.zlu, kost, rx=-24), s.kvadr((x + .010, -.110, .196), (.010, .020, .026), s.zlu, kost, rx=-40, ry=20)


def Kubmod_bus():
    """Hoří mu za patami: nahoře zimní bunda, dole pyžamo s kachničkami a kachní pantofle."""
    N, n = "Kubmod_bus", "kubmod_bus"

    def navic(b, f, pr):
        ucesat(b, f, pr, N=n, boty="#FFD23F")
        nalady(f)
        BU, BT, ZIP_, POD, KAL, ZL, ZO, OK_ = mat("kuba_bunda", "#F59A1F", .75), mat("kuba_bunda_tm", "#C96E12", .8), mat("kuba_zip", "#FFF1CF", .4), mat("kuba_podsivka", "#23617E", .95), kachnicky("kuba_kachnicky"), mat("kachna_zluta", "#FFD23F", .9), mat("kachna_zobak", "#F07A2B", .6), mat("kachna_oko", "#15161B", .3)
        s = Kroj(b, [BU, BT, ZIP_, POD, KAL, ZL, ZO, OK_])
        s.zlu, s.zob, s.oko = ZL, ZO, OK_
        uv = s.bm.loops.layers.uv["pletenina"]                    # pyžamo: vzor obíhá nohu a teče podle výšky
        for q in s.bm.faces:
            if s.n(q) == n + "_kalhoty":
                q.material_index = s.ix[KAL]
                sg = 1 if q.calc_center_median().x > 0 else -1
                U = [[math.atan2(lp.vert.co.x - sg * float(np.interp(lp.vert.co.z, (.12, .46, .92), (.13, .11, .09))), -lp.vert.co.y) / (2 * math.pi) * 32, (1.0 - lp.vert.co.z) / .0165] for lp in q.loops]
                for lp, u in zip(q.loops, U):
                    lp[uv].uv = ((u[0] + 32 * round((U[0][0] - u[0]) / 32)) / 16, 1 - max(0, u[1]) / 80)
        prosivana(s, BU)
        s.prsten([elipsa(.206 + d, .170 + d, z, .004, 16) for d, z in ((-.006, .902), (.010, .906), (.010, .934), (-.006, .938))], BT, "hips")
        s.prsten([elipsa(rx, ry, z, .010, 14, sklon=sk) for rx, ry, z, sk in ((.104, .100, 1.440, .004), (.112, .108, 1.500, .004), (.122, .118, 1.528, .004), (.132, .128, 1.500, .004), (.150, .146, 1.430, 0))], BU, "chest")      # stojací límec
        kapuce(s, BU, POD, 1.470, .122)
        s.kvadr((0, -.184, 1.18), (.020, .018, .53), ZIP_, trup), s.kvadr((0, -.196, 1.405), (.016, .012, .040), BT, "chest")
        for sg in (-1, 1):
            s.kvadr((sg * .112, -.170, 1.035), (.078, .026, .016), BT, trup, ry=sg * 24, rz=sg * 22)
        pantofle(s, (.130,), ZL, ZL, kachna)
        s.hotovo()
    kluk(N, None, "#F59A1F", "#F59A1F", "#DDB063", "#B07F3C", "#9CCBEA", (1.24, 1.30), santa=False, pihy=False, navic=navic, rady=HLADKA + HLADKA)
    # popruhy batohu, samostatně: v rozměrech hotového Kuby, celé na hrudníku
    a = O[N + "_Kostra"]
    POP = mat("batoh_kuba_3", "#173B63", .8)

    def popruhy(o):
        C = V((0, 0, .72))
        for sg in (-1, 1):
            L_ = [V((sg * x, y, z)) for x, y, z in ((.066, .128, .800), (.070, .070, .868), (.074, .000, .890), (.080, -.080, .868), (.086, -.132, .800), (.092, -.146, .720), (.112, -.132, .650), (.150, -.060, .612), (.150, .040, .596), (.112, .128, .596))]
            R = []
            for i, p in enumerate(L_):
                t = (L_[min(i + 1, 9)] - L_[max(i - 1, 0)]).normalized()
                nn = V((p.x, p.y, (p.z - C.z) if i < 5 else 0))
                nn = (nn - t * nn.dot(t)).normalized()
                e = t.cross(nn) * .017
                R.append([p + e + nn * .007, p - e + nn * .007, p - e - nn * .004, p + e - nn * .004])
            for A, B in zip(R, R[1:]):
                for i in range(4):
                    o.poly([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], POP)
            o.box((sg * .090, -.150, .735), (.042, .012, .014), mat("batoh_kuba_2", "#FFD23F", .8))
    p = kus(N, "popruhy", a, "chest", popruhy)
    uloz_znovu(N, [a, *a.children])


def Arny_batoh():
    """Arnyho batůžek: leží na zádech, popruhy přes ramena a pod bříškem kopírují tělo."""
    nacti("Arnymod")
    from bus_modely import batoh
    batoh("Batoh_arny", .125, .070, .140, ("#E0453A", "#B93028", "#FFD23F", "#5A1E1A"), True)
    b = O["Arnymod"]
    st = BVHTree.FromPolygons([v.co for v in b.data.vertices], [p.vertices for p in b.data.polygons])
    P = O["Batoh_arny"]
    P.modifiers.clear()
    M = Matrix.Translation((0, .098, .296)) @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()      # vršek batohu k hlavě, kapsa nahoru
    POP = mat("arny_popruh", "#D8402F", .8)
    o = Obj("Arny_batoh")
    for q in P.data.polygons:
        if P.data.materials[q.material_index].name.split(".")[0] != "obrys":
            o.poly([M @ P.data.vertices[i].co for i in q.vertices], P.data.materials[q.material_index])

    def pasek(L_, w=.011):
        R = []
        L_ = [st.find_nearest(V(a).lerp(V(b), u / 4)) for a, b in zip(L_, L_[1:]) for u in range(4)] + [st.find_nearest(V(L_[-1]))]      # hustě, ať popruh kopíruje tělo
        for i, z in enumerate(L_):
            t = (L_[min(i + 1, len(L_) - 1)][0] - L_[max(i - 1, 0)][0]).normalized()
            n = (z[1] - t * z[1].dot(t)).normalized()
            R.append([z[0] + t.cross(n) * w * k_ + n * h for k_, h in ((1, .007), (-1, .007), (-1, -.004), (1, -.004))])
        for A, B in zip(R, R[1:]):
            for i in range(4):
                o.poly([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], POP)
    for sg in (-1, 1):
        pasek([(sg * x, y, z) for x, y, z in ((.040, .020, .32), (.055, -.030, .31), (.078, -.070, .27), (.075, -.115, .23), (.045, -.150, .20), (.010, -.160, .19))])
        pasek([(sg * x, y, z) for x, y, z in ((.040, .060, .32), (.075, .050, .28), (.095, .040, .22), (.080, .030, .16), (.040, .020, .12), (0, .015, .12))])
    n = len(o.bm.verts)
    bmesh.ops.recalc_face_normals(o.bm, faces=[q for q in o.bm.faces if o.mats[q.material_index] is POP])
    o = o.done()
    o.vertex_groups.new(name="spine2").add(range(n), 1, "REPLACE")
    o.modifiers.new("Armature", "ARMATURE")
    obrys(o, .003)
    uloz("Arny_batoh", [o])


# ============================================================================ spolužáci
def zak(N, bunda, druha, vl, oboci, duh, kalhoty, vlasy_=None, pihy=False, navic2=None, kuze_=None):
    n = N.lower()

    def navic(b, f, pr):
        ucesat(b, f, pr, N=n, vl=vl, duh=duh, boty="#3A3F4E", vse=vlasy_)
        nalady(f)
        s = Kroj(b, [mat(n + "_bunda", bunda, .85), mat(n + "_druha", druha, .9), mat(n + "_zip", "#F4F1E6", .5), mat("zak_tkanicka", "#F4F1E6", .8)])
        kapuce(s, M_[n + "_bunda"], M_[n + "_druha"], 1.470, .112)
        mikina(s, M_[n + "_druha"], M_["zak_tkanicka"], 1.440, -.168, 1.02)
        if navic2:
            navic2(s, b, f, pr)
        s.hotovo()
        if kuze_:
            kuze((b, f, pr), n, *kuze_)
    kluk(N, None, bunda, druha, vl[0], oboci, kalhoty, (1.22, 1.28), santa=False, pihy=pihy, navic=navic, rady=HLADKA + HLADKA)


def Zak_cepice():
    def n2(s, b, f, pr):
        for m in (mat("zak_cepice_modra", "#2F6FD0", 1.), mat("zak_cepice_lem", "#FFD23F", 1.), mat("zak_cepice_vlasy", "#6A4326")):
            s.ix.get(m) or s.me.materials.append(m)
            s.ix[m] = len(s.me.materials) - 1
        kulich(s, 1.762, .160, .186, M_["zak_cepice_modra"], M_["zak_cepice_lem"]), zatylek(s, M_["zak_cepice_vlasy"])
    zak("Zak_cepice", "#D43F3A", "#F2E6CF", ("#6A4326", "#875A35"), "#5A3820", "#4E86B8", "#35425E", [((-.050, -.100, 1.820), (-.074, -.176, 1.815), (-.050, -.180, 1.752), .062), ((.030, -.100, 1.822), (.030, -.182, 1.815), (.060, -.180, 1.748), .062)], True, n2)


def Zak_kudrny():
    """Kudrnáč s brýlemi."""
    def n2(s, b, f, pr):
        for m in (mat("zak_kudrna", "#241A16", 1.), mat("zak_kudrna_sv", "#3B2A22", 1.), mat("zak_bryle", "#F2A71B", .35), mat("zak_skla", "#CFE8F2", .1)):
            s.me.materials.append(m)
            s.ix[m] = len(s.me.materials) - 1
        rn = random.Random(7)
        for i in range(58):                                       # kudrlinky rozeseté po hlavě (zlatý úhel)
            z, w = 1 - 1.30 * (i + .5) / 58, i * 2.39996
            r_ = math.sqrt(max(0, 1 - z * z))
            p = V((r_ * math.cos(w), r_ * math.sin(w), z))
            if p.y < -.30 and p.z < .52:                          # obličej zůstane volný
                continue
            q = V((p.x * .142, .012 + p.y * .163, 1.735 + p.z * .150))
            v = rn.uniform(.034, .046)
            s.koule(tuple(q), (v, v, v), M_["zak_kudrna" if i % 3 else "zak_kudrna_sv"], "head", 1, .10)
        c, x = stred_oci(f)
        bryle(s, (0, c.y - .016, c.z), .046, x, 0, M_["zak_bryle"], None, "head", .0075)
    zak("Zak_kudrny", "#2E9E6B", "#F2C94C", ("#241A16", "#3B2A22"), "#1D1512", "#5B3A22", "#4A4E63", [((.0, .02, 1.880), (.0, .03, 1.900), (.0, .06, 1.900), .04)], False, n2, ("#A8693F", "#8E5230"))


def Zacka_copanky():
    def n2(s, b, f, pr):
        zatylek(s, s_vl)
        copanky(s, s_vl, s_sv, M_["zacka_copanky_druha"])
    n = "zacka_copanky"
    s_vl, s_sv = mat(n + "_vlasy", "#3A2418"), mat(n + "_vlasy_sv", "#553625")

    def n3(s, b, f, pr):
        for m in (s_vl, s_sv):
            if m not in s.ix:
                s.me.materials.append(m)
                s.ix[m] = len(s.me.materials) - 1
        n2(s, b, f, pr)
    zak("Zacka_copanky", "#E86AA0", "#7FD8D4", ("#3A2418", "#553625"), "#3A2418", "#3E8E5A", "#5A4A86", PESINKA, False, n3)


def Zacka_zrzka():
    n = "zacka_zrzka"
    VL, SV, CEL = mat(n + "_vlasy", "#C8551F"), mat(n + "_vlasy_sv", "#E27A35"), mat(n + "_celenka", "#FFFFFF", .8)

    def n2(s, b, f, pr):
        for m in (VL, SV, CEL):
            if m not in s.ix:
                s.me.materials.append(m)
                s.ix[m] = len(s.me.materials) - 1
        zatylek(s, VL)
        ohon(s, ((0, .150, 1.840, .030), (0, .200, 1.862, .050), (0, .250, 1.815, .064), (0, .262, 1.735, .062), (0, .250, 1.650, .050), (0, .235, 1.580, .030)), VL, ["head"] * 6)
        s.tor((0, .160, 1.842), (.040, 0, 0), (0, .016, .036), .010, CEL, {"head": 1}, 10, 5)
        s.prsten([elipsa(.153 + d, .176 + d, z, .012, 16, sklon=.024) for d, z in ((-.004, 1.782), (.006, 1.786), (.006, 1.812), (-.004, 1.816))], CEL, "head")
    zak("Zacka_zrzka", "#6B5BD2", "#FFC857", ("#C8551F", "#E27A35"), "#A8481C", "#4FA27A", "#2F4A6E", PESINKA, True, n2, ("#F6CDB0", "#EFA88C"))


# ============================================================================ sousedé
def Soused_deda():
    """Děda na ranní procházce: bekovka, bílý knír, vínová mikina s kapucí pod rozepnutou bundou."""
    N, n = "Soused_deda", "soused_deda"
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.13, .22), None, "#5D6B4A", "#5D6B4A", KRK_J, DOLE_J, HLADKA + HLADKA)
    BUN, MIK, MI2, TKA, BIL, KAL, BOT, ZIP_, VRA = M_["svetr_" + n], mat(n + "_mikina", "#8E2F3C", .95), mat(n + "_podsivka", "#5E1D28", 1.), mat("zak_tkanicka", "#F4F1E6", .8), mat(n + "_bila", "#F3F1EC", 1.), mat(n + "_kalhoty", "#54505A"), mat(n + "_boty", "#4A3222", .7), mat(n + "_zip", "#C9A24A", .4), mat(n + "_kuze_tm", "#D79A7E")
    s = Kroj(b, [BUN, MIK, MI2, TKA, BIL, KAL, BOT, ZIP_, VRA])
    s.smaz(lambda q, c: q == "muz_vousy" or q == "muz_vlasy" and c.z > 1.85)
    s.barva(lambda q, c: q == "muz_kalhoty", KAL)
    s.barva(lambda q, c: q == "muz_bila" and c.z < .3 or q == "muz_kalhoty" and c.z < .20, BOT)
    i_ = s.ix[BUN]
    for q in s.bm.faces:                                          # rozepnutá bunda: vepředu je vidět mikina
        c = q.calc_center_median()
        if s.n(q) == "svetr_" + n and c.y < -.02 and abs(c.x) < .088 or s.n(q).startswith("lem_") and c.z > 1.42:
            q.material_index = s.ix[MIK]
        elif s.n(q).startswith("lem_"):
            q.material_index = i_ if c.z > 1.2 else s.ix[MIK]
    y = -.176
    for sg in (-1, 1):                                            # okraje bundy a límec
        plat(s, [(sg * .090, y + .006, 1.430), (sg * .070, y - .006, 1.420), (sg * .076, y - .012, .920), (sg * .100, y - .004, .915)][::-sg], BUN, "spine", .030)
        plat(s, [(sg * .064, y - .010, 1.415), (sg * .072, y - .014, 1.415), (sg * .078, y - .020, .925), (sg * .070, y - .018, .925)][::-sg], ZIP_, "spine", .006)
        plat(s, [(sg * .115, y - .002, 1.085), (sg * .185, y + .034, 1.085), (sg * .185, y + .034, 1.000), (sg * .115, y - .002, 1.000)][::-sg], BUN, "spine", .020)
    kapuce(s, MIK, MI2, 1.468, .108)
    mikina(s, MIK, TKA, 1.430, -.166, 1.01, "spine")
    knir(s, -.150, 1.612, 1., BIL)
    for sg in (-1, 1):                                            # bílé kotlety pod čepicí, vrásky
        for i in range(3):
            s.kvadr((sg * (.138 - .004 * i), -.020 + .030 * i, 1.735 - .018 * i), (.026, .040, .090), BIL, "head", ry=sg * -6)
    plocha(s, [[(rx * math.sin(w), .012 - ry * math.cos(w), z) for w in (math.radians(100 + 160 * i / 12) for i in range(13))] for z, rx, ry in ((1.800, .150, .174), (1.735, .150, .171), (1.670, .142, .162), (1.610, .122, .146))], BIL, "head")
    s.hotovo()
    for i, m in enumerate(b.data.materials):
        if m.name.split(".")[0] == "muz_vlasy":
            b.data.materials[i] = BIL
    kuze((b, f), n, "#E9B798", "#D79A7E"), oci(f, n, "#5C8FBE", "#E9E6DF"), nalady(f)
    k_ = kus(N, "bekovka", a, "head", klobouk("bekovka", 1.812, .152, .174, mat(n + "_cepice", "#6B5842", 1.), mat(n + "_cepice_tm", "#4E3F2E", 1.)))
    zmensi(a, [b, f, k_], .95, 1.08, 1.02, 1.06, 1.50, 1.385)
    uloz(N, [a, b, f, k_])


def Sousedka_babicka():
    """Babička: drdol, brýle, levandulová mikina s kapucí, prošívaná vesta a teplá sukně."""
    N, n = "Sousedka_babicka", "sousedka_babicka"
    zena(N, "#A58FD0", "#4C5C7A", vlasy="#DAD7D2", drdol=True)
    a, b, f = O[N + "_Kostra"], O[N], O[N + "_Oblicej"]
    s = Kroj(b, [mat(n + "_mikina", "#A58FD0", .95), mat(n + "_podsivka", "#7A64A8", 1.), mat("zak_tkanicka", "#F4F1E6", .8), mat(n + "_vesta", "#C2476B", .75), mat(n + "_bryle", "#D9A441", .3), mat(n + "_nausnice", "#F6F1E4", .3)])
    prosivana(s, M_[n + "_vesta"], PAZE_M, (1.290, .900), 4, .180, .148, .016, trup_m, False, ram=.96)
    s.kvadr((0, -.158, 1.095), (.018, .018, .37), M_[n + "_bryle"], trup_m)
    kapuce(s, M_[n + "_mikina"], M_[n + "_podsivka"], 1.362, .100)
    for sg in (-1, 1):
        s.kvadr((sg * .032, -.156, 1.290), (.009, .009, .110), M_["zak_tkanicka"], "chest", ry=-sg * 5)
        s.koule((sg * .137, -.010, 1.535), (.011,) * 3, M_[n + "_nausnice"], "head")
    c, x = stred_oci(f)
    bryle(s, (0, c.y - .014, c.z - .004), .040, x, 0, M_[n + "_bryle"], None, "head", .0055)
    for sg in (-1, 1):
        s.kvadr((sg * .112, c.y + .070, c.z), (.006, .120, .007), M_[n + "_bryle"], "head", rz=-sg * 12)
    s.hotovo()
    kuze((b, f), n, "#EDBFA3", "#DDA287"), oci(f, n, "#6C8E5E", "#C9C4BA", "#C75A63")
    zmensi(a, [b, f], .92, 1.10, 1.02, 1.04, 1.39, 1.16)
    uloz_znovu(N, [a, b, f])


def Sousedka_bezkyne():
    """Běžkyně: tyrkysová mikina, culík na kostech vlasů, sluchátka, čelenka, legíny s reflexním pruhem, neonové boty."""
    N, n = "Sousedka_bezkyne", "sousedka_bezkyne"
    a, b, f = svetr("Marmodl", N, ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.11, .15), None, "#22B5B0", "#22B5B0", KRK_M, DOLE_M, HLADKA + HLADKA)
    MIK, MI2, TKA, LEG, BOT, POD, VL, VL2, SL, CEL = M_["svetr_" + n], mat(n + "_podsivka", "#12807D", 1.), mat("zak_tkanicka", "#F4F1E6", .8), mat(n + "_leginy", "#20222E", .7), mat(n + "_boty", "#FF4F8B", .6), mat(n + "_podrazka", "#F6F4EE", .7), mat(n + "_vlasy", "#E3B35C"), mat(n + "_vlasy_tm", "#C4913B"), mat(n + "_sluchatka", "#F6F4EE", .4), mat(n + "_celenka", "#FF4F8B", .9)
    s = Kroj(b, [MIK, MI2, TKA, LEG, BOT, POD, VL, VL2, SL, CEL])
    bez_masle(f)
    s.barva(lambda q, c: q.startswith("lem_"), MI2)
    s.barva(lambda q, c: q in ("zena_dzinsy", "zena_dzinsy_manzeta"), LEG)
    s.barva(lambda q, c: q in ("zena_ruzova_svetla", "zena_magenta") and c.z < .3, BOT)
    s.barva(lambda q, c: q == "zena_bila" and c.z < .3, POD)
    s.smaz(lambda q, c: q == "zena_vlasy" and (c.z < 1.50 or c.y > .03))
    A_, R = math.radians(-8), []                                  # vlasy sčesané dozadu
    for u in (.10, .30, .55, .80, 1.):
        R.append([])
        for i in range(25):
            w = 2 * math.pi * i / 24
            c = math.cos(w)
            th = math.radians((90 + 6 * c if c >= 0 else 90 - 40 * (-c) ** 1.5) * u)
            k_ = 1 + .024 * (-1) ** i * min(1, 3 * u) * (.4 if u == 1 else 1)
            R[-1].append((.147 * k_ * math.sin(th) * math.sin(w), .018 + .157 * k_ * (math.cos(th) * math.cos(A_) - math.sin(th) * c * math.sin(A_)), 1.626 + .141 * k_ * (math.cos(th) * math.sin(A_) + math.sin(th) * c * math.cos(A_))))
    plocha(s, R, VL, "head")
    ohon(s, ((0, .165, 1.690, .026), (0, .215, 1.715, .046), (0, .262, 1.660, .058), (0, .272, 1.560, .056), (0, .262, 1.450, .048), (0, .246, 1.340, .038), (0, .236, 1.250, .022)), VL2, ["vlasy_zada1", "vlasy_zada1", "vlasy_zada1", "vlasy_zada2", "vlasy_zada2", "vlasy_zada3", "vlasy_zada3"])
    s.tor((0, .176, 1.692), (.036, 0, 0), (0, .012, .034), .010, CEL, {"head": 1}, 10, 5)
    s.prsten([elipsa(.153 + d, .170 + d, z, .016, 16, sklon=.024) for d, z in ((-.004, 1.672), (.007, 1.676), (.007, 1.706), (-.004, 1.710))], CEL, "head")
    P = [(.166 * math.cos(w), .030, 1.600 + .186 * math.sin(w)) for w in (math.pi * i / 10 for i in range(11))]
    for p, q in zip(P, P[1:]):                                    # sluchátka
        c, d = (V(p) + V(q)) / 2, V(q) - V(p)
        s.kvadr(tuple(c), (d.length * 1.08, .028, .013), SL, "head", ry=-math.degrees(math.atan2(d.z, d.x)))
    for sg in (-1, 1):
        s.koule((sg * .154, .022, 1.585), (.020, .042, .050), SL, "head", 2), s.koule((sg * .172, .022, 1.585), (.014, .028, .034), CEL, "head", 1)
    kapuce(s, MIK, MI2, 1.362, .100)
    mikina(s, MI2, TKA, 1.330, -.150, .985)
    s.hotovo()
    for i, m in enumerate(b.data.materials):
        if m.name.split(".")[0] == "zena_vlasy":
            b.data.materials[i] = VL
    kuze((b, f), n, "#F0C09A", "#DDA27C"), oci(f, n, "#3E7FC4", "#B98A3E", "#E0607A"), nalady(f)
    uloz(N, [a, b, f])


def Taska():
    """Babiččina nákupní taška na kolečkách (kostra: natočení, dvě kolečka)."""
    from bus_modely import kostra
    N, L1, L2, KOV, GU = "Taska", mat("taska_latka", "#2F6F5E", .9), mat("taska_kostka", "#F2D16B", .9), mat("taska_kov", "#AEB6C4", .35, metal=.6), mat("auto_guma", "#1A1B20", .85)
    o = Obj(N)
    R = [[(x * w, y * h, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, h in ((.10, .13, .10), (.14, .16, .12), (.52, .17, .13), (.58, .165, .125))]
    for a, b in zip(R, R[1:]):
        for i in range(4):
            o.poly([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], L1)
    o.poly(R[0][::-1], L1), o.poly(R[-1], L1)
    for z in (.24, .40):
        o.box((0, 0, z), (.345, .268, .020), L2)
    o.box((0, -.02, .600), (.36, .29, .030), L2)
    for sg in (-1, 1):
        o.cyl((sg * .10, .135, .06), (sg * .10, .165, 1.00), .010, .010, KOV, 6)
    o.cyl((-.10, .165, 1.00), (.10, .165, 1.00), .015, .015, GU, 6).cyl((-.19, .150, .080), (.19, .150, .080), .008, .008, KOV, 6)
    for p, m in (((.06, -.03, .66), "#7FB04A"), ((.02, .02, .67), "#7FB04A"), ((-.07, .0, .66), "#E9A23B")):      # pórek a rohlík
        o.cyl((p[0], p[1], .58), (p[0] * 1.3, p[1], p[2] + .10), .018, .012, mat("nakup_" + m[1:], m, .8), 6)
    o, dily, kosti = obrys(o.done(), .005), {}, {"koren": ((0, .150, .080), (0, 0, .3), None)}
    for j, x in (("kolo_L", .18), ("kolo_P", -.18)):
        w = Obj(N + "_" + j).cyl((x - .015, .150, .080), (x + .015, .150, .080), .080, .080, GU, 14).cyl((x - .018, .150, .080), (x + .018, .150, .080), .045, .045, KOV, 8).done()
        kosti[j], dily[j] = ((x, .150, .080), (.05, 0, 0), "koren"), [w]
    a = kostra(N, kosti, {"koren": [o], **dily})
    uloz(N, a)


O = bpy.data.objects
if __name__ == "__main__":
    obrys_material()
    for q_ in sys.argv[sys.argv.index("--") + 1:]:
        globals()[q_]()
