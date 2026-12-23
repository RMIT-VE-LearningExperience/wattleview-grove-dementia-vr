#!/bin/zsh
# hairtry.sh NAME item ... : front and three-quarter capture for each hair item, all other values from looks/NAME.txt (the colour text can have nested brackets)
cd /path/to/CharacterDesign; N=$1; shift
for h in $*; do NOFRONT=1 ./dress.sh $N H_${N}_$h "$(sed -E "s#Hair/WI_Hair_[A-Za-z_0-9]+#Hair/WI_Hair_$h#" looks/$N.txt)" "('front_face','three_quarter_face')" | grep -E "rror|WARN"; done; true
