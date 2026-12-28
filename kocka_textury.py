"""Obrázky pro „Výchovu kočky“ → kocka_textury/*.png
  kreslené (seznam pravidel, knihy, koberec, plakáty, dětské kresby):  python3 kocka_textury.py složka_s_písmem_PatrickHand
  rodinná fotka a portrét krále Arnyho z našich postav:                 blender -b --factory-startup -P kocka_textury.py
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "kocka_textury")
os.makedirs(D, exist_ok=True)


def kresli(pismo):
    from PIL import Image, ImageDraw, ImageFont
    RUKA, TUC = os.path.join(pismo, "PatrickHand-Regular.ttf"), "/usr/share/fonts/opentype/inter/Inter-Black.otf"
    F, rn = (lambda p, s: ImageFont.truetype(p, s)), random.Random(7)
    INK, CER, PAP, MAT, ZLU, TER, LES, KRE, HNE = "#2B2A33", "#D9402F", "#FBF5E4", "#8FC7AE", "#F2C14E", "#D9734E", "#2F6B4A", "#F6EAD2", "#5A3526"

    def platno(w, h, c):
        im = Image.new("RGB", (w, h), c)
        return im, ImageDraw.Draw(im)

    def tlapka(d, x, y, s, c):
        d.ellipse((x - .52 * s, y - .30 * s, x + .52 * s, y + .58 * s), fill=c)
        for a, b in ((-.62, -.38), (-.22, -.72), (.22, -.72), (.62, -.38)):
            d.ellipse((x + a * s - .19 * s, y + b * s - .25 * s, x + a * s + .19 * s, y + b * s + .25 * s), fill=c)

    def kocka(d, x, y, s, c, koruna=None):
        """Sedící kočka zezadu/zepředu jako silueta: x, y = střed dole."""
        d.ellipse((x - .34 * s, y - .72 * s, x + .34 * s, y), fill=c), d.ellipse((x - .27 * s, y - 1.12 * s, x + .27 * s, y - .62 * s), fill=c)
        for g in (-1, 1):
            d.polygon([(x + g * .26 * s, y - .90 * s), (x + g * .23 * s, y - 1.30 * s), (x + g * .03 * s, y - 1.08 * s)], fill=c)
        d.line([(x + (.30 + .24 * math.sin(i / 9 * 3)) * s, y - (.08 + .075 * i) * s) for i in range(10)], fill=c, width=max(2, int(.11 * s)), joint="curve")
        if koruna:
            d.polygon([(x - .20 * s, y - 1.10 * s), (x - .25 * s, y - 1.42 * s), (x - .10 * s, y - 1.24 * s), (x, y - 1.48 * s), (x + .10 * s, y - 1.24 * s), (x + .25 * s, y - 1.42 * s), (x + .20 * s, y - 1.10 * s)], fill=koruna)

    # --- seznam pravidel: dlouhý pruh papíru (0,42 × 2,52 m)
    im, d = platno(512, 3072, PAP)
    for y in range(0, 3072, 64):
        d.line((0, y, 512, y), fill="#E3E6E8", width=3)
    d.line((58, 0, 58, 3072), fill="#EDB7AE", width=4)
    d.text((262, 104), "PRAVIDLA", font=F(TUC, 70), fill=CER, anchor="mm")
    d.text((262, 188), "PRO ARNYHO", font=F(TUC, 58), fill=INK, anchor="mm")
    d.line((70, 236, 454, 230), fill=CER, width=9)
    P = ["nelézt na linku!", "nelézt na sporák!", "nelézt do talířů!", "nekrást řízky!", "nežrat kytky!", "neshazovat skleničky!", "nešplhat po záclonách!", "neškrábat gauč!", "nebudit ve 4 ráno!", "nesedat na klávesnici!", "nekoukat takhle!", "nic neplánovat!",
         "VÁŽNĚ neshazovat skleničky!", "nevykopávat fíkus!", "neřvat na zeď!", "nelovit prsty u nohou!", "nesyčet na vysavač!", "nespát na hlavě!", "neotvírat ledničku!", "nevolat babičce!", "nedávat lajky psům!"]
    for i, p in enumerate(P):
        y, v = 306 + 116 * i, 50
        while d.textlength(p, font=F(RUKA, v)) > 372:
            v -= 1
        d.text((24, y), f"{i + 1}.", font=F(RUKA, 46), fill=CER, anchor="lm")
        d.text((84, y + rn.uniform(-4, 4)), p, font=F(RUKA, v), fill=INK, anchor="lm")
        if i in (0, 1, 3, 5, 12):
            d.line([(84 + 12 * j, y + 32 + 3 * math.sin(j * 1.7)) for j in range(int(d.textlength(p, font=F(RUKA, v)) / 12))], fill=CER, width=6)
    d.rounded_rectangle((70, 2810, 442, 2960), 22, outline=CER, width=10)
    d.text((256, 2852), "ARNY PŘEČETL:", font=F(TUC, 36), fill=CER, anchor="mm")
    d.text((256, 2914), "NE", font=F(TUC, 66), fill=CER, anchor="mm")
    im.save(f"{D}/pravidla.png")

    # --- obálky knih (přední strana 600 × 840)
    for jm, a, b, c, pod in (("kniha_kocek", "VÝCHOVA", "KOČEK", MAT, "snadno a rychle"), ("kniha_lidi", "VÝCHOVA", "LIDÍ", "#7B2D3B", "napsal Arny")):
        im, d = platno(600, 840, c)
        sv = jm == "kniha_kocek"
        d.rounded_rectangle((26, 26, 574, 814), 18, outline="#F8EED6" if sv else ZLU, width=9)
        d.text((300, 108), a, font=F(TUC, 88), fill="#FFFFFF" if sv else ZLU, anchor="mm", stroke_width=5, stroke_fill="#1F4B3C" if sv else "#3F0F1A")
        d.text((300, 246), b, font=F(TUC, 124 if sv else 146), fill=ZLU if sv else "#FFF3D2", anchor="mm", stroke_width=6, stroke_fill="#1F4B3C" if sv else "#3F0F1A")
        d.ellipse((120, 340, 480, 700), fill="#F8EED6" if sv else ZLU)
        if sv:
            kocka(d, 300, 660, 215, HNE)
            d.line((408, 640, 520, 470), fill=TER, width=16)                # ukazovátko
        else:
            tlapka(d, 300, 470, 150, HNE)
            for i, x in enumerate((216, 300, 384)):                         # tři poslušní lidé pod tlapkou
                d.ellipse((x - 25, 566, x + 25, 616), fill=("#F3C39C", "#E9B187", "#F7D3B0")[i]), d.rounded_rectangle((x - 30, 614, x + 30, 690), 22, fill=("#22242B", "#FFFFFF", "#3F78B8")[i])
        d.text((300, 756), pod, font=F(RUKA, 58), fill="#1F4B3C" if sv else "#FFF3D2", anchor="mm")
        im.save(f"{D}/{jm}.png")

    # --- vnitřní dvojstrana knihy pro kočky: nákres „člověk + zvonek = pamlsek“
    im, d = platno(1000, 700, PAP)
    d.line((500, 0, 500, 700), fill="#D9CDB2", width=8)
    d.text((250, 74), "LEKCE 1: ZVONEK", font=F(TUC, 42), fill="#7B2D3B", anchor="mm"), d.text((750, 74), "LEKCE 2: POHLED", font=F(TUC, 42), fill="#7B2D3B", anchor="mm")
    d.pieslice((110, 220, 270, 380), 180, 360, fill=ZLU, outline=INK, width=6), d.rectangle((96, 300, 284, 322), fill=INK), d.ellipse((176, 196, 204, 224), fill=INK)
    d.line((300, 290, 372, 290), fill=INK, width=9), d.polygon([(368, 268), (404, 290), (368, 312)], fill=INK)
    d.ellipse((420, 262, 466, 312), fill=TER), kocka(d, 750, 420, 200, HNE)
    for i in range(6):
        d.line((60, 470 + 34 * i, 60 + rn.randint(300, 380), 470 + 34 * i), fill="#A9A08E", width=8), d.line((560, 470 + 34 * i, 560 + rn.randint(300, 380), 470 + 34 * i), fill="#A9A08E", width=8)
    im.save(f"{D}/kniha_uvnitr.png")

    # --- koberec: retro půlkruhy a trojúhelníky
    im, d = platno(1200, 800, "#EFE0C2")
    d.rectangle((0, 0, 1199, 799), outline=LES, width=34), d.rectangle((44, 44, 1155, 755), outline=TER, width=12)
    B = [MAT, ZLU, TER, LES, "#E9A27A", "#C9DDB4"]
    for i in range(8):
        for j in range(5):
            x, y, c, e = 84 + 129 * i, 84 + 126.4 * j, B[(i * 2 + j * 3) % 6], B[(i + j * 5 + 2) % 6]
            if (i + j) % 3 == 0:
                d.pieslice((x, y, x + 129, y + 126), 180, 360, fill=c), d.pieslice((x, y + 63, x + 129, y + 189 - 1e-3), 180, 360, fill=e), d.rectangle((x, y + 126, x + 129, y + 127), fill="#EFE0C2")
            elif (i + j) % 3 == 1:
                d.polygon([(x + 4, y + 122), (x + 64, y + 6), (x + 125, y + 122)], fill=c), d.polygon([(x + 34, y + 122), (x + 64, y + 64), (x + 95, y + 122)], fill=e)
            else:
                d.ellipse((x + 10, y + 8, x + 119, y + 118), fill=c), d.ellipse((x + 38, y + 36, x + 91, y + 90), fill=e)
    im.save(f"{D}/koberec.png")

    # --- plakáty: list monstery a retro slunce
    im, d = platno(600, 840, "#F3E6CC")
    P_ = [(300 + (235 - 40 * (i % 2 == 0) * (3 < i < 27)) * math.sin(2 * math.pi * i / 30) * (1 - .18 * math.cos(2 * math.pi * i / 30)), 400 - 285 * math.cos(2 * math.pi * i / 30)) for i in range(30)]
    d.polygon(P_, fill=LES)
    for g in (-1, 1):
        for i in range(5):                                               # zářezy listu
            y = 270 + 78 * i
            d.polygon([(300 + g * 60, y + 26), (300 + g * 290, y - 26), (300 + g * 290, y + 8)], fill="#F3E6CC")
    d.line((300, 150, 300, 770), fill="#8FB98C", width=14)
    im.save(f"{D}/plakat_list.png")
    im, d = platno(600, 840, "#F0B24A")
    for i in range(20):
        a = math.pi * i / 10
        d.polygon([(300, 470), (300 + 900 * math.cos(a), 470 + 900 * math.sin(a)), (300 + 900 * math.cos(a + .157), 470 + 900 * math.sin(a + .157))], fill="#F7D08A")
    for r_, c in ((190, TER), (142, "#F6EAD2"), (96, CER)):
        d.ellipse((300 - r_, 470 - r_, 300 + r_, 470 + r_), fill=c)
    d.rectangle((0, 610, 600, 840), fill="#2F6B6B")
    for i in range(4):
        d.line([(20 * j, 650 + 46 * i + 11 * math.sin(j * .9 + i)) for j in range(32)], fill=MAT, width=12)
    im.save(f"{D}/plakat_slunce.png")

    # --- dětské kresby na lednici
    im, d = platno(640, 460, "#FFFDF6")
    d.ellipse((520, 20, 610, 110), fill="#F9D14B")
    d.rectangle((0, 400, 640, 460), fill="#86C06B")
    for x, h, c, vl in ((110, 210, "#2B2A33", "#6B4327"), (235, 190, "#E98FB0", "#8A5230"), (345, 120, "#3F78B8", "#F0CE62")):
        d.ellipse((x - 34, 400 - h - 60, x + 34, 400 - h + 8), fill="#F6CFA9", outline=INK, width=5), d.arc((x - 18, 400 - h - 42, x + 18, 400 - h - 10), 20, 160, fill=INK, width=5)
        d.arc((x - 36, 400 - h - 64, x + 36, 400 - h - 4), 185, 355, fill=vl, width=15)
        d.line((x, 400 - h + 8, x, 330), fill=c, width=16), d.line((x, 330, x - 26, 402), fill=c, width=10), d.line((x, 330, x + 26, 402), fill=c, width=10), d.line((x - 48, 400 - h + 70, x + 48, 400 - h + 50), fill=c, width=9)
        for g in (-12, 12):
            d.ellipse((x + g - 5, 400 - h - 36, x + g + 5, 400 - h - 26), fill=INK)
    kocka(d, 510, 402, 190, "#6A4030", ZLU)
    for g in (-1, 1):
        d.ellipse((510 + g * 20 - 13, 218, 510 + g * 20 + 13, 246), fill="#F9D14B", outline=INK, width=4)
    d.text((22, 14), "NAŠE RODINA", font=F(RUKA, 56), fill=CER)
    im.save(f"{D}/kresba_rodina.png")
    im, d = platno(460, 460, "#FFF7E4")
    d.ellipse((60, 232, 400, 420), fill="#DDE9F2", outline="#3F78B8", width=9)
    d.ellipse((120, 270, 340, 372), fill="#D69A45", outline="#8A5A22", width=7)
    for _ in range(40):
        x, y = rn.uniform(140, 320), rn.uniform(285, 355)
        d.line((x, y, x + 9, y + 4), fill="#A8702C", width=4)
    tlapka(d, 330, 200, 95, "#6A4030")
    d.text((230, 52), "KDO TO BYL?", font=F(RUKA, 66), fill=CER, anchor="mm")
    im.save(f"{D}/kresba_rizek.png")

    # --- káro (utěrka, závěska u dřezu) a pruhy (polštář)
    im, d = platno(256, 256, "#FFFBEF")
    for i in range(4):
        d.rectangle((64 * i, 0, 64 * i + 31, 255), fill="#F9DD91")
    for j in range(4):
        for i in range(8):
            d.rectangle((32 * i, 64 * j, 32 * i + 31, 64 * j + 31), fill="#F2C14E" if i % 2 == 0 else "#F9DD91")
    im.save(f"{D}/karo.png")


def foto():
    """Rodinná fotka a olejový portrét krále Arnyho: vykreslí Blender z našich postav."""
    sys.path.insert(0, HERE)
    from jadro3d import MIRY, Kocour, Muz, Obj, bpy, kamera, lampa, mat, nacti, obrys, r, rot, sc, srgb, stoj
    for n in ("Jarpos", "Marmodl", "Kubmod", "Arnymod"):
        nacti(n)
    J, M, K, A = Muz("Jarpos"), Muz("Marmodl"), Muz("Kubmod"), Kocour()
    MIRY.update({J: (.942, .12, .94, .31), M: (.892, .12, .90, .30), K: (.538, .069, .525, .225)})
    w = bpy.data.worlds.new("w")
    sc.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = srgb("#C9D4E6"), .55
    lampa("S", "SUN", (0, 0, 5), (1.1, 1.6, 2.6), 2.4, "#FFE9C8", angle=.4)
    r.resolution_percentage, sc.cycles.samples = 100, 32
    poz = Obj("Pozadi").box((0, 2, 1), (9, .1, 6), mat("p", "#6FAE98")).box((0, 0, -.05), (9, 5, .1), mat("z", "#E9C48E")).done()

    def snimek(jm, w_, h_, *a):
        r.resolution_x, r.resolution_y, r.filepath = w_, h_, f"{D}/{jm}.png"
        kamera(*a)
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
    J.poza(**{**stoj(J, -.34, .25, 8), "Usmev": .9, "Mrk": .1})
    M.poza(**{**stoj(M, .30, .20, -8), "Usmev": 1.})
    K.poza(**{**stoj(K, -.02, -.30, 0), "Usmev": 1., "Udiv": .3})
    A.poza(kde=(.46, -.55, 0), yaw=-14, akce=("Sed", 60), Privrene=.8, hl=(0, -8, 0))
    snimek("foto_rodina", 640, 800, (0, -4.6, 1.05), (.02, 0, .98), 27)
    for q in (J, M, K):
        for o in (q.arm, q.body, q.face):
            o.hide_render = True
    bpy.data.objects["Kubmod_licka"].hide_render = True
    mat("p", "#3B2A2E"), mat("z", "#5A2430")
    zl, cv, hr = mat("zlato", "#F0B93A", .3, metal=.35), mat("plast", "#B3202E", .8), mat("hranostaj", "#FBF6EA", .9)
    g = Obj("Koruna")                                                # koruna: obruč, hroty s kuličkami
    rot(g, [(.076, 0), (.086, 0), (.086, .044), (.076, .044), (.076, 0)], zl, 12)
    for i in range(6):
        a = math.pi * i / 3
        g.cyl((.081 * math.cos(a), .081 * math.sin(a), .036), (.104 * math.cos(a), .104 * math.sin(a), .125), .025, .004, zl, 4).ball((.105 * math.cos(a), .105 * math.sin(a), .131), (.014,) * 3, mat("rubin", "#E2354B", .2), 1)
    kor = obrys(g.done(), .004)
    g = Obj("Plast")                                                 # hermelínový límec a plášť
    rot(g, [(.082, .285), (.128, .258), (.142, .205), (.112, .185)], hr, 14, (0, -.065, 0)), rot(g, [(.115, .225), (.165, .11), (.205, .0)], cv, 14, (0, -.02, 0))
    for i in range(12):
        a = math.pi * i / 6
        g.box((.137 * math.cos(a), -.065 + .137 * math.sin(a), .226), (.014, .014, .030), mat("ocasky", "#26222A"), rz=math.degrees(a))
    obrys(g.done(), .005)
    A.poza(kde=(0, 0, 0), yaw=16, akce=("Sed", 60), Privrene=.55, hl=(8, -10, 0), Usmev=.6)
    bpy.context.view_layer.update()
    q = A.arm.matrix_world @ A.P["head"].matrix @ A.arm.data.bones["head"].matrix_local.inverted()
    kor.matrix_world = q @ __import__("mathutils").Matrix.Translation((0, -.075, .488))
    snimek("portret", 640, 800, (.0, -2.2, .42), (.0, 0, .345), 19.5)


try:
    import bpy  # noqa: F401
except ImportError:
    kresli(sys.argv[1])
else:
    foto()
