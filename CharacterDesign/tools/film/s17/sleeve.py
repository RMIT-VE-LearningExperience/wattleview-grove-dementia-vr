import sys; R='/path/to/CharacterDesign/'; sys.path[:0]=[R+'garments']
import numpy as np, posedrape as pd, json; from tailor import nearest
D=np.load(R+'Saved/star15/drape/david.npz',allow_pickle=True); S=np.load(R+'Saved/star17/pd31_strip.npz',allow_pickle=True); L=json.load(open(R+'Saved/star15/drape/david_live.json')); print([k for k in L['D']])
print([k for k in S.files if 'Polo' in k or 'Badge' in k])
