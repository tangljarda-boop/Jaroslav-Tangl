"""
Převleky pro „Bramborový salát“: pyžamo a zlodějský převlek pro Jarpose, kabát na půlnoční a župan pro Marmodl, noční čepička, maska a šála pro Arnymoda.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P salat_modely.py -- pyzamo | zlodej | kabat | zupan | kocour
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vanoce_modely import *          # noqa: E402,F403
from vanoce_modely import OKO, Siti, cepice, svetr, uloz      # noqa: E402

CERNA = "#1B1C22"
PAZE_J, TRUP_J, KRK_J, DOLE_J = ((.17, 0, 1.415), (.45, 0, 1.385), (.66, 0, 1.36)), (1.50, .9, .205, .140), (1.468, .088, .084, .0), (.925, .196, .138, .006)
PAZE_M, TRUP_M, KRK_M, DOLE_M = ((.17, 0, 1.33), (.371, 0, 1.149), (.549, 0, .989)), (1.39, .9, .175, .130), (1.362, .084, .080, .002), (.905, .182, .135, .008)
BEZ_J = lambda n, c: n == "muz_cerna" or n == "muz_bila" and c.z > 1            # brýle a logo na tričku
BEZ_M = lambda n, c: n in ("zena_cerna", "zena_stribro", "zena_steh") or n == "zena_bila" and c.z > 1      # knoflíky, náramky, mašle

# vzory 16 oček × 40 řad (stejné pro trup i rukáv): kostkovaný flanel, pruhy, plyš s puntíky, hladká látka
KARO = ["".join("X" if c % 8 == 6 or q % 8 == 6 else "G" if (c % 8 < 4) != (q % 8 < 4) else "." for c in range(16)) for q in range(40)]
PRUHY = [("X" if q % 7 < 3 else ".") * 16 for q in range(40)]
PUNTIKY = ["".join("G" if q % 5 < 2 and (c + 4 * (q // 5 % 2)) % 8 < 2 else "." for c in range(16)) for q in range(40)]
HLADKA = ["." * 16] * 40


class Kroj(Siti):
    """Další kusy oblečení na hotovou postavu."""
    def barva(self, jak, m):
        for f in self.bm.faces:
            if jak(self.n(f), f.calc_center_median()):
                f.material_index = self.ix[m]

    def prsten(self, rady, m, vaha, zav=None):
        """Plášť z prstenců bodů; vaha = jméno kosti nebo funkce bod → {kost: váha}; zav = vrchol, kterým se nahoře uzavře."""
        def novy(q):
            v = self.bm.verts.new(q)
            for k_, h in ({vaha: 1} if isinstance(vaha, str) else vaha(V(q))).items():
                v[self.dl][self.vg[k_]] = h
            return v
        R = [[novy(q) for q in rd] for rd in rady]
        N_ = len(R[0])
        for A, B in zip(R, R[1:]):
            for i in range(N_):
                self.bm.faces.new((A[i], A[(i + 1) % N_], B[(i + 1) % N_], B[i])).material_index = self.ix[m]
        if zav is not None:
            t_ = novy(zav)
            for i in range(N_):
                self.bm.faces.new((R[-1][i], R[-1][(i + 1) % N_], t_)).material_index = self.ix[m]

    def koule(self, c, r_, m, kost, sub=1, chlup=0.):
        rn = random.Random(5)
        vs = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r_, 1)))["verts"]
        for v in vs:
            v.co += (v.co - V(c)) * rn.uniform(-chlup, chlup)
            v[self.dl][self.vg[kost]] = 1
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = self.ix[m]

    def kvadr(self, c, s, m, vaha, **rot):
        vs = bmesh.ops.create_cube(self.bm, size=1, matrix=Matrix.Translation(c) @ (Rz(rot.get("rz", 0)) @ Ry(rot.get("ry", 0)) @ Rx(rot.get("rx", 0))).to_4x4() @ Matrix.Diagonal((*s, 1)))["verts"]
        for v in vs:
            for k_, h in ({vaha: 1} if isinstance(vaha, str) else vaha(v.co)).items():
                v[self.dl][self.vg[k_]] = h
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = self.ix[m]

    def nohavice(self, jm, m, osa=((.09, .92), (.11, .46), (.13, .12))):
        """Kalhoty ve stejném vzoru jako horní díl: vzor obíhá nohu a teče podle výšky."""
        uv = self.bm.loops.layers.uv["pletenina"]
        z_, x_ = [q[1] for q in osa][::-1], [q[0] for q in osa][::-1]
        for f in self.bm.faces:
            if self.n(f) != jm:
                continue
            f.material_index = self.ix[m]
            sg = 1 if f.calc_center_median().x > 0 else -1
            U = [[math.atan2(lp.vert.co.x - sg * float(np.interp(lp.vert.co.z, z_, x_)), -lp.vert.co.y) / (2 * math.pi) * 32, (1.0 - lp.vert.co.z) / OKO] for lp in f.loops]
            r0 = 8 * math.floor(min(u[1] for u in U) / 8)
            for lp, u in zip(f.loops, U):
                lp[uv].uv = ((u[0] + 32 * round((U[0][0] - u[0]) / 32)) / 16, 1 - min(39.9, u[1] - r0) / 80)


def elipsa(rx, ry, z, cy=.012, N_=12, sklon=0., bok=0.):
    return [(rx * math.sin(w), cy - ry * math.cos(w), z + sklon * math.cos(w) + bok * math.sin(w)) for w in (2 * math.pi * (i + .5) / N_ for i in range(N_))]


def kulich(s, z, rx, ry, m, lem, cy=.012, bambule=True):
    """Pletená čepice s ohrnutým lemem; z = výška lemu na čele."""
    s.prsten([elipsa(rx - .02, ry - .02, z - .005, cy, sklon=.032), elipsa(rx, ry, z, cy, sklon=.032), elipsa(rx, ry, z + .065, cy, sklon=.028), elipsa(rx - .015, ry - .015, z + .070, cy, sklon=.028)], lem, "head")
    s.prsten([elipsa(rx - .013, ry - .013, z + .062, cy, sklon=.028), elipsa(rx - .02, ry - .022, z + .125, cy, sklon=.02), elipsa(rx * .65, ry * .65, z + .180, cy + .008), elipsa(rx * .27, ry * .27, z + .205, cy + .016)], m, "head", (0, cy + .018, z + .210))
    if bambule:
        s.koule((.004, cy + .02, z + .240), (.046,) * 3, lem, "head", 1, .12)


def skraboska(s, z, rx, ry, cy, v, m, kost="head"):
    """Zlodějská škraboška: pás kolem hlavy ve výšce očí, vzadu uzel s cípy; oči ho přečnívají."""
    s.prsten([elipsa(rx, ry, z - v, cy, 16), elipsa(rx + .004, ry + .005, z, cy, 16), elipsa(rx, ry, z + v, cy, 16)], m, kost)
    s.koule((0, cy + ry + .008, z), (.022, .014, .020), m, kost)
    for sg in (-1, 1):
        s.kvadr((sg * .026, cy + ry + .020, z - .045), (.026, .010, .095), m, kost, ry=sg * -18)


def pantofle(s, noha, m, m2, dodatek):
    """Bačkory: kožíšek kolem kotníku a zvířátko na špičce."""
    for sg, st in ((1, ".L"), (-1, ".R")):
        c = V((sg * noha[0], .035, .115))
        s.prsten([[c + V((r_ * .058 * math.sin(w), r_ * .066 * math.cos(w), dz)) for w in (2 * math.pi * i / 9 for i in range(9))] for r_, dz in ((.92, -.030), (1.16, -.014), (1.16, .012), (.92, .024))], m2, "foot" + st)
        dodatek(s, sg, "foot" + st)


def sob(s, sg, kost):
    x = sg * .122
    s.koule((x, -.178, .085), (.026,) * 3, s.cer, kost)
    for a in (-1, 1):
        s.koule((x + a * .028, -.132, .128), (.011, .011, .013), s.cern, kost)
        s.kvadr((x + a * .040, -.080, .165), (.012, .012, .085), s.hne, kost, ry=a * 24), s.kvadr((x + a * .062, -.080, .180), (.040, .011, .012), s.hne, kost, ry=a * -30)


def kralik(s, sg, kost):
    x = sg * .105
    s.koule((x, -.150, .100), (.030, .026, .026), s.cer, kost, 1, .08)
    for a in (-1, 1):
        s.kvadr((x + a * .026, -.070, .150), (.024, .014, .090), s.svet, kost, ry=a * 12, rx=16), s.kvadr((x + a * .026, -.078, .150), (.012, .008, .066), s.cer, kost, ry=a * 12, rx=16)


def sukne(s, z0, z1, rx, ry, roz, m, lem, cy=.006, n=5):
    """Spodek kabátu nebo županu: zvon od pasu dolů; vepředu a po stranách se drží stehen, vzadu pánve, takže se vsedě ohne s nohama."""
    def vaha(q):
        u = (z0 - q.z) / (z0 - z1)
        w_ = u * (.92 if q.y < cy else .66)
        s_ = min(1, max(0, .5 + q.x / .16))
        return {"hips": 1 - w_, "thigh.L": w_ * s_, "thigh.R": w_ * (1 - s_)}
    R = [elipsa(rx * (1 + (roz - 1) * i / n), ry * (1 + (roz - 1) * i / n), z0 + (z1 - z0) * i / n, cy, 16) for i in range(n + 1)]
    s.prsten(R[::-1], m, vaha)
    a, b = rx * roz, ry * roz
    s.prsten([elipsa(a + d, b + d, z, cy, 16) for d, z in ((-.004, z1 - .012), (.014, z1 - .008), (.014, z1 + .040), (-.004, z1 + .046))], lem, vaha)


def sala(s, z, r_, m, tras, y0, cy=-.002):
    ro = [elipsa(r_ + .032 * math.cos(w), r_ + .032 * math.cos(w), z + .040 * math.sin(w), cy, sklon=-.016) for w in (2 * math.pi * i / 6 for i in range(7))]
    s.prsten(ro, m, "chest")
    P = [[(x + sx * .040, y0 - .010 * i - dy, z_) for sx, dy in ((-1, 0), (1, 0), (1, -.022), (-1, -.022))] for i, (x, z_) in enumerate(((.060, z - .005), (.074, z - .10), (.080, z - .20), (.082, z - .29)))]
    s.prsten(P, m, "chest")
    for j in range(5):
        x = .046 + j * .018
        s.kvadr((x, y0 - .021, z - .312 - .004 * (j % 2)), (.010, .012, .050), tras, "chest")


def predek(s, m, z0, z1, y0, y1, sir=.022):
    """Svislá léga vepředu; tlak = o kolik se dole odkloní."""
    s.kvadr((0, (y0 + y1) / 2, (z0 + z1) / 2), (sir, .014, z0 - z1), m, lambda q: {"chest": 1} if q.z > 1.2 else {"hips": 1}, rx=-math.degrees(math.atan2(y1 - y0, z0 - z1)))


def pyzamo():
    a, b, f = svetr("Jarpos", "Jarpos_pyzamo", ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.10, .13), None, "#B3262E", "#1F5A46", KRK_J, DOLE_J, KARO + KARO)
    VZ, BAC, BAC2 = bpy.data.materials["svetr_jarpos_pyzamo"], mat("backora", "#8A5A36", 1.), mat("backora_kozich", "#E9D9BC", 1.)
    KNO = mat("knoflik", "#F4E9D2", .6)
    s = Kroj(b, [VZ, BAC, BAC2, KNO, mat("backora_nos", "#D8322E", .5), mat("backora_oko", CERNA, .4), mat("backora_paroh", "#5B3A22", 1.)])
    s.cer, s.cern, s.hne = (bpy.data.materials[q] for q in ("backora_nos", "backora_oko", "backora_paroh"))
    s.nohavice("muz_kalhoty", VZ)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BAC)
    pantofle(s, (.130,), BAC, BAC2, sob)
    for z_ in (1.33, 1.21, 1.09, .98):
        s.koule((0, -.146 - .004 * (z_ < 1.3), z_), (.014, .008, .014), KNO, "chest" if z_ > 1.25 else "spine" if z_ > 1.05 else "hips")
    s.hotovo()
    uloz("Jarpos_pyzamo", [a, b, f, cepice("Jarpos_pyzamo_cepice", a, (0, .010, 1.838), .150, .176, .46, .030, 1, .024, .046, "#1F5A46")])


def zlodej():
    a, b, f = svetr("Jarpos", "Jarpos_zlodej", ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.07, .10), None, CERNA, "#3A3C46", KRK_J, DOLE_J, PRUHY + PRUHY)
    LEM, RUK, BOT = mat("lem_jarpos_zlodej", CERNA, 1.), mat("zlodej_rukavice", "#2B2D36", .8), mat("zlodej_boty", "#121318", .7)
    s = Kroj(b, [LEM, RUK, BOT, mat("zlodej_maska", "#0E0F13", .9)])
    s.barva(lambda n, c: n == "muz_kuze" and abs(c.x) > .655, RUK)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BOT)
    skraboska(s, 1.720, .149, .152, .012, .038, bpy.data.materials["zlodej_maska"])
    kulich(s, 1.800, .164, .190, LEM, RUK, bambule=False)
    s.hotovo()
    uloz("Jarpos_zlodej", [a, b, f])


def bez_masle(f):
    bm = bmesh.new()
    bm.from_mesh(f.data)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if f.data.materials[q.material_index].name == "zena_ruzova"], context="FACES")
    bm.to_mesh(f.data)
    bm.free()


def kabat():
    a, b, f = svetr("Marmodl", "Marmodl_kabat", ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.18, .26), None, "#8E2437", "#6D1E2C", KRK_M, DOLE_M, HLADKA + HLADKA)
    KAB, KOZ = bpy.data.materials["svetr_marmodl_kabat"], mat("kabat_kozich", "#F2EFEA", 1.)
    ZEL, KNO, BOT, RUK = mat("sala_zelena", "#1F5A46", 1.), mat("kabat_knoflik", "#D9B25A", .4, metal=.6), mat("kabat_boty", "#5B3A2A", .7), mat("kabat_rukavice", "#1F5A46", 1.)
    s = Kroj(b, [KAB, KOZ, ZEL, KNO, BOT, RUK])
    bez_masle(f)
    s.barva(lambda n, c: n == "zena_kuze" and abs(c.x) > .545, RUK)
    s.barva(lambda n, c: n in ("zena_ruzova_svetla", "zena_magenta", "zena_bila", "zena_dzinsy_manzeta") and c.z < .3 or n == "zena_dzinsy" and c.z < .36, BOT)
    sukne(s, .955, .60, .212, .170, 1.22, KAB, KOZ)
    predek(s, KOZ, 1.32, .92, -.150, -.172)
    for z_ in (1.24, 1.12, 1.0):
        for sg in (-1, 1):
            s.koule((sg * .045, -.158, z_), (.013, .009, .013), KNO, "chest" if z_ > 1.14 else "hips")
    sala(s, 1.372, .112, ZEL, KOZ, -.168)
    kulich(s, 1.655, .152, .172, KOZ, KOZ, cy=.020)
    s.hotovo()
    uloz("Marmodl_kabat", [a, b, f])


def zupan():
    a, b, f = svetr("Marmodl", "Marmodl_zupan", ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.19, .27), None, "#F1DFC6", "#D2434F", KRK_M, DOLE_M, PUNTIKY + PUNTIKY)
    ZUP, CER, SVE = bpy.data.materials["svetr_marmodl_zupan"], mat("zupan_lem", "#C4303C", 1.), mat("zupan_svetla", "#FBF1E0", 1.)
    NAT, SPO, KAL = mat("natacka", "#F08BA6", .6), mat("natacka_spona", "#C4486A", .6), mat("zupan_kalhoty", "#2F7D73")
    s = Kroj(b, [ZUP, CER, SVE, NAT, SPO, KAL, mat("zena_vlasy_k", "#5B3420")])
    bez_masle(f)
    s.cer, s.svet = CER, SVE
    s.barva(lambda n, c: n in ("zena_dzinsy", "zena_dzinsy_manzeta"), KAL)
    s.barva(lambda n, c: n in ("zena_ruzova_svetla", "zena_magenta", "zena_bila") and c.z < .3, SVE)
    pantofle(s, (.105,), SVE, SVE, kralik)
    sukne(s, .955, .50, .214, .172, 1.20, ZUP, CER)
    for sg in (-1, 1):                                         # šálový límec do V
        s.kvadr((sg * .052, -.146, 1.235), (.048, .022, .275), CER, "chest", ry=sg * 19, rx=-3)
    s.prsten([elipsa(.222 + d, .180 + d, z, .006, 16) for d, z in ((-.004, .935), (.012, .940), (.012, .985), (-.004, .990))], CER, "hips")       # pásek s uzlem
    s.koule((.03, -.196, .962), (.030, .020, .026), CER, "hips")
    for x, d in ((.005, 8), (.062, -12)):
        s.kvadr((x, -.200, .875), (.030, .012, .165), CER, lambda q: {"hips": .55, "thigh.L": .45}, ry=d)
    s.kvadr((-.130, -.158, .800), (.120, .020, .130), CER, lambda q: {"hips": .55, "thigh.R": .45}, rz=-24, rx=-6)       # kapsa se lžící
    for i, (x, y, z_) in enumerate(((0, -.055, 1.760), (-.066, -.045, 1.742), (.066, -.045, 1.742), (0, .040, 1.772), (-.070, .050, 1.750), (.070, .050, 1.750), (0, .125, 1.715))):      # natáčky
        for r_, L_, m in ((.030, .058, bpy.data.materials["zena_vlasy_k"]), (.024, .070, NAT)):
            s.prsten([[(x + dx * L_ / 2, y + r_ * math.sin(w), z_ + r_ * math.cos(w)) for w in (2 * math.pi * j / 8 for j in range(8))] for dx in (-1, 1)], m, "head", (x + L_ / 2, y, z_))
        s.kvadr((x, y, z_ + .028), (.060, .010, .008), SPO, "head")
    s.hotovo()
    uloz("Marmodl_zupan", [a, b, f])


def na_kocku(jm, kost, delej):
    """Kousek oblečení pro Arnymoda jako samostatná síť s vahou na jednu kost."""
    o = Obj(jm)
    delej(o)
    bmesh.ops.recalc_face_normals(o.bm, faces=list(o.bm.faces))
    n = len(o.bm.verts)
    o = o.done()
    o.vertex_groups.new(name=kost).add(range(n), 1, "REPLACE")
    o.modifiers.new("Armature", "ARMATURE")
    return o


def pas_kolem(o, rady, m):
    R = [[o.bm.verts.new(q) for q in rd] for rd in rady]
    if m not in o.mats:
        o.mats.append(m)
    for A, B in zip(R, R[1:]):
        for i in range(len(A)):
            o.bm.faces.new((A[i], A[(i + 1) % len(A)], B[(i + 1) % len(A)], B[i])).material_index = o.mats.index(m)


def kocour():
    nacti("Arnymod")
    arm = O["Arnymod_Kostra"]
    CE, VI, KR = mat("arny_maska", "#0B0C10", .9), mat("arny_sala", "#8E2437", 1.), mat("arny_trasne", "#F2EFEA", 1.)

    def maska(o):                                              # pás přes oči; oči a čumák ho přečnívají
        H_ = lambda a, b, z: [(math.copysign(abs(math.sin(w)) ** .6, math.sin(w)) * a, -.122 - math.copysign(abs(math.cos(w)) ** .7, math.cos(w)) * b, z) for w in (2 * math.pi * (i + .5) / 16 for i in range(16))]
        pas_kolem(o, [H_(.104, .094, .366), H_(.108, .096, .398), H_(.106, .094, .434)], CE)
        o.ball((0, -.012, .400), (.018, .014, .016), CE, 1)
        for sg in (-1, 1):
            o.box((sg * .020, -.002, .365), (.020, .010, .075), CE, ry=sg * -18)

    def sala_k(o):
        pas_kolem(o, [elipsa(.090 + .022 * math.cos(w), .092 + .022 * math.cos(w), .292 + .024 * math.sin(w), -.108, 12, .012) for w in (2 * math.pi * i / 6 for i in range(7))], VI)
        o.box((.045, -.216, .225), (.050, .018, .130), VI, ry=-6)
        for j in range(3):
            o.box((.034 + .016 * j, -.216, .150), (.009, .010, .030), KR)
    cep = cepice("Arny_nocni", arm, (0, -.150, .482), .060, .064, .24, .010, 1, .013, .027, "#2F6E9E")
    cep.parent = cep.modifiers["Armature"].object = None
    uloz("Arny_salat", [cep, na_kocku("Arny_maska", "head", maska), na_kocku("Arny_sala", "neck", sala_k)])


if __name__ == "__main__":
    {"pyzamo": pyzamo, "zlodej": zlodej, "kabat": kabat, "zupan": zupan, "kocour": kocour}[sys.argv[sys.argv.index("--") + 1]]()
