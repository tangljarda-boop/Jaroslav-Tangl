"""
„Silvestr po celém světě“ – YouTube Short 9:16, 60 s, 24 sn./s. Marmodl vypráví, Jarpos slaví, Budulínek (Kubmod) nespí a Arnymod krade chlebíčky.

Spuštění:  blender -b --factory-startup -P silvestr_scena.py -- render 0 4       vyrenderuje každý 4. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56 (procenta z 1080×1920)
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from silvestr_veci import *          # noqa: E402,F403

HLASY = os.path.join(HERE, "silvestr_hlas")
SLOVA = json.load(open(f"{HLASY}/slova.json"))
ZAC = [.10, 3.90, 6.55, 8.05, 13.25, 16.10, 17.00, 18.45, 20.45, 23.75, 26.95, 31.25, 33.70, 37.80, 40.25, 42.20, 49.30, 52.30, 57.95]      # začátky vět L00–L18
C = [0, .60, 1.36, 1.98, 3.85, 6.50, 8.00, 10.75, 13.20, 14.65, 16.00, 17.00, 18.35, 20.35, 23.70, 26.85, 29.00, 31.10, 33.60, 35.00, 35.85, 37.75, 40.20, 42.10, 45.00, 49.25, 52.20, 57.85, 60.0]      # střihy
T_ROL, T_KIR = 5.26, 6.98                                      # Budulínek vytáhne roletu; táta práskne s Kiribati


def nacti_usta():
    """Pohyb pus podle hlasitosti hlasu; věta hýbe pusou svého mluvčího."""
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "KMJ"}
    for i, t0 in enumerate(ZAC):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        e, n0, U = np.minimum(1, e / max(np.sort(e)[int(.9 * len(e))], 1e-6)), round(t0 * FPS), u[SLOVA[i]["kdo"]]
        U[n0:n0 + len(e)] = np.maximum(U[n0:n0 + len(e)], e[:len(U) - n0])
    return u


GS.USTA = nacti_usta()
VSECH.append(NOCNI)
BAM[JP] = Bambule(NOCNI)
LEZI_I = Matrix.Identity(4)


# ============================================================================ pomůcky režie
def ruka(d, s, u, cil, smer=None, dlan=None):
    """Přesune zápěstí s (L/R) z klidu k cíli podle u = 0–1."""
    d[s] = tuple(V(d[s]).lerp(V(cil), u))
    if smer is not None:
        d[s + "d"] = tuple(V(d.get(s + "d") or (0, 0, -1)).lerp(V(smer), u))
    if dlan is not None and u > .35:
        d[s + "p"] = dlan


def stul_kluk(x, t, y=-.34, **kw):
    """Budulínek sedí za stolem na vysoké židli."""
    d = dict(hip=(x, y, .63), yaw=0, pitch=0, bend=6, hlava=(0, 0), tilt=0, L=(x + .15, y - .22, TZ + .07), R=(x - .15, y - .22, TZ + .07), Ld=(-.5, -.8, .1), Rd=(.5, -.8, .1), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6),
             pest=(24, 24), fL=(x + .09, y - .24, .22, 0, 0), fR=(x - .09, y - .24, .22, 0, 0), kolena=(0, -1, .3))
    d.update(kw)
    return d


def snidane(t, x=.62, y=-.34, jí=1.):
    """Budulínek beze slova jí lupínky; vrací (pózu, je lžíce u pusy)."""
    f = (t * .80) % 1
    u = float(k(f, (0, 0.), (.30, 1.), (.55, 1.), (.85, 0.), (1, 0.))) * jí
    d = stul_kluk(x, t, y, bend=8 + 3 * (1 - u), hlava=(0, 4 - 4 * u))
    d["R"] = tuple(V((x - .10, y - .27, TZ + .15)).lerp(V((x - .135, y - .205, TZ + .215)), u))
    d["Rd"], d["Rp"] = (.55, -.5, .1), (0, .3, -1)
    d["L"], d["Ld"] = (x + .15, y - .26, TZ + .085), (-.6, -.6, .1)
    d.update(Mrk=max(.34, mrk(t, 2.9, 4.6)), Usmev=-.10, Udiv=.35 * float(k(f, (.12, 0.), (.28, 1.), (.40, 0.))) * jí + .08 * abs(math.sin(t * 9)) * (1 - u))
    return d, u


def lzice(t, u, x=.62, y=-.34):
    """Lžíce v pravé ruce a miska na stole."""
    p = K.dlan(".R") + V((.0, -.012, .010))
    cil = V((x, y - .14, TZ + .205)) * u + V((x + .01, y - .27, TZ + .085)) * (1 - u)
    dej(LZIC, T(*cil), (p - cil).to_track_quat("Z", "Y").to_matrix().to_4x4(), zv(.95))
    return [LZIC, dej(MLEKO, T(x, y - .27, TZ))]


def hlasitost(t, *kdo):
    return max(usta(t, c) for c in kdo)


def lezi(q, x, t, y=None, zdvih=0., **kw):
    """Leží na zádech hlavou k oknu; ruce podél těla pod peřinou."""
    mal = q is K
    y = (1.27 if mal else .97) if y is None else y
    m = .58 if mal else 1.
    z = PTOP + (.095 if mal else .135) + zdvih
    d = dict(hip=(x, y, z), yaw=0, pitch=-86, roll=0, bend=7, twist=0, side=0, hlava=(0, 6), tilt=0, ramena=0, L=(x + .25 * m, y - .02, z - .03), R=(x - .25 * m, y - .02, z - .03), Ld=(0, -1, 0), Rd=(0, -1, 0), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=(1, 0, -.3), Rpole=(-1, 0, -.3), pest=(20, 20), fL=(x + .10 * m, y - .81 * m, z - .02, 0, -72), fR=(x - .10 * m, y - .81 * m, z - .02, 0, -72), kolena=(0, 0, 1), Mrk=1., Usmev=.3)
    d.update(kw)
    return d


def hrb(q, x, t, y=None, v=1.):
    """Kopečky jednoho spáče pod peřinou."""
    mal = q is K
    y = (1.27 if mal else .97) if y is None else y
    m, d = (.58 if mal else 1.), .010 * math.sin(t * 2.1 + x * 4)
    return [(x, y + .24 * m, .36 * m, .62 * m, ((.175 if mal else .245) + d) * v), (x, y - .30 * m, .26 * m, .62 * m, (.11 if mal else .165) * v), (x, y - .82 * m, .20 * m, .17 * m, (.17 if mal else .28) * v)]


def kocour_u(kde, yaw, t, **kw):
    kocour(lambda t: cici(kde, yaw, t, **{n: (v(t) if callable(v) else v) for n, v in kw.items()}), t)


def stara(n, u, t):
    """Předchozí roleta za novou: neon zhasne hned, plátno zmizí, jakmile ho nová zakryje."""
    return ROL[n].set(1., y=RY + .12, t=t, svit=False) if u < .62 else []


def zakladni():
    """Vrátí na místo, co si záběry mění: skácená máma, plátno Azor."""
    for q in LIDE:
        if q is not A:
            q.arm.matrix_world = LEZI_I


# ============================================================================ 1) odpočet: tři, dva, jedna a půlnoc… o jedenácté dopoledne
def S1A(t):
    x, y = -.13, -.80
    kamera(k(t, (0, (.10, -2.36, 1.48)), (C[1], (.08, -2.16, 1.50), "l")), (.08, -.6, 1.73), 50, roll=-5)
    svetla(ROL["noc"], KLIC=150, KLIC2=50, VYPLN=30, STROP=10, ROL=120)

    def poza(t):
        b, n = prostor(x, y, 8)
        c = .035 * math.sin(t * 46)
        d = stoj(JP, x, y, 8, hip=(x, y, .915 + .010 * math.sin(t * 46 + 1)), bend=7, hlava=(3, -5), tilt=-9 + 2.5 * math.sin(t * 46), L=b(.13, -.33, 1.30 + c), R=b(-.10, -.36, 1.08 + c), Ld=n(-.8, -.45, .35), Rd=n(.7, -.6, .3), pest=(52, 52), Lpole=n(.9, .2, -.5), Rpole=n(-.9, .2, -.5))
        d.update(tvar(t, "J", 1., OboNahoru=.9, OboDolu=.35, Udiv=.30 + .7 * usta(t, "J")))
        return d
    hraj(JP, poza, t)
    a, b = JP.dlan(".R"), JP.dlan(".L")
    o = (b - a).normalized()
    dej(SEKTL, T(*(a + o * .03 + V((0, -.03, 0)))), o.to_track_quat("Z", "Y").to_matrix().to_4x4())
    scena((JP,), ROL["noc"].set(1., t=t, svit=False) + [SEKTL, cepicka(JP), VYZD] + cislice(3, (.44, .10, 1.98), .62 * pop(t, .03)), bez=("O_",))
    ukaz(ROL["noc"].ohne(t, -.6))
    na_tvar((-.5, -2.0, 1.4), (x, y, 1.7), 8)


def S1B(t):
    x, y = .15, -.80
    kamera(k(t, (C[1], (-.10, -2.34, 1.44)), (C[2], (-.07, -2.14, 1.46), "l")), (-.06, -.6, 1.62), 50, roll=5)
    svetla(ROL["noc"], KLIC=150, KLIC2=50, VYPLN=30, STROP=10, ROL=120)

    def poza(t):
        b, n = prostor(x, y, -8)
        u = .5 + .5 * math.sin(t * 20)
        d = stoj(MP, x, y, -8, hip=(x, y, .875 + .02 * u), bend=2, hlava=(-4, -6), tilt=9 - 5 * u, L=b(.27, -.26, 1.42 + .03 * u), R=b(-.27, -.26, 1.46 - .03 * u), Ld=n(-.25, -.45, .9), Rd=n(.25, -.45, .9), Lp=n(-.9, -.2, 0), Rp=n(.9, -.2, 0), pest=(40, 40), Lpole=n(.9, .1, -.7), Rpole=n(-.9, .1, -.7))
        d.update(tvar(t, "J", 1., OboNahoru=.9, Udiv=.25 + .7 * usta(t, "J"), Mrk=mrk(t, 1.22)))
        return d
    hraj(MP, poza, t)
    scena((MP,), ROL["noc"].set(1., t=t, svit=False) + [cepicka(MP), VYZD, drz(FLET[0], MP, "L", (-.12, -.1, 1), posun=(0, 0, -.055)), drz(FLET[1], MP, "R", (.12, -.1, 1), posun=(0, 0, -.055))] + cislice(2, (-.46, .10, 1.90), .64 * pop(t, C[1])), bez=("O_",))
    ukaz(ROL["noc"].ohne(t, -.6))
    na_tvar((.4, -2.1, 1.12), (x, y, 1.55), 9)


def S1C(t):
    u = w(t, 1.50, 9, .35)
    kamera(k(t, (C[2], (-1.20, -2.86, 1.14)), (C[3], (-1.24, -2.60, 1.10), "l")), (-1.26, -1.2, 1.00), 44, roll=-4)
    svetla(ROL["noc"], KLIC=150, KLIC2=60, VYPLN=34, STROP=10, ROL=120)
    kocour_u((-1.40, -1.26, .44), 36, t, krk=lambda t: (4, 8 * u, 0), Zornice=.55 + .45 * u, Usmev=.35, Udiv=.75 * u, usi=0, tlapky={"P.L": (.05, -.20, .40 - .02 * u, -20)}, mavni=(14, t * 9))
    scena((A,), ROL["noc"].set(1., t=t, svit=False) + tabule(t, 0) + [cepicka_a(), VYZD] + cislice(1, (-.93, .3, 1.66), .66 * pop(t, C[2])), bez=("O_",))
    ukaz(ROL["noc"].ohne(t, -.6))
    na_tvar((-.7, -2.4, 1.3), (-1.35, -1.3, .9), 7)


def rodina(t, x_j=-.38, x_m=.15, strnuli=0.):
    """Táta a máma slaví za stolem; strnuli = 1: zůstali stát s rukama nahoře."""
    q = 3.80 if strnuli else t

    def tata(tt):
        tt = 3.80 + .004 * math.sin(t * 40) if strnuli else tt
        h = abs(math.sin((tt - 2.0) * 7.2)) * w(tt, 1.98, 3.70, .06, .25)
        x, y = x_j, -.12
        b, n = prostor(x, y, 6)
        dolu = w(t, 6.02, 99, .35) if strnuli else 0
        d = stoj(JP, x, y, 6, hip=(x, y, .93 + .11 * h), bend=-4 + 8 * dolu, hlava=(-4, -10 + 12 * dolu), tilt=5 * math.sin(tt * 7.2), R=b(-.30, -.20, 1.80 + .06 * h), Rd=n(.1, -.3, 1), pest=(52, 52), Rpole=n(-.9, .3, -.3), L=b(.34, -.12, 1.86 + .08 * h), Ld=n(.1, -.1, 1), Lpole=n(.9, .3, -.3),
                 fL=(*b(.14, -.02, .12 + .10 * h), 15, 18 * h), fR=(*b(-.14, .02, .12 + .10 * h), -3, 18 * h))
        ruka(d, "L", .75 * dolu, b(.31, -.06, .93), (0, 0, -1)), ruka(d, "R", .45 * dolu, b(-.31, -.10, 1.0), (0, -.3, -.6))
        d.update(tvar(t, "J", 1. - .9 * dolu, OboNahoru=.9 + .1 * dolu, Udiv=max(.55 * (1 - dolu), usta(t, "J")) if not strnuli else .5 - .35 * dolu, Mrk=mrk(t, 5.72, 6.05) if strnuli else 0))
        return d

    def mama(tt):
        tt = 3.80 + .004 * math.sin(t * 37 + 1) if strnuli else tt
        h = abs(math.sin((tt - 1.8) * 7.2)) * w(tt, 1.98, 3.70, .06, .25)
        x, y = x_m, -.02
        b, n = prostor(x, y, -6)
        dolu = w(t, 6.10, 99, .35) if strnuli else 0
        d = stoj(MP, x, y, -6, hip=(x, y, .88 + .10 * h), bend=-4 + 6 * dolu, hlava=(4, -10 + 10 * dolu), tilt=-5 * math.sin(tt * 7.2), L=b(.30, -.14, 1.74 + .08 * h), R=b(-.30, -.14, 1.70 + .06 * h), Ld=n(-.05, -.2, 1), Rd=n(.05, -.2, 1), pest=(40, 40), Lpole=n(.9, .3, -.3), Rpole=n(-.9, .3, -.3),
                 fL=(*b(.13, -.02, .12 + .09 * h), 3, 18 * h), fR=(*b(-.13, .02, .12 + .09 * h), -15, 18 * h))
        ruka(d, "L", .6 * dolu, b(.28, -.22, 1.12), (-.1, -.3, 1)), ruka(d, "R", .6 * dolu, b(-.28, -.22, 1.12), (.1, -.3, 1))
        d.update(tvar(t, "J", 1. - .9 * dolu, OboNahoru=.9, Udiv=.6 * (1 - .7 * dolu), Mrk=mrk(t, 5.74, 6.07) if strnuli else mrk(t, 2.7)))
        return d
    hraj(JP, tata, q), hraj(MP, mama, q)
    drz(SEKTL, JP, "R", (-.18, -.12, 1)), drz(FLET[0], MP, "L", (.06, -.05, 1)), drz(FLET[1], MP, "R", (-.06, -.05, 1))
    return [SEKTL, FLET[0], FLET[1], cepicka(JP, .02), cepicka(MP)]


def pena(t, t0, usti, dl=1.35):
    """Gejzír sektu z hrdla lahve."""
    n = 180
    q = kf[:n]
    u = t - t0 - dl * np.arange(n) / n
    z = np.array(usti) + np.stack([(q[:, 0] - .5) * 1.5 * u, (q[:, 1] - .6) * 1.3 * u, (3.1 + 1.2 * q[:, 2]) * (1 - .45 * np.arange(n) / n) * u - 4.9 * u * u], 1)
    PENA.set(z, np.where((u > 0) & (u < 1.1), (.010 + .016 * q[:, 3]) * np.clip(u * 14, 0, 1) * np.clip((1.1 - u) * 3, 0, 1), 0))
    return [PENA]


def S1D(t):
    dop = dozniva(t, C[3], .035, 9, 7)
    kamera(k(t, (C[3], (.06, -4.35, 1.54)), (2.4, (.08, -4.70, 1.60), "o"), (C[4], (.10, -4.30, 1.56))), (.10, -.2, 1.66 + dop), 47, roll=2 * dop * 20)
    svetla(ROL["noc"], KLIC=170, KLIC2=70, VYPLN=40, STROP=22, ROL=130)
    L_ = rodina(t)
    d, u = snidane(t)
    hraj(K, lambda t: snidane(t)[0], t)
    scena((JP, MP, K), ROL["noc"].set(1., t=t) + L_ + tabule(t) + lzice(t, u) + [cepicka(K, .12), VYZD], bez=("O_",))
    us = SEKTL.matrix_world @ V((0, 0, .19))
    ukaz(ROL["noc"].ohne(t, 1.95, .36)), ukaz(pena(t, 2.0, us)), ukaz(konfety(t, 2.0, (0, .35, 1.6), 5.2, r_=.024, vyska=1.0))
    if t < 2.40:                                               # zátka letí do objektivu
        v = (t - 1.98) / .42
        dej(SPUNT, T(*V(us).lerp(kam.location + V((.10, .30, .05)), v ** 1.3)), R4(500 * v, 400 * v), zv(1.2 + .4 * v))
        ukaz([SPUNT])
    bod_svetlo(us + V((0, -.5, .1)), 26 * puls(t, 1.98, .04, .05, .5), "#FFE2A0")
    na_tvar((-.5, -2.6, 1.6), (0, -.2, 1.5), 12)


# ============================================================================ 2) „Tati… je jedenáct dopoledne.“
def _zabradli(g):
    S1 = pv("snih_z", "#FFFFFF", .8, .8)
    g.cyl((-3.4, 2.98, 1.02), (3.4, 2.98, 1.02), .030, .030, V_TMA, 7).box((0, 2.98, 1.060), (6.8, .085, .036), S1)
    for i in range(15):
        g.cyl((-3.3 + .47 * i, 2.98, 0), (-3.3 + .47 * i, 2.98, 1.02), .012, .012, V_TMA, 5)


ZABR = dilek("S_zabradli", _zabradli, 0)


def S2(t):
    kamera(k(t, (C[4], (.24, -3.35, 1.34)), (T_ROL, (.25, -3.10, 1.34)), (C[5], (.26, -2.98, 1.36), "l")), k(t, (C[4], (.24, -.2, 1.40)), (C[5], (.24, -.2, 1.44))), 48)
    u = 1 - float(k(t, (T_ROL, 0.), (T_ROL + .30, 1., "i")))
    de = float(t > T_ROL + .02)
    okoli(t, de)
    sv = float(k(t, (T_ROL + .02, 0.), (T_ROL + .22, 1.)))
    svetla(ROL["noc"], KLIC=150 - 80 * sv, KLIC2=60 - 30 * sv, VYPLN=36 + 26 * sv, STROP=18 * (1 - sv), ROL=120 * (1 - sv), DEN=430 * sv)
    L_ = rodina(t, strnuli=1.)
    tah = w(t, 4.80, 5.62, .26, .20)
    zh = 1.45 - .22 * w(t, T_ROL - .10, 5.55, .12, .16)

    def poza(t):
        ji = 1 - w(t, 4.0, 99, .15)
        d, _ = snidane(t, jí=ji)
        n = d["L"]
        ruka(d, "L", w(t, 4.80, 5.62, .26, .20), (.62 + .245, -.42, 1.45 - .22 * w(t, T_ROL - .10, 5.55, .12, .16) + .0), (0, -.1, 1), (0, -1, 0))
        d.update(hlava=(6 * w(t, 4.75, 5.5, .2, .2), -3), tilt=float(k(t, (4.0, 0.), (4.35, 7.), (5.6, 7.), (5.9, -4.))), Usmev=-.18 + .12 * w(t, 5.6, 99, .3), Mrk=max(.32, mrk(t, 4.55, 6.12)), Udiv=.85 * usta(t, "K"), OboNahoru=.35 * w(t, 5.0, 99, .1), OboDolu=.15)
        return d
    hraj(K, poza, t)
    ruce = K.dlan(".L")
    pr = provaz(.88, -.42, zh) if tah < .5 else provaz(*(ruce + V((0, 0, .01))), .88, -.42)
    rek = L_ + tabule(t, .6) + lzice(t, 0.) + pr + [cepicka(K, .16), VYZD] + (ROL["noc"].set(u, t=t) if u > 0 else [])
    if de:
        rek += [ZABR] + holub((.42, 2.98, 1.08 - .5 * (1 - float(k(t, (5.70, 0.), (5.86, 1., "o"))))), float(k(t, (5.86, 24.), (6.2, -10.))), kyv=5 * math.sin(t * 16) * w(t, 5.86, 6.2))
    scena((JP, MP, K), rek, bez=("O_",))
    if u > .98:
        ukaz(ROL["noc"].ohne(t, 1.95, .36))
    ukaz(konfety(t, 2.0, (0, .35, 1.6), 5.2, r_=.024, vyska=1.0))
    na_tvar((.2, -2.4, 1.3), (.62, -.4, 1.1), 7 + 3 * sv)


# ============================================================================ 3) „Na Kiribati ne!“
def S3(t):
    u = pad(t, T_KIR, .25)
    dop = dozniva(t, T_KIR + .25, .03, 8, 8)
    kamera(k(t, (C[5], (0, -4.15, 1.42)), (T_KIR, (0, -4.05, 1.42), "l"), (T_KIR + .3, (0, -3.95, 1.45), "o"), (C[6], (0, -3.80, 1.47), "l")), (0, 0, 1.66 + dop), 48)
    okoli(t, float(u < .9))
    svetla(ROL["kiribati"], KLIC=70 + 70 * u, KLIC2=30 + 30 * u, VYPLN=62 - 30 * u, STROP=20 * u, ROL=125 * u, DEN=430 * (1 - u))
    x, y = .0, -.85

    def tata(t):
        b, n = prostor(x, y, 0)
        a1, a2, a3 = w(t, 6.52, T_KIR - .02, .16, .10), w(t, T_KIR - .06, 7.28, .08, .12), w(t, 7.26, 99, .14)
        d = stoj(JP, x, y, 0, hip=(x, y, .93 - .05 * a2 + .03 * a3), bend=4 - 8 * a1 + 9 * a2 - 6 * a3, hlava=(0, -4 - 8 * a1 + 6 * a2), tilt=6 * a3 * math.sin(t * 6))
        ruka(d, "R", a1, b(-.30, -.10, 1.98), n(0, -.1, 1)), ruka(d, "R", a2, b(-.24, -.30, .98), n(0, -.3, -1)), ruka(d, "R", a3, b(-.34, -.12, 1.96 + .02 * math.sin(t * 9)), n(-.2, -.1, 1), n(.3, -1, .2))
        ruka(d, "L", a1, b(.30, -.24, 1.16), n(-.2, -.6, .4)), ruka(d, "L", a3, b(.42, -.24, 1.12 - .02 * math.sin(t * 9)), n(.8, -.5, .1), n(0, -.3, 1))
        d.update(tvar(t, "J", .5 + .5 * a3, OboNahoru=.5 + .5 * a3, Mrk=mrk(t, 6.7, 7.75)), pest=(30, 40 - 30 * a3))
        return d

    def mama(t):
        a3 = w(t, 7.30, 99, .16)
        d = stuj_d(MP, .66, -.20, -12, hlava=(6, -8 * a3), tilt=-7 * a3, look=None)
        b, n = prostor(.66, -.20, -12)
        ruka(d, "L", a3, b(.36, -.12, 1.78), n(.2, -.1, 1)), ruka(d, "R", a3, b(-.30, -.14, 1.74), n(-.2, -.1, 1))
        d.update(Usmev=.2 + .7 * a3, OboNahoru=.3 + .5 * a3, Mrk=mrk(t, 6.9, 7.6), Udiv=.4 * a3)
        return d
    hraj(JP, tata, t), hraj(MP, mama, t)
    hraj(K, lambda t: kluk(-.50, -1.22, 14, hlava=(-14 + 22 * w(t, 7.35, 99, .2), -16 + 14 * w(t, 7.35, 99, .2)), Mrk=max(.32, mrk(t, 7.1, 7.7)), Usmev=-.12, OboNahoru=.25), t)
    scena((JP, MP, K), ROL["kiribati"].set(max(u, .001), t=t) + [cepicka(JP, .12), cepicka(MP, .05), cepicka(K, .16), VYZD], bez=("O_",))
    ukaz(ROL["kiribati"].ohne(t, T_KIR + .30, .40)), ukaz(konfety(t, T_KIR + .24, (0, 1.6, 1.2), 3.2, 160))
    na_tvar((-.4, -2.6, 1.6), (x, y, 1.6), 9)


def stuj_d(q, x, y, yaw=0, **kw):
    d = stoj(q, x, y, yaw)
    d.update(kw)
    return d


# ============================================================================ 4) hostina a první krádež
def S4(t):
    kamera(k(t, (C[6], (-1.12, -2.95, 1.66)), (8.72, (-1.06, -2.86, 1.64), "l"), (9.45, (-.50, -2.52, 1.52)), (C[7] - .1, (.70, -2.40, 1.52))), k(t, (C[6], (-1.10, -1.10, .90)), (8.72, (-1.02, -1.08, .90)), (9.45, (-.46, -1.02, .86)), (C[7] - .1, (.72, -1.02, .84))), 40, roll=k(t, (C[6], -2.), (C[7], 2.)))
    x = kam.location.x
    svetla(ROL["kiribati"], KLIC=170, KLIC2=60, VYPLN=44, STROP=24, ROL=110)
    s = w(t, 8.10, 8.52, .22, .20)                             # tlapka sáhne a zmizí i s chlebíčkem
    ma = t > 8.44
    kocour_u((-1.50, -1.31, .34), 78, t, krk=lambda t: (0, 6 - 10 * s, 0), Zornice=1., Usmev=.5 + .5 * w(t, 8.6, 99), PohledL=.5 * (1 - s), Mrk=mrk(t, 9.0), usi=0, tlapky={"P.R": (-.05, -.17 - .20 * s, .06 + .44 * s, -30 * s)}, telo=(0, -.06 * s, .03 * s))
    rek = tabule(t, pryc=(0,) if ma else ())
    if ma and t < 9.4:
        bpy.context.view_layer.update()
        rek.append(dej(CHLEB[0], T(*(A.arm.matrix_world @ A.P["tlapka_P.R"].head + V((.05, 0, .02)))), R4(8, 0, -8)))
    scena((A,), ROL["kiribati"].set(1., t=t) + rek + [cepicka_a(), VYZD], bez=("O_",))
    ukaz(ROL["kiribati"].ohne(t, 7.3, .40))
    na_tvar((x - .2, -2.4, 1.7), (x, -1.0, .8), 8)


# ============================================================================ 5) disko glóbus: každou hodinu jinde
def S5(t):
    kamera(k(t, (C[7], (0, -3.75, 1.02)), (C[8], (0, -3.35, 1.06), "l")), (0, -.25, k(t, (C[7], 1.76), (C[8], 1.82))), 52, roll=k(t, (C[7], -3.), (C[8], 3., "l")))
    svetla(ROL["noc"], KLIC=52, KLIC2=26, VYPLN=16, STROP=6, ROL=70)
    n = (t - C[7]) / .40                                       # každé .4 s o hodinu (15°) dál na západ
    i = math.floor(n)
    ot = 186 - 15 * (i + float(k(n - i, (0, 0.), (.45, 1.10, "o"), (.7, 1.))))
    kde = (0, -.95, 2.38)
    L_ = glob(t, kde, ot, 300., .82)
    ob = lambda q, x, y, yaw, f: stuj_d(q, x, y, yaw, look=(kde[0] + .3 * math.sin(t * 1.5), kde[1], kde[2] + .1), bend=-3, tilt=5 * math.sin(t * 7.8 + f), Udiv=.35, Usmev=.8, OboNahoru=.9, Mrk=mrk(t, 11.6 + .1 * f, 12.7))

    def krok(q, x, y, yaw, f):
        def g_(t):
            d = ob(q, x, y, yaw, f)
            s, bb = math.sin(t * 7.8 + f), prostor(x, y, yaw)
            d["hip"] = (x + .035 * s, y, d["hip"][2] - .02 + .02 * abs(s))
            z = MIRY[q][2]
            ruka(d, "L", .8, bb[0](.30 if q is not K else .2, -.22, z * 1.42 + .05 * s), bb[1](-.1, -.3, 1)), ruka(d, "R", .8, bb[0](-.30 if q is not K else -.2, -.22, z * 1.42 - .05 * s), bb[1](.1, -.3, 1))
            d["pest"] = (46, 46)
            return d
        return g_
    hraj(JP, krok(JP, -.50, .12, -12, 0), t), hraj(MP, krok(MP, .50, .12, 12, 1.6), t), hraj(K, krok(K, 0, -.55, 0, .8), t)
    scena((JP, MP, K), ROL["noc"].set(1., t=t, svit=False) + [cepicka(JP, .16), cepicka(MP, .08), cepicka(K, .1), VYZD] + L_, bez=("O_",))
    L_DISKO.data.energy = 300
    for j, o in enumerate(PALBA_M):                            # na čáře půlnoci v každé „zemi“ bouchne ohňostroj
        m = i - (i - j) % 5
        if m >= 0:
            v = t - (C[7] + m * .40 + .16)
            la = rad((22, -8, 40, 5, -26, 30)[m % 6])
            a, _ = o.set(v, (kde[0], kde[1] - .37 * math.cos(la), kde[2] + .37 * math.sin(la)), .26, (ZLT, RUZ, MODR, TYR, ORAN)[m % 5], dol=.95, plocho=.5, tl=.026, sila=3., zar=.35, ocas=.18)
            ukaz(a)
    na_tvar((0, -2.7, 1.2), (0, -.3, 1.5), 16)


# ============================================================================ 6) Kiribati, 7) Samoa
HOLE = dilek("S_hole", lambda g: (g.cyl((0, 0, -.30), (0, 0, .30), .013, .013, V_DRE, 7), [g.cyl((0, 0, sg * .30), (0, 0, sg * .36), .017, .022, V_ORA, 7) for sg in (-1, 1)], [g.cyl((0, 0, z - .012), (0, 0, z + .012), .0155, .0155, V_ZLA, 7) for z in (-.07, .07)]), .002)      # tyč s prskavkou na obou koncích
STOLEK = dilek("S_stolek", lambda g: (g.cyl((.06, -1.36, .455), (.06, -1.36, .495), .165, .165, V_DRE, 14), [g.cyl((.06 + .11 * math.cos(a), -1.36 + .11 * math.sin(a), .455), (.06 + .15 * math.cos(a), -1.36 + .15 * math.sin(a), 0), .016, .013, V_DRE2, 6) for a in (.8, 2.4, 3.9, 5.5)]), .003)


def prskavka(t, kde, i0=0, v=1.1, n=80):
    """Trvalá prskavka: krátké jiskry létají z bodu do všech stran."""
    q = kf[i0:i0 + n]
    u = (t * 3.2 + q[:, 0]) % 1
    a, b = 6.283 * q[:, 1], np.arccos(1 - 2 * q[:, 2])
    r_ = .26 * v * u * (.5 + q[:, 3])
    P = np.array(kde) + np.stack([np.sin(b) * np.cos(a) * r_, np.sin(b) * np.sin(a) * r_ * .6, np.cos(b) * r_ - .10 * u * u], 1)
    return P, .0105 * (1 - u) + .002


def hula(q, x, y, yaw, t, f=0., mira=1., **kw):
    """Boky do vln, ruce na jednu stranu jako mořský vánek."""
    s, c = math.sin(t * 8.6 + f), math.sin(t * 4.3 + f)
    b, n = prostor(x, y, yaw)
    h = MIRY[q][0]
    m = 1 if q is not K else .60
    d = stoj(q, x, y, yaw, hip=(x + .055 * m * s, y, h - .035 * m), roll=8 * s, bend=2, side=-9 * s, tilt=6 * s, hlava=(-12 * c, -5))
    for sg, a in ((1, "L"), (-1, "R")):
        d[a] = b(m * (sg * .20 + .22 * c), -.28 * m, h + m * (.34 + .05 * math.sin(t * 8.6 + sg)))
        d[a + "d"], d[a + "p"] = n(.8 * c + .1 * sg, -.45, .15 + .25 * math.sin(t * 8.6 + sg)), (0, -.2, -1)
    d.update(pest=(4, 4), Usmev=.9, OboNahoru=.6, Mrk=mrk(t, 13.9 + f * .2))
    d.update(kw)
    return d


def S6(t):
    kamera(k(t, (C[8], (0, -3.95, 1.30)), (C[9], (0, -3.45, 1.34), "l")), (0, 0, 1.50), 48)
    svetla(ROL["kiribati"], KLIC=150, KLIC2=70, VYPLN=40, STROP=22, ROL=140)
    hraj(JP, lambda t: hula(JP, -.44, -.35, 6, t, 0), t), hraj(MP, lambda t: hula(MP, .46, -.35, -6, t, .5), t), hraj(K, lambda t: kluk(.02, -1.05, 0, L=(.10, -1.30, .80), Ld=(-.6, -.5, .2), R=(-.10, -1.30, .80), Rd=(.6, -.5, .2), pest=(26, 26), hlava=(8 * math.sin(t * 2.2), 4), Usmev=-.15, Mrk=max(.38, mrk(t, 14.05)), Udiv=.18, OboDolu=.2), t)
    kok = (K.dlan(".L") + K.dlan(".R")) / 2
    dej(IBIS, na_kosti(MP), T(.125, -.075, 1.685))
    scena((JP, MP, K), ROL["kiribati"].set(1., t=t) + [venec(JP), venec(MP), venec(K), dej(KOKOS[0], T(*(kok + V((0, -.02, -.01)))), zv(.95)), IBIS, cepicka(JP, .22), cepicka(K, .1), VYZD], bez=("O_",))
    ukaz(ROL["kiribati"].ohne(t, C[8] - .9, .40))
    na_tvar((-.3, -2.8, 1.5), (0, -.4, 1.4), 9)


def S7(t):
    u = pad(t, C[9] - .04, .24)
    kamera(k(t, (C[9], (0, -4.0, 1.24)), (C[10], (0, -3.55, 1.30), "l")), (0, 0, 1.46 + dozniva(t, C[9] + .2, .03, 8, 8)), 48)
    svetla(ROL["samoa"], KLIC=150, KLIC2=70, VYPLN=38, STROP=20, ROL=150)
    ot = t * 760

    def tata(t):                                               # „ohnivý tanec“ s klobásou
        x, y = -.40, -.30
        b, n = prostor(x, y, 8)
        s = math.sin(t * 9)
        d = stoj(JP, x, y, 8, hip=(x, y, .80 + .03 * abs(s)), bend=6, hlava=(4, -12), sire=.2, R=b(-.20, -.36, 1.62), Rd=n(.1, -.6, .7), Rpole=n(-1, .2, -.2), L=b(.36, -.20, 1.30 + .05 * s), Ld=n(.5, -.4, .6), pest=(30, 52), fL=(*b(.24, -.02, .12), 26, 0), fR=(*b(-.24, .02, .12), -10, 0), Usmev=.8, Udiv=.45, OboNahoru=.9, OboDolu=.4)
        return d

    def syn(t):                                                # bubnuje na hrnec
        a, c = math.sin(t * 24), -math.sin(t * 24)
        return kluk(.06, -1.06, 0, .012 * abs(a), L=(.06 + .10, -1.30, .745 + .06 * a), R=(.06 - .10, -1.30, .745 + .06 * c), Ld=(-.2, -.7, -.45), Rd=(.2, -.7, -.45), hlava=(10 * math.sin(t * 6), 4), Usmev=1., OboNahoru=.6, Udiv=.35, pest=(14, 14))
    hraj(JP, tata, t), hraj(MP, lambda t: hula(MP, .50, -.34, -8, t * 1.25, .5, Udiv=.3), t), hraj(K, syn, t)
    p = JP.dlan(".R") + V((0, -.06, .03))
    dej(HOLE, T(*p), Ry(ot).to_4x4())
    ko = [HOLE.matrix_world @ V((0, 0, sg * .33)) for sg in (-1, 1)]
    dej(IBIS, na_kosti(MP), T(.125, -.075, 1.685))
    scena((JP, MP, K), ROL["samoa"].set(u, t=t) + stara("kiribati", u, t) + [HOLE, IBIS, dej(HRNC, T(.06, -1.36, .50)), STOLEK, venec(MP), venec(K), sukne_t(JP, t, 9), sukne_t(MP, t, 10.7), cepicka(JP, .32), cepicka(K, .1), VYZD], bez=("O_",))
    ukaz(ROL["samoa"].ohne(t, C[9] + .25, .36))
    na_tvar((-.3, -2.8, 1.5), (0, -.4, 1.4), 9)
    ukaz(dej_jiskry(*[prskavka(t, q, 80 * i) for i, q in enumerate(ko)]))
    bod_svetlo(p + V((0, -.5, .1)), 9 + 2 * math.sin(t * 31), "#FFB050")


# ============================================================================ 8) Tokio, 9) Dubaj: večer, ve společenském
def S8(t):
    u = pad(t, C[10] - .05, .24)
    kamera(k(t, (C[10], (.10, -3.05, 1.48)), (C[11], (.06, -2.65, 1.52), "l")), (0, -.2, 1.58 + dozniva(t, C[10] + .19, .03, 8, 8)), 46)
    svetla(ROL["tokio"], KLIC=150, KLIC2=70, VYPLN=34, STROP=16, ROL=150)
    pu = float(k(t, (16.62, 0.), (17.0, 1., "l")))             # rolka vyklouzne z hůlek

    def tata(t):
        x, y = -.26, -.42
        b, n = prostor(x, y, 10)
        a = w(t, C[10] - .3, 99, .2)
        d = stoj(JS, x, y, 10, bend=4, hlava=(8, -2), tilt=-6, R=b(-.27, -.33, 1.41), Rd=n(.55, -.55, .62), Rp=n(.8, -.2, -.3), Rpole=n(-1, .1, -.5), L=b(.14, -.34, 1.20), Ld=n(-.7, -.6, .1), pest=(18, 34), look=b(-.05, -.6, 1.70))
        d.update(tvar(t, "J", .9, OboNahoru=.8, Mrk=mrk(t, 16.3)))
        return d

    def mama(t):
        x, y = .34, -.30
        b, n = prostor(x, y, -10)
        d = stoj(MS, x, y, -10, bend=3, hlava=(-4, 0), tilt=7, L=b(.18, -.30, 1.34 + .02 * math.sin(t * 9)), Ld=n(-.2, -.4, .9), Lp=n(-.9, -.2, 0), Lpole=n(1, .1, -.6), R=b(-.21, -.05, .98), Rd=n(.5, -.3, -.6), Rpole=n(-1, .3, 0), pest=(40, 20), Usmev=.85, OboNahoru=.5, Mrk=mrk(t, 16.72))
        return d
    hraj(JS, tata, t), hraj(MS, mama, t)
    h = drz(HULKY, JS, "R", V((.25, -.35, .9)))
    scena((JS, MS), ROL["tokio"].set(u, t=t) + stara("samoa", u, t) + [h, dej(CELENKA, na_kosti(JS)), drz(FLET[0], MS, "L", (0, -.05, 1)), cepicka(MS, .1), VYZD], bez=("O_",))
    ukaz(ROL["tokio"].ohne(t, C[10] + .25, .36))
    if t < C[10] + .7:
        ukaz(dej_jiskry(jiskry(t, C[10], (-.26, -.9, 1.3), 90, 1.9, .55, .012), jiskry(t, C[10], (.34, -.8, 1.2), 90, 1.9, .55, .012, i0=90)))
    na_tvar((-.2, -2.3, 1.6), (0, -.4, 1.6), 10)


def S9(t):
    u = pad(t, C[11] - .05, .24)
    kamera(k(t, (C[11], (-.02, -3.85, 1.46)), (C[12], (0, -3.45, 1.48), "l")), (0, -.2, 1.56 + dozniva(t, C[11] + .19, .03, 8, 8)), 47)
    svetla(ROL["dubaj"], KLIC=140, KLIC2=60, VYPLN=32, STROP=14, ROL=140)
    un = w(t, 17.2, 99, .9)
    kl = max(0, math.sin((t - 17.0) * 3.2)) * un

    def tata(t):
        x, y = -.40, -.30
        b, n = prostor(x, y, 6)
        d = stoj(JS, x, y, 6, hip=(x, y, .92 - .02 * un), bend=10 + 14 * un, hlava=(0, 6 + 12 * kl), tilt=-7 * un + 4 * kl, L=b(.29, -.12, .92), R=b(-.29, -.12, .92), ramena=-8 * un)
        d.update(Usmev=.1, Mrk=.45 + .42 * un, Udiv=.8 * usta(t, "J"), OboNahoru=.7 * w(t, 17.4, 17.9))
        return d

    def mama(t):
        x, y = .46, -.26
        b, n = prostor(x, y, -8)
        z = w(t, 17.45, 18.15, .22, .3)                        # zívá
        d = stoj(MS, x, y, -8, bend=4, hlava=(0, -8 * z), tilt=5, R=b(-.28, -.10, .92))
        ruka(d, "L", z, b(.04, -.20, 1.42), n(-.8, -.2, .5), n(0, 1, 0))
        d.update(Usmev=.1, Mrk=.35 + .6 * z, Udiv=1. * z, OboNahoru=.6 * z)
        return d
    sk = abs(math.sin((t - 17.0) * 9.5))
    hraj(JS, tata, t), hraj(MS, mama, t)
    hraj(K, lambda t: kluk(.04, -.86, 0, z=.24 * sk, L=(.25, -.94, 1.02 + .24 * sk), R=(-.17, -.94, 1.02 + .24 * sk), Ld=(.2, 0, 1), Rd=(-.2, 0, 1), Usmev=1., OboNahoru=.8, Udiv=.5), t)
    scena((JS, MS, K), ROL["dubaj"].set(u, t=t) + stara("tokio", u, t) + [cepicka(JS, float(k(t, (17.3, .45), (17.75, 1.)))), cepicka(MS, .35), cepicka(K, 0), VYZD], bez=("O_",))
    ukaz(ROL["dubaj"].ohne(t, C[11] + .25, .36))
    na_tvar((-.2, -2.3, 1.5), (0, -.4, 1.5), 9)


# ============================================================================ 10) „A tak dál, dokud neodpadneme“
PADA = [(18.42, "samoa"), (18.62, "kiribati"), (18.82, "mexiko"), (19.02, "tokio"), (19.22, "azory"), (19.42, "dubaj")]
T_PLAC = 19.92


def hostina2():
    """Prostřený stůl s volným prostředkem pro velkou mísu."""
    return [STUL, dej(POMAZ, T(0, -1.02, TZ), zv(1.35)), dej(KOLENO, T(-.62, -1.05, TZ)), dej(VAJ_T, T(.52, -1.20, TZ)), dej(FLET[0], T(.40, -.80, TZ + .045)), dej(FLET[1], T(.52, -.76, TZ + .045)), dej(CHLEB[1], T(-.30, -1.38, TZ + .004), R4(10)), dej(CHLEB[2], T(.24, -1.40, TZ + .004), R4(-14)), dej(SEKTL, T(-.40, -.72, TZ + .12))]


def S10(t):
    PLACHTA.zpet()
    dop = sum(dozniva(t, a + .16, .012, 9, 10) for a, _ in PADA) + dozniva(t, T_PLAC, .05, 7, 7)
    kamera(k(t, (C[12], (0, -3.75, 1.52)), (19.5, (0, -3.35, 1.48), "l"), (T_PLAC + .1, (0, -3.10, 1.80)), (C[13], (.05, -2.90, 1.78), "l")), k(t, (C[12], (0, -.3, 1.60 + dop)), (19.6, (0, -.3, 1.58 + dop)), (T_PLAC + .15, (.03, -.95, 1.04 + dop)), (C[13], (.05, -.95, 1.00 + dop))), 46)
    posl, pred, a_ = "dubaj", None, 0.                         # rolety padají jedna přes druhou; vidět je poslední a pod ní ta předchozí
    for a, n in PADA:
        if t >= a:
            posl, pred, a_ = n, posl, a
    u_ = pad(t, a_, .16) if pred else 1.
    L_ = ROL[posl].set(u_, t=t) + (stara(pred, u_, t) if pred else [])
    svetla(ROL[posl], KLIC=140, KLIC2=60, VYPLN=34, STROP=14, ROL=140)
    pl = float(k(t, (19.42, 0.), (T_PLAC, 1., "i"), (T_PLAC + .10, .955, "o"), (T_PLAC + .20, 1., "i")))

    def tata(t):
        x, y = 0., -.30
        ky = math.sin(t * 4.6) * (1 - pl)
        d = stoj(JS, x, y, 0, hip=(x + .03 * ky, y, .94 + .02 * pl), pitch=48 * pl, bend=12 + 40 * pl, side=7 * ky, hlava=(0, 10 - 6 * pl), tilt=8 * ky)
        d.update(L=tuple(V((x + .30, y - .14, .93)).lerp(V((x + .42, -.84, TZ + .07)), pl)), R=tuple(V((x - .30, y - .14, .93)).lerp(V((x - .40, -.82, TZ + .07)), pl)), Ld=tuple(V((0, 0, -1)).lerp(V((.3, -.9, 0)), pl)), Rd=tuple(V((0, 0, -1)).lerp(V((-.3, -.9, 0)), pl)), Lpole=(1, .4, .2), Rpole=(-1, .4, .2), Mrk=max(.5 + .5 * pl, .9 * max(0, -ky)), Usmev=.1)
        return d
    ji = float(k(t, (20.02, 0.), (20.14, 1.), (20.35, .7)))

    def syn(t):
        x = .52
        d = stul_kluk(x, t, -.36, hlava=(-22, 6), tilt=-6 * w(t, T_PLAC, 99, .1))
        ruka(d, "R", w(t, T_PLAC + .02, 99, .14), (.24, -.72, TZ + .20), (-.8, -.45, -.3), (0, 0, -1))
        d.update(Usmev=.25 + .3 * w(t, 20.0, 99), OboNahoru=.7 * w(t, T_PLAC, 99, .06), Mrk=mrk(t, T_PLAC + .02), Udiv=.35 * puls(t, T_PLAC, .05, .1, .2))
        return d
    hraj(JS, tata, t), hraj(K, syn, t)
    rek = hostina2() + [cepicka(JS, .62), cepicka(K, .1), VYZD]
    if t > T_PLAC - .2:
        rek.append(drz(TYC, K, "R", (-.75, -.35, -.55), posun=(-.03, -.02, -.03)))
    u = t - T_PLAC
    if 0 < u < .9:                                             # cákance salátu
        q = kf[:60]
        a = q[:, 0] * 6.283
        CAK.set(np.array((0, -1.02, TZ + .08)) + np.stack([np.cos(a) * (.5 + 1.1 * q[:, 1]) * u, np.sin(a) * (.4 + .9 * q[:, 2]) * u, (1.2 + 1.8 * q[:, 3]) * u - 4.9 * u * u], 1), (.008 + .014 * q[:, 4]) * (1 - u / .9))
        rek.append(CAK)
    scena((JS, K), L_ + rek, bez=("O_",))
    na_tvar((-.2, -2.4, 1.7), (0, -.6, 1.3), 10)


# ============================================================================ 11) „Já většinou už u Londýna“: bong a máma padá jako strom
T_BONG = 22.72


def S11(t):
    f = float(k(t, (T_BONG + .22, 0.), (T_BONG + .72, 1., "I"))) + .02 * dozniva(t, T_BONG + .72, 1., 6, 9)
    dop = dozniva(t, T_BONG + .72, .05, 8, 7)
    kamera(k(t, (C[13], (.04, -3.55, 1.36)), (T_BONG, (.04, -3.05, 1.42), "l"), (T_BONG + .75, (.0, -3.35, 1.22))), k(t, (C[13], (.04, -.2, 1.46)), (T_BONG + .1, (.04, -.2, 1.50)), (T_BONG + .75, (.05, -.2, 1.16 + dop))), 46)
    svetla(ROL["londyn"], KLIC=140, KLIC2=60, VYPLN=34, STROP=12, ROL=140)
    x, y = .12, -.42
    un = w(t, 20.6, 99, 1.4)

    def mama(t):
        b, n = prostor(x, y, 0)
        ky = math.sin(t * 2.6) * un * (t < T_BONG + .2)
        d = stoj(MS, x, y, 0, hip=(x + .02 * ky, y, .885), side=4 * ky, bend=3, hlava=(0, 8 * un * max(0, math.sin(t * 2.0)) * (t < T_BONG)), tilt=7 * ky, L=b(.17, -.30, 1.19), Ld=n(-.75, -.6, .1), Lp=n(0, 0, 1), Lpole=n(1, .1, -.6), R=b(-.06, -.30, 1.26), Rd=n(.7, -.5, .3), Rp=n(.3, -.3, -1), Rpole=n(-1, .1, -.5), pest=(14, 34))
        bd = puls(t, T_BONG, .03, .16, .06)
        d.update(Usmev=.30, Mrk=max(.45 + .40 * un * (.6 + .4 * math.sin(t * 2.6)), 1. if t > T_BONG + .2 else 0) * (1 - bd), OboNahoru=.3 + .7 * bd, Udiv=.5 * bd)
        return d
    hraj(MS, mama, t)
    p = V((x - .10, y, .02))                                   # pata, kolem které se skácí doleva
    X = T(*p) @ Ry(-88 * f).to_4x4() @ T(*-p)
    MS.arm.matrix_world = X
    ruce = MS.dlan(".L") + V((-.02, -.03, .02))
    kr = cepicka(MS, .55)
    kr.matrix_world = X @ kr.matrix_world
    odl = w(t, T_BONG + .20, 99, .3)                           # šálek zůstane na chvíli viset ve vzduchu a Arnymod ho chytí na hlavu
    sp = V(ruce).lerp(V((.50, -.52, .475)), float(k(t, (T_BONG + .26, 0.), (T_BONG + .78, 1., "i"))))
    dej(SALEK, T(*sp), R4(0, 0, 14 * math.sin(t * 20) * w(t, T_BONG + .3, T_BONG + .78)))
    kocour_u((.50, -.38, 0), -14, t, krk=lambda t: (22 - 30 * w(t, T_BONG + .75, 99, .2), -16 * (1 - w(t, T_BONG + .7, 99, .1)), 0), Zornice=.6, Usmev=.5, Mrk=mrk(t, T_BONG + .80), Privrene=.4 * w(t, T_BONG + .9, 99))
    zavoj(PARA1, tuple(sp + V((0, 0, .15))), (.05, 1, .11), .8, t)
    scena((MS, A), ROL["londyn"].set(1., t=t) + [kr, SALEK, PARA1[0], VYZD], bez=("O_",))
    ukaz(ROL["londyn"].ohne(t, C[13] - .4, .5))
    if t > T_BONG + .70:
        ukaz(konfety(t, T_BONG + .72, (-.7, -.5, .1), 2.2, 120, vyska=.4))
    na_tvar((-.2, -2.6, 1.6), (x, y, 1.5), 9)


# ============================================================================ 12) „My to taháme až na Azory!“
T_UTR = 25.75
TAHY = [(23.75, 0.), (23.98, .01), (24.20, .33), (24.42, .31), (24.64, .66), (24.86, .64), (25.08, 1.0), (T_UTR, 1.0)]


def S12(t):
    pada = float(k(t, (T_UTR, 0.), (T_UTR + .45, 1., "l")))
    kamera(k(t, (C[14], (-.10, -4.00, 1.40)), (T_UTR, (-.08, -3.75, 1.42), "l"), (T_UTR + .5, (-.10, -3.60, 1.66), "o"), (C[15], (-.10, -3.30, 1.68), "l")), k(t, (C[14], (-.10, 0, 1.64)), (T_UTR, (-.08, 0, 1.64)), (T_UTR + .5, (-.10, .3, 1.06 + dozniva(t, T_UTR + .45, .05, 8, 7))), (C[15], (-.10, .5, 1.02), "l")), 48)
    svetla(ROL["azory"], KLIC=140, KLIC2=60, VYPLN=36, STROP=16, ROL=140 * (1 - pada), MESTO=60 * pada)
    u = float(k(t, *TAHY))
    ta = [max(puls(t, a - .06, .18, .04, .16) for a, _ in TAHY[2:7:2])]
    ta = ta[0]
    nk = 3.2 * math.sin(t * 9) * (1 - u) * (t > 23.9)
    zz = 2.02 - .92 * u                                        # madla klesají s roletou

    def syn(t):
        x, y = .0, .42
        v = float(k(t, *TAHY))
        z = (2.02 - .92 * v) - 1.10                            # visí na madle, nohy ve vzduchu, dokud roleta nesjede
        z = max(0., z)
        s = math.sin(t * 13) * min(1, z * 6)
        d = kluk(x, y, 0, z, L=(x + .065, y - .10, z + 1.20), R=(x - .065, y - .10, z + 1.20), Ld=(-.1, -.1, 1), Rd=(.1, -.1, 1), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(60, 60), hlava=(0, -10), fL=(x + .09, y - .02 - .14 * s, z + .09 + .03 * abs(s), 8, 20 * s), fR=(x - .09, y - .02 + .14 * s, z + .09 + .03 * abs(s), -8, -20 * s))
        d.update(tvar(t, "K", .7, OboNahoru=.5, OboDolu=.5 * w(t, 23.95, 25.1), Mrk=mrk(t, 25.6)))
        return d

    def tata(t):
        x, y = -.78, .30
        d = stoj(JS, x, y, 10, hip=(x, y + .05, .86 - .10 * ta), pitch=-7 * ta, bend=2 + 6 * (1 - ta), hlava=(4, -10), L=(x + .20, y - .10, 2.02 - .26 * ta), R=(x + .10, y - .12, 1.88 - .26 * ta), Ld=(-.2, .1, 1), Rd=(.2, .1, 1), pest=(58, 58), Lpole=(1, .2, -.5), Rpole=(-1, .2, -.5), Usmev=-.1, Mrk=.62 * ta + mrk(t, 25.3), OboDolu=.7 * ta, Udiv=.25 * ta)
        return d
    rek = [VYZD]
    if pada < 1:
        hraj(JS, tata, t)
    if pada <= 0:
        hraj(K, syn, t)
        p = K.dlan(".L").lerp(K.dlan(".R"), .5)
        a = JS.dlan(".L")
        rek += provaz(p.x, p.y, p.z + .02, .0, 1.4)
        o2 = kus(PROVAZ, 1)
        d_ = V((-.95, 1.6, STR)) - a
        rek += ROL["azory"].set(max(.001, u), nakl=nk, t=t) + [cepicka(JS, .55), cepicka(K, .08), dej(o2, T(*a), d_.to_track_quat("Z", "Y").to_matrix().to_4x4(), zv(1, 1, d_.length))]
        PLACHTA.zpet() if u < .01 else None
        scena((JS, K), rek, bez=("O_",))
        ukaz(ROL["azory"].ohne(t, 25.10, .24) if t > 25.1 else [])
    else:
        vy = float(k(t, (T_UTR + .50, 0.), (T_UTR + .64, 1.12, "o"), (T_UTR + .74, 1.)))
        kryt = pada > .72                                      # dokud látka letí obloukem, jsou táta i syn ještě vidět
        PLACHTA.set(pada, [(0, .60, .30 + .52 * vy, .95), (-.66, .30, .92 + .02 * math.sin(t * 3), .85)], vlni=1 - w(t, T_UTR + .5, 99, .3))

        def hlava(t):
            if not kryt:                                       # překvapení: v ruce zůstal jen provaz
                return kluk(0, .42, 0, 0, L=(.20, .30, 1.02), R=(-.20, .30, 1.02), Ld=(.2, 0, 1), Rd=(-.2, 0, 1), hlava=(0, -22), OboNahoru=1., Udiv=.7, Usmev=0)
            z = -.60 + .60 * float(k(t, (T_UTR + .50, 0.), (T_UTR + .64, 1.12, "o"), (T_UTR + .74, 1.)))
            return kluk(0, .60, 0, z, hlava=(float(k(t, (26.55, 0.), (26.65, -16.), (26.75, 0.))), -4), L=(.15, .60, .3), R=(-.15, .60, .3), Usmev=1., OboNahoru=.8, Udiv=.3, Mrk=mrk(t, 26.70))
        hraj(K, hlava, t)
        if not kryt:
            hraj(JS, lambda t: stoj(JS, -.70, .34, 10, hip=(-.70, .42, .84), pitch=-10, L=(-.42, .20, 1.70), R=(-.62, .18, 1.62), Ld=(.1, 0, 1), Rd=(.1, 0, 1), pest=(58, 58), hlava=(0, -16), OboNahoru=1., Udiv=.8), t)
            rek += [ROL["azory"].o, cepicka(JS, .55), cepicka(K, .1)]
            scena((JS, K), rek, bez=("O_",))
        else:
            rek += [ROL["azory"].o, dej(CEPY["J"], T(-.66, .28, .93 + .02 * math.sin(t * 3)), R4(0, 6, -14)), cepicka(K, .3)]
            scena((K,) if vy > .02 else (), rek, bez=("O_",))
        if vy > .02:                                           # „výbuch sopky“
            ukaz(konfety(t, T_UTR + .52, (0, .60, .95), 3.6, 200, vyska=2.0, rozptyl=.6)), ukaz(dej_jiskry(jiskry(t, T_UTR + .52, (0, .60, 1.1), 90, 2.0, .7, .012)))
            bod_svetlo((0, .1, 1.5), 12 * puls(t, T_UTR + .50, .04, .1, .4), "#FFB050")
    na_tvar((-.2, -2.8, 1.6), (0, .2, 1.3), 9)


ZABERY2 = [S12] * 13          # DOCASNE

ZABERY = [S1A, S1B, S1C, S1D, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12] + ZABERY2
assert len(ZABERY) == len(C) - 1 and all(a < b for a, b in zip(C, C[1:])), (len(ZABERY), len(C))


def nastav(t):
    """Celý stav scény v čase t."""
    zakladni()
    okoli(t, 0.)
    i = max(n for n, c in enumerate(C[:-1]) if t >= c - 1e-6)
    ZABERY[i](t)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    if argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
