import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
H=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/'
L=[]
r3=animtest.actor('R3')
for c in r3.get_components_by_class(unreal.SkeletalMeshComponent):
    if c.get_name() not in ('Body','Face'): continue
    for i in range(min(c.get_num_materials(),2)):
        m=c.get_material(i)
        L.append('%s slot%d %s %s'%(c.get_name(),i,m.get_name(),m.get_class().get_name()))
        if isinstance(m,unreal.MaterialInstance):
            for pv in m.get_editor_property('vector_parameter_values'):
                L.append('  V %s %s'%(pv.parameter_info.name,pv.parameter_value))
            for ps in m.get_editor_property('scalar_parameter_values'):
                n=str(ps.parameter_info.name)
                if any(k in n.lower() for k in ('color','sat','multiply','hue','tint','bright','melanin','red','value')):
                    L.append('  S %s %s'%(n,round(ps.parameter_value,4)))
            for pt in m.get_editor_property('texture_parameter_values'):
                L.append('  T %s %s'%(pt.parameter_info.name,pt.parameter_value.get_name() if pt.parameter_value else None))
            try:
                L.append('  parent %s'%m.get_editor_property('parent').get_path_name())
            except Exception: pass
open(H+'e_read.txt','w').write('\n'.join(L))
