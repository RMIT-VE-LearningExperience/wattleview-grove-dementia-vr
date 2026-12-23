import sys; from PIL import Image
o=[]; 
for w in sys.argv[2:]:
    for v in('n','n40'): i=Image.open(f'/tmp/star3/col/b_{w}/{w}_{v}.png').convert('RGB'); o.append(i.crop((230,150,680,500)).resize((1000,778),3))
r=len(o)//2; s=Image.new('RGB',(2000,778*r)); [s.paste(i,((k%2)*1000,(k//2)*778)) for k,i in enumerate(o)]; s.save(sys.argv[1],quality=88)
