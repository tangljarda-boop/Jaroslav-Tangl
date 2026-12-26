"""Zvuk videa „Šest rad na Shorts“: hudba po kapitolách, efekty přesně na děj, hlas vždycky navrchu.

python3 rady_zvuk.py [výstup.wav]   (časy bere z rady_cas.py, hlas z rady_hlas/)
Hudba je vlastní (krátké smyčky akordů), efekty jsou syntetické – nic staženého.
"""
import os
import subprocess
import sys
import wave
from functools import lru_cache

from rady_cas import E, KARTA, KARTY, KLID, KONEC, NAKUK, NAVRAT, PAD0, PAD1, S, SKOK, VETY, VYPNUTO, Z, ZAC

os.environ["DELKA"] = str(KONEC)
from zvuk_jadro import *         # noqa: E402,F401,F403
from zvuk_jadro import N, SR, add, band, bzz, cas, cinkot, cvak, davu, dopad, efektivni, efekty, hlas, hlasek, hlasitost, hudba, kocka, kolecka, latka, lup, mlask, nahani, neon, nota, np, obal, pizz, plesk, pokrik, prd, rana, rng, skrinka, struna, sum_, svist, tikani, tuzka, vitr, vrz  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
K = {n: Z(v) - KARTA - .1 for v, n in KARTY.items()}                # začátek předělové karty n


# ============================================================================ nástroje
@lru_cache(None)
def _str(n, d):
    return struna(nota(n), d)


def trubka(f, d):
    """Žesť: vyšší harmonické se s náběhem teprve rozsvítí."""
    x = cas(d)
    j = np.clip(x / .045, 0, 1) * (.75 + .25 * np.exp(-x * 9))
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.4 * x) * np.clip(x * 4 - .5, 0, 1))) / SR
    return sum(np.sin(ph * h) * j ** (1 + .35 * h) / h ** .75 for h in range(1, 10)) * obal(d, .015, min(.10, d * .4)) * .32


def harmonika(f, d):
    """Tahací harmonika: dva jazýčky lehce od sebe."""
    x = cas(d)
    return sum(np.sin(2 * np.pi * f * q * h * x) / h ** 1.1 for q in (1, 1.006) for h in (1, 2, 3, 4, 5)) * obal(d, .04, .08) * .22


def basa(f, d):
    x = cas(d)
    return (np.sin(2 * np.pi * f * x) + .45 * np.sin(4 * np.pi * f * x) + .15 * np.sin(6 * np.pi * f * x)) * np.exp(-x * 4.2) * np.minimum(1, x * 300)


def noty(t, doba, L, gain, nastroj, az=1e9, posun=0):
    for n, d in L:
        if n and t < az - .03:
            add(hudba, t, nastroj(nota(n + posun), max(.06, min(d * doba * .98, az - t))), gain)
        t += d * doba


def buben(t, gain, f=50, d=.22):
    x = cas(d)
    add(hudba, t, np.sin(2 * np.pi * np.cumsum(f + 90 * np.exp(-x * 45)) / SR) * np.exp(-x * 16) * np.minimum(1, x * 900), gain)


def sust(t, gain, d=.05, lo=5000):
    add(hudba, t, sum_(d, lo, 12500) * np.exp(-cas(d) * 62), gain)


def tlesk(t, gain):
    add(hudba, t, sum_(.11, 900, 4200) * np.exp(-cas(.11) * 34), gain)


def lusk(t, gain):                                                  # lusknutí prsty
    x = cas(.05)
    add(hudba, t, (np.sin(2 * np.pi * 1900 * x) + .7 * sum_(.05, 1500, 5000)) * np.exp(-x * 95), gain)


def drnk(t, ak, gain, d=.45, dolu=True):
    for j, n in enumerate(ak if dolu else ak[::-1]):
        add(hudba, t + j * .009, _str(n, d), gain * (1 if dolu else .6))


# ============================================================================ hudba kapitol: každá funkce hraje od t0 do t1
C_, AM, FF, GG, DM, EM, D7_, E7 = (60, 64, 67, 72), (57, 60, 64, 69), (57, 60, 65, 69), (55, 59, 62, 67), (57, 62, 65, 69), (55, 59, 64, 67), (57, 60, 62, 66), (56, 59, 62, 64)
KOREN = {C_: 48, AM: 45, FF: 41, GG: 43, DM: 38, EM: 40, D7_: 50, E7: 40}


def ukulele(t0, t1, doba=.29, L=(C_, AM, FF, GG), mel=True):
    """Studio: ukulele, kopák, chřestítko a občas zvonkohra."""
    M = [(76, 1), (0, 1), (79, 1), (76, 1), (74, 2), (72, 2), (0, 2), (72, 1), (74, 1), (76, 2), (0, 2)]
    n = int((t1 - t0) / doba)
    for i in range(n):
        t, ak = t0 + i * doba, L[i // 8 % len(L)]
        if (1, 0, 1, 1, 0, 1, 1, 1)[i % 8]:
            drnk(t, [a + 12 if a < 60 else a for a in ak], .10, .40, i % 2 == 0)
        if i % 8 in (0, 5):
            buben(t, .22)
        if i % 4 == 0:
            add(hudba, t, basa(nota(KOREN[ak] if i % 8 == 0 else KOREN[ak] + 7), .5), .16)
        sust(t, .020 if i % 2 else .010)
    if mel:
        for r in range(int(n // 32)):
            if r % 2:
                noty(t0 + r * 32 * doba, doba, M, .060, skrinka, t1)


def arena(t0, t1, doba=.27):
    """Herní show: pulzující basa, tleskání na dvě, třpytivé rozklady."""
    L = (AM, FF, C_, GG)
    for i in range(int((t1 - t0) / doba)):
        t, ak = t0 + i * doba, L[i // 8 % 4]
        add(hudba, t, basa(nota(KOREN[ak] + (12 if i % 8 in (3, 6) else 0)), .26), .20 if i % 2 == 0 else .13)
        if i % 4 == 0:
            buben(t, .30)
        if i % 4 == 2:
            tlesk(t, .060)
        sust(t + doba / 2, .016)
        if i // 32 % 2:
            add(hudba, t, skrinka(nota(ak[(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]] + 12), .7), .034)
        elif i % 8 in (0, 3, 6):
            for a in ak[:3]:
                add(hudba, t, pizz(nota(a), .22), .036)


def plizeni(t0, t1, doba=.33):
    """Vrátnice: plížení po špičkách v e moll s lusknutím."""
    W = (40, 47, 43, 47, 40, 47, 42, 46)
    M = [(64, 1), (0, 1), (67, 1), (66, 1), (0, 1), (64, 1), (0, 2), (71, 1), (0, 1), (69, 1), (67, 1), (0, 1), (66, 1), (0, 2)]
    n = int((t1 - t0) / doba)
    for i in range(n):
        t = t0 + i * doba
        add(hudba, t, pizz(nota(W[i % 8]), .5), .17)
        if i % 2:
            lusk(t, .030)
        if i % 8 == 4:
            for a in (55, 59, 64):
                add(hudba, t + doba / 2, pizz(nota(a), .2), .05)
    for r in range(n // 16):
        if r % 3 != 2:
            noty(t0 + r * 16 * doba, doba, M, .10, pizz, t1, 12 if r % 3 else 0)


def vesmir(t0, t1, doba=.25):
    """Rampa: hluboký polštář a skříňkové rozklady s ozvěnou."""
    L = ((50, 57, 62, 66), (52, 57, 62, 67), (47, 54, 62, 66), (43, 55, 59, 66))
    for r in range(int((t1 - t0) / (16 * doba)) + 1):
        t, ak = t0 + r * 16 * doba, L[r % 4]
        d = min(16 * doba * 1.05, t1 - t)
        if d < .3:
            break
        x = cas(d)
        for a in ak[:3]:
            add(hudba, t, sum(np.sin(2 * np.pi * nota(a) * h * x * q) / h ** 1.6 for h in (1, 2, 3) for q in (1, 1.003)) * obal(d, min(.8, d / 3), min(.9, d / 3)), .026)
    for i in range(int((t1 - t0) / doba)):
        ak = L[i // 16 % 4]
        if i % 16 not in (7, 13, 15):
            f = skrinka(nota(ak[(0, 1, 2, 3, 2, 1)[i % 6]] + 12), 1.0)
            for j, g in enumerate((1, .42, .18)):
                if t0 + i * doba + j * .375 < t1:
                    add(hudba, t0 + i * doba + j * .375, f, .042 * g)
        if i % 8 == 0:
            buben(t0 + i * doba, .16, 42)


def dilna(t0, t1, doba=.19):
    """Dílna na visačky: dřevěné marimbové kolečko a ťukání."""
    L = (GG, EM, C_, D7_)
    for i in range(int((t1 - t0) / doba)):
        t, ak = t0 + i * doba, L[i // 16 % 4]
        v = (0, None, 2, 1, None, 3, 2, None, 0, 2, None, 1, 3, None, 2, 1)[i % 16]
        if v is not None:
            x = cas(.34)
            f = nota(ak[v] + 12)
            add(hudba, t, (np.sin(2 * np.pi * f * x) + .28 * np.sin(2 * np.pi * f * 3.98 * x) * np.exp(-x * 26)) * np.exp(-x * 13) * np.minimum(1, x * 800), .085)
        if i % 8 == 0:
            add(hudba, t, basa(nota(KOREN[ak] if i % 16 == 0 else KOREN[ak] + 7), .5), .20)
        if i % 4 == 2:
            x = cas(.05)
            add(hudba, t, np.sin(2 * np.pi * (1150 if i % 8 == 2 else 900) * x) * np.exp(-x * 90), .045)


def valcik(t0, t1, doba=.31):
    """Pekárna: pařížský valčík s harmonikou."""
    L = (FF, FF, DM, DM, GG, GG, C_, C_)
    M = [(69, 2), (72, 1), (77, 3), (76, 2), (74, 1), (69, 3), (71, 2), (74, 1), (79, 2), (77, 1), (76, 3), (72, 3),
         (69, 1), (70, 1), (72, 1), (77, 3), (74, 1), (76, 1), (77, 1), (81, 3), (79, 2), (77, 1), (74, 2), (71, 1), (72, 6)]
    n = int((t1 - t0) / doba)
    for i in range(n):
        t, ak = t0 + i * doba, L[i // 3 % 8]
        if i % 3 == 0:
            add(hudba, t, basa(nota(KOREN[ak]), .6), .24)
        else:
            drnk(t, [a + 12 if a < 57 else a for a in ak[:3]], .075, .22)
            sust(t, .010)
    for r in range(n // 48 + 1):
        noty(t0 + r * 48 * doba, doba, M, .062, harmonika, t1)


def ragtime(t0, t1, doba=.215):
    """Kino: poskakující stride se žestěm."""
    L = (C_, C_, AM, AM, D7_, D7_, GG, GG)
    M = [(76, 1), (77, 1), (76, 1), (79, 2), (76, 1), (72, 2), (69, 1), (72, 1), (76, 1), (74, 3), (0, 2), (74, 1), (76, 1), (74, 1), (78, 2), (74, 1), (69, 2), (71, 1), (74, 1), (71, 1), (67, 3), (0, 2)]
    n = int((t1 - t0) / doba)
    for i in range(n):
        t, ak = t0 + i * doba, L[i // 4 % 8]
        if i % 2 == 0:
            add(hudba, t, basa(nota(KOREN[ak] + (0 if i % 4 == 0 else -5)), .3), .22)
        else:
            drnk(t, [a + 12 if a < 57 else a for a in ak], .070, .16)
        if i % 4 == 2:
            sust(t, .024)
    for r in range(n // 32 + 1):
        noty(t0 + r * 32 * doba, doba, M, .070 if r % 2 == 0 else .050, (lambda f, d: _pi(f, d)) if r % 2 == 0 else trubka, t1)


def _pi(f, d):                                                      # rozladěné pianino
    x = cas(max(.3, d))
    return sum(np.sin(2 * np.pi * f * h * q * x) * np.exp(-x * (4 + 2.2 * h)) / h for h in (1, 2, 3, 4) for q in (1, 1.004)) * np.minimum(1, x * 700) * .55


def chuze(t0, t1, doba=.25):
    """Metro: kráčející basa, luskání a tlumené akordy."""
    W = (38, 41, 45, 48, 50, 48, 45, 41, 43, 47, 50, 53, 55, 53, 50, 45)
    for i in range(int((t1 - t0) / doba)):
        t = t0 + i * doba
        if i % 2 == 0:
            add(hudba, t, basa(nota(W[i // 2 % 16]), .42), .25)
        if i % 4 == 2:
            lusk(t, .055)
        sust(t + (doba * .16 if i % 2 else 0), .018 if i % 2 else .010, .04)
        if i % 16 in (3, 10):
            for a in ((60, 65, 69) if i % 32 < 16 else (59, 65, 67)):
                add(hudba, t, _pi(nota(a), .25), .050)
        if i % 64 == 32:
            noty(t, doba, [(69, 1), (72, 1), (74, 1), (0, 1), (72, 1), (69, 2), (0, 1), (67, 1), (69, 3)], .040, trubka, t1)


def napeti(t0, n):
    """Předělová karta: tiché plížení k pokusu a zklamaný trombon."""
    for i in range(5):
        add(hudba, t0 + 1.28 + i * .20, pizz(nota((52, 53, 54, 55, 56)[i] + n - 1), .3), .16)
    t = t0 + (3.30, 3.05, 3.30, 3.10, 3.55, 3.20)[n - 1]
    for i, (a, d) in enumerate(((58, .20), (57, .20), (56, .55))):
        x = cas(d)
        f = nota(a + n - 1) * (1 + .018 * np.sin(2 * np.pi * 6 * x) * (i == 2) - .05 * (x / d) ** 2 * (i == 2))
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(hudba, t + i * .21, sum(np.sin(ph * h) / h ** 1.1 for h in range(1, 8)) * obal(d, .02, .10) * (.6 + .4 * np.sin(np.pi * np.minimum(1, x / .18))), .10)


# ============================================================================ efekty navíc
def bip(t, f, d, gain):
    x = cas(d)
    add(efekty, t, (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * obal(d, .004, .02), gain)


def klapka(t, gain=.42):
    x = cas(.09)
    add(efekty, t, sum_(.09, 700, 5200) * np.exp(-x * 70) + .7 * np.sin(2 * np.pi * 330 * x) * np.exp(-x * 55), gain)


def beh(t0, t1, gain, hustota=16):
    """Dupání hloučku lehkých nožiček."""
    for t in np.sort(rng.uniform(t0, t1, max(1, int((t1 - t0) * hustota)))):
        x = cas(.06)
        add(efekty, t, (np.sin(2 * np.pi * rng.uniform(110, 210) * x) + .5 * sum_(.06, 300, 1800)) * np.exp(-x * 75), gain * rng.uniform(.4, 1))


def kroky(t0, t1, gain, krok=.27):
    for i, t in enumerate(np.arange(t0, t1, krok)):
        x = cas(.08)
        add(efekty, t, (np.sin(2 * np.pi * (120 if i % 2 else 140) * x) + .7 * sum_(.08, 400, 2600)) * np.exp(-x * 60), gain)


def serva(t0, t1, gain, krok=.24):
    """Robotí chůze: krátké bzučení motorků."""
    for i, t in enumerate(np.arange(t0, t1, krok)):
        x = cas(.11)
        f = 240 + 180 * x / .11 * (1 if i % 2 else -.6)
        add(efekty, t, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * obal(.11, .01, .03) * .35, gain), dopad(t + .10, gain * .8, 150, .07)


def pruzina(t, gain, f=150):
    x = cas(.42)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-x * 5) * np.sin(2 * np.pi * 17 * x)) + 90 * x) / SR) * np.exp(-x * 8), gain), dopad(t, gain * .7, 90, .14)


def motor(t0, t1, gain, nabeh=.3):
    """Raketový motor: hluboké hučení s praskáním."""
    d = t1 - t0
    x = cas(d)
    s = sum_(d, 35, 420) * (.75 + .25 * np.sin(2 * np.pi * 27 * x)) + .35 * sum_(d, 700, 4200) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 6.7 * x + 2 * np.sin(x * 5))))
    add(efekty, t0, s * obal(d, nabeh, min(.6, d / 3)), gain)


def rozbiti(t, gain, n=16):
    """Rozbitá váza: rána a střepy, které ještě chvíli cinkají."""
    dopad(t, gain * 1.1, 130, .16), add(efekty, t, sum_(.22, 1800, 9000) * np.exp(-cas(.22) * 22), gain * .8)
    for u in np.sort(rng.uniform(.02, .62, n)):
        rana(t + u, gain * rng.uniform(.15, .5) * (1 - u), rng.uniform(2300, 6200))


def klapky(t, d, gain):
    """Překlápěcí tabule."""
    for u in np.arange(0, d, .026):
        cvak(t + u + rng.uniform(0, .01), gain * rng.uniform(.4, 1), rng.uniform(900, 1700))


def sykot(t, d, gain):
    add(efekty, t, sum_(d, 1800, 9000) * obal(d, .02, d * .6) * np.exp(-cas(d) * 2.2 / d), gain)


def kachna(t, gain):
    hlasek(t, (900, 1500, 1150), .13, gain, (1900, 3300)), hlasek(t + .15, (1000, 1300, 800), .12, gain * .7, (1900, 3300))


def pad_hvizd(t, d, gain, f0=1500, f1=420):
    x = cas(d)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (x / d) ** 1.2 + 14 * np.sin(x * 38)) / SR) * obal(d, .03, .04), gain)


def fanfara(t, gain, n=0):
    for i, (a, d) in enumerate(((67, .11), (67, .11), (67, .11), (72, .42))):
        for q in (0, 4 if i == 3 else 0, 7 if i == 3 else -5):
            add(efekty, t + i * .115, trubka(nota(a + q + n), d), gain)


def sepot(t0, t1, gain):
    for t in np.arange(t0, t1 - .1, .15):
        add(efekty, t + rng.uniform(0, .04), sum_(.12, 2600, 8200) * obal(.12, .02, .06), gain * rng.uniform(.5, 1))


def psani(t0, t1, gain):
    for t in np.arange(t0, t1, .075):
        cvak(t + rng.uniform(0, .03), gain * rng.uniform(.5, 1), rng.uniform(1700, 2700))


def tlukot(t0, t1, gain):                                           # srdce
    for t in np.arange(t0, t1, .52):
        dopad(t, gain, 62, .16), dopad(t + .17, gain * .6, 54, .16)


def plosina(t0, t1, gain, lo=60, hi=260):                           # tiché pozadí místa
    add(efekty, t0, sum_(t1 - t0, lo, hi) * obal(t1 - t0, .25, .25), gain)


def cvrcci(t0, t1, gain):
    x = cas(t1 - t0)
    add(efekty, t0, np.sin(2 * np.pi * 4300 * x) * np.clip(np.sin(2 * np.pi * 21 * x), 0, 1) * (np.sin(2 * np.pi * .9 * x) > .1) * obal(t1 - t0, .4, .4), gain)


def mnau(t, gain=.20, d=.55, f=(430, 640, 520, 400)):
    kocka(t, f, d, gain)


# ============================================================================ děj: efekty po záběrech
def uvod():
    plosina(0, K[1], .010)
    latka(.12, .28, .05), latka(.80, .22, .035), pizz_(0.0, (64, 63, 64), .10, .16)
    mnau(1.15, .13, .38, (520, 700, 560))
    lup(2.52, .06, 700, 500), bzz(E(0) + .10, .05)
    t = Z(2)
    for i in range(8):                                              # sloupečky: dva super, zbytek propadák
        u = t + .5 + 3.6 * (i + .4) / 8.5
        cinkot(u, .020, (1568, 2093)) if i < 2 else pad_hvizd(u, .16, .022, 520, 260)
    cvak(S(3, "pustil") - .02, .20), svist(S(3, "Dan") - .20, .26, .06)
    for i, u in enumerate(np.arange(S(3, "Shorts"), E(3) - .15, .085)):
        cvak(u, .035, 1300 + 18 * i)
    cinkot(E(3) - .10, .026)
    svist(S(4, "šest") - .14, .22, .05), cinkot(S(4, "šest") + .06, .022, (1760, 2217))
    z = S(5, "YouTube")
    svist(z - .42, .36, .08), dopad(z - .02, .42, 88, .30), plesk(z - .02, .16), kocka(z + .06, (700, 940, 760), .20, .10)


def pizz_(t, L, gain, krok):
    for i, n in enumerate(L):
        add(efekty, t + i * krok, pizz(nota(n), .3), gain)


def karty():
    for n, t0 in K.items():
        if n == 6 and len(ZAC) < 65:
            continue
        svist(t0, .20, .07), klapka(t0 + .50), svist(t0 + 1.02, .26, .07)
    a = K[1]
    kocka(a + 2.35, (330, 520, 480, 300), .85, .16), latka(a + 3.15, .3, .04)
    a = K[2]
    kolecka(a + 1.30, a + 2.30, .035), svist(a + 2.33, .14, .12), plesk(a + 2.45, .20), svist(a + 2.52, .34, .10), mlask(a + 3.05, .07, 4, .16)
    a = K[3]
    vitr(a + 1.45, a + KARTA, .12), motorek(a + 1.45, a + KARTA, .020)
    for i in range(9):
        latka(a + 1.65 + i * .27, .20, .045, 900, 6500)
    a = K[4]
    vrz(a + 1.35, .5, .05), svist(a + 1.95, .46, .10), pad_hvizd(a + 1.97, .44, .045), pruzina(a + 2.45, .22, 96), dopad(a + 2.45, .30, 58, .4), mnau(a + 3.35, .10, .40, (520, 620, 700))
    a = K[5]
    vrz(a + 1.75, .42, .035, 520, 640), pad_hvizd(a + 2.22, .46, .030, 1200, 520), latka(a + 2.70, .16, .10), lup(a + 2.72, .10, 300, 520)
    kachna(a + 3.48, .13), lup(a + 3.48, .14, 900, 400), kachna(a + 4.03, .07)
    a = K[6]
    vrz(a + 1.7, .5, .040, 180, 120), hlasek(a + 2.35, (190, 170, 120), .75, .09, (600, 1100))      # unavené vydechnutí
    kachna(a + 3.05, .045)


def motorek(t0, t1, gain):
    x = cas(t1 - t0)
    add(efekty, t0, np.sin(2 * np.pi * np.cumsum(90 + 70 * np.clip(x * 1.5, 0, 1)) / SR) * obal(t1 - t0, .4, .3), gain)


def rada1():
    plosina(Z(6), K[2], .012, 90, 500)
    z = S(6, "udržet") - .05
    beh(Z(6), z, .075, 26), svist(z - .30, .30, .10), vrz(z, .22, .07, 160, 260), plesk(z + .10, .10), pokrik(z + .10, .008, .35)
    for u in (Z(7) + .15, S(7, "jede") + .1, S(7, "telefonu") + .1, S(7, "tvoje"), S(7, "jede", 2) + .05):
        svist(u, .26, .085, 500, 5200), lup(u, .030, 300, 220)
    cinkot(S(7, "zastaví") + .10, .030, (1319, 1760, 2217))
    for i, u in enumerate(np.arange(Z(8), Z(9) - .15, 1 / 5.2)):
        cvak(u, .075, 1500), rana(u + .02, .012, 2500)
    a = S(9, "sedmdesát")
    beh(a, a + 1.7, .060, 34)
    for u in np.arange(a, a + 1.6, .11):
        cvak(u, .030, 1200)
    tuzka(S(9, "jen"), E(9), .022)
    z, v = S(10, "video") - .1, S(10, "tolik")
    kolecka(z - .5, z + .02, .10), kolecka(z + .25, z + .62, .10), kolecka(v - .1, v + .12, .14), dopad(v + .12, .45, 70, .30), rana(v + .12, .05, 900)
    hlasek(v + .25, (300, 260, 210), .55, .035, (700, 1200)), beh(z - .5, v + .4, .045, 40)
    b = S(11, "milionů") + .5
    for i, u in enumerate(np.arange(Z(11) + .3, b, .07)):
        cvak(u, .035, 1000 + 25 * i)
    cinkot(b, .030), fanfara(b + .02, .030)
    a = S(11, "osmdesát")
    beh(a - .1, a + .9, .045, 22), lup(a + .5, .16, 260, 1100), svist(a + .5, .5, .07, 900, 7000), pokrik(a + .55, .024, .9), davu(a + .6, Z(12) - .3, .006)
    for i in range(5):
        u = Z(12) + .2 + .55 * i
        if u < S(12, "takže"):
            latka(u, .30, .070, 1200, 7000)
    bzz(S(12, "neříká") + .55, .035), cinkot(S(12, "Danovu") - .1, .020, (1568, 1976))
    z = S(15, "dvě")
    svist(z - .05, .5, .06), kolecka(z, z + 1.6, .012)
    for i in range(8):
        cvak(z + .2 * i, .10, 2000 if i % 2 else 1600)
    cinkot(z + 1.62, .045, (2637, 3136))
    z = E(17) + .12
    for u in (Z(17) + 1.05, Z(17) + 1.75):                          # diváci chrápou
        hlasek(u, (95, 120, 90), .5, .055, (500, 1300), .8)
    svist(z, .22, .15, 500, 5600), plesk(z + .20, .07)
    cinkot(S(18, "kočkou") - .05, .030, (1047, 1319, 1568, 2093)), mnau(S(18, "kočkou") + .42, .13, .34, (560, 760, 600))
    for i in range(5):
        lup(Z(19) + .15 + .33 * i, .030, 240, 180)
    z = E(19) - .2
    svist(z, .22, .15, 500, 5600)
    a, z = S(20, "padá"), S(20, "skříně") + .1
    pad_hvizd(a + .05, z - a - .05, .065), dopad(z, .45, 64, .35), pruzina(z + .02, .10), pokrik(z + .08, .020, .7), cinkot(z + .15, .024)
    z = S(22, "vteřin")
    kolecka(Z(21), Z(21) + .7, .055), klapka(z, .26), rana(z, .10, 3800), dopad(z + .42, .22, 120, .2), latka(z + .40, .22, .06)
    z0, z1 = S(22, "protože"), S(22, "konce") + .1
    nahani_(z0, z1 - z0, .020, 330, 990), cinkot(z1, .038, (1568, 2093, 2637, 3136)), pokrik(z1 + .05, .020, .7), beh(z1 + .1, z1 + .9, .03, 30)


def nahani_(t, d, gain, f0, f1):
    x = cas(d)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d)) / SR) * (x / d) ** 1.5 * obal(d, .02, .02), gain)


def rada2():
    plosina(Z(23), K[3], .010)
    lup(S(23, "nový") - .1, .12, 300, 760), bip(Z(23) + .1, 880, .08, .025)
    a, b = Z(24) + .4, S(24, "videí") + .2
    kolecka(a - .4, b + .2, .040)
    v = 6.6 / (b - a) * 1.12
    for i in range(10):
        u = a + (4.65 + .44 * i) / v + .28
        if u < S(24, "tak") + .2:
            dopad(u, .16, 140, .12), rana(u, .025, 1500)
    t = S(24, "tak")
    for i in range(4):
        bip(t + .1 + .24 * i, (988, 1319)[i % 2], .07, .028)
    serva(S(24, "může"), S(24, "může") + .5, .035)
    z = S(24, "robot")
    bzz(z + .05, .070), bzz(z + .32, .070)
    z = S(24, "neukáže") + .1
    kolecka(z - .30, z, .07), dopad(z, .40, 84, .3), bip(z - .3, 440, .22, .050), hlasek(z + .2, (320, 280, 230), .5, .030, (700, 1200))
    sepot(Z(25) + .5, S(25, "a") - .15, .030)
    a = S(25, "pak")
    for i in range(3):
        u = a - .3 + (2.1 + 1.55 * i) / 4.6
        bzz(u, .060) if i < 2 else cinkot(u, .040, (1319, 1760, 2637))
    kolecka(a - .3, a + 1.2, .035), pokrik(S(25, "vyzkoušel") + .1, .010, .5)
    a, b = Z(26) + .2, S(26, "nahrávat") - .1
    plosina(a, b, .020, 300, 2200)                                  # televize v pozadí
    for i in range(3):
        u = a + (b - a) * (i + .4) / 3
        dopad(u, .20, 120, .16), latka(u, .12, .05), cinkot(a + (b - a) * i / 3, .014, (1568,))
    for i in range(int((b - a) / .42)):
        mlask(a + .2 + i * .42, .020, 1)
    cvak(b + .1, .12, 900), cinkot(b + .2, .028)
    a, b = S(27, "dva"), S(27, "týdny")
    for i in range(14):
        tuzka(a - .35 + .75 * i / 14, a - .35 + .75 * i / 14 + .045, .034)
    for i in range(7):
        tuzka(b - .25 + .4 * i / 7, b - .25 + .4 * i / 7 + .045, .034)
    a, b = S(28, "lajky"), S(28, "komentáře")
    lup(a - .05, .10, 500, 1200)
    for i in range(12):
        lup(a + .05 + i * .10, .035, 700 + 40 * i, 1200 + 60 * i)
    psani(S(28, "piš"), b + .5, .045)
    for i in range(4):
        lup(b - .15 + .13 * i, .070, 380 + 60 * i, 800 + 80 * i)
    z = S(28, "živý")
    tlukot(S(28, "vidět"), z + 1.6, .16), kolecka(z + .1, z + .45, .06), cinkot(z + .08, .034, (1047, 1319, 1568)), pokrik(z + .3, .020, .8), beh(z + .4, Z(29) - .2, .035, 22)
    z = S(29, "pod") + .3
    svist(z - .40, .34, .06), dopad(z, .30, 170, .14), cinkot(z + .03, .036, (1319, 1760, 2093, 2637))
    for i in range(8):
        lup(z + .1 + i * .09, .030, 800 + 50 * i, 1300 + 60 * i)


def rada3():
    plosina(Z(30), K[4], .012, 50, 220), cvrcci(Z(30), Z(33), .0022)
    z = S(31, "nechytne") - .1
    cvak(z - .04, .22, 900), motor(z, z + .66, .14, .06), prd(z + .55, .30, .08), dopad(z + .72, .50, 62, .4), rana(z + .72, .05, 700), sykot(z + .75, 1.1, .035)
    for u in np.arange(Z(32) + .1, Z(33) - .3, .5):
        rana(u, .045, 2300), rana(u + .17, .022, 2700)
    for sl, f in (("TikTok", 1.), ("Instagram", .8)):
        z = S(32, sl) - .15
        svist(z + .35, 1.5, .10, 200, 2600)
        x = cas(1.9)
        add(efekty, z + .2, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f * (150 - 45 / (1 + np.exp(-(x - .95) * 6)))) / SR)) * np.sin(np.pi * x / 1.9) ** 2, .045)
    z = S(33, "zasekne")
    motor(Z(33) + .5, z, .15, .5), nahani_(Z(33) + .9, z - Z(33) - .9, .020, 260, 780)
    dopad(z, .42, 72, .35), rana(z, .10, 620), rana(z + .02, .06, 1240), dopad(z + .5, .25, 92, .2), rana(z + .5, .04, 700), vrz(z + .15, .5, .05, 180, 90)
    motor(z, Z(34) - .1, .055, .1), cvak(z + .8, .12), cvak(z + 1.7, .12)
    z = S(34, "sto")
    lup(z - .30, .10, 340, 800), cinkot(z, .034, (1568, 2093, 2637))
    vitr(Z(35), Z(36) - .1, .085), cvrcci(Z(35) + .8, Z(36) - .1, .006)
    for u in np.arange(S(35, "čtyřicet") - .2, S(35, "čtyřicet") + 1.8, .34):
        latka(u, .13, .025, 700, 3500)
    z = S(36, "smazal") + .12
    svist(z - .42, .40, .09), dopad(z, .30, 210, .2), rana(z, .09, 880), rana(z + .06, .05, 1320), rana(S(36, "změnil") - .03, .05, 990), lup(S(36, "změnil") + .02, .10, 300, 700), svist(S(36, "změnil") + .16, .28, .05), svist(S(36, "název") + .04, .2, .06), lup(S(36, "název") + .30, .07, 500, 900)
    z, a = S(36, "znovu"), S(36, "a", 1) - .02
    for i, u in enumerate((a - .9, a - .6, a - .3)):
        bip(u, 660, .09, .045)
    motor(z, a, .09, .25)
    b = S(36, "bylo") - .05
    motor(a, Z(37) + .2, .24, .06), dopad(a, .45, 44, .6), svist(b - .5, 1.0, .10, 200, 3000), nahani_(a, b - a + .8, .030, 180, 900)
    for i, n in enumerate((62, 66, 69, 74, 78, 81, 86)):
        add(efekty, b + .15 + i * .07, skrinka(nota(n), 1.6), .040)
    for i, u in enumerate(np.arange(b + .1, S(36, "milionů") + .2, .06)):
        cvak(u, .025, 1200 + 20 * i)
    cinkot(S(36, "milionů") + .25, .045, (2093, 2637, 3136, 4186)), pokrik(S(36, "milionů") + .3, .018, .9)
    for sl, f in (("dvou", 500), ("smazat", 420), ("znovu", 700)):
        lup(S(37, sl), .11, f * .7, f * 1.5)
    z = Z(38) + .12
    svist(z - .22, .22, .10), dopad(z, .36, 180, .2), rana(z, .12, 980), rana(z + .05, .07, 1460), rana(z + .16, .04, 985)
    for i, u in enumerate((Z(39) + .3, Z(39) + 1.3)):
        latka(u, .28, .055, 1200, 7000)
    z = S(39, "spam")
    for i in range(3):
        lup(z + .02 + .05 * i, .10, 340, 620), rana(z + .02 + .05 * i, .06, 1500 + 170 * i)
    for u in np.sort(rng.uniform(z + .35, Z(40) - .15, 15)):
        rana(u, rng.uniform(.03, .08), rng.uniform(1200, 2100)), dopad(u, .06, 260, .08)
    lup(S(40, "kterému") - .1, .06, 400, 700), cinkot(S(40, "kterému") + .1, .022, (1319, 1760)), latka(S(40, "rozhodně") - .1, .2, .04)


def rada4():
    plosina(Z(41), K[5], .010, 90, 420)
    z = S(41, "tagy") - .15
    lup(z, .13, 320, 800)
    for u in np.arange(z + .1, z + .7, .11):
        latka(u, .09, .035, 1500, 7000)
    a = S(42, "vyplníš")
    psani(a - .1, S(42, "nahrávání") + .4, .055)
    for i in range(2):
        lup(S(42, "nevidí") - .15 + .12 * i, .085, 420, 900)
    a, b = S(43, "tři") - .2, S(43, "tři", 1) - .1
    for i in range(3):
        kolecka(a + i * .34, a + i * .34 + .24, .075), dopad(a + i * .34 + .27, .17, 130, .12)
        for j in range(4 if i == 1 else 3):
            lup(b + .10 * j + .16 * i, .045, 520 + 90 * j, 900 + 110 * j)
    for i, u in enumerate((S(45, "animovaná") - .1, S(45, "vtipná") - .1, S(45, "kočka", 3) - .1)):
        svist(u, .20, .07, 700, 5200), plesk(u + .22, .15), kocka(u + .30, (520 + 60 * i, 640 + 80 * i, 430), .20, .07 + .02 * i)
    hlasek(S(45, "padá") + .75, (230, 200, 170), .6, .055, (900, 1900), .7), tuzka(S(45, "padá") - .1, S(45, "padá") + .5, .040)
    for sl in ("animace", "zvířata", "humor"):
        lup(S(46, sl) - .12, .10, 360, 820), cvak(S(46, sl) + .02, .07)
    a, do = S(47, "viral") - .35, E(47) + .1
    kolecka(Z(47) + .2, a - .2, .035), dopad(a - .2, .16, 150, .15)
    add(efekty, a, sum_(do - a + .5, 1100, 7000) * obal(do - a + .5, .15, .4), .085)
    for u in np.sort(rng.uniform(a + .3, do + .5, 46)):
        cvak(u, rng.uniform(.02, .055), rng.uniform(900, 2300))
    kocka(a + 1.5, (430, 520, 380), .35, .10), latka(do + .3, .4, .05)
    a = S(48, "zhlédnutí") - .3
    nahani_(a, E(48) + .3 - a, .026, 300, 1050), sykot(a, .7, .030)
    a = S(49, "otevřeš") - .1
    latka(a, .34, .085, 1100, 7000), dopad(a + .30, .10, 190, .1)
    P = [S(49, "od") + .05, S(49, "tagů") + .02, S(49, "moc"), S(49, "čekat"), S(49, "nemáš") - .02]
    for i, u in enumerate(P[:4]):
        sykot(u, .30, .075), prd(u, .16, .055)
    pad_hvizd(P[4], .40, .060, 1100, 300), prd(P[4], .42, .07), dopad(P[4] + .41, .42, 70, .35), vrz(P[4] + .41, .3, .07, 160, 110), kocka(P[4] + .55, (620, 760, 420), .26, .10)
    a = S(50, "slov") - .3
    for i in range(3):
        lup(a + i * .34, .085, 420, 860), tuzka(a + i * .34 + .5, a + i * .34 + .75, .025)
        u = S(50, "chyby") - .35 + .22 * i
        svist(u, .36, .045), dopad(u + .40, .16, 170, .1), cinkot(u + .42, .016, (1568 + 260 * i,))
    n, z = S(51, "názvu") + .1, S(51, "začátku") + .1
    for i, u in enumerate(np.arange(S(51, "zabere"), S(51, "ale"), .22)):
        cvak(u, .060, 1900 if i % 2 else 1500)
    pad_hvizd(n - .32, .30, .035, 900, 420), dopad(n, .40, 86, .25), vrz(n, .24, .06), pad_hvizd(z - .32, .30, .035, 800, 340), dopad(z, .40, 62, .35), vrz(z, .3, .05, 260, 160), svist(z + .06, .5, .09, 700, 6000)
    for i in range(6):
        latka(z + .15 + i * .10, .12, .035, 1400, 7000)


def rada5():
    plosina(Z(52), K[6], .012, 70, 330)
    z, a = S(52, "překvapí") + .1, S(53, "moc") - .1
    rana(z - .05, .06, 1800), svist(z - .05, .4, .07), cinkot(z + .10, .036, (1319, 1568, 2093, 2637))
    for i in range(9):
        lup(a + .06 * i, .055, 380 + 45 * i, 700 + 70 * i)
    a, m_, v = S(54, "jedno") - .35, S(54, "míň") - .15, S(54, "víc") - .2
    for i in range(7):
        lup(a + i * .15, .060, 420 + 40 * i, 760 + 60 * i)
    svist(m_ - .5, .3, .06), latka(m_ - .28, .16, .08), mlask(m_ + .15, .055, 3, .14), bzz(m_ + .02, .055)
    for j in range(3):
        plesk(v + .09 * j, .055)
    bzz(v + .28, .055)
    a, b = S(55, "pět") - .55, S(55, "musí") - .1
    for i in range(5):
        rana(a + i * .13 + .30, .075, 2300 + 210 * i), dopad(a + i * .13 + .30, .08, 230, .08)
    serva(b, Z(56) - .15, .045, .24)
    for u in np.sort(rng.uniform(b, Z(56) - .2, 12)):
        rana(u, .022, rng.uniform(2300, 3500))
    d, s_, c, k_ = S(56, "dobré") - .15, S(56, "špatné") - .15, S(56, "nezbude") - .1, S(56, "nerozjede")
    cinkot(d, .026, (1568, 2093)), hlasek(s_ + .05, (240, 200, 150), .40, .045, (700, 1200))
    for u in np.arange(s_ + .55, c + .4, .22):
        vrz(u, .14, .055, 150, 190), serva(u, u + .05, .03)
    for u in np.arange(s_, c + .45, .25):
        cvak(u, .040, 1900)
    for i in range(9):
        rana(c + .5 + i * .055, .075, 2900)
    dopad(k_ + .02, .30, 78, .25), pad_hvizd(k_ + .15, .5, .040, 520, 200)
    a, z = S(57, "jednoho"), S(57, "sto") + .1
    for i in range(6):
        u = a + (z - a) * i / 5
        lup(u, .080, 300 + 70 * i, 520 + 110 * i), add(efekty, u, skrinka(nota((60, 62, 64, 67, 69, 72)[i] + 12), .8), .045)
    fanfara(z + .10, .050), pokrik(z + .25, .022, 1.0), cinkot(z + .05, .030)
    latka(Z(58) + .3, .3, .06, 1200, 7000)
    z = S(58, "odbytá") - .1
    vrz(S(58, "nejsou"), .5, .045, 190, 130)
    for i in range(3):
        plesk(z + .10 * (2 - i) + .34, .13), dopad(z + .10 * (2 - i) + .36, .16, 110, .16)
    lup(z + .75, .06, 700, 420), hlasek(z + .5, (330, 280, 220), .5, .045, (700, 1300))
    a, b = S(60, "jedno") - .2, S(60, "pět") - .2
    cinkot(a + .05, .040, (1047, 1319, 1568, 2093, 2637)), dopad(a, .18, 120, .2)
    for i in range(5):
        lup(b + .09 * i, .060, 420, 800), pad_hvizd(b + 1.05 + .06 * i, .22, .024, 620, 260)
    t0, t1 = Z(61) - .1, K[6] if len(ZAC) > 64 else Z(62)
    plosina(t0, t1, .040, 45, 140), tikani(t0 + .1, t1 - .2, .045)
    a, b, c = S(62, "šest") - .1, S(62, "dva") - .2, S(62, "deset") + .1
    bzz(a, .045), cvak(b, .10), nahani_(b + .2, c - b, .030, 240, 960), sykot(b + .2, c - b + .2, .020), cinkot(c + .28, .050, (2093, 2637, 3136)), rana(c + .28, .09, 2600), pokrik(c + .35, .016, .7), mnau(c + .7, .09, .3, (560, 760, 640))
    z = S(63, "nech") - .1
    latka(z, .28, .11), dopad(z + .24, .10, 160, .1), kroky(z + .4, z + 1.2, .05)


def rada6():
    plosina(Z(64), Z(73), .014, 50, 260), cvrcci(Z(64), Z(73), .0018)
    for i in range(5):                                              # auta v dálce
        svist(Z(64) + 2 + i * 6.1, 2.6, .012, 90, 600)
    neon(Z(64) + .05, 1.6, .025)
    a, z = S(64, "hashtagy") - .1, S(65, "Nedávej") - .15
    for i in range(4):
        vrz(a + i * .32, .22, .042, 230, 170)
    pad_hvizd(z + .34, .80, .070, 1300, 260), dopad(z + 1.16, .50, 56, .5), rana(z + 1.16, .12, 760), rana(z + 1.18, .08, 1140), kocka(z + 1.20, (760, 1050, 700), .24, .16)
    for u in np.sort(rng.uniform(.05, .8, 11)):
        rana(z + 1.16 + u, .05 * (1.1 - u), rng.uniform(3200, 6000))
    klapky(z + 1.16, .75, .055)
    a, z, o_ = S(66, "jen"), S(66, "vzbudit") - .15, S(66, "zvědavost") - .05
    for i in range(4):
        cvak(a + .24 * i, .11, 1100), lup(a + .24 * i, .045, 420 + 70 * i, 700 + 90 * i)
    klapky(z, .75, .065), beh(z + .1, z + 1.4, .045, 26)
    for i, n in enumerate((52, 58, 64)):                            # oči ve tmě
        add(efekty, o_ + .02, trem(nota(n), 1.3), .040)
    cinkot(o_, .020, (2794, 2960)), hlasek(o_ + .35, (74, 86, 78), .9, .070, (420, 900), .85)
    B = [S(67, "videí"), S(67, "skoro"), S(67, "nedává") - .1]
    serva(Z(67) - .05, B[0], .040), serva(B[0] + .55, B[1] + .15, .040), serva(B[1] + .55, B[2] + .15, .040)
    for i, b in enumerate(B):
        lup(b + .1, .080, 480 + 60 * i, 900 + 90 * i)
    z = S(67, "krátkých") - .05
    tuzka(z, z + .5, .055), bzz(z + .5, .055)
    a, z = S(68, "v"), S(68, "nemá") - .05
    for u in np.arange(a, z, 1 / 12):
        cvak(u, .050, 1300)
    cinkot(z, .034, (1319, 1047)), lup(S(68, "vůbec") - .1, .09, 360, 700)
    for u in np.arange(Z(69), S(69, "napiš") - .1, .29):
        neon(u, .10, .018)
    z = S(70, "Tohle") - .25
    klapky(z, .75, .070), bip(z - .30, 2350, .16, .030), beh(z + .35, z + 2.2, .055, 40), pokrik(z + 1.5, .014, .9)
    zv = E(70) - .12
    vrz(zv - .50, .40, .055, 520, 700), pad_hvizd(zv, .36, .040, 1300, 620), rozbiti(zv + .40, .33), mnau(zv + .95, .11, .34, (620, 760, 600))
    vitr(Z(71) - .1, S(71, "zaujalo"), .040), davu(S(71, "zaujalo"), Z(72) - .1, .010), pokrik(S(71, "víc"), .014, .7)
    for sl, d in (("dej", 0), ("popisku", -.05), ("tři", -.10)):
        svist(S(72, sl) + d, .34, .040), dopad(S(72, sl) + d + .42, .22, 170, .12), rana(S(72, sl) + d + .42, .025, 900)
    z = S(72, "stačí") + .05
    svist(z, .30, .05), dopad(z + .32, .20, 130, .15), hlasek(z + .6, (72, 84, 76), 1.0, .075, (420, 900), .85), serva(z + .25, z + .95, .050), pad_hvizd(z + 1.1, .4, .030, 480, 220)


def trem(f, d):
    x = cas(d)
    return sum(np.sin(2 * np.pi * f * h * x) / h ** 1.2 for h in range(1, 7)) * (.55 + .45 * np.sin(2 * np.pi * 13 * x)) * obal(d, .10, .35) * .5


def bonus():
    a, b = Z(73), Z(78)
    plosina(a - .1, b, .022, 45, 200), plosina(a - .1, b, .010, 700, 2600)
    for i, n in enumerate((76, 72, 67)):                            # staniční gong
        for j, g in enumerate((1, .35, .15)):
            add(efekty, a - .55 + i * .30 + j * .11, skrinka(nota(n), 1.6), .060 * g)
    svist(a + 2.0, 3.0, .040, 60, 500)                              # vzdálená souprava
    klapky(S(73, "protože") - .1, .22, .05), klapky(S(73, "roku") - .1, .22, .05), lup(S(73, "věc") - .1, .05), cinkot(S(73, "roku"), .018, (1047, 880))
    klapky(S(74, "března") - .1, .25, .05), klapky(S(74, "počítá") - .1, .22, .05)
    for i, p in enumerate((S(74, "hned"), S(74, "jak") + .15, S(74, "spustí"), S(74, "spustí") + .35)):
        cvak(p - .05, .17, 700), rana(p - .04, .05, 1300), cinkot(p + .02, .032, (1760, 2349)), kroky(p - .75, p - .1, .045, .21)
    z = S(75, "přejede") + .22
    kolecka(z - 1.1, z + .9, .15), svist(z - .35, .7, .20, 250, 3600), cvak(z, .22, 600), rana(z, .10, 1100), latka(z + .1, .5, .05, 1400, 7000), cinkot(z + .22, .036, (1760, 2349))
    cinkot(S(75, "započítá") + .1, .024, (1760, 2349))
    beh(Z(76) + .1, S(76, "ale"), .035, 16)
    o_ = S(76, "kolik")
    for i in range(3):
        lup(o_ + .15 * i, .090, 460 + 110 * i, 860 + 170 * i)
    nahani_(Z(77), 1.7, .018, 260, 620), cinkot(Z(77) + 1.75, .032, (1568, 2093))


def zaver():
    plosina(Z(78) - .2, KONEC, .010)
    a, b, z = S(79, "ozval") - .1, S(79, "deset") - .2, S(79, "nejde") - .1
    for u in (a, a + .16, a + .32):
        bip(u, 1319, .10, .030), bip(u + .08, 1568, .07, .024)
    for i in range(10):
        dopad(b - .46 + .05 * i, .085, 170, .08), cvak(b - .46 + .05 * i, .06, 1000 + 50 * i)
    lup(S(79, "divil") - .1, .085, 420, 900)
    a, z = S(80, "pět") - .3, S(80, "nevyšlo") + .10
    for u in np.sort(rng.uniform(Z(80), a + .35, 75)):
        dopad(u, rng.uniform(.02, .06), rng.uniform(140, 260), .07), cvak(u, rng.uniform(.01, .04), rng.uniform(800, 1500))
    cinkot(a + .3, .034, (1319, 1568, 2093)), svist(z - .55, .5, .07), plesk(z, .20), dopad(z + .75, .16, 130, .15)
    klapka(S(81, "nevzdávám") - .02, .34), mnau(S(81, "nevzdávám") + .22, .15, .62, (470, 700, 560, 380))
    a, b = S(82, "jednu") - .1, S(82, "udělej") - .1
    for i in range(6):
        latka(Z(82) - .08 + .04 * i, .07, .05, 1500, 7500)
    plesk(a, .11), plesk(a + .26, .08), svist(b, .40, .09), cinkot(b + .38, .038, (1319, 1760, 2217, 2637))
    for sl, f in (("kolik", 420), ("co", 520)):
        lup(S(83, sl) - .1, .12, f, f * 2)
    z = S(84, "odběr") - .05
    dopad(z, .16, 210, .1), cvak(z, .20, 800), cinkot(z + .10, .060, (2093, 2093)), cinkot(z + .32, .045, (1568, 1568))
    # tma: cvakne vypínač, kocour skočí, nikdo to netočí
    cvak(VYPNUTO - .06, .30, 700), dopad(VYPNUTO - .05, .12, 170, .08), cvrcci(VYPNUTO + .1, KONEC, .010), tikani(VYPNUTO + .4, KONEC - .2, .040)
    vrz(PAD0 - .42, .30, .035, 240, 320), svist(PAD0, .5, .06), pruzina(PAD1, .20, 130), dopad(PAD1, .28, 92, .3), mnau(PAD1 + .62, .17, .42, (520, 760, 640))
    for z in (PAD1 + 1.7, *(KLID + .3 + i * 1.05 for i in range(5))):  # spokojené předení
        hlasek(z, (70, 82, 74), .85, .070, (420, 900), .85)
    pizz_(PAD1 + 1.25, (72, 76, 79, 84), .11, .12)
    # kroky na chodbě, skok zpátky na skříň, dveře, nakouknutí
    kroky(NAVRAT + .10, NAVRAT + 1.1, .05, .30), kroky(NAVRAT + 1.2, NAKUK - .25, .09, .28)
    vrz(SKOK - .18, .14, .03, 200, 260), svist(SKOK, .55, .07), dopad(SKOK + .72, .20, 118, .2), latka(SKOK + .80, .22, .05)
    cvak(NAKUK - .26, .16, 900), vrz(NAKUK - .20, .34, .045, 180, 300), latka(NAKUK, .22, .05)
    pizz_(NAKUK + 1.05, (64, 63), .12, .20)
    vrz(NAKUK + 2.36, .28, .040, 290, 180), dopad(NAKUK + 2.70, .20, 130, .12), kroky(NAKUK + 2.95, NAKUK + 4.1, .045, .30)
    cinkot(NAKUK + 3.62, .045, (2093, 2637))


# ============================================================================ složení
def hudba_po_kapitolach():
    """Každou kapitolu srovná na stejnou hlasitost a přechody změkčí."""
    vse = np.zeros(N)
    Ck = [(0., K[1], ukulele, 1.), (Z(6) - .1, K[2], arena, 1.), (Z(23) - .1, K[3], plizeni, 1.), (Z(30) - .1, K[4], vesmir, 1.05), (Z(41) - .1, K[5], dilna, 1.), (Z(52) - .1, K[6], valcik, 1.),
          (Z(64) - .1, Z(73) - .7, ragtime, 1.), (Z(73) + .2, Z(78) - .15, chuze, 1.), (Z(78) - .1, VYPNUTO - .1, ukulele, 1.), (KLID, KONEC - .5, ukulele, .55)] + [(t0, t0 + KARTA + .1, None, .9) for t0 in K.values()]
    for t0, t1, fn, q in Ck:
        hudba[:] = 0
        fn(t0, t1) if fn else napeti(t0, {round(v, 3): n for n, v in K.items()}[round(t0, 3)])
        a, b = int(t0 * SR), min(N, int((t1 + .30) * SR))
        seg = hudba[a:b].copy()
        r = efektivni(seg)
        ob = np.minimum(1, np.arange(len(seg)) / (.12 * SR)) * np.minimum(1, np.arange(len(seg))[::-1] / (.32 * SR))
        vse[a:b] += seg * ob * (.040 * q / r)
    # poslední akord přesně na zvonek
    z = S(84, "odběr") + .05
    hudba[:] = 0
    for i, n in enumerate((60, 64, 67, 72, 76)):
        add(hudba, VYPNUTO - .75 + i * .02, _str(n, 1.4), .10)
    vse += hudba * .8
    hudba[:] = vse
    return z


def nahraj_hlas():
    """Věty na stejnou hlasitost; megafon, trouba a hala metra mají vlastní zabarvení, srozumitelnost zůstává."""
    for i, v in enumerate(VETY):
        f = os.path.join(HERE, "rady_hlas", f"v{i:03d}.mp3")
        if not os.path.exists(f):
            print("CHYBÍ HLAS", i, v["text"][:40])
            continue
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
        a = a * np.clip(.13 / efektivni(a), .4, 2.6)
        if i == 70:                                                 # Marmodl volá do megafonu
            q = band(a, 450, 3600)
            a = .55 * a + .10 * np.tanh(q * 5)
        if i == 61:                                                 # slyšíme ho zevnitř trouby
            a = .45 * a + .55 * band(a, 60, 2100) * np.abs(a).max()
        if 73 <= i <= 77:                                           # krátké odrazy od kachlíků
            q = band(a, 200, 3800) * np.abs(a).max()
            b = np.zeros(len(a) + int(.16 * SR))
            b[:len(a)] = a
            for d, g in ((.023, .13), (.041, .10), (.067, .075), (.101, .05), (.143, .03)):
                j = int(d * SR)
                b[j:j + len(q)] += q * g
            a = b
        add(hlas, ZAC[i], a, 1)
    hlas[:] = np.tanh(hlas * 1.55) / 1.55


def krabice(x, d):
    """Klouzavý průměr o šířce d sekund."""
    n = int(d * SR)
    c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2)))
    return (c[n:] - c[:-n])[:len(x)] / n


def stopy():
    """Hlas, podklad (hudba + efekty už ztlumené pod řečí) a kde se mluví."""
    uvod(), karty(), rada1(), rada2(), rada3(), rada4(), rada5()
    rada6(), bonus(), zaver()
    fx = efekty.copy()
    hudba_po_kapitolach()
    nahraj_hlas()
    ob = np.clip(krabice(np.abs(hlas), .16) / .022, 0, 1)           # sidechain: jakmile někdo mluví, hudba i efekty ustoupí
    ob = krabice(ob, .20)
    hu, fx = hudba * (1 - .62 * ob) * .95, np.tanh(fx * .85 * 1.2) / 1.2 * (1 - .58 * ob)
    return hlas, hu, fx, ob


def main(vystup):
    hl, hu, fx, ob = stopy()
    podklad = hu + fx
    mix = hl + podklad
    mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))
    e = lambda x, m: 20 * np.log10(max(1e-9, np.sqrt(np.mean(x[m] ** 2))))
    rec = ob > .8
    print(f"hlas {e(hl, rec):.1f} dB, podklad pod řečí {e(podklad, rec):.1f} dB (rozdíl {e(hl, rec) - e(podklad, rec):.1f}), hudba {e(hu, rec):.1f}, podklad mimo řeč {e(podklad, ob < .1):.1f} dB")
    surovy = vystup.replace(".wav", "_surovy.wav")
    with wave.open(surovy, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(mix / np.abs(mix).max() * .9, -1, 1) * 32767).astype("<i2").tobytes())
    zisk, lim = 0., f"aresample={4 * SR},alimiter=limit=0.76:level=0:attack=2:release=60,aresample={SR}"
    for _ in range(3):
        zisk += -14 - hlasitost(surovy, f"volume={zisk}dB,{lim},")[0]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", surovy, "-af", f"volume={zisk}dB,{lim}", "-ac", "2", "-ar", str(SR), vystup], check=True)
    print("HLASITOST LUFS, špička:", hlasitost(vystup, ""), "délka", KONEC)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "rady_out"), exist_ok=True)
    main(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "rady_out", "zvuk.wav"))
