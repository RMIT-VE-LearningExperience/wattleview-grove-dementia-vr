src=open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/b15/b15_measure.py").read().split("\n")
exec("\n".join(src[:283]))
print("DBG R", {k:R[k] for k in R if not isinstance(R[k],list)})
nf = hd - la
for t in (0.2,0.5,0.9):
    q = la + t*nf
    comps,u,w = slice_mesh(BV,BT,q,nf)
    for c in comps:
        cen = np.vstack([c["A"],c["B"]]).mean(0)
        q2=np.array([0,0.0])
        print("DBG t",t,"per",round(c["per"]*100,1),"dist",round(float(np.linalg.norm(cen-q))*100,1),"contains",contains(c,q2), "n",len(c["A"]))
