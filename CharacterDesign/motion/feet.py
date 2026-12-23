"""feet.py (Unreal): height of the feet and the pelvis of a placed person in the approved stand pose and in the take."""
import unreal,studio,json
def feet(label,name,times=(0.,4.,8.,9.6,11.)):
    b=[c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]; R=unreal.RelativeTransformSpace.RTS_COMPONENT
    for p,ts in(('/Game/Stage1/Pose/AS_%s_Stand'%label.replace('_R1','_A8'),(0.,)),('/Game/Stage1/Motion/AS_%s_Body'%name,times)):
        if not unreal.EditorAssetLibrary.does_asset_exist(p): continue
        for t in ts:
            b.play_animation(unreal.load_asset(p),False); b.set_position(t,False); b.set_play_rate(0.); print(p.split('/')[-1],t,' '.join('%s %.2f %.2f %.2f |'%((n,)+(lambda v:(v.x,v.y,v.z))(b.get_socket_transform(n,R).translation)) for n in('pelvis','foot_l','ball_l','foot_r','ball_r','head')))
