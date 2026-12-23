import sys,json,glob,os,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
def wr(P,w,e,i,m,p,s):
    a=unit(P[:,w]-P[:,e]); f=unit(P[:,m]-P[:,w]); sd=P[:,i]-P[:,p]; sd=unit(sd-f*(sd*f).sum(1,keepdims=True)); pn=np.cross(f,sd)*s
    return np.degrees(np.arctan2(-(a*pn).sum(1),(a*f).sum(1))),np.degrees(np.arctan2(-(a*sd).sum(1),(a*f).sum(1)))
S=json.load(open('motion/data/David_R2_skel.json')); 
for lab in('now',):
    P=np.array([[S[lab][n][:3] for n in S['N']]]); ix={n:i for i,n in enumerate(S['N'])}
    for k,s in(('l',-1),('r',1)): print('David rest pose',k,'flex %.0f dev %.0f'%tuple(x[0] for x in wr(P,ix['hand_'+k],ix['lowerarm_'+k],ix['index_01_'+k],ix['middle_01_'+k],ix['pinky_01_'+k],s)))
F={'l':[],'r':[]}; D={'l':[],'r':[]}; Z=[]
for f in sorted(glob.glob(X.MO+'static__*.npz')):
    n=os.path.basename(f)[:-4]
    try: c=X.Clip(n)
    except Exception as e: continue
    for k,K,s in(('l','L ',-1),('r','R ',1)):
        a=wr(c.P,c.ix[K+'Hand'],c.ix[K+'Forearm'],c.ix[K+'Finger1'],c.ix[K+'Finger2'],c.ix[K+'Finger4'],s); F[k].append(a[0]); D[k].append(a[1])
    b=wr(c.P0[None],c.ix['L Hand'],c.ix['L Forearm'],c.ix['L Finger1'],c.ix['L Finger2'],c.ix['L Finger4'],-1); Z.append((b[0][0],b[1][0]))
for k in 'lr': f=np.concatenate(F[k]); d=np.concatenate(D[k]); print('Rocketbox, %d clips'%len(F[k]),k,'flex 5/50/95 %%: %s'%np.percentile(f,(5,50,95)).round(),'dev 1/5/50/95/99 %%: %s'%np.percentile(d,(1,5,50,95,99)).round())
print('frame 0 of the recordings (hanging arm): flex %.0f dev %.0f'%tuple(np.median(np.array(Z),0)))
for f in sorted(glob.glob('/path/to/mocap/beat_npz/*.npz')):
    z=np.load(f); ix={str(n):i for i,n in enumerate(z['N'])}; P=z['P'][::20].astype(float)
    for K,s in(('Left',-1),('Right',1)):
        a=wr(P,ix[K+'Hand'],ix[K+'ForeArm'],ix[K+'HandIndex1'],ix[K+'HandMiddle1'],ix[K+'HandPinky1'],s); print('BEAT',os.path.basename(f)[:12],K,'flex 5/50/95',np.percentile(a[0],(5,50,95)).round(),'dev 5/50/95',np.percentile(a[1],(5,50,95)).round())
for f in glob.glob(X.MH%'*'):
    J=json.load(open(f)); 
    print('MH performance',os.path.basename(f)[:45],J['fps'],len(J['D']))
