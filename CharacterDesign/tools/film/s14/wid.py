import bpy,sys,json,numpy as np
A=sys.argv[sys.argv.index('--')+1:]
b=json.load(open('Saved/star13/David_R2_body.json')); print('KEYS',{k:(len(v) if hasattr(v,'__len__') else v) for k,v in b.items()})
P=np.array(b['Body']); print(P.min(0),P.max(0)); NJ=b['bones']; print({k:np.round(NJ[k],1).tolist() for k in('upperarm_l','lowerarm_l','spine_01','spine_03','spine_05','calf_l','foot_l')})
R={}
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name in('David_Polo','David_Trousers','David_Shoes'): 
            vg={x.index:x.name for x in o.vertex_groups}; V=np.array([v.co for v in o.data.vertices])*100; w=np.array([sum(q.weight for q in v.groups if any(k in vg[q.group] for k in('upperarm','lowerarm','hand'))) for v in o.data.vertices]); R[f,o.name]=(V,w)
lim=22
for z in range(108,152,3):
    s=P[(abs(P[:,2]-z)<1)&(abs(P[:,0])<lim+ (0 if z>135 else 0))]; l='z%d skin %.1f y%.1f..%.1f'%(z,s[:,0].max(),s[:,1].min(),s[:,1].max())
    for f in A:
        V,w=R[f,'David_Polo']; q=V[(abs(V[:,2]-z)<1)]; ww=w[(abs(V[:,2]-z)<1)]; t=q[ww<.5]; l+=' | cloth %.1f (armw at side %.2f) y%.1f..%.1f'%(t[:,0].max(),ww[ww<.5][t[:,0].argmax()],t[:,1].min(),t[:,1].max())
    print(l)
for f in A:
    V,w=R[f,'David_Trousers']; S,_=R[f,'David_Shoes']
    for z in(1.5,3,5,8,12,20,30,45,52):
        q=V[(abs(V[:,2]-z)<1)&(V[:,0]>0)]; s=S[(abs(S[:,2]-z)<1)&(S[:,0]>0)]; print(z,'leg x%.1f..%.1f y%.1f..%.1f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()) if len(q) else 'leg -','shoe x%.1f..%.1f y%.1f..%.1f'%(s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()) if len(s) else '-')
