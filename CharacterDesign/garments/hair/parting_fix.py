# runs inside parting.py: height above the skin is scaled so that the top line goes smoothly over the parting, with a small natural dip
import math
ys=np.arange(3.,12.6,.5); xs=np.arange(-6.5,2.26,.25); SK=np.full((len(ys),len(xs)),np.nan); TP=SK.copy()
for i,y in enumerate(ys):
    for j,x in enumerate(xs):
        h=bv.ray_cast(Vector((x,y,top+8)),Vector((0,0,-1)))[0]; SK[i,j]=h.z if h else np.nan
        m=(np.abs(P[:,0]-x)<.22)&(np.abs(P[:,1]-y)<.4)&(P[:,2]>top-7); TP[i,j]=np.quantile(P[m,2],.97) if m.sum()>25 else np.nan
R=np.ones_like(SK)
for i,y in enumerate(ys):
    ok=np.isfinite(TP[i])&np.isfinite(SK[i])
    if ok.sum()<12: continue
    a_,b_=np.interp([-4.9,.8],xs[ok],TP[i][ok]); t=np.clip((xs+4.9)/5.7,0,1); T=a_*(1-t)+b_*t+.12*np.sin(np.pi*t)-.38*np.exp(-((xs+2.9)/.9)**2)
    q=(T-SK[i])/np.maximum(TP[i]-SK[i],.25); q=np.where((xs>-4.9)&(xs<.8)&ok,q,1); R[i]=np.clip(q,.6,1.7)
for _ in range(7):
    Z=np.pad(R,1,mode='edge'); R=(Z[1:-1,1:-1]*2+Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/6
print('Q ratio',R[::4,::4].round(2).tolist())
fx=(P[:,0]-xs[0])/.25; fy=(P[:,1]-ys[0])/.5; k=(fx>0)&(fx<len(xs)-1.01)&(fy>0)&(fy<len(ys)-1.01)&(P[:,2]>top-6); ii=np.where(k)[0]; X,Y=fx[k],fy[k]; x0,y0=X.astype(int),Y.astype(int); u,v=X-x0,Y-y0
B=lambda G:(G[y0,x0]*(1-u)+G[y0,x0+1]*u)*(1-v)+(G[y0+1,x0]*(1-u)+G[y0+1,x0+1]*u)*v
r=B(R); s=B(SK); fd=np.clip((P[ii,1]-3.2)/2.2,0,1); r=1+(r-1)*fd; h=P[ii,2]-s; g=np.isfinite(h)&(h>.0); P[ii[g],2]=s[g]+h[g]*r[g]; print('Q moved',int(g.sum())); prof(P)
tt=np.concatenate([np.linspace(0,1,c) for c in C]); bpy.ops.wm.read_factory_settings(use_empty=True)
cu=bpy.data.hair_curves.new('Hair'); cu.add_curves([int(c) for c in C]); cu.points.foreach_set('position',P.astype(np.float32).ravel()); cu.points.foreach_set('radius',(.0045*(1-.5*tt)).astype(np.float32)); ob=bpy.data.objects.new('Hair',cu); bpy.context.scene.collection.objects.link(ob); ob.select_set(True)
bpy.ops.wm.alembic_export(filepath=a[2],selected=True,start=1,end=1,export_hair=False,export_particles=False,as_background_job=False)
