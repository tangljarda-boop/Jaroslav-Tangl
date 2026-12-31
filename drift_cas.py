"""Časování, trať a fyzika driftu filmu „Bokem na Ještěd“ pro obraz i zvuk (bez Blenderu).

Trať je křivka do kopce se třemi vracečkami. Úhel driftu vychází z křivosti: auto nejdřív kývne na opačnou stranu (přenos váhy),
pak se utrhne zadek, předek míří dovnitř zatáčky, přední kola ukazují, kam auto opravdu jede, a zadní se protáčejí.
"""
import json
import math
import os

import numpy as np

KONEC, FPS = 66.5, 24
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drift_hlas")
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
VETY = [(v["kdo"], v["text"]) for v in SLOVA]
DEL = [v["dl"] for v in SLOVA]
ZAC = [.25, 5.50, 8.15, 10.92, 12.38, 14.55, 22.92, 24.42, 30.20, 31.80, 33.20, 34.22, 35.46, 36.62, 39.32, 40.34, 43.38, 44.92, 50.95, 53.42, 54.92, 56.10, 57.62, 60.15, 62.62, 64.16]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]
assert all(E(i) <= S(i + 1) + .06 for i in range(len(VETY) - 1)) and E(22) < 59 and E(25) < KONEC, [round(S(i + 1) - E(i), 2) for i in range(len(VETY) - 1)]
# řidič driftu: „Nový podvozek, samosvorný diferenciál, hydraulická ruční brzda a vyztužená karoserie! První testovací…“
T_POD, T_DIF, T_RUC, T_KAR, T_PRV = (slovo(5, n) - .05 for n in (6, 8, 10, 14, 16))
T_JEDEM, T_NARAZ, T_LANO, T_PULNOC = slovo(7, 3) - .04, 41.72, 46.35, 53.20
STRIHY = [("a1", 0.), ("a2", 1.02), ("a3", 3.0), ("a4", 5.40), ("a5", 6.72), ("b1", 7.90), ("b2", 9.42), ("b3", 10.80), ("b4", 12.20), ("c1", 13.02), ("c2", 14.42), ("c3", T_POD), ("c4", T_DIF), ("c5", T_RUC), ("c6", T_KAR), ("c7", T_PRV),
          ("d1", 22.82), ("d2", 24.32), ("d3", T_JEDEM), ("m1", 27.70), ("m2", 28.95), ("p1", 30.10), ("e1", 33.10), ("e2", 36.55), ("e3", 39.26), ("e4", 40.30), ("e5", 41.40), ("e6", 43.22), ("e7", 44.75), ("e8", 45.95),
          ("f1", 47.35), ("f2", 48.60), ("g1", 49.75), ("g2", T_PULNOC), ("g3", 54.84), ("g4", 56.03), ("g5", 57.50), ("h1", 60.), ("h2", 64.10)]              # h1, h2 = nezatažená ručka; ve filmu jsou před g5
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
# delší jízdy: záběr n poběží o tolik sekund déle, další věty a zvuky se posunou; v1 je vložený pohled z BMW na Miatu (vnitřní čas si půjčuje z tiché části)
PRODL = dict(a3=.5, a5=.5, b1=.6, d3=.5, m1=.6, m2=.6, e3=.35, e4=.35, f1=.6, f2=.6)
Z = {n: (a, b + PRODL.get(n, 0)) for n, a, b in ZABERY}
Z["v1"] = (27.90, 29.70)
_poradi = [n for n, _, _ in ZABERY]
_poradi.insert(_poradi.index("m1") + 1, "v1")
_poradi = _poradi[:-3] + ["h1", "h2", "g5"]
FILM, KONEC_F = [], 0.                                         # (záběr, začátek a konec ve filmu, vnitřní začátek)
for _n in _poradi:
    FILM.append((_n, KONEC_F, KONEC_F + Z[_n][1] - Z[_n][0], Z[_n][0]))
    KONEC_F = FILM[-1][2]
KONEC_F = round(KONEC_F, 4)
F0 = {n: a for n, a, _, _ in FILM}


def vnitrni(T):
    """Čas filmu → (záběr, jeho vnitřní čas)."""
    n, a, _, t0 = next(q for q in reversed(FILM) if T >= q[1] - 1e-6)
    return n, T - a + t0


def film(t):
    """Vnitřní čas → čas filmu."""
    return t + F0[zaber(t)] - Z[zaber(t)][0]


assert all(b - a > .6 for _, a, b in ZABERY), [(n, b - a) for n, a, b in ZABERY if b - a <= .6]
zaber = lambda t: next(n for n, a, b in reversed(ZABERY) if t >= a - 1e-6)
# věta, která přechází přes střih, se řídí záběrem, kde končí (tam jsou vidět ústa)
ZAC_F = [S(i) + film(E(i) - .10) - (E(i) - .10) for i in range(len(VETY))]
_f = sorted(zip(ZAC_F, DEL))
assert KONEC_F == 73.5 and all(a + d <= b + .06 for (a, d), (b, _) in zip(_f, _f[1:])), KONEC_F

# ============================================================================ trať: (délka, o kolik stupňů se stočí doleva)
USEKY = [(40, 0), (34, -70), (40, 0), (34.2, 140), (50, 0), (34.2, -140), (50, 0), (34.2, 140), (45, 0), (29, -70), (40, 0)]
DS = .25
_k = np.concatenate([np.full(round(l / DS), math.radians(a) / l) for l, a in USEKY])
DELKA = len(_k) * DS
_th = math.radians(90) + np.cumsum(_k) * DS
_g = np.exp(-.5 * (np.arange(-24, 25) * DS / 2.2) ** 2)
_ks = np.convolve(np.pad(_k, 24, "edge"), _g / _g.sum(), "valid")      # křivost vyhlazená: volant se netočí skokem
SS = np.arange(len(_k)) * DS
_x, _y = np.cumsum(np.cos(_th)) * DS, np.cumsum(np.sin(_th)) * DS
_u = np.clip((SS - 14) / (DELKA - 30), 0, 1)
VYSKA = 42.
_z = VYSKA * (_u + .035 * np.sin(2 * math.pi * _u * 1.) * -1)
_i = lambda a, s: float(np.interp(s, SS, a))
RX, RY, RZ_, RTH, RK = _x, _y, _z, _th, _ks
VRCH = (float(_x[-1]), float(_y[-1]) + 25.)                    # střed plošiny pod Ještědem
R_VRCH, SIRKA = 25., 3.9
JESTED = (VRCH[0], VRCH[1] + 66.)


def draha(s, bok=0.):
    """Bod silnice: x, y, z, směr jízdy (yaw auta), sklon ve stupních; bok = metry doleva od osy. Za koncem pokračuje rovně."""
    q = min(max(s, 0.), DELKA - DS)
    th = _i(_th, q)
    x, y, z = _i(_x, q) + math.cos(th) * (s - q), _i(_y, q) + math.sin(th) * (s - q), _i(_z, q)
    skl = math.degrees(math.atan2(_i(_z, q + 1) - _i(_z, max(0, q - 1)), 2)) if s < DELKA - 6 else 0.
    return x - math.sin(th) * bok, y + math.cos(th) * bok, z, math.degrees(th) + 90, skl


UHEL = 46.                                                     # největší úhel driftu ve vracečce (poloměr 14 m)
_kmax = math.radians(140) / 34.2


def uhel(s, sila=1.):
    """Úhel driftu ve stupních (+ = příď vlevo od směru jízdy); před zatáčkou krátké kývnutí na druhou stranu."""
    a, b = _i(_ks, min(s + 5, DELKA)) / _kmax, _i(_ks, min(s + 17, DELKA)) / _kmax
    f = lambda q: math.copysign(min(1., abs(q) * 1.15) ** .8, q)
    return UHEL * sila * (f(a) - .42 * f(b) * max(0., 1 - 2.2 * abs(a)))


def auto(s, v, bok=0., sila=1., navic=0.):
    """Stav auta na trati: poloha, natočení, řízení, náklon, prokluz. navic = přidaný úhel driftu (rovinky, chyby)."""
    x, y, z, yaw, skl = draha(s, bok)
    be = uhel(s, sila) + navic
    dbe = (uhel(s + 1.5, sila) - uhel(s - 1.5, sila)) / 3 * v     # rychlost otáčení ve stupních za sekundu
    ay = v * v * _i(_ks, min(max(s, 0), DELKA)) + math.radians(dbe) * 1.2      # příčné zrychlení
    skluz = abs(math.sin(math.radians(be)))
    return dict(x=x, y=y, z=z, yaw=yaw + be, smer=yaw, uhel=be, klop=-skl * math.cos(math.radians(be)), pricny=skl * math.sin(math.radians(be)), naklon=-max(-5.5, min(5.5, ay * .42)),
                rizeni=max(-40., min(40., -be * .92)), v=v, s=s, prokluz=1 + 1.5 * skluz, sprej=min(1., v / 9.) * min(1., .10 + 1.7 * skluz))


# ============================================================================ jízdy: záběr → auto → (s na začátku, rychlost na začátku a na konci, odstup od osy, síla driftu, přidaný úhel nebo funkce času 0–1)
_vln = lambda a, f=1., p=0.: (lambda u: a * math.sin(2 * math.pi * f * u + p))
JIZDY = {
    "a3": {"M": (8, 1.5, 15, 0., 1., _vln(16, 1.15))}, "a4": {"M": (42, 13, 12, .3, 1., 0)}, "a5": {"M": (104, 13.5, 12, -.2, 1., 0)},
    "b1": {"E": (100, 13.5, 11, .2, 1.05, 0)}, "b2": {"E": (120, 11.5, 11, .2, 1.05, 0)},
    "d3": {"M": (151, 1, 13, 1.7, 1., _vln(9, 1.6)), "E": (149, .8, 13.5, -1.7, 1., _vln(-11, 1.4)), "T": (143, .3, 12, 0, 1., _vln(14, 1.2))},
    "m1": {"M": (189, 12.5, 12, .9, 1., 0), "E": (182.5, 12.5, 12, -.3, 1.05, 0), "T": (174.5, 12.5, 12, .4, .92, 0)},
    "v1": {"M": (196, 12, 12.5, .5, 1., 0), "E": (187.5, 12, 12.5, -.3, 1., 0)},
    "m2": {"M": (242, 13, 14, 1.5, 1., _vln(24, .8, .5)), "E": (237.4, 13, 14, -1.1, 1., _vln(26, .8, .1)), "T": (229.5, 13, 14, .3, 1., _vln(24, .8, -.4))},
    "p1": {"M": (234.2, 17, 17, .4, 1., _vln(24, .8, .9)), "E": (228.7, 17, 17, -.6, 1., _vln(24, .8, .5)), "T": (222.8, 17, 17, .1, 1., _vln(24, .8, .1))},
    "e1": {"M": (320, 9, 9, 0, 1., _vln(30, .55, .4))}, "e2": {"E": (318, 11, 12, 0, 1., _vln(34, .75, .2))}, "e3": {"E": (330, 12, 12, 0, 1., lambda u: 20 + 40 * u)}, "e4": {"E": (338, 12, 11, .5, 1., lambda u: 58 + 14 * u)},
    "e6": {"M": (336.5, 7.5, 6.5, 1.4, 1., lambda u: 28 + 6 * math.sin(4 * u))},
    "f1": {"M": (352, 13, 13.5, .7, 1., 0), "E": (345, 13, 13.5, -.5, 1.05, 0), "T": (337, 13, 13.5, .4, 1., 0)},
    "f2": {"M": (386, 13, 12, 1.4, 1., _vln(20, .7, .3)), "E": (380.5, 13, 12, -1.2, 1., _vln(-20, .7, .3)), "T": (372, 13, 12, .1, 1., _vln(22, .7, -.3))},
}


def jizda(n, a, t):
    """Stav auta a (E = BMW, M = Miata, T = taxík) v záběru n; platí i před střihem, aby měl oblak sněhu kde začít. None = auto v záběru nejede po trati."""
    if a not in JIZDY.get(n, {}):
        return None
    s0, v0, v1, bok, sila, nav = JIZDY[n][a]
    t0, t1 = Z[n]
    d, u = t1 - t0, t - t0
    zr = (v1 - v0) / d
    s = s0 + v0 * u + .5 * zr * u * abs(u) if u >= 0 else s0 + v0 * u
    v = v0 + zr * max(0, u)
    return auto(s, v, bok, sila, nav(u / d) if callable(nav) else nav)


PATRIK = (252., 6.9)                                           # králík Patrik se stánkem: místo na trati a odstup od osy (doleva)
# ============================================================================ nápis 2027 stopami ve sněhu: číslice jako tahy (x, y) v metrech od středu plošiny; poslední sedmičku vyjede kapr po břiše
_o = lambda cx, cy, r, a0, a1, n=14, k=1.: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + k * r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
_dva = lambda cx: _o(cx, 3.0, 2.6, 165, -20, 16) + [(cx - 2.7, -5.4), (cx - 1.2, -5.5), (cx + 1.0, -5.5), (cx + 3.0, -5.5)]
ROK = {"E": _dva(-11.4), "T": _o(-3.8, 0, 2.7, 90, 450, 30, 2.08), "M": _dva(3.8), "K": [(8.7, 5.5), (10.5, 5.5), (12.4, 5.5), (14.0, 5.3), (13.2, 3.0), (12.0, 0), (10.8, -3.0), (9.9, -5.6)]}


def hladce(P, n=120):
    """Tah převzorkovaný po délce a dvakrát zaoblený."""
    P = np.array(P, float)
    for _ in range(3):
        P = np.concatenate([P[:1], np.stack([.75 * P[:-1] + .25 * P[1:], .25 * P[:-1] + .75 * P[1:]], 1).reshape(-1, 2), P[-1:]])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    q = np.linspace(0, d[-1], n)
    return np.stack([np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])], 1), float(d[-1])


ROKY = {a: hladce(p) for a, p in ROK.items()}
T_ROK = {"E": (49.55, 51.85), "T": (49.75, 52.05), "M": (49.65, 51.95), "K": (51.95, 52.85)}      # „Dvacet sedm!“ zazní, když je nápis hotový


def na_roku(a, t):
    """Poloha 0–1 na tahu číslice, bod a směr."""
    P, d = ROKY[a]
    t0, t1 = T_ROK[a]
    u = min(1., max(0., (t - t0) / (t1 - t0)))
    u = u * u * (3 - 2 * u) * .35 + u * .65
    i = np.arange(len(P)) / (len(P) - 1)
    b, c = [np.interp([u, min(1, u + .02) if u < .98 else 1., u - .02 if u >= .98 else u], i, P[:, j]) for j in (0, 1)]
    return u, (VRCH[0] + b[0], VRCH[1] + c[0]), math.degrees(math.atan2(c[1] - c[2], b[1] - b[2])) + 90, d


T_ROZJ = 61.35                                                 # Kuba se ptá na ručku a BMW se samo rozjede
_sj = hladce([(VRCH[0] + 3.9, VRCH[1] - 8.9), (VRCH[0] + 4.5, VRCH[1] - 10.3), (VRCH[0] + 3.6, VRCH[1] - 13.6), (VRCH[0] + 2.2, VRCH[1] - 18.), (VRCH[0] + .6, VRCH[1] - 23.), (VRCH[0], VRCH[1] - 27.), (VRCH[0], VRCH[1] - 40.)], 300)


def ujizdi(t):
    """BMW bez řidiče sjíždí z plošiny pod Ještědem zpátky na silnici: pomalu a potichu, pak čím dál rychleji."""
    u = max(0., t - T_ROZJ)
    P, d = _sj
    s = .25 * u + .5 * 1.45 * u * u
    i = np.arange(len(P)) / (len(P) - 1) * d
    b = lambda q: np.array([np.interp(q, i, P[:, 0]), np.interp(q, i, P[:, 1])])
    p, r = b(s), b(s + .4) - b(max(0, s - .4))
    pod = max(0., VRCH[1] - R_VRCH - p[1])                      # za hranou plošiny kopíruje silnici dolů
    z, skl = (VYSKA + .04, 0.) if pod <= 0 else (draha(DELKA - pod)[2] + .04, draha(DELKA - pod)[4])
    yaw = math.degrees(math.atan2(r[1], r[0])) + 90
    return dict(x=float(p[0]), y=float(p[1]), z=z, yaw=yaw, smer=yaw, uhel=0., klop=skl, pricny=0., naklon=0., rizeni=0., v=.25 + 1.45 * u, s=s, prokluz=1., sprej=0.)


def vystraha_sviti(t):
    """Výstražná světla BMW po nárazu: 1,5× za sekundu, polovinu doby svítí."""
    return T_NARAZ + .30 <= t < Z["f1"][0] and (t - T_NARAZ - .30) % .66 < .33


if __name__ == "__main__":
    print("trať", DELKA, "m; konec", [round(q, 1) for q in draha(DELKA)], "x", RX.min().round(), RX.max().round())
    for s_ in range(0, int(DELKA), 12):
        a_ = auto(s_, 12)
        print(s_, "xy", round(a_["x"]), round(a_["y"]), "z", round(a_["z"], 1), "směr", round(a_["smer"]), "úhel", round(a_["uhel"]), "řízení", round(a_["rizeni"]), "náklon", round(a_["naklon"], 1), "klop", round(a_["klop"], 1))
    for i in range(len(VETY)):
        if zaber(S(i)) != zaber(E(i) - .10):
            print("přes střih:", i, VETY[i], zaber(S(i)), "→", zaber(E(i) - .10), "posun", round(ZAC_F[i] - film(S(i)), 2))
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f})", "; ".join(f"{VETY[i][0]}: {VETY[i][1][:40]}" for i in range(len(VETY)) if S(i) < b and E(i) > a), {c: [round(jizda(n, c, q)["s"]) for q in (a, b)] for c in JIZDY.get(n, {})})
