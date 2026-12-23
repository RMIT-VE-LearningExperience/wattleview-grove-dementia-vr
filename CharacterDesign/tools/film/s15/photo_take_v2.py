"""photo_take.py : the pose of the photograph as in the illustration of the team: Maria holds his arm with both hands, his forearm is across his front, heads together -> data/take_PhotoM.json, take_PhotoE.json"""
import sys; HERE='/path/to/CharacterDesign/motion/'; sys.path.insert(0,HERE)
from act import *; from face import mix,load; from takes import brows
D=HERE+'data/'; IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json'); one=lambda t:np.ones_like(np.asarray(t,float)); X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
PM=np.array([-19.,-7.,5.5]); YM=-28.; PE=np.array([17.,0.,2.5]); YE=5.   # places in the garden (also in photo.py)
def rot(yaw): a=np.radians(yaw); return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
RM,RE=rot(YM),rot(YE); W2M=lambda p:(np.asarray(p,float)-PM)@RM; dM=lambda v:np.asarray(v,float)@RM; E2W=lambda p:np.asarray(p)@RE.T+PE; M2W=lambda p:np.asarray(p)@RM.T+PM; dE=lambda v:np.asarray(v,float)@RE
def cut(r,k=3):
    r.Q=r.Q[30:30+k].copy(); r.T=r.T[30:30+k].copy(); r.n=k; r.t=np.arange(k)/r.fps; return r
def out(r,n,k,calm=.2,more={}):
    f=mix(IDLE,28.5+r.t*0,HAPPY,np.full(r.n,k),calm=calm); f=brows(f)
    for q in f:
        if any(x in q for x in('eyelook','eyeblink','eyewiden','browdown','browraise','nosewrinkle')): f[q]=[0.]*r.n
    for q,v in more.items(): f['ctrl_expressions_'+q]=[v]*r.n
    r.save(D+'take_%s.json'%n,f)
def seg(p,a,b): u=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return float(np.linalg.norm(p-a-u*(b-a))),float(u)
e=cut(Rig(D+'Enzo_Q_skel.json',D+'idle_21.json'))
for b,k in(('spine_03',-1.),('neck_01',-2.),('neck_02',-2.),('head',-3.5)): e.add(b,Y,k)
e.add('head',Z,-6.); e.add('head',X,3.); e.add('neck_02',X,2.); e.add('clavicle_r',Y,3.)
W=np.tile([[-6.,20.,109.]],(e.n,1)); R=e.reach('r',W,(-1.3,-1.,-.3),unit([.93,.22,-.30]),unit([.12,.80,.58])); e.blend('r',R,one)
e.curl('r',dict(index=(28,32,16),middle=(34,38,20),ring=(38,42,22),pinky=(42,44,22),thumb=(10,12,8)),one)
P,G=e.fk(); w=lambda b:E2W(P[0,e.ix[b]]); S,L,H=w('upperarm_r'),w('lowerarm_r'),w('hand_r'); print('ENZO shoulder',S.round(1),'elbow',L.round(1),'wrist',H.round(1),'head',w('head').round(1),'spine4',w('spine_04').round(1))
m=cut(Rig(D+'Maria40_P_skel.json',D+'idle_28.json'))
for b,k in(('spine_03',2.),('spine_04',1.5),('neck_01',3.),('neck_02',3.),('head',5.)): m.add(b,Y,k)
m.add('neck_02',Z,7.); m.add('head',Z,11.); m.add('clavicle_l',Y,-2.)
fa=unit(H-L); ua=unit(L-S)
FI=('index','middle','ring','pinky')
def pdist(p,a,b): return seg(p,a,b)[0]
def wrap(k,a,b,rad,th,hi=70):
    """each finger closes until a joint or the tip touches the arm (axis a-b, radius rad)"""
    C={x:(4,4,2) for x in FI}
    for x in FI:
        best=4
        for g in range(4,hi,3):
            C[x]=(g,g*1.05,g*.5); q=m.copy() if hasattr(m,'copy') else copy.deepcopy(m); q.curl(k,dict(C,thumb=th),one); P=q.fk()[0]; j=[M2W(P[0,q.ix['%s_%s_%s'%(x,i,k)]]) for i in('01','02','03')]; tip=j[2]+(j[2]-j[1])*.9; mid=(j[1]+j[2])/2
            if min(pdist(z,a,b) for z in(j[1],mid,j[2],tip,(tip+j[2])/2))<rad+.75: break
            best=g
        C[x]=(best,best*1.05,best*.5)
    m.curl(k,dict(C,thumb=th),one); print('wrap',k,{x:round(C[x][0]) for x in FI})
import copy
# right hand: on the top and front of his forearm, a little below the elbow, fingers over it
n0=np.array([-.30,.80,.52]); c=L+fa*7.5; nrm=unit(n0-fa*np.dot(n0,fa)); f0=np.array([.80,.05,.55]); fd=unit(f0-nrm*np.dot(f0,nrm)); WR=c+nrm*7.9-fd*7.5
m.blend('r',m.reach('r',np.tile(W2M(WR),(m.n,1)),(-.35,.55,-1.),dM(fd),dM(nrm)),one); wrap('r',L,H,4.6,(4,8,6))
# left hand: between his arm and his ribs, fingers come over the front of the upper arm
q=L-ua*8.; inn=np.array([1.,0,0]); inn=unit(inn-ua*np.dot(inn,ua)); f2=unit(np.array([.25,.95,.22])); WL=q+inn*7.8-np.array([0,1.,0])*5.
m.blend('l',m.reach('l',np.tile(W2M(WL),(m.n,1)),(-.5,-.45,-1.),dM(f2),dM(inn)),one); wrap('l',S,L,5.6,(8,8,6),90)
P,G=m.fk(); v=lambda b:M2W(P[0,m.ix[b]])
print('MARIA shoulders',v('upperarm_l').round(1),v('upperarm_r').round(1),'elbows',v('lowerarm_l').round(1),v('lowerarm_r').round(1),'wrists',v('hand_l').round(1),v('hand_r').round(1),'want',WL.round(1),WR.round(1),'head',v('head').round(1))
def bend(P,i,k): a=P[0,i['hand_'+k]]-P[0,i['lowerarm_'+k]]; b=P[0,i['middle_01_'+k]]-P[0,i['hand_'+k]]; return round(float(np.degrees(np.arccos(unit(a)@unit(b)))),1)
print('wrist bend M',bend(P,m.ix,'l'),bend(P,m.ix,'r'),'E',bend(e.fk()[0],e.ix,'r'))
for k,(a,b) in dict(r=(L,H),l=(S,L)).items(): print(k,{b_:seg(v(b_+'_'+k),a,b)[0].__round__(1) for b_ in('index_01','index_02','index_03','middle_02','middle_03','pinky_02','pinky_03','thumb_03','hand','lowerarm')})
E=W2M(v('lowerarm_r')); print('elbow R in her space',E.round(1),'wrist',W2M(v('hand_r')).round(1))
out(m,'PhotoM',.55,more=dict(eyesquintinnerl=.05,eyesquintinnerr=.05,browraiseinl=.12,browraiseinr=.12)); out(e,'PhotoE',.62,more=dict(eyesquintinnerl=.05,eyesquintinnerr=.05,browraiseinl=.2,browraiseinr=.2,browraiseouterl=.12,browraiseouterr=.12))
