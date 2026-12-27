"""Rada 6 (hashtagy v názvu: noční kino), bonus (metro) a závěr ve studiu."""
from rady_zab3 import *          # noqa: F401,F403
from rady_svety2 import *        # noqa: F401,F403

SK = (-2.12, 1.30, 1.955)                                           # místo kocoura na skříni
KL, KLR = klapka()
KAM_ = stativ_kamera(0)


def mark(r1, r2="", t=None, z=0., p=("", ""), **kw):
    """Tabule kina; v čase z se písmena překlopí z p na nový text. Žárovky běží."""
    u = 1. if t is None else max(0., min(1., (t - z) / .75))
    kresli("markyza", "markyza", r1=r1, r2=r2, p1=p[0], p2=p[1], u=round(u, 2), faze=int((t or 0) * 6) % 3, **kw)


def sk(p, q, u, h=.3):
    """Skok obloukem z p do q (u = 0–1)."""
    return V(p).lerp(V(q), u) + V((0, 0, h * math.sin(math.pi * u)))


# 64–65 Šestá věc jsou hashtagy v názvu. Nedávej je tam.
_H0 = S(65, "Nedávej") - .15                                        # písmeno se začne kácet


@zaber("kino", Z(64) - .05, Z(66) - .15, ((-1.5, -5.4, 1.20), (.02, 2.0, 2.20), 49), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((0, .5, 1.8), 9), trhni=((_H0 + 1.16, .034),))
def t6a(t):
    a, z = S(64, "hashtagy") - .1, _H0
    v = t - z
    if v < 0:                                                       # jen se kýve
        dej(HASH(), T((2.12, 2.05, 4.60)) @ R4(0, 0, (3 * kolo(t, 12) if t > a else 0)))
        dop = False
    else:
        kl = float(k(v, (0., 0.), (.34, 34., "i"), (1.16, 250.), (1.34, 262., "o"), (1.50, 258.)))
        zz = 4.60 - (.05 + .9 * v * v if v < .34 else .154 + pad(v - .34, 9.) + .6 * (v - .34))
        dop = v > 1.16
        y = float(k(v, (0., 2.05), (.34, 1.35), (1.16, .45)))
        if dop:
            zz = .17 + .22 * abs(math.sin((v - 1.16) * 9)) * math.exp(-6 * (v - 1.16))
        dej(HASH(), T((2.12 + .20 * min(1, v), y, max(.17, zz))) @ R4(-8 * min(1., v), -kl if not dop else -90, 0))
    if dop and v < 2.0:
        u = v - 1.16
        OBLACKY().set([T((2.2 + math.cos(i * .7) * (.7 + 1.1 * u), .45 + math.sin(i * .7) * (.6 + .9 * u), .10 + .22 * u)) @ zv(max(.01, .20 * (1 - u / .84))) for i in range(9)])
    if not dop:
        mark("KOČKA #VIRAL", "#FYP #CAT #LOL", t)
    else:
        mark("KOČKA", "", t, z + 1.16, ("KOČKA #VIRAL", "#FYP #CAT #LOL"))
    hop = max(0., math.sin(min(1., max(0., (v - 1.18) / .42)) * math.pi)) * .34
    hraj(A, dict(cici(t, (.36, -.80, hop), 10 if not dop else 34, krk=(0, -22 if a < t < z + 1.1 else 0, 0), Udiv=.9 * dop, Zornice=1. if t > a else .6, usi=-24 * dop), **(dict(akce=("Jump", 14)) if hop > .03 else {})))
    hraj(J, mluv(J, t, -.42, -.55, 6, [(-1, "vyklad", {}), (a - .1, "ukaz", dict(na=(2.1, 2.0, 4.2), strana="L")), (z - .1, "stop", dict(strana="R")), (z + 1.16, "krc", dict(bend=8)), (z + 1.75, "zkriz", {})], pohled=lambda t: "kam" if t < a or z - .1 < t < z + .9 or t > z + 1.9 else (1.9, .8, 3.6 if t < z + .9 else .4), nalada=.6, tvar=dict(Mrk=lambda t: 1. if 0 < t - z - 1.16 < .25 else 0.)))


# 66 V názvu máš místo jen na pár slov a ta mají v člověku vzbudit zvědavost.
@zaber("kino", Z(66) - .15, Z(67) - .1, ((.85, -4.9, 1.30), (-.16, 2.1, 2.20), 50), k2=((1.0, 0, 0), (1.07, 0, .01)), ost=((0, 1.8, 2.0), 9))
def t6b(t):
    a, z, o_ = S(66, "místo") - .1, S(66, "vzbudit") - .15, S(66, "zvědavost") - .05
    if t < z:
        kresli("markyza", "markyza", sloty=max(0, min(4, int((t - S(66, "jen")) / .24) + 1)) if t > S(66, "jen") else 0, faze=int(t * 6) % 3)
    else:
        mark("CO JE ZA", "TOU OPONOU?", t, z)
    hraj(J, mluv(J, t, -1.88, -.30, 14, [(-1, "vyklad", {}), (a - .1, "ukaz", dict(na=(-.8, 1.6, 3.0), strana="L")), (z - .1, "brada", {}), (o_, "ukaz", dict(na=(0, 3.0, 1.1), strana="L"))], pohled=lambda t: "kam" if t < a - .1 or S(66, "a") - .1 < t < z else (-.4, 1.6, 2.9) if t < o_ else (0, 3.0, 1.0), nalada=.7))
    n = 6
    for i in range(n):                                              # zvědaví diváci přiběhnou k oponě
        z0 = z + .10 * i
        u = max(0., min(1., (t - z0) / .85))
        cx, cy = (-.62 + .25 * i, 1.35 + .30 * (i % 2))
        st = (cx + (2.4 if i % 2 else -2.2), cy - 1.6)
        if u > 0:
            e_ = 1 - (1 - u) ** 2
            kde.set3(i, (st[0] + (cx - st[0]) * e_, st[1] + (cy - st[1]) * e_, .07 * abs(math.sin(t * 13 + i)) * (u < 1)), 180 + (30 if i % 2 else -30) * (1 - u) + 14 * kolo(t + i * .3, 18) * (u >= 1), 2.5)
    kde.hotovo()
    if t > o_:
        m = mrk(t, o_ + .55)
        dej(OCI(), T((.02, 3.75, .74 + .20 * pop(t, o_))) @ zv(1.6, 1.6, 1.6 * max(.08, 1 - m)))


# 67 U dlouhých videí je tam taky skoro nikdo nedává, tak proč by měly být u krátkých?
@zaber("kino", Z(67) - .1, Z(68) - .1, ((6.10, -3.5, 1.34), (6.10, 2.95, 1.78), 52), k2=((1.0, .0, 0), (1.05, 0, 0)), ost=((6.2, 2.4, 1.5), 9))
def t6c(t):
    B = [S(67, "videí"), S(67, "skoro"), S(67, "nedává") - .1]
    q, z = S(67, "proč") - .1, S(67, "krátkých") - .05
    X = (3.35, 4.90, 6.25)
    x = float(k(t, (Z(67) - .1, 2.7), (B[0], X[0], "o"), (B[0] + .55, X[0]), (B[1] + .15, X[1], "s"), (B[1] + .55, X[1]), (B[2] + .15, X[2], "s")))
    jde = any(a <= t <= b for a, b in ((Z(67) - .1, B[0]), (B[0] + .55, B[1] + .15), (B[1] + .55, B[2] + .15)))
    rb = ROBOT()
    rb.poza(x, 1.75, 62 if jde else 158, .03 * abs(math.sin(t * 13)) * jde, hlava=(24 * kolo(t, 12) if not jde and t > B[0] else 0, -12 if not jde else 0, 0), L=(10, 10), R=(88, 10), nohy=26 * math.sin(t * 13) * jde, m=1.0)
    dej(rekv("lupa"), rb.M @ T((-.50, -.74, .56)) @ R4(0) @ zv(1.25))
    for i, b in enumerate(B):
        if t > b + .1:
            nadpis("popisek", ((3.40, 5.04, 6.68)[i], 2.6, 1.30), s="bez #", vel=64, barva=(126, 240, 164), mer=pop(t, b + .1))
    kresli("pl3", "plakat_kina", jm="postel2", nazev="KOČKA|#VIRAL|#FYP|#CAT", w_=560, h=994, kriz=round(max(0., min(1., (t - z) / .5)), 2))
    hraj(J, mluv(J, t, 7.22, 1.45, -4, [(-1, "ukaz", dict(na=(4.6, 2.9, 1.9), strana="R")), (S(67, "nikdo") - .1, "stop", dict(strana="R")), (q, "ukaz", dict(na=(8.8, 2.9, 1.6), strana="L")), (z + .1, "krc", {})], pohled=lambda t: "kam" if S(67, "taky") < t < q or t > z + .2 else (5.0, 2.6, 1.7) if t < q else (8.8, 2.9, 1.6), nalada=.5))


# 68 A MrBeast je podle Dana v názvech Shorts nemá vůbec.
@zaber("kino", Z(68) - .1, Z(69) - .1, ((-5.95, -3.5, 1.40), (-5.75, .9, 1.22), 43), k2=((1.0, 0, 0), (1.08, .01, 0)), ost=((-5.7, 0, 1.2), 5))
def t6d(t):
    z = S(68, "nemá") - .05
    M_ = T((-5.05, -.10, 0)) @ R4(-14) @ zv(1.18)
    for o in STOJAN("tab0"):
        dej(o, M_)
    c = "?" if t < S(68, "v") else str(9 - int(max(0., t - S(68, "v")) * 12) % 10) if t < z else "0"
    kresli("tab0", "tabule", a="MrBeast", b="hashtagy|v názvu", c=c, vb=300)
    hraj(D, mluv(D, t, -6.35, .05, 10, [(-1, "bok", {}), (S(68, "MrBeast") - .1, "ukaz", dict(na=(-5.2, -.2, 1.45), strana="L")), (S(68, "Dana"), "sem", {}), (z - .1, "stop", dict(strana="L"))], pohled=lambda t: "kam" if t > S(68, "Dana") - .1 else (-5.1, -.2, 1.3), nalada=.8))
    if t > z:
        nadpis("popisek", None, s="ANI JEDEN", vel=84, barva=(255, 214, 102), mer=pop(t, S(68, "vůbec") - .1), dx=330, dy=-330) if t > S(68, "vůbec") - .1 else None
    hraj(A, cici(t, (-4.18, -.55, 0), 30, krk=(22, -14, 0), Zornice=.9))


# 69–70 Místo Kočka hashtag viral napiš třeba… Tohle ta kočka neměla dělat!
@zaber("kino", Z(69) - .1, Z(71) - .15, ((.30, -4.5, .72), (-.10, 1.9, 2.00), 55), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((0, .8, 1.9), 8), trhni=((E(70) + .30, .014),), bez=("k_sloupky", "k_snura"))
def t6e(t):
    a, z = S(69, "napiš") - .1, S(70, "Tohle") - .25
    if t < z:
        kresli("markyza", "markyza", r1="KOČKA", r2="#VIRAL", faze=0 if t < a else int(t * 6) % 3, sila=.62 if int(t * 7) % 5 else .85)
    else:
        mark("TOHLE TA KOČKA", "NEMĚLA DĚLAT!", t, z, ("KOČKA", "#VIRAL"))
    hraj(M, mluv(M, t, .62, .28, 0, [(-1, "bok", {}), (z - .35, "bez", dict(R=(.40, -.12, 1.42), Rd=(.1, -.1, 1), Rp=(-.3, -1, 0), L=(.86, .06, 1.10), pest=(20, 62)))], pohled=lambda t: (-.4, 1.5, 2.9) if t < z - .4 else "kam", nalada=.5))
    if t > z - .35:
        dej(rekv("megafon"), T((.42, -.20, 1.30)) @ R4(-84, 0, 0) @ zv(.95 * min(1., pop(t, z - .35))))
    hraj(J, mluv(J, t, -.66, .32, 8, [(-1, "ukaz", dict(na=(-.6, 1.6, 2.9), strana="R")), (a, "sem", dict(strana="L")), (z - .3, "ukaz", dict(na=(.4, -.3, 1.4), strana="L")), (z + 1.6, "siroko", {})], pohled=lambda t: (-.6, 1.6, 2.9) if t < a - .1 or z < t < z + 1.4 else "kam", nalada=.6))
    n = 12
    for i in range(n):                                              # dav se sbíhá pod tabuli
        z0 = z + .35 + .07 * i
        u = max(0., min(1., (t - z0) / 1.0))
        if u > 0:
            s_ = 1 if i % 2 else -1
            cx, cy = s_ * (1.55 + .42 * (i // 2 % 3)), .55 + .42 * (i // 6) + .1 * (i % 3)
            x0 = s_ * 5.2
            e_ = 1 - (1 - u) ** 2
            kde.set3(i, (x0 + (cx - x0) * e_, cy - .6 * (1 - e_), .08 * abs(math.sin(t * 13 + i)) * (u < 1 or i % 3 == 0)), 180 - s_ * 90 * (1 - u) - s_ * 16, 2.35)
    kde.hotovo()
    # kocour v popředí shodí ze stupínku vázu
    PX, PY, PZ = -1.22, -1.30, .795
    dej(PODIUM(2), T((PX, PY - .09, 0)) @ zv(.78, .74, 1.5))
    zv_ = E(70) - .12
    u = t - zv_
    p = float(k(t, (zv_ - .62, 0.), (zv_ - .40, .45, "o"), (zv_ - .24, .30), (zv_, 1., "i"), (zv_ + .5, 0., "s")))
    hraj(A, cici(t, (PX - .16, PY + .06, PZ), 14 + 10 * (0 < u), krk=((14 if t < zv_ - .7 else 34 if u < .15 else -4), -4 - 8 * p, 0), tlapky={"P.L": (.05 + .13 * p, -.10 - .06 * p, .16 * min(1., 2 * p), 0)} if p > .04 else None, Usmev=.9 * w(t, zv_ + .3), Zornice=.5 + .5 * (t > zv_ - .7)))
    P0 = V((PX + .30, PY - .06, PZ))
    if u < 0:
        dej(rekv("vaza", 3), T(P0 + V((.10 * max(0., p - .45), 0, 0))) @ R4(0, 0, 9 * max(0., p - .3)) @ zv(1.25))
    elif u < .40:
        dej(rekv("vaza", 3), T(P0 + V((.10 + .75 * u, 0, -pad(u)))) @ R4(0, 40 * u, 10 + 300 * u) @ zv(1.25))
    if u > .40:
        v = u - .40
        STREPY().set([T((P0.x + .36 + math.cos(i * 1.3) * (.16 + .5 * (i % 3) / 2) * min(1.6, v * 3), P0.y - .10 + math.sin(i * 1.3) * .4 * min(1, v * 3), max(.02, .05 + (1.6 + .5 * (i % 4)) * v - 4.9 * v * v))) @ R4(i * 47 + 400 * min(v, .5), i * 31, i * 67 + 300 * min(.5, v)) @ zv(1.1) for i in range(14)])


@cache
def STREPY():
    o = Obj("strep_v")
    o.poly([(-.06, -.03, 0), (.07, -.02, .01), (.01, .07, .02)], mat("strep", "#B5703A", .7)), o.poly([(.01, .07, .015), (.07, -.02, .005), (-.06, -.03, -.005)], mat("strep2", "#E3B47C", .7))
    return Roj("strepy_hlina", pevne(o.done()), 14)


# 71 Co by tě zaujalo víc?
@zaber("kino", Z(71) - .15, Z(72) - .1, ((0, -4.9, 1.40), (0, .8, 1.42), 49), k2=((1.0, 0, 0), (1.07, 0, 0)), ost=((0, .2, 1.2), 6), bez=("k_sloupky", "k_snura"))
def t6f(t):
    mark("CO BY TĚ", "ZAUJALO VÍC?", t)
    for j, (x, y_) in enumerate(((-1.95, 16), (1.95, -16))):
        for o in STOJAN(f"tab{j}"):
            dej(o, T((x, .15, .52)) @ R4(y_) @ zv(1.05))
        dej(PODIUM(j), T((x, .15, 0)) @ R4(y_))
    kresli("tab0", "tabule", a="KOČKA", b="", c="#VIRAL", vb=150)
    kresli("tab1", "tabule", a="TOHLE", b="ta kočka|neměla", c="DĚLAT!", vb=150)
    v = kolo(t, 24)
    hraj(J, mluv(J, t, 0, -.35, 0, [(-1, "bez", dict(L=(.52, -.62, 1.20 + .10 * v), R=(-.52, -.62, 1.20 - .10 * v), Ld=(.7, -.6, .2), Rd=(-.7, -.6, .2), Lp=(0, -.2, 1), Rp=(0, -.2, 1), pest=(10, 10), ramena=8))], pohled=lambda t: "kam" if t > S(71, "zaujalo") else (-1.9, .1, .9) if t < S(71, "tě") else (1.9, .1, .9), nalada=.6))
    g = random.Random(9)
    for i in range(13):                                             # vpravo tlačenice, vlevo klubko prachu
        a = 2.4 * i
        r_ = .34 * math.sqrt(i)
        kde.set3(i, (2.05 + r_ * math.cos(a) * .95, -.95 + r_ * math.sin(a) * .34, .09 * abs(math.sin(6 * t + i)) * (i % 3 == 0)), 170 + 24 * g.uniform(-1, 1), 1.75)
    kde.hotovo()
    u = t - Z(71) + .15
    dej(rekv("klubko", 7), T((-3.3 + 1.0 * u, -.75, .10 + .05 * abs(math.sin(u * 5)))) @ R4(0, 0, 420 * u) @ zv(1.5))


# 72 Hashtagy dej do popisku, tři stačí.
@zaber("kino", Z(72) - .1, Z(73) - .15, ((.35, -2.75, 1.32), (.16, .3, .86), 43), k2=((1.0, 0, 0), (1.07, .0, -.01)), ost=((.2, 0, .8), 3.4), bez=("k_sloupky", "k_snura"))
def t6g(t):
    B = V((.42, -.05, 0))
    dej(BEDNA_POPIS(), T(B))
    Z_ = [S(72, "dej"), S(72, "popisku") - .05, S(72, "tři") - .10]
    ruka = V((.10, -.36, 1.10))
    for i, z in enumerate(Z_):
        if t < z:
            p, r_ = ruka + V((-.30 * i, -.02, .02 + .015 * i)), 0       # čeká v náruči
            if i > 0 and t > Z_[i - 1] + .3:
                p = ruka + V((-.30 * (i - 1 - (1 if i == 2 and t > Z_[1] + .3 else 0)) * 0 - .30 * max(0, i - sum(t > q + .3 for q in Z_)), -.02, .02))
        elif t < z + .42:
            u = (t - z) / .42
            p, r_ = V(oblouk(t, z, z + .42, tuple(ruka), (B.x - .22 + .22 * i, B.y, .36))), 200 * u
        else:
            continue
        dej(HASHIK(i), T(p) @ R4(0, 0, r_) @ zv(1.05))
    z = S(72, "stačí") + .05                                        # kocour si na bednu sedne
    u = max(0., min(1., (t - z) / .32))
    p = sk((1.32, .10, 0), (.42, .0, .645), u, .30)
    hraj(A, dict(cici(t, tuple(p), -40 + 40 * u, krk=(-24 * (u >= 1) * w(t, z + .6), 0, 0), Usmev=.7 * (u >= 1)), **(dict(akce=("Jump", 14)) if 0 < u < 1 else {})))
    v = max(0., min(1., (t - z - .25) / .7))                        # robot přinese další náruč a má smůlu
    if v > 0:
        rb = ROBOT()
        rb.poza(2.9 - 1.25 * (1 - (1 - v) ** 2), .55, -38, .03 * abs(math.sin(t * 13)) * (v < 1), hlava=(0, 10, 10 * (v >= 1)), L=(78, 12), R=(78, -12), nohy=24 * math.sin(t * 13) * (v < 1), m=1.0)
        for i in range(6):
            dej(HASHIK(3 + i), rb.M @ T((-.30 + .20 * (i % 4), -.60, .72 + .20 * (i // 4))) @ R4(0, 0, 14 * (-1) ** i))
    hraj(J, mluv(J, t, -.52, .28, 14, [(-1, "bez", dict(L=(.04, -.24, 1.00), R=(-.60, -.24, 1.00), Ld=(.3, -.9, .1), Rd=(-.1, -.9, .1), Lp=(0, -.1, 1), Rp=(0, -.1, 1), pest=(20, 20))), (S(72, "tři") + .15, "prst", dict(strana="R")), (z + .5, "krc", {})], pohled=lambda t: "kam" if t < Z_[0] - .1 or t > S(72, "tři") else (.42, 0, .8), nalada=.8))


# ============================================================================ BONUS
# 73 A ještě jedna věc, kterou Dan neříká, protože jeho video je z roku 2024.
@zaber("metro", Z(73) - .15, Z(74) - .1, ((-.85, -4.0, 1.48), (.10, 1.4, 1.60), 47), k2=((1.0, 0, 0), (1.09, .0, 0)), ost=((0, .4, 1.5), 8))
def b1(t):
    a, z = S(73, "protože") - .1, S(73, "roku") - .1
    if t < a:
        kresli("cedule", "cedule", r1="A JEŠTĚ JEDNA VĚC")
    elif t < z:
        kresli("cedule", "cedule", r1="DANOVO VIDEO")
    else:
        kresli("cedule", "cedule", r1="DANOVO VIDEO", r2="ROK 2024")
    kresli("platno", "prehravac", u=6.2, zhl=75_000_000)
    x, y = -.62, -.62
    v = S(73, "věc") - .1
    obe = dict(R=(x - .02, y - .20, .918), Rd=(1, -.20, 0), Rp=(0, 0, 1))                                      # pravou rukou nese knihu zespodu u těla, levou mluví
    hraj(M, mluv(M, t, x, y, 8, [(-1, "drz", dict(vys=1.10, pred=.37, sirka=.255)), (v, "prst", dict(strana="L", **obe)), (a, "ukaz", dict(na=(1.5, .3, 1.2), strana="L", **obe)), (z + .5, "krc", obe)], pohled=lambda t: "kam" if t < a or t > z + .4 else (1.4, .2, 1.3), nalada=.5))
    q = float(k(t, (v - .12, 0.), (v + .26, 1., "s")))
    dej(KN_ZAV(), T((x + .04, y - .41 + .21 * q, 1.08 + .09 * q)) @ R4(8, -56 + 52 * q) @ zv(.68))
    hraj(D, mluv(D, t, 1.12, -.10, -14, [(-1, "drz", dict(vys=1.06, pred=.32, sirka=.22))], pohled=lambda t: (-.4, -.6, 1.5) if t < a else "kam" if t < z else (1.1, -.5, 1.1), nalada=.2 - .5 * (t > z), kyv=0))
    dej(KALENDAR24(), T((1.04, -.46, .92)) @ R4(-14, -8))


# 74 Od března 2025 se u Shorts počítá zhlédnutí hned, jak se video spustí.
def pruchod(i, z, x, t, rychl=2.1):
    """Divák projde turniketem v čase z."""
    y = 1.62 + (t - z) * rychl
    if -2.6 < y < 4.9:
        kde.set3(i, (x, y, .06 * abs(math.sin(t * 13 + i))), 180, 2.35)


@zaber("metro", Z(74) - .1, Z(75) - .1, ((1.35, -3.9, 1.60), (.10, 1.6, 1.62), 47), k2=((1.0, 0, 0), (1.07, -.01, 0)), ost=((0, 1.4, 1.6), 8))
def b2(t):
    a, z = S(74, "března") - .1, S(74, "počítá") - .1
    X = (-.72, .48, 1.68)
    P = [S(74, "hned"), S(74, "jak") + .15, S(74, "spustí"), S(74, "spustí") + .35]
    if t < z:
        kresli("cedule", "cedule", r1="BŘEZEN 2025" if t > a else "", r2="")
    else:
        n = sum(t > p for p in P)
        kresli("cedule", "pocitadlo", cislo=n, popis="zhlédnutí", w_=1500, h=360, barva=(126, 240, 164) if any(0 < t - p < .3 for p in P) else (255, 176, 60))
    for i, p in enumerate(P):
        pruchod(i, p, X[i % 3] if i != 3 else X[0], t)
        if 0 < t - p < .7:
            nadpis("popisek", (X[i % 3] if i != 3 else X[0], 1.4, 1.95), s="+1", vel=110, barva=(126, 240, 164), mer=pop(t, p), dy=-70 * (t - p))
    kde.hotovo()
    ROBOT().poza(2.34, .95, -28, 0, hlava=(14, 4, 8 * kolo(t, 18) * (t > z)), L=(20, 8), R=(64 + 16 * any(0 < t - p < .16 for p in P), -4), m=1.05)
    hraj(M, mluv(M, t, -1.25, -.55, 10, [(-1, "vyklad", {}), (a, "ukaz", dict(na=(-.2, 1.3, 2.7), strana="L")), (z - .1, "vyklad", {}), (P[0] - .2, "ukaz", dict(na=(.2, 1.5, 1.2), strana="L"))], pohled=lambda t: "kam" if t < a or a + 1.4 < t < P[0] - .2 else (0, 1.4, 2.7) if t < z else (.3, 1.6, 1.3), nalada=.6))


# 75 Takže i když ho někdo jen přejede, stejně se ti započítá.
@zaber("metro", Z(75) - .1, Z(76) - .1, ((-1.65, -3.7, 1.35), (.05, 1.5, 1.45), 47), k2=((1.0, 0, 0), (1.06, .0, 0)), ost=((0, 1.0, 1.4), 7))
def b3(t):
    z = S(75, "přejede") + .22                                      # proletí turniketem
    q = S(75, "započítá") - .1
    n = 4 + (t > z)
    kresli("cedule", "pocitadlo", cislo=n, popis="zhlédnutí", w_=1500, h=360, barva=(126, 240, 164) if t > z and int(t * 6) % 2 else (255, 176, 60))
    u = t - z
    y = 1.62 + 5.6 * u
    x = .48
    if -4.6 < y < 6.4:
        dej(rekv("longboard", 3), T((x, y, .02)) @ zv(1.15)), kde.set3(0, (x, y, .14), 180, 2.35)
    kde.hotovo()
    if 0 < u < 1.2:
        nadpis("popisek", (x, 1.4, 1.95), s="+1", vel=130, barva=(126, 240, 164), mer=pop(t, z), dy=-60 * u)
    hraj(M, mluv(M, t, -.86, -.35, 6, [(-1, "vyklad", {}), (z - .5, "stop", dict(strana="R")), (z + .45, "krc", {}), (q, "ukaz", dict(na=(0, 1.3, 2.7), strana="L"))], pohled=lambda t: "kam" if t < z - .6 or t > z + .4 else (x, min(3.4, y), 1.1), nalada=.4, tvar=dict(Udiv=.8 * w(t, z - .3, z + .6))))
    ROBOT().poza(1.92, .75, -26, 0, hlava=(26 * float(k(t, (z - .3, -1.), (z + .15, 1.))), 0, 0), L=(18, 6), R=(64 + 18 * (0 < u < .2), -4), m=1.05)
    if 0 < u < 1.6:                                                 # jízdenka zavlaje
        dej(JIZDENKA(), T((x + .3 * math.sin(u * 6), 1.2 - .5 * u, 1.25 + .5 * math.sin(min(1., u) * 2.2) - .75 * u * u * .5)) @ R4(200 * u, 260 * u, 90 * u))


@cache
def JIZDENKA():
    o = Obj("jizdenka")
    o.box((0, 0, 0), (.20, .004, .10), PAPIR), o.box((0, -.003, .02), (.14, .002, .02), CERVENA)
    return vlastni(pevne(o.done()))


# 76 Proto nekoukej jen na počet zhlédnutí, ale hlavně na to, kolik lidí u videa zůstalo.
@zaber("metro", Z(76) - .1, Z(77) - .1, ((2.55, -2.9, 1.62), (3.95, 2.2, 1.45), 48), k2=((1.0, 0, 0), (1.10, .015, 0)), ost=((4.2, 1.8, 1.4), 6))
def b4(t):
    a, z = S(76, "počet") - .1, S(76, "hlavně") - .1
    kresli("platno", "prehravac", u=round(3.0 + (t - Z(76)) % 3.2, 1), zhl=0, hlava=int(t * 4) % 2)
    kresli("cedule", "pocitadlo", cislo=1204, popis="zhlédnutí", w_=1500, h=360, barva=(255, 176, 60))
    L = (4.05, 4.62, 5.52)
    odch = S(76, "kolik")
    for i, x in enumerate(L):                                       # tři na lavičce; ostatní odešli
        kde.set3(i, (x, 1.80, .49 + .02 * abs(kolo(t + i, 24))), 180 + 10 * kolo(t + i * .5, 30), 1.75)
    for i in range(5):
        u = (t - Z(76) - .2 - .25 * i) * 1.1
        if u > 0:
            x = 3.4 + .3 * i + 1.4 * u * (1 if i % 2 else -1) + (3.2 if i % 2 else 0)
            if .9 < x < 9:
                kde.set3(4 + i, (x, .75 - .3 * (i % 3), .06 * abs(math.sin(t * 12 + i))), 90 if i % 2 else -90, 2.2)
    kde.hotovo()
    hraj(A, cici(t, (5.08, 1.80, .49), 180, krk=(12 * kolo(t, 36), 0, 0)))
    for i, x in enumerate((4.05, 4.62, 5.52)):
        if t > odch + .15 * i:
            nadpis("popisek", (x, 1.7, 1.30), s=str(i + 1), vel=92, barva=(126, 240, 164), mer=pop(t, odch + .15 * i))
    hraj(J, mluv(J, t, 2.86, .55, 14, [(-1, "stop", dict(strana="R")), (a, "ukaz", dict(na=(.4, 1.3, 2.6), strana="R")), (z, "ukaz", dict(na=(4.6, 1.8, 1.0), strana="L")), (S(76, "zůstalo") - .1, "prst", dict(strana="R"))], pohled=lambda t: "kam" if t < a or t > S(76, "u") else (.4, 1.3, 2.6) if t < z - .1 else (4.7, 1.8, 1.0), nalada=.5))


# 77 Najdeš to ve statistikách v YouTube Studiu.
@zaber("metro", Z(77) - .1, Z(78) - .2, ((4.05, -1.7, 1.62), (4.42, 3.2, 1.72), 40), k2=((1.0, 0, 0), (1.12, .0, .0)), ost=((4.3, 2.6, 1.7), 5), bez=("m_lavice",))
def b5(t):
    kresli("platno", "statistiky", u=round(max(0., min(1., (t - Z(77)) / 2.3)), 2))
    hraj(M, mluv(M, t, 3.20, 1.55, 18, [(-1, "sem", dict(strana="L")), (S(77, "statistikách") - .15, "ukaz", dict(na=(4.0, 3.0, 1.95), strana="L"))], pohled=lambda t: "kam" if t < S(77, "statistikách") - .1 or t > S(77, "Studiu") else (4.1, 3.1, 1.95), nalada=.7))


# ============================================================================ ZÁVĚR ve studiu


# 78 No a to je všechno.
@zaber("studio", Z(78) - .2, Z(79) - .1, ((.55, -3.4, 1.50), (-.55, .7, 1.32), 43), k2=((1.0, 0, 0), (1.06, 0, 0)), ost=((-.3, .2, 1.3), 6), bez=("zidle",))
def z1(t):
    KAM_(.38, .72, -62)
    kresli("monitor", "prouzek", s="   HOTOVO?", w_=1280, h=720, barva=(255, 214, 102))
    hraj(J, mluv(J, t, -.30, .15, 6, [(-1, "siroko", {}), (S(78, "všechno") + .15, "bok", {})], pohled="kam", nalada=.8))
    hraj(A, cici(t, SK, 12, krk=(-6, 14, 0), Usmev=.4))


# 79 Danovi se jednou ozval člověk, který měl na kanálu deset videí a divil se, že to nejde.
def hromadka(n, x, y, sm=3):
    """n videí ve dvou nerovných sloupcích naležato."""
    g, L = random.Random(sm), []
    for i in range(n):
        L.append(T((x + (.24 if i % 2 else -.24) + g.uniform(-.03, .03), y + g.uniform(-.03, .03), .045 + .078 * (i // 2))) @ R4(g.uniform(-14, 14) + 90 * (i % 2 == 0) * 0, -90, 0) @ T((0, 0, 0)))
    return L


@zaber("studio", Z(79) - .1, Z(80) - .1, ((.45, -3.2, 1.38), (.02, .4, 1.02), 42), k2=((1.0, 0, 0), (1.07, .01, 0)), ost=((.1, 0, 1.0), 5), bez=("zidle",))
def z2(t):
    a, b, z = S(79, "ozval") - .1, S(79, "deset") - .2, S(79, "nejde") - .1
    kresli("monitor", "prehravac", u=6.2, zhl=75_000_000)
    x, y = .92, -.30
    dej(PODIUM(0), T((1.06, -.22, 0)) @ R4(-8) @ zv(.86, .86, .86))
    for i, M_ in enumerate(hromadka(10, 1.05, -.14)):
        q = pop(t, b - .5 + .05 * i)
        if q > .02:
            dej(KAZETA(i), T((0, 0, .455)) @ M_ @ zv(.66 * min(q, 1.05)))
    kde.set3(0, (.42, -.02, .0), 24 - 40 * w(t, b - .3) * (t < z), 2.7)
    f = kde
    f.hotovo()
    if t > b + .1:
        nadpis("popisek", (1.05, -.2, 1.14), s="10 videí", vel=84, barva=(255, 214, 102), mer=pop(t, b + .1))
    if t > S(79, "divil") - .1:
        dej(OTAZNIK(0), T((.42, -.05, 1.16)) @ R4(0, 0, 8 * kolo(t, 12)) @ zv(pop(t, S(79, "divil") - .1) * .8))
    hraj(D, mluv(D, t, -.72, .05, 18, [(-1, "bok", {}), (a, "telefon", dict(strana="R")), (b, "ukaz", dict(na=(1.0, -.2, .7), strana="L")), (z - .3, "krc", {})], pohled=lambda t: "kam" if t < a + .8 or t > z else (.42, 0, .8), nalada=.4))
    if a < t < b:
        v_ruce(TEL_M(), D, "R", T((0, -.022, .03)))


# 80 Dan jich nahrál přes pět set a mockrát mu to nevyšlo.
@cache
def HORA():
    """Hora videí: vzor je jedna karta, 240 kopií v kuželu."""
    o = Obj("hora_v")
    o.box((0, 0, 0), (.26, .05, .43), CERVENA), o.box((0, -.027, .0), (.21, .006, .37), mat("hora_o", "#4C9BE8", .7, em=.2)), o.poly([(-.035, -.032, -.045), (.05, -.032, 0), (-.035, -.032, .055)], BILA)
    return Roj("hora", pevne(o.done(.008)), 240)


@cache
def _hora_m():
    g, L = random.Random(11), []
    for i in range(240):
        z = 1.95 * (i / 239) ** 1.25
        R_ = 1.18 * (1 - z / 2.15)
        a = i * 2.39996
        r_ = R_ * (.80 + .22 * g.random())
        L.append(T((r_ * math.cos(a), r_ * math.sin(a) * .85, .10 + z)) @ R4(math.degrees(a) + 90 + g.uniform(-34, 34), -58 + g.uniform(-22, 22), g.uniform(-50, 50)))
    return L


@zaber("studio", Z(80) - .1, Z(81) - .1, ((.55, -4.0, 1.42), (.16, .6, 1.14), 45), k2=((1.0, 0, 0), (1.07, 0, .01)), ost=((0, 0, 1.2), 7), bez=("zidle",), trhni=((S(80, "nevyšlo") + .12, .008),))
def z3(t):
    a, z = S(80, "pět") - .3, S(80, "nevyšlo") + .10
    kresli("monitor", "prehravac", u=6.2, zhl=75_000_000)
    n = int(240 * min(1., max(0., (t - Z(80) + .1) / (a + .3 - Z(80)))) ** .8) if t < a + .3 else 240
    B = T((-.42, .05, 0))
    HORA().set([B @ m for m in _hora_m()[:n]])
    if t > a:
        nadpis("popisek", (-.42, 0, 2.42), s="500+", vel=130, barva=(255, 214, 102), mer=pop(t, a))
    x, y = .92, -.55
    u = t - z + .55                                                 # jedno video sjede a klepne Dana do kšiltovky
    if u > 0:
        if u < .55:
            p = V((-.05, -.2, 1.95)).lerp(V((x, y, 1.90)), u / .55) + V((0, 0, .45 * math.sin(math.pi * u / .55)))
            r_ = 300 * u
        else:
            v = u - .55
            p, r_ = V((x + .55 * v, y - .5 * v, max(.06, 1.92 + 1.1 * v - pad(v)))), 165 + 260 * min(v, .75)
        dej(KAZETA(0), T(p) @ R4(20, 0, r_) @ zv(.72))
    hraj(D, mluv(D, t, x, y, -12, [(-1, "ukaz", dict(na=(-.3, 0, 1.2), strana="R")), (a, "siroko", {}), (z, "celo", {})], pohled=lambda t: (-.3, 0, 1.2) if t < a - .1 else "kam", nalada=.7 - .9 * (t > z), tvar=dict(Mrk=lambda t: 1. if 0 < t - z < .3 else 0., Udiv=lambda t: .7 if t > z else 0.)))


# 81 Takže to po deseti videích nevzdávej, já to taky nevzdávám.
@zaber("studio", Z(81) - .1, Z(82) - .1, ((-.05, -2.9, 1.50), (-1.25, .9, 1.52), 43), k2=((1.0, 0, 0), (1.07, -.01, 0)), ost=((-.9, .3, 1.5), 5))
def z4(t):
    z = S(81, "já") - .1
    KAM_(.02, .80, -66)
    M_ = T((-1.02, -.30, 1.16)) @ R4(8, -8)
    if t > z:
        q = min(1., pop(t, z))
        M_ = M_ @ zv(.86 * q)
        dej(KL, M_), dej(KLR, M_ @ T((-.31, 0, .264)) @ Ry(-26 * (1 - w(t, S(81, "nevzdávám") - .1, 99, .10))).to_4x4()), dej(POKUS7(), M_ @ T((0, -.0135, .0)))
    hraj(J, mluv(J, t, -1.02, .10, 10, [(-1, "prst", dict(strana="R")), (S(81, "nevzdávej") - .1, "stop", dict(strana="R")), (z - .05, "drz", dict(vys=1.035, pred=.34, sirka=.30, R=(-1.36, -.272, 1.035)))], pohled=lambda t: "kam" if t < S(81, "taky") or t > S(81, "nevzdávám") + .1 else (-2.0, 1.1, 2.2), nalada=.8))
    u = w(t, S(81, "nevzdávám") - .2)
    hraj(A, cici(t, SK, 10, krk=(-14 + 40 * u, 14 - 12 * u, 0), Mnau=.8 * (0 < t - S(81, "nevzdávám") - .2 < .7), Mrk=1. if u > .5 else mrk_pravidelne(t, "A")))


@cache
def POKUS7():
    a, b = text("pok7_h", "POKUS Č. 7", .098, S_ZLATA, .0015), text("pok7_d", "KOČKA PADÁ ZE SKŘÍNĚ", .044, BILA, .0006)
    a.matrix_world, b.matrix_world = T((0, 0, .125)), T((.012, 0, -.03))
    return vlastni(spoj_do(a, b))


# 82 Vyber si jednu věc a udělej ji hned u dalšího videa.
RADY6 = ["PRVNÍ|VTEŘINY", "NOVÝ ÚČET|POMALU", "NAHRAJ|ZNOVU", "TAGY|MINUTU", "1 VIDEO|DENNĚ", "NÁZEV|BEZ #"]


@cache
def KARTA6(i):
    """Karta s radou naležato: počátek ve středu, líc nahoru (čte se od kamery)."""
    c = ("#5B4BE0", "#17B8A6", "#E0601C", "#2F9E88", "#E0527A", "#B3202E")[i]
    o = Obj(f"k6_{i}")
    o.box((0, 0, 0), (.40, .56, .022), BILA), o.box((0, 0, .003), (.36, .52, .022), mat(f"kar6_{i}", c, .6))
    a, L = pevne(o.done(.01)), []
    q = text(f"k6n{i}", str(i + 1), .22, PAPIR, .0008)              # tenké písmo těsně na kartě: háčky se neslijí
    q.matrix_world = T((0, .11, .0152)) @ Rx(-90).to_4x4()
    L.append(q)
    for j, r_ in enumerate(RADY6[i].split("|")):
        q = text(f"k6t{i}{j}", r_, min(.066, .50 / len(r_)), PAPIR, .0008)
        q.matrix_world = T((0, -.09 - .085 * j, .0152)) @ Rx(-90).to_4x4()
        L.append(q)
    return vlastni(spoj_do(a, *L))


@cache
def STUL_KARET():
    o = Obj("stul_karet")
    o.box((0, 0, .72), (1.72, 1.30, .05), mat("st_stul", "#D9A066", .6)), o.box((0, 0, .748), (1.62, 1.20, .008), mat("st_sukno", "#1F4E57", .95))
    for x in (-.78, .78):
        for y in (-.56, .56):
            o.box((x, y, .35), (.06, .06, .70), CERNA)
    return vlastni(pevne(o.done(.008)))


@zaber("studio", Z(82) - .1, Z(83) - .1, ((.02, -1.95, 2.02), (-.02, .12, .92), 44), k2=((1.0, 0, 0), (1.08, 0, 0)), ost=((0, 0, .9), 2.6), bez=("zidle", "monitor", "klavesnice", "mikrofon", "sluchatka", "hrnek"))
def z5(t):
    a, b = S(82, "jednu") - .1, S(82, "udělej") - .1
    dej(STUL_KARET(), T((0, .02, 0)))
    vah = float(k(t, (Z(82) - .1, 0.), (a - .30, 0.), (a - .02, 1., "o"), (a + .14, .7), (a + .26, 1., "o"), (b, 1.), (b + .25, 0., "s")))
    for i in range(6):
        x, y, zz = -.50 + .50 * (i % 3), .28 - .60 * (i // 3), .765
        q, sk_, ot = pop(t, Z(82) - .1 + .04 * i), 0., (-5, 3, 6, 4, -3, -6)[i]
        if i == 0:                                                  # vybraná karta: nejdřív povyskočí, pak přiletí do obrazu
            u = float(k(t, (b, 0.), (b + .42, 1., "s")))
            zz += .05 * w(t, a + .05, 99, .12)
            x, y, zz, sk_, ot, q = x + (.02 - x) * u, y + (-.72 - y) * u, zz + (1.30 - zz) * u + .16 * math.sin(math.pi * u), 60 * u, ot * (1 - u), q * (1 + .08 * u)
        dej(KARTA6(i), T((x, y, zz)) @ R4(ot, sk_) @ zv(max(.02, q)))
    hraj(A, cici(t, (-.50, .98, .70), 0, krk=(10 * (1 - vah) * (t < b), 22 + 6 * vah, 0), telo=(0, -.10 * vah, 0), tlapky={"P.R": (-.02, -.20 - .30 * vah, .10 - .06 * vah, -14 * vah)} if vah > .03 else None, Usmev=.8 * w(t, a + .1), Zornice=.9))
    dej(rekv("krabice2", 9), T((-.50, 1.0, 0)) @ zv(1.25, .8, 1.14))
    if t > a + .2:
        dej(HVEZDA6(), T((.10, .82, 1.02)) @ R4(0, -24, 8 * kolo(t, 12)) @ zv(pop(t, a + .2, b + .1)))


@cache
def HVEZDA6():
    o = Obj("hvezda6")
    P = [((.12 if i % 2 == 0 else .052) * math.sin(i * math.pi / 5), (.12 if i % 2 == 0 else .052) * math.cos(i * math.pi / 5)) for i in range(10)]
    o.poly([(x, -.02, z) for x, z in reversed(P)], S_ZLATA), o.poly([(x, .02, z) for x, z in P], S_ZLATA)
    for i in range(10):
        (a, b), (c, d) = P[i], P[(i + 1) % 10]
        o.poly([(a, -.02, b), (c, -.02, d), (c, .02, d), (a, .02, b)], ZLUTA)
    return vlastni(pevne(o.done()))


# 83 A napiš mi do komentářů, kolik zhlédnutí mají tvoje Shorts a co zkusíš jako první.
@zaber("studio", Z(83) - .1, Z(84) - .1, ((-.15, -2.7, 1.46), (.02, .3, 1.38), 43), k2=((1.0, 0, 0), (1.08, .0, 0)), ost=((0, 0, 1.4), 3.6), bez=("zidle",))
def z6(t):
    a, b, c = S(83, "komentářů") - .1, S(83, "kolik") - .1, S(83, "co") - .1
    kresli("monitor", "prouzek", s="KOMENTÁŘE", w_=1280, h=720, barva=(255, 243, 212))
    kresli("mobil", "pocitadlo", cislo="?", popis="zhlédnutí", w_=540, h=1170, barva=(255, 214, 102))
    hraj(J, mluv(J, t, -.62, .05, 10, [(-1, "sem", dict(strana="R")), (a, "telefon", dict(strana="L", L=(.26, -.42, 1.30), Ld=(.08, -.12, 1), Lp=(.05, -1, .05), pest=(8, 24))), (c + .9, "sem", dict(strana="R"))], pohled="kam", nalada=.8))
    if a <= t < c + .9:
        v_ruce(TEL_M(), J, "L", T((0, -.022, .03)))
    if t > b:
        nadpis("bublina", None, s="zhlédnutí: ?", x=1330, y=180, mer=pop(t, b))
    if t > c:
        nadpis("bublina", None, s="první zkusím: ?", x=1450, y=395, mer=pop(t, c))


# 84 Jestli chceš vidět, jak to dopadne u mě, tak dej odběr.
@cache
def PILULE():
    """Červené tlačítko ODBĚR na stojánku a zvonek vedle."""
    o = Obj("pilule")
    o.cyl((0, 0, 0), (0, 0, .05), .26, .22, CERNA, 14), o.cyl((0, 0, .05), (0, 0, .82), .035, .03, KOV, 8)
    a = pevne(o.done())
    b = deska_zaobl("pilule_d", .86, .30, .145, .10, CERVENA, 6)
    b.matrix_world = T((0, 0, .96)) @ Rx(-12).to_4x4()
    q = text("pilule_t", "ODBĚR", .155, BILA, .006)
    q.matrix_world = T((0, 0, .96)) @ Rx(-12).to_4x4() @ T((0, -.058, 0))
    return vlastni(spoj_do(a, b, q))


@cache
def ZVONEK():
    o = Obj("zvonek")
    for z0, z1, r0, r1 in ((0, .03, .13, .115), (.03, .13, .115, .085), (.13, .19, .085, .04)):
        o.cyl((0, 0, z0), (0, 0, z1), r0, r1, S_ZLATA, 12)
    o.ball((0, 0, .21), (.025,) * 3, S_ZLATA, 1), o.ball((0, 0, -.01), (.03,) * 3, mat("rs_drevo2", "#96592F", .7), 1)
    return vlastni(pevne(o.done()))


@zaber("studio", Z(84) - .1, VYPNUTO, ((.10, -3.7, 1.50), (-.78, .75, 1.38), 45), k2=((1.0, 0, 0), (1.05, 0, 0)), ost=((-.4, .1, 1.3), 7), bez=("zidle",))
def z7(t):
    z = S(84, "odběr") - .05
    KAM_(.58, .95, -66)
    kresli("monitor", "prouzek", s="POKUS Č. 7", w_=1280, h=720, barva=(255, 214, 102))
    st = .05 * puls(t, z, .05, .06, .15)
    dej(PILULE(), T((.02, -.55, 0)) @ zv(1, 1, 1 - st))
    zc = z + .10
    dej(ZVONEK(), T((.02, -.55, 1.30)) @ R4(0, 0, 26 * dozniva(t, zc, 1., 4.0, 3)) @ zv(max(.02, pop(t, zc))) if t > zc else T((.02, -.55, 1.30)) @ zv(.001)) if t > zc else None
    hraj(J, mluv(J, t, -.80, .0, 12, [(-1, "vyklad", {}), (S(84, "dopadne") - .1, "ukaz", dict(na=(-2.0, 1.2, 2.2), strana="R")), (S(84, "u") - .1, "sem", dict(strana="R")), (z - .22, "bez", dict(L=(-.24, -.60, 1.13), Ld=(.4, -.5, -.6), pest=(30, 30))), (E(84) + .25, "mavni", dict(strana="L"))], pohled=lambda t: "kam" if t < S(84, "dopadne") - .1 or t > S(84, "u") - .1 and t < z - .25 or t > z + .3 else (-2.0, 1.2, 2.2) if t < S(84, "u") else (.0, -.55, 1.0), nalada=.9))
    hraj(M, mluv(M, t, .92, .12, -14, [(-1, "bok", {}), (E(84) + .1, "mavni", dict(strana="R"))], pohled=lambda t: (-.6, 0, 1.6) if t < E(84) else "kam", nalada=.8))
    hraj(A, cici(t, SK, 12, krk=(-8, 16, 0), Usmev=.5, Zornice=.8))


# závěrečný gag: kamera i světla zhasnou a kocour konečně spadne
def zhasni():
    """Ve studiu zůstane jen měsíční svit z okna a lampička."""
    for o in list(sada("studio").objects):
        if o.type == "LIGHT":
            if o.name.startswith("st_okno_s"):
                svetlo(o, 190, "#7FA2FF")
            elif o.name.startswith("st_mesic"):
                svetlo(o, 60, "#C9D6FF")
            elif o.name.startswith("st_klic"):
                svetlo(o, 75, "#6E8CFF")
            elif o.name.startswith("st_lampicka"):
                svetlo(o, 5)
            else:
                svetlo(o, o.data.energy * .05)






def _tma(t):
    zhasni()
    dv = sum(w(t, NAKUK - .20 + z, NAKUK + 2.65 - z, .01, .01) for z in (0, .09)) / 2                     # dveře: světlo z chodby ve dvou krocích
    if dv > .1:
        svetlo(bpy.data.objects["st_dvere"], 250 * (1. if dv > .6 else .5))
    KAM_(.58, .95, -66, sviti=False)
    dej(PILULE(), T((.02, -.55, 0)))
    a, u, v = (-2.26, .40, .235), (t - PAD0) / (PAD1 - PAD0), (t - SKOK) / .72
    if u < 0:
        na_skr = dict(cici(t - VYPNUTO, (SK[0], SK[1] - .10 * w(t, PAD0 - .5), SK[2]), 6, krk=(18 * math.sin((t - VYPNUTO) * 4.5) * (t < PAD0 - .55), 14 + 10 * w(t, PAD0 - .5), 0), Zornice=1., Udiv=.2), Mrk=0.)
        hraj(A, na_skr)
    elif u < 1:
        p = V(oblouk(t, PAD0, PAD1, (SK[0], SK[1] - .12, SK[2]), (-2.26, .40, .24)))
        hraj(A, dict(cici(t - VYPNUTO, tuple(p), 6 + 60 * u, Zornice=1., Udiv=1.), akce=("Jump", 14), roll=0))
    elif t < NAVRAT + .45:
        o_ = .10 * abs(math.sin((t - PAD1) * 8)) * math.exp(-5 * (t - PAD1))
        hraj(A, cici(t - VYPNUTO, (-2.26, .40, .235 + o_), 22, krk=(-8, -4, 0), Zornice=1., Usmev=.9 * w(t, PAD1 + .5), Mrk=mrk(t, PAD1 + 1.1)))
    elif v < 0:                                                     # nastraží uši po krocích a přikrčí se
        s = w(t, NAVRAT + .45, 99, .16)
        hraj(A, cici(t - VYPNUTO, a, 22 + 24 * s, krk=(-8 + 10 * s, -4 + 34 * s, 0), telo=(0, -.06 * w(t, SKOK - .22, 99, .14), 0), usi=-10 * s, Zornice=1., Udiv=.9 * s, Usmev=.9 * (1 - s), Mrk=0.))
    elif v < 1:                                                     # skok zpátky: nejdřív vzhůru, pak přes římsu
        c = .72 * v
        hraj(A, dict(cici(t - VYPNUTO, (a[0] + (SK[0] - a[0]) * v, a[1] + (SK[1] - a[1]) * v ** 2.4, a[2] + 5.917 * c - 4.9 * c * c), 180, Zornice=1., Udiv=1.), akce=("Jump", 8 + 8 * v), pitch=55 * (1 - v) ** .8, roll=0))
    else:                                                           # otočí se a kouká do stropu, jako by se odtud nehnul
        n_ = w(t, SKOK + 1.0, NAKUK + 3.0, .2, .3)
        hraj(A, cici(t - VYPNUTO, SK, 180 - 174 * w(t, SKOK + .74, 99, .22), krk=(-26 * n_, 30 * n_, 0), Zornice=1. - .3 * n_, Usmev=.2 + .8 * w(t, NAKUK + 3.2), Mrk=max(mrk(t, NAKUK + 3.6), mrk(t, NAKUK + 6.2), mrk(t, NAKUK + 8.4))))
    if t > PAD1 + .55 and t < PAD1 + 3.0:
        nadpis("popisek", (-2.2, .40, .98), s="…a nikdo to netočil", vel=58, barva=(214, 226, 255), mer=pop(t, PAD1 + .55, PAD1 + 2.9))
    q = w(t, NAKUK, NAKUK + 2.35, .22, .22)
    if q > .01:
        z = NAKUK + 1.05
        hraj(J, mluv(J, t, -.22 + 1.2 * (1 - q), .02, -80, [(-1, "klid", dict(bend=38)), (z, "krc", dict(bend=34))], pohled=lambda t: (SK[0], SK[1], 2.2) if t < z - .05 else "kam", nalada=-.2, tvar=dict(OboNahoru=.7)))
        if t > z:
            nadpis("popisek", None, s="Pořád nic.", vel=58, barva=(255, 224, 170), mer=pop(t, z, NAKUK + 2.25), dx=330, dy=-372)


# pád zblízka, ať pointu nikdo nepřehlédne; pak kroky, skok zpátky a Jarpos nic nepozná
@zaber("studio", VYPNUTO, KLID, ((-1.22, -2.62, 1.32), (-2.02, .9, 1.18), 43), ost=((-2.2, .7, 1.2), 9), bez=("zidle", "monitor", "st_neon1", "st_neon2", *(f"st_led{i}" for i in range(12))), trhni=((PAD1, .016),))
def z8(t):
    _tma(t)


# široký tmavý pokoj: místo pro závěrečné prvky YouTube
@zaber("studio", KLID, KONEC, ((.10, -3.7, 1.50), (-.78, .75, 1.38), 45), k2=((1.05, 0, 0), (1.05, 0, 0)), ost=((-1.6, .5, 1.2), 9), bez=("zidle", "monitor", "st_neon1", "st_neon2", *(f"st_led{i}" for i in range(12))))
def z9(t):
    _tma(t)
