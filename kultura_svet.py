"""
Svět pro „Vánoce napůl“ (tři díly o rozdílech Česko × Španělsko): prosklený byt z „Guláše od Ježíška“ rozříznutý neonovou čárou v rovině x = 0.
Vlevo (x < 0) Česko: prkna, stromek, zasněžené noční město. Vpravo (x > 0) Španělsko: dlaždice, palma, moře při západu slunce. Gauč, koberec i dlouhý stůl leží přesně na čáře.
Čára běží po podlaze, přes gauč, po okně a zpátky po stropě. Předlohy (terasy u moře, azulejos, palmy, bílé vesnice) jen pro tvary a barvy, vše je vymodelované znovu.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "kultura_out"))
import gulas_scena as GS          # noqa: E402 – pomůcky pro režii (pózy, bublina, jiskry, vlasy čepic)
from gulas_scena import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402

random.seed(6)
rn = np.random.default_rng(6)

# ============================================================================ herci: česká rodina už je načtená, španělská je tatáž v létě
for n_ in ("Jarpos", "Marmodl"):
    nacti(n_)
    if "Studio" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["Studio"])
JS, MS = Muz("Jarpos"), Muz("Marmodl")
MIRY.update({JS: MIRY[J], MS: MIRY[M]})


def vlastni(q, barvy):
    """Postava dostane vlastní kopie materiálů a v nich nové barvy {část jména: barva}."""
    for o in (q.body, q.face):
        o.data = o.data.copy() if o.data.users > 1 else o.data
        for i, m in enumerate(o.data.materials):
            for c, h in barvy.items():
                if m and c in m.name:
                    m2 = bpy.data.materials.get(f"{q.arm.name}_{c}") or m.copy()
                    m2.name = f"{q.arm.name}_{c}"
                    b_ = bsdf(m2).inputs["Base Color"]
                    for l in list(b_.links):
                        m2.node_tree.links.remove(l)
                    b_.default_value = srgb(h)
                    o.data.materials[i] = m2


for q_ in (JS, MS):                                            # 06 podpovrchový rozptyl i pro letní rodinu
    for o in (q_.body, q_.face):
        for m in o.data.materials:
            if m and "kuze" in m.name:
                bsdf(m).inputs["Subsurface Weight"].default_value, bsdf(m).inputs["Subsurface Scale"].default_value = .22, .018
                bsdf(m).inputs["Subsurface Radius"].default_value = (1., .35, .2)


def sund_bryle(q, kam_):
    """Sluneční brýle z hlavy posune (kam_ = posun a náklon) nebo je smaže (None)."""
    for o in (q.body,):                                        # v obličeji mají stejnou černou zornice, na ty nesahat
        ix = [i for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0] == "muz_cerna"]
        vs = {v for p in o.data.polygons if p.material_index in ix for v in p.vertices}
        if not vs:
            continue
        if kam_ is None:
            b_ = bmesh.new()
            b_.from_mesh(o.data)
            bmesh.ops.delete(b_, geom=[f for f in b_.faces if f.material_index in ix], context="FACES")
            b_.to_mesh(o.data)
            b_.free()
            continue
        P_ = np.array([o.data.vertices[i].co for i in vs])
        c, (d, nak) = V(P_.mean(0)), kam_
        klic = o.data.shape_keys.key_blocks if o.data.shape_keys else ()
        for i in vs:
            n = c + V(d) + Rx(nak) @ (o.data.vertices[i].co - c)
            dl = n - o.data.vertices[i].co
            o.data.vertices[i].co = n
            for kb in klic:
                kb.data[i].co = kb.data[i].co + dl


# ============================================================================ co z původního bytu ve filmu není
def rez(o, strana, x0=0.):
    """Smaže stěny s těžištěm na dané straně čáry (+1 = vpravo)."""
    b_ = bmesh.new()
    b_.from_mesh(o.data)
    bmesh.ops.delete(b_, geom=[f for f in b_.faces if (f.calc_center_median().x - x0) * strana > 0], context="FACES")
    b_.to_mesh(o.data)
    b_.free()


rez(O["B_podlaha"], 1, .06)
rez(O["B_parapet"], 1, -.12)
for n_ in ("M_mesto", "M_obloha"):                             # domy a obloha na hranici se uříznou rovinou, ne po stěnách
    b_ = bmesh.new()
    b_.from_mesh(O[n_].data)
    bmesh.ops.bisect_plane(b_, geom=[*b_.verts, *b_.edges, *b_.faces], plane_co=(-.03, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    b_.to_mesh(O[n_].data)
    b_.free()
PRYC = [o for o in BYT if o.name.split("_")[0] in ("K", "J") or o.name.split(".")[0] in ("O_koberec", "O_stolek", "N_stastny", "N_vesely", "N_st_zar", "N_gulas", "N_gul_zar", "N_draty", "M_cedule", "B_obrazky", "O_lampa", "O_polstare")] + [O["N_hvezda.001"], O["N_ocas.001"]]
PRYC += [o for o in VYV if o.location.x + o.bound_box[0][0] > 0]
for o in GAUC:
    o.location.x = -SOX                                        # gauč přesně na čáru
strom(-1.78, .62)
DARKY.location.x, DARKY.location.y = -4.0, .72

# ============================================================================ Španělsko: podlaha, stěna, gauč a koberec napůl
DLA = [povrch(mat(f"e_dlazba{i}", c, .2), 8, barva=.14, relief=.03, drs=(.08, .22)) for i, c in enumerate(("#B9562F", "#A94A27", "#C5663A"))]
SPAR, AZU, AZB = mat("e_spara", "#5E2C1A"), mat("e_azulejo", "#1F5FC0", .16), mat("e_azulejo_b", "#F6EFDF", .2)
ZEDE = povrch(mat("e_zed", "#E8AE52"), 14, barva=.08, relief=.2)
g = Obj("E_dlazba").box((2.55, -1.3, -.03), (5.02, 7.8, .05), SPAR)
for i in range(16):
    for j in range(26):
        x, y = .045 + .315 * i, YP + .315 * j
        g.poly([(x, y, .001), (x + .305, y, .001), (x + .305, y + .305, .001), (x, y + .305, .001)], DLA[random.randrange(3)])
        if i and (i + j) % 2 == 0:                             # modrobílá kosočtvercová vložka v rozích
            c = V((x - .005, y - .005, .0024))
            g.poly([c + V(q) for q in ((-.062, 0, 0), (0, -.062, 0), (.062, 0, 0), (0, .062, 0))], AZU).poly([c + V(q) for q in ((-.030, 0, .001), (0, -.030, .001), (.030, 0, .001), (0, .030, .001))], AZB)
g.done()
sten = O["B_steny"]
sten.data.materials.append(ZEDE)
for f in sten.data.polygons:
    if f.center.x > 4.9:
        f.material_index = len(sten.data.materials) - 1
GAUE = povrch(mat("e_gauc", "#D9732F"), 60, barva=.06, relief=.35)
GAUE2 = mat("e_gauc_st", "#A84F1C")
for o in GAUC[:2]:
    ob_ = o.data.materials.pop()                               # obrys musí zůstat poslední, plášť si ho bere podle pořadí
    zam = {i: (GAUE if m.name.startswith("b_gauc") and "st" not in m.name else GAUE2) for i, m in enumerate(o.data.materials) if m and m.name.startswith("b_gauc")}
    for i, m in zam.items():
        o.data.materials.append(m)
        for f in o.data.polygons:
            if f.material_index == i and f.center.x - SOX > 0:
                f.material_index = len(o.data.materials) - 1
    o.data.materials.append(ob_)
    o.modifiers["Obrys"].material_offset = len(o.data.materials) - 1
CERV, ZLUT = mat("e_cervena", "#D21F2B", .7), mat("e_zluta", "#FFC21E", .6)
g = Obj("O_polstar_cz").box((-.86, SOY + .10, .66), (.36, .11, .36), CER, rz=24, rx=-14)
POLC = obrys(g.done(.045), .005)
g = Obj("O_polstar_es")                                        # pruhovaný polštář
for i, m1 in enumerate((CERV, ZLUT, CERV)):
    g.box(V((.86, SOY + .10, .66)) + Rz(-22) @ V(((i - 1) * .118, 0, 0)), (.118, .11, .36), m1, rz=-22, rx=-14)
POLE = obrys(g.done(.012), .005)
KRX, KRY, KRR = 0., -1.75, 1.52                                 # koberec: vlevo severský vzor, vpravo španělské dlaždice


def pulkruh(o, r_, z_, m, st, n=18):
    a0 = 90 if st < 0 else -90
    o.poly([(KRX + r_ * math.cos(rad(a0 + 180 * i / n)), KRY + r_ * math.sin(rad(a0 + 180 * i / n)), z_) for i in range(n + 1)], m)


g = Obj("O_koberec2")
MOD, KRV = mat("e_kob_modra", "#1D4FA3"), mat("e_kob_krem", "#F8EBD0")
for i, (r_, m1, m2) in enumerate(((1.52, VIN, MOD), (1.42, KRE, KRV), (1.34, VIN, CERV), (1.16, KRE, KRV), (1.12, VIN, MOD))):
    pulkruh(g, r_, .012 + .0045 * i, m1, -1), pulkruh(g, r_, .012 + .0045 * i, m2, 1)
for r1, r2, zz, m1 in ((1.02, .55, .0345, JED), (.70, .36, .0375, KRE), (.38, .20, .0405, VIN)):
    pt = [(KRX + (r1 if a % 2 == 0 else r2) * math.sin(math.pi * a / 8), KRY + (r1 if a % 2 == 0 else r2) * math.cos(math.pi * a / 8), zz) for a in range(17)]
    for a in range(8, 16):                                     # levá půlka hvězdy
        g.poly([(KRX, KRY, zz), pt[a + 1], pt[a]], m1)
for rr, n_, s_, m1 in ((.95, 7, .13, ZLUT), (.60, 5, .12, KRV), (.28, 3, .10, ZLUT)):      # pravá půlka: vějíř květů
    for i in range(n_):
        a = rad(-90 + 180 * (i + .5) / n_)
        c = V((KRX + rr * math.cos(a), KRY + rr * math.sin(a), .0345))
        for j in range(4):
            b_ = a + j * math.pi / 2
            d, e_ = V((math.cos(b_), math.sin(b_), 0)), V((-math.sin(b_), math.cos(b_), 0))
            g.poly([c, c + d * s_ * .55 + e_ * s_ * .42, c + d * s_ * 1.05, c + d * s_ * .55 - e_ * s_ * .42], m1)
        g.cyl(c + V((0, 0, .000)), c + V((0, 0, .003)), s_ * .24, s_ * .24, CERV, 8)
KOB2 = g.done()

# ============================================================================ Španělsko za sklem: obloha, slunce, moře, pláž, palmy, vesnice
def smerova(jm, body, sila=1.):
    """Obloha podle směru pohledu: stejná barva navazuje na dálce i na dělicí stěně za oknem; body = [(výška pohledu −1…1, barva)]."""
    m = mat(jm, "#000000", em=sila)
    nt = m.node_tree
    ge, sp, mr, cr = (nt.nodes.new("ShaderNode" + x) for x in ("NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB"))
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .3, -.7, 0, 1
    nt.links.new(ge.outputs["Incoming"], sp.inputs[0]), nt.links.new(sp.outputs[2], mr.inputs[0]), nt.links.new(mr.outputs[0], cr.inputs[0]), nt.links.new(cr.outputs[0], bsdf(m).inputs["Emission Color"])
    e_ = cr.color_ramp.elements
    for i, (p_, c) in enumerate(body):
        q = e_[i] if i < 2 else e_.new(p_ + .3)
        q.position, q.color = p_ + .3, srgb(c)
    m.cycles.emission_sampling = "NONE"
    return m


NEBE = smerova("e_nebe", ((-.30, "#2A1D4C"), (.62, "#1E2358"), (-.10, "#4B2A66"), (-.03, "#7E4472"), (-.008, "#B4627A"), (.0, "#FFC56A"), (.05, "#FF9350"), (.13, "#F0607A"), (.26, "#9A4A9C"), (.42, "#4A3A8C")), 1.0)
NOCN = smerova("e_noc", ((-.30, "#121A34"), (.60, "#080E20"), (.0, "#7C6AA8"), (.06, "#3F4E8E"), (.22, "#172650")), 1.0)
g = Obj("E_obloha").poly([(0, 126, -20), (170, 126, -20), (170, 126, 330), (0, 126, 330)], NEBE)
g.poly([(.012, YG + .08, -20), (.012, 126, -20), (.012, 126, 330), (.012, YG + .08, 330)], NEBE)      # dělicí stěna za oknem, zprava španělská
OBE = g.done()
OBC = Obj("E_noc").poly([(-.012, YG + .08, -20), (-.012, 126, -20), (-.012, 126, 330), (-.012, YG + .08, 330)], NOCN).done()
SLUN = Obj("E_slunce").cyl((10.5, 124.5, 3.6), (10.5, 124.4, 3.6), 6.2, 6.2, mat("e_slunce", "#FFD36A", em=3.4), 26).done()
for o in (OBE, OBC, SLUN):
    o.visible_shadow = o.visible_diffuse = False
MNX, MNY = 34, 46                                              # moře z plošek, vlnky přelévají odlesky slunce
mx = np.concatenate([[.02], np.linspace(.6, 11, 17), np.linspace(12.5, 150, MNX - 18)])
my = 11.2 + 112 * np.linspace(0, 1, MNY) ** 2.6
MX, MY = np.meshgrid(mx, my)
MX[1::2, 1:-1] += .3 * np.gradient(mx)[None, 1:-1]
mz_f = rn.random((MNY, MNX)) * 6.283
me = bpy.data.meshes.new("E_more")
me.from_pydata([(x, y, -1.) for x, y in zip(MX.ravel(), MY.ravel())], [], [t_ for j in range(MNY - 1) for i in range(MNX - 1) for t_ in ((j * MNX + i, j * MNX + i + 1, (j + 1) * MNX + i), (j * MNX + i + 1, (j + 1) * MNX + i + 1, (j + 1) * MNX + i))])
me.materials.append(mat("e_more", "#1F6F96", .10))
bsdf(me.materials[0]).inputs["Specular IOR Level"].default_value = .8
MORE = bpy.data.objects.new("E_more", me)
sc.collection.objects.link(MORE)
MORE.visible_shadow = MORE.visible_diffuse = False
MVL = np.clip((MY - 11.2) / 6, .35, 1.) * (.05 + .0022 * (MY - 11))


def more(t):
    z_ = -1.02 + MVL * (np.sin(t * 1.5 + mz_f) + .6 * np.sin(t * .8 + MY * .5 + MX * .3))
    MORE.data.vertices.foreach_set("co", np.stack([MX, MY, z_], -1).ravel())
    MORE.data.update()


PIS = povrch(mat("e_pisek", "#E6BE7E"), 2.2, barva=.10, relief=.3)
px, py = np.concatenate([[.02], np.linspace(.5, 34, 38)]), np.linspace(YG + .10, 13.5, 22)
PX, PY = np.meshgrid(px, py)
PZ = -.07 - .98 * np.clip((PY - 5.5) / 6.2, 0, 1.3) ** 1.3 + .07 * (rn.random(PX.shape) - .5) * (PY > 3)
me = bpy.data.meshes.new("E_pisek")
me.from_pydata([tuple(map(float, q)) for q in zip(PX.ravel(), PY.ravel(), PZ.ravel())], [], [(j * 39 + i, j * 39 + i + 1, (j + 1) * 39 + i + 1, (j + 1) * 39 + i) for j in range(21) for i in range(38)])
me.materials.append(PIS)
PLAZ = bpy.data.objects.new("E_pisek", me)
sc.collection.objects.link(PLAZ)
KUR, KUR2 = povrch(mat("e_kmen", "#8A5A38"), 14, barva=.14, relief=.2), mat("e_kmen_tm", "#5E3B26")
LIST = [mat(f"e_list{i}", c, .6) for i, c in enumerate(("#2F9A55", "#3FB368", "#1F7A48"))]


def palma(jm, h, nakl, r0=.13, listu=9, dl=1.45, svetla=26, zrno=1, tl=0.):
    """Palma: článkovaný kmen do oblouku, lomené listy a světýlka omotaná kolem kmene; spodek v počátku."""
    rr = random.Random(zrno)
    n = max(7, int(h / .34))
    os_ = lambda u: V((nakl * u ** 1.7, 0, h * u))
    g = Obj(jm)
    for i in range(n):
        r_ = r0 * (1 - .42 * i / n)
        g.cyl(os_(i / n), os_((i + 1) / n), r_ * .80, r_ * 1.06, KUR if i % 2 else KUR2, 8)
    v = os_(1)
    for i in range(listu + 3):
        a = 2 * math.pi * i / listu + rr.uniform(-.15, .15) if i < listu else 2 * math.pi * (i - listu) / 3 + .5
        zd, L_ = (rr.uniform(.18, .5), dl * rr.uniform(.85, 1.1)) if i < listu else (.95, dl * .62)
        d, s_ = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        ps = []
        for j in range(7):
            u = j / 6
            ps.append((v + d * L_ * u + V((0, 0, L_ * (zd * 1.25 * u - (zd + .62) * u * u))), .17 * dl * math.sin(math.pi * min(1, .12 + .86 * u)) ** .8))
        for j, ((p, w1), (q, w2)) in enumerate(zip(ps, ps[1:])):
            for sg in (-1, 1):
                k1, k2 = p + s_ * sg * w1 - V((0, 0, .40 * w1)), q + s_ * sg * w2 - V((0, 0, .40 * w2))
                g.poly([p, q, k2, k1] if sg > 0 else [p, k1, k2, q], LIST[(i + j) % 3])
    for i in range(3):
        g.ball(v + V((.13 * math.cos(i * 2.1), .13 * math.sin(i * 2.1), -.09)) * min(1, dl / .92), (.075 * min(1, dl / .92),) * 3, KUR2, 1)
    for i in range(svetla):
        u = .06 + .86 * i / max(1, svetla)
        a = i * 1.15
        r_ = r0 * (1 - .42 * u) * 1.12
        g.ball(os_(u) + V((r_ * math.cos(a), r_ * math.sin(a), 0)), (.024 if h > 3 else .017,) * 3, SVET[(0, 2, 1, 2)[i % 4]], 1)
    o = g.done()
    return obrys(o, tl) if tl else o


PALMY = []
for i, (x, y, h, nk, rz) in enumerate(((1.35, 6.3, 3.9, .55, 20), (3.1, 5.4, 3.5, -.5, -160), (2.75, 9.2, 4.4, .7, 60), (5.2, 7.6, 4.2, .6, 0), (7.6, 9.6, 4.6, -.6, 30))):
    o = palma(f"E_palma{i}", h, nk, zrno=i + 3)
    o.location, o.rotation_euler = (x, y, -.12 - .16 * max(0, y - 5.5) * .9), (0, 0, rad(rz))
    PALMY.append(o)
KVET = palma("O_palma", 1.75, .10, .07, 9, .92, 24, 8, .004)      # palma v květináči místo stromku
KVET.location = (1.78, .72, .36)
g = rot(Obj("O_kvetinac"), [(0, 0), (.20, 0), (.27, .34), (.29, .36), (.29, .41), (.25, .41), (.24, .36), (0, .36)], [AZB, AZB, AZU, AZU, AZU, KUR2, KUR2], 14)
for i in range(10):                                            # modré květy na bílém květináči
    a = 2 * math.pi * i / 10
    g.ball((.243 * math.cos(a), .243 * math.sin(a), .17 + .06 * (i % 2)), (.035, .035, .045), AZU, 1)
KVETN = obrys(g.done(), .004)
KVETN.location = (1.78, .72, 0)
KOPEC, BILA, STRE = mat("e_kopec", "#6B4668", .95), mat("e_dum", "#F3D6C2", .9), mat("e_strecha", "#B4502F")
VOKNA = [mat(f"e_vokno{i}", "#FFC45A", em=0.) for i in range(3)]      # okna tří vesnic se rozsvěcují zvlášť
VES = [V((17.5, 72, 2.2)), V((25., 74, 5.2)), V((33., 76, 3.4))]
g = Obj("E_vesnice")
for i, c in enumerate(VES):
    g.ball((c.x, c.y + 3, -1), (7.2, 7, c.z + 1.6), KOPEC, 2)
    rr = random.Random(i + 2)
    for j in range(8):
        a, d = j * 2.4, .85 * math.sqrt(j)
        q = V((c.x + d * 1.5 * math.cos(a), c.y - 3.2 - .25 * j, c.z + .9 * d * math.sin(a) - .3))
        s_, h = rr.uniform(1.0, 1.5), rr.uniform(1.0, 1.7) + (1.6 if j == 0 else 0)
        g.box((q.x, q.y, q.z + h / 2 - .8), (s_, 1.2, h + 1.6), BILA).box((q.x, q.y, q.z + h + .10), (s_ * 1.14, 1.4, .22), STRE)
        for k_ in range(2):
            g.box((q.x + (k_ - .5) * s_ * .48, q.y - .62, q.z + h * .58), (.26, .04, .36), VOKNA[i])
VESN = g.done()
VESN.visible_shadow = False
g = Obj("B_parapet_es").box((2.55, YG + .24, -.06), (5.0, .40, .14), AZB)      # venkovní římsa s kytkami
for i in range(24):
    x = .25 + i * .2
    g.ball((x, YG + .24 + random.uniform(-.05, .05), .06), (.11, .10, random.uniform(.06, .10)), LIST[i % 3], 1)
    for _ in range(2):
        g.ball((x + random.uniform(-.09, .09), YG + .15 + random.uniform(-.04, .05), .12 + random.uniform(-.03, .05)), (.030,) * 3, mat("e_kvet", "#FF3D8F", .6), 1)
g.done()
g = Obj("B_sunky")                                             # šunky, papriky a česnek visí z trámů vpravo
SUNKA, SUNK2, TUK = povrch(mat("e_sunka", "#A5412F", .45), 10, barva=.12, relief=.15), mat("e_kopyto", "#3A2A26", .5), mat("e_tuk", "#F0CDA8", .5)
for x, y, h in ((2.25, 1.5, .62), (2.62, 1.2, .70), (3.05, 1.6, .6), (3.45, 1.1, .66)):
    z_ = STR - .16
    g.cyl((x, y, z_), (x, y, z_ - .14), .004, .004, TMA, 4).cyl((x, y, z_ - .12), (x, y, z_ - .20), .022, .030, SUNK2, 6)
    rot(g, [(0, 0), (.055, .03), (.115, .12), (.125, .22), (.085, .34), (.040, .44), (.030, h - .10), (0, h - .10)], [SUNKA, SUNKA, SUNKA, TUK, SUNKA, SUNKA, SUNK2], 8, (x, y, z_ - .16 - h + .06))
for x, y in ((2.02, .95), (2.84, .7), (3.3, .8)):
    for i in range(9):
        g.ball((x + .035 * math.cos(i * 2.2), y + .035 * math.sin(i * 2.2), STR - .30 - .045 * i), (.022, .022, .046), CERV if i % 4 else LIST[1], 1)
SUNKY = obrys(g.done(), .003)
SNH.node_tree  # noqa: B018 – sníh patří jen vlevo


# ============================================================================ neony: chybějící písmena, číslice, čára a nápisy
PISM.update({"K": (.58, [[(0, 0), (0, 1)], [(.56, 1), (0, .40)], [(.16, .56), (.58, 0)]]), "O": (.68, [_arc(.34, .5, .34, .5, 90, 450, 20)]), "C": (.62, [_arc(.34, .5, .34, .5, 48, 312, 16)]),
             "P": (.58, [[(0, 0), (0, 1), (.30, 1)] + _arc(.30, .74, .27, .26, 90, -90, 9)[1:] + [(0, .48)]]), "R": (.60, [[(0, 0), (0, 1), (.30, 1)] + _arc(.30, .74, .27, .26, 90, -90, 9)[1:] + [(0, .48)], [(.26, .48), (.60, 0)]]),
             "D": (.62, [[(0, 0), (0, 1), (.24, 1)] + _arc(.24, .5, .38, .5, 90, -90, 12)[1:] + [(0, 0)]]), "I": (.04, [[(.02, 0), (.02, 1)]]), "Z": (.56, [[(0, 1), (.56, 1), (0, 0), (.56, 0)]]), "F": (.50, [[(0, 0), (0, 1), (.50, 1)], [(0, .52), (.42, .52)]]),
             "H": (.56, [[(0, 0), (0, 1)], [(.56, 0), (.56, 1)], [(0, .52), (.56, .52)]]), "M": (.72, [[(0, 0), (0, 1), (.36, .32), (.72, 1), (.72, 0)]]), "J": (.46, [[(.44, 1), (.44, .24)] + _arc(.22, .24, .22, .24, 0, -160, 8)[1:]]),
             "1": (.40, [[(.06, .76), (.30, 1), (.30, 0)]]), "2": (.60, [_arc(.29, .71, .28, .29, 165, -35, 12) + [(.02, 0), (.60, 0)]]), "3": (.58, [_arc(.27, .745, .26, .255, 150, -90, 12) + _arc(.27, .245, .30, .245, 90, -150, 12)[1:]]),
             "4": (.62, [[(.46, 0), (.46, 1), (0, .32), (.62, .32)]]), "5": (.58, [[(.54, 1), (.09, 1), (.05, .55)] + _arc(.27, .31, .30, .31, 128, -145, 14)]), "6": (.60, [[(.44, 1), (.06, .42)] + _arc(.30, .30, .30, .30, 158, 518, 18)]),
             "7": (.58, [[(0, 1), (.58, 1), (.20, 0)]]), "8": (.60, [_arc(.30, .76, .24, .24, -90, 270, 14), _arc(.30, .26, .30, .26, 90, 450, 16)]), "9": (.60, [[(.16, 0), (.54, .58)] + _arc(.30, .70, .30, .30, -22, 338, 18)]), "0": (.60, [_arc(.30, .5, .30, .5, 90, 450, 18)])})
DIA.update({"Č": ("C", HACEK, .34), "Ě": ("E", HACEK, .25), "Í": ("I", CARKA, .0), "É": ("E", CARKA, .24), "Ř": ("R", HACEK, .28)})
MODR, ORAN, RUZ, ZLT = "#2FB4FF", "#FF5A1E", "#FF4FA0", "#FFB92E"
DRAHA = [(-5.15, .050), (-.262, .050), (-.262, .47), (-.235, .500), (.345, .500), (.318, .92), (.36, .958), (.57, .958), (.725, .885), (.725, .030), (2.50, .030), (2.515, .07), (2.515, 3.30), (2.46, 3.325), (-5.15, 3.325)]
ROVNA = DRAHA[:1] + [(2.50, .050)] + DRAHA[11:]                 # táž čára, když je gauč odklizený
CARY = []
for sg, c in ((-1, MODR), (1, ORAN)):                          # dvojitá čára: modrá česká, oranžová španělská
    for jm, dr in (("C_cara", DRAHA), ("C_rovna", ROVNA)):
        o, s_ = neon(f"{jm}{sg}", [dr], 1., c, .0135, 2.2, .22)
        o.rotation_euler, o.location.x = (0, 0, rad(90)), sg * .020
        CARY.append((o, s_))


def pas(jm, sg, c):
    """Zář čáry na podlaze: přechod do ztracena, bez šumu z malého světla."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, tr, em, ad, tc, sp, ma, po = (nt.nodes.new("ShaderNode" + x) for x in ("OutputMaterial", "BsdfTransparent", "Emission", "AddShader", "TexCoord", "SeparateXYZ", "MapRange", "Math"))
    ma.inputs[1].default_value, ma.inputs[2].default_value, ma.inputs[3].default_value, ma.inputs[4].default_value = 0, .42, 1, 0
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation, po.operation, po.inputs[1].default_value = "ABSOLUTE", "POWER", 3.
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", .5
    em.inputs[0].default_value = srgb(c)
    for a, b in ((tc.outputs["Object"], sp.inputs[0]), (sp.outputs[0], ab.inputs[0]), (ab.outputs[0], ma.inputs[0]), (ma.outputs[0], po.inputs[0]), (po.outputs[0], mu.inputs[0]), (mu.outputs[0], em.inputs[1]), (tr.outputs[0], ad.inputs[0]), (em.outputs[0], ad.inputs[1]), (ad.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    o = Obj(jm).poly([(0, YP, .044), (sg * .55, YP, .044), (sg * .55, -.27, .044), (0, -.27, .044)][::sg], m).done()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o, mu.inputs[1]


PASY = [pas("C_pas_l", -1, MODR), pas("C_pas_p", 1, ORAN)]
NAP_C, S_NC = neon("C_cesko", tahy("ČESKO"), .33, MODR, .0155)
NAP_E, S_NE = neon("C_spanelsko", tahy("ŠPANĚLSKO"), .245, ORAN, .0145)
NAP_C.location, NAP_E.location = (-1.02, YG - .13, 2.84), (1.10, YG - .13, 2.86)
Z_NC, Z_NE = zare("C_cz_zar", MODR, .2, .6), zare("C_es_zar", ORAN, .2, .6)
Z_NC[0].location, Z_NE[0].location = (-1.02, YG - .09, 3.0), (1.10, YG - .09, 3.0)
Z_NC[0].scale, Z_NE[0].scale = (1.1, 1, .5), (1.2, 1, .5)
D_C, D_E = deska("C_deska_c", (-1.02, YG - .10, 3.0), (1.5, .02, .34), MODR, 2.4), deska("C_deska_e", (1.10, YG - .10, 3.0), (1.8, .02, .30), ORAN, 2.4)
CISLA = {}
for i in range(1, 10):                                         # číslo rozdílu v kroužku na tmavé desce, visí uprostřed před oknem
    o, s_ = neon(f"C_cislo{i}", tahy(str(i)), .50, ZLT, .026)
    o.location = (0, YG - .26, 1.93)
    CISLA[i] = (o, s_)
KRUH, S_KR = neon("C_kruh", [_arc(0, 0, .43, .43, 90, 450, 30)], 1., RUZ, .017)
KRUH.location = (0, YG - .25, 2.18)
KRUH_D = Obj("C_kruh_deska").cyl((0, YG - .17, 2.18), (0, YG - .22, 2.18), .47, .47, mat("c_deska_tm", "#14122A", .35), 30).cyl((-.25, YG - .19, 2.5), (-.25, YG - .19, STR), .004, .004, TMA, 4).cyl((.25, YG - .19, 2.5), (.25, YG - .19, STR), .004, .004, TMA, 4).done()
Z_CIS = zare("C_cislo_zar", RUZ, .0, .6)
Z_CIS[0].location, Z_CIS[0].scale = (0, YG - .15, 2.18), (.85, 1, .85)
N_HV.location.x = N_OC.location.x = -.98
Z_HV.location.x = -1.55
ODRAZY[0:2] = []

# ============================================================================ světla
L_SLUN = lampa("L_slun", "AREA", (1.9, YG - .15, 1.7), (.7, -1.6, .5), 0, "#FF8A3C", size=2.2)
L_CARA = lampa("L_cara", "AREA", (0, -2.0, .10), (0, -2, 1), 0, "#FF6AB0", shape="RECTANGLE", size=.10, size_y=4.4)
L_CARA.rotation_euler = (math.pi, 0, 0)
L_KLIC2 = lampa("L_klic2", "AREA", (1.9, -4.3, 2.7), (.3, -.6, .8), 0, "#FFC890", size=1.1)
L_BOD = lampa("L_bod", "POINT", (0, 0, 1), (0, 0, 0), 0, "#FFC070", shadow_soft_size=.12)      # pohyblivé bodové (svíčky, gril, lucerna, televize)
L_MESTO.location, L_MESTO.rotation_euler = (-1.7, YG - .12, 1.9), (V((-.5, -1.6, .7)) - V((-1.7, YG - .12, 1.9))).to_track_quat("-Z", "Y").to_euler()
L_STROM.location = (-1.25, -.05, 1.3)
for l in (L_SLUN, L_CARA, L_KLIC2):
    l.visible_glossy = False
SVETLA += [L_SLUN, L_CARA, L_KLIC2, L_BOD]


def svetla(**kw):
    """Společné osvětlení obou půlek; hodnoty kw mají přednost."""
    E = dict(KLIC=125, KLIC2=95, VYPLN=26, STROM=17, MESTO=62, SLUN=92, CARA=9, STROP=34)
    E.update(kw)
    for o in SVETLA:
        o.data.energy = float(E.get(o.name.split(".")[0][2:].upper(), 0))


def bod_svetlo(poz, e, barva="#FFC070"):
    L_BOD.location, L_BOD.data.energy, L_BOD.data.color = poz, e, srgb(barva)[:3]


# ============================================================================ co je kdy vidět
VSECH = [o for o in sc.objects if o.type in ("MESH", "CURVE", "FONT")]
_rekv = set(REKV)
STALE = [o for o in VSECH if o.name.split("_")[0] in ("B", "M", "E", "O", "C", "N") and o not in PRYC and o not in _rekv]
VENKU = [o for o in STALE if o.name.split("_")[0] in ("M", "E")]
LIDE = {J: [J.body, J.face, CEP_J], M: [M.body, M.face, CEP_M], K: [K.body, K.face, O["Kubmod_licka"]], A: [A.body, A.face, SANTA], JS: [JS.body, JS.face], MS: [MS.body, MS.face]}
VIDET = set()


def novy(*obj):
    """Přihlásí dodatečně vyrobené objekty mezi rekvizity (schované, dokud je záběr neukáže)."""
    for o in obj:
        o.hide_render = True
        VSECH.append(o)
    return obj[0] if len(obj) == 1 else obj


def scena(herci, rek=(), bez=(), cislo=0):
    """Zapne byt, herce a rekvizity; bez = jména kusů bytu, které v záběru překážejí (gauc = gauč i s polštáři); cislo = svítící číslo rozdílu."""
    bez = [*bez, "C_cara" if "gauc" in bez else "C_rovna"] + (["O_gauc", "O_sedaky", "O_polstar"] if "gauc" in bez else [])
    ven = {o for o in STALE if any(o.name.startswith(n) for n in bez)}
    VIDET.clear()
    VIDET.update(o for o in STALE if o not in ven and not o.name.startswith(("C_cislo", "C_kruh")))
    if cislo:
        VIDET.update((CISLA[cislo][0], KRUH, KRUH_D, Z_CIS[0]))
    for h_ in herci:
        VIDET.update(LIDE[h_])
    VIDET.update(rek)
    for o in VSECH:
        if o.hide_render == (o in VIDET):
            o.hide_render = o not in VIDET


def ukaz(L_):                                                  # noqa: F811 – přidá věci do rozběhnutého záběru
    for o in L_:
        o = getattr(o, "o", o)                                 # roj jisker či konfet: jeho síť
        VIDET.add(o)
        o.hide_render = False


def snezi_cz(t):
    """Sníh jen za českou půlkou okna."""
    t = t + 20
    n = 420
    P = np.stack([-9 + (g0[:n, 0] * 8.9 + .22 * t + .25 * np.sin(t * .9 + 9 * g0[:n, 4])) % 8.9, YG + .7 + 9.5 * g0[:n, 1] ** 1.4, 6.2 - (g0[:n, 2] * 10 + t * (.55 + .40 * g0[:n, 3])) % 10], 1)
    SNIH.set(P, .014 + .020 * g0[:n, 5])
    P = np.stack([-6 + (g1[:, 0] * 5.9 + .16 * t + .16 * np.sin(t * 1.2 + 9 * g1[:, 4])) % 5.9, YG + .32 + .8 * g1[:, 1], 3.9 - (g1[:, 2] * 4.6 + t * (.42 + .26 * g1[:, 3])) % 4.6], 1)
    SNIH_N.set(P, .015 + .016 * g1[:, 5])


def okoli(t, cara=1., cz=1., es=1., cis=1., ves=(0., 0., 0.)):
    """Co žije pořád: sníh, moře, neony; cara = délka vykreslené čáry 0–1, cz/es/cis = síla nápisů a čísla, ves = okna vesnic."""
    snezi_cz(t)
    more(t)
    S_HV.default_value, S_OC.default_value, S_ZHV.default_value = 1.9, 1.8 + .15 * math.sin(t * 5), .22
    for o, s_ in CARY:
        o.data.bevel_factor_end, s_.default_value = max(1e-4, cara), 2.2 + .12 * math.sin(t * 9)
    for _, p_ in PASY:
        p_.default_value = .5 * min(1, cara * 2.6)
    for s_, z_, d_, v in ((S_NC, Z_NC, D_C, cz), (S_NE, Z_NE, D_E, es)):
        s_.default_value, z_[1].default_value, d_.default_value = .03 + 1.9 * v, .2 * v, 2.4 * v
    for _, s_ in CISLA.values():
        s_.default_value = .03 + 2.2 * cis
    S_KR.default_value, Z_CIS[1].default_value = .03 + 1.9 * cis, .22 * cis
    for m, v in zip(VOKNA, ves):
        bsdf(m).inputs["Emission Strength"].default_value = 2.6 * v
    KAUST_W.default_value = t * .35


if __name__ == "__main__":                                     # zkušební pohledy
    from gulas_scena import kamera
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0"]
    r.resolution_percentage, sc.cycles.samples = 40, 2
    okoli(1.)
    scena((JS, MS), cislo=int(os.environ.get('CIS', 2)))
    for q_, x_ in ((JS, .75), (MS, 1.4)):
        q_.poza(**stoj(q_, x_, -.9, 0, Usmev=.8))
    svetla()
    os.makedirs(os.environ["POSTEL_OUT"], exist_ok=True)
    for n, (a, b, f) in list(enumerate((((0, -5.05, 1.25), (0, .5, 1.45), 60), ((-.55, -3.6, 1.35), (.1, .4, .9), 52), ((.9, -3.2, 1.5), (1.3, 3, 1.6), 58), ((-.9, -2.9, 1.2), (-1.3, 2, 1.3), 56))))[int(argv[0])::2]:
        kamera(a, b, f)
        r.filepath = f"{os.environ['POSTEL_OUT']}/svet{n}.png"
        bpy.ops.render.render(write_still=True)
