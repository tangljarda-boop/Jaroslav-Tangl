"""
„Taxi a kapr“ – YouTube Short 9:16, 60 s, 24 sn./s. Hrají Taxikářmod (taxikarmod), Jaramod (Jarpos v zimním) a kapr.
Zimní podvečer před západem slunce, lehce sněží; auto má barvy #E1C44E a #E46D3F.

Spuštění:  blender -b -P taxi_modely.py                      postaví modely (jednou)
           blender -b -P taxi_scena.py -- foto               vyfotí rodinu u stolu (taxi_foto.png)
           blender -b -P taxi_scena.py -- render 0 2         vyrenderuje každý 2. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20  (jen náhledy v daných sekundách)  SCALE=60 (procenta z 1080×1920)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "taxi_out"))
from taxi_ulice import *          # noqa: E402,F403 – ulice, obloha, částice a s nimi i jadro3d

sc.cycles.denoising_prefilter = "ACCURATE"                    # za průhledným sklem jinak zůstává zrní; čas stejný

FOTO = os.path.join(HERE, "taxi_foto.png")
# začátky vět a kdo mluví (T = taxikář, J = Jaramod)
ZAC = [.5, 3.1, 8.7, 10.4, 13.6, 19.7, 26.9, 29.6, 32.6, 35.4, 36.7, 39.2, 43.2, 45.0, 53.0]
KDO = "TTTJJTTTTJJTTTT"
nacti("Jaramod")
nacti("Kapr")
nacti("Taxi")
O = bpy.data.objects
I4 = Matrix.Identity(4)
T = lambda *p: Matrix.Translation(p)


# ============================================================================ pusa podle skutečné hlasitosti hlasu
def nacti_usta():
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "TJ"}
    for i, (z, c) in enumerate(zip(ZAC, KDO)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/taxi_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        n0 = round(z * FPS)
        u[c][n0:n0 + len(e)] = np.minimum(1, e / max(e.max() * .6, 1e-6))
    return u


USTA = nacti_usta()


def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


# ============================================================================ herci
class Ridic(Muz):
    """Taxikářmod: jiná kostra než Jarpos (bez ovladačů, ruce v klidu šikmo dolů)."""
    PATER = (("spine", .5, .5, .5), ("chest", .5, .5, .5))
    KRK = (("neck", .4), ("head", .6))
    PROSTREDNIK, DLAN = "f_middle.01", (-.7, 0, -.7)

    def __init__(self):
        with bpy.data.libraries.load(f"{HERE}/models/taxikarmod/taxikarmod_rig.blend") as (a, b):
            b.objects = ["kostra", "taxikarmod", "taxikarmod_obrys"]
        for o in b.objects:
            sc.collection.objects.link(o)
        self.arm, self.body, self.face = b.objects
        for o in b.objects:
            if o.animation_data:
                o.animation_data_clear()
        if self.body.data.shape_keys.animation_data:
            self.body.data.shape_keys.animation_data_clear()
        for q in self.arm.pose.bones:
            q.bone.use_inherit_rotation = True                 # páteř měla dědění otočení vypnuté a trup pak zůstával stát
            for c in list(q.constraints):
                q.constraints.remove(c)
        self.priprav(self.body)

    def pest(self, s, a):
        sg = 1 if s == ".L" else -1
        for f in ("index", "middle", "ring", "pinky"):
            for i in (1, 2, 3):
                b = f"f_{f}.0{i}{s}"
                r_ = self.rest[b]
                self.P[b].rotation_quaternion = (r_.transposed() @ Ry(sg * a) @ r_).to_quaternion()
        for i in (2, 3):
            b = f"thumb.0{i}{s}"
            r_ = self.rest[b]
            self.P[b].rotation_quaternion = (r_.transposed() @ Ry(sg * a * .5) @ r_).to_quaternion()


J, D = Muz("Jaramod"), Ridic()


class Kapr:
    """Ohebný kapr: tělo se ohýbá podél páteře, hlava je pevná; oči, víčka a pusa mají vlastní pohyb."""
    KOTVA = .30                                                # místo na těle, které drží v hladině vody

    def __init__(self):
        self.o, self.cepice = O["Kapr"], O["Cepicka"]
        me = self.o.data
        n = len(me.vertices)
        a = np.empty(n * 3)
        me.vertices.foreach_get("co", a)
        self.co = a.reshape(-1, 3)
        c = np.empty(n, int)
        me.attributes["cast"].data.foreach_get("value", c)
        self.cast = c

    def poza(self, M, hlava=(0, 0, 0), telo=90, ohyb=0, faze=0, pusa=.35, usmev=0, look=(0, 0), vicko=.12, oci=1., vys=0, mav=0, cepice=False):
        """M = matice tašky; hlava = (otočení, zdvih, náklon) ve stupních; look = kam koukají zornice (do strany, nahoru)."""
        X, c = self.co.copy(), self.cast
        for sg, zo, vi, ok in ((1, 1, 3, 8), (-1, 2, 4, 9)):
            o_ = np.array((sg * .040, .050, .040))
            B = basis(V((sg * .62, -.78, .06)).normalized(), V((0, 0, 1)))
            otoc = lambda ids, R: X.__setitem__(ids, (X[ids] - o_) @ np.array(R).T + o_)
            otoc(c == zo, Matrix.Rotation(rad(look[0]), 3, B.col[1]) @ Matrix.Rotation(rad(look[1]), 3, B.col[2]))
            otoc(c == vi, Matrix.Rotation(-rad(78) * vicko, 3, B.col[2]))
            ids = (c == zo) | (c == vi) | (c == ok)
            X[ids] = (X[ids] - o_) * oci + o_
        p = c == 5
        X[p, 0] *= 1.12 - .25 * pusa + .25 * usmev
        X[p, 2] = -.004 + (X[p, 2] + .004) * (.42 + 1.0 * pusa) + usmev * 16 * X[p, 0] ** 2
        X[p, 1] -= .010 * pusa
        f = (c == 7) & (np.abs(X[:, 0]) > .05)
        d_, u_ = np.abs(X[f, 0]) - .05, rad(48) * mav
        X[f, 0], X[f, 2] = np.sign(X[f, 0]) * (.05 + d_ * math.cos(u_)), X[f, 2] + d_ * math.sin(u_)
        X[:, 2] *= 1 - .6 * np.clip((X[:, 1] - .38) / .09, 0, 1) * (telo > 45)          # ocas se v tašce složí
        ys = np.linspace(0, .56, 29)
        h = np.clip((ys - .10) / .15, 0, 1)
        h = h * h * (3 - 2 * h)
        el = hlava[1] * (1 - h) + telo * h
        ya = hlava[0] * (1 - h) + ohyb * np.sin(faze - ys * 9) * np.clip(.35 + ys * 1.6, 0, 1)
        R = np.array([np.array(Rz(b) @ Rx(-a) @ Ry(hlava[2] * (1 - q))) for a, b, q in zip(el, ya, h)])
        P = np.zeros((29, 3))
        for i in range(28):
            P[i + 1] = P[i] + (R[i] + R[i + 1])[:, 1] / 2 * (ys[1] - ys[0])
        P -= P[round(self.KOTVA / .02)]
        u = np.clip(X[:, 1], 0, .5599) / .02
        i, w = u.astype(int), (u % 1)[:, None]
        zb = np.stack([X[:, 0], X[:, 1] - np.clip(X[:, 1], 0, .56), X[:, 2]], 1)
        Y = (P[i] + np.einsum("nij,nj->ni", R[i], zb)) * (1 - w) + (P[i + 1] + np.einsum("nij,nj->ni", R[i + 1], zb)) * w
        self.o.data.vertices.foreach_set("co", Y.ravel())
        self.o.data.update()
        self.o.matrix_world = K = M @ T(0, 0, .312 + vys)
        self.o.hide_render = False
        q = Matrix([list(x) for x in R[0]])
        self.hlava = K @ (T(*P[0]) @ q.to_4x4())
        self.cepice.hide_render = not cepice
        self.cepice.matrix_world = self.hlava @ T(.004, .088, .074) @ (Rx(-14) @ Ry(-10)).to_4x4()


K = Kapr()
TASKA, UCHA = O["Taska"], O["Taska_ucha"]


def taska(M, ucha=1.):
    for o in (TASKA, UCHA):
        o.hide_render = False
        o.matrix_world = M
    UCHA.matrix_world = M @ T(0, 0, .315) @ Matrix.Diagonal((1, 1 + .9 * (1 - ucha), ucha, 1)) @ T(0, 0, -.315)
    return M


def v_ruce(ruka, yaw=0, kyv=(0, 0)):
    """Taška visí na uchu z dlaně; kyv = výkyv ve stupních kolem dvou os."""
    return T(*ruka) @ (Rx(kyv[0]) @ Ry(kyv[1]) @ Rz(yaw)).to_4x4() @ T(0, 0, -.625)


# ============================================================================ taxi: pružení, kola, dveře, volant
AUTO = O["Taxi"]
PRUZ = bpy.data.objects.new("Pruzeni", None)
sc.collection.objects.link(PRUZ)
PRUZ.parent = AUTO
KOLA = [O[f"Taxi_kolo{i}"] for i in range(4)]
for o in list(AUTO.children):
    if o not in KOLA and o is not PRUZ:
        o.parent = PRUZ
DVERE, VOLANT, VUNE, PAKA = (O["Taxi_" + n] for n in ("dvere", "volant", "vune", "paka"))
ZRCATKO, ZR_S = O["Taxi_zrcatko"], V((.42, 0, 1.585))
RK = .335
SVETLOMETY = []
for sg in (-1, 1):
    s_ = lampa(f"Svetlomet{sg}", "SPOT", (2.30, sg * .60, .68), (9, sg * .75, .0), 900, "#FFD894", spot_size=rad(56), spot_blend=.7, shadow_soft_size=.05)
    s_.parent = PRUZ
    q_ = paprsky(f"Kuzel_svetla{sg}", 3.4, .085, .62, "#FFE3A6", .42, PRUZ)
    q_.location, q_.rotation_euler = s_.location, s_.rotation_euler
    SVETLOMETY.append(s_)
L_brzdy = lampa("Brzdy_sv", "AREA", (-2.45, 0, .66), (-4, 0, .3), 8, "#FF3A28", size=.7)
L_brzdy.parent = PRUZ
L_int = lampa("Interier_sv", "AREA", (-.45, 0, 1.66), (-.45, 0, 0), 5, "#FFC48A", size=.8)
L_int.parent = PRUZ
L_vypln = lampa("Vypln", "AREA", (3, -3, 2), (0, 0, 1), 60, "#CFDcff", size=1.6)
L_lucerna = lampa("Lucerna_sv", "POINT", (0, 0, 3), (0, 0, 0), 0, "#FFC16E", shadow_soft_size=.12)
L_dum = lampa("Dum_sv", "AREA", (.4, -4.45, 1.7), (.4, 0, .3), 0, "#FFBE74", size=2.6)
ULICE = postav()
SVET, SLUNCE_L, KOTOUC = obloha()
VLOCKY = Roj("Vlocky", 900, mat("vlocka", "#FFFFFF", em=.35))
PARA = Roj("Para", 70, mat("para", "#EEF2FC", em=.12), hruby=False)
nt_ = bpy.data.materials["para"].node_tree                     # napůl průsvitná pára
tr_, em_, ad_ = nt_.nodes.new("ShaderNodeBsdfTransparent"), nt_.nodes.new("ShaderNodeEmission"), nt_.nodes.new("ShaderNodeAddShader")
tr_.inputs[0].default_value, em_.inputs[0].default_value, em_.inputs[1].default_value = (.5, .5, .5, 1), srgb("#D9E0F2"), .42
nt_.links.new(tr_.outputs[0], ad_.inputs[0])
nt_.links.new(em_.outputs[0], ad_.inputs[1])
nt_.links.new(ad_.outputs[0], next(q for q in nt_.nodes if q.type == "OUTPUT_MATERIAL").inputs[0])
POT = Obj("Krupej").ball((0, 0, 0), (.006, .006, .008), mat("krupej", "#A9DDF5", .15, em=.35), 1).cyl((0, 0, .004), (0, 0, .018), .0052, .0004, mat("krupej", "#A9DDF5", .15, em=.35), 6).done()
STOVKA = Obj("Stovka").box((0, 0, 0), (.150, .002, .075), mat("bankovka", "#8FC7B5")).box((.045, 0, .004), (.036, .003, .052), mat("bankovka2", "#5F9A8C")).ball((.045, -.0015, .010), (.012, .002, .015), mat("bankovka3", "#E9F2E6"), 1).done()
for sy, ro in ((-.0022, 0), (.0022, 180)):
    napis(f"Stovka_t{ro}", "100", .040, (-.026 if ro == 0 else .026, sy, .002), mat("bankovka4", "#2D5B55"), (90, 0, ro), STOVKA)
m_foto = mat("fotka", "#FFFFFF")
if os.path.exists(FOTO):
    tx = m_foto.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(FOTO)
    b_ = next(n for n in m_foto.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    m_foto.node_tree.links.new(tx.outputs[0], b_.inputs["Base Color"])
    m_foto.node_tree.links.new(tx.outputs[0], b_.inputs["Emission Color"])
    b_.inputs["Emission Strength"].default_value = .35
FOTKA = Obj("Fotka_papir").box((0, .002, -.012), (.172, .003, .226), mat("papir", "#F6F1E6")).done()
me_ = bpy.data.meshes.new("Fotka")
me_.from_pydata([(-.076, 0, -.095), (.076, 0, -.095), (.076, 0, .095), (-.076, 0, .095)], [], [(0, 1, 2, 3)])
me_.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
me_.materials.append(m_foto)
f_ = bpy.data.objects.new("Fotka", me_)
sc.collection.objects.link(f_)
f_.parent = FOTKA

# záře kolem světel (jen to, co je jasnější než sníh)
tr_ = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
tr_.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl_, gl_, go_ = tr_.nodes.new("CompositorNodeRLayers"), tr_.nodes.new("CompositorNodeGlare"), tr_.nodes.new("NodeGroupOutput")
for n_, v_ in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.35), ("Strength", .55), ("Size", .55), ("Saturation", 1.0)):
    next(i for i in gl_.inputs if i.name == n_).default_value = v_
tr_.links.new(rl_.outputs["Image"], gl_.inputs[0])
tr_.links.new(gl_.outputs["Image"], go_.inputs[0])
sc.compositing_node_group = tr_
sc.render.use_compositing = True
sc.render.compositor_device = "CPU"                            # stroj nemá grafickou kartu
sc.cycles.transparent_max_bounces = 6


RAZENI = [.9, 16.62, 19.15, 32.3, 49.6, 52.55, 57.7]           # kdy řidič sáhne na řadicí páku


def paka(t):
    """Řazení: (jak moc je ruka na páce 0…1, náklon páky ve stupních)."""
    u = 10.
    for i, a in enumerate(RAZENI):
        u = float(k(t, (a + .36, u), (a + .58, 10. * (-1) ** (i + 1))))
    return max(puls(t, a, .30, .42, .32) for a in RAZENI), u


def auto(x=0., y=0., yaw=0., draha=0., klop=0., zhoup=0., naklon=0., dvere=0., rejd=0., t=0.):
    """Postaví taxi: draha = ujetá dráha (točí koly), klop/naklon = předozadní/boční náklon karoserie ve stupních."""
    AUTO.matrix_world = A = T(x, y, 0) @ Rz(yaw).to_4x4()
    global KAROS                                               # matrix_local vrací hodnotu z minulého snímku, proto si ji pamatuji
    PRUZ.matrix_local = KAROS = T(0, 0, zhoup) @ T(0, 0, .5) @ (Ry(klop) @ Rx(naklon)).to_4x4() @ T(0, 0, -.5)
    for i, o in enumerate(KOLA):
        o.rotation_mode = "XYZ"
        o.rotation_euler = (0, draha / RK, rad(rejd) if i < 2 else 0)
    DVERE.rotation_euler = (0, 0, rad(dvere))
    VOLANT.rotation_euler = (Ry(24) @ Rx(-rejd * 6)).to_euler()
    auto.rejd = rejd
    PAKA.rotation_euler = (0, rad(paka(t)[1] - 6), 0)
    VUNE.rotation_euler = (rad(7 * math.sin(t * 5.1) + naklon * 4), rad(5 * math.sin(t * 4.3 + 1) - klop * 6), t * .6)
    return A @ KAROS


def zrcatko(oko, cil):
    """Natočí zpětné zrcátko tak, aby oko v jeho středu vidělo cíl (souřadnice vozu)."""
    q = ((V(oko) - ZR_S).normalized() + (V(cil) - ZR_S).normalized()).normalized()
    ZRCATKO.rotation_mode = "QUATERNION"
    ZRCATKO.rotation_quaternion = basis(-q, V((0, 0, 1))).to_quaternion() @ basis(V((1, 0, 0)), V((0, 0, 1))).to_quaternion().inverted()


def cesta(posun):
    ULICE.location.x = -(posun % P_)


def jizda(t):
    """Drobné chvění karoserie při jízdě."""
    return dict(zhoup=.006 * math.sin(t * 13) + .004 * math.sin(t * 21 + 1), klop=.25 * math.sin(t * 6.3), naklon=.35 * math.sin(t * 4.7 + .5), t=t)


# ============================================================================ pózy
def sedi(x, y, s=1., **kw):
    """Sedí v autě a kouká dopředu (+X), souřadnice vozu."""
    d = dict(hip=(x, y, .57), yaw=90, pitch=-9, bend=15, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=(x + .34, y + .15, .82), R=(x + .34, y - .15, .82), Ld=(1, -.15, -.25), Rd=(1, .15, -.25), Lpole=(-.4, .6, -.6), Rpole=(-.4, -.6, -.6),
             pest=(20, 20), fL=(x + .64, y + .15, .44, 90, 0), fR=(x + .64, y - .15, .44, 90, 0), kolena=(.35, 0, 1))
    d.update(kw)
    return d


def stoji(x, y, yaw, **kw):
    """Stojí na zemi (chodník je o 12 cm výš než silnice)."""
    q = lambda *p: tuple(tel(x, y, yaw, p))
    d = dict(hip=(x, y, 1.06), yaw=yaw, pitch=0, bend=4, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=q(.30, -.08, 1.04), R=q(-.30, -.08, 1.04), Ld=(0, 0, -1), Rd=(0, 0, -1), Lpole=tuple(Rz(yaw) @ V((.45, .75, -.45))), Rpole=tuple(Rz(yaw) @ V((-.45, .75, -.45))),
             pest=(24, 24), fL=(*q(.14, -.02, .235), yaw + 9, 0), fR=(*q(-.14, .02, .235), yaw - 9, 0), kolena=tuple(Rz(yaw) @ V((0, -1, .1))))
    d.update(kw)
    return d


def opily(t, sila=1.):
    """Podnapilé kývání celého těla, hlava se zpožďuje."""
    a = math.sin(t * 1.9) + .4 * math.sin(t * 3.1 + 1)
    return dict(side=5 * sila * a, tilt=7 * sila * (math.sin(t * 1.9 - .8) + .3 * math.sin(t * 2.7)))


def vyraz_J(t, **kw):
    """Jaramodův obličej: přimhouřené oči, úsměv, pusa podle hlasu."""
    u = usta(t, "J")
    d = dict(Mrk=max(.30, mrk(t, *np.arange(1.1, 60, 3.3))), Usmev=.75 * (1 - .5 * u), Udiv=.85 * u, OboNahoru=.35)
    d.update(kw)
    return d


def vyraz_D(t, **kw):
    u = usta(t, "T")
    d = dict(prekvapeni=.62 * u, radost=.35 * (1 - u), zavrene_oci=mrk(t, *np.arange(2.3, 60, 3.7)))
    d.update(kw)
    return d


def uchop(bod, prsty, dlan):
    """Zápěstí řidiče tak, aby dlaň ležela na bodu: prsty = směr prstů, dlan = kam se dlaň dívá."""
    p, n_ = V(prsty).normalized(), V(dlan).normalized()
    return V(bod) - p * .078 - n_ * .026


def za_volantem(t, **kw):
    """Řidič drží volant na deseti a dvou hodinách (věnec Ø 35 cm, střed .60, .42, .965); podle RAZENI řadí pravou rukou."""
    w = {}
    for s_, a in (("L", 24), ("R", 156)):
        a = rad(a - auto.rejd * 6)
        ven = Ry(24) @ V((0, math.cos(a), math.sin(a)))        # od středu volantu k ruce
        pr = Ry(24) @ V((1, 0, 0)) + V((0, 0, .25))
        w[s_], w[s_ + "d"], w[s_ + "p"] = uchop(V((.60, .42, .965)) + ven * .175, pr, -ven), pr, -ven
    m, u = paka(t)
    hl = V((.36, .06, .47)) + Ry(u - 6) @ V((0, 0, .375))
    pr, dl = V((.85, -.10, -.35)), V((-.25, -.10, -1))
    w["R"], w["Rd"], w["Rp"] = w["R"].lerp(uchop(hl, pr, dl), m) + V((-.05, 0, .06)) * 4 * m * (1 - m), w["Rd"].lerp(pr, m), w["Rp"].lerp(dl, m)
    d = sedi(.02, .42, **{a: tuple(b) for a, b in w.items()}, pest=(58, 58 - 22 * m), pitch=-7, bend=12, fL=(.70, .56, .44, 90, 0), fR=(.72, .30, .44, 90, 0))
    d.update(kw)
    return d


def otoceny(t, **kw):
    """Řidič se přes pravé rameno otočí dozadu, pravá ruka na opěradle vedle."""
    d = za_volantem(t, hip=(.03, .40, .57), twist=-52, bend=8, R=(-.22, .02, 1.17), Rd=(-.45, -.85, -.2), Rp=(-.2, 0, -1), Rpole=(.2, -.5, -.8), pest=(46, 14))
    d.update(kw)
    return d


def do_zrcatka(t, w=1., **kw):
    """Řidič drží volant a jen očima (a hlavou) kouká do zpětného zrcátka."""
    d = za_volantem(t)
    d["hlava"], d["twist"] = (-42 * w, -17 * w), -6 * w
    d.update(kw)
    return d


def rekni(q, M, d, **obl):
    """Zapózuje postavu v prostoru vozu nebo světa (M) a ukáže ji."""
    for o in (q.body, q.face):
        o.hide_render = False
    q.arm.matrix_world = M
    q.poza(**d, **obl)


def vypln(kde, cil, e, barva="#D3DEFF", size=1.6):
    L_vypln.location, L_vypln.data.energy, L_vypln.data.size, L_vypln.data.color = kde, e, size, srgb(barva)[:3]
    L_vypln.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()


def svit_lucerny(posun, i=0, e=90):
    e *= 1.8
    x, y, sg = LUCERNY[i]
    L_lucerna.location, L_lucerna.data.energy = (x - posun, y - sg * .45, 3.02), e


OBL = []                                                       # obláčky páry a sněhu tohoto snímku


def dech(t, kde, smer, per=1.7, f=0.):
    """Obláček dechu u pusy."""
    a = ((t + f) % per) / per
    for i in range(3):
        u = a * 1.5 - i * .12
        if 0 < u < 1:
            OBL.append((V(kde) + V(smer) * (.05 + .26 * u) + V((.02 * i, .015 * i, .10 * u * u)), (.007 + .020 * u) * math.sin(math.pi * u) ** .6))


def vyfuk(t, M, sila=1.):
    for i in range(9):
        u = (t * .9 + i / 9) % 1
        OBL.append((M @ V((-2.36 - .75 * u * sila, .52 + .06 * math.sin(i * 5), .30 + .34 * u)), (.03 + .11 * u) * math.sin(math.pi * u) ** .5 * sila))


def rozstrik(t, M, v):
    """Sníh od kol při jízdě nebo brzdění; v = 0…1."""
    if v < .03:
        return
    for i in range(28):
        u = (t * 2.6 + i / 28) % 1
        x0, y0 = ((-1.36, -.98), (-1.36, .98), (1.40, -.98), (1.40, .98))[i % 4]
        OBL.append((M @ V((x0 - .25 - 1.1 * u * v, y0 + math.copysign(.28 * u, y0) + .05 * math.sin(i * 7), .06 + .75 * v * u * (1 - u) * (1.2 + .6 * math.sin(i * 3)))), .055 * v * (1 - u) ** .6 * (1 + .5 * math.sin(i * 11))))


# ============================================================================ CHOREOGRAFIE – každý záběr jen z času t
STANI = .55                                                    # kde taxi zastaví u chodníku
ST_J = (-.75, -1.95)                                           # kde stojí Jaramod (v souřadnicích vozu)


def prijezd(t, t1, dr, x1):
    """Brzdění do zastavení v čase t1 z dráhy dr."""
    a = 2 * dr / t1 ** 2
    return x1 - .5 * a * max(0, t1 - t) ** 2


def Z_A1(t):
    """Háček: opilec mává na taxík živým kaprem v igelitce."""
    cesta(0)
    x = prijezd(t, 2.55, 24, STANI)
    brzdi = float(k(t, (0, .5), (1.2, 1.), (2.5, 1.), (2.62, 0.)))
    zp = -1.1 * math.exp(-max(0, t - 2.55) * 5) * math.cos(max(0, t - 2.55) * 14) if t > 2.55 else 1.0 * brzdi
    M = auto(x, 0, 0, x, klop=zp if t < 2.55 else -zp * -.8, t=t)
    rozstrik(t, M, min(1., (2.55 - t) / 1.2) if t < 2.55 else 0)
    vyfuk(t, M)
    rekni(D, M, za_volantem(t, hlava=(-24 * float(k(t, (1.6, 0.), (2.2, 1.))), 0)), **vyraz_D(t))
    jx, jy = ST_J[0] + STANI, ST_J[1]
    mav = float(k(t, (0, 1.), (1.9, 1.), (2.7, 0.)))
    w = math.sin(t * 6.4)
    ru = V((jx + .46 + .03 * w, jy - .26, 1.90 + .07 * w)).lerp(V((jx + .32, jy + .12, 1.08)), 1 - mav)
    d = stoji(jx, jy, 125, **opily(t, 1.1), hlava=(8, -6), R=tuple(ru), Rd=(.25, .1, .9) if mav > .5 else (0, 0, -1), Rp=(0, 1, 0), pest=(26, 70), bend=4 + 3 * math.sin(t * 1.9 + 1))
    d["hip"] = (jx + .035 * math.sin(t * 1.9), jy + .03 * math.sin(t * 1.5 + 1), 1.05)
    rekni(J, I4, d, **vyraz_J(t, Usmev=1, Mrk=max(.25, mrk(t, 1.3))))
    B = taska(v_ruce(J.dlan(".R"), 70, (9 * math.cos(t * 6.4 - .8) * mav, 11 * math.sin(t * 6.4 - .8) * mav + 5 * math.sin(t * 2))))
    K.poza(B, hlava=(16 * math.sin(t * 6.4 - 1.6), 6, 6 * math.sin(t * 5)), ohyb=10, faze=t * 9, pusa=.5 + .5 * math.sin(t * 9), look=(10, -5), vicko=0, oci=1.12, mav=math.sin(t * 13))
    dech(t, J.bod("head", (0, -.17, 1.60)), (.6, .3, .1))
    svit_lucerny(0, 0, 95)
    vypln((5.2, -3.6, 2.4), (jx, jy, 1.2), 95)
    kamera(k(t, (0, (1.95, -2.50, 1.42)), (.5, (2.05, -2.50, 1.41), "l"), (3.0, (5.3, -2.55, 1.18), "s")), k(t, (0, (-1.6, -1.78, 1.46)), (.5, (-1.6, -1.76, 1.45), "l"), (3.0, (-1.6, -.92, 1.08), "s")), 55, ruka=.004, t=t)


def Z_A2(t):
    """Detail tašky v jedné ruce, za ní svítí žluté dveře s nápisem TAXI."""
    cesta(0)
    M = auto(STANI, 0, 0, 0, t=t, zhoup=.002 * math.sin(t * 40))
    vyfuk(t, M)
    jx, jy = STANI + .26, -1.95
    vz = float(k(t, (4.75, 0.), (5.35, 1.)))
    d = stoji(jx, jy, 78, **opily(t, .8), hlava=(-46, 16 - 8 * vz), R=(jx + .06, jy - .34, 1.07), Rd=(0, 0, -1), Rp=(0, 1, 0), pest=(24, 70))
    d["hip"] = (jx + .03 * math.sin(t * 1.9), jy, 1.06)
    rekni(J, I4, d, **vyraz_J(t))
    rekni(D, M, za_volantem(t, hlava=(-55, 4)), **vyraz_D(t))
    c = math.sin(t * 2.3)
    plac = puls(t, 4.05, .05, .25, .12)                        # plácne sebou
    B = taska(v_ruce(J.dlan(".R"), -4 + 5 * c, (2 * c, 4 * math.sin(t * 2.1) + 9 * plac * math.sin(t * 40))))
    ko = float(k(t, (3.0, 50.), (3.45, 50.), (3.75, 0.)))      # podívá se do kamery
    K.poza(B, hlava=(ko - 12 * vz + 16 * plac * math.sin(t * 34), 2 + 5 * math.sin(t * 2), 8 * plac * math.sin(t * 30)), ohyb=5 + 22 * plac, faze=t * (5 + 0 * plac) + 20 * plac, pusa=.35 + .3 * math.sin(t * 5.5) + .3 * plac, look=(0, 0), vicko=max(.05, mrk(t, 3.95, 4.7)), oci=1.05, mav=.6 * math.sin(t * 9))
    for i in range(6):                                         # kapky z tašky
        u = (t - 4.08) / .5 - i * .05
        if 0 < u < 1:
            OBL.append((B @ V(((-1) ** i * (.05 + .16 * u), -.03 * i * u, .32 + .75 * u * (1 - u) - .1 * u)), .010 * (1 - u)))
    svit_lucerny(0, 0, 60)
    vypln((jx + .9, jy - 2.2, 1.9), (jx, jy, .9), 34, size=1.2)
    kamera(k(t, (3.0, (jx + .30, jy - 1.55, .92)), (4.6, (jx + .16, jy - 1.30, .86), "l"), (5.6, (jx + .10, jy - 1.55, 1.12))), k(t, (3.0, (jx + .04, jy, .84)), (4.6, (jx + .04, jy, .84), "l"), (5.6, (jx + .02, jy, 1.18))), 47, ruka=.004, t=t)


SED_J = (-1.02, -.42)                                          # Jaramodovo místo vzadu
KLIN = (-.80, -.42, .655)                                      # kde stojí taška na klíně


def objima(t, x=SED_J[0], y=SED_J[1], **kw):
    """Jaramod sedí a oběma rukama objímá tašku na klíně."""
    d = sedi(x, y, pitch=-6, bend=17, L=(x + .27, y + .17, .86), R=(x + .27, y - .17, .84), Ld=(.75, -.65, .1), Rd=(.75, .65, .1), Lp=(-.3, -.95, 0), Rp=(-.3, .95, 0), Lpole=(-.5, .6, -.5), Rpole=(-.5, -.6, -.5), pest=(34, 34),
             fL=(x + .66, y + .20, .44, 84, 0), fR=(x + .66, y - .20, .44, 96, 0))
    d.update(kw)
    return d


def na_klin(dx=0, dy=0, sk=0, yaw=90):
    return T(KLIN[0] + dx, KLIN[1] + dy, KLIN[2]) @ (Rz(yaw) @ Rx(sk)).to_4x4()


def Z_A3(t):
    """Nasedá: dveře, skrčit se, bouchnout."""
    cesta(0)
    dv = float(k(t, (5.7, 0.), (6.35, 66., "o"), (7.45, 66.), (7.78, 0., "i")))
    hup = -.035 * float(k(t, (6.7, 0.), (7.0, 1.), (7.25, .8))) * math.exp(-max(0, t - 7.0) * 2.2) * (1 + .5 * math.sin(max(0, t - 7.0) * 15)) + .012 * math.exp(-max(0, t - 7.78) * 6) * math.sin(max(0, t - 7.78) * 34) * float(t > 7.78)
    M = auto(STANI, 0, 0, 0, dvere=dv, zhoup=hup, naklon=hup * 40, t=t)
    vyfuk(t, M)
    a = stoji(-1.02, -1.72, 150, bend=10, hlava=(20, 14), L=(-.78, -1.32, 1.12), R=(-1.28, -1.62, 1.07), Lp=(0, 0, -1), Rp=(0, 1, 0), pest=(40, 70))
    b = stoji(-.95, -1.02, 120, hip=(-.98, -1.06, .82), bend=46, pitch=16, hlava=(0, -22), L=(-.52, -.62, 1.10), R=(-1.18, -.86, .98), Lp=(0, 0, -1), Rp=(0, 1, 0), pest=(30, 70), fL=(-.72, -.62, .44, 95, 0), fR=(-1.02, -1.45, .235, 130, 0))
    c = objima(t, hip=(-1.02, -.44, .57), Lp=(0, 0, -1), Rp=(0, 1, 0))
    w1, w2 = float(k(t, (6.15, 0.), (6.75, 1.))), float(k(t, (6.75, 0.), (7.3, 1.)))
    d = smes(smes(a, b, w1), c, w2)
    kl = float(k(t, (5.6, 0.), (5.75, 1.), (6.35, 1.), (6.6, 0.)))
    d["L"] = tuple(V(d["L"]).lerp(T(-.03, -.915, 0) @ Rz(dv).to_4x4() @ V((-.80, -.06, .93)), kl))
    rekni(J, M, d, **opily_obl(t))
    rekni(D, M, za_volantem(t, hlava=(-60, 2), twist=-14), **vyraz_D(t))
    v_r = v_ruce(J.dlan(".R"), 30, (6 * math.sin(t * 5), 8 * math.sin(t * 4)))
    B = M @ (v_r if w2 < .02 else na_klin()) if w2 in (0., 1.) else M @ mich(v_r, na_klin(), w2)
    taska(B, 1 - .72 * w2)
    K.poza(B, hlava=(24 * math.sin(t * 4), 8, 0), ohyb=8, faze=t * 8, pusa=.6, oci=1.08, vicko=0, mav=math.sin(t * 12))
    svit_lucerny(0, 0, 80)
    vypln((3.8, -4.6, 2.3), (-.4, -1.2, 1), 95)
    kamera(k(t, (5.6, (3.15, -3.75, 1.45)), (8.4, (2.75, -3.45, 1.38), "l")), k(t, (5.6, (-.55, -1.02, 1.0)), (8.4, (-.45, -.90, 1.02), "l")), 47, ruka=.004, t=t)


def opily_obl(t):
    return vyraz_J(t)


def mich(A, B, w):
    """Přechod mezi dvěma maticemi (poloha + otočení)."""
    return T(*A.translation.lerp(B.translation, w)) @ A.to_quaternion().slerp(B.to_quaternion(), w).to_matrix().to_4x4()


def uvnitr(posun=0, e=5.5):
    """Světlo pro záběry v autě: stropní lampička."""
    L_int.data.energy = e * .42                                # nízký strop: víc by přepálilo čepici
    svit_lucerny(posun, 0, 40)


def kapr_klid(B, t, **kw):
    d = dict(hlava=(4 * math.sin(t * 1.3), 4 + 2 * math.sin(t * 1.1), 0), ohyb=3, faze=t * 4, pusa=.30 + .22 * math.sin(t * 3.4), vicko=max(.10, mrk(t, *np.arange(.9, 60, 2.7))), mav=.4 * math.sin(t * 4))
    d.update(kw)
    K.poza(B, **d)


OKO_R, OKO_J = (.03, .37, 1.36), (-.96, .10, 1.24)              # odkud do zrcátka kouká řidič a odkud pasažér


def pres_rameno(t, a, b, fov0, fov1):
    """Pohled zezadu: řidič zády, jeho oči vidíme ve zpětném zrcátku."""
    kde = V(OKO_J).lerp(V((-.80, .09, 1.29)), float(k(t, (a, 0.), (b, 1.), "l")))
    zrcatko(kde, (.03, .41, 1.36))
    w = float(k(t, (a, 0.), (b, 1.), "l"))
    kamera(kde, (.42, .075 - .065 * w, 1.46 + .07 * w), fov0 + (fov1 - fov0) * w, ruka=.002, t=t)


def ocima_ridice(t, a, b, cil, fov=23.):
    """Pohled řidiče do zrcátka: nejdřív celé, pak kamera najede na odraz."""
    w = float(k(t, (a, 0.), (a + .25, .03), (b, 1.)))
    kde = V(OKO_R).lerp(ZR_S + (V(OKO_R) - ZR_S).normalized() * .33, w)
    zrcatko(kde, cil)
    kamera(kde, ZR_S + V((0, 0, -.028 * (1 - w))), 52 + (fov - 52) * w, ruka=.0008, t=t)


def Z_B(t):
    """„Kam to bude?“ – řidič se podívá do zpětného zrcátka."""
    cesta(0)
    M = auto(0, 0, 0, 0, zhoup=.0015 * math.sin(t * 50), t=t)
    ot = float(k(t, (8.35, .2), (8.75, 1.)))
    rekni(D, M, do_zrcatka(t, ot), **vyraz_D(t, radost=.4))
    uvnitr(0, 7)
    vypln((.30, .10, 1.45), (.02, .42, 1.32), 1.6, "#FFD9B0", .3)
    pres_rameno(t, 8.4, 10.2, 48, 33)


def Z_C0(t):
    """„Domů! Ale opatrně, prosím.“ – vidíme ho v zrcátku, kamera na odraz najede."""
    cesta(0)
    M = auto(0, 0, 0, 0, zhoup=.0015 * math.sin(t * 50), t=t)
    sedi_vzadu(t, M)
    ocima_ridice(t, 10.2, 11.0, (-.96, -.41, 1.20))


def Z_C(t):
    """„Veze se s námi Štědrý večer.“ – přímý záběr, hladí kapra."""
    cesta(0)
    sedi_vzadu(t, auto(0, 0, 0, 0, zhoup=.0015 * math.sin(t * 50), t=t))
    kamera(k(t, (13.3, (.02, -.22, 1.29)), (16.5, (-.08, -.25, 1.26), "l")), k(t, (13.3, (-.95, -.40, 1.13)), (16.5, (-.95, -.41, 1.12), "l")), 57, roll=2, ruka=.003, t=t)


def sedi_vzadu(t, M):
    prst = float(k(t, (11.25, 0.), (11.65, 1.), (12.9, 1.), (13.3, 0.)))          # zdvižený prst: opatrně
    hl = float(k(t, (14.0, 0.), (14.5, 1.)))                   # pohladí kapra po hlavě
    x, y = SED_J
    d = objima(t, **opily(t, .8), hlava=(6 * math.sin(t * 1.4), 4), look=None)
    d["R"] = tuple(V(d["R"]).lerp(V((x + .30, y - .27, 1.32 + .02 * math.sin(t * 9))), prst))
    d["Rd"] = tuple(V(d["Rd"]).lerp(V((.1, .05, 1)), prst))
    d["Rp"] = tuple(V(d["Rp"]).lerp(V((1, .2, 0)), prst))
    d["pest"] = (34, 34 + 20 * prst)
    d["L"] = tuple(V(d["L"]).lerp(V((x + .28, y + .185, .955 + .025 * math.sin(t * 6))), hl))
    d["Ld"] = tuple(V(d["Ld"]).lerp(V((.05, -.25, 1)), hl))
    d["Lp"] = tuple(V(d["Lp"]).lerp(V((.1, -1, 0)), hl))
    d["hlava"] = (6 * math.sin(t * 1.4) + 6 * hl, 2 + 17 * hl)
    skyt = puls(t, 13.28, .05, .05, .15)                       # škytne
    d["hip"] = (x, y, .57 + .03 * skyt)
    rekni(J, M, d, **vyraz_J(t, OboNahoru=max(.35, .9 * skyt), Mrk=max(.28 - .28 * skyt, mrk(t, 11.0, 12.8, 15.5), .55 * hl)))
    J_ukaz(prst)
    B = taska(M @ na_klin(), .28)
    nah = float(k(t, (10.9, 0.), (11.3, 1.), (12.4, 1.), (12.8, 0.)))
    kam = float(k(t, (15.3, 0.), (15.6, 1.)))                  # „Štědrý večer“ – podívá se na nás
    K.poza(B, hlava=(-22 * nah, 4 + 22 * nah - 4 * hl, 6 * math.sin(t * 6) * hl), ohyb=3, faze=t * 4, pusa=.28 + .22 * math.sin(t * 3.4) + .4 * kam, look=(0, 14 * nah), vicko=max(.12 + .3 * hl * (1 - kam), mrk(t, 11.8, 13.0)), oci=1 + .16 * kam, mav=.4 * math.sin(t * 4))
    uvnitr(0, 7)
    vypln((.15, -.10, 1.50), (-.95, -.40, 1.1), 3.4, "#FFD9B0", .45)


def J_ukaz(w):
    """Natáhne ukazovák pravé ruky (0…1)."""
    for i in (1, 2, 3):
        b = J.P[f"ukazovak{i}.R"]
        c = b.constraints[0]
        c.influence = 1 - w


V_JIZDA = 8.5                                                  # rychlost jízdy m/s


def Z_R(t):
    """Detail: ruka z volantu na řadicí páku, jedničku tam a jede se."""
    cesta(0)
    u = max(0., t - 17.2)
    M = auto(.9 * u * u, 0, 0, .9 * u * u, klop=-1.1 * float(k(t, (17.15, 0.), (17.4, 1.))), zhoup=.0015 * math.sin(t * 50), t=t)
    rekni(D, M, za_volantem(t), **vyraz_D(t))
    uvnitr(0, 7)
    vypln((-.25, -.45, 1.45), (.40, .15, .85), 3.4, "#FFD9B0", .4)
    kamera(M @ V(k(t, (16.5, (-.42, -.40, 1.24)), (17.5, (-.34, -.36, 1.20), "l"))), M @ V((.42, .20, .88)), 50, roll=-2, ruka=.003, t=t)


def Z_D(t):
    """Venku: taxi projede ulicí ke slunci zády."""
    cesta(10)
    u = t - 16.5
    x = -11.5 + V_JIZDA * u * .92
    M = auto(x, 0, 0, x, **jizda(t))
    rozstrik(t, M, .85)
    vyfuk(t, M, .8)
    rekni(D, M, za_volantem(t), **vyraz_D(t))
    rekni(J, M, objima(t, twist=8 * math.sin(t * 5), hlava=(0, 14)), **vyraz_J(t))
    B = taska(M @ na_klin(), .28)
    kapr_klid(B, t, hlava=(-60, 4, 0))
    svit_lucerny(10, 4, 90)
    vypln((x + 3.5, -4.0, 2.2), (x, 0, 1), 110)
    cx = float(k(t, (16.5, 1.6), (19.4, 3.6), ))
    kamera((cx, -3.55, .82), (x + .25 - .9 * max(0, u - 1.2), 0, 1.0 + .04 * u), float(k(t, (16.5, 46.), (18.0, 60.), (19.4, 52.))), roll=-2, ruka=.004, t=t)


def Z_E1(t):
    """Řidič vypráví nám, vzadu Jaramod vypráví kaprovi."""
    s_ = 100 + V_JIZDA * (t - 19.4)
    cesta(s_)
    M = auto(0, 0, 0, s_, rejd=1.2 * math.sin(t * 1.8), **jizda(t))
    rozstrik(t, M, .7)
    pal = float(k(t, (20.3, 0.), (20.65, 1.), (21.8, 1.)))     # palcem přes rameno dozadu
    d = za_volantem(t, hlava=(-9, 2), tilt=4 * pal, side=2 * math.sin(t * 1.3))
    d["R"] = tuple(V(d["R"]).lerp(V((.24, .12, 1.22 + .015 * math.sin(t * 11))), pal))
    d["Rd"] = tuple(V(d["Rd"]).lerp(V((-.55, -.25, .75)), pal))
    d["Rp"] = tuple(V(d["Rp"]).lerp(V((.1, .95, .1)), pal))
    rekni(D, M, d, **vyraz_D(t, radost=.45))
    vypravuje(t, M)
    uvnitr(s_, 7)
    vypln((.60, .05, 1.52), (-.25, .10, 1.10), 24, "#F6E6DC", .5)
    kamera(k(t, (19.4, (2.35, .06, 1.52)), (22.0, (2.12, .06, 1.49), "l")), k(t, (19.4, (-.1, .06, 1.22)), (22.0, (-.1, .06, 1.23), "l")), 46, ruka=.004, t=t)


def vypravuje(t, M, **kw):
    """Jaramod kaprovi: rukama kreslí, jaká to bude hostina."""
    x, y = SED_J
    g = math.sin(t * 4.2)
    d = objima(t, twist=6 * g, hlava=(4 * g, 20 + 5 * math.sin(t * 5.1)), side=4 * math.sin(t * 2.2), L=(x + .30, y + .30 + .06 * g, 1.20 + .09 * math.sin(t * 5.3)), R=(x + .30, y - .24 - .06 * g, 1.18 + .09 * math.sin(t * 4.6 + 1)), Ld=(.5, -.2, .8), Rd=(.5, .2, .8), pest=(10, 10))
    d.update(kw)
    ob = abs(math.sin(t * 8.2)) * (.5 + .5 * math.sin(t * 3.1))
    rekni(J, M, d, **vyraz_J(t, Udiv=.75 * ob, Usmev=.9, OboNahoru=.6 + .3 * g))
    B = taska(M @ na_klin(), .28)
    kapr_klid(B, t, hlava=(10 * g, 10, 4 * g))
    return B


def Z_E2(t):
    """„…jak se na něj těší celá rodina.“ – fotka: Marmodl s Arnymodem a prázdný talíř."""
    s_ = 100 + V_JIZDA * (t - 19.4)
    cesta(s_)
    M = auto(0, 0, 0, s_, **jizda(t))
    x, y = SED_J
    vj = float(k(t, (22.0, 0.), (22.45, 1.)))
    F = T(-.40, y - .015, 1.13 - .34 * (1 - vj) + .004 * math.sin(t * 7)) @ (Rz(-90) @ Rx(-13) @ Ry(2 * math.sin(t * 2))).to_4x4() @ Matrix.Scale(1.45, 4)
    FOTKA.hide_render = f_.hide_render = False
    FOTKA.matrix_world = M @ F
    ruk = lambda sg: tuple(F @ V((sg * .135, .030, -.155)))
    # u fotky je −X fotky na straně +Y vozu (levá ruka)
    tuk = float(k(t, (24.3, 0.), (24.55, 1.), (25.4, 1.), (25.7, 0.))) * abs(math.sin(t * 9))
    d = objima(t, L=ruk(-1), R=ruk(1), Ld=(.35, -.55, .75), Rd=(.35, .55, .75), Lp=(.3, -.9, 0), Rp=(.3, .9, 0), pest=(30, 30 + 12 * tuk))
    rekni(J, M, d, **vyraz_J(t))
    J.P["neck"].scale = (.001,) * 3                            # kamera je v jeho očích
    J.face.hide_render = True
    B = taska(M @ na_klin(-.02, .13), .28)
    hr = float(k(t, (24.3, 0.), (24.6, 1.)))                   # couvne, když uvidí prázdný talíř
    K.poza(B, hlava=(-8 + 14 * hr, 16 - 10 * hr + 1.5 * math.sin(t * 2), 0), ohyb=3 + 4 * hr, faze=t * (4), pusa=.3 + .4 * hr, look=(0, 0), vicko=0, oci=1.05 + .15 * hr, mav=.5 * math.sin(t * 5), vys=-.02)
    uvnitr(s_, 8)
    vypln((-.95, -.15, 1.62), (-.45, -.40, 1.1), 2.2, "#FFE3C0", .35)
    kamera(k(t, (22.0, (-1.10, y - .01, 1.33)), (26.2, (-.99, y - .02, 1.30), "l")), k(t, (22.0, (-.40, y + .02, 1.08)), (24.5, (-.40, y + .01, 1.09), "l"), (25.3, (-.40, y + .0, 1.075))), k(t, (24.5, 48.), (25.3, 35.), (26.2, 33., "l")), ruka=.003, t=t)


def Z_F(t):
    """„Kapr mlčel. Asi tušil proč.“"""
    s_ = 170 + V_JIZDA * (t - 26.2)
    cesta(s_)
    M = auto(0, 0, 0, s_, **jizda(t))
    B = vypravuje(t, M)
    dol = float(k(t, (28.5, 0.), (28.9, 1.), (30.9, 1.)))      # dojde mu to: oči do kamery, polkne
    pr = float(k(t, (30.75, 0.), (30.85, 1.)))
    bok = float(k(t, (28.35, 0.), (28.6, 1.), (29.35, 1.), (29.6, 0.)))
    pol = puls(t, 30.1, .10, .08, .18)
    K.poza(B, hlava=(10 * bok + 1.2 * math.sin(t * 1.1), 2 - 3 * pol, 0), ohyb=1.5, faze=t * 3, pusa=max(0, .16 + .05 * math.sin(t * 2) - .16 * pol + .55 * pr), look=(-16 * bok, 9 * bok), vicko=max(.22 * (1 - pr), mrk(t, 26.9, 27.45, 29.75)), oci=1 + .20 * pr, mav=.2 * math.sin(t * 3))
    st = float(k(t, (28.9, 0.), (30.7, 1., "i")))
    if t > 28.7:                                               # krůpěj potu
        POT.hide_render = False
        POT.matrix_world = K.hlava @ T(.030 + .022 * st, .030 - .010 * st, .078 - .070 * st) @ Matrix.Scale(1.0 * float(k(t, (28.7, 0.), (29.0, 1.))), 4)
    uvnitr(s_, 7)
    vypln((-.25, -.62, 1.35), (-.80, -.42, 1.05), 1.9, "#FFE0BC", .3)
    kamera(k(t, (26.2, (-.24, -.35, 1.12)), (28.4, (-.29, -.37, 1.115), "l"), (31.9, (-.33, -.41, 1.13))), k(t, (26.2, (-.90, -.42, 1.10)), (31.9, (-.92, -.42, 1.075), "l")), 40, ruka=.0025, t=t)


def Z_G(t):
    """Příjezd před dům."""
    cesta(DOMX)
    x = prijezd(t - 31.9, 2.3, 9.5, 0)
    v = max(0., 1 - (t - 31.9) / 2.3)
    M = auto(x, 0, 0, x, klop=.9 * float(k(t, (31.9, .6), (33.9, 1.), (34.2, -.5), (34.45, .15), (34.7, 0.))), t=t)
    rozstrik(t, M, v * .7)
    vyfuk(t, M)
    rekni(D, M, za_volantem(t), **vyraz_D(t))
    rekni(J, M, objima(t, twist=8 * math.sin(t * 5), hlava=(-20, 6)), **vyraz_J(t))
    B = taska(M @ na_klin(), .28)
    kapr_klid(B, t, hlava=(40, 4, 0))
    svit_lucerny(DOMX, 1, 90)
    L_dum.data.energy = 70
    vypln((-2.5, 5.2, 2.6), (0, 0, 1), 130)
    kamera(k(t, (31.9, (1.5, 6.3, 1.75)), (35.1, (.9, 5.5, 1.62), "l")), k(t, (31.9, (-.6, -1.6, 1.55)), (35.1, (-.35, -1.6, 1.62), "l")), 56, ruka=.004, t=t)


VEDLE = (-.98, -.52, .515)                                     # taška stojí na sedadle u okna


def na_sedadle(yaw=90):
    return T(*VEDLE) @ Rz(yaw).to_4x4()


def pred_domem():
    cesta(DOMX)
    svit_lucerny(DOMX, 1, 50)
    L_dum.data.energy = 90
    L_int.data.energy = 3


def Z_H(t):
    """„Kolik dlužím? Platím i za kapra, jel taky!“"""
    pred_domem()
    M = auto(0, 0, 0, 0, t=t)
    pred = float(k(t, (35.1, .4), (35.5, 1.)))
    pal = float(k(t, (36.75, 0.), (37.1, 1.), (38.2, 1.)))
    x, y = -.92, .02
    hlad = opily(t, .7)
    d = sedi(x, y, **hlad, L=(-.16, .10, 1.13), R=(-.18, -.14, 1.14), Ld=(.8, .1, -.5), Rd=(.8, -.1, -.5), Lp=(0, 0, -1), Rp=(0, 0, -1), hlava=(8, -14), fL=(x + .55, y + .10, .44, 90, 0), fR=(x + .55, y - .10, .44, 90, 0), pest=(30, 30))
    d["bend"], d["pitch"] = 15 + 17 * pred, -4 + 10 * pred
    d["R"] = tuple(V(d["R"]).lerp(V((-.64, -.17, 1.00 + .015 * math.sin(t * 12))), pal))
    d["Rd"] = tuple(V(d["Rd"]).lerp(V((-.62, -.75, .12)), pal))
    d["Rp"] = tuple(V(d["Rp"]).lerp(V((.1, .3, -1)), pal))
    d["hlava"] = (8 - 26 * pal, -14 + 6 * pal)
    rekni(J, M, d, **vyraz_J(t, OboNahoru=.35 + .5 * float(k(t, (36.6, 0.), (36.8, 1.)))))
    J_ukaz(pal)
    if t >= 36.6:
        rekni(D, M, do_zrcatka(t), **vyraz_D(t))
    B = taska(M @ na_sedadle(), .28)
    ky = float(k(t, (38.0, 0.), (38.15, 1.), (39.0, 1.)))      # souhlasně kývá: jel taky
    kapr_klid(B, t, hlava=(24 * float(k(t, (37.0, 0.), (37.3, 1.))), 10 + 13 * math.sin((t - 38) * 13) * ky, 0), vicko=max(.05, mrk(t, 37.6)), usmev=.3 * ky)
    vypln((.35, -.45, 1.50), (-.75, -.15, 1.1), 3.4, "#FFE0BC", .45)
    ZRCATKO.hide_render = VUNE.hide_render = t >= 36.6         # visí těsně před objektivem
    if t < 36.6:                                               # „Kolik dlužím?“ v zrcátku
        ocima_ridice(t, 35.0, 35.65, J.bod("head", (0, -.10, 1.60)), 25.)
        return
    kamera(k(t, (36.6, (.52, -.02, 1.43)), (39.0, (.40, -.03, 1.41), "l")), k(t, (36.6, (-.72, -.19, 1.13)), (39.0, (-.74, -.22, 1.12), "l")), 64, roll=-1.5, ruka=.003, t=t)


def Z_I(t):
    """„Pane, kapr to má zadarmo. A vy mi dejte stovku. A přeju vám moc hezké svátky.“"""
    pred_domem()
    M = auto(0, 0, 0, 0, t=t)
    B = taska(M @ na_sedadle(), .28)
    if 42.0 <= t < 42.95:                                      # protizáběr: kapr tomu nemůže uvěřit
        w = float(k(t, (42.0, 0.), (42.10, 1.)))
        ra = float(k(t, (42.45, 0.), (42.55, 1.)))
        K.poza(B, hlava=(0, 6 + 10 * ra + 5 * ra * math.sin(t * 26), 0), ohyb=3 + 10 * ra, faze=t * 14, pusa=.95 * w - .35 * ra, usmev=ra, look=(0, 6), vicko=0, oci=1 + .28 * w, mav=1.3 * ra * math.sin(t * 24))
        vypln((-.35, -.75, 1.25), (-.95, -.52, .95), 2.2, "#FFE0BC", .3)
        kamera(k(t, (42.0, (-.43, -.40, 1.12)), (42.95, (-.50, -.42, 1.10), "l")), (-1.02, -.52, .985), 44, roll=2, ruka=.002, t=t)
        return
    if t < 42.0:                                               # „Pane, kapr to má zadarmo.“ – oči v zrcátku
        rekni(D, M, do_zrcatka(t, tilt=5 * float(k(t, (39.4, 0.), (39.7, 1.)))), **vyraz_D(t, radost=.45, mrknuti=puls(t, 41.45, .06, .35, .1)))
        vypln((.30, .10, 1.45), (.02, .42, 1.32), 1.6, "#FFD9B0", .3)
        pres_rameno(t, 39.0, 42.0, 42, 27)
        return
    ot = float(k(t, (42.95, 0.), (43.35, 1.)))                 # teprve teď se otočí – pro peníze
    chce = float(k(t, (43.05, 0.), (43.45, 1.), (45.35, 1.), (45.75, 0.)))         # nastavená dlaň
    ma = float(k(t, (45.05, 0.), (45.15, 1.)))                 # stovka přešla k řidiči
    salut = float(k(t, (45.75, 0.), (46.25, 1.), (47.0, 1.), (47.4, .6)))
    R0, Rch, Rs = V((-.22, .04, 1.17)), V((-.34, .02, 1.05)), V((-.20, .0, 1.33))
    d = otoceny(t, look=(-.95, .0, 1.25))
    d["R"] = tuple(R0.lerp(Rch, chce).lerp(Rs, salut))
    d["Rd"] = tuple(V((-.45, -.85, -.2)).lerp(V((-.92, -.30, .12)), chce).lerp(V((-.10, .10 + .22 * math.sin(t * 9), .95)), salut))
    d["Rp"] = tuple(V((-.2, 0, -1)).lerp(V((0, .15, 1)), chce).lerp(V((-1, 0, .1)), salut))
    d["pest"] = (46, 14 + 26 * ma)
    rekni(D, M, smes(do_zrcatka(t), d, ot), **vyraz_D(t, radost=.45))
    # Jaramodova ruka se stovkou
    STOVKA.hide_render = t < 44.2
    for o in STOVKA.children:
        o.hide_render = t < 44.2
    rj = V(k(t, (44.15, (-.95, .30, .90)), (44.95, (-.52, .16, 1.13), "o"), (45.15, (-.52, .16, 1.13)), (45.7, (-.98, .30, .92))))
    if t > 42.9:
        dj = sedi(-1.12, .20, R=tuple(rj), Rd=(.95, -.25, .1), Rp=(0, .4, -1), pest=(20, 45 - 20 * ma), Rpole=(-.3, .2, -1), pitch=-10, bend=8, hlava=(-10, 0))
        rekni(J, M, dj, **vyraz_J(t))
        dl = J.dlan(".R") + V((.05, -.02, .0)) if ma < .5 else D.dlan(".R") + V((-.03, -.02, .035))
        STOVKA.matrix_world = M @ T(*dl) @ (Rz(62 - 20 * salut) @ Rx(12) @ Ry(8 * math.sin(t * 7))).to_4x4()
    kapr_klid(B, t, hlava=(-20, 8, 0))
    vypln((-.95, -.25, 1.55), (.0, .35, 1.2), 3.0, "#FFE0BC", .4)
    kamera(k(t, (42.95, (-1.12, -.40, 1.38)), (47.6, (-1.02, -.36, 1.36), "l")), k(t, (42.95, (-.02, .30, 1.20)), (47.6, (.02, .28, 1.24), "l")), 59, ruka=.003, t=t)


def Z_J(t):
    """Jaramod jde domů s prázdnýma rukama a kapr odjíždí."""
    cesta(DOMX)
    u = max(0., t - 49.7)
    x = .5 * .82 * u * u
    M = auto(x, 0, 0, x, klop=-.9 * float(k(t, (49.7, 0.), (49.95, 1.), (51.8, .3))), t=t)
    rozstrik(t, M, min(.8, u * .7))
    vyfuk(t, M, 1.1)
    rekni(D, M, za_volantem(t, hlava=(-50 * float(k(t, (47.6, 1.), (49.3, 1.), (49.7, 0.))), 0)), **vyraz_D(t))
    B = taska(M @ T(-.70, -.55, .74) @ Rz(12).to_4x4(), .28)       # kapr zůstal v okně vzadu – Jaramod to ještě neví
    K.poza(B, hlava=(-6 + 8 * math.sin(t * 5), 12, 6 * math.sin(t * 6)), ohyb=5, faze=t * 8, pusa=.4, usmev=1, look=(0, 0), vicko=0, oci=1.1, mav=1.3 * math.sin(t * 11), vys=.055, cepice=True)
    # chůze ke kameře
    P0, P1 = V((-.55, -1.60)), V((.32, -2.98))
    cas_ = min(1., (t - 47.6) / 1.75)
    p = P0.lerp(P1, cas_)
    kon = float(k(t, (49.1, 1.), (49.4, 0.)))
    fz = (t - 47.6) * 2 * math.pi / 1.02
    yaw = 35 * (1 - ease(cas_))
    fw = Rz(yaw) @ V((0, -1, 0))

    def noha(sg, f):
        s_ = math.sin(f)
        q = tel(p.x, p.y, yaw, (sg * .13, 0, .235))
        return (q.x + fw.x * .24 * s_ * kon, q.y + fw.y * .24 * s_ * kon, .235 + .10 * max(0, math.cos(f)) * kon, yaw + sg * 8, 12 * max(0, -s_) * kon)
    kouk = float(k(t, (49.75, 0.), (50.0, 1.), (50.45, 1.)))   # ruka, kde má být taška, je prázdná
    dru = float(k(t, (50.5, 0.), (50.75, 1.), (51.1, 1.)))
    zpet = float(k(t, (51.15, 0.), (51.5, 1.), (52.15, 1.), (52.35, 0.)))           # ohlédne se za taxíkem
    krc = float(k(t, (52.25, 0.), (52.5, 1.)))
    q = lambda *a: V(tel(p.x, p.y, yaw, a))
    d = stoji(p.x, p.y, yaw, **opily(t, 1.0 * (1 - .7 * kouk)), fL=noha(1, fz), fR=noha(-1, fz + math.pi), bend=5)
    d["hip"] = (p.x + .03 * math.sin(fz / 2), p.y, 1.055 - .015 * abs(math.sin(fz)) * kon)
    s1 = math.sin(fz) * kon
    Rr, Ll = q(-.31, -.05 + .16 * s1, 1.05), q(.31, -.05 - .16 * s1, 1.05)
    d["R"] = tuple(Rr.lerp(q(-.24, -.34, 1.32), max(kouk, dru, zpet) * (1 - krc)).lerp(q(-.40, -.20, 1.34), krc))
    d["L"] = tuple(Ll.lerp(q(.24, -.34, 1.32), max(dru, zpet) * (1 - krc)).lerp(q(.40, -.20, 1.34), krc))
    d["Rd"], d["Ld"] = tuple(V((0, 0, -1)).lerp(V((.2, -.9, .35)), max(kouk, dru, zpet, krc))), tuple(V((0, 0, -1)).lerp(V((-.2, -.9, .35)), max(dru, zpet, krc)))
    d["Rp"], d["Lp"] = tuple(V((1, 0, 0)).lerp(V((0, .3, 1)), max(kouk, krc))), tuple(V((-1, 0, 0)).lerp(V((0, .3, 1)), max(dru, krc)))
    d["pest"] = (22 - 12 * dru, 22 - 12 * kouk)
    d["hlava"] = (-20 * kouk * (1 - dru) + 24 * dru * (1 - zpet) - 72 * zpet * -1, 26 * max(kouk, dru) * (1 - zpet) * (1 - krc) - 4)
    d["twist"], d["ramena"] = 34 * zpet, 12 * krc
    sp = max(kouk, 0)
    rekni(J, I4, d, **vyraz_J(t, Usmev=.95 * (1 - sp) + .3 * krc, OboNahoru=.3 + .7 * sp, Udiv=.75 * float(k(t, (51.75, 0.), (51.9, 1.))), Mrk=max(.3 * (1 - sp), mrk(t, 48.6, 49.6, 52.5))))
    dech(t, J.bod("head", (0, -.17, 1.56)), fw * .5 + V((.8, 0, -.1)))
    svit_lucerny(DOMX, 1, 70)
    L_dum.data.energy = 60
    L_int.data.energy = 14
    vypln((1.6, -4.5, 2.1), (.3, -2.6, 1.3), 34, "#FFD7A8", 1.0)
    kamera(k(t, (47.6, (.34, -4.42, 1.55)), (52.7, (.28, -4.36, 1.52), "l")), k(t, (47.6, (.05, -1.2, 1.30)), (49.3, (.60, -1.2, 1.32)), (52.7, (.95, -1.2, 1.33), "l")), 60, ruka=.004, t=t)


def Z_K(t):
    """Taxikář s kaprem na předním sedadle přejí všem."""
    s_ = 60 + 7 * (t - 52.7)
    cesta(s_)
    M = auto(0, 0, 0, s_, rejd=1.2 * math.sin(t * 1.5), **jizda(t))
    rozstrik(t, M, .5)
    mav = float(k(t, (53.7, 0.), (54.1, 1.), (56.7, 1.)))
    d = za_volantem(t, hlava=(-10, 0), tilt=5 * math.sin(t * 2.2))
    d["R"] = tuple(V(d["R"]).lerp(V((.20, .15, 1.31)), mav))
    d["Rd"] = tuple(V(d["Rd"]).lerp(V((.1, .45 * math.sin(t * 9), 1)), mav))
    d["Rp"] = tuple(V(d["Rp"]).lerp(V((1, 0, 0)), mav))
    d["pest"] = (46, 46 - 40 * mav)
    rekni(D, M, d, **vyraz_D(t, radost=.6, mrknuti=puls(t, 56.05, .06, .4, .1)))
    B = taska(M @ T(.10, -.38, .68) @ Rz(90).to_4x4(), .28)
    pu = usta(t, "T")
    K.poza(B, hlava=(5 + 6 * math.sin(t * 2.4), 7 + 3 * math.sin(t * 4.4), 7 * math.sin(t * 2.2)), ohyb=4, faze=t * 6, pusa=.25 + .5 * pu, usmev=1, look=(-4, 0), vicko=max(0, mrk(t, 53.3, 55.2)), oci=1.08, mav=1.2 * math.sin(t * 9), cepice=True, vys=.05)
    uvnitr(s_, 8)
    vypln((.60, -.05, 1.52), (-.15, 0, 1.05), 24, "#FFE6CC", .5)
    kamera(k(t, (52.7, (2.40, .02, 1.62)), (56.7, (2.10, .02, 1.57), "l")), k(t, (52.7, (-.1, .02, 1.24)), (56.7, (-.1, .02, 1.22), "l")), 48, ruka=.004, t=t)


def Z_L(t):
    """Taxi odjíždí do západu slunce, nahoře přání."""
    cesta(20)
    u = t - 56.7
    x = 1.2 - 4.6 * u - .5 * .5 * u * u
    M = auto(x, 3.2, 180, 1.2 - x, **jizda(t))
    rozstrik(t, M, .6)
    vyfuk(t, M, .9)
    rekni(D, M, za_volantem(t), **vyraz_D(t))
    B = taska(M @ T(.10, -.38, .68) @ Rz(-90).to_4x4(), .28)
    K.poza(B, hlava=(8 * math.sin(t * 4), 8, 6 * math.sin(t * 5)), ohyb=5, faze=t * 7, pusa=.4, usmev=1, vicko=0, oci=1.1, mav=1.3 * math.sin(t * 11), cepice=True)
    svit_lucerny(20, 1, 80)
    L_lucerna.location = (12 - 20 + 1.0, 5.0, 3.0)
    vypln((7.5, 1.2, 3.2), (x, 3.2, .8), 150)
    kamera(k(t, (56.7, (6.3, 2.75, 1.25)), (60.0, (5.4, 2.6, 1.75), "l")), k(t, (56.7, (0, 2.75, 1.75)), (60.0, (0, 2.45, 2.75))), 55, ruka=.004, t=t)


ZABERY = [(0, 3.0, Z_A1), (3.0, 5.6, Z_A2), (5.6, 8.4, Z_A3), (8.4, 10.2, Z_B), (10.2, 13.3, Z_C0), (13.3, 16.5, Z_C), (16.5, 17.45, Z_R), (17.45, 19.4, Z_D), (19.4, 22.0, Z_E1), (22.0, 26.2, Z_E2), (26.2, 31.9, Z_F),
          (31.9, 35.1, Z_G), (35.1, 39.0, Z_H), (39.0, 47.6, Z_I), (47.6, 52.7, Z_J), (52.7, 56.7, Z_K), (56.7, 60.01, Z_L)]


def nastav(t):
    """Celý stav scény v čase t."""
    for o in (J.body, J.face, D.body, D.face, K.o, K.cepice, TASKA, UCHA, POT, STOVKA, *STOVKA.children, FOTKA, f_):
        o.hide_render = True
    ZRCATKO.hide_render = VUNE.hide_render = False
    J.P["neck"].scale = (1, 1, 1)
    J_ukaz(0)
    L_dum.data.energy = 0
    L_int.data.energy = 2.5
    OBL.clear()
    f = next(f for a, b, f in ZABERY if a <= t < b)
    f(t)
    PARA.set([tuple(p) for p, _ in OBL], [r_ for _, r_ in OBL])
    bpy.context.view_layer.update()
    jede = f in (Z_E1, Z_E2, Z_F, Z_K)                         # kamera jede s vozem a z většiny sdílí jeho chvění
    if jede:
        kam.location = V(kam.location).lerp(KAROS @ V(kam.location), .85)
    pos = -ULICE.location.x if jede else 0
    snezi(VLOCKY, t, pos, kam.location, (AUTO.matrix_world @ KAROS).inverted())


def foto():
    """Fotka rodiny u štědrovečerního stolu: opravdový render Marmodl a Arnymoda."""
    for o in (ULICE, *ULICE.children, AUTO, *AUTO.children_recursive, KOTOUC, *SVETLOMETY, L_brzdy, L_int, VLOCKY.o, PARA.o, J.body, J.face, D.body, D.face, K.o, K.cepice, TASKA, UCHA, POT, STOVKA, *STOVKA.children, FOTKA, f_):
        o.hide_render = True
    nacti("Marmodl")
    nacti("Arnymod")
    M_, A_ = Muz("Marmodl"), Kocour()
    s = Obj("Stul").box((0, .9, 1.5), (5, .05, 3.2), mat("f_zed", "#7A3B46")).box((0, -.55, .74), (1.7, .72, .05), mat("f_ubrus", "#F4EFE6")).box((0, -.88, .60), (1.7, .02, .26), mat("f_ubrus", "#F4EFE6"))
    for x, r_ in ((-.05, .17),):
        s.cyl((x, -.66, .77), (x, -.66, .785), r_ * .7, r_, mat("f_talir", "#FFFFFF"), 14).cyl((x, -.66, .785), (x, -.66, .787), r_ * .66, r_ * .66, mat("f_talir2", "#CBD8EE"), 14)
    for x in (-.62, .66):
        s.cyl((x, -.6, .77), (x, -.6, 1.0), .022, .02, mat("f_svice", "#F2E3C2"), 8).ball((x, -.6, 1.03), (.014, .014, .03), mat("f_plamen", "#FFB23E", em=8), 1)
    for i in range(3):
        s.cyl((.95, .45, .5 + i * .42), (.95, .45, 1.15 + i * .42), .48 - .12 * i, .04, mat("f_strom", "#2F6B52"), 9)
    for i in range(14):
        s.ball((.95 + (.42 - .02 * i) * math.sin(i * 2.4), .45 - (.42 - .02 * i) * abs(math.cos(i * 2.4)), .62 + i * .095), (.045,) * 3, mat(f"f_koule{i % 3}", ("#E8B93C", "#D8493F", "#8FC1E8")[i % 3], em=.6), 1)
    s.done()
    pr = Obj("Pribory")
    for sg in (-1, 1):
        pr.box((sg * .0, 0, 0), (.001, .001, .001), mat("f_kov", "#C9CEDA", .3))
    pr.done()
    M_.poza(hip=(-.18, -.10, .70), yaw=4, bend=5, hlava=(4, 4), tilt=6, L=(.10, -.44, .98), R=(-.44, -.44, .98), Ld=(-.1, -.2, 1), Rd=(.1, -.2, 1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(72, 72), fL=(-.05, -.5, .12, 0, 0), fR=(-.3, -.5, .12, 0, 0), Usmev=1, OboNahoru=.4)
    n_ = Obj("Nuz_vidlicka")
    KO = mat("f_kov", "#D5DAE6", .3)
    a, b = M_.dlan(".R"), M_.dlan(".L")
    n_.box(a + V((0, -.02, .10)), (.012, .006, .26), KO)
    for i in range(-1, 2):
        n_.box(a + V((i * .016, -.02, .27)), (.006, .006, .10), KO)
    n_.box(a + V((0, -.02, .225)), (.046, .006, .016), KO).box(b + V((0, -.02, .05)), (.016, .008, .16), KO).box(b + V((0.004, -.02, .22)), (.028, .004, .20), KO)
    n_.done()
    A_.poza(kde=(.43, -.50, .766), yaw=-38, akce=("Idle", 1), Usmev=1, hl=(18, 6, 6), mavni=(6, 1))      # stojí na stole vedle talíře
    SLUNCE_L.data.energy = 0
    SVET.inputs[1].default_value = .30
    L_dum.location, L_dum.data.energy = (-.9, -2.6, 2.2), 75
    L_dum.rotation_euler = (V((0, -.3, 1.0)) - V((-.9, -2.6, 2.2))).to_track_quat("-Z", "Y").to_euler()
    L_vypln.data.energy = 0
    r.resolution_x, r.resolution_y, r.resolution_percentage = 560, 700, 100
    sc.cycles.samples = 48
    kamera((.06, -2.75, 1.42), (.06, -.35, 1.10), 37)
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "foto":
        foto()
    elif argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
