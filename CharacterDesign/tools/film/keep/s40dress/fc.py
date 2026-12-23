import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
G='/path/to/CharacterDesign/'
bpy.ops.wm.open_mainfile(filepath=G+'garments/cardigan/s40.blend',load_ui=False); O=bpy.data.objects
fb=O['FitBody']; T=BVHTree.FromPolygons([v.co for v in fb.data.vertices],[tuple(p.vertices) for p in fb.data.polygons])
bo=O['Body']; TB=BVHTree.FromPolygons([v.co for v in bo.data.vertices],[tuple(p.vertices) for p in bo.data.polygons])
j=json.load(open(G+'_tools/F6.json')); J=np.array(j['Face'])*[.01,-.01,.01]
fh=O['FaceHead'].data; I=[i for i in {v for p in fh.polygons if p.material_index==0 for v in p.vertices}]; H=np.array([fh.vertices[i].co[:] for i in I])
def st(n,P,T):
    m=(P[:,2]<1.36)&(abs(P[:,0])>.06); d=[]
    for p in P[m]:
        l,nn,i,_=T.find_nearest(Vector(p)); d.append((Vector(p)-l).dot(nn)*1000)
    print('Q',n,m.sum(),np.percentile(d,[0,5,25,50,75,95,100]).round(2))
st('FaceHead vs FitBody',H,T); st('F6 face vs FitBody',J,T); st('FaceHead vs Body',H,TB); st('F6 face vs Body',J,TB)
B=np.array(j['Body'])*[.01,-.01,.01]; st('F6 body vs Body',B,TB)
print('Q z range',H[:,2].min(),J[:,2].min(),J.shape,len(fh.vertices))
