"""
Společný základ filmů „Silvestr ve světě“: večerní obývák se silvestrovskou výzdobou a třemi skleněnými sněžítky na komodě, herci (doma v běžném,
ve sněžítku v krojích), pusy podle hlasu, nacpané tváře, kuličky a drobné rekvizity, ohňostroj, konfety a společné pohyby.
Film se vybírá proměnnou DIL (es, jp, sk); časy bere ze snezitko_<DIL>_cas.py.
Zkouška: DIL=es blender -b --factory-startup -P snezitko_byt.py -- výstup.png    Panorama pokoje pro oblohu ve sněžítku: … -- pano
"""
import importlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kocka_svet import *          # noqa: E402,F403 – obývák, světla SL OBL OBK KLIC LEM, SVET, VEN, SNEZ, PRSL
import bus_domy as D          # noqa: E402 – mlha, PBR povrchy a stavební prvky
import mimika          # noqa: E402

DIL = os.environ.get("DIL", "es")
CAS = importlib.import_module(f"snezitko_{DIL}_cas")
globals().update({n_: getattr(CAS, n_) for n_ in dir(CAS) if n_[0] != "_"})
T = D.T
R4 = lambda a, b="Z", c=0.: D.R4(a, b) if isinstance(b, str) else D.R4(a) @ D.R4(b, "X") @ D.R4(c, "Y")      # kolem jedné osy, nebo yaw, pitch, roll
O, FPS = bpy.data.objects, 24
I4 = Matrix.Identity(4)
Z4 = lambda m: Matrix.Diagonal((m, m, m, 1))
sc.cycles.use_light_tree = False
sc.cycles.transparent_max_bounces = 12
kam.data.clip_end = 400

# ============================================================================ herci
BEZNE = ("Jarpos", "Marmodl", "Kubmod")
LIDE, SIRE = {}, {}
RODINA = {"J": (.942, .12, .94, .31), "M": (.892, .12, .90, .30), "K": (.538, .069, .525, .225)}


def clovek(N, druh, nacist=True):
    """Postava s kostrou; druh J/M/K = míry a hlas."""
    if nacist:
        nacti(N)
    q = Muz(N)
    q.druh, q.N = druh, N
    LIDE[q] = [o for o in bpy.data.collections[N].objects if o.type in ("MESH", "FONT")]
    MIRY[q], SIRE[q] = RODINA[druh], dict(J=.115, M=.105, K=.085)[druh]
    return q


JD, MD, KD = clovek("Jarpos", "J", False), clovek("Marmodl", "M", False), clovek("Kubmod", "K", False)      # doma
J, M, K = clovek(f"Jarpos_{DIL}", "J"), clovek(f"Marmodl_{DIL}", "M"), clovek(f"Kubmod_{DIL}", "K")           # ve sněžítku
A = Kocour()
LIDE[A] = [A.body, A.face]
for v_ in LIDE.values():
    do_svetla(*v_)


def nacpat(q):
    """Výraz „Tvare“ na těle i obličeji: tváře nafouklé od kuliček; vlasy a vousy se posunou s nimi."""
    pusa = [m.name.split(".")[0] for m in q.face.data.materials].index("muz_pusa") if "muz_pusa" in [m.name.split(".")[0] for m in q.face.data.materials] else None
    kp = [q.face.data.vertices[i].co for p in q.face.data.polygons if p.material_index == pusa for i in p.vertices] if pusa is not None else []
    det = q.druh == "K"
    z0 = (sum(c.z for c in kp) / len(kp) if kp else dict(J=1.60, M=1.545, K=.985)[q.druh]) + .004
    c0, r_, sila = np.array([.082, -.096 if not det else -.105, z0]), .082, .060
    HL = lambda o: o.vertex_groups["head"].index if "head" in o.vertex_groups else None
    for o in LIDE[q]:
        if o.type != "MESH" or HL(o) is None:
            continue
        me = o.data
        if not me.shape_keys:
            o.shape_key_add(name="Basis", from_mix=False)
        X = np.empty(len(me.vertices) * 3)
        me.shape_keys.key_blocks[0].data.foreach_get("co", X)
        X = X.reshape(-1, 3)
        h = HL(o)
        va = np.array([sum(g.weight for g in v.groups if g.group == h) for v in me.vertices])
        d = np.zeros_like(X)
        for sg in (1, -1):
            e = (X - c0 * (sg, 1, 1)) / (r_, r_ * 1.15, r_ * .85)
            d += (np.exp(-(e ** 2).sum(1)) * np.clip(.5 + sg * X[:, 0] / .05, 0, 1))[:, None] * np.array([sg * .92, -.38, -.05]) * sila
        kb = o.shape_key_add(name="Tvare", from_mix=False)
        kb.slider_max = 2
        kb.data.foreach_set("co", (X + d * va[:, None]).ravel())
        q.tvare.append(kb)


for q_ in (JD, MD, KD, J, M, K):
    q_.tvare = []
    nacpat(q_)
for q_ in (JD, MD, KD, J, M, K, A):
    for k_ in q_.keys[1:]:
        k_.slider_min, k_.slider_max = -1, 3
mimika.obliceje((JD, MD, KD, J, M, K), A)

# ============================================================================ pusy podle hlasu
USTA = {c: np.zeros(int(KONEC * FPS) + 3) for c in "KAMJ"}
for i_, (kdo_, _) in enumerate(VETY):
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


def pop(t, t0, t1=1e9):
    """Vyskočení věci: 0 → 1 s malým přeskokem v t0, v t1 zase zmizí."""
    return float(k(t, (t0, 0.), (t0 + .14, 1.14, "o"), (t0 + .24, 1.), (t1, 1.), (t1 + .09, 0., "i")))


def tvar(t, c=None, usm=.5, tvare=0., **kw):
    """Obličej: pusa podle hlasu, úsměv ustupuje slabikám, oči mrkají; c = None mlčí; tvare = kolik kuliček je v tvářích (0–1)."""
    u = usta(t, c) if c else 0.
    d = dict(Usmev=usm * (1 - .45 * u), Udiv=1.7 * u, OboNahoru=.2 + .35 * u, Mrk=mrkani(t, {"M": .9, "J": 1.4, None: 1.7}.get(c, 0)), tvare=tvare)
    d.update(kw)
    return d


def ukazovak(q, kde):
    """Na ruce kde ("L"/"R"/"") zůstane při sevřené pěsti natažený ukazovák."""
    for s in "LR":
        for i in (1, 2, 3):
            for c in q.P[f"ukazovak{i}.{s}"].constraints:
                c.mute = s in kde


def pusa(d):
    """Otevřená pusa bez šířky (úsměv ≤ 0) by zmizela v obličeji, hodně záporný úsměv by ji sevřel v čárku."""
    o, u = min(1., max(0., d.get("Udiv", 0.)) / .6), d.get("Usmev", 0.)
    return {**d, "Usmev": (1 - o) * max(u, -.5) + o * max(u, .34)}


def hraj(q, d, M=None, ukaz="", **obl):
    """Ukáže člověka a zapózuje ho ve světě, nebo v prostoru M (i zmenšeném); ukaz = ruka s nataženým ukazovákem."""
    for o in LIDE[q]:
        o.hide_render = o.hide_viewport = False
    q.arm.matrix_world = M or I4
    q.M = M or I4
    d = pusa({**d, **obl})
    for kb in q.tvare:
        kb.value = d.get("tvare", 0.)
    d.pop("tvare", None)
    q.poza(**d)
    ukazovak(q, ukaz)


def vlasy(q, p, t, M=None, **obl):
    """Marmodl s vlajícími vlasy: p(t) → póza."""
    hraj(q, p(t), M, **obl)
    z = dict(q=q, p=lambda t: {n: v for n, v in pusa({**p(t), **obl}).items() if n != "tvare"}, t=t)
    mimika.vlasy(**z)


def prostor(x, y, yaw, z=0.):
    """Bod a směr v prostoru těla → svět."""
    return lambda *p: tuple(tel(x, y, yaw, p) + V((0, 0, z))), lambda *v: tuple(Rz(yaw) @ V(v))


def do_sveta(d, x, y, yaw, z, kw):
    """Přepis pózy: L, R jsou body a Ld, Rd, Lp, Rp, Lpole, Rpole, kolena směry v prostoru těla; boky = posun pánve."""
    b, n = prostor(x, y, yaw, z)
    for a, v in kw.items():
        if a == "boky":
            d["hip"] = tuple(V(d["hip"]) + V(n(*v)))
        else:
            d[a] = b(*v) if a in ("L", "R") and v is not None else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v
    return d


def stuj(q, x, y, yaw=0, z=0., **kw):
    """Stojí, ruce podél těla."""
    d = stoj(q, x, y, yaw)
    for s, sg in (("L", 1), ("R", -1)):
        d["f" + s] = (*tel(x, y, yaw, (sg * SIRE[q], -sg * .015, MIRY[q][1])), yaw + sg * 9, 0)
    for c in ("hip", "L", "R", "fL", "fR"):
        d[c] = (*d[c][:2], d[c][2] + z, *d[c][3:])
    return do_sveta(d, x, y, yaw, z, kw)


def sed_gauc(q, x, t, y=1.30, **kw):
    """Sedí na gauči; dítěti visí nohy."""
    if q.druh == "K":
        d = dict(hip=(x, y, SED + .070), yaw=0, pitch=-4, bend=6 + .5 * math.sin(t * 2 + x), hlava=(0, 0), L=(x + .11, y - .20, SED + .135), R=(x - .11, y - .20, SED + .135), Ld=(-.2, -.9, -.2), Rd=(.2, -.9, -.2),
                 pest=(20, 20), fL=(x + .085, y - .285 - .03 * math.sin(t * 3), .345, 8, 14 + 8 * math.sin(t * 3)), fR=(x - .085, y - .285 + .03 * math.sin(t * 3), .345, -8, 14 - 8 * math.sin(t * 3)), kolena=(0, -1, .4))
    else:
        d = dict(hip=(x, y, SED + .115), yaw=0, pitch=-6, bend=10 + .6 * math.sin(t * 2 + x), hlava=(0, 0), L=(x + .24, y - .34, SED + .20), R=(x - .24, y - .34, SED + .20), Ld=(-.2, -.9, -.2), Rd=(.2, -.9, -.2),
                 pest=(20, 20), fL=(x + .15, y - .50, .12, 8, 0), fR=(x - .15, y - .50, .12, -8, 0), kolena=(0, -1, .5))
    return do_sveta(d, x, y, 0, 0, {n: v for n, v in kw.items() if n not in ("L", "R")}) | {n: kw[n] for n in ("L", "R") if n in kw}


def hrbe(t, M, kde, yaw=0, akce=("Sed", 60), **kw):
    """Kocour v prostoru M (i obří): ocas se vlní, mrká, pusa podle hlasu."""
    u = usta(t, "A")
    d = dict(kde=tuple(M @ V(kde)), yaw=yaw + math.degrees(M.to_euler().z), akce=akce, mavni=(9, t * 4), Zornice=.5, Usmev=.35 * (1 - u), Mnau=.75 * u, Mrk=mrkani(t, 2.0), scale=M.to_scale().x)
    d.update(kw)
    for o in LIDE[A]:
        o.hide_render = o.hide_viewport = False
    A.poza(**d)


arny = lambda t, kde, yaw=0, akce=("Sed", 60), **kw: hrbe(t, I4, kde, yaw, akce, **kw)
na_kost = lambda q, b, off, X=I4: q.M @ T(q.pos[b]) @ q.G[b].to_4x4() @ T(-q.hd[b]) @ T(*off) @ X      # matice věci přilepené na kost; off = místo v klidové póze
ruka = lambda q, s: q.M @ q.dlan("." + s)
USTA_Z = dict(J=1.605, M=1.545, K=.985)
usta_bod = lambda q, dy=0.: q.M @ q.bod("head", (0, (-.150 if q.druh == "K" else -.165) + dy, USTA_Z[q.druh]))


def na_kocce(off, X=I4, b="head"):
    """Matice věci přilepené na kost kocoura; off = místo v klidovém postoji."""
    bpy.context.view_layer.update()
    return A.arm.matrix_world @ A.P[b].matrix @ A.arm.data.bones[b].matrix_local.inverted() @ T(*off) @ X


# ============================================================================ rekvizity
VECI = {}
hot("nic", Obj("nic").ball((0, 0, -9), (.01,) * 3, BIL, 1))


def vec(jm, g, bevel=0, obr=.0025, seg=1, svit=True):
    """Hotová rekvizita: počátek = místo, za které se drží nebo na kterém stojí; svítí na ni světla herců."""
    o = g if isinstance(g, bpy.types.Object) else g.done(bevel)
    if bevel and seg > 1:
        o.modifiers["Hrany"].segments = seg
    if obr:
        obrys(o, obr)
    o.name = "V_" + jm
    VECI[jm] = o
    if svit:
        do_svetla(o)
    return o


def dej(jm, M, ukaz=True):
    """Ukáže rekvizitu na místě M."""
    o = VECI[jm]
    o.matrix_world, o.hide_render = M, not ukaz
    return o


HRO, HRO2, HRO3 = ma("hrozen", "#A8CC48", .18, em=.10), ma("hrozen2", "#8DB536", .2, em=.08), ma("hrozen3", "#D3E884", .15, em=.16)
STO_, LIS_ = ma("trsek", "#7A5A34", .8), ma("list_vina", "#4C9A3E", .7)
ZLA, ZLA2, CEL, RUZ = ma("zlato", "#F2BE45", .25, .75), ma("zlato2", "#C88A25", .3, .7), ma("cepice_c", "#D81E3A", .5), ma("cepice_r", "#FF5C93", .5)
MOD_, TYR_, FIA_ = ma("cepice_m", "#2D6BE0", .5), ma("cepice_t", "#22C7B8", .5), ma("cepice_f", "#8E4DE0", .5)
PARTY = (CEL, ZLA, TYR_, RUZ, MOD_, FIA_, ZLU, BIL)


def kulicka(o, c, r_, zrno=0):
    """Hroznová kulička: lesklá, s jedním světlým bokem a stopkou nahoře."""
    o.ball(c, (r_ * .92, r_ * .92, r_ * 1.10), (HRO, HRO2)[zrno % 2], 2)
    return o


for i_ in range(12):
    vec(f"kul{i_}", kulicka(Obj(f"kul{i_}"), (0, 0, 0), .0125, i_ % 3 == 1).ball((-.0052, -.0062, .0062), (.0032, .0030, .0040), HRO3, 1).cyl((0, 0, .0125), (0, 0, .0165), .0014, .0018, STO_, 4), 0, .0009)
vec("velka", kulicka(Obj("velka"), (0, 0, 0), .0125).ball((-.0050, -.0072, .0060), (.0028, .0022, .0036), HRO3, 1).cyl((0, 0, .0125), (0, 0, .0175), .0013, .0019, STO_, 5), 0, .0006)


def trs(o, plny=True):
    """Hrozen vína (počátek = stopka v ruce, visí dolů); plny=False = oškubaná stopka."""
    q = random.Random(5)
    o.cyl((0, 0, .02), (0, 0, -.13), .0035, .002, STO_, 5)
    for i in range(30):
        z = -.012 - .0044 * i
        r_ = .046 * (1 - (i / 30) ** 1.7) + .004
        a = i * 2.4
        c = V((r_ * math.cos(a), r_ * math.sin(a), z + q.uniform(-.004, .004)))
        o.cyl((0, 0, z + .012), c * .8, .0012, .0010, STO_, 3)
        if plny:
            o.ball(c, (.0125, .0125, .0142), (HRO, HRO, HRO2)[i % 3], 1)
        else:
            o.ball(c * .85, (.0022,) * 3, STO_, 1)
    if plny:
        for sg in (-1, 1):
            o.poly([(0, 0, .010), (sg * .030, -.018, .020), (sg * .062, -.004, .012), (sg * .050, .020, -.004), (sg * .022, .018, .004)], LIS_)
    return o


vec("trs", trs(Obj("trs")), 0, .0015), vec("stopka", trs(Obj("stopka"), False), 0, 0)


def cepice_kuzel(o, c1, c2, c3, R=.080, H=.215):
    """Párty čepička: kužel s barevnou spirálou, třásněmi a bambulí."""
    n, m = 14, 5
    p = lambda a, u: (R * (1 - u) * math.cos(a), R * (1 - u) * math.sin(a), H * u)
    for j in range(m):
        for i in range(n):
            a, b, u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, j / m, (j + 1) / m
            o.poly([p(a, u), p(b, u), p(b, v), p(a, v)] if j < m - 1 else [p(a, u), p(b, u), (0, 0, H)], c2 if (i + 2 * j) % 7 < 2 else c1)
    rot(o, [(R * 1.05, -.008), (R * 1.09, .008), (R * .93, .022)], c3, n)
    for i in range(14):
        a, e = i * 2.4, -.5 + 2 * (i / 14)
        o.cyl((0, 0, H), (.044 * math.cos(a) * math.cos(e), .044 * math.sin(a) * math.cos(e), H + .012 + .040 * math.sin(e)), .006, .002, (c3, BIL)[i % 3 == 0], 4)
    return o.ball((0, 0, H), (.017,) * 3, c3, 1)


for n_, b_ in dict(J=(MOD_, ZLA, CEL), M=(CEL, BIL, ZLA), K=(TYR_, ZLU, RUZ), A=(FIA_, ZLA, TYR_)).items():
    vec("cep" + n_, cepice_kuzel(Obj("cep" + n_), *b_), 0, .002)
CEP_KDE = dict(J=((.02, .012, 1.915), (-6, 8)), M=((-.02, .012, 1.815), (-6, -9)), K=((.015, .012, 1.262), (-4, 10)))
cepicky = lambda *Q: [dej("cep" + q.druh, na_kost(q, "head", CEP_KDE[q.druh][0], R4(CEP_KDE[q.druh][1][0], "X") @ R4(CEP_KDE[q.druh][1][1], "Y"))) for q in Q]


def cep_a(vel=.62):
    dej("cepA", na_kocce((0, -.142, .452), R4(6, "X") @ R4(5, "Y") @ Z4(vel)))


# plechovka s dvanácti oloupanými kuličkami (tak se ve Španělsku opravdu prodávají)
PLE, PLE2, ETI = ma("plech", "#D9DEE6", .22, .85), ma("plech2", "#A9B2C0", .28, .8), ma("etiketa", "#C91F37", .5)
g_ = rot(Obj("plechovka"), [(0, 0), (.050, 0), (.054, .004), (.052, .008), (.052, .046), (.055, .050), (.050, .052), (.048, .046), (.048, .014), (0, .014)], PLE, 24)
g_ = rot(g_, [(.0528, .010), (.0528, .044)], ETI, 24)
D.text(g_, "12 UVAS", .021, T(0, 0, .020) @ R4(90, "X"), BIL, lambda p: V((.0536 * math.sin(p.x / .0536), -.0536 * math.cos(p.x / .0536), p.z)))
vec("plechovka", g_, 0, .0016)
g_ = Obj("vicko")                                              # stočené víčko se žebrováním a kroužkem
for i_ in range(10):
    a0_, a1_ = i_ * 17, (i_ + 1) * 17
    f_ = lambda a: V((0, .047 + .034 * math.sin(rad(a)) - .010, .050 + .034 * (1 - math.cos(rad(a)))))
    for sx_, ex_ in ((-1, 1),):
        s0_, s1_ = .047 * math.sin(rad(18 + 144 * i_ / 10)), .047 * math.sin(rad(18 + 144 * (i_ + 1) / 10))
        p_, q_ = f_(a0_), f_(a1_)
        g_.poly([(-s0_, *p_.yz), (s0_, *p_.yz), (s1_, *q_.yz), (-s1_, *q_.yz)], (PLE, PLE2)[i_ % 2])
vec("vicko", g_.cyl((-.008, .052, .112), (.008, .052, .112), .0035, .0035, PLE2, 6), 0, .0012)
OLI, OLI2, PAPR = ma("oliva", "#7C8C2A", .25), ma("oliva2", "#64731F", .25), ma("paprika", "#E2412B", .4)
g_ = rot(Obj("olivy"), [(0, 0), (.036, 0), (.040, .006), (.040, .070), (.032, .082), (.032, .090)], ma("sklo_oliv", "#C9DE8E", .1, em=.10), 14)
g_ = rot(g_, [(.036, .088), (.037, .104), (0, .106)], CEL, 14)
g_.box((0, -.0402, .038), (.052, .003, .036), BIL)
D.text(g_, "OLIVY", .0165, T(0, -.0422, .038) @ R4(90, "X"), OLI2)
vec("olivy", g_, 0, .0015)
vec("oliva", Obj("oliva").ball((0, 0, 0), (.0125, .0125, .0155), OLI, 2).ball((0, 0, .0145), (.0045, .0045, .003), PAPR, 1), 0, .0008)
MIS, MIS2 = ma("miska", "#E8B23A", .3, .6), ma("miska2", "#C21F36", .5)
for n_ in "JMK":                                               # kornoutek s kuličkami
    g_ = rot(Obj("miska" + n_), [(0, 0), (.022, 0), (.036, .062), (.034, .062), (.020, .006)], MIS, 12)
    g_ = rot(g_, [(.0275, .020), (.0325, .042)], MIS2, 12)
    for i_ in range(9):
        kulicka(g_, (.020 * math.cos(i_ * 2.4) * (i_ > 0), .020 * math.sin(i_ * 2.4) * (i_ > 0), .060 + .012 * (i_ < 3)), .0115, i_ % 3 == 1)
    vec("miska" + n_, g_, 0, .0015)
# velké stopky s číslem 36
g_ = rot(Obj("stopky"), [(0, -.012), (.060, -.012), (.064, 0), (.060, .012), (.053, .012), (.053, .006), (0, .006)], CEL, 28)
g_ = rot(g_, [(0, .0065), (.0525, .0065)], BIL, 28)
g_.cyl((0, .062, 0), (0, .076, 0), .008, .008, PLE, 8).cyl((0, .076, 0), (0, .086, 0), .013, .013, ZLA, 10)
for sg_ in (-1, 1):
    g_.cyl((sg_ * .044, .046, 0), (sg_ * .054, .057, 0), .006, .006, PLE, 6)
for i_ in range(12):
    a_ = 2 * math.pi * i_ / 12
    g_.box((.045 * math.sin(a_), .045 * math.cos(a_), .0072), (.0035 if i_ % 3 else .005, .009, .001), CRN, rz=-math.degrees(a_))
D.text(g_, "36", .046, T(0, -.004, .0078), CEL)
vec("stopky", g_, 0, .0018)
vec("rucicka", Obj("rucicka").box((0, .018, .0092), (.0045, .044, .0015), CRN).cyl((0, 0, .008), (0, 0, .0105), .006, .006, ZLA, 8), 0, 0)
CITRON = ma("trubka_f", "#FFD23F", .4)
g_ = Obj("frkacka").cyl((0, 0, 0), (0, -.075, 0), .008, .011, CEL, 8).cyl((0, .0, 0), (0, .018, 0), .006, .005, BIL, 8)      # frkačka: náustek k puse, ruličku rozvine smích
vec("frkacka", g_, 0, .001)


# ============================================================================ konfety a jiskry
class Konfety:
    """Barevné obdélníčky: výbuch z místa, víření a pomalý pád; jedna síť s osmi barvami."""
    def __init__(self, jm, n, vel=.012, barvy=PARTY, seme=3):
        self.n, self.vel, self.B = n, vel, np.random.default_rng(seme).random((n, 7))
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (4 * n), [], [[4 * i + j for j in range(4)] for i in range(n)])
        for m in barvy:
            self.me.materials.append(m)
        self.me.polygons.foreach_set("material_index", [i % len(barvy) for i in range(n)])
        self.o = bpy.data.objects.new("V_" + jm, self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = False
        VECI[jm] = self.o
        do_svetla(self.o)

    def _sit(self, P, t, r_):
        B = self.B
        a, b = 2 * np.pi * B[:, 3] + t * (3 + 7 * B[:, 4]), 2 * np.pi * B[:, 5] + t * (2 + 6 * B[:, 6])
        u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        v = np.stack([-np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], 1)
        r_ = np.asarray(r_)[:, None] * self.vel
        self.me.vertices.foreach_set("co", np.stack([P + u * r_ + v * r_ * .6, P - u * r_ + v * r_ * .6, P - u * r_ - v * r_ * .6, P + u * r_ - v * r_ * .6], 1).ravel())
        self.me.update()

    def vybuch(self, t, t0, c, smer_=(0, 0, 1), sila=3., rozptyl=.6, zem=0., g=2.2):
        """Prásknutí v t0 z bodu c směrem smer_; vzduch je zbrzdí a pak se snášejí."""
        u, B = t - t0, self.B
        self.o.hide_render = u < 0
        if u < 0:
            return
        d = V(smer_).normalized()
        e = np.array(d) + rozptyl * (B[:, :3] * 2 - 1)
        s = sila * (.35 + .65 * B[:, 3:4])
        P = np.array(V(c)) + e * s * (1 - math.exp(-2.6 * u)) / 2.6 - np.array([0, 0, .5 * g * u * u / (1 + .8 * u)]) + .05 * np.stack([np.sin(u * 5 + B[:, 4] * 30), np.cos(u * 4 + B[:, 5] * 30), 0 * B[:, 0]], 1) * min(1, u)
        P[:, 2] = np.maximum(P[:, 2], zem + .004)
        self._sit(P, t, np.ones(self.n))

    def padani(self, t, stred, D_=(3., 3., 3.), v=.55, zem=0.):
        """Snášejí se v kvádru kolem místa stred."""
        B = self.B
        self.o.hide_render = False
        c = np.array(V(stred))
        P = np.stack([(B[:, 0] - .5) * D_[0] + .10 * np.sin(t * 2.2 + B[:, 3] * 40), (B[:, 1] - .5) * D_[1] + .10 * np.sin(t * 1.9 + B[:, 4] * 40), (B[:, 2] * D_[2] - v * t * (.7 + .6 * B[:, 5])) % D_[2] - D_[2] / 2], 1) + c
        self._sit(P, t, P[:, 2] > zem)

    def vir(self, t, stred, r0, h, ot, sila=1.):
        """Víří do spirály (kouzlo): r0 poloměr, h výška sloupce, ot otáčky za vteřinu."""
        B = self.B
        self.o.hide_render = False
        u = (B[:, 0] + t * (.5 + .4 * B[:, 1])) % 1
        a = 2 * np.pi * (B[:, 2] + ot * t * (1.2 - .5 * u))
        r_ = r0 * (1 - u) ** .8 * (.5 + .7 * B[:, 3])
        P = np.array(V(stred)) + np.stack([r_ * np.cos(a), r_ * np.sin(a) * .8, h * (1 - u) * (.4 + .6 * B[:, 4])], 1)
        self._sit(P, t, sila * np.minimum(1, 6 * u) * np.minimum(1, 5 * (1 - u)))


KONF = Konfety("konfety", 420)
JISK = Konfety("jiskry", 260, .0042, (ma("jiskra1", "#FFE08A", em=5.), ma("jiskra2", "#FFFFFF", em=5.), ma("jiskra3", "#FFB347", em=4.)), 5)
JISK.o.visible_diffuse = False
for m_ in JISK.me.materials:
    m_.cycles.emission_sampling = "NONE"


# ============================================================================ ohňostroj (podle silvestr_svet, přenesený do vlastní třídy)
class Ohen:
    """Jedna světlice: čárky letí ze středu, brzdí je vzduch, táhne tíha a za hlavičkou zůstává ohnutý ocásek."""
    F = np.array([(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)])

    def __init__(self, jm, n, zrno=0):
        q, i = np.random.default_rng(zrno), np.arange(n) + .5
        z, a = 1 - 2 * i / n, math.pi * (1 + 5 ** .5) * i
        self.d = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1) + q.normal(0, .07, (n, 3))
        self.s, self.n, self.em = .82 + .22 * q.random(n), n, []
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -90)] * (5 * n), [], (self.F[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3).tolist())
        for c in range(2):
            m = bpy.data.materials.new(f"{jm}_{c}")
            m.use_nodes = True
            m.node_tree.nodes.clear()
            o_, e_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"), m.node_tree.nodes.new("ShaderNodeEmission")
            m.node_tree.links.new(e_.outputs[0], o_.inputs[0])
            m.cycles.emission_sampling = "NONE"
            self.me.materials.append(m)
            self.em.append(e_)
        self.me.polygons.foreach_set("material_index", [0, 0, 0, 1, 1, 1] * n)
        self.o = bpy.data.objects.new("V_" + jm, self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False
        VECI[jm] = self.o

    def set(self, u, kde, R, barva, dol=1.7, g=.16, tl=.016, ocas=.26, sila=3.):
        """u = čas od výbuchu; vrací okamžitý jas 0–1."""
        self.o.hide_render = not 0 <= u < dol
        if self.o.hide_render:
            return 0.
        d = self.d * self.s[:, None]
        f = lambda x: (1 - np.exp(-3.4 * x)) / (1 - math.exp(-3.4 * 1.2))
        p = lambda x: np.array(kde) + d * R * f(x) - np.array([0, 0, .5 * g * R * x * x * 2])
        a, b, v = p(u), p(max(0., u - ocas * min(1, .35 + u))), u / dol
        w_, e = tl * R * max(.12, 1 - v ** 2.2), a - b
        L_ = np.linalg.norm(e, axis=1, keepdims=True)
        e = np.where(L_ > 1e-5, e / np.maximum(L_, 1e-5), np.array([0, 0, 1.]))
        s1 = np.cross(e, np.array([.3, .9, .2]))
        s1 /= np.maximum(np.linalg.norm(s1, axis=1, keepdims=True), 1e-5)
        s2, h = np.cross(e, s1), a - e * w_ * 1.6
        self.me.vertices.foreach_set("co", np.stack([b, h + s1 * w_, h + (-.5 * s1 + .87 * s2) * w_, h + (-.5 * s1 - .87 * s2) * w_, a + e * w_ * .6], 1).ravel())
        self.me.update()
        jas, c = (1 - v ** 3), srgb(barva)
        for e_, x, bile in zip(self.em, (.85, 1.6), (.0, .45)):
            e_.inputs[0].default_value, e_.inputs[1].default_value = (*[y * (1 - bile) + bile for y in c[:3]], 1), sila * x * jas + .02
        return jas * (.55 + .9 * math.exp(-6 * u))


OHNE = [Ohen(f"ohen{i}", 90, i) for i in range(7)]
SV_OHEN = lampa("Sv_ohen", "AREA", (0, 0, 5), (0, 0, 0), 0, "#FFFFFF", size=3.)
SV_OHEN.visible_glossy = False


def palba(t, vybuchy, svetlo=None, energie=0., cil=(0, 0, 0)):
    """vybuchy = [(čas, místo, poloměr, barva)]; svetlo = kde se rozsvítí odlesk výbuchů."""
    volne, sv = iter(OHNE), np.zeros(3)
    for t0, kde, R, b in vybuchy:
        if 0 <= t - t0 < 1.7:
            o = next(volne, None)
            if o:
                sv += np.array(srgb(b)[:3]) * o.set(t - t0, kde, R, b)
    e = float(sv.max())
    if svetlo and e > 0:
        SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = svetlo, energie * min(1.5, e), tuple(sv / max(e, 1e-6))
        SV_OHEN.rotation_euler = (V(cil) - V(svetlo)).to_track_quat("-Z", "Y").to_euler()


# ============================================================================ tři sněžítka na komodě
R_SKLA, Z_STRED, Z_ZEM = .085, .118, .088                      # poloměr skla, výška jeho středu a země uvnitř nad komodou
KOMODA = .660
SKLO = sklo("snezitko_sklo", "#CFE4FF", .34, .04)
SNIH_ = [ma("sn_snih", "#F4F8FF", .8), ma("sn_snih2", "#C9D8F2", .85)]
SNEZITKA = {}                                                  # dil → (objekty, jejich místa vůči spodku podstavce)


def podstavec(jm, nap, b1, b2, b3):
    """Lakovaný podstavec s cedulkou."""
    g = rot(Obj("Snez_" + jm), [(0, 0), (.080, 0), (.084, .006), (.080, .014), (.074, .018), (.070, .040), (.076, .050), (.078, .058), (.070, .064), (0, .064)], b1, 28)
    rot(g, [(.0835, .0035), (.0850, .006), (.0835, .0085)], b2, 28), rot(g, [(.0768, .0515), (.0795, .054), (.0768, .0565)], b2, 28)
    f = lambda p: V((.0745 * math.sin(p.x / .0745), -.0745 * math.cos(p.x / .0745), p.z))
    n = 10
    for i in range(n):
        a, b = -.050 + .100 * i / n, -.050 + .100 * (i + 1) / n
        g.poly([f(V((a, 0, .0195))), f(V((b, 0, .0195))), f(V((b, 0, .0400))), f(V((a, 0, .0400)))], b2)
        g.poly([f(V((a * .97, 0, .0208))) * 1.004, f(V((b * .97, 0, .0208))) * 1.004, f(V((b * .97, 0, .0387))) * 1.004, f(V((a * .97, 0, .0387))) * 1.004], b3)
    for i in range(16):                                        # knoflíčky kolem dokola
        a = 2 * math.pi * (i + .5) / 16
        if math.cos(a) < .62:
            g.ball((.0715 * math.sin(a), -.0715 * math.cos(a), .030), (.0038,) * 3, b2, 1)
    D.text(g, nap, .0125, T(0, 0, .0298) @ R4(90, "X"), b1, lambda p: f(p) * 1.012)
    return g


def snezitko(jm, nap, b1, b2, b3, uvnitr):
    """Podstavec, sklo a obsah (funkce uvnitr(o) staví do tvaru se zemí v z = 0 a poloměrem .078, nebo seznam hotových objektů)."""
    p = podstavec(jm, nap, b1, b2, b3).done()
    obrys(p, .0016)
    s = rot(Obj("Sklo_" + jm), [(R_SKLA * math.cos(rad(a)), Z_STRED + R_SKLA * math.sin(rad(a))) for a in range(-38, 91, 8)], SKLO, 32).done()
    for q in s.data.polygons:
        q.use_smooth = True
    s.visible_shadow = s.visible_diffuse = False
    z = rot(Obj("Zem_" + jm), [(0, Z_ZEM - .001), (.060, Z_ZEM - .002), (.0765, Z_ZEM - .006), (.074, .066), (0, .066)], SNIH_[0], 28).done()
    L = [p, s, z]
    if callable(uvnitr):
        o = Obj("Obsah_" + jm)
        uvnitr(o)
        o = o.done()
        o.data.transform(T(0, 0, Z_ZEM))
        L.append(o)
    for o in L:
        do_svetla(o)
    SNEZITKA[jm] = [(o, o.matrix_world.copy()) for o in L]


def polozit(jm, M):
    """Sněžítko na místě M (spodek podstavce)."""
    for o, m in SNEZITKA[jm]:
        o.matrix_world, o.hide_render = M @ m, False


def strom_mini(o, x, y, v, m1, m2):
    o.cyl((x, y, 0), (x, y, v * .3), .0014, .0012, DRV, 5)
    for i in range(3):
        o.cyl((x, y, v * (.2 + .24 * i)), (x, y, v * (.55 + .24 * i)), v * (.30 - .07 * i), .0004, (m1, m2)[i % 2], 7)


def obsah_jp(o):
    """Japonsko: pagoda, červená brána torii, Fudži a zasněžené borovice."""
    CR, TM, KR, SV = ma("jp_cervena", "#E2442B", .5), ma("jp_strecha", "#3A4668", .6), ma("jp_krem", "#F8EED1", .7), ma("jp_svit", "#FFC46A", em=2.4)
    rot(o, [(.040, -.002), (.026, .022), (.013, .044), (.008, .046)], ma("jp_fudzi", "#6F86B8", .8), 11, (.012, .034, 0)), rot(o, [(.0175, .0365), (.0135, .0455), (.0085, .0475), (0, .0465)], SNIH_[0], 11, (.012, .034, 0))
    for i in range(4):
        z, s = .003 + .0145 * i, .017 - .0024 * i
        o.box((.030, .002, z + .004), (s, s, .0095), CR).box((.030, .002 - s / 2 - .0002, z + .0045), (s * .55, .0004, .0050), SV).box((.030, .002, z + .0095), (s * 1.30, s * 1.30, .0012), KR)
        for a in range(4):
            c, q = V((.030, .002, z + .0098)), Rz(90 * a)
            o.poly([c + q @ V((-s * .98, -s * .98, .0008)), c + q @ V((0, -s * .86, -.0004)), c + q @ V((s * .98, -s * .98, .0008)), c + q @ V((s * .34, -s * .34, .0052)), c + q @ V((-s * .34, -s * .34, .0052))], (TM, SNIH_[0])[a % 2 == 0 and i % 2 == 0])
    o.cyl((.030, .002, .058), (.030, .002, .072), .0009, .0004, ZLA, 5)
    for sg in (-1, 1):                                         # torii vpředu
        o.cyl((-.020 + sg * .0125, -.030, 0), (-.020 + sg * .0110, -.030, .0290), .0019, .0016, CR, 8)
    o.box((-.020, -.030, .0225), (.030, .0022, .0022), CR).box((-.020, -.030, .0300), (.037, .0030, .0028), CR).box((-.020, -.030, .0322), (.041, .0040, .0016), TM).box((-.020, -.0314, .0262), (.0034, .0006, .0052), ZLA)
    for x, y, v in ((-.048, .016, .030), (-.036, .036, .024), (.056, -.020, .022), (-.058, -.012, .018), (.048, .040, .026)):
        strom_mini(o, x, y, v, Z3, SNIH_[0])
    for x, y in ((.004, -.044), (.030, -.040)):                # kamenné lucerny
        o.cyl((x, y, 0), (x, y, .007), .0015, .0012, OCL, 6).box((x, y, .0088), (.0042, .0042, .0036), SV).cyl((x, y, .0106), (x, y, .0132), .0042, .0006, OCL, 6)
    o.poly([(-.027, -.066, .0003), (-.013, -.066, .0003), (.016, -.012, .0003), (.006, -.010, .0003)], ma("jp_cesta", "#B9B4C6", .8))


def obsah_sk(o):
    """Skotsko: hrad na skále, chaloupka, pochodně a vřes."""
    KA, KA2, SV, VR = ma("sk_kamen", "#7D8294", .8), ma("sk_kamen2", "#5D6276", .85), ma("sk_svit", "#FFB04A", em=2.6), ma("sk_vres", "#8C5AA8", .9)
    q = random.Random(4)
    rot(o, [(.040, -.002), (.034, .012), (.028, .022), (0, .023)], KA2, 9, (.010, .020, 0))
    B = lambda x, y, z, dx, dy, dz: o.box((x, y, z), (dx, dy, dz), KA)
    B(.010, .020, .030, .038, .022, .018), B(-.010, .012, .035, .011, .011, .030), B(.030, .014, .038, .012, .012, .036), B(.014, .026, .045, .016, .013, .018)
    for x, y, z, s in ((-.010, .012, .050, .011), (.030, .014, .056, .012), (.014, .026, .054, .015)):
        for i in range(3):
            for j in range(3):
                if i != 1 or j != 1:
                    o.box((x + (i - 1) * s * .42, y + (j - 1) * s * .42, z + .0014), (s * .24, s * .24, .0032), KA2)
    for x, z in ((-.010, .038), (.030, .044), (.004, .032), (.018, .032), (.030, .034)):
        o.box((x, .0072 if x in (-.010, .030) else .0088, z), (.0026, .0012, .0040), SV)
    o.cyl((.014, .026, .054), (.014, .026, .070), .0006, .0005, PLE, 4).box((.0195, .026, .0670), (.011, .0006, .0056), MOD_).box((.0195, .0256, .0670), (.0122, .0004, .0010), BIL, ry=26).box((.0195, .0256, .0670), (.0122, .0004, .0010), BIL, ry=-26)
    o.box((-.032, -.026, .0050), (.020, .012, .010), KRE)      # chaloupka
    o.poly([(-.043, -.0328, .0096), (-.021, -.0328, .0096), (-.021, -.026, .0165), (-.043, -.026, .0165)], SNIH_[0]), o.poly([(-.043, -.0192, .0096), (-.043, -.026, .0165), (-.021, -.026, .0165), (-.021, -.0192, .0096)], KA2)
    o.box((-.032, -.0322, .0040), (.0040, .0010, .0074), CEL).box((-.0385, -.0322, .0052), (.0032, .0010, .0032), SV).box((-.0255, -.0322, .0052), (.0032, .0010, .0032), SV).box((-.024, -.026, .0175), (.0036, .0036, .007), KA2)
    for i in range(7):                                         # pochodně v zástupu
        x, y = .000 + .0085 * i, -.040 + .0035 * i - .010 * math.sin(i * .5)
        o.cyl((x, y, 0), (x, y, .0085), .0006, .0007, DRV, 4).ball((x, y, .0108), (.0018, .0018, .0030), SV, 1)
    for i in range(16):
        a = q.uniform(0, 6.28)
        r_ = q.uniform(.050, .068)
        o.ball((r_ * math.cos(a), r_ * math.sin(a), .001), (.0034, .0034, .0024), VR, 1)
    for x, y, v in ((-.052, .014, .024), (.058, -.002, .022), (-.040, .036, .020)):
        strom_mini(o, x, y, v, Z3, Z1)


snezitko("es", "MADRID", ma("pod_es", "#A5122A", .25), ZLA, KRE, None)      # obsah dodá svět filmu
snezitko("jp", "JAPONSKO", ma("pod_jp", "#1D2F5C", .25), ZLA, KRE, obsah_jp)
snezitko("sk", "SKOTSKO", ma("pod_sk", "#14533F", .25), ZLA, KRE, obsah_sk)
MISTA = {"es": V((.165, 2.325, KOMODA)), "jp": V((.435, 2.345, KOMODA)), "sk": V((.700, 2.325, KOMODA))}
KOCKA_K = V((-.105, 2.40, KOMODA))                             # Arny sedí na komodě vedle nich
do_rady = lambda *jm: [polozit(n, T(MISTA[n]) @ R4({"es": 0, "jp": 6, "sk": 12}[n])) for n in jm or SNEZITKA]


# ============================================================================ večerní obývák: světýlka, vlaječky, balónky, stolek
ZAR = [ma(f"zarovka{i}", c, .3, em=5.) for i, c in enumerate(("#FFC861", "#FF5A4A", "#57D98A", "#5AA8FF", "#FF7AC0"))]
for m_ in ZAR:
    m_.cycles.emission_sampling = "NONE"


def vyzdoba():
    g, f = Obj("Svetylka"), Obj("Vlajky")
    ret = lambda a, b, pr, n: [V(a).lerp(V(b), i / n) - V((0, 0, pr * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for a, b, pr, n in (((-.62, 2.55, 2.42), (.92, 2.55, 2.50), .22, 15), ((.92, 2.44, 2.44), (2.55, 2.44, 2.44), .20, 16), ((2.55, 2.44, 2.44), (4.25, 2.44, 2.46), .20, 16), ((-4.2, 2.55, 2.50), (-.62, 2.55, 2.42), .20, 26)):
        P_ = ret(a, b, pr, n)
        for q, r_ in zip(P_, P_[1:]):
            g.cyl(q, r_, .0035, .0035, CRN, 4)
        for i, q in enumerate(P_[1:-1]):
            g.cyl(q, q - V((0, 0, .022)), .006, .007, CRN, 5).ball(q - V((0, 0, .040)), (.0125, .0125, .020), ZAR[i % 5], 1)
    hot("vyzdoba", g, stin=False)
    for a, b, pr, n in (((-.55, 2.50, 2.20), (.90, 2.50, 2.30), .16, 9), ((1.0, 2.36, 2.62), (4.3, 2.36, 2.62), .30, 19)):
        P_ = ret(a, b, pr, n)
        for i, (q, r_) in enumerate(zip(P_, P_[1:])):
            f.cyl(q, r_, .0025, .0025, BIL, 4)
            c, d = q.lerp(r_, .12), q.lerp(r_, .88)
            f.poly([c, d, q.lerp(r_, .5) - V((0, .012 * (-1) ** i, .135))], PARTY[i % 7]), f.poly([d, c, q.lerp(r_, .5) - V((0, .012 * (-1) ** i, .135))], PARTY[i % 7])
    hot("vyzdoba", f, stin=False)
    for x0, y0, sez in ((.86, 2.20, ((0, 0, 1.95, 0), (.17, -.05, 1.70, 1), (-.14, -.02, 1.66, 2), (.05, -.10, 1.46, 3))), (3.62, 1.95, ((0, 0, 1.98, 4), (-.22, .05, 1.78, 1), (.16, -.04, 1.72, 6), (-.08, -.08, 1.50, 2), (.14, .02, 1.42, 0)))):
        g = Obj("Balonky")
        for dx, dy, z, i in sez:
            c = V((x0 + dx, y0 + dy, z))
            g.ball(c, (.115, .115, .140), PARTY[i], 2).cyl(c - V((0, 0, .155)), c - V((0, 0, .136)), .014, .004, PARTY[i], 6)
            hadice(g, [tuple(c - V((0, 0, .15))), tuple(c.lerp(V((x0, y0, .7)), .5) + V((.03 * (-1) ** i, 0, 0))), (x0, y0, .55)], .0022, BIL, 4)
        g.cyl((x0, y0, .47), (x0, y0, .56), .045, .030, ZLA, 8)
        hot("balonky", g, 0, 1, .004)
    g = Obj("Hostina")                                         # na stolku: kbelík s dětským sektem, mísa brambůrků, talíř s jednohubkami
    rot(g, [(0, 0), (.062, 0), (.080, .125), (.084, .130), (.076, .130), (.060, .01)], PLE, 14, (2.18, .47, .387))
    g.cyl((2.19, .47, .42), (2.215, .475, .60), .034, .034, Z3, 10).cyl((2.215, .475, .60), (2.226, .477, .68), .034, .013, Z3, 10).cyl((2.226, .477, .68), (2.236, .479, .74), .0145, .0145, ZLA, 8)
    rot(g, [(0, 0), (.05, 0), (.105, .055), (.098, .055), (.045, .008)], CER, 16, (1.52, .33, .387))
    q = random.Random(7)
    for i in range(34):
        a, r_ = q.uniform(0, 6.28), .080 * q.random() ** .5
        g.ball((1.52 + r_ * math.cos(a), .33 + r_ * math.sin(a), .435 + .035 * (1 - r_ / .08) + q.uniform(0, .012)), (.020, .017, .004), (ZLU, ZLU2)[i % 2], 1)
    hot("hostina", g, 0, 1, .002)
    hot("lampy", Obj("Zarovka_p").ball((1.95, .2, 2.27), (.055,) * 3, ma("zarovka_p", "#FFD9A0", em=9.), 2), stin=False)


vyzdoba()
JMENOVKY = {"Gramofon"}                                        # co z obýváku po Silvestru není (překáželo by sněžítkům)
PRYC = {"lampa", "skrabadlo", "chodba", "okousane", "nic"}
LUSTR = lampa("Lustr_sv", "POINT", (1.95, .2, 2.05), (0, 0, 0), 95, "#FFC68A", shadow_soft_size=.16)
KOM_SV = lampa("Komoda_sv", "AREA", (-.35, 1.35, 1.95), (.25, 2.35, .75), 14, "#FFD0A0", size=.5)
NEB = V((.055, .080, .215))                                    # noční modř venku


def nalada_vecer(sila=1.):
    """Silvestrovská noc: venku modrá tma a svítící okna, uvnitř teplé lampy a barevná světýlka."""
    SL.data.energy, OBL.data.energy, OBK.data.energy, MESIC.data.energy, BATERKA.data.energy = 0, 22, 5, 0, 0
    OBL.data.color = OBK.data.color = srgb("#6F92FF")[:3]
    for s, c in VEN:
        teple = c.x > .8 and c.z < .25                         # okna domků zůstanou rozsvícená
        q = (1.5 * c.x, 1.25 * c.y, c.z, 1) if teple else (c.x * NEB.x * 1.6, c.y * NEB.y * 1.6, c.z * NEB.z * 1.6, 1)
        if hasattr(s, "default_value"):
            s.default_value = q
        else:
            s.color = q
    WB.inputs[0].default_value, WB.inputs[1].default_value = srgb("#7A6A92"), .55 * sila
    KLIC.data.color, LEM.data.color = srgb("#FFE0BC")[:3], srgb("#8FB2FF")[:3]
    LUSTR.data.energy, KOM_SV.data.energy = 95 * sila, 14 * sila


# ============================================================================ místa: doma / ve sněžítku
MESTO, SV_MESTA, SVETY = {}, {}, {"byt": W}                    # skupiny objektů města, jeho světla {objekt: energie}, obloha města SVETY["mesto"]


def scena(kde="byt", bez=()):
    """Co je v záběru: byt (se sněžítky na komodě), nebo město uvnitř; herce a rekvizity ukážou až hraj() a dej()."""
    byt = kde == "byt"
    for v in LIDE.values():
        for o in v:
            o.hide_render = o.hide_viewport = True
    for o in VECI.values():
        o.hide_render = True
    for n, v in SVET.items():
        h = not byt or n in PRYC or n in bez
        for o in v:
            o.hide_render = h or o.name in JMENOVKY
    for n, v in MESTO.items():
        h = byt or n in bez
        for o in v:
            o.hide_render = h
    for v in SNEZITKA.values():
        for o, _ in v:
            o.hide_render = True
    for o, e in SV_MESTA.items():
        o.data.energy = 0 if byt else e
    SV_OHEN.data.energy = 0
    sc.world = SVETY["byt" if byt else "mesto"]
    for q in (JD, MD, KD, J, M, K):
        q.arm.matrix_world = I4
    kam.data.clip_start = .012 if byt else .05
    if byt:
        nalada_vecer(), do_rady()
    else:
        for o in (SL, OBL, OBK, MESIC, BATERKA, LUSTR, KOM_SV):
            o.data.energy = 0


def zare_kamery(prah=1.35, sila=.75, vel=.55):
    """8 záře kolem světel a neonů."""
    g = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, go = (g.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for n, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", prah), ("Strength", sila), ("Size", vel), ("Saturation", 1.0)):
        next(i for i in gl.inputs if i.name == n).default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs[0]), g.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group, sc.render.use_compositing, sc.render.compositor_device = g, True, "CPU"


zare_kamery()


def zabery(Zb):
    """Vrátí funkci nastav(t): pustí záběr, do kterého čas t patří."""
    for (_, b, _), (c, _, _) in zip(Zb, Zb[1:]):
        assert abs(b - c) < 1e-6, (b, c)

    def nastav(t):
        for a, b, f in Zb:
            if a <= t < b or b >= KONEC and t >= a:
                SNEZ.set(t, .9), PRSL.set(t)
                for o in SVET.get("prach", ()):
                    o.hide_render = True
                return f(t)
    return nastav


PANO = os.path.join(HERE, "snezitko_textury", "pokoj_pano.png" if "pano" in sys.argv else "pokoj_pano.jpg")
if __name__ == "__main__" and "--" in sys.argv:
    co_ = sys.argv[sys.argv.index("--") + 1]
    if co_ == "pano":                                          # pohled ze sněžítka do pokoje = obloha nad městem
        scena()
        for v_ in SNEZITKA.values():
            for o_, _ in v_:
                o_.hide_render = True
        SNEZ.set(3.)
        for o_ in SVET["komoda"]:
            o_.hide_render = True
        kam.data.type, kam.data.panorama_type = "PANO", "EQUIRECTANGULAR"
        kam.location, kam.rotation_euler = MISTA["es"] + V((0, 0, Z_STRED)), (rad(90), 0, rad(-90))
        KLIC.data.energy, LEM.data.energy = 0, 0
        r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 2048, 1024, 100, 24
        sc.render.use_compositing = False
        os.makedirs(os.path.dirname(PANO), exist_ok=True)
        r.filepath = PANO
    else:
        scena()
        t_ = 1.
        vlasy(MD, lambda t: {**stuj(MD, 1.05, -.45, 6, L=(.20, -.30, 1.20), R=(-.10, -.42, 1.42), Rd=(.1, -.5, .8), pest=(20, 60)), **tvar(t, "M", .8)}, t_)
        hraj(JD, {**sed_gauc(JD, 2.32, t_), **tvar(t_, None, .9)}), hraj(KD, {**sed_gauc(KD, 1.62, t_), **tvar(t_, None, .9)})
        cepicky(MD, JD, KD), dej("velka", T(ruka(MD, "R") + V((0, -.03, .06))) @ Z4(1.6))
        arny(t_, KOCKA_K, -20), cep_a()
        for i_ in range(12):
            dej(f"kul{i_}", T(.72 + .06 * i_, -.60, 1.72 + .05 * math.sin(i_)) @ Z4(2.))
        if co_ == "komoda":
            kamera((.22, 1.30, .98), (.24, 2.35, .86), 44)
        else:
            kamera((1.28, -2.05, 1.42), (1.22, .6, 1.22), 52)
        svetla(1.5, 1.2)
        r.resolution_percentage, sc.cycles.samples = 50, 8
        r.filepath = sys.argv[-1]
    bpy.ops.render.render(write_still=True)
