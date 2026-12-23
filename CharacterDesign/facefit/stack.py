import cv2,sys,numpy as np
i=[cv2.imread(f) for f in sys.argv[2:]]; w=i[0].shape[1]
cv2.imwrite(sys.argv[1],np.vstack([cv2.resize(x,(w,int(x.shape[0]*w/x.shape[1]))) for x in i]))
