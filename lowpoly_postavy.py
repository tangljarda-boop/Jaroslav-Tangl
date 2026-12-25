"""
Low-poly postavy (muž, žena, kočka) – Blender Python (bpy).

Spuštění v Blenderu:  Scripting -> Open -> Run Script
Z příkazové řádky:    blender --python lowpoly_postavy.py
                      (volitelně:  LOWPOLY_OUT=/cesta/slozka  -> uloží .blend, .glb a náhledy)

Každá postava = 1 mesh (ploché stínování, materiály po barvách) + armature (kostra)
+ akce uložené v NLA stopách:
  Muž / Žena:  Idle, Walk, Wave
  Kočka:       Idle, Walk, Jump (skok po parabole, dopad předníma tlapkama)
Po spuštění hraje akce "Idle"; ostatní NLA stopy odmlčíš/zapneš (M) podle potřeby.

Osy: Z nahoru, postavy se dívají do -Y. Levá strana postavy = +X (kosti *.L), pravá = -X (*.R).
"""
import math
import os

import bpy
import bmesh  # noqa: E402 (musí být až po bpy)
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

OUT = os.environ.get("LOWPOLY_OUT", "")
PREVIEW = bool(os.environ.get("LOWPOLY_PREVIEW"))
VYRAZ = bool(os.environ.get("MUZ_VYRAZ"))  # 1 = výrazový muž: velká hlava, viditelné oči, obočí, mimika
ZVYRAZ = bool(os.environ.get("ZENA_VYRAZ"))  # 1 = výrazová žena ve stejném stylu
KVYRAZ = bool(os.environ.get("KOCKA_VYRAZ"))  # 1 = výrazová kočka: přesně podle předlohy, oči, mimika, tlapky na IK

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

# --------------------------------------------------------------------------- materiály
_mats = {}


def srgb(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        v = int(h[i:i + 2], 16) / 255
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mat(name, hexcol):
    """Matný, plochý materiál (bez lesku)."""
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(hexcol)
        b.inputs["Roughness"].default_value = 1.0
        for k in ("Specular IOR Level", "Specular"):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        m.diffuse_color = srgb(hexcol)
        _mats[name] = m
    return _mats[name]


def mat_tattoo(name, skin_hex, ink_hex):
    """Tetování: kůže prolínaná tmavým inkoustem přes procedurální šum (bez textury)."""
    if name in _mats:
        return _mats[name]
    m = mat(name, skin_hex)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc, noise, ramp, mix = (nt.nodes.new(t) for t in (
        "ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMix"))
    mix.data_type = "RGBA"
    noise.inputs["Scale"].default_value = 28
    noise.inputs["Detail"].default_value = 6
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[1].position = 0.55
    mix.inputs["A"].default_value = srgb(skin_hex)
    mix.inputs["B"].default_value = srgb(ink_hex)
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    m.diffuse_color = srgb(ink_hex)
    return m


# --------------------------------------------------------------------------- tvorba meshe
class Mesher:
    """Skládá low-poly primitiva do jednoho bmeshe; každý vrchol má váhu 1 na jedné kosti."""

    def __init__(self, bones):
        self.bm = bmesh.new()
        self.uid = self.bm.verts.layers.int.new("uid")   # stálé číslo vrcholu (odkazy BMVert operátory ruší)
        self.dl = self.bm.verts.layers.deform.verify()
        self.n_uid = 0
        self.bones = bones
        self.mats = []

    def tag(self, v):
        if not v[self.uid]:
            self.n_uid += 1
            v[self.uid] = self.n_uid
        return v[self.uid]

    def index_of(self):
        """uid -> index vrcholu"""
        self.bm.verts.index_update()
        return {v[self.uid]: v.index for v in self.bm.verts if v[self.uid]}

    def _done(self, res, bone, m):
        if m not in self.mats:
            self.mats.append(m)
        mi, bi = self.mats.index(m), self.bones.index(bone)
        faces = set()
        for v in res["verts"]:
            v[self.dl][bi] = 1.0
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = mi
            f.smooth = False

    def box(self, c, size, bone, m, rot=(0, 0, 0)):
        M = (Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
             @ Matrix.Diagonal((*size, 1)))
        self._done(bmesh.ops.create_cube(self.bm, size=1.0, matrix=M), bone, m)

    def ball(self, c, r, bone, m, sub=1, rot=(0, 0, 0)):
        M = (Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
             @ Matrix.Diagonal((*r, 1)))
        self._done(bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=M), bone, m)

    def loft(self, rings, bone, m, axis="z", n=8, cap=True):
        """Tvarované těleso po patrech. ring = (t, a, f, b[, cx, cy]):
        t = poloha podél osy, a = půlšířka (X), f/b = přední/zadní (osa z: -Y/+Y, osa y: nahoře/dole),
        cx/cy = posun středu. První vrchol každého patra leží uprostřed 'předu' (ostrá hrana)."""
        vs = []
        for r in rings:
            t, a, f, b = r[:4]
            cx, cy = (r[4], r[5]) if len(r) > 4 else (0.0, 0.0)
            row = []
            for k in range(n):
                th = 2 * math.pi * k / n
                c = math.cos(th)
                u = a * math.sin(th) + cx
                if axis == "z":
                    w = (-f * c if c >= 0 else -b * c) + cy
                    row.append(self.bm.verts.new((u, w, t)))
                else:
                    w = (f * c if c >= 0 else b * c) + cy
                    row.append(self.bm.verts.new((u, t, w)))
            vs.append(row)
        faces = []
        for i in range(len(vs) - 1):
            for k in range(n):
                faces.append(self.bm.faces.new((vs[i][k], vs[i][(k + 1) % n], vs[i + 1][(k + 1) % n], vs[i + 1][k])))
        if cap:
            faces.append(self.bm.faces.new(vs[0][::-1]))
            faces.append(self.bm.faces.new(vs[-1]))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._done({"verts": [v for row in vs for v in row]}, bone, m)

    def tube(self, rings, m, n=8):
        """Těleso podél dráhy v rovině YZ s plynulými váhami. ring = (střed, směr, a, f, b, {kost: váha});
        a = půlšířka (X), f/b = rozměr na stranu směr × X a na opačnou. Nahoře i dole je ploška, ne hrana."""
        vs, k0 = [], 1 / math.cos(math.pi / n)
        for c, d, a, f, b, _ in rings:
            e = Vector(d).normalized().cross(Vector((1, 0, 0)))
            row = []
            for k in range(n):
                th = 2 * math.pi * (k + .5) / n
                w = math.cos(th) * k0
                row.append(self.bm.verts.new(Vector(c) + Vector((a * k0 * math.sin(th), 0, 0)) + e * (w * (f if w > 0 else b))))
            vs.append(row)
        fs = [self.bm.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k])) for p, q in zip(vs, vs[1:]) for k in range(n)]
        fs += [self.bm.faces.new(vs[0][::-1]), self.bm.faces.new(vs[-1])]
        bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        self._done({"verts": [v for row in vs for v in row]}, next(iter(rings[0][5])), m)
        for row, rg in zip(vs, rings):
            for v in row:
                v[self.dl].clear()
                for bn, w in rg[5].items():
                    v[self.dl][self.bones.index(bn)] = w

    def poly(self, pts, faces, bone, m):
        vs = [self.bm.verts.new(p) for p in pts]
        fs = [self.bm.faces.new([vs[i] for i in f]) for f in faces]
        bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        self._done({"verts": vs}, bone, m)
        return vs

    def cyl(self, p0, p1, r0, r1, bone, m, seg=6, squash=(1, 1)):
        """Komolý kužel z bodu p0 (poloměr r0) do p1 (poloměr r1); squash = zploštění (X, Y)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        M = Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((squash[0], squash[1], 1, 1))
        self._done(bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg,
                                         radius1=r0, radius2=r1, depth=d.length, matrix=M), bone, m)


    def hand(self, wrist, d, palm, sd, m, s=1.0):
        """Ruka s dlaní, čtyřmi prsty (3 články) a palcem (2 články); každý článek má svou kost."""
        w, d, palm, th = Vector(wrist), Vector(d).normalized(), Vector(palm).normalized(), Vector((0, -1, 0))

        def seg(p0, p1, w0, w1, t0, t1, side, bone):
            ax = (p1 - p0).normalized()
            nrm = ax.cross(side).normalized()
            vs = [self.bm.verts.new(p + side * (a * ww) + nrm * (b * tt))
                  for p, ww, tt in ((p0, w0, t0), (p1, w1, t1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            fs = [self.bm.faces.new([vs[i] for i in q]) for q in
                  ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
            bmesh.ops.recalc_face_normals(self.bm, faces=fs)
            self._done({"verts": vs}, bone, m)

        seg(w - d * .012 * s, w + d * .080 * s, .024 * s, .038 * s, .019 * s, .015 * s, th, "hand" + sd)
        for nm, pts, axs, _ in prsty(w, d, palm, sd, s):
            thumb = nm == "palec"
            W = (.0125, .0105, .0070) if thumb else (.0086, .0084, .0078, .0060)
            T = (.0120, .0100, .0070) if thumb else (.0096, .0090, .0080, .0062)
            for i in range(len(pts) - 1):
                side = (pts[1] - pts[0]).normalized().cross(palm).normalized() if thumb else th
                back = (pts[i + 1] - pts[i]).normalized() * (.003 * s if i else 0)      # přesah kloubu
                seg(pts[i] - back, pts[i + 1], W[i] * s, W[i + 1] * s, T[i] * s, T[i + 1] * s, side, "%s%d%s" % (nm, i + 1, sd))


def prsty(w, d, palm, sd, s):
    """Klouby prstů: (jméno, body, osy ohybu, podíl ovladače pěsti)."""
    w, d, palm, th = Vector(w), Vector(d).normalized(), Vector(palm).normalized(), Vector((0, -1, 0))
    axis, out = d.cross(palm), []
    for i, (nm, ln) in enumerate((("ukazovak", .072), ("prostrednik", .080), ("prstenik", .075), ("malik", .060))):
        dd = (d + th * (.10 - .067 * i)).normalized()
        k = w + d * .077 * s + th * ((.0285 - .019 * i) * s)
        out.append((nm, [k + dd * ln * s * q for q in (0, .45, .77, 1.05)], [axis] * 3, (.80, .90, .55)))
    t0 = w + d * .018 * s + th * .020 * s
    td = (d * .62 + th * .74 + palm * .22).normalized()
    t1 = t0 + td * .042 * s
    out.append(("palec", [t0, t1, t1 + (td + d * .5).normalized() * .034 * s], [axis, palm * (-1 if sd == ".L" else 1)], (.35, .55)))
    return out


def kosti_ruky(bones, w, d, palm, sd, s):
    w, d, palm = Vector(w), Vector(d).normalized(), Vector(palm).normalized()
    for nm, pts, axs, _ in prsty(w, d, palm, sd, s):
        for i in range(len(pts) - 1):
            v = pts[i + 1] - pts[i]
            bones.append(("%s%d%s" % (nm, i + 1, sd), tuple(pts[i]), tuple(pts[i + 1]),
                          "%s%d%s" % (nm, i, sd) if i else "hand" + sd, axs[i].cross(v)))
    up = -palm * .06
    bones.append(("ovl_pest" + sd, tuple(w + d * .04 * s + up), tuple(w + d * .12 * s + up), "hand" + sd, d.cross(palm).cross(d)))


def nastroje_ovladacu(arm):
    """Vrátí funkce ring (tvar ovladače), link (kost poslouchá ovladač) a setup (rozsah a vzhled ovladače)."""
    bpy.context.view_layer.update()

    def ring(name, rad, plane):
        me = bpy.data.meshes.get(name)
        if not me:
            me = bpy.data.meshes.new(name)
            pts = [(rad * math.cos(2 * math.pi * k / 24), rad * math.sin(2 * math.pi * k / 24)) for k in range(24)]
            me.from_pydata([{"XZ": (x, 0, y), "YZ": (0, x, y), "XY": (x, y, 0)}[plane] for x, y in pts], [(k, (k + 1) % 24) for k in range(24)], [])
        return bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    pb = arm.pose.bones

    def link(ctrl, bone, infl, osy="XYZ", jmeno="Ovladac"):
        c = pb[bone].constraints.new("COPY_ROTATION")
        c.name, c.target, c.subtarget = jmeno, arm, ctrl
        c.owner_space = c.target_space = "LOCAL"
        c.use_x, c.use_y, c.use_z = ("X" in osy), ("Y" in osy), ("Z" in osy)
        c.mix_mode, c.euler_order, c.influence = "BEFORE", "ZXY", infl

    def setup(ctrl, lim, shape, pal):
        b = pb[ctrl]
        b.rotation_mode, b.lock_location, b.lock_scale = "ZXY", (True,) * 3, (True,) * 3
        c = b.constraints.new("LIMIT_ROTATION")
        c.name, c.owner_space, c.euler_order, c.use_transform_limit = "Rozsah", "LOCAL", "ZXY", True
        for ax, (lo, hi) in zip("xyz", lim):
            setattr(c, "use_limit_" + ax, True)
            setattr(c, "min_" + ax, math.radians(lo))
            setattr(c, "max_" + ax, math.radians(hi))
        b.custom_shape, b.use_custom_shape_bone_size = shape, False
        b.color.palette = b.bone.color.palette = pal
        b.bone.use_deform = False
    return ring, link, setup


def ovladace(arm):
    """Ovladače: ovl_pas a ovl_krk (otočení ±90°, krk i nahoru/dolů), ovl_pest.L/.R (ohne všechny prsty).
    Rozdělí otočení na víc kostí; jednotlivé kosti jde dál natáčet i samostatně."""
    ring, link, setup = nastroje_ovladacu(arm)
    pb = arm.pose.bones
    setup("ovl_pas", ((-25, 25), (-90, 90), (-20, 20)), ring("Ovladac_pas", .26, "XZ"), "THEME09")
    setup("ovl_krk", ((-40, 40), (-90, 90), (-20, 20)), ring("Ovladac_krk", .20, "XZ"), "THEME04")
    # náklon hlavně na horní kosti, až po otočení: postava kývá tím směrem, kam se dívá
    for ctrl, casti in (("ovl_pas", (("pas1", 1 / 3, 0), ("pas2", 1 / 3, .35), ("spine", 1 / 3, .65))),
                        ("ovl_krk", (("neck", .3, 0), ("krk2", .3, .35), ("head", .4, .65)))):
        for b, otoc, naklon in casti:
            if naklon:
                link(ctrl, b, naklon, "XZ", "Ovladac_naklon")
            link(ctrl, b, otoc, "Y", "Ovladac_otoceni")
    if "vlasy_zada1" in pb:                      # při záklonu hlavy visí zadní vlasy dál svisle, neprojdou tělem
        b = pb["vlasy_zada1"]
        osa = b.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))
        k = max(range(3), key=lambda i: abs(osa[i]))
        c = b.constraints.new("TRANSFORM")
        c.name, c.target, c.subtarget = "Zaklon", arm, "ovl_krk"
        c.owner_space = c.target_space = "LOCAL"
        c.map_from = c.map_to = "ROTATION"
        c.from_rotation_mode, c.mix_mode_rot, c.from_min_x_rot = "ZXY", "BEFORE", math.radians(-40)
        for i, ax in enumerate("xyz"):
            setattr(c, "map_to_%s_from" % ax, "X")
            setattr(c, "to_min_%s_rot" % ax, math.radians(40) * osa[i] if i == k else 0)
    for sd in (".L", ".R"):
        setup("ovl_pest" + sd, ((-15, 100), (0, 0), (0, 0)), ring("Ovladac_pest", .05, "YZ"), "THEME01")
        for nm, _, axs, inf in prsty((0, 0, 0), (1, 0, 0), (0, 0, -1), sd, 1):
            for i in range(len(axs)):
                link("ovl_pest" + sd, "%s%d%s" % (nm, i + 1, sd), inf[i])
        pb["ovl_pest" + sd].rotation_euler.x = math.radians(20)      # uvolněná ruka


def vahy_pasu(ms, knots):
    """Plynulé váhy trupu podle výšky: hips -> pas1 -> pas2 -> spine."""
    names = ("hips", "pas1", "pas2", "spine")
    ids, si = [ms.bones.index(n) for n in names], ms.bones.index("spine")
    for v in ms.bm.verts:
        if si in v[ms.dl]:
            z = v.co.z
            v[ms.dl].clear()
            if z <= knots[0] or z >= knots[3]:
                v[ms.dl][ids[0 if z <= knots[0] else 3]] = 1.0
                continue
            k = max(i for i in range(3) if z >= knots[i])
            u = (z - knots[k]) / (knots[k + 1] - knots[k])
            v[ms.dl][ids[k]], v[ms.dl][ids[k + 1]] = 1 - u, u


def mir(v):
    return (-v[0], v[1], v[2])


# --------------------------------------------------------------------------- kostra
def sym(bones, name, head, tail, parent, roll_free=True):
    """Přidá dvojici .L (+X) a .R (-X). parent může obsahovat {s} = přípona strany."""
    for s, f in ((".L", lambda v: v), (".R", mir)):
        bones.append((name + s, f(head), f(tail), parent.format(s=s) if parent else None))


def build_armature(name, bones):
    data = bpy.data.armatures.new(name + "_Kostra")
    arm = bpy.data.objects.new(name + "_Kostra", data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, h, t, p, *zv in bones:
        eb = data.edit_bones.new(n)
        eb.head, eb.tail = Vector(h), Vector(t)
        if zv:
            eb.align_roll(zv[0])
        if p:
            eb.parent = data.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    data.display_type = "STICK"
    arm.show_in_front = True
    return arm


def finish(ms, arm, name):
    me = bpy.data.meshes.new(name)
    ms.bm.to_mesh(me)
    ms.bm.free()
    me.attributes.remove(me.attributes["uid"])
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    obj.parent = arm
    for b in ms.bones:
        obj.vertex_groups.new(name=b)
    for m in ms.mats:
        me.materials.append(m)
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return obj


# =========================================================================== MUŽ (T-pose)
def build_man():
    bones = [
        ("hips", (0, 0, .95), (0, 0, 1.05), None),
        ("pas1", (0, 0, .97), (0, 0, 1.01), "hips"),
        ("pas2", (0, 0, 1.01), (0, 0, 1.05), "pas1"),
        ("spine", (0, 0, 1.05), (0, 0, 1.25), "pas2"),
        ("chest", (0, 0, 1.25), (0, 0, 1.45), "spine"),
        ("neck", (0, 0, 1.45), (0, 0, 1.50), "chest"),
        ("krk2", (0, 0, 1.50), (0, 0, 1.54), "neck"),
        ("head", (0, 0, 1.54), (0, 0, 1.80), "krk2"),
        ("ovl_pas", (0, 0, 1.06), (0, 0, 1.16), "hips"),
        ("ovl_krk", (0, 0, 1.50), (0, 0, 1.60), "chest"),
    ]
    sym(bones, "shoulder", (.03, 0, 1.43), (.17, 0, 1.415), "chest")
    sym(bones, "upper_arm", (.17, 0, 1.415), (.45, 0, 1.385), "shoulder{s}")
    sym(bones, "forearm", (.45, 0, 1.385), (.66, 0, 1.36), "upper_arm{s}")
    sym(bones, "hand", (.66, 0, 1.36), (.82, 0, 1.335), "forearm{s}")
    sym(bones, "thigh", (.09, 0, .92), (.11, 0, .46), "hips")
    sym(bones, "shin", (.11, 0, .46), (.13, 0, .12), "thigh{s}")
    sym(bones, "foot", (.13, 0, .12), (.13, -.16, .05), "shin{s}")
    HS = 1.25 if VYRAZ else 1.08
    ruka = {".L": ((.66, 0, 1.36), (.16, 0, -.025), (-.025, 0, -.16)), ".R": ((-.66, 0, 1.36), (-.16, 0, -.025), (.025, 0, -.16))}
    for sd, (w_, d_, p_) in ruka.items():
        kosti_ruky(bones, w_, d_, p_, sd, HS)
    arm = build_armature("Muz", bones)
    ovladace(arm)
    ms = Mesher([b[0] for b in bones])

    skin, hair, beard = mat("muz_kuze", "#E2A383"), mat("muz_vlasy", "#6A4731"), mat("muz_vousy", "#6E5240")
    shirt, pants = mat("muz_tricko", "#151515"), mat("muz_kalhoty", "#0F0F10")
    white, black = mat("muz_bila", "#F2F2F2"), mat("muz_cerna", "#060606")
    tat = mat_tattoo("muz_tetovani", "#E2A383", "#2B2220")

    # trup (tričko): vypouklý hrudník, mírně zúžený pas
    ms.loft([(.92, .168, .115, .125), (1.00, .169, .115, .125), (1.04, .1695, .115, .125), (1.08, .170, .115, .125),
             (1.12, .173, .116, .126), (1.16, .177, .117, .127), (1.20, .180, .118, .128)], "spine", shirt)
    vahy_pasu(ms, (1.00, 1.06, 1.12, 1.18))
    ms.loft([(1.20, .180, .118, .128), (1.31, .192, .125, .135), (1.43, .205, .118, .122),
             (1.49, .140, .090, .095), (1.51, .075, .070, .075)], "chest", shirt)
    # pánev (kalhoty)
    ms.loft([(.80, .178, .112, .130), (.95, .172, .112, .128), (1.00, .165, .110, .125)], "hips", pants)
    # logo na hrudi (na straně +X z pohledu zepředu)
    for dx, dz, w, h, rz in ((.0, .0, .05, .008, 0), (.014, .014, .008, .036, 22), (-.016, -.004, .008, .03, -16)):
        ms.box((.075 + dx, -.108, 1.295 + dz), (w, .008, h), "chest", white, (0, 0, rz))
    # krk
    ms.loft([(1.46, .050, .050, .055), (1.56, .046, .046, .050)], "neck", skin)
    # hlava: lebka od brady po temeno (10 stěn), vlasy, plnovous
    ms.loft([(1.515, .034, .078, .050), (1.555, .066, .092, .085), (1.605, .082, .099, .102), (1.655, .092, .101, .111),
             (1.705, .094, .097, .115), (1.750, .086, .086, .106), (1.775, .060, .060, .082), (1.790, .028, .028, .045)],
            "head", skin, n=10)
    ms.loft([(1.640, .098, .040, .120), (1.690, .100, .060, .122), (1.725, .099, .106, .124), (1.765, .092, .098, .114),
             (1.795, .064, .070, .088), (1.812, .028, .030, .046)], "head", hair, n=10)
    ms.loft([(1.502, .040, .086, .040), (1.545, .072, .102, .060), (1.590, .087, .106, .040), (1.610, .078, .103, .030)],
            "head", beard, n=10)
    ms.box((0, -.101, 1.598), (.052, .014, .014), "head", beard)          # knír
    if not VYRAZ:
        ms.box((0, -.101, 1.575), (.022, .010, .006), "head", black)      # ústa
    ms.cyl((0, -.090, 1.655), (0, -.128, 1.622), .017, .008, "head", skin, 4)  # nos
    gz, gy = (.092, -.002) if VYRAZ else (0, 0)                               # VYRAZ: brýle zvednuté na čelo
    for s_ in (1, -1):
        ms.box((s_ * .097, .005, 1.650), (.012, .034, .050), "head", skin)    # uši
        ms.box((s_ * .043, -.098 + gy, 1.668 + gz), (.066, .012, .044), "head", black, (-38 if VYRAZ else 0, 0, s_ * -12))  # skla
        ms.box((s_ * .087, -.050 + gy, 1.675 + gz), (.008, .100, .010), "head", black)  # stranice
    ms.box((0, -.104 + gy, 1.675 + gz), (.024, .012, .010), "head", black)    # můstek
    # ruce: krátký rukáv, kůže, předloktí (pravé = tetování), dlaň
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f((.13, 0, 1.425)), f((.335, 0, 1.395)), .078, .066, "upper_arm" + sd, shirt, 8)
        ms.cyl(f((.335, 0, 1.395)), f((.45, 0, 1.385)), .046, .040, "upper_arm" + sd, skin, 6)
        ms.cyl(f((.45, 0, 1.385)), f((.66, 0, 1.36)), .040, .029, "forearm" + sd, skin if sd == ".L" else tat, 6)
        ms.hand(*ruka[sd], sd, skin, HS)
    # nohy: kalhoty (mírně rozkročené) + bílé tenisky
    for sd, sg in ((".L", 1), (".R", -1)):
        ms.loft([(.88, .092, .095, .105, sg * .09, 0), (.66, .082, .085, .092, sg * .10, 0), (.46, .066, .070, .072, sg * .11, 0)],
                "thigh" + sd, pants)
        ms.loft([(.46, .066, .070, .072, sg * .11, 0), (.30, .058, .060, .063, sg * .12, 0), (.12, .046, .050, .052, sg * .13, 0)],
                "shin" + sd, pants)
        ms.loft([(.00, .058, .135, .135, sg * .13, -.035), (.04, .060, .135, .130, sg * .13, -.035),
                 (.09, .055, .100, .125, sg * .13, -.035), (.14, .046, .040, .110, sg * .13, -.035)], "foot" + sd, white)
    if VYRAZ:
        big_head(ms)
        build_face(arm, [b[0] for b in bones])
    return finish(ms, arm, "Muz"), arm


# --------------------------------------------------------------------------- výrazový obličej (MUZ_VYRAZ=1, ZENA_VYRAZ=1)
HEAD_SCALE, HEAD_PIVOT = 1.42, Vector((0, 0, 1.525))
Z_SCALE, Z_PIVOT = 1.48, Vector((0, 0, 1.445))


def big_head(ms, scale=HEAD_SCALE, pivot=HEAD_PIVOT):
    hi = [i for i, b in enumerate(ms.bones) if b == "head" or b.startswith("vlasy_")]
    for v in ms.bm.verts:
        if any(i in v[ms.dl] for i in hi):
            v.co = pivot + (v.co - pivot) * scale


def build_face(arm, bones, zena=False):
    """Oči, víčka, obočí a pusa jako samostatný mesh s tvarovými klíči (0..1):
    Mrk, Soustredeni, PohledL, PohledP, OboNahoru, OboDolu, Usmev, Udiv."""
    ms = Mesher(bones)
    white, iris, black = mat("muz_oko_bila", "#FBF8F0"), mat("muz_duhovka", "#2C6B4C"), mat("muz_cerna", "#060606")
    lid, brow = mat("muz_vicko", "#CF8D6C"), mat("muz_oboci", "#3A2418")
    if zena:
        iris, lid, brow = mat("zena_duhovka", "#7B4A22"), mat("zena_vicko", "#D79A80"), mat("zena_oboci", "#3E2415")
    red, teeth = mat("muz_pusa", "#4A1414"), mat("muz_zuby", "#FFFDF6")
    shapes = {k: {} for k in ("Mrk", "Soustredeni", "PohledL", "PohledP", "OboNahoru", "OboDolu", "Usmev", "Udiv")}

    def part(fn):
        n = len(ms.bm.verts)
        fn()
        ms.bm.verts.ensure_lookup_table()
        return [ms.bm.verts[i] for i in range(n, len(ms.bm.verts))]

    def grid(fn, rows, cols, m, keys):
        """Plocha rows x cols; fn(klíč, i, j) vrací polohu, klíč None = základ."""
        vs = [[ms.bm.verts.new(fn(None, i, j)) for j in range(cols)] for i in range(rows)]
        for i in range(rows - 1):
            for j in range(cols - 1):
                ms.bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
        ms._done({"verts": [v for row in vs for v in row]}, "head", m)
        for k in keys:
            for i in range(rows):
                for j in range(cols):
                    shapes[k][ms.tag(vs[i][j])] = Vector(fn(k, i, j))

    for s_ in (1, -1):
        c = Vector((s_ * .041, -.080, 1.660))
        rx, ry, rz = .030, .024, .029
        ms.ball(c, (rx, ry, rz), "head", white, 2)
        for rad, y, m in ((.0170, -.1005, iris), (.0095, -.1040, black)):
            for v in part(lambda: ms.ball((c.x - s_ * .004, y, c.z), (rad, .0045, rad), "head", m, 2)):
                shapes["PohledL"][ms.tag(v)] = v.co + Vector((.012, .003, .001))
                shapes["PohledP"][ms.tag(v)] = v.co + Vector((-.012, .003, .001))
        for v in part(lambda: ms.ball((c.x - s_ * .004 + .006, -.1080, c.z + .006), (.0036, .002, .0036), "head", teeth, 1)):
            shapes["PohledL"][ms.tag(v)] = v.co + Vector((.012, .003, .001))
            shapes["PohledP"][ms.tag(v)] = v.co + Vector((-.012, .003, .001))

        def lidf(k, i, j, c=c):
            e0 = {None: 50 if zena else 36, "Mrk": -50, "Soustredeni": 14}[k]
            e, a = math.radians(e0 + (90 - e0) * i / 5), math.radians(-90 + 180 * j / 8)
            return (c.x + rx * 1.10 * math.cos(e) * math.sin(a), c.y - .0325 * math.cos(e) * math.cos(a), c.z + rz * 1.12 * math.sin(e))
        grid(lidf, 6, 9, lid, ("Mrk", "Soustredeni"))
        if zena:                                          # řasy: tmavý lem víčka, vnější koutek protažený
            def lash(k, i, j, c=c, s_=s_):
                x, y, z = lidf(k, 0, j)
                out = max(0, s_ * (j - 4) / 4)
                return (x + s_ * .006 * out * i, y - .003 - .004 * i, z + (.0045 + .0065 * out) * i * (-.5 if k == "Mrk" else 1))
            grid(lash, 2, 9, black, ("Mrk", "Soustredeni"))
        for v in part(lambda: ms.box((s_ * .042, -.108, 1.705), (.054, .016, .008 if zena else .013), "head", brow, (0, s_ * (-3 if zena else 4), s_ * 14))):
            inner = 1 - min(1, max(0, (abs(v.co.x) - .015) / .054))
            shapes["OboNahoru"][ms.tag(v)] = v.co + Vector((0, -.002, .014 + .003 * inner))
            shapes["OboDolu"][ms.tag(v)] = v.co + Vector((-s_ * .004, -.003, .006 - .024 * inner))

    MZ = 1.572
    P = {None: (.023, .0015, .0045, .001), "Usmev": (.043, .001, .026, .013), "Udiv": (.013, .008, .012, 0)}

    def mouth(part_):
        def f(k, i, j):
            w, up, lo, cor = P[k]
            s = -1 + j / 5
            x, bulge = s * w, math.sqrt(max(0, 1 - s * s))
            zt, zb = MZ + cor * s * s + up * bulge, MZ + cor * s * s - lo * bulge
            if part_ == "rty":                            # rty: lem kolem pusy
                x *= 1.12
                zt, zb = zt + .0042 * bulge + .001, zb - .0058 * bulge - .001
                return (x, -.1138 + .36 * abs(x), zt + (zb - zt) * i)
            if part_ == "zuby":
                zb = zt - (.0085 * bulge if k == "Usmev" else 0)
            return (x, -(.1165 if part_ == "zuby" else .1150) + .36 * abs(x), zt + (zb - zt) * i)
        return f
    if zena:
        grid(mouth("rty"), 2, 11, mat("zena_rty_v", "#C9606A"), ("Usmev", "Udiv"))
    grid(mouth("pusa"), 2, 11, red, ("Usmev", "Udiv"))
    grid(mouth("zuby"), 2, 11, teeth, ("Usmev", "Udiv"))

    def sc(p):
        if zena:                                          # přenos na menší hlavu ženy
            x, y, z = p
            low = min(1, max(0, (1.660 - z) / .088))
            q = Vector((x * .86, y * .84 + .007 * low, 1.545 + (z - 1.660) * .82))
            return Z_PIVOT + (q - Z_PIVOT) * Z_SCALE
        return HEAD_PIVOT + (Vector(p) - HEAD_PIVOT) * HEAD_SCALE
    idx_of = ms.index_of()
    data = {k: {idx_of[u]: sc(p) for u, p in d.items()} for k, d in shapes.items()}
    for v in ms.bm.verts:
        v.co = sc(v.co)
    if zena:                                              # puntíky na mašli (tady nemají obrys)
        for s_ in (1, -1):
            for dx, dz in ((.022, 1.664), (.038, 1.682), (.040, 1.656), (.058, 1.698), (.057, 1.672), (.072, 1.686), (.071, 1.659), (.058, 1.647)):
                q = Vector((s_ * dx, -.0525 - .0078 * min(1, dx / .06) + .5 * max(0, dx - .06), dz))
                ms.ball(Z_PIVOT + (q - Z_PIVOT) * Z_SCALE, (.0085, .004, .0085), "head", mat("zena_ruzova", "#E970C4"), 2)
    obj = finish(ms, arm, "Zena_Oblicej" if zena else "Muz_Oblicej")
    obj.shape_key_add(name="Basis")
    for k, d in data.items():
        kb = obj.shape_key_add(name=k, from_mix=False)
        kb.value = 0                 # Blender 5.3 zakládá nové klíče s hodnotou 1
        for i, p in d.items():
            kb.data[i].co = p
    return obj


# =========================================================================== ŽENA (A-pose)
def build_woman():
    a = Vector((.743, 0, -.669))  # směr paže: ~42° pod vodorovnou
    sh = Vector((.17, 0, 1.33))
    el, wr, hd = sh + a * .27, sh + a * .51, sh + a * .68
    bones = [
        ("hips", (0, 0, .90), (0, 0, .98), None),
        ("pas1", (0, 0, .90), (0, 0, .94), "hips"),
        ("pas2", (0, 0, .94), (0, 0, .98), "pas1"),
        ("spine", (0, 0, .98), (0, 0, 1.14), "pas2"),
        ("chest", (0, 0, 1.14), (0, 0, 1.34), "spine"),
        ("neck", (0, 0, 1.34), (0, 0, 1.40), "chest"),
        ("krk2", (0, 0, 1.40), (0, 0, 1.45), "neck"),
        ("head", (0, 0, 1.45), (0, 0, 1.66), "krk2"),
        ("ovl_pas", (0, 0, 1.0), (0, 0, 1.10), "hips"),
        ("ovl_krk", (0, 0, 1.40), (0, 0, 1.50), "chest"),
    ]
    sym(bones, "shoulder", (.03, 0, 1.33), tuple(sh), "chest")
    sym(bones, "upper_arm", tuple(sh), tuple(el), "shoulder{s}")
    sym(bones, "forearm", tuple(el), tuple(wr), "upper_arm{s}")
    sym(bones, "hand", tuple(wr), tuple(hd), "forearm{s}")
    sym(bones, "thigh", (.09, 0, .88), (.10, 0, .50), "hips")
    sym(bones, "shin", (.10, 0, .50), (.105, 0, .12), "thigh{s}")
    sym(bones, "foot", (.105, 0, .12), (.105, -.13, .04), "shin{s}")
    if ZVYRAZ:                                             # kosti vlasů: záda a dva přední prameny
        sc = lambda x, y, z: tuple(Z_PIVOT + (Vector((x, y, z)) - Z_PIVOT) * Z_SCALE)
        for nm, pts in (("vlasy_zada", ((0, .072, 1.47), (0, .090, 1.36), (0, .098, 1.26), (0, .092, 1.19))),
                        ("vlasy_L", ((.088, -.030, 1.46), (.090, -.064, 1.36), (.084, -.076, 1.29), (.074, -.080, 1.225))),
                        ("vlasy_P", ((-.088, -.030, 1.46), (-.090, -.064, 1.36), (-.084, -.076, 1.29), (-.074, -.080, 1.225)))):
            for i in range(3):
                bones.append((nm + str(i + 1), sc(*pts[i]), sc(*pts[i + 1]), nm + str(i) if i else "head"))
    HS = 1.08 if ZVYRAZ else .95
    ruka = {".L": (wr, a, Vector((a.z, 0, -a.x))), ".R": (Vector(mir(wr)), Vector(mir(a)), Vector((-a.z, 0, -a.x)))}
    for sd, (w_, d_, p_) in ruka.items():
        kosti_ruky(bones, w_, d_, p_, sd, HS)
    arm = build_armature("Zena", bones)
    ovladace(arm)
    ms = Mesher([b[0] for b in bones])

    skin, hair = mat("zena_kuze", "#E9B698"), mat("zena_vlasy", "#6B4630")
    blouse, white = mat("zena_halenka", "#F3F3F5"), mat("zena_bila", "#FAFAFA")
    jeans, jeans2 = mat("zena_dzinsy", "#335C8C"), mat("zena_dzinsy_manzeta", "#4A5DAE")
    pink, black = mat("zena_ruzova", "#E970C4"), mat("zena_cerna", "#0A0A0A")
    silver, eye = mat("zena_stribro", "#C8CCD2"), mat("zena_oko", "#6B4A2E")
    lips = mat("zena_rty", "#B86A66")

    # halenka: pas užší, poprsí, rameno
    ms.loft([(.91, .165, .108, .122), (.95, .155, .102, .116), (.985, .146, .097, .109), (1.02, .137, .092, .104), (1.05, .130, .088, .100),
             (1.08, .133, .092, .100), (1.11, .137, .096, .100), (1.14, .140, .100, .100)], "spine", blouse)
    ms.loft([(1.14, .140, .100, .100), (1.25, .155, .118, .100), (1.31, .165, .108, .095),
             (1.36, .170, .080, .080), (1.40, .068, .055, .060)], "chest", blouse)
    # pánev (džíny)
    hw = .012 if ZVYRAZ else 0                             # širší boky podle předlohy
    ms.loft([(.77, .170 + hw, .100, .125), (.86, .175 + hw, .105, .132), (.95, .150, .098, .112)], "hips", jeans)
    # výstřih do véčka + límec + knoflíky
    if ZVYRAZ:                                             # výstřih do V + límec
        vs = [ms.bm.verts.new(q) for q in ((-.042, -.070, 1.398), (.042, -.070, 1.398), (0, -.1235, 1.292),
                                           (-.042, -.040, 1.398), (.042, -.040, 1.398), (0, -.090, 1.292))]
        fs = [ms.bm.faces.new([vs[i] for i in q]) for q in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0))]
        bmesh.ops.recalc_face_normals(ms.bm, faces=fs)
        ms._done({"verts": vs}, "chest", skin)
        for sg in (1, -1):
            ms.box((sg * .037, -.098, 1.350), (.030, .012, .105), "chest", white, (-26, sg * 22, sg * 20))
    else:
        ms.box((0, -.092, 1.345), (.07, .016, .075), "chest", skin, (-8, 0, 0))
        for sg in (1, -1):
            ms.box((sg * .045, -.098, 1.36), (.040, .014, .095), "chest", blouse, (-8, 0, sg * 22))
    for z, bn in ((1.28, "chest"), (1.20, "chest"), (1.12, "spine"), (1.04, "spine")):
        ms.box((0, -.113 if z > 1.15 else -.098, z), (.012, .008, .012), bn, black)
    vahy_pasu(ms, (.95, 1.005, 1.06, 1.115))
    # krk + hlava
    ms.loft([(1.37, .034, .034, .038), (1.46, .031, .031, .034)], "neck", skin)
    ms.loft([(1.442, .030, .060, .040), (1.472, .054, .078, .064), (1.515, .070, .084, .084), (1.565, .076, .084, .092),
             (1.605, .070, .076, .090), (1.630, .040, .046, .062), (1.642, .016, .020, .030)], "head", skin, n=10)
    if ZVYRAZ:
        ms.cyl((0, -.074, 1.532), (0, -.0985, 1.503), .010, .0085, "head", skin, 4)
    else:
        ms.cyl((0, -.080, 1.528), (0, -.098, 1.512), .012, .006, "head", skin, 4)
    def strand(rings, nm, first):
        """Pramen s plynulými vahami: patra od 'first' přebírají kosti nm1..nm3."""
        n0 = len(ms.bm.verts)
        ms.loft(rings, "head", hair)
        ms.bm.verts.ensure_lookup_table()
        hb = ["head"] + [nm + str(i) for i in (1, 2, 3)]
        for k in range(first, len(rings)):
            j = k - first
            for v in [ms.bm.verts[i] for i in range(n0 + k * 8, n0 + k * 8 + 8)]:
                v[ms.dl].clear()
                for b in (hb[min(j, 3)], hb[min(j + 1, 3)]):
                    v[ms.dl][ms.bones.index(b)] = 1.0 if j >= 3 else .5

    if ZVYRAZ:
        # vlasy s pěšinkou: vysoké čelo, delší záda do špičky, prameny přes ramena do špičky
        ms.loft([(1.50, .086, .010, .098), (1.55, .091, .030, .104), (1.588, .089, .058, .104), (1.612, .078, .086, .098),
                 (1.634, .056, .066, .078), (1.655, .022, .028, .036)], "head", hair, n=10)
        strand([(1.60, .084, .030, .056, 0, .046), (1.47, .096, .085, .046, 0, .072), (1.36, .108, .062, .036, 0, .090),
                 (1.26, .094, .024, .030, 0, .098), (1.19, .030, .014, .018, 0, .092)], "vlasy_zada", 1)
        for s_ in (1, -1):
            strand([(1.628, .012, .020, .030, s_ * .036, -.036), (1.600, .018, .030, .044, s_ * .066, -.034), (1.555, .017, .026, .070, s_ * .083, -.026),
                     (1.46, .020, .022, .060, s_ * .088, -.030), (1.36, .027, .020, .036, s_ * .090, -.064),
                     (1.29, .022, .017, .022, s_ * .084, -.076), (1.225, .005, .005, .006, s_ * .074, -.080)], "vlasy_L" if s_ > 0 else "vlasy_P", 3)
        # velká mašle s puntíky (stejná jako u kočky)
        for s_ in (1, -1):
            vs = [ms.bm.verts.new((s_ * x, y, z)) for x, y, z in (
                (.008, -.052, 1.652), (.008, -.052, 1.672), (.060, -.060, 1.712), (.078, -.052, 1.704), (.080, -.052, 1.650), (.062, -.060, 1.636),
                (.008, -.030, 1.652), (.008, -.030, 1.672), (.060, -.022, 1.712), (.078, -.030, 1.704), (.080, -.030, 1.650), (.062, -.022, 1.636))]
            fs = [ms.bm.faces.new(vs[:6]), ms.bm.faces.new(vs[6:][::-1])]
            fs += [ms.bm.faces.new((vs[i], vs[(i + 1) % 6], vs[6 + (i + 1) % 6], vs[6 + i])) for i in range(6)]
            bmesh.ops.recalc_face_normals(ms.bm, faces=fs)
            ms._done({"verts": vs}, "head", white)
        ms.ball((0, -.044, 1.662), (.014, .018, .015), "head", white)
        # detaily oblečení: kapsy, stehy a zip na džínách
        seam = mat("zena_steh", "#1B2E4C")
        for sg in (1, -1):
            ms.box((sg * .098, -.0985, .868), (.075, .010, .006), "hips", seam, (0, sg * 34, sg * 24))
            for dx, dz, w, h in ((0, .036, .076, .005), (-.038, 0, .005, .072), (.038, 0, .005, .072), (0, -.036, .076, .005)):
                px = .075 + dx
                ms.box((sg * px, .131 * math.sqrt(1 - (px / .188) ** 2) - .001, .835 + dz), (w, .012, h), "hips", seam, (0, 0, sg * -22))
        ms.box((0, -.105, .895), (.005, .010, .085), "hips", seam)
        big_head(ms, Z_SCALE, Z_PIVOT)
        build_face(arm, [b[0] for b in bones], True)
    else:
        ms.box((0, -.080, 1.474), (.030, .010, .008), "head", lips)
        for s_ in (1, -1):
            ms.ball((s_ * .034, -.077, 1.545), (.021, .008, .014), "head", white)
            ms.ball((s_ * .034, -.083, 1.545), (.012, .006, .012), "head", eye)
            ms.ball((s_ * .034, -.087, 1.545), (.006, .004, .006), "head", black)
            ms.box((s_ * .034, -.081, 1.570), (.034, .008, .006), "head", hair, (0, 0, s_ * -8))
        # vlasy: čepice s pěšinkou, záda, prameny dopředu přes ramena
        ms.loft([(1.50, .086, .020, .098), (1.55, .090, .050, .102), (1.585, .088, .092, .101),
                 (1.620, .064, .072, .082), (1.645, .024, .030, .036)], "head", hair, n=10)
        ms.loft([(1.58, .092, .040, .060, 0, .045), (1.40, .125, .035, .050, 0, .095), (1.20, .130, .035, .040, 0, .100),
                 (1.08, .112, .030, .035, 0, .100)], "head", hair)
        for s_ in (1, -1):
            ms.loft([(1.58, .042, .036, .036, s_ * .082, -.020), (1.35, .048, .040, .040, s_ * .105, -.030),
                     (1.10, .050, .040, .040, s_ * .120, -.040)], "head", hair)
        # mašle s puntíky (stejná jako u kočky)
        for s_ in (1, -1):
            ms.ball((s_ * .052, -.020, 1.668), (.050, .014, .030), "head", white, rot=(0, s_ * -16, 0))
            for dx, dz in ((.030, .008), (.062, -.010), (.050, .020), (.075, .006)):
                ms.ball((s_ * dx, -.032, 1.668 + dz), (.009, .004, .009), "head", pink)
        ms.box((0, -.020, 1.666), (.024, .022, .028), "head", white)
    # ruce: rukáv, kůže, náramek, dlaň
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f(sh - a * .02), f(sh + a * .11), .056, .050, "upper_arm" + sd, blouse, 6)
        ms.cyl(f(sh + a * .11), f(el), .047, .037, "upper_arm" + sd, skin, 6)
        ms.cyl(f(el), f(wr), .037, .026, "forearm" + sd, skin, 6)
        if ZVYRAZ:                                         # řetízkový náramek z článků
            e1, e2 = Vector((0, -1, 0)), a.cross(Vector((0, -1, 0)))
            for q in range(10):
                w_ = 2 * math.pi * q / 10
                c_ = wr - a * .022 + (e1 * math.cos(w_) + e2 * math.sin(w_)) * .034
                ms.ball(f(c_), (.0115, .0115, .0075) if q % 2 else (.0075, .0115, .0115), "forearm" + sd, silver)
        else:
            ms.cyl(f(wr - a * .035), f(wr - a * .008), .032, .032, "forearm" + sd, silver, 8)
        ms.hand(*ruka[sd], sd, skin, HS)
    # nohy: džíny, ohrnutá manžeta, růžové tenisky s bílou podrážkou
    for sd, sg in ((".L", 1), (".R", -1)):
        ms.loft([(.84, .092, .095, .108, sg * .085, 0), (.66, .082, .085, .092, sg * .092, 0), (.50, .066, .068, .070, sg * .100, 0)],
                "thigh" + sd, jeans)
        ms.loft([(.50, .066, .068, .070, sg * .100, 0), (.32, .058, .058, .060, sg * .103, 0), (.17, .050, .050, .052, sg * .105, 0)],
                "shin" + sd, jeans)
        ms.loft([(.175, .056, .056, .058, sg * .105, 0), (.125, .057, .057, .059, sg * .105, 0)], "shin" + sd, jeans2)
        ms.loft([(.00, .050, .125, .115, sg * .105, -.030), (.025, .052, .125, .115, sg * .105, -.030)], "foot" + sd, white)
        ms.loft([(.025, .050, .122, .112, sg * .105, -.030), (.07, .047, .092, .100, sg * .105, -.030),
                 (.105, .040, .030, .090, sg * .105, -.030)], "foot" + sd, mat("zena_ruzova_svetla", "#F0A6D2") if ZVYRAZ else pink)
        if ZVYRAZ:                                         # tmavší proužky a jazyk tenisky
            ms.box((sg * .105, -.092, .088), (.034, .062, .014), "foot" + sd, mat("zena_magenta", "#D91FBF"), (32, 0, 0))
            ms.box((sg * .105, -.005, .062), (.102, .016, .040), "foot" + sd, mat("zena_magenta", "#D91FBF"), (-28, 0, 0))
    return finish(ms, arm, "Zena"), arm


# =========================================================================== KOČKA
def build_cat():
    bones = [
        ("pelvis", (0, .10, .22), (0, .02, .23), None),
        ("spine", (0, .02, .23), (0, -.06, .25), "pelvis"),
        ("chest", (0, -.06, .25), (0, -.13, .26), "spine"),
        ("neck", (0, -.115, .28), (0, -.115, .33), "chest"),
        ("head", (0, -.115, .33), (0, -.115, .44), "neck"),
        ("tail1", (0, .155, .26), (0, .19, .31), "pelvis"),
        ("tail2", (0, .19, .31), (0, .205, .38), "tail1"),
        ("tail3", (0, .205, .38), (0, .20, .47), "tail2"),
        ("tail4", (0, .20, .47), (0, .19, .56), "tail3"),
    ]
    sym(bones, "f_upper", (.055, -.08, .20), (.055, -.08, .10), "chest")
    sym(bones, "f_lower", (.055, -.08, .10), (.055, -.08, .025), "f_upper{s}")
    sym(bones, "f_paw", (.055, -.08, .025), (.055, -.12, .0), "f_lower{s}")
    sym(bones, "b_upper", (.055, .10, .22), (.055, .145, .11), "pelvis")
    sym(bones, "b_lower", (.055, .145, .11), (.055, .13, .03), "b_upper{s}")
    sym(bones, "b_paw", (.055, .13, .03), (.055, .10, .0), "b_lower{s}")
    arm = build_armature("Kocka", bones)
    ms = Mesher([b[0] for b in bones])

    fur, dark = mat("kocka_srst", "#45302A"), mat("kocka_srst_tmava", "#3A2723")
    ear, black = mat("kocka_ucho", "#6E3B1B"), mat("kocka_cerna", "#050505")
    white, pink = mat("kocka_bila", "#FFFFFF"), mat("kocka_ruzova", "#F06DB5")

    # tělo (osa Y: záď -> hruď), průřez: a = půlšířka, f = nahoru, b = dolů, cy = výška středu
    ms.loft([(.160, .058, .064, .058, 0, .215), (.120, .076, .082, .076, 0, .215), (.060, .080, .085, .080, 0, .218)],
            "pelvis", dark, axis="y")
    ms.loft([(.060, .080, .085, .080, 0, .218), (-.020, .082, .085, .080, 0, .218), (-.090, .085, .086, .084, 0, .220)],
            "spine", fur, axis="y", cap=False)
    ms.loft([(-.090, .085, .086, .084, 0, .220), (-.140, .082, .078, .090, 0, .220), (-.165, .058, .050, .060, 0, .222)],
            "chest", fur, axis="y")
    ms.loft([(.26, .060, .062, .062, 0, -.115), (.34, .046, .048, .048, 0, -.118)], "neck", fur)
    # hlava (8 stěn): brada, tváře, čelo
    ms.loft([(.318, .040, .040, .045, 0, -.128), (.345, .068, .068, .060, 0, -.122), (.390, .080, .078, .070, 0, -.118),
             (.430, .072, .066, .062, 0, -.114), (.448, .046, .040, .040, 0, -.112)], "head", fur)
    ms.ball((0, -.172, .355), (.032, .030, .024), "head", dark)                 # tlamka
    ms.cyl((0, -.196, .362), (0, -.204, .362), .011, .009, "head", black, 3)     # nos
    for s_ in (1, -1):
        ms.cyl((s_ * .060, -.105, .430), (s_ * .082, -.096, .505), .042, .004, "head", ear, 3)
        ms.box((s_ * .036, -.186, .392), (.030, .004, .004), "head", black, (0, 0, s_ * -16))   # zavřené oči
        ms.box((s_ * .055, -.184, .388), (.016, .004, .004), "head", black, (0, 0, s_ * 40))
        for dz, rz in ((.012, 12), (0, 0), (-.012, -12)):                                       # vousky
            ms.box((s_ * .105, -.182, .358 + dz), (.100, .002, .0015), "head", white, (0, 0, s_ * rz))
    # mašle s puntíky na čele
    for s_ in (1, -1):
        ms.ball((s_ * .062, -.140, .440), (.054, .012, .034), "head", white)
        for dx, dz in ((.040, .010), (.075, -.008), (.055, .022), (.092, .008)):
            ms.ball((s_ * dx, -.150, .440 + dz), (.009, .004, .009), "head", pink)
    ms.box((0, -.142, .440), (.024, .024, .028), "head", white)
    # ocas
    pts = [Vector(b[1]) for b in bones if b[0].startswith("tail")] + [Vector(bones[8][2])]
    rs = (.028, .026, .024, .022, .019)
    for i in range(4):
        ms.cyl(pts[i], pts[i + 1], rs[i], rs[i + 1], "tail%d" % (i + 1), fur, 5)
    # nohy
    for sd, sg in ((".L", 1), (".R", -1)):
        ms.loft([(.22, .034, .040, .042, sg * .055, -.080), (.10, .028, .032, .034, sg * .055, -.080),
                 (.02, .027, .031, .031, sg * .055, -.085)], "f_upper" + sd, fur)
        ms.box((sg * .055, -.095, .012), (.050, .090, .024), "f_paw" + sd, dark)
        ms.loft([(.25, .042, .058, .060, sg * .055, .105), (.17, .036, .052, .050, sg * .055, .135),
                 (.11, .026, .034, .034, sg * .055, .148)], "b_upper" + sd, fur)
        ms.loft([(.11, .026, .034, .034, sg * .055, .148), (.06, .023, .028, .028, sg * .055, .140),
                 (.02, .023, .028, .028, sg * .055, .130)], "b_lower" + sd, fur)
        ms.box((sg * .055, .115, .012), (.050, .100, .024), "b_paw" + sd, dark)
        for dx in (-.018, 0, .018):
            ms.box((sg * .055 + dx, -.142, .006), (.007, .014, .012), "f_paw" + sd, black)
    return finish(ms, arm, "Kocka"), arm


# --------------------------------------------------------------------------- výrazová kočka (KOCKA_VYRAZ=1)
K_SCALE, K_PIVOT = 1.25, Vector((0, -.105, .322))
K_TLAPKY = {"tlapka_P.L": (.046, -.108, .004), "tlapka_P.R": (-.046, -.108, .004),
            "tlapka_Z.L": (.050, .092, .004), "tlapka_Z.R": (-.050, .092, .004)}
K_OCAS = [(.132, .268), (.156, .300), (.161, .345), (.155, .397), (.143, .440), (.135, .478), (.143, .515), (.168, .545)]


def hk(p):
    """Zvětšení hlavy kolem krku."""
    return K_PIVOT + (Vector(p) - K_PIVOT) * K_SCALE


def build_cat_vyraz():
    b = [
        ("koren", (0, 0, 0), (0, -.12, 0), None),
        ("pelvis", (0, .110, .235), (0, .050, .238), "koren"),
        ("spine", (0, .050, .238), (0, -.015, .238), "pelvis"),
        ("spine2", (0, -.015, .238), (0, -.070, .240), "spine"),
        ("chest", (0, -.070, .240), (0, -.135, .250), "spine2"),
        ("neck", (0, -.105, .265), (0, -.105, .293), "chest"),
        ("krk2", (0, -.105, .293), (0, -.105, .322), "neck"),
        ("head", (0, -.105, .322), (0, -.105, .450), "krk2"),
        ("ovl_krk", (0, -.105, .300), (0, -.105, .380), "chest"),
        ("ovl_ocas", (0, .150, .290), (0, .150, .350), "pelvis"),
    ]
    for i in range(7):
        b.append(("ocas%d" % (i + 1), (0, *K_OCAS[i]), (0, *K_OCAS[i + 1]), "ocas%d" % i if i else "pelvis"))
    for sd, f in ((".L", lambda *v: v), (".R", lambda x, y, z: (-x, y, z))):
        b += [
            ("ucho" + sd, hk(f(.054, -.110, .415)), hk(f(.084, -.116, .484)), "head"),
            ("masle" + sd, hk(f(.006, -.170, .452)), hk(f(.070, -.170, .452)), "head"),
            ("f_upper" + sd, f(.046, -.092, .215), f(.046, -.076, .125), "chest"),
            ("f_lower" + sd, f(.046, -.076, .125), f(.046, -.094, .034), "f_upper" + sd),
            ("b_upper" + sd, f(.050, .092, .225), f(.050, .040, .148), "pelvis"),
            ("b_lower" + sd, f(.050, .040, .148), f(.050, .124, .098), "b_upper" + sd),
            ("tlapka_P" + sd, f(.046, -.108, .004), f(.046, -.150, .004), "koren"),
            ("mch_P" + sd, f(.046, -.094, .034), f(.046, -.094, .054), "tlapka_P" + sd),
            ("tlapka_Z" + sd, f(.050, .092, .004), f(.050, .050, .004), "koren"),
            ("pata" + sd, f(.050, .100, .016), f(.050, .124, .098), "tlapka_Z" + sd),
            ("mch_Z" + sd, f(.050, .124, .098), f(.050, .124, .118), "pata" + sd),
        ]
    bones = []                                            # osa X každé kosti v rovině YZ = světová X (stejné ovládání všude)
    for n, h, t, p in b:
        v = Vector(t) - Vector(h)
        bones.append((n, h, t, p, Vector((0, -1, 0)) if n.startswith("masle") else Vector((1, 0, 0)).cross(v)))
    arm = build_armature("Kocka", bones)
    names = [q[0] for q in bones]
    ms = Mesher(names)
    fur, dark = mat("kocka_srst", "#5B443C"), mat("kocka_srst_tmava", "#2B1D19")
    ear, inner = mat("kocka_ucho", "#7A3F1B"), mat("kocka_ucho_vnitrek", "#B0683C")
    white = mat("kocka_bila", "#FFFFFF")
    F, D, U = (0, -1, 0), (0, 0, -1), (0, 0, 1)

    # trup podle předlohy: (y, horní z, dolní z, půlšířka, váhy)
    trup = [(.151, .262, .208, .040, {"pelvis": 1}), (.134, .286, .172, .066, {"pelvis": 1}), (.087, .300, .150, .082, {"pelvis": 1}),
            (.050, .302, .143, .084, {"pelvis": .5, "spine": .5}), (.015, .300, .138, .083, {"spine": 1}),
            (-.015, .297, .135, .083, {"spine": .5, "spine2": .5}), (-.045, .297, .134, .085, {"spine2": 1}),
            (-.075, .300, .135, .088, {"spine2": .5, "chest": .5}), (-.115, .300, .139, .087, {"chest": 1}),
            (-.147, .288, .154, .073, {"chest": 1}), (-.166, .262, .188, .046, {"chest": 1})]
    ms.tube([((0, y, (a + c) / 2), F, w, (a - c) / 2, (a - c) / 2, q) for y, a, c, w, q in trup], fur, 10)
    # krk
    ms.tube([((0, y, z), U, a, h, h, q) for z, y, a, h, q in (
        (.262, -.098, .072, .062, {"chest": 1}), (.286, -.106, .066, .053, {"chest": .5, "neck": .5}), (.304, -.108, .062, .048, {"neck": .4, "krk2": .6}),
        (.322, -.108, .060, .046, {"krk2": .5, "head": .5}), (.350, -.108, .056, .044, {"head": 1}))], fur, 8)
    # hlava: řezy zezadu k nosu, každý = pravá půlka obrysu (x, z) shora dolů
    rezy = [(-.064, ((.034, .418), (.056, .394), (.054, .346), (.030, .326))),
            (-.098, ((.044, .440), (.080, .406), (.072, .350), (.050, .316))),
            (-.150, ((.044, .436), (.079, .402), (.071, .348), (.052, .313))),
            (-.183, ((.038, .414), (.064, .390), (.060, .350), (.042, .315))),
            (-.201, ((.015, .368), (.028, .358), (.031, .341), (.021, .319))),
            (-.212, ((.009, .363), (.016, .356), (.015, .342), (.008, .331)))]
    pts = [hk((x_, y, z)) for y, q in rezy for x_, z in list(q) + [(-x, z) for x, z in q[::-1]]]
    N = 8
    ms.poly(pts, [tuple(range(N)), tuple(range(5 * N, 6 * N))] + [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k)
                                                                for i in range(5) for k in range(N)], "head", fur)
    # ocas
    r_ = (.0235, .0205, .0195, .019, .0185, .018, .017, .011)
    oc = []
    for i, (y, z) in enumerate(K_OCAS):
        p0, p1 = Vector((0, *K_OCAS[max(0, i - 1)])), Vector((0, *K_OCAS[min(7, i + 1)]))
        w = {"ocas1": 1} if i == 0 else {"ocas7": 1} if i == 7 else {"ocas%d" % i: .5, "ocas%d" % (i + 1): .5}
        oc.append(((0, y, z), p1 - p0, r_[i], r_[i], r_[i], w))
    ms.tube(oc, fur, 6)
    for sd, sg in ((".L", 1), (".R", -1)):
        # přední noha, zadní noha (y, z, půlšířka, půlhloubka, váhy) a tlapky s tmavou podrážkou
        for x, rings in ((.046, ((-.098, .235, .034, .046, {"chest": .5, "f_upper": .5}), (-.096, .175, .034, .037, {"f_upper": 1}),
                                 (-.092, .128, .029, .032, {"f_upper": .5, "f_lower": .5}), (-.092, .088, .025, .026, {"f_lower": 1}),
                                 (-.094, .034, .0225, .020, {"f_lower": .5, "tlapka_P": .5}), (-.096, .020, .022, .020, {"tlapka_P": 1}))),
                         (.050, ((.096, .262, .024, .040, {"pelvis": .8, "b_upper": .2}), (.092, .222, .037, .050, {"pelvis": .4, "b_upper": .6}), (.082, .178, .042, .058, {"b_upper": 1}),
                                 (.082, .142, .037, .047, {"b_upper": .5, "b_lower": .5}), (.111, .104, .029, .034, {"b_lower": .4, "pata": .6}),
                                 (.114, .084, .026, .027, {"pata": 1}), (.104, .030, .0225, .019, {"pata": .6, "tlapka_Z": .4}),
                                 (.102, .018, .022, .019, {"tlapka_Z": 1})))):
            ms.tube([((sg * x, y, z), D, a, h, h, {(k if k in ("chest", "pelvis") else k + sd): w for k, w in q.items()})
                     for y, z, a, h, q in rings], fur, 8)
        for x, y, nm in ((.046, -.100, "tlapka_P"), (.050, .098, "tlapka_Z")):
            for z0, z1, h0, h1, m in ((0, .006, .028, .028, dark), (.006, .029, .027, .015, fur)):
                ms.loft([(z0, .025, h0, .022, sg * x, y), (z1, .025 if m == dark else .021, h1, .022 if m == dark else .018, sg * x, y)], nm + sd, m, n=8)
            for dx in (-.0085, .0085):
                ms.box((sg * x + dx, y - .0205, .014), (.0022, .008, .014), nm + sd, dark, (-29, 0, 0))
        # ucho: tupý jehlan s vnitřkem
        q = [hk((sg * x, y, z)) for x, y, z in ((.026, -.134, .428), (.080, -.134, .396), (.080, -.088, .396), (.026, -.086, .428),
                                               (.077, -.122, .487), (.090, -.120, .482), (.088, -.110, .482), (.078, -.110, .487))]
        ms.poly(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)], "ucho" + sd, ear)
        # mašle: křídlo s vypouklým středem
        ob = ((.006, .010), (.032, .022), (.056, .038), (.067, .035), (.073, .012), (.072, -.018), (.066, -.034), (.056, -.036), (.032, -.021), (.006, -.010))
        rot = Matrix.Rotation(math.radians(-13), 3, "X")
        mp = lambda x, y, z: hk(Vector((sg * x, -.171, .452)) + rot @ Vector((0, y, z)))
        q = [mp(x, -.004 - .004 * (x < .01), z) for x, z in ob] + [mp(x, .004 + .004 * (x < .01), z) for x, z in ob] + [mp(.050, -.015, 0), mp(.050, .010, 0)]
        ms.poly(q, [(i, (i + 1) % 10, 20) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 21) for i in range(10)]
                + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)], "masle" + sd, white)
    ms.ball(hk((0, -.174, .452)), (.0205, .0165, .0170), "head", white, 2)
    ms.bm.normal_update()
    bvh = BVHTree.FromBMesh(ms.bm)
    body = finish(ms, arm, "Kocka")
    oblicej_kocky(arm, names, bvh, inner)
    ovladace_kocky(arm)
    return body, arm


def oblicej_kocky(arm, names, bvh, inner):
    """Oči s víčky, čumák, pusa, vousky a puntíky; tvarové klíče (0..1):
    Mrk (1 = zavřené oči jako na předloze), Privrene, PohledL, PohledP, Zornice, Usmev, Mnau, Udiv."""
    ms = Mesher(names)
    KL = ("Mrk", "Privrene", "PohledL", "PohledP", "Zornice", "Usmev", "Mnau", "Udiv")
    shapes = {k: {} for k in KL}
    black, white, eye = mat("kocka_cerna", "#0A0606"), mat("kocka_bila", "#FFFFFF"), mat("kocka_oko", "#F3B21C")
    lid, pink = mat("kocka_vicko", "#5F473F"), mat("kocka_ruzova", "#F06DB5")
    red, tongue = mat("kocka_pusa", "#5A1720"), mat("kocka_jazyk", "#E0707C")

    def na(x, z, off=.0015):
        """Bod na povrchu hlavy při pohledu zepředu (x, z v měřítku předlohy)."""
        q = hk((x, 0, z))
        hit = bvh.ray_cast(Vector((q.x, -1, q.z)), Vector((0, 1, 0)))
        loc, nor = (hit[0], hit[1]) if hit[0] else bvh.find_nearest(Vector((q.x, -.23, q.z)))[:2]
        return loc + (nor if nor.y < 0 else -nor) * off, nor

    def grid(fn, rows, cols, bone, m, keys):
        vs = [[ms.bm.verts.new(fn(None, i, j)) for j in range(cols)] for i in range(rows)]
        for i in range(rows - 1):
            for j in range(cols - 1):
                ms.bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
        ms._done({"verts": [v for row in vs for v in row]}, bone, m)
        for k in keys:
            for i in range(rows):
                for j in range(cols):
                    shapes[k][ms.tag(vs[i][j])] = Vector(fn(k, i, j))

    for s_, sd in ((1, ".L"), (-1, ".R")):
        c = hk((s_ * .040, -.1785, .385))
        rx, ry, rz = .0330, .0290, .0345

        def koule(x, z, rad, zvys, m, posun, sirka=None):     # terčík na povrchu oka
            def vr(dx, dz, sx, sz):
                def f(a, q):
                    px, pz = (x + dx) + sx * q * math.cos(a), (z + dz) + sz * q * math.sin(a)
                    y = -ry * math.sqrt(max(.02, 1 - (px / rx) ** 2 - (pz / rz) ** 2)) - zvys
                    return Vector((c.x + px, c.y + y, c.z + pz))
                return f
            sx, sz = rad
            var = {None: vr(0, 0, sx, sz)}
            if posun:
                var["PohledL"], var["PohledP"] = vr(posun, 0, sx, sz), vr(-posun, 0, sx, sz)
            for k, v in (sirka or {}).items():
                var[k] = vr(0, 0, *v)
            q = [[None] + [(2 * math.pi * i / 12, 1) for i in range(12)] + [(2 * math.pi * i / 12, .55) for i in range(12)]]
            body = {k: [f(0, 0)] + [f(a, g) for a, g in q[0][1:]] for k, f in var.items()}
            vs = ms.poly(body[None], [(1 + i, 1 + (i + 1) % 12, 13 + (i + 1) % 12, 13 + i) for i in range(12)]
                         + [(13 + i, 13 + (i + 1) % 12, 0) for i in range(12)], "head", m)
            for k, pts in body.items():
                if k:
                    for v, p in zip(vs, pts):
                        shapes[k][ms.tag(v)] = p
        ms.ball(c, (rx, ry, rz), "head", white, 2)
        koule(-s_ * .003, -.001, (.0268, .0282), .0013, eye, .0050)
        koule(-s_ * .003, -.001, (.0125, .0190), .0019, black, .0080, {"Zornice": (.0034, .0215), "Udiv": (.0190, .0215)})
        koule(-s_ * .003 + .0075, .0095, (.0058, .0058), .0026, white, .0085)

        def vic(e0, a, i, n, dolni=False):
            """Bod víčka: a = od koutku ke koutku, e0 = sklopení kolem spojnice koutků; vnější koutek je výš."""
            e = math.radians(e0)
            e = e - (math.radians(100) + e) * i / n if dolni else e + (math.radians(100) - e) * i / n
            x, z, t = rx * 1.06 * math.sin(a), rz * 1.06 * math.cos(a) * math.sin(e), math.radians(7 * s_)
            return Vector((c.x + x * math.cos(t) - z * math.sin(t), c.y - ry * 1.14 * math.cos(a) * math.cos(e) - .0006,
                           c.z + x * math.sin(t) + z * math.cos(t)))
        az = lambda j: math.radians(-90 + 180 * j / 10)
        U0 = {None: 48, "Mrk": -33, "Privrene": 14, "Udiv": 64}
        grid(lambda k, i, j: vic(U0[k], az(j), i, 5), 6, 11, "head", lid, ("Mrk", "Privrene", "Udiv"))
        grid(lambda k, i, j: vic(-34 if k else -47, az(j), i, 3, True), 4, 11, "head", lid, ("Mrk",))

        def linka(k, i, j):                                   # tmavý okraj víčka, po zavření obloučky z předlohy
            ven = max(0, s_ * (j - 5) / 5)
            p = vic(U0[k] + (9 + 7 * ven) * i, az(j), 0, 5)
            return c + (p - c) * (1.05 + .02 * i) + Vector((s_ * .006 * ven * i, 0, .003 * ven * i))
        grid(linka, 2, 11, "head", black, ("Mrk", "Privrene", "Udiv"))

        # pusa: oblouček od středu ke koutku + otevřená tlamička
        PU = {None: (.0165, -.0034, -.0015), "Usmev": (.0270, -.0070, .0095), "Mnau": (.0165, .0008, -.0040), "Udiv": (.0110, -.0010, -.0040)}

        def oblouk(k, t):
            w, d, kon = PU[k]
            return s_ * w * t, .3365 + d * math.sin(math.pi * t) + kon * t * t

        def cara(k, i, j):
            x, z = oblouk(k, j / 8)
            return na(x, z - .0024 * (i - .5) * (1 - .4 * j / 8), .0022)[0]
        grid(cara, 2, 9, "head", black, ("Usmev", "Mnau", "Udiv"))

        def tlama(k, i, j, h={"Mnau": .0205, "Udiv": .0075}, jaz=False):
            x, z = oblouk(k, j / 8)
            dol = h.get(k, 0) * math.sqrt(max(0, 1 - (j / 8) ** 2))
            return na(x * (.72 if jaz else 1), z - dol * ((.52 + .44 * i) if jaz else i), .0014 if jaz else .0008)[0]
        grid(tlama, 2, 9, "head", red, ("Usmev", "Mnau", "Udiv"))
        grid(lambda k, i, j: tlama(k, i, j, jaz=True), 2, 9, "head", tongue, ("Usmev", "Mnau", "Udiv"))

        # vousky (kořen, střed, konec) v měřítku předlohy
        for z0, (mx, mz), (ex, ez) in ((.3545, (.054, .3715), (.080, .3725)), (.3520, (.068, .3660), (.110, .3520)),
                                       (.3465, (.062, .3500), (.098, .3300)), (.3440, (.048, .3420), (.070, .3200))):
            a, b_ = na(s_ * .0265, z0, .0005)[0], hk((s_ * ex, -.186, ez))
            m_ = hk((s_ * mx, -.206, mz))
            pts = [a * (1 - t) ** 2 + (m_ * 2 - (a + b_) / 2) * 2 * t * (1 - t) + b_ * t * t for t in (0, .25, .5, .75, 1)]
            for i in range(4):
                ms.cyl(pts[i], pts[i + 1], .0013 - .00025 * i, .00105 - .00025 * i, "head", white, 4)
            ms.ball(a, (.002, .002, .002), "head", white)
        # vnitřek ucha
        q = [hk((s_ * x, y, z)) for x, y, z in ((.026, -.134, .428), (.080, -.134, .396), (.090, -.120, .482), (.077, -.122, .487))]
        t = sum(q, Vector()) / 4 + Vector((s_ * .001, 0, -.002))
        nr = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
        nr = nr if nr.y < 0 else -nr
        ms.poly([t + (p - t) * .66 + nr * .0012 for p in q], [(0, 1, 2, 3)], "ucho" + sd, inner)
        # puntíky na mašli
        for x, z in ((.021, .0095), (.024, -.0085), (.038, .017), (.040, -.003), (.042, -.021), (.055, .027), (.056, .008), (.057, -.014), (.057, -.0285), (.0665, .021), (.067, -.0035), (.0665, -.024)):
            p, n_ = na(s_ * x, .452 + z, .0008)
            n_ = n_ if n_.y < 0 else -n_
            e1 = n_.cross(Vector((0, 0, 1))).normalized()
            e2 = n_.cross(e1)
            r_ = .0056 if abs(z) < .025 and x < .06 else .0046
            ms.poly([p] + [p + (e1 * math.cos(a) + e2 * math.sin(a)) * r_ for a in (2 * math.pi * i / 10 for i in range(10))],
                    [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], "masle" + sd, pink)
    # čumák a svislá linka
    q = [na(x, z, .0035)[0] for x, z in ((-.0115, .3600), (.0115, .3600), (.0095, .3540), (0, .3465), (-.0095, .3540))]
    zad = [p + Vector((0, .012, 0)) for p in q]
    ms.poly(q + zad, [(0, 1, 2, 3, 4)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], "head", black)
    ms.poly([na(x, z, .0022)[0] for x, z in ((-.0011, .3480), (.0011, .3480), (.0011, .3355), (-.0011, .3355))], [(0, 1, 2, 3)], "head", black)

    idx = ms.index_of()
    data = {k: {idx[u]: p for u, p in d.items()} for k, d in shapes.items()}
    obj = finish(ms, arm, "Kocka_Oblicej")
    obj.shape_key_add(name="Basis")
    for k in KL:
        kb = obj.shape_key_add(name=k, from_mix=False)
        kb.value = 0
        for i, p in data[k].items():
            kb.data[i].co = p
    return obj


def ovladace_kocky(arm):
    """ovl_krk (otočení ±90°, nahoru/dolů), ovl_ocas (stočí nebo vychýlí celý ocas), tlapka_P/Z.L/.R (tlapky na IK:
    když se pohne tělem – kost pelvis – zůstanou stát na zemi)."""
    ring, link, setup = nastroje_ovladacu(arm)
    pb = arm.pose.bones
    setup("ovl_krk", ((-40, 40), (-90, 90), (-25, 25)), ring("Ovladac_kocka_krk", .15, "XZ"), "THEME04")
    setup("ovl_ocas", ((-80, 80), (0, 0), (-80, 80)), ring("Ovladac_kocka_ocas", .055, "XZ"), "THEME09")
    for b, otoc, naklon in (("neck", .3, 0), ("krk2", .3, .35), ("head", .4, .65)):
        if naklon:
            link("ovl_krk", b, naklon, "XZ", "Ovladac_naklon")
        link("ovl_krk", b, otoc, "Y", "Ovladac_otoceni")
    for i in range(1, 8):
        link("ovl_ocas", "ocas%d" % i, .15 + .03 * i, "XZ")
    for sd in (".L", ".R"):
        for z, kost in (("P", "f_lower"), ("Z", "b_lower")):
            c = pb[kost + sd].constraints.new("IK")
            c.name, c.target, c.subtarget, c.chain_count, c.use_stretch, c.iterations = "Tlapka", arm, "mch_%s%s" % (z, sd), 2, False, 200
            pb[kost + sd].lock_ik_y = pb[kost + sd].lock_ik_z = True
            t = pb["tlapka_%s%s" % (z, sd)]
            t.custom_shape, t.use_custom_shape_bone_size = ring("Ovladac_kocka_tlapka", .042, "XY"), False
            t.color.palette = t.bone.color.palette = "THEME01"
            pb["mch_%s%s" % (z, sd)].bone.hide = True
            pb["mch_%s%s" % (z, sd)].bone.use_deform = False


# =========================================================================== ANIMACE
def E(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()


def Q(*ops):
    q = Quaternion()
    for ax, d in ops:
        q = q @ Quaternion({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[ax], math.radians(d))
    return q


class Animator:
    """Pózy zadávám jako rotace ve světových osách; převod do lokálního prostoru kosti je tady."""

    def __init__(self, arm, root, krome=()):
        self.arm, self.root, self.prev = arm, root, {}
        self.actions = []
        volne = ("ovl_", "ukazovak", "prostrednik", "prstenik", "malik", "palec", *krome)     # zůstávají pro ruční ovládání
        self.kosti = [pb for pb in arm.pose.bones if not pb.name.startswith(volne)]
        for pb in self.kosti:
            pb.rotation_mode = "QUATERNION"

    def begin(self, name):
        ad = self.arm.animation_data or self.arm.animation_data_create()
        ad.action = None
        for pb in self.kosti:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        self.prev = {}
        self.name = name
        self.act = bpy.data.actions.new("%s_%s" % (self.arm.name.split("_")[0], name))
        self.act.use_fake_user = True
        ad.action = self.act

    def key(self, frame, rots, root_loc=(0, 0, 0), locs=None):
        locs = {self.root: root_loc, **(locs or {})}              # posuny kostí ve světových osách
        for pb in self.kosti:
            R = pb.bone.matrix_local.to_3x3()
            q = (R.inverted() @ rots.get(pb.name, Quaternion()).to_matrix() @ R).to_quaternion()
            if pb.name in self.prev:
                q.make_compatible(self.prev[pb.name])
            self.prev[pb.name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if pb.name in locs:
                pb.location = R.inverted() @ Vector(locs[pb.name])
                pb.keyframe_insert("location", frame=frame)

    def end(self, length, cyclic=True):
        self.arm.animation_data.action = None
        self.actions.append((self.act, length))

    def to_nla(self, active="Idle"):
        ad = self.arm.animation_data
        for act, length in self.actions:
            nm = act.name.split("_", 1)[1]
            tr = ad.nla_tracks.new()
            tr.name = nm
            st = tr.strips.new(nm, 1, act)
            st.repeat = 1
            tr.mute = nm != active


def lerp_loop(frames, n):
    """Pomocné: vzorky smyčky 0..1 (poslední = první)."""
    return [(1 + i * frames // n, i / n) for i in range(n + 1)]


def S(t, ph=0.0):
    return math.sin(2 * math.pi * t + ph)


def animate_biped(arm, lower):
    """lower = o kolik stupňů se paže sklopí z klidové pózy (muž T-pose 80°, žena A-pose 52°)."""
    an = Animator(arm, "hips")

    def arms(t=0, sw=0, bend=0, extra=None):
        d = {}
        for sd, sg in ((".L", 1), (".R", -1)):
            swing = sw * (1 if sd == ".L" else -1)
            d["upper_arm" + sd] = Q(("x", swing), ("y", sg * lower))
            d["forearm" + sd] = Q(("z", -sg * bend))
        if extra:
            d.update(extra)
        return d

    # ---- Idle (2 s, dýchání)
    an.begin("Idle")
    for f, t in lerp_loop(48, 8):
        r = arms(bend=8 + 2 * S(t))
        r["chest"] = E(x=-1.5 * S(t))
        r["spine"] = E(x=1.0 * S(t, .5))
        r["head"] = E(x=1.5 * S(t, 1.0), z=3 * S(t))
        r["hand.L"], r["hand.R"] = E(z=-4 * S(t)), E(z=4 * S(t))
        an.key(f, r, (0, 0, .004 * S(t)))
    an.end(49)

    # ---- Walk (1 s smyčka = 2 kroky)
    an.begin("Walk")
    for f, t in lerp_loop(24, 8):
        r = arms(sw=22 * S(t), bend=12 + 8 * max(0, S(t, math.pi / 2)))
        r["thigh.L"], r["thigh.R"] = E(x=-28 * S(t)), E(x=28 * S(t))
        r["shin.L"] = E(x=34 * max(0, S(t, -math.pi / 2 + .6)))
        r["shin.R"] = E(x=34 * max(0, -S(t, -math.pi / 2 + .6)))
        r["foot.L"], r["foot.R"] = E(x=-8 * S(t)), E(x=8 * S(t))
        r["upper_arm.L"] = Q(("x", -26 * S(t)), ("y", lower))
        r["upper_arm.R"] = Q(("x", 26 * S(t)), ("y", -lower))
        r["spine"], r["chest"] = E(z=-5 * S(t)), E(z=-4 * S(t))
        r["head"] = E(z=4 * S(t))
        an.key(f, r, (0, 0, .03 * math.cos(4 * math.pi * t) - .03))
    an.end(25)

    # ---- Wave (pravá paže zdvižená, mává předloktím)
    an.begin("Wave")
    keys = [(1, 0.0), (9, 1.0), (13, .0), (17, 1.0), (21, 0.0), (25, 1.0), (29, 0.0), (37, 1.0), (49, 0.0)]
    for f, w in keys:
        up = 0.0 if f in (1, 49) else min(1.0, f / 9) if f <= 9 else (49 - f) / 12 if f >= 37 else 1.0
        sw = math.sin(math.pi * (f - 9) / 4) if 9 <= f <= 37 else 0.0
        r = arms(bend=8)
        r["upper_arm.R"] = Q(("y", -lower + up * (lower + 25)), ("x", 0))
        r["forearm.R"] = Q(("y", up * (65 + 22 * sw)))
        r["hand.R"] = E(x=up * (-80 + 10 * sw))   # dlaň ke kameře
        r["head"] = E(z=-up * 8, x=-2 * up)
        r["chest"] = E(x=-1, z=up * 3)
        an.key(f, r)
    an.end(49)
    an.to_nla("Idle")
    return an


def animate_cat(arm):
    an = Animator(arm, "pelvis")
    legs = {"f_upper.L": 0, "f_upper.R": 1, "b_upper.L": 1, "b_upper.R": 0}

    def tail(t, amp=14, rise=0.0):
        d = {}
        for i in range(1, 5):
            d["tail%d" % i] = Q(("y", amp * S(t, -.7 * i)), ("x", rise))
        return d

    # ---- Idle (2,5 s)
    an.begin("Idle")
    for f, t in lerp_loop(60, 10):
        r = tail(t, 16, -4 * S(t, 1))
        r["chest"] = E(x=-1.2 * S(t, .4))
        r["head"] = E(x=2 * S(t, 1.2), z=5 * S(t))
        r["neck"] = E(x=-1.5 * S(t, 1.2))
        an.key(f, r, (0, 0, .002 * S(t, .4)))
    an.end(61)

    # ---- Walk (diagonální chůze, 1 s)
    an.begin("Walk")
    for f, t in lerp_loop(24, 8):
        r = tail(t, 10)
        for lg, ph in legs.items():
            side = lg[-2:]
            pre = lg[0]
            p = S(t, math.pi * ph)
            r[lg] = E(x=-24 * p)
            r[pre + "_lower" + side] = E(x=30 * max(0, S(t, math.pi * ph + math.pi / 2)))
            r[pre + "_paw" + side] = E(x=-10 * max(0, S(t, math.pi * ph + math.pi / 2)))
        r["spine"], r["chest"] = E(z=4 * S(t)), E(z=-4 * S(t))
        r["head"] = E(z=-3 * S(t), x=2 * S(t, 1.5))
        an.key(f, r, (0, 0, .012 * math.cos(4 * math.pi * t) - .012))
    an.end(25)

    # ---- Jump: skrčení -> odraz zadníma nohama -> parabola -> dopad předními tlapkami -> usazení
    an.begin("Jump")
    take, land, h, dist = 11, 27, .50, .80
    air = land - take
    crouch = {1: 0.0, 6: 1.0, 9: 1.0, take: 0.0}
    frames = [1, 6, 9, take] + list(range(take + 2, land, 2)) + [land, land + 3, land + 7, land + 14, land + 22]
    for f in frames:
        r, loc = {}, [0, 0, 0]
        if f <= take:
            c = crouch.get(f, 0.0)
            loc = [0, 0, -.07 * c]
            r["b_upper.L"] = r["b_upper.R"] = E(x=-32 * c)
            r["b_lower.L"] = r["b_lower.R"] = E(x=55 * c)
            r["f_upper.L"] = r["f_upper.R"] = E(x=-14 * c)
            r["spine"], r["chest"] = E(x=10 * c), E(x=10 * c)
            r.update(tail(0, 0, 14 * c))
            r["head"] = E(x=-12 * c)
            if f == take:  # odraz: tělo natažené
                r["b_upper.L"] = r["b_upper.R"] = E(x=25)
                r["b_lower.L"] = r["b_lower.R"] = E(x=-10)
                r["spine"], r["chest"] = E(x=-12), E(x=-8)
                r["f_upper.L"] = r["f_upper.R"] = E(x=-40)
        elif f < land:
            u = (f - take) / air
            loc = [0, -dist * u, h * 4 * u * (1 - u)]
            pitch = 28 * (1 - 2 * u)           # nos nahoru při startu, dolů při dopadu
            r["pelvis"] = E(x=pitch)
            r["f_upper.L"] = r["f_upper.R"] = E(x=-55 + 85 * u)
            r["f_lower.L"] = r["f_lower.R"] = E(x=40 - 40 * u)
            r["b_upper.L"] = r["b_upper.R"] = E(x=30 - 70 * u)
            r["b_lower.L"] = r["b_lower.R"] = E(x=-10 + 50 * u)
            r["head"] = E(x=-pitch * .7)
            r.update(tail(u, 0, -30 * (1 - u)))
            for i in range(1, 5):
                r["tail%d" % i] = E(x=-18 * (1 - u) + 14 * u, y=10 * S(u * 1.5, -.7 * i))
        else:  # dopad a usazení (setrvačnost ocasu, pružení)
            k = f - land
            dmp = math.exp(-k / 5.0)
            osc = math.cos(k * .9)
            loc = [0, -dist, -.06 * dmp * (1 - osc * .3)]
            r["f_upper.L"] = r["f_upper.R"] = E(x=25 * dmp)
            r["f_lower.L"] = r["f_lower.R"] = E(x=-25 * dmp)
            r["b_upper.L"] = r["b_upper.R"] = E(x=-28 * dmp)
            r["b_lower.L"] = r["b_lower.R"] = E(x=45 * dmp)
            r["spine"], r["chest"] = E(x=8 * dmp), E(x=6 * dmp)
            r["head"] = E(x=-6 * dmp * osc)
            for i in range(1, 5):
                r["tail%d" % i] = E(x=-14 * dmp * osc - 4, y=10 * dmp * math.sin(k * .7 - i * .5))
        an.key(f, r, tuple(loc))
    an.end(land + 23)
    an.to_nla("Idle")
    return an


def animate_cat_vyraz(arm):
    """Idle, Walk (čtyřdobý krok), Jump (parabola podle gravitace), Sed. Tlapky vede IK, takže neprokluzují."""
    an = Animator(arm, "pelvis", ("f_", "b_", "mch_"))
    STOJI = {k: (0, 0, 0) for k in K_TLAPKY}                 # i stojící tlapky se klíčují, jinak zdědí polohu z jiné akce
    P0 = arm.data.bones["pelvis"].head_local.copy()
    T0 = {k: Vector(v) for k, v in K_TLAPKY.items()}

    def ocas(x=0, z=0, faze=0, vlna=0, t=0, konec=0):
        """x = sklon dozadu (+ dopředu), z = výchylka do strany, vlna = vlnění postupující ke špičce."""
        return {"ocas%d" % i: E(x=x / 7 + konec * max(0, i - 4) / 3, y=z / 7 + vlna * (.35 + .12 * i) * S(t, faze - .55 * i)) for i in range(1, 8)}

    # ---- Idle (3 s): dýchání, vlnění ocasu, rozhlédnutí, cuknutí ucha
    an.begin("Idle")
    for i in range(37):
        t = i / 36
        d = S(2 * t)
        r = ocas(vlna=9, t=t)
        r["chest"], r["neck"] = E(x=-.9 * d), E(x=.9 * d)
        r["head"] = Q(("z", 7 * S(t)), ("y", 2.5 * S(t, .8)), ("x", 1.5 * S(t, 1.7)))
        r["ucho.L"] = E(z=-16 * math.exp(-((t - .30) / .018) ** 2) - 9 * math.exp(-((t - .37) / .018) ** 2))
        r["ucho.R"] = E(z=16 * math.exp(-((t - .72) / .018) ** 2))
        r["masle.L"], r["masle.R"] = E(y=1.5 * S(t, .3)), E(y=-1.5 * S(t, .3))
        an.key(1 + 2 * i, r, (0, 0, .0016 * d), STOJI)
    an.end(73)

    # ---- Walk (1 s): pravidelný čtyřdobý krok, noha stojí 64 % cyklu a jede dozadu stálou rychlostí
    an.begin("Walk")
    krok, stoj = .120, .64
    for i in range(25):
        t = i / 24
        locs, r = {}, ocas(x=-6, vlna=9, t=t)
        for nm, ph in (("tlapka_Z.L", 0), ("tlapka_P.L", .25), ("tlapka_Z.R", .5), ("tlapka_P.R", .75)):
            u, zad = (t - ph) % 1, "_Z" in nm
            if u < stoj:
                y, z, rx = krok * (u / stoj - .5), 0, 0
                if zad:
                    r["pata" + nm[-2:]] = E(x=16 * max(0, u / stoj - .55) / .45)      # pata se před odrazem zvedá
            else:
                q = (u - stoj) / (1 - stoj)
                e = q * q * (3 - 2 * q)
                y, z, rx = krok * (.5 - e), .034 * math.sin(math.pi * q) ** 1.2, 34 * math.sin(math.pi * q) * (1 - q)
                if zad:
                    r["pata" + nm[-2:]] = E(x=16 * (1 - q) ** 2)
            r[nm], locs[nm] = E(x=rx), (0, y, z)
        r["pelvis"], r["spine"], r["chest"] = Q(("z", 2.5 * S(t)), ("y", 2.2 * S(t, .5))), E(z=-2.5 * S(t)), Q(("z", -2.5 * S(t, -.6)), ("y", 2 * S(t, 2)))
        r["neck"] = E(x=2 * S(2 * t, .6))
        r["head"] = Q(("z", 2.5 * S(t, -.6)), ("x", -2 * S(2 * t, .6)))
        r["masle.L"], r["masle.R"] = E(y=5 * S(2 * t, -.8)), E(y=-5 * S(2 * t, -.8))
        r["ucho.L"], r["ucho.R"] = E(x=3 * S(2 * t, -.6)), E(x=3 * S(2 * t, -.6))
        an.key(1 + i, r, (0, 0, -.007 + .004 * S(2 * t, .4)), locs)
    an.end(25)

    # ---- Jump: přikrčení, odraz zadníma nohama, parabola (g = 9,81), dopad nejdřív předníma, usazení
    an.begin("Jump")
    odraz, let, KON = 17, 12, -.86                          # KON = o kolik dopředu kočka doskočí
    g = 9.81 / 24 ** 2                                       # tíhové zrychlení v m/snímek²
    dopad, konec = odraz + let, 54

    def mix(ks, f):
        for (a, va), (b_, vb) in zip(ks, ks[1:]):
            if f <= b_:
                u = min(1, max(0, (f - a) / (b_ - a)))
                u = u * u * (3 - 2 * u)
                return va + (vb - va) * u
        return ks[-1][1]
    def telo(f):
        """Posun těžiště a náklon trupu: přikrčení, zrychlující odraz, parabola, stlačení po dopadu."""
        sklon = mix([(1, 0), (9, 5), (13, 6), (17, -26), (23, -2), (28, 17), (29, 16), (32, 4), (38, 0)], f)
        if f <= 13:
            return mix([(1, 0), (9, .035), (13, .035)], f), mix([(1, 0), (9, -.080), (13, -.086)], f), sklon
        if f <= odraz:
            q = ((f - 13) / 4) ** 2
            return .035 - .105 * q, -.086 + .121 * q, sklon
        y1 = KON + .075
        if f <= dopad:
            t = f - odraz
            return -.070 + (y1 + .070) * t / let, .035 + g / 2 * t * (let - t) - .030 * t / let, sklon
        k = f - dopad
        return KON + .075 * math.exp(-k / 1.5), .005 * math.exp(-k) - .090 * k * math.exp(-k / 2.2) * min(1, (konec - f) / 8), sklon

    def vuci_telu(p0, posun, f):
        """Poloha tlapky v souřadnicích trupu."""
        y, z, sk = telo(f)
        return Matrix.Rotation(math.radians(-sk), 3, "X") @ (p0 + Vector(posun) - P0 - Vector((0, y, z)))
    for f in range(1, konec + 1):
        u = min(1, max(0, (f - odraz) / let))
        dy, dz, sklon = telo(f)
        B, r, locs = Matrix.Rotation(math.radians(sklon), 3, "X"), {"pelvis": E(x=sklon)}, {}
        hrb = mix([(1, 0), (10, 7), (17, -6), (23, 6), (29, -4), (34, 7), (44, 0)], f)
        r["spine"], r["spine2"], r["chest"] = E(x=-hrb), E(x=hrb * .5), E(x=hrb)
        r["neck"], r["head"] = E(x=-sklon * .35 - hrb * .3), E(x=-sklon * .5 + mix([(1, 0), (12, -8), (17, 0), (29, 4), (33, 9), (44, 0)], f))
        for nm, p0 in T0.items():
            zad, sd = "_Z" in nm, nm[-2:]
            f0, f1 = (odraz, dopad + 3) if zad else (odraz - 3, dopad)           # kdy noha opustí zem a kdy dopadne
            if f <= f0 or f >= f1:
                locs[nm], rx = Vector((0, 0 if f <= f0 else KON, 0)), 0
            else:                                                                 # ve vzduchu se drží trupu, uprostřed se skrčí
                w = (f - f0) / (f1 - f0)
                e, o = w * w * (3 - 2 * w), math.sin(math.pi * w)
                of = vuci_telu(p0, (0, 0, 0), f0).lerp(vuci_telu(p0, (0, KON, 0), f1), e)
                of += Vector((0, -.020 * o, .050 * o)) if zad else Vector((0, -.010 * o, .055 * o))
                locs[nm] = P0 + Vector((0, dy, dz)) + B @ of - p0
                locs[nm].z = max(0, locs[nm].z)
                rx = 60 * (1 - w) ** 2 * min(1, w * 6) + 10 * o if zad else 50 * math.sin(math.pi * min(1, w * 1.1)) * (w < .91)
            r[nm] = E(x=rx)
            if zad:
                r["pata" + sd] = E(x=mix([(1, 0), (9, -20), (13, -20), (17, 24), (22, 0), (dopad + 3, 0), (dopad + 6, -16), (44, 0)], f))
        r.update(ocas(x=mix([(1, 0), (11, -30), (17, -75), (22, -90), (29, -20), (33, 30), (39, -22), (45, 8), (54, 0)], f),
                      vlna=5 * u * (1 - u) * 4, t=u, konec=mix([(1, 0), (13, -10), (19, 18), (25, -8), (31, 22), (37, -14), (44, 5), (54, 0)], f)))
        us = mix([(1, 0), (13, 6), (20, -26), (28, -14), (32, 12), (37, -6), (44, 0)], f)
        r["ucho.L"], r["ucho.R"] = E(x=us), E(x=us)
        mv = mix([(1, 0), (17, 10), (23, -14), (29, -8), (32, 20), (37, -11), (42, 6), (50, 0)], f)
        r["masle.L"], r["masle.R"] = E(y=mv), E(y=-mv)
        an.key(f, r, (0, dy, dz), locs)
    an.end(konec + 1)

    def ocas_na_zemi(posun, sklon):
        """Natočení ocasu tak, aby v sedu ležel na zemi a ovinul se kolem levého boku k předním tlapkám."""
        kosti = [arm.data.bones["ocas%d" % i] for i in range(1, 8)]
        G = Matrix.Rotation(math.radians(sklon), 3, "X").to_quaternion()
        p, out = P0 + Vector(posun) + G @ (kosti[0].head_local - P0), {}
        for bn, az in zip(kosti, (12, 38, 68, 98, 128, 152, 170)):
            d0 = bn.tail_local - bn.head_local
            el = max(math.radians(-58), math.asin(max(-1, min(1, (.0250 - p.z) / d0.length))))
            az = math.radians(az)
            d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
            G2 = (G @ d0).rotation_difference(d) @ G
            out[bn.name], p, G = G.inverted() @ G2, p + d * d0.length, G2
        return out

    # ---- Sed: posadí se, ocas ovine k tlapkám, pak zůstane sedět
    an.begin("Sed")
    ovin = ocas_na_zemi((0, .010, -.146), -47)
    for i in range(25):
        f = 1 + 2 * i
        v = mix([(1, 0), (27, 1)], f)
        dob = math.exp(-max(0, f - 27) / 5) * math.sin(max(0, f - 27) * .5)
        sk = -47 * v
        r = {"pelvis": E(x=sk), "spine": E(x=6 * v), "spine2": E(x=6 * v), "chest": E(x=9 * v), "neck": E(x=12 * v), "head": E(x=14 * v + 3 * dob)}
        locs = {}
        for sd, sg in ((".L", 1), (".R", -1)):
            kr = mix([(1, 0), (13, 0), (21, 1)] if sg > 0 else [(1, 0), (7, 0), (15, 1)], f)
            zv = .022 * math.sin(math.pi * kr)
            locs["tlapka_P" + sd] = (-sg * .010 * kr, .052 * kr, zv)
            locs["tlapka_Z" + sd] = (sg * .012 * v, -.062 * v, 0)
            r["pata" + sd] = E(x=-60 * v)
        vo = mix([(1, 0), (35, 1)], f)
        r.update({kn: Quaternion().slerp(q, vo) @ E(y=9 * vo * (1 - vo) * j) for j, (kn, q) in enumerate(ovin.items())})
        r["masle.L"], r["masle.R"] = E(y=8 * dob), E(y=-8 * dob)
        an.key(f, r, (0, .010 * v, -.146 * v - .003 * dob), locs)
    an.end(49)
    an.to_nla("Idle")
    return an


# =========================================================================== SCÉNA
def add_light(name, kind, loc, energy, color=(1, 1, 1), size=3):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    d = (Vector((0, 0, .9)) - Vector(loc))
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def build_scene():
    world = bpy.data.worlds.new("Svet")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb("#A89F94")
    bg.inputs["Strength"].default_value = 0.8
    scene.world = world
    # podlaha
    me = bpy.data.meshes.new("Podlaha")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=8)
    bm.to_mesh(me)
    bm.free()
    fl = bpy.data.objects.new("Podlaha", me)
    bpy.context.collection.objects.link(fl)
    me.materials.append(mat("podlaha", "#A89F94"))
    # tříbodové osvětlení: Key, Fill, Rim
    add_light("Key", "AREA", (-2.5, -3.5, 3.2), 700, (1, .96, .9), 3)
    add_light("Fill", "AREA", (3.5, -3, 1.6), 250, (.9, .95, 1), 4)
    add_light("Rim", "AREA", (0, 3.5, 2.8), 500, (1, 1, 1), 2)
    cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
    bpy.context.collection.objects.link(cam)
    cam.location = (-0.05, -4.3, 0.95)
    cam.rotation_euler = (math.radians(90), 0, 0)
    cam.data.lens = 40
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.frame_start, scene.frame_end = 1, 49


man, man_arm = build_man()
woman, woman_arm = build_woman()
cat, cat_arm = build_cat_vyraz() if KVYRAZ else build_cat()
man_arm.location.x, woman_arm.location.x, cat_arm.location.x = -1.15, 0.0, 0.95
bpy.context.view_layer.objects.active = man_arm
man_an = {pb.name for pb in animate_biped(man_arm, 80).kosti}
animate_biped(woman_arm, 48)
(animate_cat_vyraz if KVYRAZ else animate_cat)(cat_arm)
if not os.environ.get("NO_STAGE"):  # NO_STAGE=1: bez podlahy/světel/kamery (video_system.py si je staví sám)
    build_scene()

if OUT:
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "lowpoly_postavy.blend"))
    try:
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "lowpoly_postavy.glb"),
                                  export_animation_mode="NLA_TRACKS")
    except Exception as e:  # export je jen bonus
        print("GLB export přeskočen:", e)

if PREVIEW:  # náhled na CPU (Cycles) – funguje i bez GPU
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.render.resolution_percentage = 60
    def only(track_by_arm):
        for a, nm in track_by_arm:
            for t in a.animation_data.nla_tracks:
                t.mute = t.name != nm
    for frame, tag, tracks in ((1, "idle", "Idle"), (21, "wave", "Wave"), (19, "jump", "Jump")):
        only([(man_arm, tracks if tracks == "Idle" or tag == "wave" else "Idle"),
              (woman_arm, tracks if tracks == "Idle" or tag == "wave" else "Idle"),
              (cat_arm, "Jump" if tag == "jump" else "Idle")])
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(OUT or "/tmp", "preview_%s.png" % tag)
        bpy.ops.render.render(write_still=True)
