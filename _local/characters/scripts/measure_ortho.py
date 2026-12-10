"""v3 measurements: orthographic captures of Body + Face only (no hair, no garments).

    import measure_ortho as mo; mo.grab(out_dir)      # writes ortho_*.png + ortho_meta.json
    then run  python measure_ortho.py out_dir  outside Unreal to get the numbers.

Maria faces +X, her right is +Y, up is +Z. The capture background is black, so the mask is
any pixel brighter than a small threshold. Scale: ortho_width cm over the image width.
"""
import json
import os
import sys

SHOTS = {
    # name: (camera location, look direction yaw, ortho width cm, centre z)
    "front_full": ((800, 0, 90), 180.0, 340.0),
    "side_full": ((0, 800, 90), -90.0, 340.0),
    "front_head": ((800, 0, 150), 180.0, 60.0),
    "side_head": ((0, 800, 150), -90.0, 60.0),
    "front_chest": ((800, 0, 135), 180.0, 80.0),
}


def turned(face_deg, dist=800.0):
    """SHOTS for a body that faces face_deg (0 = +X, + toward +Y): true front and true right side."""
    import math
    out = {}
    for nm, off in (("front", 0.0), ("side", 90.0)):
        a = math.radians(face_deg + off)
        for part, z, wd in (("full", 90, 500.0), ("head", 135, 60.0), ("sh", 115, 80.0)):
            out["%s_%s" % (nm, part)] = ((dist * math.cos(a), dist * math.sin(a), z), 0.0, wd)
    return out


def grab(out_dir):
    import unreal
    import animtest
    import v3
    v3.ensure_capture()
    cap = animtest.actor("Studio_Capture")
    comp = cap.capture_component2d
    r3 = animtest.actor("R3")
    keep = ("Body", "Face")
    hidden = []
    for c in r3.get_components_by_class(unreal.PrimitiveComponent):
        if c.get_name() not in keep and c.is_visible():
            c.set_visibility(False)
            hidden.append(c)
    comp.clear_show_only_components()
    comp.show_only_actor_components(r3, False)
    comp.set_editor_property("primitive_render_mode", unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
    meta = {}
    try:
        for name, (loc, yaw, width) in SHOTS.items():
            comp.set_editor_property("ortho_width", width)
            cap.set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(0, 0, yaw), False, False)
            animtest.shoot(os.path.join(out_dir, "ortho_%s.png" % name), unreal.Vector(*loc),
                           unreal.Vector(0, 0, loc[2]),   # aim at the vertical axis through her (any yaw)
                           90.0)
            meta[name] = {"loc": loc, "width": width}
    finally:
        comp.set_editor_property("projection_type", unreal.CameraProjectionMode.PERSPECTIVE)
        comp.set_editor_property("primitive_render_mode", unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
        for c in hidden:
            c.set_visibility(True)
    with open(os.path.join(out_dir, "ortho_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print("ortho done", list(meta))


def analyse(out_dir, thr=12):
    import numpy as np
    from PIL import Image
    meta = json.load(open(os.path.join(out_dir, "ortho_meta.json")))
    res = {}
    for name, m in meta.items():
        a = np.asarray(Image.open(os.path.join(out_dir, "ortho_%s.png" % name)).convert("L")).astype(np.int32)
        h, w = a.shape
        s = m["width"] / w                      # cm per px
        mask = a > thr
        rows = np.where(mask.any(1))[0]
        z_of = lambda r: m["loc"][2] + (h / 2 - r) * s
        widths = [(z_of(r), mask[r].sum() * s, (np.where(mask[r])[0].min(), np.where(mask[r])[0].max())) for r in rows]
        res[name] = {"scale": s, "top_z": z_of(rows.min()), "bot_z": z_of(rows.max()),
                     "width_by_z": [(round(z, 1), round(wd, 1)) for z, wd, _ in widths[::max(1, len(widths) // 120)]]}
    return res


if __name__ == "__main__":
    print(json.dumps(analyse(sys.argv[1]), indent=0))
