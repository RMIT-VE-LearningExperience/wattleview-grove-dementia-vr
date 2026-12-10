import unreal, json, sys, traceback
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import posture_bake as pb
G = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/"
SRC = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3"
DST = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3h"
out = []
def bake():
    ea = unreal.EditorAssetLibrary
    if ea.does_asset_exist(DST):
        raise RuntimeError("dst exists, not overwritten")
    D = json.load(open(G + "keys_v3h.json"))
    names = D["names"]; K = D["k"]; n = len(K)
    s0 = unreal.load_asset(SRC)
    tn = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s0)]
    miss = [b for b in tn if b not in names]
    if miss: raise RuntimeError("missing %s" % miss[:5])
    ea.duplicate_asset(SRC, DST)
    s = unreal.load_asset(DST)
    ctl = s.controller
    ctl.open_bracket(unreal.Text("v3h"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(n - 1), True)
    for b in tn:
        j = names.index(b)
        T = []; Q = []; S = []
        for f in range(n):
            v = K[f][j]
            T.append(unreal.Vector(v[0], v[1], v[2])); Q.append(unreal.Quat(v[3], v[4], v[5], v[6])); S.append(unreal.Vector(v[7], v[8], v[9]))
        ctl.set_bone_track_keys(b, T, Q, S, True)
    ctl.close_bracket(True)
    ok = ea.save_asset(DST, only_if_is_dirty=False)
    return "ok %s frames %d tracks %d saved %s len %.3f" % (DST, n, len(tn), ok, s.get_play_length())
try:
    pb.STATUS["v3h"] = "queued"
    holder = {}
    def tick(dt):
        unreal.unregister_slate_post_tick_callback(holder["h"])
        try:
            r = bake()
        except Exception:
            r = "error " + traceback.format_exc()
        pb.STATUS["v3h"] = r
        open(G + "bake.txt", "w").write(r)
    holder["h"] = unreal.register_slate_post_tick_callback(tick)
    out.append("queued")
except Exception:
    out.append(traceback.format_exc())
open(G + "bake_q.txt", "w").write("\n".join(out))
