"""Kino (rada 6: hashtagy v názvu) a vestibul metra (bonus: jak se počítá zhlédnutí)."""
from rady_svety import *          # noqa: F401,F403

# ============================================================================ RADA 6: noční ulice s kinem
KNO, KNO2, KVI, KVI2, KZL, KKR, KTM = (mat("k_noc", "#2C3670", .7), mat("k_noc2", "#384488", .7), mat("k_vino", "#8E2036", .75), mat("k_vino2", "#641528", .8), mat("k_zlata", "#F2BC4E", .35, metal=.5), mat("k_krem", "#FFE9C8", .8), mat("k_tma", "#171C3C", .8))
K_ZAR = mat("k_zar", "#FFC46A", .4, em=1.35)


def ram_zar(o, x0, z0, x1, z1, y, n, r_=.026):
    """Žárovky po obvodu rámu."""
    ob = 2 * (x1 - x0 + z1 - z0)
    for i in range(n):
        s = ob * i / n
        for (a, b, c, d) in ((x0, z0, x1, z0), (x1, z0, x1, z1), (x1, z1, x0, z1), (x0, z1, x0, z0)):
            l = abs(c - a) + abs(d - b)
            if s <= l:
                o.ball((a + (c - a) * s / l, y, b + (d - b) * s / l), (r_,) * 3, K_ZAR, 1)
                break
            s -= l


@kulisa("kino")
def kino():
    s = "kino"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#3B4BA6", .50)
    g = random.Random(21)
    # nebe, hvězdy, měsíc, město se světýlky
    o = Obj("k_nebe")
    for i, h in enumerate(("#7A4A9C", "#5B3F96", "#43378A", "#322E79", "#252667", "#1C1F57", "#171A4A", "#13163F")):
        o.box((0, 30, -1 + i * 3.1), (90, .1, 3.15), mat(f"k_nebe{i}", h, .95, em=.75))
    for _ in range(90):
        o.ball((g.uniform(-26, 26), 29.6, g.uniform(7, 22)), (g.uniform(.03, .08),) * 3, mat("k_hvezda", "#FFF3D2", .4, em=1.2), 1)
    D_(o.done())
    poloz(s, "mesic", -11.5, 27, 13.2, 20, 1.6)
    OK_ = [mat("k_ok1", "#FFC76A", .5, em=1.1), mat("k_ok2", "#FF9E6B", .5, em=.9), mat("k_ok3", "#8FD0FF", .5, em=.8)]
    for v, (y, hh, c) in enumerate(((22, 9, "#3A3480"), (16, 6.6, "#2B2A6B"))):
        o = Obj(f"k_mesto{v}")
        m = mat(f"k_mes{v}", c, .9)
        for i in range(17):
            x, b, h = -20 + i * 2.5 + g.uniform(-.4, .4), g.uniform(1.7, 2.5), hh * g.uniform(.55, 1.)
            o.box((x, y, h / 2), (b, 1, h), m), o.box((x, y, h + .1), (b * .6, .7, .3), m)
            for a in range(int(h / .9)):
                for q in range(3):
                    if g.random() < .5:
                        o.box((x + (q - 1) * b * .28, y - .52, .8 + a * .85), (.26, .03, .38), g.choice(OK_))
        D_(o.done())
    # chodník, obrubník, ulice
    o = Obj("k_zem")
    for i in range(-11, 13):
        for j in range(-7, 4):
            o.box((i * .9, j * .9, -.03), (.875, .875, .06), KNO if (i * 3 + j * 5) % 4 else KNO2)
    D_(o.done(.012))
    o = Obj("k_koberec")
    o.box((0, -.4, .008), (1.72, 7.0, .016), KVI), o.box((-.80, -.4, .010), (.06, 7.0, .018), KZL), o.box((.80, -.4, .010), (.06, 7.0, .018), KZL)
    D_(o.done())
    # průčelí: vínová zeď se zlatými žebry, tmavý sokl, stupňovitá koruna
    o = Obj("k_dum")
    for x0, x1 in ((-9.4, -1.42), (1.42, 10.4)):
        o.box(((x0 + x1) / 2, 3.4, 1.9), (x1 - x0, .8, 3.8), KVI), o.box(((x0 + x1) / 2, 2.97, .28), (x1 - x0, .10, .56), KTM), o.box(((x0 + x1) / 2, 2.96, .59), (x1 - x0, .12, .05), KZL)
    o.box((0, 3.4, 3.2), (2.9, .8, 1.3), KVI), o.box((.5, 3.4, 3.88), (19.8, .95, .16), KZL)
    for i, (b, z) in enumerate(((6.4, 4.4), (4.8, 5.2), (3.2, 5.9))):
        o.box((0, 3.45, z), (b, .7, .95 - .12 * i), (KVI, KVI2, KVI)[i]), o.box((0, 3.42, z + .46 - .05 * i), (b + .14, .8, .08), KZL)
    for x in (-3.05, -2.5, 2.5, 3.05):
        o.box((x, 3.05, 4.4), (.10, .10, .9), KZL)
    for i in range(35):                                             # svislá žebra ve zdi
        x = -9.2 + i * .575
        if abs(x) > 1.6:
            o.box((x, 2.985, 2.2), (.045, .05, 3.1), KVI2)
    D_(o.done(.012))
    # neonové obrysy koruny a písmena KINO
    for i, (b, z, h) in enumerate(((3.05, 4.02, .92), (2.28, 4.86, .80))):
        D_(trubka(f"k_neon{i}", [(-b, 3.02, z), (-b, 3.02, z + h), (b, 3.02, z + h), (b, 3.02, z)], .022, mat(f"k_neo{i}", ("#FF4F7E", "#58C7FF")[i], .4, em=1.3)))
    for i, c in enumerate("KINO"):
        napis_do(s, f"k_kino{i}", c, .92, mat("k_pis", "#FFE3A0", .4, em=1.15), -1.17 + i * .82, 2.96, 5.22, hl=.06)
    # vchod: opona s mezerou, tma za ní
    o = Obj("k_vchod")
    o.box((0, 4.6, 1.3), (3.2, .1, 2.8), mat("k_cerno", "#0B0A16", .95)), o.box((0, 3.9, 2.66), (3.0, 1.4, .1), KTM), o.box((-1.42, 3.05, 1.25), (.16, .24, 2.5), KZL), o.box((1.42, 3.05, 1.25), (.16, .24, 2.5), KZL), o.box((0, 3.05, 2.50), (3.0, .24, .14), KZL)
    for sx in (-1, 1):
        for i in range(8):
            u = i / 7
            x = sx * (1.30 - .98 * u)
            o.cyl((x + sx * .12 * u, 3.32 + .05 * (i % 2), 0), (x, 3.32 + .05 * (i % 2), 2.46), .085, .075, (KVI, mat("k_opona", "#C0283C", .7))[i % 2], 7)
    D_(o.done())
    # markýza: svítící tabule vpředu, žárovky zespodu
    o = Obj("k_markyza")
    o.box((0, 2.28, 3.15), (5.3, 1.42, 1.18), KVI2), o.box((0, 2.24, 3.79), (5.5, 1.56, .10), KZL), o.box((0, 2.24, 2.52), (5.5, 1.56, .10), KZL)
    for i in range(11):
        for j in range(3):
            o.ball((-2.45 + i * .49, 1.72 + j * .46, 2.455), (.048, .048, .038), K_ZAR, 1)
    for x in (-2.68, 2.68):
        o.box((x, 2.28, 3.15), (.04, 1.2, .96), mat("k_bok", "#FFE8B8", .6, em=.7))
    D_(o.done(.01))
    displej(s, "markyza", 0, 1.545, 3.15, 5.24, 1.11, .02, svit="#FFE9BE", sila=.95, ob=("markyza", dict(r1="KOČKA", r2="#VIRAL")))
    D_(lampa("k_mark_s", "AREA", (0, 1.9, 2.44), (0, 1.2, 0), 90, "#FFC988", size=2.6))
    # pokladna vlevo
    o = Obj("k_pokl")
    x, y = -2.85, 2.25
    o.cyl((x, y, 0), (x, y, 1.02), .66, .66, KVI, 8), o.cyl((x, y, 0), (x, y, .12), .71, .71, KTM, 8), o.cyl((x, y, 1.02), (x, y, 1.09), .76, .76, KZL, 8), o.cyl((x, y, 2.05), (x, y, 2.18), .76, .76, KZL, 8), o.cyl((x, y, 2.18), (x, y, 2.40), .62, .30, KVI, 8)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        o.cyl((x + .62 * math.cos(a), y + .62 * math.sin(a), 1.05), (x + .62 * math.cos(a), y + .62 * math.sin(a), 2.08), .035, .035, KZL, 6), o.ball((x + .72 * math.cos(a), y + .72 * math.sin(a), 2.01), (.04,) * 3, K_ZAR, 1)
    o.ball((x, y, 1.98), (.08, .08, .06), S_TEPLE, 1)
    D_(o.done(.008)), D_(lampa("k_pokl_s", "POINT", (x, y - .1, 1.85), (0, 0, 0), 14, "#FFC07A", shadow_soft_size=.1))
    napis_do(s, "k_vst", "VSTUPENKY", .15, KKR, x, y - .70, .60, hl=.012)
    # vitríny: tři široká videa a jedno na výšku
    for i, (x, b, h, zz) in enumerate(((3.40, 1.44, .81, 1.96), (5.04, 1.44, .81, 1.96), (6.68, 1.44, .81, 1.96), (8.90, .82, 1.45, 1.84))):
        o = Obj(f"k_vit{i}")
        ram(o, x - b / 2 - .06, zz - h / 2 - .06, x + b / 2 + .06, zz + h / 2 + .06, 2.93, .10, .10, KZL), ram_zar(o, x - b / 2 - .06, zz - h / 2 - .06, x + b / 2 + .06, zz + h / 2 + .06, 2.865, 26 if i < 3 else 28, .020)
        D_(o.done())
        displej(s, f"pl{i}", x, 2.955, zz, b, h, .01, svit="#FFE2C0", sila=.55, ob=("plakat_kina", (dict(jm="silvestr", nazev="SILVESTR V SEDM RÁNO"), dict(jm="stavba", nazev="PŘEDSEVZETÍ NA STAVBĚ"), dict(jm="taxi2", nazev="KAPR JEDE TAXÍKEM"), dict(jm="postel2", nazev="KOČKA|#VIRAL|#FYP|#CAT", w_=560, h=994))[i]))
    o = Obj("k_dnes")                                               # nadpis nad vitrínami
    o.box((5.04, 2.93, 3.05), (3.5, .12, .52), KTM), ram_zar(o, 3.29, 2.79, 6.79, 3.31, 2.865, 44, .022), o.box((8.90, 2.93, 3.05), (1.6, .12, .52), KTM), ram_zar(o, 8.10, 2.79, 9.70, 3.31, 2.865, 24, .022)
    D_(o.done(.01))
    napis_do(s, "k_dnes1", "DLOUHÁ VIDEA", .30, mat("k_pis", "#FFE3A0", .4, em=1.15), 5.04, 2.86, 3.05, hl=.01), napis_do(s, "k_dnes2", "SHORTS", .28, mat("k_pis", "#FFE3A0", .4, em=1.15), 8.90, 2.86, 3.05, hl=.01)
    # zlaté sloupky se šňůrou, lampy, zmrzlinárna, zeleň
    o = Obj("k_sloupky")
    for sx in (-1, 1):
        for yy in (1.15, -.35, -1.85):
            o.cyl((sx * 1.12, yy, 0), (sx * 1.12, yy, .04), .15, .13, KZL, 14), o.cyl((sx * 1.12, yy, .04), (sx * 1.12, yy, .88), .026, .026, KZL, 8), o.ball((sx * 1.12, yy, .92), (.055,) * 3, KZL, 1)
    D_(o.done())
    for sx in (-1, 1):
        for j, (a, b) in enumerate(((1.15, -.35), (-.35, -1.85))):
            D_(trubka(f"k_snura_{sx}{j}", [(sx * 1.12, a + (b - a) * q / 8, .84 - .9 * (q / 8) * (1 - q / 8)) for q in range(9)], .030, mat("k_opona", "#C0283C", .7)))
    o = Obj("k_lampy")
    for x, yy in ((-4.75, .9),):
        o.cyl((x, yy, 0), (x, yy, .30), .16, .11, KTM, 8), o.cyl((x, yy, .30), (x, yy, 2.9), .05, .04, KTM, 8), o.cyl((x - .35, yy, 2.85), (x + .35, yy, 2.85), .03, .03, KTM, 6)
        for q in (-.38, .38):
            o.ball((x + q, yy, 2.72), (.15, .15, .17), mat("k_koule", "#FFD79A", .4, em=1.25), 1), o.cyl((x + q, yy, 2.86), (x + q, yy, 2.93), .10, .04, KTM, 8)
    D_(o.done())
    for i, (x, yy) in enumerate(((-4.75, .9), (3.6, 1.7))):
        D_(lampa(f"k_lampa{i}", "POINT", (x, yy - .3, 2.6), (0, 0, 0), 60, "#FFC078", shadow_soft_size=.2))
    poloz(s, "zmrzlina", -8.0, 2.35, 0, -72, .95), poloz(s, "kos", 2.35, 2.35, 0, 0, 1.0, obarvi=nabarvi("#3F57B8", .8)), poloz(s, "strom", 1.98, 2.55, 0, 0, .95), poloz(s, "strom", -1.95, 2.60, 0, 60, .95), poloz(s, "popcorn", -3.10, 1.66, 1.09, 0, 1.15)
    zarovky(s, [(-9.0, 1.2, 3.7), (-4.75, .9, 3.05), (-2.7, 1.5, 3.75)], .16), zarovky(s + "_b", [(2.75, 1.7, 3.80), (5.6, 1.7, 3.62), (10.0, 2.5, 3.8)], .16, cil=s)
    D_(lampa("k_klic", "AREA", (-3.4, -4.6, 3.6), (0, .5, 1.1), 430, "#FFDDB8", size=2.0, shape="DISK")), D_(lampa("k_modra", "AREA", (5.2, -2.6, 4.2), (.6, 1.0, 1.0), 260, "#6F86FF", size=2.0, shape="DISK")), D_(lampa("k_vitriny", "AREA", (5.8, -.6, 3.4), (5.8, 3.0, 1.5), 130, "#FFD0A0", size=2.4))
    D_(lampa("k_vypln", "AREA", (3.4, -4.4, 2.3), (-.4, .3, 1.35), 250, "#FFD6B0", size=1.8, shape="DISK")), D_(lampa("k_vit_klic", "AREA", (3.0, -3.4, 3.0), (5.6, 1.2, 1.2), 230, "#FFDDB8", size=1.6, shape="DISK")), D_(lampa("k_cukr", "AREA", (-5.0, -4.3, 2.4), (-6.2, .2, 1.3), 170, "#FFE0C0", size=1.5, shape="DISK"))


@cache
def HASH():
    """Obří svítící # z desek se žárovkami; počátek ve středu, výška 1,5."""
    o = Obj("hash")
    m = mat("hash_c", "#E5383B", .5)
    for x in (-.26, .26):
        o.box((x, 0, 0), (.20, .22, 1.50), m, ry=10)
        for i in range(7):
            z = -.63 + i * .21
            o.ball((x + z * math.tan(math.radians(10)), -.12, z), (.042,) * 3, K_ZAR, 1)
    for z in (-.27, .27):
        o.box((0, 0, z), (1.30, .20, .20), m)
        for i in range(6):
            o.ball((-.55 + i * .22, -.12, z), (.042,) * 3, K_ZAR, 1)
    return vlastni(pevne(o.done(.02)))


@cache
def HASHIK(i):
    """Malý # do ruky (výška .30)."""
    o = Obj(f"hashik{i}")
    m = mat(f"hashik{i % 4}", ("#E5383B", "#FFC53D", "#2EC4B6", "#8C6BFF")[i % 4], .55)
    for x in (-.052, .052):
        o.box((x, 0, 0), (.042, .06, .30), m, ry=10)
    for z in (-.055, .055):
        o.box((0, 0, z), (.26, .056, .042), m)
    return vlastni(pevne(o.done(.008)))


@cache
def OCI():
    """Dvě svítící kočičí oči ve tmě za oponou."""
    o = Obj("oci")
    for x in (-.075, .075):
        o.ball((x, 0, 0), (.052, .02, .040), mat("oci_z", "#FFD23F", .4, em=1.3), 2), o.ball((x, -.018, 0), (.010, .01, .034), CERNA, 1)
    return vlastni(pevne(o.done()))


@cache
def STOJAN(jm):
    """Tabule před kinem s vlastní obrazovkou; počátek u země, líc −Y."""
    o = Obj(jm)
    o.box((0, .03, .72), (.98, .05, 1.30), KZL), o.box((-.40, .20, .36), (.05, .30, .05), DREVO2), o.box((.40, .20, .36), (.05, .30, .05), DREVO2), o.box((-.40, .30, .34), (.05, .05, .70), DREVO2, rx=14), o.box((.40, .30, .34), (.05, .05, .70), DREVO2, rx=14)
    a = pevne(o.done(.012))
    me = bpy.data.meshes.new(jm + "_f")
    me.from_pydata([(-.44, -.002, .13), (.44, -.002, .13), (.44, -.002, 1.23), (-.44, -.002, 1.23)], [], [(0, 1, 2, 3)])
    me.materials.append(klic(jm + "_klic", "#7FA79E", .25))
    f = bpy.data.objects.new(jm + "_f", me)
    sc.collection.objects.link(f)
    vlastni(a, f)
    obrazovka(jm, f, [(-.44, -.004, 1.23), (.44, -.004, 1.23), (.44, -.004, .13), (-.44, -.004, .13)])
    return a, f


@cache
def PODIUM(j):
    """Stupínek pod tabuli."""
    o = Obj(f"podium{j}")
    o.box((0, .12, .24), (1.30, .74, .48), KVI2), o.box((0, .12, .50), (1.38, .82, .05), KZL)
    return vlastni(pevne(o.done(.012)))


@cache
def BEDNA_POPIS():
    """Bedýnka POPISEK s otvorem nahoře."""
    o = Obj("popis")
    for y in (-.27, .27):
        for i in range(3):
            o.box((0, y, .12 + i * .20), (.98, .045, .185), DREVO3 if i % 2 else DREVO)
    for x in (-.47, .47):
        for i in range(3):
            o.box((x, 0, .12 + i * .20), (.045, .54, .185), DREVO if i % 2 else DREVO3)
    for x in (-.46, .46):
        for y in (-.26, .26):
            o.box((x, y, .31), (.075, .075, .64), DREVO2)
    o.box((0, 0, .03), (.92, .52, .04), DREVO2), o.box((0, -.30, .33), (.80, .02, .26), KKR)
    q = text("popis_t", "POPISEK", .175, KTM, .002)
    q.matrix_world = T((0, -.318, .33))
    return vlastni(spoj_do(pevne(o.done(.008)), q))


# ============================================================================ BONUS: vestibul metra
MBI, MZE, MZE2, MZL, MSE, MSE2, MTM = (mat("m_bila", "#F4F6EE", .45), mat("m_zelena", "#2FA36B", .55), mat("m_zelena2", "#1E7A52", .6), mat("m_zluta", "#FFC928", .6), mat("m_seda", "#C6CEC9", .75), mat("m_seda2", "#D7DED8", .75), mat("m_tma", "#1D2B2A", .7))
M_SV = mat("m_svit", "#F4FFF2", .4, em=1.15)


@kulisa("metro")
def metro():
    s = "metro"
    D_ = lambda *o: do_sady(s, *o)
    svet(s, "#E4F4EC", .42)
    o = Obj("m_zem")
    for i in range(-10, 11):
        for j in range(-7, 5):
            o.box((i * .8, j * .8, -.03), (.785, .785, .06), MSE if (i + j) % 2 else MSE2)
    o.box((0, .35, .008), (15, .22, .02), MZL)
    for i in range(74):
        o.cyl((-7.4 + i * .2, .35, .018), (-7.4 + i * .2, .35, .034), .045, .035, mat("m_zluta2", "#E8AE14", .6), 6)
    D_(o.done(.006))
    # zadní stěna z obkladaček se zeleným pásem a obloukem do nástupiště
    o = Obj("m_zed")
    for j in range(17):
        z = .11 + j * .215
        for i in range(37):
            x = -7.4 + i * .41 + (.205 if j % 2 else 0)
            r_ = math.hypot(x / 1.95, max(0., z - 1.55) / 1.25)
            if (z < 1.6 and abs(x) < 2.06) or (z >= 1.55 and r_ < 1.05):
                continue
            o.box((x, 3.3, z), (.398, .06, .203), MZE if j in (5, 6) else MZE2 if j in (4, 7) else MBI)
    for i in range(15):                                             # ostění oblouku
        a, b = math.pi * i / 14, math.pi * (i + 1) / 14
        if i < 14:
            q = lambda u, r1, r2: (r1 * math.cos(u), 3.20, 1.55 + r2 * math.sin(u))
            o.poly([q(a, 1.92, 1.22), q(a, 2.14, 1.44), q(b, 2.14, 1.44), q(b, 1.92, 1.22)], MZE if i % 2 else MBI)
    for sx in (-1, 1):
        for i in range(5):
            o.box((sx * 2.03, 3.22, .155 + i * .31), (.22, .08, .305), MBI if i % 2 else MZE)
    D_(o.done())
    o = Obj("m_zadek")
    for x0, x1 in ((-7.6, -2.0), (2.0, 7.6)):
        o.box(((x0 + x1) / 2, 3.42, 1.85), (x1 - x0, .06, 3.7), mat("m_spara", "#A9BDB2", .9))
    o.box((0, 3.42, 3.30), (4.2, .06, .9), mat("m_spara", "#A9BDB2", .9))
    # nástupiště za obloukem a stojící vlak
    o.box((0, 5.4, -.03), (7, 4.0, .06), MSE), o.box((0, 6.1, .012), (7, .14, .02), MZL), o.box((0, 9.2, 2.0), (9, .1, 4.2), mat("m_tunel", "#24413A", .9)), o.box((0, 6.3, 3.5), (8, 6, .1), mat("m_tunel", "#24413A", .9))
    o.box((0, 7.3, 1.30), (7.4, 1.5, 2.3), mat("m_vlak", "#E5383B", .45)), o.box((0, 6.53, .62), (7.4, .06, .20), MBI), o.box((0, 6.53, 2.30), (7.4, .06, .16), MBI)
    for i in range(5):
        x = -2.9 + i * 1.45
        o.box((x, 6.52, 1.55), (.95, .05, .80), mat("m_vokno", "#FFE9B0", .5, em=.95)) if i % 2 == 0 else (o.box((x, 6.52, 1.30), (.95, .05, 1.75), mat("m_dvere", "#C6282B", .45)), o.box((x - .22, 6.49, 1.6), (.30, .04, .72), mat("m_vokno", "#FFE9B0", .5, em=.95)), o.box((x + .22, 6.49, 1.6), (.30, .04, .72), mat("m_vokno", "#FFE9B0", .5, em=.95)), o.box((x, 6.485, 1.30), (.03, .03, 1.75), MTM))
    o.box((0, 5.2, 3.32), (2.6, .20, .06), M_SV)
    D_(o.done(.01)), D_(lampa("m_nast", "AREA", (0, 5.1, 3.2), (0, 5.6, 0), 130, "#FFF3D8", size=2.6))
    # strop s trámy a zářivkami
    o = Obj("m_strop")
    o.box((0, -1.2, 3.86), (15.4, 9.6, .10), mat("m_strop", "#E9F0E6", .8))
    for y in (2.5, .8, -.9, -2.6):
        o.box((0, y, 3.72), (15.4, .22, .22), MZE2)
    for x in (-4.2, -1.4, 1.4, 4.2):
        o.box((x, 1.65, 3.70), (1.7, .16, .06), M_SV), o.box((x, -.05, 3.70), (1.7, .16, .06), M_SV)
    for sx in (-1, 1):
        o.box((sx * 7.6, -1, 1.9), (.1, 9, 3.9), MBI), o.box((sx * 7.53, -1, 1.29), (.05, 9, .44), MZE)
    D_(o.done(.01))
    for i, x in enumerate((-4.2, -1.4, 1.4, 4.2)):
        D_(lampa(f"m_zar{i}", "AREA", (x, .8, 3.55), (x, .6, 0), 52, "#F2FFF0", size=1.5))
    # turnikety se zábradlím
    for x in (-1.32, -.12, 1.08):
        poloz(s, "turniket", x, 1.62, 0, 0, 1.0)
    D_(svisle("m_zabradli", [((sx * a, 1.62, 0), (sx * a, 1.62, 1.0)) for sx in (-1, 1) for a in (2.1, 3.2, 4.3)] + [((sx * 2.0, 1.62, z), (sx * 4.4, 1.62, z)) for sx in (-1, 1) for z in (.5, 1.0)], .030, KOV))
    # tabule na stropě, obrazovka na zdi, mapa tratí
    o = Obj("m_zaves")
    for x in (-1.0, 1.0):
        o.cyl((x, 1.45, 3.05), (x, 1.45, 3.80), .025, .025, MTM, 6)
    D_(o.done())
    displej(s, "cedule", 0, 1.38, 2.72, 2.60, .62, .05, m=MTM, svit="#FFC98A", sila=.45, ob=("cedule", dict(r1="ZHLÉDNUTÍ")))
    displej(s, "platno", 4.70, 3.20, 1.98, 2.30, 1.294, .04, m=MTM, svit="#C9E2FF", sila=.8, ob=("prehravac", dict(u=6.2, zhl=75_000_000)))
    D_(lampa("m_platno_s", "AREA", (4.7, 3.0, 1.9), (4.7, 0, .9), 16, "#CFE4FF", size=1.6))
    o = Obj("m_mapa")
    o.box((-4.6, 3.24, 1.95), (2.2, .05, 1.35), MBI), ram(o, -5.7, 1.27, -3.5, 2.63, 3.22, .07, .07, MTM)
    D_(o.done())
    for i, (c, B) in enumerate((("#E5383B", [(-5.5, 1.5), (-5.0, 1.5), (-4.5, 2.0), (-3.7, 2.0)]), ("#2F7FE0", [(-5.5, 2.4), (-4.9, 2.4), (-4.2, 1.7), (-3.7, 1.7)]), ("#FFB627", [(-5.2, 1.4), (-5.2, 2.1), (-4.8, 2.45), (-3.7, 2.45)]))):
        D_(trubka(f"m_trat{i}", [(x, 3.20, z) for x, z in B], .024, mat(f"m_tr{i}", c, .6)))
        o = Obj(f"m_zast{i}")
        for x, z in B:
            o.cyl((x, 3.19, z), (x, 3.165, z), .055, .055, MBI, 10), o.cyl((x, 3.18, z), (x, 3.16, z), .035, .035, MTM, 10)
        D_(o.done())
    # lavička před plátnem, automat, koš, rostliny
    o = Obj("m_lavice")
    for i in range(4):
        o.box((4.7, 1.62 + i * .13, .46), (2.3, .115, .05), DREVO3 if i % 2 else DREVO)
    for x in (3.8, 5.6):
        o.box((x, 1.82, .22), (.08, .46, .44), MTM)
    D_(o.done(.01))
    o = Obj("m_automat")
    o.box((-6.55, 2.62, 1.05), (1.0, .8, 2.1), MZE), o.box((-6.55, 2.20, 1.45), (.72, .04, .60), mat("m_vokno", "#FFE9B0", .5, em=.95)), o.box((-6.55, 2.20, .70), (.72, .04, .16), MTM), o.box((-6.55, 2.62, 2.16), (1.08, .88, .10), MZL)
    for i in range(6):
        o.box((-6.80 + (i % 3) * .25, 2.17, 1.0 - .13 * (i // 3)), (.16, .03, .08), (CERVENA, ZLUTA, TYRKYS)[i % 3])
    D_(o.done(.012))
    napis_do(s, "m_jizd", "JÍZDENKY", .13, BILA, -6.55, 2.19, 1.90, hl=.01), napis_do(s, "m_stanice", "STANICE ZHLÉDNUTÍ", .30, MZE2, 0, 3.24, 3.16, hl=.02)
    poloz(s, "kos", 2.75, 2.7, 0, 0, 1.0), poloz(s, "monstera", 6.7, 2.4, 0, 0, 1.15), poloz(s, "monstera", -3.0, 2.75, 0, 80, .95), poloz(s, "kytara", -2.62, 2.92, .52, 0, 1.0, rx=80)
    D_(lampa("m_klic", "AREA", (-3.2, -4.2, 3.4), (0, .5, 1.1), 330, "#FFF4DE", size=2.0, shape="DISK")), D_(lampa("m_vypln", "AREA", (4.4, -3.2, 2.8), (.3, .6, 1.0), 110, "#D8F0FF", size=2.0, shape="DISK")), D_(lampa("m_prava", "AREA", (4.6, -2.4, 2.9), (3.6, 2.6, 1.4), 210, "#FFEBD2", size=1.8, shape="DISK"))


@cache
def KALENDAR24():
    """Starý kalendář 2024 s pavučinou."""
    o = Obj("kal24")
    o.box((0, 0, .26), (.44, .05, .52), PAPIR), o.box((0, 0, .47), (.44, .055, .10), CERVENA)
    a = pevne(o.done(.01))
    q = text("kal24_t", "2024", .15, CERNA, .004)
    q.matrix_world = T((0, -.030, .25))
    P = [(.22 - .20 * math.cos(math.radians(v)), -.034, .52 - .20 * math.sin(math.radians(v))) for v in (0, 30, 60, 90)]
    L = [trubka(f"kal24_p{i}", [(.22, -.034, .52), p], .003, MSE) for i, p in enumerate(P)]
    L += [trubka(f"kal24_r{j}", [tuple(V((.22, -.034, .52)).lerp(V(p), j)) for p in P], .003, MSE) for j in (.4, .7, .95)]
    return vlastni(spoj_do(a, q, *L))


@cache
def KLIKR():
    """Ruční počítadlo pro robota."""
    o = Obj("klikr")
    o.box((0, 0, 0), (.16, .07, .12), KOV), o.box((0, -.037, .01), (.12, .01, .05), CERNA), o.cyl((.05, 0, .06), (.05, 0, .10), .022, .022, CERVENA, 8)
    return vlastni(pevne(o.done(.015)))
