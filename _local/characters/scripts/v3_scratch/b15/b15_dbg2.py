src=open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/b15/b15_measure.py").read().split("\n")
exec("\n".join(src[:48]))
o=objs["body"]["MESH"]
gi={g.index:g.name for g in o.vertex_groups}
want=["upperarm_l","lowerarm_l","hand_l","middle_03_l","calf_l","thigh_l","foot_l","lowerarm_twist_01_l","upperarm_twist_02_l"]
acc={w:[] for w in want}
for v in o.data.vertices:
    if not v.groups: continue
    g=max(v.groups,key=lambda g:g.weight)
    n=gi[g.group]
    if n in acc and g.weight>0.5: acc[n].append(BV[v.index])
for n in want:
    P=np.array(acc[n]); b=arm.data.bones.get(n)
    if len(P)==0: print("DBG",n,"none"); continue
    print("DBG",n,len(P),"cent",P.mean(0).round(3),"min",P.min(0).round(3),"max",P.max(0).round(3),"bone",np.array(arm.matrix_world@b.head_local).round(3),np.array(arm.matrix_world@b.tail_local).round(3))
print("DBG mods",[ (m.type, m.object.name if getattr(m,'object',None) else None) for m in o.modifiers])
pb=arm.pose.bones["lowerarm_l"]; print("DBG pose matrix lowerarm",np.array(arm.matrix_world@pb.head).round(3))
