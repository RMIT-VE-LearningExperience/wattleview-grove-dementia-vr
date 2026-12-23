"""New face from a fit target. make() duplicates a built-in face, so originals stay unchanged; look() sets skin, eyes, hair."""
import unreal, studio, vfit, make_identity as mi, round1
SRC='/Game/MetaHumans/Src/'
def make(name,base,target):
    p=SRC+name
    if not unreal.EditorAssetLibrary.does_asset_exist(p): mi.create_from_preset(name,base)
    studio.place(p,name,yaw=0.0)
    dz=round1.fit_target(p,name,target)
    unreal.EditorAssetLibrary.save_asset(p,only_if_is_dirty=False); return dz
def check(name,target):
    a,t=vfit.read(name),vfit.load(target); return vfit.distance(a,t)
def look(name,skin=None,iris=None,grooms=None,colour=None,accents=None,polish=None):
    p=SRC+name; ch=round1.editable(unreal.load_asset(p))
    if skin: mi.apply_skin(ch,skin)
    mi.apply_makeup(ch)
    if accents: round1.accents(p,**accents)
    if iris: round1.iris(p,**iris)
    if polish:
        import polish as _pl; _pl.clean(p,**polish)
    if grooms: round1.grooms(p,grooms,colour)
    unreal.EditorAssetLibrary.save_asset(p,only_if_is_dirty=False)
