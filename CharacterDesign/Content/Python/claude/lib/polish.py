"""polish.py: takes the red rims and the uneven skin off a face. Free, all inside MetaHuman Creator.
clean(path, vasc, lash=(melanin, redness), rim=(r,g,b), found=(R,G,B 0-255 sRGB), fint, conc, lashtype)"""
import unreal, round1
def lin(c): c=c/255.0; return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def clean(path, vasc=.12, lash=(.95,0.0), rim=None, found=None, fint=.35, conc=.8, frough=.65, lips=None, lipop=.5):
    ch=round1.editable(unreal.load_asset(path)); S=round1.ss()
    e=ch.eyes_settings
    for side in ('eye_left','eye_right'):
        y=getattr(e,side); s=y.sclera; s.vascularity_intensity=vasc; s.vascularity_coverage=min(.19,vasc)
        if rim: s.transmission_color=unreal.LinearColor(rim[0],rim[1],rim[2],1); 
        y.sclera=s; setattr(e,side,y)
    S.commit_eyes_settings(ch,e)
    h=ch.get_editor_property('head_model_settings'); l=h.eyelashes; l.melanin=lash[0]; l.redness=lash[1]; l.salt_and_pepper=0.0; h.eyelashes=l; S.commit_head_model_settings(ch,h)
    m=ch.get_editor_property('makeup_settings'); f=m.foundation; f.apply_foundation=bool(found)
    if found: f.color=unreal.LinearColor(lin(found[0]),lin(found[1]),lin(found[2]),1); f.intensity=fint; f.concealer=conc; f.roughness=frough
    if lips:
        l=m.lips; l.type=unreal.MetaHumanCharacterLipsMakeupType.NATURAL; l.color=unreal.LinearColor(lin(lips[0]),lin(lips[1]),lin(lips[2]),1); l.opacity=lipop; l.roughness=.5; m.lips=l
    m.foundation=f; S.commit_makeup_settings(ch,m)
