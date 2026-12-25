"""Dopisy pro „Guláš od Ježíška“: python3 gulas_textury.py složka_s_písmem → gulas_textury/*.png (6 řádků nad sebou, scéna je umí psát postupně)."""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gulas_textury")
os.makedirs(D, exist_ok=True)
S, V, R = 768, 1024, 6
random.seed(3)


def pismo(v):
    f = ImageFont.truetype(os.path.join(sys.argv[1], "Caveat%5Bwght%5D.ttf"), v)
    f.set_variation_by_axes([700])
    return f


def papir(barva, linka):
    im = Image.new("RGB", (S, V), barva)
    d = ImageDraw.Draw(im)
    for _ in range(900):                                       # vlákna papíru
        x, y = random.randrange(S), random.randrange(V)
        d.line((x, y, x + random.randrange(-14, 15), y + random.randrange(-5, 6)), fill=tuple(int(c * random.uniform(.95, 1.02)) if c < 250 else c for c in Image.new("RGB", (1, 1), barva).getpixel((0, 0))))
    for i in range(1, R + 1):
        d.line((40, i * V // R - 26, S - 40, i * V // R - 26), fill=linka, width=3)
    return im


def hvezda(d, x, y, r, c):
    from math import cos, pi, sin
    d.polygon([(x + (r if i % 2 == 0 else r * .45) * sin(pi * i / 5), y - (r if i % 2 == 0 else r * .45) * cos(pi * i / 5)) for i in range(10)], fill=c)


for jm, barva, linka, radky in (
        ("kluk", "#FBF6E9", "#C9D8EC", (("Milý Ježíšku,", 128, "#27408B"), ("přeju si:", 118, "#27408B"), ("PEČIVO", 150, "#27408B"), ("BRAMBORY", 150, "#27408B"), ("GULÁŠ!!!", 168, "#C8232C"), ("+ samolepky", 132, "#C8232C"))),
        ("jezisek", "#FFF1CF", "#EBCF94", (("Milý Kubmode,", 142, "#8A4B12"), ("guláš by se mi", 132, "#8A4B12"), ("cestou zkazil.", 132, "#8A4B12"), ("Posílám suroviny.", 116, "#8A4B12"), ("Uvařte si ho!", 138, "#8A4B12"), ("Ježíšek", 170, "#C8232C")))):
    im = papir(barva, linka)
    im.save(f"{D}/{jm}_prazdny.png")
    d = ImageDraw.Draw(im)
    for i, (txt, v, c) in enumerate(radky):                    # GULÁŠ níž, aby jeho čárky nekoukaly z řádku nad ním dřív, než se napíše
        d.text((54 if jm == "kluk" else 48, (i + 1) * V // R - (12 if txt[0] == "G" else 34)), txt, font=pismo(v), fill=c, anchor="ls", stroke_width=2, stroke_fill=c)
    if jm == "jezisek":
        hvezda(d, 640, 5.5 * V / R, 62, "#E8A521"), hvezda(d, 690, .28 * V / R, 26, "#E8A521"), hvezda(d, 40, .24 * V / R, 18, "#E8A521")
    im.save(f"{D}/{jm}.png")
