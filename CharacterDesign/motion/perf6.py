"""perf6.py (star 15): the gardener, 0:45 of the script: he ties and looks after the tomato plants on their stakes in a raised garden bed, early light behind him; he stops for a moment and lifts his face to the light. Writes data/take_Garden1.json, track_Garden1.json. Prints the paths of the hands (the plants go there)."""
import sys,json,os,textwrap,copy; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); D=HERE+'data/'
from act import *; import retarget as X; from face import mix,load; from takes import brows; from scipy.ndimage import gaussian_filter1d
def soft(r,lim=14.):
    """wrists: the bend between forearm and hand is limited softly (tanh); movement stays"""
    P,G=r.fk(); i=r.ix
    for k in 'lr':
        h=i['hand_'+k]; a=unit(P[:,h]-P[:,i['lowerarm_'+k]]); m=unit(P[:,i['middle_01_'+k]]-P[:,h]); an=np.degrees(np.arccos(np.clip((a*m).sum(1),-1,1))); w=np.where(an>1,lim*np.tanh(an/lim)/np.maximum(an,1),1.); s=np.sin(np.radians(an))+1e-6; b=unit((np.sin(np.radians(an*(1-w)))/s)[:,None]*a+(np.sin(np.radians(an*w))/s)[:,None]*m); q=qn(np.concatenate([np.cross(m,b),1+(m*b).sum(-1,keepdims=True)],-1)); r.Q[:,h]=qn(qm(qi(G[:,r.par[h]]),qm(q,G[:,h]))); print('wrist',k,'before %.0f..%.0f'%(an.min(),an.max()))
def main(name='Garden1'):
    IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json'); ns=globals(); s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]),ns)
    r=Rig(D+'Gardener_skel.json',D+'idle_28.json'); c=X.join([('static__m_work_mid',1.6,9.8,.86),('static__m_work_mid',1.6,5.5,.86,1.4)]); X.align(r,c); X.relax(r); r.P0G0=r.fk(f=0); c.P=c.P-(c.P.mean(0)[c.ix['Pelvis']]-c.P0[c.ix['Pelvis']])*[1,1,0]; rest=copy.deepcopy(r); X.apply(r,c); X.hands(r,rest,curl=7.,close=1.); soft(r); t=r.t; ix=r.ix; h=ix['head']
    P,G=r.fk(); f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); p=np.degrees(np.arcsin(f0[:,2])); y=np.degrees(np.arctan2(-f0[:,0],f0[:,1])); print('head pitch',p[::30].round(),'yaw',y[::30].round())
    up=bump(t,5.4,6.9,8.6,10.2); mid=(P[:,ix['hand_l']]+P[:,ix['hand_r']])/2; mid=X.smooth(mid,18); eye=P[:,h]+[0,9,7]; v=mid+[0,8,10]-eye; pd=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yd=np.degrees(np.arctan2(-v[:,0],v[:,1])); ps,ys=X.smooth(np.stack([p,y],1),12).T
    pt=.6*pd*(1-up)+9*up; yt=.7*yd*(1-up)-24*up; yr=np.radians(ys); side=np.stack([np.cos(yr),np.sin(yr),0*yr],1)
    for b,g in(('neck_01',.3),('neck_02',.3),('head',.4)): r.add(b,(0,0,1),(yt-ys)*g)
    for b,g in(('neck_01',.3),('neck_02',.3),('head',.4)): r.add(b,side,(pt-ps)*g)
    P,G=r.fk(); f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); print('now pitch',np.degrees(np.arcsin(f0[::30,2])).round(),'yaw',np.degrees(np.arctan2(-f0[::30,0],f0[::30,1])).round())
    f=brows(mix(IDLE,28.5+t%12,HAPPY,.12+.34*bump(t,6.2,7.4,8.8,10.),calm=.5)); w=lambda a,o:tuple(mid[min(int(a*30),r.n-1)]+np.array(o)); f=gaze(r,f,[(0,w(0,(3,6,8)))]+[(a,w(a,o)) for a,o in((.9,(-6,6,4)),(1.9,(5,8,12)),(2.8,(-3,6,2)),(3.9,(7,6,8)),(4.7,(-4,6,6)))]+[(5.35,(160,260,190)),(9.0,w(9.,(3,6,6))),(10.1,w(10.1,(-5,6,4))),(11.3,w(11.3,(4,6,9)))],drift=.2); shut(f); f=blinks(r,f,[1.9,(5.4,.32),(7.6,.5),9.05,11.3],lids=.05)
    X.report(r,name); r.save(D+'take_%s.json'%name,f); P,G=r.fk(); np.savez(HERE+'../Saved/star15/%s.npz'%name,P=P,G=G,N=np.array(r.N),par=r.par); hh=P[:,h]-r.P0G0[0][0,h]*[1,1,0]; json.dump(dict(fps=r.fps,P=X.smooth(hh,12).round(3).tolist()),open(D+'track_%s.json'%name,'w')); print('length',t[-1])
    for k in 'lr': print(k,P[::20,ix['hand_'+k]].round().astype(int).tolist())
main(*sys.argv[1:])
