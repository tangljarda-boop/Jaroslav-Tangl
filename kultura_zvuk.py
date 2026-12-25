"""Zvuk a složení dílů „Vánoce napůl“: python3 kultura_zvuk.py <díl 1–3> [složka se snimky/] [výstup.mp4]

Česká strana hraje na hrací skříňku a smyčce (volné koledy), španělská na kytaru s tleskáním a kastanětami (vlastní motiv na andaluský postup Am–G–F–E).
"""
import ast
import json
import os
import shutil
import subprocess
import sys

from zvuk_jadro import (C, F_, G, GR, RB, SR, TN, add, akord, bzz, cakanec, cas, cinkot, cvak, dopad, doprovod, efektivni, efekty, housle, hudba, kocka, kolecka, latka, lup, melodie, mlask, nahani,
                        neon, nota, np, obal, obrazek_na_zacatek, pizz, plesk, rana, rng, rolnicky, sbor, skrinka, sloz, sum_, svist, valcik, vitr, vrz, zlodej, zvon)

HERE = os.path.dirname(os.path.abspath(__file__))
DIL = sys.argv[1]
D = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f"kultura_out/dil{DIL}"))
ZAC = next(ast.literal_eval(u.value) for u in ast.parse(open(os.path.join(HERE, f"kultura_dil{DIL}.py")).read()).body if isinstance(u, ast.Assign) and getattr(u.targets[0], "id", "") == "ZAC")      # začátky vět jsou jen v režii
VACLAV = [(72, 1), (72, 1), (72, 1), (74, 1), (72, 1), (72, 1), (67, 2), (69, 1), (67, 1), (69, 1), (71, 1), (72, 2), (72, 2),
          (79, 1), (77, 1), (76, 1), (74, 1), (76, 1), (74, 1), (72, 2), (69, 1), (67, 1), (69, 1), (71, 1), (72, 2), (72, 2)]      # „Dobrý král Václav“ (Piae Cantiones 1582)
FALSETA = [(69, 1), (72, 1), (76, 1), (74, 1), (72, 1), (71, 1), (69, 2), (67, 1), (71, 1), (74, 1), (72, 1), (71, 1), (69, 1), (67, 2),
           (65, 1), (69, 1), (72, 1), (71, 1), (69, 1), (67, 1), (65, 2), (64, 1), (68, 1), (71, 1), (74, 1), (72, 1), (71, 1), (68, 1), (64, 1)]      # vlastní kytarový motiv
KYT = {"Am": (45, 52, 57, 60, 64), "G": (43, 50, 55, 59, 62), "F": (41, 48, 53, 57, 60), "E": (40, 47, 52, 56, 59)}
AND = ("Am", "G", "F", "E")


# ---------------------------------------------------------------------------- španělské nástroje
def struna(f, d=1.3):
    """Kytarová struna (Karplus–Strong po celých periodách)."""
    n = int(SR / f - .5)
    b = rng.uniform(-1, 1, n)
    b, kusy = b + np.roll(b, 1) + np.roll(b, 2), []
    b /= np.abs(b).max()
    for _ in range(int(d * SR / n) + 1):
        kusy.append(b)
        b = .996 * .5 * (b + np.roll(b, 1))
    return np.concatenate(kusy)[:int(d * SR)] * obal(d, .002, .12)


def uhoz(t, ak, gain, dolu=True, d=.9):
    for i, n in enumerate(KYT[ak] if dolu else KYT[ak][::-1]):
        add(hudba, t + i * .012, struna(nota(n), d), gain * .55)


def tlesk(t, gain):
    for u, g in ((0, 1), (.011, .7), (.022, .5)):
        add(hudba, t + u, sum_(.08, 850, 5200) * np.exp(-cas(.08) * 70), gain * g)


def kast(t, gain, n=1, krok=.062):
    x = cas(.05)
    for i in range(n):
        add(hudba, t + i * krok, (np.sin(2 * np.pi * 2350 * x) + .6 * np.sin(2 * np.pi * 3480 * x)) * np.exp(-x * 110), gain * (.6 + .4 * (i == n - 1)))


def rumba(t0, t1, doba, gain, tles=1., melo=True):
    """Takt = 8 osminek: údery na 1, 4 a 7, mezi nimi lehce zpět; tleskání do mezer, kastaněty na konci taktu."""
    i = 0
    while t0 + i * doba < t1 - .03:
        t, k_, ak = t0 + i * doba, i % 8, AND[i // 8 % 4]
        if k_ in (0, 3, 6):
            uhoz(t, ak, gain * (1. if k_ == 0 else .75), True, min(.9, t1 - t + .1))
        elif k_ in (2, 5, 7):
            uhoz(t, ak, gain * .35, False, .35)
        if k_ in (2, 6):
            tlesk(t, gain * 1.1 * tles)
        if i % 16 == 13 and t + .19 < t1:
            kast(t, gain * .9 * tles, 3)
        i += 1
    if melo:
        kytara(t0, doba, FALSETA, gain * 1.1, t1)


def kytara(t, doba, noty, gain, az=99, posun=0):
    for n, d in noty:
        if t < az - .03:
            add(hudba, t, struna(nota(n + posun), 1.0), gain)
        t += d * doba


# ---------------------------------------------------------------------------- zvířata a rekvizity
def hlasek(t, body, d, gain, form=(1700, 3100), drs=0., hr=14):
    """Zvířecí hlas: harmonické s formanty, body = průběh výšky, drs = drsnost."""
    x = cas(d)
    f = np.interp(x / d, np.linspace(0, 1, len(body)), body)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h) * (np.exp(-((f * h - form[0]) / 600) ** 2) + .6 * np.exp(-((f * h - form[1]) / 800) ** 2) + .10) for h in range(1, hr))
    s = s / np.abs(s).max() * (1 - drs + drs * (.5 + .5 * np.sin(2 * np.pi * 62 * x)))
    add(efekty, t, s * obal(d, .012, min(.08, d * .4)), gain)


def kvok(t, gain):
    for u, b, d in ((0, (420, 560, 430), .07), (.13, (430, 590, 440), .07), (.27, (480, 900, 620), .17)):
        hlasek(t + u, b, d, gain, drs=.3)


def kikiriki(t, gain):
    for u, b, d in ((0, (620, 820), .11), (.14, (780, 960), .09), (.26, (900, 1050), .10), (.39, (1050, 1280, 1230, 1100, 640), .50)):
        hlasek(t + u, b, d, gain, (1900, 3300), drs=.45)


def bee(t, gain):
    hlasek(t, (330, 360, 340, 300), .34, gain, (900, 2400), drs=.8)


def prd(t, d, gain):
    x = cas(d)
    f = 96 + 26 * np.sin(x * 21) + 14 * np.sin(x * 47) - 30 * x / d
    s = np.tanh(3.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(f / 4) / SR)))
    add(efekty, t, (s * .7 + sum_(d, 200, 1500) * .25) * obal(d, .012, d * .3), gain)


def rev(t, d, gain):                                            # velbloudí mručení
    hlasek(t, (150, 190, 170, 120), d, gain, (620, 1500), drs=.7, hr=20)


def drevo(t, gain, f=620):                                      # klacek do polena
    x = cas(.12)
    add(efekty, t, (np.sin(2 * np.pi * f * x) + .6 * np.sin(2 * np.pi * f * 1.62 * x)) * np.exp(-x * 60) + sum_(.12, 300, 3500) * np.exp(-x * 120) * .6, gain)


def cara(t0, t1, gain, dolu=False):                             # neonová čára sviští po podlaze
    d = t1 - t0
    x = cas(d)
    f = 180 * 7 ** ((1 - x / d) if dolu else x / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    add(efekty, t0, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sign(np.sin(2 * np.pi * 100 * x))) * obal(d, .03, .06) * .5 + sum_(d, 2500, 9000) * obal(d, .03, .06) * .25, gain)


def kopyta(t0, t1, krok, gain):
    for i, t in enumerate(np.arange(t0, t1, krok)):
        rana(t, gain * (.6 if i % 2 else 1), 760 if i % 2 else 640), dopad(t, gain * .8, 120, .08)


def srk(t0, t1, gain):                                          # velbloud pije
    for i, t in enumerate(np.arange(t0, t1, .30)):
        add(efekty, t, sum_(.19, 500, 2600) * obal(.19, .06, .05) * (.5 + .5 * np.sin(cas(.19) * 190)), gain), lup(t + .17, gain * .8, 240, 420)


def liti(t0, t1, gain):                                         # voda teče do misky a výška stoupá
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 700, 5200) * obal(d, .08, .10) * (.7 + .3 * np.sin(x * 31)), gain)
    for t in np.arange(t0, t1 - .1, .07):
        u = (t - t0) / d
        lup(t + rng.uniform(0, .05), gain * .9, 380 + 420 * u, 620 + 600 * u)


def more(t0, t1, gain):
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 120, 1500) * (.35 + .65 * np.sin(np.pi * (x + t0) / 3.1) ** 2) * obal(d, .1, .12), gain)


def davu(t0, t1, gain):                                         # hlučná hostina: změť hlasů bez slov
    for i in range(int((t1 - t0) * 11)):
        t = rng.uniform(t0, t1 - .3)
        d, f = rng.uniform(.10, .26), rng.uniform(130, 330)
        hlasek(t, (f, f * rng.uniform(.9, 1.35), f * rng.uniform(.8, 1.1)), d, gain * rng.uniform(.4, 1), (rng.uniform(500, 1000), rng.uniform(1300, 2300)), hr=10)


def pribory(t0, t1, gain, krok=.33):
    for t in np.arange(t0, t1, krok):
        rana(t + rng.uniform(0, .12), gain * rng.uniform(.4, 1), rng.uniform(2300, 3700))


def tikani(t0, t1, gain):
    for i, t in enumerate(np.arange(t0, t1, .5)):
        cvak(t, gain, 1900 if i % 2 else 1500)


def bubinek(t0, t1, gain, krok=.045):                           # víření
    n = int((t1 - t0) / krok)
    for i in range(n):
        add(efekty, t0 + i * krok, sum_(.05, 500, 7000) * np.exp(-cas(.05) * 70), gain * (.4 + .6 * i / n))


def desky(t, d, gain):                                          # gramofon se zadrhne
    x = cas(d)
    add(efekty, t, sum_(d, 600, 6500) * np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-x * 7)) / SR) * obal(d, .01, .05) * 1.4, gain)


def cislo(t, n, gain=.055):                                     # neonové číslo rozdílu: cvaknutí, akord a pokaždé o tón výš
    neon(t, .85, gain), dopad(t, .16, 62, .35)
    akord(t + .02, tuple(m + n % 3 for m in (60, 67, 72, 76)), .045, .8), uhoz(t + .06, "Am", .05)


def pokrik(t, gain, d=.5):                                      # jásot dětí
    for i in range(9):
        f = rng.uniform(420, 760)
        hlasek(t + rng.uniform(0, .12), (f * .8, f * 1.25, f * 1.2, f), d * rng.uniform(.7, 1.1), gain * rng.uniform(.5, 1), (1100, 2700), hr=10)


# ============================================================================ díl 1
def dil1():
    # kohout na gauči
    kvok(.52, .10), svist(.60, .50, .12), kvok(2.78, .10), lup(.02, .10, 300, 900)
    melodie(.12, .20, RB, .085, 0, "pizz", 3.30), doprovod(.12, .20, [C, C, C, C], .075, 4, 3.30)
    # čára, neony a převlek
    cara(3.40, 4.32, .055), neon(4.20, .50, .060), neon(5.02, .55, .060), svist(4.96, .22, .10, 700, 5000), cinkot(5.04, .040)
    for i, t in enumerate((3.55, 3.85, 4.42, 4.72, 5.02, 5.32, 5.62)):
        dopad(t, .06, 190, .07)
    valcik(3.45, .21, (C, G), .050, 4.95), melodie(3.45, .21, VACLAV, .055, 0, "skrinka", 4.95)      # vlevo hrací skříňka…
    rumba(5.02, 5.95, .155, .075, 1.)                           # …za čárou kytara
    # anděl, nebo kohout
    lup(6.16, .12, 260, 760), lup(6.62, .11, 500, 1300), cinkot(6.64, .035, (2093, 2637, 3136, 4186))
    sbor(6.62, 1.7, .036), melodie(6.0, .29, TN, .055, 12, "skrinka", 8.5)
    for u, n in ((0, 72), (.13, 72), (.26, 79)):                # andělova trubka
        x = cas(.16)
        add(hudba, 8.0 + u, np.tanh(2 * np.sin(2 * np.pi * nota(n) * x) + .7 * np.sin(4 * np.pi * nota(n) * x)) * obal(.16, .015, .05), .050)
    for u in (0, .09, .18, .27):
        latka(8.52 + u, .07, .09, 300, 3000)
    dopad(8.94, .10, 170, .10), lup(9.02, .22, 900, 180), plesk(9.02, .22), svist(9.06, .40, .07, 900, 4000), dopad(9.54, .20, 130, .15), kikiriki(9.44, .17), latka(9.50, .5, .035)
    # 1: večeře
    cislo(10.46, 1), svist(11.60, .42, .11), pribory(11.75, 12.9, .05, .16), davu(11.75, 12.95, .012)
    melodie(11.70, .19, FALSETA, .045, 0, "pizz", 12.95)
    tikani(13.0, 19.9, .055), pribory(13.3, 19.0, .030, .74)
    melodie(13.05, .34, TN, .030, 12, "skrinka", 19.8), valcik(13.05, .34, (C, C, C, C, G, G, C, C), .016, 19.8)
    vrz(14.62, .34, .055, 220, 330), dopad(15.98, .10, 120, .12), svist(15.20, .12, .05)
    for t in (15.24, 15.40, 15.56):                             # „ts ts ts“
        add(efekty, t, sum_(.07, 3800, 9500) * obal(.07, .008, .03), .055)
    vrz(17.0, .5, .022, 150, 190), svist(19.14, .20, .09, 900, 5000), lup(19.36, .12, 500, 1300)
    # hlučná hostina
    rumba(19.92, 24.38, .150, .085), davu(19.95, 24.35, .020), pribory(19.95, 24.3, .060, .13), vrz(21.46, .30, .05, 230, 360), dopad(21.9, .12, 100, .14)
    for t in (20.5, 21.1, 22.7, 23.4):
        cinkot(t, .025, (2489, 3322))
    dopad(24.42, .40, 58, .5), svist(24.36, .30, .14, 500, 6000)
    for i, t in enumerate((25.40, 25.70, 26.00)):               # rozsvítí se tři vesnice
        lup(t, .12, 420 + 90 * i, 980 + 160 * i), cinkot(t + .02, .028, (1568 + 200 * i,)), more(t, t + .5, .02)
    # 2: po večeři
    cislo(26.66, 2)
    melodie(27.60, .115, RB, .070, 0, "skrinka", 30.10), doprovod(27.60, .115, [C, C, C, C, F_, C], .070, 4, 30.10)
    for t in np.arange(27.62, 30.0, .21):
        latka(t, .17, .075, 1500, 9000, 16)
    lup(28.95, .20, 260, 900), kocka(29.02, (620, 900, 760), .26, .13), latka(28.90, .3, .05)
    more(30.12, 34.4, .045)
    for t in (30.16, 31.0, 31.84):                              # zvony ke kohoutí mši
        zvon(t, .060, 262), zvon(t + .42, .040, 330)
    kytara(30.14, .24, FALSETA, .070, 32.6)
    for t in np.arange(30.3, 31.2, .30):
        dopad(t, .06, 150, .08), latka(t, .09, .03, 800, 4000)
    svist(31.16, .56, .07), kikiriki(31.76, .15)
    lup(32.70, .11, 260, 760), lup(33.40, .13, 500, 1300), lup(33.72, .12, 700, 1700), kolecka(32.66, 33.75, .060)
    kytara(32.72, .30, [(64, 1), (65, 1), (64, 1), (60, 1), (59, 2)], .060, 34.4)
    # 3: kdo je nosí
    cislo(34.50, 3)
    sbor(35.60, 2.6, .034), melodie(35.55, .25, TN, .055, 12, "skrinka", 38.7)
    for t in np.arange(36.20, 37.6, .125):
        add(efekty, t, skrinka(nota(96 if int(t * 8) % 2 else 93), .5), .045)
    rolnicky(36.2, 38.2, .125, .030)
    for i, t in enumerate((36.62, 37.12, 37.62, 38.06)):
        lup(t, .13, 420 + 70 * i, 1100 + 120 * i), cinkot(t + .02, .025)
    lup(38.86, .14, 300, 900), dopad(38.90, .10, 150, .1), latka(40.02, .26, .10, 1200, 8000), plesk(40.30, .12)
    kytara(38.84, .22, [(64, 1), (65, 1), (68, 1), (65, 1), (64, 1), (65, 1), (68, 1), (71, 1)], .060, 40.7)
    rumba(40.72, 42.54, .150, .080, .7), kopyta(40.74, 42.5, .19, .10), rolnicky(40.8, 42.5, .30, .030), rev(41.7, .5, .08)
    for t in np.arange(42.62, 44.7, .34):                       # žvýkání do ucha
        mlask(t, .055, 1)
    x = cas(.30)
    add(efekty, 44.74, sum_(.30, 400, 3200) * np.sin(np.pi * x / .30) * (.6 + .4 * np.sin(x * 150)), .16), lup(45.0, .16, 300, 900)
    # výtah s výtahovou hudbou
    x = cas(.9)
    vrz(45.2, .75, .020, 60, 66), add(efekty, 46.02, np.sin(2 * np.pi * 1319 * x) * np.exp(-x * 5), .10), add(efekty, 46.22, np.sin(2 * np.pi * 1047 * x) * np.exp(-x * 5), .08), latka(46.18, .46, .045, 200, 1500, 3)
    melodie(46.55, .17, RB, .050, 0, "skrinka", 47.60), doprovod(46.55, .17, [C, C], .050, 4, 47.60), rev(46.95, .45, .08)
    # miska s vodou
    more(47.66, 54.5, .030), liti(47.66, 49.35, .050), kytara(47.72, .27, FALSETA, .060, 51.0), srk(49.95, 51.1, .060)
    srk(51.1, 53.0, .070)
    for t, n in ((51.10, 40), (51.62, 39), (52.14, 38)):        # někdo pije z Arnyho misky
        add(hudba, t, pizz(nota(n), .9), .26), add(hudba, t, pizz(nota(n - 12), .9), .20), kast(t + .26, .05, 1)
    vrz(52.45, .16, .06, 900, 320), kocka(52.66, (380, 460, 330), .34, .11, .7), svist(53.08, .34, .12), dopad(53.42, .10, 150, .12), rev(53.46, .5, .10), svist(53.44, .55, .08, 200, 1800)
    nahani(53.3, .8, .030, 300, 1300), cinkot(54.14, .060, (1568, 2093, 2637, 3136, 4186)), uhoz(54.14, "Am", .09)
    # příště: fazole
    zlodej(54.60, .25, GR, .085, 57.6), vrz(56.10, .28, .05, 700, 1500), lup(56.42, .13, 500, 1400), cinkot(56.44, .030), lup(57.05, .06, 900, 1200), lup(57.15, .06, 1200, 900)
    neon(57.72, .75, .060), uhoz(57.74, "E", .10, d=1.3), kast(57.95, .07, 4)
    svist(59.06, .20, .11), lup(59.20, .16, 300, 900), kvok(59.50, .10)


# ============================================================================ díl 2
def dil2():
    # au!
    cvak(.29, .16, 1500), rana(.29, .16, 1900), latka(1.12, .35, .03), svist(1.48, .34, .06), cinkot(2.05, .050, (2637, 3136, 4186))
    rumba(.02, .30, .150, .080, 1., False), kytara(1.0, .20, [(64, 1), (65, 1), (68, 1), (71, 1), (69, 1), (68, 1), (65, 1), (64, 2)], .070, 2.9)
    for t in np.arange(2.97, 3.95, .30):
        plesk(t, .13), plesk(t + .15, .07)
    rumba(2.95, 6.45, .150, .070, .6)
    for t in np.arange(4.26, 5.9, .055):                        # účtenka se odvíjí
        cvak(t, .045, 2600)
    latka(4.26, 1.6, .045, 2000, 9000, 22)
    for i, t in enumerate((5.42, 5.49, 5.56, 5.63)):
        lup(t, .11, 320 + 110 * i, 900 + 170 * i)
    davu(5.5, 6.45, .016), svist(6.48, .24, .16, 400, 6500), dopad(6.68, .30, 60, .4)
    lup(7.12, .13, 400, 1200), vrz(7.16, .14, .05, 700, 1400)
    # 4: štěstí na talíři
    cislo(7.62, 4)
    melodie(8.95, .26, VACLAV, .050, 0, "skrinka", 14.35), valcik(8.95, .26, (C, C, G, C, C, G, C, C), .026, 14.35)
    pribory(9.0, 10.8, .045, .5), cinkot(9.34, .024, (2637,)), cinkot(9.42, .024, (3136,)), latka(9.75, .22, .03), kocka(10.12, (520, 760, 620), .22, .09), svist(10.33, .22, .07)
    rana(10.88, .09, 2700), latka(10.9, .30, .03), cinkot(12.10, .050, (2093, 2637, 3136, 4186, 5274)), svist(12.44, .26, .05, 900, 4000), rana(13.14, .16, 2200), rana(13.20, .08, 2900)
    vrz(13.45, .28, .05, 60, 90), nahani(13.40, .34, .030, 200, 1200), dopad(13.72, .16, 90, .2)
    for i in range(24):                                         # mince
        rana(13.74 + .030 * i + rng.uniform(0, .02), .055 * rng.uniform(.5, 1), rng.uniform(3400, 5200))
    uhoz(14.42, "Am", .08), kytara(14.44, .15, FALSETA, .065, 16.30)
    for t in (14.46, 14.78, 15.56):
        lup(t, .11, 420, 900)
    for t in (14.72, 15.04):
        dopad(t, .07, 230, .06)
    lup(15.14, .05, 900, 1200), lup(15.36, .05, 1200, 900), cakanec(15.88, .34, .07), lup(16.12, .08, 420, 200)
    lup(16.54, .14, 350, 1000), uhoz(16.40, "E", .07)
    for i in range(10):                                         # peněženka uletí
        latka(16.60 + .105 * i, .07, .060, 400, 3500)
    svist(16.86, .7, .09, 400, 3500), svist(17.0, .14, .08), svist(17.30, .14, .08), plesk(17.40, .12)
    # král
    svist(17.80, .5, .06, 800, 5000), sbor(18.30, .95, .058), cinkot(18.34, .050, (2093, 2637, 3136, 4186))
    rumba(19.42, 22.90, .150, .070), svist(19.95, .5, .05), dopad(20.96, .12, 160, .12), cinkot(20.98, .055, (1568, 2093, 2637, 3136, 4186))
    for i in range(12):
        lup(21.30 + .07 * i, .030, rng.uniform(500, 900), rng.uniform(1300, 2200))
    for t in np.arange(21.4, 22.85, .30):
        plesk(t, .11), plesk(t + .15, .07)
    pokrik(21.32, .030, .6), lup(21.90, .13, 500, 1400), kocka(22.02, (560, 820, 700), .24, .09)
    # 5: co zpívají děti
    cislo(22.96, 5)
    melodie(23.98, .30, TN, .070, 12, "skrinka", 26.45), valcik(23.98, .30, (C, C, C, C), .040, 26.45), sbor(24.0, 2.3, .030)
    kocka(25.55, (480, 700, 760, 700, 520), .85, .14, .35)      # Arny zpívá s nimi
    x = cas(2.1)
    add(efekty, 26.54, sum_(2.1, 900, 5200) * (.45 + .55 * np.sign(np.sin(2 * np.pi * 7.5 * x))) * obal(2.1, .08, .1), .055)      # buben losuje
    for t in np.arange(26.56, 28.6, .061):
        rana(t, .034 * rng.uniform(.4, 1), rng.uniform(1700, 2600))
    nahani(26.6, 1.0, .030, 220, 900), lup(27.50, .13, 500, 1400), cinkot(28.05, .060, (2093, 2637, 3136))
    uhoz(28.78, "Am", .06), kast(29.0, .05, 2), neon(29.36, .8, .060), cinkot(29.42, .040, (1568, 2093, 2637, 3136)), sbor(29.42, 1.8, .034)
    svist(31.62, .22, .09), lup(32.02, .14, 600, 1700), cinkot(32.04, .040)
    # jsme bohatí!
    rumba(32.92, 34.04, .130, .095, 1.2)
    for i in range(3):
        vrz(32.96 + .52 * i, .10, .06, 300, 200), dopad(32.94 + .52 * i, .14, 90, .16)
    latka(32.95, 1.05, .055, 1500, 8000, 14), pokrik(32.96, .035, .7)
    desky(34.05, .30, .20)                                      # …ticho
    latka(34.14, .22, .06, 1200, 7000), latka(34.32, .42, .06, 1200, 7000), dopad(35.45, .06, 150, .1)
    for t, n in ((34.95, 47), (35.20, 46), (35.45, 45)):        # „kvá, kvá, kvá“
        x = cas(.22)
        add(hudba, t, np.tanh(2.5 * np.sin(2 * np.pi * nota(n) * x + 1.2 * np.sin(2 * np.pi * 7 * x))) * obal(.22, .02, .10), .055)
    latka(35.88, .10, .04), lup(36.14, .06, 900, 500)
    # 6: první svátek
    cislo(36.60, 6)
    melodie(37.74, .28, TN, .050, 12, "skrinka", 40.5), valcik(37.74, .28, (C, C, C, C, G), .024, 40.5)
    lup(39.04, .12, 260, 760), lup(39.18, .10, 500, 1200), lup(39.30, .10, 600, 1400), svist(39.90, .70, .15, 300, 5000), nahani(39.9, .65, .025, 300, 1500)
    more(40.50, 43.3, .075), rumba(40.60, 43.28, .150, .075)
    add(efekty, 40.6, sum_(2.7, 2800, 9000) * (.5 + .5 * np.abs(np.sin(cas(2.7) * 23))) * obal(2.7, .1, .15), .030)      # gril prská
    lup(42.40, .12, 400, 1100), cinkot(42.42, .025)
    # přesně uprostřed: vlevo skříňka, vpravo kytara, obojí naráz
    melodie(43.40, .24, VACLAV, .055, 0, "skrinka", 46.85), rumba(43.40, 46.85, .160, .045, .6, False), more(43.4, 46.9, .030)
    dopad(45.62, .24, 110, .22), latka(45.60, .3, .08, 300, 3000), vrz(45.72, .5, .035, 900, 1000), cinkot(46.15, .055, (3136, 4186, 5274))
    kolecka(46.90, 48.98, .065), svist(47.80, .34, .07), lup(47.94, .14, 400, 1300), cinkot(47.96, .045)
    melodie(46.95, .125, RB, .065, 0, "skrinka", 47.92), rumba(47.94, 48.98, .130, .085, 1.)
    # příště: poleno
    zlodej(49.10, .24, GR, .075, 52.5), lup(49.12, .11, 260, 760), lup(49.85, .12, 300, 1000), vrz(51.22, .44, .045, 140, 260), prd(51.68, .22, .10), lup(51.74, .10, 500, 1400)
    desky(52.62, .16, .08), svist(52.98, .22, .16, 400, 6500), dopad(53.14, .34, 58, .4), bzz(53.62, .05)
    melodie(54.45, .22, [(76, 1), (72, 1), (69, 1), (76, 1), (72, 1), (69, 1)], .050, 0, "skrinka", 55.8)
    lup(54.75, .08, 700, 1100), lup(54.98, .08, 800, 1300), neon(55.42, .7, .060), uhoz(55.44, "Am", .09, d=1.2)
    vrz(55.92, .42, .060, 130, 300), prd(56.36, .42, .20), lup(56.40, .12, 500, 1500), plesk(56.38, .10), dopad(56.98, .14, 150, .14), cinkot(57.0, .050, (2093, 2637, 3136)), pokrik(56.45, .025)
    for t in (57.72, 57.98, 58.30, 58.52):                      # čichání
        add(efekty, t, sum_(.13, 900, 5000) * obal(.13, .06, .03), .060)
    kytara(57.65, .22, [(64, 1), (65, 1), (68, 1), (69, 2), (68, 1), (65, 1), (64, 3)], .055, 59.9), lup(58.84, .06, 500, 380), svist(59.40, .5, .05, 400, 2600)


# ============================================================================ díl 3
def dil3():
    TK = .40
    # poleno kouká
    zlodej(.06, .24, GR, .085, 3.92), vrz(.64, .56, .040, 420, 300), vrz(1.10, .10, .03, 700, 900)
    dopad(.18, .05, 170, .08), dopad(.44, .05, 170, .08)
    lup(1.54, .08, 300, 700), lup(2.18, .06, 700, 400), lup(2.30, .06, 400, 700), cinkot(3.28, .050, (3136, 4186)), lup(3.24, .07, 900, 1300)
    # nakrm, přikryj, buš
    melodie(3.98, .27, TN, .050, 12, "skrinka", 6.05), svist(4.46, .26, .08, 700, 3500), lup(4.74, .17, 520, 170), mlask(4.82, .075, 2, .12)
    latka(5.10, .40, .085, 250, 2600), dopad(5.74, .07, 160, .1), dopad(5.96, .07, 160, .1)
    svist(6.14, .60, .05, 600, 3000), kytara(6.14, .16, [(64, 1), (65, 1), (68, 1), (71, 1), (74, 3)], .070, 7.2)
    for t in (7.28, 7.66):
        svist(t - .16, .16, .12, 700, 5000), drevo(t, .30), dopad(t, .16, 130, .12), uhoz(t, "Am", .07, d=.3), kast(t + .19, .05, 2)
    vrz(8.10, .56, .060, 120, 320), nahani(8.10, .58, .028, 180, 900), prd(8.70, .46, .22), lup(8.72, .14, 500, 1500), dopad(9.24, .10, 170, .12), cinkot(9.26, .050, (2093, 2637, 3136, 4186)), uhoz(9.26, "Am", .08, d=.4)
    # prosím?!
    add(efekty, 9.66, sum_(.34, 500, 6500) * np.exp(-cas(.34) * 9), .24), desky(9.58, .14, .08), svist(9.64, .20, .12, 400, 6000), dopad(9.76, .22, 62, .35)
    for i in range(8):
        lup(9.80 + .05 * i, .030, rng.uniform(500, 900), rng.uniform(300, 500))
    # 7
    cislo(10.54, 7), kolecka(11.92, 13.32, .062), lup(11.94, .11, 260, 760), lup(12.02, .11, 700, 1700), lup(12.68, .12, 500, 1300)
    melodie(11.95, .17, [(64, 1), (67, 1), (72, 1), (71, 1), (67, 1), (64, 1), (65, 1), (69, 1)], .055, 0, "pizz", 13.3)
    sbor(13.42, 1.0, .052), rolnicky(13.42, 14.4, .11, .034), melodie(13.40, .25, TN, .055, 12, "skrinka", 14.4), lup(14.04, .07, 520, 360)
    svist(14.34, .36, .15, 300, 5000), bubinek(14.66, 15.38, .045), nahani(14.7, .68, .025, 200, 900)
    cvak(15.40, .20, 700), dopad(15.40, .30, 60, .4), neon(15.42, .5, .060), neon(15.72, .5, .055), uhoz(15.42, "Am", .11), uhoz(15.72, "E", .11, d=1.2), kast(15.86, .07, 3), pokrik(15.50, .035, .8)
    svist(15.96, .22, .07, 900, 4000), cvak(16.20, .13, 1500), cinkot(16.34, .060, (3136, 4186, 5274)), rumba(16.02, 16.92, .150, .075, .9, False)
    # kakej, milé polínko: klacky drží rytmus
    for i in range(4):
        t = 16.95 + TK * i
        drevo(t, .20, 560 if i % 2 else 680), dopad(t, .06, 150, .08), tlesk(t + TK / 2, .070), uhoz(t, AND[i // 2], .06, d=.3)
    lup(18.80, .11, 260, 760), lup(19.32, .12, 500, 1300), lup(19.50, .12, 560, 1400), lup(19.72, .11, 640, 1600), cinkot(19.34, .030)
    melodie(18.76, .20, [(72, 1), (76, 1), (79, 1), (76, 1), (77, 1), (74, 1), (71, 1), (74, 1), (72, 2)], .055, 0, "skrinka", 20.6)
    for t in np.arange(20.70, 22.6, .5):                        # klacky do dlaní, tlukoucí srdce
        plesk(t, .13), plesk(t + .08, .08), plesk(t + .16, .08), dopad(t + .25, .16, 52, .2), dopad(t + .40, .10, 48, .2)
    for n in (40, 41):
        add(hudba, 20.68, housle(nota(n), 1.95), .060)
    nahani(22.62, 1.45, .040, 140, 1200), bubinek(22.9, 24.05, .040), vrz(22.8, 1.1, .030, 160, 260)
    for n in (64, 65, 71):
        x = cas(1.5)
        add(hudba, 22.62, housle(nota(n), 1.5) * (x / 1.5), .024)
    svist(24.06, .22, .18, 600, 6000), drevo(24.27, .42, 480), dopad(24.27, .40, 60, .4), prd(24.40, .62, .26)
    for i in range(16):
        lup(24.44 + .055 * i, .085, 380 + 45 * i, 980 + 70 * i)
    for i in range(12):
        dopad(25.02 + .06 * i, .08, 140 + 8 * i, .09), latka(25.02 + .06 * i, .06, .03)
    pokrik(24.55, .055, .9), rumba(24.44, 27.26, .140, .090, 1.1), cinkot(24.46, .050, (1568, 2093, 2637, 3136, 4186))
    for i in range(14):
        lup(24.6 + .07 * i, .025, rng.uniform(500, 900), rng.uniform(1300, 2200))
    lup(26.30, .16, 260, 900), kocka(26.46, (620, 900, 760), .24, .11)
    # my na to máme zvoneček: ticho a jeden zvonek
    for i, t in enumerate(np.arange(28.06, 28.70, .149)):
        add(efekty, t, skrinka(nota(98 if i % 2 else 96), .9), .060)
    svist(28.44, .34, .035, 1200, 5000), dopad(28.80, .11, 160, .12), cinkot(28.82, .045, (2093, 2637, 3136))
    # 8: smrk, stromek ze skříně, palma
    cislo(29.04, 8), vitr(30.32, 33.0, .040)
    for i, t in enumerate((30.45, 31.10, 31.72, 32.40)):        # heš!
        latka(t, .34, .11, 300, 4200, 14), vrz(t + .04, .30, .045, 110, 170), dopad(t + .34, .12, 85, .16)
        add(hudba, t + .02, pizz(nota((36, 41, 43, 36)[i]), .9), .26), add(hudba, t + .02, housle(nota((48, 53, 55, 48)[i]), .42), .055)
    melodie(30.36, .27, VACLAV, .050, 0, "skrinka", 32.95)
    vrz(33.02, .30, .070, 210, 420), svist(33.38, .60, .05, 500, 2600), latka(33.40, .55, .05), kocka(33.36, (700, 880), .14, .06)
    svist(34.32, .24, .16, 250, 5000), dopad(34.40, .22, 95, .22), cinkot(34.44, .055, (2093, 2637, 3136, 4186, 5274)), uhoz(34.42, "Am", .10), kast(34.60, .07, 3), kytara(33.04, .16, [(64, 1), (65, 1), (68, 1), (65, 1), (64, 1), (65, 1), (68, 1), (71, 1)], .060, 34.3)
    more(35.0, 36.6, .065), kytara(35.02, .125, FALSETA, .075, 36.55), svist(35.10, .9, .05, 300, 2600), cinkot(35.98, .055, (1568, 2093, 2637, 3136, 4186)), kast(36.02, .07, 4), tlesk(36.3, .07)
    # 9: betlémy
    cislo(36.64, 9)
    melodie(37.98, .31, TN, .070, 12, "skrinka", 40.7), valcik(37.98, .31, (C, C, C), .040, 40.7), rolnicky(38.0, 40.7, .62, .018)
    for i, t in enumerate((39.30, 39.44, 39.58, 39.74)):
        lup(t, .07, 360 + 60 * i, 760 + 80 * i)
    bee(39.36, .085), bee(39.86, .060)
    more(40.76, 44.1, .040), kytara(40.80, .20, FALSETA, .075, 42.90), tlesk(41.7, .045), tlesk(42.3, .045)
    for t in np.arange(40.9, 42.3, .42):                        # mlýn vrže
        vrz(t, .12, .020, 260, 300)
    desky(42.96, .12, .07), lup(43.06, .10, 900, 1300), lup(43.44, .06, 700, 400), lup(43.54, .06, 400, 700), lup(43.80, .06, 700, 1100), prd(43.66, .16, .085)
    svist(44.13, .24, .18, 400, 6500), dopad(44.34, .34, 58, .45), bzz(44.52, .045)
    sbor(45.50, .74, .060), cinkot(45.55, .055, (2093, 2637, 3136, 4186, 5274)), kytara(45.28, .12, [(64, 1), (68, 1), (71, 1), (76, 3)], .070)
    rumba(46.26, 48.02, .110, .080, 1.)
    for t in (46.45, 46.75, 47.05, 47.33, 47.63):
        cvak(t, .06, 2300), lup(t, .05, 700, 1100)
    cinkot(48.02, .050, (2637, 3136, 4186)), dopad(48.04, .14, 90, .2)
    svist(48.94, .20, .07, 900, 4000), cvak(49.14, .16, 1500), dopad(49.30, .30, 60, .4), svist(49.18, .20, .12, 400, 6000), cinkot(49.42, .050, (3136, 4186)), cinkot(49.56, .040, (4186, 5274)), uhoz(49.32, "Am", .11, d=1.0), kast(49.62, .07, 3), rumba(49.60, 50.42, .130, .080, 1., False)
    # jedno máme stejné: skříňka i kytara hrají totéž
    melodie(50.50, .30, TN, .060, 12, "skrinka", 53.7), kytara(50.50, .30, TN, .070, 53.7), valcik(50.50, .30, (C, C, C, C), .030, 53.7)
    cara(52.02, 52.62, .034, True), cara(52.44, 53.06, .034), cinkot(53.04, .060, (1568, 2093, 2637, 3136, 4186)), sbor(52.95, .8, .045)
    for t in (53.10, 53.40):
        dopad(t, .20, 55, .22)
    # Veselé Vánoce a voda pro velbloudy
    lup(53.90, .12, 500, 1600), cinkot(53.92, .050), pokrik(53.88, .035, .7), melodie(53.90, .135, RB, .070, 0, "skrinka", 57.0), rumba(53.90, 57.0, .135, .050, .8, False), rolnicky(53.9, 57.0, .135, .022)
    lup(55.36, .11, 260, 760), lup(55.92, .12, 420, 1200), kopyta(56.16, 56.75, .19, .09), svist(56.18, .50, .07, 250, 2200), rev(56.62, .34, .10)
    lup(57.0, .24, 1200, 200), plesk(57.0, .20), mlask(57.10, .085, 2, .14), cinkot(57.04, .035)
    # Feliz Navidad
    dopad(57.40, .30, 62, .4), neon(57.44, .4, .055), neon(57.87, .5, .055), pokrik(57.42, .050, .9), rumba(57.40, 58.68, .130, .095, 1.2), rolnicky(57.4, 58.7, .13, .034), cinkot(57.52, .055, (1568, 2093, 2637, 3136, 4186)), cinkot(58.25, .050, (2093, 2637, 3136, 4186))
    for i in range(14):
        lup(57.44 + .08 * i, .028, rng.uniform(500, 900), rng.uniform(1300, 2200))
    # zhasne se… a poleno otevře oči
    x = cas(.5)
    add(efekty, 58.72, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 5)) / SR) * obal(.5, .01, .2), .11), cvak(58.70, .16, 700)
    lup(59.04, .10, 300, 800), vrz(59.22, .08, .04, 500, 800), lup(59.26, .10, 300, 800), vrz(59.70, .16, .035, 420, 300)
    for t, n in ((58.95, 40), (59.20, 47), (59.45, 43), (59.70, 47)):
        add(hudba, t, pizz(nota(n), .5), .12)


{"1": dil1, "2": dil2, "3": dil3}[DIL]()
efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
S = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
hudba *= np.clip((.10 / np.sqrt((S[SR:] - S[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5      # sóla i tutti na podobnou hlasitost (průměr přes 1 s); pod hlasem ji ztis stáhne

# úpravy vět (věta → filtr) a místa titulků, kde by zakryly vtip: (od, do, y); základ je y 1235
UPRAVY = {"1": {6: "aecho=0.9:0.85:110|230|360:0.45|0.3|0.18"}, "2": {}, "3": {}}[DIL]
TISE = {"1": (3, 4), "2": (12,), "3": ()}[DIL]                  # šeptané věty smějí být o kousek tišší
POLOHY = {"1": ((35.48, 38.78, 1030), (38.78, 40.72, 190), (47.66, 54.52, 1480), (54.52, 57.56, 740)),
          "2": ((8.90, 10.80, 850), (14.40, 16.36, 1440), (16.36, 17.75, 200), (19.36, 22.92, 1430), (23.98, 26.52, 1400), (26.52, 28.72, 1430), (31.64, 32.92, 1070), (34.05, 36.55, 170), (38.92, 46.90, 1430), (49.0, 52.5, 1480), (52.5, 54.4, 1430)),
          "3": ((0, 1.50, 1430), (3.95, 10.50, 1430), (11.90, 13.36, 1090), (14.50, 16.90, 1430), (16.90, 18.74, 1460), (18.74, 20.68, 1430), (22.62, 25.52, 1430), (33.0, 35.0, 1460), (37.85, 44.15, 170), (44.15, 45.26, 1400), (46.25, 48.34, 1430), (50.46, 53.75, 1430))}[DIL]


def hlasy():
    """Věty dílu s úpravami a posunutými titulky + zisky, které všechny srovnají na stejnou hlasitost."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    vety, slova, zisky = json.load(open(os.path.join(HERE, "kultura_hlas/slova.json")))[DIL], [], {}
    assert len(vety) == len(ZAC)
    for i, (v, z) in enumerate(zip(vety, ZAC)):
        zdroj, cil = os.path.join(HERE, f"kultura_hlas/{DIL}_L{i:02d}.mp3"), os.path.join(ven, f"L{i:02d}.mp3")
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", zdroj, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        zisky[i] = float(np.clip(.12 / efektivni(a), .5, 5)) * (.8 if i in TISE else 1)
        if i in UPRAVY:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", zdroj, "-af", UPRAVY[i], "-b:a", "192k", cil], check=True)
        else:
            shutil.copy(zdroj, cil)
        slova.append([[a_, b_, next((f"{{\\pos(540,{y})}}" for od, do, y in POLOHY if od <= z + a_ < do), "") + s] for a_, b_, s in v["slova"]])
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


if __name__ == "__main__":
    # 11 bloom: jen nejjasnější místa se rozostří a přičtou k obrazu
    zar = "split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=26,eq=saturation=1.3[c];[a][c]blend=all_mode=screen:all_opacity=0.42,format=gbrp"
    HL, ZI = hlasy()
    ven = sys.argv[3] if len(sys.argv) > 3 else f"kultura_dil{DIL}_FINAL.mp4"
    sloz(D, HL, ZAC, ven, ef=2.0, ztis=.80, zisky=ZI, filtr=zar, crf=20)
    nahled = os.path.join(HERE, f"kultura_NAHLED_dil{DIL}.jpg")
    if len(sys.argv) < 3 and os.path.exists(nahled):            # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, ven), nahled, os.path.join(D, ven.replace(".mp4", "_s_nahledem.mp4")), 60.03, 21)
