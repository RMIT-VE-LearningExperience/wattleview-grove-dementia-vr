"""Blender -b -P fly.py -- IN.blend OUT.blend : trouser front of the men: natural fullness (BUMP cm), soft folds from the crotch, and a sewn fly (flap, J stitch, bar tack). Works on *_Trousers, metres, front = -y, his left = +x"""
import bpy,sys,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; E=lambda k,d:float(os.environ.get(k,d))
o=[x for x in O if x.type=='MESH' and x.name.endswith('_Trousers')][0]; me=o.data; V=np.array([v.co[:] for v in me.vertices])*100; mt=np.array([p.material_index for p in me.polygons]); nm=[m.name for m in me.materials]
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); cl=np.unique([v for p in me.polygons if nm[p.material_index]=='M_trousers' for v in p.vertices]); C=V[cl]; belt=np.unique([v for p in me.polygons if nm[p.material_index]=='M_belt' for v in p.vertices]); zb=V[belt][(V[belt][:,1]<-10)&(abs(V[belt][:,0])<6)][:,2].min()
fy=lambda x,z:C[(abs(C[:,0]-x)<1.2)&(abs(C[:,2]-z)<1.3)&(C[:,1]<3)][:,1].min(); mid=C[(abs(C[:,0])<.7)&(C[:,2]<zb)]; zc=[z for z in np.arange(mid[:,2].min()+1.5,zb,.5) if fy(0,z)<-9.][0]-1.5; print('Q belt bottom %.1f crotch %.1f'%(zb,zc))
zz=np.arange(zc+2,zb,1.); y0=np.array([fy(0,z) for z in zz]); top=fy(0,zb-1.5)
# wanted front line at the middle: down from the belt, fullest FZ of the way down, then back to the crotch
h=(zz-zc)/(zb-zc); full=top-E('BUMP',.6); w=np.where(h>.36,full+(top-full)*sm((h-.36)/.64),y0[0]+(full-y0[0])*np.sqrt(np.clip(1-((.36-h)/.36)**2,0,1))); d=np.minimum(w-y0,0); d=np.convolve(np.pad(d,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'); print('Q forward at the middle',[(int(z),round(float(-q),1)) for z,q in zip(zz,d)][::3])
hh=np.clip((V[:,2]-zc)/(zb-zc),0,1); wx=E('WX',5.)+3.2*hh; x=V[:,0]-E('SIDE',.5)*(1-hh); fr=np.clip((-V[:,1]-2)/5,0,1); D=np.interp(V[:,2],np.r_[zc-1,zz,zb],np.r_[0,d,0])*np.exp(-(abs(x)/wx)**2.4)*fr
ax=abs(V[:,0]); fold=lambda a,b,s,am:am*np.exp(-((V[:,2]-(zc+a+b*ax))/s)**2)*sm((ax-2.2)/2.5)*sm((11-ax)/4)
D-=(fold(3.0,.62,.75,E('WH',.28))+fold(6.2,.42,.8,E('WH',.28)*.55)-fold(4.7,.55,.8,E('WH',.28)*.6))*fr*(V[:,2]<zb-2); V[:,1]+=D
me.vertices.foreach_set('co',(V/100).astype(np.float32).ravel()); me.update()
# sewn fly on the shaped cloth
F=[p for p in me.polygons if nm[p.material_index]=='M_trousers']; tri=[]; src=[]
for p in F:
    l=list(p.loop_indices); v=list(p.vertices)
    for k in range(1,len(v)-1): tri.append((v[0],v[k],v[k+1])); src.append((l[0],l[k],l[k+1]))
bv=BVHTree.FromPolygons([Vector(p) for p in V],tri); uv=me.uv_layers[0].data; gn=[g.name for g in o.vertex_groups]; WG=[{gn[g.group]:g.weight for g in v.groups} for v in me.vertices]
def smoothn():
    N=np.zeros_like(V)
    for a,b,c in tri: n=np.cross(V[b]-V[a],V[c]-V[a]); N[a]+=n; N[b]+=n; N[c]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
N=smoothn()
def hit(x,z):
    r=bv.ray_cast(Vector((x,-40,z)),Vector((0,1,0)))
    if r[0] is None: return None
    t=tri[r[2]]; a,b,c=(V[i] for i in t); p=np.array(r[0]); M=np.stack([a,b,c],1); q=np.linalg.lstsq(np.r_[M,[[1,1,1]]*1],np.r_[p,1],rcond=None)[0]; q=np.clip(q,0,1); q/=q.sum(); n=q@N[list(t)]; n/=np.linalg.norm(n)
    if n[1]>0: n=-n
    u=q@np.array([uv[i].uv[:] for i in src[r[2]]]); g={}
    for i,s in zip(t,q):
        for k,wv in WG[i].items(): g[k]=g.get(k,0)+s*wv
    return p,n,u,g
W=E('FLYW',3.3); zt=zb+.8; zj=zc+E('FLYB',4.2); R=W; PV=[];PF=[];PM=[];PU=[];PG=[]
def edge(z):  # x of the J stitch at height z
    return W if z>zj+R else W*np.sqrt(max(1-((zj+R-z)/R)**2,0))
def add(r,off): PV.append(r[0]+r[1]*off); PU.append(r[2]); PG.append(r[3]); return len(PV)-1
rows=np.r_[np.arange(zt,zj+R,-.3),zj+R-R*np.sin(np.linspace(0,np.pi/2*.97,20))]; cols=np.r_[-.02,0,.12,.25,.5,.8,1.2,1.6,2.,2.3]; prev=None
for z in rows:
    e=edge(z)+.32; c=np.r_[cols[cols<e-.75],e-.55,e-.42,e-.32,e-.22,e-.1,e] if e>1 else np.linspace(-.02,e,len(cols)+6); c=np.interp(np.linspace(0,1,16),np.linspace(0,1,len(c)),c); row=[]
    for j,xx in enumerate(c):
        q=hit(xx,z)
        if q is None: row=None; break
        s=e-xx; t=(.20 if j else -.05)*np.clip(s/.9,.0,1)**.5+.015 if s>.5 else .015+.06*np.clip(s/.2,0,1); t-=.07*np.exp(-((s-.32)/.1)**2); row.append(add(q,max(t,-.05 if j==0 else .012)))
    if row and prev:
        for j in range(len(row)-1): PF.append((prev[j],row[j],row[j+1],prev[j+1])); PM.append(0)
    prev=row
nflap=len(PF)
path=[(W,z) for z in np.arange(zt-1.5,zj+R,-.05)]+[(W*np.cos(a),zj+R-R*np.sin(a)) for a in np.linspace(0,np.pi/2*.95,110)]; path=np.array(path); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; at=lambda s:np.array([np.interp(s,L,path[:,0]),np.interp(s,L,path[:,1])])
def strip(p,q,wd,off):
    t=(q-p)/np.linalg.norm(q-p); s=np.array([-t[1],t[0]])*wd/2; H=[hit(*k) for k in(p-s,p+s,q+s,q-s)]
    if any(k is None for k in H): return
    i=[add(k,off) for k in H]; PF.append(tuple(i)); PM.append(1)
s=0.
while s+.3<L[-1]: strip(at(s),at(s+.30),.075,.075); s+=.44
for k in range(5): strip(np.array([.15,zj+.35+k*.1]),np.array([.95,zj+.40+k*.1]),.07,.24)   # bar tack
m=bpy.data.meshes.new('fly'); m.from_pydata([Vector(p/100) for p in PV],[],PF); [m.materials.append(me.materials[nm.index(k)]) for k in('M_trousers','M_trousers_stitch')]; ul=m.uv_layers.new(name=me.uv_layers[0].name)
for p,k in zip(m.polygons,PM):
    p.material_index=k; p.use_smooth=True
m.update()
# all faces look to the front
import bmesh
fl=[p.index for p in m.polygons if p.normal.y>0]; bm=bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm,faces=[bm.faces[i] for i in fl]); lay=bm.loops.layers.uv.active
for f in bm.faces:
    for l in f.loops: l[lay].uv=PU[l.vert.index]
bm.to_mesh(m); bm.free(); n=O.new('fly',m); bpy.context.scene.collection.objects.link(n); n.matrix_world=o.matrix_world
for i,g in enumerate(PG):
    for k,wv in g.items():
        if wv>1e-3: (n.vertex_groups.get(k) or n.vertex_groups.new(name=k)).add([i],wv,'REPLACE')
for x in O: x.select_set(False)
o.hide_set(False); n.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); print('Q fly points',len(PV),'faces',len(PF),'trousers now',len(o.data.vertices)); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
