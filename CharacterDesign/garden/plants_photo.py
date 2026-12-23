"""plants_photo.py (Blender): plants of the photograph only: tomato plants without the thick stake (TomatoP_1..4), single tomatoes with calyx and stem (FruitR, FruitO, FruitG) -> fbx/."""
H0='/path/to/CharacterDesign/garden/'; S=open(H0+'plants.py').read().split('O=[tomato(1)')[0].replace("H=__file__.rsplit('/',1)[0]+'/'","H='%s'"%H0)
S='\n'.join(l for l in S.split('\n') if "'wood',4,12.)" not in l); exec(S)
def fruit(n,m,seed):
    s=M(seed); r=s.r; R=.036; sphere(s,V((0,0,-R)),R,m,.80,6); top=V((0,0,-R*.42)); P=[top+V((.004*math.sin(3*t),.003*t,.045*t)) for t in np.linspace(0,1,8)]; s.tube(P,.0017,'stem',6)
    for e in range(6): b=e*1.047+r.uniform(-.2,.2); s.leaf(top+V((0,0,.001)),V((math.cos(b),math.sin(b),.45)),V((0,0,1)),R*r.uniform(1.0,1.25),R*.17,lambda t:math.sin(math.pi*min(1,t*.9+.1))**.7,'stem',droop=1.3,n=8)
    s.v=[x*100 for x in s.v]; return s.obj(n)   # 100 x: Unreal drops faces that are too small
import os
O=([] if os.environ.get('ONLY') else [tomato(1),tomato(2,1.5,.6),tomato(3,1.25,.35),tomato(4,1.4,.7)])+[fruit('FruitR','red',1),fruit('FruitO','orange',2),fruit('FruitG','green',3)]
for i in range(len(O)-3): O[i].name='TomatoP_%d'%(i+1)
for o in O:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=H+'fbx/%s.fbx'%o.name,use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',use_tspace=False,path_mode='STRIP')
