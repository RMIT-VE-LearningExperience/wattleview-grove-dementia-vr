# P16 bake (copy of P15 bake_v3n.py) (copy of k/bake_v3k.py pattern): keys_v3n.json -> /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3n.
# Deferred to a Slate post-tick. First run duplicates v3k -> v3m (v3k untouched); later runs only rewrite the v3m keys.
# Save only when G_P16_SAVE is True (save_asset(DST, only_if_is_dirty=False)). Status in data/p16/bake_n.txt.
import unreal, json, traceback, builtins
G = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/p16/"
SRC = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k"
DST = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3n"
SAVE = bool(globals().get('G_P16_SAVE', False))
def bake():
    ea = unreal.EditorAssetLibrary
    D = json.load(open(G + "keys_v3n.json"))
    names = [x.lower() for x in D["names"]]; K = D["k"]; n = len(K)
    if not ea.does_asset_exist(DST):
        s0 = unreal.load_asset(SRC)
        ea.duplicate_asset(SRC, DST)
    s = unreal.load_asset(DST)
    tn = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s)]
    miss = [b for b in tn if b.lower() not in names]
    if miss: raise RuntimeError("missing %s" % miss[:5])
    ctl = s.controller
    ctl.open_bracket(unreal.Text("v3n"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(n - 1), True)
    for b in tn:
        j = names.index(b.lower())
        T = []; Q = []; S = []
        for f in range(n):
            v = K[f][j]
            T.append(unreal.Vector(v[0], v[1], v[2])); Q.append(unreal.Quat(v[3], v[4], v[5], v[6])); S.append(unreal.Vector(v[7], v[8], v[9]))
        ctl.set_bone_track_keys(b, T, Q, S, True)
    ctl.close_bracket(True)
    ok = ea.save_asset(DST, only_if_is_dirty=False) if SAVE else "not saved (gate)"
    return "ok %s frames %d tracks %d saved %s len %.3f" % (DST, n, len(tn), ok, s.get_play_length())
holder = {}
def _tick(dt):
    unreal.unregister_slate_post_tick_callback(holder["h"])
    try:
        r = bake()
    except Exception:
        r = "error " + traceback.format_exc()
    builtins.P16_BAKE = r
    open(G + "bake_n.txt", "w").write(r)
builtins.P16_BAKE = "queued"
open(G + "bake_n.txt", "w").write("queued")
holder["h"] = unreal.register_slate_post_tick_callback(_tick)
print("queued")
