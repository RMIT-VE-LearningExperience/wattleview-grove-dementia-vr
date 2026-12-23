"""belt9.py: David's belt stitch goes up to the buckle and round the tip of the tail; extra close views for the check of the clothes"""
p='men2_c/belt.py'; s=open(p).read(); a="line(np.linspace(.160,L-.030,150),z,T+.0008); line(np.linspace(.024,.136,24),z,.0033+T+.0008)"; assert s.count(a)==1
s=s.replace(a,"line(np.linspace(.156,L-.0185,152),z,T+.0008); line(np.linspace(.0225,.1352,24),z,.0033+T+.0008)")
b="for h_ in(.052"; assert s.count(b)==1
s=s.replace(b,"""a_=np.linspace(-90,90,21)*math.pi/180; ca_,sa_=np.cos(a_),np.sin(a_); t_=.135+.0178*ca_; P_,nn_,uu_=at(t_); tt_=np.cross(uu_,nn_); tt_*=np.sign((tt_*(at(t_+.001)[0]-P_)).sum(1))[:,None]; q_=lambda d:P_+uu_*((H-.0032+d)*sa_)[:,None]+tt_*(d*ca_)[:,None]+nn_*(.0033+T+.0008); me.grid(np.stack([q_(-.00045),q_(.00045)],1),np.stack([np.stack([a_*.015,0*a_],1),np.stack([a_*.015,0*a_+.0009],1)],1),'M_shoe_stitch','belt_stitch',flip=True)   # round the tip
"""+b); open(p,'w').write(s); compile(s,p,'exec')
for d in('men2_c','gardener_c'):
    p=d+'/render.py'; s=open(p).read()
    if "'pk':" not in s: s=s.replace("VW={","VW={'pk':(12,(.10,-.10,1.27),.62,.05,70,860,760),'bk':(4,(.05,-.12,1.0),.55,.1,70,860,600),'us':(75,(.12,0,1.22),1.0,.0,70,760,860),'us-':(-75,(-.12,0,1.22),1.0,.0,70,760,860),'cu':(50,(.27,0,1.10),.6,.15,70,760,760),'cu-':(-50,(-.27,0,1.10),.6,.15,70,760,760),'sb1':(150,(.2,0,1.32),.9,.1,70,760,760),'sb2':(-150,(-.2,0,1.32),.9,.1,70,760,760),",1); open(p,'w').write(s); compile(s,p,'exec')
