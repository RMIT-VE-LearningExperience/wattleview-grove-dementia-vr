# near16.sh PREFIX : near pictures of the photograph (neck, chest, straps, hands, belt) at the size of a 6000 px print
cd /path/to/CharacterDesign
n(){ echo WAIT > Saved/motion.status; ./ue.sh "import runpy; p=runpy.run_path('$PWD/motion/photo.py'); p['shot']('$PWD/Saved/star17/$1_$2.png',a=$3,mm=$4,size=(1400,1100),first=40)"|grep -E "rror|line"; ./motion/wait.sh 90; }
for k in ${=2:-neck strap hands belt}; do case $k in
bust) n $1 bust "(-22,0,127)" 200;; neck) n $1 neck "(14,0,152)" 200;; strap) n $1 strap "(-26,0,132)" 200;; hands) n $1 hands "(-6,0,114)" 200;; belt) n $1 belt "(18,0,96)" 200;; side) n $1 side "(-37,0,114)" 200;; low) n $1 low "(-26,0,95)" 200;; esac; done
