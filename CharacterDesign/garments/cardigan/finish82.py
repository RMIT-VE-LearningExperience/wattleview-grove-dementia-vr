"""finish82.py: Blender -b --factory-startup -P finish82.py -- IN.blend OUT.blend : last repairs of the outfit of Maria 82
1 clean ribbed cuffs and hem (even texture direction, straight edge), 2 the back of the knit neckline stays on the neck in the stooped pose, 3 softer armpit, 4 trousers fall straight from the thigh"""
import bpy,sys,math,bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
card,top,tro=O['Maria_Cardigan'],O['Maria_Blouse'],O['Trousers']; arm=card.find_armature(); J=lambda b:np.array((arm.matrix_world@arm.data.bones[b].head_local)[:])
ARG=dict(a.split('=') for a in A[2:] if '=' in a); me=card.data; M=card.matrix_world; RIB=[m.name for m in me.materials].index('M_rib')
# 0 sleeves pushed up: the cuff grips the thick part of the forearm, the slack makes soft folds above it
UP=float(A[2]) if len(A)>2 else .082   # end of the sleeve, metres below the elbow joint
if UP>0:
    bo=O['Body']; TB=BVHTree.FromPolygons([bo.matrix_world@v.co for v in bo.data.vertices],[tuple(p.vertices) for p in bo.data.polygons]); BV=np.array([(bo.matrix_world@v.co)[:] for v in bo.data.vertices]); bn_=[g.name for g in bo.vertex_groups]; kb_=KDTree(len(BV)); [kb_.insert(p,i) for i,p in enumerate(BV)]; kb_.balance()
    V=np.array([(M@v.co)[:] for v in me.vertices]); uv=me.uv_layers[0].data; IM=M.inverted(); moved=[]
    for s,sg in(('l',1),('r',-1)):
        a0,e0,h0=J('upperarm_'+s),J('lowerarm_'+s),J('hand_'+s); du=(e0-a0)/np.linalg.norm(e0-a0); dl=(h0-e0)/np.linalg.norm(h0-e0); ts=np.linspace(-.24,.23,471)
        def ax_(t,b=.05):   # smooth centre line round the elbow, t = way from the elbow
            w=np.clip((np.asarray(t)+b)/(2*b),0,1); g=b*w*w; low=np.where(t>b,t,g); up=np.where(t<-b,t,-b+2*b*w-b*w*w); up=np.where(t>b,0,up); low=np.where(t<-b,0,low); return e0+np.asarray(up)[...,None]*du+np.asarray(low)[...,None]*dl
        def tan_(t,b=.05): w=np.clip((np.asarray(t)+b)/(2*b),0,1)[...,None]; x=du*(1-w)+dl*w; return x/np.linalg.norm(x,axis=-1,keepdims=True)
        C=ax_(ts); q=np.nonzero((V[:,0]*sg>.17)&(np.arange(len(V))<8583))[0]; t=np.array([ts[np.argmin(((C-V[i])**2).sum(1))] for i in q]); r=np.linalg.norm(V[q]-ax_(t),axis=1); k=(r<.09)&(t>-.15); q,t,r=q[k],t[k],r[k]; end=t.max(); cw=.050; T0=-.15
        o0=np.cross(du,[0,1.,0]); o0/=np.linalg.norm(o0)
        def fr(t): z=tan_(t); x=o0-(z@o0)[...,None]*z; x/=np.linalg.norm(x,axis=-1,keepdims=True); return x,np.cross(z,x)
        x,y=fr(t); d=V[q]-ax_(t); an=np.arctan2((d*y).sum(1),(d*x).sum(1)); tn=np.where(t>end-cw,UP-(end-t),0.); m=t<=end-cw; f=(t[m]-T0)/(end-cw-T0); L0,L1=end-cw-T0,UP-cw-T0; tn[m]=T0+L0*f+(L1-L0)*f*f*(1.6-.6*f)   # compression grows toward the cuff
        def skin_r(t,an):
            c=ax_(t); x,y=fr(t); u=x*np.cos(an)[:,None]+y*np.sin(an)[:,None]; R=np.full(len(t),np.nan)
            for i in range(len(t)):
                h=TB.ray_cast(Vector(c[i]+u[i]*.085),Vector(-u[i]),.085)[0]; R[i]=np.linalg.norm(np.array(h)-c[i]) if h else np.nan
            return np.where(np.isnan(R),np.nanmedian(R),R),c,u
        R0,_,_=skin_r(t,an); R1,c1,u1=skin_r(tn,an); cl=np.clip(r-R0,.0025,.02); cuffv=t>end-cw; inner=r-R0
        g=np.clip((tn-(-.085))/.05,0,1); near_=np.clip((UP-cw-tn)/.012,0,1); ph=.9 if sg>0 else 2.3
        wob=np.sin(2*math.pi*(tn/.027)+1.1*np.sin(an+ph)+ph)*.0030+np.sin(2*math.pi*(tn/.043)-1.6*np.sin(an*1.0+2*ph))*.0022
        rn=np.where(cuffv,R1+np.clip(inner,.0012,.0060),R1+np.maximum(cl,.004)+g*near_*(.0055+wob)); rn=np.where(tn<-.13,r+(rn-r)*np.clip((tn+.15)/.02,0,1),rn)
        # even radius round the cuff
        P=c1+u1*rn[:,None]; ga=np.linalg.lstsq(np.c_[t,np.cos(an),np.sin(an),np.ones(len(t))],np.zeros(len(t)),rcond=None)[0]
        own=dict(zip(q.tolist(),range(len(q)))); acc=np.zeros((len(q),2)); cnt=np.zeros(len(q))
        for p in me.polygons:
            for l in p.loop_indices:
                v=me.loops[l].vertex_index
                if v in own and me.materials[p.material_index].name=='M_cardigan': acc[own[v]]+=uv[l].uv[:]; cnt[own[v]]+=1
        ok=cnt>0; cf=np.linalg.lstsq(np.c_[t[ok],an[ok],np.ones(ok.sum())],acc[ok]/cnt[ok][:,None],rcond=None)[0]; gd=cf[0]; gd=gd/max(np.linalg.norm(gd),1e-6)*min(np.linalg.norm(gd),1.1); print('Q sleeve',s,len(q),'end',round(float(end),3),'->',UP,'uv along',gd.round(2),'skin r cuff',np.median(R1[cuffv]).round(4))
        for p in me.polygons:
            if me.materials[p.material_index].name!='M_cardigan': continue
            for l in p.loop_indices:
                v=me.loops[l].vertex_index
                if v in own: j=own[v]; uv[l].uv=(uv[l].uv[0]+gd[0]*(tn[j]-t[j]),uv[l].uv[1]+gd[1]*(tn[j]-t[j]))
        for i,p in zip(q,P): me.vertices[int(i)].co=IM@Vector(p)
        moved+=[(int(i),float(np.clip((x+.15)/.04,0,1))) for i,x in zip(q,tn)]
    me.update(); vg=card.vertex_groups
    for i,f in moved:   # the sleeve takes the weights of the skin below it
        L=kb_.find_n(M@me.vertices[i].co,20); acc={}
        for co,j,ds in L:
            w=1/(ds+.008)**2
            for x in bo.data.vertices[j].groups: acc[bn_[x.group]]=acc.get(bn_[x.group],0)+w*x.weight
        s_=sum(acc.values()); acc={k:v/s_*f for k,v in acc.items()}
        for x in me.vertices[i].groups: n_=vg[x.group].name; acc[n_]=acc.get(n_,0)+x.weight*(1-f)
        it=sorted(acc.items(),key=lambda x:-x[1])[:4]; s_=sum(v for _,v in it)
        for x in list(me.vertices[i].groups): vg[x.group].remove([i])
        for k,v in it:
            if v/s_>.003: (vg.get(k) or vg.new(name=k)).add([i],v/s_,'REPLACE')
# 1 a straight cut across each sleeve, then rib from there to the end
bm=bmesh.new(); bm.from_mesh(me); I=M.inverted(); cut={}
for s,sg in(('l',1),('r',-1)):
    a,b=J('lowerarm_'+s),J('hand_'+s); ax=(b-a)/np.linalg.norm(b-a); P=np.array([(M@v.co)[:] for v in bm.verts]); q=((P-a)@ax>.0)&(P[:,0]*sg>.27)&(np.linalg.norm((P-a)-((P-a)@ax)[:,None]*ax,axis=1)<.07); t1=((P-a)@ax)[q].max(); c=a+ax*(t1-.052); cut[s]=(c,ax,sg)
    fs=[f for f in bm.faces if (M@f.calc_center_median())[0]*sg>.29]; ge=list({x for f in fs for x in [*f.verts,*f.edges,f]})
    bmesh.ops.bisect_plane(bm,geom=ge,plane_co=I@Vector(c),plane_no=(I.to_3x3()@Vector(ax)),dist=1e-5)
bm.to_mesh(me); bm.free(); me.update()
V=np.array([(M@v.co)[:] for v in me.vertices]); uv=me.uv_layers[0].data; n=0
for s,(c,ax,sg) in cut.items():
    e1=np.cross(ax,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); cu=[f for f in me.polygons if (V[list(f.vertices)].mean(0))[0]*sg>.27 and (V[list(f.vertices)].mean(0)-c)@ax>0]; ids=sorted({v for f in cu for v in f.vertices}); ce=V[ids].mean(0); R=np.median(np.linalg.norm((V[ids]-ce)-((V[ids]-ce)@ax)[:,None]*ax,axis=1)); N=max(8,round(2*math.pi*R/.066)); print('Q cuff',s,len(cu),'radius',round(R,4))
    for f in cu:
        f.material_index=RIB; ang=[]
        for l in f.loop_indices: d=V[me.loops[l].vertex_index]-ce; ang.append(math.atan2(d@e1,d@e2))
        ang=[x+2*math.pi if max(ang)-min(ang)>math.pi and x<0 else x for x in ang]
        for l,x in zip(f.loop_indices,ang): uv[l].uv=(x*R,float((V[me.loops[l].vertex_index]-c)@ax)); n+=1
# hem: u = way around the body, v = height
main=set(range(8583)); hf=[f for f in me.polygons if f.material_index==RIB and V[list(f.vertices)].mean(0)[2]<.90 and all(v<8583 or v>=11469 for v in f.vertices) and abs(V[list(f.vertices)].mean(0)[0])<.27]
ids=sorted({v for f in hf for v in f.vertices}); ce=V[ids].mean(0); th=np.arctan2(V[ids,0]-ce[0],-(V[ids,1]-ce[1])); r=np.hypot(V[ids,0]-ce[0],V[ids,1]-ce[1]); bins=np.linspace(-math.pi,math.pi,121); rb=np.array([np.median(r[(th>=bins[i])&(th<bins[i+1])]) if ((th>=bins[i])&(th<bins[i+1])).any() else np.nan for i in range(120)]); ok=~np.isnan(rb); rb=np.interp(np.arange(120),np.arange(120)[ok],rb[ok]); px=np.c_[rb*np.sin((bins[:-1]+bins[1:])/2),rb*np.cos((bins[:-1]+bins[1:])/2)]; ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(px,axis=0),axis=1))]; mid=(bins[:-1]+bins[1:])/2
for f in hf:
    a=[math.atan2(V[me.loops[l].vertex_index][0]-ce[0],-(V[me.loops[l].vertex_index][1]-ce[1])) for l in f.loop_indices]
    if max(a)-min(a)>math.pi: a=[x+2*math.pi if x<0 else x for x in a]
    for l,x in zip(f.loop_indices,a): uv[l].uv=(float(np.interp(x,mid,ln)) if x<=mid[-1] else float(ln[-1]+(x-mid[-1])*rb[-1]),float(V[me.loops[l].vertex_index][2]))
print('Q hem faces',len(hf),'length',ln[-1].round(3))
# 1b the knit goes up to the base of the neck at the back and at both sides
nk0=J('neck_01'); bm=bmesh.new(); bm.from_mesh(top.data); mt=top.matrix_world
dl=[f for f in bm.faces if ((mt@f.calc_center_median())[1]>nk0[1]-.030 or abs((mt@f.calc_center_median())[0])>.088) and (mt@f.calc_center_median())[2]>nk0[2]-.22]; print('Q neck top faces away',len(dl)); bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(top.data); bm.free()   # always under the knit
FS=[];VS=[];FB=[];VB=[]
for o in(O['Body'],O['FaceHead'],top):
    k=len(VB); vv=[o.matrix_world@v.co for v in o.data.vertices]; ff=[tuple(i+k for i in p.vertices) for p in o.data.polygons if o.name!='FaceHead' or 'Skin_Head_UI_LOD0' in o.data.materials[p.material_index].name]; VB+=vv; FB+=ff
    if o is not top: VS+=vv; FS+=ff
TS=BVHTree.FromPolygons(VS,FS); TU=BVHTree.FromPolygons(VB,FB); B=V[8583:9933].reshape(150,9,3).copy(); ce=np.array([0,nk0[1]-.008]); NZ=float(ARG.get('neckup',.017))
th=np.degrees(np.arctan2(B[:,1,0],B[:,1,1]-ce[1])); w=np.clip((128-abs(th))/45,0,1); w=w*w*(3-2*w); TQ=np.array([(top.matrix_world@v.co)[:] for v in top.data.vertices]); print('Q neck stations',int((w>0).sum()))
def rad(T,t,z):   # radius of the outer surface at angle t, height z
    d=np.array([np.sin(np.radians(t)),np.cos(np.radians(t)),0]); h=T.ray_cast(Vector((ce[0]+d[0]*.0,ce[1]+d[1]*.0,z)),Vector(d),.16); r=[]
    while h[0] is not None and len(r)<8: p=np.array(h[0]); r.append(np.linalg.norm(p[:2]-ce)); h=T.ray_cast(h[0]+Vector(d)*.0004,Vector(d),max(.001,.16-r[-1]))
    return max(r) if r else np.nan
def at(t,z,r): return np.array([ce[0]+r*np.sin(np.radians(t)),ce[1]+r*np.cos(np.radians(t)),z])
T1=np.zeros((150,3)); T2=T1.copy()
for k in range(150):
    if w[k]<=0: T1[k]=B[k,1]; T2[k]=B[k,7]; continue
    zt=nk0[2]+NZ-.010*np.clip((abs(th[k])-40)/60,0,1); r=max(np.nan_to_num(rad(TS,th[k],zt))+.0035,min(np.nan_to_num(rad(TU,th[k],zt-.005)),.085)+.001); r+=.0015; T1[k]=at(th[k],zt,r); T2[k]=at(th[k],zt-.018,max(r+.002,min(np.nan_to_num(rad(TU,th[k],zt-.018)),r+.028)+.004))
def ring(X,q,n):   # smooth along the ring, open part only where w>0
    for _ in range(n): Y=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4; X=np.where(q[:,None],Y,X)
    return X
T1=ring(T1,w>0,40); T2=ring(T2,w>0,40); NB_=B.copy(); un=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def frame(a,b,ringp): x=un(b-a); t=un(np.roll(ringp,-1,0)-np.roll(ringp,1,0)); n=un(np.cross(t,x)); t=np.cross(x,n); return x,t,n
F0=frame(B[:,1],B[:,7],B[:,1]); F1=frame(T1,T2,T1); print('Q frame turn',np.degrees(np.arccos(np.clip((F0[2]*F1[2]).sum(1),-1,1)))[w>.9].round(0)[::8])
def move(p,k,smax=9.): q=p-B[k,1]; l=[min(q@F0[0][k],smax),q@F0[1][k],q@F0[2][k]]; e=q-sum(a*F0[i][k] for i,a in enumerate(l)); return p+w[k]*(T1[k]+sum(a*F1[i][k] for i,a in enumerate(l))+e-p)
for k in range(150):
    for j in range(9): NB_[k,j]=move(B[k,j],k)
for _ in range(3):   # the band itself stays clear of the skin
    de=np.zeros(150)
    for k in np.nonzero(w>0)[0]:
        for j in range(9):
            co,nn,_i,d=TS.find_nearest(Vector(NB_[k,j]),.06)
            if co is not None: de[k]=max(de[k],(.0035 if 2<=j<=6 else .0015)-(NB_[k,j]-np.array(co))@np.array(nn))
    d1=np.array([max(de[(k+j)%150] for j in range(-6,7)) for k in range(150)]); d1=np.array([np.mean([d1[(k+j)%150] for j in range(-6,7)]) for k in range(150)]); NB_+=(d1*(w>0))[:,None,None]*F1[2][:,None,:]; print('Q neck band off skin max mm',(d1.max()*1000).round(1))
kb=KDTree(150); [kb.insert(B[k].mean(0),k) for k in range(150)]; kb.balance(); Vn=V.copy(); mv=0
for i in range(8583):
    L=kb.find_n(V[i],6); d=L[0][2]
    if d>.125: continue
    f=np.clip(1-(d-.022)/.10,0,1); f=f*f*(3-2*f); ww=np.array([1/(x[2]+.004)**2 for x in L]); Vn[i]=V[i]+f*(sum(a*(move(V[i],x[1],.03)-V[i]) for a,x in zip(ww,L))/ww.sum()); mv=max(mv,np.linalg.norm(Vn[i]-V[i]))
ix=[i for i in range(8583) if Vn[i][2]>nk0[2]-.20 and abs(Vn[i][0])<.20]; kk=KDTree(len(ix)); [kk.insert(Vn[i],a) for a,i in enumerate(ix)]; kk.balance(); NBR=[[x[1] for x in kk.find_range(Vn[i],.013)] for i in ix]
kn=KDTree(1350); [kn.insert(p,a) for a,p in enumerate(NB_.reshape(-1,3))]; kn.balance(); TG=[.0015+.0045*np.clip((kn.find(Vn[i])[2]-.004)/.022,0,1) for i in ix]
for rnd in range(4):   # the knit rests 6 mm above the skin
    D=np.zeros((len(ix),3))
    for a,i in enumerate(ix):
        co,nn,_,d=TS.find_nearest(Vector(Vn[i]),.06)
        if co is not None: h=(Vn[i]-np.array(co))@np.array(nn); D[a]=max(0,TG[a]-h)*np.array(nn)
    G=np.array([D[q].mean(0) for q in NBR]); G=np.array([G[q].mean(0) for q in NBR]); G*=np.clip(np.array(TG)/.006,.1,1)[:,None]; D=G if rnd<9 else np.where((np.linalg.norm(D,axis=1)>np.linalg.norm(G,axis=1))[:,None],D,G); Vn[ix]+=D; print('Q neck knit off skin, round',rnd,'max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
# the edge of the knit goes under the middle of the band all the way round, so that no gap opens
from collections import Counter
ec=Counter(tuple(sorted(e)) for f in me.polygons for e in f.edge_keys if max(e)<8583); bd={v for e,n_ in ec.items() if n_==1 for v in e}; kr=KDTree(150); [kr.insert(B[k].mean(0),k) for k in range(150)]; kr.balance(); sn=[]
un_=lambda i:max(kr.find_n(V[i],3),key=lambda x:-x[2])
for i in bd:
    _,k,d=un_(i)
    if d<.035 and w[k]>0: j=np.argmin(np.linalg.norm(NB_[:,4]-Vn[i],axis=1)); sn.append((i,(NB_[k,1]*.45+NB_[k,7]*.55-F1[2][k]*.0012-Vn[i])*min(1,w[k]*2)))
print('Q neck edge points',len(sn),'median/max mm',np.percentile([np.linalg.norm(x)*1000 for _,x in sn],[50,100]).round(1))
ks=KDTree(len(sn)); [ks.insert(Vn[i],a) for a,(i,_) in enumerate(sn)]; ks.balance(); Vm=Vn.copy(); sd=dict(sn)
for i in ix:
    if i in sd: Vm[i]=Vn[i]+sd[i]; continue
    L=ks.find_n(Vn[i],5); f=np.clip(1-L[0][2]/.045,0,1); f=f*f*(3-2*f)
    if f>0: ww=np.array([1/(x[2]+.003)**2 for x in L]); Vm[i]=Vn[i]+f*sum(a*sn[x[1]][1] for a,x in zip(ww,L))/ww.sum()
Vn=Vm
for a,i in enumerate(ix):   # no skin through it
    co,nn,_i,d=TS.find_nearest(Vector(Vn[i]),.06)
    if co is not None: Vn[i]+=max(0,min(TG[a],.004)-(Vn[i]-np.array(co))@np.array(nn))*np.array(nn)
Vn[8583:9933]=NB_.reshape(-1,3); print('Q neckline up, max mm',round(mv*1000,1),'back top z',NB_[:,1,2].max().round(4))
for i in np.nonzero(np.linalg.norm(Vn-V,axis=1)>1e-6)[0]: me.vertices[i].co=I@Vector(Vn[i])
MOVED=np.linalg.norm(Vn-V,axis=1); V=Vn
# weights as a matrix
def getw(o):
    nm=[g.name for g in o.vertex_groups]; W=np.zeros((len(o.data.vertices),len(nm)))
    for v in o.data.vertices:
        for x in v.groups: W[v.index,x.group]=x.weight
    return nm,W
def setw(o,nm,W,ix):
    for g in nm:
        if g not in o.vertex_groups: o.vertex_groups.new(name=g)
    for i in ix:
        w=W[i].copy(); k=np.argsort(-w)[:8]; s=w[k].sum()
        for g in list(o.data.vertices[i].groups): o.vertex_groups[g.group].remove([int(i)])
        for a in k:
            if w[a]/s>.002: o.vertex_groups[nm[a]].add([int(i)],float(w[a]/s),'REPLACE')
# skin weights near the neck
src=[]; names=[]
for o in(O['Body'],O['FaceHead']):
    nm,W=getw(o); print('Q weights',o.name,len(nm),(W.sum(1)>0).mean().round(2)); VV=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); src.append((VV,nm,W))
nk=J('neck_01'); cn,CW=getw(card); allb=sorted(set(cn)|{b for _,nm,W in src for i,b in enumerate(nm) if W[:,i].max()>0 and any(k in b for k in('neck','spine','clavicle','head'))}); ia={b:i for i,b in enumerate(allb)}
def lift(nm,W): X=np.zeros((len(W),len(allb))); [X.__setitem__((slice(None),ia[b]),W[:,i]) for i,b in enumerate(nm) if b in ia]; return X
SP=[];SW=[]
for VV,nm,W in src:
    q=(np.linalg.norm(VV-nk,axis=1)<.25)&(W.sum(1)>.5); SP.append(VV[q]); SW.append(lift(nm,W)[q])
SP=np.vstack(SP); SW=np.vstack(SW); SW/=np.maximum(SW.sum(1),1e-9)[:,None]; print('Q skin points',len(SP))
if len(SP):
    kd=KDTree(len(SP)); [kd.insert(p,i) for i,p in enumerate(SP)]; kd.balance()
    band=V[8583:9933]
    for o in(card,top):
        nm,W=getw(o); X=lift(nm,W); X/=np.maximum(X.sum(1),1e-9)[:,None]; Q=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); kb=KDTree(len(band)); [kb.insert(p,i) for i,p in enumerate(band)]; kb.balance(); ch=[]
        for i,p in enumerate(Q):
            d=kb.find(p)[2]; bk=np.clip((p[1]-(nk[1]-.05))/.05,0,1); f=np.clip(1-(d-.004)/.07,0,1)*bk
            if o is card and i<len(MOVED): f=max(f,np.clip((MOVED[i]-.003)/.015,0,1))
            if f<=0: continue
            L=kd.find_n(p,24); w=np.array([1/(x[2]+.01)**2 for x in L]); X[i]=X[i]*(1-f)+f*(w[:,None]*SW[[x[1] for x in L]]).sum(0)/w.sum(); ch.append(i)
        if o is card:   # the band: one weight for each section, even along the ring; the knit beside it takes the same weights
            C=X[8583:9933].reshape(150,9,-1).mean(1)
            for _ in range(160): C=(np.roll(C,1,0)+2*C+np.roll(C,-1,0))/4
            X[8583:9933]=np.repeat(C,9,0); ch=sorted(set(ch)|set(range(8583,9933))); kc=KDTree(150); BB=Q[8583:9933].reshape(150,9,3).mean(1); [kc.insert(p,i) for i,p in enumerate(BB)]; kc.balance()
            for i in range(8583):
                L=kc.find_n(Q[i],4); f=np.clip(1-(L[0][2]-.016)/.05,0,1)
                if f>0: ww=np.array([1/(x[2]+.004)**2 for x in L]); X[i]=X[i]*(1-f)+f*(ww[:,None]*C[[x[1] for x in L]]).sum(0)/ww.sum(); ch.append(i)
            ch=sorted(set(ch))
        setw(o,allb,X,ch); print('Q nape weights',o.name,len(ch))
# the top keeps 4 mm from the skin round the neck, so that no skin shows through it
F=[];VT=[]
for o in(O['Body'],O['FaceHead']):
    k=len(VT); VT+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons if o.name!='FaceHead' or 'Skin_Head_UI_LOD0' in o.data.materials[p.material_index].name]
T=BVHTree.FromPolygons(VT,F); Q=np.array([(top.matrix_world@v.co)[:] for v in top.data.vertices]); Iq=top.matrix_world.inverted(); ix=np.nonzero((np.linalg.norm(Q-nk,axis=1)<.16)&(Q[:,1]>nk[1]-.03))[0]; ix=ix if len(ix) else np.array([0]); D=np.zeros((len(ix),3))
for a,i in enumerate(ix):
    co,nn,_,d=T.find_nearest(Vector(Q[i]),.04)
    if co is None: continue
    s=(Q[i]-np.array(co))@np.array(nn)
    if s<.004: D[a]=(.004-s)*np.array(nn)
k2=KDTree(len(ix)); [k2.insert(Q[i],a) for a,i in enumerate(ix)]; k2.balance(); D0=D.copy()
for _ in range(3): D=np.array([D[[x[1] for x in k2.find_range(Q[i],.010)]].mean(0) for i in ix])
D=np.where((np.linalg.norm(D0,axis=1)>np.linalg.norm(D,axis=1))[:,None],D0,D); print('Q nape top pushed',int((np.linalg.norm(D0,axis=1)>0).sum()),'max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
for a,i in enumerate(ix): top.data.vertices[i].co=Iq@Vector(Q[i]+D[a])
# knit closer to the neck at the back
F=[];VT=[]
for o in(O['Body'],O['FaceHead'],top):
    k=len(VT); VT+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons if o.name!='FaceHead' or 'Skin_Head_UI_LOD0' in o.data.materials[p.material_index].name]
T=BVHTree.FromPolygons(VT,F); ix=np.nonzero((np.linalg.norm(V-nk,axis=1)<.17)&(V[:,1]>nk[1]-.05)&(V[:,2]>nk[2]-.12))[0]; D=np.zeros((len(ix),3)); gp=[]
for a,i in enumerate(ix):
    co,nn,_,d=T.find_nearest(Vector(V[i]),.08)
    if co is None: continue
    s=(V[i]-np.array(co))@np.array(nn); f=np.clip((V[i][1]-(nk[1]-.05))/.05,0,1)*np.clip(1-(np.linalg.norm(V[i]-nk)-.09)/.08,0,1)
    if s>0: gp.append(s)
    if s>.0045: D[a]=-(s-.0045)*f*np.array(nn)
    elif s<.0025: D[a]=min(.0025-s,.008)*np.array(nn)
k2=KDTree(len(ix)); [k2.insert(V[i],a) for a,i in enumerate(ix)]; k2.balance(); NB=[[x[1] for x in k2.find_range(V[i],.016)] for i in ix]
for _ in range(4): D=np.array([D[q].mean(0) for q in NB])
print('Q nape gap mm',np.percentile(np.array(gp)*1000,[10,50,90]).round(1),'moved max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
D*=0   # not necessary any more: step 1b puts the band on the neck
for a,i in enumerate(ix): me.vertices[i].co=I@Vector(V[i]+D[a])
# 3 softer armpit: blur the weights there
nm,W=getw(card); nb=[[] for _ in me.vertices]
for e in me.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
f=np.zeros(len(V))
for s,sg in(('l',1),('r',-1)): c=J('upperarm_'+s)+np.array([sg*.02,0,-.075]); f=np.maximum(f,np.clip(1.25-np.linalg.norm(V-c,axis=1)/.085,0,1))
q=np.nonzero(f>0)[0]
for _ in range(14):
    W2=W.copy()
    for i in q:
        if nb[i]: W2[i]=W[i]*(1-.6*f[i])+.6*f[i]*W[nb[i]].mean(0)
    W=W2
setw(card,nm,W,q); print('Q armpit',len(q)); me.update()
# 4 trousers fall straight
tm=tro.data; MT=tro.matrix_world; TI=MT.inverted(); X=np.array([(MT@v.co)[:] for v in tm.vertices]); zt,zh=.60,.10; Y=X.copy(); K=48
for sg in(1,-1):
    q=(X[:,0]*sg>.002)&(X[:,2]<zt+.02); cc=lambda z,h:(X[q&(abs(X[:,2]-z)<h)][:,:2].min(0)+X[q&(abs(X[:,2]-z)<h)][:,:2].max(0))/2; ct,ch=cc(zt,.015),cc(zh,.015)
    axis=lambda z:ct+(ch-ct)*np.clip((zt-z)/(zt-zh),0,1)[...,None]
    def prof(z,h):
        m=q&(abs(X[:,2]-z)<h); d=X[m][:,:2]-axis(X[m][:,2]); a=np.arctan2(d[:,1],d[:,0]); r=np.hypot(*d.T); o=np.argsort(a); g=np.linspace(-math.pi,math.pi,K,endpoint=False); R=np.array([r[np.argsort(abs((a-x+math.pi)%(2*math.pi)-math.pi))[:6]].max() for x in g]); 
        for _ in range(3): R=.5*R+.25*np.roll(R,1)+.25*np.roll(R,-1)
        return g,R
    g,Rt=prof(zt,.015); _,Rh=prof(zh,.015); m=np.nonzero(q&(X[:,2]<zt))[0]; d=X[m][:,:2]-axis(X[m][:,2]); a=np.arctan2(d[:,1],d[:,0]); r=np.hypot(*d.T); t=(zt-X[m][:,2])/(zt-zh); t=np.clip(t,0,1)
    f=lambda R:np.interp(a,np.r_[g,math.pi],np.r_[R,R[0]]); want=f(Rt)*(1-t)+f(Rh)*t; add=np.clip(want-r,0,.05); add*=np.clip(t/.08,0,1); print('Q leg',sg,'pushed max mm',(add.max()*1000).round(1)); Y[m,:2]+=d/np.maximum(r,1e-6)[:,None]*add[:,None]; Y[m,0]=sg*np.maximum(Y[m,0]*sg,.003)
# 4b no ledge at the upper thigh: on the outside, the front and the back the cloth falls in a straight line from the hip to the hem
zu=.74; X1=Y.copy()
for sg in(1,-1):
    q0=X1[:,0]*sg>.002; q=q0&(X1[:,2]<zt+.02); ct=(X1[q&(abs(X1[:,2]-zt)<.015)][:,:2].min(0)+X1[q&(abs(X1[:,2]-zt)<.015)][:,:2].max(0))/2; ch=(X1[q&(abs(X1[:,2]-zh)<.015)][:,:2].min(0)+X1[q&(abs(X1[:,2]-zh)<.015)][:,:2].max(0))/2
    ax=lambda z:ct+(ch-ct)*np.clip((zt-z)/(zt-zh),0,1)[...,None]
    def pr(z,h):
        m=q0&(abs(X1[:,2]-z)<h); d=X1[m][:,:2]-ax(X1[m][:,2]); a=np.arctan2(d[:,1],d[:,0]*sg); r=np.hypot(*d.T); g=np.linspace(-math.pi,math.pi,K,endpoint=False); R=np.array([np.sort(r[np.argsort(abs((a-x+math.pi)%(2*math.pi)-math.pi))[:6]])[-2] for x in g])
        for _ in range(5): R=.5*R+.25*np.roll(R,1)+.25*np.roll(R,-1)
        return g,R
    g,Ru=pr(zu,.015); _,Rh=pr(zh,.015); m=np.nonzero(q0&(X1[:,2]<zu)&(X1[:,2]>zh))[0]; d=X1[m][:,:2]-ax(X1[m][:,2]); a=np.arctan2(d[:,1],d[:,0]*sg); r=np.hypot(*d.T); t=(zu-X1[m][:,2])/(zu-zh); f=lambda R:np.interp(a,np.r_[g,math.pi],np.r_[R,R[0]])
    out=np.clip((1.95-abs(a))/.7,0,1); out=out*out*(3-2*out); add=np.clip(f(Ru)*(1-t)+f(Rh)*t-r,0,.035)*out*np.clip(t/.04,0,1); print('Q leg',sg,'ledge filled max mm',(add.max()*1000).round(1),'at z',X1[m][add.argmax(),2].round(2)); Y[m,:2]+=d/np.maximum(r,1e-6)[:,None]*add[:,None]
nb=[[] for _ in tm.vertices]
for e in tm.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
m=[i for i in range(len(X)) if .13<X[i,2]<zu+.02 and nb[i]]
for _ in range(6):
    Z=Y.copy()
    for i in m: Z[i,:2]=.5*Y[i,:2]+.5*Y[nb[i]].mean(0)[:2]
    Y=Z
for v,p in zip(tm.vertices,Y): v.co=TI@Vector(p)
tm.update(); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
