"""Build round 1 helpers (editor Python, local file, not in git). 2026-11-23.

Identity from a custom spec dict (not the team JSON), iris set directly, accents,
makeup, groom swap, and duplicate of the current in-memory state to a new asset.
"""
import unreal

import make_identity

SRC = "/Game/MetaHumans/Src/"
OUT = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\drafts\targets_round1"


def log(msg):
    unreal.log("[round1] " + str(msg))


def ss():
    return unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def editable(ch):
    s = ss()
    if not s.is_object_added_for_editing(ch):
        if not s.try_add_object_to_edit(ch):
            raise RuntimeError("Cannot edit " + ch.get_name())
    return ch


def iris(path, pu, pv, su=None, sv=None, blend=None, sat=None, pattern=None):
    ch = editable(unreal.load_asset(path))
    eyes = ch.eyes_settings
    for side in ("eye_left", "eye_right"):
        eye = getattr(eyes, side)
        i = eye.iris
        i.primary_color_u = pu
        i.primary_color_v = pv
        i.secondary_color_u = pu if su is None else su
        i.secondary_color_v = pv if sv is None else sv
        if blend is not None:
            i.color_blend = blend
        if sat is not None:
            i.global_saturation = sat
        if pattern is not None:
            i.pattern = getattr(unreal.MetaHumanCharacterEyesIrisPattern, pattern)
        eye.iris = i
        setattr(eyes, side, eye)
    ss().commit_eyes_settings(ch, eyes)
    log("iris {0}: p({1},{2}) s({3},{4})".format(ch.get_name(), pu, pv, su, sv))


def accents(path, **regions):
    """accents(path, nose=dict(redness=0.3), cheeks=dict(...))."""
    ch = editable(unreal.load_asset(path))
    st = ch.get_editor_property("skin_settings")
    acc = st.accents
    for region, vals in regions.items():
        r = getattr(acc, region)
        for k, v in vals.items():
            setattr(r, k, v)
        setattr(acc, region, r)
    st.accents = acc
    ss().commit_skin_settings(ch, st)
    log("accents " + str(regions))


def makeup(path, lips=None, lip_opacity=0.3, lip_color=None, blush=None, blush_int=0.15):
    ch = editable(unreal.load_asset(path))
    m = ch.makeup_settings
    e = m.eyes
    e.type = unreal.MetaHumanCharacterEyeMakeupType.NONE
    m.eyes = e
    b = m.blush
    if blush:
        b.type = getattr(unreal.MetaHumanCharacterBlushMakeupType, blush)
        b.intensity = blush_int
    else:
        b.type = unreal.MetaHumanCharacterBlushMakeupType.NONE
        b.intensity = 0.0
    m.blush = b
    l = m.lips
    if lips:
        l.type = getattr(unreal.MetaHumanCharacterLipsMakeupType, lips)
        l.opacity = lip_opacity
        if lip_color:
            l.color = unreal.LinearColor(lip_color[0], lip_color[1], lip_color[2], 1.0)
    else:
        l.type = unreal.MetaHumanCharacterLipsMakeupType.NONE
    m.lips = l
    f = m.foundation
    f.apply_foundation = False
    m.foundation = f
    ss().commit_makeup_settings(ch, m)
    log("makeup lips {0} blush {1}".format(lips, blush))


def build_base(name, preset, body=None, skin=None, teeth=None):
    """Duplicate a preset to SRC/name and set body, skin, teeth, makeup none. Saves."""
    path = SRC + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError(path + " exists")
    ch = make_identity.create_from_preset(name, preset)
    with make_identity.Editing(ch):
        if body:
            make_identity.apply_body(ch, body)
        if skin:
            make_identity.apply_skin(ch, skin)
        if teeth:
            make_identity.apply_teeth(ch, teeth)
        make_identity.apply_makeup(ch)
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    return path


def grooms(path, grooms, colour, clear=("Beard", "Mustache")):
    ch = editable(unreal.load_asset(path))
    inst = ch.internal_collection.default_instance
    for slot in clear:
        if slot not in grooms:
            inst.set_single_slot_selection(slot, unreal.MetaHumanPaletteItemKey())
    make_identity.apply_grooms(ch, grooms, colour)
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)


def save_as(path, new_name):
    """Duplicate the current in-memory state of `path` to SRC/new_name and save it."""
    new = SRC + new_name
    if unreal.EditorAssetLibrary.does_asset_exist(new):
        raise RuntimeError(new + " exists")
    a = unreal.EditorAssetLibrary.duplicate_asset(path, new)
    if not a:
        raise RuntimeError("duplicate failed")
    unreal.EditorAssetLibrary.save_asset(new, only_if_is_dirty=False)
    log("saved copy " + new)
    return new


def state(path):
    ch = unreal.load_asset(path)
    sk = ch.get_editor_property("skin_settings").skin
    i = ch.eyes_settings.eye_left.iris
    return "skin u{0:.2f} v{1:.2f} face {2} body {3} rough {4:.2f}; iris p({5:.2f},{6:.2f}) s({7:.2f},{8:.2f})".format(
        sk.u, sk.v, sk.face_texture_index, sk.body_texture_index, sk.roughness,
        i.primary_color_u, i.primary_color_v, i.secondary_color_u, i.secondary_color_v)


_seq = {"log": []}


def sequence(steps, gap=4):
    """Run a list of callables, each `gap` editor ticks after the one before (one-shot chain).
    Each call has its own state and its own handle; a new call stops the one before."""
    old = _seq.get("handle")
    if old is not None:
        try:
            unreal.unregister_slate_post_tick_callback(old)
        except Exception:
            pass
    st = {"steps": list(steps), "count": 0, "log": [], "handle": None}
    _seq.clear()
    _seq.update(st)

    def tick(dt):
        if st.get("stopped"):
            return
        st["count"] += 1
        if st["count"] < gap:
            return
        st["count"] = 0
        if not st["steps"]:
            st["stopped"] = True
            st["log"].append("DONE")
            try:
                unreal.unregister_slate_post_tick_callback(st["handle"])
            except Exception as e:
                st["log"].append("UNREG " + str(e))
            return
        f = st["steps"].pop(0)
        try:
            f()
            st["log"].append("ok")
        except Exception as e:
            st["log"].append("ERR " + str(e))

    st["handle"] = unreal.register_slate_post_tick_callback(tick)
    _seq["handle"] = st["handle"]
    _seq["log"] = st["log"]


def eyes_from(path, preset):
    """Copy iris, pupil and cornea of a preset to both eyes. Do this before place():
    a commit on a placed actor did not show in the captures (MariaElder_G test)."""
    ch = editable(unreal.load_asset(path))
    src = make_identity.load_preset(preset).eyes_settings
    eyes = ch.eyes_settings
    for side in ("eye_left", "eye_right"):
        e = getattr(eyes, side)
        s = getattr(src, side)
        e.iris = s.iris
        e.pupil = s.pupil
        e.cornea = s.cornea
        setattr(eyes, side, e)
    ss().commit_eyes_settings(ch, eyes)
    log("eyes from " + preset)


def fit_target(path, label, target):
    """Fit with alignment NONE to cache target `target`, moved in z by the neck-base
    difference against the placed actor. Then commit_face_state. Does not save."""
    import vfit
    t = vfit.load(target)
    a = vfit.read(label)
    n = 24049
    zs = [t[i * 3 + 2] for i in range(n)]
    lo, hi = min(zs), max(zs)
    band = [i for i in range(n) if zs[i] < lo + 0.05 * (hi - lo)]
    dz = sum(a[i * 3 + 2] - t[i * 3 + 2] for i in band) / len(band)
    moved = list(t)
    for i in range(len(moved) // 3):
        moved[i * 3 + 2] += dz
    ok = vfit.fit(path, moved, alignment="NONE")
    ch = unreal.load_asset(path)
    ss().commit_face_state(character=ch)
    log("fit_target {0} dz {1:.2f} ok {2}".format(target, dz, ok))
    return dz
