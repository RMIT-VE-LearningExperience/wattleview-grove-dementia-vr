import bpy,numpy as np
O=[o for o in bpy.data.objects if o.type=='MESH']; V={}
for o in O:
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; V[o.name]=v; print('OBJ',o.name,len(v),v.min(0).round(1),v.max(0).round(1),[m.name for m in o.data.materials if m][:6])
def half(v,z,side=1,t=.8,ymax=None,xmin=0): 
    m=(abs(v[:,2]-z)<t)&(v[:,0]*side>xmin); return (v[m,0].max(),v[m,0].min(),v[m,1].min(),v[m,1].max()) if m.any() else None
for n,v in V.items():
    k=100 if v[:,2].max()<5 else 1; v=v*k; print('##',n); print('  ',[(z,[round(float(x),1) for x in half(v,z)[:2]]) for z in range(12,110,6) if half(v,z)])
