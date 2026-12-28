"""Stroje a ptáci pro sérii „Kočka v letadle“: červené letadlo a jeho RC dvojče, dopravní letadlo, vrtulník, holubi, Pepa z dráhy, Arnyho výstroj."""
from jadro3d import *          # noqa: F403
from stavba_herci import Pepa as _Pepa

O = bpy.data.objects
T = lambda *p: Matrix.Translation(V(p[0]) if len(p) == 1 else V(p))
Z4 = lambda s: Matrix.Diagonal((s, s, s, 1) if not hasattr(s, "__len__") else (*s, 1))


def R4(rz=0., rx=0., ry=0.):
    """Otočení v pořadí yaw → pitch → roll, stejně jako mají postavy."""
    return (Rz(rz) @ Rx(rx) @ Ry(ry)).to_4x4()


def zapec(o):
    """Zapeče obrys a hrany do sítě: rychlejší snímky a pravé instance."""
    if o.type != "MESH" or not o.modifiers or any(m.type == "ARMATURE" for m in o.modifiers):
        return o
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    return o


def zapec_vse(jm):
    for o in list(bpy.data.collections[jm].objects):
        zapec(o)


class Stroj:
    """Skupina dílů s klidovou maticí; dej(díl, matice dílu v prostoru stroje)."""
    def __init__(self, jm, predpona, kopie=None, tl=None):
        """kopie = přípona dalšího kusu; tl = silnější obrys pro malý model (m v měřítku stroje)."""
        if jm not in bpy.data.collections:
            nacti(jm)
        bpy.context.view_layer.update()
        self.d, self.klid, self.videt = {}, {}, True
        for o in list(bpy.data.collections[jm].objects):
            if not o.name.startswith(predpona):
                continue
            n = o.name[len(predpona):].split(".")[0]
            q = o
            if kopie:
                q = o.copy()
                q.name = f"{o.name}_{kopie}"
                sc.collection.objects.link(q)
                for m in q.modifiers:
                    if m.type == "SOLIDIFY" and tl:
                        m.thickness = tl * (.55 if m.thickness < .006 else 1)
            self.d[n], self.klid[n] = q, o.matrix_world.copy()
        self.M = Matrix.Identity(4)

    def zapec(self):
        for q in self.d.values():
            zapec(q)
        return self

    def ukaz(self, on, jen=None):
        for n, q in self.d.items():
            if jen is None or n in jen:
                q.hide_render = q.hide_viewport = not on

    def dej(self, n, *m):
        X = self.M @ self.klid[n]
        for q in m:
            X = X @ q
        self.d[n].matrix_world = X
        return X

    def bod(self, *p):
        return self.M @ V(p)


STUP = 11.2                                                    # sklon při stání na ostruze
DOTYK = V((0, -.735, -.910))                                   # kde se hlavní kola dotýkají země


class Letadlo(Stroj):
    """Malé letadlo: stoupani + = příď nahoru, naklon + = doprava, křidélka + = nakloní doprava, výškovka + = přitaženo, směrovka + = nos doprava, klapky 0…1."""
    def __init__(self, kopie=None, mer=1.):
        super().__init__("Cervene", "Cervene_", kopie, .024 if mer < .5 else None)
        self.mer = mer
        self.zapec()
        self.rez = False

    def poza(self, kde=(0, 0, 0), yaw=0, stoupani=0, naklon=0, kridelka=0, vyskovka=0, smerovka=0, klapky=0., vrtule=0., rychle=True, kola=0., plyn=.2, rez=False, pedaly=None, mer=None):
        s = self.mer if mer is None else mer
        self.uhly = (yaw, -stoupani, -naklon)
        self.M = T(kde) @ R4(yaw, -stoupani, -naklon) @ Z4(s)
        for n in self.d:
            if n not in ("kridelko_L", "kridelko_P", "klapka_L", "klapka_P", "vyskovka", "smerovka", "vrtule", "disk", "kolo_L", "kolo_P", "kolo_Z", "knipl", "plyn", "paka_klapek", "pedal_L", "pedal_P"):
                self.dej(n)
        e = lambda a, x="X": Matrix.Rotation(rad(a), 4, x)
        self.dej("kridelko_L", e(-kridelka)), self.dej("kridelko_P", e(kridelka))      # levé dolů, pravé nahoru = náklon doprava
        for st in "LP":
            self.dej("klapka_" + st, T(0, .10 * klapky, -.03 * klapky), e(-38 * klapky))
            self.dej("kolo_" + st, e(kola))
        self.dej("kolo_Z", e(kola * 2.3))
        self.dej("vyskovka", e(vyskovka)), self.dej("smerovka", e(-smerovka))
        self.dej("vrtule", e(vrtule, "Y")), self.dej("disk", e(vrtule * .13, "Y"))
        self.dej("knipl", e(-vyskovka * .55), e(-kridelka * .6, "Y")), self.dej("plyn", e(-28 + 62 * plyn)), self.dej("paka_klapek", e(30 - 62 * klapky))
        p = smerovka / 25 if pedaly is None else pedaly
        self.dej("pedal_L", T(0, .05 * p, 0)), self.dej("pedal_P", T(0, -.05 * p, 0))
        self.d["disk"].hide_render = not (rychle and self.videt)
        self.d["vrtule"].hide_render = not self.videt
        self.d["trup"].hide_render, self.d["trup_rez"].hide_render = rez or not self.videt, not rez or not self.videt
        return self.M

    def ukaz(self, on, jen=None):
        self.videt = on
        super().ukaz(on, jen)

    def zem(self, x, y, yaw=0, ocas=1., z=0., **kw):
        """Stojí nebo jede po zemi; ocas 1 = ostruha na zemi, 0 = letadlo ve vodorovné poloze."""
        s = self.mer
        a = STUP * ocas
        c = R4(yaw, -a) @ (DOTYK * s)
        return self.poza(kde=(x - c.x, y - c.y, z - c.z), yaw=yaw, stoupani=a, **kw)


class Jet(Stroj):
    def __init__(self):
        super().__init__("Jet", "Jet_")
        self.zapec()

    def poza(self, kde=(0, 0, 0), yaw=0, stoupani=0, naklon=0, klapky=0., stity=0., obracec=0., vetrak=0., kola=0., podvozek=1., winglet=True):
        """Počátek 3,30 m nad zemí (kola na zemi)."""
        self.M = T(kde) @ R4(yaw, -stoupani, -naklon)
        e = lambda a, x="X": Matrix.Rotation(rad(a), 4, x)
        for n in self.d:
            if n.startswith("klapka"):
                self.dej(n, T(0, .45 * klapky, -.16 * klapky), e(-36 * klapky))
            elif n.startswith("stit"):
                self.dej(n, e(52 * stity))
            elif n.startswith("obracec"):
                self.dej(n, T(0, 1.05 * obracec, 0))
            elif n.startswith("vetrak"):
                self.dej(n, e(vetrak, "Y"))
            elif n.startswith(("noha", "kolo")):
                q = n[5]
                st = V((2.45 if q == "L" else -2.45, .55, -1.35)) if q != "N" else V((0, -8.7, -1.55))
                X = self.klid[n]
                P = T(st) @ (e((1 - podvozek) * (88 if q == "L" else -88), "Y") if q != "N" else e((1 - podvozek) * -92)) @ T(-st)
                self.d[n].matrix_world = self.M @ P @ X @ (e(kola * (1.31 if q == "N" else 1)) if n.startswith("kolo") else Matrix.Identity(4))
                self.d[n].hide_render = podvozek < .03 or not self.videt
            else:
                self.dej(n)
        for st in "LP":
            self.d["winglet_" + st].hide_render = not (winglet and self.videt)
        return self.M

    def ukaz(self, on, jen=None):
        self.videt = on
        super().ukaz(on, jen)


class Vrtulnik(Stroj):
    def __init__(self):
        super().__init__("Vrtulnik", "Vrt_")
        self.zapec()

    def poza(self, kde=(0, 0, 0), yaw=0, stoupani=0, naklon=0, rotor=0., rychle=False):
        self.M = T(kde) @ R4(yaw, -stoupani, -naklon)
        e = lambda a, x="X": Matrix.Rotation(rad(a), 4, x)
        self.dej("trup"), self.dej("rotor", e(rotor, "Z")), self.dej("disk", e(rotor * .1, "Z")), self.dej("vyrovnavaci", e(rotor * 3.1))
        self.d["disk"].hide_render = not rychle


# ============================================================================ holubi
KRK, RAM, ZAP, KYC, OCAS = V((0, -.088, .238)), V((.056, -.050, .205)), V((.190, -.085, .205)), V((.036, -.004, .095)), V((0, .112, .148))


class Holub(Stroj):
    """Hlavní drzý holub se všemi klouby."""
    def __init__(self, kopie=None):
        super().__init__("Holub", "Holub_", kopie)
        self.zapec()

    def poza(self, kde=(0, 0, 0), yaw=0, pitch=0, roll=0, hlava=(0, 0, 0), vicka=.45, let=0., mav=(0., 0.), ocas=0., nohy=(0., 0.), mer=1.25, bryle=False, predkrk=0.):
        """hlava = (yaw, pitch, tilt); vicka 0 = vyvalené oči, .45 = znuděný, 1 = zavřené; let 1 = křídla rozevřená; mav = (paže, letky) ve stupních nahoru; ocas 0…1 vějíř; nohy = (výkyv L, P), 90 = složené."""
        self.M = T(kde) @ R4(yaw, pitch, roll) @ Z4(mer)
        on = let > .5
        self.dej("telo")
        H = T(0, -.028 * predkrk, .004 * predkrk) @ R4(hlava[0], hlava[1], hlava[2])
        self.HL = self.M @ T(KRK) @ H
        self.dej("hlava", H), self.dej("bryle", H)
        self.d["bryle"].hide_render = not (bryle and self.videt)
        for sg, st in ((1, "L"), (-1, "P")):
            K = self.klid["vicko_" + st]
            self.d["vicko_" + st].matrix_world = self.M @ T(KRK) @ H @ T(-KRK) @ K @ Matrix.Rotation(rad(-34 + 118 * vicka), 4, "X")
            a, b = (mav if not hasattr(mav[0], "__len__") else mav[0 if sg > 0 else 1])
            A = self.M @ T(sg * RAM.x, RAM.y, RAM.z) @ Matrix.Rotation(rad(-sg * a), 4, "Y")
            self.d["paze_" + st].matrix_world = A
            self.d["letky_" + st].matrix_world = A @ T(sg * (ZAP.x - RAM.x), ZAP.y - RAM.y, 0) @ Matrix.Rotation(rad(-sg * b), 4, "Y")
            self.dej("slozene_" + st)
            self.d["slozene_" + st].hide_render = on or not self.videt
            for n in ("paze_", "letky_"):
                self.d[n + st].hide_render = not on or not self.videt
            self.dej("noha_" + st, Matrix.Rotation(rad(nohy[0 if sg > 0 else 1]), 4, "X"))
        for i in range(7):
            self.dej(f"pero{i}", Matrix.Rotation(rad((3 - i) * (2.2 + 15 * ocas)), 4, "Z"), Matrix.Rotation(rad(-4 + 34 * ocas), 4, "X"))
        return self.M

    def ukaz(self, on, jen=None):
        self.videt = on
        super().ukaz(on, jen)


def let_mav(f, sila=1.):
    """Máchnutí křídel ve fázi f (otáčky): paže a letky, dolů rychleji než nahoru."""
    a = 2 * math.pi * f
    return 14 + 46 * sila * math.sin(a), -8 + 34 * sila * math.sin(a - 1.05)


def spoj(jm, casti):
    """Slepí kopie dílů (objekt, matice) do jedné sítě."""
    bm = bmesh.new()
    ms = []
    for o, M in casti:
        b2 = bmesh.new()
        b2.from_mesh(o.data)
        b2.transform(M)
        for f in b2.faces:
            m = o.data.materials[f.material_index]
            if m not in ms:
                ms.append(m)
            f.material_index = ms.index(m)
        me = bpy.data.meshes.new("t")
        b2.to_mesh(me)
        b2.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(jm)
    bm.to_mesh(me)
    bm.free()
    for m in ms:
        me.materials.append(m)
    return me


class Hejno:
    """N obyčejných holubů ze čtyř sdílených sítí (stojící tělo, hlava, letící tělo, křídla)."""
    def __init__(self, n, H):
        k_, d = H.klid, H.d
        rx = lambda a: Matrix.Rotation(rad(a), 4, "X")
        per = [(d[f"pero{i}"], k_[f"pero{i}"] @ Matrix.Rotation(rad((3 - i) * 2.4), 4, "Z") @ rx(-4)) for i in range(7)]
        per2 = [(d[f"pero{i}"], k_[f"pero{i}"] @ Matrix.Rotation(rad((3 - i) * 8.), 4, "Z")) for i in range(7)]
        hl = T(-KRK)
        self.me = {"stoj": spoj("HJ_stoj", [(d["telo"], k_["telo"])] + [(d[x + s], k_[x + s]) for x in ("slozene_", "noha_") for s in "LP"] + per),
                   "hlava": spoj("HJ_hlava", [(d["hlava"], hl @ k_["hlava"])] + [(d["vicko_" + s], hl @ k_["vicko_" + s] @ rx(-34 + 118 * .28)) for s in "LP"]),
                   "let": spoj("HJ_let", [(d["telo"], k_["telo"])] + [(d["noha_" + s], k_["noha_" + s] @ rx(82)) for s in "LP"] + per2)}
        for sg, st in ((1, "L"), (-1, "P")):
            self.me["paze_" + st], self.me["letky_" + st] = d["paze_" + st].data, d["letky_" + st].data
        self.o = []
        for i in range(n):
            q = {}
            for c, me in self.me.items():
                q[c] = bpy.data.objects.new(f"HJ{i}_{c}", me)
                sc.collection.objects.link(q[c])
                q[c].hide_render = True
            self.o.append(q)
        self.n = n

    def skryj(self, od=0):
        for q in self.o[od:]:
            for o in q.values():
                o.hide_render = True

    def stoj(self, i, kde, yaw=0, zob=0., hlava=0., mer=1.15, nakl=0.):
        """zob 0…1 = zobe ze země."""
        q = self.o[i]
        M = T(kde) @ R4(yaw) @ Z4(mer) @ T(0, 0, .095) @ R4(0, 34 * zob + nakl) @ T(0, 0, -.095)
        q["stoj"].matrix_world = M
        q["hlava"].matrix_world = M @ T(KRK) @ T(0, -.012 * zob, -.006 * zob) @ R4(hlava, 46 * zob)
        for c, o in q.items():
            o.hide_render = c not in ("stoj", "hlava")

    def let(self, i, kde, yaw=0, stoupani=0., naklon=0., f=0., sila=1., mer=1.15):
        q = self.o[i]
        a, b = let_mav(f, sila)
        M = T(kde) @ R4(yaw, -stoupani, -naklon) @ Z4(mer)
        q["let"].matrix_world, q["hlava"].matrix_world = M, M @ T(KRK) @ T(0, -.02, -.012)
        for sg, st in ((1, "L"), (-1, "P")):
            A = M @ T(sg * RAM.x, RAM.y, RAM.z) @ Matrix.Rotation(rad(-sg * a), 4, "Y")
            q["paze_" + st].matrix_world = A
            q["letky_" + st].matrix_world = A @ T(sg * (ZAP.x - RAM.x), ZAP.y - RAM.y, 0) @ Matrix.Rotation(rad(-sg * b), 4, "Y")
        for c, o in q.items():
            o.hide_render = c == "stoj"


# ============================================================================ Pepa a Arny
class Pepa(_Pepa):
    """Pepamodl z dráhy: šedá mikina, reflexní vesta, chrániče sluchu. Jen pracuje, nemluví."""
    def __init__(self):
        nacti("Pepamodl_letiste")
        self.arm, self.body = O["Pepamodl_Kostra"], O["Pepamodl"]
        self.casti = [self.body, O["Pepamodl_obrys"], O["Pepamodl_bunda"]]
        self.priprav(self.body)


def oblec_arnyho(A):
    """Mašle jde pryč (jen v načtené kopii), přibude vesta, šála a letecké brýle (na oči / na čele)."""
    for o, jm in ((A.body, "kocka_bila"), (A.face, "kocka_ruzova")):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if o.data.materials[f.material_index].name == jm], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    nacti("Arny_letec")
    q = {n: O["Arny_" + n] for n in ("vesta", "bryle", "bryle_celo", "sala_bila")}
    for o in q.values():
        o.parent, o.modifiers["Armature"].object = A.arm, A.arm
    return q
