"""
Low-poly park s fontánou (podle referenčního obrázku) – Blender Python (bpy).

Spuštění:  blender -b -P park_scena.py            (výstup do ./park_out)
           PARK_OUT=/cesta python park_scena.py   (s pip balíčkem bpy)
Výstup:    park.blend, park.glb, park_nahled.png (náhled z kamery ze stejného úhlu jako reference)

Měřítko: metry, počátek = střed fontány, plocha parku 40 x 40 m, osy +X/+Y = cesty ke středům stran.
Kolekce: Terrain, Vegetation, Props, Lights, Camera.
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

OUT = os.environ.get("PARK_OUT", os.path.join(os.getcwd(), "park_out"))
os.makedirs(OUT, exist_ok=True)
if not os.environ.get("KEEP_SCENE"):  # KEEP_SCENE=1: park se přidá do už existující scény (video_system.py)
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
random.seed(7)

COLL = {n: bpy.data.collections.new(n) for n in ("Terrain", "Vegetation", "Props", "Lights", "Camera")}
for c in COLL.values():
    scene.collection.children.link(c)


def srgb(h):
    h = h.lstrip("#")
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return (*[f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)


_m = {}


def mat(name, hexcol, rough=.9, metal=0.0):
    if name not in _m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(hexcol)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        m.diffuse_color = srgb(hexcol)
        _m[name] = m
    return _m[name]


class MB:
    """Skládá primitiva (plochě stínovaná, více materiálů) do jednoho meshe."""

    def __init__(s, name):
        s.name, s.bm, s.mats = name, bmesh.new(), []

    def _fin(s, res, m):
        if m not in s.mats:
            s.mats.append(m)
        faces = {f for v in res["verts"] for f in v.link_faces}
        for f in faces:
            f.material_index, f.smooth = s.mats.index(m), False

    def cone(s, m, p, r1, r2, h, seg=8, rot=(0, 0, 0), sc=(1, 1)):
        """Komolý kužel/válec: základna (poloměr r1) v bodě p, směr +Z."""
        M = (Matrix.Translation(Vector(p) + Vector((0, 0, h / 2))) @ Matrix.Rotation(rot[2], 4, "Z")
             @ Matrix.Diagonal((sc[0], sc[1], 1, 1)))
        s._fin(bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2,
                                     depth=h, matrix=M), m)

    def ball(s, m, p, r, sub=1, sc=(1, 1, 1), rz=0):
        M = Matrix.Translation(p) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((r * sc[0], r * sc[1], r * sc[2], 1))
        s._fin(bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=1, matrix=M), m)

    def box(s, m, p, size, rx=0):
        M = Matrix.Translation(p) @ Matrix.Rotation(rx, 4, "X") @ Matrix.Diagonal((*size, 1))
        s._fin(bmesh.ops.create_cube(s.bm, size=1, matrix=M), m)

    def build(s, coll):
        me = bpy.data.meshes.new(s.name)
        s.bm.to_mesh(me)
        s.bm.free()
        for m in s.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(s.name, me)
        COLL[coll].objects.link(o)
        return o


def inst(proto, name, x, y, z=0, rz=0, sc=1.0, coll="Props"):
    o = bpy.data.objects.new(name, proto.data)  # sdílený mesh = instance
    o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, rz), (sc, sc, sc)
    COLL[coll].objects.link(o)
    return o


# ------------------------------------------------------------------ materiály (barvy z obrázku)
GRASS, SLAB, PATH = mat("trava", "#3FA535"), mat("podloží", "#2D7A2B"), mat("cesta", "#E4D6A4")
WHITE, WATER = mat("bílý_kámen", "#F1F1EC"), mat("voda", "#3F93DC", .12)
BARK, LEAF1, LEAF2 = mat("kůra", "#6A4426"), mat("listí_světlé", "#4DAA3A"), mat("listí", "#37912F")
CYP, WOOD = mat("cypřiš", "#2C6A2C"), mat("dřevo_lavičky", "#C9772D")
METAL, LAMP = mat("černý_kov", "#141414", .4, .7), mat("lucerna", "#E8E4D0", .5)
GREY = mat("odpad_koš", "#D9D9D3")

# ------------------------------------------------------------------ terén: podloží, tráva, cesty (kříž + plocha)
t = MB("Teren")
t.box(SLAB, (0, 0, -.25), (40, 40, .5))
t.box(GRASS, (0, 0, .0), (39.98, 39.98, .04))
t.box(PATH, (0, 0, .05), (40, 4, .06))
t.box(PATH, (0, 0, .05), (4, 40, .06))
t.cone(PATH, (0, 0, .02), 8.2, 8.2, .07, seg=12)  # dlážděné náměstí kolem fontány
t.build("Terrain").name = "Terrain_Park"

# ------------------------------------------------------------------ fontána
f = MB("Fontana")
f.cone(WHITE, (0, 0, .05), 3.7, 3.7, .55, seg=20)          # okraj nádrže
f.cone(WATER, (0, 0, .35), 3.35, 3.35, .27, seg=20)         # hladina
f.cone(WHITE, (0, 0, .5), 1.0, .8, 1.1, seg=10)            # podstavec
f.cone(WHITE, (0, 0, 1.6), .8, 1.7, .35, seg=10)           # spodní mísa
f.cone(WHITE, (0, 0, 1.95), .35, .3, .9, seg=8)            # sloupek
f.cone(WHITE, (0, 0, 2.85), .3, 1.0, .3, seg=10)           # horní mísa
f.ball(WHITE, (0, 0, 3.4), .45, 1)                         # figura
f.cone(WHITE, (0, 0, 3.7), .25, .0001, .6, seg=6)          # špice / proud
f.build("Props").name = "Fontana"

# ------------------------------------------------------------------ vegetace (prototypy + instance)
def tree(name, leaf):
    b = MB(name)
    b.cone(BARK, (0, 0, 0), .3, .22, 2.4, seg=6)
    b.ball(leaf, (0, 0, 4.2), 2.3, 1, (1, 1, .95))
    b.ball(leaf, (1.2, .6, 3.4), 1.5, 1)
    b.ball(leaf, (-1.1, -.7, 3.7), 1.6, 1)
    b.ball(leaf, (.2, -1.2, 5.3), 1.2, 1)
    return b.build("Vegetation")


T1, T2 = tree("StromKulaty_A", LEAF1), tree("StromKulaty_B", LEAF2)
cy = MB("Cypris")
cy.cone(BARK, (0, 0, 0), .25, .2, 1.0, seg=6)
cy.cone(CYP, (0, 0, .8), 1.7, 1.25, 4.5, seg=8)
cy.cone(CYP, (0, 0, 5.0), 1.25, .0001, 6.2, seg=8)
CYPRESS = cy.build("Vegetation")
bs = MB("Kerik")
bs.ball(LEAF1, (0, 0, .7), 1.0, 1, (1, 1, .8))
bs.ball(LEAF2, (.7, .3, .5), .6, 1)
BUSH = bs.build("Vegetation")

ROUND = [(-15, 7, 1.15), (-8, 12.5, 1.0), (-14, 16, .9), (-9, 7, .9), (6, 13, 1.0), (9, 9, .85), (13.5, 13, 1.1),
         (11, 5.5, .8), (16, 8, .9), (-6, -10, 1.15), (9, -9, 1.1), (3.5, -16, 1.3), (15, -14, 1.0), (-14, -12, .95),
         (-9, -17, .8), (6.5, -5.5, .6), (-18, 2.5, .0)]
for i, (x, y, s) in enumerate(ROUND):
    if s > 0:
        inst([T1, T2][i % 2], "Strom_%02d" % i, x, y, 0, random.uniform(0, 6.28), s, "Vegetation")
for i, (x, y, s) in enumerate([(-13, 13, 1.0), (-16.5, 9.5, .95), (-9.5, 17, .85), (15, 15, 1.05), (15.5, 5.5, .8),
                               (19, 10.5, 1.1)]):
    inst(CYPRESS, "Cypris_%02d" % i, x, y, 0, random.uniform(0, 6.28), s, "Vegetation")
for i, (x, y) in enumerate([(-17, 13), (-3.5, 14), (12, 10), (17, -4.5), (6, -14), (-12, -8), (-6, -14), (12, -12),
                            (-4, 6.5), (-17, 5), (4.5, 7)]):
    inst(BUSH, "Kerik_%02d" % i, x, y, 0, random.uniform(0, 6.28), random.uniform(.8, 1.3), "Vegetation")

# ------------------------------------------------------------------ lavičky, lampy, odpadkové koše
bn = MB("Lavicka")
bn.box(WOOD, (0, 0, .5), (1.8, .5, .08))
bn.box(WOOD, (0, .27, .85), (1.8, .06, .5), rx=-.2)
for sx in (-.75, .75):
    bn.box(METAL, (sx, 0, .25), (.07, .5, .5))
BENCH = bn.build("Props")
lp = MB("Lampa")
lp.cone(METAL, (0, 0, 0), .22, .12, .5, seg=8)
lp.cone(METAL, (0, 0, .5), .07, .06, 3.4, seg=6)
lp.box(METAL, (0, 0, 3.8), (1.5, .07, .07))
for sx in (-.75, .75):
    lp.cone(METAL, (sx, 0, 3.55), .05, .05, .25, seg=4)
    lp.ball(LAMP, (sx, 0, 3.45), .17, 1)
lp.ball(METAL, (0, 0, 4.0), .12, 1)
LAMPP = lp.build("Props")
bl = MB("Kos")
bl.box(GREY, (0, 0, .4), (.4, .4, .8))
BIN = bl.build("Props")
for o in (BENCH, LAMPP, BIN, T1, T2, CYPRESS, BUSH):  # prototypy pod zem mimo záběr, instance jsou sdílené kopie
    o.location.z = -50

dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
k = 0
for ax, ay in dirs:
    px, py = -ay, ax  # kolmice k cestě
    for j, d in enumerate((11, 16.5)):
        side = 1 if (j + k) % 2 == 0 else -1
        x, y = ax * d + px * side * 2.75, ay * d + py * side * 2.75
        inst(BENCH, "Lavicka_%02d" % len(COLL["Props"].objects), x, y, 0, math.atan2(-px * side, py * side), 1, "Props")
        side = -side
        for d2 in (9.8, 15.5):
            inst(LAMPP, "Lampa_%02d" % len(COLL["Props"].objects), ax * d2 + px * side * 2.4, ay * d2 + py * side * 2.4,
                 0, math.atan2(ay, ax) + math.pi / 2, 1, "Props")
    k += 1
for a in (45, 135, 225, 315):  # lampy kolem náměstí
    r = 8.3
    inst(LAMPP, "Lampa_nam_%d" % a, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0,
         math.radians(a) + math.pi / 2, 1, "Props")
for a in (22, 67, 112, 202, 247, 292, 337):
    inst(BIN, "Kos_%d" % a, 7.4 * math.cos(math.radians(a)), 7.4 * math.sin(math.radians(a)), 0, math.radians(a), 1, "Props")
for x, y, r in ((-16, -9.5, 1.0), (-18, 8, 2.5), (18, -9, 2.2), (15.5, 17, 3.6)):  # lavičky na trávě
    inst(BENCH, "Lavicka_travnik_%d" % int(x), x, y, 0, r, 1, "Props")

# ------------------------------------------------------------------ světlo, obloha, kamera
world = bpy.data.worlds.new("Obloha")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
nt = world.node_tree                              # modrá obloha: světlý obzor -> sytá modrá nahoře
tc, sep, ramp = (nt.nodes.new("ShaderNode" + t) for t in ("TexCoord", "SeparateXYZ", "ValToRGB"))
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
cr = ramp.color_ramp
cr.elements[0].position, cr.elements[0].color = 0.0, srgb("#FFE3BD")
cr.elements[1].position, cr.elements[1].color = 0.55, srgb("#2F7FD6")
cr.elements.new(.14).color = srgb("#8CC8F2")
bg.inputs["Strength"].default_value = .75
scene.view_settings.view_transform = "Khronos PBR Neutral"   # sytější barvy než AgX
scene.world = world
sun = bpy.data.objects.new("Slunce", bpy.data.lights.new("Slunce", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 4.2, math.radians(5), (1, .86, .66)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-55))
COLL["Lights"].objects.link(sun)
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
cam.data.lens = 28
cam.location = (-26, -27, 31)
COLL["Camera"].objects.link(cam)
tgt = Vector((1.5, 2.5, 1.5))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
r = scene.render
r.resolution_x, r.resolution_y = 1280, 720
r.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples = "CPU", 48
scene.cycles.use_denoising = True
if not os.environ.get("KEEP_SCENE"):
    r.filepath = os.path.join(OUT, "park_nahled.png")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "park.blend"))
    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "park.glb"), export_apply=True)
