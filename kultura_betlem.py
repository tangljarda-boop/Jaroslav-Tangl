"""
Věci pro 3. díl „Vánoc napůl“: český betlém s chlévem a ovečkami, katalánský betlém s vesnicí a Kakánkem v koutku, řada Kakánků, smrk, skříň s rozkládacím stromkem,
ozdobená palma, klacky, neonové srdce. Předlohy (mlýn, ovce, skříň, betlémy z korku a mechu) jen pro tvar, vše je postavené znovu z plošek.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_veci import *          # noqa: E402,F403
from kultura_veci import _kor          # noqa: E402
from mathutils import noise          # noqa: E402

SNEHB = mat("w3_snih", "#EEF4FF", .85)
SLAM = [povrch(mat(f"w3_slama{i}", c, .9), 16, tah=(6, 6, 1), barva=.18, relief=.3) for i, c in enumerate(("#E6B95C", "#CF9A3E", "#F0CC78"))]
MECH = [povrch(mat(f"w3_mech{i}", c, .95), 40, barva=.20, relief=.4) for i, c in enumerate(("#6E9A3E", "#5A8433", "#83AE4C"))]
KOREK = [povrch(mat(f"w3_korek{i}", c, .95), 16, barva=.22, relief=.5) for i, c in enumerate(("#9A6A42", "#7E5433", "#B58455"))]
ALOB = povrch(mat("w3_alobal", "#BFD8EC", .16, metal=.85), 26, barva=.05, relief=.7)
MODRA, HNEDA, HNEDA2, VLASY = mat("w3_modra", "#3C6FBE", .8), mat("w3_hneda", "#8B5A34", .85), mat("w3_hneda2", "#6A4024", .85), mat("w3_vlasy", "#4B2D1C", .85)
VLNA, TLAM = mat("w3_vlna", "#F7F0E2", .95), mat("w3_tlama", "#4A3A33", .8)
TEPLO = mat("w3_teplo", "#FFC45E", em=3.2)


# ============================================================================ figurky
def _ovce(g):
    """Ovečka z chomáčů vlny (.10), kouká k −Y."""
    for i, (x, y, z_, r_) in enumerate(((0, -.012, .056, .031), (0, .024, .054, .029), (.015, .004, .062, .023), (-.015, .008, .061, .023), (.013, -.020, .048, .020), (-.013, .030, .047, .020), (0, .046, .056, .013))):
        lump(g, (x, y, z_), (r_, r_ * 1.05, r_ * .92), VLNA, 60 + i, 1, .10)
    for sx_ in (-1, 1):
        for y in (-.024, .026):
            g.cyl((sx_ * .013, y, .034), (sx_ * .014, y, 0), .0062, .0056, TLAM, 6)
        g.ball((sx_ * .0165, -.047, .076), (.0105, .0045, .0050), TLAM, 1).ball((sx_ * .0085, -.0625, .0745), (.0042, .0030, .0046), OKO_B, 1).ball((sx_ * .0085, -.0650, .0745), (.0022, .0016, .0026), OKO_C, 1)
    g.ball((0, -.052, .070), (.0135, .0190, .0150), TLAM, 2)
    lump(g, (0, -.040, .084), (.0150, .0130, .0100), VLNA, 71, 1, .12)


def _klobouk(g, c):
    rot(g, [(0, .004), (.034, .000), (.034, .004), (.018, .006), (.014, .022), (0, .024)], [HNEDA2] * 5, 10, tuple(c))


def _hul(g, c):
    """Pastýřská hůl vedle těla."""
    g.cyl((.030, -.030, .0), (.030, -.030, .118), .0028, .0028, DRE2, 6)
    for a, b in zip(range(0, 180, 36), range(36, 216, 36)):
        P_ = lambda q: (.030 - .010 + .010 * math.cos(rad(q)), -.030, .118 + .010 * math.sin(rad(q)))
        g.cyl(P_(a), P_(b), .0028, .0028, DRE2, 5)


def _beranek(g, c):
    lump(g, tuple(c + V((0, -.002, .004))), (.0185, .0120, .0120), VLNA, 80, 1, .12)
    g.ball(c + V((-.019, -.004, .008)), (.0075, .0070, .0070), TLAM, 1)


def _rouska(g, c):
    """Mariina rouška přes hlavu a ramena."""
    h = c - V((0, 0, .017))
    g.ball(h + V((0, .0062, .0030)), (.0245, .0222, .0262), MODRA, 2).cyl(h + V((0, .010, -.004)), h + V((0, .014, -.058)), .0220, .0285, MODRA, 9)


def _jesle(g):
    for sg in (-1, 1):
        g.box((0, sg * .017, .030), (.074, .006, .034), DRE, rx=sg * -28)
        g.cyl((sg * .031, -.020, 0), (sg * .031, .020, .040), .0038, .0038, DRE2, 5).cyl((sg * .031, .020, 0), (sg * .031, -.020, .040), .0038, .0038, DRE2, 5)
    rr = random.Random(3)
    for i in range(26):
        x, y = rr.uniform(-.034, .034), rr.uniform(-.018, .018)
        g.cyl((x, y, .034), (x + rr.uniform(-.018, .018), y + rr.uniform(-.014, .014), .047), .0022, .0010, SLAM[i % 3], 4)
    g.ball((-.004, -.002, .049), (.0245, .0115, .0098), BIL, 2).ball((.0245, -.002, .0535), (.0098, .0094, .0098), PLET, 2)
    for sg in (-1, 1):
        g.ball((.0245 + sg * .0036, -.0104, .0550), (.0014, .0010, .0008), OKO_C, 1)
    rot(g, [(.0150, -.0010), (.0178, 0), (.0150, .0010), (.0142, 0), (.0150, -.0010)], [ZLATO] * 4, 14, (.0285, -.001, .0650))


OVCE = [dilek(f"R_ovce{i}", _ovce, .0016) for i in range(4)]
PASTYR = [dilek("R_pastyr0", lambda g: panacek(g, telo=HNEDA, telo2=BIL, kalh=HNEDA2, vousy=HERM, vlasy=HERM, pokryv=_klobouk, drzi=_hul), .0016),
          dilek("R_pastyr1", lambda g: panacek(g, telo=ZEL, kalh=HNEDA2, vlasy=VLASY, pokryv=_klobouk, drzi=_beranek), .0016)]


def _rodina(g, X=I4):
    """Marie, Josef a jesličky (doprostřed, čelem k −Y)."""
    panacek(g, X @ T(-.070, .010, 0) @ R4(-24), telo=MODRA, plast=MODRA, telo2=BIL, pokryv=_rouska)
    panacek(g, X @ T(.072, .012, 0) @ R4(24), telo=HNEDA, plast=HNEDA, vousy=VLASY, vlasy=VLASY, drzi=_hul)
    h = Obj("jesle")
    _jesle(h)
    vloz(g, h, X @ T(0, -.030, 0))


# ============================================================================ český betlém: dřevěný chlév s došky, sníh, smrčky (deska .96 × .52)
def _smrcek(g, x, y, z_, h):
    g.cyl((x, y, z_), (x, y, z_ + h * .2), h * .05, h * .05, DRE2, 6)
    for i, (r_, a, b) in enumerate(((.30, .14, .55), (.24, .36, .76), (.16, .58, 1.))):
        g.cyl((x, y, z_ + h * a), (x, y, z_ + h * b), h * r_, .001, JE[i % 3], 9).cyl((x, y, z_ + h * (a + .62 * (b - a))), (x, y, z_ + h * b + .002), h * r_ * .42, .001, SNEHB, 9)


def vyska_cz(x, y):
    return .030 + .016 * math.sin(x * 7 + 1) * math.cos(y * 9) + .050 * max(0, (y - .10) / .16) ** 1.5 * (.5 + .5 * math.sin(x * 6 + 2)) + .02 * max(0, abs(x) - .3) * 3


def _pole(g, f, sir, hl, nx, ny, barva):
    """Zvlněná deska betlému: f = výška, barva(x, y, z) = materiál plošky."""
    P_ = lambda i, j: V((-sir / 2 + sir * i / nx, -hl / 2 + hl * j / ny, f(-sir / 2 + sir * i / nx, -hl / 2 + hl * j / ny)))
    for i in range(nx):
        for j in range(ny):
            q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]
            q = q if (i + j) % 2 else q[1:] + q[:1]
            for tr in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                c = sum(tr, V((0, 0, 0))) / 3
                g.poly(list(tr), barva(c.x, c.y, c.z))
    for a, b in (((0, 0), (nx, 0)), ((nx, 0), (nx, ny)), ((nx, ny), (0, ny)), ((0, ny), (0, 0))):      # boky k desce
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        L_ = [P_(a[0] + (b[0] - a[0]) * s // n, a[1] + (b[1] - a[1]) * s // n) for s in range(n + 1)]
        for p, q in zip(L_, L_[1:]):
            g.poly([V((p.x, p.y, 0)), V((q.x, q.y, 0)), q, p], barva(p.x, p.y, 9))
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=.0002)


def _betlem_cz(g):
    _pole(g, vyska_cz, .96, .52, 26, 14, lambda x, y, z_: SNEHB)
    g.box((0, 0, -.012), (1.0, .56, .030), DRE)
    Z0 = .036
    g.box((0, .06, Z0), (.40, .22, .010), SLAM[0])
    for sx_ in (-1, 1):                                        # kůly, trámy, prkenné stěny
        for y in (-.045, .160):
            g.cyl((sx_ * .185, y, Z0), (sx_ * .185, y, Z0 + .185), .0105, .0095, DRE2, 7)
        g.cyl((sx_ * .185, -.075, Z0 + .185), (sx_ * .185, .185, Z0 + .185), .0095, .0095, DRE2, 7)
        g.cyl((sx_ * .205, -.045, Z0 + .172), (0, -.045, Z0 + .325), .0085, .0085, DRE2, 6)
        for i in range(4):
            g.box((sx_ * .186, .055 + .001 * i, Z0 + .022 + .040 * i), (.008, .205, .034), DRE)
    g.cyl((-.20, -.045, Z0 + .185), (.20, -.045, Z0 + .185), .0095, .0095, DRE2, 7)
    rr = random.Random(8)
    for i in range(11):
        x = -.170 + .034 * i
        g.box((x, .165, Z0 + .085 + .5 * (.16 - abs(x)) * .42), (.031, .009, .17 + (.17 - abs(x)) * .80 + rr.uniform(-.01, .01)), DRE if i % 3 else HNEDA)
    for sg in (-1, 1):                                         # došková střecha po vrstvách
        for j in range(6):
            u = j / 6
            for i in range(9):
                y = -.085 + .034 * i + rr.uniform(-.004, .004)
                c = V((sg * (.232 - .215 * u), y, Z0 + .160 + .168 * u))
                g.box(c, (.075, .033, .020), SLAM[(i * 2 + j) % 3], ry=sg * 38 + rr.uniform(-4, 4))
        for j, (y, s_) in enumerate(((-.02, .16), (.13, .12))):      # sníh na došcích
            lump(g, (sg * (.075 + .03 * j), y, Z0 + .293 - .02 * j), (.075, s_ * .60, .018), SNEHB, 90 + j + sg, 2, .16)
    lump(g, (0, .045, Z0 + .345), (.030, .150, .020), SNEHB, 95, 2, .14)
    _rodina(g, T(0, .035, Z0 + .005))
    for sg, c in ((-1, HNEDA), (1, mat("w3_oslik", "#8C8A88", .9))):      # volek a oslík vykukují
        g.ball((sg * .125, .115, Z0 + .070), (.026, .044, .030), c, 2).ball((sg * .118, .070, Z0 + .092), (.018, .024, .019), c, 2).ball((sg * .116, .048, Z0 + .085), (.013, .010, .012), KREV if sg < 0 else BIL, 1)
        for s2 in (-1, 1):
            g.ball((sg * .118 + s2 * .010, .053, Z0 + .100), (.0028, .0022, .0036), OKO_C, 1)
            g.cyl((sg * .118 + s2 * .013, .074, Z0 + .104), (sg * .118 + s2 * (.026 if sg < 0 else .018), .076, Z0 + (.118 if sg < 0 else .140)), .0052, .0018, BIL if sg < 0 else c, 5)
    g.cyl((0, -.030, Z0 + .185), (0, -.030, Z0 + .172), .0015, .0015, TMA, 4).ball((0, -.030, Z0 + .162), (.0095, .0095, .0125), TEPLO, 1)
    for x, y, h in ((-.40, .17, .30), (-.30, .21, .23), (.33, .20, .27), (.42, .14, .33), (.24, .22, .19)):
        _smrcek(g, x, y, vyska_cz(x, y) - .006, h)
    for i in range(7):                                         # plůtek
        x = .22 + .034 * i
        g.box((x, -.16 + .012 * i, .070), (.009, .006, .062), DRE).box((x + .015, -.154 + .012 * i, .078), (.036, .005, .007), DRE2, rz=19)


KREV = mat("w3_mulec", "#E3B79B", .7)
BET_CZ = dilek("R_betlem_cz", _betlem_cz, .0022)
HV_B = novy(hvezda(Obj("R_betlem_hvezda"), .050, .021, .012, mat("w3_hvezda", "#FFC940", em=2.6), None, 5).done())


def betlem_cz(X, t, skok=(-9.,) * 4, mavni=0.):
    """Český betlém v matici X; skok = časy, kdy poskočí ovečky, mavni = pastýř se pohupuje."""
    BET_CZ.matrix_world = X
    HV_B.matrix_world = X @ T(0, -.060, .448) @ R4(6 * math.sin(t * 1.7))
    for o, (x, y, a), t0 in zip(OVCE, ((-.235, -.105, 40), (-.130, -.165, 12), (-.330, -.035, 66), (.115, -.150, -30)), skok):
        u = (t - t0) / .34
        o.matrix_world = X @ T(x, y, vyska_cz(x, y) + (.055 * 4 * u * (1 - u) if 0 < u < 1 else 0)) @ R4(a, 0, 7 * math.sin(6.283 * u) if 0 < u < 1 else 0)
    for o, (x, y, a) in zip(PASTYR, ((-.395, -.150, 30), (.205, -.075, -40))):
        o.matrix_world = X @ T(x, y, vyska_cz(x, y)) @ R4(a, 0, 7 * mavni * math.sin(t * 8 + x * 9)) @ zv(1.08)
    return [BET_CZ, HV_B, *OVCE, *PASTYR]


# ============================================================================ katalánský betlém: korkové kopce, mech, říčka z alobalu, bílá vesnice (1.20 × .60)
REKA = lambda y: .02 + .085 * math.sin(y * 9.5 + .6)


def vyska_kat(x, y):
    kop = .20 * max(0, (y - .02) / .28) ** 1.4 * (.62 + .38 * math.sin(x * 7.5 + 1.2)) + .10 * math.exp(-((x + .47) ** 2 + (y - .10) ** 2) / .012)
    rek = math.exp(-((x - REKA(y)) / .055) ** 2)
    return max(.014, .030 + kop * (1 - .75 * rek) + .006 * math.sin(x * 23) * math.cos(y * 19) - .016 * rek)


def _zem_kat(x, y, z_):
    if z_ > 1:
        return KOREK[1]
    if abs(x - REKA(y)) < .031:
        return ALOB
    s = abs(vyska_kat(x + .02, y) - vyska_kat(x - .02, y)) + abs(vyska_kat(x, y + .02) - vyska_kat(x, y - .02))
    n = sum(noise.noise(V((x * 8, y * 8, 3))) > h for h in (-.12, .16))      # skvrny mechu a korku, ne šachovnice
    return KOREK[n] if s > .030 else MECH[n]


def _domek(g, x, y, w_, h, rz=0, z_=None):
    """Bílý domek s taškovou střechou."""
    z_ = vyska_kat(x, y) - .012 if z_ is None else z_
    g.box((x, y, z_ + h / 2), (w_, w_ * .8, h), BILA, rz=rz)
    for sg in (-1, 1):
        g.box(V((x, y, z_ + h + .012)) + Rz(rz) @ V((0, sg * w_ * .21, 0)), (w_ * 1.12, w_ * .52, .007), STRE, rz=rz, rx=-sg * 24)
    g.box(V((x, y, z_ + h * .30)) + Rz(rz) @ V((0, -w_ * .405, 0)), (w_ * .24, .004, h * .60), AZU, rz=rz)
    for sg in (-1, 1):
        g.box(V((x, y, z_ + h * .70)) + Rz(rz) @ V((sg * w_ * .28, -w_ * .405, 0)), (w_ * .15, .004, h * .20), TEPLO, rz=rz)


def _betlem_kat(g):
    _pole(g, vyska_kat, 1.20, .60, 44, 24, _zem_kat)
    g.box((0, 0, -.012), (1.24, .64, .030), DRE2)
    for x, y, w_, h, rz in ((-.30, .10, .085, .075, 12), (-.20, .17, .075, .085, -8), (-.35, .20, .080, .080, 20), (-.12, .23, .070, .075, 4), (.20, .22, .080, .080, -14), (.31, .16, .075, .070, -24), (-.26, .26, .060, .10, 0)):
        _domek(g, x, y, w_, h, rz)
    x, y, z_ = -.47, .10, vyska_kat(-.47, .10) - .01             # bílý mlýn na kopečku
    rot(g, [(.040, 0), (.030, .115), (.036, .118), (.036, .126), (0, .165)], [BILA, HNEDA2, HNEDA2, HNEDA2], 10, (x, y, z_))
    g.box((x, y - .036, z_ + .024), (.018, .010, .040), AZU).box((x, y - .034, z_ + .080), (.011, .008, .014), TEPLO)
    for i in range(7):                                         # kamenný můstek
        a = rad(180 - 180 * i / 6)
        g.box((REKA(-.09) + .062 * math.cos(a), -.09, .026 + .030 * math.sin(a)), (.024, .055, .014), KOREK[2], ry=-90 + 180 * i / 6)
    X = T(.375, .045, .036)                                    # jeskyně z korku se svatou rodinou
    for i in range(9):
        a = rad(200 - 220 * i / 8)
        lump(g, tuple(X @ V((.150 * math.cos(a), .055, .035 + .150 * max(0, math.sin(a))))), (.056, .075, .046), KOREK[i % 3], 120 + i, 1, .22)
    g.box(tuple(X @ V((0, .105, .080))), (.27, .010, .16), mat("w3_sero", "#3A261C", .95))
    _rodina(g, X @ T(0, .012, -.004) @ zv(.92))
    g.ball(tuple(X @ V((0, .060, .150))), (.010, .010, .012), TEPLO, 1)
    ST = V((-.155, -.045, vyska_kat(-.155, -.045)))            # stánek s pruhovanou plachtou
    for sx_ in (-1, 1):
        for y in (-.030, .030):
            g.cyl(ST + V((sx_ * .055, y, 0)), ST + V((sx_ * .055, y, .105 + .02 * (y > 0))), .0032, .0032, DRE2, 5)
    for i in range(6):
        g.box(ST + V((-.055 + .022 * i, -.004, .117)), (.0222, .082, .005), CERV if i % 2 else BIL, rx=16)
    g.box(ST + V((0, -.012, .036)), (.110, .036, .052), DRE)
    for i in range(12):
        g.ball(ST + V((-.044 + .0165 * (i % 6), -.020 + .014 * (i // 6), .067)), (.0085,) * 3, mat(f"w3_ovoce{i % 3}", ("#FF8A1E", "#E3202E", "#9BC53D")[i % 3], .6), 1)
    panacek(g, T(*(ST + V((.0, .034, 0)))), telo=CERV, plast=CERV, telo2=BIL, vlasy=VLASY)
    panacek(g, T(-.275, -.115, vyska_kat(-.275, -.115)) @ R4(38), telo=ZLUT, plast=AZU, vlasy=TMA, drzi=lambda g, c: rot(g, [(0, -.004), (.013, -.002), (.018, .010), (0, .012)], [DRE, DRE, ZEL], 9, tuple(c)))
    F = V((.135, -.165, vyska_kat(.135, -.165)))               # rybář u říčky
    panacek(g, T(*F) @ R4(-62), telo=MODRA, kalh=HNEDA2, vousy=VLASY, vlasy=VLASY, pokryv=_klobouk)
    g.cyl(F + V((-.022, -.012, .060)), F + V((-.100, -.045, .125)), .0022, .0012, DRE2, 5).cyl(F + V((-.100, -.045, .125)), F + V((-.100, -.045, .055)), .0007, .0007, BIL, 4)
    g.ball(F + V((-.100, -.045, .048)), (.0050, .0040, .0100), ALOB, 1)
    rr = random.Random(12)
    for i in range(34):                                        # keříky a kamínky
        x, y = rr.uniform(-.56, .56), rr.uniform(-.26, .24)
        if abs(x - REKA(y)) > .055 and not (.18 < x < .58 and -.12 < y < .2) and not (x > .30 and y < -.10):
            lump(g, (x, y, vyska_kat(x, y) + .006), (.016 + .010 * rr.random(),) * 2 + (.014,), LIST[i % 3] if i % 4 else KOREK[2], 140 + i, 1, .2)


BILA = bpy.data.materials["e_dum"]
BET_KAT = dilek("R_betlem_kat", _betlem_kat, .0020)


def _lopaty(g):
    for i in range(4):
        R_ = Ry(90 * i + 20)
        g.cyl((0, -.004, 0), R_ @ V((0, -.004, .105)), .0030, .0024, DRE2, 5)
        for j in range(5):
            g.box(R_ @ V((.011, -.004, .034 + .017 * j)), (.026, .0025, .0032), DRE2, ry=90 * i + 20)
        g.box(R_ @ V((.022, -.004, .068)), (.0030, .0025, .076), DRE2, ry=90 * i + 20)
    g.ball((0, -.006, 0), (.0085,) * 3, DRE2, 1)


LOPATY = dilek("R_lopaty", _lopaty, 0)
PALMICKY = [novy(palma(f"R_palmicka{i}", h, nk, .0085, 7, .105, 0, 4 + i, .0016)) for i, (h, nk) in enumerate(((.21, .03), (.17, -.025), (.24, .035)))]
SKALKA = dilek("R_skalka", lambda g: ([lump(g, c, r_, KOREK[i % 3], 170 + i, 2, .24) for i, (c, r_) in enumerate((((0, 0, .050), (.070, .040, .075)), ((.060, .012, .034), (.050, .036, .050)), ((-.055, .010, .030), (.045, .034, .044))))],
                                       [lump(g, (x, -.036, z_), (.022, .018, .018), LIST[i % 3], 180 + i, 1, .2) for i, (x, z_) in enumerate(((-.045, .014), (.012, .016), (.055, .013), (-.012, .034)))]), .0022)


# ============================================================================ Kakánek (caganer): v podřepu, červená barretina, šerpa, noviny a role papíru
def _barret(g, c):
    rot(g, [(.0225, -.006), (.0232, .004), (.0205, .015)], [TMA, CERV], 11, tuple(c))
    g.cyl(c + V((0, 0, .012)), c + V((.015, .003, .026)), .0205, .0125, CERV, 9).ball(c + V((.018, .003, .024)), (.0125, .0120, .0110), CERV, 1)


def _kakanek(g):
    panacek(g, telo=BIL, kalh=TMA, vlasy=VLASY, pokryv=_barret, drep=True)
    rot(g, [(.0236, .027), (.0246, .033), (.0232, .039)], [CERV] * 2, 11)      # červená šerpa
    for sg in (-1, 1):
        g.ball((sg * .0140, -.0170, .0735), (.0050, .0026, .0036), mat("t_lice", "#F0876A", .8), 1)


KAKAN = dilek("R_kakanek", _kakanek, .0011)
KAK_O = [dilek(f"R_kak_oko{i}", lambda g: g.ball((0, 0, 0), (.0072, .0040, .0088), OKO_B, 2), .0008) for i in range(2)]
KAK_Z = [dilek(f"R_kak_zor{i}", lambda g: g.ball((0, 0, 0), (.0036, .0018, .0045), OKO_C, 2).ball((-.0011, -.0016, .0016), (.0012, .0006, .0012), OKO_L, 1), 0) for i in range(2)]
VICKA = (0., .30, .62, 1.)


def _vicko(z):
    def stav(g):                                               # čepička přes oko, dole seříznutá podle zavření
        g.ball((0, 0, 0), (.0081, .0050, .0098), PLET, 3)
        for v in g.bm.verts:
            v.co.z = max(v.co.z, .0098 - .0196 * z)
    return stav


KAK_V = [[dilek(f"R_kak_vic{i}{j}", _vicko(max(z, .12)), .0006) for i in range(2)] for j, z in enumerate(VICKA)]
KAK_R = dilek("R_kak_role", lambda g: rot(g, [(.006, 0), (.017, 0), (.017, .026), (.006, .026), (.006, 0)], [BIL, BIL, BIL, DRE], 14).box((.017, -.004, .010), (.0012, .018, .020), BIL), .0010)


def kakanek(X, oci=(0., 0.), vicko=.1):
    """Kakánek v matici X; oci = pohled (vpravo, nahoru) −1…1, vicko = zavření."""
    KAKAN.matrix_world = X
    out = [KAKAN]
    n = min(range(4), key=lambda i: abs(VICKA[i] - vicko))
    for i, sg in enumerate((-1, 1)):
        E = X @ T(sg * .0082, -.0192, .0830)
        KAK_O[i].matrix_world, KAK_Z[i].matrix_world, KAK_V[n][i].matrix_world = E, E @ T(.0030 * oci[0], -.0036, .0034 * oci[1]), E
        out += [KAK_V[n][i]] + ([KAK_O[i], KAK_Z[i]] if n < 3 else [])
    return out


# ---------------------------------------------------------------------------- řada Kakánků podle „slavných“ (obecné typy, žádní skuteční lidé) a malý Jar
BRAD = mat("w3_vlasy_jar", "#5B3520", .85)


def _bryle_m(g, h, m=TMA):
    for sg in (-1, 1):
        g.box(h + V((sg * .0088, -.0205, .0042)), (.0150, .0040, .0100), m).box(h + V((sg * .0190, -.008, .0050)), (.0022, .0240, .0030), m)
    g.box(h + V((0, -.0205, .0062)), (.0060, .0032, .0028), m)


def _kuchar(g, c):
    rot(g, [(.0205, -.004), (.0205, .012), (.0290, .020), (.0280, .034), (0, .040)], [BIL] * 4, 10, tuple(c))


def _helma(g, c):
    h = c - V((0, 0, .017))
    g.ball(h + V((0, .0035, .002)), (.0300, .0255, .0300), BIL, 2).ball(h + V((0, -.0125, .001)), (.0200, .0145, .0165), mat("w3_hledi", "#F0A93A", .12, metal=.6), 2)


def _rohy(g, c):
    """Rozcuch rockové hvězdy."""
    for i in range(8):
        a = 6.283 * i / 8
        g.cyl(c + V((.012 * math.cos(a), .012 * math.sin(a) + .004, -.006)), c + V((.030 * math.cos(a), .030 * math.sin(a) + .008, .020)), .0085, .0010, mat("w3_ruzove_vlasy", "#FF4FA0", .7), 5)
    g.cyl(c + V((0, .004, -.004)), c + V((0, .006, .032)), .0095, .0010, mat("w3_ruzove_vlasy", "#FF4FA0", .7), 5)


def _podst(g):
    g.cyl((0, 0, -.008), (0, 0, 0), .040, .037, DRE2, 14)


hh = V((0, -.002, .078))
DRUHY = (lambda g: panacek(g, telo=BIL, kalh=TMA, vlasy=VLASY, pokryv=_barret, drep=True),
         lambda g: panacek(g, telo=CERV, telo2=HERM, kalh=TMA, vousy=HERM, vlasy=HERM, pokryv=_kor, drep=True),
         lambda g: panacek(g, telo=BIL, kalh=mat("w3_kostka", "#8FA3B8", .8), vousy=VLASY, vlasy=VLASY, pokryv=_kuchar, drep=True),
         lambda g: panacek(g, telo=BIL, telo2=mat("w3_panel", "#3A7BD5", .5), kalh=BIL, pokryv=_helma, drep=True),
         lambda g: (panacek(g, telo=TMA, telo2=mat("w3_blesk", "#FFD23A", .5, em=.6), kalh=mat("w3_kuze_f", "#7A2FA0", .4), pokryv=_rohy, drep=True), _bryle_m(g, hh, mat("w3_bryle_r", "#2FB4FF", .2))),
         lambda g: (panacek(g, telo=ZEL, telo2=ZLUT, kalh=BIL, vlasy=TMA, drep=True), g.ball((.050, -.028, .016), (.016,) * 3, BIL, 2), [g.ball((.050 + .0130 * x, -.028 + .0130 * y, .016 + .0130 * z_), (.0058,) * 3, TMA, 1) for x, y, z_ in ((0, -1, 0), (-.8, -.3, .5), (.7, -.5, .5), (0, -.3, .95))]))


def _mini_jar(g):
    """Jarpos coby figurka: černé tričko s bílým znakem, vousy, brýle."""
    panacek(g, telo=TMA, kalh=TMA, vousy=BRAD, vlasy=BRAD, drep=True)
    g.box((-.007, -.0195, .046), (.0060, .0030, .0016), BIL).box((-.0095, -.0195, .0485), (.0016, .0030, .0060), BIL)
    _bryle_m(g, hh, TMA)
    for sg in (-1, 1):
        g.box(hh + V((sg * .0088 - .0030, -.0230, .0062)), (.0040, .0010, .0022), BIL, ry=-24)


RADA = [dilek(f"R_rada{i}", lambda g, f=f: (f(g), _podst(g)), .0010) for i, f in enumerate((*DRUHY, _mini_jar))]
MINI_J = novy(RADA[-1].copy())                                 # druhý kus do ruky
sc.collection.objects.link(MINI_J)
POLICE = dilek("R_police", lambda g: g.box((0, .02, -.020), (1.70, .20, .030), DRE).box((0, -.086, -.020), (1.70, .010, .014), LEDP).box((0, .11, .13), (1.70, .02, .30), mat("w3_police_zada", "#2A2140", .6)), .004, .004)

# ============================================================================ smrk z lesa, skříň a stromek ze skříně
SMRK_V = 2.10


def _smrk(g):
    """Živý smrk, pata kmene v počátku, špička k +Z."""
    g.cyl((0, 0, 0), (0, 0, .42), .060, .048, KURM, 9).cyl((0, 0, -.004), (0, 0, .002), .050, .050, CELO, 9)
    for i in range(7):
        u = i / 6
        z0, rr_, h_, n_ = .30 + 1.32 * u, .60 * (1 - u) + .13 * u, .50 - .14 * u, 15 - i
        sp = [V((rr_ * (1. if a % 2 == 0 else .70) * math.cos(math.pi * a / n_ + i), rr_ * (1. if a % 2 == 0 else .70) * math.sin(math.pi * a / n_ + i), z0 + (-.03 if a % 2 == 0 else .06))) for a in range(2 * n_)]
        vr, st = V((0, 0, z0 + h_)), V((0, 0, z0 + .12))
        for a in range(2 * n_):
            q, q2 = sp[a], sp[(a + 1) % (2 * n_)]
            g.poly([q, q2, vr], JE[(a // 2 + i) % 3]).poly([q2, q, st], JE[2])
            if a % 4 == 0:
                g.poly([q + V((0, 0, .012)), q.lerp(q2, .5) + V((0, 0, .012)), q.lerp(vr, .28) + V((0, 0, .012))], SNEHB)


SMRK = dilek("R_smrk", _smrk, .006)
UMEL = [mat(f"w3_umel{i}", c, .45) for i, c in enumerate(("#1FA38A", "#2CC0A0", "#158070"))]      # plast poznat na první pohled: moc zelený a lesklý
UST = [dilek(f"R_umely{i}", lambda g, r_=r_, n_=n_: [(g.cyl((0, 0, .02), (r_ * math.cos(a), r_ * math.sin(a), -.05), .034, .020, UMEL[j % 3], 6), g.cyl((r_ * .55 * math.cos(a), r_ * .55 * math.sin(a), -.012), (r_ * .80 * math.cos(a + .30), r_ * .80 * math.sin(a + .30), -.02), .024, .012, UMEL[(j + 1) % 3], 5), g.ball((r_ * math.cos(a), r_ * math.sin(a), -.05), (.022,) * 3, UMEL[1], 1)) for j, a in enumerate(np.arange(n_) * 6.283 / n_)], .004) for i, (r_, n_) in enumerate(((.46, 10), (.40, 9), (.33, 8), (.26, 7), (.18, 6), (.10, 5)))]
STOJANEK = dilek("R_umely_stojan", lambda g: (g.cyl((0, 0, .04), (0, 0, 1.50), .014, .012, mat("w3_kov", "#B9C0C8", .3, metal=.7), 8), [g.cyl((0, 0, .06), (.20 * math.cos(a), .20 * math.sin(a), .012), .013, .011, mat("w3_kov", "#B9C0C8", .3, metal=.7), 6) for a in (.5, 2.6, 4.7)], g.ball((0, 0, 1.52), (.035, .035, .070), UMEL[1], 1)), .004)


def umely(X, u):
    """Umělý stromek: u = 0 složený jako deštník, 1 rozložený."""
    STOJANEK.matrix_world = X
    for i, o in enumerate(UST):
        v = ease(min(1, max(0, u * 1.8 - .13 * i)))
        o.matrix_world = X @ T(0, 0, .42 + .20 * i) @ R4(22 * i) @ zv(.16 + .84 * v, .16 + .84 * v, 3.4 - 2.4 * v)
    return [STOJANEK, *UST]


SKR, SKR2 = povrch(mat("w3_skrin", "#C9502E", .55), 9, tah=(1, 1, 5), barva=.10, relief=.15), mat("w3_skrin2", "#F2C14E", .6)
SKRIN = dilek("R_skrin", lambda g: (g.box((0, .26, .06), (1.04, .52, .10), SKR), g.box((0, .51, 1.05), (1.0, .02, 1.9), mat("w3_sero", "#3A261C", .95)), [g.box((sg * .50, .26, 1.05), (.04, .50, 1.9), SKR) for sg in (-1, 1)], g.box((0, .25, 2.02), (1.12, .58, .07), SKR), g.box((0, .24, 2.075), (1.04, .52, .04), SKR2), g.cyl((-.47, .26, 1.78), (.47, .26, 1.78), .012, .012, ZLAT, 7), [g.box((x, .28, 1.45), (.05, .30, .58), m, rz=4) for x, m in ((-.34, AZU), (-.27, CERV), (.36, ZEL))]), .006, .006)


def _dvere_s(sg):
    def stav(g):                                               # závěs v počátku, křídlo míří k ose skříně
        g.box((sg * .25, 0, 0), (.495, .035, 1.86), SKR)
        for z_ in (-.45, .45):
            g.box((sg * .25, -.020, z_), (.38, .012, .74), SKR2).box((sg * .25, -.026, z_), (.30, .012, .30), SKR, ry=45)
        g.ball((sg * .455, -.035, 0), (.022,) * 3, ZLAT, 1)
    return stav


DVERE_S = [dilek(f"R_skrin_dvere{i}", _dvere_s(sg), .005, .004) for i, sg in enumerate((1, -1))]


def skrin(X, u):
    """Skříň v matici X, u = otevření dveří 0–1."""
    SKRIN.matrix_world = X
    for o, sg in zip(DVERE_S, (-1, 1)):
        o.matrix_world = X @ T(sg * .50, 0, 1.05) @ R4(sg * 112 * u)
    return [SKRIN, *DVERE_S]


# ============================================================================ palma ve svátečním
bpy.context.view_layer.update()
LV = [V(v.co) for v in KVET.data.vertices if v.co.z < 1.85 and math.hypot(v.co.x, v.co.y) > .34 and v.co.z > .75]
_r = random.Random(4)
_r.shuffle(LV)
MP = []
for q in LV:
    if all((q - p).length > .21 for p in MP):
        MP.append(q)
KOULE_PAL = dilek("R_palma_banky", lambda g: [(g.ball(q + V((0, 0, -.062)), (.044,) * 3, BAN[i % 4], 2), g.cyl(q + V((0, 0, -.020)), q + V((0, 0, .004)), .010, .010, ZLAT, 6)) for i, q in enumerate(MP[:24])], .003)
KOULE_PAL.matrix_world = T(*KVET.location)
HV_PAL = novy(hvezda(Obj("R_palma_hvezda"), .15, .065, .035, mat("w3_hvezda", "#FFC940", em=2.6), None, 5).done())

# ============================================================================ klacky, mandarinka, nugát, brýle a podium pro hvězdu, srdce, gondola
KLACEK = [dilek(f"R_klacek{i}", lambda g: (g.cyl((0, 0, -.05), (.006, 0, .24), .0145, .0165, KURM2, 7), g.cyl((.006, 0, .23), (-.004, 0, .47), .0165, .0135, KURM2, 7), g.cyl((.004, 0, .30), (.040, -.006, .345), .0080, .0050, KURM2, 5), rot(g, [(.019, .075), (.021, .092), (.019, .110)], [CERV] * 2, 9)), .003) for i in range(3)]
MANDAR = dilek("R_mandarinka", lambda g: (g.ball((0, 0, 0), (.046, .046, .040), povrch(mat("w3_mandarinka", "#FF8A1E", .5), 60, barva=.06, relief=.25), 2), g.ball((.012, 0, .044), (.022, .012, .005), LIST[0], 1)), .003)
NUGAT = [dilek(f"R_nugat{i}", lambda g: (g.box((0, 0, 0), (.17, .034, .085), mat("w3_nugat", "#F3DFB8", .7)), [g.ball((-.062 + .031 * (j % 5), -.017, -.022 + .044 * (j // 5)), (.013, .005, .009), DRE, 1) for j in range(10)], g.box((.052, 0, 0), (.075, .038, .089), CERV), g.box((.052, 0, 0), (.020, .0385, .0895), ZLAT)), .003, .004) for i in range(2)]
BREJLE_P = dilek("R_pol_bryle", lambda g: ([g.box((sg * .062, 0, 0), (.108, .016, .060), TMA).box((sg * .040, -.0085, .012), (.026, .004, .012), BIL, ry=-20) for sg in (-1, 1)], g.box((0, 0, .018), (.05, .014, .014), TMA), [g.box((sg * .122, .06, .016), (.010, .13, .012), TMA) for sg in (-1, 1)]), .003)
PODIUM = dilek("R_podium", lambda g: (rot(g, [(0, .30), (.52, .30), (.55, .28), (.55, .16), (.70, .16), (.73, .14), (.73, 0)], [CERV, ZLAT, CERV, CERV, ZLAT, CERV], 22), [g.ball((.555 * math.cos(a), .555 * math.sin(a), .22), (.020,) * 3, SVET[i % 4], 1) for i, a in enumerate(np.arange(26) * 6.283 / 26)]), .005)
SRD = [(.5 * .98 * math.sin(a) ** 3, .5 * (.8125 * math.cos(a) - .3125 * math.cos(2 * a) - .125 * math.cos(3 * a) - .0625 * math.cos(4 * a))) for a in np.linspace(0, math.pi, 26)]
SRD_L, SRD_P = neon("R_srdce_l", [[(-x, z_) for x, z_ in SRD]], 1., MODR, .024), neon("R_srdce_p", [SRD], 1., ORAN, .024)
Z_SRD = zare("R_srdce_zar", RUZ, 0., .6)
novy(SRD_L[0], SRD_P[0], Z_SRD[0])
GONDOLA = dilek("R_gondola", lambda g: (g.box((0, 0, 0), (3.1, .74, .07), mat("w3_kov", "#B9C0C8", .3, metal=.7)), [g.cyl((x, y, 0), (x, y, .52), .018, .018, ZLUT, 6) for x in (-1.5, -.5, .5, 1.5) for y in (-.35, .35)], [g.cyl((-1.5, y, z_), (1.5, y, z_), .016, .016, ZLUT, 6) for y in (-.35, .35) for z_ in (.27, .52)], [g.cyl((x, 0, .0), (x, 0, 6.), .012, .012, TMA, 5) for x in (-1.53, 1.53)]), .006)
DARKY = [novy(DAREK[i % 6].copy()) for i in range(16)]
for o_ in DARKY:
    sc.collection.objects.link(o_)


if __name__ == "__main__":                                     # list věcí: blender … -- číslo
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0"]
    r.resolution_percentage, sc.cycles.samples = int(os.environ.get("SCALE", 36)), 2
    okoli(1.2)
    svetla(KLIC=110, KLIC2=130)
    x0, z0 = argv[0], .80
    from kultura_dil2 import STOL_TV
    if x0 == "0":
        STOL_TV.matrix_world = T(-.62, -1.0, .34)
        scena((), [STOL_TV, *betlem_cz(T(-.62, -1.05, .785), 1.)], bez=("gauc", "C_cesko"))
        kamera((-.62, -2.15, 1.18), (-.62, -1.0, .97), 44)
        na_tvar((-.9, -2.0, 1.5), (-.62, -1.0, .9), 5)
    elif x0 == "1":
        X = T(.72, -1.0, .785)
        BET_KAT.matrix_world, LOPATY.matrix_world = X, X @ T(-.47, .058, vyska_kat(-.47, .10) + .105)
        for o, (x, y) in zip(PALMICKY, ((.07, .16), (-.42, -.02), (.52, .20))):
            o.matrix_world = X @ T(x, y, vyska_kat(x, y) - .01)
        SKALKA.matrix_world = X @ T(.44, -.155, .03)
        STOL_TV.matrix_world = T(.72, -1.0, .34)
        KAK_R.matrix_world = X @ T(.50, -.265, .03)
        scena((), [STOL_TV, BET_KAT, LOPATY, *PALMICKY, SKALKA, KAK_R, *kakanek(X @ T(.45, -.235, .03) @ R4(0), (.6, .3))], bez=("gauc", "C_spanelsko"))
        kamera((.72, -2.30, 1.30), (.72, -1.0, .90), 46)
        na_tvar((.4, -2.0, 1.6), (.72, -1.0, .9), 6)
    elif x0 == "2":
        POLICE.matrix_world = T(0, -.60, 1.0)
        for i, o in enumerate(RADA):
            o.matrix_world = T(-.60 + .20 * i, -.62, 1.003) @ zv(1.35)
        scena((), [POLICE, *RADA], bez=("gauc",))
        kamera((0, -2.55, 1.16), (0, -.6, 1.07), 40)
        na_tvar((-.3, -2.0, 1.5), (0, -.6, 1.05), 7)
    elif x0 == "3":
        scena((), [*skrin(T(.45, -.35, 0), 1.), *umely(T(1.15, -1.3, 0), 1.), HV_PAL, KOULE_PAL], bez=("gauc",))
        HV_PAL.matrix_world = T(1.88, .72, 2.33)
        kamera((.6, -5.0, 1.3), (.75, 0, 1.15), 56)
    elif x0 == "4":
        SMRK.matrix_world = T(-.55, -1.3, .20) @ R4(0, 0, -86)
        for o, a in zip((SRD_L, SRD_P), (0, 0)):
            o[0].matrix_world = T(0, YG - .3, 2.1)
            o[1].default_value = 2.2
        Z_SRD[0].matrix_world, Z_SRD[1].default_value = T(0, YG - .24, 2.1) @ zv(.9), .3
        PODIUM.matrix_world = T(.62, -.6, 0)
        rek = poleno(T(.62, -.95, .30) @ zv(.9))
        BREJLE_P.matrix_world = T(.62, -.95, .30) @ zv(.9) @ T(0, -.050, .373)
        MANDAR.matrix_world, NUGAT[0].matrix_world = T(-.2, -2.2, .06), T(0.05, -2.2, .06)
        for i, o in enumerate(KLACEK):
            o.matrix_world = T(-.7 + .15 * i, -2.1, .05) @ R4(0, 20)
        scena((), [SMRK, SRD_L[0], SRD_P[0], Z_SRD[0], PODIUM, *rek, BREJLE_P, MANDAR, NUGAT[0], *KLACEK], bez=("gauc", "C_cesko", "C_spanelsko"))
        kamera((-.1, -5.0, 1.3), (-.1, 0, 1.0), 56)
    elif x0 == "5":
        X = T(.72, -1.0, .785)
        BET_KAT.matrix_world, SKALKA.matrix_world, KAK_R.matrix_world = X, X @ T(.44, -.155, .03), X @ T(.50, -.265, .03)
        scena((), [BET_KAT, SKALKA, KAK_R, *kakanek(X @ T(.45, -.235, .03), (.6, .3))], bez=("gauc", "C_spanelsko"))
        kamera((1.17, -1.72, .98), (1.17, -1.2, .885), 34)
        na_tvar((.9, -1.8, 1.2), (1.17, -1.2, .88), 1.6)
    elif x0 == "6":
        POLICE.matrix_world = T(0, -.60, 1.0)
        for i, o in enumerate(RADA):
            o.matrix_world = T(-.60 + .20 * i, -.62, 1.003) @ zv(1.35)
        scena((), [POLICE, *RADA], bez=("gauc",))
        kamera((.50, -1.25, 1.12), (.50, -.6, 1.07), 40)
        na_tvar((.2, -1.5, 1.4), (.5, -.6, 1.05), 2.5)
    r.filepath = f"{os.environ['POSTEL_OUT']}/betlem{x0}.png"
    bpy.ops.render.render(write_still=True)
