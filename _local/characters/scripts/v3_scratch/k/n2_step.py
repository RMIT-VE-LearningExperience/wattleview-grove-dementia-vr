# N2 step: read the PREVIOUS case (set in an earlier call), then set the NEXT case. Globals: G_PREV (tag or None), G_TAG, G_SET (or None)
_K=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
if G_PREV:
    G_OUT=G_PREV; G_ACTOR='R3N'
    exec(open(_K+'n2_read.py').read())
if G_SET is not None:
    exec(open(_K+'n2_set.py').read())
