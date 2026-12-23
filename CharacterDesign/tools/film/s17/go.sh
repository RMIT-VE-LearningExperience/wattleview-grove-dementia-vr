cd /path/to/CharacterDesign; echo WAIT > Saved/motion.status; ./ue.sh "import runpy; runpy.run_path('$1')" | tail -1; ./motion/wait.sh ${2:-100} | tail -1
