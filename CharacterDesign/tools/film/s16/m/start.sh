cd /path/to/CharacterDesign
./restart.sh | tail -2; echo WAIT > Saved/motion.status; ./ue.sh "import runpy; runpy.run_path('/tmp/s16/m/tex.py')" | grep rror; ./motion/wait.sh 30
for i in 1 2; do BRUISE=T_Maria82_Body_Bruise3 ./motion/ready.sh Maria82_R2 S82zs 1.0 2>&1 | tee /tmp/s16/m/ready.txt | tail -6; grep -q "OPEN FAILED" /tmp/s16/m/ready.txt || break; done
echo WAIT > Saved/motion.status; ./ue.sh "import runpy; runpy.run_path('/tmp/s16/m/still.py')" | grep -E "FRAMES|rror|line"; ./motion/wait.sh 110; ./mem.sh; echo STILLS END
