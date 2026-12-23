"""Make a MetaHuman identity draft on UE 5.7.4 from the team specification.

Run inside the editor (Python). Local file, not in git.

    import importlib, sys
    sys.path.insert(0, r"C:\\path\\to\\WattleviewGrove\\_local\\characters\\scripts")
    import make_identity; importlib.reload(make_identity)
    make_identity.run("MariaAge40Reference")

UE 5.7 does not expose the preset blend to script (BlendFaceRegion is C++ only).
Approximation used here: start from a copy of the dominant preset, then move the
face landmarks to the weighted mean of the preset landmarks (centroid-aligned).
"""
import json
import os

import unreal

SPEC_PATH = r"C:\path\to\WattleviewGrove\_local\reference\ue58\character_reference_v1.json"
PRESET_ROOT = "/MetaHumanCharacter/Optional/Presets"
GROOM_ROOT = "/MetaHumanCharacter/Optional/Grooms/Bindings"
DEST_ROOT = "/Game/MetaHumans/Src"

# The face model has 79 standard landmarks. A preset can have more (landmarks
# that an artist added, at the end of the list: Vivian and Grace 81, Jelena 88).
# Only the standard ones have the same meaning in every preset.
BASE_LANDMARKS = 79

HAIR_PARAM_NAMES = {"Melanin": "Melanin", "Whiteness": "Whiteness", "Lightness": "Lightness"}


def log(msg):
    unreal.log("[make_identity] " + str(msg))


def subsystem():
    return unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def load_preset(name):
    asset = unreal.load_asset("{0}/{1}.{1}".format(PRESET_ROOT, name))
    if not asset:
        raise RuntimeError("Preset not found: " + name)
    return asset


class Editing(object):
    """Register a character for edit; remove it at the end."""

    def __init__(self, character):
        self.character = character
        self.added = False

    def __enter__(self):
        ss = subsystem()
        if ss.is_object_added_for_editing(self.character):
            return self.character
        if not ss.try_add_object_to_edit(self.character):
            raise RuntimeError("Cannot edit " + self.character.get_name())
        self.added = True
        return self.character

    def __exit__(self, *exc):
        if self.added:
            subsystem().remove_object_to_edit(self.character)
        return False


def landmarks_of(character):
    with Editing(character):
        pts = subsystem().get_face_landmarks(character=character)
    if len(pts) < BASE_LANDMARKS:
        raise RuntimeError("{0}: only {1} landmarks".format(character.get_name(), len(pts)))
    return [(p.x, p.y, p.z) for p in pts][:BASE_LANDMARKS]


def centroid(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def blended_landmarks(blend):
    """Weighted mean of the preset landmarks, each relative to its own centroid."""
    total = sum(blend.values())
    acc = None
    for name, weight in blend.items():
        pts = landmarks_of(load_preset(name))
        c = centroid(pts)
        rel = [(p[0] - c[0], p[1] - c[1], p[2] - c[2]) for p in pts]
        w = weight / total
        if acc is None:
            acc = [(r[0] * w, r[1] * w, r[2] * w) for r in rel]
        else:
            if len(rel) != len(acc):
                raise RuntimeError("Landmark count differs for " + name)
            acc = [(a[0] + r[0] * w, a[1] + r[1] * w, a[2] + r[2] * w) for a, r in zip(acc, rel)]
        log("landmarks {0}: {1} points, weight {2:.2f}".format(name, len(pts), w))
    return acc


def create_from_preset(name, dominant):
    path = "{0}/{1}".format(DEST_ROOT, name)
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError(path + " exists. Delete it or use a new name.")
    asset = unreal.EditorAssetLibrary.duplicate_asset(
        "{0}/{1}".format(PRESET_ROOT, dominant), path)
    if not asset:
        raise RuntimeError("Duplicate failed: " + dominant)
    log("created {0} from preset {1}".format(path, dominant))
    return asset


def apply_face_blend(character, blend, strength=1.0):
    target = blended_landmarks(blend)
    ss = subsystem()
    now = [(p.x, p.y, p.z) for p in ss.get_face_landmarks(character=character)][:BASE_LANDMARKS]
    c = centroid(now)
    deltas = []
    biggest = 0.0
    for t, p in zip(target, now):
        d = ((t[0] - (p[0] - c[0])) * strength,
             (t[1] - (p[1] - c[1])) * strength,
             (t[2] - (p[2] - c[2])) * strength)
        biggest = max(biggest, (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5)
        deltas.append(unreal.Vector(d[0], d[1], d[2]))
    ss.translate_face_landmarks(
        character=character,
        landmark_indices=list(range(len(deltas))),
        deltas=deltas)
    ss.commit_face_state(character=character)
    log("face blend done, largest landmark move {0:.3f} cm".format(biggest))


def apply_body(character, body):
    ss = subsystem()
    constraints = ss.get_body_constraints(character)
    index = {str(c.name): i for i, c in enumerate(constraints)}
    for key, value in body.items():
        i = index.get(key)
        if i is None:
            log("WARNING body constraint not found: {0}. Names: {1}".format(key, sorted(index)))
            continue
        c = constraints[i]
        log("body {0}: range {1:.2f}..{2:.2f}, was {3:.2f}, set {4:.2f}".format(
            key, c.min_measurement, c.max_measurement, c.target_measurement, value))
        c.is_active = True
        c.target_measurement = value
        constraints[i] = c  # an array element is a copy: write it back
    ss.set_body_constraints(character, constraints)
    ss.commit_body_state(character)
    after = {str(c.name): c for c in ss.get_body_constraints(character)}
    for key in body:
        if key in after:
            log("body {0} is now {1:.2f} (active {2})".format(
                key, after[key].target_measurement, after[key].is_active))


def apply_skin(character, skin):
    settings = character.get_editor_property("skin_settings")
    props = settings.skin
    props.u = skin["u"]
    props.v = skin["v"]
    props.face_texture_index = int(skin["face_texture_index"])
    props.roughness = skin["roughness"]
    settings.skin = props
    character.preview_material_type = unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE
    subsystem().commit_skin_settings(character, settings)
    log("skin set: {0}".format(skin))


def apply_teeth(character, teeth):
    head = character.get_editor_property("head_model_settings")
    t = head.teeth
    for key, value in (teeth or {}).items():
        t.set_editor_property(key, value)
    head.teeth = t
    subsystem().commit_head_model_settings(character, head)
    log("teeth set: {0}".format(teeth))


def apply_eyes(character, iris_from, sclera_tint):
    eyes = character.eyes_settings
    if iris_from:
        src = load_preset(iris_from).eyes_settings
        left, right = eyes.eye_left, eyes.eye_right
        left.iris = src.eye_left.iris
        right.iris = src.eye_right.iris
        eyes.eye_left, eyes.eye_right = left, right
    if sclera_tint:
        for side in ("eye_left", "eye_right"):
            eye = getattr(eyes, side)
            sclera = eye.sclera
            sclera.use_custom_tint = True
            sclera.tint = unreal.LinearColor(sclera_tint[0], sclera_tint[1], sclera_tint[2], 1.0)
            eye.sclera = sclera
            setattr(eyes, side, eye)
    subsystem().commit_eyes_settings(character, eyes)
    log("eyes set: iris from {0}, sclera tint {1}".format(iris_from, sclera_tint))


def apply_makeup(character):
    """Remove the makeup of the preset (eyes, blush, lips). The specification has no makeup."""
    m = character.makeup_settings
    eyes = m.eyes
    eyes.type = unreal.MetaHumanCharacterEyeMakeupType.NONE
    m.eyes = eyes
    blush = m.blush
    blush.type = unreal.MetaHumanCharacterBlushMakeupType.NONE
    blush.intensity = 0.0
    m.blush = blush
    lips = m.lips
    lips.type = unreal.MetaHumanCharacterLipsMakeupType.NONE
    m.lips = lips
    foundation = m.foundation
    foundation.apply_foundation = False
    m.foundation = foundation
    subsystem().commit_makeup_settings(character, m)
    now = character.makeup_settings
    log("makeup now: eyes {0}, blush {1}, lips {2}".format(now.eyes.type, now.blush.type, now.lips.type))


def apply_grooms(character, grooms, hair_colour):
    collection = character.internal_collection
    instance = collection.default_instance
    keys = {}
    for slot, rel in grooms.items():
        asset_name = rel.split("/")[-1]
        item = unreal.load_asset(rel if rel.startswith("/") else "{0}/{1}.{2}".format(GROOM_ROOT, rel, asset_name))  # own hair: full path
        if not item:
            log("WARNING groom not found: " + rel)
            continue
        key = collection.try_add_item_from_wardrobe_item(slot, item)
        instance.set_single_slot_selection(slot, key)
        keys[slot] = key
        log("groom {0}: {1}".format(slot, asset_name))
    subsystem().assemble_for_preview(character)  # ScriptName of RunCharacterEditorPipelineForPreview
    for slot in ("Hair", "Eyebrows", "Beard", "Mustache"):
        if slot not in keys or not hair_colour:
            continue
        params = instance.get_instance_parameters(
            item_path=unreal.MetaHumanPaletteItemPath(item_key=keys[slot]))
        names = [str(p.name) for p in params]
        log("{0} parameters: {1}".format(slot, names))
        # optional own colour for one slot: colour=dict(Melanin=.., Eyebrows=dict(Melanin=..))
        colours = dict((k, v) for k, v in hair_colour.items() if not isinstance(v, dict))
        colours.update(hair_colour.get(slot) or {})
        for spec_name, value in colours.items():
            wanted = HAIR_PARAM_NAMES.get(spec_name, spec_name)
            param = next((p for p in params if str(p.name) == wanted), None)
            if param is None:
                log("WARNING {0}: no parameter {1}".format(slot, wanted))
                continue
            param.set_float(value=float(value))


def run(spec_name, asset_name=None, face_strength=1.0, steps=("face", "body", "skin", "teeth", "eyes", "makeup", "grooms")):
    with open(SPEC_PATH, "r") as handle:
        spec = json.load(handle)[spec_name]
    asset_name = asset_name or spec_name
    blend = spec["blend"]
    dominant = max(blend, key=blend.get)
    path = "{0}/{1}".format(DEST_ROOT, asset_name)
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        character = unreal.load_asset(path)
        log("using existing " + path)
    else:
        character = create_from_preset(asset_name, dominant)
    with Editing(character):
        if "face" in steps:
            apply_face_blend(character, blend, face_strength)
        if "body" in steps:
            apply_body(character, spec["body"])
        if "skin" in steps:
            apply_skin(character, spec["skin"])
        if "teeth" in steps:
            apply_teeth(character, spec.get("teeth"))
        if "eyes" in steps:
            apply_eyes(character, spec.get("iris_from"), spec.get("sclera_tint"))
        if "makeup" in steps:
            apply_makeup(character)
        if "grooms" in steps:
            apply_grooms(character, spec["grooms"], spec.get("hair_colour"))
    unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    log("saved " + path)
    return character
