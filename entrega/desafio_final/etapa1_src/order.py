"""Ilustracoes do pedido do Golden Freddy (pixel art propria): cada item aparece na palavra em que e falado."""
import math
from PIL import Image, ImageDraw, ImageFont
OL=(60,26,20,255)
def _new(): return Image.new('RGBA',(34,34),(0,0,0,0))
def pizza(cake=False,cheese=False):
    im=_new(); d=ImageDraw.Draw(im)
    d.ellipse([1,9,32,31],fill=(206,128,54,255),outline=OL); d.ellipse([4,11,29,28],fill=(232,70,44,255)); d.ellipse([5,12,28,27],fill=(255,206,70,255))
    if cheese:
        d.ellipse([7,13,26,26],fill=(255,230,120,255))
        for x,h in ((6,5),(12,7),(22,6),(27,4)): d.rectangle([x,24,x+2,24+h],fill=(255,222,96,255)); d.point((x+1,25+h),fill=(255,222,96,255))
    for x,y in ((10,16),(20,15),(15,21),(23,21),(9,22)): d.ellipse([x-2,y-1,x+2,y+2],fill=(190,36,32,255),outline=(120,20,20,255))
    if cake:
        for x,c in ((11,(90,160,240)),(17,(240,90,170)),(23,(90,200,120))):
            d.rectangle([x-1,6,x+1,16],fill=c+(255,),outline=OL); d.polygon([(x,0),(x+2,4),(x,5),(x-2,4)],fill=(255,190,50,255)); d.point((x,3),fill=(255,250,200,255))
    return im
def onion():
    im=_new(); d=ImageDraw.Draw(im)
    d.ellipse([6,10,28,30],fill=(214,170,224,255),outline=(90,40,110,255)); d.polygon([(13,11),(17,3),(21,11)],fill=(214,170,224,255),outline=(90,40,110,255))
    for x0,x1 in ((10,24),(14,20)): d.arc([x0,10,x1,30],90,270,fill=(160,100,180,255)); d.arc([x0,10,x1,30],270,90,fill=(160,100,180,255))
    d.line([14,30,13,33],fill=(120,90,60,255)); d.line([19,30,20,33],fill=(120,90,60,255))
    d.line([4,4,30,30],fill=(120,0,10,255),width=5); d.line([30,4,4,30],fill=(120,0,10,255),width=5)
    d.line([4,4,30,30],fill=(240,40,50,255),width=3); d.line([30,4,4,30],fill=(240,40,50,255),width=3)
    return im
def sodas():
    im=_new(); d=ImageDraw.Draw(im)
    for x in (2,18):
        d.line([x+9,0,x+7,8],fill=(255,255,255,255),width=2)
        d.polygon([(x,9),(x+13,9),(x+11,32),(x+2,32)],fill=(224,48,54,255),outline=OL)
        d.rectangle([x-1,7,x+14,10],fill=(244,240,236,255),outline=OL)
        d.polygon([(x+2,17),(x+11,17),(x+10,23),(x+3,23)],fill=(250,246,240,255))
    return im
def note():
    im=_new(); d=ImageDraw.Draw(im); c=(120,220,255,255); o=(20,50,90,255)
    for x,y in ((8,26),(24,22)): d.ellipse([x-6,y-4,x+3,y+4],fill=c,outline=o)
    d.rectangle([9,7,11,26],fill=c,outline=o); d.rectangle([25,3,27,22],fill=c,outline=o); d.polygon([(9,7),(27,3),(27,9),(9,13)],fill=c,outline=o)
    return im
_C={}
def icon(k):
    if k not in _C:
        _C[k]={'pizza':lambda:pizza(),'bolo':lambda:pizza(cake=True),'queijo':lambda:pizza(cheese=True),'cebola':onion,'refri':sodas,'musica':note}[k]()
    return _C[k]
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
def pop(u):  # escala de entrada com pequeno exagero
    return 0 if u<0 else (1.25*u/.12 if u<.12 else (1.25-.25*(u-.12)/.1 if u<.22 else 1.0))
def put(out,k,cx,cy,sc,t,px=6):
    if sc<=0: return
    n=max(1,int(34*px*sc)); im=icon(k).resize((n,n),Image.NEAREST); out.alpha_composite(im,(int(cx-n/2),int(cy-n/2+4*math.sin(t*4+cx))))
def panel(out,box,title):
    d=ImageDraw.Draw(out,'RGBA'); x0,y0,x1,y1=box
    d.rounded_rectangle(box,18,fill=(16,10,24,232),outline=(244,200,60,255),width=5)
    d.text(((x0+x1)/2,y0+28),title,font=FONT,fill=(255,230,150,255),anchor='mm')
