"""
Obrázky na papír a obrazovku pro „Vánoce napůl“: dlouhá účtenka, její konec se součtem, vánoční los a pohádka v televizi. Vše vlastní kresba.
Spuštění:  python3 kultura_textury.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kultura_textury")
MONO, TUC = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F = lambda p, v: ImageFont.truetype(p, v)
PAP, INK, CER = "#FBF6E8", "#2B2A33", "#D2202C"
JIDLA = ["krevety", "paella", "šunka", "olivy", "churros", "nugát", "sýr", "chléb", "mandle", "věnec", "kakao", "mandarinky", "seno", "voda", "kokrhání", "tleskání", "smích", "krevety 2"]


def ucet():
    w, h = 384, 6144
    o = Image.new("RGB", (w, h), PAP)
    d = ImageDraw.Draw(o)
    d.text((w / 2, 60), "ÚČET", font=F(TUC, 92), fill=CER, anchor="ma")
    d.text((w / 2, 176), "hostina pro celou", font=F(MONO, 30), fill=INK, anchor="ma")
    d.text((w / 2, 212), "rodinu", font=F(MONO, 30), fill=INK, anchor="ma")
    d.line((20, 268, w - 20, 268), fill=INK, width=5)
    rr, y = random.Random(4), 296
    while y < h - 60:
        d.text((22, y), rr.choice(JIDLA)[:12], font=F(MONO, 31), fill=INK)
        d.text((w - 22, y), f"{rr.randint(2, 99)}×", font=F(MONO, 31), fill=INK, anchor="ra")
        y += 50
        if rr.random() < .12:
            d.line((20, y + 4, w - 20, y + 4), fill="#B9B2A2", width=4)
            y += 18
    o.save(f"{OUT}/ucet.png")


def celkem():
    w, h = 768, 1080
    o = Image.new("RGB", (w, h), PAP)
    d = ImageDraw.Draw(o)
    d.text((w / 2, 36), "ÚČET", font=F(TUC, 170), fill=CER, anchor="ma")
    d.line((40, 236, w - 40, 236), fill=INK, width=9)
    for i, (a, b) in enumerate((("krevety", "900×"), ("šunka", "64×"), ("seno", "3×"), ("věnec", "1×"))):
        d.text((48, 262 + 84 * i), a, font=F(MONO, 66), fill=INK), d.text((w - 48, 262 + 84 * i), b, font=F(MONO, 66), fill=INK, anchor="ra")
    d.line((40, 622, w - 40, 622), fill=INK, width=9)
    d.text((w / 2, 646), "CELKEM", font=F(TUC, 118), fill=INK, anchor="ma")
    d.rounded_rectangle((26, 800, w - 26, 1040), 34, fill=CER)
    d.text((w / 2, 920), "400 000 €", font=F(TUC, 118), fill="#FFF6DC", anchor="mm")
    o.save(f"{OUT}/celkem.png")


def los():
    w, h = 1024, 560
    o = Image.new("RGB", (w, h), "#1B7F4C")
    d = ImageDraw.Draw(o)
    d.rounded_rectangle((26, 26, w - 26, h - 26), 26, fill="#FFF4D8", outline="#F4B942", width=12)
    d.rectangle((26, 60, w - 26, 176), fill=CER)
    d.text((w / 2, 118), "VÁNOČNÍ LOTERIE", font=F(TUC, 88), fill="#FFF6DC", anchor="mm")
    d.text((w / 2, 320), "11076", font=F(TUC, 210), fill=INK, anchor="mm")
    d.text((70, 480), "20 €", font=F(TUC, 72), fill=CER, anchor="lm")
    for x in range(420, 960, 60):                              # hvězdičky
        r_ = 20
        d.polygon([(x + (r_ if a % 2 == 0 else r_ * .45) * math.sin(math.pi * a / 5), 480 - (r_ if a % 2 == 0 else r_ * .45) * math.cos(math.pi * a / 5)) for a in range(10)], fill="#F4B942")
    o.save(f"{OUT}/los.png")


def pohadka():
    """Zámek v zimě, princezna a kůň: vlastní plochá kresba do televize."""
    w, h = 1024, 640
    o = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(o)
    for y in range(h):
        u = y / h
        d.line((0, y, w, y), fill=(int(38 + 120 * u), int(34 + 88 * u), int(110 + 70 * u)))
    d.ellipse((760, 50, 900, 190), fill="#FFF3C4")
    rr = random.Random(2)
    for _ in range(90):
        x, y, r_ = rr.randint(0, w), rr.randint(0, h), rr.randint(2, 5)
        d.ellipse((x - r_, y - r_, x + r_, y + r_), fill="#FFFFFF")
    d.polygon([(0, 470), (260, 390), (560, 450), (820, 380), (w, 440), (w, h), (0, h)], fill="#C9D9F2")
    for x, b, v in ((330, 90, 250), (430, 130, 330), (560, 90, 270), (250, 60, 180), (650, 60, 190)):      # zámek
        d.rectangle((x - b / 2, 470 - v, x + b / 2, 470), fill="#F2C9D8")
        d.polygon([(x - b / 2 - 12, 470 - v), (x + b / 2 + 12, 470 - v), (x, 470 - v - 1.15 * b)], fill="#7A3E9D")
        for yy in range(0, int(v) - 50, 70):
            d.rounded_rectangle((x - 12, 490 - v + yy, x + 12, 524 - v + yy), 10, fill="#FFD25A")
    d.polygon([(0, 540), (400, 480), (w, 560), (w, h), (0, h)], fill="#EEF4FF")
    d.ellipse((560, 430, 740, 530), fill="#8A5230"), d.polygon([(715, 460), (770, 370), (806, 384), (820, 420), (770, 440), (742, 500)], fill="#8A5230")      # kůň
    for x in (590, 620, 690, 716):
        d.rectangle((x - 9, 500, x + 9, 590), fill="#6B3D22")
    d.polygon([(565, 460), (520, 520), (545, 530), (585, 490)], fill="#3A2115"), d.polygon([(752, 372), (712, 452), (735, 462), (776, 384)], fill="#3A2115")
    d.polygon([(640, 440), (596, 400), (612, 330), (672, 330), (690, 400)], fill="#E8568F")      # princezna v sedle
    d.ellipse((612, 262, 676, 330), fill="#F4C9A6"), d.pieslice((604, 252, 684, 332), 180, 360, fill="#E8B64A"), d.rectangle((604, 290, 618, 356), fill="#E8B64A")
    d.polygon([(620, 262), (626, 236), (640, 254), (650, 230), (658, 254), (672, 238), (672, 264)], fill="#FFD24A")
    o.filter(ImageFilter.GaussianBlur(1.2)).save(f"{OUT}/pohadka.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ucet(), celkem(), los(), pohadka()
