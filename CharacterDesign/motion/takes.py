"""takes.py NAME : one take of about 11.7 s for a person: a piece of MetaHuman's own idle + one small hand-made action + face. Writes motion/data/take_<NAME>.json for bake.py. Shots for clip.py: SHOTS[NAME]."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))) if '__file__' in globals() else None
HERE='/path/to/CharacterDesign/motion/'
# t: start and end (s); a: camera angle (0 = front, + = to the person's own left side of the picture is checked in the test frame); d: distance; z: aim height; up: camera above the aim; fov; f: f-stop
SHOTS=dict(
 Gardener=[dict(t=(0,3.7),a=(-30,-20),d=(170,160),z=(88,136),up=(12,4),fov=30,f=5.6),dict(t=(3.7,7.5),a=(-14,-6),d=(190,170),z=(163,163),y=5,up=-12,fov=21,f=4.,near=3),dict(t=(7.5,11.6),a=(-10,-4),d=(640,600),z=(94,94),up=16,fov=34.5,f=5.6)],
 David=[dict(t=(0,3.8),a=(-26,-14),d=(165,155),z=(112,142),up=(10,4),fov=30,f=5.6),dict(t=(3.8,7.6),a=(-20,-8),d=(180,160),z=(170.5,170.5),y=5,up=-2,fov=21.5,f=4.,near=3),dict(t=(7.6,11.6),a=(-12,-4),d=(640,600),z=(93,93),up=16,fov=34.5,f=5.6)],
 Enzo=[dict(t=(0,3.7),a=(24,14),d=(165,155),z=(108,142),up=(10,4),fov=30,f=5.6),dict(t=(3.7,7.4),a=(-4,6),d=(180,160),z=(165,165),x=-3,y=5,up=-2,fov=20,f=4.,near=3),dict(t=(7.4,11.6),a=(-10,-4),d=(640,600),z=(92,92),up=16,fov=34.5,f=5.6)],
 Maria82=[dict(t=(0,3.9),a=(-26,-14),d=(160,150),z=(99,128),up=(10,4),fov=30,f=5.6),dict(t=(3.9,7.7),a=(-22,-12),d=(180,162),z=(143,143),y=12,x=3,up=-2,fov=21,f=5.6,near=3),dict(t=(7.7,11.7),a=(-12,-5),d=(590,550),z=(79,79),up=14,fov=34.5,f=5.6)],
)
TIP_M=(-1.,20.,104.)   # cardigan edge, first estimate; set from a picture
def touch(r,k,tip,fd,bk,elbow,curl,w,ends=('index','middle'),extra=.8):
    """the mean of the finger ends comes to tip (n,3); the wrist follows from the hand direction and the curl"""
    Q0=r.Q.copy(); r.curl(k,curl,lambda t:np.ones_like(np.asarray(t,float))); P,G=r.fk(); r.Q=Q0; i=r.ix; h=i['hand_'+k]; E=[]
    for b in ends: a,c=P[:,i[f'{b}_02_{k}']],P[:,i[f'{b}_03_{k}']]; E.append(c+(c-a)*extra)
    off=qr(qi(G[:,h]),np.mean(E,0)-P[:,h]); nf,nb=r.handbasis(k,G,P); Hb=frame(nf,nb); fd=np.broadcast_to(fd,(r.n,3)); bk=np.broadcast_to(bk,(r.n,3)); H=np.array([mq(frame(fd[f],-bk[f])@Hb.T) for f in range(r.n)]); W=np.asarray(tip)-qr(H,off)
    r.blend(k,r.reach(k,W,elbow,fd,bk),w); r.curl(k,curl,w)
def brows(f):
    """the smile preset pulls the inner brows up and down together: a doubtful look; take most of it away"""
    for n in f:
        g=.12 if 'browdown' in n or 'browraisein' in n else .45 if 'squintinner' in n else 1.
        if g<1: f[n]=[v*g for v in f[n]]
    return f
def david():
    r=Rig(D+'David_skel.json',D+'idle_33.json'); t=r.t; R0=Rig(D+'David_skel.json',D+'idle_all.json'); P0,G0=R0.fk(f=5); c=r.ix['spine_04']; w=lambda t:bump(t,7.9,9.0,9.9,11.2); nod=bump(t,8.5,9.1,9.7,10.5)
    for b,k in(('neck_01',3.),('neck_02',3.),('head',9.)): r.add(b,(1,0,0),-k*nod)
    P,G=r.fk(); T=P[:,c]+qr(G[:,c],qr(qi(G0[0,c]),np.array([-.8,18.9,118.0])-P0[0,c]))   # lower half of the badge
    touch(r,'r',T,unit([.90,-.20,.36]),unit([.18,.97,.12]),(-.60,-.55,-.60),dict(index=(4,2,0),middle=(6,6,2),ring=(12,12,6),pinky=(16,16,8),thumb=(4,6,4)),w)
    f=mix(IDLE,33.4+t,HAPPY,.30*bump(t,4.6,5.6,6.9,7.8)+.38*bump(t,9.8,10.6,12.5,13)); return r,f
def enzo():
    r=Rig(D+'Enzo_skel.json',D+'idle_21.json'); t=r.t; w=lambda t:bump(t,7.5,8.75,10.2,11.5); sw=1.5*np.sin(2*np.pi*1.5*(t-8.6))*bump(t,8.4,8.8,9.9,10.4)
    P,G=r.fk(); c=P[:,r.ix['clavicle_r']]; W=c+np.array([-32,24,8.])+np.outer(sw,[2.6,0,-.4]); an=np.radians(16)*sw-.10; fd=np.stack([np.sin(an),np.full(r.n,.10),np.cos(an)],1); bk=np.array([.10,-1.,.10])
    r.add('clavicle_r',(0,1,0),5*w(t)); r.blend('r',r.reach('r',W,(-.65,-.25,-.7),unit(fd),bk),w); r.curl('r',dict(index=(-8,-14,-8),middle=(-8,-16,-10),ring=(-6,-14,-8),pinky=(-6,-10,-6),thumb=(-4,-4,-4)),w)
    f=mix(IDLE,20.8+t,HAPPY,.12+.36*bump(t,4.0,5.2,6.9,7.8)+.50*bump(t,8.0,8.8,12.5,13),calm=.3)
    return r,brows(f)
def maria82():
    r=Rig(D+'Maria82_skel.json',D+'idle_28.json'); t=r.t; S=json.load(open(D+'maria_stand.json'))['D']; q=lambda n:qn(np.array(S[n][0][3:]))
    for n,i in r.ix.items():   # the approved stoop + the movement of the idle above the pelvis; pelvis and legs stay
        if n not in S: continue
        X=r.Q[:,i]; X=np.where((X*X[:1]).sum(-1,keepdims=True)<0,-X,X); m=qn(X.mean(0)); d=qn(qm(qi(m),X)); leg=any(k in n for k in('thigh','calf','foot','ball','toe','ik_','pelvis','root','ankle')); r.Q[:,i]=q(n) if leg else qn(qm(q(n),slerp(np.array([0,0,0,1.]),d,np.full(r.n,.85)))); r.T[:,i]=S[n][0][:3]
    P0,G0=r.fk(f=0); c=r.ix['spine_03']; w=lambda t:bump(t,7.9,9.3,10.3,11.7); nod=bump(t,8.4,9.3,10.0,11.0)
    for b,k in(('neck_01',2.),('neck_02',2.),('head',6.)): r.add(b,(1,0,0),-k*nod)
    P,G=r.fk(); T=P[:,c]+qr(G[:,c],qr(qi(G0[0,c]),TIP_M-P0[0,c])); touch(r,'r',T,unit([.84,.45,.30]),unit([-.45,.88,.05]),(-.8,-.4,-.6),dict(index=(8,8,4),middle=(10,12,6),ring=(14,16,8),pinky=(16,18,8),thumb=(6,8,6)),w)
    f=mix(IDLE,28.5+t,HAPPY,.12+.34*bump(t,4.6,5.8,7.2,8.1)+.34*bump(t,9.7,10.6,12.5,13),calm=.45); f=brows(f)
    for n in f:   # closed lips: the teeth of the face model look dark and with gaps
        if any(k in n for k in('upperlipraise','lowerlipdepress','lipsapart','lipspart','jawopen','mouthstretch','sharpcornerpull')): f[n]=[0. for _ in f[n]]
    return r,f

def gardener():
    r=Rig(D+'Gardener_skel.json',D+'idle_28.json'); t=r.t; R0=Rig(D+'Gardener_skel.json',D+'idle_all.json'); P0,G0=R0.fk(f=5); h=r.ix['head']
    brim=np.array(json.load(open(D+'hat.json'))['brim'])   # brim point from the head joint, component space, idle t=1
    loc=qr(qi(G0[0,h]),brim)
    w=lambda t:bump(t,7.8,9.1,9.75,11.25); nod=bump(t,8.75,9.25,9.55,10.3)
    for b,k in(('neck_01',2.),('neck_02',2.),('head',5.)): r.add(b,(1,0,0),-k*nod)
    r.add('clavicle_r',(0,1,0),7*w(t))
    P,G=r.fk(); T=P[:,h]+qr(G[:,h],loc); fd=unit([.42,-.18,.88]); bk=unit([-.90,.30,.25])
    touch(r,'r',T+np.array([-1.2,1.0,1.2]),fd,bk,(-.80,.10,-.55),dict(index=(6,4,0),middle=(6,4,0),ring=(12,10,4),pinky=(16,14,6),thumb=(6,6,4)),w)
    s=bump(t,9.0,9.9,11.9,12.5); f=mix(IDLE,28.5+t,HAPPY,0.30*s+.28*bump(t,4.6,5.6,6.8,7.6)); return r,f
if __name__=='__main__':
    from act import *; from face import mix,load; D=HERE+'data/'; IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json'); n=sys.argv[1]; r,f=globals()[n.lower()](); r.save(D+'take_%s.json'%n,f); P,G=r.fk(); i=r.ix; print(n,'frames',r.n,'length %.2f'%r.t[-1],'curves',len(f))
    for k in 'lr':
        v=np.linalg.norm(np.diff(P[:,i['hand_'+k]],axis=0),axis=1)*r.fps; print('hand',k,'top speed cm/s %.0f'%v.max(),'at %.2f'%r.t[v.argmax()],'end jump cm %.2f'%np.linalg.norm(P[-1,i['hand_'+k]]-P[-2,i['hand_'+k]]))
