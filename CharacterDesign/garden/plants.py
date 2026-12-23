"""plants.py (Blender): tomato plants on a stake, fig tree, grass patch, picket; real leaf geometry (no cards). Writes fbx/*.fbx (metres -> Unreal cm) and a test picture."""
import bpy,math,random,sys; import numpy as np; from mathutils import Vector as V,Matrix,Quaternion
H=__file__.rsplit('/',1)[0]+'/'; bpy.ops.wm.read_factory_settings(use_empty=True)
def img(n,x,ro=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ro
    if isinstance(x,str): t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(H+'tex/'+x); m.node_tree.links.new(t.outputs[0],b.inputs[0])
    else: b.inputs[0].default_value=(*x,1)
    return m
MT=dict(leaf=img('G_leaf','leaf_C.png'),fig=img('G_fig','fig_C.png'),stem=img('G_stem',(.12,.17,.05)),bark=img('G_bark',(.17,.14,.11),.9),red=img('G_red',(.50,.035,.012),.22),orange=img('G_orange',(.55,.17,.02),.24),green=img('G_green',(.22,.31,.06),.28),wood=img('G_wood','wood_C.png',.85),twine=img('G_twine',(.38,.28,.15),.9),grass=img('G_grass',(.13,.22,.045),.6),figf=img('G_figf',(.07,.03,.06),.5))
class M:
    def __init__(s,seed=0): s.v=[];s.f=[];s.u=[];s.m=[];s.r=random.Random(seed)
    def add(s,v,f,u,m): o=len(s.v); s.v+=v; s.f+=[tuple(o+i for i in q) for q in f]; s.u+=u; s.m+=[m]*len(f)
    def obj(s,n):
        me=bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in s.v],[],s.f); k=sorted(set(s.m)); [me.materials.append(MT[x]) for x in k]; ix={x:i for i,x in enumerate(k)}; me.polygons.foreach_set('material_index',[ix[x] for x in s.m]); me.polygons.foreach_set('use_smooth',[True]*len(s.f)); l=me.uv_layers.new(name='UVMap'); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.array(s.u,float)[li].ravel()); me.validate(); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); print(n,len(s.v),'points',len(s.f),'faces'); return o
    def tube(s,P,R,m,k=7,vs=4.):
        v=[];f=[];u=[]; n=len(P); a=V((1,0,.13))
        for i,p in enumerate(P):
            t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); x=(a-t*a.dot(t)).normalized(); y=t.cross(x); r=R[i] if isinstance(R,list) else R
            for j in range(k+1): q=2*math.pi*j/k; v.append(p+x*r*math.cos(q)+y*r*math.sin(q)); u.append((j/k,i*vs/n))
        for i in range(n-1):
            for j in range(k): f.append((i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j))
        s.add(v,f,u,m)
    def leaf(s,p,d,up,L,W,out,m,droop=.5,fold=.25,n=22,curl=0.):
        """out(v)->half width share; grid of 5 points across"""
        d=d.normalized(); up=(up-d*up.dot(d)).normalized(); v=[];f=[];u=[]; A=(-1,-.5,0,.5,1); c=p.copy(); step=L/n; ang=0.
        for i in range(n+1):
            t=i/n; ang=droop*t*t; dd=(d*math.cos(ang)-up*math.sin(ang)); uu=(up*math.cos(ang)+d*math.sin(ang)); sd=dd.cross(uu); 
            if i: c=c+dd*step
            w=out(t)*W
            for a in A: b=abs(a)*w; v.append(c+sd*(a*w)+uu*(b*fold-(b*b/max(W,1e-6))*(.35+curl)+.05*W*math.sin(9*t+3*a)*abs(a))); u.append((.5+.5*a*out(t)*.98,t))
        for i in range(n):
            for j in range(4): f.append((i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j))
        s.add(v,f,u,m)
def tom(t):   # leaflet with a toothed edge
    b=max(0,math.sin(math.pi*min(t**.72,1)))**.85; return b*(1+.20*(((t*6.3)%1)-.5)*(1-t*.6))+.004
def sphere(s,c,r,m,sq=.86,rib=5,ax=V((0,0,1))):
    v=[];f=[];u=[]; n,k=12,20; q=V((0,0,1)).rotation_difference(ax)
    for i in range(n+1):
        a=math.pi*i/n
        for j in range(k+1): b=2*math.pi*j/k; z=math.cos(a); x=math.sin(a)*(1+.035*math.cos(rib*b)*max(z,0)); dz=-.20*math.exp(-(a/.42)**2); v.append(c+q@V((x*math.cos(b)*r,x*math.sin(b)*r,(z*sq+dz)*r))); u.append((j/k,i/n))
    for i in range(n):
        for j in range(k): f.append((i*(k+1)+j,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1,i*(k+1)+j+1))
    s.add(v,f,u,m)
def tomato(seed,h=1.35,ripe=.5):
    s=M(seed); r=s.r; P=[]; x=y=0.
    for i in range(34): t=i/33; P.append(V((.035*math.sin(5*t+seed)+.02*math.sin(11*t),.035*math.cos(4*t+2*seed)+.03,h*t)))
    s.tube(P,[.0085-.005*i/33 for i in range(34)],'stem'); a=seed*1.3; z=.10
    while z<h:
        i=z/h*33; p=P[int(i)].lerp(P[min(int(i)+1,33)],i%1); a+=math.radians(137.5+r.uniform(-14,14)); t=z/h; L=(.30+.11*r.random())*(1-.50*t**3)*(.8+.5*min(t*3,1)*.5); d=V((math.cos(a),math.sin(a),.55+.5*t)); d.normalize(); R=[]; c=p.copy(); el=0
        for j in range(12): dd=V((d.x,d.y,d.z-1.35*(j/11)**1.3)); dd.normalize(); R.append(c.copy()); c=c+dd*(L/11)
        s.tube(R,[.0028-.0016*j/11 for j in range(12)],'stem',5); up=V((0,0,1))
        for j,sz in((2,.6),(4,.8),(5,.45),(7,1.05),(9,.75),(11,1.25)):
            dd=(R[min(j+1,11)]-R[j-1]).normalized(); sd=dd.cross(up).normalized()
            for k in((-1,1) if j<11 else (0,)): q=(dd*(.55 if k else 1)+sd*k*.95+V((r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(-.25,.12)))); ll=L*.40*sz*r.uniform(.85,1.15); s.leaf(R[j],q,up+V((r.uniform(-.35,.35),r.uniform(-.35,.35),0)),ll,ll*.40,tom,'leaf',droop=r.uniform(.3,1.2),fold=r.uniform(.1,.45),n=20,curl=r.uniform(0,.3))
        z+=r.uniform(.022,.040)
    for k in range(5):   # trusses
        z=(.28+.17*k)*h/1.35+r.uniform(-.03,.03); i=min(int(z/h*33),32); a=r.uniform(0,6.28) if k%2 else -math.pi/2+r.uniform(-.7,.7); p=P[i]; T=[p+V((math.cos(a),math.sin(a),0))*(.012*j)+V((0,0,.010*j-.0022*j*j)) for j in range(11)]; s.tube(T,.0022,'stem',5)
        for j in range(4,11): 
            if r.random()<.2: continue
            sd=V((-math.sin(a),math.cos(a),0))*(1 if j%2 else -1); rr=r.uniform(.021,.034)*(1.05-.03*j); q=T[j]+sd*(rr*.85)+V((0,0,-rr*1.0)); lv=ripe+.35-(.12*k)-.05*(j-4)+r.uniform(-.2,.2); sphere(s,q,rr,'red' if lv>.55 else 'orange' if lv>.36 else 'green',r.uniform(.8,.9)); top=q+V((0,0,rr*.72)); s.tube([T[j],top],.0016,'stem',4)
            for e in range(5): b=e*1.257+j; s.leaf(top,V((math.cos(b),math.sin(b),.35)),V((0,0,1)),rr*.95,rr*.16,lambda t:math.sin(math.pi*min(1,t*.9+.1))**.7,'stem',droop=1.1,n=5)
    s.tube([V((0,0,-.25)),V((.004,0,h+.22))],.0125,'wood',4,12.)
    for z in(.35,.7,1.05): z*=h/1.35; i=int(z/h*33); s.tube([(V((0,0,z))+P[i]-V((0,0,P[i].z)))*1+V((math.cos(b)*.022-(P[i].x*.5),math.sin(b)*.03-(P[i].y*.5)+0,0)) for b in np.linspace(0,6.283,14)],.0018,'twine',5)
    return s.obj('Tomato_%d'%seed)
FIGP=[(0,.03),(.05,.18),(.12,.42),(.20,.62),(.30,.80),(.36,.72),(.40,.40),(.44,.30),(.50,.52),(.58,.66),(.66,.62),(.70,.36),(.73,.22),(.80,.27),(.88,.22),(.95,.12),(1,.01)]
def figo(t): return float(np.interp(t,[a for a,b in FIGP],[b for a,b in FIGP]))
def fig(seed=3):
    s=M(seed); r=s.r; tips=[]
    def br(p,d,L,R0,lv):
        n=9; P=[p]; 
        for i in range(n): d=(d+V((r.uniform(-.16,.16),r.uniform(-.16,.16),r.uniform(-.02,.13)))).normalized(); P.append(P[-1]+d*L/n)
        s.tube(P,[R0*(1-.45*i/n) for i in range(n+1)],'bark',9 if lv<2 else 6)
        if lv<3:
            for k in range((4,3,3)[lv]): i=r.randint(4,n) if lv else n-(k%2); a=r.uniform(0,6.28) if lv else k*1.57+r.uniform(-.4,.4); q=(d*.9+V((math.cos(a),math.sin(a),r.uniform(.0,.5)))*.85).normalized(); br(P[i],q,L*r.uniform(.6,.8),R0*.58,lv+1)
        if lv>=2:
            for i in range(3,n+1): tips.append((P[i],d,lv,i==n))
    br(V((0,0,0)),V((.06,.02,1)),.85,.050,0)
    for p,d,lv,end in tips:
        for k in range(1 if not end else 4):
            a=r.uniform(0,6.28); q=V((math.cos(a),math.sin(a),r.uniform(-.1,.55))); q.normalize(); L=r.uniform(.12,.21); st=p+q*r.uniform(.05,.09); s.tube([p,p.lerp(st,.5)+V((0,0,.008)),st],.0024,'stem',5); s.leaf(st,(q+V((0,0,-.45))),V((q.x*.5,q.y*.5,1)),L,L*.62,figo,'fig',droop=r.uniform(.3,.9),fold=r.uniform(.0,.25),n=34,curl=r.uniform(0,.2))
        if r.random()<.16: sphere(s,p+V((r.uniform(-.03,.03),r.uniform(-.03,.03),-.035)),.02,'figf' if r.random()<.6 else 'green',1.25)
    return s.obj('Fig')
def basil(seed=7):
    s=M(seed); r=s.r
    for k in range(13):
        a=r.uniform(0,6.28); d=V((math.cos(a)*r.uniform(.05,.55),math.sin(a)*r.uniform(.05,.55),1)); d.normalize(); L=r.uniform(.20,.36); P=[d*(L*i/9)+V((math.cos(a),math.sin(a),0))*.02 for i in range(10)]; s.tube(P,[.004-.002*i/9 for i in range(10)],'stem',5)
        for i in range(2,10):
            for e in(0,1): b=a+i*1.57+e*3.14159; q=V((math.cos(b),math.sin(b),r.uniform(.1,.7))); ll=r.uniform(.055,.095)*(1-.45*(i==9)); s.leaf(P[i],q,V((0,0,1)),ll,ll*.34,lambda t:math.sin(math.pi*min(1,t*.93+.05))**.8,'leaf',droop=r.uniform(.3,1.),fold=r.uniform(-.1,.2),n=9,curl=.3)
    return s.obj('Basil')
def grass(seed=5,n=5200,S=1.):
    s=M(seed); r=s.r
    for _ in range(n):
        x,y=r.uniform(-S/2,S/2),r.uniform(-S/2,S/2); a=r.uniform(0,6.28); h=r.uniform(.03,.075); w=r.uniform(.0014,.0028); d=V((math.cos(a),math.sin(a),0)); sd=V((-d.y,d.x,0)); b=r.uniform(.2,.9)*h; v=[];u=[]
        for i,t in enumerate((0,.5,1)): c=V((x,y,0))+V((0,0,h*t))+d*b*t*t; ww=w*(1-t*.85); v+=[c-sd*ww,c+sd*ww]; u+=[(0,t),(1,t)]
        s.add(v,[(0,1,3,2),(2,3,5,4)],u,'grass')
    return s.obj('Grass')
O=[tomato(1),tomato(2,1.5,.6),tomato(3,1.25,.35),tomato(4,1.4,.7),fig(),grass(),basil()]
for o in O:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=H+'fbx/%s.fbx'%o.name,use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE',use_tspace=False,path_mode='STRIP')
# test picture
sc=bpy.context.scene
for i,o in enumerate(O[:4]): o.location=((i-1.5)*.42,0,0)
O[4].location=(1.9,.3,0); O[5].location=(0,0,0); O[6].location=(1.05,-.3,0); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); su.data.energy=4; su.rotation_euler=(.9,.2,-.7); sc.collection.objects.link(su); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.location=(.6,-3.9,1.1); c.rotation_euler=(math.radians(88),0,0); c.data.lens=38; sc.camera=c; sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.device='CPU'; sc.render.resolution_x=1200; sc.render.resolution_y=720; sc.render.filepath='/tmp/s15/plants.png'; bpy.ops.render.render(write_still=True)
