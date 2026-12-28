"""Náhledové obrázky série „Kočka v letadle“: blender -b --factory-startup -P letadla_nahled.py -- <díl> [procenta] [vzorky]; pak python3 letadla_nahled.py <díl> dopíše text a štítek dílu."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/letadla_out/nahled_foto_{}.png", HERE + "/letadla_NAHLED_dil{}.jpg"
TEXT = {1: ("KDO TO", "ŘÍDÍ?!"), 2: ("HLAVOU", "DOLŮ?!"), 3: ("HOLUB", "PILOTEM?!")}
sys.path.insert(0, HERE)


def vyfot(dil, proc, vz):
    import importlib
    D = importlib.import_module(f"letadla_dil{dil}")
    globals().update({k: v for k, v in vars(D).items() if not k.startswith("__")})
    if dil == 1:                                               # vyděšený kocour za kniplem, za ním zapadá slunce
        t = 3.6
        scena((A,), ("L", "H"))
        L.poza((20, 34, 6.2), 84, 6, 11, kridelka=9, vyskovka=6, vrtule=20, plyn=.9, rychle=True)
        arny_v(t, hl=(4, -15, 8), Udiv=1., Mnau=1., Zornice=1., usi=34, Mrk=0.)
        na = L.M.to_3x3().normalized() @ Rz(16)
        H.poza(L.M @ V((.215, .30, .455)), 84 + 16, pitch=L.uhly[1], roll=L.uhly[2], hlava=(-34, 0, 14), vicka=.62, mer=1.35)
        kamera(L.M @ V((-.12, -1.62, .98)), L.M @ V((.07, .10, .80)), 40, roll=L.uhly[2] * .5)
        svetla(1.6, 1.8, -1)
        snih(t, .6, rych=(9, 0, 0), blizko=1.3)
    elif dil == 2:                                             # letadlo vzhůru koly, kocour visí hlavou dolů, holub letí normálně a diví se
        t = 2.45
        D.nastav(t)
        L.poza((154, 50, 89), 90, 4, 180 - 9, vrtule=20, plyn=.9, rychle=True, vyskovka=6)
        arny_v(t, hl=(4, -15, 8), Udiv=1., Mnau=1., Zornice=1., usi=34, Mrk=0.)
        H.poza(L.M @ V((.20, .06, .86)) - V((0, 0, .50)), 90 + 8, hlava=(16, 14, -10), vicka=.55, let=1, mav=(20, -12), nohy=(70, 70), mer=1.5)
        kamera(L.M @ V((-.08, -1.66, .98)), L.M @ V((.09, .10, .69)), 40, roll=-4)
    else:                                                      # holub v brýlích za kniplem, za ním vyděšený Arny
        t = 52.2
        D.nastav(t)
        for o in LIDE[A]:
            o.hide_render = False
        VY["bryle_celo"].hide_render = True
        HJ.skryj(0)
        L.poza((20, 34, 6.2), 84, 6, -8, vrtule=20, plyn=1., vyskovka=9)      # za ním červánky
        A.poza(kde=L.M @ V((-.30, .56, .45)), yaw=84 + 4, pitch=L.uhly[1], roll=L.uhly[2], akce=("Sed", 60), hl=(8, -14, -10), Udiv=1., Mnau=1., Zornice=1., usi=34)
        D.na_stroji3((0, .08, .40), 0, bryle=True, vicka=.62, hlava=(6, 2, 8), mer=1.6)
        D.rozsvit(L, 1., .5)
        D.kam_v3(L.M, (.14, -1.72, 1.04), (-.05, .10, .82), 42, t, .0, svet=.5)
        svetla(1.6, 1.8, -1)
        snih(t, .7, rych=(-9, 0, 0), blizko=1.4)
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = FOTO.format(dil)
    bpy.ops.render.render(write_still=True)


def popis(dil):
    from PIL import Image, ImageDraw, ImageFont
    from salat_nahled import text
    ven = VEN.format(dil)
    text(FOTO.format(dil), ven, ((TEXT[dil][0], 96, "#FFFFFF"), (TEXT[dil][1], 324 if dil == 1 else 306, "#FFD23F")))
    im = Image.open(ven).convert("RGB")
    st = Image.new("RGBA", (300, 300))                         # štítek dílu, šikmo v rohu
    d = ImageDraw.Draw(st)
    d.rounded_rectangle((18, 78, 282, 222), 34, fill="#E8452C", outline="#FFFFFF", width=9)
    d.text((150, 151), f"DÍL {dil}/3", font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 62), fill="#FFFFFF", anchor="mm")
    st = st.resize((390, 390), Image.LANCZOS).rotate(8, Image.BICUBIC)
    im.paste(st, (36, 470), st)
    im.save(ven, quality=93)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]), int(a[1]) if len(a) > 1 else 100, int(a[2]) if len(a) > 2 else 24)
    else:
        popis(int(sys.argv[1]))
