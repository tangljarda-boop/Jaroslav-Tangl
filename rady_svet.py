"""Kulisy videa „Šest rad na Shorts“: domácí studio a světy jednotlivých rad; vlastní modely (figurky, kniha, klapka, telefon…) a stažené kusy z rady_modely/."""
from rady_rezie import *            # noqa: F401,F403

# ---------------------------------------------------------------------------- barvy
BILA, CERNA, KOV = mat("rs_bila", "#F3EFE6", .7), mat("rs_cerna", "#16171C", .55), mat("rs_kov", "#AEB6C2", .35, metal=.7)
CERVENA, ZLUTA, TYRKYS = mat("rs_cervena", "#E5383B", .55), mat("rs_zluta", "#FFC53D", .6), mat("rs_tyrkys", "#2EC4B6", .6)
DREVO, DREVO2, DREVO3 = mat("rs_drevo1", "#A8683A", .7), mat("rs_drevo2", "#96592F", .7), mat("rs_drevo3", "#B87845", .7)
PAPIR, PAPIR2 = mat("rs_papir", "#F7EFD9", .9), mat("rs_papir2", "#E3D5B4", .9)
S_TEPLE, S_BILE, S_REC = mat("rs_teple", "#FFB45A", .5, em=1.25), mat("rs_bile", "#FFF6E8", .5, em=1.0), mat("rs_rec", "#FF2222", .5, em=1.3)


def ram(o, x0, z0, x1, z1, y, t, h, m):
    """Obdélníkový rám ve svislé rovině y."""
    o.box((0.5 * (x0 + x1), y, z0), (x1 - x0 + t, h, t), m), o.box((0.5 * (x0 + x1), y, z1), (x1 - x0 + t, h, t), m)
    o.box((x0, y, .5 * (z0 + z1)), (t, h, z1 - z0 - t), m), o.box((x1, y, .5 * (z0 + z1)), (t, h, z1 - z0 - t), m)


def prkna(jm, x0, x1, y0, y1, n, mm, z=0., sp=.006, delka=1.7, sm=1):
    """Podlaha z prken se střídavými odstíny."""
    g, o = random.Random(sm), Obj(jm)
    d = (y1 - y0) / n
    for i in range(n):
        x = x0 - g.random() * delka
        while x < x1:
            l = delka * g.uniform(.75, 1.2)
            a, b = max(x0, x), min(x1, x + l)
            if b - a > .02:
                o.box(((a + b) / 2, y0 + d * (i + .5), z - .02), (b - a - sp, d - sp, .04), g.choice(mm))
            x += l
    return o.done(.004)


def play(jm, x, y, z, v, m1, m2, hl=.05):
    """Znak přehrávání: zaoblený obdélník s trojúhelníkem (obecný, žádné logo)."""
    o = Obj(jm)
    o.box((x, y, z), (v * 1.42, hl, v), m1)
    b = o.done(v * .2 if v * .2 < hl * 6 else .05)
    q = Obj(jm + "_t")
    s = v * .27
    q.poly([(x - s * .8, y - hl / 2 - .012, z - s), (x + s * 1.1, y - hl / 2 - .012, z), (x - s * .8, y - hl / 2 - .012, z + s)], m2)
    return b, q.done()


def trubka(jm, B, r_, m, uzav=False, dily=2):
    """Neonová trubice po bodech."""
    cu = bpy.data.curves.new(jm, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r_, 1, dily
    s = cu.splines.new("POLY")
    s.points.add(len(B) - 1)
    for p, q in zip(s.points, B):
        p.co = (*q, 1)
    s.use_cyclic_u = uzav
    cu.materials.append(m)
    o = bpy.data.objects.new(jm, cu)
    sc.collection.objects.link(o)
    return o


def zaobl(w_, h, r_, n=4):
    """Body zaobleného obdélníku kolem středu (x, z)."""
    out = []
    for cx, cz, a in ((w_ / 2 - r_, h / 2 - r_, 0), (-w_ / 2 + r_, h / 2 - r_, 90), (-w_ / 2 + r_, -h / 2 + r_, 180), (w_ / 2 - r_, -h / 2 + r_, 270)):
        out += [(cx + r_ * math.cos(rad(a + 90 * i / n)), cz + r_ * math.sin(rad(a + 90 * i / n))) for i in range(n + 1)]
    return out


def deska_zaobl(jm, w_, h, r_, hl, m, n=4):
    """Zaoblená deska ve svislé rovině (líc −Y), střed v počátku."""
    B = zaobl(w_, h, r_, n)
    me = bpy.data.meshes.new(jm)
    N = len(B)
    me.from_pydata([(x, -hl / 2, z) for x, z in B] + [(x, hl / 2, z) for x, z in B], [], [tuple(range(N - 1, -1, -1)), tuple(range(N, 2 * N))] + [(i, (i + 1) % N, (i + 1) % N + N, i + N) for i in range(N)])
    me.materials.append(m)
    me.update()
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    return o


def text(jm, s, vel, m, hl=.012, zar="CENTER"):
    """3D nápis v rovině XZ (líc −Y), střed v počátku; Inter Black."""
    o = napis(jm, s, vel, (0, 0, 0), m, (0, 0, 0))
    o.data.extrude, o.data.align_x, o.data.resolution_u = hl, zar, 3
    o.data.space_line = .92
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.transform(Rx(90).to_4x4())
    q = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(q)
    return q


# ---------------------------------------------------------------------------- vlastní rekvizity
def spoj_do(o, *dalsi):
    """Sloučí objekty do prvního (jedna rekvizita s více materiály)."""
    L = [o, *dalsi]
    for q in L:
        if q.type != "MESH":
            me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            n = bpy.data.objects.new(q.name + "_m", me)
            n.matrix_world = q.matrix_world
            sc.collection.objects.link(n)
            bpy.data.objects.remove(q)
            L[L.index(q)] = n if False else n
    L = [q for q in L]
    for q in L:
        q.data = q.data.copy() if q.data.users > 1 else q.data
        q.data.transform(q.matrix_world)
        q.matrix_world = Z4
        q.modifiers.clear() if False else None
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
        bpy.ops.object.join()
    return L[0]


def pevne(o):
    """Zapeče úpravy (zkosení) do sítě, aby šel objekt slučovat."""
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    return o


class Figurky:
    """Dav malých diváků v jedné síti: každému jde nastavit místo, výška a natočení."""
    BARVY = "#FF6B6B #FFD166 #06D6A0 #4CC9F0 #F78C6B #C77DFF #80ED99 #FF8FAB #5E60CE #F9C74F".split()

    def __init__(self, jm, n, v=.34, sm=1):
        g = random.Random(sm)
        b = Obj(jm + "_vzor")
        b.cyl((0, 0, 0), (0, 0, .56), .20, .135, BILA, 7), b.ball((0, 0, .74), (.185,) * 3, CERVENA, 1), b.cyl((0, 0, 0), (0, 0, .05), .215, .215, CERNA, 7)
        b.box((-.065, -.172, .77), (.035, .03, .06), CERNA), b.box((.065, -.172, .77), (.035, .03, .06), CERNA)
        o = pevne(b.done())
        me = o.data
        self.n, self.v, nv = n, v, len(me.vertices)
        self.p = np.array([tuple(q.co) for q in me.vertices]) * v
        F = [tuple(p.vertices) for p in me.polygons]
        mi = [p.material_index for p in me.polygons]
        bpy.data.objects.remove(o)
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata(np.tile(self.p, (n, 1)).tolist(), [], [tuple(i + nv * a for i in f) for a in range(n) for f in F])
        m = bpy.data.materials.get("figurky") or bpy.data.materials.new("figurky")
        m.use_nodes = True
        bs = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        if not bs.inputs["Base Color"].is_linked:
            a = m.node_tree.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "Barva"
            m.node_tree.links.new(a.outputs["Color"], bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value, bs.inputs["Specular IOR Level"].default_value = .7, .2
        self.me.materials.append(m)
        KUZE = ["#F2C9A5", "#E0A97F", "#B97A56", "#8D5A3B", "#F7D7BD"]
        self.C = np.array([[srgb(self.BARVY[g.randrange(10)]), srgb(g.choice(KUZE)), srgb("#22242B")] for _ in range(n)])      # tělo, hlava, oči a podstavec
        self.mi = np.array(mi)
        self.at = self.me.attributes.new("Barva", "FLOAT_COLOR", "FACE")
        self.sed_, self.jm = None, jm
        self.barvy(np.zeros(n))
        self.o = bpy.data.objects.new(jm, self.me)
        sc.collection.objects.link(self.o)
        vlastni(self.o)

    def barvy(self, sed_):
        """sed_ = 0 barevný, 1 zešedlý."""
        s = np.round(np.asarray(sed_, float), 1)
        if self.sed_ is not None and np.array_equal(s, self.sed_):
            return
        self.sed_ = s
        C = self.C[:, self.mi].copy()
        g = (C[..., :3] @ (.3, .6, .1))[..., None] * .55
        C[..., :3] = C[..., :3] * (1 - s[:, None, None]) + g * s[:, None, None]
        self.at.data.foreach_set("color", C.reshape(-1, 4).astype(np.float32).ravel())

    def set(self, P, yaw=0., mer=1., sed_=0., naklon=0.):
        """P = místa (n×3), yaw, mer (0 = schovaný), zešednutí a náklon dopředu pro každého."""
        n = self.n
        P = np.asarray(P, float).reshape(n, 3)
        y, m, s, a = (np.broadcast_to(np.asarray(v, float), (n,)) for v in (yaw, mer, sed_, naklon))
        c, d = np.cos(np.radians(y)), np.sin(np.radians(y))
        ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a))
        q = np.repeat(self.p[None], n, 0) * m[:, None, None]
        q = np.stack([q[..., 0], q[..., 1] * ca[:, None] - q[..., 2] * sa[:, None], q[..., 1] * sa[:, None] + q[..., 2] * ca[:, None]], -1)
        q = np.stack([q[..., 0] * c[:, None] - q[..., 1] * d[:, None], q[..., 0] * d[:, None] + q[..., 1] * c[:, None], q[..., 2]], -1) + P[:, None]
        self.me.vertices.foreach_set("co", q.ravel().astype(np.float32))
        self.barvy(s)
        self.me.update()
        zapis(self.jm, [self.o], ot((np.round(P, 3).tolist(), np.round(y).tolist(), np.round(m, 2).tolist(), np.round(s, 1).tolist(), np.round(a).tolist())))


class Robot:
    """Robot = algoritmus: hlava a ruce se hýbou samostatně, na břiše má tlačítko přehrávání."""

    def __init__(self, i=0):
        def obarvi(me):
            a = me.color_attributes["Barva"]
            d = np.empty(len(a.data) * 4, np.float32)
            a.data.foreach_get("color", d)
            d = d.reshape(-1, 4)
            zl, or_, hn = d[:, 1] > .7, (d[:, 1] > .25) & (d[:, 1] <= .7), (d[:, 1] > .03) & (d[:, 1] <= .25)
            for sel, h in ((zl, "#14223D"), (or_, "#F1ECE2"), (hn, "#E23A3D"), (~(zl | or_ | hn), "#22252E")):
                d[sel, :3] = srgb(h)[:3]
            a.data.foreach_set("color", d.ravel())
            me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
        self.d = rekv("robot", i, obarvi)
        bb = lambda n: np.array([tuple(v.co) for v in self.d[n].data.vertices])
        t, h, l, p = bb(""), bb("hlava"), bb("rl"), bb("rp")
        self.piv = {"": V((0, 0, 0)), "hlava": V(((t[:, 0].min() + t[:, 0].max()) / 2, (t[:, 1].min() + t[:, 1].max()) / 2, h[:, 2].min() + .06)),
                    "rl": V((l[:, 0].min() + .06, l[:, 1].mean(), l[:, 2].max() - .10)), "rp": V((p[:, 0].max() - .06, p[:, 1].mean(), p[:, 2].max() - .10)), "nl": V((0, 0, .3)), "np": V((0, 0, .3))}
        a, b = play(f"robot_play{i}", 0, 0, 0, .15, CERVENA, BILA, .03)
        self.pl = vlastni(spoj_do(pevne(a), pevne(b)))
        self.bod_pl = V((self.piv["hlava"].x, t[:, 1].min() - .035, t[:, 2].min() + .60 * (t[:, 2].max() - t[:, 2].min())))

    def poza(self, x, y, yaw=0, z=0., hlava=(0, 0, 0), L=(0, 0), R=(0, 0), nohy=0., m=1., rx=0., ry=0.):
        """L/R = (dopředu, do strany) ve stupních; nohy = krok."""
        K_ = T((x, y, z)) @ R4(yaw, rx, ry) @ zv(m)
        self.M = K_
        for n, o in self.d.items():
            q = {"hlava": R4(*hlava), "rl": R4(0, -L[0], -L[1]), "rp": R4(0, -R[0], R[1]), "nl": Rx(nohy).to_4x4(), "np": Rx(-nohy).to_4x4()}.get(n, Z4)
            dej(o, K_ @ T(self.piv[n]) @ q @ T(-self.piv[n]))
        dej(self.pl, K_ @ T(self.bod_pl))


def kniha(jm="kniha", v=1.):
    """Obří kniha NÁPOVĚDA: zavřená a otevřená (list se dá otáčet)."""
    o = Obj(jm + "_z")
    o.box((0, 0, 0), (.50, .15, .66), mat("kniha_desky", "#C62839", .55)), o.box((.018, 0, 0), (.475, .118, .625), PAPIR), o.box((-.245, 0, 0), (.05, .165, .665), mat("kniha_hrbet", "#8E1626", .5))
    a = pevne(o.done(.012))
    t1, t2 = text(jm + "_t1", "NÁPOVĚDA", .078, S_ZLATA, .003), text(jm + "_t2", "co říká YouTube", .040, S_ZLATA, .002)
    t1.matrix_world, t2.matrix_world = T((.015, -.0785, .10)), T((.015, -.0780, .02))
    p = trubka(jm + "_r", [(x + .015, -.079, z) for x, z in zaobl(.42, .56, .03)], .0045, S_ZLATA, True)
    z = vlastni(spoj_do(a, t1, t2, p))
    q = Obj(jm + "_o")
    for s in (1, -1):
        q.box((s * .26, 0, 0), (.50, .03, .66), mat("kniha_desky", "#C62839", .55), rz=s * 14)
        q.box((s * .245, -.045, 0), (.46, .06, .62), PAPIR, rz=s * 11)
        for i in range(7):
            q.box((s * (.25 + (.03 if i % 3 == 2 else 0)), -.079 - .003, .22 - i * .062), (.34 - (.08 if i % 3 == 2 else 0), .004, .014), mat("kniha_pismo", "#5A5346", .9), rz=s * 11)
    q.box((0, .012, 0), (.07, .03, .665), mat("kniha_hrbet", "#8E1626", .5))
    ot_ = vlastni(pevne(q.done(.004)))
    l_ = Obj(jm + "_list")
    l_.box((.22, 0, 0), (.44, .004, .60), PAPIR)
    return z, ot_, vlastni(pevne(l_.done()))


S_ZLATA = mat("rs_zlata", "#FFD36A", .35, metal=.55)


def telefon(jm, v=.155):
    """Telefon do ruky (střed v počátku, displej −Y) s obrazovkou jm."""
    o = pevne(deska_zaobl(jm, v * .5, v, v * .07, v * .055, CERNA, 3))
    d = deska_zaobl(jm + "_disp", v * .455, v * .93, v * .05, .0006, klic(jm + "_klic", "#A9C4FF", .8), 3)
    d.data.transform(T((0, -v * .055 / 2 - .0006, 0)))
    o = vlastni(spoj_do(o, d))
    a, b, y = v * .2275, v * .465, -v * .055 / 2 - .001
    obrazovka(jm, o, [(-a, y, b), (a, y, b), (a, y, -b), (-a, y, -b)])
    return o


def klapka():
    """Filmová klapka s textem; vrací desku a rameno (otáčí se kolem levého konce)."""
    o = Obj("klapka")
    o.box((0, 0, 0), (.62, .022, .42), mat("klapka_c", "#20222A", .6)), o.box((0, 0, .235), (.62, .026, .05), BILA)
    r_ = Obj("klapka_rameno")
    r_.box((.31, 0, .026), (.62, .026, .05), BILA)
    for i in range(6):
        for q, z, x0 in ((o, .235, -.31), (r_, .026, 0.)):
            x = x0 + .05 + i * .105
            s = .03 if q is o else -.03
            q.poly([(x - .025 - s / 2, -.0138, z - .025), (x + .03 - s / 2, -.0138, z - .025), (x + .03 + s / 2, -.0138, z + .025), (x - .025 + s / 2, -.0138, z + .025)], mat("klapka_c", "#20222A", .6))
    a = pevne(o.done(.004))
    c = trubka("klapka_cara", [(-.27, -.0125, .055), (.27, -.0125, .055)], .0022, BILA)
    d = trubka("klapka_cara2", [(-.27, -.0125, -.115), (.27, -.0125, -.115)], .0022, BILA)
    return vlastni(spoj_do(a, c, d)), vlastni(pevne(r_.done(.004)))


def matrace(jm, x, y, z=0.):
    """Matrace s terčem na přistání a polštářem."""
    o = Obj(jm)
    o.box((0, 0, .11), (1.15, 1.05, .20), mat("matrace", "#EDE6DA", .9)), o.box((0, 0, .11), (1.17, 1.07, .03), mat("matrace_lem", "#6D83F2", .8))
    a = pevne(o.done(.04))
    B = Obj(jm + "_terc")
    for r0, m in ((.40, CERVENA), (.29, BILA), (.18, CERVENA), (.07, BILA)):
        B.cyl((0, 0, .2112 + (.4 - r0) * .006), (0, 0, .2115 + (.4 - r0) * .006), r0, r0, m, 20)
    q = spoj_do(a, pevne(B.done()))
    q.matrix_world = T((x, y, z))
    return q


def svetla_noc(s, klic_=260, teple="#FFD9A8", modre="#5C8DFF"):
    """Základní tři světla: měkké hlavní zleva zepředu, studené zezadu, slabé zprava."""
    do_sady(s, lampa(s + "_klic", "AREA", (-2.6, -3.6, 3.4), (0, .4, 1.0), klic_, teple, size=1.8, shape="DISK"))
    do_sady(s, lampa(s + "_zada", "AREA", (3.2, 1.0, 3.2), (0, .3, 1.1), klic_ * .42, modre, size=1.1, shape="DISK"))


# ============================================================================ DOMÁCÍ STUDIO
@kulisa("studio")
def studio():
    s = "studio"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#2F3A5C", .52)
    ZED, ZED2, LIST = mat("st_zed", "#1F4E57", .9), mat("st_zed2", "#17393F", .85), mat("st_lista", "#E8D9BE", .8)
    D_(prkna("st_podlaha", -3.7, 3.9, -4.2, 2.0, 22, [DREVO, DREVO2, DREVO3]))
    o = Obj("st_steny")
    o.box((.1, 2.06, 1.8), (7.7, .12, 3.6), ZED), o.box((-3.72, -1.1, .45), (.12, 6.4, .9), ZED), o.box((-3.72, -1.1, 2.62), (.12, 6.4, .56), ZED), o.box((-3.72, -3.1, 1.62), (.12, 2.4, 1.44), ZED), o.box((-3.72, 1.5, 1.62), (.12, 1.2, 1.44), ZED), o.box((3.92, -1.1, 1.8), (.12, 6.4, 3.6), ZED)
    for i in range(48):                                             # obklad z latí
        o.box((-3.62 + i * .16, 1.985, .50), (.125, .035, .92), ZED2)
    o.box((.1, 1.98, .985), (7.6, .06, .05), LIST), o.box((.1, 1.98, .05), (7.6, .05, .10), LIST), o.box((.1, 1.97, 2.84), (7.6, .08, .09), LIST)
    D_(o.done(.006))
    # okno vlevo: soumrak a střechy
    D_(skrz_okno())
    # akustické jehlany
    o = Obj("st_pena")
    P1, P2 = mat("st_pena1", "#5B3FA6", .95), mat("st_pena2", "#2C2350", .95)
    for i in range(6):
        for j in range(4):
            x, z = 2.02 + i * .17, 1.28 + j * .17
            m = P1 if (i + j) % 2 else P2
            c = (x, 1.90, z)
            q = [(x - .083, 1.985, z - .083), (x + .083, 1.985, z - .083), (x + .083, 1.985, z + .083), (x - .083, 1.985, z + .083)]
            for a in range(4):
                o.poly([q[a], q[(a + 1) % 4], c], m)
    D_(o.done())
    # svítící šestiúhelníky a neon přehrávání
    BR = ["#FF5D73", "#FFB24D", "#8C6BFF", "#35D0C2"]
    for i, (a, b, c) in enumerate(((0, 0, 0), (1, 0, 2), (2, 0, 3), (.5, 1, 1), (1.5, 1, 0), (2.5, 1, 2), (3, 0, 1))):
        o = Obj(f"st_led{i}")
        x, z, v = -.86 + a * .262, 2.16 + b * .227, .142
        o.cyl((x, 1.985, z), (x, 1.955, z), v, v, mat(f"st_led{c}", BR[c], .5, em=.95), 6)
        D_(o.done(.006))
    NE = mat("st_neon", "#FF3347", .4, em=1.25)
    D_(trubka("st_neon1", [(1.05 + x, 1.93, 2.26 + z) for x, z in zaobl(.78, .52, .13, 5)], .018, NE, True)), D_(trubka("st_neon2", [(.95, 1.93, 2.12), (.95, 1.93, 2.40), (1.22, 1.93, 2.26)], .016, mat("st_neon_b", "#FFD9C9", .4, em=1.0), True))
    D_(lampa("st_neon_s", "POINT", (1.05, 1.55, 2.24), (0, 0, 0), 26, "#FF5662", shadow_soft_size=.25))
    # stůl
    o = Obj("st_stul")
    TM = mat("st_stul", "#D9A066", .6)
    o.box((.98, 1.40, .735), (2.05, .78, .05), TM)
    for x in (.05, 1.91):
        o.box((x, 1.13, .36), (.05, .05, .70), CERNA), o.box((x, 1.67, .36), (.05, .05, .70), CERNA), o.box((x, 1.40, .06), (.05, .58, .05), CERNA)
    o.box((1.62, 1.42, .52), (.50, .62, .36), mat("st_suplik", "#F0E4CF", .7)), o.box((1.62, 1.10, .60), (.44, .02, .13), TM), o.box((1.62, 1.10, .44), (.44, .02, .13), TM), o.box((1.62, 1.085, .60), (.10, .02, .02), KOV), o.box((1.62, 1.085, .44), (.10, .02, .02), KOV)
    D_(o.done(.006))
    q = poloz(s, "monitor", .92, 1.52, .76, 0, 1.12)
    disp = q[1] if q[1].name.startswith("monitor_disp") else q[0]
    disp.data = disp.data.copy()
    disp.data.materials.clear()
    disp.data.materials.append(klic("st_klic", "#8FB4FF", 1.1))
    P = np.array([tuple(v.co) for v in disp.data.vertices])
    a, b = P.min(0), P.max(0)
    VYCHOZI["monitor"] = ("prehravac", dict(u=6.2, zhl=75_000_000))
    obrazovka("monitor", disp, [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])])
    D_(lampa("st_monitor_s", "AREA", (.92, 1.30, 1.12), (.92, -1, 1.05), 17, "#A9C2FF", size=.8))
    poloz(s, "klavesnice", .90, 1.17, .762, 2), poloz(s, "mikrofon", .34, 1.24, .762, 25, 1.05), poloz(s, "hrnek", 1.78, 1.22, .762, 30), poloz(s, "sluchatka", 1.50, 1.20, .762, -40), poloz(s, "lampicka", .16, 1.60, .762, 160, 1.05)
    poloz(s, "lavalampa", 1.82, 1.62, .762, 0, 1.), poloz(s, "kaktus", 1.56, 1.66, .762, 20, .75), poloz(s, "kachna", 1.32, 1.12, .762, 210, .9), poloz(s, "ovladac", 1.24, 1.30, .765, 20), poloz(s, "zidle", 1.72, .30, 0, 150)
    D_(lampa("st_lampicka_s", "POINT", (.36, 1.40, 1.08), (0, 0, 0), 7, "#FFB765", shadow_soft_size=.05))
    # police s poháry a retro věcmi
    o = Obj("st_police")
    for z, x0, x1 in ((1.62, 2.05, 3.05),):
        o.box((.5 * (x0 + x1), 1.86, z - .5), (x1 - x0, .24, .035), TM)
    o.box((.10, 1.86, 1.74), (.86, .22, .035), TM)
    D_(o.done(.004))
    poloz(s, "projektor", -.12, 1.86, 1.76, 20, .72), poloz(s, "sukulent", .20, 1.86, 1.76, 0, .85), poloz(s, "budik", .42, 1.84, 1.76, -12, .85)
    poloz(s, "pohar", 2.22, 1.86, 1.14, 0, .8), poloz(s, "kachna", 2.52, 1.84, 1.14, 160, 1.15), poloz(s, "stopky", 2.80, 1.86, 1.14, 0, .8)
    # skříň, strom, knihovna, křeslo, rostliny, plakáty
    poloz(s, "skrin", -2.30, 1.52, 0, 0, (1.08, 1.0, 1.0)), poloz(s, "monstera", -1.12, 1.50, 0, 30, 1.0), poloz(s, "knihovna", 3.35, 1.72, 0, 0, 1.0), poloz(s, "strom", 2.72, 1.20, 0, -20, 1.0), poloz(s, "kytara", 3.32, .86, .52, -72, 1.0, rx=78)
    poloz(s, "lampa", -3.25, 1.35, 0, 0, 1.0), D_(lampa("st_lampa_s", "POINT", (-3.25, 1.35, 1.50), (0, 0, 0), 30, "#FFB45E", shadow_soft_size=.14))
    poloz(s, "koberec", .35, -.35, .004, 4, 1.15), poloz(s, "krabice", -3.15, .45, 0, 35, .9), poloz(s, "kufr", -3.18, .42, .40, 20, .8), poloz(s, "longboard", 3.80, -.4, .55, 0, 1., rx=80, ry=0)
    for i, (f, x, z, sir) in enumerate((("rady_textury/silvestr.jpg", -1.47, 1.86, .40), ("rady_textury/salat.jpg", -.50, 1.52, .36), ("rady_textury/prani.jpg", 1.86, 2.32, .32))):
        plakat(s, f, x, 1.965, z, sir, i)
    # technika: softbox, kruhové světlo, reflektor
    poloz(s, "softbox", 2.95, -1.35, 0, 115, 1.0), poloz(s, "reflektor", -3.05, -1.30, 0, -120, 1.0)
    zarovky(s, [(-3.55, 1.80, 2.72), (-1.9, 1.86, 2.55), (.2, 1.90, 2.74), (2.0, 1.88, 2.60), (3.8, 1.80, 2.74)])
    D_(matrace("st_matrace", -2.28, .38))
    o = Obj("st_zadni")
    o.box((.1, -5.4, 1.8), (7.7, .12, 3.6), mat("st_zed3", "#2B2550", .9)), o.box((.1, -5.33, .05), (7.6, .05, .10), LIST), o.box((-1.9, -5.32, 1.02), (.95, .06, 2.04), mat("st_dvere", "#D9A066", .7)), o.box((-1.55, -5.27, 1.0), (.05, .05, .12), KOV)
    o.box((1.7, -5.18, 1.25), (1.9, .30, .04), TM), o.box((1.7, -5.18, 1.75), (1.9, .30, .04), TM)
    g = random.Random(8)
    for z in (1.27, 1.77):
        x = .85
        while x < 2.55:
            b = g.uniform(.04, .09)
            o.box((x + b / 2, -5.18, z + .13), (b * .9, .2, g.uniform(.2, .28)), mat(f"st_kn{g.randrange(5)}", ["#FF8A5B", "#4CC9F0", "#FFD166", "#B388FF", "#EF476F"][g.randrange(5)], .8))
            x += b
    D_(o.done(.004))
    zarovky(s + "_z", [(-3.6, -5.2, 2.7), (-1.2, -5.2, 2.5), (1.2, -5.2, 2.72), (3.8, -5.2, 2.5)], cil=s)
    # světla
    D_(lampa("st_zadni_s", "AREA", (.8, -3.2, 2.9), (0, -5.4, 1.1), 90, "#FFB98A", size=1.4))
    D_(lampa("st_mesic", "AREA", (-3.45, -1.25, 2.35), (-2.15, .85, 1.25), 0, "#C9D6FF", size=.45))   # svítí jen po zhasnutí
    D_(lampa("st_dvere", "AREA", (1.7, -2.3, 2.3), (-1.5, .8, 1.3), 0, "#FFC08A", size=1.1))              # světlo z chodby, jen v závěrečném gagu
    D_(lampa("st_klic", "AREA", (-1.4, -4.2, 3.0), (-.1, .4, 1.1), 430, "#FFE4C4", size=1.8, shape="DISK")), D_(lampa("st_fial", "AREA", (3.5, -1.2, 2.7), (.6, 1.2, 1.0), 42, "#8A6BFF", size=1.2, shape="DISK")), D_(lampa("st_okno_s", "AREA", (-3.6, -1.1, 1.8), (0, .2, .7), 60, "#5E93FF", size=1.6))


def skrz_okno():
    """Okno v levé stěně a za ním soumrak se střechami."""
    o = Obj("st_okno")
    B = mat("okno_ram", "#F0E8DA", .7)
    for y in (-1.9, -1.1, -.3 + 1.2):
        pass
    for y in (-1.92, -.52, .92):
        o.box((-3.70, y, 1.62), (.10, .07, 1.46), B)
    for z in (.90, 1.62, 2.34):
        o.box((-3.70, -.5, z), (.10, 2.9, .06), B)
    for i, (z, h) in enumerate(((0.6, "#FF9E6B"), (1.3, "#E0709A"), (1.9, "#7A5BC0"), (2.6, "#33408F"))):
        o.box((-7.0, -.5, z), (.02, 9, .72), mat(f"okno_nebe{i}", h, .9, em=.9))
    g = random.Random(4)
    for i in range(12):
        h = g.uniform(.7, 1.6)
        y = -4 + i * .62
        o.box((-6.2, y, h / 2), (.3, .55, h), mat("okno_dum", "#241F45", .9))
        for _ in range(3):
            o.box((-6.04, y + g.uniform(-.18, .18), g.uniform(.3, h - .1)), (.02, .06, .08), mat("okno_svit", "#FFC76A", .5, em=1.3))
    return o.done()


def plakat(s, soubor, x, y, z, sir, i):
    """Plakát z vlastního staršího videa v rámečku."""
    m = bpy.data.materials.new(f"plakat{i}")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(HERE, soubor))
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .8
    v = sir * 16 / 9
    me = bpy.data.meshes.new(f"plakat{i}")
    me.from_pydata([(x - sir / 2, y - .022, z - v / 2), (x + sir / 2, y - .022, z - v / 2), (x + sir / 2, y - .022, z + v / 2), (x - sir / 2, y - .022, z + v / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, p in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = p
    me.materials.append(m)
    o = bpy.data.objects.new(f"plakat{i}", me)
    sc.collection.objects.link(o)
    f = Obj(f"plakat_ram{i}")
    ram(f, x - sir / 2, z - v / 2, x + sir / 2, z + v / 2, y - .015, .03, .04, DREVO2)
    do_sady(s, o, f.done(.004))


def zarovky(s, B, prov=.10, sila=1.35, barva="#FF9A3C", cil=None):
    """Provázek s žárovkami prověšený mezi body."""
    m, L = mat("zar_" + s, barva, .4, em=sila), []
    for a, b in zip(B, B[1:]):
        L += [tuple(V(a).lerp(V(b), i / 6) - V((0, 0, 4 * prov * (i / 6) * (1 - i / 6)))) for i in range(6)]
    L.append(B[-1])
    do_sady(cil or s, trubka("zar_drat_" + s, L, .005, CERNA))
    o = Obj("zar_" + s)
    for i in range(len(L)):
        if i % 2:
            x, y, z = L[i]
            o.cyl((x, y, z), (x, y, z - .035), .012, .012, CERNA, 6), o.ball((x, y, z - .065), (.032,) * 3, m, 1)
    do_sady(cil or s, o.done())


# ============================================================================ DAN: jiný kluk než Jarpos (kšiltovka, blond, mikina)
def dan():
    """Vlastní vzhled z kopie Jarpose: bez vousů a brýlí, kšiltovka s kšiltem přidaná do sítě hlavy."""
    me = D.body.data = D.body.data.copy()
    barvy = dict(muz_tricko="#35C7A4", muz_kalhoty="#3E5C94", muz_vlasy="#E3A73F", muz_vousy="#F0B48E", muz_tetovani="#F0B48E", muz_kuze="#F0B48E", muz_bila="#F6F1E6")
    for i, m in enumerate(me.materials):
        if m and m.name in barvy:
            n = m.copy()
            n.name = "dan_" + m.name[4:]
            b_ = next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            for l in list(b_.inputs["Base Color"].links):
                n.node_tree.links.remove(l)
            b_.inputs["Base Color"].default_value = srgb(barvy[m.name])
            me.materials[i] = n
    ob = me.materials[len(me.materials) - 1]                        # obrys musí zůstat poslední (bere si ho modifikátor)
    ci = len(me.materials) - 1
    me.materials[ci] = mat("dan_cepice", "#2F6FED", .8)
    me.materials.append(ob)
    for m in D.body.modifiers:
        if m.type == "SOLIDIFY":
            m.material_offset += 1
            m.material_offset_rim += 1
    ce = next(i for i, m in enumerate(me.materials) if m and m.name.startswith("muz_cerna"))
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index == ce and f.calc_center_median().z > 1.8], context="FACES")
    dl, hi = b.verts.layers.deform.verify(), D.body.vertex_groups["head"].index
    N, kr = 10, []
    for z, a, c, dy in ((1.795, .158, .186, .010), (1.880, .150, .178, .012), (1.945, .112, .135, .012), (1.972, .045, .055, .010)):
        kr.append([b.verts.new((a * math.cos(2 * math.pi * i / N + .31), dy + c * math.sin(2 * math.pi * i / N + .31), z)) for i in range(N)])
    F = [b.faces.new((p[i], p[(i + 1) % N], q[(i + 1) % N], q[i])) for p, q in zip(kr, kr[1:]) for i in range(N)] + [b.faces.new(kr[-1])]
    ks = [b.verts.new(p) for p in ((-.125, -.12, 1.800), (.125, -.12, 1.800), (.105, -.315, 1.782), (0, -.340, 1.780), (-.105, -.315, 1.782), (-.125, -.12, 1.818), (.125, -.12, 1.818), (.105, -.315, 1.797), (0, -.340, 1.795), (-.105, -.315, 1.797))]
    F += [b.faces.new(ks[:5][::-1]), b.faces.new(ks[5:])] + [b.faces.new((ks[i], ks[(i + 1) % 5], ks[(i + 1) % 5 + 5], ks[i + 5])) for i in range(5)]
    for f in F:
        f.material_index = ci
        for v in f.verts:
            v[dl][hi] = 1.
    b.to_mesh(me)
    b.free()
    for i, m in enumerate(D.face.data.materials):
        if m and m.name.startswith("muz_oboci"):
            n = m.copy()
            next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = srgb("#B07A2A")
            D.face.data.materials[i] = n
        elif m and m.name.startswith("muz_duhovka"):
            n = m.copy()
            next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = srgb("#3B82D6")
            D.face.data.materials[i] = n


dan()


def stativ_kamera(i=0):
    """Kamera na stativu (stažené kusy) s červeným světýlkem; vrací funkci, která ji postaví."""
    st, ka = rekv("stativ", i), rekv("kamera", i)
    o = Obj(f"rec{i}")
    o.ball((0, 0, 0), (.017,) * 3, S_REC, 1)
    sv = vlastni(o.done())

    def f(x, y, yaw, z=0., sviti=True, naklon=0.):
        M = T((x, y, z)) @ R4(yaw)
        dej(st, M)
        K_ = M @ T((0, 0, 1.20)) @ Rx(naklon).to_4x4()
        dej(ka, K_)
        if sviti:
            dej(sv, K_ @ T((-.07, -.155, .30)))
    return f


def cislice(jm, s, vel, m, hl=.05):
    return vlastni(text(jm, s, vel, m, hl))


class Roj:
    """n kopií jednoho tvaru v jedné síti; každá se umisťuje maticí (papíry, srdíčka, kazety, písmena…)."""

    def __init__(self, jm, vzor, n):
        self.jm, self.n = jm, n
        me = vzor.data
        self.p = np.array([tuple(q.co) for q in me.vertices])
        nv, F, mi = len(self.p), [tuple(p.vertices) for p in me.polygons], [p.material_index for p in me.polygons]
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata(np.tile(self.p, (n, 1)).tolist(), [], [tuple(i + nv * a for i in f) for a in range(n) for f in F])
        for m in me.materials:
            self.me.materials.append(m)
        self.me.polygons.foreach_set("material_index", np.tile(mi, n).astype(np.int32))
        if "Barva" in me.attributes:
            a = me.attributes["Barva"]
            d = np.empty(len(a.data) * 4, np.float32)
            a.data.foreach_get("color", d)
            self.me.attributes.new("Barva", "FLOAT_COLOR", a.domain).data.foreach_set("color", np.tile(d, n))
        self.o = vlastni(bpy.data.objects.new(jm, self.me))
        sc.collection.objects.link(self.o)
        if vzor.name not in REKV:                                   # samotný vzor ve scéně nemá být vidět
            vzor.hide_render = True

    def set(self, Ms):
        """Ms = seznam matic (kratší než n → zbytek schovaný)."""
        A_ = np.zeros((self.n, 4, 4))
        for i, m in enumerate(Ms[:self.n]):
            A_[i] = np.array(m)
        q = np.einsum("nij,kj->nki", A_[:, :3, :3], self.p) + A_[:, None, :3, 3]
        q[len(Ms):] = (0, 0, -50)
        self.me.vertices.foreach_set("co", q.reshape(-1).astype(np.float32))
        self.me.update()
        # rámeček jen z viditelných kusů
        zapis(self.jm, [self.o], ot(np.round(A_, 3).tolist()))
        self.o["n"] = len(Ms)


def na_usecku(a0, a1, b0, b1, natoc=0.):
    """Matice, která úsečku a0–a1 v modelu položí na b0–b1 ve světě (jednotné zvětšení)."""
    a0, a1, b0, b1 = map(V, (a0, a1, b0, b1))
    u, v = a1 - a0, b1 - b0
    return T(b0) @ (u.rotation_difference(v)).to_matrix().to_4x4() @ Matrix.Rotation(rad(natoc), 4, u) @ zv(v.length / u.length) @ T(-a0)


def tyc(jm, r_, m, seg=6):
    """Tyč jednotkové délky podél Z; umisťuje se funkcí mezi()."""
    o = Obj(jm)
    o.cyl((0, 0, 0), (0, 0, 1), r_, r_, m, seg)
    return vlastni(pevne(o.done()))


def mezi(o, a, b):
    a, b = V(a), V(b)
    v = b - a
    return dej(o, T(a) @ V((0, 0, 1)).rotation_difference(v).to_matrix().to_4x4() @ zv(1, 1, max(v.length, 1e-3)))


def pred_kamerou(x, y, d):
    """Matice pro věc drženou před objektivem (líc −Y ke kameře)."""
    return kam.matrix_world @ T((x, y, -d)) @ Rx(-90).to_4x4()


def lezi(q, x, y, z, yaw, **kw):
    """Leží na zádech (z = výška podložky), hlavou ve směru yaw (0 = dozadu)."""
    n = lambda *v: tuple(V((x, y, z)) + Rz(yaw) @ V(v))
    s = lambda *v: tuple(Rz(yaw) @ V(v))
    d = dict(hip=(x, y, z + .13), yaw=yaw, pitch=-88, bend=4, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=n(.42, .28, .08), R=n(-.42, .28, .08), Ld=s(.7, -.6, 0), Rd=s(-.7, -.6, 0), Lp=(0, 0, 1), Rp=(0, 0, 1), Lpole=s(.6, .3, -.2), Rpole=s(-.6, .3, -.2), pest=(24, 24),
             fL=(*n(.16, -.80, .10), yaw + 14, -70), fR=(*n(-.16, -.80, .10), yaw - 14, -70), kolena=(0, 0, 1))
    d.update(kw)
    return d
