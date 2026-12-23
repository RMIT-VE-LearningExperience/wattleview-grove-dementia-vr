"""Maria's cardigan, version 22. Our own model. Blender 5.3 headless:
Blender -b --factory-startup -P build.py -- v21_work.blend OUT.blend
Takes the outer layer of the v21 shell, adds a ribbed hem, marks ribbed cuffs, runs a cloth simulation for real folds,
puts back the neckband, placket and buttons on the new surface, turns the edges in, sets UV in metres (1 UV = 1 m)."""
import bpy,sys,math,time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
A=sys.argv[sys.argv.index('--')+1:]; SRC,OUT=A[:2]; opt=dict(a.split('=') for a in A[2:]); g=lambda k,d: float(opt.get(k,d))
t0=time.time(); bpy.ops.wm.open_mainfile(filepath=SRC,load_ui=False); S=bpy.context.scene; O=bpy.data.objects
src=O['Cardigan']; m=src.data; W=src.matrix_world; arm=src.find_armature(); names=[v.name for v in src.vertex_groups]
def bvh(o): return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
body,trou,blou=O['Body'],O['Trousers'],O['Blouse']; import bmesh
head=O['FaceHead']; hb_=bmesh.new(); hb_.from_mesh(head.data); hn=[x.name for x in head.data.materials]
bmesh.ops.delete(hb_,geom=[f for f in hb_.faces if any(('LOD%s_'%k) in hn[f.material_index] for k in('1','2','3','4','57'))],context='FACES'); hb_.to_mesh(head.data); hb_.free()
def join(objs,ok):
    V_=[];F_=[]
    for o,f in zip(objs,ok):
        n=len(V_); V_+=[o.matrix_world@v.co for v in o.data.vertices]; F_+=[tuple(i+n for i in p.vertices) for p in o.data.polygons if f(o.data.materials[p.material_index].name)]
    return BVHTree.FromPolygons(V_,F_)
bB=join([body,head],[lambda n:True,lambda n:'Skin_Head_UI_LOD0' in n])
def trim(o,keepf):
    b=bmesh.new(); b.from_mesh(o.data); W_=o.matrix_world; b.faces.ensure_lookup_table(); mi=[x.name for x in o.data.materials]
    bmesh.ops.delete(b,geom=[f for f in b.faces if not keepf(W_@f.calc_center_median(),mi[f.material_index])],context='FACES'); b.to_mesh(o.data); b.free(); o.data.update(); print('Q trim',o.name,len(o.data.vertices))
trim(trou,lambda c,n: c.z<.862)
trim(blou,lambda c,n: n=='M_collar' or (n=='M_btn_b' and c.z>1.05) or (c.z>1.02 and abs(c.x)<.035+max(0,c.z-1.03)*.42 and c.y<.02) or (c.z>1.185 and abs(c.x)<.10))
def outer(o,ok=None):
    V_=[o.matrix_world@v.co for v in o.data.vertices]; fs=[]
    for p in o.data.polygons:
        if ok and not ok(o.data.materials[p.material_index].name): continue
        q=[V_[i] for i in p.vertices]; c_=sum(q,Vector())/len(q); co=bB.find_nearest(c_)[0]; n_=(q[1]-q[0]).cross(q[2]-q[0])
        if n_.dot(c_-co)>0: fs.append(tuple(p.vertices))
    return BVHTree.FromPolygons(V_,fs)
def relax(o,lim):
    me_=o.data; nb_=defaultdict(set); ec=Counter(); P_=np.array([v.co[:] for v in me_.vertices])
    for p in me_.polygons:
        for e in p.edge_keys: ec[e]+=1; nb_[e[0]].add(e[1]); nb_[e[1]].add(e[0])
    bd={i for e,c in ec.items() if c==1 for i in e}
    for k in range(10):
        D_={i for i in nb_ if i not in bd and P_[i][2]>.03 and np.linalg.norm(P_[list(nb_[i])].mean(0)-P_[i])>lim}; Z=[i for i in D_|{j for i in D_ for j in nb_[i]} if i not in bd and P_[i][2]>.03]
        if k==0: print('Q relax',o.name,len(D_))
        for i in Z: P_[i]=.3*P_[i]+.7*P_[list(nb_[i])].mean(0)
    for v,p in zip(me_.vertices,P_): v.co=p
    me_.update()
relax(trou,.0045)
bT=outer(trou); bL=outer(blou,lambda n: n=='M_blouse')
def clear(P,nbl,offs,it=6,smooth=.5,fix=None):
    P=P.copy()
    for k in range(it):
        mv=np.zeros(len(P),bool)
        for tr,off in offs:
            for i,p in enumerate(P):
                v=Vector(p); co,n,j,d=tr.find_nearest(v,.05)
                if co is None: continue
                s_=(v-co).dot(n); 
                if s_>=0 and s_<.8*d and d>.004: continue
                if s_<0 and d>.03: continue
                if s_<off: P[i]=np.array(v+n*(off-s_)); mv[i]=True
        if k<it-1 and smooth:
            nm=set(np.nonzero(mv)[0]); nm|={j for i in nm for j in nbl[i]}
            for i in nm:
                if fix is None or not fix[i]: P[i]=P[i]*(1-smooth)+P[nbl[i]].mean(0)*smooth
    return P
f0=[f for f in m.polygons if f.material_index==0]; vs=sorted({v for f in f0 for v in f.vertices}); h=len(vs)//2; vs=vs[:h]; vi={v:i for i,v in enumerate(vs)}
P=[np.array(W@m.vertices[v].co) for v in vs]; F=[]; UV=[]; uvl=m.uv_layers[0].data
WG=[{names[x.group]:x.weight for x in m.vertices[v].groups if x.weight>1e-4} for v in vs]
for f in f0:
    if all(v in vi for v in f.vertices): F.append([vi[v] for v in f.vertices]); UV.append([tuple(uvl[l].uv) for l in f.loop_indices])
MAT=[0]*len(F)
def loops(F):
    E=Counter(); d={}
    for q in F:
        for k in range(len(q)): a,b=q[k],q[(k+1)%len(q)]; E[(min(a,b),max(a,b))]+=1; d[(min(a,b),max(a,b))]=(a,b)
    nx={}
    for e,c in E.items():
        if c==1: a,b=d[e]; nx[a]=b
    L=[]; seen=set()
    for s in nx:
        if s in seen: continue
        c=[s]; seen.add(s); a=nx[s]
        while a!=s and a in nx and a not in seen: c.append(a); seen.add(a); a=nx[a]
        L.append(c)
    return L
L=loops(F); print('Q loops',[len(c) for c in L])
cz=lambda c: np.mean([P[i] for i in c],0)
hem=[c for c in L if cz(c)[2]<.80 and len(c)>100][0]; neck=[c for c in L if cz(c)[2]>1.0][0]; cuffs=[c for c in L if c is not hem and c is not neck]
# --- even the hem line, then add the ribbed hem band
HZ=.800; rows=6; hb=.058; ctr=np.array([0,-.02])
def out(p,off,trees):
    """push p outward (horizontal) until it is off metres from the garments below"""
    v=Vector(p)
    for tr in trees:
        co,n,i,d=tr.find_nearest(v)
        if co is None: continue
        s=(v-co).dot(n)
        if s<off: v=v+Vector((n.x,n.y,0)).normalized()*(off-s)
    return np.array(v)
ring=hem; arc=[0]
for k in range(1,len(ring)+1): arc.append(arc[-1]+np.linalg.norm(P[ring[k%len(ring)]]-P[ring[k-1]]))
prev=ring; pin=defaultdict(float)
# smooth height of the shell edge
for i in ring: P[i][2]=.5*P[i][2]+.5*HZ
for r in range(1,rows+1):
    cur=[]
    for k,i in enumerate(ring):
        p=P[i].copy(); p[2]=P[i][2]-hb*r/rows; p=out(p,.0065,[bT,bB]); cur.append(len(P)); P.append(p); WG.append(dict(WG[i]))
    q=np.array([P[i] for i in cur]); 
    for _ in range(6): q=.5*q+.25*np.roll(q,1,0)+.25*np.roll(q,-1,0)
    for i,x in zip(cur,q): P[i]=x
    n=len(ring)
    for k in range(n):
        a,b=prev[k],prev[(k+1)%n]; c,d=cur[(k+1)%n],cur[k]
        F.append([b,a,d,c]); v0,v1=hb*(r-1)/rows,hb*r/rows; UV.append([(arc[k+1],-v0),(arc[k],-v0),(arc[k],-v1),(arc[k+1],-v1)]); MAT.append(1)
    prev=cur
hemend=prev
P=np.array(P)
nb=defaultdict(set)
for q in F:
    for k in range(len(q)): a,b=q[k],q[(k+1)%len(q)]; nb[a].add(b); nb[b].add(a)
# --- cuffs: the last 6 cm of each sleeve is rib. Distance along the arm axis
CUFF=set(); cdist={}
for c in cuffs:
    e=cz(c); sgn=1 if e[0]>0 else -1
    el=np.mean([p for p in P if .25<sgn*p[0]<.29 and p[2]<1.05],0); ax=(e-el)/np.linalg.norm(e-el); u=np.cross(ax,[0,1,0]); u/=np.linalg.norm(u); w=np.cross(ax,u)
    R=np.mean([np.linalg.norm((P[i]-e)-ax*np.dot(P[i]-e,ax)) for i in c])
    for i in range(len(P)):
        if sgn*P[i][0]<.27: continue
        t=float(np.dot(e-P[i],ax)); cdist[i]=t
        if t<.060: CUFF.add(i)
    for k,q in enumerate(F):
        if all(i in cdist for i in q) and np.mean([cdist[i] for i in q])<.057:
            MAT[k]=1; an=[math.atan2(np.dot(P[i]-e,w),np.dot(P[i]-e,u)) for i in q]; an=[a if a-an[0]<math.pi else a-2*math.pi for a in an]; an=[a if a-an[0]>-math.pi else a+2*math.pi for a in an]
            UV[k]=[(a*R,-cdist[i]) for a,i in zip(an,q)]
        elif all(i in cdist for i in q): pass
# cuff ring evenness: put cuff vertices on a steady radius near the wrist (rib grips)
bset=set(i for q,mm in zip(F,MAT) if mm for i in q)
nbl=[list(nb[i]) for i in range(len(P))]
P0=clear(P,nbl,((bB,.006),(bT,.006),(bL,.005))); sl=g('thin',0)   # 0 = old loose shell; .7 = take 70 % of the extra width out below the bust, so that no cloth hangs over the hem
if sl:
    nk0=np.array([P0[i] for i in neck]); dn0=np.clip((np.array([np.min(np.linalg.norm(nk0-p,axis=1)) for p in P0])-.012)/.055,0,1)
    for k in range(3):
        D=np.zeros_like(P)
        for i,p in enumerate(P):
            if i in bset or p[2]>1.12 or abs(p[0])>.235: continue
            f_=min(1,max(0,(1.12-p[2])/.12))*min(1,max(0,(.235-abs(p[0]))/.03)); best=None
            for tr in (bB,bT):
                co,n,j,d=tr.find_nearest(Vector(p),.12)
                if co is not None and (best is None or d<best[0]): best=(d,np.array(co))
            if best and best[0]>.011: D[i]=(best[1]-p)/best[0]*(best[0]-.011)*sl*f_*dn0[i]
        for _ in range(12): D=np.where(np.array([i in bset for i in range(len(P))])[:,None],D,.5*D+.5*np.array([D[n].mean(0) for n in nbl]))
        P=P+D*np.clip(dn0*3,0,1)[:,None]
P=clear(P,nbl,((bB,.006),(bT,.006),(bL,.005)))
# --- simulation mesh
me=bpy.data.meshes.new('Cardigan22'); me.from_pydata([tuple(p) for p in P],[],F); o=O.new('Cardigan22',me); S.collection.objects.link(o)
for f in me.polygons: f.use_smooth=True
gp=o.vertex_groups.new(name='PIN'); gs=o.vertex_groups.new(name='BAND')
nk=np.array([P[i] for i in neck]); dneck=np.array([np.min(np.linalg.norm(nk-p,axis=1)) for p in P])
for i in range(len(P)):
    w=0.0
    if dneck[i]<.03: w=max(w,1-max(0,dneck[i]-.014)/.016)
    if i in bset: w=1.0; gs.add([i],1.0,'REPLACE')
    # the front strip below the placket stays quiet
    if abs(P[i][0])<.016 and P[i][1]<-.05 and P[i][2]<1.05: w=max(w,.6)
    if w>0: gp.add([i],min(w,1.0),'REPLACE')
for md in list(blou.modifiers): blou.modifiers.remove(md)
for x in (body,trou):
    for md in list(x.modifiers): x.modifiers.remove(md)
    md=x.modifiers.new('c','COLLISION'); x.collision.thickness_outer=.003; x.collision.cloth_friction=12; x.collision.damping=.3
for x in O:
    if x.name in('FitBody','FaceHead','FaceRef','Cardigan'): x.hide_viewport=True
c=o.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=int(g('q',8)); s.mass=.35; s.air_damping=2
s.tension_stiffness=25; s.compression_stiffness=g('comp',12); s.shear_stiffness=6; s.bending_stiffness=g('bend',.9); s.tension_damping=8; s.compression_damping=8; s.shear_damping=8
s.vertex_group_mass='PIN'; s.pin_stiffness=1.0; s.vertex_group_shrink='BAND'; s.shrink_min=-g('grow',.05); s.shrink_max=0.0
c.collision_settings.collision_quality=3; c.collision_settings.distance_min=.003; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.003; c.collision_settings.self_friction=5
import os,hashlib
N=int(g('frames',50)); CK='/tmp/star3/sim_'+hashlib.md5((repr(P.round(5).tolist())+repr([(k,g(k,0)) for k in('q','comp','bend','grow','frames')])).encode()).hexdigest()+'.npy'
S.frame_start=1; S.frame_end=N; c.point_cache.frame_start=1; c.point_cache.frame_end=N
if os.path.exists(CK): Q=np.load(CK)
else:
    for fr in range(1,N+1): S.frame_set(fr)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q=np.array([o.matrix_world@v.co for v in ev.data.vertices]); np.save(CK,Q)
print('Q sim',round(time.time()-t0,1),'moved mean/max',np.linalg.norm(Q-P,axis=1).mean().round(4),np.linalg.norm(Q-P,axis=1).max().round(4),'nan',np.isnan(Q).any())
# light smoothing removes triangle noise, keeps folds
for _ in range(int(g('smooth',4))):
    M=np.array([Q[n].mean(0) for n in nbl]); Q=Q*.5+M*.5
LQ=Q.copy()
for _ in range(14): LQ=LQ*.5+np.array([LQ[n].mean(0) for n in nbl])*.5
fm_=np.clip(1-np.hypot((np.abs(Q[:,0])-.09)/.10,(Q[:,2]-1.04)/.11),0,1)*(Q[:,1]<-.03); fm_=np.clip(fm_*2.2,0,1)[:,None]*g('chest',.85); Q=Q*(1-fm_)+LQ*fm_
for i in hemend: pass
Q=clear(Q,nbl,((bB,.005),(bT,.005),(bL,.004)))
# small dents of the old shell: relax them, then keep the shoulders 8 mm off the skin
edge=set(neck)|set(hemend)|{i for c in cuffs for i in c}
for k in range(8):
    L_=np.array([np.linalg.norm(Q[n].mean(0)-q) for n,q in zip(nbl,Q)]); D_=[i for i in range(len(Q)) if i not in edge and i not in bset and L_[i]>.0016]
    if k==0: print('Q dents',len(D_),'max mm',(L_[D_].max()*1000).round(1) if D_ else 0)
    Z=set(D_)|{j for i in D_ for j in nbl[i]}; Z=[i for i in Z if i not in edge and i not in bset]
    for _ in range(3):
        N_=np.array([Q[nbl[i]].mean(0) for i in Z]) if Z else None
        if Z: Q[Z]=.3*Q[Z]+.7*N_
up=[i for i in range(len(Q)) if Q[i][2]>1.10 and abs(Q[i][0])<.21]; T0=clear(Q[up],[[0]]*len(up),((bB,.0085),),it=1,smooth=0); dd=np.zeros_like(Q); dd[up]=T0-Q[up]
for _ in range(3): dd=np.where(np.linalg.norm(dd,axis=1)[:,None]>0,.6*dd+.4*np.array([dd[n].mean(0) for n in nbl]),np.array([dd[n].mean(0) for n in nbl])*.8)
Q=Q+dd; Q=clear(Q,nbl,((bB,.006),),it=2,smooth=0)
up=[i for i in range(len(Q)) if Q[i][2]>1.165 and abs(Q[i][0])<.15]; dd=np.zeros_like(Q); dd[up]=clear(Q[up],[[0]]*len(up),((bB,g('nk',.0115)),),it=1,smooth=0)-Q[up]
for _ in range(2): dd=.6*dd+.4*np.array([dd[n].mean(0) for n in nbl])
Q=Q+dd
def garment_uv():
    lab=[]
    C=np.array([P0[q].mean(0) for q in F])
    for c_,mm in zip(C,MAT):
        if mm: lab.append(9 if abs(c_[0])<.27 else 10); continue
        # armhole: a line from the shoulder (x .165, z 1.21) to the armpit (x .155, z 1.06)
        ax_=.150+max(0,(c_[2]-1.05))*.10
        lab.append((2 if c_[0]>0 else 3) if abs(c_[0])>ax_ else (0 if c_[1]<-.02 else 1))
    me2=bpy.data.meshes.new('uv'); me2.from_pydata([tuple(p) for p in Q],[],F); ob=O.new('uv',me2); S.collection.objects.link(ob); me2.uv_layers.new(name='UVMap')
    b=bmesh.new(); b.from_mesh(me2); b.faces.ensure_lookup_table()
    for e in b.edges:
        if len(e.link_faces)==2:
            a_,b_=[f.index for f in e.link_faces]
            if lab[a_]!=lab[b_]: e.seam=True
    import heapq
    b.verts.ensure_lookup_table()
    for lb in(2,3):   # sleeve seam: the shortest line along the under side, from the armhole to the cuff
        sg=1 if lb==2 else -1; dn=np.array([-sg*.79,0,-.60]); vl=set(v for k in range(len(F)) if lab[k]==lb for v in F[k])
        ed=[v for v in vl if any(lab[f.index]!=lb for f in b.verts[v].link_faces) or b.verts[v].is_boundary]
        arm_=[v for v in ed if abs(Q[v][0])<.24]; cuf=[v for v in ed if abs(Q[v][0])>.27]
        s0=max(arm_,key=lambda v:Q[v]@dn); tg=max(cuf,key=lambda v:Q[v]@dn); D_={s0:0}; pr={}; h_=[(0,s0)]
        while h_:
            d0,v=heapq.heappop(h_)
            if v==tg: break
            if d0>D_[v]: continue
            for n_ in nbl[v]:
                if n_ in vl:
                    dd=d0+np.linalg.norm(Q[n_]-Q[v])
                    if dd<D_.get(n_,9): D_[n_]=dd; pr[n_]=v; heapq.heappush(h_,(dd,n_))
        v=tg
        while v!=s0: b.edges.get((b.verts[v],b.verts[pr[v]])).seam=True; v=pr[v]
    b.to_mesh(me2); b.free()
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=.01) if g('slim',1) else bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
    ul=me2.uv_layers[0].data; U0=[[np.array(ul[l].uv) for l in f.loop_indices] for f in me2.polygons]
    for lb in(0,1,2,3):
        idx=[k for k in range(len(F)) if lab[k]==lb]; JJ=np.zeros((2,2)); a3=a2=0
        dr=np.array([0,0,1.0])
        if lb in(2,3): sg=1 if lb==2 else -1; dr=np.array([-sg*.60,.12,.79]); dr/=np.linalg.norm(dr)
        g2=np.zeros(2)
        for k in idx:
            q=F[k]; p0,p1,p2=Q[q[0]],Q[q[1]],Q[q[2]]; u0,u1,u2=U0[k][:3]; Du=np.array([u1-u0,u2-u0]); dt=np.linalg.det(Du)
            if abs(dt)<1e-12: continue
            a3+=np.linalg.norm(np.cross(p1-p0,p2-p0)); a2+=abs(dt); g2+=np.linalg.solve(Du,np.array([(p1-p0)@dr,(p2-p0)@dr]))*abs(dt)
        sc=math.sqrt(a3/a2); an=math.pi/2-math.atan2(g2[1],g2[0]); R_=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]])*sc
        st=[]
        for k in idx:
            UV[k]=[tuple(R_@u) for u in U0[k]]; q=F[k]; st.append(np.linalg.norm(R_@(U0[k][1]-U0[k][0]))/max(1e-6,np.linalg.norm(Q[q[1]]-Q[q[0]])))
        print('Q uv island',lb,len(idx),'stretch 2..98%',np.percentile(st,[2,50,98]).round(2))
    O.remove(ob)
garment_uv()
np.savez(OUT.replace('.blend','.npz'),P=P,Q=Q)
# --- keep parts: one neckband, placket, buttons; moved with the new surface
old=BVHTree.FromPolygons([tuple(p) for p in P0],F)
adj=defaultdict(list)
for e in m.edges: a,b=e.vertices; adj[a].append(b); adj[b].append(a)
matof={}
for f in m.polygons:
    for v in f.vertices: matof[v]=f.material_index
parts=[]; seen=set()
for v0 in range(len(m.vertices)):
    if v0 in seen or matof.get(v0,0)==0: continue
    st=[v0]; seen.add(v0); cc=[]
    while st:
        a=st.pop(); cc.append(a)
        for b in adj[a]:
            if b not in seen: seen.add(b); st.append(b)
    parts.append(sorted(cc))
nbz=[c for c in parts if len(c)==1544]; pl=[c for c in parts if len(c)==1020]; bt=[c for c in parts if len(c)==50]; keep=[nbz[-1]]+pl
def carry(p):
    co,n,i,d=old.find_nearest(Vector(p)); q=F[i]; w=np.array([1/max(1e-6,np.linalg.norm(P0[j]-np.array(co)))**2 for j in q]); w/=w.sum()
    return p+(w[:,None]*(Q[q]-P0[q])).sum(0), i, w
VV=[tuple(x) for x in Q]; FF=[list(q) for q in F]; UU=[list(u) for u in UV]; MM=list(MAT); WW=[dict(x) for x in WG]
# turned-in edges: hem and cuffs get 3 mm of thickness and an inside face
def turn(ring,inw,depth,dirv):
    prev=ring; cen=np.mean([VV[i] for i in ring],0)
    for off,dep in ((inw*.5,-.0010),(inw,0.0),(inw,depth)):
        cur=[]
        for i in ring:
            p=np.array(VV[i]); r=p-cen; dv=dirv/np.linalg.norm(dirv); r=r-dv*np.dot(r,dv); r/=np.linalg.norm(r); cur.append(len(VV)); VV.append(tuple(p-r*off+dv*dep)); WW.append(dict(WW[i]))
        n=len(ring); a=0
        for k in range(n):
            l=np.linalg.norm(np.array(VV[ring[(k+1)%n]])-np.array(VV[ring[k]])); FF.append([prev[(k+1)%n],prev[k],cur[k],cur[(k+1)%n]]); UU.append([(a+l,0),(a,0),(a,.004),(a+l,.004)]); MM.append(1); a+=l
        prev=cur
turn(hemend,.0035,.03,np.array([0,0,1.0]))
for c in cuffs:
    e=cz(c); sgn=1 if e[0]>0 else -1; el=np.mean([p for p in P if .25<sgn*p[0]<.29 and p[2]<1.05],0); turn(c,.0035,.03,el-e)
new=BVHTree.FromPolygons([tuple(p) for p in Q],F)
def bind(p):
    co,n,i,d=new.find_nearest(Vector(p)); q=F[i]; w=np.array([1/max(1e-6,np.linalg.norm(Q[j]-np.array(co)))**2 for j in q]); w/=w.sum(); d_=defaultdict(float)
    for j,x in zip(q,w):
        for n_,y in WG[j].items(): d_[n_]+=x*y
    return np.array(co),np.array(n),dict(d_)
nv=bpy.data.meshes.new('n'); nv.from_pydata([tuple(p) for p in Q],[],F); nv.update(); VN=np.array([v.normal for v in nv.vertices])
def snorm(p):
    co,n,i,d=new.find_nearest(Vector(p)); q=F[i]; w=np.array([1/max(1e-6,np.linalg.norm(Q[j]-np.array(co)))**2 for j in q]); x=(w[:,None]*VN[q]).sum(0); return x/np.linalg.norm(x)
def strip(C,Adir,W_,prof,closed,lift=0.0,ray=False,thin=None):
    n=len(C); ar=[0]
    for k in range(1,n+1): ar.append(ar[-1]+np.linalg.norm(C[k%n]-C[k-1]))
    base=len(VV); m_=len(prof)
    for k in range(n):
        for w,l in prof:
            co,nn,wt=bind(C[k]+Adir[k]*w*W_)
            if ray:
                x_=C[k]+Adir[k]*w*W_; r_=new.ray_cast(Vector((x_[0],-.6,x_[2])),Vector((0,1,0)))[0]
                if r_: co,nn,wt=bind(np.array(r_))
            sn=snorm(co); VV.append(tuple(co+sn*((l if thin is None else l*thin(C[k])+(1-thin(C[k]))*.0006)+lift)+Adir[k]*min(0,w)*W_)); WW.append(wt)
    aw=[0]
    for j in range(1,m_): aw.append(aw[-1]+math.hypot((prof[j][0]-prof[j-1][0])*W_,prof[j][1]-prof[j-1][1]))
    for k in range(n if closed else n-1):
        for j in range(m_-1):
            i0,i1=base+k*m_+j,base+((k+1)%n)*m_+j; q=[i0,i1,i1+1,i0+1]; u=[(aw[j],ar[k]),(aw[j],ar[k+1]),(aw[j+1],ar[k+1]),(aw[j+1],ar[k])]
            p=[np.array(VV[x]) for x in q]; nn=np.cross(p[1]-p[0],p[2]-p[0])
            FF.append((q,nn,(p[0]+p[2])/2)); UU.append(u); MM.append(1)
prof=[(0,-.002),(-.03,.0008),(.02,.0026),(.12,.0034),(.35,.0036),(.65,.0036),(.88,.0034),(.98,.0026),(1.0,-.0015)]
# neckband: an even curve through the neck edge
NC=np.array([Q[i] for i in neck])
def resample(C,n,closed=True):
    D=np.vstack([C,C[:1]]) if closed else C; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; t=np.linspace(0,s_[-1],n,endpoint=not closed); return np.stack([np.interp(t,s_,D[:,a]) for a in range(3)],1)
NC=resample(NC,150)
for _ in range(10): NC=.5*NC+.25*np.roll(NC,1,0)+.25*np.roll(NC,-1,0)
T_=np.roll(NC,-1,0)-np.roll(NC,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]; NN=np.array([snorm(p) for p in NC])
for _ in range(25): NN=.5*NN+.25*np.roll(NN,1,0)+.25*np.roll(NN,-1,0)
NN/=np.linalg.norm(NN,axis=1)[:,None]
print('Q neck ring',[(NC[k].round(3).tolist(),NN[k].round(2).tolist()) for k in range(0,150,15)]); AD=np.cross(NN,T_)
sgn=np.sign(sum(((bind(p+a*.01)[0]-p)@a) - ((bind(p-a*.01)[0]-p)@-a) for p,a in zip(NC,AD))); AD=AD*sgn
for _ in range(12): AD=.5*AD+.25*np.roll(AD,1,0)+.25*np.roll(AD,-1,0)
AD/=np.linalg.norm(AD,axis=1)[:,None]
strip(NC,AD,g('nw',.026),prof,True,thin=lambda p: 1-.75*max(0,min(1,(p[2]-1.15)/.04)))
# placket: from the point of the V to the bottom edge, 3.2 cm wide
vb=NC[np.argmin(NC[:,2])]; zt=vb[2]-g('nw',.026)*.80; zb=min(Q[i][2] for i in hemend if abs(Q[i][0])<.03)+.004; pw=.032
zz=np.linspace(zt,zb,48); PC=[]
for z in zz:
    co,n_,i,d=new.ray_cast(Vector((0.0,-.6,z)),Vector((0,1,0))); PC.append(np.array(co) if co else PC[-1])
PC=np.array(PC); 
for _ in range(3): PC[1:-1]=.5*PC[1:-1]+.25*PC[2:]+.25*PC[:-2]
strip(PC-np.array([pw/2,0,0]),np.tile([1.0,0,0],(len(PC),1)),pw,[(0,-.002)]+prof[2:-1]+[(1.0,-.002)],False,.0012,True)
# buttons: turned discs with a raised rim and four holes drawn as a dish
import itertools
rprof=[(0,.0024),(.0022,.0024),(.0045,.0025),(.0052,.0034),(.0064,.0036),(.0074,.0030),(.0078,.0018),(.0074,.0002)]; seg=20
for k in range(6):
    z=zt-.012-(zt-zb-.030)*k/5; j=np.argmin(abs(zz-z)); p=PC[j]; n_=snorm(p); n_=n_*.7+np.array([0,-1,0])*.3; n_/=np.linalg.norm(n_); wt=bind(p)[2]
    ux=np.cross([0,0,1.0],n_); ux/=np.linalg.norm(ux); uy=np.cross(n_,ux); base=len(VV); o_=p+n_*.0050
    for r,hh in rprof:
        for a in range(seg): t=2*math.pi*a/seg; VV.append(tuple(o_+ux*r*math.cos(t)+uy*r*math.sin(t)+n_*hh)); WW.append(wt)
    for r in range(len(rprof)-1):
        for a in range(seg):
            q=[base+r*seg+a,base+r*seg+(a+1)%seg,base+(r+1)*seg+(a+1)%seg,base+(r+1)*seg+a]
            if r==0: q=[q[0],q[2],q[3]] if False else q
            p4=[np.array(VV[x]) for x in q]; FF.append((q,np.cross(p4[2]-p4[1],p4[3]-p4[1]),(p4[0]+p4[2])/2)); UU.append([(.5+rr*math.cos(t),.5+rr*math.sin(t)) for rr,t in((rprof[r][0]*60,2*math.pi*a/seg),(rprof[r][0]*60,2*math.pi*(a+1)/seg),(rprof[r+1][0]*60,2*math.pi*(a+1)/seg),(rprof[r+1][0]*60,2*math.pi*a/seg))]); MM.append(2)
    # four small dark thread holes
    for sx,sy in itertools.product((-1,1),(-1,1)):
        b4=len(VV); cc_=o_+ux*sx*.0016+uy*sy*.0016+n_*.0028
        for a in range(8): t=2*math.pi*a/8; VV.append(tuple(cc_+ux*.0007*math.cos(t)+uy*.0007*math.sin(t))); WW.append(wt)
        q=[b4+a for a in range(8)]; FF.append((q,np.cross(np.array(VV[b4+2])-VV[b4],np.array(VV[b4+4])-VV[b4]),cc_)); UU.append([(.5,.5)]*8); MM.append(3)
# face directions of the new parts: away from the surface below
for k,f in enumerate(FF):
    if isinstance(f,tuple):
        q,nn,cp=f; u=UU[k]
        if nn@snorm(cp)<0: q=q[::-1]; UU[k]=u[::-1]
        FF[k]=q
# the collar lies on top of the band: lift it, with a soft falloff
card=BVHTree.FromPolygons([tuple(x) for x in VV],FF); bm_=blou.data; Wb=blou.matrix_world; ci_={v for p in bm_.polygons if bm_.materials[p.material_index].name=='M_collar' for v in p.vertices}
ca=defaultdict(set)
for e in bm_.edges:
    a_,b_=e.vertices
    if a_ in ci_ and b_ in ci_: ca[a_].add(b_); ca[b_].add(a_)
ids=sorted(ci_); ix={v:k for k,v in enumerate(ids)}; C0=np.array([Wb@bm_.vertices[v].co for v in ids]); CN=[[ix[w_] for w_ in ca[v]] or [ix[v]] for v in ids]
avg=lambda X: np.array([X[n_].mean(0) for n_ in CN]); C1=C0.copy()
for rnd in range(int(g('lift',2))):
    am=np.zeros(len(ids)); dr=np.zeros((len(ids),3))
    for k,p in enumerate(C1):
        co,n_,i,d=card.find_nearest(Vector(p),.035)
        if co is None: dr[k]=(0,0,1); continue
        sn=snorm(co); s_=(p-np.array(co))@sn; dr[k]=sn+np.array([0,0,.4]); am[k]=min(.006,max(0,.002-s_)) if s_>-.007 else 0
    for _ in range(40): dr=avg(dr)
    dr/=np.linalg.norm(dr,axis=1)[:,None]
    for _ in range(12): am=np.maximum(am,avg(am[:,None])[:,0]*.98)
    for _ in range(8): am=avg(am[:,None])[:,0]
    C1=C1+dr*am[:,None]
    X=C1-C0
    for _ in range(6): X=avg(X)
    C1=C0+X
print('Q collar lift max',np.linalg.norm(C1-C0,axis=1).max().round(4)); CP={v:C1[ix[v]] for v in ids}
# the blouse body stays below the knit: 3 mm inside
iW=Wb.inverted(); shell=new; nn_=0
for v in bm_.vertices:
    if v.index in ci_: continue
    p=Wb@v.co; co,n_,i,d=shell.find_nearest(p,.03)
    if co is None: continue
    sn=Vector(snorm(co)); s_=(p-co).dot(sn)
    if s_>-.003 and (abs(s_)>.75*d or d<.004): v.co=iW@(p-sn*(s_+.003)); nn_+=1
print('Q blouse moved in',nn_)
for v,p in CP.items(): bm_.vertices[v].co=iW@Vector(p)
bm_.update()
fm=bpy.data.meshes.new('Maria_Cardigan'); fm.from_pydata(VV,[],FF); fo=O.new('Maria_Cardigan',fm); S.collection.objects.link(fo)
for x in m.materials: fm.materials.append(x)
th=bpy.data.materials.new('M_btn_hole'); fm.materials.append(th)
ul=fm.uv_layers.new(name='UVMap').data
for f,u,mm in zip(fm.polygons,UU,MM):
    f.material_index=mm; f.use_smooth=True
    for l,x in zip(f.loop_indices,u): ul[l].uv=x
gg={n:fo.vertex_groups.new(name=n) for n in names}
for i,w in enumerate(WW):
    it=sorted(w.items(),key=lambda x:-x[1])[:4]; s_=sum(x for _,x in it) or 1
    for n_,x in it: gg[n_].add([i],x/s_,'REPLACE')
bpy.data.objects.remove(o)
for x in (trou,blou,body):
    for md in list(x.modifiers): x.modifiers.remove(md)
    x.modifiers.new('Armature','ARMATURE').object=arm
fo.modifiers.new('Armature','ARMATURE').object=arm; fo.parent=arm; fo.matrix_parent_inverse=arm.matrix_world.inverted()
bpy.data.objects.remove(src); S.frame_set(1)
print('Q final verts',len(VV),'tris',sum(len(q)-2 for q in FF),'time',round(time.time()-t0,1)); bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True)
