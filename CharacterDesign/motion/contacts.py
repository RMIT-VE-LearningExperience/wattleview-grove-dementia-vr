"""contacts.py POSE.json FIT.json [OUT.png] : every pair of the photograph, on the fitted meshes: how deep (mm) one surface is inside the other, how many points, where, and how many of them the camera sees near.
A pair is judged with the signed distance to the nearest surface; only clean, closed obstacles (skin bodies, the bodice, the shirt)."""
import sys,json; HERE='/path/to/CharacterDesign/'; sys.path.insert(0,HERE+'garments'); A=sys.argv[1:]; sys.argv=sys.argv[:1]
from posedrape import *
from scipy.sparse.csgraph import connected_components as cc
P,O=json.load(open(A[0])),json.load(open(A[1])); Q=json.load(open(ROOT+'Saved/star15/photo_rest.json')); AT=np.load(ROOT+'motion/data/arm_t.npy')
G=lambda n:np.array(O[n] if n in O else P[n]['V'],float)/100; T=lambda n:np.array(P[n]['F'],int)[:,::-1]
def isl(n): F=T(n); return cc(coo_matrix((np.ones(3*len(F)),(F.ravel(),np.roll(F,1,1).ravel())),shape=(len(P[n]['V']),)*2))[1]
E,M='Enzo_Q.Body','Maria40_P.Body'; EV,MV,DV,SV,TV=map(G,(E,M,'PM_Dress','PE_Shirt','PE_Trousers')); EF,MF,DF,SF=map(T,(E,M,'PM_Dress','PE_Shirt'))
restE,restM=np.array(Q[E]['V'])/100,np.array(Q[M]['V'])/100
vol=lambda V,F:np.einsum('ij,ij->i',V[F[:,0]]-V.mean(0),np.cross(V[F[:,1]]-V.mean(0),V[F[:,2]]-V.mean(0))).sum()
if vol(EV,EF)<0: EF,MF,DF,SF=[f[:,::-1].copy() for f in(EF,MF,DF,SF)]
left=lambda R:R[:,0]>np.median(R[:,0])                       # rest pose: +x = own left
aE,aM=AT>8,AT>8; lE,lM=left(restE),left(restM)
sA=AT[cKDTree(restE).query(np.array(Q['PE_Shirt']['V'])/100)[1]]>8; sL=left(np.array(Q['PE_Shirt']['V'])/100)
ls=isl('PE_Shirt'); ld=isl('PM_Dress'); rank=np.argsort(-np.bincount(ld)); top=ld==rank[1]; skirt=ld==rank[0]
f=lambda F,m:F[m[F].all(1)].copy(); shell=lambda V,F:(V,F)
OB=dict(his_shirt_trunk=(SV,f(SF,~sA)),his_trunk=(EV,f(EF,AT<3)),his_sleeve_R=(SV,f(SF,sA&~sL)),his_arm_R=(EV,f(EF,aE&~lE)),her_bodice=(DV,f(DF,top)),her_skirt=(DV,f(DF,skirt)),her_trunk=(MV,f(MF,AT<3)),her_arm_R=(MV,f(MF,aM&~lM)),her_arm_L=(MV,f(MF,aM&lM)))
far=lambda V,m,k=.10:m   # hook
sleeveR=sA&~sL; shoulder=lambda V,m,S,r:m&(np.linalg.norm(V-S,axis=1)>r)
SE_=EV[(AT>0)&(AT<4)&~lE].mean(0); SMr=MV[(AT>0)&(AT<4)&~lM].mean(0); SMl=MV[(AT>0)&(AT<4)&lM].mean(0)
sk=AT>14
PT=dict(his_sleeve_R=(SV,shoulder(SV,sleeveR,SE_,.13)),his_forearm_R=(EV,aE&~lE&(AT>30)),her_arm_R=(MV,shoulder(MV,aM&~lM,SMr,.11)),her_arm_L=(MV,shoulder(MV,aM&lM,SMl,.11)),her_bodice=(DV,top),her_skirt=(DV,skirt&(DV[:,2]>.8)))
PAIRS=[('his_sleeve_R','his_shirt_trunk'),('his_sleeve_R','his_trunk'),('his_sleeve_R','her_bodice'),('his_sleeve_R','her_trunk'),('his_sleeve_R','her_skirt'),('his_forearm_R','his_shirt_trunk'),('his_forearm_R','her_bodice'),('his_forearm_R','her_skirt'),
 ('her_arm_R','her_bodice'),('her_arm_R','her_trunk'),('her_arm_R','her_skirt'),('her_arm_R','his_sleeve_R'),('her_arm_R','his_arm_R'),('her_arm_R','his_shirt_trunk'),('her_arm_L','his_shirt_trunk'),('her_arm_L','his_sleeve_R'),('her_arm_L','his_arm_R'),('her_arm_L','her_bodice'),('her_arm_L','her_trunk'),('her_bodice','his_shirt_trunk'),('her_bodice','his_sleeve_R')]
if __name__=='__main__':
    print('AT range',AT.min(),AT.max()); bad=0
    for a,b in PAIRS:
        V,m=PT[a]; W,F=OB[b]; i=np.nonzero(m)[0]; bd=(lambda u,c:np.unique(u[c==1]))(*np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0,return_counts=True)); pt,nn,t,bc,sd=nearest(V[i],W,F,rad=.09); ok=(t>=0)&~np.isin(F[t.clip(0)],bd).any(1); sd=np.where(ok,sd,.09); q=sd<-.0015; k=sd.argmin()
        print('%-15s in %-16s %6.1f mm  %5d points  %s'%(a,b,max(0,-sd.min()*1e3),q.sum(),(V[i][k]*100).round(1) if q.any() else 'clear, nearest %.1f mm'%(sd[ok].min()*1e3 if ok.any() else 90))); bad+=q.sum()
    print('TOTAL points',bad)
