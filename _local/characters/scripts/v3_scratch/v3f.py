import sys, unreal
exec(open(r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/hands.py").read().split("\ntry:\n    local = plan")[0])
OUT2 = r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/v3f.txt"
V3D = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3d"
DSTF = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3f"
L2 = []
def bakef(local, tfix, ref):
    ea = unreal.EditorAssetLibrary
    if ea.does_asset_exist(DSTF):
        raise RuntimeError("dst exists")
    s0 = unreal.load_asset(V3D)
    ea.duplicate_asset(V3D, DSTF)
    s = unreal.load_asset(DSTF)
    names = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s0)]
    n_out = 390
    data = {b: ([], [], []) for b in names}
    for f in range(n_out + 1):
        sec = f / 30.0
        poses = unreal.AnimationLibrary.get_bone_poses_for_time(s0, names, sec, False)
        hk = pb.head_at(sec)
        for b, tr in zip(names, poses):
            q = tr.rotation
            if b in local:
                q = q * local[b]
            if b in hk:
                o = pb.local_offset(b, hk[b], ref)
                if o is not None:
                    q = q * o
            t = tr.translation
            if b in tfix:
                t = t - tfix[b]
            d = data[b]; d[0].append(t); d[1].append(q); d[2].append(tr.scale3d)
    ctl = s.controller
    ctl.open_bracket(unreal.Text("v3f head+hands"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(n_out), True)
    for b in names:
        ctl.set_bone_track_keys(b, data[b][0], data[b][1], data[b][2], True)
    ctl.close_bracket(True)
    ea.save_asset(DSTF, only_if_is_dirty=False)
    return DSTF
try:
    pb.SRC = V3D
    tfix = pb.trans_delta("/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3e", 0.0)
    big = {k: (round(v.x, 2), round(v.y, 2), round(v.z, 2)) for k, v in tfix.items() if v.length() > 0.5}
    L2.append("tfix >0.5cm: %s" % big)
    tfix9 = pb.trans_delta("/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3e", 9.0)
    L2.append("pelvis tfix t0 %s t9 %s" % (tfix.get("pelvis"), tfix9.get("pelvis")))
    local = plan(v3.drv())
    L2 += out
    ref = pb.REF_V3E
    pb.STATUS["v3f"] = "queued"
    hold = {}
    def tick2(dt):
        unreal.unregister_slate_post_tick_callback(hold["h"])
        try:
            pb.STATUS["v3f"] = "ok " + bakef(local, tfix, ref)
        except Exception:
            import traceback; pb.STATUS["v3f"] = "error " + traceback.format_exc()
    hold["h"] = unreal.register_slate_post_tick_callback(tick2)
    L2.append("queued")
except Exception:
    import traceback; L2.append(traceback.format_exc())
open(OUT2, "w").write("\n".join(L2))
