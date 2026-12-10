# H3 blink tries (2026-11-24). Both FAILED: eyelid bones do not move. Kept as a record. One step per MCP call.
# Assets: /Game/_Local/Clip/RT_v3k_BlinkTest = copy of v3k + float curves CTRL_expressions_eyeBlinkL/R = 1.0 (0-13 s).
#         /Game/_Local/Clip/LS_BlinkTest = 30 fps, AnimDriver + RT_v3k_BlinkTest, 0-390.
# Try 1: AnimDriver.propagate_curves_to_followers = True, LS_BlinkTest f150 + refresh.
#   Driver anim instance curve = 1.0; Face post-process instance (ABP_Face_PostProcess, RigLogic) curve = 0.0.
#   Lid gap (UpperA1 - LowerA1 z) 0.730 cm = open, same as no-blink. H3_blink_1.png: eyes open.
# Try 2: + Face.set_update_animation_in_editor(True) (was False). Same result: pp curve 0.0, gap 0.730.
# Restore (done): Face update_animation_in_editor False, propagate False, LS_V3Proof f150 + refresh.
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
TRY = globals().get('G_TRY', 'read')
a = animtest.actor('R3N')
F = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
d = animtest.actor('AnimDriver').skeletal_mesh_component
L = unreal.LevelSequenceEditorBlueprintLibrary
if TRY in ('try1', 'try2'):
    if TRY == 'try2':
        F.set_update_animation_in_editor(True)
    d.set_editor_property('propagate_curves_to_followers', True)
    L.open_level_sequence(unreal.load_asset('/Game/_Local/Clip/LS_BlinkTest'))
    L.set_current_time(150); L.refresh_current_level_sequence()
elif TRY == 'restore':
    F.set_update_animation_in_editor(False)
    d.set_editor_property('propagate_curves_to_followers', False)
    L.open_level_sequence(unreal.load_asset('/Game/_Local/AnimTest/LS_V3Proof'))
    L.set_current_time(150); L.refresh_current_level_sequence()
else:  # read (next call)
    u = F.get_socket_location('FACIAL_L_EyelidUpperA1'); lo = F.get_socket_location('FACIAL_L_EyelidLowerA1')
    print('gap', u.z - lo.z, 'head', F.get_socket_location('head'),
          'pp', F.get_post_process_instance().get_curve_value('CTRL_expressions_eyeBlinkL'))
