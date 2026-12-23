import bpy,json,numpy as np
bpy.ops.wm.open_mainfile(filepath='/path/to/CharacterDesign/garments/men2_c/unreal/zc/david.blend'); O=bpy.data.objects
G=lambda n:np.array([O[n].matrix_world@v.co for v in O[n].data.vertices])*100
B=G('Body'); H=G('FaceHead'); d=json.load(open('/tmp/star3/c0.json')); D=np.array(d['Body']); F=np.array(d['Face'])
print('Q body blend',B.min(0),B.max(0),'dump',D.min(0),D.max(0)); print('Q face',H.min(0),H.max(0),F.min(0),F.max(0))
from mathutils.kdtree import KDTree
k=KDTree(len(B)); [k.insert(p,i) for i,p in enumerate(B)]; k.balance()
for s in((1,-1,1),(1,1,1),(-1,1,1),(-1,-1,1)):
    q=D*np.array(s); e=[k.find(p)[2] for p in q[::50]]; print('Q flip',s,'mean cm %.3f max %.3f'%(np.mean(e),max(e)))
a=O['root']; b=d['bones']
for n in('upperarm_l','hand_l','thigh_l','foot_l','head'): print('Q bone',n,[round(x*100,2) for x in a.matrix_world@a.data.bones[n].head_local],b[n][:3])
for n in('David_Polo','David_Trousers'):
    V=G(n); print('Q',n)
    for z in range(5,165,10):
        s=V[(abs(V[:,2]-z)<1.5)&(abs(V[:,0])<30)]; t=B[(abs(B[:,2]-z)<1.5)&(abs(B[:,0])<26)]
        if len(s) and len(t): print('Q  z',z,'garment x %.1f..%.1f y %.1f..%.1f'%(s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()),'body x %.1f..%.1f y %.1f..%.1f'%(t[:,0].min(),t[:,0].max(),t[:,1].min(),t[:,1].max()))
