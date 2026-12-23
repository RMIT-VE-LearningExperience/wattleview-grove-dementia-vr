"""plants_film.py (Blender): plants of the film garden at 100 x scale (cm): Unreal drops faces that are too small, so the plants in metres lost their leaf stalks, trusses and fruit. TomatoB_1..4, TomatoH (the plant that the gardener holds: stem close to the stake), FigB, BasilB -> fbx/. Place them with scale 1 (garden.py plant(...,cm=True))."""
H0='/path/to/CharacterDesign/garden/'; S=open(H0+'plants.py').read().split('O=[tomato(1)')[0].replace("H=__file__.rsplit('/',1)[0]+'/'","H='%s'"%H0)
A="    return s.obj('Tomato_%d'%seed)"; assert A in S
S=S.replace(A,"    tip(s,P,seed)\n"+A)
exec(S)
def tip(s,P,seed):
    """growing tip: the stem goes on, thin and bent, with small young leaves"""
    r=random.Random(100+seed); p=P[-1]; d=(P[-1]-P[-3]).normalized(); T=[p.copy()]
    for i in range(8): d=(d+V((r.uniform(-.12,.12)+.05,r.uniform(-.12,.12),0))).normalized(); T.append(T[-1]+d*.011)
    s.tube(T,[.0035-.0024*i/8 for i in range(9)],'stem',6)
    for i in range(1,9):
        a=seed+i*2.4; q=V((math.cos(a),math.sin(a),.9+.12*i)); l=.075-.005*i; m=T[i]+q.normalized()*.016; s.tube([T[i],m],.0011,'stem',5); s.leaf(m,q,V((-q.x*.4,-q.y*.4,1)),l,l*.40,tom,'leaf',droop=r.uniform(.3,.8),fold=.35,n=16)
O=[tomato(1),tomato(2,1.5,.6),tomato(3,1.25,.35),tomato(4,1.4,.7)]
for i,o in enumerate(O): o.name='TomatoB_%d'%(i+1)
# held plant: the same leaves, the stem 1.4 cm from the stake
src=S[S.index('def tomato('):S.index('FIGP=')]; a='P.append(V((.035*math.sin(5*t+seed)+.02*math.sin(11*t),.035*math.cos(4*t+2*seed)+.03,h*t)))'; assert a in src
src=src.replace(a,'P.append(V((.004*math.sin(5*t+seed)+.011,.004*math.cos(4*t+2*seed)+.005,h*t)))').replace("],.0125,'wood',4,12.)","],.0072,'wood',8,12.)"); assert ".0072,'wood'" in src
exec(src); leaf0=M.leaf
def leafH(s,p,*k,**q):   # no small leaves inside his left hand (grip at z .92 to 1.07, near the stem)
    if .88<p.z<1.10 and math.hypot(p.x,p.y)<.12: return
    leaf0(s,p,*k,**q)
M.leaf=leafH; h=tomato(1); M.leaf=leaf0; h.name='TomatoH'; f=fig(); f.name='FigB'; b=basil(); b.name='BasilB'; O+=[h,f,b]
for o in O:
    c=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); o.data.vertices.foreach_set('co',c*100); o.data.update()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=H+'fbx/%s.fbx'%o.name,use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',use_tspace=False,path_mode='STRIP')
print('PLANTS DONE')
