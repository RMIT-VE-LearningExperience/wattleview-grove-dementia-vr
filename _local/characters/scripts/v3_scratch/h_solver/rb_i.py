import unreal, json, traceback
G = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/"
o = {}
try:
    AL = unreal.AnimationLibrary
    a = unreal.load_asset("/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3")
    b = unreal.load_asset("/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3i")
    names = [str(x) for x in AL.get_animation_track_names(b)]
    for t in (0.0, 2.0, 5.0, 6.0, 11.0):
        pa = AL.get_bone_poses_for_time(a, names, t % (227/30.0), False)
        pb_ = AL.get_bone_poses_for_time(b, names, t, False)
        o[str(t)] = {n: [y.translation.x, y.translation.y, y.translation.z, y.rotation.x, y.rotation.y, y.rotation.z, y.rotation.w, y.scale3d.x, x.translation.x, x.translation.y, x.translation.z] for n, x, y in zip(names, pa, pb_)}
    o["ok"] = True
except Exception:
    o["err"] = traceback.format_exc()
json.dump(o, open(G + "rb.json", "w"))
