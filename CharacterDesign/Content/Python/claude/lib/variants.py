"""Style frame variants of an identity draft (editor Python, local file, not in git).

    import variants; importlib.reload(variants)
    variants.skin(PATH, u=0.3, v=0.5)                 # change only the given values
    variants.shot(LABEL, "test_u30", OUT, ("front_face",))
"""
import unreal

import studio


def log(msg):
    unreal.log("[variants] " + str(msg))


def subsystem():
    return unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def _editable(character):
    ss = subsystem()
    if not ss.is_object_added_for_editing(character):
        if not ss.try_add_object_to_edit(character):
            raise RuntimeError("Cannot edit " + character.get_name())


def skin(path, u=None, v=None, tex=None, rough=None, body_tex=None):
    """Set skin values. A value of None stays as it is. Does not save the asset."""
    character = unreal.load_asset(path)
    _editable(character)
    settings = character.get_editor_property("skin_settings")
    props = settings.skin
    if u is not None:
        props.u = u
    if v is not None:
        props.v = v
    if tex is not None:
        props.face_texture_index = int(tex)
    if body_tex is not None:
        props.body_texture_index = int(body_tex)
    if rough is not None:
        props.roughness = rough
    settings.skin = props
    subsystem().commit_skin_settings(character, settings)
    now = character.get_editor_property("skin_settings").skin
    log("skin now u {0:.2f} v {1:.2f} face {2} body {3} rough {4:.2f}".format(
        now.u, now.v, now.face_texture_index, now.body_texture_index, now.roughness))


def face_like(path, source_path, strength=1.0):
    """Move the 79 standard face landmarks of `path` toward those of `source_path`.

    The base mesh (wrinkles, skin folds) stays; only the proportions change.
    strength 1.0 = the full distance from the shape of this moment. Does not save.
    """
    import make_identity
    character = unreal.load_asset(path)
    source = unreal.load_asset(source_path)
    pts = make_identity.landmarks_of(source)
    c = make_identity.centroid(pts)
    target = [(p[0] - c[0], p[1] - c[1], p[2] - c[2]) for p in pts]
    _editable(character)
    ss = subsystem()
    n = make_identity.BASE_LANDMARKS
    now = [(p.x, p.y, p.z) for p in ss.get_face_landmarks(character=character)][:n]
    c = make_identity.centroid(now)
    deltas = []
    biggest = 0.0
    for t, p in zip(target, now):
        d = ((t[0] - (p[0] - c[0])) * strength,
             (t[1] - (p[1] - c[1])) * strength,
             (t[2] - (p[2] - c[2])) * strength)
        biggest = max(biggest, (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5)
        deltas.append(unreal.Vector(d[0], d[1], d[2]))
    ss.translate_face_landmarks(character=character, landmark_indices=list(range(len(deltas))), deltas=deltas)
    ss.commit_face_state(character=character)
    log("face_like {0} -> {1}, strength {2:.2f}, largest move {3:.3f} cm".format(
        character.get_name(), source.get_name(), strength, biggest))


def shot(label, name, out_dir, only=("front_face",), warm=10):
    studio.capture(label, name, out_dir, only=only, warm=warm)
