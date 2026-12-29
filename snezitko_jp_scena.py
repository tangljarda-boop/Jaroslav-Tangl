"""
Režie filmu „Japonsko: 108 úderů a zlozvyky“ (60 s, 9:16): obývák → kouzelné sněžítko → tichý chrámový dvůr → velký úklid a závod na verandě →
nekonečná nudle → zvon, ze kterého vyskakují zlozvyky → jízda na kládě → gauč.
Spuštění:  DIL=jp POSTEL_OUT=japonsko_out blender -b --factory-startup -P snezitko_jp_scena.py -- část počet      zkušební snímky: ST=0.5,2.1
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snezitko_jp_veci import *          # noqa: E402,F403

otres = lambda t, sila=.012: sum(sila * math.exp(-7 * (t - z)) * math.sin(58 * (t - z)) for z in (*UDER, T_108) if 0 <= t - z < .8)


# ============================================================================ další herci: mnich a dvě školní děti
def kompars(q, druh, barvy=()):
    """Nový herec: míry, vlastní výrazy a u dětí jiné barvy vlasů a kabátku."""
    q.druh, q.tvare, q.N = druh, [], q.arm.name
    LIDE[q], MIRY[q], SIRE[q] = [o for o in (q.body, q.face)], RODINA[druh], dict(J=.115, M=.105, K=.085)[druh]
    if barvy:
        q.body.data = q.body.data.copy()
        for o in (q.body, q.face):
            for i, m in enumerate(o.data.materials):
                for c, h in barvy:
                    n = m.name.split(".")[0] if m else ""
                    if n.endswith("_" + c) or n.startswith(c + "_"):
                        m = m.copy()
                        b = bsdf(m).inputs["Base Color"]
                        for l_ in b.links:
                            m.node_tree.links.remove(l_)
                        b.default_value = srgb(h)
                        o.data.materials[i] = m
                        break
    for kb in q.keys[1:]:
        kb.slider_min, kb.slider_max = -1, 3
    do_svetla(*LIDE[q])
    return q


nacti("Mnich_jp")
MN = kompars(Muz("Mnich_jp"), "J")
_c = (("vlasy", "#17120F"), ("vlasy_sv", "#2B221D"), ("oboci", "#17120F"))
K2, K3 = kompars(Muz("Kubmod_jp", "b"), "K", (*_c, ("svetr", "#2FA36B"), ("limec", "#12402E"))), kompars(Muz("Kubmod_jp", "c"), "K", (*_c, ("svetr", "#F27C9E"), ("limec", "#A8325E")))
bpy.context.view_layer.update()


def _oko(q):
    """Střed levé (+x) duhovky v klidové póze."""
    me = q.face.data
    P = [me.vertices[i].co for p in me.polygons if me.materials[p.material_index].name.split(".")[0].endswith("_duhovka") for i in p.vertices if me.vertices[i].co.x > 0]
    return sum(P, V((0, 0, 0))) / len(P)


OKO_KDE = {q: _oko(q) for q in (MD, J)}


def dopad_(q, x, y, yaw, t, t0, dop, z0=0., **kw):
    """Pád shora: přiletí s rukama nahoře, ve sněhu podklesne a zvedne se."""
    u = t - t0
    z, v = max(0, dop - u) * 8.5, RODINA[q.druh][0] / .942
    s = kk(u - dop, (-.01, 0.), (.07, 1.), (.42, 0.))
    d = stuj(q, x, y, yaw, z + z0, boky=(0, .06 * s, -.27 * s * v), **{**dict(bend=6 + 30 * s, kolena=(0, -1, .1)), **kw})
    if z > 0 or s > .02:
        n = 1 if z > 0 else s
        b, _ = prostor(x, y, yaw, z + z0)
        d["L"], d["R"] = smer(d["L"], b(.46 * v, -.12 * v, 1.35 * v), n), smer(d["R"], b(-.46 * v, -.12 * v, 1.35 * v), n)
    return d


def ctyri(q, x, y, yaw, t, z=ZP, bezi=1., tempo=15., f=0., utira=0., **kw):
    """Na čtyřech jako děti v japonské škole: dlaně na hadru, zadek nahoru, nohy běží."""
    v, a = RODINA[q.druh][0] / .942, t * tempo + f
    b, n = prostor(x, y, yaw, z)
    h = .070 * math.sin(t * 13 + f) * utira
    d = dict(hip=b(0, .12 * v, (.66 + .03 * abs(math.sin(a)) * bezi) * v), yaw=yaw, pitch=56, bend=26, hlava=(0, -52), L=b(.12 * v + h, -.60 * v, .075), R=b(-.12 * v + h, -.60 * v, .075), Ld=n(.05, -1, -.05), Rd=n(-.05, -1, -.05), Lp=n(0, 0, -1), Rp=n(0, 0, -1), Lpole=n(.8, .5, .3), Rpole=n(-.8, .5, .3), pest=(0, 0), kolena=n(0, -1, .1))
    for s, sg in (("L", 1), ("R", -1)):
        c, zd = math.sin(a + (0 if sg > 0 else math.pi)), max(0, math.cos(a + (0 if sg > 0 else math.pi)))
        d["f" + s] = (*b(sg * .10 * v, (.40 - .25 * c * bezi) * v, .13 * v + .10 * zd * v * bezi), yaw, 26 + 16 * c * bezi)
    return do_sveta(d, x, y, yaw, z, kw)


def hadr(i, q, yaw=0):
    """Hadr pod dlaněmi."""
    c = (ruka(q, "L") + ruka(q, "R")) / 2
    dej(f"hadr{i}", T(c.x, c.y, ZP + .004) @ R4(yaw))


# ============================================================================ doma
def a1(t):
    """Obří oko za lupou: kolik máte zlozvyků?"""
    scena("byt", ("hostina", "balonky"))
    n, dal = kk(t, (1.24, 0.), (1.52, 1.)), kk(t, (.34, 0.), (1.02, 1.))
    nz = float(OKO_KDE[MD].y) - .100

    def p(t, L=(.26, -.20, 1.10), Ld=(-.2, -.5, .8)):
        return {**stuj(MD, 1.44, -.47, 4 - 4 * dal + 2 * sin(t, 1.7), L=smer(L, (.30, -.26, 1.10), n), Ld=smer(Ld, (-.1, -.55, .8), n), Lp=(-.9, -.3, .1), Lpole=(.9, .3, -.6), R=smer((-.20, -.04, .92), (-.15, -.33, 1.20 + .012 * sin(t, 9)), n), Rd=smer((.1, -.1, -1), (.10, -.72, .62), n), Rp=smer((0, 0, -1), (0, -.62, -.72), n), Rpole=(-.9, .3, -.5),
                       pest=(50, 20 + 70 * n), bend=6 + 3 * dal, hlava=(3 * sin(t, 2.), -2), tilt=5 * sin(t, 2.4)), **tvar(t, "M", .8, OboNahoru=.7, Mrk=puls(t, .28, .05, .03, .06))}
    zahraj(MD, p, t)
    G = lambda: MD.M @ MD.bod("head", (OKO_KDE[MD].x, nz, OKO_KDE[MD].z))
    b, _ = prostor(1.44, -.47, 0)
    e = V((G().x - 1.44, G().y + .47, G().z))                  # ruka drží rukojeť pod sklem
    zahraj(MD, lambda t: p(t, tuple(e + V((.050, .030, -.235))), (-.35, -.28, .9)), t, ukaz="R" if n > .3 else "")
    E_ = MD.M @ MD.bod("head", OKO_KDE[MD])
    P = kam_(((E_.x, E_.y - .50, E_.z), (E_.x, E_.y + .4, E_.z), 33), ((1.50, -1.72, 1.52), (1.50, 0, 1.52), 50), dal)
    c = E_ + (V(P[0]) - E_).normalized() * .100
    X = T(*c.lerp(ruka(MD, "L") + V((-.012, -.012, .165)), n)) @ R4(6 * dal + 10 * n + 3 * sin(t, 3.) * dal, "Y") @ R4(90 - 16 * n, "X")
    dej("lupa", X), dej("cocka", X)
    hraj(JD, {**sed_gauc(JD, 2.12, t, bend=14, hlava=(-10, -4), side=6 * sin(t, 2.)), **tvar(t, None, .2, OboNahoru=.9, Udiv=.2 * w(t, 1.2))})
    hraj(KD, {**sed_gauc(KD, 1.62, t, bend=16), **tvar(t, None, .9, Udiv=.45 * w(t, .7, 1.5), OboNahoru=.8)})
    kamera(*P), svetla(1.7, 1.4)


VECI_SV = ("ovladac", "chipsy", "ponozka", "cokolada", "ovl_hry")
T_VEC = [2.92 + .235 * i for i in range(5)]                    # kdy co vypadne


def a2(t):
    """Já? Žádný! A ze svetru se mu to sype."""
    scena("byt", ("hostina", "balonky"))
    X, st = 2.08, w(t, 3.05)
    tr = sum(math.exp(-9 * (t - z)) * math.sin(40 * (t - z)) for z in T_VEC if 0 <= t - z < .5)

    def p(t):
        return {**sed_gauc(JD, X, t, bend=2 + 12 * st, hlava=(0, kk(t, (2.1, -10.), (2.9, -12.), (3.12, 22., "o"), (3.85, 24.), (4.05, 0.))), side=3 * tr, tilt=-4 + 6 * st, L=smer((X + .10, .98, .98), (X + .30, 1.02, .82 + .05 * sin(t, 17)), st), Ld=smer((-.9, -.3, .3), (.2, -.8, .5), st), Lp=smer((-.2, 1, 0), (-.4, .2, .8), st), Lpole=(.9, .1, -.4),
                              R=(X - .22, .98, .74 + .06 * st), Rd=smer((.2, -.9, -.2), (-.2, -.8, .5), st), pest=(10, 14)), **tvar(t, "J", .9 - .75 * st, OboNahoru=.5 + .5 * st, Udiv=max(1.7 * usta(t, "J"), .55 * w(t, 3.3)))}
    hraj(JD, p(t)), hraj(KD, {**sed_gauc(KD, 1.51, t, bend=12 - 6 * st, hlava=(26 - 20 * w(t, 3.8), -4), L=(1.60, 1.04, .72 + .12 * st), R=(1.42, 1.04, .72 + .12 * st)), **tvar(t, None, .9, Udiv=.75 * st * abs(math.sin(t * 13)), OboNahoru=.8)})
    for i, (jm, z) in enumerate(zip(VECI_SV, T_VEC)):
        u = t - z
        if u > 0:
            sg = (1, -1, .4, -.7, .9)[i]
            c = V((X + .05 * sg, 1.12, .86)) + V((.62 * sg, -1.05, 2.25)) * u - V((0, 0, 3.6)) * u * u
            dej(jm, T(*c) @ R4(260 * u * sg, 70 - 420 * u, 30 * i) @ Z4(1.15 * min(1, u / .08)), c.z > .30)
        s = pop(t, z + .12)
        if s > .01:
            dej(f"cislo{i + 1}", T(1.86 + .158 * (i - 2), .98, 1.675 + .045 * (i % 2)) @ R4(7 * (-1) ** i, "Y") @ Z4(.92 * s))
    kamera((1.86, -.98 + .14 * (t - 2.1), 1.24), (1.86, 1.3, 1.25), 49), svetla(1.6, 1.3)


def a3(t):
    """Marmodl zatřepe Japonskem a Kuba nakoukne."""
    u, t0 = od("a3", t), Z["a3"][0]
    scena("byt", ("hostina",))
    tr = w(u, .80, 1.80, .08, .15)
    zar = kk(u, (1.0, 0.), (2.0, 1.))
    X, Y, YW = .74, 1.62, -8
    st = lambda u: V((kk(u, (0, -.40), (.42, -.06, "o")), kk(u, (0, .12), (.42, -.40, "o")), kk(u, (0, .86), (.42, 1.14, "o")))) + V((.022 * sin(u, 41), 0, .015 * sin(u, 33))) * w(u, .80, 1.80, .08, .15)
    kn = kk(u, (2.02, 0.), (2.24, 1., "o"))

    def p(t):
        u = t - t0
        c = st(u)
        return {**stuj(MD, X, Y, YW, L=tuple(c + V((.115, .030, .005))), R=tuple(c + V((-.115, .030, .005))), Ld=(-.25, -.80, .45), Rd=(.25, -.80, .45), Lp=(-1, 0, .1), Rp=(1, 0, .1), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(26, 26), twist=-34 * (1 - kk(u, (0, 0.), (.42, 1., "o"))), bend=6, hlava=(kk(u, (.7, 0.), (1., -8.), (2., -8.), (2.3, -22.)), kk(u, (.7, 0.), (.95, 14.), (1.7, 10.))), tilt=5 * sin(t, 2.3)), **tvar(t, "M", .9, OboNahoru=.5)}
    zahraj(MD, p, t)
    c = (ruka(MD, "L") + ruka(MD, "R")) / 2
    Q = T(c.x, c.y - .015, c.z - .032) @ R4(YW + 10, 4 * tr * sin(t, 37), 13 * tr * sin(t, 41, 1))
    polozit("jp", Q)
    G = Q @ V((0, 0, Z_STRED))
    zatres(t, t0 + .84, G)
    if kn > 0:                                                 # Kubova hlava hned vedle skla
        hraj(KD, {**stuj(KD, G.x - .225 - .30 * (1 - kn), G.y + .06, 10, G.z - 1.065 - .30 * (1 - kn), bend=8, hlava=(26 - 26 * w(t, S(3) + .1), 0), tilt=-7), **tvar(t, "K", .7, OboNahoru=1.2, Udiv=max(.35, 1.6 * usta(t, "K")))})
    P = kam_(((.60, .10, 1.40), (.60, 2.0, 1.20), 50), (tuple(G + V((-.095, -.90, .075))), tuple(G + V((-.095, .3, .010))), 42), kk(u, (1.35, 0.), (2.25, 1.)))
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = Q @ V((-.03, -.02, .16)), 3.4 * zar, srgb("#FFB08A")[:3]
    SV_OHEN.rotation_euler = (V((X, Y, 1.6)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
    arny(t, KOCKA_K, -4, hl=(kk(u, (0, 26.), (.5, 4.)), 0, 4 * sin(t, 1.5)), Privrene=.35, Zornice=.5 + .4 * zar)
    kamera(*P), svetla(1.7, 1.3)


KOC_A4 = V((.115, 2.385, KOMODA))                              # Arny sedí vedle sněžítka


def slurp(q, t, vst, t0, odkud, C, dol=.46, f=0.):
    """Vcucnutí do skla: připlave shora, převrátí se hlavou napřed a natáhne se jako nudle."""
    u = (t - t0) / dol
    if t < vst or u >= 1:
        return
    s, p_ = max(0, u) ** 1.9, kk(t, (vst, 0.), (vst + .30, 1., "o"))
    A_ = V(odkud) + V((.020 * sin(t, 5, f), 0, .48 * (1 - p_) + .015 * sin(t, 7, f)))
    M_ = A_.lerp(C, .45) + V((.05 if odkud[0] > .42 else -.05, -.08, .10))
    P = lambda x: A_.lerp(M_, x).lerp(M_.lerp(C, x), x) + V((.030 * math.sin(9 * x + f) * x, 0, 0)) * (1 - x)
    d = (P(min(1, s + .03)) - P(s - .001)).normalized()
    yy = (V((0, 1, 0)) - d * d.y).normalized()                 # obličejem ke kameře
    cil = Matrix((yy.cross(d), yy, d)).transposed().to_quaternion()
    o = R4(26 * sin(t, 4, f), 0, 16 * sin(t, 6, f)).to_quaternion().slerp(cil, kk(u, (-.30, 0.), (.25, 1.)))
    v, st = RODINA[q.druh][0], 1 + 1.5 * min(1, max(0, u) * 1.7)
    n = .225 * (1 - s) ** .5 + .004
    X = T(*P(s)) @ o.to_matrix().to_4x4() @ Matrix.Diagonal((n / st ** .4, n / st ** .4, n * st, 1)) @ T(0, 0, -v * (.6 + .5 * min(1, max(0, u) * 2)))
    r = min(1, max(0, u + .3) * 1.5)
    zahraj(q, lambda t: {**leti(q, t * 1.5, f), **({} if r < .1 else dict(L=(.12, -.12, 1.95 * v / .942 * r + 1.1 * (1 - r)), R=(-.12, -.12, 1.95 * v / .942 * r + 1.1 * (1 - r)), Ld=(0, 0, 1), Rd=(0, 0, 1))), **tvar(t, None, .2, Udiv=1.4, OboNahoru=1.)}, t, X)


def a4(t):
    """Sněžítko je vcucne jednoho po druhém jako nudle; kocoura za ocas."""
    u, t0 = od("a4", t), Z["a4"][0]
    scena("byt", ("hostina", "balonky"))
    for o, _ in SNEZITKA["es"]:
        o.hide_render = True
    C = MISTA["jp"] + V((0, 0, .150))
    TS = (t0 + 1.44, t0 + 1.72, t0 + 1.98)
    for q, v, z, odk, f in ((JD, 1.00, TS[0], (.53, 2.18, 1.07), 0.), (MD, 1.10, TS[1], (.30, 2.14, 1.10), 2.), (KD, 1.22, TS[2], (.41, 2.05, 1.03), 4.)):
        slurp(q, t, t0 + v, z, odk, C, .46, f)
    tah, dov = kk(t, (t0 + 2.06, 0.), (t0 + 2.20, .25, "o"), (t0 + 2.42, .34)), kk(t, (t0 + 2.42, 0.), (t0 + 2.62, 1., "i"))
    ot = kk(t, (t0 + 1.98, 0.), (t0 + 2.12, 1.))
    kde = KOC_A4.lerp(MISTA["jp"] + V((-.10, 0, .0)), tah) .lerp(C, dov)
    m = 1 - .97 * dov
    if dov < 1:
        arny(t, kde, 8 - 88 * ot, scale=max(.02, m), hl=(kk(t, (t0 + .10, 8.), (t0 + .30, -4.), (t0 + 1.25, -4.), (t0 + 1.45, 34.), (t0 + 1.98, 34.), (t0 + 2.12, 74.)), -4 * ot, 5 * sin(t, 1.3) * (1 - ot)), Privrene=.45 - .30 * ot, Zornice=.5 + .5 * ot, Usmev=-.05, Mnau=.75 * usta(t, "A"), usi=20 * ot, ocas=(14 * ot, 0),
             tlapky={"P.L": (.040, -.19 - .02 * tah, .0, 0), "P.R": (-.040, -.21 - .02 * tah, .0, 0)} if ot > .2 else None)
    sil = sum(math.exp(-5 * (t - z - .40)) for z in (*TS, t0 + 2.22) if t > z + .40)
    ro = .5 * w(t, t0 + 1.05) * sin(t, 60) + 7 * sum(math.exp(-7 * (t - z - .40)) * math.sin(38 * (t - z - .40)) for z in (*TS, t0 + 2.22) if t > z + .40)
    polozit("jp", T(*MISTA["jp"]) @ R4(6, 0, ro) @ T(0, 0, .012 * min(1, sil) * abs(math.sin(t * 30))))
    zatres(t, t0 + 1.05, MISTA["jp"] + V((0, 0, Z_STRED)))
    JISK.vir(t, C, .20, .42, 1.7, w(t, t0 + 1.05))
    if t > t0 + 2.62:                                          # sněžítko si krkne obláčkem sněhu
        PRACH.vybuch(t, t0 + 2.62, C + V((0, 0, .06)), (0, -.2, 1), .55, .7, KOMODA, .8)
    zar = kk(t, (t0 + .95, 0.), (t0 + 1.25, 1.))
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = C + V((-.05, -.28, .28)), (2.6 + 2.4 * min(1, sil)) * zar, srgb("#FFB08A")[:3]
    SV_OHEN.rotation_euler = (V((.25, 2.35, .85)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
    bl = kk(u, (0, 0.), (1.2, .25), (2.6, .55))
    kamera(*kam_(((.262, 1.28, 1.00), (.262, 2.35, .915), 52), ((.36, 1.36, .98), (.36, 2.35, .885), 46), bl)), svetla(1.5, 1.4)


# ============================================================================ dopad na chrámový dvůr
U_TORII = [(-5.35, -3.6), (-4.75, -2.7), (-5.75, -4.6), (-2.45, -2.8), (-1.95, -3.7), (-1.5, -4.7), (-5.1, -1.6), (-2.3, -1.5), (-6.4, -3.2), (-.9, -3.3), (-6.6, -5.4), (-.6, -5.6)]      # kdo stojí kolem brány


def b1(t):
    """Dopad do sněhu, táta zařve, celý dvůr udělá „pšššt!“ a z brány sjede sníh."""
    u, t0 = od("b1", t), Z["b1"][0]
    zar, sup = kk(t, (S(5) - .15, 0.), (S(5) + .45, 1., "o"), (T_PST - .02, 1.), (T_PST + .13, 0., "o")), T_LAVINA - .72
    P = kam_(((-3.6, -12.5, 1.25), (-3.6, -5.0, 2.35), 62), ((-3.6, -9.9, 1.35), (-3.6, -5.8, 1.55), 46), zar)
    jp(t, (), P[0], mista=U_TORII, poza=2 if t > T_PST else 0, na=(-3.6, -7.5), hop=T_PST)
    if t > sup:                                                # čepice sněhu sklouzne z brány
        v = t - sup
        SNIH_TORII.matrix_world = T(XT, YT - .55 * min(1, v / .3), -max(0, v - .12) ** 2 * 4.9) @ T(0, 0, 4.9) @ R4(-14 * min(1, v / .5), "X") @ T(0, 0, -4.9)
    zas = t > T_LAVINA
    jas = w(t, S(5) - .12, 99, .14)

    def pj(t):
        d = dopad_(J, -3.6, -6.20, 0, t, t0, .30, hlava=(0, kk(t, (S(5) - .1, -4.), (S(5) + .1, -14.), (T_PST, -14.), (T_PST + .12, 0.))))
        k_ = w(t, S(5) - .12, 99, .14)
        b, _ = prostor(-3.6, -6.20, 0)
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = smer(d[s], b(sg * .40, -.10, 1.98 + .05 * math.sin(t * 16) * (t < T_PST)), k_)
            d[s + "d"], d[s + "pole"] = smer((sg * .3, -.1, -1), (sg * .30, 0, 1), k_), (sg * .9, .2, -.3)
        d["pest"] = (6, 6)
        return {**d, **tvar(t, "J", 1. - 1.1 * w(t, T_PST), OboNahoru=.9, Udiv=max(1.8 * usta(t, "J"), .55 * w(t, T_PST + .05)), Mrk=0)}
    if not zas:
        zahraj(J, pj, t)
    else:
        snehulak(t, -3.6, -6.20, kk(t, (T_LAVINA, .55), (T_LAVINA + .12, 1.06, "o"), (T_LAVINA + .22, 1.)))
    ps = w(t, T_PST + .02, 99, .14)
    zahraj(M, lambda t: {**dopad_(M, -4.62, -6.75, 8 * ps, t, t0, .40, hlava=(26 * ps, 0)), **(dict(R=smer((-4.88, -6.72, .78), (-4.66, -7.02, 1.375), ps), Rd=(.10, .02, 1), Rp=(.3, 1, 0), Rpole=(-.4, .1, -1), pest=(20, 92)) if ps > .05 else {}), **tvar(t, None, .5 - .8 * ps, Udiv=.7 * w(t, t0 + .1, t0 + .8), OboNahoru=.9 - 1.2 * ps)}, t, ukaz="R" if ps > .3 else "")
    zahraj(K, lambda t: {**dopad_(K, -2.62, -6.95, -10, t, t0, .46, hlava=(-30 * ps, -8 * ps)), **(dict(L=smer((-2.50, -6.95, .5), (-2.60, -7.10, .895), ps), R=smer((-2.74, -6.95, .5), (-2.68, -7.10, .895), ps), Ld=(-.7, .1, .7), Rd=(.7, .1, .7), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(6, 6)) if ps > .05 else {}), **tvar(t, None, .8, Udiv=.7 * w(t, t0 + .1, t0 + .9), OboNahoru=1.)}, t)
    if u > .62:                                                # Arny přistane měkce jako poslední
        z = max(0, .84 - u) * 6
        arny(t, (-3.05, -8.0, .03 + z), 14, ("Sed", 60) if z == 0 else ("Jump", 14), hl=(kk(t, (T_PST, -10.), (T_PST + .2, 24.)), -4, 3 * sin(t, 1.5)), Privrene=.5, Usmev=.2), obojek()
    PRACH.vybuch(t, T_LAVINA if zas else t0 + .32, (-3.6, -6.2, 1.2 if zas else .06), (0, 0, .5), 3.4, 1.0, 0, 1.6)
    kamera((P[0][0], P[0][1], P[0][2] + otr(u, .32, .06) + otr(t, T_LAVINA, .05)), P[1], P[2]), svetla(1.9, 1.5)


def snehulak(t, x, y, m=1., mrkev=0., hl=(0, 0), **ob):
    """Táta zasypaný až po bradu."""
    hraj(J, {**stuj(J, x, y, 0, -.10, L=(.74, -.16, 1.16), R=(-.74, -.16, 1.16), Ld=(.8, -.1, .6), Rd=(-.8, -.1, .6), Lpole=(.5, .3, -.8), Rpole=(-.5, .3, -.8), pest=(4, 4), hlava=hl), **{**tvar(t, None, -.2, OboNahoru=.8, Udiv=.12), **ob}})
    dej("kupa", T(x, y, 0) @ Matrix.Diagonal((m, m, .985 * (2 - m), 1)))
    dej("cep_snehu", na_kost(J, "head", (0, .01, 1.850)))
    if mrkev:
        dej("mrkev", na_kost(J, "head", (0, -.165, 1.655), R4(-26, "Z") @ R4(-10, "X") @ Z4(1.35 * mrkev)))


def b2(t):
    """Marmodl šeptá, z táty je sněhulák a Kuba mu přidá mrkev."""
    u, t0 = od("b2", t), Z["b2"][0]
    P = kam_(((-3.50, -10.15, 1.36), (-3.46, -5, 1.78), 53), ((-3.48, -9.75, 1.40), (-3.44, -5, 1.74), 49), kk(u, (0, 0.), (3.2, 1.)))
    jp(t, (), P[0], mista=[(-5.6, -1.9), (-5.0, -.9), (-2.2, -.7), (-1.7, -1.6), (-6.6, -.4), (-2.6, .3)], poza=1)
    SNIH_TORII.hide_render = True
    tm = t0 + 1.62                                             # mrkev!
    po_ = w(t, tm)
    snehulak(t, -2.98, -6.55, 1., 1. if t > tm else 0., (kk(u, (0, 14.), (.8, 24.), (1.3, 20.), (1.5, -14.), (2.0, -4.)), 4 + 2 * sin(t, 1.3)), Soustredeni=1.0 * kk(t, (tm + .10, 0.), (tm + .35, 1.), (tm + 1.0, 1.), (tm + 1.15, 0.)), Mrk=max(mrkani(t, .6), puls(t, tm + 1.05, .05, .05, .06)), Usmev=-.35)
    g = kk(u, (.95, 0.), (1.25, 1.), (2.45, 1.), (2.8, 0.))
    zahraj(M, lambda t: {**stuj(M, -3.88, -7.55, 10 - 6 * g, bend=5, L=smer((.24, -.02, .84), (.40, -.24, 1.16 + .02 * sin(t, 4)), g), Ld=smer((.1, -.1, -1), (.75, -.55, .30), g), Lp=smer((-1, 0, 0), (0, -.2, 1), g), Lpole=(.6, .4, -.8), R=(-.030, -.250, 1.545 - .175), Rd=(.12, .02, 1), Rp=(.3, 1, 0), Rpole=(-.35, .1, -1), pest=(8, 92), hlava=(6 + 5 * sin(t, 1.8), 2), tilt=5 * sin(t, 2.1)),
                                                **({} if u < .95 else dict(R=smer((-3.91, -7.80, 1.37), (-4.13, -7.62, .98), kk(u, (.95, 0.), (1.25, 1.))))), **tvar(t, "M", .55, OboNahoru=.5)}, t, ukaz="R" if u < 1.05 else "")
    z = .52 * max(0, 1 - ((t - tm) / .24) ** 2)                # Kuba vyskočí a zapíchne mrkev
    kx = kk(u, (.55, -1.95), (1.30, -2.94, "o"), (2.05, -2.94), (2.5, -3.02))
    na = kk(t, (t0 + 1.0, 0.), (tm - .10, 1.), (tm + .06, 1.), (tm + .30, 0.))
    if u > .5:
        zahraj(K, lambda t: {**stuj(K, kx, -7.22, 176 - 172 * kk(t, (tm + .22, 0.), (tm + .52, 1.)) - 86 * (1 - w(t, t0 + .5, t0 + 1.25)), z, L=(.10, -.17, .70), R=smer((-.13, -.22, .78), (-.06, -.30, 1.16), na), Rd=smer((.1, -.8, .5), (-.1, -.7, .75), na), hlava=(-10, -26 * na), pest=(20, 46), bend=6 * abs(math.sin(t * 13)) * w(t, tm + .35)), **tvar(t, None, 1., Udiv=.6 * w(t, tm + .3) * abs(math.sin(t * 13)), OboNahoru=.8)}, t)
        if t < tm:
            dej("mrkev", T(*prsty(K, "R", .05)) @ R4(150, 20))
    arny(t, (-3.42, -8.35, .03), 12, hl=(14, -6, 4 * sin(t, 1.2)), Privrene=.6, Usmev=.4), obojek()
    kamera(*P), svetla(1.9, 1.5)


# ============================================================================ velký úklid
LAMPA_V = V((XD0 + 5.0, YV - .42, 2.36))                       # lampion nad verandou


def b3(t):
    """Doma, ve škole i v práci: tři rychlé obrázky."""
    u = od("b3", t)
    ta, tb = slovo(7, 4) - .06, slovo(7, 6) - .06
    if t < ta:                                                 # doma: Marmodl s prachovkou, táta utírá prach kocourem
        P = ((7.16 + .10 * u, -.95, 1.50), (7.16 + .10 * u, 3.2, 1.78), 47)
        jp(t, ("dav",), P[0])
        s = math.sin(t * 15)
        zahraj(M, lambda t: {**stuj(M, 7.70, 2.72, -14, ZP, L=(.22, -.10, 1.02), Ld=(-.6, -.6, .2), R=(-.20 + .04 * math.sin(t * 15), -.38, 1.50 + .05 * math.sin(t * 15)), Rd=(-.05, -.75, .75), Rp=(1, 0, 0), Rpole=(-.9, .2, -.5), pest=(30, 52), hlava=(-10, -10), tilt=5 * math.sin(t * 7.5), side=4 * math.sin(t * 7.5)), **tvar(t, "M", .9, OboNahoru=.5)}, t)
        dej("hataki", T(*ruka(M, "R")) @ R4(18, 24 + 20 * s) @ Z4(1.15))
        X = V((6.93 + .07 * math.sin(t * 11), 2.36, 1.90 + .03 * math.sin(t * 22)))      # kocour v tátových rukou: ocasem smýčí lampion
        def pj(t):
            d = stuj(J, 6.62, 2.86, 16, ZP, pest=(40, 40), hlava=(14, -10), side=3 * math.sin(t * 11), Lpole=(.9, .2, -.5), Rpole=(-.9, .2, -.5))
            d["L"], d["R"], d["Ld"], d["Rd"], d["Lp"], d["Rp"] = tuple(X + V((.06, .10, -.02))), tuple(X + V((-.10, .09, -.02))), (-.3, -.9, .1), (.3, -.9, .1), (-.2, 0, 1), (.2, 0, 1)
            return {**d, **tvar(t, None, .9, OboNahoru=.6)}
        zahraj(J, pj, t)
        arny(t, X + V((0, -.02, -.20)), -78, ("Idle", 1), roll=6 * math.sin(t * 11), hl=(64, 4, 0), Privrene=.65, Usmev=-.25, ocas=(20, 0), mavni=(26, t * 15), tlapky={"P.L": (.05, -.16, -.03), "P.R": (-.05, -.16, -.03), "Z.L": (.05, .12, -.03), "Z.R": (-.05, .12, -.03)}), obojek()
        PRACH.vybuch(t, Z["b3"][0] - .5, tuple(LAMPA_V + V((0, 0, .1))), (0, -.2, .1), 1.5, 1.4, ZP, .9)
        kamera(*P), svetla(1.7, 1.4)
    elif t < tb:                                               # ve škole: děti v řadě na startu
        v = t - ta
        P = ((6.75 + .10 * v, 3.12, ZP + .62), (4.2, 3.12, ZP + .40), 58)
        jp(t, ("dav",), P[0])
        for i, (q, y) in enumerate(((K2, 3.58), (K, 3.13), (K3, 2.69))):
            zahraj(q, lambda t, q=q, i=i, y=y: {**ctyri(q, 4.62 - .22 * abs(i - 1), y, 90, t, bezi=.25, f=i * 1.9, utira=1.), **tvar(t, None, .9, OboNahoru=.7)}, t)
            hadr(i, q, 90)
        dej("vedro", T(5.05, 3.62, ZP))
        kamera(*P), svetla(1.7, 1.4)
    else:                                                      # v práci: mnich mete chrámový dvůr
        v = t - tb
        P = ((-3.35, -3.1 + .15 * v, 1.25), (-4.55, 2.2, 1.95), 56)
        jp(t, (), P[0], mista=[(-6.4, .7), (-6.0, -.2), (-2.3, .9)], poza=1)
        s = math.sin(t * 9)
        zahraj(MN, lambda t: {**stuj(MN, -4.35, -.35, -14 + 10 * s, bend=16, twist=12 * s, L=(.02 + .10 * s, -.42, .86), R=(-.10 + .06 * s, -.34, 1.18), Ld=(-.6, -.6, -.3), Rd=(.6, -.6, -.3), Lp=(-.2, .5, .6), Rp=(.2, .4, .8), pest=(54, 54), hlava=(0, 10), Lpole=(.9, .2, -.5), Rpole=(-.9, .2, -.5)), **tvar(t, None, .7)}, t)
        a, b = ruka(MN, "L"), ruka(MN, "R")
        e = (b - a).normalized()
        dej("koste", T(*(a - e * (a.z - .03) / max(.3, e.z))) @ e.to_track_quat("Z", "Y").to_matrix().to_4x4())
        PRACH.vybuch(t, tb - .15 + .70 * math.floor((v + .15) / .70), (-4.45, -.95, .06), (s, -.6, .7), 2.2, .7, 0, 2.2)
        dej("vedro", T(-3.55, -.75, .02))
        kamera(*P), svetla(1.8, 1.5)


SMYK = lambda t: kk(t, (S(8) + .72, 3.55), (S(8) + 1.15, 4.7, "i"), (T_NARAZ - .45, 9.7, "l"), (T_NARAZ, 12.05, "l"), (T_NARAZ + .5, 15.4, "o"))      # kde na verandě je táta


def jede(t, x, y=3.16, brzdi=0., zed=0.):
    """Táta na hadru jako na surfu; zed = rozhodí ruce i nohy."""
    a = t * 13
    s = {**stuj(J, x, y, 90, ZP + .012, L=smer((.44, -.10 + .20 * math.cos(a), 1.50 + .22 * math.sin(a)), (.50, -.06, 1.74), zed), R=smer((-.44, -.10 + .20 * math.cos(a + 2), 1.50 + .22 * math.sin(a + 2)), (-.50, -.06, 1.74), zed), Ld=(.7, -.1, .6), Rd=(-.7, -.1, .6), Lpole=(.4, .5, -.8), Rpole=(-.4, .5, -.8), pest=(4, 4), pitch=-10 * brzdi, bend=8 - 14 * brzdi, side=6 * math.sin(a * .7) * (1 - zed), hlava=(4 * math.sin(a * .8), -4), boky=(0, .10 * brzdi, -.10 * (1 - zed)))}
    b, _ = prostor(x, y, 90, ZP)
    n = zed
    s["fL"], s["fR"] = (*b(.12 + .22 * n, -.16 - .06 * brzdi, .12 + .10 * n), 100, -8 * brzdi), (*b(-.12 - .22 * n, .14 - .20 * n, .12 + .10 * n), 80, 6 * brzdi)
    return s


def jezdec(t, **kw):
    """Arny jede na tátově rameni a drží se čelenky."""
    a = t * 13
    p = na_kost(J, "chest", (-.185, .015, 1.500)).to_translation()
    arny(t, p + V((0, 0, .018 * abs(math.sin(a)))), 90, ("Sed", 60), pitch=-12, usi=10, hl=(0, -4, 5 * math.sin(a)), Zornice=.8, **{**dict(Usmev=.8, tlapky={"P.L": (.13, -.10, .30, -40)}), **kw}), obojek()


def b4(t):
    """Závod na verandě: táta nemá brzdy a projede papírovou stěnou."""
    t0, start = Z["b4"][0], S(8) + .60
    xk = lambda t, z=0.: kk(t, (start - .02, 4.55 - z), (start + .55, 6.1 - z, "i"), (T_NARAZ - .35, 11.1 - z, "l"), (T_NARAZ - .10, 11.55 - z, "o"))
    if t < start + .28:                                        # na startu
        P = ((6.75, 3.02, ZP + .70), (4.1, 3.12, ZP + .60), 58)
        jp(t, ("dav",), P[0])
        kr = w(t, S(8) - .05, start - .1)
        zahraj(K, lambda t: {**ctyri(K, xk(t), 2.72, 90, t, bezi=w(t, start - .1), f=0, utira=.5, hlava=(18 * kr, -56)), **tvar(t, "K", 1., OboNahoru=.9, Soustredeni=.0)}, t), hadr(0, K, 90)
        zahraj(J, lambda t: {**ctyri(J, SMYK(t) - .12, 3.42, 90, t, bezi=.3, f=1, hlava=(-14 * kr, -50)), **tvar(t, None, .7, OboNahoru=.3)}, t), hadr(1, J, 90)
        X = na_kost(J, "chest", (0, .165, 1.180))
        arny(t, X.to_translation() + V((-.10, 0, .02)), 90, ("Sed", 60), hl=(-20 * kr, 4, 4 * sin(t, 3)), Usmev=.7, Privrene=.3, Zornice=.8), obojek()
        zahraj(K3, lambda t: {**ctyri(K3, xk(t, 1.2), 3.05, 90, t, bezi=.4, f=2.), **tvar(t, None, .9)}, t), hadr(2, K3, 90)
        kamera(*P), svetla(1.8, 1.4)
    elif t < T_NARAZ - .36:                                    # jízda: kamera couvá před nimi
        x = SMYK(t)
        P = ((x + 2.05, 2.98 + .05 * sin(t, 23), ZP + 1.08 + .025 * sin(t, 31)), (x - .6, 3.05, ZP + .98), 60, 4 * sin(t, 5.))
        jp(t, ("dav",), P[0])
        O["Jp_dum"].data.energy = 60
        br = w(t, S(9) + .1)
        zahraj(J, lambda t: {**jede(t, SMYK(t), 3.30, br), **tvar(t, "J", .2, OboNahoru=1.1, Udiv=max(.7, 1.8 * usta(t, "J")))}, t), dej("hadr1", T(x, 3.30, ZP + .004) @ R4(90) @ Z4(1.35))
        jezdec(t)
        zahraj(K, lambda t: {**ctyri(K, SMYK(t) + .34 + .10 * sin(t, 4), 2.66, 90, t, f=0, tempo=21, hlava=(24, -50)), **tvar(t, None, 1., Udiv=.6, OboNahoru=.8)}, t), hadr(0, K, 90)
        zahraj(K3, lambda t: {**ctyri(K3, SMYK(t) - .95, 2.60, 90, t, f=2., tempo=21), **tvar(t, None, .9)}, t), hadr(2, K3, 90)
        kamera(*P), svetla(1.9, 1.5)
    else:                                                      # náraz: zůstane díra ve tvaru táty
        P = ((8.35 + .35 * (t - T_NARAZ), 3.42, ZP + 1.12), (12.2, 3.12, ZP + 1.06), 56)
        dira = t >= T_NARAZ
        jp(t, ("dav",), P[0], dira=dira)
        zahraj(J, lambda t: {**jede(t, SMYK(t), 3.15, 0., 1. if dira else w(t, T_NARAZ - .22, 99, .16)), "roll": 0, **tvar(t, "J", .2, Udiv=1.4, OboNahoru=1.)}, t, T(0, 0, -max(0, t - T_NARAZ) ** 2 * 3.5))
        if t < T_NARAZ - .12:
            jezdec(t)
        else:                                                  # kocour seskočí a prorazí si vlastní dírku
            v = kk(t, (T_NARAZ - .12, 0.), (T_NARAZ + .20, 1., "l"))
            arny(t, V((11.3 + 1.5 * v, 2.86 - .14 * v, ZP + .80 + .35 * v - .40 * v * v)), 90, ("Jump", 14), usi=16, Usmev=.6, Zornice=.8), obojek()
        zahraj(K, lambda t: {**ctyri(K, xk(t) - .5, 3.62, 90, t, f=0, bezi=w(t, 0, T_NARAZ - .15), hlava=(0, -58)), **tvar(t, None, .3, Udiv=1.1 * w(t, T_NARAZ), OboNahoru=1.)}, t), hadr(0, K, 90)
        if dira:
            PAPIR.vybuch(t, T_NARAZ, (12.15, 3.15, ZP + 1.1), (-.25, 0, .25), 3.6, 1.0, ZP, 1.7)
        kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_NARAZ, .07)), P[1], P[2]), svetla(1.8, 1.4)


def b5(t):
    """Díra ve tvaru táty: vyrovnat dluhy i hádky."""
    u, t0 = od("b5", t), Z["b5"][0]
    P = kam_(((9.02, 3.02, ZP + 1.24), (12.2, 3.04, ZP + 1.12), 53), ((9.34, 2.93, ZP + 1.24), (12.2, 2.95, ZP + 1.14), 51), kk(t, (S(11) - .5, 0.), (S(11) + .1, 1.)))
    jp(t, ("dav",), P[0], dira=True)
    PAPIR.vybuch(t, T_NARAZ, (12.15, 3.15, ZP + 1.1), (-.25, 0, .25), 3.6, 1.0, ZP, 1.7)
    vyl = kk(u, (.10, 0.), (.45, 1., "o"))                     # hlava se vynoří z díry
    dl = w(t, S(11) - .1)
    zahraj(J, lambda t: {**stuj(J, 12.66 - .22 * vyl, 3.12, -90, ZP - .22 - .34 * (1 - vyl), bend=22 * vyl, L=(.30, -.24, 1.12), R=(-.30, -.24, 1.12), Ld=(0, -.8, .3), Rd=(0, -.8, .3), pest=(30, 30), hlava=(kk(t, (S(10), 0.), (S(10) + .4, 26.), (S(11) - .2, 26.), (S(11) + .1, -24.), (E(11), -20.)), -12), tilt=7 * sin(t, 1.8)), **tvar(t, None, .1 + .3 * dl, OboNahoru=1.0, Mrk=max(mrkani(t, 1.4), puls(t, t0 + .6, .06, .05, .06)), Udiv=.15)}, t)
    dej("limec_papir", na_kost(J, "neck", (0, -.015, 1.500), Z4(1.05))), dej("cep_snehu", na_kost(J, "head", (0, .01, 1.850)) @ Z4(.92))
    g, h = w(t, S(10) + .05, S(10) + 1.2), w(t, slovo(10, 5) - .1, E(10) + .1)
    zahraj(M, lambda t: {**stuj(M, 11.25, 3.50, -60 + 14 * h, ZP, L=smer((.20, -.18, .88), (.36, -.16, 1.04), g), Ld=smer((-.5, -.6, .3), (.95, -.1, .2), g), Lp=(0, -.3, 1), Lpole=(.6, .4, -.8), R=smer((-.17, -.22, .98), (-.24, -.30, 1.38 + .03 * sin(t, 6)), h), Rd=smer((.6, -.6, .3), (0, -.2, 1), h), Rp=smer((.3, .3, .8), (0, -1, 0), h), Rpole=(-.8, .3, -.6), pest=(8, 12), hlava=(-20 * g * (1 - h), 0), tilt=4 * sin(t, 2.2)), **tvar(t, "M", .8, OboNahoru=.5)}, t)
    if t > S(11) - .55:
        pk = kk(t, (S(11) - .55, 0.), (S(11) - .15, 1., "o"))
        zahraj(K, lambda t: {**stuj(K, 11.36 - .5 * (1 - pk), 2.50, -140 + 36 * w(t, E(11) + .1), ZP, L=(.08, -.15, .72), R=(-.10, -.34, 1.04 + .012 * sin(t, 10)), Rd=(0, -.95, .25), Rp=(0, .1, 1), Rpole=(-.8, .3, -.6), pest=(30, 4), hlava=(kk(t, (E(11), 0.), (E(11) + .25, -8.)), -22 + 14 * w(t, E(11) + .1)), bend=3), **tvar(t, "K", .8, OboNahoru=.7)}, t)
    if t > E(11) - .05:                                        # a z kočičí dírky se natáhne ještě tlapka
        n = kk(t, (E(11) - .05, 0.), (E(11) + .30, 1., "o"))
        arny(t, V((12.46 - .10 * n, 2.70, ZP + .72)), -90, ("Sed", 60), hl=(0, 0, 6 * sin(t, 2)), Privrene=.35, Usmev=.6, tlapky={"P.L": (.03, -.20 - .13 * n, .20, -70)}), obojek()
    kamera(*P), svetla(1.8, 1.4)


# ============================================================================ nekonečná nudle
SEDI = {M: 6.64, J: 7.20, K: 7.78}                              # kdo kde klečí u topného stolku
MISKA = {q: V((x, 5.93, ZP + .4655)) for q, x in SEDI.items()}
NUDLE_B = [(7.98, 5.30, 1.38), (7.94, 4.20, 1.52), (7.40, 2.60, 1.64), (6.30, .70, 1.74), (4.80, -1.10, 1.84), (3.05, -2.80, 1.98), (2.02, -3.86, 2.08)]
KOC_B, USTA_B = V((1.62, -4.24, 1.765)), V((1.72, -4.14, 2.09))  # Arny na zábradlí můstku a jeho konec nudle
S_TAG = (.27, .41, .55, .68, .80)                               # kde na nudli visí starosti
KUBA_P = V((7.78, 6.30, 1.24))


def u_stolu(q, t, zved=0., **kw):
    """Klečí u topného stolku, nohy schované pod dekou; zved = 1 už stojí."""
    v, x = RODINA[q.druh][0] / .942, SEDI[q]
    return stuj(q, x, 6.50, 0, ZP, **{**dict(boky=(0, .02, -.56 * v * (1 - zved)), kolena=(0, -1, 0), bend=5 + .6 * math.sin(t * 2 + x), L=(.20 * v, -.42 * v, .51), R=(-.20 * v, -.42 * v, .51), Ld=(-.4, -.9, -.1), Rd=(.4, -.9, -.1), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.9, .2, -.5), Rpole=(-.9, .2, -.5), pest=(16, 16)), **kw})


def prostri(t, bez=()):
    """Topný stolek s miskami, mandarinkami a čajem."""
    dej("kotacu", T(7.2, 5.55, ZP))
    for i, (q, c) in enumerate(MISKA.items()):
        dej("soba" + q.druh, T(*c) @ R4(40 * i))
        if q not in bez:
            para(t, c + V((0, 0, .13)), 4 * i, 4)
    dej("sobaA", T(7.02, 5.22, ZP + .4655) @ R4(100)), dej("kosik", T(7.42, 5.30, ZP + .4655)), dej("konvice", T(6.76, 5.36, ZP + .4655) @ R4(200))


def hulky(q, sk=58, d=.02):
    """Hůlky v pravé ruce; vrací místo, kde drží nudli."""
    X = T(*prsty(q, "R", d)) @ R4(sk, "X")
    dej("hulky" + q.druh, X)
    return X @ V((0, -.155, 0))


def cesta(od_=KUBA_P, do=1., t=0., vl=.014):
    """Nudle od Kubovy pusy zahradou až k Arnymu; do = kam až sahá."""
    P = krivka([od_, *NUDLE_B, USTA_B], 300)
    n = max(3, int(300 * do))
    return [p + V((0, 0, vl * math.sin(i * .42 + t * 24) * min(1, i / 12, (300 - i) / 12))) for i, p in enumerate(P[:n])]


_C = cesta(vl=0)
_S = np.cumsum([0] + [(b - a).length for a, b in zip(_C, _C[1:])])
DEL_N = float(_S[-1])


def na_ceste(s):
    """Místo a směr na nudli ve vzdálenosti s od Kuby."""
    f = lambda s: V([float(np.interp(s, _S, [p[i] for p in _C])) for i in range(3)])
    s = min(DEL_N, max(0, s))
    return f(s), (f(min(DEL_N, s + .15)) - f(max(0, s - .15))).normalized()


def starosti(t, t0=1e9, otoc=0, vel=1.):
    """Papírky na nudli; od času t0 odlétají k nebi."""
    for i, f in enumerate(S_TAG):
        p, d = na_ceste(f * DEL_N)
        u = max(0, t - t0 - .05 * (4 - i))
        yaw = math.degrees(math.atan2(-d.x, d.y))
        dej(f"starost{i}", T(*(p + V((.35 * u * math.sin(i * 2.1), .3 * u, 1.3 * u + 1.7 * u * u)) + (V(((-1.5, 1.3, -.5, .9, -.1)[i], (1.1, -.9, .4, -.6, .1)[i], (.9, .2, 1.3, .2, .9)[i])) * min(1, .25 + 2 * u) if otoc else V((0, 0, 0))))) @ R4(yaw + otoc + 14 * u * (-1) ** i) @ R4(6 * math.sin(t * 5 + i * 1.7) + 34 * u * (-1) ** i, "Y") @ Z4(vel * (2.5 - .30 * i if otoc else 1)), u < 1.5)


def c1(t):
    """Marmodl zvedá nudli, která nemá konce."""
    u = od("c1", t)
    P = kam_(((7.2, 1.5, 1.50), (7.2, 5.6, 1.45), 50), ((7.02, 3.62, 1.66), (6.96, 6.3, 1.78), 53), kk(u, (0, 0.), (1.5, 1., "o")))
    jp(t, ("dav",), P[0], otevreno=True), prostri(t)
    zv, h = kk(u, (.30, 0.), (1.40, 1., "o")), kk(u, (0, .74), (.30, .80), (1.60, 1.90, "o"))
    zahraj(M, lambda t: {**u_stolu(M, t, zv, R=(-.02, -.34, h), Rd=(.1, -.85, -.35), Rp=(.8, -.1, -.5), Rpole=(-.9, .1, -.4), L=smer((.20, -.42, .51), (.26, -.30, 1.16), zv), Ld=smer((-.4, -.9, -.1), (.6, -.6, .5), zv), Lp=smer((0, 0, -1), (0, -.2, 1), zv), pest=(12, 60), hlava=(kk(u, (1.5, 0.), (1.9, 8.)), -30 * zv + 26 * w(t, S(12) + 1.5))), **tvar(t, "M", .9, OboNahoru=.7)}, t)
    sp = hulky(M, 40)
    c = MISKA[M] + V((0, 0, .088))
    NUDLE.set(krivka([c + V((.05, .02, 0)), c + V((-.02, .04, .006)), c.lerp(sp, .30) + V((.020 * sin(t, 6), 0, 0)), c.lerp(sp, .70) + V((-.018 * sin(t, 6), 0, 0)), sp + V((0, 0, .006)), sp + V((.006, -.022, -.05)), sp + V((.014, -.024, -.19))], 160), .0085)
    zahraj(J, lambda t: {**u_stolu(J, t, 0, R=(-.05, -.33, .93), Rd=(.3, -.7, .4), Rp=(.7, .2, -.5), pest=(12, 58), hlava=(-20 * zv, -26 * zv), bend=8), **tvar(t, None, -.1, Udiv=.40, OboNahoru=1. * zv, tvare=.7)}, t)
    b, m = usta_bod(J, .012), MISKA[J] + V((0, 0, .09))
    NUDLE2.set(krivka([b, b + V((0, -.03, -.03)), b.lerp(m, .55) + V((.012 * sin(t, 7), -.02, 0)), m], 40), [.010, .011, .011, .010]), hulky(J, 20)
    zahraj(K, lambda t: {**u_stolu(K, t, 0, hlava=(34 * zv, -20 * zv)), **tvar(t, None, .9, Udiv=.7 * zv, OboNahoru=1.)}, t)
    kamera(*P), svetla(1.6, 1.3)


def saje(t, vic=0.):
    """Kuba nasává nudli, tváře má plné."""
    hraj(K, {**u_stolu(K, t, 0, hlava=(4 * sin(t, 6), -4 + 3 * sin(t, 24)), tilt=5 * sin(t, 3), side=3 * sin(t, 8), L=(.16, -.27, .53), R=(-.16, -.27, .53), pest=(70, 70)), **tvar(t, "K", .2, Udiv=max(.42, 1.5 * usta(t, "K")), OboNahoru=1.1, tvare=1.0 + .35 * sin(t, 22) + vic)})


def c2(t):
    """Ta moje nekončí!"""
    u = od("c2", t)
    P = kam_(((7.44, 4.92, 1.42), (7.72, 6.5, 1.30), 46), ((7.50, 5.06, 1.40), (7.76, 6.5, 1.29), 44), kk(u, (0, 0.), (1.4, 1.)))
    jp(t, ("dav",), P[0], otevreno=True), prostri(t, (K,)), saje(t)
    NUDLE.set(cesta(usta_bod(K, .02), 1, t), .0095)
    zahraj(J, lambda t: {**u_stolu(J, t, 0, hlava=(30, -4), side=-4, bend=9), **tvar(t, None, .2, Udiv=.35, OboNahoru=1., tvare=.5)}, t)
    kamera(*P), svetla(1.6, 1.3)


def arny_b(t, chramst=0., **kw):
    """Arny na zábradlí můstku drží druhý konec nudle."""
    arny(t, KOC_B, 136, **{**dict(hl=(0, 0, 5 * sin(t, 1.6)), Privrene=.45, Zornice=.6, Usmev=.1, Mnau=max(.8 * usta(t, "A"), .22) * (1 - chramst)), **kw}), obojek()


def c3(t):
    """Kamera letí podél nudle zahradou až k Arnymu."""
    u = od("c3", t)
    dol = S(14) - .05 - Z["c3"][0]
    s, v = kk(u, (0, .85), (dol, DEL_N - 1.45)), kk(u, (dol - .75, 0.), (dol + .05, 1.))
    p, d = na_ceste(s)
    c, _ = na_ceste(s + 2.4)
    poz = p + V((0, 0, .25 - .05 * v)) + d.cross(V((0, 0, 1))) * (.10 + .20 * v)
    poz = poz.lerp(KOC_B + V((0, 0, .22)), .24 * kk(u, (dol, 0.), (T_KOUS - Z["c3"][0], 1., "l")))      # dál se ke kocourovi přibližuje
    P = (tuple(poz), tuple((c + V((0, 0, -.17))).lerp(KOC_B + V((.03, .03, .26)), v)), 64 - 18 * v - 3 * kk(u, (dol, 0.), (dol + 1.2, 1.)), 5 * sin(u, 2.4) * (1 - v))
    jp(t, ("dav",), P[0], otevreno=True)
    O["Jp_dum"].data.energy = 150                              # ať lampiony nespálí papírky
    if t < T_KOUS:
        NUDLE.set(cesta(KUBA_P, 1, t), .0095)
    starosti(t, T_KOUS)
    ch = w(t, T_KOUS - .03, 99, .05)
    pr = kk(t, (S(15) + .05, 0.), (S(15) + .25, 1.))           # slyší povel
    arny_b(t, ch, Privrene=.45 - .3 * pr + .45 * ch, Zornice=.6 + .4 * pr, usi=14 * pr * (1 - ch), hl=(0, -4 * pr + 8 * ch, 5 * sin(t, 1.6) * (1 - pr)), Usmev=.1 + .7 * ch, **({"Mnau": .95} if T_KOUS - .22 < t < T_KOUS - .03 else {}))
    JISK.vybuch(t, T_KOUS, tuple(USTA_B + V((.10, .10, 0))), (.6, .7, .3), 1.3, .5, 0, 1.5)
    kamera(*P), svetla(1.8, 1.5)


def c4(t):
    """Překousnout i se starostmi: nudle se vymrští zpátky a plácne tátu."""
    ta, tb = T_KOUS + .28, T_PLESK - .14
    if t < ta:
        return c3(t)
    if t < tb:                                                 # starosti odlétají, nudle sviští domů
        u = t - ta
        P = ((1.02 - .10 * u, -6.55, 2.42 + .10 * u), (5.7, .5, 3.35 + .5 * u), 62)
        jp(t, ("dav",), P[0], otevreno=True), starosti(t, T_KOUS + .10, 180)
        NUDLE.set(cesta(KUBA_P, max(.05, 1 - ((t - T_KOUS) / (T_PLESK - T_KOUS)) ** 1.6), t, .07), .0105)
        arny_b(t, 1., hl=(-10, -14 * w(t, ta), 0), Privrene=.3)
        JISK.vybuch(t, T_KOUS + .25, (4.6, -1.2, 2.2), (0, 0, 1), 3.4, 1.1, 0, 1.2)
        kamera(*P), svetla(1.9, 1.5)
        return
    v = t - T_PLESK                                            # plesk!
    P = kam_(((7.38, 3.85, 1.58), (7.40, 6.4, 1.52), 46), ((7.38, 4.10, 1.56), (7.42, 6.4, 1.52), 44), kk(v, (0, 0.), (.8, 1.)))
    jp(t, ("dav",), P[0], otevreno=True), prostri(t, (J, K)), saje(t, .1)
    ra, tah = math.exp(-6 * max(0, v)) * (v >= 0), kk(v, (.30, 0.), (.80, 1., "i"))      # Kuba saje dál a přitahuje tátu k sobě
    zahraj(J, lambda t: {**u_stolu(J, t, 0, hlava=(-34 * ra + 30 * tah, -14 * ra), tilt=-10 * ra * math.sin(v * 30), side=-9 * tah, bend=6 - 10 * ra), **tvar(t, None, .7 * (v < 0) - .5 * (v >= 0), Udiv=.5 * ra, OboNahoru=1., Mrk=max(mrkani(t, .3), w(v, -.02, .22, .03, .06), puls(v, .52, .05, .05, .06)))}, t)
    zahraj(M, lambda t: {**u_stolu(M, t, 0, hlava=(30, 0), R=(-.10, -.28, .92), Rd=(.5, -.2, .8), Rp=(0, 1, 0), pest=(16, 30)), **tvar(t, "M", .9, Udiv=max(1.5 * usta(t, "M"), .8 * w(v, 0)), OboNahoru=.9)}, t)
    kb, ko = usta_bod(K, .02), usta_bod(J, -.012) + V((0, 0, .030))
    if v < 0:                                                  # konec nudle letí dveřmi
        e = V((7.9, 4.3, 1.75)).lerp(ko, min(1, 1 + v / .14))
        NUDLE.set(krivka([kb, kb + V((.12, -.30, .10)), e.lerp(kb, .5) + V((.10, -.25, .22)), e], 90), .0105)
    else:                                                      # a zůstane mu jako knír
        H = lambda x, z, y=0.: na_kost(J, "head", (x, -.168 + y, 1.640 + z)).to_translation()
        NUDLE2.set(krivka([H(-.155, .050, .05), H(-.175, .015, .04), H(-.135, -.022, .02), H(-.060, .002), H(0, -.008), H(.060, .002), H(.135, -.022, .02), H(.165, .0, .04)], 60), .0125)
        a = H(.165, 0, .04)
        NUDLE.set(krivka([kb, kb.lerp(a, .33) + V((0, -.05, -.10 * (1 - tah))), kb.lerp(a, .66) + V((0, -.04, -.10 * (1 - tah))), a], 60), .0105)
    kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_PLESK, .035)), P[1], P[2]), svetla(1.6, 1.3)


# ============================================================================ sto osm úderů
FAM = {M: (-4.60, -2.92), J: (-4.0, -3.05), K: (-3.46, -2.86)}     # rodina na cestě mezi bránou a zvonem, kouká ke zvonu
KDE_A = V((-4.0, -2.15, .02))                                   # Arny před nimi
LIDE_E = [(-6.7, -3.6), (-7.3, -2.5), (-6.9, -4.9), (-.8, -4.5), (-.3, -3.0), (-1.9, -6.8), (-5.3, -6.9), (-3.0, -7.4), (-4.4, -7.6), (-.4, -5.9)]
vec("boule", Obj("boule").ball((0, 0, 0), (.145, .115, .135), next(m for m in J.body.data.materials if m and m.name.startswith("svetr_")), 2), 0, .003)
g_ = Obj("lizatko").cyl((0, 0, -.16), (0, 0, 0), .0065, .0065, BIL_, 6)      # Kubovo lízátko
for i_ in range(10):
    a_, b_ = 2 * math.pi * i_ / 10, 2 * math.pi * (i_ + 1) / 10
    for s_ in (-1, 1):
        g_.poly([(0, s_ * .020, .075), (.075 * math.cos(a_), s_ * .012, .075 + .075 * math.sin(a_)), (.075 * math.cos(b_), s_ * .012, .075 + .075 * math.sin(b_))][::s_], (CRV2, BIL_)[i_ % 2])
    g_.poly([(.075 * math.cos(a_), -.012, .075 + .075 * math.sin(a_)), (.075 * math.cos(b_), -.012, .075 + .075 * math.sin(b_)), (.075 * math.cos(b_), .012, .075 + .075 * math.sin(b_)), (.075 * math.cos(a_), .012, .075 + .075 * math.sin(a_))], (CRV2, BIL_)[i_ % 2])
vec("lizatko", g_, 0, .0025)


def rany(t):
    """Vlna od posledního úderu a záchvěv, když doběhne k rodině."""
    uz = [z for z in UDER if z <= t]
    if not uz:
        return 0.
    z = uz[-1] + (.36 * int((t - uz[-1]) / .36) if uz[-1] == UDER[-1] and t < GEJZIR[1] else 0)
    vlna(t, z)
    v = t - z - .30
    return math.exp(-5 * v) * math.sin(46 * v) if v > 0 else 0.


def na_dvore(q, t, sp=0., yaw=0, **kw):
    """Stojí na dvoře čelem ke zvonu; sp = sepjaté ruce."""
    v = RODINA[q.druh][0] / .942
    d = dict(L=smer((.25 * v, -.03, .82 * v), (.028, -.24 * v, 1.17 * v), sp), R=smer((-.25 * v, -.03, .82 * v), (-.028, -.24 * v, 1.17 * v), sp), Ld=smer((0, -.1, -1), (-.05, -.25, 1), sp), Rd=smer((0, -.1, -1), (.05, -.25, 1), sp), Lp=(-1, 0, 0), Rp=(1, 0, 0), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6), pest=(6, 6))
    return stuj(q, *FAM[q], 180 + yaw, **{**d, **kw})


def mnich(t, X, prst=0.):
    """Mnich na schůdku tahá za provaz klády; prst = drží prst nahoře (ještě ne!)."""
    p = [X @ V((0, -1.55, z)) for z in (-.52, -.76)]
    s = (X @ V((0, 0, 0))).y - (YZ - R_ZV - .02)
    def f(t):
        d = stuj(MN, XZ + .40, 1.28 + .25 * s, -146, .20, pitch=8 * (s + .62), bend=8, hlava=(0, -6), Lpole=(.8, .2, -.6), Rpole=(-.8, .2, -.6), pest=(70, 70))
        d["L"], d["R"] = tuple(p[0]), tuple(p[1])
        d["Ld"], d["Rd"], d["Lp"], d["Rp"] = (-.6, .5, .3), (-.6, .5, .3), (-.5, -.6, 0), (.5, .6, 0)
        if prst > 0:
            b, n = prostor(XZ + .40, 1.28 + .25 * s, -146, .20)
            d["L"], d["Ld"], d["Lp"] = smer(d["L"], b(.24, -.22, 1.72), prst), smer(d["Ld"], (0, 0, 1), prst), smer(d["Lp"], n(0, -1, 0), prst)
        return {**d, **tvar(t, None, .5, Mrk=max(mrkani(t, .2), 0))}
    zahraj(MN, f, t, ukaz="L" if prst > .4 else "")


T_LEN = slovo(16, 8) + .10                                      # první zlozvyk vyskočí z táty na slovo „zlozvyk“


def e1(t):
    """Úder zvonu, vlna, a z táty něco leze ven."""
    tb = Z["e1"][0] + 1.55
    if t < tb:
        u = od("e1", t)
        P = kam_(((-2.05, -2.0, 1.35), (-4.30, 3.4, 2.05), 50), ((-2.45, -.9, 1.45), (-4.32, 3.4, 2.02), 50), kk(u, (0, 0.), (1.6, 1., "o")))
        X = jp(t, (), P[0], mista=[(-6.4, -.9), (-7.0, 0.), (-6.9, 1.5)])
        O["Jp_zvon"].data.energy = 330                             # mnich stojí přímo ve světle
        rany(t), mnich(t, X)
        PRACH.vybuch(t, UDER[0], (XZ, YZ - 1.9, 3.3), (0, -.3, -.4), 1.6, 1.0, .42, 1.6)
        kamera((P[0][0], P[0][1], P[0][2] + otr(t, UDER[0], .03)), P[1], P[2]), svetla(1.9, 1.5)
        return
    u = t - tb
    P = kam_(((-4.03, .30, 1.42), (-4.03, -3.0, 1.22), 54), ((-4.03, -.10, 1.40), (-4.03, -3.0, 1.20), 53), kk(u, (0, 0.), (2.4, 1.)))
    P = (P[0], (*P[1][:2], P[1][2] - .20 * w(t, T_LEN + .05, 99, .35)), P[2])
    jp(t, (), P[0], mista=LIDE_E, poza=1)
    zv, ven = rany(t), t >= T_LEN
    zahraj(M, lambda t: {**na_dvore(M, t, 1., side=1.5 * zv, hlava=(-26 * w(t, T_LEN), 8 - 8 * w(t, T_LEN))), **tvar(t, "M", .5, OboNahoru=.5, Mrk=1. - w(t, T_LEN - .5) if t > tb else 0)}, t)
    zahraj(K, lambda t: {**na_dvore(K, t, 1., side=1.5 * zv, hlava=(24 * w(t, tb + .9), 8 - 6 * w(t, tb + .9))), **tvar(t, None, .5, OboNahoru=.9, Udiv=1.2 * w(t, T_LEN), Mrk=1. - w(t, tb + .8))}, t)
    bx, bz = .11 * math.sin(t * 8.3), 1.17 + .14 * math.sin(t * 5.9 + 1)
    n = w(t, tb + .25)
    def pj(t):
        d = na_dvore(J, t, 1 - n, side=2.5 * zv + 4 * n * math.sin(t * 8.3) * (not ven), hlava=(8 * math.sin(t * 8.3) * n * (not ven), kk(t, (tb + .2, 4.), (tb + .5, 32.), (T_LEN - .05, 30.), (T_LEN + .10, 8.))), bend=6 * n)
        if n > 0:                                              # chytá, co mu běhá pod kabátkem
            b, m_ = prostor(*FAM[J], 180)
            for s, sg in (("L", 1), ("R", -1)):
                cil = b(bx + sg * .30, -.26, bz - .10) if not ven else b(sg * .46, -.18, 1.12)
                d[s], d[s + "d"], d[s + "p"] = smer(d[s], cil, n), smer(d[s + "d"], m_(-sg * .8, -.4, .1) if not ven else m_(sg * .6, -.5, .5), n), smer(d[s + "p"], m_(0, .8, 0) if not ven else m_(0, -.7, .6), n)
        return {**d, **tvar(t, None, -.2, OboNahoru=1. * n, Udiv=(.35 + 1.1 * w(t, T_LEN)) * n)}
    zahraj(J, pj, t)
    if tb + .1 < t < T_LEN:
        dej("boule", na_kost(J, "chest", (bx, -.150, bz)) @ Z4(min(1, (t - tb - .1) * 6) * (1 + .15 * math.sin(t * 21))))
    if ven:
        v = (t - T_LEN) / .52
        p0, p1 = na_kost(J, "chest", (0, -.22, 1.12)).to_translation(), V((-4.0, -2.36, hrb(-4., -2.36)))
        zlo("lenoch0", hod(p0, p1, .62, min(1, v)), 180 + 220 * max(0, 1 - 1.4 * v), t, .06 if v > 1 else 0, vel=min(1, .3 + 2 * v))
        JISK.vybuch(t, T_LEN, tuple(p0), (0, 1, .4), 2.2, .9, 0, 1.5)
    arny(t, (-4.40, -2.32, .02), 172, hl=(-14 * w(t, T_LEN), 0, 4 * sin(t, 1.3)), Privrene=.55, Usmev=.4), obojek()
    kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_LEN, .03)), P[1], P[2]), svetla(1.9, 1.5)


def lenoch_na(t, x=.215, z=1.44, nak=-16):
    """Lenost se tulí tátovi k tváři."""
    p = na_kost(J, "chest", (x, .02, z)).to_translation()
    zlo("lenoch0", p, 180 + 14, t, 0, naklon=nak + 5 * math.sin(t * 5), vel=.86)


def e2(t):
    """Ten není můj!"""
    u = od("e2", t)
    P = kam_(((-3.98, -1.28, 1.60), (-4.02, -3.0, 1.52), 47), ((-3.98, -1.42, 1.60), (-4.04, -3.0, 1.54), 44), kk(u, (0, 0.), (1.6, 1.)))
    jp(t, (), P[0], mista=LIDE_E, poza=1)
    rany(t)
    ne = w(t, S(17) - .05, E(17) + .1)
    zahraj(J, lambda t: {**na_dvore(J, t, 0, hlava=(24 * (1 - ne) + 9 * ne * math.sin(t * 15), 2), tilt=-9, side=-5, R=smer((-.25, -.05, .84), (-.30, -.34, 1.40 + .02 * sin(t, 13)), ne), Rd=smer((0, -.1, -1), (.10 + .35 * math.sin(t * 15), -.1, 1), ne), Rp=smer((1, 0, 0), (0, -1, 0), ne), Rpole=(-.8, .2, -.7), L=(.33, -.24, 1.42), Ld=(-.4, .3, .8), Lp=(-.9, .2, .1), Lpole=(.9, .1, -.5), pest=(18, 6)), **tvar(t, "J", -.25, OboNahoru=.9)}, t)
    lenoch_na(t)
    zahraj(M, lambda t: {**na_dvore(M, t, 0, hlava=(-34, 0)), **tvar(t, None, .8, OboNahoru=.9)}, t)
    kamera(*P), svetla(1.9, 1.5)


def e3(t):
    """Mlsoun Kubovi ukradne lízátko."""
    z0 = Z["e3"][0]
    t1, t2 = max(z0 + .46, S(18) - .02), max(z0 + .46, S(18) - .02) + .34      # sebere, dopadne
    P = ((-3.32, -1.02, 1.02), (-3.34, -2.86, .84), 50)
    jp(t, (), P[0], mista=LIDE_E, poza=1)
    zv, ma_ = rany(t), t < t1
    sm = w(t, t1 + .02)
    zahraj(K, lambda t: {**na_dvore(K, t, 0, side=2 * zv, R=smer((-.10, -.20, .80), (-.10, -.36, .86), sm), Rd=smer((.2, -.5, .8), (0, -1, .1), sm), Rp=smer((.9, -.2, 0), (0, 0, 1), sm), L=smer((.14, -.03, .47), (.12, -.36, .84), sm), Ld=smer((0, -.1, -1), (0, -1, .1), sm), Lp=smer((-1, 0, 0), (0, 0, 1), sm), Lpole=(.8, .2, -.6), Rpole=(-.8, .2, -.6), pest=(8, 60 - 56 * sm), bend=4 + 8 * sm, hlava=(-34 * w(t, t2, 99, .3), 4 + 8 * w(t, t2))), **tvar(t, "K", .9 - 1.6 * sm, OboNahoru=.7 + .5 * sm)}, t)
    ruc = prsty(K, "R", .02)
    if ma_:
        dej("lizatko", T(*ruc) @ R4(180) @ R4(-14, "X") @ T(0, 0, .07))
    v0, liz = z0 + .06, ruc + V((0, .03, .14))
    bri, zem = na_kost(K, "chest", (0, -.12, .62)).to_translation(), V((-3.07, -2.46, hrb(-3.07, -2.46)))
    if t > v0:
        if ma_:
            p, y = hod(bri, liz + V((-.04, .16, -.25)), .20, (t - v0) / (t1 - v0)), 180
        elif t < t2:
            p, y = hod(liz + V((-.04, .16, -.25)), zem, .16, (t - t1) / (t2 - t1)), 180 + 200 * (t - t1)
        else:                                                  # a utíká s ním pryč
            v = t - t2
            p, y = zem + V((.05 * v + 1.0 * v * v, -.4 * v, 0)), 180 + 60 * min(1, v * 4)
        X = zlo("mlsoun0", p, y, t, .10 if t > t2 else 0, 20, min(1, .3 + 3 * (t - v0)) * .92)
        if not ma_:
            dej("lizatko", X.matrix_world @ T(.27, -.06, .34) @ R4(-20, "Y"))
        JISK.vybuch(t, v0, tuple(bri), (0, 1, .4), 1.8, .9, 0, 1.5)
    kamera(*P), svetla(1.9, 1.5)


def e4(t):
    """Z Marmodlina pásu vyskočí mobil a hned se fotí."""
    z0 = Z["e4"][0]
    fo = z0 + .46                                              # blesk!
    P = kam_(((-4.42, -1.12, 1.50), (-4.42, -2.9, 1.38), 46), ((-4.42, -1.22, 1.50), (-4.42, -2.9, 1.39), 44), w(t, z0, 99, 1.7))
    jp(t, (), P[0], mista=LIDE_E, poza=1)
    zv = rany(t)
    po, ho = w(t, z0 + .24, fo + .28, .10, .10), w(t, fo + .24, 99, .16)      # póza na fotku, pak ho honem schovává
    zahraj(M, lambda t: {**na_dvore(M, t, 0, side=2 * zv + 5 * po, tilt=9 * po, L=smer((.25, -.03, .80), (.22, -.24, 1.40), po), Ld=smer((0, -.1, -1), (.15, -.1, 1), po), Lp=smer((-1, 0, 0), (0, -1, 0), po), R=smer((-.25, -.05, .80), (-.24, -.36, 1.14), ho), Rd=smer((0, -.1, -1), (.35, -.8, -.2), ho), Rp=smer((1, 0, 0), (.4, -.3, -.8), ho), Rpole=(-.9, .2, -.4), Lpole=(.9, .2, -.5), pest=(12, 10), hlava=(-14 * po + 8 * math.sin(t * 9) * ho, -4 * po)), **tvar(t, "M", 1. * po + .5 * (1 - po) - .6 * ho, OboNahoru=.5 + .5 * ho, Mrk=puls(t, fo, .02, .03, .10))}, t, ukaz="")
    pas, cil = na_kost(M, "chest", (0, -.17, 1.06)).to_translation(), na_kost(M, "chest", (-.40, -.10, 1.08)).to_translation()
    v = (t - z0 - .05) / .26
    if v > 0:
        p = hod(pas, cil, .22, min(1, v)) - V((0, 0, .10 * ho * abs(math.sin(t * 11))))
        zlo("mobil0", p, 180 - 16 + 300 * max(0, 1 - v), t, 0, naklon=-8 * po + 8 * ho * math.sin(t * 11), vel=min(1, .3 + 2 * v) * .80)
        JISK.vybuch(t, z0 + .05, tuple(pas), (0, 1, .4), 1.8, .9, 0, 1.5)
    zahraj(K, lambda t: {**na_dvore(K, t, 0, hlava=(24, -10)), **tvar(t, None, .9, OboNahoru=.9)}, t)
    bl = puls(t, fo, .02, .03, .16)
    SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = V((-4.3, -1.7, 1.75)), 90 * bl, (1, 1, 1)
    SV_OHEN.rotation_euler = (V((-4.64, -2.9, 1.5)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
    kamera(*P), svetla(1.9, 1.5)


# ============================================================================ gejzír zlozvyků
_q = random.Random(108)
MISTA_Z = []
for r_ in range(-1, 16):                                        # hustá šestiúhelníková síť po dvoře kromě míst, kde někdo stojí
    for s_ in range(-1, 16):
        x_, y_ = -6.55 + .47 * s_ + .235 * (r_ % 2) + _q.uniform(-.05, .05), -.75 - .40 * r_ + _q.uniform(-.05, .05)
        if all(math.hypot(x_ - a, y_ - b) > d for a, b, d in ((*FAM[M], .42), (*FAM[J], .42), (*FAM[K], .36), (-4.0, -2.15, .62), (-5.6, -2.2, .55), (-1.55, -3.4, .55), (-5.8, -5.6, .5), (-1.4, -5.6, .5), (-4.4, -.3, .55))) and -6.4 < x_ < -1.2:
            MISTA_Z.append(V((x_, y_, hrb(x_, y_))))
MISTA_Z.sort(key=lambda p: (p - KDE_A).length + _q.uniform(0, .5))
TRYSK = [n for n in ZLO if n not in ("lenoch0", "mlsoun0", "mobil0")]
MISTA_Z = MISTA_Z[:len(TRYSK)]
assert len(MISTA_Z) == len(TRYSK), len(MISTA_Z)
_r = sorted(range(len(TRYSK)), key=lambda i: (not (abs(MISTA_Z[i].x + 3.95) < .95 and MISTA_Z[i].y > -2.0), _q.random()))      # kdo by letěl kameře před objektivem, startuje první
_p = [_r.index(i) for i in range(len(TRYSK))]
VYLET = [GEJZIR[0] + (GEJZIR[1] - GEJZIR[0]) * ((i + 1) / (len(TRYSK) + 1)) ** (1 / 1.3) for i in _p]      # kolikátý kdy vyletí, stejně jako počítadlo
FAZE = [(_q.uniform(0, 6.3), _q.uniform(-22, 22), _q.uniform(.62, .80), _q.uniform(1.1, 2.1)) for _ in TRYSK]
RYCH_Z = 16.                                                    # jak rychle letí zlatá vlna
zasah = lambda p: T_108 + max(0, (p - V_ZVON).length - .4) / RYCH_Z


def zastup(t, skok=.10):
    """Všechny zlozvyky na dvoře; zlatá vlna je promění v jiskry."""
    for jm, p1, t0, (f, y, v, h) in zip(TRYSK, MISTA_Z, VYLET, FAZE):
        u, m = (t - t0) / .85, 1 - max(0, t - zasah(p1)) / .12
        if u <= 0 or m <= 0:
            continue
        if u < 1:
            zlo(jm, hod(KDE_A + V((0, -.05, .30)), p1, h, u), 180 + y + 500 * (1 - u), t, 0, vel=v * min(1, .35 + 3 * u), naklon=60 * (1 - u) * math.sin(f))
        else:
            zlo(jm, p1, 180 + y + (30 * math.sin(t * 1.3 + f) if skok else 0), t, skok, 9 + f, v * m, f)


def rozplyn(t):
    """Z každého zlozvyku zbude po zásahu vlnou hrst jisker a lístků, které stoupají k nebi."""
    for K_, v0, vel in ((JISK, 2.4, 4.2), (OKVET, 1.5, 1.)):
        B, n = K_.B, K_.n
        kde = np.array([tuple(MISTA_Z[i % len(MISTA_Z)]) for i in range(n)])
        u = np.maximum(0, t - np.array([zasah(MISTA_Z[i % len(MISTA_Z)]) for i in range(n)]))[:, None]
        d = np.stack([B[:, 0] - .5, B[:, 1] - .5, .35 + .65 * B[:, 2]], 1)
        P = kde + np.array([0, 0, .28]) + d * np.array([1.6, 1.6, v0]) * u + d * np.array([.3, .3, .2])
        K_.o.hide_render = False
        K_._sit(P, t, vel * ((u > 0) * np.clip(1.5 - 1.1 * u, 0, 1))[:, 0])


def moji(t, m=1.):
    """První tři zlozvyky zůstávají u svých lidí."""
    if m > 0:
        zlo("mobil0", (-5.12, -2.62, hrb(-5.12, -2.62)), 172, t, .05, 7, .9 * m), zlo("mlsoun0", (-2.92, -2.36, hrb(-2.92, -2.36)), 188, t, .08, 10, .92 * m)


def e5(t):
    """Arny žádný zlozvyk nemá. Možná pár."""
    a, b = GEJZIR
    od_ = kk(t, (UDER[4] + .22, 0.), (a + 1.05, 1.))
    P = kam_(((-3.94, -.62, .52), (-4.0, -2.15, .33), 40), ((-3.72, .55, 2.62), (-3.98, -2.75, .92), 60), od_)
    P = (P[0], (*P[1][:2], P[1][2] + .75 * w(t, a, b - .35, .25, .5)), P[2])
    P = kam_(P, ((-3.90, -.42, 1.24), (-4.0, -2.2, .74), 45), kk(t, (b - .30, 0.), (b + .35, 1.)))
    jp(t, (), P[0], mista=LIDE_E, poza=1)
    zv = rany(t)
    trys = a <= t < b
    zas = w(t, UDER[4] + .10, 99, .08)
    zvedni = kk(t, (a - .02, 0.), (a + .25, .95, "o"), (b - .05, 1.10), (b + .16, .44, "i"))      # gejzír ho nese, nakonec dosedne na hromadu
    tr = (.012 * math.sin(t * 70) if UDER[4] + .10 < t < b else 0)
    kl = 1 - zas
    arny(t, KDE_A + V((tr, 0, zvedni)), 180 + 14 * math.sin(t * 9) * trys, ("Sed", 60), scale=1 + .16 * w(t, UDER[4] + .12, a, .1, .05) * abs(math.sin(t * 30)), hl=(4 * sin(t, 1.4) * kl, -4 * kl - 6 * trys, 7 * kl * sin(t, 1.1) + 8 * w(t, b + .1)), Privrene=.85 * kl + .5 * w(t, b + .15) * (t > b), Zornice=.35 + .65 * zas * (t < b + .1), usi=18 * zas * (t < b), Usmev=.55 * kl + .35 * (t > b), Mnau=max(.75 * usta(t, "A"), .95 * trys), Udiv=1. * trys, Mrk=mrkani(t, 2.) * (not trys),
         tlapky={"P.L": (.15, -.13, .10, 20), "P.R": (-.15, -.13, .10, 20)} if trys else None), obojek()
    zastup(t), moji(t)
    if t > b - .15:                                            # hromádka pod ním
        for i, (jm, x, y, z) in enumerate((("klubko0", -.20, .02, 0), ("ryba0", .20, .04, 0), ("snek0", 0, -.20, 0))):
            zlo(jm, KDE_A + V((x, y, z)), 180 + 20 * (i - 1), t, 0, vel=.80)
    PRACH.vybuch(t, a, tuple(KDE_A), (0, 0, 1), 4.2, .8, 0, 1.6)
    if t < GEJZIR[1]:
        JISK.vir(t, tuple(KDE_A), .5, 1.2, 2.2, w(t, a, b))
    for q in (M, J, K):
        zahraj(q, lambda t, q=q: {**na_dvore(q, t, 0, side=2 * zv, hlava=({M: 26, J: 0, K: -26}[q], 14 - 26 * w(t, a, b) + 4 * w(t, b)), **({} if t < a else dict(L=(.34 * RODINA[q.druh][0], -.22, 1.10 * RODINA[q.druh][0]), R=(-.34 * RODINA[q.druh][0], -.22, 1.10 * RODINA[q.druh][0]), Ld=(.3, -.5, .8), Rd=(-.3, -.5, .8)))), **tvar(t, None, .4 - .6 * (t > a), Udiv=1.3 * w(t, a), OboNahoru=1.1 * w(t, UDER[4]) + .2)}, t)
    lenoch_na(t)
    kamera((P[0][0] + .02 * trys * math.sin(t * 61), P[0][1], P[0][2] + .02 * trys * math.sin(t * 53)), P[1], P[2]), svetla(1.9, 1.5)


# ============================================================================ poslední úder
def na_klade(t, X, jas=0., **ob):
    """Táta obkročmo na kládě; jas = jede a jásá."""
    s = X @ V((0, -1.06, .16))
    lano = lambda i: (X @ V((i * .126, -.55, .10))).lerp(V((XZ + i * .42, YZ - R_ZV - .02 - .87, 4.30)), .115)
    d = stuj(J, s.x, s.y, 180, s.z + .07 - .942, bend=15 - 21 * jas, pitch=-8 * jas, hlava=(5 * sin(t, 1.2) * (1 - jas), 16 - 26 * jas), Lpole=(.7, .2, -.7), Rpole=(-.7, .2, -.7), kolena=(0, -1, .3), pest=(78, 78))
    d["L"], d["R"] = tuple(lano(-1)), tuple(lano(1))
    if jas > 0:                                                # jednou rukou mává jako na rodeu
        d["R"] = smer(d["R"], (s.x + .34, s.y + .05, s.z + 1.25 + .05 * math.sin(t * 16)), jas)
    d["Ld"], d["Rd"] = (.2, .8, .4), smer((-.2, .8, .4), (.2, 0, 1), jas)
    kop = 10 * sin(t, 4) * (1 - jas)
    d["fL"], d["fR"] = (s.x - .30, s.y + .06 - .35 * jas, s.z - .70 + .30 * jas, 172, 24 + kop), (s.x + .30, s.y + .06 - .35 * jas, s.z - .70 + .30 * jas, 188, 24 - kop)
    hraj(J, {**d, **{**tvar(t, "J", -.2 + .4 * jas, OboNahoru=.7 + .4 * jas), **ob}})
    dej("limec_papir", na_kost(J, "neck", (0, -.015, 1.500), Z4(1.05)), False)


T_SKOC = Z["f1"][1] - .62                                       # Arny dopadne na konec klády


def f1(t):
    """Ticho. Všech sto sedm kouká na zvon, táta si sedl na kládu a na její konec skočí Arny."""
    tb = slovo(22, 5) - .08                                    # „Poslední…“
    if t < tb:
        u = od("f1", t)
        P = kam_(((-3.72, .42, 2.05), (-4.05, -2.75, 1.02), 56), ((-4.10, -.10, 1.72), (-4.30, -2.9, 1.10), 52), kk(u, (0, 0.), (1.7, 1.)))
        jp(t, (), P[0], mista=LIDE_E, poza=1), zastup(t, 0), moji(t)
        zlo("lenoch0", (-4.0, -2.95, hrb(-4., -2.95)), 180, t, 0, vel=1.)
        zahraj(M, lambda t: {**na_dvore(M, t, 1., hlava=(-6, -6 + 2 * sin(t, 1.)), tilt=3 * sin(t, 1.3)), **tvar(t, "M", .5, OboNahoru=.5)}, t)
        zahraj(K, lambda t: {**na_dvore(K, t, 1., hlava=(6, -10)), **tvar(t, None, .3, OboNahoru=.9, Udiv=.3)}, t)
        arny(t, KDE_A, 180, hl=(0, -12, 3 * sin(t, 1.2)), Zornice=.7, Privrene=.1), obojek()
        kamera(*P), svetla(1.9, 1.5)
        return
    s_ = rozhoupani(t)
    P = ((-2.98, 3.86, 2.12 - .12 * s_), (-4.42, 2.0 + .75 * (s_ - KLID), 2.62 - .22 * (s_ - KLID)), 58)
    X = jp(t, (), P[0], mista=LIDE_E, poza=1)
    zastup(t, 0), na_klade(t, X), mnich(t, X, w(t, tb + .1, T_SKOC, .15))
    v = kk(t, (T_SKOC - .34, 0.), (T_SKOC, 1., "l"))
    if v > 0:
        cil = X @ V((0, -2.52, .15))
        arny(t, hod(V((-5.9, .2, 1.3)), cil, .75, v), 180 - 50 * (1 - v), ("Jump", 14) if v < 1 else ("Sed", 60), Zornice=.8, Usmev=.5), obojek()
    kamera(*P), svetla(1.9, 1.5)


def f2(t):
    """Jedééém! Stý osmý úder a zlatá vlna."""
    tb = T_108 + .12
    if t < tb:
        P = kam_(((-3.30, 4.30, 2.22), (-4.46, 1.3, 2.72), 60), ((-3.42, 4.36, 2.20), (-4.44, 2.2, 2.50), 64), w(t, T_108 - .55, 99, .5))
        X = jp(t, (), P[0], mista=LIDE_E, poza=1)
        jas = w(t, S(24) - .10)
        zastup(t, 0), na_klade(t, X, jas), mnich(t, X)
        arny(t, X @ V((0, -2.52, .15)), 180, hl=(0, -8, 0), Zornice=1., usi=12 * jas, Usmev=.8), obojek()
        zahraj(K, lambda t: {**stuj(K, -5.35, 1.36, 150, .20, L=smer((.14, -.03, .47), (.24, -.10, 1.08), 1 - .3 * jas), Ld=(.2, -.1, 1), R=smer((-.14, -.03, .47), (-.24, -.10, 1.08), 1 - .3 * jas), Rd=(-.2, -.1, 1), pest=(8, 8), hlava=(0, -20)), **tvar(t, "K", 1., OboNahoru=.9)}, t)
        vlna(t, T_108, "vlna_z", RYCH_Z, 1.6, 1.)
        bl = puls(t, T_108, .02, .05, .20)
        SV_OHEN.location, SV_OHEN.data.energy, SV_OHEN.data.color = V((-4.0, 3.2, 2.9)), 120 * bl, srgb("#FFC24A")[:3]
        SV_OHEN.rotation_euler = (V((-4.4, 1.5, 2.6)) - SV_OHEN.location).to_track_quat("-Z", "Y").to_euler()
        kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_108, .06)), P[1], P[2], 5 * sin(t, 7) * jas), svetla(1.8, 1.5)
        return
    u, dol = t - tb, Z["f2"][1] - tb
    P = kam_(((-3.72, .45, 2.75), (-3.98, -2.95, .95), 62), ((-3.72, .75, 3.10), (-3.98, -2.75, 1.55), 66), min(1, u / dol))
    jp(t, (), P[0], mista=LIDE_E, poza=1, vir=w(t, tb, 99, .4), nahoru=w(t, tb, 99, .4))
    vlna(t, T_108, "vlna_z", RYCH_Z, 1.6, 1.), zastup(t, 0), moji(t, 1 - max(0, t - T_108 - .40) / .12)
    rozplyn(t)
    let = max(0, t - T_108 - .42)
    for i, q in enumerate((M, K)):                             # vlna je zvedne a odnese domů
        x, y = FAM[q]
        z = 3.2 * let + 5 * let * let
        if let <= 0:
            zahraj(q, lambda t, q=q: {**na_dvore(q, t, 0, hlava=(0, -10)), **tvar(t, None, 1., Udiv=.9, OboNahoru=1.)}, t)
        else:
            zahraj(q, lambda t, q=q, i=i: {**leti(q, t, i * 2.), **({} if q is K else dict(fL=(.105, -.01, .10, 9, 14), fR=(-.105, -.01, .10, -9, 14))), **tvar(t, None, .9, Udiv=1., OboNahoru=1.)}, t, T(x + .5 * let * (-1) ** i, y + 1.2 * let, z) @ R4(180 + 160 * let * (-1) ** i))
    kamera(*P), svetla(1.9, 1.5)


# ============================================================================ zpátky doma
OHNOSTROJ = [(T_DOPAD + .15 + .42 * i, (1.35 + 2.4 * ((i * .618) % 1), 6.6 + (i % 3) * .8, 1.75 + 1.5 * ((i * .37) % 1)), .75 + .35 * ((i * .7) % 1), ("#FFC23D", "#FF3B4E", "#4FC3FF", "#FF6FB5", "#7CE07A")[i % 5]) for i in range(11)]
SKOK = lambda t, d0, h=.62: (max(0, d0 - (t - T_DOPAD)) * 5.2 if t - T_DOPAD < d0 else h * .28 * abs(math.sin(math.pi * min(1, (t - T_DOPAD - d0) / .42))) * (t - T_DOPAD - d0 < .42))
XJ_, XK_, XM_ = 2.30, 1.52, 1.90


def doma(t):
    """Obývák po návratu: za oknem ohňostroj, všude okvětní lístky."""
    scena("byt", ("hostina", "balonky"))
    palba(t, OHNOSTROJ, (1.5, 2.3, 1.9), 5., (1.8, 1.0, .9))
    OKVET.vybuch(t, T_DOPAD + .14, (1.90, 1.75, 1.0), (0, .12, 1), 4.6, .62, .012, 1.0)
    zk = kk(t, (T_DOPAD, 0.), (T_DOPAD + .43, 1., "i"))
    polozit("jp", T(1.80, .42, .386 + 1.1 * (1 - zk)) @ R4(200 * (1 - zk), 0, 24 * otr(t, T_DOPAD + .43, 1.)))


T_ZPET = E(25) + .10                                            # lenost je zpátky


def g1(t):
    """Cítím se čistý. A lenost mu zase vleze na rameno."""
    doma(t)
    kl, zp = w(t, T_DOPAD + .35, T_ZPET + .30), w(t, T_ZPET + .22)
    for q, x, d0 in ((J, XJ_, .10), (K, XK_, .20)):
        def p(t, q=q, x=x, d0=d0):
            z, v = SKOK(t, d0), RODINA[q.druh][0] / .942
            nad = kl * (1 + .5 * sin(t, 3.2)) if q is J else 0
            d = sed_gauc(q, x, t, bend=10 - 7 * nad, hlava=(-26 * zp if q is J else 26 * zp, -10 * nad), tilt=(3 if q is J else -4) * sin(t, 2.2))
            for a in ("hip", "L", "R", "fL", "fR"):
                d[a] = (*d[a][:2], d[a][2] + z, *d[a][3:])
            if z > .02 and t - T_DOPAD < .3:
                h = (.545 if q is not K else .50) + z
                d["L"], d["R"], d["Ld"], d["Rd"], d["Lpole"], d["Rpole"], d["pest"] = (x + .30 * v, 1.30 - .20 * v, h + 1.02 * v), (x - .30 * v, 1.30 - .20 * v, h + 1.02 * v), (.2, -.1, 1), (-.2, -.1, 1), (.9, .1, -.4), (-.9, .1, -.4), (8, 8)
            elif q is J and kl > 0:                            # rozpřáhne se jako znovuzrozený
                d["L"], d["R"] = smer(d["L"], (x + .44, .96, 1.10 + .03 * sin(t, 3.2)), kl), smer(d["R"], (x - .40, .98, 1.08 + .03 * sin(t, 3.2)), kl)
                d["Ld"], d["Rd"], d["Lp"], d["Rp"] = smer(d["Ld"], (.7, -.5, .4), kl), smer(d["Rd"], (-.7, -.5, .4), kl), (0, -.3, 1), (0, -.3, 1)
            return {**d, **tvar(t, "J" if q is J else None, (.9 - 1.1 * zp) if q is J else 1., OboNahoru=.7 + .3 * zp, Udiv=max(1.6 * usta(t, "J") if q is J else 0, .35 * zp), Mrk=max(mrkani(t, x), .97 * kl * (q is J)))}
        zahraj(q, p, t)
    vz = kk(t, (T_DOPAD + .20, 0.), (T_DOPAD + .42, 1.08, "o"), (T_DOPAD + .56, 1.))
    zahraj(M, lambda t: {**stuj(M, XM_, 2.10, 0, -1.15 * (1 - vz), bend=8, hlava=(4 * sin(t, 1.7) + 26 * zp, -3), tilt=-5 * sin(t, 2.2), L=(.24, -.30, 1.10), R=(-.24, -.30, 1.10), Ld=(-.5, -.7, -.2), Rd=(.5, -.7, -.2), pest=(12, 12)), **tvar(t, None, 1., OboNahoru=.7, Udiv=.7 * zp)}, t)
    if t > T_ZPET:                                             # přikrade se zezadu po opěradle
        v = kk(t, (T_ZPET, 0.), (T_ZPET + .34, 1., "o"))
        r_ = na_kost(J, "chest", (-.225, .03, 1.42)).to_translation()
        zlo("lenoch0", hod(V((2.02, 1.72, .50)), r_, .30, v), 12 * v, t, 0, naklon=14 * v + 4 * math.sin(t * 5), vel=.80)
    P = kam_(((1.92, -1.72, 1.10), (1.92, 1.2, 1.12), 51), ((2.00, -1.12, 1.18), (2.02, 1.2, 1.20), 50), kk(t, (T_DOPAD, 0.), (57., 1.)))
    kamera((P[0][0], P[0][1], P[0][2] + otr(t, T_DOPAD + .10, .06)), P[1], P[2]), svetla(1.7, 1.4)


def g2(t):
    """Kuba se ptá diváka."""
    doma(t)
    a, b = Z["g2"]
    u = w(t, a + .20)
    P = ((XK_ + .27, -.70 + .16 * w(t, a, 99, 1.6), 1.14), (XK_ + .27, 1.2, 1.10), 47)
    hraj(J, {**sed_gauc(J, 2.14, t, hlava=(-30, 0), tilt=-6), **tvar(t, None, -.2, OboNahoru=.9, Udiv=.3)})
    zlo("lenoch0", na_kost(J, "chest", (-.225, .03, 1.42)).to_translation(), 12, t, 0, naklon=14 + 4 * math.sin(t * 5), vel=.80)
    zahraj(M, lambda t: {**stuj(M, XM_ - .12, 2.08, -8, bend=20, hlava=(4, -14), tilt=5 + 3 * sin(t, 2.), L=(.22, -.34, 1.00), R=(-.22, -.34, 1.00), Ld=(-.6, -.7, -.1), Rd=(.6, -.7, -.1), pest=(12, 12)), **tvar(t, None, .9, OboNahoru=.5)}, t)
    zahraj(K, lambda t: {**sed_gauc(K, XK_, t, bend=14, hlava=(0, -4), tilt=5 * sin(t, 2.6), R=smer((XK_ - .11, 1.10, .56), (XK_ - .10, .955, .815 + .012 * sin(t, 9)), u), Rd=smer((.2, -.9, -.2), (.16, -1, .22), u), Rp=(.2, 0, -1), Rpole=(-.8, .1, -.6), pest=(20, 30 + 62 * u)), **tvar(t, "K", 1., OboNahoru=.7)}, t, ukaz="R" if u > .3 else "")
    kamera(*P), svetla(1.7, 1.4)


def g3(t):
    """Arny shodí i poslední sněžítko: příště Skotsko."""
    scena("byt", ("hostina", "balonky"))
    palba(t, OHNOSTROJ, (1.5, 2.3, 1.9), 2.5, (0, 2.3, .8))
    a = Z["g3"][0]
    tp = min(58.86, S(28) - .10) if S(28) - .10 > a + .9 else a + .9      # kdy přepadne přes hranu
    KROK = ((a + .10, 0.), (a + .28, .30, "o"), (a + .42, .32), (a + .56, .66, "o"), (tp - .24, .68), (tp - .02, 1.05, "i"))
    ps = kk(t, *KROK)
    pd = .322 * (1 - math.exp(-max(0, t - tp) / .40))          # pád se zpomaluje, až sněžítko visí těsně nad podlahou
    p = MISTA["sk"] + V((-.02 * ps, -.205 * ps - .16 * pd, -4.9 * pd * pd))
    polozit("sk", T(*p) @ T(0, 0, .1) @ R4(-7 * kk(t, (tp - .19, 0.), (tp, 1.)) - 150 * pd, "X") @ R4(12) @ T(0, 0, -.1))
    s = kk(t, (tp - .08, 0.), (tp + .66, 1.))
    arny(t, V((.400, 2.375, KOMODA)), 8, hl=(kk(t, (a, -8.), (tp, -8.), (tp + .26, 14.)), 16 * s, 5 * sin(t, 1.4)), Privrene=.5 - .35 * s, Zornice=.5 + .5 * s, Usmev=.55 * (1 - usta(t, "A")), tlapky={"P.L": (.205 - .03 * ps, -.08 - .15 * ps, .115, -24)})
    for o, _ in SNEZITKA["jp"]:
        o.hide_render = True
    if t > tp - .12:                                           # Marmodl skočí po podlaze a natahuje ruce pod sněžítko
        sk = kk(t, (tp - .08, 0.), (tp + .68, 1., "o"))
        c = V((p.x + .035 + 1.1 * (1 - sk), p.y - .02, .62 - .57 * kk(t, (tp - .08, 0.), (tp + .62, 1., "i"))))
        zahraj(M, lambda t: {**stuj(M, 0, 0, 0, L=(.085, -.07, 1.92), R=(-.085, -.07, 1.92), Ld=(-.05, -.12, 1), Rd=(.05, -.12, 1), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(4, 4), hlava=(0, -30)), **tvar(t, "M", -.6, Udiv=max(1.7 * usta(t, "M"), .5), OboNahoru=1.)}, t, T(*c) @ R4(-90, "Y") @ R4(90) @ T(0, .07, -1.98))
    P = kam_(((.63, 1.33, .90), (.575, 2.32, .86), 50), ((.76, 1.20, .80), (.72, 2.02, .60 - 2.6 * pd * pd), 50), s)
    kamera(*P), svetla(1.6, 1.3)


_f = {n: globals()[n] for n, *_ in ZABERY}
nastav = zabery([(a, b, _f[n]) for n, a, b in ZABERY])
if __name__ == "__main__":
    a_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [0, 1]
    renderuj(nastav, *a_)
