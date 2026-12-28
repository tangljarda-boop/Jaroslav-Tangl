"""Společná režie tří dílů „Kočka v letadle“: herci na letišti, auto FOLLOW ME, rekvizity do ruky, proudění vzduchu kolem křídla a dlaně, světlo na tváře, pusy podle hlasů, střídání záběrů."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letadla_svet import *          # noqa: E402,F403
from letadla_svet import deska, disk, mix, trubka          # noqa: E402,F401

HLASY = os.path.join(HERE, "letadla_hlas")
SLOVA = json.load(open(f"{HLASY}/slova.json"))
USTA = {c: np.zeros(int(KONEC * FPS) + 2) for c in "KMJ"}
DIL = [1]


def priprav_dil(dil, zac):
    """Barvy dílu a pohyby pus: každá věta hýbe pusou svého mluvčího (K, M, J)."""
    DIL[0] = dil
    nalada(dil, NEBE)
    for i, (v, t0) in enumerate(zip(SLOVA[str(dil)], zac)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/{dil}_L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        e, n0, U = np.minimum(1, e / max(np.sort(e)[int(.9 * len(e))], 1e-6)), round(t0 * FPS), USTA[v["kdo"]]
        U[n0:n0 + len(e)] = np.maximum(U[n0:n0 + len(e)], e[:len(U) - n0])


# ============================================================================ herci
for n_ in ("Jarpos_pilot", "Kubmod_letec", "Marmodl_vez", "Arnymod", "Taxi", "Rc"):
    nacti(n_)
J, K, M, P, A = Muz("Jarpos_pilot"), Muz("Kubmod_letec"), Muz("Marmodl_vez"), Pepa(), Kocour()
VY = oblec_arnyho(A)
L, RC, JET, VRT, H = Letadlo(), Letadlo("rc", .165), Jet(), Vrtulnik(), Holub()
HJ = Hejno(18, H)
CEL = lambda jm: [o for o in bpy.data.collections[jm].objects if o.type in ("MESH", "FONT")]
LIDE = {J: CEL("Jarpos_pilot"), K: CEL("Kubmod_letec"), M: CEL("Marmodl_vez"), P: CEL("Pepamodl_letiste"), A: [A.body, A.face, *VY.values()]}
for q_ in (J, K, M, P):
    hd_ = q_.hd
    MIRY[q_] = (hd_["hips"].z - .008, hd_["foot.L"].z, hd_["upper_arm.L"].z - .96 * ((hd_["forearm.L"] - hd_["upper_arm.L"]).length + (hd_["hand.L"] - hd_["forearm.L"]).length), abs(hd_["upper_arm.L"].x) + .09)
SIRE = {J: .125, M: .105, K: .088, P: abs(P.hd["foot.L"].x)}


def w(t, t0, t1=1e9, a=.22, b=.26):
    """Náběh a doznění: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def pop(t, t0, t1=1e9):
    """Vyskočení věci: 0 → 1 s malým přeskokem v t0, v t1 zase zmizí."""
    return float(k(t, (t0, 0.), (t0 + .14, 1.14, "o"), (t0 + .24, 1.), (t1, 1.), (t1 + .09, 0., "i")))


def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


def mrkani(t, posun=0.):
    return mrk(t, *(posun + 2.9 * i + .7 * math.sin(i * 2.3 + posun) for i in range(1, 21)))


def tvar(t, c, usm=.5, **kw):
    """Obličej: pusa podle hlasu, úsměv ustupuje slabikám, oči mrkají."""
    u = usta(t, c)
    d = dict(Usmev=usm * (1 - .5 * u), Udiv=.85 * u, OboNahoru=.2 + .35 * u, Mrk=mrkani(t, {"K": 0, "M": .9, "J": 1.7}[c]))
    d.update(kw)
    return d


def smer(a, b, u):
    return tuple(V(a).lerp(V(b), u))


def prostor(x, y, yaw, z=0.):
    """Bod a směr v prostoru těla → svět."""
    return lambda *p: tuple(tel(x, y, yaw, p) + V((0, 0, z))), lambda *v: tuple(Rz(yaw) @ V(v))


def stuj(q, x, y, yaw=0, z=0., **kw):
    """Stojí, ruce podél těla; z = výška podlahy."""
    d = stoj(q, x, y, yaw)
    for s, sg in (("L", 1), ("R", -1)):
        d["f" + s] = (*tel(x, y, yaw, (sg * SIRE[q], -sg * .015, MIRY[q][1])), yaw + sg * 9, 0)
    for n in ("hip", "L", "R", "fL", "fR"):
        d[n] = (*d[n][:2], d[n][2] + z, *d[n][3:])
    d.update(kw)
    return d


def poj(q, x, y, yaw=0, z=0., **kw):
    """Postoj s rukama v prostoru těla: L, R body, Ld, Rd, Lp, Rp, Lpole, Rpole směry."""
    b, n = prostor(x, y, yaw, z)
    return stuj(q, x, y, yaw, z, **{a: (b(*v) if a in ("L", "R") else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v) for a, v in kw.items()})


def chuze(q, d, draha, **kw):
    """Chůze s rozměry podle postavy."""
    return jdi(q, d, draha, sire=SIRE[q] * .85, **({**dict(delka=.62, zdvih=.045, mach=.10), **kw} if q is K else kw))


def ukazovacek(q, s, u):
    """u = 1 nechá ukazováček natažený, i když je ruka v pěst."""
    if q is not P:
        for i, v in ((1, .8), (2, .9), (3, .55)):
            q.P[f"ukazovak{i}.{s}"].constraints[0].influence = v * (1 - u)


VOLNE = Matrix.Identity(4)


def jen_ruka(q, s=".R", on=True):
    """Pohled vlastníma očima: z postavy je vidět jen paže."""
    for o in LIDE[q]:
        if o.name.endswith(("_Oblicej", "_licka")):
            o.hide_render = on
            continue
        m = o.modifiers.get("JenRuka")
        if m is None:
            ok = {g.index for g in o.vertex_groups if g.name.endswith(s) and not g.name.startswith(("thigh", "shin", "foot", "toe", "shoulder"))}
            g = o.vertex_groups.new(name="_ruka")
            g.add([v.index for v in o.data.vertices if sum(e.weight for e in v.groups if e.group in ok) > .5], 1, "REPLACE")
            m = o.modifiers.new("JenRuka", "MASK")
            m.vertex_group = "_ruka"
            o.modifiers.move(len(o.modifiers) - 1, 0)
        m.show_render = m.show_viewport = on


def hraj(q, d, X=VOLNE):
    """Zapózuje postavu ve světě nebo v prostoru vozu X; klíč prst = (strana, 0…1) natáhne ukazováček."""
    d = dict(d)
    s, u = d.pop("prst", ("L", 0))
    for c in "LR":
        ukazovacek(q, c, u if c == s else 0)
    q.arm.matrix_world = X
    q.poza(**d)
    q.X = X


def ruka(q, s):
    """Střed dlaně ve světě."""
    return q.X @ q.dlan("." + s)


def drz(o, kde, osa, otoc=0., posun=(0, 0, 0), mer=1.):
    """Věc v ruce: počátek v bodě kde, její osa Z míří podle osa."""
    R_ = V(osa).to_track_quat("Z", "Y").to_matrix() @ Rz(otoc)
    o.matrix_world = T(V(kde) + R_ @ V(posun)) @ R_.to_4x4() @ Z4(mer)
    return o


def mezi_rukama(o, a, b, u=.5, otoc=0.):
    """Tyč (osa Z, počátek dole) vedená dvěma body; u = kde na tyči (v metrech od počátku) leží bod a."""
    d = (V(b) - V(a)).normalized()
    return drz(o, V(a) - d * u, d, otoc)


# ============================================================================ světlo na herce
HER = bpy.data.collections.new("Herci_svetlo")


def do_svetla(*O_):
    for o in O_:
        if o.name not in HER.objects:
            HER.objects.link(o)


for v_ in LIDE.values():
    do_svetla(*v_)
for s_ in (L, RC, H):
    do_svetla(*s_.d.values())
for q_ in HJ.o:
    do_svetla(*q_.values())
KLIC, LEM = lampa("Klic", "SUN", (0, 0, 0), (0, 1, -1), 1., "#FFF0DC", angle=.6), lampa("Lem", "SUN", (0, 0, 0), (0, -1, -1), 1., "#FFC98A", angle=.3)
for o_ in (KLIC, LEM):
    o_.light_linking.receiver_collection = o_.light_linking.blocker_collection = HER
BOD = [lampa(f"Bod{i}", "POINT", (0, 0, 3), (0, 0, 0), 0, "#FFC878", shadow_soft_size=.25) for i in range(3)]
KLB = {1: ("#FFE3C4", "#FFB061"), 2: ("#FFEDE2", "#FFCFA0"), 3: ("#CFE0FF", "#FFB070")}


def svetla(klic=1.5, lem=1.2, strana=1, body=(), vyska=.42):
    """Měkké světlo od kamery jen na herce (strana 1 = zleva), protisvětlo za nimi; body = [(poloha, síla, barva)] lampy. Volat až po kamera()."""
    q = kam.rotation_euler.to_matrix()
    vp = V((q @ V((1, 0, 0))).xy.to_3d()).normalized()
    do_ = V((-(q @ V((0, 0, 1)))).xy.to_3d()).normalized()
    KLIC.rotation_euler = (do_ + vp * .75 * strana + V((0, 0, -vyska))).to_track_quat("-Z", "Y").to_euler()
    LEM.rotation_euler = (-do_ - vp * .5 * strana + V((0, 0, -.7))).to_track_quat("-Z", "Y").to_euler()
    KLIC.data.energy, LEM.data.energy = klic * 1.22, lem
    KLIC.data.color, LEM.data.color = (srgb(b)[:3] for b in KLB[DIL[0]])
    for o, b in zip(BOD, [*body, *[((0, 0, 3), 0, "#FFC878")] * 3]):
        o.location, o.data.energy, o.data.color = b[0], b[1], srgb(b[2] if len(b) > 2 else "#FFC878")[:3]
        o.hide_render = b[1] <= 0


# ============================================================================ auto FOLLOW ME (z taxíku)
AUTO = O["Taxi"]
PRUZ = bpy.data.objects.new("Pruzeni", None)
sc.collection.objects.link(PRUZ)
PRUZ.parent = AUTO
KOLA = [O[f"Taxi_kolo{i}"] for i in range(4)]
for o_ in list(AUTO.children):
    if o_ not in KOLA and o_ is not PRUZ:
        o_.parent = PRUZ
for n_ in ("cedule", "t1", "t2", "t3", "t4", "t5", "sklo_dveri", "z1", "z2"):
    O["Taxi_" + n_].hide_render = True
VOLANT = O["Taxi_volant"]
g_ = Obj("Fm_cedule").box((-.45, 0, 2.02), (.16, 1.44, .46), VGU).box((-.45, 0, 2.02), (.18, 1.36, .38), VZL).box((-.45, 0, 1.80), (.30, .9, .06), VGU)
for sg_ in (-1, 1):
    g_.cyl((-.10, sg_ * .46, 1.74), (-.10, sg_ * .46, 1.80), .10, .10, VGU, 9).cyl((-.10, sg_ * .46, 1.80), (-.10, sg_ * .46, 1.94), .085, .06, mat("fm_majak", "#FF8A1E", .3, em=2.2), 9)
    for i_ in range(8):                                        # černožlutá šachovnice na boku
        for j_ in range(2):
            g_.box((1.02 - .24 * i_ + (.12 if j_ else 0), sg_ * .957, .74 + .07 * j_), (.12, .012, .07), VGU)
g_ = g_.done()
g_.parent = PRUZ
CED = [g_] + [napis("Fm_text", "FOLLOW ME", .235, (-.45 + sx * .095, 0, 2.02), VGU, (90, 0, 90 * sx), PRUZ) for sx in (-1, 1)] + [napis("Fm_bok", "LETIŠTĚ", .19, (-.50 * sy + .02, sy * .958, .60), VGU, (90, 0, 0 if sy < 0 else 180), PRUZ) for sy in (-1, 1)]
AUTO_O = [o for o in PRUZ.children if not o.hide_render] + KOLA + [o for o in AUTO.children_recursive if o.type == "MESH" and o not in KOLA and not o.hide_render and o.parent is not PRUZ]
MAJ_ = [lampa(f"Majak{i}", "SPOT", (0, 0, 0), (1, 0, 0), 0, "#FF9A2E", spot_size=rad(60), spot_blend=.8, shadow_soft_size=.05) for i in range(2)]
SVL = [lampa(f"Svetlomet{sg}", "SPOT", (2.30, sg * .60, .68), (9, sg * .75, .0), 500, "#FFD894", spot_size=rad(56), spot_blend=.7, shadow_soft_size=.05) for sg in (-1, 1)]
for o_ in SVL:
    o_.parent = PRUZ


def auto(x=0., y=0., yaw=0., draha=0., klop=0., zhoup=0., naklon=0., rejd=0., t=0.):
    """Auto FOLLOW ME: čelo míří po +X; draha točí koly. Vrací matici karoserie (do ní se sedí)."""
    AUTO.matrix_world = X = T(x, y, 0) @ Rz(yaw).to_4x4()
    auto.K = KR_ = T(0, 0, zhoup) @ T(0, 0, .5) @ (Ry(klop) @ Rx(naklon)).to_4x4() @ T(0, 0, -.5)
    PRUZ.matrix_local = KR_
    for i, o in enumerate(KOLA):
        o.rotation_mode = "XYZ"
        o.rotation_euler = (0, draha / .335, rad(rejd) if i < 2 else 0)
    VOLANT.rotation_euler = (Ry(24) @ Rx(-rejd * 6)).to_euler()
    auto.rejd = rejd
    for i, o in enumerate(MAJ_):
        a = t * 400 + 180 * i
        c = X @ KR_ @ V((-.10, -.46 if i else .46, 1.99))
        o.location, o.data.energy = c, 170 * max(0, math.cos(rad(a))) ** .5
        o.rotation_euler = (Rz(a) @ V((1, 0, -.25))).to_track_quat("-Z", "Y").to_euler()
    return X @ KR_


def jizda(t):
    """Drobné chvění karoserie při jízdě."""
    return dict(zhoup=.006 * math.sin(t * 13) + .004 * math.sin(t * 21 + 1), klop=.25 * math.sin(t * 6.3), naklon=.35 * math.sin(t * 4.7 + .5), t=t)


def sedi(x, y, z=.57, **kw):
    """Sedí v autě a kouká dopředu (+X), souřadnice vozu."""
    d = dict(hip=(x, y, z), yaw=90, pitch=-9, bend=15, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=(x + .34, y + .15, .82), R=(x + .34, y - .15, .82), Ld=(1, -.15, -.25), Rd=(1, .15, -.25), Lpole=(-.4, .6, -.6), Rpole=(-.4, -.6, -.6),
             pest=(20, 20), fL=(x + .64, y + .15, .44, 90, 0), fR=(x + .64, y - .15, .44, 90, 0), kolena=(.35, 0, 1))
    d.update(kw)
    return d


def uchop(bod, prsty, dlan):
    """Zápěstí tak, aby dlaň ležela na bodu: prsty = směr prstů, dlan = kam se dlaň dívá."""
    p, n_ = V(prsty).normalized(), V(dlan).normalized()
    return V(bod) - p * .078 - n_ * .026


def za_volantem(**kw):
    """Řidič drží volant na deseti a dvou hodinách (věnec Ø 35 cm, střed .60, .42, .965)."""
    q = {}
    for s_, a in (("L", 24), ("R", 156)):
        a = rad(a - auto.rejd * 6)
        ven = Ry(24) @ V((0, math.cos(a), math.sin(a)))
        pr = Ry(24) @ V((1, 0, 0)) + V((0, 0, .25))
        q[s_], q[s_ + "d"], q[s_ + "p"] = uchop(V((.60, .42, .965)) + ven * .175, pr, -ven), pr, -ven
    d = sedi(.02, .42, **{a: tuple(b) for a, b in q.items()}, pest=(58, 58), pitch=-7, bend=12, fL=(.70, .56, .44, 90, 0), fR=(.72, .30, .44, 90, 0))
    d.update(kw)
    return d


# ============================================================================ rekvizity do ruky
ALU, HLI, SVH = sm("rk_alu", "#C9D2DE", .35, .6), sm("rk_hlinik", "#9AA6B8", .4, .5), mat("rk_hulka", "#FF6A1E", .4, em=3.2)
KAV, POR = mat("rk_kava", "#5A331C", .15), mat("rk_porcelan", "#F4EFE6", .35)
VECI = {}


def vec(jm, g, bevel=0, obr=.006):
    o = g.done(bevel)
    if obr:
        obrys(o, obr)
    VECI[jm] = zapec(o)
    do_svetla(o)
    return o


g_ = Obj("Lopata").cyl((0, 0, .40), (0, 0, 1.30), .017, .017, VDR, 8).cyl((0, 0, .30), (0, 0, .44), .026, .020, OCL, 8).box((0, 0, 1.40), (.17, .030, .030), VCE).box((-.075, 0, 1.345), (.022, .028, .12), VCE).box((.075, 0, 1.345), (.022, .028, .12), VCE).box((0, 0, 1.29), (.17, .028, .024), VCE)
for i_ in range(6):                                            # prohnutá radlice
    a_, b_ = -.21 + .07 * i_, -.21 + .07 * (i_ + 1)
    zb = lambda x: -.045 + .9 * x * x
    g_.poly([(a_, zb(a_), 0), (b_, zb(b_), 0), (b_, zb(b_) + .012, .36), (a_, zb(a_) + .012, .36)], ALU if i_ % 2 else HLI)
LOPATA = vec("lopata", g_)
g_ = Obj("Koste").cyl((0, 0, .12), (0, 0, 1.40), .015, .015, VDR, 8).box((0, 0, .12), (.40, .07, .07), VCE)
for i_ in range(11):
    g_.box((-.185 + .037 * i_, 0, .045), (.032, .06 + .012 * (i_ % 2), .10), VZL if i_ % 2 else sm("rk_steti", "#E0A52B", .9))
KOSTE = vec("koste", g_)
HULKY = [vec(f"hulka{i}", Obj(f"Hulka{i}").cyl((0, 0, -.06), (0, 0, .06), .017, .017, TMA_, 8).cyl((0, 0, .06), (0, 0, .36), .026, .017, SVH, 9), obr=0) for i in range(2)]
g_ = Obj("Rucni_vys").box((0, 0, .055), (.058, .032, .13), TMA_).box((0, -.018, .078), (.044, .006, .040), VTY).cyl((.018, .002, .12), (.018, .002, .26), .007, .005, TMA_, 7).cyl((-.014, 0, .12), (-.014, 0, .137), .009, .009, VOR, 8).box((.031, 0, .05), (.007, .020, .045), VCE)
for i_ in range(4):
    g_.box((0, -.0175, .020 + .009 * i_), (.036, .005, .004), PLE3)
VYSR = vec("vys", g_, .003, .003)
g_ = rot(Obj("Hrnek"), [(.0, 0), (.036, 0), (.041, .012), (.041, .095), (.036, .095), (.035, .080), (.0, .080)], POR, 14)
trubka(g_, [(.040, 0, .078), (.064, 0, .074), (.070, 0, .048), (.060, 0, .024), (.040, 0, .018)], .006, POR, 6)
g_.cyl((0, 0, .076), (0, 0, .082), .034, .034, KAV, 12).box((0, -.0415, .050), (.040, .002, .036), VCE)
HRNEK = vec("hrnek", g_, 0, .004)
g_ = Obj("Dalekohled")
for sg_ in (-1, 1):
    g_.cyl((sg_ * .038, 0, 0), (sg_ * .038, -.075, 0), .024, .034, TMA_, 10).cyl((sg_ * .038, -.075, 0), (sg_ * .038, -.135, 0), .040, .042, TMA_, 10).cyl((sg_ * .038, -.135, 0), (sg_ * .038, -.137, 0), .034, .034, mat("rk_cocka", "#5FC7D8", .08, em=.25), 10).cyl((sg_ * .038, -.095, 0), (sg_ * .038, -.108, 0), .0435, .0435, VZL, 10)
g_.box((0, -.045, 0), (.05, .05, .022), TMA_).cyl((0, -.03, .012), (0, -.065, .012), .010, .010, OCL, 8)
DALEK = vec("dalekohled", g_, 0, .004)
VYS = [O["Rc_vysilacka"], O["Rc_packa_L"], O["Rc_packa_P"], O["Rc_antenka"]]
VYS_K = [o.matrix_world.copy() for o in VYS]
do_svetla(*VYS)


def vysilacka(X, l=(0, 0), p=(0, 0)):
    """RC vysílačka: matice X, výchylky páček (do stran, nahoru) ve stupních."""
    for o, Q, (a, b) in zip(VYS, VYS_K, ((0, 0), l, p, (0, 0))):
        o.matrix_world = X @ Q @ (Rx(b) @ Rz(a)).to_4x4()


def drzi_vys(q, x, y, yaw=0, z=0., vys=None, vp=.24, l=(0, 0), p=(0, 0), sklon=-118):
    """Poloha vysílačky před břichem a úchopy obou rukou; vrací slovník do pózy."""
    h = (MIRY[q][0] + (.20 if q is K else .16)) if vys is None else vys
    c = tel(x, y, yaw, (0, -vp, h)) + V((0, 0, z))
    X = T(c) @ (Rz(yaw) @ Rx(sklon) @ Ry(180)).to_4x4()
    vysilacka(X, l, p)
    d = {}
    for s, sg in (("L", 1), ("R", -1)):
        d[s] = tuple(c + Rz(yaw) @ V((sg * .150, .050, -.012)))
        d[s + "d"], d[s + "p"] = tuple(Rz(yaw) @ V((-sg * .42, -.85, .10))), tuple(Rz(yaw) @ V((-sg * .8, .30, -.15)))
        d[s + "pole"] = tuple(Rz(yaw) @ V((sg * .7, .5, -.6)))
    d["pest"] = (46, 46)
    return d


# ============================================================================ Pepova práce v pozadí
def pepa_lopata(t, x, y, yaw=0, tempo=1.7, **kw):
    """Nabírá sníh a hází ho na hromadu po své levici. Vrací (póza, fáze)."""
    f = (t / tempo) % 1
    b, d_ = prostor(x, y, yaw)
    nab = float(k(f, (0, 0.), (.30, 1.), (.42, 1.), (.62, 0.), (1., 0.)))      # 1 = radlice u země
    hod = float(k(f, (.42, 0.), (.60, 1., "i"), (.80, 1.), (1., 0.)))
    a = V(b(-.02 + .20 * hod, -.52 - .10 * nab, .62 - .26 * nab + .20 * hod))      # spodní ruka
    c = V(b(-.20 - .10 * hod, -.18 + .06 * nab, 1.02 + .04 * nab - .06 * hod))      # horní ruka
    mezi_rukama(LOPATA, a, c, .62 + .10 * nab, 8 * hod)
    o_ = (c - a).normalized()
    d = stuj(P, x, y, yaw, bend=16 + 24 * nab, twist=-6 + 34 * hod, L=tuple(a + V(d_(.05, .04, .03))), R=tuple(c + V(d_(-.03, .02, .06))), Ld=d_(-.75, -.45, -.3), Rd=d_(.35, -.75, -.4), Lp=tuple(-o_.cross(V(d_(1, 0, 0)))), Rp=d_(0, -.4, -.9), pest=(62, 62), hlava=(18 * hod, 14 * nab))
    d["hip"] = (*b(0, .06 * nab, 0)[:2], MIRY[P][0] - .07 * nab)
    d.update(radost=.25, mrknuti=0, zavrene_oci=mrkani(t, 2.1))
    d.update(kw)
    return d, f


def pepa_hulky(t, x, y, yaw=0, f=1.15, **kw):
    """Řídí provoz svítícími hůlkami: obě paže do kříže a od sebe."""
    b, d_ = prostor(x, y, yaw)
    u = .5 + .5 * math.sin(2 * math.pi * f * t)
    d = stuj(P, x, y, yaw, bend=2, L=b(.42 - .20 * u, -.22, 1.52 + .18 * u), R=b(-.42 + .20 * u, -.22, 1.52 + .18 * u), Ld=d_(.35 - .75 * u, -.25, .9), Rd=d_(-.35 + .75 * u, -.25, .9), Lp=d_(0, -1, 0), Rp=d_(0, -1, 0), Lpole=d_(.8, .2, -.8), Rpole=d_(-.8, .2, -.8), pest=(66, 66))
    d.update(radost=.35, zavrene_oci=mrkani(t, 2.1))
    d.update(kw)
    return d


ZDVIH = {}
for s_ in "LR":                                                # hůlka vyčnívá z pěsti na straně palce
    a_ = P.hd["thumb.01." + s_] - P.hd["hand." + s_] if "thumb.01." + s_ in P.hd else V((0, -1, 0))
    f_ = P.hd[P.PROSTREDNIK + "." + s_] - P.hd["hand." + s_]
    ZDVIH[s_] = (a_ - f_ * (a_.dot(f_) / f_.length_squared)).normalized()


def dej_hulky():
    """Svítící hůlky do Pepových pěstí (volat po hraj)."""
    for o, s in zip(HULKY, "LR"):
        drz(o, ruka(P, s), P.G["hand." + s] @ ZDVIH[s])


def hromada():
    """Pepova pýcha: pečlivě uplácaná hromada sněhu s vlaječkou."""
    g = Obj("Hromada")
    rr = random.Random(4)
    rot(g, [(1.02, 0), (.93, .20), (.78, .42), (.56, .66), (.30, .84), (.0, .92)], SNIH, 13)
    g.bm.verts.ensure_lookup_table()
    for q in g.bm.verts:
        if q.co.z > .02:
            q.co += V((rr.uniform(-.05, .05), rr.uniform(-.05, .05), rr.uniform(-.03, .03)))
    o = g.done()
    g2 = Obj("Hromada_vlajka").cyl((0, 0, .85), (0, 0, 1.45), .012, .010, VDR, 6).poly([(0, 0, 1.44), (.30, 0, 1.34), (0, 0, 1.22)], VCE).poly([(0, .002, 1.22), (.30, .002, 1.34), (0, .002, 1.44)], VCE)
    return o, g2.done()


HROM, VLAJ = hromada()


def dej_hromadu(x, y, mer=1., vlajka=True, z=0.):
    HROM.matrix_world = T(x, y, z) @ Z4((mer, mer, mer))
    VLAJ.matrix_world = T(x, y, z + .92 * (mer - 1)) @ R4(20)
    HROM.hide_render, VLAJ.hide_render = mer < .02, not vlajka


# ============================================================================ částice
VLO = mat("rz_vlocka", "#FFFFFF", .8, em=.65)
VLO.cycles.emission_sampling = "NONE"


class Prach:
    """Sníh hnaný proudem vzduchu, prach od kol, chuchvalce."""
    def __init__(self, jm, n, m=VLO):
        self.n, self.v = n, Vlocky(n, m)
        self.o = sc.collection.objects["Vlocky"]
        self.o.name = self.me = jm
        rr = np.random.default_rng(len(jm) * 7 + n)
        self.B = rr.random((n, 8))

    def fuk(self, t, t0, t1, zdroj, smer_, v=20., sir=.25, zivot=1.2, vel=.05, pad=.6, roz=.4, odpor=1.2, zem=.02):
        """Proud od t0 do t1: z místa zdroj ve směru smer_, rychlost v, kužel sir, částice rostou a slábnou."""
        B = self.B
        u = t - (t0 + B[:, 0] * (t1 - t0))
        ziv = zivot * (.5 + .5 * B[:, 1])
        on = (u > 0) & (u < ziv)
        d = np.array(V(smer_).normalized())
        s = np.array(V(smer_).normalized().orthogonal())
        q = np.cross(d, s)
        a = 2 * np.pi * B[:, 2]
        ro = np.sqrt(B[:, 3])
        kol = s[None] * (np.cos(a) * ro)[:, None] + q[None] * (np.sin(a) * ro)[:, None]
        dr = v * (.55 + .45 * B[:, 4]) * (1 - np.exp(-odpor * np.maximum(u, 0))) / odpor
        Q = np.array(V(zdroj))[None] + kol * roz + d[None] * dr[:, None] + kol * (sir * dr)[:, None]
        Q[:, 2] = np.maximum(zem, Q[:, 2] - .5 * pad * np.maximum(u, 0) ** 2)
        r_ = np.where(on, vel * (.4 + B[:, 5]) * np.sin(np.pi * np.clip(u / ziv, 0, 1)) ** .6, 0)
        self.v.set(Q, r_)
        self.o.hide_render = not on.any()

    def body(self, Q, r_):
        """Přímo zadané body."""
        P_, R_ = np.zeros((self.n, 3)), np.zeros(self.n)
        m = min(self.n, len(Q))
        P_[:m], R_[:m] = np.asarray(Q, float)[:m], np.broadcast_to(r_, (len(Q),))[:m]
        self.v.set(P_, R_)
        self.o.hide_render = m == 0


PR1, PR2 = Prach("Prach1", 1100), Prach("Prach2", 260)
KAPKY = Prach("Kapky", 70, KAV)


class Proud:
    """Přesné obtékání profilu (Žukovského zobrazení s Kuttovou podmínkou): částice nad křídlem ty dolní předběhnou a za křídlem všechny stočí dolů."""
    def __init__(self, mu, uhel, y, x0=-6., x1=6., dt=.03):
        mu, al = complex(*mu), rad(uhel)
        R_ = abs(1 - mu)
        be = math.asin(mu.imag / R_)
        G = 4 * math.pi * R_ * math.sin(al + be)
        ot = np.exp(-1j * al)                                  # otočí obraz tak, aby proud přitékal vodorovně

        def rychlost(z):
            s = np.sqrt(z * z / 4 - 1 + 0j)
            a, b = z / 2 + s, z / 2 - s
            q = np.where(abs(a - mu) >= abs(b - mu), a, b)
            d = q - mu
            d = np.where(abs(d) < R_ * 1.0005, d / np.maximum(abs(d), 1e-9) * R_ * 1.0005, d)
            n = 1 - 1 / q ** 2
            return np.conj((ot - R_ * R_ / ot / d ** 2 + 1j * G / (2 * math.pi * d)) / np.where(abs(n) < .04, .04, n))
        z = (x0 + 1j * np.asarray(y, float)) / ot
        C = [z]
        for _ in range(int(1.5 * (x1 - x0) / dt)):
            v1 = rychlost(z)
            z = z + dt * rychlost(z + .5 * dt * v1)
            C.append(z)
        Z_ = np.array(C) * ot                                  # čas × proudnice
        self.X, self.Y, self.dt, self.x1, self.N = Z_.real, Z_.imag, dt, x1, len(C)
        th = np.linspace(0, 2 * np.pi, 41)[:-1]
        q = mu + R_ * np.exp(1j * th)
        self.obrys = (q + 1 / q) * ot                          # tvar profilu ve stejném natočení
        self.hor = np.array([self.Y[np.argmin(abs(self.X[:, j])), j] > 0 for j in range(len(z))])      # která proudnice projde nad profilem

    def stav(self, cas, posun=None):
        """Poloha částic (jedna na každé proudnici) v čase od startu; vrací x, y, rychlost a zda jsou vidět."""
        f = np.clip(np.asarray(cas, float) / self.dt, 0, self.N - 2)
        i = f.astype(int)
        u = f - i
        j = np.arange(self.X.shape[1])
        x, y = self.X[i, j] * (1 - u) + self.X[i + 1, j] * u, self.Y[i, j] * (1 - u) + self.Y[i + 1, j] * u
        return x, y, np.hypot(self.X[i + 1, j] - self.X[i, j], self.Y[i + 1, j] - self.Y[i, j]) / self.dt, (np.asarray(cas) > 0) & (x < self.x1)


class Proudnice:
    """Vločky unášené proudem: řady startují v pravidelných rozestupech, horní a dolní polovina mají svou barvu."""
    def __init__(self, jm, proud, rad_=16, hor="#8FD0FF", dol="#FFA850", vrstev=1, sir=.0, cara=.012):
        self.p, self.rad_, self.vr, self.sir = proud, rad_, vrstev, sir
        n = proud.X.shape[1]
        self.o = []
        for q, b in (("h", hor), ("d", dol)):
            m = mat(f"rz_{jm}_{q}", b, .7, em=1.25)
            m.cycles.emission_sampling = "NONE"
            v = Vlocky(n * rad_ * vrstev, m)
            o = sc.collection.objects["Vlocky"]
            o.name = f"{jm}_{q}"
            self.o.append((v, o))
        self.rr = np.random.default_rng(3).random((rad_ * vrstev, n))
        self.cary = []
        for q, b, sg in (("h", hor, 1), ("d", dol, -1)):
            cu = bpy.data.curves.new(f"{jm}_cary_{q}", "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", cara, 0, 1
            for j in range(n):
                if proud.hor[j] != (sg > 0):
                    continue
                i = np.flatnonzero((abs(proud.X[:, j]) < 5.2))[::4]
                sp = cu.splines.new("POLY")
                sp.points.add(len(i) - 1)
                sp.points.foreach_set("co", np.stack([proud.X[i, j], 0 * i + .25, proud.Y[i, j], 0 * i + 1.], 1).ravel())
            m = mat(f"rz_{jm}_cara_{q}", b, .8, em=.42)
            m.cycles.emission_sampling = "NONE"
            cu.materials.append(m)
            o = bpy.data.objects.new(cu.name, cu)
            sc.collection.objects.link(o)
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.cary.append(o)

    def skryj(self, on=True):
        for _, o in self.o:
            o.hide_render = on

    def set(self, t, X, mer=1., rozestup=.55, vel=.03, sila=1., tah=.10):
        """X = matice: místní X po proudu, Z nahoru, Y do strany; rozestup mezi řadami v čase proudu; tah = délka čárky v čase proudu."""
        n = self.p.X.shape[1]
        Q, S_, R_, H_ = [], [], [], []
        for a in range(self.rad_):
            for b in range(self.vr):
                c = ((t / rozestup + a + b * .37) % self.rad_) * rozestup
                x, y, v, on = self.p.stav(np.full(n, c))
                x2, y2, *_ = self.p.stav(np.full(n, c + tah))
                s = (b - (self.vr - 1) / 2) * self.sir + (self.rr[a * self.vr + b] - .5) * .3 * self.sir
                Q.append(np.stack([x * mer, s, y * mer], 1)), S_.append(np.stack([(x2 - x) * mer, 0 * x, (y2 - y) * mer], 1))
                R_.append(np.where(on, vel * sila * (.8 + .4 * self.rr[a * self.vr + b]) * np.clip((x + 6) * 1.2, 0, 1) * np.clip((self.p.x1 - x) * 1.0, 0, 1), 0))
                H_.append(self.p.hor)
        Q, S_, R_, H_ = np.concatenate(Q), np.concatenate(S_), np.concatenate(R_), np.concatenate(H_)
        W_ = np.array(X)
        Q, S_ = Q @ W_[:3, :3].T + W_[:3, 3], S_ @ W_[:3, :3].T
        w_ = S_ / np.maximum(np.linalg.norm(S_, axis=1), 1e-9)[:, None]
        for (v, o), on in zip(self.o, (H_, ~H_)):              # osmistěn protažený po směru proudu
            r_ = np.where(on, R_, 0)
            z = np.sign(np.einsum("ij,kj->ki", v.t, w_))
            v.me.vertices.foreach_set("co", (Q[:, None] + v.t[None] * r_[:, None, None] + (z * (r_ > 0)[:, None])[:, :, None] * S_[:, None] * .5).ravel())
            v.me.update()
            o.hide_render = False
        for o in self.cary:
            o.matrix_world, o.hide_render = X @ Z4((mer, 1, mer)), False


Y_ = [-2.6, -2.1, -1.65, -1.25, -.92, -.62, -.36, -.12, .12, .36, .62, .92, 1.25, 1.65, 2.1, 2.6]
PROF = Proud((-.10, .10), 7., Y_)                              # řez křídla
PROU = Proudnice("Kridlo_proud", PROF, 17, vrstev=2, sir=.5)
DLAN_P = Proud((0, .0001), 24., [-1.9, -1.45, -1.05, -.70, -.40, -.12, .16, .46, .80, 1.2, 1.7], x0=-5, x1=5)
DLAN = Proudnice("Dlan_proud", DLAN_P, 15, vrstev=2, sir=.05, cara=.0009)


def rez_kridla():
    """Řez křídla dopravního letadla: přesně ten profil, který PROF obtéká; vpředu je vidět výztuha. Místní X po proudu, Z nahoru, délka po Y 0…5."""
    q = PROF.obrys
    n = len(q)
    BI, MO, ZL, TY = bpy.data.materials["lz_bila"], VTY, VZL, VTY2
    g = Obj("Rez_kridla")
    A_ = [g.bm.verts.new((z.real, 0, z.imag)) for z in q]
    B_ = [g.bm.verts.new((z.real, 6, z.imag)) for z in q]
    for i in range(n):
        j = (i + 1) % n
        f = g.bm.faces.new((A_[i], B_[i], B_[j], A_[j]))
        f.material_index = mix(g, MO if q[i].real < -1.55 else BI)
    c = q.mean()
    s_ = [complex(z.real * .955 + c.real * .045, z.imag * .80 + (z.real * -math.tan(rad(7)) * .2)) for z in q]
    for i in range(n):                                         # potah v řezu
        j = (i + 1) % n
        g.poly([(q[i].real, 0, q[i].imag), (q[j].real, 0, q[j].imag), (s_[j].real, 0, s_[j].imag), (s_[i].real, 0, s_[i].imag)], ZL)
    g.poly([(z.real, .10, z.imag) for z in s_], TY)
    for x in (-1.15, -.35, .45):                               # nosníky
        zh, zd = (sorted(z.imag for z in s_ if abs(z.real - x) < .30)[i] for i in (-1, 0))
        g.box((x, .05, (zh + zd) / 2), (.09, .10, zh - zd), ZL)
    for x in (-.75, .05):
        zc = -x * math.tan(rad(7)) + .16
        g.cyl((x, .085, zc), (x, .102, zc), .115, .115, ZL, 14).cyl((x, .08, zc), (x, .100, zc), .078, .078, TMA_, 14)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    o = g.done()
    do_svetla(o)
    return o


REZK = rez_kridla()


def sipka(jm, barva, sil=1.2):
    m = mat("rz_" + jm, barva, .5, em=sil)
    m.cycles.emission_sampling = "NONE"
    g = Obj(jm)
    P_ = [(-.13, 0), (.13, 0), (.13, .58), (.32, .58), (0, 1.0), (-.32, .58), (-.13, .58)]
    for y, sg in ((-.07, 1), (.07, -1)):
        g.poly([(x, y, z) for x, z in P_][::sg], m)
    for (a, b), (c, d) in zip(P_, P_[1:] + P_[:1]):
        g.poly([(a, .07, b), (c, .07, d), (c, -.07, d), (a, -.07, b)], m)
    return obrys(g.done(), .022)


SIPD, SIPH = [sipka(f"Sipka_dolu{i}", "#5FB8FF") for i in range(3)], [sipka(f"Sipka_nahoru{i}", "#FF9A2E") for i in range(3)]


def dej_sipku(o, kde, smer_, vel, sir=None):
    """Šipka z bodu kde směrem smer_; vel = délka, čelem ke kameře."""
    o.hide_render = vel < .02
    d = V(smer_).normalized()
    k_ = (kam.location - V(kde)).normalized()
    y = (-(k_ - d * k_.dot(d))).normalized()
    o.matrix_world = T(kde) @ Matrix((d.cross(-y).cross(d).cross(d) if False else y.cross(d), y, d)).transposed().to_4x4() @ Z4((sir or vel, sir or vel, vel))


# ============================================================================ jeviště
RUKODIL = [*VECI.values(), *VYS]
for q_ in J.keys:                                               # Jarpos umí i pořádný úlek (hodnoty nad 1)
    q_.slider_min, q_.slider_max = -1, 3

DOPLNKY = [HROM, VLAJ, REZK, *SIPD, *SIPH, PR1.o, PR2.o, KAPKY.o, *[o for _, o in PROU.o + DLAN.o], *PROU.cary, *DLAN.cary]
STROJE = {"L": L, "RC": RC, "JET": JET, "VRT": VRT, "H": H}


def scena(kdo=(), co=(), hejno=0, auto_=False):
    """Kdo a co je v záběru: kdo = postavy (J, K, M, P, A), co = klíče strojů a jména rekvizit; ostatní se schová."""
    kam.data.clip_start = .03
    if any(m.name == "JenRuka" and m.show_render for o in LIDE[K] for m in o.modifiers):
        jen_ruka(K, on=False)
    for q, v in LIDE.items():
        for o in v:
            o.hide_render = o.hide_viewport = q not in kdo
    if A in kdo:
        VY["bryle_celo"].hide_render = True
    for n, s in STROJE.items():
        if s.videt != (n in co):
            s.ukaz(n in co)
    for n, o in VECI.items():
        o.hide_render = n not in co
    for o in VYS:
        o.hide_render = "rc_vys" not in co
    for o in DOPLNKY:
        o.hide_render = True
    for o in AUTO_O + CED:
        o.hide_render = not auto_
    for o in SVL + MAJ_:
        o.hide_render = not auto_
    HJ.skryj(hejno)


def snih(t, hust=None, vitr=(.9, .1), rych=(0, 0, 0), vel=1., bez=None, pad=1.0, D=26., blizko=1.1):
    """Sněžení kolem kamery (hustota podle dílu)."""
    if SNIH_V is None:                                         # KROK < 7: sníh ještě není postavený
        return
    q = kam.rotation_euler.to_matrix()
    SNIH_V.set(t, kam.location, -(q @ V((0, 0, 1))), {1: .16, 2: .10, 3: .95}[DIL[0]] if hust is None else hust, vitr, pad, D, rych, vel, bez, blizko)
    SNIH_V.o.hide_render = False


def bez_kabiny(P_):
    """Maska: v kabině věže a v hangáru 1 nesněží."""
    v = (np.hypot(P_[:, 0] - VEZ.x, P_[:, 1] - VEZ.y) < 3.7) & (P_[:, 2] > 12.8) & (P_[:, 2] < 17.2)
    h = (P_[:, 0] > HAN["x0"]) & (P_[:, 0] < HAN["x1"]) & (abs(P_[:, 1] - HAN["y"]) < HAN["r"]) & (P_[:, 2] < HAN["h"])
    return v | h


def arny_v(t, sed=.37, paky=True, **kw):
    """Arny sedí v červeném letadle a drží knipl; čti po L.poza()."""
    y, p, n = L.uhly
    d = dict(kde=L.M @ V((0, .20, sed)), yaw=y, pitch=p, roll=n, akce=("Sed", 60), scale=L.mer, Mrk=mrkani(t, 1.3), usi=14 + 9 * math.sin(t * 31), mavni=(12, t * 14))
    if paky:
        g = L.d["knipl"].matrix_world @ L.klid["knipl"].inverted() @ V((0, -.055, .405))
        q = (T(d["kde"]) @ R4(y, p, n)).inverted() @ g
        d["tlapky"] = {"P.L": (q.x + .035, q.y + .02, q.z), "P.R": (q.x - .035, q.y + .02, q.z)}
    d.update(kw)
    A.poza(**d)


def krivka(B, u):
    """Hladká dráha body B (Catmull–Rom), u = 0…len(B)−1."""
    n = len(B) - 1
    i = max(0, min(n - 1, int(math.floor(u))))
    f = u - i
    a, b, c, d = (V(B[max(0, min(n, i + j))]) for j in (-1, 0, 1, 2))
    return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def po_draze(fn, t, sklon=1., e=.04, g=.9):
    """Poloha, otočení, stoupání a náklon stroje letícího po dráze fn(t); zatáčí náklonem."""
    a, b, c = V(fn(t - e)), V(fn(t)), V(fn(t + e))
    v1, v2 = b - a, c - b
    y = lambda v: math.degrees(math.atan2(v.x, -v.y))
    dy = (y(v2) - y(v1) + 180) % 360 - 180
    v = c - a
    return b, y(v), sklon * math.degrees(math.atan2(v.z, max(1e-6, math.hypot(v.x, v.y)))), max(-70, min(70, -g * dy / e * .25))


def na_kost(o, q, b):
    """Přilepí věc vymodelovanou v klidové póze na kost postavy."""
    o.matrix_world = q.X @ T(q.pos[b]) @ q.G[b].to_4x4() @ T(-q.hd[b])


def zasnez(q, cely=False, tl=.045):
    """Sněhový poprašek na postavě: horní plochy těla (cely = všechno kromě tváře) odsazené o vrstvu sněhu; hýbe se s kostrou."""
    z = max(LIDE[q], key=lambda o: len(o.data.polygons))
    if q is P:
        z = P.body
    bm = bmesh.new()
    bm.from_mesh(z.data)
    kr, hl = q.hd["neck"].z, q.hd["head"].z
    vys = max(v.co.z for v in bm.verts)
    def pryc(f):
        c = f.calc_center_median()
        tv = c.y < -.02 and hl - .02 < c.z < vys - .10 and abs(c.x) < .13
        ruka_ = abs(c.x) > abs(q.hd["hand.L"].x) - .02
        return tv or ruka_ or c.z < .2 or f.normal.z < (-.2 if cely else .30)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if pryc(f)], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004)
    bm.normal_update()
    for v in bm.verts:
        okraj = any(len(e.link_faces) < 2 for e in v.link_edges)
        v.co += v.normal * (tl * (.15 if okraj else .75 + .9 * abs(noise.noise(v.co * 11)))) + V((0, 0, 0 if okraj else tl * .5))
    me = bpy.data.meshes.new("Snih_na")
    bm.to_mesh(me), bm.free()
    me.materials.clear()
    me.materials.append(SNIH)
    for f in me.polygons:
        f.material_index, f.use_smooth = 0, False
    o = bpy.data.objects.new("Snih_na_" + z.name, me)
    sc.collection.objects.link(o)
    for g in z.vertex_groups:
        o.vertex_groups.new(name=g.name)
    o.parent, o.matrix_parent_inverse = z.parent, z.matrix_parent_inverse.copy()
    m = o.modifiers.new("Armature", "ARMATURE")
    m.object = q.arm
    if q is P and z.modifiers.get("Armature"):
        m.use_deform_preserve_volume = z.modifiers["Armature"].use_deform_preserve_volume
    do_svetla(o)
    return o


SN = {(q, c): zasnez(q, c) for q in (J, K, P) for c in (False, True)}
KLICE = Obj("Klice").cyl((0, 0, -.004), (0, 0, .004), .016, .016, MOS_ := mat("rk_klic", "#E2B04A", .3, metal=.7), 10)
for a_ in (-24, 6, 30):
    d_ = Ry(a_) @ V((0, 0, -1))
    KLICE.cyl(d_ * .014, d_ * .085, .0055, .0055, MOS_, 6).ball(d_ * .024, (.013, .004, .013), MOS_, 1).box(d_ * .078 + V((.008, 0, 0)), (.014, .004, .012), MOS_)
KLICE.box((.020, 0, -.060), (.034, .010, .060), VCE)
KLICE = vec("klice", KLICE, 0, .003)
STRSN = Obj("Snih_na_strese").ball((-.45, 0, 1.70), (.62, .66, .14), SNIH, 2)      # sníh na střeše auta
STRSN = STRSN.done()
STRSN.parent = PRUZ
DOPLNKY += [*SN.values(), STRSN]


def zabery(Z):
    """Vrátí funkci nastav(t): pustí záběr, do kterého čas t patří."""
    for (_, b, _), (c, _, _) in zip(Z, Z[1:]):
        assert abs(b - c) < 1e-6, (b, c)

    def nastav(t):
        for a, b, f in Z:
            if a <= t < b or b >= KONEC and t >= a:
                ZIV.set(t)
                snih(t)
                return f(t)
    return nastav
