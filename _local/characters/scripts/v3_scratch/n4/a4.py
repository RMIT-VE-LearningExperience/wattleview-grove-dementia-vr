import json,numpy as np
D='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/d/'
K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
def mat(t):
    x,y,z,qx,qy,qz,qw,sx,sy,sz=t
    R=np.array([[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw)],[2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw)],[2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)]])
    M=np.eye(4); M[:3,:3]=R*np.array([sx,sy,sz]); M[:3,3]=[x,y,z]; return M
def ld(tag):
    J=json.load(open(D+tag+'.json')); X=np.fromfile(D+tag+'_X.f64','<f8').reshape(-1,3)
    W={i:{J['bones'][b]:w for b,w in ws} for i,ws in J['W']}
    return J,X,W
P=json.load(open(K+'n3/bt_v3k_R3N.json')); Cw=np.linalg.inv(mat(P['Body_comp']))
PR3=json.load(open(K+'n3/bt_v3k_R3.json')); Cw3=np.linalg.inv(mat(PR3['Body_comp']))
def pairs(JF,XF,JB,XB):
    sel=np.where(XB[:,2]>100)[0]; h={}
    for j in sel: h.setdefault(tuple(np.round(XB[j]/CELL).astype(int)),[]).append(j)
    S=[];T=[];Dd=[]
    for i in np.where(XF[:,2]>100)[0]:
        k=np.round(XF[i]/CELL).astype(int); best=None
        for dx in RG:
            for dy in RG:
                for dz in RG:
                    for j in h.get((k[0]+dx,k[1]+dy,k[2]+dz),[]):
                        d=np.linalg.norm(XF[i]-XB[j])
                        if d<TOL and (best is None or d<best[1]): best=(j,d)
        if best: S.append(i);T.append(best[0]);Dd.append(best[1])
    return np.array(S),np.array(T),np.array(Dd)
def skin(X,W,M):
    out=np.zeros(3)
    tot=0
    for b,w in W.items(): out+=w*(M[b]@np.r_[X,1])[:3]; tot+=w
    return out/tot if tot else X
out={}
import sys
TOL=float(sys.argv[2]) if len(sys.argv)>2 else 1e-3
CELL=max(0.01,TOL)
RG=(-1,0,1)
ONLY=sys.argv[1] if len(sys.argv)>1 else None
for name,(f,b,pose) in {'R3':('R3_Face','R3_Body','R3'),'R3N':('R3N_Face','R3N_Body','R3N'),'Maria':('MA_Face','MA_Body','map'),'FIX':('R3N_Face','FIX_Body','R3N')}.items():
    if ONLY and name!=ONLY: continue
    JF,XF,WF=ld(f); JB,XB,WB=ld(b)
    s,t,dd=pairs(JF,XF,JB,XB)
    # keep only pairs with weights both sides (z>100 sel)
    keep=[k for k in range(len(s)) if s[k] in WF and t[k] in WB]; s,t=s[keep],t[keep]
    com=[x for x in JB['bones'] if x in JF['ref']]
    rd=sorted([(np.linalg.norm(np.array(JF['ref'][x][:3])-np.array(JB['ref'][x][:3])),x) for x in com],reverse=True)
    # weight diff
    dw={}; tot=[]
    for a,c in zip(s,t):
        ks=set(WF[a])|set(WB[c]); tt=0
        for k in ks:
            v=WF[a].get(k,0)-WB[c].get(k,0); tt+=abs(v)
            if abs(v)>1e-3: dw.setdefault(k,[]).append(v)
        tot.append(tt)
    tot=np.array(tot)
    print('==',name,JF['src'].split('.')[-1],'pairs',len(s),'(z range %.1f..%.1f)'%(XF[s,2].min(),XF[s,2].max()))
    print('  ref diff Face-Body (cm) top:',[(round(d,3),x) for d,x in rd[:7]],' n>0.001:',sum(1 for d,x in rd if d>1e-3),'of',len(com))
    print('  sum|dw| per pair mean %.4f max %.4f; pairs with >0.01: %d'%(tot.mean(),tot.max(),(tot>0.01).sum()))
    print('  bones that differ:',[(k,len(v),round(float(np.abs(v).max()),4)) for k,v in sorted(dw.items(),key=lambda kv:-np.abs(kv[1]).max())[:12]])
    # pose
    if pose=='R3N': PP,C=P,Cw
    else: PP,C=PR3,Cw3
    MB={};MF={}
    for x in set(JB['bones']):
        if x not in PP['Body_pose']: continue
        pz=C@mat(PP['Body_pose'][x])
        if pose=='map':
            d=pz@np.linalg.inv(mat(PR3['Body_ref'][x]))   # R3 delta
            pz=d@mat(JB['ref'][x])
        MB[x]=pz@np.linalg.inv(mat(JB['ref'][x]))
        if x in JF['ref']: MF[x]=pz@np.linalg.inv(mat(JF['ref'][x]))
    def g(WFsel,MFsel):
        G=[]
        for a,c in zip(s,t):
            if not all(k in MFsel for k in WFsel(a)): G.append(np.nan); continue
            G.append(np.linalg.norm(skin(XF[a],WFsel(a),MFsel)-skin(XB[c],WB[c],MB)))
        return np.array(G)
    g0=g(lambda a:WF[a],MF)
    g1=g(lambda a:WB[t[list(s).index(a)]],MF)       # face gets body weights
    MFb=dict(MF); MFb.update({x:MB[x] for x in MB})   # face uses body ref (=same skin matrix)
    g2=g(lambda a:WF[a],MFb)
    g3=g(lambda a:WB[t[list(s).index(a)]],MFb)
    for lab,G in (('as is',g0),('weights Face<-Body',g1),('ref Face<-Body',g2),('both',g3)):
        print('  gap v3k f150 %-20s max %.4f mean %.4f'%(lab,np.nanmax(G),np.nanmean(G)))
    out[name]=dict(s=s,t=t,g0=g0)
    np.save(D+'pairs_%s.npy'%name,np.c_[s,t,XF[s],g0])
