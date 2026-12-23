import unreal,runpy
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py'); S=unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE; B='/Game/Stage1/Motion/AS_%s'
def go(out='/tmp/s16/nk.txt'):
    b,f=M['comps']('Enzo_Q'); open(out,'w').write('')
    def h(n):
        def g(k,loc,T):
            for c in(b,f):
                for x in('neck_01','neck_02','head'): t=c.get_socket_transform(x,S); w=c.get_socket_location(x); open(out,'a').write('%s %s %s T %.2f S %.3f q %.3f %.3f %.3f world z %.2f\n'%(n,c.get_name(),x,t.translation.x,t.scale3d.x,t.rotation.x,t.rotation.y,t.rotation.z,w.z))
        return g
    M['run']('Enzo_Q',[dict(body=(B%'PhotoE_Body',.03),face=(B%n,.03),cam=((14,300,140),(14,0,140),24),pp=h(n),cut=True,out='/tmp/s16/nk_%s.png'%n) for n in('PhotoE_Face','NKtest')],size=(700,700),warm=2,settle=6)
