# globals: E_MUL (r,g,b), E_SAT, G_TAG
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
H=r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/h/'
r3=animtest.actor('R3')
body=[c for c in r3.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
mid=body.get_material(0)
assert isinstance(mid,unreal.MaterialInstanceDynamic)
mid.set_vector_parameter_value('Basecolor Global Multiply', unreal.LinearColor(E_MUL[0],E_MUL[1],E_MUL[2],1.0))
mid.set_scalar_parameter_value('Basecolor Global Saturation', E_SAT)
open(H+'log.txt','a').write('e_set %s %s %s\n'%(G_TAG,E_MUL,E_SAT))
G_VIEWS=[('neck_front',0.0,128.0,44.0,0.0,0.0),('neck_side',90.0,128.0,44.0,0.0,0.0)]
exec(open(H+'shot.py').read())
