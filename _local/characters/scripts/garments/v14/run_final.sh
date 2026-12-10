#!/bin/sh
# v14 final build: collar t5b + cardigan pass 2 (hem, placket, cuffs) (re-run: sh run_final.sh [extra args])
cd "$(dirname "$0")"
"C:/Users/homie/Tools/Blender/blender-4.5.16-windows-x64/blender.exe" -b --factory-startup -P post_v14.py -- \
  --car_march 1 --leaf_pt 0.061 --leaf_side 0.003 --rneck_nd 0.25 --ha_sh 0.008 --car_cap 0.009 \
  --col_iters 8 --lift_csmooth 16 --p2 1 --export 1 "$@"
