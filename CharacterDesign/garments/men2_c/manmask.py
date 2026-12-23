"""manmask.py: Blender -b --factory-startup -P manmask.py -- WHO.blend IN_body.png OUT_body.png OUT_face.png : final hide masks. Black = hidden, white = seen, grey = no skin there (clean.py fills it from the nearest skin).
Body: seen = triangles that IN_body leaves white (arms). Face mesh: seen = above the collar edge, per pixel; the margin depends on the angle (small where the collar lies on the skin, large where it stands off)."""
import bpy,sys,os,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; W=lambda o:np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); S=1024
top=[o for o in O if o.type=='MESH' and o.name.split('_')[-1] in('Polo','Shirt')][0]; C=W(top)
ed=np.array([e.vertices[:] for e in top.data.edges]); C=np.vstack([C]+[C[ed[:,0]]*(1-t)+C[ed[:,1]]*t for t in(.2,.4,.6,.8)])   # points along the edges: no gaps between angles
hi=C[C[:,2]>C[:,2].max()-.02]; ax=np.array([hi[:,0].mean(),hi[:,1].min()*.45+hi[:,1].max()*.55]); az=lambda p:np.degrees(np.arctan2(p[...,0]-ax[0],-(p[...,1]-ax[1])))
near=np.hypot(C[:,0]-ax[0],C[:,1]-ax[1])<.115; ca,cz=az(C[near]),C[near][:,2]; g=np.arange(-180,181,3.); zt=np.array([max([-9,*cz[np.abs((ca-a+180)%360-180)<2.2]]) for a in g]); r=np.r_[zt[-7:-1],zt,zt[1:7]]; r=np.array([np.median(r[i-2:i+3]) for i in range(2,len(r)-2)]); zt=np.convolve(r,[.2]*5,'same')[4:4+len(g)]
mg=lambda a:np.interp(abs(a),[0,30,50,100,130,180],[.032,.034,.042,.042,.045,.05] if top.name.endswith('Polo') else [.03,.03,.05,.05,.05,.05])*float(os.environ.get('MG','1'))   # MG .5: for sets that move, less skin below the collar edge
def tri(q): 
    lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); h=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],h[0]+1)+.5,np.arange(lo[1],h[1]+1)+.5); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9: return None
    w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; e=.08; return lo,h,w1,w2,(w1>-e)&(w2>-e)&(w1+w2<1+e)
def save(img,p): im=bpy.data.images.new('m',S,S); im.pixels=np.dstack([img,img,img,np.ones_like(img)]).ravel(); im.filepath_raw=os.path.abspath(p); im.file_format='PNG'; im.save()
im=bpy.data.images.load(os.path.abspath(A[1])); im.colorspace_settings.name='Non-Color'; M=np.array(im.pixels).reshape(im.size[1],im.size[0],4)[...,0]
for n,out in(('Body',A[2]),('FaceHead',A[3])):
    B=O[n]; me=B.data; P=W(B); me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in me.uv_layers[0].data])%1.0001*S; img=np.full((S,S),.5,np.float32); k=0
    for t in me.loop_triangles:
        if n!='Body' and 'Skin_Head_UI_LOD0' not in me.materials[t.material_index].name: continue
        q=uu[list(t.loops)]; r=tri(q)
        if r is None: continue
        lo,h,w1,w2,m=r; sub=img[lo[1]:h[1]+1,lo[0]:h[0]+1]
        if n=='Body':
            c=[q.mean(0)]+[q.mean(0)*.4+x*.6 for x in q]; f=np.mean([M[int(min(y,S-1)*M.shape[0]/S),int(min(x,S-1)*M.shape[1]/S)] for x,y in c])
            sub[m&(sub!=1)]=f>.5; k+=f>.5
        else:
            a,b,c=P[list(t.vertices)]; p=a+w1[...,None]*(b-a)+w2[...,None]*(c-a); an=az(p); see=p[...,2]>np.interp(an,g,zt)-mg(an); sub[m&~see&(sub!=1)]=0; sub[m&see]=1; k+=(m&see).any()
    print('Q',n,'seen triangles',k,'of',len(me.loop_triangles)); save(img,out)
