#!/bin/zsh
# full.sh NAME : full render of the baked take, 1920x1080, 24 per second -> Captures/clips/NAME/ and H.264 in the output folder Clips/. Env LIGHT as in take.sh; WHICH='range(89,180)' makes only these frames again
cd /path/to/CharacterDesign; N=$1; O=$PWD/Captures/clips/$N; [ -z "$WHICH" ] && rm -rf $O; rm -f Saved/motion.status
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); s=runpy.run_path('$PWD/motion/takes.py',run_name='x')['SHOTS']['$N']; c['light'](${LIGHT}); c['frames']('${N}${SFX:-_R1}','$N',s,${WHICH:-None},size=(1920,1080),out='$O/')" | grep -E "FRAMES|rror"
./motion/wait.sh ${T:-900}; sleep 2; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python -c "
import glob,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
def k(f):
    try: Image.open(f).load()
    except Exception as e: return f
L=sorted(glob.glob('$O/*.png')); print('frames',len(L),'broken',[b for b in T(8).map(k,L) if b])"; C="/path/to/output/Clips"; mkdir -p "$C"
ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "$O/*.png" -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$C/${2:-$N}.mp4"; ls -la "$C"
