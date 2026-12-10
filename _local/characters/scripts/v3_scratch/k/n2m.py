# N2 offline measure of a read rest shape (tag). cwd = .../v3/j
import json, numpy as np, os
_K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
exec(open("meas.py").read().split("\nif MAIN_")[0].replace('MAIN_=__name__=="__main__"','MAIN_=False'))
exec(open(_K+'n1.py').read().split(chr(10)+'if __name__')[0])
N2=_K+'n2/'
IF=np.array(MS['Face']['idx']); IB=np.array(MS['Body']['idx'])
D0F=dict(D['Face_ref']); D0B=dict(D['Body_ref'])
def load(tag):
    F=np.fromfile(N2+tag+'_Face.f64','<f8').reshape(-1,3); B=np.fromfile(N2+tag+'_Body.f64','<f8').reshape(-1,3)
    J=json.load(open(N2+tag+'_bones.json')); return F,B,J
def midgirth(CS,F,B,R):
    """ONE slice normal to the neck axis, half way between chin-neck corner and pit of throat."""
    X=np.vstack([F,B]); p=lambda b:CS[b][:3,3]
    u=p('upperarm_l')-p('upperarm_r'); u[2]=0; u/=np.linalg.norm(u)
    f=np.array([-u[1],u[0],0.]); o=p('spine_05')
    Xt=np.c_[(X-o)@u,(X-o)@f,X[:,2]]
    n1,hd=p('neck_01'),p('head'); nz=n1[2]
    zs=np.arange(R['pit_z'],R['menton_z']+0.01,0.25); yf=[]
    for zz in zs:
        s=Xt[(np.abs(Xt[:,2]-zz)<0.125)&(np.abs(Xt[:,0])<1.0)&(Xt[:,1]>-1)]; yf.append(s[:,1].max() if len(s) else np.nan)
    yf=np.array(yf); g=~np.isnan(yf); zs,yf=zs[g],yf[g]
    # chin-neck corner: max turn of the front profile (cervicomental point), below menton-1
    best=(0,zs[len(zs)//2])
    for i in range(4,len(zs)-4):
        if zs[i]>R['menton_z']-0.5: break
        if zs[i]<R['pit_z']+0.4*(R['menton_z']-R['pit_z']): continue
        a=np.arctan2(yf[i]-yf[i-4],1.0); b=np.arctan2(yf[i+4]-yf[i],1.0); t=np.degrees(b-a)
        if t>best[0]: best=(t,zs[i])
    zc=best[1]; zm=(zc+R['pit_z'])/2
    ax=hd-n1; ax/=np.linalg.norm(ax)
    c=n1+ax*((zm-nz)/ax[2])
    e1=u-ax*(u@ax); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1)
    d=X-c; h=d@ax; s=d[np.abs(h)<0.35]; a,b_=s@e1,s@e2; r=np.hypot(a,b_); a,b_=a[r<6.8],b_[r<6.8]
    return dict(corner_z=zc,slice_z=zm,girth=hull_perim(np.c_[a,b_]),gw=a.max()-a.min(),gd=b_.max()-b_.min())
def run(tag):
    F,B,J=load(tag)
    D['Face_ref']=J['Face_ref']; D['Body_ref']=J['Body_ref']
    CS={b:mat(J['Body_ref'][b]) for b in BODY if b in J['Body_ref']}
    Fs,Bs=F[IF],B[IB]
    R,Xt=measure(CS,Fs,Bs)
    floor=B[:,2].min(); top=F[:,2].max()
    R['stature']=top-floor
    R['C7_pct']=(R['C7_z']-floor)/R['stature']*100
    R['acr_pct']=((R['acr_z_l']+R['acr_z_r'])/2-floor)/R['stature']*100
    ul,ur=CS['upperarm_l'][:3,3],CS['upperarm_r'][:3,3]; R['shoulder_w']=np.linalg.norm((ul-ur)[:2])+7.0
    V=np.vstack([Fs,Bs]); P=prof(CS,V); m,i,r=bump(P,12,32); R['bump']=m; R['rmin']=r; R['bump_idx']=i
    R['lip_z']=P[22,1]-CS['neck_01'][2,3]
    R.update(midgirth(CS,Fs,Bs,R))
    D['Face_ref']=D0F; D['Body_ref']=D0B
    return R,P,(F,B,J)
KEYS_=['bump','rmin','girth','gw','gd','C7_pct','acr_pct','stature','shoulder_w','shoulder_dz','chin_pit','pit_z','corner_z','C7_dev','neckbase_turn_deg','seam_max','CVA','tragus_fwd_acr','trap_slope_l','trap_slope_r','trap_dev_l','trap_dev_r']
def line(tag,R): return '%-14s '%tag+' '.join('%s %.2f'%(k,R[k]) for k in KEYS_ if k in R)
if __name__=='__main__':
    import sys
    for tag in sys.argv[1:]:
        R,P,_=run(tag); print(line(tag,R))
