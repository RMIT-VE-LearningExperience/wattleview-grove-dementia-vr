"""gate.py TAKE [LIVE.json] (plain Python): the HARD LIMIT for hands that hold a thing. Uses the joints that Unreal shows (live.py, with the corrective joints) and the real skin.
Limits: wrist to the side 10 deg, wrist to the back or palm 25 deg, each finger pad within .3 cm of the board, skin not more than .3 cm through the board. Writes data/gate_TAKE.json with the finger print of the take;
ok(TAKE) is False when a check failed, was not made, or the take file changed after the check. film.py calls ok() and refuses a take that did not pass."""
import json,sys,os,hashlib; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; D=HERE+'data/'; SIDE,BEND,GAP,THRU=10.,25.,.3,.3
def mark(K): return hashlib.md5(b''.join(open(D+'%s_%s.json'%(x,K),'rb').read() for x in('take','board'))).hexdigest()
def ok(K):
    try: g=json.load(open(D+'gate_%s.json'%K)); return bool(g['ok'] and g['mark']==mark(K))
    except Exception: return False
def main(K,live='/tmp/s15/live.json'):
    sys.path.insert(0,HERE); import numpy as np; from grip import Hand,wrist_angles,contact,cross_,tonal,pen; from act import qr,qi,qm,qn
    L=json.load(open(live)); N=L['N']; B=json.load(open(D+'board_%s.json'%K)); W=json.load(open(HERE+'../Saved/star15/w_body.json')); nm=[b[1] for b in W['B']]; R=np.array([b[2] for b in W['B']]); V0=np.array(W['V']); bad=[]; worst={}
    for k in B.get('hands','lr'):
        H=Hand(k); used=sorted({b for v in H.ids for b,x in W['W'][v]}); M={b:np.zeros(len(H.ids)) for b in used}
        for i,v in enumerate(H.ids):
            for b,x in W['W'][v]: M[b][i]+=x
        tot=sum(M.values())
        for f,P in L['D'].items():
            P=np.array(P); fr=int(f); g=lambda n:P[N.index(n)]; V=np.zeros((len(H.ids),3))
            for b in used: t=g(nm[b]); q=qn(qm(qn(t[3:]),qi(qn(R[b,3:])))); V+=(t[:3]+qr(np.broadcast_to(q,V.shape[:1]+(4,)),V0[H.ids]-R[b,:3]))*(M[b]/tot)[:,None]
            C=(np.array(B['C'][fr]),np.array(B['Q'][fr])); U=tonal(C,V); fl,dv=wrist_angles(g('lowerarm_'+k)[:3],g('hand_'+k)[:3],qn(g('hand_'+k)[3:]),H); c=contact(H,U); th=max(float(cross_(U,H.E).max()),0.); r=dict(side=abs(float(dv)),bend=abs(float(fl)),gap=max(abs(x) for x in c.values()),through=th)
            for n,v in r.items():
                if v>worst.get((k,n),(-1,))[0]: worst[k,n]=(v,fr,c if n=='gap' else '')
                if v>dict(side=SIDE,bend=BEND,gap=GAP,through=THRU)[n]: bad.append((k,n,fr,round(v,2)))
    for (k,n),(v,fr,c) in worst.items(): print('hand',k,n,'%.2f'%v,'at frame',fr,{a:round(b,2) for a,b in c.items()} if c else '')
    n=len(L['D']); full=n>=B.get('n',len(B['C']))/20; print('GATE',K,'PASS' if not bad and full else 'FAIL','checked frames',n,'faults',len(bad),bad[:4]); json.dump(dict(ok=not bad and full,mark=mark(K),frames=n,worst={k+' '+n:round(v[0],3) for (k,n),v in worst.items()}),open(D+'gate_%s.json'%K,'w')); return not bad
if __name__=='__main__': sys.exit(0 if main(*sys.argv[1:]) else 1)
