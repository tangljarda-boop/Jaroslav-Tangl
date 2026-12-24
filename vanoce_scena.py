"""
„Vánoční přání“ – YouTube Short 9:16, 20 s, 24 sn./s. Jarpos, Marmodl a Arnymod v obýváku na gauči přejí veselé Vánoce.

Spuštění:  blender -b -P vanoce_modely.py -- j | m | a       ušije oblečení (jednou)
           blender -b -P vanoce_scena.py -- render 0 2       vyrenderuje každý 2. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20  (jen náhledy v daných sekundách)  SCALE=60 (procenta z 1080×1920)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("POSTEL_OUT", os.path.join(HERE, "vanoce_out"))
import jadro3d                                                 # noqa: E402
from vanoce_pokoj import *          # noqa: E402,F403 – pokoj, světla a s nimi jadro3d

KONEC = jadro3d.KONEC = 20.0
# začátky vět a kdo mluví (J = Jarpos, M = Marmodl); poslední dvě věty říkají spolu
ZAC = [1.15, 5.15, 10.0, 14.6, 14.55]
KDO = "JMJMJ"
T_SKOK, T_DOPAD = .32, .92                                     # Arnymod skáče přes opěradlo
T_ZABER_B, T_ZABER_C, T_ZABER_D = 5.0, 9.85, 14.3
RANY = (10.72, 11.40)                                          # tlapkou do baňky
T_STROM, T_CHYT = 12.12, 13.08                                 # skočí do stromku; Jarpos strom chytí
T_HV, T_BONK, T_TLAPKY = 16.62, 16.97, 17.47                   # hvězda spadne, ťukne Jarpose, skončí Arnymodovi v tlapkách


def nacti_usta():
    """Otevření pusy podle skutečné hlasitosti hlasu."""
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "JM"}
    for i, (z_, c) in enumerate(zip(ZAC, KDO)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/vanoce_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        n0 = round(z_ * FPS)
        u[c][n0:n0 + len(e)] = np.minimum(1, e / max(e.max() * .6, 1e-6))[:len(u[c]) - n0]
    return u


USTA = nacti_usta()


def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


# ============================================================================ herci
O = bpy.data.objects
J, M, A = Muz("Jarpos_vanoce"), Muz("Marmodl_vanoce"), Kocour()
for o_, jm in ((A.body, "kocka_bila"), (A.face, "kocka_ruzova")):      # mašle jde na Vánoce pryč (jen v načtené kopii)
    bm_ = bmesh.new()
    bm_.from_mesh(o_.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if o_.data.materials[f.material_index].name.split(".")[0] == jm], context="FACES")
    bm_.to_mesh(o_.data)
    bm_.free()
A_VYR.parent, A_VYR.modifiers["Armature"].object = A.arm, A.arm


class Bambule:
    """Špička čepice se za hlavou opožďuje: posun v prostoru hlavy podle vah ze skupiny „konec“."""
    def __init__(self, o):
        self.o = o
        g = o.vertex_groups["konec"].index
        self.v = np.array([tuple(v.co) for v in o.data.vertices])
        self.w = np.array([next((e.weight for e in v.groups if e.group == g), 0) for v in o.data.vertices])
        self.q = V(self.v[self.w > .97].mean(0))

    def set(self, d):
        d = np.array(d)
        d *= min(1, .11 / max(1e-6, np.linalg.norm(d)))
        self.o.data.vertices.foreach_set("co", (self.v + self.w[:, None] * d).ravel())
        self.o.data.update()


CEP = {J: Bambule(O["Jarpos_vanoce_cepice"]), M: Bambule(O["Marmodl_vanoce_cepice"]), A: Bambule(A_VYR)}


def hraj(kdo, poza, t):
    """Postava v čase t; čepice dobíhá za polohou hlavy před 0,1 s."""
    c = CEP[kdo]
    kdo.poza(**poza(t - .10))
    w0, w1 = kdo.bod("head", c.q), None
    kdo.poza(**poza(t))
    w1 = kdo.bod("head", c.q)
    c.set(kdo.G["head"].transposed() @ (w0 - w1) * 1.15)


def kocour(poza, t):
    """Arnymod v čase t (poza = slovník); bambule dobíhá za pohybem těla a natočením hlavy."""
    a, b = poza(t - .10), poza(t)
    A.poza(**b)
    hy = (b.get("hl", (0, 0, 0))[0] + b.get("krk", (0, 0, 0))[0]) - (a.get("hl", (0, 0, 0))[0] + a.get("krk", (0, 0, 0))[0])
    d = A.M.transposed() @ (V(a["kde"]) - V(b["kde"])) * .5
    CEP[A].set(d + V((-hy * .0018, 0, 0)))


# ============================================================================ stromek, hvězda, baňka
SMER = V((-.87, -.49, 0)).normalized()                         # kam stromek padá (na Jarpose)
OSA = V((0, 0, 1)).cross(SMER)


def dozniva(t, t0, a, f, tl):
    return a * math.exp(-tl * (t - t0)) * math.sin(2 * math.pi * f * (t - t0)) if t > t0 else 0.


def naklon(t):
    n = sum(dozniva(t, q, 1.1, 2.3, 3.2) for q in RANY)
    n += float(k(t, (T_STROM, 0.), (T_STROM + .20, -4., "o"), (T_CHYT, 21., "i"), (16.52, 21.), (T_HV, 25.5, "i"), (16.95, 21.5)))
    return n + dozniva(t, T_CHYT, 2.6, 4.2, 6) + dozniva(t, 16.95, 1.2, 4, 5)


def strom_M(t):
    return Matrix.Translation((SX, SY, 0)) @ Matrix.Rotation(rad(naklon(t)), 4, OSA)


def oblouk(t, t0, t1, a, b):
    """Let vrženého předmětu: z a do b za dobu t1−t0 s tíhovým zrychlením."""
    a, b, T_, u = V(a), V(b), t1 - t0, t - t0
    v0 = (b - a) / T_
    v0.z += .5 * 9.81 * T_
    return a + v0 * u - V((0, 0, .5 * 9.81 * u * u))


def tlapky_hvezda(t):
    """Střed hvězdy, když ji Arnymod drží."""
    return V((0, -.245, SED_Z + .215 + .012 * math.sin(t * 5) * float(t > 18.2)))


def dej_hvezdu(t):
    R = Matrix.Rotation(rad(naklon(t)), 4, OSA)
    vrch = strom_M(min(t, T_HV)) @ V((0, 0, 2.035))
    hl = J.bod("head", (0, 0, 2.02))
    if t < T_HV:
        q, ot = vrch, R
    elif t < T_BONK:
        q, ot = oblouk(t, T_HV, T_BONK, vrch, HLAVA_J), R @ Ry(-420 * (t - T_HV)).to_4x4()
    elif t < T_TLAPKY:
        u = (t - T_BONK) / (T_TLAPKY - T_BONK)
        q, ot = oblouk(t, T_BONK, T_TLAPKY, HLAVA_J, tlapky_hvezda(t)), Ry(-147 - 213 * u).to_4x4()
    else:
        q, ot = tlapky_hvezda(t), Ry(dozniva(t, T_TLAPKY, 16, 3, 5)).to_4x4()
    hvezda.matrix_world = Matrix.Translation(q) @ ot
    return q


HLAVA_J = V((.41, .02, 1.70))                                  # kam Jarposovi ťukne


def okoli(t, slavi=0.):
    """Vše živé v pokoji: oheň, svíčky, blikání, sníh za oknem, stromek."""
    fl = 1 + .10 * math.sin(t * 9.1) + .07 * math.sin(t * 14.3 + 1) + .05 * math.sin(t * 23.7 + 2)
    for o, v, i in ohne:
        f = 1 + .20 * math.sin(t * (7.1 + i) + i * 2.1) + .12 * math.sin(t * (12.7 + i * .7) + i)
        o.scale = (1 + .10 * math.sin(t * 8.3 + i * 1.7), 1, v * f)
        o.rotation_euler = (0, rad(7 * math.sin(t * (5.3 + .6 * i) + i * 2.6)), 0)
    for i, o in enumerate(svicky):
        o.scale = (1, 1, 1 + .13 * math.sin(t * (9 + i) + i * 2))
        o.rotation_euler = (rad(4 * math.sin(t * 5.1 + i)), rad(5 * math.sin(t * 6.3 + i * 1.9)), 0)
    L_KRB.data.energy, L_KRB2.data.energy, L_SVICE.data.energy = 60 * fl, 9 * fl, 5 * (1 + .06 * math.sin(t * 11))
    for i, m in enumerate(SVET):                               # řetěz bliká po barvách, při společném přání rychleji
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1.35 + .75 * math.sin(t * (2.4 + 5.0 * slavi) + i * math.pi / 2)
    X = strom_M(t)
    for o in (strom, oz):
        o.matrix_world = X
    L_STROM.location = X @ V((-.50, -.62, 1.35))
    SNIH.set(*vlocky(t))


rn_ = np.random.default_rng(7)
F0 = rn_.random((150, 5))
SNIH = Roj_ = None


def vlocky(t):
    x = OX + (F0[:, 0] - .5) * 2.6 + .10 * np.sin(t * .9 + F0[:, 3] * 40)
    y = ZY + .35 + 1.8 * F0[:, 1]
    z_ = .6 + (F0[:, 2] * 2.4 - t * (.42 + .25 * F0[:, 4])) % 2.4
    return np.stack([x, y, z_], 1), .012 + .012 * F0[:, 3]


class Vlocky:
    """Osmistěny v jedné síti."""
    def __init__(self, n, m):
        self.t = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
        pl_ = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
        self.me = bpy.data.meshes.new("Vlocky")
        self.me.from_pydata([(0, 0, 0)] * (6 * n), [], [[i + 6 * a for i in q] for a in range(n) for q in pl_])
        self.me.materials.append(m)
        o = bpy.data.objects.new("Vlocky", self.me)
        sc.collection.objects.link(o)
        o.visible_shadow = o.visible_diffuse = False

    def set(self, P, r_):
        self.me.vertices.foreach_set("co", (P[:, None] + self.t[None] * r_[:, None, None]).ravel())
        self.me.update()


SNIH = Vlocky(len(F0), mat("vlocka", "#FFFFFF", em=1.1))
L_HV = lampa("Hvezda_sv", "POINT", (0, 0, 2), (0, 0, 0), 2.2, "#FFC85A", shadow_soft_size=.09)
XJ, XM = .42, -.42


# ============================================================================ pózy
def zhoup(t):
    """Gauč se prohne, když na něj Arnymod dopadne."""
    return -abs(dozniva(t, T_DOPAD - .02, .030, 2.6, 6.5)) + dozniva(t, T_DOPAD + .1, .010, 5, 7)


def sedi(kdo, x, t, **kw):
    """Pohodlný sed na gauči, ruce na stehnech, chodidla na koberci."""
    y, zz = .13, SED_Z + .088 + zhoup(t)
    dych = .5 * math.sin(t * 1.9 + x * 5)
    d = dict(hip=(x, y, zz), yaw=0, pitch=-3, bend=5 + dych, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=dych, L=(x + .15, y - .30, zz + .115), R=(x - .15, y - .30, zz + .115), Ld=(-.25, -.9, -.25), Rd=(.25, -.9, -.25),
             Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(20, 20), fL=(x + .12, y - .50, .12, 9, 0), fR=(x - .12, y - .48, .12, -9, 0))
    d.update(kw)
    return d


def tvar(t, c, usm=.9, **kw):
    """Obličej: úsměv a pusa podle hlasu."""
    u = usta(t, c)
    d = dict(Usmev=usm * (1 - .45 * u), Udiv=.75 * u, OboNahoru=(.25 if c == "J" else .08) + .35 * u)
    d.update(kw)
    return d


def w(t, t0, t1, a=.22, b=.26):
    """Náběh a doznění gesta: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def mavani(x, sg, t, y=-.12, z_=1.36, hloub=1.):
    """Mávající ruka: předloktí se kývá, dlaň do kamery. sg = +1 levá ruka."""
    f = math.sin(t * 15.5) * hloub
    s_ = "L" if sg > 0 else "R"
    return {s_: (x + sg * (.28 + .035 * f), y, z_ - .012 * abs(f)), s_ + "d": (sg * (.10 + .38 * f), -.08, 1), s_ + "p": (0, -1, 0), s_ + "pole": (sg * .8, .3, -.9)}


def J_A(t):
    c = sedi(J, XJ, t)
    m1 = sedi(J, XJ, t, **mavani(XJ, 1, t), pest=(2, 20), side=-3)
    o_ = sedi(J, XJ, t, L=(XJ + .34, -.26, 1.02), R=(XJ - .19, -.36, .98), Ld=(.45, -.30, .85), Rd=(-.30, -.35, .88), Lp=(-.1, -1, .3), Rp=(.1, -1, .3), pest=(4, 4), bend=9)
    d = smes(smes(c, m1, w(t, .98, 2.05)), o_, w(t, 3.35, 5.4, .24))
    d["hlava"] = tuple(k(t, (0, (-24, 4)), (.55, (-24, 4)), (.74, (-34, 8)), (1.02, (0, -3)), (2.2, (0, 0)), (2.45, (-3, 5)), (3.35, (-2, 3)), (3.58, (3, -5)), (5, (4, -3))))
    d["tilt"] = float(k(t, (.9, 0.), (1.2, 7.), (2.2, 5.), (2.5, -3.), (3.4, -3.), (3.6, 6.)))
    d.update(tvar(t, "J", Mrk=mrk(t, .62, 2.35, 4.2), Udiv=max(.75 * usta(t, "J"), .7 * puls(t, .50, .10, .25, .2))))
    return d


def M_A(t):
    c = sedi(M, XM, t)
    m1 = sedi(M, XM, t, **mavani(XM, -1, t + .1, z_=1.31), pest=(20, 2), side=3)
    h_ = sedi(M, XM, t, L=(XM + .06, -.13, .97), R=(XM - .06, -.14, .95), Ld=(-.75, -.35, .5), Rd=(.75, -.35, .5), Lp=(0, 1, .1), Rp=(0, 1, .1), pest=(16, 16), bend=7)
    d = smes(smes(c, m1, w(t, 1.10, 2.25)), h_, w(t, 3.5, 5.6, .26))
    d["hlava"] = tuple(k(t, (0, (24, 4)), (.55, (24, 4)), (.74, (36, 8)), (1.10, (2, -2)), (2.5, (3, 0)), (2.75, (26, 1)), (3.4, (26, 1)), (3.65, (0, -4)), (5, (0, -2))))
    d["tilt"] = float(k(t, (.9, 0.), (1.25, -8.), (2.3, -6.), (2.6, 3.), (3.5, 3.), (3.75, -8.)))
    d.update(tvar(t, "M", Mrk=mrk(t, .66, 2.55, 3.9), Udiv=.7 * puls(t, .52, .10, .25, .2)))
    return d


def A_A(t):
    """Vykoukne od krbu, přeskočí opěradlo a dopadne mezi ně."""
    S0, S1 = V((0, .90, .62)), V((0, .06, SED_Z))
    let = (t - T_SKOK) / (T_DOPAD - T_SKOK)
    if t < T_SKOK:
        n = float(k(t, (0, .3), (.12, .1), (T_SKOK, 1.)))
        return dict(kde=S0 + V((0, 0, -.045 * n)), akce=("Idle", 1), krk=(0, -6 + 14 * n, 0), hl=(0, -4 + 8 * n, 0), usi=22 * n, Usmev=.5, Zornice=.8, mavni=(6, t * 9))
    if let < 1:
        q = oblouk(t, T_SKOK, T_DOPAD, S0, S1)
        return dict(kde=q, pitch=float(k(let, (0, -24.), (.45, 0.), (1, 20.))), akce=("Idle", 1), krk=(0, float(k(let, (0, 10.), (1, -14.))), 0), usi=30, Usmev=.7, Zornice=.6, mavni=(14, t * 10),
                    tlapky={"P.L": (.05, -.24 - .05 * let, .10 + .12 * math.sin(math.pi * min(1, let * 1.2))), "P.R": (-.05, -.24 - .05 * let, .12 + .12 * math.sin(math.pi * min(1, let * 1.2))), "Z.L": (.05, .24, .06 + .05 * math.sin(math.pi * let)), "Z.R": (-.05, .24, .04 + .05 * math.sin(math.pi * let))})
    u = t - T_DOPAD
    sq = puls(u, -.02, .07, .03, .22)
    ot = tuple(k(t, (1.4, (0, 0, 0)), (2.35, (0, 0, 0)), (2.55, (26, -8, 6)), (3.3, (26, -8, 6)), (3.55, (0, -4, 0)), (4.35, (0, -4, 0)), (4.60, (38, -4, 0))))
    return dict(kde=S1 + V((0, 0, zhoup(t) * .6)), akce=("Idle", 1), mix=("Sed", 60, float(k(u, (.10, 0.), (.38, 1.)))), telo=(0, 0, -.06 * sq, 8 * sq), krk=(ot[0] * .5, 10 * sq + ot[1], 0), hl=(ot[0] * .5, 0, ot[2]), usi=26 * sq,
                Usmev=.8, Zornice=float(k(t, (4.35, .2), (4.6, .9))), Mrk=mrk(t, 1.5, 3.1, 3.85), mavni=(8, t * 3.4))


def Z_A(t):
    hraj(J, J_A, t), hraj(M, M_A, t), kocour(A_A, t)
    okoli(t)
    pos = k(t, (0, (.30, -5.35, 1.62)), (1.25, (.10, -4.25, 1.42), "o"), (5.0, (-.03, -3.75, 1.36), "l"))
    kamera(pos, k(t, (0, (0, .1, 1.32)), (1.25, (0, 0, 1.20), "o"), (5.0, (0, 0, 1.14), "l")), 39, ruka=.004, t=t)


def J_B(t):
    d = sedi(J, XJ, t, hlava=tuple(k(t, (5, (-26, 2)), (7.0, (-26, 2)), (7.3, (-34, 6)), (7.8, (-20, 0)))), tilt=-4)
    d.update(tvar(t, "J", Mrk=mrk(t, 6.1, 8.0)))
    return d


def M_B(t):
    zd = sedi(M, XM, t, R=(XM - .165, -.34, 1.02), Rd=(-.35, -.30, .88), Rp=(.1, -1, .3), L=(XM + .14, -.22, .66), pest=(20, 6), bend=8)
    st_ = sedi(M, XM, t, R=(XM - .165, -.34, 1.02), Rd=(-.35, -.30, .88), Rp=(.1, -1, .3), L=(XM + .20, -.34, 1.03), Ld=(.35, -.30, .88), Lp=(-.1, -1, .3), pest=(6, 6), bend=10)
    la = sedi(M, XM, t, L=(XM + .045, -.145, .955), R=(XM - .045, -.150, .930), Ld=(-.80, -.25, .5), Rd=(.80, -.25, .5), Lp=(0, 1, .1), Rp=(0, 1, .1), pest=(14, 14), bend=6)
    sm = sedi(M, XM, t, L=(XM + .40, -.32, 1.12), Ld=(.85, -.30, .30), Lp=(-.1, -.35, 1), R=(XM - .02, -.15, .93), Rd=(.80, -.25, .5), Rp=(0, 1, .1), pest=(4, 14), bend=6, twist=10, side=-4)
    d = smes(smes(smes(smes(sedi(M, XM, t), zd, w(t, 5.38, 9, .24)), st_, w(t, 6.22, 9, .24)), la, w(t, 7.22, 11, .28)), sm, w(t, 8.38, 11, .28))
    q = w(t, 8.38, 11, .28)                                    # ruka jde ke stromečku obloukem pod bradou, ne přes obličej
    d["L"] = tuple(V(d["L"]) + V((0, -.06, -.15)) * 4 * q * (1 - q))
    d["hlava"] = tuple(k(t, (5.0, (4, -2)), (5.35, (4, -2)), (5.6, (-3, 5)), (6.2, (-3, 5)), (6.45, (5, -3)), (7.2, (5, -3)), (7.5, (-2, 7)), (8.35, (-2, 5)), (8.68, (34, -2)), (9.15, (34, -2)), (9.42, (6, -2))))
    d["tilt"] = float(k(t, (5.35, -3.), (5.6, 5.), (6.2, 5.), (6.45, -5.), (7.2, -5.), (7.5, 9.), (8.35, 9.), (8.65, -4.)))
    d.update(tvar(t, "M", Mrk=max(mrk(t, 5.5, 6.9, 9.3), 1.0 * w(t, 7.45, 7.95, .08, .10))))
    return d


T_OPER = (6.95, 7.42)                                          # Arnymod vyskočí na opěradlo


def A_B(t):
    P0, P1 = V((0, .06, SED_Z)), V((.13, .50, .865))
    otoc = float(k(t, (6.45, 0.), (6.88, 155.), (T_OPER[0] + .1, 155.), (T_OPER[1] + .05, 92.)))
    if t < 6.45:
        g_ = tuple(k(t, (5, (38, -4, 0)), (5.5, (38, -4, 0)), (5.7, (-24, -10, -6)), (6.1, (-24, -10, -6)), (6.3, (44, -10, 0))))
        return dict(kde=P0, akce=("Sed", 60), krk=(g_[0] * .5, g_[1], 0), hl=(g_[0] * .5, 0, g_[2]), Usmev=.6, Zornice=float(k(t, (6.1, .2), (6.35, 1.))), Mrk=mrk(t, 5.6), mavni=(9, t * 4))
    if t < T_OPER[0]:
        n = float(k(t, (6.72, 0.), (T_OPER[0], 1.)))
        return dict(kde=P0 + V((0, .08 * n, -.03 * n)), yaw=otoc, akce=("Sed", 60), mix=("Idle", 1, float(k(t, (6.45, 0.), (6.65, 1.)))), krk=(0, -16 * n, 0), usi=14 * n, Zornice=1, mavni=(7, t * 6))
    if t < T_OPER[1]:
        u = (t - T_OPER[0]) / (T_OPER[1] - T_OPER[0])
        return dict(kde=oblouk(t, *T_OPER, P0 + V((0, .08, 0)), P1), yaw=otoc, pitch=float(k(u, (0, -30.), (.6, -8.), (1, 6.))), akce=("Idle", 1), usi=24, Zornice=1, mavni=(12, t * 9),
                    tlapky={"P.L": (.05, -.24, .12), "P.R": (-.05, -.24, .12), "Z.L": (.05, .20, .05), "Z.R": (-.05, .20, .05)})
    s_ = float(k(t, (T_OPER[1] + .14, 0.), (T_OPER[1] + .40, .10, "i"), (9.85, .10 + .62 * 2.03, "l")))
    f = 1 + (s_ / .62 * 24) % 24
    return dict(kde=P1 + V((s_, 0, 0)), yaw=92, akce=("Idle", 1), mix=("Walk", f, float(k(t, (T_OPER[1] + .14, 0.), (T_OPER[1] + .35, 1.)))), krk=(0, 6, 0), usi=4, Zornice=1, mavni=(10, t * 5))


def Z_B(t):
    hraj(J, J_B, t), hraj(M, M_B, t), kocour(A_B, t)
    okoli(t)
    kamera(k(t, (5.0, (-.02, -2.52, 1.27)), (8.3, (-.10, -2.22, 1.25), "l"), (9.85, (-.02, -2.10, 1.24), "l")), k(t, (5.0, (-.33, 0, 1.08)), (7.0, (-.32, 0, 1.09), "l"), (8.4, (-.24, 0, 1.10)), (9.85, (-.14, 0, 1.11))), 39, ruka=.004, t=t)


def ruka_strom(t):
    """Kde Jarpos drží stromek (zápěstí)."""
    return strom_M(t) @ (SMER * .30 + V((0, 0, 1.15)))


def J_C(t):
    z0 = sedi(J, XJ, t, L=(XJ + .26, -.26, 1.03), Ld=(.45, -.6, .65), Lp=(-.4, -.6, .5), R=(XJ - .13, -.20, .67), pest=(8, 20), bend=8)
    pal = sedi(J, XJ, t, L=(XJ + .30, -.06, 1.14), Ld=(.55, .35, .75), Lp=(-.6, -.5, .2), R=(XJ - .13, -.20, .67), pest=(58, 20), side=-2, bend=5)
    h_ = ruka_strom(t)
    chy = sedi(J, XJ + .02, t, L=tuple(h_), Ld=(.15, .45, .88), Lp=(.8, .55, -.1), Lpole=(.9, -.2, -.6), R=(XJ - .16, -.24, .69), pest=(8, 34), twist=24, side=7, bend=1, ramena=6)
    d = smes(smes(smes(sedi(J, XJ, t), z0, w(t, 10.85, 20, .22)), pal, w(t, 11.35, 20, .24)), chy, w(t, T_CHYT - .20, 20, .20))
    d["hlava"] = tuple(k(t, (9.85, (-10, -6)), (10.3, (-8, -9)), (10.7, (-6, 2)), (12.35, (-6, 0)), (12.60, (26, -4)), (T_CHYT - .10, (30, -10)), (T_CHYT + .22, (-26, 0)), (14.3, (-24, 0))))
    d["tilt"] = float(k(t, (9.85, 6.), (10.75, -4.), (12.4, -3.), (12.7, 0.), (T_CHYT + .2, -6.)))
    sm_ = .05 * math.sin(t * 21) * w(t, 10.02, 10.75, .1, .15)
    d["hip"] = (d["hip"][0], d["hip"][1], d["hip"][2] + .10 * sm_)
    u = usta(t, "J")
    lek = w(t, 12.50, T_CHYT + .05, .10, .25)
    d.update(Usmev=max(.95 - .4 * u, 0) * (1 - .8 * lek), Udiv=max(.75 * u, .8 * lek), OboNahoru=max(.3 + .3 * u, lek), Mrk=max(mrk(t, 11.2, 14.1), .7 * w(t, 10.05, 10.65, .1, .15)), PohledL=.9 * w(t, 13.42, 13.95, .08, .1))
    return d


def M_C(t):
    d = sedi(M, XM, t, hlava=(30, 0))
    d.update(tvar(t, "M", Mrk=mrk(t, 11.0, 13.3)))
    return d


VE_STROMU = V((.05, -.15, 1.06))                               # kde Arnymod ve stromku visí (v souřadnicích stromku)


def A_C(t):
    P0 = V((.70, .50, .865))
    if t < T_STROM - .42:
        vrt = puls(t, 10.0, .15, .45, .15) * math.sin(t * 30)
        r1, r2 = (puls(t, q - .10, .10, .02, .20) for q in RANY)
        z1, z2 = (puls(t, q - .34, .22, .02, .12) for q in RANY)
        tl = V((-.035, -.16, .0)).lerp(V((-.02, -.27, .40)), max(z1, z2) * .75 + max(r1, r2) * .25)
        tl = tl.lerp(V((.035, -.40, .36)), max(r1, r2))
        return dict(kde=P0 + V((0, 0, .004 * vrt)), yaw=88 + 3 * vrt, akce=("Sed", 60), krk=(0, -4 + 8 * max(r1, r2), 0), hl=(0, 0, 10 * max(z1, z2)), usi=12 * max(r1, r2), tlapky={"P.R": tuple(tl)} if max(r1, r2, z1, z2) > 0 else None,
                    Zornice=1, Usmev=.5, Mrk=mrk(t, 10.25), mavni=(12, t * 6))
    S1 = strom_M(T_STROM) @ VE_STROMU
    if t < T_STROM:
        t0 = T_STROM - .30
        n = float(k(t, (T_STROM - .42, 0.), (t0, 1.)))
        if t < t0:
            return dict(kde=P0 + V((-.03 * n, 0, -.03 * n)), yaw=88, akce=("Sed", 60), mix=("Idle", 1, n), krk=(0, -14 * n, 0), usi=20 * n, Zornice=1, mavni=(8, t * 9))
        u = (t - t0) / .30
        return dict(kde=oblouk(t, t0, T_STROM, P0, S1), yaw=float(k(u, (0, 88.), (1, 40.))), pitch=-24 * (1 - u), akce=("Idle", 1), usi=28, Zornice=1, Udiv=.6, mavni=(14, t * 9),
                    tlapky={"P.L": (.06, -.28, .24), "P.R": (-.06, -.28, .24), "Z.L": (.05, .22, .03), "Z.R": (-.05, .22, .03)})
    X = strom_M(t)                                             # visí mezi větvemi a kouká ven
    n = naklon(t)
    ven = float(k(t, (T_STROM, 40.), (T_STROM + .25, -8.)))
    kou = tuple(k(t, (12.2, (0, 0)), (12.5, (-26, -4)), (13.0, (-26, -4)), (13.35, (0, 0)), (13.6, (6, 4))))
    return dict(kde=X @ VE_STROMU, yaw=ven, roll=-n * .85, akce=("Idle", 1), krk=(kou[0] * .5, kou[1], 0), hl=(kou[0] * .5, 0, 9 * w(t, 13.45, 20)), usi=float(k(t, (12.4, 0.), (12.6, 42.), (13.2, 42.), (13.45, 8.))), Zornice=float(k(t, (13.1, 1.), (13.4, .5))),
                Udiv=w(t, 12.3, 13.15, .1, .2), Mnau=.9 * puls(t, 13.82, .08, .12, .16), Usmev=float(k(t, (13.45, 0.), (13.6, 1.))), Mrk=mrk(t, 13.5, 13.75), mavni=(5, t * 4),
                tlapky={"P.L": (.075, -.20, .20), "P.R": (-.075, -.20, .20), "Z.L": (.06, .08, .02), "Z.R": (-.06, .08, .02)})


def Z_C(t):
    hraj(J, J_C, t), hraj(M, M_C, t), kocour(A_C, t)
    okoli(t)
    rozh = sum(dozniva(t, q, 34, 1.7, 1.1) for q in RANY) + dozniva(t, T_STROM, 40, 1.5, .8)
    banka.matrix_world = Matrix.Translation(strom_M(t) @ V((-.27, -.34, 1.36)) if t < T_STROM else strom_M(t) @ V((-.27, -.34, 1.36))) @ Ry(rozh).to_4x4()
    kamera(k(t, (9.85, (.34, -2.62, 1.36)), (11.85, (.40, -2.43, 1.36), "l"), (12.20, (.42, -2.86, 1.38)), (12.70, (.42, -2.84, 1.38), "l"), (13.12, (.42, -2.60, 1.38)), (14.3, (.44, -2.48, 1.36), "l")), k(t, (9.85, (.72, .2, 1.20)), (11.85, (.77, .2, 1.22), "l"), (12.20, (.85, .2, 1.24)), (12.70, (.83, .2, 1.24), "l"), (13.12, (.70, .2, 1.24)), (14.3, (.70, .2, 1.22))), 40, roll=dozniva(t, T_CHYT, 1.4, 5, 7), ruka=.004, t=t)


def J_D(t):
    h_ = ruka_strom(t)
    drz = dict(L=tuple(h_), Ld=(.15, .45, .88), Lp=(.8, .55, -.1), Lpole=(.9, -.2, -.6), twist=22, side=6, ramena=5, bend=2)
    z0 = sedi(J, XJ + .02, t, **drz, R=(XJ - .15, -.20, .665), pest=(8, 20))
    mv = sedi(J, XJ + .02, t, **drz, R=(XJ - .20 - .03 * math.sin(t * 13), -.24, 1.22), Rd=(-.15 - .34 * math.sin(t * 13), -.1, 1), Rp=(0, -1, 0), Rpole=(-.4, .5, -.9), pest=(8, 2))
    d = smes(z0, mv, max(w(t, 14.45, 16.45, .22), w(t, 18.85, 21, .22)))
    bo = puls(t, T_BONK, .05, .04, .22)
    d["hlava"] = tuple(k(t, (14.3, (-22, 0)), (14.6, (-22, -3)), (16.5, (-20, 0)), (16.72, (4, -20)), (T_BONK, (2, -16)), (17.25, (-24, 2)), (17.42, (-46, 16)), (18.6, (-46, 14)), (18.85, (-22, -2)), (20, (-22, -2))))
    d["hlava"] = (d["hlava"][0], d["hlava"][1] + 16 * bo)
    d["tilt"] = float(k(t, (14.3, -5.), (14.6, 5.), (16.5, 3.), (18.6, -4.), (18.9, 8.)))
    d.update(tvar(t, "J", usm=.95 * (1 - .8 * w(t, 16.6, 17.3, .1, .2)), Udiv=max(.75 * usta(t, "J"), .8 * w(t, 16.62, 16.95, .08, .1)), Mrk=max(mrk(t, 15.9, 18.75), w(t, T_BONK, 17.12, .04, .10))))
    return d


def M_D(t):
    z0 = sedi(M, XM, t)
    mv = sedi(M, XM, t, **mavani(XM, -1, t, z_=1.33), pest=(20, 2), side=3)
    ti = sedi(M, XM, t, L=(XM + .05, -.24, 1.00), R=(XM - .04, -.26, .99), Ld=(-.25, -.35, .9), Rd=(.25, -.35, .9), Lp=(-1, .1, 0), Rp=(1, .1, 0), pest=(8, 8), bend=9)
    d = smes(smes(z0, mv, max(w(t, 14.42, 16.4, .22), w(t, 18.9, 21, .25))), ti, w(t, 17.45, 18.75, .22))
    d["hlava"] = tuple(k(t, (14.3, (3, 0)), (14.55, (3, -4)), (16.5, (6, 0)), (16.75, (34, -8)), (17.2, (34, 0)), (17.45, (34, 14)), (18.65, (34, 12)), (18.9, (3, -3)), (20, (3, -3))))
    d["tilt"] = float(k(t, (14.3, 0.), (14.6, -7.), (16.5, -5.), (16.8, 0.), (17.5, 6.), (18.7, 6.), (18.95, -8.)))
    d.update(tvar(t, "M", Udiv=max(.75 * usta(t, "M"), .7 * w(t, 16.75, 17.45, .1, .2)), Mrk=mrk(t, 14.5, 16.4, 18.8)))
    return d


def A_D(t):
    P0 = V((0, .06, SED_Z))
    ch = float(k(t, (T_TLAPKY - .28, 0.), (T_TLAPKY, 1., "o")))
    h_ = tlapky_hvezda(t) - P0
    p1, p2 = V((.05, -.15, .0)).lerp(h_ + V((.092, -.035, -.030)), ch), V((-.05, -.15, .0)).lerp(h_ + V((-.092, -.035, -.030)), ch)
    g_ = tuple(k(t, (14.3, (10, 0, 0)), (14.6, (0, -8, 6)), (16.4, (0, -6, -4)), (16.72, (26, -26, 0)), (T_BONK, (26, -24, 0)), (T_TLAPKY - .08, (6, -8, 0)), (17.7, (0, 16, 0)), (17.95, (0, 12, 0)), (18.15, (0, -14, 0)), (18.6, (0, -8, 7)), (20, (0, -8, 7))))
    return dict(kde=P0 + V((0, 0, -.012 * puls(t, T_TLAPKY, .05, .03, .15))), akce=("Sed", 60), krk=(g_[0] * .5, g_[1], 0), hl=(g_[0] * .5, 0, g_[2]), tlapky={"P.L": tuple(p1), "P.R": tuple(p2)} if ch > 0 else None, usi=14 * w(t, 16.7, 17.4),
                Usmev=float(k(t, (16.5, .8), (16.7, 0.), (17.6, 0.), (17.9, 1.))), Udiv=w(t, 16.7, 17.6, .1, .2), Zornice=float(k(t, (16.5, .3), (16.75, 1.), (18.4, 1.), (18.8, .5))), Mnau=.9 * puls(t, 18.10, .10, .22, .20),
                Mrk=max(mrk(t, 14.9, 16.1), float(k(t, (18.95, 0.), (19.05, 1.), (19.45, 1.), (19.55, 0.)))), mavni=(9, t * 4))


def Z_D(t):
    hraj(J, J_D, t), hraj(M, M_D, t), kocour(A_D, t)
    okoli(t, 1.)
    banka.matrix_world = Matrix.Translation(strom_M(t) @ V((-.27, -.34, 1.36)))
    kamera(k(t, (14.3, (.05, -4.05, 1.42)), (16.5, (.03, -4.30, 1.46), "l"), (17.2, (.02, -3.95, 1.42)), (20.0, (.0, -4.40, 1.44), "l")), k(t, (14.3, (.02, 0, 1.24)), (16.5, (.02, 0, 1.31)), (17.4, (.01, 0, 1.24)), (20.0, (.0, 0, 1.29))), 39, ruka=.004, t=t)


ZABERY = [(-1, T_ZABER_B, Z_A), (T_ZABER_B, T_ZABER_C, Z_B), (T_ZABER_C, T_ZABER_D, Z_C), (T_ZABER_D, 99, Z_D)]


def nastav(t):
    """Celý stav scény v čase t."""
    banka.matrix_world = Matrix.Translation(strom_M(t) @ V((-.27, -.34, 1.36)))
    next(f for a, b, f in ZABERY if a <= t < b)(t)
    q = dej_hvezdu(t)
    L_HV.location = q + V((0, -.10, .02))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
