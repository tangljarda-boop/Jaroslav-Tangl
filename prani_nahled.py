"""Náhledový obrázek k videu „Seznam přání“ (ve videu není): blender -b --factory-startup -P prani_nahled.py -- [procenta] [vzorky]; pak python3 prani_nahled.py dopíše text."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN_ = HERE + "/prani_out/nahled_foto.png", HERE + "/seznam_prani_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    from prani_scena import (A, BAB, DED, FPS, HROM, JM, JISKRY, KY, LISTEK, MAM, MLHY, MIC, SIL, V, HRACKY, hraj, jeviste, jio, kamera, kocour, mlha, np, okoli, prach, r, rad, sc, sedi_k, stoji, svetla, L_KAT, KAT_EM, KAT, katalog, Matrix, bpy)
    t = 24.0
    okoli(t, .3)
    jeviste("B", (JM, MAM, BAB, DED), [m[0] for m in MLHY] + [jio, L_KAT] + HRACKY)
    svetla(LB_KLIC=120, LB_VYPLN=52, LB_LAMP=12, LB_STROM=16, LB_ZADA=230, LB_MESIC=10)
    y = -.75
    d = sedi_k(t, hip=(0, y, .235), L=(.33, y - .10, .74), R=(-.33, y - .10, .74), Ld=(.35, -.3, .9), Rd=(-.35, -.3, .9), Lp=(-.3, -1, .1), Rp=(.3, -1, .1), pest=(24, 24), bend=5, pitch=-6,
               fL=(.24, y - .33, .10, 16, -14), fR=(-.24, y - .33, .10, -16, -14))
    d.update(hlava=(0, -5), tilt=6, Usmev=.9, Udiv=1., OboNahoru=1.)
    hraj(JM, lambda _: d, t)
    MAM.poza(**stoji(t, .46, .10, .875, -14, 0., hlava=(-12, 14), L=(.76, .02, .72), R=(.32, -.22, .92), Rd=(-.5, -.5, -.2), Rp=(-.2, 0, -1), Ld=(0, -.3, -1)))
    BAB.poza(**stoji(t, -.02, .24, .90, 0, 2., hlava=(0, 10), bend=4, L=(.16, -.06, .98), R=(-.20, -.06, .98), Ld=(-.9, -.2, .1), Rd=(.9, -.2, .1), Lp=(0, 1, 0), Rp=(0, 1, 0)))
    DED.poza(**stoji(t, -.54, .12, .905, 14, 4., hlava=(12, 12), L=(-.36, -.20, .92), R=(-.82, .02, .74), Ld=(.5, -.5, -.2), Rd=(0, -.3, -1), Lp=(.3, 0, -1)))
    for h_ in (MAM, BAB, DED):
        SIL[h_][0].default_value, SIL[h_][1].default_value, SIL[h_][2].default_value = 7., 0., .08
    JISKRY.set(*prach(t, 2.4)), mlha(t, 1.25)
    L_KAT.location, L_KAT.data.energy = (0, y - .55, .35), 9
    rh = np.random.default_rng(5)
    for i, (o, cil, s, ot, *_r) in enumerate(HROM):            # hromada kolem něj a hračky ve vzduchu po stranách
        if i < 62:
            p = V((cil.x * 1.12, y + cil.y * 1.05, min(cil.z, .33)))
            if abs(p.x) < .30 and p.y > y - .22:
                p.x = math_sg(cil.x) * (.34 + .1 * rh.random())
        else:
            j = i - 62
            sg = 1 if j % 2 else -1
            p = V((sg * rh.uniform(.60, .88), rh.uniform(-1.1, -.35), .62 + (j // 2) * .115))
        o.location, o.rotation_euler, o.scale = p, [rad(x) for x in ot], (s * 1.12,) * 3
    for st_, i, ot in ((".R", 0, 12), (".L", 3, -14)):           # medvěd a raketa v rukou
        o = HROM[[k for k in range(20) if HROM[k][0].name.startswith(("Hr_medved", "Hr_raketa")[i > 0])][0]][0]
        o.location, o.rotation_euler, o.scale = JM.dlan(st_) + V((0, -.04, .10)), (0, 0, rad(ot)), (1.35,) * 3
    kamera((0, -2.92, .98), (0, 0, 1.07), 44)
    r.resolution_percentage, sc.cycles.samples = proc, vz
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


def math_sg(x):
    return 1 if x >= 0 else -1


def text():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    im = Image.open(FOTO).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    zar = im.point(lambda v: max(0, v - 178) * 3).filter(ImageFilter.GaussianBlur(30))
    im = Image.composite(im, im, im.convert("L"))
    from PIL import ImageChops, ImageEnhance
    im = ImageEnhance.Color(ImageChops.screen(im, zar.point(lambda v: int(v * .5)))).enhance(1.12)
    d = ImageDraw.Draw(im)
    for txt, y, vel, barva in (("TOHLE SE", 96, 132, "#FFFFFF"), ("NEDÁ KOUPIT", 232, 150, "#FFD23F")):
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", vel)
        while d.textlength(txt, font=f) > 990:
            vel -= 2
            f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", vel)
        d.text((540, y), txt, font=f, fill=barva, anchor="mt", stroke_width=14, stroke_fill="#1A0F0A")
    im.save(VEN_, quality=93)
    print(VEN_, os.path.getsize(VEN_) // 1024, "kB")


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        text()
