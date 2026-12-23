"""covmask.py: Blender -b --factory-startup -P covmask.py -- WHO.blend IN_face.png OUT_face.png : also hides the face mesh (neck, upper chest) where the shirt covers it. manmask.py leaves all skin at the angles of the open collar; it comes through the shirt when the head turns.
A ring of rays around each texel shows how deep it is under the shirt."""
import bpy,sys,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=1024; R=float(os.environ.get('EDGE','.008'))
tops=[o for o in O if o.type=='MESH' and o.name.split('_')[-1] in os.environ.get('TOP','Polo,Shirt').split(',')]; W=lambda o:np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); C=np.zeros((0,3)); TT=[]   # TOP=Cardigan,Blouse for Maria
for o in tops: o.data.calc_loop_triangles(); TT+=[tuple(i+len(C) for i in t.vertices) for t in o.data.loop_triangles]; C=np.vstack([C,W(o)])
T=BVHTree.FromPolygons([Vector(v) for v in C],TT)
B=O['FaceHead']; me=B.data; P=W(B); me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in me.uv_layers[0].data])%1.0001*S; ztop=C[:,2].max()
im=bpy.data.images.load(os.path.abspath(A[1])); im.colorspace_settings.name='Non-Color'; img=np.array(im.pixels).reshape(im.size[1],im.size[0],4)[...,0].copy(); assert img.shape==(S,S); hid=np.zeros((S,S),bool); seen=np.zeros((S,S),bool); dep=np.full((S,S),9.)
vn=np.array([(B.matrix_world.to_3x3()@v.normal).normalized()[:] for v in me.vertices])
RR=[.002,.005,.009,.014,.020,.028,.036,.045]
def cov(p,n):
    """how deep the point is under the shirt (m): the largest ring around it that the shirt covers"""
    if T.ray_cast(p-n*.012,n,.072)[0] is None: return 0.
    a=n.cross(Vector((0,0,1))).normalized(); b=n.cross(a); o=0.
    for r in RR:
        for k in range(6):
            if T.ray_cast(p+a*r*float(np.cos(k*np.pi/3))+b*r*float(np.sin(k*np.pi/3))-n*.012,n,.072)[0] is None: return o
        o=r
    return o
for t in me.loop_triangles:
    if 'Skin_Head_UI_LOD0' not in me.materials[t.material_index].name: continue
    v=list(t.vertices)
    if P[v][:,2].min()>ztop: continue
    q=uu[list(t.loops)]; lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); h=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],h[0]+1)+.5,np.arange(lo[1],h[1]+1)+.5); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9: continue
    w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.08)&(w2>-.08)&(w1+w2<1.08)
    for j,i in zip(*np.where(m)):
        w=(1-w1[j,i]-w2[j,i],w1[j,i],w2[j,i]); p=Vector(sum(k*P[x] for k,x in zip(w,v))); n=Vector(sum(k*vn[x] for k,x in zip(w,v))).normalized(); q_=(lo[1]+j,lo[0]+i); hid[q_]=True; dep[q_]=min(dep[q_],cov(p,n))
# FRONT: smallest value at the front of the neck opening (less shrink, no dark gap). V1: value at 2 mm
# grey = the material pulls the skin inward (HideMaskMaxShrinkDistance, shrink= in wear.skin), black = hidden. So the open collar has no hole and the skin does not come through the cloth.
z=hid&(dep>=.002)
for x in range(S):   # only the area that starts at the lower edge
    y=np.where(hid[:,x]&~z[:,x])[0]
    if len(y): z[y[0]:,x]=False
# at the shoulders the rays miss the cloth in places: hide there from the first 20 mm
ux=abs((np.arange(S)+.5)/S-.5)[None,:]; val=np.where((dep>=.0449)|((ux>.1)&(ux<.47)&(np.arange(S)[:,None]<np.array([max(np.where(hid[:,x]&(dep[:,x]>=.0449))[0],default=0) for x in range(S)])[None,:]))|((ux>.24)&(ux<.38)&(dep>=.0199)),0.,np.interp(dep,[float(q) for q in os.environ.get('DC','0,.002,.009').split(',')],[1.,float(os.environ.get('V1','.72')),.18])); FR=float(os.environ.get('FRONT','0')); val=np.where((ux<.17)&(dep<.045),np.maximum(val,FR),val); 
SM=float(os.environ.get('SM','0'))   # SM: smooth the grey ramp (texels), so the skin edge in the collar is not ragged; DC: depths (m) where the value is 1, V1, .18
if SM:
    k=np.exp(-.5*(np.arange(-int(3*SM),int(3*SM)+1)/SM)**2); k/=k.sum(); g=lambda a:np.apply_along_axis(np.convolve,1,np.apply_along_axis(np.convolve,0,a,k,'same'),k,'same')
    va=np.where(hid&~z,1.,val); wt=g(hid.astype(float)); sm=np.where(hid,g(np.where(hid,va,0))/np.maximum(wt,1e-6),1.); val=np.where(val<=0,0.,sm); z=hid
new=z&(img>.5); img[hid&~z]=1; img[z]=val[z]
# texels outside the skin at the lower edge: take the value of the skin above, so no light line comes from the smooth lookup
sk=hid|seen
for x in range(S):
    y=np.where(sk[:,x])[0]
    if len(y): img[:y[0],x]=img[y[0]+1,x]
print('Q covmask new hidden texels',int(new.sum())); o=bpy.data.images.new('m',S,S); o.pixels=np.dstack([img,img,img,np.ones_like(img)]).ravel(); o.filepath_raw=os.path.abspath(A[2]); o.file_format='PNG'; o.save()
