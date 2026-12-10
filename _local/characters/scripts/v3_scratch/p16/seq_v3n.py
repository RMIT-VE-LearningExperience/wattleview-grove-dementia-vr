# P16 (copy of P15 seq_v3m.py): G_P16_SEQ_MODE='info' lists anim sections of LS_Clip24 / LS_Clip24_Blink;
# 'make' duplicates them to *_v3m (new assets only) and swaps every v3k section to v3m (no save);
# 'save' saves the two new sequences only.
import unreal
ea = unreal.EditorAssetLibrary
V3K = '/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k'; V3M = '/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3n'
PAIRS = (('/Game/_Local/Clip/LS_Clip24', '/Game/_Local/Clip/LS_Clip24_v3n'),
         ('/Game/_Local/Clip/LS_Clip24_Blink', '/Game/_Local/Clip/LS_Clip24_Blink_v3n'))
MODE = globals().get('G_P16_SEQ_MODE', 'info')
def secs(ls):
    out = []
    for b in ls.get_bindings():
        for t in b.get_tracks():
            if isinstance(t, unreal.MovieSceneSkeletalAnimationTrack):
                for s in t.get_sections():
                    a = s.get_editor_property('params').get_editor_property('animation')
                    out.append((str(b.get_display_name()), s, a.get_path_name() if a else None))
    return out
for src, dst in PAIRS:
    if MODE == 'make':
        if ea.does_asset_exist(dst): raise RuntimeError('exists ' + dst)
        ea.duplicate_asset(src, dst)
        ls = unreal.load_asset(dst); m = unreal.load_asset(V3M)
        for nm, s, a in secs(ls):
            if a and a.split('.')[0] == V3K:
                p = s.get_editor_property('params'); p.set_editor_property('animation', m); s.set_editor_property('params', p)
    if MODE == 'save':
        print(dst, ea.save_asset(dst, only_if_is_dirty=False))
    for path in (src, dst):
        if ea.does_asset_exist(path):
            ls = unreal.load_asset(path)
            print(path, ls.get_display_rate().numerator, ls.get_playback_start(), ls.get_playback_end(), [(n, a) for n, s, a in secs(ls)])
