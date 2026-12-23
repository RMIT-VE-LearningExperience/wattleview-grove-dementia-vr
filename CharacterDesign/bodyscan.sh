#!/bin/zsh
# bodyscan.sh NAME TAG1 "{..}" TAG2 "{..}" ... : for each set of body measures (all others free) write the shape to /tmp/star3/TAG.json (not saved)
cd /path/to/CharacterDesign; N=$1; shift
while [ $# -gt 0 ]; do ./ue.sh "import runpy,studio,traceback
try:
    p='/Game/MetaHumans/Src/$N'; c=unreal.load_asset(p); m=runpy.run_path('$PWD/garments/bodyio.py'); m['S'].try_add_object_to_edit(c)
    w={k:None for k in m['measures'](c)}; w.update($2); m['setm'](c,w); studio.remove(p,'$N'); studio.place(p,'$N',yaw=0.0); m['dump']('$N','$1'); print({k:v[0] for k,v in m['measures'](c).items() if k in('Chest','Waist','Hip','Neck Base','Neck','Neck to Waist','Across Shoulder','Shoulder Height','Neck Length','Hand Circumference','Inseam')})
except Exception: print(traceback.format_exc())"; shift 2; done
