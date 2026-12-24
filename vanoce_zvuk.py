"""Zvuk a složení videa „Vánoční přání“: python3 vanoce_zvuk.py [složka se snimky/] [výstup.mp4]"""
import os
import re
import sys

os.environ["DELKA"] = "20"
from zvuk_jadro import *          # noqa: E402,F403
from zvuk_jadro import N, add, cas, dopad, efekty, hudba, json, kocka, latka, lup, nota, np, obal, pizz, rng, skrinka, sloz, sum_, svist, vrz      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "vanoce_out"))
scena = open(os.path.join(HERE, "vanoce_scena.py")).read()       # časy vět jsou jen na jednom místě
ZAC = json.loads(re.search(r"^ZAC = (\[.*?\])", scena, re.M).group(1))


# ---------------------------------------------------------------------------- hudba: anglická lidová „We Wish You a Merry Christmas“, vlastní aranž pro hrací skříňku
def rolnicky(t, gain):
    x = cas(.22)
    add(efekty, t, sum(np.sin(2 * np.pi * f * x + f) for f in (5230, 6110, 7040, 8210)) * .16 * np.exp(-x * 22) + sum_(.22, 6000, 12000) * np.exp(-x * 30) * .6, gain)


def zahraj(t0, doba, takty, gain=.15):
    """takty = [(basový tón, akord, [(tón, doby)…])…] ve třech dobách."""
    for i, (bas, ak, mel) in enumerate(takty):
        t = t0 + i * 3 * doba
        add(hudba, t, pizz(nota(bas), .9), gain * 1.5)
        for j in (1, 2):
            for a in ak:
                add(hudba, t + j * doba, pizz(nota(a), .4), gain * .42)
        for j in range(3):
            rolnicky(t + j * doba, .030 if j == 0 else .017)
        for n, d in mel:
            add(hudba, t, skrinka(nota(n), 1.5), gain)
            add(hudba, t, skrinka(nota(n + 12), 1.0), gain * .28)
            t += d * doba


C, F_, G, AM, DM, E7 = (48, (64, 67)), (53, (65, 69)), (43, (62, 67)), (45, (64, 69)), (50, (65, 69)), (52, (64, 68))
A_ = [(*C, [(72, 1), (72, .5), (74, .5), (72, .5), (71, .5)]), (*F_, [(69, 1), (69, 1), (69, 1)]), (*DM, [(74, 1), (74, .5), (76, .5), (74, .5), (72, .5)]), (*G, [(71, 1), (67, 1), (67, 1)]),
      (*E7, [(76, 1), (76, .5), (77, .5), (76, .5), (74, .5)]), (*AM, [(72, 1), (69, 1), (67, .5), (67, .5)]), (*DM, [(69, 1), (74, 1), (71, 1)]), (*C, [(72, 3)])]
DOBA = 1 / 3
add(hudba, 1.25 - DOBA, skrinka(nota(67), 1.5), .15)
zahraj(1.25, DOBA, A_)
for i, m in enumerate((60, 0, 63, 0, 62, 0, 65, 0, 63, 66, 0)):      # Arnymod se plíží ke stromku
    if m:
        add(hudba, 9.95 + i * .19, pizz(nota(m - 12), .5), .24)
        add(hudba, 9.95 + i * .19, pizz(nota(m), .4), .12)
for i in range(10):                                            # stromek padá: napětí stoupá
    add(hudba, 12.16 + i * .088, pizz(nota(55 + i), .22), .10 + .012 * i)
for m in (48, 55, 60, 64, 67):
    add(hudba, 13.10, pizz(nota(m), .9), .16)
add(hudba, 14.6 - DOBA, skrinka(nota(67), 1.5), .15)
zahraj(14.6, DOBA, A_[:2], .17)
zahraj(17.6, DOBA, A_[6:7], .17)
for i, m in enumerate((48, 60, 64, 67, 72, 76, 79, 84)):       # závěrečný akord
    add(hudba, 18.6 + i * .035, skrinka(nota(m), 1.4) if m > 50 else pizz(nota(m), 1.2), .13)
for j in range(4):
    rolnicky(18.6 + j * DOBA, .034)


# ---------------------------------------------------------------------------- efekty
def cinkot(t, gain, fs=(2093, 2637, 3136), krok=.05):
    for i, f in enumerate(fs):
        add(efekty, t + i * krok, skrinka(f, .7), gain)


def jehlici(t, d, gain):
    """Šustění větví s cinkáním ozdob."""
    add(efekty, t, sum_(d, 1800, 8500) * obal(d, .04, d * .7) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 11 * cas(d) + 2 * np.sin(cas(d) * 9)))), gain)
    for _ in range(int(d * 14)):
        add(efekty, t + rng.uniform(0, d), skrinka(rng.uniform(2300, 4400), .4), gain * .11)


def pisknuti(t, d, f0, f1, gain):
    x = cas(d)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (x / d)) / SR) * obal(d, .03, .04), gain)


add(efekty, 0, sum_(DUR, 60, 420), .010)                        # krb hučí a praská
for _ in range(170):
    add(efekty, rng.uniform(0, DUR - .1), sum_(.02, 1000, 7500) * np.exp(-cas(.02) * 240), .030 * rng.uniform(.3, 1.7))
# Arnymod přeskočí opěradlo
kocka(.03, (560, 760, 900), .20, .09), latka(.20, .14, .06), svist(.30, .60, .13, 300, 2400), dopad(.92, .30, 92, .25), latka(.93, .25, .12), vrz(.95, .18, .07, 190, 150), lup(1.10, .05, 240, 200)
latka(1.05, .30, .05, 700, 4200), latka(2.05, .25, .04, 700, 4200), latka(3.40, .3, .05, 700, 4200), svist(4.86, .3, .06)
# Marmodl gestikuluje, kocour vyskočí na opěradlo a odejde
latka(5.40, .22, .04), latka(6.24, .22, .04), latka(7.24, .25, .05), svist(6.95, .42, .08, 300, 2200), dopad(7.42, .14, 120, .15), latka(8.40, .3, .05), svist(9.72, .3, .06)
for t in np.arange(7.75, 9.3, .21):
    dopad(t, .025, 170, .08)
# baňka, skok do stromku, pád a chycení
for q in (10.72, 11.40):
    svist(q - .12, .20, .11, 700, 4200), cinkot(q, .085, (1976, 2960)), jehlici(q + .02, .35, .045)
latka(11.72, .18, .06), svist(11.80, .36, .15, 300, 2600), dopad(12.12, .14, 130, .2), jehlici(12.12, .55, .16)
vrz(12.32, .72, .11, 150, 330), jehlici(12.55, .5, .09)
dopad(13.08, .34, 74, .3), jehlici(13.08, .65, .18), cinkot(13.16, .05, (3136, 2637, 2349, 1976), .07)
kocka(13.80, (520, 700, 600), .30, .16), svist(14.18, .3, .07)
# hvězda: padá, ťukne Jarpose, přistane v tlapkách
jehlici(16.50, .25, .07), pisknuti(16.64, .32, 1700, 700, .055)
x_ = cas(.16)
add(efekty, 16.97, (np.sin(2 * np.pi * 620 * x_) + .6 * np.sin(2 * np.pi * 1480 * x_)) * np.exp(-x_ * 38), .22)
cinkot(16.99, .06, (1568,)), pisknuti(17.02, .38, 700, 1300, .030), dopad(17.47, .10, 160, .12), cinkot(17.48, .055, (1568, 1976, 2349, 3136), .045)
kocka(18.08, (430, 640, 720, 540), .46, .20)

# přání v horní části obrazu, slovo po slovu s hlasem
nadpis = "".join(f"Dialogue: 1,0:00:{a:05.2f},0:00:20.00,S,{{\\an5\\pos({x},{y})\\fs{fs}\\1c&H{b}&\\3c&H1A1230&\\bord{o}\\fscx70\\fscy70\\t(0,130,\\fscx108\\fscy108)\\t(130,220,\\fscx100\\fscy100)}}{txt}\n"
                 for a, x, y, fs, o, b, txt in ((14.62, 300, 190, 92, 11, "FFFFFF", "VŠECHNO"), (15.12, 775, 190, 92, 11, "FFFFFF", "NEJLEPŠÍ"), (15.60, 540, 330, 134, 13, "3AC8FF", "K VÁNOCŮM!")))
efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
if __name__ == "__main__":
    sloz(D, os.path.join(HERE, "vanoce_hlas"), ZAC, sys.argv[2] if len(sys.argv) > 2 else "vanocni_prani_FINAL.mp4", ef=1.7, ztis=.80, navic=nadpis, zisky={3: .85, 4: .85})
