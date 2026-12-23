"""Neutral character studio for identity drafts (UE 5.7.4 editor Python).

Local file, not in git. Makes a level in /Temp (never saved to Content), with a
mid-grey backdrop and soft neutral light, so that every character is captured
under the same conditions.

    import importlib, sys
    sys.path.insert(0, r"C:\\path\\to\\WattleviewGrove\\_local\\characters\\scripts")
    import studio; importlib.reload(studio)
    studio.build()
    studio.shoot(actor, "Maria40", out_dir)
"""
import math
import os

import unreal

GREY_MATERIAL = "/Game/_Local/Studio/M_StudioGrey"
GREY_VALUE = 0.18  # linear mid grey
TAG = "CharacterStudio"

VIEWS = {
    # name: (camera offset from the head centre in cm [x forward, y right, z up], fov)
    "front_face": ((70.0, 0.0, 0.0), 20.0),
    "three_quarter_face": ((50.0, 50.0, 0.0), 20.0),
    "profile_face": ((0.0, 70.0, 0.0), 20.0),
    "front_bust": ((130.0, 0.0, -8.0), 20.0),
}
BODY_VIEWS = {
    "front_body": ((420.0, 0.0, 0.0), 25.0),
    "three_quarter_body": ((300.0, 300.0, 0.0), 25.0),
}


def log(msg):
    unreal.log("[studio] " + str(msg))


def grey_material():
    if unreal.EditorAssetLibrary.does_asset_exist(GREY_MATERIAL):
        return unreal.load_asset(GREY_MATERIAL)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    folder, name = GREY_MATERIAL.rsplit("/", 1)
    mat = tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mel = unreal.MaterialEditingLibrary
    colour = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    colour.set_editor_property("constant", unreal.LinearColor(GREY_VALUE, GREY_VALUE, GREY_VALUE, 1.0))
    mel.connect_material_property(colour, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 200)
    rough.set_editor_property("r", 1.0)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    spec = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 300)
    spec.set_editor_property("r", 0.0)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset(GREY_MATERIAL, only_if_is_dirty=False)
    return mat


def _spawn(cls, loc, rot=(0.0, 0.0, 0.0), label=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    actor.tags = [TAG]
    if label:
        actor.set_actor_label(label)
    return actor


def _panel(loc, rot, scale, label, mat):
    plane = unreal.load_asset("/Engine/BasicShapes/Plane.Plane")
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        plane, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.static_mesh_component.set_material(0, mat)
    actor.tags = [TAG]
    actor.set_actor_label(label)
    return actor


def _rect(loc, target, intensity, size, label):
    light = _spawn(unreal.RectLight, loc, label=label)
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*loc), unreal.Vector(*target))
    light.set_actor_rotation(rot, False)
    comp = light.light_component
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    comp.set_intensity(intensity)
    comp.set_source_width(size)
    comp.set_source_height(size)
    comp.set_editor_property("barn_door_angle", 90.0)
    comp.set_light_color(unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    comp.set_editor_property("use_temperature", False)
    return light


LIGHTS = (
    # label, location, intensity (candela), outer cone angle, source radius
    ("Studio_Key", (300.0, -220.0, 260.0), 28.0, 40.0, 60.0),
    ("Studio_Fill", (300.0, 240.0, 170.0), 15.0, 40.0, 80.0),
    ("Studio_Rim", (-220.0, 120.0, 300.0), 8.0, 40.0, 30.0),
)
SKY_CUBEMAP = "/Engine/EngineResources/GrayLightTextureCube"
SKY_INTENSITY = 1.0


def relight(scale=2.6, sky=None):  # 2.6 = the light of all captures from 2026-12-22
    """Remove the studio lights and make them again.

    The project uses forward shading with no dynamic global illumination, and
    RectLights gave almost no light there. Spot lights with a large source
    radius and a sky light from a uniform grey cubemap give soft, white light.

    Start the editor for the studio with deferred shading (command line only,
    no project file changes), because the editable MetaHuman skin material does
    not compile with forward shading on the PC ("too many SRVs: 65"):
      -ini:Engine:[/Script/Engine.RendererSettings]:r.ForwardShading=False
    """
    for actor in unreal.EditorLevelLibrary.get_all_level_actors():
        if actor.get_actor_label() in ("Studio_Key", "Studio_Fill", "Studio_Rim", "Studio_Sky"):
            unreal.EditorLevelLibrary.destroy_actor(actor)
    head = unreal.Vector(0.0, 0.0, 150.0)
    for label, loc, intensity, cone, radius in LIGHTS:
        light = _spawn(unreal.SpotLight, loc, label=label)
        light.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*loc), head), False)
        comp = light.light_component
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        comp.set_intensity(intensity * scale)
        comp.set_outer_cone_angle(cone)
        comp.set_inner_cone_angle(cone * 0.5)
        comp.set_editor_property("source_radius", radius)
        comp.set_editor_property("attenuation_radius", 3000.0)
        comp.set_light_color(unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
        comp.set_editor_property("use_temperature", False)
    sky_actor = _spawn(unreal.SkyLight, (0, 0, 400), label="Studio_Sky")
    sc = sky_actor.light_component
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("real_time_capture", False)
    sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    sc.set_editor_property("cubemap", unreal.load_asset(SKY_CUBEMAP))
    sc.set_intensity(SKY_INTENSITY if sky is None else sky)
    sc.recapture_sky()
    log("lights ready, scale {0}".format(scale))


def build(new_level=True):
    """Make the studio. The character stands at the origin and faces +X."""
    if new_level:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        if not les.new_level("/Temp/CharacterStudio"):
            # new_level fails when the name exists or in -unattended mode
            if unreal.EditorLoadingAndSavingUtils.new_blank_map(False) is None:
                raise RuntimeError("Cannot make the studio level")
    mat = grey_material()
    # Backdrop: floor, a wall behind the character, and side walls far away.
    _panel((0, 0, 0), (0, 0, 0), (40, 40, 1), "Studio_Floor", mat)
    _panel((-300, 0, 500), (0, 90, 0), (40, 40, 1), "Studio_BackWall", mat)   # faces +X
    _panel((0, -1500, 500), (90, 0, 0), (40, 40, 1), "Studio_WallLeft", mat)
    _panel((0, 1500, 500), (-90, 0, 0), (40, 40, 1), "Studio_WallRight", mat)
    relight()
    pp = _spawn(unreal.PostProcessVolume, (0, 0, 0), label="Studio_PostProcess")
    pp.set_editor_property("unbound", True)
    s = pp.settings
    for name, value in (
        ("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
        ("override_auto_exposure_bias", True), ("auto_exposure_bias", 0.0),
        ("override_auto_exposure_apply_physical_camera_exposure", True),
        ("auto_exposure_apply_physical_camera_exposure", False),
        ("override_bloom_intensity", True), ("bloom_intensity", 0.0),
        ("override_vignette_intensity", True), ("vignette_intensity", 0.0),
        ("override_lens_flare_intensity", True), ("lens_flare_intensity", 0.0),
        ("override_motion_blur_amount", True), ("motion_blur_amount", 0.0),
        ("override_film_grain_intensity", True), ("film_grain_intensity", 0.0),
        ("override_scene_fringe_intensity", True), ("scene_fringe_intensity", 0.0),
    ):
        try:
            s.set_editor_property(name, value)
        except Exception as error:  # property names differ between engine versions
            log("post process property not set: {0} ({1})".format(name, error))
    pp.settings = s
    log("studio ready")


def head_centre(actor):
    """World position of the head centre of a MetaHuman actor (bounds based)."""
    origin, extent = actor.get_actor_bounds(False)
    top = origin.z + extent.z
    return unreal.Vector(origin.x, origin.y, top - 13.0), origin, extent


def camera_for(actor, offset, facing_yaw=0.0):
    head, origin, extent = head_centre(actor)
    return head, origin


def views_for(actor):
    head, origin, extent = head_centre(actor)
    out = {}
    for name, (off, fov) in VIEWS.items():
        loc = unreal.Vector(head.x + off[0], head.y + off[1], head.z + off[2])
        out[name] = (loc, unreal.MathLibrary.find_look_at_rotation(loc, head), fov)
    for name, (off, fov) in BODY_VIEWS.items():
        mid = unreal.Vector(origin.x, origin.y, origin.z)
        loc = unreal.Vector(mid.x + off[0], mid.y + off[1], mid.z + off[2])
        out[name] = (loc, unreal.MathLibrary.find_look_at_rotation(loc, mid), fov)
    return out


# ---------------------------------------------------------------------------
# Capture. The high resolution screenshot of the level viewport is used (not a
# SceneCapture), so that hair, skin and anti-aliasing look as in the editor.
# The screenshot is asynchronous: a tick callback steps through the views.

FACE_SIZE = (1200, 1500)
BODY_SIZE = (900, 1500)
SHOTS = (
    # name, target ("head" or "body"), offset from the target [x forward, y right, z up], fov, size
    ("front_face", "head", (95.0, 0.0, 0.0), 20.0, FACE_SIZE),
    ("three_quarter_face", "head", (67.0, 67.0, 0.0), 20.0, FACE_SIZE),
    ("profile_face", "head", (0.0, 95.0, 0.0), 20.0, FACE_SIZE),
    ("front_bust", "head", (175.0, 0.0, -14.0), 20.0, FACE_SIZE),
    ("front_body", "body", (270.0, 0.0, 0.0), 25.0, BODY_SIZE),
    ("three_quarter_body", "body", (191.0, 191.0, 0.0), 25.0, BODY_SIZE),
    ("profile_body", "body", (0.0, 270.0, 0.0), 25.0, BODY_SIZE),
    ("back_body", "body", (-270.0, 0.0, 0.0), 25.0, BODY_SIZE),
    ("back_face", "head", (-95.0, 0.0, -8.0), 24.0, FACE_SIZE),
    ("forearm_r", "forearm_r", (50.0, 50.0, 14.0), 24.0, (1200, 1200)),
    ("armpit", "armpit_r", (70.0, 50.0, 8.0), 24.0, (1200, 1200)),
    # near fabric views: target "@joint:up:side" (cm from the joint)
    ("near_chest", "@spine_04:4:0", (70.0, 12.0, 6.0), 22.0, (1200, 1200)),
    ("near_collar", "@neck_01:-2:0", (62.0, 22.0, 8.0), 22.0, (1200, 1200)),
    ("near_waist", "@pelvis:2:4", (72.0, 20.0, 4.0), 22.0, (1200, 1200)),
    ("near_thigh", "@calf_r:14:0", (66.0, 26.0, 6.0), 22.0, (1200, 1200)),
    ("near_hem", "@foot_r:4:0", (62.0, 38.0, 14.0), 22.0, (1200, 1200)),
    ("near_feet", "@ball_r:3:0", (62.0, 44.0, 46.0), 25.0, (1200, 1200)),
    ("near_sleeve", "@lowerarm_r:4:0", (40.0, 62.0, 6.0), 22.0, (1200, 1200)),
)
_job = {}
WARM_SECONDS = 2.5


def find_actor(label):
    for actor in unreal.EditorLevelLibrary.get_all_level_actors():
        if actor.get_actor_label() == label:
            return actor
    return None


def studio_camera():
    cam = find_actor("Studio_Camera")
    if cam is None:
        cam = _spawn(unreal.CameraActor, (300, 0, 150), label="Studio_Camera")
        cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
    return cam


def head_point(actor):
    """Centre of the head: the head joint plus 5 cm, or a bounds estimate."""
    for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
        if comp.does_socket_exist("head"):
            p = comp.get_socket_location("head")
            return unreal.Vector(p.x, p.y, p.z + 5.0)
    origin, extent = actor.get_actor_bounds(False)
    return unreal.Vector(origin.x, origin.y, origin.z + extent.z - 13.0)


def place(character_path, label, yaw=-90.0):
    """Put a MetaHuman character at the origin. With yaw -90 it faces +X.

    Only the FIRST character of an editor session gets correct hair (found
    2026-11-23). For each later character the grooms do not follow a turn of
    the actor; yaw=0.0 repairs the eyebrows and eyelashes, but the scalp groom
    with guides still does not show. Restart the editor for each character.
    capture() follows the yaw of the actor, so the views are the same.
    """
    ss = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    character = unreal.load_asset(character_path)
    if character is None:
        raise RuntimeError("Character not found: " + character_path)
    if not ss.is_object_added_for_editing(character):
        if not ss.try_add_object_to_edit(character):
            raise RuntimeError("Cannot edit " + character_path)
    old = find_actor(label)
    if old is not None:
        unreal.EditorLevelLibrary.destroy_actor(old)
    actor = ss.spawn_meta_human_actor(character)
    actor.set_actor_label(label)
    actor.set_actor_location_and_rotation(
        unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False, False)
    log("placed {0} as {1}".format(character_path, label))
    return actor


def remove(character_path, label):
    """Remove the actor and stop the edit session of the character."""
    ss = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    old = find_actor(label)
    if old is not None:
        unreal.EditorLevelLibrary.destroy_actor(old)
    character = unreal.load_asset(character_path)
    if character is not None and ss.is_object_added_for_editing(character):
        ss.remove_object_to_edit(character)


def prepare():
    """Console variables that the captures need.

    r.HairStrands.Simulation 0: with the hair simulation on, a scalp groom that
    has guides (for example Hair_M_Layered) does not render in a scene capture
    while the editor window is in the background. Eyebrows have no simulation,
    so they showed and the scalp hair did not (found 2026-11-23).
    """
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    # "Use Less CPU when in Background" stops the viewport, and then hair with
    # guides never gets its shape. Off = hair works with the editor in the background.
    perf = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
    perf.set_editor_property("bThrottleCPUWhenNotForeground", False)
    for cmd in ("r.HairStrands.Simulation 0", "t.IdleWhenNotForeground 0"):
        unreal.SystemLibrary.execute_console_command(world, cmd)


def wake_hair():
    """Call this in its own editor call after place() and the grooms step.

    A scalp groom with guides shows only when r.HairStrands.Simulation changes
    from 1 to 0 after the grooms are assembled, with one editor frame or more
    between the two values. This sets 1; the next capture() sets 0 (prepare).
    It works for each character of a session. The viewport must draw frames in
    the background: prepare() switches off bThrottleCPUWhenNotForeground.
    The order that works is in dress.sh: grooms, warm capture, reset_grooms(),
    wake_hair(), warm capture, real capture.
    """
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "r.HairStrands.Simulation 1")


def reset_grooms(label, names=None):
    """Set each groom asset again on its component. Call it in its own editor
    call after the grooms step, then wake_hair(), warm capture, real capture.
    Found 2026-12-22: grooms with guides get their shape only while the
    viewport draws frames, so the background throttle must be off (prepare()).
    """
    n = 0
    for c in find_actor(label).get_components_by_class(unreal.GroomComponent):
        g = c.get_editor_property("groom_asset")
        b = c.get_editor_property("binding_asset")
        if g and b and (names is None or c.get_name() in names):
            c.set_groom_asset(None)
            c.set_groom_asset(g)
            c.set_binding_asset(b)
            n += 1
    return n


def set_exposure(bias):
    pp = find_actor("Studio_PostProcess")
    s = pp.settings
    s.set_editor_property("override_auto_exposure_bias", True)
    s.set_editor_property("auto_exposure_bias", float(bias))
    pp.settings = s


def shoot(actor_label, name, out_dir, only=None):
    """Capture all views of the actor with the given label to out_dir/name_<view>.png."""
    actor = find_actor(actor_label)
    if actor is None:
        raise RuntimeError("Actor not found: " + actor_label)
    if _job.get("handle"):
        raise RuntimeError("A capture job is in progress")
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    head = head_point(actor)
    floor = actor.get_actor_location().z
    body = unreal.Vector(head.x, head.y, floor + (head.z + 12.0 - floor) * 0.5)
    log("head centre {0}, body centre {1}".format(head, body))
    unreal.EditorLevelLibrary.editor_set_game_view(True)
    queue = []
    for view, target, off, fov, size in SHOTS:
        if only and view not in only:
            continue
        aim = head if target == "head" else body
        loc = unreal.Vector(aim.x + off[0], aim.y + off[1], aim.z + off[2])
        rot = unreal.MathLibrary.find_look_at_rotation(loc, aim)
        path = os.path.join(out_dir, "{0}_{1}.png".format(name, view))
        if os.path.exists(path):
            os.remove(path)
        queue.append((view, loc, rot, fov, size, path))
    _job.update(queue=queue, current=None, waited=0.0, done=[], failed=[], warm=None, busy=False)

    def tick(delta):
        if _job.get("busy"):
            return  # the screenshot call can tick Slate again
        _job["busy"] = True
        try:
            step(delta)
        finally:
            _job["busy"] = False

    def step(delta):
        try:
            cur = _job["current"]
            if cur is not None:
                _job["waited"] += delta
                unreal.EditorLevelLibrary.editor_invalidate_viewports()
                path = cur[5]
                if os.path.exists(path) and os.path.getsize(path) > 0 and _job["waited"] > 2.0:
                    _job["done"].append(cur[0])
                    _job["current"] = None
                elif _job["waited"] > 40.0:
                    _job["failed"].append(cur[0])
                    _job["current"] = None
                return
            if not _job["queue"]:
                unreal.unregister_slate_post_tick_callback(_job["handle"])
                _job["handle"] = None
                log("SHOOT DONE {0} ok {1} failed {2}".format(name, _job["done"], _job["failed"]))
                return
            warm = _job.get("warm")
            if warm is None:
                # Move the viewport to the view first and let it draw for a
                # time, so that no image of the last view stays in the frame.
                cur = _job["queue"][0]
                cam = studio_camera()
                cam.set_actor_location_and_rotation(cur[1], cur[2], False, False)
                cam.camera_component.set_field_of_view(cur[3])
                unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(cur[1], cur[2])
                _job["warm"] = 0.0
                return
            if warm < WARM_SECONDS:
                _job["warm"] = warm + delta
                unreal.EditorLevelLibrary.editor_invalidate_viewports()
                return
            _job["warm"] = None
            cur = _job["queue"].pop(0)
            cam = studio_camera()
            _job["current"] = cur
            _job["waited"] = 0.0
            ok = unreal.AutomationLibrary.take_high_res_screenshot(
                cur[4][0], cur[4][1], cur[5], camera=cam, delay=1.5)
            log("screenshot request {0}: {1}".format(cur[0], ok))
        except Exception as error:
            unreal.unregister_slate_post_tick_callback(_job["handle"])
            _job["handle"] = None
            log("SHOOT FAIL {0}".format(error))

    _job["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("capture started: {0} views".format(len(queue)))


# ---------------------------------------------------------------------------
# Capture with a SceneCapture2D. This does not use the editor window, so it
# works when the editor is in the background (the high resolution screenshot
# above does not draw there). The call is synchronous.

TURNING = ("Studio_BackWall", "Studio_WallLeft", "Studio_WallRight",
           "Studio_Key", "Studio_Fill", "Studio_Rim")


def _turn_set(base, turn):
    """Turn the walls and the lights about the vertical axis at the origin (degrees)."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for actor, loc, rot in base:
        new = unreal.Vector(loc.x * c - loc.y * s, loc.x * s + loc.y * c, loc.z)
        actor.set_actor_location_and_rotation(
            new, unreal.Rotator(roll=rot.roll, pitch=rot.pitch, yaw=rot.yaw + turn), False, False)


def capture(actor_label, name, out_dir, only=None, warm=16):
    """Capture the views of the actor to out_dir/name_<view>.png. Returns the names.

    The camera frame follows the yaw of the actor (front = actor yaw + 90), so
    the actor can stay at the rotation that it had at the spawn (see place()).
    """
    prepare()
    actor = find_actor(actor_label)
    front = actor.get_actor_rotation().yaw + 90.0 if actor is not None else 0.0
    fc, fs = math.cos(math.radians(front)), math.sin(math.radians(front))
    if actor is None:
        raise RuntimeError("Actor not found: " + actor_label)
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cap = find_actor("Studio_Capture")
    if cap is None:
        cap = _spawn(unreal.SceneCapture2D, (300, 0, 150), label="Studio_Capture")
    comp = cap.capture_component2d
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("always_persist_rendering_state", True)
    # For a three-quarter or profile view the camera goes around the actor, and
    # the walls and the lights turn with the camera. Then each view has the same
    # backdrop and the same light. (The actor does not turn: the grooms follow
    # a turn of the actor only after an editor tick, and there is no tick here.)
    head = head_point(actor)
    floor = actor.get_actor_location().z
    body = unreal.Vector(head.x, head.y, floor + (head.z + 12.0 - floor) * 0.5)
    base = [(a, a.get_actor_location(), a.get_actor_rotation())
            for a in (find_actor(n) for n in TURNING) if a is not None]
    done = []
    for view, target, off, fov, size in SHOTS:
        if only and view not in only:
            continue
        _turn_set(base, math.degrees(math.atan2(off[1], off[0])) + front)
        aim = head if target == "head" else body
        if target == "body":  # a tall person: the camera goes back, so that head and feet are in the picture
            k = max(1.0, (head.z + 12.0 - floor) / 152.0)
            off = (off[0] * k, off[1] * k, off[2])
        if target[0] == "@":
            sk = [x for x in actor.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == "Body"][0]
            jn, up, side = target[1:].split(":")
            aim = sk.get_socket_location(jn) + unreal.Vector(-fs * float(side), fc * float(side), float(up))
        if target == "armpit_r":
            sk = [x for x in actor.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == "Body"][0]
            aim = sk.get_socket_location("upperarm_r") * 0.55 + sk.get_socket_location("lowerarm_r") * 0.45
        if target == "forearm_r":  # the right forearm, bruise check
            sk = [x for x in actor.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == "Body"][0]
            aim = sk.get_socket_location("lowerarm_r") * 0.42 + sk.get_socket_location("hand_r") * 0.58
        loc = unreal.Vector(aim.x + off[0] * fc - off[1] * fs,
                            aim.y + off[0] * fs + off[1] * fc, aim.z + off[2])
        rot = unreal.MathLibrary.find_look_at_rotation(loc, aim)
        rt = unreal.RenderingLibrary.create_render_target2d(
            world, size[0], size[1], unreal.TextureRenderTargetFormat.RTF_RGBA8)
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("fov_angle", fov)
        cap.set_actor_location_and_rotation(loc, rot, False, False)
        for _ in range(warm):  # more than one frame, for the temporal anti-aliasing
            comp.capture_scene()
        file_name = "{0}_{1}.png".format(name, view)
        path = os.path.join(out_dir, file_name)
        if os.path.exists(path):
            os.remove(path)
        unreal.RenderingLibrary.export_render_target(world, rt, out_dir, file_name)
        done.append(view)
        log("captured " + path)
    _turn_set(base, 0.0)
    comp.set_editor_property("texture_target", None)
    log("CAPTURE DONE {0} {1}".format(name, done))
    return done
