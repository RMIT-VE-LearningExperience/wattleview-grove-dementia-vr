"""wallprops.py (venv python): pictures for the wall of Maria's room: T_Calendar.png (month sheet with sticky notes and hand writing) and T_DayClock.png (day-date clock). Script 0:00: "a calendar crowded with bright sticky notes, a day-date clock". Tuesday 3 March; Monday evening: the visit of Antonio."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,calendar; O='/path/to/CharacterDesign/Saved/star17/wall/'; random.seed(4)
S='/System/Library/Fonts/'; hv=lambda s,i=0:ImageFont.truetype(S+'HelveticaNeue.ttc',s,index=i); hand=lambda s:ImageFont.truetype(S+'Supplemental/Bradley Hand Bold.ttf',s)
W,H=1536,2048; im=Image.new('RGB',(W,H),(226,221,208)); d=ImageDraw.Draw(im)
# top: a plain garden picture in flat bands, then the month
for y in range(560):
    u=y/560; c=[(168,186,190),(198,200,180),(120,138,92),(84,104,62)]; k=min(int(u*3),2); f=u*3-k; d.line([(0,y),(W,y)],fill=tuple(int(a+(b-a)*f) for a,b in zip(c[k],c[k+1])))
for i in range(420):
    x,y=random.random()*W,300+random.random()*260; r=10+random.random()*34; g=random.randint(-18,18); col=random.choice([(92,116,66),(70,94,54),(120,134,78),(178,92,70),(206,170,96)]); d.ellipse([x-r,y-r*.8,x+r,y+r*.8],fill=tuple(max(0,min(255,v+g)) for v in col))
t=im.crop((0,0,W,560)).filter(ImageFilter.GaussianBlur(9)); im.paste(t,(0,0)); d=ImageDraw.Draw(im)
d.rectangle([0,560,W,780],fill=(226,221,208)); d.text((W/2,650),'MARCH',font=hv(120,1),fill=(60,58,54),anchor='mm')
x0,y0,cw,ch=48,790,(W-96)/7,(H-840)/6
for i,n in enumerate(('Mon','Tue','Wed','Thu','Fri','Sat','Sun')): d.text((x0+cw*(i+.5),y0-34),n,font=hv(44,1),fill=(110,104,96),anchor='mm')
for i in range(8): d.line([(x0+cw*i,y0),(x0+cw*i,y0+ch*6)],fill=(150,144,132),width=3)
for j in range(7): d.line([(x0,y0+ch*j),(W-48,y0+ch*j)],fill=(150,144,132),width=3)
off=6   # 1 March is a Sunday (Tuesday is the 3rd)
for n in range(1,32): k=n-1+off; d.text((x0+cw*(k%7)+14,y0+ch*(k//7)+8),str(n),font=hv(50,0),fill=(70,66,60))
def cell(n): k=n-1+off; return x0+cw*(k%7+.5),y0+ch*(k//7+.55)
d.line([(cell(2)[0]-80,cell(2)[1]+50),(cell(2)[0]+80,cell(2)[1]-50)],fill=(150,50,44),width=7)
Y,P,B,G,Or=(246,222,92),(240,140,164),(128,190,222),(168,212,112),(246,170,84)
def note(x,y,s,col,lines,rot):
    n=Image.new('RGBA',(s+80,s+80),(0,0,0,0)); sh=Image.new('RGBA',n.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle([48,54,s+50,s+58],fill=(40,34,26,120)); n=Image.alpha_composite(n,sh.filter(ImageFilter.GaussianBlur(9))); q=ImageDraw.Draw(n)
    for i in range(s): e=1-.10*(i/s)**2 if i>s*.2 else .95; q.line([(40,40+i),(40+s,40+i)],fill=tuple(int(c*e) for c in col)+(255,))
    fs=int(s*(.21 if len(lines)>2 else .25))
    for i,l in enumerate(lines):
        f=hand(fs)
        while f.getlength(l)>s*.9: f=hand(int(f.size*.93))
        q.text((40+s*.07,40+s*.16+i*fs*1.18),l,font=f,fill=(38,44,84,255))
    n=n.rotate(rot,resample=Image.BICUBIC,expand=False); im.paste(n,(int(x-s/2-40),int(y-s/2-40)),n)
note(*cell(2),215,Y,('Antonio','tonight'),4); note(*cell(5),225,P,('Doctor','10:30'),-5); note(cell(4)[0]-30,cell(4)[1]+70,205,B,('Hair','2 pm'),6)
note(*cell(10),235,Or,('Antonio','6 pm'),-3); note(*cell(13),220,G,('Music','after','lunch'),5); note(cell(17)[0],cell(17)[1]-10,225,Y,('New','glasses'),-6); note(*cell(20),215,P,('Call','Antonio'),3); note(*cell(25),230,B,('Garden','walk'),-4); note(*cell(15),215,Y,('Mass','9:30'),4)
note(1270,470,330,Y,('Maria,','lunch is','at 12:00'),-7); note(270,420,310,P,('Glasses','are in the','top drawer'),6); note(700,300,300,G,('Antonio','comes on','Monday'),-3)
d=ImageDraw.Draw(im); [d.ellipse([x-13,12,x+13,38],fill=(70,66,60)) for x in range(40,W,64)]
im.save(O+'T_Calendar.png')
W,H=1536,1024; im=Image.new('RGB',(W,H),(232,230,224)); d=ImageDraw.Draw(im); d.rounded_rectangle([70,70,W-70,H-70],30,fill=(9,11,15))
for y,t,s,c in((230,'TUESDAY',210,(236,238,240)),(440,'Morning',150,(246,214,120)),(650,'7:42',270,(236,238,240)),(860,'3 March',130,(190,200,212))): d.text((W/2,y),t,font=hv(s,1),fill=c,anchor='mm')
im.save(O+'T_DayClock.png')
a=Image.open(O+'T_Calendar.png').resize((768,1024)); b=Image.open(O+'T_DayClock.png').resize((768,512)); c=Image.new('RGB',(1546,1024),'grey'); c.paste(a,(0,0)); c.paste(b,(778,0)); c.save('/tmp/s17/wall.png')
