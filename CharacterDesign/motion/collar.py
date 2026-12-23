"""collar.py (Unreal): near pictures of the collar with one mesh hidden at a time, to find which one makes a patch."""
import unreal,studio,runpy
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py')
def go(label,tag,t=30.,a=35,h=48,variants=('all','nobody','noface')):
    act=studio.find_actor(label); K={c.get_name():c for c in act.get_components_by_class(unreal.SkeletalMeshComponent)}
    def hook(v):
        def f(k,loc,T):
            K['Body'].set_render_in_main_pass(v!='nobody'); K['Face'].set_render_in_main_pass(v!='noface')
        return f
    J=[dict(body=(M['IDLE_B'],t),face=(M['IDLE_F'],t),cam=(a,95,h,26),pp=hook(v),out='/tmp/star3/%s_%s.png'%(tag,v)) for v in variants]
    J.append(dict(J[0],pp=hook('all'),out='/tmp/star3/%s_end.png'%tag)); M['run'](label,J,size=(700,700),warm=14)
