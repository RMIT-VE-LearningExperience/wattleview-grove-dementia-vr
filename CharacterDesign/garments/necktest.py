"""necktest.py (Unreal): line(label) = back line of the neck of a placed character; tries(name,[{..}]) prints it for sets of body measures (not saved)"""
import runpy,json,studio,unreal
m=runpy.run_path((__file__ if "__file__" in globals() else "").rsplit('/',1)[0]+'/bodyio.py')
def line(name):
    m['dump'](name,'nt'); d=json.load(open('/tmp/star3/nt.json')); n=d['bones']['neck_01'][2]; V=[v for k in('Body','Face') for v in d[k] if abs(v[0])<.9 and v[1]<0]
    L=[min([v[1] for v in V if abs(v[2]-n-z)<.8] or [9]) for z in range(-14,14,2)]
    # bump = largest distance behind the straight line between z -8 and z +8
    a,b=L[3],L[11]; bump=max((a+(b-a)*(i-3)/8)-L[i] for i in range(4,11)); hol=min((a+(b-a)*(i-3)/8)-L[i] for i in range(4,11))
    return 'bump %.2f hollow %.2f '%(bump,hol)+str([round(x,1) for x in L])
def tries(name,sets):
    p='/Game/MetaHumans/Src/'+name; c=unreal.load_asset(p)
    for s in sets:
        try: m['setm'](c,s); studio.remove(p,name); studio.place(p,name,yaw=0.0); q=m['measures'](c); print('TRY',s,line(name),{k:q[k][0] for k in('Neck','Neck Base','Neck Length')})
        except Exception as e: print('TRYerror',s,e)
