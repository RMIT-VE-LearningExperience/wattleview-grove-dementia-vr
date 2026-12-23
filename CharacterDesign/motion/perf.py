"""perf.py NAME [TAKE] : version 2 takes = recorded human movement (Microsoft Rocketbox, MIT) on our persons, an own edit for each personality, eyes with targets, and the face.
Writes data/take_<TAKE>.json (for bake.py) and data/track_<TAKE>.json (soft path of the head for the camera). SHOTS2[NAME] for clip.py."""
import sys,os; HERE='/path/to/CharacterDesign/motion/'; sys.path.insert(0,HERE)
HERE_='/path/to/CharacterDesign/motion/'   # data/join_*.json = solved by joinfit.py: the finger tips touch and do not go through each other
SHOTS2=dict(
 David=[dict(t=(0,4.1),a=(-26,-14),d=(196,212),z=(112,148),up=(8,0),fov=33,f=5.6,track=.5),dict(t=(4.1,7.6),a=(-16,-6),d=(175,158),z=(169,169),y=5,up=-2,fov=21.5,f=4.,near=3,track=1.),dict(t=(7.6,11.8),a=(-14,-6),d=(640,605),z=(93,93),up=16,fov=34.5,f=5.6)],
 Maria82=[dict(t=(0,5.0),a=(24,14),d=(530,490),z=(79,79),up=(14,10),fov=34.5,f=5.6,track=.55),dict(t=(5.0,8.4),a=(-14,-6),d=(178,160),z=(141,141),y=10,up=-2,fov=21.5,f=5.6,near=3,track=1.),dict(t=(8.4,13.0),a=(-24,-13),d=(262,240),z=(119,122),up=(8,4),fov=35.5,f=5.6,near=3,track=.8)],
)
ST=dict(David='idle_33',Enzo='idle_21',Gardener='idle_28',Maria82='idle_28')
if __name__=='__main__':
    from act import *; import retarget as X; from face import mix,load; from takes import brows; D=HERE+'data/'; IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json')
    E='ctrl_expressions_eyelook'
    def gaze(r,f,targets,maxi=(27,18),drift=.35,seed=1):
        """eyes go to points in space (component space of the start). targets: [(time, (x,y,z))]; fast eye jumps, tiny live drift; more than the limit: the head must turn"""
        P,G=r.fk(); h=r.ix['head']; P0,G0=r.P0G0; eye=P[:,h]+qr(G[:,h],np.broadcast_to(qr(qi(G0[0,h]),np.array([0,9.,7.])),(r.n,3))); t=r.t; T=np.repeat(np.array([targets[0][1]],float),r.n,0)
        for a,p in targets[1:]: u=ease(t,a-.035,a+.035)[:,None]; T=T*(1-u)+np.array(p)*u
        dl=qm(G[:,h],qi(G0[0,h])); v=qr(qi(dl),T-eye); yaw=np.degrees(np.arctan2(v[:,0],v[:,1])); pit=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); g=np.random.default_rng(seed); k=int(r.n/12)+2; st=lambda:np.interp(t,np.sort(np.r_[0,g.uniform(0,t[-1],k)]),g.normal(0,1,k+1))   # small jumps
        yaw=yaw+drift*np.round(st(),0)*1.6; pit=pit+drift*np.round(st(),0); info=(yaw.min().round(),yaw.max().round(),pit.min().round(),pit.max().round()); yaw=np.clip(yaw,-maxi[0],maxi[0]); pit=np.clip(pit,-maxi[1],maxi[1])
        bl=np.clip(np.array(f['ctrl_expressions_eyeblinkl']),0,1)
        for s in 'lr': f[E+'left'+s]=np.clip(yaw/40,0,1).round(4).tolist(); f[E+'right'+s]=np.clip(-yaw/40,0,1).round(4).tolist(); f[E+'up'+s]=np.clip(pit/32,0,1).round(4).tolist(); f[E+'down'+s]=np.clip(-pit/38,0,1).round(4).tolist()
        print('gaze yaw %d..%d pitch %d..%d'%info); return f
    def blinks(r,f,times,dur=.3,lids=0.):
        """own blinks: fast down, slow up"""
        t=r.t; b=np.zeros(r.n)
        for x in times:
            d=dur
            if isinstance(x,tuple): x,d=x
            b=np.maximum(b,ease(t,x-.3*d,x)*(1-ease(t,x+.08*d,x+.75*d)))
        for s in 'lr': f['ctrl_expressions_eyeblink'+s]=np.clip(b+lids*(1-b),0,1).round(4).tolist(); f['ctrl_expressions_eyewiden'+s]=[0.]*r.n
        return f
    def stance(r):
        """Maria: the approved stoop is the stance"""
        S=json.load(open(D+'maria_stand.json'))['D']
        for b,i in r.ix.items():
            if b in S: r.Q[:,i]=qn(np.array(S[b][0][3:])); r.T[:,i]=S[b][0][:3]
    def add(r,f,name,w):
        """more of one face control on both sides; w(t) 0..1"""
        for s in 'lr':
            k='ctrl_expressions_'+name+s
            if k not in f: k='ctrl_expressions_'+name
            f[k]=np.clip(np.array(f.get(k,[0.]*r.n))+w,0,1).round(4).tolist()
    def shut(f):
        """closed lips: a quiet smile"""
        for k in f:
            g=0. if any(x in k for x in('jawopen','lowerlipdepress','lipspart')) else .25 if 'upperlipraise' in k else .5 if 'squintinner' in k else 1.
            if g<1: f[k]=[v*g for v in f[k]]
    def start(n,parts,**kw):
        r=Rig(D+n+'_skel.json',D+ST[n]+'.json')
        if n=='Maria82': stance(r)
        X.relax(r,**kw.pop('relax',{})); r.P0G0=r.fk(f=0); c=X.join(parts); sh=kw.pop('home',None)
        if sh is not None: k=int(sh*30); c.P=c.P-c.P[k,c.ix['Pelvis']]*[1,1,0]
        import copy; rest=copy.deepcopy(r); hk=kw.pop('hands',{}); real=kw.pop('real',None); X.apply(r,c,**kw)
        if isinstance(real,dict): X.realtalk(r,rest=rest,**real)   # arms, wrists, fingers of a recorded talk
        elif real: X.realarms(r,real)   # the same from the MetaHuman performances
        else: X.hands(r,rest,**hk)
        if os.path.exists(D+n+'_trunk.json'): from trunk import keepout; keepout(r,n)   # arms stay outside the clothes of the trunk
        return r
    def david():   # friendly, quick, task first: listens and nods, talks with open hands, invites to sit down
        r=start('David',[('static__m_gestic_talk_relaxed_01',1.1,5.9,1.),('static__m_gestic_listen_accept_04',.2,None,.95,.7),('static__m_gestic_talk_relaxed_02',2.3,7.4,1.,.6)],real=dict(name='1_wayne_1_10_10',s0=241.5,speed=.9)); t=r.t
        f=brows(mix(IDLE,33.4+t%14,HAPPY,.16+.34*bump(t,4.3,5.3,6.8,8.0)+.30*bump(t,9.2,10.0,12.5,13),calm=.6)); you=(-22,190,150); seat=(80,230,78)
        f=gaze(r,f,[(0,you),(1.4,(25,170,120)),(2.2,you),(8.2,seat),(9.05,you),(10.6,(-6,190,146))]); return blinks(r,f,[1.42,3.3,5.2,8.2,9.08,11.2]),r
    def maria82():   # 82, dementia: slow short steps, stops because she lost her reason to walk; stares; a voice brings her back; looks at her own hand as if it is not hers; late warm smile
        r=start('Maria82',[('xyz__f_waiting_walk',7.2,11.9,1.),('static__f_gestic_listen_sad_01',.2,1.8,.6,.9),('static__f_idle_look_around_03',.5,1.9,.5,.9),('static__f_idle_finger_nail_01',.1,2.2,.72,.9),('static__f_idle_finger_nail_01',3.2,5.4,.68,.6)],real=dict(name='10_kieks_1_1_1',s0=0,tmap=[(0,336.),(4,340.5),(8.0,345.7),(9.3,346.75),(11.0,348.1),(13.4,348.9)],join=dict(curve=json.load(open(HERE_+'data/join_Maria82.json'))),armon=(4.2,5.4),fwd=lambda t:10*ease(t,9,10.5)),home=4.4,arm=.8,spine=.8,footz=.8,neck=lambda t:1-.5*bump(t,5.2,6.2,7.6,8.4)); t=r.t
        f=brows(mix(IDLE,21+t%14,HAPPY,.46*ease(t,11.2,12.3),calm=.35)); lost=(-25,320,150); voice=(-150,240,146); hands=(-17,36,122)
        f=gaze(r,f,[(0,(60,120,60)),(2.6,(20,200,80)),(4.2,lost),(7.1,voice),(7.9,(90,240,142)),(9.05,hands),(11.0,voice)],drift=.2)
        shut(f)
        w=.42*bump(t,6.9,7.5,8.6,9.4)+.34*bump(t,8.8,9.4,10.6,11.4); add(r,f,'browraisein',w); add(r,f,'browlateral',.5*w)
        return blinks(r,f,[.9,(3.9,.45),(6.9,.5),8.65,(9.7,.4),10.3,11.6],lids=.04+.12*bump(t,4.2,5.2,6.6,7.0)),r
    n=sys.argv[1]; K=sys.argv[2] if len(sys.argv)>2 else n+'2'; f,r=globals()[n.lower()](); X.report(r,n); np.savez('/tmp/perf_%s.npz'%K,P=P_[0],N=np.array(r.N),par=r.par) if (P_:=r.fk()) else 0; r.save(D+'take_'+K+'.json',f); P,G=r.fk(); h=P[:,r.ix['head']]-r.P0G0[0][0,r.ix['head']]; json.dump(dict(fps=r.fps,P=X.smooth(h,9).round(3).tolist()),open(D+'track_'+K+'.json','w')); print('length %.2f'%r.t[-1],r.info)
