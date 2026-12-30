"""
Rekvizity filmu „Skotsko: kdo vejde první“: předsíň s domovními dveřmi, padající lampa, kalendář s volnem, kufry, párek na klacku, ohnivé koule,
krab a chaluhy, hodiny s ovcí, svitek „HLEDÁ SE“, kartonová vikinská loď, dary prvního hosta, křeslo a královská výbava pro Arnyho, lochneska.
Zkouška:  DIL=sk blender -b --factory-startup -P snezitko_sk_veci.py -- výstup.png sada
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_sk_svet import *          # noqa: E402,F403

vm = lambda n, h, rough=.55, metal=0., em=0.: D.sm("skv_" + n, h, rough, metal, em, mlh=False)
CERN, STRI, ZLA_, CERV, MODR, ZELE = vm("cerna", "#17161E", .45), vm("stribro", "#C9D2E4", .25, .8), vm("zlato", "#F5C242", .28, .7, .12), vm("cervena", "#D8262E", .45), vm("modra", "#2C66C9", .5), vm("zelena", "#2FA36B", .5)
PAPIR, PERG, INK = vm("papir", "#EFE8D8", .85), vm("pergamen", "#D9BC82", .85), vm("inkoust", "#2A2130", .8)
RX90 = R4(90, "X")


def vc(jm, g, bevel=0, obr=.0025):
    """Rekvizita s metrovým UV (kvůli tartanu a prknům)."""
    o = g.done(bevel)
    D.uvm(o)
    return vec(jm, o, 0, obr)


text_ = lambda g, txt, vel, x, y, z, m: D.text(g, txt, vel, T(x, y, z) @ RX90, m)      # nápis na straně k −y
prsten = lambda g, c, r_, tl, m, n=18, osa="z": [g.cyl(a, b, tl, tl, m, 5) for a, b in zip(*(lambda P: (P, P[1:]))([V(c) + V((r_ * math.cos(a), r_ * math.sin(a), 0) if osa == "z" else (r_ * math.cos(a), 0, r_ * math.sin(a))) for a in (2 * math.pi * i / n for i in range(n + 1))]))] and g

# ============================================================================ předsíň bytu: dveře do zasněžené ulice
XP, PRED_SV = 45., []


def predsin():
    T1, T2, BI, DV, TM = ma("pr_tap1", "#E8A97C", .9, tex=(3, .05, .2)), ma("pr_tap2", "#EFBB92", .9, tex=(3, .05, .2)), ma("pr_bila", "#F7F1E6", .5), ma("pr_dvere", "#1F8A8C", .4), ma("pr_tmava", "#6B4632", .6)
    g = Obj("Predsin")
    b = lambda x, y, z, sx, sy, sz, m, **q: g.box((XP + x, y, z), (sx, sy, sz), m, **q)
    for i in range(16):
        x = -1.875 + .25 * i
        z0 = .90 if abs(x) > .5 else 2.16
        b(x, 1.58, (z0 + 2.75) / 2, .25, .16, 2.75 - z0, (T1, T2)[i % 2])
    for s in (-1, 1):
        b(s * 1.25, 1.58, .45, 1.5, .18, .90, BI), b(s * 1.25, 1.55, .92, 1.5, .20, .05, BI), b(s * 1.25, 1.55, .07, 1.5, .20, .14, BI)
        for i in range(3):
            b(s * (.80 + .45 * i), 1.482, .50, .34, .02, .54, T2)
        b(s * .55, 1.54, 1.042, .11, .26, 2.084, BI), b(s * 2.0, -.6, 1.38, .10, 4.4, 2.75, T1), b(s * 1.95, -.6, .45, .04, 4.4, .90, BI)
    b(0, 1.54, 2.14, 1.22, .26, .11, BI), b(0, 1.52, 2.215, 1.32, .30, .05, BI), b(0, -.6, 2.78, 4.0, 4.4, .06, BI), b(0, 1.58, .012, 1.0, .20, .03, TM)
    hot("predsin", g, .008, 2)
    g = Obj("Predsin_podlaha")
    g.poly([(XP - 2, -2.8, 0), (XP + 2, -2.8, 0), (XP + 2, 1.55, 0), (XP - 2, 1.55, 0)], PRK)
    hot("predsin", g), D.uvm(SVET["predsin"][-1])
    g = Obj("Predsin_veci")
    b(0, 1.02, .012, .92, .56, .024, CERV), b(0, 1.02, .026, .80, .44, .006, ma("pr_roh2", "#F2C14A", .8))      # rohožka
    b(-1.08, 1.475, 1.74, .84, .03, .11, TM)                    # věšák s kabáty
    for i in range(4):
        g.cyl((XP - 1.38 + .20 * i, 1.46, 1.73), (XP - 1.38 + .20 * i, 1.39, 1.755), .009, .013, ZLA_, 6)
    for x, m, w_, h in ((-1.32, MODR, .28, .80), (-.98, CERV, .24, .66)):
        b(x, 1.39, 1.68 - h / 2, w_, .11, h, m), g.cyl((XP + x - w_ * .52, 1.39, 1.62), (XP + x - w_ * .62, 1.38, 1.12), .045, .038, m, 7).cyl((XP + x + w_ * .52, 1.39, 1.62), (XP + x + w_ * .62, 1.38, 1.12), .045, .038, m, 7)
    b(.98, 1.28, .33, .80, .36, .62, TM), b(.98, 1.27, .645, .88, .42, .03, BI)      # botník: deska ve stejné výšce jako komoda
    for i in range(3):
        b(.98, 1.095, .14 + .19 * i, .72, .02, .15, ma("pr_prihr", "#8A5E42", .6))
        g.ball((XP + .98, 1.075, .14 + .19 * i), (.018,) * 3, ZLA_, 1)
    for i, m in enumerate((CERV, MODR, ZELE)):                 # boty pod věšákem
        for s in (-1, 1):
            b(-1.40 + .26 * i + s * .046, 1.27, .045, .075, .22, .08, m), b(-1.40 + .26 * i + s * .046, 1.335, .115, .072, .09, .10, m)
    hot("predsin", g, .012, 2)
    obraz("predsin", "foto_rodina", XP + 1.02, 1.49, .36, ZLA_, 1.62, .035)
    g = Obj("Predsin_kridlo")                                  # dveřní křídlo otevřené ven
    P, A_, N = V((XP - .50, 1.70, 0)), Rz(104) @ V((1, 0, 0)), Rz(104) @ V((0, -1, 0))
    k_ = lambda u, n, z, du, dn, dz, m: D.kvadr(g, P + A_ * u + N * n + V((0, 0, z)), A_ * du / 2, N * dn / 2, V((0, 0, dz / 2)), m)
    k_(.48, 0, 1.05, .96, .055, 2.08, DV)
    for z, h in ((.55, .72), (1.52, .86)):
        k_(.27, .035, z, .32, .02, h, BI), k_(.69, .035, z, .32, .02, h, BI), k_(.27, .040, z, .27, .02, h - .06, DV), k_(.69, .040, z, .27, .02, h - .06, DV)
    g.ball(P + A_ * .88 + N * .07 + V((0, 0, 1.02)), (.034,) * 3, ZLA_, 1)
    hot("predsin", g, .006, 2)
    # venku: modrý večer, domky, stromky, lampa
    g, q = Obj("Predsin_venku"), random.Random(3)
    for i in range(64):                                        # obloha plynule tmavne vzhůru
        z, u = -.5 + .135 * i, lambda *v: float(np.interp(-.5 + .135 * i, (-.5, 1.5, 2.6, 4.2, 7.), v))
        c = "#%02X%02X%02X" % tuple(round(u(*(int(h[k:k + 2], 16) for h in ("#8A92D8", "#6F80CC", "#4660B2", "#2C4798", "#182C70")))) for k in (1, 3, 5))
        g.poly([(XP - 9, 9.5, z), (XP + 9, 9.5, z), (XP + 9, 9.5, z + .136), (XP - 9, 9.5, z + .136)], ma(f"pr_nebe{i}", c, 1., em=u(.76, .74, .70, .62, .52)))
    for i in range(60):
        x, z, s = q.uniform(-6, 6), q.uniform(1.9, 6.5), q.uniform(.012, .03)
        g.poly([(XP + x, 9.45, z - s), (XP + x + s, 9.45, z), (XP + x, 9.45, z + s), (XP + x - s, 9.45, z)], ma("pr_hvezda", "#FFF3CF", 1., em=2.2))
    SN1, SN2, SV1 = SNIH_[0], SNIH_[1], ma("pr_svetlo", "#FFC46E", em=2.4)
    n = 9
    h_ = lambda i, j: .05 * math.sin(i * 1.7 + j) * (j > 0) * (abs(i - n / 2) > 1) - .03 + .03 * j
    for i in range(n):
        for j in range(8):
            p = lambda a, c: (XP - 5 + 10 * a / n, 1.66 + 1.0 * c, h_(a, c))
            g.poly([p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], (SN1, SN2)[(i + j) % 3 == 0])
    for x, y, w_, h, c in ((-2.6, 8.2, 2.0, 1.7, "#C97B63"), (.3, 8.6, 1.9, 2.1, "#8D9CCB"), (2.8, 8.0, 2.1, 1.6, "#D9B26A")):
        m = ma("pr_dum" + c[1:4], c, .9)
        g.box((XP + x, y, h / 2), (w_, 1.0, h), m)
        for s in (-1, 1):
            g.poly([(XP + x - s * (w_ / 2 + .12), y - .6, h - .06), (XP + x, y - .6, h + .80), (XP + x, y + .6, h + .80), (XP + x - s * (w_ / 2 + .12), y + .6, h - .06)][::s], SN1)
        g.poly([(XP + x - w_ / 2, y - .5, h), (XP + x + w_ / 2, y - .5, h), (XP + x, y - .5, h + .74)], m)
        for u in (-.45, .45):
            g.box((XP + x + u, y - .52, h * .55), (.36, .05, .44), SV1).box((XP + x + u, y - .55, h * .55), (.03, .04, .44), BI).box((XP + x + u, y - .55, h * .55), (.36, .04, .03), BI)
    for x, y, v_ in ((-1.35, 6.2, 1.9), (1.45, 5.4, 1.6), (2.5, 6.4, 2.3), (-2.7, 5.2, 1.5)):
        for i in range(3):
            g.cyl((XP + x, y, v_ * (.12 + .26 * i)), (XP + x, y, v_ * (.52 + .24 * i)), v_ * (.27 - .06 * i), .01, ma("pr_jehlici", "#2F6F62", .9), 8).cyl((XP + x, y, v_ * (.24 + .26 * i)), (XP + x, y, v_ * (.53 + .24 * i)), v_ * (.18 - .045 * i), .01, SN1, 8)
    g.cyl((XP + .66, 4.2, 0), (XP + .66, 4.2, 2.0), .035, .028, CERN, 7).cyl((XP + .66, 4.2, 2.0), (XP + .66, 4.2, 2.28), .075, .11, SV1, 6).cyl((XP + .66, 4.2, 2.28), (XP + .66, 4.2, 2.42), .14, .02, CERN, 6)
    for i in range(9):                                         # stopy v cestičce
        g.box((XP + .10 * (-1) ** i, 2.1 + .42 * i, .012 + .02 * i), (.10, .20, .012), SN2, rz=6 * (-1) ** i)
    hot("predsin", g)
    PRED_SV.append(lampa("Pr_strop", "AREA", (XP + .1, -.1, 2.62), (XP, .7, 0), 0, "#FFD9A8", size=1.2))
    PRED_SV.append(lampa("Pr_venku", "AREA", (XP + 1.6, 4.6, 3.4), (XP, 2.6, 0), 0, "#8FB0FF", size=3.))


predsin()
JINE_SV.extend(PRED_SV)


def doma(t, sv=1.):
    """Zapne předsíň."""
    masle(False)
    scena("byt", ())
    for o, e in zip(PRED_SV, (46 * sv, 80)):
        o.data.energy = e


g = Obj("stinitko")                                            # stínidlo: počátek uprostřed spodního okraje
_LA, _LB = vm("stin", "#FFE0A0", .8, em=.85), vm("stin2", "#E4572E", .6)
for i in range(16):
    f = lambda i, r_, z: (r_ * math.cos(2 * math.pi * i / 16), r_ * math.sin(2 * math.pi * i / 16), z)
    g.poly([f(i, .225, 0), f(i + 1, .225, 0), f(i + 1, .120, .235), f(i, .120, .235)], (_LA, _LB)[i % 4 == 0]).poly([f(i, .223, 0), f(i, .118, .235), f(i + 1, .118, .235), f(i + 1, .223, 0)], _LA)
    g.ball(f(i + .5, .222, -.022), (.013, .013, .020), _LB, 1)
prsten(g, (0, 0, 0), .225, .009, _LB), prsten(g, (0, 0, .235), .121, .008, _LB)
g.cyl((0, 0, .235), (0, 0, .30), .016, .012, CERN, 6)
vc("stinitko", g)
vc("snura", Obj("snura").cyl((0, 0, .30), (0, 0, 1.0), .006, .006, CERN, 5), 0, 0)


# ============================================================================ kalendář, kufry, párek
def kal_list(jm, mesic, cislo, dole, barva):
    g = Obj(jm).box((0, 0, -.29), (.50, .006, .58), PAPIR).box((0, -.005, -.070), (.50, .006, .14), barva)
    text_(g, mesic, .085, 0, -.0095, -.072, PAPIR), text_(g, cislo, .30, 0, -.0045, -.275, INK if dole == "" else CERV)
    if dole:
        g.box((0, -.005, -.500), (.42, .006, .105), ZELE), text_(g, dole, .080, 0, -.0095, -.500, PAPIR)
    else:
        text_(g, "SILVESTR", .070, 0, -.0045, -.500, INK)
    vc(jm, g)


kal_list("kal31", "PROSINEC", "31", "", CERV), kal_list("kal1", "LEDEN", "1", "VOLNO", MODR), kal_list("kal2", "LEDEN", "2", "VOLNO", MODR)
g = Obj("kal_zada").box((0, .012, -.30), (.56, .014, .66), TAR[0])
for i in range(6):
    prsten(g, (-.20 + .08 * i, 0, .012), .022, .005, STRI, 8, "x")
vc("kal_zada", g, .006)
for jm, m, m2 in (("kufr0", vm("kuze", "#9A5B34", .55), vm("kuze2", "#5F3520", .5)), ("kufr1", TAR[1], CERN)):      # počátek v držadle
    g = Obj(jm).box((0, 0, -.27), (.62, .20, .42), m)
    for x in (-.20, .20):
        g.box((x, 0, -.27), (.045, .212, .432), m2).box((x, -.108, -.20), (.06, .012, .05), ZLA_)
    for x in (-.29, .29):
        for z in (-.46, -.08):
            g.box((x, 0, z), (.07, .21, .07), m2)
    for a, c in (((-.08, 0, -.06), (-.07, 0, 0)), ((-.07, 0, 0), (.07, 0, 0)), ((.07, 0, 0), (.08, 0, -.06))):
        g.cyl(a, c, .013, .013, m2, 6)
    vc(jm, g, .010)
g = Obj("koberec_r")                                           # srolovaný koberec na záda
for i in range(12):
    f = lambda i, x, r_=.105: (x, r_ * math.cos(2 * math.pi * i / 12), r_ * math.sin(2 * math.pi * i / 12))
    g.poly([f(i, -.62), f(i, .62), f(i + 1, .62), f(i + 1, -.62)][::-1], TAR[4])
for s in (-1, 1):
    g.poly([f(i, s * .62) for i in range(12)][::-s], PERG)
vc("koberec_r", g)
g = Obj("parek").cyl((0, 0, -.16), (0, 0, .52), .011, .009, DRE, 6)
_P0, _P1 = vm("parek", "#C2542C", .35), vm("parek2", "#6B2413", .5)
_B = [V((-.135 + .27 * i / 8, 0, .545 + .035 * (2 * (i / 8 - .5)) ** 2)) for i in range(9)]
for a, c in zip(_B, _B[1:]):
    g.cyl(a, c, .036, .036, _P0, 9)
for p in (_B[0], _B[-1]):
    g.ball(p, (.036,) * 3, _P0, 2)
for i in (1, 3, 5, 7):
    g.cyl(_B[i] - V((.006, 0, 0)), _B[i] + V((.006, 0, 0)), .0385, .0385, _P1, 9)
vc("parek", g)
g = Obj("sud")                                                 # sud, na kterém Arny sedí
rot(g, [(0, 0), (.20, 0), (.245, .32), (.20, .64), (0, .64)], [DRE] * 4, 12)
for z_, r_ in ((.10, .218), (.54, .218), (.32, .247)):
    g.cyl((0, 0, z_ - .018), (0, 0, z_ + .018), r_ + .004, r_ + .004, KOV, 12)
vc("sud", g)

# ============================================================================ ohnivé koule na řetězu
g = TV.koule_ohen(Obj("koule"), (0, 0, 0), .17)
for i in range(16):
    a = i * 2.4
    z = 1 - 2 * (i + .5) / 16
    g.ball((.128 * math.sqrt(1 - z * z) * math.cos(a), .128 * math.sqrt(1 - z * z) * math.sin(a), .128 * z), (.05, .05, .05), (vm("zhar", "#FF7A1A", em=3.0), vm("zhar2", "#FFC043", em=3.6))[i % 2], 1)
kusy("koule", g, 5)
g = Obj("retez")
for i in range(14):
    g.cyl((0, 0, i / 14), (0, 0, (i + .72) / 14), .013, .013, STRI if i % 2 else CERN, 5)
kusy("retez", g, 5, 0)


def koule(i, ruka_, c):
    """Koule v místě c na řetězu z ruky."""
    a, c = V(ruka_), V(c)
    d = c - a
    dej(f"retez{i}", T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(.01, d.length - .15), 1)))
    dej(f"koule{i}", T(*c) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())


# ============================================================================ co přinesl z moře: krab, chaluhy, ryba; cákanec a lochneska
g, _K = Obj("krab"), vm("krab", "#E8532B", .4)
g.ball((0, 0, .045), (.095, .070, .046), _K, 2).ball((0, -.012, .030), (.080, .062, .036), vm("krab2", "#FFC79A", .5), 1)
for s in (-1, 1):
    g.cyl((s * .030, -.045, .075), (s * .036, -.058, .118), .007, .007, _K, 5).ball((s * .036, -.060, .128), (.021,) * 3, BIL_, 1).ball((s * .036, -.078, .130), (.010,) * 3, CERN, 1)
    g.cyl((s * .080, -.030, .050), (s * .140, -.070, .080), .014, .014, _K, 6).ball((s * .160, -.092, .098), (.038, .030, .030), _K, 1)
    for d in (-1, 1):
        g.cyl((s * .165, -.100, .110), (s * (.160 + d * .022), -.120, .162), .018, .004, _K, 5)
    for i in range(3):
        g.cyl((s * .080, .0 + .026 * i, .035), (s * .135, .012 + .040 * i, .055), .008, .007, _K, 5).cyl((s * .135, .012 + .040 * i, .055), (s * .160, .020 + .050 * i, .0), .007, .004, _K, 5)
g.poly([(-.030, -.074, .040), (.030, -.074, .040), (.0, -.078, .026)][::-1], CERN)
vc("krab", g)
_CH = (vm("chaluha", "#2E7D4F", .3), vm("chaluha2", "#4FA35A", .3))
for k_ in range(2):                                            # pás řas: visí z počátku dolů, k −y se vlní
    g = Obj(f"chaluha{k_}")
    for s_ in range(3):
        n, L_, x0 = 9, (.50, .38, .44)[(s_ + k_) % 3], -.05 + .05 * s_
        f = lambda i, s: (x0 + .018 * math.sin(i * 1.3 + s_ + k_) + s * .020 * (1 - .55 * i / n) * (1 + .35 * math.sin(i * 2.2)), -.012 * s_ - .014 * math.sin(i * 1.1 + s_), -L_ * i / n)
        for i in range(n):
            P_ = [f(i, -1), f(i, 1), f(i + 1, 1), f(i + 1, -1)]
            g.poly(P_, _CH[s_ % 2]).poly(P_[::-1], _CH[s_ % 2])
    g.ball((0, -.004, .004), (.085, .040, .022), _CH[0], 1)
    vc(f"chaluha{k_}", g, 0, .0016)
g = Obj("ryba").ball((0, 0, 0), (.030, .046, .105), vm("ryba", "#7FB4D8", .25, .3), 2).ball((0, -.018, .0), (.022, .034, .080), vm("ryba2", "#E8F2FA", .3), 1)
g.cyl((0, 0, -.095), (0, 0, -.165), .012, .055, vm("ryba", "#7FB4D8"), 4)
for s in (-1, 1):
    g.ball((s * .024, -.012, .060), (.013,) * 3, BIL_, 1).ball((s * .032, -.014, .062), (.007,) * 3, CERN, 1)
vc("ryba", g)
KAPKY = Konfety("kapky", 260, .034, (vm("voda1", "#CFEBFF", .08, em=.25), vm("voda2", "#7FC4F2", .08, em=.12), vm("voda3", "#FFFFFF", .1, em=.45)), 15)
KAPKY2 = Konfety("kapky2", 34, .010, (vm("voda1", "#CFEBFF"), vm("voda2", "#7FC4F2")), 16)      # odkapává z táty
g, q = Obj("cakanec"), random.Random(5)
for v_, (R0, R1, h, m) in enumerate(((.50, .95, .95, vm("voda2", "#7FC4F2")), (.32, .58, 1.30, vm("voda1", "#CFEBFF")))):
    for i in range(15):
        a, da = 2 * math.pi * (i + .5 * v_) / 15, 2 * math.pi / 15
        hh = h * q.uniform(.65, 1.15)
        P_ = [(R0 * math.cos(a - da * .55), R0 * math.sin(a - da * .55), 0), (R0 * math.cos(a + da * .55), R0 * math.sin(a + da * .55), 0), (R1 * math.cos(a), R1 * math.sin(a), hh)]
        g.poly(P_, m).poly(P_[::-1], m).ball((R1 * 1.06 * math.cos(a), R1 * 1.06 * math.sin(a), hh + .10), (.045,) * 3, vm("voda3", "#FFFFFF"), 1)
vc("cakanec", g, 0, 0)
g, _N, _N2 = Obj("nessie"), vm("nessie", "#2E9C82", .45), vm("nessie2", "#A9E6C0", .5)      # lochneska s čepicí; počátek na hladině
_B = [V(p) for p in ((0, .30, -.35), (0, .22, .15), (0, .08, .60), (0, .0, 1.00), (0, -.06, 1.32))]
for a, c, r0, r1 in zip(_B, _B[1:], (.25, .20, .155, .125), (.20, .155, .125, .115)):
    g.cyl(a, c, r0, r1, _N, 10).ball(c, (r1,) * 3, _N, 2)
g.ball((0, -.20, 1.42), (.165, .235, .135), _N, 2).ball((0, -.34, 1.37), (.125, .125, .095), _N, 2).ball((0, -.24, 1.345), (.130, .20, .075), _N2, 2)
for s in (-1, 1):
    g.ball((s * .085, -.24, 1.545), (.058, .055, .062), BIL_, 2).ball((s * .088, -.287, 1.552), (.028, .018, .032), CERN, 1).ball((s * .045, -.455, 1.405), (.014,) * 3, CERN, 1)
g.cyl((-.075, -.425, 1.325), (.0, -.460, 1.308), .008, .008, CERN, 5).cyl((.0, -.460, 1.308), (.075, -.425, 1.325), .008, .008, CERN, 5)
g.cyl((0, -.13, 1.545), (0, -.12, 1.575), .110, .115, KRAM["PIPES"], 12).cyl((0, -.12, 1.575), (.02, -.11, 1.625), .165, .100, TAR[0], 12).ball((.02, -.11, 1.650), (.036,) * 3, CERV, 1)
for i in range(3):
    g.ball((0, .95 + .62 * i, -.10 - .06 * i), (.21 - .03 * i, .30, .30 - .05 * i), _N, 2)
for i in range(6):
    g.poly([(0, .36 - .06 * i, .05 + .17 * i), (0, .52 - .06 * i, .14 + .17 * i), (0, .32 - .06 * i, .22 + .17 * i)], _N2).poly([(0, .36 - .06 * i, .05 + .17 * i), (0, .32 - .06 * i, .22 + .17 * i), (0, .52 - .06 * i, .14 + .17 * i)], _N2)
vc("nessie", g, 0, .005)

# ============================================================================ hodiny s ovcí místo kukačky, svitek „HLEDÁ SE“
g, _D1, _D2 = Obj("hodiny"), vm("hod", "#8A5432", .6), vm("hod2", "#B4744A", .6)
g.box((0, .06, 0), (.46, .16, .54), _D1).cyl((0, -.022, -.045), (0, -.040, -.045), .175, .175, PAPIR, 24)
prsten(g, (0, -.034, -.045), .178, .014, ZLA_, 24, "x")
for i in range(12):
    a = 2 * math.pi * i / 12
    g.box((.145 * math.sin(a), -.043, -.045 + .145 * math.cos(a)), (.014 if i % 3 else .024, .006, .030 if i % 3 else .044), INK, ry=math.degrees(a))
g.box((-.004, -.048, .008), (.020, .006, .118), INK).box((.004, -.053, .026), (.012, .006, .150), CERV).ball((0, -.054, -.045), (.016, .008, .016), ZLA_, 1)
for s in (-1, 1):
    g.poly([(s * .33, -.10, .22), (0, -.10, .52), (0, .16, .52), (s * .33, .16, .22)][::-s], TAR[0]), g.poly([(s * .33, -.10, .19), (0, -.10, .49), (0, .16, .49), (s * .33, .16, .19)][::s], _D1), g.poly([(s * .33, -.10, .19), (s * .33, -.10, .22), (0, -.10, .52), (0, -.10, .49)][::-s], _D2)
    g.cyl((s * .09, -.02, -.27), (s * .09, -.02, -.52 - .10 * (s > 0)), .004, .004, ZLA_, 4).cyl((s * .09, -.02, -.52 - .10 * (s > 0)), (s * .09, -.02, -.64 - .10 * (s > 0)), .020, .030, ZLA_, 8)
g.poly([(-.23, -.02, .27), (.23, -.02, .27), (0, -.02, .47)], _D2).box((0, -.022, .285), (.17, .01, .17), CERN)
vc("hodiny", g)
g = Obj("ovce").cyl((0, .10, 0), (0, -.02, 0), .012, .012, ZLA_, 6)      # počátek v okénku, vyjíždí k −y
for i in range(18):
    a, z = i * 2.4, 1 - 2 * (i + .5) / 18
    g.ball((.075 * math.sqrt(1 - z * z) * math.cos(a), -.03 + .095 * z, .012 + .062 * math.sqrt(1 - z * z) * math.sin(a)), (.036,) * 3, BIL_, 1)
g.ball((0, -.140, .030), (.040, .050, .046), CERN, 2).ball((0, -.118, .080), (.034, .030, .024), BIL_, 1)
for s in (-1, 1):
    g.ball((s * .052, -.128, .040), (.026, .010, .012), CERN, 1).ball((s * .017, -.180, .044), (.013,) * 3, BIL_, 1).ball((s * .017, -.190, .045), (.006,) * 3, CERN, 1)
vc("ovce", g, 0, .0015)
g = Obj("svitek").box((0, 0, 0), (.66, .006, .94), PERG)       # počátek uprostřed
for z in (-.48, .48):
    g.cyl((-.37, -.004, z), (.37, -.004, z), .024, .024, DRE, 8)
    for s in (-1, 1):
        g.ball((s * .385, -.004, z), (.034,) * 3, ZLA_, 1)
text_(g, "HLEDÁ SE", .098, 0, -.006, .385, CERV), text_(g, "PRVNÍ HOST", .056, 0, -.006, .300, INK)
_f = lambda P_, m, y=-.0065: g.poly([(x - .165, y, z - .05) for x, z in P_], m)
_f([(-.055, .235), (.055, .235), (.062, .16), (.040, .085), (-.040, .085), (-.062, .16)], vm("plet", "#E3A57E", .8)), _f([(-.066, .205), (-.058, .250), (.0, .275), (.058, .250), (.066, .205), (.050, .225), (-.050, .225)], INK, -.0085)      # vysněný host: hřívá, vous, ramena, kilt
_f([(-.062, .165), (.062, .165), (.044, .082), (.0, .060), (-.044, .082)], INK, -.0085), _f([(-.024, .150), (.024, .150), (.0, .128)], PAPIR, -.0095)
_f([(-.135, .070), (.135, .070), (.150, -.02), (.085, -.16), (-.085, -.16), (-.150, -.02)], ZELE), _f([(-.095, -.155), (.095, -.155), (.125, -.310), (-.125, -.310)], CERV), _f([(-.085, -.31), (-.025, -.31), (-.030, -.40), (-.080, -.40)], PAPIR), _f([(.025, -.31), (.085, -.31), (.080, -.40), (.030, -.40)], PAPIR)
for s in (-1, 1):
    _f([(s * .025, .195), (s * .046, .195), (s * .046, .178), (s * .025, .178)][::s], INK, -.0095)
for i, tx in enumerate(("VYSOKÝ", "TMAVÝ", "MUŽ")):
    z = .155 - .165 * i
    text_(g, tx, .054, .150, -.006, z + .045, INK), g.box((.150, -.005, z - .035), (.080, .006, .080), INK).box((.150, -.007, z - .035), (.064, .006, .064), PAPIR)
vc("svitek", g)
g = Obj("fajfka")
for a, c in (((-.040, 0, .0), (-.010, 0, -.034)), ((-.010, 0, -.034), (.052, 0, .052))):
    g.cyl(a, c, .013, .013, vm("fajfka", "#1FB55A", .4, em=.5), 6).ball(c, (.013,) * 3, vm("fajfka", ""), 1)
kusy("fajfka", g, 3)

# ============================================================================ hodný Viking: dětská přilba a loď z kartonu na šlích
vc("prilba_k", TV.prilba(Obj("prilba_k"), I4, .92, True))
g, _C, _C2 = Obj("lod_k"), vm("karton", "#D2A36A", .9), vm("karton2", "#B5834B", .9)      # počátek v pase, příď k −y
n = 12
_w = lambda u: .30 * math.sin(math.pi * min(1, max(0, .10 + .80 * u))) ** .7
_z = lambda u: .07 + .42 * abs(2 * u - 1) ** 3.2
f = lambda u, s, q: (s * _w(u) * (1 if q else .62), -.66 + 1.32 * u, _z(u) if q else -.20 + .16 * abs(2 * u - 1) ** 2)
for i in range(n):
    u0, u1 = i / n, (i + 1) / n
    for s in (-1, 1):
        P_ = [f(u0, s, 0), f(u1, s, 0), f(u1, s, 1), f(u0, s, 1)]
        g.poly(P_[::s], (_C, _C2)[i % 2]).poly(P_[::-s], _C2).cyl(f(u0, s, 1), f(u1, s, 1), .012, .012, CERV, 5)
        if 2 < i < 9:                                          # štíty na boku
            c = V(f((u0 + u1) / 2, s, 1)) + V((s * .012, 0, -.10))
            for r_, m, d in ((.060, (CERV, MODR, ZLA_)[i % 3], 0), (.036, BIL_, .006), (.016, STRI, .012)):
                g.cyl(c + V((s * d, 0, 0)), c + V((s * (d + .008), 0, 0)), r_, r_, m, 10)
_B = [V(p) for p in ((0, -.62, .42), (0, -.72, .62), (0, -.74, .80), (0, -.68, .95))]      # dračí krk a hlava
for a, c, r_ in zip(_B, _B[1:], (.070, .060, .056)):
    g.cyl(a, c, r_, r_ * .92, _C, 8).ball(c, (r_ * .92,) * 3, _C, 1)
g.ball((0, -.74, 1.00), (.072, .115, .062), _C, 2).ball((0, -.84, .985), (.052, .060, .042), _C, 1)
for s in (-1, 1):
    g.ball((s * .046, -.78, 1.055), (.026,) * 3, BIL_, 1).ball((s * .050, -.802, 1.058), (.013,) * 3, CERN, 1).cyl((s * .040, -.68, 1.045), (s * .062, -.60, 1.130), .016, .004, ZLA_, 5)
    for i in range(3):
        g.poly([(s * .030 * (1 - .3 * i), -.80 - .028 * i, .955), (s * .030 * (1 - .3 * i), -.82 - .028 * i, .955), (s * .030 * (1 - .3 * i), -.81 - .028 * i, .925)][::s], BIL_)
    g.cyl((s * .085, -.13, .05), (s * .085, -.105, .255), .010, .010, CERV, 5).cyl((s * .085, .13, .05), (s * .085, .080, .255), .010, .010, CERV, 5).cyl((s * .085, -.105, .255), (s * .085, .080, .255), .010, .010, CERV, 5)
for i in range(4):
    g.poly([(0, -.66 - .012 * i, .50 + .11 * i), (0, -.57 - .02 * i, .56 + .11 * i), (0, -.67 - .010 * i, .60 + .11 * i)], CERV).poly([(0, -.66 - .012 * i, .50 + .11 * i), (0, -.67 - .010 * i, .60 + .11 * i), (0, -.57 - .02 * i, .56 + .11 * i)], CERV)
_B = [V(p) for p in ((0, .62, .42), (0, .72, .60), (0, .68, .76), (0, .57, .74), (0, .58, .65))]      # zatočený ocas
for a, c, r_ in zip(_B, _B[1:], (.050, .040, .030, .020)):
    g.cyl(a, c, r_, r_ * .8, _C, 7).ball(c, (r_ * .8,) * 3, _C, 1)
g.cyl((0, .33, -.10), (0, .33, 1.02), .016, .014, DRE, 6).cyl((-.34, .32, .92), (.34, .32, .92), .012, .012, DRE, 6)      # stěžeň a pruhovaná plachta
for i in range(8):
    x0, x1 = -.32 + .08 * i, -.24 + .08 * i
    F = lambda x, v: (x * (1 - .06 * v), .32 - .10 * math.sin(math.pi * v) * (1 - (x / .34) ** 2), .92 - .52 * v)
    for j in range(4):
        P_ = [F(x0, j / 4), F(x1, j / 4), F(x1, (j + 1) / 4), F(x0, (j + 1) / 4)]
        g.poly(P_, (CERV, BIL_)[i % 2]).poly(P_[::-1], (CERV, BIL_)[i % 2])
vc("lod_k", g, 0, .003)

# ============================================================================ dary prvního hosta (počátek dole uprostřed)
g, q = Obj("uhli"), random.Random(2)
rot(g, [(.085, 0), (.120, .145), (.128, .150), (.115, .150)], STRI, 12)
_U = (vm("uhli", "#20202A", .22), vm("uhli2", "#34343F", .3))
for i in range(9):
    a, r_ = i * 2.4, .030 * math.sqrt(i)
    p = V((r_ * math.cos(a), r_ * math.sin(a), .165 + .045 * (1 - i / 9)))
    g.box(p, (.085, .075, .070), _U[i % 2], rz=q.uniform(0, 90), ry=q.uniform(-40, 40), rx=q.uniform(-40, 40))
vc("uhli", g)
g = rot(Obj("sul"), [(0, 0), (.070, 0), (.074, .010), (.074, .165), (.066, .175), (0, .175)], BIL_, 14)
g.cyl((0, 0, .045), (0, 0, .130), .0755, .0755, MODR, 14).cyl((0, 0, .175), (0, 0, .200), .040, .034, MODR, 12)
D.text(g, "SŮL", .062, T(0, 0, .0875) @ RX90, BIL_, lambda p: V((.0775 * math.sin(p.x / .0775), -.0775 * math.cos(p.x / .0775), p.z)))
vc("sul", g)
g, _H = Obj("chleba"), vm("chleba", "#C9823E", .7)
g.ball((0, 0, .058), (.165, .135, .075), _H, 2).box((0, 0, .010), (.24, .19, .020), vm("chleba2", "#9A5B28", .8))
for i in range(4):
    g.cyl((-.085 + .055 * i, -.080, .105), (-.055 + .055 * i, .080, .105), .011, .011, vm("chleba3", "#F0CE94", .8), 5)
vc("chleba", g)
g, _T, _S = Obj("bun"), vm("testo", "#E0A24E", .55), vm("bun", "#2B1712", .6)      # black bun: tmavý ovocný koláč v křehkém těstě
g.box((0, 0, .060), (.30, .165, .120), _T).box((.151, 0, .060), (.006, .140, .096), _S).box((.0, 0, .126), (.31, .175, .016), _T)
for i in range(9):
    g.ball((.155, -.055 + .055 * (i % 3), .030 + .030 * (i // 3)), (.006, .011, .010), (CERV, ZLA_, vm("bun2", "#6B3B2A"))[i % 3], 1)
for i in range(5):
    for s in (-1, 1):
        g.cyl((-.12 + .06 * i - .02 * s, -.070, .136), (-.12 + .06 * i + .02 * s, .070, .136), .006, .006, _H, 4)
g.cyl((-.10, 0, .13), (-.10, 0, .30), .005, .005, DRE, 4).box((.030, 0, .255), (.27, .004, .092), PAPIR)
text_(g, "BLACK BUN", .042, .030, -.004, .255, INK)
vc("bun", g, .006)
g = rot(Obj("whisky"), [(0, 0), (.058, 0), (.062, .010), (.062, .185), (.050, .215), (.024, .240), (.021, .300), (.026, .302), (.026, .314), (0, .314)], [vm("whisky", "#D9811E", .10, em=.35)] * 5 + [ZLA_] * 4, 14)
g.cyl((0, 0, .050), (0, 0, .145), .0632, .0632, PERG, 14).cyl((0, 0, .222), (0, 0, .240), .038, .032, TAR[0], 10)
D.text(g, "WHISKY", .034, T(0, 0, .098) @ RX90, INK, lambda p: V((.0645 * math.sin(p.x / .0645), -.0645 * math.cos(p.x / .0645), p.z)))
for s in (-1, 1):
    g.poly([(0, -.040, .231), (s * .060, -.050, .262), (s * .060, -.050, .205)][::s], TAR[0])
vc("whisky", g)
g = rot(Obj("konzerva"), [(0, 0), (.070, 0), (.073, .004), (.070, .010), (.070, .072), (.073, .078), (.070, .082), (.064, .078), (0, .078)], [STRI] * 3 + [vm("etiketa", "#E94F8A", .4)] + [STRI] * 4, 16)
g.ball((0, -.071, .042), (.026, .005, .014), BIL_, 1).poly([(.020, -.075, .042), (.042, -.072, .056), (.042, -.072, .028)], BIL_)
prsten(g, (0, -.02, .086), .016, .004, STRI, 8)
vc("konzerva", g)

# ============================================================================ Arnyho rok: ušák, koruna, plášť, žezlo, podnos, vějíř
g, _V, _V2 = Obj("usak"), vm("samet", "#A81F3C", .75), vm("samet2", "#C93A56", .75)      # křeslo kouká k −y, sedák ve výšce .46
g.box((0, .02, .31), (.86, .74, .18), _V).box((0, -.03, .43), (.64, .62, .10), _V2)
for i in range(9):                                             # opěradlo se zaoblením
    x = -.32 + .08 * i
    h = 1.22 - .55 * abs(x) ** 1.8
    g.box((x, .33, .40 + h / 2), (.079, .15, h), (_V, _V2)[i % 2 == 0])
for s in (-1, 1):
    g.box((s * .39, -.02, .52), (.14, .68, .30), _V).cyl((s * .39, -.36, .68), (s * .39, .30, .68), .085, .085, _V2, 10).ball((s * .39, -.36, .68), (.086, .035, .086), _V2, 2).ball((s * .39, -.392, .68), (.022,) * 3, ZLA_, 1).box((s * .40, .22, 1.05), (.09, .30, .62), _V)
    for y in (-.28, .30):
        g.cyl((s * .34, y, 0), (s * .36, y, .22), .025, .038, DRE2, 7)
for i in range(6):
    g.ball((-.20 + .20 * (i % 3), .250, .92 + .26 * (i // 3)), (.020,) * 3, ZLA_, 1)
g.box((.0, .16, .60), (.42, .14, .32), TAR[1], rx=-14)         # tartanový polštář
vc("usak", g, .020)
g = Obj("koruna")                                              # počátek na temeni
for i in range(10):
    a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
    f = lambda a, r_, z: (r_ * math.cos(a), r_ * math.sin(a), z)
    P_ = [f(a0, .052, 0), f(a1, .052, 0), f(a1, .058, .035), f((a0 + a1) / 2, .064, .075), f(a0, .058, .035)]
    g.poly(P_, ZLA_).poly(P_[::-1], ZLA_).ball(f((a0 + a1) / 2, .064, .078), (.0075,) * 3, (CERV, MODR)[i % 2], 1)
g.ball((0, 0, .018), (.046, .046, .036), CERV, 2)
prsten(g, (0, 0, .004), .054, .007, BIL_, 14)
vc("koruna", g, 0, .0014)
g = Obj("zezlo").cyl((0, 0, -.12), (0, 0, .20), .007, .006, BIL_, 6)      # žezlo z rybí kosti
for i in range(4):
    g.cyl((-.034 + .004 * i, 0, .03 + .036 * i), (.034 - .004 * i, 0, .03 + .036 * i), .005, .005, BIL_, 5)
g.cyl((0, 0, .19), (0, 0, .27), .034, .012, BIL_, 6).ball((.010, -.022, .215), (.009,) * 3, CERN, 1).cyl((0, 0, -.12), (0, 0, -.16), .008, .034, BIL_, 4)
vc("zezlo", g, 0, .0014)
g = rot(Obj("podnos"), [(0, 0), (.17, 0), (.215, .018), (.222, .018), (.172, -.006), (0, -.006)], STRI, 24)
for s in (-1, 1):
    g.cyl((s * .20, -.05, .012), (s * .25, -.03, .022), .008, .008, ZLA_, 5).cyl((s * .25, -.03, .022), (s * .25, .03, .022), .008, .008, ZLA_, 5).cyl((s * .25, .03, .022), (s * .20, .05, .012), .008, .008, ZLA_, 5)
vc("podnos", g)
g = Obj("vejir").cyl((0, 0, -.16), (0, 0, .34), .013, .011, DRE2, 7)      # vějíř z per
for i in range(7):
    a = rad(-54 + 18 * i)
    p = lambda r_, d: (r_ * math.sin(a + d), -.004 * i, .30 + r_ * math.cos(a + d))
    P_ = [p(.02, 0), p(.24, -.17), p(.40, -.10), p(.44, 0), p(.40, .10), p(.24, .17)]
    m = (vm("pero", "#8E4DE0", .8), vm("pero2", "#C79BFF", .8))[i % 2]
    g.poly(P_, m).poly([V(x) + V((0, .003, 0)) for x in P_[::-1]], m).cyl(V(p(.02, 0)) - V((0, .003, 0)), V(p(.42, 0)) - V((0, .003, 0)), .004, .002, BIL_, 4)
vc("vejir", g, 0, 0)

# ============================================================================ Arny ve Skotsku: tartanový šátek a mašle ze stejné látky
TARM = TV.tartan("skv_tartan_maly", TV.T_CER, "UV", .13)
MASLE = [(o, i, m) for o in LIDE[A] if o.type == "MESH" for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0] == ("kocka_ruzova" if o.name.startswith("Arnymod_") else "kocka_bila")]
assert len(MASLE) == 2
for o, _, _ in MASLE:
    D.uvm(o)


def masle(skotska, je=True):
    """Arnyho mašle: puntíkatá, nebo tartanová; pod korunou se schová."""
    for o, i, m in MASLE:
        o.data.materials[i] = TARM if skotska else m
    for s in "LR":
        A.P["masle." + s].scale = (1, 1, 1) if je else (.001,) * 3


g = Obj("satek")
for i in range(16):
    f = lambda a, r_, z: V((r_ * .073 * math.cos(a), r_ * .066 * math.sin(a), z))
    a_, b_ = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
    g.poly([f(a_, 1.05, -.014), f(b_, 1.05, -.014), f(b_, .98, .014), f(a_, .98, .014)], TARM)
for s in (1, -1):
    g.poly([(-.066, -.040, .004), (0, -.078, .010), (.066, -.040, .004), (.030, -.090, -.050), (0, -.098, -.092), (-.030, -.090, -.050)][::s], TARM)
vc("satek", g, 0, .0014)
g = Obj("pochoden")                                            # pochodeň do ruky: počátek v úchopu
OHEN_P = TV.pochoden(g, (0, 0, -.30), (0, 0, .52))
g = g.done()
D.uvm(g)
kusy("pochoden", g, 4)
g = Obj("bodlak").cyl((0, 0, -.12), (0, 0, .16), .007, .007, ZELE, 6).ball((0, 0, .185), (.034, .034, .036), ZELE, 1)      # květ pro usmířenou
for i in range(14):
    a = 2 * math.pi * i / 14
    g.cyl((.012 * math.cos(a), .012 * math.sin(a), .205), ((.018 + .022 * (i % 2)) * math.cos(a), (.018 + .022 * (i % 2)) * math.sin(a), .262), .007, .002, vm("bodlak", "#A65BE0", .7, em=.15), 4)
for s in (-1, 1):
    g.poly([(0, 0, -.02), (s * .07, -.004, .035), (s * .10, 0, .01), (s * .05, .004, -.03)][::s], ZELE).poly([(0, 0, -.02), (s * .07, -.004, .035), (s * .10, 0, .01), (s * .05, .004, -.03)][::-s], ZELE)
vc("bodlak", g, 0, .0016)
g = Obj("tlapka")                                              # tlapka přes objektiv: polštářky míří k −y, počátek uprostřed dlaně
_HN, _POL = bpy.data.materials["kocka_srst"], vm("polstar", "#F2A0B0", .55, em=.05)
g.ball((0, .02, 0), (.074, .036, .070), _HN, 2).cyl((0, .035, -.02), (.02, .10, -.40), .052, .070, _HN, 10).ball((0, -.012, -.014), (.036, .014, .028), _POL, 2)
for i, (x, z) in enumerate(((-.056, .036), (-.021, .068), (.021, .068), (.056, .036))):
    g.ball((x, .012, z), (.030, .030, .036), _HN, 2).ball((x, -.016, z + .004), (.014, .008, .018), _POL, 1)
vc("tlapka", g, 0, .0016)
vc("uhel_a", Obj("uhel_a").box((0, 0, 0), (.052, .046, .040), _U[0], rz=20, ry=14).box((.006, -.006, .010), (.030, .030, .034), _U[1], rz=50, rx=20), .004, .0014)
SATEK_KDE, SATEK_R = (0, -.106, .288), R4(14, "X")


def kroj_a(koruna=False):
    """Oblékne Arnyho (až po arny())."""
    masle(True, not koruna)
    dej("satek", na_kocce(SATEK_KDE, SATEK_R, "krk2"))
    if koruna:
        dej("koruna", na_kocce((0, -.175, .452), R4(-8, "X") @ Z4(1.35)))


if __name__ == "__main__" and "--" in sys.argv:
    vyst_, co_ = sys.argv[sys.argv.index("--") + 1:][:2]
    if co_ == "pred":
        doma(1.)
        dej("stinitko", T(XP - .62, .55, 2.05)), dej("snura", T(XP - .62, .55, 2.05))
        PRACH.padani(1., (XP, 3.4, 1.5), (3., 3., 3.2), .5, -.2)
        polozit("sk", T(XP + 1.16, 1.22, KOMODA) @ R4(-6))
        arny(1., (XP + .84, 1.27, KOMODA), -4)
        hraj(KD, {**stuj(KD, XP + .02, 1.95, 0), **tvar(1., None, .9)}), hraj(JD, {**stuj(JD, XP - .72, .62, 10), **tvar(1., None, .9)})
        kamera((XP, -2.2, 1.30), (XP, 1.5, 1.12), 58), svetla(1.6, 1.3)
    else:
        sk(5., (), (0, -8, 1.4))
        X = lambda x, z, y=-8.2: T(-9.6 + x, y - .6, z + .10)
        if co_ == "dary":
            for i, n_ in enumerate(("uhli", "sul", "chleba", "bun", "whisky", "konzerva")):
                dej(n_, X(-.62 + .42 * (i % 3), .95 * (1 - i // 3) + .35) @ Z4(1.35))
            dej("podnos", X(.62, 1.35)), dej("vejir", X(.62, .45)), dej("koruna", X(.62, 1.75) @ Z4(1.6)), dej("zezlo", X(.30, 1.75)), dej("krab", X(-.60, 1.78) @ Z4(1.4)), dej("ryba", X(-.18, 1.85)), dej("chaluha0", X(0., 2.1)), dej("parek", X(-.70, .10))
        elif co_ == "velke":
            dej("usak", X(-.45, 0)), dej("lod_k", X(.52, .55) @ R4(35)), dej("hodiny", X(-.55, 1.85)), dej("ovce", X(-.55, 2.135, -8.32)), dej("svitek", X(.32, 1.95)), dej("fajfka0", X(.47, 2.07, -8.23)), dej("prilba_k", X(.55, 1.12))
        elif co_ == "male":
            dej("kal_zada", X(-.42, 2.2)), dej("kal1", X(-.42, 2.2)), dej("kal31", X(.28, 2.2)), dej("kufr0", X(-.42, 1.15)), dej("kufr1", X(.34, 1.15)), dej("koberec_r", X(0., .25)), koule(0, (-10.3, -8.8, 1.45), (-10.3, -8.8, .75)), dej("cakanec", X(1.3, 0, -6.8) @ Z4(.6)), dej("nessie", X(-1.7, 0, -5.9) @ R4(20))
            PLAM.set(5., [(-10.3, -8.8, .80, 2.0)])
        else:
            arny(5., (-9.80, -8.6, .02), 12), kroj_a()
        if co_ == "kocka":
            kamera((-9.45, -10.0, .52), (-9.6, -8.6, .33), 34)
        else:
            kamera((-9.6, -12.6, 1.35), (-9.6, -8.4, 1.22), 40)
        svetla(1.8, 1.4)
    r.resolution_percentage, sc.cycles.samples = 60, 8
    r.filepath = vyst_
    bpy.ops.render.render(write_still=True)
