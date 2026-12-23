"""compare.py out.jpg PERSON capture_prefix : portrait next to the captures, same eye distance and eye position"""
import sys, json, cv2, numpy as np, subprocess, os
o, who, pre = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__))
P = H + "/crops/%s-A.png" % who if who.startswith("Maria") else "/path/to/cast-review/Portraits/%s-A.png" % who
subprocess.run([sys.executable, H + "/detect.py", "/tmp/cmp_%s_%s.json" % (who, os.path.basename(pre)), P, pre + "_front_face.png"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
D = json.load(open("/tmp/cmp_%s_%s.json" % (who, os.path.basename(pre)))); W, HH = 620, 800; cells = []
def norm(f, p, eye=130, cy=360):
    a, b = np.mean([p[33], p[133]], 0)[:2], np.mean([p[263], p[362]], 0)[:2]; s = eye / np.linalg.norm(b - a); m = (a + b) / 2
    return cv2.warpAffine(cv2.imread(f), np.float32([[s, 0, W / 2 - s * m[0]], [0, s, cy - s * m[1]]]), (W, HH), flags=cv2.INTER_AREA)
A = norm(P, D[os.path.basename(P)]["pts"]); B = norm(pre + "_front_face.png", D[os.path.basename(pre) + "_front_face.png"]["pts"])
cells = [A, B, cv2.addWeighted(A, .5, B, .5, 0)]
for v in ("three_quarter", "profile"):
    f = "%s_%s_face.png" % (pre, v)
    if os.path.exists(f): i = cv2.imread(f); cells.append(cv2.resize(i[100:1400], (int(800 * 1200 / 1300), 800))[:, 60:680])
cv2.imwrite(o, np.hstack(cells))
