"""
Věci pro 2. a 3. díl „Vánoc napůl“: figurka krále, účtenka, létající peněženka, mince, kapří šupina, loterijní buben, los, gril, lehátka, televize, deka,
poleno Pan Kakánek, sbor kluků, čepice pro španělskou rodinu a Jar rozpůlený neonovou čárou. Předlohy jen pro tvar, vše je postavené znovu z plošek.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_rezie import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402

TEX = os.path.join("..", "kultura_textury")                    # obr_uv() hledá od složky prani_textury
DRE, DRE2 = povrch(mat("w2_drevo", "#B9793F", .7), 12, tah=(1, 1, 6), barva=.16, relief=.2), mat("w2_drevo_tm", "#7A4A26", .7)
PLET, PLETS = mat("w2_plet", "#E9B48C", .8), mat("w2_plet_tm", "#8A5636", .8)

# ============================================================================ figurky: jednotný panáček, z něj král, pastýři i Kakánci (výška stojícího .12)


def vloz(g, h, X):
    """Vloží do g hotový díl h na místo X; díl má vlastní síť, protože body přidané po sloučení se v bmeshi nedají poznat podle pořadí."""
    g.mats += [m for m in h.mats if m not in g.mats]
    for f in h.bm.faces:
        f.material_index = g.mats.index(h.mats[f.material_index])
    h.bm.transform(X)
    me = bpy.data.meshes.new("dil")
    h.bm.to_mesh(me)
    h.bm.free()
    g.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def panacek(cil, X=I4, plet=PLET, vlasy=None, telo=None, telo2=None, kalh=None, vousy=None, pokryv=None, drep=False, plast=None, drzi=None):
    """Figurka z pár plošek; X = umístění; pokryv = funkce(g, bod temene); drep = v podřepu (Kakánek)."""
    g = Obj("panacek")
    z0 = .030 if drep else .052                                # výška pasu
    n = (lambda c, r1, r2, h, m, seg=9: g.cyl(c, V(c) + V((0, 0, h)), r1, r2, m, seg))
    if drep:
        for sg in (-1, 1):                                     # kolena do stran, holínky na zemi
            g.cyl((sg * .012, .004, .030), (sg * .026, -.020, .034), .0125, .011, kalh, 7).cyl((sg * .026, -.020, .036), (sg * .024, -.014, .004), .0085, .0075, plet, 7)
            g.ball((sg * .024, -.019, .005), (.0085, .0135, .006), DRE2, 1)
    elif plast is None:
        for sg in (-1, 1):
            g.cyl((sg * .011, 0, .054), (sg * .012, 0, .004), .0125, .0095, kalh, 7).ball((sg * .012, -.004, .004), (.0095, .0145, .006), DRE2, 1)
    else:
        n((0, 0, 0), .034, .020, .062, plast, 11)
    n((0, 0, z0 - .004), .0225, .0175, .034, telo, 9)
    if telo2:
        g.box((0, -.018, z0 + .012), (.020, .008, .026), telo2)
    zr = z0 + .026                                             # ramena, paže k břichu (nebo drží věc)
    for sg in (-1, 1):
        ruka = (sg * .012, -.030, z0 + (.012 if not drep else .010)) if drzi or drep else (sg * .030, -.008, z0 - .002)
        g.cyl((sg * .0195, 0, zr), ruka, .0078, .0062, telo, 7).ball(ruka, (.0070,) * 3, plet, 1)
    h = V((0, -.002, z0 + .048))
    g.cyl(h - V((0, 0, .022)), h, .0085, .0085, plet, 7).ball(h, (.0205, .0195, .0225), plet, 2)
    for sg in (-1, 1):
        g.ball(h + V((sg * .0078, -.0180, .003)), (.0030, .0020, .0038), OKO_C, 1)
    g.ball(h + V((0, -.0205, -.003)), (.0036, .0046, .0036), plet, 1)
    if vousy:
        g.ball(h + V((0, -.0085, -.0125)), (.0175, .0135, .0130), vousy, 1)
    if vlasy:
        g.ball(h + V((0, .0040, .0065)), (.0218, .0205, .0195), vlasy, 1)
    if pokryv:
        pokryv(g, h + V((0, 0, .017)))
    if drzi:
        drzi(g, V((0, -.034, z0 + .014)))
    vloz(cil, g, X)
    return cil


def _kor(g, c):
    rot(g, [(.0200, -.004), (.0225, .010)], [ZLAT], 10, tuple(c))
    for i in range(5):
        a = 2 * math.pi * i / 5
        g.cyl(c + V((.0212 * math.cos(a), .0212 * math.sin(a), .006)), c + V((.0245 * math.cos(a), .0245 * math.sin(a), .024)), .0055, .0008, ZLAT, 4)


def _kral_fig(g):
    g.cyl((0, 0, -.012), (0, 0, 0), .040, .036, ZLAT, 14)
    panacek(g, telo=CERV, plast=CERV, vousy=HERM, vlasy=HERM, pokryv=_kor, drzi=lambda g, c: g.box(tuple(c), (.018, .016, .014), ZLAT))
    rot(g, [(.026, .070), (.031, .078), (.026, .086), (.018, .084)], [HERM] * 3, 12)
    g.box((0, -.0265, .030), (.010, .006, .058), HERM, rx=-13)


FIG_K = dilek("R_fig_kral", _kral_fig, .0018)

# ============================================================================ papíry: dlouhá účtenka, závěrečný součet, los
PAPM = [obr_uv(f"w2_{n}", f"{TEX}/{n}.png", .8, .16, 0) for n in ("ucet", "celkem", "los")]


class Papir:
    """Dlouhý papírový pás vedený libovolnou dráhou (list po listu podle délky oblouku)."""
    def __init__(self, jm, m, delka, n=90):
        self.n, self.delka = n, delka
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (2 * n + 2), [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
        self.me.materials.append(m)
        self.o = novy(bpy.data.objects.new(jm, self.me))
        sc.collection.objects.link(self.o)
        self.uv = self.me.uv_layers.new(name="UV")
        self.ix = np.array([l.vertex_index for l in self.me.loops])

    def set(self, body, sirka, odvinuto, bok=None):
        """body = dráha středu od začátku papíru, odvinuto = kolik metrů je venku, bok = směr šířky (jinak vodorovně kolmo k dráze). Vrací konec a jeho směr."""
        P_ = np.asarray(body, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
        s = np.linspace(0, min(odvinuto, d[-1]), self.n + 1)
        C = np.stack([np.interp(s, d, P_[:, i]) for i in range(3)], 1)
        T_ = np.gradient(C, axis=0)
        B_ = np.cross(T_, (0, 0, 1.)) if bok is None else np.tile(np.asarray(bok, float), (self.n + 1, 1))
        B_ /= np.maximum(np.linalg.norm(B_, axis=1, keepdims=True), 1e-9)
        X = np.stack([C - B_ * sirka / 2, C + B_ * sirka / 2], 1)
        self.me.vertices.foreach_set("co", X.ravel())
        v = 1 - s / self.delka
        uv = np.stack([np.tile([0., 1.], self.n + 1), np.repeat(v, 2)], 1)
        self.uv.data.foreach_set("uv", uv[self.ix].ravel())
        self.me.update()
        return V(C[-1]), V(T_[-1])


UCET = Papir("R_ucet", PAPM[0], 3.84)
ROLKA = novy(obrys(Obj("R_rolka").cyl((-.121, 0, 0), (.121, 0, 0), .045, .045, mat("w2_papir", "#FBF6E8", .8, em=.10), 16).cyl((-.1225, 0, 0), (.1225, 0, 0), .014, .014, DRE2, 10).done(), .003))


def list_(jm, m, w_, h_):
    """Tuhý list papíru: líc k −Y, střed v počátku."""
    me = bpy.data.meshes.new(jm)
    me.from_pydata([(-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = novy(bpy.data.objects.new(jm, me))
    sc.collection.objects.link(o)
    set_uv(o, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return o


CELKEM, LOS = list_("R_celkem", PAPM[1], .46, .647), list_("R_los", PAPM[2], .30, .164)
BANK = Listky("R_bankovky", 110, ("#8FD0A4", "#9CC7EC", "#F3C27C", "#C9A5E2", "#F29C9C"), .52, .10)

# ============================================================================ mince, kapří šupina, peněženka s křídly
MINC = mat("w2_mince", "#FFC739", .22, metal=.55)
bsdf(MINC).inputs["Emission Color"].default_value, bsdf(MINC).inputs["Emission Strength"].default_value = srgb("#C27A10"), .35


class Mince:
    """N zlatých koleček; každé má střed, osu otáčení a úhel."""
    def __init__(self, jm, n, seg=10):
        a = np.arange(seg) * 2 * np.pi / seg
        k_ = np.stack([np.cos(a), np.sin(a)], 1)
        self.v = np.concatenate([np.c_[k_, np.full(seg, -.13)], np.c_[k_, np.full(seg, .13)]])
        f = [list(range(seg))[::-1], list(range(seg, 2 * seg))] + [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)]
        self.n, self.me = n, bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (n * 2 * seg), [], [[i + b * 2 * seg for i in q] for b in range(n) for q in f])
        self.me.materials.append(MINC)
        self.o = novy(bpy.data.objects.new(jm, self.me))
        sc.collection.objects.link(self.o)

    def set(self, P_, r_, uhel, natoc):
        """P_ středy, r_ poloměry, uhel = náklon (0 = leží naplocho), natoc = kam se kloní."""
        m = len(P_)
        cu, su, cn, sn = np.cos(uhel), np.sin(uhel), np.cos(natoc), np.sin(natoc)
        o_ = np.zeros(m)
        R = np.stack([np.stack([cn, -sn * cu, sn * su], 1), np.stack([sn, cn * cu, -cn * su], 1), np.stack([o_, su, cu], 1)], 1)
        X = np.full((self.n, len(self.v), 3), (0., 0., -50.))
        X[:m] = np.asarray(P_)[:, None] + np.einsum("nij,kj->nki", R, self.v) * np.asarray(r_)[:, None, None]
        self.me.vertices.foreach_set("co", X.ravel())
        self.me.update()


MINCE = Mince("R_mince", 150)


def _supina(g):
    """Kapří šupina: vějíř s letokruhy, zlatý okraj, kořen dole."""
    s1, s2, s3 = mat("w2_sup", "#D7E6EA", .12, metal=.45), mat("w2_sup2", "#7FA9BA", .15, metal=.45), mat("w2_sup3", "#F2B84B", .16, metal=.5)
    n = 16
    B = V((0, -.046))
    obv = [V((.060 * math.sin(a), .010 + .054 * math.cos(a))) for a in np.radians(np.linspace(-126, 126, n))] + [V((.020, -.052)), V((0, -.046)), V((-.020, -.052))]
    R_ = [1., .84, .66, .50, .33, .16]
    P_ = lambda i, f: (*(B + (obv[i % len(obv)] - B) * f), .013 * (1 - f * f))
    for j, (a, b) in enumerate(zip(R_, R_[1:])):
        for i in range(len(obv)):
            g.poly([P_(i, a), P_(i, b), P_(i + 1, b), P_(i + 1, a)], (s3, s1, s2, s1, s2)[j])
    for i in range(len(obv)):
        g.poly([P_(i, R_[-1]), (*B, .013), P_(i + 1, R_[-1])], s1)
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0003)


SUPINA = dilek("R_supina", _supina, .0014)
bsdf(bpy.data.materials["w2_sup"]).inputs["Emission Color"].default_value, bsdf(bpy.data.materials["w2_sup"]).inputs["Emission Strength"].default_value = srgb("#BFE6F2"), .25
KUZE, KUZE2 = povrch(mat("w2_kuze", "#7A4526", .55), 30, barva=.12, relief=.2), mat("w2_kuze_tm", "#4F2A15", .55)


def _penezenka(g):
    g.box((0, 0, .052), (.150, .034, .104), KUZE).box((0, -.0185, .066), (.154, .004, .074), KUZE2).box((0, -.022, .046), (.030, .006, .024), ZLAT)
    for i, c in enumerate(("#8FD0A4", "#9CC7EC", "#F3C27C")):  # bankovky vykukují
        g.box((-.016 + .016 * i, -.004 + .008 * i, .110), (.108, .003, .050 - .008 * i), mat(f"r_bankovky{i}", c), ry=-6 + 6 * i)
    for sg in (-1, 1):                                         # drzé oči
        g.ball((sg * .030, -.026, .078), (.0175, .009, .0200), OKO_B, 2).ball((sg * .030 - .003, -.0345, .077), (.0085, .004, .0110), OKO_C, 1).ball((sg * .030 - .006, -.0380, .0825), (.0028,) * 3, OKO_L, 1)


PENEZ = dilek("R_penezenka", _penezenka, .0028, .005)
PERI = [mat("w2_peri", "#FFFFFF", .8, em=.18), mat("w2_peri2", "#DCE6F7", .8, em=.12)]


def _kridlo2(sg):
    def stav(g):
        for v, (dl, od, m) in enumerate(((.225, .0, PERI[0]), (.170, -.004, PERI[1]), (.115, -.008, PERI[0]))):
            for i in range(6):
                a = rad(62 - 21 * i)
                b = V((sg * .012 * i, od, .008 * (5 - i)))
                d, n_ = V((sg * math.cos(a), 0, math.sin(a))), V((-sg * math.sin(a), 0, math.cos(a)))
                L_ = dl * (1 - .05 * i)
                g.poly([b - n_ * .014, b + d * L_ * .55 - n_ * .021, b + d * L_, b + d * L_ * .60 + n_ * .021, b + n_ * .014][::sg], m)
    return stav


KRIDLA = [dilek(f"R_pen_kridlo{sg}", _kridlo2(sg), .0) for sg in (-1, 1)]


def penezenka(X, mach):
    """Peněženka v matici X; mach = úhel vzepětí křídel (0 = složená za zády, 60 = nahoře, −40 = dole)."""
    PENEZ.matrix_world = X
    for sg, o in zip((-1, 1), KRIDLA):
        o.matrix_world = X @ T(sg * .070, .006, .070) @ R4(0, 0, -sg * mach) @ Rz(sg * 14).to_4x4()
    return [PENEZ, *KRIDLA]


# ============================================================================ loterie: zlatý buben s koulemi, výherní koule, neonová částka
XB, YB, ZB, RB = .98, .18, 1.18, .40                           # střed bubnu


ZLATO = mat("w2_zlato", "#FFC63A", .3, metal=.35)
bsdf(ZLATO).inputs["Emission Color"].default_value, bsdf(ZLATO).inputs["Emission Strength"].default_value = srgb("#D98A12"), .30


def _buben(g):
    for i in range(12):
        a = math.pi * 2 * i / 12
        P_ = [V((RB * math.cos(b), RB * math.sin(b) * math.cos(a), RB * math.sin(b) * math.sin(a))) for b in np.linspace(.16, math.pi - .16, 11)]
        for p, q in zip(P_, P_[1:]):
            g.cyl(p, q, .0060, .0060, ZLATO, 5)
    for b in (.16, .62, 1.10, math.pi / 2, 2.04, 2.52, math.pi - .16):
        P_ = [V((RB * math.cos(b), RB * math.sin(b) * math.cos(a), RB * math.sin(b) * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)]
        for p, q in zip(P_, P_[1:]):
            g.cyl(p, q, .0075 if abs(b - math.pi / 2) > .01 else .013, .0075 if abs(b - math.pi / 2) > .01 else .013, ZLATO, 5)
    for sg in (-1, 1):
        g.cyl((sg * (RB - .03), 0, 0), (sg * (RB + .09), 0, 0), .040, .030, ZLATO, 10)
    g.cyl((-RB - .09, 0, 0), (-RB - .16, 0, 0), .016, .016, ZLATO, 7).cyl((-RB - .15, 0, 0), (-RB - .15, 0, -.15), .013, .013, ZLATO, 7).cyl((-RB - .15, 0, -.15), (-RB - .27, 0, -.15), .020, .022, CERV, 9)      # klika


BUBEN = dilek("R_buben", _buben, 0)
STOJ_B = dilek("R_buben_stojan", lambda g: [(g.cyl((sg * (RB + .055), 0, 0), (sg * (RB + .055), 0, ZB - .02), .032, .022, ZLATO, 9), g.ball((sg * (RB + .055), 0, ZB), (.040,) * 3, ZLATO, 1), g.box((sg * (RB + .055), 0, .02), (.16, .40, .04), CERV)) for sg in (-1, 1)] + [g.box((0, 0, .02), (2 * RB + .1, .10, .036), CERV), g.cyl((0, -.10, ZB - RB - .03), (0, -.40, ZB - RB - .22), .050, .075, ZLATO, 9), g.cyl((0, -.42, ZB - RB - .34), (0, -.42, ZB - RB - .24), .11, .155, ZLATO, 14), g.cyl((0, -.42, .04), (0, -.42, ZB - RB - .34), .018, .018, ZLATO, 7), g.box((0, -.2, .02), (.10, .50, .034), CERV)], .004)
KOUL = mat("w2_koule", "#F0D9A8", .45)
KOULE_S = Roj("R_koule_s", 60, mat("w2_koule_s", "#FFF3D6", .5, em=.22), hruby=False)
novy(KOULE_S.o)
KOULE = dilek("R_koule", lambda g: g.ball((0, 0, 0), (.078,) * 3, KOUL, 3), .003)
KOUL_T = [napis("R_koule_t1", "400", .058, (0, -.081, .014), mat("w2_cislo", "#B3121F", .6), parent=KOULE), napis("R_koule_t2", "TISÍC €", .025, (0, -.078, -.030), mat("w2_cislo", "#B3121F", .6), parent=KOULE)]
novy(*KOUL_T)
PISM["€"] = (.62, [_arc(.38, .5, .30, .5, 46, 314, 16), [(-.02, .60), (.44, .60)], [(-.02, .42), (.40, .42)]])
N_VYH, S_VYH = neon("R_vyhra", tahy("400 000 €"), .27, "#FFB92E", .0165, 2.2)
novy(N_VYH)
Z_VYH = zare("R_vyhra_zar", "#FFB92E", .0, .6)
novy(Z_VYH[0])


def buben(t, ot, x=XB, y=YB):
    """Buben se točí (ot = úhel ve stupních) a koule se v něm přesypávají."""
    BUBEN.matrix_world, STOJ_B.matrix_world = T(x, y, ZB) @ R4(0, ot), T(x, y, 0)
    q = j0[100:160]
    f = q[:, 0] * 6.283 + np.radians(ot) * (.8 + .4 * q[:, 1])
    a = -np.pi / 2 + .75 * np.sin(f) + .35                     # koule vyjede po stěně a sesype se zpátky
    hop = .16 * q[:, 2] * np.maximum(0, np.sin(f * 1.7 + 9 * q[:, 3])) ** 2
    rr = (RB - .055) * (.60 + .40 * q[:, 4] ** .5) - hop
    xx = (q[:, 5] - .5) * 1.15 * np.sqrt(np.maximum(0, (RB - .05) ** 2 - rr ** 2) + .02)
    KOULE_S.set(np.stack([x + xx, y + rr * np.cos(a), ZB + rr * np.sin(a)], 1), np.full(60, .040))
    return [BUBEN, STOJ_B, KOULE_S.o]


# ============================================================================ pláž: gril, kleště, lehátka, slunečník, písečný sněhulák
UHEL, ZHAV = mat("w2_uhel", "#241C1C", .9), mat("w2_zhav", "#FF6A1E", em=3.2)
PARE = povrch(mat("w2_parek", "#A8432A", .4), 30, barva=.2, relief=.3)


def _gril(g):
    rot(g, [(0, .50), (.16, .51), (.28, .60), (.32, .74), (.335, .74), (.335, .76), (.31, .76), (.27, .66), (0, .64)], [CERV, CERV, CERV, OCEL2, OCEL2, OCEL2, UHEL, UHEL], 18)
    for i in range(3):
        a = rad(90 + 120 * i)
        g.cyl((.16 * math.cos(a), .16 * math.sin(a), .56), (.30 * math.cos(a), .30 * math.sin(a), 0), .014, .012, OCEL2, 7)
    for i in range(26):
        rr = random.Random(i)
        a, q = rr.uniform(0, 6.28), .25 * rr.random() ** .5
        lump(g, (q * math.cos(a), q * math.sin(a), .672 + .012 * rr.random()), (.040, .034, .024), ZHAV if i % 5 < 3 else UHEL, i, 1, .2)
    for i in range(-6, 7):
        d = math.sqrt(max(0, .325 ** 2 - (i * .048) ** 2))
        g.cyl((i * .048, -d, .772), (i * .048, d, .772), .0045, .0045, OCEL, 5)
    g.cyl((-.325, 0, .770), (.325, 0, .770), .006, .006, OCEL, 5)
    for i, (x, y, a) in enumerate(((-.14, -.10, 80), (-.05, -.02, 86), (.05, -.10, 95), (.14, .03, 100))):      # klobásy
        d = V((math.cos(rad(a)), math.sin(rad(a)), 0)) * .075
        c = V((x, y, .800))
        g.cyl(c - d, c + d, .021, .021, PARE, 8).ball(c - d, (.021,) * 3, PARE, 1).ball(c + d, (.021,) * 3, PARE, 1)


GRIL = dilek("R_gril", _gril, .004)
KLESTE = dilek("R_kleste", lambda g: [g.box((sg * .012, 0, .13), (.012, .006, .30), OCEL, ry=sg * 3) for sg in (-1, 1)] + [g.cyl((0, 0, -.02), (0, 0, .02), .012, .012, CERV, 8)], .003)
PRUH = [(CERV, HERM), (AZU, HERM)]


def _lehatko(m1, m2):
    def stav(g):
        S_ = [(-.62, .30), (-.20, .27), (.12, .30), (.42, .62), (.56, .84)]      # profil plátna (y, z): nohy k −Y, opěradlo k +Y
        for sg in (-1, 1):
            g.cyl((sg * .30, -.66, .31), (sg * .30, .34, .02), .018, .018, DRE, 6).cyl((sg * .33, -.50, .02), (sg * .33, .60, .88), .018, .018, DRE, 6).cyl((sg * .315, -.66, .33), (sg * .315, .16, .40), .015, .015, DRE, 6)
        g.cyl((-.32, -.65, .315), (.32, -.65, .315), .016, .016, DRE, 6).cyl((-.34, .585, .865), (.34, .585, .865), .016, .016, DRE, 6).cyl((-.33, .30, .03), (.33, .30, .03), .014, .014, DRE, 6)
        for (y0, z0), (y1, z1) in zip(S_, S_[1:]):
            for i in range(7):
                x0, x1 = -.275 + .0786 * i, -.275 + .0786 * (i + 1)
                g.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], m1 if i % 2 == 0 else m2)
    return stav


LEHA = [dilek(f"R_lehatko{i}", _lehatko(*PRUH[i]), .004) for i in (0, 1)]


def _slunecnik(g):
    g.cyl((0, 0, 0), (0, 0, 2.18), .020, .018, BIL, 8)
    for i in range(10):
        a, b = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        p = [(1.05 * math.cos(q), 1.05 * math.sin(q), 1.80) for q in (a, b)]
        c = [(.62 * math.cos(q), .62 * math.sin(q), 2.06) for q in (a, b)]
        m = CERV if i % 2 else ZLUT
        g.poly([p[0], p[1], c[1], c[0]], m).poly([c[0], c[1], (0, 0, 2.20)], m).poly([p[1], p[0], (p[0][0] * .985, p[0][1] * .985, 1.71), (p[1][0] * .985, p[1][1] * .985, 1.71)], m)


SLUNEC = dilek("R_slunecnik", _slunecnik, .005)
PISEKM = povrch(mat("w2_pisek", "#E9C07E", .95), 60, barva=.10, relief=.4)
SNEHAK = dilek("R_snehulak", lambda g: (lump(g, (0, 0, .20), (.30, .29, .24), PISEKM, 1, 3, .05), lump(g, (0, 0, .54), (.21, .20, .19), PISEKM, 2, 3, .05), lump(g, (0, 0, .82), (.155, .15, .15), PISEKM, 3, 3, .05),
                                          [g.ball((sg * .055, -.135, .86), (.017, .012, .019), OKO_C, 1) for sg in (-1, 1)], [g.ball((.075 * math.sin(rad(a)), -.138, .800 - .055 * math.cos(rad(a)) + .02), (.010, .008, .010), OKO_C, 1) for a in (-60, -30, 0, 30, 60)],
                                          g.cyl((0, -.14, .825), (0, -.27, .815), .020, .003, MRKE, 7), [g.ball((0, -.205 + .02 * i, .48 + .08 * i), (.018, .012, .018), (CERV, AZU)[i % 2], 1) for i in range(2)],
                                          [g.cyl((sg * .19, 0, .58), (sg * .44, -.06, .76), .012, .008, DRE2, 6) for sg in (-1, 1)]), .004)

# ============================================================================ televize s pohádkou, deka, miska cukroví
PAPM.append(obr_uv("w2_pohadka", f"{TEX}/pohadka.png", .4, 1.5, 0))
TELKA = dilek("R_telka", lambda g: g.box((0, .03, .40), (1.02, .05, .66), TMA).box((0, .03, .05), (.10, .06, .10), TMA).box((0, .03, .012), (.46, .24, .022), TMA), .005, .010)
TV_OBR = list_("R_tv_obraz", PAPM[3], .96, .60)
DEKM = [povrch(mat(f"w2_deka{i}", c, .95), 80, barva=.06, relief=.5) for i, c in enumerate(("#B3242E", "#F3E7D0", "#1F5B45"))]


def deka(jm, x0, x1, vyska, y0=-.62, y1=.30, nx=36, ny=26, kostka=3):
    """Deka přehozená přes sedící: výšku dává funkce vyska(x, y); vpředu padá k zemi. Kostkovaný vzor po ploškách."""
    P_, F_, Mi = [], [], []
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y1 + (y0 - y1) * min(1, v / .72)
            z_ = vyska(x, y)
            if v > .72:                                        # spadlá část
                q = (v - .72) / .28
                y, z_ = y0 - .05 * math.sin(math.pi * min(1, q * 1.2)) + .012 * math.sin(x * 23) * q, z_ - q * (z_ - .05)
            P_.append((x, y + .006 * math.sin(x * 31 + j), z_))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            F_.append((a, a + nx + 1, a + nx + 2, a + 1))
            u, v = (i // kostka) % 4, (j // kostka) % 4
            Mi.append(1 if u == 0 and v == 0 else (2 if u == 0 or v == 0 else 0))
    me = bpy.data.meshes.new(jm)
    me.from_pydata(P_, [], F_)
    for m in DEKM:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", Mi)
    o = novy(bpy.data.objects.new(jm, me))
    sc.collection.objects.link(o)
    return obrys(o, .006)


def hrby(L_, z0=.50):
    """Výškové pole: hladké kopečky nad koleny a těly; L_ = [(x, y, poloměr x, poloměr y, výška)]."""
    def f(x, y):
        z_ = z0
        for a, b, ra, rb, h in L_:
            z_ = max(z_, z0 + h * max(0, 1 - ((x - a) / ra) ** 2 - ((y - b) / rb) ** 2) ** .6)
        return z_
    return f


def _cukrovi(g):
    rot(g, [(0, .0), (.06, .0), (.13, .045), (.145, .075), (.135, .075), (.10, .040), (0, .03)], [CERV] * 3 + [BIL] * 3, 16)
    rr = random.Random(8)
    for i in range(17):
        a, q = i * 2.4, .095 * math.sqrt(i / 17)
        c = V((q * math.cos(a), q * math.sin(a), .072 + .035 * (1 - i / 17)))
        if i % 3 == 0:
            hvezda(g, .036, .018, .012, TESTO, T(*c) @ R4(rr.uniform(0, 90), 70, 0))
        elif i % 3 == 1:
            g.cyl(c, c + V((.004, 0, .016)), .026, .026, STRID, 10).cyl(c + V((.004, 0, .0165)), c + V((.0045, 0, .019)), .011, .011, CERV, 8)
        else:
            g.ball(c, (.022, .022, .020), KUZE2, 1)


CUKR = dilek("R_cukrovi", _cukrovi, .0025)

# ============================================================================ poleno Pan Kakánek (Tió de Nadal): čelo k −Y, délka .74, osa ve výšce .30
KURM = povrch(mat("t_kura", "#8A5A36", .9), 9, tah=(1, .25, 1), barva=.22, relief=.55)
KURM2, CELO, LET = mat("t_kura_tm", "#5C3A20", .9), povrch(mat("t_celo", "#E6BC83", .8), 20, barva=.06, relief=.1), mat("t_letokruh", "#C9965B", .8)
RP, ZP, LP = .175, .315, .74


def _poleno(g):
    n, vr = 14, random.Random(5)
    vl = [1 + vr.uniform(-.045, .045) for _ in range(n)]
    P_ = lambda i, y, r_=RP: V((r_ * vl[i % n] * math.sin(2 * math.pi * i / n), y, ZP + r_ * vl[i % n] * math.cos(2 * math.pi * i / n)))
    Y_ = [0, .02, .22, .46, .70, LP]
    R_ = [RP * .955, RP, RP * .97, RP * 1.02, RP, RP * .95]
    for (y0, r0), (y1, r1) in zip(zip(Y_, R_), zip(Y_[1:], R_[1:])):
        for i in range(n):
            g.poly([P_(i, y0, r0), P_(i, y1, r1), P_(i + 1, y1, r1), P_(i + 1, y0, r0)], KURM2 if (i * 7 + round(y0 * 50)) % 11 == 0 else KURM)
    g.poly([P_(i, 0, R_[0]) for i in range(n)], CELO), g.poly([P_(i, LP, R_[-1]) for i in range(n)][::-1], CELO)
    for r_ in (.155, .118):                                    # letokruhy
        q = [P_(i, -.0012, r_) for i in range(n)] + [P_(i, -.0012, r_ - .007) for i in range(n)]
        for i in range(n):
            g.poly([q[i], q[(i + 1) % n], q[n + (i + 1) % n], q[n + i]], LET)
    for sg in (-1, 1):                                         # přední nohy ze dvou klacků, vzadu leží
        g.cyl((sg * .085, .10, ZP - .12), (sg * .135, .02, .0), .024, .020, KURM2, 7)
    g.cyl((.10, .40, ZP + .13), (.19, .36, ZP + .24), .026, .016, KURM2, 7).cyl((.17, .37, ZP + .215), (.215, .40, ZP + .275), .010, .004, LIST[1], 5)      # pahýl
    g.ball((0, -.045, ZP - .010), (.034, .042, .034), CERV, 2)      # nos
    for sg in (-1, 1):
        g.ball((sg * .098, -.004, ZP - .045), (.027, .008, .020), mat("t_lice", "#F0876A", .8), 1)


POLENO = dilek("R_poleno", _poleno, .0055)
P_OCI = [dilek(f"R_pol_oko{sg}", lambda g: g.ball((0, 0, 0), (.036, .016, .043), OKO_B, 2), .003) for sg in (-1, 1)]
P_ZOR = [dilek(f"R_pol_zor{sg}", lambda g: g.ball((0, 0, 0), (.0195, .008, .0235), OKO_C, 2).ball((-.006, -.0075, .009), (.0060, .003, .0060), OKO_L, 1), 0) for sg in (-1, 1)]
P_VIC = [dilek(f"R_pol_vic{sg}", lambda g: g.box((0, 0, 0), (.092, .034, .058), CELO).box((0, -.004, -.029), (.094, .034, .007), KURM2), 0, .006) for sg in (-1, 1)]


def _pusa(k_):
    """Pusa polena: 0 úsměv, 1 otevřená, 2 zatnuté zuby."""
    def stav(g):
        P_ = [V((x, -.004, ZP - .062 - .040 * (1 - (x / .078) ** 2))) for x in np.linspace(-.078, .078, 11)]
        if k_ == 0:
            for p, q in zip(P_, P_[1:]):
                g.cyl(p, q, .0062, .0062, OKO_C, 6)
        else:
            top = [V((x, -.005, ZP - .060)) for x in np.linspace(.070, -.070, 6)]
            g.poly([p + V((0, -.002, -.012 if k_ == 1 else .004)) for p in P_] + top, mat("t_pusa", "#4A1512", .7) if k_ == 1 else OKO_B)
            if k_ == 1:
                g.poly([V((x, -.0085, ZP - .108 + .016 * (1 - (x / .036) ** 2) - .003)) for x in np.linspace(-.036, .036, 7)], KH["jazyk"])
            else:
                for x in (-.036, -.012, .012, .036):
                    g.box((x, -.0085, ZP - .078), (.0035, .003, .036), OKO_C)
                g.box((0, -.0085, ZP - .080), (.13, .003, .0035), OKO_C)
    return stav


P_PUS = [dilek(f"R_pol_pusa{k_}", _pusa(k_), 0) for k_ in range(3)]
BARR = dilek("R_barretina", lambda g: (rot(g, [(.120, -.030), (.132, .0), (.124, .034)], [TMA, TMA], 14), rot(g, [(.124, .030), (.120, .10), (.098, .165), (.0, .19)], [CERV] * 3, 14), g.cyl((.02, 0, .165), (.150, -.02, .150), .085, .052, CERV, 9), g.ball((.150, -.02, .145), (.054, .052, .050), CERV, 1)), .004)
DEK_P = [mat("t_deka1", "#C8232C", .95), mat("t_deka2", "#F2E6CF", .95), mat("t_deka3", "#23405F", .95)]


def _deka_pol(g):
    n, m_ = 16, 9                                              # přehoz přes zadek polena, kostkovaný
    for i in range(n):
        for j in range(m_):
            a0, a1 = rad(-128 + 256 * i / n), rad(-128 + 256 * (i + 1) / n)
            y0, y1 = .20 + .60 * j / m_, .20 + .60 * (j + 1) / m_
            R_ = lambda a, y: RP + .020 + .012 * math.sin(a * 5 + y * 9) + .05 * max(0, abs(a) - 1.5)
            q = [(R_(a, y) * math.sin(a), y, max(.012, ZP + R_(a, y) * math.cos(a) - .13 * max(0, abs(a) - 1.4))) for a, y in ((a0, y0), (a0, y1), (a1, y1), (a1, y0))]
            g.poly(q, DEK_P[1 if i % 4 == 0 and j % 3 == 0 else 2 if i % 4 == 0 or j % 3 == 0 else 0])
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0005)


DEKA_P = dilek("R_pol_deka", _deka_pol, .005)


def poleno(X, vicko=(.12, .12), oci=(0, 0), pusa=0, deka_=1., tlak=0., cepice=0.):
    """Pan Kakánek v matici X. vicko = zavření obou očí 0–1, oci = pohled ve stupních, pusa 0/1/2, deka_ = nadzvednutí přehozu (1 = leží), tlak = nafouknutí 0–1."""
    B = X @ T(0, .35, ZP) @ zv(1 + .07 * tlak, 1 - .05 * tlak, 1 + .06 * tlak) @ T(0, -.35, -ZP)
    POLENO.matrix_world = B
    out = [POLENO]
    for sg, o, z_, v, vk in zip((-1, 1), P_OCI, P_ZOR, P_VIC, vicko):
        E = B @ T(sg * .060, -.006, ZP + .058)
        o.matrix_world = E
        z_.matrix_world = E @ T(.014 * math.sin(rad(oci[0])) * 1.2, -.0125, .016 * math.sin(rad(oci[1])) * 1.2)
        v.matrix_world = E @ T(0, -.002, .078 - .062 * vk) @ zv(1, 1, 1)
        out += [o, z_] if vk < .97 else []
        out.append(v)
    P_PUS[pusa].matrix_world = B
    BARR.matrix_world = B @ T(0, .13, ZP + RP * .93) @ R4(8, -12 + 6 * cepice, 5 * cepice) @ zv(1.02)
    out += [P_PUS[pusa], BARR]
    if deka_ > .01:
        DEKA_P.matrix_world = B if deka_ >= .99 else B @ T(0, .80, .02) @ R4(0, -62 * (1 - deka_)) @ T(0, -.80, 0)
        out.append(DEKA_P)
    return out


# ============================================================================ další herci: sbor kluků, čepice pro španělskou rodinu, Jar rozpůlený čárou
def dvojnik(q, jm, kopie, barvy=None, navic=()):
    """Samostatně pózovaná kopie postavy i s doplňky přivázanými ke kostře."""
    n = Muz(jm, kopie)
    veci = []
    for o in navic:
        d = o.copy()
        d.name = f"{o.name}_{kopie}"
        d.parent = n.arm
        d.modifiers["Armature"].object = n.arm
        sc.collection.objects.link(d)
        veci.append(d)
    if barvy:
        vlastni(n, barvy)
    LIDE[n], MIRY[n] = [n.body, n.face, *veci], MIRY[q]
    novy(*LIDE[n])
    return n


K2 = dvojnik(K, "Kubmod", "hnedy", {"kubmod_vlasy": "#4A2A17", "kubmod_vlasy_sv": "#6B4023", "kubmod_oboci": "#3A2012", "svetr_kubmod": "#2C7D55", "lem_kubmod": "#F0C24B", "kubmod_kalhoty": "#7A3040"}, (O["Kubmod_licka"],))
K3 = dvojnik(K, "Kubmod", "cerny", {"kubmod_vlasy": "#1D1613", "kubmod_vlasy_sv": "#33261F", "kubmod_oboci": "#17110E", "svetr_kubmod": "#C93A3A", "lem_kubmod": "#F6EFDF", "kubmod_kalhoty": "#31506E"}, (O["Kubmod_licka"],))
CEP_S = CEP_J.copy()                                           # červená čepice pro Jara na pláži
CEP_S.parent, CEP_S.name = JS.arm, "R_cepice_es"
CEP_S.modifiers["Armature"].object = JS.arm
sc.collection.objects.link(CEP_S)
CEP_SN = CEP_M.copy()                                          # a volná pro písečného sněhuláka
CEP_SN.parent, CEP_SN.name = None, "R_cepice_snehulak"
CEP_SN.modifiers.remove(CEP_SN.modifiers["Armature"])
sc.collection.objects.link(CEP_SN)
novy(CEP_S, CEP_SN)


def pulka(o, sg, neon_=True):
    """Materiály objektu se uříznou rovinou x = 0 (sg = −1 zůstane levá půlka); v řezu svítí tenká neonová linka."""
    o.data = o.data.copy()
    hot = {}
    for i, m in enumerate(o.data.materials):
        if not m:
            continue
        if m.name not in hot:
            hot[m.name] = m2 = m.copy()
            nt = m2.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = out.inputs[0].links[0].from_socket
            ge, sx_, po, li, m1, m3, tr, em = (nt.nodes.new("ShaderNode" + x) for x in ("NewGeometry", "SeparateXYZ", "Math", "Math", "MixShader", "MixShader", "BsdfTransparent", "Emission"))
            po.operation, po.inputs[1].default_value = ("GREATER_THAN", 0.) if sg < 0 else ("LESS_THAN", 0.)
            li.operation, li.inputs[1].default_value = ("GREATER_THAN", -.0045) if sg < 0 else ("LESS_THAN", .0045)
            em.inputs[0].default_value, em.inputs[1].default_value = srgb(RUZ), 2.6
            nt.links.new(ge.outputs["Position"], sx_.inputs[0]), nt.links.new(sx_.outputs[0], po.inputs[0]), nt.links.new(sx_.outputs[0], li.inputs[0])
            nt.links.new(li.outputs[0], m1.inputs[0]), nt.links.new(src, m1.inputs[1]), nt.links.new(em.outputs[0] if neon_ else src, m1.inputs[2])
            nt.links.new(po.outputs[0], m3.inputs[0]), nt.links.new(m1.outputs[0], m3.inputs[1]), nt.links.new(tr.outputs[0], m3.inputs[2]), nt.links.new(m3.outputs[0], out.inputs[0])
        o.data.materials[i] = hot[m.name]


PJ, PS = dvojnik(J, "Jarpos_vanoce", "pul", navic=(CEP_J,)), dvojnik(JS, "Jarpos", "pul")
for q_, sg_ in ((PJ, -1), (PS, 1)):
    for o_ in LIDE[q_]:
        pulka(o_, sg_)
    q_.keys = q_.face.data.shape_keys.key_blocks                # pulka() dala obličeji nová data, mimika musí na ně
sund_bryle(PS, ((0, -.040, -.146), 2))                         # brýle z vlasů na nos
PS.arm.location.y = .002                                       # shodné plochy obou půlek by se navzájem schovaly


if __name__ == "__main__":                                     # list věcí
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0"]
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 1080, 1080, 60, 2
    svetla(KLIC=170, KLIC2=170, VYPLN=60)
    x0 = argv[0]
    if x0 == "0":                                              # drobnosti na stole
        FIG_K.matrix_world = T(-.36, SY_, SZ_ + .02) @ zv(2.4)
        SUPINA.matrix_world = T(-.12, SY_ - .1, SZ_ + .12) @ R4(0, 62) @ zv(1.6)
        rek = penezenka(T(.20, SY_, SZ_ + .18) @ R4(8), 30)
        LOS.matrix_world, CELKEM.matrix_world = T(.55, SY_ - .05, SZ_ + .22) @ R4(-6), T(.82, SY_ + .25, SZ_ + .40) @ R4(-10)
        q = j0[:40]
        MINCE.set(np.stack([-.35 + .5 * q[:, 0], SY_ - .28 + .16 * q[:, 1], SZ_ + .02 + .10 * q[:, 2]], 1), np.full(40, .026), 1.6 * q[:, 3], 6.28 * q[:, 4])
        KOULE.matrix_world = T(.46, SY_ - .22, SZ_ + .09)
        CUKR.matrix_world = T(.72, SY_ - .2, SZ_ + .003)
        scena((), [STUL, FIG_K, SUPINA, *rek, LOS, CELKEM, MINCE.o, KOULE, *KOUL_T, CUKR])
        kamera((.15, -2.45, 1.25), (.18, SY_, .93), 36)
    elif x0 == "1":                                            # buben a sbor
        scena((K, K2, K3), buben(1.3, 200) + [N_VYH], bez=("gauc", "O_palma", "O_kvetinac"))
        N_VYH.matrix_world = T(.3, .2, 2.1)
        for q_, x_ in ((K, .05), (K2, -.45), (K3, -.9)):
            hraj(q_, lambda t: kluk(x_, -.4, 8, KOB, Usmev=.6, Udiv=.4), 1.)
        kamera((.2, -4.2, 1.35), (.25, 0, 1.15), 50)
    elif x0 == "2":                                            # pláž
        zz = pz(6.2)
        GRIL.matrix_world, LEHA[0].matrix_world, LEHA[1].matrix_world = T(1.55, 5.6, pz(5.6)), T(2.35, 6.0, zz) @ R4(20), T(3.3, 6.5, pz(6.5)) @ R4(-12)
        SLUNEC.matrix_world, SNEHAK.matrix_world = T(2.95, 6.9, pz(6.9)), T(.85, 6.3, pz(6.3)) @ R4(10)
        CEP_SN.matrix_world = SNEHAK.matrix_world @ T(0, 0, .86) @ zv(1.25) @ T(0, -.012, -1.695)
        scena((JS,), [GRIL, *LEHA, SLUNEC, SNEHAK, CEP_SN, CEP_S], bez=("gauc", "E_palma0", "E_palma1", "O_palma", "O_kvetinac", "B_sunky"))
        hraj(JS, lambda t: stuj(JS, 1.6, 6.4, 6, pz(6.4), Usmev=.8), 1.)
        svetla(SLUN=0, KLIC=0, KLIC2=0, STROP=0, CARA=0)
        na_tvar((1.6, 3.2, 2.4), (2.1, 6., .8), 420)
        kamera((2.0, 2.4, 1.35), (2.05, 6.3, .70), 52)
    elif x0 == "3":                                            # poleno ve třech náladách
        L_ = poleno(T(-.55, -1.9, 0) @ R4(24), (.1, .1), (10, 5), int(argv[1]) if len(argv) > 1 else 0, 1.)
        scena((), L_, bez=("gauc",))
        kamera((-.45, -3.9, .85), (-.45, -1.6, .34), 34)
    elif x0 == "4":                                            # televize, deka a Jar napůl
        D_ = deka("R_deka_zk", -1.15, -.04, hrby([(-.85, -.2, .30, .5, .16), (-.32, -.2, .26, .5, .14)]))
        TELKA.matrix_world, TV_OBR.matrix_world = T(-1.45, -2.3, .02) @ R4(130) @ zv(.8), T(-1.45, -2.3, .02) @ R4(130) @ zv(.8) @ T(0, .003, .40)
        scena((PJ, PS), [D_, TELKA, TV_OBR])
        for q_ in (PJ, PS):
            hraj(q_, lambda t: sedi(q_, 0, t, Usmev=.6), 1.)
        kamera((0, -3.3, 1.3), (0, 0, .95), 46)
    r.filepath = f"{os.environ['POSTEL_OUT']}/veci{x0}{argv[1] if len(argv) > 1 else ''}.png"
    bpy.ops.render.render(write_still=True)
