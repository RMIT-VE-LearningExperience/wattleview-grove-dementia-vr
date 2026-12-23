"""neckfix.py: Blender -b --factory-startup -P neckfix.py -- WHO.blend OUT.blend : men2. The clothes were simulated on the real skin in the real pose, so no point moves here. Only the trouser hem gets the weight of the foot bone."""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
# hem: it lies on the shoe, so it follows the foot bone and not the shin (else the shoe comes through the hem when the ankle turns)
t=[o for o in O if o.type=='MESH' and o.name.endswith('Trousers')][0]; P=np.array([(t.matrix_world@v.co)[:] for v in t.data.vertices]); zl=P[:,2].min(); f=np.clip((zl+.17-P[:,2])/.11,0,1); f=f*f*(3-2*f); nf=0
G={sd:(t.vertex_groups.get('foot_'+sd) or t.vertex_groups.new(name='foot_'+sd)) for sd in 'lr'}; sl=1 if [o for o in O if o.type=='ARMATURE'][0].data.bones['foot_l'].head_local.x>0 else -1
for i,v in enumerate(t.data.vertices):
    if f[i]<=0: continue
    g=G['l' if P[i,0]*sl>0 else 'r']; own=0
    for e in v.groups:
        if e.group==g.index: own=e.weight
        e.weight*=1-f[i]
    g.add([i],own*(1-f[i])+f[i],'REPLACE'); nf+=1
print('Q hem points on the foot bone',nf)
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
