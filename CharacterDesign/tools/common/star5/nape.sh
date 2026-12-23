cd /path/to/CharacterDesign; python3 -c "
from PIL import Image
a=Image.open('Captures/persons/$1_back_face.png').convert('RGB').crop((280,820,860,1130)).resize((1160,620)); b=Image.open('Captures/persons/$1_three_quarter_body.png').convert('RGB'); w,h=b.size; b=b.crop((int(w*.28),int(h*.08),int(w*.68),int(h*.36))).resize((590,620)); s=Image.new('RGB',(1750,620)); s.paste(a,(0,0)); s.paste(b,(1160,0)); s.save('/tmp/star5/nape.jpg')"
