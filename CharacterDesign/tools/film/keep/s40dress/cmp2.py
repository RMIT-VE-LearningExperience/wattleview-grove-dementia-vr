import bpy,numpy as np,json,glob,os
G='/path/to/CharacterDesign/'; a=np.load('/tmp/s40dress/s40body.npy')
bpy.ops.wm.open_mainfile(filepath=G+'garments/cardigan/s40/outfit.blend',load_ui=False)
b=np.array([v.co[:] for v in bpy.data.objects['Body'].data.vertices]); print('Q s40/outfit vs s40.blend mm',abs(a-b).max()*1000,abs(a-b).mean()*1000, b.max(0),b.min(0))
for f in sorted(glob.glob(G+'_tools/*.json')):
    try: j=json.load(open(f)); v=np.array(j['Body'])*[.01,-.01,.01]
    except Exception: continue
    for n,q in(('s40.blend',a),('s40/outfit',b)): 
        i=np.arange(0,len(q),200); d=np.sqrt(((q[i][:,None]-v[None])**2).sum(2)).min(1); print('Q',os.path.basename(f),n,'nearest mm mean %.2f max %.2f'%(d.mean()*1000,d.max()*1000),len(v))
