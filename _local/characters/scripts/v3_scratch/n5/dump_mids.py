# N5: dump all params of R3N Face slot0 and Body slot0 MIDs. Globals: G_OUT (file)
import unreal, sys, traceback, json
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MEL=unreal.MaterialEditingLibrary
def comp(lab, nm):
    return [c for c in animtest.actor(lab).get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()==nm][0]
def dump(mid):
    d={'path':mid.get_path_name(),'chain':[]}
    p=mid
    while p is not None and isinstance(p, unreal.MaterialInstance):
        p=p.get_editor_property('parent'); d['chain'].append(p.get_path_name() if p else None)
    sc={}; ve={}; tx={}
    for n in MEL.get_scalar_parameter_names(mid):
        sc[str(n)]=mid.get_scalar_parameter_value(n)
    for n in MEL.get_vector_parameter_names(mid):
        v=mid.get_vector_parameter_value(n); ve[str(n)]=[round(v.r,4),round(v.g,4),round(v.b,4),round(v.a,4)]
    for n in MEL.get_texture_parameter_names(mid):
        t=mid.get_texture_parameter_value(n)
        if t:
            try: sz=[t.blueprint_get_size_x(), t.blueprint_get_size_y()]
            except Exception: sz=None
            tx[str(n)]=[t.get_path_name(), t.get_class().get_name(), sz]
        else: tx[str(n)]=None
    d['scalar']=sc; d['vector']=ve; d['texture']=tx
    return d
R={}
try:
    R['face']=dump(comp('R3N','Face').get_materials()[0])
    R['body']=dump(comp('R3N','Body').get_materials()[0])
except Exception:
    R['err']=traceback.format_exc()
open(G_OUT,'w').write(json.dumps(R,indent=1))
print(len(R.get('face',{}).get('scalar',{})), len(R.get('body',{}).get('scalar',{})), R.get('err','ok')[-500:])
