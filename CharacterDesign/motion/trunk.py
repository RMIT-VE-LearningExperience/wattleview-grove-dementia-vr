"""trunk.py NAME POSED_REF.json : outline of the dressed trunk (radius for height and direction) in the space of the pelvis and of spine_03 -> data/NAME_trunk.json. keepout(r,name): the forearms and hands stay outside of it."""
import sys,json; sys.path.insert(0,'/path/to/CharacterDesign/motion'); from act import *; from scipy.ndimage import gaussian_filter,gaussian_filter1d,maximum_filter1d
HERE='/path/to/CharacterDesign/motion/'; B2=('pelvis','spine_03'); DZ,NA=1.5,72
def make(name,po,garm,wd='/tmp/star3/'):
    from poke import lbs
    J=json.load(open(po+'.j')); cl=[]
    for g in garm:
        w=json.load(open(wd+'w_%s.json'%g)); C=lbs(w,J)[0]; nm=[b[1] for b in w['B']]; m=np.array([bool(l) and not any(x in nm[max(l,key=lambda k:k[1])[0]] for x in('upperarm','lowerarm','hand','clavicle')) for l in w['W']]); cl.append(C[m])
    cl=np.concatenate(cl); z0=J['pelvis'][2]-28; z1=J['spine_05'][2]+4; cl=cl[(cl[:,2]>z0)&(cl[:,2]<z1)]; c=cl[:,:2].mean(0); n=int((z1-z0)/DZ)+1; T=np.zeros((n,NA)); i=((cl[:,2]-z0)/DZ).astype(int); a=((np.degrees(np.arctan2(cl[:,1]-c[1],cl[:,0]-c[0]))%360)/360*NA).astype(int)%NA; np.maximum.at(T,(i,a),np.hypot(*(cl[:,:2]-c).T))
    from scipy.ndimage import maximum_filter
    T=np.where(T>0,T,maximum_filter(T,(3,3),mode=('nearest','wrap'))); T=gaussian_filter(T,(.6,.6),mode=('nearest','wrap')); json.dump(dict(z0=z0,c=c.tolist(),T=T.round(2).tolist(),J={b:J[b] for b in B2}),open(HERE+f'data/{name}_trunk.json','w')); print('TRUNK',name,T.shape,'radius %.1f..%.1f'%(T.min(),T.max()))
def keepout(r,name,gap=.4,rounds=6):
    D=json.load(open(HERE+f'data/{name}_trunk.json')); T=np.array(D['T']); c=np.array(D['c']); ix=r.ix; first=None
    def depth(p,rad,P,G):
        best=np.full(len(p),-99.); nr=np.zeros((len(p),3))
        for b in B2:
            j=np.array(D['J'][b]); g=np.broadcast_to(j[3:],(len(p),4)); q=j[:3]+qr(g,qr(qi(G[:,ix[b]]),p-P[:,ix[b]])); d=q[:,:2]-c; R=np.hypot(*d.T); z=(q[:,2]-D['z0'])/DZ-.5; ok=(z>-1)&(z<len(T)); z=np.clip(z,0,len(T)-1.001); a=(np.degrees(np.arctan2(d[:,1],d[:,0]))%360)/360*NA-.5; i=z.astype(int); k=np.floor(a).astype(int); u,v=z-i,a-k; t=lambda i,k:T[i,k%NA]; w=(t(i,k)*(1-v)+t(i,k+1)*v)*(1-u)+(t(i+1,k)*(1-v)+t(i+1,k+1)*v)*u
            dp=np.where(ok&((q[:,2]<D['J']['spine_03'][2]-4)==(b=='pelvis')),w+rad+gap-R,-99.); n=np.concatenate([d/np.maximum(R,1)[:,None],np.zeros((len(p),1))],1); n=qr(G[:,ix[b]],qr(qi(g),n)); m=dp>best; best=np.where(m,dp,best); nr[m]=n[m]
        return best,nr
    for it in range(rounds):
        P,G=r.fk(); worst=[]
        for k in 'lr':
            e,h=P[:,ix['lowerarm_'+k]],P[:,ix['hand_'+k]]; S=P[:,ix['upperarm_'+k]]; pts=[(e*(1-t)+h*t,rd) for t,rd in((.3,3.9),(.5,3.6),(.7,3.1),(.85,2.7),(1.,2.5))]+[(P[:,ix[f+'_'+k]],rd) for f,rd in(('middle_01',1.5),('index_02',1.),('middle_02',1.),('pinky_02',.9),('middle_03',.9),('index_03',.9),('thumb_03',.9))]+[((h+P[:,ix['middle_01_'+k]])/2,1.9)]
            dp,nn,pp=[],[],[]
            for p,rd in pts: a,b=depth(p,rd,P,G); dp.append(a); nn.append(b); pp.append(p)
            dp=np.array(dp); w=dp.argmax(0); f=np.arange(r.n); d=np.maximum(dp[w,f],0); n=np.array(nn)[w,f]; p=np.array(pp)[w,f]; worst.append(d.max()); v=p-S; ax=np.cross(v,n); L=np.linalg.norm(ax,axis=1); rv=ax/np.maximum(L,1e-6)[:,None]*(d/np.maximum(np.linalg.norm(v,axis=1),8))[:,None]
            if d.max()<.05: continue
            mag=np.linalg.norm(rv,axis=1); env=gaussian_filter1d(maximum_filter1d(mag,9),4); dirv=gaussian_filter1d(rv,6,axis=0); dirv/=np.maximum(np.linalg.norm(dirv,axis=1),1e-9)[:,None]; rv=dirv*env[:,None]; an=np.linalg.norm(rv,axis=1); q=np.concatenate([rv/np.maximum(an,1e-9)[:,None]*np.sin(an/2)[:,None],np.cos(an/2)[:,None]],1); i=ix['upperarm_'+k]; pr=G[:,r.par[i]]; r.Q[:,i]=qn(qm(qi(pr),qm(q,G[:,i])))
        first=first or worst
        if max(worst)<.05: break
    print('KEEPOUT deepest before l %.1f r %.1f cm, after %d rounds %.2f'%(*first,it+1,max(worst))); return r
if __name__=='__main__': make(sys.argv[1],sys.argv[2],sys.argv[3].split(','))
