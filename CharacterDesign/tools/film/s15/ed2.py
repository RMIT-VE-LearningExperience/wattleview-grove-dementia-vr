p='garments/posedrape.py'; s=open(p).read()
s=s.replace("d=.002,x0=.19,x1=.225):","d=.002,x0=.19,x1=.225,zmin=-9):").replace("s=sm(abs(p.V[i,0]),x0,x1)[:,None]","s=(sm(abs(p.V[i,0]),x0,x1)*sm(p.V[i,2],zmin,zmin+.02))[:,None]"); assert "zmin+.02" in s; open(p,'w').write(s)
p='garments/drape_david.py'; s=open(p).read()
s=s.replace("sleeve(po,P,b,sk,.003,.165,.19);","sleeve(po,P,b,sk,.003,.165,.19,1.285);")
a="(1-sm(abs(po.V[ids][:,0]),.17,.19))"; assert a in s
s=s.replace("*"+a,"*TR").replace("1-sm(abs(po.V[ids][:,0]),.17,.19)","TR").replace("wz=sm(P[ids]","TR=1-sm(abs(po.V[ids][:,0]),.17,.19)*sm(po.V[ids][:,2],1.285,1.305); wz=sm(P[ids]",1); open(p,'w').write(s)
