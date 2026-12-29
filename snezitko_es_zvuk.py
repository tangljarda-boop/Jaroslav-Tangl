"""Zvuk, titulky a složení filmu „Španělsko: závod s půlnocí“: python3 snezitko_es_zvuk.py [složka se snimky/]

Hudba: vlastní rumba nad andaluskou kadencí (Am–G–F–E), při „¡Olé!“ toreador a u kocoura habanera z Carmen (Bizet 1875), koto na konci zve do Japonska. Všechno hrají vlastní nástroje, efekty jsou spočítané.
"""
import os
import sys

import snezitko_es_cas as c
from snezitko_es_cas import E, KONEC, MESICE, S, T_DOPAD, UDER, Z, ZAC, slovo
from snezitko_zvuk import *            # noqa: F401,F403

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "spanelsko_out"))
AK = [(45, 52, 57, 60, 64), (43, 50, 55, 59, 62), (41, 48, 53, 57, 60), (40, 47, 52, 56, 59)]                  # Am G F E
NAPEV = [[(76, 1), (77, .5), (76, .5), (74, 1), (72, 1), (71, 1), (72, 1), (69, 2)], [(74, 1), (76, .5), (74, .5), (72, 1), (71, 1), (69, 1), (71, 1), (67, 2)],
         [(72, 1), (74, .5), (72, .5), (71, 1), (69, 1), (67, 1), (69, 1), (65, 2)], [(71, 1), (72, .5), (71, .5), (69, 1), (68, 1), (65, 1), (64, 3)]]
TOREADOR = [(72, 1), (74, .75), (72, .25), (69, 1), (69, 1), (67, .75), (69, .25), (70, .75), (69, .25), (69, 2)]
HAB = [(74, .5), (73, .5), (72, 1 / 3), (72, 1 / 3), (72, 1 / 3), (71, .5), (70, .5), (69, 1 / 3), (69, 1 / 3), (69, 1 / 3), (68, .5), (67, .5), (65, .25), (67, .25), (64, .25), (65, .25), (67, .5), (65, .5), (64, 1)]
posun = lambda r, o: [(n + o, d) for n, d in r]


def rumba(t0, az, gain, od=0, napev=None, vrstvy=3, doba=.1875, kast=0., o=0):
    """Tři vteřiny na akord: kytara, basa, tleskání; vrstvy 1–3, od = kterým akordem začít, napev = nástroj melodie."""
    ak = [tuple(n + o for n in AK[(od + i) % 4]) for i in range(4)]
    drnk(t0, az, doba, ak, gain, (1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1), 16, .4)
    for i, t in enumerate(np.arange(t0, az - .05, doba)):
        a, j = ak[i // 16 % 4], i % 16
        if j in (0, 6, 8, 14):
            add(hudba, t, pizz(nota(a[0] - (12 if a[0] > 43 else 0)), .5), gain * 3.2), buben(t, gain * 1.6, 54)
        if vrstvy > 1 and j in (4, 7, 12, 15):                   # palmas
            add(hudba, t, sum_(.06, 900, 5200) * np.exp(-cas(.06) * 60), gain * 1.1)
        if vrstvy > 2 and j % 2 == 0:
            sust(t, gain * .35)
        if kast and j in (0, 3, 4, 5, 8, 11, 12, 13, 14, 15):
            kastanety(t, kast * (1 if j % 4 == 0 else .6))
    if napev:
        t = t0
        for i in range(12):
            if t < az:
                noty(t, .375, posun(NAPEV[(od + i) % 4], o), gain * 1.5, napev, az)
            t += 3.


def kocour(t0, az, gain, doba=.36):
    """Arnyho motiv: líná habanera na basu a pizzicato."""
    t = t0
    while t < az - .05:
        for u, n in ((0, 38), (.75, 45), (1, 53), (1.5, 45)):
            if t + u * doba * 1.5 < az - .05:
                add(hudba, t + u * doba * 1.5, pizz(nota(n), .5), gain * (1.6 if u == 0 else 1.))
        t += 3 * doba
    noty(t0, doba * 1.5 / 1.5, [(n - 12, d * 1.5) for n, d in HAB], gain * .9, brnk, az)


def ctvrt(t, gain):
    """Čtvrťové zvony před půlnocí: dva údery."""
    uder(t, gain, 466, 1.4), uder(t + .27, gain, 349, 1.6)


KRYSA = lambda t, gain: add(efekty, t, sum_(.05, 1200, 6500) * np.exp(-cas(.05) * 70), gain)


def hryz(t, gain):
    """Celé náměstí zakousne kuličku."""
    for i in range(9):
        KRYSA(t + rng.uniform(0, .22), gain * rng.uniform(.3, 1))


def zvuky():
    a = {n: q[0] for n, q in Z.items()}
    b = {n: q[1] for n, q in Z.items()}
    add(efekty, 0, sum_(KONEC, 60, 300), .006)
    for t0, t1, g in ((a["b1"], b["b2"], .050), (a["b4"], 17.30, .040), (a["c1"], 26.45, .055), (a["c5"], 35.50, .050), (37.0, a["c10"], .055), (a["c10"], a["c11"], .045)):
        sum_davu(t0, t1, g)
    # A1: kulička u objektivu, dvanáct kuliček na ciferníku, stopky
    rana_orchestru(0, (45, 57, 64, 69), .055, .5), svist(.05, .50, .20, 300, 3600), bubinek(.30, .54, .030)
    for i in range(12):
        t = slovo(0, 1) + .02 + .098 * i
        lup(t, .15, nota(57 + i) * 1.5, nota(57 + i) * 3), kastanety(t, .035)
    rumba(1.72, 3.22, .040, 0, None, 1, kast=.03)
    t = slovo(0, 5) - .05
    cinkot(t, .06, (1760, 2217, 2637)), cvak(t, .18, 1300)
    for u in np.arange(2.02, 3.20, .1):
        cvak(u, .05, 2300)
    # A2: táta a celý hrozen
    noty(3.26, .16, [(64, 1), (65, 1), (68, 1), (71, 1), (72, 1.5)], .11, trubka, a["a3"]), tympan(3.26, .16)
    svist(3.92, .26, .22, 400, 4200), mlask(4.05, .22, 2, .06), latka(4.02, .16, .16, 400, 3600), dopad(4.16, .20, 130, .12)
    svist(4.20, .17, .20, 1500, 7500), lup(4.36, .24, 380, 1700), boing(4.37, .07, 210)
    # A3: sněžítko
    latka(4.52, .30, .10), svist(4.56, .34, .13), noty(4.60, .21, [(81, 1), (84, 1), (88, 1), (86, 1), (84, 1), (81, 1), (83, 1), (80, 1), (76, 2)], .10, hrac, a["a4"])
    for t in np.arange(5.34, 6.30, .083):
        add(efekty, t, sum_(.07, 3800, 11500) * np.exp(-cas(.07) * 45), .09), cinkot(t, .010, (rng.choice((2637, 3136, 3520, 4186)),))
    sbor(5.95, 1.55, .034, (45, 52, 57, 60, 64, 69, 72)), nahani(5.9, 1.46, .035, 160, 900)
    # A4: vtáhne je to dovnitř
    svist(a["a4"], 1.25, .15, 200, 2600), sklouz(a["a4"] + .02, 1.1, 1500, 240, .035, .05), cinkot(a["a4"], .03, (2093, 2637, 3136, 4186))
    for u in (7.86, 8.16, 8.44):
        lup(u, .11, 900, 260), svist(u - .12, .18, .06, 900, 5000)
    # B1: pád na náměstí, obří kocour
    sklouz(8.68, .32, 1300, 300, .055), svist(8.68, .34, .20, 300, 3000)
    for u in (9.02, 9.10, 9.15):
        dopad(u, .34, 82, .22), latka(u, .28, .16, 300, 4200)
    for n in (33, 40, 45, 48):
        x = cas(1.55)
        add(hudba, 9.10, sum(np.sin(2 * np.pi * nota(n) * h * x) / h for h in (1, 2, 3, 4)) * obal(1.55, .5, .3), .045)
    x = cas(1.5)                                               # obří předení
    add(efekty, 9.10, sum_(1.5, 40, 300) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 17 * x))) * obal(1.5, .2, .2), .13)
    # B2: fanfára, zlatá koule klesá a dopadne
    noty(a["b2"], .1875, [(64, 1), (69, 1), (72, 1), (76, 3), (74, 1), (76, 1), (77, 2), (76, 4)], .13, trubka, 13.4), rumba(a["b2"], 13.58, .040, 0, None, 3, kast=.035)
    sklouz(11.70, 1.68, 1500, 520, .030), dopad(13.40, .16, 150, .2), cinkot(13.40, .035)
    # B3: kocourova plechovka; zvenku je náměstí slyšet jen tence
    kocour(a["b3"], b["b3"], .100)
    for u in (13.75, 14.65, 15.55):
        cinkot(u, .012, (1865,)), cinkot(u + .27, .012, (1397,))
    dopad(13.94, .20, 190, .1), cvak(14.32, .24, 900), svist(14.34, .22, .20, 2500, 9000), vrz(14.38, .24, .10, 800, 1500)
    lup(15.02, .12, 500, 1300), mlask(15.48, .18, 2, .10)
    # B4: ještě ne!
    ctvrt(16.44, .10), ctvrt(17.02, .07)
    desky(16.50, .26, .20), plesk(16.70, .20)
    for u in (16.95, 17.22):
        dopad(u, .14, 62, .2)
    # dvanáct úderů: mimo náměstí zní jen jako cinknutí skleničky
    for i, t in enumerate(UDER):
        if i == 10:
            cinkot(t, .06, (880, 1047))
        else:
            uder(t, .23 if i else .28), hryz(t + .12, .05)
    # C1–C3: závod se rozjíždí
    rumba(UDER[0], 20.5, .034, 0, None, 1), rumba(20.5, 23.5, .036, 1, brnk, 2, kast=.03), rumba(23.5, 26.45, .036, 2, brnk, 3, kast=.03)
    lup(17.60, .18, 300, 800), mlask(17.70, .12, 1), lup(18.28, .14, 340, 900)
    add(efekty, 19.62, skrinka(3520, .6), .05)                   # mrknutí
    sklouz(20.56, .42, 500, 1500, .055), sklouz(20.98, .38, 1500, 560, .050), lup(21.37, .26, 300, 900), mlask(21.42, .16, 2, .09), pokrik(21.55, .028, .5), cinkot(22.30, .035, (2093, 2637, 3136, 4186))
    sklouz(23.56, .34, 480, 1350, .050), sklouz(23.90, .31, 1350, 640, .045), boing(24.22, .18, 260), sklouz(24.24, .27, 900, 520, .040), lup(24.52, .26, 300, 900), mlask(24.56, .14, 1)
    # C4: kyselý duben a oliva
    noty(26.86, .20, [(58, 1), (57, 1), (56, 1), (55, 2.4)], .15, trubka, 27.6), vrz(26.90, .45, .08, 260, 160)
    kocour(27.55, 29.45, .095), cvak(27.60, .16, 1100), cinkot(27.66, .04, (2349, 2960)), lup(27.86, .12, 420, 800)
    # C5: lásky čas – a hrozen místo pusy
    noty(29.5, .30, [(76, 2), (74, 1), (72, 1), (74, 1), (76, 1), (81, 1.2)], .080, smyc, 31.38), noty(29.5, .30, [(69, 2), (67, 1), (65, 1), (67, 1), (68, 1), (69, 1.2)], .055, smyc, 31.38)
    for i in range(12):
        lup(29.75 + .15 * i, .05, 700 + 40 * i, 1300 + 60 * i), lup(31.56 + .02 * i, .06, 1500, 600)
    desky(31.36, .16, .14), lup(31.55, .30, 240, 700), rumba(31.70, 32.5, .034, 0, None, 2)
    # C6: plná pusa a výstřel
    rumba(32.5, 34.55, .032, 1, brnk, 2)
    for i, u in enumerate(np.arange(32.70, 34.80, .30)):
        vrz(u, .24, .045 + .006 * i, 240 + 30 * i, 330 + 40 * i)
    lup(34.84, .34, 260, 1500), svist(34.84, .16, .20, 600, 5000), tuk(35.0, .11), cinkot(35.02, .03)
    # C7: s úderem spadnou kalhoty; hrobové ticho a kocour za sklem
    sklouz(35.52, .27, 1400, 260, .085), latka(35.50, .30, .22, 300, 3600), dopad(35.80, .22, 120, .16)
    for i in range(7):
        hlasek(35.86 + rng.uniform(0, .10), (300, 420, 380), .34, .020, (700, 1500), hr=9)      # dav zalapá po dechu
    for q in range(5):
        smich(37.30 + .06 * q, 38.24, .026)
    # C8: toreador
    noty(a["c8"], .33, TOREADOR, .120, trubka, 40.94), noty(a["c8"], .33, posun(TOREADOR, -12), .080, brnk, 40.94)
    for i, u in enumerate(np.arange(a["c8"], 40.90, .33)):
        add(hudba, u, pizz(nota((41, 48)[i % 2]), .4), .22), kastanety(u + .165, .05), kastanety(u + .25, .03)
    rana_orchestru(40.98, (41, 53, 60, 65, 69, 72), .070, .62), pokrik(41.02, .040, .6), svist(40.88, .28, .18), latka(41.0, .4, .16, 300, 3200)
    # C9: školní zvonek a holub
    zvonek(41.80, .055), zvonek(42.0, .040)
    noty(42.55, .34, [(69, 1), (68, 1), (67, 1), (64, 2)], .10, smyc, 44.4), noty(42.55, .34, [(53, 2), (52, 2), (45, 1)], .12, brnk, 44.4)
    hlasek(43.74, (330, 420, 340, 390, 300), .52, .055, (520, 1100), .5, 9), latka(43.42, .22, .08)
    # C10: kocour ťuká na sklo
    for u in (44.54, 44.84, 46.60, 46.90):
        tuk(u, .22), svist(u - .16, .15, .10, 120, 900)
    for u in (44.70, 46.75):
        for i in range(8):
            f = rng.uniform(420, 820)
            hlasek(u + rng.uniform(0, .12), (f * .9, f * 1.4, f), .40, .016, (1000, 2500), hr=9)
    bubinek(44.6, 47.45, .016, .09)
    for n in (33, 34, 40):
        x = cas(2.9)
        add(hudba, 44.55, sum(np.sin(2 * np.pi * nota(n) * h * x) / h for h in (1, 2, 3)) * obal(2.9, .1, .1), .05)
    # C11: strká, strká… a uvnitř se všechno sesype
    kocour(47.5, 48.84, .080)
    for u, d in ((47.55, .20), (48.0, .20), (48.45, .23)):
        vrz(u, d, .10, 420, 300), latka(u, d, .10, 200, 1600)
    dopad(48.86, .24, 50, .5), bubinek(48.86, 50.38, .040, .05), vrz(49.0, 1.2, .07, 130, 330)
    for i in range(12):
        f = rng.uniform(420, 820)
        hlasek(48.95 + rng.uniform(0, .9), (f * .9, f * 1.4, f), .5, .014, (1000, 2500), hr=9)
    for i in range(6):
        rana(49.1 + .2 * i, .05, 2400 + 260 * i)
    # C12: pád; uvnitř beztíže – jen harfa
    sklouz(50.44, .48, 1600, 420, .060), svist(50.44, .5, .16, 300, 2600)
    for i, n in enumerate((69, 72, 76, 81, 84, 88, 93, 88, 84, 81)):
        add(hudba, 50.94 + .13 * i, skrinka(nota(n), 1.6), .10)
    sbor(50.92, 1.7, .030, (45, 52, 57, 60, 64, 69, 72)), lup(52.31, .28, 300, 900), nahani(52.05, .57, .05, 300, 2400)
    # D1: gauč, konfety, ohňostroj
    dopad(52.72, .40, 74, .35), dopad(52.82, .30, 96, .25), dopad(52.86, .22, 60, .3), vrz(52.74, .22, .10, 190, 320), frkacka(52.80, .45, .07), dopad(53.05, .18, 170, .12), cinkot(53.05, .05, (2637, 3136, 3951))
    rumba(52.88, 55.74, .036, 0, trubka, 3, kast=.035, o=0)
    for i in range(15):
        t = 52.9 + .47 * i
        vybuch(t, .10 if t < 57.4 else .055, True, 5)
    # D2: a kolik vy?
    for i, n in enumerate((57, 60, 64, 63)):
        add(hudba, 55.80 + .19 * i, pizz(nota(n), .5), .22)
    for u in np.arange(56.6, 57.36, .19):
        cvak(u, .05, 1900)
    lup(56.97, .16, 620, 1500), cinkot(57.0, .05)
    # D3: strčí do Japonska – koto
    for u, d in ((57.62, .23), (58.02, .20), (58.42, .30)):
        vrz(u, d, .09, 420, 300), latka(u, d, .09, 200, 1600)
    for i, n in enumerate((62, 63, 67, 69, 70, 74, 70, 69, 67, 63, 62)):
        add(hudba, 57.46 + .155 * i, struna(nota(n), 1.1), .20)
    sklouz(58.76, 1.15, 1300, 330, .055, .02), svist(58.78, 1.1, .10, 200, 1700), svist(58.70, .4, .12)
    nahani(59.0, .98, .05, 200, 1500)


# ============================================================================ titulky podle záběrů, měsíc a dvanáct kuliček
VYSKY = dict(a1=1330, a2=1400, a3=1430, a4=1430, b1=1420, b2=1420, b3=1480, b4=1400, c1=1440, c2=1440, c3=1440, c4=1440, c5=1440, c6=1440, c7=1440, c8=1440, c9=1330, c10=1440, c11=1440, c12=1440, d1=1440, d2=1440, d3=1440)
VELKA = {(0, 1): 130, (0, 5): 124, (0, 6): 124, (5, 0): 130, (11, 0): 124, (11, 1): 150, (12, 0): 160, (27, 0): 170, (34, 0): 140, (37, 5): 150}
VINO = "m 24 0 b 38 0 48 12 48 30 b 48 48 38 60 24 60 b 10 60 0 48 0 30 b 0 12 10 0 24 0"


def navic():
    """Název měsíce při každém úderu a řada kuliček, která se plní."""
    r = "".join(deska(a, b, 118, 178, 844, 232, pruhl=q) for a, b, q in ((17.2, Z["c7"][0], "58"), (Z["c7"][0], Z["c7"][1], "A8"), (Z["c7"][1], T_DOPAD, "58")))
    r += radek(14.86, 16.38, "ZKUSTE TO S NÁMI!", 214, 84, "FFD23F", nav=VSKOK) + radek(14.95, 16.38, "malým dětem kuličky rozpulte", 318, 50)
    x0, kr = 540 - (12 * 66 - 18) // 2, 66
    for i, t in enumerate(UDER):
        x = x0 + kr * i
        r += tvar(17.2, t, x, 330, VINO, "20301A", 4, "70")
        r += tvar(t, T_DOPAD, x, 330, VINO, "8FD13F", 5, "00", "\\t(0,90,\\fscx135\\fscy135)\\t(90,190,\\fscx100\\fscy100)") + tvar(t, T_DOPAD, x + 11, 342, "m 5 0 b 9 0 11 4 11 9 b 11 14 9 18 5 18 b 1 18 0 14 0 9 b 0 4 1 0 5 0", "F3FFD8", 0, "20", vrstva=3)
        r += radek(t, UDER[i + 1] if i < 11 else T_DOPAD, MESICE[i], 206, 104, "FFD23F", nav=VSKOK)
    r += radek(56.62, 57.40, "? / 12", 330, 150, "FFD23F", x=292, nav=VSKOK)
    return r


def pripravit():
    zvuky()
    vyrovnat(((S(0) - .02, E(3), .80), (35.9, 38.2, .5)))
    return hlasy(c, D, VYSKY, VELKA, {17: ZE_SKLA, 24: ZE_SKLA, 25: ZE_SKLA})


if __name__ == "__main__":
    HL, ZI = pripravit()
    slozit(D, HL, ZAC, ZI, navic(), "spanelsko")
