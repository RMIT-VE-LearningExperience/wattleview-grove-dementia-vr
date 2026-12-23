"""parting.py (Blender -b -P ... -- IN.abc FACE.verts.json OUT.abc|- [opts]) : makes the valley of the hair parting shallow. Without opts it prints the height of the hair above the skin near the parting."""
import bpy,sys,json,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.alembic_import(filepath=a[0],as_background_job=False)
ob=[o for o in bpy.data.objects if o.type in('CURVES','CURVE')][0]; cu=ob.data; assert ob.type=='CURVES',ob.type
P=np.empty(len(cu.points)*3,np.float32); cu.attributes['position'].data.foreach_get('vector',P); mw=np.array(ob.matrix_world); P=P.reshape(-1,3).astype(float)@mw[:3,:3].T+mw[:3,3]; C=np.array([c.points_length for c in cu.curves])
F=np.array(json.load(open(a[1])),float).reshape(-1,3)[:24049]; tri=np.array(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/face_tris.json')))[:,[0,2,1]]; bv=BVHTree.FromPolygons([tuple(x) for x in F],[tuple(int(i) for i in t) for t in tri]); top=F[:,2].max()
print('Q strands',len(C),'points',len(P),'bounds',P.min(0).round(1),P.max(0).round(1),'skull top',top.round(1),'matrix',mw[:3,:3].round(2).tolist())
def prof(P):
    for y in (9,8,7,6,4,2,0,-3):
        r=[]
        for x in np.arange(-7,4.1,.75):
            m=(np.abs(P[:,0]-x)<.3)&(np.abs(P[:,1]-y)<.5); h=bv.ray_cast(Vector((x,y,top+8)),Vector((0,0,-1)))[0]; r.append('%5.1f'%(np.quantile(P[m,2],.97)-top) if m.sum()>20 else '   . '); 
        print('Q y%5.1f'%y,' '.join(r))
print('Q x     ',' '.join('%5.1f'%x for x in np.arange(-7,4.1,.75))); prof(P)
rt=P[np.r_[0,np.cumsum(C)[:-1]]]
for y in (9,8,7,6,4,2,0,-3): m=np.abs(rt[:,1]-y)<.5; print('Q roots y',y,np.histogram(rt[m,0],np.arange(-7,4.1,.75))[0])
if len(a)>3: exec(open(a[3]).read()) if a[3].endswith('.py') else None
