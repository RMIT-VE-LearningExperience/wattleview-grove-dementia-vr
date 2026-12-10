import unreal, json, traceback
H=r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/"
out=[]
try:
    ar=unreal.AssetRegistryHelpers.get_asset_registry()
    flt=unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine','AnimSequence')], recursive_classes=True)
    assets=ar.get_assets(flt)
    for a in assets:
        d={'path':str(a.package_name),'name':str(a.asset_name)}
        for t in ('Skeleton','SequenceLength','NumberOfSampledFrames','NumberOfSampledKeys','TargetFrameRate','RetargetSource'):
            try:
                v=a.get_tag_value(t)
                if v: d[t]=str(v)
            except Exception: pass
        out.append(d)
    json.dump(out,open(H+'d_assets.json','w'),indent=0)
    s='ok %d'%len(out)
except Exception:
    s=traceback.format_exc()
open(H+'log.txt','a').write('d_list '+s+'\n')
