# N2: set R3N body constraints = R3F base (from n2/base_bones.json) + G_SET {name: value (active) | None (inactive)}. No save.
import unreal, json, traceback
K=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/n2/'
L=[]
try:
    BASE=json.load(open(K+'base_bones.json'))['con']
    ss=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    ch=unreal.load_asset('/Game/_Local/MariaElder_R3N')
    cons=ss.get_body_constraints(ch)
    for i,c in enumerate(cons):
        n=str(c.name); act,val=BASE[n]
        if n in G_SET:
            v=G_SET[n]
            if v is None: act=False
            else: act=True; val=float(v)
        c.is_active=act; c.target_measurement=val; cons[i]=c
    ss.set_body_constraints(ch, cons)
    if globals().get('G_COMMIT',True): ss.commit_body_state(ch)
    L.append('set %s %s'%(globals().get('G_TAG',''),G_SET))
except Exception:
    L.append(traceback.format_exc())
open(K+'set_log.txt','a').write('\n'.join(L)+'\n')
print('\n'.join(L)[-500:])
