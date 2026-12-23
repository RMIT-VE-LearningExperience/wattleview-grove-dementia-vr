"""photo_take.py : the pose of the photograph as in the illustration of the team: Maria holds his arm with both hands, his forearm is across his front, both lean to each other -> data/take_PhotoM.json, take_PhotoE.json"""
import os
import sys; HERE='/path/to/CharacterDesign/motion/'; sys.path.insert(0,HERE)
from act import *; from face import mix,load; import copy
D=HERE+'data/'; IDLE=load(D+'idle_face.json'); one=lambda t:np.ones_like(np.asarray(t,float)); X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
PM=np.array([-26.0,-8.,6.5]); YM=-30.; PE=np.array([16.,0.,0.]); YE=12.; KE=.94; CAM=np.array([4.,405.,150.])   # places in the garden (also in photo.py)
def rot(yaw): a=np.radians(yaw); return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
RM,RE=rot(YM),rot(YE); W2M=lambda p:(np.asarray(p,float)-PM)@RM; dM=lambda v:np.asarray(v,float)@RM; E2W=lambda p:np.asarray(p)*KE@RE.T+PE; M2W=lambda p:np.asarray(p)@RM.T+PM
def cut(r,k=3): r.Q=r.Q[30:30+k].copy(); r.T=r.T[30:30+k].copy(); r.n=k; r.t=np.arange(k)/r.fps; return r
def out(r,n,K):
    """a quiet, even smile made by hand: the recorded smile is uneven and frowns"""
    f=mix(IDLE,28.5+r.t*0,calm=.0)
    for q in f: f[q]=[0.]*r.n
    for q,v in K.items():
        for x in(('l','r') if q!='jawopen' else ('',)): f['ctrl_expressions_'+q+x]=[v]*r.n
    r.save(D+'take_%s.json'%n,f)
def seg(p,a,b): u=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return float(np.linalg.norm(p-a-u*(b-a))),float(u)
def restq(r):
    n={}
    for b in r.N:
        i=r.ix[b]; q=np.array(r.S['loc'][b][3:]); n[i]=q if r.par[i]<0 else qn(qm(n[r.par[i]],q))
    return n
def aim(r,R,PL,roll,turn,nod=0.):
    """head: looks at the camera, turn = degrees to world +X, nod = down, roll = top of the head to world +X; the neck takes its part"""
    P,G=r.fk(); h=r.ix['head']; q0=restq(r)[h]; hp=P[0,h]*(KE if r is e else 1)@R.T+PL; f=unit(CAM-(hp+[0,8,8])); az=np.arctan2(f[0],f[1])+np.radians(turn); el=np.arcsin(f[2])-np.radians(nod); f=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)])
    u=np.array([np.sin(np.radians(roll)),0,np.cos(np.radians(roll))]); u=unit(u-f*(u@f)); T=frame(f@R,u@R)@frame(np.array([0,1.,0]),np.array([0,0,1.])).T; tgt=qn(qm(mq(T),q0)); d=qn(qm(tgt,qi(G[0,h]))); d=d*np.sign(d[3]); I=np.array([0,0,0,1.])
    for b,k in(('neck_01',.3),('neck_02',.4)): i=r.ix[b]; P,G=r.fk(); r.Q[:,i]=qn(qm(qi(G[0,r.par[i]]),qm(slerp(I,d,np.array(k)),G[0,i])))
    P,G=r.fk(); r.Q[:,h]=qn(qm(qi(G[0,r.par[h]]),tgt)); print('aim: head turns %.1f deg'%np.degrees(2*np.arccos(min(1,d[3]))))
def lean(r,L):
    for b,ax,k in L: r.add(b,ax,k)
CO,N0,HR=[float(eval(v)) if isinstance(eval(v),(int,float)) else eval(v) for v in os.environ.get('RH','7.5;[-.1,.75,.7];10.1').split(';')]; HV,PR,F0,PLm,F2=[.80,.50,-.28],dM(np.array(eval(os.environ.get('PR','(-.5,.6,-.6)')))),eval(os.environ.get('F0','[.85,-.3,.3]')),(-.5,-.45,-1.),[.25,.8,.6]
exec(os.environ.get('TAKE',''))
e=cut(Rig(D+'Enzo_Q_skel.json',D+'idle_21.json'))
# weight on his left leg, hip out to that side, ribs over it and to her, right shoulder low: a soft S
lean(e,[('pelvis',Y,-4.),('thigh_l',Y,-3.),('thigh_r',Y,5.),('thigh_r',X,9.),('calf_r',X,-15.),('spine_01',Y,1.5),('spine_02',Y,1.),('spine_03',Y,-2.),('spine_04',Y,-3.),('spine_05',Y,-3.),('spine_01',X,2.),('spine_04',X,1.5),('clavicle_r',Y,-1.),('clavicle_l',Y,4.)])
aim(e,RE,PE,-10.,-5.,-7.)
E0=e.fk()[0][0]; WT=E0[e.ix['upperarm_l']]+np.array([14.,11.,-53.5])
e.blend('l',e.reach('l',np.tile(WT,(e.n,1)),(.55,-1.,-.1),unit([-.10,.30,-.95]),unit([.80,.58,.10])),one); e.curl('l',dict(index=(14,20,10),middle=(20,24,12),ring=(24,28,14),pinky=(28,30,14),thumb=(6,8,6)),one)
W=np.tile([[-4.,20.,115.5]],(e.n,1)); e.blend('r',e.reach('r',W,(-2.3,-1.,-1.5),unit(HV),unit([.10,.84,.53])),one)
e.curl('r',dict(index=(24,30,16),middle=(30,36,20),ring=(36,40,22),pinky=(40,42,22),thumb=(10,12,8)),one)
P,G=e.fk(); P0E=P[0,e.ix['neck_01']]; w=lambda b:E2W(P[0,e.ix[b]]); S,L,H=w('upperarm_r'),w('lowerarm_r'),w('hand_r'); print('ENZO',{b:w(b).round(1).tolist() for b in('upperarm_r','lowerarm_r','hand_r','upperarm_l','hand_l','head','spine_04','pelvis')})
m=cut(Rig(D+'Maria40_P_skel.json',D+'idle_28.json'))
lean(m,[('pelvis',Y,2.),('thigh_l',Y,-2.),('thigh_r',Y,-2.),('spine_02',Y,2.),('spine_03',Y,3.),('spine_04',Y,3.),('spine_05',Y,2.),('spine_04',Z,3.),('clavicle_l',Y,-1.)])
aim(m,RM,PM,17.,3.,2.)
fa=unit(H-L); ua=unit(L-S); FI=('index','middle','ring','pinky'); pdist=lambda p,a,b:seg(p,a,b)[0]
def wrap(k,a,b,rad,th,hi=70):
    """each finger closes until a joint or the tip touches the arm (axis a-b, radius rad)"""
    C={x:(4,4,2) for x in FI}
    for x in FI:
        best=4
        for g in range(4,hi,3):
            C[x]=(g,g*1.05,g*.5); q=copy.deepcopy(m); q.curl(k,dict(C,thumb=th),one); P=q.fk()[0]; j=[M2W(P[0,q.ix['%s_%s_%s'%(x,i,k)]]) for i in('01','02','03')]; tip=j[2]+(j[2]-j[1])*.9; mid=(j[1]+j[2])/2
            if min(pdist(z,a,b) for z in(j[1],mid,j[2],tip,(tip+j[2])/2))<rad+.75: break
            best=g
        C[x]=(best,best*1.05,best*.5)
    m.curl(k,dict(C,thumb=th),one); print('wrap',k,{x:round(C[x][0]) for x in FI})
# right hand: on the top and front of his forearm, a little below the elbow, fingers over it
n0=np.array(N0); c=L+fa*CO; nrm=unit(n0-fa*np.dot(n0,fa)); f0=np.array(F0); fd=unit(f0-nrm*np.dot(f0,nrm)); WR=c+nrm*HR-fd*7.5
if not os.environ.get('ARMSDOWN'): m.blend('r',m.reach('r',np.tile(W2M(WR),(m.n,1)),PR,dM(fd),dM(nrm)),one)
wrap('r',L,H,4.4,(4,8,6))
# left arm: hangs relaxed behind his arm; the camera does not see it
WL=np.array(eval(os.environ.get('WL','(-15.,-24.,87.)')))
if not os.environ.get('ARMSDOWN'): m.blend('l',m.reach('l',np.tile(W2M(WL),(m.n,1)),dM(np.array([.1,-1.,.1])),dM(unit([.05,.12,-1.])),dM(unit([1.,-.3,0.]))),one); m.curl('l',dict(index=(8,10,5),middle=(8,10,5),ring=(10,12,6),pinky=(12,12,6),thumb=(4,4,4)),one)
P,G=m.fk(); v=lambda b:M2W(P[0,m.ix[b]]); print('MARIA',{b:v(b).round(1).tolist() for b in('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','head','spine_04')},'want',WL.round(1),WR.round(1))
def bend(P,i,k): a=P[0,i['hand_'+k]]-P[0,i['lowerarm_'+k]]; b=P[0,i['middle_01_'+k]]-P[0,i['hand_'+k]]; return round(float(np.degrees(np.arccos(unit(a)@unit(b)))),1)
print('wrist bend M',bend(P,m.ix,'l'),bend(P,m.ix,'r'),'E',bend(e.fk()[0],e.ix,'l'),bend(e.fk()[0],e.ix,'r'))
SM=dict(browraisein=.08,mouthcornerpull=.42,eyecheekraise=.22,eyesquintinner=.06,mouthdimple=.12,browraiseouter=.10,mouthupperlipraise=.03)
if not os.environ.get('TAKE'): out(m,'PhotoM',SM)
if not os.environ.get('TAKE'): out(e,'PhotoE',dict(SM,mouthcornerpull=.54,eyecheekraise=.20,eyesquintinner=.0,mouthupperlipraise=.10,browraisein=.02,browraiseouter=.10))
json.dump(P0E.tolist(),open(D+'photo_neck.json','w')); K=set(IDLE); print('unknown curves',[q for q in json.load(open(D+'take_PhotoE.json'))['curves'] if q not in K])

