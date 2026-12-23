p='perf.py'; s=open(p).read()
s=s.replace("""f=5.6)],
)
ST=""","""f=5.6)],
 Maria82=[dict(t=(0,5.0),a=(24,14),d=(560,500),z=(82,84),up=(14,10),fov=34.5,f=5.6,track=.55),dict(t=(5.0,8.4),a=(-14,-6),d=(178,160),z=(141,141),y=10,up=-2,fov=21.5,f=5.6,near=3,track=1.),dict(t=(8.4,12.2),a=(-24,-14),d=(250,228),z=(114,119),up=(8,4),fov=33,f=5.6,near=3,track=.8)],
)
ST=""",1)
s=s.replace("    def start(n,parts,**kw):\n        r=Rig(D+n+'_skel.json',D+ST[n]+'.json'); X.relax(","""    def stance(r):
        \"\"\"Maria: the approved stoop is the stance\"\"\"
        S=json.load(open(D+'maria_stand.json'))['D']
        for b,i in r.ix.items():
            if b in S: r.Q[:,i]=qn(np.array(S[b][0][3:])); r.T[:,i]=S[b][0][:3]
    def add(r,f,name,w):
        \"\"\"more of one face control on both sides; w(t) 0..1\"\"\"
        for s in 'lr':
            k='ctrl_expressions_'+name+s
            if k not in f: k='ctrl_expressions_'+name
            f[k]=np.clip(np.array(f.get(k,[0.]*r.n))+w,0,1).round(4).tolist()
    def start(n,parts,**kw):
        r=Rig(D+n+'_skel.json',D+ST[n]+'.json')
        if n=='Maria82': stance(r)
        X.relax(""",1)
s=s.replace("    n=sys.argv[1]; K=","""    def maria82():   # 82, dementia: slow short steps, stops because she lost her reason to walk; stares; a voice brings her back; worried hands; late warm smile
        r=start('Maria82',[('xyz__f_waiting_walk',7.2,11.9,1.),('static__f_gestic_listen_sad_01',.2,1.8,.6,.9),('static__f_idle_look_around_03',.5,1.9,.5,.9),('static__f_gestic_talk_nervous_01',.3,4.4,.75,.9)],home=4.4,arm=.8,spine=.8,footz=.7); t=r.t
        f=brows(mix(IDLE,21+t%14,HAPPY,.42*ease(t,10.9,12.1),calm=.35)); lost=(-25,320,150); voice=(-150,240,146); hands=(0,34,98)
        f=gaze(r,f,[(0,(60,120,60)),(2.6,(20,200,80)),(4.2,lost),(7.1,voice),(7.9,(90,240,142)),(8.7,hands),(10.3,voice)],drift=.2)
        w=.42*bump(t,6.9,7.5,8.6,9.4)+.34*bump(t,8.8,9.4,10.6,11.4); add(r,f,'browraisein',w); add(r,f,'browlateral',.5*w)
        return blinks(r,f,[.9,(3.9,.45),(6.9,.5),8.65,(9.7,.4),10.3,11.6],lids=.10+.10*bump(t,4.2,5.2,6.6,7.0)),r
    n=sys.argv[1]; K=""",1)
open(p,'w').write(s)
