import bpy,json,numpy as np
Z='/path/to/CharacterDesign/garments/men2_c/unreal/zc/'; bpy.ops.wm.open_mainfile(filepath=Z+'david.blend'); V=np.array([v.co for v in bpy.data.objects['David_Polo'].data.vertices])*100
j=json.load(open(Z+'throat_full_Polo.json'))['off']; i=[q[0] for q in j]; o=np.array([q[1:] for q in j]); c=np.array([0,1.5]); r=V[i][:,:2]-c; r/=np.linalg.norm(r,axis=1)[:,None]
w=np.linalg.norm(o,axis=1); print('Q z of points',V[i][:,2].min().round(),V[i][:,2].max().round(),'outward as is %.3f'%((o[:,:2]*r).sum(1).sum()/w.sum()),'outward with y mirrored %.3f'%((o[:,:2]*[1,-1]*r).sum(1).sum()/w.sum()))
