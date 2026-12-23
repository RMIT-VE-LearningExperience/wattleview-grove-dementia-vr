"""where.py CACHE CAPS.json name : head coordinates (cm) of the mouth and nose, estimated from the capture landmarks at the eye scale"""
import json,sys,numpy as np
p=np.array(json.load(open(sys.argv[1]))[sys.argv[2]]['pts'])[:,:2]; a,b=p[[33,133]].mean(0),p[[263,362]].mean(0); s=6.3/np.hypot(*(b-a)); c=(a+b)/2
for n,i in dict(brow=105,browin=107,corner=61,mouth=13,nose=129,lip=17,chin=152,eyeout=33,jaw=172).items(): print(n,((p[i]-c)*s*[1,-1]).round(2))
