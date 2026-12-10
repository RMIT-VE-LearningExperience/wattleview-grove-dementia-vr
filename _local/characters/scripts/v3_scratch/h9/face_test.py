# H9 blink try 3 (Face component evaluates its own animation).
# G_FT = 'asset'   -> read AS_H8_FaceBlinkTest: skeleton, length, curves
#      = 'single'  -> 2a: no leader, single node AS_H8_FaceBlinkTest, update_animation_in_editor True, pos 0.5 s
#      = 'read'    -> sockets, curves (anim instance + post-process), eyelid joint local transform
#      = 'seq'     -> 2b: build/open /Game/_Local/Clip/LS_H9_FaceTest (AnimDriver v3k + Face G_FT_ANIM) and set G_FT_FRAME
#      = 'frame'   -> only set_current_time(G_FT_FRAME) + refresh on the open sequence
# Leader restore: G_FACE_MODE='leader' + h8/face_mode.py, then v3.use_seq(v3k) + animtest.set_frame(150).
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MODE = globals().get('G_FT', 'read')
BLINK = '/Game/_Local/AnimTest/AS_H8_FaceBlinkTest'
V3K = '/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k'
LSP = '/Game/_Local/Clip/LS_H9_FaceTest'
CURVES = ('CTRL_expressions_eyeBlinkL', 'CTRL_expressions_eyeBlinkR')
L = []
try:
    a = animtest.actor('R3N')
    F = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}['Face']
    if MODE == 'asset':
        s = unreal.load_asset(globals().get('G_FT_ANIM', BLINK))
        L.append('skel %s len %.3f' % (s.get_editor_property('skeleton').get_path_name(), s.get_play_length()))
        al = unreal.AnimationLibrary
        names = al.get_animation_curve_names(s, unreal.RawCurveTrackTypes.RCT_FLOAT)
        L.append('curves %s' % [str(n) for n in names])
        for n in names:
            t, v = al.get_float_keys(s, n)
            L.append('%s keys t %s v %s' % (n, list(t)[:6], list(v)[:6]))
    elif MODE == 'single':
        L.append('before upd_in_editor %s' % F.get_editor_property('update_animation_in_editor'))
        F.set_leader_pose_component(None, True)
        F.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        F.set_update_animation_in_editor(True)
        F.set_animation(unreal.load_asset(BLINK))
        F.set_play_rate(1.0)
        F.play(False)
        F.set_position(0.5, False)
        L.append('set single node, pos %s' % F.get_position())
    elif MODE == 'read':
        for s in ('head', 'FACIAL_L_Eye', 'FACIAL_R_Eye'):
            L.append('%s %s' % (s, F.get_socket_location(s)))
        ai = F.get_anim_instance()
        pp = F.get_post_process_instance()
        for c in CURVES:
            L.append('%s anim %s pp %s' % (c, ai.get_curve_value(c) if ai else None, pp.get_curve_value(c) if pp else None))
        L.append('ai %s pp %s mode %s' % (ai.get_class().get_name() if ai else None, pp.get_class().get_name() if pp else None,
                                         F.get_animation_mode()))
        lids = [str(n) for n in F.get_all_socket_names() if 'yelid' in str(n) and 'Upper' in str(n)][:4]
        L.append('lid bones %s' % lids)
        for b in lids[:2]:
            t = F.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE)
            L.append('%s local loc %s rot %s' % (b, t.translation, t.rotation.rotator()))
    elif MODE in ('seq', 'frame'):
        if MODE == 'seq':
            ea = unreal.EditorAssetLibrary
            if ea.does_asset_exist(LSP):
                ls = unreal.load_asset(LSP)
            else:
                ls = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                    'LS_H9_FaceTest', '/Game/_Local/Clip', unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
            ls.set_display_rate(unreal.FrameRate(30, 1))
            for b in ls.get_bindings():
                b.remove()
            ls.set_playback_start(0); ls.set_playback_end(390)
            bd = ls.add_possessable(animtest.actor('AnimDriver'))
            sec = bd.add_track(unreal.MovieSceneSkeletalAnimationTrack).add_section(); sec.set_range(0, 390)
            p = sec.get_editor_property('params'); p.set_editor_property('animation', unreal.load_asset(V3K)); sec.set_editor_property('params', p)
            F.set_leader_pose_component(None, True)
            bf = ls.add_possessable(F)
            L.append('face binding %s parent %s' % (bf.get_display_name(), bf.get_parent().get_display_name() if bf.get_parent() else None))
            sec2 = bf.add_track(unreal.MovieSceneSkeletalAnimationTrack).add_section(); sec2.set_range(0, 390)
            p2 = sec2.get_editor_property('params'); p2.set_editor_property('animation', unreal.load_asset(globals().get('G_FT_ANIM', BLINK)))
            sec2.set_editor_property('params', p2)
            ea.save_asset(LSP, only_if_is_dirty=False)
            unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
        unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(globals().get('G_FT_FRAME', 15)))
        unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
        L.append('frame set %s' % globals().get('G_FT_FRAME', 15))
    lp = F.get_editor_property('leader_pose_component')
    L.append('state mode %s leader %s upd %s' % (F.get_animation_mode(), lp.get_name() if lp else None,
                                                 F.get_editor_property('update_animation_in_editor')))
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
