"""
Silvestrovská tabule: všechno jídlo a pití ze zadání (chlebíčky, jednohubky, pomazánky, rolády, plněná vajíčka, koleno, klobásy, závitky, masové kuličky, polévky, listové těsto,
topinky, cukroví, řezy, brownies, dezerty ve skle, sekt, víno, svařák, punč a nealko). Předlohy jen pro tvary a barvy, vše je vymodelované znovu.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from silvestr_svet import *          # noqa: E402,F403
from silvestr_svet import Ohen, STOPY      # noqa: E402,F401

TY, TZ, TW, TD = -1.02, .78, 2.36, 1.04                        # střed stolu (y), výška desky, šířka, hloubka


def jm(n, c, rough=.7, em=.06, sss=0, **kw):
    """Materiál jídla: špetka vlastního světla, ať je v párty šeru vidět."""
    m = mat("j_" + n, c, rough, em=em, **kw)
    if sss:
        bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = sss, .01
    return m


KUR_, STR_, BRSAL, SUNKA, SALAM, TUK = jm("kurka", "#C4843A"), jm("strida", "#F6E6C2", .9), jm("salat", "#F4E19A", .5), jm("sunka", "#F39BA0", .45, sss=.2), jm("salam", "#B0302C", .5), jm("tuk", "#F6D9CF", .5)
BILEK, ZLOUT, OKUR, PAPR_, PETR, SYR = jm("bilek", "#FFFBF0", .4, .12), jm("zloutek", "#FFB81F", .5, .14), jm("okurka", "#5F8F2E", .4), jm("paprika", "#E63A26", .35), jm("petrzel", "#3E9B3A", .7), jm("syr", "#FFCB47", .5, sss=.2)
OLIV, OLIV2, TALR, TALRZ, PRKN = jm("oliva", "#8E9A35", .3), jm("oliva2", "#2A2236", .25), mat("j_talir", "#FBF7EF", .18, em=.05), mat("j_talir_zl", "#E8B343", .25, metal=.8, em=.05), povrch(mat("j_prkno", "#9A6336", .5, em=.04), 20, (.3, 3, 3), .16, .2)
MASO, MASO2, KNOF, HOR, KREN = jm("maso", "#A8491F", .3), jm("maso2", "#6E2A14", .35), jm("cesnek", "#FFF6E0", .6), jm("horcice", "#E0A21E", .4), jm("kren", "#FFFDF2", .8, .12)
JATRA, RYBA, BYL, CIB = jm("jatra", "#B98A68", .6), jm("ryba", "#F7B39A", .6), jm("byl", "#A9C96A", .6), jm("cibule", "#C66AA0", .4)
TESTO, TESTO2, COKO, COKO2, CUKR, MARM = jm("testo", "#DE9A3C", .5), jm("testo2", "#B26A20", .55), jm("coko", "#4A2413", .35), jm("coko2", "#6E3A1E", .4), jm("cukr", "#FFFDF8", .9, .12), jm("marmelada", "#D2202E", .15, .12)
SKLJ = sklo("j_sklo", okraj="#FFF3D0", sila=.55, lesk=.05)
SEKT_L, VINO_L, SVAR_L, DZUS_L, PUNC_L = jm("sekt", "#FFD25A", .1, .5), jm("vino", "#8E1030", .1, .2), jm("svarak", "#A01734", .1, .25), jm("dzus", "#FF8A1E", .1, .35), jm("punc", "#E8486A", .1, .35)
LAHZ, LAHV, ZLF = mat("j_lahev", "#1F5A3C", .12, em=.04), mat("j_lahev_v", "#2A1024", .12, em=.04), mat("j_folie", "#F2B63C", .25, metal=.8, em=.12)
rj = random.Random(31)


def talir(g, x, y, r_=.12, z=0., zl=True):
    rot(g, [(0, .004), (r_ * .62, .004), (r_ * .70, .010), (r_, .022), (r_ * 1.0, .016), (r_ * .66, 0), (0, 0)], [TALR, TALR, TALRZ if zl else TALR, TALR, TALR, TALR], 18, (x, y, z))


def miska_(g, x, y, r_, h, m, z=0., mat_=None):
    """Miska s náplní."""
    rot(g, [(0, 0), (r_ * .55, 0), (r_ * .9, h * .5), (r_, h), (r_ * .92, h), (r_ * .80, h * .72), (0, h * .78)], [mat_ or TALR] * 5 + [m], 14, (x, y, z))


def lupinek(g, c, rx, ry, m, tl=.004, rz=0, n=10, naklon=(0, 0)):
    """Plátek: zploštělý válec s možným náklonem."""
    R = (Rz(rz) @ Rx(naklon[0]) @ Ry(naklon[1])).to_4x4()
    g._m(bmesh.ops.create_cone(g.bm, cap_ends=True, segments=n, radius1=1, radius2=1, depth=tl, matrix=T(*c) @ R @ Matrix.Diagonal((rx, ry, 1, 1))), m)


def snitka(g, x, y, z, rz, druh, v=1.):
    """Chlebíček z veky; druh: 0 šunka a vajíčko, 1 tresčí játra, 2 salám a sýr, 3–6 pomazánky (bramborová, vajíčková, česneková, rybí)."""
    X = T(x, y, z) @ Rz(rz).to_4x4() @ zv(v)
    h = Obj("x")
    rot(h, [(0, 0), (1, 0), (1.03, .006), (1, .015), (0, .015)], [STR_, KUR_, KUR_, STR_], 14)
    for q in h.bm.verts:
        q.co.x, q.co.y = q.co.x * .052, q.co.y * .034
    poma = (BRSAL, JATRA, jm("maslo", "#FFEFA8"), BRSAL, jm("vajp", "#FFD75A", .6), jm("cesp", "#FBF6E4", .6), RYBA)[druh]
    h.ball((0, 0, .016), (.046, .029, .012), poma, 1)
    if druh == 0:
        for i in range(3):                                     # nařasená šunka
            h.cyl((-.030 + .010 * i, -.020 + .004 * i, .030), (-.026 + .010 * i, .018, .034), .009, .010, SUNKA, 6)
        lupinek(h, (.012, -.004, .030), .017, .015, BILEK, .005, 0, 10, (18, 0)), h.ball((.012, -.005, .033), (.009, .008, .004), ZLOUT, 1)
        for i in range(3):
            h.box((.034, -.010 + .008 * i, .031), (.017, .004, .006), OKUR, rz=-24 + 20 * i)
        h.box((-.004, .017, .034), (.020, .005, .004), PAPR_, rz=20).ball((.022, .014, .032), (.007, .006, .005), PETR, 1)
    elif druh == 1:
        for i in range(8):
            a = i * .785
            h.cyl((.013 * math.cos(a), .012 * math.sin(a), .030), (.013 * math.cos(a + .785), .012 * math.sin(a + .785), .030), .003, .003, CIB, 4)
        lupinek(h, (-.024, 0, .032), .014, .013, jm("citron", "#FFE23A", .4, .14), .004, 0, 9, (30, 20)), h.ball((.026, .004, .030), (.008, .008, .006), PETR, 1).ball((0, 0, .029), (.007, .007, .005), OLIV2, 1)
    elif druh == 2:
        for i in range(2):
            lupinek(h, (-.016 + .020 * i, .0, .030 + .003 * i), .020, .019, SALAM, .004, 0, 10, (12, -14))
        h.box((.028, 0, .032), (.022, .020, .006), SYR, rz=30, rx=16).ball((.010, -.016, .034), (.008, .008, .007), OLIV, 1)
    else:
        q = (jm("mrkev", "#F08A2C"), ZLOUT, PETR, PETR)[druh - 3]
        for i in range(7):
            h.box((rj.uniform(-.030, .030), rj.uniform(-.016, .016), .029), (.007, .005, .005), q if i % 2 else (OKUR, BILEK, BYL, KNOF)[druh - 3], rz=rj.uniform(0, 90))
        lupinek(h, (.0, .0, .032), .011, .010, (OKUR, BILEK, KNOF, jm("citron", "#FFE23A"))[druh - 3], .004, 0, 9, (16, 0))
    for f in h.bm.faces:                                       # přenese díl na místo
        f.material_index += 1000
    ms = h.mats
    g.mats += [m for m in ms if m not in g.mats]
    for f in h.bm.faces:
        f.material_index = g.mats.index(ms[f.material_index - 1000])
    h.bm.transform(X)
    me = bpy.data.meshes.new("dil")
    h.bm.to_mesh(me)
    h.bm.free()
    g.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def spiralka(g, c, r_, tl, m1, m2, osa="y", oto=2.3, n=22, b=None):
    """Plátek rolády: dvoubarevná spirála na kolečku; stojí nebo leží (osa z)."""
    q = (lambda a, r0, d: (c[0] + r0 * math.cos(a), c[1] + d, c[2] + r0 * math.sin(a))) if osa == "y" else (lambda a, r0, d: (c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a), c[2] + d))
    if osa == "y":
        g.cyl((c[0], c[1] - tl / 2, c[2]), (c[0], c[1] + tl / 2, c[2]), r_, r_, b or m1, 14)
    else:
        g.cyl((c[0], c[1], c[2] - tl / 2), (c[0], c[1], c[2] + tl / 2), r_, r_, b or m1, 14)
    s = 1 if osa == "z" else -1
    for i in range(n):
        u, v = i / n, (i + 1) / n
        a0, a1, r0, r1 = u * oto * 6.283, v * oto * 6.283, r_ * (.10 + .80 * u), r_ * (.10 + .80 * v)
        w_ = r_ * .12
        p = [q(a0, r0 - w_, s * (tl / 2 + .001)), q(a0, r0 + w_, s * (tl / 2 + .001)), q(a1, r1 + w_, s * (tl / 2 + .001)), q(a1, r1 - w_, s * (tl / 2 + .001))]
        g.poly(p if osa == "z" else p[::-1], m2)


# ============================================================================ jednotlivé mísy (počátek = střed na desce)
def j_chlebicky(g, x, y):
    g.box((x, y, .010), (.44, .25, .018), PRKN)                # samotné chlebíčky jsou zvlášť (SNITKY), aby mohly mizet


def j_pomazanky(g, x, y):
    """Veka se čtyřmi pomazánkami a praporky, ať se ví, co je co."""
    g.box((x, y, .010), (.42, .23, .018), PRKN)
    for i in range(4):
        for j in (0, 1):
            snitka(g, x - .148 + .098 * i, y + .050 - .100 * j, .019, -6 + 12 * j, 3 + i, .98)
        c = V((x - .148 + .098 * i, y + .050, .045))
        g.cyl(c, c + V((0, 0, .062)), .0016, .0016, PRKN, 4).box(c + V((.015, 0, .052)), (.030, .002, .019), (jm("p0", "#F08A2C", em=.3), jm("p1", "#FFC52E", em=.3), jm("p2", "#6FC24A", em=.3), jm("p3", "#38B8FF", em=.3))[i])


def j_jednohubky(g, x, y):
    talir(g, x, y, .135)
    for i in range(10):
        a, d = i * 2.4, .095 * math.sqrt((i + .6) / 10)
        c = V((x + d * math.cos(a), y + d * math.sin(a), .014))
        g.box(c + V((0, 0, .013)), (.026, .026, .024), (SYR, STR_)[i % 3 == 2], rz=i * 27)
        if i % 3 == 0:
            g.ball(c + V((0, 0, .037)), (.013, .013, .012), (OLIV, jm("hrozno", "#7A2C5C", .2))[i % 2], 1)
        elif i % 3 == 1:
            lupinek(g, c + V((0, 0, .029)), .016, .016, SALAM, .007), g.ball(c + V((0, 0, .041)), (.011,) * 3, OLIV2, 1)
        else:
            lupinek(g, c + V((0, 0, .028)), .015, .013, OKUR, .006), g.ball(c + V((0, 0, .040)), (.011,) * 3, jm("rajce", "#E8291F", .2, .1), 1)
        g.cyl(c + V((0, 0, .03)), c + V((.004, 0, .085)), .0014, .0014, PRKN, 4).ball(c + V((.004, 0, .088)), (.0055,) * 3, (jm("p3", "#38B8FF"), jm("pr", "#FF3FA0", em=.3), jm("p1", "#FFC52E"))[i % 3], 1)


def j_vajicka(g, x, y):
    talir(g, x, y, .125)
    for i in range(7):
        a, d = i * 1.047, 0 if i == 6 else .078
        c = V((x + d * math.cos(a), y + d * math.sin(a), .024))
        g.ball(c, (.032, .025, .018), BILEK, 1), lupinek(g, c + V((0, 0, .010)), .029, .022, BILEK, .010, 0, 12)
        for r_, z in ((.017, .019), (.012, .027), (.006, .034)):
            g.cyl(c + V((0, 0, z - .005)), c + V((0, 0, z + .005)), r_, r_ * .7, ZLOUT, 7)
        g.ball(c + V((0, 0, .041)), (.005,) * 3, (PAPR_, PETR)[i % 2], 1)


def j_roladky(g, x, y):
    """Sýrová roláda: špalek a nakrájená kolečka – jedna se šunkou, druhá s bylinkami."""
    g.box((x, y, .010), (.34, .24, .018), PRKN)
    g.cyl((x - .145, y + .055, .053), (x - .02, y + .070, .053), .033, .033, SYR, 14)
    spiralka(g, (x + .0, y + .052, .053), .033, .012, SYR, SUNKA)
    for i in range(4):
        spiralka(g, (x + .045 + .033 * i, y + .045 - .020 * i, .050 - .003 * i), .032, .011, SYR, SUNKA)
    for i in range(5):
        spiralka(g, (x - .12 + .062 * i, y - .058 - .012 * (i % 2), .026 + .002 * i), .031, .012, jm("syrb", "#FFF3C8", .5, .1), PETR, "z")


def j_uzeniny(g, x, y):
    talir(g, x, y, .135)
    for i in range(9):
        a = i * .698
        lupinek(g, (x + .082 * math.cos(a), y + .082 * math.sin(a), .024 + .001 * i), .031, .031, SALAM, .004, math.degrees(a), 11, (10, 16))
        for j in range(3):
            g.ball((x + .082 * math.cos(a) + .014 * math.cos(j * 2.1), y + .082 * math.sin(a) + .014 * math.sin(j * 2.1), .029 + .001 * i), (.0045, .0045, .002), TUK, 1)
    for i in range(5):                                         # růžičky ze šunky
        a = i * 1.257
        g.cyl((x + .028 * math.cos(a), y + .028 * math.sin(a), .020), (x + .034 * math.cos(a + .3), y + .034 * math.sin(a + .3), .055), .014, .020, (SUNKA, jm("sunka2", "#E97F88", .45))[i % 2], 7)
    g.ball((x, y, .050), (.012,) * 3, OLIV, 1)


def j_koleno(g, x, y):
    """Pečené vepřové koleno s křenem a hořčicí."""
    rot(g, [(0, .004), (.13, .004), (.165, .020), (.200, .026), (.196, .018), (.14, 0), (0, 0)], [TALR, TALR, TALRZ, TALR, TALR, TALR], 20, (x, y, 0))
    c = V((x - .012, y + .02, .105))
    vs = bmesh.ops.create_icosphere(g.bm, subdivisions=2, radius=1)["verts"]
    for v in vs:
        n = v.co.normalized()
        k_ = 1 + .05 * math.sin(9 * n.x + 5 * n.y) + .04 * math.sin(11 * n.z)
        v.co = c + Ry(-24) @ V((n.x * .125 * k_ * (1 - .16 * n.x), n.y * .098 * k_, n.z * .092 * k_))
    g._m({"verts": vs}, KOLE)
    for i in range(7):                                         # naříznutá kůrka: mřížka po povrchu
        for sg in (-1, 1):
            P = []
            for j in range(7):
                u, v_ = -.66 + .22 * i + sg * .10 * (j - 3), -.72 + .24 * j
                if u * u + v_ * v_ < .80:
                    P.append(c + Ry(-24) @ V((u * .127 * (1 - .16 * u), v_ * .100, .093 * math.sqrt(1 - u * u - v_ * v_))))
            for p, q in zip(P, P[1:]):
                g.cyl(p, q, .0042, .0042, MASO2, 4)
    d = Ry(-24) @ V((1, 0, 0))
    g.cyl(c + d * .10, c + d * .205, .021, .019, KNOF, 8).ball(c + d * .212 + V((0, .012, 0)), (.022,) * 3, KNOF, 1).ball(c + d * .212 + V((0, -.012, .004)), (.021,) * 3, KNOF, 1)
    lump(g, (x - .115, y - .095, .040), (.040, .034, .024), KREN, 5, 2, .18)      # hromádka křenu
    for i in range(9):
        g.box((x - .115 + rj.uniform(-.03, .03), y - .095 + rj.uniform(-.025, .025), .060 + rj.uniform(-.008, .006)), (.022, .003, .003), KREN, rz=rj.uniform(0, 180), ry=rj.uniform(-30, 30))
    miska_(g, x + .115, y - .095, .036, .034, HOR, .012)
    for i in range(5):
        g.box((x - .03 + .022 * i, y - .135 + .004 * (i % 2), .030), (.018, .012, .010), (OKUR, PAPR_, jm("mrkev", "#F08A2C"))[i % 3], rz=20 * i)


KOLE = povrch(jm("koleno", "#B4551D", .22, .10), 14, barva=.20, relief=.30, drs=(.12, .4))


def j_klobasy(g, x, y):
    talir(g, x, y, .135)
    KL, KL2 = jm("klobasa", "#B23A1A", .28, .08), jm("klobasa2", "#8E2A12", .3)
    for j, (dy, z, f) in enumerate(((.045, .036, 0), (-.005, .036, .2), (-.052, .036, -.1), (.020, .072, .4))):
        n = 8
        P = [V((x - .095 + .19 * i / n, y + dy + .026 * math.sin(math.pi * i / n + f), z)) for i in range(n + 1)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            r_ = lambda i: .0185 * (.55 if i in (0, n) else 1)
            g.cyl(a, b, r_(i), r_(i + 1), KL if i % 3 else KL2, 8)
        for e in (P[0], P[-1]):
            g.ball(e, (.010,) * 3, KL2, 1)
    miska_(g, x + .02, y - .112, .034, .030, HOR, .016)


def j_zavitky(g, x, y):
    """Šunkové závitky s křenovou šlehačkou a masové kuličky na jednom oválu."""
    talir(g, x, y, .145)
    for i in range(4):
        a = V((x - .095 + .040 * i, y - .035, .036))
        b = a + V((.012, .115, 0))
        g.cyl(a, b, .017, .017, (SUNKA, jm("sunka2", "#E97F88", .45))[i % 2], 9)
        for e, s in ((a, -1), (b, 1)):
            g.ball(e + V((0, s * .004, 0)), (.013, .010, .013), KREN, 1)
        g.box(a + V((.005, .055, .017)), (.036, .008, .004), PETR)
    KU_ = povrch(jm("kulicka", "#7E3A1C", .5), 40, barva=.2, relief=.5)
    for i in range(7):
        a, d = i * 2.4, .030 * math.sqrt(i)
        g.ball((x + .085 + d * math.cos(a) * .7, y + d * math.sin(a), .038 + (.030 if i == 0 else 0)), (.0205,) * 3, KU_, 1)
    g.ball((x + .085, y, .092), (.010, .010, .007), PETR, 1)


def j_polevky(g, x, y):
    """Zelňačka, česnečka, cibulačka."""
    for i, (dx, dy, m) in enumerate(((-.135, .0, jm("zelnacka", "#D9702A", .15, .14)), (0, .035, jm("cesnecka", "#F2D98A", .15, .14)), (.135, .0, jm("cibulacka", "#B8792E", .15, .14)))):
        a, b = x + dx, y + dy
        g.cyl((a, b, 0), (a, b, .008), .062, .070, (jm("m0", "#2F6BE0", .3), jm("m1", "#1FA88A", .3), jm("m2", "#D8324A", .3))[i], 14)
        miska_(g, a, b, .062, .058, m, .006, (jm("m0", "#2F6BE0", .3), jm("m1", "#1FA88A", .3), jm("m2", "#D8324A", .3))[i])
        z = .054
        if i == 0:                                             # zelí, klobása, smetana
            for j in range(7):
                g.box((a + rj.uniform(-.034, .034), b + rj.uniform(-.034, .034), z), (.026, .004, .004), jm("zeli", "#F4E9B8"), rz=rj.uniform(0, 180))
            for j in range(3):
                lupinek(g, (a + .022 * math.cos(j * 2.1), b + .022 * math.sin(j * 2.1), z + .003), .011, .011, SALAM, .005)
            g.ball((a, b, z + .002), (.012, .012, .005), KREN, 1)
        elif i == 1:                                           # krutony, pažitka, stroužek
            for j in range(6):
                g.box((a + .028 * math.cos(j * 1.05), b + .028 * math.sin(j * 1.05), z + .003), (.013, .013, .010), TESTO, rz=30 * j)
            g.ball((a, b, z + .003), (.009, .012, .008), KNOF, 1)
            for j in range(8):
                g.box((a + rj.uniform(-.03, .03), b + rj.uniform(-.03, .03), z + .002), (.006, .003, .002), PETR)
        else:                                                  # plátek s rozpečeným sýrem
            lupinek(g, (a, b, z + .005), .036, .030, KUR_, .010, 20, 12), g.ball((a, b, z + .010), (.032, .026, .006), SYR, 1).cyl((a + .024, b - .02, z + .010), (a + .036, b - .040, z - .004), .006, .003, SYR, 6)


def j_nakladane(g, x, y):
    """Sklenice okurek, miska oliv, cibulky a papriky."""
    g.cyl((x - .075, y + .02, .004), (x - .075, y + .02, .120), .046, .046, SKLJ, 14).cyl((x - .075, y + .02, .120), (x - .075, y + .02, .136), .048, .048, ZLF, 14)
    for i in range(7):
        a = i * .9
        g.cyl((x - .075 + .026 * math.cos(a), y + .02 + .026 * math.sin(a), .012), (x - .075 + .022 * math.cos(a), y + .02 + .022 * math.sin(a), .100), .011, .010, (OKUR, jm("okurka2", "#7FAE3C", .4), PAPR_)[i % 3], 7)
    miska_(g, x + .035, y + .03, .046, .036, OLIV)
    for i in range(12):
        a, d = i * 2.4, .034 * math.sqrt((i + .5) / 12)
        g.ball((x + .035 + d * math.cos(a), y + .03 + d * math.sin(a), .038 + .008 * (i < 4)), (.0115, .0095, .0095), (OLIV, OLIV2)[i % 2], 1)
        if i % 2 == 0:
            g.ball((x + .035 + d * math.cos(a), y + .03 + d * math.sin(a) - .009, .040 + .008 * (i < 4)), (.0035,) * 3, PAPR_, 1)
    miska_(g, x - .005, y - .062, .040, .030, KNOF)
    for i in range(8):
        a, d = i * 2.4, .028 * math.sqrt((i + .5) / 8)
        g.ball((x - .005 + d * math.cos(a), y - .062 + d * math.sin(a), .033), (.0110,) * 3, (jm("cibulka", "#FFF3D8", .3), CIB)[i % 3 == 0], 1)


def j_misky(g, x, y):
    """Pomazánky do misek, krekry a tyčinky k namáčení."""
    for i, (dx, dy, m, q) in enumerate(((-.085, .05, BRSAL, jm("mrkev", "#F08A2C")), (.0, .06, jm("vajp", "#FFD75A", .6), PETR), (-.045, -.03, RYBA, PETR))):
        miska_(g, x + dx, y + dy, .042, .038, m, 0, (jm("m0", "#2F6BE0", .3), jm("m2", "#D8324A", .3), jm("m1", "#1FA88A", .3))[i])
        g.ball((x + dx, y + dy, .034), (.030, .030, .012), m, 1)
        for j in range(5):
            g.box((x + dx + rj.uniform(-.02, .02), y + dy + rj.uniform(-.02, .02), .046), (.006, .004, .003), q, rz=rj.uniform(0, 90))
    g.cyl((x + .085, y + .045, 0), (x + .085, y + .045, .075), .030, .036, SKLJ, 12)      # tyčinky ve sklenici
    for i in range(11):
        a = i * 2.4
        r_ = .020 * math.sqrt((i + .5) / 11)
        g.cyl((x + .085 + r_ * math.cos(a), y + .045 + r_ * math.sin(a), .006), (x + .085 + 1.9 * r_ * math.cos(a), y + .045 + 1.9 * r_ * math.sin(a), .150 + .012 * math.sin(i * 3)), .0034, .0034, TESTO2, 5)
    for i in range(7):                                         # krekry
        lupinek(g, (x + .030 + .017 * i, y - .055 + .004 * math.sin(i * 2), .024), .024, .024, jm("krekr", "#F0B85A", .6), .005, 0, 8, (0, 66))


def j_listove(g, x, y):
    """Košík z trouby: tyčinky, šneci, šátečky a zapečené topinky."""
    rot(g, [(0, 0), (.125, 0), (.160, .042), (.150, .044), (.115, .010), (0, .010)], [jm("kosik", "#B07A3E"), jm("kosik2", "#8C5A28"), jm("kosik", "#B07A3E"), jm("kosik2", "#8C5A28"), jm("ubrousek", "#D8324A")], 16, (x, y, 0))
    for i in range(4):
        spiralka(g, (x - .085 + .042 * (i % 2), y + .055 - .046 * (i // 2), .040 + .008 * i), .027, .018, TESTO, TESTO2, "z", 1.9)
    for i in range(3):                                         # šátečky s marmeládou
        c = V((x + .060, y + .060 - .052 * i, .040 + .008 * i))
        g.box(c, (.050, .050, .014), TESTO, rz=45 + 8 * i).ball(c + V((0, 0, .008)), (.011, .011, .006), MARM, 1)
        for a in range(4):
            q = c + V((math.cos(a * 1.571 + .1 * i), math.sin(a * 1.571 + .1 * i), 0)) * .022 + V((0, 0, .010))
            g.ball(q, (.011, .011, .006), TESTO2, 1)
    for i in range(6):                                         # kroucené tyčinky opřené o okraj
        a, b = V((x - .11 + .022 * i, y - .040, .050)), V((x - .085 + .024 * i, y - .150, .082))
        for j in range(5):
            u, v = j / 5, (j + 1) / 5
            g.cyl(a.lerp(b, u), a.lerp(b, v), .0095, .0065, (TESTO, TESTO2)[(i + j) % 2], 5)
    for i in range(3):                                         # topinky se sýrem a česnekem
        c = V((x + .085 + .014 * i, y - .060 - .022 * i, .062 + .010 * i))
        g.box(c, (.072, .058, .013), KUR_, rz=12 * i, rx=20).box(c + Rz(12 * i) @ V((0, -.003, .009)), (.062, .050, .008), SYR, rz=12 * i, rx=20)
        g.ball(c + V((.01, 0, .016)), (.006,) * 3, KNOF, 1).ball(c + V((-.014, .006, .016)), (.005,) * 3, PETR, 1)


def j_sladke(g, x, y):
    """Třípatrový stojan: cukroví, drobné řezy a brownies, dezerty ve skle."""
    for r_, z in ((.150, .0), (.115, .125), (.078, .235)):
        talir(g, x, y, r_, z + .012), g.cyl((x, y, z), (x, y, z + .014), .02, .02, TALRZ, 8)
    g.cyl((x, y, .01), (x, y, .315), .006, .006, TALRZ, 7).ball((x, y, .325), (.014,) * 3, TALRZ, 1)
    for i in range(8):                                         # brownies a barevné řezy
        a = i * .785
        c = V((x + .105 * math.cos(a), y + .105 * math.sin(a), .046))
        if i % 2:
            g.box(c, (.040, .040, .030), COKO, rz=45 * i).box(c + V((0, 0, .017)), (.040, .040, .005), COKO2, rz=45 * i).ball(c + V((0, 0, .022)), (.007, .006, .005), jm("orech", "#C89A5C"), 1)
        else:
            for j, m in enumerate((COKO2, KREN, MARM, KREN)):
                g.box(c + V((0, 0, -.012 + .009 * j)), (.036, .044, .009), m, rz=45 * i)
    for i in range(9):                                         # linecké, rohlíčky, pracny
        a = i * .698
        c = V((x + .080 * math.cos(a), y + .080 * math.sin(a), .160))
        if i % 3 == 0:
            lupinek(g, c, .019, .019, TESTO, .008, 0, 8), g.ball(c + V((0, 0, .004)), (.008, .008, .004), MARM, 1)
        elif i % 3 == 1:
            for j in range(5):
                b = -1.1 + .55 * j
                g.ball(c + Rz(math.degrees(a)) @ V((.016 * math.cos(b), .018 * math.sin(b), .002)), (.0085 - .0016 * abs(j - 2),) * 3, CUKR, 1)
        else:
            g.ball(c, (.017, .013, .010), COKO2, 1).ball(c + V((0, 0, .007)), (.012, .009, .004), CUKR, 1)
    for i in range(3):                                         # dezerty ve skle
        a = i * 2.094 + .5
        c = V((x + .045 * math.cos(a), y + .045 * math.sin(a), .262))
        for j, m in enumerate((COKO, KREN, (MARM, ZLOUT, PUNC_L)[i], KREN)):
            g.cyl(c + V((0, 0, .013 * j)), c + V((0, 0, .013 * (j + 1))), .017 + .001 * j, .018 + .001 * j, m, 9)
        g.ball(c + V((0, 0, .056)), (.008,) * 3, (jm("malina", "#E0245A", .4, .1), PETR, jm("boruvka", "#3A4AA0", .4))[i], 1)


def lahev(g, x, y, z, m, m_et, h=.30, r_=.040, folie=ZLF, kr=.42):
    rot(g, [(0, 0), (r_, 0), (r_, h * .52), (r_ * .82, h * .62), (r_ * .36, h * .74), (r_ * .34, h * .92), (r_ * .44, h * .93), (r_ * .44, h * 1.0), (0, h * 1.0)], [m, m, m, folie if kr > .4 else m, folie, folie, folie, folie], 14, (x, y, z))
    g.cyl((x, y, z + h * .14), (x, y, z + h * .42), r_ * 1.025, r_ * 1.025, m_et, 14)


def sklenka(g, x, y, z, m, druh="f", plna=.8):
    """f = flétna na sekt, v = víno, h = hrnek svařáku, n = nealko s brčkem."""
    if druh in "fv":
        P = [(.024, 0), (.024, .003), (.004, .006), (.0035, .066), (.012, .076), (.021, .110), (.020, .170)] if druh == "f" else [(.028, 0), (.028, .003), (.004, .006), (.004, .070), (.020, .082), (.034, .110), (.028, .150)]
        rot(g, P, SKLJ, 10, (x, y, z))
        z0, z1, r0, r1 = (.078, .078 + .085 * plna, .012, .0195) if druh == "f" else (.084, .084 + .040 * plna, .018, .030)
        g.cyl((x, y, z + z0), (x, y, z + z1), r0, r1, m, 10)
        if druh == "f":
            for i in range(4):
                g.ball((x + .008 * math.cos(i * 2), y + .008 * math.sin(i * 2) - .008, z + z0 + .018 * (i + 1)), (.0022,) * 3, CUKR, 1)
    elif druh == "h":
        HR = jm("hrnek", "#D8324A", .3)
        rot(g, [(0, 0), (.034, 0), (.038, .078), (.034, .078), (.031, .066), (0, .066)], [HR] * 4 + [m], 13, (x, y, z))
        for i in range(6):
            a, b = math.pi * (i / 6 - .5), math.pi * ((i + 1) / 6 - .5)
            g.cyl((x + .036 + .022 * math.cos(a), y, z + .040 + .024 * math.sin(a)), (x + .036 + .022 * math.cos(b), y, z + .040 + .024 * math.sin(b)), .0055, .0055, HR, 5)
        lupinek(g, (x - .008, y - .006, z + .072), .021, .021, jm("pomeranc", "#FF9A1E", .3, .16), .005, 0, 12, (16, 10)), g.cyl((x + .012, y + .01, z + .060), (x + .026, y + .02, z + .118), .0045, .0045, COKO2, 6)
        hvezda(g, .010, .004, .003, COKO, T(x - .006, y - .010, z + .078) @ Rx(80).to_4x4(), 8)
    else:
        g.cyl((x, y, z), (x, y, z + .110), .026, .030, SKLJ, 12).cyl((x, y, z + .004), (x, y, z + .092), .023, .027, m, 12)
        lupinek(g, (x + .028, y, z + .108), .019, .019, jm("pomeranc", "#FF9A1E", .3, .16), .004, 0, 11, (90, 0)), g.cyl((x - .006, y, z + .02), (x - .030, y, z + .165), .0034, .0034, jm("pr", "#FF3FA0", em=.3), 6)


def j_piti(g, x, y):
    """Sekt v kbelíku s ledem, víno, punč v míse, svařák, džus."""
    KB = mat("j_kbelik", "#DDE4EE", .16, metal=.9, em=.05)
    a, b = x - .13, y + .05
    rot(g, [(0, 0), (.062, 0), (.082, .125), (.088, .130), (.080, .130), (.074, .100), (0, .100)], [KB] * 5 + [jm("led", "#DDF2FF", .15, .25)], 16, (a, b, 0))
    for i in range(9):
        g.box((a + .050 * math.cos(i * 2.4) * math.sqrt((i + 1) / 9), b + .050 * math.sin(i * 2.4) * math.sqrt((i + 1) / 9), .112), (.024, .024, .022), jm("led", "#DDF2FF", .15, .25), rz=i * 33, rx=i * 21)
    lahev(g, a, b, .035, LAHZ, jm("etiketa", "#FFF3D0"), .30, .038)
    lahev(g, x + .0, y + .085, 0, LAHV, jm("etiketa2", "#E9DABF"), .29, .034, jm("kapsle", "#8E1030"))
    miska_(g, x + .125, y + .055, .078, .080, PUNC_L, 0, SKLJ)      # punč
    for i in range(4):
        lupinek(g, (x + .125 + .038 * math.cos(i * 1.6), y + .055 + .038 * math.sin(i * 1.6), .066), .016, .016, jm("pomeranc", "#FF9A1E", .3, .16), .004, 0, 10)
    for i in range(2):
        sklenka(g, x + .055 + .070 * i, y - .065, 0, VINO_L, "v")


SEZNAM_J = ((j_chlebicky, -.90, -.36), (j_jednohubky, -.505, -.36), (j_vajicka, -.20, -.37), (j_zavitky, .115, -.355), (j_pomazanky, .48, -.36), (j_misky, .86, -.34),
            (j_roladky, -.93, -.05), (j_uzeniny, -.60, -.045), (j_koleno, -.21, .02), (j_klobasy, .20, -.03), (j_nakladane, .52, -.02), (j_listove, .90, .02),
            (j_sladke, -.93, .33), (j_polevky, -.52, .33), (j_piti, .30, .32))


def _stul(g):
    UB, UB2 = povrch(mat("s_ubrus", "#1E2C78", .8, em=.05), 60, barva=.06, relief=.25), mat("s_ubrus_st", "#17225E", .85, em=.04)
    HV = mat("s_hvezda", "#FFC23E", .3, metal=.6, em=.30)
    g.box((0, TY, TZ - .012), (TW, TD, .024), UB)
    n = 44                                                     # řasený převis ubrusu
    P = [(-TW / 2 - .01 + (TW + .02) * i / n, TY - TD / 2 - .010 - .012 * (i % 2)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]):
        g.poly([(a, b, TZ), (a, b - .022, TZ - .46), (c, d - .022, TZ - .46), (c, d, TZ)], UB if b < d else UB2)
        g.poly([(a, b - .024, TZ - .44), (a, b - .024, TZ - .47), (c, d - .024, TZ - .47), (c, d - .024, TZ - .44)], HV)
    for sg in (-1, 1):
        P = [(sg * (TW / 2 + .010 + .012 * (i % 2)), TY - TD / 2 - .01 + (TD + .02) * i / 18) for i in range(19)]
        for (a, b), (c, d) in zip(P, P[1:]):
            q = [(a, b, TZ), (a, b, TZ - .46), (c, d, TZ - .46), (c, d, TZ)]
            g.poly(q if sg < 0 else q[::-1], UB if abs(a) > abs(c) else UB2)
        for y in (TY - .42, TY + .42):
            g.cyl((sg * 1.05, y, 0), (sg * 1.05, y, TZ - .02), .030, .036, DR2, 8)
    for i in range(23):
        x, z = -1.10 + 2.2 * (i + .5) / 23, TZ - (.12, .30, .21)[i % 3] - .02 * math.sin(i * 4)
        hvezda(g, *((.034, .014) if i % 2 else (.022, .009)), .004, HV, T(x, TY - TD / 2 - .044, z) @ Ry(i * 31).to_4x4())
    for i in range(40):                                        # zlaté hvězdičky a konfety rozsypané po stole
        x, y = rj.uniform(-1.12, 1.12), TY + rj.uniform(-.48, .48)
        if i % 2:
            hvezda(g, .012, .005, .002, HV, T(x, y, TZ + .003) @ Rx(90).to_4x4())
        else:
            lupinek(g, (x, y, TZ + .002), .007, .007, (jm("kf0", "#FF3FA0", em=.3), jm("kf1", "#38B8FF", em=.3), jm("kf2", "#22E6C0", em=.3))[i // 2 % 3], .002, 0, 6)


def _jidlo(g):
    h = Obj("h")
    for f, x, y in SEZNAM_J:
        f(h, x, y)
    sklenka(h, -.17, .33, 0, SEKT_L), sklenka(h, -.235, .38, 0, SEKT_L), sklenka(h, -.105, .40, 0, SEKT_L)
    sklenka(h, .62, .33, 0, SVAR_L, "h"), sklenka(h, .74, .37, 0, SVAR_L, "h"), sklenka(h, .90, .36, 0, DZUS_L, "n"), sklenka(h, 1.02, .30, 0, PUNC_L, "n")
    h.bm.transform(T(0, TY, TZ))
    g.mats += h.mats
    me = bpy.data.meshes.new("dil")
    h.bm.to_mesh(me)
    h.bm.free()
    g.bm.from_mesh(me)


STUL, JIDLO = dilek("S_stul", _stul, 0), dilek("S_jidlo", _jidlo, 0)
JIDLO.visible_shadow = True
SNITKY = []                                                    # osm chlebíčků na prkénku; Arnymod jich během večera pár ukradne
for i, d_ in enumerate((0, 1, 0, 2, 0, 1, 2, 0)):
    SNITKY.append(dilek(f"S_snitka{i}", lambda g: snitka(g, 0, 0, 0, 0, d_, 1.02), 0))
    SNITKY[i].matrix_world = T(-1.055 + .105 * (i % 4), TY - .36 + (.055 if i < 4 else -.060), TZ + .019) @ Rz(8 * (-1) ** i).to_4x4()
PARA = [zare(f"S_para{i}", "#FFF2DC", .5, 1.6) for i in range(3)]      # pára z polévek
for q in PARA:
    novy(q[0])


def tabule(t, para=1., pryc=()):
    """Stůl s jídlem a párou nad polévkami (volat po kamera()); pryc = čísla chlebíčků, které už někdo snědl."""
    for i, q in enumerate(PARA):
        zavoj(q, (-.655 + .135 * i, TY + .345 + .03 * (i == 1), TZ + .16 + .012 * math.sin(t * 2 + i)), (.055, 1, .13), .85 * para, t * .7 + 3 * i)
    return [STUL, JIDLO] + [o for i, o in enumerate(SNITKY) if i not in pryc] + ([q[0] for q in PARA] if para > 0 else [])


if __name__ == "__main__":                                     # zkušební pohledy na tabuli
    argv = sys.argv[sys.argv.index("--") + 1:]
    sc.cycles.samples = 3
    os.makedirs(os.environ["POSTEL_OUT"], exist_ok=True)
    t = 1.35
    okoli(t)
    for co in argv:
        svetla(ROL["noc"], KLIC=150, VYPLN=34)
        if co == "cely":
            r.resolution_x, r.resolution_y, r.resolution_percentage = 1500, 900, 100
            kamera((0, -3.35, 2.05), (0, TY, .80), 28)
        else:
            r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1080, 80
            x = float(co)
            kamera((x, -2.30, 1.42), (x, TY - .06, .80), 33)
        scena((), ROL["noc"].set(1., t=t) + tabule(t), bez=("O_",))
        r.filepath = f"{os.environ['POSTEL_OUT']}/jidlo_{co}.png"
        bpy.ops.render.render(write_still=True)
