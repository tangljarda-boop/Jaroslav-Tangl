"""
Stažené 3D modely (Objaverse / Sketchfab, licence CC BY 4.0) převedené do stylu postav: barvy z textur přenesené na plošky, jednotné velikosti, méně plošek, oddělené pohyblivé díly.

Spuštění:  RADY_GLB=složka_s_glb  blender -b --factory-startup -P rady_modely.py [-- jména…]      vytvoří rady_modely/<jméno>.blend a rady_modely/AUTORI.md
"""
import json
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "rady_modely")
GLB = os.environ.get("RADY_GLB", "")
# jméno: (soubor, osa rozměru x/y/z, velikost v metrech, natočení předku k −Y, nejvíc plošek, {díl: vzor jména objektu}, "t" = ponechat obrázek)
MODELY = dict(
    skrin=("skrin_2", "z", 1.95, 0, 0, {}), stul=("stul_5", "y", 2.10, -90, 0, {}), zidle=("zidle_1", "z", 1.16, 0, 0, {}), monitor=("monitor_1", "x", .92, 0, 0, {"disp": "Object_4$"}),
    klavesnice=("klavesnice_3", "x", .46, 0, 0, {}), mikrofon=("mikrofon_2", "z", .30, 0, 1600, {}), softbox=("softbox_3", "z", 2.15, 0, 0, {}), reflektor=("softbox_1", "z", 1.75, 0, 0, {}),
    stativ=("stativ_0", "z", 1.22, 0, 3000, {}), fotak=("kamera_5", "x", .30, 0, 0, {}), kamera=("kamera_1", "z", .34, 0, 0, {}), knihovna=("knihovna_4", "z", 2.02, 0, 0, {}),
    monstera=("kytka_0", "z", 1.40, 0, 0, {}), sukulent=("kytka_2", "z", .34, 0, 0, {}), kaktus=("kaktus_0", "z", .36, 0, 0, {}), lampicka=("lampicka_4", "z", .50, 0, 1800, {}), lampa=("lampicka_0", "z", 1.66, 0, 0, {}),
    kreslo=("kreslo_1", "z", .98, 0, 0, {}), kytara=("kytara_4", "y", 1.02, 0, 0, {}), longboard=("skate_3", "y", .96, 0, 0, {}), ovladac=("ovladac_1", "x", .18, 0, 0, {}), sluchatka=("sluchatka_2", "z", .26, 0, 0, {}),
    hrnek=("hrnek_3", "z", .19, 0, 0, {}), lavalampa=("lavalampa_3", "z", .44, 0, 2600, {"lava": "LAVAMESH"}), projektor=("projektor_3", "z", .52, 0, 0, {"kolo1": "FilmWheel1", "kolo2": "FilmWheel2"}),
    koberec=("koberec_2", "x", 2.7, 0, 0, {}, "t"), strom=("strom_kocka_3", "z", 1.55, 0, 0, {}), klubko=("klubko_4", "z", .15, 0, 3000, {}), 
    megafon=("megafon_0", "x", .44, 0, 0, {}), pohar=("trofej_4", "z", .46, 0, 0, {}), budik=("budik_3", "z", .27, -90, 0, {}, "t"), stopky=("stopky_0", "z", .34, -90, 0, {}, "t"), kachna=("kachna_1", "z", .13, 0, 700, {}),
    robot=("robot_5", "z", 1.40, -18, 0, {"hlava": "cabeca|boca|Line001", "rl": "bra_esq|buraco_esq", "rp": "bra_dir|buraco_dir", "nl": "pe_esq", "np": "pe_dir"}), krabice=("krabice_4", "y", .62, 0, 0, {}), krabice2=("krabice_1", "x", .60, 0, 0, {}), popcorn=("popcorn_5", "z", .27, 0, 0, {}, "t"), pizzy=("pizza_2", "x", .42, 0, 0, {}, "t"),
    kalendar=("kalendar_0", "x", .52, 0, 2600, {}), televize=("televize_2", "z", .78, 0, 0, {"disp": "screen|glass|display"}), raketa=("raketa_2", "z", 2.6, 0, 0, {}, "t"), kuzel=("kuzel_4", "z", .52, 0, 0, {}),
    mesic=("planeta_0", "x", 2., 0, 0, {}), planetka=("planeta_3", "z", 2., 0, 0, {}), satelit=("satelit_1", "x", 2., 0, 0, {}), ufo=("ufo_1", "x", 1.3, 0, 0, {}, "t"), kosmonaut=("helma_3", "z", 1., 0, 0, {}, "t"),
    kos=("kos_5", "z", .92, 0, 0, {}), kufr=("kufr_1", "x", .62, 0, 0, {}, "t"), letadlo=("letadlo_1", "x", 1.3, 0, 0, {}), padak=("padak_1", "x", 1.6, 0, 0, {"mraky": "Object_5"}), komoda=("kartoteka_0", "x", 1.55, 0, 0, {}),
    kartoteka=("kartoteka_1", "z", 1.42, 0, 0, {"z1": "drawer_01", "z2": "drawer_02", "z3": "drawer_03", "z4": "drawer_04"}), nuzky=("nuzky_2", "z", .32, 0, 0, {}), vahy=("vahy_1", "z", .60, 0, 0, {}, "t"), lupa=("lupa_2", "z", .46, 0, 2600, {}),
    dort=("dort_4", "z", .64, 0, 11000, {}), dort2=("dort_0", "z", .30, 0, 0, {}), dort3=("dort_2", "x", .40, 0, 0, {}, "t"), dort4=("dort_1", "z", .20, 0, 0, {}), sporak=("trouba_1", "z", 2.05, 0, 6500, {"plamen": "Flame"}, "t"),
    hrnec=("hrnec_3", "x", .40, 0, 0, {}), hrnec2=("hrnec_4", "x", .36, 0, 0, {}), panev=("panev_0", "y", .42, 0, 0, {}, "t"), konev=("konev_1", "y", .38, 0, 0, {}), kino=("marquee_3", "z", 5.4, 0, 0, {}, "t"),
    sedadlo=("marquee_2", "z", 1.02, 0, 0, {}), cukrarna=("vyloha_4", "z", 4.4, 0, 0, {}), zmrzlina=("vyloha_1", "z", 4.8, 0, 0, {}), turniket=("turniket_0", "z", 1.08, 0, 0, {"ramena": "BaseGiratoria"}),
    prut=("prut_0", "z", 1.9, 0, 0, {"hacek": "hook"}), ryba=("ryba_2", "y", .34, 0, 0, {}, "t"), vetrak=("vetrak_2", "z", .56, 0, 3600, {"lopatky": "Object_15|Object_13"}), zebrik=("zebrik_2", "z", 2.3, 90, 0, {}), vysavac=("vysavac_0", "z", .70, 0, 0, {}),
    vaza=("vaza_1", "z", .34, 0, 0, {}, "t"), sitka=("motylek_3", "z", 1.35, 0, 2600, {}), srdce=("srdce_1", "x", .30, 0, 0, {}), koruna=("koruna_3", "x", .24, 0, 0, {}, "t"), konzerva=("konzerva_1", "z", .24, 0, 0, {}), ruka=("ruka_4", "z", 3.0, 0, 0, {}),
)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
_OBR = {}


def obrazek(im):
    if im.name not in _OBR:
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        _OBR[im.name] = a.reshape(h, w, 4)
    return _OBR[im.name]


def zdroj(m):
    """Barva materiálu: (obrázek nebo None, násobek, svítí, průhlednost)."""
    if m is None or not m.use_nodes:
        return None, np.ones(3), 0., 1.
    N = m.node_tree.nodes
    b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        im = next((n.image for n in N if n.type == "TEX_IMAGE" and n.image), None)
        e = next((n for n in N if n.type in ("EMISSION", "BSDF_DIFFUSE")), None)
        return im, np.array(e.inputs[0].default_value[:3]) if e and im is None else np.ones(3), 0., 1.
    s, f = b.inputs["Base Color"], np.array(b.inputs["Base Color"].default_value[:3])
    im = None
    if s.is_linked:
        f, n = np.ones(3), s.links[0].from_node
        fronta = [n]
        while fronta:
            n = fronta.pop(0)
            if n.type == "TEX_IMAGE" and n.image:
                im = n.image
                break
            for i in n.inputs:
                if i.is_linked:
                    fronta.append(i.links[0].from_node)
                elif n.type == "MIX" and i.type == "RGBA" and i.name in ("A", "B"):
                    f = f * np.array(i.default_value[:3])
    em = b.inputs["Emission Strength"].default_value * max(b.inputs["Emission Color"].default_value[:3]) if not b.inputs["Emission Color"].is_linked else 0.
    al = b.inputs["Alpha"].default_value if not b.inputs["Alpha"].is_linked else 1.
    tr = b.inputs["Transmission Weight"].default_value
    return im, f, em, min(al, 1 - .8 * tr)


def barvy(o, syt=1.12):
    """Průměrná barva textury na každé ploše → atribut Barva; vrací třídu plochy (0 mat, 1 svítí, 2 sklo)."""
    me = o.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl, tp = np.empty(nt * 3, int), np.empty(nt, int)
    me.loop_triangles.foreach_get("loops", tl), me.loop_triangles.foreach_get("polygon_index", tp)
    tl = tl.reshape(-1, 3)
    mi = np.empty(len(me.polygons), int)
    me.polygons.foreach_get("material_index", mi)
    uv = None
    if me.uv_layers.active:
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
    vc = me.color_attributes.active_color
    C, trida = np.ones((nt, 3)), np.zeros(len(me.polygons), int)
    bar = np.random.default_rng(1).dirichlet((1, 1, 1), 24)
    for i, m in enumerate(o.data.materials or [None]):
        im, f, em, al = zdroj(m)
        w = mi[tp] == i
        if im is not None and uv is not None and im.size[0]:
            a = obrazek(im)
            q = np.einsum("kb,tbc->tkc", bar, uv[tl[w]])
            x, y = (q[..., 0] % 1 * a.shape[1]).astype(int) % a.shape[1], (q[..., 1] % 1 * a.shape[0]).astype(int) % a.shape[0]
            p = a[y, x]
            v = np.where(p[..., 3:] > .4, 1., .02)
            C[w] = (lin(p[..., :3]) * v).sum(1) / v.sum(1) * f
        else:
            C[w] = f
        trida[mi == i] = 1 if em > .6 else 2 if al < .55 or m and "GLASS" in m.name else 0
    if vc and all(zdroj(m)[0] is None for m in o.data.materials):
        d = np.empty(len(vc.data) * 4, np.float32)
        vc.data.foreach_get("color", d)
        d = d.reshape(-1, 4)[:, :3]
        lv = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", lv)
        C = C * d[(tl if vc.domain == "CORNER" else lv[tl])].mean(1)
    pl = np.empty(nt)
    P = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", P)
    lv = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", lv)
    q = P.reshape(-1, 3)[lv[tl]]
    pl = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) + 1e-12
    S, W = np.zeros((len(me.polygons), 3)), np.zeros(len(me.polygons))
    np.add.at(S, tp, C * pl[:, None]), np.add.at(W, tp, pl)
    S /= np.maximum(W, 1e-12)[:, None]
    g = S @ (.2126, .7152, .0722)
    S = np.clip(g[:, None] + (S - g[:, None]) * syt, 0, 1)
    return S, trida


def material(jm, svit=0., sklo=False):
    m = bpy.data.materials.get(jm) or bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if not any(n.type == "ATTRIBUTE" for n in nt.nodes):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Barva"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .72, .18
        if svit:
            nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = svit
        if sklo:
            b.inputs["Alpha"].default_value, b.inputs["Roughness"].default_value = .28, .15
    return m


def s_obrazkem(o, jm, strana=512):
    """Ponechá obrázek (zmenšený), jen sjednotí drsnost."""
    for i, m in enumerate(o.data.materials):
        im, f, em, al = zdroj(m)
        n = bpy.data.materials.new(f"r_{jm}_{i}")
        n.use_nodes = True
        nt = n.node_tree
        b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .72, .18
        if im is not None:
            t = nt.nodes.new("ShaderNodeTexImage")
            if max(im.size) > strana:
                k = strana / max(im.size)
                im.scale(max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k)))
            im.name = f"r_{jm}_{i}"
            t.image = im
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            if em > .6:
                nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = 1.
        else:
            b.inputs["Base Color"].default_value = (*f, 1)
        o.data.materials[i] = n


def spoj(L, jm):
    """Objekty → jeden objekt se zapečenou polohou."""
    for o in L:
        if o.data.users > 1:
            o.data = o.data.copy()
        M = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(M)
        if M.determinant() < 0:
            o.data.flip_normals()
        while len(o.data.uv_layers) > 1:
            o.data.uv_layers.remove(o.data.uv_layers[-1])
        if o.data.uv_layers:
            o.data.uv_layers[0].name = "UV"
        o.modifiers.clear()
        if o.data.shape_keys:
            o.shape_key_clear()
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
        bpy.ops.object.join()
    L[0].name = L[0].data.name = jm
    return L[0]


def preved(jm, soubor, osa, vel, yaw, nejvic, dily, *rezim):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _OBR.clear()
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, soubor + ".glb"))
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    ms = [o for o in sc.objects if o.type == "MESH" and len(o.data.polygons) and not (soubor == "ruka_4" and o.name.startswith("Ico"))]
    for o in ms:
        if any(m.type == "ARMATURE" for m in o.modifiers):
            d = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            o.data = bpy.data.meshes.new_from_object(d)
    sk = {}
    for o in ms:
        sk.setdefault(next((d for d, rx in dily.items() if re.search(rx, o.name)), ""), []).append(o)
    H = [spoj(L, f"{jm}_{d}" if d else jm) for d, L in sorted(sk.items())]
    for o in list(sc.objects):
        if o not in H:
            bpy.data.objects.remove(o)
    R = Matrix.Rotation(np.radians(yaw), 4, "Z")
    for o in H:
        o.data.transform(R)
    P = np.concatenate([np.array([tuple(v.co) for v in o.data.vertices]) for o in H])
    a, b = P.min(0), P.max(0)
    i = "xyz".index(osa)
    if abs(yaw) % 180 == 90 and osa in "xy":
        i = 1 - i
    s = vel / (b[i] - a[i])
    M = Matrix.Scale(s, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))
    n = sum(len(o.data.polygons) for o in H)
    for o in H:
        o.data.transform(M)
        if nejvic and n > nejvic:
            d = o.modifiers.new("d", "DECIMATE")
            d.ratio, d.use_collapse_triangulate = nejvic / n, True
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear()
            o.data = me
            me.name = o.name
        if rezim:
            s_obrazkem(o, o.name)
        else:
            C, tr = barvy(o)
            me = o.data
            for x in list(me.color_attributes):
                me.color_attributes.remove(x)
            at = me.attributes.new("Barva", "FLOAT_COLOR", "CORNER")
            tot = np.empty(len(me.polygons), int)
            me.polygons.foreach_get("loop_total", tot)
            at.data.foreach_set("color", np.repeat(np.c_[C, np.ones(len(C))], tot, 0).astype(np.float32).ravel())
            me.materials.clear()
            for x in (material("r_mat"), material("r_svit", 1.6), material("r_sklo", sklo=True)):
                me.materials.append(x)
            me.polygons.foreach_set("material_index", tr.astype(np.int32))
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
        o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
        o.data.validate()
        o.data.update()
    ko = bpy.data.collections.new(jm)
    for o in H:
        ko.objects.link(o)
    bpy.data.libraries.write(os.path.join(OUT, jm + ".blend"), {ko}, compress=True, fake_user=True)
    P = np.concatenate([np.array([tuple(v.co) for v in o.data.vertices]) for o in H])
    print("HOTOVO", jm, [round(float(x), 2) for x in P.max(0) - P.min(0)], [(o.name, len(o.data.polygons)) for o in H], round(os.path.getsize(os.path.join(OUT, jm + ".blend")) / 1024), "kB")


if __name__ == "__main__":
    a_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    d_ = next((x for x in a_ if "/" in x), "0/1").split("/")
    jm_ = [x for x in a_ if "/" not in x] or list(MODELY)[int(d_[0])::int(d_[1])]
    for j in jm_:
        try:
            preved(j, *MODELY[j])
        except Exception as e:
            print("CHYBA", j, repr(e)[:200])
