_K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
exec(open(_K+'n3m.py').read().split("\nif __name__")[0])
import numpy as np, json
for rest in ('base','base_s','r3','D_s','nb38_nl8_nk31','nb38_nl8_nk31r'):
    F,B,Jr=load(rest)
    g=np.linalg.norm(F[IF][PR[0]]-B[IB][PR[1]],axis=1)
    com=[b for b in Jr['Body_ref'] if b in Jr['Face_ref']]
    dd=sorted([(np.linalg.norm(np.array(Jr['Face_ref'][b][:3])-np.array(Jr['Body_ref'][b][:3])),b) for b in com],reverse=True)[:6]
    print(rest,'rest pair gap max %.4f'%g.max(),'ref Face-Body diff top',[(round(d,3),b) for d,b in dd])
P=json.load(open(_K+'n3/bt_v3k_R3N.json'))
F,B,Jr=load('D_s')
for k in ('Face','Body'):
    dd=sorted([(np.linalg.norm(np.array(P[k+'_ref'][b][:3])-np.array(Jr[k+'_ref'][b][:3])),b) for b in P[k+'_ref'] if b in Jr[k+'_ref']],reverse=True)[:6]
    print('bt_v3k_R3N %s_ref vs D_s %s_ref'%(k,k),[(round(d,3),b) for d,b in dd])
