"""
Stroje, holub a rekvizity pro sérii „Kočka v letadle“. Uloží je do postavy/<jméno>/<jméno>.blend a .glb.
Spuštění:  blender -b --factory-startup -P letadla_modely.py -- cervene | rc | holub | tryskac | vrtulnik | veci
Osy: všechno kouká k −Y, výška je Z, rozměry v metrech. Díl, který se hýbe, má počátek v ose otáčení a místní osu X (kormidla, kola, páky) nebo Y (vrtule) podél ní.
Tvary podle volných modelů z Objaverse (dolnoplošník, dopravní letadla, R44, holuby) – prohlédnutá geometrie, vlastní síť.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taxi_modely import *          # noqa: E402,F403 – do_sbirky, uloz a s nimi jadro3d
from jadro3d import sklo            # noqa: E402 – taxi_modely má vlastní sklo() pro vůz
from stavba_modely import obrys_material          # noqa: E402

T4 = Matrix.Translation
CERV, CERV2, KREM, TMA, OCEL, CHROM = mat("lt_cervena", "#D9362B", .42), mat("lt_cervena_tm", "#A3231F", .45), mat("lt_krem", "#FFF3DC", .5), mat("lt_tma", "#20232C", .6), mat("lt_ocel", "#8791A3", .35, metal=.6), mat("lt_chrom", "#E3E8F0", .18, metal=.9)
ZLU, ORA, TYR, TYR2 = mat("lt_zluta", "#FFC345", .45), mat("lt_oranz", "#F47B2C", .5), mat("lt_tyrkys", "#17908F", .45), mat("lt_tyrkys_tm", "#0F6468", .5)
BILA, BILA2, KUZE, KUZE2, DREVO, GUMA = mat("lt_bila", "#F6F4EE", .38), mat("lt_bila_st", "#D9DCE4", .5), mat("lt_kuze", "#8A4E2B", .55), mat("lt_kuze_tm", "#5E321C", .6), mat("lt_drevo", "#A8673A", .5), mat("lt_guma", "#1D1E24", .85)
SKLO_T = mat("lt_sklo_tm", "#1C2C44", .12)
SVIT, SV_CER, SV_ZEL, SV_BIL = mat("lt_okna", "#FFE0A0", em=1.6), mat("lt_sv_cer", "#FF3322", em=6), mat("lt_sv_zel", "#33FF77", em=6), mat("lt_sv_bil", "#FFF6DC", em=9)


def ciste_sklo(jm, barva="#CFEBFF", sila=.30):
    """Čiré sklo bez šumu: prosvítá a okraj podle úhlu pohledu slabě září (sčítá se, nelosuje se)."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, ad, lw, ma = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader", "LayerWeight", "Math"))
    tr.inputs[0].default_value, em.inputs[0].default_value = srgb("#E9F1F8"), srgb(barva)
    lw.inputs["Blend"].default_value, ma.operation, ma.inputs[1].default_value = .35, "MULTIPLY", sila
    nt.links.new(lw.outputs["Facing"], ma.inputs[0]), nt.links.new(ma.outputs[0], em.inputs[1]), nt.links.new(tr.outputs[0], ad.inputs[0]), nt.links.new(em.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


# ============================================================================ tvary
def mix(o, m):
    if m not in o.mats:
        o.mats.append(m)
    return o.mats.index(m)


def plast(o, rezy, m, n=16, vyn=None, konce=(1, 1), smer="Y"):
    """Trup z řezů (y, půl šířky, půl výšky, střed z, hranatost); m = materiál nebo funkce(střed plošky, řada, ploška); vyn(řada, ploška) = vynechat."""
    P = lambda v, e: math.copysign(abs(v) ** e, v)
    R = []
    for y, hx, hz, cz, *q in rezy:
        e = q[0] if q else 1.
        R.append([o.bm.verts.new((hx * P(math.sin(w), e), y, cz + hz * P(math.cos(w), e))) for w in (2 * math.pi * (i + .5) / n for i in range(n))])
    mf = m if callable(m) else lambda c, j, i: m
    for j, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(n):
            if vyn and vyn(j, (i + 1) % n):
                continue
            q = (A[i], B[i], B[(i + 1) % n], A[(i + 1) % n])
            o.bm.faces.new(q).material_index = mix(o, mf(sum((v.co for v in q), V()) / 4, j, (i + 1) % n))
    for kde, jo, j in ((0, konce[0], 0), (-1, konce[1], len(R) - 2)):
        if jo:
            f = R[kde] if kde else R[kde][::-1]
            o.bm.faces.new(f[::-1]).material_index = mix(o, mf(sum((v.co for v in f), V()) / n, j, 0))
    return R


CH = (0, .025, .09, .22, .42, .62, 1.)


def profil(c, t, kl=.035):
    """Horní a dolní obrys křídla v podílu hloubky c."""
    y = 5 * t * (.2969 * math.sqrt(c) - .1260 * c - .3516 * c * c + .2843 * c ** 3 - .1036 * c ** 4)
    p = kl * 4 * c * (1 - c)
    return p + y, p - y * .85


def kridlo(o, rezy, m, c0=0., c1=1., osa="X", konce=(1, 1), kl=None):
    """Křídlo z řezů (rozpětí, náběžná hrana y, výška, hloubka, tloušťka); m = materiál nebo funkce(podíl hloubky, horní?, úsek)."""
    cs, kl = sorted({c0, c1, *[c for c in CH if c0 < c < c1]}), (0. if osa == "Z" else .035) if kl is None else kl
    R = []
    for s, y0, z, ch, t in rezy:
        b = [(c, profil(c, t, kl)[0]) for c in reversed(cs)] + [(c, profil(c, t, kl)[1]) for c in cs if c > 1e-6 and c < 1 - 1e-6]
        R.append([o.bm.verts.new((s, y0 + c * ch, z + h * ch) if osa == "X" else (h * ch, y0 + c * ch, s)) for c, h in b])
    mf, nh, sg = m if callable(m) else lambda c, h, j: m, len(cs), 1 if rezy[-1][0] > rezy[0][0] else -1
    B0 = [c for c in reversed(cs)] + [c for c in cs if 1e-6 < c < 1 - 1e-6]
    N = len(B0)
    for j, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(N):
            i2 = (i + 1) % N
            q = [A[i], B[i], B[i2], A[i2]]
            f = o.bm.faces.new(q if sg > 0 else q[::-1])
            f.material_index = mix(o, mf((B0[i] + B0[i2]) / 2, i < nh - 1, j))
    for kde, jo in ((0, konce[0]), (-1, konce[1])):
        if jo:
            f = o.bm.faces.new(R[kde])
            f.material_index = mix(o, mf(.5, True, 0 if kde == 0 else len(R) - 2))
    return R


def mezi(a, b, s):
    """Řez křídla v místě s mezi řezy a, b."""
    u = (s - a[0]) / (b[0] - a[0])
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def rez(rezy, s):
    for a, b in zip(rezy, rezy[1:]):
        if min(a[0], b[0]) - 1e-6 <= s <= max(a[0], b[0]) + 1e-6:
            return mezi(a, b, s)


def v_ose(g, A, B, nahoru=(0, 0, 1), bevel=0):
    """Dokončí tvar postavený v prostoru stroje a dá mu počátek do bodu A s osou X směrem k B."""
    ob = g.done(bevel)
    x = (V(B) - V(A)).normalized()
    y = V(nahoru).cross(x).normalized()
    F = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    F.translation = V(A)
    ob.data.transform(F.inverted())
    ob.matrix_world = F
    return ob


def v_bode(g, c, bevel=0):
    ob = g.done(bevel)
    ob.data.transform(T4(-V(c)))
    ob.matrix_world = T4(V(c))
    return ob


def trubka(o, B, r_, m, seg=6):
    for a, b in zip(B, B[1:]):
        o.cyl(a, b, r_, r_, m, seg)
    for b in B[1:-1]:
        o.ball(b, (r_ * 1.02,) * 3, m, 1)


def deska(o, body, tl, m, smer=(1, 0, 0)):
    """Mnohoúhelník s tloušťkou podél směru."""
    d = V(smer) * tl / 2
    A, B = [o.bm.verts.new(V(p) + d) for p in body], [o.bm.verts.new(V(p) - d) for p in body]
    i = mix(o, m)
    for f in [A, B[::-1]] + [[A[j], B[j], B[(j + 1) % len(A)], A[(j + 1) % len(A)]] for j in range(len(A))]:
        o.bm.faces.new(f).material_index = i


def tlapka(o, c, u, v, r_, m, kruh=None):
    """Otisk tlapky v rovině u, v (znak MŇAU AIR); kruh = materiál podkladu."""
    c, u, v = V(c), V(u).normalized(), V(v).normalized()
    n = u.cross(v)

    def ov(x, y, a, b, d, mm, N=12):
        f = o.bm.faces.new([o.bm.verts.new(c + n * d + u * (x + a * math.cos(2 * math.pi * i / N)) * r_ + v * (y + b * math.sin(2 * math.pi * i / N)) * r_) for i in range(N)])
        f.material_index = mix(o, mm)
    if kruh:
        ov(0, 0, 1, 1, 0, kruh, 20)
    ov(0, -.26, .40, .32, .004, m)
    for x, y, a, b in ((-.52, .10, .15, .21), (-.19, .40, .16, .23), (.19, .40, .16, .23), (.52, .10, .15, .21)):
        ov(x, y, a, b, .004, m, 10)


def srovnej(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def disk(jm, r_, barva, okraj, podel="Y"):
    """Rozmazaný kruh točící se vrtule: průhledný, s jemnými paprsky a barevným okrajem."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, df, mx, tc, sx, le, at, wa, mr, ma, co = (nt.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "BsdfTransparent", "BsdfDiffuse", "MixShader", "TexCoord", "SeparateXYZ", "VectorMath", "Math", "Math", "MapRange", "Math", "ValToRGB"))
    le.operation, at.operation, wa.operation, ma.operation = "LENGTH", "ARCTAN2", "SINE", "MULTIPLY"
    nt.links.new(tc.outputs["Object"], le.inputs[0]), nt.links.new(tc.outputs["Object"], sx.inputs[0])
    nt.links.new(sx.outputs["X"], at.inputs[0]), nt.links.new(sx.outputs["Z" if podel == "Y" else "Y"], at.inputs[1])
    a2 = nt.nodes.new("ShaderNodeMath")
    a2.operation, a2.inputs[1].default_value = "MULTIPLY", 2.
    nt.links.new(at.outputs[0], a2.inputs[0]), nt.links.new(a2.outputs[0], wa.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = -1, 1, .10, .42
    nt.links.new(wa.outputs[0], mr.inputs[0]), nt.links.new(mr.outputs[0], mx.inputs[0])
    e = co.color_ramp.elements
    co.color_ramp.interpolation = "CONSTANT"
    e[0].color, e[1].position, e[1].color = srgb(barva), .86, srgb(okraj)
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation, dv.inputs[1].default_value = "DIVIDE", r_
    nt.links.new(le.outputs["Value"], dv.inputs[0]), nt.links.new(dv.outputs[0], co.inputs[0]), nt.links.new(co.outputs[0], df.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]), nt.links.new(df.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs[0])
    N = 28
    o = Obj(jm).poly([(r_ * math.cos(2 * math.pi * i / N), 0, r_ * math.sin(2 * math.pi * i / N)) if podel == "Y" else (r_ * math.cos(2 * math.pi * i / N), r_ * math.sin(2 * math.pi * i / N), 0) for i in range(N)], m).done()
    o.visible_shadow = False
    return o


# ============================================================================ ČERVENÉ LETADLO (rozpětí 4,8 m, délka 3,6 m)
KR = [(.30, -.64, -.27, 1.02, .15), (1.55, -.58, -.17, .88, .145), (2.28, -.52, -.11, .74, .14), (2.42, -.36, -.095, .46, .12)]
VO = [(.03, 1.40, .17, .56, .10), (.74, 1.50, .19, .42, .10), (.86, 1.60, .195, .24, .09)]
SO = [(.10, 1.22, 0, .80, .10), (.46, 1.42, 0, .62, .10), (.80, 1.64, 0, .38, .10), (.88, 1.76, 0, .20, .09)]
SEDLO = V((0, .17, .055))                                      # kde sedí Arny


def trup_cerveny(jm, okno=False):
    """okno = bez levého boku, aby bylo vidět na pedály a táhla."""
    REZ = [(-1.05, .350, .365, 0.), (-.72, .372, .425, 0.), (-.30, .385, .470, .005), (.06, .385, .475, .010), (.42, .372, .462, .020), (.80, .310, .400, .045), (1.28, .215, .290, .085), (1.70, .120, .185, .125), (1.98, .040, .090, .150)]
    o = Obj(jm)
    otv = lambda j, i: (j in (2, 3) and i in (15, 0, 1)) or (okno and j < 4 and i in (2, 3, 4, 5, 6))
    plast(o, REZ, lambda c, j, i: KREM if i in (4, 12) else CERV2 if i in (6, 7, 8, 9, 10) else CERV, 16, otv, (1, 1))
    # vnitřek kabiny: vana a podlaha
    dn = lambda j, i: (j in (1, 2) and i in (15, 0, 1)) or (okno and i in (2, 3, 4, 5, 6))
    plast(o, [(y, hx - .030, hz - .030, cz) for y, hx, hz, cz in REZ[1:5]], lambda c, j, i: TMA if j == 0 else KUZE2, 16, dn, (1, 1))
    # měkký lem otvoru
    L = []
    for y, hx, hz, cz in ((-.30, .385, .470, .005), (.06, .385, .475, .010), (.42, .372, .462, .020)):
        w = 2 * math.pi * 1.5 / 16
        L.append((hx * math.sin(w), y, cz + hz * math.cos(w)))
    ram = [(x, y, z + .008) for x, y, z in L] + [(-x, y, z + .008) for x, y, z in reversed(L)]
    trubka(o, [ram[3], ram[4], ram[5]] + ([] if okno else [ram[0]]) + [ram[1], ram[2], ram[3]] if not okno else [ram[3], ram[4], ram[5]], .022, KUZE, 7)
    # opěrka hlavy a hřbet
    plast(o, [(.44, .150, .115, .500), (.60, .135, .105, .490), (.95, .085, .070, .440), (1.30, .030, .030, .385)], CERV, 8)
    o.ball((0, .435, .545), (.105, .035, .070), KUZE, 1)
    # motorový kryt, hvězdicový motor
    N_ = 16
    for P, m in (([(.405, -1.06), (.428, -1.20), (.430, -1.36), (.405, -1.47), (.355, -1.500)], CERV), ([(.355, -1.500), (.330, -1.47), (.330, -1.12)], CERV2)):
        R = [[o.bm.verts.new((r_ * math.sin(2 * math.pi * (i + .5) / N_), y, r_ * math.cos(2 * math.pi * (i + .5) / N_))) for i in range(N_)] for r_, y in P]
        for A, B in zip(R, R[1:]):
            for i in range(N_):
                o.bm.faces.new((A[i], B[i], B[(i + 1) % N_], A[(i + 1) % N_])).material_index = mix(o, m)
    o.cyl((0, -1.13, 0), (0, -1.10, 0), .335, .335, TMA, 16).cyl((0, -1.12, 0), (0, -1.40, 0), .125, .085, OCEL, 10)
    for i in range(7):
        a = 2 * math.pi * i / 7
        s, c = math.sin(a), math.cos(a)
        o.cyl((.10 * s, -1.29, .10 * c), (.30 * s, -1.29, .30 * c), .060, .052, OCEL, 8)
        for q in (.17, .22, .27):
            o.cyl(((q - .010) * s, -1.29, (q - .010) * c), ((q + .010) * s, -1.29, (q + .010) * c), .078, .078, TMA, 8)
    for sg in (-1, 1):                                         # výfuky, schůdek, znak
        trubka(o, [(sg * .30, -1.10, -.24), (sg * .345, -.98, -.300), (sg * .345, -.72, -.345)], .030, OCEL, 7)
        if not (okno and sg > 0):
            tlapka(o, (sg * .346, .640, .040), (-.165, sg, 0), (0, 0, 1), .135, CERV, KREM)
    o.cyl((0, 1.70, .02), (0, 1.80, -.20), .022, .018, OCEL, 6).box((0, 1.82, -.27), (.055, .02, .13), OCEL, rx=-12)
    # kořeny křídel a podvozkové nohy
    for sg in (-1, 1):
        kridlo(o, [(sg * s, y, z, c, t) for s, y, z, c, t in ((.18, -.80, -.29, 1.28, .15), KR[0])], CERV, konce=(0, 0))
        deska(o, [(sg * .30, -.76, -.30), (sg * .30, -.58, -.30), (sg * .585, -.66, -.70), (sg * .585, -.76, -.70)], .045, KREM, (sg * .8, 0, .6))
        # kapkovitý kryt kola
        R = plast(o, [(-1.00, .020, .030, -.70), (-.94, .062, .085, -.69), (-.80, .085, .125, -.675), (-.62, .078, .110, -.665), (-.42, .044, .060, -.640), (-.28, .010, .015, -.620)], lambda c, j, i: KREM if i in (2, 6) else CERV, 8)
        for r_ in R:
            for q in r_:
                q.co.x += sg * .60
    return o.done()


def cervene():
    obrys_material()
    ob = [trup_cerveny("Cervene_trup"), trup_cerveny("Cervene_trup_rez", True)]
    for q in ob:
        srovnej(q)
        obrys(q, .010)
    for sg, st in ((1, "L"), (-1, "P")):
        S = lambda R: [(sg * s, y, z, c, t) for s, y, z, c, t in R]
        K1 = S(KR)
        g = Obj("Cervene_kridlo_" + st)
        pr = [K1[0], rez(K1, sg * .42), rez(K1, sg * 1.18), rez(K1, sg * 1.42), rez(K1, sg * 1.74), rez(K1, sg * 1.90), rez(K1, sg * 2.02), rez(K1, sg * 2.22), K1[2], K1[3]]
        kridlo(g, pr, lambda c, h, j: KREM if j == 3 or j == 5 else CERV if h else CERV2, 0, .71)
        for a, b in ((0, 1), (7, 8), (8, 9)):
            kridlo(g, pr[a:b + 1], CERV, .71, 1.)
        g.ball((sg * 2.41, -.20, -.085), (.030, .055, .024), SV_CER if sg > 0 else SV_ZEL, 1)
        q = srovnej(g.done())
        obrys(q, .009), ob.append(q)
        for jm, a, b, m in (("klapka", .43, 1.17, KREM), ("kridelko", 1.20, 2.21, KREM)):
            g = Obj(f"Cervene_{jm}_{st}")
            A, B = rez(K1, sg * a), rez(K1, sg * b)
            kridlo(g, [A, B], m, .72, 1.)
            os = [V((R[0], R[1] + .725 * R[3], R[2] + profil(.725, R[4])[0] * R[3] * .4)) for R in (A, B)]
            q = v_ose(g, *(os if sg > 0 else os[::-1]))
            srovnej(q), obrys(q, .008), ob.append(q)
        g = Obj("Cervene_vodorovka_" + st)
        V1 = S(VO)
        kridlo(g, V1, lambda c, h, j: CERV if j == 0 else KREM, 0, .56)
        kridlo(g, [rez(V1, sg * .80), V1[2]], KREM, .56, 1.)
        q = srovnej(g.done())
        obrys(q, .008), ob.append(q)
    g = Obj("Cervene_vyskovka")                                # výškové kormidlo v celku
    for sg in (-1, 1):
        V1 = [(sg * s, y, z, c, t) for s, y, z, c, t in VO]
        kridlo(g, [rez(V1, sg * .06), rez(V1, sg * .78)], KREM, .58, 1.)
    y_ = VO[0][1] + .57 * VO[0][3]
    q = v_ose(g, (-.4, y_ + .02, .18), (.4, y_ + .02, .18))
    srovnej(q), obrys(q, .008), ob.append(q)
    g = Obj("Cervene_kyl")
    kridlo(g, SO, CERV, 0, .58, "Z"), kridlo(g, [SO[2], SO[3]], CERV, .58, 1., "Z")
    q = srovnej(g.done())
    obrys(q, .008), ob.append(q)
    g = Obj("Cervene_smerovka")
    kridlo(g, [(.06, 1.20, 0, .82, .10), SO[0], SO[1], mezi(SO[1], SO[2], .78)], lambda c, h, j: KREM, .60, 1., "Z")
    tlapka(g, (.019, 1.86, .42), (-.12, 1, 0), (0, 0, 1), .070, CERV), tlapka(g, (-.019, 1.86, .42), (-.12, -1, 0), (0, 0, 1), .070, CERV)
    q = v_ose(g, (0, 1.68, .10), (0, 1.80, .80), (0, 1, 0))
    srovnej(q), obrys(q, .008), ob.append(q)
    # vrtule
    g = Obj("Cervene_vrtule").ball((0, -1.58, 0), (.105, .135, .105), ZLU, 2).cyl((0, -1.60, 0), (0, -1.40, 0), .115, .115, TMA, 12)
    for a in (0, 180):
        R_ = Ry(a)
        P = [(.05, .035, 26), (.16, .062, 24), (.38, .075, 19), (.60, .066, 14), (.62, .064, 14), (.74, .040, 12)]
        L = []
        for z, w, tw in P:
            u = Rz(tw) @ V((1, 0, 0))
            L.append([g.bm.verts.new(R_ @ V((u.x * w * sx, -1.575 + u.y * w * sx + d, z))) for sx, d in ((-1, 0), (0, -.012), (1, 0), (0, .012))])
        for j, (A, B) in enumerate(zip(L, L[1:])):
            for i in range(4):
                g.bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i])).material_index = mix(g, ZLU if j >= 4 else TMA)
        g.bm.faces.new(L[-1]).material_index = mix(g, ZLU)
    q = v_bode(g, (0, -1.575, 0))
    srovnej(q), obrys(q, .007), ob.append(q)
    d = disk("Cervene_disk", .745, "#4A4038", "#FFC345")
    d.matrix_world = T4((0, -1.575, 0))
    ob.append(d)
    for jm, c, r_, w in (("kolo_L", (.60, -.735, -.745), .165, .085), ("kolo_P", (-.60, -.735, -.745), .165, .085), ("kolo_Z", (0, 1.835, -.345), .070, .045)):
        g = Obj("Cervene_" + jm).cyl((c[0] - w / 2, *c[1:]), (c[0] + w / 2, *c[1:]), r_, r_, GUMA, 14).cyl((c[0] - w / 2 - .006, *c[1:]), (c[0] + w / 2 + .006, *c[1:]), r_ * .5, r_ * .5, KREM, 8)
        for a in range(4):
            u = V((0, math.cos(a * math.pi / 2), math.sin(a * math.pi / 2))) * r_ * .30
            g.box(V(c) + u, (w + .018, .020, .020), OCEL)
        q = v_bode(g, c)
        obrys(q, .007), ob.append(q)
    # kabina: palubní deska, páky, pedály, sedačka
    g = Obj("Cervene_kabina")
    ob_ = lambda d, w0, w1, n: [((.385 - d) * math.sin(rad(w)), (.470 - d) * math.cos(rad(w)) + .005) for w in np.linspace(w0, w1, n)]
    deska(g, [(x, -.262, z) for x, z in ob_(.034, -78, 78, 9)], .034, DREVO, (0, 1, 0))
    trubka(g, [(x, -.255, z) for x, z in ob_(.016, -29, 29, 4)], .024, KUZE, 7)
    for i, (x, z, r_) in enumerate(((-.165, .285, .060), (0, .325, .074), (.165, .285, .060), (-.10, .175, .042), (.10, .175, .042))):
        g.cyl((x, -.246, z), (x, -.232, z), r_, r_, CHROM, 14).cyl((x, -.246, z), (x, -.229, z), r_ * .84, r_ * .84, KREM, 14)
        for a in range(-120, 121, 60):
            g.box((x + r_ * .66 * math.sin(rad(a)), -.227, z + r_ * .66 * math.cos(rad(a))), (.006, .004, r_ * .20), TMA, ry=a)
    g.box((0, .17, -.10), (.44, .40, .25), KUZE).box((0, .355, .16), (.44, .075, .50), KUZE, rx=-6).box((0, .17, .035), (.46, .40, .045), ORA)      # sedačka s polštářkem pro kočku
    for i in range(4):
        g.box((-.16 + .107 * i, .17, .0595), (.030, .40, .004), KREM)
    g.box((0, -.26, -.36), (.52, .90, .03), TMA)
    q = g.done(.004)
    obrys(q, .005), ob.append(q)
    for jm, p, d, m, r_ in (("knipl", (0, -.055, -.345), .60, TMA, .030), ("plyn", (.235, -.08, .06), .20, CERV, .034), ("paka_klapek", (-.235, -.08, .06), .20, ZLU, .034)):
        g = Obj("Cervene_" + jm).cyl((0, 0, 0), (0, 0, d), .011, .009, CHROM, 7).ball((0, 0, .004), (.030, .030, .022), TMA, 1)
        g.ball((0, 0, d + .012), (r_ * (.8 if jm == "knipl" else 1), r_ * (.8 if jm == "knipl" else 1), r_ * (1.9 if jm == "knipl" else 1)), m, 2)
        if jm == "knipl":
            g.ball((0, .010, d + .060), (.012,) * 3, CERV, 1)
        q = g.done()
        q.matrix_world = T4(p)
        obrys(q, .005), ob.append(q)
    for sg, st in ((1, "L"), (-1, "P")):
        g = Obj("Cervene_pedal_" + st).box((0, 0, .055), (.10, .022, .115), CHROM).box((0, .013, .055), (.085, .008, .095), GUMA).cyl((0, -.01, 0), (0, -.14, -.02), .010, .010, OCEL, 6)
        q = g.done()
        q.matrix_world = T4((sg * .125, -.62, -.31))
        obrys(q, .004), ob.append(q)
    # čelní štítek
    g = Obj("Cervene_stitek_ram")
    zd = [(-.265, -.200, .425), (-.175, -.345, .455), (.175, -.345, .455), (.265, -.200, .425)]
    hr = [(-.235, -.130, .640), (-.150, -.235, .690), (.150, -.235, .690), (.235, -.130, .640)]
    trubka(g, zd, .011, OCEL), trubka(g, hr, .011, OCEL)
    for a, b in zip(zd, hr):
        g.cyl(a, b, .010, .010, OCEL, 6)
    q = g.done()
    obrys(q, .005), ob.append(q)
    g = Obj("Cervene_stitek")
    S_ = ciste_sklo("lt_stitek")
    for i in range(3):
        g.poly([zd[i], zd[i + 1], hr[i + 1], hr[i]], S_)
    q = g.done()
    q.visible_shadow = False
    ob.append(q)
    for sg, st in ((1, "L"), (-1, "P")):                       # nápis na křídlech
        t = napis("Cervene_napis_" + st, "MŇAU 1", .26, (sg * .80, -.235, rez(KR, .80)[2] + .108), KREM, (-1.5, sg * -4.6, 0))
        ob.append(t)
    uloz("Cervene", ob)


# ============================================================================ RC vysílačka
def rc():
    """Vysílačka do obou rukou: dvě páčky, displej, teleskopická anténa; anténka na modýlek."""
    obrys_material()
    g = Obj("Rc_vysilacka").box((0, 0, 0), (.185, .034, .115), TYR).box((0, -.002, -.047), (.150, .040, .030), TYR2).box((0, -.020, .038), (.062, .006, .028), mat("rc_displej", "#BFF6C8", em=.9))
    for sg in (-1, 1):
        g.ball((sg * .088, 0, -.008), (.018, .024, .060), TMA, 1)
        g.cyl((sg * .048, -.016, -.006), (sg * .048, -.024, -.006), .026, .024, TMA, 12).box((sg * .048, -.020, .036), (.012, .010, .012), ORA)
    trubka(g, [(0, 0, .056), (0, -.030, .150), (0, -.060, .245)], .0028, CHROM, 5)
    g.cyl((0, .0, .052), (0, -.004, .070), .008, .006, TMA, 6).ball((0, -.061, .249), (.006,) * 3, CERV, 1)
    ob = [obrys(g.done(.004), .0030)]
    for sg, st in ((1, "L"), (-1, "P")):
        q = Obj("Rc_packa_" + st).cyl((0, 0, 0), (0, -.030, 0), .0045, .0045, CHROM, 6).cyl((0, -.028, 0), (0, -.036, 0), .010, .011, ORA, 8).done()
        q.matrix_world = T4((sg * .048, -.018, -.006))
        ob.append(obrys(q, .0022))
    q = Obj("Rc_antenka").cyl((0, 0, 0), (0, .10, .42), .012, .007, TMA, 5).ball((0, .10, .43), (.030,) * 3, ORA, 1).done()
    ob.append(obrys(q, .020))
    uloz("Rc", ob)


# ============================================================================ HOLUB (výška 30 cm)
H_KRK, H_RAM, H_KYC, H_OCAS = V((0, -.088, .238)), V((.056, -.050, .205)), V((.036, -.004, .095)), V((0, .112, .148))
PERO = 7


def holub():
    obrys_material()
    SE, SE2, TM, HL, ZE, FI, ZOB, OZO, NOH = (mat("hol_" + n, c, r_) for n, c, r_ in (("seda", "#8E9DB6", .7), ("seda_sv", "#B4C0D2", .7), ("tmava", "#3B4358", .7), ("hlava", "#5D6C8A", .6), ("zelena", "#2FA787", .28), ("fialova", "#A0509E", .28), ("zobak", "#3A3A44", .5), ("ozobi", "#F6F0E6", .7), ("noha", "#EF5D60", .6)))
    OKO, ZOR, LES = mat("hol_duhovka", "#FF9A2E", .3), mat("hol_zornice", "#0B0C12", .2), mat("hol_odlesk", "#FFFFFF", .2, .8)
    ob = []
    # tělo: řezy kolmé na páteř od ocasu ke krku
    PAT = [(.150, .150, .012, .010, SE), (.118, .146, .036, .026, SE), (.070, .146, .062, .054, SE), (.010, .152, .078, .072, SE), (-.045, .170, .074, .074, SE), (-.082, .203, .056, .056, FI), (-.096, .232, .043, .043, ZE), (-.094, .262, .036, .036, HL)]
    g, n, R = Obj("Holub_telo"), 12, []
    for i, (y, z, hx, hz, m) in enumerate(PAT):
        a, b = PAT[max(0, i - 1)], PAT[min(len(PAT) - 1, i + 1)]
        t_ = V((0, b[0] - a[0], b[1] - a[1])).normalized()
        nn = V((1, 0, 0)).cross(t_)
        R.append([g.bm.verts.new(V((0, y, z)) + V((hx * math.sin(w), 0, 0)) + nn * hz * math.cos(w)) for w in (2 * math.pi * (j + .5) / n for j in range(n))])
    for i, (A, B) in enumerate(zip(R, R[1:])):
        for j in range(n):
            f = g.bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
            f.material_index = mix(g, PAT[i + 1][4] if i > 3 else SE2 if f.calc_center_median().z < .135 and i > 0 else PAT[i][4])
    g.bm.faces.new(R[0]).material_index = mix(g, SE)
    g.bm.faces.new(R[-1][::-1]).material_index = mix(g, HL)
    ob.append(obrys(srovnej(g.done()), .0034))
    # hlava s výrazem: velké oranžové oči, víčka zvlášť
    g = Obj("Holub_hlava").ball((0, -.100, .272), (.042, .047, .041), HL, 2)
    g.cyl((0, -.138, .262), (0, -.186, .249), .0125, .0025, ZOB, 6).ball((0, -.144, .270), (.0125, .0105, .0075), OZO, 1)
    for sg in (-1, 1):
        d = V((sg * .80, -.58, .12)).normalized()
        c = V((sg * .0315, -.121, .281))
        g.cyl(c, c + d * .0085, .0190, .0180, OZO, 14).cyl(c, c + d * .0100, .0158, .0150, OKO, 14).cyl(c, c + d * .0112, .0088, .0084, ZOR, 12)
        g.ball(c + d * .0112 + V((0, 0, .0048)) + d.cross(V((0, 0, 1))).normalized() * .003, (.0028,) * 3, LES, 1)
    q = v_bode(g, H_KRK)
    ob.append(obrys(q, .0032))
    for sg, st in ((1, "L"), (-1, "P")):                       # víčko: vrchlík, který se sklápí přes oko
        d = V((sg * .80, -.58, .12)).normalized()
        c = V((sg * .0315, -.121, .281)) + d * .0045
        g = Obj("Holub_vicko_" + st)
        x_ = d.cross(V((0, 0, 1))).normalized()
        F = Matrix((x_, d, x_.cross(d))).transposed()          # místní X = osa víčka, Y ven z oka, Z nahoru
        N = 10
        for r0, r1, y0, y1 in ((.0212, .0200, 0, .0085), (.0200, .0002, .0085, .0098)):
            A = [g.bm.verts.new((r0 * math.cos(math.pi * i / N), y0, r0 * math.sin(math.pi * i / N))) for i in range(N + 1)]
            B = [g.bm.verts.new((r1 * math.cos(math.pi * i / N), y1, r1 * math.sin(math.pi * i / N))) for i in range(N + 1)]
            for i in range(N):
                g.bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])).material_index = mix(g, HL)
        q = g.done()
        q.matrix_world = T4(c) @ F.to_4x4()
        ob.append(obrys(q, .0020))
    # složená křídla
    for sg, st in ((1, "L"), (-1, "P")):
        g = Obj("Holub_slozene_" + st)
        RZ = [(-.070, .185, .010, .022, SE), (-.040, .182, .017, .046, SE), (.010, .172, .018, .054, SE), (.040, .166, .017, .052, TM), (.052, .163, .016, .050, SE), (.078, .157, .014, .043, TM), (.090, .154, .013, .040, SE), (.120, .148, .010, .028, TM), (.185, .138, .005, .010, TM), (.205, .135, .001, .003, TM)]
        L = [[g.bm.verts.new((sg * (.066 - max(0, y - .02) * .28 + hx * math.sin(w)), y, z + hz * math.cos(w))) for w in (2 * math.pi * (j + .5) / 8 for j in range(8))] for y, z, hx, hz, _ in RZ]
        for i, (A, B) in enumerate(zip(L, L[1:])):
            for j in range(8):
                g.bm.faces.new((A[j], A[(j + 1) % 8], B[(j + 1) % 8], B[j])).material_index = mix(g, RZ[i][4])
        g.bm.faces.new(L[0]).material_index = mix(g, SE)
        q = v_bode(srovnat_g(g), V((sg * .060, -.060, .185)))
        ob.append(obrys(srovnej(q), .0030))
        # rozevřené křídlo: paže s krycím peřím a „ruka“ s letkami
        g = Obj("Holub_paze_" + st)
        ram, zap = V((sg * H_RAM.x, H_RAM.y, H_RAM.z)), V((sg * .190, -.085, .205))
        PRU = [(0., SE), (.35, SE), (.52, TM), (.62, SE), (.78, TM), (.88, SE), (1., SE)]
        for hor in (1, 0):
            for (a, m), (b, _) in zip(PRU, PRU[1:]):
                p = [V((ram.x, ram.y - .012 + .150 * u, ram.z + .010 * math.sin(math.pi * u) * hor - .003 * (1 - hor))) for u in (a, b)] + [V((zap.x, zap.y - .010 + .140 * u, zap.z + .010 * math.sin(math.pi * u) * hor - .003 * (1 - hor))) for u in (b, a)]
                g.bm.faces.new([g.bm.verts.new(x) for x in (p if (sg > 0) == bool(hor) else p[::-1])]).material_index = mix(g, m if hor else BILA)
        trubka(g, [ram + V((0, -.010, 0)), zap + V((0, -.008, 0))], .011, SE, 6)
        bmesh.ops.remove_doubles(g.bm, verts=g.bm.verts, dist=1e-4)
        for i in range(4):                                     # loketní letky: vykukují za krycím peřím
            u = (i + .5) / 4
            pero(g, ram.lerp(zap, u) + V((0, .085, -.010 - .0034 * (i % 2))), V((sg * .10 * u, 1, 0)), .110, .044, TM, SE2, .35)
        ob.append(obrys(v_ose_y(g, ram), .0030))
        g = Obj("Holub_letky_" + st)
        trubka(g, [zap + V((0, -.008, 0)), zap + V((sg * .070, .004, 0))], .009, SE, 6)
        for i in range(8):
            w = rad(-14 + 14.5 * i)
            d_ = V((sg * math.cos(w), math.sin(w), 0))
            dl = (.190, .196, .190, .178, .162, .146, .132, .122)[i]
            z0 = zap + V((sg * (.052 - .010 * i), -.004 + .010 * i, -.004 - .0034 * i))
            pero(g, z0, d_, dl, .034, TM if i < 7 else SE, SE2)
        for i, (a, b) in enumerate((((-.010, -.012), (.082, -.004)), ((-.006, .020), (.070, .040)))):      # krycí peří přes kořeny letek
            p = [zap + V((sg * x, y, .006 - .004 * i)) for x, y in (a, b, (b[0] * .62, b[1] + .062), (a[0], a[1] + .070))]
            deska(g, p if sg > 0 else p[::-1], .006, (SE, SE2)[i], (0, 0, 1))
        ob.append(obrys(v_ose_y(g, zap), .0024))
    # ocas: sedm per vějířem
    for i in range(PERO):
        g = Obj(f"Holub_pero{i}")
        pero(g, V((0, 0, .0016 * (3 - abs(i - 3)))), V((0, 1, 0)), .128, .040, TM, SE, konec=.30)
        q = g.done()
        q.matrix_world = T4(H_OCAS)
        ob.append(obrys(q, .0022))
    for sg, st in ((1, "L"), (-1, "P")):                       # nohy
        g = Obj("Holub_noha_" + st)
        k_ = V((sg * H_KYC.x, H_KYC.y, H_KYC.z))
        p = V((k_.x, k_.y - .012, .012))
        g.ball(k_ + V((0, .004, .004)), (.018, .024, .026), SE2, 1)
        trubka(g, [k_ + V((0, .006, -.012)), k_ + V((0, .016, -.046)), p], .0056, NOH, 6)
        for a, l in ((-32, .040), (0, .046), (32, .040), (180, .024)):
            e = p + V((math.sin(rad(a)) * l, -math.cos(rad(a)) * l, -.008))
            trubka(g, [p, e], .0045, NOH, 5)
            g.cyl(e, e + (e - p).normalized() * .009 + V((0, 0, -.003)), .0038, .0008, TMA, 5)
        ob.append(obrys(v_bode(g, k_), .0022))
    # letecké brýle pro holuba
    KRM, SKL = mat("arny_bryle", "#E2B04A", .3, metal=.6), mat("arny_sklo", "#BFE6F2", .1)
    g = Obj("Holub_bryle")
    for sg in (-1, 1):
        d = V((sg * .80, -.58, .12)).normalized()
        c, q_ = V((sg * .0315, -.121, .281)) + d * .012, d.to_track_quat("Z", "Y").to_matrix()
        for i in range(14):
            a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
            g.cyl(c + q_ @ V((.0225 * math.cos(a), .0225 * math.sin(a), 0)), c + q_ @ V((.0225 * math.cos(b), .0225 * math.sin(b), 0)), .0044, .0044, KRM, 5)
        g.poly([tuple(c + q_ @ V((x * .55, y * .55, .001))) for x, y in ((-.030, .012), (-.012, .030), (-.004, .027), (-.027, .004))], SKL)
    trubka(g, [(-.018, -.146, .284), (0, -.150, .287), (.018, -.146, .284)], .004, KRM, 5)
    trubka(g, [(.045 * math.sin(w), -.100 - .050 * math.cos(w), .284) for w in np.linspace(rad(62), rad(298), 9)], .0042, KUZE2, 5)
    q = v_bode(g, H_KRK)
    ob.append(obrys(q, .0020))
    uloz("Holub", ob)


def srovnat_g(g):
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    return g


def v_ose_y(g, c):
    """Počátek do bodu c, osy zůstávají (křídlo se otáčí kolem místní Y = dopředu)."""
    return srovnej(v_bode(g, c))


def pero(g, p, d, dl, sir, m, m2, konec=.40):
    """Pero: úzký list ve vodorovné rovině, koren m2, špička m."""
    d = V(d).normalized()
    b = V((-d.y, d.x, 0))
    B = [(0, .22), (.30, .42), (1 - konec, .50), (.94, .40), (1., .12)]
    for (u0, w0), (u1, w1) in zip(B, B[1:]):
        q = [p + d * dl * u0 - b * sir * w0, p + d * dl * u1 - b * sir * w1, p + d * dl * u1 + b * sir * w1, p + d * dl * u0 + b * sir * w0]
        for s_ in (1, -1):
            v = [g.bm.verts.new(x + V((0, 0, .0012 * s_))) for x in (q if s_ > 0 else q[::-1])]
            g.bm.faces.new(v).material_index = mix(g, m2 if u1 <= 1 - konec + 1e-6 else m)


# ============================================================================ DOPRAVNÍ LETADLO „MŇAU AIR“ (délka 24 m, rozpětí 25 m)
JK = [(1.35, -4.30, -1.02, 6.10, .13), (4.60, -2.30, -.74, 3.90, .12), (8.60, -.35, -.42, 2.75, .115), (11.60, 1.10, -.16, 1.85, .11)]
MOT = V((4.45, -4.55, -1.88))                                  # střed sání motoru


def tryskac():
    obrys_material()
    ob = []
    REZ = [(-12.05, .16, .16, -.52), (-11.85, .62, .58, -.48), (-11.35, 1.05, 1.02, -.36), (-10.55, 1.42, 1.48, -.18), (-9.45, 1.70, 1.80, -.05), (-8.0, 1.80, 1.90, 0), (-4.5, 1.82, 1.92, 0), (0., 1.82, 1.92, 0), (4.6, 1.80, 1.90, .02), (7.0, 1.52, 1.64, .24), (9.2, 1.02, 1.14, .62), (11.0, .52, .62, 1.00), (12.0, .18, .22, 1.24)]

    def bar(c, j, i):
        if j in (2, 3) and i in (18, 19, 0, 1, 2):
            return SKLO_T
        return TYR if 7 <= i <= 13 else ORA if i in (6, 14) else BILA
    g = Obj("Jet_trup")
    plast(g, REZ, bar, 20)
    # okénka, dveře, znak
    def bok(y, z, sg, d=.012):
        for a, b in zip(REZ, REZ[1:]):
            if a[0] <= y <= b[0]:
                u = (y - a[0]) / (b[0] - a[0])
                hx, hz, cz = (a[q] + (b[q] - a[q]) * u for q in (1, 2, 3))
                w = math.acos(max(-1, min(1, (z - cz) / hz)))
                i = math.floor(w / (2 * math.pi / 20) + .5)     # ploška, na které bod leží (síť je hranatá)
                w0, w1 = ((i + q) * 2 * math.pi / 20 for q in (-.5, .5))
                z0, z1, x0, x1 = cz + hz * math.cos(w0), cz + hz * math.cos(w1), hx * math.sin(w0), hx * math.sin(w1)
                return V((sg * (x0 + (x1 - x0) * (z - z0) / (z1 - z0) + d), y, z))
    def okno_(y, z, a, b, sg, m, d=.014):
        q = [bok(y + dy, z + dz, sg, d) for dy, dz in ((-a, -b * .55), (-a * .6, -b), (a * .6, -b), (a, -b * .55), (a, b * .55), (a * .6, b), (-a * .6, b), (-a, b * .55))]
        g.bm.faces.new([g.bm.verts.new(v) for v in (q if sg > 0 else q[::-1])]).material_index = mix(g, m)
    rr = random.Random(4)
    for sg in (-1, 1):
        for i in range(21):
            y = -7.9 + .70 * i
            if i in (9, 10):
                continue
            okno_(y, .42, .17, .25, sg, BILA2, .012), okno_(y, .42, .125, .20, sg, SVIT if rr.random() < .72 else SKLO_T, .020)
        for y in (-8.85, 6.75):
            for a, b, m, d in ((.43, .93, OCEL, .016), (.385, .885, BILA, .026)):      # dveře po proužcích, ať sednou na hranatý bok
                for z0, z1 in zip(np.linspace(.10 - b, .10 + b, 13), np.linspace(.10 - b, .10 + b, 13)[1:]):
                    q = [bok(y + dy, z_, sg, d) for dy, z_ in ((-a, z0), (a, z0), (a, z1), (-a, z1))]
                    g.bm.faces.new([g.bm.verts.new(v) for v in (q if sg > 0 else q[::-1])]).material_index = mix(g, ORA if m is BILA and z1 < -.35 else TYR if m is BILA and z1 < -.62 else m)
            okno_(y, .48, .12, .16, sg, SKLO_T, .036)
    ob.append(obrys(srovnej(g.done()), .030))
    g = Obj("Jet_kryt_kridla")                                 # břišní kryt
    plast(g, [(-5.6, .30, .20, -1.55), (-4.4, 1.55, .62, -1.42), (-1.5, 1.95, .80, -1.38), (1.6, 1.90, .78, -1.38), (3.6, 1.30, .50, -1.45), (4.8, .30, .16, -1.50)], TYR2, 14)
    ob.append(obrys(srovnej(g.done()), .026))
    for sg, st in ((1, "L"), (-1, "P")):
        S = lambda R: [(sg * s_, y, z, c, t) for s_, y, z, c, t in R]
        K = S(JK)
        g = Obj("Jet_kridlo_" + st)
        pr = [K[0], K[1], rez(K, sg * 4.75), rez(K, sg * 8.60), rez(K, sg * 8.75), rez(K, sg * 11.2), K[3]]
        kridlo(g, pr, lambda c, h, j: CHROM if c < .05 else BILA2 if h else BILA2, 0, .755)
        for a, b in ((0, 0), (1, 1), (3, 3), (5, 5)):
            kridlo(g, pr[a:b + 2] if a else [K[0], rez(K, sg * 1.75)], BILA2, .755, 1.)
        # závěs motoru
        x = sg * MOT.x
        z_ = rez(K, x)[2]
        deska(g, [(x, -3.9, -1.10), (x, -2.4, z_ - .02), (x, .6, z_ - .10), (x, .2, -1.05), (x, -1.6, -1.25)], .26, BILA2)
        ob.append(obrys(srovnej(g.done()), .026))
        for jm, a, b, m in (("klapka1", 1.78, 4.58, BILA), ("klapka2", 4.78, 8.58, BILA), ("kridelko", 8.78, 11.18, ORA)):
            g = Obj(f"Jet_{jm}_{st}")
            A, B = rez(K, sg * a), rez(K, sg * b)
            kridlo(g, [A, B], m, .765, 1.)
            os_ = [V((R[0], R[1] + .77 * R[3], R[2] + profil(.77, R[4])[0] * R[3] * .4)) for R in (A, B)]
            ob.append(obrys(srovnej(v_ose(g, *(os_ if sg > 0 else os_[::-1]))), .020))
        for i, (a, b) in enumerate(((2.2, 4.4), (5.0, 6.7), (6.8, 8.4))):      # brzdicí štíty na horní straně
            A, B = rez(K, sg * a), rez(K, sg * b)
            p = [V((R[0], R[1] + c * R[3], R[2] + profil(c, R[4])[0] * R[3] + .025)) for R, c in ((A, .56), (B, .56), (B, .745), (A, .745))]
            g = Obj(f"Jet_stit{i}_{st}")
            deska(g, p, .035, BILA, (0, 0, 1))
            ob.append(obrys(srovnej(v_ose(g, *((p[0], p[1]) if sg > 0 else (p[1], p[0])))), .016))
        g = Obj("Jet_winglet_" + st)
        t = K[3]
        W_ = [t, (t[0] + sg * .28, t[1] + .30, t[2] + .16, t[3] * .86, .11), (t[0] + sg * .46, t[1] + .62, t[2] + .60, t[3] * .66, .10), (t[0] + sg * .66, t[1] + 1.20, t[2] + 1.75, t[3] * .36, .09)]
        kridlo(g, W_, lambda c, h, j: BILA2 if j == 0 else ORA)
        g.ball((t[0] + sg * .30, t[1] + .32, t[2] + .16), (.07, .14, .06), SV_CER if sg > 0 else SV_ZEL, 1)
        ob.append(obrys(srovnej(g.done()), .022))
        # vodorovná ocasní plocha
        g = Obj("Jet_vodorovka_" + st)
        kridlo(g, [(sg * .55, 8.6, 1.05, 2.5, .10), (sg * 4.3, 10.3, 1.32, 1.15, .10), (sg * 4.5, 10.65, 1.34, .70, .09)], lambda c, h, j: BILA2 if c < .68 else TYR)
        ob.append(obrys(srovnej(g.done()), .022))
        # motor: gondola, větrák, obraceč
        m0 = V((x, MOT.y, MOT.z))
        N_ = 18

        def lat(g, P, ms):
            R = [[g.bm.verts.new((m0.x + r_ * math.sin(2 * math.pi * (i + .5) / N_), m0.y + y, m0.z + r_ * math.cos(2 * math.pi * (i + .5) / N_))) for i in range(N_)] for y, r_ in P]
            for (A, B), m in zip(zip(R, R[1:]), ms):
                for i in range(N_):
                    g.bm.faces.new((A[i], B[i], B[(i + 1) % N_], A[(i + 1) % N_])).material_index = mix(g, m)
        g = Obj("Jet_motor_" + st)
        lat(g, [(.95, .80), (.20, .84), (.02, .90), (-.02, .96), (.10, 1.04), (.60, 1.14), (1.30, 1.16), (1.75, 1.13), (1.75, 1.02)], [TMA, CHROM, CHROM, CHROM, BILA, BILA, ORA, TMA])
        lat(g, [(1.70, .96), (2.75, .96)], [TMA])               # mřížka obraceče, odkryje se posunem zadního krytu
        for i in range(N_):
            w = 2 * math.pi * i / N_
            for q in range(4):
                g.box(m0 + V((.985 * math.sin(w), 1.86 + .22 * q, .985 * math.cos(w))), (.26, .05, .05), ZLU, ry=math.degrees(w))
        lat(g, [(2.2, .62), (3.4, .60), (4.05, .44), (4.05, .36), (3.3, .34)], [OCEL, OCEL, OCEL, TMA])
        g.cyl(m0 + V((0, 3.4, 0)), m0 + V((0, 4.55, 0)), .30, .03, OCEL, 12)
        ob.append(obrys(srovnej(g.done()), .022))
        g = Obj("Jet_obracec_" + st)
        lat(g, [(1.77, 1.02), (1.77, 1.13), (2.4, 1.06), (3.15, .86), (3.15, .80), (1.77, .99)], [BILA, BILA, TYR, TYR, TMA])
        ob.append(obrys(srovnej(v_bode(g, m0)), .022))
        g = Obj("Jet_vetrak_" + st).cyl(m0 + V((0, .62, 0)), m0 + V((0, .70, 0)), .80, .80, TMA, N_)
        for i in range(14):
            w = 2 * math.pi * i / 14
            u, v = V((math.sin(w), 0, math.cos(w))), V((math.cos(w), 0, -math.sin(w)))
            p = [m0 + V((0, .46, 0)) + u * .24 - v * .05, m0 + V((0, .60, 0)) + u * .24 + v * .05, m0 + V((0, .62, 0)) + u * .79 + v * .16, m0 + V((0, .42, 0)) + u * .79 - v * .10]
            g.poly(p, OCEL)
        g.ball(m0 + V((0, .42, 0)), (.27, .34, .27), TMA, 2)
        for i in range(9):                                     # spirála na kuželu
            a = i * .62
            r_ = .05 + .022 * i
            g.ball(m0 + V((r_ * math.sin(a), .42 - .34 * math.sqrt(max(0, 1 - (r_ / .27) ** 2)) + .005, r_ * math.cos(a))), (.034, .018, .034), BILA, 1)
        ob.append(srovnej(v_bode(g, m0)))
        # hlavní podvozek
        n_ = V((sg * 2.45, .55, -1.35))
        g = Obj("Jet_noha_" + st).cyl(n_, n_ + V((0, 0, -1.40)), .13, .11, CHROM, 10).cyl(n_ + V((0, 0, -.1)), n_ + V((sg * -.8, -.2, -.05)), .07, .07, OCEL, 8)
        g.cyl(n_ + V((-.52, 0, -1.40)), n_ + V((.52, 0, -1.40)), .08, .08, OCEL, 8).box(n_ + V((sg * .20, 0, -.62)), (.05, .85, 1.0), BILA2)
        ob.append(obrys(v_bode(g, n_), .014))
        for j, dx in enumerate((-.36, .36)):
            c = n_ + V((dx, 0, -1.40))
            ob.append(kolo(f"Jet_kolo_{st}{j}", c, .55, .30))
    g = Obj("Jet_noha_N").cyl((0, -8.7, -1.55), (0, -8.8, -2.86), .10, .09, CHROM, 10).cyl((-.42, -8.8, -2.86), (.42, -8.8, -2.86), .06, .06, OCEL, 8)
    g.box((0, -9.02, -2.05), (.34, .10, .16), OCEL)
    for sg in (-1, 1):
        g.ball((sg * .11, -9.08, -2.05), (.075, .035, .075), SV_BIL, 1).box((sg * .42, -8.5, -1.90), (.04, 1.1, .55), BILA2)
    ob.append(obrys(v_bode(g, (0, -8.7, -1.55)), .012))
    for j, dx in enumerate((-.27, .27)):
        ob.append(kolo(f"Jet_kolo_N{j}", V((dx, -8.8, -2.86)), .42, .22))
    g = Obj("Jet_kyl")
    kridlo(g, [(1.30, 6.6, 0, 4.9, .09), (2.05, 7.7, 0, 3.75, .10), (5.75, 10.55, 0, 2.05, .10), (6.10, 11.0, 0, 1.45, .09)], lambda c, h, j: ORA if c < .74 else TYR, osa="Z")
    for sg in (-1, 1):
        tlapka(g, (sg * .172, 10.05, 3.70), (0, sg, 0), (0, 0, 1), .92, BILA)
    ob.append(obrys(srovnej(g.done()), .026))
    g = Obj("Jet_majak").ball((0, .5, 1.98), (.10, .13, .10), SV_CER, 1).ball((0, 12.02, 1.24), (.08, .06, .08), SV_BIL, 1)
    for sg in (-1, 1):
        g.ball((sg * 1.55, -4.42, -.98), (.17, .10, .13), SV_BIL, 1)
    ob.append(g.done())
    for sg, st in ((1, "L"), (-1, "P")):
        t = napis("Jet_napis_" + st, "MŇAU AIR", 1.02, (sg * 1.735, -5.05, 1.02), TYR2, (58, 0, sg * 90))
        c = bok(-5.05, 1.12, sg, .03)
        t.location = c
        ob.append(t)
    uloz("Jet", ob)


def kolo(jm, c, r_, w):
    c = V(c)
    g = Obj(jm).cyl(c + V((-w / 2, 0, 0)), c + V((w / 2, 0, 0)), r_, r_, GUMA, 16)
    for sg in (-1, 1):
        g.cyl(c + V((sg * w * .44, 0, 0)), c + V((sg * w * .56, 0, 0)), r_ * .56, r_ * .50, BILA2, 10)
        for a in range(5):
            u = V((0, math.cos(a * 2 * math.pi / 5), math.sin(a * 2 * math.pi / 5))) * r_ * .30
            g.ball(c + u + V((sg * w * .56, 0, 0)), (.02, r_ * .10, r_ * .10), TMA, 1)
    return obrys(v_bode(g, c, .02), .014)


# ============================================================================ VRTULNÍK
def vrtulnik():
    obrys_material()
    MOD, MOD2 = mat("vr_modra", "#2F6FB0", .42), mat("vr_modra_tm", "#1D4A80", .5)
    ob = []
    g = Obj("Vrt_trup")
    REZ = [(-1.72, .10, .10, .92), (-1.60, .36, .34, .94), (-1.28, .60, .60, 1.02), (-.78, .74, .78, 1.12), (-.10, .78, .84, 1.16), (.55, .70, .78, 1.18), (1.05, .44, .52, 1.30), (1.35, .22, .26, 1.42)]

    def bar(c, j, i):
        if j in (0, 1, 2) and i in (12, 13, 14, 15, 0, 1, 2, 3, 4):
            return SKLO_T
        if j == 3 and i in (2, 3, 4, 12, 13, 14):
            return SKLO_T
        return ORA if i in (6, 10) else MOD2 if i in (7, 8, 9) else MOD if j < 5 else BILA
    plast(g, REZ, bar, 16)
    plast(g, [(1.20, .20, .24, 1.42), (2.6, .13, .15, 1.50), (4.05, .075, .09, 1.58)], lambda c, j, i: BILA if j else MOD, 10)
    plast(g, [(-.35, .20, .12, 2.00), (-.05, .34, .24, 2.02), (.65, .30, .24, 1.98), (1.15, .12, .12, 1.80)], BILA, 10)
    g.cyl((0, .10, 2.15), (0, .10, 2.62), .075, .055, OCEL, 8)
    deska(g, [(0, 3.55, 1.60), (0, 4.10, 2.45), (0, 4.42, 2.45), (0, 4.20, 1.52), (0, 4.28, 1.02), (0, 4.05, 1.02), (0, 3.80, 1.46)], .05, ORA)
    deska(g, [(-.62, 3.45, 1.58), (.62, 3.45, 1.58), (.62, 3.78, 1.58), (-.62, 3.78, 1.58)], .04, BILA, (0, 0, 1))
    for sg in (-1, 1):                                         # ližiny
        trubka(g, [(sg * .82, -1.60, .22), (sg * .82, -1.42, .06), (sg * .82, 1.10, .06), (sg * .82, 1.18, .10)], .045, OCEL, 7)
        for y in (-.80, .55):
            trubka(g, [(sg * .82, y, .08), (sg * .55, y, .42), (sg * .30, y, .48)], .038, OCEL, 7)
        g.ball((sg * .30, -1.52, .66), (.07, .05, .07), SV_BIL, 1)
    g.ball((0, 1.9, 1.70), (.05, .06, .05), SV_CER, 1)
    ob.append(obrys(srovnej(g.done()), .014))
    g = Obj("Vrt_rotor").cyl((0, 0, -.05), (0, 0, .10), .10, .10, TMA, 10).ball((0, 0, .12), (.09, .09, .05), OCEL, 1)
    for i in range(3):
        a = 120 * i
        for r0, r1, m in ((.10, .34, OCEL), (.34, 2.95, TMA), (2.95, 3.45, ZLU)):
            u = Rz(a) @ V((1, 0, 0))
            g.box(u * (r0 + r1) / 2 + V((0, 0, .03)), (r1 - r0, .07 if m == OCEL else .21, .025), m, rz=a)
    ob.append(obrys(v_bode(g, (0, 0, 0)), .010))
    ob[-1].matrix_world = T4((0, .10, 2.62))
    d = disk("Vrt_disk", 3.45, "#3A3A44", "#FFC345", "Z")
    d.matrix_world = T4((0, .10, 2.65))
    ob.append(d)
    g = Obj("Vrt_vyrovnavaci").cyl((-.04, 0, 0), (.04, 0, 0), .06, .06, OCEL, 8)
    for i in range(2):
        g.box((0, 0, (.30 if i else -.30)), (.02, .09, .50), TMA).box((0, 0, (.60 if i else -.60)), (.022, .09, .12), ZLU)
    q = g.done()
    q.matrix_world = T4((.14, 4.12, 1.60))
    ob.append(obrys(q, .008))
    uloz("Vrtulnik", ob)


if __name__ == "__main__":
    globals()[sys.argv[sys.argv.index("--") + 1]]()
