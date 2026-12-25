"""Zvuk a složení videa „Guláš od Ježíška“: python3 gulas_zvuk.py [složka se snimky/] [výstup.mp4]"""
import ast
import json
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace

from zvuk_jadro import *          # noqa: F403
from zvuk_jadro import (C, D7, DUR, F_, G, GR, AM, RB, RB2, SR, TN, WW, add, cas, cinkot, cvak, dopad, doprovod, efekty, housle, hudba, kocka, latka, lup, melodie,      # noqa: E402
                        mlask, nahani, nota, np, obal, obrazek_na_zacatek, pizz, rana, rng, skrinka, sloz, sum_, svist, vrz, zlodej, zvon)

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "gulas_out"))
KON = {}
for uz in ast.parse(open(os.path.join(HERE, "gulas_scena.py")).read()).body:      # časy vět, střihů a dějů jsou jen ve scéně
    if isinstance(uz, ast.Assign):
        try:
            v = ast.literal_eval(uz.value)
        except ValueError:
            continue
        cil = uz.targets[0]
        KON.update(zip([e.id for e in cil.elts], v) if isinstance(cil, ast.Tuple) else {cil.id: v})
s = SimpleNamespace(**KON)


# ---------------------------------------------------------------------------- hudba: volné koledy a Beethoven ve vlastní aranži
def sbor(t, d, gain, tony=(48, 55, 60, 64, 67, 72, 76)):        # zlatý okamžik: sbor a harfa
    x = cas(d)
    for n in tony:
        add(hudba, t, sum(np.sin(2 * np.pi * nota(n) * h * x * (1 + .0015 * q) + q) * a for h, a in ((1, 1), (2, .45), (3, .2)) for q in (-1, 0, 1)) * obal(d, .10, d * .6) * .3, gain)
    for i in range(10):
        add(hudba, t - .04 + i * .035, skrinka(nota(tony[2 + i % 4] + 12 * (i // 4)), 1.4), gain * .9)


def akord(t, tony, gain, d=.9):
    for n in tony:
        add(hudba, t, skrinka(nota(n), 1.8), gain), add(hudba, t, housle(nota(n), d), gain * .22)


def valcik(t, doba, akordy, gain, az=99):                       # rozložené akordy hrací skříňky
    for i, (bas, ak) in enumerate(akordy):
        for j, n in enumerate((bas, ak[0], ak[1])):
            if t + (3 * i + j) * doba < az:
                add(hudba, t + (3 * i + j) * doba, skrinka(nota(n), 1.6), gain)


ODA = [(76, 1), (76, 1), (77, 1), (79, 1), (79, 1), (77, 1), (76, 1), (74, 1), (72, 1), (72, 1)]      # „Óda na radost“ (Beethoven 1824)
KROKY = [s.C4 + (.15 + .30 * i) / .95 for i in range(6)]        # dopady nohou podle pochod() ve scéně

# 1) co nechce, 2) co chce
melodie(.12, .20, RB, .10, 0, "pizz", 1.72), doprovod(.12, .20, [C, C], .09, 4, 1.72)
add(hudba, 2.46, pizz(nota(67), .4), .16), add(hudba, 2.56, pizz(nota(72), .4), .16)
nahani(s.T_ROBX, s.C2 - s.T_ROBX, .05, 300, 1800)
for n in (60, 64, 67):                                          # zatajený dech
    x = cas(.75)
    add(hudba, 3.24, housle(nota(n), .75) * (x / .75) ** 1.5, .030)
sbor(s.T_GUL1, 1.9, .080)
melodie(4.62, .27, TN[:4], .045, 0, "housle", 5.42)
# 3) diktát
melodie(5.50, .235, WW, .075, 0, "pizz", s.T_LOM), doprovod(5.735, .235, [C, F_, D7, G, C, AM, G], .080, 3, s.T_LOM)
akord(7.80, (72, 76, 79), .035, .4), akord(8.86, (72, 77, 81), .030, .4)
sbor(10.18, .8, .050)
add(hudba, 10.93, pizz(nota(52), .6), .26), add(hudba, 10.93, pizz(nota(40), .8), .24)
# 4) všem: pochod, kapr, zvenku, neon, šepot
for i, t in enumerate(KROKY):
    add(hudba, t, pizz(nota(36 if i % 2 == 0 else 43), .4), .24)
    for u, g in ((0, .040), (.158, .026), (.237, .018)):         # bubínek
        add(hudba, t + u, sum_(.06, 900, 6000) * np.exp(-cas(.06) * 60), g)
melodie(KROKY[0], .158, [(72, 1), (72, .5), (72, .5), (76, 1), (72, 1), (79, 1), (76, 1), (72, 1), (67, 1), (72, 2)], .10, 0, "pizz", s.C4B)
for t, n in ((13.06, 48), (13.60, 64), (13.74, 60), (13.88, 55)):
    add(hudba, t, pizz(nota(n), .5), .17)
sbor(s.T_NEON + .03, .62, .050, (52, 59, 64, 68, 71, 76, 80))
for t, n in ((15.62, 79), (16.02, 76), (16.42, 72)):
    add(hudba, t, skrinka(nota(n), 1.2), .040)
# 5) samolepky
melodie(16.75, .21, RB2, .060, 0, "skrinka", s.T_CELO), doprovod(16.75, .21, [C, C, C], .085, 4, s.T_CELO)
add(hudba, 18.98, pizz(nota(43), .6), .24)
for i, n in enumerate((60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83)):
    add(hudba, 19.12 + .06 * i, skrinka(nota(n), .6), .060)
nahani(s.T_CAK, s.C6 - s.T_CAK, .045, 600, 3200)
# 6) pod stromečkem
zvon(s.C6 + .02, .05, 466)
melodie(20.52, .30, TN, .080, 12, "skrinka", 25.95), valcik(20.52, .30, (C, C, C, C, G, G, C, C), .045, 25.95)
nahani(25.60, .46, .035, 400, 2400)
# 7) Ježíšek
sbor(s.C7 + .04, 1.2, .040)
melodie(27.38, .125, RB, .060, 12, "skrinka", s.T_BLE), doprovod(27.38, .125, [C, C, C], .060, 4, s.T_BLE)
x = cas(.80)                                                    # guláš se zkazil: deska se zastaví
add(hudba, s.T_BLE, sum(np.sin(2 * np.pi * np.cumsum(f * np.exp(-x * 2.6)) / SR) for f in (659, 523, 392)) * np.exp(-x * 2.2), .050)
for t, n in ((28.98, 47), (29.18, 46), (29.38, 45)):            # „kvá, kvá, kvá“
    x = cas(.20)
    add(hudba, t, np.tanh(2.5 * np.sin(2 * np.pi * nota(n) * x + 1.2 * np.sin(2 * np.pi * 7 * x))) * obal(.20, .02, .10), .055)
nahani(29.60, s.T_PUF - 29.60, .055, 200, 2400)
sbor(s.T_PUF, 1.0, .070)
melodie(31.22, .28, TN[8:], .065, 12, "skrinka", 33.2), valcik(31.22, .28, (G, G, C, C), .040, 33.2)
# 8) obavy
zlodej(33.45, .27, GR[:8], .105, s.T_MAS)
add(hudba, s.T_MAS, pizz(nota(88), .5), .20)
for t, n in ((35.62, 71), (35.88, 67), (36.14, 64)):
    add(hudba, t, pizz(nota(n), .4), .15)
x = cas(s.T_HRN - s.C8B)
for n in (64, 65, 71):                                          # chvějivé smyčce
    add(hudba, s.C8B, housle(nota(n), len(x) / SR) * (.55 + .45 * np.sin(2 * np.pi * 12 * x)) * (x / x[-1]) ** .8, .034)
for i in range(4):
    t = s.C8B + .06 + 1.0 * (i / 4) ** .9
    add(hudba, t, pizz(nota(33), .5), .26), add(hudba, t + .12, pizz(nota(33), .4), .16)
add(hudba, 37.70, pizz(nota(47), .5), .20), add(hudba, 37.95, pizz(nota(46), .5), .20)
x = cas(.55)
for n in (84, 88, 91):                                          # zpod víka se vyvalí světlo… a ticho
    add(hudba, s.T_VIK, housle(nota(n), .55) * (x / .55), .014)
# 9) jéééé, brambory!
sbor(s.C9 + .03, 1.25, .085)
for i in range(9):
    add(hudba, 40.02 + i * .042, sum_(.05, 200, 5000) * np.exp(-cas(.05) * 60), .020 + .008 * i)
for n in (36, 48, 60, 64, 67, 72):
    add(hudba, s.T_TRO, pizz(nota(n), .9), .15)
add(hudba, s.T_TRO, sum_(1.4, 4000, 13000) * np.exp(-cas(1.4) * 3.2), .050)
melodie(s.T_TRO + .04, .155, ODA, .055, 0, "housle", 41.96), melodie(s.T_TRO + .04, .155, ODA, .080, 12, "pizz", 41.96), doprovod(s.T_TRO + .04, .155, [C, G, C], .090, 4, 41.96)
# 10) vaříme, Franta
melodie(42.10, .262, RB2, .055, 0, "skrinka", 47.30), doprovod(42.10, .262, [C, C, C, C, F_], .075, 4, 47.30)
akord(s.T_CEP + .02, (72, 76, 79, 84), .024, .5)
# 11) šťastný… a veselý
akord(47.70, (48, 60, 64, 67, 72), .060), akord(48.52, (53, 60, 65, 69, 77), .060)
melodie(49.15, .222, WW, .060), doprovod(49.372, .222, [C, F_, D7, G], .080, 3, 52.2)
# 12) Franta
akord(52.95, (72, 76, 79), .045, .5)
add(hudba, 53.74, pizz(nota(40), .8), .26), add(hudba, 53.74, pizz(nota(28), 1.), .22), add(hudba, 54.62, pizz(nota(43), .5), .16), add(hudba, 54.80, pizz(nota(48), .5), .16)
# 13) koho jsem snědl já
melodie(55.20, .29, GR[:4], .090, 0, "pizz", s.T_OTOC)
x = cas(1.32)
for f in (82.4, 87.3):
    add(hudba, 56.24, np.sin(2 * np.pi * f * x) * obal(1.32, .35, .15), .075)
# 14) Franta to pochopil
for t, n in ((57.62, 79), (57.86, 80), (58.02, 79), (58.22, 75), (58.42, 73)):      # rozladěná hrací skříňka
    add(hudba, t, skrinka(nota(n + .25 * np.sin(9 * t)), 1.4), .060)
for i in range(5):                                              # bodavé smyčce
    for n in (88, 89, 94):
        add(hudba, s.T_SOK + .27 * i, housle(nota(n), .17), .034 * (1 - .13 * i))
    add(hudba, s.T_SOK + .27 * i, pizz(nota(28), .3), .22 * (1 - .13 * i))


# ---------------------------------------------------------------------------- efekty
def bzz(t, gain):                                               # špatná odpověď
    x = cas(.24)
    add(efekty, t, np.tanh(3 * np.sin(2 * np.pi * 148 * x)) * obal(.24, .01, .03) * .5, gain)


def kolecka(t0, t1, gain):                                      # miska na skateboardu
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, (sum_(d, 140, 900) * (.6 + .4 * np.sin(2 * np.pi * 19 * x)) + .25 * sum_(d, 2000, 4500) * (np.sin(2 * np.pi * 9 * x) > .6)) * obal(d, .06, .22), gain)


def bublani(t0, t1, gain):                                      # guláš bublá
    add(efekty, t0, sum_(t1 - t0, 120, 700) * obal(t1 - t0, .1, .1), gain * .25)
    for t in np.arange(t0, t1 - .1, .085):
        f = rng.uniform(130, 260)
        lup(t + rng.uniform(0, .06), gain * rng.uniform(.3, 1), f, f * 1.9)


def tuzka(t0, t1, gain):
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 2200, 7500) * np.abs(np.sin(2 * np.pi * 4.2 * x + 1.5 * np.sin(x * 9))) ** .7 * obal(d, .02, .03), gain)


def plesk(t, gain):
    add(efekty, t, sum_(.09, 500, 5200) * np.exp(-cas(.09) * 55), gain), dopad(t, gain * .6, 190, .08)


def cakanec(t, d, gain):
    add(efekty, t, sum_(d, 350, 5200) * np.exp(-cas(d) * 6 / d * .6) * obal(d, .02, .1), gain)
    for i in range(4):
        lup(t + .07 + .08 * i, gain * .7, 220 + 60 * i, 480 + 90 * i)


def vitr(t0, t1, gain):
    d = t1 - t0
    add(efekty, t0, sum_(d, 180, 950) * obal(d, .05, .05) * (.65 + .35 * np.sin(cas(d) * 5)), gain)


def neon(t, d, gain):                                           # bliknutí trubic a bzučení
    for u, l in ((0, .05), (.10, .05), (.22, d)):
        x = cas(l)
        add(efekty, t + u, sum(np.sin(2 * np.pi * f * x) / (i + 1) for i, f in enumerate((100, 200, 300, 700))) * obal(l, .004, min(.4, l / 2)), gain), rana(t + u, gain * .5, 4200)


def rolnicky(t0, t1, krok, gain):
    for i, t in enumerate(np.arange(t0, t1, krok)):
        add(efekty, t, sum_(.10, 4800, 12000) * np.exp(-cas(.10) * 42), gain * (1 if i % 2 == 0 else .6))


def pero(t0, t1, gain):                                         # zlaté písmo se píše samo
    tuzka(t0, t1, gain * .5)
    for t in np.arange(t0, t1, .065):
        add(efekty, t, skrinka(nota((84, 86, 88, 91, 93, 96, 98)[rng.integers(7)]), .5), gain * .45)


def mouchy(t0, t1, gain):
    d = t1 - t0
    x = cas(d)
    for f, w_ in ((196, 5.1), (221, 3.7)):
        ph = 2 * np.pi * np.cumsum(f * (1 + .10 * np.sin(2 * np.pi * w_ * x / 2 + f))) / SR
        add(efekty, t0, sum(np.sin(ph * h) / h for h in range(1, 8)) * (.55 + .45 * np.sin(2 * np.pi * w_ * x)) * obal(d, .08, .12) * .4, gain)


def rinceni(t0, t1, gain):                                      # přilby z hrnců drnčí, jak se rodiče klepou
    for i, t in enumerate(np.arange(t0, t1, .055)):
        rana(t, gain * rng.uniform(.4, 1), 1050 if i % 2 else 1560)


# 1)
lup(.14, .11, 240, 700), kolecka(0, .95, .055)
for t in (.42, .55, .68):
    lup(t, .035, 700, 900)
lup(s.T_TEL, .12, 500, 1300), cinkot(s.T_TEL + .03, .030, (1760, 2217)), bzz(s.T_TEL + .24, .085), svist(s.T_TELX - .03, .5, .10, 500, 3500)
rana(2.60, .16, 1400), dopad(2.60, .14, 180, .12), rana(2.70, .07, 1700), kocka(2.65, (520, 900, 700), .22, .15)
lup(s.T_ROB, .12, 350, 900), bzz(s.T_ROB + .24, .085), svist(s.T_ROBX, .42, .22, 200, 5000), kolecka(2.72, 3.25, .040)
# 2)
svist(3.52, .45, .05, 1500, 7000), cinkot(s.T_GUL1, .050, (2093, 2637, 3136, 4186, 5274), .045), bublani(4.0, s.C3, .070)
# 3)
for a, b, g in ((6.3, 7.0, .018), (7.95, 8.60, .022), (8.86, 9.56, .045), (10.18, s.T_LOM, .030)):
    tuzka(a, b, g)
lup(7.66, .08, 260, 700), lup(7.80, .09, 500, 1200), lup(9.80, .08, 260, 700)
cvak(s.T_LOM, .34, 1900), lup(s.T_LOM + .02, .10, 1200, 2700), latka(10.90, .16, .04)
# 4)
for t in KROKY:
    dopad(t, .09, 150, .09), lup(t + .10, .020, 700, 500), lup(t + .22, .016, 700, 500)
cakanec(13.03, .40, .10), lup(13.56, .16, 460, 170), cakanec(13.58, .45, .085), lup(13.92, .08, 260, 420)
vitr(s.C4C, s.C4D, .060), vrz(14.20, .16, .05, 900, 1350), add(efekty, 14.60, sum_(.30, 700, 2600) * obal(.30, .08, .16), .030)
neon(s.T_NEON, .62, .060), svist(s.C4D - .03, .24, .10, 300, 3500), vitr(s.C4D, s.C4E, .045)
kocka(16.28, (300, 360, 330), .26, .070, .8)
# 5)
tuzka(16.92, 17.95, .042)
for t in (18.02, 18.12, 18.21):
    plesk(t, .20)
svist(18.46, .16, .08), plesk(s.T_CELO, .40), vrz(18.90, .10, .03, 500, 420)
for i in range(14):
    lup(19.12 + .06 * i, .034, 600 + 50 * i, 1500 + 60 * i)
for t in (19.30, 19.42, 19.52, 19.58, 19.66):
    plesk(t, .10)
svist(s.T_CAK - .04, .42, .20, 500, 7500)
# 6)
svist(s.C6, 1.1, .06, 250, 2200), rolnicky(20.48, 21.6, .15, .030)
latka(21.74, .10, .04), cinkot(21.80, .045, (2093, 2637, 3136, 4186), .05)
for i, t in enumerate((22.90, 22.98, 23.05, 23.12, 23.20, 23.28)):
    dopad(t, .20, 165 + 12 * i, .11), latka(t, .06, .03)
for t in (23.68, 23.82):
    dopad(t, .13, 230, .09), latka(t, .07, .035, 1500, 7000)
rana(24.36, .10, 1900), dopad(24.36, .10, 260, .07)
add(efekty, s.T_KYCH - .30, sum_(.28, 900, 5200) * (cas(.28) / .28) ** 2, .060)      # Arny se nadechne… a hepčí
add(efekty, s.T_KYCH, sum_(.16, 700, 8500) * np.exp(-cas(.16) * 22), .26), kocka(s.T_KYCH + .01, (900, 1350, 650), .15, .16)
latka(24.80, .42, .040, 1500, 8000), dopad(s.T_DOP, .07, 220, .07), cinkot(s.T_DOP + .02, .035), svist(25.58, .5, .12, 800, 6500)
# 7)
pero(26.20, 27.20, .045)
svist(s.C7B, 1.0, .08, 600, 4800), rolnicky(27.40, 28.66, .125, .042)
lup(s.T_BLE, .24, 520, 110), lup(28.80, .16, 380, 95), bublani(28.74, 29.98, .080), mouchy(28.82, 29.98, .036)
svist(29.58, .46, .17, 400, 6500), dopad(s.T_PUF, .30, 70, .35), add(efekty, s.T_PUF, sum_(.4, 300, 4000) * np.exp(-cas(.4) * 9), .10), cinkot(s.T_PUF + .03, .050, (2093, 2637, 3136, 4186, 5274), .04)
x = cas(.24)
add(efekty, s.C7C, np.sin(2 * np.pi * np.cumsum(2300 * np.exp(-x * 5.5)) / SR) * obal(.24, .02, .03), .045)      # padá shora
dopad(30.59, .34, 82, .28), rolnicky(30.60, 30.9, .08, .05), dopad(30.92, .13, 110, .16), dopad(31.14, .05, 130, .1)
pero(31.30, 32.12, .028), pero(32.50, 33.04, .050), cinkot(33.06, .045, (2637, 3136, 3951))
# 8)
rana(33.94, .07, 1100), rana(34.26, .06, 1520), latka(34.0, .25, .03), latka(34.62, .2, .03)
vrz(34.74, .50, .055, 480, 820), svist(s.T_MAS - .03, .28, .18, 800, 6500), lup(s.T_MAS, .13, 300, 1500)
rana(35.37, .12, 1050), rana(35.43, .10, 1500), dopad(35.38, .10, 130, .12), latka(35.88, .15, .04)
rinceni(s.C8B, s.T_HRN - .02, .028), rinceni(37.62, 38.18, .022)
for t in (37.33, 37.74, 38.08):                                 # kap
    lup(t, .05, 950, 1700)
svist(s.T_HRN - .02, .12, .09, 900, 2600), rana(s.T_HRN + .09, .30, 880), dopad(s.T_HRN + .09, .26, 140, .16), vrz(37.86, .16, .07, 350, 720)
vrz(s.T_VIK, .38, .10, 170, 300), cvak(38.88, .035, 2300), cvak(39.10, .035, 1900)
# 9)
svist(40.32, .22, .13, 400, 5000), dopad(s.T_TRO, .30, 65, .4)
for i in range(12):                                             # konfety
    lup(40.50 + .065 * i, .030, rng.uniform(500, 900), rng.uniform(1300, 2200))
svist(40.60, .30, .08), svist(40.80, .5, .06, 700, 4000), dopad(41.62, .24, 88, .25), latka(41.60, .3, .05)
for t, f, g in ((41.73, 950, .20), (41.82, 1290, .13), (41.89, 1010, .08), (41.78, 1700, .12), (41.94, 1750, .06)):      # přilby dopadnou
    rana(t, g, f)
kolecka(40.9, 41.98, .045)
# 10)
bublani(s.C10, s.C11, .034)
for i in range(1, 6):
    t = s.C10 + i * np.pi / 7.5
    if not 43.25 < t < 43.92:
        cvak(t, .11, 700), dopad(t, .08, 240, .06)
add(efekty, 43.34, sum_(.24, 1100, 4800) * obal(.24, .05, .06) * (.5 + .5 * np.sin(cas(.24) * 70)), .045)      # táta popotáhne
lup(42.99, .05, 500, 380), latka(43.12, .30, .055, 1200, 5200, 14), svist(43.44, .34, .05, 400, 2600)
for t, f, g in ((43.84, 2100, .15), (43.93, 1700, .10), (44.00, 2300, .07), (44.06, 1900, .04)):
    rana(t, g, f), dopad(t, g * .7, 210, .07)
for t in (s.T_OKO1, s.T_OKO2):
    lup(t, .15, 260, 950), cvak(t, .05, 1300)
svist(45.74, .26, .05), dopad(s.T_CEP, .08, 160, .10), cinkot(s.T_CEP + .03, .018)
for t, a, b in ((46.40, 620, 760), (46.72, 760, 620), (47.02, 620, 760)):      # Franta se rozhlíží
    lup(t, .022, a, b)
# 11)
neon(47.68, .75, .065), neon(48.50, .75, .055), svist(48.70, .55, .05)
for t, f in ((49.75, 3200), (50.25, 2900), (51.45, 3300), (52.05, 2800)):
    rana(t, .028, f)
rana(50.63, .055, 2600), mlask(50.78, .05, 1), mlask(51.12, .055, 4, .15)
# 12)
cinkot(52.96, .035), dopad(53.74, .22, 75, .25)
for i in range(4):
    svist(53.86 + .21 * i, .12, .045, 800, 3800)
# 13)
mlask(55.10, .07, 2, .13), rana(55.62, .032, 3300), vrz(s.T_OTOC - .03, .16, .07, 900, 300)
# 14)
lup(57.84, .12, 320, 125), lup(58.06, .07, 260, 110), vrz(58.10, .34, .05, 250, 190)
svist(s.T_SOK - .08, .26, .16, 500, 6500), dopad(s.T_SOK, .42, 55, .5), lup(s.T_SOK + .04, .12, 300, 1600), dopad(s.T_SOK + .27, .06, 200, .06), lup(59.62, .13, 340, 130)

efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
hudba *= 1.5                                                    # mimo řeč hlasitěji, pod hlasem ji ztis stáhne na původní úroveň
UPRAVY = {4: "volume=1.5", 5: "lowpass=f=2400,volume=1.3", 6: "volume=4.5", 10: "aecho=0.9:0.9:60|120:0.13|0.07,volume=1.7"}      # potichu kaprovi; za sklem tlumeně; šeptání nahlas; Ježíšek s ozvěnou


POLOHY = ((s.C5, s.C5B, 480), (s.C7D, s.C8, 1455), (s.C10B, s.C11, 160))      # kde by titulek zakryl vtip, posune se: (od, do, y)


def hlasy():
    """Kopie vět s úpravami a posunutými titulky (originály v gulas_hlas zůstávají)."""
    cil_ = os.path.join(D, "hlas")
    shutil.copytree(os.path.join(HERE, "gulas_hlas"), cil_, dirs_exist_ok=True)
    for i, f in UPRAVY.items():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, f"gulas_hlas/L{i:02d}.mp3"), "-af", f, "-b:a", "192k", os.path.join(cil_, f"L{i:02d}.mp3")], check=True)
    slova = json.load(open(os.path.join(HERE, "gulas_hlas/slova.json")))
    for z_, veta in zip(s.ZAC, slova):
        for x_ in veta:
            for od, do, y in POLOHY:
                if od <= z_ + x_[0] < do:
                    x_[2] = f"{{\\pos(540,{y})}}{x_[2]}"
    json.dump(slova, open(os.path.join(cil_, "slova.json"), "w"))
    return cil_


if __name__ == "__main__":
    # 11 bloom: jen nejjasnější místa se rozostří a přičtou k obrazu
    zar = "split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=26,eq=saturation=1.3[c];[a][c]blend=all_mode=screen:all_opacity=0.42,format=gbrp"
    sloz(D, hlasy(), s.ZAC, sys.argv[2] if len(sys.argv) > 2 else "gulas_FINAL.mp4", ef=2.0, ztis=.80, filtr=zar, crf=20)
    if len(sys.argv) < 2:                                       # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, "gulas_FINAL.mp4"), os.path.join(HERE, "gulas_NAHLED.jpg"), os.path.join(D, "gulas_FINAL_s_nahledem.mp4"), 60.03)
