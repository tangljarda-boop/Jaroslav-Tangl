"""Herci pro video „Předsevzetí“: Jardamodl, Pepamodl, Arnymod ve výstroji, bagr s rameny a písty, jeřáb, popelářské auto."""
from jadro3d import *          # noqa: F403

O = bpy.data.objects
T = lambda *p: Matrix.Translation(p)
R4 = lambda a, i: Matrix.Rotation(rad(a), 4, i)


class Pepa(Muz):
    """Pepamodl: jiná kostra než Jarpos (bez ovladačů, ruce v klidu šikmo dolů), výrazy má přímo na těle."""
    PATER = (("spine", .5, .5, .5), ("chest", .5, .5, .5))
    KRK = (("neck", .4), ("head", .6))
    PROSTREDNIK, DLAN = "f_middle.01", (-.7, 0, -.7)

    def __init__(self):
        nacti("Pepamodl")
        self.arm, self.body = O["Pepamodl_Kostra"], O["Pepamodl"]
        self.casti = [self.body, O["Pepamodl_obrys"], O["Pepamodl_bunda"]]
        self.priprav(self.body)

    def pest(self, s, a):
        sg = 1 if s == ".L" else -1
        for f in ("index", "middle", "ring", "pinky"):
            for i in (1, 2, 3):
                self.prst(f"f_{f}.0{i}{s}", sg * a)
        for i in (2, 3):
            self.prst(f"thumb.0{i}{s}", sg * a * .5)

    def prst(self, b, a):
        r_ = self.rest[b]
        self.P[b].rotation_quaternion = (r_.transposed() @ Ry(a) @ r_).to_quaternion()


def oblec_kocoura(A):
    """Helma a vesta; mašle jde v tomhle videu pryč (jen v načtené kopii, postavy/arnymod zůstává)."""
    for o, jm in ((A.body, "kocka_bila"), (A.face, "kocka_ruzova")):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if o.data.materials[f.material_index].name == jm], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    nacti("Arny_vystroj")
    o = O["Arny_vystroj"]
    o.parent, o.modifiers["Armature"].object = A.arm, A.arm
    return o


def valec(jm, a, b):
    """Hydraulický válec mezi body a (pouzdro) a b (konec pístu)."""
    d = b - a
    O["Bagr_valec_" + jm].matrix_world = T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    O["Bagr_pist_" + jm].matrix_world = T(*b) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()


class Bagr:
    CEP, L1, L2 = V((-.30, -.82, 1.42)), 3.65, 1.95
    SEDAK = V((.64, -.13, 1.66))

    def __init__(self):
        nacti("Bagr")
        bpy.context.view_layer.update()
        self.casti = list(bpy.data.collections["Bagr"].objects)
        self.stat = {n: O["Bagr_" + n].matrix_world.copy() for n in ("paka0", "paka1", "napis", "napis2")}

    def poza(self, kde=(0, 0, 0), yaw=0, otoc=0, cil=(4.2, 1.6), lzice=60, naklad=1., paky=(0, 0), zhoup=0):
        """cil = (dosah dopředu, výška) čepu lžíce od osy otáčení; lzice: +70 nabráno (otevřená nahoru), −80 vysypáno."""
        Z = T(*kde) @ R4(yaw, "Z")
        N = Z @ T(0, 0, zhoup) @ R4(otoc, "Z")
        self.N, self.Z = N, Z
        O["Bagr_podvozek"].matrix_world = Z
        for n in ("nastavba", "skla"):
            O["Bagr_" + n].matrix_world = N
        for i in (0, 1):
            O[f"Bagr_paka{i}"].matrix_world = N @ self.stat[f"paka{i}"] @ R4(paky[i], "X")
        for n in ("napis", "napis2"):
            O["Bagr_" + n].matrix_world = N @ self.stat[n]
        d = V((cil[0] + self.CEP.y, cil[1] - self.CEP.z))
        L = max(min(d.length, self.L1 + self.L2 - .03), 1.9)
        a = math.degrees(math.atan2(d.y, d.x)) + math.degrees(math.acos((self.L1 ** 2 + L ** 2 - self.L2 ** 2) / (2 * self.L1 * L)))
        lok = V((self.L1 * math.cos(rad(a)), self.L1 * math.sin(rad(a))))
        k_ = d.normalized() * L - lok
        b = math.degrees(math.atan2(k_.y, k_.x))
        VY = N @ T(*self.CEP) @ R4(-a, "X")
        NA = N @ T(*self.CEP) @ T(0, -lok.x, lok.y) @ R4(-b, "X")
        LZ = N @ T(*self.CEP) @ T(0, -lok.x - k_.x, lok.y + k_.y) @ R4(lzice, "X")
        O["Bagr_vyloznik"].matrix_world, O["Bagr_nasada"].matrix_world, O["Bagr_lzice"].matrix_world = VY, NA, LZ
        O["Bagr_naklad"].matrix_world = LZ @ Matrix.Diagonal((*(max(naklad, .001),) * 3, 1))
        O["Bagr_naklad"].hide_render = naklad < .02
        for i, x in ((0, -.20), (1, .20)):
            valec(f"vyl{i}", N @ (self.CEP + V((x, -.25, -.30))), VY @ V((x * .85, -1.75, .52)))
        valec("nas", VY @ V((0, -1.95, 1.0)), NA @ V((0, .55, .2)))
        valec("lzi", NA @ V((0, -.35, .27)), LZ @ V((0, -.24, .06)))
        self.LZ, self.VY = LZ, VY
        return LZ


class Popelar:
    def __init__(self):
        nacti("Popelar")
        bpy.context.view_layer.update()
        c = bpy.data.collections["Popelar"].objects
        self.pytel = O["Pytel"]
        self.stat = {o: o.matrix_world.copy() for o in c if o != self.pytel}
        self.casti = list(c)

    def poza(self, kde=(0, 0, 0), yaw=0, klapka=0., naklon=0., kmit=0.):
        """klapka 0…1 = lisovací deska dole; naklon = předklon při brzdění."""
        M = T(kde[0], kde[1], kde[2] + kmit) @ R4(yaw, "Z") @ R4(naklon, "X")
        for o, m in self.stat.items():
            o.matrix_world = M @ (T(0, 0, -.62 * klapka) if o.name == "Popelar_klapka" else Matrix.Identity(4)) @ m
        self.M = M
        return M
