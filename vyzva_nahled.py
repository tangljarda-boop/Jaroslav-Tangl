"""Fotka na příspěvek (4:5) a obálka Reels (9:16) k výzvě „Vymysli nám příběh!“:
blender -b --factory-startup -P vyzva_nahled.py -- [procenta] [vzorky]; pak python3 vyzva_nahled.py dopíše text a vyřízne oba formáty."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO = HERE + "/vyzva_out/nahled_foto.png"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import vyzva_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__")})
    t, x = 2.0, XG
    zacni(t, (J, M, K, A), ("box", "bub1", "bub5", "srd"))
    for o in SVET["stolek"]:
        o.hide_render = o.name.startswith("Casopisy")
    do, k0 = (x, -3.0, 1.0), V((x, .36, .385))
    krabice(T(k0) @ R4(-4), (-128, -112, -40, -112))           # z krabice TVŮJ PŘÍBĚH kouká kocour se srdíčkem na čumáku
    arny(t, k0 + V((0, .0, -.035)), -3, krk=(0, -2, 0), hl=(0, 4, 0), Privrene=0., Usmev=.7, Zornice=.75, Mrk=0, usi=8)
    bpy.context.view_layer.update()
    nos = (A.arm.matrix_world @ A.P["head"].matrix @ A.arm.data.bones["head"].matrix_local.inverted()) @ V((0, -.232, .395))
    hraj(K, {**stuj(K, x, .86, 0, bend=4, look=do, tilt=-5, L=(.30, -.10, .98), R=(-.30, -.10, .98), Ld=(.35, -.25, 1), Rd=(-.35, -.25, 1), Lp=(0, -1, .2), Rp=(0, -1, .2), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(4, 4)),
             "Udiv": .9, "Usmev": .6, "OboNahoru": 1., "Mrk": 0})
    hraj(J, {**sedi(J, x + .50, t, look=do, tilt=-7), "Udiv": .5, "Usmev": 1., "OboNahoru": .6, "Mrk": 0})
    zena(t, lambda t_: sedi(M, x - .50, t_, look=do, tilt=7), Udiv=.45, Usmev=1., OboNahoru=.7, Mrk=0)
    for i, px, pz, uh in ((1, -.37, .70, 7), (5, .37, .72, -7)):
        bublina(i, T(x + px, .14, pz) @ R4(0, 0, uh) @ Z4(.78), KOMENTY[i][1])
    for i, (px, pz, v_) in enumerate(((-.43, .90, .8), (.44, .92, .9), (-.27, .86, .55), (.27, .88, .6), (-.50, 1.02, .6), (.51, 1.04, .6), (-.30, .52, .6), (.31, .50, .7))):
        SRDCE[i].matrix_world = T(x + px, .12 + .1 * (i % 3), pz) @ R4(20 * s_(i * 2), 0, 18 * s_(i * 3)) @ Z4(v_)
    SRDCE[8].matrix_world = T(nos + V((0, -.022, -.004))) @ Z4(.75)
    for o in SRDCE[9:]:
        o.hide_render = True
    kamera((x, -2.35, 1.02), (x, .4, .965), 44)
    svetla(1.5, 1.25)
    sc.render.resolution_percentage, sc.cycles.samples, sc.render.filepath = proc, vz, FOTO
    bpy.ops.render.render(write_still=True)


def popis():
    """Nadpis nahoru, výzva dolů; příspěvek je střed 1080×1350, obálka celý obraz."""
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
    im = Image.open(FOTO).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    zar = im.point(lambda v: max(0, v - 178) * 3).filter(ImageFilter.GaussianBlur(30))
    im = ImageEnhance.Color(ImageChops.screen(im, zar.point(lambda v: int(v * .32)))).enhance(1.14)
    d = ImageDraw.Draw(im)
    for txt, y, sir, barva in (("VYMYSLI NÁM", 312, 560, "#FFFFFF"), ("PŘÍBĚH!", 400, 640, "#FFD23F"), ("Napiš ho do komentářů", 1480, 900, "#FFFFFF"), ("Nejvíc lajků rozanimujeme", 1558, 900, "#FFD23F")):
        vel = 230
        while d.textlength(txt, font=(f := ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", vel))) > sir:
            vel -= 1
        d.text((540, y), txt, font=f, fill=barva, anchor="mt", stroke_width=12, stroke_fill="#1A0F0A")
    im.save(HERE + "/vyzva_OBALKA_9x16.jpg", quality=94)
    im.crop((0, 285, 1080, 1635)).save(HERE + "/vyzva_PRISPEVEK_4x5.jpg", quality=94)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "0", "1"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 32)
    else:
        popis()
