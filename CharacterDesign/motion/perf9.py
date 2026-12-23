"""perf9.py (star 15): the gardener, 0:45 of the script, second version (Garden2): he STANDS at the raised bed, almost straight legs, small lean from the hips. The left hand holds a tomato stem at belly height, the right hand ties and pinches at the same stem (reach() with paths of the hands); then he stops and lifts his face to the light. The recording gives only the small life of the trunk. Plants go to the printed places."""
import sys,json,os,textwrap,copy; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); D=HERE+'data/'
from act import *; import retarget as X; from face import mix,load; from takes import brows; from stand import weight
STEM=np.array([3.,47.])
def path(t,K,s=5.):
    """K: [(time, point)]: the hand rests at each point and goes to the next with minimum-jerk steps; time = arrival"""
    v=np.broadcast_to(np.array(K[0][1],float),(len(t),3)).copy()
    for (a,p),(b,q) in zip(K,K[1:]): d=min(b-a,.62+np.linalg.norm(np.subtract(q,p))*.03); v+=np.subtract(q,p)*ease(t,b-d,b)[:,None]
    return X.smooth(v,s)
def main(name='Garden2'):
    IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json'); ns=globals(); s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]),ns)
    r=Rig(D+'Gardener_skel.json',D+'idle_28.json'); c=X.join([('static__m_documents_check',.3,12.5,1.)]); X.align(r,c); X.relax(r); r.P0G0=r.fk(f=0); c.P=c.P-(c.P.mean(0)[c.ix['Pelvis']]-c.P0[c.ix['Pelvis']])*[1,1,0]
    for K in('L Foot','R Foot'): c.P[:,c.ix[K]]=c.P0[c.ix[K]]
    rest=copy.deepcopy(r); X.apply(r,c,spine=.5,neck=.4); t=r.t; n=r.n; ix=r.ix; h=ix['head']; X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1); up=ease(t,5.6,7.2)*(1-ease(t,9.4,10.8)); br=np.sin(2*np.pi*t/4.4)
    weight(r,X=-1.8+2.6*ease(t,4.9,7.)-1.2*ease(t,9.6,11.),Y=-2.5,DROP=2.4-3.6*ease(t,4.9,7.),pitch=-5.)
    for b,v in dict(spine_01=-3.,spine_02=-2.,spine_03=-3.,spine_04=-3.,spine_05=-2.).items(): r.add(b,X_,v*(1-.6*up)+.35*br)
    for k,s_ in(('l',1),('r',-1)): r.add('clavicle_'+k,Z_,s_*7.); r.add('clavicle_'+k,Y_,s_*(4.-1.2*br))
    sw=np.stack([.35*np.sin(2*np.pi*t/3.9),.25*np.sin(2*np.pi*t/3.1+1),.2*np.sin(2*np.pi*t/4.7)],1)   # the stem moves a little in the hand
    p=lambda x,y,z:(STEM[0]+x,STEM[1]+y,z)
    TL=path(t,[(0,p(0,0,114)),(3.6,p(0,0,114)),(4.9,p(.5,.5,119)),(12,p(.5,.5,119))])+sw
    TR=path(t,[(0,p(-1.6,-.5,121)),(.9,p(-1.2,.6,122)),(1.7,p(-3.5,-2.,121)),(2.5,p(-1.4,.4,120)),(3.3,p(-6.,-4,116)),(4.3,p(-2.,0,128)),(5.2,p(-1.6,.6,127)),(6.9,p(-8.,-7,113)),(9.8,p(-8.,-7,113)),(11.,p(-1.6,0,124)),(12.2,p(-1.4,.5,123))])+sw
    CURL=dict(l=dict(index=(24,30,16),middle=(30,36,20),ring=(36,40,24),pinky=(38,42,24),thumb=(6,12,8)),r=dict(index=(26,34,16),middle=(32,38,20),ring=(36,40,22),pinky=(36,38,22),thumb=(8,14,10)))
    X.hands(r,rest,curl=3.,close=1.)
    for k,T,want,back,el in(('l',TL,(-.45,.85,.05),(.80,.35,.48),(.62,-.25,-.75)),('r',TR,(.40,.88,.0),(-.72,.25,.62),(-.86,-.12,-.50))):
        Q0=r.Q.copy(); r.curl(k,CURL[k],lambda x:np.ones_like(np.asarray(x,float))); QC=r.Q.copy(); fd=np.broadcast_to(unit(np.array(want,float)),(n,3)); bk=unit(np.array(back,float))
        for it in range(5):
            P,G=r.fk(); pinch=(P[:,ix['thumb_03_'+k]]+P[:,ix['index_03_'+k]])/2; w=P[:,ix['hand_'+k]]; W=T-(pinch-w) if it else T-fd*10.
            R=r.reach(k,W,el,fd,bk); r.blend(k,R,lambda x:np.ones_like(np.asarray(x,float))); P,G=r.fk(); fa=unit(P[:,ix['hand_'+k]]-P[:,ix['lowerarm_'+k]]); fd=unit(.62*fa+.38*np.array(want))
        pinch=(P[:,ix['thumb_03_'+k]]+P[:,ix['index_03_'+k]])/2; m=unit(P[:,ix['middle_01_'+k]]-P[:,ix['hand_'+k]]); print(k,'pinch off target max %.2f'%np.linalg.norm(pinch-T,axis=1).max(),'wrist bend',np.degrees(np.arccos((m*fa).sum(1)))[::60].round(),'thumb-index',np.linalg.norm(P[::60,ix['thumb_03_'+k]]-P[::60,ix['index_03_'+k]],axis=1).round(1))
    P,G=r.fk(); f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); pp=np.degrees(np.arcsin(f0[:,2])); y=np.degrees(np.arctan2(-f0[:,0],f0[:,1])); mid=X.smooth((TL+TR)/2,14); eye=P[:,h]+[0,9,7]; v=mid-eye; pd=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yd=np.degrees(np.arctan2(-v[:,0],v[:,1])); ps,ys=X.smooth(np.stack([pp,y],1),12).T
    pt=.55*pd*(1-up)+8*up; yt=.8*yd*(1-up)-24*up; yr=np.radians(ys); side=np.stack([np.cos(yr),np.sin(yr),0*yr],1)
    for b,g in(('neck_01',.3),('neck_02',.3),('head',.4)): r.add(b,Z_,(yt-ys)*g)
    for b,g in(('neck_01',.3),('neck_02',.3),('head',.4)): r.add(b,side,(pt-ps)*g)
    P,G=r.fk(); f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); print('now pitch',np.degrees(np.arcsin(f0[::30,2])).round(),'yaw',np.degrees(np.arctan2(-f0[::30,0],f0[::30,1])).round())
    f=brows(mix(IDLE,28.5+t%12,HAPPY,.12+.34*bump(t,6.2,7.4,8.8,10.),calm=.5)); w=lambda a,o:tuple(TR[min(int(a*30),n-1)]+np.array(o)); f=gaze(r,f,[(0,w(0,(1,2,0)))]+[(a,w(a,o)) for a,o in((.85,(1,2,2)),(1.9,(0,2,-1)),(2.8,(4,2,2)),(3.9,(1,2,3)),(4.8,(1,2,1)))]+[(5.35,(160,260,190)),(9.5,w(10.8,(1,2,1))),(11.3,w(11.3,(1,2,2)))],drift=.2); shut(f); f=blinks(r,f,[(5.4,.32),(7.6,.5),9.55,11.6],lids=.05)
    X.report(r,name); r.save(D+'take_%s.json'%name,f); P,G=r.fk(); np.savez(HERE+'../Saved/star15/%s.npz'%name,P=P,G=G,N=np.array(r.N),par=r.par,TL=TL,TR=TR); hh=P[:,h]-r.P0G0[0][0,h]*[1,1,0]; json.dump(dict(fps=r.fps,P=X.smooth(hh,12).round(3).tolist()),open(D+'track_%s.json'%name,'w')); print('length',t[-1])
main(*sys.argv[1:])
