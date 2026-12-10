# python crop.py <name> : crops H2_eyes_<name>.png and H2_head_<name>.png eye areas to the scratch dir given as argv[2]
import sys
from PIL import Image
D = r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\drafts\animtest\\'
n, out = sys.argv[1], sys.argv[2]
Image.open(D + 'H2_eyes_%s.png' % n).crop((400, 300, 1560, 620)).save(out + r'\ce_%s.png' % n)
try:
    Image.open(D + 'H2_head_%s.png' % n).crop((700, 300, 1180, 450)).resize((960, 300)).save(out + r'\ch_%s.png' % n)
except FileNotFoundError:
    pass
