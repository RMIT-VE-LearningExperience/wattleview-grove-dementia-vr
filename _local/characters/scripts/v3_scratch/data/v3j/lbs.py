import json,numpy as np
D=json.load(open('bt.json'))
def mat(t):
    x,y,z,qx,qy,qz,qw,sx,sy,sz=t
    R=np.array([[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw)],
                [2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw)],
                [2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)]])
    M=np.eye(4); M[:3,:3]=R*np.array([sx,sy,sz]); M[:3,3]=[x,y,z]; return M
def skin(k,V):
    S=json.load(open('skw_%s.json'%k.lower())); bones=S['bones']
    P=D[k+'_pose']; R=D[k+'_ref']
    Mk={i:mat(P[b])@np.linalg.inv(mat(R[b])) for i,b in enumerate(bones)}
    out=[]
    for i,p,w in V:
        q=np.zeros(3)
        for bi,ww in w:
            if ww>0: q+=ww*(Mk[bi]@np.r_[p,1])[:3]
        out.append(q)
    return np.array(out)
F=json.load(open('skw_face.json'))['v']; B=json.load(open('skw_body.json'))['v']
pr=np.load("seam_pairs.npy").T
fv=[F[i] for i in pr[0]]; bv=[B[i] for i in pr[1]]
pf=skin('Face',fv); pb=skin('Body',bv)
ref=np.array([v[1] for v in fv])
d=np.linalg.norm(pf-pb,axis=1)
print('pairs',len(d),'f150 gap max %.3f mean %.3f'%(d.max(),d.mean()))
reg=np.where(ref[:,1]>3,'front',np.where(ref[:,1]<-3,'back','side'))
for r in ('front','side','back'):
    s=reg==r; print(r, s.sum(), 'max %.3f mean %.3f'%(d[s].max(),d[s].mean()) if s.any() else '')
j=d.argmax(); print('worst ref',ref[j],'face',pf[j],'body',pb[j])
# compare common bones face vs body pose
com=[b for b in D['Body_pose'] if b in D['Face_pose']]
dd=[(np.linalg.norm(np.array(D['Body_pose'][b][:3])-np.array(D['Face_pose'][b][:3])),b) for b in com]
dd.sort(reverse=True); print('common bones',len(com),'worst pos diff',dd[:6])
rr=[(np.linalg.norm(np.array(D['Body_ref'][b][:3])-np.array(D['Face_ref'][b][:3])),b) for b in com]
rr.sort(reverse=True); print('ref worst',rr[:4])
print('face-only bones near neck', [b for b in D['Face_pose'] if b not in D['Body_pose'] and ('neck' in b or 'clav' in b or 'spine' in b)][:30])
