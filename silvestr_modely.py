"""
Společenské oblečení pro „Silvestr po celém světě“: Jarpos ve vestě s motýlkem, Marmodl ve zlatých flitrových šatech.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P silvestr_modely.py -- smokink | saty
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salat_modely import *          # noqa: E402,F403
from salat_modely import BEZ_J, BEZ_M, CERNA, DOLE_J, DOLE_M, HLADKA, KRK_J, KRK_M, PAZE_J, PAZE_M, TRUP_J, TRUP_M, Kroj, bez_masle, elipsa, sukne, svetr, uloz      # noqa: E402


def plat(s, body, m, kost, tl=.012):
    """Destička z mnohoúhelníku (klopy, náprsenka): body zepředu, tloušťka dozadu."""
    dl, vg = s.dl, s.vg[kost]
    A, B = [s.bm.verts.new(q) for q in body], [s.bm.verts.new((q[0], q[1] + tl, q[2])) for q in body]
    for v in A + B:
        v[dl][vg] = 1
    n = len(body)
    for f in [A, B[::-1]] + [[A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]] for i in range(n)]:
        s.bm.faces.new(f).material_index = s.ix[m]


def motylek(s, c, m, m2, kost, v=1.):
    c = V(c)
    for sg in (-1, 1):
        ps = [c + V((sg * x * v, y, z * v)) for x, y, z in ((.012, -.012, .014), (.078, -.004, .040), (.086, 0, .004), (.074, -.004, -.040), (.012, -.012, -.014))]
        plat(s, ps[::sg], m, kost, .022)
    s.koule(c + V((0, -.010, 0)), (.019 * v, .016, .021 * v), m2, kost)


def smokink():
    a, b, f = svetr("Jarpos", "Jarpos_smokink", ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.07, .10), None, "#F4F1EA", "#F4F1EA", KRK_J, DOLE_J, HLADKA + HLADKA)
    KOS, VES, KLO = bpy.data.materials["svetr_jarpos_smokink"], mat("smokink_vesta", "#1F2A55", .8), mat("smokink_klopa", "#34438A", .35)
    MOT, KNO, BOT, KAP = mat("smokink_motylek", "#D3202F", .4), mat("smokink_knoflik", "#F0B83C", .3, metal=.6), mat("smokink_boty", "#0E0E12", .2), mat("smokink_kapesnik", "#F0B83C", .5)
    s = Kroj(b, [KOS, VES, KLO, MOT, KNO, BOT, KAP])
    s.barva(lambda n, c: n.startswith("svetr") and abs(c.x) < .185 and c.z < 1.475, VES)
    s.barva(lambda n, c: n.startswith("lem") and c.z < 1.0 and abs(c.x) < .3, VES)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BOT)
    y = -.158
    plat(s, [(-.085, y + .035, 1.470), (0, y - .002, 1.155), (.085, y + .035, 1.470)], KOS, "chest", .010)                     # náprsenka
    for sg in (-1, 1):
        ps = [(sg * .080, y + .025, 1.480), (sg * .005, y - .010, 1.140), (sg * .060, y - .012, 1.235), (sg * .120, y + .012, 1.400)]
        plat(s, ps[::sg], KLO, "chest", .014)
    plat(s, [(.075, y - .012, 1.300), (.130, y - .002, 1.296), (.128, y - .002, 1.316), (.112, y - .008, 1.350), (.098, y - .010, 1.322), (.086, y - .012, 1.346)], KAP, "chest", .010)
    motylek(s, (0, -.148, 1.462), MOT, MOT, "chest")
    for z_ in (1.10, 1.04, .98):
        s.koule((0, -.150, z_), (.013, .008, .013), KNO, "spine" if z_ > 1.05 else "hips")
    s.hotovo()
    uloz("Jarpos_smokink", [a, b, f])


def saty():
    a, b, f = svetr("Marmodl", "Marmodl_saty", ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.10, .14), None, "#E9AE33", "#E9AE33", KRK_M, DOLE_M, HLADKA + HLADKA)
    FLI, LEM, PAS = bpy.data.materials["svetr_marmodl_saty"], mat("saty_lem", "#FFF0C4", .5), mat("saty_pas", "#C21F5B", .4)
    PUN, BOT = mat("saty_puncochy", "#3A2A44", .7), mat("saty_boty", "#C21F5B", .3)
    s = Kroj(b, [FLI, LEM, PAS, PUN, BOT])
    bez_masle(f)
    s.barva(lambda n, c: n in ("zena_dzinsy", "zena_dzinsy_manzeta"), PUN)
    s.barva(lambda n, c: n in ("zena_ruzova_svetla", "zena_magenta", "zena_bila") and c.z < .3, BOT)
    sukne(s, .955, .52, .200, .158, 1.34, FLI, LEM)
    s.prsten([elipsa(.205 + d, .163 + d, z, .006, 16) for d, z in ((-.004, .925), (.012, .930), (.012, .985), (-.004, .990))], PAS, "hips")
    s.koule((-.10, -.150, .958), (.040, .016, .030), PAS, "hips"), s.koule((-.155, -.130, .958), (.034, .016, .034), PAS, "hips"), s.koule((-.045, -.166, .958), (.034, .016, .034), PAS, "hips")
    for i in range(9):                                         # náhrdelník z perel
        w = -1.15 + 2.3 * i / 8
        s.koule((.092 * math.sin(w), -.010 - .118 * math.cos(w), 1.335 - .050 * math.cos(w)), (.0135,) * 3, LEM, "chest")
    s.hotovo()
    uloz("Marmodl_saty", [a, b, f])


if __name__ == "__main__":
    {"smokink": smokink, "saty": saty}[sys.argv[sys.argv.index("--") + 1]]()
