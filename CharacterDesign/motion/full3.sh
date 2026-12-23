#!/bin/zsh
# full3.sh NAME FIRST LAST OUTNAME : full test clip of take NAME3 on NAME_R2 (24 per second, SIZE default 1280,720) -> output/Clips/OUTNAME.mp4
cd /path/to/CharacterDesign; N=$1; K=${N}3; O=$PWD/Captures/clips/$K; rm -rf $O; rm -f Saved/motion.status; s=$SECONDS
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); s=runpy.run_path('$PWD/motion/perf3.py',run_name='x')['SHOTS2']['$N']; c['light'](${LIGHT}); c['frames']('${N}_R2','$K',s,range($2,$3),size=(${SIZE:-1280,720}),out='$O/')" | grep -E "FRAMES|rror"
./motion/wait.sh ${T:-900}; sleep 2; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python -c "
import glob
from PIL import Image
L=sorted(glob.glob('$O/*.png')); B=[]
for f in L:
    try: Image.open(f).load()
    except Exception: B.append(f)
print('frames',len(L),'broken',B)"
C="/path/to/output/Clips"; ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "$O/*.png" -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$C/$4.mp4"; ls -la "$C/$4.mp4"; echo $((SECONDS-s)) s; ./mem.sh
