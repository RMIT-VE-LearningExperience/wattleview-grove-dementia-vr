"""True face blend at vertex level (editor Python, local file, not in git).

The 79 landmarks of make_identity only move proportions. This module reads all head
vertices of placed characters, makes a weighted mean and fits a character to it with
MetaHumanCharacterEditorSubsystem.fit_state_to_target_vertices.

    import vfit; importlib.reload(vfit)
    vfit.cache_preset("Grace")                      # place, read, save to cache, remove
    vfit.blend_fit(PATH, {"Vivian": 0.5, "Walter": 0.5})

HEAD SIZE (measured 2026-11-23): after a body change (Height, Fat, Muscularity) the head of
the character is larger than a preset head. alignment="TRANSLATION" keeps that scale (Enzo
1.23, David 1.11, Gardener 1.08). For a character with a changed body use alignment="NONE"
with a target that is moved in z by the neck-base difference (lowest 5 % of the target z
range: mean z of the placed actor minus mean z of the target). The head then has the size of
the target (scale 1.00). `scale_check.py` (system Python) measures the scale.

Face mesh vertex blocks (LOD0, DNA mesh order, checked 2026-11-23 with material ids):
    head 0..24048, teeth 24049..28294, left eye 28955..29724, right eye 29725..30494
"""
import json
import os

import unreal

import studio

PRESETS = "/MetaHumanCharacter/Optional/Presets/"
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache")
BLOCKS = {
    "head": (0, 24049),
    "teeth": (24049, 28295),
    "left_eye": (28955, 29725),
    "right_eye": (29725, 30495),
}
TOTAL = 33845


def log(msg):
    unreal.log("[vfit] " + str(msg))


def subsystem():
    return unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def face_mesh(label):
    actor = studio.find_actor(label)
    for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
        if comp.get_name() == "Face":
            return comp.get_skeletal_mesh_asset()
    raise RuntimeError("No Face component on " + label)


def read(label):
    """All LOD0 face vertices of a placed character as a flat list [x, y, z, x, y, z, ...]."""
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(
        face_mesh(label), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    count = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
    if count != TOTAL:
        raise RuntimeError("Unexpected vertex count {0}".format(count))
    result = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    vector_list = [x for x in result if isinstance(x, unreal.GeometryScriptVectorList)][0]
    flat = []
    for v in unreal.GeometryScript_List.convert_vector_list_to_array(vector_list):
        flat.extend((round(v.x, 5), round(v.y, 5), round(v.z, 5)))
    return flat


def cache_path(name):
    return os.path.join(CACHE, "verts_{0}.json".format(name))


def save(name, flat):
    if not os.path.isdir(CACHE):
        os.makedirs(CACHE)
    with open(cache_path(name), "w") as handle:
        json.dump(flat, handle)
    log("saved {0} ({1} vertices)".format(name, len(flat) // 3))


def load(name):
    with open(cache_path(name)) as handle:
        return json.load(handle)


def cache_actor(label, name):
    save(name, read(label))


def cache_preset(name, path=None):
    """Place a character, read the vertices, save them, remove the actor."""
    if os.path.isfile(cache_path(name)):
        log(name + " is in the cache")
        return
    path = path or (PRESETS + name)
    label = "VF_" + name
    studio.place(path, label, yaw=0.0)
    save(name, read(label))
    studio.remove(path, label)


def mean(weights):
    """Weighted mean of cached vertex sets. weights: {name: weight}."""
    total = float(sum(weights.values()))
    out = None
    for name, weight in weights.items():
        flat = load(name)
        w = weight / total
        if out is None:
            out = [x * w for x in flat]
        else:
            out = [a + x * w for a, x in zip(out, flat)]
    return out


def mix(base, other, amount):
    """base + amount * (other - base) for two flat lists."""
    return [a + amount * (b - a) for a, b in zip(base, other)]


def _vectors(flat, block):
    start, end = BLOCKS[block]
    return [unreal.Vector(flat[i * 3], flat[i * 3 + 1], flat[i * 3 + 2]) for i in range(start, end)]


def fit(path, flat, alignment="TRANSLATION", high_frequency=True, head_only=False):
    """Fit the face of the character at `path` to the vertices in `flat`. Does not save."""
    character = unreal.load_asset(path)
    ss = subsystem()
    if not ss.is_object_added_for_editing(character):
        if not ss.try_add_object_to_edit(character):
            raise RuntimeError("Cannot edit " + character.get_name())
    options = unreal.FitToTargetOptions()
    options.set_editor_property("alignment_options", getattr(unreal.MetaHumanAlignmentOptions, alignment))
    options.set_editor_property("disable_high_frequency_delta", not high_frequency)
    params = unreal.MetaHumanCharacterFitToVerticesParams()
    params.set_editor_property("head_vertices", _vectors(flat, "head"))
    if not head_only:
        params.set_editor_property("teeth_vertices", _vectors(flat, "teeth"))
        params.set_editor_property("left_eye_vertices", _vectors(flat, "left_eye"))
        params.set_editor_property("right_eye_vertices", _vectors(flat, "right_eye"))
    params.set_editor_property("options", options)
    ok = ss.fit_state_to_target_vertices(character, params)
    log("fit {0}: {1} (alignment {2}, high frequency {3})".format(character.get_name(), ok, alignment, high_frequency))
    return ok


def blend_fit(path, weights, **kwargs):
    return fit(path, mean(weights), **kwargs)


def distance(flat_a, flat_b, block="head"):
    """Mean and largest vertex distance in cm, after the removal of the mean offset."""
    start, end = BLOCKS[block]
    n = end - start
    off = [0.0, 0.0, 0.0]
    for i in range(start, end):
        for k in range(3):
            off[k] += (flat_a[i * 3 + k] - flat_b[i * 3 + k]) / n
    total = 0.0
    biggest = 0.0
    for i in range(start, end):
        d = sum((flat_a[i * 3 + k] - flat_b[i * 3 + k] - off[k]) ** 2 for k in range(3)) ** 0.5
        total += d
        biggest = max(biggest, d)
    return {"mean": round(total / n, 4), "max": round(biggest, 4), "offset": [round(x, 3) for x in off]}
