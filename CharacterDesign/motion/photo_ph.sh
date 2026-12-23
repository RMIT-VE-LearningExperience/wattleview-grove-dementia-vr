cd /path/to/CharacterDesign; rm -f $1; echo WAIT > Saved/motion.status
[ -n "$2" ] && ./ue.sh "import runpy; p=runpy.run_path('$PWD/motion/photo.py'); $2" | grep -E "BAKED|rror|line|WARN"
./ue.sh "import runpy; p=runpy.run_path('$PWD/motion/photo.py'); p['shot']('$1'$3)"|grep -E "rror|line"; ./motion/wait.sh 90
