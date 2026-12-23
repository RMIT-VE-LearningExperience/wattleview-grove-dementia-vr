"""Soft portrait light for the comparison with the portraits (2026-12-22): grey wall, large soft key, more fill. studio.relight() brings the old light back."""
import unreal, studio
def soft(key=30.0, fill=22.0, rim=5.0, sky=1.6, wall=60.0):
    studio.relight(sky=sky)
    head=unreal.Vector(0,0,150)
    for l,loc,i,r in (('Studio_Key',(320,-150,250),key,140.0),('Studio_Fill',(330,190,150),fill,160.0),('Studio_Rim',(-200,120,300),rim,60.0)):
        a=studio.find_actor(l); a.set_actor_location(unreal.Vector(*loc),False,False)
        a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*loc),head),False)
        c=a.light_component; c.set_intensity(i*2.6); c.set_editor_property('source_radius',r); c.set_editor_property('soft_source_radius',r)
    w=studio.find_actor('Studio_Wall')
    if w: unreal.EditorLevelLibrary.destroy_actor(w)
    w=studio._spawn(unreal.SpotLight,(-60,0,330),label='Studio_Wall'); w.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(-60,0,330),unreal.Vector(-300,0,170)),False)
    c=w.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); c.set_intensity(wall*2.6)
    c.set_outer_cone_angle(75.0); c.set_inner_cone_angle(20.0); c.set_editor_property('source_radius',80.0); c.set_editor_property('attenuation_radius',1500.0)
