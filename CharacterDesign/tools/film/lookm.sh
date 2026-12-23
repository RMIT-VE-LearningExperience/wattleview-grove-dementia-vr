cd /tmp/s17/p; B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P /tmp/s17/viewm.py --"; I=${1:-mp.npz}
i=0; for a in "0 180 .22 -.02 -" "0 150 .22 -.02 -" "0 215 .22 -.02 -" "2 0 .24 -.03 -" "2 40 .24 -.03 -" "2 -45 .24 -.03 -"; do ${=B} $I /tmp/s17/p/m$i.png ${=a} >/dev/null 2>&1 & i=$((i+1)); [ $i = 3 ] && wait; done; wait
ffmpeg -v error -y -i m0.png -i m1.png -i m2.png -i m3.png -i m4.png -i m5.png -filter_complex "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[a][b]vstack" ${2:-M.png}
