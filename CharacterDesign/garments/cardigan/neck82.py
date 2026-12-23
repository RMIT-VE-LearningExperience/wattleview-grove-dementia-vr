"""neck82.py -- IN.blend OUT.blend MASKDIR_IN MASKDIR_OUT : after post82: the top edge of the blouse stands 4.5 mm off the chest, and the chest skin of the face and body meshes is hidden up to 18 mm below that edge"""
import bpy,sys,numpy as np; from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
b=O['Maria_Blouse']; M=b.matrix_world; I=M.inverted(); P=np.array([(M@v.co)[:] for v in b.data.vertices]); fr=P[:,1]<9
xs=np.linspace(-.12,.12,25); print('Q blouse',P.min(0).round(3),P.max(0).round(3)); top=np.array([P[fr&(abs(P[:,0]-x)<.008)][:,2].max() if (fr&(abs(P[:,0]-x)<.008)).any() else np.nan for x in xs]); g=~np.isnan(top); top=np.interp(xs,xs[g],top[g]); print('Q top',top.round(3))
s=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); T=np.interp(P[:,0],xs,top); w=fr*s((.10-abs(P[:,0]))/.04)*s((P[:,2]-T+.07)/.05)*(T-P[:,2]<.07)
for v,p,k in zip(b.data.vertices,P,w):
    if k>0: v.co=I@Vector(p+np.array([0,-.0045,0])*k)
print('Q moved',(w>0).sum()); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
for MESH,SRC,DST in(('FaceHead',A[2]+'/face.png',A[3]+'/face.png'),('Body',A[2]+'/body.png',A[3]+'/body.png')):
    B=O[MESH]; me=B.data; V=np.array([(B.matrix_world@v.co)[:] for v in me.vertices]); im=bpy.data.images.load(SRC); S=im.size[0]; px=np.array(im.pixels[:]).reshape(S,S,4); n0=(px[:,:,0]<.5).sum()
    uv=np.array([u.uv[:] for u in me.uv_layers[0].data]); me.calc_loop_triangles()
    for t in me.loop_triangles:
        if MESH!='Body' and 'Skin_Head_UI_LOD0' not in me.materials[t.material_index].name: continue
        v=V[list(t.vertices)]
        if abs(v[:,0]).max()>.16 or v[:,1].mean()>-.0 or v[:,2].min()>top.max(): continue
        q=(uv[list(t.loops)]%1.0001)*S; lo=np.floor(q.min(0)).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,e,c=q; d=(e[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(e[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((e[0]-a[0])*(Y-a[1])-(X-a[0])*(e[1]-a[1]))/d; W=np.stack([1-w1-w2,w1,w2],-1)@v
        m=(w1>-.05)&(w2>-.05)&(w1+w2<1.05)&(W[...,2]<np.interp(W[...,0],xs,top)-.018); px[lo[1]:hi[1]+1,lo[0]:hi[0]+1,:3][m]=0
    print('Q mask px',n0,(px[:,:,0]<.5).sum()); im.pixels=px.ravel(); im.filepath_raw=DST; im.file_format='PNG'; im.save()
