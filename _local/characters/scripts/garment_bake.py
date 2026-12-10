"""Garment-specific pose bake (star chat 18:21 direction).

Measured (step a): the garment meshes carry a posed bone layout as their ref pose (G_ref), while their
vertices sit in the body A-pose bind. Leader Pose uses the follower's own inverse ref, so it skins
with LeaderCS * inv(G_ref) and the garment collapses.

Fix: for each bone b, G_CS = G_ref * inv(B_ref) * B_CS  (UE order: left is applied first), then
G_local = G_CS * inv(G_CS_parent). Then skin(garment) == skin(body). Written into an AnimSequence on
the shared skeleton and played on the G_ actors through LS_V3Proof with leader pose OFF.

    import garment_bake as gb
    gb.capture_refs()                 # B_ref from TMP_BodyRef, G_ref from G_Blouse (leader off)
    gb.target_at(150)                 # target locals from the driver at frame 150
    gb.write_deferred(dst)            # 2-key anim
    gb.bind(dst, ['G_Blouse'], 149, 152)
"""
import unreal

import animtest

LS = "/Game/_Local/AnimTest/LS_V3Proof"
SRC_ANIM = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3d"
CS = unreal.RelativeTransformSpace.RTS_COMPONENT
PS = unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE
D = {}


def comp(label):
    return animtest.actor(label).skeletal_mesh_component


def names(c):
    return [str(c.get_bone_name(i)) for i in range(c.get_num_bones())]


def capture_refs(body="TMP_BodyRef", garment="G_Blouse"):
    b, g = comp(body), comp(garment)
    g.set_leader_pose_component(None, True)
    D["names"] = names(g)
    D["parent"] = {n: str(g.get_parent_bone(n)) for n in D["names"]}
    D["Bref"] = {n: b.get_socket_transform(n, CS) for n in D["names"] if b.get_bone_index(n) >= 0}
    D["Gref"] = {n: g.get_socket_transform(n, CS) for n in D["names"]}
    return len(D["names"]), len(D["Bref"])


def target_at(frame, drv="AnimDriver"):
    animtest.set_frame(frame)
    d = comp(drv)
    gcs = {}
    for n in D["names"]:
        if n in D["Bref"] and d.get_bone_index(n) >= 0:
            gcs[n] = D["Gref"][n] * D["Bref"][n].inverse() * d.get_socket_transform(n, CS)
        else:
            gcs[n] = None
    loc = {}
    for n in D["names"]:          # bone order: parents come first
        p = D["parent"][n]
        if gcs[n] is None:        # bone not on the body: keep its ref local, follow the parent
            pref = D["Gref"].get(p)
            rl = D["Gref"][n] * pref.inverse() if pref is not None else D["Gref"][n]
            gcs[n] = rl * gcs[p] if p in gcs and gcs[p] is not None else D["Gref"][n]
            loc[n] = rl
        elif p in gcs and gcs[p] is not None:
            loc[n] = gcs[n] * gcs[p].inverse()
        else:
            loc[n] = gcs[n]
    D["gcs"], D["loc"] = gcs, loc
    return len(loc)


STATUS = {}


def write(dst, fix=None):
    """2-key anim (frames 0 and 1 equal) with D['loc'] for every track. fix: per-bone translation
    correction (evaluated - wanted) from a read-back, subtracted like posture_bake TFIX."""
    ea = unreal.EditorAssetLibrary
    if not ea.does_asset_exist(dst):
        ea.duplicate_asset(SRC_ANIM, dst)
    s = unreal.load_asset(dst)
    tracks = set(str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s))
    ctl = s.controller
    ctl.open_bracket(unreal.Text("garment pose"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(1), True)
    missing = []
    for n, t in D["loc"].items():
        if n not in tracks:
            try:
                ctl.add_bone_curve(unreal.Name(n), True)
            except Exception:
                missing.append(n)
                continue
        tr = t.translation
        if fix and n in fix:
            tr = tr - fix[n]
        ctl.set_bone_track_keys(n, [tr, tr], [t.rotation, t.rotation], [t.scale3d, t.scale3d], True)
    ctl.close_bracket(True)
    ea.save_asset(dst, only_if_is_dirty=False)
    return dst, len(missing), missing[:5]


def write_deferred(dst, fix=None):
    STATUS["w"] = "queued"
    h = {}

    def tick(dt):
        unreal.unregister_slate_post_tick_callback(h["h"])
        try:
            STATUS["w"] = "ok " + repr(write(dst, fix))
        except Exception:
            import traceback
            STATUS["w"] = "error: " + traceback.format_exc()
        unreal.log("[garment_bake] " + STATUS["w"][:400])

    h["h"] = unreal.register_slate_post_tick_callback(tick)


def bind(anim_path, labels, lo, hi):
    """Add (or replace) garment bindings in LS_V3Proof; the driver binding stays."""
    ls = unreal.load_asset(LS)
    anim = unreal.load_asset(anim_path)
    for b in ls.get_bindings():
        if str(b.get_display_name()) in labels:
            b.remove()
    for lab in labels:
        a = animtest.actor(lab)
        a.skeletal_mesh_component.set_leader_pose_component(None, True)
        bnd = ls.add_possessable(a)
        tr = bnd.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        sec = tr.add_section()
        sec.set_range(lo, hi)
        p = sec.get_editor_property("params")
        p.set_editor_property("animation", anim)
        sec.set_editor_property("params", p)
    unreal.EditorAssetLibrary.save_asset(LS, only_if_is_dirty=False)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()


def readback(label, frame):
    """Evaluated local transforms on the garment vs D['loc']: max errors + translation fix dict."""
    animtest.set_frame(frame)
    g = comp(label)
    fix, et, er = {}, 0.0, 0.0
    for n, t in D["loc"].items():
        x = g.get_socket_transform(n, PS)
        dv = x.translation - t.translation
        fix[n] = dv
        et = max(et, dv.length())
        a, b = x.rotation, t.rotation
        dot = abs(a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w)
        er = max(er, 1.0 - min(1.0, dot))
    return fix, et, er
