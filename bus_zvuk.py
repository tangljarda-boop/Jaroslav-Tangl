"""Zvuk, titulky a složení filmu „Ujíždí mi autobus!“: python3 bus_zvuk.py [složka se snimky/] [výstup.mp4]

Hlavní motiv je lidová „Bratře Kubo“ (Frère Jacques): ráno hrací skříňka, při honičce kánon (nastoupí Kuba, máma, táta), při otáčení autobusů valčík, po trapasu moll.
Všechno hrají vlastní nástroje a efekty jsou spočítané. Kroky, auta, autobusy a skateboard znějí podle animace (bus_hlas/deje.json, viz bus_deje.py).
"""
import json
import os
import subprocess
import sys

from bus_cas import DEL, E, HLASY, KONEC, S, SLOVA, T_BATOH, T_DOSLO, T_KOM, T_LAJK, T_ZBLUNK, VETY, Z, ZABERY, ZAC, slovo
from kocka_zvuk import brnk, hrac, noty, rana_orchestru, smich, smyc
from zvuk_jadro import (SR, add, band, boing, bubinek, cas, cinkot, cvak, desky, dopad, efektivni, efekty, hlasek, hudba, latka, lup, mlask, neon, nota, np, obal, obrazek_na_zacatek, pizz, plesk, pokrik, rng, sbor,
                        skrinka, sklouz, sloz, sum_, svist, tympan, vrz, zest)

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "bus_out"))
DEJE = json.load(open(os.path.join(HLASY, "deje.json")))
# „Bratře Kubo, ještě spíš? Venku slunce září…“ po čtyřech dvojicích taktů
KUBO = [[(60, 1), (62, 1), (64, 1), (60, 1)] * 2, [(64, 1), (65, 1), (67, 2)] * 2, [(67, .5), (69, .5), (67, .5), (65, .5), (64, 1), (60, 1)] * 2, [(60, 1), (55, 1), (60, 2)] * 2]
CELA = sum(KUBO, [])
moll = lambda r: [({64: 63, 69: 68}.get(n, n), d) for n, d in r]
posun = lambda r, o: [(n + o, d) for n, d in r]


# ============================================================================ vozidla podle animace
RADY = np.array((0., 3.4, 6.4, 10.5, 18.))                       # do jaké rychlosti (m/s) se jede na který stupeň
HLAS_MOTORU = dict(e60=(62, 150, .5), e46=(44, 105, .5), e92=(48, 125, .6), dodavka=(30, 70, .6))      # volnoběh (Hz), rozsah otáček, hlasitost; E60 má desetiválec


def pst(t, gain, d=.45):
    """Vzduch z brzd nebo dveří autobusu."""
    add(efekty, t, sum_(d, 1700, 10500) * np.exp(-cas(d) * 8) * obal(d, .012, .1), gain)


def skrip(t, d, gain, f0, f1):
    """Skřípění pneumatik nebo brzd: kolísavý tón se šumem."""
    x = cas(d)
    f = f0 + (f1 - f0) * x / d + 35 * np.sin(x * 97) + 22 * np.sin(x * 251)
    ph = 2 * np.pi * np.cumsum(f) / SR
    add(efekty, t, (np.sin(ph) + .55 * np.sin(2 * ph) + .3 * np.sin(3.02 * ph) + .5 * sum_(d, f1 * .8, f0 * 2.4)) * obal(d, .04, .14), gain)


def vuz(jm, zn, r):
    """Motor podle rychlosti (s řazením), šum pneumatik, Dopplerův posun a hlasitost podle vzdálenosti od kamery; při zastavení brzdy."""
    bus, uvnitr = jm.lower().startswith("bus"), jm == "BUS" and zn in ("b3", "b4", "e4", "g2")
    f, x, y, d = np.array(r, float).T
    if len(f) < 6:
        return
    t = f / 24
    v = np.convolve(np.pad(np.hypot(np.gradient(x, t), np.gradient(y, t)), 2, "edge"), np.ones(5) / 5, "valid")
    g = np.clip(np.searchsorted(RADY, v, "right") - 1, 0, 3)
    u = (v - RADY[g]) / (RADY[g + 1] - RADY[g])
    ot, tah = np.where(g == 0, u, .42 + .58 * u), np.clip(np.gradient(v, t) / 2, 0, 1)
    T_ = cas(t[-1] - t[0] + 1 / 24)
    I = lambda q: np.interp(T_ + t[0], t, q)
    f0, rozsah, sila = (27, 62, .8) if bus else HLAS_MOTORU.get(jm, (34, 78, .42))
    ph = 2 * np.pi * np.cumsum((f0 + rozsah * I(ot)) * np.clip(1 - 3 * I(np.gradient(d, t)) / 343, .8, 1.25)) / SR
    s = sum(np.sin(ph * h + h * h) * h ** -.55 * np.exp(-((f0 * h - 190) / 420) ** 2) for h in range(1, 15)) * .22
    if uvnitr:
        add(efekty, t[0], (s + .10 * sum_(len(T_) / SR + .001, 60, 420)[:len(T_)]) * obal(len(T_) / SR + 1e-6, .05, .05)[:len(T_)], .16)
        return
    klep = sum_(len(T_) / SR + .001, 450, 2600)[:len(T_)] * (.25 + .75 * np.abs(np.sin(ph / 2)) ** 6) * (.5 if bus else .16)
    guma = sum_(len(T_) / SR + .001, 240, 2500)[:len(T_)] * I(np.clip(v / 9, 0, 1.6) ** 1.3) * .55
    add(efekty, t[0], ((s + klep) * (.55 + .45 * I(tah)) * sila + guma) * I((1 + d / 5) ** -1.6) * obal(len(T_) / SR + 1e-6, .03, .03)[:len(T_)], .62)
    for i in range(3, len(v)):
        bl = (1 + d[i] / 6) ** -1.4
        if v[i] < .25 <= v[i - 1] and v[max(0, i - 24):i].max() > 1.5:
            skrip(t[i] - .34, .36, .10 * bl, 2650, 2380) if bus else None
            pst(t[i], .34 * bl) if bus else None
        if bus and v[i] > .25 >= v[i - 1]:
            pst(t[i] - .1, .22 * bl, .3)


# ============================================================================ kroky, skateboard a další efekty
def kroky():
    """Bačkory: Kubovy kachničky pískají, mámini sobi cinkají, táta pleská."""
    n = 0
    for t, kdo, d, v in DEJE["kroky"]:
        q = (1 + d / 3) ** -1.2 * min(1.3, .55 + v / 6)
        if kdo == "K":
            n += 1
            dopad(t, .30 * q, 125, .06)
            x = cas(.055)
            f = np.linspace(*((980, 1520) if n % 2 else (840, 1290)), len(x))
            add(efekty, t + .008, np.sin(2 * np.pi * np.cumsum(f) / SR) * obal(.055, .008, .03), .085 * q)
        elif kdo == "M":
            dopad(t, .30 * q, 98, .07), add(efekty, t + .01, sum_(.09, 5200, 12500) * np.exp(-cas(.09) * 45), .10 * q)
        elif kdo == "J":
            dopad(t, .30 * q, 82, .08), plesk(t + .02, .09 * q)
        else:
            add(efekty, t, sum_(.06, 700, 5200) * np.exp(-cas(.06) * 55), .20 * q)


def prkno():
    """Skateboard: hukot koleček podle rychlosti a cvakání přes spáry dlažby."""
    for zn, r in DEJE["skate"]:
        f, x, y, d = np.array(r, float).T
        if len(f) < 6:
            continue
        t = f / 24
        v = np.hypot(np.gradient(x, t), np.gradient(y, t))
        T_ = cas(t[-1] - t[0] + 1 / 24)
        hl = np.interp(T_ + t[0], t, np.clip(v / 3.6, 0, 1.3) * (1 + d / 2.5) ** -1.2)
        add(efekty, t[0], (sum_(len(T_) / SR + .001, 130, 950) + .22 * sum_(len(T_) / SR + .001, 1900, 4600))[:len(T_)] * hl * obal(len(T_) / SR + 1e-6, .03, .03)[:len(T_)], .34)
        dr = np.concatenate(([0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))))
        for m in np.arange(.2, dr[-1], .42):
            i = int(np.searchsorted(dr, m))
            for o in (0, .055):
                cvak(t[min(i, len(t) - 1)] + o, .055 * min(1, v[min(i, len(t) - 1)] / 3) * (1 + d[min(i, len(t) - 1)] / 2.5) ** -1.2, 620)


def houkacka(t, d, gain, f=(415, 523)):
    x = cas(d)
    add(efekty, t, np.tanh(1.6 * sum(np.sin(2 * np.pi * q * h * x) / h for q in f for h in (1, 2, 3, 4, 5))) * obal(d, .012, .03) * .5, gain)


def gong(t, gain, tony):
    """Znělka hlášení z reproduktoru."""
    for i, n in enumerate(tony):
        x = cas(.9)
        add(efekty, t + .24 * i, band(sum(a * np.sin(2 * np.pi * nota(n) * h * x) for h, a in ((1, 1), (2, .5), (3, .3))) * np.exp(-x * 4.2), 420, 3300), gain)


def pistalka(t, d, gain):
    x = cas(d)
    add(efekty, t, (np.sin(2 * np.pi * 2750 * x + 5 * np.sin(2 * np.pi * 41 * x)) + .35 * sum_(d, 2200, 5200)) * (.62 + .38 * np.sin(2 * np.pi * 41 * x)) * obal(d, .015, .04), gain)


def vrana(t, gain):
    for u in (0, .27):
        hlasek(t + u, (560, 640, 600, 470), .20, gain, (1250, 2500), .85, 12)


def srk(t, d, gain):
    x = cas(d)
    add(efekty, t, sum_(d, 1200, 6800) * (x / d) ** .7 * (.55 + .45 * np.sign(np.sin(2 * np.pi * (26 + 30 * x / d) * x))) * obal(d, .04, .03), gain)


def previjeni(t0, t1, gain):
    """Kazeta se převíjí zpátky: rychlé štěbetání, hukot motorku a cvaknutí."""
    d = t1 - t0
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(330 + 260 * x / d) / SR
    add(efekty, t0, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sign(np.sin(3 * ph))) * .35 * obal(d, .05, .05), gain * .55)
    for t in np.arange(t0 + .03, t1 - .05, .052):
        f, l = rng.uniform(900, 2900), rng.uniform(.03, .055)
        q = cas(l)
        add(efekty, t, np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * rng.uniform(.6, 1.7), len(q))) / SR) * obal(l, .006, .012), gain * rng.uniform(.3, .9))
    add(efekty, t0, sum_(d, 2500, 9500) * (.5 + .5 * np.sin(2 * np.pi * 19 * x)) * obal(d, .02, .02), gain * .35), cvak(t0, .30, 900), cvak(t1 - .03, .34, 700), dopad(t1 - .03, .22, 110, .1)


# ============================================================================ hudba
def galop(t0, doba, az, gain, hlasu=3, od=0., takt=8, posun_=0):
    """Honička: „Bratře Kubo“ jako kánon, další hlas nastoupí vždy po osmi dobách; pod tím basa a chrastítko. od = kolikátou dobou se začíná."""
    kdo = ((brnk, 0, 1.), (lambda f, d: zest(f, max(.09, d * .8)) * .5, 0, .62), (hrac, 12, .42))
    for i, (hraj, o, q) in enumerate(kdo[:hlasu]):
        t = t0 + (takt * i - od) * doba
        while t < az:
            for n, d in CELA:
                if t0 - 1e-6 <= t < az - .05:
                    add(hudba, t, hraj(nota(n + o + posun_), min(d * doba, az - t)), gain * q)
                t += d * doba
    for j, t in enumerate(np.arange(t0, az - .05, doba)):
        k_ = int(round(j + od))
        add(hudba, t, pizz(nota((36, 43)[k_ % 4 // 2] + posun_), .3) if k_ % 2 == 0 else pizz(nota(52 + posun_), .2) + pizz(nota(55 + posun_), .2), gain * (1.5 if k_ % 2 == 0 else .55))
        add(hudba, t + (doba / 2 if k_ % 2 else 0), sum_(.05, 5200, 12000) * np.exp(-cas(.05) * 70), gain * .30)


def pohoda(t0, az, gain, doba=.30):
    """Arnyho líná basa s luskáním prstů."""
    basa = ((36, 1), (39, .67), (41, .33), (42, 1), (43, 1), (46, .67), (43, .33), (41, 1), (39, 1), (36, 1), (34, 1))
    t, i = t0, 0
    while t < az - .06:
        n, d = basa[i % len(basa)]
        add(hudba, t, pizz(nota(n), .5) + .5 * pizz(nota(n + 12), .5), gain * 1.5)
        t, i = t + d * doba, i + 1
    for t in np.arange(t0 + doba, az - .05, 2 * doba):
        add(hudba, t, sum_(.05, 1500, 5200) * np.exp(-cas(.05) * 95) + .5 * np.sin(2 * np.pi * 1750 * cas(.05)) * np.exp(-cas(.05) * 120), gain * .85)


def valcik_kubo(t0, az, gain, doba=.193):
    """Autobusy se otáčejí v rytmu valčíku."""
    rada, t = [(n, d * 1.5) for n, d in CELA], t0
    noty(t0, doba, rada, gain, lambda f, d: pizz(f, .5) * 1.3, az), noty(t0, doba, posun(rada, 12), gain * .42, hrac, az), noty(t0, doba, rada, gain * .30, smyc, az)
    for j, t in enumerate(np.arange(t0, az - .05, doba)):
        add(hudba, t, pizz(nota((36, 43)[j // 3 % 2]), .4) if j % 3 == 0 else pizz(nota(52), .2) + pizz(nota(55), .2), gain * (1.3 if j % 3 == 0 else .42))


def stih(t, tony, gain, d=.5):
    rana_orchestru(t, tony, gain, d)


def zvuky():
    a = {n: q[0] for n, q in Z.items()}
    b = {n: q[1] for n, q in Z.items()}
    for j in DEJE["jizdy"]:
        vuz(*j)
    kroky(), prkno()
    # ráno venku: vítr, za městem hukot; uvnitř ticho
    for t0, t1, g in ((0, a["a5"], .030), (a["b1"], a["b3"], .045), (b["b5"] - 1.8, a["c1"], .03), (a["c3"], a["e4"], .034), (b["e4"], KONEC, .038)):
        add(efekty, t0, sum_(t1 - t0, 170, 900) * (.6 + .4 * np.sin(cas(t1 - t0) * 2.1)) * obal(t1 - t0, .05, .05), g)
    # A: honička – kánon; když mluví Arny, všechno zpomalí na línou basu
    tympan(0, .22, 65.4), svist(0, .30, .18, 300, 3200)
    galop(0, .2, a["a3"] - .02, .105)
    svist(2.90, .34, .24, 400, 3600), latka(2.92, .14, .10)     # máma hází pantofli
    pohoda(a["a3"], a["a4"] - .04, .100)
    galop(a["a4"], .2, a["a5"], .105, od=0), svist(a["a4"] + .1, .30, .16, 500, 3400)
    previjeni(a["a5"], b["a5"], .15)
    # B: brzo ráno – hrací skříňka, autobus, a pak mu to dojde
    noty(a["b1"] + .06, .27, posun(KUBO[0], 12), .115, hrac, a["b3"] - .1)
    skrip(9.02, .40, .050, 2700, 2450), pst(9.40, .20), pst(9.56, .24, .5), dopad(9.90, .20, 95, .14)
    noty(a["b3"] + .04, .30, KUBO[1][:3], .105, brnk, T_DOSLO + .9)
    for u in (.55, .80, 1.12, 1.40):
        latka(T_DOSLO + u, .16, .10, 500, 5000)
    x = cas(T_BATOH - T_DOSLO - .75)
    for n in (56, 59, 62):
        add(hudba, T_DOSLO + .72, sum(np.sin(2 * np.pi * nota(n) * h * x) / h for h in (1, 2, 3, 4)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 14 * x))) * (x / x[-1]) ** 1.6, .036)
    stih(T_BATOH, (39, 48, 51, 54, 57), .085, .55), boing(T_BATOH + .02, .12, 140), svist(T_BATOH - .10, .30, .14, 300, 2600)
    pohoda(a["b4"], a["b5"] - .06, .100, .31)
    galop(a["b5"], .19, a["c1"] - .30, .090, 1, od=16)
    svist(15.98, .30, .16), boing(15.99, .10, 170), dopad(16.44, .34, 90, .14), dopad(16.80, .16, 170, .07), pst(17.20, .16)
    # C: batoh, batoh, kde je batoh?!
    galop(a["c1"], .145, a["c2"] - .04, .085, 2, od=0)
    for h, d, kam_ in ((-.42, .62, 95), (-.16, .62, 105), (.14, .5, 0), (.50, .62, 120), (1.84, .62, 78), (1.20, .5, 0), (1.52, .62, 130)):
        t = S(6) + h
        if t > a["c1"]:
            svist(t, .26, .13, 350, 3000), latka(t, .12, .08)
        if kam_ and t + d > a["c1"]:
            dopad(t + d, .18, kam_, .10), latka(t + d, .10, .06)
    svist(T_ZBLUNK - .62, .60, .14, 500, 2600), dopad(T_ZBLUNK, .22, 260, .08), lup(T_ZBLUNK + .01, .16, 300, 900)      # pantofle v kafi: žbluňk
    add(efekty, S(6) + 2.48, sum_(.35, 900, 7500) * np.exp(-cas(.35) * 11), .15)
    desky(a["c2"] - .03, .24, .12)
    aha = E(7) - .06
    lup(aha, .16, 520, 1500), cinkot(aha + .02, .045, (2093, 2637, 3136)), dopad(aha + .30, .15, 160, .07), dopad(aha + .44, .15, 160, .07)
    for u, n in ((.10, 58), (.32, 57), (.54, 53)):
        add(hudba, aha + u, zest(nota(n), .22 if n > 53 else .36), .085)
    # C3: ven z domu, před nosem prosviští E92
    dopad(a["c3"], .26, 88, .16), galop(a["c3"], .18, 23.46, .085, 1, od=16)
    houkacka(23.40, .34, .15, (440, 554)), vrz(23.24, .24, .10, 700, 380), svist(23.38, .55, .30, 200, 3200)
    noty(a["c4"], .45, moll(KUBO[0]), .085, smyc, a["d1"] - .05), noty(a["c4"], .45, posun(moll(KUBO[0]), -12), .10, brnk, a["d1"] - .05)
    # D: honička podruhé, brzdy a máma jako dopravní policistka
    galop(a["d1"], .19, 28.30, .100, 2, od=0)
    skrip(28.29, .62, .150, 1250, 930), houkacka(28.60, .13, .15), houkacka(28.78, .30, .15), desky(28.30, .20, .10)
    boing(28.80, .11, 190), dopad(29.27, .30, 92, .14), pistalka(29.50, .19, .075)
    for i, t in enumerate(np.arange(slovo(10, 1), E(10) + .1, .24)):
        tympan(t, .055 if i % 2 else .085, 58.3)
    bubinek(slovo(10, 1), E(10), .022, .06)
    noty(a["d3"], .27, CELA, .090, brnk, a["d4"] + .02), noty(a["d3"], .27, posun(CELA, -24), .085, brnk, a["d4"])
    srk(E(11) + .08, .30, .12), mlask(E(11) + .42, .08, 1)
    noty(a["d4"] + .02, .23, CELA[8:], .080, brnk, a["e1"]), noty(a["d4"] + .02, .23, posun(CELA[8:], 12), .035, hrac, a["e1"])
    # E: valčík autobusů, světla jako zjevení, hlášení
    valcik_kubo(a["e1"], a["e3"] - .03, .140)
    for t, f in ((37.45, (311, 392)), (38.12, (349, 440))):
        houkacka(t, .10, .045, f), houkacka(t + .15, .14, .045, f)
    sbor(a["e3"], b["e3"] - a["e3"], .040, (48, 55, 60, 64, 67, 72, 76)), cinkot(a["e3"] + .08, .035, (2093, 2637, 3136, 4186))
    gong(S(13) - .50, .20, (76, 72)), pst(S(13) - .06, .20, .4)
    # F: celá třída se směje, trapas, ponaučení
    for q in range(5):
        smich(a["f1"] + .05 + .13 * q, b["f1"] - .02 - .05 * q, .034 + .006 * q)
    pokrik(a["f1"] + .02, .030, .6)
    for t in np.arange(a["f1"] + .10, b["f1"] - .05, .21):
        dopad(t, .10, 210, .05)
    vrana(slovo(14, 0) + .52, .060), latka(S(14) + .02, .2, .04)
    noty(S(15) - .06, .29, posun(moll(KUBO[0]), -24), .17, brnk, a["f4"] - .02), noty(S(15) - .06, .29, posun(moll(KUBO[0]), -12), .040, smyc, a["f4"] - .02), tympan(S(15) - .06, .16, 65.4)
    dopad(47.52, .24, 105, .13), latka(47.44, .20, .10)
    noty(a["f4"] + .10, .36, posun(CELA[8:], 12), .085, hrac, b["f4"] - .02), noty(a["f4"] + .10, .36, posun(CELA[8:], -12), .075, brnk, b["f4"] - .02)
    pohoda(a["f5"], b["f5"] - .30, .105, .33)
    for t, ton in ((T_LAJK, (2093, 2637, 3136, 4186)), (T_KOM, (1760, 2349, 2794, 3520))):
        neon(t - .10, .30, .045), cinkot(t, .055, ton), lup(t, .12, 620, 1500)
    for i in range(3):
        lup(T_KOM + .22 + .13 * i, .07, 900 + 120 * i, 1300 + 120 * i)
    # G: a batoh zase zůstal na lavičce
    for i, n in enumerate((60, 64, 67, 66)):
        if i < 3 or a["g1"] + .84 < b["g1"]:
            add(hudba, a["g1"] + .10 + .25 * i, pizz(nota(n - 12), .4), .17)
    hlasek(a["g1"] + .52, (135, 150, 215), .30, .10, (620, 1500), .25, 16)
    stih(S(18) - .10, (39, 48, 51, 54, 57), .075, .40), boing(S(18) - .06, .11, 150)
    for t in (S(18) - .10, S(18) - .04, S(18) + .30):
        dopad(t, .13, 200, .06)
    bubinek(a["g3"] - .30, a["g3"] + .28, .045, .045)
    galop(a["g3"] + .28, .2, KONEC, .110, 3, od=24)              # poslední takty kánonu: smyčka plynule naváže na začátek
    latka(59.10, .22, .12), dopad(59.14, .14, 130, .08), sklouz(59.62, .30, 620, 300, .045)


# ============================================================================ titulky: každý mluví svou barvou, výška podle záběru
VYSKY = dict(a1=1170, a2=1330, a3=1420, a4=1330, a5=1330, b1=1530, b2=1440, b3=1450, b4=1430, b5=1450, c1=1500, c2=1400, c3=1480, c4=1330, d1=1400, d2=1500, d3=1540, d4=1400, e1=1380, e2=1480, e5=1480, e3=1530,
             e4=1500, f1=1400, f2=1400, f3=1500, f4=1480, f5=1400, g1=1400, g2=1330, g3=1400)
BARVY = dict(K="", A="\\c&H45C3FF&", M="\\c&HC49EFF&", J="\\c&H9BE89B&", P="\\c&HFFD38F&")
VELKA = {(0, 2): 118, (2, 4): 124, (3, 13): 124, (6, 4): 124, (7, 3): 112, (9, 0): 150, (15, 0): 150, (17, 4): 128, (18, 1): 124}
FILTR = ("split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.74/0 1/1',gblur=sigma=6.5,eq=saturation=1.3,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.30,"
         "eq=saturation=1.06,format=gbrp,vignette=angle=0.34")
P0, P1 = Z["a5"]
ZTIS = .84                                                       # o kolik ustoupí hudba a efekty, když se mluví
KAZETA = f"rgbashift=rh=9:bh=-9:edge=smear:enable='between(t,{P0:.3f},{P1:.3f})',noise=alls=14:allf=t:enable='between(t,{P0:.3f},{P1:.3f})'"      # převíjení: rozjeté barvy a zrnění


def navic():
    """Převíjení času: dvě šipky zpět, pruhy a hodiny, které běží od 7:12 k 6:50."""
    S_ = lambda t: f"0:00:{t:05.2f}"
    r = ""
    for i in range(0, 23):
        a, b = P0 + (P1 - P0) * i / 23, P0 + (P1 - P0) * (i + 1) / 23
        m = 7 * 60 + 12 - i
        r += f"Dialogue: 3,{S_(a)},{S_(b)},S,{{\\pos(540,250)\\fs170\\bord11}}{m // 60}:{m % 60:02d}\n"
        r += f"Dialogue: 2,{S_(a)},{S_(b)},S,{{\\an7\\pos(0,{(i * 397) % 1900})\\bord0\\shad0\\1c&HFFFFFF&\\1a&HB4&\\p1}}m 0 0 l 1080 0 1080 {16 + i % 3 * 14} 0 {16 + i % 3 * 14}{{\\p0}}\n"
    r += f"Dialogue: 3,{S_(P0)},{S_(P1)},S,{{\\an7\\pos(420,470)\\bord8\\p1}}m 110 0 l 0 64 110 128 m 240 0 l 130 64 240 128{{\\p0}}\n"
    return r


def hlasy():
    """Zisky, které srovnají všechny věty na stejnou hlasitost (Pepa mluví z reproduktoru autobusu), a titulky."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    slova, zisky = [], {}
    for i, (v, z) in enumerate(zip(SLOVA, ZAC)):
        cil = os.path.join(ven, f"L{i:02d}.mp3")
        if os.path.lexists(cil):
            os.remove(cil)
        if VETY[i][0] == "P":
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HLASY, f"L{i:02d}.mp3"), "-af", "highpass=f=430:p=2,lowpass=f=3400:p=2,volume=9dB,asoftclip=type=tanh:threshold=0.7,equalizer=f=1700:t=q:w=1.1:g=5,aecho=0.85:0.5:38|71:0.22|0.12",
                            "-ar", str(SR), "-b:a", "192k", cil], check=True)
        else:
            os.symlink(os.path.join(HLASY, f"L{i:02d}.mp3"), cil)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", cil, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        zisky[i] = float(np.clip(.12 / efektivni(a), .4, 6))
        radek_ = []
        for j, (a_, b_, s) in enumerate(v["slova"]):
            y = next(VYSKY[n] for n, od, do in ZABERY if od <= z + a_ < do)
            fs = f"\\fs{VELKA[i, j]}" if (i, j) in VELKA else ""
            radek_.append([a_, b_, f"{{\\pos(540,{y}){fs}{BARVY[VETY[i][0]]}}}{s}"])
        slova.append(radek_)
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


def vyrovnat():
    """Měkký strop efektů a hudba na podobnou hlasitost po celou dobu, ať nic nepřebije hlas."""
    efekty[:] = np.tanh(efekty / .22) * .22
    for a, b, q in ((S(1), E(1), .5), (slovo(8, 0), slovo(8, 1), .55)):                    # auta těsně u kamery by přehlušila „Já se vezu.“ a „Vyběhl“
        efekty[:] *= np.interp(np.arange(len(efekty)) / SR, (a - .2, a, b, b + .2), (1, q, q, 1))
    q = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
    hudba[:] *= np.clip((.10 / np.sqrt((q[SR:] - q[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5
    hudba[:] *= np.interp(np.arange(len(hudba)) / SR, (S(2) - .3, S(2)), (.72, 1))        # úvodní věty musí být slyšet nejvíc


if __name__ == "__main__":
    zvuky()
    vyrovnat()
    HL, ZI = hlasy()
    ven = sys.argv[2] if len(sys.argv) > 2 else "bus_FINAL.mp4"
    sloz(D, HL, ZAC, ven, ef=1.45, ztis=ZTIS, navic=navic(), zisky=ZI, filtr=FILTR + "," + KAZETA, crf=19)
    nahled = os.path.join(HERE, "bus_NAHLED.jpg")
    if len(sys.argv) < 3 and os.path.exists(nahled):            # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, ven), nahled, os.path.join(D, "bus_FINAL_s_nahledem.mp4"), 60.03, 20)
