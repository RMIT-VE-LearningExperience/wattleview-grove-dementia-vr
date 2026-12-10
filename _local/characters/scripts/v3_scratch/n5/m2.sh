# usage: bash m2.sh <tag>  -> short line per view
for v in shoulder chest; do python measure.py t/N5_$1_$v.png $v | python -c "import json,sys;r=json.load(sys.stdin);print('$1',r['view'],'dE00',r['dE2000'],'dE76',r['dE76'],'detB',r['B']['detail'],'detF',r['F']['detail'],'ratio',r['detail_ratio_B_over_F'],'B',r['B']['srgb'],'F',r['F']['srgb'])"; done
