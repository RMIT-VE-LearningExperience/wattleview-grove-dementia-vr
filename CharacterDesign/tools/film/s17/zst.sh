cd /path/to/CharacterDesign
P=${1:-Maria82_R2} S=${2:-S82zt} Z=${3:-1.0}; [ $P = Maria82_R2 ] && export BRUISE=T_Maria82_Body_Bruise3
./restart.sh | tail -2
for i in 1 2; do ./motion/ready.sh $P $S $Z 2>&1 | tee /tmp/s17/ready.txt | tail -6; grep -q "OPEN FAILED" /tmp/s17/ready.txt || break; done
[ -n "$4" ] && { echo WAIT > Saved/motion.status; ./ue.sh "import runpy; runpy.run_path('$4')" | tail -1; ./motion/wait.sh 300 | tail -1; }
echo STAGE END
