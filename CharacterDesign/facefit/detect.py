"""Detect 478 face landmarks. usage: detect.py out.json img [img...]"""
import sys, json, os, cv2, mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
here = os.path.dirname(os.path.abspath(__file__))
det = V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(
    base_options=P.BaseOptions(model_asset_path=os.path.join(here, "model/face_landmarker.task")), num_faces=1))
out = {}
for f in sys.argv[2:]:
    im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=im.copy()))
    pts = [[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]] if r.face_landmarks else None
    out[os.path.basename(f)] = {"size": [w, h], "pts": pts}
    print(os.path.basename(f), w, h, "OK" if pts else "NO FACE")
json.dump(out, open(sys.argv[1], "w"))
