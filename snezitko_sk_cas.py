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
ZAC = [.10, 2.15, 2.70, 5.12, 6.02, 7.18, 9.98, 11.45, 13.55, 16.12, 17.05, 19.72, 20.92, 21.70, 24.45, 26.25, 27.05, 28.62,
       30.00, 32.55, 34.72, 35.62, 36.52, 38.45, 39.72, 45.48, 46.10, 49.95, 51.75, 53.95, 56.78, 58.62]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]          # kdy začne n-té slovo věty i
TLUMENE = {}
T_STOP, T_BUM = .40, slovo(2, 4) + .16                          # Marmodl zastaví Kubu, lampa padá tátovi na hlavu
T_PAD, T_VITR = 9.62, 12.10                                    # dopad na ulici, poryv větru
T_L31, T_L1 = slovo(8, 3) - .12, slovo(8, 6) - .12              # odletí listy 31. prosince a 1. ledna
T_TMA = slovo(10, 5)                                     # „tmavá“: zhasne ulice, pak se rozsvítí pochodně
T_OHEN = slovo(10, 6)
T_VZLET, T_KOULE, T_ZBLUNK = 26.10, 28.30, 29.42               # táta se vznese, koule letí do moře, táta za ní
T_HOD = [T_KOULE - .72 + .12 * i for i in range(4)]             # kdy vrhači pustí koule
uhel_v = lambda t: 2 * math.pi * (1.1 * (t - 24.2) + .95 * max(0, t - 24.75) ** 2)      # tátova koule: čím dál rychleji
T_PULNOC = 29.90
T_VYS, T_TMV, T_MUZ = slovo(19, 2), slovo(19, 3), slovo(19, 4)  # fajfky ve svitku
T_VIK = slovo(22, 2)                                            # „připomíná“: Kuba je najednou Viking
DARY = [slovo(24, n) for n in (4, 7, 9, 12, 16)]      # uhlí, sůl, chleba, black bun, whisky
T_KON = E(24) - .28                                             # Arny přidá konzervu
T_UKLOUZ, T_SPUNT, T_ARNY = 47.10, 47.95, 48.75                # náledí, špunt ve dveřích, vchází Arny
STRIHY = [("a1", 0.), ("a2", 2.12), ("a3", 5.08), ("a4", 7.50), ("b1", 9.30), ("b2", 11.40), ("b3", 13.50), ("c1", 16.98), ("c2", 19.68), ("d1", 21.64), ("d2", 24.40), ("d3", 25.30), ("d4", 27.00),
          ("e1", 29.86), ("e2", 34.60), ("e3", 35.56), ("e4", 36.46), ("f1", 39.66), ("f2", 45.40), ("f3", 46.95), ("f4", 48.70), ("g1", 51.68), ("g2", 53.80), ("g3", 56.70), ("g4", 58.30)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
Z = {n: (a, b) for n, a, b in ZABERY}
T_KLOB = Z["a4"][0] + 1.50                                      # stínidlo dopadne na sněžítko
T_SEDL, T_TLAP = S(27) - .30, S(31) + .42                       # Arny si sedne za prahem; tlapka zakryje objektiv

assert len(ZAC) == len(VETY) and all(b - a > .6 for _, a, b in ZABERY) and E(len(VETY) - 1) < KONEC
assert all(E(i) < S(i + 1) + .75 for i in range(len(VETY) - 1))      # do řeči si skočí jen kousek
assert [SLOVA[24]["slova"][n][2].lower().strip(",.") for n in (4, 7, 9, 12, 16)] == ["uhlí", "sůl", "chleba", "koláč", "whisky"]

if __name__ == "__main__":
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f} s)", "; ".join(f"{VETY[i][0]}: {VETY[i][1]} {S(i):.2f}–{E(i):.2f}" for i in range(len(VETY)) if S(i) < b and E(i) > a))
