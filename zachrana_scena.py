"""Režie filmu „Zachránil ho dvakrát“ (volně podle skutečného příběhu psa Tamy).
POSTEL_OUT=zachrana_out SCALE=56 SPP=4 blender -b --factory-startup -P zachrana_scena.py -- <díl> <dílů>      (ST=1.2,5.0 → jen tyto časy)
Dělené obrazy se ukládají jako dva snímky NNNN_a.png (nahoře) a NNNN_b.png (dole), složí je zachrana_titulky.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zachrana_svet import *          # noqa: F401,F403
import zachrana_kocka
import zachrana_muz
from zachrana_cas import KONEC, TITULKY, ZABERY, zaber          # noqa: F401

sin, cos, pi = math.sin, math.cos, math.pi
with bpy.data.libraries.load(SVET_B) as (a_, b_):
    b_.collections, b_.materials, b_.node_groups = list(a_.collections), list(a_.materials), list(a_.node_groups)
for c_ in b_.collections:
    sc.collection.children.link(c_)
    KOL[c_.name[2:]] = c_
MLHA, MT = bpy.data.node_groups["ZMlha"], bpy.data.materials
for n_ in ("Blok", "Prach"):
    for o_ in [q for q in bpy.data.objects if q.name.startswith(n_)]:
        KOL["lavina"].objects.unlink(o_)                       # šablony zůstanou jen v paměti
        o_.use_fake_user = True

# ============================================================================ postavy
AM = 1.30                                                      # Arny ve filmu: velký kocour
Kocka = zachrana_kocka.Kocka
A = Kocka()
KOTATA = [Kocka(f"kote{i}") for i in range(4)]
SOCHA = Kocka("socha")
SOCHA.body.data = SOCHA.body.data.copy()
for i_, m_ in enumerate(SOCHA.body.data.materials):
    if m_.name != "KocSnura":
        SOCHA.body.data.materials[i_] = MT["Z_bronz"]
MuzH = zachrana_muz.tridy()
PAN = MuzH("pan", cepice="Slamak", barva="#D9B36A")
M2 = MuzH("m2", kabat="#8A5A2B", sala="#3F5A3A", kalhoty="#4A3B30", cepice="Kulich", barva="#8B929B", palcaky="#8E959E", vousy=False, tvar={"Nos": .7, "Hubeny": .5})
M3 = MuzH("m3", kabat="#4F6B3A", sala="#C08A2E", kalhoty="#33363F", cepice="Kulich", barva="#C9A052", vlas=(1.25, 1.1, .9), tvar={"Baculaty": .6})
M4 = MuzH("m4", kabat="#6A3B4E", sala="#9AA0A8", kalhoty="#2F3440", cepice="Beranice", barva="#5C4232", vlas=(2., 2., 2.2), tvar={"Baculaty": .3, "Stary": .7})
TUR = MuzH("tur", kabat="#1FA7A8", pasek="#17888A", sala="#D7D2C8", kalhoty="#2B4C86", boty="#4A3B30", kozich="#5B4A3C", cepice="Kulich", barva="#8D9299", palcaky="#30343C", batoh="#2B2F38", vousy=False)
MUZI = (PAN, M2, M3, M4, TUR)
KLOB = [MuzH.__mro__[0] and bpy.data.objects.new(f"Klobouk{i}", PAN.cepice.data) for i in range(4)]          # volné slamáky (hrany sítě jsou v klidové poloze hlavy)
KL_S = V((0, .006, 1.742))
for i_, o_ in enumerate(KLOB):
    sc.collection.objects.link(o_)
    o_["barva"], o_["snih"] = [float(q) for q in lin("#D9B36A")], 0.
for m_ in MT:
    if m_.name.startswith(("Koc", "Muz")) and m_.use_nodes:
        zamlz(m_)


def klobouk(i, kde, osa=(0, 0, 1), toc=0., snih=0.):
    """Volný slamák: střed krempy, směr špičky, otočení."""
    o = KLOB[i]
    R = V((0, 0, 1)).rotation_difference(V(osa).normalized()).to_matrix() @ Rz(toc)
    o.matrix_world = Matrix.Translation(V(kde)) @ R.to_4x4() @ Matrix.Translation(-KL_S)
    o.hide_render = o.hide_viewport = False
    if o["snih"] != snih:
        o["snih"] = float(snih)
        o.update_tag()


# ============================================================================ 5 světlo a 6 mlha
w_ = bpy.data.worlds.new("Svet")
sc.world = w_
w_.use_nodes = True
_n, _l = w_.node_tree.nodes, w_.node_tree.links
_n.clear()
_tc, _sx, _mr, _mx, _b1, _b2, _lp, _ms, _wo = (_n.new(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix", "ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeOutputWorld"))
_mx.data_type = "RGBA"
_l.new(_tc.outputs["Generated"], _sx.inputs[0]), _l.new(_sx.outputs[2], _mr.inputs[0]), _l.new(_mr.outputs[0], _mx.inputs[0]), _l.new(_mx.outputs[2], _b2.inputs[0])
_nx, _mm = _n.new("ShaderNodeTexNoise"), _n.new("ShaderNodeMapRange")          # mraky: ztmaví a zesvětlí oblohu, vidí je jen kamera
_nx.inputs["Scale"].default_value, _nx.inputs["Detail"].default_value = 3.2, 5
_mp = _n.new("ShaderNodeMapping")
_mp.inputs["Scale"].default_value = (1, 1, 2.6)
_l.new(_tc.outputs["Generated"], _mp.inputs[0]), _l.new(_mp.outputs[0], _nx.inputs["Vector"]), _l.new(_nx.outputs[0], _mm.inputs[0]), _l.new(_mm.outputs[0], _b2.inputs[1])
_mm.inputs[1].default_value, _mm.inputs[2].default_value = .30, .70
_l.new(_lp.outputs["Is Camera Ray"], _ms.inputs[0]), _l.new(_b1.outputs[0], _ms.inputs[1]), _l.new(_b2.outputs[0], _ms.inputs[2]), _l.new(_ms.outputs[0], _wo.inputs[0])
SL = lampa("Slunce", "SUN", (0, 0, 10), (0, 0, 0), 3., "#FFF3E0")
SV = {n: lampa(n, "AREA", (0, 0, 3), (0, 0, 0), 0, h, shape="DISK", size=s) for n, h, s in (("klic", "#FFFFFF", 1.), ("doplnek", "#FFFFFF", 2.), ("kontura", "#FFFFFF", .8))}
LUC = lampa("Lucerna_svetlo", "POINT", (-.66, .90, 1.38), (0, 0, 0), 0, "#FFB04A", shadow_soft_size=.05)


def smer_slunce(az, vys):
    """Odkud svítí: azimut (0 = zezadu od obzoru +y, 90 = zprava), výška."""
    v = V((sin(rad(az)) * cos(rad(vys)), cos(rad(az)) * cos(rad(vys)), sin(rad(vys))))
    SL.rotation_euler = v.to_track_quat("Z", "Y").to_euler()


NAL = {  # obzor, zenit, od–do výšky; světlo okolí a jeho síla; slunce: barva, síla, měkkost, azimut, výška; mlha: barva, dosah, síla
    "boure": dict(ob=("#B9C8DA", "#8FA3BC", -.02, .55), okoli=("#A9C1E2", .92), sl=("#E8F0FF", 1.55, 24, -140, 52), mlha=("#B4C4D8", 15., .97), mraky=.22),
    "rez": dict(ob=("#B9C8DA", "#93A7C0", -.02, .55), okoli=("#A9C4EC", .84), sl=("#F2F6FF", 1.75, 14, -152, 44), mlha=("#B7C7DB", 16., .96), mraky=.16),
    "slunce": dict(ob=("#4F93E2", "#0A3FA0", -.02, .52), okoli=("#6FA6F2", .72), sl=("#FFF1DC", 4.1, .9, -118, 36), mlha=("#8DB9F0", 420., .70)),
    "stodola": dict(ob=("#120A06", "#120A06", 0, 1), okoli=("#7A5A3A", .10), sl=("#FFFFFF", 0, 1, 0, 45), mlha=("#2A1608", 60., 0.)),
    "tma": dict(ob=("#04070D", "#04070D", 0, 1), okoli=("#2A4C7E", .10), sl=("#FFFFFF", 0, 1, 0, 45), mlha=("#081426", 60., 0.)),
}


def nalada(jm, **kw):
    q = {**NAL[jm], **kw}
    c4 = lambda h: (*lin(h), 1.)
    _mx.inputs[6].default_value, _mx.inputs[7].default_value = c4(q["ob"][0]), c4(q["ob"][1])
    _mr.inputs[1].default_value, _mr.inputs[2].default_value = q["ob"][2], q["ob"][3]
    _b1.inputs[0].default_value, _b1.inputs[1].default_value = c4(q["okoli"][0]), q["okoli"][1]
    SL.data.color, SL.data.energy, SL.data.angle = lin(q["sl"][0]), q["sl"][1], rad(q["sl"][2])
    smer_slunce(q["sl"][3], q["sl"][4])
    _mm.inputs[3].default_value, _mm.inputs[4].default_value = 1 - q.get("mraky", 0), 1 + q.get("mraky", 0) * .6
    MLHA.nodes["svit"].inputs[0].default_value = c4(q["mlha"][0])
    MLHA.nodes["dosah"].inputs[1].default_value, MLHA.nodes["sila"].inputs[1].default_value = q["mlha"][1], q["mlha"][2]


def svit(n, kde, cil, sila, barva, vel=1.):
    o = SV[n]
    o.location = V(kde)
    o.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()
    o.data.energy, o.data.color, o.data.size = sila, lin(barva), vel


# ============================================================================ 7 sněžení, odhazovaný sníh, dech a prach
class Hrudky:
    """Kousky sněhu v jedné síti, každý snímek nové polohy."""
    def __init__(self, jm, n, m, sem=0, stin=True, kulate=False):
        self.n = n
        g = bmesh.new()
        bmesh.ops.create_icosphere(g, subdivisions=1 if kulate else 2, radius=1.)
        P = np.array([tuple(v.co) for v in g.verts])
        Q = [tuple(v.index for v in f.verts) for f in g.faces]
        g.free()
        rn = np.random.default_rng(sem)
        self.T = np.repeat(P[None], n, 0) if kulate else np.stack([(P * (1 + .75 * sum3(P * 1.7 + 9 * i, sem + i))[:, None]) @ np.linalg.qr(rn.normal(size=(3, 3)))[0].T * rn.uniform(.50, 1.15, 3) for i in range(n)])
        k_ = len(P)
        self.o = sit_obj(jm, np.zeros((n * k_, 3)), [tuple(i + a * k_ for i in q) for a in range(n) for q in Q], m)
        self.o.visible_shadow = stin

    def set(self, P=None, r_=None):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is not None:
            self.o.data.vertices.foreach_set("co", (P[:, None] + self.T * r_[:, None, None]).astype(F).ravel())
            self.o.data.update()


class Odhoz:
    """Sníh odletující od tlapek: každé zrnko má svůj čas zrodu, dráhu s tíhou a dopad."""
    def __init__(self, jm, n, sem):
        rn = np.random.default_rng(sem)
        self.H = Hrudky(jm, n, MT["Z_snih"], sem)
        self.n, self.f, self.R = n, rn.random(n), rn.normal(size=(n, 3))
        self.r, self.q = np.clip(rn.lognormal(-4.75, .62, n), .003, .040), rn.random((n, 4))

    def set(self, t=None, zdroj=(0, 0, 0), smer=(0, 1, 0), rych=2.0, zem=0., zivot=.95, rozptyl=.45, vel=1., od=-9, do=99.):
        if t is None:
            return self.H.set()
        u = (t / zivot + self.f) % 1.
        zrod = t - u * zivot
        kolo = np.floor(t / zivot + self.f)
        sum_ = np.modf(np.sin(kolo[:, None] * 12.9898 + self.q * 78.233) * 43758.5453)[0]
        st, vz = np.array(V(smer).normalized()), u * zivot
        v = st * (rych * (.55 + .8 * np.abs(sum_[:, :1]))) + self.R * rozptyl * [1, 1, .5] + np.array([0, 0, 1.]) * (1.0 + 1.5 * np.abs(sum_[:, 1:2])) * (rych / 2.) ** .5
        P = np.array(zdroj) + self.R * [.06, .06, .02] + v * vz[:, None] - np.array([0, 0, 4.905]) * vz[:, None] ** 2
        P[:, 2] = np.maximum(P[:, 2], zem + self.r * .3)
        z = (zrod >= od) & (zrod <= do)
        self.H.set(np.where(z[:, None], P, [0, 0, -50.]), self.r * vel * np.where(z, np.clip(u * 8, .2, 1) * np.clip((1 - u) * 5, 0, 1), 0))


VLO = Hrudky("Vlocky", 1100, MT["Z_vlocka"], stin=False, kulate=True)
VLO_O = VLO.o
_rv = np.random.default_rng(12)
VL_P, VL_R, VL_F = _rv.random((1100, 3)), np.clip(_rv.lognormal(-5.35, .45, 1100), .002, .012), _rv.uniform(0, 6.3, (1100, 2))


def snezi(t, stred=None, box=(5, 6, 4), n=700, vitr=(-1.1, .2, -1.3), vel=1., blizko=.45):
    """Vločky v kvádru kolem středu; které se dostanou k objektivu, zmizí."""
    VLO_O.hide_render = VLO_O.hide_viewport = stred is None
    if stred is None:
        return
    b = np.array(box, float)
    P = (VL_P * b + np.array(vitr) * (t * (1 + .3 * np.sin(VL_F[:, :1])))) % b - b / 2 + np.array(stred)
    P += np.stack((np.sin(t * 2.1 + VL_F[:, 0]), np.sin(t * 1.7 + VL_F[:, 1]), 0 * VL_R), 1) * .05
    d = np.linalg.norm(P - np.array(kam.location), axis=1)
    VLO.set(P, np.where((np.arange(1100) < n) & (d > blizko), VL_R * vel, 0))


def mat_obl(jm, barva, zar):
    u = Uzly(jm)
    tc, le = u.N.new("ShaderNodeTexCoord"), u.N.new("ShaderNodeVectorMath")
    le.operation = "LENGTH"
    u.L.new(tc.outputs["Object"], le.inputs[0])
    oi = u.N.new("ShaderNodeObjectInfo")
    nx = u.N.new("ShaderNodeTexNoise")
    nx.noise_dimensions = "4D"
    nx.inputs["Scale"].default_value, nx.inputs["Detail"].default_value = 1.6, 3
    u.L.new(tc.outputs["Object"], nx.inputs["Vector"])
    u.L.new(u.mat("ADD", u.mat("MULTIPLY", oi.outputs["Random"], 40.), u.at("cas", "OBJECT")["Fac"]), nx.inputs["W"])
    f = u.mat("MULTIPLY", u.krok(le.outputs["Value"], 1., .15), u.krok(nx.outputs[0], .20, .85))
    f = u.mat("MULTIPLY", f, u.at("sila", "OBJECT")["Fac"])
    tr, em, mx = u.N.new("ShaderNodeBsdfTransparent"), u.N.new("ShaderNodeEmission"), u.N.new("ShaderNodeMixShader")
    em.inputs[0].default_value, em.inputs[1].default_value = (*lin(barva), 1), zar
    u.L.new(f, mx.inputs[0]), u.L.new(tr.outputs[0], mx.inputs[1]), u.L.new(em.outputs[0], mx.inputs[2])
    u.L.new(mx.outputs[0], next(n for n in u.N if n.type == "OUTPUT_MATERIAL").inputs[0])
    return u.m


class Oblacky:
    """Měkké obláčky (dech, prach) otočené ke kameře."""
    def __init__(self, jm, n, barva, zar):
        m = mat_obl(jm, barva, zar)
        self.o = []
        for i in range(n):
            o = sit_obj(f"{jm}_{i}", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m)
            o["sila"], o["cas"] = 0., 0.
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.o.append(o)

    def set(self, L=(), t=0.):
        """L = [(místo, velikost, síla)]"""
        for i, o in enumerate(self.o):
            z = i < len(L) and L[i][2] > .004
            o.hide_render = o.hide_viewport = not z
            if z:
                p, v, s = L[i]
                o.location, o.scale = V(p), (v,) * 3
                o.rotation_euler = (V(kam.location) - V(p)).to_track_quat("Z", "Y").to_euler()
                o["sila"], o["cas"] = float(s), float(t * .5)
                o.update_tag()


DECH = Oblacky("Dech", 14, "#E8F2FF", .95)
OD, OD2 = Odhoz("Odhoz", 300, 4), Odhoz("Odhoz2", 110, 7)


def dech(t, usta, smer, per=1.7, sila=.5, vel=.10, od=0.):
    """Obláčky páry od úst v rytmu dechu."""
    L = []
    for i in range(int((t - od) / per) + 1):
        for j in range(4):
            u = t - od - i * per - j * .07
            if 0 < u < 1.3:
                p = V(usta) + V(smer) * (.05 + .34 * (1 - math.exp(-2.4 * u))) + V((0, 0, .07 * u)) + V((sin(i * 7 + j * 2.1), cos(i * 5 + j * 3.3), sin(j * 4.7))) * .035 * u
                L.append((p, vel * (.35 + 1.25 * u), sila * min(1, u * 7) * (1 - u / 1.3) ** 1.5))
    DECH.set(L[-14:], t)


# ============================================================================ pohyby Arnyho (v prostoru těla, hledí k −y)
def hrabe(t, f=3.0, sila=1., pit=.10):
    """Hrabání předními tlapkami střídavě; pit = o kolik níž než stojí se noří."""
    n = {}
    for s, sg, f0 in (("L", 1, 0.), ("R", -1, .5)):
        u = (t * f + f0) % 1
        if u < .40:
            v = u / .40
            y, z, nk = -.135 - .175 * ease(v), .115 * sin(pi * v) - pit * .4, 40 - 85 * v
        else:
            v = (u - .40) / .60
            y, z, nk = -.310 + .175 * v, -pit * (.4 + .75 * sin(pi * v)), -45 + 85 * v
        n["P." + s] = (sg * .043, y, z, nk)
        n["Z." + s] = (sg * .066, .150 + .012 * sg, 0)
    c = 2 * pi * f * t
    return dict(panev=(.004 * sin(c), .025, -.012 + .007 * sin(2 * c)), panev_r=(13, 2.5 * sin(c), 0), hrbet=20 + 2 * sin(2 * c), vrt=3.5 * sin(c), krk=(0, 8, 0), nohy=n, ocas=(66 + 5 * sin(c), -5), ocas_b=(10 * sin(c * .5), 3 * sin(c * .5 - .6)), usi=(22 + 5 * sin(c), 2), prim=.35)


def bezi(d, delka=1.05, **kw):
    """Cval podle uběhnuté dráhy."""
    c = d / delka
    n = {}
    for z, sg, f0, yf, yb, h in (("P.L", 1, 0., -.35, .02, .12), ("P.R", -1, .13, -.35, .02, .12), ("Z.L", 1, .55, -.06, .36, .10), ("Z.R", -1, .66, -.06, .36, .10)):
        u = (c + f0) % 1
        if u < .40:
            v = u / .40
            q = (yf + (yb - yf) * v, 0., -10 + 45 * v * v)
        else:
            v = (u - .40) / .60
            q = (yb + (yf - yb) * ease(v), h * sin(pi * v), 60 * sin(pi * v) * (1 - v) - 20 * v)
        n[z] = (sg * (.040 if z[0] == "P" else .050), *q)
    a = 2 * pi * c
    return {**dict(pitch=-5 * sin(a + .6), panev=(0, 0, -.018 + .030 * sin(a + 2.2)), hrbet=6 - 20 * cos(a + .5), krk=(0, -4 + 5 * sin(a), 0), hl=(0, 5 * cos(a), 0), nohy=n, ocas=(30 + 12 * sin(a), 6 + 5 * sin(a - .8)), usi=(20 + 8 * sin(a), 3)), **kw}


SKOK = dict(pitch=-14, hrbet=-14, krk=(0, -8, 0), nohy={"P.L": (.045, -.330, .13, -50), "P.R": (-.045, -.300, .10, -50), "Z.L": (.055, .330, .02, 60), "Z.R": (-.055, .300, .0, 60)}, ocas=(40, 8), usi=(18, 4), tlama=.6)
SED = dict(panev=(0, -.030, -.128), panev_r=(-46, 0, 0), hrbet=36, krk=(0, -6, 0), nohy={"P.L": (.040, -.110, 0), "P.R": (-.040, -.110, 0), "Z.L": (.078, -.020, 0), "Z.R": (-.078, -.020, 0)}, narty={"Z.L": -62, "Z.R": -62}, ocas=(-34, 3), ocas_b=(55, 24))
STOJI = dict(ocas=(60, 14), ocas_b=(4, 3))


def vlast(K, **kw):
    """Vlastnosti srsti a očí (snih, zornice, lesk, odstín); překreslí se jen při změně."""
    zm = False
    for n, h in kw.items():
        h = [float(q) for q in h] if hasattr(h, "__len__") else float(h)
        if (list(K.body[n]) if hasattr(h, "__len__") and n in K.body else K.body.get(n)) != h:
            K.body[n] = h
            zm = True
    if zm:
        K.body.update_tag()


# ============================================================================ muži: obecné natočení těla
def natoc(hlava, cil):
    """Úhly těla (yaw, pitch, roll), když osa těla míří k hlavě a hruď k cíli."""
    Z = V(hlava).normalized()
    Y = -(V(cil) - Z * V(cil).dot(Z)).normalized()
    X = Y.cross(Z)
    R = Matrix((X, Y, Z)).transposed()
    b = math.asin(max(-1, min(1, R[2][1])))
    return dict(yaw=math.degrees(math.atan2(-R[0][1], R[1][1])), pitch=math.degrees(b), roll=math.degrees(math.atan2(-R[2][0], R[2][2])))


def schovej_vse():
    for K in (A, SOCHA, *KOTATA):
        K.poza(videt=False)
    for m in MUZI:
        m.poza(videt=False)
    for o in KLOB:
        o.hide_render = o.hide_viewport = True
    OD.set(), OD2.set(), DECH.set(), snezi(0)
    LAV.set()
    LUC.data.energy = 0
    stin()
    for o in SV.values():
        o.data.energy = 0


CLO = np.linspace(-90, 90, 181)
CLONA = sit_obj("Clona", np.concatenate((np.stack((CLO, np.full(181, 12.), 1.1 * sum3(xy(CLO, 0 * CLO, 7.), 81) + .5 * sum3(xy(CLO, 0 * CLO, 2.2), 82)), 1), np.stack((CLO, np.full(181, 12.), np.full(181, 60.)), 1))), [(i, i + 1, i + 182, i + 181) for i in range(180)], MT["Z_kura"])
CLONA.visible_camera = CLONA.visible_diffuse = CLONA.visible_glossy = False


def stin(y=None):
    """Modrý stín hory v popředí: všechno blíž než y je ve stínu."""
    CLONA.hide_render = CLONA.hide_viewport = y is None
    if y is not None:
        v = SL.matrix_basis.to_3x3() @ V((0, 0, 1))
        s_ = 1 if v.y > 0 else -1                              # slunce zezadu: clona visí shora; zepředu: stojí za kamerou
        CLONA.scale.z, CLONA.location.y = s_, 0 if s_ > 0 else -26
        CLONA.location.z = (12 * s_ - 2 * (s_ < 0) - y) * s_ * v.z / max(abs(v.y), .05)


class Lavina:
    """Čelo laviny: valící se kusy sněhu a za nimi stoupající oblak prachu."""
    def __init__(self, n=560, m=64):
        self.R = np.random.default_rng(77).random((n + m, 8))
        self.o, self.n, self.v = [], n, True
        for i in range(n + m):
            o = bpy.data.objects.new(f"Lav{i}", bpy.data.objects[f"Blok{i % 8}" if i < n else f"Prach{i % 4}"].data)
            sc.collection.objects.link(o)
            o.rotation_mode = "QUATERNION"
            if i >= n:
                o["sila"] = 1.
                o.visible_shadow = False
            self.o.append(o)
        self.set()

    def set(self, t=None, celo=30., rych=17., sire=20., zem=vy_udoli, vys=5.5, mer=1., prach=1., pred=1.6):
        """Čelo jede k −y; kusy se kutálí, čím menší, tím víc poskakují před čelem."""
        if t is None:
            if self.v:
                for o in self.o:
                    o.hide_render = o.hide_viewport = True
            self.v = False
            return
        self.v = True
        R, n = self.R, self.n
        r_ = (.05 + .46 * R[:, 4] ** 3.2) * mer
        za = R[:, 1] ** 1.5 * 9. - pred * R[:, 3] ** 2 * (1 - R[:, 4] ** .5)
        x = (R[:, 0] - .5) * sire
        r_[n:] = (.75 + 1.25 * R[n:, 4]) * mer * vys / 4.5
        za[n:] = .5 + 8.5 * R[n:, 1]
        y = celo - rych * t * (1 + .10 * (R[:, 2] - .5)) + za + .9 * np.sin(x * .55 + 2) + .5 * np.sin(x * 1.7)
        g = zem(x, y)
        h = np.abs(np.sin(t * (3 + 3.5 * R[:, 5]) + R[:, 6] * 6.3)) * (.35 + 1.7 * R[:, 3]) * (.3 + .7 * np.clip(1 - r_ / (.5 * mer), 0, 1))
        z_ = g + r_ * .45 + h + np.clip(za, 0, 9) * .30 * vys / 4.5
        z_[n:] = g[n:] + r_[n:] * .35 + vys * (1 - np.exp(-za[n:] / 2.6)) * R[n:, 3] ** .7
        for i, o in enumerate(self.o):
            o.hide_render = o.hide_viewport = i >= n and (i - n) / (len(self.o) - n) >= prach
            o.location, o.scale = (x[i], y[i], z_[i]), (r_[i],) * 3
            q = R[i]
            uhel = min(9., rych * .7 / max(r_[i], .05)) * t if i < n else .5 * t
            o.rotation_quaternion = Quaternion(V((-1, .5 * (q[5] - .5), .5 * (q[6] - .5))).normalized(), -uhel + q[2] * 6.3) @ Quaternion(V((q[7] - .5, q[5] - .5, q[6] - .5)).normalized(), q[3] * 6.3)


LAV = Lavina()


def zapni(*jm):
    for j, c in KOL.items():
        c.hide_render = c.hide_viewport = j not in jm


from zachrana_zabery import zabery          # noqa: E402

Z_ = zabery(globals())
SPP = int(os.environ.get("SPP", 4))
PUL = {"pul1": (1080, 800, 840), "pul2": (1080, 800, 840)}          # šířka, výška horního a dolního obrazu


def nastav(t, cast=0):
    """Připraví snímek; cast = 0 horní nebo celý obraz, 1 dolní obraz."""
    n, u, d = zaber(t)
    schovej_vse()
    pr = n in ("rada2", "lavina1", "lavina2", "lavina3")       # poloprůhledný prach: víc vzorků a čištění podkladů
    sc.cycles.samples, sc.cycles.denoising_prefilter = SPP * (3 if pr else 1), "ACCURATE" if pr else "NONE"
    r.resolution_x, r.resolution_y = (PUL[n][0], PUL[n][1 + cast]) if n in PUL else (1080, 1920)
    (Z_[n + "ab"[cast]] if n in PUL else Z_[n])(t, u, d)


def vykresli(part, parts):
    out = os.environ["POSTEL_OUT"]
    os.makedirs(out + "/snimky", exist_ok=True)
    r.resolution_percentage = int(os.environ.get("SCALE", 56))
    st = os.environ.get("ST")
    cas = [float(x) for x in st.split(",")] if st else [f / FPS for f in range(round(KONEC * FPS))]
    for i, t in list(enumerate(cas))[part::parts]:
        for c in ((0, 1) if zaber(t)[0] in PUL else (0,)):
            pr = "_" + "ab"[c] if zaber(t)[0] in PUL else ""
            r.filepath = f"{out}/st_{t:06.2f}{pr}.png" if st else f"{out}/snimky/{i:04d}{pr}.png"
            if st or not os.path.exists(r.filepath):
                nastav(t, c)
                bpy.context.view_layer.update()
                bpy.ops.render.render(write_still=True)


sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 3, 24
kam.data.sensor_fit = "VERTICAL"
if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2:
    vykresli(*(int(x) for x in sys.argv[sys.argv.index("--") + 1:][:2]))
