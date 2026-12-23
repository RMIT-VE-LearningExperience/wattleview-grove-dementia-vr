"""stand.py: weight on one leg with feet that stay on the floor. weight(r,X,Y,DROP,rise): pelvis goes X cm (+ = the person's left), Y cm to the front, the hip of the free side goes down DROP degrees (+ = left hip low); legs are solved again, the feet do not move. unlean(r,...): see perf5."""
from act import *
def arc(a,b): a,b=unit(a),unit(b); return qn(np.concatenate([np.cross(a,b),1+(a*b).sum(-1,keepdims=True)],-1))
def weight(r,X=0.,Y=0.,DROP=0.,down=0.,counter=.8,pitch=0.):
    n=r.n; ix=r.ix; X,Y,DROP,pitch=(np.broadcast_to(np.asarray(v,float),(n,)) for v in(X,Y,DROP,pitch)); P0,G0=r.fk(); pl=ix['pelvis']; r.T=r.T.copy(); r.T[:,pl]+=np.stack([X,Y,-down+0*X],1); r.add('pelvis',(0,1,0),DROP); r.add('spine_01',(0,1,0),-DROP*counter)
    if abs(pitch).max()>0: r.add('pelvis',(1,0,0),pitch)
    for k in 'lr':
        P,G=r.fk(); h,kn,an=(ix[b+k] for b in('thigh_','calf_','foot_')); S,E,A=P[:,h],P[:,kn],P[:,an]; W=P0[:,an]; a=np.linalg.norm(E-S,axis=1); b=np.linalg.norm(A-E,axis=1); d=W-S; L=np.linalg.norm(d,axis=1); D=np.minimum(L,(a+b)*.9995); u=unit(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(np.maximum(a*a-x*x,0)); po=P0[:,kn]-P0[:,h]; po=po-unit(W-P0[:,h])*(po*unit(W-P0[:,h])).sum(1)[:,None]+[0,1.5,0]; po=unit(po-u*(po*u).sum(1)[:,None]); E2=S+u*x[:,None]+po*y[:,None]; A2=S+u*D[:,None]
        gt=qn(qm(arc(E-S,E2-S),G[:,h])); gc=qn(qm(arc(A-E,A2-E2),G[:,kn])); r.Q[:,h]=qn(qm(qi(G[:,r.par[h]]),gt)); r.Q[:,kn]=qn(qm(qi(gt),gc)); r.Q[:,an]=qn(qm(qi(gc),G0[:,an]))
    P,G=r.fk(); print('weight: feet move',[round(float(np.linalg.norm(P[:,ix['foot_'+k]]-P0[:,ix['foot_'+k]],axis=1).max()),2) for k in 'lr'],'hip dz',round(float((P[:,ix['thigh_l']]-P[:,ix['thigh_r']])[:,2].mean()),2),'knee bend',[round(float(np.degrees(np.arccos(np.clip((unit(P[:,ix['calf_'+k]]-P[:,ix['thigh_'+k]])*unit(P[:,ix['foot_'+k]]-P[:,ix['calf_'+k]])).sum(1),-1,1))).mean()),1) for k in 'lr'])
