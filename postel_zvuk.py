"""Zvuk, titulky a složení videa „Převlíkám postel“ (postel_scena.py) do MP4 1080×1920.

Spuštění:  python postel_zvuk.py [složka s podsložkou snimky]        (potřebuje numpy a ffmpeg; výchozí ./postel_out)
Hlas:      postel_hlas/L00.mp3 … L10.mp3 a slova.json (časy slov uvnitř vět). Ostatní zvuky jsou syntéza (zvuk_jadro.py), bez cizích nahrávek.
"""
import sys

from zvuk_jadro import *          # noqa: F403

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "postel_out")
ZAC = [.35, 5.5, 8.3, 12.0, 15.4, 19.3, 28.2, 37.55, 41.3, 45.4, 54.1]      # začátky vět, stejné jako VETY v postel_scena.py

# ---------------------------------------------------------------------------- hudba: plíživé pizzicato → napětí → smutné housle → ukolébavka
PLIZ = [57, 0, 60, 0, 64, 0, 63, 0, 62, 0, 60, 0, 59, 0, 56, 0]
vzor(0, 3.6, .15, PLIZ, .16, [45, 45, 40, 40])
vzor(5.2, 11.0, .15, PLIZ, .15, [45, 45, 40, 40])
vzor(11.3, 13.4, .13, [60, 64, 67, 72, 67, 64, 60, 64], .15, [48, 43])
vzor(15.0, 18.2, .16, PLIZ, .13, [45, 45, 40, 40])
vzor(18.9, 23.4, .125, [57, 57, 60, 57, 57, 57, 63, 62], .15, [45, 45, 44, 44])
vzor(25.9, 28.0, .11, [57, 60, 63, 66, 69, 66, 63, 60], .17, [45, 44, 43, 42])
for t0, n, d in ((28.6, 76, .8), (29.4, 74, .5), (29.9, 72, .8), (30.8, 71, .55), (31.35, 69, 1.0), (32.4, 72, .7), (33.1, 71, .5), (33.6, 68, .55), (34.15, 69, 1.1)):
    add(hudba, t0, housle(nota(n), d), .15)
vzor(36.0, 38.5, .10, [57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81], .14)
vzor(44.0, 47.6, .11, [69, 72, 75, 72, 69, 66, 63, 66], .15, [45, 39, 45, 38])
for t0, n in ((47.8, 57), (48.35, 56), (48.9, 55), (49.5, 53)):
    add(hudba, t0, pizz(nota(n), .9), .16)
UKOL = [(0, 76), (.45, 79), (.9, 84), (1.8, 83), (2.25, 79), (2.7, 76), (3.6, 77), (4.05, 81), (4.5, 84), (5.4, 83), (5.85, 79), (6.3, 74), (7.2, 72)]
for t0, n in UKOL:
    add(hudba, 51.7 + t0, skrinka(nota(n)), .10)
for t0, n in ((0, 48), (1.8, 43), (3.6, 53), (5.4, 43), (7.2, 48)):
    add(hudba, 51.7 + t0, skrinka(nota(n + 12), 2.2), .06)

# ---------------------------------------------------------------------------- efekty
pokoj()
for t_, d_ in ((.02, .45), (.52, .42), (.98, .36), (1.4, .5), (1.94, .4), (2.4, .28), (2.72, .6)):
    latka(t_, d_, .10, f=16)                                  # boule pobíhá pod prostěradlem
lup(3.74, .30)
kocka(3.95, [520, 760, 640], .28, .10, .5)                    # „mrr?“
latka(5.6, 1.1, .20)
latka(8.0, .35, .06)
dopad(9.95, .22, 95)
svist(10.95, .62, .24)
latka(11.72, .35, .12)
svist(12.0, .55, .22)
dopad(12.5, .14, 60)
latka(12.75, .7, .11)
lup(13.75, .14, 300, 520)
dopad(17.5, .20, 95)
svist(18.48, .4, .16, 400, 3400)
dopad(18.96, .22, 88)
vrz(19.75, .35, .07)
vrz(20.55, .5, .09)
svist(21.6, .5, .20)
x_ = cas(1.9)
add(efekty, 23.65, band(np.sign(np.sin(2 * np.pi * np.cumsum(105 + 18 * np.sin(x_ * 2.6)) / SR)), 90, 1500) * (.55 + .45 * np.sin(2 * np.pi * 26 * x_)) * obal(1.9, .3, .4), .13)      # vrčení
for t_ in (24.95, 25.12):
    add(efekty, t_, sum_(.12, 1800, 7000) * np.exp(-cas(.12) * 30), .13)
for t_, d_ in ((25.95, .45), (26.7, .28), (27.25, .5)):
    vrz(t_, d_, .10)
    latka(t_, d_, .13)
lup(34.5, .10, 420, 300)
vrz(36.05, .8, .09)
vrz(37.0, .7, .09, 260, 390)
vrz(37.8, .9, .12, 300, 520)
x_ = cas(.55)                                                 # pustil: brnknutí, svist, rána, dopad na zem
add(efekty, 38.70, np.sin(2 * np.pi * np.cumsum(170 + 90 * np.exp(-x_ * 9) + 26 * np.sin(2 * np.pi * 17 * x_) * np.exp(-x_ * 5)) / SR) * np.exp(-x_ * 6), .30)
svist(38.72, .42, .26, 300, 4200)
x_ = cas(.16)
add(efekty, 38.82, np.sin(2 * np.pi * 620 * x_) * np.exp(-x_ * 34) + .7 * np.sin(2 * np.pi * 187 * x_) * np.exp(-x_ * 22), .42)
dopad(39.18, .60, 62, .4)
dopad(39.34, .25, 85)
latka(39.3, .8, .12, 400, 3600)
lup(42.05, .07, 900, 1300)
kocka(43.05, [480, 820, 700, 430], .62, .17)                  # „mňau“
for t_ in np.arange(44.0, 47.5, .37):
    latka(t_, .34, .15, f=14)
dopad(45.2, .12, 110)
svist(46.35, .3, .14)
dopad(47.66, .24, 70)
x_ = cas(1.0)
add(efekty, 48.0, sum_(1.0, 350, 1500) * np.sin(np.pi * np.clip(x_ / 1.0, 0, 1)) ** 1.5, .085)                                    # povzdech
latka(50.05, .75, .13)
lup(51.0, .22)
latka(56.55, .6, .07, 300, 2600)
x_ = cas(DUR - 56.6)                                          # předení až do konce
nad = .5 + .5 * np.sin(2 * np.pi * x_ / 1.55)
add(efekty, 56.6, band(rng.normal(size=len(x_)), 45, 420) * np.clip(np.sin(2 * np.pi * 25 * x_), 0, 1) ** 1.5 * (.55 + .45 * nad) * np.clip(x_ / .6, 0, 1), .19)
add(efekty, 58.98, band(rng.normal(size=1920), 1200, 6000) * np.exp(-cas(.04) * 160), .30)                                        # cvak vypínače
add(efekty, 59.36, skrinka(2093, .6), .10)

sloz(D, os.path.join(HERE, "postel_hlas"), ZAC, "prevlikam_postel_9x16.mp4")
