import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); me=bpy.data.objects['David_Trousers'].data; V=np.array([v.co for v in me.vertices])*100
    m=(V[:,0]>0)&(V[:,2]<16); c=V[m][:,:2]; c=(c.max(0)+c.min(0))/2; t=np.degrees(np.arctan2(V[:,1]-c[1],V[:,0]-c[0])); print(f[-20:],'centre',c.round(1))
    print('hem z by angle (-90=front, 0=outside)',[(a,round(float(V[m&(abs(t-a)<10)][:,2].min()),1)) for a in range(-170,180,20)])
    r=np.linalg.norm(V[:,:2]-c,axis=1); print('radius near hem',[(a,round(float(np.ptp(r[m&(abs(t-a)<10)&(V[:,2]<13)])),1)) for a in range(-170,180,20)])
