"""Vánoční obývák pro vanoce_scena.py: gauč, krb s ohněm, stromeček, okno se sněžením, věnec na stole. Postavy koukají k −Y, kamera je vpředu."""
from jadro3d import *          # noqa: F403

nacti("Jarpos_vanoce"), nacti("Marmodl_vanoce"), nacti("Arny_santa"), nacti("Arnymod")
random.seed(24)
ZED, ZED2, KRE, LIS = mat("zed", "#24505C"), mat("zed_dole", "#1B3D47"), mat("krem", "#EADFC8"), mat("lista", "#D9C9A8")
PODL = [mat(f"prkno{i}", c, .35) for i, c in enumerate(("#8C5630", "#7E4A28", "#99623A", "#74442A"))]
DR, DR2, DR3 = mat("drevo", "#7A4A2A", .5), mat("drevo_tm", "#5A3420", .5), mat("drevo_sv", "#B98350", .5)
GAU, GAU2, GAU3 = mat("gauc", "#E2D2B4"), mat("gauc_st", "#CDBA98"), mat("gauc_lem", "#B9A47F")
KAM = [mat(f"kamen{i}", c) for i, c in enumerate(("#8D8B8F", "#77757C", "#A19D9B", "#68666F"))]
SPARA, SAZE = mat("spara", "#4E4B52"), mat("saze", "#17120F")
CER, ZEL, ZLA, BIL = mat("vc_cervena", "#C4202E"), mat("vc_zelena", "#1F7A4C"), mat("vc_zlata", "#E9B23C", .35, metal=.6), mat("vc_bila", "#F7F1E4")
JE = [mat(f"jehlici{i}", c) for i, c in enumerate(("#1E6B45", "#27805A", "#185A3C"))]
SVET = [mat(f"zarovka{i}", c, em=1.6) for i, c in enumerate(("#FFB02E", "#FF2A1E", "#2E9BFF", "#3BE05A"))]
HVEZDA, PLAMEN, PLAMEN2 = mat("hvezda", "#FFB41E", em=.75), mat("plamen", "#FF5A10", em=1.7), mat("plamen2", "#FFB526", em=2.2)
ZX, ZY, STR = 2.15, 1.55, 2.78                                  # stěny ±x, zadní stěna, strop
SED_Z = .44                                                    # výška sedáku

# --- podlaha, stěny, strop s trámy
p = Obj("Podlaha")
for i in range(24):
    y = -8 + (i % 3) * -.55
    while y < ZY:
        p.box((-ZX + .09 + i * .185, y + .85, -.02), (.181, 1.69, .04), PODL[random.randrange(4)])
        y += 1.70
p.box((0, -3, -.05), (6, 12, .02), SAZE).done()
z = Obj("Zdi")
OX, OZ, OS, OV = -1.28, 1.62, .80, 1.06                         # okno vlevo vzadu
z.box((0 + (OX + OS / 2 + ZX) / 2, ZY + .05, 1.4), (ZX - OX - OS / 2, .1, 2.8), ZED).box(((-ZX + OX - OS / 2) / 2, ZY + .05, 1.4), (OX - OS / 2 + ZX, .1, 2.8), ZED)
z.box((OX, ZY + .05, (OZ - OV / 2) / 2), (OS, .1, OZ - OV / 2), ZED).box((OX, ZY + .05, (OZ + OV / 2 + 2.8) / 2), (OS, .1, 2.8 - OZ - OV / 2), ZED)
for sg in (-1, 1):
    z.box((sg * (ZX + .05), -3, 1.4), (.1, 9.2, 2.8), ZED).box((sg * (ZX - .01), -3, .42), (.02, 9.2, .84), ZED2).box((sg * (ZX - .02), -3, .86), (.04, 9.2, .05), LIS)
z.box((0, ZY - .01, .42), (2 * ZX, .02, .84), ZED2).box((0, ZY - .02, .86), (2 * ZX, .04, .05), LIS).box((0, ZY - .02, .06), (2 * ZX, .04, .12), LIS)
z.done()
s = Obj("Strop").box((0, -3, STR + .04), (2 * ZX, 9.2, .06), KRE)
for y in (-3.6, -2.0, -.4, 1.1):
    s.box((0, y, STR - .06), (2 * ZX, .16, .16), DR2)
s.done(.01)

# --- okno, závěsy, noc venku
w = Obj("Okno")
for dx, dz, sx, sz in ((-OS / 2, 0, .06, OV + .06), (OS / 2, 0, .06, OV + .06), (0, -OV / 2, OS, .06), (0, OV / 2, OS, .06), (0, 0, .035, OV), (0, .10, OS, .035)):
    w.box((OX + dx, ZY, OZ + dz), (sx, .10 if sx > sz else .108, sz), BIL)      # svislé o chlup hlubší, ať se kříže neperou v jedné rovině
w.box((OX, ZY - .08, OZ - OV / 2 - .05), (OS + .2, .20, .04), BIL)
w.cyl((OX - OS / 2 - .22, ZY - .09, OZ + OV / 2 + .15), (OX + OS / 2 + .22, ZY - .09, OZ + OV / 2 + .15), .014, .014, ZLA, 6)
for sg in (-1, 1):
    for j in range(4):
        w.box((OX + sg * (OS / 2 + .15 - j * .062), ZY - (.09 if j % 2 else .12), OZ - .10), (.072, .03, 1.46), CER, rz=16 * (1 if j % 2 else -1))
for j in range(5):                                             # sníh na parapetu venku
    w.ball((OX - .3 + j * .15, ZY + .07, OZ - OV / 2 + .03), (.11, .06, .045), mat("snih", "#EEF3FF", em=.15), 1)
w.done()
nebe = Obj("Nebe").poly([(-5, 5.5, -1), (3, 5.5, -1), (3, 5.5, 5), (-5, 5.5, 5)], mat("nebe", "#1C3C78", em=.85))
nebe.ball((OX - .55, 5.3, 2.35), (.20, .04, .20), mat("mesic", "#EAF2FF", em=3.5), 2)
for x, v in ((-2.9, 1.5), (-2.15, 2.0), (-1.4, 1.35)):
    for i in range(3):
        nebe.cyl((x, 4.4, .1 + v * .24 * i), (x, 4.4, .1 + v * (.24 * i + .42)), v * (.26 - .06 * i), .02, mat("venku_les", "#14305A", em=.25), 7).cyl((x, 4.38, .1 + v * (.24 * i + .16)), (x, 4.38, .1 + v * (.24 * i + .43)), v * (.17 - .04 * i), .015, mat("snih", "#EEF3FF", em=.15), 7)
nebe.box((-1, 4.4, 0), (6, 2, .3), mat("snih", "#EEF3FF", em=.15))
nebe = nebe.done()
nebe.visible_shadow = nebe.visible_diffuse = False

# --- krb: vyvýšené ohniště z kamenů, římsa, punčochy
KY = 1.13                                                      # líc krbu
KR0, KR1, KRS = .62, 1.20, .36                                  # ohniště dole, nahoře, půlka šířky
kr = Obj("Krb").box((0, ZY - .17, .28), (1.36, .44, .56), SPARA).box((0, KY + .08, .585), (1.52, .62, .07), KAM[3])
for sg in (-1, 1):
    kr.box((sg * .53, ZY - .20, .91), (.33, .40, .64), SPARA)
kr.box((0, ZY - .20, 1.31), (1.36, .40, .18), SPARA).box((0, ZY - .13, 2.15), (1.02, .28, 1.30), SPARA).box((0, ZY - .02, .90), (.74, .10, .60), SAZE)
for sg in (-1, 1):
    kr.box((sg * .372, KY + .22, .90), (.03, .38, .60), SAZE)
rada = 0
for z0 in np.arange(.62, 1.38, .127):                          # líc z nepravidelných kamenů
    x = -.68 - (rada % 2) * .06
    while x < .66:
        d = random.uniform(.13, .23)
        a, b = max(x, -.68), min(x + d, .68)
        c = (a + b) / 2
        if b - a > .05 and not (z0 < 1.19 and abs(c) < KRS + .02 and max(abs(a), abs(b)) < KRS + .16):
            if z0 < 1.19 and a < -KRS < b:
                b = -KRS
            if z0 < 1.19 and a < KRS < b:
                a = KRS
            kr.box(((a + b) / 2, KY - .005 - random.uniform(0, .018), z0 + .063), (b - a - .012, .05, .114), KAM[random.randrange(4)], ry=random.uniform(-1.5, 1.5))
        x += d
    rada += 1
for z0 in np.arange(1.56, 2.74, .15):
    x = -.52 - (rada % 2) * .07
    while x < .50:
        d = random.uniform(.15, .26)
        a, b = max(x, -.51), min(x + d, .51)
        if b - a > .05:
            kr.box(((a + b) / 2, ZY - .275 - random.uniform(0, .015), z0 + .075), (b - a - .012, .05, .138), KAM[random.randrange(4)], ry=random.uniform(-1.5, 1.5))
        x += d
    rada += 1
kr.done(.008)
rim = Obj("Rimsa").box((0, KY + .10, 1.455), (1.62, .50, .085), DR).box((0, KY + .13, 1.395), (1.48, .42, .04), DR2)
rim.done(.012)
g = Obj("Rimsa_girlanda")                                      # chvojí, světýlka a punčochy na římse
for i in range(34):
    x = -.80 + i * .0485
    zz = 1.50 - .055 * abs(math.sin(i * math.pi / 11))
    for j in range(3):
        d = V((random.uniform(-.09, .09), random.uniform(-.09, -.02), random.uniform(-.075, .07)))
        g.cyl((x, KY - .14, zz), V((x, KY - .14, zz)) + d, .020, .002, JE[(i + j) % 3], 4)
    if i % 3 == 1:
        g.ball((x, KY - .20, zz + .01), (.017,) * 3, SVET[(i // 3) % 4], 1)
    if i % 11 == 5:
        g.ball((x, KY - .20, zz - .03), (.034,) * 3, ZLA, 1)
for x, m1 in ((-.62, CER), (-.43, ZEL), (.43, CER), (.62, ZEL)):
    y = KY - .14
    g.box((x, y, 1.36), (.115, .05, .06), BIL).box((x, y, 1.25), (.095, .042, .18), m1).box((x + .025, y, 1.145), (.15, .046, .075), m1).box((x + .085, y, 1.15), (.05, .044, .06), BIL).box((x - .03, y, 1.135), (.045, .044, .05), BIL)
g.done()
v_ = Obj("Venec_zed")                                          # věnec na komíně
VZ = 2.12
for i in range(26):
    a = 2 * math.pi * i / 26
    c = V((.215 * math.cos(a), ZY - .34, VZ + .215 * math.sin(a)))
    for j in range(4):
        d = V((math.cos(a + 1.2) * .10, random.uniform(-.07, 0), math.sin(a + 1.2) * .10)) + V([random.uniform(-.045, .045) for _ in range(3)])
        v_.cyl(c, c + d, .024, .003, JE[(i + j) % 3], 4)
    if i % 4 == 0:
        v_.ball(c + V((0, -.06, 0)), (.022,) * 3, CER, 1)
for sg in (-1, 1):                                             # mašle
    v_.poly([(0, ZY - .42, VZ - .20), (sg * .13, ZY - .43, VZ - .12), (sg * .14, ZY - .40, VZ - .25)][::sg], CER).poly([(0, ZY - .42, VZ - .21), (sg * .10, ZY - .42, VZ - .39), (sg * .03, ZY - .42, VZ - .40)][::-sg], CER)
v_.ball((0, ZY - .43, VZ - .205), (.032, .026, .032), CER, 1).done()
pol = Obj("Polena")
for x0, y0, z0, x1, y1, z1 in ((-.24, KY + .20, .66, .22, KY + .16, .67), (-.20, KY + .10, .66, .25, KY + .12, .66), (-.16, KY + .18, .73, .18, KY + .10, .77)):
    pol.cyl((x0, y0, z0), (x1, y1, z1), .045, .042, DR2, 7)
pol.done()
ohne = []
for i, (x, v, m) in enumerate(((-.17, .22, PLAMEN), (-.06, .34, PLAMEN), (.07, .30, PLAMEN), (.17, .20, PLAMEN), (-.03, .20, PLAMEN2), (.06, .17, PLAMEN2), (-.12, .13, PLAMEN2))):
    o = Obj(f"Plamen{i}").cyl((0, 0, 0), (0, 0, .35), .055, .085, m, 6).cyl((0, 0, .35), (.0, 0, 1), .085, .002, m, 6).done()
    o.location, o.visible_shadow = (x, KY + (.16 if m is PLAMEN else .09), .70), False
    ohne.append((o, v, i))


# --- gauč podle předlohy: dřevěný podnož, dva sedáky, opěrky, područky
def gauc():
    g = Obj("Gauc_rost")
    for sx in (-.88, .88):
        for y in (-.14, .50):
            g.cyl((sx, y, 0), (sx * .985, y, .20), .022, .032, DR, 6)
    g.box((0, .17, .19), (1.80, .74, .05), DR).done(.006)
    o = Obj("Gauc")
    o.box((0, .16, .265), (1.62, .72, .11), GAU2).box((0, .50, .55), (1.84, .17, .62), GAU2)
    for sg in (-1, 1):
        o.box((sg * .865, .14, .42), (.15, .80, .42), GAU2).cyl((sg * .865, -.28, .63), (sg * .865, .54, .63), .085, .085, GAU, 8)
    obrys(o.done(.03), .007)
    p = Obj("Gauc_polstare")
    for sg in (-1, 1):
        p.box((sg * .395, .085, .375), (.785, .58, .13), GAU).box((sg * .395, .385, .665), (.77, .16, .44), GAU, rx=9)
    obrys(p.done(.035), .006)


gauc()
pl = Obj("Polstarky")                                          # vánoční polštářky v rozích
for sg, m1, m2 in ((-1, CER, BIL), (1, ZEL, BIL)):
    pl.box((sg * .70, .20, .60), (.09, .30, .30), m1, rz=sg * -58, rx=-12).box((sg * .655, .172, .60), (.012, .19, .035), m2, rz=sg * -58, rx=-12)
    pl.box((sg * .655, .172, .60), (.012, .035, .19), m2, rz=sg * -58, rx=-12)
obrys(pl.done(.03), .005)

# --- stromeček: patra větví ze zubatých kuželů, baňky, světýlka, hvězda; celý se umí naklonit kolem paty
SX, SY, SV = 1.36, .92, 2.10
strom = Obj("Stromek").cyl((0, 0, 0), (0, 0, .16), .17, .14, CER, 8).cyl((0, 0, .14), (0, 0, .60), .045, .04, DR2, 7)
PATRA = 6
MISTA = []                                                     # kam přijdou ozdoby (na koncích větví)
for i in range(PATRA):
    u = i / (PATRA - 1)
    z0, rr, h_ = .30 + 1.30 * u, .56 * (1 - u) + .17 * u, .46 - .10 * u
    n_ = 14 - i
    sp = [V((rr * (1.0 if a % 2 == 0 else .74) * math.cos(math.pi * a / n_ + i), rr * (1.0 if a % 2 == 0 else .74) * math.sin(math.pi * a / n_ + i), z0 + (0 if a % 2 == 0 else .05))) for a in range(2 * n_)]
    vr, st = V((0, 0, z0 + h_)), V((0, 0, z0 + .09))
    for a in range(2 * n_):
        q, q2 = sp[a], sp[(a + 1) % (2 * n_)]
        strom.poly([q, q2, vr], JE[(a // 2 + i) % 3]).poly([q2, q, st], JE[2])
    MISTA += [(sp[a], i, a // 2) for a in range(0, 2 * n_, 2)]
strom = strom.done()
oz = Obj("Ozdoby")
BANKY = [mat("banka_c", "#D32333", .25), mat("banka_z", "#EDB63A", .25, metal=.5), mat("banka_m", "#3C7FD0", .25), mat("banka_b", "#F2EEE6", .3)]
for j, (q, i, a) in enumerate(MISTA):
    ven_ = V((q.x, q.y, 0)).normalized()
    if (a + i) % 2 == 0:
        r_ = .044 - .003 * i
        oz.ball(q + V((0, 0, -r_ * .9)) + ven_ * .005, (r_,) * 3, BANKY[(a // 2 + i) % 4], 2).cyl(q + V((0, 0, -.012)), q + V((0, 0, .006)), .012, .012, ZLA, 6)
    oz.ball(q * .82 + V((0, 0, .105)) * 1 + ven_ * 0 + V((0, 0, (1 - .82) * q.z)), (.015,) * 3, SVET[(a + 2 * i) % 4], 1)
for i in range(110):                                           # zlatý řetěz ve spirále
    u = i / 110
    a, rr, zz = u * 2 * math.pi * 5.2, (.52 * (1 - u) + .10 * u) * .86, .42 + 1.42 * u
    oz.ball((rr * math.cos(a), rr * math.sin(a), zz), (.0125,) * 3, ZLA, 1)
oz = oz.done()


def hvezda_tvar(o, r1, r2, d, m):
    pt = [V(((r1 if a % 2 == 0 else r2) * math.sin(math.pi * a / 5), 0, (r1 if a % 2 == 0 else r2) * math.cos(math.pi * a / 5))) for a in range(10)]
    for a in range(10):
        for sg in (-1, 1):
            o.poly([pt[a], pt[(a + 1) % 10], V((0, sg * d, 0))][::sg], m)
    return o


hvezda = obrys(hvezda_tvar(Obj("Hvezda"), .125, .055, .035, HVEZDA).done(), .005)
# baňka, kterou má v plánu Arnymod (visí na niti u gauče)
banka = Obj("Banka").ball((0, 0, -.10), (.052,) * 3, BANKY[0], 2).cyl((0, 0, -.052), (0, 0, -.038), .015, .015, ZLA, 6).cyl((0, 0, -.04), (0, 0, 0), .002, .002, ZLA, 4).box((0, 0, -.10), (.106, .106, .014), BANKY[1]).done()

# --- dárky
d_ = Obj("Darky")
for x, y, sx, sy, sz, m1, m2, rz in ((.98, -.62, .34, .28, .24, CER, ZLA, 14), (1.40, -.30, .36, .34, .32, ZEL, BIL, -12), (1.03, -.60, .20, .18, .15, BIL, CER, 32), (-1.26, -.30, .32, .32, .34, mat("vc_modra", "#2F66B0"), BIL, 10), (-1.30, -.70, .30, .24, .17, ZLA, CER, -18), (-1.24, -.32, .22, .22, .16, CER, BIL, 30)):
    z0 = .24 if (sx, sy) == (.20, .18) else .34 if (sx, sy) == (.22, .22) else 0
    R = Rz(rz)
    d_.box((x, y, z0 + sz / 2), (sx, sy, sz), m1, rz=rz).box((x, y, z0 + sz / 2 + .002), (.045, sy + .008, sz + .006), m2, rz=rz).box((x, y, z0 + sz / 2 + .002), (sx + .008, .045, sz + .006), m2, rz=rz)
    for sg in (-1, 1):
        d_.box(V((x, y, z0 + sz + .035)) + R @ V((sg * .05, 0, 0)), (.10, .035, .05), m2, rz=rz, ry=sg * -28)
obrys(d_.done(.006), .005)

# --- koberec a stolek s adventním věncem, cukrovím a kakaem
KOY = -1.30
ko = Obj("Koberec").cyl((0, -.95, .001), (0, -.95, .012), 1.15, 1.15, KRE, 18).cyl((0, -.95, .012), (0, -.95, .016), 1.02, 1.02, CER, 18).cyl((0, -.95, .016), (0, -.95, .020), .80, .80, KRE, 18).cyl((0, -.95, .020), (0, -.95, .024), .72, .72, mat("kob_z", "#1F5A46"), 18)
ko.done()
STZ = .36
st = Obj("Stolek").cyl((0, KOY, STZ - .04), (0, KOY, STZ), .44, .44, DR3, 14).cyl((0, KOY, .10), (0, KOY, STZ - .04), .05, .07, DR2, 7)
for a in range(3):
    q = V((math.cos(a * 2.094 + .5), math.sin(a * 2.094 + .5), 0))
    st.cyl(V((0, KOY, .14)), V((0, KOY, .02)) + q * .30, .035, .025, DR2, 6)
st.done(.008)
ve = Obj("Venec_stul")
for i in range(24):
    a = 2 * math.pi * i / 24
    c = V((.155 * math.cos(a), KOY + .155 * math.sin(a), STZ + .035))
    for j in range(4):
        ve.cyl(c, c + V((math.cos(a + 1.3) * .07, math.sin(a + 1.3) * .07, .01)) + V([random.uniform(-.035, .035) for _ in range(3)]), .020, .002, JE[(i + j) % 3], 4)
    if i % 3 == 0:
        ve.ball(c + V((0, 0, .035)), (.014,) * 3, CER, 1)
SVICE = [V((.155 * math.cos(math.pi * (.25 + .5 * i)), KOY + .155 * math.sin(math.pi * (.25 + .5 * i)), STZ + .04)) for i in range(4)]
for q, h_ in zip(SVICE, (.07, .09, .11, .13)):
    ve.cyl(q, q + V((0, 0, h_)), .026, .026, CER, 8).cyl(q + V((0, 0, h_)), q + V((0, 0, h_ + .012)), .002, .002, SAZE, 4)
ve.done()
svicky = []
for q, h_ in zip(SVICE, (.07, .09, .11, .13)):
    o = Obj("Svicka").cyl((0, 0, 0), (0, 0, .016), .005, .010, PLAMEN2, 6).cyl((0, 0, .016), (0, 0, .045), .010, .001, PLAMEN2, 6).done()
    o.location, o.visible_shadow = q + V((0, 0, h_ + .008)), False
    svicky.append(o)
cu = Obj("Cukrovi").cyl((-.28, KOY - .10, STZ), (-.28, KOY - .10, STZ + .012), .085, .115, BIL, 12)
for i in range(9):
    a = i * 2.4
    cu.cyl((-.28 + .07 * math.cos(a) * (i > 0), KOY - .10 + .07 * math.sin(a) * (i > 0), STZ + .012 + .010 * (i % 3)), (-.28 + .07 * math.cos(a) * (i > 0), KOY - .10 + .07 * math.sin(a) * (i > 0), STZ + .024 + .010 * (i % 3)), .026, .026, (mat("linec", "#D9A25F"), mat("pernik", "#8A4F2C"))[i % 2], (5, 6, 8)[i % 3])
for x, m1 in ((.26, CER), (.33, ZEL)):
    y = KOY - .16 + (.12 if m1 is ZEL else 0)
    cu.cyl((x, y, STZ), (x, y, STZ + .085), .036, .042, m1, 9).cyl((x, y, STZ + .078), (x, y, STZ + .087), .037, .037, mat("kakao", "#5A3220"), 9).box((x + .052, y, STZ + .045), (.028, .012, .045), m1).ball((x - .008, y, STZ + .088), (.013, .013, .010), BIL, 1)
cu.done()

# --- světelný řetěz přes celý pokoj, praporky a obrázek
re_ = Obj("Retez")
for y, z0, pr in ((-.32, 2.66, .20), (.98, 2.60, .16)):
    for i in range(33):
        x = -2.08 + i * .13
        zz = z0 - pr * (1 - ((x + 2.08) % 1.386 / .693 - 1) ** 2)
        re_.ball((x, y, zz), (.021,) * 3, SVET[i % 4], 1)
        if i:
            re_.cyl(pred, (x, y, zz + .016), .0035, .0035, DR2, 3)
        pred = (x, y, zz + .016)
re_.done()
A_VYR = bpy.data.objects["Arny_santa"]

# ============================================================================ světla
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
WB.inputs[0].default_value, WB.inputs[1].default_value = srgb("#4A5CA8"), .30
L_KRB = lampa("Krb_sv", "AREA", (0, KY - .02, .95), (0, -1, 1.0), 60, "#FF8A34", size=.55)
L_KRB2 = lampa("Krb_uvnitr", "POINT", (0, KY + .10, .92), (0, 0, 0), 9, "#FF7A28", shadow_soft_size=.10)
L_KLIC = lampa("Klic", "AREA", (-1.25, -3.6, 1.95), (.05, 0, 1.15), 185, "#FFDDB0", size=.8)
L_VYPLN = lampa("Vypln", "AREA", (1.6, -3.4, 1.25), (0, 0, 1.0), 42, "#B9BCFF", size=1.4)
L_STROM = lampa("Strom_sv", "POINT", (SX - .50, SY - .62, 1.35), (0, 0, 0), 14, "#FFC070", shadow_soft_size=.25)
L_MESIC = lampa("Mesic_sv", "AREA", (OX, ZY - .06, OZ), (OX + .55, 0, .7), 26, "#6F9BFF", size=.8)
L_SVICE = lampa("Svice_sv", "POINT", (0, KOY, STZ + .30), (0, 0, 0), 5, "#FFB050", shadow_soft_size=.05)
for l in (L_KRB, L_KLIC, L_VYPLN, L_MESIC):
    l.visible_glossy = False
L_RETEZ = lampa("Retez_sv", "AREA", (0, .35, 2.62), (0, .5, 0), 26, "#FFD08A", size=1.8)
sc.cycles.use_light_tree = False
sc.cycles.denoising_prefilter, sc.cycles.transparent_max_bounces = "ACCURATE", 6
