"""Zvuk a složení videa „Bramborový salát“: python3 salat_zvuk.py [složka se snimky/] [výstup.mp4]"""
import ast
import os
import re
import sys

from zvuk_jadro import *          # noqa: F403
from zvuk_jadro import DUR, SR, add, cas, dopad, efekty, housle, hudba, kocka, latka, lup, nota, np, obal, obrazek_na_zacatek, pizz, rng, skrinka, sloz, sum_, svist, vrz      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "salat_out"))
scena = open(os.path.join(HERE, "salat_scena.py")).read()        # časy vět jsou jen na jednom místě
ZAC = ast.literal_eval(re.search(r"^ZAC = (\[.*?\])", scena, re.M).group(1))


# ---------------------------------------------------------------------------- hudba: lidové a volné koledy ve vlastní aranži
def melodie(t, doba, noty, gain, posun=0, nastroj="skrinka", az=99):
    """noty = [(tón nebo 0, počet dob)…]; od času az už nehraje."""
    for n, d in noty:
        if n and t < az:
            f = nota(n + posun)
            if nastroj == "pizz":
                add(hudba, t, pizz(f, .4), gain * 1.6)
            elif nastroj == "housle":
                add(hudba, t, housle(f, d * doba * 1.05), gain)
            else:
                add(hudba, t, skrinka(f, 1.9), gain), add(hudba, t, skrinka(2 * f, 1.1), gain * .25)
        t += d * doba


def doprovod(t, doba, akordy, gain, dob=4, az=99):
    """Basa na první dobu, akord na ostatní."""
    for bas, ak in akordy:
        for j in range(dob):
            if t + j * doba < az:
                for a in (ak if j else (bas,)):
                    add(hudba, t + j * doba, pizz(nota(a), .4 if j else .9), gain * (.45 if j else 1.6))
        t += dob * doba


C, F_, G, D7, AM = (48, (60, 64, 67)), (53, (60, 65, 69)), (43, (59, 62, 67)), (50, (60, 66, 69)), (45, (60, 64, 69))
TN = [(67, 1.5), (69, .5), (67, 1), (64, 3), (67, 1.5), (69, .5), (67, 1), (64, 3), (74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3)]      # „Tichá noc“ (Gruber 1818)
GR = [(64, 1), (71, 1), (71, 1), (69, 1), (67, 1), (66, 1), (64, 1), (62, 1), (64, 1), (66, 1), (67, 1), (69, 1), (71, 3)]                     # „God Rest Ye Merry“ (lidová): mollová, ideální na vloupačku
GR3 = [(71, 1), (72, 1), (69, 1), (71, 1), (72, 1), (74, 1), (76, 1), (71, 1), (69, 1), (67, 1), (64, 1), (66, 1), (67, 1), (69, 2)]
RB = [(76, 1), (76, 1), (76, 2), (76, 1), (76, 1), (76, 2), (76, 1), (79, 1), (72, 1.5), (74, .5), (76, 4),
      (77, 1), (77, 1), (77, 1.5), (77, .5), (77, 1), (76, 1), (76, 1), (76, .5), (76, .5), (76, 1), (74, 1), (74, 1), (76, 1), (74, 2), (79, 2)]
RB2 = RB[:-8] + [(79, 1), (79, 1), (77, 1), (74, 1), (72, 4)]                                                                                  # „Rolničky“ (Pierpont 1857)
WW = [(67, 1), (72, 1), (72, .5), (74, .5), (72, .5), (71, .5), (69, 1), (69, 1), (69, 1), (74, 1), (74, .5), (76, .5), (74, .5), (72, .5), (71, 1), (67, 1), (67, 1),
      (76, 1), (76, .5), (77, .5), (76, .5), (74, .5), (72, 1), (69, 1), (67, .5), (67, .5), (69, 1), (74, 1), (71, 1), (72, 2)]                # „We Wish You a Merry Christmas“ (lidová)


def zlodej(t, doba, noty, gain, az=99):
    """Plížení: krátké pizzicato, pod ním chodící basa v e moll."""
    melodie(t, doba, noty, gain, 0, "pizz", az)
    for i in range(int(sum(d for _, d in noty))):
        if t + i * doba < az:
            add(hudba, t + i * doba, pizz(nota((40, 47, 43, 47, 40, 47, 42, 46)[i % 8]), .5), gain * 1.3)


def zvon(t, gain, f=233):
    x = cas(3.2)
    add(hudba, t, sum(a * np.sin(2 * np.pi * f * h * x) * np.exp(-x * r) for h, a, r in ((.5, .6, .9), (1, 1, 1.1), (1.19, .6, 1.6), (1.5, .4, 2.0), (2, .5, 2.4), (2.74, .25, 3.5))) * np.minimum(1, x * 400), gain)


def nahani(t, d, gain, f0=180, f1=1500):                         # stoupající napětí
    x = cas(d)
    add(hudba, t, np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d)) / SR) * (x / d) ** 2, gain)


zlodej(.12, .19, GR[:8], .13, 1.60)
zvon(3.06, .16), zvon(4.45, .11), zvon(5.85, .08)
melodie(3.10, .30, TN, .11, 12)
for i, (bas, ak) in enumerate((C, C, C, C, G, G, C, C)):
    for j, n in enumerate((bas, ak[0], ak[1])):
        add(hudba, 3.10 + (3 * i + j) * .30, skrinka(nota(n), 1.6), .05)
    if i % 2 == 0:
        for n in ak[:2]:
            add(hudba, 3.10 + .9 * i, housle(nota(n), 1.8), .02)
zlodej(10.42, .262, GR[:8], .115, 12.54)
add(hudba, 13.0, pizz(nota(76), .5), .30), add(hudba, 13.0, pizz(nota(52), .8), .30)
zlodej(13.30, .30, GR[1:12] + [(71, 1)] + GR3[:4], .125, 17.80)
for i in range(17):                                             # u zámku: tikající bas a stoupající půltóny
    add(hudba, 18.98 + i * .175, pizz(nota(40 if i % 2 == 0 else 47), .3), .10 + .003 * i)
    if i % 4 == 2:
        add(hudba, 18.98 + i * .175, pizz(nota(64 + i // 2), .4), .12)
nahani(21.95, .95, .05)
for n in (48, 55, 60, 64, 67, 72, 76):                          # zlatá záře: sbor a harfa
    x = cas(1.9)
    add(hudba, 22.90, sum(np.sin(2 * np.pi * nota(n) * h * x * (1 + .0015 * q) + q) * a for h, a in ((1, 1), (2, .45), (3, .2)) for q in (-1, 0, 1)) * obal(1.9, .10, 1.2) * .3, .075)
for i, n in enumerate((60, 64, 67, 72, 76, 79, 84, 88, 91, 96)):
    add(hudba, 22.86 + i * .035, skrinka(nota(n), 1.4), .07)
melodie(23.95, .28, TN[:8], .055, 0, "housle", 27.2)            # láska k salátu
for i, (bas, ak) in enumerate((C, C, C, C)):
    for j, n in enumerate((bas, ak[1], ak[2])):
        if 23.95 + (3 * i + j) * .28 < 27.2:
            add(hudba, 23.95 + (3 * i + j) * .28, skrinka(nota(n), 1.2), .06)
melodie(27.34, .24, RB, .10, 0, "pizz", 33.40), doprovod(27.34, .24, [C] * 4 + [F_, C, D7, G], .11, 4, 33.40)      # cpe se čím dál rychleji
x = cas(3.6)
for f in (82.4, 87.3):                                          # přistižen: hluboký tón a ticho
    add(hudba, 33.50, np.sin(2 * np.pi * f * x) * obal(3.6, .02, 2.8), .07)
for t, n in ((36.35, 64), (36.62, 63), (37.5, 62), (38.62, 61), (38.92, 60)):
    add(hudba, t, pizz(nota(n), .4), .16)


def pisk(t, n, d, gain):                                        # pískání jako ve westernu, vlastní motiv
    x = cas(d)
    f = nota(n) * (1 + .010 * np.sin(2 * np.pi * 5.5 * x) * np.clip(x * 4 - .5, 0, 1)) * (1 - .06 * np.exp(-x * 40))
    add(hudba, t, (np.sin(2 * np.pi * np.cumsum(f) / SR) + .03 * sum_(d, 1500, 5000)) * obal(d, .03, .10), gain)


for t, n, d in ((39.24, 81, .34), (39.56, 88, .62), (40.24, 86, .28), (40.50, 84, .28), (40.76, 80, .38), (41.14, 81, .75)):
    pisk(t, n, d, .11)
for i in range(8):                                              # tlukot srdce zrychluje
    t = 39.24 + 3.0 * (i / 8) ** .9
    add(hudba, t, pizz(nota(33), .5), .24), add(hudba, t + .13, pizz(nota(33), .4), .15)
zvon(39.22, .07, 196)
for n in (48, 55, 60, 64, 67, 72):                              # vytasila lžíci: vítězný akord
    add(hudba, 42.56, pizz(nota(n), .9), .15), add(hudba, 42.56, housle(nota(n), 1.1), .022)
melodie(43.6, .26, [(79, 1), (76, 1), (72, 1), (67, 1)], .09, 0, "pizz")
melodie(44.95, .285, RB2, .065), doprovod(44.95, .285, [C, C, C, C, F_, C, G, C], .085)      # společná svačina
melodie(54.18, .20, WW, .10), melodie(54.18, .20, WW, .05, -12, "pizz")
doprovod(54.38, .20, [C, F_, D7, G, C, AM, G], .12, 3, 58.8)
for n in (48, 60, 64, 67, 72, 84):
    add(hudba, 58.45, pizz(nota(n), .5), .13)
for i, n in enumerate((64, 66, 67)):                            # Arnymod se vrací pro řízek
    add(hudba, 59.16 + i * .11, pizz(nota(n), .2), .20)
add(hudba, 59.63, pizz(nota(76), .3), .26), add(hudba, 59.63, pizz(nota(52), .3), .26)


# ---------------------------------------------------------------------------- efekty
def cinkot(t, gain, fs=(2093, 2637, 3136), krok=.05):
    for i, f in enumerate(fs):
        add(efekty, t + i * krok, skrinka(f, .7), gain)


def rana(t, gain, f=3100):                                      # lžíce o porcelán
    x = cas(.30)
    add(efekty, t, sum(np.sin(2 * np.pi * f * h * x) * a for h, a in ((1, 1), (1.47, .6), (2.31, .35))) * np.exp(-x * 26), gain)


def nabrat(t, gain):                                            # zanoření do salátu: mokré plesknutí a cinknutí
    add(efekty, t, sum_(.13, 250, 1900) * obal(.13, .02, .09), gain), rana(t + .04, gain * .35, 2500 + 500 * rng.random())


def mlask(t, gain, n=3, krok=.17):
    for i in range(n):
        add(efekty, t + i * krok, sum_(.07, 500, 2600) * obal(.07, .012, .05), gain), lup(t + i * krok + .05, gain * .5, 300, 620)


def dvirka(t, d, gain):                                         # guma lednice se odlepí, lahve ve dveřích cinknou
    add(efekty, t, sum_(.09, 120, 1400) * obal(.09, .008, .07), gain), svist(t + .03, d, gain * .5, 150, 1500)
    for i in range(4):
        rana(t + .08 + .06 * i, gain * .16, 2300 + 370 * i)


def bouch(t, gain):
    dopad(t, gain, 70, .3), add(efekty, t, sum_(.10, 200, 2400) * np.exp(-cas(.10) * 50), gain * .6)
    for i in range(4):
        rana(t + .02 + .035 * i, gain * .20, 2300 + 370 * i)


def hukot(t0, t1, gain):                                        # kompresor lednice
    x = cas(t1 - t0)
    add(efekty, t0, (sum(np.sin(2 * np.pi * f * x) / (i + 1) for i, f in enumerate((50, 100, 150, 200))) + .3 * sum_(t1 - t0, 80, 500)) * obal(t1 - t0, .08, .08), gain)


def snih(t, gain):
    add(efekty, t, sum_(.13, 900, 5200) * obal(.13, .02, .09) * (.4 + .6 * np.abs(np.sin(cas(.13) * 190))), gain)


def cvak(t, gain, f=1500):
    x = cas(.04)
    add(efekty, t, (np.sin(2 * np.pi * f * x) + sum_(.04, 1200, 7000)) * np.exp(-x * 150), gain)


# 1) zloděj u lednice
dvirka(0, .5, .20), hukot(0, 2.9, .030)
for i in range(4):
    svist(.42 + .24 * i, .2, .035, 700, 3200)
vrz(1.62, .42, .13, 300, 520), svist(1.60, .16, .10), dvirka(2.34, .5, .07), bouch(2.92, .34)
# 2) půlnoc: vítr, kroky ve sněhu, Arnymod vyskočí ze závěje, bublina
add(efekty, 2.98, sum_(7.35, 180, 900) * obal(7.35, .3, .3) * (.6 + .4 * np.sin(cas(7.35) * 1.7)), .022)
for i, t in enumerate(np.arange(5.25, 10.25, .27)):
    snih(t, .045 if i % 2 else .035)
for t in np.arange(6.45, 8.0, .20):
    snih(t, .022)
svist(8.06, .42, .16, 500, 5200), snih(8.12, .14), kocka(8.16, (520, 860, 980, 700), .32, .15), dopad(8.52, .16, 120, .14), snih(8.54, .12), latka(8.62, .35, .05, 1500, 7000)
for i, t in enumerate((9.12, 9.22, 9.30)):
    lup(t, .09, 300 + 130 * i, 620 + 200 * i)
cinkot(9.44, .028)
# 3) po špičkách, za stolem převlek
hukot(10.3, 22.4, .010)
latka(10.45, .2, .04), svist(11.10, .16, .05), latka(11.3, .3, .03)
for t in np.arange(11.40, 12.5, .21):
    lup(t, .05, 170, 250), dopad(t, .03, 160, .06)
svist(12.50, .24, .12, 1500, 300), dopad(12.72, .14, 110, .14)
for i in range(3):
    latka(12.70 + .07 * i, .07, .07, 900, 7000)
add(efekty, 12.86, sum_(.16, 2500, 9000) * obal(.16, .10, .02), .05)      # zip
svist(12.88, .24, .16, 300, 4200), cinkot(13.02, .030, (2637, 3951)), lup(13.12, .12, 260, 700)
# 4) lasery
x = cas(.34)
for i in range(9):
    f = 2400 if i % 2 else 1900
    add(efekty, 13.80 + .14 * i, np.sin(2 * np.pi * np.cumsum(260 + f * np.exp(-x * 16)) / SR) * np.exp(-x * 11), .10)
x = cas(4.6)
add(efekty, 13.9, (np.sin(2 * np.pi * 118 * x) + .5 * np.sin(2 * np.pi * 236.7 * x) + .25 * np.sin(2 * np.pi * 1180 * x)) * obal(4.6, 1.0, .1) * (.8 + .2 * np.sin(x * 60)), .012)
vrz(15.55, .55, .10, 180, 420)                                  # záklon: páteř vrže
for t in (16.05, 16.26, 16.47, 16.68, 16.89, 17.10):
    dopad(t, .06, 150, .08), latka(t, .12, .025)
for t in np.arange(16.6, 17.4, .10):
    dopad(t, .025, 190, .05)
kocka(17.86, (430, 780, 900, 720, 500), .34, .30)
vrz(18.02, .24, .09, 420, 640), svist(18.22, .22, .06), dopad(18.50, .46, 62, .45), dopad(18.62, .14, 90, .2)
for i in range(4):                                              # zkrat laserů
    add(efekty, 18.52 + .06 * i, sum_(.04, 1800, 9000) * np.exp(-cas(.04) * 90), .10)
svist(18.60, .28, .06, 500, 2600), dopad(18.90, .16, 130, .14)
# trezorový zámek
for a, b_, n in ((19.30, 19.65, 6), (20.0, 20.3, 7), (20.7, 21.2, 11), (21.55, 21.75, 4)):
    for t in np.linspace(a, b_, n):
        cvak(t, .075, 1500 + 300 * (a > 20.5))
cvak(21.95, .28, 900), dopad(21.95, .16, 130, .12), dvirka(22.0, .3, .07)
# 5) zlatá záře, mísa, první lžička
dvirka(22.40, .5, .18), hukot(22.4, 33.45, .016)
svist(22.80, .5, .14, 1500, 8000), cinkot(22.92, .055, (2093, 2637, 3136, 4186, 5274), .045)
latka(23.5, .4, .04), rana(24.02, .08), svist(24.05, .5, .05), latka(24.5, .25, .05), rana(24.86, .09, 3300)
nabrat(25.20, .13), svist(26.55, .35, .05), rana(26.96, .07, 3600), mlask(27.02, .08, 2, .14)
# 6) „jen jednu lžičku“: střihy a hltání
lup(27.74, .09, 420, 900), nabrat(27.55, .07), rana(28.98, .06), mlask(29.02, .07, 2, .13)
for i, t0 in enumerate((29.25, 29.85, 30.45)):
    svist(t0 - .08, .20, .13, 400, 5000)
for f, a, b_ in ((.62, 29.25, 29.85), (.32, 29.85, 30.45)):      # totéž kolo jako jedli() ve scéně
    for n in range(40, 60):
        t = n * .60 - f + .10
        if a <= t < b_:
            nabrat(t, .14)
        if a <= t + .19 < b_:
            mlask(t + .19, .09, 1)
mlask(30.55, .09, 3, .13), nabrat(31.32, .13), rana(32.80, .06), mlask(32.90, .10, 3, .15)
for t in (29.9, 30.95, 33.0):
    lup(t, .05, 240, 420)
# 7) světlo!
cvak(33.45, .42, 700), cvak(33.49, .25, 1100), dopad(33.46, .20, 90, .15)
hukot(33.6, 42.3, .013)
for i, t in enumerate(np.arange(33.9, 42.2, .5)):               # hodiny a poklepávání bačkorou
    cvak(t, .035 if i % 2 else .026, 2300)
for t in np.arange(34.68, 36.2, .449):
    dopad(t, .07, 190, .07)
rana(36.02, .03), latka(36.30, .2, .04), mlask(38.95, .05, 1)
# 8) souboj pohledů a tasení
for t in (39.20, 40.20, 41.10):
    svist(t - .06, .22, .09, 200, 1800), dopad(t, .18, 58, .3)
kocka(41.50, (420, 520, 470), .22, .05)
latka(41.82, .45, .06), svist(42.28, .30, .20, 700, 6500)
x = cas(1.1)                                                    # „šing“
add(efekty, 42.38, sum(np.sin(2 * np.pi * f * x * (1 + .012 * np.exp(-x * 9))) * a for f, a in ((3520, 1), (5274, .7), (7040, .4), (8870, .3))) * np.exp(-x * 4.2) * np.minimum(1, x * 60), .11)
add(efekty, 42.36, sum_(.22, 3500, 12000) * obal(.22, .15, .04), .12)
# 9) společná svačina: Marmodl nabírá po 1,55 s, Arnymod po 1,3 s
hukot(44.9, 58.5, .012)
rana(45.0, .07), latka(44.95, .3, .05), dopad(45.95, .05, 120, .1)
for n in range(28, 36):
    t = n * 1.55 - .3
    if 45.1 < t < 51.2:
        nabrat(t + .14, .08), mlask(t + .80, .045, 2, .17)
for n in range(34, 43):
    t = n * 1.3 - .9
    if 45.1 < t < 53.6:
        mlask(t + .25, .030, 2, .10)
nabrat(51.45, .12), svist(51.55, .3, .05), lup(50.95, .08, 420, 900), mlask(53.4, .06, 2, .18)
# 10) závěr
svist(54.10, .22, .12, 400, 4500), rana(54.24, .10), rana(54.34, .08, 3700)
svist(56.05, .26, .13, 500, 5200), rana(56.22, .12, 3300), rana(56.27, .10, 2700)
rana(58.0, .06), svist(58.42, .42, .10), bouch(58.84, .55)
dvirka(59.08, .14, .15), hukot(59.1, 60, .025), svist(59.55, .14, .12, 600, 4000), latka(59.62, .10, .08), svist(59.70, .24, .10), kocka(59.70, (520, 760, 640), .18, .10)

efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
hudba *= 1.5                                                    # mimo řeč hlasitěji, pod hlasem ji ztis stáhne na původní úroveň
if __name__ == "__main__":
    # 11 bloom: jen nejjasnější místa se rozostří a přičtou k obrazu
    zar = "split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=26,eq=saturation=1.3[c];[a][c]blend=all_mode=screen:all_opacity=0.42,format=gbrp"
    sloz(D, os.path.join(HERE, "salat_hlas"), ZAC, sys.argv[2] if len(sys.argv) > 2 else "salat_FINAL.mp4", ef=2.0, ztis=.80, filtr=zar, crf=20)
    if len(sys.argv) < 2:                                       # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, "salat_FINAL.mp4"), os.path.join(HERE, "salat_NAHLED.jpg"), os.path.join(D, "salat_FINAL_s_nahledem.mp4"), 60.03)
