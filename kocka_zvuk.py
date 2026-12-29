"""Zvuk, titulky a složení filmu „Výchova kočky“: python3 kocka_zvuk.py [složka se snimky/] [výstup.mp4]

Arnyho motiv je Habanera z Carmen (Bizet 1875). Dál zazní Vilém Tell (Rossini 1829), svatební sbor z Lohengrina (Wagner 1850), Toccata d moll (Bach),
Novosvětská (Dvořák 1893), Na krásném modrém Dunaji (Strauss 1866), Ranní nálada a Král hor (Grieg 1875) a Pomp and Circumstance (Elgar 1901).
Všechno volná díla zahraná vlastními nástroji; efekty jsou spočítané. Časy drží kocka_cas.py, takže nový hlas posune i zvuky.
"""
import json
import os
import subprocess
import sys

from kocka_cas import CINK, D1, DEL, DING, E, HLASY, KONEC, S, SHOZ, SLOVA, T_FIN, T_KR, T_NE, T_SV, T_ZA, VETY, ZABERY, ZAC, slovo
from zvuk_jadro import (GR, SR, add, akord, boing, bubinek, cas, chor, cinkot, cvak, desky, dopad, efektivni, efekty, hlasek, housle, hudba, kocka, latka, lup, mlask, nahani, nota, np, obal,
                        obrazek_na_zacatek, pizz, rana, rng, sbor, skrinka, sklouz, sloz, struna, sum_, svist, tikani, tympan, vrz, zest)

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "kocka_out"))
T3 = 1 / 3
HAB = [(74, .5), (73, .5), (72, T3), (72, T3), (72, T3), (71, .5), (70, .5), (69, T3), (69, T3), (69, T3), (68, .5), (67, .5), (65, .25), (67, .25), (64, .25), (65, .25), (67, .5), (65, .5), (64, 1),
       (74, .5), (73, .5), (72, T3), (72, T3), (72, T3), (71, .5), (70, .5), (69, T3), (69, T3), (69, T3), (67, .5), (65, .5), (64, .25), (65, .25), (62, .25), (64, .25), (65, .5), (64, .5), (62, 1)]
RANO = [(83, 1), (80, 1), (78, 1), (76, 1), (78, 1), (80, 1), (83, 1), (80, 1), (78, 1), (76, 1), (78, .5), (80, .5), (78, .5), (80, .5), (83, 1), (80, 1), (83, 1), (85, 1), (80, 1), (85, 1), (83, 1), (80, 1), (78, 1), (76, 1)]
KRAL = [(47, 1), (49, 1), (50, 1), (52, 1), (54, 1), (50, 1), (54, 2), (53, 1), (49, 1), (53, 2), (52, 1), (48, 1), (52, 2), (47, 1), (49, 1), (50, 1), (52, 1), (54, 1), (50, 1), (54, 1), (59, 1), (57, 1), (54, 1), (50, 1), (54, 1), (57, 4)]
TELL = [(67, 1), (67, 1), (67, 2), (67, 1), (67, 1), (67, 2), (67, 1), (67, 1), (72, 2), (74, 2), (76, 2)]
POMP = [(72, 2), (71, .5), (72, .5), (74, 1), (69, 2), (67, 2), (65, 2), (64, .5), (65, .5), (67, 1), (62, 2)]


# ---------------------------------------------------------------------------- nástroje a efekty jen pro tenhle film
def varhany(f, d):
    x = cas(d)
    return sum(a * np.sin(2 * np.pi * f * h * x * (1 + .0006 * i)) for i, (h, a) in enumerate(((.5, .5), (1, 1), (2, .8), (3, .3), (4, .5), (6, .2), (8, .25)))) * obal(d, .012, min(.12, d * .4)) * .4


def kastanety(t, gain):
    x = cas(.05)
    add(efekty, t, (np.sin(2 * np.pi * 2300 * x) + .7 * np.sin(2 * np.pi * 3450 * x) + .3 * sum_(.05, 1500, 6000)) * np.exp(-x * 130), gain)


def strepy(t, gain, hloubka=1.):
    """Sklo o dlažbu: rána, roztříštění a dozvuk poskakujících střepů."""
    add(efekty, t, sum_(.5, 1800, 13000) * np.exp(-cas(.5) * 17), gain), dopad(t, gain * .7, 150 * hloubka, .1)
    for i in range(22):
        u, f = rng.uniform(0, .10) if i < 12 else rng.uniform(.10, .55), rng.uniform(2300, 8200) * hloubka
        x = cas(.28)
        add(efekty, t + u, np.sin(2 * np.pi * f * x) * np.exp(-x * rng.uniform(16, 42)), gain * rng.uniform(.12, .38))


def trhani(t, d, gain):
    """Párání látky: šum rozsekaný nitkami, čím dál rychleji."""
    x = cas(d)
    ph = np.cumsum(70 + 90 * x / d + 25 * np.sin(x * 60)) / SR
    add(efekty, t, sum_(d, 900, 8500) * (.25 + .75 * np.exp(-(ph % 1) * 7)) * obal(d, .02, .04), gain)


def predeni(t0, t1, gain):
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 60, 420) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * x))) * (.55 + .45 * np.sin(2 * np.pi * .8 * x)) * obal(d, .12, .08), gain)


def voda(t0, t1, gain):
    d = t1 - t0
    add(efekty, t0, sum_(d, 700, 7500) * (.8 + .2 * np.sin(cas(d) * 31)) * obal(d, .08, .08), gain * .55)
    for t in np.arange(t0, t1 - .05, .045):
        f = rng.uniform(500, 1500)
        lup(t + rng.uniform(0, .03), gain * rng.uniform(.10, .45), f, f * 1.7)


def zvonek(t, gain):
    x = cas(1.5)
    add(efekty, t, sum(a * np.sin(2 * np.pi * 2350 * h * x) * np.exp(-x * r) for h, a, r in ((1, 1, 3.2), (2.01, .5, 5), (2.76, .35, 8), (5.4, .2, 16))), gain), cvak(t, gain * .7, 1800)


def smich(t0, t1, gain):
    """Kubmodovo hihňání: krátká „ha“ ve třech dávkách."""
    t = t0
    while t < t1 - .10:
        for i in range(5):
            if t < t1 - .10:
                f = rng.uniform(470, 560) * (1 - .04 * i)
                hlasek(t, (f * .85, f * 1.12, f * .9), .10, gain * (1 - .12 * i), (1150, 2800), hr=10)
            t += .152
        t += .20


def beh(t0, t1, krok, gain, f=120):
    for i, t in enumerate(np.arange(t0, t1, krok)):
        dopad(t, gain * (1 if i % 2 == 0 else .7), f, .07)


def krup(t, gain):
    for i in range(4):
        add(efekty, t + .075 * i, sum_(.045, 1200, 6500) * np.exp(-cas(.045) * 70), gain * rng.uniform(.6, 1))


# ---------------------------------------------------------------------------- hudba
def noty(t, doba, rada, gain, hraj, az):
    """Melodie [(tón, doby)…] nástrojem hraj(kmitočet, délka) až do času az."""
    for n, d in rada:
        if t >= az - .05:
            return
        if t >= 0:
            add(hudba, t, hraj(nota(n), min(d * doba, az - t)), gain)
        t += d * doba


def ostinato(t, doba, gain, az, posun=0, kast=0.):
    """Bas habanery: dlouhá – krátká – dva stejné; kast = hlasitost kastanět."""
    i = 0
    while t < az - .05:
        for u, n in ((0, 50), (.75, 57), (1, 65 if i % 2 == 0 else 62), (1.5, 57)):
            if t + u * doba < az - .05:
                add(hudba, t + u * doba, pizz(nota(n + posun), .5), gain * (1.4 if u == 0 else .9))
        if kast:
            for u in (0, .75, 1, 1.17, 1.34, 1.5):
                if t + u * doba < az - .05:
                    kastanety(t + u * doba, kast * (1 if u in (0, 1, 1.5) else .6))
        t, i = t + 2 * doba, i + 1


brnk = lambda f, d: pizz(f, .45) * 1.6
hrac = lambda f, d: skrinka(f, 1.5)
smyc = lambda f, d: housle(f, d * 1.06) * 1.5
SMAZ = lambda f, d: housle(f, max(.09, d)) + .8 * housle(f / 2, max(.09, d))


def habanera(t, doba, gain, az, hraj=brnk, od=0, posun=0, kast=0.):
    ostinato(t, doba, gain, az, posun if posun > -12 else 0, kast), noty(t, doba, [(n + posun, d) for n, d in HAB[od:]], gain * .9, hraj, az)


def rana_orchestru(t, tony, gain, d=.55):
    for n in tony:
        add(hudba, t, zest(nota(n), d), gain)
    tympan(t, gain * 4, nota(tony[0]))


def zvuky():
    add(efekty, 0, sum_(KONEC, 60, 300), .008), tikani(S(8) + 1.9, S(9), .030), tikani(S(16), S(17), .030)      # tichý byt, ať mezi vtipy není hluché ticho
    # A1: sklenička za skleničkou, pod tím Arnyho motiv
    habanera(.10, .40, .115, S(1) - .02)
    for c, h in ((.30, 1.), (1.41, 1.12), (2.45, .62)):
        strepy(c, .34, h)
    vrz(.74, .22, .05, 900, 1300), sklouz(.98, .42, 1500, 620, .040), vrz(1.72, .28, .05, 700, 1050), sklouz(2.02, .42, 1300, 480, .045)
    rana(2.45, .10, 1500), latka(2.49, .24, .10, 500, 4500)
    # A2: aport – hod, nic, a cval Viléma Tella
    a = S(1)
    svist(a + .02, .30, .22, 400, 3600), dopad(a + .66, .16, 210, .09), dopad(a + .80, .08, 230, .07)
    cvak(a + .70, .06, 1700), cvak(a + .86, .06, 1400)
    noty(a + .94, .072, TELL + TELL, .10, lambda f, d: zest(f, max(.07, d * .9)), S(2) - .30), beh(a + 1.05, a + 1.55, .085, .20, 95), beh(a + 1.72, a + 2.06, .085, .20, 95), svist(a + 1.66, .30, .12, 300, 2600)
    latka(a + 2.04, .30, .10, 300, 3000), dopad(a + 2.33, .14, 92, .14)      # psí poklona
    for t in np.arange(a + 2.46, S(2) - .12, np.pi / 11):     # „hodný“ – poplácání po hlavě
        dopad(t, .15, 165, .08), latka(t, .07, .06)
    for t in np.arange(a + 2.10, S(2) - .18, .20):              # psí funění
        add(efekty, t, sum_(.11, 700, 3200) * obal(.11, .03, .06), .09)
    smich(a + .02, a + .80, .050), smich(a + 1.55, S(2) - .10, .050)
    # A3: No dovol?!
    boing(S(2) - .08, .16, 150), latka(S(2) - .06, .16, .09), cinkot(S(2) - .02, .020, (3136, 3951)), latka(S(2) + .10, .10, .05)
    for t, n in ((E(2) - .02, 50), (E(2) + .16, 45)):
        add(hudba, t, pizz(nota(n), .6), .20)
    # B1: závěs se páře
    habanera(S(3) - .04, .43, .085, S(4) + .40, od=19)
    for u, d in ((.45, .19), (.95, .22), (1.55, .27), (2.20, max(.3, DEL[3] - 2.25))):
        trhani(S(3) + u, d, .20), latka(S(3) + u, d, .05)
    # B2: garnýž dolů a svatební závoj
    g = S(4) + .42
    vrz(g - .30, .28, .09, 190, 420), kocka(g + .02, (620, 900, 780), .32, .09), sklouz(g + .02, .48, 1600, 420, .055)
    dopad(g + .52, .46, 72, .35), cinkot(g + .53, .09, (1175, 1760, 2350), .015), rana(g + .53, .13, 1300), latka(g + .54, .5, .15, 300, 4200), dopad(g + .72, .16, 90, .2), cinkot(g + .73, .030, (1397, 2093), .02)
    lup(g + .64, .16, 380, 1150), latka(g + .66, .30, .10, 1500, 8000)
    for n, u, d in ((67, 0, .30), (72, .30, .23), (72, .53, .09), (72, .62, .62)):
        for o, q in ((0, 1), (-5 if n == 72 else -3, .6), (-12, .6)):
            add(hudba, g + .72 + u, varhany(nota(n + o), d), .085 * q)
        add(hudba, g + .72 + u, skrinka(nota(n + 12), 1.2), .05)
    # C1: chodba, příšera a Toccata
    c = S(5) - .06
    for k_, (n, u, d) in enumerate(((81, 0, .09), (79, .09, .09), (81, .18, .66), (79, .92, .08), (77, 1.0, .08), (76, 1.08, .08), (74, 1.16, .08), (73, 1.24, .26), (74, 1.50, .62))):
        for o in (0, -12, -24):
            if c + u < T_SV - .05:
                add(hudba, c + u, varhany(nota(n + o), min(d, T_SV - c - u)), .075)
    add(efekty, c, sum_(T_SV - c, 70, 380) * obal(T_SV - c, .1, .05), .07)
    beh(c + .06, c + .68, .155, .34, 46), cvak(c + 1.03, .10, 900), cvak(c + 1.20, .10, 1000)
    x = cas(.75)
    add(efekty, c + 1.20, sum_(.75, 2600, 9500) * np.minimum(1, x / .06) * np.exp(-x * 2.2), .16), kocka(c + 1.22, (420, 520, 470, 380), .62, .10, .9)
    # C2: světlo, svatozář, hlazení – a za zády rohy
    zlo = E(5) - .22
    cvak(T_SV, .20, 1300), sbor(T_SV + .02, max(.9, zlo - T_SV), .042, (50, 57, 62, 66, 69, 74, 78)), cinkot(T_SV + .06, .035, (2349, 2960, 3520)), predeni(T_SV + .12, zlo, .20)
    for t in np.arange(T_SV + .15, zlo - .1, .42):
        latka(t, .22, .040, 700, 4200, 3)
    rana_orchestru(zlo, (38, 44, 50), .10, max(.22, S(6) - .04 - zlo)), svist(zlo - .05, .30, .12, 200, 1500)
    # C3: Bestii?
    lup(S(6) + .34, .07, 700, 480), lup(S(6) + .48, .07, 480, 380)
    for t, n in ((E(6) + .02, 53), (E(6) + .14, 52)):
        add(hudba, t, pizz(nota(n), .5), .17)
    # D1: lednice, krabice, Jarmodova hlava
    for i, (t, ak) in enumerate(zip(D1, ((62, 66, 69), (64, 67, 71), (66, 69, 74)))):
        lup(t + .02, .20, 420 + 80 * i, 1200 + 150 * i), latka(t + .02, .14, .09)
        for j, n in enumerate(ak):
            add(hudba, t + .04 + .05 * j, pizz(nota(n), .5), .15), add(hudba, t + .04 + .05 * j, skrinka(nota(n + 12), 1.), .04)
        add(hudba, t + .04, pizz(nota(ak[0] - 24), .6), .19)
    predeni(D1[0] + .15, D1[1], .14), boing(D1[1] + .05, .10, 170), latka(D1[1] + .10, .34, .09, 300, 3200, 7), rana(D1[2] + .06, .04, 2600)
    add(efekty, D1[2] + .32, sum_(.30, 900, 5200) * (cas(.30) / .30) ** 1.5 * (.6 + .4 * np.sin(cas(.30) * 190)), .12)
    # D2: seznam pravidel se odvíjí
    r = S(8)
    bubinek(r + .10, r + 1.60, .055, .052), latka(r + .10, 1.52, .13, 1300, 8500, 13), sklouz(r + .12, 1.46, 880, 260, .030)
    for u, n, d in ((.12, 60, .10), (.24, 60, .10), (.36, 60, .10), (.48, 65, .55)):
        for o in (0, 4, 7):
            add(hudba, r + u, zest(nota(n + o), d), .034)
    dopad(r + 1.62, .24, 120, .15), latka(r + 1.62, .30, .13, 900, 6500, 6), lup(r + 1.80, .08, 520, 800), lup(r + 2.18, .06, 800, 560)
    ostinato(r + 1.95, .36, .070, S(9) - .10)
    # D3: Jaká pravidla?
    latka(S(9) - .06, .45, .12, 1600, 9000, 9), latka(S(9) + .5, .5, .04, 2000, 9000, 7), mlask(E(9) + .02, .10, 2, .15)
    noty(S(9) + .05, .30, [(62, .75), (69, .25), (65, .5), (69, .5), (62, 1)], .12, brnk, S(10) - .06)
    # E1: ocas pluje za dózami – začátek finále Novosvětské
    t, krok, i = S(10) - .04, .40, 0
    while t < T_NE - .03:
        q = max(0, t - S(10)) / (T_NE - S(10))
        for o in (0, -12, 12):
            add(hudba, t, SMAZ(nota(47 + i % 2 + o), min(krok * .92, T_NE - t)), (.05 + .13 * q ** 1.5) * (.6 if o else 1))
        t, i, krok = t + krok, i + 1, max(.065, krok * .84)
    svist(S(10) + .1, 1.2, .035, 200, 900)
    # E2, E3: NE! – a na sporáku Carmen s květinou v zubech
    n = slovo(10, 5)
    rana_orchestru(n, (40, 52, 59, 64, 67), .075, .42), dopad(n, .30, 60, .3), svist(T_NE - .04, .20, .10)
    habanera(n + .46, .42, .125, S(12) - .07, smyc, kast=.075)
    for i in range(4):                                          # kytara
        for j, q in enumerate((57, 62, 65)):
            if n + .46 + .84 * i + .42 < S(12) - .2:
                add(hudba, n + .46 + .84 * i + .42 + .012 * j, struna(nota(q), .35), .045)
    predeni(E(10) + .05, S(12) - .10, .16)
    # F1: Arny jako hlavní chod, k tomu valčík
    f = S(12) - .05
    for j, q in ((0, 62), (1, 62), (2, 66), (3, 69), (4, 69)):
        add(hudba, f + .155 * j, pizz(nota(q), .4), .17), add(hudba, f + .155 * j, skrinka(nota(q + 12), 1.), .04)
    for j in (6, 7):
        for q in (78, 81):
            add(hudba, f + .155 * j, pizz(nota(q), .3), .12), add(hudba, f + .155 * j, skrinka(nota(q), .8), .03)
    cinkot(f + .30, .030, (3520, 4186), .09), lup(S(12) + .80, .06, 900, 600)
    # F2: krádež století
    v = T_KR
    for i in range(6):
        add(hudba, v - .50 + .085 * i, pizz(nota(50 + i), .22), .11 + .012 * i)
    sklouz(v - .46, .42, 300, 760, .030), lup(v - .01, .16, 900, 380), mlask(v + .01, .12, 1), svist(v + .06, .36, .20, 500, 3200), sklouz(v + .06, .32, 1100, 260, .045)
    rana(v + .66, .26, 3300), rana(v + .68, .10, 4700), cinkot(v + .67, .05, (3136, 4699), .02), smich(v + .12, v + .62, .045)
    add(hudba, v + .88, pizz(nota(47), .5), .20), add(hudba, v + 1.02, pizz(nota(46), .7), .20), boing(v + 1.14, .07, 210)
    # F3: Nikdy.
    dopad(S(14) - .06, .24, 100, .16), svist(S(14) - .14, .18, .14), mlask(E(14) + .04, .12, 2, .14), add(hudba, S(14) + .02, pizz(nota(38), .8), .22)
    # G1: ranní zalévání pahýlů
    noty(S(15) - .04, .152, RANO, .070, hrac, T_ZA - .03), noty(S(15) - .04, .152, [(n - 12, d) for n, d in RANO], .045, smyc, T_ZA - .03)
    for i, ak in enumerate(((40, 59, 64), (40, 59, 64), (45, 57, 61))):
        if S(15) + .912 * i < T_ZA - .1:
            for q in ak:
                add(hudba, S(15) - .04 + .912 * i, struna(nota(q), .9), .035)
    voda(S(15) - .05, T_ZA, .14)
    # G2: zakázané území
    n = slovo(15, 6)
    desky(T_ZA - .04, .26, .13), voda(T_ZA + .05, S(16) - .08, .24), kocka(T_ZA + .12, (760, 1050, 820), .24, .09), latka(T_ZA + .12, .2, .06)
    svist(slovo(15, 5), .15, .08, 700, 3500), svist(slovo(15, 5) + .22, .15, .08, 700, 3500)
    rana_orchestru(n, (36, 43, 48, 51), .080, .40), dopad(n, .26, 62, .3)
    # G3: Jaké rostliny?
    for t in np.arange(S(16) - .02, S(17) - .10, .50):
        lup(t, .13, 820, 1650), lup(t + .10, .05, 1200, 2100)
    latka(S(16) - .06, .18, .07), krup(E(16) + .03, .13), noty(S(16) + .10, .30, [(62, .75), (69, .25), (65, .5), (62, .5)], .11, brnk, S(17) - .1)
    # H1: kdo cvičí koho
    ostinato(S(17) - .04, .40, .075, S(18) - .08), noty(S(17) - .04, .40, [(q + 12, d) for q, d in HAB], .030, hrac, S(18) - .08)
    for a in DING:
        zvonek(a, .20), latka(a + .10, .26, .035), lup(a + .13, .05, 600, 900), krup(a + .54, .12)
    # H2: jak to máte doma vy
    akord(S(18), (62, 66, 69), .045, DEL[18]), add(hudba, S(18), pizz(nota(38), 1.), .16), add(hudba, S(18) + 1.0, pizz(nota(45), .8), .12)
    t = slovo(18, 7) - .28
    sklouz(t, .22, 420, 760, .040), lup(t + .24, .10, 520, 980), predeni(S(18) + .1, S(19) - .1, .11)
    # I1: běh kolem dokola – Král hor zrychluje
    t, doba = S(19) - .04, .118
    for q, d in KRAL + KRAL:
        if t < S(20) - .10:
            add(hudba, t, pizz(nota(q), .35), .21), add(hudba, t, pizz(nota(q + 12), .30), .11), add(hudba, t, SMAZ(nota(q), max(.07, d * doba * .7)), .035)
            t, doba = t + d * doba, max(.058, doba * .972)
    beh(S(19), S(20) - .08, .097, .085, 185)
    for i in range(3):
        svist(S(19) + .30 + .77 * i, .42, .085, 350, 2600)
    # I2: nit přes nos a pomalé prozření
    a, T1 = S(20), slovo(20, 4)
    sklouz(a + .10, .45, 1500, 480, .045), lup(a + .55, .14, 300, 760), latka(a + .55, .14, .06), lup(a + .66, .05, 420, 640)
    for i, t in enumerate(np.arange(a + .95, S(21) - .15, .62)):
        dopad(t, .20, 52, .22), dopad(t + .17, .13, 48, .22)
    for o in (0, 7):
        add(hudba, a + .70, housle(nota(38 + o), S(21) - a - .75), .055)
    for i, q in enumerate((65, 64, 63, 62, 61)):
        if T1 + .12 + .33 * i < S(21) - .15:
            add(hudba, T1 + .12 + .33 * i, pizz(nota(q), .6), .13)
    nahani(E(20) - .75, .70, .045, 200, 620)
    # I3: král Arny
    a, t0 = S(21), S(21) + 1.68
    for i in range(9):
        tympan(a + .72 + .95 * (i / 9) ** .8, .05 + .014 * i, 65.4)
    nahani(a + .75, .92, .050, 160, 900), svist(a + .80, .95, .12, 200, 2200)
    for o, q in ((0, 1), (-5, .7), (-12, .8), (-8, .6)):        # fanfára do odhalení
        for n, u, d in ((67, -.30, .10), (67, -.20, .10), (67, -.10, .10), (72, 0, .42)):
            add(hudba, t0 + u, zest(nota(n + o), d), .042 * q)
    cinkot(t0, .055, (2093, 2637, 3136, 4186)), chor(t0, 1.6, .022, (60, 64, 67, 72)), tympan(t0, .24, 65.4)
    for o, q in ((0, 1), (-12, .8), (-8, .45), (12, .2)):
        noty(t0 + .42, .27, [(n + o, d) for n, d in POMP], .036 * q, zest, S(22) - .60)
    for i, t in enumerate(slovo(21, j) - .04 for j in (5, 6)):  # škub za nit – a tři hlavy kývnou
        vrz(t, .16, .10, 260, 420)
        for j in range(3):
            lup(t + .13 + .045 * j, .11, 520 - 90 * j, 300 - 40 * j)
    t = slovo(21, 7) - .10
    svist(t, .22, .17, 400, 3800), zvonek(t + .20, .035)
    # I4: No konečně…
    predeni(S(22) - .55, T_FIN + .20, .26), latka(S(22) - .10, .22, .10, 700, 5200), dopad(S(22) + .13, .12, 130, .1)
    for u, q in ((-.62, 50), (-.42, 45)):
        add(hudba, S(22) + u, pizz(nota(q), .6), .17)
    # I5: cink, pamlsek – a poslední sklenička
    ostinato(CINK + .62, .40, .115, KONEC), zvonek(CINK, .24), svist(CINK + .10, .20, .09), sklouz(CINK + .30, .28, 520, 1250, .035), lup(CINK + .60, .13, 760, 360), krup(CINK + .64, .13)
    smich(CINK + .25, SHOZ - .55, .040), vrz(SHOZ - .42, .14, .06, 760, 980), vrz(SHOZ - .22, .22, .075, 800, 1250), sklouz(SHOZ, .20, 1650, 1080, .045)


# ---------------------------------------------------------------------------- titulky: kde nepřekážejí vtipu, Arny mluví zlatě, zákazy křičí
VYSKY = dict(a1=1330, a2=1530, a3=1490, b1=1440, b2=1450, c1=1505, c2=1440, c3=1450, d1a=1450, d1b=1530, d1c=1545, d2=1450, d3=1450, e1=1440, e2=1440, e3=1470, f1=1580, f2=1470, f3=1490, g1=1450, g2=1470, g3=1470,
             h1=1550, h2=1150, i1=1560, i2=1430, i3=1600, i4=1590, i5=1660)        # co nejvýš: spodek telefonu zakrývá popisek YouTube
ZLATA = "\\c&H45C3FF&"
ZVETSI = {(10, 5): "\\fs190\\c&H2B2BE6&", (15, 4): "\\c&H2B2BE6&", (15, 5): "\\c&H2B2BE6&", (15, 6): "\\fs130\\c&H2B2BE6&"}
FILTR = ("split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.74/0 1/1',gblur=sigma=6.5,eq=saturation=1.3,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.36,"
         "curves=all='0/0 0.2/0.168 0.5/0.495 0.8/0.82 1/1',eq=saturation=1.08,format=gbrp,vignette=angle=0.34")


def hlasy():
    """Zisky, které srovnají všechny věty na stejnou hlasitost, a titulky s místem podle záběru."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    slova, zisky = [], {}
    for i, (v, z) in enumerate(zip(SLOVA, ZAC)):
        zdroj = os.path.join(HLASY, f"L{i:02d}.mp3")
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", zdroj, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        zisky[i] = float(np.clip(.12 / efektivni(a), .5, 6))
        cil = os.path.join(ven, f"L{i:02d}.mp3")
        if os.path.lexists(cil):
            os.remove(cil)
        os.symlink(zdroj, cil)
        radek_ = []
        for j, (a_, b_, s) in enumerate(v["slova"]):
            y = next(VYSKY[n] for n, od, do in ZABERY if od <= z + a_ < do)
            radek_.append([a_, b_, f"{{\\pos(540,{y}){ZVETSI.get((i, j)) or ZLATA * (VETY[i][0] == "A")}}}{s}"])
        slova.append(radek_)
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


def vyrovnat():
    """Měkký strop efektů a hudba na podobnou hlasitost po celou dobu, ať nic nepřebije hlas."""
    efekty[:] = np.tanh(efekty / .22) * .22
    q = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
    hudba[:] *= np.clip((.10 / np.sqrt((q[SR:] - q[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5
    hudba[:] *= np.interp(np.arange(len(hudba)) / SR, (S(2) - .3, S(2)), (.70, 1))        # úvodní dvě věty musí být slyšet nejvíc


if __name__ == "__main__":
    zvuky()
    vyrovnat()
    HL, ZI = hlasy()
    ven = sys.argv[2] if len(sys.argv) > 2 else "kocka_FINAL.mp4"
    sloz(D, HL, ZAC, ven, ef=1.6, ztis=.78, zisky=ZI, filtr=FILTR, crf=19)
    nahled = os.path.join(HERE, "kocka_NAHLED.jpg")
    if len(sys.argv) < 3 and os.path.exists(nahled):            # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, ven), nahled, os.path.join(D, "kocka_FINAL_s_nahledem.mp4"), 60.03, 20)
