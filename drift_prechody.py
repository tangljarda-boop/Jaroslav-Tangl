"""Čisté přechody filmu „Bokem na Ještěd“: python3 drift_prechody.py zdroj cíl
Mezi jízdami krátký švih (oba záběry ujíždějí stejným směrem a rozmažou se), jinde rychlé měkké prolnutí. Hotové snímky se jen odkážou, přepočítají se pouze ty u střihů."""
import os
import sys

import cv2
import numpy as np

from drift_cas import FILM, FPS, KONEC_F

JIZDA = {"a3", "a4", "a5", "b1", "b2", "b3", "d3", "m1", "v1", "m2", "p1", "e1", "e3", "e4", "f1", "f2"}
TVRDE = {"b4", "e5", "e8", "h2"}                                    # suchá Arnyho pointa, náraz a škubnutí lanem potřebují ostrý střih


def svih(im, posun, sirka):
    """Posun do strany s rozmazáním ve směru pohybu, okraje zrcadlově, ať nikde není černá."""
    h, w = im.shape[:2]
    im = cv2.warpAffine(im, np.float32([[1, 0, posun * w], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REFLECT_101)
    k = max(1, int(sirka * w)) | 1
    return cv2.blur(cv2.blur(im, (k, 1), borderType=cv2.BORDER_REFLECT_101), (k // 2 | 1, 1), borderType=cv2.BORDER_REFLECT_101)


def prechody(zdroj, cil, FILM=FILM, konec=KONEC_F, JIZDA=JIZDA, TVRDE=TVRDE):
    n_ = round(konec * FPS)
    os.makedirs(cil, exist_ok=True)
    cti = lambda i: cv2.imread(f"{zdroj}/{i:04d}.png").astype(np.float32)
    nove = {}
    for j in range(1, len(FILM)):
        a, b = FILM[j - 1][0], FILM[j][0]
        c = int(np.ceil(FILM[j][1] * FPS - 1e-4))              # první snímek nového záběru
        if b in TVRDE:
            continue
        if a in JIZDA and b in JIZDA:
            sm = 1 if j % 2 else -1
            for q, (p, r) in enumerate(((.03, .05), (.10, .14), (.24, .30))):
                nove[c - 3 + q] = svih(cti(c - 3 + q), sm * p, r)
            for q, (p, r) in enumerate(((.20, .26), (.08, .12), (.02, .04))):
                nove[c + q] = svih(cti(c + q), -sm * p, r)
            nove[c - 1], nove[c] = .72 * nove[c - 1] + .28 * nove[c], .28 * nove[c - 1] + .72 * nove[c]
        else:
            d = 8 if b == "g2" else 4
            posl = cti(c - 1)
            for q in range(d):
                u = (q + 1) / (d + 1)
                u = u * u * (3 - 2 * u)
                nove[c + q] = (1 - u) * posl + u * cti(c + q)
    for i in range(n_):
        f = f"{cil}/{i:04d}.png"
        if os.path.lexists(f):
            os.remove(f)
        if i in nove:
            cv2.imwrite(f, np.clip(nove[i], 0, 255).astype(np.uint8))
        else:
            os.symlink(os.path.abspath(f"{zdroj}/{i:04d}.png"), f)
    print("přechodů", len(FILM) - 1 - len(TVRDE), "přepočteno snímků", len(nove), "z", n_)


if __name__ == "__main__":
    prechody(*sys.argv[1:3])
