"""Clip v3 helpers: drive the AnimDriver, proof captures, measurements.

Maria (R3) stands at the origin and faces +X. Her left side is +Y.
"""
import math
import os

import unreal

import animtest

OUT = animtest.OUT
ANIM = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3"


def drv():
    return animtest.actor("AnimDriver").skeletal_mesh_component


def set_anim(path=ANIM, t=2.0):
    c = drv()
    c.set_animation(unreal.load_asset(path))
    c.play(False)
    c.set_position(t, False)
    for m in ("tick_animation", "refresh_bone_transforms"):
        if hasattr(c, m):
            getattr(c, m)()


LS = "/Game/_Local/AnimTest/LS_V3Proof"


def use_seq(anim_path=ANIM, frames=None):
    """Level Sequence that drives AnimDriver with anim_path (the editor does not tick single-node
    animation in this setup; sequencer evaluation sets the pose at once). Opens it in Sequencer."""
    ea = unreal.EditorAssetLibrary
    anim = unreal.load_asset(anim_path)
    if ea.does_asset_exist(LS):
        ls = unreal.load_asset(LS)
    else:
        ls = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "LS_V3Proof", "/Game/_Local/AnimTest", unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    ls.set_display_rate(unreal.FrameRate(30, 1))
    for b in ls.get_bindings():
        b.remove()
    n = frames or int(round(anim.get_play_length() * 30))
    ls.set_playback_start(0)
    ls.set_playback_end(n)
    bnd = ls.add_possessable(animtest.actor("AnimDriver"))
    tr = bnd.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    sec = tr.add_section()
    sec.set_range(0, n)
    p = sec.get_editor_property("params")
    p.set_editor_property("animation", anim)
    sec.set_editor_property("params", p)
    ea.save_asset(LS, only_if_is_dirty=False)
    unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
    return ls, n


def ensure_capture():
    if animtest.actor("Studio_Capture") is None:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        a = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(300, 0, 100))
        a.set_actor_label("Studio_Capture")
    return animtest.actor("Studio_Capture")


def dist_cam(target, yaw_deg, dist, fov, dz=0.0):
    """Camera at yaw (0 = in front of her on +X, 90 = her left side) at distance dist."""
    a = math.radians(yaw_deg)
    loc = unreal.Vector(target.x + dist * math.cos(a), target.y + dist * math.sin(a), target.z + dz)
    return loc, target, fov


def fov_for(height_cm, dist):
    """Vertical fill: horizontal FOV for a 16:9 frame that holds height_cm at dist."""
    v = 2 * math.degrees(math.atan(height_cm / 2.0 / dist))
    h = 2 * math.degrees(math.atan(math.tan(math.radians(v) / 2) * 16 / 9))
    return h


def shot(name, loc, aim, fov, warm=12, d=OUT):
    ensure_capture()
    p = os.path.join(d, name + ".png")
    animtest.shoot(p, loc, aim, fov, warm=warm)
    return p


def proof_full(tag, d=OUT, dist=700.0):
    """Front and side full body, camera at chest height from far."""
    chest = unreal.Vector(0, 0, 115)
    fov = fov_for(185, dist)
    out = []
    for nm, yaw in (("front", 0.0), ("side", 90.0)):
        loc, aim, f = dist_cam(chest, yaw, dist, fov)
        aim = unreal.Vector(0, 0, 80)
        loc = unreal.Vector(loc.x, loc.y, 115)
        out.append(shot("%s_%s" % (tag, nm), loc, aim, f, d=d))
    return out, fov


def bone(name):
    return drv().get_socket_location(name)


def measure():
    """Bone-based numbers in cm (posed). Head height uses the Face mesh bounds when found."""
    c = drv()
    r = {}
    r["upperarm_dist"] = (bone("upperarm_l") - bone("upperarm_r")).length()
    r["head_bone_z"] = bone("head").z
    r["root_z"] = bone("root").z
    r["foot_l_z"] = bone("foot_l").z
    r["ball_l_z"] = bone("ball_l").z
    return r
