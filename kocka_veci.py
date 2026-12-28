"""Rekvizity k „Výchově kočky“: skleničky a střepy, dózy, psí uši, knihy, krabice, seznam pravidel, řízky, konev, zvonek, vlna, koruna, trhaný závěs.
Zkouška: blender -b --factory-startup -P kocka_veci.py -- výstup.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kocka_svet import *          # noqa: E402,F403

VECI = {}
np_r = lambda s: np.random.default_rng(s)


def vec(jm, g, bevel=0, obr=.004, seg=1):
    """Hotová rekvizita: počátek = místo, za které se drží nebo na kterém stojí; svítí na ni i světla herců."""
    o = g if isinstance(g, bpy.types.Object) else g.done(bevel)
    if bevel and seg > 1:
        o.modifiers["Hrany"].segments = seg
    if obr:
        obrys(o, obr)
    o.name = "V_" + jm
    VECI[jm] = o
    do_svetla(o)
    return o


# ============================================================================ sklo, střepy
SK_T, SK_J, VODA = ma("sklo_tyrkys", "#4FC3C9", .10, em=.10), ma("sklo_jantar", "#F2A03C", .10, em=.10), ma("voda", "#D9F3FA", .08, em=.25)
STREP = [ma("strep_t", "#9BE6E8", .2, em=.35), ma("strep_j", "#FFC67A", .2, em=.35), ma("strep_v", "#FBF8F0", .3, em=.2)]
for jm_, m_ in (("sklenice0", SK_T), ("sklenice1", SK_J), ("sklenice2", SK_T)):
    vec(jm_, rot(Obj(jm_), [(0, 0), (.032, 0), (.040, .125), (.036, .125), (.030, .012), (0, .012)], m_, 12).cyl((0, 0, .012), (0, 0, .085), .029, .034, VODA, 12), 0, .003)
g_ = rot(Obj("Vaza"), [(0, 0), (.036, 0), (.052, .045), (.044, .095), (.022, .130), (.030, .150), (.022, .150), (.016, .128), (0, .12)], BIL, 14)
for i_, (a_, m_) in enumerate(((-14, CER), (6, ZLU), (22, CER))):
    d_ = Ry(a_) @ Rx(-6 + 8 * i_) @ V((0, 0, 1))
    c_ = V((0, 0, .13)) + d_ * (.15 + .02 * i_)
    g_.cyl((0, 0, .12), c_, .004, .004, STO, 5).ball(c_, (.014, .014, .014), ZLU2, 1)
    for j_ in range(6):
        q_ = d_.to_track_quat("Z", "Y").to_matrix() @ V((math.cos(j_ * 1.047), math.sin(j_ * 1.047), .15)) * .024
        g_.ball(c_ + q_, (.013, .013, .007), m_, 1)
vec("vaza", g_, 0, .003)


class Rozprsk:
    """Výbuch střípků, kapek nebo lístků: vyletí, jednou odskočí a zůstanou ležet."""
    def __init__(self, jm, n, m, seme=1, vel=(.006, .016)):
        self.v, self.B, self.vel = Vlocky(n, m), np_r(seme).random((n, 6)), vel
        self.o = sc.collection.objects["Vlocky"]
        self.o.name, self.o.visible_shadow = "V_" + jm, True
        VECI[jm] = self.o
        do_svetla(self.o)

    def set(self, t, t0, c, sila=1.6, nahoru=2.2, zem=0.):
        B, u = self.B, t - t0
        if u < 0:
            return self.v.set(np.zeros((len(B), 3)) - 50, np.zeros(len(B)))
        a, vr = B[:, 0] * 2 * np.pi, sila * (.25 + .75 * B[:, 1])
        vz, z0 = nahoru * (.35 + .65 * B[:, 2]), max(0., c[2] - zem)
        T1 = (vz + np.sqrt(vz ** 2 + 2 * 9.81 * z0)) / 9.81
        v2 = .28 * (9.81 * T1 - vz)
        T2 = 2 * v2 / 9.81
        u1, u2 = np.minimum(u, T1), np.clip(u - T1, 0, T2)
        d = vr * (u1 + .45 * u2)
        z = np.where(u < T1, z0 + vz * u - 4.905 * u * u, np.maximum(0, v2 * u2 - 4.905 * u2 ** 2))
        r_ = self.vel[0] + (self.vel[1] - self.vel[0]) * B[:, 3]
        self.v.set(np.stack([c[0] + d * np.cos(a), c[1] + d * np.sin(a), zem + z + r_ * .6], 1), r_)


STR = [Rozprsk(f"strepy{i}", 34, STREP[i], i + 2) for i in range(3)]
KAPKY = Rozprsk("kapky", 40, VODA, 8, (.005, .011))

# ============================================================================ dózy na lince (ocas = žraločí ploutev)
g_ = Obj("Dozy")
for i_, m_ in enumerate((CER, KRE, ZLU, MAT, TER)):
    x_, h_ = -.30 + .15 * i_, (.27, .30, .27, .30, .27)[i_]
    g_.cyl((x_, 0, 0), (x_, 0, h_), .066, .066, m_, 14).cyl((x_, 0, h_), (x_, 0, h_ + .022), .069, .066, BIL if m_ is not KRE else CER, 14).ball((x_, 0, h_ + .034), (.017,) * 3, MOS, 1).box((x_, -.0655, h_ * .52), (.098, .006, .072), BIL if m_ is not KRE else ZLU)
DOZY = vec("dozy", g_, .003, .004)
for i_, t_ in enumerate(("MOUKA", "CUKR", "RÝŽE", "KÁVA", "ČAJ")):
    VECI[f"dozy_t{i_}"] = napis(f"V_dozy_t{i_}", t_, .026, (-.30 + .15 * i_, -.0695, (.27, .30, .27, .30, .27)[i_] * .52), CRN, parent=DOZY)

# ============================================================================ míček, psí uši, knihy
vec("micek", Obj("Micek").ball((0, 0, 0), (.055,) * 3, CER, 2).cyl((0, 0, -.007), (0, 0, .007), .0565, .0565, BIL, 16), 0, .004)
PSI1, PSI2 = ma("psi_ucho", "#C98A4B", .95, tex=(60, .1, .5)), ma("psi_ucho2", "#F1C9B0", .9)
vec("celenka", hadice(Obj("Celenka"), oblouk_b((0, 0, 0), .098, .100, 0, 180, 12), .009, CER, 7), 0, .003)


def psi_ucho(jm, sg):
    """Svěšené psí ucho; počátek = závěs na čelence."""
    g = Obj(jm)
    B_ = [(.000, .012), (.060, .020), (.098, -.045), (.105, -.125), (.072, -.185), (.034, -.170), (.006, -.090)]
    for y, sg2 in ((-.014, 1), (.014, -1)):
        pts = [(sg * x, y * (1 if j else .4), z) for j, (x, z) in enumerate(B_)]
        g.poly(pts if sg * sg2 > 0 else pts[::-1], PSI1)
    for j in range(len(B_)):
        a, b = B_[j], B_[(j + 1) % len(B_)]
        ya, yb = (.014 if j else .0056), (.014 if (j + 1) % len(B_) else .0056)
        q = [(sg * a[0], -ya, a[1]), (sg * a[0], ya, a[1]), (sg * b[0], yb, b[1]), (sg * b[0], -yb, b[1])]
        g.poly(q if sg > 0 else q[::-1], PSI1)
    g.poly([(sg * x, -.0150, z) for x, z in ((.030, -.030), (.068, -.040), (.082, -.115), (.062, -.160), (.038, -.145))][::sg], PSI2)
    return vec(jm, g, 0, .003)


g_ = Obj("Obojek")                                             # obojek se známkou REX
hadice(g_, [(.088 * math.cos(rad(a)), .080 * math.sin(rad(a)), 0) for a in range(0, 361, 24)], .010, CER, 7)
g_.cyl((0, -.088, -.010), (0, -.094, -.026), .004, .004, MOS, 5).box((0, -.098, -.050), (.062, .010, .024), MOS)
for sx_ in (-1, 1):
    for sz_ in (-1, 1):
        g_.ball((sx_ * .034, -.098, -.050 + sz_ * .011), (.014, .007, .014), MOS, 1)
VECI["obojek_t"] = napis("V_obojek_t", "REX", .026, (0, -.1045, -.050), CRN, parent=vec("obojek", g_, 0, .003))

PSI_U = [psi_ucho("psi_ucho_L", 1), psi_ucho("psi_ucho_R", -1)]


def kniha(jm, obal, m):
    """Zavřená kniha: počátek uprostřed, líc −Y."""
    o = vec(jm, Obj(jm).box((0, 0, 0), (.200, .034, .278), m).box((.004, 0, 0), (.196, .024, .270), BIL), .004)
    q = plocha("Obal_" + jm, .196, .274, obr_mat("kn_" + obal, obal + ".png", .55))
    q.parent, q.location = o, (0, -.0185, 0)
    VECI[jm + "_o"] = q
    do_svetla(q)
    return o


KN_K = kniha("kniha_k", "kniha_kocek", CER2)


def otevrena(jm, obal, m, uhel=20):
    """Otevřená kniha, desky ke kameře (−Y); titul vpravo od hřbetu. Počátek ve hřbetu dole."""
    o = bpy.data.objects.new(jm, None)
    sc.collection.objects.link(o)
    VECI[jm] = o
    for sg in (-1, 1):
        R_ = R4(-sg * uhel)
        d = Obj(f"{jm}{sg}").box((sg * .072, .004, .098), (.142, .008, .196), m).box((sg * .070, .016, .098), (.134, .016, .186), BIL).done(.002)
        obrys(d, .003)
        d.parent, d.matrix_local = o, R_
        do_svetla(d)
        VECI[f"{jm}_d{sg}"] = d
        if sg > 0:
            q = plocha("Obal_" + jm, .138, .192, obr_mat("kn_" + obal, obal + ".png", .55))
            q.parent, q.matrix_local = o, R_ @ T(.072, -.0008, .098)
            do_svetla(q)
            VECI[jm + "_o"] = q
    return o


KN_L = otevrena("kniha_l", "kniha_lidi", ma("kn_fialova", "#5B3A86", .6))
for i_, (t_, z_, v_) in enumerate((("100% ÚČINNÉ", .150, .0165), ("TESTOVÁNO", .062, .0185), ("NA LIDECH", .040, .0205))):      # zadní deska
    VECI[f"kniha_l_t{i_}"] = napis(f"V_kniha_l_t{i_}", t_, v_, (-.072, -.0012, z_), KRE, parent=VECI["kniha_l_d-1"])
g_ = Obj("Kniha_tlapka").ball((-.072, -.001, .100), (.017, .0015, .014), ZLU, 1)
for i_ in range(4):
    g_.ball((-.072 + (-.021, -.008, .008, .021)[i_], -.001, .119 + (0, .008, .008, 0)[i_]), (.0062, .0015, .0076), ZLU, 1)
o_ = vec("kniha_l_p", g_, 0, 0)
o_.parent = VECI["kniha_l_d-1"]

# ============================================================================ krabice, hrnek, baterka, deka
g_, m_ = Obj("Krabice"), KARTON
for c_, s_ in (((0, 0, .006), (.27, .23, .012)), ((0, -.112, .085), (.27, .008, .17)), ((0, .112, .085), (.27, .008, .17)), ((-.132, 0, .085), (.008, .23, .17)), ((.132, 0, .085), (.008, .23, .17))):
    g_.box(c_, s_, m_)
for c_, s_, k_ in (((0, -.165, .150), (.26, .110, .006), dict(rx=24)), ((0, .160, .185), (.26, .100, .006), dict(rx=20)), ((-.185, 0, .150), (.110, .22, .006), dict(ry=-26)), ((.185, 0, .150), (.110, .22, .006), dict(ry=26))):
    g_.box(c_, s_, KARTON2, **k_)
g_.box((0, -.1165, .085), (.24, .001, .012), CER2).box((0, -.1165, .040), (.24, .001, .004), CER2)
KRAB = vec("krabice", g_, .002, .004)
VECI["krabice_t"] = napis("V_krabice_t", "KŘEHKÉ", .048, (0, -.1175, .062), CER2, parent=KRAB)
g_ = rot(Obj("Hrnek"), [(0, 0), (.036, 0), (.041, .012), (.041, .095), (.036, .095), (.035, .080), (0, .080)], ZLU, 14)
vec("hrnek", hadice(g_, [(.040, 0, .078), (.064, 0, .074), (.070, 0, .048), (.060, 0, .024), (.040, 0, .018)], .006, ZLU, 6).cyl((0, 0, .076), (0, 0, .083), .034, .034, ma("kava", "#5A331C", .15), 12).box((0, -.0415, .050), (.040, .002, .036), BIL), 0, .003)
vec("baterka", Obj("Baterka").cyl((0, 0, -.09), (0, 0, .03), .017, .017, CER, 10).cyl((0, 0, .03), (0, 0, .065), .018, .032, CRN, 12).cyl((0, 0, .065), (0, 0, .068), .028, .028, ma("baterka_sv", "#FFE9B0", em=6), 12).box((0, -.018, -.01), (.012, .008, .024), BIL), 0, .003)


def zvon(jm, P_, m, vyrez=38, vlna=.05, uv=(9, 1.1), tl=.022):
    """Látka přehozená přes hlavu: řasený zvon podle profilu (poloměr, výška), vpředu (−Y) otevřený."""
    n, vs, fs = 30, [], []
    for j, (q, z) in enumerate(P_):
        for i in range(n + 1):
            a = rad(-90 + vyrez + (360 - 2 * vyrez) * i / n)
            rq = q * (1 + (vlna + .02 * j) * math.sin(i * 1.7) * (j > 2))
            vs.append((rq * math.cos(a), rq * math.sin(a), z))
    for j in range(len(P_) - 1):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new(jm)
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    set_uv(o, [(uv[0] * i / n, uv[1] * j) for j in range(len(P_)) for i in range(n + 1)])
    s = o.modifiers.new("Tl", "SOLIDIFY")
    s.thickness, s.offset = tl, 1
    return vec(jm, o, 0, 0)


zvon("perina", [(.06, .86), (.150, .815), (.185, .70), (.205, .56), (.275, .44), (.31, .22), (.36, .0)], obr_mat("karo", "karo.png", .9))
zvon("zavoj", [(.02, .12), (.075, .105), (.105, .04), (.115, -.04), (.135, -.13), (.17, -.22), (.21, -.29)], ZAC, 62, .04, tl=.006)      # cár záclony na Arnyho hlavě
g_ = Obj("Kvitek").cyl((-.085, 0, .004), (.10, 0, -.004), .0045, .004, STO, 5).ball((.115, 0, 0), (.013,) * 3, ZLU2, 1)      # květina do tlamy
for j_ in range(6):
    g_.ball((.118, .024 * math.cos(j_ * 1.047), .024 * math.sin(j_ * 1.047)), (.008, .015, .015), CER, 1)
vec("kvitek", g_, 0, .002)


# ============================================================================ seznam pravidel
class Seznam:
    """Papírový svitek 0,42 × 2,52 m: odvíjí se z ruky dolů a dál po podlaze."""
    L, W_, N = 2.52, .42, 90

    def __init__(self):
        me = bpy.data.meshes.new("Seznam")
        n = self.N
        me.from_pydata([(0, 0, 0)] * (2 * (n + 1)), [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
        me.materials.append(obr_mat("pravidla", "pravidla.png", .85, .12))
        self.o = bpy.data.objects.new("Seznam", me)
        sc.collection.objects.link(self.o)
        set_uv(self.o, [(u, 1 - i / n) for i in range(n + 1) for u in (0, 1)])
        vec("seznam", self.o, 0, 0)
        self.r = vec("seznam_r", Obj("Svitek").cyl((-self.W_ / 2, 0, 0), (self.W_ / 2, 0, 0), 1, 1, KRE, 14), 0, 0)
        self.h = vec("seznam_h", Obj("Tycka_s").cyl((-self.W_ / 2 - .03, 0, 0), (self.W_ / 2 + .03, 0, 0), .010, .010, DRT, 8), 0, .003)

    def set(self, top, yaw, u, zem=.006, vln=0.):
        """top = střed horní hrany, u = odvinutá délka; yaw 0 → dolů a pak směrem k −Y."""
        top, u = V(top), max(.05, min(self.L, u))
        R_, h, q = .09, top.z - zem, Rz(yaw)
        a1 = h - R_

        def P(s):
            if s < a1:
                y = -.018 * math.sin(s * 5 + vln) * min(1, s * 3)
                return V((0, y, h - s))
            a = (s - a1) / R_
            if a < math.pi / 2:
                return V((0, -R_ * (1 - math.cos(a)), R_ - R_ * math.sin(a)))
            d = s - a1 - R_ * math.pi / 2
            return V((0, -R_ - d, .003 + .010 * max(0, math.sin(d * 9)) * min(1, d * 4)))
        co = []
        for i in range(self.N + 1):
            p = P(u * i / self.N)
            for sx in (-1, 1):
                co += [*(q @ V((sx * self.W_ / 2, p.y, p.z)) + V((top.x, top.y, zem)))]
        self.o.data.vertices.foreach_set("co", co)
        for i, uv in enumerate(self.o.data.uv_layers["UV"].data):
            v = self.o.data.loops[i].vertex_index
            uv.uv = (v % 2, 1 - (v // 2) / self.N * u / self.L)
        self.o.data.update()
        rk = .012 + .055 * math.sqrt(max(0, 1 - u / self.L))
        e = P(u)
        smer_ = V((0, -1, 0)) if u > a1 + R_ * 1.5 else V((0, 0, -1))
        c = e + (V((0, 0, rk)) if smer_.y else V((0, rk, 0)))
        self.r.matrix_world = T(q @ c + V((top.x, top.y, zem))) @ R4(yaw) @ Rx(-math.degrees(u / rk) % 360).to_4x4() @ Z4((1, rk, rk))
        self.h.matrix_world = T(top) @ R4(yaw)
        return q @ c + V((top.x, top.y, zem))


SEZ = Seznam()
g_, rq_ = Obj("Cary"), random.Random(5)                       # rozcupovaný seznam
CMAR = ma("cmaranice", "#5A6B8C", .9)
for i_ in range(150):
    a_, q_ = rq_.random() * 6.283, .46 * math.sqrt(rq_.random())
    z_ = .012 + .13 * max(0, 1 - q_ / .40) * rq_.random()
    X_ = T(q_ * math.cos(a_), q_ * math.sin(a_), z_) @ R4(rq_.uniform(0, 360), rq_.uniform(-26, 26), rq_.uniform(-26, 26))
    l_, w_ = rq_.uniform(.05, .13), rq_.uniform(.016, .030)
    B_ = [X_ @ V((-l_ / 2 + l_ * j / 3, s * w_ / 2, .012 * math.sin(j * 1.6 + i_))) for j in range(4) for s in (-1, 1)]
    for j in range(3):
        g_.poly([B_[2 * j], B_[2 * j + 2], B_[2 * j + 3], B_[2 * j + 1]], KRE)
    n_ = (B_[2] - B_[0]).cross(B_[1] - B_[0]).normalized() * -.0015
    if i_ % 2:
        g_.poly([B_[2].lerp(B_[3], .35) + n_, B_[4].lerp(B_[5], .35) + n_, B_[4].lerp(B_[5], .60) + n_, B_[2].lerp(B_[3], .60) + n_], CMAR)
vec("cary", g_, 0, 0)
g_ = Obj("Prouzek")                                            # cár, který mu visí z tlamy
B_ = [V((s * .016, -.006 - .020 * math.sin(j * .9), -.030 * j)) for j in range(6) for s in (-1, 1)]
for j_ in range(5):
    g_.poly([B_[2 * j_], B_[2 * j_ + 2], B_[2 * j_ + 3], B_[2 * j_ + 1]], BIL)
vec("prouzek", g_, 0, 0)

# ============================================================================ jídlo
STROUH, STROUH2 = ma("strouhanka", "#D98E32", .9, tex=(70, .22, 1.)), ma("strouhanka2", "#C47A26", .9, tex=(70, .22, 1.))
CITR, CITR2, SALT, PETR = ma("citron", "#FFDF3D", .5), ma("citron2", "#FFF3A8", .6), ma("salat", "#8CCB4A", .6), ma("petrzel", "#4E9E42", .7)


def rizek(jm, vel=1., seme=1, obr=.004):
    """Řízek: placatý dvojlalok s vlnitým krajem, líc +Z."""
    rq, n, g = random.Random(seme), 22, Obj(jm)
    k_ = [(1 + .10 * math.sin(3 * a + seme) + rq.uniform(-.05, .05)) for a in (2 * math.pi * i / n for i in range(n))]
    mc = lambda x: math.copysign(abs(x) ** .72, x)
    R_ = [V((.122 * mc(math.cos(a)) * q, .078 * mc(math.sin(a)) * (1 + .16 * math.cos(a) - .12 * math.exp(-(math.cos(a) / .3) ** 2)) * q, 0)) * vel for a, q in ((2 * math.pi * i / n, k_[i]) for i in range(n))]
    st = lambda f, z: [p * f + V((0, 0, z * vel + (rq.uniform(-.003, .003) if f < .95 else 0))) for p in R_]
    V1, V2, V3, V4 = st(.90, 0), st(1., .010), st(.86, .021), st(.45, .026)
    for A_, B_, m in ((V1, V2, STROUH2), (V2, V3, STROUH), (V3, V4, STROUH)):
        for i in range(n):
            j = (i + 1) % n
            g.poly([A_[i], A_[j], B_[j], B_[i]], m)
    g.poly(V4, STROUH), g.poly(V1[::-1], STROUH2)
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0004)
    return vec(jm, g, 0, obr)


for i_ in range(3):
    rizek(f"rizek{i_}", 1., i_ + 1)
rizek("rizek_v", 1.75, 7)
for i_ in range(3):
    g_ = rot(Obj("Talir"), [(0, 0), (.080, 0), (.128, .016), (.128, .021), (.080, .007), (0, .007)], [KERAM, KERAM, KERAM, BIL, BIL], 20)
    g_ = rot(g_, [(.112, .0162), (.120, .0190)], (CER, MAT2, PET)[i_], 20)
    vec(f"talir{i_}", g_, 0, .003)
g_ = Obj("Obloha")                                             # citron a petržel k řízku
for i_ in range(3):
    a_ = 24 * i_
    g_.ball((.080 + .004 * i_, .035 - .016 * i_, .020), (.016, .007, .015), CITR if i_ % 2 else CITR2, 1)
for i_ in range(6):
    g_.ball((-.085 + .012 * math.cos(i_), .042 + .014 * math.sin(i_ * 2), .018 + .004 * (i_ % 3)), (.010, .010, .007), PETR, 1)
vec("obloha", g_, 0, 0)
g_ = Obj("Garnitura")                                          # kocour naservírovaný jako hlavní chod
for i_ in range(11):
    a_ = 2 * math.pi * i_ / 11
    list_(g_, (.115 * math.cos(a_), .115 * math.sin(a_), .012), (math.cos(a_), math.sin(a_), .55), .085, .085, SALT, PETR, (.9, 1, .8), .55, .5)
for i_, a_ in enumerate((-62, -24, 205, 243)):
    c_ = V((.150 * math.cos(rad(a_)), .150 * math.sin(rad(a_)), .038))
    g_.ball(c_, (.021, .021, .021), CER, 1) if i_ % 2 else g_.cyl(c_ + V((0, .004, -.018)), c_ + V((0, -.004, .018)), .024, .024, CITR, 12).cyl(c_ + V((0, -.0045, .0183)), c_ + V((0, -.005, .0195)), .019, .019, CITR2, 12)
vec("garnitura", g_, 0, 0)
g_ = Obj("Vidlicka").cyl((0, 0, -.10), (0, 0, .035), .0045, .0035, CHR, 6).box((0, 0, .050), (.024, .004, .030), CHR)
for i_ in range(3):
    g_.box((-.0095 + .0095 * i_, 0, .082), (.0042, .004, .040), CHR)
vec("vidlicka", g_, 0, .002)
vec("nuz", Obj("Nuz").cyl((0, 0, -.10), (0, 0, .02), .006, .005, CHR, 6).box((0, 0, .070), (.018, .003, .105), OCL), 0, .002)

# ============================================================================ dlouhá tlapka zpod stolu
SRST, SRST2, POLST = ma("srst", "#4A3128", .92, tex=(40, .08, .3)), ma("srst2", "#38241D", .92), ma("polstarek", "#E79AA2", .7)


class Tlapa:
    """Natahovací kočičí tlapka vedená po dráze bodů; počátek packy v zápěstí, prsty +Z."""
    def __init__(self):
        self.o = vec("tlapa", trubka("Tlapa", [(0, 0, 0)] * 14, .030, SRST, dily=1, hran=2), 0, 0)
        g = Obj("Packa").ball((0, 0, .030), (.040, .030, .042), SRST2, 2)
        for i in range(4):
            x = -.027 + .018 * i
            g.ball((x, 0, .062 + .006 * (i in (1, 2))), (.0125, .017, .017), SRST2, 1).cyl((x, .006, .072 + .006 * (i in (1, 2))), (x, .014, .092 + .006 * (i in (1, 2))), .0035, .0006, BIL, 5).ball((x, .015, .060 + .006 * (i in (1, 2))), (.008, .005, .009), POLST, 1)
        g.ball((0, .026, .028), (.018, .008, .014), POLST, 1)
        self.p = vec("packa", g, 0, .003)

    def set(self, draha, u, vys=None):
        """Vysune se po dráze (seznam bodů) do podílu u; vys = kam míří prsty. Vrací matici packy."""
        D_ = [V(p) for p in draha]
        l = [0.]
        for a, b in zip(D_, D_[1:]):
            l.append(l[-1] + (b - a).length)

        def P(s):
            s = max(0, min(l[-1], s))
            for i in range(len(D_) - 1):
                if s <= l[i + 1]:
                    n = len(D_) - 1
                    f = (s - l[i]) / max(1e-6, l[i + 1] - l[i])
                    a, b, c, d = (D_[max(0, min(n, i + j))] for j in (-1, 0, 1, 2))
                    return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
            return D_[-1]
        e = max(.02, u) * l[-1]
        pts = self.o.data.splines[0].points
        for i, p in enumerate(pts):
            p.co = (*P(e * i / (len(pts) - 1)), 1)
        k_ = P(e)
        d = (k_ - P(e - .03)).normalized() if vys is None else V(vys).normalized()
        nah = V((0, 0, 1)) - d * d.z
        nah = nah.normalized() if nah.length > .1 else V((0, 1, 0))
        X = Matrix((d.cross(-nah).normalized() * -1, -nah, d)).transposed()
        if X.determinant() < 0:
            X.col[0] = -X.col[0]
        self.p.matrix_world = T(k_) @ X.to_4x4() @ Z4(1.18)
        return T(k_) @ X.to_4x4()


TLAPA = Tlapa()

# ============================================================================ zalévání
g_ = rot(Obj("Konev"), [(0, 0), (.085, 0), (.090, .010), (.078, .150), (.050, .175), (.046, .175), (.070, .148), (.080, .012), (0, .012)], ZLU, 16)
hadice(g_, [(-.075, 0, .045), (-.150, 0, .110), (-.205, 0, .190)], .012, ZLU, 8).cyl((-.205, 0, .190), (-.235, 0, .222), .014, .034, ZLU, 12).cyl((-.235, 0, .222), (-.238, 0, .225), .034, .034, MOS, 12)
hadice(g_, [(.070, 0, .150), (.120, 0, .160), (.145, 0, .110), (.120, 0, .050), (.084, 0, .040)], .009, ZLU, 7)
hadice(g_, [(-.045, 0, .172), (-.030, 0, .225), (.030, 0, .225), (.045, 0, .172)], .008, ZLU, 7)
KONEV = vec("konev", g_, 0, .004)
PROUDY = [vec(f"proud{i_}", trubka(f"Proud{i_}", [(0, 0, 0)] * 9, .0042, VODA, dily=1), 0, 0) for i_ in range(6)]


def zalevej(X, cil, u=1.):
    """Konev v matici X (kropítko míří po místní −X) leje na bod cil; u = kam až voda doletěla."""
    KONEV.matrix_world = X
    a, c = X @ V((-.238, 0, .225)), V(cil)
    n = (X.to_3x3() @ V((-1, 0, 1))).normalized()
    b1, b2 = n.cross(V((0, 0, 1))).normalized(), None
    b2 = n.cross(b1)
    for i, o in enumerate(PROUDY):
        w_ = i * 1.047
        p0 = a + (b1 * math.cos(w_) + b2 * math.sin(w_)) * .022
        p1 = c + V((.035 * math.cos(w_ * 1.7), .035 * math.sin(w_ * 1.7), 0))
        pts = o.data.splines[0].points
        v0 = n * .10
        for j, p in enumerate(pts):
            f = u * j / (len(pts) - 1)
            q = p0.lerp(p1, f) + v0 * f * (1 - f) * 2 + V((0, 0, .10 * 4 * f * (1 - f) * .5))
            p.co = (*q, 1)


g_ = Obj("Cedule").box((0, 0, .20), (.022, .014, .40), DRV).box((0, -.012, .49), (.235, .018, .320), BIL).box((0, -.012, .49), (.255, .014, .340), CER)
ZN_ = V((0, 0, .555))                                          # značka zákazu s kočkou
g_.cyl(ZN_ + V((0, -.0225, 0)), ZN_ + V((0, -.0245, 0)), .074, .074, CER, 22).cyl(ZN_ + V((0, -.0245, 0)), ZN_ + V((0, -.0255, 0)), .058, .058, BIL, 22)
g_.ball(ZN_ + V((0, -.027, -.014)), (.026, .003, .024), CRN, 1).ball(ZN_ + V((0, -.027, .017)), (.019, .003, .017), CRN, 1)
for sg_ in (-1, 1):
    g_.poly([ZN_ + V(p_) for p_ in ((sg_ * .003, -.0275, .029), (sg_ * .018, -.0275, .024), (sg_ * .018, -.0275, .046))][::sg_], CRN)
g_.box(ZN_ + V((0, -.0305, 0)), (.130, .003, .016), CER, ry=45)
CEDULE = vec("cedule", g_, 0, .003)
for i_, (t_, z_) in enumerate((("KOČKÁM", .443), ("VSTUP", .402), ("ZAKÁZÁN", .361))):
    VECI[f"cedule_t{i_}"] = napis(f"V_cedule_t{i_}", t_, (.044, .044, .040)[i_], (0, -.0225, z_), CRN, parent=CEDULE)

VEL = V((0, 0, .30))
g_ = Obj("Velky_kvetinac")                                     # obří květináč, ve kterém Arny „neroste“
kvetinac(g_, (0, 0, 0), .285, .40, TER)
for i_ in range(16):                                           # stopy zuřivého hrabání
    a_, q_ = rr.uniform(0, 6.28), rr.uniform(.30, .52)
    g_.ball((q_ * math.cos(a_), q_ * math.sin(a_), .008), (rr.uniform(.010, .028),) * 3, HLN, 1)
for i_, a_ in enumerate((35, 80, 128, 160)):                   # okousané stonky monstery
    c_ = V((.19 * math.cos(rad(a_)), .19 * math.sin(rad(a_)), .37))
    e_ = c_ + V((.05 * math.cos(rad(a_)), .05 * math.sin(rad(a_)), .22 + .07 * (i_ % 2)))
    g_.cyl(c_, e_, .012, .010, STO, 6)
    list_(g_, e_, (math.cos(rad(a_)), math.sin(rad(a_)), .2), .13, .15, Z1, Z3, (.8, .5, .9, .25), .3, .3)
vec("velky_kv", g_, 0, .005)
g_ = Obj("Listky")                                             # natrhané listy na zemi
for i_ in range(13):
    a_, q_ = rr.uniform(0, 6.28), rr.uniform(.34, .75)
    list_(g_, (q_ * math.cos(a_), q_ * math.sin(a_), .012), (math.cos(a_ * 3), math.sin(a_ * 3), .05), .15, .12, (Z1, Z3)[i_ % 2], Z2, MONST if i_ % 3 else SRDCE, .02, .1)
vec("listky", g_, 0, 0)
g_ = Obj("List_na_hlave")
list_(g_, (-.04, .13, .02), (.25, -1, .16), .33, .27, Z1, Z2, MONST, .30, -.30)
vec("list_hlava", g_, 0, .003)
g_ = Obj("List_v_tlame").cyl((-.02, 0, 0), (.05, -.02, -.01), .006, .005, STO, 5)
list_(g_, (.05, -.02, -.01), (1, -.45, -.25), .17, .13, Z3, Z1, SRDCE, .2, .1)
vec("list_tlama", g_, 0, .003)


KOUS = ma("kousnuto", "#E4F2B0", .8, em=.1)


def okousana(o, T0, n, r_, v, m=Z2):
    """Zbytek kytky po kočičí ochutnávce: pahýly a pár půllistů."""
    for i in range(n):
        a = 2.4 * i
        d = V((math.cos(a), math.sin(a), 0))
        e = T0 + d * r_ + V((0, 0, v * (.55 + .45 * ((i * 5) % 7) / 7)))
        o.cyl(T0 + d * r_ * .3, e, .0055, .005, STO, 5).ball(e, (.0075, .0075, .004), KOUS, 1)
        if i == 1:                                             # jediný lísteček, a i ten má vykousnutý okraj
            list_(o, e, d + V((0, 0, .7)), .085, .07, m, Z1, (.9, .35), .4, .3)


g_, z_ = Obj("Okousane"), OK_O[2] + .025                       # totéž co k_lavice, jen po Arnym
for i_, (x_, y_, r_, v_, m_, st_, m2_) in enumerate(((1.36, 2.47, .095, .15, MAT2, "bricho", MAT3), (1.66, 2.46, .060, .075, TER, "terakota", None), (1.85, 2.48, .055, .070, ZLU, "valec", TER), (2.04, 2.46, .062, .085, KRE, "valec", TER), (2.33, 2.46, .100, .15, CER, "bricho", ZLU), (2.60, 2.45, .070, .085, MAT, "bricho", BIL), (3.44, 2.46, .090, .14, ZLU, "bricho", TER), (3.72, 2.47, .090, .14, KRE, "valec", MAT2))):
    okousana(g_, kvetinac(g_, (x_, y_, z_), r_, v_, m_, st_, m2_), 4 + i_ % 4, r_ * .7, .16 + .05 * (i_ % 3))
hot("okousane", g_)

# ============================================================================ zvonek a pamlsky
g_ = rot(Obj("Zvonek"), [(0, 0), (.062, 0), (.062, .010), (.050, .014), (0, .014)], CRN, 18)
vec("zvonek", rot(g_, [(.050, .018), (.049, .030), (.040, .046), (.022, .056), (0, .058)], MOS, 18), 0, .003)
vec("zvonek_t", Obj("Tlacitko").cyl((0, 0, .056), (0, 0, .070), .005, .005, CHR, 8).ball((0, 0, .072), (.010, .010, .006), CHR, 1), 0, .002)
PAMM = ma("pamlsek", "#C67C3A", .85, tex=(60, .1, .5))
for i_ in range(3):
    vec(f"pamlsek{i_}", Obj("Pamlsek").ball((0, 0, 0), (.022, .008, .013), PAMM, 1).poly([(.017, .004, 0), (.036, .004, .014), (.036, .004, -.014)], PAMM).poly([(.017, -.004, 0), (.036, -.004, -.014), (.036, -.004, .014)], PAMM).ball((-.011, -.007, .003), (.0025,) * 3, CRN, 1), 0, .002)
rot(Obj("x"), [(0, 0), (1, 0)], BIL, 3).bm.free()
vec("stolicek", rot(Obj("Stolicek"), [(0, .685), (.235, .685), (.245, .695), (.245, .712), (.235, .720), (0, .720)], DRS, 24).cyl((0, 0, .03), (0, 0, .69), .022, .028, DRV, 10).cyl((0, 0, 0), (0, 0, .03), .16, .15, DRV, 18), 0, .004)

# ============================================================================ vlna
VLN1, VLN2 = ma("vlna1", "#E2394F", .95, tex=(120, .12, .6)), ma("vlna2", "#B9253F", .95, tex=(120, .12, .6))


def navij(jm, r_, tl, n, m, seme=3, k_=40):
    """Klubko: hladká koule a n smyček po jejím povrchu."""
    cu = bpy.data.curves.new(jm, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", tl, 1, 1
    rq = random.Random(seme)
    for i in range(n):
        ax = V((rq.gauss(0, 1), rq.gauss(0, 1), rq.gauss(0, 1))).normalized()
        if i % 6:                                              # svazky rovnoběžných nití
            ax = (osa + V((rq.gauss(0, 1), rq.gauss(0, 1), rq.gauss(0, 1))) * .05).normalized()
        osa = ax
        a = ax.orthogonal().normalized()
        b, h = ax.cross(a), (i % 6 - 2.5) * tl * 2.3
        q = math.sqrt(max(.01, r_ * r_ - h * h)) + tl * (.3 + .9 * rq.random())
        s = cu.splines.new("POLY")
        s.points.add(k_ - 1)
        for j, p in enumerate(s.points):
            w_ = 2 * math.pi * j / k_
            p.co = (*(ax * h + (a * math.cos(w_) + b * math.sin(w_)) * q), 1)
        s.use_cyclic_u, s.material_index = True, i // 6 % 2
    for q in m:
        cu.materials.append(q)
    o = bpy.data.objects.new(jm, cu)
    sc.collection.objects.link(o)
    k2 = Obj(jm + "_k").ball((0, 0, 0), (r_ * .985,) * 3, m[1], 3).done()
    k2.parent = o
    return o, k2


RKL, CKL = .62, V((0, 0, .60))                                 # obří klubko s rodinou
KLUB, KLUB_K = navij("Klubko_obri", RKL, .019, 96, (VLN1, VLN2), 3, 56)
KLUBM, KLUBM_K = navij("Klubko_male", .062, .0052, 42, (VLN1, VLN2), 5, 26)
for jm_, o_ in (("klubko", KLUB), ("klubko_k", KLUB_K), ("klubicko", KLUBM), ("klubicko_k", KLUBM_K)):
    vec(jm_, o_, 0, 0)


class Nit:
    """Nit nebo omotávka po bodech, které se mění snímek po snímku."""
    def __init__(self, jm, n, tl=.0085, m=VLN1):
        self.n, self.o = n, vec(jm, trubka(jm, [(0, 0, i * .001) for i in range(n)], tl, m, dily=1), 0, 0)

    def set(self, B, konec=1.):
        s = self.o.data.splines[0].points
        B = list(B)
        for i, p in enumerate(s):
            f = i / (self.n - 1) * (len(B) - 1)
            j = min(len(B) - 2, int(f))
            p.co = (*V(B[j]).lerp(V(B[j + 1]), f - j), 1)
        self.o.data.bevel_factor_end = max(1e-4, min(1, konec))


NIT, NIT_N, NIT_T = Nit("nit", 60), Nit("nosnit", 40, .0100), Nit("tlapnit", 90, .0075)
OMOTY = [Nit(f"omotavka{i_}", 170, .0105, (VLN1, VLN2)[i_ % 2]) for i_ in range(5)]      # pět souběžných smyček kolem Marmodl

# ============================================================================ koruna, trůn, stojánek
ZLA, RUB = ma("zlato", "#F6C343", .22, .55, .08), ma("rubin", "#E0284F", .15, em=.25)
g_ = rot(Obj("Koruna"), [(.076, 0), (.086, 0), (.086, .044), (.076, .044), (.076, 0)], ZLA, 12)
for i_ in range(6):
    c_, s_ = math.cos(i_ * 1.0472), math.sin(i_ * 1.0472)
    g_.cyl((.081 * c_, .081 * s_, .036), (.104 * c_, .104 * s_, .125), .025, .004, ZLA, 4).ball((.105 * c_, .105 * s_, .131), (.014,) * 3, RUB, 1)
vec("koruna", g_, 0, .004)
g_ = Obj("Polstar_trun").box((0, 0, .045), (.40, .34, .085), ma("samet", "#5B2A86", .8, tex=(30, .08, .3)))
vec("trun", g_, .038, .005, 3)
g_ = Obj("Trasne")
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        c_ = V((sx_ * .195, sy_ * .165, .045))
        g_.ball(c_, (.017,) * 3, ZLA, 1).cyl(c_, c_ + V((sx_ * .016, sy_ * .016, -.065)), .009, .019, ZLA, 8)
vec("trun_t", g_, 0, 0)
vec("stojanek", rot(Obj("Stojanek"), [(0, 1.10), (.120, 1.10), (.128, 1.108), (.128, 1.122), (0, 1.122)], DRS, 20).cyl((0, 0, .02), (0, 0, 1.10), .014, .020, DRV, 10).cyl((0, 0, 0), (0, 0, .025), .15, .14, DRV, 18), 0, .004)
HALO, HALO_S, HALO_W = zare("Halo", "#FFD35E", 2.4)
HALO_B = next(n for n in HALO.data.materials[0].node_tree.nodes if n.type == "EMISSION").inputs[0]
VECI["halo"] = HALO


# ============================================================================ trhaný závěs a padající garnýž
class Trhany:
    """Levý závěs ze tří pruhů: nad tlapkami zeje dvojitá trhlina."""
    A_, B_, Z0, Z1, NX, NZ = OK_O[0] - .24, OK_O[0] + .20, .04, 2.47, 12, 26

    def __init__(self):
        n = self.NX * 3
        self.X = np.linspace(0, 1, n + 1)
        # tři samostatné pruhy (každý NX+1 sloupců)
        self.sl = [(p, i) for p in range(3) for i in range(self.NX + 1)]
        m = len(self.sl)
        fs = []
        for p in range(3):
            for i in range(self.NX):
                a = p * (self.NX + 1) + i
                fs += [(a + j * m, a + 1 + j * m, a + 1 + (j + 1) * m, a + (j + 1) * m) for j in range(self.NZ)]
        me = bpy.data.meshes.new("Trhany")
        me.from_pydata([(0, 0, 0)] * (m * (self.NZ + 1)), [], fs)
        me.materials.append(ZAC)
        self.o = bpy.data.objects.new("Trhany", me)
        sc.collection.objects.link(self.o)
        VECI["trhany"] = self.o

    def set(self, zp, t=0., pad=0., drapy=(.36, .64)):
        """zp = výška drápů; pad 0…1 = závěs i s garnýží spadl na hromadu."""
        co, y0 = [], YZ - .12
        for j in range(self.NZ + 1):
            z = self.Z0 + (self.Z1 - self.Z0) * j / self.NZ
            for p, i in self.sl:
                lo, hi = (0, drapy[0], drapy[1])[p], (drapy[0], drapy[1], 1)[p]
                u = lo + (hi - lo) * i / self.NX
                n36 = u * 36
                x = self.A_ + (self.B_ - self.A_) * u + .010 * math.sin(n36 * 2.3) * (1 - j / self.NZ)
                y = y0 + (.020 + .014 * (1 - j / self.NZ)) * math.sin(n36 * 1.45 + .75 * j / self.NZ)
                q = max(0., z - zp)
                if q > 0 and z < 2.46:                         # okraje trhliny se rozevírají a roztřepí
                    g = min(.034, .07 * q) * min(1, (2.47 - z) * 6)
                    zub = .006 * math.sin(z * 90)
                    if p == 0:
                        x -= (g + zub) * max(0, (i / self.NX - .5) * 2)
                    elif p == 2:
                        x += (g + zub) * max(0, (1 - i / self.NX - .5) * 2)
                    else:
                        x += (.5 - i / self.NX) * 2 * (g * .7)
                        y -= min(.05, q * .10) * math.sin(math.pi * i / self.NX)
                else:                                          # pod tlapkami je látka napnutá a houpe se
                    y -= .05 * math.exp(-((z - zp) / .25) ** 2) * math.exp(-((u - .5) / .3) ** 2)
                co += [x, y, z]
        c = np.array(co, np.float32).reshape(-1, 3)
        if pad > 0:                                            # spadlý závěs = zvlněná hromádka na zádech gauče a na zemi
            r_ = np_r(4).random((len(c), 3))
            h = (c[:, 2] - self.Z0) / (self.Z1 - self.Z0)
            cil = np.stack([c[:, 0] + (h - .5) * .35 + .06 * (r_[:, 0] - .5), c[:, 1] - .10 - .30 * np.sin(h * 9) * .5 - .15 * h, .05 + .16 * np.abs(np.sin(h * 14 + c[:, 0] * 5)) + .10 * (1 - np.abs(2 * h - 1))], 1)
            c = c * (1 - pad) + cil * pad
        self.o.data.vertices.foreach_set("co", c.ravel().astype(np.float32))
        self.o.data.update()


TRH = Trhany()


if __name__ == "__main__":
    OUT = sys.argv[sys.argv.index("--") + 1]
    for v in SVET.values():
        for o in v:
            o.hide_render = True
    n, PLO = 0, Obj("Plocha").box((0, 0, -.02), (30, 30, .04), KRE).done()
    kde = lambda x, y, z=0.: T(x, y, z)
    for i, jm in enumerate(("sklenice0", "sklenice1", "vaza", "micek", "kniha_k", "krabice", "hrnek", "baterka", "zvonek", "zvonek_t", "pamlsek0", "koruna", "klubicko")):
        VECI[jm].matrix_world = kde(-1.35 + .27 * (i if i < 9 else i - 1), 0, {"micek": .055, "kniha_k": .14, "baterka": .09, "pamlsek0": .02, "klubicko": .07}.get(jm, 0))
    DOZY.matrix_world = kde(-1.0, .55)
    KN_L.matrix_world = kde(-.25, .5)
    VECI["celenka"].matrix_world = kde(.15, .5, .12)
    for o_, sg in zip(PSI_U, (1, -1)):
        o_.matrix_world = kde(.15 + sg * .098, .5, .17)
    for i in range(3):
        VECI[f"talir{i}"].matrix_world = kde(.55 + .32 * i, .5)
    VECI["rizek0"].matrix_world, VECI["obloha"].matrix_world, VECI["garnitura"].matrix_world, VECI["rizek_v"].matrix_world = kde(.55, .5, .012), kde(.55, .5), kde(.87, .5, .01), kde(1.19, .5, .02)
    VECI["vidlicka"].matrix_world, VECI["nuz"].matrix_world = kde(1.42, .5, .12), kde(1.50, .5, .12)
    TLAPA.set([(1.05, 0, 0), (1.05, 0, .15), (1.05, -.05, .24), (1.05, -.14, .24)], 1)
    zalevej(T(-1.0, 1.1, .35) @ R4(0, 0, -20), (-1.35, 1.1, .02))
    CEDULE.matrix_world = kde(-.55, 1.1)
    for jm in ("velky_kv", "listky"):
        VECI[jm].matrix_world = kde(.25, 1.35)
    VECI["list_hlava"].matrix_world, VECI["list_tlama"].matrix_world = kde(.75, 1., .1), kde(.95, 1., .1)
    VECI["perina"].matrix_world, VECI["stolicek"].matrix_world, VECI["stojanek"].matrix_world = kde(1.1, 1.5), kde(1.75, 1.6), kde(-1.75, 1.7)
    VECI["trun"].matrix_world = VECI["trun_t"].matrix_world = kde(1.35, 1.0)
    VECI["cary"].matrix_world, VECI["prouzek"].matrix_world = kde(-1.45, .75), kde(1.35, 0, .2)
    SEZ.set((-1.35, 2.2, 1.5), 0, 2.3)
    KLUB.matrix_world = T(-.35, 2.3, .62)
    KLUB_K.matrix_world = KLUB.matrix_world
    KLUBM_K.matrix_world = KLUBM.matrix_world
    TRH.o.location = (-.1, -.3, 0)
    TRH.set(1.2)
    HALO.matrix_world, HALO_S.default_value = T(.75, 2.4, 1.6) @ Z4(.25), 2.4
    for i in range(3):
        STR[i].set(.6, 0, (1.9, .2 + .3 * i, .0))
    OMOTY[0].set([(1.7 + .2 * math.cos(i * .35), .9 + .15 * math.sin(i * .35), .1 + .0012 * i) for i in range(600)])
    for i, q in enumerate((NIT, NIT_N, NIT_T)):
        q.set([(1.6 + .05 * i, 0, .1), (1.7 + .05 * i, 0, .3)])
    nalada()
    kamera((.1, -3.1, 1.85), (.1, .9, .42), 36)
    svetla(1.2, .8)
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples, r.filepath = 1800, 1100, 100, 6, OUT
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
