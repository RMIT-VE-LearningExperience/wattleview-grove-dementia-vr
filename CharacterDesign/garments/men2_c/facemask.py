"""facemask.py: Blender -b --factory-startup -P facemask.py -- WHO.blend face.png [margin=.014] : hides all skin of the FACE mesh that is below the edge of the collar, at each angle around the neck. (hidemask.py leaves holes at the shoulders.)"""
import bpy,sys,os,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; mg=float(A[2]) if len(A)>2 else .014; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; W=lambda o:np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
top=[o for o in O if o.type=='MESH' and o.name.split('_')[-1] in('Polo','Shirt')][0]; C=W(top); B=O['FaceHead']; P=W(B); me=B.data
hi=C[C[:,2]>C[:,2].max()-.02]; ax=np.array([hi[:,0].mean(),hi[:,1].min()*.45+hi[:,1].max()*.55]); az=lambda p:np.degrees(np.arctan2(p[:,0]-ax[0],-(p[:,1]-ax[1])))   # 0 = front
near=np.hypot(C[:,0]-ax[0],C[:,1]-ax[1])<.115; ca,cz=az(C[near]),C[near][:,2]; g=np.arange(-180,181,4.); zt=np.array([max([-9,*cz[np.abs((ca-a+180)%360-180)<4]]) for a in g]); print('Q',top.name,'axis',ax.round(3),'edge z by angle',dict(zip(g[::5].astype(int).tolist(),zt[::5].round(3).tolist())))
hid=P[:,2]<np.interp(az(P),g,zt)-mg; S=1024; img=np.ones((S,S),np.float32); me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in me.uv_layers[0].data]); print('Q hidden',hid.sum())
for t in me.loop_triangles:
    if not hid[list(t.vertices)].all() or 'Skin_Head_UI_LOD0' not in me.materials[t.material_index].name: continue
    q=(uu[list(t.loops)]%1.0001)*S; lo=np.floor(q.min(0)).astype(int).clip(0,S-1); h2=np.ceil(q.max(0)).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],h2[0]+1)+.5,np.arange(lo[1],h2[1]+1)+.5); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9: continue
    w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.05)&(w2>-.05)&(w1+w2<1.05); img[lo[1]:h2[1]+1,lo[0]:h2[0]+1][m]=0
im=bpy.data.images.new('m',S,S); im.pixels=np.dstack([img,img,img,np.ones_like(img)]).ravel(); im.filepath_raw=os.path.abspath(A[1]); im.file_format='PNG'; im.save()
