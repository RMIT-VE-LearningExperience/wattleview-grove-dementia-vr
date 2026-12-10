from PIL import Image; import numpy as np, colorsys, sys
def p(im,x,y,r=8):
  return im[y-r:y+r,x-r:x+r].reshape(-1,3).mean(0)
def rep(tag):
  b=np.asarray(Image.open('frames/%s_neck_side.png'%tag).convert('RGB')).astype(float)
  pairs=[((950,312),(950,352)),((1000,318),(1000,358)),((1080,325),(1080,365))]
  out=[]
  for (ax,ay),(bx,by) in pairs:
    A=p(b,ax,ay); B=p(b,bx,by)
    out.append((A,B))
  A=np.mean([o[0] for o in out],0); B=np.mean([o[1] for o in out],0)
  for n,c in (('above seam (face)',A),('below seam (body)',B)):
    h,s,v=colorsys.rgb_to_hsv(*(c/255)); print('%s %-18s rgb %5.1f %5.1f %5.1f hue %5.1f sat %.3f val %.3f'%(tag,n,*c,h*360,s,v))
  print('%s ratio body/face r %.3f g %.3f b %.3f'%(tag,*(B/A)))
for t in sys.argv[1:]: rep(t)
