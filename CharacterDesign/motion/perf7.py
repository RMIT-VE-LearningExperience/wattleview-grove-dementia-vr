"""perf7.py (replaces the two-handed hold): David holds the board with ONE hand (left, lower corner, fingers under it, elbow at the waist, board low and near the belly), the right arm hangs. David: body and head from the recording, the CLIPBOARD has its own path and the hands hold it (grip.py, hold.py). Writes data/take_David5.json, track_David5.json, board_David5.json (path of the board, component space)."""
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
def main():
    IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json')
    ns=globals(); s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]),ns)
    r=Rig(D+'David_R2_skel.json',D+'idle_33.json'); c=X.join([('static__m_documents_check',.3,12.5,1.)]); X.align(r,c); X.relax(r); r.P0G0=r.fk(f=0); rest=copy.deepcopy(r); X.apply(r,c); t=r.t; n=r.n; right(r,rest)
    i=r.ix['pelvis']; d=r.Tp-(r.off[i]-np.array([0,.215,10.986])); r.Tp=r.Tp-d; r.P0G0[0][:]+=d   # the true place of the pelvis in Unreal (measured with live.py: pelvis = track + (0,.215,10.986)); before: 6.1 cm too low
    # --- path of the board: in front of the chest, soft
    P,G=r.fk(); ix=r.ix; SL,SR=P[:,ix['upperarm_l']],P[:,ix['upperarm_r']]; i0=slice(45,300); mid=X.smooth((SL+SR)/2,14); u=X.smooth(SL-SR,20); hd=np.cross(np.broadcast_to([0,0,1.],u.shape),unit(u*[1,1,0])); hd=unit(hd)
    up=ease(t,5.55,6.75); T0=float(os.environ.get('TILT',36)); rng=np.random.default_rng(5); ns_=lambda sec,a:X.smooth(np.interp(t,np.arange(0,t[-1]+sec,sec),rng.normal(0,1,len(np.arange(0,t[-1]+sec,sec))))[:,None],sec*9)[:,0]*a
    shift=ease(t,2.7,3.3)*(1-ease(t,5.2,5.9))   # he brings the page a little nearer to read the last lines
    e=lambda k,v:float(os.environ.get(k,v)); yawb=np.radians(e('YAW',16)); hb=np.stack([hd[:,0]*np.cos(yawb)-hd[:,1]*np.sin(yawb),hd[:,0]*np.sin(yawb)+hd[:,1]*np.cos(yawb),0*t],1); lat=np.stack([hd[:,1],-hd[:,0],0*t],1)
    dist=e('DIST',33.)-1.*shift+1.0*up+ns_(1.1,.3); z=e('Z',123.)+1.5*shift-3.*up+ns_(1.3,.25)+.2*np.sin(2*np.pi*t/4.1); tilt=T0+3*shift-7*up+ns_(1.2,.8); roll=e('ROLL',5.)+ns_(1.6,.7)-2*up; C=mid+hd*dist[:,None]+lat*e('LAT',1.5); C[:,2]=z; B=[board(C[f],hb[f],tilt[f],roll[f]) for f in range(n)]; BQ=np.array([b[1] for b in B])
    for f in range(1,n): BQ[f]*=np.sign(BQ[f]@BQ[f-1])
    # --- grip in the reading pose
    f0=120; key=D+'grip_David5.json'
    if os.environ.get('SOLVE') or not os.path.exists(key):
        L=lambda k,a,b:float(np.linalg.norm(P[f0,ix[a+k]]-P[f0,ix[b+k]])); J=[(k,(C[f0],BQ[f0]),P[f0,ix['upperarm_'+k]],L(k,'upperarm_','lowerarm_'),L(k,'lowerarm_','hand_'),dict(place=pl,inw=iw,seed=sd,sw=e('SW',6.))) for k in 'l' for pl,iw,sd in((-8.,40.,0),(-6.5,45.,3),(-8.,52.,5),(-9.,48.,1),(-7.,38.,2),(-9.5,58.,4),(-6.,55.,6),(-8.,33.,7))]
        with ProcessPoolExecutor(10) as ex: R=list(ex.map(one,J))   # six starts for each hand; the cleanest one is kept
        g={}
        for k in 'l': q=min((x for x in R if x[0]==k),key=lambda x:x[1]); print('GRIP',k,'%.2f'%q[1],q[2]); g[k]=q[3]
        json.dump({k:{q:np.asarray(v).tolist() for q,v in x.items()} for k,x in g.items()},open(key,'w'))
    g={k:dict({q:np.array(v) for q,v in x.items()},H=Hand(k)) for k,x in json.load(open(key)).items()}; info=arms(r,C,BQ,g); print('ARMS',{k:{a:np.round(b,1).tolist() for a,b in v.items()} for k,v in info.items()})
    # --- head: down to the page, then up to Maria
    P,G=r.fk(); h=ix['head']; eye=P[:,h]+qr(G[:,h],np.broadcast_to(qr(qi(r.P0G0[1][0,h]),np.array([0,9.,7.])),(n,3))); page=lambda a,b:C+qr(BQ,np.broadcast_to([a,b,.3],(n,3)))
    you=np.array([12.,300.,140.]); read=ease(t,.0,.6)*(1-ease(t,5.95,6.75)); nod=bump(t,8.2,8.5,8.62,9.0)
    face=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); p=np.degrees(np.arcsin(face[:,2])); y=np.degrees(np.arctan2(face[:,0],face[:,1])); ps,ys=X.smooth(np.stack([p,y],1),16).T
    v=page(0,2)-eye; ph=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yh=np.degrees(np.arctan2(v[:,0],v[:,1])); vy=you-eye; pv=np.degrees(np.arctan2(vy[:,2],np.hypot(vy[:,0],vy[:,1]))); yv=np.degrees(np.arctan2(vy[:,0],vy[:,1]))
    pt=(.56*ph)*read+(pv*.55+1.)*(1-read)-5*nod; yt=(yh*.85)*read+(yv*.8)*(1-read); dp,dy=pt-ps,yt-ys; print('page is %d deg down, head goes to %d, corrections %s %s'%(ph[f0],pt[f0],dp[::60].round(),dy[::60].round()))
    side=lambda:unit(np.stack([np.cos(np.radians(ys)),-np.sin(np.radians(ys)),0*ys],1))
    for b,wt in(('neck_01',.3),('neck_02',.25),('head',.45)): r.add(b,side(),dp*wt); r.add(b,(0,0,1),-dy*wt)
    P,G=r.fk(); uu=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,0,1.])); ro=np.degrees(np.arctan2(uu[:,0],uu[:,2])); r.add('neck_01',(0,1,0),-ro*.3); r.add('head',(0,1,0),-ro*.45); P,G=r.fk(); face=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); print('face pitch',np.degrees(np.arcsin(face[::30,2])).round(),'yaw',np.degrees(np.arctan2(face[::30,0],face[::30,1])).round())
    # --- face and eyes: reads four lines (left to right), then the eyes go up before the head
    f=brows(mix(IDLE,33.4+t%14,HAPPY,.08+.44*ease(t,7.0,8.1),calm=.5)); f1=lambda a,b,x:tuple(page(a,b)[min(int(x*30),n-1)]); L=[(0,f1(7,9,0))]; x=.0
    for q,(b,sec) in enumerate(((9,1.25),(6.8,1.2),(4.6,1.3),(2.4,1.15),(.2,.75))):
        m=4 if q<4 else 3
        for j in range(m): x_=x+sec*j/m; L.append((max(x_,.05),f1(6.5-4.2*j,b,x_)))   # fixations; his left is +u: the line starts at his left hand side of the page
        x+=sec
    L=[(a,b) for a,b in L if a<5.8]+[(5.86,tuple(you))]; f=gaze(r,f,L,maxi=(27,34),drift=.2); shut(f); f=blinks(r,f,[2.42,5.9,8.35,10.6])
    X.report(r,'David5'); r.save(D+'take_David5.json',f); P,G=r.fk(); np.savez(HERE+'../Saved/star15/David5.npz',P=P,G=G,N=np.array(r.N),par=r.par,C=C,BQ=BQ); hh=P[:,h]-r.P0G0[0][0,h]*[1,1,0]-np.array([0,0,P[int(n*.75),h,2]]); json.dump(dict(fps=r.fps,P=X.smooth(hh,12).round(3).tolist()),open(D+'track_David5.json','w')); json.dump(dict(fps=r.fps,hands='l',C=C.round(4).tolist(),Q=BQ.round(6).tolist()),open(D+'board_David5.json','w'))
if __name__=='__main__': main()
