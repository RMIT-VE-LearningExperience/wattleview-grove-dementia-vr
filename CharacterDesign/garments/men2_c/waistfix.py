"""waistfix.py IN_TROUSERS OUT_TROUSERS [IN_POLO OUT_POLO] : a belt is stiff. Belt, buckle, loops, waistband and the tucked shirt hem follow the pelvis only; the change to the old weights is soft (env DN cm below the belt, UP cm above it). The posed (approved) form does not move. Read from the backup, run once."""
import sys,os; sys.path.insert(0,'.'); from tailor import *
b=Body('david')
DN=float(os.environ.get('DN',14))/100; UP=float(os.environ.get('UP',11))/100; A=sys.argv[1:]
d=dict(np.load(A[0],allow_pickle=True)); V=b.skin(d['R'],d['W'],1.); p=d['part']; pel=[str(x) for x in d['bones']].index('pelvis'); q=V[p=='belt']; c=q[:,:2].mean(0); ang=lambda v:np.degrees(np.arctan2(v[:,1]-c[1],v[:,0]-c[0]))%360
ba=(ang(q)/5).astype(int)%72; lo=np.array([q[ba==i,2].min() for i in range(72)]); hi=np.array([q[ba==i,2].max() for i in range(72)]); f=lambda T,v:np.interp(ang(v),np.arange(-1,74)*5+2.5-0,np.r_[T[-1],T,T[:2]])
st=lambda x:x*x*x*(x*(6*x-15)+10); print('Q belt height %.1f..%.1f cm'%(lo.min()*100,hi.max()*100))
def fix(d,V,k,name):
    W=d['W'].copy(); P=np.zeros(W.shape[1]); P[pel]=1; W=top4(W*(1-k)[:,None]+P*k[:,None]); d['R']=b.unskin(V,W,1.); d['W']=W.astype(d['W'].dtype); print('Q',name,'posed error mm %.4f'%(abs(b.skin(d['R'],W,1.)-V).max()*1000),'full',(k>.999).sum(),'soft',((k>0)&(k<=.999)).sum()); return d
k=1-st(np.clip((f(lo,V)-.004-V[:,2])/DN,0,1)); k[np.isin(p,['belt','belt_stitch','buckle','keeper','loop','waistband'])]=1; np.savez(A[1],**fix(d,V,k,'trousers'))
if len(A)>2:
    from scipy.sparse import coo_matrix,diags
    d=dict(np.load(A[2],allow_pickle=True)); V=b.skin(d['R'],d['W'],1.); W=d['W'].astype(float); th=[i for i,x in enumerate(d['bones']) if str(x).startswith(('thigh','calf'))]; W[:,pel]+=W[:,th].sum(1); W[:,th]=0
    # a shirt does not follow the legs; the weights of the lower half are made even along the cloth (this gave a sharp fold line on the stomach)
    T=tris(d['F']); E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); n=len(V); G=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); G.data[:]=1; deg=np.asarray(G.sum(1)).ravel(); r=np.where((V[:,2]<1.24)&(d['part']=='cloth')&(deg>0),np.clip((1.24-V[:,2])/.06,0,1),0)[:,None]; G=diags(1/np.maximum(deg,1))@G
    for _ in range(int(os.environ.get('IT',30))): W=W*(1-.6*r)+(G@W)*.6*r
    d['W']=top4(W); d['R']=b.unskin(V,d['W'],1.); assert [str(x) for x in d['bones']].index('pelvis')==pel; k=1-st(np.clip((V[:,2]-f(hi,V)-.004)/UP,0,1)); np.savez(A[3],**fix(d,V,k,'polo'))
