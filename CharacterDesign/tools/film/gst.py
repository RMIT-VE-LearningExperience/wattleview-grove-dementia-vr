import unreal
for i in range(1,5):
    for k in('Tomato_','TomatoP_'):
        a=unreal.load_asset('/Game/Stage1/Garden/SM_%s%d'%(k,i)); b=a.get_bounding_box() if a else None; print(k,i,b and [round(x*100) for x in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)])
