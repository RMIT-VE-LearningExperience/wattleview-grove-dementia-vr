#!/bin/zsh
# bodytry.sh NAME TAG "{'Waist':72,...}" : set body measures on NAME (a COPY, not saved), capture the body front, side and the neck profile
cd /path/to/CharacterDesign; O=$PWD/Captures/persons
./ue.sh "import runpy,traceback,studio
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l=a.get_actor_label()
        if l!='$1' and a.get_components_by_class(unreal.SkeletalMeshComponent): (studio.remove('/Game/MetaHumans/Src/'+l,l) if not l.startswith('G_') else a.destroy_actor())
    p='/Game/MetaHumans/Src/$1'; c=unreal.load_asset(p)
    if not studio.find_actor('$1'): studio.place(p,'$1',yaw=0.0)
    m=runpy.run_path('$PWD/garments/bodyio.py'); m['setm'](c,$3); studio.remove(p,'$1'); studio.place(p,'$1',yaw=0.0); print({k:v[0] for k,v in m['measures'](c).items() if v[1]})
    m['dump']('$1','$2')
    studio.capture('$1','warm','$O',only=('front_body',))
except Exception: print(traceback.format_exc())"; sleep 4
./ue.sh "import studio
studio.capture('$1','$2','$O',only=('front_body','profile_body','profile_face','three_quarter_body'))" >/dev/null; for i in $(seq 25); do [ -s $O/$2_profile_body.png ] && [ -s $O/$2_three_quarter_body.png ] && break; sleep 1; done; sleep 1
