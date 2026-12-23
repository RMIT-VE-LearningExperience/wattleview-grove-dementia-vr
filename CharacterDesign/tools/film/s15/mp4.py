"""mp4.py DIR OUT.mp4 : PNG frames -> film clip 24 fps with light grain"""
import sys,glob,subprocess; import numpy as np; from PIL import Image
d,o=sys.argv[1:3]; F=sorted(glob.glob(d+'/*.png')); w,h=Image.open(F[0]).size; g=np.random.default_rng(1)
G=[]
for _ in range(9):
    n=g.normal(0,1,(h//1,w,1)).astype('f4'); n=(n+np.roll(n,1,0)+np.roll(n,1,1)+np.roll(n,(1,1),(0,1)))/2; G.append(n*2.0)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',o],stdin=subprocess.PIPE)
for i,f in enumerate(F):
    a=np.asarray(Image.open(f).convert('RGB'),'f4'); l=a.mean(-1,keepdims=True)/255; a=a+G[(i*4)%9]*(.35+2.6*l*(1-l)); p.stdin.write(np.clip(a+.5,0,255).astype('u1').tobytes())
p.stdin.close(); p.wait(); print(len(F),o)
