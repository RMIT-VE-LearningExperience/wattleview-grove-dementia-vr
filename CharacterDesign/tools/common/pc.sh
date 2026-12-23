#!/bin/zsh
# pc.sh NAME "pose opts" "tint" TAG : pose, capture body views, sheet
cd /path/to/CharacterDesign; ./pose.sh $1 "$2" | grep -v 'did not return'
./tint.sh $1 "$3" $4 "('front_body','three_quarter_body','profile_body')"; cd Captures/persons; python3 /tmp/star3/g.py /tmp/star3/s1.jpg 560 1000 3 $4_front_body.png $4_three_quarter_body.png $4_profile_body.png
