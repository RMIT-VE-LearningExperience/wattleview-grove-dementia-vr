# v11 finish, part 2 (copy of v10 part 2; v11 names, back-neck and collar-front crops) (run by finish_v10.py via exec, shares its globals):
# UVs, join, skin, checks, numbers, renders, contact sheet, export.

# ----------------------------------------------------------------------------- UVs (flat per panel, 1 UV unit = 100 cm)
UV_CM = 100.0


def uv_cyl(ob, part_of, axis_of, u_off):
    """Per vertex part id; per part a cylinder (centre, axis, reference dir); u = angle * part radius,
    v = along the axis (grain). A face whose angle wraps gets the seam. Parts sit side by side in u."""
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices])
    part = np.array([part_of(Vector(p)) for p in P])
    th = np.zeros(len(P)); vv = np.zeros(len(P)); rr = np.zeros(len(P))
    for i, p in enumerate(P):
        c, a, ref, t = axis_of(int(part[i]), Vector(p))
        d = Vector(p) - c; d -= a * d.dot(a)
        ref = (ref - a * ref.dot(a)).normalized()
        b = a.cross(ref)
        th[i] = math.atan2(d.dot(b), d.dot(ref)); vv[i] = t; rr[i] = d.length
    R = {k: float(np.median(rr[part == k])) for k in set(part.tolist())}
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        vs = list(poly.vertices)
        k = int(np.bincount(part[vs]).argmax())
        t = th[vs].copy()
        if t.max() - t.min() > math.pi:
            t[t < 0] += 2 * math.pi
        for li, ti, vi in zip(poly.loop_indices, t, vs):
            uvl.data[li].uv = (u_off[k] + (ti + math.pi) * R[k], vv[vi])
    return {int(k): round(R[k] * 100, 1) for k in R}


shv = {s: V.arm_chain(L, s) for s in "lr"}


def arm_part(p):
    for s, sg in (("l", 1), ("r", -1)):
        sh, el, w, mid = shv[s]
        if sg * p.x > abs(sh.x) - 0.01 and (p - sh).dot((el - sh).normalized()) > 0.02:
            return 1 if s == "l" else 2
    return 0


def axis_top(k, p):
    if k == 0:
        return Vector((0, F.neck["ring_c"].y, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), p.z   # seam at the back
    s = "l" if k == 1 else "r"
    sh, el, w, mid = shv[s]
    ua = (el - sh).normalized()
    if (p - el).dot(ua) < 0:
        base, u, t0 = sh, ua, 0.0
    else:
        base, u, t0 = el, (w - el).normalized(), (el - sh).length
    return base, u, Vector((0, 0, 1)), -(t0 + (p - base).dot(u))         # seam under the arm


def leg_part(p):
    return 0 if p.z > L["crotch_z"] - 0.01 else (1 if p.x > 0 else 2)


def axis_leg(k, p):
    if k == 0:
        return Vector((0, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), p.z
    s = "l" if k == 1 else "r"
    hp, an = L["hip_" + s], L["an_" + s]
    return an, (hp - an).normalized(), Vector((0, -1, 0)), p.z           # seam at the back of the leg


NUM["uv"] = {"cm_per_uv_unit": UV_CM, "note": "u = arc length round the panel axis, v = along the grain (up / arm axis)"}
NUM["uv"]["cardigan_radius_cm"] = uv_cyl(car, arm_part, axis_top, {0: 0.0, 1: 2.4, 2: 3.0})
NUM["uv"]["blouse_radius_cm"] = uv_cyl(bl, arm_part, axis_top, {0: 0.0, 1: 2.4, 2: 3.0})
NUM["uv"]["trousers_radius_cm"] = uv_cyl(GAR["trousers"], leg_part, axis_leg, {0: 0.0, 1: 2.4, 2: 3.4})
for i, b in enumerate(BANDS):                                    # bands: own UV (1 unit = 1 m), shifted in u
    for d in b.data.uv_layers["UVMap"].data:
        d.uv = (d.uv[0] + 4.0 + i * 1.6, d.uv[1])
cuv = col.data.uv_layers.new(name="UVMap")
for poly in col.data.polygons:                                   # collar: u = arc round the neck, v = height
    for li in poly.loop_indices:
        c_ = col.data.vertices[col.data.loops[li].vertex_index].co
        cuv.data[li].uv = (4.0 + 0.07 * (math.atan2(c_.x, -(c_.y - ctr.y)) + math.pi), 2.0 + c_.z)
for d in WB.data.uv_layers["UVMap"].data:
    d.uv = (d.uv[0] + 4.0, d.uv[1] + 3.0)
btn.data.uv_layers.new(name="UVMap")


# ----------------------------------------------------------------------------- join details into their garment
def join(target, others):
    bpy.ops.object.select_all(action='DESELECT')
    for o in others:
        o.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    return target


_ct = surface_tree(car)                           # r3: collar leaf lies ON the cardigan (no pink specks through it)
_ncol = 0
for v in col.data.vertices:
    loc, nn, fi, d = _ct.find_nearest(v.co, 0.015)
    if loc is None:
        continue
    dv = v.co - loc
    if dv.length > 1e-5 and abs(dv.normalized().dot(nn)) < 0.7:
        continue
    s = dv.dot(nn)
    if s < 0.003:                                # v11: the collar is lifted radially in part 1; only a safety net here
        v.co = v.co + nn * (0.003 - s); _ncol += 1
col.data.update()
NUM["rest_moves"]["collar_out_over_cardigan"] = _ncol
log("collar out over cardigan: %d" % _ncol)
_NBODY = len(car.data.vertices)                 # r4: knit body verts come first after the join
join(car, BANDS + [btn])
join(bl, [col])
join(tr_ob, [WB])
FINAL = {"Trousers": GAR["trousers"], "Blouse": bl, "Cardigan": car}
for k in ("Trousers", "Blouse", "Cardigan"):                     # final rest clean: nothing inside the body
    n = resolve_rest(FINAL[k], colT, 0.0012, 2)
    log("final rest resolve %s: %d" % (k, n))


def hide_behind(ob, outer, region, gap=0.004, reach=0.03):
    """v10 r2: an inner-garment vert that a radial ray shows in front of the outer garment moves behind the
    deepest outer hit (within `reach`) by `gap`. Works on the joined outer garment (bands and all)."""
    ot = surface_tree(outer)
    me = ob.data
    n = 0
    for v in me.vertices:
        p = v.co
        if not region(p):
            continue
        r = Vector((p.x, p.y - ctr.y, 0))
        if r.length < 1e-4:
            continue
        r.normalize()
        if ot.ray_cast(p + r * 1e-4, r, 0.06)[0] is not None:
            continue                                            # outer cloth in front: hidden
        q = p + r * 1e-4; deep = None
        for _ in range(6):
            h = ot.ray_cast(q, -r, reach)
            if h[0] is None:
                break
            deep = h[0]; q = h[0] - r * 1e-4
        if deep is None:
            continue
        t = deep - r * gap
        bl_, bn, _, _ = colT.find_nearest(t, 0.03)
        if bl_ is not None and (t - bl_).dot(bn) < 0.0008:
            t = bl_ + bn * 0.0008
        v.co = t; n += 1
    me.update()
    log("hide_behind %s behind %s: %d" % (ob.name, outer.name, n))
    return n


_cbm = bmesh.new(); _cbm.from_mesh(car.data)
_cbp = [v.co.copy() for v in _cbm.verts if v.is_boundary]; _cbm.free()
_kd2 = KDTree(len(_cbp))
for _i, _p in enumerate(_cbp):
    _kd2.insert(_p, _i)
_kd2.balance()
_zlim = max(p.z for p in bloop) - 0.06
_carz = min(v.co.z for v in car.data.vertices)
_CO0 = np.array([v.co[:] for v in car.data.vertices])
_tt = surface_tree(tr_ob)                     # cardigan rib hem out over the trousers (the face at z 86.8 poked 1 mm)
_nc = 0
for _ in range(2):
    for v in car.data.vertices:
        if v.index >= _NBODY or not (v.co.z < D["tr_waist_z"] - 0.01):
            continue
        loc, nn, fi, d = _tt.find_nearest(v.co, 0.02)
        if loc is None:
            continue
        dv = v.co - loc
        if dv.length > 1e-5 and abs(dv.normalized().dot(nn)) < 0.5:
            continue
        s = dv.dot(nn)
        if s < 0.0035:
            v.co = v.co + nn * (0.0035 - s); _nc += 1
    car.data.update()
NUM["rest_moves"]["cardigan_out_over_trousers"] = _nc
_bt = surface_tree(bl)                        # same over the blouse, below the collar (the armpit / back specks)
_zl2 = max(p.z for p in bloop) - 0.07
_nb = 0
for _ in range(2):
    for v in car.data.vertices:
        if v.index >= _NBODY or not (D["tr_waist_z"] - 0.01 <= v.co.z < _zl2):
            continue
        loc, nn, fi, d = _bt.find_nearest(v.co, 0.015)
        if loc is None:
            continue
        dv = v.co - loc
        if dv.length > 1e-5 and abs(dv.normalized().dot(nn)) < 0.5:
            continue
        s = dv.dot(nn)
        if -0.01 < s < 0.003:
            v.co = v.co + nn * (0.003 - s); _nb += 1
    car.data.update()
NUM["rest_moves"]["cardigan_out_over_blouse"] = _nb
log("cardigan out over blouse: %d" % _nb)
# r4: the rib bands and buttons follow the knit body they sit on (else the body pokes through the rib: dashes)
_kdb = KDTree(_NBODY)
for _i in range(_NBODY):
    _kdb.insert(Vector(_CO0[_i]), _i)
_kdb.balance()
_nf = 0
for v in car.data.vertices:
    if v.index < _NBODY:
        continue
    _p, _j, _d = _kdb.find(Vector(_CO0[v.index]))
    if _j is None or _d > 0.012:
        continue
    dd = car.data.vertices[_j].co - Vector(_CO0[_j])
    if dd.length > 1e-6:
        v.co = Vector(_CO0[v.index]) + dd; _nf += 1
car.data.update()
log("bands follow the knit body: %d" % _nf)
log("cardigan out over trousers: %d" % _nc)
for _it in range(2):
    NUM["rest_moves"]["hide_trousers_%d" % _it] = hide_behind(
        tr_ob, car, lambda c: c.z > _carz + 0.012 and _kd2.find(c)[2] > 0.012, 0.004)
    NUM["rest_moves"]["hide_blouse_%d" % _it] = hide_behind(
        bl, car, lambda c: c.z < _zlim and _kd2.find(c)[2] > 0.025 and not near_wr(c, 0.14), 0.003)
# ----------------------------------------------------------------------------- skin: body weights -> garments
idx = np.arange(len(F.P))
pits = [Vector((L["sh_l"].x, L["sh_l"].y, L["armpit_z"])), Vector((L["sh_r"].x, L["sh_r"].y, L["armpit_z"])),
        Vector((0, 0, L["crotch_z"]))]
for k, ob in FINAL.items():
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices])
    W = Wt.transfer(F.P, F.tris, idx, P)
    E = np.array([tuple(e.vertices) for e in me.edges])
    adj = S.adjacency(len(P), E)
    for _ in range(3):
        W = 0.5 * W + 0.5 * S.nbr_mean(W, adj)
    near = np.zeros(len(P), bool)
    for q in pits:
        near |= np.linalg.norm(P - np.array(q[:]), axis=1) < 0.09
    for _ in range(12):                                          # extra smooth at the armpit and the crotch
        Wn = S.nbr_mean(W, adj); W[near] = 0.5 * W[near] + 0.5 * Wn[near]
    W[W < 0.01] = 0
    if W.shape[1] > 4:
        ix = np.argpartition(-W, 4, axis=1)[:, 4:]
        np.put_along_axis(W, ix, 0, axis=1)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    Wt.apply(ob, W)
    ob.parent = arm; ob.matrix_parent_inverse = arm.matrix_world.inverted()
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    ob.modifiers.new("Armature", 'ARMATURE').object = arm

# ----------------------------------------------------------------------------- checks
C.reset_pose(arm)
NUM["rest_inside_collision_body"] = {k: inside_count(o)[0] for k, o in FINAL.items()}


def surf_tree_world(ob):
    co, tr = C.world_mesh(ob)
    return C.bvh_np(co, tr), co


def through(outer, inner, band=0.015):
    tI, _ = surf_tree_world(inner)
    _, co = surf_tree_world(outer)
    n = 0
    for p in co:
        loc, nn, fi, d = tI.find_nearest(Vector(p), band)
        if loc is not None and (Vector(p) - loc).dot(nn) < -0.0005:
            n += 1
    return n


GG = {}
for a, b in (("Blouse", "Trousers"), ("Cardigan", "Blouse"), ("Cardigan", "Trousers")):
    GG["%s_through_%s" % (a, b)] = through(FINAL[a], FINAL[b])
NUM["garment_through_garment_rest"] = GG

D.setdefault("tr_hem_z", L["floor"] + 0.02)
P0 = F.P
vis = np.zeros(len(P0), bool)
for s in "lr":
    sh, el, w, mid = shv[s]
    u = (w - el).normalized()
    vis |= ((P0 - np.array(w[:])) @ np.array(u[:])) > 0.01                  # hand + wrist beyond the cuff
neck_top = max(p.z for p in bloop) + 0.013
vis |= (P0[:, 2] > neck_top) & (np.abs(P0[:, 0]) < 0.12)                  # neck above the collar
vis |= P0[:, 2] < D["tr_hem_z"]                                            # feet
vis_tris = F.tris[vis[F.tris].all(1)]
# v11: push the few cardigan cuff verts that sit inside the hand / wrist at rest out of the skin (1.5 mm)
C.reset_pose(arm)
_co, _ = C.world_mesh(fit)
_tV = C.bvh_np(_co, vis_tris)
_ob = FINAL["Cardigan"]
_g, _ = C.world_mesh(_ob)
_d = C.signed_dist(_tV, _g, 0.02)
_mi = _ob.matrix_world.inverted()
_np = 0
for _i in (np.where(_d < 0)[0] if A.get("hand_push", "1") == "1" else []):
    _loc, _nn, _fi, _dd = _tV.find_nearest(Vector(_g[_i]), 0.03)
    if _loc is not None:
        _w = _loc + _nn.normalized() * 0.0015
        if A.get("hand_push_radial", "1") == "1":
            # r16: move only across the arm axis (no spike down the hand)
            _s = "l" if _g[_i][0] > 0 else "r"
            _u = (shv[_s][2] - shv[_s][1]).normalized()
            _dl = _w - Vector(_g[_i]); _dl = _dl - _u * _dl.dot(_u)
            _w = Vector(_g[_i]) + _dl * 1.3
        _ob.data.vertices[int(_i)].co = _mi @ _w; _np += 1
_ob.data.update()
NUM["rest_moves"]["cardigan_out_of_hand"] = _np
log("cardigan verts pushed out of the hand: %d" % _np)
POSES = ("rest", "armsdown", "rforearm90", "narrow")
NUM["visible_skin_intrusions"] = {}
NUM["garment_through_garment_posed"] = {}
for pose in POSES:
    C.set_pose(arm, pose)
    co, _ = C.world_mesh(fit)
    tV = C.bvh_np(co, vis_tris)
    r = {}
    for k, ob in FINAL.items():
        gco, _ = C.world_mesh(ob)
        d = C.signed_dist(tV, gco, 0.02)
        r[k] = int(np.nansum(d < 0))
        if pose == "rest" and r[k]:
            log("intrusions %s rest: %s" % (k, [tuple(round(float(x) * 100, 1) for x in gco[i]) for i in np.where(d < 0)[0][:6]]))
    NUM["visible_skin_intrusions"][pose] = r
    NUM["garment_through_garment_posed"][pose] = {"Cardigan_through_Blouse": through(FINAL["Cardigan"], FINAL["Blouse"]),
                                                  "Blouse_through_Trousers": through(FINAL["Blouse"], FINAL["Trousers"])}
C.reset_pose(arm)


def girth(pts):
    if len(pts) < 4:
        return float("nan")
    return S.perimeter(S.hull2d(pts[:, :2])) * 100


def slice_pts(X, z, msk=None):
    k = np.abs(X[:, 2] - z) < 0.004
    if msk is not None:
        k &= msk
    return X[k]


kd = KDTree(len(F.P))
for i, p in enumerate(F.P):
    kd.insert(p, i)
kd.balance()


def torso_only(X):
    """garment verts whose nearest fit-body vert is not an arm vert (sleeves left out of the torso slices)"""
    return np.array([F.lab[kd.find(Vector(p))[1]] != ARM for p in X])


cw = wco(FINAL["Cardigan"]); tw = wco(FINAL["Trousers"]); bw = wco(FINAL["Blouse"])
c_t = torso_only(cw)
bodyT = F.lab != ARM
ease = {}
for nm, z, X, msk in (("bust", L["bust_z"], cw, c_t), ("waist", L["waist_z"], cw, c_t), ("hip", L["hip_z"], tw, None)):
    gb = girth(slice_pts(P0, z, bodyT))
    gg = girth(slice_pts(X, z, msk))
    ease[nm] = {"garment": "trousers" if nm == "hip" else "cardigan", "body_cm": round(gb, 1),
                "garment_cm": round(gg, 1), "ease_cm": round(gg - gb, 1)}
zt = L["crotch_z"] - 0.05
gb = girth(slice_pts(P0, zt, (F.lab == LEG) & (P0[:, 0] > 0)))
gg = girth(slice_pts(tw, zt, tw[:, 0] > 0))
ease["thigh"] = {"garment": "trousers", "z_cm": round(zt * 100, 1), "body_cm": round(gb, 1), "garment_cm": round(gg, 1),
                 "ease_cm": round(gg - gb, 1)}
for nm, zz in (("knee", L["kn_l"].z), ("hem", L["floor"] + 0.06)):
    ease["trouser_%s_girth_cm" % nm] = round(girth(slice_pts(tw, zz, tw[:, 0] > 0)), 1)
sh, el, w, mid = shv["l"]
ua = (el - sh).normalized(); cmid = sh + (el - sh) * 0.5


def ring_girth(X, c, a, side):
    t = (X - np.array(c[:])) @ np.array(a[:])
    k = (np.abs(t) < 0.004) & (np.sign(X[:, 0]) == side)
    Y = X[k] - np.array(c[:])
    if len(Y) < 4:
        return float("nan")
    e1 = Vector((0, 0, 1)) - a * a.z; e1.normalize(); e2 = a.cross(e1)
    Q = np.stack([Y @ np.array(e1[:]), Y @ np.array(e2[:])], 1)
    Q = Q[np.linalg.norm(Q, axis=1) < 0.075]
    return S.perimeter(S.hull2d(Q)) * 100 if len(Q) > 3 else float("nan")


armm = F.lab == ARM
gb = ring_girth(P0[armm], cmid, ua, 1); gg = ring_girth(cw[~c_t], cmid, ua, 1)
ease["upper_arm"] = {"garment": "cardigan", "body_cm": round(gb, 1), "garment_cm": round(gg, 1), "ease_cm": round(gg - gb, 1)}
NUM["ease"] = ease
NUM["trouser_hem_above_floor_cm"] = round((tw[:, 2].min() - L["floor"]) * 100, 2)
gaps = [ftree.find_nearest(p, 0.1)[3] for p in STAND]
gaps = [g for g in gaps if g is not None]
NUM["collar_gap_cm"] = {"min": round(min(gaps) * 100, 2), "max": round(max(gaps) * 100, 2),
                        "mean": round(float(np.mean(gaps)) * 100, 2), "note": "collar stand to the fit-body neck"}
NUM["mesh"] = {k: {"verts": len(o.data.vertices), "tris": C.tri_count(o)} for k, o in FINAL.items()}
NUM["tris_total"] = sum(v["tris"] for v in NUM["mesh"].values())
json.dump(NUM, open(os.path.join(OUT, "numbers%s.json" % SFX), "w"), indent=1, default=str)
log("numbers", json.dumps(NUM, default=str))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v11_final%s.blend" % SFX))

# ----------------------------------------------------------------------------- renders + contact sheet
if not A.get("norender"):
    C.setup_render("WORKBENCH", 800, 0.5)
    items = []
    for pose in POSES:
        C.set_pose(arm, pose)
        for v in ("front", "left", "back", "tq"):
            p = os.path.join(LOOK, "f_%s_%s.png" % (pose, v))
            C.shoot(p, v, (0, 0, 0.62), 1.45, 800, 0.5)
            items.append((p, "%s %s" % (pose, v)))
    C.set_pose(arm, "armsdown")
    wl = C.bone_head(arm, "hand_l", True)
    close = (("neck", -25, (0, F.neck["ring_c"].y, D["neck_z"] - 0.03), 0.30, 15),
             ("bust tq", -40, (0, 0, L["bust_z"]), 0.42, 0),
             ("armpit", 70, (L["sh_l"].x, 0, L["armpit_z"] - 0.02), 0.34, 0),
             ("cuff", 60, (wl.x, wl.y, wl.z + 0.02), 0.24, 0),
             ("hem+waist", -20, (0, 0, (D["hem_z"] + L["waist_z"]) / 2), 0.42, 0),
             ("trouser hem", -20, (0, 0, L["floor"] + 0.12), 0.40, 0),
             ("crotch front", 0, (0, 0, L["crotch_z"] + 0.03), 0.40, 0),
             ("back neck", 180, (0, F.neck["ring_c"].y, D["neck_z"] - 0.03), 0.30, 12),
             ("collar front", 0, (0, F.neck["ring_c"].y - 0.04, D["neck_z"] - 0.05), 0.26, 8),
             ("cardigan back", 180, (0, 0, (D["hem_z"] + L["acro_l"].z) / 2), 0.62, 5))
    for nm, az, cc, o, elv in close:
        p = os.path.join(LOOK, "c_%s.png" % nm.replace(" ", "_").replace("+", "_"))
        C.shoot(p, az, cc, o, 800, 0.5, elv)
        items.append((p, nm + " (armsdown)"))
    C.reset_pose(arm)
    import sheet
    sheet.make(os.path.join(OUT, "contact_sheet%s.png" % SFX), items, 8, 800, "Maria garments v11")

# ----------------------------------------------------------------------------- export (only on request)
if A.get("export"):
    os.makedirs(EXP, exist_ok=True)
    for k, o in FINAL.items():
        C.export_fbx(arm, [o], os.path.join(EXP, "MariaElder_%s_v11.fbx" % k))
    NUM["fbx_root_scales"] = {k: C.fbx_node_scales(os.path.join(EXP, "MariaElder_%s_v11.fbx" % k)) for k in FINAL}
    json.dump(NUM, open(os.path.join(OUT, "numbers%s.json" % SFX), "w"), indent=1, default=str)
log("finish done %.1fs" % (time.time() - t0))
