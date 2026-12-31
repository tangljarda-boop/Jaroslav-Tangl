"""
Zvuk filmu „Bokem na Ještěd“: motory po jednotlivých zážezích (BMW 328i řadový šestiválec, Miata čtyřválec s přímým výfukem, taxík V8),
sníh od kol, kapr, ohňostroj a vlastní phonk. Hlasy jsou vždy nejvýš.
Spuštění: python3 drift_zvuk.py drift_out [výstup.mp4]
"""
import os
import sys

from drift_cas import *           # noqa: F403
os.environ["DELKA"] = str(KONEC_F)
import zvuk_jadro                 # noqa: E402
from zvuk_jadro import *          # noqa: E402,F403

_add = zvuk_jadro.add


def add(bus, t, sig, gain):
    """Efekty se píšou ve vnitřním čase záběrů a tady se posunou na čas filmu; hudba a hlasy už časy filmu mají."""
    _add(bus, film(t) if bus is efekty else t, sig, gain)


zvuk_jadro.add = add

D = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "drift_out")
SFX = os.path.join(HERE, "drift_out", "sfx")                    # volná knihovna vidIQ; bez ní se tyto zvuky vynechají


def wav_(jm):
    f = f"{SFX}/{jm}.wav"
    if not os.path.exists(f):
        return np.zeros(10)
    a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    return a / max(1e-6, np.abs(a).max())


def vz(jm, t, gain, od=0., dl=None, dob=.12):
    a = wav_(jm)[int(od * SR):]
    a = a[:int(dl * SR)] if dl else a
    n = min(len(a), int(dob * SR))
    a = a.copy()
    a[len(a) - n:] *= np.linspace(1, 0, n)
    add(efekty, t, a, gain)


# ---------------------------------------------------------------------------- motory: každý válec je jeden ráz výfuku v cyklu dvou otáček
def _roz(x, body):
    """Výfuková soustava: zdůrazní dané pásy (Hz, šířka, síla)."""
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    g = .12 + sum(s * np.exp(-((f - c) / w_) ** 2) for c, w_, s in body)
    return np.fft.irfft(X * g * (f > 28) / (1 + (f / 5200) ** 4), len(x))


MOTORY = {                                                      # kdy který válec zapálí (stupně z 720) a jak silně zní; výfuk; zkreslení; šum
    "E": (np.arange(6) * 120, (1, .90, .97, .88, 1, .92), ((170, 90, 1.), (420, 170, .95), (980, 330, .55), (2300, 700, .22)), 1.6, .10, 30),
    "M": (np.arange(4) * 180, (1, .72, .92, .66), ((120, 60, .8), (330, 120, 1.1), (760, 260, .95), (1700, 500, .55), (3100, 800, .30)), 3.6, .22, 20),
    "T": (np.array((0, 90, 180, 270, 360, 450, 540, 630)), (1, .30, .92, .85, .34, 1, .28, .8), ((62, 34, 1.5), (118, 55, 1.3), (250, 110, .8), (620, 260, .35)), 2.6, .12, 17),
}


# skutečné nahrávky motorů pod syntézou: soubor, základní tón na začátku, jeho růst za sekundu, délka, násobek otáčky → Hz, mocnina, podíl
NAHR = {"E": ("coupe", 158., 12.7, 5.2, 1 / 20, 1., .62), "M": ("compact", 108., 8.9, 5.2, 1 / 30, 1., .55), "T": ("idle1", 62., 0., 2.8, 1 / 15, .68, .45)}
_smy = {}


def smycka(z):
    """Nahrávka srovnaná na stálý tón a spojená do smyčky."""
    if z not in _smy:
        jm, f0, rust, dl, *_ = NAHR[z]
        a = wav_(jm)
        if len(a) < SR:
            return None
        n = int(dl * SR)
        f = f0 + rust * np.arange(n) / SR
        w_ = np.cumsum(f) / SR                                  # uplynulé kmity → čtení po stejných krocích
        b = np.interp(np.arange(0, w_[-1], f0 / SR), w_, a[:n])
        k_ = int(.25 * SR)
        r_ = np.sqrt(np.linspace(0, 1, k_))
        c = b[k_:].copy()
        c[-k_:] = c[-k_:] * r_[::-1] + b[:k_] * r_
        _smy[z] = c / np.sqrt((c ** 2).mean())
    return _smy[z]


def motor(z, t0, t1, ot, gain, plyn=1., dal=0., primo=False):
    """primo = časy už jsou časy filmu; ot = [(čas, otáčky)…]; plyn 0–1 nebo klíče; dal = vzdálenost (tlumí výšky a hlasitost)."""
    if not primo:
        t0, t1 = film(t0), film(t1)
    m = (lambda q: q) if primo else film
    d = t1 - t0
    x = cas(d)
    kl = lambda q: np.interp(x + t0, [m(a) for a, _ in q], [b for _, b in q]) if isinstance(q, (list, tuple)) else np.full(len(x), float(q))
    uh, sil, vyf, zkr, sm_, ostr = MOTORY[z]
    o = kl(ot) * (1 + .006 * np.interp(x, np.arange(0, d + .1, .05), rng.normal(size=len(np.arange(0, d + .1, .05)))))
    cy = np.cumsum(o / 60 / 2) / SR                              # cykly po dvou otáčkách
    p = kl(plyn)
    s = np.zeros(len(x))
    for a, g in zip(uh, sil):
        f = (cy - a / 720) % 1
        s += g * (1 + .10 * np.sin(np.floor(cy - a / 720) * 12.9898 + a)) * (np.exp(-f * ostr * 1.6) - .55 * np.exp(-f * ostr * .55)) * np.minimum(1, f * 160)
    s -= s.mean()
    s /= np.abs(s).max() + 1e-9
    s = s * (.55 + .45 * p) + sm_ * rng.normal(size=len(x)) * np.clip(s, 0, 1) * (.4 + .6 * p)
    s = _roz(np.tanh(s * zkr * (.6 + .5 * p)), vyf)
    s /= np.sqrt((s ** 2).mean()) + 1e-9
    n = smycka(z)
    if n is not None:
        _, f0, _, _, nas, moc, dil_ = NAHR[z]
        q = np.cumsum((o * nas / f0) ** moc) + rng.uniform(0, len(n))
        s = s * (1 - dil_ * .55) + dil_ * np.interp(q % len(n), np.arange(len(n)), n)
        s /= np.sqrt((s ** 2).mean()) + 1e-9
    if dal:
        s = _roz(s, ((150, 160, 1.), (450, 300, .5))) / 1.2
    _add(efekty, t0, s * (.45 + .55 * p) * obal(d, .04, .08) * .16, gain / (1 + dal))


def strel(t, gain, n=3):
    """Prásknutí z výfuku při ubrání plynu."""
    for i in range(n):
        x = cas(.09)
        add(efekty, t + i * .075 + rng.uniform(0, .02), np.tanh(3 * (np.sin(2 * np.pi * 92 * x) * np.exp(-x * 50) + sum_(.09, 200, 4200) * np.exp(-x * 70))), gain * rng.uniform(.6, 1))


def snih(t0, t1, gain):
    """Kola hrabou v ujetém sněhu: hrubé syčení s chvěním."""
    t0, t1 = film(t0), film(t1)
    d = t1 - t0
    x = cas(d)
    _add(efekty, t0, (sum_(d, 500, 6500) * (.6 + .4 * np.sin(2 * np.pi * 31 * x + 3 * np.sin(x * 13))) + .6 * sum_(d, 120, 700)) * obal(d, .06, .10), gain)


def drift(z, n, gain=1., lo=4300, hi=6600, dal=0.):
    """Motor auta v záběru driftu: plyn se pumpuje, otáčky skáčou, na konci klapne výfuk."""
    a, b = next((a, b) for m, a, b, _ in FILM if m == n)
    q = np.arange(a, b + .06, .11)
    f = {"E": 2.1, "M": 2.7, "T": 1.6}[z]
    u = .5 + .5 * np.sin((q - a) * 2 * np.pi * f * .72 + ord(z)) ** 3
    lo, hi = lo * {"E": 1, "M": 1.08, "T": .72}[z], hi * {"E": 1, "M": 1.08, "T": .78}[z]
    motor(z, a, b, [(t, lo + (hi - lo) * v) for t, v in zip(q, u)], gain, [(t, .35 + .65 * v) for t, v in zip(q, u)], dal, True)


# ---------------------------------------------------------------------------- phonk: kopák, klouzavá basa 808, cowbell, hajtka a tlesknutí (vlastní melodie)
DOBA = 60 / 142


def kravak(f, d=.20):
    x = cas(d)
    return np.tanh(2.2 * (np.sign(np.sin(2 * np.pi * f * x)) * .5 + np.sign(np.sin(2 * np.pi * f * 1.503 * x)) * .5)) * np.exp(-x * 13) * np.minimum(1, x * 900)


def b808(t, n0, n1, d, gain):
    x = cas(d)
    f = nota(n0) * (nota(n1) / nota(n0)) ** np.clip((x - d * .55) / (d * .3), 0, 1)
    add(hudba, t, np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-x * 60))) / SR) * np.exp(-x * 1.7)) * obal(d, .004, .06), gain)


MEL = (69, 0, 69, 72, 0, 69, 67, 0, 64, 0, 67, 69, 0, 76, 74, 72, 69, 0, 69, 72, 0, 74, 76, 0, 79, 0, 76, 74, 0, 72, 67, 64)
BASY = ((33, 33), (33, 36), (29, 29), (31, 28))


def phonk(t0, t1, sila=1., bici=True, mel=True, posun=0):
    """Smyčka od t0 do t1 na osminy; síla 0–1."""
    for i in range(int((t1 - t0) / (DOBA / 2) + .999)):
        t = t0 + i * DOBA / 2
        if t > t1 - .05:
            break
        n = MEL[(i + posun) % 32]
        if mel and n:
            add(hudba, t, kravak(nota(n)) + .35 * kravak(nota(n - 12)), .115 * sila)
        if i % 8 in (0, 3, 6):
            a, b = BASY[i // 8 % 4]
            b808(t, a + 12 * (i % 8 == 6), b + 12 * (i % 8 == 6), min(DOBA * (1.5 if i % 8 != 6 else 1), t1 - t), .30 * sila)
        if bici:
            if i % 8 in (0, 3, 5):
                buben(t, .55 * sila, 50, .22)
            if i % 8 == 4:
                add(hudba, t, sum_(.16, 900, 7000) * np.exp(-cas(.16) * 26), .20 * sila)
            sust(t, .05 * sila), sust(t + DOBA / 4, .028 * sila)


def hudba_():
    phonk(film(3.0), film(7.9), .75, True, False)                           # rozjezd: jen basa a bicí pod Arnym
    phonk(film(7.9), film(12.2), 1.)
    phonk(film(12.98), film(22.75), .8, True, True, 8)                      # Pepa vyjmenovává
    for i, t in enumerate(np.arange(24.4, T_JEDEM - .02, DOBA)):
        b808(film(t), 33 + i, 33 + i, DOBA * .8, .22)
    nahani(film(24.4), T_JEDEM - 24.4, .05, 200, 1700)
    phonk(film(T_JEDEM), film(30.1), 1.25)
    phonk(film(31.0), film(31.78), 1.1), phonk(film(33.1), film(36.5), .6, True, False), phonk(film(36.55), film(T_NARAZ - .02), 1., True, True, 16)
    phonk(film(47.35), film(53.1), 1.2)                                     # po nárazu ticho, pak znovu naplno
    for t, ak in zip(np.arange(film(T_PULNOC), film(Z["h1"][0]), DOBA * 4), ((57, 60, 64, 69), (53, 60, 65, 69), (55, 59, 62, 67), (60, 64, 67, 72))):       # půlnoc: široké akordy
        chor(t, DOBA * 4.2, .05, ak)
    for i, n in enumerate((69, 72, 76, 72, 77, 76, 72, 69, 71, 74, 79, 74, 76, 79, 84, 79)):
        add(hudba, film(T_PULNOC) + i * DOBA, skrinka(nota(n), 1.6), .10)
    buben(film(T_PULNOC), .8, 44, .5)
    a, b, c = (int(film(q) * SR) for q in (60.10, 60.18, 64.0))              # „Zatáhl jsi ručku?“ – hudba uřízne, honička ji zase pustí
    hudba[a:b] *= np.linspace(1, 0, b - a)
    hudba[b:c] = 0
    phonk(film(64.12), film(66.48), 1.2)
    chor(film(57.55), 2.3, .05, (60, 64, 67, 72))


# ---------------------------------------------------------------------------- efekty podle obrazu
def zvuky():
    _add(efekty, 0, sum_(KONEC_F, 180, 950) * (.65 + .35 * np.sin(cas(KONEC_F) * 5)), .018)
    # Miata: startér, mrknutí světel, volnoběh, start do kopce
    lup(.13, .16, 700, 1500), lup(.55, .16, 700, 1500), rana(.16, .05, 2600), rana(.58, .06, 3300)
    vz("start", .0, .16, 0, 1.3)
    motor("M", .62, 3.0, [(.62, 900), (.85, 3300), (1.2, 1250), (2.2, 1250), (2.5, 4300), (2.75, 1900), (3., 3000)], .42, [(.6, 1), (1.1, .1), (2.2, .1), (2.4, 1), (3., .5)])
    motor("M", 3.0, 5.40, [(3., 5200), (3.9, 6900), (3.98, 5000), (5.1, 7000), (5.4, 5600)], .62, 1.), snih(3.0, 5.4, .13), vz("screech1", 3.0, .10, 0, .8)
    vrz(5.95, .22, .16, 380, 620)
    for n in ("a4", "a5"):
        drift("M", n, .62 if n == "a4" else .85)
    snih(6.0, 7.9, .24), strel(6.75, .30), vz("screech2", 6.1, .12, .2, 1.6)
    # BMW ve švihu
    vz("swipe", 7.86, .20), drift("E", "b1", 1.0), drift("E", "b2", .75), snih(7.9, 10.8, .20), strel(9.38, .28)
    # taxík vyletí z lesa
    drift("T", "b3", 1.1), svist(10.85, .75, .22, 200, 1800), dopad(11.55, .62, 62, .5), pruzina(11.60, .12, 95), snih(11.55, 12.2, .30), strel(12.12, .34, 2)
    motor("T", 12.2, 16.2, [(12.2, 950), (13.1, 760), (13.25, 3300), (13.7, 1100), (16.2, 760)], .50, [(12.2, .1), (13.1, .1), (13.2, 1), (13.7, .1), (16.2, .1)]), strel(13.62, .24)
    motor("T", 16.2, T_DIF, 780, .34, .1)
    for i in range(4):
        pruzina(T_POD + .10 + i * .42, .10, 130 - 8 * i)
    motor("T", T_DIF, T_RUC, [(T_DIF, 1500), (T_DIF + .3, 5200), (T_RUC - .1, 5000), (T_RUC, 2200)], .95, 1.), snih(T_DIF, T_RUC, .34)
    vrz(T_RUC + .42, .30, .24, 300, 560), cvak(T_RUC + .66, .3), motor("T", T_RUC, 22.82, 800, .30, .1)
    for i, f in enumerate((1240, 990, 1480)):                   # poklepání na klec
        rana(T_KAR + .40 + i * .16, .07, f)
    for i in range(5):                                          # kapr ve kbelíku
        lup(21.9 + .16 * i, .10, 200 + 40 * i, 420 + 60 * i)
    for t in (T_POD, T_DIF, T_RUC, T_KAR + .35, 13.10, slovo(5, 0) + .1):
        svist(t - .02, .20, .10, 900, 6000), cvak(t + .10, .12, 900)
    # start
    for z, g in (("E", .34), ("M", .30), ("T", .36)):
        motor(z, 24.32, T_JEDEM, [(24.32, 1000), (24.9, 3900), (25.2, 1700), (25.7, 4700), (26.0, 2300), (T_JEDEM, 5600)], g, .8)
    for i in range(3):
        add(efekty, slovo(7, i) - .04, skrinka(nota(69), .5), .16)
    add(efekty, T_JEDEM, skrinka(nota(81), .9), .22), vz("sub2", T_JEDEM, .5)
    for z, g in (("E", .62), ("M", .52), ("T", .62)):
        drift(z, "d3", g), drift(z, "m1", g * .9, dal=.25), drift(z, "m2", g * .95)
    drift("E", "v1", .80), drift("M", "v1", .34, dal=.5)        # z kabiny BMW
    snih(T_JEDEM, 30.1, .26), vz("screech1", T_JEDEM + .05, .12), strel(28.95, .30), vz("swipe", 27.66, .14), vz("swipe", 28.90, .14), strel(30.02, .26)
    # Patrik: ticho, cinknutí, průjezd, ticho
    cinkot(30.14, .06), vz("pass", 30.95, .10, .8, 1.4)
    for z, t, g in (("M", 31.15, .9), ("E", 31.47, .95), ("T", 31.80, .7)):
        motor(z, t - .55, t + .45, [(t - .55, 6300), (t - .05, 6500), (t + .08, 5100), (t + .45, 4800)], g * .8, [(t - .55, .1), (t, 1), (t + .45, .05)])
    snih(30.95, 32.0, .34), lup(31.86, .14, 380, 220), lup(32.05, .10, 500, 900)
    # rozhovor a chyba
    drift("M", "e1", .30), snih(33.1, 36.55, .07), drift("E", "e2", .52), snih(36.55, 39.26, .12)
    drift("E", "e3", .85), drift("E", "e4", .8), snih(39.26, 41.7, .34), vz("screech2", 39.3, .13, 0, 2.3)
    dopad(T_NARAZ, .85, 52, .7), snih(T_NARAZ, 42.25, .5), vz("sub2", T_NARAZ, .55)
    motor("E", T_NARAZ, 42.3, [(T_NARAZ, 2600), (42.3, 300)], .4, .2)
    sklouz(42.1, .48, 1500, 420, .06), dopad(42.62, .45, 95, .35), latka(42.62, .35, .16, 300, 2500)
    for i in range(22):                                         # hvězdičky nad autem: cinkavé kolečko
        add(efekty, T_NARAZ + .22 + i * .19, skrinka(nota((88, 91, 95, 91)[i % 4]), .5), .040 if t < 43.2 else .03)
    for i, t in enumerate(np.arange(T_NARAZ + .30, Z["f1"][0] - .1, .33)):       # relé výstražných světel
        cvak(t, .10, 2100 if i % 2 == 0 else 1500)
    motor("M", 43.22, 44.75, [(43.22, 3600), (44.75, 3300)], .34, .5), snih(43.22, 44.75, .10)
    motor("T", 44.75, T_LANO - .3, [(44.75, 1500), (45.6, 1100), (T_LANO - .3, 1500)], .42, .4)
    for t in np.arange(44.80, 45.75, .26):                      # couvání pípá
        add(efekty, t, np.sin(2 * np.pi * 1150 * cas(.13)) * obal(.13, .01, .02), .05)
    vrz(T_LANO - .32, .32, .26, 190, 520), motor("T", T_LANO - .3, 47.35, [(T_LANO - .3, 1800), (T_LANO, 4900), (47.35, 5200)], .9, 1.)
    vz("cork", T_LANO + .04, .9), dopad(T_LANO + .05, .5, 80, .3), sklouz(T_LANO + .08, .40, 420, 1500, .08), dopad(T_LANO + .72, .55, 66, .4), snih(T_LANO, 47.3, .30), cinkot(T_LANO + .06, .07)
    # tandem a nápis
    for z, g in (("E", .66), ("M", .56), ("T", .64)):
        drift(z, "f1", g), drift(z, "f2", g * .9), drift(z, "g1", g * .55, dal=.5)
    snih(47.35, 49.75, .30), snih(49.75, 52.0, .16), strel(48.52, .32), strel(49.7, .30), vz("swipe", 47.32, .16)
    sklouz(51.95, .85, 1300, 380, .05), latka(51.95, .9, .12, 400, 3000), lup(52.82, .2, 300, 700)
    # půlnoc
    vz("jasot", 53.25, .20), vz("ohen1", 53.2, .30, 0, 6.7, .3)
    for t0 in (53.10, 53.42, 53.60, 54.05, 54.30, 54.95, 55.62, 56.0, 56.60, 57.0, 57.62, 58.28, 58.90, 59.2):
        vybuch(t0 + .12, .22, True, 5)
    svist(58.68, .30, .10, 500, 3500), lup(59.0, .16, 500, 1000)
    # nezatažená ručka: cvaknutí, tiché kutálení po sněhu, dusot, za Arnyho větou vzdálené žuchnutí
    for t in (60.05, 60.65, 61.95, 62.55, 63.15):
        vybuch(t, .10, True, 5)
    vrz(T_ROZJ - .12, .30, .20, 170, 330), snih(T_ROZJ, 64.1, .11), snih(64.1, 66.5, .24)
    for i in range(13):
        dopad(64.40 + i * .165, .10, 120, .10)
    dopad(58.95, .34, 58, .6), snih(58.97, 59.5, .16), cinkot(59.05, .03)


# ---------------------------------------------------------------------------- hlasy a titulky
BARVY = dict(K="", J="\\c&H9BE89B&", M="\\c&HD49CFF&", A="\\c&H45C3FF&", P="\\c&H3CE6FF&", R="\\c&HA8F0A8&")
VELKA = {(2, 1): 118, (4, 0): 140, (6, 0): 140, (7, 3): 0, (13, 0): 126, (13, 1): 130, (18, 2): 118}
VYS = {"p1": 1330, "g1": 1500, "c5": 1500, "h2": 1500}


def hlasy():
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    slova, zisky = [], {}
    for i, (v, z) in enumerate(zip(SLOVA, ZAC)):
        cil, zdroj = os.path.join(ven, f"L{i:02d}.mp3"), os.path.join(HLASY, f"L{v['soubor']:02d}.mp3")
        if os.path.lexists(cil):
            os.remove(cil)
        os.symlink(zdroj, cil)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", cil, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        assert np.abs(a).max() > .05, f"věta {i} je v nahrávce potichu: {zdroj}"
        zisky[i] = float(np.clip(.12 / efektivni(a), .4, 6))
        slova.append([[a_, b_, f"{{\\pos(540,{VYS.get(zaber(z + a_), 1440)}){'' if not VELKA.get((i, j)) else chr(92) + 'fs' + str(VELKA[i, j])}{BARVY[v['kdo']]}}}{s}"] for j, (a_, b_, s) in enumerate(v["slova"])])
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


def vyrovnat():
    efekty[:] = np.tanh(efekty / .34) * .34
    q = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
    hudba[:] *= np.clip((.10 / np.sqrt((q[SR:] - q[:-SR]) / SR + 1e-9)) ** .4, .5, 1.6)
    hudba[:] *= np.interp(np.arange(len(hudba)) / SR, (0, film(7.6), film(7.9)), (.62, .62, 1))        # úvodní věty musí být slyšet nejvíc


if __name__ == "__main__":
    hudba_(), zvuky(), vyrovnat()
    HL, ZI = hlasy()
    sloz(D, HL, ZAC_F, sys.argv[2] if len(sys.argv) > 2 else "drift_FINAL.mp4", ef=1.0, ztis=.80, zisky=ZI, crf=19)
