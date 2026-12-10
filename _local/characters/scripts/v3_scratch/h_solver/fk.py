import json, numpy as np
X=json.load(open('x1.json'))
PAR=X['par']
def qmul(a,b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def qinv(q): return np.array([-q[0],-q[1],-q[2],q[3]])
def qrot(q,v):
    u=np.array(q[:3]); w=q[3]; v=np.array(v,float)
    return v+2*np.cross(u,np.cross(u,v)+w*v)
def aa(axis,deg):
    ax=np.array(axis,float); ax/=np.linalg.norm(ax); h=np.radians(deg)/2
    return np.array([*(ax*np.sin(h)),np.cos(h)])
def local(an,t):
    A=X['anims'][an]; return {n:np.array(v) for n,v in zip(A['names'],A['t'][str(t)])}
def fk(loc, off=None, tadd=None, sc=None):
    """loc: name->[t3,q4,s3]. off: name->quat applied local*off. returns name->(pos,quat,scale)."""
    cs={}
    def g(n):
        if n in cs: return cs[n]
        v=loc[n]; t=v[:3].copy(); q=v[3:7].copy(); s=v[7:10].copy()
        if tadd and n in tadd: t=t+tadd[n]
        if sc and n in sc: s=s*sc[n]
        if off and n in off: q=qmul(q,off[n])
        p=PAR.get(n,'None')
        if p in ('None','') or p not in loc: r=(t,q,s)
        else:
            pt,pq,ps=g(p); r=(pt+qrot(pq,ps*t), qmul(pq,q), ps*s)
        cs[n]=r; return r
    for n in loc: g(n)
    return cs
