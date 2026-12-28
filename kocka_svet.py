"""Svět „Výchovy kočky“: slunečný byt plný kytek (retro kuchyň, jídelní stůl, obývák s velkým oknem), tmavá chodba na stín „bestie“ a za okny osvícený sníh v mlze.
Postup: 1 modely → 2 barvy → 3 textury → 4 materiály → 5 světlo → 6 mlha → 7 sníh → 8 závěrečné úpravy (ty jsou v kocka_zvuk.py).
Zkouška: blender -b --factory-startup -P kocka_svet.py -- výstup.png <pohled>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

T = lambda x=0., y=0., z=0.: Matrix.Translation(V(x) if hasattr(x, "__len__") else (x, y, z))
R4 = lambda yaw=0, pitch=0, roll=0: (Rz(yaw) @ Rx(pitch) @ Ry(roll)).to_4x4()
Z4 = lambda s: Matrix.Diagonal((s, s, s, 1)) if not hasattr(s, "__len__") else Matrix.Diagonal((*s, 1))
TEX = os.path.join(HERE, "kocka_textury")
rr = random.Random(11)
for n_ in ("Jarpos", "Marmodl", "Kubmod", "Arnymod"):          # postavy nesou i materiál tmavého obrysu
    nacti(n_)

# ============================================================================ 2–4 barvy, textury, materiály
def ma(jm, hexcol, rough=.82, metal=0., em=0., tex=None):
    """Materiál i s povrchem: tex = (měřítko, barva, reliéf[, tah])."""
    if jm in bpy.data.materials:
        return bpy.data.materials[jm]
    m = mat("k_" + jm, hexcol, rough, em, metal)
    m.name = jm
    if tex:
        povrch(m, tex[0], tex[3] if len(tex) > 3 else (1, 1, 1), tex[1], tex[2], (max(.05, rough - .22), min(1, rough + .12)))
    return m


MAT, MAT2, MAT3 = ma("mata", "#8CC7AE", .55, tex=(7, .04, .10)), ma("mata2", "#6DAF97", .6), ma("mata3", "#B9DEC9", .6)
KRE, KRE2, BIL = ma("kremova", "#FBF1DB", .7, tex=(5, .03, .12)), ma("kremova2", "#E9D8B8", .75), ma("bila", "#FBF8F0", .5)
ZLU, ZLU2, TER, TER2 = ma("maslova", "#F4C95C", .45, tex=(6, .04, .08)), ma("maslova2", "#DDA93A", .5), ma("terakota", "#D9764F", .85, tex=(9, .10, .35)), ma("terakota2", "#B95B3C", .85, tex=(9, .10, .3))
CER, CER2, HOR = ma("korala", "#E05A45", .38, tex=(5, .03, .05)), ma("korala2", "#B9402F", .5), ma("horcice", "#E3A83A", .88, tex=(60, .10, .55))
HOR2, SAL, PET = ma("horcice2", "#C98C28", .9, tex=(60, .10, .5)), ma("salviova", "#BCCFB2", .9, tex=(3, .04, .22)), ma("petrolej", "#2E6E72", .85, tex=(50, .10, .45))
DR1, DR2, DR3 = (ma(f"drevo{i}", c, .6, tex=(3.2, .13, .22, (1, 7, 7))) for i, c in enumerate(("#CD9359", "#BD824A", "#D9A46A"), 1))
DRS, DRT, DRV = ma("drevo_svetle", "#E2B57C", .55, tex=(4, .10, .2, (1, 8, 8))), ma("orech", "#8A5733", .5, tex=(4, .16, .2, (1, 8, 8))), ma("orech_svisly", "#8A5733", .5, tex=(4, .16, .2, (8, 8, 1)))
OCL, CHR, MOS, CRN = ma("ocel", "#AEBAC6", .32, .55), ma("chrom", "#DCE4EA", .16, .7), ma("mosaz", "#E0AC48", .30, .45), ma("cerna", "#26272F", .55)
SKC, TMV, HLN = ma("sklo_cerne", "#20242E", .12), ma("stin", "#5A4A44", .95), ma("hlina", "#4B3226", .98, tex=(40, .25, .9))
Z1, Z2, Z3, Z4_, Z5, STO = ma("zelen1", "#3F8A50", .55), ma("zelen2", "#74B45C", .55), ma("zelen3", "#2C6B45", .5), ma("zelen4", "#A8CC6E", .6), ma("zelen5", "#5BA38C", .6), ma("stonek", "#6E8F4A", .8)
ZAC = ma("zaclona", "#FFF9EA", .9, em=.16, tex=(80, .03, .2))
SISAL, KARTON, KARTON2 = ma("sisal", "#D8BC8A", .95, tex=(90, .16, .8)), ma("karton", "#C9995F", .92, tex=(22, .06, .3)), ma("karton2", "#A97B47", .92)
TEPLA = ma("tepla", "#FFD08A", em=2.2)
KERAM = ma("keramika", "#F5F1E6", .28)


def obr_mat(jm, soubor, rough=.8, em=0.):
    """Obrázek podle UV; rub čistý papír."""
    if jm in bpy.data.materials:
        return bpy.data.materials[jm]
    m = mat(jm, "#F6EFDC", rough)
    nt, b = m.node_tree, bsdf(m)
    uv, im, ge, mx = (nt.nodes.new("ShaderNode" + x) for x in ("UVMap", "TexImage", "NewGeometry", "Mix"))
    uv.uv_map, mx.data_type = "UV", "RGBA"
    im.image, im.extension = bpy.data.images.load(os.path.join(TEX, soubor), check_existing=True), "REPEAT" if soubor == "karo.png" else "EXTEND"
    A_, B_ = [i for i in mx.inputs if i.type == "RGBA"][:2]
    B_.default_value = srgb("#EFE6D0")
    nt.links.new(uv.outputs[0], im.inputs[0]), nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]), nt.links.new(im.outputs[0], A_)
    v = next(o for o in mx.outputs if o.type == "RGBA")
    nt.links.new(v, b.inputs["Base Color"])
    if em:
        nt.links.new(v, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = em
    return m


# ============================================================================ skládání světa po skupinách
SVET = {}                                                      # skupina → objekty (podle záběru se schovávají)


def hot(sk, g, bevel=0, seg=1, obr=0, stin=True):
    """Dokončí síť, zkosí hrany, přidá tmavý obrys a zařadí do skupiny."""
    o = g if isinstance(g, bpy.types.Object) else g.done(bevel)
    if bevel and seg > 1:
        o.modifiers["Hrany"].segments = seg
    if obr:
        obrys(o, obr)
    o.visible_shadow = stin
    SVET.setdefault(sk, []).append(o)
    return o


def plocha(jm, w_, h, m, uv=(1, 1)):
    """Obdélník v rovině XZ (líc −Y) se středem v počátku a s UV."""
    me = bpy.data.meshes.new(jm)
    me.from_pydata([(-w_ / 2, 0, -h / 2), (w_ / 2, 0, -h / 2), (w_ / 2, 0, h / 2), (-w_ / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    set_uv(o, [(0, 0), (uv[0], 0), uv, (0, uv[1])])
    return o


def trubka(jm, B, r_, m, uzav=False, dily=2, hran=1):
    """Trubka po bodech."""
    cu = bpy.data.curves.new(jm, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r_, hran, dily
    s = cu.splines.new("POLY")
    s.points.add(len(B) - 1)
    for p, q in zip(s.points, B):
        p.co = (*q, 1)
    s.use_cyclic_u = uzav
    cu.materials.append(m)
    o = bpy.data.objects.new(jm, cu)
    sc.collection.objects.link(o)
    return o


def hadice(g, B, r_, m, seg=6):
    """Zahnutá trubka přímo do sítě stavitele (na krky vodovodů, ouška)."""
    for a, b in zip(B, B[1:]):
        g.cyl(a, b, r_, r_, m, seg)
    for a in B[1:-1]:
        g.ball(a, (r_,) * 3, m, 1)
    return g


def oblouk_b(c, rx, rz, a0, a1, n=8, y=0.):
    """Body oblouku v rovině XZ."""
    return [(c[0] + rx * math.cos(rad(a0 + (a1 - a0) * i / n)), c[1] + y, c[2] + rz * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ============================================================================ 1a místnost
X0, X1, YZ, YP, STR = -4.4, 4.4, 2.6, -5.2, 2.75               # levá a pravá zeď, zadní zeď, konec podlahy vpředu, strop
OK_K, OK_O = (-3.10, -2.14, 1.20, 2.10), (1.00, 4.10, .44, 2.36)      # okna: kuchyň a obývák (x0, x1, z0, z1)
XD = -.36                                                      # rozhraní dlažby a prken


def mistnost():
    g = Obj("Zdi")
    kusy = [(X0, OK_K[0], 0, STR), (OK_K[0], OK_K[1], 0, OK_K[2]), (OK_K[0], OK_K[1], OK_K[3], STR), (OK_K[1], XD, 0, STR)]
    for a, b, c, d in kusy:
        g.box(((a + b) / 2, YZ + .10, (c + d) / 2), (b - a, .20, d - c), KRE)
    for a, b, c, d in [(XD, OK_O[0], 0, STR), (OK_O[0], OK_O[1], 0, OK_O[2]), (OK_O[0], OK_O[1], OK_O[3], STR), (OK_O[1], X1, 0, STR)]:
        g.box(((a + b) / 2, YZ + .10, (c + d) / 2), (b - a, .20, d - c), SAL)
    g.box((X0 - .1, (YZ + YP) / 2, STR / 2), (.2, YZ - YP + .4, STR), KRE).box((X1 + .1, (YZ + YP) / 2, STR / 2), (.2, YZ - YP + .4, STR), SAL)
    g.box((0, (YZ + YP) / 2, STR + .05), (X1 - X0 + .4, YZ - YP + .4, .1), BIL)
    for i in range(5):                                         # trámy na stropě
        g.box((X0 + .9 + 1.75 * i, (YZ + YP) / 2, STR - .05), (.11, YZ - YP, .10), DRV)
    hot("mistnost", g)
    g = Obj("Listy")                                           # soklové lišty, lišta s háčky, rozhraní barev
    for a, b in ((X0, XD), (XD, X1)):
        g.box(((a + b) / 2, YZ - .012, .055), (b - a, .024, .11), BIL)
    for x in (X0 + .012, X1 - .012):
        g.box((x, (YZ + YP) / 2, .055), (.024, YZ - YP, .11), BIL)
    g.box((XD, YZ - .02, STR / 2), (.055, .05, STR), DRV)
    hot("mistnost", g, .006)
    # podlaha: dlažba v kuchyni, prkna v obýváku
    g, d = Obj("Dlazba"), .34
    for i in range(12):
        for j in range(24):
            x, y = XD - d * (i + .5), YZ - d * (j + .5)
            g.box((x, y, -.02), (d - .010, d - .010, .04), (KRE2, TER)[(i + j) % 2])
    g.box(((X0 + XD) / 2, (YZ + YP) / 2, -.035), (XD - X0 + .1, YZ - YP + 1, .03), KRE2)
    hot("mistnost", g, .005)
    g, n = Obj("Prkna"), 30
    for i in range(n):
        x, dl = XD + (X1 - XD) * (i + .5) / n, (X1 - XD) / n
        y = YP - rr.random() * 1.6
        while y < YZ:
            l = rr.uniform(1.1, 1.9)
            a, b = max(YP, y), min(YZ, y + l)
            if b - a > .02:
                g.box((x, (a + b) / 2, -.02), (dl - .006, b - a - .006, .04), rr.choice((DR1, DR2, DR3)))
            y += l
    g.box(((X1 + XD) / 2, (YZ + YP) / 2, -.035), (X1 - XD, YZ - YP + 1, .03), DRT).box((XD, (YZ + YP) / 2, .0), (.05, YZ - YP, .012), MOS)
    hot("mistnost", g, .004)


def okno(jm, O_, sl, rad_, pricka):
    """Okenní rám se svislými sloupky a příčkou, parapet, sklo jen jako odlesk."""
    x0, x1, z0, z1 = O_
    g, y = Obj(jm), YZ + .06
    for a, b, c, d in ((x0 - .05, x1 + .05, z0 - .05, z0 + .03), (x0 - .05, x1 + .05, z1 - .03, z1 + .05), (x0 - .05, x0 + .03, z0, z1), (x1 - .03, x1 + .05, z0, z1)):
        g.box(((a + b) / 2, y, (c + d) / 2), (b - a, .10, d - c), BIL)
    for i in range(1, sl):
        g.box((x0 + (x1 - x0) * i / sl, y, (z0 + z1) / 2), (.055, .08, z1 - z0), BIL)
    g.box(((x0 + x1) / 2, y, pricka), (x1 - x0, .08, .045), BIL)
    for i in range(sl):                                        # kličky
        g.box((x0 + (x1 - x0) * (i + (.90 if i % 2 == 0 else .10)) / sl, y - .055, z0 + .45 * (pricka - z0)), (.018, .030, .085), MOS)
    hot("mistnost", g, .008)


# ============================================================================ 1b venku: zasněžená zahrada v osvícené mlze (malovaná, svítí sama)
SMS = V((-.40, -.80, -.44)).normalized()                       # kam letí sluneční paprsky


def venku():
    """Vrstvy stromů a domů, dál víc zalité mlhou."""
    ML = V(srgb("#D3E4F3")[:3])

    def em(jm, hexcol, dal):
        m = mat("v_" + jm, hexcol, 1., 1.)
        c = V(srgb(hexcol)[:3]).lerp(ML, dal)
        b = bsdf(m)
        b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0, 0, 0, 1), (*c, 1), 1.
        m.cycles.emission_sampling = "NONE"
        VEN.append((b.inputs["Emission Color"], c))
        return m
    G = {}

    def st(jm, sv, tm, dal):
        G[jm] = (em(jm + "s", sv, dal), em(jm + "t", tm, dal))
        return G[jm]
    for n_, (y, dal, pocet, vel) in enumerate(((5.6, .06, 5, 3.0), (8.6, .38, 8, 4.2), (13., .68, 12, 6.0))):
        jeh, sni, kme = st(f"jeh{n_}", "#5F9A7E", "#2F6660", dal), st(f"sni{n_}", "#FFFDF6", "#C4D6EC", dal), st(f"kme{n_}", "#8A6A58", "#5C4640", dal)
        g = Obj(f"Stromy{n_}")
        for i in range(pocet):
            x, v, yy = -5.5 + 12.5 * (i + .5) / pocet + rr.uniform(-.5, .5), vel * rr.uniform(.75, 1.15), y + rr.uniform(-.5, .6)
            z = -1.3
            g.cyl((x, yy, z), (x, yy, z + v * .25), .05 * v, .035 * v, kme[1], 5)
            for p in range(5):
                z0, r0, a0 = z + v * (.12 + .165 * p), v * (.27 - .046 * p) * rr.uniform(.9, 1.1), rr.uniform(0, 3)
                z1, N = z0 + v * .30, 9
                O2 = [V((x + r0 * rr.uniform(.82, 1.1) * math.cos(a0 + 2 * math.pi * j / N), yy + r0 * rr.uniform(.82, 1.1) * math.sin(a0 + 2 * math.pi * j / N), z0 - v * .025 * (j % 2))) for j in range(N)]
                S_, top = [q.lerp(V((x, yy, z1)), .42) for q in O2], V((x, yy, z1))
                for j in range(N):
                    j2 = (j + 1) % N
                    q = 0 if (O2[j] - V((x, yy, 0))).normalized().dot(-SMS) > -.15 else 1
                    g.poly([O2[j], O2[j2], S_[j2], S_[j]], jeh[q]), g.poly([S_[j], S_[j2], top], sni[q])
        o = hot("venku", g, stin=False)
    g = Obj("Domky")                                           # chalupy se sněhem na střeše, komíny a svítící okna
    zd, st_, sn, ok = st("dzd", "#E9C9A4", "#C79E86", .52), st("dst", "#C4705C", "#9A5650", .52), st("dsn", "#FFFFFF", "#D2E0F2", .40), em("dok", "#FFC766", .12)
    for x, y, w_, h, r_ in ((-3.5, 10.2, 2.6, 1.7, 0), (1.3, 9.6, 2.9, 1.9, 1), (4.9, 10.6, 2.5, 1.6, 0)):
        z = -1.3
        g.box((x, y, z + h / 2), (w_, 2., h), zd[r_])
        for sg in (-1, 1):
            g.poly([(x - w_ / 2 - .2, y - 1.15 * sg, z + h - .05), (x + w_ / 2 + .2, y - 1.15 * sg, z + h - .05), (x + w_ / 2 + .2, y, z + h + 1.05), (x - w_ / 2 - .2, y, z + h + 1.05)], sn[0 if sg > 0 else 1])
        g.box((x + w_ * .28, y, z + h + 1.0), (.28, .28, .7), st_[0]).box((x + w_ * .28, y, z + h + 1.38), (.36, .36, .09), sn[0])
        for i in range(3):
            g.box((x - w_ * .3 + w_ * .3 * i, y - 1.01, z + h * .55), (.34, .04, .46), ok).box((x - w_ * .3 + w_ * .3 * i, y - 1.04, z + h * .55), (.03, .03, .46), sn[1])
    hot("venku", g, stin=False)
    g = Obj("Zem_venku")                                       # závěje
    zs = (em("zem1", "#FDFCF8", .05), em("zem2", "#DCE8F6", .10))
    P_ = [[V((-9 + 1.5 * i, 3.4 + 1.3 * j, -1.25 + .22 * math.sin(i * 1.3 + j) + .14 * math.sin(i * .7 - j * 1.9) + .03 * j)) for i in range(15)] for j in range(9)]
    for j in range(8):
        for i in range(14):
            a, b, c, d = P_[j][i], P_[j][i + 1], P_[j + 1][i + 1], P_[j + 1][i]
            for t_ in ((a, b, c), (a, c, d)):
                g.poly(t_, zs[0] if (t_[1] - t_[0]).cross(t_[2] - t_[0]).normalized().x > -.05 else zs[1])
    g.box((1.2, 4.7, -.75), (8., .05, .06), G["kme0"][0]).box((1.2, 4.7, -.42), (8., .05, .06), G["kme0"][0])      # plot
    for i in range(27):
        g.box((-2.7 + .30 * i, 4.68, -.70), (.12, .035, .95), G["kme0"][i % 2]).box((-2.7 + .30 * i, 4.68, -.20), (.14, .06, .07), G["sni0"][0])
    hot("venku", g, stin=False)
    m = bpy.data.materials.new("nebe")                         # nebe: teplá záře u obzoru, slunce rozpuštěné v mlze
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, e, cr, tc, sp, mr = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "Emission", "ValToRGB", "TexCoord", "SeparateXYZ", "MapRange"))
    mr.inputs[1].default_value, mr.inputs[2].default_value = -1.5, 9.
    for p, c in zip((0, 1), ("#FFF0DA", "#7DB5E8")):
        cr.color_ramp.elements[p].color = srgb(c)
        VEN.append((cr.color_ramp.elements[p], V(srgb(c)[:3])))
    nt.links.new(tc.outputs["Object"], sp.inputs[0]), nt.links.new(sp.outputs[2], mr.inputs[0]), nt.links.new(mr.outputs[0], cr.inputs[0]), nt.links.new(cr.outputs[0], e.inputs[0]), nt.links.new(e.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    o = hot("venku", Obj("Nebe").poly([(-22, 19, -3), (24, 19, -3), (24, 19, 13), (-22, 19, 13)], m), stin=False)
    for o in SVET["venku"]:
        o.visible_diffuse = o.visible_glossy = False


VEN = []                                                       # barvy venku (kvůli podvečernímu zezlátnutí)


# ============================================================================ 1c kuchyň
YK = 1.985                                                     # čelo linky
DES = .90                                                      # výška pracovní desky


def skrinka(g, x0, x1, styl):
    """Spodní skříňka s kazetovými dvířky nebo zásuvkami a kulatými knoflíky."""
    w_ = x1 - x0
    g.box(((x0 + x1) / 2, (YK + YZ) / 2 + .01, .48), (w_ - .004, YZ - YK - .02, .76), MAT2).box(((x0 + x1) / 2, YK + .10, .05), (w_, .10, .10), TMV)

    def celo(xa, xb, za, zb, kn):
        g.box(((xa + xb) / 2, YK - .004, (za + zb) / 2), (xb - xa - .012, .026, zb - za - .012), MAT)
        ok = .045
        if zb - za > .2:                                       # rámeček kazety
            a, b, c, d = xa + .006, xb - .006, za + .006, zb - .006
            for q in ((a, a + ok, c, d), (b - ok, b, c, d), (a + ok, b - ok, c, c + ok), (a + ok, b - ok, d - ok, d)):
                g.box(((q[0] + q[1]) / 2, YK - .021, (q[2] + q[3]) / 2), (q[1] - q[0], .012, q[3] - q[2]), MAT3)
        for x, z in kn:
            g.cyl((x, YK - .016, z), (x, YK - .034, z), .007, .010, MOS, 8).ball((x, YK - .046, z), (.019, .013, .019), MOS, 1)
    if styl == "suplik":
        for za, zb in ((.115, .40), (.40, .65), (.65, .85)):
            celo(x0, x1, za, zb, [((x0 + x1) / 2, (za + zb) / 2)])
    else:
        n = 2 if w_ > .5 else 1
        for i in range(n):
            a, b = x0 + w_ * i / n, x0 + w_ * (i + 1) / n
            celo(a, b, .115, .66, [(b - .075 if i == 0 and n == 2 else a + .075, .585)])
            celo(a, b, .66, .85, [((a + b) / 2, .755)])


def kuchyn():
    g = Obj("Linka")
    for a, b, s in ((-3.62, -3.05, "suplik"), (-3.05, -2.19, "dvere"), (-2.19, -1.66, "suplik"), (-1.02, -.44, "dvere")):
        skrinka(g, a, b, s)
    g.box((-.432, (YK + YZ) / 2, .45), (.02, YZ - YK, .90), MAT2)
    hot("kuchyn", g, .006)
    g = Obj("Deska")
    for a, b in ((-3.64, -2.90), (-2.34, -1.655), (-1.025, -.41)):
        g.box(((a + b) / 2, (YK + YZ) / 2 - .02, .88), (b - a, YZ - YK + .04, .04), DRS)
    g.box((-2.62, YZ - .055, .88), (.58, .11, .04), DRS)
    hot("kuchyn", g, .008, 2)
    # dřez s přední stěnou a vysokou baterií
    g = Obj("Drez")
    x, w_ = -2.62, .56
    for c, s in (((x, YK + .000, .78), (w_, .05, .245)), ((x, YZ - .13, .80), (w_, .05, .205)), ((x - w_ / 2 + .025, 2.25, .80), (.05, .52, .205)), ((x + w_ / 2 - .025, 2.25, .80), (.05, .52, .205)), ((x, 2.25, .70), (w_, .55, .03))):
        g.box(c, s, KERAM)
    g.cyl((x, 2.24, .714), (x, 2.24, .722), .035, .035, OCL, 10)
    hot("kuchyn", g, .012, 2)
    g = Obj("Baterie").cyl((x, YZ - .07, .90), (x, YZ - .07, .955), .030, .022, CHR, 10)
    hadice(g, [(x, YZ - .07, .95), (x, YZ - .07, 1.19), *[(x, YZ - .07 - .085 + .085 * math.cos(rad(a)), 1.19 + .085 * math.sin(rad(a))) for a in (30, 60, 90, 120, 150, 180)], (x, YZ - .24, 1.14)], .013, CHR, 8)
    for sg, m in ((-1, CER), (1, PET)):
        g.cyl((x + sg * .025, YZ - .07, .975), (x + sg * .085, YZ - .085, .995), .009, .007, CHR, 6).ball((x + sg * .09, YZ - .087, .997), (.014,) * 3, m, 1)
    hot("kuchyn", g)
    # obklad
    g, d = Obj("Obklad"), .0985
    for i in range(33):
        for j in range(6):
            X_, z = -3.60 + d * (i + .5), .905 + d * (j + .5)
            if X_ > -.40 or (OK_K[0] - .10 < X_ < OK_K[1] + .10 and z > OK_K[2] - .10):
                continue
            q = rr.random()
            g.box((X_, YZ - .006, z), (d - .007, .014, d - .007), BIL if q > .22 else MAT3 if q > .09 else ZLU)
    for a, b, c, e in ((-3.62, OK_K[0] - .10, .905, .905 + 6 * d), (OK_K[1] + .10, -.40, .905, .905 + 6 * d), (OK_K[0] - .10, OK_K[1] + .10, .905, OK_K[2] - .09)):      # spárovačka
        g.box(((a + b) / 2, YZ - .001, (c + e) / 2), (b - a, .006, e - c), KRE2)
    hot("kuchyn", g, .004)
    # sporák
    x, w_ = -1.34, .62
    g = Obj("Sporak").box((x, 2.285, .485), (w_, .60, .77), ZLU).box((x, 2.30, .05), (w_ - .06, .52, .10), TMV).box((x, 2.275, .885), (w_ + .006, .635, .03), KERAM)
    g.box((x, 1.965, .80), (w_ - .01, .05, .115), KERAM)       # pruh s knoflíky
    for i in range(5):
        X_ = x - .235 + .1175 * i
        g.cyl((X_, 1.942, .80), (X_, 1.915, .80), .026, .021, CRN if i != 2 else CER, 10).box((X_, 1.912, .812), (.006, .008, .022), BIL)
    g.box((x, 1.970, .505), (w_ - .05, .035, .42), ZLU).box((x, 1.950, .49), (.37, .012, .20), CHR).box((x, 1.944, .49), (.33, .012, .16), SKC)
    for sg in (-1, 1):
        g.cyl((x + sg * .20, 1.955, .668), (x + sg * .20, 1.915, .668), .008, .008, CHR, 6)
    g.cyl((x - .235, 1.913, .668), (x + .235, 1.913, .668), .012, .012, CHR, 8)
    g.box((x, 1.972, .20), (w_ - .05, .03, .15), ZLU).cyl((x - .09, 1.945, .235), (x + .09, 1.945, .235), .008, .008, CHR, 6)
    g.box((x, 2.575, .985), (w_, .04, .17), ZLU).cyl((x, 2.553, .985), (x, 2.548, .985), .055, .055, KERAM, 14).box((x, 2.546, 1.003), (.007, .006, .038), CRN).box((x + .014, 2.546, .985), (.030, .006, .007), CRN)
    hot("kuchyn", g, .010, 2)
    g = Obj("Horaky")
    for X_, Y_, r_ in ((x - .155, 2.12, .085), (x + .155, 2.12, .070), (x - .155, 2.41, .070), (x + .155, 2.41, .085)):
        rot(g, [(r_ * 1.12, .900), (r_ * 1.12, .906), (r_ * .98, .908), (r_ * .60, .904), (r_ * .52, .916), (0, .916)], [CRN, CRN, OCL, CRN, CRN], 14, (X_, Y_, 0))
        for a in range(4):
            g.box((X_ + .78 * r_ * math.cos(rad(45 + 90 * a)), Y_ + .78 * r_ * math.sin(rad(45 + 90 * a)), .920), (r_ * .75, .009, .010), CRN, rz=45 + 90 * a)
    hot("kuchyn", g)
    # digestoř
    g = Obj("Digestor")
    A_ = [(-.33, 2.08), (.33, 2.08), (.33, 2.6), (-.33, 2.6)]
    B_ = [(-.14, 2.32), (.14, 2.32), (.14, 2.6), (-.14, 2.6)]
    g.box((x, 2.34, 1.66), (.68, .54, .07), KERAM).box((x, 2.068, 1.66), (.68, .012, .022), MOS)
    for i in range(4):
        j = (i + 1) % 4
        g.poly([(x + A_[i][0], A_[i][1], 1.695), (x + A_[j][0], A_[j][1], 1.695), (x + B_[j][0], B_[j][1], 2.08), (x + B_[i][0], B_[i][1], 2.08)], MAT)
    g.box((x, 2.46, 2.41), (.28, .28, .68), MAT).box((x, 2.455, 2.10), (.31, .31, .045), MOS)
    hot("kuchyn", g, .008)
    # tyč s náčiním vedle digestoře (nad deskou vlevo od sporáku)
    g = Obj("Nacini").cyl((-2.06, 2.555, 1.555), (-1.70, 2.555, 1.555), .007, .007, MOS, 6)
    for i, X_ in enumerate((-2.02, -1.93, -1.84, -1.75)):
        g.cyl((X_, 2.545, 1.55), (X_, 2.545, 1.36), .006, .006, (DRV, OCL, DRV, OCL)[i], 6)
        if i == 0:
            g.box((X_, 2.545, 1.32), (.055, .010, .09), DRT)
        elif i == 1:
            g.ball((X_, 2.525, 1.335), (.036, .030, .026), OCL, 1)
        elif i == 2:
            g.ball((X_, 2.540, 1.325), (.026, .012, .040), DRT, 1)
        else:
            for a in range(5):
                g.cyl((X_, 2.545, 1.37), (X_ - .028 + .014 * a, 2.535, 1.30), .002, .002, OCL, 4)
    hot("kuchyn", g)
    # otevřené police vpravo od digestoře: hrnky, talíře, dózy
    g = Obj("Police")
    for z in (1.60, 1.98):
        g.box((-.69, 2.50, z), (.56, .20, .028), DRS)
        for sg in (-1, 1):
            g.box((-.69 + sg * .22, 2.50, z - .035), (.018, .17, .045), MOS)
    hot("kuchyn", g, .006)
    g = Obj("Nadobi")
    for i, (X_, m) in enumerate(((-.90, CER), (-.79, ZLU), (-.68, MAT2))):      # hrnky
        rot(g, [(0, 0), (.036, 0), (.042, .012), (.042, .085), (.035, .085), (.034, .02), (0, .02)], m, 12, (X_, 2.48, 1.614))
        hadice(g, [(X_ + .040, 2.48, 1.685), (X_ + .064, 2.48, 1.675), (X_ + .064, 2.48, 1.645), (X_ + .040, 2.48, 1.632)], .006, m, 5)
    for i in range(5):                                         # stoh talířů
        rot(g, [(0, 0), (.05, 0), (.082, .014), (.082, .018), (.05, .006), (0, .006)], KERAM if i % 2 else MAT3, 14, (-.52, 2.49, 1.614 + .012 * i))
    for i, (X_, m, h) in enumerate(((-.90, DRS, .15), (-.78, ZLU, .12), (-.67, TER, .10))):      # dózy na mouku, cukr, čaj
        g.cyl((X_, 2.49, 1.994), (X_, 2.49, 1.994 + h), .052, .052, KERAM, 14).cyl((X_, 2.49, 1.994 + h), (X_, 2.49, 1.994 + h + .02), .055, .053, m, 14).ball((X_, 2.49, 1.994 + h + .030), (.013,) * 3, m, 1).box((X_, 2.436, 1.994 + h * .5), (.055, .006, .035), m)
    hot("kuchyn", g, .003)
    # toustovač, prkénka, vařečky, konvička, chlebník
    g = Obj("Toustovac").box((-3.36, 2.34, 1.00), (.27, .17, .17), CER)
    hot("kuchyn", g, .035, 3)
    g = Obj("Toustovac2").box((-3.36, 2.34, .912), (.25, .16, .025), CHR).box((-3.36, 2.34, 1.086), (.20, .10, .012), CHR).cyl((-3.215, 2.34, 1.02), (-3.205, 2.34, 1.02), .030, .030, CHR, 10).box((-3.205, 2.34, 1.045), (.022, .030, .012), CRN)
    for y in (2.315, 2.365):
        g.box((-3.36, y, 1.115), (.13, .020, .09), DRS).box((-3.36, y, 1.120), (.14, .016, .092), DRT)
    hot("kuchyn", g, .006)
    g = Obj("Prkenka").box((-2.02, 2.555, 1.03), (.21, .020, .25), DRT, rx=-9).box((-1.93, 2.525, .985), (.17, .018, .17), DRS, rx=-11)
    rot(g, [(0, 0), (.052, 0), (.060, .05), (.050, .13), (.044, .13), (.046, .04), (0, .04)], MAT2, 12, (-1.77, 2.45, DES))
    for i, a in enumerate((-16, -4, 9, 19)):
        d = Ry(a) @ Rx(-6 + 5 * i) @ V((0, 0, 1))
        g.cyl(V((-1.77, 2.45, .95)), V((-1.77, 2.45, .95)) + d * .20, .006, .006, DRS, 6).ball(V((-1.77, 2.45, .95)) + d * .215, (.021, .010, .031), (DRS, DRT)[i % 2], 1)
    hot("kuchyn", g, .005)
    g = rot(Obj("Konvice"), [(0, 0), (.095, 0), (.105, .02), (.098, .08), (.062, .125), (.030, .135), (0, .135)], CER, 16, (-1.185, 2.41, .922))
    g.ball((-1.185, 2.41, 1.072), (.015,) * 3, CRN, 1).cyl((-1.27, 2.36, .975), (-1.335, 2.325, 1.045), .020, .010, CER, 8)
    hadice(g, [(-1.105, 2.455, 1.03), (-1.075, 2.475, 1.11), (-1.185, 2.41, 1.175), (-1.295, 2.345, 1.11), (-1.262, 2.363, 1.03)], .008, CRN, 6)
    hot("konvice", g)
    # lednice: oblá, korálová, s magnety a kresbami
    x, y, h = -4.01, 2.24, 1.62
    hot("kuchyn", Obj("Lednice").box((x, y, .07 + h / 2), (.70, .64, h), CER), .075, 4)
    g = Obj("Lednice2").box((x, 1.915, 1.205), (.66, .02, .012), CER2).box((x + .24, 1.900, 1.36), (.028, .030, .20), CHR).box((x + .24, 1.900, .92), (.028, .030, .34), CHR).box((x - .20, 1.915, 1.555), (.15, .012, .030), CHR)
    for sx in (-.27, .27):
        g.cyl((x + sx, 2.02, 0), (x + sx, 2.02, .09), .025, .03, CRN, 8)
    hot("kuchyn", g, .008)
    for s, dx, z, w_, a in (("kresba_rodina", -.10, .86, .30, 3), ("kresba_rizek", -.04, .50, .22, -5), ("foto_rodina", -.13, 1.40, .15, -3)):
        q = bpy.data.images.load(f"{TEX}/{s}.png", check_existing=True)
        o = hot("kuchyn", plocha("Lk_" + s, w_, w_ * q.size[1] / q.size[0], obr_mat("lk_" + s, s + ".png")))
        o.matrix_world = T(x + dx, 1.9125, z) @ R4(0, 0, a)
        g = Obj("Magnet")
        for sg in (-1, 1):
            g.ball((x + dx + sg * w_ * .40, 1.905, z + w_ * .5 * q.size[1] / q.size[0] - .012), (.011, .008, .011), (ZLU, MAT2, PET)[int(z * 10) % 3], 1)
        hot("kuchyn", g)
    g = Obj("Na_lednici")                                      # koš a krabice nahoře
    rot(g, [(0, 0), (.12, 0), (.15, .12), (.135, .12), (.11, .02), (0, .02)], SISAL, 12, (x - .16, 2.40, 1.69))
    for i in range(5):
        g.ball((x - .16 + .06 * math.cos(i * 1.3), 2.40 + .06 * math.sin(i * 1.3), 1.80), (.045,) * 3, (TER, ZLU, Z2)[i % 3], 1)
    hot("lednice_nahore", g, .003)
    # skříňka nad lednicí ne; nad oknem krátká závěska
    n, W_ = 46, OK_K[1] - OK_K[0] + .24
    P_ = [(OK_K[0] - .12 + W_ * i / n, YZ - .07 + .022 * math.sin(i * 1.55), zz) for zz in (2.19, 1.93) for i in range(n + 1)]
    me = bpy.data.meshes.new("Zaveska")
    me.from_pydata(P_, [], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)])
    me.materials.append(obr_mat("karo", "karo.png", .9, .18))
    o = bpy.data.objects.new("Zaveska", me)
    sc.collection.objects.link(o)
    set_uv(o, [(5 * i / n, v) for v in (1.2, 0) for i in range(n + 1)])
    hot("kuchyn", o)
    hot("kuchyn", Obj("Tycka").cyl((OK_K[0] - .16, YZ - .07, 2.20), (OK_K[1] + .16, YZ - .07, 2.20), .009, .009, MOS, 6).ball((OK_K[0] - .17, YZ - .07, 2.20), (.018,) * 3, MOS, 1).ball((OK_K[1] + .17, YZ - .07, 2.20), (.018,) * 3, MOS, 1))
    hot("kuchyn", Obj("Parapet_k").box(((OK_K[0] + OK_K[1]) / 2, YZ - .045, OK_K[2] - .03), (OK_K[1] - OK_K[0] + .16, .17, .03), DRS), .008)
    # utěrka na madle trouby
    o = plocha("Uterka", .17, .27, obr_mat("karo", "karo.png", .9, .18), (1.3, 2.1))
    o.matrix_world = T(-1.44, 1.896, .545) @ R4(0, -3)
    hot("kuchyn", o)


# ============================================================================ kytky
def list_(o, p0, smer, delka, sirka, m1, m2, prof=(.55, 1, .8, .35), pad=.5, prehyb=.35):
    """List: žebro klesá vlastní vahou, půlky jsou zvednuté do V. prof = šířky podél žebra."""
    d = V(smer).normalized()
    s = d.cross(V((0, 0, 1)))
    s = s.normalized() if s.length > .05 else V((1, 0, 0))
    up = s.cross(d)
    n_ = len(prof) + 1
    zebro = [V(p0) + d * delka * i_ / n_ + V((0, 0, -pad * delka * (i_ / n_) ** 2)) for i_ in range(n_ + 1)]
    for sg, mm in ((-1, m1), (1, m2)):
        kr = [zebro[0]] + [zebro[i_ + 1] + (s * sg + up * prehyb) * sirka / 2 * w_ for i_, w_ in enumerate(prof)] + [zebro[-1]]
        for i_ in range(n_):
            pts = [zebro[i_], zebro[i_ + 1], kr[i_ + 1], kr[i_]]
            pts = [q for j_, q in enumerate(pts) if all((q - e).length > 1e-5 for e in pts[:j_])]
            if len(pts) > 2:
                o.poly(pts, mm)
    return zebro[-1]


SRDCE, MEC, MONST, LYRA = (.85, 1, .7), (.8, 1, .95, .7), (.75, 1, .5, .95, .45, .7, .25), (.55, .62, .95, 1, .7)


def kvetinac(o, c, r_, v, m, styl="terakota", m2=None):
    """Květináč; vrací střed hlíny."""
    c = V(c)
    if styl == "terakota":
        rot(o, [(0, 0), (r_ * .66, 0), (r_ * .90, v * .76), (r_ * 1.06, v * .76), (r_ * 1.08, v), (r_ * .95, v), (r_ * .93, v * .92), (0, v * .92)], [m] * 6 + [HLN], 16, c)
    elif styl == "bricho":
        rot(o, [(0, 0), (r_ * .60, 0), (r_ * .98, v * .28), (r_ * 1.05, v * .55), (r_ * .86, v * .88), (r_ * .90, v), (r_ * .78, v), (r_ * .76, v * .90), (0, v * .90)], [m, m, m2 or m, m, m, m, m, HLN], 14, c)
    else:                                                      # válec s proužkem
        rot(o, [(0, 0), (r_ * .92, 0), (r_ * .96, v * .30), (r_ * .98, v * .55), (r_, v), (r_ * .88, v), (r_ * .86, v * .92), (0, v * .92)], [m, m, m2 or m, m, m, m, HLN], 16, c)
    return c + V((0, 0, v * .92))


def nozicky(o, c, r_, v, m=DRV):
    """Dřevěný stojan pod květináč."""
    c = V(c)
    for i in range(4):
        a = rad(45 + 90 * i)
        o.cyl(c + V((r_ * 1.18 * math.cos(a), r_ * 1.18 * math.sin(a), 0)), c + V((r_ * 1.04 * math.cos(a), r_ * 1.04 * math.sin(a), v * 1.55)), .012, .015, m, 6)
    for i in range(2):
        o.box(c + V((0, 0, v - .012)), (r_ * 2.1, .022, .024), m, rz=45 + 90 * i)


def monstera(o, T0, n=11, vel=1., kam_=(-.15, -.55)):
    for a_ in range(n):
        an_, up = a_ * 2.4, (.36 + .085 * a_) * vel
        d_ = V((math.cos(an_), math.sin(an_) * .8, 0))
        k_ = T0 + d_ * (.13 + .22 * (1 - a_ / n)) * vel + V((0, 0, up))
        st = T0 + (k_ - T0) * .5 + d_ * -.03 + V((0, 0, .05))
        o.cyl(T0 + d_ * .03, st, .012 * vel, .010 * vel, STO, 5).cyl(st, k_, .010 * vel, .007 * vel, STO, 5)
        list_(o, k_, d_ + V((kam_[0], kam_[1], -.30)), (.42 - .010 * a_) * vel, (.37 - .009 * a_) * vel, (Z1, Z3)[a_ % 2], (Z3, Z1, Z2)[a_ % 3], MONST, .25, .15)


def fikus(o, T0, v=1.5, n=19):
    """Fíkus lyrový: tenký kmen, velké lžícovité listy."""
    B_ = [T0, T0 + V((.03, .01, v * .35)), T0 + V((-.02, -.01, v * .7)), T0 + V((.01, 0, v))]
    for a, b, r_ in zip(B_, B_[1:], (.022, .018, .014)):
        o.cyl(a, b, r_, r_ * .8, DRV, 6)
    for a_ in range(n):
        u = .30 + .70 * a_ / (n - 1)
        q, an_ = B_[0].lerp(B_[3], u), a_ * 2.4
        list_(o, q, V((math.cos(an_), math.sin(an_), .55 - .3 * (1 - u))), rr.uniform(.24, .32), rr.uniform(.17, .22), (Z3, Z1)[a_ % 2], (Z1, Z3, Z2)[a_ % 3], LYRA, .35, .25)


def sansevierie(o, T0, r_, v=.62, n=12):
    for a_ in range(n):
        an_, ln = a_ * 2.4, v * (.55 + .45 * ((a_ * 7) % 11) / 11)
        q = V((math.cos(an_), math.sin(an_), 0)) * r_ * (.15 + .06 * a_)
        list_(o, T0 + q, q * 1.6 + V((0, 0, .55)), ln, .085, (Z3, Z5)[a_ % 2], Z4_, MEC, 0, .5)


def zelenec(o, T0, n=20, v=.36):
    """Chlorofytum: úzké převislé dvoubarevné listy."""
    for a_ in range(n):
        an_ = a_ * 2.4
        list_(o, T0, V((math.cos(an_), math.sin(an_), .55 + .06 * a_)), v * rr.uniform(.75, 1.15), .036, Z2, Z4_, (1, 1, .9, .7), .95, .5)


def sukulent(o, T0, r_, m1=Z5, m2=MAT3):
    for p in range(4):
        N = 8 - p
        for i in range(N):
            a = 2 * math.pi * (i + .5 * (p % 2)) / N
            list_(o, T0 + V((0, 0, .004 + .008 * p)), V((math.cos(a), math.sin(a), .25 + .42 * p)), r_ * (1.05 - .20 * p), r_ * .52, m1 if (i + p) % 2 else m2, m2 if p % 2 else m1, (.8, 1), .1, .45)


def kaktus(o, T0, v=.17):
    o.cyl(T0 - V((0, 0, .01)), T0 + V((0, 0, v * .8)), .042, .046, Z3, 9).ball(T0 + V((0, 0, v * .8)), (.046, .046, .038), Z3, 2)
    for sg, z in ((1, .45), (-1, .62)):
        a = T0 + V((0, 0, v * z))
        o.cyl(a, a + V((sg * .062, 0, .008)), .017, .020, Z1, 7).ball(a + V((sg * .064, 0, .010)), (.020,) * 3, Z1, 1).cyl(a + V((sg * .064, 0, .010)), a + V((sg * .066, 0, .065)), .020, .018, Z1, 7).ball(a + V((sg * .066, 0, .066)), (.018,) * 3, Z1, 1)
    for i in range(5):
        o.poly([T0 + V((.018 * math.cos(q) * 1.6, .018 * math.sin(q) * 1.6, v * .8 + .036 + .012 * (j % 2))) for j, q in enumerate((i * 1.257, i * 1.257 + .5, i * 1.257 + 1.0))] + [T0 + V((0, 0, v * .8 + .030))], CER)


def kalatea(o, T0, n=13, v=.34):
    for a_ in range(n):
        an_ = a_ * 2.4
        d_ = V((math.cos(an_), math.sin(an_), 0))
        k_ = T0 + d_ * (.05 + .07 * (1 - a_ / n)) + V((0, 0, v * (.45 + .55 * a_ / n)))
        o.cyl(T0, k_, .005, .004, STO, 4)
        list_(o, k_, d_ + V((0, 0, .25)), .20, .125, (Z3, Z1)[a_ % 2], (Z4_, Z2)[a_ % 2], (.8, 1, .85, .45), .55, .3)


def bylinka(o, T0, v=.13, n=16):
    for a_ in range(n):
        an_ = a_ * 2.4
        d_ = V((math.cos(an_), math.sin(an_), 0))
        k_ = T0 + d_ * .028 + V((0, 0, v * (.3 + .7 * a_ / n)))
        o.cyl(T0 + d_ * .010, k_, .003, .002, STO, 4)
        list_(o, k_, d_ + V((0, 0, .4)), .052, .042, (Z2, Z1)[a_ % 2], Z2, (.9, .8), .4, .3)


def potos(o, T0, r_, n=9, dl=.85, sm_=None):
    """Převislý potos: šlahouny s listy."""
    for a_ in range(n):
        an_ = (a_ * .7 + .3) if sm_ is None else sm_ + (a_ / (n - 1) - .5) * 2.4
        d_ = V((math.cos(an_), math.sin(an_), 0))
        b0, ln = T0 + d_ * r_ * 1.05, .28 + dl * ((a_ * 4) % 9) / 9
        b1 = b0 + d_ * .07 + V((0, 0, -ln))
        o.cyl(T0 + d_ * r_ * .5, b0 + V((0, 0, .02)), .005, .005, STO, 4).cyl(b0 + V((0, 0, .02)), b1, .005, .003, STO, 4)
        for j in range(int(ln / .085) + 1):
            f_ = Rz(70 * (1 if j % 2 else -1)) @ d_
            list_(o, b0.lerp(b1, min(1, j * .085 / ln)), f_ + V((0, 0, -.35)), .115, .095, (Z1, Z3)[j % 2], (Z2, Z4_, Z1)[(a_ + j) % 3], SRDCE, .5)
    for a_ in range(9):
        list_(o, T0, V((math.cos(a_ * .8), math.sin(a_ * .8), .7)), .18, .12, Z1, Z2, SRDCE, .4)


def kytky():
    g = Obj("Monstera")
    monstera(g, kvetinac(g, (3.72, 1.80, 0), .215, .38, TER))
    hot("k_monstera", g)
    g = Obj("Fikus")
    c = V((4.08, 2.24, 0))
    nozicky(g, c, .17, .15), fikus(g, kvetinac(g, c + V((0, 0, .15)), .17, .28, BIL, "valec", ZLU), 1.55)
    hot("k_fikus", g)
    g = Obj("Sansevierie")
    c = V((3.10, 2.02, 0))
    nozicky(g, c, .15, .20), sansevierie(g, kvetinac(g, c + V((0, 0, .20)), .15, .25, MAT, "valec", KRE), .15)
    hot("k_sansevierie", g)
    for i, (x, y, z, m, dl) in enumerate(((2.92, 2.05, 1.98, TER, .95), (-.80, 2.45, 2.36, KRE, .55), (.42, 2.12, 2.10, ZLU, .8))):      # závěsné v makramé
        g = Obj(f"Zaves{i}")
        T0 = kvetinac(g, (x, y, z), .125, .17, m, "bricho", TER2 if m is not TER else ZLU)
        for a in range(4):
            q = V((math.cos(a * 1.571 + .5), math.sin(a * 1.571 + .5), 0)) * .118
            g.cyl(T0 + q - V((0, 0, .05)), (x, y, z + .42), .004, .004, SISAL, 4).cyl(T0 + q - V((0, 0, .05)), (x, y, z - .01), .004, .004, SISAL, 4)
        g.cyl((x, y, z + .41), (x, y, STR), .005, .005, SISAL, 4)
        potos(g, T0, .12, 9, dl)
        hot(f"k_zaves{i}", g)
    # na okenní lavici: zelenec, sukulenty, kalatea, kaktus
    g, z = Obj("Lavice_kytky"), OK_O[2] + .025
    zelenec(g, kvetinac(g, (1.36, 2.47, z), .095, .15, MAT2, "bricho", MAT3)), sukulent(g, kvetinac(g, (1.66, 2.46, z), .060, .075, TER), .075)
    sukulent(g, kvetinac(g, (1.85, 2.48, z), .055, .070, ZLU, "valec", TER), .070, Z2, Z4_), kaktus(g, kvetinac(g, (2.04, 2.46, z), .062, .085, KRE, "valec", TER))
    kalatea(g, kvetinac(g, (2.33, 2.46, z), .100, .15, CER, "bricho", ZLU)), sukulent(g, kvetinac(g, (2.60, 2.45, z), .070, .085, MAT, "bricho", BIL), .085)
    zelenec(g, kvetinac(g, (3.44, 2.46, z), .090, .14, ZLU, "bricho", TER), 18, .32), kalatea(g, kvetinac(g, (3.72, 2.47, z), .090, .14, KRE, "valec", MAT2), 12, .30)
    hot("k_lavice", g)
    g, z = Obj("Bylinky"), OK_K[2] - .015                      # bylinky u dřezu
    for i, (x, m) in enumerate(((-3.02, TER), (-2.80, MAT2), (-2.22, ZLU))):
        bylinka(g, kvetinac(g, (x, 2.525, z), .046, .075, m), .13 + .02 * i)
    hot("k_bylinky", g)


# ============================================================================ 1d obývák
XG, YG_, SED = 1.88, 1.42, .43                                 # gauč: střed, osa a výška sedáku


def gauc():
    """Retro gauč: dřevěný rám, šikmé nožky, hořčicové polštáře; pravá opěrka rozškrábaná."""
    g = Obj("Gauc_ram")
    for sx in (-.84, .84):
        for y in (-.24, .34):
            g.cyl((XG + sx * 1.03, YG_ + y * 1.12, 0), (XG + sx * .97, YG_ + y, .20), .015, .027, DRV, 8)
    g.box((XG, YG_ + .04, .215), (1.90, .74, .055), DRT)
    for sg in (-1, 1):
        g.box((XG + sg * .925, YG_ - .27, .40), (.045, .045, .36), DRV).box((XG + sg * .925, YG_ + .33, .44), (.045, .045, .44), DRV).box((XG + sg * .925, YG_ + .01, .595), (.075, .76, .032), DRT)
    hot("gauc", g, .008, 2)
    g = Obj("Gauc")
    for sg in (-1, 1):
        g.box((XG + sg * .445, YG_ - .01, .335), (.875, .66, .19), HOR).box((XG + sg * .445, YG_ + .32, .645), (.875, .17, .46), HOR, rx=9)
    hot("gauc", g, .045, 3, .006)
    g = Obj("Gauc_knofliky")
    for sg in (-1, 1):
        for i in (-1, 1):
            g.ball((XG + sg * .445 + i * .20, YG_ + .232, .685), (.016, .010, .016), HOR2, 1)
    hot("gauc", g)
    g = Obj("Polstare").box((XG - .70, YG_ + .13, .635), (.33, .11, .33), PET, rz=-14, rx=14)
    hot("polstare", g, .040, 3, .005)
    g = Obj("Polstare2").box((XG + .68, YG_ + .13, .630), (.32, .11, .32), TER, rz=16, rx=14)
    hot("polstare", g, .040, 3, .005)
    g = Obj("Skrabance")                                       # rozškrábaná opěrka: vytrhané nitě a výplň
    for i in range(16):
        y, z = YG_ - .26 + .035 * i, .40 + .13 * math.sin(i * 2.1)
        g.cyl((XG + .885, YG_ - .335, .27 + .019 * i), (XG + .885 + rr.uniform(-.06, .05), YG_ - .375 - rr.uniform(0, .05), .25 + .019 * i + rr.uniform(-.05, .03)), .003, .002, HOR2, 4)
    for i in range(5):
        g.ball((XG + .80 + .018 * i, YG_ - .345, .29 + .035 * i), (.026, .016, .020), BIL, 1)
    hot("gauc", g)
    # vlněná deka přes opěradlo
    n, B_ = 14, [(-.115, .50), (-.105, .70), (-.05, .895), (.03, .925), (.10, .88), (.135, .62)]
    P_ = [(XG - .30 + .46 * i / n, YG_ + .335 + y, z + .008 * math.sin(i * 1.9 + j)) for j, (y, z) in enumerate(B_) for i in range(n + 1)]
    me = bpy.data.meshes.new("Prehoz")
    me.from_pydata(P_, [], [(i + j * (n + 1), i + 1 + j * (n + 1), i + 1 + (j + 1) * (n + 1), i + (j + 1) * (n + 1)) for j in range(len(B_) - 1) for i in range(n)])
    for m in (KRE2, MAT2, CER):
        me.materials.append(m)
    for p in me.polygons:
        p.material_index = (0, 0, 1, 0, 0, 2, 0)[p.index % n % 7]
    o = bpy.data.objects.new("Prehoz", me)
    sc.collection.objects.link(o)
    s = o.modifiers.new("Tl", "SOLIDIFY")
    s.thickness = .014
    hot("polstare", o)


def skrabadlo():
    """Úplně nové kočičí škrabadlo s visačkou NEPOUŽITO."""
    x, y = .60, 1.92
    g = Obj("Skrabadlo").box((x, y, .025), (.50, .46, .05), PET).box((x + .02, y, .80), (.40, .36, .045), PET).box((x - .06, y + .04, 1.34), (.34, .32, .045), PET)
    for dx, dy, z0, z1 in ((-.12, .05, .05, .78), (.13, -.03, .05, .78), (-.08, .05, .82, 1.32)):
        g.cyl((x + dx, y + dy, z0), (x + dx, y + dy, z1), .045, .045, SISAL, 10)
        for i in range(int((z1 - z0) / .045)):
            g.cyl((x + dx, y + dy, z0 + .012 + .045 * i), (x + dx, y + dy, z0 + .030 + .045 * i), .049, .049, SISAL, 10)
    hot("skrabadlo", g, .012, 2)
    g = Obj("Skr_hracka").cyl((x + .15, y - .14, .78), (x + .15, y - .14, .56), .003, .003, SISAL, 4).ball((x + .15, y - .14, .53), (.034,) * 3, CER, 1)
    hot("skrabadlo", g)
    g = Obj("Visacka").box((x + .02, y - .195, .69), (.27, .006, .10), ZLU, ry=-7).cyl((x - .11, y - .19, .80), (x - .09, y - .194, .735), .002, .002, CRN, 4)
    hot("skrabadlo", g, .003)
    o = napis("Visacka_t", "NEPOUŽITO", .044, (x + .02, y - .2, .69), CRN, (90, 7, 0))
    hot("skrabadlo", o)


def obyvak():
    # okenní lavice, garnýž, závěsy
    x0, x1, z0, z1 = OK_O
    g = Obj("Lavice_okno").box(((x0 + x1) / 2, YZ - .13, z0 - .005), (x1 - x0 + .16, .34, .045), DRS)
    for i in range(6):
        X_ = x0 + .02 + (x1 - x0 - .04) * i / 5
        g.box((X_, YZ - .12, z0 / 2 - .015), (.03, .24, z0 - .03), DRS)
    for i in range(5):                                         # police pod oknem: knihy a koše
        a, b = x0 + .05 + (x1 - x0 - .04) * i / 5, x0 + (x1 - x0 - .04) * (i + 1) / 5 - .01
        if i % 2:
            g.box(((a + b) / 2, YZ - .13, .15), (b - a - .08, .22, .26), SISAL)
        else:
            X_ = a + .02
            while X_ < b - .06:
                s, h = rr.uniform(.022, .045), rr.uniform(.22, .32)
                g.box((X_ + s / 2, YZ - .13, h / 2 + .01), (s - .003, .16, h), rr.choice((CER2, PET, ZLU2, MAT2, KRE2, LES_K, TER2)))
                X_ += s
    hot("lavice", g, .006)
    g = Obj("Garnyz").cyl((x0 - .28, YZ - .12, 2.50), (x1 + .24, YZ - .12, 2.50), .017, .017, DRV, 8)
    for X_ in (x0 - .29, x1 + .25):
        g.ball((X_, YZ - .12, 2.50), (.034,) * 3, DRT, 1)
    hot("garnyz", g)
    for jm, a, b in (("L", x0 - .24, x0 + .20), ("P", x1 - .16, x1 + .20)):
        hot("zaves" + jm, zaves("Zaves" + jm, a, b))
    # koberec, konferenční stolek, lampa, komoda s gramofonem, obrazy
    o = plocha("Koberec", 2.5, 1.66, obr_mat("koberec", "koberec.png", .95))
    o.matrix_world = T(XG, .12, .012) @ R4(0, -90)
    hot("koberec", o)
    hot("koberec", Obj("Koberec_l").box((XG, .12, .005), (2.52, 1.68, .010), SISAL))
    g = Obj("Stolek")
    B_ = [(XG + .52 * math.cos(a) * (1 + .10 * math.cos(2 * a)), .38 + .28 * math.sin(a) + .05 * math.cos(2 * a)) for a in (2 * math.pi * i / 22 for i in range(22))]
    for z_, sg in ((.385, 1), (.355, -1)):
        g.poly([(x, y, z_) for x, y in (B_ if sg > 0 else B_[::-1])], DRT)
    for (a, b), (c, d) in zip(B_, B_[1:] + B_[:1]):
        g.poly([(a, b, .355), (c, d, .355), (c, d, .385), (a, b, .385)], DRS)
    for dx, dy in ((-.33, -.13), (.33, -.13), (-.28, .15), (.28, .15)):
        g.cyl((XG + dx * 1.15, .38 + dy * 1.25, .01), (XG + dx, .38 + dy, .356), .010, .017, DRV, 8)
    hot("stolek", g)
    g = Obj("Casopisy").box((XG - .22, .36, .393), (.20, .27, .012), PET, rz=12).box((XG - .21, .37, .404), (.19, .26, .010), CER, rz=-8).box((XG - .21, .37, .4095), (.13, .06, .001), KRE, rz=-8)
    rot(g, [(0, 0), (.055, 0), (.075, .045), (.068, .045), (.05, .008), (0, .008)], MAT2, 14, (XG + .22, .42, .385))
    hot("stolek", g, .002)
    g, x = Obj("Lampa"), .55
    hot("lampa", rot(rot(g, [(0, 0), (.13, 0), (.13, .018), (.018, .028), (.013, 1.30)], MOS, 14, (x - .33, 2.30, 0)), [(.205, 1.27), (.135, 1.58)], KRE, 16, (x - .33, 2.30, 0)))
    g = rot(Obj("Lampa_z"), [(.0, 1.36), (.05, 1.38), (.05, 1.44), (0, 1.47)], TEPLA, 10, (x - .33, 2.30, 0))
    hot("lampa", g)
    g = Obj("Komoda").box((.30, 2.385, .44), (1.10, .40, .44), DRT)
    for sg in (-1, 1):
        for y in (2.24, 2.53):
            g.cyl((.30 + sg * .50, y, 0), (.30 + sg * .46, y, .22), .012, .020, DRV, 7)
    for i in range(3):
        g.box((.30 - .362 + .362 * i, 2.180, .44), (.345, .016, .39), DR1).box((.30 - .362 + .362 * i, 2.168, .60), (.10, .014, .016), MOS)
    hot("komoda", g, .008)
    g = Obj("Gramofon").box((.10, 2.38, .705), (.40, .32, .09), MAT2).cyl((.06, 2.38, .752), (.06, 2.38, .760), .130, .130, CRN, 20).cyl((.06, 2.38, .760), (.06, 2.38, .764), .045, .045, CER, 14).cyl((.25, 2.47, .75), (.25, 2.47, .79), .016, .014, CHR, 8)
    g.cyl((.25, 2.47, .785), (.13, 2.36, .775), .005, .005, CHR, 6)
    for i in range(5):
        g.box((.56 + .012 * i, 2.40, .80), (.008, .27, .27), (CER, ZLU, PET, TER, MAT)[i], ry=-6)
    hot("komoda", g, .006)
    hot("lampy", rot(Obj("Lustr_o"), [(.0, 2.20), (.10, 2.19), (.25, 2.05), (.235, 2.05), (.09, 2.17), (0, 2.18)], ZLU, 18, (-1.55, -.35, 0)).cyl((-1.55, -.35, 2.2), (-1.55, -.35, STR), .005, .005, CRN, 4).ball((-1.55, -.35, 2.08), (.045,) * 3, TEPLA, 2))
    g = Obj("Lustr_p")                                         # proutěný lustr v obýváku
    for i in range(14):
        a = 2 * math.pi * i / 14
        hadice(g, [(1.95 + q * math.cos(a), .2 + q * math.sin(a), z) for q, z in ((.04, 2.52), (.19, 2.40), (.24, 2.26), (.17, 2.12))], .006, SISAL, 4)
    for q, z in ((.19, 2.40), (.24, 2.26), (.17, 2.12)):
        for i in range(14):
            a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
            g.cyl((1.95 + q * math.cos(a), .2 + q * math.sin(a), z), (1.95 + q * math.cos(b), .2 + q * math.sin(b), z), .006, .006, SISAL, 4)
    hot("lampy", g.cyl((1.95, .2, 2.5), (1.95, .2, STR), .005, .005, SISAL, 4))


LES_K = ma("lesni", "#2F6B4A", .85)


def zaves(jm, a, b, z0=.04, z1=2.47, n=36, y=None):
    """Nařasený závěs mezi x = a a b."""
    y = YZ - .12 if y is None else y
    P_ = [(a + (b - a) * i / n + .010 * math.sin(i * 2.3) * (1 - j / 5), y + (.020 + .014 * (1 - j / 5)) * math.sin(i * 1.45 + .15 * j), z0 + (z1 - z0) * j / 5) for j in range(6) for i in range(n + 1)]
    me = bpy.data.meshes.new(jm)
    me.from_pydata(P_, [], [(i + j * (n + 1), i + 1 + j * (n + 1), i + 1 + (j + 1) * (n + 1), i + (j + 1) * (n + 1)) for j in range(5) for i in range(n)])
    me.materials.append(ZAC)
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    return o


def obraz(sk, soubor, x, z, w_, ram=DRT, y=YZ, t=.035, pasp=None):
    """Zarámovaný obrázek na zadní zdi."""
    q = bpy.data.images.load(f"{TEX}/{soubor}.png", check_existing=True)
    h = w_ * q.size[1] / q.size[0]
    o = plocha("Obraz_" + soubor, w_, h, obr_mat("ob_" + soubor, soubor + ".png", .6))
    o.matrix_world = T(x, y - .022, z)
    hot(sk, o)
    g, p = Obj("Ram_" + soubor), t + (pasp or 0)
    if pasp:
        g.box((x, y - .012, z), (w_ + 2 * pasp, .012, h + 2 * pasp), BIL)
    for a, b, c, d in ((-w_ / 2 - p, w_ / 2 + p, h / 2 + p - t, h / 2 + p), (-w_ / 2 - p, w_ / 2 + p, -h / 2 - p, -h / 2 - p + t), (-w_ / 2 - p, -w_ / 2 - p + t, -h / 2 - p, h / 2 + p), (w_ / 2 + p - t, w_ / 2 + p, -h / 2 - p, h / 2 + p)):
        g.box((x + (a + b) / 2, y - .018, z + (c + d) / 2), (b - a, .036, d - c), ram)
    hot(sk, g, .006, 2)


def obrazy():
    obraz("o_portret", "portret", .16, 1.44, .40, MOS, t=.05)
    obraz("o_foto", "foto_rodina", .66, 1.585, .19, BIL, pasp=.03)
    obraz("o_list", "plakat_list", .66, 1.245, .17, DRT, pasp=.025)
    g = Obj("Slunce_hodiny")                                   # hodiny – slunce (za hlavou svítí jako svatozář)
    for i in range(24):
        a, l = 2 * math.pi * i / 24, .235 if i % 2 else .175
        g.cyl((HOX + .085 * math.cos(a), YZ - .020, HOZ + .085 * math.sin(a)), (HOX + l * math.cos(a), YZ - .020, HOZ + l * math.sin(a)), .009, .004, MOS, 5)
        if i % 2:
            g.ball((HOX + l * math.cos(a), YZ - .020, HOZ + l * math.sin(a)), (.014,) * 3, MOS, 1)
    g.cyl((HOX, YZ - .004, HOZ), (HOX, YZ - .036, HOZ), .098, .098, DRT, 24).cyl((HOX, YZ - .034, HOZ), (HOX, YZ - .040, HOZ), .082, .082, KRE, 24)
    for a, l in ((40, .048), (150, .066)):
        g.box((HOX + l / 2 * math.sin(rad(a)), YZ - .043, HOZ + l / 2 * math.cos(rad(a))), (.008, .004, l), CRN, ry=a)
    hot("hodiny", g)


HOX, HOZ = .68, 1.95


# ============================================================================ 1e jídelní stůl
XS, YS, ZS = -1.55, -.35, .74                                  # střed stolu, výška desky


def jidelna():
    g = Obj("Stul").box((XS, YS, ZS - .02), (1.24, .78, .04), DRS).box((XS, YS, ZS - .08), (1.06, .62, .08), DRT)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.cyl((XS + sx * .53, YS + sy * .32, 0), (XS + sx * .48, YS + sy * .27, ZS - .05), .018, .032, DRV, 8)
    hot("stul", g, .012, 2, .005)
    me, n, W_, D_ = bpy.data.meshes.new("Behoun"), 1, .40, .80   # károvaný běhoun s převisem
    B_ = [(-D_ / 2 - .004, ZS - .17), (-D_ / 2 - .004, ZS + .003), (D_ / 2 + .004, ZS + .003), (D_ / 2 + .004, ZS - .17)]
    me.from_pydata([(XS + sx * W_ / 2, YS + y, z) for y, z in B_ for sx in (-1, 1)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)])
    me.materials.append(obr_mat("karo", "karo.png", .9, .18))
    o = bpy.data.objects.new("Behoun", me)
    sc.collection.objects.link(o)
    set_uv(o, [(u, v) for v in (0, .8, 4.4, 5.2) for u in (0, 1.8)])
    hot("stul", o)
    for i, (x, y, yaw) in enumerate(((XS - .82, YS + .02, 90), (XS + .82, YS + .02, -90), (XS, YS + .62, 0))):
        zidle(f"zidle{i}", x, y, yaw)


def zidle(sk, x, y, yaw):
    """Židle s obloukovým opěradlem; sedí se čelem k −Y prostoru židle."""
    g = Obj("Zidle").box((0, 0, .435), (.40, .39, .035), CER2)
    for sx in (-1, 1):
        g.cyl((sx * .195, -.18, 0), (sx * .165, -.155, .42), .011, .018, DRV, 7).cyl((sx * .20, .20, 0), (sx * .165, .165, .42), .011, .018, DRV, 7)
    B_ = [(-.175, .185, .44), *[(.185 * math.cos(rad(a)) * 1.0, .215, .70 + .18 * math.sin(rad(a))) for a in range(180, -1, -20)], (.175, .185, .44)]
    hadice(g, B_, .013, DRV, 7)
    for i in range(4):
        X_ = -.105 + .07 * i
        g.cyl((X_, .180, .45), (X_, .213, .70 + .18 * math.sqrt(max(0, 1 - (X_ / .185) ** 2))), .006, .006, DRV, 5)
    o = hot(sk, g, .010, 2, .004)
    o.matrix_world = T(x, y, 0) @ R4(yaw)


# ============================================================================ 1f tmavá chodba (stín „bestie“)
XC = 30.                                                       # chodba stojí stranou


def chodba():
    TA1, TA2 = ma("tapeta1", "#4F6B7C", .9, tex=(3, .05, .2)), ma("tapeta2", "#5E7C8C", .9, tex=(3, .05, .2))
    g = Obj("Chodba_zed")
    for i in range(20):
        g.box((XC - 1.9 + .2 * i, 1.55, 1.62), (.2, .10, 2.26), TA1 if i % 2 else TA2)
    g.box((XC, 1.52, .26), (4., .10, .50), BIL).box((XC, 1.505, .51), (4., .12, .035), BIL).box((XC, 1.50, .06), (4., .10, .12), BIL)
    for i in range(8):
        g.box((XC - 1.75 + .5 * i, 1.462, .28), (.36, .02, .32), KRE)
    g.box((XC, -.6, -.03), (4., 4.4, .06), DR2).box((XC, -.6, 2.78), (4., 4.4, .06), KRE)
    for i in range(14):
        g.box((XC, -2.7 + .30 * i, .0008), (4., .006, .002), DRT)
    hot("chodba", g, .004)
    g = Obj("Chodba_vesak").box((XC + 1.05, 1.488, 1.72), (.80, .03, .11), DRT)      # věšák, kabáty, šála, botník
    for i in range(4):
        g.cyl((XC + .75 + .2 * i, 1.47, 1.71), (XC + .75 + .2 * i, 1.40, 1.735), .009, .013, MOS, 6)
    for x, m, w_, h in ((XC + .78, PET, .28, .80), (XC + 1.12, CER2, .24, .66)):
        g.box((x, 1.40, 1.66 - h / 2), (w_, .11, h), m).cyl((x - w_ * .52, 1.40, 1.60), (x - w_ * .62, 1.39, 1.10), .045, .038, m, 7).cyl((x + w_ * .52, 1.40, 1.60), (x + w_ * .62, 1.39, 1.10), .045, .038, m, 7)
    g.box((XC + 1.36, 1.41, 1.32), (.09, .05, .72), ZLU)
    g.box((XC + 1.05, 1.32, .20), (.78, .28, .035), DRT).box((XC + .68, 1.32, .10), (.03, .28, .20), DRT).box((XC + 1.42, 1.32, .10), (.03, .28, .20), DRT)
    for i in range(3):                                         # boty
        for sg in (-1, 1):
            g.box((XC + .82 + .23 * i + sg * .040, 1.29, .255), (.062, .20, .07), (CER, CRN, ZLU)[i]).box((XC + .82 + .23 * i + sg * .040, 1.35, .305), (.060, .08, .06), (CER, CRN, ZLU)[i])
    hot("chodba", g, .012, 2)
    obraz("chodba", "foto_rodina", XC - 1.30, 1.52, .30, MOS, 1.50, .035)


# ============================================================================ 5 světlo
HER = bpy.data.collections.new("Herci_svetlo")                 # jen na herce a rekvizity
SL = lampa("Slunce", "SUN", (0, 0, 6), tuple(SMS + V((0, 0, 6))), 3.6, "#FFEBC8", angle=.012)
OBL = lampa("Okno_sv", "AREA", (2.55, 2.50, 1.45), (2.2, -1.5, .6), 70, "#DDEBFF", shape="RECTANGLE", size=2.9, size_y=1.8)
OBK = lampa("Okno_kuch", "AREA", (-2.62, 2.50, 1.65), (-2.3, -1.0, .8), 14, "#DDEBFF", shape="RECTANGLE", size=.9, size_y=.85)
KLIC, LEM = lampa("Klic", "SUN", (0, 0, 0), (0, 1, -1), 1., "#FFF1E0", angle=.6), lampa("Lem", "SUN", (0, 0, 0), (0, -1, -1), 1., "#FFE2B4", angle=.3)
for o_ in (KLIC, LEM):
    o_.light_linking.receiver_collection = o_.light_linking.blocker_collection = HER
BATERKA = lampa("Baterka_sv", "SPOT", (XC, 0, .1), (XC, 1.5, 1.2), 0, "#FFD9A0", spot_size=rad(96), spot_blend=.30, shadow_soft_size=.006)
MESIC = lampa("Mesic", "AREA", (XC - 1.6, -1.6, 2.4), (XC, .6, .4), 0, "#6F9BFF", size=1.2)
W = bpy.data.worlds.new("Svet")
sc.world = W
W.use_nodes = True
WB = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND")
W.light_settings.distance = float(os.environ.get("AOD", 1.4))     # rozptýlené světlo stíní jen blízké věci: pokoj je světlý až do rohů
PAPRSKY = []


def do_svetla(*O_):
    for o in O_:
        if o.name not in HER.objects:
            HER.objects.link(o)


def zare_okna():
    """6 mlha: paprsky slunce z okna = řada měkkých závojů posunutých po směru světla."""
    m = bpy.data.materials.new("paprsek")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, ad, tc, sx, mu = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader", "TexCoord", "SeparateXYZ", "Math"))
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mu.operation = "MULTIPLY"

    def hrana(vyst):                                           # 0 na kraji, 1 uprostřed (UV 0–1)
        a, b, c = (nt.nodes.new("ShaderNodeMath") for _ in range(3))
        a.operation, b.operation, c.operation = "SUBTRACT", "ABSOLUTE", "MULTIPLY_ADD"
        a.inputs[1].default_value, c.inputs[1].default_value, c.inputs[2].default_value, c.use_clamp = .5, -4.2, 2.1, True
        nt.links.new(vyst, a.inputs[0]), nt.links.new(a.outputs[0], b.inputs[0]), nt.links.new(b.outputs[0], c.inputs[0])
        return c.outputs[0]
    nt.links.new(tc.outputs["UV"], sx.inputs[0])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(hrana(sx.outputs[0]), mu.inputs[0]), nt.links.new(hrana(sx.outputs[1]), mu.inputs[1]), nt.links.new(mu.outputs[0], m2.inputs[0]), nt.links.new(oi.outputs["Alpha"], m2.inputs[1]), nt.links.new(m2.outputs[0], em.inputs[1])
    em.inputs[0].default_value = srgb("#FFEBC4")
    PAPRSKY.append(em.inputs[0])
    nt.links.new(tr.outputs[0], ad.inputs[0]), nt.links.new(em.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], out.inputs[0])
    for O_, sl, n, sila in ((OK_O, 4, 7, .026), (OK_K, 2, 4, .036)):
        for s in range(sl):
            a, b = O_[0] + (O_[1] - O_[0]) * s / sl, O_[0] + (O_[1] - O_[0]) * (s + 1) / sl
            for i in range(n):
                d = .55 + .42 * i
                o = plocha(f"Paprsek{s}_{i}", b - a, O_[3] - O_[2], m)
                o.location = V(((a + b) / 2, YZ - .10, (O_[2] + O_[3]) / 2)) + SMS * d
                o.color = (1, 1, 1, sila * (1 - i / n) ** .8)
                o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
                SVET.setdefault("paprsky", []).append(o)


def nalada(u=0., noc=False):
    """u = 0 bílé dopoledne … 1 zlatý podvečer; noc = tmavá chodba s baterkou."""
    sl, ne = smes({"c": srgb("#FFEFD2")}, {"c": srgb("#FFBE74")}, u)["c"], V(srgb("#FFD9A6")[:3])
    SL.data.color, SL.data.energy = sl[:3], 0 if noc else 3.4 + .8 * u
    OBL.data.energy, OBK.data.energy = (0, 0) if noc else (70 + 20 * u, 14)
    OBL.data.color = smes({"c": srgb("#DDEBFF")}, {"c": srgb("#FFE0B8")}, u)["c"][:3]
    for s, c in VEN:
        q = (*c.lerp(V((c.x * ne.x * 1.12, c.y * ne.y * 1.05, c.z * ne.z)), .85 * u), 1)
        if hasattr(s, "default_value"):
            s.default_value = q
        else:
            s.color = q
    PAPRSKY[0].default_value = smes({"c": srgb("#FFEFCF")}, {"c": srgb("#FFC47C")}, u)["c"]
    WB.inputs[0].default_value = srgb("#2B4068") if noc else smes({"c": srgb("#E9EEF4")}, {"c": srgb("#FFE6C8")}, u)["c"]
    WB.inputs[1].default_value = .34 if noc else float(os.environ.get("WS", .62))
    KLIC.data.color, LEM.data.color = (srgb("#BFD2FF")[:3], srgb("#7FA6FF")[:3]) if noc else (smes({"c": srgb("#FFF1E0")}, {"c": srgb("#FFE3C2")}, u)["c"][:3], smes({"c": srgb("#FFEBCB")}, {"c": srgb("#FFC27E")}, u)["c"][:3])
    MESIC.data.energy = 26 if noc else 0


def svetla(klic=1.5, lem=1.2, strana=1, vyska=.42):
    """Měkké světlo od kamery jen na herce (strana 1 = zleva) a protisvětlo za nimi. Volat až po kamera()."""
    q = kam.rotation_euler.to_matrix()
    vp = V((q @ V((1, 0, 0))).xy.to_3d()).normalized()
    do_ = V((-(q @ V((0, 0, 1)))).xy.to_3d()).normalized()
    KLIC.rotation_euler = (do_ + vp * .75 * strana + V((0, 0, -vyska))).to_track_quat("-Z", "Y").to_euler()
    LEM.rotation_euler = (-do_ - vp * .5 * strana + V((0, 0, -.7))).to_track_quat("-Z", "Y").to_euler()
    KLIC.data.energy, LEM.data.energy = klic, lem


# ============================================================================ 7 sněžení za okny a prach ve slunci
class Snezeni:
    def __init__(self, n=950):
        m = mat("vlocka", "#FFFFFF", .8, 1.25)
        m.cycles.emission_sampling = "NONE"
        self.n, self.v, self.B = n, Vlocky(n, m), np.random.default_rng(6).random((n, 5))
        self.o = sc.collection.objects["Vlocky"]
        self.o.name, self.o.visible_glossy = "Snezeni", False
        SVET.setdefault("venku", []).append(self.o)

    def set(self, t, hust=.7):
        B = self.B
        x = (B[:, 0] * 11 - .55 * t + .22 * np.sin(t * .9 + B[:, 3] * 40)) % 11 - 5
        y = 2.98 + 4.6 * B[:, 1] ** 1.3
        z = (B[:, 2] * 5 - t * (.62 + .45 * B[:, 4])) % 5 - 1.2
        r_ = (.012 + .015 * B[:, 4]) * (B[:, 3] < hust)
        self.v.set(np.stack([x, y, z], 1), r_)


class PrachSl:
    """Zrníčka prachu tančící v paprscích."""
    def __init__(self, n=70):
        m = mat("prach_sl", "#FFF3D0", .8, 1.6)
        m.cycles.emission_sampling = "NONE"
        self.v, self.B = Vlocky(n, m), np.random.default_rng(3).random((n, 5))
        o = sc.collection.objects["Vlocky"]
        o.name, o.visible_glossy = "PrachSl", False
        SVET.setdefault("prach", []).append(o)

    def set(self, t):
        B, d = self.B, .4 + 2.8 * self.B[:, 2]
        P_ = np.stack([OK_O[0] + (OK_O[1] - OK_O[0]) * B[:, 0] + SMS.x * d + .12 * np.sin(t * .5 + B[:, 3] * 30), 2.5 + SMS.y * d + .08 * np.sin(t * .4 + B[:, 4] * 30), OK_O[2] + (OK_O[3] - OK_O[2]) * B[:, 1] + SMS.z * d + .07 * np.sin(t * .7 + B[:, 3] * 20)], 1)
        self.v.set(P_, .0028 * (.5 + .5 * np.sin(t * 1.4 + B[:, 4] * 40)).clip(.15))


mistnost(), okno("Okno_k", OK_K, 2, 1, 1.86), okno("Okno_o", OK_O, 4, 2, 1.92), venku(), kuchyn(), kytky(), gauc(), skrabadlo(), obyvak(), obrazy(), jidelna(), chodba(), zare_okna()
SNEZ, PRSL = Snezeni(), PrachSl()
sc.cycles.use_light_tree, sc.cycles.transparent_max_bounces = False, 24
kam.data.clip_end = 60


if __name__ == "__main__":
    A_ = sys.argv[sys.argv.index("--") + 1:]
    POH = {"celek": ((0, -5.0, 1.6), (0, 2.0, 1.15), 62), "kuchyn": ((-1.9, -1.2, 1.45), (-2.0, 2.4, 1.15), 62), "sporak": ((-1.1, -.55, 1.45), (-1.25, 2.4, 1.2), 52), "obyvak": ((1.7, -2.6, 1.35), (1.8, 2.4, 1.10), 60), "kytky": ((3.0, -.9, 1.35), (3.35, 2.4, 1.15), 58),
           "zed": ((.2, -1.2, 1.45), (.35, 2.6, 1.35), 56), "stul": ((-1.55, -2.9, 1.75), (-1.55, .6, .85), 56), "chodba": ((XC, -3.0, 1.2), (XC, 1.5, 1.2), 56)}
    for jm in A_[1].split(","):
        nalada(0, jm == "chodba"), SNEZ.set(3.), PRSL.set(3.)
        if jm == "chodba":
            BATERKA.data.energy = 60
        kamera(*POH[jm])
        svetla()
        r.resolution_x, r.resolution_y, r.resolution_percentage = (1600, 900, 60) if jm == "celek" else (1080, 1920, 45)
        sc.cycles.samples, r.filepath = 8, A_[0].replace(".png", f"_{jm}.png")
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
