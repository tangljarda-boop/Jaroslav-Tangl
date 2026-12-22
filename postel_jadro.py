"""Jádro pro postel_scena.py: načtení postav, výpočet póz (IK) pro každý snímek, stavba ložnice, světla, kamera."""
import math
import os
import random

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24


def nacti(N):
    with bpy.data.libraries.load(f"{HERE}/postavy/{N.lower()}/{N.lower()}.blend") as (a, b):
        b.collections = [N]
    sc.collection.children.link(bpy.data.collections[N])


nacti("Jarpos")
nacti("Arnymod")
rad = math.radians
Rx, Ry, Rz = (lambda a, i=i: Matrix.Rotation(rad(a), 3, i) for i in "XYZ")
I3 = Matrix.Identity(3)


# ============================================================================ čas a klíče
def ease(u):
    return u * u * (3 - 2 * u)


EZ = {"s": ease, "l": lambda u: u, "i": lambda u: u * u, "o": lambda u: 1 - (1 - u) ** 2, "h": lambda u: 0.0, "I": lambda u: u ** 3, "O": lambda u: 1 - (1 - u) ** 3}


def k(t, *keys):
    """Hodnota v čase t z klíčů (čas, hodnota[, náběh do tohoto klíče]); hodnoty čísla nebo n-tice."""
    if t <= keys[0][0]:
        return _v(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = EZ[b[2] if len(b) > 2 else "s"]((t - a[0]) / max(b[0] - a[0], 1e-9))
            A, B = _v(a[1]), _v(b[1])
            return A * (1 - u) + B * u
    return _v(keys[-1][1])


def _v(x):
    return np.array(x, float) if isinstance(x, (tuple, list, V)) else x


def puls(t, t0, up, hold, dn):
    return float(k(t, (t0, 0.), (t0 + up, 1.), (t0 + up + hold, 1.), (t0 + up + hold + dn, 0.)))


def basis(d, n_):
    d = d.normalized()
    n_ = n_ - d * n_.dot(d)
    n_ = n_.normalized() if n_.length > 1e-6 else d.orthogonal().normalized()
    return Matrix((d, n_, d.cross(n_))).transposed()


def two_bone(root, tgt, l1, l2, pole):
    d = tgt - root
    L = max(min(d.length, (l1 + l2) * .995), abs(l1 - l2) * 1.05)
    d.normalize()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    pp = pole - d * pole.dot(d)
    pp = pp.normalized() if pp.length > 1e-6 else d.orthogonal().normalized()
    return root + d * a + pp * math.sqrt(max(0, l1 * l1 - a * a)), root + d * L


def odpoj(arm):
    ad = arm.animation_data
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    ad.action = None


# ============================================================================ JARPOS (a Marmodl – má stejnou kostru)
class Muz:
    def __init__(self, jmeno="Jarpos", kopie=None):
        """kopie = přípona jména: vytvoří samostatného dvojníka, který se pózuje nezávisle na originálu."""
        self.arm, self.body, self.face = (bpy.data.objects[jmeno + n] for n in ("_Kostra", "", "_Oblicej"))
        if kopie:
            stara = self.arm
            self.arm, self.body, self.face = (o.copy() for o in (self.arm, self.body, self.face))
            self.face.data = self.face.data.copy()
            for o in (self.arm, self.body, self.face):
                o.name = f"{jmeno}_{kopie}"
                sc.collection.objects.link(o)
            for o in (self.body, self.face):
                o.parent = self.arm
                o.modifiers["Armature"].object = self.arm
            for c in (c for b in self.arm.pose.bones for c in b.constraints if getattr(c, "target", None) == stara):
                c.target = self.arm
        if self.arm.animation_data:
            odpoj(self.arm)
        self.P = self.arm.pose.bones
        self.rest = {b.name: b.matrix_local.to_3x3() for b in self.arm.data.bones}
        self.hd = {b.name: b.head_local.copy() for b in self.arm.data.bones}
        self.par = {b.name: b.parent.name if b.parent else None for b in self.arm.data.bones}
        for b in self.P:
            b.location, b.scale = (0, 0, 0), (1, 1, 1)
            if not b.name.startswith("ovl_"):
                b.rotation_mode = "QUATERNION"
                b.rotation_quaternion = (1, 0, 0, 0)
            else:
                b.rotation_euler = (0, 0, 0)
        self.keys = self.face.data.shape_keys.key_blocks

    def poza(self, hip=(0, 0, .95), yaw=0, pitch=0, roll=0, bend=0, twist=0, side=0, look=None, hlava=(0, 0), tilt=0,
             L=None, R=None, Ld=None, Rd=None, Lp=None, Rp=None, Lpole=None, Rpole=None, pest=(18, 18), fL=None, fR=None,
             stoj=None, sire=.13, ramena=0, kolena=None, **obl):
        """Vše ve světě (metry, stupně). L/R = zápěstí, Ld/Rd = směr prstů, Lp/Rp = směr dlaně, fL/fR = (x,y,z,yaw,pitch) kotník."""
        hd, par = self.hd, self.par
        H = V(hip)
        Yb = Rz(yaw)
        G, Q, pos = {}, {}, {}
        G["hips"] = Yb @ Rx(pitch) @ Ry(roll)
        pos["hips"] = H
        rot = {"pas1": Rx(bend * .12) @ Rz(twist * .2), "pas2": Rx(bend * .13) @ Rz(twist * .2), "spine": Rx(bend * .35) @ Rz(twist * .3) @ Ry(side * .5),
               "chest": Rx(bend * .4) @ Rz(twist * .3) @ Ry(side * .5), "shoulder.L": Ry(-ramena), "shoulder.R": Ry(ramena)}

        def dej(b, r):
            p = par[b]
            pos[b] = pos[p] + G[p] @ (hd[b] - hd[p])
            G[b] = G[p] @ r
        for b in ("pas1", "pas2", "spine", "chest"):
            dej(b, rot[b])
        hy, hp = hlava
        if look is not None:                                         # pohled na bod ve světě
            v = G["chest"].transposed() @ (V(look) - (pos["chest"] + G["chest"] @ (hd["head"] - hd["chest"]) + V((0, 0, .1))))
            hy += max(-80, min(80, math.degrees(math.atan2(v.x, -v.y))))
            hp += max(-45, min(45, math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y)))))
        for b, w in (("neck", .25), ("krk2", .3), ("head", .45)):
            dej(b, Rz(hy * w) @ Rx(hp * w) @ Ry(tilt * w))
        for s, sg, T, D, N_, pole in ((".L", 1, L, Ld, Lp, Lpole), (".R", -1, R, Rd, Rp, Rpole)):
            dej("shoulder" + s, rot["shoulder" + s])
            ua, fa, ha = "upper_arm" + s, "forearm" + s, "hand" + s
            sh = pos["shoulder" + s] + G["shoulder" + s] @ (hd[ua] - hd["shoulder" + s])
            Gb = G["chest"]
            if T is None:
                T = sh + Yb @ V((sg * .09, -.05, -.475))
            pl = V(pole) if pole is not None else Gb @ V((sg * .45, .75, -.45))
            el, wr = two_bone(sh, V(T), (hd[fa] - hd[ua]).length, (hd[ha] - hd[fa]).length, pl)
            d0 = hd[fa] - hd[ua]
            n0 = d0.cross(V((0, -1, 0)))
            nn = (el - sh).cross(wr - el)
            if nn.length < 1e-5:
                nn = (el - sh).cross(-pl)
            G[ua] = basis(el - sh, nn) @ basis(d0, n0).transposed()
            G[fa] = basis(wr - el, nn) @ basis(hd[ha] - hd[fa], n0).transposed()
            d = V(D).normalized() if D is not None else (wr - el).normalized()
            if N_ is not None:
                G[ha] = basis(d, V(N_)) @ basis(self.hd["prostrednik1" + s] - hd[ha], V((0, 0, -1))).transposed()
            else:
                f = (wr - el).normalized()
                G[ha] = f.rotation_difference(d).to_matrix() @ G[fa]
            pos[ua], pos[fa], pos[ha] = sh, el, wr
        cx, cy = (stoj if stoj is not None else (H.x, H.y))
        for s, sg, F in ((".L", 1, fL), (".R", -1, fR)):
            th, sn, ft = "thigh" + s, "shin" + s, "foot" + s
            hj = H + G["hips"] @ (hd[th] - hd["hips"])
            if F is None:
                q = V((cx, cy, .12)) + Yb @ V((sg * sire, 0, 0))
                F = (*q, yaw + sg * 8, 0)
            F = [float(x) for x in F] + [0] * (5 - len(F))
            Yf = Rz(F[3])
            pl = V(kolena) if kolena is not None else Yf @ V((sg * .12, -1, 0)) + G["hips"] @ V((0, -.35, 0))
            kn, an = two_bone(hj, V(F[:3]), (hd[sn] - hd[th]).length, (hd[ft] - hd[sn]).length, pl)
            side_ax = V((1, 0, 0))
            nn = (an - hj).cross(kn - hj)
            nn = nn if nn.length > 1e-5 else Yf @ V((1, 0, 0))
            nn = -nn if nn.dot(Yf @ side_ax) < 0 else nn
            G[th] = basis(kn - hj, nn) @ basis(hd[sn] - hd[th], side_ax).transposed()
            G[sn] = basis(an - kn, nn) @ basis(hd[ft] - hd[sn], side_ax).transposed()
            G[ft] = Yf @ Rx(F[4])
            pos[th], pos[sn], pos[ft] = hj, kn, an
        for b, g in G.items():
            r = self.rest[b]
            p = par[b]
            q = (g if p is None else G[p].transposed() @ g)
            self.P[b].rotation_quaternion = (r.transposed() @ q @ r).to_quaternion()
        self.P["hips"].location = self.rest["hips"].transposed() @ (H - hd["hips"])
        for s, a in zip((".L", ".R"), pest):
            self.P["ovl_pest" + s].rotation_euler = (rad(a), 0, 0)
        for kb in self.keys[1:]:
            kb.value = float(obl.get(kb.name, 0))
        self.G, self.pos = G, pos
        return pos

    def bod(self, b, off):
        """Bod ve světě z klidové polohy (off v prostoru kostry) na kosti b."""
        return self.pos[b] + self.G[b] @ (V(off) - self.hd[b])

    def dlan(self, s):
        return self.pos["hand" + s] + self.G["hand" + s] @ ((self.hd["prostrednik1" + s] - self.hd["hand" + s]) * 1.05)


# ============================================================================ ARNYMOD
class Kocour:
    def __init__(self):
        self.arm, self.body, self.face = (bpy.data.objects[n] for n in ("Arnymod_Kostra", "Arnymod", "Arnymod_Oblicej"))
        odpoj(self.arm)
        self.P = self.arm.pose.bones
        self.rest = {b.name: b.matrix_local.to_3x3() for b in self.arm.data.bones}
        self.hd = {b.name: b.head_local.copy() for b in self.arm.data.bones}
        self.act = {}
        for n in ("Idle", "Walk", "Jump", "Sed"):
            a = bpy.data.actions["Arnymod_" + n]
            d = {}
            for fc in (fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves):
                d.setdefault(fc.data_path, {})[fc.array_index] = fc
            self.act[n] = d
        self.keys = self.face.data.shape_keys.key_blocks
        self.arm.rotation_mode = "QUATERNION"
        self.jen_hlava(False)

    def jen_hlava(self, on):
        """Zobrazit jen hlavu (tělo je pod látkou nebo v povlaku)."""
        for o in (self.body, self.face):
            m = o.modifiers.get("JenHlava")
            if m is None:
                g = o.vertex_groups.get("_hlava") or o.vertex_groups.new(name="_hlava")
                ok = {o.vertex_groups[n].index for n in ("krk2", "head", "ucho.L", "ucho.R", "masle.L", "masle.R") if n in o.vertex_groups}
                g.add([v.index for v in o.data.vertices if sum(e.weight for e in v.groups if e.group in ok) > .4], 1, "REPLACE")
                m = o.modifiers.new("JenHlava", "MASK")
                m.vertex_group = "_hlava"
                while o.modifiers[0] != m:
                    o.modifiers.move(o.modifiers.find("JenHlava"), o.modifiers.find("JenHlava") - 1)
            m.show_viewport = m.show_render = on

    def poza(self, kde=(0, 0, 0), yaw=0, pitch=0, roll=0, akce=("Idle", 1), mix=None, krk=(0, 0, 0), hl=(0, 0, 0), ocas=(0, 0), usi=0, tlapky=None,
             telo=None, zada=(0, 0), scale=1.0, videt=True, hlava_jen=False, mavni=None, **obl):
        """akce=(jméno, snímek); mix=(akce2, snímek2, váha); krk/hl=(yaw,pitch,tilt); tlapky={"P.L":(x,y,z)|(x,y,z,rx)} v prostoru kočky."""
        for o in (self.body, self.face):
            o.hide_render = o.hide_viewport = not videt
        if not videt:
            return
        self.jen_hlava(hlava_jen)

        def vz(n, f):
            out = {}
            for dp, ch in self.act[n].items():
                out[dp] = {i: fc.evaluate(f) for i, fc in ch.items()}
            return out
        A = vz(*akce)
        B = vz(mix[0], mix[1]) if mix else None
        for b in self.P:
            if b.name.startswith("ovl_"):
                b.rotation_euler = (0, 0, 0)
                continue
            r, l = f'pose.bones["{b.name}"].rotation_quaternion', f'pose.bones["{b.name}"].location'

            def ctiq(D):
                c = D.get(r)
                return Quaternion([c.get(i, float(i == 0)) for i in range(4)]) if c else Quaternion()

            def ctil(D):
                c = D.get(l)
                return V([c.get(i, 0.) for i in range(3)]) if c else V((0, 0, 0))
            q, p = ctiq(A), ctil(A)
            if B:
                q2, p2 = ctiq(B), ctil(B)
                q.normalize(), q2.normalize()
                q, p = q.slerp(q2, mix[2]), p.lerp(p2, mix[2])
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion, b.location = q, p
        P, rest = self.P, self.rest

        def pridej(b, Rw):
            r = rest[b]
            P[b].rotation_quaternion = (r.transposed() @ Rw @ r).to_quaternion() @ P[b].rotation_quaternion
        P["ovl_krk"].rotation_euler = (rad(krk[1]), rad(krk[0]), rad(krk[2]))
        P["ovl_ocas"].rotation_euler = (rad(ocas[0]), 0, rad(ocas[1]))
        if any(hl):
            pridej("head", Rz(hl[0]) @ Rx(hl[1]) @ Ry(hl[2]))
        if usi:                                                        # uši dozadu
            pridej("ucho.L", Rx(-usi) @ Ry(usi * .45))
            pridej("ucho.R", Rx(-usi) @ Ry(-usi * .45))
        if mavni:                                                      # ocas: (amplituda, fáze)
            for i in range(2, 8):
                pridej(f"ocas{i}", Ry(mavni[0] * math.sin(mavni[1] - i * .75)))
        if telo:                                                       # (dx,dy,dz,pitch) pánve
            P["pelvis"].location += rest["pelvis"].transposed() @ V(telo[:3])
            if len(telo) > 3:
                pridej("pelvis", Rx(telo[3]))
        if zada[0]:
            for b in ("spine", "spine2", "chest"):
                pridej(b, Rx(zada[0] / 3))
        for n, q in (tlapky or {}).items():
            b = "tlapka_" + n
            P[b].location = rest[b].transposed() @ (V(q[:3]) - self.hd[b])
            P[b].rotation_quaternion = (rest[b].transposed() @ Rx(q[3] if len(q) > 3 else 0) @ rest[b]).to_quaternion()
        self.M = Rz(yaw) @ Rx(pitch) @ Ry(roll)
        self.arm.location, self.arm.rotation_quaternion, self.arm.scale = V(kde), self.M.to_quaternion(), (scale,) * 3
        for kb in self.keys[1:]:
            kb.value = float(obl.get(kb.name, 0))


# ============================================================================ stavitel tvarů a materiály
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)


def mat(name, hexcol, rough=.9, em=0, metal=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb(hexcol)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Specular IOR Level"].default_value = .12 if rough > .5 else .5
    if em:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = srgb(hexcol), em
    return m


class Obj:
    def __init__(self, name):
        self.bm, self.mats, self.name = bmesh.new(), [], name

    def _m(self, res, m):
        if m not in self.mats:
            self.mats.append(m)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = self.mats.index(m)

    def box(self, c, s, m, rz=0, ry=0, rx=0):
        R = (Rz(rz) @ Ry(ry) @ Rx(rx)).to_4x4()
        self._m(bmesh.ops.create_cube(self.bm, size=1, matrix=Matrix.Translation(c) @ R @ Matrix.Diagonal((*s, 1))), m)
        return self

    def cyl(self, p0, p1, r0, r1, m, seg=10):
        p0, p1 = V(p0), V(p1)
        d = p1 - p0
        M = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self._m(bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=d.length, matrix=M), m)
        return self

    def ball(self, c, r, m, sub=2):
        self._m(bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1))), m)
        return self

    def poly(self, pts, m):
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        if m not in self.mats:
            self.mats.append(m)
        f.material_index = self.mats.index(m)
        return self

    def done(self, bevel=0):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(self.name, me)
        sc.collection.objects.link(o)
        if bevel:
            b = o.modifiers.new("Hrany", "BEVEL")
            b.width, b.segments, b.limit_method = bevel, 1, "ANGLE"
        return o


def obrys(o, th):
    """Tmavý obrys (převrácený plášť) jako mají postavy."""
    m = bpy.data.materials["obrys"]
    o.data.materials.append(m)
    s = o.modifiers.new("Obrys", "SOLIDIFY")
    s.thickness, s.offset, s.use_flip_normals, s.use_rim = th, 1, True, False
    s.material_offset = len(o.data.materials) - 1
    return o


def napis(name, txt, size, loc, m, rot=(90, 0, 0), parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = txt, size, "CENTER", "CENTER", .001
    for p in ("/usr/share/fonts/opentype/inter/Inter-Black.otf",):
        if os.path.exists(p):
            cu.font = bpy.data.fonts.load(p, check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, [rad(a) for a in rot], parent
    return o


# ============================================================================ LOŽNICE (barvy výhradně z obou palet uživatele a jejich odstínů)
random.seed(5)
TOP = .52                                                     # horní plocha matrace
PETROL, OCEL, ORANZ, ZLUTA, BEZ = "#345564", "#6E8DA2", "#CA833B", "#E8CA58", "#D0BAAD"
Z1, Z2, Z3, Z4 = (mat(f"zelen{i}", c) for i, c in enumerate(("#2C6145", "#A9A754", "#87A56F", "#768F82")))
ZED, SOKL = mat("zed", PETROL), mat("sokl", BEZ)
PODL = [mat(f"prkno{i}", c, .3) for i, c in enumerate(("#9C6430", "#8E5828", "#A86D36", "#86532A"))]          # lakované – odlesky
DREVO, DREVO2, BILA, TMAVA = mat("drevo", ORANZ, .42), mat("drevo_tm", "#8A5426", .42), mat("bila", "#F1E4D8"), mat("tmava", "#1E2A33")
MATR, ORA, ZLU, OCE, BEZO = mat("matrace", "#E9DACB"), mat("oranz", ORANZ), mat("zluta", ZLUTA), mat("ocel", OCEL), mat("bezova", BEZ)
MOS = mat("mosaz", "#E0B24C", .25, metal=.8)
ZX0, ZX1, ZY = -2.45, 2.25, 1.32
p = Obj("Podlaha")
x, i = ZX0 - .02, 0
while x < ZX1:
    y = -5 + (i % 3) * -.5
    while y < ZY:
        p.box((x + .095, y + .74, -.02), (.186, 1.476, .04), PODL[random.randrange(4)])
        y += 1.48
    x += .19
    i += 1
p.box((0, -1.8, -.05), (6, 7, .02), TMAVA).done()
z = Obj("Zdi")                                                # zadní, pravá a levá zeď s oknem, světlý sokl
OKY, OKZ, OKS, OKV = .15, 1.62, 1.15, 1.25
z.box(((ZX0 + ZX1) / 2, ZY + .05, 1.6), (ZX1 - ZX0, .1, 3.2), ZED).box((ZX1 + .05, -1.8, 1.6), (.1, 6.3, 3.2), ZED)
z.box((ZX0 - .05, (-4.95 + OKY - OKS / 2) / 2, 1.6), (.1, OKY - OKS / 2 + 4.95, 3.2), ZED).box((ZX0 - .05, (OKY + OKS / 2 + ZY) / 2, 1.6), (.1, ZY - OKY - OKS / 2, 3.2), ZED)
z.box((ZX0 - .05, OKY, (OKZ - OKV / 2) / 2), (.1, OKS, OKZ - OKV / 2), ZED).box((ZX0 - .05, OKY, (OKZ + OKV / 2 + 3.2) / 2), (.1, OKS, 3.2 - OKZ - OKV / 2), ZED)
for hh, ss, dd in ((.45, .9, .02), (.93, .05, .04), (.06, .12, .035)):
    z.box(((ZX0 + ZX1) / 2, ZY - dd / 2, hh), (ZX1 - ZX0, dd, ss), SOKL).box((ZX1 - dd / 2, -1.8, hh), (dd, 6.3, ss), SOKL).box((ZX0 + dd / 2, -1.8, hh), (dd, 6.3, ss), SOKL)
z.done()
Obj("Strop").box(((ZX0 + ZX1) / 2, -1.8, 3.2), (ZX1 - ZX0, 6.4, .06), SOKL).done()
w = Obj("Okno")
for dy, dz, sy, sz in ((-OKS / 2, 0, .07, OKV + .07), (OKS / 2, 0, .07, OKV + .07), (0, -OKV / 2, OKS, .07), (0, OKV / 2, OKS, .07), (0, 0, .045, OKV), (0, .12, OKS, .045)):
    w.box((ZX0, OKY + dy, OKZ + dz), (.09, sy, sz), BILA)
w.box((ZX0 + .1, OKY, OKZ - OKV / 2 - .05), (.24, OKS + .25, .045), BILA)
w.cyl((ZX0 + .12, OKY - OKS / 2 - .3, OKZ + OKV / 2 + .2), (ZX0 + .12, OKY + OKS / 2 + .3, OKZ + OKV / 2 + .2), .015, .015, MOS, 6)
for sg in (-1, 1):                                            # závěsy skládané do záhybů
    for j in range(6):
        w.box((ZX0 + (.1 if j % 2 else .135), OKY + sg * (OKS / 2 + .24 - j * .075), OKZ - .12), (.03, .085, 1.72), ORA, rz=18 * (1 if j % 2 else -1))
w.done()
nebe = Obj("Nebe").poly([(ZX0 - 3, -6, -2), (ZX0 - 3, 7, -2), (ZX0 - 3, 7, 7), (ZX0 - 3, -6, 7)], mat("nebe", "#1D3F6B", em=.9))
for _ in range(40):
    nebe.ball((ZX0 - 2.95, random.uniform(-3, 5), random.uniform(1.6, 5)), (.02,) * 3, mat("hvezda", "#FFFFFF", em=5), 1)
nebe = nebe.done()
ven = Obj("Venku")
for yy, hh, ww in ((-2.6, .7, 1.5), (-.9, 1.15, 1.2), (.6, .75, 1.3), (2.2, 1.25, 1.4), (3.9, .8, 1.5)):
    ven.box((ZX0 - 2.6, yy, hh / 2), (.3, ww, hh), TMAVA).box((ZX0 - 2.6, yy, hh), (.28, ww * .72, ww * .72), TMAVA, rx=45)
    ven.box((ZX0 - 2.44, yy + .2, hh - .1), (.02, .13, .17), mat("okynko", "#FFC860", em=3))
ven.done()
kotouc = Obj("Mesic").ball((0, 0, 0), (.05, .27, .27), mat("kotouc", "#EAF2FF", em=4), 3).done()
for o in (nebe, kotouc):
    o.visible_shadow = o.visible_diffuse = False

b = Obj("Postel")                                             # sloupky s koulemi a klenuté čelo podle 3D předloh
b.box((-.76, 0, .27), (.07, 2.16, .2), DREVO).box((.76, 0, .27), (.07, 2.16, .2), DREVO).box((0, -1.07, .27), (1.59, .07, .24), DREVO).box((0, 1.07, .27), (1.59, .07, .2), DREVO)
for sx in (-.76, .76):
    b.box((sx, -1.07, .22), (.1, .1, .44), DREVO2).box((sx, 1.12, .6), (.1, .1, 1.2), DREVO2)
    b.ball((sx, 1.12, 1.25), (.07, .07, .07), DREVO2, 1).ball((sx, -1.07, .46), (.055, .055, .045), DREVO2, 1)
b.box((0, 1.12, 1.16), (.62, .06, .1), DREVO).box((0, 1.12, .62), (1.5, .05, .12), DREVO)
for sg in (-1, 1):
    b.box((sg * .51, 1.12, 1.115), (.46, .058, .1), DREVO, ry=sg * 12)
for j in range(7):
    b.box((-.6 + j * .2, 1.12, .84), (.12, .035, .5), DREVO)
b.done(.012)
Obj("Matrace").box((0, 0, .42), (1.4, 2.0, .2), MATR).done(.03)
pruh = Obj("Matrace_lem")
for zz in (.35, .49):
    pruh.box((0, 0, zz), (1.412, 2.012, .014), OCE)
pruh.done()
n = Obj("Stolek")
SX, SY = 1.12, .98
n.box((SX, SY, .29), (.46, .42, .46), DREVO).box((SX, SY, .54), (.52, .48, .04), DREVO2)
for zz in (.39, .19):
    n.box((SX, SY - .215, zz), (.38, .02, .16), DREVO2).ball((SX, SY - .235, zz), (.018, .018, .018), MOS, 1)
n.done(.008)
LAMPA, LUSTR = V((SX + .06, SY + .03, .56)), V((.35, -.25, 2.52))
Obj("Lampa").cyl(LAMPA, LAMPA + V((0, 0, .03)), .085, .07, MOS).cyl(LAMPA + V((0, 0, .03)), LAMPA + V((0, 0, .24)), .02, .016, MOS, 8).ball(LAMPA + V((0, 0, .1)), (.055, .055, .06), ORA, 1).done()
Obj("Stinidlo").cyl(LAMPA + V((0, 0, .22)), LAMPA + V((0, 0, .44)), .17, .1, mat("stinidlo", ZLUTA), 9).done()
Obj("Lustr").cyl(LUSTR + V((0, 0, .2)), (LUSTR.x, LUSTR.y, 3.2), .008, .008, TMAVA, 6).cyl(LUSTR, LUSTR + V((0, 0, .2)), .27, .07, ORA, 12).done()
zar = Obj("Zarovka").ball(LUSTR + V((0, 0, .01)), (.075, .075, .075), mat("zarovka", "#FFC46B", em=12), 2).done()
zar.visible_shadow = False
HX, HZ = -1.2, 2.2                                            # hodiny
h = Obj("Hodiny").cyl((HX, ZY, HZ), (HX, ZY - .05, HZ), .19, .19, DREVO, 14).cyl((HX, ZY - .05, HZ), (HX, ZY - .056, HZ), .16, .16, BILA, 14)
for a_ in range(12):
    h.box(V((HX, ZY - .058, HZ)) + V((math.sin(a_ * math.pi / 6), 0, math.cos(a_ * math.pi / 6))) * .135, (.012, .004, .03), TMAVA, ry=a_ * 30)
h.done()
ruc = [Obj(nm).box((0, 0, ln / 2 - .015), (wd, .004, ln), mm).done() for nm, ln, wd, mm in (("Ruc_h", .095, .02, TMAVA), ("Ruc_m", .135, .012, ORA))]
for j, r_ in enumerate(ruc):
    r_.location = (HX, ZY - .063 - j * .005, HZ)

# --- plakáty s auty (na zadní zdi; pravý visí na boční)
FORMULE = ([(-1, .1), (-.98, .3), (-.45, .42), (-.3, .62), (-.05, .62), (0, .46), (.55, .4), (.98, .22), (1, .1)], [(-.3, .47), (-.27, .58), (-.1, .58), (-.03, .47)])
KUPE = ([(-1, .16), (-.98, .5), (-.68, .56), (-.38, .9), (.28, .9), (.58, .56), (.96, .46), (1, .16)], [(-.55, .56), (-.33, .82), (.23, .82), (.45, .56)])


def plakat(name, x, z, sx, sz, auto, nadpis, pod, nebe_, barva, bok=False):
    o = Obj(name).box((0, 0, 0), (sx, .02, sz), DREVO2).box((0, -.012, 0), (sx - .05, .01, sz - .05), BILA)
    a, b_ = sx - .11, sz - .11
    o.box((0, -.018, .06 * sz), (a, .006, b_ * .55), mat("pl_" + nebe_, nebe_)).box((0, -.021, -.145 * sz), (a, .006, b_ * .13), TMAVA)
    o.cyl((a * .27, -.02, sz * .2), (a * .27, -.025, sz * .2), a * .13, a * .13, BILA, 12)
    m_, ox, oz = a * .42, 0, -sz * .165
    for pts, mm, yy in ((auto[0], mat("pl_" + barva, barva), -.027), (auto[1], TMAVA, -.03)):
        o.poly([(ox + u * m_, yy, oz + v * m_) for u, v in pts][::-1], mm)
    o.box((ox - .1 * m_, -.032, oz + .3 * m_), (1.6 * m_, .002, .05 * m_), BILA)
    for u in (-.58, .6):
        o.cyl((ox + u * m_, -.026, oz + .12 * m_), (ox + u * m_, -.04, oz + .12 * m_), .23 * m_, .23 * m_, TMAVA, 12).cyl((ox + u * m_, -.04, oz + .12 * m_), (ox + u * m_, -.043, oz + .12 * m_), .11 * m_, .11 * m_, BILA, 8)
    o = o.done()
    for tx, zz, mm, vel in ((nadpis, sz * .395, mat("pl_" + barva, barva), .9), (pod, -sz * .345, TMAVA, .9)):
        t_ = napis(name + tx, tx, vel * a / max(4.2, len(tx) * .72), (0, -.02, zz), mm, parent=o)
    o.location, o.rotation_euler = ((ZX1 - .012, x, z), (0, 0, rad(-90))) if bok else ((x, ZY - .012, z), (0, 0, 0))
    return o


plakat("Pl_velka", -.28, 2.02, .82, 1.08, FORMULE, "VELKÁ CENA", "1967", ORANZ, "#345564")
plakat("Pl_rallye", 1.42, 1.98, .7, .92, KUPE, "RALLYE", "BRNO", ZLUTA, "#CA5A3B")
plakat("Pl_kupe", -.75, 1.9, .82, 1.08, KUPE, "GARÁŽ", "OTEVŘENO", OCEL, "#E8CA58", bok=True)
o_ = Obj("Portret").box((.58, ZY - .02, 1.92), (.44, .04, .54), DREVO2).box((.58, ZY - .043, 1.92), (.37, .01, .47), ZLU)      # portrét pána domu
SR_ = mat("obr_srst", "#4A2A18")
o_.cyl((.58, ZY - .05, 1.88), (.58, ZY - .056, 1.88), .11, .11, SR_, 8).box((.58, ZY - .051, 1.735), (.23, .006, .09), SR_)
for sg in (-1, 1):
    o_.poly([(.58 + sg * .105, ZY - .056, 1.94), (.58 + sg * .025, ZY - .056, 1.99), (.58 + sg * .1, ZY - .056, 2.07)][::sg], SR_).box((.58 + sg * .045, ZY - .06, 1.905), (.036, .004, .01), ZLU, ry=sg * 8)
o_.done()

# --- police s modely aut a pohárem na pravé zdi
po = Obj("Police").box((ZX1 - .1, .25, 1.42), (.2, 1.0, .035), DREVO).cyl((ZX1 - .1, .62, 1.44), (ZX1 - .1, .62, 1.47), .05, .05, TMAVA, 8).cyl((ZX1 - .1, .62, 1.47), (ZX1 - .1, .62, 1.54), .012, .02, MOS, 8).cyl((ZX1 - .1, .62, 1.54), (ZX1 - .1, .62, 1.66), .03, .07, MOS, 9)
for yy, m1 in ((.3, ORA), (.0, OCE)):
    po.box((ZX1 - .1, yy, 1.475), (.09, .2, .04), m1).box((ZX1 - .1, yy + .01, 1.51), (.075, .1, .035), BILA)
    for sg in (-1, 1):
        for q in (-1, 1):
            po.cyl((ZX1 - .1 + q * .04, yy + sg * .06, 1.46), (ZX1 - .1 + q * .052, yy + sg * .06, 1.46), .022, .022, TMAVA, 8)
po.done()


# --- pokojové rostliny (vlastní modely; květináč s límcem a podmiskou, listy přeložené podél žebra)
def kvetinac(o, c, r, v, m, miska=True):
    c = V(c)
    if miska:
        o.cyl(c, c + V((0, 0, .025)), r * .95, r * 1.05, m, 9)
    o.cyl(c + V((0, 0, .012)), c + V((0, 0, v * .75)), r * .68, r * .93, m, 9).cyl(c + V((0, 0, v * .74)), c + V((0, 0, v)), r * 1.06, r * 1.1, m, 9)
    o.cyl(c + V((0, 0, v)), c + V((0, 0, v + .004)), r * .94, r * .94, TMAVA, 9)
    return c + V((0, 0, v))


def list_(o, p0, smer, delka, sirka, m1, m2, prof=(.55, 1, .8, .35), pad=.5, prehyb=.35):
    """List: žebro klesá vlastní vahou, půlky jsou zvednuté do V. prof = šířky podél žebra."""
    d = V(smer).normalized()
    s = d.cross(V((0, 0, 1)))
    s = s.normalized() if s.length > .05 else V((1, 0, 0))
    up = s.cross(d)
    zebro, n_ = [], len(prof) + 1
    for i_ in range(n_ + 1):
        u = i_ / n_
        zebro.append(V(p0) + d * delka * u + V((0, 0, -pad * delka * u * u)))
    kraje = [[zebro[0]] + [zebro[i_ + 1] + (s * sg + up * prehyb) * sirka / 2 * w_ for i_, w_ in enumerate(prof)] + [zebro[-1]] for sg in (-1, 1)]
    for kr, mm in zip(kraje, (m1, m2)):
        for i_ in range(n_):
            pts = [zebro[i_], zebro[i_ + 1], kr[i_ + 1], kr[i_]]
            pts = [q for j_, q in enumerate(pts) if all((q - e).length > 1e-5 for e in pts[:j_])]
            if len(pts) > 2:
                o.poly(pts, mm)


SRDCE, MEC, MONST = (.85, 1, .7), (.8, 1, .95, .7), (.75, 1, .5, .95, .45, .7, .25)
kv = Obj("Monstera")
T0 = kvetinac(kv, (1.82, .82, 0), .2, .36, ORA)
for a_ in range(11):
    an_, up = a_ * 2.4, .42 + .1 * a_
    d_ = V((math.cos(an_), math.sin(an_) * .7, 0))
    k_ = T0 + d_ * (.12 + .2 * (1 - a_ / 11)) + V((0, 0, up))
    k_.x, k_.y = min(k_.x, ZX1 - .16), min(k_.y, ZY - .14)
    kv.cyl(T0, k_, .012, .008, Z3, 5)
    list_(kv, k_, d_ + V((-.25, -.7, -.35)), .42 - .012 * a_, .36 - .01 * a_, (Z1, Z3)[a_ % 2], (Z3, Z1, Z2)[a_ % 3], MONST, .25, .15)
kv.done()
sa = Obj("Sansevierie")
T0 = kvetinac(sa, (-2.08, .98, 0), .17, .3, BEZO)
for a_ in range(11):
    an_, ln = a_ * 2.4, .5 + .42 * ((a_ * 7) % 11) / 11
    q = V((math.cos(an_), math.sin(an_), 0)) * (.03 + .008 * a_)
    list_(sa, T0 + q, q * 2.2 + V((0, 0, .7)), ln, .1, Z1 if a_ % 2 else Z4, Z2, MEC, 0, .5)
sa.done()
po = Obj("Potos")                                             # závěsná: šlahouny s listy visí dolů
P0 = V((-1.86, .86, 2.32))
T0 = kvetinac(po, P0, .15, .2, ZLU, False)
for a_ in range(3):
    q = V((math.cos(a_ * 2.1), math.sin(a_ * 2.1), 0)) * .16
    po.cyl(T0 + q, (P0.x, P0.y, 3.18), .004, .004, BILA, 4)
for a_ in range(9):
    an_ = a_ * .7 + .3
    d_ = V((math.cos(an_), math.sin(an_), 0))
    b0, ln = T0 + d_ * .16, .35 + .7 * ((a_ * 4) % 9) / 9
    b1 = b0 + d_ * .06 + V((0, 0, -ln))
    po.cyl(b0, b1, .006, .004, Z3, 4)
    for j in range(int(ln / .1) + 1):
        f_ = Rz(70 * (1 if j % 2 else -1)) @ d_
        list_(po, b0.lerp(b1, min(1, j * .1 / ln)), f_ + V((0, 0, -.35)), .12, .1, (Z1, Z3)[j % 2], (Z3, Z2)[a_ % 2], SRDCE, .5)
for a_ in range(8):
    d_ = V((math.cos(a_ * .8), math.sin(a_ * .8), .7))
    list_(po, T0, d_, .2, .13, Z1, Z3, SRDCE, .4)
po.done()
fi = Obj("Filodendron")                                       # na parapetu
T0 = kvetinac(fi, (ZX0 + .13, OKY - .3, OKZ - OKV / 2 - .028), .085, .14, OCE)
for a_ in range(8):
    d_ = V((math.cos(a_ * 2.4) * .8 + .25, math.sin(a_ * 2.4), .5 + .12 * a_))
    list_(fi, T0 + d_ * .05, d_, .24, .12, Z1, Z3 if a_ % 2 else Z2, SRDCE, .6)
fi.done()
ka = Obj("Kaktus")                                            # na nočním stolku
T0 = kvetinac(ka, (SX - .15, SY - .1, .56), .055, .08, BEZO, False)
ka.ball(T0 + V((0, 0, .055)), (.045, .045, .075), Z3, 1).ball(T0 + V((.05, 0, .06)), (.022, .022, .035), Z1, 1).ball(T0 + V((0, -.01, .13)), (.018, .018, .014), ORA, 1)
ka.done()

kob = Obj("Koberec").cyl((-.15, -1.75, .001), (-.15, -1.75, .014), 1.12, 1.12, OCE, 16)
kob.cyl((-.15, -1.75, .014), (-.15, -1.75, .017), .92, .92, BEZO, 16).cyl((-.15, -1.75, .017), (-.15, -1.75, .02), .8, .8, mat("koberec", "#4E6E82"), 16).done()
TAB = V((-1.12, -1.62, .36))                                  # taburet – sem se odkládá kocour (horní plocha)
Obj("Taburet").cyl((TAB.x, TAB.y, .07), (TAB.x, TAB.y, .3), .24, .25, ZLU, 10).cyl((TAB.x, TAB.y, .3), (TAB.x, TAB.y, .36), .26, .235, ZLU, 10).cyl((TAB.x, TAB.y, .02), (TAB.x, TAB.y, .07), .2, .2, DREVO2, 10).done()
ko = Obj("Kos")                                               # proutěný koš na prádlo
for j in range(6):
    ko.cyl((1.75, -.75, j * .085), (1.75, -.75, j * .085 + .08), .2 + .012 * j, .212 + .012 * j, DREVO if j % 2 else BEZO, 12)
ko.ball((1.75, -.75, .53), (.2, .2, .1), OCE, 1).box((1.62, -.82, .55), (.16, .14, .05), ZLU, 20, 25, 10).done()
sk = Obj("Skrabadlo")                                         # nedotčené škrabadlo
sk.box((1.55, .05, .025), (.42, .42, .05), DREVO2).cyl((1.55, .05, .05), (1.55, .05, .95), .05, .05, BEZO, 8).box((1.55, .05, .97), (.34, .34, .05), OCE)
sk.cyl((1.4, -.03, .945), (1.4, -.03, .75), .004, .004, TMAVA, 4).ball((1.4, -.03, .72), (.03, .03, .03), ORA, 1).done(.006)


# ============================================================================ světla: teplý lustr a lampička s měkkými stíny, modrý měsíc oknem
def lampa(name, kind, loc, target, energy, hexcol, **kw):
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, srgb(hexcol)[:3]
    for a, v in kw.items():
        setattr(ld, a, v)
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


L_lustr = lampa("Lustr_sv", "POINT", LUSTR + V((0, 0, -.02)), (0, 0, 0), 0, "#FFC079", shadow_soft_size=.16)
L_lampa = lampa("Lampa_sv", "POINT", LAMPA + V((-.02, -.05, .5)), (0, 0, 0), 0, "#FFB35C", shadow_soft_size=.1)
L_mesic = lampa("Mesic_sv", "SUN", (0, 0, 0), (1, 0, -1), 0, "#5E93FF", angle=.05)
L_obrys = lampa("Mesic_obrys", "AREA", (-2.3, .5, 2.3), (-.3, -.3, .9), 42, "#5C8BFF", size=.9)
L_vypln = lampa("Vypln", "AREA", (.9, -3.9, 2.3), (-.2, 0, .9), 0, "#FFD9AE", size=1.8)
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
WB.inputs[0].default_value = srgb("#5468B0")
DOBA = {"vecer": (20, 15, -.55, 1.75), "noc": (22, 40, .05, 2.25), "pozde": (0, 50, .5, 2.6), "rano": (3, 10, .45, 2.05)}      # hodiny, minuty, měsíc y, z


def svetlo(d, lustr=1.0, lampicka=.6):
    hh, mm, my, mz = DOBA[d]
    kotouc.location = (ZX0 - 2.9, my * 2.2, mz + .35)
    L_mesic.rotation_euler = V((1, .1 - my * .35, -.62)).to_track_quat("-Z", "Y").to_euler()
    L_mesic.data.energy = 4.5
    L_lustr.data.energy, L_lampa.data.energy, L_vypln.data.energy = 125 * lustr, 24 * lampicka, 62 * lustr + 7
    WB.inputs[1].default_value = .28 + .16 * lustr
    mat("zarovka", "#FFC46B", em=.05 + 12 * lustr)
    mat("stinidlo", "#FFC868", em=.03 + 1.6 * lampicka)
    ruc[0].rotation_euler.y, ruc[1].rotation_euler.y = 2 * math.pi * (hh % 12 + mm / 60) / 12, 2 * math.pi * mm / 60


# ============================================================================ kamera
kam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
sc.collection.objects.link(kam)
sc.camera = kam
kam.data.sensor_fit, kam.data.clip_start = "VERTICAL", .03


def kamera(pos, cil, fov=52, roll=0, ruka=0, t=0):
    pos, cil = V(pos), V(cil)
    if ruka:
        cil = cil + V((math.sin(t * 1.7), math.sin(t * 1.3 + 1), math.sin(t * 2.1 + 2))) * ruka
    kam.location = pos
    kam.rotation_euler = ((cil - pos).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), rad(roll))).to_euler()
    kam.data.angle_y = rad(fov) if hasattr(kam.data, "angle_y") else rad(fov)


r = sc.render
r.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 4, True, 3
sc.cycles.denoising_quality, sc.cycles.denoising_prefilter = "FAST", "NONE"      # 2,5× rychlejší, rozdíl není vidět
sc.cycles.use_fast_gi, sc.cycles.ao_bounces_render = True, 1
r.use_persistent_data = True
r.threads_mode, r.threads = "FIXED", int(os.environ.get("VLAKNA", 2))
sc.view_settings.view_transform = "Standard"
r.resolution_x, r.resolution_y, r.image_settings.file_format = 1080, 1920, "PNG"
