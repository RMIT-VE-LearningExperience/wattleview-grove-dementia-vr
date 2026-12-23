"""tuck_trousers.py: Blender -b --factory-startup -P tuck_trousers.py -- IN.blend OUT.blend [CM] [Z0] [Z1] [HEM]
Pull the covered top of Maria's trousers to the inside (CM at height Z1 and above, 0 at Z0), so that it stays below the cardigan when she stoops. The part below Z0 (visible) does not change."""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; cm=float(A[2]) if len(A)>2 else 2.5; z0=float(A[3]) if len(A)>3 else .825; z1=float(A[4]) if len(A)>4 else .885
bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); o=bpy.data.objects['Trousers']; n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_world); W=V@M[:3,:3].T+M[:3,3]
t=np.clip((W[:,2]-z0)/(z1-z0),0,1); t=t*t*(3-2*t); c=(W[W[:,2]>z1].min(0)+W[W[:,2]>z1].max(0))/2; d=(W-c)*[1,1,0]; r=np.linalg.norm(d,axis=1,keepdims=True); W=W-d/np.maximum(r,1e-6)*(np.minimum(cm/100,r[:,0]*.4)*t)[:,None]
# hem: the back half of each leg goes out by HEM cm near the floor, so that the heel of the slipper stays inside when the knees bend
hem=float(A[5]) if len(A)>5 else 1.5
for k in(-1,1):
    m=(W[:,0]*k>0)&(W[:,2]<.2); L=W[(W[:,0]*k>0)&(W[:,2]<.06)]; c=(L.min(0)+L.max(0))/2; d=(W[m]-c)*[1,1,0]; r=np.linalg.norm(d,axis=1,keepdims=True); d/=np.maximum(r,1e-6)
    a=np.clip((.2-W[m][:,2])/.12,0,1); a=a*a*(3-2*a); b=np.clip(d[:,1]*1.5+.5,0,1); W[m]+=d*(hem/100*a*b)[:,None]
V=(W-M[:3,3])@np.linalg.inv(M[:3,:3]).T; o.data.vertices.foreach_set('co',V.ravel()); o.data.update(); print('TUCK',int((t>0).sum()),'points'); bpy.ops.wm.save_as_mainfile(filepath=A[1])
