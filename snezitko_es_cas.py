"""Časování filmu „Španělsko: závod s půlnocí“ pro obraz i zvuk (bez Blenderu): věty, údery zvonu po třech vteřinách a střihy."""
import json
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snezitko_hlas", "es")
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
PRAVOPIS = {"Nočevjechu": "Nochevieju", "Olé!": "¡Olé!", "Feliz Año Nuevo!": "¡Feliz Año Nuevo!"}      # do titulků; hlas čte podle výslovnosti


def pravopis(s):
    for a, b in PRAVOPIS.items():
        s = s.replace(a, b)
    return s


VETY = [(v["kdo"], pravopis(v["text"])) for v in SLOVA]
DEL = [v["dl"] for v in SLOVA]
UDER = [17.5 + 3. * k for k in range(12)]                      # skutečné tempo: každé tři vteřiny jedna kulička
MESICE = "LEDEN ÚNOR BŘEZEN DUBEN KVĚTEN ČERVEN ČERVENEC SRPEN ZÁŘÍ ŘÍJEN LISTOPAD PROSINEC".split()
ZAC = [.10, 3.26, 4.52, 5.32, 7.46, 8.75, 9.36, 10.70, 11.90, 13.66, 14.80, 16.55, 17.62, 18.08, 19.62, 20.85, 24.70, 26.75, 27.60, 28.40, 29.70, 30.50, 31.30, 33.20, 36.10, 37.10,
       38.28, 40.98, 42.00, 42.90, 45.20, 45.90, 47.80, 48.95, 50.75, 52.75, 54.42, 55.80, 57.45, 58.72]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]          # kdy začne n-té slovo věty i
TLUMENE = {23: 650}                                            # Kuba s plnou pusou: propustí jen spodní tóny
T_DOPAD = 52.62                                                # rodina spadne z rozbitého kouzla na gauč
STRIHY = [("a1", 0.), ("a2", 3.24), ("a3", 4.52), ("a4", 7.36), ("b1", 8.68), ("b2", 10.66), ("b3", 13.60), ("b4", 16.40), ("c1", UDER[0]), ("c2", UDER[1]), ("c3", UDER[2]), ("c4", UDER[3]), ("c5", UDER[4]),
          ("c6", UDER[5]), ("c7", UDER[6]), ("c8", 38.24), ("c9", 41.74), ("c10", UDER[9]), ("c11", UDER[10]), ("c12", 50.42), ("d1", T_DOPAD), ("d2", 55.76), ("d3", 57.40)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
Z = {n: (a, b) for n, a, b in ZABERY}
assert len(ZAC) == len(VETY) and all(b - a > .6 for _, a, b in ZABERY) and E(len(VETY) - 1) < KONEC
assert all(E(i) < S(i + 1) + .75 for i in range(len(VETY) - 1))      # do řeči si skočí jen kousek

if __name__ == "__main__":
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f} s)", "; ".join(f"{VETY[i][0]}: {VETY[i][1]} {S(i):.2f}–{E(i):.2f}" for i in range(len(VETY)) if S(i) < b and E(i) > a))
