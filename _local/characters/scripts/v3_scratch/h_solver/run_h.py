import sys,json; sys.path.insert(0,'.')
from bh import *
from ev2 import ev3, KEYS
P0={"lo":-2.96,"seg":{"spine_04":1.0,"spine_05":5.0,"neck_01":9.0,"neck_02":13.0},"zf":6.98,"knee":5,"sep":20.0,"toe":8.0,
    "abd":10,"aflex":3.3,"elb":15,"twk":1.0}
if __name__=='__main__':
    p=dict(P0); p.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
    loc,tl,cs,info=build(p); m,cs,S=ev3(loc)
    print(json.dumps({k:round(float(m[k]),2) for k in KEYS}))
