"""
Kouř pro film „Ujíždí mi autobus!“: proudění spočítané na mřížce s buňkami 1 cm (řešení Navierových–Stokesových rovnic: unášení, vztlak, víření, nestlačitelnost přes FFT),
z hustoty se každý snímek udělají tři vnořené low-poly skořápky. Smyčka 48 snímků se ukládá do postavy/kour/<varianta>.npz.
  /opt/blender/blender -b --factory-startup -P bus_kour.py -- stoji | jede
Osy: proud vychází z počátku k +X, +Z je nahoru; délka v metrech.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NX, NY, NZ, H, DT, SM = 112, 48, 64, .01, 1 / 48, 48           # 112 × 48 × 64 cm po 1 cm; dva kroky na snímek; délka smyčky
VAR = dict(stoji=dict(v=.55, vitr=.10, vztlak=2.6, ubyva=1.15), jede=dict(v=.35, vitr=1.45, vztlak=1.1, ubyva=1.9))


def spocti(jm):
    P, rng = VAR[jm], np.random.default_rng(4)
    G = np.stack(np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing="ij")).astype(np.float32)
    kx, ky, kz = np.meshgrid(np.fft.fftfreq(NX), np.fft.fftfreq(NY), np.fft.rfftfreq(NZ), indexing="ij")
    K = np.stack([kx, ky, kz]).astype(np.float32)
    k2 = np.maximum((K ** 2).sum(0), 1e-9)
    u, d = np.zeros((3, NX, NY, NZ), np.float32), np.zeros((NX, NY, NZ), np.float32)
    zdr = ((G[0] - 5) / 3.2) ** 2 + ((G[1] - NY / 2) / 2.6) ** 2 + ((G[2] - 14) / 2.6) ** 2 < 1      # ústí výfuku Ø 5 cm
    okraj = np.minimum(1, np.minimum.reduce([(NX - 1 - G[0]) / 10, G[1] / 6, (NY - 1 - G[1]) / 6, (NZ - 1 - G[2]) / 8, G[2] / 3 + .2])).astype(np.float32)

    def vzorek(F, B):
        """Trilineární čtení pole F v místech B (v buňkách)."""
        B = [np.clip(b, 0, n - 1.001) for b, n in zip(B, (NX, NY, NZ))]
        I = [b.astype(np.int32) for b in B]
        f = [b - i for b, i in zip(B, I)]
        i0 = (I[0] * NY + I[1]) * NZ + I[2]
        out = 0
        F_ = F.reshape(-1, NX * NY * NZ)
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    out = out + F_[:, i0 + (a * NY + b) * NZ + c] * ((f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2]))
        return out

    sn = []
    for n in range(2 * (30 + 2 * SM)):                         # 30 snímků rozběh, pak dvě délky smyčky na prolnutí
        t = n * DT
        puls = 1 + .45 * np.sin(2 * np.pi * t * 5) * (jm == "stoji") + .25 * rng.standard_normal()
        u[0][zdr], u[1][zdr], u[2][zdr], d[zdr] = P["v"] * puls, .12 * rng.standard_normal(), .10 * rng.standard_normal(), 1.
        u[2] += DT * P["vztlak"] * d
        w = np.stack([np.gradient(u[2], axis=1) - np.gradient(u[1], axis=2), np.gradient(u[0], axis=2) - np.gradient(u[2], axis=0), np.gradient(u[1], axis=0) - np.gradient(u[0], axis=1)]) / H
        g = np.stack(np.gradient(np.sqrt((w ** 2).sum(0))))
        g /= np.sqrt((g ** 2).sum(0)) + 1e-6
        u += DT * .9 * H * np.stack([g[1] * w[2] - g[2] * w[1], g[2] * w[0] - g[0] * w[2], g[0] * w[1] - g[1] * w[0]])      # vrátí malé víry
        c = np.fft.rfftn(u, axes=(1, 2, 3))
        c -= K * ((K * c).sum(0) / k2)                         # nestlačitelnost
        u = np.fft.irfftn(c, s=(NX, NY, NZ), axes=(1, 2, 3)).astype(np.float32) * okraj
        vit = np.array([P["vitr"], 0, 0], np.float32)[:, None, None, None]
        B = G - (u + vit) * DT / H
        q = vzorek(np.concatenate([u, d[None]]), B).reshape(4, NX, NY, NZ)
        u, d = q[:3].astype(np.float32), (q[3] * np.exp(-DT * P["ubyva"]) * okraj).astype(np.float32)
        if n % 2 and n >= 60:
            sn.append(d.copy())
    A, B = sn[:SM], sn[SM:2 * SM]
    return [B[i] * (1 - i / SM) + A[i] * (i / SM) for i in range(SM)][::1], A, B


def skorapky(jm):
    import openvdb as vdb
    smes, B_ = spocti(jm)[0], 4
    assert np.isfinite(smes[0]).all() and .2 < smes[5].max() < 1.3, "simulace se rozutekla"
    ven = {}
    for i, d in enumerate(smes):
        d = d[:NX // B_ * B_, :, :NZ // B_ * B_].reshape(NX // B_, B_, NY // B_, B_, NZ // B_, B_).mean((1, 3, 5))      # počítá se po 1 cm, plošky jsou z kostek 4 cm
        for j, iso in enumerate((.045, .13, .32)):
            f = vdb.FloatGrid()
            f.copyFromArray(np.ascontiguousarray(d))
            v, t3, q4 = f.convertToPolygons(isovalue=iso, adaptivity=.3)
            ven[f"v{i}_{j}"] = (((v + .5) * B_ - (5, NY / 2, 14)) * H).astype(np.float32)
            ven[f"q{i}_{j}"] = np.concatenate([np.concatenate([t3, t3[:, 2:]], 1), q4]).astype(np.int32)
    os.makedirs(HERE + "/postavy/kour", exist_ok=True)
    np.savez_compressed(f"{HERE}/postavy/kour/{jm}.npz", **ven)
    print("KOUR", jm, "plošek na snímek", round(np.mean([len(ven[f"q{i}_0"]) + len(ven[f"q{i}_1"]) + len(ven[f"q{i}_2"]) for i in range(SM)])), "dosah", [round(float(x), 2) for x in np.concatenate([ven[f"v{i}_0"] for i in range(SM)]).max(0)])


if __name__ == "__main__":
    for a in sys.argv[sys.argv.index("--") + 1:]:
        skorapky(a)
