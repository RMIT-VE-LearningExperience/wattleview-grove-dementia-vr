# pose.py POLO.npz(or -) OUT.npz FRAMES : poses the polo, badge, body, head of David at live frames
import sys; sys.argv,A=[sys.argv[0]],sys.argv[1:]; R='/path/to/CharacterDesign/'; sys.path[:0]=[R+'garments']
import numpy as np, json; import posedrape as pd; from scipy.sparse import csr_matrix
D=np.load(R+'Saved/star15/drape/david.npz',allow_pickle=True); S=np.load(A[0],allow_pickle=True); L=json.load(open(R+'Saved/star15/drape/david_live.json')); print('live frames',list(L['D'])[:40]); O={}
for k,f in enumerate(A[2].split(',')):
    sk=pd.Skel('david','David_R2_skel',int(f)); M=sk.mats(1.); T={n:pd.Part(D,n,sk) for n in('Body','FaceHead','David_Polo','David_Badge')}; pd.neck(T['FaceHead'],T['Body'],sk)
    for n,p in T.items():
        if n+'.V' in S.files: p.V=S[n+'.V']*pd.MY
        if n+'.w8' in S.files: ix=np.vectorize(lambda b:sk.ix[str(b)])(S[n+'.b8']); w=S[n+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N)))
        O[f'{n}.{k}']=p.pose(M)*pd.MY; O[n+'.F']=p.F[:,::-1]; O[n+'.Fm']=p.Fm; O[n+'.m']=np.array(p.mat)
import os
if os.environ.get('TRUE'):
    sys.path.insert(0,R+'motion'); from truth import T as TT
    for k,f in enumerate(A[2].split(',')):
        for n in('Body','FaceHead'): v,F=TT(os.environ['TRUE'],n,int(f)); O[f'{n}.{k}']=v*pd.MY; O[n+'.F']=F; O[n+'.Fm']=np.zeros(len(F),int); O[n+'.m']=np.array(['Skin'])
np.savez(A[1],**O)
