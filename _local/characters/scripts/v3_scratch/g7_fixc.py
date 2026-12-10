import unreal
OUTF=r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/g7_fixc.txt'
PAIRS=[('/Game/_Local/Garments/Maria_Blouse_skinned_4b','/Game/_Local/Garments/Maria_Blouse_skinned_7b'),
       ('/Game/_Local/Garments/Maria_Trousers_skinned','/Game/_Local/Garments/Maria_Trousers_skinned_7b')]
def log(s):
    open(OUTF,'a').write(s+'\n')
open(OUTF,'w').write('start\n')
def one(SRC,DST):
    EAL=unreal.EditorAssetLibrary
    if EAL.does_asset_exist(DST):
        log('%s exists, skip' % DST); return
    src=EAL.load_asset(SRC)
    probe=unreal.SkeletonModifier(); probe.set_skeletal_mesh(src)
    pn=[str(n) for n in probe.get_all_bone_names()]
    rs=probe.get_bone_transform(pn[0],False).scale3d
    log('%s bones %d root %s scale %s' % (SRC,len(pn),pn[0],rs))
    if abs(rs.x-100)>1:
        log('root scale not 100, skip'); return
    m=EAL.duplicate_asset(SRC,DST); log('dup %s' % m)
    sk=unreal.SkeletonModifier(); sk.set_skeletal_mesh(m)
    names=[str(n) for n in sk.get_all_bone_names()]
    orig=[(n,sk.get_bone_transform(n,False)) for n in names]
    bad=0
    for n,t in orig:
        s=t.scale3d
        k=1.0 if n==names[0] else 100.0
        if n!=names[0] and max(abs(s.x-1),abs(s.y-1),abs(s.z-1))>1e-3: bad+=1
        nt=unreal.Transform(t.translation*k, t.rotation.rotator(), unreal.Vector(1,1,1)); nt.rotation=t.rotation
        sk.set_bone_transform(n, nt, True)
    log('nonunit child scales %d' % bad)
    for n in ('pelvis','upperarm_l','hand_l','foot_l'):
        if n in names: log('after %s %s' % (n, sk.get_bone_transform(n,True).translation))
    log('commit %s' % sk.commit_skeleton_to_skeletal_mesh())
    log('save %s' % EAL.save_asset(DST, only_if_is_dirty=False))
def work():
    for a,b in PAIRS:
        try: one(a,b)
        except Exception:
            import traceback; log(traceback.format_exc())
    log('done')
holder={}
def tick(dt):
    unreal.unregister_slate_post_tick_callback(holder['h'])
    work()
holder['h']=unreal.register_slate_post_tick_callback(tick)
log('queued')
