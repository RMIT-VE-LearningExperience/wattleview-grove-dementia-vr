"""Astra's Maria into Unreal (2026-12-22). dup() copies MariaElder_R3F (original unchanged), fit() moves the face to a cached target."""
import unreal, studio, vfit, round1
SRC='/Game/MetaHumans/Src/'
def dup(name,base='MariaElder_R3F'):
    p=SRC+name
    if not unreal.EditorAssetLibrary.does_asset_exist(p):
        assert unreal.EditorAssetLibrary.duplicate_asset(SRC+base,p)
        unreal.EditorAssetLibrary.save_asset(p,only_if_is_dirty=False)
    return p
def fit(name,target):
    p=dup(name); studio.place(p,name,yaw=0.0)
    dz=round1.fit_target(p,name,target); unreal.EditorAssetLibrary.save_asset(p,only_if_is_dirty=False); return dz
def check(name,target):
    a,t=vfit.read(name),vfit.load(target); return {b:vfit.distance(a,t,b) for b in ('head','teeth','left_eye')}
