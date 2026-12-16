"""Boca por visema: A (aberta), E (larga), I (fina), O/U (redonda), M (lábios fechados). Mandíbula desce com a voz."""
from PIL import Image,ImageDraw
BOX={'freddy':(54,88,63,74),'bonnie':(55,86,62,67),'chica':(56,86,57,68),'foxy':(52,86,66,76),'gold':(54,88,84,92)}
DROP=[0,2,4,6,9]
DARK=(26,8,12,255); TONG=(168,52,66,255)
def _jaw(sp,box,d,who,tongue=True,narrow=0):
    x0,x1,ym,yc=box; strip=sp.crop((x0,ym,x1,yc+1)); dk=ImageDraw.Draw(sp)
    dk.rectangle([x0+3+narrow,ym,x1-4-narrow,ym+d-1],fill=DARK); sp.alpha_composite(strip,(x0,ym+d))
    if tongue and d>=4: cx=(x0+x1)//2; dk.ellipse([cx-7+narrow//2,ym+d-3,cx+6-narrow//2,ym+d+1],fill=TONG)
def open_mouth(sp,who,lv):
    sh='a'
    if isinstance(lv,tuple): sh,lv=lv
    if who not in BOX: return sp
    if sh=='m' or (not lv and sh=='a'):
        if sh!='m': return sp
    x0,x1,ym,yc=BOX[who]; cx=(x0+x1)//2; sp=sp.copy(); dk=ImageDraw.Draw(sp)
    d=DROP[min(4,lv)]
    if who=='bonnie': d=min(d,5)
    if sh=='m':                                   # B/M/P: lábios apertados
        dk.rectangle([cx-9,ym+2,cx+8,ym+3],fill=DARK); return sp
    if sh in ('o','u'):                           # boca redonda
        r=4 if sh=='u' else 5; h=max(4,d+1)
        dk.ellipse([cx-r-1,ym-1,cx+r,ym+h+1],fill=(10,3,5,255)); dk.ellipse([cx-r,ym,cx+r-1,ym+h],fill=DARK)
        if h>=5: dk.ellipse([cx-r+2,ym+h-2,cx+r-3,ym+h],fill=TONG)
        return sp
    if sh=='i': _jaw(sp,BOX[who],max(1,int(d*.45)),who,tongue=False); return sp
    if sh=='e': _jaw(sp,BOX[who],max(1,int(d*.6)),who,tongue=False); return sp
    if d: _jaw(sp,BOX[who],d,who)
    return sp
