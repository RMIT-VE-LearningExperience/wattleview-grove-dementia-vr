"""perf5.py (star 15): Maria, 0:00 of the script: stands by her chair, looks at the framed photograph; hears "Maria? Morning"; eyes, then head, then shoulders turn to David; her eyes search his face; no answer. Writes data/take_Maria1.json, track_Maria1.json. Feet stay in place."""
import sys,json,os,textwrap,copy; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); D=HERE+'data/'
from act import *; import retarget as X; from face import mix,load; from takes import brows; from trunk import keepout
PHOTO=np.array([-8.,172.,146.]); DAVID=np.array([-150.,165.,170.])   # component space of Maria (+X her left)
def soft(r,keep=(.6,.42)):
    """straighter wrists: the hand direction goes back toward the forearm (shortest turn); keep = part of the old bend that stays (left, right)"""
    P,G=r.fk()
    for k,w in zip('lr',keep):
        i=r.ix; h=i['hand_'+k]; a=unit(P[:,h]-P[:,i['lowerarm_'+k]]); m=unit(P[:,i['middle_01_'+k]]-P[:,h]); b=unit(m*w+a*(1-w)); q=qn(np.concatenate([np.cross(m,b),1+(m*b).sum(-1,keepdims=True)],-1)); r.Q[:,h]=qn(qm(qi(G[:,r.par[h]]),qm(q,G[:,h])))
def living(r):
    """review note: no stiff shoulders, no arms like a mirror picture. Breath, slow weight shift, shoulder line not level; right arm hangs softly, left forearm stays in front of her"""
    t=r.t; X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1); w=lambda k,v:float(os.environ.get(k,v)); br=np.sin(2*np.pi*t/3.7-.6)+.2*np.sin(4*np.pi*t/3.7); lag=np.sin(2*np.pi*t/3.7-1.); sh=np.sin(2*np.pi*(t+.4)/8.3)*.7+.9*ease(t,6.8,8.6)
    for b,v in dict(spine_01=1.4,spine_02=1.2,spine_03=.4,spine_04=-2.0,spine_05=-2.4).items(): r.add(b,Y_,v+.6*sh); 
    for b in('spine_04','spine_05'): r.add(b,X_,.55*br)
    for b in('spine_03','spine_04'): r.add(b,Z_,1.4*sh)
    for k,s,dr in(('l',1,w('DL',5.)),('r',-1,w('DR',8.))):
        q=dr-1.7*br; r.add('clavicle_'+k,Y_,s*q); r.add('upperarm_'+k,Y_,-s*q*.8); cf=w('CF',8.); r.add('clavicle_'+k,Z_,s*cf); r.add('upperarm_'+k,Z_,-s*cf*.8)
    r.add('upperarm_r',X_,w('UR',20.)+1.2*lag+1.5*sh); r.add('lowerarm_r',X_,-w('FR',47.)+1.5*lag); r.add('upperarm_r',Y_,w('AR',-1.))
    r.add('upperarm_l',X_,w('UL',12.)+.8*lag); r.add('lowerarm_l',X_,w('FL',-40.)+1.2*lag); r.add('lowerarm_l',Z_,-w('IL',2.))
W_=lambda k,v:float(os.environ.get(k,v))
def main(name='Maria1'):
    IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json'); SAD=load(D+'mh/mhc_mh002_fmn_b_facialloop_sad_f_s001.json')
    ns=globals(); s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]),ns)
    r=Rig(D+'Maria82_R2_skel.json',D+'idle_28.json'); c=X.join([('old_stand',1.,None,1.)]); print('recording',c.n/30.)
    if c.n<400: c=X.join([('old_stand',1.,None,.72)])
    X.align(r,c); X.relax(r,palm=(80,80)); r.P0G0=r.fk(f=0); k=0; c.P=c.P-(c.P.mean(0)[c.ix['Pelvis']]-c.P0[c.ix['Pelvis']])*[1,1,0]
    for K in('L Foot','R Foot'): c.P[:,c.ix[K]]=c.P0[c.ix[K]]   # feet stand still
    rest=copy.deepcopy(r); X.apply(r,c,spine=.55,neck=.35,free=.8); [r.add(b,(1,0,0),np.full(r.n,float(v))) for b,v in dict(spine_01=W_('B1',15),spine_02=W_('B2',12),spine_03=W_('B3',1),spine_04=W_('B4',-6),spine_05=W_('B5',-7)).items()]; X.hands(r,rest,curl=W_('CU',17),close=W_('CL',4))
    t=r.t; n=r.n; ix=r.ix; h=ix['head']
    # trunk turns a little, late and slow; the head does the main part
    tt=ease(t,6.9,9.1)
    for b,v in dict(spine_02=4,spine_03=4,spine_04=5,spine_05=4).items(): r.add(b,(0,0,1),v*tt)
    from stand import weight; weight(r,X=1.6+.9*tt+.3*np.sin(2*np.pi*t/7.9),Y=W_('HY',3.6),DROP=-2.6-.8*tt,pitch=W_('PI',4)); living(r); keepout(r,'Maria82'); soft(r)
    P,G=r.fk(); eye=P[:,h]+qr(G[:,h],np.broadcast_to(qr(qi(r.P0G0[1][0,h]),np.array([0,9.,7.])),(n,3)))
    def aim():
        P,G=r.fk(); f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); return np.degrees(np.arcsin(f0[:,2])),np.degrees(np.arctan2(-f0[:,0],f0[:,1]))   # pitch, yaw (+ = to her right)
    def want(p): v=p-eye; return np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))),np.degrees(np.arctan2(-v[:,0],v[:,1]))
    p,y=aim(); ps,ys=X.smooth(np.stack([p,y],1),14).T; pa,ya=want(PHOTO); pb,yb=want(DAVID)
    lift=ease(t,6.15,6.75); w=ease(t,6.65,8.25); over=bump(t,7.9,8.4,8.6,9.4); lean=ease(t,1.,4.5)
    pt=(pa*.55-2*lean)*(1-w)+(pb*.5)*w+1.5*lift*(1-w)-1.8*ease(t,10.2,11.6); yt=(ya*.8)*(1-w)+(yb*.84)*w+1.2*over+2.0*np.sin(2*np.pi*t/7.)*(1-w)*.5
    roll=2.5*lean*(1-w)-4.0*ease(t,8.6,10.0)   # the head goes a little to the side when she does not find the name
    dp,dy=pt-ps,yt-ys; print('head start pitch %.0f yaw %.0f; targets photo %.0f/%.0f david %.0f/%.0f'%(ps[0],ys[0],pa[0],ya[0],pb[-1],yb[-1]))
    yr=np.radians(ys)
    for b,g in(('neck_01',.32),('neck_02',.28),('head',.40)): r.add(b,(0,0,1),dy*g); 
    p,y=aim(); yr=np.radians(X.smooth(y[:,None],6)[:,0]); side=np.stack([np.cos(yr),np.sin(yr),0*yr],1); fw=np.stack([-np.sin(yr),np.cos(yr),0*yr],1); dp=pt-X.smooth(p[:,None],14)[:,0]
    for b,g in(('neck_01',.32),('neck_02',.28),('head',.40)): r.add(b,side,dp*g)
    p2,y2=aim(); 
    if abs(p2[30]-pt[30])>4: 
        print('pitch sign wrong',p2[30],pt[30]); [r.add(b,side,-2*dp*g) for b,g in(('neck_01',.32),('neck_02',.28),('head',.40))]
    for b,g in(('neck_02',.4),('head',.6)): r.add(b,fw,roll*g)
    p2,y2=aim(); print('pitch',p2[::30].round(),'\nyaw',y2[::30].round())
    # face: sad and confused, no smile. A heavy look at the photograph; then the brows ask, the lips look for the name and do not find it
    f=brows(mix(IDLE,21+t%14,HAPPY,0*t,calm=.4))
    f=gaze(r,f,[(0,PHOTO+[5,0,3]),(1.5,PHOTO+[-6,0,1]),(3.1,PHOTO+[5,0,4]),(4.4,PHOTO+[4.5,0,2]),(5.5,PHOTO+[-6,0,2]),(6.62,DAVID+[0,0,2]),(8.45,DAVID+[4,2,2]),(8.95,DAVID+[-3,-3,2]),(9.5,DAVID+[1,0,-7]),(10.05,DAVID+[4,2,3]),(10.9,np.array([-95.,175.,118.])),(11.9,DAVID+[1,0,1])],maxi=(32,24),drift=.2,seed=4)
    shut(f); ask=ease(t,8.5,9.7); lost=ease(t,10.3,11.3); word=bump(t,9.45,9.8,9.95,10.3)+.7*bump(t,10.35,10.6,10.7,11.0); K=W_('SAD',1.)
    for n,v in dict(browraisein=.26+.24*ask-.06*lost,browlateral=.10+.10*ask,browdown=.05+.10*ask,browraiseouter=0*t,eyesquintinner=.08+.10*ask,mouthcornerdepress=.17+.05*ask+.12*lost,jawchinraised=.05+.10*lost,mouthstretch=.05*ask,mouthlowerlipdepress=.07*word,mouthlipspress=.10*lost,mouthdimple=0*t).items(): add(r,f,n,K*v)
    for n in('mouthdimple','mouthcornerpull','eyecheekraise'):
        for q in 'lr': f['ctrl_expressions_'+n+q]=[0.]*r.n
    f['ctrl_expressions_jawopen']=np.round(.075*word,4).tolist()
    f=blinks(r,f,[1.2,(4.35,.36),(6.5,.32),(7.45,.34),(10.88,.42),13.2],lids=.05)
    X.report(r,name); r.save(D+'take_%s.json'%name,f); P,G=r.fk(); hh=P[:,h]-r.P0G0[0][0,h]*[1,1,0]; json.dump(dict(fps=r.fps,P=X.smooth(hh,12).round(3).tolist()),open(D+'track_%s.json'%name,'w')); np.savez(HERE+'../Saved/star15/%s.npz'%name,P=P,G=G,N=np.array(r.N))
    for k in 'lr': a=ix['foot_'+k]; print('foot',k,'moves',np.ptp(P[:,a],axis=0).round(2)); 
    print('head at',P[0,h].round(1),P[-60,h].round(1),'length',t[-1])
main(*sys.argv[1:])
