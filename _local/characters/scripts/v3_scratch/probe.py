import sys, unreal
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import animtest, v3
r3 = animtest.actor('R3')
body = [c for c in r3.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
d = v3.drv()
ls = unreal.LevelSequenceEditorBlueprintLibrary.get_current_level_sequence()
t = unreal.LevelSequenceEditorBlueprintLibrary.get_current_time()
L = ["seq=%s t=%s" % (ls.get_name() if ls else None, t)]
for c, n in ((body, "body"), (d, "drv")):
    h = c.get_socket_location('hand_r'); hd = c.get_socket_location('head')
    L.append("%s hand_r z=%.2f head=(%.2f,%.2f,%.2f)" % (n, h.z, hd.x, hd.y, hd.z))
rr = body.get_socket_rotation("head"); L.append("head rot %s" % rr)
try:
    L.append("drv anim=%s mode=%s" % (d.get_editor_property("animation_data").get_editor_property("anim_to_play"), d.get_animation_mode()))
except Exception as e:
    L.append(str(e))
open(r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/probe.txt", "w").write("\n".join(L))
