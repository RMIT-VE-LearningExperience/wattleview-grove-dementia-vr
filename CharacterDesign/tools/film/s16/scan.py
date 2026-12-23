import subprocess,os,re,itertools
from concurrent.futures import ThreadPoolExecutor as T
S=[f'CO={a};F0={b};N0={c};PR={d}' for a,b,c,d in itertools.product((8.,11.),([.8,.05,.55],[.85,-.2,.4],[.9,-.35,.1]),([-.3,.8,.52],[-.1,.6,.8]),((-.35,.55,-1.),(-1.2,.8,-.4)))]
def r(t):
    o=subprocess.run(['/path/to/CharacterDesign/facefit/.venv/bin/python','motion/photo_take.py'],env=dict(os.environ,TAKE=t),capture_output=True,text=True).stdout; m=re.search(r'wrist bend M ([\d.]+) ([\d.]+)',o); g=lambda b:re.search(r"MARIA.*?'%s': (\[.*?\])"%b,o).group(1); return (float(m[2]),'hand',g('hand_r'),'elbow',g('lowerarm_r'),t)
for x in sorted(T(6).map(r,S))[:24]: print(*x)
