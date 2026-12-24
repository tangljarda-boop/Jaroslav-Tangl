"""Textury pro „Seznam přání“ (tapeta, koberec, katalog, seznamy, obrázek se siluetami): python3 prani_textury.py složka_s_písmem → prani_textury/*.png"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prani_textury")
RUKA = os.path.join(sys.argv[1], "PatrickHand-Regular.ttf")
TUC = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F = lambda p, s: ImageFont.truetype(p, s)
rn = random.Random(5)


def hvezda(d, x, y, r, c, n=5, q=.45, a0=0):
    d.polygon([(x + (r if i % 2 == 0 else r * q) * math.sin(math.pi * i / n + a0), y - (r if i % 2 == 0 else r * q) * math.cos(math.pi * i / n + a0)) for i in range(2 * n)], fill=c)


def ikona(im, n, x, y, s):
    a = Image.open(f"{D}/ikona_{n}.png").resize((s, s), Image.LANCZOS)
    im.paste(a, (int(x - s / 2), int(y - s / 2)), a)


def krouzek(d, x, y, rx, ry, c=(200, 30, 34), w=7):
    """Přání zakroužkované červenou propiskou."""
    for k in range(2):
        d.line([(x + (rx + 5 * k + 4 * math.sin(3 * a + k)) * math.cos(a + .4 * k), y + (ry + 4 * k) * math.sin(a + .4 * k)) for a in (i * 2 * math.pi / 46 for i in range(50))], fill=c, width=w, joint="curve")


# --- tapeta: proužky a drobné hvězdičky (teplá retro paleta)
im = Image.new("RGB", (512, 512), "#CDB48F")
d = ImageDraw.Draw(im)
for i in range(4):
    d.rectangle((i * 128, 0, i * 128 + 62, 512), fill="#BFA078")
    d.rectangle((i * 128 + 64, 0, i * 128 + 67, 512), fill="#A8553F")
for i in range(4):
    for j in range(4):
        hvezda(d, i * 128 + 98, j * 128 + 34 + (i % 2) * 64, 13, "#A8553F", 4, .35)
        d.ellipse((i * 128 + 25, j * 128 + 60 + (i % 2) * 64, i * 128 + 37, j * 128 + 72 + (i % 2) * 64), fill="#587455")
im.save(D + "/tapeta.png")

# --- koberec: vínový s okrovým lemem a kosočtverci
im = Image.new("RGB", (900, 600), "#7A2B24")
d = ImageDraw.Draw(im)
for i, c in ((0, "#D5B279"), (16, "#7A2B24"), (34, "#2F5D50"), (62, "#D5B279"), (72, "#8E3A2C")):
    d.rectangle((i, i, 900 - i, 600 - i), fill=c)
for x in range(0, 900, 44):
    for y in (48, 552):
        d.polygon([(x, y), (x + 11, y - 9), (x + 22, y), (x + 11, y + 9)], fill="#D5B279")
for y in range(80, 540, 44):
    for x in (48, 852):
        d.polygon([(x, y - 11), (x + 9, y), (x, y + 11), (x - 9, y)], fill="#D5B279")
for k_, c in ((1., "#D5B279"), (.92, "#2F5D50"), (.70, "#D5B279"), (.64, "#8E3A2C"), (.36, "#D5B279"), (.28, "#305647")):
    d.polygon([(450 - 330 * k_, 300), (450, 300 - 200 * k_), (450 + 330 * k_, 300), (450, 300 + 200 * k_)], fill=c)
im.save(D + "/koberec.png")

# --- katalog: obálka (vpravo přední, vlevo zadní strana) a rozevřená dvojstrana s červenými kroužky
im = Image.new("RGB", (1200, 860), "#B8232C")
d = ImageDraw.Draw(im)
for _ in range(90):
    x, y, r_ = rn.randrange(1200), rn.randrange(860), rn.choice((3, 4, 6))
    d.ellipse((x - r_, y - r_, x + r_, y + r_), fill="#E9C9B0")
d.rectangle((596, 0, 604, 860), fill="#7A1218")
hvezda(d, 900, 470, 300, "#F2C230", 12, .82)
hvezda(d, 900, 470, 262, "#F7E7C2", 12, .84, .13)
for n, x, y, s in (("robot", 760, 500, 230), ("raketa", 1050, 440, 240), ("vlacek", 890, 620, 270), ("medved", 905, 400, 250)):
    ikona(im, n, x, y, s)
d.text((900, 105), "HRAČKY", font=F(TUC, 128), fill="#FFE9A8", anchor="mm", stroke_width=9, stroke_fill="#5E0F14")
d.rounded_rectangle((690, 752, 1110, 830), 20, fill="#1F6A45")
d.text((900, 791), "VÁNOCE 1999", font=F(TUC, 54), fill="#FFFFFF", anchor="mm")
ikona(im, "mic", 300, 300, 260), ikona(im, "letadlo", 300, 560, 290)
im.save(D + "/katalog_obal.png")
im = Image.new("RGB", (1200, 860), "#FBF3DF")
d = ImageDraw.Draw(im)
mista = [(160, 210, "vlacek"), (440, 200, "robot"), (160, 480, "medved"), (440, 480, "auto"), (160, 730, "buben"), (440, 730, "kostky"), (760, 210, "raketa"), (1040, 210, "letadlo"), (760, 480, "mic"), (1040, 480, "vagon"), (760, 730, "robot"), (1040, 730, "medved")]
for (x, y, n), c in zip(mista, ("#F6D9A0", "#CFE3D0", "#F3C9B8", "#CFDDEE") * 3):
    d.rounded_rectangle((x - 122, y - 112, x + 122, y + 112), 18, fill=c)
    ikona(im, n, x, y - 8, 200)
    d.rounded_rectangle((x + 30, y + 72, x + 118, y + 106), 8, fill="#C4202E")
    d.text((x + 74, y + 89), f"{rn.choice((99, 149, 199, 249, 349))},-", font=F(TUC, 26), fill="white", anchor="mm")
d.rectangle((597, 0, 603, 860), fill="#D9C9A8")
d.text((300, 52), "PRO KLUKY A HOLKY", font=F(TUC, 40), fill="#B8232C", anchor="mm"), d.text((900, 52), "NOVINKY!", font=F(TUC, 46), fill="#1F6A45", anchor="mm")
for x, y, n in mista:                                          # chtěl úplně všechno
    krouzek(d, x, y - 4, 118, 104)
im.save(D + "/katalog_strany.png")

# --- dospělácký seznam přání: dlouhý papírový pás
VECI = ["SEZNAM PŘÁNÍ", "ponožky", "vrtačka", "zimní gumy", "víc spánku", "nová záda :-)", "klid na kafe", "sleva na naftu", "kartáč na Arnyho", "teplá deka", "delší víkend", "míň mailů", "silikon do koupelny", "hrnek, co nevychladne",
        "nabíječka č. 5", "sekera", "pantofle", "víc spánku!!", "hřeblo na sníh", "žárovky", "pytlíky do vysavače", "den bez tabulek", "čelovka", "rukavice", "kliku od sklepa", "nové stěrače", "hodinu pro sebe", "lepidlo", "kávovar", "fakt víc spánku"]
W, KR, L = 320, 150, 6400
im = Image.new("RGB", (W, L), "#F6EFDC")
d = ImageDraw.Draw(im)
for y in range(0, L, 50):
    d.line((0, y, W, y), fill="#D3DDE6", width=2)
d.line((34, 0, 34, L), fill="#E2A2A0", width=3)
y = 60
for i in range(200):
    if y > L - 60:
        break
    v = VECI[0] if i == 0 else VECI[1 + (i - 1) % (len(VECI) - 1)]
    s = 52 if i == 0 else 46
    while F(RUKA, s).getlength(v) > W - (30 if i == 0 else 88):
        s -= 1
    d.text(((W / 2, y) if i == 0 else (72, y)), v, font=F(RUKA, s), fill=("#B3202B" if i == 0 else "#27406B"), anchor=("mm" if i == 0 else "lm"))
    if i:
        d.rectangle((44, y - 9, 62, y + 9), outline="#27406B", width=3)
    y += 78 if i == 0 else 58
im.save(D + "/seznam.png")

# --- poslední přání: jen dvě slova
im = Image.new("RGB", (760, 960), "#F6EFDC")
d = ImageDraw.Draw(im)
for y in range(60, 960, 74):
    d.line((0, y, 760, y), fill="#D3DDE6", width=3)
d.line((70, 0, 70, 960), fill="#E2A2A0", width=4)
d.text((400, 130), "SEZNAM PŘÁNÍ", font=F(RUKA, 104), fill="#B3202B", anchor="mm")
d.line((150, 192, 650, 186), fill="#B3202B", width=6)
d.text((400, 420), "čas", font=F(RUKA, 230), fill="#27406B", anchor="mm"), d.text((400, 630), "spolu", font=F(RUKA, 230), fill="#27406B", anchor="mm")
d.polygon([(400 + 74 * 16 * math.sin(a) ** 3 / 16, 838 - 74 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in (i * 2 * math.pi / 60 for i in range(60))], fill="#C4202E")
im.save(D + "/prani_jedno.png")

# --- pletenina jako normálová mapa jednoho očka (dvě šikmá ramena „V“) – dlaždicuje se
import numpy as np      # noqa: E402
n = 64
v, u = np.mgrid[0:n, 0:n] / n
rameno = np.abs(np.sin(np.pi * 2 * u))
h = np.sqrt(rameno) * np.abs(np.sin(np.pi * ((v + .55 * np.abs(2 * u - 1)) % 1))) ** .6
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 6, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 6
nn = np.stack([-gx, gy, np.ones_like(h)], -1)
nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
Image.fromarray(((nn * .5 + .5) * 255).astype("uint8")).save(D + "/pletenina_normal.png")
