"""Zvuk a složení videa „Taxi a kapr“: python3 taxi_zvuk.py [složka se snimky/] [výstup.mp4]"""
import re
import sys

from zvuk_jadro import *          # noqa: F403
from zvuk_jadro import add, band, cas, dopad, efekty, hudba, latka, lup, nota, obal, pizz, rng, skrinka, sloz, sum_, svist, vrz

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "taxi_out"))
scena = open(os.path.join(HERE, "taxi_scena.py")).read()        # časy vět a řazení jsou jen na jednom místě
ZAC, RAZENI = (json.loads(re.search(rf"^{n} = (\[.*?\])", scena, re.M).group(1).replace("[.", "[0.").replace(" .", " 0.")) for n in ("ZAC", "RAZENI"))


# ---------------------------------------------------------------------------- efekty
def motor(body, gain):
    """Motor: otáčky a hlasitost v bodech (čas, Hz, síla); starší čtyřválec s bručením."""
    x = cas(DUR)
    T_, F_, G_ = zip(*body)
    f, g = np.interp(x, T_, F_), np.interp(x, T_, G_)
    f = f * (1 + .02 * np.sin(2 * np.pi * 3.1 * x) + .012 * np.sin(2 * np.pi * 7.3 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h + h) / h ** .9 for h in (1, 2, 3, 4, 6, 8)) * (.75 + .25 * np.sin(ph / 2))
    sum_v = band(rng.normal(size=len(x)), 90, 900) * np.interp(x, T_, np.array(F_) / 90) * .5
    efekty[:] += (np.tanh(s * .6) * .5 + sum_v) * g * gain


def cak(t, gain, n=5, d=.3):
    """Cáknutí: bublinky a šplouchnutí."""
    add(efekty, t, sum_(d, 500, 4200) * np.exp(-cas(d) * 14), gain)
    for i in range(n):
        x = cas(.07)
        f0 = rng.uniform(420, 1100)
        add(efekty, t + .03 + rng.uniform(0, d), np.sin(2 * np.pi * np.cumsum(f0 * (1 + 7 * x)) / SR) * np.exp(-x * 55), gain * .7)


def krok_snih(t, gain):
    x = cas(.17)
    add(efekty, t, sum_(.17, 900, 5200) * np.abs(np.sin(2 * np.pi * 31 * x)) * obal(.17, .02, .1), gain)
    dopad(t, gain * .5, 70, .15)


def razeni(t):
    vrz(t + .33, .12, .10, 150, 120)
    dopad(t + .55, .30, 120, .16)
    lup(t + .57, .14, 900, 500)


def dvere(t, zavrit):
    if zavrit:
        dopad(t, .30, 72, .4)
        add(efekty, t, sum_(.12, 900, 5000) * np.exp(-cas(.12) * 60), .13)
    else:
        lup(t, .22, 700, 350)
        vrz(t + .08, .5, .10, 260, 420)


def skyt(t):
    x = cas(.16)
    f = 260 + 380 * np.exp(-((x - .05) / .03) ** 2)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f) / SR) * obal(.16, .008, .06) * .6 + sum_(.16, 700, 2600) * np.exp(-x * 60) * .3, .42)


def rolnicky(t0, t1, krok, gain):
    t = t0
    i = 0
    while t < t1:
        x = cas(.16)
        s = sum(np.sin(2 * np.pi * f * x) for f in (5230, 6120, 7010, 8130)) * np.exp(-x * 26)
        add(efekty, t, s, gain * (1 if i % 2 == 0 else .55))
        t, i = t + krok, i + 1


add(efekty, 0, sum_(DUR, 120, 700) * (.7 + .3 * np.sin(2 * np.pi * .11 * cas(DUR))), .012)          # zimní vítr
motor([(0, 120, .25), (1.2, 105, .8), (2.3, 60, .8), (2.7, 33, .55), (8.3, 33, .5), (8.45, 31, .3), (16.9, 31, .3), (17.2, 40, .5), (17.45, 62, .8), (18.6, 104, 1.), (19.35, 96, .7), (19.45, 72, .42), (31.8, 72, .42), (31.95, 76, .7), (33.6, 46, .7), (34.3, 33, .5),
       (35.1, 31, .28), (47.6, 31, .28), (47.7, 33, .45), (49.7, 34, .5), (50.6, 62, .8), (52.6, 100, .8), (52.75, 70, .4), (56.65, 70, .4), (56.8, 84, .7), (60, 60, .12)], .055)
vrz(2.18, .42, .16, 620, 520)                                   # brzdy
latka(2.0, .6, .10, 700, 3800, 21)                              # sníh pod koly
cak(.25, .10), cak(1.2, .10), cak(2.6, .12), cak(3.6, .09, 3)
cak(4.05, .26, 9, .45), cak(4.4, .12, 5)                         # kapr plácne sebou
for t in (5.65, 6.05, 6.45):
    krok_snih(t, .22)
dvere(5.72, False), cak(6.9, .12), latka(6.7, .5, .12), dvere(7.78, True), cak(7.85, .16)
for t in RAZENI:
    if t > 16:
        razeni(t)
svist(10.2, .75, .10), svist(35.05, .6, .10)                    # nájezd na odraz v zrcátku
skyt(13.28), cak(13.6, .09, 3), cak(15.3, .10, 3)
svist(17.4, 1.7, .22, 120, 1600), latka(17.5, 1.6, .08, 900, 5000, 17)
for t in (19.9, 20.8, 23.0):
    cak(t, .07, 3)
latka(22.02, .4, .08, 1500, 7000, 12)                           # vytáhne fotku
lup(24.35, .20, 300, 200), cak(24.4, .20, 5)                    # kapr couvne
lup(28.72, .22, 1500, 2300)                                     # krůpěj
lup(30.12, .20, 210, 95), lup(30.24, .15, 130, 220)             # polkne
lup(31.45, .20, 300, 620)
vrz(33.75, .4, .07, 560, 470), latka(33.4, .8, .05, 700, 3800, 21)
latka(35.05, .5, .10), cak(38.05, .10, 3), cak(38.5, .10, 3)
lup(41.45, .22, 1400, 2100)                                     # mrknutí
svist(41.95, .14, .16, 400, 3000), lup(42.02, .42, 240, 760), cak(42.08, .18, 4)
for i in range(5):
    cak(42.52 + i * .085, .15, 3, .12)                          # tleská ploutvemi
latka(42.95, .4, .10), latka(44.3, .5, .12, 1800, 7500, 14), latka(44.80, .2, .12, 1800, 7500, 22)
for f in (1568, 2093):
    add(efekty, 45.15 if f < 2000 else 45.23, skrinka(f, .9), .07)
dvere(47.62, True)
for i in range(4):
    krok_snih(47.75 + i * .51, .34)
latka(49.75, 2.2, .10, 700, 3800, 21)
svist(51.45, .5, .10)
cak(52.8, .09, 3), cak(54.2, .08, 3), cak(55.6, .10, 4)
svist(56.68, .9, .14, 120, 1500)

# ---------------------------------------------------------------------------- hudba: brnkání v D dur, zvonkohra; na konci Rolničky (James Pierpont, 1857, volné dílo)
Q = .25
vzor(0, 8.3, Q, [74, 0, 78, 81, 0, 78, 74, 0, 76, 0, 79, 83, 0, 79, 76, 0], .10, [50, 45, 52, 45])
vzor(8.5, 16.4, Q * 2, [66, 0, 69, 0, 71, 0, 69, 0], .07, [50, 47])
vzor(16.6, 25.9, Q, [74, 0, 78, 81, 0, 78, 74, 0, 71, 0, 74, 79, 0, 74, 71, 0], .10, [50, 45, 47, 43])
for i, (t, m) in enumerate(((26.3, 38), (27.6, 38), (28.9, 37), (30.1, 36), (31.0, 41))):                 # kapr mlčí – skoro ticho
    add(hudba, t, pizz(nota(m + 12), 1.1), .16)
vzor(32.0, 38.9, Q * 2, [69, 0, 74, 0, 73, 0, 69, 0], .08, [50, 45])
vzor(39.0, 41.9, Q * 2, [71, 0, 74, 0, 78, 0], .07, [43, 47])
vzor(43.0, 47.5, Q * 2, [74, 0, 78, 0, 81, 0, 78, 0], .08, [50, 43])
for i, m in enumerate((81, 78, 76, 74, 78, 81, 86, 81, 78, 76)):                                          # spokojená cesta domů
    add(hudba, 47.7 + i * .25, skrinka(nota(m)), .10)
for t, m in ((51.75, 62), (52.0, 61), (52.25, 60)):                                                       # došlo mu to
    add(hudba, t, pizz(nota(m), .6), .22)
ROL = [(78, 1), (78, 1), (78, 2), (78, 1), (78, 1), (78, 2), (78, 1), (81, 1), (74, 1.5), (76, .5), (78, 4), (79, 1), (79, 1), (79, 1.5), (79, .5), (79, 1), (78, 1), (78, 1), (78, .5), (78, .5), (81, 1), (81, 1), (79, 1), (76, 1), (74, 2)]
t = 52.75
for m, d in ROL:
    add(hudba, t, skrinka(nota(m + 12)), .11)
    add(hudba, t, pizz(nota(m), .6), .09)
    t += d * .224
for i, m in enumerate((50, 57, 50, 57, 50, 57, 54, 57, 43, 50, 50, 57, 45, 52, 50, 57)):
    add(hudba, 52.75 + i * .448, pizz(nota(m), .8), .09)
for m in (62, 69, 74, 78, 86):
    add(hudba, 59.0, skrinka(nota(m), 1.0), .10)
rolnicky(52.75, 59.7, .224, .018)

# ---------------------------------------------------------------------------- přání na obloze
nadpis = "".join(f"Dialogue: 1,0:00:{a:05.2f},0:01:00.00,S,{{\\an5\\pos(540,{y})\\fs{fs}\\1c&H{barva}&\\3c&H2A1A5B&\\bord10\\fad(260,0)\\fscx80\\fscy80\\t(0,220,\\fscx100\\fscy100)}}{txt}\n"
                 for a, y, fs, barva, txt in ((57.0, 250, 128, "FFFFFF", "Veselé Vánoce"), (57.35, 395, 96, "A8E3FF", "a hodně zdraví!")))
efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
if __name__ == "__main__":
    sloz(D, os.path.join(HERE, "taxi_hlas"), ZAC, sys.argv[2] if len(sys.argv) > 2 else "taxi_a_kapr_FINAL.mp4", ef=2.0, ztis=.88, navic=nadpis, zisky={6: 1.5, 7: 1.8})
