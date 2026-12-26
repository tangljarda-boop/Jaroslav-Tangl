"""
„Šest rad na Shorts“ – 7–8 minut, 16:9, 24 sn./s. Jarpos vypráví Danovy rady, Marmodl kontroluje nápovědu YouTube, Arnymod odmítá spadnout ze skříně.

  blender -b --factory-startup -P rady_scena.py -- nahled zaber1,studio [snímků] [díl/dílů]     rychlé náhledy
  … -- plan [jména] [díl/dílů]         spočítá, co je potřeba vykreslit            … -- kresli [jména]     vykresluje (procesů může běžet víc najednou)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rady_svet import *          # noqa: E402,F403

KN_Z, KN_O, KN_L = kniha()
TEL = telefon("mobil")


# ---------------------------------------------------------------------------- úvod
@zaber("studio", 0, S(0, "a"), ((.3, -4.3, 1.45), (-.25, .9, 1.25), 34), k2=((1.0, 0, 0), (1.08, -.02, -.01)), ost=((-1.2, .6, 1.2), 5.6))
def u1(t):
    kresli("monitor", "pocitadlo", cislo=7, popis="zhlédnutí", w_=1280, h=720)
    hraj(A, cici(t, (-2.0, 1.22, 1.97), 20))
    hraj(J, mluv(J, t, -.9, .1, -12, [(-1, "telefon", {}), (.9, "vyklad", {})], pohled=lambda t: (-2.0, 1.2, 2.2) if t < .8 else "kam"))
    v_ruce(TEL, J, "R", T((0, .02, .03)))
    kresli("mobil", "feed", poz=6)


if __name__ == "__main__":
    main()
