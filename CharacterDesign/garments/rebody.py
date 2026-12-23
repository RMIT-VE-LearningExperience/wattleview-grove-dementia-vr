"""rebody.py: Blender -b --factory-startup -P rebody.py -- IN.blend OLD.json NEW.json OUT.blend [THROATPREFIX] : move finished clothes from one body to another body of the same person type.
OLD / NEW = bodyio.dump() of the two bodies (same points, cm, Unreal axes: y is mirrored against the blend).
Cloth points follow the nearest skin points (smooth offset). Small parts (buttons, letters, buckle, badge card) and each shoe move as one stiff piece. The skeleton gets the joints of the new body.
env SHAPE = 1 cuts the cloth to the body outline (ringcut.py), LEG = part of the leg looseness that stays (1 = as before), TORSO = the same for the shirt between chest and belt"""
import bpy,sys,os,json,numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.kdtree import KDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; E=lambda k,d:float(os.environ.get(k,d)); MY=np.array([1,-1,1.])
a,b=(json.load(open(p)) for p in A[1:3]); P0=np.vstack([np.array(a['Body']),np.array(a['Face'])])*MY; P1=np.vstack([np.array(b['Body']),np.array(b['Face'])])*MY; D=P1-P0
keep=np.ones(len(P0),bool); keep[len(a['Body']):]=np.array(a['Face'])[:,2]<np.array(a['Face'])[:,2].max()-26   # of the head part only the neck
ID=np.nonzero(keep)[0]; J=a['bones']; crotch=J['thigh_l'][2]-10
def tree(sel):
    k=KDTree(len(sel)); [k.insert(P0[i],int(i)) for i in sel]; k.balance(); return k
arm_x=abs(J['upperarm_l'][0]); isarm=np.zeros(len(P0),bool)
for s in(1,-1):   # arm points: nearer to the arm line than to the trunk
    p=np.array(J['upperarm_l'][:3])*MY*[s*np.sign(J['upperarm_l'][0]),1,1]; q=np.array(J['hand_l'][:3])*MY*[s*np.sign(J['hand_l'][0]),1,1]; d=q-p; t=((P0-p)@d)/(d@d); isarm|=(t>.12)&(np.linalg.norm(P0-p-np.clip(t,0,1.4)[:,None]*d,axis=1)<9)&(P0[:,0]*s>0)
T_all=tree(ID); T_body=tree([i for i in ID if not isarm[i]]); T_l=tree([i for i in ID if P0[i,0]>0 and P0[i,2]<crotch+6 and not isarm[i]]); T_r=tree([i for i in ID if P0[i,0]<0 and P0[i,2]<crotch+6 and not isarm[i]])
def field(p,t,n=40):
    L=t.find_n(p,n); d=np.array([x[2] for x in L]); i=[x[1] for x in L]; s=max(d[0]+1.2,1.5); w=np.exp(-((d-d[0])/s)**2); w/=w.sum(); return w@D[i],w@P0[i]
def sim(X,Y,scale=True):
    x,y=X.mean(0),Y.mean(0); U,S,Vt=np.linalg.svd((X-x).T@(Y-y)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt); s=S.sum()/((X-x)**2).sum() if scale else 1.; return lambda V:(V-x)@R*s+y,s
def islands(me):
    N=len(me.vertices); p=list(range(N))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for e in me.edges: p[f(e.vertices[0])]=f(e.vertices[1])
    C={}; [C.setdefault(f(i),[]).append(i) for i in range(N)]; return list(C.values())
# body and head for pictures and checks: nearest old point
for n in('Body','FaceHead'):
    o=O[n]; mi=o.matrix_world.inverted(); K=KDTree(len(P0)); [K.insert(p,i) for i,p in enumerate(P0)]; K.balance()
    for v in o.data.vertices: p=np.array(o.matrix_world@v.co)*100; q=K.find(p); v.co=mi@Vector((p+D[q[1]])/100)
    o.data.update()
from mathutils.bvhtree import BVHTree
_v=[];_f=[]
for n in('Body','FaceHead'):
    o=O[n]; k0=len(_v); _v+=[tuple((o.matrix_world@v.co)*100) for v in o.data.vertices]; _f+=[tuple(k0+i for i in q.vertices) for q in o.data.polygons if n=='Body' or max(o.data.vertices[i].co.z for i in q.vertices)<b['bones']['head'][2]/100-.01]
SK=BVHTree.FromPolygons(_v,_f)
def gaps(U):
    s=np.zeros(len(U)); n=np.zeros_like(U)
    for i,p in enumerate(U):
        h=SK.find_nearest(p); d=Vector(p)-h[0]; s[i]=d.length*(1 if d.dot(h[1])>=0 else -1); n[i]=h[1] if d.length<.6 or s[i]<0 else d.normalized()
    return s,n
def near(U,act,r):
    k=KDTree(len(act)); [k.insert(U[i],int(i)) for i in act]; k.balance(); return {int(i):[(x[1],x[2]) for x in k.find_range(U[i],r)] for i in act}
def tailor(U,g,armw,gap_only=False):
    """take away the extra looseness, then keep a smallest gap to the skin"""
    z=U[:,2]; NJ=b['bones']; cr=NJ['thigh_l'][2]-10; s,n=gaps(U); k=np.zeros(len(U)); base=1.2
    if g=='Trousers': k=(1-E('LEG',1))*np.clip((cr+10-z)/20,0,1); base=1.3
    if g in('Polo','Shirt'): k=(1-E('TORSO',1))*np.clip((NJ['spine_04'][2]+6-z)/14,0,1)*np.clip(1-armw*4,0,1); base=1.0
    if gap_only: k[:]=0
    act=np.nonzero(k>0)[0]
    if len(act):
        R=near(U,act,2.5); d=-n*(np.maximum(s-base,0)*k*(s>0))[:,None]; M=np.zeros_like(U)
        for i in act: j=[x[0] for x in R[i]]; w=np.exp(-(np.array([x[1] for x in R[i]])/1.4)**2); M[i]=(w@d[j])/w.sum()
        U=U+M; print('Q',g,'looseness taken away: max %.2f cm'%np.linalg.norm(M,axis=1).max())
    G=E('GAP',.35)
    for it in range(4):
        s,n=gaps(U); need=np.where(s>-4,np.maximum(G-s,0),0)
        if g in('Polo','Shirt'): need*=(z<NJ['neck_01'][2]-3)   # the throat has its own correction
        if g=='Trousers': need*=(z<cr+24)|(s<0)
        if (need>.08).sum()==0: break
        act=np.nonzero(need>.02)[0]; k=KDTree(len(act)); [k.insert(U[i],int(i)) for i in act]; k.balance(); P=np.zeros_like(U)
        for i in range(len(U)):
            q=k.find_range(U[i],3.0)
            if q: a=np.array([need[x[1]]*(.5+.5*np.cos(np.pi*x[2]/3)) for x in q]); v=a@n[[x[1] for x in q]]; P[i]=v/(np.linalg.norm(v)+1e-9)*a.max()
        U=U+P
    s,_=gaps(U); print('Q',g,'in the skin after',int(((s<-.05)&(s>-4)).sum()),'rounds',it+1); return U
def ring_shape(U,g,armw):
    """env SHAPE=1: cut the cloth to the body. Every height gets the outline of the skin (convex, as cloth lies) plus a set ease; the folds of the cloth stay on top. Trousers get a pressed crease"""
    if E('SHAPE',0)<=0: return U
    import ringcut; ringcut.SMOOTH=smooth; ringcut.MAIN=np.zeros(len(U),bool); ringcut.MAIN[max(islands(me),key=len)]=True; ec={}; [ec.__setitem__(k,ec.get(k,0)+1) for q in me.polygons for k in q.edge_keys]; ringcut.EDGE=np.zeros(len(U),bool); ringcut.EDGE[[i for k,n in ec.items() if n==1 for i in k]]=True
    from ringcut import cut
    return ringcut.wrinkle(cut(U,g,armw,P1,isarm,b['bones'],E),g,armw,b['bones'],E)
PM=None
for o in sorted([o for o in O if o.type=='MESH' and o.name.startswith(('David_','Enzo_'))],key=lambda o:o.name.endswith('Badge')):
    me=o.data; V=np.array([v.co for v in me.vertices])*100; g=o.name.split('_')[1]
    if len(A)>4 and os.path.exists(A[4]+g+'.json'):
        j=json.load(open(A[4]+g+'.json')); assert j['n']==len(V),(g,j['n'],len(V));
        for i,x,y,z in j['off']: V[i]+=np.array([x,y,z])*MY   # saved in Unreal axes
        print('Q',g,'throat offset',len(j['off']))
    U=V.copy()
    if g=='Shoes':
        for s in(1,-1):
            f=(P0[:,2]<9)&(P0[:,0]*s>0)&~isarm; go,k=sim(P0[f],P1[f]); m=V[:,0]*s>0; U[m]=go(V[m]); print('Q shoe scale %.3f'%k)
    elif g=='Badge':
        L=islands(me)
        F=np.array([field(p,T_body)[0] for p in V]); low=[i for q in L for i in q if V[q].mean(0)[2]<130 and 'x']; c=F[low].mean(0); chest=field(np.array([0,V[low][:,1].min()+6,V[low][:,2].mean()]),T_body,120)[0]; zt=V[:,2].max(); z0=max(V[i][2] for i in low)
        t=np.clip((V[:,2]-z0)/14,0,1); t=t*t*(3-2*t)
        if PM:   # the band follows the shirt that it lies on
            for i,p in enumerate(V):
                L=PM[0].find_n(p,40); w=np.exp(-(np.array([x[2] for x in L])/2.2)**2)+1e-9; F[i]=(w@PM[1][[x[1] for x in L]])/w.sum()
        U=V+F*t[:,None]+chest*(1-t)[:,None]
        if PM:   # keep the band at least .15 cm in front of the shirt cloth (not the collar)
            po=O['David_Polo'] if 'David_Polo' in O else O['Enzo_Polo']; pm=po.data; nm=[m.name if m else '' for m in pm.materials]; T=BVHTree.FromPolygons([v.co*100 for v in pm.vertices],[tuple(q.vertices) for q in pm.polygons if nm[q.material_index].split('.')[0]=='M_polo'])
            band=[i for q in islands(me) if np.ptp(V[q],axis=0).max()>15 for i in q]
            for it in range(3):
                P=np.zeros_like(U); H=[(i,T.find_nearest(U[i],6)) for i in band]; need={i:(max(.12+(E('BAND',.15)-.12)*min(max((b['bones']['neck_01'][2]-9-U[i][2])/9,0),1)-(Vector(U[i])-h[0]).dot(h[1]),0),np.array(h[1])) for i,h in H if h[0] is not None and abs((Vector(U[i])-h[0]).dot(h[1]))<1.5}
                bad=[i for i in need if need[i][0]>.01]; print('Q band points too near the shirt',len(bad),'of',len(band))
                if not bad: break
                K2=KDTree(len(bad)); [K2.insert(U[i],i) for i in bad]; K2.balance()
                for i in band:
                    q=K2.find_range(U[i],2.); 
                    if q: a=np.array([need[x[1]][0]*(.5+.5*np.cos(np.pi*x[2]/2)) for x in q]); k=int(a.argmax()); P[i]=need[q[k][1]][1]*a[k]
                U=U+P
    else:
        F=np.zeros_like(V); N0=np.zeros_like(V); vg={x.index:x.name for x in o.vertex_groups}; armw=np.array([sum(q.weight for q in v.groups if any(k in vg[q.group] for k in('upperarm','lowerarm','hand'))) for v in me.vertices])
        for i,p in enumerate(V):
            if g=='Trousers': t=(T_l if p[0]>0 else T_r) if p[2]<crotch-3 else T_body
            else: t=T_all if armw[i]>.45 else T_body
            F[i],N0[i]=field(p,t)
        nb=[[] for _ in V]; [(nb[x].append(y),nb[y].append(x)) for x,y in (e.vertices for e in me.edges)]
        ei=np.array([e.vertices[:] for e in me.edges]); dg=np.maximum(np.bincount(ei.ravel(),minlength=len(V)),1)[:,None]
        def smooth(X,n):
            for _ in range(n):
                S=np.zeros_like(X); np.add.at(S,ei[:,0],X[ei[:,1]]); np.add.at(S,ei[:,1],X[ei[:,0]]); X=.5*X+.5*S/dg
            return X
        F=smooth(F,30); gap=V-N0
        U=tailor(V+F,g,armw)
        U=ring_shape(U,g,armw)
        if E('SHAPE',0)>0: U=tailor(U,g,armw,True)
        if E('SHAPE',0)>0 and g=='Trousers': from ringcut import flat_front; U=flat_front(U,b['bones'],E('RISE',0),E('CROTCH',0))
        if g in('Polo','Shirt'):   # collar, neck opening and shoulder tops move together: one soft field, no local steps
            zn=b['bones']['neck_01'][2]; r=np.clip((U[:,2]-(zn-15))/7,0,1); r=r*r*(3-2*r)*np.clip(1-armw*4,0,1); act=np.nonzero(r>0)[0]; K=KDTree(len(V)); [K.insert(p,i) for i,p in enumerate(V)]; K.balance(); M=U-V; S=M.copy()
            for i in act: L=K.find_range(V[i],4.5); w=np.exp(-(np.array([x[2] for x in L])/2.2)**2); S[i]=(w@M[[x[1] for x in L]])/w.sum()
            U=V+M*(1-r)[:,None]+S*r[:,None]; PM=(K,U-V)
        IS=islands(me); big=[i for q in IS if (V[q].max(0)-V[q].min(0)).max()>=6.5 for i in q]; BK=KDTree(len(big)); [BK.insert(V[i],int(i)) for i in big]; BK.balance()
        for q in IS:   # stiff small parts
            s=V[q].max(0)-V[q].min(0)
            if g in('Polo','Shirt') and s.max()<6.5:   # letters and buttons follow the cloth beside them, .04 cm more outside
                c=V[q].mean(0); L=BK.find_n(c,14); d=np.array([x[2] for x in L]); j=[x[1] for x in L]; w=np.exp(-(d/(d[0]+1.))**2); w/=w.sum(); m=w@(U[j]-V[j]); h=SK.find_nearest(c+m); n=np.array((Vector(c+m)-h[0]).normalized()); U[q]=V[q]+m+n*.04; continue
            if s.max()<6.5: U[q]=V[q]+(F[q].mean(0) if E('SHAPE',0)<=0 else (lambda c,L:(lambda w:(w@(U[[x[1] for x in L]]-V[[x[1] for x in L]]))/w.sum())(np.exp(-(np.array([x[2] for x in L])/(L[0][2]+.4))**2)))(0,BK.find_n(V[q].mean(0),10))) if s.max()<1.5 else sim(V[q],U[q],False)[0](V[q])
    me.vertices.foreach_set('co',(U/100).astype(np.float32).ravel()); me.update(); m=np.linalg.norm(U-V,axis=1); print('Q',g,'moved cm mean %.2f max %.2f'%(m.mean(),m.max()),'box',U.min(0).round(1),U.max(0).round(1))
# movement: seam strips, stitches and the lanyard take the skin weights of the shirt point below them, so that they cannot lift or sink when he moves
def bind_to_shirt():
    po=[o for o in O if o.type=='MESH' and o.name.endswith(('_Polo','_Shirt'))]
    if not po or E('SHAPE',0)<=0: return
    po=po[0]; pm=po.data; IS=sorted(islands(pm),key=len); main=set(IS[-1]); F=[tuple(q.vertices) for q in pm.polygons if q.vertices[0] in main]; X=[v.co.copy() for v in pm.vertices]; T=BVHTree.FromPolygons(X,F); vn=[g.name for g in po.vertex_groups]; W=[{vn[g.group]:g.weight for g in v.groups} for v in pm.vertices]
    def at(p):
        h=T.find_nearest(p); f=F[h[2]]; w=np.array([1/((X[i]-h[0]).length+1e-4)**2 for i in f]); w/=w.sum(); R={}
        for i,a in zip(f,w):
            for n,b_ in W[i].items(): R[n]=R.get(n,0)+a*b_
        return R
    def put(o,i,R):
        for g in o.vertex_groups: g.remove([i])
        for n,w in R.items():
            if w>1e-3: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i],w,'REPLACE')
    n=0; ei=lambda q:pm.materials[[f for f in pm.polygons if f.vertices[0] in q][0].material_index].name
    V=np.array([v.co for v in pm.vertices])*100
    for q in IS[:-1]:
        s=np.ptp(V[q],axis=0).max(); c=V[q].mean(0)
        if s>6 and len(q)<90 and abs(c[0])>8: 
            top=.13 if 'stitch' in ei(set(q)) else .08
            for i in q:
                put(po,i,at(X[i])); n+=1; h=T.find_nearest(X[i]); d=(X[i]-h[0]).dot(h[1])*100
                if abs(d)>top or d<.03: pm.vertices[i].co=h[0]+h[1]*top/100   # strips lie flat on the shirt
    pm.update(); ba=O.get('David_Badge')
    if ba:
        bm=ba.data; B=np.array([v.co for v in bm.vertices])*100
        for q in islands(bm):
            if np.ptp(B[q],axis=0).max()>15:
                for i in q: put(ba,i,at(bm.vertices[i].co)); n+=1
    print('Q bound to the shirt',n,'points')
bind_to_shirt()
# skeleton
ar=[o for o in O if o.type=='ARMATURE'][0]; bpy.context.view_layer.objects.active=ar; [x.select_set(x==ar) for x in O]; bpy.ops.object.mode_set(mode='EDIT'); EB=ar.data.edit_bones; new={}
def q(v): return Quaternion((v[6],v[3],v[4],v[5])).to_matrix()
S=Matrix.Diagonal((1,-1,1)); mw=ar.matrix_world.to_3x3(); miss=[]
for e in EB:
    if e.name not in J or e.name not in b['bones']: miss.append(e.name); continue
    r=S@(q(b['bones'][e.name])@q(J[e.name]).transposed())@S; d=(np.array(b['bones'][e.name][:3])-np.array(J[e.name][:3]))*MY/100; new[e.name]=(e.head+mw.inverted()@Vector(d),(mw.inverted()@r@mw)@(e.tail-e.head),(mw.inverted()@r@mw)@e.z_axis)
for e in EB: e.use_connect=False
for e in EB:
    if e.name in new: h,t,z=new[e.name]; e.head=h; e.tail=h+t; e.align_roll(z)
bpy.ops.object.mode_set(mode='OBJECT'); print('Q bones',len(new),'not in the dump',miss[:5]); bpy.ops.wm.save_as_mainfile(filepath=A[3],copy=True); print('Q SAVED',A[3])
