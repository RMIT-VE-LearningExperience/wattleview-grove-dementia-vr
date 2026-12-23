#!/bin/zsh
# bodyfat.sh NAME "[(TAG,{measure:value}),...]" : on NAME (a COPY, not saved) set global body values (Height, Fat, Muscularity; all else free) and write each shape to /tmp/star3/TAG.json
cd /path/to/CharacterDesign; ./ue.sh "import runpy,traceback,studio
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l=a.get_actor_label()
        if a.get_components_by_class(unreal.SkeletalMeshComponent): (studio.remove('/Game/MetaHumans/Src/'+l,l) if not l.startswith('G_') else a.destroy_actor())
    p='/Game/MetaHumans/Src/$1'; c=unreal.load_asset(p); m=runpy.run_path('$PWD/garments/bodyio.py')
    for t,w in $2:
        m['S'].try_add_object_to_edit(c); m['setm'](c,w); studio.place(p,'$1',yaw=0.0); m['dump']('$1',t); M=m['measures'](c); print(t,{k:v[0] for k,v in M.items() if k in('Height','Chest','Waist','Hip','Bicep','Neck','Calf','Fat','Muscularity','Masculine/Feminine')}); studio.remove(p,'$1')
except Exception: print(traceback.format_exc())"
