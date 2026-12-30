"""Časování filmu „Skotsko: kdo vejde první“ pro obraz i zvuk (bez Blenderu): věty, pochodně, let tatínka, půlnoc, dary a střihy."""
import json
import math
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snezitko_hlas", "sk")
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
PRAVOPIS = {"Hogmanej": "Hogmanay", "Stounhejvenu": "Stonehavenu", "blek": "black", "ban": "bun", "viski": "whisky"}      # do titulků; hlas čte podle výslovnosti


def pravopis(s):
    for a, b in PRAVOPIS.items():
        s = s.replace(a, b)
    return s


VETY = [(v["kdo"], pravopis(v["text"])) for v in SLOVA]
DEL = [v["dl"] for v in SLOVA]
ZAC = [.10, 2.30, 2.80, 5.20, 5.92, 7.07, 10.02, 11.50, 13.66, 16.03, 16.92, 20.30, 21.84, 22.50, 25.10, 26.85, 27.74, 29.11,
       30.56, 33.17, 35.46, 36.34, 37.34, 39.20, 40.42, 46.04, 46.64, 50.36, 51.88, 54.00, 56.60, 58.50]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + min(DEL[i], SLOVA[i]["slova"][-1][1] + .06)      # konec řeči bez dozvuku
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]          # kdy začne n-té slovo věty i
TLUMENE = {}
T_STOP, T_BUM = .40, slovo(2, 4) + .16                          # Marmodl zastaví Kubu, lampa padá tátovi na hlavu
T_PAD, T_VITR = 9.72, 12.45                                    # dopad na ulici, poryv větru
T_L31, T_L1 = slovo(8, 3) - .12, slovo(8, 6) - .12              # odletí listy 31. prosince a 1. ledna
T_TMA = slovo(10, 5)                                     # „tmavá“: zhasne ulice, pak se rozsvítí pochodně
T_OHEN = slovo(10, 6)
T_VZLET, T_KOULE, T_ZBLUNK = 26.75, 28.95, 30.02               # táta se vznese, koule letí do moře, táta za ní
T_HOD = [T_KOULE - .72 + .12 * i for i in range(4)]             # kdy vrhači pustí koule
uhel_v = lambda t: 2 * math.pi * (1.1 * (t - 24.82) + .95 * max(0, t - 25.37) ** 2)      # tátova koule: čím dál rychleji
T_PULNOC = 30.54
T_VYS, T_TMV, T_MUZ = slovo(19, 2), slovo(19, 3), slovo(19, 4)  # fajfky ve svitku
T_VIK = slovo(22, 2)                                            # „připomíná“: Kuba je najednou Viking
DARY = [slovo(24, n) for n in (4, 7, 9, 12, 16)]      # uhlí, sůl, chleba, black bun, whisky
T_KON = slovo(24, 18) - .05                                             # Arny přidá konzervu
T_UKLOUZ, T_SPUNT, T_ARNY = 47.63, 48.48, 49.28                # náledí, špunt ve dveřích, vchází Arny
STRIHY = [("a1", 0.), ("a2", 2.28), ("a3", 5.16), ("a4", 7.60), ("b1", 9.40), ("b2", 11.42), ("b3", 13.64), ("c1", 16.86), ("c2", 20.24), ("d1", 22.42), ("d2", 25.02), ("d3", 26.00), ("d4", 27.70),
          ("e1", 30.50), ("e2", 35.38), ("e3", 36.30), ("e4", 37.30), ("f1", 40.38), ("f2", 46.00), ("f3", 47.48), ("f4", 49.23), ("g1", 51.82), ("g2", 53.88), ("g3", 56.55), ("g4", 58.10)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
Z = {n: (a, b) for n, a, b in ZABERY}
T_KLOB = Z["a4"][0] + 1.50                                      # stínidlo dopadne na sněžítko
T_SEDL, T_TLAP = S(27) - .30, S(31) + .42                       # Arny si sedne za prahem; tlapka zakryje objektiv

assert len(ZAC) == len(VETY) and all(b - a > .6 for _, a, b in ZABERY) and E(len(VETY) - 1) < KONEC
assert all(E(i) < S(i + 1) + .75 for i in range(len(VETY) - 1))      # do řeči si skočí jen kousek
assert [pravopis(SLOVA[24]["slova"][n][2]).lower().strip(",.") for n in (4, 7, 9, 12, 16)] == ["uhlí", "sůl", "chleba", "koláč", "whisky"]

if __name__ == "__main__":
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f} s)", "; ".join(f"{VETY[i][0]}: {VETY[i][1]} {S(i):.2f}–{E(i):.2f}" for i in range(len(VETY)) if S(i) < b and E(i) > a))
