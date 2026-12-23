# photo_restart.sh : restart, both persons, garden (run in the background)
cd /path/to/CharacterDesign; ./restart.sh || exit 1; zsh motion/photo_stage.sh || zsh motion/photo_stage.sh
./ue.sh "import runpy; p=runpy.run_path('$PWD/motion/photo.py'); p['garden'](k=4500,pitch=-38,yaw=62,lux=28,sky=3.4,fog=.02); p['fill'](48); p['stand']()" | grep -E "rror|BAKED|FIT"; echo STAGE READY; ./mem.sh
