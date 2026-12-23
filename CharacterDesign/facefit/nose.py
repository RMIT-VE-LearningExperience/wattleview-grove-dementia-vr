"""nose.py IN OUT bridge tipfwd tipdown : Italian profile. Depth of the bridge (cm), base of the tip forward, tip down. Smooth, nose only."""
import numpy as np,json,os,sys
C=os.path.expanduser('/path/to/CharacterDesign/Content/Python/claude/cache/verts_%s.json')
i,o,b,f,dn=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6])
v=np.array(json.load(open(C%i))).reshape(-1,3); e=v[28955:30495].mean(0); h=v[:24049]-e; x,y,z=h.T
g=lambda a,m,s:np.exp(-((a-m)/s)**2/2); front=np.clip((y-1.2)/.8,0,1)
w=g(x,0,.6)*front
h[:,1]+=b*w*g(z,-1.4,1.0)+.45*b*w*g(z,.3,.8)          # bridge, and a little at the nasion
tip=g(x,0,.75)*np.clip((y-2.6)/1.0,0,1)
h[:,1]+=f*tip*g(z,-4.7,.45); h[:,2]-=dn*tip*g(z,-4.3,.8)
v[:24049]=h+e; json.dump([round(float(q),5) for q in v.ravel()],open(C%o,'w')); print(o,'max move',np.linalg.norm(h-(np.array(json.load(open(C%i))).reshape(-1,3)[:24049]-e),axis=1).max().round(3))
