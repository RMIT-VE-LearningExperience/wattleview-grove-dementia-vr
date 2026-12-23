cd /path/to/CharacterDesign
TOP=Cardigan,Blouse V1=$1 FRONT=$2 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garments/men2/covmask.py -- garments/cardigan/s82zd/outfit.blend garments/cardigan/s82zd/face.png garments/cardigan/s82zd/face4.png 2>&1 | grep -E "^Q|rror|line"; garments/impset.sh S82zd $PWD/garments/cardigan/s82zd "[]" "[]" body.png face4.png | tail -1; ./motion/ground.sh Maria82_R1 S82zd 0 | cut -c1-30
LIGHT="scale=1.2,keyz=180,fill=2.8,rim=.32" NOBAKE=1 SIZE=1920,1080 ./motion/take.sh Maria82 "[60,140,180]"
~/Documents/Unreal-Projects/_facefit/.venv/bin/python - <<'P'
from PIL import Image
D='/path/to/CharacterDesign/Captures/clips/test_Maria82/'; s=Image.new('RGB',(1900,400))
for i,(f,b) in enumerate((('0140',(700,700,1300,1080)),('0180',(680,680,1280,1060)),('0060',(700,0,1300,380)))): s.paste(Image.open(D+f+'.png').convert('RGB').crop(b).resize((630,399)),(i*635,0))
s.save('/tmp/star3/cr.jpg')
P
