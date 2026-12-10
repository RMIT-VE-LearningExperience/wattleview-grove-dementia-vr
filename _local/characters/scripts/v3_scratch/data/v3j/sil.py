exec(open('meas.py').read().split("if MAIN_:")[0])
def sil(X,z0,z1,st=0.5):
    zs=np.arange(z0,z1+1e-6,st); y=np.array([X[np.abs(X[:,2]-z)<st/2][:,1].min() for z in zs]); return zs,y
def corner(zs,y,arm=1.5,st=0.5):
    k=int(arm/st); a=[]
    for i in range(k,len(zs)-k):
        s1=np.degrees(np.arctan2(y[i]-y[i-k],arm)); s2=np.degrees(np.arctan2(y[i+k]-y[i],arm)); a.append(s2-s1)
    a=np.array(a); return zs[k:len(zs)-k],a
if MAIN_:
    BREF=np.array([v[1] for v in json.load(open(J+'skw_body.json'))['v']])
    Xr=np.vstack([FREF,BREF]); n1r=D['Body_ref']['neck_01'][2]
    CS=pose_edit({}); X=np.vstack([skin('Face',CS),skin('Body',CS)]); n1=CS['neck_01'][2,3]
    for tag,XX,nz in (('ref',Xr,n1r),('f150',X,n1)):
        zs,y=sil(XX,nz-4,nz+10); zc,a=corner(zs,y)
        print(tag,'neck_01 z %.1f'%nz)
        print('  z-n1 :',' '.join('%5.1f'%(z-nz) for z in zs))
        print('  y    :',' '.join('%5.1f'%v for v in y))
        print('  turn :','      '*3+' '.join('%5.0f'%v for v in a))
