"""
Nahrávky hlasu → jednotlivé věty s časy slov.  RADY_NAHRAVKY=složka python3 rady_strih.py   (d1–d4.mp3, w1–w4.json z přepisu, davky.json se scénářem)
Vytvoří rady_hlas/v000.mp3… a rady_hlas/slova.json; nahrávka, která ještě není, dostane odhad délky podle počtu znaků.
"""
import difflib
import json
import os
import re
import subprocess
import unicodedata

import numpy as np

S, H, SR = os.environ["RADY_NAHRAVKY"] + "/", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rady_hlas") + "/", 44100
CIS = {"70": "sedmdesat", "75": "sedmdesatpet", "12": "dvanact", "86": "osmdesatsest", "100": "sto", "000": "tisic", "47": "ctyricetsedm", "6": "sest", "2": "dve", "10": "deset", "500": "petset", "5": "pet", "3": "tri", "20": "dvacet", "2024": "dvatisicedvacetctyri", "2025": "dvatisicedvacetpet", "1": "jedno"}
UTISIT = {}     # (věta) → násobek hlasitosti, kdyby některá vyčnívala
norm = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum())
vety = lambda s: re.findall(r".+?[.?!]+(?=\s+[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]|$)", s)
OUT = []
for n, davka in enumerate(json.load(open(S + "davky.json")), 1):
    L = [(kdo[0], v.strip()) for kdo, text in davka for v in vety(text)]
    if not os.path.exists(f"{S}d{n}.mp3") or not os.path.exists(f"{S}w{n}.json"):
        for kdo, v in L:
            sl, t, out = v.split(), 0., []
            for s in sl:
                d = .10 + .058 * len(s)
                out.append([round(t, 2), round(t + d, 2), s])
                t += d + (.18 if s[-1] in ",:" else .02)
            OUT.append(dict(kdo=kdo, text=v, dl=round(t, 2), mezera=.4, slova=out, odhad=True))
        continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{S}d{n}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    q = 441
    e = np.sqrt((x[:len(x) // q * q].reshape(-1, q) ** 2).mean(1))
    hl = e > max(.003, np.sort(e)[int(.95 * len(e))] * .05)
    W = [(CIS.get(norm(s), norm(s)), a, b) for a, b, s, *_ in json.load(open(f"{S}w{n}.json"))]
    A, tA = "", []
    for s, a, b in W:
        A += s
        tA += [(a + (b - a) * j / len(s), a + (b - a) * (j + 1) / len(s)) for j in range(len(s))]
    B = "".join(norm(v) for _, v in L)
    M = np.full((len(B), 2), np.nan)
    for m in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for j in range(m.size):
            M[m.b + j] = tA[m.a + j]
    print("nahrávka", n, "shoda znaků", round(float((~np.isnan(M[:, 0])).mean()), 3))
    ok, ix = ~np.isnan(M[:, 0]), np.arange(len(B))
    for c in (0, 1):
        M[:, c] = np.interp(ix, ix[ok], M[ok, c])
    # hranice vět = nejtišší místo mezi posledním a prvním slovem
    n1, H_ = 0, [0]
    for kdo, v in L[:-1]:
        n1 += len(norm(v))
        a, b = int(max(0, M[n1 - 1, 1] - .10) * 100), int(min(len(e) / 100, M[n1, 0] + .12) * 100)
        b = max(b, a + 6)
        z = np.convolve(e[a:b], np.ones(5) / 5, "same")
        H_.append(a + int(np.argmin(z)))
    H_.append(len(e))
    n1 = 0
    kon = 0
    for (kdo, v), a, b in zip(L, H_, H_[1:]):
        ii = np.nonzero(hl[a:b])[0] + a
        z, ko = max(a, ii[0] - 4), min(b, ii[-1] + 8)
        if OUT and kon:
            OUT[-1]["mezera"] = round((z - kon) / 100, 2)
        kon = ko
        # pauzy delší než 0,45 s uvnitř věty zkrátit
        use, st, j = [], z, z
        while j < ko:
            if not hl[j]:
                m = j
                while m < ko and not hl[m]:
                    m += 1
                if m < ko and m - j > 45:
                    use.append((st, j + 20))
                    st = m - 20
                j = m
            else:
                j += 1
        use.append((st, ko))
        P, mapa, dl = [], [], 0.
        for p, r in use:
            s = x[p * q:r * q].copy()
            f = min(300, len(s) // 4)
            s[:f] *= np.linspace(0, 1, f)
            s[-f:] *= np.linspace(1, 0, f)
            P.append(s)
            mapa.append((p / 100, r / 100, dl))
            dl += (r - p) / 100
        i = len(OUT)
        y = np.concatenate(P) * UTISIT.get(i, 1.)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", f"{H}v{i:03d}.mp3"], input=y.astype(np.float32).tobytes(), check=True)

        def cas(t):
            for p, r, n0 in mapa:
                if t <= r:
                    return n0 + max(0., t - p)
            return dl
        out = []
        for s in v.split():
            l = len(norm(s))
            if l:
                out.append([round(cas(M[n1, 0]), 2), round(min(dl, cas(M[n1 + l - 1, 1])), 2), s])
                n1 += l
        # pusa: 0–3 po dvanáctinách vteřiny; důrazy: hlasitá místa aspoň 0,9 s od sebe
        h = np.sqrt(np.convolve(y ** 2, np.ones(2646) / 2646, "same"))
        h = h / max(np.sort(h)[int(.9 * len(h))], 1e-6)
        u = [int(np.digitize(h[int(c * SR / 12):int((c + 1) * SR / 12)].mean(), (.14, .45, .8))) for c in range(int(dl * 12) + 1) if int(c * SR / 12) < len(h)]
        du = []
        for c in sorted(range(0, len(h) - 1, 2205), key=lambda c: -h[c]):
            if h[c] > .8 and .15 < c / SR < dl - .3 and all(abs(c / SR - d) > .9 for d in du):
                du.append(round(c / SR, 2))
        OUT.append(dict(kdo=kdo, text=v, dl=round(dl, 2), mezera=.4, slova=out, usta=u, duraz=sorted(du)))
    kon = 0
json.dump(OUT, open(H + "slova.json", "w"), ensure_ascii=False, indent=0)
for i, r in enumerate(OUT):
    print(i, r["kdo"], r["dl"], r["mezera"], "~" if r.get("odhad") else "", r["text"][:90])
print("celkem", round(sum(r["dl"] for r in OUT), 1), "s vět,", round(sum(r["dl"] + r["mezera"] for r in OUT), 1), "s s pauzami")
