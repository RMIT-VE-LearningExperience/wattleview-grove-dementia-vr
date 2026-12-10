import sys,json; sys.argv=['x',sys.argv[1],'quick']
src=open('gen_i.py').read().split('NOUT=391')[0]
exec(src)
lo,idx=frame_pose(150); lo['head'][7:]=HS
m,cs,S=ev3(lo); f,l=frame(cs)
for s in 'lr':
    A=np.where(ARM[s])[0]; B=np.where(TRK|THI)[0]
    for a0 in range(0,len(A),1500):pass
    best=(1e9,None)
    for i in range(0,len(A),800):
        a=A[i:i+800]; D=np.sqrt(((S[a][:,None]-S[B][None])**2).sum(-1)); k=D.argmin()
        if D.flat[k]<best[0]: best=(D.flat[k],(a[k//len(B)],B[k%len(B)]))
    d,(ia,ib)=best; E=P(cs,'lowerarm_'+s); W=P(cs,'hand_'+s)
    print(s,'d',round(d,2),'arm',dom[ia],'z',round(S[ia][2],1),'body',dom[ib],'z',round(S[ib][2],1),'fwd',round(S[ib]@f,1),'elbow z',round(E[2],1),'wrist z',round(W[2],1))
