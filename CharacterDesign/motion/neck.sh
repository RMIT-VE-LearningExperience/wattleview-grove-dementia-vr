#!/bin/zsh
# neck.sh LABEL TAG : six near pictures of the collar in the idle -> /tmp/star3/TAG.jpg
cd /path/to/CharacterDesign; rm -f Saved/motion.status
./ue.sh "import runpy
R=runpy.run_path('$PWD/motion/collar.py'); M=R['M']
J=[dict(body=(M['IDLE_B'],t),face=(M['IDLE_F'],t),cam=(a,95,h,26),out='/tmp/star3/$2_%d.png'%i) for i,(t,a,h) in enumerate(((30,35,146),(30,0,150),(12,-35,146),(8,35,146),(23,0,150),(36,60,146)))]
M['run']('$1',J,size=(700,700),warm=14)"; ./motion/wait.sh 40; ~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/$2.jpg 3 600 /tmp/star3/$2_{0..5}.png
