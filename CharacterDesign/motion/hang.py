"""hang.py : angles of the hanging hand (degrees). flex: + = to the palm; dev: + = to the thumb side; pron: direction of the palm (0 = palm to the front, 90 = to the thigh, >90 = turned to the back); curl of each finger joint"""
import retarget as X,numpy as np; from act import *
def show(nm,P,ix,arm,fin):
    for k in 'lr':
        s,e,h=(P[ix(x,k)] for x in arm); f=[[P[ix(x,k)] for x in fin(j)] for j in range(5)]; a=unit(h-e); m=unit(f[2][0]-h); side=unit(f[1][0]-f[4][0]); pn=unit(np.cross(m,side))*(1 if k=='r' else -1)   # palm side
        # palm check: fingers curl to the palm
        if np.dot(f[2][2]-f[2][0],pn)<0: pn=-pn
        sd=unit(side-m*np.dot(side,m)); fl=np.degrees(np.arcsin(np.dot(a,-pn)*-1)); fl=-np.degrees(np.arctan2(np.dot(a,pn),np.dot(a,m))); dv=-np.degrees(np.arctan2(np.dot(a,sd),np.dot(a,m)))
        inw=np.array([-1,0,0.]) if k=='l' else np.array([1,0,0.]); pr=np.degrees(np.arctan2(np.dot(pn,inw),np.dot(pn,[0,1,0]))); el=np.degrees(np.arccos(np.dot(unit(e-s),a)))
        c=[]
        for j in range(1,5):
            v=[unit(f[j][0]-h) if j!=9 else m]+[unit(f[j][i+1]-f[j][i]) for i in range(len(f[j])-1)]; v[0]=m; c.append('/'.join('%.0f'%np.degrees(np.arctan2(np.dot(np.cross(v[i],v[i+1]),np.cross(m,pn)),np.dot(v[i],v[i+1]))) for i in range(len(v)-1)))
        print(f'{nm:9s} {k} flex {fl:5.0f} dev {dv:5.0f} palm {pr:4.0f} elbow {el:3.0f} upper out {np.degrees(np.arctan2(abs(e-s)[0],-(e-s)[2])):.0f} forearm fwd {np.degrees(np.arctan2(a[1],-a[2])):.0f}  curl i,m,r,p',c)
if __name__=='__main__':
    c=X.Clip('static__m_idle_neutral_01'); K={'l':'L ','r':'R '}
    show('Rocketbox',c.P0,lambda x,k:c.ix[K[k]+x],('UpperArm','Forearm','Hand'),lambda j:[f'Finger{j}',f'Finger{j}1',f'Finger{j}2',f'Finger{j}Nub'])
    F=['thumb','index','middle','ring','pinky']
    for n,i in(('David','idle_33'),('Enzo','idle_21'),('Gardener','idle_28'),('Maria82','idle_28')):
        r=Rig(f'data/{n}_skel.json',f'data/{i}.json'); P,G=X.relax(r).fk(f=0); show(n,P[0],lambda x,k:r.ix[x+'_'+k],('upperarm','lowerarm','hand'),lambda j:[f'{F[j]}_0{a}' for a in(1,2,3)])
