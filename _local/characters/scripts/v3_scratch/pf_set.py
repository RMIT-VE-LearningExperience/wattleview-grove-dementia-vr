import sys, unreal
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import v3, animtest
L = []
try:
    if not unreal.EditorAssetLibrary.does_asset_exist("/Game/_Local/AnimTest/LS_V3Proof") or PF_SEQ:
        pass
except NameError:
    pass
try:
    if globals().get("PF_SEQ"):
        v3.use_seq("/Game/_Local/AnimTest/" + globals().get("PF_ANIM", "RT_AS_RelaxedIdle_R3_v3e_hands"))
    animtest.set_frame(PF_FRAME)
    L.append("ok frame %d" % PF_FRAME)
except Exception:
    import traceback; L.append(traceback.format_exc())
open(r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/pf_set.txt", "w").write("\n".join(L))
