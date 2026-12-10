# H9 blink clip sequence. /Game/_Local/Clip/LS_Clip24_Blink = copy of LS_Clip24 (AnimDriver v3k, 24 fps, 0-312)
# plus a Face possessable with a skeletal anim track (G_BS_ANIM, default AS_H9_FaceClip), range 0-312, in step with the body.
# G_BS = 'build' -> make/refresh the sequence (Face leader cleared), save, open, set G_BS_FRAME
#      = 'frame' -> set_current_time(G_BS_FRAME) + refresh on the open sequence
#      = 'read'  -> Face mode, Face head/eyes, driver head (+6 z = leader-mode Face head), blink curves (anim + RigLogic pp)
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MODE = globals().get('G_BS', 'read')
SRC = '/Game/_Local/Clip/LS_Clip24'
LSP = '/Game/_Local/Clip/LS_Clip24_Blink'
ANIM = globals().get('G_BS_ANIM', '/Game/_Local/AnimTest/AS_H9_FaceClip')
CURVES = ('CTRL_expressions_eyeBlinkL', 'CTRL_expressions_eyeBlinkR')
L = []
try:
    F = {c.get_name(): c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
    drv = animtest.actor('AnimDriver').skeletal_mesh_component
    if MODE == 'build':
        ea = unreal.EditorAssetLibrary
        if not ea.does_asset_exist(LSP):
            ea.duplicate_asset(SRC, LSP)
        ls = unreal.load_asset(LSP)
        for b in ls.get_bindings():
            if b.get_display_name() == 'Face':
                b.remove()
        F.set_leader_pose_component(None, True)
        bf = ls.add_possessable(F)
        sec = bf.add_track(unreal.MovieSceneSkeletalAnimationTrack).add_section(); sec.set_range(0, 312)
        p = sec.get_editor_property('params'); p.set_editor_property('animation', unreal.load_asset(ANIM))
        sec.set_editor_property('params', p)
        L.append('bindings %s' % [(b.get_display_name(), b.get_parent().get_display_name() if b.get_parent() else None) for b in ls.get_bindings()])
        L.append('rate %s range %s-%s' % (ls.get_display_rate().numerator, ls.get_playback_start(), ls.get_playback_end()))
        ea.save_asset(LSP, only_if_is_dirty=False)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
    if MODE in ('build', 'frame'):
        unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(globals().get('G_BS_FRAME', 216)))
        unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
        L.append('frame %s' % globals().get('G_BS_FRAME', 216))
    if MODE == 'read':
        h = F.get_socket_location('head'); d = drv.get_socket_location('head')
        L.append('face head %s' % h)
        L.append('drv head+6 (%.3f, %.3f, %.3f)  delta (%.3f, %.3f, %.3f)' % (d.x, d.y, d.z + 6, h.x - d.x, h.y - d.y, h.z - d.z - 6))
        for s in ('FACIAL_L_Eye', 'FACIAL_R_Eye'):
            L.append('%s %s' % (s, F.get_socket_location(s)))
        ai = F.get_anim_instance(); pp = F.get_post_process_instance()
        for c in CURVES:
            L.append('%s anim %s pp %s' % (c, ai.get_curve_value(c) if ai else None, pp.get_curve_value(c) if pp else None))
        L.append('ai %s' % (ai.get_class().get_name() if ai else None))
    lp = F.get_editor_property('leader_pose_component')
    L.append('state mode %s leader %s' % (F.get_animation_mode(), lp.get_name() if lp else None))
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
