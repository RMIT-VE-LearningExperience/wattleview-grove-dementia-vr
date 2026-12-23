#!/bin/zsh
# dnew.sh POSED.npz : new David clothes into the open Unreal scene, then stills (ds2.py)
cd /path/to/CharacterDesign
IMP=1 ./garments/newdrape.sh david si $PWD/$1 2>&1 | grep -iE "rror|hidden|DONE" | cut -c1-200; ./idle.sh David_R2 SDsi 2.5 R1_David_R2 "('front_body',)" | tail -1 | cut -c1-200
rm -f /tmp/s17/dst/*.png; echo WAIT > Saved/motion.status; ./ue.sh "exec(open('/tmp/s17/ds2.py').read())" | tail -1 | cut -c1-200
