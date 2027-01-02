"""Svět výzvy na Instagram: byt z „Výchovy kočky“ přestěhovaný do Prahy (za oknem zasněžené Hradčany) a rekvizity:
krabice TVŮJ PŘÍBĚH, mobil, bubliny s komentáři, srdíčka a kapr s raketou. Tvary podle volných předloh (Objaverse), vše vymodelované znovu.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jadro3d          # noqa: E402
import kocka_scena as KS          # noqa: E402 – byt, herci a pomůcky režie
from kocka_scena import *          # noqa: E402,F403
from kapr import Kapr          # noqa: E402
from praha_mesto import VENKU, kouri_se, praha, KOURI          # noqa: E402

# ============================================================================ Praha za oknem místo zahrady
for o_ in SVET["venku"]:
    o_.hide_render = o_.hide_viewport = True
MESTO = T(2.25, 0, .15) @ Z4((.80, 1, .80))
PRAHA = praha()
SVET["venku"] = [o_ for o_ in SVET["venku"] if o_.name in ("Nebe", "Snezeni")] + [PRAHA] + KOURI
for o_ in [PRAHA] + KOURI:
    o_.visible_glossy = False
PRAHA.matrix_world = MESTO
bpy.data.objects["Nebe"].matrix_world = T(0, 40, 0) @ Z4((3.4, 1, 2.6))      # obloha až za Hrad
kam.data.clip_end = 120
ZLATO = (1.10, 1.0, .86)                                       # odpolední slunce na fasádách


def mesto(u=.86):
    """u = 1 bílý den, 0 noc; k tomu teplý nádech odpoledne."""
    for m, (a, b, c, d) in VENKU.items():
        q = bsdf(m).inputs
        q["Emission Color"].default_value = (*[(x + (y - x) * u) * z for x, y, z in zip(a[:3], b[:3], ZLATO)], 1)
        q["Emission Strength"].default_value = c + (d - c) * u


mesto()


def dym(t):
    kouri_se(t)
    for o in KOURI:
        o.matrix_world = MESTO @ o.matrix_world


# ============================================================================ krabice TVŮJ PŘÍBĚH
BW, BD, BH = .38, .30, .26
g_ = Obj("box").box((0, 0, .004), (BW, BD, .008), KARTON2)
for c_, s_ in (((0, -BD / 2, BH / 2), (BW, .008, BH)), ((0, BD / 2, BH / 2), (BW, .008, BH)), ((-BW / 2, 0, BH / 2), (.008, BD, BH)), ((BW / 2, 0, BH / 2), (.008, BD, BH))):
    g_.box(c_, s_, KARTON)
BOX = vec("box", g_, .002, .004)
for i_, (p_, rz_, s_) in enumerate((((0, -BD / 2, BH), 0, BW), ((BW / 2, 0, BH), 90, BD), ((0, BD / 2, BH), 180, BW), ((-BW / 2, 0, BH), -90, BD))):
    o_ = vec(f"box_{i_}", Obj(f"box_{i_}").box((0, 0, .066), (s_ - .012, .006, .132), KARTON2 if i_ % 2 else KARTON), .0015, .003)
    o_.parent, o_["zaklad"] = BOX, [x for r_ in (T(p_) @ R4(rz_)) for x in r_]
VECI["box_t"] = napis("V_box_t", "TVŮJ PŘÍBĚH", .068, (0, -BD / 2 - .0055, .118), CRN, parent=BOX)
g_ = Obj("list").box((0, BD / 2 - .0055, .166), (.250, .0015, .150), ma("papir_l", "#FFFDF4", .8, em=.10))      # uvnitř visí rozepsaná první stránka
o_ = vec("box_p", g_, .002, .002)
o_.parent = BOX
VECI["box_pt"] = napis("V_box_pt", "Byl jednou…", .034, (0, BD / 2 - .0070, .192), CRN, parent=BOX)


def krabice(M, uhly=(-125, -125, -125, -125)):
    """M = dno krabice; úhly chlopní (0 = svisle nahoru, záporně ven)."""
    BOX.matrix_world = M
    for i, a in enumerate(uhly):
        z = list(VECI[f"box_{i}"]["zaklad"])
        VECI[f"box_{i}"].matrix_local = Matrix([z[j:j + 4] for j in (0, 4, 8, 12)]) @ R4(0, -a)


SV_BOX = lampa("Box_sv", "POINT", (0, 0, 1), (0, 0, 0), 0, "#FFE2B4", shadow_soft_size=.05)

# ============================================================================ mobil
g_ = Obj("mob").box((0, 0, 0), (.088, .010, .172), ma("mob_ram", "#2B2F45", .3, .3))
vec("mob", g_, .004, .003)
DISP = mat("mob_disp", "#FFFFFF", .3, 1.1)
g_ = Obj("mob_d").box((0, -.0056, 0), (.080, .001, .162), DISP)
for i_, c_ in enumerate(("#FF8A3C", "#35B6FF", "#FF5C8A", "#58CC6B")):
    z_ = .056 - .036 * i_
    g_.ball((-.027, -.0064, z_), (.0078, .0008, .0078), mat("av" + c_, c_, .5, .6), 1).box((.005, -.0064, z_ + .004), (.040, .0008, .005), mat("mob_r1", "#4A5068", .5, .2)).box((.000, -.0064, z_ - .005), (.030, .0008, .004), mat("mob_r2", "#B4BACB", .5, .5))
vec("mob_d", g_, 0, 0).parent = VECI["mob"]


# ============================================================================ bubliny s komentáři a srdíčka
CERV, BILP, SEDP = mat("srdce_c", "#FF2F55", .35, .55), mat("bub_bila", "#FFFFFF", .55, .30), mat("bub_seda", "#8A90A6", .6, .2)
ZLP = mat("bub_zlata", "#FFD04A", .4, .45)
srdce_P = lambda r_: [(r_ * .062 * 16 * math.sin(a) ** 3, r_ * .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (2 * math.pi * (i + .5) / 20 for i in range(20))]


def deska(g, P, tl, m, y=0.):
    """Vytažený tvar: P = obrys (x, z) kolem počátku, líc k −Y; lehce vypouklý, ať se plošky lesknou."""
    n, c = len(P), V((sum(p[0] for p in P) / len(P), y - tl, sum(p[1] for p in P) / len(P)))
    for i in range(n):
        (a, b), (c_, d) = P[i], P[(i + 1) % n]
        g.poly([(a, y, b), (c_, y, d), (c.x + (c_ - c.x) * .93, y - tl, c.z + (d - c.z) * .93), (c.x + (a - c.x) * .93, y - tl, c.z + (b - c.z) * .93)], m)
        g.poly([(c.x, y + .001, c.z), (c_, y, d), (a, y, b)], m)
        g.poly([c, (c.x + (a - c.x) * .93, y - tl, c.z + (b - c.z) * .93), (c.x + (c_ - c.x) * .93, y - tl, c.z + (d - c.z) * .93)], m)
    bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    return g


def oblak(w_, h, r_, n=4):
    return [(sx * (w_ / 2 - r_) + r_ * math.cos(a0 + math.pi / 2 * i / n), sz * (h / 2 - r_) + r_ * math.sin(a0 + math.pi / 2 * i / n)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, math.pi * 1.5)) for i in range(n + 1)]


SRDCE = []
for i_ in range(18):
    SRDCE.append(vec(f"srd{i_}", deska(Obj(f"srd{i_}"), srdce_P(.045), .016, CERV if i_ % 3 else mat("srdce_r", "#FF7AA0", .35, .5)), 0, .003))
KOMENTY = [("Kapr letí\nna Měsíc!", 9, "#FF8A3C"), ("Babička\nvs. robot", 812, "#35B6FF"), ("Arny učí\nv autoškole", 1204, "#58CC6B"), ("Jarda peče\nbábovku", 356, "#B46CFF"), ("Duch\nv metru", 640, "#FFC21E"),
           ("Kuba našel\ndinosaura", 978, "#FF5C8A"), ("Zombie\nz lednice", 421, "#35C9B0"), ("Hlavní role:\nARNY", 1, "#5A3A28")]
cislo = lambda n: f"{n:,}".replace(",", " ")
BW_, BH_ = .40, .17
for i_, (txt_, n_, c_) in enumerate(KOMENTY):
    g_ = deska(Obj(f"bub{i_}"), oblak(BW_, BH_, .055), .020, ZLP if i_ == 0 else BILP)
    g_.poly([(-.13, -.004, -BH_ / 2 + .010), (-.07, -.004, -BH_ / 2 + .010), (-.145, -.004, -BH_ / 2 - .045)], ZLP if i_ == 0 else BILP)
    b_ = vec(f"bub{i_}", g_, 0, .005)
    g_ = Obj("av").cyl((-.143, -.0205, .012), (-.143, -.0265, .012), .036, .036, mat("av" + c_, c_, .5, .6), 12)
    for s_ in (-1, 1):
        g_.ball((-.143 + s_ * .012, -.0270, .020), (.0052, .0016, .0074), CRN, 1)
    for j_ in range(5):
        a_ = rad(215 + 27.5 * j_)
        g_.ball((-.143 + .018 * math.cos(a_), -.0270, .012 + .016 * math.sin(a_)), (.0042, .0014, .0034), CRN, 1)
    vec(f"bub{i_}_a", g_, 0, 0).parent = b_
    VECI[f"bub{i_}_t"] = napis(f"V_bub{i_}_t", txt_, .040, (.040, -.0215, .026), CRN, parent=b_)
    vec(f"bub{i_}_s", deska(Obj("s"), srdce_P(.019), .006, CERV), 0, 0).parent = b_
    VECI[f"bub{i_}_s"].matrix_local = T(-.005, -.0205, -.052)
    VECI[f"bub{i_}_n"] = napis(f"V_bub{i_}_n", cislo(n_), .030, (.060, -.0215, -.053), CERV, parent=b_)
for n_ in [n for n in VECI if n.startswith(("bub", "srd"))]:
    VECI[n_].visible_shadow = False


def bublina(i, M, lajky=None, tep=1.):
    VECI[f"bub{i}"].matrix_world = M
    VECI[f"bub{i}_s"].matrix_local = T(-.005, -.0205, -.052) @ Z4(tep)
    if lajky is not None:
        VECI[f"bub{i}_n"].data.body = cislo(lajky)


# velká bublina závěru: píše se do ní příběh diváka
VEL = vec("velka", deska(Obj("velka"), oblak(1.02, .34, .13), .03, BILP), 0, .008)
VECI["velka_t"] = napis("V_velka_t", "", .130, (0, -.033, .0), CRN, parent=VEL)
g_ = Obj("velka_o").poly([(-.10, -.004, -.155), (.06, -.004, -.155), (-.09, -.004, -.27)], BILP)
vec("velka_o", g_, 0, 0).parent = VEL

# ============================================================================ kapr kosmonaut s raketou na zádech
nacti("Kapr")
KAPR = Kapr()
LIDE[KAPR] = [KAPR.o]
KAPR.cepice.hide_render = KAPR.cepice.hide_viewport = True
do_svetla(KAPR.o)
RA, RA2 = ma("raketa", "#F4F4F0", .35), ma("raketa2", "#E23B33", .35)
g_ = Obj("rak").cyl((0, .10, 0), (0, .30, 0), .036, .042, RA, 10).cyl((0, .02, 0), (0, .10, 0), .002, .036, RA2, 10).cyl((0, .30, 0), (0, .325, 0), .030, .038, CRN, 10).cyl((0, .17, 0), (0, .185, 0), .043, .043, RA2, 10)
for i_ in range(3):
    d_ = Ry(120 * i_ + 60) @ V((0, 0, 1))
    for f_ in (1, -1):
        g_.poly([d_ * .036 + V((0, .22, 0)), d_ * .085 + V((0, .31, 0)), d_ * .080 + V((0, .345, 0)), d_ * .036 + V((0, .31, 0))][::f_], RA2)
vec("rak", g_, 0, .003)
PLA = [vec(f"rak_{i_}", Obj(f"rak_{i_}").cyl((0, 0, 0), (0, l_, 0), r_, .002, mat("plamen" + str(i_), c_, .9, e_), 8), 0, 0) for i_, (l_, r_, c_, e_) in enumerate(((.26, .034, "#FF7A1E", 1.5), (.17, .022, "#FFD84A", 2.2)))]
for o_ in PLA:
    o_.parent = VECI["rak"]
KOULE = vec("helma", Obj("helma").ball((0, .035, .008), (.135, .135, .135), sklo("helma_skl", "#DDF4FF", .55, .12), 3), 0, 0)
KOULE.visible_shadow = False
OBLACKY = [vec(f"obl{i_}", Obj(f"obl{i_}").ball((0, 0, 0), (1, 1, 1), mat("oblacek", "#FFF6E6", .95, .30), 1), 0, 0) for i_ in range(16)]


def kapr_leti(t, t0, draha, mer=.62):
    """Kapr letí po dráze draha(čas od startu) a nechává za sebou obláčky."""
    u = t - t0
    p, q = V(draha(u)), V(draha(u + .02))
    M = T(p) @ (q - p).to_track_quat("-Y", "Z").to_matrix().to_4x4() @ R4(0, 0, 12 * math.sin(u * 7)) @ Z4(mer)
    KAPR.poza(M @ T(0, 0, -.312), telo=0, ohyb=14, faze=u * 20, pusa=.8, usmev=1, vicko=0, oci=1.12, mav=math.sin(u * 16))
    VECI["rak"].matrix_world = M @ T(0, -.20, .125)
    for o, a in zip(PLA, (0, 1)):
        o.matrix_local = T(0, .32, 0) @ Z4((1, .8 + .35 * math.sin(u * 61 + a), 1))
    KOULE.matrix_world = KAPR.hlava
    for i, o in enumerate(OBLACKY):
        v = u - .045 * i - (u % .045)
        st = u - v
        o.hide_render = v < .03
        o.matrix_world = T(V(draha(max(0, v))) + V((0, .10, .02 - .10 * st))) @ Z4(mer * (.03 + .11 * min(1, st * 3.2) * max(0, 1 - st / .72)) + 1e-4)
