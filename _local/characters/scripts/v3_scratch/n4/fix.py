# N4 seam fix proof: build a LOCAL body skeletal mesh from the actor's transient Body mesh with
#  (1) border vertex weights = the paired Face vertex weights (by bone name)
#  (2) optional: bone ref transforms copied from the Face-consistent body mesh (G_BONESRC actor Body, same 342-bone list)
# Globals: G_ACTOR, G_PAIRS (json), G_DST (asset path), G_BONESRC (actor label or None)
import unreal, json, traceback
O=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/'
L=[]
BW=unreal.GeometryScript_BoneWeights
def act(l): return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==l][0]
def comps(a): return {c.get_name():c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
def dmof(m):
    dm=unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    return dm
def first(r,typ):
    r=r if isinstance(r,(list,tuple)) else [r]
    return [x for x in r if isinstance(x,typ)][0]
try:
    a=act(G_ACTOR); cs=comps(a)
    bm=cs['Body'].get_skinned_asset(); fm=cs['Face'].get_skinned_asset()
    if globals().get('G_BODYOBJ'): bm=unreal.find_object(None, G_BODYOBJ)
    L.append('body src %s'%bm.get_path_name())
    dB=dmof(bm); dF=dmof(fm)
    binfo=first(BW.get_all_bones_info(dB),(list,unreal.Array)); finfo=first(BW.get_all_bones_info(dF),(list,unreal.Array))
    bidx={str(b.name):i for i,b in enumerate(binfo)}; fnames=[str(b.name) for b in finfo]
    prof=unreal.GeometryScriptBoneWeightProfile()
    PR=json.load(open(G_PAIRS)); n=0; miss=set()
    for fv,bv in zip(PR['face'],PR['body']):
        r=BW.get_vertex_bone_weights(dF,fv,prof); ws=first(r,(list,unreal.Array))
        out=[]
        for w in ws:
            if w.weight<=0: continue
            nm=fnames[w.bone_index]
            if nm not in bidx: miss.add(nm); continue
            bw=unreal.GeometryScriptBoneWeight(); bw.bone_index=bidx[nm]; bw.weight=w.weight; out.append(bw)
        BW.set_vertex_bone_weights(dB,bv,out,prof); n+=1
    L.append('weights set on %d body verts, face bones missing on body: %s'%(n,sorted(miss)))
    if G_BONESRC:
        src=comps(act(G_BONESRC))['Body'].get_skinned_asset(); dS=dmof(src)
        sinfo=first(BW.get_all_bones_info(dS),(list,unreal.Array))
        same=[str(x.name) for x in sinfo]==[str(x.name) for x in binfo]
        L.append('bone list same as %s: %s'%(G_BONESRC,same))
        if same:
            BW.copy_bones_from_mesh(dS,dB)
            L.append('bones copied from %s'%src.get_path_name())
    opt=unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions()
    opt.use_mesh_bone_proportions=True; opt.use_original_vertex_order=True
    opt.enable_recompute_normals=False; opt.enable_recompute_tangents=False
    mats=unreal.GeometryScript_AssetUtils.get_material_list_from_skeletal_mesh(bm)
    L.append('mat list %s'%str(mats)[:300])
    try:
        ml,sn=list(mats[0]),list(mats[1])
        opt.materials={unreal.Name(str(n)):m for n,m in zip(sn,ml)}
        L.append('materials %s'%[(str(n),m.get_name() if m else None) for n,m in zip(sn,ml)])
    except Exception as e: L.append('materials not set: %s'%e)
    d=G_DST.rsplit('/',1)
    r=unreal.GeometryScript_NewAssetUtils.create_new_skeletal_mesh_asset_from_mesh(dB, bm.skeleton, G_DST, opt)
    L.append('create -> %s'%str(r)[:400])
except Exception:
    L.append(traceback.format_exc())
open(O+'fix_log.txt','a').write('\n'.join(L)+'\n')
print('\n'.join(L)[-2500:])
