import sys,json,time; sys.path.insert(0,'.')
from run_h import *
from ev2 import *
p=dict(P0); p.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
WRITE=len(sys.argv)>2 and sys.argv[2]=='write'
src=locf(REF); loc,tl,cs0,info=build(p); T=info['T']; FQ=info['FQ']
OFF={b:qmul(qinv(src[b][3:7]),loc[b][3:7]) for b in N if np.abs(qmul(qinv(src[b][3:7]),loc[b][3:7])[:3]).max()>1e-7}
HEAD_KEYS=[(0.0,{"head":{"flex":4},"neck_02":{"flex":2}}),(2.0,{"head":{"flex":4},"neck_02":{"flex":2}}),(3.5,{"head":{"flex":0},"neck_02":{"flex":0}}),(8.5,{"head":{"flex":0},"neck_02":{"flex":0}}),(10.0,{"head":{"flex":1,"turn":-12},"neck_02":{"turn":-5}}),(99.0,{"head":{"flex":1,"turn":-12},"neck_02":{"turn":-5}})]
def sm(x): return x*x*(3-2*x)
def head_at(sec):
    for (t0,a),(t1,b) in zip(HEAD_KEYS,HEAD_KEYS[1:]):
        if t0<=sec<=t1:
            w=sm((sec-t0)/(t1-t0)); o={}
            for bn in set(a)|set(b):
                da,db=a.get(bn,{}),b.get(bn,{}); o[bn]={k:da.get(k,0)*(1-w)+db.get(k,0)*w for k in set(da)|set(db)}
            return o
    return {}
HS=0.94
def frame_pose(k):
    idx=k%227; lo=locf(idx)
    for b,o in OFF.items(): lo[b][3:7]=nq(qmul(lo[b][3:7],o))
    lo['pelvis'][:3]+=tl
    c=fk(lo)
    for s in 'lr':
        c=leg_ik(lo,c,s,T[s])
        for fb in ('foot_'+s,'ball_'+s): c=set_world_rot(lo,c,fb,FQ[fb])
    hk=head_at(k/30.0); f,l=frame(c)
    for bn in ('neck_02','head'):
        if bn in hk:
            d=hk[bn]; R=qmul(aa(UP,d.get('turn',0)),aa(-l,d.get('flex',0)))
            rotsub(lo,c,bn,R); c=fk(lo)
    return lo,idx
NOUT=391; keys=np.zeros((NOUT,len(N),10)); mets=[]; feet=[]
t0=time.time()
for k in range(NOUT):
    lo,idx=frame_pose(k)
    for j,b in enumerate(N):
        v=lo[b].copy(); v[:3]=F[idx,j,:3]-TFIX.get(b,np.zeros(3))
        if b=='pelvis': v[:3]+=tl
        if b=='head': v[7:]=HS
        keys[k,j]=v
    lo2={b:x.copy() for b,x in lo.items()}; lo2['head'][7:]=HS
    c=fk(lo2); feet.append([np.r_[P(c,'foot_l'),P(c,'ball_l'),P(c,'foot_r'),P(c,'ball_r')]])
    if k%5==0 or k==150:
        m,cs,S=ev3(lo2); m['k']=k; mets.append(m)
feet=np.array(feet)[:,0]
slide=np.abs(feet-feet[150]).max(0)
print('time',round(time.time()-t0,1),'foot slide max cm',slide.round(3).max())
KK=[k for k in KEYS]+['trunk']
for kk in KEYS:
    v=np.array([m[kk] for m in mets]); f150=[m[kk] for m in mets if m['k']==150][0]
    print('%-20s f150 %7.2f  min %7.2f max %7.2f'%(kk,f150,v.min(),v.max()))
json.dump({'p':p,'mets':[{k:float(v) for k,v in m.items()} for m in mets],'slide':float(slide.max())},open('gen_h_out.json','w'))
if WRITE:
    np.save('keys_v3h.npy',keys)
    json.dump({'names':N,'k':np.round(keys,6).tolist()},open('keys_v3h.json','w'))
    print('written')
