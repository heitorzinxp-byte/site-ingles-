"""Boca de verdade: a mandíbula inferior desce, abre um vão escuro com língua (5 níveis)."""
from PIL import Image,ImageDraw
BOX={'freddy':(54,88,63,74),'bonnie':(55,86,62,67),'chica':(56,86,57,68),'foxy':(52,86,66,76),'gold':(54,88,84,92)}
DROP=[0,2,4,6,9]
def open_mouth(sp,who,lv):
    if not lv or who not in BOX: return sp
    x0,x1,ym,yc=BOX[who]; d=DROP[min(4,lv)]; d=min(d,5) if who=='bonnie' else d
    sp=sp.copy(); strip=sp.crop((x0,ym,x1,yc+1))
    dk=ImageDraw.Draw(sp)
    dk.rectangle([x0+3,ym,x1-4,ym+d-1],fill=(26,8,12,255))
    sp.alpha_composite(strip,(x0,ym+d))
    if d>=4:
        cx=(x0+x1)//2; dk=ImageDraw.Draw(sp); dk.ellipse([cx-7,ym+d-3,cx+6,ym+d+1],fill=(168,52,66,255))
    return sp
