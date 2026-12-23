"""perf3.py NAME [TAKE] (star 14): complete recordings, own stance for each person (retarget.align), eyes and face. NAME = Maria82 or David -> data/take_<NAME>3.json, track_<NAME>3.json. SHOTS2 for clip.py."""
import sys,json; HERE='/path/to/CharacterDesign/motion/'; sys.path.insert(0,HERE)
SHOTS2=dict(
 Maria82=[dict(t=(0,6.6),a=(24,16),d=(560,520),z=(80,80),up=(16,12),fov=36,f=5.6,track=.6),dict(t=(6.6,12.4),a=(-24,-14),d=(270,235),z=(112,118),y=12,up=(8,4),fov=34,f=5.6,near=3,track=1.)],
 David=[dict(t=(0,6.0),a=(-22,-14),d=(640,600),z=(93,93),up=16,fov=34.5,f=5.6),dict(t=(6.0,12.0),a=(18,10),d=(290,262),z=(141,145),y=8,up=(6,3),fov=34,f=5.6,near=3,track=.6)])
if __name__=='__main__':
    from act import *; import retarget as X; from face import mix,load; from takes import brows; from trunk import keepout; import textwrap,os,copy; D=HERE+'data/'; IDLE=load(D+'idle_face.json'); HAPPY=load(D+'happy.json')
    s=open(HERE+'perf.py').read(); exec(textwrap.dedent(s[s.index("    E='ctrl_expressions_eyelook'"):s.index("    def start(")]))   # gaze, blinks, add, shut
    def start(n,idle,parts,home=None,relax={},hands={},rec=(),align={},bend={},**kw):
        r=Rig(D+n+'_R2_skel.json',D+idle+'.json'); c=X.join(parts); X.align(r,c,**align); X.relax(r,**relax); r.P0G0=r.fk(f=0)
        if home is not None: k=int(home*30); c.P=c.P-(c.P[k,c.ix['Pelvis']]-c.P0[c.ix['Pelvis']])*[1,1,0]
        rest=copy.deepcopy(r); X.apply(r,c,**kw); [r.add(b,(1,0,0),np.full(r.n,float(v))) for b,v in bend.items()]; own=r.Q.copy(); X.hands(r,rest,**hands)
        for k in rec:
            for b,i in r.ix.items():
                if b.endswith('_'+k) and b.split('_')[0] in X.FI: r.Q[:,i]=own[:,i]   # this hand keeps the recorded fingers (it holds a thing)
        if n=='Maria82' and os.path.exists(D+n+'_trunk.json'): keepout(r,n)
        return r
    def maria82():   # 82, dementia: small uneven steps, stops because the reason to walk is lost, stares, a voice: eyes, then head, then a late small smile
        r=start('Maria82','idle_28',[('old_walkstop',.05,9.4,1.),('old_stand',2.,8.5,1.,1.2)],home=8.6,relax=dict(palm=(80,80)),hands=dict(curl=9.,close=1.5),bend=dict(spine_01=7,spine_02=8,spine_04=-5,spine_05=-6),spine=float(os.environ.get('SPINE',.62)),neck=float(os.environ.get('NECK',.55)),free=.8); t=r.t
        w=ease(t,9.2,10.5); r.add('neck_01',(0,0,1),-6*w); r.add('head',(0,0,1),-10*w); r.add('head',(1,0,0),5*w)
        P,G=r.fk(); h=r.ix['head']; f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); print('face pitch',np.degrees(np.arcsin(f0[::45,2])).round())
        f=brows(mix(IDLE,21+t%14,HAPPY,.40*ease(t,10.6,12.0),calm=.4)); H=P[:,h]; ahead=lambda k,x,z:tuple(H[k]+np.array([x,210,z])); k0=int(7*30)
        f=gaze(r,f,[(0,(40,150,30)),(3.2,(10,190,60)),(5.6,ahead(k0,-20,-45)),(8.9,(-140,230,150)),(11.4,(-135,235,146))],drift=.2); shut(f); return blinks(r,f,[1.1,(3.2,.4),5.6,(8.2,.5),(8.95,.35),11.3],lids=.05),r
    def david():   # task first: reads the clipboard, looks up at the person, one short nod, a small friendly smile
        r=start('David','idle_33',[('static__m_documents_check',.3,12.5,1.)],rec='lr' if os.environ.get('REC') else 'l'); t=r.t; up=ease(t,6.3,7.0); nod=bump(t,8.3,8.65,8.8,9.2)+.45*bump(t,9.15,9.4,9.5,9.8)
        w=.93*ease(t,6.6,8.0); k=int(6.6*30)   # both hands keep the clipboard: the arms stay as they are when he looks up
        for b,i in r.ix.items():
            if b[-2:] in('_l','_r') and b.split('_')[0] in('clavicle','upperarm','lowerarm','hand')+tuple(X.FI): r.Q[:,i]=slerp(r.Q[:,i],np.broadcast_to(r.Q[k,i],r.Q[:,i].shape),w)
        P,G=r.fk(); h=r.ix['head']; f0=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,1.,0])); p=np.degrees(np.arcsin(f0[:,2])); y=np.degrees(np.arctan2(f0[:,0],f0[:,1])); print('face pitch',p[::45].round(),'yaw',y[::45].round())
        read=ease(t,1.0,1.9)*(1-up); r.add('neck_01',(1,0,0),-7*read+(-p*.4)*up); r.add('head',(1,0,0),-11*read+(-p*.6)*up-6*nod); r.add('head',(0,0,1),-y*.8*up); u=qr(qm(G[:,h],qi(r.P0G0[1][0,h])),np.array([0,0,1.])); roll=np.degrees(np.arctan2(u[:,0],u[:,2])); print('head roll',roll[::45].round()); r.add('neck_01',(0,1,0),-roll*.3); r.add('head',(0,1,0),-roll*.45)
        f=brows(mix(IDLE,33.4+t%14,HAPPY,.10+.42*ease(t,7.4,8.4),calm=.5)); L=P[:,r.ix['hand_l']]; page=tuple(L[120]+np.array([-10,8,6])); you=(0,260,166)
        f=gaze(r,f,[(0,you),(1.0,page),(2.6,tuple(np.array(page)+[4,0,-5])),(4.2,page),(6.25,you)],maxi=(27,30)); shut(f); return blinks(r,f,[1.02,3.6,6.28,8.9,11.2]),r
    n=sys.argv[1]; K=n+'3'; f,r=globals()[n.lower()](); X.report(r,n); r.save(D+'take_'+K+'.json',f); P,G=r.fk(); np.savez('/tmp/s14/%s.npz'%K,P=P,G=G,N=np.array(r.N),par=r.par); h=P[:,r.ix['head']]-np.array([0,0,0]); h=h-r.P0G0[0][0,r.ix['head']]*[1,1,0]-np.array([0,0,h[int(len(h)*.75),2]]); json.dump(dict(fps=r.fps,P=X.smooth(h,12).round(3).tolist()),open(D+'track_'+K+'.json','w')); print('length %.2f'%r.t[-1],r.info)
