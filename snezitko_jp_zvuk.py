"""Zvuk, titulky a složení filmu „Japonsko: 108 úderů a zlozvyky“: python3 snezitko_jp_zvuk.py [složka se snimky/]

Hudba: lidová „Sakura, Sakura“ (období Edo) a vlastní motivy v japonské stupnici in; koto, šamisen, šakuhači, taiko i chrámový zvon jsou spočítané. Na konci zvou do Skotska dudy s Valčíkem na rozloučenou.
"""
import os
import sys

import snezitko_jp_cas as c
from snezitko_jp_cas import E, GEJZIR, KONEC, S, T_108, T_DOPAD, T_KOUS, T_LAVINA, T_NARAZ, T_PAD, T_PLESK, T_PST, T_TLAPA, UDER, Z, ZAC, pocet, slovo
from snezitko_zvuk import *            # noqa: F401,F403

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "japonsko_out"))
SAKURA = [(69, 1), (69, 1), (71, 2), (69, 1), (69, 1), (71, 2), (69, 1), (71, 1), (72, 1), (71, 1), (69, 1), (71, .5), (69, .5), (65, 2), (64, 1), (60, 1), (64, 1), (65, 1), (64, 1), (64, .5), (60, .5), (59, 2)]
VALCIK = [(67, 1), (72, 1.5), (72, .5), (72, 1), (76, 1), (74, 1.5), (72, .5), (74, 1), (76, 1), (72, 1.5), (72, .5), (76, 1), (79, 1), (81, 3)]
IN_ = (62, 63, 67, 69, 70, 74, 75, 79, 81, 82, 86)             # stupnice in od D
posun = lambda r, o: [(n + o, d) for n, d in r]


def koto(f, d):
    return struna(f, max(.5, min(1.6, d * 1.6)))


def flet(f, d):
    """Šakuhači: dech, náběh odspodu a široké vibrato."""
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 - .05 * np.exp(-x * 14)) * (1 + .011 * np.sin(2 * np.pi * 4.6 * x) * np.clip(x * 2.2 - .5, 0, 1))) / SR
    return (np.sin(ph) + .28 * np.sin(2 * ph) + .10 * np.sin(3 * ph) + .16 * sum_(d, f * .8, f * 3)) * obal(d, .07, .16) * .7


def samisen(t, n, gain, d=.32):
    """Šamisen: krátká struna a ťuknutí trsátka do kůže."""
    add(hudba, t, struna(nota(n), d), gain), add(hudba, t, sum_(.03, 900, 4200) * np.exp(-cas(.03) * 120), gain * .5)


def taiko(t, gain, f=58):
    buben(t, gain, f, .34), add(hudba, t, sum_(.09, 160, 900) * np.exp(-cas(.09) * 42), gain * .45)


def drivka(t, gain, f=1180):
    """Dřívka hjóšigi: suché klapnutí."""
    x = cas(.09)
    add(efekty, t, (np.sin(2 * np.pi * f * x) + .6 * np.sin(2 * np.pi * f * 1.52 * x)) * np.exp(-x * 62), gain)


def zvon(t, gain, d=5.2, f=104.):
    """Chrámový zvon: kláda narazí, hluboký tón se pomalu vlní."""
    x = cas(d)
    s = sum(a * (np.sin(2 * np.pi * f * h * x) + .8 * np.sin(2 * np.pi * (f * h + v) * x)) * np.exp(-x * r) for h, a, r, v in
            ((.5, .5, .35, .3), (1, 1, .55, .9), (1.98, .8, .8, 1.3), (2.44, .5, 1.1, 1.1), (2.76, .42, 1.3, 1.7), (3.92, .30, 2.0, 2.1), (5.3, .16, 3.4, 2.6)))
    add(efekty, t, (s * .42 + 1.1 * sum_(d, 120, 900) * np.exp(-x * 34) + .35 * sum_(d, 1500, 5200) * np.exp(-x * 80)) * np.minimum(1, x * 900) * np.clip((d - x) / .5, 0, 1), gain)


def psst(t, gain, n=14):
    """Celý dvůr naráz: pšššt!"""
    for i in range(n):
        d, x0 = rng.uniform(.42, .75), rng.uniform(0, .10)
        add(efekty, t + x0, sum_(d, rng.uniform(1900, 2900), rng.uniform(6500, 9500)) * obal(d, .03, .28), gain * rng.uniform(.4, 1))


def pisk(t, gain, f=None, d=None):
    """Hlásek malého zlozvyku."""
    f = f or rng.uniform(430, 1050)
    hlasek(t, [(f * .8, f * 1.4, f * 1.1), (f * 1.3, f * .9, f * 1.2), (f, f * 1.5)][int(rng.integers(3))], d or rng.uniform(.10, .22), gain, (1200, 2700), hr=9)


def kocour(t0, az, gain, doba=.34):
    """Arnyho motiv: líné pizzicato v japonské stupnici."""
    i, t = 0, t0
    while t < az - .05:
        add(hudba, t, pizz(nota((38, 45, 50, 45, 39, 45, 51, 46)[i % 8]), .5), gain * (1.5 if i % 4 == 0 else 1.))
        i, t = i + 1, t + doba
    noty(t0 + doba * 2, doba, [(57, 1), (58, .5), (57, .5), (51, 2), (50, 2)], gain * .9, brnk, az)


def uklid(t0, az, gain, doba=.125, o=0):
    """Úklid a závod: šamisen v šestnáctinách, taiko a dřívka."""
    M_ = (62, 62, 74, 62, 63, 62, 75, 74, 67, 67, 79, 67, 70, 69, 67, 63)
    for i, t in enumerate(np.arange(t0, az - .04, doba)):
        j = i % 16
        samisen(t, M_[j] + (5 if i // 16 % 2 else 0) + o, gain * (1.25 if j % 4 == 0 else .8))
        if j in (0, 3, 6, 8, 11, 14):
            taiko(t, gain * (3.2 if j in (0, 8) else 2.0), 62 if j in (0, 8) else 84)
        if j in (4, 12):
            drivka(t, gain * .5)


def zvuky():
    a, b = {n: q[0] for n, q in Z.items()}, {n: q[1] for n, q in Z.items()}
    add(efekty, 0, sum_(KONEC, 60, 300), .006), vitr(T_PAD, a["b3"], .020), vitr(a["e1"], T_DOPAD, .018)
    # A1: oko za lupou, prst na diváka
    rana_orchestru(0, (38, 50, 57, 62, 63), .055, .5), svist(0, .30, .16, 300, 3200), boing(.02, .10, 190), cvak(.29, .10, 800), cvak(.35, .08, 1100)
    svist(.36, .60, .18, 250, 2600), cinkot(.98, .035, (1865, 2489)), svist(1.22, .30, .22, 500, 4500), lup(1.52, .24, 480, 1500), taiko(1.52, .34)
    for i, n in enumerate((50, 51, 57, 58)):
        add(hudba, .36 + .27 * i, pizz(nota(n), .5), .24)
    # A2: ze svetru se to sype; každá věc zní jinak a počítá se
    for t in np.arange(a["a2"] + .02, 2.86, .25):
        add(hudba, t, pizz(nota(45), .4), .20)
    for i in range(5):
        t = 2.92 + .235 * i
        lup(t, .20, 300 + 50 * i, 900 + 120 * i), latka(t, .12, .10)
        (lambda q: (dopad(q, .22, 170, .1), cvak(q, .20, 1400)) if i in (0, 4) else latka(q, .22, .20, 2200, 9000) if i == 1 else plesk(q, .10) if i == 2 else cvak(q, .22, 2300))(t + .36)
        add(efekty, t + .12, skrinka(nota(IN_[2 + i] + 12), .7), .14)
    noty(3.0, .235, [(62, 1), (63, 1), (67, 1), (69, 1), (70, 1.4)], .13, trubka, a["a3"]), smich(3.35, 4.28, .030)
    # A3: sněžítko
    g = a["a3"]
    latka(g, .30, .10), svist(g + .04, .34, .13), noty(g + .10, .20, posun(SAKURA, 12), .10, hrac, a["a4"])
    for t in np.arange(g + .80, g + 1.78, .083):
        add(efekty, t, sum_(.07, 3800, 11500) * np.exp(-cas(.07) * 45), .09), cinkot(t, .010, (rng.choice((2637, 3136, 3520, 4186)),))
    sbor(g + 1.40, 1.7, .034, (50, 57, 62, 63, 67, 69, 74)), nahani(g + 1.5, 1.5, .035, 160, 900), lup(g + 2.04, .16, 400, 1200)
    # A4: vznášejí se a sněžítko je vsrkne jako nudle
    g = a["a4"]
    svist(g + .9, 1.1, .12, 200, 2200), sklouz(g + .95, .5, 300, 620, .035, .06), cinkot(g + 1.0, .03, (2093, 2637, 3136, 4186))
    for i, u in enumerate((1.44, 1.72, 1.98)):
        sklouz(g + u, .40, 260 + 60 * i, 1500 + 300 * i, .075), add(efekty, g + u, sum_(.42, 500, 3200) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 19 * cas(.42)))) * obal(.42, .05, .05), .13), lup(g + u + .42, .24, 420, 1500)
    hlasek(g + 2.02, (620, 900, 760), .22, .055, (1500, 2900), .2), vrz(g + 2.06, .34, .09, 260, 520), sklouz(g + 2.42, .20, 420, 2100, .08), lup(g + 2.62, .28, 420, 1700)
    hlasek(g + 2.64, (150, 125, 96, 80), .26, .13, (520, 1300), .8, 18)      # sněžítko si krkne
    # B1: pád do sněhu, táta zařve, dvůr ho utiší, sníh z brány
    sklouz(a["b1"], .30, 1300, 300, .055), svist(a["b1"], .32, .20, 300, 3000)
    for u in (T_PAD - .02, T_PAD + .08, T_PAD + .14):
        dopad(u, .32, 84, .22), latka(u, .30, .20, 700, 6000)
    krup(T_PAD + .10, .20), krup(a["b1"] + .86, .08)
    noty(T_PAD + .10, .10, [(62, 1), (69, 1), (74, 3)], .12, trubka, T_PST), tympan(T_PAD + .3, .14), rana(T_PST - .30, .05, 2600)
    desky(T_PST - .04, .16, .20), psst(T_PST, .075), latka(T_LAVINA - .72, .70, .16, 200, 2400), vrz(T_LAVINA - .66, .3, .05, 160, 120)
    dopad(T_LAVINA, .46, 60, .5), latka(T_LAVINA, .50, .28, 400, 5200), svist(T_LAVINA - .22, .26, .16, 200, 1500)
    # B2: ticho, koto a šakuhači; sněhulák dostane mrkev
    g = a["b2"]
    noty(g + .05, .42, SAKURA[:6], .115, koto, b["b2"]), noty(g + .9, .84, [(76, 1), (77, .5), (76, 1)], .035, flet, b["b2"])
    for u in np.arange(g + .62, g + 1.30, .17):
        krup(u, .05)
    tm = g + 1.62
    svist(tm - .24, .22, .10, 400, 3000), lup(tm, .30, 700, 1900), cinkot(tm + .02, .035, (1865,)), krup(tm + .24, .10), boing(tm + .12, .06, 150), cvak(tm + 1.05, .07, 900), cvak(tm + 1.14, .07, 1100)
    # B3: velký úklid – doma, ve škole, v práci
    g, ta, tb = a["b3"], slovo(7, 4) - .06, slovo(7, 6) - .06
    uklid(g, S(8) - .05, .036), taiko(g, .36)
    for u in np.arange(g + .05, ta, .21):
        latka(u, .13, .10, 1800, 8000)
    hlasek(g + .35, (430, 520, 400), .30, .035, (900, 2000), .3, 10)
    for u in np.arange(ta, tb, .12):
        vrz(u, .08, .05, 620 + 160 * (int(u / .12) % 2), 760)
    for u in np.arange(tb, b["b3"] - .1, .35):
        latka(u, .24, .15, 1200, 7500)
    # B4: závod – dřívka, rozjezd, skřípění, papírová stěna
    st = S(8) + .60
    for i, u in enumerate((S(8) + .02, S(8) + .30, S(8) + .48, st)):
        drivka(u, .20 + .03 * i, 1180 if i < 3 else 1560)
    uklid(st, T_NARAZ - .06, .042, .095, 2), bubinek(st + .1, T_NARAZ - .1, .022, .05), svist(st + .05, T_NARAZ - st - .1, .13, 300, 2600)
    for i, u in enumerate(np.arange(st, T_NARAZ - .12, .082)):
        dopad(u, .10, 150 + 30 * (i % 3), .06)
    x = cas(max(.2, T_NARAZ - S(9) - .15))                        # brzdy nejsou
    add(efekty, S(9) + .12, np.sin(2 * np.pi * np.cumsum(1750 + 260 * np.sin(x * 21) + 500 * x) / SR) * obal(len(x) / SR, .08, .05) * (.6 + .4 * np.sin(x * 160)), .030)
    svist(T_NARAZ - .30, .28, .20, 300, 3600)
    add(efekty, T_NARAZ, sum_(.55, 700, 9000) * np.exp(-cas(.55) * 7) * (.55 + .45 * np.sign(np.sin(cas(.55) * 210 + 30 * np.sin(cas(.55) * 17)))), .62), dopad(T_NARAZ, .40, 92, .28), plesk(T_NARAZ, .26)
    add(efekty, T_NARAZ + .13, sum_(.16, 1500, 9500) * np.exp(-cas(.16) * 16), .22), sklouz(T_NARAZ + .05, .42, 1200, 300, .05), dopad(T_NARAZ + .50, .24, 70, .25), latka(T_NARAZ + .50, .26, .14, 700, 6000)
    # B5: vyrovnat dluhy i hádky
    g = a["b5"]
    lup(g + .14, .24, 260, 820), latka(g + .08, .34, .14, 1800, 9000), noty(g + .25, .36, posun(SAKURA[6:14], -12), .11, koto, b["b5"])
    for u in (g + .7, g + 1.3, g + 2.2):
        latka(u, .30, .025, 2500, 9000)
    t = T_TLAPA + .05
    svist(S(11) - .5, .30, .10), cinkot(t - .02, .06, (2093, 2637, 3136, 3951)), rana(t + .02, .05, 3300), lup(t + .14, .22, 520, 1500), cinkot(t + .26, .05, (1760, 2217))
    kocour(t + .02, b["b5"], .10, .24)
    # C1: nudle bez konce
    g = a["c1"]
    noty(g, .30, posun(SAKURA, 0), .105, koto, a["c3"]), noty(g + .6, .60, [(76, 1), (77, 1), (76, 2), (72, 1), (71, 2)], .030, flet, a["c3"])
    for i in range(12):
        lup(g + .34 + .09 * i, .05, 420 + 55 * i, 620 + 80 * i)
    sklouz(g + .32, 1.05, 260, 1250, .026, .03)
    srk = lambda t, d, gain, f=300: (add(efekty, t, sum_(d, 600, 3400) * (.45 + .55 * np.sign(np.sin(2 * np.pi * 23 * cas(d)))) * obal(d, .04, .04), gain), sklouz(t, d, f, f * 2.4, gain * .5))
    srk(g + 1.62, .30, .13), lup(g + 1.92, .12, 500, 1300)
    # C2: Kuba saje a saje
    for i, u in enumerate(np.arange(a["c2"] + .02, b["c2"] - .1, .23)):
        srk(u, .20, .085, 330 + 18 * i)
    # C3: let podél nudle až k Arnymu
    g = a["c3"]
    svist(g, 1.5, .15, 250, 2400), svist(g + 1.0, 1.0, .12, 300, 3000)
    for i, u in enumerate(np.arange(g, S(14) - .10, .105)):
        add(hudba, u, struna(nota(IN_[(i * 2 + i // 5) % 11] + (12 if i % 7 == 3 else 0)), 1.2), .13)
    for i, u in enumerate((.45, .85, 1.2, 1.5, 1.8)):
        latka(g + u, .14, .05, 1500, 8000), cinkot(g + u, .012, (1865 + 160 * i,))
    kocour(S(14) - .05, S(15), .115, .26)
    # C4: chramst! Starosti letí k nebi, nudle domů
    t = T_KOUS
    nahani(t - .5, .48, .06, 200, 900), cvak(t, .34, 900), rana(t, .10, 1700), mlask(t, .22, 1)
    x = cas(.7)
    add(efekty, t + .01, np.sin(2 * np.pi * np.cumsum(230 * (1 + .5 * np.sin(2 * np.pi * 17 * x) * np.exp(-x * 5))) / SR) * np.exp(-x * 6), .20)      # prasklá struna
    for i, n in enumerate((62, 67, 69, 74, 75, 79, 81, 86)):
        add(hudba, t + .10 + .07 * i, skrinka(nota(n), 1.6), .10)
    svist(t + .15, .9, .15, 500, 4800), sklouz(t + .25, T_PLESK - t - .27, 380, 1700, .055, .03)
    t = T_PLESK
    plesk(t, .62), dopad(t, .30, 210, .10), boing(t + .02, .20, 240), rana_orchestru(t, (38, 50, 57, 62, 63), .050, .3)
    vrz(t + .30, .50, .10, 260, 520), srk(t + .34, .44, .11, 380), lup(t + .84, .22, 900, 300), smich(t + .12, a["e1"] - .02, .022)
    # E1: první úder, vlna a boule pod kabátkem
    for i, t in enumerate(UDER):
        svist(t - .34, .32, .10, 120, 900), zvon(t, .44 if i == 0 else .30, 5.5 if i == 0 else 3.4)
    add(hudba, UDER[0] + .2, sum(np.sin(2 * np.pi * nota(n) * h * cas(3.6)) / h for n in (50, 57, 62) for h in (1, 2, 3)) * obal(3.6, 1., .8), .010)
    g = a["e1"] + 1.55
    T_LEN = slovo(16, 8) + .10
    for i, u in enumerate(np.arange(g + .14, T_LEN - .06, .17)):
        lup(u, .13, 230 + 70 * (i % 3), 480 + 110 * (i % 4)), latka(u, .10, .05)
    lup(T_LEN, .36, 260, 1400), svist(T_LEN, .30, .16, 400, 3000), hlasek(T_LEN + .30, (430, 520, 330, 210), .72, .10, (700, 1500), .3, 12), dopad(T_LEN + .52, .14, 120, .16)
    # E2: lenost se tulí
    noty(a["e2"] + .05, .20, [(57, 1), (58, 1), (57, 1), (51, 2)], .11, brnk, b["e2"]), hlasek(a["e2"] + .18, (250, 300, 270, 230), .60, .07, (600, 1200), .2, 12), latka(a["e2"] + .1, .5, .05, 300, 2200)
    # E3: mlsoun a lízátko
    z0 = a["e3"]
    t1 = max(z0 + .46, S(18) - .02)
    lup(z0 + .06, .26, 380, 1500), pisk(z0 + .10, .10, 760, .24), mlask(t1, .30, 1), cvak(t1 + .02, .16, 1900), sklouz(t1, .16, 1500, 700, .06), dopad(t1 + .34, .12, 170, .10)
    for i, u in enumerate(np.arange(t1 + .40, b["e3"], .075)):
        cvak(u, .10, 700 + 200 * (i % 2))
    hlasek(t1 + .42, (900, 1250, 980, 1300, 1000), .46, .07, (1500, 2900), .5, 9)
    # E4: mobil
    z0 = a["e4"]
    lup(z0 + .05, .26, 500, 1700)
    for u, f in ((z0 + .14, 1760), (z0 + .24, 2349)):
        add(efekty, u, skrinka(f, .5), .13)
    cvak(z0 + .46, .30, 1300), cvak(z0 + .52, .24, 900), svist(z0 + .46, .16, .12, 1500, 7000)
    for u in (z0 + .95, z0 + 1.25):
        x = cas(.20)
        add(efekty, u, np.sign(np.sin(2 * np.pi * 155 * x)) * obal(.20, .01, .02), .035)
    # E5: neviňátko… a gejzír
    ga, gb = GEJZIR
    kocour(a["e5"], UDER[4] - .05, .11), nahani(UDER[4] + .02, ga - UDER[4], .09, 150, 1400), bubinek(UDER[4] + .08, ga, .05), vrz(UDER[4] + .10, ga - UDER[4] - .12, .10, 200, 620)
    dopad(ga, .42, 66, .4), svist(ga, 1.1, .20, 200, 3600), rana(ga, .10, 1500)
    for i in range(1, 5):                                       # údery teď jdou ráz na ráz
        zvon(UDER[4] + .36 * i, .20, 2.2)
    for i in range(101):
        t = ga + (gb - ga) * ((i + 1) / 102) ** (1 / 1.3)
        lup(t, .075, 330 + 7 * i, 800 + 14 * i)
        if i % 3 == 0:
            pisk(t + .02, .030)
    for i, t in enumerate(np.arange(ga, gb - .02, .105)):
        taiko(t, .20 + .008 * i, 62 + 2 * i), samisen(t, IN_[i % 11], .055)
    cinkot(gb, .07, (1865, 2489, 3136)), lup(gb + .14, .26, 900, 240)
    for i in range(3):
        pisk(gb + .15 + .02 * i, .07, 620 + 160 * i, .16)
    # F1: ticho; 23:59
    for u in (a["f1"] + .55, a["f1"] + 1.25):
        pisk(u, .016)
    tb, sk = slovo(22, 5) - .08, Z["f1"][1] - .62
    for i, u in enumerate(np.arange(a["f1"] + .10, T_108 - .55, .5)):
        cvak(u, .06 + .008 * i, 1700 if i % 2 else 2100)
    vrz(tb + .15, .50, .045, 110, 150), vrz(tb + .95, .45, .045, 150, 110)
    svist(sk - .34, .32, .12, 400, 3000), dopad(sk, .34, 105, .2), vrz(sk + .02, .40, .11, 130, 240), krup(sk, .06)
    # F2: jedééém – a stý osmý
    g = a["f2"]
    bubinek(g, T_108 - .06, .050, .05), nahani(S(24), T_108 - S(24), .085, 140, 1300), svist(S(24), T_108 - S(24), .16, 200, 2600)
    for i, u in enumerate(np.arange(g + .05, T_108 - .08, .125)):
        taiko(u, .24 + .03 * i, 58 + 3 * i)
    t = T_108
    zvon(t, .80, 4.6, 98.), dopad(t, .44, 50, .5), rana_orchestru(t, (38, 50, 57, 62, 69, 74), .085, .7), sbor(t + .06, 1.6, .055, (50, 57, 62, 66, 69, 74, 78)), svist(t + .06, .85, .24, 300, 5200)
    for i in range(46):
        add(efekty, t + .24 + .55 * (i / 46), skrinka(nota(IN_[int(rng.integers(11))] + 12 + 12 * (i % 2)), .7), .032)
    # G1: gauč, okvětní lístky, ohňostroj
    t = T_DOPAD
    for u, q, f in ((.10, .40, 74), (.20, .30, 96), (.24, .20, 60)):
        dopad(t + u, q, f, .3)
    vrz(t + .12, .22, .10, 190, 320), frkacka(t + .18, .40, .05), dopad(t + .43, .18, 170, .12), cinkot(t + .43, .05, (2637, 3136, 3951))
    noty(t + .16, .1875, posun(SAKURA, 5), .12, koto, a["g2"]), noty(t + .16, .1875, posun(SAKURA, 5), .040, flet, a["g2"])
    for i, u in enumerate(np.arange(t + .16, a["g2"] - .1, .1875)):
        taiko(u, .26 if i % 4 == 0 else .13, 60 if i % 4 == 0 else 86)
        if i % 4 == 2:
            drivka(u, .035)
    for i in range(11):
        vybuch(t + .15 + .42 * i, .09 if t + .42 * i < 57.6 else .05, True, 5)
    z = E(25) + .10
    svist(z, .34, .10, 300, 2200), lup(z + .32, .22, 700, 260), hlasek(z + .36, (260, 330, 250, 200), .55, .085, (600, 1200), .25, 12)
    # G2: a co vy?
    for i, n in enumerate((57, 58, 62, 63)):
        add(hudba, a["g2"] + .04 + .17 * i, pizz(nota(n), .5), .22)
    # G3: strčí do Skotska – dudy
    g = a["g3"]
    tp = min(g + .66, S(28) - .10) if S(28) - .10 > g + .9 else g + .9
    for u, d in ((g + .10, .18), (g + .42, .16), (tp - .24, .24)):
        vrz(u, d, .09, 420, 300), latka(u, d, .09, 200, 1600)
    for n, q in ((36, .9), (43, .6), (48, .8)):
        add(hudba, g + .02, dudy(nota(n), KONEC - g - .05), .055 * q)
    noty(g + .12, .150, VALCIK, .050, dudy, KONEC - .05)
    sklouz(tp, KONEC - tp - .05, 1300, 330, .055, .02), svist(tp + .02, KONEC - tp - .1, .10, 200, 1700), svist(tp - .06, .4, .12)


# ============================================================================ titulky, tabulky s názvy, počítadlo a hodiny
VYSKY = {n: 1440 for n in Z}
VELKA = {(1, 1): 150, (3, 0): 140, (3, 1): 150, (5, 1): 130, (8, 0): 160, (17, 2): 130, (23, 0): 160, (24, 0): 160, (28, 0): 150}
KANDZI = lambda a, b, text, y, vel: radek(a, b, "{\\fnIPAGothic\\b0}" + text, y, vel, "FFFFFF")


def jmeno(a, b, cesky, japonsky, y=196):
    """Tabulka s názvem zvyku česky a japonsky."""
    return deska(a, b, 128, y - 18, 824, 214, "7A1420", "30") + radek(a, b, cesky, y, 92, "FFD23F", nav=VSKOK) + KANDZI(a + .06, b, japonsky, y + 104, 66)


def navic():
    """Názvy zvyků, počítadlo úderů a hodiny."""
    q = {n: v[0] for n, v in Z.items()}
    r = jmeno(q["b2"] + .15, q["b3"] - .10, "ÓMISOKA", "大晦日") + jmeno(q["b3"] + .10, q["b4"] - .15, "ÓSÓDŽI", "大掃除") + jmeno(q["c1"] + .15, q["c3"] - .30, "TOŠIKOŠI SOBA", "年越しそば")
    r += radek(T_PST + .02, T_PST + .95, "pšššt!", 470, 120, nav=VSKOK) + radek(T_PLESK, T_PLESK + .48, "PLESK!", 300, 190, "FFD23F", nav=VSKOK + "\\frz7")
    z0, ka = UDER[0] - .02, q["e2"] - .10                       # u prvního úderu je pod počítadlem i název zvyku
    r += deska(z0, ka, 128, 178, 824, 262, "7A1420", "30") + deska(ka, T_DOPAD, 268, 178, 544, 158, "7A1420", "30")
    r += radek(z0, ka, "DŽÓJA NO KANE", 326, 58, "FFD23F") + ""
    casy = [t for t in np.arange(0, T_DOPAD, 1 / 24)]
    zm = [t for t, p in zip(casy[1:], casy) if pocet(t) != pocet(p)] + [T_DOPAD]
    for a, b in zip(zm, zm[1:]):
        n = pocet(a + 1e-3)
        r += radek(max(a, z0), b, f"{n} / 108", 188, 120, "FFD23F" if n < 108 else "FFFFFF", nav=VSKOK if n < 6 or n > 106 else "", vrstva=2)
    pul, tb = q["f2"] + .22, slovo(22, 5) - .05                 # půlnoc
    r += deska(tb, T_108 + .12, 348, 352, 384, 150, "14143C", "30") + radek(tb, pul, "23:59", 360, 118, nav=VSKOK) + radek(pul, T_108 + .12, "0:00", 360, 118, "8FF0B0", nav=VSKOK)
    return r


def pripravit():
    zvuky()
    add(efekty, Z["f2"][0] + .22, skrinka(1865, 1.) + 0, .10)   # hodiny přeskočí na půlnoc
    vyrovnat(((T_PST, Z["b2"][0], .35), (Z["f1"][0], Z["f1"][1], .5)))
    return hlasy(c, D, VYSKY, VELKA)


if __name__ == "__main__":
    HL, ZI = pripravit()
    slozit(D, HL, ZAC, ZI, navic(), "japonsko")
