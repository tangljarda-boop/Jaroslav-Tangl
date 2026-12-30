"""
Režie filmu „Španělsko: závod s půlnocí“ (60 s, 9:16): obývák → kouzelné sněžítko → Madrid → dvanáct kuliček po třech vteřinách → pád na gauč.
Spuštění:  DIL=es POSTEL_OUT=spanelsko_out blender -b --factory-startup -P snezitko_es_scena.py -- část počet      zkušební snímky: ST=0.5,2.1
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils.bvhtree import BVHTree          # noqa: E402
from snezitko_es_svet import *          # noqa: E402,F403

od = lambda n, t: t - Z[n][0]
otres = lambda t, sila=.02: sum(sila * math.exp(-8 * (t - z)) * math.sin(58 * (t - z)) for z in UDER if 0 <= t - z < .7)      # každý úder zvonu zatřese obrazem
hod = lambda a, b, h, s: V(a).lerp(V(b), s) + V((0, 0, 4 * h * s * (1 - s)))      # oblouk hozené věci
kam_ = lambda P0, P1, u: tuple(smer(a, b, u) if hasattr(a, "__len__") else a + (b - a) * u for a, b in zip(P0, P1))      # mezi dvěma záběry (místo, cíl, úhel)
KUL = 1.7                                                       # kuličky jsou kvůli displeji telefonu o kus větší


def zahraj(q, p, t, X=None, ukaz=""):
    """p(t) → póza i s výrazem; Marmodl vlají vlasy."""
    if q in (M, MD):
        vlasy(q, p, t, X), ukazovak(q, ukaz)
    else:
        hraj(q, p(t), X, ukaz)


def prsty(q, s, d=.055):
    """Místo mezi prsty."""
    a, b = V(q.pos["hand." + s]), V(q.dlan("." + s))
    return q.M @ (b + (b - a).normalized() * d)


kul = lambda i, p, m=KUL, ot=0.: dej(f"kul{i}", T(*p) @ R4(ot, 12) @ Z4(m), m > .01)
plno = lambda t: .115 * sum(t > z + .25 for z in UDER)           # tváře se plní s každou kuličkou


def po(t, zp=0.):
    """Čas od posledního úderu (posunutého o zp), začíná už .4 s před ním."""
    return next((t - z - zp for z in reversed(UDER) if t >= z + zp - .4), -9.)


def jedlik(q, x, y, yaw=0, c=None, zp=0., usm=.7, ji=True, **kw):
    """Póza s kornoutkem v levé ruce; pravá po každém úderu donese kuličku do pusy."""
    v, pu = RODINA[q.druh][0] / .942, USTA_Z[q.druh]

    def p(t):
        u = po(t, zp) if ji else -9.
        n = float(k(u, (-.4, 0.), (-.08, .75, "o"), (.04, 1.), (.20, 1.), (.55, 0.))) if u > -1 else 0.
        ot = float(k(u, (-.1, 0.), (.02, 1.), (.14, 1.), (.22, 0.))) if u > -1 else 0.
        zv = .16 * abs(math.sin(t * 11)) if .25 < u < 1.4 else 0.
        d = stuj(q, x, y, yaw, L=(.13 * v, -.25 * v, pu * .74), Ld=(-.45, -.8, .2), Lp=(-.6, .3, .6), Lpole=(.8, .3, -.5), R=smer((-.20 * v, -.27 * v, pu * .74), (-.050 * v, -.285 * v, pu - .150 * v), n),
                 Rd=smer((.30, -.85, .25), (.10, .50, .86), n), Rp=smer((.5, .1, .8), (.3, .9, -.1), n), Rpole=(-.8, .2, -.6), pest=(46, 46), hlava=(0, -4 - 8 * n), bend=4 + 2 * n)
        e = tvar(t, c, usm, tvare=plno(t))
        e["Udiv"] = max(e["Udiv"], .95 * ot, zv)
        return {**do_sveta(d, x, y, yaw, 0, kw), **e}
    p.zp, p.ji = zp, ji
    return p


def jidlo(q, p, t, i):
    """Po zahraj(): kornoutek do levé ruky a kulička číslo i mezi prsty, po úderu zmizí v puse."""
    dej("miska" + q.druh, T(*(ruka(q, "L") + V((0, 0, -.035)))) @ Z4({"K": .85}.get(q.druh, 1.15)))
    u = po(t, p.zp)
    if p.ji and u < .16:
        a = prsty(q, "R")
        s = float(k(u, (.04, 0.), (.16, 1., "i")))
        kul(i, a.lerp(usta_bod(q, .03), s), KUL * (1 - .5 * s) * (.8 if q.druh == "K" else 1))


# ============================================================================ rekvizity jen pro Španělsko
_me = J.body.data                                              # červené trenky: druhé obarvení nohou
TR_, KA_ = np.array([d.value for d in _me.attributes["trenky"].data], np.int32) - 1, np.empty(len(_me.polygons), np.int32)
_me.polygons.foreach_get("material_index", KA_)
MKAL = _me.materials[int(np.bincount(KA_[TR_ != KA_]).argmax())]


def trenky(on):
    if bool(on) != trenky.stav:
        _me.polygons.foreach_set("material_index", TR_ if on else KA_)
        _me.shape_keys.key_blocks["Nohy"].value = float(on)
        _me.update()
        trenky.stav = bool(on)


trenky.stav = False
g_ = Obj("kalhoty")                                            # spadlé kalhoty: dvě nohavice a pas, v klidu vysoké 1 (sesunou se měřítkem)
for sg_ in (-1, 1):
    for i_ in range(9):
        for j_ in range(12):
            f_ = lambda i, j: (sg_ * (.100 + .010 * i / 9) + (.098 + .020 * i / 9 + .016 * (-1) ** i) * math.cos(j * math.pi / 6), (.104 + .024 * i / 9 + .016 * (-1) ** i) * math.sin(j * math.pi / 6), .84 * i / 9)
            g_.poly([f_(i_, j_), f_(i_, j_ + 1), f_(i_ + 1, j_ + 1), f_(i_ + 1, j_)], MKAL)
for j_ in range(16):
    f_ = lambda r_, j, z: (r_ * 1.52 * math.cos(j * math.pi / 8), r_ * 1.12 * math.sin(j * math.pi / 8), z)
    for (a_, z0_), (b_, z1_) in (((.128, .80), (.140, .88)), ((.140, .88), (.128, .96)), ((.128, .96), (.134, 1.))):
        g_.poly([f_(a_, j_, z0_), f_(a_, j_ + 1, z0_), f_(b_, j_ + 1, z1_), f_(b_, j_, z1_)], MKAL)
vec("kalhoty", g_, 0, .003)
g_ = Obj("muleta")                                             # kalhoty držené za pas jako toreadorův plášť
for sg_ in (-1, 1):
    for i_ in range(8):
        for j_ in range(3):
            f_ = lambda i, j: (sg_ * (.006 + .012 * i / 8 + (.200 - .030 * i / 8) * j / 3), .022 * math.sin(i * .9 + j * 1.3 + sg_), -.82 * i / 8)
            g_.poly([f_(i_, j_), f_(i_, j_ + 1), f_(i_ + 1, j_ + 1), f_(i_ + 1, j_)][::sg_], MKAL)
vec("muleta", g_.box((0, .006, -.015), (.42, .035, .05), MKAL), 0, .004)
BILE = ma("srdce_bile", "#FFFFFF", .7, em=.15)
RUZE_, LIST_ = ma("ruze", "#E0142E", .5, em=.12), ma("ruze_list", "#2E8B4F", .6)
SRD = [(.031 * 16 * math.sin(a) ** 3, .031 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (2 * math.pi * i / 16 for i in range(16))]      # obrys srdce, poloviční šířka .5


def kusy(jm, g, n, obr=.002):
    """n kopií jedné drobnosti: jm0, jm1…"""
    o = vec(jm + "0", g, 0, obr)
    for i in range(1, n):
        c = o.copy()
        sc.collection.objects.link(c)
        c.name = f"V_{jm}{i}"
        VECI[f"{jm}{i}"] = c
        do_svetla(c)


g_ = Obj("srdicko")
for y_, s_ in ((-.0, 1),):
    g_.poly([(x * .044, 0, z * .044) for x, z in SRD][::-1], BILE)
kusy("bile", g_, 14, 0)
g_ = Obj("srdce")                                              # plastické srdíčko
for i_ in range(16):
    (x0_, z0_), (x1_, z1_) = SRD[i_], SRD[(i_ + 1) % 16]
    for y_ in (-1, 1):
        g_.poly([(x0_ * .1, 0, z0_ * .1), (x1_ * .1, 0, z1_ * .1), (x1_ * .062, y_ * .026, z1_ * .062), (x0_ * .062, y_ * .026, z0_ * .062)][::y_], RUZE_), g_.poly([(x0_ * .062, y_ * .026, z0_ * .062), (x1_ * .062, y_ * .026, z1_ * .062), (0, y_ * .034, .004)][::y_], RUZE_)
kusy("srdce", g_, 12)
g_ = Obj("ruze").cyl((0, 0, -.16), (0, 0, 0), .004, .004, LIST_, 5).poly([(0, 0, -.09), (.045, .01, -.055), (.062, 0, -.03), (.020, -.008, -.05)], LIST_).poly([(0, 0, -.06), (-.042, .01, -.03), (-.058, 0, -.005), (-.018, -.008, -.025)], LIST_)
for i_ in range(3):
    n_ = (5, 4, 3)[i_]
    for j_ in range(n_):
        a_ = 2 * math.pi * j_ / n_ + i_ * .6
        g_.ball(((.024 - .009 * i_) * math.cos(a_), (.024 - .009 * i_) * math.sin(a_), .012 + .010 * i_), (.021 - .004 * i_, .021 - .004 * i_, .024), RUZE_, 1)
kusy("ruze", g_, 12)
SNIH_V = Konfety("snih_vnitr", 130, .0019, (SNIH_[0], BIL), 4)      # sníh uvnitř sněžítka v ruce
PRACH = Konfety("prach_snih", 150, .024, (SNIH_[0], BIL), 9)     # zvířený sníh
g_ = Obj("drap")                                               # obří dráp
for i_ in range(4):
    a_, b_ = i_ / 4, (i_ + 1) / 4
    c_ = lambda u: V((0, .18 * u * u, -u))
    g_.cyl(c_(a_), c_(b_), .20 * (1 - a_) + .012, .20 * (1 - b_) + .012, KRE, 7)
vec("drap", g_, 0, .02)
_hit = lambda x, z: next(((p, n) for p, n, i, d in [STROM_J.ray_cast(V((x, -1, z)), V((0, 1, 0)))] if p), None)
STROM_J = BVHTree.FromPolygons([d.co[:] for d in _me.shape_keys.key_blocks["Nohy"].data], [p.vertices[:] for p in _me.polygons])
SRDICKA = []
for x_, z_, b_ in ((-.055, .905, "hips"), (.060, .880, "hips"), (-.145, .855, "thigh.R"), (.150, .820, "thigh.L"), (-.080, .800, "thigh.R"), (.085, .760, "thigh.L"), (-.150, .735, "thigh.R"), (.155, .700, "thigh.L"), (-.090, .670, "thigh.R"), (.095, .640, "thigh.L"), (-.140, .610, "thigh.R")):
    h_ = _hit(x_, z_)
    if h_:
        n_ = h_[1] if h_[1].y < 0 else -h_[1]
        SRDICKA.append((b_, T(*(h_[0] + n_ * .004)) @ n_.to_track_quat("-Y", "Z").to_matrix().to_4x4()))


def srdicka():
    """Bílá srdíčka na trenkách."""
    for i, (b, X) in enumerate(SRDICKA):
        dej(f"bile{i}", J.M @ T(J.pos[b]) @ J.G[b].to_4x4() @ T(-J.hd[b]) @ X)


nacti("Holub")
KRK_H = V((0, -.088, .238))
bpy.context.view_layer.update()                                # bez toho by díly neznaly své místo
HOL = {}
for o_ in list(bpy.data.collections["Holub"].objects):
    n_ = o_.name[len("Holub_"):].split(".")[0]
    if n_.split("_")[0] not in ("paze", "letky", "bryle"):
        HOL[n_] = (o_, o_.matrix_world.copy())
        do_svetla(o_)
    VECI["hol_" + n_] = o_


def holub(X, hlava=(0, 0, 0), vicka=.45):
    """Znuděný holub na místě X; hlava = (yaw, pitch, náklon), vicka 0 vyvalené … 1 zavřené."""
    for n, (o, kl) in HOL.items():
        Q = X @ T(KRK_H) @ R4(*hlava) @ T(-KRK_H) @ kl if n == "hlava" or n[:5] == "vicko" else X @ kl
        if n[:5] == "vicko":
            Q = Q @ R4(-34 + 118 * vicka, "X")
        elif n[:4] == "pero":
            Q = Q @ R4((3 - int(n[4:])) * 2.4) @ R4(-4, "X")
        o.matrix_world, o.hide_render = Q, False


def leti(q, t, f=0., **kw):
    """Ve vzduchu: máchá rukama a kope nohama (počátek = chodidla)."""
    v, a = RODINA[q.druh][0] / .942, t * 8 + f
    d = stuj(q, 0, 0, 0, L=((.46 + .05 * math.sin(a)) * v, (-.16 + .16 * math.cos(a)) * v, (1.52 + .16 * math.sin(a)) * v), R=((-.46 + .05 * math.sin(a + 1)) * v, (-.16 - .16 * math.cos(a)) * v, (1.50 - .16 * math.sin(a)) * v), Ld=(.7, -.2, .6), Rd=(-.7, -.2, .6), pest=(4, 4), bend=-4 + 6 * math.sin(a * .7), hlava=(8 * math.sin(a * .6), -6))
    for s, sg in (("L", 1), ("R", -1)):
        c = math.sin(a * .8 + (0 if sg > 0 else 2.6))
        d["f" + s] = (sg * (SIRE[q] + .08 * v), (-.16 * c) * v, (.22 + .10 * c) * v, sg * 14, 30 * c)
    return do_sveta(d, 0, 0, 0, 0, kw)


# ============================================================================ doma: výzva a skok do sněžítka
def a1(t):
    """Kulička těsně před kamerou, dvanáct kuliček na ciferníku, stopky 36."""
    scena("byt", ("hostina", "balonky"))
    C, od_ = V((1.548, -.80, 1.775)), slovo(0, 1)

    def p(t):
        n = float(k(t, (.30, 0.), (.62, 1.)))                   # po odhození kuličky ukazuje na ciferník
        return {**stuj(MD, 1.36, -.47, 6 - 6 * n + 3 * sin(t, 1.6), L=smer((.125, -.355, 1.385), (.27, -.12, 1.02), n), Ld=smer((-.10, -.60, .80), (-.5, -.6, -.5), n), Lp=smer((-.9, .1, .2), (-.6, .4, .2), n), Lpole=(.9, .3, -.5), R=smer((-.24, -.18, 1.06), (-.07, -.33, 1.24 + .015 * sin(t, 7)), n), Rd=smer((.3, -.8, 0), (.10, -.10, 1), n), Rp=smer((0, 0, -1), (0, -1, 0), n), Rpole=(-.9, .3, -.5), pest=(46 - 26 * n, 20 + 70 * n), bend=5, hlava=(float(k(t, (.5, 2.), (.8, 7.), (1.9, 7.), (2.2, 0.))), float(k(t, (.5, 0.), (.8, -15.), (1.95, -13.), (2.25, -3.))), ), tilt=4 * sin(t, 2.1)),
                **tvar(t, "M", .85, OboNahoru=.55)}
    zahraj(MD, p, 0.)
    G0 = prsty(MD, "L", .06)                                   # kulička přes celý obraz, pak kamera odletí dozadu
    zahraj(MD, p, t, ukaz="R" if t > .45 else "")
    prst = prsty(MD, "L", .06)
    P = kam_((tuple(G0 + V((.003, -.092, .003))), tuple(G0 + V((.003, .5, .003))), 50), ((1.50, -1.66, 1.56), (1.50, 0, 1.60), 50), float(k(t, (.07, 0.), (.60, 1., "o"))))
    hraj(JD, {**sed_gauc(JD, 2.06, t, bend=16, hlava=(-6, -6 + 3 * sin(t, 5))), **tvar(t, None, .8, OboNahoru=.7 * w(t, 1.2))})
    hraj(KD, {**sed_gauc(KD, 1.70, t, bend=16), **tvar(t, None, .9, Udiv=.45 * w(t, .7, 1.5), OboNahoru=.8)})
    cepicky(JD, KD)
    for i in range(12):
        t0, a = od_ + .02 + .098 * i, rad(30 * i + 6 * math.floor(max(0, t - 1.98) / .1) * (t > 1.98))
        c = C + V((.136 * math.sin(a), 0, .136 * math.cos(a)))
        if i == 0:
            kul(0, prst.lerp(c, float(k(t, (.40, 0.), (.60, 1., "o")))), 1.45 + .25 * float(k(t, (.40, 0.), (.60, 1.))))
        else:
            kul(i, c, 1.7 * pop(t, t0), 30 * i)
    s = pop(t, slovo(0, 5) - .05)
    if s > .01:
        X = T(*C) @ R4(90, "X") @ Z4(1.24 * s)
        dej("stopky", X), dej("rucicka", X @ R4(-300 * max(0, t - 2.0)))
    kamera(*P), svetla(1.6, 1.4)


def a2(t):
    """Táta se chlubí a sní celý hrozen najednou."""
    scena("byt", ("hostina", "balonky"))
    X, dolu, ven = 1.98, float(k(t, (4.00, 0.), (4.17, 1., "i"))), float(k(t, (4.20, 0.), (4.36, 1., "o")))
    z = {**sed_gauc(JD, X, t, bend=4, hlava=(0, float(k(t, (3.24, -10.), (3.45, -24., "o"), (4.17, -26.), (4.32, 2., "o"))))), **tvar(t, "J", .8, tvare=float(k(t, (4.10, 0.), (4.22, 1.9, "o"), (4.40, 1.6))), OboNahoru=.8)}
    z["Udiv"] = max(z["Udiv"], float(k(t, (3.9, 0.), (4.0, 1.7), (4.16, 1.7), (4.21, 0.))))
    hraj(JD, z)
    u = usta_bod(JD)
    st = float(k(t, (3.84, 1.), (4.02, 0.)))                   # hrozen drží stranou, pak ho zvedne nad pusu
    S_ = V((u.x - .02, u.y - .05, u.z + .20 + .13 * float(k(t, (3.24, 0.), (3.44, 1., "o"))) - .30 * dolu)) + V((-.19, -.10, -.04)) * st + V((-.10, -.10, .30)) * ven + V((0, 0, .010 * sin(t, 30))) * w(t, 4.4)
    z.update(R=tuple(S_ + V((-.02, .015, .075))), Rd=(.15, -.15, -.95), Rpole=(-.9, .1, -.3), pest=(20, 52), L=(X + .36, .98, .88 + .12 * w(t, 4.24)), Ld=(.1, -.7, .7))
    hraj(JD, z), cepicky(JD)
    G = prsty(JD, "R", .035)
    if dolu < 1:
        dej("trs", T(*G) @ R4(20 * sin(t, 9)) @ Z4(1.25 * (1 - .35 * dolu)))
    else:
        dej("stopka", T(*G) @ R4(0, 18 * sin(t, 13)) @ Z4(1.25))
    hraj(KD, {**sed_gauc(KD, 1.50, t, bend=10, hlava=(34, -6)), **tvar(t, None, .7, Udiv=1.1 * w(t, 4.05), OboNahoru=1.)}), cepicky(KD)
    kamera((1.90, .08, 1.30), (1.90, 1.3, 1.27 + .06 * dolu), 47 - 5 * float(k(t, (3.24, 0.), (4.5, 1.)))), svetla(1.6, 1.3)


def a3(t):
    """Marmodl vezme Madrid z komody, zatřepe a sněžítko se rozsvítí."""
    scena("byt", ("hostina",))
    vz, tr = float(k(t, (4.52, 0.), (4.94, 1., "o"))), w(t, 5.32, 6.30, .08, .15)
    zar = float(k(t, (5.5, 0.), (6.5, 1.)))
    X, Y, YW = .62, 1.66, -10
    st = lambda t: V((float(k(t, (4.52, -.46), (4.94, -.06, "o"))), float(k(t, (4.52, .10), (4.94, -.40, "o"))), float(k(t, (4.52, .86), (4.94, 1.12, "o"))))) + V((.020 * sin(t, 41), 0, .014 * sin(t, 33))) * w(t, 5.32, 6.30, .08, .15)

    def p(t):
        c = st(t)
        return {**stuj(MD, X, Y, YW, L=tuple(c + V((.115, .030, .005))), R=tuple(c + V((-.115, .030, .005))), Ld=(-.25, -.80, .45), Rd=(.25, -.80, .45), Lp=(-1, 0, .1), Rp=(1, 0, .1), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(26, 26), twist=-34 * (1 - float(k(t, (4.52, 0.), (4.94, 1., "o")))), bend=6, hlava=(float(k(t, (5.2, 0.), (5.5, -8.), (6.6, -8.))), float(k(t, (5.2, 0.), (5.45, 14.), (6.2, 10.)))), tilt=5 * sin(t, 2.3)), **tvar(t, "M", .9, OboNahoru=.5)}
    zahraj(MD, p, t)
    c = (ruka(MD, "L") + ruka(MD, "R")) / 2
    Q = T(c.x, c.y - .015, c.z - .032) @ R4(YW + 10, 4 * tr * sin(t, 37), 13 * tr * sin(t, 41, 1)) @ T(0, 0, 0)
    polozit("es", Q)
    hodiny(12.)
    G = Q @ V((0, 0, Z_STRED))
    SNIH_V.vybuch(t, 5.36, G, (0, 0, 1), .22, 1.5, -9, .03)      # zatřesený sníh zůstane uvnitř skla
    n = SNIH_V.me.vertices
    co = np.empty(len(n) * 3)
    n.foreach_get("co", co)
    e = co.reshape(-1, 3) - np.array(G)
    n.foreach_set("co", (np.array(G) + e * np.minimum(1, .077 / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6))).ravel()), SNIH_V.me.update()
    P = kam_(((.36, .16, 1.40), (.32, 2.0, 1.20), 50), (tuple(G + V((0, -.50, .055))), tuple(G + V((0, .3, -.03))), 40), float(k(t, (5.9, 0.), (7.2, 1.))))
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = Q @ V((-.03, -.02, .16)), 3.4 * zar, srgb("#FFC36A")[:3]
    SV_OHEN.rotation_euler = (V((X, Y, 1.6)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
    arny(t, KOCKA_K, -4, hl=(float(k(t, (4.6, 26.), (5.0, 4.))), 0, 4 * sin(t, 1.5)), Privrene=.35, Zornice=.5 + .4 * zar), cep_a()
    kamera(*P), svetla(1.7, 1.3)


def a4(t):
    """Kouzlo je vtáhne dovnitř; kocour odmítá."""
    u = od("a4", t)
    scena("byt", ("hostina", "balonky"))
    hodiny(12.)
    C = MISTA["es"] + V((0, 0, .175))
    for i, (q, zp, f) in enumerate(((JD, .0, 0.), (MD, .30, 2.), (KD, .58, 4.))):
        s = min(1, max(0, (u + .30 - zp) / .80))
        if s >= 1:
            continue
        a, r_ = rad(200 + 130 * i + 470 * s ** 1.4), .115 * (1 - s) ** .7
        c = C + V((r_ * math.cos(a) - .012, r_ * math.sin(a) - .10 * (1 - s), .045 + .40 * (1 - s) ** 1.1))
        v = RODINA[q.druh][0]
        zahraj(q, lambda t, q=q, f=f: {**leti(q, t * 1.4, f), **tvar(t, None, .2, Udiv=1.3, OboNahoru=1.)}, t, T(*c) @ R4(math.degrees(a) + 90, 25 * math.sin(a), 30 * s * math.cos(a) * 2) @ Z4(.21 * (1 - s) ** .85 + .003) @ T(0, 0, -v))
    JISK.vir(t, C + V((0, 0, -.02)), .22, .55, 1.6)
    bl = float(k(u, (0, .4), (.8, 1.), (1.02, 2.6, "o"), (1.32, 1.2)))
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = C + V((.05, -.28, .28)), 3.2 * bl, srgb("#FFC36A")[:3]
    SV_OHEN.rotation_euler = (V((-.10, 2.35, .92)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
    ta = .7 + .3 * sin(t, 23)
    arny(t, KOCKA_K, 4, roll=5 * ta, usi=22 * ta, hl=(float(k(t, (7.36, 24.), (7.50, 2., "o"))), 0, 5 * ta), krk=(0, 0, 6 * ta), Privrene=.62, Zornice=.4, Usmev=-.1, tlapky={"P.R": (-.095, -.17, .0, 0), "P.L": (.03, -.18, 0, 0)}), cep_a()
    kamera((.050, 1.26, 1.00), (.050, 2.35, .925), 49 - 4 * float(k(u, (0, 0.), (1.3, 1.)))), svetla(1.5, 1.4)


# ============================================================================ Madrid: přílet, plechovka, „ještě ne!“
def b1(t):
    """Dopad na náměstí; Kuba zjistí, kde jsou: za sklem kouká obrovský Arny."""
    u = od("b1", t)
    P = ((.10, 1.05, .62), (.02, -4., 2.00 + .35 * float(k(u, (.7, 0.), (1.6, 1.)))), 66)
    dopad = {K: .34, J: .42, M: .47}
    mesto(t, (), P[0], zpet=True)
    ot = float(k(t, (9.36, 0.), (9.72, 1.)))

    def pad_(q, x, y, yaw, t, **kw):
        z = max(0, dopad[q] - od("b1", t)) * 8.5
        s = float(k(od("b1", t) - dopad[q], (-.01, 0.), (.07, 1.), (.42, 0.)))
        v = RODINA[q.druh][0] / .942
        d = stuj(q, x, y, yaw, z, boky=(0, .06 * s, -(.07 if q is M else .27) * s * v), **{**dict(bend=6 + 30 * s, kolena=(0, -1, .1)), **kw})      # v dlouhé sukni jen malý podřep, ať kolena neprorazí látku
        if z > 0 or s > .02:
            n = 1 if z > 0 else s
            b, _ = prostor(x, y, yaw, z)
            d["L"], d["R"] = smer(d["L"], b(.46 * v, -.12 * v, 1.35 * v), n), smer(d["R"], b(-.46 * v, -.12 * v, 1.35 * v), n)
        return d
    zahraj(J, lambda t: {**pad_(J, .88, -2.75, 180 + 60 * float(k(t, (9.6, 0.), (9.95, 1.))), t, hlava=(0, -8)), **tvar(t, None, .4, Udiv=.9 * w(t, 8.7, 9.4), OboNahoru=.9)}, t)
    zahraj(M, lambda t: {**pad_(M, -.86, -2.60, 180 - 60 * float(k(t, (9.65, 0.), (10.0, 1.))), t, hlava=(0, -8)), **tvar(t, None, .5, Udiv=.7 * w(t, 8.7, 9.4), OboNahoru=.9)}, t)
    kr = dict(R=(-.27, -.04, 1.13), Rd=(-.45, 0, .89), Rp=(0, -1, 0), Rpole=(-.8, .3, -.5), L=(.10, -.20, .80), Ld=(-.3, -.6, .5), pest=(20, 92)) if ot > .3 else {}
    zahraj(K, lambda t: {**pad_(K, .02, -1.42, 180 - 62 * float(k(t, (9.36, 0.), (9.72, 1.))), t, **kr, hlava=(float(k(t, (9.36, 0.), (9.72, 52.))), float(k(t, (8.9, -6.), (9.2, -22.), (9.4, -4.))))), **tvar(t, "K", .8, OboNahoru=1.)}, t, ukaz="R" if ot > .3 else "")
    PRACH.vybuch(t, Z["b1"][0] + .36, (.02, -1.9, .05), (0, 0, .35), 3.2, .95, 0, 1.6)
    obri(t, (2.6, -47., -27.), 182, 112, hl=(0, float(k(u, (0, 0.), (1.9, 8.))), 6 * sin(t, 1.2)), Zornice=.75, Usmev=.5, Mrk=puls(t, 10.05, .08, .06, .10))
    kamera((P[0][0], P[0][1], P[0][2] + otr(u, .36, .05)), P[1], P[2]), svetla(1.7, 1.5)


otr = lambda u, t0, sila: sila * math.exp(-7 * (u - t0)) * math.sin(50 * (u - t0)) if u > t0 else 0.


def b2(t):
    """Vítejte v Madridu: celé náměstí, neon, hodiny a zlatá koule; pak nájezd na ciferník."""
    s = float(k(t, (12.15, 0.), (13.25, 1.)))
    P = kam_(((-.40, -6.35, 1.52), (-.58, -4.95, 1.52), 46), ((.30 - .10 * (t - 10.66), -8.6 + .22 * (t - 10.66), 1.46), (.05, 0, 4.55), 66), float(k(t, (10.78, 0.), (11.36, 1.))))
    P = kam_(P, ((.6, -5.6, 5.6), (0, 8.6, 13.15), 27), s)
    mesto(t, ("girl_s",), P[0], jen=lambda x, y: y > -4.6)
    zahraj(M, lambda t: {**stuj(M, -.60, -4.95, 14 - 10 * w(t, 11.8), L=(.44, -.20, 1.42 + .10 * w(t, 11.0) + .03 * sin(t, 6)), R=(-.46, -.20, 1.42 + .03 * sin(t, 6, 1)), Ld=(.75, -.2, .65), Rd=(-.75, -.2, .65), Lp=(0, -.6, .8), Rp=(0, -.6, .8), Lpole=(.8, .4, -.5), Rpole=(-.8, .4, -.5), pest=(4, 4), hlava=(0, -4), tilt=6 * sin(t, 2.4), side=4 * sin(t, 3)), **tvar(t, "M", 1., OboNahoru=.6)}, t)
    zahraj(K, lambda t: {**stuj(K, .36, -4.75, 205, .10 * abs(math.sin(t * 7)), L=(.22, -.16, 1.22), R=(-.22, -.16, 1.22), Ld=(.2, 0, 1), Rd=(-.2, 0, 1), pest=(6, 6), hlava=(0, -16)), **tvar(t, None, 1.)}, t)
    zahraj(J, lambda t: {**stuj(J, .98, -4.35, 150, L=(.14, -.18, 1.02), R=(-.10, -.22, 1.72), Rd=(.3, .6, .7), hlava=(0, -20)), **tvar(t, None, .8)}, t)
    kamera(*P), svetla(1.7, 1.5)


def na_komode(t):
    """Kocour u sněžítka, ve kterém svítí Madrid."""
    scena("byt", ("hostina", "balonky"))
    hodiny(min(t, 60))


def b3(t):
    """Arny podvádí: plechovka s dvanácti oloupanými kuličkami."""
    na_komode(t)
    ot = float(k(t, (14.35, 0.), (14.62, 1., "o")))
    bl = float(k(t, (13.60, 0.), (13.95, 1., "o")))
    Q = T(.045, 2.215 - .10 * bl, KOMODA + .001) @ R4(-4 + 3 * sin(t, 2)) @ Z4(1.15)
    dej("plechovka", Q)
    if ot > 0:
        dej("vicko", Q @ Z4(max(.01, ot)))
    for i in range(12):
        a, r_ = rad(40 * i), (.034, .015)[i >= 9]
        s = float(k(t, (14.45 + .02 * i, 0.), (14.62 + .02 * i, 1., "o")))
        c = Q @ V((r_ * math.cos(a), r_ * math.sin(a), .034 + .008 * s))
        if i == 9 and t > 15.0:                                # jednu vyhodí a chytí
            v = float(k(t, (15.02, 0.), (15.50, 1., "l")))
            bpy.context.view_layer.update()
            c = hod(c, na_kocce((0, -.225, .352)).to_translation(), .16, v) if v < 1 else V((0, 0, -9))
        dej(f"kul{i}", T(*c) @ Z4(1.02 if ot > 0 else .01), ot > 0)
    pac = w(t, 14.10, 14.55, .12, .15)
    arny(t, KOCKA_K, 6, hl=(6 - 10 * w(t, 15.5), 6 * w(t, 13.9, 14.7) - 16 * w(t, 15.05, 15.5), 5 * sin(t, 1.4)), Privrene=.5 - .3 * w(t, 15.0, 15.6), Usmev=.5, Mnau=max(.75 * usta(t, "A"), .9 * w(t, 15.2, 15.48, .1, .05)),
         tlapky={"P.L": (.115 * pac + .055, -.17 - .06 * pac, .075 * pac, -10 * pac)}), cep_a()
    if t < 14.78:
        kamera((.020, 1.32 - .05 * (t - 13.6), .94), (.020, 2.35, .880), 48), svetla(1.6, 1.3)
    else:                                                      # střih blíž: oloupané, bez pecek
        kamera((.060, 1.50 - .03 * (t - 14.78), .97), (.005, 2.35, .885), 41 - 2 * (t - 14.78)), svetla(1.6, 1.3)


def b4(t):
    """Táta začal moc brzy, celé náměstí na něj zírá."""
    u, chyt = od("b4", t), float(k(t, (16.52, 0.), (16.72, 1., "o")))
    P = ((.20, -.42, 1.50), (.20, -2.4, 1.44), 50 - 5 * chyt)
    mesto(t, (), P[0], zpet=True, na=(0, -2.4), poza=0)
    H = V((-.055, -.300, 1.445)) + V((-.05, -.05, -.10)) * chyt
    zahraj(J, lambda t: {**stuj(J, 0, -2.40, 180, L=(.13, -.25, 1.18), Ld=(-.45, -.8, .2), Lp=(-.6, .3, .6), R=tuple(H), Rd=(.10, .50, .86), Rp=(.3, .9, -.1), Rpole=(-.8, .2, -.6), pest=(46, 46), hlava=(-24 * chyt, -2)), **tvar(t, None, .1, Udiv=1.0 - .85 * chyt, OboNahoru=1., PohledL=0., tvare=.0)}, t)
    kul(0, prsty(J, "R")), dej("miskaJ", T(*(ruka(J, "L") + V((0, 0, -.035)))) @ Z4(1.15))
    c = ruka(J, "R") + V((0, .02, -.07))
    zahraj(M, lambda t: {**stuj(M, .60, -2.62, 196, bend=6, hlava=(26, 0), tilt=-4), **dict(L=tuple(smer((.44, -2.3, 1.2), c + V((.05, .02, -.02)), chyt)), Ld=(-.6, .3, .5), Lpole=(.7, .4, -.6), pest=(40, 20)), **tvar(t, "M", -.1, OboNahoru=-.2, Soustredeni=.0)}, t)
    zahraj(K, lambda t: {**stuj(K, -.50, -2.18, 150, L=(.08, -.15, .74), Ld=(-.45, -.8, .2), hlava=(-30, -24)), **tvar(t, None, -.2, Udiv=.5, OboNahoru=1.)}, t)
    kamera((P[0][0] + otr(u, .02, .02), *P[0][1:]), P[1], P[2]), svetla(1.8, 1.4)


# ============================================================================ dvanáct úderů, dvanáct kuliček
RS = {"M": (-.66, -4.45, 6), "K": (.02, -4.90, 0), "J": (.70, -4.40, -6)}      # rodina před průčelím, čelem ke kameře


def predni(t, P, bez=("girl_s",), **kw):
    """Záběr k průčelí s hodinami; vzadu dav."""
    mesto(t, bez, P[0], **{**dict(jen=lambda x, y: y > -4.2 or abs(x) > 3.2), **kw})
    KLIC.data.color = srgb("#FFE0BC")[:3]
    kamera((P[0][0], P[0][1], P[0][2] + otres(t)), P[1], P[2]), svetla(2.3, 1.6)


def zvon(t):
    """Velký zvon ve věži."""
    P = ((2.6, 2.6, 12.9), (.05, 9.7, 13.7), 40)
    mesto(t, (), P[0])
    kamera((P[0][0], P[0][1], P[0][2] + otres(t, .10)), P[1], P[2] - 3 * od("c1", t)), svetla(1.5, 1.5)


def c1(t):
    """Leden: co úder, to kulička."""
    if t < 17.98:
        return zvon(t)
    s = float(k(t, (19.45, 0.), (19.95, 1.)))
    P = kam_(((.02, -7.65 + .45 * float(k(t, (17.98, 0.), (19.4, 1.))), 1.20), (.02, -4.4, 1.80), 60), ((.52, -6.30, 1.42), (.66, -4.4, 1.62), 46), s)
    predni(t, P)
    pm = jedlik(M, *RS["M"], "M", 0., 1., L=(.12, -.25, 1.14))
    zahraj(M, lambda t: {**pm(t), **({} if t < 18.3 else do_sveta({}, *RS["M"], 0, dict(R=(-.22, -.30, 1.50 + .05 * w(t, 18.96)), Rd=(-.05, -.15, 1), Rp=(0, -1, 0))))}, t, ukaz="R" if t > 18.35 else ""), jidlo(M, pm, t, 0) if t < 18.3 else dej("miskaM", T(*(ruka(M, "L") + V((0, 0, -.035)))) @ Z4(1.15))
    pk = jedlik(K, *RS["K"], None, .62, 1.)
    zahraj(K, pk, t), jidlo(K, pk, t, 1)
    pj = jedlik(J, *RS["J"], "J", .62, .9)
    bi = w(t, 19.62, 20.6, .15, .2)
    zahraj(J, lambda t: (lambda d: {**d, **({} if bi < .01 else do_sveta({}, *RS["J"], 0, dict(R=smer((-.19, -.25, 1.19), (-.34, -.10, 1.62), bi), Rd=smer((.3, -.85, .25), (.25, .1, 1), bi), Rpole=(-1, 0, -.1)))), "pest": (46, 46 + 44 * bi), "tilt": 6 * bi, "Mrk": max(d["Mrk"], .0)})(pj(t)), t)
    jidlo(J, pj, t, 2) if bi < .01 else dej("miskaJ", T(*(ruka(J, "L") + V((0, 0, -.035)))) @ Z4(1.15))


def c2(t):
    """Únor: Kuba vyhodí kuličku a chytí ji do pusy."""
    u = od("c2", t)
    P = kam_(((-.10, -7.05, .98), (-.12, -4.7, 1.42), 56), ((.10, -6.55, 1.10), (.06, -4.8, 1.30), 49), float(k(u, (1.1, 0.), (1.7, .55, 'o'), (3, 1.))))
    predni(t, P)
    XK, YK = .24, -4.95
    chy = float(k(t, (21.30, 0.), (21.42, 1.)))
    zv = w(t, 21.55, 23.1, .2, .3)
    zahraj(K, lambda t: {**stuj(K, XK, YK, 0, .05 * zv * abs(math.sin(t * 8)), L=smer((.085, -.15, .74), (.24, -.12, 1.22), zv), Ld=smer((-.45, -.8, .2), (.1, 0, 1), zv), R=smer((-.14, -.20, .70 + .22 * float(k(t, (20.38, 0.), (20.58, 1., "o"), (20.9, 0.)))), (-.24, -.12, 1.22), zv), Rd=smer((.0, -.8, .5), (-.1, 0, 1), zv), Rp=(0, 0, 1), pest=(40 + 40 * zv, 14 + 66 * zv), hlava=(0, float(k(t, (20.45, -4.), (20.75, -30.), (21.36, -34.), (21.55, -2.)))), bend=float(k(t, (20.5, 4.), (21.2, -4.), (21.5, 4.)))),
                         **tvar(t, None, 1., tvare=plno(t - .7), Udiv=float(k(t, (20.7, 0.), (20.95, 1.8), (21.33, 1.8), (21.40, 0.))), OboNahoru=.6)}, t)
    if t < 21.37:
        a, b = prsty(K, "R", .0) + V((0, 0, .02)), usta_bod(K, .02)
        kul(1, hod((XK - .10, YK - .22, .98), b, .62, float(k(t, (20.56, 0.), (21.37, 1., "l")))) if t > 20.56 else a, 2.5)
    if zv < .01:
        dej("miskaK", T(*(ruka(K, "L") + V((0, 0, -.03)))) @ Z4(.85))
    pm = jedlik(M, -.52, -4.50, 10, "M", 0., 1.)
    ma_ = w(t, 20.95, 23.3)
    zahraj(M, lambda t: {**pm(t), **({} if ma_ < .02 else do_sveta({}, -.52, -4.50, 10, 0, dict(R=smer((-.19, -.26, 1.16), (-.25, -.26, 1.52 + .02 * sin(t, 9)), ma_), Rd=(-.05, -.15, 1), Rp=(0, -1, 0)))), "hlava": (-12 * w(t, 21.2, 22.0), -4), "tilt": 5 * sin(t, 2.6)}, t, ukaz="R" if ma_ > .3 else "")
    jidlo(M, pm, t, 0) if ma_ < .02 else dej("miskaM", T(*(ruka(M, "L") + V((0, 0, -.035)))) @ Z4(1.15))
    if t > 22.2:                                               # šťastný měsíc: srdíčka a jiskry kolem kluka
        JISK.vybuch(t, 22.3, (XK, YK - .1, 1.25), (0, 0, 1), 1.1, 1.1, 0, .5)


def c3(t):
    """Březen: tátovi se kulička odrazí od nosu – rovnou ke Kubovi."""
    u = od("c3", t)
    P = kam_(((.28, -6.95, 1.22), (.24, -4.6, 1.46), 58), ((.16, -6.62, 1.18), (.17, -4.6, 1.40), 53), float(k(t, (24.4, 0.), (25.2, 1.))))
    predni(t, P)
    XJ, YJ, XK, YK = .56, -4.60, -.24, -4.85
    N = V((XJ, YJ - .205, 1.700))                              # špička nosu
    hl = float(k(t, (23.45, -4.), (23.7, -22.), (24.18, -22.), (24.24, 6., "o"), (24.6, -2.)))
    zahraj(J, lambda t: {**stuj(J, XJ, YJ, -4, L=(.13, -.25, 1.18), Ld=(-.45, -.8, .2), Lp=(-.6, .3, .6), R=smer((-.20, -.30, 1.16 + .28 * float(k(t, (23.35, 0.), (23.58, 1., "o"), (23.9, .2)))), (-.085, -.235, 1.655), w(t, 24.55)), Rd=smer((.0, -.7, .7), (.45, .10, .88), w(t, 24.55)), Rp=smer((0, 0, 1), (0, 1, 0), w(t, 24.55)), Rpole=(-.9, .1, -.4), pest=(46, 14), hlava=(8 * sin(t, 9) * w(t, 24.7, 26.2), hl + 6 * w(t, 24.7)), bend=4 + 6 * w(t, 24.7)), **tvar(t, None, .5 - 1.1 * w(t, 24.24), Udiv=float(k(t, (23.6, 0.), (23.8, 1.5), (24.22, 1.5), (24.30, .5))), OboNahoru=1., Soustredeni=float(k(t, (23.9, 0.), (24.15, 1.), (24.45, 0.))), tvare=plno(23.4))}, t)
    dej("miskaJ", T(*(ruka(J, "L") + V((0, 0, -.035)))) @ Z4(1.15))
    sm = w(t, 24.62)
    pk = jedlik(K, XK, YK, 6, "K", 0., 1.)
    zahraj(K, lambda t: {**pk(t), **do_sveta({}, XK, YK, 6, 0, dict(R=(-.09, -.16, .74), Rd=(.45, -.8, .2), Rp=(.6, .3, .6), Rpole=(-.8, .3, -.5), L=smer((.13, -.14, .72), (.31, -.13, .99), sm), Ld=smer((-.3, -.85, .25), (.80, -.10, .55), sm), Lp=(0, 0, -1), Lpole=(.6, .3, -.7))), "hlava": (float(k(t, (23.5, 10.), (24.2, 26.), (24.56, 6.), (24.8, 10.))), float(k(t, (23.5, -6.), (24.25, -24.), (24.52, -20.), (24.62, 0.)))), "tvare": plno(23.4) + .5 * float(k(t, (24.50, 0.), (24.56, 1.2, "o"), (24.7, 1.))), "Udiv": max(usta(t, "K") * 1.7, float(k(t, (24.22, 0.), (24.34, 1.7), (24.50, 1.7), (24.55, 0.))))}, t, ukaz="L" if sm > .4 else "")
    dej("miskaK", T(*(ruka(K, "R") + V((0, 0, -.03)))) @ Z4(.85))
    if t < 24.52:
        st = V((XJ - .18, YJ - .36, 1.46))
        kul(2, prsty(J, "R", .0) + V((0, 0, .03)) if t < 23.56 else hod(st, N, .52, float(k(t, (23.56, 0.), (24.22, 1., "l")))) if t < 24.22 else hod(N, usta_bod(K, .02), .16, float(k(t, (24.22, 0.), (24.52, 1., "l")))), 2.5)


def olivy(t):
    na_komode(t)
    dej("olivy", T(.055, 2.20, KOMODA + .001) @ R4(-6) @ Z4(1.25))
    zv = float(k(t, (27.62, 0.), (27.85, 1., "o")))
    arny(t, KOCKA_K, 6, hl=(6, -4 * zv, 9 * sin(t, 2) * w(t, 27.7, 28.4)), Privrene=.45, Usmev=.35 + .75 * w(t, 27.6, 29.5) * (1 - usta(t, "A")), tlapky={"P.L": (.075 + .02 * zv, -.24, .20 * zv, -40 * zv)}, Mrk=puls(t, 28.36, .07, .05, .09), usi=6 * zv), cep_a()
    bpy.context.view_layer.update()
    p = A.arm.matrix_world @ A.P["tlapka_P.L"].head
    dej("oliva", T(p.x + .008, p.y - .030, p.z + .052) @ R4(0, 20) @ Z4(1.9), zv > .3)
    if t < 28.38:
        kamera((-.005, 1.32, .94), (-.005, 2.35, .890), 46 - 3 * (t - 27.55)), svetla(1.6, 1.3)
    else:
        kamera((.015, 1.48, .99), (-.052, 2.35, .955), 35 - 3 * (t - 28.38)), svetla(1.6, 1.3)


def c4(t):
    """Duben: apríl, byla to oliva."""
    if t >= 27.55:
        return olivy(t)
    X, Y = .30, -4.40
    ky = float(k(t, (26.84, 0.), (27.02, 1., "o")))
    P = ((X - .02, Y - 1.62 + .30 * float(k(t, (26.8, 0.), (27.4, 1.))), 1.60), (X, Y, 1.60), 42)
    predni(t, P)
    pj = jedlik(J, X, Y, 0, None, 0., .9)
    tr = .010 * sin(t, 52) * ky
    zahraj(J, lambda t: (lambda d: {**d, "hlava": (3 * sin(t, 40) * ky, d["hlava"][1] + 8 * ky), "tilt": 9 * ky, "Usmev": d["Usmev"] * (1 - ky) - .5 * ky, "Mrk": max(d["Mrk"], .85 * ky), "OboNahoru": .3 - 1. * ky, "Soustredeni": .5 * ky, "tvare": plno(t) + .3 * ky, "ramena": 12 * ky})(pj(t)), t)
    jidlo(J, pj, t, 3)
    kamera((P[0][0] + tr, P[0][1], P[0][2] + otres(t, .012)), P[1], P[2]), svetla(1.8, 1.6)
    KLIC.data.color = tuple(smer(srgb("#FFE0BC")[:3], srgb("#B4F07A")[:3], ky))      # po olivě zezelená


def c5(t):
    """Květen, lásky čas: místo pusy dostane táta hrozen."""
    SM = V((-.88, .47, 0)).normalized()                        # pohled na západ ke stromu ze světel
    N = V((SM.y, -SM.x, 0))
    ST = V((-1.25, -1.55, 0))
    P = kam_((tuple(ST - SM * 2.95 + V((0, 0, 1.38))), tuple(ST + V((0, 0, 1.36))), 50), (tuple(ST - SM * 2.35 + V((0, 0, 1.46))), tuple(ST + V((0, 0, 1.46))), 47), float(k(t, (29.5, 0.), (31.4, 1.))))
    mesto(t, ("girl_s",), P[0], jen=lambda x, y: not (x > -.9 and abs(y + 1.4) < 3.5) and math.hypot(x + 1.25, y + 1.55) > 1.3)
    yj, ym = 152 - 6, -28 + 6                                   # čelem k sobě
    nak = float(k(t, (29.9, 0.), (30.9, 1.), (31.55, 1.), (31.75, .1, "o")))
    zac = float(k(t, (31.36, 0.), (31.56, 1., "o")))
    J0, M0 = ST - N * (.40 + 1.5 * (1 - float(k(t, (29.44, 0.), (29.80, 1., 'o'))))), ST + N * .34
    zahraj(J, lambda t: {**stuj(J, J0.x, J0.y, yj, bend=4 + 20 * nak, hlava=(0, -12 * nak), L=(.20, -.34, 1.12 + .10 * nak), R=(-.18, -.30, 1.16 + .16 * nak), Ld=(-.4, -.7, .6), Rd=(.4, -.7, .6), tilt=-5 * nak),
                         **tvar(t, "J", .75 - 1.35 * nak * (1 - zac) * (1 - usta(t, "J")), OboNahoru=.6, Mrk=max(mrkani(t, 1.4), .92 * w(t, 31.05, 31.56, .15, .06)), tvare=plno(t) + 1.0 * float(k(t, (31.54, 0.), (31.62, 1.2, "o"), (31.8, .8))))}, t)
    u = usta_bod(J, -.01)
    b = u + (M0 - J0).normalized() * .035
    h0 = M0 - N * .10 + V((0, 0, 1.20)) - SM * .16
    G = V(smer(h0, b, zac))
    zahraj(M, lambda t: {**stuj(M, M0.x, M0.y, ym, bend=3 - 6 * nak * (1 - zac) + 9 * zac, hlava=(0, 3 - 5 * nak), tilt=5, L=(.13, -.24, 1.14), Ld=(-.45, -.8, .2), Lp=(-.6, .3, .6), pest=(46, 40)), "R": tuple(G + N * .115 + V((0, 0, -.025))), "Rd": tuple(-N + V((0, 0, .15))), "Rp": tuple(-SM * .3 + V((0, 0, 1))), "Rpole": tuple(N * .3 - SM * .5 - V((0, 0, .9))),
                         **tvar(t, "M", .6, OboNahoru=.4, tvare=plno(t - .3))}, t)
    if t < 31.60:
        kul(4, prsty(M, "R", .05), KUL)
    dej("miskaM", T(*(ruka(M, "L") + V((0, 0, -.035)))) @ Z4(1.15))
    q = random.Random(8)
    for i in range(12):                                        # srdíčka stoupají od táty, po hroznu popraskají
        z, a, r_ = 29.75 + .15 * i, q.uniform(0, 6.28), q.uniform(.12, .34)
        m = pop(t, z, 31.56 + .02 * i)
        c = ST - N * .30 + N * (.55 * q.random()) + V((0, 0, 1.55 + .34 * max(0, t - z) * q.uniform(.7, 1.2))) + SM * .25 * math.sin(a) + N * .05 * sin(t, 3, a)
        dej(f"srdce{i}", T(*c) @ R4(62 + 20 * sin(t, 2, a)) @ Z4(m * q.uniform(.75, 1.35) + 1e-4), m > .01)
    if t > 31.58:
        P = (tuple(ST - SM * 1.72 + V((0, 0, 1.56))), tuple(ST - N * .06 + V((0, 0, 1.55))), 40 - 3 * (t - 31.58))
    kamera((P[0][0], P[0][1], P[0][2] + otres(t)), P[1], P[2]), svetla(1.8, 1.5)


def c6(t):
    """Červen: Kuba má plnou pusu; poslední kulička vystřelí do objektivu."""
    X, Y = 0., -4.60
    pch, pr = float(k(t, (32.5, 0.), (32.9, 1.))), float(k(t, (34.84, 0.), (34.94, 1.)))
    tk = float(k(t, (33.7, 0.), (34.82, 1.), (34.92, 0.)))      # tlak: zrudne, vykulí oči, kamera se tlačí k němu
    P = ((.02, -5.72 + .10 * pch + .16 * tk, .93 + .02 * tk), (.02, -4.6, 1.045), 45)
    predni(t, P)
    tl = .05 * sin(t, 34) * w(t, 34.3, 34.86)
    cp = 1.05 + .75 * float(k(t, (32.62, 0.), (32.8, 1., "o"))) - .5 * pr
    zahraj(K, lambda t: {**stuj(K, X, Y, 0, L=smer((.13, -.175, .90), (.115, -.185, .935), w(t, 32.7)), R=smer((-.13, -.20, .85), (-.115, -.185, .935), w(t, 32.7)), Ld=(-.25, .1, 1), Rd=(.25, .1, 1), Lp=(-1, .2, 0), Rp=(1, .2, 0), Lpole=(.9, 0, -.5), Rpole=(-.9, 0, -.5), pest=(6, 6), hlava=(5 * sin(t, 6) * w(t, 33.2, 34.8), -5), tilt=100 * tl),
                         **tvar(t, "K", .1, tvare=cp + .06 * sin(t, 15) + .22 * tk, OboNahoru=1., Soustredeni=.5 * w(t, 34.3, 34.86), PohledL=.9 * w(t, 32.95, 33.35), PohledP=.9 * w(t, 33.5, 33.95), Udiv=max(.55 * usta(t, "K"), float(k(t, (34.80, 0.), (34.86, 1.5), (35.0, .9), (35.3, .3)))))}, t)
    if t > 34.84:
        a, b = usta_bod(K, -.01), V((P[0][0] + .012, P[0][1] + .105, P[0][2] + .006 - .012 * max(0, t - 35.05)))
        kul(5, a.lerp(b, float(k(t, (34.84, 0.), (35.0, 1., "l")))), 1.6, 60 * min(t, 35.) * 9)
    kamera((P[0][0] + (otr(t, 35.0, .012)) + .004 * tk * sin(t, 60), P[0][1], P[0][2] + otres(t, .012)), P[1], P[2]), svetla(1.8, 1.6)
    KLIC.data.color = tuple(smer(srgb("#FFE0BC")[:3], srgb("#FF6E50")[:3], tk))


def c7(t):
    """Červenec: s úderem spadnou kalhoty."""
    X, Y, YW = -.10, -2.45, 180
    pd = float(k(t, (UDER[6] + .02, 1.), (UDER[6] + .30, .13, "i"), (UDER[6] + .37, .20, "o"), (UDER[6] + .45, .13)))
    dl = w(t, UDER[6] + .10, UDER[6] + .62, .16, .34)
    P = ((.0, .62, 1.02 - .52 * dl), (X * .6, Y, 1.10 - .62 * dl + .20 * w(t, 36.3, a=.6)), 50)
    mesto(t, (), P[0], zpet=True, na=(X, Y) if t > 35.75 else None, poza=(2 if t > 37.25 else 0) if t > 35.6 else None)
    pada = t > UDER[6] + .10                                   # do té chvíle má obyčejné kalhoty, ať trenky neprosvítají
    trenky(pada)
    st = w(t, 35.80, a=.12)                                    # ztuhne, koleny k sobě
    zahraj(J, lambda t: {**stuj(J, X, Y, YW, L=smer((.13, -.25, 1.18), (.20, -.24, 1.00), st), Ld=smer((-.45, -.8, .2), (-.75, -.4, -.4), st), Lp=(-.6, .3, .6), R=smer((-.06, -.31, 1.43), (-.20, -.24, 1.02), st * w(t, 36.9, a=.2)), Rd=smer((.10, .50, .86), (.75, -.4, -.4), st * w(t, 36.9, a=.2)), Rp=(.3, .9, -.1), Rpole=(-.8, .2, -.6), pest=(20, 40), bend=4, hlava=(0, float(k(t, (35.5, -6.), (35.75, -6.), (35.95, 26., "o"), (36.75, 24.), (37.0, -4.)))), kolena=(0, -1, .1)),
                         **tvar(t, None, .1, Udiv=float(k(t, (35.5, 1.1), (35.8, 1.1), (36.0, .5))), OboNahoru=1., tvare=.8)}, t)
    if pada:
        srdicka()
    dej("kalhoty", T(X, Y, .035) @ R4(YW) @ Matrix.Diagonal((1.14 + .16 * (1 - pd), 1.14 + .16 * (1 - pd), .93 * pd, 1)), pada)
    if t < 36.9:
        kul(6, prsty(J, "R"))
    zahraj(K, lambda t: {**stuj(K, -.60, -2.72, 150, .03 * w(t, 36.6) * abs(sin(t, 11)), L=smer((.08, -.15, .74), (.26, -.18, .80), w(t, 36.5)), Ld=smer((-.3, -.85, .25), (.75, -.6, -.1), w(t, 36.5)), Lpole=(.6, .3, -.7), R=(-.08, -.15, .74), Rd=(.4, -.8, .2), pest=(60, 40), hlava=(20 * w(t, 36.2), -4), bend=4 + 6 * w(t, 36.0) * abs(sin(t, 11))), **tvar(t, None, 1., Udiv=.6 * w(t, 36.0), Mrk=.75 * w(t, 36.0), OboNahoru=.7, tvare=1.)}, t)
    PRACH.vybuch(t, UDER[6] + .28, (X, Y + .1, .04), (0, 0, .4), 1.2, .9, 0, 1.6)
    obri(t, (.6, -47., -27. - 3 * w(t, 35.9, a=.7)), 180, 112, hl=(0, 10 * w(t, 35.9, a=.6), 4 * sin(t, 1.2)), Zornice=.5 + .45 * w(t, 35.8), Usmev=.8 * (1 - usta(t, "A")), Privrene=.3 * w(t, 36.9))
    kamera((P[0][0], P[0][1], P[0][2] + otres(t, .03)), P[1], P[2]), svetla(1.8, 1.4)


def c8(t):
    """Srpen: červené prádlo nosí lásku; táta dělá toreadora s vlastními kalhotami."""
    XJ, YJ, XM, YM = .16, -4.45, -.66, -4.62
    ol = float(k(t, (40.86, 0.), (41.08, 1., "o")))
    P = kam_(((.0, -8.05, 1.10), (.0, -4.5, 1.20), 53), ((.08, -7.60, 1.05), (.08, -4.5, 1.14), 52), float(k(t, (38.24, 0.), (41.0, 1.))))
    if t > 40.88:
        P = ((.16, -6.95, 1.12), (.10, -4.5, 1.22), 50 - 4 * (t - 40.88))
    predni(t, P, poza=2 if t > 40.9 else None)
    trenky(True)
    mava = 14 * sin(t, 4.6)
    zahraj(J, lambda t: {**stuj(J, XJ, YJ, -4 - 40 * ol + 360 * float(k(t, (39.34, 0.), (40.12, 1.))), L=smer((.54, -.16, 1.34 + .03 * sin(t, 4.6)), (.56, -.22, 1.30), ol), R=smer((-.27, -.06, 1.06), (.16, -.42, 1.30), ol), Ld=(.5, -.6, -.4), Rd=smer((.55, -.55, -.35), (.7, -.5, -.3), ol), Rp=smer((.5, .5, .2), (0, 0, -1), ol), Lpole=(.6, .4, -.6), Rpole=smer((-1, .3, 0), (-.7, -.2, -.5), ol), pest=(60, 40 + 20 * ol), bend=2 - 10 * ol, twist=16 * ol, hlava=(26 * ol, -6 - 8 * ol), side=(5 * sin(t, 4.6) - 3) * (1 - ol)),
                         **tvar(t, "J", .95, OboNahoru=.7, tvare=1. - .55 * w(t, 40.8))}, t)
    srdicka()
    a = prsty(J, "L", .02)
    b = a.lerp(prsty(J, "R", .02), 1.) if ol > .5 else a + V((-.24, -.14, -.02))      # jednou rukou, při „¡Olé!“ oběma
    e = (a - b).normalized()
    dej("muleta", Matrix.Translation((a + b) / 2 if ol > .5 else a + V((0, 0, .01))) @ Matrix((e, V((0, 0, 1)).cross(e), V((0, 0, 1)))).transposed().to_4x4() @ R4(mava * .6 + 25 * ol * sin(t, 7), "X") @ Matrix.Diagonal((max(.6, (a - b).length / .42), 1, 1, 1)))
    zahraj(M, lambda t: {**stuj(M, XM, YM, 10, L=smer((.13, -.25, 1.16), (.46, -.22, 1.20 + .05 * sin(t, 6)), w(t, 38.4)), Ld=smer((-.4, -.8, .2), (.85, -.2, .3), w(t, 38.4)), Lp=(0, -.5, .8), R=(-.22, -.24, 1.12 + .10 * w(t, 39.4, 41.)), Rd=(-.4, -.6, .6), pest=(4, 20), hlava=(float(k(t, (38.3, 0.), (38.7, 22.), (39.4, 0.), (40.2, 0.), (41.0, 24.))), 0), tilt=5 * sin(t, 2.4)), **tvar(t, "M", .9, OboNahoru=.5, tvare=.45)}, t)
    q = random.Random(12)
    for i in range(24):                                        # růže a srdíčka padají z nebe
        x, y, z0, v, f = q.uniform(-1.25, 1.35), q.uniform(-4.2, -3.4) if i % 3 else q.uniform(-5.6, -5.2), 3.4 + 2.6 * q.random(), q.uniform(.9, 1.5), q.random() * 6
        z = z0 - v * max(0, t - 38.35)
        jm = f"ruze{i // 2}" if i % 2 else f"srdce{i // 2}"
        dej(jm, T(x + .08 * sin(t, 2, f), y, max(z, .03)) @ R4(40 * sin(t, 1.5, f), 60 * sin(t, 1.1, f) if i % 2 else 0, 160 if i % 2 else 0) @ Z4(1.15 if i % 2 else 1.0), t > 38.35 and z > .02)


def c9(t):
    """Září: do školy? Kuba nabízí zářijovou kuličku holubovi, ten taky nechce."""
    u = od("c9", t)
    P = ((1.93 - .04 * u, -9.62 + .10 * u, 1.18), (1.93, -7.4, 1.185), 46) if t < 43.80 else ((2.02, -9.05, 1.24), (2.13, -7.9, 1.195), 31 - 4 * (t - 43.80))
    XK, YK, B = 1.70, -7.34, V((2.17, -7.90, .925))
    predni(t, P, jen=lambda x, y: y > -5.2 and math.hypot(x - 1.9, y + 6) > 1.6)
    nab = w(t, 42.6, 43.9, .25, .3)
    zahraj(K, lambda t: {**stuj(K, XK, YK, 14, .06, L=(.10, -.18, .90), Ld=(-.3, -.8, .3), R=(-.10, -.20, .84), pest=(30, 30), hlava=(float(k(t, (41.9, 0.), (42.6, 0.), (42.85, 26.), (43.7, 26.), (43.95, 0.))), -2), tilt=-6 * w(t, 42.0)), **do_sveta({}, XK, YK, 14, .06, dict(L=smer((.10, -.22, .92), (.21, -.38, 1.07), nab), Ld=smer((-.3, -.8, .3), (.45, -.55, .55), nab), Lpole=(.8, .1, -.6))),
                         **tvar(t, "K", -.35, OboNahoru=.55 + .4 * usta(t, "K"), Smutek=.9 * w(t, 42.0), tvare=1.25)}, t)
    G = prsty(K, "L", .03) + V((0, 0, .02))
    kul(8, G, 1.5)
    ne = w(t, 43.45, a=.25)                                    # holub kulturně odmítne: podívá se, přivře oči a otočí hlavu
    holub(T(*B) @ R4(-38 + 10 * ne) @ Z4(1.25), (float(k(t, (42.4, 0.), (42.7, -36.), (43.35, -36.), (43.62, 62., "o"))), -6 + 6 * w(t, 42.7, 43.3), 8 * w(t, 42.8, 43.3)), .42 + .5 * ne * (t > 43.7))
    kamera((P[0][0], P[0][1], P[0][2] + otres(t)), P[1], P[2]), svetla(1.8, 1.5)


TUK = [UDER[9] + .04, UDER[9] + .34, 46.60, 46.90]             # kocour ťuká drápem na sklo
tres = lambda t: sum(math.exp(-6 * (t - a)) * math.sin(46 * (t - a)) for a in TUK if t > a)
sila = lambda t: min(1, sum(math.exp(-3 * (t - a)) for a in TUK if t > a))


def krik(t):
    """Kocourovýma očima: Marmodl na něj shora křičí, ostatní balancují."""
    u, ot, s = t - 45.12, tres(t), sila(t)
    P = kam_(((-.10, -6.15, 2.95), (.02, -2.7, 1.22), 50), ((-.12, -5.35, 2.62), (-.06, -2.75, 1.34), 48), float(k(u, (0, 0.), (1.4, 1.))))
    mesto(t, ("girl_s",), P[0], jen=lambda x, y: y > -1.2)
    zahraj(M, lambda t: {**stuj(M, -.20, -2.95, 4, L=(.25, -.32, 1.60 + .07 * sin(t, 15)), Ld=(-.05, -.25, 1), Lp=(0, -1, 0), Lpole=(.9, .2, -.4), R=(-.24, -.14, 1.04), Rd=(.5, -.6, -.4), pest=(92, 30), side=6 * ot, bend=9, hlava=(-3, -21), tilt=4 * sin(t, 9)), **tvar(t, "M", OboNahoru=-1.2, Usmev=1.1 * usta(t, "M") - .35, Udiv=1.6 * usta(t, "M"), tvare=.35)}, t)
    zahraj(J, lambda t: {**stuj(J, .52, -2.40, -12, L=(.46, -.12, 1.30 + .10 * sin(t, 9)), R=(-.44, -.12, 1.30 - .10 * sin(t, 9)), Ld=(.8, -.2, .3), Rd=(-.8, -.2, .3), side=9 * ot + 4 * sin(t, 5), bend=8, boky=(0, 0, -.05 * s), hlava=(4, -22)), **tvar(t, None, -.3, Udiv=.55, OboNahoru=1., tvare=1.4)}, t)
    zahraj(K, lambda t: {**stuj(K, -.80, -2.45, 12, L=(.13, -.10, 1.10), R=(-.13, -.10, 1.10), Ld=(-.5, .3, .8), Rd=(.5, .3, .8), side=-8 * ot, bend=6, hlava=(-4, -24)), **tvar(t, None, -.4, Udiv=.7, OboNahoru=1., tvare=1.5)}, t)
    srdicka()
    kamera((P[0][0] + .05 * ot, P[0][1], P[0][2] + .05 * ot), P[1], P[2], 2 * ot), svetla(1.9, 1.5)


def c10(t):
    """Říjen: obří dráp ťuká na sklo, náměstí se třese."""
    trenky(True)
    if 45.12 <= t < 46.50:
        return krik(t)
    KDE, YW, VEL = (-4.5, -44., -25.), 176, 112
    ven = V((-.22, -.80, .52)).normalized()
    dl = V((0, 0, Z_KUP)) + ven * (R_KUP + .4)
    pr = max(float(k(t, (a - .16, 0.), (a, 1., "i"), (a + .10, .2, "o"), (a + .2, 0.))) for a in TUK)
    ot, s = tres(t), sila(t)
    P = ((.35, .95, .78), (-.05, -4., 2.62), 68)
    mesto(t, (), P[0], zpet=True)
    pb = dl + ven * (4.5 * (1 - pr))
    X = T(*KDE).inverted() @ (pb + ven * 2.0)
    X = R4(-YW) @ (X / VEL)
    obri(t, KDE, YW, VEL, hl=(8, 6, 7 * sin(t, 1.6)), krk=(0, 4, 0), Zornice=.95, Usmev=.6, tlapky={"P.L": (X.x, X.y, X.z, -60)})
    dej("drap", T(*(pb + ven * 1.6)) @ (-ven).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Z4(2.0))
    for a in TUK[::-1]:
        if t > a:
            vlna(t, a, dl, .7, 4.5)
            break
    ob = float(k(t, (44.60, 0.), (44.98, 1.)))                 # leknou se a otočí se za ním
    for q, x, y, od_, do, h, tv in ((J, .92, -2.7, 204, 346, (0, -16), 1.4), (M, -.66, -2.15, 150, 22, (0, -16), .55), (K, .18, -2.05, 166, 8, (0, -20), 1.5)):
        v = RODINA[q.druh][0] / .942
        pest = q is M and t > 46
        zahraj(q, lambda t, q=q, x=x, y=y, od_=od_, do=do, h=h, tv=tv, v=v, pest=pest: {**stuj(q, x, y, od_ + (do - od_) * ob, L=(.42 * v, -.10 * v, (1.32 + .1 * sin(t, 9) * s) * v) if not pest else (.24, -.24, 1.66 + .06 * sin(t, 15)), R=(-.42 * v, -.10 * v, (1.32 - .1 * sin(t, 9) * s) * v), Ld=(.8, -.2, .3) if not pest else (0, -.2, 1), Rd=(-.8, -.2, .3), Lp=(0, -.3, -1) if not pest else (0, -1, 0), pest=(92 if pest else 10, 10), side=9 * ot * (-1 if q is M else 1), bend=8 + 5 * s, boky=(0, 0, -.05 * s * v), hlava=h), **tvar(t, "M" if q is M else None, -.35, Udiv=.8 * s, OboNahoru=1., tvare=tv)}, t)
    srdicka()
    PRACH.vybuch(t, TUK[0] if t < 46.3 else TUK[2], (0, -5, 5.4), (0, 0, -1), 2.2, 1.6, 0, 3.0)
    kamera((P[0][0] + .06 * ot, P[0][1], P[0][2] + .05 * ot + otres(t, .03)), (P[1][0], P[1][1], P[1][2] - .10 * ot), P[2], 2.2 * ot), svetla(1.9, 1.5)


def tlaci(t, posun, naklon=0.):
    """Kocour strká sněžítko tlapkou k hraně komody."""
    na_komode(t)
    p = MISTA["es"] + V((.02 * posun, -.20 * posun, 0))
    polozit("es", T(*p) @ T(0, -.075, 0) @ R4(naklon, "X") @ T(0, .075, 0) @ R4(4 * sin(t, 30) * (.1 < posun < .95) * .2))
    arny(t, KOCKA_K + V((.02, -.02 - .05 * posun, 0)), 14, hl=(float(k(t, (47.5, 24.), (47.72, -14., "o"), (48.8, -14.), (50.3, 18.))), 2, 5 * sin(t, 1.3)), Privrene=.55, Zornice=.6, Usmev=.3 * (1 - usta(t, "A")), tlapky={"P.L": (.185, -.10 - .13 * posun, .115, -24)}, usi=0), cep_a()


def c11(t):
    """Listopad: Arny se „jenom dívá“; uvnitř se nakloní celé náměstí."""
    if t < 48.86:
        ps = float(k(t, (47.55, 0.), (47.75, .28, "o"), (48.0, .30), (48.2, .56, "o"), (48.45, .58), (48.68, .90, "o"), (48.9, .92)))
        tlaci(t, ps, -5 * float(k(t, (48.6, 0.), (48.86, 1.))))
        kamera((.26, 1.22, .92), (.035, 2.30, .875), 47), svetla(1.6, 1.3)
        return
    u = t - 48.86
    s = float(k(u, (0, 0.), (.5, 1.), (1.56, 1.35)))
    P = ((.05, -7.2, 1.35), (0, -4.4, 1.62), 60)
    kl = 1.15 * s + .12 * u                                    # sjíždějí doprava
    predni(t, P, vir=.3)
    DAV.set(t, lambda x, y: y > -4.2 or abs(x) > 3.2, T(1.6 * s * u, 0, 0), poza=2)
    pol = dict(side=-16 * s, bend=8)
    zahraj(J, lambda t: {**stuj(J, .30 + kl * .55, -4.35, 24, L=(.46, -.16, 1.36 + .12 * sin(t, 13)), R=(-.44, -.16, 1.50 - .12 * sin(t, 13)), Ld=(.8, -.2, .3), Rd=(-.7, -.2, .5), hlava=(-10, 0), **pol), **tvar(t, None, -.4, Udiv=1.1, OboNahoru=1., tvare=1.5)}, t)
    trenky(True), srdicka()
    zahraj(M, lambda t: {**stuj(M, -.95 + kl * .7, -4.5, 14, L=(.42, -.24, 1.34 + .1 * sin(t, 12)), R=(-.40, -.16, 1.46 - .1 * sin(t, 12)), Ld=(.8, -.2, .3), Rd=(-.7, -.2, .5), hlava=(0, -4), **pol), **tvar(t, None, -.3, Udiv=.9, OboNahoru=1., tvare=.7)}, t)
    zahraj(K, lambda t: {**stuj(K, -.45 + kl * .75, -5.05, 6, L=(.13, -.10, 1.08), R=(-.13, -.10, 1.08), Ld=(-.5, .3, .8), Rd=(.5, .3, .8), hlava=(0, -8), **pol), **tvar(t, "K", -.2, OboNahoru=1., tvare=1.3)}, t)
    dej("miskaM", T(-1.2 + 3.4 * s * (.3 + u), -4.9, .05) @ R4(0, 90 + 500 * u) @ Z4(1.15))
    kamera((P[0][0], P[0][1], P[0][2] + .01 * sin(t, 40)), P[1], P[2], 20 * s), svetla(1.9, 1.5)


def c12(t):
    """Prosinec: sněžítko padá, uvnitř je beztíže a táta loví poslední kuličku."""
    u = od("c12", t)
    if u < .50:
        tlaci(t, 1., -5)
        pd = max(0, u - .06)
        polozit("es", T(*(MISTA["es"] + V((.02, -.235 - .30 * pd, -4.9 * pd * pd)))) @ T(0, 0, .1) @ R4(-5 - 260 * pd, "X") @ T(0, 0, -.1))
        kamera((.36, 1.12, .80 - 2.2 * pd * pd), (.10, 2.16, .80 - 4.0 * pd * pd), 50), svetla(1.6, 1.3)
        return
    v = t - 50.92
    P = ((.0, -7.75, 2.10), (0, -4.4, 2.30), 60)
    predni(t, P, vir=.8, nahoru=2.6, let=.25 + .35 * v, poza=2)
    OTOC.inputs["Rotation"].default_value = (rad(150 * v), rad(60 * v), rad(-50))
    chyt = float(k(t, (52.16, 0.), (52.36, 1.)))
    s = float(k(t, (50.92, 0.), (52.30, 1.)))
    trenky(True)
    ZK = V((-.14 + .10 * s, -5.10, 2.46 + .05 * sin(v, 3)))        # poslední kulička
    X = T(.86 - .46 * s, -4.95, 2.40 + .06 * sin(v, 2.2)) @ R4(-64, 62 - 10 * s, 14 * sin(v, 3)) @ T(0, 0, -1.50)
    zahraj(J, lambda t: {**leti(J, t * 1.5, 1.), **({} if v < .2 else dict(L=(.24, -.62, 1.62), R=(-.24, -.62, 1.62), Ld=(0, -1, .2), Rd=(0, -1, .2))), "hlava": (0, -34), **tvar(t, "J", .4, Udiv=max(1.7 * usta(t, "J"), float(k(t, (51.6, 0.), (51.9, 1.7), (52.28, 1.7), (52.34, 0.)))), OboNahoru=1., tvare=1.5)}, t, X)
    srdicka()
    if t < 52.31:
        kul(11, smer(ZK, usta_bod(J), float(k(t, (52.08, 0.), (52.31, 1.)))), 2.1, 200 * v)
    zahraj(M, lambda t: {**leti(M, t * 1.1, 3.), "fL": (.105, -.01, .10, 9, 14), "fR": (-.105, -.01, .10, -9, 14), **tvar(t, None, .3, Udiv=.6, OboNahoru=1., tvare=1.2)}, t, T(-.62 - .05 * v, -4.3, 1.72 + .2 * v) @ R4(30, -20 + 20 * v, 38 - 30 * v) @ T(0, 0, -.95))
    zahraj(K, lambda t: {**leti(K, t * 1.4, 5.), **tvar(t, None, .9, Udiv=.7, OboNahoru=1., tvare=1.6)}, t, T(.10 + .15 * v, -5.3, 1.36 - .05 * v) @ R4(-20, 120 * v - 60, 30 + 60 * v) @ T(0, 0, -.6))
    for i, q in enumerate("JMK"):
        dej("miska" + q, T(-.6 + .62 * i, -4.6 + .2 * i, 2.95 - .5 * (i % 2) + .15 * v) @ R4(40 * i, 160 * v + 90 * i, 80 * v) @ Z4(1.2))
    kamera(P[0], P[1], P[2] - 6 * v, 14 * sin(v, 2.4)), svetla(1.9 + 5 * float(k(t, (52.42, 0.), (52.62, 1.))), 1.5)


# ============================================================================ zpátky doma
OHNOSTROJ = [(52.9 + .47 * i, (1.35 + 2.4 * ((i * .618) % 1), 6.6 + (i % 3) * .8, 1.75 + 1.5 * ((i * .37) % 1)), .75 + .35 * ((i * .7) % 1), ("#FFC23D", "#FF3B4E", "#4FC3FF", "#FF6FB5", "#7CE07A")[i % 5]) for i in range(15)]


def gauc(t, *dalsi):
    """Rodina v krojích dopadla na gauč, za oknem ohňostroj, všude konfety."""
    scena("byt", ("hostina", "balonky"))
    palba(t, OHNOSTROJ, (1.5, 2.3, 1.9), 5., (1.8, 1.0, .9))
    KONF.vybuch(t, T_DOPAD + .16, (1.88, .85, .9), (0, -.25, 1), 5.2, .75, .012, 1.5)


SKOK = lambda t, d0, h=.62: (max(0, d0 - (t - T_DOPAD)) * 5.2 if t - T_DOPAD < d0 else h * .28 * abs(math.sin(math.pi * min(1, (t - T_DOPAD - d0) / .42))) * (t - T_DOPAD - d0 < .42))


XJ_, XK_, XM_ = 2.30, 1.52, 1.90                             # na gauči táta a Kuba, Marmodl dopadla za něj


def d1(t):
    """Dopad na gauč: stihli jsme to!"""
    gauc(t)
    trenky(True)
    for q, x, d0 in ((J, XJ_, .10), (K, XK_, .20)):
        def p(t, q=q, x=x, d0=d0):
            z, v, jas = SKOK(t, d0), RODINA[q.druh][0] / .942, w(t, 54.36, 55.9)
            sm = w(t, 53.0, 54.3)
            d = sed_gauc(q, x, t, bend=10 + 5 * sm * abs(math.sin(t * 14)) - 6 * jas, hlava=(0, -4 - 8 * jas), tilt=(4 if q is J else -4) * sin(t, 2.2))
            for a in ("hip", "L", "R", "fL", "fR"):
                d[a] = (*d[a][:2], d[a][2] + z, *d[a][3:])
            if z > .02 and t - T_DOPAD < .3 or jas > 0:
                n, h = jas if jas > 0 else 1., (.545 if q is not K else .50) + z
                d["L"], d["R"] = smer(d["L"], (x + .30 * v, 1.30 - .20 * v, h + 1.02 * v), n), smer(d["R"], (x - .30 * v, 1.30 - .20 * v, h + 1.02 * v), n)
                d["Ld"], d["Rd"], d["Lpole"], d["Rpole"], d["pest"] = (.2, -.1, 1), (-.2, -.1, 1), (.9, .1, -.4), (-.9, .1, -.4), (8, 8)
            return {**d, **tvar(t, None, 1., Udiv=max(.75 * sm * abs(math.sin(t * 13)), .8 * jas), OboNahoru=.7, Mrk=max(mrkani(t, x), .6 * sm), tvare=float(k(t, (52.6, 1.5), (54.2, 1.2), (55.5, .5))))}
        zahraj(q, p, t)
        if q is J:
            srdicka()
    vz = float(k(t, (52.80, 0.), (53.02, 1.08, "o"), (53.16, 1.)))
    jas, sm = w(t, 54.36, 55.9), w(t, 52.85, 53.3)
    zahraj(M, lambda t: {**stuj(M, XM_, 2.10, 0, -1.15 * (1 - vz), bend=8 + 5 * sm * abs(math.sin(t * 13)) - 6 * jas, hlava=(4 * sin(t, 1.7), -3 - 8 * jas), tilt=-5 * sin(t, 2.2), L=smer((.24, -.30, 1.10), (.34, -.12, 1.78 + .04 * sin(t, 12)), jas), R=smer((-.24, -.30, 1.10), (-.34, -.12, 1.78 - .04 * sin(t, 12)), jas), Ld=smer((-.5, -.7, -.2), (.25, 0, 1), jas), Rd=smer((.5, -.7, -.2), (-.25, 0, 1), jas), Lpole=(.9, .2, -.4), Rpole=(-.9, .2, -.4), pest=(12, 12)),
                         **tvar(t, "M", 1., OboNahoru=.7, Mrk=max(mrkani(t, 2.), .6 * sm), tvare=.8 * float(k(t, (52.6, 1.2), (55.5, .5))))}, t)
    do = 53.05
    zk = float(k(t, (T_DOPAD, 0.), (do, 1., "i")))
    polozit("es", T(1.80, .42, .386 + 1.1 * (1 - zk)) @ R4(200 * (1 - zk), 0, 24 * otr(t, do, 1.))), hodiny(17.6)
    P = kam_(((1.90, -1.72, 1.06), (1.90, 1.2, 1.08), 52), ((1.90, -1.22, 1.14), (1.90, 1.2, 1.17), 51), float(k(t, (52.62, 0.), (55.7, 1.))))
    kamera((P[0][0], P[0][1], P[0][2] + otr(t - T_DOPAD, .10, .06)), P[1], P[2]), svetla(1.7, 1.4)


def d2(t):
    """Kuba se ptá diváka."""
    gauc(t)
    trenky(True)
    u = w(t, 56.0)
    P = ((XK_ + .05, -.16 + .10 * float(k(t, (55.76, 0.), (57.4, 1.))), 1.12), (XK_ + .05, 1.2, 1.07), 46)
    hraj(J, {**sed_gauc(J, 2.20, t, hlava=(-20, 0), side=-8), **tvar(t, None, .9, tvare=.6)}), srdicka()
    zahraj(M, lambda t: {**stuj(M, XM_ - .12, 2.08, -8, bend=20, hlava=(4, -14), tilt=5 + 3 * sin(t, 2.), L=(.22, -.34, 1.00), R=(-.22, -.34, 1.00), Ld=(-.6, -.7, -.1), Rd=(.6, -.7, -.1), pest=(12, 12)), **tvar(t, None, .9, OboNahoru=.5, tvare=.5)}, t)
    zahraj(K, lambda t: {**sed_gauc(K, XK_, t, bend=14, hlava=(0, -4), tilt=5 * sin(t, 2.6), R=smer((XK_ - .11, 1.10, .56), (XK_ - .10, .955, .815 + .012 * sin(t, 9)), u), Rd=smer((.2, -.9, -.2), (.16, -1, .22), u), Rp=(.2, 0, -1), Rpole=(-.8, .1, -.6), pest=(20, 30 + 62 * u)), **tvar(t, "K", 1., OboNahoru=.7, tvare=.55)}, t, ukaz="R" if u > .3 else "")
    kamera(*P), svetla(1.7, 1.4)


def d3(t):
    """Arny shodí další sněžítko: příště Japonsko."""
    scena("byt", ("hostina", "balonky"))
    trenky(False)
    palba(t, OHNOSTROJ, (1.5, 2.3, 1.9), 2.5, (0, 2.3, .8))
    pol = V((.565, 2.345, KOMODA))                             # Arny si k němu přisedl
    ps = float(k(t, (57.62, 0.), (57.85, .30, "o"), (58.02, .32), (58.22, .66, "o"), (58.42, .68), (58.72, 1.05, "i")))
    pd = .322 * (1 - math.exp(-max(0, t - 58.74) / .40))       # pád, který se zpomaluje, až sněžítko visí těsně nad podlahou
    p = MISTA["jp"] + V((-.02 * ps, -.225 * ps - .16 * pd, -4.9 * pd * pd))
    polozit("jp", T(*p) @ T(0, 0, .1) @ R4(-7 * float(k(t, (58.55, 0.), (58.74, 1.))) - 150 * pd, "X") @ R4(6) @ T(0, 0, -.1))
    s = float(k(t, (58.66, 0.), (59.4, 1.)))
    arny(t, V((.135, 2.385, KOMODA)), 8, hl=(float(k(t, (57.4, -8.), (58.75, -8.), (59.0, 14.))), 16 * s, 5 * sin(t, 1.4)), Privrene=.5 - .35 * s, Zornice=.5 + .5 * s, Usmev=.55 * (1 - usta(t, "A")), tlapky={"P.L": (.205 - .03 * ps, -.08 - .15 * ps, .115, -24)}), cep_a()
    for o, _ in SNEZITKA["es"]:
        o.hide_render = True
    if t > 58.62:                                              # Marmodl skočí po podlaze a natahuje ruce pod sněžítko
        sk = float(k(t, (58.66, 0.), (59.42, 1., "o")))
        c = V((p.x + .035 + 1.1 * (1 - sk), p.y - .02, .62 - .57 * float(k(t, (58.66, 0.), (59.36, 1., "i")))))
        zahraj(M, lambda t: {**stuj(M, 0, 0, 0, L=(.085, -.07, 1.92), R=(-.085, -.07, 1.92), Ld=(-.05, -.12, 1), Rd=(.05, -.12, 1), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(4, 4), hlava=(0, -30)), **tvar(t, "M", -.6, Udiv=max(1.7 * usta(t, "M"), .5), OboNahoru=1.)}, t, T(*c) @ R4(-90, "Y") @ R4(90) @ T(0, .07, -1.98))
    P = kam_(((.36, 1.36, .90), (.30, 2.32, .86), 44), ((.50, 1.20, .80), (.46, 2.02, .60 - 2.6 * pd * pd), 50), s)
    kamera(*P), svetla(1.6, 1.3)


_f = {n: globals()[n] for n, *_ in ZABERY}


def _bez_trenek(f):
    def g(t):
        trenky(False)
        return f(t)
    return g


nastav = zabery([(a, b, _f[n] if n in ("c7", "c8", "c10", "c11", "c12", "d1", "d2") else _bez_trenek(_f[n])) for n, a, b in ZABERY])
if __name__ == "__main__":
    a_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [0, 1]
    renderuj(nastav, *a_)
