"""
Režie filmu „Ujíždí mi autobus!“ (60 s, 9:16): honička, převíjení, ráno na zastávce, hledání batohu, otočka, trapas a ponaučení.
Spuštění:  POSTEL_OUT=bus_out blender -b --factory-startup -P bus_scena.py -- část počet      zkušební snímky: ST=0.5,2.1
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_herci import *             # noqa: E402,F403
from bus_cas import *             # noqa: E402,F403 – časy slov a střihů

XS = -2.1                                                       # autobus u chodníku
od = lambda n, t: t - Z[n][0]
V0 = lambda t, t0, v: v * (t - t0)


def trasa(B, n=24):
    """Hladká dráha body B: ujetá vzdálenost → (x, y, natočení); před začátkem a za koncem pokračuje rovně."""
    Q = [V((*p, 0)) for p in B]
    Q = [2 * Q[0] - Q[1]] + Q + [2 * Q[-1] - Q[-2]]
    C = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        C += [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for u in (j / n for j in range(n))]
    C = np.array([tuple(c) for c in C] + [tuple(Q[-2])])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])

    def bod(d):
        e = min(max(d, 0), L[-1])
        p = np.array([np.interp(e, L, C[:, 0]), np.interp(e, L, C[:, 1])])
        if d != e:
            q = (C[1] - C[0])[:2] if d < 0 else (C[-1] - C[-2])[:2]
            p = p + q / np.linalg.norm(q) * (d - e)
        return p

    def f(d):
        a, b = bod(d - .05), bod(d + .05)
        p = bod(d)
        return float(p[0]), float(p[1]), math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
    f.delka = float(L[-1])
    return f


def rozvin(f):
    """Dráha se spojitým natočením (bez skoku o 360°)."""
    D = np.arange(-8, f.delka + 8, .1)
    W = np.degrees(np.unwrap(np.radians([f(d)[2] for d in D])))
    g = lambda d: (*f(d)[:2], float(np.interp(d, D, W)))
    g.delka = f.delka
    return g


def jde(q, d, draha, teren=None, telo=None, delka=None, rychle=0., **kw):
    """Chůze po terénu: teren(x, y) = výška pod chodidlem, telo(x, y) = hladká výška těla."""
    m = MIRY[q]
    o = jdi(q, d, draha, delka or m[0] * (1.25 + .5 * rychle), .62 - .16 * rychle, m[0] * (.08 + .12 * rychle), .012, m[0] * (.16 + .12 * rychle), q.sire * .9)
    x, y, yaw = draha(d)
    teren = teren or vyska
    for s in "LR":
        v = o["f" + s]
        o["f" + s] = (*v[:2], v[2] + teren(v[0], v[1]), *v[3:])
    h = (telo or teren)(x, y)
    for c in ("hip", "L", "R"):
        o[c] = (*o[c][:2], o[c][2] + h)
    return do_sveta(o, x, y, yaw, h, kw)


def skok(q, t, t0, t1, a, b, yaw, skrc=1., **kw):
    """Skok obloukem z a do b (chodidla); ve vzduchu skrčené nohy, dopad do dřepu."""
    m, u = MIRY[q], min(1, max(0, (t - t0) / (t1 - t0)))
    p = oblouk(min(max(t, t0), t1), t0, t1, a, b)
    e = math.sin(math.pi * u) * skrc
    d = .20 * w(t, t0 - .16, t0 - .02, .12, .08) + .24 * w(t, t1, t1 + .05, .07, .3)
    P_, n = prostor(p.x, p.y, yaw, p.z)
    o = dict(hip=P_(0, .05 * d, m[0] * (1 - d) - .02), yaw=yaw, pitch=10 * d * 4, bend=10 + 14 * e, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, pest=(26, 26), kolena=None)
    for s, sg in (("L", 1), ("R", -1)):
        o[s] = P_(sg * (m[3] * .8 + .10 * e), -.10 * m[0] / .54 - .06 * e, m[2] * (1.05 + .45 * e) - d * .2)
        o[s + "d"], o[s + "pole"] = n(sg * .3, -.7, .2), n(sg * .8, .5, -.3)
        o["f" + s] = (*P_(sg * q.sire, (-.16 if sg > 0 else .04) * e * m[0] / .54, m[1] + (.24 if sg > 0 else .16) * e * m[0] / .54), yaw + sg * 7, 18 * e)
    return do_sveta(o, p.x, p.y, yaw, p.z, kw)


def sedne(q, x, y, yaw, sed, zem, **kw):
    """Dospělý sedí na lavičce."""
    m = MIRY[q]
    b, n = prostor(x, y, yaw, sed)
    d = dict(hip=b(0, 0, .10), yaw=yaw, pitch=-4, bend=14, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(.16, -.34, .16), R=b(-.16, -.34, .16), Ld=n(0, -1, -.25), Rd=n(0, -1, -.25), Lpole=n(.6, .5, -.4), Rpole=n(-.6, .5, -.4), pest=(24, 24),
             fL=(*prostor(x, y, yaw, zem)[0](.12, -.46, m[1]), yaw + 6, 0), fR=(*prostor(x, y, yaw, zem)[0](-.12, -.46, m[1]), yaw - 6, 0), kolena=n(0, -.6, 1))
    return do_sveta(d, x, y, yaw, sed, kw)


def u_okna(q, x, y, yaw, z=1.50, **kw):
    """Dítě klečí na sedačce s dlaněmi na skle; sklo je 27 cm před pánví."""
    b, n = prostor(x, y, yaw, z)
    d = dict(hip=b(0, 0, 0), yaw=yaw, pitch=3, bend=4, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(.15, -.20, .25), R=b(-.15, -.20, .25), Ld=n(.1, -.12, 1), Rd=n(-.1, -.12, 1), Lp=n(0, -1, 0), Rp=n(0, -1, 0), Lpole=n(.8, .3, -.6), Rpole=n(-.8, .3, -.6), pest=(4, 4),
             fL=(*b(.07, .20, -.13), yaw, 55), fR=(*b(-.07, .20, -.13), yaw, 55), kolena=n(0, -1, -.4))
    return do_sveta(d, x, y, yaw, z, kw)


SEDADLA = {0: (.955, 5.02), 1: (.955, 4.22), 2: (.525, 4.22), 3: (.525, 5.02), 4: (-.955, 3.42), 5: (-.525, 5.92), 6: (-.955, 2.62), 7: (-.525, 3.42)}


def trida(t, M_, kdo=range(8), hlava=lambda i: (0, 0), **kw):
    """Spolužáci na sedačkách."""
    for i in kdo:
        x, s_ = SEDADLA[i]
        hraj(DETI[i], sedi_bus(DETI[i], x, RADA(s_) - .13, hlava=hlava(i), **kw), M_, **tvar(t + .8 * i, None, .5))


def vzadu(t, M_, kdo=((3, -.52), (1, .02), (4, .56)), **obl):
    """Tři děti v zadním okně autobusu."""
    for i, x in kdo:
        q = DETI[i]
        hraj(q, u_okna(q, x, 4.03, 180, 1.53, tilt=6 * sin(t, 5, i), boky=(0, 0, .02 * abs(sin(t, 6, i)))), M_, **{**tvar(t + i, None, .9, OboNahoru=.8), **obl})


def mama(p, t, **obl):
    """Máma s vlajícími vlasy; p(t) → póza."""
    for o in LIDE[M]:
        o.hide_render = o.hide_viewport = False
    M.arm.matrix_world, M.M = I4, I4
    mimika.vlasy(M, lambda x: {**p(x), **obl}, t)


STRACH = dict(OboNahoru=1., OboDolu=0.)
ZLOST = dict(Soustredeni=.9, OboDolu=.9, OboNahoru=0.)

# ============================================================================ honička: společný děj záběrů a1–a4
VK, XK, XM, XJ, YK0 = 3.6, -1.95, -1.05, -2.72, 8.4
yk = lambda tr: YK0 - VK * tr


def honicka(t, tr, kuba={}, obl={}, mama_kw=None, tata=True, arn={}, bus=6.2):
    """Kuba běží za autobusem, veze Arnyho na skateboardu, za nimi máma a táta. tr = běžecký čas (v bullet-time stojí)."""
    y, d = yk(tr), VK * tr + 3
    hraj(K, beh(K, d, rovne(XK, YK0 + 3), **kuba), **{**tvar(t, "K", -.2, **STRACH), **obl})
    batoh_na_zada()
    ys = y + 1.30
    vibr = .004 * sin(tr, 47)
    skate(T(XK + .05, ys, vibr) @ R4(2 * sin(tr, 5)), d)
    arny(t, (XK + .05, ys + .03, .09 + vibr), 3 * sin(tr, 5), **{**dict(Privrene=.55, usi=24, ocas=(-18, 0), mavni=(7, tr * 9), hl=(0, 0, 3 * sin(tr, 5))), **arn})
    popruh((XK + .05, ys - .27, .075 + vibr), K.M @ K.bod("chest", (.03, .20, .60)), .03)
    if mama_kw is not None:
        f = mama_kw if callable(mama_kw) else (lambda x: mama_kw)
        mama(lambda x: beh(M, VK * x + 3, rovne(XM, YK0 + 3 + 2.15), **f(x)), tr, **tvar(t, None, -.5, **ZLOST, Udiv=.75))
    if tata:
        hraj(J, beh(J, d, rovne(XJ, YK0 + 3 + 3.9), **HRNEK), **tvar(t, None, -.1, OboNahoru=.7, Udiv=.35))
        hrnek_v_ruce(tr)
    if bus:
        yb = y - bus - 4.3 - .9 * tr - .35 * tr * tr
        M_ = BUS.poza(-1.75, yb, 0, -yb, t=tr, naklon=.4 * sin(tr, 3), klop=-.4)
        hraj(P, ridi(tr), M_)
        vzadu(t, M_)
        return M_


HRNEK = dict(R=(-.20, -.34, 1.22), Rd=(.35, -.9, .1), Rp=(1, .3, 0), Rpole=(-.8, .3, -.5))


def hrnek_v_ruce(t, strika=1., pantofel=False):
    """Táta drží hrnek za pravou rukou; při běhu káva šplouchá."""
    p = ruka(J, "R") + V((.0, 0, -.045))
    X = T(p) @ R4(5 * sin(t, 13), "X") @ R4(6 * sin(t, 9), "Y")
    dej("hrnek", X)
    B, R_ = [], []
    for i in range(int(14 * strika)):                          # kapky: vyletí při každém kroku a padají
        u = (t * 1.9 + i * .381) % 1
        a = i * 2.4
        B.append(p + V((.05 * math.cos(a) * (1 + 2.6 * u), .10 * u * math.sin(a) + .5 * u, .10 + .85 * u - 1.75 * u * u)))
        R_.append(.013 * (1 - .4 * u))
    KAPKY.set([tuple(b) for b in B], R_)


def a1(t):
    """Studený start: autobus ujíždí do svítání, Kuba za ním."""
    y, ohl = yk(t), w(t, .90, 1e9, .20)
    uklid(kolem=(-2, y - 2, 0), mlha=66)
    M_ = honicka(t, t, dict(R=(-.12, -.42, .93), Rd=(0, -1, .1), Rp=(0, 0, -1), twist=34 * ohl, hlava=(66 * ohl, -10)), dict(Usmev=-.3), None, False, dict(krk=(20 * ohl, 0, 0)))
    AUTA["e46"].poza(1.75, -8.4 + 11 * t, 180, 11 * t, t=t, hlava=-30 * w(t, .3))
    kamera((-1.25 + .05 * t, y + 2.25, .82 + .02 * sin(t, 17)), (-1.92, y - 3, 1.16), 60, 1.2 * sin(t, 3), .02, t)
    vypln((-.9, y + 1.9, 1.6), (XK, y, .8), 16)
    dech(t, usta_bod(K), (0, .3, .1), 1.0)
    return dict(bez=mimo_vuz(M_))


def a2(t):
    """Obličej, za ním máma v županu mává pantoflí a hodí ji."""
    s, y = od("a2", t), yk(t)
    uklid(kolem=(-2, y + 2, 0), mlha=66)
    h0 = Z["a2"][0] + 1.42                                      # hod

    def zena(x):
        n = k(x, (h0 - .7, 0.), (h0 - .22, 1.), (h0, 0., "i"))
        z = k(x, (h0 - .22, 0.), (h0 + .06, 1.), (h0 + .5, .5))
        return dict(R=smer(smer((-.30, -.10, 1.72), (-.26, .20, 1.86), n), (-.10, -.55, 1.45), z), Rd=smer((0, -.2, 1), (0, -1, -.2), z), Rpole=(-.9, .2, -.3), L=(.24, -.42, 1.28), Ld=(0, -1, .3), twist=float(-20 * n + 24 * z))
    honicka(t, t, dict(hlava=(-8 + 10 * w(s, .5, 1.1), -10)), dict(Usmev=-.35), zena, bus=0)
    if t < h0:
        dej("pantofel", T(ruka(M, "R") + V((0, 0, .06))) @ R4(-60, "X"))
    else:
        a, b = V((XM - .10, yk(h0) + 2.15 - .55, 1.50)), V((-1.63, yk(Z["a2"][1]) + .55, 1.22))
        dej("pantofel", T(oblouk(t, h0, Z["a2"][1], a, b)) @ R4(500 * (t - h0), "X"))
    kamera((-1.42, y - 1.75, .96 + .015 * sin(t, 19)), (-1.66, y + 1.2, 1.10), 57, 1.5 * sin(t, 2.6), .02, t)
    vypln((-1.3, y - 1.7, 1.7), (XK, y, 1.0), 13)
    dech(t, usta_bod(K), (0, .9, .2), .9), dech(t, usta_bod(M), (0, .9, .2), 1.1, .4, 1.3)


def a3(t):
    """Arny se veze."""
    y = yk(t) + 1.30
    uklid(kolem=(-2, y + 2, 0), mlha=66)
    honicka(t, t, {}, {}, dict(R=(-.12, -.50, 1.42), L=(.26, -.40, 1.24)), arn=dict(krk=(k(t, (S(1) - .1, 0.), (S(1) + .15, 14.)), 2, 0), Usmev=.5), bus=0)
    kamera((-1.36, y - 1.02, .47 + .006 * sin(t, 40)), (-1.84, y + .15, .40), 47, 2 * sin(t, 2.2), .008, t)
    vypln((-1.2, y - 1.0, 1.0), (XK, y, .4), 7, size=.8)


def a4(t):
    """Čas stojí: vločky, pantofle i káva visí ve vzduchu, kamera Kubu obkrouží."""
    s, tr = od("a4", t), Z["a2"][1] + .06
    a = rad(k(s, (0, -38.), (1.72, 40., "s")))
    y = yk(tr)
    uklid(kolem=(-2, y + 1.5, 0), mlha=66)
    honicka(t, tr, dict(hlava=(math.degrees(a) * .92 + 4 * sin(s, 4), 2), twist=math.degrees(a) * .25, tilt=8 * w(s, .5), pest=(70, 20 * w(s, 1.2) + 50 * (1 - w(s, 1.2)))),
            dict(Usmev=.1, OboNahoru=.9), dict(R=(-.10, -.55, 1.45), Rd=(0, -1, -.2), L=(.26, -.40, 1.24), twist=22), bus=0)
    dej("pantofel", T(-1.60, y + .46, 1.30) @ R4(-150, "X") @ R4(14, "Y"))
    c = V((XK + 1.95 * math.sin(a), y - 1.95 * math.cos(a), 1.02 + .12 * math.sin(a)))
    kamera(c, (XK + .12 * math.sin(a), y + .30, 1.02), 52)
    vypln(c + V((.3, 0, .8)), (XK, y, 1.0), 14)
    return dict(sneh=tr, vel=1.25)


# ============================================================================ převíjení: obrazy pozpátku, čtyřikrát rychleji
ZPET = (("d2", .75), ("d1", .8), ("c3", .8), ("c1", .85), ("b5", .75), ("b2", .85))


def a5(t):
    a, b = Z["a5"]
    u = (t - a) / (b - a) * len(ZPET)
    n, kde = ZPET[min(int(u), len(ZPET) - 1)]
    p, q = Z[n]
    t2 = p + (q - p) * kde - (u - int(u)) * min(1.0, (q - p) * .7)
    return {**dict(t=t2), **(globals()[n](t2) or {})}


# ============================================================================ brzo ráno na zastávce
def deda_na_lavicce(t, **kw):
    hraj(DE, sedne(DE, -5.30, .78, 90, .62, .13, **{**dict(hlava=(6 * sin(t, .9), 4)), **kw}), **tvar(t + .5, None, .2))


def b1(t):
    """Zívání pod zářivkou; Octavia mihne kolem, zprava přijíždějí světla."""
    s = od("b1", t)
    uklid(kolem=(-4, 1, 0))
    if s < .7:
        AUTA["octavia1"].poza(-1.75, .9 - 15 * s, 0, 15 * s, t=t, hlava=-20)
    yb = 4.55 + k(s, (0, 6.), (1.25, 0., "O"))
    M_ = BUS.poza(XS, yb, 0, -yb, t=t, klop=.5)
    hraj(P, ridi(t), M_, **pepa_tvar(t))
    z = 1 - k(s, (.30, 0.), (.62, 1.))                         # zívá, pak ho oslní světla
    hraj(K, stuj(K, -4.40, -.18, 78, .13, R=smer((-.20, -.05, .53), (-.05, -.20, .96), z), Rd=(.7, -.2, .7), Rpole=(-.8, 0, -.5), hlava=(34 * (1 - z), -14 * z), bend=-6 * z + 4, tilt=6 * z),
         **tvar(t, None, .2 * (1 - z), Udiv=1.15 * z, Mrk=z, OboNahoru=.7 * z))
    arny(t, (-4.30, .42, .13), 84, krk=(30 * (1 - z), 0, 0), Privrene=.75, Zornice=.4)
    deda_na_lavicce(t)
    kamera((.15 - .25 * s, -.75 + .1 * s, 1.18), (-4.8, .26, 1.12), 42, 0, .01, t)
    vypln((-1.7, -1.6, 1.9), (-4.4, 0, 1), 26 + 60 * (1 - z), "#FFE2B4")
    if s > .5:
        dech(t, usta_bod(K), (1, 0, .3), 1.6)
    return dict(bez=mimo_vuz(M_))


def b2(t):
    """Dveře se složí, z autobusu vyjde teplé světlo, Pepa zdraví."""
    s = od("b2", t)
    uklid(kolem=(-4, -2, 0))
    M_ = BUS.poza(XS, 0, 0, 0, t=t, dvere=k(s, (-.1, 0.), (.38, 1.)), kour="stoji")
    hraj(P, {**ridi(t), **dict(hlava=(-58, -4), twist=-14, R=(.28, -3.20, 1.96 + .03 * sin(t, 9)), Rd=(-.3 + .35 * sin(t, 9), -.2, 1), Rp=(-1, -.4, 0), Rpole=(-.6, .5, -.5), pest=(58, 6))}, M_, **pepa_tvar(t, 1.))
    d = k(s, (0, .1), (1.55, 2.55, "l"))
    draha = trasa(((-4.45, -1.35), (-4.32, -2.3), (-3.75, -3.12), (-2.95, -3.2), (-2.35, -3.2)))
    kv = lambda x, y: .13 if x < XS - 1.22 else .36 if x < XS - .92 else .61 if x < XS - .64 else .85
    hraj(K, jde(K, d, draha, kv, lambda x, y: float(np.interp(x, (-3.7, -2.65), (.13, .80))), hlava=(-12, 0)), **tvar(t, None, .5))
    u = k(s, (.12, 0.), (.52, 1., "l"))
    a, b = V((-4.05, -2.2, .13)), V((-2.45, -3.32, .85))
    p = oblouk(min(max(s, .12), .52), .12, .52, a, b) if s < .52 else b
    arny(t, tuple(p), 60 if s < .52 else 60 + 100 * k(s, (.6, 0.), (.9, 1.)), akce=("Walk", 6 + 8 * u), Zornice=.6, ocas=(-24, 0), krk=(0, -8, 0))
    kamera((-5.62 + .35 * s, -4.95 + .1 * s, 1.62), (-2.3, -2.95, 1.66), 47, 0, .01, t)
    vypln((XS - .2, -3.2, 2.35), (-4.4, -3, .8), 34, "#FFC98A", .7)
    return dict(bez=mimo_vuz(M_))


KUBA_S = (.955, RADA(3.42) - .13)                               # Kubovo sedadlo
ARNY_S = (.525, RADA(3.42) - .17)


def uvnitr(t, M_):
    """Rozsvícený vnitřek autobusu: měkké světlo ze zářivek."""
    vypln(M_ @ V((.0, -1.9, 2.55)), M_ @ V((.6, -.6, 1.6)), 20, "#FFF0D8", 1.1)


def b3(t):
    """Došlo mu to: sáhne si na záda a svět se mu protáhne."""
    s = od("b3", t)
    uklid(kolem=(3, 2, 0))
    M_ = BUS.poza(XS, 0, 0, 0, t=t, kour="stoji")
    sah, des = k(t, (T_DOSLO + .5, 0.), (T_DOSLO + .85, 1.)), k(t, (T_BATOH - .10, 0.), (T_BATOH + .08, 1., "o"))
    trida(t, M_, hlava=lambda i: (float(-20 * des * (1 if i in (0, 1) else -.6)), 0))
    maka = .03 * sin(t, 13) * sah * (1 - des)
    hraj(K, sedi_bus(K, *KUBA_S, 0, hlava=(float(k(t, (T_DOSLO + .1, 30.), (T_DOSLO + .5, 0.), (T_DOSLO + 1.1, -26.), (T_DOSLO + 1.7, 24.), (T_BATOH - .1, 0.))), 0), twist=10 * sah * sin(t, 4) * (1 - des), pitch=-6 + 8 * des, bend=12 - 8 * des,
                       R=smer(smer((-.14, -.20, .15), (-.20 + maka, .10, .42), sah), (-.13, -.13, .52), des), Rd=smer(smer((.2, -1, -.2), (.6, .8, .1), sah), (.1, -.1, 1), des), Rp=smer((0, 0, -1), (1, 0, 0), des), Rpole=(-.9, .2, -.2),
                       L=smer(smer((.14, -.20, .15), (.19 - maka, .08, .40), sah), (.13, -.13, .52), des), Ld=smer(smer((-.2, -1, -.2), (-.6, .8, .1), sah), (-.1, -.1, 1), des), Lp=smer((0, 0, -1), (-1, 0, 0), des), Lpole=(.9, .2, -.2)), M_,
         **{**tvar(t, "K" if t > T_BATOH - .5 else None, .4 * (1 - sah) - .35 * des, OboNahoru=max(.2, .5 * sah, 1.1 * des)), **(dict(Udiv=.35 + .75 * usta(t, "K")) if des > .3 else {})})
    hrbe(t, M_, (*ARNY_S, SEDAK), 8, hl=(16 * sah, 0, 0), Zornice=.5, Privrene=.5)
    AUTA["superb3"].poza(1.75, -9 + 9.5 * (t - 12.0), 180, 9 * t, t=t)
    e = k(t, (T_BATOH - .14, 0.), (T_BATOH + .42, 1., "s"))      # přiblížení a rozšíření zároveň
    p = V((.12 + .05 * s, -2.42 + .10 * s, 2.02)).lerp(V((.80, -1.74, 1.93)), e)
    kamera(M_ @ p, M_ @ V((.78, -.95, 1.80)).lerp(V((.95, -1.01, 1.85)), e), 50 + 28 * e, 0, .006, t)
    uvnitr(t, M_)
    return dict(bez=mimo_vuz(M_))


def b4(t):
    """Arny: batůžek má, skateboard ne."""
    s = od("b4", t)
    uklid(kolem=(3, 2, 0))
    M_ = BUS.poza(XS, 0, 0, 0, t=t, kour="stoji")
    trida(t, M_, hlava=lambda i: (8 * sin(t, 1.1, i), 0))
    hraj(K, sedi_bus(K, *KUBA_S, 0, hlava=(-28, 6), R=(-.13, -.13, .52), Rd=(.1, -.1, 1), Rp=(1, 0, 0), L=(.13, -.13, .52), Ld=(-.1, -.1, 1), Lp=(-1, 0, 0), Lpole=(.9, .2, -.2), Rpole=(-.9, .2, -.2)), M_, **tvar(t, None, -.4, OboNahoru=1., Udiv=.4))
    hrbe(t, M_, (*ARNY_S, SEDAK), 4, hl=(float(k(t, (S(4) - .15, 22.), (S(4) + .15, -6.), (E(4) - .25, -6.), (E(4) + .05, 10.))), float(k(t, (E(4) - .3, 0.), (E(4), 10.))), 0), Zornice=.55, Privrene=.42, usi=float(k(t, (E(4) - .3, 0.), (E(4), 30.))))
    kamera(M_ @ V((.16 + .04 * s, -2.02 + .10 * s, 1.80)), M_ @ V((.62, -.95, 1.70)), 40, 0, .004, t)
    uvnitr(t, M_)
    return dict(bez=mimo_vuz(M_))


DOMU = trasa(((-4.35, -3.0), (-4.75, -2.3), (-4.62, .5), (-4.7, 6)))


def b5(t):
    """Vyskočí z autobusu; Pepa ještě krouží prstem, že se jen otočí – ale Kuba už je pryč."""
    s = od("b5", t)
    uklid(kolem=(-4, -2, 0))
    M_ = BUS.poza(XS, 0, 0, 0, t=t, dvere=1., kour="stoji")
    a = s * 7.5
    q = w(s, .55)
    kr = V((.24 + .09 * math.cos(a), -3.20 + .03 * math.sin(a), 2.02 + .09 * math.sin(a)))
    hraj(P, {**ridi(t), **dict(hlava=(-52 + 6 * sin(s, 3), 2), twist=-14, R=tuple(V((.40, -3.45, 1.70)).lerp(kr, q)), Rd=(-.2, -.25, 1), Rp=(-.6, -.8, 0), Rpole=(-.6, .5, -.5), pest=(58, 30))}, M_, **pepa_tvar(t, .5, prekvapeni=.5 * w(s, .7)))
    if s < .62:
        hraj(K, skok(K, s, .10, .56, (-2.55, -3.20, .85), (-4.35, -3.0, .13), -84, L=(.30, -.10, .86), R=(-.30, -.10, .86), Ld=(.7, -.3, .6), Rd=(-.7, -.3, .6)), **tvar(t, "K", .5))
    else:
        hraj(K, beh(K, 4.6 * (s - .62), DOMU, .95, .13), **tvar(t, "K", .5))
    if s < 1.02:
        p = oblouk(min(max(s, .42), .92), .42, .92, (-2.5, -3.2, .85), (-4.5, -3.3, .13))
        arny(t, tuple(p), -80, akce=("Walk", 6 + 12 * k(s, (.42, 0.), (.92, 1., "l"))), Zornice=.7, ocas=(-26, 0), pitch=-10 * math.sin(math.pi * min(1, max(0, (s - .42) / .5))))
    else:
        x, y, yaw = DOMU(4.9 * (s - 1.02))
        arny(t, (x, y, .13), yaw, akce=("Walk", 1 + (t * 62) % 24), ocas=(-24, 0), usi=14)
    kamera((-5.55, -4.75 - .15 * s, .98 + .12 * s), (-2.55, -2.95 + .5 * k(s, (.6, 0.), (1.3, 1.)), 1.42), 60, -4 + 3 * s, .012, t)
    vypln((XS - .2, -3.2, 2.35), (-4.4, -3, .8), 34, "#FFC98A", .7)
    return dict(bez=mimo_vuz(M_))


# ============================================================================ předsíň
Vh = lambda *p: V((XH + p[0], YH + p[1], p[2]))
HAZI = (("tricko", -.42, (-.55, -3.1, .10), (420, 80, 60)), ("trenky", -.16, (.62, -2.7, .08), (520, 60, 200)), ("mic", .14, (-.35, -5.4, 1.2), (400, 100, 0)), ("sala", .50, (.95, -3.3, .05), (300, 200, 90)), ("holinka", .84, (-.95, -2.9, .06), (500, 90, 60)),
        ("mikina", 1.20, (.35, -5.6, 1.5), (460, 60, 100)), ("kulich", 1.52, (1.2, -2.4, .05), (380, 40, 120)), ("pantofel", 1.84, None, (560, 40, 0)))


def batoh_na_hlave():
    dej("batoh", na_kost(None, K, "head", (0, .10, 1.235), R4(-90, "X") @ T(0, -.06, -.16)))


def c1(t):
    """Ze skříně lítají věci, pantofle přistane tátovi v kafi."""
    s, t0 = od("c1", t), S(6)
    uklid("predsin")
    x = t - t0
    hod = max(w(x, h - .20, h, .16, .16) for _, h, *_ in HAZI)
    str_ = 1 if int(x * 3) % 2 else -1
    hraj(K, stuj(K, XH - .02 + .05 * sin(t, 6), YH - .98, 180, 0, pitch=30 - 12 * hod, bend=26 - 14 * hod, twist=16 * hod * str_, boky=(0, .10, -.03 + .02 * abs(sin(t, 9))), hlava=(14 * sin(t, 7), 0),
                 L=smer((.10, -.46, .74), (.20, -.02, 1.02), hod if str_ > 0 else 0), R=smer((-.10, -.46, .70), (-.20, -.02, 1.02), hod if str_ < 0 else 0), Ld=(0, -1, -.1), Rd=(0, -1, -.1), Lpole=(.8, .4, -.3), Rpole=(-.8, .4, -.3)), **tvar(t, "K", 0))
    batoh_na_hlave()
    hr = Vh(-.93, -1.62, 1.235)                                # hrnek u táty
    for jm, h, cil, ot in HAZI:
        a = Vh(.12 if ot[1] > 70 else -.12, -.80, 1.15)
        if jm == "pantofel":
            zuch = t0 + h + .62
            if t0 + h <= t < zuch:
                dej(jm, T(oblouk(t, t0 + h, zuch, a, hr + V((0, 0, .10)))) @ R4(560 * (t - t0 - h), "X"))
            elif t >= zuch:
                dej(jm, T(hr + V((0, .0, .085 + .012 * dozniva(t, zuch)))) @ R4(158 + 10 * dozniva(t, zuch), "X"))
        else:
            letici(t, t0 + h, t0 + h + (.62 if cil[2] < .5 else .5), a, Vh(*cil), ot, jm)
    zuch = t0 + 1.84 + .62
    lek = w(t, zuch, 1e9, .10)
    hraj(J, stuj(J, XH - 1.16, YH - 1.55, 34, 0, L=(.30, -.06, .98), hlava=(float(k(x, (.0, -30.), (.7, -46.), (1.6, -36.), (2.4, -10.))) * (1 - lek) - 8 * lek, 2 + 20 * lek), R=(.02, -.34, 1.20), Rd=(.9, -.5, .1), Rp=(.2, -.9, 0), Rpole=(-.8, .3, -.5)),
         **tvar(t, None, .1, OboNahoru=.35 + .8 * lek, Udiv=.8 * lek, Mrk=max(.25 * (1 - lek), mrkani(t, 1.4))))
    dej("hrnek", T(hr))
    if t > zuch:
        u = t - zuch
        KAPKY.set([tuple(hr + V((math.cos(i * 2.4) * .55 * u * (1 + .3 * (i % 3)), math.sin(i * 2.4) * .5 * u, .10 + (1.5 + .22 * (i % 4)) * u - 4.9 * u * u))) for i in range(18)], [.013 - .003 * (i % 3) for i in range(18)])
    mama(lambda x_: stuj(M, XH + 1.28, YH - 1.35, -28, 0, hlava=(float(k(x_ - t0, (0, 20.), (.6, 34.), (1.6, 26.), (2.5, 40.))), 4), L=(.10, -.24, 1.16), Ld=(-.9, -.2, .1), R=(-.10, -.26, 1.12), Rd=(.9, -.2, .1), Lpole=(.8, .3, -.5), Rpole=(-.8, .3, -.5)), t, **tvar(t, None, -.3, Soustredeni=.5, OboNahoru=.4))
    arny(t, tuple(Vh(.62, -1.9, 0)), 150, krk=(float(20 * sin(x, 6)), float(-18 * hod), 0), Zornice=.8, mavni=(12, t * 5))
    kamera(Vh(.10 - .05 * s, -4.75 + .28 * s, 1.30), Vh(-.03, 0, 1.12), 52, 1.2 * sin(t, 2), .008, t)


def c2(t):
    """„Máš ho na hlavě.“"""
    s = od("c2", t)
    uklid("predsin")
    ui = k(t, (E(7) - .28, 0.), (E(7) - .05, 1.))              # došlo mu to
    ru = k(t, (E(7) + .02, 0.), (E(7) + .30, 1.))
    hraj(K, stuj(K, XH - .17, YH - 1.55, float(k(s, (0, 26.), (.28, 4.))), 0, hlava=(float(k(s, (0, -20.), (.3, 0.), (S(7) - Z["c2"][0], 0.), (S(7) - Z["c2"][0] + .22, 34.), (E(7) - Z["c2"][0] - .3, 30.), (E(7) - Z["c2"][0], 0.))), 0), ramena=12 * (1 - ui),
                 L=smer((.30, -.14, .66), (.13, -.02, 1.24), ru), R=smer((-.30, -.14, .66), (-.13, -.02, 1.24), ru), Ld=smer((.8, -.5, .3), (-.2, .2, 1), ru), Rd=smer((-.8, -.5, .3), (.2, .2, 1), ru), Lp=smer((0, 0, 1), (-1, 0, 0), ru), Rp=smer((0, 0, 1), (1, 0, 0), ru), Lpole=(.9, .1, -.2), Rpole=(-.9, .1, -.2), pest=(10, 10)),
         **tvar(t, None, -.4 + .9 * ru, OboNahoru=.7 + .5 * ui, Udiv=.45 * ui * (1 - ru), Smutek=.7 * (1 - ui)))
    batoh_na_hlave()
    arny(t, tuple(Vh(.40, -.92, .565)), float(k(t, (S(7) - .1, -4.), (S(7) + .2, -26.))), Privrene=.5, Zornice=.5, krk=(float(k(t, (S(7), 0.), (S(7) + .2, -10.), (E(7), -10.), (E(7) + .25, 14.))), 0, 0))
    for jm, h, cil, ot in HAZI[:5:2]:
        letici(9e9, 0, .6, Vh(0, 0, 1), Vh(*cil), ot, jm)
    kamera(Vh(.16, -3.62 + .16 * s, 1.16), Vh(.08, -1.4, 1.06), 39, 0, .006, t)
    vypln(Vh(-.5, -3.2, 1.9), Vh(0, -1.4, 1), 20)


# ============================================================================ ven z domu a honička podruhé
K_SILNICI = trasa(((-9.6, YD - .03), (-8.0, YD), (-6.4, YD + .05), (-4.05, YD)))
prah = lambda x, y: .30 if x < XD + .66 else .18 if x < XD + .93 else .165 if XD + 1.15 < x < XD + 2.65 else vyska(x, y)
prah_telo = lambda x, y: float(np.interp(x, (XD + .3, XD + 1.3), (.30, .15)))


def c3(t):
    """Vyběhne z domu, u obrubníku ho zastaví E92."""
    s = od("c3", t)
    uklid(kolem=(-5, 9, 0))
    d = k(s, (-.1, 0.), (1.02, 5.35, "o"))
    brz = w(s, .92, 1.25, .12, .2)
    x, y, yaw = K_SILNICI(d)
    if s < 1.02:
        hraj(K, beh(K, d, K_SILNICI, 1.1, 0, teren=prah), **tvar(t, "K", .3))
    else:
        hraj(K, stuj(K, x, y, 90 - 40 * k(s, (1.25, 0.), (1.5, 1.)), .13, bend=-10 * brz + 6, pitch=-8 * brz, L=(.34, -.16, .80), R=(-.34, -.16, .80), Ld=(.8, -.3, .4), Rd=(-.8, -.3, .4), hlava=(float(k(s, (1.25, 0.), (1.5, -40.))), 0)), **tvar(t, "K", -.2, OboNahoru=1.))
    batoh_na_zada()
    ds = max(-1.0, d - 1.25)
    a, b, c = K_SILNICI(ds)
    zs = float(np.interp(a, (XD + .60, XD + .72, XD + .90, XD + 1.0, XD + 1.2), (.30, .18, .18, .165, .165))) if a < XD + 2.65 else vyska(a, b)
    skate(T(a, b, zs) @ R4(c), ds), arny(t, (a, b, zs + .09), c, usi=10, Zornice=.9, Privrene=.1, Udiv=.4)
    popruh(tuple(V((a, b, zs + .075)) + Rz(c) @ V((0, -.27, 0))), K.M @ K.bod("chest", (0, .20, .60)), .06)
    if s > .55:
        AUTA["e92"].poza(-1.75, 9.9 - 14 * (s - 1.14), 0, 14 * s, t=t, hlava=-20)
    kamera((1.30 - .5 * s, 11.7 - .3 * s, 1.32), (-6.4 + 1.6 * k(s, (.2, 0.), (1.1, 1.)), 9.95, 1.12), 45, 0, .012, t)
    vypln((-1.6, 11.5, 2.0), (-4.5, 9.9, .8), 34)
    dech(t, usta_bod(K), (.8, -.2, .2), 1.2)


def c4(t):
    """Autobus odjíždí ze zastávky."""
    s = od("c4", t)
    uklid(kolem=(-2, 4, 0))
    u = s + .55
    yb = -.95 * u * u
    M_ = BUS.poza(XS + .35 * k(s, (0, 0.), (1.8, 1., "s")), yb, float(k(s, (0, 0.), (.7, 3.2), (1.7, 0.))), -yb, t=t, klop=-.7, naklon=.5 * sin(t, 4))
    hraj(P, ridi(t, 14 * w(s, .1, .9, .3, .3)), M_), vzadu(t, M_)
    ot = w(s, .95, 1.75, .16, .16)                             # otočí se do kamery
    rz = k(s, (1.72, 0.), (2.0, 1.))
    hraj(K, stuj(K, -4.02, 9.9 - .25 * rz, 12 + 30 * ot, .13, bend=6 + 12 * rz, twist=34 * ot, hlava=(66 * ot - 6, -6 + 4 * ot), L=smer((.22, -.10, .60), (.16, -.40, .94), ot), Ld=smer((0, -.3, -1), (-.3, -1, .1), ot), R=(-.24, -.12, .62), pest=(8, 24)), **tvar(t, "K", -.35, **STRACH))
    batoh_na_zada()
    skate(T(-4.05, 11.2, .13), 0), arny(t, (-4.05, 11.23, .22), 0, krk=(30 * ot, 0, 0), Zornice=.7, Privrene=.3)
    popruh((-4.05, 10.93, .205), K.M @ K.bod("chest", (0, .20, .60)), .16)
    hraj(BA, jde(BA, .7 * s + 1, rovne(5.2, 3.2, 180), hlava=(40, 0)), **tvar(t, None, .3))
    dej("taska", T(5.36, 3.2 + .7 * s + .55, .13) @ R4(180) @ R4(24, "X"))
    kamera((-3.05 - .1 * s, 12.15 - .15 * s, 1.24), (-2.75, 4.5, 1.12), 53, 0, .014, t)
    vypln((-2.8, 11.9, 1.8), (-4.0, 9.9, 1), 15)
    dech(t, usta_bod(K), (.2, -.8, .2), 1.3)
    return dict(bez=mimo_vuz(M_))


def d1(t):
    """Běží po silnici; po chodníku ho v klidu předběhne sousedka."""
    s = od("d1", t)
    v, d = 3.6, 3.6 * s + 2
    y = 7.4 - 3.6 * s
    uklid(kolem=(-3, y, 0))
    mava = w(t, S(9) + .55, S(9) + 1.7)
    hraj(K, beh(K, d, rovne(-1.95, 9.4), R=(-.16 + .10 * sin(t, 11) * mava, -.36 + .10 * mava, .92 + .24 * mava), Rd=(0, -1 + mava, .1 + mava), Rp=(0, -1, 0)), **tvar(t, "K", -.3, **STRACH))
    batoh_na_zada()
    ys = y + 1.30
    skate(T(-1.9, ys, .004 * sin(t, 47)), d), arny(t, (-1.9, ys + .03, .09), 0, usi=20, Privrene=.45, mavni=(7, t * 9), krk=(float(24 * w(s, .7, 1.7)), 0, 0))
    popruh((-1.9, ys - .27, .075), K.M @ K.bod("chest", (.03, .20, .60)), .03)
    dj = 4.7 * s + 1.4
    hraj(BE, beh(BE, dj, rovne(-5.05, y + 3.6 * s + 1.25 + 1.4), 1.75, .13, .03, .5, hlava=(24 * w(s, .5, 1.5), -4)), **tvar(t, None, .8))
    kamera((1.25, y - 2.15, 1.02 + .012 * sin(t, 18)), (-2.35, y + .25, .92), 50, 1.4 * sin(t, 2.5), .02, t)
    vypln((.4, y - 1.8, 1.9), (-1.95, y, .9), 26)
    dech(t, usta_bod(K), (.1, .9, .2), .9)


def d2(t):
    """E60 brzdí a troubí, Kuba skočí do závěje, máma se postaví před auto jako dopravní policistka."""
    s = od("d2", t)
    uklid(kolem=(-2.5, -9, 0), mlha=50)
    ya = -6.75 + 3.6 * max(0, 1 - s / 1.0) ** 2
    M_ = AUTA["e60"].poza(-1.75, ya, 0, -ya, klop=2.0 * w(s, -1, .92, .1, .25) - .9 * w(s, 1.0, 1.15, .1, .3), t=t, kour="stoji", hlava=10 * sin(t, 9) * w(s, 1.9, 2.6))
    cil = (-4.08, -12.75, .20)
    if s < .60:
        if s < .10:
            hraj(K, beh(K, 3.6 * s + 1, rovne(-2.35, -10.6)), **tvar(t, "K", -.4, **STRACH, Udiv=.9))
        else:
            hraj(K, skok(K, s, .10, .58, (-2.35, -11.97, 0), cil, -30, 1.3, L=(.34, -.06, 1.02), R=(-.34, -.06, 1.02), Ld=(.4, 0, 1), Rd=(-.4, 0, 1)), **tvar(t, None, -.5, **STRACH, Udiv=1.1))
    else:
        hl = k(s, (.6, 0.), (.9, 1.))
        vin = k(s, (1.5, 0.), (2.1, 1.))                       # provinile sklopí hlavu
        q = skok(K, s, .10, .58, (-2.35, -11.97, 0), cil, -30 + 0 * hl)
        q.update(hlava=(float(100 * hl - 62 * vin), float(16 * vin)), twist=float(30 * hl - 14 * vin))
        b_, n_ = prostor(*cil[:2], -30, cil[2])
        q["yaw"] = -30 + 60 * hl
        for sd, sg in (("L", 1), ("R", -1)):
            q[sd] = tuple(V(q[sd]).lerp(V(b_(sg * .06 + .08, -.20, .56)), float(vin)))
        hraj(K, q, **tvar(t, None, -.3, OboNahoru=1.05, Smutek=.8 * vin, Udiv=.6 * (1 - hl)))
    batoh_na_zada()
    ys = -10.9 - 2.6 * k(s, (0, 0.), (1.5, 1., "o"))
    skate(T(-2.95, ys, 0) @ R4(-16 * k(s, (0, 0.), (1.5, 1.))), -ys), arny(t, (-2.95, ys + .03, .09), -16 * k(s, (0, 0.), (1.5, 1.)), Privrene=.3, Zornice=.7, krk=(float(k(s, (.9, 0.), (1.3, 50.))), 0, 0), hl=(float(k(s, (.9, 0.), (1.3, 40.))), 0, 0))
    CM = trasa(((-5.0, -5.2), (-4.9, -7.6), (-4.0, -9.75), (-2.62, -10.25)))
    tk = S(10) + .62                                            # „Na silnici se neběhá!“
    dm = lambda x: float(k(x - Z["d2"][0], (0, 0.), (1.18, CM.delka, "s")))

    def zena(x):
        sx = x - Z["d2"][0]
        zd = k(sx, (.98, 0.), (1.32, 1.))
        a = CM(dm(x))
        p = jde(M, dm(x), CM, rychle=1., L=(.26, -.30, 1.20), R=(-.26, -.30, 1.20))
        if zd <= 0:
            return p
        kyv = .055 * math.sin(max(0, x - tk) * 11) * w(x, tk, E(10), .2, .3)
        q = stuj(M, *a[:2], -28, vyska(*a[:2]) if a[0] < -3.6 else 0, hlava=(-18, 10), pitch=4, bend=8, twist=10, tilt=4 * sin(x, 5),
                 L=(.30, .46, 1.42), Ld=(.12, .25, 1), Lp=(.05, 1, 0), Lpole=(.9, .3, -.4), R=(-.20 + kyv, -.40, 1.40), Rd=(kyv * 6, -.35, 1), Rp=(1, -.2, 0), Rpole=(-.9, .2, -.4), pest=(4, 62))
        return {c: (tuple(np.array(p[c]) * (1 - zd) + np.array(q[c]) * zd) if isinstance(q[c], tuple) and p.get(c) is not None else q[c] if zd > .5 else p.get(c, q[c])) if isinstance(q[c], tuple) or not isinstance(q[c], (int, float)) else float(p.get(c, 0) * (1 - zd) + q[c] * zd) for c in q}
    mama(zena, t, **tvar(t, "M", -.5, **ZLOST))
    kamera((-2.72 + .1 * s, -16.0 + .25 * s, 1.22), (-2.98, -10.4, 1.16), 45, 0, .012, t)
    vypln((-2.6, -15.4, 2.2), (-3.2, -11.5, 1.1), 48)
    dech(t, usta_bod(M), (0, -.9, .2), 1.4, 0, 1.3), dech(t, usta_bod(K), (0, -.8, .2), 1.6, .5)


def d3(t):
    """Táta: „A mně stydne kafe!“"""
    s = od("d3", t)
    uklid(kolem=(-3, -8, 0), mlha=50)
    AUTA["e60"].poza(-1.75, -6.75, 0, 0, t=t, kour="stoji", hlava=-20)
    D3 = trasa(((-3.4, -4.2), (-3.75, -7.2), (-3.62, -9.3)))
    d = k(s, (-.9, 0.), (.75, D3.delka, "o"))
    st = k(s, (.45, 0.), (.85, 1.))
    x, y, yaw = D3(d)
    ru = smer((-.18, -.36, 1.26), (-.04, -.36, 1.38), st)
    p = jde(J, d, D3, lambda x, y: 0, rychle=.8, R=ru, Rd=(.6, -.8, .1), Rp=(.6, .6, 0), Rpole=(-.8, .2, -.5), hlava=(float(-8 * st), float(14 * w(t, S(11) + .8, E(11) + .1))), twist=float(8 * (1 - st) * sin(d, 4)))
    hraj(J, p, **tvar(t, "J", -.25, OboNahoru=.9, Mrk=max(mrkani(t, 1.4), .15)))
    hrnek_v_ruce(t, 1 - st)
    mama(lambda x_: stuj(M, -1.9, -9.65, -40, 0, L=(.30, .10, .96), R=(-.12, -.22, 1.12), Rd=(.9, 0, .1), hlava=(-30, 0)), t, **tvar(t, None, -.2, **ZLOST))
    kamera((-3.35, y - 1.85, 1.56), (-3.52, y, 1.56), 43, 0, .012, t)
    vypln((-3.0, y - 1.7, 2.2), (x, y, 1.5), 16)
    dech(t, usta_bod(J), (0, -.9, .2), 1.3, 0, 1.3)
    if s > .4:
        PAR_ = ruka(J, "R")
        for i in range(5):                                      # poslední pára z hrnku
            u = (t * .9 + i / 5) % 1
            OBL.append((PAR_ + V((.02 * sin(u, 9, i), 0, .06 + .24 * u)), .020 * math.sin(math.pi * u)))


# ============================================================================ otočka
OKRUH = rozvin(trasa(((-1.75, -30), (-1.75, -40), (-2.1, -45.5), (-4.6, -49.8), (-7.6, -53.4), (-8.7, -58), (-6.15, -64.15), (0, -66.7), (6.15, -64.15), (8.7, -58), (7.6, -53.4), (4.6, -49.8), (2.1, -45.5), (1.75, -40), (1.75, -30), (1.75, 20))))
D_VYJ = min((d for d in np.arange(30, OKRUH.delka, .1)), key=lambda d: abs(OKRUH(d)[1] + 45.5) + 9 * (OKRUH(d)[0] < 0))      # výjezd z kruhu


def objizdi(B_, d, t):
    x, y, yaw = OKRUH(d)
    r_ = (OKRUH(d + 2.2)[2] - OKRUH(d - 1.0)[2]) * .55
    return B_.poza(x, y, yaw, d, r_, naklon=.05 * r_, t=t)


def ceka(t):
    """Náš autobus čeká u vjezdu, blinkr bliká (Pepa pouští ostatní)."""
    return BUS.poza(-1.75, -41.6, 0, 0, t=t, kour="stoji", naklon=.12 * sin(t, 40))


def e1(t):
    """Jeřáb: od rodiny na silnici nahoru nad otočku."""
    s = od("e1", t)
    u = k(s, (.1, 0.), (3.55, 1., "s"))
    uklid(kolem=(0, -30, 0), mlha=60 + 90 * u, svetla=())
    M_ = ceka(t)
    hraj(P, {**ridi(t), **mavani(t)}, M_)
    for i, B_ in enumerate(BUSY):
        objizdi(B_, D_VYJ - 9.5 - 12.5 * i + 4.0 * s, t)
    AUTA["dodavka"].poza(1.75, -44 + 9 * (s - .55), 180, 9 * s, t=t, hlava=-15)
    hraj(K, stuj(K, -3.0, -14.9, 4, 0, hlava=(0, -4), L=(.12, -.22, .92), Ld=(-.3, -.2, 1), R=(-.24, -.05, .56)), **tvar(t, None, 0))
    batoh_na_zada()
    mama(lambda x: stuj(M, -2.35, -14.6, 10, 0, hlava=(-6, 0), L=(.26, .02, .92)), t, **tvar(t, None, 0))
    hraj(J, stuj(J, -3.75, -14.5, -4, 0, R=(-.18, -.30, 1.16), Rd=(.6, -.7, .1)), **tvar(t, None, 0))
    dej("hrnek", T(ruka(J, "R") + V((0, 0, -.045))))
    skate(T(-3.4, -14.2, 0), 0), arny(t, (-3.4, -14.17, .09), 0)
    kamera(V((-3.05, -12.2, 1.75)).lerp(V((5.2, -30.5, 11.5)), u) + V((0, 0, 2.2 * math.sin(math.pi * u))), V((-2.6, -30, 1.7)).lerp(V((-.4, -53.5, 0)), k(s, (0, 0.), (3.2, 1., "s"))), 55, 0, .02, t)
    return dict(D=34., vel=1.5, bez=mimo_vuz(M_))


def mavani(t):
    """Pepa ukazuje „jen jeďte“."""
    a = t * 6.5
    return dict(R=(.26 + .12 * math.cos(a), -3.36, 1.93 + .07 * math.sin(a)), Rd=(.55 * math.cos(a), -.35, 1), Rp=(.4, -.9, 0), Rpole=(-.6, .4, -.5), pest=(58, 6), hlava=(24, 0))


def e2(t):
    """Barevné autobusy vyjíždějí jeden po druhém, Pepa je pouští."""
    s = od("e2", t)
    uklid(kolem=(0, -44, 0), mlha=50, svetla=())
    M_ = ceka(t)
    hraj(P, {**ridi(t), **mavani(t)}, M_, **pepa_tvar(t, .9))
    trida(t, M_, (6, 4, 7))
    MM = [M_]
    for i, B_ in enumerate(BUSY):
        MM.append(objizdi(B_, D_VYJ + 3.5 - 12.0 * i + 8.2 * s, t))
    kamera((-.25, -52.3 + .3 * s, 1.75), (-.55, -44, 1.95), 50, 0, .012, t)
    vypln((-1.4, -50.5, 2.6), (-1.6, -45.5, 1.9), 60)
    return dict(bez=mimo_vuz(*MM))


# ============================================================================ trapas
YB = -21.5                                                      # kde autobus zastaví u Kuby (proti směru, řidič k němu)


def skupina(t, stin=0., kuba=None, obl={}):
    """Kuba, rodiče a Arny na kraji silnice koukají na autobus."""
    hraj(K, kuba or stuj(K, -3.75, -19.75, 62, .13 if vyska(-3.75, -19.75) < .2 else 0, hlava=(-10 * stin, 0), R=smer((-.24, -.05, .56), (-.05, -.26, 1.06), stin), Rd=smer((0, -.2, -1), (.9, -.2, .3), stin), Rpole=(-.9, 0, -.2)), **{**tvar(t, None, -.2, OboNahoru=.9, Mrk=max(.45 * stin, mrkani(t))), **obl})
    batoh_na_zada()
    mama(lambda x: stuj(M, -4.75, -18.9, 56, vyska(-4.75, -18.9), L=(.24, .16, .98), Ld=(-.6, .6, -.4), R=smer((-.28, -.05, .92), (-.02, -.34, 1.66), stin), Rd=smer((0, -.2, -1), (.9, -.2, .3), stin), Rpole=(-.9, 0, -.2)), t, **tvar(t, None, .1, OboNahoru=.7, Mrk=max(.45 * stin, mrkani(t, .9))))
    hraj(J, stuj(J, -5.0, -20.1, 78, vyska(-5.0, -20.1), R=(-.14, -.34, 1.18), Rd=(.8, -.6, .1), Rp=(.4, .8, 0), Rpole=(-.8, .3, -.5), L=smer((.28, -.05, .96), (.02, -.34, 1.72), stin), Ld=smer((0, -.2, -1), (-.9, -.2, .3), stin), Lpole=(.9, 0, -.2)), **tvar(t, None, .1, OboNahoru=.7, Mrk=max(.45 * stin, mrkani(t, 1.4))))
    dej("hrnek", T(ruka(J, "R") + V((0, 0, -.045))))


def e3(t):
    """Světlomety z mlhy oslní celou rodinu."""
    s = od("e3", t)
    uklid(kolem=(-3, -18, 0), mlha=34, svetla=())
    yb = -36 + 9.5 * s
    M_ = BUS.poza(1.75, yb, 180, yb, t=t)
    hraj(P, ridi(t), M_)
    c = w(s, .10, 1e9, .22)
    skupina(t, c, obl=dict(Udiv=.3))
    skate(T(-3.0, -19.0, 0) @ R4(40), 0), arny(t, (-3.0, -18.97, .09), 40, Privrene=.8 * c, Zornice=.2)
    kamera((.55, -14.9, 1.30), (-3.9, -19.6, 1.10), 52, 0, .01, t)
    vypln((1.0, -25 + 3 * s, 1.3), (-4, -19.5, 1.0), 60 + 620 * c, "#FFE9C4", .8)
    return dict(bez=mimo_vuz(M_))


def e4(t):
    """Pepa z okénka do mikrofonu, prstem krouží: jen se otáčím."""
    s = od("e4", t)
    uklid(kolem=(0, -18, 0), mlha=50, svetla=())
    yb = YB - .9 * max(0, 1 - s / .5) ** 2
    M_ = BUS.poza(1.75, yb, 180, yb, t=t, kour="stoji")
    a = (t - S(13)) * 9
    kr = w(t, S(13) + .85, E(13) + .1)
    hraj(P, {**ridi(t), **dict(yaw=14, twist=26, hlava=(38 + 3 * sin(t, 3), 6), R=(.56, -3.24, 1.90), Rd=(.3, .1, 1), Rp=(-.3, .9, 0), Rpole=(-.6, .1, -.7), pest=(24, 66),
                              L=tuple(V((.86, -3.42, 1.72)).lerp(V((.98 + .05 * math.cos(a), -3.12 + .06 * math.cos(a), 2.02 + .07 * math.sin(a))), kr)), Ld=(.1, -.1, 1), Lp=(.9, -.3, 0), Lpole=(.7, .3, -.6))}, M_, **pepa_tvar(t, .8))
    dej("mikrofon", T(ruka(P, "R") + (M_.to_3x3() @ V((.015, .02, .055)))))
    trida(t, M_, (6, 7, 4), hlava=lambda i: (70, 0))
    kamera((-1.75 + .12 * s, -17.35, 1.72), (1.15, -18.55, 1.98), 36, 0, .008, t)
    vypln((-1.2, -17.6, 2.7), (1.1, -18.5, 1.95), 30)
    return dict(bez=mimo_vuz(M_))


def f1(t):
    """Ve všech oknech se lepí celá třída."""
    s = od("f1", t)
    uklid(kolem=(0, -20, 0), mlha=50, svetla=())
    M_ = BUS.poza(1.75, YB, 180, YB, t=t, kour="stoji")
    hraj(P, {**ridi(t), **dict(hlava=(66, 0))}, M_)
    for i, s_ in zip((6, 2, 1, 4, 3, 0, 5, 7), (2.36, 3.20, 3.78, 4.62, 5.10, 5.72, 6.30, 7.08)):
        q = DETI[i]
        hraj(q, u_okna(q, .87, RADA(s_), 90, 1.50 + .03 * (i % 3), tilt=9 * sin(t, 2.2, i * 2), boky=(0, 0, .015 * abs(sin(t, 7, i))), **(dict(R=(-.17 + .05 * sin(t, 13), -.17, .42), Rd=(.4 * sin(t, 13), -.1, 1)) if i in (3, 4) else {})), M_, **tvar(t + i, None, (1.1, .2, .9)[i % 3], OboNahoru=(.4, 1.1, .8)[i % 3], Udiv=(.1, .75, .3)[i % 3]))
    AUTA["octavia2"].poza(-1.75, -15.5 - 9.5 * (s - .15), 0, 9.5 * s, t=t, hlava=30)
    y = k(s, (0, -19.35), (1.16, -21.6, "s"))
    kamera((-4.35, y + .35, 1.98), (.5, y, 1.90), 33, 0, .008, t)
    vypln((-1.6, y + .3, 2.9), (.6, y, 1.95), 46, size=1.6)
    return dict(bez=mimo_vuz(M_))


def f2(t):
    """Kachničky. „Ehm… ahoj.“"""
    s = od("f2", t)
    uklid(kolem=(-3, -18, 0), mlha=50, svetla=())
    mav = w(t, slovo(14, 1) - .05, E(14) + .2)
    dolu = k(s, (0, 0.), (.22, 1.), (slovo(14, 1) - Z["f2"][0] - .05, 1.), (slovo(14, 1) - Z["f2"][0] + .15, 0.))
    z = vyska(-3.75, -19.75)
    kuba = stuj(K, -3.75, -19.75, 84, z, hlava=(0, float(30 * dolu)), bend=float(8 + 12 * dolu), side=2 * sin(t, 2), ramena=14, L=smer((.12, -.16, .55), (.10, -.18, .50), dolu), Ld=(-.6, -.5, -.6), R=smer((-.06, -.18, .52), (-.24, -.14, .88), mav), Rd=smer((.6, -.5, -.6), (.25 * sin(t, 15), -.15, 1), mav), Rp=smer((0, .5, -.5), (0, -1, 0), mav), Rpole=(-.9, 0, -.5), pest=(24, 8))
    kuba["fL"], kuba["fR"] = (*tel(-3.75, -19.75, 84, (.065, 0, .069 + z)), 84 - 16, 0), (*tel(-3.75, -19.75, 84, (-.065, 0, .069 + z)), 84 + 16, 0)      # špičky k sobě
    skupina(t, 0, kuba, dict(**tvar(t, "K", .25 * mav - .1, OboNahoru=1.1, Smutek=.7, PohledL=0)))
    skate(T(-3.0, -19.0, 0) @ R4(40), 0), arny(t, (-3.0, -18.97, .09), 30, Privrene=.45, krk=(-30, 0, 0))
    u = k(s, (0, 0.), (.95, 1., "s"))
    kamera(V((-.75, -20.35, .62)).lerp(V((-1.35, -20.25, 1.12)), u), V((-3.75, -19.75, .34 + z)).lerp(V((-3.8, -19.72, .90 + z)), u), 40, 0, .008, t)
    vypln((-.8, -21.4, 2.5), (-3.8, -19.8, .8), 62)
    dech(t, usta_bod(K), (.9, 0, .2), 1.7)


def f3(t):
    """Arny: „Trapas.“"""
    s = od("f3", t)
    uklid(kolem=(-3, -18, 0), mlha=50, svetla=())
    z = vyska(-3.75, -19.75)
    hraj(K, stuj(K, -3.75, -19.75, 84, z), **tvar(t, None, .1))
    batoh_na_zada()
    pl = w(t, S(15) + .12, 1e9, .2)
    skate(T(-3.02, -19.32, 0) @ R4(62), 0)
    arny(t, (-3.05, -19.33, .09), 62, krk=(float(k(t, (S(15) - .1, -26.), (S(15) + .15, 0.))), float(16 * pl), 0), hl=(0, float(14 * pl), 0), Mrk=max(pl, 0), Usmev=-.2, tlapky={"P.L": (.035, -.115 - .02 * pl, .03 + .30 * pl, -70 * pl)}, usi=26 * pl)
    kamera((-1.72, -20.05, .55), (-3.15, -19.38, .42), 38, 0, .005, t)
    vypln((-1.4, -20.4, 1.5), (-3.0, -19.3, .4), 16, size=.9)


# ============================================================================ ponaučení
BATOH_L = T(-5.17, .02, .625) @ R4(66) @ R4(-10, "X")          # batoh na lavičce, kapsou k silnici


def f4(t):
    """Kuba odloží batoh na lavičku, vysloví ponaučení – a odejde bez něj."""
    s = od("f4", t)
    uklid(kolem=(-3, 0, 0))
    pol = k(s, (.0, 0.), (.62, 1.))
    od_ = E(16) - .42                                          # odchod
    jd = k(t, (od_, 0.), (Z["f4"][1] + .1, 1.9, "i"))
    prst = w(t, S(16) + .35, od_ + .1)
    kyv = .05 * sin(t, 8) * prst
    if t < od_:
        ot = k(s, (.40, 0.), (.80, 1.))
        p = stuj(K, -4.42, -.12, float(40 + 32 * ot), .13, bend=float(16 * (1 - ot) + 4), twist=float(-34 * (1 - ot)), hlava=(float(-10 + 4 * ot + 3 * sin(t, 1.7)), -4), tilt=5 * sin(t, 2.1),
                 R=smer((-.26, -.20, .70), (-.17 + kyv, -.26, .98), ot), Rd=smer((-.4, -.8, 0), (kyv * 5, -.25, 1), ot), Rp=(.9, -.3, 0), Rpole=(-.9, .1, -.4), L=(.20, -.08, .62), pest=(20, 70 * ot + 20))
    else:
        p = jde(K, jd, trasa(((-4.42, -.12), (-4.0, -.42), (-3.0, -.9), (-2.0, -1.0))), hlava=(6, 0))
    hraj(K, p, **tvar(t, "K", .7, OboNahoru=.4 + .4 * prst))
    a = K.M @ ruka(K, "R")
    A0, B0 = T(a + V((-.02, 0, -.34))) @ R4(60), BATOH_L
    dej("batoh", T(A0.translation.lerp(B0.translation, pol) + V((0, 0, .14 * math.sin(math.pi * pol)))) @ A0.to_quaternion().slerp(B0.to_quaternion(), pol).to_matrix().to_4x4())
    o = k(t, (od_ + .25, 0.), (od_ + .5, 1.))
    arny(t, (-4.32, .62, .13), 74, krk=(float(8 * sin(t, .9) + 30 * o), 0, 0), hl=(float(24 * o), 0, 0), Zornice=.5, Privrene=.35)
    deda_na_lavicce(t, hlava=(float(-34 * k(t, (od_ - .1, 0.), (od_ + .3, 1.)) + 10), 6))
    kamera((-1.95 - .12 * s, -1.05 + .03 * s, 1.14), (-4.95, .14, .98), 45, 0, .008, t)
    vypln((-2.0, -1.9, 2.1), (-4.4, 0, 1.0), 40)
    dech(t, usta_bod(K), (.9, -.2, .2), 1.7)


def f5(t):
    """Arny hlubokým hlasem: lajk a komentář; na střeše pekárny naskočí palec a bublina."""
    s = od("f5", t)
    uklid(kolem=(4, 3, 0), mlha=80, obr="kocour" if t < T_LAJK else "lajk" if t < T_KOM else "komentar")
    m = k(t, (E(17) - .1, 0.), (E(17) + .1, 1.), (E(17) + .3, 0.))
    kv = lambda T_: float(10 * puls(t, T_ - .08, .12, .05, .2))
    arny(t, (-4.72, -2.17, 1.02), -58, krk=(float(k(t, (S(17) - .1, 40.), (S(17) + .15, 0.))), kv(T_LAJK) + kv(T_KOM), 0), hl=(0, 0, 4 * sin(t, 1.3)), Privrene=.32 - .1 * m, Zornice=.55, Mrk=max(m, mrkani(t, 2.0)), Usmev=.45)
    kamera((-5.68 + .04 * s, -2.80, 1.55), (-4.72 + .02, -2.19, 1.475), 47, 0, .003, t)
    vypln((-5.6, -3.5, 2.2), (-4.75, -2.2, 1.35), 7, size=.8)


def zapomenuty(t, s_bus, jede=True):
    """Batoh na lavičce v popředí, vzadu autobus."""
    dej("batoh", BATOH_L)
    M_ = BUS.poza(1.95, s_bus, 180, s_bus, t=t, kour="jede" if jede else "stoji", klop=-.6 if jede else 0)
    hraj(P, ridi(t), M_)
    return M_


def g1(t):
    """Batoh zůstal na lavičce, autobus odjíždí, děda se diví."""
    s = od("g1", t)
    uklid(kolem=(0, 6, 0), obr="komentar")
    M_ = zapomenuty(t, 9.2 + 1.6 * (s + .15) ** 2 * 1.4)
    vzadu(t, M_, ((3, -.5), (1, .1)))
    deda_na_lavicce(t, hlava=(float(k(s, (0, 20.), (.35, 34.), (.55, 34.), (.85, 60.))), 8), twist=20)
    kamera((-5.72 + .05 * s, -1.42, 1.06), (-3.55, 3.7, 1.10), 50, 0, .006, t)
    vypln((-4.4, -1.4, 2.0), (-5.2, .1, .8), 16)
    return dict(bez=mimo_vuz(M_))


def g2(t):
    """Obličej na zadním skle: „Můj batoh!“ Arny si spokojeně poplácá svůj."""
    s = od("g2", t)
    uklid(kolem=(1, 10, 0), mlha=60, obr="komentar")
    yb = 14 + 3.4 * s
    M_ = BUS.poza(1.95, yb, 180, yb, t=t, naklon=.5 * sin(t, 5))
    hraj(P, ridi(t), M_)
    bu = .025 * abs(sin(t, 9))
    hraj(K, u_okna(K, .16, 4.03, 180, 1.53 + bu, hlava=(0, 2), tilt=4 * sin(t, 9), L=(.17, -.20, .30 + .03 * sin(t, 18)), R=(-.17, -.20, .30 - .03 * sin(t, 18))), M_, **tvar(t, "K", -.5, **STRACH, Udiv=.25 + .85 * usta(t, "K")))
    POPRUHY.hide_render = True
    pl = .5 - .5 * math.cos(max(0, t - S(18) - .35) * 9)
    hrbe(t, M_, (-.44, 4.02, 1.88), 98, hl=(56, 0, 0), krk=(28, 0, 0), Privrene=.6, Usmev=.8, tlapky={"P.R": (-.06, .02, .20 + .06 * pl, -30)})
    hraj(DETI[3], u_okna(DETI[3], .66, 4.03, 180, 1.47, tilt=-8), M_, **tvar(t, None, 1.))
    r_ = yb - 4.3
    kamera((2.10, 9.7 - 1.85 + 1.9 * s, 1.92), (1.93, r_, 1.99), 41, 0, .012, t)
    vypln((2.3, r_ - 1.7, 2.7), (1.9, r_, 2.0), 20)
    return dict(bez=mimo_vuz(M_))


def g3(t):
    """Doběhne pro batoh, obejme ho… a autobus zase ujíždí. (Smyčka na začátek.)"""
    s = od("g3", t)
    uklid(kolem=(0, 5, 0), obr="kocour")
    u = max(0, s - .95)
    M_ = zapomenuty(t, 12.5 + 2.6 * u * u, s > .95)
    CK = trasa(((-3.9, 4.6), (-4.3, 2.6), (-4.62, .55), (-4.66, .30)))
    d = k(s, (-.35, 0.), (.78, CK.delka, "o"))
    vzal = w(s, .84, 1e9, .22)
    x, y, yaw = CK(d)
    ohl = w(s, 1.18, 1.55, .14, .14)                           # ohlédne se za autobusem
    if s < .74:
        hraj(K, beh(K, d, CK, 1.05, .13), **tvar(t, None, .1, OboNahoru=.9, Udiv=.4))
    else:
        hraj(K, stuj(K, x, y, float(-52 + 40 * vzal), .13, bend=float(22 * (1 - vzal) + 4 - 6 * vzal), twist=float(56 * ohl), hlava=(float(72 * ohl + 10 * (1 - ohl)), 0), L=smer((.10, -.40, .74), (.07, -.24, .78), vzal), R=smer((-.10, -.40, .74), (-.07, -.24, .70), vzal), Ld=smer((0, -1, 0), (-1, -.3, 0), vzal), Rd=smer((0, -1, 0), (1, -.3, 0), vzal), Lpole=(.9, .3, -.4), Rpole=(-.9, .3, -.4)),
             **tvar(t, None, float(.9 * vzal * (1 - w(s, 1.2))), OboNahoru=float(.5 + .7 * w(s, 1.2)), Udiv=float(1.0 * w(s, 1.55)), Mrk=float(.9 * w(s, .95, 1.12, .1, .1))))
    if vzal > .02:
        q = K.M @ K.bod("chest", (0, -.15, .60))
        B1 = T(q) @ R4(float(-52 + 40 * vzal))
        dej("batoh", T(BATOH_L.translation.lerp(B1.translation, vzal)) @ BATOH_L.to_quaternion().slerp(B1.to_quaternion(), vzal).to_matrix().to_4x4())
    if s > 1.05:
        AUTA["octavia3"].poza(1.75, -1.0 + 9 * (s - 1.05), 180, 9 * s, t=t)
    deda_na_lavicce(t, hlava=(float(k(s, (.2, 40.), (.8, -20.))), 0))
    kamera((-5.72 + .05 * s, -1.50, 1.06), (-3.75, 3.5, 1.10), 53, 0, .006, t)
    vypln((-4.4, -1.5, 2.0), (-4.8, .3, .9), 22)
    return dict(bez=mimo_vuz(M_))


def nastav(t):
    n = next((n for n, a, b in ZABERY if a - 1e-9 <= t < b - 1e-9), "g3")
    p = globals()[n](t) or {}
    konec_snimku(p.pop("t", t), **p)


if __name__ == "__main__":
    A_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [0, 1]
    renderuj(nastav, *A_)
