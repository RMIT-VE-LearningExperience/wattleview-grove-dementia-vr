"""perf8.py = perf7.py with a human posture (softer shoulders): shoulders low and forward, shoulder line not level, soft upper back, breath and weight shift, free arm bent, elbow of the board arm at the waist. perf7: (replaces the two-handed hold): David holds the board with ONE hand (left, lower corner, fingers under it, elbow at the waist, board low and near the belly), the right arm hangs. David: body and head from the recording, the CLIPBOARD has its own path and the hands hold it (grip.py, hold.py). Writes data/take_David6.json, track_David6.json, board_David6.json (path of the board, component space)."""
import sys,json,os,textwrap,copy; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); D=HERE+'data/'
from concurrent.futures import ProcessPoolExecutor; from act import *; import retarget as X; from face import mix,load; from takes import brows; from hold import arms,board,Hand
def one(a):
    from grip import Hand,solve,pen,cross_,contact; k,B,S,la,lb,kw=a; H=Hand(k); g=solve(H,B,S,la,lb,verbose=False,**kw); V=g['V']
    for _ in range(3):   # again from the result, now with every skin point that goes through the board
        a_,b_=V[H.E[:,0]],V[H.E[:,1]]; m=np.nonzero((a_[:,2]>0)!=(b_[:,2]>0))[0]; c_=np.array([cross_(V,H.E[[i]]).max() for i in m]); X_=np.unique(H.E[m[c_>.02]]) if len(m) else []
        if not len(X_): break
        near=np.nonzero(np.min(np.linalg.norm(H.V[:,None]-H.V[X_][None,::2],axis=2),axis=1)<.7)[0]; g=solve(H,B,S,la,lb,verbose=False,start=g['full'],extra=near,**kw); V=g['V']
    c=contact(H,V); bad=cross_(V,H.E).max()+2*pen(H,V).max()+3*max(abs(x) for x in c.values()); return k,bad,(kw,{f:round(x,2) for f,x in c.items()},round(float(cross_(V,H.E).max()),2)),{q:g[q] for q in('w','q','x','sw')}
def right(r,rest):
    """the right arm hangs relaxed: MetaHuman's own idle arm, not the recording"""
    k=np.arange(r.n)%(2*len(rest.Q)-2); k=np.where(k>=len(rest.Q),2*len(rest.Q)-2-k,k); own=r.Q.copy(); X.hands(r,rest,curl=5.,close=1.)
    for b,i in r.ix.items():
        if b in('clavicle_r','upperarm_r','lowerarm_r','hand_r'): r.Q[:,i]=X.smooth(rest.Q[k,i],3); r.Q[:,i]=qn(r.Q[:,i])
def posture(r):
    """+X left, +Y front, +Z up"""
    t=r.t; X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1); w=lambda k,v:float(os.environ.get(k,v)); up=ease(t,5.6,7.0)
    br=np.sin(2*np.pi*t/4.3-.9)+.22*np.sin(4*np.pi*t/4.3); sh=-np.cos(2*np.pi*(t+.6)/9.)*.6+ease(t,5.7,7.4)*.9-.3   # breath; slow weight shift, and the trunk opens when he looks up
    for b,v in dict(spine_01=2.,spine_02=0.,spine_03=-3.5,spine_04=-5.5,spine_05=-4.5).items(): r.add(b,X_,v*(1-.45*up)+(.35*br if b in('spine_04','spine_05') else 0))
    for b,v in dict(spine_01=1.3,spine_02=1.3,spine_03=.6,spine_04=-2.6,spine_05=-2.9).items(): r.add(b,Y_,v+.55*sh)   # hip line and shoulder line are not parallel
    for b in('spine_03','spine_04'): r.add(b,Z_,1.6*sh)
    lag=np.sin(2*np.pi*t/4.3-1.25)
    for k,s,dr,pr in(('l',1,w('DROPL',8.),w('PROL',9.)),('r',-1,w('DROPR',10.),w('PROR',6.))):
        q=dr-1.5*br-(2.*up if k=='l' else 0); r.add('clavicle_'+k,Y_,s*q); r.add('clavicle_'+k,Z_,s*(pr*(1-.35*up)))
        r.add('upperarm_'+k,Y_,-s*(q*.8))
    r.add('upperarm_r',X_,-w('BACK',3.)+1.6*lag+2.5*sh); r.add('upperarm_r',Y_,w('AB',12.7)+.8*lag+w('AB2',3.8)*X.smooth(np.clip((t-4.5)/2.2,0,1),8)); r.add('lowerarm_r',X_,w('FLEX',2.)+1.8*np.sin(2*np.pi*t/4.3-1.7)+0.*up); r.add('lowerarm_r',Y_,-w('IN',4.))
def main():
    IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json')
    ns=globals(); s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]),ns)
    r=Rig(D+'David_R2_skel.json',D+'idle_33.json'); c=X.join([('static__m_documents_check',.3,12.5,1.)]); X.align(r,c); X.relax(r); r.P0G0=r.fk(f=0); rest=copy.deepcopy(r); X.apply(r,c); t=r.t; n=r.n; right(r,rest); posture(r); from stand import weight; tw=ease(t,5.2,7.6); weight(r,X=-(2.6-1.1*tw)+.25*np.sin(2*np.pi*t/7.3),DROP=(3.4-1.3*tw))
    i=r.ix['pelvis']; d=r.Tp-(r.off[i]-np.array([0,.215,10.986])); r.Tp=r.Tp-d; r.P0G0[0][:]+=d   # the true place of the pelvis in Unreal (measured with live.py: pelvis = track + (0,.215,10.986)); before: 6.1 cm too low
    # --- path of the board: in front of the chest, soft
    P,G=r.fk(); ix=r.ix; SL,SR=P[:,ix['upperarm_l']],P[:,ix['upperarm_r']]; i0=slice(45,300); mid=X.smooth((SL+SR)/2,14); u=X.smooth(SL-SR,20); hd=np.cross(np.broadcast_to([0,0,1.],u.shape),unit(u*[1,1,0])); hd=unit(hd)
    up=ease(t,5.55,6.75); T0=float(os.environ.get('TILT',36)); rng=np.random.default_rng(5); ns_=lambda sec,a:X.smooth(np.interp(t,np.arange(0,t[-1]+sec,sec),rng.normal(0,1,len(np.arange(0,t[-1]+sec,sec))))[:,None],sec*9)[:,0]*a
    shift=ease(t,2.7,3.3)*(1-ease(t,5.2,5.9))   # he brings the page a little nearer to read the last lines
    e=lambda k,v:float(os.environ.get(k,v)); yawb=np.radians(e('YAW',-9)); hb=np.stack([hd[:,0]*np.cos(yawb)-hd[:,1]*np.sin(yawb),hd[:,0]*np.sin(yawb)+hd[:,1]*np.cos(yawb),0*t],1); lat=np.stack([hd[:,1],-hd[:,0],0*t],1)
    dist=e('DIST',37.)-1.*shift+1.0*up+ns_(1.1,.3); z=e('Z',115.)+1.5*shift-3.*up+ns_(1.3,.25)+.2*np.sin(2*np.pi*t/4.1); tilt=T0+3*shift-7*up+ns_(1.2,.8); roll=e('ROLL',5.)+ns_(1.6,.7)-2*up; C=mid+hd*dist[:,None]+lat*e('LAT',8.); C[:,2]=z; B=[board(C[f],hb[f],tilt[f],roll[f]) for f in range(n)]; BQ=np.array([b[1] for b in B])
    for f in range(1,n): BQ[f]*=np.sign(BQ[f]@BQ[f-1])
    # --- grip in the reading pose
    f0=120; key=D+'grip_David6.json'
    if os.environ.get('SOLVE') or not os.path.exists(key):
        L=lambda k,a,b:float(np.linalg.norm(P[f0,ix[a+k]]-P[f0,ix[b+k]])); J=[(k,(C[f0],BQ[f0]),P[f0,ix['upperarm_'+k]],L(k,'upperarm_','lowerarm_'),L(k,'lowerarm_','hand_'),dict(place=pl,inw=iw,seed=sd,sw=e('SW',0.))) for k in 'l' for pl,iw,sd in((-8.,40.,0),(-6.5,45.,3),(-8.,52.,5),(-9.,48.,1),(-7.,38.,2),(-9.5,58.,4),(-6.,55.,6),(-8.,33.,7))]
        with ProcessPoolExecutor(10) as ex: R=list(ex.map(one,J))   # six starts for each hand; the cleanest one is kept
        g={}
        for k in 'l': q=min((x for x in R if x[0]==k),key=lambda x:x[1]); print('GRIP',k,'%.2f'%q[1],q[2]); g[k]=q[3]
        json.dump({k:{q:np.asarray(v).tolist() for q,v in x.items()} for k,x in g.items()},open(key,'w'))
    g={k:dict({q:np.array(v) for q,v in x.items()},H=Hand(k)) for k,x in json.load(open(key)).items()}; [g[k].update(sw=e('SWF',13.)) for k in g]; info=arms(r,C,BQ,g); print('ARMS',{k:{a:np.round(b,1).tolist() for a,b in v.items()} for k,v in info.items()})
    # --- head: down to the page, then up to Maria
    P,G=r.fk(); h=ix['head']; eye=P[:,h]+qr(G[:,h],np.broadcast_to(qr(qi(r.P0G0[1][0,h]),np.array([0,9.,7.])),(n,3))); page=lambda a,b:C+qr(BQ,np.broadcast_to([a,b,.3],(n,3)))
    you=np.array([12.,300.,140.]); read=ease(t,.0,.6)*(1-ease(t,5.9,7.0)); nod=bump(t,8.2,8.5,8.62,9.0)
    face=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); p=np.degrees(np.arcsin(face[:,2])); y=np.degrees(np.arctan2(face[:,0],face[:,1])); ps,ys=X.smooth(np.stack([p,y],1),16).T
    v=page(0,2)-eye; ph=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yh=np.degrees(np.arctan2(v[:,0],v[:,1])); vy=you-eye; pv=np.degrees(np.arctan2(vy[:,2],np.hypot(vy[:,0],vy[:,1]))); yv=np.degrees(np.arctan2(vy[:,0],vy[:,1]))
    pt=(.56*ph)*read+(pv*.55+1.)*(1-read)-5*nod; yt=(yh*.85)*read+(yv*.8)*(1-read); dp,dy=pt-ps,yt-ys; print('page is %d deg down, head goes to %d, corrections %s %s'%(ph[f0],pt[f0],dp[::60].round(),dy[::60].round()))
    side=lambda:unit(np.stack([np.cos(np.radians(ys)),-np.sin(np.radians(ys)),0*ys],1))
    for b,wt in(('neck_01',.3),('neck_02',.25),('head',.45)): r.add(b,side(),dp*wt); r.add(b,(0,0,1),-dy*wt)
    P,G=r.fk(); uu=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,0,1.])); ro=np.degrees(np.arctan2(uu[:,0],uu[:,2])); r.add('neck_01',(0,1,0),-ro*.4); r.add('head',(0,1,0),-ro*.5); P,G=r.fk(); face=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); print('face pitch',np.degrees(np.arcsin(face[::30,2])).round(),'yaw',np.degrees(np.arctan2(face[::30,0],face[::30,1])).round())
    # --- face and eyes: reads four lines (left to right), then the eyes go up before the head
    f=brows(mix(IDLE,33.4+t%14,HAPPY,.04+.38*ease(t,7.3,9.0),calm=.5)); f1=lambda a,b,x:tuple(page(a,b)[min(int(x*30),n-1)]); L=[(0,f1(7,9,0))]; x=.0
    for q,(b,sec) in enumerate(((9,1.25),(6.8,1.2),(4.6,1.3),(2.4,1.15),(.2,.75))):
        m=4 if q<4 else 3
        for j in range(m): x_=x+sec*j/m; L.append((max(x_,.05),f1(6.5-4.2*j,b,x_)))   # fixations; his left is +u: the line starts at his left hand side of the page
        x+=sec
    L=[(a,b) for a,b in L if a<5.8]+[(5.86,tuple(you))]; f=gaze(r,f,L,maxi=(27,34),drift=.2); shut(f); f=blinks(r,f,[2.42,5.9,8.35,10.6])
    P,G=r.fk(); q=lambda n:P[:,ix[n]]
    for fq in(120,255): print('POSTURE f%d'%fq,{k:dict(slope=round(float(np.degrees(np.arctan2((q('clavicle_'+k)-q('upperarm_'+k))[fq,2],abs((q('clavicle_'+k)-q('upperarm_'+k))[fq,0])))),1),shz=round(float(q('upperarm_'+k)[fq,2]),1),elbow_out=round(float(abs((q('lowerarm_'+k)-q('upperarm_'+k))[fq,0])),1),elbow_y=round(float((q('lowerarm_'+k)-q('upperarm_'+k))[fq,1]),1),flex=round(float(np.degrees(np.arccos((unit(q('lowerarm_'+k)-q('upperarm_'+k))[fq]@unit(q('hand_'+k)-q('lowerarm_'+k))[fq])))))) for k in 'lr'})
    print('shoulder travel cm l,r',np.ptp(q('upperarm_l')[18:318],axis=0).round(1),np.ptp(q('upperarm_r')[18:318],axis=0).round(1)); X.report(r,'David6'); r.save(D+'take_David6.json',f); P,G=r.fk(); np.savez(HERE+'../Saved/star15/David6.npz',P=P,G=G,N=np.array(r.N),par=r.par,C=C,BQ=BQ); hh=P[:,h]-r.P0G0[0][0,h]*[1,1,0]-np.array([0,0,P[int(n*.75),h,2]]); json.dump(dict(fps=r.fps,P=X.smooth(hh,12).round(3).tolist()),open(D+'track_David6.json','w')); json.dump(dict(fps=r.fps,hands='l',C=C.round(4).tolist(),Q=BQ.round(6).tolist()),open(D+'board_David6.json','w'))
if __name__=='__main__': main()
