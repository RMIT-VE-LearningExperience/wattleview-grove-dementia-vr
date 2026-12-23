"""beat.py (plain Python, run with -I): BEAT v0.2.1 (recorded talk, optical capture, 48 finger joints; Apache-2.0 on the project page, 2026-11) BVH -> npz, and the retarget to our persons.
python -I beat.py read OUT.npz FILE.bvh   : 30 fps, positions and global turns in our component space (left +X, front +Y, up +Z, cm)
python -I beat.py calm FILE.npz SECONDS   : calm windows with small gestures"""
import sys; sys.path.insert(0,'/path/to/CharacterDesign/motion'); from act import *
BN='/path/to/mocap/beat_npz/'; S3=np.array([[1.,0,0],[0,0,1],[0,1,0]])
def read(p,step=4):
    N,par,off,ch,st=[],[],[],[],[]; f=open(p); k=0; end=False
    for l in f:
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): N.append(w[1]); par.append(st[-1] if st else -1); off.append(None); ch.append(None); st.append(len(N)-1); end=False
        elif w[0]=='End': N.append(N[st[-1]]+'_end'); par.append(st[-1]); off.append(None); ch.append((k,[])); st.append(len(N)-1)
        elif w[0]=='OFFSET': off[st[-1]]=[float(x) for x in w[1:4]]
        elif w[0]=='CHANNELS': ch[st[-1]]=(k,w[2:]); k+=int(w[1])
        elif w[0]=='}': st.pop()
        elif w[0]=='Frame': fps=1/float(w[2]); break
    D=np.array([np.fromstring(l,sep=' ') for i,l in enumerate(f) if i%step==0 and len(l)>9]); n=len(D); R=np.zeros((n,len(N),4)); P=np.zeros((n,len(N),3)); AX=dict(X=(1,0,0),Y=(0,1,0),Z=(0,0,1))
    for i,(o,c) in enumerate(ch):
        q=np.broadcast_to([0,0,0,1.],(n,4)); t=np.broadcast_to(np.array(off[i]),(n,3))
        for j,x in enumerate(c):
            if 'rot' in x: q=qm(q,qa(np.broadcast_to(np.array(AX[x[0]],float),(n,3)),D[:,o+j]))
        if 'Xposition' in c: t=np.stack([D[:,o+c.index(a+'position')] for a in 'XYZ'],1)
        if par[i]<0: R[:,i]=q; P[:,i]=t
        else: R[:,i]=qn(qm(R[:,par[i]],q)); P[:,i]=P[:,par[i]]+qr(R[:,par[i]],t)
    # y up right-handed -> z up left-handed: mirror (x,z,y): the turn axis changes with the mirror and the sign flips
    P=P[...,[0,2,1]]; R=np.concatenate([-R[...,[0,2,1]],R[...,3:]],-1); return N,np.array(par),np.array(off)[:,[0,2,1]],P,R,fps/step
if __name__=='__main__':
    if sys.argv[1]=='read': N,par,off,P,R,fps=read(sys.argv[3]); np.savez_compressed(sys.argv[2],N=N,par=par,off=off,P=P.astype('f4'),R=R.astype('f4'),fps=fps); print(sys.argv[2],P.shape,'fps %.1f'%fps)
    else:
        z=np.load(sys.argv[2]); N=list(z['N']); P=z['P']; L=float(sys.argv[3]); fps=30; ix={n:i for i,n in enumerate(N)}; W=int(L*fps); hp=P[:,ix['Hips']]
        o=[]
        for a in range(0,len(P)-W,30):
            v=[]; zz=[]
            for s in('Left','Right'): h=P[a:a+W,ix[s+'Hand']]; v.append(np.linalg.norm(np.diff(h,axis=0),axis=1)*30); zz.append((h[:,2]-hp[a:a+W,2]))
            v=np.array(v); zz=np.array(zz); step=np.ptp(P[a:a+W,ix['LeftFoot'],:2],axis=0).max()+np.ptp(P[a:a+W,ix['RightFoot'],:2],axis=0).max(); up=(zz>12).mean(1); o.append((np.percentile(v,97),a/fps,v.mean(),zz.max(),up.round(2).tolist(),step))
        print('median p97 speed',np.median([x[0] for x in o])); ok=[x for x in o if .2<max(x[4])<.85 and x[5]<14 and x[3]<45]; print(len(o),'windows',len(ok),'fit'); last=[]
        for x in sorted(ok):
            if all(abs(x[1]-y)>L*.7 for y in last): last.append(x[1]); print('t %.0f  p97 %.0f mean %.0f hand top %.0f up %s step %.0f'%(x[1],x[0],x[2],x[3],x[4],x[5]))
            if len(last)>9: break
