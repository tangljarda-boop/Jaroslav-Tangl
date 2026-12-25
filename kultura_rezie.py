"""Společná režie tří dílů „Vánoce napůl“: pusy podle hlasů, sezení u stolu a na gauči, držení věcí, převlékání na čáře, střídání záběrů."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kultura_modely import *          # noqa: E402,F403
from gulas_svet import _arc          # noqa: E402,F401

HLASY = os.path.join(HERE, "kultura_hlas")
SLOVA = json.load(open(f"{HLASY}/slova.json"))


def priprav_dil(dil, zac):
    """Načte pohyby pus dílu: každá věta hýbe pusou svého mluvčího (K, M, J)."""
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "KMJ"}
    for i, (v, t0) in enumerate(zip(SLOVA[str(dil)], zac)):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/{dil}_L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
        e, n0, U = np.minimum(1, e / max(np.sort(e)[int(.9 * len(e))], 1e-6)), round(t0 * FPS), u[v["kdo"]]
        U[n0:n0 + len(e)] = np.maximum(U[n0:n0 + len(e)], e[:len(U) - n0])
    GS.USTA = u


def zved(d, z_):
    """Celou pózu o z_ výš (koberec, písek, vozík)."""
    for n in ("hip", "L", "R", "fL", "fR"):
        d[n] = (*d[n][:2], d[n][2] + z_, *d[n][3:])
    return d


def stuj(q, x, y, yaw=0, z_=0., **kw):
    d = zved(stoj(q, x, y, yaw) if q is not K else kluk(x, y, yaw), z_)
    d.update(kw)
    return d


def sed_k(x, t, y=.0, **kw):
    """Kubmod sedí na gauči, nohy mu visí."""
    d = dict(hip=(x, y, SED + .072), yaw=0, pitch=-4, bend=6 + .5 * math.sin(t * 2 + x), hlava=(0, 0), L=(x + .11, y - .20, SED + .135), R=(x - .11, y - .20, SED + .135), Ld=(-.2, -.9, -.2), Rd=(.2, -.9, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6),
             pest=(20, 20), fL=(x + .085, y - .285 - .03 * math.sin(t * 3), .345, 8, 14 + 8 * math.sin(t * 3)), fR=(x - .085, y - .285 + .03 * math.sin(t * 3), .345, -8, 14 - 8 * math.sin(t * 3)), kolena=(0, -1, .4))
    d.update(kw)
    return d


def stul_d(q, x, t, y=-.05, **kw):
    """Dospělý sedí na kraji gauče za slavnostním stolem, pěsti vedle talíře."""
    d = dict(hip=(x, y, SED + .088), yaw=0, pitch=0, bend=13 + .4 * math.sin(t * 1.9 + x * 5), twist=0, side=0, hlava=(0, 0), tilt=0, L=(x + .19, -.60, SZ_ + .055), R=(x - .19, -.60, SZ_ + .055), Ld=(-.35, -.9, .05), Rd=(.35, -.9, .05), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=(.8, .3, -.5), Rpole=(-.8, .3, -.5), pest=(24, 24), fL=(x + .12, y - .44, .12 + KOB * 0, 8, 0), fR=(x - .12, y - .44, .12, -8, 0))
    d.update(kw)
    return d


def stul_k(x, t, y=-.17, **kw):
    """Kubmod klečí na kraji gauče, aby dosáhl na talíř."""
    d = klek(x, y, 0, SED - .012, bend=12, L=(x + .14, -.565, SZ_ + .05), R=(x - .14, -.565, SZ_ + .05), Ld=(-.35, -.9, .05), Rd=(.35, -.9, .05))
    d.update(kw)
    return d


def drz(o, q, s, smer, otoc=0, posun=(0, 0, 0), mer=1.):
    """Věc v ruce: počátek v dlani, její osa Z míří ve světě podle smer."""
    o.matrix_world = T(*(q.dlan("." + s) + V(posun))) @ V(smer).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Rz(otoc).to_4x4() @ zv(mer)
    return o


def zvaneni(t, z_=0., f=1.):
    """Němé štěbetání postavy, která zrovna nemá větu: hodnota otevření pusy."""
    return max(0., .45 + .35 * math.sin(t * 13 * f + z_) + .25 * math.sin(t * 21.7 * f + 2 * z_)) * (.55 + .45 * math.sin(t * 3.1 + z_ * 3) ** 2)


def smer(a, b, u):
    return tuple(V(a).lerp(V(b), u))


def zaber_cisla(t, n, t0, t1, z0=(.0, -.05, 2.08), z1=(.0, .30, 2.12)):
    """Číslo rozdílu zblízka: neon zabliká a kamera k němu dojede."""
    kamera(k(t, (t0, z0), (t1, z1, "l")), (0, YG, 2.18), 42, roll=k(t, (t0, -3.), (t0 + .35, 0., "o")))
    return blik(t, t0 + .04)


def pz(y):
    """Výška písku na pláži."""
    return -.07 - .98 * float(np.clip((y - 5.5) / 6.2, 0, 1.3)) ** 1.3


def zabery(Z):
    """Vrátí funkci nastav(t): pustí záběr, do kterého čas t patří."""
    for (_, b, _), (c, _, _) in zip(Z, Z[1:]):
        assert abs(b - c) < 1e-6, (b, c)

    def nastav(t):
        for a, b, f in Z:
            if a <= t < b or b >= KONEC and t >= a:
                for o in (N_ for N_ in (Z_CIS[0],)):
                    o.hide_render = True
                return f(t)
    return nastav


