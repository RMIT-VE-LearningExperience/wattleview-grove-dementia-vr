import json,sys,numpy as np
from PIL import Image,ImageDraw
W=[]; 
for t in sys.argv[2:]:
    j=json.load(open('/tmp/star3/%s.json'%t)); P=np.array(j['Body']+j['Face']); print(t,'z',P[:,2].min().round(1),P[:,2].max().round(1),'root/pelvis z',[round(j['bones'][n][2],1) for n in('pelvis','calf_l','foot_l','spine_05','neck_01','head')])
    im=Image.new('L',(620,1000),255); d=ImageDraw.Draw(im)
    for x,y,z in P[::1]: X,Y=310+x*5,980-z*5; d.point((X,Y),0); d.ellipse((X-2,Y-2,X+2,Y+2),fill=60)
    d.text((10,10),t,fill=0); W.append(im)
o=Image.new('L',(620*len(W),1000)); [o.paste(w,(620*i,0)) for i,w in enumerate(W)]; o.save(sys.argv[1])
