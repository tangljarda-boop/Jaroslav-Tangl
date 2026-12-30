"""Zvuk, titulky a složení filmu „Skotsko: kdo vejde první“: python3 snezitko_sk_zvuk.py [složka se snimky/]

Hudba: lidový „Valčík na rozloučenou“ (Auld Lang Syne) a vlastní pochod, reel a kocouří motiv; dudy, bubny, housle i harfa jsou spočítané.
"""
import os
import sys

import snezitko_sk_cas as c
from snezitko_sk_cas import (DARY, E, KONEC, S, T_ARNY, T_BUM, T_HOD, T_KLOB, T_KON, T_KOULE, T_L1, T_L31, T_MUZ, T_OHEN, T_PAD, T_PULNOC, T_SEDL, T_SPUNT, T_STOP, T_TLAP, T_TMA, T_TMV, T_UKLOUZ, T_VIK, T_VITR,
                             T_VYS, T_VZLET, T_ZBLUNK, Z, ZAC, slovo, uhel_v)
from snezitko_zvuk import *            # noqa: F401,F403

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "skotsko_out"))
VALCIK = [(67, 1), (72, 1.5), (72, .5), (72, 1), (76, 1), (74, 1.5), (72, .5), (74, 1), (76, 1), (72, 1.5), (72, .5), (76, 1), (79, 1), (81, 3),
          (81, 1), (79, 1.5), (76, .5), (76, 1), (72, 1), (74, 1.5), (72, .5), (74, 1), (76, 1), (72, 1.5), (69, .5), (69, 1), (67, 1), (72, 3)]
REEL = [69, 76, 73, 76, 74, 76, 73, 71, 69, 73, 76, 81, 79, 76, 74, 73, 67, 74, 71, 74, 76, 74, 71, 67, 69, 73, 71, 67, 69, 69, 73, 76]
POCHOD = [(69, 1.5), (71, .5), (73, 1), (76, 1), (78, 1.5), (76, .5), (73, 1), (69, 1), (71, 1.5), (73, .5), (71, 1), (67, 1), (69, 2), (76, 2)]
posun = lambda r, o: [(n + o, d) for n, d in r]


def dudak(t, doba, rada, gain, az, brucak=1.):
    """Dudy: bručák pod celou melodií a před každým tónem krátká ozdoba."""
    if brucak:
        for n, q in ((45, .55), (57, .38)):
            add(hudba, t, dudy(nota(n), az - t), gain * q * brucak)
    for n, d in rada:
        if t >= az - .06:
            break
        L = min(d * doba, az - t)
        add(hudba, t, dudy(nota(79 if n != 79 else 81), .04), gain * .7), add(hudba, t + .03, dudy(nota(n), max(.05, L - .03)), gain)
        t += d * doba


def kapela(t0, az, gain, doba=.25):
    """Pochodové bubny: velký buben a vířivý bubínek."""
    for i, t in enumerate(np.arange(t0, az - .05, doba / 2)):
        j = i % 16
        if j in (0, 6, 8):
            buben(t, gain * 7, 54, .34)
        if j not in (1, 5, 9):
            add(hudba, t, sum_(.06, 900, 8000) * np.exp(-cas(.06) * 60), gain * (2.4 if j in (4, 12) else 1.1))


def reel(t0, az, gain, doba, nastroj=housle, o=0, buk=True):
    """Rychlý skotský reel: housle nebo dudy a kopák."""
    for i, t in enumerate(np.arange(t0, az - .04, doba)):
        add(hudba, t, nastroj(nota(REEL[i % 32] + o), doba * 1.1), gain * (1.25 if i % 4 == 0 else .85))
        if buk and i % 4 in (0, 3):
            buben(t, gain * (5 if i % 4 == 0 else 3), 70, .2)
        if buk and i % 4 == 2:
            sust(t, gain * 1.6)


def kocour(t0, az, gain, doba=.34):
    """Arnyho motiv: líné pizzicato v dudácké stupnici."""
    i, t = 0, t0
    while t < az - .05:
        add(hudba, t, pizz(nota((45, 52, 57, 52, 43, 50, 55, 50)[i % 8]), .5), gain * (1.5 if i % 4 == 0 else 1.))
        i, t = i + 1, t + doba
    noty(t0 + doba * 2, doba, [(69, 1), (67, .5), (69, .5), (73, 2), (64, 2)], gain * .9, brnk, az)


def ovce(t, gain, d=.62):
    """Méééé."""
    x = cas(d)
    f = np.interp(x / d, (0, .12, .8, 1), (350, 415, 395, 330)) * (1 + .055 * np.sin(2 * np.pi * 11 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h) * a for h, a in ((1, .5), (2, .9), (3, 1), (4, .8), (5, .4), (6, .3), (7, .2)))
    add(efekty, t, s * (.55 + .45 * np.sin(2 * np.pi * 11 * x + 1)) * obal(d, .04, .12), gain * .4)


def kvak(t, gain, f=300):
    """Gumová kachnička."""
    hlasek(t, (f, f * 1.25, f * .85), .17, gain, (1100, 2300), .5, 16)


def kroky(t0, t1, krok, gain, f=130):
    for i, u in enumerate(np.arange(t0, t1, krok)):
        dopad(u, gain, f + 24 * (i % 2), .09)


def fuk(t, gain, d=.40):
    """Chytne pochodeň."""
    add(efekty, t, sum_(d, 90, 1400) * np.exp(-cas(d) * 9) * np.minimum(1, cas(d) * 40), gain), add(efekty, t, sum_(d, 1800, 6000) * np.exp(-cas(d) * 16), gain * .35)


def praska(t0, t1, gain):
    """Oheň: tiché hučení a praskání."""
    d = t1 - t0
    add(efekty, t0, sum_(d, 70, 480) * (.75 + .25 * np.sin(cas(d) * 9)) * obal(d, .08, .10), gain)
    for _ in range(int(d * 9)):
        cvak(rng.uniform(t0, t1 - .05), gain * rng.uniform(.6, 2.6), rng.uniform(900, 2600))


def krouzi(t0, t1, uhel, gain):
    """Ohnivá koule prolétá kolem hlavy: hukot v rytmu otáčení."""
    x = cas(t1 - t0)
    a = np.interp(np.arange(0, t1 - t0 + .02, .01), np.arange(0, t1 - t0 + .02, .01), [uhel(t0 + u) for u in np.arange(0, t1 - t0 + .02, .01)])
    m = np.clip(np.sin(np.interp(x, np.arange(len(a)) * .01, a)), 0, 1) ** 2
    add(efekty, t0, sum_(t1 - t0, 110, 1500) * (.15 + .85 * m) * obal(t1 - t0, .05, .05), gain)


def zvuky():
    a, b = {n: q[0] for n, q in Z.items()}, {n: q[1] for n, q in Z.items()}
    add(efekty, 0, sum_(KONEC, 60, 300), .005), vitr(0, a["a4"], .030), vitr(T_PAD, a["d1"], .014), vitr(a["d1"], a["e1"], .028), vitr(a["e1"], a["f2"], .016)
    # A1: Kuba běží, dlaň na čele, nohy běží dál
    kroky(0, T_STOP - .02, .085, .10, 120), nahani(0, T_STOP, .06, 160, 900), plesk(T_STOP, .60), dopad(T_STOP, .30, 90, .25), boing(T_STOP + .02, .16, 170), rana_orchestru(T_STOP, (45, 57, 61, 64), .050, .35)
    kroky(T_STOP + .10, T_STOP + .82, .065, .055, 190), vrz(T_STOP + .10, .60, .04, 900, 1300)
    for i, n in enumerate((57, 61, 64, 67, 64, 61)):
        add(hudba, .82 + .20 * i, pizz(nota(n), .5), .18)
    # A2: špička přes práh, lampa
    for i, n in enumerate((45, 52, 57, 52, 46, 53)):
        add(hudba, a["a2"] + .06 + .26 * i, pizz(nota(n), .5), .22)
    vrz(T_BUM - .62, .40, .09, 150, 240), cvak(T_BUM - .16, .24, 2300), sklouz(T_BUM - .15, .14, 1500, 600, .06)
    dopad(T_BUM, .40, 130, .3), rana(T_BUM, .12, 1400), rana(T_BUM + .02, .07, 2300), boing(T_BUM + .02, .16, 120), cinkot(T_BUM + .06, .035, (3136, 2637, 2093, 1760), .06), rana_orchestru(T_BUM, (45, 51, 57, 60), .045, .4)
    for i in range(7):                                          # žárovka přeskakuje
        cvak(T_BUM + .10 + .06 * i, .05, 3200)
    for i, n in enumerate((44, 43, 42, 41)):
        add(hudba, T_BUM + .30 + .20 * i, pizz(nota(n), .6), .24)
    # A3: kocour, otázka, sněžítko
    g, tr = a["a3"], S(5) + .16
    kocour(g, S(4), .12, .30), hlasek(g - .02, (300, 340, 280), .16, .03, (900, 2100), .3, 10)
    svist(S(5) - .50, .40, .14), noty(S(4) + .30, .17, posun(VALCIK[:9], 5), .10, hrac, a["a4"])
    for t in np.arange(tr, a["a4"] + .02, .08):
        add(efekty, t, sum_(.07, 3800, 11500) * np.exp(-cas(.07) * 45), .10), cinkot(t, .010, (rng.choice((2637, 3136, 3520, 4186)),))
    # A4: vcucne je, i lampu
    g = a["a4"]
    sbor(g - .25, 1.6, .032, (45, 57, 61, 64, 69, 73, 76)), nahani(g - .1, 1.3, .035, 160, 1000)
    for i, u in enumerate((.52, .76, .98)):
        sklouz(g + u - .02, .36, 260 + 60 * i, 1500 + 300 * i, .075), lup(g + u + .34, .24, 420, 1500)
    hlasek(g + 1.02, (620, 900, 760), .20, .055, (1500, 2900), .2), vrz(g + 1.06, .24, .08, 260, 520), sklouz(g + 1.28, .17, 420, 2100, .08), lup(g + 1.45, .26, 420, 1700)
    dopad(T_KLOB, .26, 200, .16), rana(T_KLOB, .06, 1500), cinkot(T_KLOB + .02, .03, (1760, 2349))
    # B1: dopad mezi Skoty, dudy spustí a ztichnou
    g = a["b1"]
    svist(g, .32, .20, 300, 3000), sklouz(g, .30, 1300, 300, .055)
    for u in (T_PAD - .04, T_PAD, T_PAD + .08):
        dopad(u, .30, 88, .22), latka(u, .28, .16, 700, 6000)
    x = cas(.30)
    add(hudba, T_PAD - .20, sum(dudy(nota(n), .30) for n in (45, 57)) * x / .30, .05)      # měch se nafoukne
    dudak(T_PAD + .10, .11, [(n, 1) for n in (69, 73, 76, 81)], .055, S(6) - .04), desky(S(6) - .06, .20, .20), sum_davu(T_PAD, b["b3"], .014)
    for i, n in enumerate((57, 56, 55, 54)):
        add(hudba, S(6) + .30 + .22 * i, pizz(nota(n), .5), .18)
    # B2: poryv větru a kachničky
    dudak(a["b2"], .125, [(n, 1) for n in REEL], .034, T_VITR + .02), kapela(a["b2"], T_VITR, .020)
    svist(T_VITR - .10, 1.2, .30, 200, 2400), latka(T_VITR, .95, .16, 500, 4200, 22)
    for i in range(4):
        kvak(T_VITR + .22 + .17 * i, .11, 300 + 40 * (i % 2))
    smich(T_VITR + .45, b["b2"] + .1, .030), pokrik(T_VITR + .30, .012)
    # B3: listy kalendáře, stěhování
    dudak(a["b3"], .125, [(n, 1) for n in REEL[8:] + REEL], .028, S(9) - .10), kapela(a["b3"], S(9) - .10, .022)
    for u in (T_L31, T_L1):
        add(efekty, u, sum_(.26, 900, 8000) * obal(.26, .02, .08) * (.5 + .5 * np.sign(np.sin(cas(.26) * 260))), .24), svist(u + .16, .40, .12, 600, 4200), cinkot(u + .24, .035, (2093, 2637))
    pokrik(T_L1 + .12, .016, .45), kroky(S(9) - .75, S(9), .085, .12, 100), svist(S(9) - .5, .45, .16), vrz(S(9) - .02, .20, .10, 700, 380), dopad(S(9) + .10, .26, 92, .2), dopad(S(9) + .18, .22, 110, .2)
    rana_orchestru(S(9), (57, 61, 64, 69), .045, .5)
    # C1: tma a vlna pochodní, pochod
    g = a["c1"]
    for i, n in enumerate((57, 52, 48, 45)):
        add(hudba, g + .05 + .30 * i, struna(nota(n), 1.2), .16)
    kroky(g, T_TMA, .30, .07, 84), cvak(T_TMA, .40, 480), dopad(T_TMA, .30, 60, .3), sklouz(T_TMA, .26, 420, 70, .06)
    for i in range(16):                                         # od brány k nám
        fuk(T_OHEN + .62 * i / 15, .10 + .016 * i)
    rana_orchestru(T_OHEN + .10, (45, 57, 64, 69, 73, 76), .055, .8), sbor(T_OHEN + .1, 1.5, .040, (45, 57, 64, 69, 73, 76))
    dudak(T_OHEN + .12, .235, POCHOD, .070, a["d1"], 1.1), kapela(T_OHEN + .12, a["d1"], .040, .235), praska(T_OHEN + .3, a["d1"], .020), sum_davu(T_OHEN + .3, a["d1"], .016)
    # C2: párek
    g = a["c2"]
    add(efekty, g + .1, sum_(b["c2"] - g - .1, 3200, 9500) * (.6 + .4 * np.sin(cas(b["c2"] - g - .1) * 47)), .030), hlasek(S(12) - .30, (240, 300, 260), .22, .04, (800, 1900), .2, 9)
    # D1: ohnivé koule
    g = a["d1"]
    for i in range(3):
        krouzi(g, b["d1"], lambda t, i=i: 2 * np.pi * (1.15 + .12 * (i % 2)) * t + 1.7 * i, .15 - .03 * i)
    kapela(g, T_VZLET - .3, .034, .235), dudak(g, .235, POCHOD[4:] + POCHOD, .050, a["d2"], 1.), praska(g, a["e1"], .022), sum_davu(g, a["d4"], .018), pokrik(g + .15, .014)
    # D2–D3: táta vrtulník
    fuk(a["d2"] + .02, .30), pokrik(a["d2"] + .3, .012), krouzi(a["d2"], T_VZLET, uhel_v, .30)
    krouzi(T_VZLET - .1, b["d3"], uhel_v, .46), nahani(a["d3"], b["d3"] - a["d3"], .07, 150, 1300), bubinek(a["d3"], b["d3"], .040), lup(T_VZLET, .24, 260, 900), sklouz(T_VZLET, .85, 300, 1500, .055, .03)
    # D4: koule do moře, táta na padáku
    for i, t in enumerate(T_HOD):
        svist(t, .66, .16, 300, 2600)
        add(efekty, t + .72, sum_(.60, 2600, 9500) * np.exp(-cas(.60) * 6), .14), lup(t + .72, .20, 200, 520)
    p0 = T_KOULE - .5
    dopad(p0 - .06, .26, 120, .2), latka(p0, T_ZBLUNK - p0 - .34, .13, 300, 2600, 13), noty(p0, .20, [(76, 1), (73, 1), (71, 1), (69, 1)], .06, housle, T_ZBLUNK - .3)
    sklouz(T_ZBLUNK - .34, .32, 1300, 240, .10)
    x = cas(1.1)
    dopad(T_ZBLUNK, .55, 58, .5), add(efekty, T_ZBLUNK, sum_(1.1, 250, 6500) * np.exp(-x * 5.5) * np.minimum(1, x * 60), .50)
    for i in range(12):
        lup(T_ZBLUNK + .18 + .05 * i + rng.uniform(0, .03), .08, 380 + 60 * (i % 4), 900 + 90 * (i % 5))
    # E1: půlnoc, ovce, ohňostroj, Valčík na rozloučenou
    t = T_PULNOC
    uder(t, .34, 262., 1.8), cvak(t - .02, .2, 900), ovce(t + .08, .34), rana_orchestru(t, (45, 57, 64, 69, 73), .055, .7), sum_davu(t + .1, a["e2"], .020), pokrik(t + .2, .020, .6)
    for i in range(24):
        u = t + .42 * (i + 1)
        raketka(u - .34, .020, .3), vybuch(u, .080 if u < a["e2"] else .045, True, 5)
    noty(t + .85, .30, posun(VALCIK, -3), .060, dudy, a["f1"]), noty(t + .85, .30, posun(VALCIK, -15), .110, struna, a["f1"]), noty(t + .85, .30, posun(VALCIK, -3), .035, housle, a["f1"])
    for n, q in ((45, .5), (57, .3)):
        add(hudba, t + .85, dudy(nota(n), S(19) - t - .9), .04 * q)
    z = S(19) - .30
    latka(z, .40, .20, 900, 7000), dopad(z + .42, .10, 300, .08)
    for i, u in enumerate((T_VYS, T_TMV, T_MUZ)):
        vrz(u, .12, .09, 1500, 1900), cinkot(u + .10, .06, (1760 * 2 ** (i / 6), 2637 * 2 ** (i / 6)))
    # E2: Dobrý večer (mokrý hrdina)
    g = a["e2"]
    noty(g + .04, .16, [(57, 1), (61, 1), (64, 1), (69, 3)], .10, trubka, b["e2"]), mlask(g + .02, .16, 2, .14)
    for i in range(9):
        lup(g + .1 * i + rng.uniform(0, .05), .06, 700, 1300)
    for u in (g + .30, g + .36, g + .62, g + .68):              # krab
        kastanety(u, .10)
    # E3, E4: a proč ne já? Viking
    for i, n in enumerate((61, 60, 59)):
        add(hudba, a["e3"] + .10 + .22 * i, pizz(nota(n), .6), .20)
    noty(T_VIK - .02, .22, [(45, 2), (52, 3)], .16, trubka, S(23) - .1), noty(T_VIK - .02, .22, [(33, 2), (40, 3)], .12, trubka, S(23) - .1), dopad(T_VIK, .34, 70, .3), lup(T_VIK, .22, 300, 1100), latka(T_VIK, .3, .12, 700, 5000)
    kapela(T_VIK, S(23) - .15, .030, .22)
    noty(S(23) - .05, .17, [(76, 1), (73, 1), (69, 1), (73, 1), (76, 2), (81, 2)], .10, hrac, a["f1"]), cinkot(S(23) + .2, .04, (2637, 3136, 3951))
    # F1: dary se vrší
    g = a["f1"]
    for i, t in enumerate(np.arange(g + .05, a["f2"] - .1, .25)):
        add(hudba, t, pizz(nota((45, 52, 57, 52, 47, 54, 59, 54, 49, 56, 61, 56)[i % 12] + (i // 12) * 5), .4), .16)
    zv = ((lambda t: (dopad(t, .30, 120, .18), krup(t, .12))), (lambda t: [sust(t + .05 * i, .05) or cvak(t + .05 * i, .06, 4200) for i in range(4)]), (lambda t: (dopad(t, .20, 170, .12), latka(t, .12, .10))),
          (lambda t: (plesk(t, .16), dopad(t, .22, 140, .14))), (lambda t: (rana(t, .12, 2100), cinkot(t + .02, .06, (1568, 2093)), dopad(t, .16, 160, .1))))
    for i, (t, f) in enumerate(zip(DARY, zv)):
        svist(t - .10, .14, .12), f(t + .06), add(efekty, t + .10, skrinka(nota((69, 71, 73, 76, 81)[i]), .6), .10), vrz(t + .10, .16, .03 + .01 * i, 190, 150)
    lup(T_KON - .10, .20, 420, 1300), rana(T_KON + .06, .16, 3000), rana(T_KON + .09, .08, 4300), hlasek(T_KON + .16, (380, 520, 400), .20, .05, (1100, 2500), .2, 9)
    # F2: závod
    g = a["f2"]
    reel(g, T_UKLOUZ, .075, .095, housle, 0), reel(g, T_UKLOUZ, .030, .095, dudy, 0, False), kroky(g, T_UKLOUZ - .05, .068, .11, 110), kroky(g + .03, T_UKLOUZ - .05, .052, .06, 200)
    # F3: led a špunt
    t = T_UKLOUZ
    desky(t - .02, .14, .14), sklouz(t, T_SPUNT - t - .02, 1700, 380, .10, .03), add(efekty, t + .02, sum_(T_SPUNT - t, 2500, 9000) * obal(T_SPUNT - t, .05, .05), .10), hlasek(t + .02, (700, 1000, 850, 600), .5, .05, (1300, 2700), .4, 10)
    t = T_SPUNT
    dopad(t, .55, 72, .4), lup(t + .01, .50, 1500, 260), boing(t + .03, .30, 95), vrz(t + .06, .50, .12, 210, 150), rana_orchestru(t, (45, 51, 57, 60), .060, .35), latka(t + .3, .4, .05)
    # F4: Arny si projde
    kocour(T_ARNY, S(27) - .05, .13, .28)
    for i, u in enumerate(np.arange(T_ARNY + .10, T_SEDL, .21)):
        cvak(u, .06, 1900 + 200 * (i % 2)), dopad(u, .05, 210, .05)
    vrz(T_ARNY + .3, .3, .05, 200, 170), cvak(S(27) + .10, .16, 700), dopad(S(27) + .10, .16, 180, .1), krup(S(27) + .12, .07), cinkot(E(27) + .02, .06, (1865, 2489, 3136, 3951))
    # G1: král
    g = a["g1"]
    rana_orchestru(g, (45, 57, 61, 64, 69), .070, .6), frkacka(g + .04, .35, .05), noty(g + .06, .16, posun(VALCIK, -3), .085, dudy, a["g3"] - .1), noty(g + .06, .16, posun(VALCIK, -15), .10, struna, a["g3"] - .1), kapela(g + .06, a["g2"], .026, .16)
    cinkot(g + .06, .05, (2093, 2637, 3136, 4186)), praska(g, KONEC, .012), smich(g + .2, g + .8, .020)
    for t in np.arange(g + .1, a["g3"], .628):                  # vějíř
        svist(t, .34, .060, 200, 1400)
    # G2: konzerva na podnose
    g = a["g2"]
    rana(g + .30, .10, 2700), cinkot(g + .32, .05, (2349, 3136)), hlasek(slovo(29, 3) - .32, (420, 560, 470), .24, .045, (1100, 2500), .2, 9), cinkot(slovo(29, 3) + .1, .05, (1760, 2217, 2637, 3520))
    # G3: a kdo k vám?
    for i, n in enumerate((57, 61, 64, 67)):
        add(hudba, a["g3"] + .04 + .17 * i, pizz(nota(n), .5), .22)
    # G4: Arny k objektivu
    g = a["g4"]
    kocour(g, T_TLAP, .13, .18)
    for i, u in enumerate(np.arange(g + .03, S(31), .10)):
        cvak(u, .05, 1900 + 200 * (i % 2))
    dopad(T_TLAP + .26, .30, 120, .2), lup(T_TLAP + .26, .20, 600, 220), svist(T_TLAP, .28, .16, 300, 2400), nahani(T_TLAP + .3, KONEC - T_TLAP - .32, .06, 160, 900)


# ============================================================================ titulky, tabulky s názvy a počítadlo darů
VYSKY = {n: 1440 for n in Z}
VELKA = {(0, 0): 160, (1, 0): 170, (5, 0): 150, (7, 2): 140, (9, 0): 120, (12, 0): 140, (15, 0): 180, (18, 0): 150, (26, 1): 150, (27, 2): 130}


def jmeno(a, b, nazev, podtitul, y=196):
    """Tabulka se jménem slavnosti."""
    return deska(a, b, 128, y - 18, 824, 206, "0A2A5E", "26") + radek(a, b, nazev, y, 96, "FFD23F", nav=VSKOK) + radek(a + .06, b, podtitul, y + 108, 54)


def navic():
    q = {n: v[0] for n, v in Z.items()}
    r = jmeno(slovo(7, 3) - .10, q["b3"] - .06, "HOGMANAY", "skotský silvestr") + jmeno(T_OHEN + .20, S(12) - .10, "EDINBURGH", "průvod s pochodněmi") + jmeno(q["d1"] + .10, q["d2"] - .08, "STONEHAVEN", "ohnivé koule")
    r += jmeno(S(18) + 1.10, S(19) - .32, "FIRST-FOOTING", "první návštěva po půlnoci")
    r += radek(T_VITR + .22, T_VITR + .92, "KVÁK!", 1230, 120, "FFD23F", 800, VSKOK + "\\frz-8") + radek(T_PULNOC + .10, T_PULNOC + .62, "MÉÉÉ!", 560, 170, nav=VSKOK) + radek(T_ZBLUNK + .02, T_ZBLUNK + .42, "ŽBLUŇK!", 300, 190, "8FE3FF", nav=VSKOK + "\\frz7") + radek(T_SPUNT, T_SPUNT + .62, "ŠPUNT!", 1180, 190, "FFD23F", nav=VSKOK + "\\frz-6")
    casy = [*[t - .02 for t in DARY], T_KON, q["f2"] - .05]
    for i, (a, b) in enumerate(zip(casy, casy[1:])):
        r += deska(a, b, 300, 136, 480, 150, "0A2A5E", "26") + radek(a, b, f"DARY {i + 1} / 5", 154, 100, "FFD23F" if i < 5 else "FF8A5C", nav=VSKOK)
    return r


def pripravit():
    zvuky()
    vyrovnat(((T_TMA, T_OHEN, .1), (T_SPUNT + .5, T_ARNY, .4)))
    return hlasy(c, D, VYSKY, VELKA)


if __name__ == "__main__":
    HL, ZI = pripravit()
    slozit(D, HL, ZAC, ZI, navic(), "skotsko")
