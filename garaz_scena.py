"""
Animace „Velká cena zítra“ – noční garáž před závodem, svislé video 9:16 (1080x1920, 30 fps, 5,5 s).

Děj: muž leští závodní auto, ohlédne se na plakát, otočí se do kamery, usměje se a zatne pěst.
Kočka na kapotě leknutím nadskočí.

Spuštění:   blender -b -P garaz_scena.py
Proměnné:   GARAZ_OUT=/cesta  GARAZ_SAMPLES=24
            GARAZ_STILLS=20,70,130  (jen náhledy)   GARAZ_SCALE=50 (procent)   GARAZ_FRAMES=1-80 (jen část snímků)
Výstup:     garaz_projekt.blend + snimky/####.png (MP4 a zvuk skládá garaz_zvuk.py)
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("GARAZ_OUT", os.path.join(HERE, "garaz_out"))
os.makedirs(OUT, exist_ok=True)
END, FPS = 165, 30
random.seed(4)

os.environ["NO_STAGE"] = os.environ["MUZ_VYRAZ"] = "1"
G = {"__name__": "postavy"}
exec(compile(open(os.path.join(HERE, "lowpoly_postavy.py")).read(), "lowpoly_postavy.py", "exec"), G)
scene, srgb, mat = bpy.context.scene, G["srgb"], G["mat"]
man, cat = G["man_arm"], G["cat_arm"]
for o in (G["woman"], G["woman_arm"]):       # žena v téhle scéně není
    bpy.data.objects.remove(o)
body, face = bpy.data.objects["Muz"], bpy.data.objects["Muz_Oblicej"]


# ============================================================================ materiály a tvary
def shiny(name, hexcol, rough=.3, metal=0.0, coat=0.0):
    m = mat(name, hexcol)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Specular IOR Level"].default_value, b.inputs["Coat Weight"].default_value = .5, coat
    return m


def glow(name, hexcol, power):
    m = mat(name, hexcol)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = srgb(hexcol), power
    return m


class Obj:
    """Jednoduchý stavitel: více primitiv v jednom objektu."""

    def __init__(self, name, parent=None):
        self.bm, self.mats, self.name, self.parent = bmesh.new(), [], name, parent

    def _m(self, faces, m):
        if m not in self.mats:
            self.mats.append(m)
        for f in faces:
            f.material_index = self.mats.index(m)

    def _v(self, res, m):
        self._m({f for v in res["verts"] for f in v.link_faces}, m)

    def box(self, c, s, m, rz=0, ry=0, rx=0):
        R = Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
        self._v(bmesh.ops.create_cube(self.bm, size=1, matrix=Matrix.Translation(c) @ R @ Matrix.Diagonal((*s, 1))), m)
        return self

    def cyl(self, p0, p1, r0, r1, m, seg=12):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        M = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self._v(bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=d.length, matrix=M), m)
        return self

    def ball(self, c, r, m, sub=2):
        self._v(bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1))), m)
        return self

    def loft(self, rings, m, m_side=None):
        """Karoserie podél Y: ring = (y, půlšířka dole, půlšířka nahoře, z dole, z nahoře)."""
        rows = []
        for y, wb, wt, z0, z1 in rings:
            zm = z0 + (z1 - z0) * .55
            rows.append([self.bm.verts.new(p) for p in ((-wb * .94, y, z0), (-wb, y, zm), (-wt, y, z1), (wt, y, z1), (wb, y, zm), (wb * .94, y, z0))])
        fs = []
        for a, b in zip(rows, rows[1:]):
            for k in range(6):
                f = self.bm.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]))
                roof = abs(a[2].co.z - b[2].co.z) < .1
                self._m([f], m_side if m_side and not (k == 2 and roof) else m)
                fs.append(f)
        for f in (self.bm.faces.new(rows[0]), self.bm.faces.new(rows[-1][::-1])):
            self._m([f], m)
            fs.append(f)
        bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        return self

    def done(self, bevel=0):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(o)
        o.parent = self.parent
        if bevel:
            b = o.modifiers.new("Hrany", "BEVEL")
            b.width, b.segments, b.limit_method = bevel, 1, "ANGLE"
        return o


def text(name, body_, size, loc, m, parent=None, rot=(90, 0, 0), bold=.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.offset = body_, size, "CENTER", "CENTER", .002, bold
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, [math.radians(a) for a in rot], parent
    return o


cream, dark = mat("kremova", "#F7E6C0"), mat("tmava", "#1B1A20")
green, greend = shiny("zelena_lak", "#0E8F55", .22, coat=.6), mat("zelena_tmava", "#0D5A41")
orange, red = shiny("oranzova_lak", "#F2701D", .35), shiny("cervena_lak", "#C9281E", .35)
yellow, chrome = shiny("zluta", "#F9B51B", .4), shiny("chrom", "#D9DDE2", .18, 1.0)
rubber, wood, woodd = shiny("guma", "#17171B", .6), mat("drevo", "#A65F2B"), mat("drevo_tmave", "#6B3A1C")
steel = shiny("ocel", "#7F8894", .35, .6)

# ============================================================================ garáž
WALL = 1.9
WX0, WX1, WZ0, WZ1 = -1.32, -.28, 2.02, 3.0            # okno
w = Obj("Cihlova_zed")
bricks = [mat("cihla%d" % i, h) for i, h in enumerate(("#D9622B", "#C9501F", "#E57A38", "#B8461C", "#D56A35"))]
bw, bh = .36, .145
for row in range(26):
    for i in range(-8, 9):
        x, z = i * bw + (bw / 2 if row % 2 else 0), row * bh + bh / 2
        l, r_ = max(x - bw / 2 + .008, -99), x + bw / 2 - .008
        if z + bh / 2 > WZ0 and z - bh / 2 < WZ1:        # cihly kolem okna se zkrátí
            if l < WX0 < r_:
                r_ = WX0
            elif l < WX1 < r_:
                l = WX1
            elif WX0 <= l and r_ <= WX1:
                continue
        if r_ - l > .02:
            w.box(((l + r_) / 2, WALL - random.uniform(0, .018), z), (r_ - l, .10, bh - .016), random.choice(bricks))
mortar = mat("malta", "#7A3A22")
for x0, x1, z0, z1 in ((-3, WX0, 0, 3.8), (WX1, 3, 0, 3.8), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, 3.8)):
    w.box(((x0 + x1) / 2, WALL + .04, (z0 + z1) / 2), (x1 - x0, .10, z1 - z0), mortar)
w.done()

f = Obj("Podlaha")                                      # lesklá šachovnice – odlesky lampy a měsíce
ta, tb = shiny("dlazba_a", "#1F5B52", .28), shiny("dlazba_b", "#D9B27A", .32)
for i in range(-5, 5):
    for j in range(-12, 4):
        f.box((i * .6 + .3, j * .6 + .3, -.05), (.594, .594, .1), ta if (i + j) % 2 else tb)
f.done()
s_ = Obj("Bocni_steny_strop")
for sx in (-1, 1):
    s_.box((sx * 2.4, -2, 1.9), (.1, 8, 3.8), mat("stena_zelena", "#1E7A5A"))
s_.box((0, -2, 3.75), (4.9, 8, .1), woodd)
for y in (1.3, .2, -.9, -2.0):
    s_.box((0, y, 3.62), (4.9, .16, .18), wood)
s_.done()

n = Obj("Okno")                                         # rám okna + noc za ním
for x in (WX0, (WX0 + WX1) / 2, WX1):
    n.box((x, WALL - .03, (WZ0 + WZ1) / 2), (.055, .14, WZ1 - WZ0 + .05), cream)
for z in (WZ0, (WZ0 + WZ1) / 2, WZ1):
    n.box(((WX0 + WX1) / 2, WALL - .03, z), (WX1 - WX0 + .05, .12, .055), cream)
n.box(((WX0 + WX1) / 2, WALL - .10, WZ0 - .04), (WX1 - WX0 + .2, .22, .05), cream)
n.done()
night = Obj("Nocni_obloha")
for k, h in enumerate(("#2A4FA8", "#213F96", "#193082", "#13246A", "#0E1B55")):
    night.box((-1, 6 + k * .01, 2.4 + k * .75), (9, .01, .76), glow("noc%d" % k, h, 1.1))
night.ball((-1.72, 5.4, 3.38), (.24, .05, .24), glow("mesic", "#FFF3CC", 5), 3)
star = glow("hvezda", "#FFFFFF", 6)
for _ in range(26):
    night.ball((random.uniform(-3.2, .6), 5.8, random.uniform(3.0, 5.0)), (.018,) * 3, star, 1)
sil = glow("mesto", "#0A1238", .6)
for i, h in enumerate((.35, .75, .5, .95, .4, .65, .3)):
    night.box((-2.9 + i * .5, 5.5, 2.3 + h / 2), (.46, .1, h + .6), sil)
    night.box((-2.95 + i * .5, 5.44, 2.45 + h / 2), (.07, .02, .09), glow("okynko", "#FFB84A", 4))
no = night.done()
no.visible_shadow = False

p = Obj("Plakat")                                       # plakát „VELKÁ CENA ZÍTRA!“
PX, PZ, PY = .58, 2.52, WALL - .085
p.box((PX, PY, PZ), (.90, .012, 1.12), cream)
p.box((PX, PY - .008, PZ + .03), (.82, .008, .50), mat("plakat_obloha", "#F9A21B"))
p.box((PX, PY - .012, PZ - .15), (.82, .008, .14), mat("plakat_trat", "#2B2B35"))
p.cyl((PX + .22, PY - .009, PZ + .14), (PX + .22, PY - .013, PZ + .14), .11, .11, mat("plakat_slunce", "#FFE27A"), 16)
p.box((PX - .02, PY - .018, PZ - .065), (.50, .008, .085), green).box((PX - .06, PY - .018, PZ), (.22, .008, .07), green)
for dx in (-.18, .15):
    p.cyl((PX + dx, PY - .014, PZ - .115), (PX + dx, PY - .026, PZ - .115), .055, .055, dark, 12)
    p.cyl((PX + dx, PY - .026, PZ - .115), (PX + dx, PY - .029, PZ - .115), .025, .025, cream, 8)
for i in range(12):                                     # šachovnicový pruh
    for j in range(2):
        if (i + j) % 2:
            p.box((PX - .374 + i * .068, PY - .009, PZ - .505 + j * .034), (.068, .008, .034), dark)
for dx in (-.4, .4):
    p.ball((PX + dx, PY - .02, PZ + .51), (.018,) * 3, red, 1)
p.done().rotation_euler.y = 0
text("Plakat_text1", "VELKÁ CENA", .137, (PX, PY - .012, PZ + .385), red, bold=.0035)
text("Plakat_text2", "ZÍTRA!", .185, (PX, PY - .012, PZ - .385), dark, bold=.005)

t = Obj("Naradi")                                       # děrovaná deska s nářadím
t.box((.62, WALL - .08, 1.55), (1.36, .03, .66), greend)
Y = WALL - .115
for i, ln in enumerate((.34, .30, .26, .22)):            # klíče
    x = .10 + i * .13
    t.box((x, Y, 1.55), (.030, .015, ln), steel)
    t.cyl((x, Y + .01, 1.55 + ln / 2), (x, Y - .012, 1.55 + ln / 2), .038, .038, steel, 6)
    t.cyl((x, Y + .01, 1.55 - ln / 2), (x, Y - .012, 1.55 - ln / 2), .032, .032, steel, 6)
t.box((.72, Y, 1.52), (.034, .03, .36), wood).box((.72, Y, 1.72), (.17, .05, .065), steel)   # kladivo
for i, m in enumerate((red, yellow, orange)):            # šroubováky
    t.box((.90 + i * .10, Y, 1.66), (.036, .034, .13), m).box((.90 + i * .10, Y, 1.51), (.012, .012, .20), steel)
t.done()

b = Obj("Pneumatiky")                                   # komín pneumatik + závodní helma
for i in range(3):
    c = Vector((-1.02 + (i % 2) * .03, 1.18, .11 + i * .215))
    b.cyl(c - Vector((0, 0, .10)), c + Vector((0, 0, .10)), .34, .34, rubber, 14)
    b.cyl(c + Vector((0, 0, .09)), c + Vector((0, 0, .106)), .20, .20, dark, 14)
b.ball((-1.0, 1.15, .83), (.17, .19, .17), orange, 2).box((-1.0, 1.0, .85), (.25, .09, .085), dark)
b.box((-1.0, 1.15, .99), (.055, .24, .03), cream)
b.done(.012)
k = Obj("Skrinka")                                      # skříňka na nářadí, plechovka oleje
k.box((-1.02, .42, .30), (.42, .36, .54), red)
for z in (.14, .30, .46):
    k.box((-1.02, .232, z), (.37, .012, .13), shiny("cervena_svetla", "#E8402F", .35)).box((-1.02, .220, z + .03), (.16, .02, .018), chrome)
k.cyl((-1.10, .38, .57), (-1.10, .38, .74), .06, .06, yellow, 10).cyl((-1.10, .38, .74), (-1.07, .36, .84), .045, .010, steel, 8)
k.done(.008)

l = Obj("Lampa")
LX, LY, LZ = .02, -.15, 2.98
l.cyl((LX, LY, LZ + .16), (LX, LY, 3.7), .010, .010, dark, 6).cyl((LX, LY, LZ), (LX, LY, LZ + .17), .27, .06, green, 14)
lamp = l.done()
lamp.data.polygons.foreach_set("use_smooth", [False] * len(lamp.data.polygons))
bulb = Obj("Zarovka").ball((LX, LY, LZ - .02), (.075,) * 3, glow("zarovka", "#FFC46B", 14), 2).done()
bulb.visible_shadow = False
flag = Obj("Vlajecky")                                   # girlanda praporků pod trámem
cols = (orange, cream, green, yellow, red)
for i in range(13):
    x = -1.8 + i * .3
    z = 3.36 - .10 * math.sin(math.pi * (i % 6) / 6 + .2)
    vs = [flag.bm.verts.new(q) for q in ((x - .11, 1.6, z), (x + .11, 1.6, z), (x, 1.58, z - .22))]
    flag._m([flag.bm.faces.new(vs)], cols[i % 5])
flag.done()

# ============================================================================ závodní auto (příď = -Y)
car = bpy.data.objects.new("Auto", None)
scene.collection.objects.link(car)
car.location, car.rotation_euler.z = (.74, .38, 0), math.radians(-12)
c = Obj("Karoserie", car)
ST = [(-1.5, .56, .50, .30, .60), (-1.40, .68, .60, .24, .72), (-.45, .72, .64, .22, .83), (.5, .72, .64, .22, .85),
      (1.3, .70, .60, .25, .83), (1.5, .58, .50, .33, .70)]
c.loft(ST, green)
for x in (-.13, .13):                                    # krémové pruhy na kapotě
    for (y0, z0), (y1, z1) in (((-1.40, .72), (-.45, .83)),):
        a = math.atan2(z1 - z0, y1 - y0)
        c.box((x, (y0 + y1) / 2, (z0 + z1) / 2 + .003), (.10, math.hypot(y1 - y0, z1 - z0), .008), cream, rx=math.degrees(a))
glass = shiny("sklo", "#16304F", .08, coat=1)
c.loft([(-.42, .62, .60, .82, .835), (-.02, .62, .50, .83, 1.22), (.72, .62, .50, .84, 1.24), (1.2, .60, .56, .82, .84)], green, glass)
c.box((0, -1.50, .47), (.62, .05, .16), dark)
for i in range(6):
    c.box((-.25 + i * .10, -1.528, .47), (.014, .02, .15), chrome)
c.box((0, -1.54, .30), (1.12, .07, .08), chrome)
for sx in (-1, 1):
    c.cyl((sx * .43, -1.42, .56), (sx * .43, -1.545, .555), .115, .105, chrome, 14)
    c.cyl((sx * .43, -1.54, .555), (sx * .43, -1.556, .555), .088, .080, glow("svetlomet", "#FFE9B0", 1.6), 14)
    c.box((sx * .74, .02, .92), (.13, .06, .085), green)
    for y in (-.93, .93):
        c.cyl((sx * .55, y, .335), (sx * .728, y, .335), .385, .385, dark, 14)
        c.cyl((sx * .56, y, .32), (sx * .77, y, .32), .32, .32, rubber, 14)
        c.cyl((sx * .76, y, .32), (sx * .785, y, .32), .19, .17, cream, 10)
        c.cyl((sx * .78, y, .32), (sx * .80, y, .32), .055, .045, chrome, 6)
    c.cyl((sx * .722, .1, .56), (sx * .735, .1, .56), .19, .19, cream, 18)
c.done(.014)
text("Cislo_bok", "7", .30, (-.739, .1, .56), dark, car, (90, 0, -90), .006)


def hood(x, y):
    """Bod na kapotě ve světě (x, y v prostoru auta)."""
    z = .72 + (y + 1.40) / .95 * .11
    return Matrix.Translation(car.location) @ Matrix.Rotation(car.rotation_euler.z, 4, "Z") @ Vector((x, y, z))


# ============================================================================ světla
def light(name, kind, loc, target, energy, hexcol, **kw):
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, srgb(hexcol)[:3]
    for a, v in kw.items():
        setattr(ld, a, v)
    o = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


light("Lampa_svetlo", "SPOT", (LX, LY, LZ - .06), (LX, LY, 0), 300, "#FFD3A0", spot_size=math.radians(150), spot_blend=.6, shadow_soft_size=.16)
light("Lampa_rozptyl", "POINT", (LX, LY, LZ - .15), (0, 0, 0), 26, "#FFCB94", shadow_soft_size=.25)
light("Mesic_svetlo", "SPOT", (-2.5, 6.2, 5.6), (-.45, -.2, .9), 5200, "#5E8CFF", spot_size=math.radians(24), spot_blend=.3, shadow_soft_size=.10)
light("Mesic_obrys", "AREA", (-1.7, 1.0, 2.2), (-.4, -.1, 1.4), 120, "#5C8BFF", size=.5)
light("Oblicej_vypln", "AREA", (-.75, -2.6, 1.75), (-.35, 0, 1.65), 60, "#FFE0BF", size=.9, spread=math.radians(80))
light("Zed_teple", "AREA", (.7, .6, 3.3), (.6, 1.9, 2.0), 30, "#FFCB94", size=.7)
world = bpy.data.worlds.new("Noc")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = srgb("#4A5FA8")
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .10
scene.world = world


# ============================================================================ obrys postav (převrácený plášť)
def outline(obj, th):
    m = bpy.data.materials.get("obrys") or bpy.data.materials.new("obrys")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mix, tr, em, geo, lp, mx = (nt.nodes.new("ShaderNode" + q) for q in
                                   ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "NewGeometry", "LightPath", "Math"))
    em.inputs["Color"].default_value = srgb("#150A08")
    inv = nt.nodes.new("ShaderNodeMath")                 # viditelný jen odvrácený plášť a jen pro kameru (nestíní)
    inv.operation, inv.inputs[0].default_value, mx.operation = "SUBTRACT", 1, "MULTIPLY"
    nt.links.new(geo.outputs["Backfacing"], inv.inputs[1])
    nt.links.new(inv.outputs[0], mx.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    obj.data.materials.append(m)
    so = obj.modifiers.new("Obrys", "SOLIDIFY")
    so.thickness, so.offset, so.use_flip_normals, so.use_rim = th, 1, True, False
    so.material_offset = len(obj.data.materials) - 1


outline(body, .0065)
outline(G["cat"], .0045)


# ============================================================================ animace muže (vlastní IK, klíč každý snímek)
def ease(t):
    return t * t * (3 - 2 * t)


def ch(keys, fr):
    """Hodnota kanálu z {snímek: hodnota} s plynulým náběhem; čísla i vektory."""
    ks = sorted(keys)
    if fr <= ks[0]:
        return keys[ks[0]]
    for a, b_ in zip(ks, ks[1:]):
        if fr <= b_:
            u = ease((fr - a) / (b_ - a))
            return keys[a] * (1 - u) + keys[b_] * u
    return keys[ks[-1]]


def spring(fr, start, amp, period=9, decay=6):
    """Dohoupnutí po zastavení (setrvačnost)."""
    k_ = fr - start
    return 0 if k_ < 0 else amp * math.exp(-k_ / decay) * math.sin(2 * math.pi * k_ / period)


V, Rz = Vector, lambda a: Matrix.Rotation(math.radians(a), 3, "Z")
Rx, Ry = (lambda a: Matrix.Rotation(math.radians(a), 3, "X")), (lambda a: Matrix.Rotation(math.radians(a), 3, "Y"))
rest = {b_.name: b_.matrix_local.to_3x3() for b_ in man.data.bones}
hd = {b_.name: b_.head_local.copy() for b_ in man.data.bones}
par = {b_.name: b_.parent.name if b_.parent else None for b_ in man.data.bones}
MAN = V((-.36, -.14, 0))


def basis(d, n_):
    d = d.normalized()
    n_ = (n_ - d * n_.dot(d)).normalized()
    return Matrix((d, n_, d.cross(n_))).transposed()


def two_bone(root, tgt, l1, l2, pole):
    d = tgt - root
    L = min(d.length, (l1 + l2) * .985)
    d.normalize()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    pp = (pole - d * pole.dot(d)).normalized()
    mid = root + d * a + pp * math.sqrt(max(0, l1 * l1 - a * a))
    return mid, root + d * L


# --- kanály
T1, T2 = 82, 98                                          # otočka do kamery
yaw = {1: 62.0, 52: 62.0, 60: 66.0, T1 - 4: 66.0, T2: 14.0}
lean = {1: 25.0, 46: 25.0, 58: 3.0, T1: 3.0, 92: 6.0, 100: 4.0, 108: 7.0, 114: -5.0, 121: 2.0, 128: -3.0, END: -2.0}
hipz = {1: -.03, 48: -.03, 58: 0.0, T1: 0.0, 90: -.03, 99: -.01, 107: -.07, 113: .015, 120: -.035, 127: 0.0, END: 0.0}
hyaw = {1: -14.0, 46: -14.0, 58: 32.0, 76: 32.0, T2 - 3: -10.0, END: -8.0}    # hlava vůči trupu
hpit = {1: 2.0, 46: 2.0, 58: -14.0, 76: -14.0, 94: 3.0, 107: 6.0, 114: -7.0, 121: 1.0, END: -3.0}
htil = {1: 0.0, T2: 0.0, 112: 5.0, END: 6.0}
rag_on = 50
R_up = {rag_on: V((-.24, -.36, 1.02)), 60: V((-.27, -.22, .98)), T1: V((-.27, -.22, .98)), 98: V((-.30, -.26, 1.10)), 107: V((-.30, -.26, 1.08)),
        113: V((-.36, -.20, 1.84)), 120: V((-.34, -.30, 1.50)), 127: V((-.37, -.22, 1.78)), END: V((-.37, -.22, 1.76))}
L_up = {50: V((.25, -.34, .98)), 60: V((.27, -.20, .97)), T1: V((.28, -.18, .97)), 99: V((.235, -.075, 1.02)), END: V((.235, -.075, 1.02))}
fistR = {1: .12, 50: .3, 100: .3, 108: 1.0, END: 1.0}
fistL = {1: .1, 60: .3, 99: .55, END: .55}
FACE = {
    "Soustredeni": {1: .85, 44: .85, 54: 0.0, 100: 0.0, 108: .55, 116: .35, END: .3},
    "OboDolu": {1: .7, 44: .7, 54: 0.0, 98: 0.0, 107: 1.0, 114: .55, END: .5},
    "OboNahoru": {1: 0.0, 46: 0.0, 56: 1.0, 78: 1.0, 92: .3, 100: .0, 112: .25, END: .35},
    "Udiv": {1: 0.0, 48: 0.0, 57: .9, 76: .9, 86: 0.0},
    "Usmev": {1: 0.0, 80: 0.0, 96: .35, 106: .45, 113: 1.0, END: 1.0},
    "PohledL": {1: .2, 48: .2, 54: 1.0, 78: 1.0, 88: .0},
    "PohledP": {1: 0.0, 88: 0.0, 96: .25, END: .15},
}
BLINKS = (30, 50, 84, 138)

KOSTI = [pb for pb in man.pose.bones if pb.name in G["man_an"]]
for pb in KOSTI:
    pb.rotation_mode = "QUATERNION"
man.animation_data_clear()
prev = {}
for fr in range(1, END + 1):
    y_, le = ch(yaw, fr) + spring(fr, T2, 5), ch(lean, fr)
    A = Rz(y_)
    inv = A.transposed()
    man.location = MAN
    man.rotation_euler = (0, 0, math.radians(y_))
    man.keyframe_insert("location", frame=fr)
    man.keyframe_insert("rotation_euler", frame=fr)

    def loc(world_pt):
        return inv @ (V(world_pt) - MAN)
    ph = 2 * math.pi * fr / 15.0                          # leštění: 2 kruhy za sekundu
    br = math.sin(2 * math.pi * fr / 60)
    Gm, P = {}, {}
    work = 1 - ease(min(1, max(0, (fr - 46) / 12)))
    Q_ = {
        "hips": Rx(le * .35), "spine": Rx(le * .8 - br) @ Rz(2.5 * math.sin(ph) * work), "chest": Rx(le * .9 + 1.5 * br) @ Rz(3 * math.sin(ph) * work),
        "neck": Rx(ch(hpit, fr) * .3) @ Rz(ch(hyaw, fr) * .3),
        "head": Rx(ch(hpit, fr) * .7 + spring(fr, 58, 5) + spring(fr, 114, -5)) @ Rz(ch(hyaw, fr) * .7) @ Ry(ch(htil, fr)),
    }
    root = V((0, -.19 * work, ch(hipz, fr) + .004 * br))
    for bn in ("hips", "pas1", "pas2", "spine", "chest", "neck", "krk2", "head", "shoulder.L", "shoulder.R"):
        pa = par[bn]
        P[bn] = P[pa] + Gm[pa] @ (hd[bn] - hd[pa]) if pa else hd[bn] + root
        up = 14 * ease(min(1, max(0, (fr - 107) / 6))) if bn == "shoulder.R" else 0
        Gm[bn] = (Gm[pa] if pa else Matrix.Identity(3)) @ (Ry(up) if up else Q_.get(bn, Matrix.Identity(3)))
    # ---- ruce
    for sd, sg in ((".L", 1), (".R", -1)):
        ua, fa, ha = "upper_arm" + sd, "forearm" + sd, "hand" + sd
        sh = P["shoulder" + sd] + Gm["shoulder" + sd] @ (hd[ua] - hd["shoulder" + sd])
        if sd == ".R":
            q = hood(-.57 + .05 * math.cos(ph), -.93 + .07 * math.sin(ph))
            hdir, free = inv @ V((.92, -.22, -.05)), R_up
        else:
            q = hood(-.62, -.56)
            hdir, free = inv @ V((.95, .10, -.12)), L_up
        hdir = hdir.normalized()
        on = loc(q) + V((0, 0, .034)) - hdir * .10        # zápěstí nad kapotou, dlaň na laku
        off = ch(free, fr) + (V((0, 0, .008 * br)))
        k_ = ease(min(1, max(0, (fr - 46) / 12)))
        tg = on * (1 - k_) + off * k_ + V((0, 0, .07 * math.sin(math.pi * k_)))
        pole = V((sg * .75, .55, -.55)) if (sd == ".R" or fr < 80) else V((sg * 1, .45, -.1))
        el, wr = two_bone(sh, tg, (hd[fa] - hd[ua]).length, (hd[ha] - hd[fa]).length, pole)
        d0, n0 = hd[fa] - hd[ua], V((0, 0, -sg))
        nn = (el - sh).cross(wr - el)
        Gm[ua] = basis(el - sh, nn) @ basis(d0, n0).transposed()
        Gm[fa] = basis(wr - el, nn) @ basis(hd[ha] - hd[fa], n0).transposed()
        rest_h = basis(V((sg * .16, 0, -.025)), V((0, 0, -1)))
        flat = basis(hdir, V((0, 0, -1))) @ rest_h.transposed()
        qa, qb = flat.to_quaternion(), Gm[fa].to_quaternion()
        if sd == ".R":                                   # pěst natočená hřbetem prstů do kamery
            tw = ease(min(1, max(0, (fr - 104) / 8)))
            qb = Quaternion((wr - el).normalized(), math.radians(-70 * tw)) @ qb
        Gm[ha] = qa.slerp(qb, k_).to_matrix()
    # ---- nohy: chodidla drží na zemi, při otočce dva malé kroky
    for sd, sg, a0, a1 in ((".R", -1, T1 - 2, T1 + 7), (".L", 1, T1 + 6, T2)):
        th_, sn, ft = "thigh" + sd, "shin" + sd, "foot" + sd
        u = ease(min(1, max(0, (fr - a0) / (a1 - a0))))
        fy = 62 + (14 - 62) * u + sg * 9
        stance = V((sg * .135, sg * -.05 * (1 - u), .12))
        wpos = Rz(62) @ stance * (1 - u) + Rz(14) @ stance * u + V((0, 0, .07 * math.sin(math.pi * u)))
        ank = inv @ wpos
        hp = P["hips"] + Gm["hips"] @ (hd[th_] - hd["hips"])
        kn, an_ = two_bone(hp, ank, (hd[sn] - hd[th_]).length, (hd[ft] - hd[sn]).length, inv @ Rz(fy) @ V((sg * .12, -1, 0)))
        fwd = inv @ Rz(fy) @ V((0, -1, 0))
        Gm[th_] = basis(kn - hp, -fwd) @ basis(hd[sn] - hd[th_], V((0, 1, 0))).transposed()
        Gm[sn] = basis(an_ - kn, -fwd) @ basis(hd[ft] - hd[sn], V((0, 1, 0))).transposed()
        Gm[ft] = inv @ Rz(fy)
    # ---- zápis klíčů
    for pb in KOSTI:
        nm = pb.name
        pa = par[nm]
        q = (Gm[pa].transposed() if pa else Matrix.Identity(3)) @ Gm[nm]
        q = (rest[nm].transposed() @ q @ rest[nm]).to_quaternion()
        if nm in prev:
            q.make_compatible(prev[nm])
        prev[nm] = q
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=fr)
    pb = man.pose.bones["hips"]
    pb.location = rest["hips"].transposed() @ root
    pb.keyframe_insert("location", frame=fr)
    # ---- mimika a prsty
    kb = face.data.shape_keys.key_blocks
    for nm, ks in FACE.items():
        kb[nm].value = ch(ks, fr)
        kb[nm].keyframe_insert("value", frame=fr)
    bl = max([max(0, 1 - abs(fr - b_ - 2) / 3) for b_ in BLINKS])
    kb["Mrk"].value = min(1, bl * 1.4)
    if bl:
        kb["Soustredeni"].value *= 1 - kb["Mrk"].value
        kb["Soustredeni"].keyframe_insert("value", frame=fr)
    kb["Mrk"].keyframe_insert("value", frame=fr)
    for bn, v in (("ovl_pest.R", ch(fistR, fr)), ("ovl_pest.L", ch(fistL, fr))):
        man.pose.bones[bn].rotation_euler.x = math.radians(100 * v)
        man.pose.bones[bn].keyframe_insert("rotation_euler", frame=fr)

# hadřík pod dlaní (po leštění zůstane ležet na kapotě)
rag = Obj("Hadrik").ball((0, 0, 0), (.095, .080, .014), mat("hadrik", "#F9C846"), 2).done()
for fr in range(1, 52):
    ph = 2 * math.pi * min(fr, 46) / 15.0
    q = hood(-.57 + .05 * math.cos(ph), -.93 + .07 * math.sin(ph))
    rag.location = q + V((0, 0, .008))
    rag.rotation_euler = (math.radians(6.6), 0, .5 * math.sin(ph))
    rag.keyframe_insert("location", frame=fr)
    rag.keyframe_insert("rotation_euler", frame=fr)

# ============================================================================ kočka na kapotě
cat.scale = (1.12,) * 3
cp = hood(.20, -1.02)
cat.rotation_euler = (math.radians(6.6), 0, math.radians(-14))
HOP, TH = 113, 10                                        # leknutí: skok po parabole (g = 9,81)
g = 9.81 / FPS ** 2
for fr in range(1, END + 1):
    k_ = fr - HOP
    z = 0.0
    if 0 <= k_ <= TH:
        z = g / 2 * k_ * (TH - k_)
    sq = -.05 * max(0, 1 - abs(k_ + 2) / 3) - .07 * max(0, 1 - abs(k_ - TH - 2) / 4)   # přikrčení a dopad
    cat.location = cp + V((0, 0, z))
    cat.scale = (1.12 * (1 - sq * .6), 1.12 * (1 - sq * .6), 1.12 * (1 + sq * 1.6))
    cat.keyframe_insert("location", frame=fr)
    cat.keyframe_insert("scale", frame=fr)
cat.animation_data.nla_tracks["Idle"].strips[0].repeat = 4

# ============================================================================ kamera: pomalý nájezd
cam = bpy.data.objects.new("Kamera_9x16", bpy.data.cameras.new("Kamera_9x16"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 24
cam.data.lens = 32
cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 2.2
CP = {1: V((.42, -5.25, 1.62)), 78: V((.30, -4.95, 1.60)), 112: V((.10, -4.45, 1.56)), END: V((.06, -4.20, 1.56))}
CT = {1: V((.03, 0, 1.42)), 78: V((.02, 0, 1.46)), 112: V((.02, 0, 1.46)), END: V((-.01, 0, 1.47))}
prevq = None
for fr in range(1, END + 1):
    cam.location = ch(CP, fr)
    tq = ch(CT, fr) + V((0, 0, spring(fr, 113, .012, 6, 4)))
    cam.rotation_euler = (tq - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (V((MAN.x, MAN.y, 1.6)) - cam.location).length
    cam.keyframe_insert("location", frame=fr)
    cam.keyframe_insert("rotation_euler", frame=fr)
    cam.data.dof.keyframe_insert("focus_distance", frame=fr)

# ============================================================================ render
r = scene.render
scene.frame_start, scene.frame_end, r.fps = 1, END, FPS
r.resolution_x, r.resolution_y = 1080, 1920
r.resolution_percentage = int(os.environ.get("GARAZ_SCALE", 100))
r.engine, scene.cycles.device = "CYCLES", "CPU"
scene.cycles.samples = int(os.environ.get("GARAZ_SAMPLES", 24))
scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = True, True
scene.cycles.max_bounces, scene.cycles.diffuse_bounces, scene.cycles.glossy_bounces = 6, 3, 2
scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
r.use_persistent_data = True
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.view_settings.exposure = -.45
r.image_settings.file_format = "PNG"
FR = os.path.join(OUT, "snimky")
r.filepath = os.path.join(FR, "")
stills = os.environ.get("GARAZ_STILLS")
if stills:
    for fr in map(int, stills.split(",")):
        scene.frame_set(fr)
        if os.environ.get("GARAZ_DETAIL"):               # přiblížení na hlavu
            cam.animation_data_clear()
            cam.data.lens, cam.data.dof.use_dof = 125, False
            cam.rotation_euler = (man.matrix_world @ man.pose.bones["head"].tail - cam.location).to_track_quat("-Z", "Y").to_euler()
        r.filepath = os.path.join(OUT, "nahled_%03d.png" % fr)
        bpy.ops.render.render(write_still=True)
else:
    if not os.environ.get("GARAZ_FRAMES"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "garaz_projekt.blend"), compress=True)
    else:
        scene.frame_start, scene.frame_end = map(int, os.environ["GARAZ_FRAMES"].split("-"))
    if not os.environ.get("GARAZ_NO_RENDER"):
        bpy.ops.render.render(animation=True)
