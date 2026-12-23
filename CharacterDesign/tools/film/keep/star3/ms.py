from PIL import Image
G='/path/to/CharacterDesign/garments/'
a=[Image.open(G+p).convert('RGB').crop((0,700,1024,1024)).resize((900,285)) for p in('gardener/unreal/f/face4.png','men2/unreal/u/enzo_face4.png','men2/unreal/u/david_face4.png')]
o=Image.new('RGB',(900,875),'red'); [o.paste(x,(0,i*295)) for i,x in enumerate(a)]; o.save('/tmp/star3/masks.png')
