src=open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/b15/b15_measure.py").read().split("\n")
exec("\n".join(src[:38]))
la=bone("lowerarm_l"); hd=bone("hand_l"); q=la+0.5*(hd-la)
d=np.linalg.norm(BV-q,axis=1); print("DBG near q",(d<0.03).sum(),(d<0.05).sum(),"min",d.min())
n=(hd-la)/np.linalg.norm(hd-la); dd=(BV-q)@n
m=(np.abs(dd)<0.003)&(d<0.08); print("DBG band",m.sum())
used=np.zeros(len(BV),bool); used[BT.ravel()]=True; print("DBG verts in tris",used.sum(),len(BV),"near q in tris",(used&(d<0.05)).sum())
exec("\n".join(src[38:135]))
comps,u,w=slice_mesh(BV,BT,q,hd-la)
for c in comps:
    cen=np.vstack([c["A"],c["B"]]).mean(0); print("DBG comp per",round(c["per"]*100,1),"cen",cen.round(3),"dist",round(float(np.linalg.norm(cen-q))*100,1))
