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

OUT = os.environ.get("LOWPOLY_OUT", "")
PREVIEW = bool(os.environ.get("LOWPOLY_PREVIEW"))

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


# --------------------------------------------------------------------------- tvorba meshe
class Mesher:
    """Skládá low-poly primitiva do jednoho bmeshe; každý vrchol má váhu 1 na jedné kosti."""

    def __init__(self, bones):
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.bones = bones
        self.mats = []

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

    def cyl(self, p0, p1, r0, r1, bone, m, seg=6, squash=(1, 1)):
        """Komolý kužel z bodu p0 (poloměr r0) do p1 (poloměr r1); squash = zploštění (X, Y)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        M = Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((squash[0], squash[1], 1, 1))
        self._done(bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg,
                                         radius1=r0, radius2=r1, depth=d.length, matrix=M), bone, m)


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
    for n, h, t, p in bones:
        eb = data.edit_bones.new(n)
        eb.head, eb.tail = Vector(h), Vector(t)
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
        ("spine", (0, 0, 1.05), (0, 0, 1.25), "hips"),
        ("chest", (0, 0, 1.25), (0, 0, 1.45), "spine"),
        ("neck", (0, 0, 1.45), (0, 0, 1.56), "chest"),
        ("head", (0, 0, 1.56), (0, 0, 1.82), "neck"),
    ]
    sym(bones, "shoulder", (.03, 0, 1.44), (.20, 0, 1.44), "chest")
    sym(bones, "upper_arm", (.20, 0, 1.44), (.50, 0, 1.44), "shoulder{s}")
    sym(bones, "forearm", (.50, 0, 1.44), (.76, 0, 1.44), "upper_arm{s}")
    sym(bones, "hand", (.76, 0, 1.44), (.93, 0, 1.44), "forearm{s}")
    sym(bones, "thigh", (.085, 0, .93), (.085, 0, .50), "hips")
    sym(bones, "shin", (.085, 0, .50), (.085, 0, .09), "thigh{s}")
    sym(bones, "foot", (.085, 0, .09), (.085, -.16, .04), "shin{s}")
    arm = build_armature("Muz", bones)
    ms = Mesher([b[0] for b in bones])

    skin, hair, beard = mat("muz_kuze", "#E3A07F"), mat("muz_vlasy", "#6B4A32"), mat("muz_vousy", "#8A6446")
    shirt, pants = mat("muz_tricko", "#141414"), mat("muz_kalhoty", "#0E0E0E")
    white, black = mat("muz_bila", "#F0F0F0"), mat("muz_cerna", "#050505")
    tat = mat("muz_tetovani", "#3B2A24")

    # trup + pánev
    ms.cyl((0, 0, .80), (0, 0, 1.02), .165, .170, "hips", pants, 8, (1, .64))
    ms.cyl((0, 0, .86), (0, 0, 1.18), .160, .185, "spine", shirt, 8, (1, .62))
    ms.cyl((0, 0, 1.18), (0, 0, 1.47), .185, .215, "chest", shirt, 8, (1, .56))
    # logo na hrudi (strana +X pohledu zepředu)
    for dx, dz, w, h, rz in ((.0, .0, .045, .008, 0), (.012, .012, .008, .035, 20), (-.014, -.004, .008, .03, -15)):
        ms.box((.085 + dx, -.108, 1.30 + dz), (w, .004, h), "chest", white, (0, 0, rz))
    # krk + hlava
    ms.cyl((0, 0, 1.46), (0, 0, 1.58), .050, .047, "neck", skin, 6)
    ms.ball((0, 0, 1.675), (.088, .098, .115), "head", skin)
    ms.ball((0, -.018, 1.605), (.072, .082, .062), "head", skin)
    ms.cyl((0, -.085, 1.665), (0, -.128, 1.640), .020, .008, "head", skin, 4)
    for s in (1, -1):
        ms.box((s * .092, .0, 1.672), (.012, .03, .045), "head", skin)
    # vousy, vlasy
    ms.ball((0, -.020, 1.612), (.080, .088, .062), "head", beard)
    ms.box((0, -.098, 1.628), (.045, .014, .012), "head", beard)
    ms.box((0, -.095, 1.590), (.030, .012, .008), "head", black)
    ms.ball((0, .014, 1.705), (.094, .106, .100), "head", hair)
    ms.box((0, -.055, 1.768), (.150, .085, .030), "head", hair, (-10, 0, 0))
    # sluneční brýle
    for s in (1, -1):
        ms.box((s * .034, -.100, 1.688), (.052, .012, .036), "head", black)
        ms.box((s * .090, -.052, 1.695), (.008, .105, .010), "head", black)
    ms.box((0, -.100, 1.696), (.022, .012, .010), "head", black)
    # ruce: rukáv trička + kůže + dlaň
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f((.19, 0, 1.44)), f((.34, 0, 1.44)), .060, .058, "upper_arm" + sd, shirt, 6)
        ms.cyl(f((.34, 0, 1.44)), f((.50, 0, 1.44)), .045, .040, "upper_arm" + sd, skin, 6)
        fa = skin if sd == ".L" else tat
        ms.cyl(f((.50, 0, 1.44)), f((.76, 0, 1.44)), .040, .030, "forearm" + sd, fa, 6)
        ms.box(f((.845, 0, 1.44)), (.17, .075, .022), "hand" + sd, skin)
    # nohy (kalhoty) + tenisky
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f((.085, 0, .93)), f((.085, 0, .50)), .085, .060, "thigh" + sd, pants, 6)
        ms.cyl(f((.085, 0, .50)), f((.085, 0, .09)), .060, .042, "shin" + sd, pants, 6)
        ms.box(f((.085, -.045, .045)), (.095, .27, .09), "foot" + sd, white)
    return finish(ms, arm, "Muz"), arm


# =========================================================================== ŽENA (A-pose)
def build_woman():
    a = Vector((.819, 0, -.574))  # směr paže: 35° pod vodorovnou
    sh = Vector((.17, 0, 1.36))
    el, wr, hd = sh + a * .27, sh + a * .52, sh + a * .68
    bones = [
        ("hips", (0, 0, .90), (0, 0, .98), None),
        ("spine", (0, 0, .98), (0, 0, 1.14), "hips"),
        ("chest", (0, 0, 1.14), (0, 0, 1.36), "spine"),
        ("neck", (0, 0, 1.36), (0, 0, 1.47), "chest"),
        ("head", (0, 0, 1.47), (0, 0, 1.69), "neck"),
    ]
    sym(bones, "shoulder", (.03, 0, 1.35), tuple(sh), "chest")
    sym(bones, "upper_arm", tuple(sh), tuple(el), "shoulder{s}")
    sym(bones, "forearm", tuple(el), tuple(wr), "upper_arm{s}")
    sym(bones, "hand", tuple(wr), tuple(hd), "forearm{s}")
    sym(bones, "thigh", (.08, 0, .90), (.08, 0, .48), "hips")
    sym(bones, "shin", (.08, 0, .48), (.08, 0, .09), "thigh{s}")
    sym(bones, "foot", (.08, 0, .09), (.08, -.14, .04), "shin{s}")
    arm = build_armature("Zena", bones)
    ms = Mesher([b[0] for b in bones])

    skin, hair = mat("zena_kuze", "#E8B596"), mat("zena_vlasy", "#6B4630")
    blouse, white = mat("zena_halenka", "#F2F2F4"), mat("zena_bila", "#FAFAFA")
    jeans, jeans2 = mat("zena_dzinsy", "#3C6A9C"), mat("zena_dzinsy_manzeta", "#4D5FB0")
    pink, black = mat("zena_ruzova", "#E96FC0"), mat("zena_cerna", "#0A0A0A")
    silver, eye = mat("zena_stribro", "#C8CCD2"), mat("zena_oko", "#6B4A2E")
    lips = mat("zena_rty", "#B86A66")

    # pánev (džíny), halenka (pas užší, hrudník širší)
    ms.cyl((0, 0, .78), (0, 0, .99), .168, .150, "hips", jeans, 8, (1, .68))
    ms.cyl((0, 0, .91), (0, 0, 1.08), .150, .125, "spine", blouse, 8, (1, .66))
    ms.cyl((0, 0, 1.08), (0, 0, 1.22), .125, .150, "spine", blouse, 8, (1, .70))
    ms.cyl((0, 0, 1.22), (0, 0, 1.38), .150, .170, "chest", blouse, 8, (1, .62))
    for z in (.97, 1.07, 1.17, 1.27):
        ms.box((0, -.101 - (0.02 if z > 1.2 else 0), z), (.012, .008, .012), "spine" if z < 1.2 else "chest", black)
    # límec do véčka
    ms.box((0, -.088, 1.35), (.075, .02, .07), "chest", skin, (-10, 0, 0))
    # krk + hlava
    ms.cyl((0, 0, 1.36), (0, 0, 1.49), .036, .034, "neck", skin, 6)
    ms.ball((0, 0, 1.575), (.082, .092, .108), "head", skin)
    ms.ball((0, -.012, 1.515), (.062, .072, .050), "head", skin)
    ms.cyl((0, -.080, 1.570), (0, -.108, 1.545), .014, .007, "head", skin, 4)
    ms.box((0, -.086, 1.512), (.030, .010, .008), "head", lips)
    for s in (1, -1):
        ms.ball((s * .036, -.084, 1.592), (.021, .008, .014), "head", white)
        ms.ball((s * .036, -.091, 1.592), (.012, .006, .012), "head", eye)
        ms.ball((s * .036, -.095, 1.592), (.006, .004, .006), "head", black)
        ms.box((s * .036, -.088, 1.618), (.034, .008, .006), "head", hair)
    # vlasy: čepice, záda a prameny dopředu přes ramena
    ms.ball((0, .014, 1.610), (.092, .102, .100), "head", hair)
    ms.cyl((0, .072, 1.64), (0, .082, 1.00), .130, .105, "head", hair, 6, (1, .42))
    for s in (1, -1):
        ms.cyl((s * .092, -.010, 1.620), (s * .120, -.012, 1.250), .036, .030, "head", hair, 5, (1, 1.8))
    # mašle s puntíky
    for s in (1, -1):
        ms.ball((s * .052, -.012, 1.700), (.048, .018, .034), "head", white, rot=(0, s * -18, 0))
        for dx, dz in ((.030, .008), (.060, -.012), (.052, .020)):
            ms.ball((s * dx, -.030, 1.700 + dz), (.010, .005, .010), "head", pink)
    ms.box((0, -.014, 1.698), (.026, .026, .030), "head", white)
    # ruce
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f(sh), f(sh + a * .10), .052, .046, "upper_arm" + sd, blouse, 6)
        ms.cyl(f(sh + a * .10), f(el), .046, .036, "upper_arm" + sd, skin, 6)
        ms.cyl(f(el), f(wr), .036, .026, "forearm" + sd, skin, 6)
        ms.cyl(f(wr - a * .035), f(wr - a * .010), .031, .031, "forearm" + sd, silver, 8)
        ms.box(f(wr + a * .075), (.15, .06, .018), "hand" + sd, skin, (0, 35 if sd == ".L" else -35, 0))
    # nohy: džíny, ohrnutá manžeta, růžové tenisky s bílou podrážkou
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f((.08, 0, .90)), f((.08, 0, .48)), .088, .062, "thigh" + sd, jeans, 6)
        ms.cyl(f((.08, 0, .48)), f((.08, 0, .13)), .062, .046, "shin" + sd, jeans, 6)
        ms.cyl(f((.08, 0, .13)), f((.08, 0, .085)), .056, .056, "shin" + sd, jeans2, 6)
        ms.box(f((.08, -.040, .055)), (.085, .25, .060), "foot" + sd, pink)
        ms.box(f((.08, -.040, .012)), (.090, .26, .024), "foot" + sd, white)
    return finish(ms, arm, "Zena"), arm


# =========================================================================== KOČKA
def build_cat():
    bones = [
        ("pelvis", (0, .10, .26), (0, 0, .27), None),
        ("spine", (0, 0, .27), (0, -.10, .28), "pelvis"),
        ("chest", (0, -.10, .28), (0, -.17, .30), "spine"),
        ("neck", (0, -.12, .30), (0, -.12, .36), "chest"),
        ("head", (0, -.12, .36), (0, -.12, .47), "neck"),
        ("tail1", (0, .17, .27), (0, .22, .32), "pelvis"),
        ("tail2", (0, .22, .32), (0, .26, .40), "tail1"),
        ("tail3", (0, .26, .40), (0, .27, .48), "tail2"),
        ("tail4", (0, .27, .48), (0, .24, .56), "tail3"),
    ]
    sym(bones, "f_upper", (.05, -.11, .23), (.05, -.11, .12), "chest")
    sym(bones, "f_lower", (.05, -.11, .12), (.05, -.11, .03), "f_upper{s}")
    sym(bones, "f_paw", (.05, -.11, .03), (.05, -.14, .0), "f_lower{s}")
    sym(bones, "b_upper", (.05, .11, .24), (.05, .13, .13), "pelvis")
    sym(bones, "b_lower", (.05, .13, .13), (.05, .10, .03), "b_upper{s}")
    sym(bones, "b_paw", (.05, .10, .03), (.05, .07, .0), "b_lower{s}")
    arm = build_armature("Kocka", bones)
    ms = Mesher([b[0] for b in bones])

    fur, dark = mat("kocka_srst", "#47302A"), mat("kocka_srst_tmava", "#3B2824")
    ear, black = mat("kocka_ucho", "#6B3A1C"), mat("kocka_cerna", "#050505")
    white, pink = mat("kocka_bila", "#FFFFFF"), mat("kocka_ruzova", "#F06DB5")

    # tělo
    ms.ball((0, .115, .265), (.068, .080, .075), "pelvis", dark)
    ms.cyl((0, .10, .265), (0, -.04, .275), .066, .072, "spine", fur, 6, (1, 1))
    ms.cyl((0, -.04, .275), (0, -.16, .300), .072, .062, "chest", fur, 6, (1, 1))
    ms.cyl((0, -.12, .29), (0, -.12, .37), .050, .042, "neck", fur, 6)
    # hlava
    ms.ball((0, -.12, .395), (.066, .070, .058), "head", fur)
    ms.ball((0, -.172, .375), (.030, .032, .024), "head", dark)
    ms.cyl((0, -.200, .378), (0, -.208, .378), .010, .008, "head", black, 3)
    for s in (1, -1):
        ms.cyl((s * .045, -.100, .425), (s * .058, -.095, .500), .032, .003, "head", ear, 3)
        ms.box((s * .032, -.183, .402), (.028, .004, .004), "head", black, (0, 0, s * -18))
        ms.box((s * .050, -.178, .397), (.014, .004, .004), "head", black, (0, 0, s * 35))
        for i, (dz, rz) in enumerate(((.012, 14), (0, 0), (-.012, -14))):  # vousky
            ms.box((s * .092, -.182, .368 + dz), (.090, .002, .0015), "head", white, (0, 0, s * rz))
    # mašle s puntíky na čele
    for s in (1, -1):
        ms.ball((s * .046, -.134, .436), (.040, .014, .030), "head", white, rot=(0, s * -20, 0))
        for dx, dz in ((.030, .006), (.056, -.008), (.044, .020)):
            ms.ball((s * dx, -.146, .436 + dz), (.008, .004, .008), "head", pink)
    ms.box((0, -.134, .436), (.020, .022, .024), "head", white)
    # ocas
    pts = [Vector(b[1]) for b in bones if b[0].startswith("tail")] + [Vector(bones[8][2])]
    rs = (.026, .024, .022, .020, .016)
    for i in range(4):
        ms.cyl(pts[i], pts[i + 1], rs[i], rs[i + 1], "tail%d" % (i + 1), fur, 5)
    # nohy
    for sd, f in ((".L", lambda v: v), (".R", mir)):
        ms.cyl(f((.05, -.11, .24)), f((.05, -.11, .12)), .034, .026, "f_upper" + sd, fur, 5)
        ms.cyl(f((.05, -.11, .12)), f((.05, -.11, .03)), .026, .022, "f_lower" + sd, fur, 5)
        ms.box(f((.05, -.125, .012)), (.040, .075, .024), "f_paw" + sd, dark)
        ms.cyl(f((.05, .11, .25)), f((.05, .13, .13)), .042, .028, "b_upper" + sd, fur, 5)
        ms.cyl(f((.05, .13, .13)), f((.05, .10, .03)), .028, .022, "b_lower" + sd, fur, 5)
        ms.box(f((.05, .085, .012)), (.040, .075, .024), "b_paw" + sd, dark)
        for dx in (-.012, 0, .012):
            ms.box(f((.05 + dx, -.165, .006)), (.006, .012, .012), "f_paw" + sd, black)
    return finish(ms, arm, "Kocka"), arm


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

    def __init__(self, arm, root):
        self.arm, self.root, self.prev = arm, root, {}
        self.actions = []
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"

    def begin(self, name):
        ad = self.arm.animation_data or self.arm.animation_data_create()
        ad.action = None
        for pb in self.arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        self.prev = {}
        self.name = name
        self.act = bpy.data.actions.new("%s_%s" % (self.arm.name.split("_")[0], name))
        self.act.use_fake_user = True
        ad.action = self.act

    def key(self, frame, rots, root_loc=(0, 0, 0)):
        for pb in self.arm.pose.bones:
            R = pb.bone.matrix_local.to_3x3()
            q = (R.inverted() @ rots.get(pb.name, Quaternion()).to_matrix() @ R).to_quaternion()
            if pb.name in self.prev:
                q.make_compatible(self.prev[pb.name])
            self.prev[pb.name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if pb.name == self.root:
                pb.location = R.inverted() @ Vector(root_loc)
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
        r["hand.R"] = E(x=up * 10 * sw)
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
cat, cat_arm = build_cat()
man_arm.location.x, woman_arm.location.x, cat_arm.location.x = -1.15, 0.0, 0.95
bpy.context.view_layer.objects.active = man_arm
animate_biped(man_arm, 80)
animate_biped(woman_arm, 52)
animate_cat(cat_arm)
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
