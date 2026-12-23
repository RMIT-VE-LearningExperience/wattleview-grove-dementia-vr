"""posture_calc.py NAME "opts" (system Python): reads NAME.idle.json, corrects the posture, keeps the feet on the floor, writes NAME.posture.json.
+X = person's left, +Y = front. Degrees, + = bend to the front: hip (pelvis tilt), s1..s5 (spine_01..05), n1,n2 (neck), head (pitch of the face against the idle, + = down; the trunk does not carry the face along).
hy = move the pelvis to the front (cm), hz = up/down; cl/cf = shoulders down / to the front (degrees); arms = part of the old hang of the arm that stays (1 = the arm hangs plumb as before); nk = length of the neck (1 = the length of the body; Enzo_Q has a neck 2.6 cm shorter than the body his shirt was cut on: 1.35); ay = turn both upper arms to the front (degrees)."""
import sys,json; import numpy as np
exec(open(__file__.replace('posture_calc','stand_calc')).read().split('def make')[0])
n_=lambda q:q/np.linalg.norm(q)
def make(label,hip=0,s1=0,s2=0,s3=0,s4=0,s5=0,n1=0,n2=0,head=0,hy=0,hz=0,arms=1.,ay=0,el=0,roll=0,cl=0,cf=0,nk=1.):
    J=json.load(open('/tmp/star3/%s.idle.json'%label)); N,P=J['N'],J['P']; L={k:np.array(v,float) for k,v in J['L'].items()}
    def fk(L):
        X,G={},{}
        for n in N:
            p=P[n]; t,q=L[n][:3],n_(L[n][3:])
            if p in X: X[n]=X[p]+qr(G[p],t); G[n]=n_(qm(G[p],q))
            else: X[n]=t; G[n]=q
        return X,G
    X0,G0=fk(L); O={k:v.copy() for k,v in L.items()}
    for n in('neck_02','head'): O[n][:3]*=nk   # length of the neck
    def setg(n,g): _,G=fk(O); O[n][3:]=n_(qm(qi(G[P[n]]),g))
    def turn(n,deg,ax=(1,0,0)): _,G=fk(O); setg(n,qm(qa(ax,deg),G[n]))
    X,G=fk(O); pp=P['pelvis']; d=np.array([0,hy,hz],float); O['pelvis'][:3]+=qr(qi(G[pp]),d) if pp in G else d
    turn('pelvis',-hip)
    for n,v in dict(spine_01=s1,spine_02=s2,spine_03=s3,spine_04=s4,spine_05=s5,neck_01=n1,neck_02=n2).items(): turn(n,-v)
    setg('head',qm(qa((1,0,0),-head),G0['head']))
    for s,k_ in (('l',1),('r',-1)):   # shoulders: cl = down, cf = to the front
        if cl: turn('clavicle_'+s,k_*cl,(0,1,0))
        if cf: turn('clavicle_'+s,k_*cf,(0,0,1))
        _,G=fk(O); u='upperarm_'+s; g=G[u]; rel=qm(G0[u],qi(g)); setg(u,qm(slerp0(rel,arms),g)); turn(u,ay); 
        if el: turn('lowerarm_'+s,el)
        # leg: the ankle stays where it was, the knee goes on in its old direction
        X,G=fk(O); a,k,f=X['thigh_'+s],X['calf_'+s],X['foot_'+s]; g=X0['foot_'+s]; l1,l2=np.linalg.norm(k-a),np.linalg.norm(f-k); v=g-a; r=min(np.linalg.norm(v),(l1+l2)*.9995); short=np.linalg.norm(v)-r; u_=v/np.linalg.norm(v); c=np.clip((l1*l1+r*r-l2*l2)/(2*l1*r),-1,1); fw=qr(qm(G['foot_'+s],qi(G['foot_'+s])),np.array([0,1.,0])); kd=X0['calf_'+s]-(X0['thigh_'+s]+X0['foot_'+s])/2; fw=np.array([0,1.,0])*3+kd*.2; fw-=u_*(fw@u_); fw=n_(fw); a1=np.arccos(c); k2=a+l1*(u_*np.cos(a1)+fw*np.sin(a1)); f2=a+u_*r
        setg('thigh_'+s,qm(arc(k-a,k2-a),G['thigh_'+s])); X,G=fk(O); setg('calf_'+s,qm(arc(X['foot_'+s]-X['calf_'+s],f2-X['calf_'+s]),G['calf_'+s])); setg('foot_'+s,G0['foot_'+s])
        if short>.05: print('LEG',s,'is %.1f cm too short: lower hz'%short)
    def rep(t,X):
        m=(X['foot_l'][1]+X['foot_r'][1])/2; print(t,' '.join('%s %.1f/%.0f'%(n,X[n][1]-m,X[n][2]) for n in('calf_l','calf_r','pelvis','spine_03','spine_05','upperarm_l','neck_01','head')))
    X,G=fk(O); rep('IDLE y/z',X0); rep('NEW  y/z',X); json.dump({k:[float(x) for x in v] for k,v in O.items()},open('/tmp/star3/%s.posture.json'%label,'w'))
make(sys.argv[1],**eval('dict(%s)'%(sys.argv[2] if len(sys.argv)>2 else '')))
