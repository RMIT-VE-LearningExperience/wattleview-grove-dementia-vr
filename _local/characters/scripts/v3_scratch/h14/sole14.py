# C14 sole measure (2026-11-24). Lowest posed skin point of the R3N Body feet in world z.
# Method: rest verts of the Body skinned asset (GeometryScript copy_mesh_from_skeletal_mesh) + their bone weights,
# linear blend skinning with the posed WORLD bone transforms of the Body component (follower of AnimDriver)
# against the rest (ref) component-space bone transforms. Only verts within 4 cm of the rest minimum z.
# G_SOLE_STEP='prep' -> builds G_SOLE (verts, weights, ref transforms) once.
# G_SOLE_STEP='meas' -> prints the lowest world z for the current pose (set the frame in an EARLIER call).
import unreal, sys, builtins
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
B = {c.get_name(): c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent)}['Body']
STEP = globals().get('G_SOLE_STEP', 'meas')
if STEP == 'prep':
    BW = unreal.GeometryScript_BoneWeights
    m = B.get_skinned_asset(); dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    vr = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    vl = [x for x in vr if isinstance(x, unreal.GeometryScriptVectorList)][0]
    P = list(unreal.GeometryScript_List.convert_vector_list_to_array(vl))
    zmin = min(p.z for p in P)
    bi = BW.get_all_bones_info(dm); bi = [x for x in (bi if isinstance(bi, (list, tuple)) else [bi]) if isinstance(x, (list, unreal.Array))][0]
    names = [str(b.name) for b in bi]; ref = [b.world_transform for b in bi]
    sel = []
    for vid, p in enumerate(P):
        if p.z > zmin + 4.0: continue
        r = BW.get_vertex_bone_weights(dm, vid)
        ws = [x for x in (r if isinstance(r, (list, tuple)) else [r]) if isinstance(x, (list, unreal.Array))]
        ws = ws[0] if ws else []
        sel.append((p, [(int(w.bone_index), float(w.weight)) for w in ws if w.weight > 0]))
    builtins.G_SOLE = dict(sel=sel, names=names, ref=ref, zmin=zmin, asset=m.get_path_name())
    used = sorted(set(names[i] for _, ws in sel for i, _ in ws))
    print('prep', m.get_path_name(), 'nv', len(P), 'rest zmin', round(zmin, 3), 'sel', len(sel), 'bones', used[:20],
          'noweights', sum(1 for _, ws in sel if not ws))
else:
    G = builtins.G_SOLE
    cache = {}
    best = None
    for p, ws in G['sel']:
        tot = sum(w for _, w in ws)
        if tot <= 0: continue
        x = y = z = 0.0
        for i, w in ws:
            if i not in cache:
                cache[i] = (G['ref'][i], B.get_socket_transform(G['names'][i], unreal.RelativeTransformSpace.RTS_WORLD))
            tr, tw = cache[i]
            q = tw.transform_location(tr.inverse_transform_location(p))
            x += w * q.x; y += w * q.y; z += w * q.z
        x /= tot; y /= tot; z /= tot
        if best is None or z < best[2]: best = (x, y, z)
    lz = {s: round(min(v for v in [0]) if False else 0, 0) for s in ()}
    print('lowest world', [round(c, 3) for c in best], 'ball_l', round(B.get_socket_location('ball_l').z, 3),
          'ball_r', round(B.get_socket_location('ball_r').z, 3))
