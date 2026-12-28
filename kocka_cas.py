"""Časování filmu „Výchova kočky“ pro obraz i zvuk (bez Blenderu): věty, jejich začátky, okamžiky vtipů a střihy.
Hotový hlas (kocka_hlas/slova.json) jen posune střihy; bez něj platí odhad délek.
"""
import json
import os

KONEC = 60.
HLASY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kocka_hlas")
# kdo mluví, věta, odhad délky (než je hotový hlas), pauza před větou
VETY = [("M", "Jaký máte názor na výchovu koček?", 2.35, .10), ("M", "Kočka není pes. Já vím, já vím!", 2.6, .22), ("A", "No dovol?!", .9, .30),
        ("M", "Ale myslíte si, že se dá kočka skutečně vychovat?", 3.4, .22), ("M", "Já osobně si myslím, že ano.", 2.0, .16),
        ("M", "Svoji hnědou bestii mám podle mě docela slušně vychovanou.", 4.0, .28), ("A", "Bestii?", .7, .28), ("M", "Může prakticky všude, kam chce.", 2.1, .24),
        ("M", "Ale existují určitá pravidla a hranice.", 2.8, .18), ("A", "Jaká pravidla?", 1.1, .34), ("M", "Kuchyňská linka a sporák? Absolutní NE!", 3.3, .26), ("A", "Jasně.", .6, .26),
        ("M", "Neleze do talířů.", 1.35, .26), ("M", "Nekrade jídlo ze stolu.", 1.7, .16), ("A", "Nikdy.", .6, .46), ("M", "A moje pokojové rostliny? Naprosto zakázané území!", 3.9, .28), ("A", "Jaké rostliny?", 1.1, .26),
        ("M", "Samozřejmě vím, že kočka má svou hlavu.", 2.7, .28), ("M", "Ale zajímá mě, jak to máte doma vy.", 2.7, .16), ("M", "Dá se podle vás kočka vychovat?", 2.3, .20),
        ("M", "Nebo si jen myslíme, že ji máme vychovanou…", 3.4, .22), ("M", "zatímco ona nás má dokonale omotané kolem tlapky?", 4.2, .24), ("A", "No konečně jí to došlo.", 1.9, .62)]
DOJEZD = 2.3                                                   # závěrečný gag po poslední větě
SLOVA = json.load(open(f"{HLASY}/slova.json"))["1"] if os.path.exists(f"{HLASY}/slova.json") else None
DEL = [v["dl"] for v in SLOVA] if SLOVA else [v[2] for v in VETY]
MER = (KONEC - DOJEZD - sum(DEL)) / sum(v[3] for v in VETY)    # pauzy se natáhnou nebo stáhnou, ať film trvá přesně minutu
ZAC = []
for i_, v_ in enumerate(VETY):
    ZAC.append((ZAC[-1] + DEL[i_ - 1] if ZAC else 0.) + v_[3] * MER)
S = lambda i: ZAC[i]
E = lambda i: ZAC[i] + DEL[i]


def slovo(i, n):
    """Začátek n-tého slova věty i (od nuly)."""
    if SLOVA:
        return ZAC[i] + SLOVA[i]["slova"][n][0]
    q = VETY[i][1].split()
    return ZAC[i] + DEL[i] * sum(len(x) + 1 for x in q[:n]) / sum(len(x) + 1 for x in q)


P0 = .06                                                       # střih kousek před první hláskou
T_SV = slovo(5, 6) - .05                                       # „docela slušně vychovanou“ – rozsvítí se
D1 = [S(7) - P0 + (S(8) - S(7)) * i / 3 for i in range(4)]     # tři místa, kam Arny „může“
T_NE = slovo(10, 4) - .05                                      # „Absolutní NE!“
T_KR = S(13) + .50                                             # tlapka drapne řízek
T_ZA = slovo(15, 4) - .05                                      # „Naprosto zakázané území!“
DING = (S(17) + .42, S(17) + 1.62)                             # zvonek, na který chodí pamlsky
T_FIN = E(22) + .15                                            # závěrečný gag
CINK, SHOZ = T_FIN + .30, KONEC - .20
# záběry: jméno funkce v režii a začátek; konec je začátek dalšího
STRIHY = [("a1", 0.), ("a2", S(1) - P0), ("a3", S(2) - .08), ("b1", S(3) - P0), ("b2", S(4) - .08), ("c1", S(5) - .08), ("c2", T_SV), ("c3", S(6) - .08),
          ("d1a", D1[0]), ("d1b", D1[1]), ("d1c", D1[2]), ("d2", D1[3]), ("d3", S(9) - .08), ("e1", S(10) - P0), ("e2", T_NE), ("e3", S(11) - .08),
          ("f1", S(12) - P0), ("f2", S(13) - P0), ("f3", S(14) - .08), ("g1", S(15) - P0), ("g2", T_ZA), ("g3", S(16) - .08), ("h1", S(17) - P0), ("h2", S(18) - P0),
          ("i1", S(19) - P0), ("i2", S(20) - P0), ("i3", S(21) - P0), ("i4", S(22) - .62), ("i5", T_FIN)]
ZABERY = [(n, a, b) for (n, a), b in zip(STRIHY, [c for _, c in STRIHY[1:]] + [KONEC])]
assert all(b - a > .3 for _, a, b in ZABERY) and MER > .4, ("příliš krátký záběr", MER, ZABERY)
