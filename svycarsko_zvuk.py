"""
Zvuk filmu „What if you were born in Switzerland, in 1930?“ – všechno vyrobené výpočtem: hrací skříňka, smyčce, bubny a zvonce masek, vítr, kroky, dav, statek, rádio.
python svycarsko_zvuk.py výstup.wav     (vedle uloží stopy _hlas, _hudba, _efekty a vypíše hlasitosti)
"""
import json
import os
import subprocess
import sys
import wave

os.environ["DELKA"] = "60"
import numpy as np

import zvuk_jadro as Z
from zvuk_jadro import SR, N, add, cas, cvak, davu, dopad, efekty, hlas, hlasek, hudba, latka, nota, obal, rana, rng, skrinka, sum_, svist, vrz

HERE = os.path.dirname(os.path.abspath(__file__))
ZAC = {v["klic"]: v["slova"] for v in json.load(open(HERE + "/svycarsko_hlas/slova.json"))}
S = lambda k, i: ZAC[k][i][0]                                  # začátek slova


def dozvuk(x, d=1.6, lo=180, hi=4200, seed=5):
    """Dozvuk prostoru: skládání s doznívajícím šumem."""
    r = np.random.default_rng(seed)
    n = int(d * SR)
    ir = r.normal(size=n) * np.exp(-np.arange(n) / SR * 6.9 / d)
    f = np.fft.rfft(ir, 2 ** int(np.ceil(np.log2(len(x) + n))))
    fr = np.fft.rfftfreq(2 * (len(f) - 1), 1 / SR)
    f *= np.clip((fr - lo * .5) / (lo * .5), 0, 1) * np.clip((hi * 1.6 - fr) / (hi * .6), 0, 1)
    y = np.fft.irfft(np.fft.rfft(x, 2 * (len(f) - 1)) * f)[:len(x)]
    return y / max(1e-9, np.sqrt(np.mean(ir ** 2)) * np.sqrt(n)) * .5


# ---------------------------------------------------------------------------- nástroje
def krabicka(t, n, gain, d=2.0, pozpatku=False):
    """Stará hrací skříňka: lehce rozladěná, ťuknutí hřebenu; umí hrát i pozpátku."""
    f = nota(n) * 2 ** (rng.normal(0, 5) / 1200)
    x = cas(d)
    s = (np.sin(2 * np.pi * f * x) + .55 * np.sin(2 * np.pi * f * 1.004 * x + 1)) * np.exp(-x * 2.1) + .30 * np.sin(2 * np.pi * f * 3.99 * x) * np.exp(-x * 8) + .14 * np.sin(2 * np.pi * f * 6.27 * x) * np.exp(-x * 15)
    s[:int(.006 * SR)] += sum_(.006, 2000, 9000) * .25
    if pozpatku:
        s = s[:int(.62 * SR)][::-1] * np.linspace(0, 1, int(.62 * SR)) ** .5
        t -= .62
    add(hudba, t, s * np.minimum(1, x[:len(s)] * 900), gain)


def smycce(t, d, tony, gain, nab=.8, dob=.8, tma=1.35, tremolo=0.):
    """Temné smyčce: tři mírně rozladěné hlasy na tón, tma = útlum výšek."""
    x = cas(d)
    y = np.zeros(len(x))
    for n in tony:
        for j in range(3):
            f = nota(n) * 2 ** ((j - 1) * 6 / 1200)
            ph = 2 * np.pi * np.cumsum(f * (1 + .0028 * np.sin(2 * np.pi * (4.3 + .5 * j) * x + n + j))) / SR + rng.uniform(0, 6)
            y += sum(np.sin(ph * h) / h ** tma for h in range(1, 14) if f * h < 5200)
    y = y / (3 * len(tony)) + .05 * sum_(d, 300, 1800)
    if tremolo:
        y *= .55 + .45 * np.abs(np.sin(np.pi * tremolo * x)) ** .6
    add(hudba, t, y * obal(d, nab, dob), gain)


def sbor(t, d, tony, gain, nab=1.2, dob=.9):
    """Sbor beze slov: hlasivkový tón s formanty „a“ a „o“."""
    x = cas(d)
    y = np.zeros(len(x))
    for n in tony:
        for j in range(4):
            f = nota(n) * 2 ** (rng.normal(0, 7) / 1200)
            ph = 2 * np.pi * np.cumsum(f * (1 + .005 * np.sin(2 * np.pi * rng.uniform(4.4, 5.6) * x + rng.uniform(0, 6)))) / SR + rng.uniform(0, 6)
            y += sum(np.sin(ph * h) * (np.exp(-((f * h - 560) / 260) ** 2) + .55 * np.exp(-((f * h - 1020) / 280) ** 2) + .16 * np.exp(-((f * h - 2500) / 500) ** 2) + .02) for h in range(1, 22) if f * h < 4200)
    y = y / np.abs(y).max() + .03 * sum_(d, 1500, 5000)
    add(hudba, t, y * obal(d, nab, dob), gain)


def buben(t, gain, f=58, d=.75):
    """Velký rámový buben: klesající tón a plesk blány."""
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-x * 26))) / SR
    add(hudba, t, np.sin(ph) * np.exp(-x * 6.5) + .35 * np.sin(ph * 1.59) * np.exp(-x * 12) + sum_(d, 160, 1500) * np.exp(-x * 48) * .5, gain)


def srdce(t, gain):
    for q, g in ((0, 1), (.23, .7)):
        x = cas(.35)
        add(hudba, t + q, np.sin(2 * np.pi * 50 * x * (1 - .35 * x)) * np.exp(-x * 13) + sum_(.35, 60, 220) * np.exp(-x * 24) * .4, gain * g)


# ---------------------------------------------------------------------------- efekty
def vitr(t0, t1, gain, hvizd=.25, seed=0):
    """Vítr: tři pásma, která nezávisle sílí a slábnou; hvizd = pískání ve škvírách."""
    d = t1 - t0
    x = cas(d)
    r = np.random.default_rng(40 + seed)
    y = np.zeros(len(x))
    for lo, hi, a in ((70, 260, 1.), (260, 700, .55), (700, 1700, .22)):
        k = np.interp(x, np.arange(0, d + 1, .55), r.uniform(.35, 1, len(np.arange(0, d + 1, .55))))
        y += sum_(d, lo, hi) * k * a
    if hvizd:
        f = np.interp(x, np.arange(0, d + 1, .7), r.uniform(520, 1050, len(np.arange(0, d + 1, .7))))
        k = np.interp(x, np.arange(0, d + 1, .45), r.uniform(0, 1, len(np.arange(0, d + 1, .45))) ** 2)
        y += np.sin(2 * np.pi * np.cumsum(f + 9 * sum_(d, 1, 14)) / SR) * k * hvizd * .5
    add(efekty, t0, y * obal(d, min(.25, d / 4), min(.25, d / 4)), gain)


def zvon(t, gain, f=196., d=3.6, kam=None):
    x = cas(d)
    y = sum(a * np.sin(2 * np.pi * f * h * x + h) * np.exp(-x * r) for h, a, r in ((.5, .8, .8), (1, 1, 1.1), (1.183, .75, 1.5), (1.506, .45, 1.9), (2, .7, 2.2), (2.514, .3, 3.2), (3.01, .25, 4), (4.17, .14, 6)))
    add(efekty if kam is None else kam, t, y * np.minimum(1, x * 500) + sum_(d, 900, 5000) * np.exp(-x * 60) * .3, gain)


def zvonec(t, gain, f=410.):
    """Plechový kravský zvonec: nesouladné tóny, krátký dozvuk, srdce o plech."""
    x = cas(.55)
    y = sum(a * np.sin(2 * np.pi * f * h * x + 2 * h) * np.exp(-x * r) for h, a, r in ((1, 1, 9), (1.52, .8, 11), (2.13, .6, 14), (2.87, .45, 18), (3.71, .3, 24), (5.2, .2, 32)))
    add(efekty, t, y * np.minimum(1, x * 900) + sum_(.55, 1500, 7500) * np.exp(-x * 90) * .5, gain)


def snih(t, gain, d=.20):
    """Krok ve sněhu: křupnutí ve dvou vlnách."""
    x = cas(d)
    k = np.exp(-((x - .035) / .022) ** 2) + .8 * np.exp(-((x - .115) / .035) ** 2)
    zr = np.repeat(rng.uniform(.1, 1, int(d * 420) + 1), SR // 420)[:len(x)]
    zr = np.pad(zr, (0, len(x) - len(zr)), mode="edge")
    add(efekty, t, sum_(d, 700, 6500) * k * zr + np.sin(2 * np.pi * 84 * x) * np.exp(-x * 34) * .35, gain)


def bota(t, gain):
    """Těžká bota na prkně."""
    x = cas(.28)
    add(efekty, t, np.sin(2 * np.pi * 88 * x * (1 - .5 * x)) * np.exp(-x * 24) + sum_(.28, 180, 1500) * np.exp(-x * 46) * .55 + .16 * np.sin(2 * np.pi * 310 * x) * np.exp(-x * 40), gain)


def nadech(t, d, gain, lo=700, hi=3600):
    x = cas(d)
    add(efekty, t, sum_(d, lo, hi) * np.sin(np.pi * x / d) ** 1.5, gain)


def praseci(t, gain, d=.24):
    hlasek(t, (92, 118, 84), d, gain, (430, 1150), .85, 18)
    add(efekty, t, sum_(d, 260, 1500) * obal(d, .02, .08) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 31 * cas(d)))), gain * .5)


def zavreni(t, gain):
    """Plechové víko dosedne na krabici."""
    x = cas(.5)
    add(efekty, t, sum(np.sin(2 * np.pi * f * x) * a * np.exp(-x * r) for f, a, r in ((610, .7, 20), (1180, 1, 26), (1930, .7, 34), (3260, .5, 48))) + sum_(.5, 800, 7000) * np.exp(-x * 75) * .8 + np.sin(2 * np.pi * 120 * x) * np.exp(-x * 30) * .6, gain)


def radio(t0, t1, gain):
    """Staré rádio za zády: kousek valčíku v úzkém pásmu a šum."""
    d = t1 - t0
    b = np.zeros(int((d + 2) * SR))
    for i, n in enumerate((67, 72, 76, 74, 71, 67, 69, 72, 77, 76, 72, 67)):
        q = Z.housle(nota(n), .34)
        k = int(i * .27 * SR)
        b[k:k + len(q)] += q
        if i % 3 == 0:
            q = Z.pizz(nota((48, 43, 45, 48)[i // 3]), .5) * 1.2
            b[k:k + len(q)] += q
    b = Z.band(b[:int(d * SR)], 420, 2700) + sum_(d, 900, 4200) * .16
    add(efekty, t0, np.tanh(b * 1.6) * obal(d, .06, .08), gain)


def auto(t, d, gain):
    x = cas(d)
    k = np.exp(-((x - d * .5) / (d * .20)) ** 2)
    add(efekty, t, sum_(d, 70, 700) * k + .30 * sum_(d, 700, 3000) * k ** 2, gain)


# ---------------------------------------------------------------------------- partitura
def tema(t, doba, noty, gain, pozpatku=False):
    for n, d in noty:
        if n:
            krabicka(t, n, gain * (1 + rng.uniform(-.12, .12)), pozpatku=pozpatku)
        t += d * doba
    return t


A1 = [(81, 1), (84, 1), (88, 1), (87, 2), (83, 1), (84, 1), (81, 1), (80, 1), (81, 3)]                      # a moll s tritonem: ukolébavka, která nesedí
A2 = [(77, 1), (81, 1), (86, 1), (84, 2), (80, 1), (83, 1), (80, 1), (76, 1), (81, 3)]


def hudba_():
    # 1–2 náměstí: zvon, hluboké smyčce, skříňka
    zvon(0, .50, 98, 5.0, hudba)
    smycce(0, 6.0, (33, 40), .34, .05, .7), smycce(3.1, 2.9, (45, 51), .13, .8, .5)
    tema(.62, .60, A1[:-1], .115)
    buben(S("a2", 8), .55), smycce(S("a2", 8), .9, (33, 34), .20, .01, .7)
    # 3 světnice: samotná skříňka, tišeji a pomaleji; mince
    smycce(5.8, 3.0, (41, 48), .20, .5, .25), tema(6.05, .66, [(77, 1), (81, 1), (84, 2)], .095)
    # 4 dveře
    buben(9.02, .95, 46), smycce(8.92, 2.3, (29, 30, 41), .42, .02, .5, 1.15), srdce(9.72, .30), srdce(10.42, .34)
    # 5–6 dražba: srdce zrychluje, „in reverse“ = skříňka pozpátku, každá nabídka o stupeň níž
    smycce(11.1, 6.2, (33, 40), .30, .3, .15)
    for i, t in enumerate((11.35, 12.10, 12.82, 13.50)):
        srdce(t, .30 + .03 * i)
    tema(14.57, .235, [(81, 1), (80, 1), (76, 1)], .20, True), krabicka(15.42, 69, .20, pozpatku=True)
    for t, n in ((13.98, 57), (14.62, 53), (15.82, 45)):
        smycce(t, .55, (n, n - 12), .30, .008, .42, 1.1), buben(t, .34, 66)
    smycce(15.9, 1.36, (44, 45), .22, 1.0, .03, 1.2, 11)
    buben(17.27, 1.0, 42, 1.0)
    # 8 cesta: osamělá melodie
    smycce(18.15, 3.05, (38, 45), .28, .5, .4)
    for t, n, d in ((18.5, 65, .8), (19.25, 64, .6), (19.85, 60, .55), (20.35, 57, .85)):
        smycce(t, d + .25, (n,), .13, .12, .3, 1.5)
    # 9 stůl × chlév
    for i, n in enumerate((72, 76, 79, 76, 74, 71)):
        krabicka(21.15 + .27 * i, n, .075)
    smycce(21.1, 2.0, (48, 55, 64), .11, .3, .5), smycce(22.95, 2.2, (33, 39), .30, .5, .4)
    # 10 prasata, 11 dřina, 12 mráz
    smycce(25.1, 2.5, (45, 46), .17, .4, .1, 1.2, 9)
    smycce(27.6, 2.2, (31, 38), .28, .1, .3)
    for i in range(5):
        buben(27.72 + .444 * i, .34 if i % 2 else .46, 60, .4)
    smycce(29.75, 2.6, (88, 89), .040, .7, .6, 2.0), smycce(29.75, 2.6, (33,), .24, .5, .5), krabicka(30.05, 81, .08), krabicka(30.95, 80, .07), krabicka(31.75, 75, .07)
    # 13–14 masky: hluboký tón roste, pak bubny na šest osmin
    smycce(32.3, 2.0, (26, 33), .40, 1.6, .05, 1.2), smycce(33.3, 1.0, (44, 45, 50), .22, .95, .02, 1.1, 13)
    k = .192
    for i in range(int((37.82 - 34.27) / k)):
        a = (1., .28, .42, .80, .28, .50)[i % 6]
        buben(34.27 + i * k, .62 * a, 52 if i % 6 == 0 else 74, .42)
    for j, (a, b) in enumerate(((33, 40), (34, 41), (33, 40), (36, 43))):
        smycce(34.27 + j * .90, .92, (a, b, a + 12), .30, .02, .1, 1.05, 10.4)
    # 15 zuby
    buben(37.88, .9, 42, 1.1), smycce(37.95, 2.15, (26, 27), .38, .3, .06, 1.15), smycce(38.9, 1.2, (62, 63), .07, 1.0, .02, 1.6, 12)
    # 16 masky dolů: úleva
    smycce(41.1, 1.65, (41, 48, 57, 60), .22, .5, .5, 1.5), tema(41.43, .33, [(77, 1), (81, 1), (84, 1)], .10)
    # 17 ticho; po „one“ jediná rána
    buben(44.62, .60, 38, 1.2)
    # 18 zástup
    sbor(45.0, 3.55, (45, 52, 57, 60, 64), .30, 1.5, .5), smycce(45.0, 3.4, (33, 40), .30, 1.0, .5)
    # 19 tajemství: jen dvě noty skříňky, když zavře víko
    krabicka(48.62, 81, .07), krabicka(49.55, 80, .06), smycce(48.4, 3.0, (41, 48), .13, .8, .5)
    # 20 dnešek: týž zvon jako na začátku
    zvon(51.47, .34, 98, 4.0, hudba), smycce(51.5, 2.2, (33, 40, 48), .22, .3, .4)
    # 21 omluva
    smycce(53.5, 1.4, (41, 48, 57), .22, .4, .4, 1.4), smycce(54.44, 2.3, (36, 48, 55, 64), .24, .5, .5, 1.45)
    # 22 stíny dětí: ukolébavka se vrátí a nedohraje
    tema(56.62, .46, [(81, 1), (84, 1), (88, 1)], .11), sbor(57.9, 2.15, (57, 60, 64, 69), .17, .35, .35), smycce(56.6, 3.35, (33, 45), .24, .5, .3)
    tema(58.02, .46, [(87, 1.2), (83, .9), (84, 1)], .12), krabicka(59.30, 81, .15, .7)


def efekty_():
    V_ = vitr
    # 1–2
    V_(0, 5.9, .10, .12, 1), davu(0, 3.3, .020), davu(3.3, 5.5, .012), vrz(.55, .5, .018, 420, 520), vrz(2.2, .5, .014, 430, 500)
    latka(1.78, .35, .035), svist(4.36, .32, .050, 300, 2200), svist(5.02, .30, .055, 300, 2200), cvak(S("a2", 8) + .02, .16, 700)
    # 3 mince
    for i in range(3):
        cvak(7.28 + .07 * i, .018, 3400)
    for t, g in ((7.62, .13), (7.80, .07), (7.93, .045), (8.03, .035), (8.11, .025), (8.18, .02), (8.24, .015)):
        x = cas(.5)
        add(efekty, t, sum(np.sin(2 * np.pi * f * x) * a for f, a in ((3950, 1), (6310, .7), (8870, .4))) * np.exp(-x * 13), g)
    nadech(6.7, .5, .012)
    # 4 dveře, průvan, kroky
    vrz(8.86, .22, .10, 160, 300), dopad(9.04, .38, 74, .4), Z.plesk(9.05, .10), V_(9.0, 11.2, .17, .30, 2), svist(9.0, .6, .10, 200, 1800)
    for i in range(4):
        bota(9.30 + .42 * i, .10)
    # 5–6 dav a zvednuté ruce
    V_(11.0, 18.2, .075, .10, 3), davu(11.15, 13.7, .017), snih(11.6, .03), snih(12.9, .03)
    for t in (12.6, 13.1):
        latka(t, .3, .022)
    for t in (13.86, 14.36, 15.56):
        svist(t, .26, .055, 350, 2600)
    svist(14.12, .30, .05, 200, 1400), svist(15.08, .36, .05, 200, 1400)
    davu(16.0, 17.1, .012)
    dopad(17.27, .50, 60, .45), latka(17.27, .16, .10), nadech(17.42, .34, .05, 900, 4200)
    # 8 kroky dvou lidí ve sněhu
    V_(18.1, 21.2, .11, .18, 4)
    for i in range(7):
        snih(18.30 + .46 * i, .075, .22)
    for i in range(9):
        snih(18.22 + .337 * i, .040, .16)
    for i in range(5):
        vrz(18.45 + .63 * i, .16, .012, 640, 760)
    # 9 lžíce o misky a vedle chlév
    for t in (21.28, 21.75, 22.02, 22.45, 22.78):
        rana(t, .030, rng.uniform(2300, 3300))
    davu(21.1, 22.6, .007), add(efekty, 21.1, sum_(2.2, 90, 420) * obal(2.2, .1, .5), .018)
    V_(22.9, 25.2, .075, .15, 5), zvonec(23.62, .050, 330), zvonec(24.20, .028, 335), nadech(23.9, .8, .040, 150, 900), nadech(24.66, .45, .022)
    # 10 prasata a koryto
    for t, g in ((25.18, .060), (25.52, .045), (25.95, .055), (26.95, .050), (27.28, .040)):
        praseci(t, g, rng.uniform(.17, .28))
    latka(25.70, .5, .030, 300, 2600), Z.dopad(25.78, .07, 180, .1), svist(26.25, .55, .020, 200, 900), bota(26.30, .035), bota(26.74, .028)
    # 11 svah: provaz, dech, stráň
    V_(27.6, 29.85, .10, .10, 6)
    for i in range(3):
        vrz(27.78 + .62 * i, .30, .032, 120, 165), nadech(28.02 + .62 * i, .30, .035)
    for i in range(5):
        latka(27.72 + .444 * i, .18, .032, 800, 5200)
    # 12 škvíry, drkotání zubů
    V_(29.75, 32.45, .11, .75, 7)
    for t in np.arange(30.95, 32.1, .092):
        cvak(t + rng.uniform(-.012, .012), .012, 2600)
    for t in (30.5, 31.6):
        nadech(t, .5, .024)
    # 13 zvonce zdálky, pomalé kroky
    V_(32.3, 34.35, .08, .35, 8)
    for i in range(5):
        snih(32.42 + .41 * i, .035 + .010 * i, .24)
    for i, t in enumerate((32.44, 32.86, 33.02, 33.44, 33.60, 33.92, 34.08)):
        zvonec(t, .018 + .008 * i, (245, 262, 231)[i % 3])
    # 14 honička
    V_(34.25, 37.9, .09, .10, 9)
    for i in range(22):
        zvonec(34.27 + .165 * i + rng.uniform(-.02, .02), rng.uniform(.030, .060), (245, 262, 231, 310)[i % 4])
    for i in range(17):
        snih(34.30 + .213 * i, .045, .15)
    for t in (34.55, 35.95, 37.15):
        hlasek(t, (88, 132, 76), .62, .11, (420, 900), .75, 22)
    for t, a, b in ((34.95, 620, 760), (36.35, 700, 560), (37.3, 640, 820)):
        hlasek(t, (a, b, a * .95), .34, .020, (1100, 2700), 0, 10)
    # 15 zuby a dech pod maskou
    for t in (38.35, 38.52, 39.02, 39.62, 39.75):
        x = cas(.09)
        add(efekty, t, (np.sin(2 * np.pi * 930 * x) + .6 * np.sin(2 * np.pi * 1710 * x)) * np.exp(-x * 75) + sum_(.09, 1500, 6000) * np.exp(-x * 120) * .5, .12)
    hlasek(37.95, (70, 92, 64), .9, .10, (380, 800), .85, 24), hlasek(39.15, (66, 84, 60), .9, .10, (380, 800), .85, 24), zvonec(38.1, .03, 245)
    # 16 maska dolů, dětský smích
    latka(40.95, .5, .05, 300, 3200), latka(41.50, .5, .06, 300, 3200), zvonec(41.62, .040, 262), zvonec(42.02, .025, 245), V_(40.1, 42.8, .055, .08, 10)
    for i, t in enumerate((41.95, 42.08, 42.21, 42.36, 42.49)):
        hlasek(t, (540 - 22 * i, 640 - 25 * i, 520 - 20 * i), .10, .022, (1000, 2700), 0, 10)
    # 17 skoro ticho: boty na prknech a lucerna
    V_(42.75, 45.2, .035, .30, 11)
    for t, g in ((42.80, .16), (43.22, .15), (43.66, .11), (44.30, .07)):
        bota(t, g)
    vrz(43.0, .22, .016, 600, 700), vrz(43.9, .22, .012, 620, 690)
    # 18
    V_(45.1, 48.4, .10, .12, 12)
    # 19 kuchyň 1961
    radio(48.25, 50.66, .036), nadech(48.75, .6, .018)
    for i, t in enumerate(np.arange(48.4, 51.4, .5)):
        cvak(t, .020, 1900 if i % 2 else 1500)
    bota(49.45, .022), bota(49.85, .02), zavreni(50.62, .17), nadech(51.0, .4, .016)
    # 20 dnešní náves
    auto(51.35, 2.0, .10), V_(51.45, 53.6, .035, 0, 13)
    for t, f in ((51.9, 3300), (52.08, 3700), (52.9, 3500), (53.02, 3900)):
        hlasek(t, (f, f * 1.15, f * .95), .08, .010, (3300, 4600), 0, 3)
    # 21 sál: šum lidí utichne, když řečnice skloní hlavu
    davu(53.5, 54.3, .010), add(efekty, 53.5, sum_(3.2, 80, 500) * obal(3.2, .1, .3), .020), vrz(54.0, .25, .018, 180, 240), vrz(55.3, .2, .010, 200, 250), nadech(56.0, .5, .014)
    # 22 zachvění světla
    for t in (57.60, 57.77, 58.02):
        cvak(t, .035, 900), add(efekty, t, sum(np.sin(2 * np.pi * f * cas(.09)) / (i + 1) for i, f in enumerate((100, 200, 300))) * obal(.09, .004, .03), .020)


def uloz(jm, x):
    with wave.open(jm, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def pasmo(x, f, db, q=1.0):
    """Zvýraznění/útlum kolem frekvence f (zvonová křivka)."""
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * 10 ** (db / 20 * np.exp(-(np.log2(np.maximum(fr, 1) / f) * q) ** 2)), len(x))


def klouzavy(x, n):
    """Klouzavý průměr přes n vzorků (součtem, ne skládáním – to by trvalo minuty)."""
    c = np.cumsum(np.concatenate((np.zeros(n // 2 + 1), x, np.zeros(n - n // 2 - 1))))
    return (c[n:] - c[:-n])[:len(x)] / n


def ucho(x):
    """Váha podle citlivosti sluchu (K křivka z BS.1770), aby se úrovně porovnávaly tak, jak je slyšíme."""
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(len(x)))
    H = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2)
    return np.fft.irfft(np.fft.rfft(x) * H * (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2), len(x))


def pod_hlas(podklad, hlas_, v_reci=-16.5, mimo=-4.):
    """Zisk podkladu: dokud vypravěč mluví, drží se aspoň 16,5 LU pod hlasem, v pauzách smí skoro naplno."""
    rec = np.zeros(N)
    for v in ZAC.values():
        rec[int((v[0][0] - .05) * SR):int((v[-1][1] + .05) * SR)] = 1
    for a, b in ((1.95, 2.17), (4.40, 4.53), (14.18, 14.55), (17.28, 17.50), (29.45, 29.84), (36.02, 36.25), (43.83, 43.93), (48.97, 49.27)):
        rec[int(a * SR):int(b * SR)] = 0                       # pauzy uvnitř vět
    ref = np.sqrt(np.mean(ucho(hlas_)[rec > 0] ** 2))
    mez = ref * 10 ** ((mimo + (v_reci - mimo) * klouzavy(rec, int(.10 * SR))) / 20)
    u = np.sqrt(np.maximum(klouzavy(ucho(podklad) ** 2, int(.16 * SR)), 1e-12))
    return klouzavy(np.minimum(1, mez / u), int(.06 * SR))


def srovnej(x, okno=.35, sila=.45):
    """Mírné vyrovnání hlasitosti hlasu: tiché konce vět o něco výš."""
    n = int(okno * SR)
    e = np.sqrt(np.maximum(klouzavy(klouzavy(x ** 2, n // 2), n // 2), 0) + 1e-9)
    ref = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
    return x * np.clip((ref / np.maximum(e, ref * .12)) ** sila, .7, 1.7)


if __name__ == "__main__":
    out = sys.argv[1]
    a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", HERE + "/svycarsko_hlas/hlas.flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    hlas[:min(N, len(a))] = a[:N]
    X = np.fft.rfft(hlas)
    X *= np.clip((np.fft.rfftfreq(N, 1 / SR) - 45) / 35, 0, 1)
    hlas[:] = np.fft.irfft(X, N)
    hlas[:] = srovnej(pasmo(pasmo(pasmo(hlas, 125, 1.5), 330, -1.5, 1.4), 3200, 2.2, .9))
    hudba_(), efekty_()
    hudba[:] += dozvuk(hudba, 2.4) * .55
    efekty[:] += dozvuk(efekty, 1.3, 250, 5000, 6) * .22
    h_ = hlas + dozvuk(hlas, .55, 300, 5000, 7) * .055         # hlas jen nepatrně v prostoru
    h_ = np.tanh(h_ / Z.efektivni(h_) * .16 * 1.5) / 1.5
    # „Yours never wore one.“ – všechno kromě kroků ustoupí
    x = np.arange(N) / SR
    ticho = 1 - .85 * np.clip((x - 42.70) / .1, 0, 1) * np.clip((44.58 - x) / .04, 0, 1)
    m, e = hudba * ticho * .50, np.tanh(efekty * 1.15 / .5) * .5
    z = pod_hlas(m + e, h_)
    m, e = m * z, e * z
    mix = h_ + m + e
    mix[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))   # tvrdý konec bez lupnutí
    uloz(out.replace(".wav", "_hruby.wav"), mix / np.abs(mix).max() * .9)
    for jm, q in (("hlas", h_), ("hudba", m), ("efekty", e)):
        uloz(out.replace(".wav", f"_{jm}.wav"), q / np.abs(mix).max() * .9)
    zisk, lim = 0., f"aresample={4 * SR},alimiter=limit=0.80:level=0:attack=2:release=60,aresample={SR}"
    hr = out.replace(".wav", "_hruby.wav")
    for _ in range(4):
        zisk += -14 - Z.hlasitost(hr, f"volume={zisk}dB,{lim},")[0]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", hr, "-af", f"volume={zisk}dB,{lim}", "-ar", str(SR), "-c:a", "pcm_s16le", out], check=True)
    print("HLASITOST celek LUFS, špička:", Z.hlasitost(out, ""), "zisk", round(zisk, 1))
    for jm in ("hlas", "hudba", "efekty"):
        print(jm, Z.hlasitost(out.replace(".wav", f"_{jm}.wav"), f"volume={zisk}dB,"))
