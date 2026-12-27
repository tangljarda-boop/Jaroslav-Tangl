"""
Náhled (titulní obrázek) k filmu o Švýcarsku 1930: holčička zblízka na bedně, za ní vyvolávač v buřince.

/opt/blender/blender -b --factory-startup -P svycarsko_nahled.py -- SLOŽKA      vykreslí podklad
python svycarsko_nahled.py SLOŽKA                                             překreslí tuší a přidá nápis → svycarsko_NAHLED.jpg
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
T = 5.32

if "--" in sys.argv:
    import svycarsko_zabery as Z
    from mathutils import Vector as V

    c = sys.argv[sys.argv.index("--") + 1] + "/nahled/0000"
    os.makedirs(os.path.dirname(c), exist_ok=True)
    Z.naves(zadni=False), Z.obloha("#3C484A", .62), Z.bedna(0, 0, 3)
    _, sv = Z.stojan(-.92, .75, -8, 150)
    g, m = Z.Herec("Ty"), Z.muzi("urednik")
    Z.lampa("mesic", "SUN", (-6, 5, 8), (0, 0, 0), .9, "#7F98A8", angle=.08)
    Z.lampa("dopln", "AREA", (-.80, -.98, 1.86), (0, 0, 1.52), 9.5, "#FFCB92", size=.45)
    Z.lampa("tvar", "AREA", (-.45, -1.10, 1.95), (.30, .55, 1.72), 13, "#FFD3A0", size=.30)
    g.stoj(-.09, 0, 5, z=.60, Smutek=1., OboNahoru=.45, Udiv=.25, hlava=(-4, 3), bend=5, ramena=6, **Z.ruka_ty(T, g))
    u, x, y = m["urednik"], .40, .56
    u.stoj(x, y, Z.kam_yaw(x, y, .1, -1.8), hlava=(-8, 7), bend=9, Zlost=.95, Soustredeni=.3, l=(.24, -.34, 1.05), ld=(-.2, -.9, .2), pest=(30, 14), r=(-.330, -.500, 1.405), rd=(-.55, -.80, -.25), rp=(0, -.25, -1))
    Z.pruchody()
    k = Z.stav(lambda t: ((.12, -1.80, 1.32), (.055, 0, 1.755), 47), T)
    Z.kresli(c, Z.SIR, Z.VYS, 24, .42, navic={**k, "dal": k, "ohn": [0, 0, 1.5], "t": T, "i": 2, "zab": "02", "para": [], "paprsky": [], "styl": {"expo": 2.2}})
else:
    import cv2
    import numpy as np

    import svycarsko_sloz as S
    from svycarsko_kresli import obraz

    o, _ = obraz(sys.argv[1] + "/nahled/0000")
    o = o[32:32 + S.H, 18:18 + S.W].astype(np.float32)
    o = np.power(np.clip(o, 0, 1), .76) * S.kraje()
    y = np.linspace(0, 1, S.H, dtype=np.float32)[:, None, None]
    o *= 1 - .45 * (1 - S.hl(y, .02, .30)) - .35 * S.hl(y, .78, .98)      # klid pod nápisy
    for text, vel, jm, x, y_, barva in (("BORN IN", 104, "fell_sc", 540, 176, S.KREM), ("SWITZERLAND", 124, "fell_sc", 540, 286, S.KREM), ("1930?", 280, "fell_sc", 540, 466, S.ZLATA), ("LOWEST BID WINS", 100, "fell_sc", 540, 1600, S.KREM)):
        rgb, al = S.tus(text, vel, jm, barva, 0)
        S.poloz(o, rgb, al, x, y_)
    cv2.imwrite(HERE + "/svycarsko_NAHLED.jpg", (np.clip(o, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
