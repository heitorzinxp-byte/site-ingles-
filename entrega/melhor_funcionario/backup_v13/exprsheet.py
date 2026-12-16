import sys; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/fn7')
from s3 import *
import expr,a2
chars=['freddy','bonnie','chica','foxy','gold','kid']
def sheet(path,cell=130):
    S=Image.new('RGBA',(10*cell,6*(cell+20)),(30,24,40,255)); d=ImageDraw.Draw(S)
    for r,w in enumerate(chars):
        if w=='kid': base=kidv(0,mouth=0); crop=(8,8,50,50)
        else: base=a2.gold(arm=0) if w=='gold' else spr(w,jaw=0); y0=25 if w!='gold' else 55; crop=(40,y0,100,y0+60)
        for j,n in enumerate(expr.NAMES):
            im=expr.apply(base,w,n).crop(crop).resize((cell-10,cell-10),Image.NEAREST); S.alpha_composite(im,(cell*j+5,(cell+20)*r+5))
            d.text((cell*j+8,(cell+20)*r+cell-4),f"{w[:6]}:{n}",fill=(230,230,230,255))
    S.save(path)
if __name__=='__main__': sheet('expr_sheet.png')
