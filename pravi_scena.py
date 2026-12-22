"""
„Víš, co je dnes největší problém?“ – YouTube Short 9:16, 60 s, 24 sn./s. Hrají Jarpos, Marmodl, Arnymod – a Jarposův stín.
Stín na zdi vrhá neviditelný dvojník s jinou pózou: Jarpos ukazuje, co lidi chtějí, stín prozrazuje, co sami dávají.

Spuštění:  blender -b -P pravi_scena.py -- foto             vyfotí Jarpose s Marmodl do rámečku (pravi_foto.png)
           blender -b -P pravi_scena.py -- render 0 2       vyrenderuje každý 2. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20  (jen náhledy v daných sekundách)  SCALE=60 (procenta z 1080×1920)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "pravi_out"))
from postel_scena import *          # noqa: E402,F403 – pokoj, lůžkoviny, Jarpos (J), Arnymod (A) a pomocníci

FOTO = os.path.join(HERE, "pravi_foto.png")
nacti("Marmodl")
M = Muz("Marmodl")
S, S2, W1, W2, W3 = Muz("Jarpos", "stin"), Muz("Jarpos", "stin2"), Muz("Marmodl", "stin"), Muz("Marmodl", "stin2"), Muz("Marmodl", "stin3")
STINY = (S, S2, W1, W2, W3)
bez_masle = W2.body.data.copy()                               # cizí ženy: bez Marmodliny mašle
bm_ = bmesh.new()
bm_.from_mesh(bez_masle)
bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.calc_center_median().z > 1.6 and bez_masle.materials[f.material_index].name in ("zena_bila", "zena_magenta", "zena_ruzova_svetla")], context="FACES")
bm_.to_mesh(bez_masle)
bm_.free()
W2.body.data = W3.body.data = bez_masle
# začátky vět vypravěče [s]
ZAC = [.5, 6.6, 15.0, 22.7, 30.4, 38.0, 45.9, 52.3]


# ============================================================================ rekvizity (vlastní tvary podle 3D předloh)
def hranol(o, body, m, d=.03, fas=.72, vyp=.075):
    """Obrys v rovině XZ → plochý kus papíru s vystouplou fasetovanou deskou z obou stran."""
    n = len(body)
    cx, cz = (sum(q[i] for q in body) / n for i in (0, 1))
    zm = [(cx + (x - cx) * fas, cz + (z - cz) * fas) for x, z in body]
    for sg in (-1, 1):
        for i in range(n):
            a, b, c, e = body[i], body[(i + 1) % n], zm[(i + 1) % n], zm[i]
            o.poly([(a[0], sg * d, a[1]), (b[0], sg * d, b[1]), (c[0], sg * vyp, c[1]), (e[0], sg * vyp, e[1])][::-sg], m)
        o.poly([(x, sg * vyp, z) for x, z in zm][::-sg], m)
    for i in range(n):
        a, b = body[i], body[(i + 1) % n]
        o.poly([(a[0], -d, a[1]), (a[0], d, a[1]), (b[0], d, b[1]), (b[0], -d, b[1])], m)
    return o


CERVENA = mat("srdce", "#D8322F", .75)
KRAJ = [(.0, .27), (.10, .41), (.25, .46), (.40, .40), (.49, .24), (.46, .04), (.31, -.18), (.0, -.48)]      # pravá půlka obrysu
TRHLINA = [(.05, -.30), (-.05, -.14), (.05, .02), (-.04, .15)]
srdce = hranol(Obj("Srdce"), KRAJ + [(-x, z) for x, z in KRAJ[-2:0:-1]], CERVENA).done()
pul_P = hranol(Obj("Pulka_P"), KRAJ + TRHLINA, CERVENA).done()
pul_L = hranol(Obj("Pulka_L"), [(-x, z) for x, z in KRAJ] + TRHLINA, CERVENA).done()
NAPL = mat("naplast", "#F3DFC4")
naplast = Obj("Naplast")
for zz, ry in ((.13, 24), (-.15, -28)):
    naplast.box((0, -.095, zz), (.34, .03, .10), NAPL, ry=ry).box((0, -.112, zz), (.11, .012, .085), mat("naplast2", "#D9BC98"), ry=ry)
naplast = naplast.done()

ZLATO = mat("zlato", "#E8B93C", .35, metal=.35)
koruna = Obj("Koruna")
N_ = 10
for i_ in range(N_):
    a0, a1 = 2 * math.pi * i_ / N_, 2 * math.pi * (i_ + 1) / N_
    p = [V((math.sin(a) * q, -math.cos(a) * q, h)) for a, q, h in ((a0, 1, 0), (a1, 1, 0), (a1, 1.08, .55), ((a0 + a1) / 2, 1.18, 1.05 if i_ % 2 == 0 else .72), (a0, 1.08, .55))]
    koruna.poly(p, ZLATO).poly([V((q.x * .93, q.y * .93, q.z)) for q in p][::-1], ZLATO)
    if i_ % 2 == 0:
        koruna.ball(p[3], (.09, .09, .09), CERVENA, 1)
koruna = koruna.done()
nos = Obj("Nos").cyl((0, 0, 0), (0, -1, 0), .030, .016, TMAVA, 6).done()

FW, FH = .20, .25
ram = Obj("Ramecek")
for x_, z_, sx, sz in ((-FW / 2, 0, .026, FH + .026), (FW / 2, 0, .026, FH + .026), (0, FH / 2, FW, .026), (0, -FH / 2, FW, .026)):
    ram.box((x_, 0, z_), (sx, .026, sz), DREVO)
ram.box((0, .008, 0), (FW, .008, FH), DREVO2)
ram = ram.done(.004)
m_foto = mat("fotka", "#FFFFFF")
if os.path.exists(FOTO):
    nt = m_foto.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(FOTO)
    nt.links.new(tex.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
me_ = bpy.data.meshes.new("Fotka")
me_.from_pydata([(-FW / 2, 0, -FH / 2), (FW / 2, 0, -FH / 2), (FW / 2, 0, FH / 2), (-FW / 2, 0, FH / 2)], [], [(0, 1, 2, 3)])
me_.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
me_.materials.append(m_foto)
fotka = bpy.data.objects.new("Fotka", me_)
sc.collection.objects.link(fotka)

# --- mobil s počítadlem přátel
mobil = Obj("Mobil").box((0, 0, 0), (.084, .010, .172), TMAVA).box((.026, .006, .066), (.022, .004, .026), OCE).done(.004)
UI = [Obj("Displej").box((0, -.0056, 0), (.076, .001, .160), mat("displej", "#12283A", em=1.0)).done()]
lide = Obj("Avatari")
random.seed(3)
for i_ in range(12):
    cx_, cz_ = -.0255 + (i_ % 4) * .017, -.008 - (i_ // 4) * .019
    c_ = random.choice(("#CA833B", "#6E8DA2", "#E8CA58", "#87A56F", "#CA5A3B"))
    lide.cyl((cx_, -.0062, cz_), (cx_, -.0068, cz_), .0074, .0074, mat("av" + c_, c_, em=.8), 10)
    lide.cyl((cx_, -.0070, cz_ + .0016), (cx_, -.0074, cz_ + .0016), .0026, .0026, mat("av_hl", "#F1E4D8", em=.9), 7).box((cx_, -.0072, cz_ - .0034), (.0074, .0005, .0034), mat("av_hl", "#F1E4D8", em=.9))
UI.append(lide.done())
SVIT = mat("ui_text", "#FFFFFF", em=1.3)
UI.append(napis("UI_pratele", "PŘÁTELÉ", .0105, (0, -.0066, .058), mat("ui_modra", "#8FC1E8", em=1.2)))
pocet = napis("UI_pocet", "4 997", .027, (0, -.0066, .031), SVIT)
UI += [pocet, napis("UI_zpravy", "NOVÉ ZPRÁVY: 0", .0078, (0, -.0066, -.066), SVIT)]
for o in UI:
    o.parent = mobil
    if o.type == "FONT":
        o.data.extrude = .0002

# --- kloubová stolní lampa na taburetu: vidět je, odkud světlo na zeď jde
LX, LY = .66, -1.70
bpy.data.objects["Taburet"].location = (LX - TAB.x, LY - TAB.y, 0)
HL = V((LX - .07, LY + .03, .80))                             # hlava lampy a směr, kam svítí
HS = V((-.55, .75, .28)).normalized()
L2 = Obj("Stolni_lampa").cyl((LX + .05, LY, .36), (LX + .05, LY, .385), .10, .085, DREVO2, 10).cyl((LX + .05, LY, .385), (LX + .15, LY - .04, .60), .011, .011, MOS, 6)
L2.ball((LX + .15, LY - .04, .60), (.02,) * 3, TMAVA, 1).cyl((LX + .15, LY - .04, .60), HL - HS * .10, .011, .011, MOS, 6).ball(HL - HS * .10, (.022,) * 3, TMAVA, 1)
L2.done()
Obj("Lampa_hlava").cyl(HL - HS * .10, HL + HS * .06, .045, .115, mat("stinitko", "#E8A23C"), 10).done().visible_shadow = False
Obj("Lampa_zar").cyl(HL + HS * .061, HL + HS * .064, .095, .095, mat("vlakno", "#FFE2A6"), 10).done().visible_shadow = False

# ============================================================================ dvojníci: vidí je jen světlo L_stin
VIDITELNE = (srdce, pul_L, pul_P, naplast, koruna, ram, fotka, mobil, *UI)
st_srdce, st_L, st_P, st_koruna, st_mala = (o.copy() for o in (srdce, pul_L, pul_P, koruna, koruna))
st_nos = nos
ST_REKV = (st_srdce, st_L, st_P, st_koruna, st_nos)
for o in ST_REKV[:-1]:
    sc.collection.objects.link(o)
for q in STINY:
    q.body.modifiers["Obrys"].show_render = q.body.modifiers["Obrys"].show_viewport = False
    q.face.hide_render = q.face.hide_viewport = True
for o in (*(q.body for q in STINY), *ST_REKV):
    o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False


def sbirka(jmeno, objekty, stav):
    c = bpy.data.collections.new(jmeno)
    for o in objekty:
        c.objects.link(o)
    for co in c.collection_objects:
        co.light_linking.link_state = stav
    return c


HERCI = [o for q in (J, M, A) for o in (q.body, q.face)] + list(VIDITELNE)
DVOJ = [q.body for q in STINY] + list(ST_REKV)
L_stin = lampa("Stin_sv", "SPOT", (0, 0, 0), (0, 1, 0), 0, "#FFC27A", shadow_soft_size=.007, spot_size=rad(62), spot_blend=.35)
L_stin.data.use_nodes = True                                  # bez útlumu se vzdáleností: jinak by pelest zářila a zeď byla tmavá
nt_ = L_stin.data.node_tree
utl = nt_.nodes.new("ShaderNodeLightFalloff")
utl.inputs["Strength"].default_value = 1
nt_.links.new(utl.outputs["Constant"], next(n for n in nt_.nodes if n.type == "EMISSION").inputs["Strength"])
L_klic = lampa("Klic_sv", "AREA", (.95, -2.5, 1.35), (-.05, -.9, 1.15), 0, "#FFC78A", size=.45)
L_mobil = lampa("Mobil_sv", "AREA", (0, -1.2, 1.1), (0, -.9, 1.4), 0, "#D6E6FF", size=.12)
L_stin.light_linking.receiver_collection = sbirka("Ne_herci", HERCI, "EXCLUDE")
L_stin.light_linking.blocker_collection = sbirka("Jen_dvojnici", DVOJ + [A.body], "INCLUDE")
L_klic.light_linking.receiver_collection = sbirka("Jen_herci", HERCI, "INCLUDE")
ne_dvoj = sbirka("Ne_dvojnici", DVOJ, "EXCLUDE")
for l in (L_lustr, L_lampa, L_mesic, L_obrys, L_vypln, L_predel, L_klic, L_mobil):
    l.light_linking.blocker_collection = ne_dvoj

# prázdná zeď pro stíny, ustlaná postel – po celé video stejné
for n_ in ("Pl_velka", "Portret", "Lustr", "Zarovka"):
    for o in (bpy.data.objects[n_], *bpy.data.objects[n_].children):
        o.hide_render = True
for o in (*STATICKE, POVLAK, STARE.o):
    o.hide_render = True
NOVE.set(na_posteli(NOVE, dy=.06, vrasky=.004))
u_, v_ = DEKA.L.uv[:, 0], DEKA.L.uv[:, 1]
y_ = np.clip(v_ + .24, -.52, 1.0)
z_ = TOP + .035 + .045 * np.clip((y_ + .52) / .10, 0, 1) ** .5 + .010 * np.sin(u_ * 9 + v_ * 5) + .007 * np.sin(v_ * 13 - u_ * 4)
z_ = np.where(np.abs(u_) > .745, TOP + .03 - (np.abs(u_) - .745) * 1.6, z_)
DEKA.set(np.stack([np.clip(u_, -.76, .76), y_, z_], 1))
buchta(POLSTAR, .62, .42, .13, (-.36, .76, TOP + .10), Rx(16) @ Rz(4))
POL2 = polstar("Polstar2", BILA, BEZO)
buchta(POL2, .62, .42, .13, (.36, .76, TOP + .10), Rx(16) @ Rz(-5))


# ============================================================================ pomocníci
def dej(o, c, R=I3, s=1., stin=None, zoom=1., stred=(0, 0, 0)):
    """Postaví rekvizitu; stin=f ji přenese do prostoru dvojníků (viz do_stinu)."""
    o.hide_render = False
    X = Matrix.Translation(V(c)) @ R.to_4x4() @ Matrix.Scale(s, 4)
    if stin:
        X = Matrix.Translation(L_stin.location * (1 - F_) + V(stred) * F_ * (1 - zoom)) @ Matrix.Scale(F_ * zoom, 4) @ X
    o.matrix_world = X


F_ = .55                                                      # dvojník je stažený ke světlu: stejný stín, ale nesvítí se do něj ostatní postavy


def do_stinu(q, d, zoom=1., stred=(0, 0, 0)):
    """Dvojník q zaujme pózu d (ve světě) a zmenší se kolem zdroje světla, takže stín vyjde přesně z pózy d."""
    q.poza(**{a: b for a, b in d.items()})
    q.body.hide_render = False
    q.arm.location = L_stin.location * (1 - F_) + V(stred) * F_ * (1 - zoom)
    q.arm.scale = (F_ * zoom,) * 3


def natoc(n, up=(0, 0, 1), roll=0):
    """Otočení, při kterém přední strana (−Y) míří ve směru n."""
    y = -V(n).normalized()
    z = (V(up) - y * V(up).dot(y)).normalized()
    return Matrix((y.cross(z), y, z)).transposed() @ Ry(roll)


def svit(e, P=(.25, -3.2, .75), cil=(-.05, 1.32, 1.95), klic=1., uhel=62):
    """Lampa: e = 0..1 jas; P = odkud se promítá stín (dál od postavy = menší stín)."""
    svetlo("pozde", 0, 0)
    L_vypln.location, L_vypln.data.energy, L_vypln.data.color = (-1.6, -2.9, 2.2), 9 * (1 - e), srgb("#7FA6FF")[:3] if e < .5 else srgb("#FFD9AE")[:3]
    L_vypln.rotation_euler = (V((-.05, -.9, 1.1)) - L_vypln.location).to_track_quat("-Z", "Y").to_euler()
    L_stin.location, L_stin.data.energy, L_stin.data.spot_size = V(P), 62 * e, rad(uhel)
    L_stin.rotation_euler = (V(cil) - V(P)).to_track_quat("-Z", "Y").to_euler()
    L_klic.data.energy = 26 * e * klic
    L_obrys.data.energy = 45 + 30 * (1 - e)
    WB.inputs[1].default_value = .34 + .12 * (1 - e)
    mat("vlakno", "#FFE2A6", em=.02 + 3 * e)
    mat("stinitko", "#E8A23C", em=.01 + .3 * e)


def sed(x=-.05, y=-.86, **kw):
    """Sed na kraji postele s předloktími na stehnech."""
    d = dict(hip=(x, y, .60), yaw=0, pitch=5, bend=9, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=tel(x, y, 0, (.13, -.40, .69)), R=tel(x, y, 0, (-.13, -.40, .69)), Ld=(-.35, -.8, -.3), Rd=(.35, -.8, -.3), pest=(26, 26),
             fL=(x + .23, y - .37, .12, 24, 0), fR=(x - .23, y - .34, .12, -24, 0))
    d.update(kw)
    return d


def stoji(x, y=-.86, z=.95, **kw):
    """Postava do davu stínů (vidět je jen od pasu nahoru)."""
    d = dict(hip=(x, y, z), yaw=0, bend=3, hlava=(0, 0), tilt=0)
    d.update(kw)
    return d


def odchod(t, t0, x, smer, z=.95, natoceni=0., **kw):
    """Stín se otočí zády/bokem a odejde ze zdi: smer = −1 vlevo, +1 vpravo."""
    o = float(k(t, (t0, 0.), (t0 + .45, 1.)))
    u = max(0., t - t0 - .3)
    ujde = .5 * 2.4 * min(u, .5) ** 2 + 1.2 * max(0, u - .5)
    return stoji(x + smer * ujde, z=z + .018 * abs(math.sin(u * 7.5)) * min(1, u * 3), yaw=natoceni * (1 - o) + smer * 100 * o, bend=3 + 9 * o, hlava=(0, 14 * o), side=2.5 * math.sin(u * 7.5), **kw)


SR = .31                                                      # šířka papírového srdce [m]
KAM_A = V((.18, -4.05, 1.30))


# ============================================================================ CHOREOGRAFIE – každý záběr jen z času t
def Z_A(t):
    """Háček: stín na zdi žije vlastním životem; jakmile se Jarpos ohlédne, dělá, že nic."""
    svit(1)
    w = float(k(t, (3.30, 0.), (3.75, 1.), (4.55, 1.), (5.0, 0.)))
    d = sed(hlava=(4 - 76 * w, -3 - 16 * w), twist=-34 * w, tilt=5 * float(k(t, (1.2, 0.), (1.5, 1.), (3.2, 1.), (3.5, 0.))), bend=9 - 4 * w)
    d["R"] = V(k(t, (0, tuple(d["R"])), (1.45, tuple(d["R"])), (1.8, (-.36, -1.24, 1.06), "o"), (2.9, (-.36, -1.22, 1.02)), (3.3, tuple(d["R"]))))
    g = float(k(t, (1.45, 0.), (1.8, 1.), (2.9, 1.), (3.3, 0.)))
    d["Rd"] = V((.35, -.8, -.3)).lerp(V((-.6, -.7, .2)), g)
    d["Rp"] = V((.3, 0, -1)).lerp(V((.35, -.3, 1)), g)
    d["pest"] = (26, 26 - 20 * g)
    ob = sum_(dict(OboNahoru=max(.35 * float(k(t, (1.4, 0.), (1.6, 1.), (3.2, 1.), (3.4, 0.))), float(k(t, (4.9, 0.), (5.05, .9)))), Mrk=mrk(t, .35, 3.4, 4.75)), **mluv(t, .5, 2.68))
    J.poza(**d, **ob)
    sk_ = float(k(t, (3.62, 0.), (3.74, 1.)))                 # uskočí zpátky, než ho uvidí
    kyv = math.sin(max(0, t - .3) * 5.2) * float(k(t, (.3, 0.), (.6, 1.), (2.6, 1.), (3.0, 0.)))
    vl = sed(x=.10, hip=(.10, -.86, .80), yaw=30, bend=14 + float(k(t, (0, 0.), (3.2, 9.))), hlava=(52, 10 + 7 * kyv), L=(.36, -.90, .93), R=(-.20, -.98, .93), Ld=(-1, -.3, -.2), Rd=(1, -.3, -.2), pest=(50, 50), Lpole=(1, .3, .1), Rpole=(-1, .3, .1))
    do_stinu(S, smes(vl, dict(d, Lpole=(1, .3, -.6), Rpole=(-1, .3, -.6)), sk_))
    kamera(k(t, (0, tuple(KAM_A)), (3.2, (.12, -3.45, 1.36), "l"), (5.6, (.10, -3.25, 1.40), "l")), k(t, (0, (-.03, 0, 1.52)), (5.6, (-.06, 0, 1.50), "l")), 47, ruka=.003, t=t)


def pulky(t, c, R, g, s, st=False, jen=("L", "P")):
    """Dvě půlky srdce rozevřené o g."""
    for n, o, sg in (("L", st_L if st else pul_L, -1), ("P", st_P if st else pul_P, 1)):
        if n in jen:
            dej(o, V(c) + R @ V((sg * g, 0, -g * .25)), R @ Ry(sg * min(g * 190, 24)), s, stin=st)


T_RUP = 10.12                                                 # „nenávist“
ZEM_P, ZEM_L = V((-.36, -1.66, .055)), V((-.02, -1.74, .055))  # kde půlky zůstanou ležet


def Z_B(t):
    """Láska × nenávist."""
    svit(1)
    x = -.05
    hc = V(k(t, (5.6, (x, -1.20, .98)), (6.9, (x, -1.20, .98)), (7.42, (x, -1.40, 1.12), "o"), (9.9, (x, -1.40, 1.12)), (T_RUP + .1, (x, -1.36, 1.10), "h"), (T_RUP + .5, (x, -1.28, 1.02)), (12.0, (x, -1.24, .98))))
    g = float(k(t, (T_RUP + .04, 0.), (T_RUP + .18, .06, "o"), (T_RUP + .6, .075)))
    ot = .5 + .5 * (g / .075)
    pada = max(0., t - (T_RUP + .75))                          # pravá půlka (z pohledu diváka levá) mu vyklouzne
    sm = float(k(t, (T_RUP + .1, 0.), (T_RUP + .3, 1.)))
    L_, R_ = hc + V((SR * .46 + g, .05, -.05)), hc + V((-SR * .46 - g, .05, -.05))
    R_ = V(k(t, (T_RUP + .75, tuple(R_)), (T_RUP + 1.4, (x - .16, -1.24, .80))))
    dolu = float(k(t, (11.7, 0.), (12.4, 1.), (13.2, 1.), (13.8, .4)))
    d = sed(x, bend=9 + 5 * dolu, hlava=(2, -4 + 26 * sm + 8 * dolu), L=L_, R=R_, Ld=(-.45, -.75, .45), Rd=(.45, -.75, .45), Lp=(-1, -.1, 0), Rp=(1, -.1, 0), pest=(30, 30), Lpole=(.8, .4, -.7), Rpole=(-.8, .4, -.7))
    if t > 11.6:                                              # detail: zůstala mu v ruce jen půlka
        d["hlava"] = (-6 + 8 * math.sin(t * .8), float(k(t, (11.6, 22.), (12.3, 24.), (12.9, 4.), (14.2, 1.))))
    us = float(k(t, (6.5, .2), (7.3, .8), (T_RUP - .05, .8), (T_RUP + .05, 0.)))
    J.poza(**d, Usmev=us, Udiv=float(k(t, (T_RUP, 0.), (T_RUP + .08, .8), (T_RUP + .9, .5), (11.8, 0.))), OboNahoru=max(.4 * us, float(k(t, (T_RUP, 0.), (T_RUP + .08, 1.)))), Mrk=max(mrk(t, 6.2, 8.4, 11.2, 13.1), .18 * float(t > 11.9)))
    if g <= 0:
        dej(srdce, hc, Rx(-8), SR)
    else:
        pulky(t, hc, Rx(-8), g, SR, jen=("P",))
        if pada <= 0:
            pulky(t, hc, Rx(-8), g, SR, jen=("L",))
        else:                                                 # papír: krátký volný pád, pak se houpe
            u = min(1., pada / .95)
            z0 = hc + V((-g, 0, 0))
            q = z0.lerp(ZEM_P, ease(u))
            q.z = z0.z + (ZEM_P.z - z0.z) * min(1, (u * .55 + .45 * u * u))
            kym = math.sin(pada * 9) * (1 - u)
            q.x += .07 * kym
            dej(pul_L, q, Rz(-25 * u) @ Rx(-8 - 82 * ease(u)) @ Ry(-14 + 30 * kym), SR)
    # stín: nejdřív zvedá srdce taky, pak ho roztrhne
    zv = float(k(t, (6.95, 0.), (7.5, 1.)))
    sg_ = float(k(t, (9.3, 0.), (T_RUP - .02, .012), (T_RUP + .10, .25, "o"), (T_RUP + .9, .29)))
    tr = .006 * math.sin(t * 65) * float(k(t, (9.2, 0.), (T_RUP - .05, 1.), (T_RUP, 0.)))
    sc_ = V((x + tr, -1.02, 1.05 + .61 * zv))
    sh = 1.55 * SR
    ds = sed(x, hip=(x, -.86, .60 - .20 * zv), pitch=2, bend=4, hlava=(0, -8 * zv + 22 * float(k(t, (T_RUP + .3, 0.), (T_RUP + .8, 1.)))), L=sc_ + V((sh * .40 + sg_, 0, -sh * .42)), R=sc_ + V((-sh * .40 - sg_, 0, -sh * .42)), Ld=(-.3, 0, 1), Rd=(.3, 0, 1), pest=(float(k(t, (9.2, 25.), (9.9, 85.))),) * 2, Lpole=(1, 0, -.5), Rpole=(-1, 0, -.5), ramena=8 * zv)
    do_stinu(S, ds)
    pad = max(0., t - (T_RUP + .55))
    if sg_ < .001:
        dej(st_srdce, sc_, I3, sh, stin=True)
    elif pad < .75:
        pulky(t, sc_ - V((0, 0, .5 * 9.81 * pad ** 2 * .55)), Ry(0), sg_ + .05 * pad, sh, st=True)
    if t < 9.72:
        kamera(k(t, (5.6, (.98, -3.35, .98)), (9.72, (.72, -3.02, 1.02), "l")), k(t, (5.6, (-.16, 0, 1.50)), (9.72, (-.18, 0, 1.56), "l")), 50, roll=-2, ruka=.003, t=t)
    elif t < 11.6:
        ot = float(k(t, (T_RUP, 0.), (T_RUP + .05, 1.), (T_RUP + .35, 0.))) * .012 * math.sin(t * 90)
        kamera(k(t, (9.72, (.05, -3.95, 1.28)), (11.6, (.03, -3.6, 1.32), "l")), (-.05 + ot, 0, 1.58 + ot), 47, ruka=.003, t=t)
    else:
        kamera(k(t, (11.6, (.42, -2.55, 1.12)), (14.2, (.34, -2.30, 1.10), "l")), k(t, (11.6, (-.03, -1.0, 1.14)), (14.2, (-.03, -1.0, 1.17), "l")), 40, ruka=.003, t=t)


def na_zemi(t):
    """Roztržené srdce zůstalo ležet na koberci."""
    dej(pul_L, ZEM_P, Rz(-25) @ Rx(-90), SR)
    dej(pul_P, ZEM_L, Rz(38) @ Rx(-90), SR)


def Z_C(t):
    """Upřímnost × lež: ruka na srdci, ale stínu roste nos."""
    svit(1, P=(.32, -3.2, .75))
    na_zemi(t)
    x = -.05
    pr = float(k(t, (15.1, 0.), (15.7, 1.), (19.2, 1.), (19.75, 0.)))
    sa_ = float(k(t, (19.25, 0.), (19.8, 1.)))                # sáhne si na nos
    R0, L0 = tel(x, -.86, 0, (-.13, -.40, .69)), tel(x, -.86, 0, (.13, -.40, .69))
    srd = V((x + .035, -1.055, 1.075))
    pris = V((x + .34, -1.04, 1.30))
    nosR = V((x - .075, -1.225, 1.205))
    R_ = V(R0).lerp(srd, pr) if t < 19.25 else srd.lerp(nosR, sa_)
    d = sed(x, bend=7, pitch=3, hlava=(3, -5 + 5 * sa_), tilt=float(k(t, (15.6, 0.), (16.1, 7.), (19, 7.), (19.4, 0.))), R=R_, L=V(L0).lerp(pris, pr), Rd=V((.35, -.8, -.3)).lerp(V((1, -.02, .25)), min(1, pr + sa_)) if t < 19.25 else V((1, -.02, .25)).lerp(V((.42, .22, .88)), sa_),
            Ld=V((-.35, -.8, -.3)).lerp(V((.05, -.1, 1)), pr), Rp=(0, 1, 0), Lp=(0, -1, .05), pest=(26 - 24 * pr, 26 - 16 * pr + 45 * sa_), Rpole=(-1, -.1, -.6), Lpole=(.8, .3, -.8))
    lz = float(k(t, (18.2, 0.), (18.5, 1.)))
    J.poza(**d, Usmev=float(k(t, (15.6, 0.), (16.0, .6), (18.9, .6), (19.2, 0.))), OboNahoru=max(.65 * pr, .9 * sa_), Mrk=max(mrk(t, 15.3, 17.4, 20.6), .5 * puls(t, 16.0, .2, .7, .2)),
           PohledP=float(k(t, (18.9, 0.), (19.05, 1.), (19.6, 1.), (19.75, 0.))) * lz, Udiv=.45 * float(k(t, (19.7, 0.), (19.9, 1.))))
    ds = dict(d, hip=(x, -.86, .72), hlava=(80, -6 + 3 * lz), tilt=0, yaw=6, L=L0, Ld=(-.35, -.8, -.3), Lp=(-.3, 0, -1))
    if t > 19.25:
        ds.update(R=srd, Rd=(1, -.02, .25), pest=(26, 2))
    do_stinu(S, ds)
    dl = float(k(t, (17.0, .03), (17.5, .10), (18.30, .15), (18.62, .52, "o"), (19.9, .56), (20.3, .60)))
    kym = .5 * math.sin(max(0, t - 18.62) * 16) * math.exp(-max(0, t - 18.62) * 4) * float(t > 18.62) * 7
    G = S.G["head"]
    st_nos.hide_render = dl <= .031
    if dl > .031:
        X = Matrix.Translation(L_stin.location * (1 - F_)) @ Matrix.Scale(F_, 4) @ Matrix.Translation(S.bod("head", NOS_K)) @ (G @ Rx(kym)).to_4x4() @ Matrix.Diagonal((1.7, dl, 1.7, 1))
        st_nos.matrix_world = X
    kamera(k(t, (14.2, (-.78, -3.55, 1.05)), (18.2, (-.42, -3.45, 1.15), "l"), (18.8, (-.36, -3.75, 1.22)), (21.6, (-.18, -3.70, 1.24), "l")), k(t, (14.2, (.02, 0, 1.50)), (21.6, (.10, 0, 1.55), "l")), 48, roll=1.5, ruka=.003, t=t)


NOS_K = V((0, -.165, 1.70))                                   # špička nosu v klidové póze


def foto_na(c, n, roll=0):
    R = natoc(n, roll=roll)
    dej(ram, c, R)
    dej(fotka, V(c) + R @ V((0, -.0045, 0)), R)


def Z_D(t):
    """Věrnost × nevěra: fotka s Marmodl na hrudi, stín má v náručí dvě jiné."""
    svit(1, P=(.10, -4.3, .78), uhel=52)
    na_zemi(t)
    x = -.05
    if t < 24.3:                                              # přes rameno na fotku
        c = V((x, -1.26, .99 + .004 * math.sin(t * 2)))
        n = V((0, .62, .62))
        Rf = natoc(n)
        hl = float(k(t, (22.9, 0.), (23.5, 1.)))              # palcem pohladí sklo
        d = sed(x, bend=12, hlava=(0, 26), L=c + Rf @ V((-.150, .025, -.17)), R=c + Rf @ V((.150, .025, -.17)), Ld=Rf @ V((.10, .05, 1)), Rd=Rf @ V((-.10, .05, 1)), Lp=Rf @ V((1, -.3, 0)), Rp=Rf @ V((-1, -.3, 0)), pest=(20, 20 + 10 * hl))
        J.poza(**d, Mrk=.3)
        do_stinu(S, d)
        foto_na(c, n)
        bez_hlavy()
        kamera(c + n.normalized() * float(k(t, (21.6, .62), (24.3, .50, "l"))) + V((.05, 0, 0)), c, 42, roll=-3, ruka=.002, t=t)
        L_klic.data.energy, L_klic.location = 20, (.55, -.75, 2.0)
        L_klic.rotation_euler = (c - L_klic.location).to_track_quat("-Z", "Y").to_euler()
        return
    w = float(k(t, (24.3, 0.), (24.8, 1.)))
    hn = float(k(t, (27.7, 0.), (28.05, 1.)))                 # všimne si, co stín dělá
    st = float(k(t, (28.25, 0.), (28.9, 1.)))                 # stydí se, fotku skloní
    c = V(k(t, (24.3, (x, -1.17, 1.03)), (24.9, (x, -1.135, 1.05)), (28.25, (x, -1.135, 1.05)), (28.9, (x, -1.22, .84))))
    n = V((0, -1, .12)).lerp(V((0, -.35, 1)), st * .8)
    Rf = natoc(n)
    d = sed(x, bend=7 + 7 * st, hlava=(-52 * hn * (1 - st) + 3, -4 - 14 * hn * (1 - st) + 24 * st), tilt=9 * w * (1 - hn), twist=-18 * hn * (1 - st), L=c + Rf @ V((.115, .035, -.10)), R=c + Rf @ V((-.115, .035, -.10)), Ld=Rf @ V((-.75, -.12, .55)), Rd=Rf @ V((.75, -.12, .55)), Lp=Rf @ V((0, -1, 0)) * -1, Rp=Rf @ V((0, -1, 0)) * -1, pest=(20, 20))
    J.poza(**d, Usmev=.75 * w * (1 - hn), Mrk=max(.85 * puls(t, 25.0, .25, 1.3, .25), mrk(t, 27.2), .25 * st), OboNahoru=.8 * hn, OboDolu=0)
    foto_na(c, n)
    ob = float(k(t, (24.9, 0.), (25.5, 1.)))
    p1, p2 = float(k(t, (25.3, 0.), (26.0, 1.))), float(k(t, (26.0, 0.), (26.75, 1.)))
    ds = sed(x, hip=(x, -.86, .93), bend=3, hlava=(float(k(t, (25.6, 0.), (26.0, -38.), (26.4, -38.), (26.9, 38.), (27.6, 38.), (28.0, 0.))), 2), L=V((x + .13, -1.26, .69)).lerp(V((x + .44, -.80, 1.16)), ob), R=V((x - .13, -1.26, .69)).lerp(V((x - .44, -.80, 1.16)), ob), Ld=(.3, -.1, -.9), Rd=(-.3, -.1, -.9), pest=(15, 15), Lpole=(.9, .2, .2), Rpole=(-.9, .2, .2))
    do_stinu(S, ds)
    for q, u, sg in ((W3, p1, -1), (W2, p2, 1)):              # z profilu, líbají ho na tvář
        if u > 0:
            do_stinu(q, stoji(x + sg * (1.05 - .61 * u), z=.97 + .012 * abs(math.sin(u * 9)), yaw=-sg * 76, bend=6 + 5 * u, hlava=(0, -3), L=(x + sg * .20, -.92, 1.20), R=(x + sg * .20, -.98, 1.16), Ld=(-sg, 0, .3), Rd=(-sg, 0, .3)))
    kamera(k(t, (24.3, (.28, -3.55, 1.30)), (29.4, (.10, -3.95, 1.33), "l")), k(t, (24.3, (-.05, 0, 1.46)), (29.4, (-.05, 0, 1.52), "l")), 47, ruka=.003, t=t)


def ukazovak(natazeny):
    """Stín ukazuje prstem: ukazovák se neskrčí s ostatními."""
    for i in (1, 2, 3):
        for c in S.P[f"ukazovak{i}.L"].constraints:
            c.mute = natazeny


def korunuj(q, o, ofs=(0, 0, 0), nakl=0., st=False, r_=.118, s=.12, **kw):
    G = q.G["head"]
    X = V(q.bod("head", V((0, .0, 1.865)) + V(ofs)))
    dej(o, X, G @ Rx(-6) @ Ry(nakl), s, stin=st, **kw)


def Z_E(t):
    """Respekt × ponižování: korunovaný stín ukazuje prstem na malého."""
    svit(1, P=(.12, -3.9, .80), cil=(0, 1.32, 1.95), uhel=60)
    na_zemi(t)
    x = -.12
    skl = float(k(t, (34.9, 0.), (35.3, 1.)))
    d = sed(x, pitch=-3, bend=2 + 6 * skl, hlava=(8 + 34 * skl, -15 + 6 * skl), L=(x - .015, -1.085, 1.02), R=(x + .015, -1.125, .985), Ld=(-1, .12, .22), Rd=(1, .12, .22), Lp=(0, 1, 0), Rp=(0, 1, 0), Lpole=(1, -.25, -.8), Rpole=(-1, -.25, -.8), pest=(28, 28), ramena=4)
    J.poza(**d, Usmev=.5 * (1 - skl), Mrk=max(mrk(t, 30.1, 33.0), .42 * float(k(t, (29.4, 0.), (30.9, 1.), (34.6, 1.), (34.9, 0.)))), OboNahoru=max(.7 * float(k(t, (30.8, 0.), (31.0, 1.), (34.5, 1.), (34.8, 0.))), skl), PohledL=skl)
    korunuj(J, koruna, nakl=float(k(t, (35.3, 0.), (35.55, 13., "i"), (35.7, 10.))), ofs=(float(k(t, (35.3, 0.), (35.55, .018))), 0, -float(k(t, (35.3, 0.), (35.55, .02)))))
    uk = float(k(t, (31.7, 0.), (32.15, 1.)))
    hrot = sum(puls(t, a, .07, .05, .18) for a in (33.0, 33.6))      # „neumí“, „dát“
    pr = V((x + .13, -1.26, .69)).lerp(V((x + .36 + .06 * hrot, -.95, 1.41 - .03 * hrot)), uk)
    ds = sed(x, hip=(x - .20, -.86, .95), pitch=0, bend=4 + 10 * uk, side=5 * uk, hlava=(48 * uk, 14 * uk), L=pr, Ld=V((-.35, -.8, -.3)).lerp(V((.80, 0, -.60)), uk), Lp=(0, 0, -1), Lpole=(.1, .3, .9), R=(x - .32, -1.0, 1.00), Rd=(1, -.3, -.2), Rpole=(-1, .2, .2), pest=(26 + 66 * uk, 50))
    do_stinu(S, ds)
    ukazovak(uk > .4)
    korunuj(S, st_koruna, st=True)
    kr = float(k(t, (31.9, 0.), (32.4, 1.)))
    dr = .006 * math.sin(t * 38) * kr
    zo, stz = .62, (0, 0, 1.12)
    maly = stoji((x + .73 + dr) / zo, z=.76 - .10 * kr - .05 * hrot, yaw=-12, bend=10 + 26 * kr, hlava=(0, 24 * kr), L=((x + .73) / zo + .16, -1.10, 1.02 + .42 * kr), R=((x + .73) / zo - .16, -1.10, 1.02 + .42 * kr), Ld=(-.6, .3, .7), Rd=(.6, .3, .7), pest=(20, 20), Lpole=(1, -.4, 0), Rpole=(-1, -.4, 0))
    do_stinu(W2, maly, zoom=zo, stred=stz)
    kamera(k(t, (29.4, (.40, -3.55, .78)), (36.7, (.12, -3.75, .92), "l")), k(t, (29.4, (.0, 0, 1.50)), (36.7, (.06, 0, 1.56), "l")), 49, roll=-1.5, ruka=.003, t=t)


T_TMA = 43.62


def zhasina(t):
    """Jas lampy: bliknutí a tma."""
    if t >= T_TMA:
        return 0.
    return 1. - .75 * puls(t, 43.02, .03, .04, .05) - .9 * puls(t, 43.30, .02, .09, .04)


def Z_F(t):
    """Nikdo nikomu nevěří: stíny se otočí a odejdou, nakonec i jeho vlastní."""
    svit(zhasina(t), P=(.05, -4.3, .80), uhel=54)
    na_zemi(t)
    x = -.05
    kr = float(k(t, (38.75, 0.), (39.2, 1.), (40.6, 1.), (41.2, 0.)))      # „diví se“
    na = float(k(t, (42.1, 0.), (42.6, 1.), (43.7, 1.), (44.6, 0.)))       # natáhne ruku za svým stínem
    po = float(k(t, (43.8, 0.), (44.7, 1.)))
    L0, R0 = tel(x, -.86, 0, (.13, -.40, .69)), tel(x, -.86, 0, (-.13, -.40, .69))
    rozh = float(k(t, (36.7, 0.), (37.5, 0.), (37.9, 28.), (38.5, 28.), (38.9, 0.), (40.3, 0.), (40.7, -48.), (41.0, -48.), (41.4, 40.), (41.8, 40.), (42.2, -60.), (43.7, -60.), (44.6, 0.)))
    d = sed(x, bend=8 + 12 * po, hlava=(rozh, -4 * kr - 12 * na + 24 * po - 4), twist=-26 * na, L=V(L0).lerp(V((x + .42, -1.12, 1.02)), kr), R=V(R0).lerp(V((x - .42, -1.12, 1.02)), kr).lerp(V((x - .50, -.62, 1.42)), na),
            Ld=V((-.35, -.8, -.3)).lerp(V((.75, -.6, .15)), kr), Rd=V((.35, -.8, -.3)).lerp(V((-.75, -.6, .15)), kr).lerp(V((-.5, .7, .4)), na), Lp=V((-.3, 0, -1)).lerp(V((0, -.2, 1)), kr), Rp=V((.3, 0, -1)).lerp(V((0, -.2, 1)), kr).lerp(V((0, .3, -1)), na), pest=(26 - 20 * kr, 26 - 20 * kr), ramena=11 * kr)
    J.poza(**d, OboNahoru=max(kr, .9 * na), Mrk=max(mrk(t, 37.2, 39.9, 41.2), .3 * po), Udiv=max(.3 * kr, .5 * puls(t, 42.4, .15, .9, .3)))
    if t < T_TMA:
        T1, T2, T3, T4 = 40.25, 40.95, 41.45, 42.15           # „že už“, „nikdo“, „nikomu“, „nevěří“
        do_stinu(W1, odchod(t, T1, x - .46, -1, natoceni=18), zoom=.94, stred=(0, 0, 1.0))
        do_stinu(S2, odchod(t, T2, x + .52, 1, natoceni=-16), zoom=.96, stred=(0, 0, 1.0))
        do_stinu(W2, odchod(t, T3, x + .95, 1, natoceni=-28), zoom=.90, stred=(0, 0, 1.0))
        do_stinu(S, dict(d, hip=(x, -.86, .86), L=d["L"] + V((0, 0, .26)), R=d["R"] + V((0, 0, .26))) if t < T4 - .01 else dict(odchod(t, T4, x, -1, z=.88)))
    if t < 41.75:
        kamera(k(t, (36.7, (.14, -4.05, 1.32)), (41.75, (.08, -4.35, 1.36), "l")), (-.02, 0, 1.40), 49, ruka=.003, t=t)
    else:
        kamera(k(t, (41.75, (-.30, -3.55, 1.22)), (45.2, (-.42, -3.15, 1.20), "l")), k(t, (41.75, (-.36, 0, 1.58)), (43.6, (-.40, 0, 1.56)), (45.2, (-.22, -.3, 1.36))), 49, ruka=.003, t=t)


def bez_hlavy():
    """Pohled jeho očima: kamera je v místě hlavy."""
    J.P["neck"].scale = (.001,) * 3
    J.face.hide_render = True


def mobil_na(c, R, e):
    dej(mobil, c, R)
    for o in UI:
        o.hide_render = e <= 0
    L_mobil.location = V(c) + R @ V((0, -.02, 0))
    L_mobil.rotation_euler = (R @ V((0, -1, 0))).to_track_quat("-Z", "Y").to_euler()
    L_mobil.data.energy = 1.4 * e


def Z_G(t):
    """Pět tisíc přátel a ani jedna zpráva."""
    svit(0)
    na_zemi(t)
    x = -.05
    lz = V((x - .40, -.80, TOP + .024))                        # sem ho odloží displejem dolů
    u = float(k(t, (50.05, 0.), (50.75, 1.)))
    c0, n0 = V((x + .01, -1.27, .97)), V((0, .55, .62))
    c = c0.lerp(lz, u) + V((0, 0, .10 * math.sin(math.pi * u)))
    R = (natoc(n0).to_quaternion().slerp((Rz(20) @ Rx(90)).to_quaternion(), u)).to_matrix()
    e = 0. if u >= .93 else 1 - u
    pocet.data.body = "4 997" if t < 47.35 else "4 998" if t < 47.95 else "4 999" if t < 48.55 else "5 000"
    zp = float(k(t, (50.8, 0.), (51.2, 1.)))
    R_ = c + R @ V((.045, .050, -.120))
    d = sed(x, bend=12 - 4 * u, hlava=(-26 * u * (1 - zp), 22 - 8 * u + 6 * zp), R=R_, Rd=R @ V((-.22, -.05, 1)), Rp=R @ V((-.15, -1, 0)), pest=(26, 14), side=-5 * math.sin(math.pi * u))
    J.poza(**d, OboNahoru=.35, Mrk=max(mrk(t, 49.8), .22 + .2 * zp), OboDolu=0)
    mobil_na(c, R, e)
    if t < 49.35:
        P = c0 + V(n0).normalized() * float(k(t, (45.2, .34), (49.35, .235)))
        bez_hlavy()
        kamera(P, c0, 46, roll=2, ruka=.0012, t=t)
    else:
        kamera(k(t, (49.35, (.42, -2.35, 1.12)), (51.2, (.36, -2.20, 1.10), "l")), k(t, (49.35, (-.05, -1.0, 1.18)), (51.2, (-.12, -1.0, 1.10))), 44, ruka=.003, t=t)


T_CVAK = 51.72


def Z_H1(t):
    """Někdo rozsvítí."""
    e = float(k(t, (T_CVAK, 0.), (T_CVAK + .05, 1.)))
    svit(e)
    L_klic.location = HL + V((-.35, .25, .25))
    L_klic.rotation_euler = (V((1.2, -2.0, 1.35)) - L_klic.location).to_track_quat("-Z", "Y").to_euler()
    L_klic.data.energy = 15 * e
    prisvit((-.6, -1.0, 2.2), (1.3, -2.1, .9), 16 * e)
    if not e:                                                 # než cvakne lampa, je to jen silueta
        L_obrys.data.energy, WB.inputs[1].default_value = 26, .22
    x, y, ya = 1.08, -2.02, -128
    pu = float(k(t, (52.15, 0.), (52.6, 1.)))
    f = Rz(ya) @ V((0, -1, 0))
    s = Rz(ya) @ V((1, 0, 0))
    hc = V((x, y, 1.10)) + f * .30 + s * .10
    Rh = natoc(f + V((0, 0, .15)))
    ruka = (HL - HS * .02 + V((0, 0, .125))).lerp(V((x, y, 1.02)) + f * .30 - s * .06, pu)
    J.body.hide_render = J.face.hide_render = True            # kamera je v místě jeho očí
    M.poza(hip=(x, y, .93), yaw=ya, bend=14 - 8 * pu, side=5 * (1 - pu), look=V((-.10, -1.05, 1.36)), tilt=6 * pu, L=hc + s * .15 - V((0, 0, .06)) - f * .04, Ld=f * .5 - s * .7 + V((0, 0, .4)), Lp=-s, R=ruka if pu < 1 else hc - s * .15 - V((0, 0, .06)) - f * .04, Rd=V(f * .7 + V((0, 0, -.7))).lerp(f * .5 + s * .7 + V((0, 0, .4)), pu), Rp=V((0, 0, -1)).lerp(s, pu), pest=(30, 34),
           Usmev=float(k(t, (52.1, 0.), (52.5, .9))), OboNahoru=.35 * pu, Mrk=mrk(t, 52.0, 53.3))
    slepene(hc, Rh, SR)
    kamera(k(t, (51.2, (-.12, -1.12, 1.30)), (53.9, (.06, -1.24, 1.32), "l")), k(t, (51.2, (1.0, -1.95, 1.20)), (53.9, (1.05, -1.98, 1.32), "l")), 55, ruka=.003, t=t)


def slepene(c, R, s, st=None):
    """Slepené srdce: půlky u sebe a dvě náplasti."""
    if st:
        dej(st_srdce, c, R, s * st, stin=True)
        return
    pulky(0, c, R, .004, s)
    dej(naplast, c, R, s)


def Z_H2(t):
    """Ti opraví: Marmodl a Arnymod. Stíny konečně odpovídají skutečnosti a ze slepeného srdce je 🖤."""
    svit(1, P=(.14, -3.4, 1.0), cil=(.08, 1.32, 2.05), uhel=62)
    L_lampa.data.energy = 14
    prisvit((.0, -3.9, 1.3), (.1, -.8, 1.0), 12)
    mat("stinidlo", "#FFC868", em=1.1)
    xj, xm = -.25, .45
    zv = float(k(t, (56.35, 0.), (57.15, 1.)))
    pred = float(k(t, (54.9, 0.), (55.5, 1.)))
    hc = V((xm, -1.22, .98)).lerp(V((.10, -1.26, 1.02)), pred).lerp(V((.10, -1.20, 1.66)), zv)
    Rh = Rx(-8 + 8 * zv)
    chyt = float(k(t, (55.6, 0.), (56.1, 1.)))
    # Marmodl dosedá, pak drží srdce s ním
    mR, mL = hc + V((-SR * .40, .04, -.06)), hc + V((SR * .46, .05, -.05))
    mR = mR.lerp(hc + V((SR * .30, .06, -.15)), chyt)
    mL = mL.lerp(tel(xm, -.86, 0, (.13, -.40, .69)), chyt)
    spol = dict(L=mL, R=mR, Ld=V((-.45, -.6, .5)).lerp(V((-.35, -.8, -.3)), chyt), Rd=V((.45, -.6, .5)).lerp(V((-.35, -.2, 1)), chyt), Lp=V((-1, -.1, 0)).lerp(V((-.3, 0, -1)), chyt), Rp=V((1, -.1, 0)).lerp(V((-.7, -.7, 0)), chyt), pest=(26, 32), Lpole=(.8, .3, -.7), Rpole=V((-.6, .4, -.7)).lerp(V((.25, -.6, -.75)), chyt), tilt=0, twist=0, ramena=0, look=(0, 0, 0), side=0, fL=(xm + .10, -1.23, .12, 6, 0), fR=(xm - .10, -1.20, .12, -6, 0))
    nahoru = V(hc) + V((0, -.02, .02))
    kM = V((xj, -1.45, 1.42)).lerp(nahoru, float(k(t, (56.3, 0.), (56.7, 1.), (57.9, 1.), (58.4, 0.)))).lerp(V((-.05, -2.2, 1.40)), float(k(t, (57.9, 0.), (58.4, 1.))))
    kJ = V(k(t, (53.9, (xm, -1.45, 1.46)), (54.45, (xm, -1.45, 1.42)), (54.75, (-.80, -1.30, 1.22)), (55.05, (-.75, -1.30, 1.22)), (55.45, tuple(hc)), (56.3, tuple(hc)), (56.7, tuple(nahoru)), (57.9, tuple(nahoru)), (58.4, (.20, -2.2, 1.40))))
    sm = float(k(t, (53.9, 0.), (54.75, 1.)))
    stoj_ = dict(spol, hip=(xm, -1.05, .90), yaw=0, pitch=8, bend=14, look=kM)
    kl = float(k(t, (58.2, 0.), (58.9, 1.)))                  # skloní hlavy k sobě
    dm = smes(stoj_, dict(spol, hip=(xm, -.86, .575), yaw=0, pitch=4, bend=6 - 3 * zv, side=-5 * kl, tilt=-9 * kl, ramena=5 * zv, look=kM), sm)
    M.poza(**dm, Usmev=.9, OboNahoru=.3, Mrk=max(mrk(t, 54.6, 56.2), .9 * puls(t, 58.9, .2, 2, .2)))
    do_stinu(W1, dm)
    jL = V(tel(xj, -.86, 0, (.13, -.40, .69))).lerp(hc + V((-SR * .30, .06, -.15)), chyt)
    dj = sed(xj, bend=8 - 4 * zv, hlava=(0, 0), look=kJ, side=5 * kl, tilt=9 * kl, L=jL, Ld=V((-.35, -.8, -.3)).lerp(V((.35, -.2, 1)), chyt), Lp=V((-.3, 0, -1)).lerp(V((.7, -.7, 0)), chyt), Lpole=V((.6, .4, -.7)).lerp(V((-.25, -.6, -.75)), chyt), pest=(28, 26), ramena=4 * zv)
    J.poza(**dj, Usmev=float(k(t, (54.2, 0.), (54.7, .5), (56.0, .7), (56.8, 1.))), Udiv=.6 * puls(t, 53.9, .05, .35, .3), OboNahoru=float(k(t, (53.9, .9), (54.6, .3))), Mrk=max(mrk(t, 55.3, 57.6), .9 * puls(t, 59.0, .2, 2, .2)))
    do_stinu(S, dj)
    slepene(hc, Rh, SR)
    if zv > 0.02:
        ve = 1 + .9 * float(k(t, (56.45, 0.), (57.25, 1.)))
        slepene(hc + V((0, 0, .08 * (ve - 1))), Rh, SR, st=ve)
    # Arnymod vyskočí zleva na postel, projde za Jarposem a sedne si mezi ně
    f = (t - 53.75) * 24
    let = min(1., max(0., (f - 12) / 12))
    TX, TY = .10, -.70
    dop = V((-.66, -.22, .606))                               # dopad na deku
    if t < 54.95:
        A.poza(kde=V((-1.52, -.22, 0)) + V((0, 0, dop.z * let + .12 * 4 * let * (1 - let))), yaw=90, akce=("Jump", max(1, min(54, 5 + f))), mavni=(6, t * 4), Usmev=.4)
    else:
        u = min(1., (t - 54.95) / 1.85)
        cesta = lambda q: V((-.66 + (TX + .66) * min(1, q / .62), -.22 - .48 * max(0, (q - .45) / .55), .606 - .07 * min(1, max(0, (q - .72) / .12))))
        smer = cesta(min(1, u + .06)) - cesta(max(0, u - .06))
        yaw_ = math.degrees(math.atan2(smer.x, -smer.y)) if u < .93 else 0
        yaw_ = float(k(t, (54.95, 90.), (55.2, yaw_))) if t < 55.2 else yaw_
        sedi = float(k(t, (56.80, 0.), (57.25, 1.)))
        tul = float(k(t, (58.2, 0.), (58.7, 1.)))
        kr_ = 1 + (u * 1.27 / .19 * 24) % 24                  # délka cesty / krok
        nah = float(k(t, (56.6, 0.), (57.1, 1.), (58.1, 1.), (58.5, 0.)))
        A.poza(kde=cesta(u), yaw=yaw_, akce=("Walk", kr_), mix=("Sed", 49, sedi), Usmev=1, krk=(-12 * tul, -30 * nah, 0), hl=(0, 0, 14 * tul), Mrk=max(mrk(t, 56.3), tul), mavni=(6, t * 3))
    kamera(k(t, (53.9, (.06, -4.45, 1.22)), (56.2, (.10, -3.85, 1.28), "l"), (60.0, (.10, -3.45, 1.45))), k(t, (53.9, (.02, 0, 1.22)), (56.2, (.03, 0, 1.30)), (57.6, (.05, 0, 1.72)), (60.0, (.05, 0, 1.78))), 48, ruka=.003, t=t)


ZABERY = [(0, 5.6, Z_A), (5.6, 14.2, Z_B), (14.2, 21.6, Z_C), (21.6, 29.4, Z_D), (29.4, 36.7, Z_E), (36.7, 45.2, Z_F), (45.2, 51.2, Z_G), (51.2, 53.9, Z_H1), (53.9, 60.01, Z_H2)]


def nastav(t):
    """Celý stav scény v čase t."""
    for o in (*VIDITELNE, *ST_REKV, *(q.body for q in STINY), M.body, M.face, J.body, J.face):
        o.hide_render = True
    L_mobil.data.energy = 0
    J.P["neck"].scale = (1, 1, 1)
    ukazovak(False)
    L_klic.location, L_klic.rotation_euler = (.95, -2.5, 1.35), (V((-.05, -.9, 1.15)) - V((.95, -2.5, 1.35))).to_track_quat("-Z", "Y").to_euler()
    f = next(f for a, b, f in ZABERY if a <= t < b)
    A.poza(videt=False)
    for o in ((J.body, J.face) if f is not Z_H1 else ()) + ((M.body, M.face) if f in (Z_H1, Z_H2) else ()):
        o.hide_render = False
    f(t)


def foto():
    """Společná fotka do rámečku: opravdový render obou postav."""
    for o in (*VIDITELNE, *ST_REKV, *(q.body for q in STINY)):
        o.hide_render = True
    A.poza(videt=False)
    svetlo("vecer", 1, .6)
    prisvit((.5, -3.6, 1.9), (0, -1.6, 1.4), 60)
    J.poza(hip=(-.17, -1.6, .95), yaw=10, tilt=8, L=(.36, -1.50, 1.30), Ld=(.3, -.9, -.2), Lpole=(.2, 1, -.3), Usmev=1, side=3)
    M.poza(hip=(.19, -1.66, .92), yaw=-12, tilt=-13, side=-4, R=(-.07, -1.86, 1.18), Rd=(-.8, .3, .4), Rp=(-.2, 1, 0), Usmev=1, Mrk=0)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 560, 700, 100
    sc.cycles.samples = 32
    kamera((0, -3.4, 1.55), (0, -1.6, 1.50), 30)
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "foto":
        foto()
    elif argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
