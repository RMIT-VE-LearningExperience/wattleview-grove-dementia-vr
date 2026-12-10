"""v3: bake elderly posture + head lift into a copy of RT_AS_RelaxedIdle_R3.

    import posture_bake as pb, v3
    v3.use_seq(pb.SRC); unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(30)
    ref = pb.capture_ref(v3.drv())   # world rotations + joint positions of the idle at one frame
    pb.bake_deferred(ref=ref)        # writes /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3

Offsets are ANATOMICAL rotations in the character frame (she faces +X, her right is +Y, up is +Z),
not bone-local Euler angles: the MetaHuman bone axes do not line up with the body axes (spine local
axes sit about 23 deg off), so a local-axis offset bends her sideways. Each world rotation Q is turned
into a constant local offset  inv(Qw) * Q * Qw  from the bone's world rotation Qw at the reference
frame, then  local' = local * offset . Offsets add up along a chain (child world angle = sum).

Chain sums (world pitch, + = forward/down):
  pelvis -2 (posterior tilt), thighs 0 (net -2: knees forward), calves +4 (net +2), feet -2 (net 0)
  spine 3/5/4 -> chest +10 net, neck_01 +5 -> +15, neck_02 -4, head -11 -> head 0 = idle gaze (lifted)

Translation fix: set_bone_track_keys stores translations that then evaluate with a constant per-bone
offset on top (pelvis +9.67 cm: a retarget-style offset applied a second time). TFIX holds
(baked - source) per bone from a plain re-key; bake() writes translation - TFIX so it reads back exact.
"""
import math
import unreal

SRC = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3"
DST = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3"
FPS = 30.0

# kinds: flex = pitch about the lateral axis (+ = top of the bone forward / knee bend / foot back)
#        turn = about up (+ = face to her right), clav_fwd / clav_down, arm_in (internal rotation),
#        elbow (more elbow bend, about the real elbow hinge)
POSTURE = {
    "pelvis": {"flex": -2}, "thigh_l": {"flex": 0}, "thigh_r": {"flex": 0},
    "calf_l": {"flex": 4}, "calf_r": {"flex": 4}, "foot_l": {"flex": -2}, "foot_r": {"flex": -2},
    # the source idle already holds the neck 21 deg and the head 12 deg forward of vertical, so the
    # spec values (5/8/6, neck 8) gave a 46 deg neck: reduced to chest +10 net, neck +5
    "spine_03": {"flex": 3}, "spine_04": {"flex": 5}, "spine_05": {"flex": 4},
    "neck_01": {"flex": 5}, "neck_02": {"flex": -4}, "head": {"flex": -11},
    "clavicle_l": {"clav_fwd": 3, "clav_down": 5}, "clavicle_r": {"clav_fwd": 3, "clav_down": 5},
    "upperarm_l": {"arm_in": 0}, "upperarm_r": {"arm_in": 0},
    "lowerarm_l": {"elbow": 10}, "lowerarm_r": {"elbow": 10},
}

# head lift keys on top of POSTURE: starts down, level by about 3 s, small turn to her left about 9 s
HEAD_KEYS = [
    (0.0, {"head": {"flex": 10}, "neck_02": {"flex": 4}}),
    (2.0, {"head": {"flex": 10}, "neck_02": {"flex": 4}}),
    (3.5, {"head": {"flex": 0}, "neck_02": {"flex": 0}}),
    (8.5, {"head": {"flex": 0}, "neck_02": {"flex": 0}}),
    (10.0, {"head": {"flex": 2, "turn": -12}, "neck_02": {"turn": -5}}),
    (99.0, {"head": {"flex": 2, "turn": -12}, "neck_02": {"turn": -5}}),
]

BODY_YAW = 22.0   # the idle's hips and shoulders face +22 deg yaw in world (measured at f150)

CHILD = {"upperarm_l": "lowerarm_l", "upperarm_r": "lowerarm_r", "lowerarm_l": "hand_l", "lowerarm_r": "hand_r"}
REF_BONES = sorted(set(POSTURE) | {"head", "neck_02", "hand_l", "hand_r"})


def _smooth(t):
    return t * t * (3 - 2 * t)


def head_at(sec):
    for (t0, a), (t1, b) in zip(HEAD_KEYS, HEAD_KEYS[1:]):
        if t0 <= sec <= t1:
            w = _smooth((sec - t0) / (t1 - t0)) if t1 > t0 else 0.0
            out = {}
            for bone in set(a) | set(b):
                da, db = a.get(bone, {}), b.get(bone, {})
                out[bone] = {k: da.get(k, 0) * (1 - w) + db.get(k, 0) * w for k in set(da) | set(db)}
            return out
    return {}


# ---- small vector / quat helpers (plain tuples, Hamilton quats (x, y, z, w)) ----
def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _aa(axis, deg):
    ax = _norm(axis)
    h = math.radians(deg) / 2
    s = math.sin(h)
    return unreal.Quat(ax[0] * s, ax[1] * s, ax[2] * s, math.cos(h))


def _v(u):
    return (u.x, u.y, u.z)


def capture_ref(comp):
    """World rotations and joint positions of the bones at the current pose (the driver must show SRC)."""
    ref = {}
    for b in REF_BONES:
        t = comp.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_WORLD)
        ref[b] = {"q": t.rotation, "p": _v(t.translation)}
    return ref


def world_axis(bone, kind, ref):
    """Unit world axis such that a POSITIVE angle gives the semantic motion (right-hand rule)."""
    left = bone.endswith("_l")
    if kind == "flex":       # +Y: up tips to +X (forward); a down-pointing bone swings back
        return (0.0, 1.0, 0.0)
    if kind == "turn":       # +Z: forward tips to +Y (her right)
        return (0.0, 0.0, 1.0)
    if kind == "clav_fwd":   # left clavicle points -Y: +Z moves its tip +X; right is mirrored
        return (0.0, 0.0, 1.0) if left else (0.0, 0.0, -1.0)
    if kind == "clav_down":  # left: +X axis moves the -Y tip down; right mirrored
        return (1.0, 0.0, 0.0) if left else (-1.0, 0.0, 0.0)
    if kind in ("add", "flexb"):
        # v3d: the idle stands turned BODY_YAW deg; f = body forward, r = body right (world)
        a = math.radians(BODY_YAW)
        f, r = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
        if kind == "flexb":      # like flex, but about the body's own lateral axis
            return r
        # add: a down-pointing limb swings toward the midline (+ = adduction)
        return f if left else tuple(-c for c in f)
    if kind == "arm_in":     # about the upper-arm long axis; front of the arm toward the midline
        d = _norm(_sub(ref[CHILD[bone]]["p"], ref[bone]["p"]))
        return tuple(-c for c in d) if left else d
    if kind == "elbow":      # hinge n = upper x fore: + rotates the forearm away from the upper arm dir
        up = _sub(ref[bone]["p"], ref[bone.replace("lower", "upper")]["p"])
        fo = _sub(ref[CHILD[bone]]["p"], ref[bone]["p"])
        return _norm(_cross(up, fo))
    raise KeyError(kind)


def local_offset(bone, sem, ref):
    """Constant bone-local offset quat for a dict {kind: deg} of world rotations."""
    if not sem:
        return None
    q = unreal.Quat(0, 0, 0, 1)
    for kind, deg in sem.items():
        if deg:
            q = _aa(world_axis(bone, kind, ref), deg) * q
    qw = ref[bone]["q"]
    return qw.inversed() * q * qw


def check(ref):
    """Self-test of the axis signs on the reference pose: returns the world motion of key points."""
    out = {}
    up = unreal.Vector(0, 0, 1)
    out["flex_up_to"] = _v(_aa(world_axis("spine_04", "flex", ref), 10).rotate_vector(up))
    out["turn_fwd_to"] = _v(_aa(world_axis("head", "turn", ref), 10).rotate_vector(unreal.Vector(1, 0, 0)))
    for s in ("l", "r"):
        c = ref["clavicle_" + s]["p"]
        u = ref["upperarm_" + s]["p"]
        d = unreal.Vector(*_sub(u, c))
        out["clav_fwd_" + s] = _v(_aa(world_axis("clavicle_" + s, "clav_fwd", ref), 10).rotate_vector(d))
        out["clav_down_" + s] = _v(_aa(world_axis("clavicle_" + s, "clav_down", ref), 10).rotate_vector(d))
        out["clav_vec_" + s] = _v(d)
        e = ref["lowerarm_" + s]["p"]
        h = ref["hand_" + s]["p"]
        f = unreal.Vector(*_sub(h, e))
        out["fore_" + s] = _v(f)
        out["fore_elbow10_" + s] = _v(_aa(world_axis("lowerarm_" + s, "elbow", ref), 10).rotate_vector(f))
        out["fore_armin10_" + s] = _v(_aa(world_axis("upperarm_" + s, "arm_in", ref), 10).rotate_vector(f))
    return {k: [round(x, 2) for x in v] for k, v in out.items()}


STATUS = {}


def trans_delta(baked=DST, t=0.0):
    """Per-bone (baked - source) translation at time t: the constant offset the re-key adds."""
    AL = unreal.AnimationLibrary
    a, b = unreal.load_asset(SRC), unreal.load_asset(baked)
    names = [str(x) for x in AL.get_animation_track_names(a)]
    pa = AL.get_bone_poses_for_time(a, names, t, False)
    pb = AL.get_bone_poses_for_time(b, names, t, False)
    return {n: y.translation - x.translation for n, x, y in zip(names, pa, pb)}


def bake(ref, dst=DST, n_out=390, posture=None, head=True, tfix=None, bscale=None, tscale=None):
    """Read the idle from SRC (looped by time), add posture + head offsets, write ALL tracks into dst.
    dst is overwritten from a fresh duplicate, so offsets never compound."""
    posture = POSTURE if posture is None else posture
    ea = unreal.EditorAssetLibrary
    s0 = unreal.load_asset(SRC)
    if s0.get_editor_property("skeleton") is None:
        raise RuntimeError("skeleton None: start the editor with -EnablePlugins=MetaHumanCharacter")
    if ea.does_asset_exist(dst):
        ea.delete_asset(dst)
    ea.duplicate_asset(SRC, dst)
    s = unreal.load_asset(dst)
    names = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s0)]
    L = s0.get_play_length()
    ctl = s.controller
    const = {b: local_offset(b, sem, ref) for b, sem in posture.items()}
    data = {b: ([], [], []) for b in names}
    for f in range(n_out + 1):
        sec = f / FPS
        poses = unreal.AnimationLibrary.get_bone_poses_for_time(s0, names, sec % L, False)
        hk = head_at(sec) if head else {}
        for b, tr in zip(names, poses):
            q = tr.rotation
            if const.get(b) is not None:
                q = q * const[b]
            if b in hk:
                o = local_offset(b, hk[b], ref)
                if o is not None:
                    q = q * o
            d = data[b]
            t = tr.translation
            if tscale and b in tscale:      # bone length: e.g. upperarm along the clavicle
                t = t * tscale[b]
            d[0].append(t - tfix[b] if tfix and b in tfix else t)
            d[1].append(q)
            d[2].append(tr.scale3d * bscale[b] if bscale and b in bscale else tr.scale3d)
    ctl.open_bracket(unreal.Text("v3 posture bake"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(n_out), True)
    for b in names:
        ctl.set_bone_track_keys(b, data[b][0], data[b][1], data[b][2], True)
    ctl.close_bracket(True)
    ea.save_asset(dst, only_if_is_dirty=False)
    return dst, n_out, s.get_play_length()


def bake_deferred(**kw):
    STATUS["bake"] = "queued"
    holder = {}

    def tick(dt):
        unreal.unregister_slate_post_tick_callback(holder["h"])
        try:
            STATUS["bake"] = "ok " + repr(bake(**kw))
        except Exception:
            import traceback
            STATUS["bake"] = "error: " + traceback.format_exc()
        unreal.log("[posture_bake] " + STATUS["bake"][:300])

    holder["h"] = unreal.register_slate_post_tick_callback(tick)
