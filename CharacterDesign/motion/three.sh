#!/bin/zsh
# three.sh SUFFIX_MEN SUFFIX_G : the motion test of the three men with the sets SD/SE<..> and SG<..> -> /tmp/star3/{walk,rom,idle}_{D,E,G}2.jpg
cd /path/to/CharacterDesign
for x in "David_R1 SD$1 1.6 D2" "Enzo_R1 SE$1 1.6 E2" "Gardener_R1 SG$2 1.6 G2"; do a=(${=x}); ./restart.sh 2>&1 | tail -1; ./motion/ready.sh $a[1] $a[2] $a[3]; ./motion/t.sh $a[1] $a[4]; done
