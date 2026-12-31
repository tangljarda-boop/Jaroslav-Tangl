"""
Herci filmu „Bokem na Ještěd“: tři auta s kostrou a posádkou. Zimní bundy a závodní helmy ladí s autem
(E36 zelená s bronzem, Miata růžová s fialovou a tyrkysovou, taxík žlutý s černou šachovnicí), pásy, sníh od kol, kouř, stopy, kapr v kbelíku.
Souřadnice posádky jsou v prostoru auta (metry, jede se k −Y, řidič na +X).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drift_svet import *         # noqa: E402,F403

import mimika                    # noqa: E402
from drift_cas import HLASY, KONEC, SLOVA, VETY, ZAC          # noqa: E402
from kapr import Kapr            # noqa: E402
from stavba_herci import Pepa as _Pepa                  # noqa: E402
from mathutils.bvhtree import BVHTree                   # noqa: E402

O, HERE, FPS, I4 = bpy.data.objects, os.path.dirname(os.path.abspath(__file__)), 24, Matrix.Identity(4)
LIDE, PRIL = {}, {}                                            # postava → její objekty; postava → [(objekt, kost, posun)] helma a pásy


def kolekce(N):
    with bpy.data.libraries.load(f"{HERE}/postavy/{N.lower()}/{N.lower()}.blend") as (a, b):
        b.collections = [N]
    sc.collection.children.link(b.collections[0])
    return list(b.collections[0].objects)


def prebarvi(oo, barvy, pryc=(), jen_hlava=False):
    """Oblečení v barvě auta (vlastní kopie materiálu); pryc = části, které zmizí (čepice pod helmou, kachničky)."""
    for o in oo:
        if o.type != "MESH":
            continue
        ids = [i for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0] in pryc]
        if ids:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ids and (not jen_hlava or f.calc_center_median().z > jen_hlava)], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
        for i, m in enumerate(o.data.materials):
            h = m and barvy.get(m.name.split(".")[0])
            if h:
                n = o.data.materials[i] = m.copy()
                bsdf(n).inputs["Base Color"].default_value = srgb(h)


def helma(jm, c, R, bok, celo, barva, pruh, lem, okraj=.0):
    """Otevřená závodní helma s kšiltem: střed, poloosy, spodní okraj a výška průzoru (z v klidu kostry). Velikost se dopočítá, aby hlava seděla těsně a nikde nekoukala."""
    hl = [v.co for o in LIDE[q_] if "obrys" not in o.name for v in o.data.vertices if v.co.z > c[2] - .25 * R[2] and not (v.co.y < c[1] - .42 * R[1] and v.co.z < celo) and abs(v.co.x) < R[0] * 1.3]
    tes = max(math.sqrt(sum(((p[i] - c[i]) / R[i]) ** 2 for i in range(3))) for p in hl) + .025
    R = tuple(r_ * tes for r_ in R)
    m0, m1, m2, m3 = mat(jm + "_h0", barva, .22), mat(jm + "_h1", pruh, .25), mat(jm + "_h2", lem, .4), mat("helma_vnitrek", "#34384A", .9)
    n, k_, o = 20, 10, Obj(jm + "_helma")
    b = lambda i, j, q=1.: V((c[0] + q * R[0] * math.cos(2 * math.pi * i / n + math.pi / n) * math.sin(math.pi * j / k_), c[1] + q * R[1] * math.sin(2 * math.pi * i / n + math.pi / n) * math.sin(math.pi * j / k_), c[2] + q * R[2] * math.cos(math.pi * j / k_)))
    st = {(i, j): (b(i, j) + b(i, j + 1) + b(i + 1, j + 1) + b(i + 1, j)) / 4 for i in range(n) for j in range(k_)}
    je = {ij for ij, s in st.items() if not (s.z < bok or (s.y < c[1] - .42 * R[1] and s.z < celo))}
    for i in range(n):
        for j in range(k_):
            if (i, j) not in je:
                continue
            s, q = st[i, j], [b(i, j), b(i, j + 1), b(i + 1, j + 1), b(i + 1, j)]
            for di, dj, u, v in ((-1, 0, 0, 1), (0, 1, 1, 2), (1, 0, 2, 3)):          # polstrovaný okraj: skořápka má tloušťku a doléhá k obličeji
                if ((i + di) % n, j + dj) not in je:
                    o.poly([q[u], q[v], q[v].lerp(V(c), .15), q[u].lerp(V(c), .15)], m3), o.poly([q[u], q[u].lerp(V(c), .15), q[v].lerp(V(c), .15), q[v]], m3)
            q = [V(p) for p in ((q[1], q[2], q[3]) if j == 0 else q[:1] + q[1:])]
            stred = abs(s.x - c[0]) < R[0] * .30
            sach = lem == "sach"
            o.poly(q, m1 if stred else m2 if (not sach and abs(s.x - c[0]) < R[0] * .52) else m0)
            o.poly([c0 + (V(c) - c0) * .15 for c0 in q][::-1], m3)
    HL = sklo(jm + "_hledi", okraj="#7FD8FF", sila=.35)        # odklopené kouřové hledí na čele a lem průzoru
    p = lambda a, u, q_: V((c[0] + R[0] * q_ * math.sin(a), c[1] - R[1] * q_ * math.cos(a) * math.cos(u), c[2] + R[2] * q_ * math.sin(u)))
    u0 = math.asin(max(-.9, min(.9, (celo - c[2]) / R[2])))
    for i in range(6):                                         # hledí i kšilt končí u spánků a leží na skořápce
        a0, a1 = rad(-54 + 18 * i), rad(-36 + 18 * i)
        for u, u2, q0, q1 in ((u0 + .02, u0 + .30, 1.055, 1.045), (u0 + .30, u0 + .54, 1.045, 1.03)):
            o.poly([p(a0, u, q0), p(a1, u, q0), p(a1, u2, q1), p(a0, u2, q1)], HL)
        o.poly([p(a0, u0 - .03, 1.09), p(a1, u0 - .03, 1.09), p(a1, u0 + .07, 1.045), p(a0, u0 + .07, 1.045)], m1)
    for sg in (-1, 1):                                         # vysílačka na uchu
        o.cyl((c[0] + sg * R[0] * .92, c[1] + .02, c[2] - R[2] * .30), (c[0] + sg * R[0] * 1.03, c[1] + .02, c[2] - R[2] * .30), .046, .038, m2, 10)
    o = o.done()
    obrys(o, .005)
    return o


def pasy(q, jm, barva, zn, zd, x0, sirka=.036):
    """Čtyřbodový pás přes hrudník: body se položí na bundu z klidové polohy těla."""
    me = q.body.data
    zdroje = [q.body] + [o for o in LIDE[q] if o.name.startswith("Pepamodl_bunda")]
    st = []
    for s in zdroje:
        st.append(BVHTree.FromPolygons([v.co[:] for v in s.data.vertices], [p.vertices[:] for p in s.data.polygons]))

    def povrch_(x, z, y0=-1., d=1.):
        y = [h[0].y for b in st if (h := b.ray_cast(V((x, y0, z)), V((0, d, 0))))[0]]
        return (min(y) if d > 0 else max(y)) if y else 0.
    m, o = mat(jm + "_pas", barva, .7), Obj(jm + "_pasy")
    for sg in (-1, 1):
        B = []
        for i in range(8):
            u = i / 7
            x, z = sg * (x0 * (1 - u) + .018 * u), zn * (1 - u) + zd * u
            B.append(V((x, povrch_(x, z) - .014, z)))
        B = [V((sg * x0, B[0].y + .10, zn + .055)), *B]
        for a, b in zip(B, B[1:]):
            d = V((sirka / 2, 0, 0))
            o.poly([a - d, b - d, b + d, a + d], m), o.poly([a + d, b + d, b - d, a - d], m)
    y = povrch_(0, zd) - .03
    o.box((0, y, zd), (.075, .022, .075), KOV_, ry=45).cyl((0, y - .02, zd), (0, y, zd), .020, .020, CRV, 8)
    return o.done()


def clovek(N, dite=False, miry=None):
    oo = kolekce(N)
    for o in oo:
        if o.type == "MESH" and o.name == N:
            sesij(o)
    q = Muz(N)
    LIDE[q], q.sire = [o for o in oo if o.type == "MESH"], .085 if dite else .115
    return q


class Pepa(_Pepa):
    """Pepa v zimní bundě a rukavicích; bez kulicha, místo něj závodní helma."""
    def __init__(self):
        super().__init__()
        sesij(self.body)


ZEL, BRZ, KRE, RUZ_, FIA, TYR, ZLT, CRN = "#0F5A38", "#C08A45", "#F2E6CF", "#FF6FB5", "#5A2BA8", "#38D8E6", "#FFC21A", "#15161C"
J, M, K = clovek("Jaramod"), clovek("Marmodl_kabat"), clovek("Kubmod_bus", True)
prebarvi(LIDE[J], {"jara_kabat": ZEL, "jara_vinova": BRZ, "jara_velbloudi": KRE, "jara_kalhoty": "#20262E", "jara_nos": "#E88F78"})
prebarvi(LIDE[J], {}, ("jara_vinova", "jara_velbloudi"), 1.70)
prebarvi(LIDE[M], {"svetr_marmodl_kabat": RUZ_, "kabat_rukavice": FIA, "sala_zelena": TYR, "zena_dzinsy": "#3A2A66", "kabat_boty": "#2A1D4A"})
prebarvi(LIDE[M], {}, ("kabat_kozich",), 1.55)
prebarvi(LIDE[K], {"kuba_bunda": "#17784A", "kuba_bunda_tm": BRZ, "svetr_kubmod_bus": ZEL, "kuba_kachnicky": "#26303C", "kubmod_bus_backory": "#3A2A1E"}, ("kachna_zluta", "kachna_zobak", "kachna_oko"))
P = Pepa()
LIDE[P] = P.casti
prebarvi(LIDE[P], {"vesta_oranz": ZLT, "vesta_odraz": CRN, "pepa_rukavice": CRN, "dziny": "#23262F"}, ("cepice_cerna", "cepice_lem", "pepa_helma", "pepa_helma_tm"))
nacti("Arnymod")
A = Kocour()
A_VES = [o for o in kolekce("Arny_letec") if o.name.startswith(("Arny_vesta", "Arny_sala"))]
for o_ in O:
    if o_.name.startswith("Arny_bryle"):
        o_.hide_render = o_.hide_viewport = True
prebarvi(A_VES, {"vesta_oranz": RUZ_, "vesta_odraz": TYR, "arny_bila_sala": FIA})
for o_ in A_VES:
    o_.parent, o_.modifiers["Armature"].object = A.arm, A.arm
LIDE[A] = [A.body, A.face, *A_VES]
nacti("Kapr")
KAPR = Kapr()
for n_ in ("Taska", "Taska_ucha", "Cepicka"):
    O[n_].hide_render = O[n_].hide_viewport = True
O["Kapr"].visible_shadow = True
SET = {J: ("J", (0, .012, 1.755), (.180, .200, .205), 1.565, 1.805, ZEL, BRZ, KRE), M: ("M", (0, .022, 1.605), (.172, .185, .185), 1.495, 1.668, RUZ_, TYR, FIA),
       K: ("K", (0, .006, 1.045), (.175, .200, .185), .915, 1.092, ZEL, BRZ, KRE), P: ("P", (0, .008, 1.700), (.172, .175, .205), 1.535, 1.735, ZLT, CRN, "#F6F3EA")}
prebarvi([K.body], {}, ("kubmod_bus_vlasy", "kubmod_bus_vlasy_sv"), 1.10)      # rozcuch by koukal skrz helmu, ofina zůstane
for q_, (jm_, *a_) in SET.items():
    PRIL[q_] = [(helma(jm_, *a_), "head")]
for q_, a_ in ((J, ("J", CRV_ := "#E23B3B", 1.40, 1.06, .095)), (M, ("M", TYR, 1.30, 1.00, .080)), (K, ("K", CRV_, .80, .60, .055, .028)), (P, ("P", CRV_, 1.36, 1.00, .090))):
    PRIL[q_].append((pasy(q_, *a_), "chest"))
# kočičí helma: skořápka vymodelovaná přesně podle hlavy, dva otvory na uši s lemem, mašle zůstává nahoře
_hc, _me = V((0, -.128, .372)), A.body.data
_gr = {x.index: x.name for x in A.body.vertex_groups}
_cast = [max(((e.weight, _gr[e.group]) for e in v.groups), default=(0, ""))[1] for v in _me.vertices]
_hlv = BVHTree.FromPolygons([v.co[:] for v in _me.vertices], [p.vertices[:] for p in _me.polygons if all(_cast[i][:4] not in ("ucho", "masl") for i in p.vertices)])
_smer = lambda a, b, n=20, m=16: V((math.cos(2 * math.pi * a / n) * math.sin(math.pi * b / m), math.sin(2 * math.pi * a / n) * math.sin(math.pi * b / m), math.cos(math.pi * b / m)))


def _pol(d):
    """Vzdálenost skořápky od středu hlavy ve směru d."""
    h = _hlv.ray_cast(_hc + d * .16, -d)
    return min(.128, max(.100, .16 - h[3] if h[0] else .1))


_tab = [[_pol(_smer(i, j)) for i in range(20)] for j in range(11)]
_tab = [[max(_tab[j][i], sum(_tab[jj][(i + e) % 20] for jj in (max(0, j - 1), j, min(10, j + 1)) for e in (-1, 0, 1)) / 9) + .009 for i in range(20)] for j in range(11)]
_na = lambda i, j: _hc + _smer(i, j) * _tab[j][i % 20]


def _skor(d):
    """Totéž s vyhlazením: bod přímo na skořápce ve směru d."""
    b, a = math.acos(max(-1, min(1, d.z))) * 16 / math.pi, math.atan2(d.y, d.x) * 20 / (2 * math.pi) % 20
    i, j = int(a), min(9, int(b))
    u, v = a - i, b - j
    return (_tab[j][i] * (1 - u) + _tab[j][(i + 1) % 20] * u) * (1 - v) + (_tab[j + 1][i] * (1 - u) + _tab[j + 1][(i + 1) % 20] * u) * v


_h, _mr, _mt, _mv = Obj("A_helma"), mat("A_h0", RUZ_, .22), mat("A_h1", TYR, .25), mat("helma_vnitrek", "#34384A", .9)
for i in range(20):
    for j in range(10):
        q_ = [_na(i, j), _na(i, j + 1), _na(i + 1, j + 1), _na(i + 1, j)][(j == 0):]
        s_ = sum(q_, V((0, 0, 0))) / len(q_)
        if not (s_.y < _hc.y - .040 and s_.z < .442) and s_.z > .345:
            _h.poly(q_, _mt if abs(s_.x) < .026 else _mr)
for _s in ("L", "R"):                                          # otvor: kde hrany ucha protínají skořápku, o kus větší tmavá díra a vystouplý lem
    _p = []
    for e in _me.edges:
        a, b = (_me.vertices[i].co - _hc for i in e.vertices)
        if all(_cast[i] == "ucho." + _s for i in e.vertices):
            f_ = [(a.lerp(b, u / 40), a.lerp(b, u / 40).length - _skor(a.lerp(b, u / 40).normalized())) for u in range(41)]
            _p += [p for (p, x), (_, y) in zip(f_, f_[1:]) if x * y <= 0]
    s_ = sum(_p, V((0, 0, 0))) / len(_p)
    n_ = s_.normalized()
    ex = (V((1, 0, 0)) - n_ * n_.x).normalized()
    ey = n_.cross(ex)
    ru = [max((p - s_).dot(ex * math.cos(f) + ey * math.sin(f)) for p in _p) + .008 for f in (2 * math.pi * i / 14 for i in range(14))]
    kr = lambda i, k_, v: (lambda d: _hc + d * (_skor(d) + v))((s_ + (ex * math.cos(2 * math.pi * i / 14) + ey * math.sin(2 * math.pi * i / 14)) * (ru[i % 14] + k_)).normalized())
    for i in range(14):
        _h.poly([_hc + n_ * (_skor(n_) + .002), kr(i, .002, .002), kr(i + 1, .002, .002)], _mv)
        for (k0, v0), (k1, v1) in (((0, .001), (.001, .008)), ((.001, .008), (.007, .008)), ((.007, .008), (.010, 0))):
            _h.poly([kr(i, k0, v0), kr(i, k1, v1), kr(i + 1, k1, v1), kr(i + 1, k0, v0)], _mt)
_h = _h.done()
obrys(_h, .003)
PRIL[A] = [(_h, "head")]
_a = bpy.data.materials
for q_ in (J, M, K, P, A):
    for kb_ in q_.keys[1:]:
        kb_.slider_min, kb_.slider_max = -1, 3
mimika.obliceje((J, M, K), A)

# ============================================================================ pusy podle hlasu
USTA = {c: np.zeros(int(KONEC * FPS) + 3) for c in "KAMJPR"}
for i_, (kdo_, _) in enumerate(VETY):
    a_ = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/L{SLOVA[i_]['soubor']:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    e_ = np.sqrt(np.convolve(a_ ** 2, np.ones(120) / 120, "same"))[::100]
    e_, n0_ = np.minimum(1, e_ / max(np.sort(e_)[int(.9 * len(e_))], 1e-6)), round(ZAC[i_] * FPS)
    m_ = min(len(e_), len(USTA[kdo_]) - n0_)
    USTA[kdo_][n0_:n0_ + m_] = np.maximum(USTA[kdo_][n0_:n0_ + m_], e_[:m_])
usta = lambda t, c: float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))
mrkani = lambda t, posun=0.: mrk(t, *(posun + 2.9 * i + .7 * math.sin(i * 2.3 + posun) for i in range(0, 22)))
sin = lambda t, f, faze=0.: math.sin(t * f + faze)


def w(t, t0, t1=1e9, a=.18, b=.22):
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def tvar(t, c, usm=.5, mluvi=True, **kw):
    """Výraz podle jména herce: u lidí tvary Jarpose, u Pepy a kocoura jejich vlastní."""
    u = usta(t, c) if mluvi else 0.
    if c == "P":
        return {**dict(prekvapeni=.65 * u, radost=usm * (1 - .5 * u), zavrene_oci=mrkani(t, .6)), **kw}
    if c == "A":
        return {**dict(Mnau=.9 * u, Privrene=.42, Mrk=mrkani(t, 1.1)), **kw}
    return {**dict(Usmev=usm * (1 - .45 * u), Udiv=1.7 * u, OboNahoru=.2 + .35 * u, Mrk=mrkani(t, {"M": .9, "J": 1.4, "K": 0}[c])), **kw}


def hraj(q, d, Mat=I4, mer=1., **obl):
    """Ukáže postavu a zapózuje ji v prostoru Mat; mer = zmenšení, aby se vešla do auta."""
    q.M = Mat @ Matrix.Scale(mer, 4)
    for o in LIDE[q]:
        o.hide_render = o.hide_viewport = False
    if q is A:
        W_, kde, yaw = q.M, d.pop("kde", (0, 0, 0)), d.pop("yaw", 0)      # Kocour.poza si q.M přepisuje
        q.poza(kde=(0, 0, 0), yaw=0, **{**d, **obl})
        q.arm.matrix_world = W_ @ T(*kde) @ R4(yaw)
        bpy.context.view_layer.update()
        o, b = PRIL[A][0]
        o.matrix_world = A.arm.matrix_world @ A.P[b].matrix @ A.arm.data.bones[b].matrix_local.inverted()
        o.hide_render = False
        return
    q.arm.matrix_world = q.M
    q.poza(**{**d, **obl})
    for i, (o, b) in enumerate(PRIL[q]):
        o.hide_render = i == 1 and bool(d.get("_bez"))
        o.matrix_world = na_kost(q, b)


na_kost = lambda q, b, off=(0, 0, 0), X=I4: q.M @ T(q.pos[b]) @ q.G[b].to_4x4() @ T(-q.hd[b]) @ T(*off) @ X
hlava_bod = lambda q: (na_kost(q, "head") @ T(0, -.12, {J: 1.70, M: 1.57, K: 1.02, P: 1.62}[q])).translation if q is not A else (A.arm.matrix_world @ A.P["head"].matrix).translation

# ============================================================================ auta
DYM = mat("dr_dym", "#E6ECFF", 1.)                             # sníh a kouř od kol: hranaté obláčky, poloprůsvitné
_nt = DYM.node_tree
_ou, _bs = next(n for n in _nt.nodes if n.type == "OUTPUT_MATERIAL"), bsdf(DYM)
_mi, _tr = _nt.nodes.new("ShaderNodeMixShader"), _nt.nodes.new("ShaderNodeBsdfTransparent")
_mi.inputs[0].default_value = .30
_nt.links.new(_tr.outputs[0], _mi.inputs[1]), _nt.links.new(_bs.outputs[0], _mi.inputs[2]), _nt.links.new(_mi.outputs[0], _ou.inputs[0])
bsdf(DYM).inputs["Emission Color"].default_value, bsdf(DYM).inputs["Emission Strength"].default_value = srgb("#7F93D8"), .16
HRUDY = mat("dr_hrudy", "#F4F8FF", .8, .12)
KUZEL = {N: U.paprsky("Kuzel_" + N, 9., .09, 1.9, c, s) for N, c, s in (("E", "#FFE9B8", .20), ("M", "#FFD9F0", .20), ("T", "#FFD98A", .20))}
for o_ in KUZEL.values():
    o_.hide_render = True
AUTA = {}


class Auto:
    """Auto s kostrou: kola, řízení, náklon, světla, sníh od zadních kol. Matice karoserie zůstává v self.K."""
    def __init__(self, z, N, volant, sed, podlaha, kab, kabina_, mer):
        oo = kolekce(N)
        self.z, self.arm, self.dily = z, next(o for o in oo if o.type == "ARMATURE"), [o for o in oo if o.type in ("MESH", "FONT")]
        self.P, self.R, self.L = self.arm.pose.bones, self.arm["polomer"], self.arm["delka"]
        self.vol, self.sed, self.pod, self.mer = V(volant), sed, podlaha, mer
        self.sx, self.sy, self.sz = self.arm["svetlo"]
        self.kola = {j: self.arm.data.bones["kolo_" + j].head_local.copy() for j in ("PL", "PP", "ZL", "ZP")}
        self.spot = lampa(f"Svetlo_{z}", "SPOT", (0, self.sy - .15, self.sz + .05), (0, self.sy - 9, .30), 1100, {"E": "#FFE6B0", "M": "#FFE2F2", "T": "#FFDFA0"}[z], spot_size=rad(74), spot_blend=.9, shadow_soft_size=.12)
        self.zad = lampa(f"Zadni_{z}", "POINT", (0, self.L / 2 + .35, .62), (0, 9, .6), 0, "#FF2A2A", shadow_soft_size=.2)
        self.kab = lampa(f"Kabina_{z}", "AREA", kab, V(kab) + V((0, .9, .12)), 0, kabina_, size=.42)
        self.kab.visible_glossy = False
        self.sv = [self.spot, self.zad, self.kab]
        if z == "M":                                           # růžové podsvícení
            self.neon = lampa("Podsviceni", "AREA", (0, 0, .30), (0, 0, 0), 0, "#FF3FA8", size=1.5)
            self.neon.data.shape, self.neon.data.size_y = "RECTANGLE", 3.4
            self.sv.append(self.neon)
        for o in self.sv:
            o.parent, o.visible_camera = self.arm, False
        self.kuz = []
        for s in (-1, 1):
            c = KUZEL[z].copy()
            sc.collection.objects.link(c)
            c.parent, c.location = self.arm, (s * abs(self.sx), self.sy - .03, self.sz)
            c.rotation_euler = V((s * .05, -1, -.045)).to_track_quat("-Z", "Y").to_euler()
            self.kuz.append(c)
        self.dym, self.hr = U.Roj("Dym_" + z, 190, DYM, hruby=False), U.Roj("Hrudy_" + z, 260, HRUDY)
        self.dym.o.visible_glossy = False
        q = np.random.default_rng(ord(z))
        self.B1, self.B2 = q.random((190, 6)), q.random((260, 6))
        AUTA[z] = self
        self.videt(False)

    def videt(self, on):
        for o in (*self.dily, *self.sv, *self.kuz):
            o.hide_render = o.hide_viewport = not on
        if not on:
            self.dym.set([], []), self.hr.set([], [])
            self.mrak = [], []

    def toc(self, j, R_):
        if j in self.P:
            q = self.arm.data.bones[j].matrix_local.to_3x3()
            self.P[j].rotation_mode = "QUATERNION"
            self.P[j].rotation_quaternion = (q.transposed() @ R_ @ q).to_quaternion()

    def poza(self, a, dz=0., sviti=1., oci=1., brzda=.25, kuzel=True, neon=1., kabina=0., nahore=0., houpe=0.):
        """a = stav z drift_cas.auto(); oci = vyklopení světel Miaty 0–1 (nebo dvojice pro mrknutí); nahore = zdvih karoserie."""
        self.videt(True)
        self.a = a
        self.W = T(a["x"], a["y"], a["z"] + dz) @ R4(a["yaw"]) @ R4(a["klop"], "X") @ R4(a.get("pricny", 0), "Y")
        self.arm.matrix_world = self.W
        for j in ("PL", "PP", "ZL", "ZP"):
            self.toc("kolo_" + j, Rx(math.degrees(a["s"] * (a["prokluz"] if j[0] == "Z" else 1.) / self.R) % 360))
        for j in ("natoc_L", "natoc_P"):
            self.toc(j, Rz(a["rizeni"]))
        self.toceni = max(-55, min(55, a["rizeni"] * 1.5))
        self.toc("volant", Matrix.Rotation(rad(-self.toceni), 3, V((0, .913, .407))))
        Q = Rx(houpe) @ Ry(a["naklon"])
        self.toc("karoserie", Q)
        o_ = oci if isinstance(oci, tuple) else (oci, oci)
        self.toc("svetlo_L", Rx(-37 * o_[0])), self.toc("svetlo_P", Rx(-37 * o_[1]))
        h = V(self.arm.data.bones["karoserie"].head_local) + V((0, 0, nahore))
        self.P["karoserie"].location = self.arm.data.bones["karoserie"].matrix_local.to_3x3().transposed() @ V((0, 0, nahore))
        self.K = self.W @ T(*h) @ Q.to_4x4() @ T(-h.x, -h.y, -(h.z - nahore))
        ot = sum(o_) / 2 if self.z == "M" else 1.
        self.spot.data.energy, self.zad.data.energy, self.kab.data.energy = 1100 * sviti * ot, 26 * brzda, kabina
        for c, x in zip(self.kuz, (o_[1], o_[0]) if self.z == "M" else (1, 1)):
            c.hide_render = not (kuzel and sviti * x > .5)
        if self.z == "M":
            self.neon.data.energy = 90 * neon

    def sneh(self, f, t, sila=1., kour=1., zem=None):
        """Sníh a kouř od zadních kol: každý obláček se narodil dřív na místě, kde tehdy kolo bylo. f(t) = stav auta."""
        PP, RR_, HP, HR = [], [], [], []
        for n, B, zivot, hruda in ((190, self.B1, 1.35, False), (260, self.B2, .85, True)):
            rate = n / zivot
            for i in range(n):
                te = math.floor(t * rate / n - i / n) * n / rate + i / rate
                u = (t - te) / zivot
                if not 0 <= u < 1:
                    continue
                a = self._st(f, te)
                if a is None or a["sprej"] * sila < B[i, 5] * .9:
                    continue
                j = "ZL" if i % 2 else "ZP"
                q = Rz(a["yaw"])
                v = q @ V((0, -1, 0))
                jed = Rz(a["smer"]) @ V((0, -1, 0)) * a["v"]
                p = V((a["x"], a["y"], a["z"])) + q @ V((self.kola[j].x, self.kola[j].y + .18, .06))
                vv = jed * .30 - v * (1.6 + 3.2 * B[i, 0]) * (1.3 if hruda else .55) + V(((B[i, 1] - .5) * 2.6, (B[i, 2] - .5) * 2.6, 0))
                tt = u * zivot
                if hruda:
                    p = p + vv * tt + V((0, 0, (1.6 + 3.4 * B[i, 3]) * tt - 4.9 * tt * tt))
                    if p.z > a["z"] - .3:
                        HP.append(p), HR.append((.018 + .05 * B[i, 4] ** 2) * (1 - .5 * u))
                else:
                    p = p + vv * (1 - math.exp(-2.4 * tt)) / 2.4 + V((0, 0, .10 + (.55 + .75 * B[i, 3]) * tt))
                    PP.append(p), RR_.append(kour * (.16 + .74 * u ** .6) * (.6 + .6 * B[i, 4]) * min(1, u / .06) * (1 - max(0, (u - .55) / .45) ** 1.5))
        self.mrak = PP, RR_
        self.dym.set([tuple(p) for p in PP], RR_), self.hr.set([tuple(p) for p in HP], HR)

    def ustup(self, blizko=2.2, daleko=6.):
        """Obláčky těsně před kamerou se zmenší, aby nezakryly záběr (volat, až stojí kamera)."""
        PP, RR_ = getattr(self, "mrak", ([], []))
        if PP and not self.dily[0].hide_render:
            P_ = np.array([tuple(p) for p in PP])
            d = np.linalg.norm(P_ - np.array(kam.location), axis=1)
            self.dym.set(P_, np.array(RR_) * np.clip((d - blizko) / (daleko - blizko), 0, 1))

    def _st(self, f, t):
        kl = (id(f), round(t * 60))
        if not hasattr(self, "_c") or self._cid != id(f):
            self._c, self._cid = {}, id(f)
        if kl not in self._c:
            self._c[kl] = f(kl[1] / 60)
        return self._c[kl]


Auto("E", "Auto_e36", (.35, -.331, .825), (.35, .0635, .36), .20, (0, -.52, .90), "#E4FFE9", .77)
Auto("M", "Auto_miata", (.33, -.172, .80), (.33, .2325, .33), .20, (0, -.40, .84), "#FFC8E6", .78)
Auto("T", "Taxi_drift", (.42, -.60, .91), (.42, .02, .50), .30, (0, -.80, 1.20), "#FFD090", .90)


# ============================================================================ sezení v autě
def sedi(q, a, strana=1, vys=0., **kw):
    """Póza v sedačce: strana 1 = řidič (+X), −1 = spolujezdec. Všechny body v metrech auta se přepočtou na míry postavy."""
    m = a.mer * (1.0 if q is not K else 1.06)
    x, y, z = a.sed[0] * strana, a.sed[1], a.sed[2] + vys
    dite = q is K
    d = dict(hip=(x, y + .02, z + (.09 if not dite else .15)), yaw=0, pitch=-14, bend=10, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, pest=(40, 40),
             fL=(x + .09, y - (.66 if not dite else .40), a.pod + (.10 if not dite else .14), 6, -12), fR=(x - .09, y - (.66 if not dite else .40), a.pod + (.10 if not dite else .14), -6, -12), kolena=(0, -.5, 1),
             L=(x + .15, y - .30, z + .22), R=(x - .15, y - .30, z + .22), Ld=(-.2, -1, -.2), Rd=(.2, -1, -.2), Lpole=(.6, .4, -.5), Rpole=(-.6, .4, -.5))
    d.update(kw)
    return prepocti(d, m), m


def prepocti(d, m):
    d = dict(d)
    for n in ("hip", "L", "R", "look"):
        if d.get(n) is not None:
            d[n] = tuple(c / m for c in d[n])
    for n in ("fL", "fR"):
        d[n] = tuple(c / m for c in d[n][:3]) + tuple(d[n][3:])
    return d


def drzi(a, uhel_, sg):
    """Ruka na věnci volantu: zápěstí, směr prstů a dlaně."""
    x, y = math.cos(rad(uhel_)), math.sin(rad(uhel_))
    ven, n = V((x, -.407 * y, .913 * y)), V((0, .913, .407))
    pr = (V((-sg * .30, -.70, .55))).normalized()
    return tuple(a.vol + ven * .185 - pr * .072 + n * .030), tuple(pr), tuple((-ven * .55 - n * .8).normalized())


def ridi(q, a, brzda=0., **kw):
    """Řidič: ruce na volantu jedou s ním; brzda 0–1 = pravá ruka tahá hydraulickou ruční brzdu."""
    d = {}
    for s, sg, z in (("L", 1, 8), ("R", -1, 172)):
        d[s], d[s + "d"], d[s + "p"] = drzi(a, z - a.toceni * .8, sg)
    if brzda > 0:
        y = {"E": -.02, "M": .10, "T": -.36}[a.z]
        p = V((.075, y + .10 * brzda, {"E": .74, "M": .70, "T": .86}[a.z] - .02 * brzda))
        d["R"] = tuple(V(d["R"]).lerp(p + V((.02, .055, -.02)), min(1, brzda * 2.5)))
        d["Rd"], d["Rp"] = tuple(V(d["Rd"]).lerp(V((-.4, -.8, .1)), min(1, brzda * 2.5))), tuple(V(d["Rp"]).lerp(V((-.8, .2, -.3)), min(1, brzda * 2.5)))
    d.update(kw)
    return sedi(q, a, 1, pest=(62, 62), **d)


def v_aute(q, a, d_m, **obl):
    d, m = d_m
    hraj(q, d, a.K, m, **obl)


def arny_v_aute(a, t, strana=-1, **kw):
    """Arny sedí na podsedáku spolujezdce a kouká dopředu."""
    d = dict(kde=(0, 0, 0), yaw=0, akce=("Sed", 60))
    d.update(kw)
    hraj(A, d, a.K @ T(a.sed[0] * strana, a.sed[1] - .02, a.sed[2] + .19), 1.18, **{n: v for n, v in tvar(t, "A").items() if n not in kw})


KBEL = lambda a: a.K @ T(-.42, 0, .445)


def kapr(a, t, **kw):
    """Kapr v kbelíku; v plné jízdě vystrčí hlavu z okénka jako pes."""
    v = min(1, max(0, (a.a["v"] - 4) / 5))
    KAPR.poza(KBEL(a) @ T(-.06 * v, 0, .02 + .10 * v) @ R4(-(38 + 3 * sin(t, 11)) * v, "Y") @ Matrix.Scale(1.38, 4), **{**dict(vys=-.02 + .12 * v, telo=88, hlava=(0, 28, 0), vicko=.12, pusa=.35 + .3 * sin(t, 7), mav=.3 * sin(t, 9)), **kw})


def bez_lidi():
    for q in LIDE:
        for o in LIDE[q]:
            o.hide_render = o.hide_viewport = True
        for o, _ in PRIL[q]:
            o.hide_render = True
    O["Kapr"].hide_render = True


# ============================================================================ stopy ve sněhu: pruh, který roste s autem
class Stopa:
    def __init__(self, jm, B, sirka, m, z=.03):
        n = len(B)
        d = np.gradient(B, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        no = np.stack([-d[:, 1], d[:, 0]], 1)
        q = np.random.default_rng(n)
        w_ = sirka / 2 * (1 + .10 * q.uniform(-1, 1, n))[:, None]
        r_ = [(-1.30, z - .02), (-1.02, z + .16), (-.92, z), (.92, z), (1.02, z + .16), (1.30, z - .02)]
        self.v = np.concatenate([np.concatenate([B + no * w_ * a, np.full((n, 1), h)], 1)[:, None] for a, h in r_], 1)
        self.me, k_ = bpy.data.meshes.new(jm), len(r_)
        self.me.from_pydata([(0, 0, -50)] * (n * k_), [], [[i * k_ + j, i * k_ + j + 1, (i + 1) * k_ + j + 1, (i + 1) * k_ + j] for i in range(n - 1) for j in range(k_ - 1)])
        for x in (SNI, m):
            self.me.materials.append(x)
        self.me.polygons.foreach_set("material_index", [int(j == 2) for _ in range(n - 1) for j in range(k_ - 1)])
        self.o, self.n = bpy.data.objects.new(jm, self.me), n
        sc.collection.objects.link(self.o)

    def set(self, u):
        i = max(0, min(self.n - 1, u * (self.n - 1)))
        v = self.v.copy()
        c = int(i)
        if c < self.n - 1:
            v[c + 1:] = v[c] + (v[c + 1] - v[c]) * (i - c)
        self.o.hide_render = u <= 0
        self.me.vertices.foreach_set("co", v.ravel())
        self.me.update()


STOPA_M = mat("dr_stopa", "#1B2350", .35)
STOPY = {a: Stopa("Stopa_" + a, B + np.array(VRCH), 1.5 if a != "K" else .95, STOPA_M, VYSKA + .02) for a, (B, _) in DC.ROKY.items()}


# ============================================================================ sněžení kolem kamery, výplňové světlo
class Snezeni:
    def __init__(self, n=900):
        m = mat("dr_vlocka", "#FFFFFF", .8, .55)
        m.cycles.emission_sampling = "NONE"
        self.roj, self.B = U.Roj("Snezi", n, m), np.random.default_rng(8).random((n, 6))
        self.roj.o.visible_diffuse = self.roj.o.visible_glossy = False

    def set(self, t, D=20., vel=1.):
        B, kde = self.B, np.array(kam.location)
        c = kde + np.array(kam.matrix_world.to_3x3() @ V((0, 0, -1))) * D * .42
        x = (B[:, 0] * D + .55 * t + .25 * np.sin(t * .9 + B[:, 3] * 40) - c[0]) % D - D / 2 + c[0]
        y = (B[:, 1] * D + .2 * t + .25 * np.sin(t * .8 + B[:, 4] * 40) - c[1]) % D - D / 2 + c[1]
        z = (B[:, 2] * D - .95 * t * (.8 + .5 * B[:, 5]) - c[2]) % D - D / 2 + c[2]
        P_ = np.stack([x, y, z], 1)
        r_ = (.009 + .013 * B[:, 5]) * vel
        r_[np.linalg.norm(P_ - kde, axis=1) < 1.2] = 0
        for a in AUTA.values():                                # v autech nesněží
            if not a.dily[0].hide_render:
                I = np.array(a.W.inverted())
                q = P_ @ I[:3, :3].T + I[:3, 3]
                r_[(np.abs(q[:, 0]) < 1.1) & (np.abs(q[:, 1]) < 2.4) & (q[:, 2] < 1.9) & (q[:, 2] > -.3)] = 0
        self.roj.set(P_, r_)


SNEZI = Snezeni()
VYPLN = [lampa(f"Vypln{i}", "AREA", (0, 0, 3), (0, 0, 0), 0, "#FFE0C4", size=1.2) for i in range(2)]
for o_ in VYPLN:
    o_.visible_camera = o_.visible_glossy = False


def vypln(kde, cil, e, barva="#BFD0FF", size=1.2, i=0):
    o = VYPLN[i]
    o.location, o.data.energy, o.data.size, o.data.color = kde, e, size, srgb(barva)[:3]
    o.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()


for m_ in bpy.data.materials:                                  # mlha na auta a lidi, drobná svítidla svítí jen do oka
    if m_.node_tree and not m_.name.startswith(("dr_", "obrys", "Kuzel", "helma_")) and not m_.name.endswith(("_h0", "_h1", "_h2", "_pas")) and any(n.type == "BSDF_PRINCIPLED" for n in m_.node_tree.nodes) and not any(n.type == "GROUP" for n in m_.node_tree.nodes):
        mlz(m_)
    if m_.name.startswith(("auto_", "taxi_", "drift_", "dr_")):
        m_.cycles.emission_sampling = "NONE"


def uklid():
    """Prázdná scéna; záběr si pak ukáže, co potřebuje."""
    bez_lidi()
    for a in AUTA.values():
        a.videt(False)
    for s in STOPY.values():
        s.set(0)
    for o in VYPLN:
        o.data.energy = 0
    palba(0), jested_blize(1)
    MLHA.nodes["dosah"].inputs[1].default_value = 165.
    kam.data.clip_start = .03


if __name__ == "__main__":                                     # zkouška: auto E|M|T z kabiny a zvenku
    a_ = sys.argv[sys.argv.index("--") + 1:]
    r.resolution_percentage, r.threads = int(os.environ.get("SCALE", 40)), 4
    for z_ in a_[1]:
        uklid()
        a, st = AUTA[z_], DC.auto(125, 11)
        a.poza(st, kabina=22)
        vypln(a.K @ V((-4, -5, 3.2)), a.K @ V((0, 0, .6)), 420, size=2.5), vypln(a.K @ V((4, 5, 3)), a.K @ V((0, 0, .8)), 500, '#8FA8FF', 2.5, 1)
        a.sneh(lambda t: DC.auto(125 + 11 * (t - 5), 11), 5.)
        v_aute({"E": J, "M": M, "T": P}[z_], a, ridi({"E": J, "M": M, "T": P}[z_], a, brzda=1. if z_ == "T" else 0), **tvar(1, {"E": "J", "M": "M", "T": "P"}[z_], .6))
        if z_ == "E":
            v_aute(K, a, sedi(K, a, -1), **tvar(1, "K", .8))
        elif z_ == "M":
            arny_v_aute(a, 5.)
        else:
            kapr(a, 1.)
        for i_, (p, c, f) in enumerate((((0, -1.05, 1.02), (0, .2, .98), 62), ((-2.6, -4.0, 1.5), (0, 0, .7), 48), ((1.9, -.9, 1.35), (.0, .0, .95), 40), ((-4.6, 5.2, 2.0), (0, .6, .7), 46))):
            kamera(a.K @ V(p), a.K @ V(c), f), SNEZI.set(5.)
            r.filepath = f"{a_[0]}_{z_}{i_}.png"
            bpy.ops.render.render(write_still=True)
