"""
Povrchy a domy filmu „Ujíždí mi autobus!“: společná mlha, PBR materiály (barva, drsnost a normálová mapa ze složky textury/) a skutečně postavené domy –
zdi s otvory, zapuštěná okna se závěsy, tašky v řadách, okapy se svody, komín, vikýř, dveře se stříškou. Všechno jsou ploché low-poly plochy.
Dům stojí v místních osách: x podél průčelí, +y ven do ulice, z nahoru; průčelí leží v y = 0.
"""
from bus_modely import *          # noqa: F403 – jadro3d, text, sklo
import taxi_ulice as U

T = lambda *p: Matrix.Translation(p[0] if len(p) == 1 else (*p, 0)[:3])      # vektor, nebo čísla x, y(, z)
R4 = lambda a, o="Z": Matrix.Rotation(rad(a), 4, o)
Z_ = V((0, 0, 1))
SVIT_SMER = V((.10, -1, .035)).normalized()                    # kde svítá


# ============================================================================ 6 mlha: jeden společný uzel, teplá ke svítání, řidší do výšky
def nova_mlha():
    g = bpy.data.node_groups.new("Mlha", "ShaderNodeTree")
    for io in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Shader", in_out=io, socket_type="NodeSocketShader")
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(g.nodes.new("ShaderNode" + t))
    gi, go, cd, ge, sx = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput"), N("CameraData"), N("NewGeometry"), N("SeparateXYZ")
    dv, po, ne, ex, om, vy = (N("Math", operation=o) for o in ("DIVIDE", "POWER", "MULTIPLY", "EXPONENT", "SUBTRACT", "MULTIPLY"))
    dt, mr, mz, mx, em, ms = N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHSTEP"), N("MapRange"), N("Mix", data_type="RGBA"), N("Emission"), N("MixShader")
    L_ = g.links.new
    dv.name, mx.name, em.name = "dosah", "barva", "svit"
    dv.inputs[1].default_value, po.inputs[1].default_value, ne.inputs[1].default_value, om.inputs[0].default_value = 58., 1.25, -1., 1.
    L_(cd.outputs["View Distance"], dv.inputs[0]), L_(dv.outputs[0], po.inputs[0]), L_(po.outputs[0], ne.inputs[0]), L_(ne.outputs[0], ex.inputs[0]), L_(ex.outputs[0], om.inputs[1])
    L_(ge.outputs["Position"], sx.inputs[0]), L_(sx.outputs["Z"], mz.inputs[0])
    mz.inputs[1].default_value, mz.inputs[2].default_value, mz.inputs[3].default_value, mz.inputs[4].default_value = 1., 15., 1., .55
    L_(om.outputs[0], vy.inputs[0]), L_(mz.outputs[0], vy.inputs[1])
    dt.inputs[1].default_value = -SVIT_SMER
    mr.inputs[1].default_value, mr.inputs[2].default_value = .25, 1.
    mx.inputs[6].default_value, mx.inputs[7].default_value, em.inputs[1].default_value = srgb("#3F5B9C"), srgb("#D98274"), .95
    L_(ge.outputs["Incoming"], dt.inputs[0]), L_(dt.outputs["Value"], mr.inputs[0]), L_(mr.outputs[0], mx.inputs[0]), L_(mx.outputs[2], em.inputs[0])
    L_(vy.outputs[0], ms.inputs[0]), L_(gi.outputs[0], ms.inputs[1]), L_(em.outputs[0], ms.inputs[2]), L_(ms.outputs[0], go.inputs[0])
    return g


MLHA = nova_mlha()


def mlz(m):
    """Zapojí mlhu před výstup materiálu."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if out.inputs[0].links and out.inputs[0].links[0].from_node.type != "GROUP":
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = MLHA
        nt.links.new(out.inputs[0].links[0].from_socket, g.inputs[0]), nt.links.new(g.outputs[0], out.inputs[0])
    return m


def sm(jm, hexcol, rough=.85, metal=0., em=0., tex=None, mlh=True):
    """2 barva, 3 textura (měřítko, barva, reliéf, drsnost od, do), 4 materiál, 6 mlha; malá světla svítí jen do oka."""
    if jm in bpy.data.materials:
        return bpy.data.materials[jm]
    m = mat(jm, hexcol, rough, em, metal)
    if tex:
        povrch(m, tex[0], (1, 1, 1), tex[1], tex[2], tex[3:] or None)
    if em:
        m.cycles.emission_sampling = "NONE"
    return mlz(m) if mlh else m


# ============================================================================ 3–4 PBR: barva × odstín, drsnost, normálová mapa
def obrazek(sada, k):
    im = bpy.data.images.load(os.path.join(HERE, "textury", f"{sada}_{k}.jpg"), check_existing=True)
    if k != "b":
        im.colorspace_settings.name = "Non-Color"
    return im


def prumer(im, _c={}):
    """Průměrná barva obrázku v lineárním světle."""
    if im.name not in _c:
        a = np.empty(len(im.pixels), np.float32)
        im.pixels.foreach_get(a)
        _c[im.name] = (a.reshape(-1, 4)[::7, :3] ** 2.2).mean(0)
    return _c[im.name]


def pbr(jm, hexcol, sada, metry=2., nor=1., drs=(.55, .95), syt=.4, kaluze=None, kon=1., mlh=True):
    """Materiál z textury obarvený do palety filmu: metry = kolik metrů pokryje jeden obrázek, syt = kolik barevnosti si nechá, kon = kontrast kresby, kaluze = (měřítko, od, do) mokrých míst."""
    m = bpy.data.materials.get(jm)
    if m and m.get("pbr"):
        return m
    m = mat(jm, hexcol, .4 if kaluze else .8)
    m["pbr"] = True
    nt, b = m.node_tree, bsdf(m)
    N = lambda t, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t))
    L_ = nt.links.new
    tc, mp = N("TexCoord"), N("Mapping")
    mp.inputs["Scale"].default_value = (1 / metry,) * 3
    L_(tc.outputs["UV"], mp.inputs[0])
    tx = {}
    for k_ in "bnr":
        q = N("TexImage", image=obrazek(sada, k_))
        L_(mp.outputs[0], q.inputs[0])
        tx[k_] = q.outputs[0]
    bw, s1, s2 = N("RGBToBW"), N("Mix", data_type="RGBA"), N("Mix", data_type="RGBA", blend_type="MULTIPLY", clamp_result=True)
    p = prumer(obrazek(sada, "b"))
    lum = float(p @ (.2126, .7152, .0722))
    s1.inputs[0].default_value, s2.inputs[0].default_value = 1 - syt, 1.
    s2.inputs[7].default_value = (*[c / max(lum + (q - lum) * syt, 1e-3) for c, q in zip(srgb(hexcol)[:3], p)], 1)
    ko = N("Mix", data_type="RGBA")
    ko.inputs[0].default_value, ko.inputs[6].default_value = kon, (*map(float, p), 1)
    L_(tx["b"], ko.inputs[7]), L_(ko.outputs[2], bw.inputs[0]), L_(ko.outputs[2], s1.inputs[6]), L_(bw.outputs[0], s1.inputs[7]), L_(s1.outputs[2], s2.inputs[6])
    dr, nm = N("MapRange"), N("NormalMap")
    dr.inputs[3].default_value, dr.inputs[4].default_value, nm.inputs[0].default_value = *drs, nor
    L_(tx["r"], dr.inputs[0]), L_(tx["n"], nm.inputs[1]), L_(nm.outputs[0], b.inputs["Normal"])
    bar, dst = s2.outputs[2], dr.outputs[0]
    if kaluze:                                                 # voda: hladká, tmavší a bez hrbolků
        su, mk, vs, vd, vb = N("TexNoise"), N("MapRange", interpolation_type="SMOOTHSTEP"), N("Mix", data_type="FLOAT"), N("Mix", data_type="FLOAT"), N("Mix", data_type="RGBA", blend_type="MULTIPLY")
        su.inputs["Scale"].default_value, su.inputs["Detail"].default_value = kaluze[0], 2.
        mk.inputs[1].default_value, mk.inputs[2].default_value = kaluze[1:]
        L_(tc.outputs["Object"], su.inputs["Vector"]), L_(su.outputs[0], mk.inputs[0])
        vs.inputs[2].default_value, vs.inputs[3].default_value = nor, nor * .10
        vd.inputs[3].default_value, vb.inputs[7].default_value = .045, (.50, .52, .60, 1)
        L_(mk.outputs[0], vs.inputs[0]), L_(vs.outputs[0], nm.inputs[0]), L_(mk.outputs[0], vd.inputs[0]), L_(dst, vd.inputs[2])
        L_(mk.outputs[0], vb.inputs[0]), L_(bar, vb.inputs[6])
        bar, dst = vb.outputs[2], vd.outputs[0]
    L_(bar, b.inputs["Base Color"]), L_(dst, b.inputs["Roughness"])
    return mlz(m) if mlh else m


def uvm(o):
    """UV v metrech: na každé plošce vede U vodorovně a V vzhůru po spádu; vodorovné plochy mají U = x, V = y."""
    me = o.data
    if o.type != "MESH" or not len(me.loops) or me.uv_layers:
        return o
    li, co = np.empty(len(me.loops), np.int32), np.empty(len(me.vertices) * 3, np.float32)
    lt, nn = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons) * 3, np.float32)
    me.loops.foreach_get("vertex_index", li), me.vertices.foreach_get("co", co), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("normal", nn)
    c, n = co.reshape(-1, 3)[li], np.repeat(nn.reshape(-1, 3), lt, 0)
    lezi, l = np.abs(n[:, 2]) > .75, np.hypot(n[:, 0], n[:, 1]) + 1e-9
    A = np.stack([np.where(lezi, 1, -n[:, 1] / l), np.where(lezi, 0, n[:, 0] / l), 0 * l], 1)
    B = np.where(lezi[:, None], (0, 1, 0), np.cross(n, A))
    me.uv_layers.new(name="UV").data.foreach_set("uv", np.stack([(c * A).sum(1), (c * B).sum(1)], 1).astype(np.float32).ravel())
    return o


# ============================================================================ 2 barvy stavebnice, povrchy domů
for jm_, c_ in {"u_snih0": "#E6EDFC", "u_snih1": "#CFDAF1", "u_snih2": "#B7C5E6", "u_strecha": "#2A3352", "u_fasada0": "#B9604E", "u_fasada1": "#D49A55", "u_fasada2": "#4F7F88", "u_fasada3": "#CDB896", "u_fasada4": "#7E5C8C",
                "u_fasada5": "#5F78AC", "u_okno_tma": "#1B2748", "u_jehlici": "#1F4F50", "u_jehlici2": "#2A625D", "u_kamen": "#5F6A86", "u_ram": "#C9D2E6"}.items():
    bsdf(bpy.data.materials[jm_]).inputs["Base Color"].default_value = srgb(c_)
for m_ in bpy.data.materials:                                  # stavebnice dostane místo své mlhy zdejší
    if m_.name.startswith("u_"):
        m_.node_tree.links.new(bsdf(m_).outputs[0], next(n for n in m_.node_tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
        mlz(m_).cycles.emission_sampling = "NONE"
for i_, c_ in enumerate(("#E6EDFC", "#CFDAF1", "#B7C5E6")):
    pbr(f"u_snih{i_}", c_, "snih", 2.6, .8, (.45, .9), .1, kon=.4)
pbr("u_kmen", "#6A5348", "kura", 1.1, 1.3, (.7, 1.), .35), pbr("u_kamen", "#6F7A96", "kamen", 1.9, 1.2, (.6, .95), .35)
SN, KOV, JEH2, KMEN, BAREV = U.SN, U.KOV, U.JEH2, U.KMEN, U.BAREV
OMI = [pbr(f"d_omitka{i}", c, "omitka", 2.6, 1.3, (.72, 1.), .15) for i, c in enumerate(("#C0705C", "#DDA862", "#6C9AA0", "#D9C8A8", "#9A7BA6", "#7E95C4"))]
TAS = [pbr("d_tasky0", "#B0533C", "tasky", 2.3, 1.3, (.45, .85), .5), pbr("d_tasky1", "#5C6480", "tasky", 2.3, 1.3, (.40, .8), .1), pbr("d_tasky2", "#7C4A44", "tasky", 2.3, 1.3, (.45, .85), .35)]
KAM_, CIH = pbr("d_kamen", "#7F87A0", "kamen", 1.9, 1.3, (.6, .95), .4), pbr("b_cihla", "#A4584A", "cihla", 2.1, 1.3, (.6, .95), .5)
CIH2, LAT = pbr("d_cihla2", "#8E5A50", "cihla2", 1.5, 1.2, (.55, .95), .4), pbr("d_laty", "#8F6240", "laty", 1.2, 1., (.5, .9), .3)
LAT2, BET = pbr("d_laty2", "#E4DCCB", "laty", 1.2, .9, (.5, .9), .1), pbr("d_beton", "#97A0B8", "beton", 1.6, 1.2, (.55, .95), .2)
RAM_, ZIN, OKT = sm("d_ram", "#E9ECF4", .5), sm("d_zinek", "#8E9AB4", .32, .6), sm("d_okno_tma", "#1B2748", .07)
OKS = [sm("d_okno0", "#FFC46E", em=1.55), sm("d_okno1", "#FFDFA6", em=1.7), sm("d_okno2", "#9FC8FF", em=.9)]      # lampa, lustr, televize
ZAV = [sm(f"d_zaves{i}", c, .9, em=e) for i, (c, e) in enumerate((("#F6E4C4", .55), ("#D9694F", .35), ("#6FA39A", .35)))]
ZTM, ZED_I, POD_I, STE_I = sm("d_zaves_tma", "#5C6A94", .9), sm("d_pokoj", "#2F7377", em=.35), sm("d_podlaha", "#B97C48", .5, em=.2), sm("d_stena", "#F0BC78", em=.75)


# ============================================================================ 1 stavební prvky
def kvadr(o, c, A, B, C, m):
    """Kvádr daný středem a třemi půlhranami."""
    M = Matrix(((2 * A.x, 2 * B.x, 2 * C.x, c.x), (2 * A.y, 2 * B.y, 2 * C.y, c.y), (2 * A.z, 2 * B.z, 2 * C.z, c.z), (0, 0, 0, 1)))
    o._m(bmesh.ops.create_cube(o.bm, size=1, matrix=M), m)


def ks(o, P, N, u, n, z, du, dn, dz, m):
    """Kvádr na zdi: P bod na líci, N směr ven, u podél zdi (doprava při pohledu zvenku), n ven, z nahoru."""
    A = Z_.cross(N)
    kvadr(o, P + A * u + N * n + Z_ * z, A * du / 2, N * dn / 2, Z_ * dz / 2, m)


def tram(o, p, q, w, t, m):
    """Trám z bodu do bodu, šířka w vodorovně, tloušťka t."""
    d = (q - p) / 2
    s = d.cross(Z_).normalized()
    kvadr(o, (p + q) / 2, d, s * w / 2, s.cross(d).normalized() * t / 2, m)


def zed(o, P, N, W, H, otv, m, hl=.17):
    """Zeď W × H s opravdovými otvory [(u0, u1, z0, z1)] a ostěním; P = spodní roh vlevo při pohledu zvenku."""
    A = Z_.cross(N)
    q = lambda u, z, n=0.: P + A * u + Z_ * z + N * n
    S = lambda i, v: sorted({0., v, *(round(h[i], 4) for h in otv), *(round(h[i + 1], 4) for h in otv)})
    us, zs = S(0, W), S(2, H)
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in otv):
                o.poly([q(a, c), q(b, c), q(b, d), q(a, d)], m)
    for a, b, c, d in otv:
        for (u0, z0), (u1, z1) in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))):
            o.poly([q(u0, z0), q(u0, z0, -hl), q(u1, z1, -hl), q(u1, z1)], m)


def okno(o, P, N, w, h, rr, sviti, truhlik=False, sambrana=True):
    """Okno v otvoru se středem P: rám, dvě křídla, závěsy v pokoji, orámování a plechový parapet se sněhem."""
    k_ = lambda *a: ks(o, P, N, *a)
    A = Z_.cross(N)
    for s in (-1, 1):
        k_(s * (w / 2 - .03), -.10, 0, .06, .06, h, RAM_), k_(0, -.10, s * (h / 2 - .03), w, .06, .06, RAM_)
        if sambrana:
            k_(s * (w / 2 + .055), .015, 0, .11, .03, h + .22, RAM_)
    for u in (-w / 6, w / 6) if w > 1.4 else (0,):             # široké okno má tři křídla
        k_(u, -.095, 0, .055, .07, h, RAM_)
    k_(0, -.10, h * .17, w, .05, .04, RAM_)
    if sambrana:
        k_(0, .02, h / 2 + .06, w + .28, .045, .12, RAM_)
    k_(0, .05, -h / 2 - .045, w + .26, .20, .04, ZIN), k_(0, .06, -h / 2 + .0, w + .22, .16, .055, SN[0])
    sv = rr.choice((0, 0, 1, 1, 2)) if sviti else None
    q = lambda u, z, n: P + A * u + Z_ * z + N * n
    o.poly([q(-w / 2, -h / 2, -.42 if sviti else -.13), q(w / 2, -h / 2, -.42 if sviti else -.13), q(w / 2, h / 2, -.42 if sviti else -.13), q(-w / 2, h / 2, -.42 if sviti else -.13)], OKS[sv] if sviti else OKT)
    mz = rr.choice(ZAV) if sviti else ZTM
    for s in (-1, 1):                                          # závěsy v záhybech
        sir, n_ = w * rr.uniform(.20, .34), 4
        B = [(s * (w / 2 - sir * i / n_), -.16 - .035 * (i % 2)) for i in range(n_ + 1)]
        for (u0, n0), (u1, n1) in zip(B, B[1:]):
            o.poly([q(u0, -h / 2, n0), q(u1, -h / 2, n1), q(u1, h / 2, n1), q(u0, h / 2, n0)][::s], mz)
    if sviti and rr.random() < .5:                             # květina nebo svícen na okně
        u = rr.uniform(-.15, .15)
        o.cyl(q(u, -h / 2 + .02, -.13), q(u, -h / 2 + .13, -.13), .05, .065, CIH, 6).ball(q(u, -h / 2 + .24, -.13), (.09, .09, .12), JEH2, 1)
    if truhlik:
        k_(0, .12, -h / 2 + .03, w * .85, .16, .16, LAT)
        for i in range(5):
            c = q(-w * .34 + w * .17 * i, -h / 2 + .10, .12)
            o.cyl(c, c + Z_ * (.22 + .06 * (i % 2)), .085, .01, JEH2, 5).ball(c + Z_ * .10 + N * .06, (.028,) * 3, BAREV[i % 5], 1)


def strecha(o, C, R, S, b, hr, L, tas, rr, okap=True, prkna=True, snih=(.62, .95)):
    """Sedlová střecha: C střed hřebene v úrovni pozednice, R směr hřebene, S směr spádu, b půl rozponu, hr výška, L půl délky. Řady tašek, sníh, okap, svody."""
    es, er = .42, .30                                          # přesah u okapu a u štítu
    kon, dl = (b + es) / b, math.hypot(b, hr) * (b + es) / b
    bod = lambda s, t, r_, k_=0.: C + R * r_ + S * (s * t * (b + es)) + Z_ * (hr - t * hr * kon + k_)
    rad_, LR = max(6, round(dl / .36)), L + er
    for s in (-1, 1):
        smer = 1 if S.cross(R).z * s > 0 else -1               # aby plochy koukaly ven
        pl = lambda q, m: o.poly(q[::smer], m)
        pl([bod(s, 0, LR), bod(s, 1, LR), bod(s, 1, -LR), bod(s, 0, -LR)], LAT2 if prkna else TAS[tas])      # podbití
        n = max(5, round(2 * LR / .52))
        meze = [rr.uniform(*snih) for _ in range(n + 1)]
        for i in range(1, n):
            meze[i] = (meze[i - 1] + 2 * meze[i] + meze[i + 1]) / 4 if rr.random() < .7 else meze[i]
        for i in range(rad_):
            t0, t1 = i / rad_, (i + 1) / rad_
            if t1 < min(meze) - .02:
                continue
            pl([bod(s, t0, -LR, .06), bod(s, t1, -LR, .115), bod(s, t1, LR, .115), bod(s, t0, LR, .06)], TAS[tas])
            pl([bod(s, t1, -LR, .115), bod(s, t1, -LR, .05), bod(s, t1, LR, .05), bod(s, t1, LR, .115)], TAS[tas])
        ku = .27                                               # sněhová čepice s nerovnou spodní hranou
        for i in range(n):
            r0, r1, a, c = -LR + 2 * LR * i / n, -LR + 2 * LR * (i + 1) / n, meze[i], meze[i + 1]
            pl([bod(s, 0, r0, ku + .02), bod(s, a * .5, r0, ku + .05), bod(s, c * .5, r1, ku + .05), bod(s, 0, r1, ku + .02)], SN[0])
            pl([bod(s, a * .5, r0, ku + .05), bod(s, a - .035, r0, ku - .03), bod(s, c - .035, r1, ku - .03), bod(s, c * .5, r1, ku + .05)], SN[i % 2])
            pl([bod(s, a - .035, r0, ku - .03), bod(s, a, r0, .09), bod(s, c, r1, .09), bod(s, c - .035, r1, ku - .03)], SN[1])
        for r0, a in ((-LR, meze[0]), (LR, meze[-1])):
            o.poly([bod(s, 0, r0, .06), bod(s, 0, r0, ku + .02), bod(s, a * .5, r0, ku + .05), bod(s, a - .035, r0, ku - .03), bod(s, a, r0, .09)], SN[1])
            tram(o, bod(s, .0, r0, .0), bod(s, 1, r0, .0), .045, .20, RAM_)      # štítová prkna
        if okap:
            prof = [(math.cos(rad(a)) * .075, math.sin(rad(a)) * .075) for a in (180, 225, 270, 315, 360)]
            for (a, z0), (c, z1) in zip(prof, prof[1:]):
                pl([bod(s, 1, -LR, z0 + .03) + S * s * (a + .06), bod(s, 1, LR, z0 + .03) + S * s * (a + .06), bod(s, 1, LR, z1 + .03) + S * s * (c + .06), bod(s, 1, -LR, z1 + .03) + S * s * (c + .06)], ZIN)
            for i in range(rr.randint(5, 9)):                  # rampouchy
                r0, l = rr.uniform(-L, L), rr.uniform(.12, .38)
                p = bod(s, 1, r0, -.03) + S * s * .06
                o.cyl(p - Z_ * l, p, .002, .022, SN[1], 4)
            r0 = L - .16
            p0, p1 = bod(s, 1, r0, -.04) + S * s * .06, C + R * r0 + S * (s * (b + .07)) + Z_ * -.62
            p2 = V((p1.x, p1.y, .30))
            o.cyl(p1, p0, .042, .042, ZIN, 6).cyl(p2, p1, .042, .042, ZIN, 6).cyl(p2, p2 + S * s * .16 - Z_ * .12, .042, .046, ZIN, 6)
            for z0 in (.3, .7):
                o.cyl(p2.lerp(p1, z0) - Z_ * .02, p2.lerp(p1, z0) + Z_ * .02, .055, .055, ZIN, 6)
    return bod


def dvere(o, P, N, barva, kus=1.06, vys=2.12, dokoran=False):
    """Zapuštěné dveře (P = střed prahu): rám, křídlo s kazetami a sklem, klika, lucerna, schod a stříška na konzolách se sněhem."""
    k_ = lambda *a: ks(o, P, N, *a)
    for s in (-1, 1):
        k_(s * (kus / 2 - .04), -.09, vys / 2, .08, .10, vys, RAM_), k_(s * (kus / 2 + .06), .015, vys / 2 + .05, .12, .03, vys + .1, RAM_)
    k_(0, -.09, vys - .04, kus, .10, .08, RAM_), k_(0, .02, vys + .07, kus + .30, .05, .14, RAM_)
    P0, k0 = P, k_
    if dokoran:                                                # křídlo otevřené dovnitř podél stěny předsíně
        P, N0, N = P - Z_.cross(N) * (kus / 2 - .10) - N * (.12 + kus / 2), N, Z_.cross(N)
        k_ = lambda *a: ks(o, P, N, *a)
    k_(0, -.11, vys / 2, kus - .14, .06, vys - .08, barva)
    for z0, dz in ((.48, .58), (1.02, .30)):
        for s in (-1, 1):
            k_(s * .20, -.072, z0, .30, .03, dz, barva), k_(s * .20, -.060, z0, .22, .03, dz - .09, barva)
    k_(0, -.076, 1.62, .56, .03, .56, RAM_), k_(0, -.066, 1.62, .46, .03, .46, U.SVIT2), k_(0, -.05, 1.62, .03, .03, .46, RAM_), k_(0, -.05, 1.62, .46, .03, .03, RAM_)
    k_(.38, -.05, 1.05, .05, .05, .16, ZIN), k_(.34, -.02, 1.09, .12, .03, .03, ZIN)
    P, k_, N = P0, k0, N0 if dokoran else N
    k_(0, .30, -.09, kus + .5, .72, .18, BET), k_(0, .62, -.20, kus + .8, .62, .16, BET), k_(0, .10, .02, .78, .36, .03, LAT)      # schody a rohožka
    A = Z_.cross(N)
    z0, hl, sir = vys + .52, .86, kus / 2 + .36
    q = lambda u, n, z: P + A * u + N * n + Z_ * z
    for s in (-1, 1):
        tram(o, q(s * (sir - .10), .02, z0 - .62), q(s * (sir - .10), hl * .78, z0 - .16), .07, .07, LAT)
        tram(o, q(s * (sir - .10), .02, z0 - .05), q(s * (sir - .10), hl, z0 - .20), .07, .07, LAT)
    for i in range(3):
        a, c = i / 3, (i + 1) / 3
        o.poly([q(-sir, hl * c, z0 - .22 * c + .05), q(sir, hl * c, z0 - .22 * c + .05), q(sir, hl * a, z0 - .22 * a), q(-sir, hl * a, z0 - .22 * a)][::-1], TAS[0])
    o.poly([q(-sir, hl, z0 - .20), q(sir, hl, z0 - .20), q(sir, 0, z0 - .02), q(-sir, 0, z0 - .02)], LAT)
    kvadr(o, q(0, hl * .46, z0 + .055), A * (sir + .02), (N * hl * .5 - Z_ * .11), Z_ * .075, SN[0])
    c = q(kus / 2 + .27, .13, 1.88)
    k_(kus / 2 + .27, .05, 1.96, .05, .10, .05, KOV)
    o.cyl(c - Z_ * .09, c + Z_ * .07, .045, .065, U.LUC2, 6).cyl(c + Z_ * .07, c + Z_ * .13, .085, .01, KOV, 6)


def dum(jm, w, h, om, tas, seed, stit=True, dv=0., d=6.4, strm=1., prkna=False, ozdoba=False, sokl=0, vikyr=False, otevreno=False, svitici=.62, velke=False):
    """Rodinný dům: stit = štítem do ulice, dv = kde jsou dveře (x nebo číslo okenní osy), velke = vedle dveří místo menších oken jedno velké, prkna = štít obložený prkny, ozdoba = světelný řetěz, otevreno = dveře dokořán."""
    o, rr = Obj(jm), random.Random(seed)
    m, YV, XV = OMI[om], V((0, 1, 0)), V((1, 0, 0))
    z0 = -.25                                                  # základ zapuštěný do země
    DW, DH, DZ = 1.10, 2.16, .30
    # okna průčelí
    n = max(2, int(w / 1.9))
    xs = [-w / 2 + w * (i + .5) / n for i in range(n)]
    dv = xs[dv] if isinstance(dv, int) else dv                 # celé číslo = v které okenní ose jsou dveře
    patra = [1.62] + ([1.62 + 2.55] if h > 4.3 else [])
    OW, OH = min(1.02, w / n - .62), 1.20
    ok = [(x, z) for j, z in enumerate(patra) for x in xs if j or abs(x - dv) > 1.3]
    ok = [(x, z, OW) for x, z in ok]
    if velke:                                                  # na delší straně od dveří zmizí okna v přízemí a nahradí je jedno velké
        s = -1 if dv >= 0 else 1
        a, b = dv + s * .95, s * (w / 2 - .55)
        ok = [q for q in ok if q[1] > 2 or (q[0] - dv) * s < 0] + [((a + b) / 2, 1.62, min(2.1, abs(b - a) - .35))]
    assert all(abs(x - dv) > (o_ + DW) / 2 + .22 for x, z, o_ in ok if z < 2), "okno zasahuje do dveří"
    otv = [(w / 2 - x - o_ / 2, w / 2 - x + o_ / 2, z - OH / 2 - z0, z + OH / 2 - z0) for x, z, o_ in ok] + [(w / 2 - dv - DW / 2, w / 2 - dv + DW / 2, DZ - z0, DZ + DH - z0)]
    zed(o, V((w / 2, 0, z0)), YV, w, h - z0, otv, m)
    for x, z, o_ in ok:
        okno(o, V((x, 0, z)), YV, o_, OH, rr, o_ > OW or rr.random() < svitici, z < 2 and rr.random() < .5)
    # boky domu (vidí se podél ulice)
    for sg in (-1, 1):
        N = XV * sg
        yy = [-d * .28, -d * .70]
        bo = [(y, z) for z in patra for y in yy]
        u_ = (lambda y: -y) if sg < 0 else (lambda y: y + d)
        zed(o, V((sg * w / 2, 0 if sg < 0 else -d, z0)), N, d, h - z0, [(u_(y) - OW / 2, u_(y) + OW / 2, z - OH / 2 - z0, z + OH / 2 - z0) for y, z in bo], m)
        for y, z in bo:
            okno(o, V((sg * w / 2, y, z)), N, OW, OH, rr, rr.random() < svitici)
        ks(o, V((sg * w / 2, -d / 2, .10)), N, 0, .03, 0, d + .12, .08, .78, (KAM_, CIH, BET)[sokl])
    for a, b in ((-w / 2 - .06, dv - DW / 2 - .12), (dv + DW / 2 + .12, w / 2 + .06)):      # sokl průčelí
        ks(o, V(((a + b) / 2, 0, .10)), YV, 0, .03, 0, b - a, .08, .78, (KAM_, CIH, BET)[sokl])
    # nároží
    if sokl != 2:
        for sg in (-1, 1):
            for i in range(int((h - .5) / .34)):
                l = (.34, .22)[i % 2]
                ks(o, V((sg * (w / 2 - l / 2 + .02), 0, .66 + .34 * i)), YV, 0, .005, 0, l, .05, .29, RAM_), ks(o, V((sg * w / 2, -.28 + l / 2, .66 + .34 * i)), XV * sg, 0, .005, 0, .56 - l, .05, .29, RAM_)
    # štíty: vepředu nebo po stranách
    R, S, b_, L_ = (YV, XV, w / 2, d / 2) if stit else (XV, YV, d / 2, w / 2)
    hr = b_ * (1.02 if stit else .82) * strm
    C = V((0, -d / 2, h))
    for s in ((1,) if stit else (-1, 1)):
        N = R * s
        A = Z_.cross(N)
        q = lambda u, z: C + N * L_ + A * u + Z_ * z
        sx = lambda z: b_ * (1 - z / hr)
        ow, oh, zo = .92, 1.05, max(.55, hr * .22)
        ms = LAT if prkna else m
        for P in ([(-b_, 0), (b_, 0), (sx(zo), zo), (-sx(zo), zo)], [(-sx(zo), zo), (-ow / 2, zo), (-ow / 2, zo + oh), (-sx(zo + oh), zo + oh)], [(ow / 2, zo), (sx(zo), zo), (sx(zo + oh), zo + oh), (ow / 2, zo + oh)], [(-sx(zo + oh), zo + oh), (sx(zo + oh), zo + oh), (0, hr)]):
            o.poly([q(*p) for p in P], ms)
        okno(o, q(0, zo + oh / 2), N, ow, oh, rr, rr.random() < .7)
        if prkna:
            ks(o, q(0, 0), N, 0, .04, 0, 2 * b_ + .1, .10, .16, LAT2)
    bod = strecha(o, C, R, S, b_, hr, L_, tas, rr)
    # komín
    kx = C + R * (L_ * .34 * rr.choice((-1, 1))) + S * (b_ * .30 * rr.choice((-1, 1)))
    zk = h + hr * .70
    ks(o, V((kx.x, kx.y, zk + .45)), YV, 0, 0, 0, .56, .56, 1.9, CIH), ks(o, V((kx.x, kx.y, zk + 1.43)), YV, 0, 0, 0, .70, .70, .10, BET), ks(o, V((kx.x, kx.y, zk + 1.52)), YV, 0, 0, 0, .64, .64, .10, SN[0])
    o.cyl((kx.x, kx.y, zk + 1.5), (kx.x, kx.y, zk + 1.80), .13, .11, CIH2, 8)
    if vikyr and not stit:                                     # vikýř v uličním spádu
        y1 = -d / 2 + b_ * .74
        zb = h + hr * (1 - .74)
        vw, vh = 1.5, 1.12
        dy = vh * b_ / hr
        P = V((-w * .22, y1, zb))
        otv = [(vw / 2 - .42, vw / 2 + .42, .16, .98)]
        zed(o, P + XV * vw / 2, YV, vw, vh, otv, m, .1), okno(o, P + Z_ * .57, YV, .84, .82, rr, True)
        for s in (-1, 1):
            q = [P + XV * s * vw / 2, P + XV * s * vw / 2 + Z_ * vh, P + XV * s * vw / 2 + Z_ * vh - YV * dy]
            o.poly(q[::-s], m)
        a, hv = P + Z_ * vh, .62
        o.poly([a - XV * vw / 2, a + XV * vw / 2, a + Z_ * hv], m)
        for s in (-1, 1):
            for kk, mm, ex in ((.02, TAS[tas], .20), (.13, SN[0], .12)):
                e = [a + XV * s * (vw / 2 + ex) + YV * ex + Z_ * (kk - ex * hv / (vw / 2)), a + YV * ex + Z_ * (hv + kk), a - YV * (dy + hv * b_ / hr) + Z_ * (hv + kk), a + XV * s * (vw / 2 + ex) - YV * dy + Z_ * (kk - ex * hv / (vw / 2))]
                o.poly(e[::s], mm), o.poly([v + Z_ * .09 for v in e][::s], mm), o.poly([e[0], e[1], e[1] + Z_ * .09, e[0] + Z_ * .09], mm), o.poly([e[0], e[3], e[3] + Z_ * .09, e[0] + Z_ * .09], mm)
    if otevreno:                                               # předsíň za otevřenými dveřmi
        a, c, hl = dv - DW / 2, dv + DW / 2, 1.5
        z1, z2 = DZ, DZ + DH
        for q, mm in (([(a, 0, z1), (c, 0, z1), (c, -hl, z1), (a, -hl, z1)], POD_I), ([(a, 0, z1), (a, -hl, z1), (a, -hl, z2), (a, 0, z2)], ZED_I), ([(c, -hl, z1), (c, 0, z1), (c, 0, z2), (c, -hl, z2)], ZED_I), ([(a, -hl, z1), (c, -hl, z1), (c, -hl, z2), (a, -hl, z2)], STE_I), ([(a, 0, z2), (a, -hl, z2), (c, -hl, z2), (c, 0, z2)], OKS[1])):
            o.poly([V(p) for p in q], mm)
    dvere(o, V((dv, 0, DZ)), YV, U.DVE[seed % 3], dokoran=otevreno)
    if ozdoba:                                                 # barevné žárovky podél střechy
        P = [bod(s, t, L_ + .33, -.10) for s, tt in ((-1, (1, .8, .6, .4, .2, 0)), (1, (.2, .4, .6, .8, 1))) for t in tt] if stit else [bod(1, 1, L_ * (-1 + 2 * i / 10), -.10) + S * .10 for i in range(11)]
        i = 0
        for p, q in zip(P, P[1:]):
            for j in range(3):
                x = p.lerp(q, j / 3) - Z_ * (.05 * math.sin(math.pi * j / 3))
                o.ball(x, (.042, .042, .055), BAREV[i % 5], 1)
                i += 1
    for x, z, dx in ((w / 2 - .5, 2.5, 1),):                   # satelit
        if rr.random() < .5:
            c = V((x, .30, h - .7))
            o.cyl((x, 0, h - .75), c, .018, .018, ZIN, 5).cyl(c, c + V((.05, .07, .04)), .05, .30, RAM_, 10)
    o.komin = V((kx.x, kx.y, zk + 1.85))
    return o
