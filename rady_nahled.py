"""Náhledový obrázek 16:9 k videu „Šest rad na Shorts“: Jarpos ukazuje telefon s nulou a kočka mu zrovna za zády padá ze skříně.

  RW=2160 RH=1215 SPPV=64 blender -b --factory-startup -P rady_nahled.py -- nahled nahled_foto 1      vyfotí rady_out/nahled/nahled_foto_0.png
  python rady_nahled.py                                                                                dopíše obrazovky a text → rady_NAHLED.jpg
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def foto():
    from rady_scena import A, J, M, R4, T, TEL, V, bpy, cici, dej, hraj, kresli, lampa, main, mluv, v_ruce, zaber, zv  # noqa: F401
    KOC = V((-1.03, -.12, 1.85))

    @zaber("studio", -1.05, -1., ((.10, -1.72, 1.50), (-.53, .8, 1.42), 44), k2=((1., 0, 0), (1., 0, 0)), ost=((.05, .1, 1.5), 4), svit=.5)
    def nahled_foto(t):
        lampa("n_klic", "AREA", (.8, -2.3, 2.2), (.05, .1, 1.5), 22, "#FFE9CF", size=.9)
        lampa("n_hrana", "AREA", (1.2, 1.2, 2.3), (.05, .1, 1.5), 60, "#FF5FB0", size=.5)
        lampa("n_koc", "AREA", (-1.2, -1.5, 2.4), tuple(KOC), 22, "#FFF3E0", size=.5)
        lampa("n_mama", "AREA", (-.4, -.4, 2.5), (-.73, 1.0, 1.5), 26, "#FFF3E0", size=.6)
        kresli("monitor", "moje_videa", u=1.)
        kresli("mobil", "velka_nula")
        hraj(J, mluv(J, t, .04, .12, 3, [(-9, "telefon", dict(strana="L", L=(.40, -.30, 1.31), Ld=(.05, -.12, 1), Lp=(.05, -1, .05), pest=(8, 40), R=(-.183, .078, 1.02), Rd=(.55, -.55, -.45), Rpole=(-1, .35, 0)))], pohled="kam", kyv=0, tilt=-7, tvar=dict(Udiv=.45, OboNahoru=1., OboDolu=0., Usmev=-1., Mrk=0., Privrene=.1)))
        v_ruce(TEL, J, "L", T((0, -.024, .13)) @ zv(1.7))
        hraj(M, mluv(M, t, -.76, 1.0, -8, [(-9, "ukaz", dict(na=(-1.3, .2, 1.80), strana="R"))], pohled=lambda t: tuple(KOC), kyv=0, tvar=dict(Udiv=1., OboNahoru=1., Mrk=0., Usmev=.2)))
        hraj(A, dict(cici(t, tuple(KOC), -30, Zornice=1., Udiv=1., krk=(0, -10, 0)), akce=("Jump", 12), roll=150, pitch=-20, Mrk=0., Mnau=1.))
    main()


def velka_nula(w_=540, h=1170):
    """Obrazovka telefonu, čitelná i na nejmenším náhledu."""
    from PIL import Image, ImageDraw
    from rady_obrazy import _text
    im = Image.new("RGB", (w_, h), (14, 15, 20))
    d = ImageDraw.Draw(im)
    _text(d, (w_ / 2, h * .40), "0", 700, (255, 72, 62)), _text(d, (w_ / 2, h * .70), "zhlédnutí", 98, (255, 255, 255))
    return im


def sipky(kusy, v=80, vys=124, uhel=1.6, k=3):
    """Pás ze šipek „odkud → kam“: kusy = [(text s *zvýrazněním*, barva pásu)], mírně stoupá doprava. Kreslí se k× větší kvůli hladkým hranám."""
    from PIL import Image, ImageDraw, ImageFont
    F, H, hrot, okr = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", v * k), vys * k, 46 * k, 11 * k
    W, L = 2320 * k, 200 * k                                        # L = rezerva vlevo, ať po natočení nezůstane u kraje proužek
    im = Image.new("RGBA", (W, H + 260 * k))
    d, x, y = ImageDraw.Draw(im), 0, 130 * k
    tvary = []
    for i, (t, barva) in enumerate(kusy):
        sir = sum(d.textlength(q, font=F) for q in t.split("*"))
        a, b = x, x + sir + (286 if i == 0 else 100) * k
        tvary.append(([(a, y), (b, y), (b + hrot, y + H / 2), (b, y + H), (a, y + H), (a + (hrot if i else 0), y + H / 2)], barva, t, a + (246 if i == 0 else 76) * k))
        x = b + 10 * k
    for body, *_ in tvary:                                         # tmavý obrys a stín pod celým pásem, stejný jako u nápisu
        for dy in (12 * k, 0):
            q = [(m, n + dy) for m, n in body]
            d.polygon(q, fill="#1A1326"), d.line(q + q[:2], fill="#1A1326", width=2 * okr, joint="curve")
    for body, barva, t, tx in tvary:
        d.polygon(body, fill=barva)
        for j, q in enumerate(t.split("*")):
            d.text((tx, y + H / 2 + 2 * k), q, font=F, fill="#FFD23F" if j % 2 else "#FFFFFF", anchor="lm", stroke_width=5 * k, stroke_fill="#1A1326")
            tx += d.textlength(q, font=F)
    im = im.rotate(uhel, Image.BICUBIC, center=(L, y + H / 2)).crop((L, 0, L + 1920 * k, im.height))
    return im.resize((im.width // k, im.height // k), Image.LANCZOS)


def text(ven=HERE + "/rady_NAHLED.jpg", dx=120, dy=100):
    import json
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
    import rady_obrazy
    import rady_sloz
    rady_obrazy.velka_nula = velka_nula
    f = HERE + "/rady_out/nahled/nahled_foto_0."
    R, B = json.load(open(f + "json")), cv2.cvtColor(cv2.imread(f + "png"), cv2.COLOR_BGR2RGB).astype(np.float32)
    im = Image.fromarray(np.asarray(rady_sloz.dokonci(B, R, B.shape[1], B.shape[0], R["svit"]))).resize((2160, 1215), Image.LANCZOS).crop((dx, dy, dx + 1920, dy + 1080))        # fotí se s okrajem, výřez jde doladit bez nového focení
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.16)).enhance(1.05)
    stin = Image.new("L", im.size, 0)                               # pod textem ztmavit, ať je písmo čitelné
    ImageDraw.Draw(stin).ellipse((-520, 560, 1180, 1500), fill=150)
    im.paste((10, 8, 22), (0, 0), stin.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    F = lambda v: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", v)
    for x, y, l in ((212, 74, 96), (392, 62, 96), (500, 100, 104), (574, 196, 96)):       # čáry pádu nad kočkou, nahoře do ztracena
        for o, c in ((7, "#1A1326"), (0, "#FFFFFF")):
            d.polygon([(x + 6 - 2 - o * .6, y - l / 2 - o), (x + 6 + 2 + o * .6, y - l / 2 - o), (x + 9 + o, y + l / 2 + o), (x - 9 - o, y + l / 2 + o)], fill=c)
    for t, y, sir, barva in (("PROČ TO NIKDO", 490, 1000, "#FFFFFF"), ("NEVIDÍ?", 640, 1000, "#FFD23F")):
        v = 330
        while d.textlength(t, font=F(v)) > sir:
            v -= 2
        for dy in (14, 0):
            d.text((46, y + dy), t, font=F(v), fill="#1A1326" if dy else barva, anchor="lt", stroke_width=18, stroke_fill="#1A1326")
    pas = sipky([("Z *0* ZHLÉDNUTÍ", "#E3342B"), ("K *TISÍCOVCE* A VÍC", "#0E9B4C")])
    im.paste(pas, (0, 785), pas)
    im.save(ven, quality=92)
    print(ven, os.path.getsize(ven) // 1024, "kB")


if __name__ == "__main__":
    if "--" in sys.argv:
        foto()
    else:
        text(*sys.argv[1:2], *map(int, sys.argv[2:4]))
