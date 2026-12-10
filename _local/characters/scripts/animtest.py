"""Animation test v1: Maria (R3F, transient pipeline actor) in the hospital room.

Pose: Level Sequence LS_MariaAnimTest drives the 'AnimDriver' SkeletalMeshActor
(RT_AS_RelaxedIdle_R3); the R3 body, face, cloth placeholder follow it with leader pose.
Frames: SceneCapture2D 'Studio_Capture' after set_current_time(frame).
"""
import os, math
import unreal

OUT = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\drafts\animtest"
SIZE = (1920, 1080)
_rt = {}
HAND_ANG = 75
HAND_DZ = 4.0
HAND_FOV = 40.0


def actor(label):
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def hide_studio():
    for n in ("Studio_Floor", "Studio_BackWall", "Studio_WallLeft", "Studio_WallRight",
              "Studio_Key", "Studio_Fill", "Studio_Rim", "Studio_Sky"):
        a = actor(n)
        if a:
            a.get_editor_property("root_component").set_visibility(False, True)
            a.set_is_temporarily_hidden_in_editor(True)
    pp = actor("Studio_PostProcess")
    if pp:
        pp.set_editor_property("enabled", False)


def head():
    drv = actor("AnimDriver").skeletal_mesh_component
    p = drv.get_socket_location("head")
    return unreal.Vector(p.x, p.y, p.z + 5.0)


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def set_frame(f):
    unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(f))


def shoot(path, loc, aim, fov, warm=8):
    cap = actor("Studio_Capture")
    comp = cap.capture_component2d
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("always_persist_rendering_state", True)
    if "rt" not in _rt:
        _rt["rt"] = unreal.RenderingLibrary.create_render_target2d(
            world(), SIZE[0], SIZE[1], unreal.TextureRenderTargetFormat.RTF_RGBA8)
    comp.set_editor_property("texture_target", _rt["rt"])
    comp.set_editor_property("fov_angle", fov)
    rot = unreal.MathLibrary.find_look_at_rotation(loc, aim)
    cap.set_actor_location_and_rotation(loc, rot, False, False)
    for _ in range(warm):
        comp.capture_scene()
    d, f = os.path.split(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    if os.path.exists(path):
        os.remove(path)
    unreal.RenderingLibrary.export_render_target(world(), _rt["rt"], d, f)


def cam(kind, h):
    """Camera location and aim for a shot. Maria faces +X at the origin."""
    if kind == "medium":   # about 1.5 m, a little to her left, chest height
        a = math.radians(18)
        aim = unreal.Vector(h.x, h.y, h.z - 18)
        return unreal.Vector(aim.x + 150 * math.cos(a), aim.y + 150 * math.sin(a), aim.z + 4), aim, 50.0
    if kind == "close":    # about 0.6 m, face
        a = math.radians(-12)
        aim = unreal.Vector(h.x + 4, h.y, h.z - 2)
        return unreal.Vector(aim.x + 60 * math.cos(a), aim.y + 60 * math.sin(a), aim.z + 2), aim, 40.0
    if kind == "hand":     # about 0.5 m, right wrist
        drv = actor("AnimDriver").skeletal_mesh_component
        w = drv.get_socket_location("hand_r")
        aim = unreal.Vector(w.x, w.y, w.z + HAND_DZ)
        a = math.radians(HAND_ANG)
        return unreal.Vector(aim.x + 50 * math.cos(a), aim.y + 50 * math.sin(a), aim.z + 12), aim, HAND_FOV
    raise ValueError(kind)


def test(frame=60, kinds=("medium", "close"), tag="test"):
    set_frame(frame)
    h = head()
    for k in kinds:
        loc, aim, fov = cam(k, h)
        shoot(os.path.join(OUT, "frames_" + tag, "%s_%s.png" % (tag, k)), loc, aim, fov)
    print("test done", tag)


def render(edl, tag="v1", step=1):
    """edl: list of (first_frame, last_frame, kind). Writes tag/frame_%04d.png in order."""
    d = os.path.join(OUT, "frames_" + tag)
    n = 0
    for a, b, kind in edl:
        set_frame(a)
        loc, aim, fov = cam(kind, head())  # the camera is fixed for the shot
        for f in range(a, b + 1, step):
            set_frame(f)
            shoot(os.path.join(d, "f_%04d.png" % n), loc, aim, fov, warm=3)
            n += 1
    print("render done", tag, n)
    return n


def chunk(edl, tag, lo, hi, warm=3):
    """Render output indices lo..hi (inclusive) of the edl. Camera fixed per shot."""
    d = os.path.join(OUT, "frames_" + tag)
    n = 0
    done = 0
    for a, b, kind in edl:
        cnt = b - a + 1
        if n + cnt - 1 >= lo and n <= hi:
            set_frame(a)
            loc, aim, fov = cam(kind, head())
            for f in range(a, b + 1):
                i = n + (f - a)
                if lo <= i <= hi:
                    set_frame(f)
                    shoot(os.path.join(d, "f_%04d.png" % i), loc, aim, fov, warm=warm)
                    done += 1
        n += cnt
    print("chunk", tag, lo, hi, done)
    return done
