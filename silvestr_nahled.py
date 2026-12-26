"""Náhledový obrázek k videu „Silvestr po celém světě“: blender -b --factory-startup -P silvestr_nahled.py -- [procenta] [vzorky]; pak python3 silvestr_nahled.py dopíše text."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/silvestr_out/nahled_foto.png", HERE + "/silvestr_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    """Rodiče o jedenácté dopoledne vítají Nový rok, Budulínek kamenně jí lupínky a kocour krade chlebíček."""
    from silvestr_scena import (A, CHLEB, FLET, JP, K, MP, ROL, SEKTL, T, TZ, V, VYZD, R4, bod_svetlo, bpy, cepicka, cepicka_a, dej, drz, hraj, kamera, kocour_u, konfety, lzice, na_tvar, okoli, pena, prostor, r, sc, scena, snidane, stoj, svetla,
                                tabule, ukaz, zakladni, zv)
    t, X = 2.62, .62
    zakladni()
    okoli(t, 0.)
    kamera((X, -2.75, 1.30), (X, -.3, 1.455), 40)
    svetla(ROL["noc"], KLIC=170, KLIC2=70, VYPLN=44, STROP=22, ROL=130)
    smich = dict(Usmev=1., Udiv=1., OboNahoru=1., OboDolu=.3, Mrk=0.)

    def tata(_):
        x, y = X - .27, .02
        b, n = prostor(x, y, 12)
        d = stoj(JP, x, y, 12, hip=(x, y, .80), bend=10, hlava=(-6, -8), tilt=-8, R=b(-.20, -.24, 1.66), Rd=n(.1, -.3, 1), Rpole=n(-.9, .2, -.5), L=b(.30, -.20, 1.05), Ld=n(0, -.6, .4), Lpole=n(.9, .2, -.5), pest=(52, 52))
        return d | smich

    def mama(_):
        x, y = X + .29, .02
        b, n = prostor(x, y, -12)
        d = stoj(MP, x, y, -12, hip=(x, y, .80), bend=8, hlava=(6, -8), tilt=8, L=b(.18, -.24, 1.62), Ld=n(-.1, -.3, 1), Lpole=n(.9, .2, -.5), R=b(-.28, -.20, 1.05), Rd=n(0, -.6, .4), Rpole=n(-.9, .2, -.5), pest=(40, 40))
        return d | smich
    hraj(JP, tata, t), hraj(MP, mama, t)
    d, u = snidane(t)
    d.update(Mrk=.36, Usmev=-.15, Udiv=.0, hlava=(0, 0), PohledL=0.)
    hraj(K, lambda _: d, t)
    kocour_u((X - .195, -1.37, TZ - .07), 16, t, krk=(0, 8, 0), Zornice=.8, Usmev=.8, Mrk=.18, PohledL=-.4, usi=0)
    rek = [cepicka(JP), cepicka(MP), cepicka(K, .10), cepicka_a(), dej(CHLEB[0], T(X - .140, -1.590, TZ + .235), R4(48, 0, 12), zv(.95)), VYZD, drz(SEKTL, JP, "R", (-.10, -.12, 1)), drz(FLET[0], MP, "L", (.06, -.05, 1))]
    scena((JP, MP, K, A), ROL["noc"].set(1., t=t, svit=False) + tabule(t, pryc=(0,)) + lzice(t, u) + rek, bez=("O_",))
    us = SEKTL.matrix_world @ V((0, 0, .19))
    ukaz(ROL["noc"].ohne(t, 1.95, .36)), ukaz(pena(t, 2.0, us)), ukaz(konfety(t, 2.0, (X, .35, 1.6), 5.2, r_=.024, vyska=1.0))
    na_tvar((X - .6, -2.4, 1.5), (X, -.2, 1.35), 12)
    r.resolution_percentage, sc.cycles.samples = proc, vz
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 32)
    else:
        from PIL import Image
        from salat_nahled import text
        if (im := Image.open(FOTO).convert("RGB")).width == 1080:   # žlutá konfeta mezi „11“ a „R“ vypadala jako apostrof
            im.paste(im.crop((356, 350, 398, 378)), (356, 303))
            im.save(FOTO)
        text(FOTO, VEN, (("SILVESTR", 70, "#FFFFFF"), ("V 11 RÁNO?!", 262, "#FFD23F")))
