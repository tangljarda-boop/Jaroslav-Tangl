"""Náhledový obrázek k videu „Bramborový salát“: blender -b --factory-startup -P salat_nahled.py -- [procenta] [vzorky]; pak python3 salat_nahled.py dopíše text."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/salat_out/nahled_foto.png", HERE + "/salat_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    from salat_scena import (A, JZ, MZ, V, Matrix, MASKA, PATLANI, Rx, Rz, STOLI, M_dvere, bpy, hraj, jeviste, kamera, kocour, lednice, misa_na, na_hlavu, na_tvar, okoli, r, sc, sedi_na, stoj, svetla, tel, L_CHOD)
    t = 26.0
    okoli(t, 2.1), lednice(.95)
    jeviste("K", (JZ, MZ, A), [STOLI], kocka=(MASKA,), z_lednice=True)
    svetla(L_VYPLN2=22, L_VYPLN=60, L_CHOD=120)
    na_tvar((-1.1, -1.5, 2.0), (-.45, -3.1, 1.3), 70, "#FFD9B0")
    x, y = .57, .08
    kde = V((.54, .60, .90))
    d = stoj(JZ, x, y, 180, hip=(x, y, .80), pitch=6, bend=14, L=tuple(kde + V((-.17, .02, .02))), Ld=(.75, .5, 0), Lp=(.4, -.5, .6), pest=(22, 30))
    d.update(hlava=(-8, -4), tilt=-9, Udiv=.75, Usmev=.8, OboNahoru=1., PohledP=.0)
    sp = hraj(JZ, lambda _: d, t, lambda _: dict(i=0, s="R", kam=kde + V((.03, 0, .13)), u=.70, plna=True))
    hraj(MZ, lambda t: M_dvere(t, x=-.42, hlava=(-6, 0), tilt=-6, Mrk=0, Soustredeni=1., OboDolu=.9), t)
    STOLI.matrix_world = Matrix.Translation((.17, .30, 0)) @ Matrix.Diagonal((1, 1, .50, 1))
    kocour(lambda t: sedi_na((.17, .30, .50), 172, t, krk=(18, -14, 0), hl=(0, 0, -8), Zornice=1, Usmev=.9, tlapky={"P.L": (.06, -.22, .30, -30)}), t)
    na_hlavu(JZ, PATLANI[next(iter(PATLANI))])
    for o in misa_na(Matrix.Translation(kde) @ Rx(-24).to_4x4(), 0) + sp + [PATLANI[next(iter(PATLANI))]]:
        o.hide_render = False
    kamera((.42, 1.46, 1.12), (.40, .2, 1.33), 66)
    r.resolution_percentage, sc.cycles.samples = proc, vz
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


def text(foto=FOTO, ven=VEN, radky=(("KDO SNĚDL", 90, "#FFFFFF"), ("SALÁT?!", 262, "#FFD23F"))):
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
    im = Image.open(foto).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    zar = im.point(lambda v: max(0, v - 178) * 3).filter(ImageFilter.GaussianBlur(30))
    im = ImageEnhance.Color(ImageChops.screen(im, zar.point(lambda v: int(v * .35)))).enhance(1.14)
    d = ImageDraw.Draw(im)
    for txt, y, barva in radky:
        vel = 230
        while d.textlength(txt, font=(f := ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", vel))) > 960:
            vel -= 2
        d.text((540, y), txt, font=f, fill=barva, anchor="mt", stroke_width=16, stroke_fill="#1A0F0A")
    im.save(ven, quality=93)
    print(ven, os.path.getsize(ven) // 1024, "kB")


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        text()
