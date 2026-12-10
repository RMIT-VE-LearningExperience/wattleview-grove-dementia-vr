# P16 (copy of P15 meas_v3m.py): a15_meas functions on clips/p16_pose (config a only) -> p16_pose/p16_measures.json
import os, json, numpy as np
H = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/a15/a15_meas.py'
src = open(H).read().split("if __name__ == '__main__':")[0]
exec(src)
D = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/p16_pose'
def rnd(x):
    if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rnd(v) for v in x]
    if isinstance(x, (float, np.floating)): return round(float(x), 2)
    return x
out = {}
import sys
FR = [int(x) for x in sys.argv[1:]] or [0, 150, 240]
for f in FR:
    o, b, fc = bones(f); out['bones_f%d' % f] = o
    out['side_a_f%d' % f] = side(f, 'a'); out['front_a_f%d' % f] = front(f, 'a')
out = rnd(out)
json.dump(out, open(os.path.join(D, 'p16_measures.json'), 'w'), indent=1)
for k, v in out.items():
    print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != 'head_axes'}))
