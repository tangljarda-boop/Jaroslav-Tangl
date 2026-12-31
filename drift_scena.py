"""
Režie filmu „Bokem na Ještěd“ (60 s, 9:16). Každý záběr má svůj pohyb kamery: podhled, epický odjezd, detail, sledování kola, whip pan,
skok, dron, pohled z auta, FPV, teleobjektiv, pohled řidiče.
Spuštění:  POSTEL_OUT=drift_out blender -b --factory-startup -P drift_scena.py -- část počet      zkušební snímky: ST=0.5,2.1
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jadro3d                       # noqa: E402
from drift_herci import *            # noqa: E402,F403
from drift_cas import *             # noqa: E402,F403 – časy slov a střihů

MIRY.update({J: (.942, .12, .94, .31), M: (.892, .12, .90, .30), K: (.538, .069, .525, .225), P: (.90, .11, .90, .33)})
od = lambda n, t: t - Z[n][0]
dil = lambda n, t: (t - Z[n][0]) / (Z[n][1] - Z[n][0])
IN = lambda u: 4 * u ** 3 if u < .5 else 1 - (2 - 2 * u) ** 3 / 2          # prudký střed, klidné konce
ram = lambda a: T(a["x"], a["y"], a["z"]) @ R4(a["smer"])                    # prostor jízdy: −Y vpřed, +X vlevo; netočí se s driftem
RIDIC, SPOLU = {"E": J, "M": M, "T": P}, {"E": K}


def kam_(p, c, fov, roll=0., ruka=0., t=0., nad=.28):
    """Kamera, která nikdy nezajede pod sníh."""
    p = V(p)
    kamera((p.x, p.y, max(p.z, vyska(p.x, p.y) + nad)), c, fov, roll, ruka, t)


def stoji(s, bok=0., navic=0., **kw):
    """Auto stojící na trati."""
    return {**DC.auto(s, 0, bok, 0., navic), "rizeni": 0., "naklon": 0., "sprej": 0., "prokluz": 1., **kw}


def posadka(z, t, brzda=0., ja=None, on=None, pj=None, pn=None):
    """Posádka auta; hlava řidiče kouká, kam auto jede. ja/on = výrazy, pj/pn = pózy řidiče a spolujezdce."""
    a = AUTA[z]
    be = a.a["uhel"] if a.a["v"] > .5 else 0.
    tr = .4 * sin(t, 31) * min(1, a.a["v"] / 10)
    q, c = RIDIC[z], {"E": "J", "M": "M", "T": "P"}[z]
    v_aute(q, a, ridi(q, a, brzda, **{**dict(hlava=(-.55 * be, 2 + tr), side=-.08 * be), **(pj or {})}), **tvar(t, c, .75 if z != "E" else .45, **(ja or {})))
    if z == "E":
        v_aute(K, a, sedi(K, a, -1, **{**dict(hlava=(-.45 * be, tr), side=-.12 * be, L=(-.20, -.22, .60), R=(-.50, -.22, .60)), **(pn or {})}), **tvar(t, "K", 1., **(on or {})))
    elif z == "M":
        arny_v_aute(a, t, **{**dict(hl=(-.35 * be, tr, 0), usi=min(28, abs(be) * .5)), **(on or {}), **(pn or {})})
    else:
        kapr(a, t, **{**dict(ohyb=16, faze=t * 9, hlava=(-.6 * be, 24, .3 * be), vicko=.05), **(on or {})})


def jede(n, t, zz=None, kabina=5., lidi=True, sila=1., kour=1., **kw):
    """Všechna auta záběru na trati i se sněhem od kol a posádkou."""
    out = {}
    for z in zz or JIZDY[n]:
        a = AUTA[z]
        f = lambda q, z=z: DC.jizda(n, z, q)
        if not hasattr(a, "_f") or a._fn != n:
            a._f, a._fn = f, n
        out[z] = f(t)
        a.poza(out[z], kabina=max(kabina, 24) if z == "T" else kabina, **kw)      # v taxíku se svítí, ať je vidět kapr
        a.sneh(a._f, t, sila, kour)
        if lidi:
            posadka(z, t)
    return out


def nasvit(p, c, e=700., barva="#CFDcFF", rim="#7F9CFF", X=None, sg=1, d=6., v=3.4):
    """Klíčové světlo od kamery z boku a kontra z druhé strany (p kamera, c auto)."""
    p, c = V(p), V(c)
    s = (c - p)
    s.z = 0
    s.normalize()
    b = Z_.cross(s) * sg
    vypln(c - s * d * .55 + b * d * .8 + Z_ * v, c + Z_ * .5, e, barva, 2.6), vypln(c + s * d * .8 - b * d * .6 + Z_ * v * .9, c + Z_ * .7, e * 1.3, rim, 2.4, 1)


# ============================================================================ štítky Pepových vylepšení, odpočet a nápisy: visí před kamerou, zaskočí švihem
STIT, _cr = {}, {"deska": sm("drs_deska", "#10131F", .9, em=.02, mlh=False), "zl": sm("drs_zluta", "#FFC21A", .9, em=1.15, mlh=False), "bi": sm("drs_bila", "#FFFFFF", .9, em=1.1, mlh=False), "ru": sm("drs_ruz", "#FF4FB0", .9, em=1.2, mlh=False)}


def stitek(jm, t, t0, t1, y=.30, vel=.052, barva="zl", deska=True, x=0., sklon=-4., skok=False):
    """Nápis jm v obraze: y = výška od středu (podíl výšky obrazu), vel = výška písma. Pruh se rozvine, písmo doskočí."""
    if jm not in STIT:
        n = napis("St_" + jm, jm, 1., (0, 0, 0), _cr["zl"])
        bpy.context.view_layer.update()
        w_ = n.dimensions.x
        d = Obj("StD_" + jm).box((0, 0, -.02), (w_ + .7, 1.35, .01), _cr["deska"]).box((-w_ / 2 - .28, 0, -.012), (.14, 1.35, .01), _cr["ru"]).done()
        for o in (n, d):
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        STIT[jm] = (n, d)
    n, d = STIT[jm]
    on = t0 <= t < t1
    n.hide_render, d.hide_render = not on, not (on and deska)
    if not on:
        return
    n.data.materials[0] = _cr[barva]
    u, v = min(1, (t - t0) / .20), min(1, max(0, (t - t0 - .06) / .18))
    u, v, z = 1 - (1 - u) ** 4, 1 + .55 * (1 - v) ** 2, max(0, (t1 - t) / .10)
    D = max(.12, kam.data.clip_start * 1.1)                                                    # těsně před kamerou, aby se nezabořil do scény
    h = 2 * D * math.tan(kam.data.angle_y / 2)
    M_ = kam.matrix_basis.normalized() @ T(x * h, y * h, -D) @ R4(sklon, "Z") @ Matrix.Scale(vel * h, 4)
    u *= min(1, z)
    d.matrix_world = M_ @ Matrix.Diagonal((max(.001, u), 1, 1, 1))
    n.matrix_world = M_ @ Matrix.Scale(max(.001, v * min(1, u * 1.6) if not skok else v * min(1, u * 3)), 4)


# ============================================================================ rekvizity příběhu: závěj, sníh ze stromu, lano, výbuch sněhu
VYB = U.Roj("Vybuch_snehu", 420, HRUDY)
VYB2 = U.Roj("Vybuch_prach", 90, DYM, hruby=False)
_bv = np.random.default_rng(12).random((420, 6))


def vybuch_snehu(t, t0, p, sila=1., smer=(0, 0, 0), vel=1., zivot=1.5):
    """vel = velikost obláčků, zivot = za kolik sekund se oblak plynule rozplyne."""
    u = t - t0
    if not 0 <= u < 1.6:
        VYB.set([], []), VYB2.set([], [])
        return
    a, b = _bv[:, 0] * 2 * np.pi, .4 + _bv[:, 1]
    v = np.stack([np.cos(a) * b * 3.0, np.sin(a) * b * 3.0, 1.5 + 5.2 * _bv[:, 2]], 1) * sila + np.array(smer) * _bv[:, 3:4]
    P_ = np.array(p) + v * u - np.array([0, 0, 4.9]) * u * u
    VYB.set(P_, (.03 + .11 * _bv[:, 4] ** 2) * (P_[:, 2] > p[2] - .6) * min(1, max(0, zivot + .1 - u) / .3))
    q = 1 - math.exp(-3 * u)
    VYB2.set(np.array(p) + v[:90] * .34 * q, (.25 + .95 * q) * (.5 + .7 * _bv[:90, 4]) * max(0, 1 - u / zivot) * vel)


S_ZAP, B_ZAP = 344.5, -5.5                                     # kde BMW uvázne: zadkem v závěji u pravé krajnice
_x, _y, _, _w, _ = draha(S_ZAP, B_ZAP)
Z_ZAP = max(draha(S_ZAP)[2], vyska(_x, _y)) - .10
_o = Obj("Zavej")
for i_ in range(11):
    a_ = i_ / 10 * math.pi * 1.15 + rad(_w + 80)
    R_ = 2.7 + .4 * math.sin(i_ * 2.1)
    _o.ball((_x + R_ * math.cos(a_), _y + R_ * math.sin(a_), Z_ZAP + .10), (1.05, 1.05, .62 + .22 * math.sin(i_ * 1.7)), SNI, 2)
ZAVEJ = _o.done()
CEPICE = Obj("Cepice_snehu").ball((0, .25, 0), (.62, .74, .20), SNI, 2).ball((.22, -.05, .10), (.36, .40, .16), SNI, 2).ball((-.25, .4, .08), (.30, .36, .15), SNI, 1).done()
HVEZDY = []                                                    # hvězdičky nad autem po nárazu
for i_ in range(6):
    o_, q_ = Obj(f"Hvezda{i_}"), [V(((.20 if j % 2 == 0 else .085) * math.sin(j * math.pi / 5), 0, (.20 if j % 2 == 0 else .085) * math.cos(j * math.pi / 5))) for j in range(10)]
    for y_ in (-.055, .055):
        for j in range(10):
            f_ = [q_[j], q_[(j + 1) % 10], V((0, y_, 0))]
            o_.poly(f_ if y_ < 0 else f_[::-1], sm(f"dr_hvezda{i_ % 2}", ("#FFD23A", "#FF8FD0")[i_ % 2], em=2.2))
    HVEZDY.append(o_.done())
    HVEZDY[-1].visible_shadow = False


def hvezdy(a, t, t0=T_NARAZ + .12):
    """Šest hvězdiček obíhá nad střechou a každá se točí kolem sebe."""
    for i, o in enumerate(HVEZDY):
        o.hide_render = t < t0
        f, v = t * 3.6 + i * math.pi / 3, min(1, max(0, (t - t0 - i * .04) / .22))
        v = v + .35 * math.sin(v * math.pi)
        o.matrix_world = a.K @ T(1.05 * math.cos(f), .15 + .80 * math.sin(f), 1.98 + .09 * sin(t, 7, i)) @ R4(t * 200 + i * 50) @ Matrix.Scale(max(.001, v), 4)


LANO = Obj("Lano").cyl((0, 0, 0), (0, 0, 1), .022, .022, sm("dr_lano", "#FF9A2E", .8, em=.35), 6).done()


def lano(p, q, on=True):
    LANO.hide_render = not on
    if on:
        d = V(q) - V(p)
        LANO.matrix_world = T(*p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))


def smyk(t):
    """BMW od utržení až do závěje: zadek předběhne předek a zapíchne se do sněhu."""
    s = k(t, (39.26, 317.), (40.30, 329.5, "l"), (T_NARAZ, S_ZAP, "o"))
    b = k(t, (39.26, .2), (40.30, .6), (T_NARAZ, B_ZAP, "i"))
    be = k(t, (39.26, 18.), (39.70, 34.), (40.15, 22.), (T_NARAZ, 58., "i"), (T_NARAZ + .22, 48.))
    a = DC.auto(s, 0, b, 0., be)
    v = 12.5 * max(0., 1 - max(0, t - 41.1) / .62)
    o = w(t, T_NARAZ, 99, .12)
    a.update(z=k(t, (T_NARAZ - .35, a["z"]), (T_NARAZ, Z_ZAP + .12)) if t < T_NARAZ else Z_ZAP + .12 * (1 - o), rizeni=max(-40, min(40, 34 * sin(t, 9))) if t < T_NARAZ else -30., v=v, naklon=-4 * (1 - o), klop=a["klop"] + 9 * o + 5 * math.exp(-7 * max(0, t - T_NARAZ)) * sin(t - T_NARAZ, 26) * o,
             sprej=min(1, v / 7), prokluz=2.)
    return a


# ============================================================================ záběry
def a1(t):                                                     # podhled: tma, Miata mrkne jedním okem, pak rozsvítí obě
    a, u = AUTA["M"], od("a1", t)
    L, P_ = k(t, (.10, 0.), (.22, 1., "o")), k(t, (.52, 0.), (.64, 1., "o"))
    a.poza(stoji(8, 0, 0), sviti=1, oci=(L, P_), brzda=0, neon=k(t, (.52, .15), (.70, 1.3)), kabina=1.5)
    posadka("M", t)
    p = a.W @ V((-.9 + .5 * u, -5.6 - .9 * (1 - IN(min(1, u / .9))), .50))
    kam_(p, a.W @ V((0, 0, .95)), 44, -5 + 5 * u, nad=.2)
    vypln(a.W @ V((3.2, 2.5, 3)), a.W @ V((0, 0, .7)), 260, "#5F7CFF", 2.2), vypln(a.W @ V((-3.4, -3.5, 2.2)), a.W @ V((0, -1.6, .5)), 60, "#FF8AD0", 1.6, 1)


def palubka(a, barva):
    """Slabé světlo zvenku na kapotu a palubní desku, ať spodek záběru z kabiny není černá díra."""
    vypln(a.K @ V((.5, -2.3, 2.3)), a.K @ V((0, -1.1, .85)), 95, barva, .7)


def a2(t):                                                     # Arny a Marmodl přes čelní sklo
    a = AUTA["M"]
    a.poza(stoji(8, 0, 0), kabina=34, neon=1.2, houpe=.12 * sin(t, 60))
    palubka(AUTA["M"], "#FF9AD0")
    posadka("M", t, on=dict(hl=(-6 + 10 * w(t, 2.35, 3.0, .15), 2, 0)), pj=dict(hlava=(-22 * w(t, 1.9, 9), 2)))
    kam_(a.K @ V((-.05 + .08 * dil("a2", t), -.95, 1.10)), a.K @ V((-.01, .10, .98)), 84 - 5 * dil("a2", t), ruka=.004, t=t)


def a3(t):                                                     # epický odjezd: start, kamera letí nahoru a odkryje les, vracečky a Ještěd
    jede("a3", t)
    a, u = AUTA["M"].a, dil("a3", t)
    F, e = ram(a), IN(u) ** 1.0
    jested_blize(2.3, -4)
    p = F @ V((-1.6 + .8 * e, 3.6 + 9.5 * e, .62 + 7.6 * e))
    c = F @ V((0, -2 - 26 * e, .8 + 9.5 * e))
    kam_(p, c, 52 + 8 * e, -4 + 4 * e, .01, t), nasvit(p, AUTA["M"].W.translation, 380)
    MLHA.nodes["dosah"].inputs[1].default_value = 260.


def a4(t):                                                     # detail: ruční brzda, Arny se drží
    jede("a4", t, kabina=34, lidi=False)
    a, b = AUTA["M"], w(t, 5.95, 99, .10)
    palubka(AUTA["M"], "#FF9AD0")
    posadka("M", t, b, on=dict(usi=30 * b, hl=(24 * b, 0, -8 * b), Mrk=0, Privrene=.42 - .42 * b))
    kam_(a.K @ V((-.04 + .05 * b, -.95, 1.10)), a.K @ V((-.03, .10, .97)), 84 - 6 * b, 3 * sin(t, 7), .010, t)


def a5(t):                                                     # sledování kola: zadní kolo rve sníh
    jede("a5", t, sila=1.2)
    a = AUTA["M"]
    p = a.W @ V((-2.55 + .3 * dil("a5", t), .1 + .5 * dil("a5", t), .42))
    kam_(p, a.W @ V((-.3, 1.05, .44)), 46, -7, .02, t, .16), nasvit(p, a.W.translation, 420)


def b1(t):                                                     # whip pan: BMW proletí vracečkou, kamera švihne za ním
    jede("b1", t, sila=1.15)
    a, u = AUTA["E"], dil("b1", t)
    p = V(draha(121, -5.8)[:3]) + V((0, 0, 1.0))
    c = a.W @ V((0, -.2, .75))
    c0 = V(draha(96, 0)[:3]) + V((0, 0, 1))
    kam_(p, c0.lerp(c, IN(min(1, u / .30))), k(t, (7.9, 40), (8.45, 27), (9.42, 38)), 5 * sin(u, 3), .02, t), nasvit(p, a.W.translation, 900)


def b2(t):
    jede("b2", t, kabina=36, lidi=False)
    a = AUTA["E"]
    palubka(AUTA["E"], "#BFE8D0")
    posadka("E", t, .4 * w(t, 10.2, 99), on=dict(Usmev=1.3), pn=dict(R=(-.62, -.20, .98 + .05 * sin(t, 13)), Rd=(0, -.1, 1), bend=4))
    kam_(a.K @ V((.10, -1.66, 1.28)), a.K @ V((.0, .0, 1.02)), 56, 5 * sin(t, 5), .012, t)


def skok_t(t):
    """Taxík vyletí z lesa přes mantinel a přistane na silnici."""
    u = (t - 10.80) / .95
    s, b = 129 + 13.2 * min(1, max(-.2, (t - 10.7) / 1.45)) ** .8 if t > 10.7 else 129, k(t, (10.6, -13.), (11.55, -1.6, "l"), (12.1, 0.2, "o"))
    a = DC.auto(s, 0, b, 0., k(t, (10.6, 42), (11.4, 46), (11.75, -26), (12.2, -14)))
    z0, z1 = vyska(*draha(127, -11)[:2]) + .5, draha(138)[2]
    let = 0 <= u <= .80
    a["z"] = (z0 + (z1 - z0) * u / .8 + 1.95 * 4 * (u / .8) * (1 - u / .8)) if let else (a["z"] if u > .8 else z0)
    a.update(v=11 * max(0, 1 - max(0, t - 11.5) / .75), klop=k(t, (10.8, -13), (11.45, 7), (11.6, 4), (11.8, -1)) + a["klop"] * (not let), sprej=float(11.55 < t < 12.15), naklon=k(t, (11.5, 0), (11.7, 5), (12.1, 0)), prokluz=1.6, rizeni=18.)
    return a


def b3(t):                                                     # skok
    a = AUTA["T"]
    s_ = skok_t(t)
    a.poza(s_, kabina=8, nahore=k(t, (10.8, .10), (11.45, .10), (11.62, -.07), (11.85, .04), (12.1, 0)))
    a._fn = "b3"
    a.sneh(skok_t, t, 1.3, 1.2), posadka("T", t, on=dict(vys=.12 * w(t, 11.0, 11.5, .3, .2), pusa=1.))
    vybuch_snehu(t, 11.54, (*V(draha(138, -2)[:2]), draha(138)[2] + .1), .8)
    p = V(draha(146, 1.8)[:3]) + V((0, 0, .55))
    kam_(p, a.W @ V((0, 0, .75 + .2 * w(t, 10.8, 11.4))), 47, k(t, (10.8, -9), (12.2, 3)), .02 + .10 * w(t, 11.54, 11.62, .03, .3), t * 6), nasvit(p, a.W.translation, 1100, d=7, v=4)


def b4(t):                                                     # „Taxi.“
    a = AUTA["M"]
    a.poza(stoji(151, 1.7), kabina=17)
    posadka("M", t, on=dict(hl=(28, 0, 0), usi=4, Privrene=.62), pj=dict(hlava=(8, 0)), ja=dict(Udiv=1.3))
    vypln(a.K @ V((.20, -1.5, 1.6)), a.K @ V((-.33, .05, .80)), 26, "#FFC9E6", .5)
    kam_(a.K @ V((-.30, -1.18, 1.18)), a.K @ V((-.33, .05, .82)), 27 - 2 * dil("b4", t), 0, .002, t)


T_ST = lambda t, **kw: stoji(143, 0, k(t, (12.2, -14), (13.0, -14)), **kw)


def taxik(t, lidi=True, **kw):
    a = AUTA["T"]
    a.poza(T_ST(t, **kw.pop("st", {})), **{**dict(kabina=10, sviti=.4, houpe=.10 * sin(t, 55)), **kw})
    if lidi:
        posadka("T", t)
    return a


def c1(t):                                                     # taxík jako hrdina: oblet nízko nad zemí
    a, u = taxik(t), dil("c1", t)
    p = R4(-36 + 40 * u) @ V((0, -6.4, .60))
    kam_(a.W @ p, a.W @ V((0, 0, .82)), 45, -4, .008, t), nasvit(a.W @ p, a.W.translation, 950)
    kam.data.clip_start = .9                                   # tyčka u krajnice by na jeden snímek přejela přes objektiv
    stitek("DRIFT TAXI V8", t, 13.10, 14.42, .27, .062)


def c2(t):                                                     # Pepa přes sklo
    a = taxik(t, kabina=26)
    kam_(a.K @ V((.12, -1.75, 1.52)), a.K @ V((.34, .05, 1.12)), 42 - 4 * dil("c2", t), 0, .004, t)
    stitek("2 ROKY PRÁCE", t, slovo(5, 0) + .1, 16.2, .33, .050)


def c3(t):                                                     # nový podvozek: karoserie poskakuje na pérech
    h = .10 * abs(math.sin((t - T_POD) * 7.2)) * w(t, T_POD + .05, 99, .1)
    a = taxik(t, nahore=h, st=dict(rizeni=26.))
    p = a.W @ V((2.35, -2.9, .30))
    kam_(p, a.W @ V((.60, -1.0, .62)), 48, 6, .01, t, .14), nasvit(p, a.W @ V((0, -1, 0)), 1500, d=5, v=1.6)
    stitek("NOVÝ PODVOZEK", t, T_POD, T_DIF, .25, .056)


def c4(t):                                                     # samosvor: obě zadní kola hrabou naráz
    f = lambda q: T_ST(q, prokluz=1 + 20 * max(0, q - T_DIF + .2) / 143, sprej=1.)
    a = AUTA["T"]
    a.poza(f(t), kabina=8, brzda=1.4, naklon=0) if False else a.poza(f(t), kabina=8, brzda=1.3, houpe=-1.2 + .3 * sin(t, 50))
    a._fn = "c4"
    a.sneh(f, t, 1.6, 1.25), posadka("T", t)
    p = a.W @ V((-1.5 + .8 * dil("c4", t), 5.0, .42))
    kam_(p, a.W @ V((0, 2.0, .66)), 42, -5, .02, t, .16), nasvit(p, a.W @ V((0, 2, 0)), 800)
    stitek("SAMOSVOR", t, T_DIF, T_RUC, .25, .074)


def c5(t):                                                     # detail: hydraulická ruční brzda
    b = k(t, (T_RUC, .35), (T_RUC + .45, .45), (T_RUC + .62, 1., "o"), (T_KAR, .85))
    a = AUTA["T"]
    a.poza(T_ST(t), kabina=30)
    posadka("T", t, b)
    kam_(a.K @ V((-.36, -.80, 1.22)), a.K @ V((.10, -.30, .92)), 50, 5, .004, t)
    stitek("HYDRO RUČKA", t, T_RUC, T_KAR, .27, .060)


def c6(t):                                                     # vyztužená karoserie: průlet kolem klece
    a, u = taxik(t, kabina=30), dil("c6", t)
    kam_(a.K @ V((-2.5 + .5 * u, -.6 + 1.1 * u, 1.35)), a.K @ V((.1, .25, 1.08)), 40, 4, .006, t), nasvit(a.K @ V((-3, 0, 1.4)), a.W.translation, 700)
    stitek("KLEC", t, T_KAR + .35, T_PRV, .27, .095)


def c7(t):                                                     # „První testovací jízdu mám tu s váma!“: Pepa a kapr
    a = taxik(t, False, kabina=28)
    posadka("T", t, pj=dict(hlava=(-8 + 14 * w(t, 21.9, 99, .2), 0)), on=dict(hlava=(18 * w(t, 21.6, 99, .2), 22, 0), pusa=.4 + .6 * w(t, 22.2, 99, .1)))
    kam_(a.K @ V((-.03, -1.06 + .06 * dil("c7", t), 1.38)), a.K @ V((-.04, .10, .98)), 93 - 4 * dil("c7", t), 0, .004, t)


def d1(t):                                                     # „První?!“
    a = AUTA["E"]
    a.poza(stoji(149, -1.7), kabina=36)
    palubka(AUTA["E"], "#BFE8D0")
    posadka("E", t, ja=dict(Udiv=1.5 * w(t, 22.9, 99, .08), OboNahoru=1.4, Usmev=0), on=dict(Usmev=1.4), pj=dict(hlava=(-26 * (1 - w(t, 23.75, 99, .15)), -3)), pn=dict(hlava=(28 * w(t, 23.6, 99, .15), -6)))
    kam_(a.K @ V((.06, -1.66, 1.27)), a.K @ V((.0, .0, 1.02)), 57 - 8 * w(t, 22.95, 99, .10), 0, .003, t)


def d2(t):                                                     # teleobjektiv: tři auta na startu, odpočet
    for z, s, b in (("M", 151, 1.75), ("E", 149, -1.7), ("T", 143, 0.)):
        AUTA[z].poza(stoji(s, b), kabina=6, sviti=.22, kuzel=False, houpe=.25 * sin(t, 55 + s) * w(t, 24.6, 99), oci=1)
        posadka(z, t)
    F = ram(stoji(151))
    p = F @ V((-.5 + .5 * dil("d2", t), -10.5 + 1.2 * dil("d2", t), .75))
    kam_(p, F @ V((0, 1.5, 1.75)), 42, 0, .02, t), nasvit(p, F @ V((0, 1, 0)), 1500, d=9, v=5)
    for i, x in enumerate("321"):
        a, b = slovo(7, i) - .04, slovo(7, i + 1) - .04
        stitek(x, t, a, b, .20, .20, ("bi", "zl", "ru")[i], False, 0, 0, True)


def d3(t):                                                     # FPV mezi auty při startu
    jede("d3", t, sila=1.5, sviti=.22, kuzel=False)
    F, u = ram(stoji(151 + 13 * max(0, dil("d3", t)) ** 1.5)), dil("d3", t)
    p = F @ V((-.2 + .5 * u, -6.5 + 1.0 * u, .55 + .3 * u))
    kam_(p, F @ V((0, 3, .9)), 58, -6 + 14 * u, .03, t), nasvit(p, F @ V((0, 1, 0)), 1300, d=8, v=4.5)
    stitek("JEDEM!", t, T_JEDEM, T_JEDEM + .85, .27, .10, "ru", False, 0, -6, True)


SKLO_E = [q for o in AUTA["E"].dily for q in o.material_slots if q.material and q.material.name == "auto_okno"]
CIRE = bpy.data.materials.new("dr_cire")                       # bez odlesku: pod ostrým úhlem zevnitř by čelní sklo zčernalo
CIRE.use_nodes = True
CIRE.node_tree.links.new(CIRE.node_tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], next(n for n in CIRE.node_tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
for q_ in SKLO_E:
    m_ = q_.material
    q_.link = "OBJECT"
    q_.material = m_
OKNO_E = SKLO_E[0].material


def z_volantu(t):
    """Kamera sedí Jardovi za očima: schová jeho hlavu a helmu, odlesk skla a obrys kapoty."""
    for q in SKLO_E:
        q.material = CIRE
    bpy.data.objects["Auto_e36_obrys"].hide_render = True
    for o in (*LIDE[J], *[o for o, _ in PRIL[J]]):
        if o.name.startswith("J_"):
            o.hide_render = True


def m1(t):                                                     # dron nad vracečkou: tři auta v jednom oblouku
    jede("m1", t)
    a, u = AUTA["E"].a, dil("m1", t)
    F = ram(a)
    p = F @ V((3.5 - 7 * u, 9.0 - 5 * u, 15.5 - 2 * u))
    c = F @ V((0, -1.5, 0))
    kam_(p, c, 58, -16 + 30 * u, .02, t), nasvit(p, c, 1500, d=11, v=9)


def v1(t):                                                     # pohled Jardovýma očima: vracečka bokem, před kapotou driftuje Miata
    jede("v1", t, kabina=45, lidi=False, sila=.8)
    a, u = AUTA["E"], dil("v1", t)
    posadka("E", t), z_volantu(t)
    kam_(a.K @ V((.30, -.24, 1.10)), (a.K @ V((.10, -4, 1.02))).lerp(AUTA["M"].W @ V((0, 0, .75)), .75), 78, 6 * sin(t, 4), .018, t * 2)


def m2(t):                                                     # pohled z taxíku: růžová a zelená před kapotou jedou bokem
    jede("m2", t, sila=1.2, kour=.6)
    a = AUTA["T"]
    F = ram(a.a)
    p = F @ V((.0, -2.4, 1.25))
    kam_(p, F @ V((.2 * sin(t, 4), -9, 1.15)), 50, 7 * sin(t, 5), .06, t * 2), nasvit(p, F @ V((0, -7, 0)), 900)


def p1(t):                                                     # králík Patrik
    jede("p1", t, sila=1.3, kour=.55 * (1 - w(t, 31.75, 99, .5)), kabina=3, sviti=.2, kuzel=False)
    z = w(t, 31.35, 99, .25)
    B = M_PATRIK
    n = max(w(t, 30.15, 31.30, .15, .1), w(t, 32.2, 99, .35))
    patrik(t, z, n, max(mrk(t, 30.9, 32.05), .0) if t < 31.3 or t > 31.95 else 1., (4 * sin(t, 3) * (1 - z) - 10 * w(t, 31.0, 31.7, .1, .1), -4 * n), usi=w(t, 31.2, 31.85, .08, .2), pusa=usta(t, "R"))
    c = B @ V((k(t, (30.6, -.12), (31.5, -.40), (33.1, -.43)), 0, .78))      # nájezd míří na králíka, ať se neořízne nápis
    p = B @ V((-.5, -11.2, 1.25))
    kam_(p, c, k(t, (30.1, 15.5), (31.25, 14.2), (31.9, 12.4), (33.1, 9.6)), 0, .012 + .05 * w(t, 31.1, 31.7, .1, .2), t * 4)
    vypln(B @ V((-1.6, -3.2, 2.0)), B @ V((-.4, 0, .6)), 90, "#FFE3BC", 1.2), vypln(B @ V((-2, 2.4, 2.4)), B @ V((-.3, 0, .6)), 90, "#8FB0FF", 1.6, 1)


def e1(t):                                                     # Miata: „Kam to koukáš? – Na tebe! – Koukej na cestu.“
    jede("e1", t, kabina=34, lidi=False, sila=.8)
    a, n = AUTA["M"], w(t, S(9) - .15, S(11) + .75, .16, .16)
    be = a.a["uhel"]
    palubka(AUTA["M"], "#FF9AD0")
    posadka("M", t, pj=dict(hlava=(-.3 * be * (1 - n) - 46 * n, 2)), ja=dict(Usmev=1.1), on=dict(hl=((-.3 * be) * (1 - w(t, S(8) - .1, S(9))) + 36 * w(t, 34.15, 35.45, .15), 0, 0), usi=4))
    kam_(a.K @ V((-.02, -.95, 1.10)), a.K @ V((0, .10, .98)), 85 - 4 * dil("e1", t), 3 * sin(t, 3), .008, t)


def e2(t):                                                     # pohled řidiče, pak „Pozoooor! Toč! Volantem toč!“
    jede("e2", t, kabina=36, lidi=False)
    a = AUTA["E"]
    lek = w(t, 36.60, 99, .1)
    palubka(AUTA["E"], "#BFE8D0")
    posadka("E", t, ja=dict(Udiv=.9, OboNahoru=1.3, Usmev=0), on=dict(Usmev=0, OboNahoru=1.5), pj=dict(hlava=(-10 + 8 * sin(t, 4), 0)),
            pn=dict(L=(-.10, -.40, .82 + .04 * sin(t, 12)), Ld=(.3, -1, .1), hlava=(22 * w(t, 38.1, 99, .15), 0)))
    if t < 37.45:
        z_volantu(t)
        kam_(a.K @ V((.30, -.24, 1.09)), a.K @ V((.14, -1.2, 1.02)), 86, 6 * sin(t, 5), .02, t * 2)
    else:
        kam_(a.K @ V((.08, -1.66, 1.28)), a.K @ V((.0, .0, 1.02)), 56 - 5 * w(t, 38.2, 99, .3), 7 * sin(t, 6), .016, t)


def _smyk(t, sila=1.3, kabina=8, n="e5"):
    a, p = AUTA["E"], PRODL.get(n, 0)
    q0, r = Z[n][0], (Z[n][1] - Z[n][0] - p) / (Z[n][1] - Z[n][0])
    f = lambda q: smyk(q0 + (q - q0) * r)                      # delší záběr = táž cesta o třetinu pomaleji, mluví se dál normálně
    a.poza(f(t), kabina=kabina, brzda=1., sviti=.35)
    for c in a.kuz:
        c.hide_render = False
    a._fn = "smyk"
    a.sneh(f, t, sila, 1.1)
    ZAVEJ.hide_render = False
    return a


def e3(t):                                                     # „Já točím!“ – nízko před autem
    a = _smyk(t, n="e3")
    posadka("E", t, ja=dict(Udiv=1.2), on=dict(Usmev=0, Udiv=1.4))
    F = ram(a.a)
    p = F @ V((2.6, -6.2, .55))
    kam_(p, a.W @ V((0, 0, .7)), 46, -8, .03, t * 2), nasvit(p, a.W.translation, 900)


def e4(t):                                                     # „Na druhou stranu!“ – zezadu, zadek předbíhá předek
    a = _smyk(t, n="e4")
    posadka("E", t, ja=dict(Udiv=1.4), on=dict(Usmev=0, Udiv=1.6))
    p = V(draha(331 + 5 * dil("e4", t), 6.4)[:3]) + V((0, 0, 1.3))
    kam_(p, a.W @ V((0, 0, .7)), 60, 8 * dil("e4", t), .03, t * 2), nasvit(p, a.W.translation, 900)


PZ = lambda x, y, z: ram(DC.auto(S_ZAP, 0, 0, 0)) @ V((x, y, z))        # místo zapadnutí: +X doleva přes silnici, −Y do kopce


VYSTR = []                                                     # výstražná světla BMW: vlastní oranžová čočka (blinkry sdílí materiál s Miatou)
for o_ in AUTA["E"].dily:
    for s_ in o_.material_slots:
        if s_.material and s_.material.name in ("drift_blinkr", "auto_oranz"):
            m_ = s_.material.copy()
            s_.link = "OBJECT"
            s_.material = m_
            VYSTR.append(next(n for n in s_.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"))
            VYSTR[-1].inputs["Emission Color"].default_value = srgb("#FF7A00")
VYST_L = [lampa(f"Vystraha{i}", "POINT", (x, y, .62), (x, y, 0), 0, "#FF7A00", shadow_soft_size=.15) for i, (x, y) in enumerate(((.85, -2.25), (-.85, -2.25), (.75, 2.45), (-.75, 2.45)))]
for o_ in VYST_L:
    o_.parent, o_.visible_camera = AUTA["E"].arm, False


def vystraha(t):
    """Všechny čtyři směrovky blikají zároveň oranžově, od vteřinky po nárazu až do konce vytahování."""
    on = vystraha_sviti(t)
    for n in VYSTR:
        n.inputs["Emission Strength"].default_value = 22. if on else .15
    for o in VYST_L:
        o.hide_render, o.data.energy = not on, 26.


def zapadle(t, sypne=99., **kw):
    """Uvázlé BMW, sníh na střeše po T = sypne."""
    a = AUTA["E"]
    a.poza(kw.pop("st", None) or smyk(max(t, 42.6)), kabina=22, brzda=.5, sviti=.3, kuzel=False, **kw)
    ZAVEJ.hide_render = False
    on = t >= sypne - .55
    CEPICE.hide_render = not on
    if on:
        h = max(0., 6.5 * (1 - ((t - sypne + .55) / .55) ** 2)) if t < sypne else 0.
        q = 1 + .35 * w(t, sypne, 99, .05)
        CEPICE.matrix_world = a.K @ T(0, .2, 1.40 + h) @ Matrix.Diagonal((q, q, 1.6 - .6 * w(t, sypne - .02, 99, .06), 1))
    return a


def e5(t):                                                     # náraz do závěje, ze stromu spadne čepice sněhu
    if t < 42.45:
        a = _smyk(t)
        CEPICE.hide_render = True
    a = zapadle(t, 42.62) if t >= 42.07 else AUTA["E"]
    hvezdy(a, t)
    posadka("E", t, ja=dict(Mrk=w(t, T_NARAZ, 42.1, .05, .1), Udiv=.8), on=dict(Mrk=w(t, T_NARAZ, 42.1, .05, .1), Usmev=0))
    zad = a.W @ V((0, 1.7, .5))
    vybuch_snehu(t, T_NARAZ, zad, 1.15, zivot=42.56 - T_NARAZ) if t < 42.6 else vybuch_snehu(t, 42.62, a.K @ V((0, .3, 1.45)), .62, vel=.34, zivot=.52)
    p = PZ(3.6, -4.6 - .4 * dil("e5", t), 1.25)
    kam_(p, a.W @ V((0, .1, .85)), 45, k(t, (41.4, 6), (41.9, 0)), .012 + .12 * (w(t, T_NARAZ, T_NARAZ + .05, .03, .35) + .5 * w(t, 42.62, 42.66, .03, .25)), t * 7), nasvit(p, a.W.translation, 900)


def e6(t):                                                     # „Hezky zaparkovali.“ – Miata projede elegantně kolem
    jede("e6", t, kabina=12)
    a = zapadle(t, 42.62)
    hvezdy(a, t)
    posadka("E", t, ja=dict(Usmev=-.4), on=dict(Usmev=-.3), pn=dict(hlava=(30, 0)), pj=dict(hlava=(30, 0)))
    posadka("M", t, on=dict(hl=(-52, 0, 0), usi=0, Privrene=.6))
    p = PZ(5.6, -3.4, 1.35)
    c = (AUTA["M"].W @ V((0, 0, .8))).lerp(a.W @ V((0, 0, .8)), .86)
    kam_(p, c, 50, 0, .012, t), nasvit(p, c, 1300, d=8, v=4)


def tahac(t):
    """Taxík: couvne před BMW, pak škubne lanem do kopce."""
    s = k(t, (44.75, 356.), (45.75, 350.4, "o"), (T_LANO - .05, 350.6), (T_LANO + .2, 351.4, "i"), (47.4, 361., "l"))
    return stoji(s, -1.4, 0., v=0. if t < T_LANO - .3 else 5., sprej=float(T_LANO - .35 < t), prokluz=1 + max(0, t - 46.0) * .10)


def vytazene(t):
    """BMW vystřelí ze závěje jako zátka."""
    z, u = smyk(99.), max(0, t - T_LANO - .06)
    if u <= 0:
        q = w(t, T_LANO - .10, 99, .1)
        return {**z, "klop": z["klop"] - 2 * q}
    a = DC.auto(S_ZAP + 7.6 * (1 - math.exp(-2.4 * u)), 0, B_ZAP + 5.0 * (1 - math.exp(-3.4 * u)), 0., 48 * math.exp(-3 * u))
    h = max(0., 2.75 * u - 4.9 * u * u) * 1.25
    a.update(z=max(a["z"], Z_ZAP + (a["z"] - Z_ZAP) * min(1, u / .4)) + h, klop=a["klop"] - 12 * math.sin(min(1, u / .56) * math.pi), v=3., sprej=0., prokluz=1., rizeni=0., naklon=5 * math.exp(-4 * max(0, u - .5)) * sin(u, 14) * (u > .5))
    return a


def _tah(t, st):
    b = AUTA["T"]
    b.poza(tahac(t), kabina=14, brzda=.9 if t < T_LANO - .3 else .2)
    b._fn = "tah"
    b.sneh(tahac, t, 1.4), posadka("T", t, pj=dict(hlava=(-40 * w(t, 44.8, 45.9, .1, .1), 0)))
    a = zapadle(t, 42.62, st=st)
    if t < T_LANO + .06:                                       # škubnutí je rozpráší
        hvezdy(a, t)
    p, q = b.K @ V((.30, 2.42, .30)), a.K @ V((.30, -2.12, .34))
    lano(p, q, t > 45.95)
    return a, b


def e7(t):                                                     # „Taxi jste volali?“
    a, b = _tah(t, smyk(99.))
    posadka("E", t, on=dict(Usmev=1.2))
    p = PZ(-.2, -16.2, 1.45)                                   # taxík couvá od kamery k BMW: Pepa i zapadlé auto v jednom záběru
    c = (b.W @ V((0, 0, .9))).lerp(a.W @ V((0, 0, .8)), .62)
    kam_(p, c, 48 - 6 * dil("e7", t), 0, .01, t), nasvit(p, c, 1300, d=8, v=4)


def e8(t):                                                     # škubnutí: BMW vyletí jako zátka od šampaňského
    a, b = _tah(t, vytazene(t))
    posadka("E", t, ja=dict(Udiv=1.5 * w(t, T_LANO, 99, .06)), on=dict(Usmev=1.5, Udiv=.8), pn=dict(R=(-.60, -.2, .98), Rd=(0, 0, 1)) if t > T_LANO else None)
    vybuch_snehu(t, T_LANO + .05, PZ(B_ZAP, .8, .5), 1.25)
    if t > T_LANO + .06:
        u = t - T_LANO - .06
        CEPICE.matrix_world = T(*PZ(B_ZAP - .6 * u, 1.2, 1.6 + 2.2 * u - 4.9 * u * u)) @ R4(120 * u, "X")
    p = PZ(6.6, -6.4, 1.6)
    c = (b.W @ V((0, 0, .8))).lerp(a.W @ V((0, 0, .9)), .62)
    kam_(p, c, 50 + 10 * w(t, T_LANO, 99, .3), -4, .012 + .09 * w(t, T_LANO, T_LANO + .05, .03, .3), t * 6), nasvit(p, c, 1500, d=9, v=4.5)


def f1(t):                                                     # FPV dron: prosviští mezi auty v poslední vracečce
    jede("f1", t, sila=1.2)
    u = dil("f1", t)
    F, G = ram(DC.auto(k(t, (47.35, 334), (49.2, 374, "l")), 0)), ram(DC.auto(k(t, (47.35, 350), (49.2, 384, "l")), 0))
    p = F @ V((-3.0 + 2.6 * u, 0, 2.6 - 1.4 * u))
    kam_(p, G @ V((0, 0, .7)), 60, 26 * math.sin(u * 6.28) * (1 - .3 * u), .02, t), nasvit(p, AUTA["E"].W.translation, 1500, d=9, v=5)


def f2(t):                                                     # tři auta bokem proti Ještědu
    jede("f2", t, sila=1.1, kour=.5)
    u = dil("f2", t)
    F = ram(DC.auto(k(t, (48.6, 362), (50.35, 384.8, "l")), 0))
    p = F @ V((2.0 - 2.4 * u, -1.5, 4.0 + .8 * u))
    jested_blize(1.12)
    kam_(p, AUTA["E"].W @ V((0, 0, 3.4 + 1.6 * u)), 62, 0, .02, t), nasvit(p, AUTA["E"].W.translation, 1400, d=9, v=5)
    MLHA.nodes["dosah"].inputs[1].default_value = 260.


def g1(t):                                                     # dron shora: auta píšou driftem 2027, sedmičku dojede kapr po břiše
    for z in "ETM":
        a = AUTA[z]

        def f(q, z=z):
            u, (x, y), yaw, d = na_roku(z, q)
            jed = T_ROK[z][0] < q < T_ROK[z][1] + .1
            return {**stoji(400), "x": x, "y": y, "z": VYSKA + .05, "yaw": yaw + 32 * jed, "smer": yaw, "uhel": 32. * jed, "klop": 0., "pricny": 0., "rizeni": -28. * jed, "v": 9. * jed, "sprej": float(jed), "s": u * d, "prokluz": 1.8}
        if not hasattr(a, "_g"):
            a._g = f
        a._fn = "g1"
        a.poza(a._g(t), neon=2.2), a.sneh(a._g, t, 1.2, .8), STOPY[z].set(na_roku(z, t)[0]), posadka(z, t)
    u, (x, y), yaw, _ = na_roku("K", t)
    STOPY["K"].set(u)
    KAPR.poza(T(x, y, VYSKA + .05) @ R4(yaw) @ Matrix.Scale(3.1, 4) @ T(0, .1, -.29), telo=2, hlava=(0, 6, 0), ohyb=26, faze=t * 22, pusa=.9, vicko=0., mav=sin(t, 24))
    c = V((*VRCH, VYSKA))
    q = IN(min(1, dil("g1", t) * 1.15))
    kam_(c + V((-.1, -9 - 6 * (1 - q), 44 + 6 * q)), c + V((-.1, 1.2, 0)), 60, k(t, (49.75, 16), (51.6, 0)), .02, t)
    vypln(c + V((-16, -14, 16)), c, 9000, "#FFB0E0", 9), vypln(c + V((17, 15, 15)), c, 9000, "#8FC4FF", 9, 1)
    O["Vypln0"].data.size = 9


# ---------------------------------------------------------------------------- finále pod Ještědem
CX, CY = VRCH[0], VRCH[1] - 13.5
FIN = {M: (-.98, .10, 8), J: (.98, .05, -8), K: (.34, -.28, -3), P: (-1.86, .55, 16)}


def finale(t, zz="EMT", lidi=(J, M, K, P, A)):
    for z, x, y, yw in (("M", -3.9, 4.6, -24), ("E", 3.9, 4.6, 24), ("T", 0., 6.6, 0)):
        if z in zz:
            AUTA[z].poza({**stoji(400), "x": CX + x, "y": CY + y, "z": VYSKA + .04, "yaw": yw, "smer": yw, "klop": 0., "pricny": 0.}, neon=1.5, kuzel=False, sviti=.35)
    for i, z in enumerate("ETM"):
        STOPY[z].set(1)
    for q in lidi:
        if q is A:
            hraj(A, dict(kde=(CX - .30, CY - .55, VYSKA + .03), yaw=0, akce=("Sed", 60), hl=(0, -8, 0)), **tvar(t, "A"))
            continue
        x, y, yw = FIN[q]
        ru = w(t, 53.35 + .08 * x, 54.7, .2, .25)
        d = stoj(q, CX + x, CY + y, yw, bend=-3 * ru)
        d["hip"] = (d["hip"][0], d["hip"][1], d["hip"][2] + .02 * abs(sin(t, 9)) * ru)
        h = {J: 1.98, M: 1.86, K: 1.27, P: 1.95}[q]
        for s, sg in (("L", 1), ("R", -1)):
            if ru > 0:
                g = tuple(R4(yw) @ V((sg * .34, -.05, h)))
                d[s] = tuple(V(d.get(s) or (CX + x + sg * .3, CY + y, .9)).lerp(V((CX + x + g[0], CY + y + g[1], g[2])), ru))
                d[s + "d"] = tuple(V((0, 0, -1)).lerp(V((sg * .1, 0, 1)), ru))
        c = {J: "J", M: "M", K: "K", P: "P"}[q]
        hraj(q, d, T(0, 0, VYSKA + .03), hlava=(0, -10 * ru), **tvar(t, c, 1.))
    palba(t), jested_blize(.80)
    vypln((CX - 3.4, CY - 5.0, VYSKA + 3.2), (CX, CY, VYSKA + 1.1), 230, "#FFE2C0", 2.2), vypln((CX + 4, CY + 3, VYSKA + 3.4), (CX, CY, VYSKA + 1.2), 330, "#A9B8FF", 2.2, 1)
    MLHA.nodes["dosah"].inputs[1].default_value = 300.


def g2(t):
    finale(t)
    u = IN(dil("g2", t))
    kam_((CX + .1, CY - 5.6 - .9 * u, VYSKA + .85), (CX, CY + 2, VYSKA + 2.6 + 1.5 * u), 62, 0, .006, t)
    stitek("2027", t, 53.30, 54.84, .36, .10, "zl", False, 0, 0, True)


def g3(t):                                                     # Pepa: „A ať vám to jede!“
    finale(t, lidi=(P, J, M, K))
    x, y = CX + FIN[P][0], CY + FIN[P][1]
    kam_((x - .25, y - 2.2 + .2 * dil("g3", t), VYSKA + 1.45), (x + .10, y, VYSKA + 1.52), 40, 0, .004, t)


def g4(t):                                                     # Kuba do kamery: „A s kým byste jeli vy?“
    finale(t, lidi=(K, J, M))
    x, y = CX + FIN[K][0], CY + FIN[K][1]
    kam_((x - .1, y - 1.75 + .25 * dil("g4", t), VYSKA + 1.02), (x, y, VYSKA + 1.10), 42, 0, .003, t)


def g5(t):                                                     # Arny: „Já jdu dolů pěšky.“ a z kraje vykoukne Patrik
    finale(t, lidi=(A, K))
    x, y = CX - .30, CY - .55
    kam_((x - .02, y - 1.55, VYSKA + .42), (x + .02, y, VYSKA + .46), 40, 0, .002, t)
    v = IN(min(1, max(0, (t - 58.72) / .32)))
    if v > 0:
        patrik(t, 0, w(t, 58.98, 99, .2), mrk(t, 59.5), (18, 0), M=T(x + .60 - .26 * v, y - .16, VYSKA + .03) @ R4(-10))


def h1(t):                                                     # „Jardo? Zatáhl jsi ručku?“ – za nimi se tiše rozjede BMW a projede kolem
    finale(t, "MT", lidi=(P, M))
    AUTA["E"].poza({**stoji(400), **DC.ujizdi(t)}, kuzel=False, sviti=.35)
    o = w(t, 60.2, 99, .3)                                     # Kuba kouká na auto, pak na Jardu; Jarda se usmívá do kamery
    auto_ = w(t, 60.95, 61.75, .25, .25) + w(t, 63.0, 99, .2)
    hraj(K, stoj(K, CX + FIN[K][0], CY + FIN[K][1], 10), T(0, 0, VYSKA + .03), hlava=(18 * o + 26 * auto_, -14 * o + 12 * auto_), **tvar(t, "K", .2, Udiv=.7 + .5 * auto_))
    ja = DC.S(24)
    hraj(J, stoj(J, CX + FIN[J][0], CY + FIN[J][1], -8, L=(CX + 1.42, CY - .24, 1.02), R=(CX + .62, CY - .24, 1.02)), T(0, 0, VYSKA + .03), hlava=(-34 * w(t, ja - .25, 99, .2), 10 * w(t, ja - .25, 99, .2)), **tvar(t, "J", 1.1))
    q = dil("h1", t)
    kam_((CX - .10, CY - 4.3 + .3 * q, VYSKA + 1.25), (CX + 1.12 + .12 * q, CY + 1.2, VYSKA + 1.16), 47, 0, .004, t)


def h2(t):                                                     # „Nééé! Stůůůj!“ – auto mizí z kopce, Jarda za ním
    finale(t, "", lidi=(K, A, M, P))
    a = AUTA["E"]
    a.poza({**stoji(400), **DC.ujizdi(t)}, kuzel=True, sviti=.8)
    u = max(0., t - 64.12)
    d = 4.3 * max(0, u - .18) - .5 * (1 - math.exp(-3 * max(0, u - .18)))
    P_, _ = DC._sj
    dr = lambda q: (CX + .98 + 1.0 * IN(min(1, max(0, q) / 4)) - 1.6 * IN(min(1, max(0, q - 4) / 8)), CY + .05 - q, 0)
    o = jdi(J, max(0., d), dr, 2.0, .36, .28, .03, 0, J.sire * .75, pitch=9, bend=13, hlava=(0, -10))
    for s, sg in (("L", 1), ("R", -1)):                        # běží s rukama nad hlavou
        o[s] = tuple(V(o["hip"]) + V((sg * .42, -.30, 1.12 + .10 * sin(t, 15 + sg))))
        o[s + "d"], o[s + "p"] = (sg * .15, -.2, 1), (sg, 0, 0)
    hraj(J, o, T(0, 0, VYSKA + .03), **tvar(t, "J", 0., Udiv=1.6))
    kam_((CX + 1.0, CY + 3.6 - .5 * dil("h2", t), VYSKA + 2.05), (CX + .9, CY - 8, VYSKA + .55), 50, 0, .02, t * 2)
    vypln((CX + 3.4, CY + 3.0, VYSKA + 3.6), (CX + .8, CY - 5, VYSKA + .8), 900, "#FFE2C0", 2.5)


def nastav(T_):
    n, t = vnitrni(T_)
    uklid()
    for o in (ZAVEJ, CEPICE, LANO, *HVEZDY):
        o.hide_render = True
    VYB.set([], []), VYB2.set([], [])
    for nap, d in STIT.values():
        nap.hide_render = d.hide_render = True
    patrik(t, 0, .2)
    for q in SKLO_E:
        q.material = OKNO_E
    for i, o in enumerate(OHNE_M):
        o.rotation_euler, o.scale = (0, 0, t * 3 + i), (1, 1, 1 + .18 * sin(t, 17 + i, i))
    globals()[n](t)
    vystraha(t)
    for a in AUTA.values():
        a.ustup()
    SNEZI.set(T_)
    sc.world.node_tree.nodes["cas"].outputs[0].default_value = T_


jadro3d.KONEC = KONEC_F
sc.cycles.sampling_pattern = "TABULATED_SOBOL"                # modrý šum si s persistentními daty občas nesl vzorek z minulého snímku a sníh zrnil
sc.view_settings.view_transform, sc.view_settings.exposure = "ACES 2.0", .75        # měkký náběh světel: reflektory nepřepálí sníh


if __name__ == "__main__":
    a_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0", "1"]
    renderuj(nastav, int(a_[0]), int(a_[1]))
