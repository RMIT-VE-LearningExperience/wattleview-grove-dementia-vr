"""stand_calc.py NAME "stoop=..,neck=.." (system Python): reads /tmp/star3/NAME.ref.json, calculates the calm standing pose, writes /tmp/star3/NAME.pose.json.
Character faces +Y, left = +X, up = +Z. opt: stoop (degrees, upper back), neck, foot (half distance of the ankles, cm), toe, abd (arm from the side), back, flex (elbow), curl (fingers), sole (height of the ball joint above the floor)."""
import sys,json,math
import numpy as np
def qm(a,b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def qi(q): return np.array([-q[0],-q[1],-q[2],q[3]])
def qa(ax,deg): ax=np.array(ax,float); ax/=np.linalg.norm(ax); s=math.sin(math.radians(deg)/2); return np.array([*(ax*s),math.cos(math.radians(deg)/2)])
def qr(q,v): return qm(qm(q,np.array([*v,0.])),qi(q))[:3]
def arc(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); q=np.array([*c,1+a@b]); return q/np.linalg.norm(q)
def slerp0(q,t): q=q if q[3]>=0 else -q; an=2*math.acos(min(1,q[3])); return qa(q[:3],math.degrees(an)*t) if an>1e-5 else np.array([0,0,0,1.])
def make(label,stoop=0,neck=0,foot=8.5,toe=7,abd=9,back=2,flex=14,curl=9,drop=5,twist=1.0,sole=None):
    j=json.load(open('/tmp/star3/%s.ref.json'%label)); N,P=j['N'],j['P']; X={k:np.array(v) for k,v in j['X'].items()}; Q={k:np.array(v) for k,v in j['Q'].items()}; D={}; W={}; out={}
    I=np.array([0,0,0,1.]); fix={}
    sp=['spine_01','spine_02','spine_03','spine_04','spine_05']; w=[-.10,0,.25,.45,.40]; acc=0
    for s,k in zip(sp,w): acc+=stoop*k; fix[s]=qa((1,0,0),-acc)
    fix['neck_01']=qa((1,0,0),-(acc+neck)); fix['neck_02']=qa((1,0,0),-(acc*.6+neck*.6)); fix['head']=I
    for s,sg in(('l',1),('r',-1)):
        cl=qm(qa((0,1,0),sg*drop),fix['spine_05']); fix['clavicle_'+s]=cl
        ua=X['lowerarm_'+s]-X['upperarm_'+s]; la=X['hand_'+s]-X['lowerarm_'+s]
        t=math.radians(abd); bk=math.radians(back); du=np.array([sg*math.sin(t),-math.sin(bk),-math.cos(t)]); du/=np.linalg.norm(du)
        e=math.radians(flex-back); dl=np.array([sg*math.sin(t*.55),math.sin(e),-math.cos(e)]); dl/=np.linalg.norm(dl)
        qu=arc(ua,du); ql0=arc(qr(qu,la),dl); ql=qm(ql0,qu)
        ac=qr(ql,X['index_01_'+s]-X['pinky_01_'+s]); ac-=dl*(ac@dl); want=np.array([-sg*math.sin(math.radians(35)),math.cos(math.radians(35)),0]); want-=dl*(want@dl)
        an=math.degrees(math.atan2(np.cross(ac,want)@dl,ac@want))*twist
        fix['upperarm_'+s]=qm(qa(du,an*.15),qu); fix['lowerarm_'+s]=qm(qa(dl,an*.45),ql); hq=qm(qa(dl,an),ql)
        hd=qr(hq,X['middle_01_'+s]-X['hand_'+s]); hq=qm(slerp0(arc(hd,dl),.7),hq); fix['hand_'+s]=hq
        ax=qr(hq,X['index_01_'+s]-X['pinky_01_'+s])*sg*-1; mid=qr(hq,X['middle_02_'+s]-X['middle_01_'+s])
        for j,fg in enumerate(('index','middle','ring','pinky')):
            m=fg+'_metacarpal_'+s; d0=qr(hq,X[fg+'_02_'+s]-X[fg+'_01_'+s]); axn=ax/np.linalg.norm(ax); pl=lambda v: v-axn*(v@axn)
            tgt=pl(d0)+axn*((d0@axn)*.35); q=qm(slerp0(arc(d0,tgt),1),hq); c=curl*(1+.15*j)
            for k in(1,2,3): q=qm(qa(axn,c*(1 if k<3 else .6)),q); fix['%s_0%d_%s'%(fg,k,s)]=q
        # legs: ankle under the hip, knee a little soft, foot flat
        h,kn,an_=X['thigh_'+s],X['calf_'+s],X['foot_'+s]; L1,L2=np.linalg.norm(kn-h),np.linalg.norm(an_-kn); r=(L1+L2)*.9985; dx=sg*foot-h[0]; dy=0.0-1.5; dz=-math.sqrt(r*r-dx*dx-dy*dy); v=np.array([dx,dy,dz]); u=v/r
        a=math.acos(max(-1,min(1,(L1*L1+r*r-L2*L2)/(2*L1*r)))); fw=np.array([sg*math.sin(math.radians(toe)),math.cos(math.radians(toe)),0]); fw-=u*(fw@u); fw/=np.linalg.norm(fw); d1=u*math.cos(a)+fw*math.sin(a); kn2=h+d1*L1; d2=(h+v)-kn2
        qt=arc(kn-h,d1); fix['thigh_'+s]=qt; fix['calf_'+s]=qm(arc(qr(qt,an_-kn),d2),qt)
        bl=X['ball_'+s]-X['foot_'+s]; now=math.degrees(math.atan2(bl[0]*sg,bl[1])); fix['foot_'+s]=qa((0,0,1),-sg*(toe-now)); fix['ball_'+s]=fix['foot_'+s]
    for n in N:
        p=P[n]; D[n]=fix.get(n,D.get(p,I)); W[n]=X[n] if p not in W else W[p]+qr(D[p],X[n]-X[p])
    rest=min(X['ball_l'][2],X['ball_r'][2]); 
    z0=sole if sole is not None else 1.45; lift=z0-min(W['ball_l'][2],W['ball_r'][2])
    for n in N:
        q0=qm(D[n],Q[n]); par=P[n]
        if par in Q: qp=qm(D[par],Q[par]); lq=qm(qi(qp),q0); lt=qr(qi(Q[par]),X[n]-X[par])
        else: lq=q0; lt=X[n]
        if n=='pelvis':
            up=qr(qi(qm(D[par],Q[par])) if par in Q else I,np.array([0,0,lift])); lt=lt+up
        lq=lq/np.linalg.norm(lq); out[n]=[*map(float,lt),*map(float,lq)]
    json.dump(out,open('/tmp/star3/%s.pose.json'%label,'w')); print('CALC',label,'lift %.2f'%lift)
make(sys.argv[1],**eval('dict(%s)'%(sys.argv[2] if len(sys.argv)>2 else '')))
