"""Setrvačnost vlasů (Marmodl): dopočítá pohyb kostí vlasy_* z pohybu hlavy a celé postavy.

Použití v Blenderu, když je animace těla hotová:
    import vlasy; vlasy.dohoupni(bpy.data.objects["Marmodl_Kostra"], 1, 150)
Výsledek je akce „Vlasy“, která leží nad NLA stopami a mění jen vlasy. Po úpravě pohybu stačí spustit znovu.
"""
import math

import bpy
from mathutils import Quaternion, Vector

RETEZY = {"vlasy_zada": 1, "vlasy_L": -1, "vlasy_P": -1}      # +1 = visí za tělem, -1 = před tělem
TIHA = (.35, .65, .8)                                         # jak moc článek visí svisle bez ohledu na náklon hlavy
FREKV = (2.3, 1.9, 1.6)                                       # vlastní kmity (Hz), ke špičce pomalejší
TLUMENI, ZISK, SUB = .20, 1.5, 4


def _kosti(arm, r):
    return [arm.pose.bones["%s%d" % (r, i)] for i in (1, 2, 3)]


def dohoupni(arm, start, end, smycka=False, akce=None):
    """smycka=True: pohyb se opakuje (konec = začátek). akce: zapíše vlasy přímo do dané akce."""
    sc, ad = bpy.context.scene, arm.animation_data or arm.animation_data_create()
    if akce is None:
        stara = bpy.data.actions.get("Vlasy")
        if stara:
            bpy.data.actions.remove(stara)
        ad.action = bpy.data.actions.new("Vlasy")
    else:
        ad.action = akce
    dt, B, puvodni = sc.render.fps_base / sc.render.fps, arm.data.bones, sc.frame_current
    retezy = [r for r in RETEZY if r + "1" in B]
    # 1) cíle = kde by vlasy visely v klidu
    cile, stav = {r: [] for r in retezy}, []
    for f in range(start, end + 1):
        sc.frame_set(f)
        hl, hr = arm.pose.bones["head"], arm.pose.bones["chest"]
        MH, MC = hl.matrix @ B["head"].matrix_local.inverted(), hr.matrix @ B["chest"].matrix_local.inverted()
        qh = MH.to_quaternion()
        svisle = Quaternion((qh.w, 0, 0, qh.z)).normalized()
        W = arm.matrix_world.copy()
        stav.append((MH, MC, W))
        for r in retezy:
            p = MH @ B[r + "1"].head_local
            body = [p]
            for i in range(3):
                b = B["%s%d" % (r, i + 1)]
                p = p + qh.slerp(svisle, TIHA[i]) @ (b.tail_local - b.head_local)
                body.append(p)
            cile[r].append(body)
    n = len(stav)
    per = n - 1 if smycka and n > 2 else n

    def svet(r, k, i):
        if not smycka and n > 1 and not 0 <= k < n:       # před začátkem a po konci pohyb plynule pokračuje
            a_, b_ = (0, 1) if k < 0 else (n - 1, n - 2)
            return 2 * svet(r, a_, i) - svet(r, b_, i)
        k = k % per
        return stav[k][2] @ cile[r][k][i]
    # 2) tlumený kmitavý pohyb kolem cíle
    vych = {}
    for r in retezy:
        for i in (1, 2, 3):
            q, v, w = Vector(), Vector(), 2 * math.pi * FREKV[i - 1]
            for k in range(-4 * per if smycka and per > 1 else 0, n):
                a = (svet(r, k + 1, i) - 2 * svet(r, k, i) + svet(r, k - 1, i)) / dt ** 2 if n > 2 else Vector()
                a = Vector((a.x, a.y, 0)) + stav[k % per if smycka else k][2].to_3x3() @ Vector((0, a.z * .35 * RETEZY[r], 0))
                for _ in range(SUB):
                    v += (-ZISK * a - w * w * q - 2 * TLUMENI * w * v) * dt / SUB
                    q += v * dt / SUB
                mez = .055 * i
                if q.length > mez:
                    q, v = q * (mez / q.length), v * .8
                if k >= 0:
                    vych[r, k, i] = q.copy()
    # 3) směr článků -> rotace kostí; vlasy neprojdou hrudníkem ani zády
    pred = {}
    for k in range(n):
        MH, MC, W = stav[k]
        Wi, MCi = W.inverted().to_3x3(), MC.inverted()
        for r in retezy:
            G, p = MH.to_quaternion(), cile[r][k][0]
            for i, pb in enumerate(_kosti(arm, r), 1):
                b = pb.bone
                d0 = b.tail_local - b.head_local
                t = MCi @ (cile[r][k][i] + Wi @ vych[r, k, i])
                lim = b.tail_local.y
                t.y = max(t.y, lim - .004) if RETEZY[r] > 0 else min(t.y, lim + .004)
                d = ((MC @ t) - p).normalized()
                G2 = (G @ d0).rotation_difference(d) @ G
                Rq = b.matrix_local.to_quaternion()
                q = Rq.inverted() @ (G.inverted() @ G2) @ Rq
                if pb.name in pred:
                    q.make_compatible(pred[pb.name])
                pred[pb.name] = q
                pb.rotation_mode, pb.rotation_quaternion = "QUATERNION", q
                pb.keyframe_insert("rotation_quaternion", frame=start + k)
                p, G = p + d * d0.length, G2
    akce_ = ad.action
    sc.frame_set(puvodni)
    return akce_
