"""Zimní ulice pro taxi_scena.py: domy, chodník, silnice, lucerny, stromy, obloha před západem slunce, sněžení a obláčky páry."""
from jadro3d import *          # noqa: F403

random.seed(12)
P_ = 48.0                                                      # délka opakujícího se kusu ulice [m]
OKRAJ, STRED, DALE = -1.35, 1.6, 4.55                          # obrubník u nás, dělicí čára, obrubník naproti
SLUNCE = V((-1, .10, .115)).normalized()                       # kde je slunce
OPAR = "#E3B9AE"


def mlha(m, dosah=70.):
    """Vzdušný opar: s dálkou od kamery barva přechází do barvy obzoru."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    cd, ma, em, mx = (nt.nodes.new("ShaderNode" + n) for n in ("CameraData", "Math", "Emission", "MixShader"))
    e_ = nt.nodes.new("ShaderNodeMath")
    ma.operation, e_.operation = "DIVIDE", "POWER"
    nt.links.new(cd.outputs["View Distance"], ma.inputs[0])
    ma.inputs[1].default_value = dosah
    ma.use_clamp = True
    nt.links.new(ma.outputs[0], e_.inputs[0])
    e_.inputs[1].default_value = 1.35
    em.inputs[0].default_value, em.inputs[1].default_value = srgb(OPAR), .95
    nt.links.new(e_.outputs[0], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def um(name, hexcol, **kw):
    novy = name not in bpy.data.materials
    m = mat(name, hexcol, **kw)
    return mlha(m) if novy else m


SN = [um(f"u_snih{i}", c) for i, c in enumerate(("#F3F5FC", "#E3E9F6", "#D3DCEF"))]
SIL = [um(f"u_silnice{i}", c) for i, c in enumerate(("#9AA8C6", "#8C9ABB", "#A7B4CF"))]
KOL = [um(f"u_kolej{i}", c) for i, c in enumerate(("#65718F", "#5C6785"))]
CHO = [um(f"u_chodnik{i}", c) for i, c in enumerate(("#CBD5EA", "#BECAE3"))]
FAS = [um(f"u_fasada{i}", c) for i, c in enumerate(("#5B6785", "#7D88A6", "#8A6E82", "#4F6E88", "#A58A93", "#6A6590"))]
STR, RAM, DVE, KAM = um("u_strecha", "#3A4260"), um("u_ram", "#D5DCEC"), [um(f"u_dvere{i}", c) for i, c in enumerate(("#6B2F3D", "#2F5560", "#7A5A3E"))], um("u_kamen", "#707C9C")
SVIT, SVIT2, TMA = um("u_okno", "#FFC069", em=1.7), um("u_okno2", "#FFE3A8", em=1.5), um("u_okno_tma", "#2F3A5A", rough=.3)
KOV, LUC, LUC2 = um("u_kov", "#262C3D"), um("u_lucerna", "#FFE0A2", em=9), um("u_lucerna_kraj", "#D9963F", em=1.1)
JEH, JEH2, KMEN = um("u_jehlici", "#2F5B5C"), um("u_jehlici2", "#3B6D68"), um("u_kmen", "#5A4638")
BAREV = [um(f"u_zarovka{i}", c, em=3.5) for i, c in enumerate(("#FF6A4D", "#FFC94F", "#6FD3FF", "#8BE08A", "#FF8FC2"))]
CIHLA = um("u_cihla", "#8C5A52")


def vlna(x, y, a=1.):
    """Drobné nerovnosti, periodické po délce ulice."""
    w = 2 * math.pi / P_
    return a * (.5 * math.sin(w * 11 * x + y * 2.1) + .3 * math.sin(w * 23 * x - y * 3.7 + 1) + .2 * math.sin(w * 37 * x + y * 6 + 2))


def zeme():
    o = Obj("Zeme")
    XS = [P_ * i / 60 for i in range(61)]
    # (y, výška, výška nerovností, materiál pásu začínajícího tímto y)
    R = [(-5.2, .16, .02, SN), (-4.2, .13, .015, CHO), (-3.0, .12, .012, CHO), (-2.0, .13, .03, SN), (-1.62, .26, .09, SN), (-1.34, .04, .02, SIL), (-1.02, .0, .004, KOL), (-.58, .0, .004, SIL), (.58, .0, .004, KOL), (1.02, .0, .006, SIL),
         (2.18, .0, .004, KOL), (2.62, .0, .004, SIL), (3.78, .0, .004, KOL), (4.22, .0, .006, SIL), (4.55, .05, .02, SN), (4.85, .26, .08, SN), (5.3, .12, .02, CHO), (6.6, .15, .02, SN), (9.5, .2, .02, SN)]

    def h(x, j):
        y, z, a, _ = R[j]
        if j == 4:                                             # v závěji je průchod u zastávky a před domem
            for x0 in (0, P_ / 2):
                d = min(abs(x - x0 + .3), abs(x - x0 + .3 - P_), abs(x - x0 + .3 + P_))
                z, a = (z + (.10 - z) * max(0, min(1, (2.6 - d) / .8)), a * (.25 if d < 2.6 else 1))
        return z + vlna(x, y, a) if a else z
    for i in range(60):
        for j in range(len(R) - 1):
            q = [(XS[i], R[j][0], h(XS[i] % P_, j)), (XS[i + 1], R[j][0], h(XS[i + 1] % P_, j)), (XS[i + 1], R[j + 1][0], h(XS[i + 1] % P_, j + 1)), (XS[i], R[j + 1][0], h(XS[i] % P_, j + 1))]
            m = R[j][3]
            o.poly(q[:3], m[(i * 7 + j * 3) % len(m)])
            o.poly([q[0], q[2], q[3]], m[(i * 5 + j * 3 + 1) % len(m)])
    return o


def dum(o, x, w, sg, h, fas, strm=1., stitem=True, dv=0, svitici=.6, d=5.):
    """Dům se štítem nebo okapem do ulice; sg = −1 naše strana, +1 naproti; fasáda míří do silnice."""
    Y = -4.75 if sg < 0 else 6.9
    ven = -sg                                                  # směr z fasády do ulice (v ose y)
    F = lambda dx, vy, z: (x + dx, Y + ven * vy, z)            # vy = kolik vystupuje z fasády
    o.box((x, Y + sg * d / 2, h / 2), (w, d, h), FAS[fas]).box(F(0, .03, .22), (w + .04, .10, .44), KAM)
    hr = w * .52 * strm if stitem else 1.9 * strm
    if stitem:
        for a, b in (((-w / 2, h), (0, h + hr)), ((0, h + hr), (w / 2, h))):
            sx, sz = b[0] - a[0], b[1] - a[1]
            l = math.hypot(sx, sz)
            nx, nz = -sz / l, sx / l
            for th, m, dy0, dy1, ex in ((.10, STR, .45, 0, .28), (.24, SN[0], .50, 0, .22)):
                ofs = 0 if m is STR else .10
                A = (a[0] - sx / l * ex * (a[1] < b[1]), a[1] - sz / l * ex * (a[1] < b[1]))
                B = (b[0] + sx / l * ex * (a[1] > b[1]), b[1] + sz / l * ex * (a[1] > b[1]))
                p = [(A[0] + nx * ofs, A[1] + nz * ofs), (B[0] + nx * ofs, B[1] + nz * ofs), (B[0] + nx * (ofs + th), B[1] + nz * (ofs + th)), (A[0] + nx * (ofs + th), A[1] + nz * (ofs + th))]
                pr, za = [F(q[0], dy0, q[1]) for q in p], [F(q[0], -d, q[1]) for q in p]
                o.poly(pr if sg > 0 else pr[::-1], m)
                for i in range(4):
                    q = [pr[i], za[i], za[(i + 1) % 4], pr[(i + 1) % 4]]
                    o.poly(q if sg > 0 else q[::-1], m)
        q = [F(-w / 2, 0, h), F(w / 2, 0, h), F(0, 0, h + hr)]
        o.poly(q if sg > 0 else q[::-1], FAS[fas])
        o.box(F(0, .02, h + hr * .36), (.62, .06, .80), RAM).box(F(0, .05, h + hr * .36), (.48, .04, .66), SVIT if random.random() < svitici else TMA).box(F(0, .09, h + hr * .36 - .43), (.72, .16, .07), SN[0])
    else:
        for th, m, z0, ex in ((.10, STR, 0, .35), (.24, SN[0], .10, .30)):
            p = [(ex, h - ex * hr / (d / 2) + z0), (-d / 2, h + hr + z0), (-d / 2, h + hr + z0 + th), (ex, h - ex * hr / (d / 2) + z0 + th)]
            L_, R_ = [F(-w / 2 - .1, q[0], q[1]) for q in p], [F(w / 2 + .1, q[0], q[1]) for q in p]
            for i in range(4):
                q = [L_[i], R_[i], R_[(i + 1) % 4], L_[(i + 1) % 4]]
                o.poly(q if sg > 0 else q[::-1], m)
            o.poly(L_, m).poly(R_[::-1], m)
        n = max(3, int(w / .5))
        for i in range(n):                                     # rampouchy
            xx, l = -w / 2 + w * (i + .5) / n + random.uniform(-.1, .1), random.uniform(.12, .4)
            o.cyl(F(xx, .34, h - .12 - l), F(xx, .34, h - .10), .002, .028, SN[1], 4)
    o.box((x + w * .26, Y + sg * d * .45, h + hr * .9), (.5, .5, 1.3), CIHLA).box((x + w * .26, Y + sg * d * .45, h + hr * .9 + .70), (.6, .6, .16), SN[0])
    n = max(2, int(w / 1.75))
    for pat in range(max(1, int(h / 2.6))):
        for i in range(n):
            dx, z = -w / 2 + w * (i + .5) / n, 1.62 + pat * 2.5
            if pat == 0 and i == dv:
                o.box(F(dx, .05, 1.16), (1.06, .12, 2.16), RAM).box(F(dx, .10, 1.12), (.86, .08, 2.0), DVE[(fas + i) % 3]).box(F(dx, .15, 1.62), (.42, .03, .5), SVIT2)
                o.ball(F(dx + .30, .17, 1.08), (.035,) * 3, LUC, 1).box(F(dx, .32, 2.38), (1.4, .62, .07), STR).box(F(dx, .33, 2.45), (1.42, .66, .10), SN[0]).box(F(dx, .40, .20), (1.3, .7, .16), KAM)
                for a in range(12):                            # věnec
                    q = 2 * math.pi * a / 12
                    o.ball(F(dx + .17 * math.sin(q), .17, 1.62 + .17 * math.cos(q)), (.055,) * 3, BAREV[a % 5] if a % 4 == 0 else JEH2, 1)
                continue
            sv = random.random() < svitici
            o.box(F(dx, .03, z), (.98, .08, 1.22), RAM).box(F(dx, .065, z), (.82, .05, 1.06), (SVIT if random.random() < .6 else SVIT2) if sv else TMA)
            o.box(F(dx, .10, z), (.05, .03, 1.06), RAM).box(F(dx, .10, z + .16), (.82, .03, .05), RAM).box(F(dx, .13, z - .66), (1.10, .24, .09), SN[0])
            if sv and random.random() < .5:                    # svítící řetěz v okně
                for a in range(6):
                    o.ball(F(dx - .36 + a * .145, .12, z + .44 - .07 * math.sin(math.pi * a / 5)), (.03,) * 3, BAREV[a % 5], 1)


def smrk(o, x, y, v, zdoba=False):
    o.cyl((x, y, 0), (x, y, v * .2), .09 * v / 2, .07 * v / 2, KMEN, 6)
    for i in range(4):
        z0, z1, r0 = v * (.14 + .19 * i), v * (.14 + .19 * i + .33), v * (.30 - .062 * i)
        o.cyl((x, y, z0), (x, y, z1), r0, .02 * v, (JEH, JEH2)[i % 2], 8).cyl((x, y, z0 + (z1 - z0) * .42), (x, y, z1 + .02), r0 * .62, .012 * v, SN[i % 2], 8)
        if zdoba:
            for a in range(7):
                q = 2 * math.pi * (a + .5 * (i % 2)) / 7
                o.ball((x + r0 * .93 * math.cos(q), y + r0 * .93 * math.sin(q), z0 + .03), (.05,) * 3, BAREV[(a + i) % 5], 1)
    if zdoba:
        o.ball((x, y, v * 1.05), (.13, .13, .13), LUC, 1)


def lucerna(o, x, y, sg):
    o.cyl((x, y, 0), (x, y, .5), .11, .08, KOV, 8).cyl((x, y, .5), (x, y, 3.1), .045, .036, KOV, 8).cyl((x, y, 3.05), (x, y - sg * .42, 3.32), .026, .022, KOV, 6)
    q = (x, y - sg * .45)
    o.cyl((*q, 2.90), (*q, 3.20), .085, .15, LUC2, 6).ball((q[0], q[1], 3.03), (.115, .115, .085), LUC, 1)
    for a in range(6):                                         # žebra klece – proti světlu tmavá
        w = 2 * math.pi * (a + .5) / 6
        o.cyl((q[0] + .088 * math.sin(w), q[1] + .088 * math.cos(w), 2.90), (q[0] + .155 * math.sin(w), q[1] + .155 * math.cos(w), 3.20), .012, .012, KOV, 4)
    o.cyl((*q, 3.20), (*q, 3.34), .20, .05, KOV, 6).cyl((*q, 3.27), (*q, 3.40), .16, .03, SN[0], 6).cyl((*q, 2.86), (*q, 2.91), .06, .09, KOV, 6)


def paprsky(name, delka, r0, r1, barva, sila, rodic=None):
    """Viditelný kužel světla ve sněžení (podél −Z, slábne s dálkou); bez šumu, jen pro oko kamery."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, sx, mr, lw, mu, e, tr, ad, out = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "MapRange", "LayerWeight", "Math", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial"))
    nt.links.new(tc.outputs["Object"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], mr.inputs[0])
    mr.interpolation_type = "SMOOTHERSTEP"
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = -delka, 0, 0, sila
    lw.inputs[0].default_value = .5
    iv = nt.nodes.new("ShaderNodeMath")                        # okraje kužele do ztracena
    iv.operation, iv.inputs[0].default_value = "SUBTRACT", 1
    nt.links.new(lw.outputs["Facing"], iv.inputs[1])
    mu.operation = "MULTIPLY"
    nt.links.new(mr.outputs[0], mu.inputs[0])
    nt.links.new(iv.outputs[0], mu.inputs[1])
    e.inputs[0].default_value = srgb(barva)
    nt.links.new(mu.outputs[0], e.inputs[1])
    nt.links.new(tr.outputs[0], ad.inputs[0])
    nt.links.new(e.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=20, cap_ends=False, radius1=r1, radius2=r0, depth=delka, matrix=Matrix.Translation((0, 0, -delka / 2)))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    for a in ("diffuse", "glossy", "shadow", "transmission"):
        setattr(o, "visible_" + a, False)
    o.parent = rodic
    return o


LUCERNY = [(-3.6, -2.05, -1), (P_ / 2 + 4.2, -2.05, -1), (12, 5.55, 1), (36.5, 5.55, 1), (13.5, -2.05, -1)]
DOMX = P_ / 2 - .2                                             # Jaramodův dům


def postav():
    """Jeden kus ulice (0…P_) a jeho opakování; vrátí kořen, který se posouvá."""
    z = zeme().done()
    o = Obj("Domy")
    x = -4.
    for w, h, f, s, st, dv in ((7.6, 5.2, 0, True, 1.0, 0), (6.6, 4.4, 4, False, 1.0, 2), (7.2, 5.4, 3, True, 1.1, 1)):
        dum(o, x + w / 2, w, -1, h, f, st, s, dv)
        x += w + .5
    x = P_ / 2 + 4.2
    dum(o, DOMX, 7.4, -1, 3.3, 2, .95, True, 2, 1.)            # útulný domek, všude se svítí
    for w, h, f, s, st, dv in ((7.4, 5.2, 1, False, 1.1, 1), (6.4, 4.6, 5, True, 1.0, 0)):
        dum(o, x + w / 2, w, -1, h, f, st, s, dv)
        x += w + .5
    x = 0.
    for w, h, f, s, st, dv in ((7.5, 5.3, 1, True, 1.0, 1), (7.8, 5.0, 2, False, 1.0, 0), (6.8, 5.4, 5, True, 1.1, 2), (8.2, 4.4, 3, False, 1.1, 1), (6.9, 5.2, 0, True, .9, 0), (7.4, 5.0, 4, False, 1.0, 2)):
        dum(o, x + w / 2, w, 1, h, f, st, s, dv)
        x += w + .62
    o = o.done()
    d = Obj("Doplnky")
    for q in LUCERNY:
        lucerna(d, *q)
    smrk(d, DOMX - 2.6, -3.55, 2.7, True)
    for q in ((9.6, -3.9, 2.4), (16.8, -4.0, 2.0), (7.9, 6.2, 2.6), (24.4, 6.3, 2.2), (43.6, 6.2, 2.8), (39.0, -3.9, 2.3)):
        smrk(d, *q)
    sx, sy = 20.2, 5.9                                         # sněhulák naproti
    d.ball((sx, sy, .42), (.40, .40, .36), SN[0]).ball((sx, sy, .98), (.29, .29, .27), SN[0]).ball((sx, sy, 1.40), (.21, .21, .20), SN[0])
    d.cyl((sx, sy - .18, 1.40), (sx, sy - .44, 1.37), .035, .004, BAREV[0], 6).cyl((sx, sy, 1.56), (sx, sy, 1.60), .24, .24, KOV, 8).cyl((sx, sy, 1.60), (sx, sy, 1.86), .16, .15, KOV, 8)
    for a in (-.07, .07):
        d.ball((sx + a, sy - .19, 1.46), (.026,) * 3, KOV, 1)
    for xx in (5.5, 21.0, 30.5, 42.0):                         # vánoční řetězy přes ulici
        for i in range(19):
            u = i / 18
            y, zz = -4.7 + 11.6 * u, 4.35 - 1.05 * math.sin(math.pi * u)
            d.ball((xx, y, zz), (.075,) * 3, BAREV[i % 5], 1)
            if i:
                d.cyl(pp, (xx, y, zz + .08), .010, .010, KOV, 3)
            pp = (xx, y, zz + .08)
    d = d.done()
    kz = paprsky("Kuzel_lucerny", 2.75, .12, 1.15, "#FFC57A", .20)
    koren = bpy.data.objects.new("Ulice", None)
    sc.collection.objects.link(koren)
    for n in range(-3, 3):
        for q in (z, o, d):
            c = q if n == 0 else q.copy()
            if n:
                sc.collection.objects.link(c)
            c.parent, c.location.x = koren, n * P_
        for i, (x, y, sg) in enumerate(LUCERNY if -2 <= n <= 1 else ()):
            c = kz if n == -2 and i == 0 else kz.copy()
            if c is not kz:
                sc.collection.objects.link(c)
            c.parent, c.location = koren, (x + n * P_, y - sg * .45, 2.98)
    return koren


def obloha():
    W = bpy.data.worlds.new("Obloha")
    sc.world = W
    W.use_nodes = True
    nt = W.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc, sx, cr, dp, mr, mx = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB", "VectorMath", "MapRange", "Mix"))
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], cr.inputs[0])
    e = cr.color_ramp.elements
    for p, c in ((0., "#F6C9A4"), (.10, "#E5AE9F"), (.20, "#C497AC"), (.34, "#9BA3CF"), (.62, "#7C97CF"), (1., "#5F78AE")):
        q = e.new(p) if p not in (0., 1.) else e[0] if p == 0 else e[len(e) - 1]
        q.color = srgb(c)
    dp.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dp.inputs[0])
    dp.inputs[1].default_value = SLUNCE
    nt.links.new(dp.outputs["Value"], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.interpolation_type = .80, 1.0, "SMOOTHERSTEP"
    mx.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(cr.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = srgb("#FFE9B8")
    nt.links.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = .85
    s = lampa("Slunce", "SUN", (0, 0, 0), -SLUNCE, 3.6, "#FFB27E", angle=.03)
    k_ = Obj("Kotouc").cyl(SLUNCE * 260, SLUNCE * 261, 10.5, 10.5, mat("kotouc", "#FFF1C9", em=5), 24).done()
    for a in ("diffuse", "glossy", "shadow"):
        setattr(k_, "visible_" + a, False)
    return bg, s, k_


# ============================================================================ částice: jedna síť, tvary přepočítané pro každý snímek
class Roj:
    """N malých tělísek (osmistěn / hrubá koule) v jedné síti."""
    def __init__(self, name, n, m, hruby=True):
        bm = bmesh.new()
        if hruby:
            bmesh.ops.create_cone(bm, segments=4, radius1=1, radius2=0, depth=1)
            bmesh.ops.create_cone(bm, segments=4, radius1=1, radius2=0, depth=1, matrix=Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, 1)))
        else:
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        self.v = np.array([tuple(v.co) for v in bm.verts])
        f = [[v.index for v in q.verts] for q in bm.faces]
        bm.free()
        k_ = len(self.v)
        self.me = bpy.data.meshes.new(name)
        self.me.from_pydata([(0, 0, -50)] * (n * k_), [], [[i + a * k_ for i in q] for a in range(n) for q in f])
        self.me.materials.append(m)
        self.o = bpy.data.objects.new(name, self.me)
        self.n = n
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = False

    def set(self, P, r_):
        """P = N×3 středy, r_ = N poloměrů (nula = skrytý)."""
        Q, R = np.full((self.n, 3), (0., 0., -50.)), np.zeros(self.n)
        m = min(self.n, len(P))
        if m:
            Q[:m], R[:m] = np.asarray(P, float)[:m], np.asarray(r_, float)[:m]
        self.me.vertices.foreach_set("co", (Q[:, None] + self.v[None] * R[:, None, None]).ravel())
        self.me.update()


rng_ = np.random.default_rng(8)
B0 = rng_.random((900, 6))


def snezi(roj, t, posun, stred, auto_inv=None, D=(18., 18., 6.6)):
    """Lehké sněžení kolem kamery; ve voze nesněží. auto_inv = matice svět → vůz."""
    c = np.array([stred[0], stred[1], 0.])
    x = (B0[:, 0] * D[0] - posun + .25 * np.sin(t * .8 + B0[:, 3] * 40) + .35 * t - c[0]) % D[0] - D[0] / 2 + c[0]
    y = (B0[:, 1] * D[1] + .30 * np.sin(t * .7 + B0[:, 4] * 40) - c[1]) % D[1] - D[1] / 2 + c[1]
    z = (B0[:, 2] * D[2] - t * (.75 + .4 * B0[:, 5])) % D[2]
    P = np.stack([x, y, z], 1)
    r_ = .011 + .013 * B0[:, 5]
    r_[np.linalg.norm(P - np.array(stred), axis=1) < 1.4] = 0
    if auto_inv is not None:
        M = np.array(auto_inv)
        q = P @ M[:3, :3].T + M[:3, 3]
        r_[(np.abs(q[:, 0]) < 2.25) & (np.abs(q[:, 1]) < 1.0) & (q[:, 2] < 1.9)] = 0
    roj.set(P, r_)
