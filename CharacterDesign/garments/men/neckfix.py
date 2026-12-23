"""neckfix.py: Blender -b --factory-startup -P neckfix.py -- WHO.blend OUT.blend [gap=.005] : near the neck, the polo or shirt stands at least GAP off the skin of the face mesh (smooth), so that no skin comes through and the mask can start lower."""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; gap=float(A[2]) if len(A)>2 else .005; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
top=[o for o in O if o.type=='MESH' and o.name.split('_')[-1] in('Polo','Shirt')][0]; H=O['FaceHead']; 
fj=A[0][:-6]+'_face.json'   # facedump.py: the real face from Unreal takes the place of the face in the file
import os,json
if os.path.exists(fj):
    d=json.load(open(fj)); sk=[m for m in H.data.materials if 'Skin_Head_UI_LOD0' in m.name][0]; I=[i for i,m in enumerate(d['M']) if m==0]; me=bpy.data.meshes.new('FaceReal')
    me.from_pydata([(v[0]/100,-v[1]/100,v[2]/100) for v in d['V']],[],[d['T'][i] for i in I]); l=me.uv_layers.new(name='UVMap').data
    k=0
    for i in I:
        for c in(0,1,2): l[k].uv=(d['U'][i][c][0],1-d['U'][i][c][1]); k+=1
    me.materials.append(sk); me.update(); H.data=me; H.vertex_groups.clear(); H.modifiers.clear(); H.parent=None; H.matrix_world.identity(); bpy.context.view_layer.update(); print('Q real face',len(I))
Mh=H.matrix_world; hv=[Mh@v.co for v in H.data.vertices]; hf=[tuple(p.vertices) for p in H.data.polygons if 'Skin_Head_UI_LOD0' in H.data.materials[p.material_index].name]
T=BVHTree.FromPolygons(hv,hf); rb=[i for i,m in enumerate(top.data.materials) if 'rib' in m.name.lower() or 'collar' in m.name.lower()]; rib={v for p in top.data.polygons if p.material_index in rb for v in p.vertices}; print('Q mats',[m.name for m in top.data.materials],len(rib)); M=top.matrix_world; I=M.inverted(); me=top.data; V=np.array([(M@v.co)[:] for v in me.vertices]); zt=V[:,2].max(); hi=V[V[:,2]>zt-.02]; yc=(hi[:,1].min()+hi[:,1].max())/2; D=np.zeros_like(V); n0=0
for i,p in enumerate(V):
    if p[2]<zt-.17: continue
    c,n,_,d=T.find_nearest(Vector(p),.014 if rib else .032)
    if c is None: continue
    s=(Vector(p)-c).dot(n); gp=gap+(.011 if i in rib else .002 if rib else .006)*min(1,max(0,(p[1]-yc)/.03))   # 5 mm more at the back
    if d>.002 and abs(s)<.8*d: continue   # nearest point is the open edge of the skin mesh
    if s<gp: D[i]=np.array(n)*(gp-s); n0+=1
ed=np.array([e.vertices[:] for e in me.edges]); L=np.linalg.norm(D,axis=1); X=D.copy()
for _ in range(14):   # neighbours follow; a point never moves less than it must
    s=np.zeros_like(X); k=np.zeros(len(X)); np.add.at(s,ed[:,0],X[ed[:,1]]); np.add.at(s,ed[:,1],X[ed[:,0]]); np.add.at(k,ed.ravel(),1); a=s/np.maximum(k,1)[:,None]; X=.5*X+.5*a; l=np.linalg.norm(X,axis=1); w=l<L; X[w]=D[w]
if not rib:   # collar and shirt of one cloth: all layers at one place move together (largest need within 14 mm, then a mean over 16 mm), so that no layer passes another
    w=np.where(V[:,2]>zt-.2)[0]; P=V[w]; Dw=D[w]; Lw=L[w]; big=np.zeros_like(P); out=np.zeros_like(P); q=np.linalg.norm(P[:,None]-P[None],axis=2) if len(w)<9000 else None
    r=np.where(q<.014,Lw[None],0); big=Dw[r.argmax(1)]; g=np.exp(-(q/.010)**2)*(q<.03); fd=np.clip((P[:,2]-(zt-.19))/.09,0,1); X[w]=(g@big/g.sum(1)[:,None])*(fd*fd*(3-2*fd))[:,None]; print('Q field',len(w))
# loose parts on the cloth (buttons, stitches) move with the cloth under them
for i,v in enumerate(me.vertices): v.co=I@Vector(V[i]+X[i])
print('Q',top.name,'too near',n0,'moved',(np.linalg.norm(X,axis=1)>1e-5).sum(),'max mm',(np.linalg.norm(X,axis=1).max()*1000).round(1))
# polo sleeves: 8 mm off the arm (skin came through beside the cuff)
if rib:
    B=O['Body']; TB=BVHTree.FromPolygons([B.matrix_world@v.co for v in B.data.vertices],[tuple(q.vertices) for q in B.data.polygons]); M=top.matrix_world; I=M.inverted(); P=np.array([(M@v.co)[:] for v in me.vertices]); D3=np.zeros_like(P); nn=0
    for i in np.where(abs(P[:,0])>.20)[0]:
        c,n,_,d=TB.find_nearest(Vector(P[i]),.03)
        if c is None: continue
        s_=(Vector(P[i])-c).dot(n)
        if s_<.008 and (d<.002 or abs(s_)>.7*d): D3[i]=np.array(n)*(.008-s_); nn+=1
    a=D3.copy(); l0=np.linalg.norm(D3,axis=1)
    for _ in range(12):
        s_=np.zeros_like(a); k=np.zeros(len(a)); np.add.at(s_,ed[:,0],a[ed[:,1]]); np.add.at(s_,ed[:,1],a[ed[:,0]]); np.add.at(k,ed.ravel(),1); a=.5*a+.5*s_/np.maximum(k,1)[:,None]; w=np.linalg.norm(a,axis=1)<l0; a[w]=D3[w]
    for i,v in enumerate(me.vertices): v.co=I@Vector(P[i]+a[i])
    print('Q sleeve',nn,'max mm',(l0.max()*1000).round(1))
# trousers: the side seam stood 3 cm off the thigh (a bulge in the outline). The outside follows a straight line from the hip to the knee.
t=[o for o in O if o.type=='MESH' and o.name.endswith('Trousers')][0]; M=t.matrix_world; I=M.inverted(); P=np.array([(M@v.co)[:] for v in t.data.vertices]); zz=np.arange(.36,.90,.01)
for sg in(1,-1):
    leg=(P[:,0]*sg>0); xs=P[:,0]*sg; mx=np.array([xs[leg&(abs(P[:,2]-z)<.012)].max() for z in zz]); mn=np.array([xs[leg&(abs(P[:,2]-z)<.012)].min() for z in zz]); a,b=np.interp([.42,.82],zz,mx)
    lim=np.minimum(mx,a+(b-a)*np.clip((zz-.42)/.40,0,1)+.002); cx=np.convolve(np.pad((mx+mn)/2,5,mode='edge'),np.ones(11)/11,'valid'); r=np.convolve(np.pad((lim-cx)/(mx-cx),3,mode='edge'),np.ones(7)/7,'valid')
    w=leg&(P[:,2]>.37)&(P[:,2]<.89); c=np.interp(P[w,2],zz,cx); d=xs[w]-c; rr=np.interp(P[w,2],zz,r); P[w,0]=sg*(c+np.where(d>0,d*rr,d)); print('Q leg',sg,'smallest ratio',r.min().round(3))
for i,v in enumerate(t.data.vertices): v.co=I@Vector(P[i])
# hem: it lies on the shoe, so it follows the foot bone and not the shin (else the shoe comes through the hem when the ankle turns)
t=[o for o in O if o.type=='MESH' and o.name.endswith('Trousers')][0]; P=np.array([(t.matrix_world@v.co)[:] for v in t.data.vertices]); zl=P[:,2].min(); f=np.clip((zl+.17-P[:,2])/.11,0,1); f=f*f*(3-2*f); nf=0
sh=[o for o in O if o.type=='MESH' and o.name.endswith('Shoes')][0]; TS=BVHTree.FromPolygons([sh.matrix_world@v.co for v in sh.data.vertices],[tuple(q.vertices) for q in sh.data.polygons]); SV=np.array([(sh.matrix_world@v.co)[:] for v in sh.data.vertices]); te=np.array([e.vertices[:] for e in t.data.edges]); hm=P[:,2]<zl+.17; P0=P.copy()
for rnd in range(4 if t.name.startswith('Enzo') else 0):   # David's hem is already good at rest; each hem point goes out (outwards and up) until it lies 6 mm above the outer face of the shoe; the neighbours follow
    D2=np.zeros_like(P); need=0
    for sg in(1,-1):
        L_=hm&(P[:,0]*sg>0); up=P[L_&(P[:,2]>zl+.10)]; ax=up[:,:2].mean(0)
        for i in np.where(L_)[0]:
            q=Vector(P[i]); d=Vector((q.x-ax[0],q.y-ax[1],0)); d.normalize(); d.z=.8 if q.y<ax[1] else .15; d.normalize(); h=TS.ray_cast(q+d*.09,-d,.0965)
            if h[0] is not None: D2[i]=np.array(d*(.0965-h[3])); need+=1
    a=D2.copy(); l0=np.linalg.norm(D2,axis=1)
    for _ in range(10):
        s_=np.zeros_like(a); k=np.zeros(len(a)); np.add.at(s_,te[:,0],a[te[:,1]]); np.add.at(s_,te[:,1],a[te[:,0]]); np.add.at(k,te.ravel(),1); a=.5*a+.5*s_/np.maximum(k,1)[:,None]; w=np.linalg.norm(a,axis=1)<l0; a[w]=D2[w]
    P+=a; print('Q hem round',rnd,'points',need,'max mm',(l0.max()*1000).round(1))
I=t.matrix_world.inverted()
for i,v in enumerate(t.data.vertices): v.co=I@Vector(P[i])
G={sd:(t.vertex_groups.get('foot_'+sd) or t.vertex_groups.new(name='foot_'+sd)) for sd in 'lr'}; sl=1 if [o for o in O if o.type=='ARMATURE'][0].data.bones['foot_l'].head_local.x>0 else -1
for i,v in enumerate(t.data.vertices):
    if f[i]<=0: continue
    g=G['l' if P[i,0]*sl>0 else 'r']; own=0
    for e in v.groups:
        if e.group==g.index: own=e.weight
        e.weight*=1-f[i]
    g.add([i],own*(1-f[i])+f[i],'REPLACE'); nf+=1
print('Q hem points on the foot bone',nf)
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
