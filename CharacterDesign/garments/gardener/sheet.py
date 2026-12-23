"""sheet.py OUT.jpg max_width row_height files... ; '/' starts a new row"""
import sys; from PIL import Image
o,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); rows=[[]]
for a in sys.argv[4:]:
    if a=='/': rows.append([])
    else: rows[-1].append(Image.open(a).convert('RGB'))
R=[]
for r in rows:
    r=[i.resize((round(i.width*H/i.height),H),3) for i in r]; w=sum(i.width for i in r)+6*(len(r)-1); s=Image.new('RGB',(w,H),(255,255,255)); x=0
    for i in r: s.paste(i,(x,0)); x+=i.width+6
    R.append(s)
w=max(i.width for i in R); R=[i.resize((w,round(i.height*w/i.width)),3) for i in R] if len(R)>1 else R; s=Image.new('RGB',(w,sum(i.height for i in R)+6*(len(R)-1)),(255,255,255)); y=0
for i in R: s.paste(i,(0,y)); y+=i.height+6
if s.width>W or s.height>W: k=W/max(s.size); s=s.resize((round(s.width*k),round(s.height*k)),1)
s.save(o,quality=90)
