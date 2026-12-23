import bpy,sys,json,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False)
for o in bpy.data.objects:
    if o.type=='MESH': 
        V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); print('Q',o.name,len(V),'groups',len(o.vertex_groups),'maxinf',max([len(v.groups) for v in o.data.vertices] or [0]),'keys',bool(o.data.shape_keys),'z',V[:,2].min().round(3),V[:,2].max().round(3),[m.name for m in o.data.materials if m],[m.type for m in o.modifiers])
    else: print('Q',o.type,o.name)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; r=json.load(open('/tmp/star3/Maria82_R1.ref.json')); n=json.load(open('/tmp/star3/maria_now.json'))['now']; d=[]
for b in arm.data.bones:
    h=(arm.matrix_world@b.head_local); 
    if b.name in r['X']: x=r['X'][b.name]; d.append((((h.x*100-x[0])**2+(-h.y*100-x[1])**2+(h.z*100-x[2])**2)**.5,b.name))
    else: print('Q missing',b.name)
d.sort(); print('Q joint difference cm max',d[-4:],'n',len(d)); print('Q now',n['ball_l'][:3],n['head'][:3],r['X']['head'])
