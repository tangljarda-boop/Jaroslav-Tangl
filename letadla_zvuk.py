"""Zvuk, titulky a složení dílů „Kočka v letadle“: python3 letadla_zvuk.py <díl 1–3> [složka se snimky/] [výstup.mp4]

Letové scény hraje „Jízda Valkýr“ (R. Wagner 1870, volné dílo) vlastními žesti, zem lehký brnkaný motiv; motory, vítr, holubi i vysílačka jsou spočítané.
"""
import ast
import json
import os
import shutil
import subprocess
import sys

from zvuk_jadro import (C, F_, G, GR, SR, add, akord, band, bubinek, cakanec, cas, cinkot, cvak, desky, dopad, doprovod, efektivni, efekty, hlas, hudba, hlasek, kocka, latka, lup, melodie, nahani, nota, np, obal, obrazek_na_zacatek, pokrik,
                        pizz, plesk, rana, rng, sbor, skrinka, sloz, struna, sum_, svist, tikani, valcik, vitr, vrz, zlodej)

HERE = os.path.dirname(os.path.abspath(__file__))
DIL = sys.argv[1]
D = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f"letadla_out/dil{DIL}"))
ZAC = next(ast.literal_eval(u.value) for u in ast.parse(open(os.path.join(HERE, f"letadla_dil{DIL}.py")).read()).body if isinstance(u, ast.Assign) and getattr(u.targets[0], "id", "") == "ZAC")      # začátky vět jsou jen v režii
VAL = [(54, 2), (59, 3), (54, 1), (59, 2), (62, 6), (59, 6), (62, 3), (59, 1), (62, 2), (66, 6), (62, 6), (66, 3), (62, 1), (66, 2), (69, 6), (57, 6), (62, 3), (57, 1), (62, 2), (66, 12)]
VETR = [(67, 1), (71, 1), (74, 1), (76, 1), (74, 2), (71, 2), (72, 1), (76, 1), (79, 1), (76, 1), (74, 4), (71, 1), (74, 1), (79, 1), (81, 1), (79, 2), (76, 2), (74, 1), (72, 1), (71, 1), (69, 1), (67, 4)]      # vlastní motiv letiště


# ---------------------------------------------------------------------------- stroje
def rada(klice, i):
    """Sloupec i z klíčů [(čas, …)] jako křivka přes celou délku."""
    t = np.array([q[0] for q in klice], float)
    return np.interp(cas(t[-1] - t[0]) + t[0], t, [q[i] for q in klice])


sn = lambda n, lo, hi: sum_((n + 2) / SR, lo, hi)[:n]             # šum a obálka přesně na n vzorků
ob = lambda n, a, b: obal((n + 2) / SR, a, b)[:n]


def motor(klice, zisk=1.):
    """Vrtulové letadlo: [(čas, základní kmitočet, hlasitost)…]; harmonické listů vrtule, nepravidelné válce a šum proudu."""
    f, g = rada(klice, 1), rada(klice, 2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    n = len(f)
    s = sum(np.sin(ph * h + .7 * h * h) / h ** .75 * (1 + .25 * np.sin(ph / 2 + h)) for h in range(1, 12))
    s = np.tanh(s * .6) * .7 + sn(n, 180, 2400) * (.35 + .65 * np.clip(np.sin(ph), 0, 1)) * .8
    add(efekty, klice[0][0], s * g * ob(n, .02, .03) * .45, zisk)


def proudak(klice, zisk=1.):
    """Dopravní letadlo: [(čas, výška hvizdu, hukot, hvizd)…]."""
    f, a, b = rada(klice, 1), rada(klice, 2), rada(klice, 3)
    n = len(f)
    ph = 2 * np.pi * np.cumsum(f) / SR
    huk = sn(n, 45, 420) * (.8 + .2 * np.sin(np.arange(n) / SR * 13)) + .45 * sn(n, 400, 2600)
    hv = np.sin(ph) + .5 * np.sin(ph * 1.503) + .35 * np.sin(ph * 2.01) + .4 * sn(n, 1800, 5200)
    add(efekty, klice[0][0], (huk * a + hv * b * .22) * ob(n, .03, .04), zisk)


def vrk(t, gain, f=310):                                        # holubí „vrkú“
    for u, d, a, b in ((0, .16, .92, 1.05), (.20, .34, 1.10, .86)):
        x = cas(d)
        ph = 2 * np.pi * np.cumsum(f * (a + (b - a) * x / d)) / SR
        add(efekty, t + u, (np.sin(ph) + .28 * np.sin(2 * ph) + .10 * np.sin(3 * ph)) * (.55 + .45 * np.sin(2 * np.pi * 26 * x)) * obal(d, .03, .07), gain)


def kridla(t0, t1, gain, krok=.115, n=1):                       # mávání: tlesknutí a zašumění
    for i in range(n):
        for t in np.arange(t0 + rng.uniform(0, .06) * (i > 0), t1, krok * rng.uniform(.9, 1.15)):
            add(efekty, t, sum_(.075, 420, 4200) * np.exp(-cas(.075) * 42), gain * rng.uniform(.6, 1.1)), latka(t + .03, .07, gain * .35, 1200, 7000)


def vysil(t, d, gain):                                          # vysílačka: cvaknutí, šum, cvaknutí
    cvak(t, gain * 1.6, 1900), add(efekty, t, sum_(d, 900, 4200) * obal(d, .01, .02), gain * .55), cvak(t + d, gain * 1.2, 1300)


def okno(t0, t1, gain, tep=9):                                  # vítr u staženého okna auta
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, (sum_(d, 90, 700) * (.6 + .4 * np.sin(2 * np.pi * tep * x + 2 * np.sin(x * 5))) + .5 * sum_(d, 800, 5200)) * obal(d, .05, .05), gain)


def auto_(t0, t1, gain):
    x = cas(t1 - t0)
    ph = 2 * np.pi * 62 * x + .6 * np.sin(x * 3)
    add(efekty, t0, (sum(np.sin(ph * h) / h for h in range(1, 6)) * .4 + sum_(t1 - t0, 60, 380) * .7) * obal(t1 - t0, .03, .03), gain)


# ---------------------------------------------------------------------------- hudba
def zest(f, d):
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * x) * np.clip(x * 4 - 1, 0, 1))) / SR
    ob = np.minimum(1, x / .035) * np.clip((d - x) / .05, 0, 1) * (.72 + .28 * np.exp(-x * 7))
    return sum(np.sin(ph * h) * np.exp(-h * (.30 - .10 * ob)) for h in range(1, 14)) * ob * 1.1


def chor(t, d, gain, tony):                                      # sbor chce aspoň šest tónů
    sbor(t, d, gain, (tuple(tony) + tuple(n + 12 for n in tony))[:max(6, len(tony))])


def tympan(t, gain, f=61.7):
    x = cas(.9)
    add(hudba, t, (np.sin(2 * np.pi * f * x * (1 + .03 * np.exp(-x * 30))) + .4 * np.sin(2 * np.pi * f * 1.5 * x)) * np.exp(-x * 5.5) + sum_(.9, 100, 500) * np.exp(-x * 40) * .3, gain)


def valkyry(t, gain, az, doba=.108, posun=0, od=0):
    """Jízda Valkýr: žesťový motiv, pod ním cválající basy a tympány."""
    zacatek = t
    for n, d in VAL[od:]:
        if t < az - .05:
            q = min(d * doba * .96, az - t)
            for o_, g in ((0, 1), (-12, .55), (12, .28)):
                add(hudba, t, zest(nota(n + posun + o_), q), gain * g)
        t += d * doba
    i, takt = 0, 18 * doba
    s = zacatek + VAL[od][1] * doba if od == 0 else zacatek
    AK = ((47, 54, 59), (50, 54, 59), (50, 57, 62), (50, 57, 62))
    while s + i * takt / 3 < az - .05:
        u, ak = s + i * takt / 3, AK[i // 3 % 4]
        for v, m in ((0, ak[0] - 12), (takt / 6, ak[1]), (takt / 6 + doba * 2, ak[2])):
            if u + v < az - .04:
                add(hudba, u + v, pizz(nota(m + posun), .4), gain * 1.5)
        if i % 3 == 0:
            tympan(u, gain * 1.6, nota(ak[0] - 12 + posun))
        i += 1


def sklouz(t, d, f0, f1, gain, chv=0):                           # posuvná píšťalka: něco letí nahoru, nebo padá
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d) * (1 + chv * np.sin(2 * np.pi * 7 * x))) / SR
    add(efekty, t, (np.sin(ph) + .25 * np.sin(2 * ph) + .10 * sum_(d, 1500, 5200)) * obal(d, .04, .06), gain)


def boing(t, gain, f=120):                                       # napružené kormidlo vystřelí
    x = cas(.6)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(2 * np.pi * 15 * x) * np.exp(-x * 5))) / SR) * np.exp(-x * 6) + .5 * sum_(.6, 300, 2500) * np.exp(-x * 45), gain)


def kroky_snih(ts, gain):
    for t in ts:
        latka(t, .12, gain, 700, 3800, 16), dopad(t, gain * 1.2, 95, .07)


def spokojene(t0, t1, gain, faze=0):
    """Hrací skříňka: všechno je přece v pořádku. Faze posune motiv, aby konec dílu plynule přešel v začátek."""
    doba, t = .20, t0 - faze
    for n, d in VETR * 3:
        if t >= t0 - .01 and t < t1 - .05:
            add(hudba, max(t, 0), skrinka(nota(n), 1.6), gain)
            if n % 2:
                add(hudba, max(t, 0), pizz(nota(n - 24), .4), gain * 1.3)
        t += d * doba


def letiste(t0, t1, gain, doba=.19, mel=True, posun=0):
    """Lehký brnkaný doprovod: bas – akord – bas – akord, nad tím motiv."""
    AK = ((43, 62, 67, 71), (43, 62, 67, 71), (48, 64, 67, 72), (43, 62, 67, 71), (43, 62, 67, 71), (40, 64, 67, 71), (45, 60, 64, 69), (50, 62, 66, 69))
    i = 0
    while t0 + i * doba < t1 - .04:
        t, ak = t0 + i * doba, AK[i // 4 % 8]
        if i % 2 == 0:
            add(hudba, t, pizz(nota(ak[0] - (5 if i % 4 == 2 else 0) + posun), .5), gain * 1.5)
        else:
            for j, m in enumerate(ak[1:]):
                add(hudba, t + .008 * j, struna(nota(m + posun), .30), gain * .33)
        i += 1
    if mel:
        melodie(t0 + 8 * doba, doba, [(n + posun, d) for n, d in VETR * 6], gain * .55, 0, "pizz", t1)


# ============================================================================ díl 1
def dil1():
    # letadlo se řítí na kameru, holubi vyletí
    valkyry(.02, .060, 4.22)
    motor([(0, 112, .10), (.9, 114, .34), (1.45, 116, 1.0), (1.62, 98, 1.0), (1.76, 92, .30)], .42)
    vrk(.04, .10), vrk(.45, .07, 290), kridla(.72, 1.62, .16, .10, 3), svist(1.30, .55, .30, 200, 3500), vysil(.05, .10, .05), vysil(3.42, .09, .05)
    motor([(1.72, 104, .34), (2.6, 106, .30), (3.4, 103, .30), (4.25, 107, .34)], .34), okno(1.72, 4.25, .050, 13)
    lup(2.70, .10, 500, 1300), kocka(3.50, (430, 520, 640, 900), .46, .30)
    # přetočení kazety
    x = cas(.75)
    add(efekty, 4.25, (np.sign(np.sin(2 * np.pi * np.cumsum(500 + 2600 * (x / .75) ** .6 + 500 * np.sin(x * 90)) / SR)) * .30 + sum_(.75, 1500, 8000) * (.5 + .5 * np.sin(x * 160))) * obal(.75, .02, .04), .11), cvak(4.25, .22, 900), cvak(4.98, .26, 700)
    # model: krouží kolem Jarpose a sedne do ruky
    letiste(5.02, 9.50, .060)
    motor([(4.98, 262, .55), (5.30, 300, .85), (5.62, 252, .60), (6.0, 280, .42), (6.45, 270, .55), (6.80, 210, .35), (7.05, 90, .0)], .17)
    svist(5.34, .34, .14, 500, 4500), latka(5.44, .24, .07), lup(6.84, .14, 320, 760), dopad(6.86, .10, 170, .1)
    for t in (5.25, 6.10):                                      # Pepova lopata v pozadí
        latka(t, .22, .028, 1800, 6500, 5)
    # padesát tun
    proudak([(7.35, 1500, .30, .20), (8.2, 1650, .75, .55), (8.85, 1700, 1.0, .85), (9.55, 1560, .85, .6), (10.6, 1380, .5, .32), (11.35, 1300, .28, .14)], .24)
    dopad(7.40, .30, 48, .6), svist(8.55, .6, .10, 120, 900)
    letiste(9.55, 11.32, .050, posun=2)
    for i in range(7):                                          # klíčky
        cinkot(10.96 + .055 * i, .026 * rng.uniform(.6, 1.2), (rng.uniform(3300, 5200),))
    # auto a ruka z okna
    letiste(11.37, 15.36, .050)
    auto_(11.35, 25.35, .060), svist(11.94, .18, .08, 700, 3000)
    for t in np.arange(11.5, 15.3, .74):                        # maják na střeše
        cvak(t, .020, 1100)
    okno(12.85, 15.40, .13)
    for i in range(3):                                          # ruka poletuje nahoru a dolů
        svist(12.98 + .42 * i, .34, .10, 350 + 150 * (i % 2), 2600)
    x = cas(.50)
    add(efekty, 14.38, np.sin(2 * np.pi * np.cumsum(330 + 700 * (x / .5) ** 1.3) / SR) * obal(.5, .03, .10), .10), dopad(14.92, .20, 150, .16), rana(14.92, .06, 1700)
    # dlaň v proudu
    okno(15.40, 18.65, .070, 5)
    chor(15.42, 3.0, .020, (55, 62, 67, 71, 74))
    lup(16.50, .16, 1100, 420), cinkot(16.52, .035, (1568, 1319)), lup(17.66, .18, 420, 1200), cinkot(17.68, .040, (1568, 2093, 2637))
    # au!
    okno(18.65, 20.38, .15, 17), nahani(18.75, 1.62, .050, 200, 900), vrz(19.35, 1.0, .030, 120, 300)
    plesk(20.38, .46), dopad(20.39, .32, 95, .25), svist(20.32, .16, .20, 800, 6000), latka(20.44, .36, .12, 400, 3600, 5), dopad(20.80, .34, 62, .4), latka(20.80, .30, .12, 300, 2400, 6)
    # Jarpos pod sněhem
    for t in (21.62, 22.31, 22.93):
        lup(t, .05, 900, 1300)
    for i, n in enumerate((64, 62, 59, 57)):
        add(hudba, 21.16 + .42 * i, pizz(nota(n), .5), .11)
    # křídlo je taková ruka
    proudak([(23.70, 1500, .50, .35), (24.6, 1600, .75, .5), (25.35, 1560, .60, .4)], .20), okno(23.70, 25.35, .060, 6)
    chor(23.74, 1.7, .030, (55, 62, 67, 71, 74, 79)), chor(25.36, 1.2, .030, (60, 64, 67, 72, 76)), chor(26.44, 1.1, .030, (57, 64, 69, 72, 76)), chor(27.44, 1.0, .036, (62, 66, 69, 74, 78))
    vitr(25.35, 28.0, .055)
    for i in range(3):
        lup(26.42 + .07 * i, .12, 1200 - 120 * i, 480), lup(27.42 + .07 * i, .17, 360 + 60 * i, 1100 + 160 * i), dopad(27.42 + .07 * i, .10, 120, .12)
    # padesát tun jde nahoru
    proudak([(28.0, 1700, .55, .4), (29.0, 2000, .9, .8), (30.15, 2300, 1.1, 1.0)], .24), lup(28.12, .15, 380, 1000), lup(28.18, .15, 420, 1100), nahani(28.4, 1.7, .050, 110, 500), tympan(28.55, .16), tympan(29.05, .16), tympan(29.45, .18), tympan(29.75, .20)
    # motory odfouknou Pepu
    proudak([(30.15, 1100, .25, .45), (31.0, 2300, .45, .9), (31.42, 2700, .9, 1.0), (31.6, 2750, 1.5, .8), (32.1, 2700, 1.2, .7), (32.45, 2600, .7, .5)], .25)
    for t in np.arange(30.35, 31.3, .449):                      # uplácává hromadu
        dopad(t, .13, 210, .08), latka(t, .09, .06, 900, 4500)
    bubinek(30.2, 31.40, .040), svist(31.36, .70, .42, 160, 4200), dopad(31.44, .40, 55, .5), lup(31.60, .12, 900, 300)
    # skoro tři sta!
    valkyry(32.46, .062, 35.2, .104, 0, 1)
    proudak([(32.45, 1900, .25, .3), (33.6, 2200, .60, .6), (34.6, 2350, 1.2, 1.0), (35.0, 2300, 1.7, 1.0), (35.12, 1500, 1.6, .5), (35.3, 1350, .9, .3)], .27)
    for i in range(16):
        cvak(32.55 + .15 * i, .030, 1500 + 60 * i)
    svist(34.75, .55, .25, 120, 1800)
    # Arny a holub
    zlodej(35.36, .20, GR, .085, 36.24), vrk(35.42, .12), vrk(35.95, .10, 285)
    for t in (35.55, 35.75, 36.02):
        cvak(t, .045, 2100)
    for i in range(9):                                          # cval
        dopad(36.28 + .10 * i, .10, 180, .06)
    kridla(36.34, 37.24, .24, .095, 4), svist(36.32, .5, .12)
    vrk(37.46, .16, 270), lup(37.50, .05, 700, 900), cvak(37.86, .26, 1700), lup(37.88, .14, 1100, 380), kocka(37.95, (700, 520, 430), .20, .12, .3)
    kridla(38.18, 38.70, .26, .12, 2)
    for t in np.arange(38.40, 38.70, .06):                      # vrtí zadkem
        latka(t, .05, .040, 500, 2600)
    lup(38.70, .12, 280, 760), svist(38.72, .46, .14, 300, 3200), dopad(39.20, .28, 88, .25), vrz(39.24, .2, .035, 190, 140)
    # plyn!
    svist(39.55, .20, .16, 700, 5200), kridla(39.86, 40.34, .20, .12, 2), vrz(39.98, .16, .07, 320, 700), cvak(40.12, .30, 800), dopad(40.12, .16, 130, .14)
    for i, t in enumerate((40.17, 40.29, 40.38, 40.45, 40.51)):
        dopad(t, .22, 70 + 6 * i, .10)
    motor([(40.50, 58, .5), (40.75, 88, .9), (41.0, 98, .9)], .30), kocka(40.44, (620, 980, 1150), .24, .12)
    # „Kdo sedí v tvém letadle?“
    letiste(41.02, 45.20, .042)
    motor([(41.0, 92, .22), (42.4, 95, .42), (43.4, 95, .62), (44.4, 90, .45), (45.25, 86, .25), (46.3, 84, .16), (47.6, 82, .10)], .22)
    for t in (42.52, 42.96):
        latka(t, .10, .05)
    letiste(45.25, 47.55, .042, posun=5)
    add(efekty, 46.06, sum_(.24, 500, 2600) * obal(.24, .06, .06) * (.5 + .5 * np.sin(cas(.24) * 190)), .10), lup(46.32, .05, 420, 240)
    # „…právě letí.“
    motor([(47.60, 82, .10), (48.4, 96, .22), (49.3, 108, .45), (50.0, 114, .70), (50.6, 104, .50), (51.0, 98, .35), (51.40, 96, .22)], .30)
    for i, t in enumerate((47.9, 48.5, 49.1)):                  # napjaté ticho
        add(hudba, t, pizz(nota(43 - i), .7), .13)
    lup(49.10, .06, 420, 900), svist(49.75, .5, .10, 200, 1800)
    # Arny!
    desky(51.36, .22, .10), svist(51.40, .22, .16, 500, 5000), dopad(51.46, .30, 58, .5)
    for q in (47, 53, 59, 62, 65):
        add(hudba, 51.44, zest(nota(q), .55), .060)
    cakanec(51.50, .22, .10)
    for i in range(6):                                          # hrnek se rozbije
        rana(52.02 + .025 * i, .13 * rng.uniform(.4, 1), rng.uniform(2100, 4300))
    bubinek(52.35, 53.24, .045)
    # mňau!
    valkyry(53.30, .066, 57.36, .100, 0, 1)
    motor([(53.30, 116, .55), (54.2, 108, .50), (55.2, 104, .42)], .32), okno(53.30, 55.2, .060, 13)
    kocka(53.54, (560, 900, 1040, 980, 820, 600), .82, .34)
    vrk(54.42, .10)
    motor([(55.20, 104, .06), (55.85, 108, .30), (56.25, 110, .62), (56.45, 94, .50), (57.0, 88, .14), (57.40, 86, .06)], .30)
    add(efekty, 55.28, sum_(.30, 500, 2600) * obal(.30, .06, .06) * (.5 + .5 * np.sin(cas(.30) * 190)), .10)
    for i in range(6):                                          # okna drnčí
        rana(56.12 + .07 * i, .030, 2300 + 90 * i)
    lup(56.60, .12, 300, 900), cvak(56.98, .14, 1900), vysil(57.10, .20, .07)
    # a zase se blíží… (navazuje na začátek)
    motor([(57.40, 108, .02), (58.8, 110, .05), (60.0, 112, .10)], .42), vrk(57.60, .10), vrk(58.55, .07, 290), vrk(59.35, .09, 300)
    svist(57.52, .30, .12), dopad(57.70, .16, 90, .2), lup(57.72, .10, 300, 900), bubinek(58.9, 59.98, .030)


def dil2():
    # všechno vypadá v pořádku… až na sníh, který padá nahoru
    spokojene(0, 1.50, .075, 2.4)
    motor([(0, 104, .26), (1.5, 104, .28), (1.75, 112, .80), (2.2, 116, .9), (2.75, 112, .6)], .30), okno(0, 2.75, .045, 12)
    kridla(.05, 2.7, .08, .152), vrk(.10, .07, 300), lup(.80, .10, 900, 260), vrk(1.12, .07, 280)
    desky(1.50, .16, .09), svist(1.52, .62, .26, 200, 3600), sklouz(1.55, .58, 420, 1300, .055), kocka(1.92, (600, 980, 1100, 760), .55, .22), tympan(2.14, .20)
    # přelet nad hlavami
    motor([(2.75, 122, .04), (3.6, 124, .18), (4.05, 126, .60), (4.27, 122, 1.25), (4.36, 100, 1.2), (4.8, 94, .35), (5.6, 92, .10), (5.85, 92, .06)], .34)
    letiste(2.78, 4.0, .050)
    for t in (3.02, 3.70):
        latka(t, .22, .035, 1800, 6500, 5)
    svist(3.98, .60, .34, 160, 3800), kocka(4.02, (700, 820, 700), .34, .10), latka(4.02, .22, .10), dopad(4.36, .16, 90, .2), cinkot(4.52, .030, (1870, 2420)), dopad(4.50, .10, 210, .1)
    nahani(4.70, 1.15, .035, 220, 700), vysil(4.98, .10, .05), vysil(5.62, .12, .05)
    # letí na věž – letí na mě!
    motor([(5.85, 118, .07), (6.8, 119, .22), (7.5, 121, .55), (8.22, 124, 1.1)], .34), bubinek(5.95, 8.20, .034), nahani(6.7, 1.5, .050, 160, 900)
    for i, t in enumerate((5.95, 6.45, 6.95, 7.35, 7.65, 7.90)):
        tympan(t, .13 + .02 * i)
    svist(7.02, .30, .10, 500, 3500)
    # páku k sobě!
    motor([(8.22, 118, .9), (8.70, 112, 1.0), (9.1, 98, 1.1), (9.3, 92, 1.2), (9.55, 90, .7), (10.3, 88, .16), (11.0, 88, .06)], .32)
    vrz(8.62, .24, .06, 240, 520), lup(8.80, .18, 380, 1250), sklouz(8.72, .60, 400, 1500, .050), svist(8.9, .50, .22, 200, 3000), latka(9.18, .34, .16, 500, 4200, 5), dopad(9.20, .16, 80, .2)
    # moje kafe!
    for i in range(9):                                          # věž drnčí
        rana(9.55 + .055 * i, .040 * (1 - i / 12), 2300 + 70 * (i % 4))
    plesk(9.63, .34), latka(9.64, .34, .12, 500, 3800, 7), latka(9.62, .95, .055, 1200, 6000, 6), rana(9.60, .10, 2600)
    for i, n in enumerate((62, 61, 60, 59)):
        add(hudba, 9.98 + .20 * i, pizz(nota(n - 12), .5), .13)
    lup(10.44, .13, 1300, 620), cinkot(10.46, .020, (2093,))
    # holub na výškovce
    motor([(11.0, 104, .34), (11.6, 104, .34), (11.8, 98, .42), (12.33, 100, .36)], .30), okno(11.0, 12.33, .040, 12)
    letiste(11.02, 11.60, .045), vrk(11.10, .13), vrz(11.34, .16, .035, 180, 260), boing(11.66, .34, 130), kocka(11.72, (900, 1300, 1000), .24, .07), kridla(11.74, 12.33, .22, .075, 2), svist(11.68, .36, .22, 600, 5000)
    # k sobě nahoru, od sebe dolů
    motor([(12.33, 104, .36), (12.7, 96, .48), (13.2, 94, .46), (13.45, 112, .55), (14.0, 122, .60), (14.3, 120, .5)], .30), okno(12.33, 14.3, .040, 10)
    vrz(12.44, .18, .04, 240, 420), sklouz(12.50, .58, 420, 1180, .055), lup(12.56, .15, 420, 1200), vrz(13.28, .18, .04, 420, 220), sklouz(13.38, .62, 1100, 360, .055), lup(13.42, .16, 1100, 380), kridla(13.6, 14.1, .10, .10)
    # souboj pohledů… a hora
    motor([(14.3, 106, .30), (15.0, 107, .32), (15.65, 110, .45)], .28)
    for t, n in ((14.34, 52), (14.62, 52)):
        add(hudba, t, struna(nota(n), .8), .10)
    for q in (40, 46, 52, 55):
        add(hudba, 14.98, zest(nota(q), .62), .055)
    tympan(14.98, .24), lup(15.14, .06, 600, 900), svist(15.1, .55, .12, 150, 1500)
    motor([(15.65, 112, .7), (16.3, 118, .85), (16.95, 122, 1.0)], .30), bubinek(15.66, 16.93, .040), nahani(15.7, 1.25, .055, 250, 1300)
    kocka(15.68, (700, 1050, 1150, 1080, 1120, 900), 1.05, .20), kridla(15.66, 16.9, .10, .06), vrz(16.12, .20, .06, 260, 560)
    # čas se zastaví: křidélka
    x = cas(.55)
    add(efekty, 16.95, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 5.5) + 24) / SR) * np.exp(-x * 2.4) * .9 + sum_(.55, 80, 900) * np.exp(-x * 7), .30)
    tikani(17.45, 19.9, .040), chor(17.3, 2.5, .020, (55, 62, 67, 71, 74))
    vrz(18.12, .20, .04, 260, 420), lup(18.18, .18, 420, 1200), cinkot(18.24, .045, (1568, 2093, 2637)), vrz(19.10, .20, .04, 420, 260), lup(19.16, .18, 1100, 400), cinkot(19.22, .040, (1568, 1319, 1047))
    svist(19.70, .40, .20, 120, 2600)
    motor([(19.95, 62, .55), (20.6, 66, .8), (20.95, 64, 1.0), (21.3, 56, .5), (21.75, 52, .2)], .36), svist(20.35, 1.0, .26, 90, 1300), dopad(20.92, .22, 52, .5)
    for q in (43, 50, 59, 62):
        add(hudba, 20.0, zest(nota(q), 1.0), .035)
    latka(21.00, .5, .18, 300, 3000, 4), dopad(21.18, .30, 70, .35), latka(21.20, .3, .10, 900, 5000, 6), cakanec(21.36, .22, .07), hlasek(21.50, (330, 300, 320), .20, .10)
    # směrovka na modelu
    letiste(21.80, 25.36, .050), lup(21.94, .06, 500, 900)
    for t in (22.95, 23.55, 24.05, 24.55, 24.70):               # servo
        x = cas(.17)
        add(efekty, t, (np.sign(np.sin(2 * np.pi * 390 * x)) * .3 + np.sin(2 * np.pi * 780 * x)) * obal(.17, .02, .03), .045)
    svist(23.98, .45, .10, 300, 2200), svist(24.72, .55, .11, 300, 2200), lup(24.10, .08, 600, 1000), lup(24.74, .08, 1000, 600)
    # na pedály nedosáhne
    motor([(25.4, 104, .40), (27.0, 104, .42), (27.6, 106, .45), (28.15, 104, .45), (28.32, 70, .35), (28.46, 58, .28), (28.6, 40, .15)], .30), okno(25.4, 28.6, .035, 10)
    for i, t in enumerate((25.80, 26.12, 26.42, 26.70)):        # natahuje se
        vrz(t, .22, .045, 200 + 40 * i, 300 + 60 * i), add(hudba, t, pizz(nota(59 + 2 * i), .4), .12)
    kocka(26.35, (420, 520, 480), .4, .08, .5), svist(26.92, .50, .22, 2600, 300), sklouz(26.95, .46, 1200, 300, .055), dopad(27.42, .34, 80, .25), latka(27.42, .2, .08), dopad(27.62, .22, 150, .12), vrz(27.62, .3, .05, 170, 110), svist(27.70, .5, .12, 250, 1800)
    cvak(28.12, .26, 800), dopad(28.14, .18, 120, .14)
    for t in (28.34, 28.47, 28.62):                             # motor se zakucká
        dopad(t, .24, 62, .10), latka(t, .08, .10, 200, 2000)
    # ticho
    vitr(28.6, 31.6, .10)
    for t in (28.80, 29.25, 29.78):
        vrz(t, .30, .030, 150, 120)
    lup(29.72, .09, 380, 800), cvak(30.02, .05, 1700), lup(30.46, .10, 420, 980), cvak(30.98, .05, 1700), add(hudba, 31.06, pizz(nota(43), .8), .15), vrk(31.24, .06, 260)
    # křídlo ho neudrží
    vitr(31.6, 33.3, .06), okno(31.6, 33.3, .030, 6)
    for t in np.arange(32.15, 33.3, .23):                       # výstraha před pádem
        x = cas(.13)
        add(efekty, t, (np.sign(np.sin(2 * np.pi * 540 * x)) * .5 + np.sin(2 * np.pi * 1080 * x) * .4) * obal(.13, .01, .02), .065)
    for i, t in enumerate((31.8, 32.2, 32.6, 32.95, 33.2)):
        lup(t, .07, 900 - 110 * i, 500 - 70 * i)
    dopad(33.26, .34, 50, .5), sklouz(33.30, 1.55, 1500, 420, .070, .01), kocka(33.44, (900, 1150, 1000, 820, 640), 1.05, .20), okno(33.3, 34.9, .10, 16), kridla(33.5, 34.85, .10, .07)
    # Dolů? Vždyť padá!
    sklouz(34.90, 1.95, 760, 420, .026, .02), bubinek(34.92, 36.8, .024)
    for t in (35.05, 35.62, 36.20):
        latka(t, .20, .032, 1800, 6500, 5)
    for i in range(6):
        latka(35.72 + .14 * i, .08, .05)
    vysil(35.98, .08, .04)
    # střemhlav; vrtule chytne
    okno(36.85, 38.85, .17, 21), svist(36.85, 1.9, .20, 120, 4200)
    for i in range(12):                                         # proud roztáčí vrtuli
        t = 37.05 + 1.05 * (i / 12) ** .7
        dopad(t, .10 + .010 * i, 78 + 3 * i, .08), cvak(t, .04, 900)
    dopad(38.10, .42, 58, .4), rana(38.10, .06, 1500), motor([(38.10, 62, .6), (38.30, 96, 1.0), (38.85, 118, 1.2)], .36), kocka(38.24, (620, 980, 1120, 1000), .55, .16)
    for i, t in enumerate((36.95, 37.35, 37.70, 38.0)):
        tympan(t, .16 + .02 * i)
    # K zemi! Hangárem!
    valkyry(38.14, .066, 39.72, .100, 0, 1)
    motor([(38.85, 122, .35), (39.25, 126, .8), (39.46, 122, 1.35), (39.55, 100, 1.2), (39.75, 95, .6)], .38), svist(39.16, .55, .34, 140, 3800), latka(39.0, .3, .09), dopad(39.28, .10, 100, .1)
    spokojene(39.76, 40.52, .060)                               # Pepa má na uších klid
    for i in range(3):
        latka(39.76 + .37 * i, .30, .085, 1500, 7000, 4)
    motor([(39.75, 96, .05), (40.3, 104, .16), (40.52, 122, .6), (40.62, 118, 1.5), (40.72, 98, 1.3), (41.1, 90, .45), (41.7, 88, .20)], .40), svist(40.44, .60, .40, 100, 4200), dopad(40.62, .42, 52, .5), latka(40.66, .7, .16, 400, 4500, 4)
    for t in (41.06, 41.44):
        lup(t, .06, 800, 1200)
    # přemet
    valkyry(40.74, .066, 43.62, .100, 0, 1)
    motor([(41.7, 104, .35), (42.2, 92, .42), (42.7, 84, .34), (43.2, 112, .52), (43.6, 106, .30)], .32), svist(42.9, .6, .14, 200, 2600), kocka(42.62, (700, 960, 900), .4, .06)
    # on to umí!
    chor(43.62, 1.25, .036, (62, 66, 69, 74, 78)), pokrik(43.66, .07, .5)
    for t in (44.02, 44.45, 44.87):
        dopad(t, .14, 130, .09), latka(t, .08, .05)
    cinkot(44.2, .030, (1568, 2093, 2637))
    # a umí taky přistát?
    letiste(44.98, 47.42, .044, posun=5), motor([(44.95, 98, .10), (47.5, 96, .05)], .22), latka(45.62, .2, .05), svist(45.80, .3, .06, 400, 2500)
    for n, t in ((59, 47.08), (62, 47.24), (66, 47.40)):
        add(hudba, t, pizz(nota(n), .6), .12)
    # úsměvy zhasnou, z nebe spadne koště
    vitr(47.5, 50.2, .055), add(hudba, 48.02, pizz(nota(43), .8), .15), add(hudba, 48.44, pizz(nota(42), .8), .15)
    sklouz(48.10, .90, 1700, 460, .075), desky(49.02, .20, .08), dopad(49.02, .26, 180, .14), dopad(49.20, .14, 220, .1), dopad(49.34, .08, 260, .08), cakanec(49.46, .22, .09), kroky_snih(np.arange(48.72, 50.15, .40), .07)
    # Mňau?
    motor([(50.2, 104, .24), (53.4, 104, .26), (53.9, 116, .60), (54.6, 112, .55), (55.4, 104, .34), (60.0, 104, .26)], .30), okno(50.2, 60, .035, 12)
    letiste(50.24, 52.55, .046), kocka(51.24, (430, 470, 620, 860), .58, .34)
    for q in (55, 59, 62):
        add(hudba, 52.66, pizz(nota(q), .7), .10)
    kridla(52.62, 52.80, .22, .10, 2), vrk(52.86, .11, 285), kridla(53.14, 53.44, .24, .10, 2), dopad(53.48, .16, 160, .1), vrz(53.50, .5, .06, 300, 180)
    svist(53.55, 1.05, .30, 160, 3000), sklouz(53.6, .95, 1100, 380, .055), kocka(53.86, (700, 1050, 980, 1100, 760), .85, .16)
    valkyry(53.55, .050, 57.30, .100, 0, 1)
    kridla(54.58, 57.4, .14, .152), sklouz(55.02, .66, 420, 1500, .060), lup(55.70, .16, 1200, 420), cvak(55.72, .10, 1500), kocka(55.95, (520, 420, 380), .42, .12, .7)
    for i in range(6):                                          # máchá tlapkou
        svist(56.34 + .449 * i, .16, .10, 700, 4200)
    vrk(56.70, .10), vrk(57.9, .09, 290)
    svist(57.52, .30, .12), dopad(57.70, .16, 90, .2), lup(57.72, .10, 300, 900)
    spokojene(57.60, 60, .075, 0), kridla(57.4, 60, .08, .152)


def dil3():
    def servo(t, d, gain, f=390):
        x = cas(d)
        add(efekty, t, (np.sign(np.sin(2 * np.pi * f * x)) * .3 + np.sin(2 * np.pi * 2 * f * x)) * obal(d, .02, .03), gain)

    def radost(t, gain=.045):                                   # věc zabrala: šipka vyskočí a cinkne
        lup(t, gain * 3.8, 420, 1200), cinkot(t + .05, gain, (1568, 2093, 2637))
    # vánice; Pepa má na uších klid, zametá si a za ním roste světlo
    vitr(0, 3.6, .085), spokojene(0, 2.68, .075, 2.4)
    for t in np.arange(.02, 2.6, np.pi / 8.5):
        latka(t, .27, .075, 1500, 7000, 4)
    motor([(0, 108, .08), (1.5, 110, .20), (2.5, 113, .50), (3.05, 116, 1.0), (3.30, 114, 1.5), (3.40, 98, 1.2), (3.6, 92, .5)], .40)
    lup(2.68, .16, 420, 1300), desky(2.70, .18, .10), tympan(2.72, .24), nahani(1.6, 1.4, .045, 110, 420), svist(3.00, .60, .42, 140, 4200), dopad(3.26, .30, 70, .3), latka(3.28, .30, .14, 500, 4000, 6), svist(3.34, .26, .12, 500, 3200)
    # model: pomalu spadne…
    letiste(3.62, 7.24, .048), vitr(3.6, 7.25, .035)
    motor([(3.60, 262, .50), (4.20, 240, .42), (4.50, 190, .30), (4.60, 130, .12), (4.66, 90, 0)], .17)
    for t in (4.38, 4.50):
        dopad(t, .12, 150, .05)
    sklouz(4.62, .46, 1350, 360, .070), dopad(5.10, .28, 150, .14), rana(5.10, .08, 1800), latka(5.12, .24, .12, 700, 5000, 6)
    # …rychle nezabrzdí
    motor([(5.30, 296, .70), (5.88, 312, .80), (6.10, 318, .85), (6.60, 324, 1.0), (6.63, 120, .4), (6.68, 60, 0)], .17)
    dopad(5.90, .18, 170, .1), boing(5.92, .20, 210), svist(6.30, .36, .16, 300, 3800)
    dopad(6.62, .40, 105, .22), latka(6.63, .36, .18, 600, 4200, 7), rana(6.64, .06, 1500), plesk(6.76, .24)
    for i in range(4):                                          # sněhulák se kývá
        vrz(6.72 + .13 * i, .10, .045 * (1 - i / 5), 230 - 18 * i, 180 - 14 * i)
    # „Tak co teď?!“ – za hlavami sviští červené letadlo – „Koukej na holuba!“
    motor([(7.25, 118, .14), (7.62, 124, .70), (7.80, 122, 1.2), (7.92, 102, 1.0), (8.3, 94, .35), (9.42, 90, .12)], .34), svist(7.58, .56, .30, 150, 3800), kocka(7.70, (700, 860, 760), .30, .10), vitr(7.25, 9.42, .045)
    for i, n in enumerate((55, 54, 53, 52)):
        add(hudba, 7.30 + .24 * i, pizz(nota(n), .5), .13)
    svist(8.34, .20, .12, 500, 3200), cinkot(8.46, .034, (1568, 2093)), svist(8.40, .95, .055, 400, 1800), vrk(8.94, .09)
    # čas se zastaví: holub roztáhne peří
    x = cas(.55)
    add(efekty, 9.42, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 5.5) + 24) / SR) * np.exp(-x * 2.4) * .9 + sum_(.55, 80, 900) * np.exp(-x * 7), .30)
    chor(9.60, 1.9, .022, (55, 62, 67, 71, 74)), chor(11.45, 1.8, .026, (60, 64, 67, 72, 76)), vitr(9.6, 13.35, .030)
    latka(10.20, .70, .075, 900, 6500, 3), svist(10.20, .80, .10, 200, 1500)
    for i in range(7):                                          # pero za perem
        cinkot(10.26 + .085 * i, .018 + .002 * i, (1319 * 2 ** (i / 7),))
    radost(11.56), svist(12.20, .60, .07, 1500, 300), dopad(12.88, .16, 150, .1), latka(12.88, .14, .07), lup(12.92, .10, 700, 1000), vrk(13.06, .15)
    # letadlo nemá peří… ale má klapky
    letiste(13.44, 16.32, .050), vitr(13.4, 16.35, .035)
    cinkot(13.56, .026, (2093, 2637)), lup(14.40, .13, 320, 900), svist(14.42, .22, .08, 600, 3600), cvak(14.62, .26, 1500), lup(14.63, .12, 1000, 1500), dopad(14.86, .16, 130, .1), latka(14.86, .12, .07)
    add(hudba, 15.02, pizz(nota(43), .8), .15), cvak(15.12, .05, 1700)
    for t in (15.56, 15.82):
        servo(t, .13, .06), cvak(t + .12, .16, 1200)
    radost(15.94, .036)
    # špatná páčka, holub vrtí hlavou, správná páčka
    motor([(16.35, 104, .34), (17.45, 104, .34), (17.62, 122, .85), (18.00, 124, .80), (18.35, 104, .36), (18.9, 100, .36)], .30), okno(16.35, 18.9, .045, 11)
    zlodej(16.40, .19, GR, .070, 18.85), lup(16.55, .08, 600, 1050), kocka(16.76, (430, 480, 610), .28, .11), cvak(17.24, .16, 1100), vrz(17.42, .14, .05, 200, 340), svist(17.52, .46, .18, 200, 2600), kocka(17.60, (760, 1080, 940), .30, .15), kridla(17.60, 17.9, .12, .06)
    vrk(17.44, .10, 250), latka(17.72, .06, .05), latka(17.86, .06, .05), cvak(18.02, .24, 1900), cvak(18.20, .24, 1900), lup(18.26, .05, 600, 900), vrz(18.50, .27, .07, 200, 430), cvak(18.78, .28, 800)
    # klapky vyjíždějí
    motor([(18.9, 98, .40), (19.4, 92, .42), (20.3, 90, .42)], .28), okno(18.9, 20.3, .045, 9)
    servo(18.98, .36, .06, 230), nahani(18.95, .42, .045, 200, 480), dopad(19.34, .22, 125, .14), radost(19.40), chor(19.3, 1.0, .028, (62, 66, 69, 74, 78))
    # vznáší se a dráha utíká: třetina, druhá třetina, konec!
    motor([(20.3, 90, .34), (21.6, 88, .42), (22.0, 92, .55), (22.22, 116, 1.1), (22.7, 122, 1.0), (23.0, 118, .75)], .32), bubinek(20.4, 22.0, .032), vitr(20.3, 23.0, .05)
    for t, g, n in ((20.72, .16, 43), (21.40, .19, 45), (22.00, .24, 47)):
        svist(t - .16, .34, .14, 300, 3200), tympan(t, g), add(hudba, t, pizz(nota(n), .6), .14)
    for q in (41, 47, 50, 56):
        add(hudba, 22.02, zest(nota(q), .55), .050)
    svist(22.08, .75, .28, 160, 3600), kocka(22.10, (620, 980, 1120, 900), .5, .14)
    # z vánice se vynoří dopravní letadlo
    proudak([(23.0, 1250, .22, .20), (24.2, 1450, .50, .45), (25.2, 1650, .95, .85), (25.9, 1600, 1.05, .75)], .22), vitr(23.0, 25.9, .05), letiste(23.02, 25.86, .036, posun=-2)
    svist(23.42, .18, .09, 500, 3200), dopad(24.05, .14, 46, .6)
    # vír na konci křídla: holub v něm krouží, winglet ho zkrotí
    proudak([(25.9, 1500, .45, .40), (27.8, 1480, .38, .34), (29.7, 1420, .45, .35)], .18)
    for i in range(6):
        svist(25.94 + .24 * i, .30, .17 - .012 * i, 260, 2600)
    for t, f in ((26.02, 330), (26.42, 352), (26.84, 340)):
        vrk(t, .13, f)
    vrz(26.72, .28, .06, 220, 500), boing(27.00, .22, 175), radost(27.04), nahani(25.95, .75, .035, 300, 900), svist(26.95, .80, .14, 2600, 200)
    kridla(27.35, 28.32, .17, .11, 2), dopad(28.38, .12, 160, .1), lup(28.40, .08, 700, 1000)
    for t in np.arange(28.42, 28.98, .08):                      # oklepe se
        latka(t, .06, .05, 700, 5200)
    cinkot(28.62, .040, (2093, 2637, 3136)), cinkot(28.74, .034, (2637, 3520)), vrk(29.12, .13), chor(27.5, 2.0, .020, (57, 64, 69, 72, 76))
    # dosedne, obraceč se otevře a motory zaberou proti pohybu
    proudak([(29.7, 1400, .40, .30), (30.7, 1250, .35, .25), (31.12, 1450, .80, .45), (31.6, 2050, 1.5, .95), (32.4, 2200, 1.8, 1.0), (33.1, 1800, 1.0, .5), (33.7, 1300, .40, .25), (34.8, 1150, .16, .12)], .25)
    for t, g in ((29.92, .55), (30.16, .36)):                   # kola zapískají
        dopad(t, g, 50, .5), vrz(t, .16, .10 * g / .55, 1250, 800), svist(t, .30, .30 * g / .55, 900, 5200), tympan(t, g * .4)
    auto_(29.92, 33.32, .11), vrz(30.10, .22, .05, 240, 420), cvak(30.30, .20, 900), vrz(30.82, .28, .08, 260, 430), cvak(31.12, .32, 760), dopad(31.12, .22, 90, .2), radost(31.18, .05)
    nahani(31.2, 1.25, .060, 120, 620), bubinek(31.3, 32.46, .040)
    svist(32.16, .90, .46, 120, 4300), dopad(32.52, .50, 52, .55), latka(32.52, .70, .22, 300, 4600, 5), kocka(32.50, (520, 640, 560), .20, .05)
    for i, t in enumerate((32.68, 32.76, 32.86)):               # tři noví sněhuláci
        lup(t, .15, 360 + 70 * i, 980 + 160 * i)
    vrz(33.02, .34, .07, 980, 700), dopad(33.38, .26, 64, .3), vrz(33.44, .30, .04, 190, 130), cvak(33.90, .22, 860), vitr(33.0, 34.8, .045)
    for i, n in enumerate((67, 71, 74)):
        add(hudba, 33.52 + .16 * i, pizz(nota(n), .5), .12)
    cakanec(34.42, .22, .09)
    # Arny na druhý pokus; holub před sklem navádí
    motor([(34.8, 98, .34), (36.2, 94, .32), (37.2, 92, .30)], .30), okno(34.8, 37.2, .040, 10), tikani(34.9, 38.8, .045), kridla(34.9, 36.9, .11, .24)
    for t in (35.30, 36.05, 36.70):
        vrk(t, .08, 300)
    for i in range(8):
        add(hudba, 34.86 + .5 * i, pizz(nota((43, 50, 44, 50)[i % 4]), .4), .11)
    motor([(37.2, 92, .10), (38.6, 94, .18)], .28), bubinek(37.2, 38.95, .032), vrz(37.55, .20, .030, 150, 110), vrz(38.12, .20, .030, 160, 120), vitr(37.2, 38.6, .04)
    # poskočí, dosedne, klouže… a vrtule se zastaví holubovi těsně nad hlavou
    motor([(38.6, 94, .45), (39.0, 90, .48), (39.7, 86, .45), (40.2, 72, .45), (40.6, 50, .42), (40.9, 28, .35), (41.02, 14, .2)], .32)
    for t, g in ((39.0, .40), (39.42, .28), (39.70, .24)):
        dopad(t, g, 82, .25), vrz(t + .01, .11, .06, 900, 640), latka(t, .22, .13, 500, 4300, 6), lup(t + .06, .08, 300, 700)
    latka(39.80, 1.20, .16, 400, 4600, 9), svist(39.80, 1.15, .18, 2600, 180), vrz(40.20, .78, .045, 460, 170), kocka(39.76, (760, 1040, 980, 860), .9, .16), nahani(39.8, 1.15, .045, 700, 180)
    for t in (39.12, 39.34, 39.88, 40.12, 40.46):               # holub si nerušeně zobe
        cvak(t, .055, 2100)
    for t in (40.62, 40.80, 40.95):
        dopad(t, .22, 60, .08)
    cvak(41.02, .16, 1000), vrz(41.03, .12, .04, 180, 120), vrk(41.06, .13, 280)
    # přistál!
    valkyry(41.18, .062, 43.66, .100, 0, 1), chor(41.20, 1.5, .030, (62, 66, 69, 74, 78)), pokrik(41.20, .08, .6), cinkot(41.3, .030, (1568, 2093, 2637))
    for i in range(4):
        dopad(41.62 + .425 * i, .14, 130, .09), latka(41.62 + .425 * i, .08, .05)
    lup(42.36, .10, 300, 800), svist(42.38, .46, .11, 400, 3000), latka(42.90, .24, .13, 400, 3400), dopad(42.90, .18, 110, .14), kocka(42.98, (520, 640, 600), .36, .17)
    x = cas(3.7)                                                # přede
    add(efekty, 43.20, sum_(3.7, 60, 420) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * x))) * (.55 + .45 * np.sin(2 * np.pi * .8 * x)) * obal(3.7, .15, .06), .16)
    # holub se plíží, rozhlédne se, brýle, knipl
    zlodej(43.72, .18, GR, .080, 45.20)
    for i in range(6):
        cvak(43.76 + .10 * i, .055, 2100)
    lup(44.42, .06, 620, 860), lup(44.66, .06, 860, 620), cvak(44.80, .20, 1700), cinkot(44.82, .075, (2637, 3520)), lup(44.94, .10, 340, 880), dopad(45.18, .16, 140, .1)
    for t in (45.28, 45.40, 45.50, 45.57):
        dopad(t, .24, 66, .09)
    motor([(45.30, 34, .5), (45.62, 82, .55), (46.4, 92, .30), (47.3, 100, .30), (48.4, 112, .24)], .28), letiste(45.62, 46.96, .040), vitr(45.6, 48.4, .035)
    # „Tati? Kdo sedí v tvém letadle?“ – úsměvy zhasnou
    desky(46.96, .20, .09), add(hudba, 47.18, pizz(nota(43), .8), .16), add(hudba, 47.58, pizz(nota(42), .8), .16), vrz(47.60, .30, .030, 150, 110), cvak(48.14, .05, 1700)
    # věž volá
    motor([(48.4, 114, .20), (49.0, 116, .34), (49.8, 104, .20), (50.8, 100, .06)], .30), vysil(48.62, .10, .06), vysil(52.10, .09, .05), lup(49.74, .13, 320, 950), tympan(49.78, .18), nahani(49.85, .92, .045, 180, 900)
    # pilot se podívá do kamery a pokrčí křídly
    motor([(50.8, 104, .34), (52.6, 106, .34)], .32), okno(50.8, 52.6, .050, 13), kridla(50.8, 52.6, .09, .152, 3), valkyry(50.82, .052, 52.56, .104, 0, 1)
    lup(51.35, .10, 520, 1300), latka(52.04, .16, .10), vrk(52.12, .17)
    # Mňau?!
    kocka(52.78, (560, 900, 1040, 980, 820, 600), .72, .38), vitr(52.6, 57.4, .05), motor([(52.6, 108, .10), (53.4, 112, .50), (53.85, 116, 1.4), (54.0, 98, 1.2), (54.4, 92, .55), (55.2, 104, .42), (56.2, 100, .34), (57.4, 106, .20), (60.0, 108, .08)], .36)
    svist(53.62, .66, .40, 130, 4200), latka(53.88, .5, .15, 400, 4200, 5)
    # letka mizí v soumraku, Arny běží za letadlem, Pepa zametá dál
    valkyry(54.36, .056, 57.36, .100, 0, 1), kridla(54.4, 57.3, .13, .11, 3), sklouz(54.95, 1.05, 480, 1250, .055, .04), svist(55.0, .9, .16, 250, 2800), vrk(55.30, .10), vrk(56.35, .09, 292)
    for i, t in enumerate(np.arange(54.44, 57.4, .105)):
        dopad(t, .09 * np.exp(-i / 14), 190, .05)
    kocka(56.10, (700, 1020, 960, 820), .5, .07)
    spokojene(57.60, 60, .075, 0), vitr(57.4, 60, .085)
    for t in np.arange(60 - 13 * np.pi / 8.5, 59.95, np.pi / 8.5):
        latka(t, .27, .075, 1500, 7000, 4)


# ============================================================================ titulky navíc
S_ = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
def radek(a, b, text, y, vel, barva="FFFFFF", x=540, nav="", vrstva=1):
    """Pevný nápis: barva RRGGBB, y = horní okraj."""
    bgr = barva[4:] + barva[2:4] + barva[:2]
    return f"Dialogue: {vrstva},{S_(a)},{S_(b)},S,{{\\pos({x},{y})\\fs{vel}\\c&H{bgr}&\\bord{max(5, vel // 11)}{nav}}}{text}\n"


VSKOK = "\\fscx60\\fscy60\\t(0,110,\\fscx106\\fscy106)\\t(110,190,\\fscx100\\fscy100)"


def navic():
    v = ""
    if DIL == "1":
        for dx, b in ((-9, "FF2A4A"), (9, "2AE0FF"), (0, "FFFFFF")):      # rozjetá kazeta
            v += radek(4.25, 5.0, "O 5 MINUT\\NDŘÍV", 215, 150, b, 540 + dx, "\\bord0\\alpha&H60&" if dx else "", 1 + (dx == 0))
        v += f"Dialogue: 2,{S_(4.25)},{S_(5.0)},S,{{\\an7\\pos(70,120)\\bord5\\p1}}m 60 0 l 0 45 60 90 m 120 0 l 60 45 120 90{{\\p0}}\n"
        v += radek(5.10, 7.30, "DÍL 1/3: PROČ NESPADNE", 425, 66, "FFC345", nav=VSKOK)
        for i in range(34):                                     # tachometr
            t = 32.50 + i / 12
            km = round(297 * min(1, (i / 31)) ** 1.15)
            v += radek(t, min(35.28, t + 1 / 12), f"{km}", 230, 230, "FF785E" if km > 230 else "FFC345" if km > 120 else "FFFFFF")
        v += radek(32.50, 35.28, "km/h", 470, 84)
        v += radek(57.62, 60, "DÍL 2:\\NJAK SE TO ŘÍDÍ?", 210, 112, "FFC345", nav=VSKOK)
        v += radek(53.54, 54.40, "MŇAU!", 1480, 130, nav=VSKOK)
    if DIL == "2":
        v += radek(2.80, 4.02, "DÍL 2/3: JAK SE ŘÍDÍ", 250, 66, "FFC345", nav=VSKOK)
        v += radek(11.08, 12.33, "1. VÝŠKOVKA", 1350, 104, "39D98A", nav=VSKOK) + radek(12.33, 14.28, "1. VÝŠKOVKA", 95, 104, "39D98A")      # dole, nahoře by kryla holuba
        for a, b, n, bar in ((17.05, 19.93, "2. KŘIDÉLKA", "FFC02E"), (22.95, 25.38, "3. SMĚROVKA", "35C3F3")):
            v += radek(a, b, n, 165, 104, bar, nav=VSKOK)
        for i in range(39):                                     # rychlost padá…
            t = 31.65 + i / 12
            km = round(112 - 41 * min(1, i / 20) ** .8)
            v += radek(t, min(34.9, t + 1 / 12), f"{km}", 190, 210, "FF5E5E" if km < 84 else "FFC345" if km < 98 else "FFFFFF")
        v += radek(31.65, 34.9, "km/h", 405, 80)
        for i in range(24):                                     # …a střemhlav se vrátí
            t = 36.88 + i / 12
            km = round(71 + 129 * min(1, i / 22) ** 1.3)
            v += radek(t, min(38.85, t + 1 / 12), f"{km}", 100, 210, "39D98A" if km > 125 else "FFC345" if km > 88 else "FF5E5E")
        v += radek(36.88, 38.85, "km/h", 315, 80)
        v += radek(51.28, 52.10, "Mňau?", 1500, 120, nav=VSKOK)
        v += radek(57.62, 60, "DÍL 3:\\NPŘISTANE?", 170, 112, "FFC345", nav=VSKOK)
    if DIL == "3":
        v += radek(3.62, 4.98, "DÍL 3/3: JAK PŘISTANE", 250, 66, "FFC345", nav=VSKOK)
        for a, b, n, bar in ((18.96, 20.28, "1. KLAPKY", "FFB92E"), (26.76, 29.62, "2. WINGLETY", "39D98A"), (31.14, 32.48, "3. OBRACEČ TAHU", "35C3F3")):
            v += radek(a, b, n, 165, 104, bar, nav=VSKOK)
        v += radek(52.78, 53.50, "MŇAU?!", 1290, 130, nav=VSKOK)
        v += radek(55.10, 59.40, "KDO LÉTÁ LÍP?\\NKOČKA, NEBO HOLUB?", 190, 96, "FFC345", nav=VSKOK)
    return v


# úpravy vět (věta → filtr) a místa titulků, kde by zakryly vtip: (od, do, y); základ je y 1235
RADIO = "asplit[a][b];[a]highpass=f=420,lowpass=f=3300,volume=1.5[c];[b]volume=0.30[d];[c][d]amix=inputs=2:normalize=0"
UPRAVY = {"1": {0: RADIO}, "2": {}, "3": {0: RADIO + ",aecho=0.85:0.75:95|190:0.25:0.12", 8: RADIO, 16: RADIO}}[DIL]
TISE = {"1": (), "2": (), "3": ()}[DIL]
POLOHY = {"1": ((0, 4.25, 1330), (7.35, 9.55, 1500), (9.55, 11.35, 1420), (15.4, 18.65, 300), (18.65, 21.1, 1420), (23.7, 25.35, 300), (25.35, 28.0, 150), (28.0, 35.3, 1480), (37.25, 39.3, 1480), (42.5, 45.25, 1330), (47.6, 51.0, 1420), (51.0, 53.3, 1480)),
          "2": ((0, 2.75, 1570), (2.75, 5.85, 1520), (5.85, 8.22, 1500), (8.22, 9.55, 300), (9.55, 11.0, 1570), (11.0, 12.33, 1650), (12.33, 14.3, 1570), (14.3, 15.65, 230), (15.65, 19.95, 1500), (19.95, 21.75, 1640), (21.75, 25.4, 330), (25.4, 28.6, 1640), (28.6, 31.6, 240), (31.6, 34.9, 1480),
                (34.9, 36.85, 1570), (36.85, 38.85, 1480), (38.85, 39.75, 1700), (43.6, 44.95, 1520), (44.95, 47.5, 1570)),
          "3": ((5.3, 7.3, 1560), (9.42, 13.4, 190), (16.35, 18.9, 1570), (20.3, 23.0, 1500), (25.9, 31.6, 1570), (31.6, 34.8, 1480), (48.4, 52.6, 1570))}[DIL]


# obraz: zrnité tmavé záběry (interiér auta, kokpit) vyčistit; přetočená kazeta, záře nejjasnějších míst a jemné ztmavení rohů
ZRNO = {"1": ((11.34, 12.84), (21.09, 23.69), (40.2, 40.99)), "2": (), "3": ()}[DIL]
PRED = f"nlmeans=s=4:p=5:r=9:enable='{'+'.join(f'between(t,{a},{b})' for a, b in ZRNO)}'" if ZRNO else ""
if DIL == "1":                                                  # v autě je šero: obličeje trochu zesvětlit
    PRED += ",curves=all='0/0 0.22/0.31 0.6/0.72 1/1':enable='between(t,11.34,12.84)+between(t,21.09,23.69)'"
VHS = "rgbashift=rh=16:bh=-16:enable='between(t,4.25,5)',noise=alls=26:allf=t:enable='between(t,4.25,5)',drawgrid=w=iw+9:h=7:t=2:c=black@0.30:enable='between(t,4.25,5)'," if DIL == "1" else ""
# záře se počítá na čtvrtinovém obraze (rychlejší) a míchá v RGB: v YUV by obarvila celý film do fialova
FILTR = VHS + ("split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.74/0 1/1',gblur=sigma=6.5,eq=saturation=1.3,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.36,"
               "curves=all='0/0 0.2/0.168 0.5/0.495 0.8/0.82 1/1',eq=saturation=1.08,format=gbrp,vignette=angle=0.34")


def hlasy():
    """Věty dílu s úpravami a posunutými titulky + zisky, které všechny srovnají na stejnou hlasitost."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    vety, slova, zisky = json.load(open(os.path.join(HERE, "letadla_hlas/slova.json")))[DIL], [], {}
    assert len(vety) == len(ZAC)
    for i, (v, z) in enumerate(zip(vety, ZAC)):
        zdroj, cil = os.path.join(HERE, f"letadla_hlas/{DIL}_L{i:02d}.mp3"), os.path.join(ven, f"L{i:02d}.mp3")
        if i in UPRAVY:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", zdroj, "-af", UPRAVY[i], "-b:a", "192k", cil], check=True)
        else:
            shutil.copy(zdroj, cil)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", cil, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        zisky[i] = float(np.clip(.12 / efektivni(a), .5, 6)) * (.8 if i in TISE else 1)
        slova.append([[a_, b_, next((f"{{\\pos(540,{y})}}" for od, do, y in POLOHY if od <= z + a_ < do), "") + s] for a_, b_, s in v["slova"]])
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


if __name__ == "__main__":
    {"1": dil1, "2": dil2, "3": dil3}[DIL]()
    efekty[:] = np.tanh(efekty / .22) * .22                     # měkký strop: žádný efekt nepřebije hlas
    Q = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
    hudba *= np.clip((.10 / np.sqrt((Q[SR:] - Q[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5      # sóla i tutti na podobnou hlasitost
    HL, ZI = hlasy()
    ven = sys.argv[3] if len(sys.argv) > 3 else f"letadla_dil{DIL}_FINAL.mp4"
    sloz(D, HL, ZAC, ven, ef=1.6, ztis=.78, navic=navic(), zisky=ZI, filtr=FILTR, pred=PRED, crf=20)
    nahled = os.path.join(HERE, f"letadla_NAHLED_dil{DIL}.jpg")
    if len(sys.argv) < 3 and os.path.exists(nahled):            # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, ven), nahled, os.path.join(D, ven.replace(".mp4", "_s_nahledem.mp4")), 60.03, 21)
