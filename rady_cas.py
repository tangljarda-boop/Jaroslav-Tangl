"""Časová osa videa „Šest rad na Shorts“ (bez Blenderu): kdy začíná která věta a slovo, úrovně pusy a důrazy z hlasu."""
import json
import math
import os
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
VETY = json.load(open(os.path.join(HERE, "rady_hlas", "slova.json")))
KARTA = 4.4                                                       # kapitola s klapkou a dalším pokusem s kočkou
KARTY = {6: 1, 23: 2, 30: 3, 41: 4, 52: 5, 64: 6}                  # před kterou větou je která rada
NAVIC = {n: KARTA for n in KARTY} | {1: .15, 5: .25, 7: .25, 13: .2, 17: .15, 18: .95, 21: .5, 24: .2, 27: .3, 32: .9, 37: 1.3, 38: .35, 41: KARTA + .2, 44: .3, 49: .35, 50: .9, 54: .3, 58: .3, 61: .7, 62: .3, 63: .5, 64: KARTA + .6, 66: .7, 67: .45, 68: .35, 69: .65,
                                        70: .6, 71: .9, 72: 1.25, 73: 1.3, 74: .2, 75: .35, 76: .5, 77: .25, 78: .8, 79: .5, 81: .5, 82: .7, 83: .4, 84: .35}
_norm = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum())
ZAC, _t = [], .55
for _i, _v in enumerate(VETY):
    _t += NAVIC.get(_i, 0)
    ZAC.append(round(_t * FPS) / FPS)
    _t = ZAC[-1] + _v["dl"] + min(.45, max(.2, _v["mezera"]))
KONEC_RECI = _t


def Z(i):
    """Začátek věty i."""
    return ZAC[i]


def E(i):
    """Konec věty i."""
    return ZAC[i] + VETY[i]["dl"]


# závěr po poslední větě, společný pro obraz i zvuk (na dvanáctiny, aby se po posunu řeči nemusel znovu kreslit)
VYPNUTO = math.ceil((E(len(ZAC) - 1) + 1.35) * 12) / 12              # cvakne vypínač
PAD0 = VYPNUTO + 1.35                                               # kocour se odrazí
PAD1 = PAD0 + .56                                                   # a dopadne
NAVRAT = PAD1 + 3.0                                                 # na chodbě se ozvou kroky
SKOK = NAVRAT + 1.10                                                # kocour vyskočí zpátky na skříň
NAKUK = NAVRAT + 2.35                                               # Jarpos nakoukne ze dveří
KLID = NAVRAT + 6.6                                                 # široký tmavý pokoj pro závěrečné prvky YouTube
KONEC = round((KLID + 8) * FPS) / FPS


def S(i, slovo, n=1):
    """Kdy ve větě i zazní n-té slovo začínající na „slovo“."""
    p = _norm(slovo)
    for a, b, s in VETY[i]["slova"]:
        if _norm(s).startswith(p):
            n -= 1
            if n == 0:
                return ZAC[i] + a
    raise ValueError(f"ve větě {i} není slovo {slovo}: {VETY[i]['text']}")


def veta(t):
    """Která věta zní v čase t (−1 = ticho)."""
    for i in range(len(ZAC)):
        if ZAC[i] <= t < E(i):
            return i
    return -1


def usta(t, kdo):
    """Úroveň otevření pusy 0–3 (po dvanáctinách vteřiny) podle hlasitosti hlasu."""
    i = veta(t)
    if i < 0 or VETY[i]["kdo"] != kdo:
        return 0
    u = VETY[i].get("usta") or [1, 2, 3, 2, 0, 2, 3, 1, 2, 0]
    n = int((t - ZAC[i]) * 12 + 1e-6)
    return u[n] if n < len(u) and VETY[i].get("usta") else u[n % len(u)] if not VETY[i].get("usta") else 0


def durazy(kdo):
    """Časy důrazů v řeči mluvčího (na kývnutí hlavou)."""
    return [ZAC[i] + a for i, v in enumerate(VETY) if v["kdo"] == kdo for a in v.get("duraz", [v["dl"] * .3, v["dl"] * .75])]


if __name__ == "__main__":
    for i, v in enumerate(VETY):
        print(f"{i:3d} {v['kdo']} {ZAC[i]:7.2f}–{E(i):7.2f}  {v['text']}")
    print("konec řeči", round(KONEC_RECI, 2), "konec videa", KONEC, f"= {int(KONEC // 60)}:{KONEC % 60:04.1f}")
