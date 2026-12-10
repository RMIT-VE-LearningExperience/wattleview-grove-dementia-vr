"""Bruise probe on the forearm of a placed preview character (editor Python, local, not in git).

Probe of 2026-11-23. The body skin material of the preview actor is a transient
MaterialInstanceDynamic. Its `Basecolor VT` texture is a neutral grey detail map (2048 x 2048,
virtual texture, not sRGB) that the material tints with the skin tone. A bruise is painted into
a copy of that map (`bruise.py`, system Python) and the copy is set on the MID.

    import bruise_probe as bp
    tex = bp.import_map(PNG, "T_BodyBC_Bruise")          # /Game/_Local/Probe/...
    bp.apply("Probe_MariaG", tex)                         # None = back to the original map
    bp.arm_shot("Probe_MariaG", "bruise_a", OUT, side="l")

Body UVs are in UDIM 1002 (u 1..2). Left forearm centre line: u 1.70..1.73, v 0.28..0.35.
The right forearm is the mirror: u 1.27..1.30.
"""
import math
import os

import unreal

import studio

ORIGINAL = "/MetaHumanCharacter/Optional/BodyTextures/T_Skin_V1_Body_BC_VT"
DEST = "/Game/_Local/Probe"


def body_component(label):
    actor = studio.find_actor(label)
    for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
        if comp.get_name() == "Body":
            return comp
    raise RuntimeError("No Body component on " + label)


def _settings(tex):
    src = unreal.load_asset(ORIGINAL)
    for k in ("srgb", "compression_settings", "virtual_texture_streaming", "mip_gen_settings",
              "lod_group", "address_x", "address_y"):
        tex.set_editor_property(k, src.get_editor_property(k))
    # set_editor_property already calls PostEditChange


def _do_import(png, name, legacy=True):
    task = unreal.AssetImportTask()
    task.filename = png
    task.destination_path = DEST
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = False
    if legacy:
        # legacy texture factory: avoids the Interchange path that crashed the editor
        task.factory = unreal.TextureFactory()
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.load_asset(DEST + "/" + name)
    _settings(tex)
    unreal.EditorAssetLibrary.save_asset(DEST + "/" + name, only_if_is_dirty=False)
    return tex


STATUS = {}


def import_map(png, name, legacy=True):
    """Import outside the MCP call: a one-shot Slate post-tick callback does the work.

    The direct import inside the MCP TCP handler crashed the editor (Interchange, TaskGraph
    RecursionGuard assertion). Check the result in a later call with `STATUS[name]`.
    """
    STATUS[name] = "queued"
    holder = {}

    def tick(dt):
        unreal.unregister_slate_post_tick_callback(holder["h"])
        try:
            _do_import(png, name, legacy)
            STATUS[name] = "ok"
        except Exception as e:
            STATUS[name] = "error: " + repr(e)
        unreal.log("[bruise_probe] IMPORT " + name + " " + STATUS[name])

    holder["h"] = unreal.register_slate_post_tick_callback(tick)
    return name


def apply(label, tex=None, param="Basecolor VT"):
    mid = body_component(label).get_materials()[0]
    mid.set_texture_parameter_value(param, tex or unreal.load_asset(ORIGINAL))
    return mid


def arm_shot(label, name, out_dir, side="l", views=None, warm=16, size=1024, fov=28.0):
    """Close views of one forearm. Offsets are (front, left-of-character, up) in cm."""
    studio.prepare()
    actor = studio.find_actor(label)
    body = body_component(label)
    e = body.get_socket_location("lowerarm_" + side)
    h = body.get_socket_location("hand_" + side)
    aim = unreal.Vector((e.x + h.x) * 0.5, (e.y + h.y) * 0.5, (e.z + h.z) * 0.5)
    front = actor.get_actor_rotation().yaw + 90.0
    fc, fs = math.cos(math.radians(front)), math.sin(math.radians(front))
    out = 1.0 if side == "l" else -1.0
    views = views or {
        "front": (60.0, 0.0, 6.0),
        "outer": (38.0, 46.0 * out, 8.0),
        "side": (0.0, 60.0 * out, 6.0),
        "back": (-45.0, 40.0 * out, 8.0),
    }
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cap = studio.find_actor("Studio_Capture")
    comp = cap.capture_component2d
    base = [(a, a.get_actor_location(), a.get_actor_rotation())
            for a in (studio.find_actor(n) for n in studio.TURNING) if a is not None]
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    for view, off in views.items():
        # character left = front direction turned by -90 degrees (the actor faces `front`)
        dx = off[0] * fc + off[1] * fs
        dy = off[0] * fs - off[1] * fc
        studio._turn_set(base, math.degrees(math.atan2(dy, dx)))
        loc = unreal.Vector(aim.x + dx, aim.y + dy, aim.z + off[2])
        rot = unreal.MathLibrary.find_look_at_rotation(loc, aim)
        rt = unreal.RenderingLibrary.create_render_target2d(
            world, size, size, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("fov_angle", fov)
        cap.set_actor_location_and_rotation(loc, rot, False, False)
        for _ in range(warm):
            comp.capture_scene()
        file_name = "{0}_{1}.png".format(name, view)
        path = os.path.join(out_dir, file_name)
        if os.path.exists(path):
            os.remove(path)
        unreal.RenderingLibrary.export_render_target(world, rt, out_dir, file_name)
    studio._turn_set(base, 0.0)
    comp.set_editor_property("texture_target", None)
    unreal.log("[bruise_probe] ARM DONE " + name)
