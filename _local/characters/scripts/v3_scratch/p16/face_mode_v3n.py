# H9 Face mode toggle (R3N actor, component 'Face').
# G_FACE_MODE = 'leader' -> exact H8 leader state: no anim, ANIMATION_BLUEPRINT, update_animation_in_editor False,
#                           leader = AnimDriver SkeletalMeshComponent0 (post-process ABP_Face_PostProcess_C stays).
#                           Run it AFTER the editor has left LS_Clip24_Blink (opening another sequence restores the
#                           Face pre-sequence state, which can be single-node), then check the printed mode.
#             = 'anim'   -> blink state for /Game/_Local/Clip/LS_Clip24_Blink_v3n: leader cleared, sequence opened,
#                           frame G_FACE_FRAME (default 0) set; Sequencer drives the Face with AS_H9_FaceClip.
#                           Render with h6/clip_h6.py and G_MAKE_SEQ=False (see REBUILD.md # H9).
#             = 'info'
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MODE = globals().get('G_FACE_MODE', 'info')
F = {c.get_name(): c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
drv = animtest.actor('AnimDriver').skeletal_mesh_component
if MODE == 'leader':
    F.stop()
    F.set_update_animation_in_editor(False)
    F.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    F.set_editor_property('animation_data', unreal.SingleAnimationPlayData())
    F.set_leader_pose_component(drv, True)
elif MODE == 'anim':
    F.set_leader_pose_component(None, True)
    ls = unreal.load_asset('/Game/_Local/Clip/LS_Clip24_Blink_v3n')
    unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
    unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(globals().get('G_FACE_FRAME', 0)))
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
lp = F.get_editor_property('leader_pose_component')
pp = F.get_post_process_instance()
print('mode', F.get_animation_mode(), 'leader', lp.get_name() if lp else None,
      'upd', F.get_editor_property('update_animation_in_editor'),
      'pp', pp.get_class().get_name() if pp else None, 'head', F.get_socket_location('head'))
