"""Společný zvuk pro videa z pokoje: nástroje, efekty, míchání s hlasem, titulky a složení MP4 1080×1920 (potřebuje numpy a ffmpeg)."""
import json
import os
import re
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR, FPS, DUR = 48000, 24, float(os.environ.get("DELKA", 60))
N = int(SR * DUR)
rng = np.random.default_rng(4)
hudba, efekty, hlas = np.zeros(N), np.zeros(N), np.zeros(N)


def cas(d):
    return np.arange(int(d * SR)) / SR


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / max(np.abs(y).max(), 1e-9)


def sum_(d, lo, hi):
    return band(rng.normal(size=int(d * SR)), lo, hi)


def add(bus, t, sig, gain):
    i = int(t * SR)
    n = min(len(sig), N - i)
    if n > 0:
        q = sig[:n] * gain
        m = min(48, n)
        q[:m] *= np.linspace(0, 1, m)                               # milisekundový náběh, ať zvuk nezačne lupnutím
        bus[i:i + n] += q


def obal(d, nab, dob):
    x = cas(d)
    return np.clip(x / nab, 0, 1) * np.clip((d - x) / dob, 0, 1)


# ---------------------------------------------------------------------------- nástroje
def pizz(f, d=.5):
    x = cas(d)
    return sum(a * np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) for h, a in ((1, 1), (2, .55), (3, .3), (4, .12))) * np.minimum(1, x * 500)


def skrinka(f, d=1.8):
    x = cas(d)
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 2.6) + .35 * np.sin(2 * np.pi * f * 4.02 * x) * np.exp(-x * 7) + .18 * np.sin(2 * np.pi * f * 2 * x) * np.exp(-x * 4)) * np.minimum(1, x * 900)


def housle(f, d):
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.6 * x) * np.clip(x * 3 - .4, 0, 1))) / SR
    return sum(np.sin(ph * h) / h ** 1.25 for h in range(1, 9)) * obal(d, .12, .18) * .5


def nota(n):
    return 440 * 2 ** ((n - 69) / 12)


def vzor(t0, t1, krok, rada, gain, bas=None):
    i, t = 0, t0
    while t < t1 - .05:
        n = rada[i % len(rada)]
        if n:
            add(hudba, t, pizz(nota(n)), gain * (1 if i % 4 == 0 else .75))
        if bas and i % 4 == 0:
            add(hudba, t, pizz(nota(bas[i // 4 % len(bas)]), .8), gain * 1.3)
        i, t = i + 1, t + krok


# ---------------------------------------------------------------------------- koledy (volné) a doprovod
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


# ---------------------------------------------------------------------------- efekty
def latka(t, d, gain, lo=500, hi=5200, f=9):                  # šustění: šum v krátkých nepravidelných vlnách
    x = cas(d)
    m = .35 + .65 * np.abs(np.sin(2 * np.pi * f * x / 2 + 2 * np.sin(x * 11)))
    add(efekty, t, sum_(d, lo, hi) * m * obal(d, .05, min(.2, d / 2)), gain)


def svist(t, d, gain, lo=250, hi=2600):
    add(efekty, t, sum_(d, lo, hi) * np.sin(np.pi * cas(d) / d) ** 2, gain)


def dopad(t, gain, f=78, d=.3):
    x = cas(d)
    add(efekty, t, np.sin(2 * np.pi * f * x * (1 - .5 * x)) * np.exp(-x * 20) + sum_(d, 80, 900) * np.exp(-x * 45) * .5, gain)


def vrz(t, d, gain, f0=210, f1=330):                          # napínání látky a dřeva
    x = cas(d)
    f = f0 + (f1 - f0) * x / d + 14 * np.sin(x * 37)
    add(efekty, t, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 23 * x) > .2) * obal(d, .1, .08) * .3 + sum_(d, 700, 3000) * obal(d, .1, .1) * .3, gain)


def lup(t, gain, f0=420, f1=1100):
    x = cas(.11)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * x / .11) / SR) * np.exp(-x * 22), gain)


def kocka(t, body, d, gain, drs=0.):                          # hlas kočky: zdroj s formanty, body = průběh výšky
    x = cas(d)
    f = np.interp(x / d, np.linspace(0, 1, len(body)), body) * (1 + .012 * np.sin(2 * np.pi * 7 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    form = np.interp(x / d, [0, .35, 1], [900, 1700, 800])
    s = sum(np.sin(ph * h) * (np.exp(-((f * h - form) / 520) ** 2) + .35 * np.exp(-((f * h - 3000) / 700) ** 2) + .1) for h in range(1, 14))
    s = s / np.abs(s).max() * (1 - drs + drs * (.5 + .5 * np.sin(2 * np.pi * 27 * x)))
    add(efekty, t, s * obal(d, .05, d * .35), gain)


def pokoj():
    """Tichý pokoj, hodiny, cvrčci za oknem."""
    add(efekty, 0, sum_(DUR, 60, 240), .010)
    x_ = cas(DUR)
    efekty[:] += np.sin(2 * np.pi * 4300 * x_) * np.clip(np.sin(2 * np.pi * 21 * x_), 0, 1) * (np.sin(2 * np.pi * .9 * x_) > .1) * .0035
    for i in range(60):
        add(efekty, i + .5, band(rng.normal(size=1200), 1800, 5200) * np.exp(-cas(.025) * 260), .022 if i % 2 else .016)


def cinkot(t, gain, fs=(2093, 2637, 3136), krok=.05):
    for i, f in enumerate(fs):
        add(efekty, t + i * krok, skrinka(f, .7), gain)


def rana(t, gain, f=3100):                                      # lžíce o porcelán
    x = cas(.30)
    add(efekty, t, sum(np.sin(2 * np.pi * f * h * x) * a for h, a in ((1, 1), (1.47, .6), (2.31, .35))) * np.exp(-x * 26), gain)


def mlask(t, gain, n=3, krok=.17):
    for i in range(n):
        add(efekty, t + i * krok, sum_(.07, 500, 2600) * obal(.07, .012, .05), gain), lup(t + i * krok + .05, gain * .5, 300, 620)


def cvak(t, gain, f=1500):
    x = cas(.04)
    add(efekty, t, (np.sin(2 * np.pi * f * x) + sum_(.04, 1200, 7000)) * np.exp(-x * 150), gain)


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


def hlasek(t, body, d, gain, form=(1700, 3100), drs=0., hr=14):
    """Zvířecí hlas: harmonické s formanty, body = průběh výšky, drs = drsnost."""
    x = cas(d)
    f = np.interp(x / d, np.linspace(0, 1, len(body)), body)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h) * (np.exp(-((f * h - form[0]) / 600) ** 2) + .6 * np.exp(-((f * h - form[1]) / 800) ** 2) + .10) for h in range(1, hr))
    s = s / np.abs(s).max() * (1 - drs + drs * (.5 + .5 * np.sin(2 * np.pi * 62 * x)))
    add(efekty, t, s * obal(d, .012, min(.08, d * .4)), gain)


def prd(t, d, gain):
    x = cas(d)
    f = 96 + 26 * np.sin(x * 21) + 14 * np.sin(x * 47) - 30 * x / d
    s = np.tanh(3.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(f / 4) / SR)))
    add(efekty, t, (s * .7 + sum_(d, 200, 1500) * .25) * obal(d, .012, d * .3), gain)


def more(t0, t1, gain):
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 120, 1500) * (.35 + .65 * np.sin(np.pi * (x + t0) / 3.1) ** 2) * obal(d, .1, .12), gain)


def davu(t0, t1, gain):                                         # hlučná hostina: změť hlasů bez slov
    for i in range(int((t1 - t0) * 11)):
        t = rng.uniform(t0, t1 - .3)
        d, f = rng.uniform(.10, .26), rng.uniform(130, 330)
        hlasek(t, (f, f * rng.uniform(.9, 1.35), f * rng.uniform(.8, 1.1)), d, gain * rng.uniform(.4, 1), (rng.uniform(500, 1000), rng.uniform(1300, 2300)), hr=10)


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


def pokrik(t, gain, d=.5):                                      # jásot dětí
    for i in range(9):
        f = rng.uniform(420, 760)
        hlasek(t + rng.uniform(0, .12), (f * .8, f * 1.25, f * 1.2, f), d * rng.uniform(.7, 1.1), gain * rng.uniform(.5, 1), (1100, 2700), hr=10)


# ---------------------------------------------------------------------------- žestě, sbor a grotesky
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


def sklouz(t, d, f0, f1, gain, chv=0):                           # posuvná píšťalka: něco letí nahoru, nebo padá
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d) * (1 + chv * np.sin(2 * np.pi * 7 * x))) / SR
    add(efekty, t, (np.sin(ph) + .25 * np.sin(2 * ph) + .10 * sum_(d, 1500, 5200)) * obal(d, .04, .06), gain)


def boing(t, gain, f=120):                                       # napružené kormidlo vystřelí
    x = cas(.6)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.sin(2 * np.pi * 15 * x) * np.exp(-x * 5))) / SR) * np.exp(-x * 6) + .5 * sum_(.6, 300, 2500) * np.exp(-x * 45), gain)


# ---------------------------------------------------------------------------- kapela a ohňostroj
def trubka(f, d):
    """Žesť: vyšší harmonické se s náběhem teprve rozsvítí."""
    x = cas(d)
    j = np.clip(x / .045, 0, 1) * (.75 + .25 * np.exp(-x * 9))
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.4 * x) * np.clip(x * 4 - .5, 0, 1))) / SR
    return sum(np.sin(ph * h) * j ** (1 + .35 * h) / h ** .75 for h in range(1, 10)) * obal(d, .015, min(.10, d * .4)) * .32


def hrej(t, doba, noty, gain, nastroj, az=99, posun=0):
    for n, d in noty:
        if n and t < az - .03:
            add(hudba, t, nastroj(nota(n + posun), min(max(d * doba * 1.02, .06), az - t)), gain)
        t += d * doba


def pod(n):                                                     # o tercii níž v C dur: druhý hlas
    st = (0, 2, 4, 5, 7, 9, 11)
    i = st.index(n % 12) - 2
    return n // 12 * 12 + st[i % 7] - (12 if i < 0 else 0)


def drnk(t0, t1, doba, akordy, gain, vz=(1, 0, 1, 1, 0, 1, 1, 1), dob=8, d=.45):
    """Drnkání akordů podle vzoru: 1 = úder dolů, na lehkých dobách nahoru a slaběji."""
    for i in range(int((t1 - t0) / doba + .5)):
        t = t0 + i * doba
        if vz[i % len(vz)] and t < t1 - .03:
            ak = akordy[i // dob % len(akordy)]
            for j, n in enumerate(ak if i % 2 == 0 else ak[::-1]):
                add(hudba, t + j * .010, struna(nota(n), min(d, t1 - t + .05)), gain * (1 if i % 2 == 0 else .55))


def buben(t, gain, f=52, d=.24):
    x = cas(d)
    add(hudba, t, np.sin(2 * np.pi * np.cumsum(f + 90 * np.exp(-x * 45)) / SR) * np.exp(-x * 15) * np.minimum(1, x * 900), gain)


def sust(t, gain, d=.05):                                       # činel, rumbakoule
    add(hudba, t, sum_(d, 4500, 12000) * np.exp(-cas(d) * 62), gain)


def pruzina(t, gain, f=150):                                    # matrace: bóing
    x = cas(.42)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-x * 5) * np.sin(2 * np.pi * 17 * x)) + 90 * x) / SR) * np.exp(-x * 8), gain), dopad(t, gain * .7, 90, .14)


def vybuch(t, gain, daleko=False, prska=0):
    """Ohňostroj: hluboká rána, šum a praskání."""
    x = cas(1.3)
    s = np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-x * 14)) / SR) * np.exp(-x * 7) + .8 * sum_(1.3, 40, 1400 if daleko else 4200) * np.exp(-x * (5.5 if daleko else 9))
    add(efekty, t, s * np.minimum(1, x * 900), gain)
    for u in np.sort(rng.uniform(.18, 1.1, prska)):
        cvak(t + u, gain * .22 * (1.25 - u), rng.uniform(1800, 4200))


def raketka(t, gain, d=.55):                                    # hvízdavý start rakety
    x = cas(d)
    add(efekty, t, (np.sin(2 * np.pi * np.cumsum(700 + 1500 * (x / d) ** .7) / SR) * .35 + sum_(d, 900, 4000) * .5) * obal(d, .08, .12), gain)


def frkacka(t, d, gain, f=415):                                 # papírová frkačka
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .05 * np.minimum(1, x * 12) - .05 * (x / d) ** 3 + .012 * np.sin(2 * np.pi * 24 * x))) / SR
    add(efekty, t, np.tanh(2.2 * (np.sin(ph) + .6 * np.sin(2 * ph) + .5 * np.sin(3 * ph))) * obal(d, .03, .06) * .6, gain)


# ---------------------------------------------------------------------------- složení
def efektivni(x):
    return np.sqrt(np.mean(x[np.abs(x) > 1e-3] ** 2)) if np.any(np.abs(x) > 1e-3) else 1


def hlasitost(wav, filtr):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", filtr + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", e).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", e).group(1))


ASS = """[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Inter Black,92,&H00FFFFFF,&H00100C0A,&H80000000,0,1,9,3,8,60,60,1235
[Events]
Format: Layer, Start, End, Style, Text
"""


# pevné nápisy do titulků
S_ = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
def radek(a, b, text, y, vel, barva="FFFFFF", x=540, nav="", vrstva=1):
    """Pevný nápis: barva RRGGBB, y = horní okraj."""
    bgr = barva[4:] + barva[2:4] + barva[:2]
    return f"Dialogue: {vrstva},{S_(a)},{S_(b)},S,{{\\pos({x},{y})\\fs{vel}\\c&H{bgr}&\\bord{max(5, vel // 11)}{nav}}}{text}\n"


VSKOK = "\\fscx60\\fscy60\\t(0,110,\\fscx106\\fscy106)\\t(110,190,\\fscx100\\fscy100)"


def sloz(D, HLAS, ZAC, vystup, ef=.75, ztis=.55, navic="", zisky={}, filtr="", crf=17, pred=""):
    """Přidá hlas (HLAS/L00.mp3…, začátky vět ZAC, časy slov ve slova.json), smíchá, vypálí titulky a uloží D/vystup. ef = síla efektů, ztis = o kolik pod hlasem zeslábne vše ostatní, navic = další řádky titulků, zisky = {věta: zesílení} pro tišeji nahrané věty, filtr = obrazový filtr ffmpegu před ostřením a titulky, pred = filtr ještě před zvětšením (odšumění), crf = komprese (víc = menší soubor)."""
    for i, t_ in enumerate(ZAC):
        f = os.path.join(HLAS, f"L{i:02d}.mp3")
        if os.path.exists(f):
            a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
            add(hlas, t_, a.astype(float), zisky.get(i, 1))
        else:
            print("CHYBÍ HLAS", f)

    if hlas.any():
        hlas[:] = np.tanh(hlas / efektivni(hlas) * .16 * 1.5) / 1.5
        ob = np.convolve(np.abs(hlas), np.ones(4800) / 4800, "same")
        duck = 1 - ztis * np.clip(ob / .03, 0, 1)
    else:
        duck = 1
    mix = hlas + (hudba * .55 + efekty * ef) * duck
    mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))      # tvrdý konec bez lupnutí
    wav = os.path.join(D, "zvuk.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(mix / np.abs(mix).max() * .9, -1, 1) * 32767).astype("<i2").tobytes())

    zisk, lim = 0., f"aresample={4 * SR},alimiter=limit=0.76:level=0:attack=2:release=60,aresample={SR}"      # 4× převzorkování: limiter vidí i špičky mezi vzorky
    for _ in range(4):                                            # dorovnat na −14 LUFS i po limiteru
        zisk += -14 - hlasitost(wav, f"volume={zisk}dB,{lim},")[0]
    af = f"volume={zisk}dB,{lim}"
    print("HLASITOST LUFS, špička:", hlasitost(wav, af + ","))

    # titulky: jedno slovo, bílé s tlustým černým okrajem
    slova = json.load(open(os.path.join(HLAS, "slova.json"))) if os.path.exists(os.path.join(HLAS, "slova.json")) else []
    cs = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
    ass = ASS
    vse = sorted((ZAC[i] + a, ZAC[i] + b, s) for i, v in enumerate(slova) for a, b, s in v)      # věty nemusí být zapsané v pořadí filmu
    for j, (a, b, s) in enumerate(vse):
        konec = min(b + .35, vse[j + 1][0] if j + 1 < len(vse) else DUR)
        ass += f"Dialogue: 0,{cs(a)},{cs(konec)},S,{{\\fscx86\\fscy86\\t(0,80,\\fscx100\\fscy100)}}{s}\n"
    open(os.path.join(D, "titulky.ass"), "w").write(ass + navic)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "snimky/%04d.png", "-i", "zvuk.wav",
                    "-filter_complex", (pred + "," if pred else "") + "scale=1080:1920:flags=lanczos," + (filtr + "," if filtr else "") + "eq=gamma=1.13:saturation=1.07,unsharp=5:5:0.35,ass=titulky.ass", "-af", af,
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", str(SR),
                    "-movflags", "+faststart", "-t", str(DUR), vystup], check=True, cwd=D)
    print("HOTOVO", os.path.join(D, vystup))


def obrazek_na_zacatek(video, obrazek, vystup, delka, crf=18):
    """Vloží obrázek jako první snímek (1/24 s), zvuk posune o stejný kus a poslední snímek zkrátí tak, aby video trvalo přesně `delka` sekund."""
    n = int(delka * 24 - 1e-6)                                   # pořadí posledního snímku (obrázek = 0)
    f = (f"[0:v]scale=1080:1920:out_range=tv,format=yuv420p,setsar=1[o];[1:v]setsar=1[v];[o][v]concat=n=2:v=1:a=0[obraz];"
         f"[1:a]adelay={SR // 24}S:all=1,atrim=end={delka},afade=t=out:st={delka - .02:.3f}:d=0.02[zvuk]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", obrazek, "-i", video, "-filter_complex", f, "-map", "[obraz]", "-map", "[zvuk]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-bf", "0", "-r", "24",
                    "-bsf:v", f"setts=time_base=1/2400:ts=N*100:duration=if(eq(N\\,{n})\\,{round(delka * 2400) - n * 100}\\,100)", "-video_track_timescale", "2400",
                    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", vystup], check=True)
