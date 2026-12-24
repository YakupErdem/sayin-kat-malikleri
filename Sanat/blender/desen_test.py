import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desen import *
reset(); import time; t=time.time()
np_image("basma", basma(), TEX+"/basma.png"); np_image("yemeni", yemeni_print(), TEX+"/yemeni.png")
c,h=knit(168,52,18,vest_motif(168,52)); np_image("orgu_renk", c, TEX+"/orgu_renk.png"); np_image("orgu_h", np.repeat(h[...,None],3,2), TEX+"/orgu_h.png", srgb=False)
np_image("p", np.hstack([basma(512), np.pad(yemeni_print(512),((0,0),(0,0),(0,0))), c[-512:,:512]]), PREV+"/desen.png"); print("sure",time.time()-t)
