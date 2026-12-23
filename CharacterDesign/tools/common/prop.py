"""prop.py TAG... : proportions and girths of a dumped character (/tmp/star3/TAG.json, rest pose) in cm and % of stature."""
import json,sys,numpy as np
def hull(q):
    p=sorted(map(tuple,q)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(p):
        r=[]
        for x in p:
            while len(r)>1 and cr(r[-2],r[-1],x)<=0: r.pop()
            r.append(x)
        return r[:-1]
    h=np.array(half(p)+half(p[::-1])); return np.linalg.norm(h-np.roll(h,1,0),axis=1).sum()
hl=np.linalg.norm
def per(P,c,n,half=1.1,r=99):
    n=n/hl(n); Q=P[(abs((P-c)@n)<half)]; u=np.cross(n,[.3,.9,.1]); u/=hl(u); v=np.cross(n,u); q=np.c_[(Q-c)@u,(Q-c)@v]; q=q[hl(q,axis=1)<r]
    if len(q)<8: return float('nan')
    return hull(q)
rows=[]
for t in sys.argv[1:]:
    d=json.load(open(f'/tmp/star3/{t}.json')); B=np.array(d['Body']); F=np.array(d['Face']); b={k:np.array(v[:3]) for k,v in d['bones'].items()}
    A=np.vstack([B,F]); z0=B[:,2].min(); H=F[:,2].max()-z0; R=dict(H=H)
    fy=np.sign(b['ball_l'][1]-b['foot_l'][1])
    m=F[abs(F[:,0])<.6]; m=m[m[:,2]>b['head'][2]-8]; y=m[:,1]*fy
    # chin: lowest front point: scan from lips down where the front profile falls back by >1.5cm
    zs=np.arange(b['head'][2]+6,b['head'][2]-8,-.25); pr=[y[abs(m[:,2]-z)<.5].max() if (abs(m[:,2]-z)<.5).any() else -9 for z in zs]; k=next(i for i in range(8,len(pr)) if pr[i]<max(pr[max(0,i-10):i])-1.2); chin=zs[k]
    R['head']=F[:,2].max()-chin; R['H/head']=H/R['head']
    s='l'; sh,el,wr=b['upperarm_l'],b['lowerarm_l'],b['hand_l']; dv=(b['middle_03_l']-wr); dv/=hl(dv); P=B[hl(B-wr,axis=1)<30]; hand=((P-wr)@dv).max()
    R['uarm']=hl(el-sh); R['farm']=hl(wr-el); R['hand']=hand; R['arm']=R['uarm']+R['farm']+hand; R['shJ_z']=sh[2]-z0; R['span']=2*(R['arm']+abs(sh[0])); R['shJw']=2*abs(sh[0]); R['hipJ_z']=b['thigh_l'][2]-z0
    # fingertip height when the arm hangs straight (joint) and its place between hip joint and knee
    tip=R['shJ_z']-R['arm']; kn=b['calf_l'][2]-z0; R['tip%thigh']=100*(R['hipJ_z']-tip)/(R['hipJ_z']-kn); R['knee']=kn
    R['g_uarm']=per(B,(sh+el)/2,el-sh,r=9); R['g_farm']=per(B,el+(wr-el)*.22,wr-el,r=9); R['g_wrist']=per(B,wr,wr-el,r=6)
    T=B[~((abs(B[:,0])>abs(sh[0])-1)&(B[:,2]>b['thigh_l'][2]-25))]; z=np.array([0,0,1.]); c=lambda q:np.array([0,0,q+z0])
    tor={q:per(T,c(q),z,.8,40) for q in np.arange(.46*H,.78*H,1)}; g=lambda a,e,f:f(v for q,v in tor.items() if a*H<q<e*H)
    R['bust']=g(.68,.76,max); R['waist']=g(.58,.68,min); R['hip']=g(.47,.56,max)
    L=B[B[:,0]>0]; R['thigh']=per(L,np.array([b['thigh_l'][0],b['thigh_l'][1],.43*H+z0]),z,.8,14); R['calf']=max(per(L,np.array([b['calf_l'][0],b['calf_l'][1],q*H+z0]),z,.8,12) for q in(.18,.2,.22))
    q=T[abs(T[:,2]-z0-R['hipJ_z'])<3]; R['hipw']=q[:,0].max()-q[:,0].min()
    rows.append((t,R))
K=list(rows[0][1]); print('%-9s'%'',*['%9s'%t[:9] for t,_ in rows])
for k in K: print('%-9s'%k,*['%9.1f'%r[k] if k in('H','H/head','tip%thigh') or k[0:2]=='g_' or k in('bust','waist','hip','thigh','calf') else '%5.1f/%3.0f'%(r[k],1000*r[k]/r['H']) for _,r in rows])
