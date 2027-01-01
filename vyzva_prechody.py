"""Přechody výzvy na Instagram: python s cv2, vyzva_prechody.py zdroj cíl. Švih u letících záběrů, jinde měkké prolnutí."""
import sys

from drift_prechody import prechody
from vyzva_cas import KONEC, STRIHY

if __name__ == "__main__":
    prechody(*sys.argv[1:3], FILM=STRIHY, konec=KONEC, JIZDA={"b", "c", "d", "e"}, TVRDE=set())
