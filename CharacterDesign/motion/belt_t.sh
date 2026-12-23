#!/bin/zsh
# belt_t.sh LABEL TAG : near pictures of the belt in the idle -> /tmp/star11/TAG.jpg
cd /path/to/CharacterDesign; rm -f Saved/motion.status /tmp/star11/$2_?.png
./ue.sh "import runpy
M=runpy.run_path('$PWD/motion/motion.py')
J=[dict(body=(M['IDLE_B'],t),face=(M['IDLE_F'],t),cam=(a,d,h,26),out='/tmp/star11/$2_%d.png'%i) for i,(t,a,h,d) in enumerate(((30,0,102,70),(30,35,102,70),(30,-35,102,70),(12,90,102,110),(12,180,102,110),(23,20,102,140)))]
M['run']('$1',J,size=(900,700),warm=14)"; ./motion/wait.sh 60; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star11/$2.jpg 3 660 /tmp/star11/$2_{0..5}.png
