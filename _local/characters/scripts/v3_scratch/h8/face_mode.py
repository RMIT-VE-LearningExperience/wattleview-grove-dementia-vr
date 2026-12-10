# H8 Face component mode (R3N actor, component 'Face', mesh = transient FaceMesh_0, skeleton Face_Archetype_Skeleton).
# Recorded leader state (H8 C1, 2026-11-24): leader_pose_component = AnimDriver SkeletalMeshComponent0,
#   animation_mode ANIMATION_BLUEPRINT, anim_class None, anim instance AnimPreviewInstance, post-process instance
#   ABP_Face_PostProcess_C (component override; mesh post_process_anim_blueprint None), disable_post_process_blueprint False,
#   update_animation_in_editor False, animation_data anim None.
# G_FACE_MODE = 'leader' -> restore that state exactly
#             = 'anim'   -> no leader, single node, G_FACE_SEQ (default AS_H8_FaceClip), position G_FACE_T s, not playing
#             = 'pos'    -> only set position G_FACE_T on the current single-node animation
#             = 'info'
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MODE = globals().get('G_FACE_MODE', 'info')
SEQ = globals().get('G_FACE_SEQ', '/Game/_Local/AnimTest/AS_H8_FaceClip')
T = float(globals().get('G_FACE_T', 0.0))
a = animtest.actor('R3N')
F = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
drv = animtest.actor('AnimDriver').skeletal_mesh_component


def refresh():
    for m in ('tick_animation', 'refresh_bone_transforms'):
        if hasattr(F, m):
            try:
                getattr(F, m)(0.0, False) if m == 'tick_animation' else getattr(F, m)()
            except TypeError:
                getattr(F, m)()


if MODE == 'leader':
    F.stop()
    F.set_update_animation_in_editor(False)
    F.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    F.set_editor_property('animation_data', unreal.SingleAnimationPlayData())  # anim None, looping/playing True, pos 0, rate 1
    F.set_leader_pose_component(drv, True)
elif MODE == 'anim':
    F.set_leader_pose_component(None, True)
    F.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    F.set_update_animation_in_editor(True)
    F.set_animation(unreal.load_asset(SEQ))
    F.set_play_rate(1.0)
    F.play(False)
    F.stop()
    F.set_position(T, False)
    refresh()
elif MODE == 'pos':
    F.set_position(T, False)
    refresh()
lp = F.get_editor_property('leader_pose_component')
pp = F.get_post_process_instance()
ad = F.get_editor_property('animation_data')
print('mode', F.get_animation_mode(), 'leader', lp.get_name() if lp else None,
      'anim', ad.get_editor_property('anim_to_play').get_name() if ad.get_editor_property('anim_to_play') else None,
      'pos', F.get_position() if F.get_animation_mode() == unreal.AnimationMode.ANIMATION_SINGLE_NODE else '-',
      'pp', pp.get_class().get_name() if pp else None,
      'head', F.get_socket_location('head'))
