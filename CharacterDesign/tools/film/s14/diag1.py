import sys,json,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
S=json.load(open('motion/data/David_R2_skel.json')); A=json.load(open('motion/data/idle_33.json')); O=json.load(open('motion/data/take_David3.json'))
print('LOCAL OFFSET (bone length, cm): real David body | what our animation file says')
for b in('clavicle_l','upperarm_l','lowerarm_l','hand_l','middle_metacarpal_l','middle_01_l','middle_02_l','middle_03_l','thumb_01_l','lowerarm_twist_01_l','lowerarm_twist_02_l','wrist_inner_l','wrist_outer_l','lowerarm_r','hand_r'):
    a=np.array(S['loc'][b][:3]); t=np.array(O['bones'][b][0][:3]); print('%-22s %6.2f %6.2f  diff %.2f'%(b,np.linalg.norm(a),np.linalg.norm(t),np.linalg.norm(a-t)))
def wrist(P,w,e,i,m,p,s):   # anatomical angles: flex (+ to the palm), deviation (+ to the thumb)
    a=unit(P[:,w]-P[:,e]); f=unit(P[:,m]-P[:,w]); sd=P[:,i]-P[:,p]; sd=unit(sd-f*(sd*f).sum(1,keepdims=True)); pn=np.cross(f,sd)*s
    return np.degrees(np.arctan2(-(a*pn).sum(1),(a*f).sum(1))),np.degrees(np.arctan2(-(a*sd).sum(1),(a*f).sum(1)))
def pron(P,u,e,w,i,p,s):   # turn of the palm about the forearm, against the plane of the elbow
    a=unit(P[:,w]-P[:,e]); n=np.cross(P[:,e]-P[:,u],a); n=unit(n-a*(n*a).sum(1,keepdims=True)); sd=P[:,i]-P[:,p]; sd=unit(sd-a*(sd*a).sum(1,keepdims=True)); return np.degrees(np.arctan2((np.cross(n,sd)*a).sum(1),(n*sd).sum(1)))
z=np.load('/tmp/s14/David3.npz'); ix={str(n):k for k,n in enumerate(z['N'])}; P=z['P']; c=X.Clip('static__m_documents_check',.3,12.5,1.); C=c.P
fr=[30,90,150,190,240,300]
for k,K,s in(('l','L ',-1),('r','R ',1)):
    o=wrist(P,ix['hand_'+k],ix['lowerarm_'+k],ix['index_01_'+k],ix['middle_01_'+k],ix['pinky_01_'+k],s); g=wrist(C,c.ix[K+'Hand'],c.ix[K+'Forearm'],c.ix[K+'Finger1'],c.ix[K+'Finger2'],c.ix[K+'Finger4'],s)
    po=pron(P,*(ix[x+k] for x in('upperarm_','lowerarm_','hand_','index_01_','pinky_01_')),s); pg=pron(C,*(c.ix[K+x] for x in('UpperArm','Forearm','Hand','Finger1','Finger4')),s)
    print(k,'OURS flex',o[0][fr].round(),'dev',o[1][fr].round(),'palm turn',po[fr].round()); print(k,'REC  flex',g[0][fr].round(),'dev',g[1][fr].round(),'palm turn',pg[fr].round())
f=150
def fing(P,h,L): 
    r=[]
    for a in L: r.append([round(float(np.degrees(np.arccos(np.clip(unit(P[f,a[j+1]]-P[f,a[j]])@unit(P[f,a[j]]-P[f,a[j-1]]),-1,1))))) for j in range(1,len(a)-1)])
    return r
for k,K in(('l','L '),('r','R ')):
    print(k,'finger bends ours',fing(P,0,[[ix['hand_'+k]]+[ix[f'{n}_0{q}_{k}'] for q in(1,2,3)] for n in('index','middle','ring','pinky')]),'rec',fing(C,0,[[c.ix[K+'Hand']]+[c.ix[f'{K}Finger{n}{q}'] for q in('','1','2','Nub')] for n in(1,2,3,4)]))
    d=lambda P,a,b:np.linalg.norm(P[f,a]-P[f,b]); print(k,'forearm/hand length ours %.1f %.1f rec %.1f %.1f'%(d(P,ix['lowerarm_'+k],ix['hand_'+k]),d(P,ix['hand_'+k],ix['middle_01_'+k]),d(C,c.ix[K+'Forearm'],c.ix[K+'Hand']),d(C,c.ix[K+'Hand'],c.ix[K+'Finger2'])))
print('hands apart ours %.1f rec %.1f'%(np.linalg.norm(P[f,ix['hand_l']]-P[f,ix['hand_r']]),np.linalg.norm(C[f,c.ix['L Hand']]-C[f,c.ix['R Hand']])))
for b in('lowerarm_twist_01_l','lowerarm_twist_02_l','wrist_inner_l','upperarm_twist_01_l'): q=np.array(O['bones'][b])[:,3:]; print('track',b,'moves',X.ang(qm(qi(q[:1]),q)).max().round(2),'deg')
