import json,numpy as np
J='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3j/'
K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
def mat(t):
    x,y,z,qx,qy,qz,qw,sx,sy,sz=t
    R=np.array([[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw)],[2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw)],[2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)]])
    M=np.eye(4); M[:3,:3]=R*np.array([sx,sy,sz]); M[:3,3]=[x,y,z]; return M
PR=np.load(J+'seam_pairs.npy').T
SF=json.load(open(J+'skw_face.json')); SB=json.load(open(J+'skw_body.json'))
print('pairs',PR.shape)
def wd(S,j):
    d={}
    for bi,w in S['v'][j][2]:
        if w>0: d[S['bones'][bi]]=d.get(S['bones'][bi],0)+w
    return d
diff={}; nd=0; maxtot=[]
rows=[]
for a,b in PR.T:
    f=wd(SF,a); g=wd(SB,b)
    ks=set(f)|set(g); tot=sum(abs(f.get(k,0)-g.get(k,0)) for k in ks); maxtot.append(tot)
    for k in ks:
        dd=f.get(k,0)-g.get(k,0)
        if abs(dd)>1e-3: diff.setdefault(k,[]).append(dd)
    pf=np.array(SF['v'][a][1]); pb=np.array(SB['v'][b][1])
    rows.append((a,b,np.linalg.norm(pf-pb),tot,pf))
maxtot=np.array(maxtot)
print('sum|dw| per pair: mean %.4f max %.4f n>0.01 %d of %d'%(maxtot.mean(),maxtot.max(),(maxtot>0.01).sum(),len(maxtot)))
for k,v in sorted(diff.items(),key=lambda kv:-np.abs(kv[1]).max())[:25]:
    v=np.array(v); print('%-28s n %4d  maxabs %.4f mean %+.4f'%(k,len(v),np.abs(v).max(),v.mean()))
print('rest dist max',max(r[2] for r in rows))
# bone transforms Face vs Body in pose
for tag in ('bt_v3k_R3N','bt_v3k_R3'):
    P=json.load(open(K+'n3/'+tag+'.json'))
    com=[b for b in P['Body_pose'] if b in P['Face_pose']]
    bad=[]
    for b in com:
        d=np.linalg.norm(np.array(P['Face_pose'][b][:3])-np.array(P['Body_pose'][b][:3]))
        qf=np.array(P['Face_pose'][b][3:7]); qb=np.array(P['Body_pose'][b][3:7]); ang=np.degrees(2*np.arccos(min(1,abs(qf@qb))))
        bad.append((d,ang,b))
    bad.sort(reverse=True)
    print(tag,'common bones',len(com),'face-only',len([b for b in P['Face_pose'] if b not in P['Body_pose']]),'top diffs',[(round(d,4),round(a,3),b) for d,a,b in bad[:8]])
    # bones used by pair weights
    used=set()
    for a,b in PR.T: used|=set(wd(SF,a))|set(wd(SB,b))
    print(' bones used at seam',sorted(used))
    print(' missing on face',[u for u in used if u not in P['Face_pose']],' missing on body',[u for u in used if u not in P['Body_pose']])
