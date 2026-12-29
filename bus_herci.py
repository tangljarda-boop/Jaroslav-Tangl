"""
Herci a vozidla filmu „Ujíždí mi autobus!“ na scéně z bus_svet: postavy s mimikou a pusou podle hlasu, vozy s kostrou, světlomety a výfukem,
dech, věci do ruky a společné pohyby (běh, chůze po schodech, sezení v autobuse, řízení).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_svet import *            # noqa: E402,F403
import mimika          # noqa: E402
from stavba_herci import Pepa as _Pepa          # noqa: E402
from bus_cas import *             # noqa: E402,F403

O = bpy.data.objects
I4 = Matrix.Identity(4)
Z4 = lambda m: Matrix.Diagonal((m, m, m, 1))
FPS = 24


# ============================================================================ postavy
def kolekce(N):
    """Načte kolekci ze složky postavy (i opakovaně) a vrátí její objekty."""
    with bpy.data.libraries.load(f"{HERE}/postavy/{N.lower()}/{N.lower()}.blend") as (a, b):
        b.collections = [N]
    sc.collection.children.link(b.collections[0])
    return list(b.collections[0].objects)


LIDE = {}


def clovek(N, dite=False, miry=None, pripona="", barvy=()):
    """Postava s kostrou; pripona + barvy = přebarvený spolužák ze stejného modelu [(část jména materiálu, barva)]."""
    oo = kolekce(N)
    for o in oo:
        o.name = o.name.split(".")[0].replace(N, N + pripona)
    for o in oo:
        if o.type == "MESH" and o.name == N + pripona:
            sesij(o)
        for m in o.data.materials if o.type == "MESH" else ():
            for c, h in barvy:
                if m and m.name.split(".")[0].endswith("_" + c):
                    bsdf(m).inputs["Base Color"].default_value = srgb(h)
    q = Muz(N + pripona)
    LIDE[q] = [o for o in oo if o.type == "MESH"]
    MIRY[q] = miry or (.538, .069, .525, .225)
    q.sire = .085 if dite else .115
    return q


class Pepa(_Pepa):
    """Řidič autobusu: Pepamodl v šedé mikině, bez vesty z letiště."""
    def __init__(self):
        kolekce("Pepamodl_letiste")
        self.arm, self.body = O["Pepamodl_Kostra"], O["Pepamodl"]
        sesij(self.body)
        self.casti = [self.body, O["Pepamodl_obrys"]]
        O["Pepamodl_bunda"].hide_render = O["Pepamodl_bunda"].hide_viewport = True
        ruce = self.body.material_slots["pepa_rukavice"]       # řidič má holé ruce, oranžové rukavice nechal na letišti
        ruce.material = self.body.material_slots["kuze"].material
        self.priprav(self.body)


K = clovek("Kubmod_bus", True)
M, J = clovek("Marmodl_zupan", miry=(.892, .12, .90, .30)), clovek("Jarpos_pyzamo", miry=(.942, .12, .94, .31))
DE, BA, BE = clovek("Soused_deda", miry=(.90, .115, .90, .31)), clovek("Sousedka_babicka", miry=(.82, .11, .82, .29)), clovek("Sousedka_bezkyne", miry=(.892, .12, .90, .30))
DETI = [clovek(N, True) for N in ("Zak_cepice", "Zak_kudrny", "Zacka_copanky", "Zacka_zrzka")] + [
    clovek("Zak_cepice", True, None, "2", (("bunda", "#2F9E8F"), ("druha", "#F2E6CF"), ("modra", "#E2574C"), ("lem", "#F2E6CF"), ("vlasy", "#C99A4B"), ("vlasy_sv", "#DDB063"), ("oboci", "#A87B38"), ("duhovka", "#5B8F4E"))),
    clovek("Zak_kudrny", True, None, "2", (("bunda", "#3D6BC9"), ("druha", "#F28C3A"), ("kudrna", "#7A4326"), ("kudrna_sv", "#965A33"), ("vlasy", "#7A4326"), ("vlasy_sv", "#965A33"), ("bryle", "#D43F3A"))),
    clovek("Zacka_copanky", True, None, "2", (("bunda", "#F0B93A"), ("druha", "#E2574C"), ("vlasy", "#D9A94E"), ("vlasy_sv", "#EBC673"), ("oboci", "#B08436"), ("duhovka", "#4E86B8"))),
    clovek("Zacka_zrzka", True, None, "2", (("bunda", "#D95F8C"), ("druha", "#8FD0E8"), ("vlasy", "#2A1D18"), ("vlasy_sv", "#40302A"), ("oboci", "#241A16"), ("celenka", "#F2E6CF")))]
P = Pepa()
LIDE[P] = P.casti
nacti("Arnymod")
A = Kocour()
nacti("Arny_batoh")
AB = O["Arny_batoh"]
AB.parent, AB.modifiers["Armature"].object = A.arm, A.arm
LIDE[A] = [A.body, A.face, AB]
POPRUHY = O["Kubmod_bus_popruhy"]
for q_ in (K, M, J, DE, BA, BE, *DETI, A, P):
    for k_ in q_.keys[1:]:
        k_.slider_min, k_.slider_max = -1, 3
mimika.obliceje((K, M, J, DE, BA, BE, *DETI), A)

# ============================================================================ pusy podle hlasu
USTA = {c: np.zeros(int(KONEC * FPS) + 3) for c in "KAMJP"}
for i_, (kdo_, *_) in enumerate(VETY):
    a_ = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/L{i_:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    e_ = np.sqrt(np.convolve(a_ ** 2, np.ones(120) / 120, "same"))[::100]
    e_, n0_ = np.minimum(1, e_ / max(np.sort(e_)[int(.9 * len(e_))], 1e-6)), round(ZAC[i_] * FPS)
    USTA[kdo_][n0_:n0_ + len(e_)] = np.maximum(USTA[kdo_][n0_:n0_ + len(e_)], e_[:len(USTA[kdo_]) - n0_])
usta = lambda t, c: float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))
mrkani = lambda t, posun=0.: mrk(t, *(posun + 2.9 * i + .7 * math.sin(i * 2.3 + posun) for i in range(0, 22)))
smer = lambda a, b, u: tuple(V(a).lerp(V(b), u))
sin = lambda t, f, faze=0.: math.sin(t * f + faze)


def w(t, t0, t1=1e9, a=.22, b=.26):
    """Náběh a doznění: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def tvar(t, c=None, usm=.5, **kw):
    """Obličej: pusa podle hlasu, úsměv ustupuje slabikám, oči mrkají; c = None mlčí."""
    u = usta(t, c) if c else 0.
    d = dict(Usmev=usm * (1 - .45 * u), Udiv=1.7 * u, OboNahoru=.2 + .35 * u, Mrk=mrkani(t, {"M": .9, "J": 1.4, None: 1.7}.get(c, 0)))
    d.update(kw)
    return d


def ukazovak(q, kde):
    """Na ruce kde ("L"/"R"/"") zůstane při sevřené pěsti natažený ukazovák."""
    for s in "LR":
        for i in (1, 2, 3):
            if q is P:
                if s in kde:
                    q.prst(f"f_index.0{i}.{s}", 0)
            else:
                for c in q.P[f"ukazovak{i}.{s}"].constraints:
                    c.mute = s in kde


def hraj(q, d, M=None, ukaz="", **obl):
    """Ukáže člověka a zapózuje ho ve světě, nebo v prostoru vozu (M); ukaz = "L"/"R": na té ruce zůstane natažený ukazovák."""
    for o in LIDE[q]:
        o.hide_render = o.hide_viewport = False
    q.arm.matrix_world = M or I4
    q.M = M or I4
    q.poza(**{**d, **obl})
    ukazovak(q, ukaz)


def prostor(x, y, yaw, z=0.):
    """Bod a směr v prostoru těla → svět."""
    return lambda *p: tuple(tel(x, y, yaw, p) + V((0, 0, z))), lambda *v: tuple(Rz(yaw) @ V(v))


def do_sveta(d, x, y, yaw, z, kw):
    """Přepis pózy: L, R jsou body a Ld, Rd, Lp, Rp, Lpole, Rpole, kolena směry v prostoru těla."""
    b, n = prostor(x, y, yaw, z)
    for a, v in kw.items():
        if a == "boky":
            d["hip"] = tuple(V(d["hip"]) + V(n(*v)))
        else:
            d[a] = b(*v) if a in ("L", "R") and v is not None else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v
    return d


def stuj(q, x, y, yaw=0, z=0., **kw):
    """Stojí, ruce podél těla; přepisy v prostoru těla, boky = posun pánve."""
    d = stoj(q, x, y, yaw)
    for s, sg in (("L", 1), ("R", -1)):
        d["f" + s] = (*tel(x, y, yaw, (sg * q.sire, -sg * .015, MIRY[q][1])), yaw + sg * 9, 0)
    for c in ("hip", "L", "R", "fL", "fR"):
        d[c] = (*d[c][:2], d[c][2] + z, *d[c][3:])
    return do_sveta(d, x, y, yaw, z, kw)


def beh(q, d, draha, delka=None, z=0., let=.05, predklon=1., teren=None, **kw):
    """Běh: chodidla pevně na zemi, v letové fázi obě nohy nad zemí, lokty ohnuté; přepisy v prostoru těla."""
    m = MIRY[q]
    delka = delka or m[0] * 2.25
    x, y, yaw = draha(d)
    o = jdi(q, d, draha, delka, .36, m[0] * .30, 0, 0, q.sire * .75)
    f = 2 * math.pi * d / delka
    o["hip"] = (x, y, m[0] * .955 + let * abs(math.sin(f + .3)) + z)
    o.update(pitch=7 * predklon, bend=13 * predklon, twist=9 * math.sin(f), hlava=(0, -12 * predklon))
    rz = m[2] * 1.25
    for s, sg in (("L", 1), ("R", -1)):
        c = -sg * math.sin(f - .4)
        o[s] = tuple(tel(x, y, yaw, (sg * m[3] * .82, -.10 * m[0] / .54 + c * m[0] * .30, rz + c * m[0] * .13)) + V((0, 0, z)))
        o[s + "d"], o[s + "p"] = tuple(Rz(yaw) @ V((-sg * .25, -.8, .35 + .4 * c))), tuple(Rz(yaw) @ V((-sg, 0, 0)))
        o["f" + s] = (*o["f" + s][:2], o["f" + s][2] + z, *o["f" + s][3:])
    o["pest"] = (70, 70)
    if teren:
        h = []
        for s in "LR":
            v = o["f" + s]
            h.append(teren(v[0], v[1]))
            o["f" + s] = (*v[:2], v[2] + h[-1], *v[3:])
        v = sum(h) / 2
        for c in ("hip", "L", "R"):
            o[c] = (*o[c][:2], o[c][2] + v)
    return do_sveta(o, x, y, yaw, z, kw)


rovne = lambda x, y0, yaw=0: (lambda d: (*tel(x, y0, yaw, (0, -d, 0))[:2], yaw))          # přímá dráha


def hrbe(t, M, kde, yaw=0, akce=("Sed", 60), **kw):
    """Kocour v prostoru vozu nebo na zemi: ocas se vlní, mrká, pusa podle hlasu."""
    u = usta(t, "A")
    d = dict(kde=tuple(M @ V(kde)), yaw=yaw + math.degrees(M.to_euler().z), akce=akce, mavni=(9, t * 4), Zornice=.5, Usmev=.35 * (1 - u), Mnau=.75 * u, Mrk=mrkani(t, 2.0))
    d.update(kw)
    for o in LIDE[A]:
        o.hide_render = o.hide_viewport = False
    A.poza(**d)


arny = lambda t, kde, yaw=0, akce=("Sed", 60), **kw: hrbe(t, I4, kde, yaw, akce, **kw)


def na_kost(M_, q, b, off, X=I4):
    """Matice věci přilepené na kost člověka; off = místo v klidové póze."""
    return q.M @ T(q.pos[b]) @ q.G[b].to_4x4() @ T(-q.hd[b]) @ T(*off) @ X


ruka = lambda q, s: q.M @ q.dlan("." + s)
usta_bod = lambda q, v=.0: q.M @ q.bod("head", (0, -.17 if q.sire > .1 else -.15, 1.60 * MIRY[q][0] / .92 if q.sire > .1 else .985))


# ============================================================================ sezení v autobuse a řízení (souřadnice vozu, jede se k −Y)
SEDAK, PODL = 1.295, .85
RADA = lambda s: s - 4.3                                       # vzdálenost od nárazníku → y vozu


def sedi_bus(q, x, y, yaw=0, **kw):
    """Dítě na sedačce, nohy visí ze sedáku."""
    b, n = prostor(x, y, yaw, SEDAK)
    d = dict(hip=b(0, 0, .075), yaw=yaw, pitch=-6, bend=12, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(.14, -.20, .15), R=b(-.14, -.20, .15), Ld=n(-.2, -1, -.2), Rd=n(.2, -1, -.2), Lpole=n(.6, .5, -.4), Rpole=n(-.6, .5, -.4), pest=(26, 26),
             fL=(*b(.075, -.27, -.15), yaw + 6, 0), fR=(*b(-.075, -.27, -.15), yaw - 6, 0), kolena=n(0, -.6, 1))
    return do_sveta(d, x, y, yaw, SEDAK, kw)


VOL, VOL_N = V((.62, -3.56, 1.62)), Rx(-24) @ V((0, 0, 1))     # střed volantu a jeho osa


def ridi(t, toceni=0., **kw):
    """Pepa za volantem autobusu; toceni = natočení volantu ve stupních (ruce jedou s ním do ±35°)."""
    d = dict(hip=(.62, -2.93, 1.435), yaw=0, pitch=-6, bend=14, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, pest=(58, 58), Lpole=(.7, .4, -.5), Rpole=(-.7, .4, -.5), fL=(.76, -3.42, .97, 6, 0), fR=(.50, -3.46, .97, -6, 0), kolena=(0, -.5, 1))
    for s, sg in (("L", 1), ("R", -1)):
        a = rad(sg * -8 + (90 - 90 * sg) + max(-35, min(35, toceni)))
        ven = Rx(-24) @ V((math.cos(a), math.sin(a), 0))
        pr = V((-sg * .15, -1, .15)).normalized()
        dl = -ven + VOL_N * -.55
        d[s], d[s + "d"], d[s + "p"] = tuple(VOL + ven * .235 - pr * .078 - dl.normalized() * .026), tuple(pr), tuple(dl)
    d.update(kw)
    return d


def pepa_tvar(t, usm=.5, **kw):
    u = usta(t, "P")
    return {**dict(prekvapeni=.65 * u, radost=usm * (1 - .5 * u), zavrene_oci=mrkani(t, .6)), **kw}


# ============================================================================ 6 kouř ze simulace (bus_kour) a dech
KM = []
for i_, (a_, c_) in enumerate(((.15, "#A9A8C8"), (.20, "#C4BCD4"), (.27, "#E4D6DE"))):
    m_ = bpy.data.materials.new(f"kour{i_}")
    m_.use_nodes = True
    n_ = m_.node_tree
    n_.nodes.clear()
    ou_, tr_, em_, ad_ = (n_.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader"))
    tr_.inputs[0].default_value, em_.inputs[0].default_value, em_.inputs[1].default_value = (1 - a_,) * 3 + (1,), srgb(c_), a_ * .8
    n_.links.new(tr_.outputs[0], ad_.inputs[0]), n_.links.new(em_.outputs[0], ad_.inputs[1]), n_.links.new(ad_.outputs[0], ou_.inputs[0])
    m_.cycles.emission_sampling = "NONE"
    KM.append(m_)
KD, KS = {j: np.load(f"{HERE}/postavy/kour/{j}.npz") for j in ("stoji", "jede")}, {}


def sit_koure(j, i):
    """Síť jednoho snímku simulace: tři vnořené skořápky."""
    if (j, i) not in KS:
        VV, FF, MI, n = [], [], [], 0
        for s in range(3):
            v, q = KD[j][f"v{i}_{s}"], KD[j][f"q{i}_{s}"]
            VV.append(v)
            FF += [tuple(int(a) + n for a in (f[:3] if f[2] == f[3] else f)) for f in q]
            MI += [s] * len(q)
            n += len(v)
        me = bpy.data.meshes.new(f"Kour_{j}{i}")
        me.from_pydata(np.concatenate(VV).tolist(), [], FF)
        for m in KM:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", MI)
        KS[j, i] = me
    return KS[j, i]


class Kour:
    def __init__(self):
        self.o = bpy.data.objects.new("Kour", sit_koure("stoji", 0))
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.o.hide_render = True

    def set(self, M, j, t, mer=1.):
        """M: +X = kam kouř proudí, +Z = nahoru."""
        self.o.data, self.o.matrix_world, self.o.hide_render = sit_koure(j, int(t * FPS) % 48), M @ Z4(mer), False


KOMINOVE = [Kour() for _ in KOMINY]
PARA, OBL = U.Roj("Para", 90, KM[0], hruby=False), []


def dech(t, kde, kam_, per=1.9, f=0., v=1.):
    """Obláček dechu u pusy: vyletí, zvětší se a rozplyne."""
    a = ((t + f) % per) / per * 1.9
    for i in range(4):
        u = a - i * .11
        if 0 < u < 1:
            OBL.append((V(kde) + V(kam_).normalized() * (.10 + .34 * u ** .7) * v + V((.02 * math.sin(i * 2.1), .02 * math.cos(i * 3.3), .05 * u * u - .10 * u ** .5)), v * (.008 + .030 * u) * math.sin(math.pi * u) ** .6))


# ============================================================================ vozidla
for m_ in bpy.data.materials:                                  # brzdová světla: průhlednost barvy objektu 0 = svítí naplno
    z_ = dict(auto_zadled=2.6, auto_zadodraz=26., auto_zadni=7., auto_zadni_svit=2.2).get(m_.name.split(".")[0])
    if z_:
        b_, n_ = bsdf(m_), m_.node_tree.nodes
        e_, oi_, mr_ = b_.inputs["Emission Strength"].default_value, n_.new("ShaderNodeObjectInfo"), n_.new("ShaderNodeMapRange")
        mr_.inputs[3].default_value, mr_.inputs[4].default_value = e_ * z_, e_
        m_.node_tree.links.new(oi_.outputs["Alpha"], mr_.inputs[0]), m_.node_tree.links.new(mr_.outputs[0], b_.inputs["Emission Strength"])
KUZEL = U.paprsky("Kuzel_auto", 4.6, .07, .72, "#FFE2AE", .16)
KUZEL.hide_render = True
VOZY = []


class Vuz:
    """Vozidlo s kostrou: kola se točí podle ujeté dráhy, svítí světlomety a z výfuku jde kouř."""
    def __init__(self, N, vzor=None, barvy={}):
        self.N = N
        if vzor:
            self.arm, D = vzor.arm.copy(), []
            sc.collection.objects.link(self.arm)
            for o in vzor.dily:
                c = o.copy()
                sc.collection.objects.link(c)
                inv = c.matrix_parent_inverse.copy()                # nový rodič by jinak vynuloval posun od kosti
                c.parent = self.arm
                c.matrix_parent_inverse = inv
                if any(m and m.name.split(".")[0] in barvy for m in o.data.materials):
                    c.data = o.data.copy()
                    for i, m in enumerate(c.data.materials):
                        if m and m.name.split(".")[0] in barvy:
                            c.data.materials[i] = barvy[m.name.split(".")[0]]
                D.append(c)
            self.dily = D
        else:
            oo = kolekce(N)
            self.arm, self.dily = next(o for o in oo if o.type == "ARMATURE"), [o for o in oo if o.type == "MESH"]
        self.P, self.R = self.arm.pose.bones, self.arm["polomer"]
        self.L, (self.sx, self.sy, self.sz) = self.arm["delka"], self.arm["svetlo"]
        self.bus = N.startswith("Bus")
        self.spot = lampa(f"Svetlo_{N}", "SPOT", (0, self.sy - .12, self.sz), (0, self.sy - 7, -.25), 520 if self.bus else 420, "#FFE6BE", spot_size=rad(58), spot_blend=1., shadow_soft_size=.10)
        self.spot.parent = self.arm
        self.kuz = []
        for s in (-1, 1):
            c = KUZEL.copy()
            sc.collection.objects.link(c)
            c.parent, c.location = self.arm, (s * abs(self.sx), self.sy - .04, self.sz)
            c.rotation_euler = V((s * .04, -1, -.07)).to_track_quat("-Z", "Y").to_euler()
            self.kuz.append(c)
        self.kour = Kour()
        self.zad = [o for o in self.dily if any(m and m.name.startswith("auto_zad") for m in o.data.materials)]
        VOZY.append(self)
        self.videt(False)

    def videt(self, on, sviti=True):
        for o in self.dily:
            o.hide_render = o.hide_viewport = not on
        for o in (self.spot, *self.kuz):
            o.hide_render = not (on and sviti)
        self.kour.o.hide_render = True

    def toc(self, j, R_):
        if j in self.P:
            q = self.arm.data.bones[j].matrix_local.to_3x3()
            self.P[j].rotation_mode = "QUATERNION"
            self.P[j].rotation_quaternion = (q.transposed() @ R_ @ q).to_quaternion()

    def poza(self, x, y, yaw=0, ujeto=0., natoc=0., klop=0., naklon=0., hlava=0., volant=0., dvere=0., sviti=True, kour="jede", t=0., z=0., brzda=False):
        """Postaví vůz; klop > 0 = příď dolů při brzdění, dvere 0…1 přední, kour = varianta kouře nebo None, brzda = svítí brzdová světla. Vrací matici karoserie."""
        self.videt(True, sviti)
        for o in self.zad:
            o.color = (1, 1, 1, 0. if brzda else 1.)
        M0 = T(x, y, z) @ R4(yaw)
        self.arm.matrix_world = M0
        for j in ("kolo_PL", "kolo_PP", "kolo_ZL", "kolo_ZP"):
            self.toc(j, Rx(math.degrees(ujeto / self.R) % 360))
        for j in ("natoc_L", "natoc_P"):
            self.toc(j, Rz(natoc))
        Q = Rx(klop) @ Ry(naklon)
        self.toc("karoserie", Q), self.toc("ridic_hlava", Rz(hlava))
        if self.bus:
            self.toc("volant", Matrix.Rotation(rad(volant), 3, VOL_N) @ Rx(-48))      # věnec je v modelu skloněný opačně, vzdálená strana má být výš
            self.toc("dvere_P1", Rz(-85 * dvere)), self.toc("dvere_P2", Rz(85 * dvere))
        h = self.arm.data.bones["karoserie"].head_local
        if kour:
            v = M0 @ (T(.78, self.L / 2, .40) if self.bus else T(-.52, self.L / 2 - .03, .25)) @ R4(90)
            self.kour.set(v, kour, t + self.R * 7, 2.1 if self.bus else 1.15)
        return M0 @ T(h) @ Q.to_4x4() @ T(-h)


BUS = Vuz("Bus_skolni")
BUSY = [Vuz("Bus_skolni", BUS, {"bus_dole": mat(f"bus_dole{i}", a, .3), "bus_nahore": mat(f"bus_nahore{i}", b, .3)}) for i, (a, b) in enumerate((("#2F6FD0", "#EAF0FA"), ("#2E9E6B", "#F3E9C8"), ("#F28C3A", "#FBF1DD")))]
AUTA = {n: Vuz("Auto_" + n) for n in ("e46", "e60", "e92", "octavia1", "octavia2", "octavia3", "superb3", "dodavka")}
for B_, n_ in zip(BUSY, ("octavia2", "octavia3", "octavia1")):      # řidiči ostatních autobusů jsou převzatí z aut
    a_ = AUTA[n_].arm.data.bones["ridic_hlava"].head_local
    for o_ in [o for o in AUTA[n_].dily if "_ridic_" in o.name]:
        c_ = bpy.data.objects.new(o_.name + "_bus", o_.data)
        sc.collection.objects.link(c_)
        c_.parent, c_.matrix_local = B_.arm, T(V((.62, -2.90, 1.99)) - V(a_)) @ o_.matrix_world
        B_.dily.append(c_)
        c_.hide_render = True


# ============================================================================ věci
VEC = {"popruhy": [POPRUHY]}                                   # popruhy jsou vidět jen s batohem na zádech
LIDE[K].remove(POPRUHY)


def vec(jm, o, bevel=0, obr=.005):
    o = o.done(bevel)
    if obr:
        obrys(o, obr)
    VEC[jm] = [o]
    return o


def s_kostrou(jm, N):
    oo = kolekce(N)
    VEC[jm] = [next(o for o in oo if o.type == "ARMATURE")] + [o for o in oo if o.type == "MESH"]


for a_, b_ in (("batoh", "Batoh_kuba"), ("skate", "Skateboard"), ("taska", "Taska")):
    s_kostrou(a_, b_)
RUZ, BIL_, KAF, POR = mat("v_ruzova", "#F07FB0", .8), mat("v_bila", "#FFF6EA", .9), mat("v_kafe", "#4A2A18", .12), mat("v_hrnek", "#E8493F", .35)
p_ = Obj("Pantofel")                                           # máminy pantofle: podrážka, nárt a bambule; špička k −Y
p_.poly([(math.cos(rad(a)) * (.044 if math.sin(rad(a)) > 0 else .050), .02 + math.sin(rad(a)) * .125, 0) for a in range(0, 360, 30)][::-1], BIL_)
for z0, z1, m_ in ((0, .018, BIL_), (.018, .026, RUZ)):
    for a in range(0, 360, 30):
        q_ = lambda b, z: (math.cos(rad(b)) * (.044 if math.sin(rad(b)) > 1e-6 else .050), .02 + math.sin(rad(b)) * .125, z)
        p_.poly([q_(a, z0), q_(a + 30, z0), q_(a + 30, z1), q_(a, z1)], m_)
p_.poly([(math.cos(rad(a)) * (.044 if math.sin(rad(a)) > 1e-6 else .050), .02 + math.sin(rad(a)) * .125, .026) for a in range(0, 360, 30)], RUZ)
for i in range(6):
    a, b = rad(180 * i / 6), rad(180 * (i + 1) / 6)
    p_.poly([(.052 * math.cos(a), .00, .022 + .052 * math.sin(a)), (.052 * math.cos(b), .00, .022 + .052 * math.sin(b)), (.040 * math.cos(b), -.098, .022 + .026 * math.sin(b)), (.040 * math.cos(a), -.098, .022 + .026 * math.sin(a))], RUZ)
p_.ball((0, -.045, .072), (.024,) * 3, BIL_, 1)
vec("pantofel", p_)
h_ = Obj("Hrnek").cyl((0, 0, 0), (0, 0, .095), .036, .042, POR, 12).cyl((0, 0, .088), (0, 0, .0962), .037, .0375, KAF, 12)
for i in range(6):
    a, b = rad(-80 + 160 * i / 6), rad(-80 + 160 * (i + 1) / 6)
    h_.cyl((.036 + .030 * math.cos(a), 0, .048 + .030 * math.sin(a)), (.036 + .030 * math.cos(b), 0, .048 + .030 * math.sin(b)), .007, .007, POR, 6)
vec("hrnek", h_)
vec("mikrofon", Obj("Mikrofon").cyl((0, 0, -.06), (0, 0, .03), .013, .016, CER, 8).ball((0, 0, .055), (.026, .026, .030), KOV2, 1))
KAPKY = U.Roj("Kapky", 24, KAF)
for i_, (jm_, m_) in enumerate((("tricko", "#E2574C"), ("mikina", "#3D6BC9"), ("trenky", "#F2C94C"), ("sala", "#2F9E8F"))):
    m_ = mat("v_" + jm_, m_, .9)
    q_ = Obj("Hadr_" + jm_)
    if jm_ == "sala":
        for j in range(9):
            q_.box((.03 * math.sin(j * .9), .075 * (j - 4), .02 * math.sin(j * 1.3)), (.10, .085, .012), m_ if j % 2 else BIL_, rx=12 * math.sin(j))
    elif jm_ == "trenky":
        q_.box((0, 0, .08), (.26, .05, .10), m_).box((-.07, 0, -.02), (.12, .05, .14), m_, ry=8).box((.07, 0, -.02), (.12, .05, .14), m_, ry=-8).box((0, 0, .135), (.265, .055, .025), BIL_)
        for a, b in ((-.07, .06), (.06, .09), (.08, -.03), (-.08, -.03)):
            q_.ball((a, -.027, b), (.016, .004, .016), POR, 1)
    else:
        q_.box((0, 0, 0), (.26, .055, .32), m_).box((-.17, 0, .08), (.16, .05, .11), m_, ry=-32).box((.17, 0, .08), (.16, .05, .11), m_, ry=32).box((0, -.03, .02), (.12, .01, .10), BIL_)
    vec(jm_, q_, .008)
vec("mic", Obj("Mic").ball((0, 0, 0), (.095,) * 3, BIL_, 1).ball((0, 0, 0), (.0965, .0965, .05), CRV, 1))
vec("holinka", Obj("Holinka").box((0, -.05, .035), (.085, .22, .07), ZLU).cyl((0, .025, .05), (0, .025, .24), .048, .055, ZLU, 8).box((0, -.05, .006), (.095, .235, .016), CER))
vec("kulich", Obj("Kulich").cyl((0, 0, 0), (0, 0, .05), .115, .115, BIL_, 9).cyl((0, 0, .05), (0, 0, .15), .11, .06, MOD, 9).ball((0, 0, .17), (.036,) * 3, ZLU, 1))
cu_ = bpy.data.curves.new("Popruh", "CURVE")                   # popruh od batohu ke skateboardu
cu_.dimensions, cu_.bevel_depth, cu_.bevel_resolution = "3D", .009, 1
cu_.splines.new("POLY").points.add(8)
cu_.materials.append(mat("v_popruh", "#26345E", .8))
VEC["popruh"] = [bpy.data.objects.new("Popruh", cu_)]
sc.collection.objects.link(VEC["popruh"][0])


def dej(jm, M):
    """Ukáže věc a postaví ji na místo."""
    for o in VEC[jm]:
        o.hide_render = o.hide_viewport = False
    VEC[jm][0].matrix_world = M


def popruh(a, b, pruves=.05):
    """Popruh z bodu a do bodu b s malým průvěsem."""
    dej("popruh", I4)
    for i, q in enumerate(cu_.splines[0].points):
        u = i / 8
        q.co = (*(V(a).lerp(V(b), u) - V((0, 0, pruves * 4 * u * (1 - u)))), 1)


def batoh_na_zada():
    """Kuba má batoh na zádech."""
    dej("batoh", na_kost(None, K, "chest", (0, .125, .55)))
    POPRUHY.hide_render = POPRUHY.hide_viewport = False


def skate(M, ujeto=0.):
    """Skateboard, kolečka podle ujeté dráhy."""
    dej("skate", M)
    a = VEC["skate"][0]
    for j in ("kolo_PL", "kolo_PP", "kolo_ZL", "kolo_ZP"):
        q = a.data.bones[j].matrix_local.to_3x3()
        a.pose.bones[j].rotation_mode, a.pose.bones[j].rotation_quaternion = "QUATERNION", (q.transposed() @ Rx(math.degrees(ujeto / .029) % 360) @ q).to_quaternion()


def letici(t, t0, t1, a, b, ot, jm):
    """Vyhozená věc: letí obloukem z a do b, na zemi zůstane ležet."""
    if t < t0:
        return
    u = min(t, t1)
    p = oblouk(u, t0, t1, a, b)
    dej(jm, T(p) @ (Rz(ot[2] * (u - t0)) @ Rx(ot[0] * (u - t0)) @ Ry(ot[1] * (u - t0))).to_4x4())


# ============================================================================ světlo na tváře, uklizení scény, mlha na všechno načtené
VYPLN = [lampa(f"Vypln{i}", "AREA", (0, 0, 3), (0, 0, 0), 0, "#FFE0C4", size=1.2) for i in range(2)]
for o_ in VYPLN:
    o_.visible_camera = o_.visible_glossy = False


JEN_DETI = bpy.data.collections.new("Jen_deti")
for q_ in DETI:
    for o_ in LIDE[q_]:
        JEN_DETI.objects.link(o_)


def na_deti(kde, cil, e):
    """Druhé výplňové světlo jen pro spolužáky za sklem, ať nepřepálí autobus."""
    vypln(kde, cil, e, i=1)
    VYPLN[1].light_linking.receiver_collection = JEN_DETI


def vypln(kde, cil, e, barva="#FFE0C4", size=1.2, i=0):
    o = VYPLN[i]
    o.location, o.data.energy, o.data.size, o.data.color = kde, e, size, srgb(barva)[:3]
    o.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()


for m_ in bpy.data.materials:
    if m_.node_tree and not m_.name.startswith(("obrys", "h_", "b_praha", "b_slunce", "b_mrak", "Slunce", "Halo", "Kuzel", "kour", "hvezda", "b_vlocka")) and any(n.type == "BSDF_PRINCIPLED" for n in m_.node_tree.nodes):
        mlz(m_)
for m_ in bpy.data.materials:                                  # drobná svítidla svítí jen do oka
    if m_.node_tree and m_.name.startswith(("auto_", "bus_")):
        m_.cycles.emission_sampling = "NONE"
TED = [None]


def uklid(kde="ulice", kolem=(0, 0, 0), mlha=58., svetla=("neon", "vyloha", "zastavka", "dvere"), obr="kocour"):
    """Prázdná scéna: všechno schová a nastaví svět; záběr si pak ukáže, co potřebuje."""
    for oo in (*LIDE.values(), *VEC.values()):
        for o in oo:
            o.hide_render = o.hide_viewport = True
    for v in VOZY:
        if not v.dily[0].hide_render:
            v.videt(False)
    if TED[0] != kde:
        misto(kde)
        TED[0] = kde
    if kde == "ulice":
        rozsvit(kolem, svetla), obraz(obr)
    MLHA.nodes["dosah"].inputs[1].default_value = mlha
    for o in VYPLN:
        o.data.energy = 0
    VYPLN[1].light_linking.receiver_collection = None
    bpy.data.objects["Svitani"].hide_render = False
    KAPKY.set([], []), OBL.clear()
    kam.data.clip_start = .03


def konec_snimku(t, sneh=None, bez=None, vel=1., D=22.):
    """Dech, kouř z komínů a sníh kolem kamery; sneh = čas sněžení (zastavený v bullet-time)."""
    PARA.set([tuple(p) for p, _ in OBL], [r_ for _, r_ in OBL])
    uvnitr = TED[0] == "predsin"
    for i, (o, p) in enumerate(zip(KOMINOVE, KOMINY)):
        if uvnitr or (p - V(kam.location)).length > 75:
            o.o.hide_render = True
        else:
            o.set(T(p) @ R4(20 + 9 * i) @ R4(-82 + 5 * (i % 3), "Y"), "stoji", t * .5 + i * .37, 6.)
    if not uvnitr:
        SNEZI.set(t if sneh is None else sneh, kam.location, kam.matrix_world.to_3x3() @ V((0, 0, -1)), bez, D, vel)


def mimo_vuz(*V_):
    """Maska míst uvnitř autobusů: tam nesněží."""
    def f(Q):
        m = np.zeros(len(Q), bool)
        for M_ in V_:
            I = np.array(M_.inverted())
            p = Q @ I[:3, :3].T + I[:3, 3]
            m |= (np.abs(p[:, 0]) < 1.35) & (np.abs(p[:, 1]) < 4.45) & (p[:, 2] < 3.1)
        return m
    return f
