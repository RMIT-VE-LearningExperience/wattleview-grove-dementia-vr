"""Fit a MetaHuman head to a front portrait (local).
1 find the mesh vertex for each of the 478 detected landmarks, by a vote over the built-in faces
2 solve camera + a blend of the built-in faces around a chosen prior blend (keeps depth and anatomy plausible)
3 move the rest of the difference with a smooth deformation (front plane only)
usage: fit.py PERSON  -> writes verts_<PERSON>_fit.json to the Stage 1 vertex cache, and a report"""
import json, sys, os, numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import RBFInterpolator
R = os.path.expanduser("/path/to/CharacterDesign/")
CACHE = R + "Content/Python/claude/cache/"; CAP = R + "Captures/presets/"
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
NH = 24049
CFG = {"Maria40": dict(img="Maria40-A.png", prior={"Vivian": .35, "Celeste": .35, "Jelena": .1, "Sunita": .1, "Lorenzo": .1}, res=.9),
       "Maria82": dict(img="Maria82-A.png", prior={"Maria40_fit": .6, "Walter": .2, "Lorenzo": .1, "Sook-ja": .1}, res=.9),
       "David": dict(img="David-A.png", prior={"Orlando": .5, "Victor": .35, "Bruce": .15}, res=.8),
       "Enzo2": dict(img="Enzo-A.png", prior={"Lorenzo": .6, "Orlando": .25, "Victor": .15}, res=.85),
       "Enzo": dict(img="Enzo-A.png", prior={"Victor": .4, "Orlando": .35, "Lorenzo": .25}, res=.8)}
names = [l.strip() for l in open(R + "Captures/presets.txt")]
load = lambda n: np.array(json.load(open(CACHE + "verts_%s.json" % n))).reshape(-1, 3)
det = json.load(open(HERE + "presets.json"))
def preset_uv(V, m):
    """camera on +Y (yaw 0), looks at the head point. returns pixel uv and depth"""
    h = np.array(m["head"]); W, H = m["size"]; f = W / 2 / np.tan(np.radians(m["fov"] / 2))
    d = m["dist"] - (V[:, 1] - h[1])
    return np.c_[W / 2 + SX * f * (V[:, 0] - h[0]) / d, H / 2 - f * (V[:, 2] - h[2]) / d], d
SX = 1
def correspond(V, m, P):
    uv, d = preset_uv(V, m); out = np.zeros(len(P), int); err = np.zeros(len(P))
    for i, p in enumerate(P):
        r = np.hypot(*(uv - p[:2]).T); c = np.where(r < max(10, r.min() + 4))[0]
        c = c[d[c] < d[c].min() + .8]; j = c[np.argmin(r[c])]; out[i] = j; err[i] = r[j]
    return out, err
def main(who):
    global SX
    A = {n: load(n) for n in names}
    ok = [n for n in names if det.get(n + "_front_face.png", {}).get("pts")]
    meta = {n: json.load(open(CAP + n + ".json")) for n in ok}
    # sign of the image x axis: landmark 33 (subject right eye) against the mesh eye blocks
    n0 = ok[0]; le = A[n0][28955:29725].mean(0); p33 = det[n0 + "_front_face.png"]["pts"][33][0]
    SX = 1 if (le[0] > 0) == (p33 > 600) else -1
    q = det[n0 + "_front_face.png"]["pts"]
    lex, _ = preset_uv(A[n0][28955:29725].mean(0)[None], meta[n0])
    e263, e33 = np.mean([q[i][0] for i in (263, 362)]), np.mean([q[i][0] for i in (33, 133)])
    if min(abs(lex[0, 0] - e263), abs(lex[0, 0] - e33)) > 40: print("WARNING eye check", lex, e263, e33)
    # the subject's left eye is image right (263/362)
    if abs(lex[0, 0] - e263) > abs(lex[0, 0] - e33): SX = -SX
    for n in CFG[who]["prior"]:
        if n not in A: A[n] = load(n)
    al = {n: A[n] - A[n][28955:30495].mean(0) for n in A}          # origin between the eyes
    idx = []; errs = []
    for n in ok:
        i, e = correspond(A[n][:NH], meta[n], det[n + "_front_face.png"]["pts"][:468]); idx.append(i); errs.append(e)
    idx = np.array(idx); mean = np.mean([al[n] for n in names], 0)[:NH]
    pos = mean[idx]                                                     # vote: medoid over the faces
    vid = np.array([idx[np.argmin(np.linalg.norm(pos[:, None, l] - pos[None, :, l], axis=-1).sum(1)), l] for l in range(468)])
    spread = np.array([np.median(np.linalg.norm(pos[:, l] - mean[vid[l]], axis=-1)) for l in range(468)])
    print("faces used %d, pixel error median %.1f, vertex vote spread median %.2f cm" % (len(ok), np.median(errs), np.median(spread)))
    c = CFG[who]; por = json.load(open(HERE + ("portraits_maria.json" if who.startswith("Maria") else "portraits.json")))[c["img"]]; P = np.array(por["pts"])[:468, :2]; W, H = por["size"]
    prior = sum(al[n] * w for n, w in c["prior"].items())
    X = np.array([al[n] - prior for n in names]); L = X[:, vid].reshape(len(names), -1)
    U, S, Vt = np.linalg.svd(L, full_matrices=False); k = 14
    B = [(U[:, j] / S[j] * np.sqrt(len(names))) for j in range(k)]      # blend coefficients: unit = 1 sigma
    w = 1 / (0.15 + spread) ; w /= w.mean()
    iod = np.linalg.norm(P[[263, 362]].mean(0) - P[[33, 133]].mean(0))
    from scipy.spatial.transform import Rotation as Ro
    sg = np.std(L @ Vt[:k].T, axis=0)
    dirs = Vt[:k].reshape(k, 468, 3) * sg[:, None, None]
    coef = (U[:, :k] / S[:k]).T * sg[:, None]                          # same directions for all vertices
    base = prior[vid]
    def proj(q3, cam):
        r = Ro.from_euler("xyz", cam[:3], degrees=True).apply(q3); dist = cam[5] * 100
        s = cam[6] * iod / 6.3 * dist / (dist - r[:, 1])
        return np.c_[cam[3] * 100 + SX * r[:, 0] * s, cam[4] * 100 - r[:, 2] * s]
    def res(t):
        q3 = base + np.tensordot(t[7:], dirs, 1); e = (proj(q3, t[:7]) - P) / iod * 6.3
        return np.r_[(e * np.sqrt(w)[:, None]).ravel(), t[7:] * 1.2, (t[:3]) * .15, (t[5] - 1.6) * (30 if who.startswith("Maria") else 3)]
    mid = P[[33, 133, 263, 362]].mean(0) / 100
    t0 = np.r_[0, 0, 0, mid, 1.6, 1, np.zeros(k)]
    s0 = least_squares(lambda c7: res(np.r_[c7, np.zeros(k)]), t0[:7], loss="soft_l1", f_scale=.3)
    e0 = np.linalg.norm(proj(base, s0.x) - P, axis=1) / iod * 63
    s1 = least_squares(res, np.r_[s0.x, np.zeros(k)], loss="soft_l1", f_scale=.3); cam, z = s1.x[:7], s1.x[7:]
    G = prior + np.tensordot(z @ coef, X, 1)
    e1 = np.linalg.norm(proj(G[vid], cam) - P, axis=1) / iod * 63
    # smooth remainder in the image plane of the head
    q3 = G[vid]; d2 = (P - proj(q3, cam)); sc = cam[6] * iod / 6.3
    loc = np.c_[SX * d2[:, 0] / sc, np.zeros(468), -d2[:, 1] / sc]
    mv = Ro.from_euler("xyz", cam[:3], degrees=True).inv().apply(loc) * c["res"]
    u, ui = np.unique(vid, return_index=True)
    anchor = np.where((G[:NH, 1] < G[vid][:, 1].min() - 3) | (G[:NH, 2] < G[vid][:, 2].min() - 3))[0][::60]
    f = RBFInterpolator(np.r_[G[u], G[anchor]], np.r_[mv[ui], np.zeros((len(anchor), 3))], kernel="linear", smoothing=1.5, neighbors=80)
    F = G.copy(); used = np.r_[0:NH, 24049:28295, 28955:30495]; F[used] += f(G[used])
    for a, b in ((28955, 29725), (29725, 30495)):                      # eyeballs stay spheres
        F[a:b] = G[a:b] + (F[a:b] - G[a:b]).mean(0)
    F[24049:28295] = G[24049:28295] + (F[24049:28295] - G[24049:28295]).mean(0)
    e2 = np.linalg.norm(proj(F[vid], cam) - P, axis=1) / iod * 63
    for t, e in (("prior blend", e0), ("face blend", e1), ("with smooth step", e2)): print("%-17s mean %.2f mm, 95%% %.2f mm" % (t, e.mean(), np.percentile(e, 95)))
    print("camera", np.round(cam, 2), "sigma max %.2f" % abs(z).max(), "largest smooth move %.2f cm" % np.linalg.norm(F - G, axis=1).max())
    wt = z @ coef; print("blend extra", {n: round(float(v), 2) for n, v in sorted(zip(names, wt), key=lambda t: -abs(t[1]))[:8]})
    off = sum(A[n][28955:30495].mean(0) * v for n, v in c["prior"].items())
    json.dump([round(float(x), 5) for x in (F + off).ravel()], open(CACHE + "verts_%s_fit.json" % who, "w")); print("saved", who)
if __name__ == "__main__": main(sys.argv[1])
