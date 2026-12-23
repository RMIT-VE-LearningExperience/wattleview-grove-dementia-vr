"""girth.py KEY POSED.npz : girths of the clothes and the body in the pose (cm), in planes across the bones"""
from posedrape import *
from scipy.spatial import ConvexHull
def g(V,o,d,keep):
    d=d/np.linalg.norm(d); t=(V-o)@d; q=V[keep&(abs(t)<.012)]; 
    if len(q)<5: return 0
    u=unit(np.cross(d,[.3,1,.2])[None])[0]; v=np.cross(d,u); return ConvexHull(np.c_[(q-o)@u,(q-o)@v]).area*100
def main(key,npz,po,tr):
    D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); sk=Skel(key,KEYS[key],120,quiet=True); b=Part(D,'Body',sk); B=b.pose(sk.mats(1.)); w=lambda p,n:p.W@np.array([any(q in x for q in n) for x in sk.N]).astype(float)
    ex=lambda p,n:(lambda V,W:np.array([(V*w1[:,None]).sum(0)/w1.sum() for w1 in [W]])[0])(p,n)
    for n,ln,sel in((po,'trunk',lambda p:w(p,('arm','hand','index','middle','ring','pinky','thumb','clavicle'))<.45),(tr,'leg_l',lambda p:(p.V[:,0]>.004))):
        p=Part(D,n,sk); P=N[n+'.P']*MY; m=big(p)&sel(p); mb=sel(b)
        for z in ((1.35,1.3,1.25,1.2,1.15,1.1) if ln=='trunk' else (.95,.7,.6,.5,.4,.3,.2,.1)): o=np.array([0,0,z]); print(ln,z,'cloth %.0f body %.0f'%(g(P,o,np.array([0,0,1.]),m),g(B,o,np.array([0,0,1.]),mb)))
if __name__=='__main__': main(*sys.argv[1:])
