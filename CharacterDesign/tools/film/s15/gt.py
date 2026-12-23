import unreal
G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
for m in('Enzo_R2','Enzo_P','Enzo_R1'):
    q=unreal.load_asset('/Game/MetaHumans/Src/'+m).internal_collection
    for x in('Eyebrows/WI_Eyebrows_M_Full','Hair/WI_Hair_S_SweptUp'): print(m,x,q.try_add_item_from_wardrobe_item(x.split('/')[0],unreal.load_asset(G+x)) is not None)
