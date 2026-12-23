import unreal,studio,runpy,json,traceback
def go():
    M=runpy.run_path('/path/to/CharacterDesign/motion/motion.py')
    a=studio.find_actor('Enzo_R1'); k=[c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]; o={}
    w=unreal.RelativeTransformSpace.RTS_COMPONENT
    print(M['IDLE_B'], a.get_actor_location().z)
    for t in (0.,12.,30.):
        k.play_animation(unreal.load_asset(M['IDLE_B']) if isinstance(M['IDLE_B'],str) else M['IDLE_B'],False); k.set_position(t,False); k.set_play_rate(0.)
        for b in('foot_l','ball_l','foot_r','ball_r'):
            T=k.get_socket_transform(b,w); g=lambda p:(lambda v:[v.x,v.y,v.z])(unreal.MathLibrary.transform_location(T,unreal.Vector(*p)))
            o['%s@%g'%(b,t)]=[g((0,0,0)),g((1,0,0)),g((0,1,0)),g((0,0,1))]
    json.dump(o,open('/tmp/star11/foot.json','w'))
try: go()
except Exception: print(traceback.format_exc())
