"""Společné jádro 3D videí: načtení postav, výpočet póz (IK) pro každý snímek, stavění tvarů, světlo, kamera, vykreslení."""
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
    o = bpy.data.objects.get(N)
    if o and o.type == "MESH":                                     # vozidla mají v čele prázdný objekt, holub žádný
        sesij(o)


def sesij(o):
    """Dva díly trupu, které na sobě sedí víčky, spojí v jeden plášť – jinak jim obrys kreslí tečkovanou čáru přes oblečení."""
    bm, mista = bmesh.new(), {}
    bm.from_mesh(o.data)
    vahy, misto = bm.verts.layers.deform.verify(), lambda v: tuple(round(c, 4) for c in v.co)
    for f in bm.faces:
        mista.setdefault(frozenset(map(misto, f.verts)), []).append(f)
    vicka, sev = [d for d in mista.values() if len(d) == 2 and abs(d[0].calc_center_median().x) < .01], {}
    for f, g in vicka:
        proti = {misto(v): v for v in g.verts}
        for v in f.verts:                                          # společný okraj jde napůl s oběma kostmi
            z = proti[misto(v)]
            for i in {*v[vahy].keys(), *z[vahy].keys()}:
                v[vahy][i] = (v[vahy].get(i, 0) + z[vahy].get(i, 0)) / 2
            sev[z] = v
    bmesh.ops.delete(bm, geom=[f for d in vicka for f in d], context="FACES_ONLY")
    bmesh.ops.weld_verts(bm, targetmap=sev)
    bm.to_mesh(o.data)
    bm.free()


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
    PATER = (("pas1", .12, .2, 0), ("pas2", .13, .2, 0), ("spine", .35, .3, .5), ("chest", .4, .3, .5))      # kost, podíl předklonu, otočení, úklonu
    KRK = (("neck", .25), ("krk2", .3), ("head", .45))
    PROSTREDNIK, DLAN = "prostrednik1", (0, 0, -1)             # kost prostředníku; kam v klidové póze míří levá dlaň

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
        self.priprav(self.face)

    def priprav(self, tvar):
        """Odpojí animace, zapamatuje klidovou kostru a vynuluje pózu; tvar = objekt s výrazy obličeje."""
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
        self.keys = tvar.data.shape_keys.key_blocks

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
        rot = {b: Rx(bend * a) @ Rz(twist * c) @ Ry(side * e) for b, a, c, e in self.PATER}
        rot.update({"shoulder.L": Ry(-ramena), "shoulder.R": Ry(ramena)})

        def dej(b, r):
            p = par[b]
            pos[b] = pos[p] + G[p] @ (hd[b] - hd[p])
            G[b] = G[p] @ r
        for b, *_ in self.PATER:
            dej(b, rot[b])
        hy, hp = hlava
        if look is not None:                                         # pohled na bod ve světě
            v = G["chest"].transposed() @ (V(look) - (pos["chest"] + G["chest"] @ (hd["head"] - hd["chest"]) + V((0, 0, .1))))
            hy += max(-80, min(80, math.degrees(math.atan2(v.x, -v.y))))
            hp += max(-45, min(45, math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y)))))
        for b, w in self.KRK:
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
                G[ha] = basis(d, V(N_)) @ basis(self.hd[self.PROSTREDNIK + s] - hd[ha], V((sg * self.DLAN[0], *self.DLAN[1:]))).transposed()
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
            self.pest(s, a)
        for kb in self.keys[1:]:
            kb.value = float(obl.get(kb.name, 0))
        self.G, self.pos = G, pos
        return pos

    def pest(self, s, a):
        self.P["ovl_pest" + s].rotation_euler = (rad(a), 0, 0)

    def bod(self, b, off):
        """Bod ve světě z klidové polohy (off v prostoru kostry) na kosti b."""
        return self.pos[b] + self.G[b] @ (V(off) - self.hd[b])

    def dlan(self, s):
        return self.pos["hand" + s] + self.G["hand" + s] @ ((self.hd[self.PROSTREDNIK + s] - self.hd["hand" + s]) * 1.05)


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


def rot(o, P, m, seg=20, c=(0, 0, 0)):
    """Rotační tvar z lomené čáry (poloměr, výška) kolem svislé osy; m = materiál nebo seznam podle úseků."""
    R = []
    for r_, z_ in P:
        R.append([o.bm.verts.new((c[0] + r_ * math.cos(2 * math.pi * i / seg), c[1] + r_ * math.sin(2 * math.pi * i / seg), c[2] + z_)) for i in range(seg)] if r_ > 1e-4 else [o.bm.verts.new((c[0], c[1], c[2] + z_))] * seg)
    ms = m if isinstance(m, list) else [m] * (len(P) - 1)
    for q in ms:
        if q not in o.mats:
            o.mats.append(q)
    for j, (A_, B_) in enumerate(zip(R, R[1:])):
        for i in range(seg):
            q = [A_[i], A_[(i + 1) % seg], B_[(i + 1) % seg], B_[i]]
            q = [v for n, v in enumerate(q) if v not in q[:n]]
            if len(q) > 2:
                o.bm.faces.new(q).material_index = o.mats.index(ms[j])
    return o


def obrys(o, th):
    """Tmavý obrys (převrácený plášť) jako mají postavy."""
    m = bpy.data.materials["obrys"]
    o.data.materials.append(m)
    s = o.modifiers.new("Obrys", "SOLIDIFY")
    s.thickness, s.offset, s.use_flip_normals, s.use_rim = th, 1, True, False
    s.material_offset = len(o.data.materials) - 1
    return o


# ============================================================================ povrchy, sníh, pohyb
def uzel(nt, typ, **vst):
    n = nt.nodes.new(typ)
    for a, v in vst.items():
        n.inputs[a.replace("_", " ")].default_value = v
    return n


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def povrch(m, meritko=6., tah=(1, 1, 1), barva=.10, relief=.25, drs=None, detail=2.):
    """01 procedurální šum + reliéf + 03 mapa drsnosti na hotový materiál; tah = protažení šumu (léta dřeva)."""
    nt, b = m.node_tree, bsdf(m)
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = [meritko * x for x in tah]
    su = uzel(nt, "ShaderNodeTexNoise", Detail=detail)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]), nt.links.new(mp.outputs[0], su.inputs["Vector"])
    if barva and not b.inputs["Base Color"].is_linked:
        c = b.inputs["Base Color"].default_value
        mx = nt.nodes.new("ShaderNodeValToRGB")
        mx.color_ramp.elements[0].position, mx.color_ramp.elements[1].position = .32, .68
        mx.color_ramp.elements[0].color, mx.color_ramp.elements[1].color = (*[x * (1 - barva * 1.6) for x in c[:3]], 1), (*[min(1, x * (1 + barva)) for x in c[:3]], 1)
        nt.links.new(su.outputs[0], mx.inputs[0]), nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    if relief:
        bu = uzel(nt, "ShaderNodeBump", Strength=relief, Distance=.01)
        nt.links.new(su.outputs[0], bu.inputs["Height"]), nt.links.new(bu.outputs[0], b.inputs["Normal"])
    if drs:
        mr = uzel(nt, "ShaderNodeMapRange", To_Min=drs[0], To_Max=drs[1])
        mr.inputs[1].default_value, mr.inputs[2].default_value = .3, .7
        nt.links.new(su.outputs[0], mr.inputs[0]), nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


def sklo(jm, okraj="#FFE2A8", sila=.5, lesk=.10):
    """Tenké sklo: průhledné, odlesk a svítící okraj podle úhlu pohledu (09 Fresnel)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, gl, em, lw, m1, m2 = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "BsdfGlossy", "Emission", "LayerWeight", "MixShader", "MixShader"))
    gl.inputs["Roughness"].default_value, em.inputs[0].default_value, em.inputs[1].default_value = lesk, srgb(okraj), sila
    lw.inputs["Blend"].default_value = .25
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation, ma.inputs[1].default_value = "MULTIPLY", .55
    nt.links.new(lw.outputs["Fresnel"], m1.inputs[0]), nt.links.new(tr.outputs[0], m1.inputs[1]), nt.links.new(gl.outputs[0], m1.inputs[2])
    nt.links.new(lw.outputs["Facing"], ma.inputs[0]), nt.links.new(ma.outputs[0], m2.inputs[0]), nt.links.new(m1.outputs[0], m2.inputs[1]), nt.links.new(em.outputs[0], m2.inputs[2]), nt.links.new(m2.outputs[0], out.inputs[0])
    return m


def zare(jm, hexcol, sila, sum_m=2.2):
    """10 objemová mlha nahrazená závojem: kruhový přechod do ztracena s pomalu tekoucím šumem (plocha v rovině XZ, poloměr 1)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, mx, tc, gr, su, ma, mb = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader", "TexCoord", "TexGradient", "TexNoise", "Math", "Math"))
    gr.gradient_type, ma.operation, mb.operation = "QUADRATIC_SPHERE", "MULTIPLY", "MULTIPLY"
    su.noise_dimensions, su.inputs["Scale"].default_value, su.inputs["Detail"].default_value = "4D", sum_m, 1.
    em.inputs[0].default_value, mb.inputs[1].default_value = srgb(hexcol), sila
    nt.links.new(tc.outputs["Object"], gr.inputs[0]), nt.links.new(tc.outputs["Object"], su.inputs["Vector"])
    nt.links.new(gr.outputs[1], ma.inputs[0]), nt.links.new(su.outputs[0], ma.inputs[1]), nt.links.new(ma.outputs[0], mb.inputs[0]), nt.links.new(mb.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[0]), nt.links.new(em.outputs[0], mx.inputs[1]), nt.links.new(mx.outputs[0], out.inputs[0])
    o = Obj(jm).poly([(math.cos(2 * math.pi * i / 24), 0, math.sin(2 * math.pi * i / 24)) for i in range(24)], m).done()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o, mb.inputs[1], su.inputs["W"]


def set_uv(o, uv):
    """UV po vrcholech (uv = pole n×2)."""
    la = o.data.uv_layers.new(name="UV")
    la.data.foreach_set("uv", np.asarray(uv, float)[[l.vertex_index for l in o.data.loops]].ravel())


def obr_uv(jm, soubor, rough=.8, em=0., relief=.1):
    """Papír s obrázkem podle UV; rub je čistý papír."""
    m = mat(jm, "#F6EFDC", rough)
    nt, b = m.node_tree, bsdf(m)
    uv, im, ge, mx = (nt.nodes.new("ShaderNode" + x) for x in ("UVMap", "TexImage", "NewGeometry", "Mix"))
    uv.uv_map, mx.data_type = "UV", "RGBA"
    im.image, im.interpolation = bpy.data.images.load(os.path.join(HERE, "prani_textury", soubor), check_existing=True), "Smart"
    im.extension = "EXTEND"
    A_, B_ = [i for i in mx.inputs if i.type == "RGBA"][:2]
    B_.default_value = srgb("#EFE6D0")
    nt.links.new(uv.outputs[0], im.inputs[0]), nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]), nt.links.new(im.outputs[0], A_)
    v = next(o for o in mx.outputs if o.type == "RGBA")
    nt.links.new(v, b.inputs["Base Color"])
    if em:
        nt.links.new(v, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em
    if relief:
        povrch(m, 90, barva=0, relief=relief)
    return m


MIRY = {}                                                      # postava → výška boků, kotníku, svěšeného zápěstí a jeho vzdálenost od osy (doplní scéna)


def stoj(q, x, y, yaw, **kw):
    """Stojí na zemi, ruce podél těla."""
    h, kot, rz, rs = MIRY[q]
    b = lambda *p: tuple(tel(x, y, yaw, p))
    n = lambda v: tuple(Rz(yaw) @ V(v))
    d = dict(hip=(x, y, h), yaw=yaw, pitch=0, bend=3, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(rs, -.06, rz), R=b(-rs, -.06, rz), Ld=(0, 0, -1), Rd=(0, 0, -1), Lpole=n((.45, .75, -.45)), Rpole=n((-.45, .75, -.45)),
             pest=(24, 24), fL=(*b(.125, -.02, kot), yaw + 9, 0), fR=(*b(-.125, .02, kot), yaw - 9, 0), kolena=n((0, -1, .1)))
    d.update(kw)
    return d


def jdi(q, d, draha, delka=.95, opora=.62, zdvih=.05, houp=.015, mach=.16, sire=.11, **kw):
    """Chůze a běh s chodidly pevně na zemi: d = ušlá dráha, draha(d) → (x, y, yaw), delka = délka dvojkroku."""
    x, y, yaw = draha(d)
    kot = MIRY[q][1]
    o = stoj(q, x, y, yaw)
    for s, sg, f0 in (("L", 1, 0.), ("R", -1, .5)):
        c = d / delka + f0
        n = math.floor(c)
        u = c - n

        def misto(n):
            a, b, w = draha((n - f0 + opora / 2) * delka)
            return V(tel(a, b, w, (sg * sire, 0, 0))), w
        a, w = misto(n)
        z = pt = 0
        if u > opora:
            b, w2 = misto(n + 1)
            v = (u - opora) / (1 - opora)
            a, w, z = a.lerp(b, ease(v)), w + (w2 - w) * v, zdvih * math.sin(math.pi * v)
            pt = (34 * math.sin(math.pi * min(1, v * 1.4)) if v < .7 else 0) - 14 * math.sin(math.pi * max(0, v - .5) * 2) * (v > .5)
        o["f" + s] = (a.x, a.y, kot + z, w + sg * 7, pt)
        m = math.sin(2 * math.pi * (d / delka + f0 - .06))
        o[s] = tuple(tel(x, y, yaw, (sg * MIRY[q][3], -.08 + mach * m, MIRY[q][2] + .10 * mach * abs(m))))
    o["hip"] = (x, y, MIRY[q][0] - .025 - houp * math.cos(4 * math.pi * (d / delka)))
    o.update({n: (v(o[n]) if callable(v) else v) for n, v in kw.items()})
    return o


class Bambule:
    """Špička čepice se za hlavou opožďuje: posun v prostoru hlavy podle vah ze skupiny „konec“."""
    def __init__(self, o):
        self.o = o
        g = o.vertex_groups["konec"].index
        self.v = np.array([tuple(v.co) for v in o.data.vertices])
        self.w = np.array([next((e.weight for e in v.groups if e.group == g), 0) for v in o.data.vertices])
        self.q = V(self.v[self.w > .97].mean(0))

    def set(self, d):
        d = np.array(d)
        d *= min(1, .11 / max(1e-6, np.linalg.norm(d)))
        self.o.data.vertices.foreach_set("co", (self.v + self.w[:, None] * d).ravel())
        self.o.data.update()


class Vlocky:
    """Osmistěny v jedné síti."""
    def __init__(self, n, m):
        self.t = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
        pl_ = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
        self.me = bpy.data.meshes.new("Vlocky")
        self.me.from_pydata([(0, 0, 0)] * (6 * n), [], [[i + 6 * a for i in q] for a in range(n) for q in pl_])
        self.me.materials.append(m)
        o = bpy.data.objects.new("Vlocky", self.me)
        sc.collection.objects.link(o)
        o.visible_shadow = o.visible_diffuse = False

    def set(self, P, r_):
        self.me.vertices.foreach_set("co", (P[:, None] + self.t[None] * r_[:, None, None]).ravel())
        self.me.update()


def dozniva(t, t0, a, f, tl):
    return a * math.exp(-tl * (t - t0)) * math.sin(2 * math.pi * f * (t - t0)) if t > t0 else 0.


def oblouk(t, t0, t1, a, b):
    """Let vrženého předmětu: z a do b za dobu t1−t0 s tíhovým zrychlením."""
    a, b, T_, u = V(a), V(b), t1 - t0, t - t0
    v0 = (b - a) / T_
    v0.z += .5 * 9.81 * T_
    return a + v0 * u - V((0, 0, .5 * 9.81 * u * u))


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


def kaustiky(jm, barva):
    """08 kaustiky: bodové světlo s vlnitou mřížkou (jako přes vodu nebo sklo); vrací světlo a vstup, který mřížkou hýbe."""
    o = lampa(jm, "POINT", (0, 0, 0), (0, 0, 0), 0, barva, shadow_soft_size=.012)
    o.data.use_nodes = True
    nt = o.data.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    tc, su, ad, vo, mr = nt.nodes.new("ShaderNodeTexCoord"), uzel(nt, "ShaderNodeTexNoise", Scale=2.2, Detail=1.), nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeMapRange")
    vo.voronoi_dimensions, vo.feature = "4D", "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 3.4
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0., .16, 3.4, .22
    nt.links.new(tc.outputs["Normal"], su.inputs["Vector"]), nt.links.new(tc.outputs["Normal"], ad.inputs[0]), nt.links.new(su.outputs["Color"], ad.inputs[1])
    nt.links.new(ad.outputs[0], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], mr.inputs[0]), nt.links.new(mr.outputs[0], em.inputs["Strength"])
    return o, vo.inputs["W"]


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
FPS, KONEC = 24, 60.0


def tel(x, y, yaw, p):
    """Bod v prostoru těla (vpravo/vlevo, dopředu záporně, výška) → svět."""
    q = Rz(yaw) @ V((p[0], p[1], 0))
    return V((x + q.x, y + q.y, p[2]))


def mrk(t, *kdy):
    return max([0.] + [puls(t, a, .06, .04, .08) for a in kdy])


def smes(a, b, w):
    """Plynulý přechod mezi dvěma pózami (slovníky čísel a trojic)."""
    m = lambda p, q: tuple(m(x, y) for x, y in zip(p, q)) if hasattr(q, "__len__") else p * (1 - w) + q * w
    return {n: m(a[n], b[n]) if n in a else b[n] for n in b}


def renderuj(nastav, part, parts):
    """Vyrenderuje každý parts-tý snímek od part; hotové snímky přeskočí."""
    out = os.environ["POSTEL_OUT"]
    os.makedirs(out + "/snimky", exist_ok=True)
    r.resolution_percentage = int(os.environ.get("SCALE", 60))
    sc.cycles.samples = int(os.environ.get("SPP", sc.cycles.samples))
    st = os.environ.get("ST")
    cas = [float(x) for x in st.split(",")] if st else [f / FPS for f in range(int(KONEC * FPS))]
    jen = os.environ.get("JEN")                                # soubor s čísly chybějících snímků: práce se po přerušení rozdělí rovnoměrně
    for i, t in ([(int(i), int(i) / FPS) for i in open(jen).read().split()] if jen else list(enumerate(cas)))[part::parts]:
        r.filepath = f"{out}/st_{t:06.2f}.png" if st else f"{out}/snimky/{i:04d}.png"
        if st or not os.path.exists(r.filepath):
            nastav(t)
            bpy.context.view_layer.update()
            bpy.ops.render.render(write_still=True)
