"""
Kreslený vzhled, část v Blenderu: materiály se vzorem (prkna, šindele, kameny…), z nichž se obtáhne každý dílek, a dvě vykreslení na jednu kresbu:
  *_c.exr  „cary“   – plné rozlišení, 1 vzorek: barva bez světla, normála, hloubka, číslo dílku, vlastní svit
  *_s.exr  „svetlo“ – poloviční rozlišení: osvětlený obraz a barva bez světla (jejich podíl = světlo)
Z těch dvou souborů udělá kresbu kresba.py.
"""
import hashlib
import json
import os

from jadro3d import *          # noqa: F401,F403
from jadro3d import V, bpy, bsdf, math, r, sc, srgb, uzel

VL = sc.view_layers[0]
CIS = lambda s: int(hashlib.md5(s.encode()).hexdigest()[:6], 16) / 0xFFFFFF


def _math(nt, op, *vst):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate(vst):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def dilky(m, typ, a=.18, b=.4, barva=.16, osa=None, k=.0):
    """Rozdělí povrch na dílky; každý dostane vlastní číslo (obtáhne se tuší) a trochu jinou barvu.
    typ: „svisle“ prkna široká a, „lezate“ trámy vysoké a, „sindel“ řady výšky a a šířky b, „kamen“ nepravidelné kameny a×b, „dlazba“ na zemi, „delka“ prkna podél osy (osa = 0/1/2) široká a."""
    m["dilky"] = 1
    nt = m.node_tree
    tc, se = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], se.inputs[0])
    x, y, z = se.outputs
    xy = _math(nt, "ADD", x, y)
    if typ in ("kamen", "dlazba"):
        vo, cm = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeCombineXYZ")
        vo.inputs["Randomness"].default_value = .8
        vo.inputs["Scale"].default_value = 1.
        for i, q in enumerate((_math(nt, "DIVIDE", xy if typ == "kamen" else x, b), _math(nt, "DIVIDE", z if typ == "kamen" else y, a))):
            nt.links.new(q, cm.inputs[i])
        nt.links.new(cm.outputs[0], vo.inputs["Vector"])
        cislo = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vo.outputs["Color"], cislo.inputs[0])
        c = cislo.outputs[0]
    else:
        if typ == "svisle":
            u, w = _math(nt, "FLOOR", _math(nt, "DIVIDE", xy, a)), 0.
        elif typ == "lezate":
            u, w = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, a)), 0.
        elif typ == "delka":
            u, w = _math(nt, "FLOOR", _math(nt, "DIVIDE", _math(nt, "ADD", (x, y, z)[osa], k), a)), 0.
        else:
            u = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, a))
            w = _math(nt, "FLOOR", _math(nt, "ADD", _math(nt, "DIVIDE", xy, b), _math(nt, "MULTIPLY", u, .37)))
        cm, wn = nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeTexWhiteNoise")
        wn.noise_dimensions = "3D"
        for i, q in enumerate((u, w)):
            if isinstance(q, float):
                cm.inputs[i].default_value = q
            else:
                nt.links.new(q, cm.inputs[i])
        nt.links.new(cm.outputs[0], wn.inputs[0])
        c = wn.outputs["Value"]
    b_ = bsdf(m)
    if barva:
        zak = b_.inputs["Base Color"].default_value[:3]
        ra = nt.nodes.new("ShaderNodeValToRGB")
        ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (*[q * (1 - barva * 1.5) for q in zak], 1), (*[min(1, q * (1 + barva)) for q in zak], 1)
        nt.links.new(c, ra.inputs[0]), nt.links.new(ra.outputs[0], b_.inputs["Base Color"])
    m["cislo"] = 1
    nt["cislo_uzel"], nt["cislo_vystup"] = c.node.name, [i for i, q in enumerate(c.node.outputs) if q == c][0]
    return m


def cislovani():
    """Každému materiálu přidá výstup „cislo“ (materiál + objekt + dílek) – podle něj se kreslí linky."""
    if "cislo" not in [a.name for a in VL.aovs]:
        a = VL.aovs.add()
        a.name, a.type = "cislo", "VALUE"
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("hotovo_cislo"):
            continue
        nt = m.node_tree
        m["hotovo_cislo"] = 1
        oi, wn, cm, ao = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeTexWhiteNoise"), nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeOutputAOV")
        ao.aov_name, wn.noise_dimensions = "cislo", "3D"
        cm.inputs[1].default_value = CIS(m.name) * 97
        nt.links.new(oi.outputs["Random"], cm.inputs[0])
        if m.get("cislo"):
            nt.links.new(nt.nodes[nt["cislo_uzel"]].outputs[nt["cislo_vystup"]], cm.inputs[2])
        nt.links.new(cm.outputs[0], wn.inputs[0]), nt.links.new(wn.outputs["Value"], ao.inputs["Value"])


def pruchody():
    VL.use_pass_normal = VL.use_pass_z = VL.use_pass_diffuse_color = VL.use_pass_emit = True
    r.film_transparent = True
    r.image_settings.media_type = "MULTI_LAYER_IMAGE"
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.exr_codec = "OPEN_EXR_MULTILAYER", "16", "ZIP"
    r.use_persistent_data = True
    cislovani()


def kresli(cesta, sir=1188, vys=2112, spp=16, mensi=.5, odrazy=2, svetla=True, cary=True, navic=None):
    """Vykreslí obě části jedné kresby do cesta_c.exr a cesta_s.exr; nakonec zapíše cesta_k.json (kamera a navic = údaje pro kresliče)."""
    cy = sc.cycles
    r.resolution_x, r.resolution_y = sir, vys
    if svetla:
        r.resolution_percentage, r.filepath = int(100 * mensi), cesta + "_s.exr"
        cy.samples, cy.use_denoising, cy.max_bounces, cy.diffuse_bounces = spp, True, odrazy, odrazy
        cy.pixel_filter_type = "BLACKMAN_HARRIS"
        bpy.ops.render.render(write_still=True)
    if cary:
        r.resolution_percentage, r.filepath = 100, cesta + "_c.exr"
        cy.samples, cy.use_denoising, cy.max_bounces = 1, False, 0
        cy.pixel_filter_type = "BOX"
        cy.filter_width = .01
        L = [o for o in sc.objects if o.type == "LIGHT" and not o.hide_render]
        for o in L:
            o.hide_render = True
        bpy.ops.render.render(write_still=True)
        for o in L:
            o.hide_render = False
        cy.filter_width = 1.5
    bpy.context.view_layer.update()
    json.dump({"kam": [list(q) for q in sc.camera.matrix_world.to_3x3()], **(navic or {})}, open(cesta + "_k.tmp", "w"))
    os.replace(cesta + "_k.tmp", cesta + "_k.json")            # hotový json = kresba je připravená ke stylizaci


def hloubka(cesta, sir, vys):
    """Jen hloubka scény v poloviční velikosti do cesta_h.exr (doplnění ke kresbám, které ji nemají)."""
    cy = sc.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = sir, vys, 50, cesta + "_h.exr"
    cy.samples, cy.use_denoising, cy.max_bounces, cy.pixel_filter_type, cy.filter_width = 1, False, 0, "BOX", .01
    bpy.ops.render.render(write_still=True)
