"""posekit.py : offline pose tool of the photograph. Skin weights (Saved/star17/w_*.json) + take -> posed skin, sleeve and dress in the picture space, in about 10 ms; distance grids of his shirt trunk and of her dress."""
import sys,json,os; R0='/path/to/CharacterDesign/'; sys.path.insert(0,R0+'garments')
from posedrape import *
import numpy as np
sys.path.insert(0,R0+'motion'); from act import Rig
D0=R0+'Saved/star17/'
def mats(P,G):
    e=np.eye(3); M=np.stack([qr(G,np.broadcast_to(e[k],(len(G),3))) for k in range(3)],2); return np.concatenate([M,P[:,:,None]],2)
class Skin:
    def __init__(s,js,rig):
        J=json.load(open(js)); s.V=np.array(J['V'],float); s.F=np.array(J['T'],int); nm=[b[1] for b in J['B']]; k=[(i,rig.ix.get(nm[j],0),w) for i,W in enumerate(J['W']) for j,w in W]; k=np.array(k); s.W=csr_matrix((k[:,2],(k[:,0].astype(int),k[:,1].astype(int))),shape=(len(s.V),len(rig.N))); s.W=diags(1/np.maximum(np.asarray(s.W.sum(1)).ravel(),1e-9))@s.W
        ref={b[1]:np.array(b[2],float) for b in J['B']}; B=np.array([ref.get(n,[0,0,0,0,0,0,1.]) for n in rig.N]); s.ref=B; q=qn(B[:,3:]); MB=mats(B[:,:3],q); s.iR=MB[:,:,:3].transpose(0,2,1); s.ip=-np.einsum('nij,nj->ni',s.iR,B[:,:3])
    def pose(s,P,G,idx=None):
        M=mats(P,G); A=np.einsum('nij,njk->nik',M[:,:,:3],s.iR); o=np.einsum('nij,nj->ni',M[:,:,:3],s.ip)+M[:,:,3]; A=np.concatenate([A,o[:,:,None]],2).reshape(len(P),12); W=s.W if idx is None else s.W[idx]; V=s.V if idx is None else s.V[idx]; B=(W@A).reshape(-1,3,4); return np.einsum('nij,nj->ni',B[:,:,:3],V)+B[:,:,3]
