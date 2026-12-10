"""One groom test per editor session (editor Python, local, not in git). 2026-11-23.

The scalp groom shows only for the first groom assembly of an editor session.
Each call below is one MCP call; wait about 10 s between go() and wake().
    hairloop.setup()        # after the editor start
    hairloop.studio_up()    # next call
    hairloop.go(name)       # place MariaElder_T1, set groom, test capture
    studio.wake_hair()      # own call, about 10 s later
    hairloop.shot(name)     # captures to work\\MEhair_<name>_*.png
"""
import unreal

import make_identity
import round1
import studio

T1 = "/Game/MetaHumans/Src/MariaElder_T1"
WHITE = {"Melanin": 0.12, "Whiteness": 1.0, "Lightness": 0.85}
BROW = {"Melanin": 0.25, "Whiteness": 0.7, "Lightness": 0.6}
TMP = r"C:\Users\homie\AppData\Local\Temp\claude\f769517d8cedc871\67f20437-3f3f-45cc-b4f8-e2f1ca74ff19\scratchpad\hairtest"
W = round1.OUT + r"\work"


def setup():
    o = unreal.find_object(None, "/Script/UnrealEd.Default__EditorLoadingSavingSettings")
    o.set_editor_property("bAutoSaveEnable", False)
    round1.sequence([lambda: unreal.EditorLoadingAndSavingUtils.new_blank_map(False)], gap=10)


def studio_up():
    studio.build(new_level=False)


def lights():
    studio.relight(scale=6.0, sky=1.0)
    studio.prepare()


def go(name, path=T1, label="ME"):
    studio.place(path, label)
    ch = unreal.load_asset(path)
    make_identity.apply_grooms(ch, {"Hair": "Hair/" + name, "Eyebrows": "Eyebrows/WI_Eyebrows_M_Thin"}, WHITE)
    colour(ch, "Eyebrows", BROW)
    studio.capture(label, "t", TMP, only=("front_bust",))


def colour(ch, slot, values):
    """Set groom colour parameters of one slot, without a new assembly."""
    inst = ch.internal_collection.default_instance
    key = None
    for s in inst.get_slot_selection_data():
        if str(s.selection.slot_name) == slot:
            key = s.selection.selected_item
    if key is None:
        unreal.log_warning("[hairloop] no selection for " + slot)
        return
    params = inst.get_instance_parameters(item_path=unreal.MetaHumanPaletteItemPath(item_key=key))
    for n, v in values.items():
        p = next((p for p in params if str(p.name) == n), None)
        if p:
            p.set_float(value=float(v))


def shot(name, label="ME", out=W, prefix="MEhair_"):
    studio.capture(label, prefix + name.replace("WI_Hair_", ""), out,
                   only=("front_bust", "three_quarter_face", "profile_face"))


FINAL_HAIR = "WI_Hair_S_BobLayered"
FINAL_WHITE = {"Melanin": 0.08, "Whiteness": 1.0, "Lightness": 0.92}
VIEWS5 = ("front_bust", "three_quarter_face", "profile_face", "front_body", "profile_body")


def final(n):
    """Place MariaElder_T<n> first, set the final grooms, clear the outfit, save. One editor session each."""
    path = "/Game/MetaHumans/Src/MariaElder_T%d" % n
    studio.place(path, "ME")
    ch = unreal.load_asset(path)
    round1.editable(ch)
    ch.internal_collection.default_instance.set_single_slot_selection("Outfits", unreal.MetaHumanPaletteItemKey())
    make_identity.apply_grooms(ch, {"Hair": "Hair/" + FINAL_HAIR, "Eyebrows": "Eyebrows/WI_Eyebrows_M_Thin"}, FINAL_WHITE)
    colour(ch, "Eyebrows", BROW)
    ok = unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
    studio.capture("ME", "t", TMP, only=("front_bust",))
    print("saved", path, ok)


def final_shot(n):
    studio.capture("ME", "MariaElder_T%d" % n, W, only=VIEWS5)


GARMENT = ("Height", "Chest", "Waist", "Hip", "Across Shoulder", "Upper Arm Length", "Lower Arm Length", "Inseam")


def measure(label, path):
    """Height (sole to scalp top), head height (scalp top to chin), head count, and garment values."""
    import vfit
    a = vfit.read(label)
    n = 24049
    P = [(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]) for i in range(n)]
    top = max(p[2] for p in P)
    nose = max(P, key=lambda p: p[1])
    chin = min(p[2] for p in P if abs(p[0]) < 1.0 and p[1] > nose[1] - 4.5 and nose[2] - 12.0 < p[2] < nose[2])
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    act = [x for x in sub.get_all_level_actors() if x.get_actor_label() == label][0]
    body = [c for c in act.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "Body"][0]
    b = body.get_editor_property("skeletal_mesh_asset").get_bounds()
    sole = act.get_actor_location().z + b.origin.z - b.box_extent.z
    h, hh = top - sole, top - chin
    ch = unreal.load_asset(path)
    round1.editable(ch)
    g = {str(c.name): round(c.target_measurement, 1) for c in round1.ss().get_body_constraints(ch)}
    print("MEASURE", path, "height %.1f head %.1f heads %.2f" % (h, hh, h / hh))
    print("GARMENT", {k: g.get(k) for k in GARMENT}, "arm", round(g["Upper Arm Length"] + g["Lower Arm Length"], 1))


def body_place(path, label, grooms_from_asset=True):
    """Place, then assemble with the saved grooms and outfit (preview only, no save)."""
    studio.place(path, label)
    ch = round1.editable(unreal.load_asset(path))
    make_identity.subsystem().assemble_for_preview(ch)
    studio.capture(label, "t", TMP, only=("front_bust",))


def body_shot(name, label):
    studio.capture(label, name, W, only=("front_bust", "front_body", "profile_body"))
