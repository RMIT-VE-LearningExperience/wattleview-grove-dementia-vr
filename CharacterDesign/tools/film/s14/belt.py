import bpy,numpy as np
from mathutils.bvhtree import BVHTree
def g(n): 
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); return o,(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*100
o,v=g('David_Trousers'); ms=[m.name for m in o.data.materials]; P={}
for p in o.data.polygons: P.setdefault(ms[p.material_index],set()).update(p.vertices)
b=v[list(P['M_belt'])]; t=v[list(P['M_trousers'])]; print('BELT z %.1f..%.1f half width %.1f front %.1f back %.1f'%(b[:,2].min(),b[:,2].max(),abs(b[:,0]).max(),b[:,1].min(),b[:,1].max()))
bo,bv=g('Body'); T=BVHTree.FromPolygons([tuple(x) for x in bv],[tuple(p.vertices) for p in bo.data.polygons]); po,pv=g('David_Polo')
zm=(b[:,2].min()+b[:,2].max())/2; mid=b[abs(b[:,2]-zm)<1.2]; d=np.array([T.find_nearest(tuple(x))[3] for x in mid[::3]]); print('BELT outside surface to skin cm: median %.1f, 90%% %.1f, max %.1f'%(np.median(d),np.percentile(d,90),d.max()))
z0=b[:,2].min()
def sect(a,z,t_=.7): m=abs(a[:,2]-z)<t_; return 'half width %.1f front %.1f back %.1f'%(abs(a[m,0]).max(),a[m,1].min(),a[m,1].max()) if m.any() else '-'
for z in(z0-6,z0-3,z0-1.2): print('BELOW trousers',round(z),sect(t,z))
for z in(b[:,2].max()+1,b[:,2].max()+3): print('ABOVE polo',round(z),sect(pv,z))
