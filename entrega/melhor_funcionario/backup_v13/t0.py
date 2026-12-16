import sys
P='/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib'; sys.path.insert(0,P)
from cupgfx import *
import dining_room as DR
from PIL import Image
a=DR.dining(cam=False); b=DR.dining(cam=True)
S=Image.new('RGBA',(270*2+140*5,480),(20,16,28,255)); S.alpha_composite(a,(0,0)); S.alpha_composite(b,(270,0))
x=540
for w,k in (('freddy',{}),('bonnie',{}),('chica',{}),('foxy',{}),('freddy',{'arm':2})):
    S.alpha_composite(spr(w,**k),(x,40)); x+=140
S.resize((S.width*2,S.height*2),Image.NEAREST).convert('RGB').save('t0.png'); print(a.size)
