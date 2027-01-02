"""Časování výzvy na Instagram „Vymysli nám příběh!“ (15 s) pro obraz i zvuk, bez Blenderu."""
import json
import os

KONEC = 15.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vyzva_hlas")
VETY = [("K", "Hej, ty!"), ("K", "Vymysli nám příběh!"), ("M", "Napiš ho hned tady do komentářů!"), ("J", "A ty s nejvíc lajky moc rádi rozanimujeme!"), ("A", "Hlavní roli mám já.")]
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"]
DEL = [v["dl"] for v in SLOVA]
ZAC = [.34, 1.50, 3.95, 7.22, 11.24]
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]
slovo = lambda i, n: ZAC[i] + SLOVA[i]["slova"][n][0]
T_ARNY = slovo(1, 2)                                           # „příběh!“ – z krabice vykoukne Arny
T_DOLU = slovo(2, 2) - .05                                     # „Hned tady“ – ukáže dolů
T_BUB = slovo(2, 5) - .02                                      # „komentářů!“ – z mobilu se vyvalí bubliny
T_KAPR = slovo(3, 7) - .02                                     # „rozanimujeme!“ – komentář ožije
TUKY = [10.78, 11.00, 11.22, 11.42, 11.60, 11.77, 11.93, 12.08, 12.22, 12.35]      # Arny lajkuje sám sebe
T_NOS = 14.15                                                  # srdíčko přistane Arnymu na čumáku
STRIHY = [("a", 0.), ("b", 1.24), ("c", 3.74), ("d", 7.12), ("e", 10.52), ("f", 13.06)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
assert all(E(i) <= ZAC[i + 1] for i in range(4)) and E(4) < STRIHY[5][1] + .1, "věty se překrývají"
