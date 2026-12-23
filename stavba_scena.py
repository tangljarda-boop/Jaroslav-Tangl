"""
„Předsevzetí“ – YouTube Short 9:16, 60 s, 24 sn./s. Hrají Jardamodl (Jarpos do práce), Pepamodl a Arnymod v bagru.
Zimní ráno na staveništi před svítáním, vzpomínka v noci na ulici a v parku z Jardova pohledu.

Spuštění:  blender -b -P stavba_modely.py                    postaví modely (jednou)
           blender -b -P stavba_scena.py -- render 0 2       vyrenderuje každý 2. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20  (jen náhledy v daných sekundách)  SCALE=60 (procenta z 1080×1920)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "stavba_out"))
from stavba_mista import *          # noqa: E402,F403 – místa, obloha a s nimi herci i jadro3d

sc.cycles.use_light_tree = False                               # o třetinu rychlejší, rozdíl není vidět

# začátky vět a kdo mluví (V = vypravěč, P = Pepa, J = Jarda)
ZAC = [2.3, 4.9, 9.2, 10.7, 13.7, 15.2, 22.3, 24.6, 27.3, 33.9, 37.5, 44.6, 45.7, 53.75]
KDO = "VVVPJJPJJJJPJV"
I4 = Matrix.Identity(4)


# ============================================================================ pusa podle skutečné hlasitosti hlasu
def nacti_usta():
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "PJV"}
    for i, (z, c) in enumerate(zip(ZAC, KDO)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/stavba_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        n0 = round(z * FPS)
        u[c][n0:n0 + len(e)] = np.minimum(1, e / max(e.max() * .6, 1e-6))[:len(u[c]) - n0]
    return u


USTA = nacti_usta()


def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


# ============================================================================ herci a rekvizity
nacti("Jardamodl"), nacti("Jaramod"), nacti("Arnymod")
J, B, P, A = Muz("Jardamodl"), Muz("Jaramod"), Pepa(), Kocour()      # B = běžec z včerejší noci
VYSTROJ = oblec_kocoura(A)
me_ = B.body.data                                              # v tomhle videu i běžec bez šály a červeného nosu (jen v načtené kopii)
bm_, jm_ = bmesh.new(), [m.name.split(".")[0] if m else "" for m in me_.materials]
bm_.from_mesh(me_)
for f_ in bm_.faces:
    if jm_[f_.material_index] in ("jara_nos", "jara_tvare"):
        f_.material_index = jm_.index("muz_kuze")
bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if jm_[f.material_index] in ("jara_vinova", "jara_velbloudi") and abs(f.calc_center_median().x) < .3 and f.calc_center_median().z < 1.62], context="FACES")
bm_.to_mesh(me_)
bm_.free()
nacti("Jerab")
BAGR, AUTO = Bagr(), Popelar()
MIRY = {J: (.94, .12, .93, .31), B: (.94, .12, .93, .31), P: (.80, .095, .90, .30)}      # pánev, kotník, ruce podél těla (výška, šířka)
VIDET = {J: [J.body, J.face], B: [B.body, B.face], P: P.casti, A: [A.body, A.face, VYSTROJ]}

do_mista("Stavba", stavba)
do_mista("Ohen", plameny)
ULICE = do_mista("Ulice_noc", postav)
do_mista("Zast", zastavka, 31.0, -1.95)
do_mista("Park_noc", park)
HVEZDY, MESIC = hvezdy()
letavice()
VLOCKY = Roj("Vlocky", 900, mat("vlocka", "#FFFFFF", em=.45))
SNIH = Roj("Snih_leti", 420, mat("snih_leti", "#EDF3FF", em=.10), hruby=False)
JISKRY = Roj("Jiskry", 40, mat("jiskra", "#FFA63A", em=8))
PARA = Roj("Para", 90, mat("para", "#EEF2FC", em=.12), hruby=False)
PARA.me.polygons.foreach_set("use_smooth", [True] * len(PARA.me.polygons))
nt_ = bpy.data.materials["para"].node_tree                     # měkká pára: uprostřed hustší, k okraji mizí
tr_, em_, mx_, lw_, rm_ = (nt_.nodes.new("ShaderNode" + n) for n in ("BsdfTransparent", "Emission", "MixShader", "LayerWeight", "MapRange"))
em_.inputs[0].default_value, em_.inputs[1].default_value, lw_.inputs[0].default_value = srgb("#B9C6EA"), .62, .5
rm_.interpolation_type = "SMOOTHERSTEP"
rm_.inputs[1].default_value, rm_.inputs[2].default_value, rm_.inputs[3].default_value, rm_.inputs[4].default_value = .0, .95, .24, 0
nt_.links.new(lw_.outputs["Facing"], rm_.inputs[0])
nt_.links.new(rm_.outputs[0], mx_.inputs[0])
nt_.links.new(tr_.outputs[0], mx_.inputs[1])
nt_.links.new(em_.outputs[0], mx_.inputs[2])
nt_.links.new(mx_.outputs[0], next(q for q in nt_.nodes if q.type == "OUTPUT_MATERIAL").inputs[0])

CERNA, PAPIR = mat("r_cerna", "#171C2A", rough=.4), mat("r_papir", "#FFF6DC", em=.35)
MRKEV = Obj("Mrkev").cyl((0, 0, -.11), (0, 0, .07), .008, .030, mat("mrkev", "#FF7A14"), 8)
for w_ in range(5):
    MRKEV.cyl((0, 0, .06), (.05 * math.cos(w_ * 1.3), .05 * math.sin(w_ * 1.3), .17), .008, .014, mat("nat", "#4FA04A"), 5)
MRKEV = MRKEV.done()
HRNEK = Obj("Hrnek").cyl((0, 0, -.05), (0, 0, .055), .038, .044, mat("hrnek", "#D8372F", rough=.35), 12).cyl((0, 0, .050), (0, 0, .0565), .038, .038, mat("kava", "#3A2016", rough=.1), 12).box((0, .058, .0), (.014, .034, .06), mat("hrnek", "#D8372F", rough=.35)).done()
PIVO = Obj("Pivo").cyl((0, 0, 0), (0, 0, .19), .050, .056, mat("pivo", "#F2A51E", rough=.08, em=.55), 14).cyl((0, 0, .185), (0, 0, .225), .057, .060, mat("pena", "#FFF9EA", em=.25), 14).box((0, -.080, .105), (.022, .05, .13), mat("sklo", "#CFE3F2", rough=.08))
for w_ in range(6):
    PIVO.ball((.034 * math.cos(w_), .034 * math.sin(w_), .228), (.026, .026, .018), mat("pena", "#FFF9EA", em=.25), 1)
PIVO = PIVO.done()
HODINKY = Obj("Hodinky").box((0, 0, -.010), (.150, .092, .022), CERNA).box((0, 0, .002), (.130, .074, .004), mat("displej", "#0E2A3A", em=.3)).box((.0, 0, -.03), (.10, .10, .05), CERNA).done()
napis("Hod_t", "3,00 km", .036, (0, .010, .006), mat("disp_t", "#7CFFB0", em=2.2), (0, 0, 0), HODINKY)
napis("Hod_t2", "VČERA 21:47", .0145, (0, -.024, .006), mat("disp_t2", "#BFEFFF", em=1.2), (0, 0, 0), HODINKY)
LISTEK = Obj("Listek").box((0, 0, 0), (.20, .112, .002), PAPIR).box((-.078, 0, .0015), (.026, .112, .002), mat("r_pruh", "#D8372F", em=.2)).done()
napis("Lis_t", "JÍZDENKA", .029, (.014, .022, .003), CERNA, (0, 0, 0), LISTEK)
napis("Lis_t2", "BUS  1 zóna", .021, (.014, -.020, .003), CERNA, (0, 0, 0), LISTEK)
ZIDKA = Obj("Zidka").box((0, 0, .42), (2.6, .34, .84), CIHLA).box((0, 0, .87), (2.7, .42, .10), SN[0]).done()


def cepice_snehu(n, r_):
    o = Obj(n)
    for i, (x, y, z, q) in enumerate(((0, 0, 0, 1.), (.55, .1, -.10, .55), (-.5, -.2, -.10, .6), (.1, .55, -.12, .6), (-.1, -.6, -.14, .5))):
        o.ball((x * r_, y * r_, z * r_), (q * r_, q * r_, q * r_ * .62), SN[i % 2], 2)
    return o.done()


CS = {q: [cepice_snehu(f"Snih_{n}{i}", v) for i, v in enumerate((.135, .085, .085))] for q, n in ((J, "J"), (P, "P"))}
HROMADA = Obj("Hromada")
rr_ = random.Random(4)
NX_, NY_ = 24, 15                                              # hromada, ze které jim koukají jen hlavy (počátek mezi nimi na zemi)
G2 = [[(x_ := -2.1 + 4.2 * (i_ + rr_.uniform(-.3, .3) * (0 < i_ < NX_)) / NX_, y_ := -1.35 + 2.7 * (j_ + rr_.uniform(-.3, .3) * (0 < j_ < NY_)) / NY_,
        1.30 * math.exp(-(abs(x_) / 1.62) ** 5 - (abs(y_) / .86) ** 3) * (1 - .13 * math.cos(x_ * 3.4) - .10 * rr_.random()) - .02) for i_ in range(NX_ + 1)] for j_ in range(NY_ + 1)]
for j_ in range(NY_):
    for i_ in range(NX_):
        q_ = (G2[j_][i_], G2[j_][i_ + 1], G2[j_ + 1][i_ + 1], G2[j_ + 1][i_])
        HROMADA.poly(q_[:3], SN[(i_ * 7 + j_ * 3) % 4 == 0]).poly((q_[0], q_[2], q_[3]), SN[0])
for i_ in range(26):                                           # hrudky na úpatí
    w_, v_ = rr_.uniform(0, 2 * math.pi), rr_.uniform(.05, .15)
    HROMADA.ball((1.95 * math.cos(w_) * rr_.uniform(.85, 1.1), 1.12 * math.sin(w_) * rr_.uniform(.85, 1.15), v_ * .5), (v_, v_, v_ * .8), SN[0], 1)
HROMADA = HROMADA.done()
KOPA = Obj("Kopa").ball((0, 0, 0), (.50, .42, .17), SN[0]).ball((.34, .2, 0), (.34, .30, .12), SN[1]).ball((-.36, -.1, 0), (.32, .30, .13), SN[1]).done()
KOULE = Obj("Koule").ball((0, 0, 0), (.46, .52, .95), mat("snih_let", "#EAF1FF", em=.62), 2).done()      # sníh, který trefí objektiv
TMA = Obj("Tma").ball((0, 0, 0), (.6, .6, .6), mat("tma", "#020204"), 2).done()
REKV = [KOULE, TMA, MRKEV, HRNEK, PIVO, HODINKY, *HODINKY.children, LISTEK, *LISTEK.children, ZIDKA, HROMADA, KOPA, *CS[J], *CS[P]]

# ============================================================================ světla
S_REF = lampa("Reflektor", "SPOT", (-4.3, -1.3, 3.4), (.4, 3.4, 1.0), 1500, "#FFE2B4", spot_size=rad(74), spot_blend=.5, shadow_soft_size=.10)
S_BRANA = lampa("Reflektor2", "SPOT", (8.1, 12.6, 3.5), (1.6, 5.0, .7), 1300, "#FFD79A", spot_size=rad(70), spot_blend=.5, shadow_soft_size=.10)
S_BAGR = [lampa(f"Bagr_sv{i}", "SPOT", (0, 0, 0), (0, -1, 0), 420, "#FFF0CC", spot_size=rad(58), spot_blend=.6, shadow_soft_size=.05) for i in (0, 1)]
S_KAB = lampa("Kabina_sv", "AREA", (0, 0, 0), (0, 0, -1), 14, "#FFD9A0", size=.6)
S_OHEN = lampa("Ohen_sv", "POINT", (OHEN[0], OHEN[1], 1.35), (0, 0, 0), 60, "#FF8A2E", shadow_soft_size=.16)
S_USVIT = lampa("Usvit", "SUN", (0, 0, 0), (-1, -.16, -.17), 1.0, "#FFB79A", angle=.05)
S_MESIC = lampa("Mesic_sv", "SUN", (0, 0, 0), (-.45, -.35, -.8), .38, "#9DB8FF", angle=.03)
S_VYPLN = lampa("Vypln", "AREA", (0, -3, 2), (0, 0, 1), 0, "#C9D8FF", size=1.6)
S_LUC = [lampa(f"Lucerna_sv{i}", "POINT", (0, 0, 3), (0, 0, 0), 0, "#FFC16E", shadow_soft_size=.12) for i in range(3)]
S_BRZDY = lampa("Brzdy_sv", "AREA", (0, 0, 1), (0, 0, 0), 0, "#FF2E20", size=1.2)
S_MAJAK = lampa("Majak_sv", "POINT", (0, 0, 3), (0, 0, 0), 0, "#FF8A1A", shadow_soft_size=.15)
KUZ = [paprsky(f"Kuzel_ref{i}", 4.6, .20, 1.9, "#FFE6B8", .22) for i in (0, 1)]
for k_, s_ in zip(KUZ, (S_REF, S_BRANA)):
    k_.location, k_.rotation_euler = s_.location, s_.rotation_euler
KUZ_B = [paprsky(f"Kuzel_bagr{i}", 3.6, .09, .8, "#FFF0CC", .26) for i in (0, 1)]
zare()
OBL, SNH = [], []                                              # obláčky páry a letící sníh tohoto snímku


def namir(o, kde, cil, e=None, barva=None, size=None):
    o.location, o.rotation_euler = kde, (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()
    if e is not None:
        o.data.energy = e
    if barva:
        o.data.color = srgb(barva)[:3]
    if size:
        o.data.size = size


# ============================================================================ pohyb postav
def ukaz(q, *o):
    for x in VIDET.get(q, [q]) + list(o):
        x.hide_render = False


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


def dech(t, kde, smer, per=1.7, f=0., v=1.):
    """Obláček dechu u pusy."""
    a = ((t + f) % per) / per
    for i in range(3):
        u = a * 1.5 - i * .12
        if 0 < u < 1:
            OBL.append((V(kde) + V(smer) * (.05 + .30 * u) + V((.02 * i, .015 * i, .10 * u * u)), v * (.016 + .055 * u) * math.sin(math.pi * u) ** .6))


def pusa(q):
    return q.bod("head", (0, -.17, 1.60 if q is not P else 1.56))


def na_kost(o, q, kost, off, s=1.):
    o.hide_render = s < .02
    o.matrix_world = T(*q.bod(kost, off)) @ q.G[kost].to_4x4() @ Matrix.Diagonal((*(max(s, .001),) * 3, 1))


def zasnezen(q, w):
    """Sníh na helmě a ramenou."""
    v = 2.005 if q is J else 1.95
    for o, (kost, off) in zip(CS[q], (("head", (.0, .01, v)), ("chest", (.13, .02, 1.49 if q is J else 1.44)), ("chest", (-.13, .02, 1.49 if q is J else 1.44)))):
        na_kost(o, q, kost, off, w)


def tvar_J(t, **kw):
    """Jarda: napůl zavřené oči, unavená obočí, pusa podle hlasu."""
    u = usta(t, "J")
    d = dict(Mrk=max(.36, mrk(t, *np.arange(1.2, 60, 2.9))), Udiv=.85 * u, OboNahoru=.45)
    d.update(kw)
    return d


def tvar_P(t, **kw):
    u = usta(t, "P")
    d = dict(prekvapeni=.62 * u, radost=.30 * (1 - u), zavrene_oci=mrk(t, *np.arange(2.0, 60, 3.3)))
    d.update(kw)
    return d


def smich(t, t0, sila=1.):
    """Otřásání smíchem: 0…1."""
    return sila * min(1, max(0, (t - t0) * 3)) * (.5 + .5 * math.sin((t - t0) * 2 * math.pi * 4.6))


# ============================================================================ sníh ze lžíce
G_ = 9.81
rs_ = np.random.default_rng(3).random((420, 7))


def vysyp(t, t0, odkud, n=300, dl=.55, sir=(.55, .42), rychl=(0, 0, 0), stit=(), zem=.0):
    """Sníh padá ze lžíce volným pádem; stit = [(x, y, z, poloměr)] hlavy a ramena, od kterých se odrazí."""
    o = V(odkud)
    for i in range(n):
        q = rs_[i]
        s = t - t0 - dl * q[0]
        if s <= 0:
            continue
        p = [o.x + (q[1] - .5) * 2 * sir[0] + rychl[0] * s, o.y + (q[2] - .5) * 2 * sir[1] + rychl[1] * s, o.z + (q[3] - .5) * .3 + rychl[2] * s - G_ / 2 * s * s]
        for x, y, z, r_ in stit:
            dx, dy = p[0] - x, p[1] - y
            if math.hypot(dx, dy) < r_ and p[2] < z:           # dopad na helmu: sklouzne ke straně a padá dál
                s1 = math.sqrt(max(0, 2 * (o.z - z) / G_))
                v = max(0, s - s1)
                w = math.atan2(dy, dx)
                p = [x + math.cos(w) * (r_ + .9 * v), y + math.sin(w) * (r_ + .9 * v), z + .9 * v - G_ / 2 * v * v]
        r_ = .012 + .058 * q[4] ** 3
        SNH.append((p, r_ if p[2] > zem else 0))


def prach(t, t0, kde, n=26, v=1.):
    """Zvířený prašan po dopadu."""
    s = t - t0
    if 0 < s < 1.3:
        for i in range(n):
            q = rs_[i]
            w = q[0] * 2 * math.pi
            r_ = v * (.25 + 1.0 * (1 - math.exp(-s * 2.4)) * (.4 + q[1]))
            OBL.append(((kde[0] + r_ * math.cos(w), kde[1] + r_ * math.sin(w) * .8, kde[2] + .1 + .55 * q[2] * s), v * (.06 + .16 * s) * max(0, 1 - s / 1.3)))


# ============================================================================ bagr s kocourem
def bagrista(t, **kw):
    """Arnymod na sedačce bagru; volá se až po BAGR.poza()."""
    p = BAGR.N @ BAGR.SEDAK
    yaw = math.degrees(math.atan2(BAGR.N[1][0], BAGR.N[0][0]))
    d = dict(kde=tuple(p), yaw=yaw, akce=("Sed", 60), Usmev=.8, usi=0, scale=1.45, mavni=(8, t * 3), Mrk=mrk(t, *np.arange(.7, 60, 3.1)))
    d.update(kw)
    A.poza(**d)
    ukaz(A)


def sviti_bagr(e=1.):
    N = BAGR.N
    for i, s in enumerate(S_BAGR):
        sg = 1 if i else -1
        a, b = N @ V((.64 + sg * .42, -1.0, 3.02)), N @ V((.2 + sg * .6, -7.5, .2))
        namir(s, a, b, 420 * e)
        KUZ_B[i].location, KUZ_B[i].rotation_euler = a, s.rotation_euler
    namir(S_KAB, N @ V((.64, -.72, 2.72)), N @ V((.64, -.10, 2.0)), 16)


BG = (6.3, 5.2, 0.)                                            # kde stojí bagr
BG2 = (4.75, 4.9, 0.)                                          # popojel blíž


def stavba_svetla(t, ref=1., brana=1., ohen=1.):
    S_REF.data.energy, S_BRANA.data.energy = 1500 * ref, 1300 * brana
    S_OHEN.data.energy = 62 * hori(t) * ohen
    S_USVIT.data.energy, S_MESIC.data.energy = 1.0, .30
    namir(S_BRANA, (8.1, 12.6, 3.5), (1.6, 5.0, .7))
    JISKRY.set([(OHEN[0] + .12 * math.sin(i * 2.1) + .25 * u * math.sin(i + u * 5), OHEN[1] + .12 * math.cos(i * 1.7), 1.15 + 1.9 * u) for i in range(40) for u in [((t * .55 + i * .137) % 1)]], [.0085 * (1 - ((t * .55 + i * .137) % 1)) for i in range(40)])
    if not O["Sud"].hide_render:
        for i in range(14):                                    # kouř
            u = (t * .22 + i / 14) % 1
            OBL.append(((OHEN[0] + .6 * u * u + .14 * math.sin(i * 3 + t) * (.3 + u), OHEN[1] + .15 * u, 1.6 + 2.6 * u), (.08 + .30 * u) * (1 - u) ** .5))


def jerab(t):
    a = -74 + 22 * math.sin(t * .055 + .4)
    M = T(-3.5, 31, 0) @ R4(180, "Z")
    O["Jerab_vez"].matrix_world = M
    N = M @ T(0, 0, 24.6) @ R4(a, "Z")
    O["Jerab_vyloznik"].matrix_world = N
    O["Jerab_hak"].matrix_world = N @ T(0, -9.7, .55) @ R4(2.2 * math.sin(t * .9), "Y") @ R4(1.6 * math.sin(t * .8 + 1), "X")


CASTI = {}                                                     # která skupina je v kterém místě vidět


def misto(jm, auto=False):
    """Přepne místo: zhasne ostatní skupiny, nastaví oblohu, mlhu a světla; auto = na stavbě je vidět i vůz popelářů."""
    bpy.data.collections["Popelar"].hide_render = jm == "park" or jm == "stavba" and not auto
    if CASTI.get("ted") != jm:
        CASTI["ted"] = jm
        st = jm == "stavba"
        for n, on in (("Stavba", st), ("Ohen", st), ("Jerab", st), ("Bagr", st), ("Ulice_noc", jm == "ulice"), ("Zast", jm == "ulice"), ("Park_noc", jm == "park")):
            bpy.data.collections[n].hide_render = not on
        sc.world = W_STAVBA if st else W_NOC
        nastav_mlhu("#7F8FC0" if st else "#2A3B70", 85. if st else 62.)
        S_KAB.data.energy = 0
    for o in (*KUZ, *KUZ_B):
        o.hide_render = jm != "stavba"
    bpy.data.collections["Ohen"].hide_render = jm != "stavba"
    for l in (S_REF, S_BRANA, S_OHEN, S_USVIT, *S_BAGR, S_VYPLN, S_BRZDY, S_MAJAK, *S_LUC):
        l.data.energy = 0
    S_MESIC.data.energy = .38 if jm == "stavba" else .60
    S_VYPLN.visible_glossy = True
    if jm == "stavba":
        BAGR.poza(BG, -90, -20, (3.8, 1.9), 60, 0)             # výchozí poloha, ať snímek nezávisí na předchozím


# ============================================================================ ZÁBĚRY – každý jen z času t
JX, JY, PX, PY = .48, 2.35, -1.38, 2.45                        # kde stojí Jarda a Pepa při hovoru


def brana_cesta(d):
    """Jardova cesta od brány k ohni: (x, y, natočení)."""
    pts = [V((3.55, 16.2, 0)), V((3.45, 12.0, 0)), V((2.45, 7.6, 0)), V((1.75, 4.95, 0)), V((JX, JY, 0))]
    for a, b in zip(pts, pts[1:]):
        l = (b - a).length
        if d <= l or b is pts[-1]:
            p = a + (b - a) * (d / l)
            s = b - a
            break
        d -= l
    return p.x, p.y, math.degrees(math.atan2(s.x, -s.y))


def trmaci(t, d, **kw):
    """Zničená chůze: šourá nohama, ramena dole, ruce visí, hlava padá."""
    kyv = math.sin(2 * math.pi * d / .82)
    return jdi(J, d, brana_cesta, delka=.82, opora=.68, zdvih=.028, houp=.012, mach=.05, **{**dict(bend=15, side=3.4 * kyv, hlava=(5 * math.sin(t * 1.1), 20 + 3 * math.sin(t * 2.3)), tilt=5 * math.sin(t * 1.3), ramena=-7), **kw})


def Z_A0(t):
    """První vteřina: Arnymod v helmě za pákami bagru, zašklebí se a zabere."""
    misto("stavba"), stavba_svetla(t, .5, .6)
    s = float(k(t, (.30, 0.), (.55, 1.)))                      # zabere za páky
    BAGR.poza(BG, -90, -12 - 10 * s, (4.4, 3.4), 64, 1, (10 * math.sin(t * 7) - 16 * s, 12 * math.sin(t * 6 + 1) + 14 * s), .012 * math.sin(t * 24))
    kabina(t, (.12, -2.55, 1.95), (.45, -1.85, 2.02), 0, .85, hl=(5 * math.sin(t * 5), 5 - 11 * s, 11 * math.sin(t * 4.2)), Usmev=1, Privrene=.55 * s, Mrk=0, Udiv=.35 * s, Zornice=.4)


def Z_A(t):
    """Háček: lžíce plná sněhu letí přímo do objektivu, v osvětlené kabině řídí kocour v helmě."""
    misto("stavba"), stavba_svetla(t, .35, .5)
    dos = float(k(t, (.85, 3.6), (1.35, 5.75, "I"), (1.5, 5.62, "o"), (2.3, 5.66)))
    vys = float(k(t, (.85, 2.95), (1.35, 1.72, "I"), (1.5, 1.80, "o"), (2.3, 1.82)))
    LZ = BAGR.poza(BG, -90, float(k(t, (.85, 3.), (1.35, 6.5, "I"))), (dos, vys), float(k(t, (0, 64.), (1.35, 68.), (1.5, 52., "o"))), float(k(t, (1.35, 1.12), (1.7, .55))), (8 * math.sin(t * 5), 10 * math.sin(t * 4 + 1)), .015 * math.sin(t * 21))
    bagrista(t, hl=(6 * math.sin(t * 2), -4, 5 * math.sin(t * 2.6)), Udiv=.4 * puls(t, 1.2, .2, .5, .3))
    sviti_bagr()
    namir(S_KAB, BAGR.N @ V((.64, -.72, 2.72)), BAGR.N @ V((.64, -.10, 2.0)), 34)
    S_VYPLN.visible_glossy = False                             # jinak se vypálí do čelního skla kabiny
    cam = V(k(t, (.85, (.10, 4.50, 1.98)), (1.35, (-1.02, 4.66, 1.92), "I"), (2.3, (-1.10, 4.66, 1.92), "o")))
    vysyp(t, 1.36, (.30, 4.86, 2.05), 420, .20, (.25, .55), (-2.9, -.2, 1.9))      # lžíce cukne a sníh letí dál do objektivu
    u = float(k(t, (1.72, 0.), (2.27, 1., "l")))
    KOULE.hide_render = not u
    KOULE.matrix_world = T(*(V((.25, 4.8, 2.1)).lerp(cam + V((.50, 0, 0)), u) + V((0, 0, 1.0 * u * (1 - u))))) @ R4(50 * (1 - u), "X")
    namir(S_VYPLN, cam + V((.1, -1.2, 1.2)), (3.0, 5.0, 2.3), 150)
    padaji(t, cam, ((.90, 14, 24, 208, 36), (1.5, 9, 20, 205, 30)))
    kamera(cam, k(t, (0, (6.0, 4.98, 2.55)), (1.35, (6.0, 4.86, 2.52)), (2.3, (6.0, 4.86, 2.6))), 58, roll=2.5 * math.sin(t * 1.2), ruka=.02, t=t)


def Z_B(t):
    """Brána do práce: Jarda se šourá proti nám, za ním ulice, nad ním jeřáb a hvězdy."""
    misto("stavba"), stavba_svetla(t, .9, 1.25)
    d = 2.2 + .95 * (t - 2.3)
    BAGR.poza(BG, -90, 26, (4.4, 1.2), 62, 1.)
    bagrista(t)
    sviti_bagr(.7)
    J.poza(**trmaci(t, d), **tvar_J(t))
    ukaz(J)
    dech(t, pusa(J), (-.2, -1, .1), 2.2)
    x, y, _ = brana_cesta(d)
    namir(S_VYPLN, (x - 2.2, y - 3.6, 2.6), (x, y, 1.1), 95)
    cam = V(k(t, (2.3, (1.0, 3.4, 1.0)), (4.85, (1.5, 5.9, 1.25), "l")))
    padaji(t, cam, ((2.5, 118, 34, 208, 40), (3.45, 96, 40, 215, 36), (4.2, 74, 32, 200, 36)))
    kamera(cam, (x * float(k(t, (2.3, .55), (4.85, .92))), y, k(t, (2.3, 5.4), (3.3, 4.6), (4.85, 1.75))), k(t, (2.3, 68.), (4.85, 50.)), ruka=.012, t=t)


def Z_C(t):
    """„Vypadá naprosto zničeně“: bagr na něj vysype sníh a on si toho ani nevšimne."""
    misto("stavba"), stavba_svetla(t, 1.0, .9)
    d = float(k(t, (4.85, 11.12, "l"), (5.45, 11.48, "l"), (6.15, 11.62, "l"), (7.0, 12.12, "l")))      # pod nákladem se zpomalí
    x, y, _ = brana_cesta(d)
    t0 = 5.32
    dopad = float(k(t, (t0 + .40, 0.), (t0 + .52, 1., "o"), (t0 + .95, 0.)))
    LZ = BAGR.poza(BG, -90, float(k(t, (4.85, 24.), (5.25, 12.5))), (BG[0] - 1.72, 3.30 + .05 * math.sin(t * 9)), float(k(t, (4.85, 62.), (5.25, 60.), (5.75, -66., "i"), (6.6, -72.), (7.0, -40.))), float(k(t, (5.35, 1.), (5.85, 0.))), (10 * math.sin(t * 6), -14 * puls(t, 5.2, .1, .5, .3)))
    bagrista(t, hl=(0, 6 + 8 * puls(t, 5.9, .2, .8, .2), 10 * puls(t, 6.1, .2, .6, .2)), Udiv=puls(t, 5.55, .1, .5, .3), Usmev=1)
    sviti_bagr(.8)
    J.poza(**trmaci(t, d, bend=15 + 9 * dopad, hip=lambda h: (h[0], h[1], h[2] - .07 * dopad)), **tvar_J(t, Mrk=max(.36, dopad)))
    ukaz(J)
    zasnezen(J, float(k(t, (t0 + .42, 0.), (t0 + .95, 1.))))
    h = J.bod("head", (0, 0, 2.0))
    vysyp(t, t0, (1.60, 4.50, 2.80), 420, .5, (.44, .40), (0, 0, -.5), [(h.x, h.y, h.z, .17), (h.x, h.y, 1.45, .30)])
    prach(t, t0 + .62, (x, y, 0), v=.8)
    KOPA.hide_render, KOPA.matrix_world = t < t0 + .55, T(1.78, 4.98, .0) @ Matrix.Diagonal((*(max(.01, float(k(t, (t0 + .5, .01), (t0 + 1.0, 1.05)))),) * 3, 1))
    dech(t, pusa(J), (-.6, -.8, .1), 2.2)
    namir(S_VYPLN, (-3.0, 1.4, 2.7), (x, y, 1.1), 70)
    cam = V(k(t, (4.85, (-3.1, 4.48, 1.30)), (7.0, (-2.1, 4.42, 1.45), "l")))
    padaji(t, cam, ((5.0, 27, 27, 208, 34), (6.25, 12, 30, 212, 36)))
    kamera(cam, k(t, (4.85, (2.4, 5.0, 2.05)), (7.0, (2.4, 4.75, 1.88))), 60, ruka=.012, t=t)


def u_ohne(t, **kw):
    """Jarda dojde k ohni a stojí shrbený."""
    kw = {**dict(bend=13, hlava=(-16, 14), tilt=3 * math.sin(t * .9), ramena=-6), **kw}
    return stoj(J, JX, JY, -42, **kw)


def Z_D(t):
    """Obličej zblízka: kamera sjede od očí dolů, „kruhy pod očima až na bradu“."""
    misto("stavba"), stavba_svetla(t, 1.1, .8, 1.3)
    vic = max(.42, float(k(t, (7.9, 0.), (8.25, 1.), (8.45, 1.), (8.62, .3))))      # klimbne a trhne sebou
    pad = float(k(t, (7.6, 0.), (8.3, 1.), (8.45, 1.), (8.58, 0., "o")))
    J.poza(**u_ohne(t, hlava=(-6, -1 + 10 * pad), bend=9 + 3 * pad), **tvar_J(t, Mrk=vic, OboNahoru=.75))
    ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(J), (-.75, -.35, .0), 1.9, v=.55)
    namir(S_VYPLN, (JX - 1.6, JY - 1.8, 2.3), (JX, JY, 1.65), 30, size=1.0)
    c = J.bod("head", (0, -.13, 1.70))
    s = Rz(-42 + 8) @ V((0, -1, 0))
    kamera(c + s * float(k(t, (7.0, 1.04), (9.15, .80, "l"))) + V((0, 0, -.05)), c + V((0, 0, float(k(t, (7.0, .035), (7.5, .03), (8.9, -.055))))), 34, roll=-4, ruka=.003, t=t)


def Z_E(t):
    """„Kolega se ho ptá“: Pepa u ohně s hrnkem kávy se otočí a lekne se."""
    misto("stavba"), stavba_svetla(t, .9, .8, 1.4)
    o = float(k(t, (9.45, 0.), (9.85, 1.)))
    uz = puls(t, 9.95, .10, .6, .4)
    b = lambda *p: tuple(tel(PX, PY, 40 * o + 128 * (1 - o), p))
    d = stoj(P, PX, PY, 40 * o + 128 * (1 - o), bend=5 - 6 * uz, hlava=(8 * o, -3 * uz), R=b(-.13, -.30, 1.20 + .07 * (1 - o)), Rd=Rz(40 * o + 128 * (1 - o)) @ V((.8, -.6, 0)), pest=(26, 62))
    P.poza(**d, **tvar_P(t, prekvapeni=.9 * uz, radost=0, zavrene_oci=mrk(t, 9.5)))
    ukaz(P)
    hrnek(t)
    J.poza(**u_ohne(t), **tvar_J(t))
    ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(P), (.4, -.9, .1), 1.5)
    namir(S_VYPLN, (-.9, -.6, 2.4), (PX, PY, 1.4), 50)
    kamera(k(t, (9.15, (.62, .28, 1.52)), (10.6, (.34, .42, 1.55), "l")), (PX + .22, PY + .1, 1.46), 44, ruka=.005, t=t)


def hrnek(t):
    p = P.dlan(".R")
    HRNEK.matrix_world = T(*(p + V((0, 0, .03))))
    HRNEK.hide_render = False
    for i in range(5):
        u = (t * .8 + i / 5) % 1
        OBL.append((p + V((.02 * math.sin(i * 2 + t * 3), .01, .11 + .20 * u)), .013 * math.sin(math.pi * u)))


def Z_F(t):
    """„Co se stalo, proboha? Vždyť je teprve úterý!“ – ukáže na kalendář."""
    misto("stavba"), stavba_svetla(t, 1., .8, 1.2)
    uk = float(k(t, (12.55, 0.), (12.95, 1.), (13.75, 1.)))
    roz = float(k(t, (10.75, 0.), (11.0, 1.), (12.2, 1.), (12.5, .2)))      # rozhodí volnou rukou
    yaw = 48 - 14 * uk
    b = lambda *p: V(tel(PX, PY, yaw, p))
    kl = V((-2.35, 4.75, 1.66))                                # kalendář
    L = b(.30, -.06, .92).lerp(b(.42, -.30, 1.16 + .03 * math.sin(t * 9)), roz).lerp(P.pos["shoulder.L"] + (kl - P.pos["shoulder.L"]).normalized() * .50 if hasattr(P, "pos") else b(.3, .3, 1.3), uk)
    d = stoj(P, PX, PY, yaw, bend=6 - 2 * uk, twist=22 * uk, hlava=(10 + (24 * puls(t, 12.7, .2, .4, .3)), 2 + 2 * math.sin(t * 5)), L=tuple(L), Ld=tuple((V((.5, -.6, .3)) * (1 - uk) + (kl - L) * uk)), pest=(12 + 0 * uk, 62), R=tuple(b(-.16, -.28, 1.12)), Rd=Rz(yaw) @ V((.8, -.6, 0)), side=-3 * uk)
    P.poza(**d, **tvar_P(t, prekvapeni=max(.35 * (1 - uk), .8 * usta(t, "P")), radost=0))
    for i in (2, 3):                                           # ukazováček rovně, ostatní sevřené
        for f in ("middle", "ring", "pinky"):
            P.prst(f"f_{f}.0{i}.L", 70 * uk)
    ukaz(P)
    hrnek(t)
    J.poza(**u_ohne(t), **tvar_J(t))
    ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(P), (.5, -.8, .1), 1.3)
    namir(S_VYPLN, (-.2, .4, 2.5), (PX - .4, PY + 1, 1.4), 60)
    kamera(k(t, (10.6, (.42, .10, 1.56)), (12.3, (.36, .22, 1.56), "l"), (12.95, (.52, .92, 1.60)), (13.75, (.50, 1.04, 1.60), "l")), k(t, (10.6, (PX + .12, PY, 1.44)), (12.45, (PX + .05, PY, 1.45)), (12.95, (-1.62, 3.12, 1.58)), (13.75, (-1.64, 3.16, 1.58))), k(t, (10.6, 46.), (12.45, 44.), (12.95, 50.)), ruka=.005, t=t)


def Z_G(t):
    """„Ani nemluv.“ (mávne rukou) „Včera jsem si dal předsevzetí, že začnu žít zdravě…“"""
    misto("stavba"), stavba_svetla(t, 1.05, .8, 1.2)
    mav = float(k(t, (13.95, 0.), (14.2, 1.), (14.36, .72), (14.5, 1.), (14.66, .72), (14.9, 1.), (15.35, 0.)))
    pred = float(k(t, (16.1, 0.), (16.45, 1.), (17.3, 1.), (17.6, 0.)))      # ruka na srdce: předsevzetí
    mr = float(k(t, (17.45, 0.), (17.85, 1.), (19.8, 1.)))     # vytáhne mrkev: žít zdravě
    yaw = -34
    b = lambda *p: V(tel(JX, JY, yaw, p))
    R = b(-.31, -.06, .93).lerp(b(-.34, -.36, 1.62 + .10 * math.sin(t * 13) * (mav > .5)), mav).lerp(b(-.02, -.24, 1.27), pred).lerp(b(-.15, -.40, 1.40 + .015 * math.sin(t * 4)), mr)
    Rd = V((0, 0, -1)).lerp(Rz(yaw) @ V((-.2, -.9, .5 - 1.3 * (1 - mav))), mav).lerp(Rz(yaw) @ V((.9, -.2, .15)), pred).lerp(Rz(yaw) @ V((.55, -.5, .5)), mr)
    d = stoj(J, JX, JY, yaw, bend=12 - 3 * pred, hlava=(-10 - 14 * mav + 8 * mr, 12 - 8 * pred + 5 * mav - 2 * mr), tilt=5 * mr + 3 * math.sin(t * .9), ramena=-6 + 9 * pred, R=tuple(R), Rd=tuple(Rd), Rp=tuple(Rz(yaw) @ V((.2, .9, 0))) if pred > .4 else None, pest=(26, 26 - 10 * mav + 48 * mr), side=2 * math.sin(t * 1.4))
    J.poza(**d, **tvar_J(t, Mrk=max(.34 - .10 * mr, mrk(t, 14.6, 16.2, 18.2)), OboNahoru=.45 + .3 * pred, Usmev=.35 * mr * (1 - usta(t, "J"))))
    ukaz(J)
    zasnezen(J, 1)
    if mr > .15:
        MRKEV.hide_render = False
        MRKEV.matrix_world = T(*(J.dlan(".R") + V((0, 0, .02)))) @ Rz(yaw).to_4x4() @ R4(-18 + 6 * math.sin(t * 3), "Y") @ Matrix.Diagonal((1.35, 1.35, 1.35, 1))
    P.poza(**stoj(P, PX, PY, 58, hlava=(6, 2), R=tuple(V(tel(PX, PY, 58, (-.16, -.28, 1.12)))), Rd=Rz(58) @ V((.8, -.6, 0)), pest=(24, 62)), **tvar_P(t, prekvapeni=.25, radost=.1))
    ukaz(P)
    hrnek(t)
    dech(t, pusa(J), (-.85, -.35, .05), 1.4, v=.75)
    BAGR.poza(BG, -90, -14 + 6 * math.sin(t * .8), (4.2 + .5 * math.sin(t * .7), 2.4), 62, 1)
    bagrista(t, hl=(20 * math.sin(t * .8), 0, 0))
    sviti_bagr(.7)
    namir(S_VYPLN, (JX - 1.7, JY - 2.0, 2.0), (JX, JY, 1.55), 80 if t < 16.05 else 52, size=1.2)
    if t < 16.05:
        kamera(k(t, (13.75, (-1.05, .15, 1.60)), (16.05, (-.86, .42, 1.58), "l")), k(t, (13.75, (JX + .10, JY, 1.46)), (16.05, (JX + .06, JY, 1.50))), 44, ruka=.005, t=t)
    else:
        kamera(k(t, (16.05, (-.10, .55, 1.50)), (19.8, (.10, .98, 1.55), "l")), (JX - .02, JY, k(t, (16.05, 1.46), (17.5, 1.45), (19.8, 1.52))), 48, ruka=.004, t=t)


# ---------------------------------------------------------------------------- včera večer
def svit_lucerny(x, e=150., lamp=None):
    """Světla nejbližších luceren (před kamerou na místě x)."""
    vs = lamp or [(a + n * P_, b, s) for n in range(-2, 3) for a, b, s in LUCERNY]
    vs = sorted(vs, key=lambda q: abs(q[0] - x - 3.5))[:3]
    for l, (a, b, s) in zip(S_LUC, vs):
        l.location, l.data.energy = (a, b - s * .45, 2.80), e


BEH_L, BEH_V = 2.15, 3.35                                      # délka dvojkroku a rychlost běhu


def bezi(d, draha, **kw):
    return jdi(B, d, draha, delka=BEH_L, opora=.36, zdvih=.30, houp=.035, mach=.0, sire=.09, **kw)


def pazebeh(d, x, y, yaw, sg, z0=1.13, z1=1.42, vp=.50, vz=.10):
    """Ruka při běhu: vpředu nahoře, vzadu u pasu."""
    m = .5 + .5 * math.sin(2 * math.pi * (d / BEH_L + (.5 if sg > 0 else 0) + .18))
    return tuple(tel(x, y, yaw, (sg * (.27 - .10 * m), -(vz + (vp - vz) * m), z0 + (z1 - z0) * m)))


def Z_H(t):
    """„…místo večerního piva šel zaběhat“: pivo stojí na zídce a Jarda běží kolem."""
    misto("ulice")
    x0 = 22.6                                                  # za ním svítí útulný domek
    ZIDKA.hide_render = PIVO.hide_render = False
    ZIDKA.matrix_world, PIVO.matrix_world = T(x0 + .3, -1.90, .10), T(x0 - .13, -1.86, 1.02) @ Matrix.Diagonal((1.25, 1.25, 1.25, 1))
    svit_lucerny(x0 + 1, 210)
    d = 3.0 * (t - 19.8)
    x = float(k(t, (19.8, x0 - 2.3), (20.6, x0 - .22, "o"), (21.5, x0 - .16), (22.15, x0 + 2.0, "i")))      # u piva běží na místě
    dr = lambda q: (x - d + q, -2.75, 90)
    ohl = float(k(t, (20.5, 0.), (20.72, 1.), (21.75, 1.), (22.1, .4)))
    o = bezi(d, dr, bend=11, hlava=(62 * ohl, 6 + 6 * ohl), L=lambda _: pazebeh(d, x, -2.75, 90, 1), R=lambda _: pazebeh(d, x, -2.75, 90, -1), Ld=(.7, 0, .7), Rd=(.7, 0, .7), pest=(60, 60))
    B.poza(**o, Mrk=mrk(t, 20.4), Udiv=.4 * ohl, OboNahoru=.9 * ohl, PohledL=0)
    ukaz(B)
    dech(t, pusa(B), (.9, -.2, .2), .55, v=1.2)
    AUTO.poza((x0 - 60, .1, 0), 90)
    namir(S_VYPLN, (x0 - 1.2, .4, 2.6), (x0, -2.9, 1.2), 70, "#FFD9A6", 1.2)
    cam = V(k(t, (19.8, (x0 - .30, -.35, 1.34)), (22.15, (x0 - .16, -.50, 1.34), "l")))
    kamera(cam, k(t, (19.8, (x0 + .0, -2.9, 1.46)), (22.15, (x0 + .16, -2.9, 1.46), "l")), 56, ruka=.006, t=t)


def Z_I(t):
    """„No a? To je přece super, ne?“ – palec nahoru."""
    misto("stavba"), stavba_svetla(t, 1., .8, 1.3)
    roz = float(k(t, (22.2, 0.), (22.5, 1.), (22.95, .3)))
    pal = float(k(t, (22.95, 0.), (23.3, 1.), (24.5, 1.)))
    yaw = 46
    b = lambda *p: V(tel(PX, PY, yaw, p))
    L = b(.30, -.06, .92).lerp(b(.46, -.26, 1.18), roz).lerp(b(.20, -.40, 1.36 + .025 * math.sin(t * 8) * (t < 24)), pal)
    P.poza(**stoj(P, PX, PY, yaw, bend=5, hlava=(4, -2 + 4 * math.sin(t * 6) * pal), tilt=-6 * pal, ramena=4 * roz, L=tuple(L), Ld=tuple(V((.5, -.6, .3)).lerp(Rz(yaw) @ V((-.35, -.9, .15)), pal)), Lp=tuple(Rz(yaw) @ V((-1, .3, 0))) if pal > .3 else None, pest=(12 + 66 * pal, 62), R=tuple(b(-.16, -.28, 1.12)), Rd=Rz(yaw) @ V((.8, -.6, 0))), **tvar_P(t, radost=max(.3, .9 * pal * (1 - .5 * usta(t, "P")))))
    if pal > .3:
        for i in (2, 3):
            P.prst(f"thumb.0{i}.L", 0)
    ukaz(P)
    hrnek(t)
    J.poza(**u_ohne(t), **tvar_J(t))
    ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(P), (.5, -.8, .1), 1.3)
    namir(S_VYPLN, (-.4, .2, 2.4), (PX, PY, 1.4), 52)
    kamera(k(t, (22.15, (.02, .52, 1.52)), (24.5, (-.18, .80, 1.50), "l")), (PX + .14, PY, 1.46), 46, roll=1.5, ruka=.005, t=t)


def Z_J(t):
    """„Jo, to by bylo.“ – nájezd do oka, vzpomínka."""
    misto("stavba"), stavba_svetla(t, 1.1, .8, 1.3)
    w = float(k(t, (25.35, 0.), (26.2, 1., "I")))
    J.poza(**u_ohne(t, bend=9, hlava=(-4, 3 + 5 * puls(t, 24.7, .15, .1, .3)), tilt=3), **tvar_J(t, Mrk=.30 * (1 - w) + mrk(t, 25.1), OboNahoru=.6))
    ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(J), (-.75, -.35, .0), 1.6, v=.5)
    namir(S_VYPLN, (JX - 1.6, JY - 1.8, 2.2), (JX, JY, 1.65), 32, size=1.0)
    oko, c = J.bod("head", (.052, -.135, 1.718)), J.bod("head", (0, -.12, 1.69))
    s = Rz(-46) @ V((0, -1, 0))
    cil = c.lerp(oko, min(1, w * 1.6))
    kamera(cil + s * (1.0 * (1 - w) + .055 * w), cil, 36 - 6 * w, roll=5 * w, ruka=.003 * (1 - w), t=t)


# ---------------------------------------------------------------------------- z Jardových očí
def oci(t, d, x, y, z=0., pohled=(0, 0), fov=70, klid=1.):
    """Kamera v hlavě běžce: houpání podle kroků; vrátí matici natočení kamery."""
    f = 2 * math.pi * d / BEH_L
    B.P["neck"].scale = (.001,) * 3
    B.body.hide_render = False
    cam = V((x + .10, y + .022 * math.sin(f) * klid, 1.70 + z + .040 * abs(math.sin(f + .5)) * klid))
    yaw, pit = pohled[0] + 1.3 * math.sin(f) * klid, pohled[1] + 1.1 * math.sin(2 * f + 1) * klid
    kamera(cam, cam + V((math.cos(rad(yaw)) * math.cos(rad(pit)), math.sin(rad(yaw)) * math.cos(rad(pit)), math.sin(rad(pit)))), fov, roll=1.6 * math.sin(f + .4) * klid)
    bpy.context.view_layer.update()
    return cam, kam.rotation_euler.to_matrix()


def drz(o, cam, R, p, nakl=(0, 0, 0), s=1.):
    """Věc držená před očima: p v souřadnicích kamery (vpravo, nahoru, dopředu)."""
    o.hide_render = False
    for c in o.children:
        c.hide_render = False
    M = T(*(cam + R @ V((p[0], p[1], -p[2])))) @ (R @ Rz(nakl[2]) @ Rx(nakl[0]) @ Ry(nakl[1])).to_4x4()
    o.matrix_world = M @ Matrix.Diagonal((s, s, s, 1))
    return M


def telo_oci(t, d, x, y, L=None, R=None, z=0., **kw):
    dr = lambda q: (x - d + q, y, 90)
    B.poza(**{**bezi(d, dr, bend=6, L=lambda _: L or pazebeh(d, x, y, 90, 1, 1.20, 1.47, .58), R=lambda _: R or pazebeh(d, x, y, 90, -1, 1.20, 1.47, .58), Ld=(.75, -.1, .65), Rd=(.75, .1, .65), pest=(62, 62)), **kw})


def dech_oci(t, cam, R):
    a = (t % .62) / .62
    for i in range(4):
        u = a * 1.3 - i * .10
        if 0 < u < 1:
            OBL.append((cam + R @ V((.05 * math.sin(i * 2 + int(t / .62)), -.20 - .05 * i + .14 * u, -(.42 + .62 * u))), .030 * math.sin(math.pi * u) * (.5 + u)))


def Z_K(t):
    """Noční běh po chodníku kolem domů; na hodinkách třetí kilometr, daleko vpředu dvě červená světla."""
    misto("ulice")
    d = BEH_V * (t - 26.2)
    x, y = -9.0 + d, -2.95
    h = float(k(t, (27.9, 0.), (28.3, 1.), (29.75, 1.), (30.2, 0.)))
    cam, R = oci(t, d, x, y, .12, (3.5 + 5 * math.sin(t * .8), -2 - 4 * h))
    zap = cam + R @ V((.0, -.115, -.40))
    telo_oci(t, d, x, y, L=tuple(V(pazebeh(d, x, y, 90, 1, 1.20, 1.47, .58)).lerp(zap, h)), z=.12, Ld=tuple(V((.75, -.1, .65)).lerp(R @ V((1, .12, -.05)), h)), Lpole=tuple(R @ V((-.9, -.8, .3))) if h > .2 else tuple(Rz(90) @ V((.45, .75, -.45))))
    if h > .55:
        drz(HODINKY, cam, R, (-.035, -.070, .345), (-14, 0, 6), .95)
    AUTO.poza((x + 62 - .6 * (t - 26.2), .15, 0), 90)
    zadni_svetla(1.2, 0)
    svit_lucerny(x + 1, 170)
    dech_oci(t, cam, R)
    padaji(t, cam, ((26.6, 14, 20, 208, 34), (28.9, -9, 24, 214, 36), (30.3, 11, 27, 206, 38)))


def zadni_svetla(e, maj):
    """Brzdová světla a maják popelářů."""
    M = AUTO.M
    S_BRZDY.location, S_BRZDY.data.energy = M @ V((0, 3.75, 1.25)), 26 * e
    S_BRZDY.rotation_euler = (M.to_3x3() @ V((0, 1, -.25))).to_track_quat("-Z", "Y").to_euler()
    S_MAJAK.location, S_MAJAK.data.energy = M @ V((0, 3.9, 3.35)), 170 * maj


def Z_L(t):
    """Park: cesta mezi stromy, lavičky, lucerny, měsíc a padající hvězdy."""
    misto("park")
    d = BEH_V * (t - 31.0) + 1.1
    x, y = 2.0 + d, .35 * math.sin(d * .25)
    cam, R = oci(t, d, x, y, .02, (4 * math.sin(t * .9), 1.5))
    telo_oci(t, d, x, y, z=.02)
    svit_lucerny(x + 1.5, 190, PARK_LAMPY)
    dech_oci(t, cam, R)
    padaji(t, cam, ((31.2, 9, 22, 205, 36), (32.0, -12, 27, 212, 38), (32.75, 4, 30, 200, 40)))


def Z_M(t):
    """„…že běžím za popelářským autem“ – světla v mlze se v záři lucerny změní v popeláře."""
    misto("ulice")
    d = float(k(t, (33.8, 0.), (40.7, BEH_V * 6.9, "l"), (41.5, BEH_V * 6.9 + 1.35, "o"), (44.4, BEH_V * 6.9 + 1.6)))
    kl = float(k(t, (40.7, 1.), (41.6, .16)))
    x = 11.5 + d
    na = float(k(t, (36.6, 0.), (38.4, 1.)))                   # seběhne z chodníku na silnici
    y = -2.95 + 3.05 * na
    z = .12 * (1 - na) + .16 * math.sin(math.pi * min(1, max(0, (na - .1) / .5)))
    mez = float(k(t, (33.8, 24.), (35.4, 12.5), (36.6, 8.4), (38.4, 5.6), (40.3, 4.7), (40.95, 2.9, "i"), (41.6, 2.75), (44.4, 2.75)))
    brz = float(k(t, (40.42, 0.), (40.5, 1.), (44.4, 1.)))
    maj = float(k(t, (35.15, 0.), (35.3, 1.))) * (.25 + .75 * max(0, math.sin(t * 2 * math.pi * 1.35)) ** 2)
    kla = float(k(t, (41.7, 0.), (42.2, 1., "i"), (42.55, 1.), (43.0, .1)))
    M = AUTO.poza((x + mez + 3.6, .12 + .02 * math.sin(t * 2), 0), 90, kla, -1.8 * math.exp(-max(0, t - 40.9) * 4) * math.cos((t - 40.9) * 12) * (t > 40.9), .008 * math.sin(t * 31))
    zadni_svetla(1.1 + 2.6 * brz, maj)
    ty = math.degrees(math.atan2(.12 - y, mez + 1.2))
    cam, R = oci(t, d, x, y, z, (ty * float(k(t, (34.2, .35), (35.6, .85))) + 2, float(k(t, (33.8, -1.5), (36.5, .5), (38.4, -1.), (40.7, 1.), (42.0, 2.)))), float(k(t, (33.8, 68.), (35.5, 50.), (37.0, 50.), (38.3, 68.))), kl)
    li = float(k(t, (38.2, 0.), (38.7, 1.), (41.2, 1.), (41.7, 0.)))
    pra = cam + R @ V((.115, -.15, -.50))
    telo_oci(t, d, x, y, R=tuple(V(pazebeh(d, x, y, 90, -1, 1.20, 1.47, .58)).lerp(pra, li)), z=z, Rd=tuple(V((.75, .1, .65)).lerp(R @ V((-.15, .8, -.6)), li)))
    if li > .5:
        drz(LISTEK, cam, R, (.085, -.045, .54), (-12, -8, -7 + 3 * math.sin(t * 9) * kl), 1.05)
    # pytel vyskočí z násypky a přistane na objektivu
    u = float(k(t, (42.75, 0.), (43.72, 1., "l")))
    AUTO.pytel.hide_render = not u
    if u:
        a, b = M @ V((.1, 3.3, 1.55)), cam + R @ V((0, -.02, -.12))
        q = a.lerp(b, u) + V((0, 0, .50 * 4 * u * (1 - u)))
        AUTO.pytel.matrix_world = T(*q) @ R4(200 * u, "Y") @ R4(-120 * u, "X") @ Matrix.Diagonal((.72, .72, .72, 1)) @ T(0, 0, -.28)
    if t > 43.70:                                              # tma pod pytlem
        TMA.hide_render, TMA.location, TMA.scale = False, cam, (.25, .25, .25)   # malá koule, ať jsou ruce venku
        AUTO.pytel.hide_render = True
    svit_lucerny(x + mez * .6 - 1.5, 200)
    for i in range(10):                                        # výfuk
        w = (t * .9 + i / 10) % 1
        OBL.append((M @ V((-.95, 3.1 + .9 * w, .35 + .35 * w)), .05 + .13 * w * (1 - w) * 2))
    if t < 43.70:
        dech_oci(t, cam, R)
    padaji(t, cam, ((34.3, 13, 21, 206, 34), (37.3, 8, 27, 210, 36)))


# ---------------------------------------------------------------------------- zpátky na stavbě
PX2, PY2, JX2, JY2 = -1.14, 2.40, -.02, 2.35                   # při smíchu stojí blíž u sebe


def dvojice(t, t0, sP=1., sJ=1., yP=30, yJ=-28):
    """Pepa a Jarda se smějí: Pepa se plácá do kolena, Jarda se chytá za břicho. Vrátí pózy obou."""
    a, b = smich(t, t0, sP), smich(t, t0 + .35, sJ)
    p_, j_ = lambda *q: tuple(tel(PX2, PY2, yP, q)), lambda *q: tuple(tel(JX2, JY2, yJ, q))
    pl = max(0, math.sin((t - t0) * 2 * math.pi * 1.15)) ** 3
    dP = stoj(P, PX2, PY2, yP, bend=8 + 6 * a + 8 * sP, hlava=(0, -14 + 9 * a), hip=(PX2, PY2, .80 - .02 * a - .03 * pl), L=p_(.24, -.32, .74 + .24 * (1 - pl)), Ld=(0, 0, -1), R=p_(-.10, -.26, 1.08), Rd=Rz(yP) @ V((.8, -.5, 0)), pest=(10, 30), side=3 * math.sin(t * 2.3))
    dJ = stoj(J, JX2, JY2, yJ, bend=8 + 6 * b + 5 * sJ, hlava=(0, -12 + 10 * b), hip=(JX2, JY2, .94 - .02 * b), R=j_(-.05, -.23, 1.12 + .015 * b), Rd=Rz(yJ) @ V((.9, -.1, 0)), Rp=Rz(yJ) @ V((0, 1, 0)), L=j_(.07, -.25, 1.05 + .015 * b), Ld=Rz(yJ) @ V((-.9, -.1, 0)), Lp=Rz(yJ) @ V((0, 1, 0)), pest=(16, 16), side=-3 * math.sin(t * 2.1))
    return dP, dJ, a, b


def Z_N(t):
    """Smějí se tomu všichni: Pepa zblízka, Jarda zblízka, Arnymod v kabině – a dostane nápad."""
    misto("stavba"), stavba_svetla(t, .9, .9, 1.4)
    if t >= 47.3:
        BAGR.poza(BG, -90, -9, (4.6, 3.3), 64, 1, (0, 0), .008 * math.sin(t * 24))
        n = float(k(t, (48.0, 0.), (48.15, 1.)))               # nápad
        g = (1 - n) * math.sin(t * 27)
        kabina(t, (.42, -2.45, 2.0), (.55, -2.0, 2.0), 47.3, 48.6, hl=(10 * n, -6 + 7 * g - 4 * n, 8 * n), Usmev=1, Mnau=(1 - n) * (.45 + .4 * g), Mrk=.85 * (1 - n), Privrene=.6 * n, Zornice=.3)
        return
    dP, dJ, a, b = dvojice(t, 44.45, 1., float(k(t, (44.4, .2), (45.4, .3), (45.7, 1.))))
    P.poza(**dP, radost=1 - .25 * a, prekvapeni=.40 * a, zavrene_oci=.8)
    J.poza(**dJ, Usmev=1, Udiv=.8 * b, Mrk=.45 + .35 * b, OboNahoru=.7)
    ukaz(P), ukaz(J)
    zasnezen(J, 1)
    dech(t, pusa(P), (.7, -.5, .3), .5, v=.7), dech(t, pusa(J), (-.7, -.5, .3), .5, .2, v=.7)
    if t < 45.55:
        namir(S_VYPLN, (-1.7, .3, 2.0), (PX2, PY2, 1.45), 34, size=1.0)
        kamera(k(t, (44.4, (-.60, .72, 1.40)), (45.55, (-.66, .92, 1.42), "l")), (PX2 + .10, PY2, 1.42), 47, roll=-3, ruka=.010, t=t)
    else:
        namir(S_VYPLN, (-.9, .2, 2.1), (JX2, JY2, 1.55), 36, size=1.0)
        kamera(k(t, (45.55, (-.62, .62, 1.46)), (47.3, (-.54, .86, 1.50), "l")), (JX2 - .08, JY2, 1.50), 47, roll=3, ruka=.010, t=t)


def kabina(t, a, b, t0, t1, **kw):
    """Detail Arnymoda v kabině (volá se po BAGR.poza): kamera jede z a do b v souřadnicích stroje."""
    bagrista(t, **kw)
    for o in (KUZ[0], *KUZ_B):
        o.hide_render = True
    N = BAGR.N
    namir(S_KAB, N @ V((.64, -.72, 2.72)), N @ V((.64, -.10, 2.0)), 36)
    c, cam = N @ V((.64, -.25, 2.14)), N @ V(k(t, (t0, a), (t1, b, "l")))
    namir(S_VYPLN, N @ V((-.4, -3.2, 3.0)), c, 62, size=1.0)
    az = math.degrees(math.atan2(c.y - cam.y, c.x - cam.x))
    padaji(t, cam, ((t0 + .05, az + 8, 30, 212, 36), (t0 + .6, az - 5, 27, 206, 34), (t0 + .95, az + 5, 34, 210, 38)))
    kamera(cam, c + V((0, 0, .13)), 44, ruka=.004, t=t)


def Z_O(t):
    """Za bránou projedou popeláři a Jarda na ně ze zvyku mávne jízdenkou."""
    misto("stavba", True), stavba_svetla(t, .55, 1., 1.3)
    AUTO.poza((float(k(t, (48.6, 14.0), (52.8, -9.0, "l"))), 17.0, 0), -90, 0, 0, .012 * math.sin(t * 29))
    zadni_svetla(1.2, .25 + .75 * max(0, math.sin(t * 2 * math.pi * 1.35)) ** 2)
    namir(S_BRANA, (3.4, 14.5, 5.0), (1.2, 17.0, 1.6), 1300)   # reflektor u brány ukáže vůz
    ot = float(k(t, (49.35, 0.), (49.7, 1.), (52.0, 1.), (52.45, 0.)))      # ohlédne se
    ma = float(k(t, (49.8, 0.), (50.15, 1.), (51.6, 1.), (52.0, 0.)))
    dP, dJ, a, b = dvojice(t, 44.45, .4 + .6 * float(k(t, (50.6, 0.), (51.2, 1.))), 1 - ot, 38, -30)
    P.poza(**dP, radost=1 - .3 * a, prekvapeni=.35 * a, zavrene_oci=.8 * float(k(t, (50.6, 0.), (50.75, 1.))))
    yw = -30 + 172 * ot
    q = lambda *p: tuple(tel(JX2, JY2, yw, p))
    mav = stoj(J, JX2, JY2, yw, bend=2, hlava=(-8, -6), hip=(JX2, JY2, .945 + .02 * abs(math.sin(t * 9)) * ma), R=tuple(V(q(-.31, -.06, .93)).lerp(V(q(-.36 + .12 * math.sin(t * 11), -.16, 1.98)), ma)), Rd=tuple(V((0, 0, -1)).lerp(V((.1 * math.sin(t * 11), 0, 1)), ma)), pest=(24, 60))
    w = float(k(t, (52.0, 1.), (52.45, 0.))) if t > 51.8 else float(k(t, (49.35, 0.), (49.6, 1.)))
    J.poza(**(mav if w > .5 else dJ), Usmev=1 - .6 * ot, Udiv=.7 * b * (1 - ot) + .6 * ma, Mrk=.3, OboNahoru=.7)
    ukaz(P), ukaz(J)
    zasnezen(J, 1)
    if ma > .4 and w > .5:
        LISTEK.hide_render = False
        for c in LISTEK.children:
            c.hide_render = False
        LISTEK.matrix_world = T(*(J.dlan(".R") + V((0, -.02, .07)))) @ R4(90, "X") @ R4(12 * math.sin(t * 11), "Z") @ Matrix.Diagonal((1.3, 1.3, 1.3, 1))
    dech(t, pusa(P), (.4, -.8, .3), .5, v=.7)
    BAGR.poza(BG, -90, 30, (4.0, 2.2), 64, 1)
    sviti_bagr(.6)
    namir(S_VYPLN, (-1.5, .1, 1.9), (-.5, 2.4, 1.4), 40)
    cam = V(k(t, (48.6, (-1.15, -1.75, 2.25)), (52.8, (-1.30, -1.35, 2.30), "l")))
    padaji(t, cam, ((49.0, 82, 30, 206, 34), (51.8, 74, 31, 204, 36)))
    kamera(cam, k(t, (48.6, (-.40, 2.4, 1.72)), (49.8, (-.12, 2.4, 1.80)), (52.8, (-.16, 2.4, 1.76))), 57, ruka=.008, t=t)


def Z_P(t):
    """„A jaké máte předsevzetí vy?“ – oba se smějí a Arnymod je zasype sněhem."""
    misto("stavba"), stavba_svetla(t, .6, .9, 1.3)
    t += 1.15                                                  # klíče níž běží o 1,15 s napřed
    t0 = 56.15                                                 # kdy se lžíce vysype
    zas = float(k(t, (t0 + .45, 0.), (t0 + .95, 1.)))
    zmr = float(k(t, (t0 + .38, 0.), (t0 + .5, 1.)))           # smích utne dopad
    dP, dJ, a, b = dvojice(t, 52.7, 1 - zmr, 1 - zmr, 8, -42)
    pr = float(k(t, (t0 + .40, 0.), (t0 + .55, 1., "o"), (t0 + .9, .35)))
    oc = min(1, max(0, (pr - .6) / .15))                              # oči zavřené jen při dopadu
    otr = puls(t, 57.8, .1, .3, .2) * math.sin(t * 60) * 7     # oklepe se
    dP["bend"], dJ["bend"] = dP["bend"] * (1 - zmr) + (3 + 5 * pr) * zmr, dJ["bend"] * (1 - zmr) + (4 + 5 * pr) * zmr
    dP["hlava"] = (dP["hlava"][0] * (1 - zmr) + (-26 * float(k(t, (57.3, 0.), (57.6, 1.))) + otr) * zmr, dP["hlava"][1] * (1 - zmr) + 9 * pr * zmr)
    dJ["hlava"] = (dJ["hlava"][0] * (1 - zmr) + (30 * float(k(t, (57.45, 0.), (57.75, 1.)))) * zmr, dJ["hlava"][1] * (1 - zmr) + 9 * pr * zmr)
    mr = float(k(t, (57.95, 0.), (58.2, 1., "o")))             # ze závěje vykoukne ruka s mrkví
    if mr:
        dJ["R"] = tuple(V(dJ["R"]).lerp(V(tel(JX2, JY2, -42, (-.36, -.30, 1.50 + .015 * math.sin(t * 5)))), mr))
        dJ["Rd"], dJ["Rp"], dJ["pest"] = Rz(-42) @ V((.35, -.5, .7)), None, (74, 16)
    P.poza(**dP, radost=(1 - .2 * a) * (1 - zmr), prekvapeni=.35 * a * (1 - zmr) + .75 * zmr * (1 - oc), zavrene_oci=max(.8 * (1 - zmr), oc * zmr, mrk(t, 57.35, 57.55)))
    J.poza(**dJ, Usmev=1 - zmr, Udiv=.7 * b * (1 - zmr) + .2 * zmr, Mrk=max(.45 * (1 - zmr), .36, pr * zmr, mrk(t, 57.9)), OboNahoru=.6)
    ukaz(P), ukaz(J)
    if mr > .1:
        MRKEV.hide_render = False
        MRKEV.matrix_world = T(*(J.dlan(".R") + V((0, 0, .03)))) @ Rz(-42).to_4x4() @ R4(-14 + 5 * math.sin(t * 4), "Y") @ Matrix.Diagonal((1.45, 1.45, 1.45, 1))
    zasnezen(J, 1 + .35 * zas), zasnezen(P, zas * 1.2)
    HROMADA.hide_render = zas < .02
    HROMADA.matrix_world = T((PX2 + JX2) / 2, (PY2 + JY2) / 2, -.02) @ Matrix.Diagonal((.60 + .22 * zas, .75 + .25 * zas, max(.02, 1.08 * zas), 1))
    if t > t0 + .55:                                           # sníh zasype i oheň: zhasne a zasyčí
        bpy.data.collections["Ohen"].hide_render, S_OHEN.data.energy = True, 0
        JISKRY.set([(0, 0, -9)] * 40, [0] * 40)
        for i in range(16):
            u = (t - t0 - .55) * .75 - i * .07
            if 0 < u < 1:
                OBL.append(((OHEN[0] + .16 * math.sin(i * 2.4) * (1 + 2 * u), OHEN[1] - .1 + .1 * math.cos(i * 1.9), 1.35 + 1.9 * u), (.07 + .26 * u) * (1 - u) ** .5))
    S_REF.data.energy *= 1 - .15 * zas
    sm = math.degrees(math.atan2((PX2 + JX2) / 2 - BG2[0], -((PY2 + JY2) / 2 - BG2[1])))
    dal = math.hypot((PX2 + JX2) / 2 - BG2[0], (PY2 + JY2) / 2 - BG2[1])
    ot = float(k(t, (52.8, 40.), (53.8, 36.), (55.6, 0.)))     # rameno se tiše přitočí nad ně
    LZ = BAGR.poza(BG2, sm, ot, (dal + .05, float(k(t, (52.8, 2.6), (54.4, 3.35), (56.3, 3.45)))), float(k(t, (52.8, 64.), (t0 - .08, 62.), (t0 + .42, -66., "i"), (60, -72.))), float(k(t, (t0, 1.), (t0 + .5, 0.))), (10 * math.sin(t * 5), -14 * puls(t, t0 - .15, .1, .5, .3)), .008 * math.sin(t * 21))
    bagrista(t, hl=(0, 4 - 6 * float(k(t, (57.6, 0.), (58.0, 1.))), 12 * float(k(t, (58.2, 0.), (58.5, 1.)))), Usmev=1, Udiv=puls(t, t0 + .2, .1, .4, .3), Mrk=0, Privrene=.5 * float(k(t, (54.4, 0.), (54.8, 1.), (56.0, 1.), (56.2, 0.))))
    sviti_bagr(.75)
    KUZ[0].hide_render = True
    lz = LZ.translation
    st = [(q_.x, q_.y, q_.z, .18) for q_ in (P.bod("head", (0, 0, 1.94)), J.bod("head", (0, 0, 2.0)))]
    vysyp(t, t0, ((PX2 + JX2) / 2, (PY2 + JY2) / 2, lz.z - .15), 420, .6, (.80, .42), (0, 0, -.4), st + [(q_[0], q_[1], 1.42, .30) for q_ in st], zem=.55 * zas)
    prach(t, t0 + .60, ((PX2 + JX2) / 2, (PY2 + JY2) / 2, .2), v=1.25)
    if t < t0 + .4:
        dech(t, pusa(P), (.4, -.8, .3), .5), dech(t, pusa(J), (-.4, -.8, .3), .5, .2)
    else:
        dech(t, pusa(P), (.4, -.8, .1), 1.5), dech(t, pusa(J), (-.4, -.8, .1), 1.5, .6)
    namir(S_VYPLN, (-2.3, .5, 1.9), (-.55, 2.4, 1.5), 52 - 16 * zas)
    cam = V(k(t, (52.8, (-2.95, -.70, 1.80)), (56.3, (-3.10, -.85, 1.90), "l"), (57.0, (-2.95, -.70, 2.0)), (59.15, (-2.30, -.05, 2.0), "l")))
    padaji(t, cam, ((53.8, 62, 32, 208, 36), (55.3, 50, 35, 205, 38), (57.7, 60, 33, 210, 36), (58.7, 46, 36, 206, 38), (59.25, 66, 30, 204, 34)))
    kamera(cam, k(t, (52.8, (-.10, 2.5, 1.70)), (53.8, (-.02, 2.5, 1.74)), (55.9, (.02, 2.5, 2.06)), (57.0, (-.12, 2.5, 1.80)), (59.15, (-.32, 2.45, 1.66))), k(t, (52.8, 56.), (56.0, 61.), (57.0, 58.), (59.15, 53.)), ruka=.007, t=t)


def Z_Q(t):
    """Arnymod v kabině: spokojeně kývne, mrkne do kamery a nad ním padají hvězdy."""
    misto("stavba"), stavba_svetla(t, .9, .7)
    sm = math.degrees(math.atan2((PX2 + JX2) / 2 - BG2[0], -((PY2 + JY2) / 2 - BG2[1])))
    BAGR.poza(BG2, sm, -9, (4.6, 3.5), -70, 0, (0, 0), .006 * math.sin(t * 21))
    kabina(t, (.30, -2.75, 1.98), (.38, -2.35, 2.0), 58.0, 60, hl=(4 * math.sin(t * 3), 3 - 9 * puls(t, 58.2, .12, .06, .16), 13 * float(k(t, (58.5, 0.), (58.8, 1.)))), Usmev=1, Mrk=float(k(t, (58.8, 0.), (58.95, 1.), (59.25, 1.), (59.42, 0.))), Zornice=.5)


ZABERY = [(0, .85, Z_A0), (.85, 2.3, Z_A), (2.3, 4.85, Z_B), (4.85, 7.0, Z_C), (7.0, 9.15, Z_D), (9.15, 10.6, Z_E), (10.6, 13.75, Z_F), (13.75, 19.8, Z_G), (19.8, 22.15, Z_H), (22.15, 24.5, Z_I), (24.5, 26.2, Z_J),
          (26.2, 31.0, Z_K), (31.0, 33.8, Z_L), (33.8, 44.4, Z_M), (44.4, 48.6, Z_N), (48.6, 52.0, Z_O), (52.0, 58.0, Z_P), (58.0, 60.01, Z_Q)]


def nastav(t):
    """Celý stav scény v čase t."""
    for q in VIDET.values():
        for o in q:
            o.hide_render = True
    for o in (*REKV, AUTO.pytel):
        o.hide_render = True
    B.P["neck"].scale = (1, 1, 1)
    OBL.clear(), SNH.clear()
    LETAVICE[0].hide_render = True
    f = next(f for a, b, f in ZABERY if a <= t < b)
    f(t)
    jerab(t)
    st = CASTI["ted"] == "stavba"
    JISKRY.o.hide_render, SNIH.o.hide_render, PARA.o.hide_render = not st, not SNH, not OBL
    PARA.set([tuple(p) for p, _ in OBL], [r_ for _, r_ in OBL])
    SNIH.set([tuple(p) for p, _ in SNH], [r_ for _, r_ in SNH])
    HVEZDY.o.location = kam.location
    m = (V((.35, .82, .52)) if st else V((.93, .12, .34))).normalized()
    MESIC.location = V(kam.location) + m * 295
    snezi(VLOCKY, t, 0, kam.location)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
