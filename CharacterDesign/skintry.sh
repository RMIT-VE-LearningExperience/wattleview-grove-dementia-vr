#!/bin/zsh
# skintry.sh NAME "u,v,tex,undereye_redness" ... : quick skin tests on the character that is in the studio (no hair reset, nothing saved)
cd /path/to/CharacterDesign; N=$1; shift; i=0
for s in $*; do i=$((i+1)); ./ue.sh "import variants,round1,studio
u,v,t,r=[float(q) for q in '$s'.split(',')]; p='/Game/MetaHumans/Src/$N'
variants.skin(p,u=u,v=v,tex=int(t)); round1.accents(p,under_eye=dict(redness=r))
studio.capture('$N','K_${N}_$i','$PWD/Captures/persons',only=('front_face',),warm=10)" | grep -E "rror"; done; true
