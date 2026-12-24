"""
„Seznam přání“ – YouTube Short 9:16, 60 s, 24 sn./s. Velký Jaramod (Jarpos), malej Jaramod, Marmodl, Arnymod a siluety mamky, babičky a dědy.

Spuštění:  blender -b --factory-startup -P prani_modely.py -- kluk | mamka | babicka | deda     postaví postavy (jednou)
           blender -b --factory-startup -P prani_scena.py -- render 0 4                          vyrenderuje každý 4. snímek od 0. (díly lze pustit souběžně)
           blender -b --factory-startup -P prani_scena.py -- obrazek                             vyfotí rodinu do rámečku (prani_textury/obrazek.png)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=60 (procenta z 1080×1920)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prani_svet import *          # noqa: E402,F403 – oba pokoje, herci, rekvizity

# začátky vět; J = velký Jaramod (i jako vypravěč), K = malej Jaramod, M = Marmodl
ZAC = [0.30, 5.00, 8.80, 12.95, 20.55, 29.40, 37.20, 42.00, 49.00]
KDO = "JJKJJJJJM"
T2, T3, T3B, T4, T5, T6, T7, T8 = 4.90, 12.50, 16.95, 20.50, 29.20, 36.80, 41.80, 48.90      # střihy
T_ROLE, T_KAT, T_PLNO, T_BUM, T_VEN = 2.95, 8.00, 11.60, 11.98, 12.88         # seznam sjede z klína; katalog vybuchne; zasypaný; míč na čepici; velký Jaramod se vynoří
T_PRSK, T_ROZP, T_VIKO, T_CELEK = 26.55, 34.15, 51.92, 53.55                   # děda zapálí prskavku; siluety se rozplynou; Arnymod vyletí z krabice; střih na celek


def nacti_usta():
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "JKM"}
    for i, (z_, c) in enumerate(zip(ZAC, KDO)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/prani_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        n0 = round(z_ * FPS)
        u[c][n0:n0 + len(e)] = np.minimum(1, e / max(e.max() * .6, 1e-6))[:len(u[c]) - n0]
    return u


VS.USTA = nacti_usta()
G = 9.81
MIC = kus("mic", (0, 0, 0))
REKV.append(MIC)
DVE = kus("medved", (0, 0, 0)), kus("robot", (0, 0, 0))
REKV += DVE


def svetla(**kw):
    for n, e in kw.items():
        globals()[n].data.energy = float(e)


def beh(t, t0, t1, a, b, skok=.055, krok=70):
    """Arnymod běží z a do b: poloha, natočení a cval."""
    a, b = V(a), V(b)
    u = float(k(t, (t0, 0.), (t1, 1.)))
    f = (t - t0) * 3.4
    p = a.lerp(b, u) + V((0, 0, skok * abs(math.sin(math.pi * f)) if t0 < t < t1 else 0))
    return dict(kde=p, yaw=math.degrees(math.atan2(b.x - a.x, a.y - b.y)), pitch=9 * math.sin(2 * math.pi * f + .6) if t0 < t < t1 else 0, akce=("Walk", 1 + (t * krok) % 24), mavni=(12, t * 13), usi=14, Zornice=.9, Usmev=.7)


# ============================================================================ 1) seznam přání se rozkutálí po pokoji, Arnymod za ním
XJ1 = .14


def role(t):
    """Spodek role: na klíně → sklouzne → spadne → kutálí se ke kameře."""
    x = float(k(t, (T_ROLE, XJ1 + .22), (3.4, XJ1 + .18), (4.0, .12), (4.9, .02)))
    y = float(k(t, (T_ROLE, -.27), (3.08, -.43, "i"), (3.42, -.68, "l"), (4.95, -2.62, "o")))
    pad = max(0., t - 3.08)
    zem = float(k(y, (-2.14, .003), (-2.04, .026)))             # koberec je o kousek výš než parkety
    z_ = max(zem, float(k(t, (T_ROLE, .665), (3.08, .64))) - .5 * G * pad * pad)
    if t > 3.43:
        z_ += .10 * max(0, math.sin(min(1, (t - 3.43) / .24) * math.pi))
    return V((x, y, z_)), float(k(t, (3.08, .078), (4.9, .052)))


def pas(t, ruka):
    p, r_ = role(t)
    h_ = V(ruka)
    if t < 3.43:                                               # visí z ruky na klín (a za chvíli i pod ním)
        q = [h_, h_ + V((-.01, -.035, -.10)), (h_ + p) / 2 + V((0, -.05, 0)), p + V((0, -.01, 2 * r_)) if t < T_ROLE + .06 else p + V((0, .02, .02))]
    else:
        q = [h_, h_ + V((-.01, -.04, -.10)), V((h_.x - .02, -.44, .70)), V((h_.x - .04, -.47, .22)), V((h_.x - .06, -.55, .045)), V((h_.x - .08, -.64, .030))]
        n = 14
        for i in range(1, n + 1):
            y = -.64 + (p.y + .64) * i / n
            q.append(V((h_.x - .08 + (p.x - h_.x + .08) * i / n + 0.05 * math.sin(y * 4.2) * math.sin(math.pi * i / n), y, .004 + float(k(y, (-2.14, .003), (-2.04, .026))) + .022 * abs(math.sin(y * 7 + t * 2)) * math.sin(math.pi * i / n))))
    B = []
    for a, b in zip(q, q[1:]):
        B += [V(a).lerp(V(b), j / 4) for j in range(4)]
    B.append(V(q[-1]))
    B = np.array([tuple(b) for b in B])
    B[1:-1] = (B[:-2] + 2 * B[1:-1] + B[2:]) / 4
    seznam(B, lambda u: np.array((1, 0, 0)), r_, -float(k(t, (T_ROLE, 0.), (4.95, 38.))))


def J_1(t):
    r_, _ = role(t)
    cuk = puls(t, T_ROLE - .03, .06, .05, .2)
    ruka = (XJ1 + .30, -.33, 1.27 - .05 * cuk)
    z0 = sedi(J, XJ1, t, L=ruka, Ld=(-.45, -.45, .75), Lp=(-.4, .8, .3), Lpole=(.9, .1, -.8), pest=(38, 20), bend=5)
    uk = sedi(J, XJ1, t, L=ruka, Ld=(-.45, -.45, .75), Lp=(-.4, .8, .3), Lpole=(.9, .1, -.8), pest=(38, 6), R=(XJ1 - .12, -.38, .98), Rd=(.75, -.35, .35), Rp=(.1, -.5, .85), bend=8)
    chn = sedi(J, XJ1, t, L=(XJ1 + .30, -.42, 1.16), Ld=(-.2, -.7, .5), Lp=(-.4, .6, .3), Lpole=(.9, .1, -.8), pest=(38, 4), R=(XJ1 + .02, -.58, .72), Rd=(.3, -.9, -.2), Rp=(.4, 0, -.9), bend=27, twist=8)
    vz = sedi(J, XJ1, t, L=(XJ1 + .31, -.36, 1.22), Ld=(-.3, -.5, .7), Lp=(-.4, .8, .3), Lpole=(.9, .1, -.8), pest=(38, 4), R=(XJ1 - .30, -.26, 1.02), Rd=(-.6, -.3, .7), Rp=(.1, -.6, .8), bend=4, ramena=8)
    d = smes(smes(smes(z0, uk, w(t, .55, 2.75, .22)), chn, w(t, T_ROLE + .08, 3.62, .16, .24)), vz, w(t, 3.70, 9, .24))
    d["hlava"] = tuple(k(t, (0, (4, -2)), (.6, (-3, -4)), (1.4, (3, 0)), (1.9, (16, 4)), (2.6, (6, -2)), (T_ROLE, (6, 0)), (3.12, (12, 26)), (3.60, (0, 20)), (3.95, (-2, 6)), (5, (-2, 8))))
    d["tilt"] = float(k(t, (0, 0.), (.6, 6.), (1.9, -4.), (2.8, 3.), (3.1, 0.), (3.9, 8.)))
    u = usta(t, "J")
    lek = w(t, T_ROLE, 3.62, .08, .2)
    d.update(Usmev=.9 * (1 - .45 * u) * (1 - lek), Udiv=max(.75 * u, .8 * lek), OboNahoru=max(.25 + .35 * u, lek), Mrk=mrk(t, .9, 2.2, 3.75))
    return d


def A_1(t):
    P0 = V((XJ1 - .56, .05, SED_Z))
    if t < 3.38:
        hl_ = tuple(k(t, (0, (24, 0, 0)), (1.0, (24, -6, 8)), (2.3, (30, -4, 0)), (T_ROLE + .06, (30, 0, 0)), (T_ROLE + .18, (34, 22, 0)), (3.3, (14, 26, 0))))
        n = float(k(t, (3.12, 0.), (3.34, 1.)))
        return dict(kde=P0 + V((0, .03 * n, 0)), yaw=20 * n, akce=("Sed", 60), mix=("Idle", 1, n), krk=(hl_[0] * .5, hl_[1] - 8 * n, 0), hl=(hl_[0] * .5, 0, hl_[2]), Zornice=float(k(t, (T_ROLE, .3), (T_ROLE + .15, 1.))), usi=float(k(t, (T_ROLE, 0.), (T_ROLE + .1, -10.), (3.3, 18.))), Usmev=.5, Mrk=mrk(t, 1.2, 2.5), mavni=(9, t * 5))
    P1 = V((.02, -.95, .03))
    if t < 3.80:
        u = (t - 3.38) / .42
        return dict(kde=oblouk(t, 3.38, 3.80, P0 + V((0, .03, 0)), P1), yaw=20 + 4 * u, pitch=float(k(u, (0, -20.), (1, 16.))), akce=("Idle", 1), usi=26, Zornice=1, Udiv=.7, mavni=(14, t * 9),
                    tlapky={"P.L": (.05, -.30, .16), "P.R": (-.05, -.30, .16), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})
    P2 = V((.05, -1.95, .03))
    if t < 4.42:
        d = beh(t, 3.80, 4.42, P1, P2, .07, 95)
        d.update(Udiv=.5, Zornice=1)
        return d
    r_, _ = role(4.80)
    u = min(1, (t - 4.42) / .36)
    P3 = V((r_.x + .02, r_.y + .30, .05))
    if u < 1:
        return dict(kde=oblouk(t, 4.42, 4.78, P2, P3), yaw=-2, pitch=float(k(u, (0, -24.), (1, 14.))), akce=("Idle", 1), usi=30, Zornice=1, Udiv=1, mavni=(14, t * 9), tlapky={"P.L": (.07, -.30, .20), "P.R": (-.07, -.30, .20), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})
    return dict(kde=P3 + V((0, -.25 * (t - 4.78), 0)), yaw=-2, pitch=14, akce=("Idle", 1), usi=30, Zornice=1, Udiv=1, mavni=(14, t * 9), tlapky={"P.L": (.07, -.28, .13), "P.R": (-.07, -.28, .13)})


def Z1(t):
    okoli(t)
    jeviste("A", (J, A), (PAS, ROLE))
    svetla(L_KLIC=185, L_VYPLN=42, L_DVERE=0)
    stul(.98, -.10, t, 3.)
    hraj(J, J_1, t), kocour(A_1, t)
    pas(t, J.dlan(".L") + V((-.01, -.012, .035)))
    kamera(k(t, (0, (.20, -2.42, 1.20)), (2.75, (.22, -2.12, 1.19), "l"), (3.42, (.16, -3.70, .30)), (4.9, (.10, -4.0, .27), "l")), k(t, (0, (.24, 0, 1.10)), (2.75, (.25, 0, 1.13), "l"), (3.36, (.10, -.9, .52)), (4.9, (.08, -1.5, .40))), k(t, (2.8, 39.), (3.4, 43.)), roll=float(k(t, (2.9, 0.), (3.3, -4.), (4.3, 2.))), ruka=.004, t=t)


# ============================================================================ 2) malej Jaramod, katalog a lavina hraček
KY, KZ = -.35, .115
rh = np.random.default_rng(8)
JMENA = list(HR)
HROM = []                                                      # (objekt, kam dopadne vůči klukovi, velikost, natočení, start, doba letu)
N_H = 86
for i in range(N_H):
    h_ = ((i + .5) / N_H) ** 1.25
    s_ = 2 * ((i * .618034) % 1) - 1
    a = -math.pi / 2 + math.pi * math.copysign(abs(s_) ** 1.15, s_)
    rr = max(.205, .74 * math.sqrt(max(0, 1 - h_)) + rh.uniform(-.04, .04))
    cil = V((rr * math.cos(a), rr * math.sin(a) * .92 - .03, .055 + .57 * h_))
    o = kus(JMENA[(i * 7 + i // 10) % len(JMENA)], (0, 0, 0))
    HRACKY.append(o)
    T0 = T_KAT + (i * .012 if i < 16 else .22 + 2.12 * ((i - 16) / (N_H - 16)) ** .9)
    HROM.append((o, cil, rh.uniform(.98, 1.28), [rh.uniform(-55, 55), rh.uniform(-55, 55), rh.uniform(-180, 180)], T0, rh.uniform(1.0, 1.24), rh.uniform(-520, 520, 2)))
VEN = V((0, KY - .47, .05))                                     # odkud hračky tryskají


def lavina(t):
    for o, cil, s, ot, t0, T_, toc in HROM:
        if t < t0:
            o.scale = (0, 0, 0)
            continue
        B = V((0, KY, 0)) + cil
        if t < t0 + T_:
            o.location = oblouk(t, t0, t0 + T_, VEN + V((0 if t0 < T_KAT + .2 else math.copysign(.27, cil.x), 0, 0)), B)       # po prvním výbuchu míjejí jeho obličej
            z_ = t0 + T_ - t
            o.rotation_euler = [rad(ot[0] + toc[0] * z_), rad(ot[1] + toc[1] * z_), rad(ot[2])]
        else:
            u = (t - t0 - T_) / .20
            o.location = B + V((0, 0, .035 * math.sin(math.pi * min(1, u))))
            o.rotation_euler = [rad(q) for q in ot]
        o.scale = (s * min(1, .25 + (t - t0) / .16),) * 3


def sedi_k(t, **kw):
    d = dict(hip=(0, KY, KZ + .004 * math.sin(t * 2.2)), pitch=-5, bend=11, yaw=0, hlava=(0, 0), tilt=0, ramena=0, L=(.165, KY - .20, .26), R=(-.165, KY - .20, .26), Ld=(-.3, -.9, -.1), Rd=(.3, -.9, -.1), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(16, 16),
             fL=(.205, KY - .335, .075, 16, -14), fR=(-.205, KY - .335, .075, -16, -14), kolena=(0, -.5, 1), Lpole=(.7, .3, -.6), Rpole=(-.7, .3, -.6))
    d.update(kw)
    return d


def X_kat(t):
    """Hřbet katalogu: kluk ho drží před sebou, pak ho rozevřený položí na koberec."""
    u = float(k(t, (7.28, 0.), (7.80, 1.)))
    vr = .010 * math.sin(t * 9) * w(t, 6.2, 7.1, .1, .1)
    p = V((vr, KY - .235, .395)).lerp(V((0, KY - .47, .030)), u) + V((0, 0, .05 * math.sin(math.pi * u)))
    return Matrix.Translation(p) @ Matrix.Rotation(rad(-9 + 99 * u), 4, "X"), 26 - 21 * u


def JM_2(t):
    X, _ = X_kat(min(t, 7.80))
    dr = dict(L=tuple(X @ V((.175, .012, -.045))), R=tuple(X @ V((-.175, .012, -.045))), Ld=(-.25, -.55, .8), Rd=(.25, -.55, .8), Lp=(-.75, -.55, .1), Rp=(.75, -.55, .1), pest=(34, 34))
    if t > 7.28:
        dr.update(Ld=(-.1, -.9, .1), Rd=(.1, -.9, .1), bend=11 + 16 * w(t, 7.3, 7.78, .3, .2))
    c = sedi_k(t, **dr)
    uz = sedi_k(t, L=(.30, KY - .10, .52), R=(-.30, KY - .10, .52), Ld=(.4, -.3, .9), Rd=(-.4, -.3, .9), Lp=(0, -1, .1), Rp=(0, -1, .1), pest=(0, 0), bend=-4, pitch=-10)
    f = math.sin(t * 13)
    jo = sedi_k(t, L=(.24, KY - .10, .60 + .03 * f), R=(-.24, KY - .10, .60 - .03 * f), Ld=(.25, -.2, 1), Rd=(-.25, -.2, 1), Lp=(-.2, -1, 0), Rp=(.2, -1, 0), pest=(4, 4), bend=4)
    # tři „Tohle!“ – ukazuje střídavě rukama po hračkách ve vzduchu
    t1 = sedi_k(t, L=(.27, KY - .20, .56), Ld=(.55, -.55, .7), Lp=(.2, -.7, -.7), R=(-.15, KY - .19, .34), pest=(10, 20), side=4, twist=10)
    t2 = sedi_k(t, R=(-.27, KY - .20, .56), Rd=(-.55, -.55, .7), Rp=(-.2, -.7, -.7), L=(.15, KY - .19, .34), pest=(20, 10), side=-4, twist=-10)
    d = smes(c, uz, w(t, 7.98, 20, .10))
    d = smes(d, jo, w(t, 8.36, 20, .16))
    d = smes(d, t1, w(t, 8.80, 9.40, .14, .16))
    d = smes(d, t2, w(t, 9.62, 10.22, .14, .16))
    d["hlava"] = tuple(k(t, (4.9, (-8, 2)), (5.5, (8, 2)), (6.2, (-8, 0)), (6.6, (0, -4)), (7.25, (0, -2)), (7.6, (0, 18)), (7.95, (0, 24)), (8.06, (0, -14)), (8.5, (0, -22)), (8.75, (20, -16)), (9.40, (22, -12)), (9.62, (-20, -16)), (10.2, (-22, -12)), (10.45, (0, -20)), (11.2, (0, -24)), (11.5, (0, 6)), (T_BUM, (0, 6)), (T_BUM + .06, (0, 20)), (T_BUM + .24, (0, 4)), (13, (0, 6))))
    d["tilt"] = float(k(t, (4.9, 5.), (5.6, -5.), (6.4, 5.), (7.2, 0.), (8.8, 7.), (9.6, -7.), (10.4, 0.)))
    u = usta(t, "K")
    d.update(Usmev=.85 * (1 - .4 * u), Udiv=max(.95 * u, w(t, 7.98, 8.7, .05, .2) * .9, .8 * w(t, 10.95, 12, .2)), OboNahoru=max(.55, .5 + .5 * u, w(t, 6.2, 12, .1)), Mrk=mrk(t, 5.3, 6.05, 7.5), PohledL=.8 * w(t, 5.45, 5.95, .06, .06), PohledP=.8 * w(t, 5.0, 5.4, .06, .06))
    return d


KAM_K = ((.02, -3.42, 1.10), (0, KY, .78), 40.)                  # konec záběru: hromada s čepicí (na něj naváže střih na velkého Jaramoda)


def zare_kat(t):
    s = float(k(t, (7.45, 0.), (7.95, .55), (8.03, 2.2), (8.6, 1.1), (10.6, .8), (11.5, 0.)))
    ZAR_K.location, ZAR_K.scale = (0, KY - .42, .42), (.62, 1, .85)
    ZAR_K_S.default_value, ZAR_K_W.default_value = s * .30, t * .8
    L_KAT.location, L_KAT.data.energy = (0, KY - .47, .07), 26 * s
    KAT_EM.default_value = .9 * s


def Z2(t):
    okoli(t)
    jeviste("B", (JM,), [o for o, _ in KAT] + [ZAR_K, L_KAT, MIC] + HRACKY)
    svetla(LB_KLIC=150, LB_VYPLN=36, LB_LAMP=9, LB_STROM=12, LB_ZADA=0, LB_MESIC=14)
    hraj(JM, JM_2, t)
    katalog(*X_kat(t)), zare_kat(t), lavina(t)
    vr = V((.02, KY - .02, .965))                              # opozdilý míč se odrazí od čepice
    MIC.location = oblouk(t, T_BUM - .62, T_BUM, (-.25, KY - .3, 2.6), vr) if t < T_BUM else oblouk(min(t, T_BUM + .62), T_BUM, T_BUM + .62, vr, (.82, KY - .5, .11))
    MIC.rotation_euler, MIC.scale = (0, t * 7, 0), (1.2 if t > T_BUM - .6 else 0,) * 3
    ot = dozniva(t, 8.02, .9, 7, 4) + dozniva(t, T_PLNO, .8, 6, 6)
    kamera(k(t, (4.9, (.10, -2.10, .66)), (7.2, (.04, -1.84, .62), "l"), (7.93, (.02, -1.80, .70)), (8.45, (.05, -3.30, 1.02), "o"), (11.3, (.0, -3.55, 1.12), "l"), (12.5, KAM_K[0])), k(t, (4.9, (0, KY, .42)), (7.2, (0, KY, .45), "l"), (7.93, (0, KY - .06, .40)), (8.45, (0, KY, .86), "o"), (11.3, (0, KY, .82), "l"), (12.5, KAM_K[1])), k(t, (7.9, 36.), (8.4, 45.), (11.3, 43.), (12.5, KAM_K[2])), roll=ot, ruka=.004, t=t)


# ============================================================================ 3) velký Jaramod se vynoří z hraček a najde obrázek
JY = -.95
ZV = 1.36                                                      # hromada kolem dospělého je větší


def sedi_z(t, x=0., y=JY, yaw=0., **kw):
    """Velký Jaramod sedí na koberci; polohy rukou jsou v prostoru těla (vpravo +x, dopředu −y, výška)."""
    P = lambda q: tuple(tel(x, y, yaw, q))
    d = dict(hip=(x, y, .135 + .003 * math.sin(t * 1.9)), yaw=yaw, pitch=-6, bend=10, hlava=(0, 0), tilt=0, ramena=0, L=(.26, -.32, .42), R=(-.26, -.32, .42), Ld=(-.3, -.9, -.1), Rd=(.3, -.9, -.1), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(18, 18),
             fL=(.20, -.60, .12, 14, 0), fR=(-.20, -.56, .12, -14, 0), kolena=(0, -.4, 1), Lpole=(.8, .3, -.7), Rpole=(-.8, .3, -.7))
    d.update(kw)
    for n in ("L", "R"):
        d[n] = P(d[n])
    for n in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena"):
        d[n] = tuple(Rz(yaw) @ V(d[n]))
    for n in ("fL", "fR"):
        d[n] = (*P(d[n][:3]), d[n][3] + yaw, d[n][4])
    return d


def J_3(t):
    vy = float(k(t, (T_VEN, 0.), (T_VEN + .22, 1., "o")))
    z0 = sedi_z(t, bend=16, pitch=0)
    pr = sedi_z(t, L=(.44, -.18, .92), R=(-.44, -.18, .92), Ld=(.5, -.3, .8), Rd=(-.5, -.3, .8), Lp=(-.1, -1, .2), Rp=(.1, -1, .2), pest=(4, 4), bend=3)
    ja = sedi_z(t, R=(-.09, -.27, .55), Rd=(.80, .1, .30), Rp=(.1, 1, 0), L=(.38, -.30, .52), pest=(14, 10), bend=5)
    dve = sedi_z(t, L=(.33, -.34, .74), R=(-.33, -.34, .74), Ld=(-.1, -.5, .85), Rd=(.1, -.5, .85), Lp=(-.6, 0, .7), Rp=(.6, 0, .7), pest=(34, 34), bend=6)
    hle = sedi_z(t, L=(.24, -.42, .56), R=(.04, -.44, .54), Ld=(-.3, -.7, -.6), Rd=(.2, -.7, -.6), pest=(20, 20), bend=19, twist=10)
    d = smes(z0, pr, w(t, T_VEN, 13.75, .2, .3))
    d = smes(d, ja, w(t, 14.05, 15.25, .22))
    d = smes(d, dve, w(t, 15.42, 16.40, .24, .2))
    d = smes(d, hle, w(t, 16.46, 20, .28))
    d["hip"] = (d["hip"][0], d["hip"][1], d["hip"][2] + .03 * puls(t, T_VEN + .08, .10, .02, .16))
    d["hlava"] = tuple(k(t, (T_VEN, (0, 14)), (T_VEN + .20, (0, -8)), (13.4, (0, -2)), (13.65, (-14, 0)), (13.95, (12, 0)), (14.2, (0, -2)), (15.35, (0, 0)), (15.55, (24, 4)), (15.95, (26, 4)), (16.12, (-24, 4)), (16.42, (-22, 4)), (16.7, (10, 14)), (17, (10, 16))))
    d["tilt"] = float(k(t, (12.9, 0.), (13.2, 6.), (14.1, -4.), (15.3, -4.), (15.6, 5.), (16.15, -5.), (16.7, 0.)))
    u = usta(t, "J")
    d.update(Usmev=.8 * (1 - .4 * u) * float(k(t, (T_VEN + .1, .2), (13.5, 1.))), Udiv=max(.75 * u, .8 * w(t, T_VEN, 13.05, .06, .1)), OboNahoru=max(.3 + .35 * u, w(t, T_VEN, 13.6, .08, .3)), Mrk=max(mrk(t, 13.75, 14.6, 16.2), .9 * w(t, 12.4, T_VEN + .02, .01, .08)))
    return d


def hromada_A(t, plocha=None):
    """Stejná hromada kolem velkého Jaramoda; při vynoření se hračky svezou. plocha = 0–1: rozházené po koberci."""
    for i, (o, cil, s, ot, *_r) in enumerate(HROM):
        q = V((cil.x * ZV, cil.y * ZV, .06 + (cil.z - .055) * 1.34))
        rr = math.hypot(q.x, q.y)
        a = math.atan2(q.y, q.x)
        r2 = max(rr + .10 * min(1, q.z / .5), .56)
        q2 = V((r2 * math.cos(a), r2 * math.sin(a), min(q.z, .10 + .55 * max(0, 1.02 - r2) + .03 * (i % 3))))
        t0 = T_VEN + .02 + .10 * (1 - q.z)
        if t < t0 or (q2 - q).length < .03:
            p = q
        elif t < t0 + .46:
            p = oblouk(t, t0, t0 + .46, q, q2)
        else:
            p = q2
        tl = 0 if t < t0 else min(1, (t - t0) / .46) * (q2 - q).length * 260
        o.location, o.rotation_euler, o.scale = V((0, JY, 0)) + p, (rad(ot[0] + tl), rad(ot[1] + tl * .6), rad(ot[2])), (s * 1.30,) * 3


def rozhazene(t, vynech=lambda p: False):
    """Pár hraček na koberci a na podlaze (zbytek už je uklizený)."""
    for i, (o, cil, s, ot, *_r) in enumerate(HROM):
        a, rr = i * 2.4, .62 + .62 * ((i * .37) % 1)
        p = V((rr * math.cos(a) * 1.05, -1.0 + rr * math.sin(a) * .85, .115 * s))
        if i > 17 or vynech(p):
            o.scale = (0, 0, 0)
            continue
        z_ = {"medved": .11, "raketa": .122, "robot": .105, "vlacek": .082, "vagon": .062, "auto": .058, "mic": .072, "buben": .052, "kostky": .071, "letadlo": .067}[JMENA[(i * 7 + i // 10) % len(JMENA)]]
        o.location, o.rotation_euler, o.scale = (p.x, p.y, .024 + z_ * 1.3), (0, 0, rad(ot[2])), (1.3,) * 3


def A_3(t):
    """Arnymod honí míč po opěradle gauče (při otázce pro diváky ještě jednou)."""
    t -= 28.6 if t > 40 else 0
    if t < 14.55:
        return dict(kde=(-3, 0, 0), akce=("Idle", 1))
    if t < 15.85:
        d = beh(t, 14.55, 15.85, (-1.05, .50, .865), (.92, .50, .865), .05, 95)
        d["yaw"] = 90
        return d
    return dict(kde=(.92, .50, .865), yaw=90 - 80 * float(k(t, (15.85, 0.), (16.1, 1.))), akce=("Idle", 1), krk=(0, 10, 0), Zornice=.8, Usmev=.8, mavni=(10, t * 6))


def mic_oper(t):
    """Míč skáče po opěradle před Arnymodem a na konci spadne na zem."""
    MIC.scale = (1.3,) * 3
    u = max(0, t - 14.35)
    MIC.location, MIC.rotation_euler = (-.95 + 1.55 * u, .50, .865 + .085 + .17 * abs(math.sin(u * 4.6))) if t < 15.75 else (1.22, .50 - .5 * (t - 15.75), max(.10, .95 - .5 * G * (t - 15.75) ** 2)), (0, u * 9, 0)
    if t < 14.35:
        MIC.location = (-4, 0, 0)


def Z3(t):
    okoli(t)
    jeviste("A", (J, A), HRACKY + [MIC, *DVE])
    svetla(L_KLIC=185, L_VYPLN=42, L_DVERE=0)
    stul(1.10, -.35, t, 3.)
    hraj(J, J_3, t), kocour(A_3, t), hromada_A(t)
    dr = float(k(t, (15.46, 0.), (15.58, 1.), (16.42, 1.), (16.54, 0.)))
    for ob, st_, ot in ((DVE[0], ".R", 14), (DVE[1], ".L", -14)):      # „mám dvě děti“: medvěd a robot
        ob.location, ob.rotation_euler, ob.scale = J.dlan(st_) + V((0, -.05, .10)), (0, 0, rad(ot)), (1.25 * dr,) * 3
    mic_oper(t)
    c0 = V(KAM_K[0]) + (V((0, JY, 1.02)) - V((0, KY, .72)))
    a0, b0 = V((0, JY, 1.02)) + (V(KAM_K[0]) - V((0, KY, .72))) * 1.19, V((0, JY, 1.02)) + (V(KAM_K[1]) - V((0, KY, .72))) * 1.19
    kamera(k(t, (12.5, tuple(a0)), (T_VEN, tuple(a0)), (13.3, (.02, -3.85, 1.28)), (16.4, (.0, -3.35, 1.24), "l"), (16.95, (.02, -2.95, 1.20))), k(t, (12.5, tuple(b0)), (T_VEN, tuple(b0)), (13.3, (0, JY, .92)), (16.4, (0, JY, .92), "l"), (16.95, (.03, JY, .80))), 40, ruka=.004, t=t)


# obrázek v rukou: Jaramod sedí čelem ke dveřím dětského pokoje, kouká na něj přes rameno
SX3, SY3, YAW3 = .18, -1.02, -90.


NOR = V((.42, 0, .24)).normalized()                            # obrázek míří k jeho očím – díváme se jimi i my


def zamer(p, n):
    """Matice destičky v bodě p, jejíž líc (−Y) míří ve směru n."""
    y = -V(n).normalized()
    x = y.cross(V((0, 0, 1))).normalized()
    return Matrix.Translation(p) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()


def X_obr(t):
    return zamer(V((SX3 - .52, SY3, .76 + .006 * math.sin(t * 1.6))), NOR)


def J_obr(t, yaw=YAW3):
    X = X_obr(t)
    inv = lambda q: (Rz(yaw).transposed() @ (X @ V(q) - V((SX3, SY3, 0))))
    pal = float(k(t, (17.7, 0.), (18.0, 1.), (18.6, 1.), (18.9, 0.)))      # palcem přejede po skle
    lw_, rw_ = inv((-.118, .050, -.170)), inv((.118, .050, -.170))
    d = sedi_z(t, SX3, SY3, yaw, L=tuple(lw_), R=tuple(rw_), Ld=(.10, -.35, 1), Rd=(-.10, -.35, 1), Lp=(-.15, 1, .35), Rp=(.15, 1, .35), pest=(8 + 14 * pal, 10), bend=0, pitch=-9)
    d["look"] = tuple(X @ V((0, 0, .05)))
    d["tilt"] = float(k(t, (17, -3.), (18.6, 4.)))
    d.update(Usmev=.5, Mrk=mrk(t, 17.4, 18.7), OboNahoru=.35)
    return d


def hop(t):
    """Skoky za míčem v pozadí: poloha, fáze skoku a směr."""
    n, f = divmod((t - 16.86) / .82, 1)
    y0, y1 = (-1.62, -.55) if n % 2 else (-.55, -1.62)
    u = min(1, f / .86)
    return V((-1.45, y0 + (y1 - y0) * u, .03 + 4 * .62 * u * (1 - u))), u, 1 if y1 > y0 else -1


def A_3b(t):
    """V pozadí skáče za míčem sem a tam."""
    p, u, s = hop(t)
    return dict(kde=p, yaw=100 * s if s > 0 else -80, pitch=-26 + 46 * u, akce=("Idle", 1), krk=(0, -14, 0), usi=22, mavni=(14, t * 9), Zornice=1., Udiv=.6, Usmev=.8,
                tlapky={"P.L": (.05, -.28, .28), "P.R": (-.05, -.28, .28), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})


def Z3b(t):
    okoli(t)
    X = X_obr(t)
    jeviste("A", (J, A), [RAM, FOTO, FSKLO, MIC] + HRACKY)
    n = float(k(t, (18.75, 0.), (20.5, 1., "i")))
    svetla(L_KLIC=120, L_VYPLN=36, L_DVERE=10)
    stul(1.35, .1, t, 0)
    hraj(J, J_obr, t), kocour(A_3b, t), obrazek(X), rozhazene(t, lambda p: math.hypot(p.x - SX3, p.y - SY3) < .62 or p.x < -.55)
    p, u, sm = hop(t)
    MIC.location, MIC.rotation_euler = p + V((0, sm * (.34 + .10 * u), .30 + .25 * math.sin(math.pi * u))), (t * 6, t * 4, 0)
    FOTO_EM.default_value = .30 + .35 * n
    kamera(X @ V((0, -float(k(t, (16.95, .45), (18.8, .42), (20.45, .352, "i"))), float(k(t, (16.95, .02), (18.8, 0.))))), X @ V((0, 0, float(k(t, (16.95, .105), (18.5, .06), (19.9, 0.))))), float(k(t, (16.95, 62.), (18.6, 56.), (20.48, 37.4, "i"))), ruka=.002 * (1 - n), t=t)


# ============================================================================ 4) vzpomínka: malej Jaramod s mamkou, babičkou a dědou
def jas(t, *kdy):
    """Obrys siluety se rozzáří, když o ní hlas mluví."""
    return 1.7 + 8 * max([0.] + [puls(t, a, .18, .35, .8) for a in kdy])


def JM_4(t):
    y = -.52
    b = dict(hip=(0, y, .545), yaw=0, bend=2, hlava=(0, 0), tilt=0, L=(.21, y - .08, .50), R=(-.21, y - .08, .50), Ld=(.1, -.2, -1), Rd=(-.1, -.2, -1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(16, 16), ramena=0)
    hop = [max(0, math.sin((t - q) / .36 * math.pi)) if q < t < q + .36 else 0 for q in (21.95, 22.43, 27.2, 27.62)]
    z_ = sum(hop) * .10
    b["hip"] = (0, y, .545 - .02 * w(t, 21.8, 22.8, .1) + z_)
    st = dict(fL=(.085, y, .075 + z_, 8, 18 * min(1, z_ * 20)), fR=(-.085, y, .075 + z_, -8, 18 * min(1, z_ * 20)))
    jo = dict(b, L=(.27, y - .07, .98), R=(-.27, y - .07, .98), Ld=(.25, -.1, 1), Rd=(-.25, -.1, 1), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(4, 4))
    ob = dict(b, L=(.16, y - .17, .70), R=(-.16, y - .17, .70), Ld=(-.5, -.4, .7), Rd=(.5, -.4, .7), Lp=(-.7, .5, 0), Rp=(.7, .5, 0), pest=(22, 22))
    d = smes(smes(smes(b, jo, w(t, 21.80, 22.70, .16, .25)), ob, w(t, 24.9, 26.6, .3)), jo, w(t, 26.95, 29.5, .2))
    d.update(st)
    d["hlava"] = tuple(k(t, (20.6, (0, 0)), (21.3, (0, -3)), (22.75, (0, -4)), (22.98, (38, -14)), (23.55, (38, -14)), (23.80, (8, -20)), (24.3, (-4, -20)), (24.62, (-38, -16)), (25.1, (-38, -16)), (25.6, (0, -2)), (26.5, (0, 0)), (26.75, (-34, -18)), (28.6, (-34, -20)), (29.0, (-8, -8))))
    d["tilt"] = float(k(t, (20.6, 0.), (21.4, 5.), (22.9, -5.), (24.6, 5.), (25.5, 7.), (26.7, 4.)))
    d.update(Usmev=1 - .3 * w(t, 26.7, 27.3), Udiv=.55 * w(t, 26.65, 27.6, .1, .4), OboNahoru=.55 + .3 * w(t, 26.6, 28.5), Mrk=mrk(t, 21.1, 22.7, 24.5, 25.8, 28.3))
    return d


def stoji(t, x, y, z_, yaw, f, **kw):
    """Klidný postoj siluety s dýcháním a pomalým pohupováním."""
    k_ = math.sin(t * 1.5 + f)
    d = dict(hip=(x + .012 * k_, y, z_), yaw=yaw, side=1.2 * k_, bend=3, hlava=(0, 6), tilt=2 * k_, stoj=(x, y))
    d.update(kw)
    return d


def MAM_4(t):
    a = stoji(t, .46, .02, .875, -16, 0., hlava=(-14, 12))
    b = dict(stoji(t, .40, -.18, .875, -24, 0., hlava=(-14, 22), bend=12), R=(.17, -.46, .80), Rd=(-.5, -.35, -.35), Rp=(-.2, 0, -1), L=(.62, -.36, .80))
    a["L"], a["R"] = (.72, -.06, .72), (.30, -.24, .78)
    a["Ld"] = b["Ld"] = (0, -.3, -1)
    a["Rd"], a["Rp"] = (-.3, -.4, -.8), (-.3, 0, -1)
    return smes(a, b, w(t, 22.75, 40, .6))


def BAB_4(t):
    a = stoji(t, -.03, .22, .81, 0, 2., hlava=(0, 12), bend=9, L=(.13, -.06, .93), R=(-.16, -.06, .93), Ld=(-.9, -.2, .1), Rd=(.9, -.2, .1), Lp=(0, 1, 0), Rp=(0, 1, 0))
    b = stoji(t, -.02, .20, .81, 0, 2., hlava=(0, 16), bend=9, L=(.40, -.08, 1.02), R=(-.44, -.08, 1.02), Ld=(.6, -.5, .4), Rd=(-.6, -.5, .4), Lp=(0, -.5, 1), Rp=(0, -.5, 1))
    return smes(a, b, w(t, 23.6, 25.6, .4, .6))


def DED_4(t):
    a = stoji(t, -.52, .06, .905, 16, 4., hlava=(14, 12), L=(-.30, -.16, .84), R=(-.78, -.04, .74), Ld=(.2, -.4, -.8), Rd=(0, -.3, -1), Lp=(.3, 0, -1))
    c = dict(a, L=(-.29, -.26, 1.22), Ld=(.05, -.25, 1), Lp=(.4, -1, 0), Lpole=(.7, .2, -.9), pest=(60, 18))
    d = smes(a, dict(a, R=(-.60, -.16, 1.62), Rd=(.5, 0, .8), Rp=(.5, 0, -.8), Rpole=(-.9, .2, -.3)), w(t, 24.45, 25.4, .3, .4))      # sáhne si na bekovku
    return smes(d, c, w(t, 26.05, 40, .35))


def prskavka(t):
    X = DED.dlan(".L")
    PRSK.matrix_world = Matrix.Translation(X + V((0, -.02, -.04))) @ Rx(8).to_4x4()
    kon = X + V((0, -.02 - .0, .21))
    on = float(k(t, (T_PRSK, 0.), (T_PRSK + .15, 1.), (28.9, 1.), (29.3, .6)))
    L_PRSK.location, L_PRSK.data.energy = kon + V((0, -.08, 0)), 9 * on * (1 + .25 * math.sin(t * 41) * math.sin(t * 17))
    n = 130                                                    # jiskry vystřelují z hrotu a zhasínají
    f = (t * (2.6 + 1.5 * ji0[:, 0]) + ji0[:, 1]) % 1
    a, b = ji0[:, 2] * 6.283 + np.floor(t * (2.6 + 1.5 * ji0[:, 0]) + ji0[:, 1]) * 2.4, np.arccos(2 * ji0[:, 3] - 1)
    d = (.05 + .17 * ji0[:, 4]) * np.sqrt(f)
    P = np.stack([kon.x + d * np.sin(b) * np.cos(a), kon.y + d * np.sin(b) * np.sin(a), kon.z + d * np.cos(b) - .10 * f * f], 1)
    s = .0062 * (1 - f) * on
    s[n:] = 0
    s[0] = .020 * on
    P[0] = tuple(kon)
    return P, s


def prach(t, sila=1.):
    """Zlatý prach v záři světla."""
    x = (ji0[:, 0] - .5) * 2.3 + .05 * np.sin(t * .7 + ji0[:, 5] * 30)
    y = -1.3 + 2.0 * ji0[:, 1]
    z_ = (ji0[:, 2] * 2.0 + t * (.03 + .04 * ji0[:, 3])) % 2.0
    return np.stack([x, y, z_], 1), (.0018 + .0030 * ji0[:, 4]) * sila * (.6 + .4 * np.sin(t * 2 + ji0[:, 5] * 40))


def mlha(t, sila):
    for i, (o, s, w_) in enumerate(MLHY):
        o.location, o.scale = ((-.35, .45, 0.)[i], (.80, .55, -.05)[i], (1.35, 1.2, .55)[i]), (1.5, 1, (1.35, 1.3, .8)[i])
        s.default_value, w_.default_value = (.85, .65, .22)[i] * sila, t * (.12 + .05 * i) + i * 7


def zlate_svetlo():
    svetla(LB_KLIC=76, LB_VYPLN=20, LB_LAMP=12, LB_STROM=14, LB_ZADA=150, LB_MESIC=8)


def Z4(t):
    okoli(t, .4)
    jeviste("B", (JM, MAM, BAB, DED), [m[0] for m in MLHY] + [jio, PRSK, L_PRSK])
    zlate_svetlo()
    hraj(JM, JM_4, t)
    MAM.poza(**MAM_4(t)), BAB.poza(**BAB_4(t)), DED.poza(**DED_4(t))
    zab = float(k(t, (20.5, 1.6), (21.2, 1.)))
    mlha(t, zab)
    for h_, kd in ((MAM, 22.83), (BAB, 23.67), (DED, 24.51)):
        SIL[h_][0].default_value, SIL[h_][1].default_value, SIL[h_][2].default_value = jas(t, kd, 25.6), 0., .05
    if t > T_PRSK - .5:
        P, s = prskavka(t)
    else:
        P, s = prach(t)
        PRSK.hide_render = True
        L_PRSK.data.energy = 0
    JISKRY.set(P, s)
    kamera(k(t, (20.5, (0, -3.60, 1.10)), (26.2, (.0, -3.12, 1.10), "l"), (29.2, (-.10, -2.92, 1.14))), k(t, (20.5, (0, .1, .98)), (26.2, (0, .1, .98), "l"), (29.2, (-.10, .1, 1.04))), 38, ruka=.003, t=t)


# ============================================================================ 5) hraje si s vláčkem a neví, jak krásné to je; vzpomínka se rozplyne
def draha(t):
    """Vláček jezdí po koberci dokola před klukem: úhel na elipse."""
    return -2.9 + (t - 29.2) * 1.25


def na_draze(a):
    return V((.02 + .34 * math.cos(a), -1.02 + .20 * math.sin(a), .012 + .080))


def JM_5(t):
    a = draha(t)
    c = na_draze(a)
    KX, KYY = 0., -.42
    b = dict(hip=(KX, KYY, .115), pitch=-4, bend=13, twist=0, L=(.15, KYY - .19, .22), R=(-.15, KYY - .19, .22), Ld=(-.2, -.9, -.2), Rd=(.2, -.9, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(18, 18), fL=(.16, KYY - .26, .075, 30, 0), fR=(-.16, KYY - .26, .075, -30, 0), kolena=(0, -.4, 1), Lpole=(.7, .3, -.6), Rpole=(-.7, .3, -.6))
    tl = dict(b, L=(.12 + .05 * math.sin(t * 13), KYY - .22, .30), R=(-.12 - .05 * math.sin(t * 13), KYY - .22, .30), Ld=(-.3, -.6, .6), Rd=(.3, -.6, .6), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(8, 8))
    vz = dict(b, R=(-.22, KYY - .18, .62), Rd=(-.2, -.5, .85), Rp=(.1, -.6, .8), pest=(18, 6), bend=4)
    d = smes(smes(b, tl, w(t, 30.4, 31.7, .25, .3)), vz, w(t, 35.2, 37, .4))
    v = c - V((KX, KYY, 0))
    uh = math.degrees(math.atan2(v.x, -v.y))
    uh = max(-62, min(62, uh))
    d["hlava"] = tuple(np.array(k(t, (34.4, (1, 0)), (35.0, (0, 1)))) @ np.array(((uh, 16.), (-14., -26.))))
    d["tilt"] = 5 * math.sin(t * 1.3)
    d.update(Usmev=.95 - .35 * w(t, 34.9, 37), Udiv=.4 * w(t, 35.0, 37, .3), OboNahoru=.5 + .3 * w(t, 34.9, 37), Mrk=mrk(t, 30.2, 32.1, 33.6, 34.9))
    return d


def sedi_s(x, z_, y=.62, **kw):
    """Silueta sedí na pelesti postele."""
    d = dict(hip=(x, y, z_), pitch=-2, bend=10, hlava=(0, 14), L=(x + .12, y - .30, z_ + .12), R=(x - .12, y - .30, z_ + .12), Ld=(-.4, -.8, -.2), Rd=(.4, -.8, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), fL=(x + .09, y - .44, .11, 6, 0), fR=(x - .09, y - .42, .11, -6, 0))
    d.update(kw)
    return d


def jiskry_z_rodiny(t):
    """Siluety se mění ve zlaté jiskry, které stoupají vzhůru."""
    kdo = ((-.62, .45), (-.12, .45), (.46, .25))
    i = np.arange(JIS_N) % 3
    x0, y0 = np.array([q[0] for q in kdo])[i], np.array([q[1] for q in kdo])[i]
    t0 = T_ROZP + .1 + 1.7 * ji0[:, 0]
    u = np.maximum(0, t - t0)
    x = x0 + (ji0[:, 1] - .5) * .42 + .10 * np.sin(u * 2.2 + ji0[:, 5] * 20) * u
    z_ = .25 + 1.25 * ji0[:, 2] + .30 * u + .22 * u * u
    y = y0 - .20 - .28 * u * ji0[:, 4]
    s = (.0045 + .0065 * ji0[:, 3]) * np.minimum(1, u * 5) * np.clip(1.25 - u / 2.6, 0, 1) * (.75 + .25 * np.sin(t * 14 + ji0[:, 5] * 50))
    return np.stack([x, y, z_], 1), s


VLAK_K, VAGON_K = kus("vlacek", (0, 0, 0), s=1.05), kus("vagon", (0, 0, 0), s=1.05)
REKV += [VLAK_K, VAGON_K]


def Z5(t):
    okoli(t, .3)
    jeviste("B", (JM, MAM, BAB, DED), [m[0] for m in MLHY] + [jio, VLAK_K, VAGON_K])
    zlate_svetlo()
    hraj(JM, JM_5, t)
    ky = lambda f: 3 * math.sin(t * 1.4 + f)
    BAB.poza(**sedi_s(-.62, .50, hlava=(18, 16), tilt=ky(0), L=(-.52, .26, .66), R=(-.70, .26, .66)))
    MAM.poza(**sedi_s(-.12, .50, hlava=(4, 18), tilt=ky(2), side=3))
    DED.poza(**stoji(t, .46, .50, .905, -14, 1., hlava=(-10, 20), bend=10, L=(.64, .22, .88), R=(.24, .20, .96), Rd=(-.6, -.4, -.2), Ld=(0, -.4, -1)))
    roz = float(k(t, (T_ROZP, 0.), (36.2, .78, "l")))
    for h_ in (MAM, BAB, DED):
        SIL[h_][0].default_value, SIL[h_][1].default_value = 1.5 + .4 * math.sin(t * 1.7) + 3 * w(t, T_ROZP - .3, 37, .8), .22 + roz if t > T_ROZP - .02 else 0.
        SIL[h_][2].default_value = float(k(t, (T_ROZP - .5, .05), (T_ROZP + .4, 1.0), (36.2, 1.8)))      # nejdřív se rozzáří do zlata
    JISKRY.set(*(jiskry_z_rodiny(t) if t > T_ROZP else prach(t)))
    mlha(t, float(k(t, (34.2, 1.), (36.4, .55))))
    a = draha(t)
    for o, da in ((VLAK_K, 0.), (VAGON_K, -.62)):
        p, q = na_draze(a + da), na_draze(a + da + .02)
        o.location, o.rotation_euler = p - V((0, 0, .020 if o is VAGON_K else 0)), (0, 0, math.atan2(q.y - p.y, q.x - p.x))
    kamera(k(t, (29.2, (-.30, -3.00, .36)), (34.2, (.24, -3.05, .50), "l"), (36.8, (.12, -3.25, .92))), k(t, (29.2, (-.02, -.1, .66)), (34.2, (.0, -.1, .70), "l"), (36.8, (0, -.1, .86))), 40, ruka=.003, t=t)


# ============================================================================ 6) zpátky doma: světlo ode dveří dětského pokoje
def J_6(t):
    d = J_obr(t, YAW3)
    kl = sedi_z(t, SX3, SY3, YAW3 + 30, L=(.12, -.30, .52), R=(-.12, -.30, .52), Ld=(-.6, -.6, .2), Rd=(.6, -.6, .2), Lp=(-.2, .9, 0), Rp=(.2, .9, 0), pest=(38, 38), bend=9)
    d = dict(kl)
    d["hlava"] = tuple(k(t, (36.8, (0, 26)), (37.9, (0, 24)), (38.35, (-26, -4)), (41.8, (-28, -4))))
    d["tilt"] = float(k(t, (36.8, 4.), (38.4, -6.)))
    d.update(tvar(t, "J", usm=.75, Mrk=mrk(t, 37.1, 38.2, 39.6), OboNahoru=.45))
    return d


def X_klin(t):
    return Matrix.Translation(tel(SX3, SY3, YAW3 + 30, (0, -.33, .60))) @ Rz(YAW3 + 210).to_4x4() @ Rx(-38).to_4x4()


def A_6(t):
    """Proběhne s míčem do dětského pokoje."""
    if t < 39.35:
        return dict(kde=(-.55, -2.35, .02), yaw=-60, akce=("Sed", 60), Zornice=.8, Usmev=.6, mavni=(8, t * 5))
    d = beh(t, 39.35, 40.75, (-.55, -2.35, .02), (-1.98, -1.55, .02), .06, 90)
    if t > 40.75:
        d.update(kde=(-1.98, -1.55, .02), akce=("Sed", 60), krk=(30, -6, 0), pitch=0)
    return d


def Z6(t):
    okoli(t)
    jeviste("A", (J, A), [RAM, FOTO, FSKLO, MIC] + HRACKY)
    sv = float(k(t, (38.0, .35), (39.2, 1.)))
    svetla(L_KLIC=110, L_VYPLN=30, L_DVERE=46 * sv)
    stul(1.35, .1, t, 0)
    hraj(J, J_6, t), kocour(A_6, t), obrazek(X_klin(t)), rozhazene(t, lambda p: math.hypot(p.x - SX3, p.y - SY3) < .62 or p.x < -.95)
    FOTO_EM.default_value = .3
    u = float(k(t, (39.05, 0.), (40.6, 1.)))
    MIC.location, MIC.rotation_euler = V((-.90, -2.15, .10)).lerp(V((-1.93, -1.40, .10)), u) + V((0, 0, .10 * abs(math.sin(u * 9)) * (1 - u))), (u * 12, u * 8, 0)
    kamera(k(t, (36.8, (-.92, -2.62, .95)), (38.35, (-.86, -2.46, .95), "l"), (39.35, (.62, -2.15, 1.02)), (41.8, (.34, -2.05, .96), "l")), k(t, (36.8, (SX3 - .06, SY3, .80)), (38.35, (SX3 - .07, SY3, .82), "l"), (39.30, (-2.05, -1.40, .92)), (41.8, (-2.08, -1.42, .90), "l")), 41, ruka=.004, t=t)


# ============================================================================ 7) otázka pro diváky a poslední přání
def X_lis(t):
    u = float(k(t, (45.75, 0.), (46.25, 1., "o")))
    return Matrix.Translation(V((XJ - .02, -.30, .74)).lerp(V((XJ - .08, -.44, 1.00)), u)) @ Rx(-70 + 66 * u).to_4x4() @ Ry(2 * math.sin(t * 1.7)).to_4x4()


def J_7(t):
    z0 = sedi(J, XJ, t)
    vy = sedi(J, XJ, t, R=(XJ - .22, -.42, .94), Rd=(-.20, -.80, .35), Rp=(.1, .35, .95), L=(XJ + .20, -.22, .74), pest=(20, 6), bend=15)
    ot = sedi(J, XJ, t, L=(XJ + .33, -.30, 1.00), R=(XJ - .33, -.30, 1.00), Ld=(.4, -.5, .5), Rd=(-.4, -.5, .5), Lp=(0, -.4, 1), Rp=(0, -.4, 1), pest=(6, 6), bend=8, ramena=7)
    X = X_lis(t)
    li = sedi(J, XJ, t, L=tuple(X @ V((.100, .040, -.150))), R=tuple(X @ V((-.100, .040, -.150))), Ld=(-.15, -.05, 1), Rd=(.15, -.05, 1), Lp=(-.1, -1, 0), Rp=(.1, -1, 0), pest=(10, 10), bend=6)
    d = smes(smes(smes(z0, ot, w(t, 42.0, 43.0, .22)), vy, w(t, 43.15, 44.0, .2)), ot, w(t, 44.15, 45.4, .24, .3))
    d = smes(d, li, w(t, 45.62, 60, .28))
    d["hlava"] = tuple(k(t, (41.8, (-6, 0)), (42.1, (-9, -3)), (43.2, (-6, 4)), (44.2, (-9, -3)), (45.5, (-6, 0)), (45.8, (-4, 20)), (46.4, (-8, -2)), (47.4, (-34, 2)), (48.3, (-34, 0)), (48.6, (-10, 0))))
    d["tilt"] = float(k(t, (41.8, 0.), (42.2, 5.), (43.3, -5.), (44.3, 5.), (46.4, 6.), (47.5, -4.)))
    d.update(tvar(t, "J", Mrk=mrk(t, 42.9, 45.6, 47.3)))
    return d


def M_7(t):
    d = sedi(M, XM, t, bend=6 + 6 * w(t, 46.5, 60, .4), side=-4 * w(t, 46.5, 60, .4))
    d["hlava"] = tuple(k(t, (41.8, (30, 0)), (43.2, (24, 0)), (45.6, (26, 0)), (46.0, (36, 6)), (47.3, (36, 4)), (47.6, (30, -4)), (49, (30, -4))))
    d["tilt"] = float(k(t, (42, 0.), (46.6, 0.), (47.0, 7.)))
    d.update(tvar(t, "M", Mrk=mrk(t, 42.4, 44.8, 47.0), OboNahoru=.2 + .5 * w(t, 46.3, 47.4)))
    return d


def Z7(t):
    okoli(t)
    jeviste("A", (J, M, A), [LISTEK] if t > 45.6 else [MIC])
    svetla(L_KLIC=185, L_VYPLN=42, L_DVERE=0)
    stul(-.05, -.42, t, 3.)
    hraj(J, J_7, t), hraj(M, M_7, t), kocour(A_3, t), mic_oper(t - 28.6)
    LISTEK.matrix_world = X_lis(t)
    kamera(k(t, (41.8, (.18, -2.75, 1.28)), (45.5, (.20, -2.40, 1.27), "l"), (46.7, (.24, -2.00, 1.20)), (48.9, (.27, -1.74, 1.16), "l")), k(t, (41.8, (.31, 0, 1.14)), (45.5, (.33, 0, 1.16), "l"), (46.7, (.28, 0, 1.14)), (48.9, (.30, 0, 1.10), "l")), 39, ruka=.004, t=t)


# ============================================================================ 8) nejkrásnější dárky se nedají zabalit
KRX, KRY = .02, -.98


def viko(t):
    if t < T_VIKO:
        cu_ = sum(puls(t, q, .05, .04, .10) for q in (49.75, 50.05, 50.95, 51.35, 51.55, 51.72))
        return Matrix.Translation((KRX, KRY, .30 + .020 * cu_)) @ Ry(5 * cu_ * math.sin(t * 40)).to_4x4()
    u = t - T_VIKO
    p = oblouk(min(t, T_VIKO + .72), T_VIKO, T_VIKO + .72, (KRX, KRY, .30), (KRX + .62, KRY - .10, .024))
    n = min(1, u / .72)
    return Matrix.Translation(p) @ Ry(360 * n).to_4x4() @ Rz(30 * n).to_4x4()


def A_8(t):
    D_ = V((KRX, KRY, .02))
    if t < T_VIKO:
        return dict(kde=(0, 9, 0), akce=("Sed", 60))
    if t < 53.55:
        vys = float(k(t, (T_VIKO, 0.), (T_VIKO + .16, 1., "o"), (52.45, .80), (53.35, .80), (53.55, .62)))
        ma = math.sin(t * 15) * w(t, 52.05, 53.2, .1)
        return dict(kde=D_ + V((0, 0, .02 + .20 * vys)), akce=("Sed", 60), krk=(0, -10, 0), hl=(8 * math.sin(t * 3), 0, 6 * math.sin(t * 5)), Udiv=w(t, T_VIKO, 52.5, .05, .2), Mnau=.9 * puls(t, 52.02, .08, .2, .2), Usmev=1, Zornice=float(k(t, (52, 1.), (53, .4))), mavni=(8, t * 6), Mrk=mrk(t, 52.9),
                    tlapky={"P.L": (.09, -.12, .36 + .03 * ma), "P.R": (-.09, -.12, .36 - .03 * ma)} if t < 53.4 else None)
    P1, P2 = D_ + V((0, 0, .14)), V((0, .02, SED_Z))
    if t < 54.05:
        u = (t - 53.55) / .5
        return dict(kde=oblouk(t, 53.55, 54.05, P1, P2), yaw=180, pitch=float(k(u, (0, -26.), (1, 14.))), akce=("Idle", 1), usi=20, Zornice=.9, mavni=(12, t * 9), tlapky={"P.L": (.05, -.28, .20), "P.R": (-.05, -.28, .20), "Z.L": (.05, .24, .05), "Z.R": (-.05, .24, .05)})
    oto = float(k(t, (54.10, 180.), (54.55, 360.)))
    n = float(k(t, (54.45, 0.), (54.8, 1.)))
    g_ = tuple(k(t, (54.6, (0, 0, 0)), (55.4, (-14, -14, 10)), (56.6, (14, -14, -10)), (57.6, (0, -6, 4)), (60, (0, -4, 8))))
    return dict(kde=P2 + V((0, .03, 0)), yaw=oto, akce=("Idle", 1), mix=("Sed", 60, n), krk=(g_[0] * .5, g_[1], 0), hl=(g_[0] * .5, 0, g_[2]), Usmev=1, Zornice=.4, mavni=(9, t * 3.5), Mrk=max(mrk(t, 55.1), float(k(t, (57.7, 0.), (57.9, 1.), (60, 1.)))))


def J_8(t):
    z0 = sedi(J, XJ, t)
    sm = sedi(J, XJ, t, L=(XJ + .22, -.24, .82), R=(XJ - .20, -.26, .82), Ld=(-.3, -.6, .6), Rd=(.3, -.6, .6), pest=(8, 8), bend=-2, ramena=4 + 3 * math.sin(t * 19))
    ob = sedi(J, XJ - .05, t, R=(.15, -.15, .68), Rd=(-.35, -.75, .45), Rp=(-1, .1, 0), L=(XJ + .12, -.20, .66), side=-7, bend=6)
    d = smes(smes(z0, sm, w(t, 52.05, 53.5, .2, .3)), ob, w(t, 54.6, 61, .5))
    d["hlava"] = tuple(k(t, (48.9, (-26, 2)), (51.8, (-24, 4)), (52.02, (-14, 24)), (53.2, (-14, 20)), (53.9, (-22, 16)), (54.7, (-32, 18)), (56.0, (-30, 14)), (57.0, (-12, 0)), (60, (-10, 0))))
    d["tilt"] = float(k(t, (52, 0.), (54.6, 0.), (55.4, -9.)))
    d.update(Usmev=1 - .6 * w(t, T_VIKO, 52.3, .05, .2), Udiv=.8 * max(w(t, T_VIKO, 52.35, .05, .2), .5 * w(t, 52.4, 53.4)), OboNahoru=.3 + .6 * w(t, T_VIKO, 52.6, .05, .3), Mrk=max(mrk(t, 50.2, 53.7, 55.0), float(k(t, (57.9, 0.), (58.1, 1.), (58.9, 1.), (59.05, 0.)))))
    return d


def M_8(t):
    z0 = sedi(M, XM, t)
    ot = sedi(M, XM, t, L=(XM + .26, -.34, 1.00), R=(XM - .24, -.32, .98), Ld=(.4, -.6, .5), Rd=(-.4, -.6, .5), Lp=(0, -.4, 1), Rp=(0, -.4, 1), pest=(8, 8), bend=9)
    za = sedi(M, XM, t, L=(XM + .13, -.36, .96 + .02 * math.sin(t * 9)), R=(XM - .10, -.36, .90), Ld=(-.7, -.4, .3), Rd=(.7, -.4, .3), Lp=(0, .3, -1), Rp=(0, -.3, 1), pest=(26, 26), bend=9)
    sr = sedi(M, XM, t, L=(XM + .03, -.19, .98), R=(XM - .02, -.21, .95), Ld=(-.6, .1, .5), Rd=(.6, .1, .5), Lp=(0, 1, 0), Rp=(0, 1, 0), pest=(10, 10), bend=6)
    ob = sedi(M, XM + .05, t, L=(-.15, -.15, .70), Ld=(.35, -.75, .45), Lp=(1, .1, 0), R=(XM - .10, -.20, .66), side=6, bend=6)
    d = smes(smes(smes(z0, ot, w(t, 49.15, 50.7, .24)), za, w(t, 50.85, 51.85, .2, .15)), sr, w(t, 52.35, 53.9, .3, .35))
    d = smes(d, ob, w(t, 54.6, 61, .5))
    d["hlava"] = tuple(k(t, (48.9, (10, 0)), (49.2, (6, -3)), (50.8, (4, 2)), (51.8, (6, 4)), (52.02, (18, 24)), (52.35, (12, 10)), (52.9, (6, -3)), (53.8, (10, 0)), (54.7, (30, 16)), (56.0, (30, 14)), (57.0, (12, 0)), (60, (10, 0))))
    d["tilt"] = float(k(t, (48.9, 0.), (49.3, -5.), (50.9, 4.), (52.5, -6.), (54.6, 0.), (55.4, 9.)))
    u = usta(t, "M")
    d.update(tvar(t, "M", Udiv=max(.75 * u, .7 * w(t, T_VIKO, 52.2, .05, .1)), Mrk=max(mrk(t, 49.6, 51.1, 53.0, 54.9), float(k(t, (58.0, 0.), (58.2, 1.), (60, 1.))))))
    return d


def Z8(t):
    okoli(t, .8 * w(t, T_VIKO, 70, .3))
    kon = t >= T_CELEK
    jeviste("A", (J, M, A), [KRAB, VIKO, RAM, FOTO, FSKLO])
    svetla(L_KLIC=float(k(t, (54, 185.), (58, 120.))), L_VYPLN=float(k(t, (54, 42.), (58, 30.))), L_DVERE=0)
    dy = -.78
    stul(-.05 if kon else 2.4, dy if kon else 1.0, t, 5. if kon else 0)
    KRAB.matrix_world = Matrix.Translation((KRX, KRY, .024))
    VIKO.matrix_world = Matrix.Translation((0, 0, .024)) @ viko(t)
    if kon:                                                    # obrázek stojí na stolku vedle sněžítka
        obrazek(Matrix.Translation((.27, KOY + dy + .04, STZ + .145)) @ Rz(-10).to_4x4() @ Rx(-9).to_4x4())
    else:
        obrazek(Matrix.Translation((0, 9, 0)))
    FOTO_EM.default_value = .3
    hraj(J, J_8, t), hraj(M, M_8, t), kocour(A_8, t)
    if not kon:
        kamera(k(t, (48.9, (-.04, -3.42, 1.26)), (51.6, (.0, -3.50, 1.24), "l"), (52.1, (.0, -3.72, 1.18), "o"), (53.6, (.0, -3.60, 1.20), "l")), k(t, (48.9, (-.04, 0, 1.04)), (51.6, (.0, 0, .93), "l"), (52.1, (.0, -.2, .78), "o"), (53.6, (0, -.2, .86), "l")), 41, roll=dozniva(t, T_VIKO, .7, 6, 7), ruka=.004, t=t)
    else:                                                      # střih na celek se stolkem v popředí
        kamera(k(t, (T_CELEK, (.10, -4.42, 1.20), "l"), (55.4, (.0, -4.05, 1.10)), (60, (.04, -3.62, .98), "l")), k(t, (T_CELEK, (.02, -.4, .90)), (55.4, (0, -.4, .86)), (60, (.03, -.6, .78), "l")), 41, ruka=.004, t=t)


ZABERY = [(-1, T2, Z1), (T2, T3, Z2), (T3, T3B, Z3), (T3B, T4, Z3b), (T4, T5, Z4), (T5, T6, Z5), (T6, T7, Z6), (T7, T8, Z7), (T8, 99, Z8)]


def nastav(t):
    """Celý stav scény v čase t."""
    banka.matrix_world = Matrix.Translation(strom_M(t) @ V((-.27, -.34, 1.36)))
    next(f for a, b, f in ZABERY if a <= t < b)(t)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
    if argv[0] == "obrazek":
        nastav(T4)
        sc.view_settings.view_transform, sc.view_settings.exposure = "Standard", .3      # tónuje se až ve filmu
        r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = 816, 1200, 100, 12
        r.filepath = TX + "obrazek.png"
        bpy.ops.render.render(write_still=True)
