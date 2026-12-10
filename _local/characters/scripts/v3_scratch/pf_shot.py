import unreal, sys, math, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3
A = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/'
L = []
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    T = {x.get_actor_label(): x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor)}
    r3 = animtest.actor('R3')
    comps = {c.get_name(): c for c in r3.get_components_by_class(unreal.SkeletalMeshComponent)}
    body = comps['Body']
    for lab in ('TMP_G7_C', 'TMP_G7_B', 'TMP_G7_T'):
        cc = T[lab].skeletal_mesh_component
        cc.set_visibility(False, False); cc.set_visibility(True, False)
    head = body.get_socket_location('head'); pel = body.get_socket_location('pelvis')
    hr = body.get_socket_location('hand_r')
    top = head.z + 18
    L.append('head=%s hand_r=%s' % (head, hr))
    def cam(az, dist, z, cx=0, cy=0):
        a = math.radians(az); return unreal.Vector(cx + dist * math.cos(a), cy + dist * math.sin(a), z)
    tg = PF_TAG
    animtest.shoot(A + 'v3e_%s_front.png' % tg, cam(22, 500, 88), unreal.Vector(0, 0, 88), v3.fov_for(195, 500))
    if PF_SIDE:
        animtest.shoot(A + 'v3e_%s_side.png' % tg, cam(112, 500, 88), unreal.Vector(0, 0, 88), v3.fov_for(195, 500))
    bot = pel.z - 5; fh = (top - bot) / 0.95; az = bot + fh / 2
    animtest.shoot(A + 'v3e_%s_medium.png' % tg, cam(22, 300, az, head.x, head.y), unreal.Vector(head.x, head.y, az), v3.fov_for(fh, 300))
    animtest.shoot(A + 'v3e_%s_hand.png' % tg, cam(-38, 140, hr.z, hr.x, hr.y), hr, v3.fov_for(45, 140))
    L.append('shots done')
except Exception:
    L.append(traceback.format_exc())
open(r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/pf_shot.txt', 'w').write('\n'.join(L) + '\n')
