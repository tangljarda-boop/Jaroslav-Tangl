"""Časování filmu „Ujíždí mi autobus!“ pro obraz i zvuk (bez Blenderu): věty, jejich začátky, okamžiky vtipů a střihy.
Hotový hlas (bus_hlas/slova.json) jen posune střihy; bez něj platí odhad délek.
"""
import json
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bus_hlas")
# kdo mluví, věta, odhad délky (než je hotový hlas), pauza před větou
VETY = [("K", "Ujíždí mi autobus! A honí mě máma v županu!", 3.4, 0.15), ("A", "Já se vezu.", 1.0, 0.18), ("K", "Jak se to stalo? Takhle!", 2.0, 0.3),
        ("K", "Brzo ráno jsem nastoupil do autobusu. A došlo mi, že jsem doma zapomněl batoh!", 5.6, 0.7), ("A", "A já skateboard.", 1.1, 0.22), ("K", "Hned jsme zpátky!", 1.0, 0.25),
        ("K", "Batoh, batoh, kde je batoh?!", 2.4, 0.75), ("A", "Máš ho na hlavě.", 1.1, 0.45), ("K", "Vyběhl jsem ven. A autobus mi odjíždí!", 2.9, 0.85), ("K", "Stůj! Počkej na mě!", 1.8, 0.25),
        ("M", "Kubo! Na silnici se neběhá!", 2.1, 0.55), ("J", "A mně stydne kafe!", 1.5, 0.05), ("K", "Jenže autobus se chtěl jenom otočit a vrátit se pro mě. Musel nejdřív pustit ostatní autobusy.", 6.4, 0.35),
        ("P", "Kubo! Já se jenom otáčím.", 1.9, 1), ("K", "Ehm... ahoj.", 1.2, 0.75), ("A", "Trapas.", .8, 0.35), ("K", "Ponaučení? Nezapomínejte věci doma!", 3.2, 0.45), ("A", "A vy nezapomeňte dát lajk a komentář.", 3.0, 0.35), ("K", "Můj batoh!", 1.1, 1.25)]

# ============================================================================ začátky vět: pauzy se natáhnou tak, aby film trval přesně KONEC
DOJEZD = 2.2                                                   # ticho s hudbou po posledním slově
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"] if os.path.exists(f"{HLASY}/slova.json") else None
DEL = [v["dl"] for v in SLOVA] if SLOVA else [v[2] for v in VETY]
MER = (KONEC - DOJEZD - sum(DEL)) / sum(v[3] for v in VETY)
ZAC = []
for i_, v_ in enumerate(VETY):
    ZAC.append((ZAC[-1] + DEL[i_ - 1] if ZAC else 0.) + v_[3] * MER)
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]


def slovo(i, n):
    """Kdy začne n-té slovo věty i (bez hlasu odhad podle pořadí)."""
    return ZAC[i] + (SLOVA[i]["slova"][n][0] if SLOVA else DEL[i] * n / len(VETY[i][1].split()))


T_TAKHLE, T_DOSLO, T_BATOH, T_MUSEL = slovo(2, 4), slovo(3, 6), slovo(3, 13), slovo(12, 11)
T_LAJK, T_KOM = slovo(17, 4), slovo(17, 6)
T_ZBLUNK = S(6) + 1.46                                         # pantofle dopadne tátovi do kafe; do střihu zbývá vteřina na jeho výraz
# ============================================================================ střihy: záběr, jeho začátek
STRIHY = [("a1", 0.), ("a2", slovo(0, 3) - .02), ("a3", S(1) - .10), ("a4", S(2) - .16), ("a5", T_TAKHLE - .04),
          ("b1", S(3) - .26), ("b2", slovo(3, 3) - .10), ("b3", T_DOSLO - .06), ("b4", S(4) - .10), ("b5", E(4) + .12),
          ("c1", E(5) + .52), ("c2", E(6) + .24), ("c3", E(7) + .52), ("c4", slovo(8, 3) - .10),
          ("d1", S(9) - .12), ("d2", E(9) + .12), ("d3", S(11) + .30),
          ("d4", E(11) + .20), ("e1", slovo(12, 5) - .10), ("e2", T_MUSEL - .12), ("e5", slovo(12, 14) - .06), ("e3", E(12) + .16), ("e4", S(13) - .10), ("f1", E(13) + .10), ("f2", slovo(14, 0) + .30), ("f3", S(15) - .12),
          ("f4", E(15) + .34), ("f5", S(17) - .18), ("g1", E(17) + .28), ("g2", S(18) - .14), ("g3", E(18) + .32)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
Z = {n: (a, b) for n, a, b in ZABERY}
assert all(b - a > .6 for _, a, b in ZABERY) and MER > .4 and abs(E(18) + DOJEZD - KONEC) < 1e-6

if __name__ == "__main__":
    print("MER", round(MER, 3))
    for n, a, b in ZABERY:
        print(f"{n} {a:6.2f}–{b:5.2f} ({b - a:4.2f} s)", "; ".join(f"{VETY[i][0]}: {VETY[i][1]} {S(i):.2f}–{E(i):.2f}" for i in range(len(VETY)) if S(i) < b and E(i) > a))
