"""Náhledový obrázek filmu „Zachránil ho dvakrát“: blender -b --factory-startup -P zachrana_nahled.py -- [procenta] [vzorky]; pak python3 zachrana_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/zachrana_out/nahled_foto.png", HERE + "/zachrana_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import zachrana_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__")})
    schovej_vse()
    zapni("plan")
    nalada("boure", mlha=("#A9BBD2", 13., .97))
    x0, y0 = -.165, -.12                                       # ruka zasypaného pána, na které Arny drží tlapku
    g = float(zavej(np.array(x0), np.array(y0)))
    PAN.poza(hip=(x0 - .47, y0 + .24, g - .30), **natoc((1, 0, .05), (0, 0, 1)), bend=0, L=(x0 + .01, y0, g + .185), Ld=(.12, .05, 1), Lp=(.75, .66, .1), pest=(16, 30), snih=.55, cepice=False,
             fL=(x0 - 1.3, y0, g - .6, 0, 0), fR=(x0 - 1.3, y0 + .2, g - .6, 0, 0))
    A.poza((.055, .27, .0), -4, mer=AM, **{**STOJI, "krk": (6, 0, 0), "hl": (2, 0, 9), "look": (0, -1.75, .40), "usi": (22, 10), "ocas": (74, 16), "nohy": {"P.R": (-.128, -.305, .200), "P.L": (.055, -.16, 0)}})
    vlast(A, snih=.80, zornice=1.0)
    OD.set(1.0, (.10, .45, .02), (.1, .4, 1.), 2.2, zem=.0, rozptyl=.85)
    snezi(1.0, (0, 0, .7), (3.4, 3.4, 2.4), 620)
    kamera((-.03, -2.02, .47), (-.03, .0, .522), 30.5, -2)
    svit("klic", (-1.2, -1.9, 1.2), (0, .0, .48), 92, "#FFE6C4", .8)
    svit("kontura", (1.3, 1.2, 1.5), (0, .2, .6), 42, "#BFD8FF", .6)
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples, r.filepath = 1080, 1920, proc, vz, FOTO
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)


def text():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    im = Image.open(FOTO).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = ImageChops.screen(im, im.point(lambda v: max(0, v - 200) * 3).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .30)))
    d = ImageDraw.Draw(im)
    for txt, y, vel, barva in (("„MOC MALÝ“", 80, 160, "#FFFFFF"), ("ZACHRÁNIL HO", 280, 160, "#FFFFFF"), ("DVAKRÁT", 455, 206, "#FFD214")):
        d.text((540, y), txt, font=ImageFont.truetype(HERE + "/zachrana_pismo/Anton-Regular.ttf", vel), fill=barva, anchor="mt", stroke_width=15, stroke_fill="#101010")
    im.save(VEN, quality=93)
    print(VEN, os.path.getsize(VEN) // 1024, "kB")


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0]]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 24)
    else:
        text()
