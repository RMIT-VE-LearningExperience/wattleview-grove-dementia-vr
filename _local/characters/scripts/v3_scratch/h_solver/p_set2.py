import sys, unreal
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import v3, animtest
H=r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/"
try:
    v3.use_seq(G_SEQ)
    animtest.set_frame(G_F); s='ok set %s %d'%(G_SEQ,G_F)
except Exception:
    import traceback; s=traceback.format_exc()
open(H+"log.txt","a").write(s+'\n')
