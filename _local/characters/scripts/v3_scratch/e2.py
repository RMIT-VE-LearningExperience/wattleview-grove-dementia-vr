import sys, unreal
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import v3, posture_bake as pb
out = []
try:
    pb.SRC = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3d"
    pb.HEAD_KEYS = [
        (0.0, {"head": {"flex": 4}, "neck_02": {"flex": 2}}),
        (2.0, {"head": {"flex": 4}, "neck_02": {"flex": 2}}),
        (3.5, {"head": {"flex": 0}, "neck_02": {"flex": 0}}),
        (8.5, {"head": {"flex": 0}, "neck_02": {"flex": 0}}),
        (10.0, {"head": {"flex": 1, "turn": -12}, "neck_02": {"turn": -5}}),
        (99.0, {"head": {"flex": 1, "turn": -12}, "neck_02": {"turn": -5}}),
    ]
    pb.REF_BONES = sorted(set(pb.POSTURE) | {"head", "neck_02", "hand_l", "hand_r"})
    ref = pb.capture_ref(v3.drv())
    pb.REF_V3E = ref
    pb.bake_deferred(ref=ref, dst="/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3e", posture={}, head=True)
    out.append("queued")
except Exception:
    import traceback; out.append(traceback.format_exc())
open(r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/e2.txt","w").write("\n".join(out))
