"""Časování filmu „Japonsko: 108 úderů a zlozvyky“ pro obraz i zvuk (bez Blenderu): věty, údery zvonu, počítadlo a střihy."""
import json
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snezitko_hlas", "jp")
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
VETY = [(v["kdo"], v["text"]) for v in SLOVA]
DEL = [v["dl"] for v in SLOVA]
ZAC = [.12, 2.20, 4.40, 6.55, 7.40, 11.00, 13.20, 16.35, 19.25, 20.60, 22.70, 25.30, 27.05, 29.50, 32.90, 34.05, 37.30, 41.30, 43.00, 44.50, 46.00, 49.20, 50.40, 53.25, 53.60, 55.70, 57.05, 58.25, 59.35]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]          # kdy začne n-té slovo věty i
TLUMENE = {}
T_PAD, T_PST, T_LAVINA, T_NARAZ = 10.42, 11.92, 12.55, 21.95      # dopad do sněhu, „pšššt“, sníh z brány, průlet papírovou stěnou
T_KOUS, T_PLESK = 34.95, 36.05                                 # překousnutí nudle, konec nudle plácne tátu
UDER = [37.10, 40.70, 42.60, 44.20, 47.30]                     # první údery; pak už to jde ráz na ráz
GEJZIR = (47.62, 49.30)                                        # z Arnyho tryskají zlozvyky, počítadlo letí ke 107
T_108 = 54.30                                                  # poslední úder, přesně po půlnoci
T_DOPAD = 55.10                                                # zpátky na gauči
STRIHY = [("a1", 0.), ("a2", 2.10), ("a3", 4.30), ("a4", 7.30), ("b1", 10.10), ("b2", 13.10), ("b3", 16.30), ("b4", 19.20), ("b5", 22.50), ("c1", 27.00), ("c2", 29.40), ("c3", 30.80), ("c4", 34.00),
          ("e1", 36.90), ("e2", 41.00), ("e3", 42.60), ("e4", 44.20), ("e5", 45.90), ("f1", 50.30), ("f2", 53.20), ("g1", T_DOPAD), ("g2", 57.00), ("g3", 58.20)]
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
