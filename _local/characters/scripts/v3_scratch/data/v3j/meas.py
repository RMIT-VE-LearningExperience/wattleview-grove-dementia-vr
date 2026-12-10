exec(open("nm.py").read().replace("if __name__=='__main__':","if False:"))
MAIN_=__name__=="__main__"
PR=np.load(J+'seam_pairs.npy').T
FREF=np.array([v[1] for v in json.load(open(J+'skw_face.json'))['v']])
TOPREF=FREF[:,2].max(); FLOOR_REF=TOPREF-155.0
FW=MS['Face']['W']; FBL=MS['Face']['bl']
HW=np.r_[FW[:,[i for i,b in enumerate(FBL) if b=='head' or (b.startswith('FACIAL_') and 'Neck' not in b)]].sum(1),np.zeros(len(MS['Body']['X']))]
def hull_perim(P):
    P=P[np.lexsort((P[:,1],P[:,0]))]
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in P[::-1]:
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    h=np.array(lo[:-1]+up[:-1]); return np.linalg.norm(h-np.roll(h,1,0),axis=1).sum()
def measure(CS,F=None,B=None):
    if F is None: F=skin('Face',CS); B=skin('Body',CS)
    X=np.vstack([F,B]); p=lambda b:CS[b][:3,3]
    ul,ur=p('upperarm_l'),p('upperarm_r'); u=(ul-ur)*[1,1,0]; u/=np.linalg.norm(u)
    f=np.array([-u[1],u[0],0.]); z=np.array([0,0,1.])
    o=p('spine_05')
    T=lambda P:np.c_[(P-o)@u,(P-o)@f,P[:,2]]   # lateral, forward, up
    Xt=T(X); Ft=T(F)
    R={}
    floor=min(p('ball_l')[2],p('ball_r')[2])-(D['Body_ref']['ball_l'][2]-FLOOR_REF)
    top=F[:,2].max(); R['stature']=top-floor
    n1,hd=p('neck_01'),p('head')
    # midline profiles
    def prof(side,z0,z1,band=(0,2),step=0.5,P=Xt):
        zs=np.arange(z0,z1+1e-6,step); out=[]
        for zz in zs:
            s=P[(np.abs(P[:,2]-zz)<step/2)&(np.abs(P[:,0])>=band[0])&(np.abs(P[:,0])<band[1])&((P[:,1]<1) if side=='back' else (P[:,1]>-1))]
            out.append((s[:,1].max() if side=='front' else s[:,1].min()) if len(s) else np.nan)
        out=np.array(out); g=~np.isnan(out); return zs[g],out[g]
    nz=n1[2]
    # menton: lowest chin vertex (front, midline) above the throat
    zf,yf=prof('front',nz-8,nz+12)
    thr=np.nanmin(yf[(zf>nz-2)&(zf<nz+8)])
    chin=Xt[(np.abs(Xt[:,0])<1.5)&(Xt[:,1]>thr+3.0)&(Xt[:,2]>nz)&(Xt[:,2]<hd[2]+2)]
    men=chin[chin[:,2].argmin()]; R['menton_z']=men[2]
    # pit of throat: top of sternum = where front drops 1 cm below sternum plateau
    ys=np.nanmedian(yf[(zf>nz-7)&(zf<nz-3.5)])
    k=np.where((zf>nz-5)&(zf<men[2])&(yf<ys-1.0))[0][0]; R['pit_z']=zf[k]
    R['chin_pit']=men[2]-zf[k]
    # back midline, C7 = max posterior deviation from chord nape(neck_02 z+1) .. T4(nz-14)
    zb,yb=prof('back',nz-16,hd[2]+8)
    yi=lambda q:np.interp(q,zb,yb)
    cand=np.arange(nz-6,nz+5.01,0.5)
    ang=[abs(np.degrees(np.arctan2(yi(c+3)-yi(c),3)-np.arctan2(yi(c)-yi(c-3),3))) for c in cand]
    c7=cand[int(np.argmax(ang))]; R['C7_z']=c7; c7y=yi(c7); R['neckbase_turn_deg']=max(ang)
    za,z4=hd[2]-3,nz-14
    chord=yi(z4)+(c7-z4)*(yi(za)-yi(z4))/(za-z4); R['C7_dev']=chord-c7y   # + = posterior bump, - = concave
    # spread: z-span holding 80% of the slope change between z4 and za
    zz=np.arange(z4,za,0.5); sl=np.degrees(np.arctan2(np.gradient(yi(zz),0.5),1)); cs=np.cumsum(np.abs(np.diff(sl)))
    if cs[-1]>0: a=zz[np.searchsorted(cs,0.1*cs[-1])]; b=zz[np.searchsorted(cs,0.9*cs[-1])]; R['turn_span']=b-a
    # acromion per side: top surface at |x| = |upperarm x| + 3.5 ; neck-side point + slope
    for s_,b in (('l','upperarm_l'),('r','upperarm_r')):
        q=T(p(b)[None])[0]; sg=np.sign(q[0]); xa=q[0]+sg*3.5
        P=Xt[(np.abs(Xt[:,0]-xa)<0.5)&(Xt[:,2]<R['menton_z'])]
        a=P[P[:,2].argmax()]; R['acr_z_'+s_]=a[2]; R['acr_y_'+s_]=a[1]
        xs=np.arange(3.0,abs(xa)+0.01,0.5); zt=[]
        for x_ in xs:
            P=Xt[(np.abs(Xt[:,0]-sg*x_)<0.25)&(HW<0.5)]; zt.append(P[:,2].max() if len(P) else np.nan)
        zt=np.array(zt); R['shprof_'+s_]=list(zip(xs.round(1),np.round(zt,1)))
        # neck side = point where contour slope drops below 45 deg going outward
        g=-np.gradient(zt,0.5); k=np.where(g<1.0)[0]; k=k[0] if len(k) else 0
        R['shstep_'+s_]=np.nanmax(np.abs(zt[k+1:-1]-(zt[k:-2]+zt[k+2:])/2)) if len(zt)>k+2 else np.nan
        R['nside_x_'+s_]=xs[k]; R['nside_z_'+s_]=zt[k]
        R['trap_slope_'+s_]=np.degrees(np.arctan2(zt[k]-a[2],abs(xa)-xs[k]))
        # notch/shelf: max deviation of contour from the straight neck-side..acromion line
        lin=zt[k]+(xs[k:]-xs[k])*(a[2]-zt[k])/(abs(xa)-xs[k]); R['trap_dev_'+s_]=np.nanmax(np.abs(zt[k:]-lin))
    R['shoulder_dz']=abs(R['acr_z_l']-R['acr_z_r'])
    # tragus ~ ear joints
    tr=T(np.array([(Cw@mat(D['Face_pose'][e]))[:3,3] if CS is None else res_face_bone(e,CS) for e in ('FACIAL_L_Ear','FACIAL_R_Ear')]))
    t=tr.mean(0); R['tragus_z']=t[2]
    acy=(R['acr_y_l']+R['acr_y_r'])/2; R['tragus_fwd_acr']=t[1]-acy
    R['CVA']=np.degrees(np.arctan2(t[2]-R['C7_z'],t[1]-c7y))
    # head breadth/height
    ez=t[2]; ew=FW[:,[i for i,b in enumerate(FBL) if 'Ear' in b]].sum(1); hb=[Ft[(np.abs(Ft[:,2]-zq)<0.25)&(ew<0.02)] for zq in np.arange(ez,ez+12,0.5)]; R['head_breadth']=max(h[:,0].max()-h[:,0].min() for h in hb if len(h))
    R['head_height']=top-men[2]
    # neck slices
    ax=hd-n1; L=np.linalg.norm(ax); ax/=L
    e1=u-ax*(u@ax); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1)
    def sl(c,rmax=6.8):
        d=X-c; h=d@ax; s=d[np.abs(h)<0.35]; a,b_=s@e1,s@e2; r=np.hypot(a,b_); a,b_=a[r<rmax],b_[r<rmax]
        return dict(w=a.max()-a.min(),d=b_.max()-b_.min(),c=hull_perim(np.c_[a,b_]))
    for nm_,c in (('mid',n1+ax*L*0.5),('vmid',n1+ax*((R['menton_z']-0.8-n1[2])/ax[2])*0.5),('base',n1),('jaw',n1+ax*((men[2]-0.8-n1[2])/ax[2]))):
        for kk,v in sl(c).items(): R['%s_%s'%(nm_,kk)]=v
    R['neckw_headb']=R['mid_w']/R['head_breadth']
    for k_ in ('C7','acr'):
        pass
    R['C7_pct']=(R['C7_z']-floor)/R['stature']*100; R['acr_pct']=((R['acr_z_l']+R['acr_z_r'])/2-floor)/R['stature']*100
    # seam
    R['seam_max']=np.linalg.norm(F[PR[0]]-B[PR[1]],axis=1).max()
    # nape step: back profile, bands; kink = |y - mean(neighbours)| at 0.5 cm sampling, z from nz-14 to head z+4
    for band in ((0,1),(2,3),(4,5),(6,7)):
        zz,yy=prof('back',nz-14,hd[2]+4,band=band,step=0.5)
        k2=np.abs(yy[1:-1]-(yy[:-2]+yy[2:])/2)
        R['step_%d%d'%band]=np.nanmax(k2); R['step_z_%d%d'%band]=zz[1:-1][np.nanargmax(k2)]
    # face pitch: head bone forward axis vs horizontal
    hx=CS['head'][:3,:3]@np.array([0,1,0.]); hx/=np.linalg.norm(hx)
    return R,Xt
def res_face_bone(e,CS):
    f=res(e,CS); return (CS[f]@np.linalg.inv(mat(D['Face_ref'][f]))@mat(D['Face_ref'][e]))[:3,3]
if MAIN_:
    R,_=measure(pose_edit({}))
    for k,v in R.items(): print('%-16s'%k, ('%8.2f'%v) if np.isscalar(v) else v)
