"""
Rekvizity pro „Silvestr po celém světě“: párty čepičky, sekt, holub, věnce, palmové sukně, disko drobnosti, konfetové dělo, postel s peřinou, budík, sombrero a neonové ikonky.
Tvary a poměry podle prohlížených 3D předloh, vše je vymodelované znovu.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from silvestr_jidlo import *          # noqa: E402,F403
from silvestr_jidlo import jm, rj          # noqa: E402
from gulas_svet import _arc          # noqa: E402

pv = lambda n, c, r_=.55, e=.09, metal=0: mat("v_" + n, c, r_, em=e, metal=metal)
V_RUZ, V_MOD, V_ZLU, V_TYR, V_ORA, V_FIA, V_BIL, V_CER = (pv(n, c) for n, c in (("ruz", "#F0357F"), ("mod", "#2E7BE8"), ("zlu", "#FFC02E"), ("tyr", "#1FC7A8"), ("ora", "#FF7A2A"), ("fia", "#8A55E8"), ("bil", "#FBF6EA"), ("cer", "#E02B35")))
V_NAV, V_ZLA, V_DRE, V_DRE2, V_TMA, V_KOR = pv("nav", "#22307F", .7), pv("zla", "#F2B63C", .28, .16, .7), pv("dre", "#B77A44", .6, .05), pv("dre2", "#7E4E2A", .6, .04), pv("tma", "#151830", .5, .02), pv("kor", "#D9A66C", .85)
BARVY = (V_RUZ, V_MOD, V_ZLU, V_TYR, V_ORA, V_FIA)


def kus(o, i, _K={}):
    """Další kus téže rekvizity (vytvoří se jednou, dál se jen umisťuje)."""
    if (o.name, i) not in _K:
        d = o.copy()
        sc.collection.objects.link(d)
        _K[o.name, i] = novy(d)
    return _K[o.name, i]


def dej(o, *X):
    """Umístí věc součinem matic a vrátí ji."""
    M_ = Matrix.Identity(4)
    for x in X:
        M_ = M_ @ x
    o.matrix_world = M_
    return o


def drz(o, q, s, smer, otoc=0, posun=(0, 0, 0), mer=1.):
    """Věc v ruce: počátek v dlani, její osa Z míří ve světě podle smer."""
    return dej(o, T(*(q.dlan("." + s) + V(posun))), V(smer).to_track_quat("Z", "Y").to_matrix().to_4x4(), Rz(otoc).to_4x4(), zv(mer))


# ============================================================================ párty čepičky
def _cepicka(c1, c2, c3):
    def st(g, R=.088, H=.235, n=14, m=5):
        p = lambda a, u: (R * (1 - u) * math.cos(a), R * (1 - u) * math.sin(a), H * u)
        for j in range(m):
            for i in range(n):
                a, b, u, v = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, j / m, (j + 1) / m
                g.poly([p(a, u), p(b, u), p(b, v), p(a, v)] if j < m - 1 else [p(a, u), p(b, u), (0, 0, H)], c2 if (i + 2 * j) % 7 < 2 else c1)
        rot(g, [(R * 1.05, -.008), (R * 1.09, .008), (R * .93, .022)], [c3, c3], n)
        for i in range(16):
            a, e = i * 2.4, -.5 + 2 * (i / 16)
            g.cyl((0, 0, H), (.050 * math.cos(a) * math.cos(e), .050 * math.sin(a) * math.cos(e), H + .012 + .046 * math.sin(e)), .006, .002, (c3, V_BIL)[i % 3 == 0], 4)
        g.ball((0, 0, H), (.018,) * 3, c3, 1)
    return st


CEPY = {n: dilek(f"S_cep_{n}", _cepicka(*b), .003) for n, b in (("J", (V_MOD, V_ZLU, V_RUZ)), ("M", (V_RUZ, V_BIL, V_ZLA)), ("K", (V_TYR, V_ORA, V_ZLU)), ("A", (V_FIA, V_ZLU, V_TYR)), ("H", (V_ORA, V_BIL, V_MOD)))}
POL_CEP = {"J": ((.018, .012, 1.905, -7, 7), (.080, -.035, 1.845, 14, 42), (0, -.150, 1.655, 90, 0)), "M": ((-.020, .012, 1.765, -7, -8), (-.075, -.030, 1.700, 14, -42), (0, -.128, 1.535, 90, 0)), "K": ((.012, .010, 1.178, -7, 7), (.070, -.030, 1.120, 14, 42), (0, -.130, .975, 90, 0))}


def cepicka(q, u=0., vys=0.):
    """Čepička na hlavě: u = 0 rovně nahoře, 1/2 sjetá na ucho, 1 na nose."""
    n = "J" if q in (JP, JS) else "M" if q in (MP, MS) else "K"
    a, b, c = POL_CEP[n]
    x, y, z, rx, ry = k(u, (0, a), (.5, b), (1, c))
    return dej(CEPY[n], na_kosti(q), T(x, y, z + vys - (.025 if q is MS and u < .4 else 0)), R4(0, rx, ry))


def cepicka_a():
    return dej(CEPY["A"], na_kocce(), T(0, -.142, .455), R4(0, 6, 5), zv(.60))


# ============================================================================ odpočet a neonové ikonky
CIS = {n: (*neon(f"N_c{n}", tahy(str(n)), 1.0, c, .046, 2.0, .16), zare(f"N_c{n}_z", c, 0, .4)) for n, c in ((3, RUZ), (2, MODR), (1, ZLT))}
for a_, _, z_ in CIS.values():
    novy(a_, z_[0])


def cislice(n, kde, m=1., jas=1.):
    o, s_, z_ = CIS[n]
    dej(o, T(*kde), zv(m), T(0, 0, -.5))
    s_.default_value = 2.0 * jas
    zavoj(z_, (kde[0], kde[1] + .03, kde[2]), .95 * m, .34 * jas)
    return [o, z_[0]]


_srdce = [(.5 + .031 * 16 * math.sin(a) ** 3, .54 + .031 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (2 * math.pi * i / 26 for i in range(27))]
IKONY = {"like": ([[(.30, .02), (.30, .52), (.50, .98), (.63, .98), (.68, .84), (.60, .58), (.93, .58), (1.0, .46), (.93, .06), (.82, .02), (.30, .02)], [(.02, .02), (.02, .54), (.20, .54), (.20, .02), (.02, .02)]], MODR),
         "zvonek": ([[(.06, .20), (.94, .20)], [(.12, .20), (.22, .36), (.24, .60)] + _arc(.50, .60, .26, .28, 180, 0, 10) + [(.78, .36), (.88, .20)], _arc(.50, .20, .12, .16, 180, 360, 6), _arc(.50, .94, .06, .06, -90, 270, 8)], ZLT),
         "srdce": ([_srdce], RUZ),
         "bublina": ([_arc(.14, .86, .12, .12, 180, 90, 4) + _arc(.96, .86, .12, .12, 90, 0, 4) + _arc(.96, .38, .12, .12, 0, -90, 4) + [(.46, .26), (.22, .02), (.26, .26)] + _arc(.14, .38, .12, .12, -90, -180, 4) + [(.02, .86)]] + [_arc(x, .60, .035, .035, 0, 360, 8) for x in (.32, .55, .78)], TYR)}
IK = {n: (*neon(f"N_i_{n}", [[(a - .5, b - .5) for a, b in p] for p in tahy_], 1., c, .040, 1.9, .14), zare(f"N_i_{n}_z", c, 0, .4)) for n, (tahy_, c) in IKONY.items()}
for a_, _, z_ in IK.values():
    novy(a_, z_[0])


def ikona(n, kde, m, jas=1., nakl=0.):
    if m < .01:
        return []
    o, s_, z_ = IK[n]
    dej(o, T(*kde), R4(0, 0, nakl), zv(m))
    s_.default_value = 1.9 * jas
    zavoj(z_, (kde[0], kde[1] + .02, kde[2]), .95 * m, .30 * jas)
    return [o, z_[0]]


# ============================================================================ sekt, zátka, miska s lupínky, provaz
SEKTL = dilek("S_sekt", lambda g: lahev(g, 0, 0, -.12, LAHZ, jm("etiketa", "#FFF3D0"), .31, .042), .003)
SPUNT = dilek("S_spunt", lambda g: g.cyl((0, 0, -.022), (0, 0, .012), .012, .015, V_KOR, 8).ball((0, 0, .018), (.020, .020, .013), V_KOR, 1), .002)
PENA = Roj("S_pena", 180, mat("v_pena", "#FFF4D0", .5, em=1.0), False)
novy(PENA.o)
FLET = [dilek(f"S_fletna{i}", lambda g: sklenka(g, 0, 0, -.045, SEKT_L), 0) for i in range(2)]
LUP = (pv("lup0", "#FF7A2A"), pv("lup1", "#FFC02E"), pv("lup2", "#F0357F"), pv("lup3", "#1FC7A8"))


def _mleko(g):
    B, W = pv("mis", "#2E7BE8", .3), pv("mleko", "#FFFDF6", .3, .16)
    rot(g, [(0, 0), (.055, 0), (.060, .012), (.105, .055), (.125, .095), (.115, .095), (.098, .066), (0, .070)], [V_ZLU, V_ZLU, B, B, V_ZLU, B, W], 16)
    q = random.Random(2)
    for i in range(20):
        a, d = i * 2.4, .088 * math.sqrt((i + .5) / 20)
        g.cyl((d * math.cos(a), d * math.sin(a), .072), (d * math.cos(a) + q.uniform(-.004, .004), d * math.sin(a), .084), .013, .012, LUP[i % 4], 7)
    for i in range(6):
        hvezda(g, .017, .007, .003, V_ZLU, T(.098 * math.cos(i * 1.047), .098 * math.sin(i * 1.047), .050) @ Rz(math.degrees(i * 1.047) + 90).to_4x4() @ Rx(-38).to_4x4())


MLEKO = dilek("S_mleko", _mleko, .0025)
LZIC = novy(LZ[0].copy())
sc.collection.objects.link(LZIC)
PROVAZ = dilek("S_provaz", lambda g: g.cyl((0, 0, 0), (0, 0, 1), .009, .009, pv("provaz", "#E9C98A", .9), 6), 0)
MADLO = dilek("S_madlo", lambda g: (g.ball((0, 0, .030), (.024, .024, .020), V_ZLA, 1), g.cyl((-.085, 0, -.005), (.085, 0, -.005), .019, .019, V_CER, 9), g.ball((-.088, 0, -.005), (.024,) * 3, V_ZLA, 1), g.ball((.088, 0, -.005), (.024,) * 3, V_ZLA, 1), g.cyl((0, 0, .026), (0, 0, -.005), .012, .012, V_ZLA, 6),
                                   [g.cyl((.02 * math.cos(i), .02 * math.sin(i), -.03), (.034 * math.cos(i), .034 * math.sin(i), -.14), .006, .004, V_ZLA, 4) for i in range(7)]), .003)


def provaz(x, y, z, x2=None, y2=None):
    """Provaz od stropu k madlu."""
    a, b = V((x, y, z)), V((x if x2 is None else x2, y if y2 is None else y2, STR))
    d = b - a
    dej(PROVAZ, T(*a), d.to_track_quat("Z", "Y").to_matrix().to_4x4(), zv(1, 1, d.length))
    return [PROVAZ, dej(MADLO, T(*a))]


# ============================================================================ holub s čepičkou (kouká z parapetu dovnitř, čelem k −Y)
def _holub(g):
    T1, T2, KR_, ZOB, NOH, OK_ = pv("hol", "#8FA0BE", .6, .14), pv("hol2", "#66779A", .6, .10), pv("hol_krk", "#3FA890", .3, .14), pv("hol_zob", "#FFB23E"), pv("hol_noh", "#F0556A"), pv("hol_oko", "#FFFDF6", .2, .4)
    g.ball((0, .05, .165), (.095, .150, .095), T1, 2).ball((0, -.055, .235), (.062, .060, .085), KR_, 2).ball((0, -.085, .325), (.058, .062, .058), T1, 2)
    g.cyl((0, -.138, .318), (0, -.190, .304), .016, .003, ZOB, 6).ball((0, -.142, .332), (.012, .010, .008), V_BIL, 1)
    for sg in (-1, 1):
        g.ball((sg * .044, -.112, .342), (.016, .014, .018), OK_, 1).ball((sg * .054, -.122, .342), (.007, .006, .008), V_TMA, 1)
        g.ball((sg * .088, .075, .170), (.026, .125, .066), T2, 1).cyl((sg * .035, .02, .08), (sg * .040, .01, .005), .008, .007, NOH, 5)
        for a in (-24, 0, 24):
            g.cyl((sg * .040, .01, .006), (sg * .040 + .045 * math.sin(rad(a)), .01 - .045 * math.cos(rad(a)), .004), .006, .003, NOH, 4)
    g.box((0, .215, .135), (.075, .12, .018), T2, rx=-14)


HOLUB = dilek("S_holub", _holub, .003)


def holub(kde, yaw=0, kyv=0., nakl=0.):
    X = T(*kde) @ R4(yaw, kyv, nakl)
    return [dej(HOLUB, X), dej(CEPY["H"], X, T(0, -.080, .372), R4(0, -4, 8), zv(.50))]


# ============================================================================ tropy: věnce, sukně, kokos, ibišek
def kvet(g, c, d, v, m):
    """Pětilistý kvítek natočený ven podle směru d."""
    d = V(d).normalized()
    u = d.orthogonal().normalized()
    w_ = d.cross(u)
    for i in range(5):
        q = V(c) + (u * math.cos(i * 1.257) + w_ * math.sin(i * 1.257)) * v
        g.ball(q, (v * .72,) * 3, m, 1)
    g.ball(V(c) + d * v * .6, (v * .42,) * 3, V_ZLU, 1)


def _venec(r_, ry, n, v):
    def st(g):
        for i in range(n):
            a = 2 * math.pi * i / n
            c = V((r_ * math.sin(a), -ry * math.cos(a), -.055 * math.cos(a) ** 2 * (1 if math.cos(a) > 0 else .1)))
            kvet(g, c, (math.sin(a), -math.cos(a), .35), v, (V_RUZ, V_BIL, V_ORA, V_FIA)[i % 4])
            b = 2 * math.pi * (i + .5) / n
            g.ball((r_ * .98 * math.sin(b), -ry * .98 * math.cos(b), -.055 * max(0, math.cos(b)) ** 2 - .01), (.022, .022, .014), pv("listek", "#2FA36B"), 1)
    return st


VENEC = {"D": dilek("S_venec_d", _venec(.150, .150, 15, .022), .0022), "D2": dilek("S_venec_d2", _venec(.140, .142, 14, .022), .0022), "K": dilek("S_venec_k", _venec(.132, .130, 13, .020), .0022), "A": dilek("S_venec_a", _venec(.072, .072, 10, .014), .0018)}
IBIS = dilek("S_ibisek", lambda g: (kvet(g, (0, 0, 0), (0, -1, .2), .030, V_RUZ), g.cyl((0, -.01, 0), (0, -.05, .01), .004, .004, V_ZLU, 5)), .002)


def venec(q):
    n, z, y, s = {JP: ("D", 1.440, -.015, 1.06), JS: ("D", 1.440, -.015, 1.06), MP: ("D2", 1.330, -.012, 1.), MS: ("D2", 1.330, -.012, 1.), K: ("K", .848, -.010, 1.)}[q]
    return dej(VENEC[n], na_kosti(q, "chest"), T(0, y, z), R4(0, 16), zv(s))


def _sukne_t(r0, r1, L_, n):
    def st(g):
        q = random.Random(n)
        S_ = [pv(f"slama{i}", c, .9, .10) for i, c in enumerate(("#E9C46A", "#D9A441", "#C9BE55", "#F0D68A"))]
        for vr in (0, 1):
            for i in range(n):
                a = 2 * math.pi * (i + .5 * vr) / n
                l_, da, m = L_ * q.uniform(.86, 1.06), math.pi / n * 1.25, S_[(i + vr) % 4]
                p = []
                for u in (0, .35, .7, 1):
                    r_ = r0 + (r1 - r0) * u ** .8 + .010 * vr
                    w_ = da * (1 - .35 * u) if u < 1 else da * .25
                    p.append([V((r_ * math.cos(a + s * w_), r_ * .82 * math.sin(a + s * w_), -l_ * u)) for s in (-1, 1)])
                for x, y in zip(p, p[1:]):
                    g.poly([x[0], x[1], y[1], y[0]], m)
        for i in range(12):
            a = 2 * math.pi * i / 12
            kvet(g, ((r0 + .014) * math.cos(a), (r0 + .014) * .82 * math.sin(a), .0), (math.cos(a), math.sin(a), 0), .017, (V_RUZ, V_ORA)[i % 2])
    return st


SUKNE = {"J": dilek("S_sukne_j", _sukne_t(.205, .30, .50, 26), 0), "M": dilek("S_sukne_m", _sukne_t(.235, .33, .48, 28), 0), "K": dilek("S_sukne_k", _sukne_t(.170, .235, .29, 22), 0)}


def sukne_t(q, t, f=6.):
    n, z = {JP: ("J", .985), MP: ("M", .955), K: ("K", .575)}[q]
    return dej(SUKNE[n], na_kosti(q, "hips"), T(0, 0, z), R4(9 * math.sin(t * f), 4 * math.sin(t * f * .5), 5 * math.sin(t * f + 1)))


def _kokos(g):
    H, H2, W = povrch(pv("kokos", "#6E4425", .95, .04), 60, barva=.2, relief=.5), pv("kokos2", "#8C5A32", .9), pv("kokos_b", "#FFFBEF", .5, .2)
    rot(g, [(0, -.065), (.040, -.058), (.070, -.025), (.076, .010), (.070, .035), (.058, .035), (.050, .015), (0, .012)], [H, H, H2, H2, W, W, W], 14)
    g.cyl((.02, .0, .01), (.052, -.02, .135), .0055, .0055, V_RUZ, 6)
    a = V((-.030, .01, .110))                                  # deštníček
    g.cyl((-.012, .005, .01), a + V((-.006, 0, .02)), .003, .003, V_DRE, 4)
    for i in range(8):
        p, q = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
        g.poly([a + V((.055 * math.cos(p), .055 * math.sin(p), -.012)), a + V((.055 * math.cos(q), .055 * math.sin(q), -.012)), a + V((0, 0, .020))], (V_ORA, V_BIL)[i % 2])


KOKOS = [dilek(f"S_kokos{i}", _kokos, .0022) for i in range(3)]

# ============================================================================ Tokio: čelenka a hůlky s rolkou; Londýn: šálek
_BV = {}


def obvod(q, z, n=22, off=.006, cx=0., cy=0.):
    """Body kolem hlavy ve výšce z (klidová póza), paprskem zvenčí; pro čelenku a pásky."""
    b = _BV.setdefault(q, telo_bvh(q.body, q.face))
    P = []
    for i in range(n):
        d = V((math.sin(2 * math.pi * i / n), -math.cos(2 * math.pi * i / n), 0))
        h = b.ray_cast(V((cx, cy, z)) + d * .6, -d)[0]
        P.append((h if h else V((cx, cy, z)) + d * .14) + d * off)
    return P


def pasek(g, A_, B_, m):
    n = len(A_)
    for i in range(n):
        g.poly([A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]], m)


def _celenka(g):
    A_, B_ = obvod(JS, 1.775, 26, .010), obvod(JS, 1.822, 26, .010)
    A_ = [V((p.x, p.y, 1.775)) for p in A_]
    B_ = [V((p.x, p.y, 1.822)) for p in B_]
    pasek(g, A_, B_, V_BIL)
    c = (A_[0] + B_[0]) / 2
    g.cyl(c + V((0, .002, 0)), c + V((0, -.006, 0)), .020, .020, V_CER, 14)
    z = (A_[13] + B_[13]) / 2
    g.ball(z + V((0, .012, 0)), (.020, .014, .018), V_BIL, 1)
    for sg in (-1, 1):
        g.poly([z + V((0, .012, 0)), z + V((sg * .055, .05, -.085)), z + V((sg * .090, .045, -.060))], V_BIL)


CELENKA = dilek("S_celenka", _celenka, .002)
HULKY = dilek("S_hulky", lambda g: (g.cyl((-.012, 0, -.10), (-.024, 0, .20), .0050, .0030, V_CER, 6), g.cyl((.012, 0, -.10), (.026, 0, .20), .0050, .0030, V_CER, 6), spiralka(g, (0, 0, .195), .030, .024, SYR, SUNKA)), .002)


def _salek(g):
    P_, Z_, R_ = pv("porcelan", "#FFFDF6", .2, .12), pv("porc_zl", "#F2B63C", .25, .2, .6), pv("porc_r", "#F07FA8", .4)
    rot(g, [(0, 0), (.040, .002), (.078, .012), (.074, .014), (.040, .006), (0, .006)], [P_, P_, Z_, P_, P_], 16)
    rot(g, [(.022, .006), (.030, .012), (.046, .042), (.050, .062), (.045, .062), (.040, .048), (0, .050)], [P_, P_, P_, Z_, P_, jm("caj", "#B8621E", .1, .2)], 14)
    for i in range(6):
        a = [math.pi * (x / 6 - .5) for x in (i, i + 1)]
        g.cyl((.046 + .020 * math.cos(a[0]), 0, .036 + .016 * math.sin(a[0])), (.046 + .020 * math.cos(a[1]), 0, .036 + .016 * math.sin(a[1])), .0045, .0045, Z_, 5)
    for i in range(5):
        a = .5 + i * 1.257
        g.ball((.044 * math.cos(a), .044 * math.sin(a), .034), (.007,) * 3, R_, 1)


SALEK = dilek("S_salek", _salek, .002)
PARA1 = zare("S_para_hrnek", "#FFF2DC", .5, 1.6)
novy(PARA1[0])


def _hrnek(c, m2):
    def st(g):
        rot(g, [(0, 0), (.040, 0), (.043, .010), (.043, .092), (.038, .092), (.036, .076), (0, .076)], [c] * 4 + [c, jm("kava", "#5A3018", .1, .1)], 14)
        for i in range(6):
            a = [math.pi * (x / 6 - .5) for x in (i, i + 1)]
            g.cyl((.040 + .026 * math.cos(a[0]), 0, .046 + .028 * math.sin(a[0])), (.040 + .026 * math.cos(a[1]), 0, .046 + .028 * math.sin(a[1])), .0065, .0065, c, 5)
        for i in range(5):
            a = 2.2 + i * .85
            hvezda(g, .013, .005, .003, m2, T(.043 * math.cos(a), .043 * math.sin(a), .046) @ Rz(math.degrees(a) + 90).to_4x4())
    return st


HRNKY = [dilek("S_hrnek0", _hrnek(pv("hrn0", "#2E7BE8", .3), V_ZLU), .0025), dilek("S_hrnek1", _hrnek(pv("hrn1", "#F0357F", .3), V_BIL), .0025)]

# ============================================================================ balonky, serpentýny, nepořádek
def balon(g, c, v, m):
    c = V(c)
    vs = bmesh.ops.create_icosphere(g.bm, subdivisions=2, radius=1)["verts"]
    for q in vs:
        n = q.co.normalized()
        q.co = c + V((n.x * v * (1 + .18 * n.z), n.y * v * (1 + .18 * n.z), n.z * v * 1.16))
    g._m({"verts": vs}, m)
    g.cyl(c + V((0, 0, -v * 1.14)), c + V((0, 0, -v * 1.32)), .010 + v * .02, .026 + v * .06, m, 6)


BALM = [pv(f"bal{i}", c, .16, .10) for i, c in enumerate(("#F0357F", "#F2B63C", "#2E7BE8", "#1FC7A8", "#8A55E8"))]
BALON = dilek("S_balon", lambda g: balon(g, (0, 0, .19), .145, BALM[0]), .003)
SNURA = dilek("S_snura", lambda g: g.cyl((0, 0, 0), (0, 0, 1), .0022, .0022, V_BIL, 4), 0)


def serpentina(g, c, L_, r_, m, ot=5., faze=0., sir=.022):
    """Kroucená papírová stuha visící ze stropu."""
    n = int(ot * 12)
    p = lambda i: V(c) + V((r_ * (.55 + .45 * i / n) * math.cos(faze + 2 * math.pi * ot * i / n), r_ * (.55 + .45 * i / n) * math.sin(faze + 2 * math.pi * ot * i / n), -L_ * i / n))
    for i in range(n):
        a, b = p(i), p(i + 1)
        g.poly([a, b, b + V((0, 0, -sir)), a + V((0, 0, -sir))], m)


def _vyzdoba(g):
    for i, (x, y, L_, r_) in enumerate(((-1.62, 1.55, 1.0, .055), (-1.40, 1.9, .65, .05), (1.40, 1.9, .72, .05), (1.62, 1.55, 1.1, .055), (-1.72, .5, .8, .05), (1.72, .5, .75, .05), (-1.05, 2.0, .42, .045), (1.08, 2.0, .46, .045), (-1.2, -.6, .5, .05), (1.2, -.6, .55, .05))):
        serpentina(g, (x, y, STR - .02), L_, r_, BARVY[(i * 5) % 6], 4 + 5 * L_, i)
    for sg in (-1, 1):                                         # trsy balonků po stranách
        for i, (x, y, z, v) in enumerate(((1.52, 1.70, .30, .20), (1.86, 1.55, .34, .22), (1.66, 1.40, .62, .19), (1.95, 1.75, .72, .20), (1.72, 1.65, .98, .17))):
            balon(g, (sg * x, y, z), v, BALM[(i + (sg > 0) * 2) % 5])


VYZD = dilek("S_vyzdoba", _vyzdoba, 0)


def _neporadek(g):
    q = random.Random(12)
    for i in range(230):                                       # konfety po podlaze
        x, y = q.uniform(-2.2, 2.2), q.uniform(-3.4, 2.1)
        g.box((x, y, .004 + .002 * (i % 3)), (.034, .024, .003), BARVY[i % 6], rz=q.uniform(0, 180), rx=q.uniform(-14, 14))
    for i in range(7):                                         # rozmotané serpentýny
        x, y, a = q.uniform(-1.6, 1.6), q.uniform(-2.6, 1.0), q.uniform(0, 6)
        P_ = [V((x + .05 * j * math.cos(a) + .06 * math.sin(j * .9 + i), y + .05 * j * math.sin(a) + .06 * math.cos(j * .9), .012 + .026 * abs(math.sin(j * .9)))) for j in range(18)]
        for b, c in zip(P_, P_[1:]):
            g.poly([b, c, c + V((0, .022, .004)), b + V((0, .022, .004))], BARVY[(i * 2) % 6])


NEPOR = dilek("S_neporadek", _neporadek, 0)


class Listky:
    """Roj plochých lístků, které se ve vzduchu převracejí: konfety."""
    def __init__(self, jm_, n, barvy, pomer=.62, em=.35):
        self.n, self.pomer, self.q = n, pomer, np.random.default_rng(n).random((n, 7))
        self.me = bpy.data.meshes.new(jm_)
        self.me.from_pydata([(0, 0, -50)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        for i, c in enumerate(barvy):
            self.me.materials.append(mat(f"{jm_.lower()}{i}", c, .5, em=em))
        self.me.polygons.foreach_set("material_index", [i % len(barvy) for i in range(n)])
        self.o = novy(bpy.data.objects.new(jm_, self.me))
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, P, r_, t):
        m, q = len(P), self.q[:len(P)]
        a, b = q[:, 0] * 6.283 + t * (1.5 + 3 * q[:, 1]), q[:, 2] * 6.283 + t * (4 + 5 * q[:, 3])
        u, v = np.stack([np.cos(a), np.sin(a), 0 * a], 1), np.stack([-np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], 1)
        X = np.full((self.n, 4, 3), (0., 0., -50.))
        r_ = np.broadcast_to(np.asarray(r_, float), (m,))[:, None]
        for i, (su, sv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            X[:m, i] = P + r_ * (su * u + sv * self.pomer * v)
        self.me.vertices.foreach_set("co", X.ravel())
        self.me.update()


KONFETY = Listky("S_konfety", 260, ("#F0357F", "#FFC02E", "#2E9BFF", "#1FD7B0", "#FF7A2A", "#FBF6EA", "#A26BFF"))
kf = KONFETY.q


def konfety(t, t0, odkud, sila=3.4, n=260, r_=.020, vyska=0., rozptyl=1., zem=.01):
    """Výstřel konfet: z místa odkud vyletí vzhůru, vzduch je zbrzdí a pak se snášejí k zemi."""
    u = t - t0
    if u < 0:
        return []
    q = kf[:n]
    a, e = q[:, 4] * 6.283, .35 + 1.15 * q[:, 5]
    s = sila * (.45 + .75 * q[:, 6])
    f = (1 - math.exp(-3.0 * u)) / 3.0
    P = np.array(odkud) + np.stack([np.cos(a) * np.cos(e) * s * rozptyl * f, np.sin(a) * np.cos(e) * s * rozptyl * f * .8, (np.sin(e) * s + vyska) * f], 1)
    pad_ = .55 + .55 * q[:, 1]
    P[:, 2] -= pad_ * np.maximum(0, u - .25) + .25 * pad_ * min(u, .5) ** 2
    P[:, 0] += .06 * np.sin(t * 3 + 9 * q[:, 0])
    P[:, 2] = np.maximum(P[:, 2], zem + .012 * q[:, 2])
    KONFETY.set(P, r_ * (.7 + .6 * q[:, 3]) * min(1, u / .05), t)
    return [KONFETY]


# ============================================================================ konfetové dělo a helma
def _delo(g):
    C1, C2, DU = pv("delo", "#D8283C", .35), V_ZLA, pv("delo_dira", "#1A0F1E", .9, 0)
    rot(g, [(0, -.36), (.10, -.35), (.175, -.27), (.200, -.14), (.200, -.10), (.212, -.09), (.212, -.04), (.200, -.03), (.192, .40), (.206, .41), (.206, .46), (.192, .47), (.190, .66), (.232, .69), (.236, .76), (.200, .76), (.180, .70), (.178, .05), (0, .04)], [C1, C1, C1, C1, C2, C2, C2, C1, C2, C2, C2, C1, C2, C2, C2, DU, DU, DU], 20)
    g.ball((0, 0, -.38), (.042,) * 3, C2, 1)
    for i in range(10):
        a = 2 * math.pi * i / 10
        hvezda(g, .044, .018, .006, V_ZLU, T(.197 * math.cos(a), .197 * math.sin(a), .10 + .19 * (i % 2)) @ Rz(math.degrees(a) + 90).to_4x4())
    g.cyl((-.30, 0, 0), (.30, 0, 0), .030, .030, C2, 9)


def _lafeta(g):
    for sg in (-1, 1):
        x = sg * .275
        for i in range(16):
            a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
            g.cyl((x, .215 * math.cos(a), .215 * math.sin(a)), (x, .215 * math.cos(b), .215 * math.sin(b)), .024, .024, V_NAV, 6)
            if i % 2 == 0:
                g.cyl((x, 0, 0), (x, .205 * math.cos(a), .205 * math.sin(a)), .013, .013, V_ZLU, 5)
        g.cyl((x - .035, 0, 0), (x + .035, 0, 0), .045, .045, V_ZLA, 10)
    g.box((0, .20, -.08), (.40, .50, .05), V_DRE, rx=-20)


DELO, LAFETA = dilek("S_delo", _delo, .004), dilek("S_lafeta", _lafeta, .003)
KNOT = dilek("S_knot", lambda g: [g.cyl(a, b, .007, .007, pv("knot", "#F3E7C8", .9), 5) for P_ in ([V((.0, .16, -.30)), V((0, .23, -.31)), V((.03, .27, -.27)), V((.05, .28, -.21)), V((.04, .31, -.15))],) for a, b in zip(P_, P_[1:])], 0)


def delo(x, y, yaw, zdvih, zpet=0.):
    """Dělo na kolech: hlaveň v ose Z místního prostoru. Vrací (objekty, matice hlavně)."""
    X = T(x, y, .24) @ R4(yaw) @ T(0, zpet, 0)
    H = X @ Rx(90 - zdvih).to_4x4()                            # osa hlavně míří dopředu (−Y) a vzhůru
    return [dej(DELO, H), dej(KNOT, H), dej(LAFETA, X)], H


def _helma(g):
    R1 = pv("helma", "#FFC02E", .3)
    rot(g, [(.182, -.02), (.190, .0), (.184, .04), (.168, .10), (.130, .160), (.070, .195), (0, .205)], [V_CER, V_CER, R1, R1, V_CER, V_CER], 18)
    hvezda(g, .045, .019, .008, V_CER, T(0, -.182, .078) @ Rx(-20).to_4x4())
    for sg in (-1, 1):
        g.cyl((sg * .184, 0, .0), (sg * .150, -.02, -.13), .010, .008, V_DRE2, 5)


HELMA = dilek("S_helma", _helma, .003)


def helma():
    return dej(HELMA, na_kosti(K), T(0, .004, 1.075), R4(0, -6), zv(1.02))


# ============================================================================ párátka v očích, špunty v uších, maska na spaní, frkačka
def _paratka(g):
    for sg in (-1, 1):
        for x in (.036, .066):
            g.cyl((sg * x, -.140, 1.546), (sg * (x + .002), -.142, 1.648), .0032, .0032, pv("paratko", "#F0C884", .7, .2), 5)


PARATKA = dilek("S_paratka", _paratka, .0014)
SPUNTY = dilek("S_spunty", lambda g: [g.cyl((sg * .125, -.012, 1.585), (sg * .192, -.020, 1.590), .017, .021, V_KOR, 8) for sg in (-1, 1)], .0022)


def _maska(g):
    A_, B_ = obvod(JP, 1.705, 26, .006), obvod(JP, 1.730, 26, .006)
    for i in range(26):
        A_[i].z, B_[i].z = 1.705, 1.730
    pasek(g, A_, B_, V_ZLA)
    M1, L1 = pv("maska", "#6A3FD0", .5, .12), V_ZLA
    for sg in (-1, 1):
        g.ball((sg * .054, -.146, 1.716), (.062, .024, .048), M1, 2)
        for i in range(6):                                     # vyšité zavřené oko s řasami
            a, b = [rad(200 + 140 * x / 6) for x in (i, i + 1)]
            p, q = [V((sg * .054 + .032 * math.cos(x), -.172, 1.724 + .022 * math.sin(x))) for x in (a, b)]
            g.cyl(p, q, .0032, .0032, L1, 4)
            if i % 2 == 0:
                g.cyl(q, q + (q - V((sg * .054, -.172, 1.730))) * .5, .0026, .002, L1, 4)
    g.box((0, -.158, 1.722), (.030, .022, .030), M1)


MASKA = dilek("S_maska", _maska, .0022)


class Frkacka:
    """Party frkačka: papírový jazýček se při výdechu rozvine a zase smotá. Náustek v počátku, rovně podél −Y."""
    N = 34

    def __init__(self, jm_):
        g = Obj(jm_ + "_n").cyl((0, .012, 0), (0, -.045, 0), .008, .011, V_ZLA, 8).done()
        self.nau = novy(g)
        self.me = bpy.data.meshes.new(jm_)
        n = self.N
        self.me.from_pydata([(0, 0, -50)] * (4 * n), [], [q for i in range(n - 1) for q in ((4 * i, 4 * i + 1, 4 * i + 5, 4 * i + 4), (4 * i + 2, 4 * i + 6, 4 * i + 7, 4 * i + 3), (4 * i, 4 * i + 4, 4 * i + 6, 4 * i + 2), (4 * i + 1, 4 * i + 3, 4 * i + 7, 4 * i + 5))])
        for m in (V_RUZ, V_ZLU, V_TYR):
            self.me.materials.append(m)
        self.me.polygons.foreach_set("material_index", [(i // 2) % 3 for i in range(n - 1) for _ in range(4)])
        self.o = novy(bpy.data.objects.new(jm_, self.me))
        sc.collection.objects.link(self.o)

    def set(self, X, u, L_=.46):
        """u = 0 smotaná, 1 rozvinutá."""
        u, n = max(.10, u), self.N
        rov, X_ = L_ * u, []
        zb = L_ - rov
        r0 = math.sqrt(max(1e-6, zb * .012 / math.pi)) + .012      # poloměr svitku ubývá, jak se papír rozvíjí
        for i in range(n):
            s = L_ * i / (n - 1)
            if s <= rov:
                y, z = -.045 - s, .012 * math.sin(s * 9) * (1 - u)
            else:
                a = (s - rov) / max(r0 * .72, .006)
                q = r0 * (1 - .55 * min(1, (s - rov) / max(zb, 1e-6)))
                y, z = -.045 - rov - q * math.sin(a), r0 - q * math.cos(a)
            for sz in (-.0025, .0025):
                X_ += [(-.016, y, z + sz), (.016, y, z + sz)]
        self.me.vertices.foreach_set("co", np.array(X_, float).ravel())
        self.me.update()
        self.o.matrix_world = self.nau.matrix_world = X
        return [self.o, self.nau]


FRK = Frkacka("S_frkacka")

# ============================================================================ mini bouchačka, svatozář, budík, noční stolek
FRKNI = dilek("S_bouchacka", lambda g: (g.cyl((0, 0, -.045), (0, 0, .040), .014, .024, V_ZLA, 10), g.cyl((0, 0, .040), (0, 0, .044), .026, .026, V_RUZ, 10), g.cyl((0, 0, -.045), (.012, 0, -.105), .0016, .0016, V_BIL, 4), g.ball((.012, 0, -.108), (.007,) * 3, V_RUZ, 1)), .002)
KONFETKA = dilek("S_konfetka", lambda g: g.box((0, 0, 0), (.030, .021, .002), mat("v_konfetka", "#FF4FA0", .5, em=.9)), .0014)
SVATO, S_SVATO = neon("N_svatozar", [_arc(0, 0, 1, 1, 0, 360, 30)], .13, "#FFD76A", .011, 2.6, .3)
novy(SVATO)
BUDIK = dilek("S_budik", lambda g: (g.box((0, 0, .095), (.36, .13, .17), V_FIA), g.box((0, -.066, .095), (.31, .012, .125), V_TMA), [g.cyl((sg * .11, 0, .012), (sg * .13, -.01, -.012), .018, .012, V_ZLA, 7) for sg in (-1, 1)],
                                    [(g.ball((sg * .105, 0, .200), (.055, .055, .036), V_ZLA, 2), g.cyl((sg * .105, 0, .178), (sg * .105, 0, .192), .010, .010, V_ZLA, 6)) for sg in (-1, 1)], g.box((0, 0, .215), (.018, .018, .07), V_ZLA), g.box((0, 0, .250), (.06, .022, .022), V_ZLA)), .004, .008)
BUD_N = {x: neon("N_bud" + x.replace(":", ""), tahy(x), .078, "#FF3B30", .0062, 2.4, .12) for x in ("6:59", "7:00")}
for a_, _ in BUD_N.values():
    novy(a_)


def budik(X, txt, jas=1.):
    o, s_ = BUD_N[txt]
    s_.default_value = 2.4 * jas
    return [dej(BUDIK, X), dej(o, X, T(0, -.078, .056))]


NOCS = dilek("S_nocni_stolek", lambda g: (g.box((0, 0, .47), (.50, .40, .05), V_DRE), g.box((0, 0, .27), (.44, .34, .36), pv("nst", "#3A4BB0", .6)), g.box((0, -.175, .33), (.36, .015, .13), pv("nst2", "#5266D0", .6)), g.ball((0, -.19, .33), (.018,) * 3, V_ZLA, 1), [g.cyl((sx * .19, sy * .14, 0), (sx * .19, sy * .14, .10), .016, .022, V_DRE2, 6) for sx in (-1, 1) for sy in (-1, 1)]), .004, .006)

# ============================================================================ sombrero, rumbakoule, cedule DENVER
def _sombrero(g):
    S0, n = pv("slam", "#F0C45A", .8), 24
    rot(g, [(0, .235), (.050, .225), (.088, .150), (.108, .060), (.118, .030), (.120, .012), (.165, .0), (.235, .012), (.290, .050), (.325, .105), (.318, .110), (.280, .062), (.230, .026), (.120, .020)], [S0, S0, V_RUZ, V_TYR, V_CER, S0, V_TYR, V_RUZ, V_ORA, V_ZLU, S0, S0, S0], n)
    for i in range(n):                                         # cik-cak na krempě
        a, b, c = (2 * math.pi * (i + x) / n for x in (0, .5, 1))
        g.poly([(.172 * math.cos(a), .172 * math.sin(a), .007), (.172 * math.cos(c), .172 * math.sin(c), .007), (.232 * math.cos(b), .232 * math.sin(b), .021)], V_BIL)
    for i in range(16):
        a = 2 * math.pi * i / 16
        g.ball((.330 * math.cos(a), .330 * math.sin(a), .098), (.018,) * 3, BARVY[i % 6], 1)


SOMBR = dilek("S_sombrero", _sombrero, .003)
MARAKA = [dilek(f"S_maraka{i}", lambda g: (g.cyl((0, 0, -.075), (0, 0, .075), .010, .013, V_DRE, 7), rot(g, [(.012, .070), (.040, .090), (.056, .130), (.050, .170), (.026, .198), (0, .203)], [m1, V_ZLU, m2, V_ZLU, m1], 12)), .0025) for i, (m1, m2) in enumerate(((V_CER, V_TYR), (V_TYR, V_CER)))]
CED_D = dilek("S_cedule_d", lambda g: (g.box((0, .012, .30), (.74, .020, .40), V_NAV), g.box((0, .010, .30), (.78, .012, .44), V_ZLA), g.cyl((0, .025, -.16), (0, .025, .30), .015, .015, V_DRE, 7), [g.poly([(x - w_, -.001, .105), (x + w_, -.001, .105), (x, -.001, .105 + h)], pv("hora", "#5B6FB8", .8, .3)) for x, w_, h in ((-.20, .15, .12), (.02, .17, .16), (.22, .14, .11))],
                                       [g.poly([(x - w_, -.003, .105 + h * .62), (x + w_, -.003, .105 + h * .62), (x, -.003, .105 + h)], V_BIL) for x, w_, h in ((-.20, .057, .12), (.02, .065, .16), (.22, .053, .11))]), .003)
DEN_N = [neon("N_denver", tahy("DENVER"), .118, RUZ, .0085, 1.9, .16), neon("N_denver_c", tahy("8:00"), .090, ZLT, .0080, 1.9, .16)]
for a_, _ in DEN_N:
    novy(a_)


def denver(X):
    return [dej(CED_D, X), dej(DEN_N[0][0], X, T(0, -.020, .365)), dej(DEN_N[1][0], X, T(0, -.024, .240))]


# ============================================================================ postel u okna: čelo pod oknem, nohy ke kameře
PX, PY0, PY1, PTOP = 0., -.02, 2.02, .52
def _postel(g):
    R1, R2, W1, W2 = pv("post", "#2A3A9C", .7), pv("post2", "#1E2A78", .7), pv("prost", "#E9ECFF", .9, .10), pv("polst", "#FFF7E8", .9, .14)
    g.box((PX, (PY0 + PY1) / 2, .22), (1.86, PY1 - PY0 + .08, .20), R1).box((PX, (PY0 + PY1) / 2, .41), (1.76, PY1 - PY0, .20), W1)
    for i in range(9):                                         # čalouněné čelo z oblých pruhů
        g.cyl((PX - .84 + .21 * i, PY1 + .06, .10), (PX - .84 + .21 * i, PY1 + .06, 1.08 + .10 * math.sin(math.pi * (i + .5) / 9)), .112, .108, (R1, R2)[i % 2], 9).ball((PX - .84 + .21 * i, PY1 + .06, 1.08 + .10 * math.sin(math.pi * (i + .5) / 9)), (.108, .108, .06), (R1, R2)[i % 2], 1)
    for sx in (-1, 1):
        g.cyl((PX + sx * .82, PY0 + .06, 0), (PX + sx * .82, PY0 + .06, .13), .030, .042, V_ZLA, 8)


POSTEL = dilek("S_postel", _postel, .005, .02)


def polstar(jm_, v=1., m="#FFF7E8"):
    """Polštář: nafouklý obdélník s cípy."""
    g = Obj(jm_)
    vs = bmesh.ops.create_grid(g.bm, x_segments=9, y_segments=7, size=1)["verts"]
    W2 = pv("polst" + m, m, .9, .14)
    f = [tuple(v_.co) for v_ in vs]
    for v_, (x, y, _) in zip(vs, f):
        v_.co = (x * .37 * v * (1 - .05 * y * y), y * .24 * v * (1 - .05 * x * x), .085 * v * (max(0, (1 - x ** 4) * (1 - y ** 4))) ** .5)
    g._m({"verts": vs}, W2)
    vs = bmesh.ops.create_grid(g.bm, x_segments=9, y_segments=7, size=1)["verts"]
    for v_, (x, y, _) in zip(vs, f):
        v_.co = (x * .37 * v * (1 - .05 * y * y), y * .24 * v * (1 - .05 * x * x), -.035 * v * (max(0, (1 - x ** 4) * (1 - y ** 4))) ** .5)
    bmesh.ops.reverse_faces(g.bm, faces=list({q for v_ in vs for q in v_.link_faces}))
    g._m({"verts": vs}, W2)
    return novy(obrys(g.done(), .004))


POLST = [polstar("S_polstar0"), polstar("S_polstar1"), polstar("S_polstar2", 1.12, "#FFE3A8")]


class Perina:
    """Peřina: síť položená na výškové pole, přes okraje postele spadne dolů; zlaté hvězdy leží na ní."""
    NX, NY = 46, 40

    def __init__(self, jm_, c1, c2, ch, sir=.92):
        nx, ny, self.sir = self.NX, self.NY, sir
        self.S, self.Vv = np.meshgrid(np.linspace(-1.36, 1.36, nx + 1), np.linspace(0, 1, ny + 1))
        F_ = [(a, a + 1, a + nx + 2, a + nx + 1) for j in range(ny) for i in range(nx) for a in (j * (nx + 1) + i,)]
        Mi = [((i // 6 + j // 6) % 2) for j in range(ny) for i in range(nx)]
        hv, n0, q = [], (nx + 1) * (ny + 1), random.Random(jm_)
        H_ = []
        for j in range(7):
            for i in range(11):
                s0, v0, a0 = -1.22 + 2.44 * i / 10 + .11 * (j % 2), .07 + .86 * j / 6, q.uniform(0, 6)
                for a in range(10):
                    r_ = (.052, .021)[a % 2]
                    H_.append((s0, v0, r_ * math.sin(a0 + a * math.pi / 5), r_ * math.cos(a0 + a * math.pi / 5)))
                H_.append((s0, v0, 0, 0))
                b = n0 + 11 * (j * 11 + i)
                hv += [(b + 10, b + (a + 1) % 10, b + a) for a in range(10)]
        self.hv = np.array(H_).T                               # střed hvězdy na peřině a posun cípu v rovině látky
        self.me = bpy.data.meshes.new(jm_)
        self.me.from_pydata([(0, 0, -50)] * (n0 + len(H_)), [], F_ + hv)
        for c in (c1, c2, ch):
            self.me.materials.append(c)
        self.me.materials.append(bpy.data.materials["obrys"])
        self.me.polygons.foreach_set("material_index", Mi + [2] * len(hv))
        self.o = novy(bpy.data.objects.new(jm_, self.me))
        sc.collection.objects.link(self.o)

    def set(self, hrb, y1, y0=PY0 - .05, vlna=0., zvln=0.):
        """hrb(x, y) = výška (numpy), y1 = kam peřina sahá k hlavám, vlna = výška hřebene na jejím kraji (když letí)."""
        def f(s, y):
            x = np.clip(s, -self.sir, self.sir)
            pres = np.abs(s) - self.sir
            z = hrb(x, y) + vlna * np.exp(-((y - y1) / .20) ** 2) * (1 - .5 * (x / 1.1) ** 2) + .006 * np.sin(x * 21 + y * 9 + zvln) * np.sin(y * 17)
            z = np.where(pres > 0, np.maximum(z - pres * .96, .10), z)
            x = x + np.sign(s) * np.where(pres > 0, .035 + .05 * np.minimum(1, pres * 3) + .018 * np.sin(y * 19) * np.minimum(1, pres * 4), 0)
            return np.stack([PX + x, y, z], -1)
        yy = y0 + self.Vv * (y1 - y0)
        A_ = f(self.S, yy).reshape(-1, 3)
        s, v, dx, dy = self.hv                                 # hvězdy leží v tečné rovině látky, aby se na strmých bocích nenatahovaly
        y, h = y0 + v * (y1 - y0), .002
        Ps, Py = (f(s + h, y) - f(s - h, y)) / (2 * h), (f(s, y + h) - f(s, y - h)) / (2 * h)
        n = np.cross(Ps, Py)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        ls = np.linalg.norm(Ps, axis=1, keepdims=True)
        e1 = Ps / ls
        e2, c = np.cross(n, e1), f(s, y)
        b = dy / (Py * e2).sum(1)
        d = ((f(s + (dx - b * (Py * e1).sum(1)) / ls[:, 0], y + b) - c) * n).sum(1)      # o kolik látka pod cípem uhýbá; v záhybu se cíp schová
        A2 = c + e1 * dx[:, None] + e2 * dy[:, None] + n * (np.clip(d, -.012, .012) + .009)[:, None]
        self.me.vertices.foreach_set("co", np.concatenate([A_, A2]).ravel())
        self.me.update()
        return self.o


PERINA = Perina("S_perina", pv("per1", "#2C3CA0", .9, .08), pv("per2", "#33479E", .9, .08), pv("per_h", "#FFC23E", .5, .30))
PERINA_K = Perina("S_perina_k", pv("perk1", "#1FA79A", .9, .10), pv("perk2", "#27B7A4", .9, .10), pv("perk_h", "#FFE08A", .5, .30))


def hrby(L_, z0=PTOP + .035):
    """Výškové pole: kopečky těl pod peřinou; L_ = [(x, y, poloměr x, poloměr y, výška)]."""
    def f(x, y):
        z = np.full(np.shape(x), z0, float)
        for a, b, ra, rb, h in L_:
            z = np.maximum(z, z0 + h * np.maximum(0, 1 - ((x - a) / ra) ** 2 - ((y - b) / rb) ** 2) ** .55)
        return z
    return f


# ============================================================================ utržená roleta: plátno spadne přes tátu a syna
class Plachta:
    def __init__(self, R_):
        self.R, me = R_, R_.o.data
        self.P = np.empty(3 * len(me.vertices))
        me.vertices.foreach_get("co", self.P)
        self.P = self.P.reshape(-1, 3)

    def set(self, u, kopce, y_top=1.62, zk=.93, x=0., vlni=0.):
        """u = 0 visí, 1 leží na zemi přes kopce = [(x, y, výška, poloměr)] (stan spuštěný z každého vrcholu)."""
        P, o = self.P, self.R.o
        X, D, Z = P[:, 0], P[:, 1], P[:, 2]
        vis = np.stack([X + x, RY + D, ZTOP + Z], 1)
        y = y_top + np.minimum(Z, .1) * zk
        h = np.full(len(X), .02)
        for a, b, v, r_ in kopce:
            d = np.sqrt((X + x - a) ** 2 + (y - b) ** 2)
            h = np.maximum(h, v * np.clip(1 - np.maximum(0, d - .10) / r_, 0, 1) ** 1.7)
        h += .035 * np.sin(X * 5 + 1.3) * np.sin(y * 4) ** 2 + .02 * vlni * np.sin(X * 9 + y * 7)
        lez = np.stack([X + x, y, np.maximum(.012, h) - D * .25], 1)
        W_ = vis + (lez - vis) * u ** 1.25
        W_[:, 2] += 1.9 * np.clip(-Z / RH, 0, 1) * 4 * u * (1 - u)      # spodní kraj se zvedne a přeletí přes hlavy
        o.data.vertices.foreach_set("co", W_.ravel())
        o.data.update()
        o.matrix_world = Matrix.Identity(4)
        return o

    def zpet(self):
        self.R.o.data.vertices.foreach_set("co", self.P.ravel())
        self.R.o.data.update()


PLACHTA = Plachta(ROL["azory"])

# ============================================================================ jídlo, které lítá vzduchem, a chlebíček v tlapce
CHLEB = [dilek(f"S_chleb{i}", lambda g: snitka(g, 0, 0, 0, 0, d_, 1.0), .0018) for i, d_ in enumerate((0, 1, 2))]
VEJCE = dilek("S_vejce", lambda g: (g.ball((0, 0, 0), (.032, .025, .018), BILEK, 1), lupinek(g, (0, 0, .010), .029, .022, BILEK, .010, 0, 12), [g.cyl((0, 0, z - .005), (0, 0, z + .005), r_, r_ * .7, ZLOUT, 7) for r_, z in ((.017, .019), (.012, .027), (.006, .034))]), .0018)
KLOBA = dilek("S_klobasa", lambda g: [g.cyl((-.095 + .0475 * i, .02 * math.sin(math.pi * i / 4), 0), (-.0475 + .0475 * i, .02 * math.sin(math.pi * (i + 1) / 4), 0), .019 if 0 < i else .012, .019 if i < 3 else .012, jm("klobasa", "#B23A1A", .28, .08), 8) for i in range(4)], .002)
ROLKA = dilek("S_rolka", lambda g: spiralka(g, (0, 0, 0), .034, .014, SYR, SUNKA), .0018)
KOLENO = dilek("S_koleno_l", lambda g: j_koleno(g, 0, 0), .003)
VAJ_T = dilek("S_talir_v", lambda g: j_vajicka(g, 0, 0), .002)
OLIVA = dilek("S_oliva", lambda g: g.ball((0, 0, 0), (.015, .012, .012), OLIV, 1).ball((0, -.011, 0), (.005,) * 3, PAPR_, 1), .0014)
POMAZ = dilek("S_mis_pom", lambda g: (miska_(g, 0, 0, .125, .075, BRSAL), g.ball((0, 0, .066), (.092, .092, .034), BRSAL, 2), [g.box((rj.uniform(-.06, .06), rj.uniform(-.06, .06), .096), (.012, .009, .007), (jm("mrkev", "#F08A2C"), OKUR, PETR)[i % 3], rz=rj.uniform(0, 90)) for i in range(12)]), .003)      # velká mísa, do které táta usne
CAK = Roj("S_cakance", 60, BRSAL, False)
novy(CAK.o)
TYC = dilek("S_tycinka", lambda g: g.cyl((0, 0, -.09), (0, 0, .09), .006, .006, TESTO2, 6), .0014)
HRNC = dilek("S_buben", lambda g: (rot(g, [(0, 0), (.125, 0), (.135, .02), (.135, .17), (.142, .178), (.0, .18)], [pv("bub", "#D8283C", .4), V_ZLA, pv("bub", "#D8283C", .4), V_ZLA, pv("bub_v", "#FFF1D8", .7, .14)], 16), [hvezda(g, .030, .012, .004, V_ZLU, T(.137 * math.cos(i * .785), .137 * math.sin(i * .785), .095) @ Rz(math.degrees(i * .785) + 90).to_4x4()) for i in range(8)]), .003)      # hrnec jako buben


if __name__ == "__main__":                                     # list rekvizit po skupinách
    argv = sys.argv[sys.argv.index("--") + 1:]
    sc.cycles.samples = 3
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1200, 900, 100
    os.makedirs(os.environ["POSTEL_OUT"], exist_ok=True)
    okoli(1.35)
    for co in argv:
        svetla(ROL["noc"], KLIC=190, KLIC2=40, VYPLN=50)
        scena((), (), bez=("O_",))
        kamera((0, -4.2, 1.15), (0, -2.0, .62), 30)
        P_ = lambda i, z=.35, n=5: T(-.72 + 1.44 * i / (n - 1), -2.2, z)
        if co == "1":
            for i, n in enumerate("JMKAH"):
                ukaz([dej(CEPY[n], P_(i, .72))])
            ukaz([dej(SEKTL, P_(0)), dej(SPUNT, P_(1, .55), zv(2)), dej(FLET[0], P_(1, .30)), dej(MLEKO, P_(2, .30)), *holub((.38, -2.2, .25), 25), dej(MADLO, P_(4, .45))])
        elif co == "2":
            for i, n in enumerate(("D", "K", "A")):
                ukaz([dej(VENEC[n], P_(i, .72), R4(0, 40))])
            ukaz([dej(KOKOS[0], P_(3, .74), zv(1.5)), dej(IBIS, P_(4, .75), zv(1.5)), dej(SUKNE["J"], P_(0, .50)), dej(SUKNE["K"], P_(1, .42)), dej(HULKY, P_(2, .30)), dej(SALEK, P_(3, .30), zv(1.6)), dej(HRNKY[0], P_(4, .30), zv(1.6))])
        elif co == "3":
            H_, X_ = delo(-.35, -1.9, -30, 28)
            ukaz(H_ + [dej(HELMA, T(.45, -2.2, .50)), dej(SOMBR, T(.45, -2.2, .95)), dej(MARAKA[0], T(.05, -2.3, .85), R4(0, 0, 20)), dej(MARAKA[1], T(.75, -2.3, .30), R4(0, 0, -20)), dej(HRNC, T(-.75, -2.4, .75))])
        elif co == "4":
            ukaz(budik(T(-.45, -2.2, .85), "6:59") + denver(T(.45, -2.2, .72)) + [dej(BALON, T(-.75, -2.2, .20)), dej(FRKNI, T(-.42, -2.3, .45), zv(2)), dej(KONFETKA, T(-.30, -2.3, .60), zv(2)), dej(POMAZ, T(.10, -2.2, .30)), dej(KOLENO, T(.6, -2.2, .25))])
            ukaz(FRK.set(T(-.15, -2.5, .55) @ R4(60), .55)), ukaz([dej(SVATO, T(0, -2.2, .95), Rx(75).to_4x4())])
        elif co == "5":
            for i, n in enumerate(IK):
                ukaz(ikona(n, (-.66 + .44 * i, -2.2, .85), .34))
            for i in (3, 2, 1):
                ukaz(cislice(i, (-.5 + .5 * (3 - i), -2.2, .32), .40))
        elif co == "6":
            kamera((0, -3.6, 2.2), (0, 1.0, .55), 44)
            scena((), (), bez=("O_",))
            h_ = hrby([(-.42, 1.0, .27, .55, .20), (.42, 1.0, .25, .5, .18), (-.42, .35, .20, .5, .13), (.42, .35, .2, .5, .12), (-.42, .08, .12, .10, .22), (.42, .08, .11, .10, .20)])
            ukaz([POSTEL, dej(POLST[0], T(-.42, 1.72, PTOP + .06)), dej(POLST[1], T(.42, 1.72, PTOP + .06)), PERINA.set(h_, 1.42), VYZD, dej(NOCS, T(1.25, 1.7, 0))])
        elif co == "7":
            kamera((0, -3.6, 2.0), (0, .4, .55), 52)
            scena((), (), bez=("O_",))
            ukaz([PLACHTA.set(1., [(0, .60, .92, .95), (-.85, .25, .98, .85)]), NEPOR])
        r.filepath = f"{os.environ['POSTEL_OUT']}/veci_{co}.png"
        bpy.ops.render.render(write_still=True)
