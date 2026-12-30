"""
Režie filmu „Skotsko: kdo vejde první“ (60 s, 9:16): předsíň → kouzelné sněžítko → edinburská ulička a kilty → průvod s pochodněmi →
ohnivé koule ve Stonehavenu → půlnoc u chaloupky a hádka, kdo vejde první → Arny na trůnu.
Spuštění:  DIL=sk POSTEL_OUT=skotsko_out blender -b --factory-startup -P snezitko_sk_scena.py -- část počet      zkušební snímky: ST=0.5,2.1
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_sk_veci import *          # noqa: E402,F403

KL = J.body.data.shape_keys.key_blocks


def kilt(padak=0., vitr=0.):
    """Tátův kilt: otevřený jako padák, nebo zvednutý větrem."""
    KL["Padak"].value, KL["Vitr"].value = padak, vitr


def skot(t, *a, **q):
    kilt(), masle(True)
    sc.view_settings.exposure = 0.
    sk(t, *a, **q)


tb = lambda x, y, yaw, z=0.: (lambda *p: tuple(Rz(-yaw) @ (V(p) - V((x, y, z)))))      # svět → prostor těla (ruce, které něco drží)
sm_ = lambda yaw, *v: tuple(Rz(-yaw) @ V(v))                    # světový směr → prostor těla
dol = lambda t, t0, t1: kk(t, (t0, 0.), (t1, 1.))


def beh(q, x, y, yaw, t, z=0., tempo=14., krok=1., f=0., **kw):
    """Běh nebo chůze (krok < 1): nohy se střídají, ruce jdou proti nim."""
    v, a = RODINA[q.druh][0] / .942, t * tempo + f
    b, _ = prostor(x, y, yaw, z)
    s_ = math.sin(a) * krok
    d = stuj(q, x, y, yaw, z, boky=(0, -.05 * krok, (-.045 * krok + .05 * abs(math.cos(a)) * krok) * v), bend=11 * krok, pest=(60, 60), kolena=(0, -1, .1),
             L=(.27 * v, (-.10 + .30 * s_) * v, (.98 - .12 * s_) * v), R=(-.27 * v, (-.10 - .30 * s_) * v, (.98 + .12 * s_) * v), Ld=(-.1, -.8, .5), Rd=(.1, -.8, .5))
    for s, sg in (("L", 1), ("R", -1)):
        c, zd = math.sin(a + (0 if sg > 0 else math.pi)), max(0, math.cos(a + (0 if sg > 0 else math.pi)))
        d["f" + s] = (*b(sg * SIRE[q] * .8, -.36 * c * krok * v, MIRY[q][1] + .22 * zd * krok * v), yaw, (34 * zd - 14 * max(0, c)) * krok)
    return do_sveta(d, x, y, yaw, z, kw)


def pochodne(i, q, s, tilt=0., vel=1., fi=0., oh=1.):
    """Pochodeň v ruce; vrátí její plamen."""
    M_ = T(*ruka(q, s)) @ R4(0, tilt, fi) @ Z4(vel)
    dej(f"pochoden{i}", M_)
    return (*(M_ @ OHEN_P), oh)


def ohne(t, L, stopy=(), delka=.34, r_=.135):
    """Plameny navíc (až po skot(), když už stojí ruce)."""
    PLAM.set(t, [*L, *BRANA_OHNE]), STOPY.set(t, list(stopy), delka, r_)


def zare_ohne(t, kde, cil, e, barva="#FF9A45"):
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = kde, e * (1 + .10 * math.sin(t * 19) + .07 * math.sin(t * 31)), srgb(barva)[:3]
    SV_OHEN.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()


# ============================================================================ předsíň: blonďák nesmí vejít první
T_SM = slovo(2, 4)
G_SK, KOC_SK = V((XP + 1.12, 1.24, KOMODA)), V((XP + .80, 1.28, KOMODA))      # sněžítko a Arny na botníku
venku = lambda t: PRACH.padani(t, (XP, 3.5, 1.5), (3., 3., 3.2), .6, -.2)


def a1(t):
    """Stůj! Kuba v běhu vrazí obličejem do Marmodliny dlaně."""
    doma(t), venku(t)
    X, Y, YW = XP - .50, 1.22, 34
    n, bum = kk(t, (0, 0.), (T_STOP, 1.)), kk(t, (T_STOP - .02, 0.), (T_STOP + .07, 1.), (T_STOP + .42, 0.))
    raz = .055 * math.exp(-7 * max(0, t - T_STOP)) * (t > T_STOP)
    D_ = V((XP - .01, 1.605 - raz, 1.03))
    zv, mav = kk(t, (.02, 0.), (.24, 1., "o")), w(t, .62)

    def p(t):
        L = smer((.27, -.05, .80), tb(X, Y, YW)(*D_), zv)
        return {**stuj(MD, X, Y, YW, L=L, Ld=smer((0, 0, -1), (0, 0, 1), zv), Lp=sm_(YW, 0, 1, 0), Lpole=(.4, .8, -.5), R=smer((-.27, -.05, .80), (-.17 + .05 * sin(t, 13), -.30, 1.30), mav), Rd=smer((0, 0, -1), (0, -.2, 1), mav), Rp=(1, 0, 0),
                       pest=(0, 20 + 70 * mav), bend=4, hlava=(-26 + 4 * sin(t, 5.), -3 + 3 * sin(t, 7.)), tilt=-5), **tvar(t, "M", .15, OboNahoru=-.35 + .5 * usta(t, "M"))}
    zahraj(MD, p, t, ukaz="R" if mav > .3 else "")
    y = 3.95 - 2.16 * n
    if t < T_STOP:
        d = beh(KD, XP + .02, y, 0, t, tempo=17., hlava=(0, -6))
        o = tvar(t, None, 1., Udiv=.9, OboNahoru=.8)
    else:
        d = stuj(KD, XP + .02, y - .02 + .4 * raz, 0, boky=(0, -.10 * bum, -.05 * bum), pitch=-22 * bum, bend=-6 * bum, hlava=(0, 10 * bum + 3 * sin(t, 9)), L=(.30, -.10 - .26 * bum, .70 + .22 * bum), R=(-.30, -.10 - .26 * bum, .72 + .20 * bum),
                 Ld=(.3, -.5, -.3 + bum), Rd=(-.3, -.5, -.3 + bum), pest=(5, 5), fL=(.07, -.36 * bum, .045 + .22 * bum, 8, -26 * bum), fR=(-.07, -.22 * bum, .045 + .08 * bum, -8, -14 * bum))
        na = 1 - w(t, T_STOP + .75, 99, .15)                    # nohy ještě chvíli běží na místě
        for s, f in (("L", 0.), ("R", math.pi)):
            a = t * 24 + f
            d["f" + s] = (*prostor(XP + .02, y, 0)[0](.075 if s == "L" else -.075, -.20 * math.cos(a) * na - .10 * bum, .045 + .13 * max(0, math.sin(a)) * na), 0, 30 * max(0, math.sin(a)) * na)
        o = tvar(t, None, -.5, 1.0, OboNahoru=1.5, Udiv=.30 * w(t, T_STOP, T_STOP + .5))
    hraj(KD, {**d, **o})
    if t > T_STOP:
        PRACH.vybuch(t, T_STOP, (XP + .02, y - .1, .10), (0, -.7, .35), 1.5, .8, .02, 2.8)
    q = kk(t, (.36, 0.), (.66, 1., "o"))
    P = kam_(((XP + .05, -1.75, 1.10), (XP, 1.7, 1.10), 60), ((XP - .14, -.42 + .10 * (t - .6), 1.24), (XP - .20, 1.6, 1.21), 56), q)
    arny(t, KOC_SK, -14), polozit("sk", T(*G_SK) @ R4(-8))
    kamera(V(P[0]) + V((otr(t, T_STOP, .022), 0, otr(t, T_STOP + .02, .016))), *P[1:]), svetla(1.8, 1.4)


def stinidlo(t, bum, kde):
    """Lampa visí, utrhne se a tátovi sedne na hlavu."""
    if t < bum:
        z = 2.04 - (2.04 - 1.655) * kk(t, (bum - .15, 0.), (bum, 1., "i"))
        dej("stinitko", T(*kde, z) @ R4(0, 0, 3 * sin(t, 2.6)))
        dej("snura", T(*kde, 2.04) @ R4(0, 0, 3 * sin(t, 2.6)), t < bum - .15)
    else:
        dej("stinitko", na_kost(JD, "head", (0, -.030, 1.610 + .030 * abs(otr(t, bum, 1.)))) @ R4(0, 5 + 9 * otr(t, bum, 1.), 4 + 7 * otr(t, bum, 1.)) @ Z4(1.22))



def a2(t):
    """Proč? Špička nohy přes práh a lampa spadne tátovi na hlavu."""
    bl = (.35 if t > T_BUM and math.sin(t * 47) > -.2 and t < T_BUM + .5 else 1.) * (1 - .22 * w(t, T_BUM))
    doma(t, bl), venku(t)
    DX, DY = XP - .84, .48
    spi = w(t, T_SM - .34, T_BUM + .12, .22, .12)
    lek = w(t, T_BUM)
    proc = w(t, S(1) - .05, E(1) + .35)
    kv = stuj(KD, XP + .10, 1.93 + .10 * w(t, T_BUM + .1), 0, L=smer((.20, -.10, .62), (.40, -.20, .82), max(proc, lek)), R=smer((-.20, -.10, .62), (-.40, -.20, .82), max(proc, lek)), Ld=smer((0, 0, -1), (.7, -.3, .4), max(proc, lek)), Rd=smer((0, 0, -1), (-.7, -.3, .4), max(proc, lek)),
              Lp=(0, -.3, 1), Rp=(0, -.3, 1), pest=(10, 10), bend=4 + 10 * spi, hlava=(-22 * w(t, S(2), T_SM - .3) - 34 * lek, 18 * spi - 4))
    if spi > .01:
        kv["fR"] = (*smer(kv["fR"][:3], (XP + .06, 1.40, .10 + .04 * sin(t, 20)), spi), 0, -14 * spi)
    hraj(KD, {**kv, **tvar(t, "K", .5 - .9 * lek, OboNahoru=.9 + .6 * lek, Udiv=max(1.6 * usta(t, "K"), .45 * w(t, T_BUM, T_BUM + .8)))})
    X, Y = XP - .36, 1.16
    ro = w(t, S(2) + 1.25)

    def p(t):
        return {**stuj(MD, X, Y, 16 - 34 * w(t, T_BUM + .05), L=(.40, -.20, .80 + .02 * sin(t, 8) * w(t, S(2))), Ld=(.6, -.6, .1), Lp=(0, 0, 1), R=smer((-.26, -.06, .82), (-.20, -.32, 1.40), ro), Rd=smer((0, 0, -1), (0, -.15, 1), ro), Rp=(1, 0, 0), pest=(12, 20 + 70 * ro), bend=5,
                       hlava=(26 * w(t, S(1), S(2) + .3) - 12 * w(t, T_BUM + .05), -4)), **tvar(t, "M", .55, OboNahoru=.4 + .5 * w(t, T_BUM, T_BUM + .5))}
    zahraj(MD, p, t, ukaz="R" if ro > .4 else "")
    hraj(JD, {**stuj(JD, DX, DY, 12, L=smer((.30, -.12, .92), (.27 + .05 * sin(t, 9), -.56, 1.20 + .05 * sin(t, 16)), lek), R=smer((-.34, -.24, 1.26 + .05 * sin(t, 7)), (-.27 + .05 * sin(t, 9), -.56, 1.16 - .05 * sin(t, 16)), lek), Ld=smer((0, -.3, -1), (.1, -1, .3), lek), Rd=smer((-.2, -.3, 1), (-.1, -1, .3), lek), pest=(8, 8),
                     boky=(.04 * sin(t, 9) * lek, 0, -.05 * otr(t, T_BUM, 1.)), bend=3, tilt=5 * sin(t, 6) * lek, hlava=(8, 0)), **tvar(t, None, .8 - 1.3 * lek, Udiv=.55 * lek, OboNahoru=.6)})
    stinidlo(t, T_BUM, (DX, DY + .0))
    if t > T_BUM:
        JISK.vybuch(t, T_BUM, (DX, DY - .1, 1.95), (0, -.3, 1), 1.8, 1., 0, 2.6)
    arny(t, KOC_SK, -12 - 14 * w(t, T_BUM + .15), hl=(-34 * w(t, T_BUM + .12), 0, 0), Privrene=.35), polozit("sk", T(*G_SK) @ R4(-8))
    P = kam_(((XP - .10, -2.70, 1.26), (XP - .10, 1.2, 1.12), 63), ((XP - .44, -1.72, 1.40), (XP - .44, 1.2, 1.38), 63), kk(t, (S(2) - .1, 0.), (T_BUM, 1.)))
    kamera((P[0][0] + otr(t, T_BUM, .02), P[0][1], P[0][2] + otr(t, T_BUM, .025)), *P[1:]), svetla(1.6, 1.3)


def a3(t):
    """Jen na rok? Kuba se ptá, kdo nosí štěstí, a Marmodl zatřepe Skotskem."""
    doma(t, .8), venku(t)
    z1, z2 = kk(t, (E(3) + .02, 0.), (E(3) + .20, 1., "o")), kk(t, (S(5) - .22, 0.), (S(5) + .12, 1., "o"))
    X, Y, YW = kk(t, (S(5) - .50, XP - .95), (S(5) - .04, XP - .42, "o")), 1.02, 6
    tr = w(t, S(5) + .16, 9., .08)
    c = V(smer((.36, .10, .84), (.33, -.30, 1.10), kk(t, (S(5) - .42, 0.), (S(5) - .04, 1., "o")))) + V((.020 * sin(t, 41), 0, .015 * sin(t, 33))) * tr

    def p(t):
        return {**stuj(MD, X, Y, YW, L=tuple(c + V((.115, .030, .005))), R=tuple(c + V((-.115, .030, .005))), Ld=(-.25, -.80, .45), Rd=(.25, -.80, .45), Lp=(-1, 0, .1), Rp=(1, 0, .1), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(26, 26), twist=14, bend=8, hlava=(16, 10)), **tvar(t, "M", 1.05, OboNahoru=.7, Mrk=puls(t, S(5) + .30, .05, .05, .06))}
    zahraj(MD, p, t)
    c_ = (ruka(MD, "L") + ruka(MD, "R")) / 2
    Q = T(c_.x, c_.y - .015, c_.z - .032) @ R4(YW, 4 * tr * sin(t, 37), 13 * tr * sin(t, 41, 1))
    polozit("sk", Q if t > E(3) + .1 else T(*G_SK) @ R4(-8))
    G = Q @ V((0, 0, Z_STRED))
    zatres(t, S(5) + .16, G)
    nad = w(t, S(4) - .1)
    hraj(KD, {**stuj(KD, XP + .31, 1.80, -8, bend=10 + 12 * nad, hlava=(-6 + 6 * sin(t, 2.), -14 * nad), L=(.13, -.24, .70), R=(-.13, -.24, .70), Ld=(-.5, -.5, .5), Rd=(.5, -.5, .5), pest=(30, 30), tilt=5 * sin(t, 3.)), **tvar(t, "K", .6, OboNahoru=1.1)})
    hraj(JD, {**stuj(JD, XP - .98, .40, 20), **tvar(t, None, -.3)}), stinidlo(t, T_BUM, (0, 0))
    arny(t, KOC_SK, -20, hl=(kk(t, (S(3) - .2, -26.), (S(3) + .12, 4.)), 0, 3 * sin(t, 1.5)), Privrene=.62, Zornice=.45)
    P = kam_(((XP + .46, .06, .99), (XP + .83, 1.28, .905), 40), ((XP + .20, .24, 1.10), (XP + .29, 1.80, 1.05), 42), z1)
    P = kam_(P, ((XP - .15, -.55, 1.20), (XP - .14, .9, 1.16), 50), z2)
    zar = w(t, S(5) + .3)
    zare_ohne(0, Q @ V((-.03, -.02, .16)), (X, Y, 1.6), 3.4 * zar, "#FFB08A")
    kamera(*P), svetla(1.7, 1.3)


def a4(t):
    """Sněžítko na botníku je vcucne jednoho po druhém a lampa mu zůstane na hlavě."""
    u, t0 = od("a4", t), Z["a4"][0]
    doma(t, .75)
    C = G_SK + V((0, 0, .150))
    TS = (t0 + .52, t0 + .76, t0 + .98)
    for q, v, z, o, f in ((JD, .06, TS[0], (.095, -.165, .41), 0.), (MD, .16, TS[1], (-.135, -.205, .44), 2.), (KD, .28, TS[2], (-.025, -.295, .37), 4.)):
        slurp(q, t, t0 + v, z, tuple(G_SK + V(o)), C, .40, f)
    tah, dov = kk(t, (t0 + 1.04, 0.), (t0 + 1.14, .25, "o"), (t0 + 1.28, .34)), kk(t, (t0 + 1.28, 0.), (t0 + 1.46, 1., "i"))
    ot = kk(t, (t0 + .96, 0.), (t0 + 1.08, 1.))
    kde = KOC_SK.lerp(G_SK + V((-.10, 0, 0)), tah).lerp(C, dov)
    if dov < 1:
        arny(t, kde, 8 - 88 * ot, scale=max(.02, 1 - .97 * dov), hl=(kk(t, (t0 + .3, -4.), (t0 + .5, 34.), (t0 + .96, 34.), (t0 + 1.08, 74.)), -4 * ot, 0), Privrene=.45 - .30 * ot, Zornice=.5 + .5 * ot, tlapky={"P.L": (.040, -.19 - .02 * tah, .0, 0), "P.R": (-.040, -.21 - .02 * tah, .0, 0)} if ot > .2 else None)
    KD_ = (*TS, t0 + 1.10)
    sil = sum(math.exp(-5 * (t - z - .34)) for z in KD_ if t > z + .34)
    ro = 1.2 * sin(t, 60) * (1 - w(t, t0 + 1.5)) + 7 * sum(math.exp(-7 * (t - z - .34)) * math.sin(38 * (t - z - .34)) for z in KD_ if t > z + .34)
    M_ = T(*G_SK) @ R4(6, 0, ro) @ T(0, 0, .012 * min(1, sil) * abs(math.sin(t * 30)))
    polozit("sk", M_), zatres(t, t0 - .2, G_SK + V((0, 0, Z_STRED)))
    JISK.vir(t, C, .22, .46, 1.9, 1 - w(t, t0 + 1.40))
    h = kk(t, (T_KLOB - .16, 1.), (T_KLOB, 0., "i"))
    dej("stinitko", M_ @ T(0, 0, .150 + .50 * h) @ R4(40 * h, 9 + 60 * h, 0) @ Z4(.50), t > T_KLOB - .16)
    if t > T_KLOB:
        PRACH.vybuch(t, T_KLOB, C + V((0, 0, .05)), (0, -.3, .8), .5, .8, KOMODA, .8)
    zare_ohne(0, C + V((-.05, -.28, .28)), G_SK + V((-.2, 0, .2)), 3. + 2. * min(1, sil), "#FFB08A")
    k0 = G_SK + V((-.150, -1.06, .34))
    kamera((k0.x + otr(t, T_KLOB, .006), k0.y + .10 * w(t, T_KLOB - .1), k0.z), (k0.x + .03 + .10 * w(t, t0 + 1.30, 99, .3), G_SK.y, KOMODA + .235), 50 - 5 * dol(t, *Z["a4"])), svetla(1.6, 1.4)


# ============================================================================ ulička: kilt, vítr a dva dny volna
RJ = (.05, -3.30)                                              # kde stojí táta
okoli = lambda t, poza=0, hop=0., oh=0.: divaci(t, CHODNIK, RJ, poza, oh, hop)


def b1(t):
    """Dopad na dlažbu mezi Skoty: kdo mi vzal kalhoty?"""
    u, t0 = od("b1", t), Z["b1"][0]
    naj, dl = kk(t, (S(6) - .24, 0.), (S(6) + .26, 1., "o")), T_PAD - Z["b1"][0]
    P = kam_(((0, -8.7, 1.9), (0, 1.0, 3.3), 64), ((.16, -5.55, 1.02), (.05, -3.3, 1.03), 50), naj)
    skot(t, (), P[0], lide=okoli(t, lambda i: 3 if i % 3 == 0 else 0, w(t, T_PAD, S(6))))
    kou, ven_ = w(t, T_PAD + .22), w(t, S(6) + .55)
    hraj(J, {**dopad_(J, *RJ, 0, t, t0, dl, drep=.14, L=smer((.30, -.06, .84), (.33, -.20, .84), kou), R=smer((-.30, -.06, .84), (-.33, -.20, .84), kou), Ld=(.1, -.5, -.8), Rd=(-.1, -.5, -.8), pest=(40, 40), hlava=(4 * sin(t, 8.) * (1 - ven_), 34 * kou * (1 - ven_) - 4 * ven_)),
             **tvar(t, "J", -.2, OboNahoru=1.3, Udiv=max(1.8 * usta(t, "J"), .35 * kou))})
    zahraj(M, lambda t: {**dopad_(M, -1.12, -3.10, 16, t, t0, dl + .08, drep=.07, R=(-.20, -.30, 1.10), L=(.16, -.32, 1.38), Ld=(-.4, -.4, .8), Rd=(.3, -.7, .3), hlava=(20 * kou, 4)), **tvar(t, None, 1., OboNahoru=.8)}, t)
    hraj(K, {**dopad_(K, 1.04, -3.42, -14, t, t0, dl - .05, L=(.13, -.24, .74), R=(-.22, -.30, .90 + .02 * sin(t, 11)), Rd=(-.5, -.8, .2), hlava=(-22 * kou, -8)), **tvar(t, None, 1.1, Udiv=.7 * kou, OboNahoru=.9)}, ukaz="R")
    if u > dl:
        PRACH.vybuch(t, t0 + dl, (.0, -3.4, .05), (0, 0, .5), 2.4, 1.3, .02, 2.4)
    arny(t, (-.49, -3.02, max(0, dl + .12 - u) * 7), 10, ("Idle", 20) if u < dl + .3 else ("Sed", 60), hl=(30 * kou, -8 * kou, 0), Privrene=.3), kroj_a()
    kamera(V(P[0]) + V((0, 0, otr(u, dl, .05))), *P[1:]), svetla(1.9, 1.5)


def b2(t):
    """To je kilt! Poryv větru ukáže kachničkové kraťasy."""
    g = w(t, T_VITR, T_VITR + .95, .12, .30)
    P = ((.06 - .10 * dol(t, *Z["b2"]), -5.95, .66), (-.27, -3.3, 1.04), 55)
    skot(t, (), P[0], lide=okoli(t, lambda i: 3 if g > .3 and i % 2 == 0 else 0, g), vir=.8 * g)
    kilt(.62 * g * (1 + .09 * sin(t, 31)), .55 * g * (1 + .12 * sin(t, 23)))
    hraj(J, {**stuj(J, *RJ, -6 * g, L=smer((.30, -.10, .88), (.10, -.27, .84 + .04 * sin(t, 25)), g), R=smer((-.33, -.18, .96), (-.12, -.27, .82 - .04 * sin(t, 25)), g), Ld=smer((0, -.3, -1), (-.3, -.5, -.8), g), Rd=smer((0, -.3, -1), (.3, -.5, -.8), g), pest=(10, 10), boky=(0, .05 * g, -.06 * g), bend=3 + 16 * g, hlava=(6 * sin(t, 9.) * g, 4 + 8 * g)),
             **tvar(t, None, .2 - .7 * g, .5 * g, OboNahoru=.6 + .9 * g, Udiv=.75 * g)})
    zahraj(M, lambda t: {**stuj(M, -.80, -3.10, 20, L=smer((.36, -.30, 1.16), (.30, -.30, 1.30), g), Ld=(.7, -.5, .1), Lp=(0, .2, 1), R=(-.20, -.26, 1.02), Rd=(.2, -.8, .1), pest=(8, 20), hlava=(24 * (1 - .8 * w(t, slovo(7, 3))), -3), bend=3), **tvar(t, "M", 1., OboNahoru=.7)}, t)
    hraj(K, {**stuj(K, 1.10, -3.40, -16, L=smer((.14, -.24, .76), (.05, -.235, 1.06), g), R=smer((-.14, -.24, .76), (-.09, -.235, 1.05), g), Ld=(-.5, -.3, .8), Rd=(.5, -.3, .8), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(6, 6), hlava=(-14, -2), boky=(0, 0, .02 * abs(sin(t, 13)) * g)), **tvar(t, None, 1.2, Udiv=.7 * g, OboNahoru=1.)})
    arny(t, (-.60, -4.12, 0), 16, hl=(28 * (1 - g), -14, 0), Privrene=.25 + .5 * g), kroj_a()
    if g > .02:
        PRACH.vybuch(t, T_VITR - .05, (.05, -3.1, .10), (.1, .2, 1), 3.4, .7, 0, 1.2)
    kamera(*P), svetla(1.9, 1.5)


KAL = V((.24, -4.02, .985))


def b3(t):
    """Kalendář: první i druhý leden volno. Táta se rovnou stěhuje."""
    u, t0 = od("b3", t), Z["b3"][0]
    ujel, pri = t > S(9) - .75, kk(t, (S(9) - .40, 0.), (S(9) + .06, 1., "o"))
    P = kam_(((-.06, -6.08, 1.10), (-.09, -3.8, 1.03), 57.5), ((-.20, -6.55, 1.14), (-.20, -4.2, 1.10), 56), pri)
    skot(t, (), P[0], lide=okoli(t, lambda i: 3 if t > T_L1 and i % 2 else 0, w(t, T_L31)))
    M_ = T(*KAL) @ R4(-3 + 2 * sin(t, 2.), 0, 2 * sin(t, 3.))
    dej("kal_zada", M_), dej("kal2", M_)
    for jm, z, y in (("kal1", T_L1, -.007), ("kal31", T_L31, -.014)):
        v = t - z
        if v < .7:
            o = max(0, v)
            dej(jm, M_ @ T(0, y, 0) @ T(-1.9 * o - .8 * o * o, -1.2 * o, .15 * o - .7 * o * o) @ R4(-60 * o, -150 * o * (1 + o), -90 * o))
    po = lambda s: tb(.24, -3.76, 0)(*(M_ @ V((s * .25, -.012, -.02))))
    hraj(K, {**stuj(K, .24, -3.76, 0, L=po(1), R=po(-1), Ld=(-.3, -.5, .7), Rd=(.3, -.5, .7), Lp=(-.6, .4, -.3), Rp=(.6, .4, -.3), pest=(55, 55), hlava=(-12 * w(t, S(8), S(9)), -4), boky=(0, 0, .03 * abs(sin(t, 11)) * w(t, T_L1))), **tvar(t, None, 1.1, Udiv=.6 * w(t, T_L1), OboNahoru=.9)})
    zahraj(M, lambda t: {**stuj(M, -.58, -3.55, 22, L=smer((.40, -.36, 1.02), (.42, -.40, .92), w(t, T_L1)), Ld=(.8, -.5, -.1), Lp=(0, 0, 1), R=(-.24, -.24, .98), Rd=(0, -.8, .2), pest=(60 * .4, 20), hlava=(-14, -2), bend=4), **tvar(t, "M", .95, OboNahoru=.6)}, t, ukaz="L")
    if not ujel:                                               # vzadu počítá, že má volno
        rad_ = w(t, T_L31 + .2)
        hraj(J, {**stuj(J, .50, -2.72, -4, z=.10 * abs(sin(t, 11)) * w(t, T_L1), L=smer((.2, -.2, 1.0), (.36, -.16, 1.75), w(t, T_L1)), R=smer((-.2, -.2, 1.0), (-.36, -.16, 1.75), w(t, T_L1)), Ld=(0, -.2, 1), Rd=(0, -.2, 1), pest=(70, 70), hlava=(-8, 16 - 16 * w(t, T_L1))), **tvar(t, None, .4 + .7 * rad_, Udiv=.9 * w(t, T_L1), OboNahoru=1.1)})
    else:
        x, y, st = 1.75 - 1.97 * pri, -4.42, 1 - pri
        d = beh(J, x, y, -18 * pri - 60 * st, t, tempo=15., krok=max(.0, st) ** .5) if st > .03 else stuj(J, x, y, -14, boky=(0, 0, .02 * abs(sin(t, 14))))
        b, n = prostor(x, y, -14 * pri - 60 * st)
        d["L"], d["R"], d["pest"], d["Ld"], d["Rd"], d["hlava"], d["bend"] = b(.40, -.04, .80 + .02 * sin(t, 15)), b(-.40, -.04, .80 - .02 * sin(t, 15)), (90, 90), n(0, 0, -1), n(0, 0, -1), (10, -5), -4
        hraj(J, {**d, **tvar(t, "J", 1.1, OboNahoru=1.)})
        yw = -14 * pri - 60 * st
        dej("kufr0", T(*(prsty(J, "L", .02))) @ R4(yw + 70, 5 * sin(t, 15))), dej("kufr1", T(*(prsty(J, "R", .02))) @ R4(yw + 80, -5 * sin(t, 15)))
        dej("stinitko", na_kost(J, "head", (0, .0, 1.745)) @ R4(0, 7, 5 * sin(t, 15)) @ Z4(1.30)), dej("koberec_r", T(*b(0, .24, 1.42)) @ R4(yw, 0, 24))
    arny(t, (-.98, -4.35, 0), 24, hl=(-20, -10, 0), Privrene=.35), kroj_a()
    kamera(*P), svetla(1.9, 1.5)


# ============================================================================ pochodně: tma, vlna ohně a Arnyho večeře
def c1(t):
    """Dlouhá a tmavá zima: zhasne celé město a rozsvítí ho průvod s pochodněmi."""
    tma, h = kk(t, (T_TMA - .02, 0.), (T_TMA + .12, 1.)), kk(t, (T_OHEN, 0.), (T_OHEN + .95, 1.))
    z = kk(t, (T_OHEN + .05, 0.), (Z["c1"][1], 1.))
    P = kam_(((-.04, -8.45, 1.25), (-.02, -3.2, 1.45), 56), ((0, -9.2, 4.3), (0, 2.4, 2.75), 60), z ** .8)
    zap = lambda x, y: kk(t, (T_OHEN + .62 * (Y_BR - y) / 12, 0.), (T_OHEN + .62 * (Y_BR - y) / 12 + .10, 1.7), (T_OHEN + .62 * (Y_BR - y) / 12 + .32, 1.05))
    skot(t, (), P[0], noc=1 - tma * (1 - .24 * h), lide=pochod(t, 45, oh=zap), ohen=1.25 * h, reka=int(16 * kk(t, (T_OHEN + .05, 0.), (T_OHEN + 1.1, 1.))))
    PL_ = []
    for i, (q, x, y, f) in enumerate(((M, -.74, -5.0, 0.), (J, .10, -5.15, 2.), (K, .82, -5.0, 1.))):
        v = RODINA[q.druh][0] / .942
        p = lambda t, q=q, x=x, y=y, f=f, v=v: {**beh(q, x, y, 0, t, tempo=8.4, krok=.42, f=f, L=(.27 * v, -.27 * v, 1.12 * v), Ld=(0, -.6, .7), Lp=(-1, 0, 0), pest=(88, 30), hlava=(5 * sin(t, 2., f), -6)),
                                              **tvar(t, "M" if q is M else None, .9 * (1 - .9 * tma * (1 - h)), OboNahoru=.4 + .8 * tma * (1 - h), Udiv=max(1.7 * usta(t, "M") if q is M else 0, .5 * tma * (1 - h) if q is not M else 0))}
        zahraj(q, p, t)
        PL_.append(pochodne(i, q, "L", 0, .80 + .2 * v, 0, zap(x, y)))
    PLAM.set(t, [*LIDI.ohne, *PL_, *BRANA_OHNE])
    arny(t, (.46, -5.65, 0), 0, ("Walk", t * 30 % 40), Zornice=.5 + .5 * tma), kroj_a()
    sc.view_settings.exposure = -1.9 * tma * (1 - kk(t, (T_OHEN, 0.), (T_OHEN + .30, 1.)))
    zare_ohne(t, (0, -6.4, 2.6), (0, -5, 1.1), 210 * h)
    sv = 1 - .96 * tma * (1 - h)
    kamera(*P), svetla(1.7 * sv, 1.3 * sv)


def c2(t):
    """Arny si nad Kubovou pochodní opéká párek."""
    P = ((.10 - .05 * dol(t, *Z["c2"]), -6.05 + .16 * dol(t, *Z["c2"]), 1.10), (.06, -3.7, 1.02), 47)
    skot(t, (), P[0], noc=.30, lide=pochod(t, 40, y0=8.7, y1=-1.3), ohen=1., reka=99)
    kou = w(t, S(11) - .12)
    pk = lambda t: {**stuj(K, -.30, -3.72, 8, L=(.21, -.25, .70), Ld=(0, -.5, .8), Lp=(-1, 0, 0), R=smer((-.20, -.10, .60), (-.27, -.28, .84), kou), Rd=(-.6, -.5, .5), Rp=(0, 0, 1), pest=(88, 12), hlava=(22 * kou, -12 * kou), bend=3), **tvar(t, "K", .6, OboNahoru=1.1)}
    hraj(K, pk(t))
    pl = pochodne(0, K, "L", 2, .86)
    dej("sud", T(.46, -3.62, 0))
    ot = w(t, S(12) - .16)
    arny(t, (.46, -3.66, .655), -30 + 22 * ot, hl=(-26 + 44 * ot, -4, 0), tlapky={"P.R": (-.075, -.185, .20 + .008 * sin(t, 5), 0)}, Privrene=.42, Zornice=.5), kroj_a()
    A_, B_ = V((.335, -3.90, .915)), V((pl[0] + .015, pl[1] - .02, pl[2] + .24))
    d = B_ - A_
    dej("parek", T(*A_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ R4(40 * t) @ Matrix.Diagonal((1, 1, d.length / .545, 1)))
    PLAM.set(t, [*LIDI.ohne, pl, *BRANA_OHNE])
    JISK.padani(t, B_ + V((0, 0, .12)), (.18, .14, .34), -.45, 0)
    zare_ohne(t, (.14, -4.45, 1.62), (.26, -3.7, .92), 34)
    kamera(*P), svetla(1.5, 1.3)


# ============================================================================ Stonehaven: ohnivé koule a táta vrtulník
VRHACI = [(1.35, -8.45, 12), (3.35, -6.55, -6), (4.45, -9.35, -24), (.05, -6.35, 14)]      # kdo točí na nábřeží
NABREZI = [(-1.0, -8.6), (5.05, -12.7), (2.5, -4.9), (4.95, -5.6), (-1.5, -7.2), (1.0, -4.8), (-.4, -4.9)]
CIL = [V((8.2, -8.8, Z_MORE)), V((9.4, -6.9, Z_MORE)), V((10.2, -9.8, Z_MORE)), V((8.8, -5.6, Z_MORE))]


def draha(H, f, om=1.25, R=.86, skl=.30):
    """Koule krouží nad hlavou kolem ruky H."""
    a = lambda t: 2 * math.pi * om * t + f
    return lambda t: V(H) + V((R * math.cos(a(t)), R * math.sin(a(t)), .10 + skl * math.sin(a(t) + 1.1)))


VRHACI_1 = [(2.30, -8.70, 30), (4.90, -7.40, 14), (3.00, -5.70, 20), (1.10, -6.90, 24)]      # záběr d1


def nabrezi(t, kde, noc=.55, hod_=False, kdo=VRHACI, **q):
    """Přístav s vrhači; vrátí plameny a dráhy koulí."""
    vrh = [((6, 4, 5, 9)[i], x, y, yw, 4, 0, 0) for i, (x, y, yw) in enumerate(kdo)]      # koulemi točí jen dospělí
    skot(t, (), kde, noc=noc, lide=[*vrh, *divaci(t, NABREZI, (2.5, -8.5), lambda i: 3 if i % 2 else 0, 1., .5)], **q)
    PL_, ST_ = list(LIDI.ohne), []
    for i in range(4):
        H = LIDI.M[i] @ V(LIDI.L[i].data["plamen"])
        dr = draha(H, 1.7 * i, 1.15 + .12 * (i % 2))
        if hod_ and t > T_HOD[i]:
            z = T_HOD[i]
            A_, dl = dr(z), .72
            let_ = lambda t, A_=A_, z=z, i=i, dr=dr, dl=dl: hod(A_, CIL[i], 2.2, min(1, (t - z) / dl)) if t > z else dr(t)
            if t < z + dl:
                dej(f"koule{i}", T(*let_(t)) @ R4(300 * t, 200 * t))
                PL_.append((*(let_(t) - V((0, 0, .08))), 2.0, 0, 0)), ST_.append(let_)
        else:
            c = dr(t)
            v = (c - dr(t - .02)) / .02
            koule(i, H, c)
            PL_.append((*(c - V((0, 0, .08))), 1.9, -.09 * v.x, -.09 * v.y)), ST_.append(dr)
    return PL_, ST_


def d1(t):
    """Ve Stonehavenu točí ohnivé koule nad hlavou."""
    n = dol(t, *Z["d1"])
    P = kam_(((-1.9, -13.4, 2.7), (3.6, -7.2, 2.0), 62), ((-1.52, -12.85, 1.75), (2.95, -7.9, 1.80), 61), n ** .7)
    PL_, ST_ = nabrezi(t, P[0], reka=0, kdo=VRHACI_1)
    uk = w(t, S(13) + .1)
    zahraj(M, lambda t: {**stuj(M, -.42, -10.75, -22, L=smer((.26, -.1, .9), (.52, .06, 1.40), uk), Ld=smer((0, 0, -1), (.8, .3, .4), uk), Lp=(0, -.6, .3), R=(-.2, -.26, 1.0), Rd=(.2, -.7, .2), pest=(10, 20), hlava=(8 * sin(t, 2.), -5)), **tvar(t, "M", .95, OboNahoru=.7)}, t)
    hraj(K, {**stuj(K, .62, -11.45, 150, L=(.12, -.24, .80), R=(-.12, -.24, .80), Ld=(-.5, -.3, .7), Rd=(.5, -.3, .7), pest=(20, 20), hlava=(-46, -14), boky=(0, 0, .03 * abs(sin(t, 9)))), **tvar(t, None, 1., Udiv=.8, OboNahoru=1.2)})
    hraj(J, {**stuj(J, 1.75, -10.3, 100 - 60 * w(t, E(13) - .3), hlava=(-30, -10), L=(.2, -.3, 1.05), R=(-.2, -.3, 1.05), Ld=(-.5, -.6, .4), Rd=(.5, -.6, .4), pest=(30, 30)), **tvar(t, None, .9, Udiv=.7, OboNahoru=1.2)})
    dej("nessie", T(9.4, -10.6, Z_MORE + .05 + .05 * sin(t, 2.)) @ R4(-52 + 8 * sin(t, 1.2)) @ Z4(.92))
    ohne(t, PL_, ST_, .42, .16)
    zare_ohne(t, (1.9, -9.9, 3.4), (2.0, -9.0, .4), 330)
    kamera(*P), svetla(1.6, 1.4)


JV = (2.55, -9.35)                                             # odkud táta vzlétne
vyska_v = lambda t: 2.9 * kk(t, (T_VZLET, 0.), (Z["d3"][1] + .1, 1., "i"))


def vrtulnik(t, spin):
    """Táta s koulí nad hlavou; vrátí dráhu koule."""
    z, x, y = vyska_v(t), *JV
    X = T(x, y, z) @ R4(spin)
    v = min(1, z / .5)
    ze = stuj(J, 0, 0, 0, L=(.10, -.06, 2.04), Ld=(0, 0, 1), Lp=(-1, 0, 0), R=smer((-.36, -.20, 1.02), (-.46, -.10, 1.50), v), Rd=smer((-.75, -.35, .45), (-.7, 0, .6), v), Rp=(0, -1, .15), pest=(90, 10), hlava=(0, -10), bend=-3)
    if v > .02:
        for s, sg in (("L", 1), ("R", -1)):
            ze["f" + s] = (sg * .16 + .05 * sin(t, 9, sg), .10 * sin(t, 13, sg), .10 + .10 * v * abs(sin(t, 10, sg)), sg * 14, 34 * v)
    kilt(padak=.42 * v * (1 + .08 * sin(t, 23)))
    hraj(J, {**ze, **tvar(t, "J", 1. - 1.4 * v, OboNahoru=1.2 + .3 * v, Udiv=max(1.8 * usta(t, "J"), .6 * v))}, X)
    H = ruka(J, "L")
    return H, lambda s: V((*JV, H.z + vyska_v(s) - z)) + V((.92 * math.cos(uhel_v(s)), .92 * math.sin(uhel_v(s)), .12 + .16 * math.sin(uhel_v(s) + 1)))


def d2(t):
    """To dám taky!"""
    P = ((2.10, -12.55, 1.30), (2.55, -9.35, 1.66), 56)
    PL_, ST_ = nabrezi(t, P[0])
    H, dr = vrtulnik(t, -10)
    koule(4, H, dr(t)), PL_.append((*(dr(t) - V((0, 0, .08))), 1.9)), ST_.append(dr)
    hraj(K, {**stuj(K, 1.62, -9.0, 40, L=(.14, -.26, .84), R=(-.14, -.26, .84), Ld=(-.4, -.3, .8), Rd=(.4, -.3, .8), pest=(10, 10), hlava=(10, -16)), **tvar(t, None, .2, Udiv=.6, OboNahoru=1.4)})
    ohne(t, PL_, ST_), zare_ohne(t, (*JV, 3.1), (*JV, .6), 170)
    kamera(*P), svetla(1.6, 1.4)


def d3(t):
    """Koule se točí čím dál rychleji, až tátu zvedne jako vrtulník. Nedám!"""
    z = vyska_v(t)
    P = ((1.75, -12.3, .82), (2.55, -9.35, 1.50 + .86 * z), 58)
    PL_, ST_ = nabrezi(t, P[0])
    H, dr = vrtulnik(t, -10 + 300 * max(0, t - T_VZLET + .3) ** 1.5)
    koule(4, H, dr(t)), PL_.append((*(dr(t) - V((0, 0, .08))), 1.9)), ST_.append(dr)
    hraj(K, {**stuj(K, 1.62, -9.0, 60, L=(.22, -.18, 1.06), R=(-.14, -.26, .84), Ld=(0, -.2, 1), Rd=(.4, -.3, .8), pest=(10, 10), hlava=(-20, -26 - 10 * min(1, z))), **tvar(t, None, .2, Udiv=.9, OboNahoru=1.5)})
    zahraj(M, lambda t: {**stuj(M, 3.62, -9.05, -48, L=(.13, -.24, 1.52), R=(-.13, -.24, 1.52), Ld=(-.3, -.1, 1), Rd=(.3, -.1, 1), Lp=(-.8, .5, 0), Rp=(.8, .5, 0), pest=(4, 4), hlava=(16, -20 - 10 * min(1, z))), **tvar(t, None, -.2, Udiv=.8, OboNahoru=1.5)}, t)
    if z > 0:
        PRACH.vybuch(t, T_VZLET, (*JV, .06), (0, 0, .3), 3.2, 1.6, .02, 2.)
    ohne(t, PL_, ST_, .34, .12), zare_ohne(t, (*JV, 3.1 + z), (*JV, .6 + z * .5), 190)
    kamera(*P), svetla(1.6, 1.4)


VODA = V((8.05, -8.75, Z_MORE))                                # kam spadne táta


def d4(t):
    """Koule letí do moře a táta za nimi na kiltu jako na padáku."""
    t0 = Z["d4"][0]
    P = kam_(((2.65, -10.6, 1.62), (8.2, -8.4, 1.75), 60), ((3.15, -10.35, 1.50), (8.1, -8.6, 1.20), 56), kk(t, (t0, 0.), (T_ZBLUNK - .2, 1.)))
    PL_, ST_ = nabrezi(t, P[0], hod_=True, kdo=[*VRHACI[:2], (3.7, -6.9, -24), VRHACI[3]], zbl=(VODA.x, VODA.y, T_ZBLUNK) if t > T_ZBLUNK else None)
    for i in range(4):                                         # koule zasyčí
        z = T_HOD[i] + .72
        if 0 < t - z < .6 and i == int(max(0, min(3, (t - T_HOD[0] - .72) / .12))):
            KAPKY.vybuch(t, z, CIL[i], (0, 0, 1), 3.2, .5, Z_MORE, 5.)
    z0, zlom = T_KOULE - .55, T_ZBLUNK - .34
    if t < T_ZBLUNK + .05:
        n = kk(t, (z0, 0.), (zlom, 1.))
        h = 4.7 - 2.6 * n if t < zlom else 2.1 - 2.1 * ((t - zlom) / .34) ** 2 - .6 * ((t - zlom) / .34)
        x = VODA.x - 1.0 * (1 - n) + .28 * sin(t, 4.4) * (1 - n)
        kl = 1 - w(t, zlom, 99, .10)
        d = stuj(J, 0, 0, 0, L=(.42 + .05 * sin(t, 14), -.05, 1.86), R=(-.42 - .05 * sin(t, 13), -.05, 1.86), Ld=(.3, 0, 1), Rd=(-.3, 0, 1), pest=(5, 5), hlava=(0, 10), bend=4)
        for s, sg in (("L", 1), ("R", -1)):
            d["f" + s] = (sg * .17, .14 * sin(t, 15, sg), .13, sg * 16, 26)
        kilt(padak=kl)
        if t > z0:
            hraj(J, {**d, **tvar(t, None, -.4 + .9 * kl, OboNahoru=1.4, Udiv=.55 + .5 * (1 - kl))}, T(x, VODA.y, h + Z_MORE) @ R4(-46 + 16 * sin(t, 3.), 7 * sin(t, 4.4, .8), 0))
    if t > T_ZBLUNK:
        KAPKY.vybuch(t, T_ZBLUNK, VODA + V((0, 0, .1)), (0, 0, 1), 7.5, .55, Z_MORE, 7.)
        o = t - T_ZBLUNK
        dej("cakanec", T(*VODA) @ Matrix.Diagonal((.7 + 1.5 * o, .7 + 1.5 * o, max(.02, math.sin(min(math.pi, 5.2 * o + .5))) * 1.7, 1)))
    kou = w(t, S(17) - .08)
    hraj(K, {**stuj(K, 5.10, -10.05, 104 + 150 * kou, L=smer((.13, -.24, .80), (.36, -.12, 1.04), kou), Ld=smer((-.4, -.4, .7), (.8, .4, .4), kou), R=(-.13, -.24, .80), Rd=(.4, -.4, .7), pest=(10, 15), hlava=(-10 * (1 - kou) + 20 * kou, -12 + 2 * kou)), **tvar(t, "K", .5, OboNahoru=1.2)})
    dej("nessie", T(11.6, -8.0, Z_MORE + .05 + .05 * sin(t, 2.)) @ R4(-70 + 40 * w(t, T_ZBLUNK - .1)) @ Z4(.92))
    ohne(t, PL_, ST_), zare_ohne(t, (5.4, -10.4, 3.2), (6.4, -8.8, .4), 260)
    kamera(*P), svetla(1.7, 1.4)


# ============================================================================ půlnoc u chaloupky
HOD = V((XD - 1.42, YD - .62, 1.86))                            # hodiny visí z okapu
FIRE = lambda t, od_, n=9, s=.42: [(od_ + s * i, (XD + (-1) ** i * (2.2 + .7 * (i % 3)), 6.5 - i % 3, 8.6 + 1.3 * (i % 4)), 2.6 + .5 * (i % 3), ("#FFC43B", "#FF5470", "#5CC8FF", "#8CF07A", "#C78BFF")[i % 5]) for i in range(n)]


def chalupa_(t, P, dv=0., uvnitr=False, noc=1., **q):
    skot(t, (), P[0], otevreno=dv, uvnitr=uvnitr, noc=noc, plameny=KRB_OHEN() if uvnitr or dv > .01 else (), **q)


def hodiny(t, pul=T_PULNOC):
    """Hodiny s ovcí: v půlnoc vyjede a zabečí."""
    M_ = T(*HOD) @ R4(0, 3 * sin(t, 2.2) + 5 * otr(t, pul, 1.))
    v = max(kk(t, (pul - .02, 0.), (pul + .10, 1.15, "o"), (pul + .18, 1.), (pul + .62, 1.), (pul + .76, .25)), 0)
    dej("hodiny", M_), dej("ovce", M_ @ T(0, .10 - .26 * v, .285) @ R4(0, 6 * sin(t, 34) * (v > .9)))



def e1(t):
    """Půlnoc! Kdo vejde první, určí celý rok. A svitek popíše ideálního hosta."""
    n, sv = kk(t, (S(18) + .50, 0.), (S(18) + 1.15, 1.)), kk(t, (S(19) - .30, 0.), (S(19) + .12, 1., "o"))
    P = kam_(((HOD.x + .02, HOD.y - 1.42, HOD.z + .03), (HOD.x, HOD.y, HOD.z + .02), 46), ((-10.16, -10.15, 1.36), (-10.20, -6.6, 1.36), 53), n)
    P = kam_(P, ((-9.64, -10.02, 1.33), (-9.60, -6.6, 1.31), 52), sv)
    chalupa_(t, P)
    hodiny(t)
    X, Y = -9.98, -7.35
    dv = w(t, slovo(18, 1), S(19) - .3)
    SV_ = V((-9.36, -7.62, 1.24))

    def p(t):
        L = smer(smer((.26, -.12, .96), (.40, .30, 1.20), dv), tb(X, Y, 6)(SV_.x - .06, SV_.y + .07, SV_.z + .50), sv)
        return {**stuj(M, X, Y, 6, L=L, Ld=smer((.5, .5, .4), (.3, -.5, .7), sv), Lp=smer((0, -.5, .5), (0, .8, 0), sv), R=smer((-.22, -.28, 1.12 + .03 * sin(t, 7)), (-.16, -.32, 1.20), sv), Rd=(.2, -.6, .6), Rp=(.5, 0, .7), pest=(14 + 60 * sv, 14), hlava=(16 * dv + 12 * sv, -3), bend=3), **tvar(t, "M", .9, OboNahoru=.6)}
    zahraj(M, p, t)
    if sv > .01:
        M_ = T(*SV_) @ R4(-4, 0, 2 * sin(t, 3.) * (1 - sv)) @ T(0, 0, .48 * (1 - sv)) @ Matrix.Diagonal((1, 1, max(.02, sv), 1))
        dej("svitek", M_)
        for i, z in enumerate((T_VYS, T_TMV, T_MUZ)):
            s = pop(t, z)
            if s > .01:
                dej(f"fajfka{i}", M_ @ T(.152, -.030, .122 - .165 * i) @ Z4(1.15 * s))
    sm = w(t, T_TMV)
    hraj(K, {**stuj(K, -10.62, -7.78, 14, R=smer((-.13, -.24, .74), (-.11, -.10, 1.19), sm), Rd=smer((.4, -.4, .7), (.5, .2, .8), sm), L=(.13, -.24, .72), Ld=(-.4, -.4, .7), pest=(20, 20), hlava=(26, -6 + 14 * sm)), **tvar(t, None, .8 - 1.3 * sm, OboNahoru=1.0)})
    arny(t, (-10.12, -8.10, .02), 16, hl=(18, -14, 0), Privrene=.35), kroj_a()
    palba(t, FIRE(t, T_PULNOC, 12), (XD - .3, -9.8, 4.6), 120, (XD, YD, 1.))
    kamera(V(P[0]) + V((0, 0, otr(t, T_PULNOC, .012))), *P[1:]), svetla(1.8, 1.4)


def mokry(t):
    """Co má táta na sobě z moře: chaluhy, krab, ryba a kapající voda."""
    dej("chaluha0", na_kost(J, "head", (.05, -.06, 1.965)) @ R4(24) @ Z4(1.05)), dej("chaluha1", na_kost(J, "head", (-.17, .02, 1.50)) @ R4(-60) @ Z4(.8))
    dej("krab", na_kost(J, "head", (.225, .0, 1.468)) @ R4(8, 6 * sin(t, 6.)) @ Z4(.95))
    dej("ryba", na_kost(J, "hips", (0, -.235, .93)) @ R4(0, 10 * sin(t, 17), -14))
    KAPKY2.padani(t, (J.M @ V(J.pos["hips"])) + V((0, -.05, .02)), (.55, .40, 1.5), 1.6, .03)


def e2(t):
    """Dobrý večer. Vysoký, tmavovlasý a promočený."""
    P = kam_(((-9.02, -9.75, 1.42), (-9.10, -7.3, 1.38), 50), ((-9.06, -9.25, 1.48), (-9.10, -7.3, 1.46), 46), dol(t, *Z["e2"]))
    chalupa_(t, P)
    x, y = -9.10, -7.55
    hraj(J, {**stuj(J, x, y, -10, L=(.34, -.02, 1.00), Ld=(-.8, .1, -.4), Lp=(-.5, 0, -.8), Lpole=(1, .3, .2), R=(-.13, -.12, 1.88), Rd=(.6, .1, .7), Rp=(.4, .8, 0), Rpole=(-1, 0, .3), pest=(30, 10), boky=(.05, 0, 0), tilt=-5, hlava=(10, -5), fR=(x - .14, y - .02, .10, -16, 0)), **tvar(t, "J", .75, OboNahoru=.55, Privrene=.0)})
    mokry(t)
    arny(t, (-9.62, -7.85, .02), 30, hl=(24, -26, 0), Privrene=.55), kroj_a()
    palba(t, FIRE(t, T_PULNOC, 14), (XD - .3, -9.8, 4.6), 90, (XD, YD, 1.))
    kamera(*P), svetla(1.9, 1.5)


def e3(t):
    """A proč ne já?"""
    P = ((-10.30, -9.12, 1.06), (-10.24, -7.4, 1.04), 44)
    chalupa_(t, P)
    hraj(K, {**stuj(K, -10.24, -7.62, 4, R=(-.16, -.26, .92 + .02 * sin(t, 15)), Rd=(.6, .3, .7), Rp=(0, 1, 0), L=(.32, -.22, .84), Ld=(.6, -.4, .4), Lp=(0, 0, 1), pest=(88 * .8, 10), hlava=(4 * sin(t, 6.), -6), tilt=5), **tvar(t, "K", .1, OboNahoru=1.35)}, ukaz="R")
    zahraj(M, lambda t: {**stuj(M, -9.20, -7.25, -20, hlava=(-22, 12), R=(-.18, -.26, 1.05), L=(.2, -.2, 1.0), Rd=(.3, -.7, .2)), **tvar(t, None, .5, OboNahoru=.9)}, t)
    palba(t, FIRE(t, T_PULNOC, 16), (XD - .3, -9.8, 4.6), 90, (XD, YD, 1.))
    kamera(*P), svetla(1.9, 1.5)



def e4(t):
    """Blonďák prý připomíná Vikingy. Kuba v lodi z kartonu nabízí bodlák."""
    n, da = kk(t, (S(23) - .25, 0.), (S(23) + .30, 1.)), w(t, S(23) - .10)
    P = kam_(((-9.62, -10.20, 1.10), (-9.74, -7.6, 1.12), 55), ((-9.90, -9.72, 1.04), (-9.98, -7.6, 1.00), 53), n)
    chalupa_(t, P)
    x, y, jede = -9.80, -7.72, w(t, T_VIK)
    ko, yv = .035 * sin(t, 7.) * jede, 10 - 64 * jede + 4 * sin(t, 3.5) * jede
    tk = tb(x, y, yv)
    hraj(K, {**stuj(K, x, y, yv, z=.0 + abs(ko), L=smer((.30, -.10, .88), tk(x + .13, y - .42, .92), da), Ld=smer((.7, -.2, .6), sm_(yv, -.2, -.6, .7), da), Lp=sm_(yv, -1, 0, 0), R=smer((-.30, -.10, .88), (-.26, -.12, .70), da), Rd=smer((-.7, -.2, .6), (0, -.4, -.6), da), pest=(80, 80 - 40 * da), hlava=(48 * jede + 4 * sin(t, 3.), -4 + 4 * da), tilt=3 * sin(t, 7.)),
             **tvar(t, "K", 1. if t > S(23) - .2 else .5, OboNahoru=(.2 if t < S(23) - .2 else 1.1), Udiv=max(1.7 * usta(t, "K"), .9 * w(t, T_VIK + .1, S(23) - .35)))})
    s = pop(t, T_VIK)
    if s > .02:
        dej("lod_k", T(x, y, .60 + abs(ko)) @ R4(yv, 4 * sin(t, 7.), 3 * sin(t, 5.)) @ Z4(.94 * s)), dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-8, "X") @ Z4(.90 * s))
        PRACH.vybuch(t, T_VIK, (x, y - .2, .6), (0, -.4, .6), 1.8, 1.2, .02, 2.)
    if da > .05:
        dej("bodlak", T(*prsty(K, "L", .02)) @ R4(0, 14, 10) @ Z4(1.1 * da))
    uh = w(t, T_VIK + .10, S(23) - .1)
    zahraj(M, lambda t: {**stuj(M, -9.16, -7.30, -24, L=smer((.2, -.2, 1.0), (.22, -.26, 1.46), uh), R=smer((-.40, -.36, .98), (-.22, -.26, 1.44), uh), Rd=smer((-.7, -.4, .1), (.2, -.1, 1), uh), Ld=smer((0, -.6, 0), (-.2, -.1, 1), uh), Rp=smer((0, 0, 1), (0, -1, 0), uh), Lp=(0, -1, 0), pest=(8, 10), hlava=(-24, 10 - 6 * uh), bend=3 - 8 * uh), **tvar(t, "M", .8 - .9 * uh, OboNahoru=.7 + .8 * uh)}, t)
    arny(t, (-9.50, -8.22, .02), -30, hl=(-24, -20, 0), Privrene=.25 + .3 * da), kroj_a()
    palba(t, FIRE(t, T_PULNOC, 24), (XD - .3, -9.8, 4.6), 90, (XD, YD, 1.))
    kamera(*P), svetla(1.9, 1.5)


# ============================================================================ dary, závod a kocour
KDO_D = (("uhli", .208), ("sul", .202), ("chleba", .130), ("bun", .140), ("whisky", .314))      # co a jak je to vysoké

def hromada(t, X):
    """Dary se vrší na tátových rukou podle slov; nahoře Arnyho konzerva."""
    z, ky = 0., 0.
    for i, ((jm, h), t_) in enumerate(zip((*KDO_D, ("konzerva", .08)), (*[q - .10 for q in DARY], T_KON))):
        u = t - t_
        if u < -.02:
            break
        pad = max(0, .16 - u) / .16
        st = 1 - .18 * otr(u, .16, 1.)
        ky += (.010 + .004 * i) * sin(t, 5.2, .5 * i)
        dej(jm, X @ T(ky, 0, z + 1.1 * pad ** 1.6) @ R4(14 * (-1) ** i, 3 * sin(t, 5.2, i), 0) @ Matrix.Diagonal((1.12, 1.12, 1.12 * st, 1)))
        z += h * 1.12
    return z


def f1(t):
    """Uhlí, sůl, chleba, black bun a whisky: táta zmizí za dary."""
    P = kam_(((-9.66, -10.55, 1.34), (-9.74, -7.6, 1.31), 54), ((-9.62, -10.80, 1.48), (-9.72, -7.6, 1.48), 57), dol(t, DARY[0], DARY[4]))
    chalupa_(t, P)
    x, y, W_ = -9.72, -7.75, V((-9.72, -8.12, 1.00))
    klesa = .02 * len([1 for q in DARY if t > q + .06])
    rz = sum(otr(t, q + .06, .035) for q in DARY)
    W_.z -= klesa * 1.2 + abs(rz)
    kou = w(t, DARY[4] + .20)                                  # vykoukne zboku
    tz = tb(x, y, 0)
    hraj(J, {**stuj(J, x, y, 0, L=tz(x + .16, W_.y, W_.z - .02), R=tz(x - .16, W_.y, W_.z - .02), Ld=(-.45, -.85, 0), Rd=(.45, -.85, 0), Lp=(0, 0, 1), Rp=(0, 0, 1), Lpole=(.9, .3, -.6), Rpole=(-.9, .3, -.6), pest=(10, 10), boky=(0, .04, -.5 * klesa), bend=-4 + 2 * sin(t, 6.), tilt=24 * kou, hlava=(-6 * kou, -4 + 3 * sin(t, 5.))),
             **tvar(t, None, .5 - .7 * w(t, DARY[2]), OboNahoru=.8 + .1 * klesa * 40, Udiv=.45 * w(t, DARY[2]))})
    hromada(t, T(*W_))
    uk = w(t, DARY[0] - .3)

    def p(t):
        i = max([0] + [j for j, q in enumerate(DARY) if t > q - .30])
        z = 1.10 + .17 * i
        sah = max([0.] + [w(t, q - .28, q - .06, .14, .20) for q in DARY])
        return {**stuj(M, -10.34, -7.86, 44, L=smer((.24, -.36, 1.08), (.24, -.50, min(1.75, z + .22)), sah), Ld=(.3, -.8, .4), Lp=(0, 0, 1), R=(-.18, -.26, 1.05), Rd=(.3, -.7, .3), pest=(14, 20), hlava=(-34 + 26 * sah, -4 * sah), bend=3), **tvar(t, "M", .9, OboNahoru=.7)}
    zahraj(M, p, t)
    hraj(K, {**stuj(K, -9.06, -8.02, -30, L=(.14, -.22, .80), R=smer((-.13, -.24, .80), (-.24, -.26, 1.06), w(t, DARY[2])), Ld=(-.4, -.4, .8), Rd=(-.3, -.5, .8), pest=(10, 10), hlava=(-8, -14 - 8 * w(t, DARY[3])), boky=(0, 0, .02 * abs(sin(t, 8.)))), **tvar(t, None, .9, OboNahoru=1.1, Udiv=.5 * w(t, DARY[1]))})
    dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-8, "X") @ Z4(.90))
    ot = w(t, T_KON - .5)
    arny(t, (-10.02, -8.62, .02), 8 + 20 * ot, hl=(16, -8 - 22 * ot, 0), Privrene=.35), kroj_a()
    palba(t, FIRE(t, T_PULNOC, 40), (XD - .3, -9.8, 4.6), 70, (XD, YD, 1.))
    kamera(*P), svetla(1.9, 1.5)


def f2(t):
    """Jdu první! Ne, já! Závod ke dveřím, viděno zevnitř."""
    u = dol(t, *Z["f2"])
    P = ((XD + .02, -3.95 - .25 * u, 1.18), (XD, -8.4, .92), 51)
    chalupa_(t, P, 1., True)
    yj, yk = -10.45 + 2.10 * u, -10.15 + 2.10 * u
    hraj(J, {**beh(J, XD + .32, yj, 180, t, tempo=15., hlava=(12 * sin(t, 5.), -4)), **tvar(t, "J", 1., OboNahoru=.9)})
    hraj(K, {**beh(K, XD - .34, yk, 180, t, tempo=20., f=1., hlava=(-10 * sin(t, 6.), -8)), **tvar(t, "K", .9, OboNahoru=.9)})
    dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-8, "X") @ Z4(.90))
    PRACH.vybuch(t, Z["f2"][0] - .1 + .4 * int(u * 3), (XD, yj - .5, .05), (0, -.5, .5), 1.6, 1.2, .02, 2.)
    kamera(*P), svetla(1.6, 1.3)


ZAS = (XD, YD + .02)                                           # kde uvíznou


def spunt(t, u):
    """Oba uvíznou ve dveřích bok po boku, tvář na tváři. u: 0 na ledu … 1 zaražení."""
    mr, a, s_ = otr(t, T_SPUNT, 1.), t * 11, 1 - .6 * w(t, T_ARNY + .5)
    kou = w(t, T_ARNY + .35)                                   # oba koukají, jak si to dole vykračuje kocour
    y, zak = -7.75 + (YD + .06 + 7.75) * u, math.sin(math.pi * min(1, u * 1.05))
    xj, xk, zk = XD + .175, XD - .205, .02 + .60 * u ** 2
    m1, m2 = math.sin(a) * s_, math.cos(a) * s_
    d = stuj(J, xj, y - .03 * mr, 180, .04 * u, boky=(0, 0, -.05), pitch=-34 * zak + 5 * mr, roll=-3.5 * u, bend=6 * u, L=(.16 + .06 * m1, -.52, 1.16 + .14 * m2), R=(-.30, -.46 + .06 * m2, 1.26 + .16 * m1),
             Ld=(0, -.8, .5), Rd=(0, -.8, .5), pest=(6, 6), hlava=(-4, 6 + 16 * kou), tilt=-9 * u)
    for s, sg in (("L", 1), ("R", -1)):                        # nohy: na ledu ujíždějí dopředu, ve dveřích se zapřou
        d["f" + s] = (xj - sg * (.13 + .05 * u), y + .62 * zak + .10 * u, .055 + .22 * zak * (sg > 0) + .02 * u, 180 + sg * 12, -30 * zak)
    hraj(J, {**d, **tvar(t, None, -.4, .9 * u, OboNahoru=1.4, Udiv=(.8 - .5 * u) * (1 - .6 * kou))})
    d = stuj(K, xk, y + .02 - .03 * mr, 180, zk, pitch=-16 * zak - 5 * mr, roll=5 * u, L=(.24, -.34 + .05 * m2, .92 + .12 * m1), R=(-.06, -.40, .86 + .10 * m2), Ld=(0, -.8, .5), Rd=(0, -.8, .5), pest=(6, 6), hlava=(5, 4 + 18 * kou), tilt=11 * u)
    for s, sg in (("L", 1), ("R", -1)):
        d["f" + s] = (xk - sg * .085, y + .05 + .15 * math.sin(a * 1.3 + (0 if sg > 0 else 3.1)) * s_ * u, zk + .045 + .03 * abs(m1), 180, 12 * math.sin(a * 1.3 + (0 if sg > 0 else 3.1)) * s_ * u)
    hraj(K, {**d, **tvar(t, None, -.4, 1.1 * u, OboNahoru=1.5, Udiv=(.8 - .5 * u) * (1 - .5 * kou))})
    dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-8 + 8 * mr, "X") @ Z4(.90))


def f3(t):
    """Náledí! Táta podklouzne, smete Kubu a oba se zaseknou ve dveřích."""
    P = ((XD + .02, -4.02, 1.18), (XD, -7.4, 1.04), 56)
    chalupa_(t, P, 1., True)
    if t < T_UKLOUZ:
        v = dol(t, Z["f3"][0], T_UKLOUZ)
        hraj(J, {**beh(J, XD + .28, -8.35 + .60 * v, 180, t, tempo=15.), **tvar(t, None, .9, OboNahoru=.9)})
        hraj(K, {**beh(K, XD - .30, -8.05 + .30 * v, 180, t, tempo=20., f=1.), **tvar(t, None, .9, OboNahoru=.9)})
        dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-8, "X") @ Z4(.90))
    else:
        spunt(t, kk(t, (T_UKLOUZ, 0.), (T_SPUNT, 1., "i")))
        PRACH.vybuch(t, T_SPUNT, (XD, YD, 1.9), (0, .5, .4), 1.7, 1.0, .06, 2.4)      # sníh z futer
    kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_SPUNT, .035)), *P[1:]), svetla(1.7, 1.3)


def f4(t):
    """Arny s uhlím v tlamě v klidu projde pod nimi. Tmavovlasý je dost."""
    n = kk(t, (T_ARNY, 0.), (T_SEDL, 1.))
    P = kam_(((XD - .02, -4.06, .66), (XD, -6.35, .96), 57), ((XD - .02, -4.36, .40), (XD - .02, -6.35, .90), 58), n)
    chalupa_(t, P, 1., True)
    spunt(t, 1.)
    y, sedi = -6.95 + 1.42 * n, t > T_SEDL
    arny(t, (XD - .20 + .10 * n, y, .06), 180, ("Sed", 60) if sedi else ("Walk", t * 34 % 40), hl=(4 * sin(t, 2.), -4 * sedi, 0), Privrene=.30 + .15 * sedi, Zornice=.6, Usmev=.5), kroj_a()
    if t < S(27) - .12:
        dej("uhel_a", na_kocce((0, -.262, .325), I4))
    else:
        o = min(1, (t - S(27) + .12) / .22)
        dej("uhel_a", T(*V((XD - .06, y + .27, .36)).lerp(V((XD + .04, y + .34, .085)), o * o)) @ R4(80 * o))
    zare_ohne(t, (XD + .5, -4.3, 1.0), (XD - .10, y, .4), 16, "#FFC890")
    kamera(*P), svetla(1.8, 1.4)


# ============================================================================ rok podle Arnyho
TRUN = V((-9.95, -3.30, .05))
A_TR = TRUN + V((0, -.10, .485))


def trun(t, P, konz=0.):
    chalupa_(t, P, 0., True)
    MESTO["snih"][0].hide_render = True                         # uvnitř nesněží (scena() ho v dalším záběru zase zapne)
    dej("usak", T(*TRUN))


def vejirnik(q, t, x, y, yaw, i, f):
    """Ovívá trůn vějířem."""
    a = 16 * math.sin(t * 5 + f)
    sg = 1 if x < TRUN.x else -1
    s = "L" if sg > 0 else "R"
    p = lambda t: {**stuj(q, x, y, yaw, **{s: (sg * .34, -.34, 1.18), s + "d": (sg * .2, -.4, .9), s + "p": (-sg, 0, 0)}, pest=(88, 88), hlava=(sg * 20, 8), bend=6 + 3 * math.sin(t * 5 + f)), **tvar(t, "M" if q is M else None, .9 if q is M else .1, OboNahoru=.7)}
    zahraj(q, p, t)
    dej("vejir", T(*ruka(q, s)) @ R4(yaw + 180 * 0, sg * (28 + a), -14), i == 0)


def g1(t):
    """Celý rok bude podle Arnyho: trůn, koruna, vějíř a podnos."""
    n = dol(t, *Z["g1"])
    P = kam_(((-9.74, -5.98, 1.34), (-9.93, -3.3, 1.02), 65), ((-9.86, -5.72, 1.14), (-9.95, -3.3, .98), 60), n)
    trun(t, P)
    vejirnik(M, t, -10.60, -3.62, 24, 0, 0.)
    hraj(J, {**stuj(J, -9.26, -3.50, -22, R=(-.24, -.40, 1.12), Rd=(-.5, -.8, 0), Rp=(0, 0, 1), L=(.06, -.30, 1.08), Ld=(-.6, -.5, .2), pest=(8, 20), bend=16 + 3 * sin(t, 3.), hlava=(-18, 14)), **tvar(t, None, -.1, OboNahoru=.9)})
    dej("podnos", T(*(ruka(J, "R") + V((.0, .0, .045))))), dej("whisky", T(*(ruka(J, "R") + V((0, 0, .055)))) @ Z4(.72))
    kleka(t, -9.40, -4.35, 168, 0.)
    kocour_kral(t)
    KONF.vybuch(t, Z["g1"][0] + .05, (-9.95, -3.9, 1.4), (0, -.3, 1), 3.0, .9, .06, 1.6)
    kamera(*P), svetla(1.6, 1.3)


def kleka(t, x, y, yaw, nab):
    """Kuba se u trůnu uklání (v kleku mu koleno prorazilo kilt); nab = zvedá podnos s konzervou."""
    b, n_ = prostor(x, y, yaw, .06)
    tac = b(0, -.36, .50 + .22 * nab)
    d = stuj(K, x, y, yaw, .06, L=(.17, -.34, .48 + .22 * nab), R=(-.17, -.34, .48 + .22 * nab), Ld=(-.2, -.9, .1), Rd=(.2, -.9, .1), Lp=(0, 0, 1), Rp=(0, 0, 1), pest=(10, 10), boky=(0, .07, -.08), bend=26 - 12 * nab, hlava=(0, 2 - 12 * nab), kolena=(0, -1, -.3))
    hraj(K, {**d, **tvar(t, "K", .9, OboNahoru=.9)})
    M_ = T(*tac) @ R4(yaw)
    dej("podnos" if nab > 0 or t > Z["g2"][0] else "nic_", M_ @ Z4(.92)) if t > Z["g2"][0] else None
    if t > Z["g2"][0]:
        dej("konzerva", M_ @ T(0, 0, .012) @ R4(180) @ Z4(1.15))
    return M_


def kocour_kral(t, hl=(0, 0, 0), **q):
    arny(t, tuple(A_TR), q.pop("yaw", 0), hl=hl, tlapky={"P.R": (-.070, -.17, .13, 0)}, Privrene=q.pop("Privrene", .45), **q), kroj_a(True)
    c = na_kocce((-.080, -.215, .165), I4, "krk2") if False else A.arm.matrix_world @ T(-.085, -.205, .165)
    dej("zezlo", c @ R4(0, -12, 6))


def g2(t):
    """Blonďák nosí konzervy. To je štěstí."""
    P = kam_(((-9.52, -5.36, 1.02), (-9.60, -3.4, .86), 56), ((-9.72, -4.62, 1.00), (-9.86, -3.3, .86), 52), kk(t, (S(29) + .35, 0.), (S(29) + 1.35, 1.)))
    trun(t, P)
    ne = w(t, S(29) + .30)
    kleka(t, -9.31, -3.78, -98, kk(t, (Z["g2"][0], .2), (Z["g2"][0] + .4, 1., "o")))
    vejirnik(M, t, -10.66, -3.50, 24, 0, 0.)
    kocour_kral(t, (kk(t, (S(29) - .1, 6.), (S(29) + .3, 30.), (slovo(29, 3) - .1, 30.), (slovo(29, 3) + .2, 2.)), -4 + 6 * w(t, S(29) + .2, slovo(29, 3)), 0), yaw=6, Usmev=.5 + .5 * w(t, slovo(29, 3)))
    kamera(*P), svetla(1.7, 1.4)


def g3(t):
    """Kdo vejde první k vám?"""
    P = ((-9.72, -5.62, 1.06), (-9.72, -4.0, 1.03), 46)
    trun(t, P)
    n = kk(t, (Z["g3"][0], 0.), (Z["g3"][0] + .22, 1., "o"))
    hraj(K, {**stuj(K, -9.60, -4.40 - .16 * n, -4, .06, L=smer((.2, -.1, .65), (.13, -.42, .92), n), Ld=(-.1, -1, .15), Lp=(0, 0, -1), R=(-.24, -.12, .66), Rd=(.8, 0, -.4), pest=(88, 60), hlava=(3 * sin(t, 3.), -4), bend=8, tilt=4 * sin(t, 3.)), **tvar(t, "K", 1., OboNahoru=1.)}, ukaz="L")
    kocour_kral(t, (0, -4, 0), yaw=4)
    kamera(*P), svetla(1.8, 1.4)



def g4(t):
    """Klidně já. Arny přijde až k objektivu a zakryje ho tlapkou."""
    u, t0 = od("g4", t), Z["g4"][0]
    n = kk(t, (t0, 0.), (S(31) + .02, 1., "o"))
    P = ((-9.72, -5.62, .52), (-9.72, -4.0, .46), 48)
    trun(t, P)
    sedi = t > S(31) - .06
    tl = kk(t, (T_TLAP, 0.), (T_TLAP + .30, 1., "o"))
    y = -4.35 - .56 * n
    arny(t, (-9.72, y, .06), 0, ("Sed", 60) if sedi else ("Walk", t * 36 % 40), hl=(0, -8 * sedi, 6 * w(t, S(31))), Privrene=.40, Zornice=.6, Usmev=.6 * (1 - usta(t, "A")), tlapky={"P.L": (.05, -.18 - .12 * tl, .06 + .20 * tl, 0)} if tl > .01 else None), kroj_a(True)
    zv = kk(t, (T_TLAP + .10, 0.), (T_TLAP + .30, 1.06, "o"), (T_TLAP + .38, 1.))
    dej("tlapka", T(-9.715, -5.62 + .33, .505 - .40 * (1 - zv)) @ R4(0, 0, 7) @ Z4(1.02), zv > .01)      # žuch na objektiv
    zare_ohne(t, (-9.45, -5.95, .95), (-9.72, y, .4), 20, "#FFD2A0")
    kamera(*P), svetla(1.9, 1.5)


_f = {n: globals()[n] for n, *_ in ZABERY}
nastav = zabery([(a, b, _f[n]) for n, a, b in ZABERY])

if __name__ == "__main__":
    a_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [0, 1]
    renderuj(nastav, *a_)
