# ------------------------------------------------------------------ G17 method B: posed-space Taubin smoothing of the front panel + push-out
x0, y0, z0 = V0[:, 0], V0[:, 1], V0[:, 2]
H0 = hh(z0)
sstep = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
# trunk centre per height (rest body), angle around the trunk: 0 = straight front
hb = np.arange(70, 140.1, 1.0); yc = []
for h_ in hb:
    pts = BV0[(np.abs(BV0[:, 2] - zw(h_)) < 0.004) & (np.abs(BV0[:, 0]) < 0.12)]
    yc.append((pts[:, 1].min() + pts[:, 1].max()) / 2 if len(pts) else np.nan)
yc = np.array(yc); ok = ~np.isnan(yc); yc = np.interp(hb, hb[ok], yc[ok])
ycv = np.interp(H0, hb, yc)
ang = np.degrees(np.arctan2(np.abs(x0), -(y0 - ycv)))           # 0 front, 90 side
ARM = np.clip(G.vg_weight(o, ["upperarm", "lowerarm", "hand"]), 0, 1)
hem_top = float(OPT.get("hemtop", "0"))
rib = vmat == iRIB; btn = vmat == iBTN
wang = 1 - sstep(62.0, 84.0, ang)
wzt = 1 - sstep(float(OPT.get("ztop0", "112")), float(OPT.get("ztop1", "121")), H0)
w = wang * wzt * (1 - sstep(0.02, 0.15, ARM)) * (H0 > 70)
w[w < 0.01] = 0.0
# hem band: held (boundary)
w[rib & (H0 < 92)] = 0.0
pan = (w > 0) & ~rib & ~btn                     # verts that are smoothed
car = (w > 0) & (rib | btn) & (H0 >= 92)        # placket + buttons: carried by the panel displacement
E = np.array([(e.vertices[0], e.vertices[1]) for e in o.data.edges])
deg = np.bincount(E.ravel(), minlength=nV).astype(float)


def lap(P, mask_nb):
    """umbrella vector using only neighbours in mask_nb."""
    S = np.zeros_like(P); n = np.zeros(nV)
    a, b = E[:, 0], E[:, 1]
    ma, mb = mask_nb[b], mask_nb[a]
    np.add.at(S, a[ma], P[b[ma]]); np.add.at(n, a[ma], 1)
    np.add.at(S, b[mb], P[a[mb]]); np.add.at(n, b[mb], 1)
    return np.where(n[:, None] > 0, S / np.maximum(n, 1)[:, None] - P, 0.0)


nbmask = ~rib & ~btn | (rib & (H0 < 92))        # panel verts see panel + hem band (fixed) neighbours, not placket/buttons
nbmask = nbmask & ~btn
P1 = PV.copy()
wp = np.where(pan, w, 0.0)[:, None]
NIT = int(OPT.get("nit", "220")); LAM, MU = 0.6, -0.62
idx = np.where(pan)[0]


def push(P, idx, tree, clr, lo):
    d, nrm, _ = G.signed_dist(tree, P[idx], 0.04)
    bad = ~np.isnan(d) & (d < clr) & (d > lo)
    P[idx[bad]] += nrm[bad] * (clr - d[bad])[:, None]
    return int(bad.sum())


CLR = float(OPT.get("clr", "0.45")) / 100.0
for it in range(NIT):
    P1 += LAM * wp * lap(P1, nbmask)
    P1 += MU * wp * lap(P1, nbmask)
    if it % 10 == 9:
        push(P1, idx, tbd, CLR, -0.04); push(P1, idx, tbl, CLR, -0.012)
# plain Laplacian finish (a few passes) to remove the last ripples
for it in range(int(OPT.get("nlap", "20"))):
    P1 += 0.5 * wp * lap(P1, nbmask)
    if it % 5 == 4:
        push(P1, idx, tbd, CLR, -0.04); push(P1, idx, tbl, CLR, -0.012)
for _ in range(3):
    push(P1, idx, tbd, CLR, -0.04); push(P1, idx, tbl, CLR, -0.012)
# carry placket + buttons: displacement diffusion from the panel (panel fixed)
Dd = P1 - PV
cidx = np.where(car)[0]
fixed = ~car
for _ in range(80):
    L = lap(Dd, np.ones(nV, bool))
    Dd[cidx] += 0.8 * L[cidx]
# buttons: one rigid shift per button island (mean displacement) so they stay round
import bmesh
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen = np.zeros(nV, bool)
for vi in np.where(btn & car)[0]:
    if seen[vi]:
        continue
    st = [vi]; isl = []
    seen[vi] = True
    while st:
        v = st.pop(); isl.append(v)
        for e_ in bm.verts[v].link_edges:
            u = e_.other_vert(bm.verts[v]).index
            if not seen[u] and btn[u]:
                seen[u] = True; st.append(u)
    Dd[isl] = Dd[isl].mean(0)
bm.free()
P1 = PV + Dd
sel = np.where((pan | car) & (np.linalg.norm(Dd, axis=1) > 1e-7))[0]
LOG["method"] = "B posed Taubin %d + lap %d, push clr %.2f cm" % (NIT, int(OPT.get("nlap", "20")), CLR * 100)
