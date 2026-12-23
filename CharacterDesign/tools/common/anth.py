import json,sys,numpy as np
for t in sys.argv[1:]:
    d=json.load(open(f'/tmp/star3/{t}.json')); B=np.array(d['Body']); F=np.array(d['Face']); A=np.vstack([B,F]); b={k:np.array(v[:3]) for k,v in d['bones'].items()}
    z0=A[:,2].min(); H=A[:,2].max()-z0; print('\n==',t,'verts',len(B),len(F),'stature %.1f'%H)
    fz=F[F[:,2]>b['head'][2]-3]; chin=None
    m=F[(abs(F[:,0])<.8)]; front=m[m[:,1]>0] if (F[:,1].max()>-F[:,1].min()) else m
    hl=np.linalg.norm
    for s in 'l':
        w=b['hand_'+s]; tip=max((k for k in b if k.startswith('middle_03_'+s)),key=len); dirv=(b['middle_03_'+s]-w)/hl(b['middle_03_'+s]-w)
        P=B[(hl(B-w,axis=1)<30)]; al=(P-w)@dirv; L=al.max(); 
        # hand breadth across metacarpal heads
        ax=(b['index_01_'+s]-b['pinky_01_'+s]); ax/=hl(ax); mid=(b['index_01_'+s]+b['pinky_01_'+s])/2; Q=P[abs((P-mid)@dirv)<1.0]; pr=(Q-mid)@ax; pr=pr[abs(pr)<6.5]
        nrm=np.cross(dirv,ax); Tk=(Q-mid)@nrm; 
        print('hand length %.1f (%.3f H, female norm .108) breadth %.1f (norm 7.6-8.0) thick %.1f'%(L,L/H,pr.max()-pr.min(),Tk.max()-Tk.min()))
        print('upperarm %.1f fore %.1f thigh %.1f calf %.1f foot'%(hl(b['lowerarm_'+s]-b['upperarm_'+s]),hl(b['hand_'+s]-b['lowerarm_'+s]),hl(b['calf_'+s]-b['thigh_'+s]),hl(b['foot_'+s]-b['calf_'+s])), 'crotch/hip z %.1f'%(b['thigh_l'][2]-z0), 'shoulder joints %.1f'%hl(b['upperarm_l']-b['upperarm_r']))
    ears=F[F[:,2]>b['head'][2]]; print('head height(top - lowest chin approx)', 'head bone z',round(b['head'][2]-z0,1),'neck_01',b['neck_01'].round(1),'head',b['head'].round(1))
    print('spine', {k:b[k].round(1).tolist() for k in('pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head')})
    M=A[abs(A[:,0])<1.2]; fwd=np.sign(b['ball_l'][1]-b['foot_l'][1])
    print('z: back / front (cm, + = forward)'); print(' '.join('%d:%.1f/%.1f'%(z,min(s:=(M[abs(M[:,2]-z0-z)<1.5][:,1]*fwd)),max(s)) for z in range(int(H*.48),int(H),5) if (abs(M[:,2]-z0-z)<1.5).any()))
