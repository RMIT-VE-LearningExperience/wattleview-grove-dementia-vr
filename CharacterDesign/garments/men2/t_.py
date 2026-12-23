import sys; sys.path.insert(0,'.'); from tailor import *
for w in('david','enzo'):
    b=Body(w)
    for t in(0,.5,1.): V=b.posed(t); R,T=b.mats(t); print(w,t,V[:b.nb].min(0).round(3),V[:b.nb].max(0).round(3),'det',np.linalg.det(R).min().round(3),'head',(R[b.ix['head']]@b.j('head')+T[b.ix['head']]).round(3),'foot_l',(R[b.ix['foot_l']]@b.j('foot_l')+T[b.ix['foot_l']]).round(3),'foot_r',(R[b.ix['foot_r']]@b.j('foot_r')+T[b.ix['foot_r']]).round(3), 'headverts',V[b.nb:].min(0).round(3))
