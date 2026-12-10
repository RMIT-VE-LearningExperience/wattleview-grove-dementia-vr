import json,sys; d=json.load(open(sys.argv[1])); r=d['rest']
print('neckmove',d['neck_move_cm']); print('edge', d['card_edge_top_cm']); print('RO', d['roll_offset_cm']); print('stand', d['collar_stand_cm'])
for k in ('fold_to_neck_cm','leaf_fall_cm','leaf_width_cm','stand_gap_min_cm','stand_poke_cols'): print(k, r[k])
print('ovl', {o['az']:o.get('leaf_past_edge_cm') for o in r['overlap']})
