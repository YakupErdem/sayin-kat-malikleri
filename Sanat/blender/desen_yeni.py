import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desen import *
reset(); secim = [k for k in YENI if k in sys.argv] or list(YENI); A = []
for k in secim: a = YENI[k](); np_image(k, a, f"{TEX}/{k}.png"); A.append(a[:512, :512])
np_image("d", np.hstack(A), f"{PREV}/desen_yeni.png")
