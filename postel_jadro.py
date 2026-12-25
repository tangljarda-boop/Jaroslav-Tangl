"""Jádro pro postel_scena.py: stavba ložnice a její světla (postavy, kamera a pomocníci jsou v jadro3d.py)."""
from jadro3d import *          # noqa: F403

nacti("Jarpos")
nacti("Arnymod")


# ============================================================================ LOŽNICE (barvy výhradně z obou palet uživatele a jejich odstínů)
random.seed(5)
TOP = .52                                                     # horní plocha matrace
PETROL, OCEL, ORANZ, ZLUTA, BEZ = "#345564", "#6E8DA2", "#CA833B", "#E8CA58", "#D0BAAD"
Z1, Z2, Z3, Z4 = (mat(f"zelen{i}", c) for i, c in enumerate(("#2C6145", "#A9A754", "#87A56F", "#768F82")))
ZED, SOKL = mat("zed", PETROL), mat("sokl", BEZ)
PODL = [mat(f"prkno{i}", c, .3) for i, c in enumerate(("#9C6430", "#8E5828", "#A86D36", "#86532A"))]          # lakované – odlesky
DREVO, DREVO2, BILA, TMAVA = mat("drevo", ORANZ, .42), mat("drevo_tm", "#8A5426", .42), mat("bila", "#F1E4D8"), mat("tmava", "#1E2A33")
MATR, ORA, ZLU, OCE, BEZO = mat("matrace", "#E9DACB"), mat("oranz", ORANZ), mat("zluta", ZLUTA), mat("ocel", OCEL), mat("bezova", BEZ)
MOS = mat("mosaz", "#E0B24C", .25, metal=.8)
ZX0, ZX1, ZY = -2.45, 2.25, 1.32
p = Obj("Podlaha")
x, i = ZX0 - .02, 0
while x < ZX1:
    y = -5 + (i % 3) * -.5
    while y < ZY:
        p.box((x + .095, y + .74, -.02), (.186, 1.476, .04), PODL[random.randrange(4)])
        y += 1.48
    x += .19
    i += 1
p.box((0, -1.8, -.05), (6, 7, .02), TMAVA).done()
z = Obj("Zdi")                                                # zadní, pravá a levá zeď s oknem, světlý sokl
OKY, OKZ, OKS, OKV = .15, 1.62, 1.15, 1.25
z.box(((ZX0 + ZX1) / 2, ZY + .05, 1.6), (ZX1 - ZX0, .1, 3.2), ZED).box((ZX1 + .05, -1.8, 1.6), (.1, 6.3, 3.2), ZED)
z.box((ZX0 - .05, (-4.95 + OKY - OKS / 2) / 2, 1.6), (.1, OKY - OKS / 2 + 4.95, 3.2), ZED).box((ZX0 - .05, (OKY + OKS / 2 + ZY) / 2, 1.6), (.1, ZY - OKY - OKS / 2, 3.2), ZED)
z.box((ZX0 - .05, OKY, (OKZ - OKV / 2) / 2), (.1, OKS, OKZ - OKV / 2), ZED).box((ZX0 - .05, OKY, (OKZ + OKV / 2 + 3.2) / 2), (.1, OKS, 3.2 - OKZ - OKV / 2), ZED)
for hh, ss, dd in ((.45, .9, .02), (.93, .05, .04), (.06, .12, .035)):
    z.box(((ZX0 + ZX1) / 2, ZY - dd / 2, hh), (ZX1 - ZX0, dd, ss), SOKL).box((ZX1 - dd / 2, -1.8, hh), (dd, 6.3, ss), SOKL).box((ZX0 + dd / 2, -1.8, hh), (dd, 6.3, ss), SOKL)
z.done()
Obj("Strop").box(((ZX0 + ZX1) / 2, -1.8, 3.2), (ZX1 - ZX0, 6.4, .06), SOKL).done()
w = Obj("Okno")
for dy, dz, sy, sz in ((-OKS / 2, 0, .07, OKV + .07), (OKS / 2, 0, .07, OKV + .07), (0, -OKV / 2, OKS, .07), (0, OKV / 2, OKS, .07), (0, 0, .045, OKV), (0, .12, OKS, .045)):
    w.box((ZX0, OKY + dy, OKZ + dz), (.09, sy, sz), BILA)
w.box((ZX0 + .1, OKY, OKZ - OKV / 2 - .05), (.24, OKS + .25, .045), BILA)
w.cyl((ZX0 + .12, OKY - OKS / 2 - .3, OKZ + OKV / 2 + .2), (ZX0 + .12, OKY + OKS / 2 + .3, OKZ + OKV / 2 + .2), .015, .015, MOS, 6)
for sg in (-1, 1):                                            # závěsy skládané do záhybů
    for j in range(6):
        w.box((ZX0 + (.1 if j % 2 else .135), OKY + sg * (OKS / 2 + .24 - j * .075), OKZ - .12), (.03, .085, 1.72), ORA, rz=18 * (1 if j % 2 else -1))
w.done()
nebe = Obj("Nebe").poly([(ZX0 - 3, -6, -2), (ZX0 - 3, 7, -2), (ZX0 - 3, 7, 7), (ZX0 - 3, -6, 7)], mat("nebe", "#1D3F6B", em=.9))
for _ in range(40):
    nebe.ball((ZX0 - 2.95, random.uniform(-3, 5), random.uniform(1.6, 5)), (.02,) * 3, mat("hvezda", "#FFFFFF", em=5), 1)
nebe = nebe.done()
ven = Obj("Venku")
for yy, hh, ww in ((-2.6, .7, 1.5), (-.9, 1.15, 1.2), (.6, .75, 1.3), (2.2, 1.25, 1.4), (3.9, .8, 1.5)):
    ven.box((ZX0 - 2.6, yy, hh / 2), (.3, ww, hh), TMAVA).box((ZX0 - 2.6, yy, hh), (.28, ww * .72, ww * .72), TMAVA, rx=45)
    ven.box((ZX0 - 2.44, yy + .2, hh - .1), (.02, .13, .17), mat("okynko", "#FFC860", em=3))
ven.done()
kotouc = Obj("Mesic").ball((0, 0, 0), (.05, .27, .27), mat("kotouc", "#EAF2FF", em=4), 3).done()
for o in (nebe, kotouc):
    o.visible_shadow = o.visible_diffuse = False

b = Obj("Postel")                                             # sloupky s koulemi a klenuté čelo podle 3D předloh
b.box((-.76, 0, .27), (.07, 2.16, .2), DREVO).box((.76, 0, .27), (.07, 2.16, .2), DREVO).box((0, -1.07, .27), (1.59, .07, .24), DREVO).box((0, 1.07, .27), (1.59, .07, .2), DREVO)
for sx in (-.76, .76):
    b.box((sx, -1.07, .22), (.1, .1, .44), DREVO2).box((sx, 1.12, .6), (.1, .1, 1.2), DREVO2)
    b.ball((sx, 1.12, 1.25), (.07, .07, .07), DREVO2, 1).ball((sx, -1.07, .46), (.055, .055, .045), DREVO2, 1)
b.box((0, 1.12, 1.16), (.62, .06, .1), DREVO).box((0, 1.12, .62), (1.5, .05, .12), DREVO)
for sg in (-1, 1):
    b.box((sg * .51, 1.12, 1.115), (.46, .058, .1), DREVO, ry=sg * 12)
for j in range(7):
    b.box((-.6 + j * .2, 1.12, .84), (.12, .035, .5), DREVO)
b.done(.012)
Obj("Matrace").box((0, 0, .42), (1.4, 2.0, .2), MATR).done(.03)
pruh = Obj("Matrace_lem")
for zz in (.35, .49):
    pruh.box((0, 0, zz), (1.412, 2.012, .014), OCE)
pruh.done()
n = Obj("Stolek")
SX, SY = 1.12, .98
n.box((SX, SY, .29), (.46, .42, .46), DREVO).box((SX, SY, .54), (.52, .48, .04), DREVO2)
for zz in (.39, .19):
    n.box((SX, SY - .215, zz), (.38, .02, .16), DREVO2).ball((SX, SY - .235, zz), (.018, .018, .018), MOS, 1)
n.done(.008)
LAMPA, LUSTR = V((SX + .06, SY + .03, .56)), V((.35, -.25, 2.52))
Obj("Lampa").cyl(LAMPA, LAMPA + V((0, 0, .03)), .085, .07, MOS).cyl(LAMPA + V((0, 0, .03)), LAMPA + V((0, 0, .24)), .02, .016, MOS, 8).ball(LAMPA + V((0, 0, .1)), (.055, .055, .06), ORA, 1).done()
Obj("Stinidlo").cyl(LAMPA + V((0, 0, .22)), LAMPA + V((0, 0, .44)), .17, .1, mat("stinidlo", ZLUTA), 9).done()
Obj("Lustr").cyl(LUSTR + V((0, 0, .2)), (LUSTR.x, LUSTR.y, 3.2), .008, .008, TMAVA, 6).cyl(LUSTR, LUSTR + V((0, 0, .2)), .27, .07, ORA, 12).done()
zar = Obj("Zarovka").ball(LUSTR + V((0, 0, .01)), (.075, .075, .075), mat("zarovka", "#FFC46B", em=12), 2).done()
zar.visible_shadow = False
HX, HZ = -1.2, 2.2                                            # hodiny
h = Obj("Hodiny").cyl((HX, ZY, HZ), (HX, ZY - .05, HZ), .19, .19, DREVO, 14).cyl((HX, ZY - .05, HZ), (HX, ZY - .056, HZ), .16, .16, BILA, 14)
for a_ in range(12):
    h.box(V((HX, ZY - .058, HZ)) + V((math.sin(a_ * math.pi / 6), 0, math.cos(a_ * math.pi / 6))) * .135, (.012, .004, .03), TMAVA, ry=a_ * 30)
h.done()
ruc = [Obj(nm).box((0, 0, ln / 2 - .015), (wd, .004, ln), mm).done() for nm, ln, wd, mm in (("Ruc_h", .095, .02, TMAVA), ("Ruc_m", .135, .012, ORA))]
for j, r_ in enumerate(ruc):
    r_.location = (HX, ZY - .063 - j * .005, HZ)

# --- plakáty s auty (na zadní zdi; pravý visí na boční)
FORMULE = ([(-1, .1), (-.98, .3), (-.45, .42), (-.3, .62), (-.05, .62), (0, .46), (.55, .4), (.98, .22), (1, .1)], [(-.3, .47), (-.27, .58), (-.1, .58), (-.03, .47)])
KUPE = ([(-1, .16), (-.98, .5), (-.68, .56), (-.38, .9), (.28, .9), (.58, .56), (.96, .46), (1, .16)], [(-.55, .56), (-.33, .82), (.23, .82), (.45, .56)])


def plakat(name, x, z, sx, sz, auto, nadpis, pod, nebe_, barva, bok=False):
    o = Obj(name).box((0, 0, 0), (sx, .02, sz), DREVO2).box((0, -.012, 0), (sx - .05, .01, sz - .05), BILA)
    a, b_ = sx - .11, sz - .11
    o.box((0, -.018, .06 * sz), (a, .006, b_ * .55), mat("pl_" + nebe_, nebe_)).box((0, -.021, -.145 * sz), (a, .006, b_ * .13), TMAVA)
    o.cyl((a * .27, -.02, sz * .2), (a * .27, -.025, sz * .2), a * .13, a * .13, BILA, 12)
    m_, ox, oz = a * .42, 0, -sz * .165
    for pts, mm, yy in ((auto[0], mat("pl_" + barva, barva), -.027), (auto[1], TMAVA, -.03)):
        o.poly([(ox + u * m_, yy, oz + v * m_) for u, v in pts][::-1], mm)
    o.box((ox - .1 * m_, -.032, oz + .3 * m_), (1.6 * m_, .002, .05 * m_), BILA)
    for u in (-.58, .6):
        o.cyl((ox + u * m_, -.026, oz + .12 * m_), (ox + u * m_, -.04, oz + .12 * m_), .23 * m_, .23 * m_, TMAVA, 12).cyl((ox + u * m_, -.04, oz + .12 * m_), (ox + u * m_, -.043, oz + .12 * m_), .11 * m_, .11 * m_, BILA, 8)
    o = o.done()
    for tx, zz, mm, vel in ((nadpis, sz * .395, mat("pl_" + barva, barva), .9), (pod, -sz * .345, TMAVA, .9)):
        t_ = napis(name + tx, tx, vel * a / max(4.2, len(tx) * .72), (0, -.02, zz), mm, parent=o)
    o.location, o.rotation_euler = ((ZX1 - .012, x, z), (0, 0, rad(-90))) if bok else ((x, ZY - .012, z), (0, 0, 0))
    return o


plakat("Pl_velka", -.28, 2.02, .82, 1.08, FORMULE, "VELKÁ CENA", "1967", ORANZ, "#345564")
plakat("Pl_rallye", 1.42, 1.98, .7, .92, KUPE, "RALLYE", "BRNO", ZLUTA, "#CA5A3B")
plakat("Pl_kupe", -.75, 1.9, .82, 1.08, KUPE, "GARÁŽ", "OTEVŘENO", OCEL, "#E8CA58", bok=True)
o_ = Obj("Portret").box((.58, ZY - .02, 1.92), (.44, .04, .54), DREVO2).box((.58, ZY - .043, 1.92), (.37, .01, .47), ZLU)      # portrét pána domu
SR_ = mat("obr_srst", "#4A2A18")
o_.cyl((.58, ZY - .05, 1.88), (.58, ZY - .056, 1.88), .11, .11, SR_, 8).box((.58, ZY - .051, 1.735), (.23, .006, .09), SR_)
for sg in (-1, 1):
    o_.poly([(.58 + sg * .105, ZY - .056, 1.94), (.58 + sg * .025, ZY - .056, 1.99), (.58 + sg * .1, ZY - .056, 2.07)][::sg], SR_).box((.58 + sg * .045, ZY - .06, 1.905), (.036, .004, .01), ZLU, ry=sg * 8)
o_.done()

# --- police s modely aut a pohárem na pravé zdi
po = Obj("Police").box((ZX1 - .1, .25, 1.42), (.2, 1.0, .035), DREVO).cyl((ZX1 - .1, .62, 1.44), (ZX1 - .1, .62, 1.47), .05, .05, TMAVA, 8).cyl((ZX1 - .1, .62, 1.47), (ZX1 - .1, .62, 1.54), .012, .02, MOS, 8).cyl((ZX1 - .1, .62, 1.54), (ZX1 - .1, .62, 1.66), .03, .07, MOS, 9)
for yy, m1 in ((.3, ORA), (.0, OCE)):
    po.box((ZX1 - .1, yy, 1.475), (.09, .2, .04), m1).box((ZX1 - .1, yy + .01, 1.51), (.075, .1, .035), BILA)
    for sg in (-1, 1):
        for q in (-1, 1):
            po.cyl((ZX1 - .1 + q * .04, yy + sg * .06, 1.46), (ZX1 - .1 + q * .052, yy + sg * .06, 1.46), .022, .022, TMAVA, 8)
po.done()


# --- pokojové rostliny (vlastní modely; květináč s límcem a podmiskou, listy přeložené podél žebra)
def kvetinac(o, c, r, v, m, miska=True):
    c = V(c)
    if miska:
        o.cyl(c, c + V((0, 0, .025)), r * .95, r * 1.05, m, 9)
    o.cyl(c + V((0, 0, .012)), c + V((0, 0, v * .75)), r * .68, r * .93, m, 9).cyl(c + V((0, 0, v * .74)), c + V((0, 0, v)), r * 1.06, r * 1.1, m, 9)
    o.cyl(c + V((0, 0, v)), c + V((0, 0, v + .004)), r * .94, r * .94, TMAVA, 9)
    return c + V((0, 0, v))


def list_(o, p0, smer, delka, sirka, m1, m2, prof=(.55, 1, .8, .35), pad=.5, prehyb=.35):
    """List: žebro klesá vlastní vahou, půlky jsou zvednuté do V. prof = šířky podél žebra."""
    d = V(smer).normalized()
    s = d.cross(V((0, 0, 1)))
    s = s.normalized() if s.length > .05 else V((1, 0, 0))
    up = s.cross(d)
    zebro, n_ = [], len(prof) + 1
    for i_ in range(n_ + 1):
        u = i_ / n_
        zebro.append(V(p0) + d * delka * u + V((0, 0, -pad * delka * u * u)))
    kraje = [[zebro[0]] + [zebro[i_ + 1] + (s * sg + up * prehyb) * sirka / 2 * w_ for i_, w_ in enumerate(prof)] + [zebro[-1]] for sg in (-1, 1)]
    for kr, mm in zip(kraje, (m1, m2)):
        for i_ in range(n_):
            pts = [zebro[i_], zebro[i_ + 1], kr[i_ + 1], kr[i_]]
            pts = [q for j_, q in enumerate(pts) if all((q - e).length > 1e-5 for e in pts[:j_])]
            if len(pts) > 2:
                o.poly(pts, mm)


SRDCE, MEC, MONST = (.85, 1, .7), (.8, 1, .95, .7), (.75, 1, .5, .95, .45, .7, .25)
kv = Obj("Monstera")
T0 = kvetinac(kv, (1.82, .82, 0), .2, .36, ORA)
for a_ in range(11):
    an_, up = a_ * 2.4, .42 + .1 * a_
    d_ = V((math.cos(an_), math.sin(an_) * .7, 0))
    k_ = T0 + d_ * (.12 + .2 * (1 - a_ / 11)) + V((0, 0, up))
    k_.x, k_.y = min(k_.x, ZX1 - .16), min(k_.y, ZY - .14)
    kv.cyl(T0, k_, .012, .008, Z3, 5)
    list_(kv, k_, d_ + V((-.25, -.7, -.35)), .42 - .012 * a_, .36 - .01 * a_, (Z1, Z3)[a_ % 2], (Z3, Z1, Z2)[a_ % 3], MONST, .25, .15)
kv.done()
sa = Obj("Sansevierie")
T0 = kvetinac(sa, (-2.08, .98, 0), .17, .3, BEZO)
for a_ in range(11):
    an_, ln = a_ * 2.4, .5 + .42 * ((a_ * 7) % 11) / 11
    q = V((math.cos(an_), math.sin(an_), 0)) * (.03 + .008 * a_)
    list_(sa, T0 + q, q * 2.2 + V((0, 0, .7)), ln, .1, Z1 if a_ % 2 else Z4, Z2, MEC, 0, .5)
sa.done()
po = Obj("Potos")                                             # závěsná: šlahouny s listy visí dolů
P0 = V((-1.86, .86, 2.32))
T0 = kvetinac(po, P0, .15, .2, ZLU, False)
for a_ in range(3):
    q = V((math.cos(a_ * 2.1), math.sin(a_ * 2.1), 0)) * .16
    po.cyl(T0 + q, (P0.x, P0.y, 3.18), .004, .004, BILA, 4)
for a_ in range(9):
    an_ = a_ * .7 + .3
    d_ = V((math.cos(an_), math.sin(an_), 0))
    b0, ln = T0 + d_ * .16, .35 + .7 * ((a_ * 4) % 9) / 9
    b1 = b0 + d_ * .06 + V((0, 0, -ln))
    po.cyl(b0, b1, .006, .004, Z3, 4)
    for j in range(int(ln / .1) + 1):
        f_ = Rz(70 * (1 if j % 2 else -1)) @ d_
        list_(po, b0.lerp(b1, min(1, j * .1 / ln)), f_ + V((0, 0, -.35)), .12, .1, (Z1, Z3)[j % 2], (Z3, Z2)[a_ % 2], SRDCE, .5)
for a_ in range(8):
    d_ = V((math.cos(a_ * .8), math.sin(a_ * .8), .7))
    list_(po, T0, d_, .2, .13, Z1, Z3, SRDCE, .4)
po.done()
fi = Obj("Filodendron")                                       # na parapetu
T0 = kvetinac(fi, (ZX0 + .13, OKY - .3, OKZ - OKV / 2 - .028), .085, .14, OCE)
for a_ in range(8):
    d_ = V((math.cos(a_ * 2.4) * .8 + .25, math.sin(a_ * 2.4), .5 + .12 * a_))
    list_(fi, T0 + d_ * .05, d_, .24, .12, Z1, Z3 if a_ % 2 else Z2, SRDCE, .6)
fi.done()
ka = Obj("Kaktus")                                            # na nočním stolku
T0 = kvetinac(ka, (SX - .15, SY - .1, .56), .055, .08, BEZO, False)
ka.ball(T0 + V((0, 0, .055)), (.045, .045, .075), Z3, 1).ball(T0 + V((.05, 0, .06)), (.022, .022, .035), Z1, 1).ball(T0 + V((0, -.01, .13)), (.018, .018, .014), ORA, 1)
ka.done()

kob = Obj("Koberec").cyl((-.15, -1.75, .001), (-.15, -1.75, .014), 1.12, 1.12, OCE, 16)
kob.cyl((-.15, -1.75, .014), (-.15, -1.75, .017), .92, .92, BEZO, 16).cyl((-.15, -1.75, .017), (-.15, -1.75, .02), .8, .8, mat("koberec", "#4E6E82"), 16).done()
TAB = V((-1.12, -1.62, .36))                                  # taburet – sem se odkládá kocour (horní plocha)
Obj("Taburet").cyl((TAB.x, TAB.y, .07), (TAB.x, TAB.y, .3), .24, .25, ZLU, 10).cyl((TAB.x, TAB.y, .3), (TAB.x, TAB.y, .36), .26, .235, ZLU, 10).cyl((TAB.x, TAB.y, .02), (TAB.x, TAB.y, .07), .2, .2, DREVO2, 10).done()
ko = Obj("Kos")                                               # proutěný koš na prádlo
for j in range(6):
    ko.cyl((1.75, -.75, j * .085), (1.75, -.75, j * .085 + .08), .2 + .012 * j, .212 + .012 * j, DREVO if j % 2 else BEZO, 12)
ko.ball((1.75, -.75, .53), (.2, .2, .1), OCE, 1).box((1.62, -.82, .55), (.16, .14, .05), ZLU, 20, 25, 10).done()
sk = Obj("Skrabadlo")                                         # nedotčené škrabadlo
sk.box((1.55, .05, .025), (.42, .42, .05), DREVO2).cyl((1.55, .05, .05), (1.55, .05, .95), .05, .05, BEZO, 8).box((1.55, .05, .97), (.34, .34, .05), OCE)
sk.cyl((1.4, -.03, .945), (1.4, -.03, .75), .004, .004, TMAVA, 4).ball((1.4, -.03, .72), (.03, .03, .03), ORA, 1).done(.006)


# ============================================================================ světla: teplý lustr a lampička s měkkými stíny, modrý měsíc oknem
L_lustr = lampa("Lustr_sv", "POINT", LUSTR + V((0, 0, -.02)), (0, 0, 0), 0, "#FFC079", shadow_soft_size=.16)
L_lampa = lampa("Lampa_sv", "POINT", LAMPA + V((-.02, -.05, .5)), (0, 0, 0), 0, "#FFB35C", shadow_soft_size=.1)
L_mesic = lampa("Mesic_sv", "SUN", (0, 0, 0), (1, 0, -1), 0, "#5E93FF", angle=.05)
L_obrys = lampa("Mesic_obrys", "AREA", (-2.3, .5, 2.3), (-.3, -.3, .9), 42, "#5C8BFF", size=.9)
L_vypln = lampa("Vypln", "AREA", (.9, -3.9, 2.3), (-.2, 0, .9), 0, "#FFD9AE", size=1.8)
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
WB.inputs[0].default_value = srgb("#5468B0")
DOBA = {"vecer": (20, 15, -.55, 1.75), "noc": (22, 40, .05, 2.25), "pozde": (0, 50, .5, 2.6), "rano": (3, 10, .45, 2.05)}      # hodiny, minuty, měsíc y, z


def svetlo(d, lustr=1.0, lampicka=.6):
    hh, mm, my, mz = DOBA[d]
    kotouc.location = (ZX0 - 2.9, my * 2.2, mz + .35)
    L_mesic.rotation_euler = V((1, .1 - my * .35, -.62)).to_track_quat("-Z", "Y").to_euler()
    L_mesic.data.energy = 4.5
    L_lustr.data.energy, L_lampa.data.energy, L_vypln.data.energy = 125 * lustr, 24 * lampicka, 62 * lustr + 7
    WB.inputs[1].default_value = .28 + .16 * lustr
    mat("zarovka", "#FFC46B", em=.05 + 12 * lustr)
    mat("stinidlo", "#FFC868", em=.03 + 1.6 * lampicka)
    ruc[0].rotation_euler.y, ruc[1].rotation_euler.y = 2 * math.pi * (hh % 12 + mm / 60) / 12, 2 * math.pi * mm / 60
