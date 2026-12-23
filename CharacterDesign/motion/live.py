"""live.py (Unreal): go(label,out,jobs): the real joints (with the corrective joints) of the placed body at times of an animation -> json {key: [[x,y,z,qx,qy,qz,qw] per bone]}. jobs: [(key,anim,t)]"""
import unreal,studio,runpy,json
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py')
def go(label,out,jobs):
    b,f=M['comps'](label); N=[str(b.get_bone_name(i)) for i in range(b.get_num_bones())]; D={}; S=unreal.RelativeTransformSpace.RTS_COMPONENT
    def hook(key,last):
        def g(k,loc,T):
            D[key]=[(lambda t:[round(v,6) for v in(t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w)])(b.get_socket_transform(n,S)) for n in N]
            if last: json.dump(dict(N=N,D=D),open(out,'w'))
        return g
    M['run'](label,[dict(body=(a,t),cam=(0,300,100,30),pp=hook(k,i==len(jobs)-1),out='/tmp/star3/live.png') for i,(k,a,t) in enumerate(jobs)],size=(64,64),warm=1,settle=4)
