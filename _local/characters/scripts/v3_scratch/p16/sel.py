# P16: print the key measures from p16_measures.json (and P15 / A15 for compare)
import json, sys
K = ['stature', 'CVA', 'kyphosis_surface', 'occiput_wall', 'upperback_rear_x', 'buttock_rear_x', 'back_tangent_c7', 'back_tangent_t12']
B = ['trunk_lean_fwd', 'protraction_l', 'protraction_r', 'abduct_front_l', 'abduct_front_r', 'knee_flex_l', 'knee_flex_r', 'elbow_flex_l', 'elbow_flex_r']
for p in sys.argv[1:]:
    d = json.load(open(p))
    for f in (0, 150, 240):
        s = d.get('side_a_f%d' % f); b = d.get('bones_f%d' % f); fr = d.get('front_a_f%d' % f)
        if not s: continue
        o = {k: s[k] for k in K}; o['butt_behind_ub'] = round(s['upperback_rear_x'] - s['buttock_rear_x'], 2)
        o.update({k: b[k] for k in B})
        print(p.split('/')[-1], f, o)
        print('   front', {k: v for k, v in fr.items() if not isinstance(v, (list, dict))})
