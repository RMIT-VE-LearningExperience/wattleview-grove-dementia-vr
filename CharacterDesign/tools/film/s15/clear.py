"""clear.py TAKE CLOTH.json [k=r] : air between the free arm and the side of the shirt over the full take (plain Python; Saved/star15/TAKE.npz, cloth from clothdump.py).
Prints for frames of the take: the smallest 3D distance and the smallest horizontal air seen from the front, at heights between sleeve hem and belt."""
import json,sys,os,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); from act import qr,qi,qm,qn
def pose(V,W,R,P,G,N):
    V=np.array(V); S=np.zeros_like(V); T=np.zeros(len(V)); used={}
    for i,w in enumerate(W):
        for b,x in w: used.setdefault(b,[]).append((i,x))
    for b,L in used.items():
        if b not in N or b not in R: continue
        i=np.array([a for a,_ in L]); x=np.array([a for _,a in L]); q=qn(qm(qn(G[N.index(b)]),qi(qn(R[b][3:])))); S[i]+=(P[N.index(b)]+qr(np.broadcast_to(q,(len(i),4)),V[i]-R[b][:3]))*x[:,None]; T[i]+=x
    return S/np.maximum(T,1e-6)[:,None]
def main(K,cloth,k='r',step=15):
    B=json.load(open(HERE+'../Saved/star15/w_body.json')); nm=[b[1] for b in B['B']]; R={b[1]:np.array(b[2]) for b in B['B']}; C=json.load(open(cloth)); z=np.load(HERE+'../Saved/star15/%s.npz'%K,allow_pickle=True); N=list(z['N'])
    arm=lambda w:sum(x for b,x in w if b.endswith('_'+k) or '_%s_'%k in b if any(q in b for q in('arm','hand','index','middle','ring','pinky','thumb','wrist')))
    BW=[[(nm[b],x) for b,x in w] for w in B['W']]; a=[i for i,w in enumerate(BW) if arm(w)>.6]; BV=np.array(B['V'])[a]; BW=[BW[i] for i in a]; CW=C['W']; isarm=np.array([arm(w) for w in CW]); CV=np.array(C['V']); sg=1 if k=='l' else -1; out=[]
    trunk=np.nonzero((isarm<.35)&(CV[:,0]*sg>5))[0]; slv=np.nonzero(isarm>.7)[0]
    for f in range(0,len(z['P']),step):
        P,G=z['P'][f],z['G'][f]; A=pose(BV,BW,R,P,G,N); T=pose(CV[trunk],[CW[i] for i in trunk],R,P,G,N); S=pose(CV[slv],[CW[i] for i in slv],R,P,G,N); hem=np.percentile(S[:,2],3); zb=P[N.index('spine_01')][2]; rows=[]
        for h in np.arange(hem-1,zb+2,-3.):
            t=T[abs(T[:,2]-h)<1.5]; m=A[abs(A[:,2]-h)<1.5]
            if len(t)<3 or len(m)<3: continue
            d=np.linalg.norm(m[:,None]-t[None],axis=-1).min(); rows.append((h,(m[:,0]*sg).min()-(t[:,0]*sg).max(),d))
        r=np.array(rows); out.append((f,r[:,1].min(),r[:,2].min(),r)); 
    print('frame  front air min  3D min | air at heights'); [print('%4d %6.1f %6.1f |'%(f,a,d),' '.join('%d:%.1f'%(h,x) for h,x,_ in r)) for f,a,d,r in out[::3]]; print('CLEAR',K,'smallest 3D %.2f cm, smallest front air %.2f cm'%(min(o[2] for o in out),min(o[1] for o in out)))
if __name__=='__main__': main(*sys.argv[1:4])
