"""Společný náhled dílů „Vánoce napůl“: blender -b --factory-startup -P kultura_nahled.py -- [procenta] [vzorky]; pak python3 kultura_nahled.py dopíše text ve třech verzích (DÍL 1, 2, 3)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO = HERE + "/kultura_out/nahled_foto.png"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    from kultura_dil3 import A, DAREK, K, KO, KOR_A, PJ, PS, R4, SANTA, T, V, bpy, cici, dej_jiskry, hraj, jiskry, kamera, kocour, miska, na_kocce, na_tvar, okoli, poleno, r, sc, scena, stuj, svetla, ukaz, zv
    t = 41.3
    scena((PJ, PS, K, A), (), bez=("C_kruh", "C_cesko", "C_spanelsko", "O_gauc", "O_sedaky", "O_polstar"))
    sc.cycles.transparent_max_bounces = 26
    okoli(t, cz=0, es=0)
    svetla(KLIC=140, KLIC2=150, VYPLN=34)
    kamera((0, -4.6, 1.30), (0, -1.0, 1.30), 34)
    R, L = (-.37, -1.36, 1.42), (.38, -1.36, 1.11)             # vlevo dárek od Ježíška, vpravo kohout

    def poza(sg):
        d = stuj(PJ, 0, -1.05, 0, -.10, bend=6, hlava=(0, -4))
        d.update(R=R, L=L, Rd=(-.5, -.8, .1), Ld=(.5, -.8, .1), Rp=(0, 0, 1), Lp=(0, 0, 1), Rpole=(-.8, .3, -.6), Lpole=(.8, .3, -.6), pest=(12, 12))
        d.update(Udiv=1. if sg < 0 else .55, OboNahoru=1., Mrk=0., Usmev=-.4 if sg < 0 else 1.)
        return d
    hraj(PJ, lambda _: poza(-1), t), hraj(PS, lambda _: poza(1), t)
    DAREK[0].matrix_world = T(*(V(R) + V((-.02, -.05, .03)))) @ R4(24) @ zv(1.15)
    kohout = KO.poza(T(*(V(L) + V((.02, -.02, .02)))) @ R4(-10) @ zv(.82), hlava=(14, 4, -8), krk=.4, zobak=.6, vicko=.08, mavni=42)
    log = poleno(T(.02, -2.40, .58) @ R4(-3) @ zv(1.02), vicko=(.0, .0), oci=(-4, 24), pusa=1)
    hraj(K, lambda _: {**stuj(K, -.30, -1.90, 12, .20, hlava=(-16, -6), bend=4), "Udiv": 1., "OboNahoru": 1., "Mrk": 0.}, t)
    M_ = miska((.33, -2.02, .43), 20)
    kocour(lambda t: cici((.33, -2.02, .56), -8, t, krk=(0, 6, 0), Zornice=1.), t)
    KOR_A.matrix_world = na_kocce("head")
    SANTA.hide_render = True
    ukaz([DAREK[0], *kohout, *log, *M_, KOR_A] + dej_jiskry(jiskry(t, t - .30, (0, -1.3, 1.95), 60, 1.2, .9, .008)))
    na_tvar((-.4, -3.6, 1.9), (0, -1.1, 1.5), 16)
    r.resolution_percentage, sc.cycles.samples = proc, vz
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


def vlajky(cil):
    """Do fotky přidá nálepky s vlajkami, vlevo Česko, vpravo Španělsko."""
    from PIL import Image, ImageDraw
    im = Image.open(FOTO).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    for x, uhel, pruhy in ((42, 7, (("#FFFFFF", 0, .5), ("#D7141A", .5, 1))), (814, -7, (("#AA151B", 0, .25), ("#F1BF00", .25, .75), ("#AA151B", .75, 1)))):
        v = Image.new("RGBA", (960, 700))
        d = ImageDraw.Draw(v)
        d.rounded_rectangle((60, 60, 900, 640), 60, "#1A0F0A")
        for barva, a, b in pruhy:
            d.rectangle((100, 100 + 500 * a, 860, 100 + 500 * b), barva)
        if x < 540:
            d.polygon(((100, 100), (480, 350), (100, 600)), "#11457E")
        v = v.rotate(uhel, Image.BICUBIC, expand=True)
        v = v.resize((224, round(224 * v.height / v.width)), Image.LANCZOS)
        im.paste(v, (x, 252), v)
    im.save(cil)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        from salat_nahled import text
        S = FOTO.replace(".png", "_vlajky.png")
        vlajky(S)
        for i in (1, 2, 3):
            text(S, f"{HERE}/kultura_NAHLED_dil{i}.jpg", (("VÁNOCE NAPŮL", 90, "#FFFFFF"), (f"DÍL {i}", 236, "#FFD23F")))
