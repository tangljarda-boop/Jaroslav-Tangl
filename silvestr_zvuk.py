"""Zvuk a složení videa „Silvestr: každou hodinu jinde“: python3 silvestr_zvuk.py [složka se snimky/] [výstup.mp4]

Hudba je z volných melodií: „Auld Lang Syne“ (skotská lidová, 1799), „Na krásném modrém Dunaji“ (Strauss 1866), „Westminsterské čtvrti“ (1793), Brahmsova ukolébavka (1868). Ukulele, disko, bubny, koto, úd a mexické trubky hrají vlastní motivy.
"""
import ast
import json
import os
import shutil
import subprocess
import sys

from zvuk_jadro import (SR, add, akord, bublani, bubinek, bzz, cakanec, cas, cinkot, cvak, davu, desky, dopad, efektivni, efekty, hlasek, housle, hudba, kocka, latka, lup, melodie, mlask, more, nahani, neon, nota, np, obal,
                        obrazek_na_zacatek, pizz, plesk, pokrik, prd, rana, rng, sbor, skrinka, sloz, struna, sum_, svist, tikani, vitr, vrz, zlodej, zvon)

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "silvestr_out"))
K = {}
for uz in ast.parse(open(os.path.join(HERE, "silvestr_scena.py")).read()).body:      # časy vět, střihů a dějů jsou jen v režii
    if isinstance(uz, ast.Assign):
        cil = uz.targets[0]
        if getattr(cil, "id", "") == "OHNE":
            K["OHNE"] = [(ast.literal_eval(e.elts[0]), ast.literal_eval(e.elts[3]), getattr(e.elts[5], "value", "p")) for e in uz.value.elts]
            continue
        try:
            v = ast.literal_eval(uz.value)
        except ValueError:
            continue
        K.update(zip([e.id for e in cil.elts], v) if isinstance(cil, ast.Tuple) else {cil.id: v})
ZAC, C = K["ZAC"], K["C"]


# ---------------------------------------------------------------------------- nástroje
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


def soubor(jm):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "silvestr_hlas", jm), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


CHRAP = soubor("chrap.mp3")
CHRAP /= np.abs(CHRAP).max()


def chrap(t, gain, d=9., v=1.):                                 # v = výška (1 táta, 1.7 kluk)
    s = np.interp(np.arange(0, len(CHRAP), v), np.arange(len(CHRAP)), CHRAP)[:int(d * SR)]
    s = s * obal(len(s) / SR, .02, .08)[:len(s)]
    add(efekty, t, s, gain)


def roleta(t, gain=.24, d=.26):                                 # roleta spadne: hvizd, plesk latky a cvaknutí neonu
    svist(t, d + .04, gain * .7, 300, 4200), dopad(t + d, gain, 95, .2), latka(t + d, .16, gain * .3, 400, 4000), neon(t + d + .02, .35, gain * .17)


F_, CC, BB, GG, DM = (41, (57, 60, 65)), (36, (55, 60, 64)), (46, (58, 62, 65)), (43, (59, 62, 67)), (50, (57, 62, 65))
ALS = [(60, 1), (65, 1.5), (65, .5), (65, 1), (69, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (65, .5), (69, 1), (72, 1), (74, 3)]      # „Auld Lang Syne“
ALR = [(74, 1), (72, 1.5), (69, .5), (69, 1), (65, 1), (67, 1.5), (65, .5), (67, 1), (74, 1), (72, 1.5), (69, .5), (69, 1), (72, 1), (74, 3)]


def basa(t, doba, akordy, gain, az=99, dob=4):
    for i, (b, ak) in enumerate(akordy):
        for j in range(dob):
            u = t + (dob * i + j) * doba
            if u < az - .02:
                for n in (ak if j % 2 else (b,)):
                    add(hudba, u, pizz(nota(n), .45), gain * (.45 if j % 2 else 1.5))


# ============================================================================ 1) tři, dva, jedna… a zátka
bubinek(0, 1.94, .060), nahani(0, 1.95, .040, 220, 1500)
for t, n, g in ((.02, 60, .16), (C[1] + .01, 62, .18), (C[2] + .01, 64, .20)):
    buben(t, .40, 46), hrej(t, 1, [(n, .30)], g * .55, trubka), hrej(t, 1, [(n + 7, .30)], g * .35, trubka), cinkot(t, .018, (nota(n + 24),))
bublani(0, .58, .040)
for t in np.arange(.03, .56, .068):                             # klepání lahví
    latka(t, .05, .030, 900, 6000)
cinkot(.92, .035, (3136, 4186)), lup(1.52, .06, 500, 900), kocka(1.58, (560, 760), .22, .07)
T0 = C[3]
lup(T0, .34, 260, 1250), dopad(T0, .40, 60, .4), vybuch(T0 + .02, .30, prska=22)
add(efekty, T0 + .03, sum_(1.5, 2200, 11000) * np.exp(-cas(1.5) * 1.9), .070)      # pěna syčí
svist(T0 + .05, .40, .16, 700, 6500), pokrik(T0 + .10, .040, 1.0), pokrik(2.9, .030, .8), davu(2.0, 3.8, .012)
for i, t in enumerate(np.arange(T0 + .36, C[4] - .1, .36)):
    vybuch(t, .16, prska=9), raketka(t - .30, .020, .30)
for t, d, f in ((2.30, .34, 415), (2.92, .40, 466), (3.40, .36, 392)):
    frkacka(t, d, .040, f)
hrej(T0, .152, ALR, .085, trubka, C[4]), hrej(T0, .152, ALR, .055, trubka, C[4], -5), melodie(T0, .152, ALR, .050, 12, "skrinka", C[4]), basa(T0 + .152, .152, [F_, CC, F_, BB], .13, C[4])
for i, t in enumerate(np.arange(T0, C[4] - .05, .152)):
    buben(t, .20) if i % 2 == 0 else sust(t, .045)
# ============================================================================ 2) je jedenáct dopoledne: gramofon se zadrhne a je ticho
desky(C[4] - .05, .17, .22), tikani(4.35, 6.4, .035)
for t, f in ((4.28, 500), (4.92, 430), (6.05, 460)):            # poslední kapky
    lup(t, .035, f, f * 1.7)
vrz(4.86, .30, .050, 260, 420), cvak(5.18, .10, 1200)
R0 = K["T_ROL"]
svist(R0 - .02, .34, .24, 300, 6000), nahani(R0, .28, .03, 260, 1700)
for i in range(6):                                              # vyletí nahoru a pleská
    plesk(R0 + .28 + .075 * i + .006 * i * i, .15 * .74 ** i)
for t, a in ((5.60, 2700), (5.72, 3100), (6.12, 2900)):         # ranní ptáci
    hlasek(t, (a, a * 1.18, a * .95), .08, .018, (2900, 4200), hr=3)
hlasek(5.86, (300, 420, 360), .16, .070, (600, 1300), drs=.7), hlasek(6.06, (330, 400, 290), .24, .070, (600, 1300), drs=.7)      # holub: vrkú
vrz(6.04, .30, .035, 180, 130)
# ============================================================================ 3) Na Kiribati ne! 4) hostina
R1 = K["T_KIR"]
UKU = ((60, 64, 67, 72), (60, 65, 69, 72), (59, 62, 67, 71), (60, 64, 67, 72))
roleta(R1, .14, .25), dopad(R1 + .25, .32, 66, .3), more(R1 + .2, 10.8, .055), pokrik(R1 + .80, .022, .5), vybuch(R1 + .80, .10, prska=8), vybuch(R1 + 1.05, .08, prska=8)      # „Kiribati“ musí být slyšet přes ránu
drnk(R1 + .27, C[7] - .05, .165, UKU, .060)
hrej(R1 + .27, .165, [(76, 2), (79, 1), (81, 2), (79, 1), (76, 2), (77, 2), (81, 1), (84, 3), (81, 2), (79, 2), (74, 1), (76, 2), (79, 1), (83, 2), (72, 4)], .045, skrinka, C[7] - .05)
zlodej(8.06, .13, [(52, 1), (55, 1), (54, 1), (64, 1)], .070, 8.60), svist(8.10, .22, .04, 900, 4000), lup(8.36, .13, 420, 1300), mlask(8.86, .050, 3)
svist(8.95, .75, .030, 300, 2200), cinkot(9.72, .030, (3136, 3951)), rana(10.12, .030, 2900), bublani(9.1, 10.6, .012)
# ============================================================================ 5) disko glóbus: s každou hodinou bouchne půlnoc jinde
svist(C[7] - .06, .30, .12, 400, 5000)
for i in range(7):
    t = C[7] + .40 * i
    if t > C[8] - .1:
        break
    buben(t, .42), buben(t + .20, .20, 48)
    sust(t + .10, .050), sust(t + .30, .050)
    b = (45, 45, 41, 41, 43, 43, 45)[i]
    for u, o in ((0, 0), (.10, 12), (.20, 0), (.30, 12)):
        hrej(t + u, 1, [(b + o, .09)], .075, trubka)
    for n in ((69, 72, 76), (69, 72, 76), (69, 72, 77), (69, 72, 77), (67, 71, 74), (67, 71, 74), (69, 72, 76))[i]:
        add(hudba, t + .20, housle(nota(n), .14), .040)
    cvak(t, .11, 1900), vybuch(t + .16, .075, prska=6)
    add(efekty, t + .16, skrinka(nota((81, 84, 88, 84, 86, 91, 93)[i]), .5), .030)
# ============================================================================ 6) Kiribati, 7) Samoa
more(C[8], C[9], .060), drnk(C[8], C[9], .15, UKU[:2], .055), roleta(C[9] - .04, .26, .24)
for t, a, b, d in ((13.26, 64, 67, .40), (13.70, 67, 72, .36), (14.10, 72, 69, .44)):      # havajská kytara klouže
    x = cas(d)
    add(hudba, t, np.sin(2 * np.pi * np.cumsum(nota(a) * 2 ** ((b - a) / 12 * np.clip(x / d * 1.6, 0, 1)) * (1 + .008 * np.sin(2 * np.pi * 6 * x))) / SR) * obal(d, .03, .12), .070)
for i, t in enumerate(np.arange(C[9], C[10] - .05, .1309)):     # bubnuje na hrnec, táta točí ohněm
    rana(t, .060 if i % 2 else .080, 620 if i % 2 else 540), dopad(t, .13, 120 if i % 4 else 80, .1)
    if i % 2 == 0:
        buben(t, .30, 60)
for t in np.arange(C[9] + .05, C[10] - .15, .2368):
    svist(t, .20, .065, 250, 2400)
add(efekty, C[9], sum_(C[10] - C[9], 2600, 10000) * (.5 + .5 * np.abs(np.sin(cas(C[10] - C[9]) * 27))), .016)
hrej(C[9] + .1, .131, [(69, 1), (69, 1), (72, 1), (69, 1), (76, 2), (72, 2), (69, 2)], .055, trubka, C[10])
# ============================================================================ 8) Tokio, 9) Dubaj
roleta(C[10] - .05, .26, .24), cinkot(C[10], .040, (2093, 2637, 3136, 4186)), zvon(C[10] + .19, .10, 98)
hrej(C[10] + .06, .105, [(81, 1), (77, 1), (76, 1), (72, 1), (71, 1), (69, 2), (76, 1), (77, 1)], .090, struna, C[11]), lup(16.60, .06, 900, 500)
x = cas(.36)
add(efekty, 16.64, np.sin(2 * np.pi * np.cumsum(1500 - 2600 * x) / SR) * obal(.36, .02, .08), .040)      # rolka vyklouzne z hůlek
roleta(C[11] - .05, .24, .24)
for i, z in enumerate("D-T-TD-T-D-T-TD-T-"):                    # darbuka
    t = C[11] + .02 + .083 * i
    if t < C[12] - .05 and z != "-":
        buben(t, .30, 70) if z == "D" else cvak(t, .055, 2300)
hrej(C[11] + .22, .12, [(74, 1), (75, 1), (78, 2), (79, 1), (78, 1), (75, 1), (74, 3)], .085, struna, C[12])
hlasek(17.46, (260, 420, 380, 230), .72, .045, (700, 1500), hr=12)      # máma zívá
for t in np.arange(C[11] + .33, C[12], .3307):
    lup(t, .045, 240, 520)
# ============================================================================ 10) rolety padají jedna přes druhou, táta do salátu
for i, (t, _) in enumerate(K["PADA"]):
    svist(t - .02, .18, .13, 400, 5000), dopad(t + .16, .22, 80 + 9 * i, .16), hrej(t + .16, 1, [((60, 62, 64, 65, 67, 69)[i], .16)], .11, trubka), hrej(t + .16, 1, [((64, 65, 67, 69, 71, 72)[i], .16)], .07, trubka)
    buben(t + .16, .22)
P0 = K["T_PLAC"]
svist(19.60, .34, .10, 200, 1500), plesk(P0, .30), cakanec(P0, .5, .16), dopad(P0, .34, 66, .3)
for i in range(6):
    rana(P0 + .02 + .045 * i, .070 * .8 ** i, 2400 + 310 * i)
prd(P0 + .20, .22, .055), rana(20.13, .05, 3300), mlask(20.18, .040, 1)
# ============================================================================ 11) u Londýna: Big Ben
vitr(C[13], C[14], .030), tikani(C[13] + .1, 22.6, .030)
for i, (n, u) in enumerate(((68, 0), (66, .46), (64, .92), (59, 1.38))):      # Westminsterské čtvrti
    zvon(20.55 + u, .060, nota(n)), add(hudba, 20.55 + u, skrinka(nota(n + 12), 1.6), .025)
B0 = K["T_BONG"]
zvon(B0, .34, 165), dopad(B0, .22, 55, .5), zvon(B0, .10, 330)
x = cas(.50)
add(efekty, B0 + .22, np.sin(2 * np.pi * np.cumsum(900 * np.exp(-x * 3.2)) / SR) * obal(.50, .05, .05), .055)      # máma padá jako strom
vrz(B0 + .20, .24, .040, 120, 90), dopad(B0 + .72, .42, 58, .4), latka(B0 + .72, .22, .08, 200, 2200), rana(B0 + .74, .05, 1700), cinkot(B0 + .79, .050, (2637, 3520)), kocka(B0 + .86, (430, 520, 470), .16, .06, .6)
# ============================================================================ 12) až na Azory: houpy, houpy… rup
more(C[14], C[15] - .4, .040)
for t, a in ((23.90, 1250), (24.52, 1400), (25.35, 1300)):      # racci
    hlasek(t, (a, a * 1.12, a * .8), .22, .012, (1700, 3200), hr=5), hlasek(t + .25, (a, a * 1.05, a * .75), .18, .010, (1700, 3200), hr=5)
hrej(C[14] + .04, .125, [(64, 1), (67, 1), (71, 1), (76, 2), (74, 1), (71, 1), (72, 1), (69, 1), (65, 1), (72, 2), (71, 1), (67, 1), (64, 2)], .080, struna, 25.5)
for i, t in enumerate((24.02, 24.46, 24.90)):
    vrz(t, .22, .045, 150 + 60 * i, 300 + 70 * i), svist(t + .04, .22, .04, 250, 1800), hlasek(t + .02, (210, 260, 200), .16, .012, (700, 1600), drs=.4), dopad(t + .20, .06, 160, .1)
U0 = K["T_UTR"]
add(efekty, U0 - .03, sum_(.26, 1200, 9000) * (np.sin(2 * np.pi * 47 * cas(.26)) > -.2) * obal(.26, .01, .06), .20), rana(U0, .06, 1200)      # ráááp
svist(U0 + .08, .42, .16, 200, 2400), latka(U0 + .10, .45, .10, 250, 2600), dopad(U0 + .45, .26, 60, .35)
lup(U0 + .50, .22, 240, 1100), vybuch(U0 + .52, .20, prska=12), pokrik(U0 + .58, .020, .4), hrej(U0 + .52, .11, [(72, 1), (76, 1), (79, 3)], .085, trubka)
# ============================================================================ 13) Tallinn, 14) a zalehneme
roleta(C[15] - .02, .26, .26), vybuch(C[15] + .28, .075, prska=6), vybuch(C[15] + .68, .060, prska=6)
melodie(27.16, .30, ALS, .060, 0, "skrinka", C[16] - .05), melodie(27.16, .30, ALS, .025, -12, "housle", C[16] - .05)
for i in range(4):                                              # kluk skáče po posteli
    pruzina(27.326 + .476 * i, .050, 170 + 12 * i)
cinkot(K["T_TUK"], .070, (2637, 3951), .02), rana(K["T_TUK"], .05, 2100)
svist(29.04, .40, .14, 300, 3600), pruzina(29.44, .20, 120), pruzina(29.53, .17, 140), latka(29.56, .42, .12, 250, 3000), dopad(29.96, .08, 110, .15)
x = cas(.22)
add(efekty, 30.22, np.sin(2 * np.pi * np.cumsum(1700 - 4200 * x) / SR) * obal(.22, .02, .04), .050), pruzina(30.44, .12, 190), kocka(30.47, (520, 760, 600), .24, .11)
hrej(29.46, .16, [(72, 1), (67, 1), (64, 1), (60, 3)], .07, pizz), cvak(30.84, .18, 1300)
# ============================================================================ 15) hodina před půlnocí: i balonek uchází
for t in (31.20, 32.62):
    chrap(t, .050, 1.0)
x = cas(1.72)
add(efekty, 31.42, np.tanh(2.4 * np.sin(2 * np.pi * np.cumsum(980 - 260 * x + 60 * np.sin(2 * np.pi * 5.4 * x)) / SR)) * (.45 + .55 * np.abs(np.sin(17 * x))) * obal(1.72, .06, .2), .030)
prd(33.06, .30, .070), lup(33.36, .05, 300, 180), hrej(31.3, .36, [(65, 1), (64, 1), (62, 1), (60, 3)], .05, housle)
# ============================================================================ 16) andílek 17) sedm hodin
sbor(33.64, 1.42, .070), chrap(33.9, .022, .5, 1.7), chrap(34.55, .022, .5, 1.7)
for i, n in enumerate((84, 88, 91, 96, 91, 96, 100)):
    add(hudba, 33.72 + .15 * i, skrinka(nota(n), 1.0), .024)
cvak(35.04, .11, 1500), cvak(35.20, .11, 1900)
S0 = K["T_SEDM"]
for i, t in enumerate(np.arange(S0, C[20] - .02, .042)):        # budík řinčí
    rana(t, .085, 2350 if i % 2 else 2800)
bzz(S0, .04), lup(S0 + .08, .20, 200, 1300), pruzina(S0 + .10, .10, 210), hrej(S0 + .10, .08, [(72, 1), (76, 1), (79, 1), (84, 2)], .080, trubka, C[20])
# ============================================================================ 18) živá střela: cirkus, sirka, doutnák
Z0, W0 = 36.35, K["T_BUM"]
hrej(C[20] + .02, .092, [(79, 1), (78, 1), (79, 1), (76, 1), (75, 1), (76, 1), (72, 1), (71, 1), (72, 1), (67, 2), (68, 1), (69, 1), (71, 1), (72, 1), (74, 1), (76, 2), (75, 1)], .075, trubka, W0 - .06)      # cirkusový motiv
basa(C[20] + .02, .184, [(48, (60, 64, 67)), (43, (59, 62, 65)), (48, (60, 64, 67))], .15, W0 - .06)
bubinek(36.4, W0 - .03, .055), nahani(36.6, W0 - 36.64, .035, 260, 1900)
add(efekty, 36.06, sum_(.20, 1800, 9000) * obal(.20, .02, .08), .09)      # škrtnutí
x = cas(W0 - Z0)
add(efekty, Z0, sum_(W0 - Z0, 3000, 12000) * (.55 + .45 * np.abs(np.sin(x * 61))) * obal(W0 - Z0, .04, .02), .045)
for t in np.sort(rng.uniform(Z0, W0, 30)):
    cvak(t, .030, rng.uniform(2500, 5000))
vrz(37.40, .16, .06, 160, 90)
vybuch(W0 + .02, .60, prska=16), dopad(W0 + .02, .5, 44, .5), svist(W0 + .04, .5, .20, 200, 5000)
# ============================================================================ 19) čas se zastaví a hraje valčík
x = cas(.7)
add(efekty, 37.78, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 3.4) + 30) / SR) * obal(.7, .02, .3), .070)      # zpomalení
DUN, dv = [(62, 1), (62, 1), (66, 1), (69, 1), (69, 3)], .185      # „Na krásném modrém Dunaji“
hrej(37.86, dv, DUN, .070, housle), hrej(37.86, dv, DUN, .080, trubka, 99, -12), melodie(37.86, dv, DUN, .050, 12, "skrinka")
for u, ak in ((5, (78, 81)), (6, (78, 81)), (8, (74, 78)), (9, (74, 78))):      # plim plim
    for n in ak:
        add(hudba, 37.86 + u * dv, pizz(nota(n), .4), .15), add(hudba, 37.86 + u * dv, skrinka(nota(n + 12), .8), .030)
for u, n in ((4, 38), (7, 38)):
    add(hudba, 37.86 + u * dv, pizz(nota(n), .7), .20)
svist(39.60, .34, .20, 300, 6500), nahani(39.60, .28, .04, 200, 1800)
dopad(39.98, .40, 56, .4), latka(39.94, .2, .07), dopad(40.08, .16, 90, .2)
for i in range(11):                                             # talíře, chlebíčky a příbory dopadají
    rana(39.92 + .040 * i, .090 * .90 ** i, rng.uniform(1500, 3900)), dopad(39.94 + .035 * i, .07, rng.uniform(110, 220), .09)
kocka(40.02, (700, 1000, 760), .26, .09), plesk(40.10, .10)
# ============================================================================ 20) párátka
for t, a, b in ((40.42, 380, 300), (41.34, 300, 390)):          # provaz se houpe
    vrz(t, .42, .040, a, b)
hrej(40.30, .46, [(48, 1), (47, 1), (46, 1), (45, 1)], .16, pizz), rana(40.72, .030, 2600), lup(40.98, .03, 600, 400)
rana(K["T_PARA"], .10, 4100), cvak(K["T_PARA"], .16, 3200), cvak(K["T_PARA"] + .05, .13, 2800), hrej(K["T_PARA"], 1, [(40, .3)], .22, pizz)
# ============================================================================ 21) šeptem
BRA = [(76, .5), (76, .5), (79, 2), (76, .5), (76, .5), (79, 2), (76, .5), (79, .5), (84, 1), (83, 1), (81, 1), (81, 1), (79, 1)]      # Brahmsova ukolébavka
melodie(42.18, .26, BRA, .038, 0, "skrinka", 45.0), vitr(42.1, 45.0, .012), more(42.1, 45, .006)
lup(K["T_PIF"], .11, 700, 1900), rana(K["T_PIF"], .030, 4300), cinkot(44.58, .040, (4186,)), cvak(K["T_ZHAS"], .16, 1300)
# ============================================================================ 22) naše půlnoc nad Prahou
vitr(C[24], C[25], .016)
for i, t in enumerate(np.arange(45.04, 49.0, .80)):
    zvon(t, .13 if i else .17, 147), zvon(t + .40, .050, 196)
for t, R, druh in K["OHNE"]:
    vybuch(t, .10 + .055 * R, daleko=True, prska=16 if druh == "v" else 5), raketka(t - .56, .018)
melodie(45.38, .345, ALS, .085, 0, "skrinka", 49.2), melodie(45.38, .345, ALS, .050, 0, "housle", 49.2), melodie(45.38, .345, ALS, .030, -12, "housle", 49.2)
for i, (b, ak) in enumerate((F_, CC, F_, BB)):
    t = 45.38 + .345 * (1 + 4 * i)
    if t < 49:
        d = min(1.40, 49.24 - t)
        for n in (b + 12, *ak):
            add(hudba, t, housle(nota(n), d), .020)
for i in range(3):                                              # táta chrápe a s každým výdechem zatroubí
    t = C[24] + i / .62
    chrap(t + .02, .11, .66)
    if t + .70 < C[25]:
        frkacka(t + .70, min(.50, C[25] - t - .72), .060, 349)
mlask(48.36, .075, 4, .19)
# ============================================================================ 23) v Mexiku je půlnoc!
MARI = [(79, 1), (76, 1), (79, 1), (84, 2), (83, 1), (81, 1), (79, 1), (81, 1), (79, 3), (77, 1), (74, 1), (77, 1), (83, 2), (81, 1), (79, 1), (77, 1), (74, 1), (72, 3)]      # vlastní mariachi na 6/8
for i in range(6):
    pruzina(C[25] + i / 1.95, .15, 130 + 8 * i)
for i, t in enumerate(np.arange(C[25], C[26], .1163)):
    sust(t, .060 if i % 2 else .040)
hrej(C[25] + .02, .125, [(67, 1), (72, 1), (76, 1), (79, 3), (76, 1), (79, 1), (84, 3)], .070, trubka, K["T_MEX"])
M0 = K["T_MEX"]
roleta(M0, .30, .26), vybuch(M0 + .30, .12, prska=9), vybuch(M0 + .72, .09, prska=9), pokrik(M0 + .34, .028, .6)
G7 = (55, 59, 62, 65, 71)
for od, do, g in ((M0 + .28, C[27] + .02, 1.), (C[27] + .30, 59.38, .8)):
    for r0 in np.arange(od, do, 3.0):
        hrej(r0, .125, MARI, .072 * g, trubka, do), hrej(r0, .125, [(pod(n), d) for n, d in MARI], .050 * g, trubka, do)
    drnk(od, do, .125, ((55, 60, 64, 67, 72), (55, 60, 64, 67, 72), G7, G7), .034 * g, (1, 0, 1, 1, 1, 0), 6, .30)
    for i, t in enumerate(np.arange(od, do - .05, .375)):
        hrej(t, 1, [((48, 43, 48, 43, 43, 38, 43, 47)[i % 8], .30)], .20 * g, pizz)
# ============================================================================ 24) a jak slavíte vy?
for t, sm in K["RAKETY"]:                                       # Budulínek prosviští, táta za ním
    svist(t, .95, .17, 300, 5500), hlasek(t + .16, (620, 900, 700), .55, .026, (1200, 2800), hr=8)
    for i in range(6):
        dopad(t + .52 + .17 * i, .09, 115, .1)
lup(54.05, .13, 420, 1300), cinkot(54.10, .035, (2093, 2637)), lup(56.24, .14, 500, 1600), cinkot(56.27, .045, (2637, 3951))
for u in (0, .13, .30):
    rana(56.70 + u, .10, 3520)
lup(57.24, .12, 500, 1500), dopad(57.28, .16, 60, .2), dopad(57.46, .12, 55, .2), cinkot(57.26, .040, (2093, 2637, 3136, 4186))
# ============================================================================ 25) za hodinu Denver… a znovu: tři!
lup(57.93, .14, 240, 1100), neon(58.05, .5, .020), hrej(57.97, .10, [(67, 1), (72, 1), (76, 3)], .045, trubka)
hlasek(59.36, (420, 520, 330), .28, .024, (800, 1700), hr=10), hlasek(59.40, (230, 280, 170), .28, .026, (600, 1400), hr=12)      # rodiče zasténají pod peřinou
latka(58.84, .34, .04, 250, 2800), svist(58.84, .26, .04), dopad(59.12, .10, 80, .15), svist(59.36, .18, .06, 300, 1800)
bubinek(59.42, 59.98, .060), nahani(59.42, .56, .045, 220, 1500), bublani(59.46, 59.98, .040)
for t in np.arange(59.46, 59.96, .068):
    latka(t, .05, .030, 900, 6000)

efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
S = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
hudba *= np.clip((.10 / np.sqrt((S[SR:] - S[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5      # sóla i tutti na podobnou hlasitost (průměr přes 1 s); pod hlasem ji ztis stáhne

UPRAVY = {13: "aecho=0.9:0.85:110|230|360:0.45|0.3|0.18"}      # „Juchůůů!“ v zastaveném čase má ozvěnu
TISE = (15,)                                                    # šeptaná věta smí být o kousek tišší
# místa titulků, kde by zakryly tvář nebo vtip: (od, do, y); základ je y 1235
POLOHY = ((0, 1.36, 1420), (1.36, 1.98, 1640), (1.98, 3.85, 1090), (3.85, 6.50, 1440), (6.50, 8.00, 1100), (8.00, 10.75, 200), (10.75, 13.20, 1590), (13.20, 14.65, 1480), (14.65, 16.00, 1450), (17.00, 18.35, 1470), (18.35, 19.50, 1080), (19.50, 20.35, 640),
          (23.70, 26.85, 1440), (26.85, 29.00, 1420), (31.10, 33.60, 1400), (35.00, 35.85, 260), (35.85, 37.75, 220), (37.75, 40.20, 1640), (40.20, 42.10, 1480), (42.10, 45.00, 1400), (49.25, 52.20, 1420), (52.20, 57.85, 1590), (57.85, 58.10, 1720), (58.10, 60.00, 1480))


def hlasy():
    """Věty s úpravami a posunutými titulky + zisky, které všechny srovnají na stejnou hlasitost."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    vety, slova, zisky = json.load(open(os.path.join(HERE, "silvestr_hlas/slova.json"))), [], {}
    for i, (v, z) in enumerate(zip(vety, ZAC)):
        jm = f"L{i:02d}.mp3"
        zisky[i] = float(np.clip(.12 / efektivni(soubor(jm)), .5, 5)) * (.8 if i in TISE else 1)
        zdroj, cil = os.path.join(HERE, "silvestr_hlas", jm), os.path.join(ven, jm)
        if i in UPRAVY:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", zdroj, "-af", UPRAVY[i], "-b:a", "192k", cil], check=True)
        else:
            shutil.copy(zdroj, cil)
        slova.append([[a, b, next((f"{{\\pos(540,{y})}}" for od, do, y in POLOHY if od <= z + a < do), "") + s] for a, b, s in v["slova"]])
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


if __name__ == "__main__":
    # 11 bloom: jen nejjasnější místa se rozostří a přičtou k obrazu
    zar = "split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=26,eq=saturation=1.3[c];[a][c]blend=all_mode=screen:all_opacity=0.42,format=gbrp"
    HL, ZI = hlasy()
    ven = sys.argv[2] if len(sys.argv) > 2 else "silvestr_FINAL.mp4"
    sloz(D, HL, ZAC, ven, ef=2.0, ztis=.80, zisky=ZI, filtr=zar, crf=20)
    nahled = os.path.join(HERE, "silvestr_NAHLED.jpg")
    if len(sys.argv) < 2 and os.path.exists(nahled):            # verze pro Shorts: náhled jako první snímek, celkem 60,03 s
        obrazek_na_zacatek(os.path.join(D, ven), nahled, os.path.join(D, ven.replace(".mp4", "_s_nahledem.mp4")), 60.03, 21)
