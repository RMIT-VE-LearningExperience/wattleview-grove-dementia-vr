# N1: write 2-frame key sets (all body tracks, local) for the ref pose and the two best isolation cases. cwd = .../v3/j
exec(open('C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/n1.py').read().split(chr(10)+'if __name__')[0])
def m2q(R):
    w=np.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2
    x=np.sqrt(max(0,1+R[0,0]-R[1,1]-R[2,2]))/2*np.sign(R[2,1]-R[1,2])
    y=np.sqrt(max(0,1-R[0,0]+R[1,1]-R[2,2]))/2*np.sign(R[0,2]-R[2,0])
    z=np.sqrt(max(0,1-R[0,0]-R[1,1]+R[2,2]))/2*np.sign(R[1,0]-R[0,1])
    q=np.array([x,y,z,w]); return q/np.linalg.norm(q)
NKraw=json.load(open(K_+'keys_v3k.json'))['names']
def keyrow(M):
    R,s=split_scale(M); return list(M[:3,3])+list(m2q(R))+list(s)
for tag,CS in [('N1ref',CSR),('N1case_Rb',build({'b'})),('N1case_Ka',build({'a'},base='K'))]:
    L=locs(CS)
    # check quat round trip
    row=[keyrow(L[n]) for n in KNk]
    err=max(np.abs(mat(np.array(r))-L[n]).max() for r,n in zip(row,KNk))
    json.dump({'names':NKraw,'k':[row,row]},open(K_+'keys_%s.json'%tag,'w'))
    m,i,r=bump(prof(CS),12,32); print(tag,'roundtrip err %.2e bump %.2f'%(err,m))
