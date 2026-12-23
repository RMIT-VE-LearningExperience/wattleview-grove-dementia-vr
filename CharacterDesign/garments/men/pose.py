"""pose.py WHO : save the arms-down pose (matrix for each bone, and the head skin) for render.py"""
import sys; from tailor import *
b=Body(sys.argv[1]); R,T=b.mats(1.); np.savez(HERE+f'/work/{sys.argv[1]}_pose.npz',bones=np.array(b.bn),R=R,T=T,hi=b.head_use,HP=b.posed(1.)[b.nb:])
