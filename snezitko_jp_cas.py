"""Časování filmu „Japonsko: 108 úderů a zlozvyky“ pro obraz i zvuk (bez Blenderu): věty, údery zvonu, počítadlo a střihy."""
import json
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snezitko_hlas", "jp")
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
VETY = [(v["kdo"], v["text"]) for v in SLOVA]
DEL = [v["dl"] for v in SLOVA]
ZAC = [.12, 1.84, 4.22, 6.54, 7.74, 11.00, 13.16, 16.14, 19.46, 20.80, 22.64, 25.48, 27.24, 29.74, 32.95, 34.02, 37.20, 41.33, 43.02, 44.71, 46.10, 49.12, 50.14, 52.96, 53.34, 55.35, 57.22, 58.28, 59.36]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + min(DEL[i], SLOVA[i]["slova"][-1][1] + .06)      # konec řeči bez dozvuku
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]          # kdy začne n-té slovo věty i
TLUMENE = {}
T_PAD, T_PST, T_LAVINA, T_NARAZ = 10.47, 11.90, 12.55, 22.06      # dopad do sněhu, „pšššt“, sníh z brány, průlet papírovou stěnou
T_TLAPA = slovo(11, 3) - .05                                   # kocour se taky hlásí o stovku
T_KOUS, T_PLESK = 34.88, 35.98                                 # překousnutí nudle, konec nudle plácne tátu
UDER = [37.05, 40.78, 42.58, 44.16, 47.25]                     # první údery; pak už to jde ráz na ráz
GEJZIR = (47.57, 49.20)                                        # z Arnyho tryskají zlozvyky, počítadlo letí ke 107
T_108 = 54.02                                                  # poslední úder, přesně po půlnoci
T_DOPAD = 54.97                                                # zpátky na gauči
STRIHY = [("a1", 0.), ("a2", 1.80), ("a3", 4.15), ("a4", 7.66), ("b1", 10.15), ("b2", 13.10), ("b3", 16.10), ("b4", 19.42), ("b5", 22.56), ("c1", 27.20), ("c2", 29.70), ("c3", 31.00), ("c4", 33.98),
          ("e1", 36.85), ("e2", 41.05), ("e3", 42.58), ("e4", 44.16), ("e5", 46.00), ("f1", 50.08), ("f2", 52.90), ("g1", T_DOPAD), ("g2", 57.18), ("g3", 58.24)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
Z = {n: (a, b) for n, a, b in ZABERY}


def pocet(t):
    """Počítadlo úderů: 1 … 5 po jednom, při gejzíru až na 107, pak 108."""
    if t >= T_108:
        return 108
    a, b = GEJZIR
    if t >= a:
        return min(107, 5 + int(102 * min(1, (t - a) / (b - a)) ** 1.3 + 1e-6))
    return sum(t >= z for z in UDER)


assert len(ZAC) == len(VETY) and all(b - a > .6 for _, a, b in ZABERY) and E(len(VETY) - 1) < KONEC
assert all(E(i) < S(i + 1) + .75 for i in range(len(VETY) - 1))      # do řeči si skočí jen kousek
assert [pocet(t) for t in (0, UDER[0], GEJZIR[1], T_108)] == [0, 1, 107, 108]

if __name__ == "__main__":
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f} s)", "; ".join(f"{VETY[i][0]}: {VETY[i][1]} {S(i):.2f}–{E(i):.2f}" for i in range(len(VETY)) if S(i) < b and E(i) > a))
