#!/bin/zsh
# texone.sh NAME TYPE OUT.png : as texfull.sh, for skin images that are not virtual (no sweep needed)
cd /path/to/CharacterDesign; P="import runpy
m=runpy.run_path('$PWD/Content/Python/claude/12_texplane.py')"
./ue.sh "$P
t=m['tex']('$1','$2'); print(m['setup']('$1','$2'),t.get_name(),t.blueprint_get_size_x(),'virtual',t.get_editor_property('virtual_texture_streaming'))"; sleep 3
./ue.sh "$P
print(m['shoot']('${3:h}','${3:t}')); m['clean']()"; stat -f %z $3
