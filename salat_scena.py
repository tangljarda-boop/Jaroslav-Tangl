"""
„Bramborový salát“ – YouTube Short 9:16, 60 s, 24 sn./s. Jar (Jarpos), Marmodl a Arnymod o vánoční noci.

Spuštění:  blender -b --factory-startup -P salat_modely.py -- pyzamo | zlodej | kabat | zupan | kocour     ušije převleky (jednou)
           blender -b --factory-startup -P salat_scena.py -- render 0 4                                  vyrenderuje každý 4. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56 (procenta z 1080×1920)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salat_svet import *          # noqa: E402,F403 – kuchyň, vesnice, herci, rekvizity

# začátky vět; J = Jar (i jako vypravěč), M = Marmodl
ZAC = [.50, 3.45, 6.55, 10.95, 22.95, 27.60, 31.20, 34.60, 36.40, 43.05, 45.20, 54.55]
KDO = "JJJJJJJMJMJJ"
T2, T2B, T3, T4, T4B, T4C, T5, T6, T7, T7B, T7C, T8, T8B, T8C, T8D, T9, T9B, T10 = 3.0, 6.35, 10.3, 13.6, 15.5, 18.95, 22.4, 27.3, 33.4, 34.45, 36.25, 39.2, 40.2, 41.1, 41.8, 44.9, 49.55, 54.2
T_HLUK, T_ZAV, T_ZAR, T_KUK = 1.62, 2.92, 22.92, 59.08         # Jar ztuhne; dvířka klapnou; zlatý záblesk; dvířka se ještě pootevřou
STR_ = (T6, 29.25, 29.85, 30.45, T7)                           # skoky v čase u mísy
T_LASER = [13.80 + .14 * i for i in range(9)]
T_MNAU, T_PAD, T_CVAK = 17.86, 18.30, 21.95                                   # Jar pod paprskem spadne; „sejf“ povolí
T_LZICE, T_KONEC = 42.40, 58.45                                # Marmodl tasí; Jar zavírá lednici


def nacti_usta():
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "JM"}
    for i, (z_, c) in enumerate(zip(ZAC, KDO)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/salat_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        n0 = round(z_ * FPS)
        e = np.minimum(1, e / max(np.sort(e)[int(.9 * len(e))], 1e-6))
        u[c][n0:n0 + len(e)] = np.maximum(u[c][n0:n0 + len(e)], e[:len(u[c]) - n0])
    return u


USTA = nacti_usta()
MIRY.update({q: (.94, .12, .93, .31) for q in (JK, JP, JZ)}), MIRY.update({q: (.89, .12, .90, .31) for q in (MK, MZ)})
BAM = Bambule(O["Jarpos_pyzamo_cepice"])
NOC = Bambule(NOCNI)
X_JP = Matrix.Diagonal((1, 1, 1, 1))


def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


def w(t, t0, t1, a=.22, b=.26):
    """Náběh a doznění gesta: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def tvar(t, c, usm=.6, **kw):
    """Obličej: pusa podle hlasu, úsměv ustupuje slabikám."""
    u = usta(t, c)
    d = dict(Usmev=usm * (1 - .5 * u), Udiv=.8 * u, OboNahoru=.2 + .35 * u)
    d.update(kw)
    return d


def svetla(**kw):
    for n, e in kw.items():
        globals()[n].data.energy = float(e)


def na_tvar(poz, cil, e, barva="#FFCB96"):
    """Měkké světlo na obličej pro daný záběr."""
    L_TVAR.location, L_TVAR.data.energy, L_TVAR.data.color = poz, e, srgb(barva)[:3]
    L_TVAR.rotation_euler = (V(cil) - V(poz)).to_track_quat("-Z", "Y").to_euler()


def ukazovacek(q, s, u):
    """u=1 nechá ukazováček natažený, i když je ruka v pěst."""
    for i, v in ((1, .8), (2, .9), (3, .55)):
        q.P[f"ukazovak{i}.{s}"].constraints[0].influence = v * (1 - u)


def hraj(q, poza, t, ruka=None):
    """Postava v čase t: poza(t) vrací slovník; ruka = dict(i, s, kam, u, plna) – lžíce z mísy (u=0) k puse (u=1). Vrací objekty lžíce."""
    def p(t):
        d = dict(poza(t))
        pr = d.pop("prst", ("L", 0))
        for s in "LR":
            ukazovacek(q, s, pr[1] if s == pr[0] else 0)
        r_ = ruka(t) if ruka else None
        if not r_:
            return q.poza(**d), None
        q.poza(**d)
        s, sg = r_["s"], 1 if r_["s"] == "L" else -1
        B = Rz(d["yaw"])
        n = lambda v: B @ V(v)
        pusa_ = q.bod("head", (0, -.175 if q is not MZ else -.150, 1.585 if q is not MZ else 1.475))
        u = r_["u"]
        spic = V(r_["kam"]).lerp(pusa_, u) + n((sg * .10, -.16, .03)) * math.sin(math.pi * min(1, max(0, u)))
        sm = (n((-sg * .45, -.35, -.80)).lerp(n((-sg * .62, .74, .06)), min(1, u * 1.35))).normalized()
        prst = n((-sg * .55, -.45, .10)).lerp(n((-sg * .45, .20, .75)), u).normalized()
        d[s] = tuple(spic - sm * .135 * VEL[r_["i"]] - prst * .085)
        d[s + "d"], d[s + "p"] = tuple(prst), tuple(n((-sg * .1, .55, -.8)).lerp(n((-sg * .55, .75, -.1)), u))
        d[s + "pole"] = tuple(n((sg * .8, .25, -.75)))
        d["pest"] = tuple(40 if x_ == s else v for x_, v in zip("LR", d.get("pest", (18, 18))))
        q.poza(**d)
        return sm, r_
    if q is JP:                                                # bambule noční čepice dobíhá za hlavou
        p(t - .10)
        w0 = q.bod("head", BAM.q)
        out = p(t)
        BAM.set(q.G["head"].transposed() @ (w0 - q.bod("head", BAM.q)) * 1.15)
    else:
        out = p(t)
    if out[1]:
        return lzice_do(out[1]["i"], q.dlan("." + out[1]["s"]), out[0], plna=out[1].get("plna", True))
    return []


def kocour(poza, t):
    a, b = poza(t - .10), poza(t)
    A.poza(**b)
    NOC.set(A.M.transposed() @ (V(a["kde"]) - V(b["kde"])) * .5)


def sedi_na(kde, yaw, t, vstoje=0., akce=("Sed", 60), **kw):
    """Sedící (vstoje=1 stojící) kocour."""
    d = dict(kde=kde, yaw=yaw, akce=akce, mavni=(9, t * 4), Zornice=.6, Usmev=.5)
    if vstoje:
        d["mix"] = ("Idle", 1 + (t * 24) % 40, vstoje)
    d.update(kw)
    return d


def zem(q, x, y, yaw, t, **kw):
    """Sedí na zemi, kolena pokrčená od sebe."""
    b = lambda *p: tuple(tel(x, y, yaw, p))
    n = lambda v: tuple(Rz(yaw) @ V(v))
    dy = .4 * math.sin(t * 1.9 + x * 5)
    d = dict(hip=(x, y, .145 if q is not MZ else .135), yaw=yaw, pitch=-6, bend=16 + dy, twist=0, side=0, hlava=(0, -4), tilt=0, ramena=dy, L=b(.26, -.30, .42), R=b(-.26, -.30, .42), Ld=n((-.3, -.9, -.2)), Rd=n((.3, -.9, -.2)),
             Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=n((.8, .3, -.6)), Rpole=n((-.8, .3, -.6)), pest=(20, 20), fL=(*b(.27, -.52, .115), yaw + 22, -14), fR=(*b(-.27, -.50, .115), yaw - 22, -14), kolena=n((0, -.25, 1)))
    d.update(kw)
    return d


def okoli(t, h=2.):
    """Sníh za oknem, plamínky a hodiny kuchyně."""
    P = np.stack([OX + (f0[:, 0] - .5) * 2.6 + .1 * np.sin(t * 1.1 + 9 * f0[:, 3]), 1.75 + 2.6 * f0[:, 1], 2.9 - (f0[:, 2] * 2.6 + t * (.30 + .18 * f0[:, 4])) % 2.6], 1)
    SNIH_K.set(P, .010 + .012 * f0[:, 3])
    L_SVICE.data.energy = 3.2 * (1 + .10 * math.sin(t * 11) + .07 * math.sin(t * 17.3 + 1))
    L_STUL.data.energy = 5 * (1 + .10 * math.sin(t * 9.1 + 2) + .07 * math.sin(t * 15.7))
    KAUST_W.default_value = t * .35
    hodiny(h)
    ZAR_EM.default_value = .01
    svetla(L_STROP=0, L_VYPLN=44, L_VYPLN2=0, L_CHOD=30, L_LAS=0, L_TVAR=0)
    sc.view_settings.exposure = .8


def rozsviceno(u=1.):
    ZAR_EM.default_value = .01 + 6 * u
    svetla(L_STROP=125 * u, L_VYPLN2=26 * u)


KLIC = V((-.67, -.115, 1.07))


def klika(u):
    return V((FX1, FY0, 0)) + Rz(112 * u) @ KLIC


# ============================================================================ 1) zlodějský pohled z lednice
def Z1(t):
    okoli(t)
    jeviste("K", (JZ,), z_lednice=True)
    u = float(k(t, (-.1, .02), (.62, .95, "o"), (2.36, .95), (T_ZAV, 0., "i")))
    lednice(u)
    svetla(L_VYPLN2=6)
    zv = w(t, .40, 1.50, .2, .18)                              # mává lžící
    ko = w(t, T_HLUK, 2.20, .10, .14)                          # ohlédne se ke dveřím

    def poza(t):
        x, y = .50, .06
        d = stoj(JZ, x, y, 180, hip=(x, y - .03 * w(t, T_HLUK, 2.3, .08), .84), pitch=9, bend=float(k(t, (0, 22.), (.8, 30.), (T_HLUK, 30.), (T_HLUK + .1, 14.), (2.3, 16.), (2.6, 24.))), ramena=9 * w(t, T_HLUK, 2.4, .08))
        d["R"], d["Rd"], d["Rp"], d["pest"] = tuple(klika(u) + V((.02, -.06, 0))), (.2, .9, .3), (-1, 0, 0), (32, 48)
        kyv = math.sin(t * 13) * zv
        d["L"] = tuple(tel(x, y, 180, (.26 + .03 * kyv, -.46, 1.10 + .22 * zv)))
        d["Ld"], d["Lp"], d["Lpole"] = (.15 * kyv, .25, 1), (.9, .2, 0), (-.9, -.2, -.7)
        d["hlava"] = (150 * ko * 0 - 62 * ko, float(k(t, (0, 16.), (.42, -10.), (T_HLUK, -12.), (T_HLUK + .1, -4.), (2.5, -8.))))
        d["tilt"] = 7 * zv
        us = usta(t, "J")
        d.update(tvar(t, "J", .95, Udiv=max(.85 * us, .75 * ko), OboNahoru=max(.55, ko), Mrk=mrk(t, 1.1, 2.32), Usmev=.95 * (1 - .4 * us) * (1 - ko)))
        return d
    hraj(JZ, poza, t)
    L_ = lzice_do(0, JZ.dlan(".L"), (.12 * math.sin(t * 13) * zv, .10, 1), (0, 1, 0), plna=False)
    for o in L_ + misa_na(Matrix.Translation((.53, 1.06, .747)), 0):
        o.hide_render = False
    kamera(k(t, (0, (.50, 1.36, 1.04)), (T_HLUK, (.50, 1.32, 1.03), "l"), (1.85, (.50, 1.36, 1.04), "o"), (3, (.50, 1.36, 1.04))), (.50, .2, 1.15), 70, roll=dozniva(t, T_HLUK, .8, 7, 9), ruka=.003, t=t)


# ============================================================================ 2) půlnoční vesnice
def daleko(P):
    """Vločky těsně u objektivu se nekreslí."""
    return np.linalg.norm(P - np.array(kam.location), axis=1) > 1.5


def sneh_vsi(t, cx, cy):
    P = np.stack([cx + (g0[:, 0] - .5) * 9 + .12 * np.sin(t * 1.3 + 9 * g0[:, 4]), cy + (g0[:, 1] - .5) * 16, 7.5 - (g0[:, 2] * 7.5 + t * (.45 + .30 * g0[:, 3])) % 7.5], 1)
    SNIH_V.set(P, (.009 + .013 * g0[:, 5]) * daleko(P))


def draha(ofs):
    return lambda d: (cesta(d) + ofs, d, 180 - math.degrees(math.atan2(cesta(d + .1) - cesta(d - .1), .2)))


def sousede(t, y0):
    for i, o in enumerate(LIDI):
        y = y0 + i * 1.25 + .85 * t + .2 * math.sin(i * 7)
        x = cesta(y) + (.34 if i % 2 else -.36)
        o.location, o.rotation_euler = (x, y, .05 + .022 * abs(math.sin(t * 5.2 + i))), (0, .04 * math.sin(t * 5.2 + i), math.pi)
        o.hide_render = not (y < FY - .5)


def trojice(t, d, tk):
    """Jar a Marmodl jdou s lucernami, d = poloha na cestě."""
    def jar(t):
        dd = d(t)
        q = jdi(JK, dd, draha(-.33))
        x, y, yaw = draha(-.33)(dd)
        q.update(tvar(t, "J", .75, Mrk=mrk(t, 4.4, 7.2, 8.9)), L=tuple(tel(x, y, yaw, (.36, -.16, 1.00 + .012 * math.sin(dd * 13)))), Ld=(0, 0, -1), Lp=tuple(Rz(yaw) @ V((-1, 0, 0))), pest=(46, 26))
        q["hlava"], q["tilt"] = tk(t)["J"], 4 * math.sin(dd * 6.6)
        return q

    def mar(t):
        dd = d(t) - .06
        q = jdi(MK, dd, draha(.36), delka=.90)
        x, y, yaw = draha(.36)(dd)
        q.update(tvar(t, "M", .8, Mrk=mrk(t, 5.1, 6.9, 9.6)), R=tuple(tel(x, y, yaw, (-.36, -.16, .95 + .012 * math.sin(dd * 13 + 1)))), Rd=(0, 0, -1), Rp=tuple(Rz(yaw) @ V((1, 0, 0))), pest=(26, 46))
        q["hlava"], q["tilt"] = tk(t)["M"], 4 * math.sin(dd * 6.6 + 1)
        return q
    hraj(JK, jar, t), hraj(MK, mar, t)
    for (o, sv), q, s in zip(LUCE, (JK, MK), (".L", ".R")):
        p = q.dlan(s) + V((0, 0, -.005))
        o.matrix_world = Matrix.Translation(p) @ Rx(6 * math.sin(t * 5.5)).to_4x4()
        sv.location = p + V((0, 0, -.16))
        o.hide_render = sv.hide_render = False


def Z2(t):
    jeviste("V", (JK, MK, A), kocka=(SANTA, SALA))
    sc.view_settings.exposure = .8
    svetla(L_PRED=0, L_KOS=130)
    hodiny_vez(11 + 59.2 / 60 + (t - 3) * .012 / 60)
    sneh_vsi(t, .2, 5), sousede(t - 3, 5.2)
    d = lambda t: 1.15 + .95 * (t - 3)
    trojice(t, d, lambda t: dict(J=(-8, -10), M=(6, -12)))
    yk = d(t) + .35
    kocour(lambda t: dict(kde=(cesta(yk) + .02, yk, .05), yaw=180, akce=("Walk", 1 + (t * 30) % 24), mavni=(10, t * 6), Zornice=.6), t)
    kamera(k(t, (3, (-.55, 5.6, 7.6)), (3.9, (-.35, 4.0, 6.7)), (5.7, (.12, -1.7, 1.75)), (6.4, (.10, -1.5, 1.70), "l")), k(t, (3, (.05, 14.2, 7.9)), (3.9, (.05, 14.2, 7.6)), (5.7, (.02, 8, 2.75)), (6.4, (.02, 8, 2.80))), k(t, (3, 34.), (5.7, 50.)), ruka=.006, t=t)


def Z2b(t):
    T0, SK, DO = 6.35, 8.10, 8.52                              # Arnymod vyskočí ze závěje, dopadne
    d = lambda t: -.55 + .92 * (t - T0)
    bub = float(k(t, (9.22, 0.), (9.42, 1.12, "o"), (9.52, 1.), (10.2, 1.)))
    jeviste("V", (JK, MK, A), [BUB] * (bub > .02) + BUBK * (t > 9.1), kocka=(SANTA, SALA))
    sc.view_settings.exposure = .8
    y = d(t)
    svetla(L_PRED=95, L_KOS=130)
    L_PRED.location = (.9, y + 3.6, 2.5)
    L_PRED.rotation_euler = (V((0, y, 1.1)) - L_PRED.location).to_track_quat("-Z", "Y").to_euler()
    hodiny_vez(11 + 59.6 / 60), sneh_vsi(t, 0, y), sousede(t - T0, -8.2)
    lek = w(t, SK, 8.85, .08, .3)
    trojice(t, d, lambda t: dict(J=(-4 + 42 * w(t, SK - .55, 9.0, .3, .3) * 0 - 30 * lek, -3 + 16 * lek - 14 * w(t, 9.3, 11, .25)), M=(4 + 14 * lek - 16 * w(t, 9.45, 11, .3), -2 + 20 * lek - 10 * w(t, 9.45, 11, .3))))

    def koc(t):
        yy = d(t) + .45
        xz = .74 + cesta(yy)
        dole = V((xz, yy, teren(xz, yy) - .47 + .025 * math.sin(t * 9)))
        yd = d(DO) + .55
        cil = V((cesta(yd) + .02, yd, .05))
        if t < SK:
            return dict(kde=dole, yaw=180, akce=("Walk", 1 + (t * 34) % 24), mavni=(12, t * 9), Zornice=.6)
        if t < DO:
            yo = d(SK) + .45
            xo = .74 + cesta(yo)
            u = (t - SK) / (DO - SK)
            return dict(kde=oblouk(t, SK, DO, V((xo, yo, teren(xo, yo) - .47)), cil), yaw=180 + 50 * math.sin(math.pi * u), pitch=float(k(u, (0, -34.), (1, 14.))), akce=("Idle", 1), usi=20, Zornice=1, Usmev=1, mavni=(14, t * 9),
                        tlapky={"P.L": (.05, -.30, .20), "P.R": (-.05, -.30, .20), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})
        ys = float(k(t, (DO, yd), (8.95, yd + .02), (9.25, d(9.25) + .55, "i"), (12, d(12) + .55, "l")))
        tr = w(t, DO + .08, 9.0, .06, .12) * math.sin(t * 46)
        return dict(kde=(cesta(ys) + .02, ys, .05), yaw=180, akce=("Walk", 1 + (max(0, t - 9.0) * 32) % 24), hl=(0, 0, 26 * tr), krk=(10 * tr, float(k(t, (9.3, 0.), (9.6, -20.))), 0), mavni=(10, t * 6), Zornice=.7, Usmev=.8)
    kocour(koc, t)
    if SK - .02 < t < 9.4:                                     # rozprášený sníh
        i = np.arange(90)
        yo = d(SK) + .45
        P0 = np.array([.74 + cesta(yo), yo, .15])
        a, v, el = i * 2.399, 1.1 + 1.3 * g0[:90, 0], .5 + .9 * g0[:90, 1]
        s_ = t - SK
        K1 = P0 + np.stack([np.cos(a) * np.cos(el) * v * s_, np.sin(a) * np.cos(el) * v * s_, np.sin(el) * v * 1.5 * s_ - 4.9 * s_ ** 2], 1)
        s2 = t - DO - .08
        ys = d(DO) + .55
        a2 = np.array([cesta(ys) + .02, ys - .16, .62]) + np.stack([np.cos(a) * .9 * v * s2, np.sin(a) * .5 * v * s2, .8 * v * s2 - 4.9 * s2 ** 2], 1)
        K = np.where((s2 > 0) & (i % 2 == 0), 1, 0)[:, None] * a2 + np.where((s2 > 0) & (i % 2 == 0), 0, 1)[:, None] * K1
        P = np.stack([(g0[90:, 0] - .5) * 9, y + (g0[90:, 1] - .5) * 16, 7.5 - (g0[90:, 2] * 7.5 + t * (.45 + .30 * g0[90:, 3])) % 7.5], 1)
        SNIH_V.set(np.concatenate([K, P]), np.concatenate([np.where(K[:, 2] > .05, .006 + .012 * g0[:90, 3], 0), (.009 + .013 * g0[90:, 5]) * daleko(P)]))
    if bub > .02:
        h_ = JK.bod("head", (0, 0, 1.95))
        c = V((h_.x + .16, h_.y + .02, h_.z + .42 + .012 * math.sin(t * 3)))
        BUB.matrix_world = Matrix.Translation(c + V((0, -.14, 0))) @ Rz(180).to_4x4() @ Matrix.Scale(max(.02, bub), 4)
        for o, q, s_ in zip(BUBK, ((.0, .0, .20), (-.05, 0, .10)), (.1, 0)):
            o.matrix_world = Matrix.Translation(V((h_.x + .10 + q[0], h_.y, h_.z - .05 + q[2]))) @ Matrix.Scale(max(.02, float(k(t, (9.12 + s_, 0.), (9.24 + s_, 1.)))), 4)
        for o in misa_na(Matrix.Translation(c + V((0, .02, -.08))) @ Rx(-24).to_4x4() @ Matrix.Scale(max(.02, bub) * 1.05, 4), 0):
            o.hide_render = False
    kamera((.25 + cesta(y) * .5, y + 3.25, k(t, (6.35, 1.15), (8.0, 1.05), (9.1, 1.05), (9.6, 1.42))), (.29 + cesta(y) * .5, y, k(t, (6.35, 1.12), (8.0, .92), (9.1, .95), (9.6, 1.27))), k(t, (6.35, 54.), (9.1, 54.), (9.6, 55.)), ruka=.006, t=t)


# ============================================================================ 3) po špičkách do kuchyně, za stolem se z pyžama stane zloděj
T_DUP, T_VYS = 12.52, 12.92


def Z3(t):
    okoli(t)
    lednice(0)
    zl = t > (T_DUP + T_VYS) / 2 + .06
    jeviste("K", (JZ if zl else JP, A), kocka=(MASKA,))
    svetla(L_CHOD=42, L_VYPLN=52, L_VYPLN2=10)
    na_tvar((-1.0, .3, 1.75), (-.5, -2.8, 1.3), 34, "#FFD9B0")
    q = JZ if zl else JP
    P1, P2 = V((-.06, -3.62, 0)), V((-.86, -1.98, 0))

    def poza(t):
        if zl:                                                 # vyskočí za stolem
            u = float(k(t, (T_VYS - .06, 0.), (T_VYS + .16, 1.06, "o"), (T_VYS + .26, 1.)))
            x, y = P2.x, P2.y
            b = lambda *p: tuple(tel(x, y, 172, p))
            d = stoj(q, x, y, 172, hip=(x, y, -.45 + 1.22 * u), hlava=(float(k(t, (T_VYS + .2, 0.), (T_VYS + .32, 24.), (13.45, 24.), (13.6, -10.))), 0), bend=6, ramena=6)
            d.update(L=b(.30, -.30, 1.22 - 1.3 * (1 - u)), R=b(-.30, -.30, 1.22 - 1.3 * (1 - u)), Ld=(0, -.3, 1), Rd=(0, -.3, 1), Lp=(1, 0, 0), Rp=(-1, 0, 0), pest=(10, 10))
            d.update(Soustredeni=.55, Usmev=.35, OboDolu=.3)
            return d
        nak = w(t, 10.42, 11.04, .30, .20)                     # vyhlédne zpoza futer
        T_VEN = 11.24                                          # schová se a pak vyjde dveřmi po špičkách
        if t < T_VEN:
            x, y = P1[:2]
            return stoj(q, x + .50, y - .16, 180, hip=(x + .52 - .10 * nak, y - .16, .92), side=22 * nak, roll=6 * nak, tilt=10 * nak, hlava=(float(k(t, (10.55, 10.), (10.75, 34.), (10.95, 34.), (11.1, 4.))), 0), L=(DX + DS / 2 - .03, YP + .10, 1.22), Ld=(-.3, .1, 1), Lp=(0, -1, 0), pest=(18, 20), **tvar(t, "J", .3, OboNahoru=.6, Mrk=mrk(t, 10.98)))
        body = [V((P1.x + .52, P1.y - .16, 0)), V((DX, -3.56, 0)), V((-.24, -2.95, 0)), P2]
        useky = [(q_ - p_).length for p_, q_ in zip(body, body[1:])]

        def dr(s):
            for p_, q_, l_ in zip(body, body[1:], useky):
                if s <= l_ or q_ is body[-1]:
                    return (*p_.lerp(q_, s / l_)[:2], 208)
                s -= l_
        s = float(k(t, (T_VEN, 0.), (T_DUP, sum(useky), "l")))
        d = jdi(q, s, dr, delka=.72, zdvih=.16, houp=.03, mach=.05)
        x, y, yaw = dr(s)
        yaw = float(k(t, (T_VEN, 205.), (11.6, 212.), (12.4, 192.)))
        b = lambda *p: tuple(tel(x, y, yaw, p))
        n = lambda v: tuple(Rz(yaw) @ V(v))
        dol = float(k(t, (T_DUP - .06, 0.), (T_DUP + .22, 1., "i")))
        sty = math.sin(s * 2 * math.pi / .72)
        ts = w(t, 11.75, 12.5, .14, .1)                        # prst na pusu: potichu
        d.update(yaw=yaw, bend=17, hip=(x, y, d["hip"][2] - .05 - 1.3 * dol), L=b(.20, -.36, 1.12 + .05 * sty), Ld=n((0, -.5, .85)), Lp=n((0, -1, 0)), Rd=n((.10, .10, 1)), Rp=n((.95, .25, 0)), prst=("R", ts), pest=(8, 30 + 50 * ts), hlava=(float(k(t, (11.5, 0.), (11.8, -16.))), -8))
        R0, R1 = V(b(-.20 + .12 * w(t, 0, T_VEN, 1, .3), -.36 + .26 * w(t, 0, T_VEN, 1, .3), 1.12 - .05 * sty)), V(b(-.030, -.300, 1.375))
        d["R"] = tuple(R0.lerp(R1, ts))
        if dol:
            d["fL"] = d["fR"] = None
            d["stoj"] = (x, y)
            for s_ in "LR":
                d[s_] = (d[s_][0], d[s_][1], d[s_][2] - 1.3 * dol)
        d.update(tvar(t, "J", .55, OboNahoru=.5, Mrk=mrk(t, 11.6)))
        return d
    hraj(q, poza, t)
    uk = float(k(t, (T_VYS + .16, 0.), (T_VYS + .34, 1.08, "o"), (T_VYS + .42, 1.)))
    kocour(lambda t: sedi_na((-.66, -1.50, -.45 + 1.02 * uk), 204, t, 1, hl=(float(k(t, (13.2, 0.), (13.32, 16.), (13.6, 16.))), 0, 0), Zornice=.2, Privrene=.3), t)
    if not zl:
        A.body.hide_render = A.face.hide_render = MASKA.hide_render = True
    kamera(k(t, (T3, (-1.20, -.16, .92)), (11.5, (-1.20, -.20, .90), "l"), (12.5, (-1.24, -.30, .87)), (13.6, (-1.23, -.34, .87), "l")), k(t, (T3, (-.12, -3.3, 1.22)), (11.5, (-.14, -3.2, 1.20)), (12.5, (-.80, -2.0, 1.12)), (13.6, (-.79, -2.0, 1.15))), k(t, (T3, 36.), (11.5, 36.), (12.5, 52.)), ruka=.005, t=t)


# ============================================================================ 4) loupež
def lasery(t, vse=True, jen=None):
    """Zapnuté paprsky; při pádu jednou zablikají."""
    L_ = [o for i, (o, t0) in enumerate(zip(PAPRSKY, T_LASER)) if t >= t0 and (jen is None or i in jen)]
    if T_PAD + .22 < t < T_PAD + .70 and int((t - T_PAD) * 16) % 2:
        L_ = []
    svetla(L_LAS=24 * len(L_) / max(1, len(jen) if jen else 9))
    return L_


def Z4(t):
    okoli(t, 2.02)
    lednice(0)
    L_ = lasery(t)
    jeviste("K", (JZ, A), L_, kocka=(MASKA,))
    svetla(L_VYPLN2=9)
    na_tvar((.55, -1.1, 1.75), (-.35, -2.9, 1.2), 34, "#FFD9B0")
    lek = w(t, T_LASER[0], 15.0, .1, .3)

    def poza(t):
        x, y = -.42, -2.92
        cuk = puls(t, T_LASER[0], .05, .05, .2) + .7 * puls(t, T_LASER[4], .05, .05, .2)
        d = stoj(JZ, x, y, 158, hip=(x, y - .06 * cuk, .90), bend=10 - 14 * cuk, ramena=8 * lek, hlava=(float(k(t, (13.8, 26.), (14.1, 26.), (14.5, -30.), (14.8, 10.), (15.1, 0.))), float(k(t, (14.8, 0.), (15.2, -6.)))))
        b = lambda *p: tuple(tel(x, y, 158, p))
        d.update(L=b(.30, -.22, 1.12 + .10 * cuk), R=b(-.30, -.22, 1.12 + .10 * cuk), Ld=(0, .3, 1), Rd=(0, .3, 1), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(6, 6))
        hr = w(t, 15.05, 16, .16)                              # zaprotahuje si prsty: jde na to
        d.update(Udiv=.8 * lek * (1 - hr), OboNahoru=lek * (1 - hr), Usmev=.7 * hr, Soustredeni=.6 * hr, Mrk=mrk(t, 14.75))
        return d
    hraj(JZ, poza, t)
    kocour(lambda t: sedi_na((-.02, -2.66, 0), 165, t, 1, krk=(float(k(t, (13.8, 0.), (14.3, 20.), (14.9, -24.), (15.3, 0.))), -8, 0), Zornice=.25, Privrene=.35, Usmev=.2), t)
    kamera(k(t, (T4, (1.25, .52, 1.38)), (T4B, (1.02, .30, 1.30), "l")), k(t, (T4, (-.30, -2.2, .92)), (T4B, (-.26, -2.3, .96), "l")), k(t, (T4, 52.), (T4B, 48.), ), ruka=.004, t=t)


def Z4b(t):
    okoli(t, 2.05)
    lednice(0)
    L_ = lasery(t, jen=(0, 1, 4, 5, 7, 8))
    jeviste("K", (JZ, A), L_, kocka=(MASKA,))
    svetla(L_VYPLN2=16)
    na_tvar((1.15, -.25, 1.85), (-.3, -1.2, .6), 55, "#FFD9B0")
    X_ = -.34
    s = float(k(t, (T4B, 0.), (16.0, .06), (17.25, .84, "l"), (18.0, .90)))
    pad = float(k(t, (T_PAD, 0.), (T_PAD + .20, 1., "i")))
    odr = max(0, math.sin(min(1, max(0, t - T_PAD - .20) / .16) * math.pi)) * .05

    def poza(t):
        kr = float(k(t, (T4B, 0.), (15.95, 1.)))               # záklon pod paprsek
        cu = w(t, T_MNAU + .08, T_PAD, .1, .1) * math.sin(t * 50)     # mňouknutí ho rozhodí
        y = -1.50 + s
        hz = .93 - .36 * kr + .012 * math.sin(t * 11) * kr * (1 - pad)
        d = dict(hip=(X_ + .02 * math.sin(t * 5) * kr, y - .12 * pad, hz * (1 - pad) + (.14 + odr) * pad), yaw=180, pitch=-52 * kr - 32 * pad + 2 * cu, bend=-22 * kr + 18 * pad, side=3 * math.sin(t * 4.3) * kr * (1 - pad), hlava=(0, 26 * kr - 12 * pad + 4 * cu), tilt=6 * cu)
        kro = [y + .30 + .10 * math.sin(math.pi * 2 * (s / .42 + f)) for f in (0, .5)]
        zv = [max(0, .06 * math.sin(math.pi * 2 * (s / .42 + f + .25))) if 16. < t < 17.25 else 0 for f in (0, .5)]
        d["fL"], d["fR"] = (X_ - .24, kro[0] + .22 * pad, .12 + zv[0] + .10 * pad, 172, -30 * pad), (X_ + .24, kro[1] + .22 * pad, .12 + zv[1] + .06 * pad, 188, -30 * pad)
        d["kolena"] = (0, .8, .6)
        m = 9 * math.sin(t * 7) * kr
        hp = V(d["hip"])
        z0 = hp.z + .10 + .18 * (1 - pad)
        d["L"], d["R"] = (X_ - .58, hp.y - .36, max(.06, z0 + .004 * m)), (X_ + .58, hp.y - .36, max(.06, z0 - .004 * m))      # ruce do stran drží rovnováhu
        d["Ld"], d["Rd"] = (-1, -.1, .1), (1, -.1, .1)
        d["Lp"], d["Rp"], d["pest"] = (0, 0, -1), (0, 0, -1), (6, 6)
        ky = w(t, T_MNAU + .05, T_PAD, .1, .05)
        d.update(Soustredeni=.7 * kr * (1 - pad), Udiv=max(.7 * ky, .5 * pad), OboNahoru=max(ky, pad), Mrk=max(mrk(t, 16.4), float(k(t, (18.5, 1.), (18.75, 0.))) * (t > T_PAD + .1)))
        return d
    hraj(JZ, poza, t)
    uhyb = (18.24, 18.48)                                      # před padajícím Jarem uskočí stranou
    hop = (18.58, 18.90)                                       # Arnymod: přijde nos na nos, mňoukne a pak si na Jara vyskočí

    def koc(t):
        u = float(k(t, (T4B, 0.), (17.35, 1., "l"), (17.6, 1.04, "o")))
        p, o = V((X_ + .62, -2.60, 0)).lerp(V((X_ + .40, -1.36, 0)), u), float(k(t, (17.2, 188.), (17.6, 236.)))
        if uhyb[0] <= t < hop[0]:
            p2 = p + V((.46, -.42, 0))
            return dict(kde=oblouk(min(t, uhyb[1]), *uhyb, p, p2), yaw=o, pitch=-10 * w(t, *uhyb, .06, .06), akce=("Idle", 1), usi=20, Zornice=1, mavni=(12, t * 9))
        if t < hop[0]:
            return dict(kde=p, yaw=o, akce=("Walk", 1 + (u * 62) % 24), mix=("Idle", 1, float(k(t, (17.35, 0.), (17.6, 1.)))), krk=(float(k(t, (17.4, 0.), (17.7, 14.))), float(k(t, (17.3, -4.), (17.7, -26.), (18.35, -26.), (18.6, 8.))), 0), mavni=(9, t * 4), Zornice=.5, Privrene=.25, Mnau=w(t, T_MNAU, T_MNAU + .22, .06, .08))
        cil = V((X_ + .02, -.86, .30))
        if t < hop[1]:
            v = (t - hop[0]) / (hop[1] - hop[0])
            return dict(kde=oblouk(t, *hop, p + V((.46, -.42, 0)), cil), yaw=o - 40 * v, pitch=float(k(v, (0, -26.), (1, 12.))), akce=("Idle", 1), usi=16, Zornice=.7, mavni=(12, t * 9), tlapky={"P.L": (.05, -.28, .18), "P.R": (-.05, -.28, .18), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})
        return dict(kde=cil, yaw=o - 40, akce=("Idle", 1), mavni=(10, t * 5), Privrene=.5, Usmev=.8)
    kocour(koc, t)
    kamera(k(t, (T4B, (1.42, .42, .98)), (T4C, (1.22, .16, .92), "l")), k(t, (T4B, (-.30, -1.35, .86)), (17.4, (-.26, -1.05, .80)), (18.3, (-.26, -.98, .78)), (18.6, (-.26, -.95, .52)), (T4C, (-.26, -.95, .50))), 50, roll=dozniva(t, T_PAD + .20, 1.4, 6, 7), ruka=.004, t=t)


def Z4c(t):
    okoli(t, 2.08)
    zam = float(k(t, (19.3, 0.), (19.65, 70.), (20.0, 70.), (20.3, -20.), (20.7, -20.), (21.2, 120.), (21.55, 120.), (21.75, 160.)))
    ot = float(k(t, (T_CVAK, 0.), (T_CVAK + .10, .030, "o"), (T5, .045, "l")))
    lednice(ot, zam=zam)
    jeviste("K", (JZ, A), kocka=(MASKA,))
    svetla(L_VYPLN2=20, L_VYPLN=52)
    na_tvar((-.75, -.35, 2.15), (.5, .7, 1.6), 44, "#FFD9B0")
    ho = w(t, T_CVAK + .05, 30, .12)

    def poza(t):
        x, y = .74, .40
        d = stoj(JZ, x, y, -90, hip=(x, y, .90), side=10 * (1 - ho), bend=12, hlava=(-6 * (1 - ho) - 26 * ho, -2), tilt=6 * (1 - ho))
        mg = V((.31, .735 - .02 * ot, 1.33))
        a = rad(zam)
        d.update(L=tuple(mg + V((.075, -.115, -.045 + .02 * math.sin(a)))), Ld=(-.55, .70, .30), Lp=(.45, .55, -.5), Lpole=(.1, -.7, -.8), R=(.62, .705, 1.52), Rd=(-.4, .1, 1), Rp=(0, 1, 0), Rpole=(.8, .1, -.6), pest=(34, 6))
        us = w(t, T_CVAK + .02, 30, .1)
        d.update(Soustredeni=.75 * (1 - us), PohledL=0, Mrk=max(mrk(t, 19.9), .55 * w(t, 20.75, 21.5, .15) * (1 - us)), Usmev=.95 * us, OboNahoru=.8 * us)
        return d
    hraj(JZ, poza, t)
    kyv = float(k(t, (19.3, 0.), (19.65, 16.), (20.0, 16.), (20.3, -16.), (20.7, -16.), (21.2, 14.), (21.9, 14.), (22.05, 0.)))
    kocour(lambda t: sedi_na((.42, 1.02, 1.925), -14, t, 1, akce=("Idle", 1), mix=None, krk=(-16, 46 - 8 * ho, 0), hl=(0, 0, kyv), Zornice=.5 + .5 * ho, usi=-6, Privrene=.1, mavni=(12, t * 5)), t)
    kamera(k(t, (T4C, (-.72, -.80, 1.42)), (T5, (-.50, -.52, 1.44), "l")), k(t, (T4C, (.53, .66, 1.72)), (T5, (.53, .68, 1.66), "l")), 54, ruka=.004, t=t)


# ============================================================================ 5) zlatá záře a mísa
def Z5(t):
    okoli(t, 2.1)
    u = float(k(t, (T5, .045), (T_ZAR, .95, "o"), (30, .95)))
    zl = t < T_ZAR + .02
    q = JZ if zl else JP
    L_ = []
    lednice(u)
    vz = float(k(t, (24.0, 0.), (24.65, 1.)))                  # mísa jede z police do náruče
    pr = float(k(t, (24.65, 0.), (25.10, 1.)))
    x, y = .50, .04
    kde = V((.53, 1.06, .747)).lerp(V((.46, .60, 1.00)), vz) + V((0, 0, .06 * math.sin(math.pi * vz)))
    kde = kde.lerp(V((.44, .42, 1.00)), pr)
    jeviste("K", (q,), z_lednice=True)
    svetla(L_VYPLN2=6)
    sc.view_settings.exposure = .8 + 2.6 * max(0, 1 - abs(t - T_ZAR) / .17) ** 1.4      # zlatý záblesk při převleku
    X_ = Matrix.Translation(kde) @ Rx(float(k(t, (24.65, 0.), (25.1, 16.)))).to_4x4()
    M_ = misa_na(X_, 0)
    uz = float(k(t, (25.15, 0.), (25.75, .62), (26.55, .62), (26.95, 1.), (28, 1.)))
    mel = 25.42

    def poza(t):
        d = stoj(q, x, y, 180, hip=(x, y, .80), pitch=7, bend=float(k(t, (22.4, 18.), (23.1, 24.), (24.1, 28.), (25.0, 16.), (26.9, 18.))))
        n = lambda v: tuple(Rz(180) @ V(v))
        vol = V(klika(u)) + V((.02, -.06, 0))
        nat = float(k(t, (23.5, 0.), (24.02, 1.)))
        R_, L0 = kde + V((.185, -.03, .075)), kde + V((-.185, -.03, .075))
        ps = V(tel(x, y, 180, (-.34, -.20, 1.05)))
        r0 = vol.lerp(ps, float(k(t, (T_ZAR, 0.), (23.4, 1.)))).lerp(R_, nat)
        d.update(R=tuple(r0), Rd=n((.25, -.95, .1)), Rp=(-.6, 0, -.7), L=tuple(V(tel(x, y, 180, (.30, -.24, 1.08))).lerp(L0, nat)), Ld=n((-.25, -.95, .1)), Lp=(.6, 0, -.7), pest=(24, 24))
        if t > 24.65:                                          # levačka mísu obejme, pravá vezme lžíci
            ob = kde + V((-.17, .06, -.01))
            d["L"], d["Ld"], d["Lp"] = tuple(L0.lerp(ob, pr)), (.75, .5, 0), (.4, -.5, .6)
        us = usta(t, "J")
        jas = w(t, T_ZAR + .05, 24.3, .2, .4)
        d["hlava"] = tuple(k(t, (T5, (0, 6)), (T_ZAR, (0, 4)), (23.2, (0, -6)), (24.1, (0, 14)), (24.8, (4, 8)), (25.3, (0, 12)), (25.8, (0, -8)), (26.6, (-3, -8)), (26.95, (0, -2))))
        d["tilt"] = float(k(t, (23, 0.), (23.4, 7.), (24.2, 0.), (25.9, -7.), (26.6, 5.)))
        d.update(tvar(t, "J", .9, Udiv=max(.8 * us, float(k(t, (26.7, 0.), (26.93, .95), (27.1, .5)))), OboNahoru=max(.8 * jas, .5), Mrk=max(mrk(t, 23.05, 24.6, 26.0), float(k(t, (26.95, 0.), (27.15, 1.))))))
        return d
    sp = hraj(q, poza, t, (lambda t: dict(i=0, s="R", kam=kde + V((.03, 0, .13)), u=uz, plna=t > mel) if t > 24.82 else None) if not zl else None)
    for o in M_ + sp:
        o.hide_render = False
    kamera(k(t, (T5, (.50, 1.36, 1.04)), (24.2, (.50, 1.34, 1.05), "l"), (25.4, (.49, 1.16, 1.10)), (T6, (.48, 1.06, 1.12), "l")), k(t, (T5, (.50, .2, 1.15)), (24.2, (.50, .2, 1.17)), (25.4, (.47, .2, 1.20)), (T6, (.46, .2, 1.23))), k(t, (T5, 70.), (24.2, 69.), (27.3, 60.)), ruka=.003, t=t)


# ============================================================================ 6) „jen jednu lžičku“
XJ, YJ = .20, -.10
LAP = V((XJ + .02, YJ - .31, .300))                            # mísa v klíně


def jedli(t, per, f=0.):
    """Jedno nabrání: 0 v míse → 1 u pusy → zpět; vrací (poloha, plná lžíce)."""
    a = ((t + f) / per) % 1
    return float(k(a, (0, 0.), (.16, 0.), (.48, 1.), (.62, 1.), (.96, 0.), (1, 0.))), .10 < a < .55


def Z6(t):
    cast = sum(t >= x for x in STR_[1:-1])                     # 0–3: skoky v čase
    okoli(t, 2.15 + (0, .35, .8, 1.25)[cast] + (t - T6) * .003)
    lednice(.95)
    jeviste("K", (JP, A), kocka=(NOCNI,))
    sviti = float(t >= 33.45)
    svetla(L_VYPLN2=30, L_VYPLN=50, L_LEDV=30)
    na_tvar((-.75, -1.9, 1.45), (.15, -.1, .8), 24)
    if sviti:
        rozsviceno()
    M_ = misa_na(Matrix.Translation(LAP) @ Rx(-7).to_4x4(), (0, 1, 1, 2)[cast])
    if cast == 0:
        uz = float(k(t, (T6, 0.), (28.62, 0.), (28.98, 1.), (29.3, 1.)))
        pl = t > 28.72
    elif cast == 3:
        uz = float(k(t, (30.45, .75), (30.62, 1.), (30.80, 1.), (31.1, 0.), (31.3, 0.), (31.75, .55), (32.45, .55), (32.80, 1.), (33.05, 1.), (33.18, .80), (40, .80)))
        pl = t < 30.75 or 31.35 < t < 32.95
    else:
        uz, pl = jedli(t, .60, (0, .62, .32)[cast])
    lz = w(t, 27.72, 28.45, .16, .2) if cast == 0 else 0      # ukazuje „jednu“
    stuh = float(k(t, (33.45, 0.), (33.55, 1.), (99, 1.)))

    def poza(t):
        d = zem(JP, XJ, YJ, float((0, 5, -6, 2)[cast]), t)
        zv = math.sin(t * 13) * .5 * (1 - stuh) * (cast > 0 or t > 28.98)      # přežvykuje
        L0, L1 = LAP + V((.19, .06, .03)), V((XJ + .27, YJ - .26, .92))
        d.update(L=tuple(L0.lerp(L1, lz)), Ld=tuple(V((-.55, -.75, 0)).lerp(V((-.1, -.1, 1)), lz)), Lp=tuple(V((-.7, .1, .5)).lerp(V((0, -1, 0)), lz)), pest=(20 + 60 * lz, 30), prst=("L", lz))
        us = usta(t, "J")
        d["hlava"] = (float((0, 9, -10, 3)[cast]) * (1 - stuh), float(k(uz, (0, 12.), (.6, -2.), (1, -4.))) * (1 - lz) * (1 - stuh) - 5 * stuh)
        d["tilt"] = ((0, 8, -8, 0)[cast] + 3 * math.sin(t * 5)) * (1 - stuh)
        slast = (.95 if cast in (1, 2) else 0)
        if cast == 0:
            slast = float(k(t, (29.0, 0.), (29.14, 1.)))
        otev = .75 * float(k(uz, (.72, 0.), (.97, 1.))) * (pl or t > 33.4)
        d.update(tvar(t, "J", .85, Udiv=max(.8 * us, otev, .12 + .12 * zv, .95 * stuh), Mrk=max(slast, mrk(t, 27.75, 28.55, 31.0, 32.3), .9 * w(t, 32.88, 33.3, .1, .05) * (t < 33.4)), OboNahoru=max(.4 + .3 * us, stuh), Usmev=.85 * (1 - .5 * us) * (1 - stuh)))
        return d
    sp = hraj(JP, poza, t, lambda t: dict(i=0, s="R", kam=LAP + V((-.03, .0, .125 - .02 * cast)), u=uz, plna=pl))
    # Arnymod se pokaždé přiblíží; ve třetím skoku má tlapku v míse
    KP = [((-.62, -.02, 0), -30), ((-.44, -.16, 0), 32), ((-.30, -.24, 0), 52), ((-.32, -.28, 0), 55)][cast]
    sah = [0, 0, float(k((t * 2.2) % 1, (0, 0.), (.4, 1.), (.7, 1.), (1, 0.))), w(t, 30.9, 31.6, .15, .2) + w(t, 32.95, 40, .2)][cast]
    kocour(lambda t: sedi_na(KP[0], KP[1], t, krk=((0, 10, 14, float(k(t, (33.45, 14.), (33.6, -46.))))[cast], (4, 12, 16, 10)[cast] - 12 * stuh, 0), hl=(0, 0, 0), usi=22 * stuh, Zornice=.5 + .5 * stuh, Usmev=.8 * (1 - stuh), Udiv=.6 * stuh, Mrk=mrk(t, 27.9, 29.4, 31.4),
                             tlapky={"P.L": (.05, -.17 - .16 * sah, .06 + .36 * sah, -30 * sah)} if sah > .01 else None, roll=0), t)
    if cast in (1, 2):
        PATL = [PATLANI[JP]]
    else:
        PATL = [PATLANI[JP]] if cast == 3 else []
    na_hlavu(JP, PATLANI[JP])
    for o in M_ + sp + PATL:
        o.hide_render = False
    p0 = [((.04, -2.36, .82), (.06, 0, .82), 50), ((.12, -2.05, .80), (.04, 0, .76), 50), ((-.30, -1.85, .76), (.02, 0, .74), 50), ((.02, -2.12, .82), (.03, 0, .81), 49)][cast]
    blizi = (t - STR_[cast]) * (.08 if cast in (0, 3) else .18)
    p = V(p0[0]).lerp(V(p0[1]), min(.35, blizi * .35))
    kamera(p, p0[1], p0[2], ruka=.003, t=t)


# ============================================================================ 7) přistižen
def M_dvere(t, x=DX, y=-3.10, yaw=180 + 8, **kw):
    """Marmodl ve dveřích, ruce v bok."""
    b = lambda *p: tuple(tel(x, y, yaw, p))
    n = lambda v: tuple(Rz(yaw) @ V(v))
    d = stoj(MZ, x, y, yaw, bend=2, side=3, L=b(.215, .02, .97), R=b(-.215, .02, .97), Ld=n((-.75, -.55, -.35)), Rd=n((.75, -.55, -.35)), Lp=n((-.4, .3, -.8)), Rp=n((.4, .3, -.8)), Lpole=n((1, .35, 0)), Rpole=n((-1, .35, 0)), pest=(26, 26))
    fr = d["fR"]
    d["fR"] = (*fr[:3], fr[3], -16 * abs(math.sin(t * 7)) ** .7)      # poklepává bačkorou
    d.update(tvar(t, "M", .0, OboNahoru=0, OboDolu=.75, Soustredeni=.55, Mrk=mrk(t, 35.9, 41.0)))
    d.update(kw)
    return d


def J_klin(t, yaw, uz, **kw):
    """Jar na zemi s mísou v klíně, lžíce zůstala ve vzduchu."""
    d = zem(JP, XJ, YJ, yaw, t, L=tuple(LAP + V((.19, .06, .03))), Ld=(-.55, -.75, 0), Lp=(-.7, .1, .5), pest=(20, 30))
    d.update(kw)
    return d


def Z7b(t):
    okoli(t, 3.45)
    lednice(.95)
    jeviste("K", (JP, MZ, A), kocka=(NOCNI,))
    svetla(L_VYPLN=40, L_LEDV=26), rozsviceno()
    svetla(L_CHOD=20)
    hraj(MZ, lambda t: M_dvere(t, hlava=(float(k(t, (34.45, 0.), (34.7, 3.))), 7), tilt=float(k(t, (34.5, 0.), (34.9, -8.), (35.8, -8.), (36.1, 4.)))), t)
    sp = hraj(JP, lambda t: J_klin(t, 0, .8, hlava=(0, -6)), t, lambda t: dict(i=0, s="R", kam=LAP + V((-.03, 0, .085)), u=.8, plna=False))
    kocour(lambda t: sedi_na((-.32, -.28, 0), 40, t, krk=(-42, -4, 0), usi=20, Zornice=1), t)
    for o in misa_na(Matrix.Translation(LAP) @ Rx(-7).to_4x4(), 2) + sp:
        o.hide_render = False
    kamera(k(t, (T7B, (.02, .62, 1.18)), (T7C, (-.02, .30, 1.20), "l")), k(t, (T7B, (-.16, -2.4, 1.10)), (T7C, (-.20, -2.6, 1.20), "l")), k(t, (T7B, 46.), (T7C, 38.)), ruka=.004, t=t)


def Z7c(t):
    okoli(t, 3.46)
    lednice(.95)
    jeviste("K", (JP, A), kocka=(NOCNI,))
    svetla(L_LEDV=24), rozsviceno()
    na_tvar((-.6, -1.7, 1.4), (.15, -.1, .8), 10)
    uz = float(k(t, (36.2, .80), (36.6, .45), (39, .42)))
    nerv = math.sin(t * 9)

    def poza(t):
        us = usta(t, "J")
        ra = puls(t, 37.55, .16, .25, .3)
        return J_klin(t, 0, uz, ramena=6 + 12 * ra, hlava=(float(k(t, (36.3, 0.), (36.9, 5.), (37.5, -6.), (38.3, 3.))), -9), tilt=float(k(t, (36.3, 0.), (36.8, 8.), (37.7, -9.), (38.5, 6.))), bend=14,
                      **tvar(t, "J", .55, Usmev=max(.5 * (1 - us), .95 * w(t, 38.75, 45, .15)), OboNahoru=.95, Mrk=mrk(t, 36.5, 36.75, 37.9, 38.85, 39.05), PohledL=.8 * w(t, 37.2, 37.6, .1), PohledP=.8 * w(t, 38.2, 38.6, .1)))
    sp = hraj(JP, poza, t, lambda t: dict(i=0, s="R", kam=LAP + V((-.03, 0, .085)), u=uz, plna=False))
    na_hlavu(JP, PATLANI[JP])
    ta = 1 - float(k(t, (36.6, 0.), (38.4, 1.)))               # tlapka se nenápadně vrací z mísy
    kocour(lambda t: sedi_na((-.32, -.28, 0), 55 - 30 * (1 - ta), t, krk=(-46 + 20 * (1 - ta), -8, 0), usi=20 * ta, Zornice=1 - .4 * (1 - ta), tlapky={"P.L": (.05, -.17 - .16 * ta, .06 + .36 * ta, -30 * ta)} if ta > .02 else None, PohledP=.6), t)
    for o in misa_na(Matrix.Translation(LAP) @ Rx(-7).to_4x4(), 2) + sp + [PATLANI[JP]]:
        o.hide_render = False
    kamera(k(t, (T7C, (-.02, -1.62, .90)), (T8, (.02, -1.42, .90), "l")), k(t, (T7C, (.04, 0, .82)), (T8, (.05, 0, .84), "l")), 42, roll=float(k(t, (36.2, 0.), (39, 2.))), ruka=.004, t=t)


# ============================================================================ 8) souboj
def Z8(t):
    okoli(t, 3.47)
    lednice(.95)
    rozsviceno(), svetla(L_LEDV=24)
    if t < T8B or t >= T8C + 0 and t >= T8D:
        jeviste("K", (MZ,))
    elif t < T8C:
        jeviste("K", (JP,))
    else:
        jeviste("K", (A,), kocka=(NOCNI,))
    if t < T8B:                                                # oči Marmodl
        hraj(MZ, lambda t: M_dvere(t, hlava=(0, 6), Soustredeni=.9, OboDolu=.9, Mrk=.05), t)
        c = MZ.bod("head", (0, -.12, 1.595))
        kamera(c + V((.02, k(t, (T8, 1.05), (T8B, .84), "l") if False else float(k(t, (T8, 1.05), (T8B, .86, "l"))), -.02)), c, 17, ruka=.001, t=t)
    elif t < T8C:                                              # oči Jara
        hraj(JP, lambda t: J_klin(t, 0, 0, hlava=(0, -8), Soustredeni=.25, OboNahoru=.7, Mrk=.18 + .5 * puls(t, 40.75, .04, .03, .06), PohledL=.35 * math.sin(t * 40) ** 2), t)
        na_hlavu(JP, PATLANI[JP])
        PATLANI[JP].hide_render = False
        c = JP.bod("head", (0, -.12, 1.705))
        kamera(c + V((-.02, -float(k(t, (T8B, 1.05), (T8C, .86, "l"))), .02)), c, 17, ruka=.001, t=t)
    elif t < T8D:                                              # Arnymod kouká střídavě na oba
        kocour(lambda t: sedi_na((-.32, -.28, 0), 0, t, hl=(0, 0, 0), PohledL=float(k(t, (41.1, 0.), (41.18, 1.), (41.40, 1.), (41.48, 0.))), PohledP=float(k(t, (41.40, 0.), (41.48, 1.), (41.9, 1.))), Zornice=.5, Usmev=0), t)
        kamera((-.32, -1.42, .52), (-.32, -.45, .50), 24, ruka=.001, t=t)
    else:                                                      # tasí lžíci
        tas = float(k(t, (T_LZICE - .10, 0.), (T_LZICE + .16, 1., "o")))
        uh = float(k(t, (42.75, 0.), (42.95, 1.)))

        def poza(t):
            d = M_dvere(t)
            b = lambda *p: V(tel(DX, -3.10, 188, p))
            n = lambda v: V(Rz(188) @ V(v))
            pr = math.sin(t * 24) * .006
            KAP, VEN, VZ = b(-.25, -.27, .92 + pr), b(-.17, -.24, .90), b(-.37, -.40, 1.22)
            do = w(t, T_LZICE - .22, T_LZICE - .08, .10, .02)      # hrábne do kapsy
            d.update(R=tuple(KAP.lerp(VEN, max(do, float(t > T_LZICE - .10) * (1 - tas))).lerp(VZ, tas)), Rd=tuple(n((.1, -.2, -1)).lerp(n((.30, -.45, .75)), tas)), Rp=tuple(n((.8, .5, 0)).lerp(n((.6, .6, .2)), tas)), Rpole=tuple(n((-1, .5, -.4))), pest=(26, 4 + 10 * abs(math.sin(t * 9)) * (1 - tas) + 40 * tas))
            us = usta(t, "M")
            d.update(tvar(t, "M", .85 * uh, OboNahoru=.55 * uh, OboDolu=.75 * (1 - uh), Soustredeni=.6 * (1 - uh), Mrk=max(mrk(t, 44.55), .22 * (1 - uh))))
            d["hlava"], d["tilt"] = (0, float(k(t, (42.7, 6.), (43.0, 3.)))), float(k(t, (42.9, 0.), (43.2, -9.), (44.1, 5.)))
            return d
        hraj(MZ, poza, t)
        if tas > .12:
            for o in lzice_do(1, MZ.dlan(".R"), V((.22, .20, 1)), (0, 1, .1), plna=False):
                o.hide_render = False
        ruk = w(t, 0, 42.34, .1, .28)
        kamera(V((-.30, -1.28, 1.02)).lerp(V((.02, -2.16, .92)), ruk), V((-.20, -3.1, 1.20)).lerp(V((-.13, -3.1, .86)), ruk), 46 - 12 * ruk, roll=dozniva(t, T_LZICE + .1, 1.2, 7, 7), ruka=.003, t=t)


# ============================================================================ 9) společná noční svačina
STX, STY, STH = .0, -.52, .09
NAD = V((STX, STY, STH + .001))


def Z9(t):
    okoli(t, 3.75)
    lednice(.95)
    druhy = t >= T9B
    jeviste("K", (JP, MZ, A), [STOLI], kocka=(NOCNI,))
    svetla(L_VYPLN2=26, L_VYPLN=50, L_LEDV=30)
    na_tvar((-.2, -2.3, 1.7), (0, -.1, .7), 30)
    STOLI.matrix_world = Matrix.Translation((STX, STY, 0)) @ Matrix.Diagonal((1, 1, STH, 1))
    M_ = misa_na(Matrix.Translation(NAD), 3 if druhy else 2)
    XA, XM_ = .35, -.34
    SR = ZAC[10]
    us = usta(t, "J")
    # Jar: ruka na srdce → lžící k divákovi → „jednu jedinou“ → kousne si
    uJ = float(k(t, (T9, .0), (46.2, 0.), (46.55, .55), (53.0, .55), (53.55, .55)))
    srd = w(t, SR - .05, 46.75, .22, .3)
    jed = w(t, SR + 5.7, SR + 7.2, .2, .25)

    def jar(t):
        d = zem(JP, XA, -.06, -12, t, bend=20, fR=(*tel(XA, -.06, -12, (.02, -.44, .115)), -40, -14), fL=(*tel(XA, -.06, -12, (.36, -.46, .115)), 18, -14))
        n = lambda v: V(Rz(-12) @ V(v))
        b = lambda *p: V(tel(XA, -.06, -12, p))
        L0, L1, L2 = b(-.10, -.30, .55), b(-.02, -.20, .66), b(-.22, -.34, .92)
        d.update(R=tuple(L0.lerp(L1, srd).lerp(L2, jed)), Rd=tuple(n((.55, -.75, -.25)).lerp(n((.95, .0, .25)), srd).lerp(n((.1, -.1, 1)), jed)), Rp=tuple(n((0, 0, -1)).lerp(n((0, 1, 0)), srd).lerp(n((0, -1, 0)), jed)), Rpole=tuple(n((-.9, .1, -.5))), pest=(30, 20 - 8 * srd + 62 * jed), prst=("R", jed))
        d["hlava"] = tuple(k(t, (T9, (12, 2)), (46.4, (12, 0)), (46.9, (14, -2)), (48.2, (4, 2)), (49.3, (16, -2)), (50.6, (8, -4)), (52.2, (14, 0)), (53.6, (12, 0))))
        d["tilt"] = float(k(t, (T9, 0.), (45.4, -7.), (46.6, 4.), (48.3, -5.), (49.6, 6.), (51.2, -4.), (52.4, 5.), (53.8, -6.)))
        d.update(tvar(t, "J", .7, OboNahoru=.35 + .4 * us + .2 * jed, Mrk=max(mrk(t, 47.0, 49.0, 51.6, 53.9), .95 * w(t, 45.45, 46.2, .15, .15))))
        return d

    def uM_(t):
        if 51.3 < t:                                           # na „jedinou lžičku“ má Marmodl vrchovatou nálož
            return float(k(t, (51.3, .0), (51.75, .5), (52.75, .5), (53.2, 1.), (53.55, 1.), (54.0, .3))), t < 53.45
        return jedli(t, 1.55, .3)

    def mar(t):
        d = zem(MZ, XM_, -.06, 12, t, bend=18, L=tuple(tel(XM_, -.06, 12, (.13, -.27, .50))), Ld=(-.55, -.75, -.25), fL=(*tel(XM_, -.06, 12, (-.02, -.42, .115)), 40, -14), fR=(*tel(XM_, -.06, 12, (-.34, -.44, .115)), -18, -14))
        u, pl = uM_(t)
        pok = w(t, 51.7, 52.75, .2, .2)
        d["hlava"] = tuple(k(t, (T9, (-10, 8)), (47.2, (-10, 6)), (47.7, (-34, 0)), (48.8, (-34, 0)), (49.3, (-10, 8)), (51.6, (-10, 4)), (52.0, (-12, -4)), (52.8, (-12, -2)), (54, (-10, 4))))
        d["tilt"] = float(k(t, (T9, 0.), (47.7, 7.), (49.3, 0.), (51.9, 8.), (53, 0.)))
        zv = max(0, math.sin(t * 13)) * .2
        d.update(Usmev=.8 * (1 - .5 * (u > .8)), Udiv=max(.8 * float(k(u, (.75, 0.), (.97, 1.))) * pl, zv * (u < .5)), OboNahoru=.2 + .7 * pok, Mrk=max(mrk(t, 46.3, 48.4, 50.7), .9 * (u > .9)))
        return d
    s1 = hraj(JP, jar, t, lambda t: dict(i=0, s="L", kam=NAD + V((.05, .02, .10)), u=uJ, plna=t > 46.3))
    s2 = hraj(MZ, mar, t, lambda t: dict(i=1, s="R", kam=NAD + V((-.05, .02, .10)), u=uM_(t)[0], plna=uM_(t)[1]))
    cu, cp = jedli(t, 1.3, .9)
    zv = w(t, 52.0, 53.2, .2, .25)
    kocour(lambda t: sedi_na((STX, -.10, .13), 0, t, krk=(0, float(k(t, (T9, 8.), (52.0, 8.), (52.2, -8.), (53.3, -8.), (53.6, 8.))) + 16 * (1 - cu) * (1 - zv), 0), hl=(float(k(t, (47.4, 0.), (47.8, 20.), (48.6, 20.), (49, 0.))), 0, 6 * math.sin(t * 2)), Usmev=.9, Zornice=.5, Mrk=max(mrk(t, 46.8, 50.2), .9 * (cu < .1) * (1 - zv)),
                             tlapky={"P.L": (.06, -.20 - .06 * zv, .05 + .40 * max(zv, .75 * (1 - cu)), -20)}), t)
    ps = [PATLANI[JP], PATLANI[MZ]] if druhy else [PATLANI[JP]]
    na_hlavu(JP, PATLANI[JP]), na_hlavu(MZ, PATLANI[MZ])
    for o in M_ + s1 + s2 + ps:
        o.hide_render = False
    if druhy:
        kamera(k(t, (T9B, (.34, -2.30, 1.02)), (T10, (.18, -2.02, .94), "l")), k(t, (T9B, (.04, -.1, .62)), (T10, (.02, -.1, .64), "l")), 48, ruka=.003, t=t)
    else:
        kamera(k(t, (T9, (-.08, -2.80, .88)), (T9B, (-.03, -2.40, .84), "l")), k(t, (T9, (.0, 0, .66)), (T9B, (.01, 0, .66), "l")), 48, ruka=.003, t=t)


# ============================================================================ 10) přiznejte se!
def Z10(t):
    okoli(t, 4.4)
    u = float(k(t, (T10, .95), (T_KONEC, .95), (58.84, 0., "i"), (T_KUK, 0.), (T_KUK + .18, .32, "o"), (59.74, .32), (60.02, .02, "i")))
    lednice(u)
    zav = t > 58.83                                            # po zavření zůstane jen Arnymod
    jeviste("K", (A,) if zav else (JP, MZ, A), [STOLI, TALIR], kocka=(MISA_C,), z_lednice=True)
    svetla(L_VYPLN2=10)
    TALIR.matrix_world = Matrix.Translation((.36, 1.04, .746))
    XA, XM_ = .74, .27
    uk = w(t, 56.10, 58.0, .18, .2)                            # lžíce míří na diváka
    us = usta(t, "J")

    def jar(t):
        d = stoj(JP, XA, -.02, 190, hip=(XA, -.02, .80), pitch=8, bend=26)
        n = lambda v: V(Rz(190) @ V(v))
        b = lambda *p: V(tel(XA, -.02, 190, p))
        za = float(k(t, (58.05, 0.), (T_KONEC - .05, 1.)))
        kl = klika(u) + V((.02, -.06, 0))
        R0 = b(-.30, -.20, .92)
        d.update(L=tuple(b(.12, -.33, .98).lerp(b(.05, -.46, 1.13), uk)), Ld=tuple(n((-.2, -.7, .5)).lerp(n((-.15, -1, .15)), uk)), Lp=tuple(n((-1, 0, 0))), Lpole=tuple(n((.9, .2, -.6))), pest=(42, 26), R=tuple(R0.lerp(kl, za)), Rd=tuple(n((0, -.9, -.2))), Rp=(-1, 0, -.2))
        d["hlava"] = tuple(k(t, (T10, (0, -12)), (55.6, (6, -12)), (56.2, (0, -14)), (57.6, (0, -14)), (57.9, (28, -4)), (58.2, (28, -4)), (58.5, (0, -8))))
        d["tilt"] = float(k(t, (T10, 0.), (54.8, -8.), (55.8, 5.), (56.3, 0.), (57.4, 7.)))
        d.update(tvar(t, "J", .75, OboNahoru=.4 + .5 * uk * (1 - us) + .2 * us, Mrk=max(mrk(t, 55.3, 57.3), 0), Soustredeni=.35 * uk * (1 - us)))
        return d

    def mar(t):
        d = stoj(MZ, XM_, .0, 170, hip=(XM_, .0, .80), pitch=7, bend=22)
        n = lambda v: V(Rz(170) @ V(v))
        b = lambda *p: V(tel(XM_, .0, 170, p))
        d.update(R=tuple(b(-.11, -.31, .92).lerp(b(-.03, -.42, 1.05), uk)), Rd=tuple(n((.2, -.7, .5)).lerp(n((.12, -1, .15)), uk)), Rp=tuple(n((1, 0, 0))), Rpole=tuple(n((-.9, .2, -.6))), pest=(26, 42), L=tuple(b(.24, -.22, .82)))
        d["hlava"] = tuple(k(t, (T10, (4, -10)), (56.2, (0, -12)), (57.7, (0, -12)), (58.0, (-26, -4)), (59, (-26, -4))))
        d["tilt"] = float(k(t, (T10, 5.), (56.0, 5.), (56.4, -6.), (57.6, -6.)))
        d.update(Usmev=.85, OboNahoru=.3 + .6 * uk, Mrk=mrk(t, 55.0, 56.6, 57.9), Udiv=.12)
        return d
    STOLI.matrix_world = Matrix.Translation((.50, .20, 0)) @ Matrix.Diagonal((1.05, 1.05, .44, 1))
    if zav:                                                    # tlapka pro řízek
        sa = float(k(t, (T_KUK + .12, 0.), (T_KUK + .34, .72, "o"), (T_KUK + .46, .72), (T_KUK + .56, 1.), (T_KUK + .82, -.1, "i")))
        ma = t > T_KUK + .55
        p = V((-.02, .24, .44)).lerp(V((.17, .55, .44)), sa)
        kocour(lambda t: dict(kde=p, yaw=150, akce=("Idle", 1), krk=(0, 10 + 14 * max(0, sa - .72) / .28, 0), Zornice=1, Usmev=.8, usi=-4, mavni=(10, t * 9)), t)
        RIZEK.matrix_world = Matrix.Translation(p + Rz(150) @ V((0, -.275, .375))) @ Rz(60).to_4x4() @ Rx(20).to_4x4()
        RIZEK.hide_render = not ma
    else:
        kocour(lambda t: sedi_na((.50, .20, .441), 180, t, krk=(float(k(t, (T10, 0.), (55.4, 14.), (56.1, 0.))), -8, 0), hl=(0, 0, float(k(t, (T10, 0.), (55.2, 9.), (56.2, 0.), (57.0, -10.), (58.2, 0.)))), Zornice=.6, Usmev=1, Mrk=mrk(t, 55.6, 57.1)), t)
        hraj(JP, jar, t), hraj(MZ, mar, t)
        L_ = lzice_do(0, JP.dlan(".L"), V((.10, .25, 1)).lerp(V((-.05, 1, .42)), uk), V((0, 1, 0)).lerp(V((0, -.2, 1)), uk), plna=False) + lzice_do(1, MZ.dlan(".R"), V((-.10, .25, 1)).lerp(V((.05, 1, .42)), uk), V((0, 1, 0)).lerp(V((0, -.2, 1)), uk), plna=False)
        na_hlavu(JP, PATLANI[JP]), na_hlavu(MZ, PATLANI[MZ])
        for o in L_ + [PATLANI[JP], PATLANI[MZ]]:
            o.hide_render = False
    kamera(k(t, (T10, (.50, 1.34, 1.06)), (57.8, (.50, 1.27, 1.06), "l"), (58.8, (.50, 1.36, 1.04)), (T_KUK, (.60, 1.38, 1.04)), (60, (.60, 1.38, 1.04))), k(t, (T10, (.50, .2, 1.10)), (58, (.50, .2, 1.10)), (58.8, (.50, .2, 1.12)), (T_KUK, (.30, .5, .92)), (60, (.30, .5, .92))), 70, ruka=.003, t=t)


ZABERY = [(-1, T2, Z1), (T2, T2B, Z2), (T2B, T3, Z2b), (T3, T4, Z3), (T4, T4B, Z4), (T4B, T4C, Z4b), (T4C, T5, Z4c), (T5, T6, Z5), (T6, T7B, Z6), (T7B, T7C, Z7b), (T7C, T8, Z7c), (T8, T9, Z8), (T9, T10, Z9), (T10, 99, Z10)]


def nastav(t):
    """Celý stav scény v čase t."""
    next(f for a, b, f in ZABERY if a <= t < b)(t)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
