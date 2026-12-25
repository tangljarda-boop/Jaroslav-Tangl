"""
Vánoční oblečení: Jarpos_vanoce (červený svetr se sobem), Marmodl_vanoce (zelený svetr s vločkami), Arny_santa (čepička místo mašle).
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P vanoce_modely.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403
from taxi_modely import uloz   # noqa: E402

O = bpy.data.objects
OKO = .0165                                                    # velikost jednoho očka [m]
SOB = """
.X.X.X..........
.XXX.X..........
...XXX..........
....XX..........
..XXXX..........
..XXXXXXXXXXX...
.....XXXXXXXXX..
.....XXXXXXXXX..
.....XXXXXXXX...
.....XX....XX...
.....X.....X....
.....X.....X....
.....X.....X....""".split()
VLOCKA = """
.......X........
.....X.X.X......
......XXX......X
...X...X...X....
....X.XXX.X....G
..XXXXXXXXXXX.GG
....X.XXX.X....G
...X...X...X....
......XXX......X
.....X.X.X......
.......X........""".split()
CIK = ["X...X...X...X...", ".X.X.X.X.X.X.X.X", "..X...X...X...X."]
ZUB = ["G...G...G...G...", "GG.GGG.GGG.GGG.G", "GGGGGGGGGGGGGGGG"]
TEC, NIC, PRUH = ["X.X.X.X.X.X.X.X."], ["................"], ["XXXXXXXXXXXXXXXX"]


def pletenina(jm, motiv, zaklad, druha, rady=None):
    """Materiál se vzorem po očkách: 16 oček na šířku; řady 0–39 trup odshora, 40–79 rukáv od ramene. rady = vlastních 80 řad místo norského vzoru."""
    if rady is None:
        trup = NIC * 4 + TEC + CIK + NIC + PRUH + NIC + motiv + NIC + PRUH + NIC + ZUB + NIC + TEC
        rukav = NIC * 6 + TEC + CIK + TEC + NIC * 2 + PRUH + ZUB[::-1] + NIC * 3 + TEC + CIK[::-1] + TEC
        rady = (trup + NIC * 40)[:40] + (rukav + NIC * 40)[:40]
    assert len(rady) == 80 and all(len(q) == 16 for q in rady)
    bar = {".": srgb(zaklad), "X": srgb("#F6EEDD"), "G": srgb(druha)}
    im = bpy.data.images.new(jm, 16, 80, float_buffer=True)      # lineární barvy bez převodů
    im.colorspace_settings.name = "Non-Color"
    im.pixels[:] = [c for q in rady[::-1] for p in q for c in bar[p]]
    im.pack()
    m = mat(jm, zaklad, 1.)
    nt = m.node_tree
    tx, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeUVMap")
    tx.image, tx.interpolation, uv.uv_map = im, "Closest", "pletenina"
    nt.links.new(uv.outputs[0], tx.inputs[0])
    nt.links.new(tx.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    return m


class Siti:
    """Úpravy sítě postavy: nové materiály, prstence a kouzla s vahami kostí."""
    def __init__(self, body, mats):
        self.o, self.me = body, body.data
        self.bm = bmesh.new()
        self.bm.from_mesh(self.me)
        self.dl = self.bm.verts.layers.deform.verify()
        self.jm = [m.name.split(".")[0] for m in self.me.materials]
        self.vg = {g.name: g.index for g in body.vertex_groups}
        self.ix = {}
        for m in mats:
            self.me.materials.append(m)
            self.ix[m] = len(self.me.materials) - 1

    def n(self, f):
        return self.jm[f.material_index] if f.material_index < len(self.jm) else ""

    def smaz(self, jak):
        bmesh.ops.delete(self.bm, geom=[f for f in self.bm.faces if jak(self.n(f), f.calc_center_median())], context="FACES")

    def tor(self, c, a, b, tl, m, vahy, N_=12, K=6):
        """Pletený lem: kroužek kolem středu c s poloosami a, b (vektory) a tloušťkou tl; vahy = {kost: váha}."""
        c, a, b = V(c), V(a), V(b)
        osa = a.cross(b).normalized()
        R = []
        for i in range(N_):
            w = 2 * math.pi * (i + .5) / N_
            q = a * math.sin(w) - b * math.cos(w)
            R.append([self.bm.verts.new(c + q + q.normalized() * tl * math.cos(p) + osa * tl * 1.25 * math.sin(p)) for p in (2 * math.pi * j / K for j in range(K))])
            for v in R[-1]:
                for k_, h in vahy.items():
                    v[self.dl][self.vg[k_]] = h
        for i in range(N_):
            for j in range(K):
                self.bm.faces.new((R[i][j], R[(i + 1) % N_][j], R[(i + 1) % N_][(j + 1) % K], R[i][(j + 1) % K])).material_index = self.ix[m]

    def hotovo(self):
        stary = len(self.jm)
        bmesh.ops.recalc_face_normals(self.bm, faces=[f for f in self.bm.faces if f.material_index >= stary])
        self.bm.to_mesh(self.me)
        self.bm.free()
        self.me.materials.append(self.me.materials[stary - 1])  # obrys musí být poslední
        self.o.modifiers["Obrys"].material_offset = len(self.me.materials) - 1


def svetr(N, novy, triko, pryc, paze, trup_z, zb, motiv, zaklad, druha, krk, dole, rady=None):
    """paze = rameno, loket, zápěstí (levá strana); krk/dole = (z, poloosa x, poloosa y, střed y)."""
    nacti(N)
    arm, body, face = O[N + "_Kostra"], O[N], O[N + "_Oblicej"]
    odpoj(arm)
    PL, LEM = pletenina("svetr_" + novy.lower(), motiv, zaklad, druha, rady), mat("lem_" + novy.lower(), "#F1E7D3", 1.)
    s = Siti(body, (PL, LEM))
    s.smaz(pryc)
    P = [V(p) for p in paze]
    d1, d2 = (P[1] - P[0]).length, (P[2] - P[1]).length

    def na_pazi(co):
        """(délka od ramene, nejbližší bod osy paže, kolmice) – levá strana."""
        p = V((abs(co.x), co.y, co.z))
        nej = None
        for a, b, l0, d in ((P[0], P[1], 0, d1), (P[1], P[2], d1, d2)):
            t = max(0 if l0 else -.3, min(1.4 if l0 else 1, (p - a).dot(b - a) / d ** 2))
            q = a + (b - a) * t
            if nej is None or (p - q).length < nej[2].length:
                nej = (l0 + t * d, q, p - q)
        return nej
    trup, rukav, plosky = set(), set(), {}
    for f in s.bm.faces:
        c, q = f.calc_center_median(), s.n(f)
        l, _, k_ = na_pazi(c)
        if q in triko and abs(c.x) <= P[0].x + .015:
            trup.update(f.verts)
            plosky[f] = "T"
        elif q in triko or q in ("muz_kuze", "muz_tetovani", "zena_kuze") and k_.length < .10 and .06 < l < d1 + d2 - .012 and c.z < P[0].z + .1:
            rukav.update(f.verts)
            plosky[f] = "R"
    for v in rukav:
        l, q, k_ = na_pazi(v.co)
        k_ = k_ + k_.normalized() * (.024 if l > d1 * .8 else .016)
        v.co = V((q.x + k_.x, q.y + k_.y, q.z + k_.z)) if v.co.x > 0 else V((-q.x - k_.x, q.y + k_.y, q.z + k_.z))
    for v in trup - rukav:
        h = 1 if v.co.z < P[0].z else .35
        v.co.x *= 1 + zb[0] * h
        v.co.y *= 1 + zb[1] * h
    # vzor: kolem trupu podle délky oblouku, na rukávu podle délky paže
    A_, B_ = trup_z[2], trup_z[3]
    uhly = np.linspace(-math.pi, math.pi, 721)
    obl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(A_ * np.sin(uhly)), np.diff(B_ * np.cos(uhly))))])
    obl = (obl / obl[-1] - .5) * 16 * round(obl[-1] / OKO / 16)
    uv = s.bm.loops.layers.uv.new("pletenina")
    for f, co_ in plosky.items():
        f.material_index = s.ix[PL]
        U = []
        for lp in f.loops:
            c = lp.vert.co
            if co_ == "T":
                U.append([np.interp(math.atan2(c.x / A_, -c.y / B_), uhly, obl) + 7.5, (trup_z[0] - c.z) / OKO])
            else:
                l, q, k_ = na_pazi(c)
                osa = (P[1] - P[0]).normalized()
                e1 = V((0, -1, 0))
                U.append([math.atan2(k_.dot(osa.cross(e1)), k_.dot(e1)) / (2 * math.pi) * 24, 40 + l / (d1 + d2) * 33])
        cel = 16 * round(obl[-1] * 2 / 16) if co_ == "T" else 24
        for u in U[1:]:                                        # švy: ploška přes ±180° zůstane pohromadě
            u[0] += cel * round((U[0][0] - u[0]) / cel)
        for lp, u in zip(f.loops, U):
            v_ = min(39.9, max(.1, u[1])) if co_ == "T" else min(79.9, max(40.1, u[1]))
            lp[uv].uv = (u[0] / 16, 1 - v_ / 80)
    # lemy: rolák, pas, manžety
    s.tor((0, krk[3], krk[0]), (krk[1], 0, 0), (0, krk[2], .012), .024, LEM, {"neck": .5, "chest": .5})
    s.tor((0, dole[3], dole[0]), (dole[1], 0, 0), (0, dole[2], 0), .017, LEM, {"hips": 1})
    o_ = (P[2] - P[1]).normalized()
    for sg, st in ((1, ".L"), (-1, ".R")):
        c, e = P[2] - o_ * .022, o_.cross(V((0, 1, 0))).normalized()
        s.tor((sg * c.x, c.y, c.z), (sg * e.x * .047, e.y, e.z * .047), (0, .049, 0), .017, LEM, {"forearm" + st: 1}, 9, 5)
    s.hotovo()
    for o, j in ((arm, "_Kostra"), (body, ""), (face, "_Oblicej")):
        o.name = novy + j
    return arm, body, face


def cepice(jm, arm, c0, rx, ry, delka, sklon, na_bok, tl, r_b, cerv="#C4202E"):
    """Santa čepice: bílý lem, kužel přehnutý na stranu, bambule. Skupina „konec“ = jak moc se místo houpe za hlavou."""
    CE, BI = mat("santa_cervena", cerv, 1.), mat("santa_bila", "#F7F2E8", 1.)
    o = Obj(jm)
    bm, c0 = o.bm, V(c0)
    o.mats = [CE, BI]
    N_, vh = 10, bm.verts.layers.float.new("vaha")

    def bod(i, K, r_, c, nak):
        w = 2 * math.pi * (i + .5) / N_
        return c + Ry(nak) @ V((rx * r_ * math.sin(w), -ry * r_ * math.cos(w), sklon * r_ * math.cos(w)))
    R, KR = [], ((0, 1., 0), (.16, .95, 4), (.36, .80, 18), (.56, .60, 48), (.74, .42, 92), (.90, .26, 128), (1., .15, 145))
    c, ps = c0.copy(), 0
    for u, r_, nak in KR:
        c = c + Ry(na_bok * nak) @ V((0, .10, 1)) * (u - ps) * delka
        ps = u
        R.append([bm.verts.new(bod(i, N_, r_, c, na_bok * nak)) for i in range(N_)])
        for v in R[-1]:
            v[vh] = u
    for A_, B_ in zip(R, R[1:]):
        for i in range(N_):
            bm.faces.new((A_[i], A_[(i + 1) % N_], B_[(i + 1) % N_], B_[i])).material_index = 0
    K, T_ = 6, []
    for i in range(N_):                                        # huňatý lem
        w = 2 * math.pi * (i + .5) / N_
        q = V((math.sin(w), -math.cos(w), 0))
        T_.append([bm.verts.new(bod(i, N_, 1., c0, 0) + q * tl * (.55 + math.cos(p)) + V((0, 0, tl * 1.15 * math.sin(p)))) for p in (2 * math.pi * j / K for j in range(K))])
    for i in range(N_):
        for j in range(K):
            bm.faces.new((T_[i][j], T_[(i + 1) % N_][j], T_[(i + 1) % N_][(j + 1) % K], T_[i][(j + 1) % K])).material_index = 1
    kr = Ry(na_bok * 145) @ V((0, .1, 1)) * r_b * .8
    b_ = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r_b, matrix=Matrix.Translation(c + kr))["verts"]
    rn = random.Random(3)
    for v in b_:
        v.co += (v.co - c - kr) * rn.uniform(-.07, .10)
        v[vh] = 1.
    for f in {f for v in b_ for f in v.link_faces}:
        f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.verts.index_update()
    vahy = [(v.index, v[vh]) for v in bm.verts]
    next(m for m in bpy.data.materials if m.name.startswith("obrys")).name = "obrys"
    o = obrys(o.done(), .004 if r_b > .03 else .0025)
    g, h = o.vertex_groups.new(name="konec"), o.vertex_groups.new(name="head")
    for i, w in vahy:
        g.add([i], w ** 1.4, "REPLACE")
        h.add([i], 1, "REPLACE")
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def arny_santa():
    nacti("Arnymod")
    arm = O["Arnymod_Kostra"]
    o = cepice("Arny_santa", arm, (0, -.150, .482), .060, .064, .21, .010, -1, .016, .029)
    o.parent = o.modifiers["Armature"].object = None           # kostru dostane až ve scéně
    return o


if __name__ == "__main__":
    co = sys.argv[sys.argv.index("--") + 1]
    if co == "j":
        a, b, f = svetr("Jarpos", "Jarpos_vanoce", ("muz_tricko",), lambda n, c: n == "muz_cerna" or n == "muz_bila" and c.z > 1, ((.17, 0, 1.415), (.45, 0, 1.385), (.66, 0, 1.36)),
                        (1.50, .9, .205, .140), (.12, .16), SOB, "#B4232F", "#1F6A45", (1.468, .088, .084, .0), (.925, .196, .138, .006))
        uloz("Jarpos_vanoce", [a, b, f, cepice("Jarpos_vanoce_cepice", a, (0, .010, 1.838), .150, .176, .42, .030, 1, .030, .050)])
    elif co == "m":
        a, b, f = svetr("Marmodl", "Marmodl_vanoce", ("zena_halenka",), lambda n, c: n in ("zena_cerna", "zena_stribro") or n == "zena_bila" and c.z > 1, ((.17, 0, 1.33), (.371, 0, 1.149), (.549, 0, .989)),
                        (1.39, .9, .175, .130), (.13, .20), VLOCKA, "#1F7A55", "#D8323C", (1.362, .084, .080, .002), (.905, .182, .135, .008))
        bm = bmesh.new()
        bm.from_mesh(f.data)
        bmesh.ops.delete(bm, geom=[q for q in bm.faces if f.data.materials[q.material_index].name == "zena_ruzova"], context="FACES")      # puntíky mašle
        bm.to_mesh(f.data)
        bm.free()
        uloz("Marmodl_vanoce", [a, b, f, cepice("Marmodl_vanoce_cepice", a, (0, .018, 1.700), .140, .160, .38, .030, -1, .027, .046)])
    else:
        uloz("Arny_santa", [arny_santa()])
