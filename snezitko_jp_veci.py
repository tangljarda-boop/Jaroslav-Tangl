"""
Rekvizity a zlozvyky filmu „Japonsko: 108 úderů a zlozvyky“: osm druhů příšerek, úklidové náčiní, stolek kotacu s miskami soba,
nekonečná nudle se starostmi, sněhový táta, lupa a vlna z chrámového zvonu.
Zkouška:  DIL=jp blender -b --factory-startup -P snezitko_jp_veci.py -- výstup.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_jp_svet import *          # noqa: E402,F403

zm = lambda n, h, rough=.55, metal=0., em=0.: D.sm("zl_" + n, h, rough, metal, em)
OKO, CERNA, LESK_, ZUB, JAZ, PUSA_ = zm("oko", "#FFFFFF", .3, em=.10), zm("cerna", "#17131C", .3), zm("lesk", "#FFFFFF", .3, em=.8), zm("zub", "#FFF8E8", .4, em=.08), zm("jazyk", "#F2647A", .5), zm("pusa", "#4A1024", .7)


# ============================================================================ stavebnice příšerek (stojí na zemi, koukají k −y)
def oko(g, x, y, z, r_, dolu=0., vicko=None, kolik=.5, stranou=0.):
    """Bulva se zorničkou a leskem; vicko = barva přivřeného víčka, kolik = jak moc zakrývá."""
    g.ball((x, y, z), (r_, r_ * .62, r_), OKO, 2)
    g.ball((x + stranou * r_ * .4, y - r_ * .50, z - dolu * r_ * .4), (r_ * .50, r_ * .20, r_ * .56), CERNA, 2).ball((x + stranou * r_ * .4 - r_ * .16, y - r_ * .70, z - dolu * r_ * .4 + r_ * .20), (r_ * .15, r_ * .07, r_ * .15), LESK_, 1)
    if vicko:
        for i in range(8):                                     # víčko = čepička koule nad řezem
            for j in range(3):
                a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8
                h0, h1 = (1 - 2 * kolik) + 2 * kolik * j / 3, (1 - 2 * kolik) + 2 * kolik * (j + 1) / 3
                f = lambda a, h: (x + r_ * 1.09 * math.sqrt(max(0, 1 - h * h)) * math.cos(a), y - r_ * .82 * math.sqrt(max(0, 1 - h * h)) * math.sin(a), z + r_ * 1.09 * h)
                g.poly([f(a0, h0), f(a0, h1), f(a1, h1), f(a1, h0)], vicko)
    return g


def noha(g, x, z0, m, bota, y=0., r_=.016):
    g.cyl((x, y, z0), (x * 1.05, y, .035), r_, r_, m, 6)
    return g.ball((x * 1.05, y - .022, .026), (.036, .056, .028), bota, 1).box((x * 1.05, y - .020, .006), (.070, .108, .012), OKO)


def pazka(g, a, b, m, ruk=None, r_=.014):
    c = (V(a) + V(b)) / 2 + V((0, 0, -.025))
    g.cyl(a, c, r_, r_, m, 6).cyl(c, b, r_, r_, m, 6).ball(c, (r_,) * 3, m, 1)
    return g.ball(b, (.032,) * 3, ruk or OKO, 1)


def zuby(g, sir, y, z, h, n, dolu=True, m=None):
    """Řada zubů; dolu = visí shora."""
    for i in range(n):
        x0, x1 = -sir / 2 + sir * i / n, -sir / 2 + sir * (i + 1) / n
        g.poly([(x0, y, z), (x1, y, z), ((x0 + x1) / 2, y - .004, z - h if dolu else z + h)][::1 if dolu else -1], m or ZUB)
    return g


ZLOZ = {}                                                      # druh → výška (pro posazení a tlačenici)


def lenoch():
    """Lenost: fialová koule v noční čepici, objímá ovladač."""
    A_, B_, C_ = zm("lenoch", "#9B66E8", .6, em=.06), zm("lenoch2", "#C9A6FF", .6, em=.06), zm("lenoch3", "#7442BE", .6)
    g = Obj("z_lenoch").ball((0, 0, .205), (.225, .195, .185), A_, 3).ball((0, -.050, .165), (.165, .160, .125), B_, 2)
    for s in (-1, 1):
        oko(g, s * .078, -.165, .290, .058, .5, C_, .62)
        g.ball((s * .105, -.075, .040), (.062, .095, .045), RUZ, 2).ball((s * .105, -.135, .078), (.030, .026, .026), BIL_, 1)      # papuče s bambulí
        g.cyl((s * .200, -.040, .215), (s * .150, -.200, .150), .034, .028, A_, 7).ball((s * .115, -.222, .138), (.036, .032, .032), A_, 1)
    g.ball((0, -.188, .198), (.036, .016, .026), PUSA_, 1).box((.012, -.203, .213), (.016, .008, .016), ZUB)
    g.box((0, -.232, .120), (.215, .030, .056), CERNA)
    for i in range(6):
        g.ball((-.085 + .034 * i, -.249, .120), (.010, .005, .010), (CEL, ZLU, OKO, OKO, TYR_, OKO)[i], 1)
    P = [(0, .010, .355), (.030, .020, .430), (.095, .025, .470), (.165, .020, .440)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        g.cyl(p, q, .125 - .045 * i, .125 - .045 * (i + 1), (MOD_, BIL_)[i % 2], 10)
    g.cyl((0, .010, .335), (0, .010, .368), .140, .136, BIL_, 12).ball((.185, .018, .418), (.036,) * 3, BIL_, 1)
    return g, .46


def mlsoun():
    """Mlsání: pruhovaný bonbon s věčně otevřenou pusou."""
    A_, B_, F_ = zm("mlsoun", "#FF4F7B", .25, em=.10), zm("mlsoun2", "#FFF3E6", .3, em=.08), zm("mlsoun3", "#FFC2D6", .3, em=.08)
    g, n, m, C, r_ = Obj("z_mlsoun"), 20, 9, V((0, 0, .330)), .175
    for i in range(n):
        for j in range(m):
            f = lambda a, b: C + V((r_ * math.sin(math.pi * b / m) * math.cos(2 * math.pi * (a + b * .55) / n), r_ * math.sin(math.pi * b / m) * math.sin(2 * math.pi * (a + b * .55) / n), r_ * math.cos(math.pi * b / m)))
            g.poly([f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)], (A_, B_)[i // 2 % 2])
    for s in (-1, 1):                                          # celofánové uši
        for i in range(8):
            a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
            p = lambda a, R, x, k_: C + V((s * x, R * math.cos(a) * (1 + k_), R * math.sin(a) * (1 + k_)))
            g.poly([p(a, .030, .160, 0), p(b, .030, .160, 0), p(b, .110, .285, .25 * (i % 2)), p(a, .110, .285, .25 * ((i + 1) % 2))][::s], (F_, A_)[i % 2])
        oko(g, s * .062, -.150, .395, .052, -.1)
        noha(g, s * .062, .180, CERNA, CEL)
        pazka(g, (s * .150, -.030, .270), (s * .235, -.120, .235), CERNA)
    g.poly([(.098 * math.cos(a), -.182 + .020 * abs(math.cos(a)), .298 + .066 * math.sin(a) * (1 if math.sin(a) < 0 else .30)) for a in (2 * math.pi * i / 14 for i in range(14))], PUSA_)
    zuby(g, .165, -.187, .312, .030, 7)
    return g.ball((.020, -.184, .258), (.040, .012, .022), JAZ, 1), .50


def mobil():
    """Koukání do mobilu: telefon s obličejem a odznakem 99+."""
    A_, S_, B_ = zm("mobil", "#2A2F45", .3, .2), zm("mobil2", "#4FD2FF", .3, em=1.25), zm("mobil3", "#FF3B46", .5, em=.5)
    g = Obj("z_mobil").box((0, 0, .350), (.255, .052, .420), A_)
    for s in (-1, 1):
        g.cyl((s * .1275, 0, .160), (s * .1275, 0, .540), .026, .026, A_, 8).ball((s * .1275, 0, .545), (.026,) * 3, A_, 1).ball((s * .1275, 0, .155), (.026,) * 3, A_, 1)
        g.ball((s * .055, -.034, .425), (.024, .006, .036), CERNA, 2).ball((s * .055 - .008, -.040, .440), (.008, .003, .010), LESK_, 1)
        noha(g, s * .065, .150, CERNA, MOD_)
    g.box((0, 0, .555), (.255, .052, .050), A_).box((0, 0, .145), (.255, .052, .050), A_)
    g.poly([(x, -.0275, z) for x, z in ((-.128, .165), (.128, .165), (.128, .535), (-.128, .535))], S_)
    g.poly([(.058 * math.cos(a), -.030, .335 + .050 * math.sin(a)) for a in (math.pi + math.pi * i / 9 for i in range(10))], CERNA)
    g.poly([(.030 * math.cos(a), -.032, .300 + .016 * math.sin(a)) for a in (2 * math.pi * i / 10 for i in range(10))], JAZ)
    for i in range(4):
        g.box((-.080 + .053 * i, -.029, .200), (.036, .003, .036), (B_, ZLU, TYR_, OKO)[i])
    g.cyl((.125, -.030, .560), (.125, -.055, .560), .062, .062, B_, 14)
    D.text(g, "99+", .052, T(.125, -.057, .560) @ R4(90, "X"), OKO)
    pazka(g, (-.140, 0, .330), (-.235, -.090, .400), CERNA), pazka(g, (.140, 0, .330), (.235, -.090, .270), CERNA)
    return g, .58


def certik():
    """Hádavost: červený čertík s růžky a křidélky."""
    A_, B_, C_ = zm("certik", "#F0432E", .5, em=.08), zm("certik2", "#FFB08A", .6), zm("certik3", "#8E1B22", .6)
    g = Obj("z_certik").ball((0, 0, .270), (.165, .145, .175), A_, 3).ball((0, -.055, .215), (.110, .105, .105), B_, 2)
    for s in (-1, 1):
        oko(g, s * .060, -.130, .335, .046, 0, A_, .34)
        g.box((s * .058, -.172, .394), (.090, .016, .020), CERNA, ry=s * 24)
        P = [(s * .085, 0, .405), (s * .125, -.005, .455), (s * .120, -.015, .510)]
        g.cyl(P[0], P[1], .034, .024, ZLT, 7).cyl(P[1], P[2], .024, .003, ZLT, 7)
        g.poly([(s * .100, .115, .330), (s * .310, .150, .450), (s * .285, .150, .350), (s * .330, .150, .300), (s * .250, .150, .270), (s * .240, .145, .205), (s * .120, .120, .230)][::s], C_)
        noha(g, s * .062, .130, A_, C_), pazka(g, (s * .145, -.030, .250), (s * .215, -.130, .310), A_, A_)
    g.poly([(.062 * math.cos(a), -.158, .252 + .030 * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))], PUSA_)
    zuby(g, .100, -.162, .254, .018, 4, False)
    P = [(0, .130, .170), (.060, .220, .130), (.150, .260, .190), (.190, .250, .290)]
    for p, q in zip(P, P[1:]):
        g.cyl(p, q, .014, .012, A_, 6)
    return g.poly([(.150, .250, .285), (.235, .250, .295), (.195, .250, .365)], C_).poly([(.195, .250, .365), (.235, .250, .295), (.150, .250, .285)], C_), .50


def snek():
    """Odkládání: šnek s budíkem místo ulity a cedulkou ZÍTRA."""
    A_, B_ = zm("snek", "#B7D94C", .5, em=.06), zm("snek2", "#87A82F", .6)
    g = Obj("z_snek").ball((0, .030, .050), (.085, .230, .055), A_, 2).ball((0, -.165, .110), (.070, .075, .105), A_, 2)
    for s in (-1, 1):
        g.cyl((s * .032, -.170, .190), (s * .060, -.180, .275), .013, .011, A_, 6), oko(g, s * .062, -.182, .300, .038, .2, B_, .45)
    g.ball((0, -.232, .105), (.034, .012, .014), PUSA_, 1)
    c = V((0, .070, .235))
    g.cyl(c - V((.060, 0, 0)), c + V((.060, 0, 0)), .155, .155, CEL, 20)
    for s in (-1, 1):
        g.poly([c + V((s * .0615, .130 * math.cos(a), .130 * math.sin(a))) for a in (2 * math.pi * i / 20 for i in range(20))][::s], OKO)
        for i in range(12):
            a = 2 * math.pi * i / 12
            g.box(c + V((s * .063, .108 * math.cos(a), .108 * math.sin(a))), (.003, .012, .012), CERNA)
        for a, l_, w_ in ((60, .062, .014), (150, .090, .010)):
            g.cyl(c + V((s * .066, 0, 0)), c + V((s * .066, l_ * math.cos(rad(a)), l_ * math.sin(rad(a)))), w_ / 2, w_ / 2, CERNA, 4)
        g.ball(c + V((0, s * .085, .165)), (.045, .045, .034), ZLT, 1)
    g.cyl((.105, -.130, .040), (.140, -.150, .420), .009, .009, DRE, 5)
    X = T(.140, -.165, .420) @ R4(-6, "Y")
    g.poly([X @ V((x, 0, z)) for x, z in ((-.140, -.052), (.140, -.052), (.140, .052), (-.140, .052))], BIL_).poly([X @ V((x, .008, z)) for x, z in ((-.140, .052), (.140, .052), (.140, -.052), (-.140, -.052))], BIL_)
    D.text(g, "ZÍTRA", .074, X @ T(0, -.004, 0) @ R4(90, "X"), CEL)
    return g, .47


def bramburek():
    """Přejídání: sáček brambůrků s čelistí nahoře."""
    A_, B_, C_ = zm("bram", "#FFB21E", .3, em=.10), zm("bram2", "#E2571E", .4, em=.06), zm("bram3", "#FFE08A", .6, em=.10)
    g, n = Obj("z_bramburek"), 5
    f = lambda i, z, y: (-.150 + .300 * i / n + (.012 * (-1) ** i if z > .1 else 0), y, z)
    for y, o in ((-1, 1), (1, -1)):
        for i in range(n):
            for z0, z1, d0, d1, m in ((.120, .200, .030, .085, B_), (.200, .400, .085, .085, A_), (.400, .480, .085, .070, B_)):
                g.poly([f(i, z0, y * d0), f(i + 1, z0, y * d0), f(i + 1, z1, y * d1), f(i, z1, y * d1)][::o], m)
    for s in (-1, 1):
        for z0, z1, d0, d1, m in ((.120, .200, .030, .085, B_), (.200, .400, .085, .085, A_), (.400, .480, .085, .070, B_)):
            x0, x1 = f(0 if s < 0 else n, z0, 0)[0], f(0 if s < 0 else n, z1, 0)[0]
            g.poly([(x0, d0, z0), (x0, -d0, z0), (x1, -d1, z1), (x1, d1, z1)][::-s], m)
        oko(g, s * .065, -.090, .330, .050, 0), noha(g, s * .070, .130, CERNA, ZLT), pazka(g, (s * .145, 0, .290), (s * .230, -.110, .260), CERNA)
    zuby(g, .300, -.068, .480, .034, 8, False), zuby(g, .300, .068, .480, .034, 8, False)
    g.poly([(.070 * math.cos(a), -.089, .245 + .034 * math.sin(a)) for a in (math.pi + math.pi * i / 8 for i in range(9))], PUSA_)
    q = random.Random(3)
    for i in range(7):
        c = V((q.uniform(-.095, .095), q.uniform(-.035, .035), .485 + q.uniform(0, .040)))
        g.ball(c, (.050, .012, .042), C_, 1)
    return g, .54


def klubko():
    """Kočičí zlozvyk: rozmotané klubko."""
    A_, B_ = zm("klubko", "#2BB8A8", .8, em=.05), zm("klubko2", "#1C8D84", .8)
    g, C = Obj("z_klubko").ball((0, 0, .235), (.160,) * 3, A_, 3), V((0, 0, .235))
    for i, (a, b) in enumerate(((20, 10), (75, 40), (130, -25), (160, 60), (50, -60), (100, 5))):
        Q = R4(a) @ R4(b, "X")
        for j in range(16):
            p = lambda k_: C + (Q @ V((.163 * math.cos(2 * math.pi * k_ / 16), .163 * math.sin(2 * math.pi * k_ / 16), .030 * (i % 3 - 1)))).to_3d()
            g.cyl(p(j), p(j + 1), .010, .010, (B_, A_)[i % 2], 4)
    for s in (-1, 1):
        oko(g, s * .058, -.148, .275, .046, 0), noha(g, s * .058, .100, CERNA, RUZ)
    g.ball((0, -.166, .200), (.026, .012, .020), PUSA_, 1)
    P = [(.110, .090, .130), (.190, .150, .030), (.260, .060, .014), (.330, .130, .014), (.400, .060, .014)]
    for p, q in zip(P, P[1:]):
        g.cyl(p, q, .010, .010, A_, 4)
    return g, .40


def ryba():
    """Kočičí zlozvyk: ukradená ryba."""
    A_, B_, C_ = zm("ryba", "#5B8DF0", .3, .2, .05), zm("ryba2", "#DCE9FF", .4, em=.06), zm("ryba3", "#F2A33A", .5)
    g = Obj("z_ryba").ball((0, 0, .300), (.105, .120, .185), A_, 3).ball((0, -.040, .270), (.085, .096, .150), B_, 2)
    for s in (-1, 1):
        oko(g, s * .050, -.095, .385, .044, 0)
        g.poly([(0, 0, .460), (s * .115, .010, .590), (s * .030, .005, .545)][::s], C_).poly([(s * .030, .005, .545), (s * .115, .010, .590), (0, 0, .460)][::s], C_)
        g.poly([(s * .095, 0, .330), (s * .205, .020, .270), (s * .180, .015, .220), (s * .098, 0, .260)][::s], C_).poly([(s * .098, 0, .260), (s * .180, .015, .220), (s * .205, .020, .270), (s * .095, 0, .330)][::s], C_)
        noha(g, s * .045, .140, C_, C_)
    g.ball((0, -.118, .320), (.034, .016, .022), RUZ, 1).ball((0, -.131, .320), (.020, .008, .010), PUSA_, 1)
    return g, .56


DRUHY = (lenoch, mlsoun, mobil, certik, snek, bramburek, klubko, ryba)
N_ZLO = 104                                                    # kolik jich vystřelí z Arnyho
for f_ in DRUHY:
    g_, ZLOZ[f_.__name__] = f_()
    kusy(f_.__name__, g_, N_ZLO // len(DRUHY), .006)
ZLO = [f"{f_.__name__}{i}" for i in range(N_ZLO // len(DRUHY)) for f_ in DRUHY]


def zlo(jm, kde, yaw=0, t=0., skok=.10, tempo=9., vel=1., faze=0., naklon=0., smrsk=1.):
    """Poskakující zlozvyk: při dopadu se zploští, ve vzduchu protáhne."""
    a = abs(math.sin(t * tempo / 2 + faze))
    s = (.80 + .32 * a if skok else 1 + .03 * math.sin(t * 5 + faze)) * smrsk
    return dej(jm, T(*kde) @ T(0, 0, skok * a) @ R4(yaw) @ R4(naklon + 5 * math.sin(t * tempo / 2 + faze), "Y") @ Matrix.Diagonal((vel / math.sqrt(s), vel / math.sqrt(s), vel * s, 1)))


# ============================================================================ lupa (skutečná čočka), drobnosti ze svetru a čísla
CIRA = bpy.data.materials.new("cocka")
CIRA.use_nodes = True
CIRA.node_tree.nodes.clear()
_o, _r = CIRA.node_tree.nodes.new("ShaderNodeOutputMaterial"), CIRA.node_tree.nodes.new("ShaderNodeBsdfRefraction")
_r.inputs["Roughness"].default_value, _r.inputs["IOR"].default_value = 0., 1.5
CIRA.node_tree.links.new(_r.outputs[0], _o.inputs[0])
R_LUP, KR_ = .070, .150                                        # poloměr skla a zakřivení (= ohnisko)
_z = lambda r_: math.sqrt(KR_ ** 2 - r_ ** 2) - math.sqrt(KR_ ** 2 - R_LUP ** 2)
_p = [(R_LUP * i / 10, -_z(R_LUP * i / 10)) for i in range(11)]
o_ = vec("cocka", rot(rot(Obj("cocka"), _p, CIRA, 48), [(a, -b) for a, b in _p[::-1]], CIRA, 48), 0, 0)
for p_ in o_.data.polygons:
    p_.use_smooth = True
o_.visible_shadow = False
g_ = rot(Obj("lupa"), [(R_LUP - .002, -.009), (R_LUP + .010, -.009), (R_LUP + .013, 0), (R_LUP + .010, .009), (R_LUP - .002, .009), (R_LUP - .002, -.009)], ZLA, 32)
g_.cyl((0, -R_LUP - .008, 0), (0, -R_LUP - .040, 0), .008, .008, ZLA, 8).cyl((0, -R_LUP - .038, 0), (0, -R_LUP - .165, 0), .013, .016, D.sm("jp_rukojet", "#6A2A1C", .3), 10).ball((0, -R_LUP - .168, 0), (.017, .017, .017), ZLA, 1)
vec("lupa", g_, 0, .0016)

g_ = Obj("ovladac").box((0, 0, 0), (.050, .160, .020), CRN)
for i_ in range(12):
    g_.box((-.014 + .014 * (i_ % 3), .052 - .026 * (i_ // 3), .011), (.009, .012, .004), (CEL, ZLU, TYR_, OKO)[(i_ * 5) % 4])
vec("ovladac", g_, .004, .002)
g_ = Obj("chipsy").box((0, 0, 0), (.150, .200, .050), ZLU).box((0, .092, 0), (.158, .022, .030), CEL).box((0, -.092, 0), (.158, .022, .030), CEL)
g_.ball((0, 0, .026), (.050, .050, .006), OKO, 1)
D.text(g_, "CHIPS", .034, T(0, -.055, .027), CEL)
for i_ in range(5):
    g_.ball((.030 * math.cos(i_ * 1.3), .012 * i_ - .016, .032), (.020, .015, .005), zm("bram3", "#FFE08A"), 1)
vec("chipsy", g_, .006, .002)
g_ = Obj("ponozka")
P_ = [(0, .100, 0), (0, .020, 0), (0, -.030, .004), (.030, -.060, .004), (.080, -.066, .002)]
for i_, (a_, b_) in enumerate(zip(P_, P_[1:])):
    g_.cyl(a_, b_, .032, .030, (TYR_, BIL_)[i_ % 2], 9).ball(b_, (.030,) * 3, (TYR_, CEL)[i_ >= 2], 1)
vec("ponozka", g_.cyl((0, .100, 0), (0, .122, 0), .034, .034, CEL, 9).ball((.040, -.052, .026), (.013, .013, .006), zm("dira", "#E8B08A"), 1), 0, .002)
g_ = Obj("cokolada").box((0, -.030, 0), (.090, .110, .018), CEL).box((0, .040, 0), (.080, .070, .014), zm("coko", "#6B3A22", .4))
for i_ in range(6):
    g_.box((-.025 + .025 * (i_ % 3), .026 + .028 * (i_ // 3), .008), (.020, .022, .008), zm("coko2", "#84492B", .4))
vec("cokolada", g_.box((0, .010, .002), (.092, .020, .020), PLE), .002, .002)
g_ = Obj("ovl_hry").box((0, 0, 0), (.120, .060, .030), D.sm("jp_hra", "#F2F4FA", .4))
for s_ in (-1, 1):
    g_.ball((s_ * .062, -.014, -.002), (.032, .042, .019), D.sm("jp_hra", "#F2F4FA", .4), 2).cyl((s_ * .032, -.012, .014), (s_ * .032, -.012, .028), .011, .013, CRN, 9)
for i_, m_ in enumerate((CEL, ZLU, TYR_, MOD_)):
    g_.ball((.062 + .013 * math.cos(i_ * math.pi / 2), .010 + .013 * math.sin(i_ * math.pi / 2), .018), (.0055,) * 3, m_, 1)
vec("ovl_hry", g_, 0, .002)
SVET_CIS = ma("cislo", "#FFC21E", .4, em=1.0)
for i_ in range(5):                                            # vyskakovací čísla
    g_ = Obj(f"cislo{i_}")
    for y_ in (0, .022):
        D.text(g_, str(i_ + 1), .20, T(0, y_, 0) @ R4(90, "X"), SVET_CIS)
    vec(f"cislo{i_ + 1}", g_, 0, .008)

# ============================================================================ sněhový táta
g_, q_ = Obj("kupa"), random.Random(4)
P_ = [(.72, 0), (.70, .16), (.62, .42), (.56, .66), (.50, .90), (.44, 1.10), (.36, 1.28), (.25, 1.42), (.13, 1.50)]
f_ = lambda i, j: (lambda r_: (r_ * math.cos(2 * math.pi * i / 16), r_ * .86 * math.sin(2 * math.pi * i / 16), P_[j][1] + .03 * math.sin(i * 2.1 + j)))(P_[j][0] * (1 + .06 * math.sin(i * 1.7 + j * 1.1) + .035 * math.sin(i * 3.1 - j)))
for j_ in range(len(P_) - 1):
    for i_ in range(16):
        g_.poly([f_(i_, j_), f_(i_ + 1, j_), f_(i_ + 1, j_ + 1), f_(i_, j_ + 1)], SNE[(i_ + 2 * j_) % 5 == 0])
for i_ in range(12):
    a_ = 2 * math.pi * i_ / 12
    g_.ball((.78 * math.cos(a_), .68 * math.sin(a_), .04), (q_.uniform(.12, .24), q_.uniform(.12, .22), q_.uniform(.07, .13)), SNE[0], 1)
vec("kupa", g_, 0, 0)
g_ = Obj("cep_snehu").ball((0, .010, .010), (.165, .178, .105), SNE[0], 2).ball((.030, .020, .100), (.105, .110, .065), SNE[0], 2).ball((-.120, -.040, -.035), (.050, .070, .050), SNE[0], 1).ball((.125, -.020, -.040), (.048, .080, .055), SNE[0], 1)
vec("cep_snehu", g_, 0, 0)
g_, MRK_ = Obj("mrkev"), D.sm("jp_mrkev", "#FF8A2A", .5, em=.08)
for i_ in range(5):
    g_.cyl((0, -.036 * i_, 0), (0, -.036 * (i_ + 1), 0), .027 - .0052 * i_, .027 - .0052 * (i_ + 1) + .0012 * (i_ < 4), MRK_, 9)
for i_ in range(5):
    g_.cyl((0, 0, 0), (.022 * math.cos(i_ * 1.26), .070, .022 * math.sin(i_ * 1.26)), .005, .003, BAM2, 4)
vec("mrkev", g_, 0, .0018)

# ============================================================================ velký úklid
g_ = Obj("hataki").cyl((0, 0, -.14), (0, 0, .42), .010, .009, BAM, 7)      # prachovka z proužků látky
for i_ in range(16):
    a_ = 2 * math.pi * i_ / 16
    e_, s_ = V((math.cos(a_), math.sin(a_), 0)), V((-math.sin(a_), math.cos(a_), 0)) * .017
    P_ = [V((0, 0, .415)) + e_ * .008, V((0, 0, .47 + .02 * (i_ % 3))) + e_ * .060, V((0, 0, .44)) + e_ * .125, V((0, 0, .345 - .03 * (i_ % 2))) + e_ * .165]
    for a_, b_ in zip(P_, P_[1:]):
        g_.poly([a_ - s_, a_ + s_, b_ + s_, b_ - s_], (BIL_, CRV, IND, ZLT)[i_ % 4]), g_.poly([b_ - s_, b_ + s_, a_ + s_, a_ - s_], (BIL_, CRV, IND, ZLT)[i_ % 4])
vec("hataki", g_.ball((0, 0, .425), (.016,) * 3, CRV, 1), 0, .002)
g_, q_ = Obj("koste").cyl((0, 0, .34), (0, 0, 1.42), .016, .014, BAM, 8), random.Random(2)      # bambusové koště
for z_ in (.62, .95, 1.25):
    g_.cyl((0, 0, z_ - .006), (0, 0, z_ + .006), .019, .019, BAM2, 8)
for i_ in range(34):
    a_, r_ = q_.uniform(0, 6.28), q_.uniform(.02, .16)
    g_.cyl((.012 * math.cos(a_), .012 * math.sin(a_), .44), (r_ * math.cos(a_), r_ * .7 * math.sin(a_), q_.uniform(0, .05)), .006, .003, (KMN, DRE2)[i_ % 2], 4)
for z_ in (.36, .41):
    g_.cyl((0, 0, z_ - .010), (0, 0, z_ + .010), .034, .034, LANO, 9)
vec("koste", g_, 0, .002)
for i_ in range(4):                                            # hadry na leštění verandy
    g_ = Obj(f"hadr{i_}")
    for a_ in range(6):
        for b_ in range(4):
            f_ = lambda a, b: (-.17 + .34 * a / 6, -.11 + .22 * b / 4, .014 + .012 * math.sin(a * 1.9 + b * 1.3 + i_))
            g_.poly([f_(a_, b_), f_(a_ + 1, b_), f_(a_ + 1, b_ + 1), f_(a_, b_ + 1)], IND if a_ in (1, 4) else BIL_)
    vec(f"hadr{i_}", g_, 0, .002)
g_ = rot(Obj("vedro"), [(0, .02), (.115, .02), (.140, .24), (.128, .24), (.110, .05)], DRE, 14)
for z_ in (.06, .20):
    r_ = .115 + .025 * (z_ - .02) / .22 + .003
    g_ = rot(g_, [(r_, z_ - .010), (r_ + .004, z_), (r_, z_ + .010)], ZLT, 14)
g_ = rot(g_, [(.124, .19), (0, .19)], LED, 14)
for i_ in range(10):
    a_, b_ = math.pi * i_ / 10, math.pi * (i_ + 1) / 10
    g_.cyl((.136 * math.cos(a_), 0, .23 + .15 * math.sin(a_)), (.136 * math.cos(b_), 0, .23 + .15 * math.sin(b_)), .007, .007, LANO, 5)
vec("vedro", g_, 0, .002)
g_ = Obj("limec_papir")                                        # potrhaný papír kolem krku
for i_ in range(18):
    a_, b_ = 2 * math.pi * i_ / 18, 2 * math.pi * (i_ + 1) / 18
    r0_, r1_, z_ = .105, .19 + .05 * ((i_ * 7) % 3), .02 + .05 * ((i_ * 5) % 3 - 1)
    g_.poly([(r0_ * math.cos(a_), r0_ * math.sin(a_), 0), (r0_ * math.cos(b_), r0_ * math.sin(b_), 0), (r1_ * math.cos((a_ + b_) / 2), r1_ * math.sin((a_ + b_) / 2), z_)], PAP2)
    g_.poly([(r1_ * math.cos((a_ + b_) / 2), r1_ * math.sin((a_ + b_) / 2), z_ - .003), (r0_ * math.cos(b_), r0_ * math.sin(b_), -.003), (r0_ * math.cos(a_), r0_ * math.sin(a_), -.003)], PAP2)
vec("limec_papir", g_, 0, 0)
PAPIR = Konfety("cary_papiru", 170, .040, (PAP2, BIL_, DRE2, PAP2, BIL_), 12)      # rozprsklá papírová stěna

# ============================================================================ stolek kotacu a nudle soba
DEK, DEK2, VYV = D.sm("jp_deka", "#C2362B", .9), D.sm("jp_deka2", "#F0D9A6", .9), D.sm("jp_vyvar", "#7A3F1C", .12)
NUD, NUD2 = D.sm("jp_nudle", "#D8B98C", .45, em=.10), D.sm("jp_nudle2", "#B99468", .5, em=.06)
g_, n_ = Obj("kotacu"), 8
f_ = lambda st, u, j: (lambda e, w_, z: (R4(90 * st) @ V((e * u, -e * (1 + .035 * math.cos(u * 9) * (j > 1)), z))).to_3d())(*((.60, 0, .420), (.665, 0, .395), (.735, 0, .22), (.86, 0, .055), (.98, 0, .012))[j])
for st_ in range(4):
    for i_ in range(n_):
        for j_ in range(4):
            a_, b_ = -1 + 2 * i_ / n_, -1 + 2 * (i_ + 1) / n_
            g_.poly([f_(st_, a_, j_ + 1), f_(st_, b_, j_ + 1), f_(st_, b_, j_), f_(st_, a_, j_)], (DEK, DEK2, IND)[2 if j_ == 3 else (i_ + j_) % 4 == 1])
g_.box((0, 0, .440), (1.24, 1.24, .045), LAK).box((0, 0, .4635), (1.12, 1.12, .004), DRE)
vec("kotacu", g_, 0, .004)
g_ = rot(Obj("kosik"), [(0, .01), (.110, .01), (.140, .065), (.132, .065), (.105, .02)], LANO, 14)      # mandarinky k topnému stolku patří
for i_, (x_, y_, z_) in enumerate(((-.05, -.03, .060), (.05, -.035, .060), (0, .055, .060), (0, -.004, .125))):
    g_.ball((x_, y_, z_), (.052, .052, .045), MRK_, 2).ball((x_, y_, z_ + .044), (.010, .010, .006), BAM2, 1)
vec("kosik", g_, 0, .002)
g_ = rot(Obj("konvice"), [(0, 0), (.060, 0), (.085, .035), (.082, .075), (.050, .100), (.018, .104), (.014, .118), (0, .120)], TMA, 16)
g_.cyl((.075, 0, .050), (.135, 0, .095), .018, .010, TMA, 7)
for i_ in range(8):
    a_, b_ = math.pi * i_ / 8, math.pi * (i_ + 1) / 8
    g_.cyl((.075 * math.cos(a_), 0, .085 + .095 * math.sin(a_)), (.075 * math.cos(b_), 0, .085 + .095 * math.sin(b_)), .006, .006, LANO, 5)
vec("konvice", g_, 0, .002)


def soba(jm):
    """Miska pohankových nudlí: lak zvenku černý, uvnitř červený, vývar, naruto, cibulka a kreveta."""
    g, q = rot(Obj(jm), [(0, 0), (.055, 0), (.055, .014), (.075, .022), (.108, .060), (.118, .098), (.112, .098)], TMA, 18), random.Random(7)
    g = rot(g, [(.112, .098), (.100, .058), (.070, .026), (0, .024)], CRV2, 18)
    g = rot(g, [(.1085, .082), (0, .082)], VYV, 18)
    for i in range(11):                                        # smotané nudle
        a0, R, r_ = q.uniform(0, 6.28), q.uniform(.030, .080), .0055
        P = [V((R * math.cos(a0 + j * .42) * (1 - .02 * j), R * math.sin(a0 + j * .42) * (1 - .02 * j), .083 + .006 * math.sin(j * 1.1 + i) + .0015 * (i % 4))) for j in range(9)]
        for a, b in zip(P, P[1:]):
            g.cyl(a, b, r_, r_, (NUD, NUD2)[i % 3 == 0], 5)
    c = V((.045, -.040, .100))                                 # naruto se spirálou
    g.cyl(c, c + V((0, 0, .012)), .030, .030, BIL_, 12)
    for j in range(12):
        f = lambda k_: c + V(((.004 + .0018 * k_) * math.cos(k_ * .8), (.004 + .0018 * k_) * math.sin(k_ * .8), .0135))
        g.cyl(f(j), f(j + 1), .0028, .0028, RUZ, 4)
    for i in range(9):
        a, R = q.uniform(2, 5), q.uniform(.02, .08)
        g.cyl((R * math.cos(a), R * math.sin(a), .092), (R * math.cos(a), R * math.sin(a), .099), .009, .009, BAM, 7)
    for j in range(5):                                         # smažená kreveta
        a = .4 + j * .42
        g.ball((-.040 + .046 * math.cos(a), .020 + .046 * math.sin(a), .104), (.018 - .001 * j, .018 - .001 * j, .015), (ZLT, MRK_)[j % 2], 1)
    g.poly([(-.062, .058, .106), (-.092, .076, .112), (-.080, .092, .112)], CEL)
    return g


for n_ in "JMKA":
    vec("soba" + n_, soba("soba" + n_), 0, .002)
for n_ in "JMK":                                               # hůlky: pár sevřený u špiček, počátek = místo, kde se drží
    vec("hulky" + n_, Obj("hulky" + n_).cyl((-.004, .09, .006), (-.0015, -.16, 0), .0050, .0030, LAK, 6).cyl((.010, .09, .006), (.0020, -.16, 0), .0050, .0030, LAK, 6).cyl((-.004, .092, .006), (-.0038, .075, .0055), .0056, .0056, ZLT, 6).cyl((.010, .092, .006), (.0098, .075, .0055), .0056, .0056, ZLT, 6), 0, .0012)
for i_ in range(4):
    vec(f"polstar{i_}", Obj(f"polstar{i_}").ball((0, 0, .035), (.30, .30, .050), (IND, DEK, IND, DEK)[i_], 2).ball((0, 0, .082), (.020, .020, .008), ZLT, 1), 0, .003)


class Nudle:
    """Nekonečná nudle: trubička podle bodů; tl = poloměr."""
    def __init__(self, jm, n, m, bok=6):
        self.n, self.bok = n, bok
        F = [(i * bok + j, i * bok + (j + 1) % bok, (i + 1) * bok + (j + 1) % bok, (i + 1) * bok + j) for i in range(n - 1) for j in range(bok)]
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (n * bok), [], F)
        self.me.materials.append(m)
        self.o = bpy.data.objects.new("V_" + jm, self.me)
        sc.collection.objects.link(self.o)
        VECI[jm] = self.o
        do_svetla(self.o)

    def set(self, P, tl=.010):
        P = np.asarray([tuple(p) for p in P], float)
        u = np.linspace(0, len(P) - 1, self.n)
        P = np.stack([np.interp(u, np.arange(len(P)), P[:, i]) for i in range(3)], 1)
        e = np.gradient(P, axis=0)
        e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        s = np.cross(e, np.array([.12, .31, .94]))
        s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
        h = np.cross(s, e)
        a = 2 * np.pi * np.arange(self.bok) / self.bok
        r_ = np.full(self.n, tl) if np.isscalar(tl) else np.interp(np.linspace(0, 1, self.n), np.linspace(0, 1, len(tl)), tl)
        X = P[:, None] + r_[:, None, None] * (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * h[:, None])
        self.me.vertices.foreach_set("co", X.ravel()), self.me.update()
        self.o.hide_render = False
        return P


def krivka(P, n):
    """Hladká křivka přes zadané body."""
    P = [V(p) for p in P]
    Q = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
    out = []
    for j in range(n):
        u = j / (n - 1) * (len(P) - 1)
        i = min(int(u), len(P) - 2)
        s = u - i
        a, b, c, d = Q[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return out


NUDLE, NUDLE2 = Nudle("nudle", 260, NUD, 7), Nudle("nudle2", 90, NUD, 7)
STAROSTI = ("ÚČTY", "PONDĚLÍ", "ŠÉF", "DIETA", "HÁDKY")
for i_, tx_ in enumerate(STAROSTI):                            # papírky se starostmi, visí na nudli za očka (počátek = nudle)
    g_ = Obj(f"starost{i_}")
    for y_, o_ in ((-.004, 1), (.004, -1)):
        g_.poly([(x_, y_, z_) for x_, z_ in ((-.29, -.42), (.29, -.42), (.29, -.12), (-.29, -.12))][::o_], BIL_)
        g_.poly([(x_, y_ * 1.3, z_) for x_, z_ in ((-.29, -.145), (.29, -.145), (.29, -.12), (-.29, -.12))][::o_], CRV)
    D.text(g_, tx_, .150 if len(tx_) < 6 else .122, T(0, -.009, -.28) @ R4(90, "X"), TMA)
    for s_ in (-1, 1):
        g_.cyl((s_ * .20, 0, -.12), (s_ * .13, 0, .01), .006, .006, CRV, 4)
    vec(f"starost{i_}", g_, 0, .004)
PARA_M = bpy.data.materials.new("jp_para")                     # pára nad miskami
PARA_M.use_nodes = True
_n = PARA_M.node_tree
_n.nodes.clear()
_o, _x, _t, _e, _w = (_n.nodes.new("ShaderNode" + t) for t in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight"))
_m = _n.nodes.new("ShaderNodeMapRange")
_m.inputs[1].default_value, _m.inputs[2].default_value, _m.inputs[3].default_value, _m.inputs[4].default_value = .02, .75, .17, 0.
_e.inputs[0].default_value, _e.inputs[1].default_value = srgb("#FFF1DC"), .85
_n.links.new(_w.outputs["Facing"], _m.inputs[0]), _n.links.new(_m.outputs[0], _x.inputs[0]), _n.links.new(_t.outputs[0], _x.inputs[1]), _n.links.new(_e.outputs[0], _x.inputs[2]), _n.links.new(_x.outputs[0], _o.inputs[0])
kusy("para", Obj("para").ball((0, 0, 0), (1, 1, 1), PARA_M, 2), 18, 0)
for i_ in range(18):
    VECI[f"para{i_}"].visible_shadow = False
    for p_ in VECI[f"para{i_}"].data.polygons:
        p_.use_smooth = True


def para(t, kde, i0=0, n=4, vel=.05, h=.42):
    """Pára z misky: obláčky stoupají, rostou a mizí."""
    for i in range(n):
        u = (t * .55 + i / n + .13 * i0) % 1
        s = vel * (.45 + 1.1 * u) * min(1, 5 * u) * min(1, 3 * (1 - u))
        c = V(kde) + V((.035 * math.sin(6 * u + i * 2 + i0), .02 * math.sin(5 * u + i), h * u))
        dej(f"para{i0 + i}", T(*c) @ Matrix.Diagonal((s, s, s * 1.7, 1)), s > .002)


# ============================================================================ zvon: vlna, okvětní lístky
def _vlna(jm, barva, sila):
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    o, x, t_, e, w_, p = (n.nodes.new("ShaderNode" + q) for q in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight", "Math"))
    p.operation, p.inputs[1].default_value = "POWER", 5.
    s = n.nodes.new("ShaderNodeMath")
    s.operation, s.name = "MULTIPLY", "sila"
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(barva), sila
    n.links.new(w_.outputs["Facing"], p.inputs[0]), n.links.new(p.outputs[0], s.inputs[0]), n.links.new(s.outputs[0], x.inputs[0]), n.links.new(t_.outputs[0], x.inputs[1]), n.links.new(e.outputs[0], x.inputs[2]), n.links.new(x.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    g = vec(jm, Obj(jm).ball((0, 0, 0), (1, 1, 1), m, 4), 0, 0)
    for q in g.data.polygons:
        q.use_smooth = True
    g.visible_shadow = g.visible_diffuse = g.visible_glossy = False
    return s


VLNY = {"vlna": _vlna("vlna", "#DCEBFF", 1.6), "vlna_z": _vlna("vlna_z", "#FFC84A", 4.5)}
V_ZVON = V((XZ, YZ - R_ZV, UDERNA))


def vlna(t, t0, jm="vlna", rychlost=11., dol=1.1, sila=.85):
    """Rázová vlna od zvonu; vrací její poloměr."""
    u = t - t0
    R = .4 + rychlost * max(0, u)
    VLNY[jm].inputs[1].default_value = sila * max(0, 1 - max(0, u) / dol) ** 1.2
    dej(jm, T(*V_ZVON) @ Z4(R), 0 <= u < dol)
    return R if u >= 0 else 0.


OKVET = Konfety("okvet", 260, .030, (zm("okv", "#FFC4D6", .7, em=.35), zm("okv2", "#FFFFFF", .7, em=.30), zm("okv3", "#FFD873", .5, em=1.1)), 21)      # švestkové květy a zlaté jiskry

# obojek s rolničkou pro Arnyho
g_ = Obj("obojek")
for i_ in range(16):
    a_, b_ = 2 * math.pi * i_ / 16, 2 * math.pi * (i_ + 1) / 16
    f_ = lambda a: V((.073 * math.cos(a), .066 * math.sin(a), 0))
    g_.cyl(f_(a_), f_(b_), .0095, .0095, (CRV, BIL_)[i_ % 2], 6)
g_.ball((0, -.084, -.018), (.0215,) * 3, ZLT, 2).box((0, -.104, -.022), (.022, .004, .005), TMA)
vec("obojek", g_, 0, .0016)
OBOJ_KDE, OBOJ_R = (0, -.106, .288), R4(14, "X")


def obojek(vel=1.):
    dej("obojek", na_kocce(OBOJ_KDE, OBOJ_R @ Z4(vel), "krk2"))


if __name__ == "__main__" and "--" in sys.argv:
    vyst_, co_ = sys.argv[sys.argv.index("--") + 1:][:2]
    jp(5., (), (0, -8, 1.4))
    if co_ == "zlo":
        for i, f in enumerate(DRUHY):
            zlo(f.__name__ + "0", (-4.78 + .66 * (i % 2), -8.2, .02 + .68 * (3 - i // 2)), 0, 0, 0)
        kamera((-4.45, -12.2, 1.42), (-4.45, -8, 1.34), 40), svetla(1.8, 1.4)
    elif co_ == "uklid":
        X = lambda i, z=0.: T(-5.4 + .42 * i, -8.2, z + .02)
        dej("hataki", X(0, .3) @ R4(20, "Y")), dej("koste", X(1.2)), dej("hadr0", X(2.2)), dej("vedro", X(3.2)), dej("kupa", X(5.6)), dej("cep_snehu", X(5.6, 1.7)), dej("mrkev", X(3.4, .8) @ R4(50))
        for i, n in enumerate(("ovladac", "chipsy", "ponozka", "cokolada", "ovl_hry", "cislo1", "cislo3")):
            dej(n, X(.2 + .75 * i, 1.55) @ R4(60 if i < 5 else 0, "X") @ Z4(1.6 if i < 5 else 1.))
        arny(5., (-4.4, -8.6, .02), 20), obojek()
        kamera((-4.45, -10.2, .62), (-4.45, -8, .40), 36), svetla(1.8, 1.4)
    else:
        dej("kotacu", T(-4.4, -8.0, .02)), dej("kosik", T(-4.4, -7.9, .50)), dej("konvice", T(-4.05, -7.75, .50))
        for i, n in enumerate("JMKA"):
            dej("soba" + n, T(-4.85 + .30 * i, -8.35, .49) @ Z4(1.2)), para(5., (-4.85 + .30 * i, -8.35, .60), 4 * i, 4)
        dej("hulkyM", T(-4.55, -8.45, .72) @ R4(20, "X")), dej("polstar0", T(-5.7, -8.2, .02))
        P = krivka([(-5.6, -8.0, 1.1), (-5.0, -7.6, 1.5), (-4.2, -8.2, 1.25), (-3.4, -7.6, 1.5)], 60)
        NUDLE.set(P, .012)
        for i in range(3):
            p = P[12 + 16 * i]
            dej(f"starost{i}", T(*p) @ Z4(.8))
        kamera((-4.4, -11.0, 1.35), (-4.4, -8, .82), 42), svetla(1.8, 1.4)
    r.resolution_percentage, sc.cycles.samples = 60, 8
    r.filepath = vyst_
    bpy.ops.render.render(write_still=True)
