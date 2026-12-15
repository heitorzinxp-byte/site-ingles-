"""Ícones pixel-art (native) para os cartões pequenos de ilustração e legenda 'tribunal' da Parte 2."""
from PIL import Image,ImageDraw,ImageFont
O=(30,14,24)
def _new(): return Image.new('RGBA',(40,40),(0,0,0,0))
def cherry():
    s=_new();d=ImageDraw.Draw(s)
    d.line([20,6,13,26],fill=(70,120,50)); d.line([20,6,27,24],fill=(70,120,50)); d.polygon([(20,6),(26,4),(28,7),(22,8)],fill=(90,150,60))
    for cx,cy in ((13,29),(27,27)):
        d.ellipse([cx-7,cy-7,cx+7,cy+7],fill=(200,20,50),outline=O); d.ellipse([cx-4,cy-5,cx-2,cy-3],fill=(255,170,180)); d.arc([cx-5,cy-5,cx+5,cy+5],20,110,fill=(130,0,30))
    return s
def tape():
    s=_new();d=ImageDraw.Draw(s)
    d.rectangle([4,9,35,31],fill=(40,40,52),outline=O); d.rectangle([8,13,31,22],fill=(230,225,205),outline=O)
    for cx in (14,25): d.ellipse([cx-4,cx-4+4,cx+4,cx+4+4],fill=(30,30,36),outline=(120,120,130)); d.point((cx,cx+4),fill=(220,220,230))
    d.rectangle([12,25,27,29],fill=(90,90,100)); d.line([10,19,29,19],fill=(120,110,90)); d.rectangle([5,10,9,12],fill=(255,70,70))
    return s
def camera():
    s=_new();d=ImageDraw.Draw(s)
    d.rectangle([6,12,28,26],fill=(70,76,90),outline=O); d.rectangle([28,15,35,23],fill=(50,54,66),outline=O); d.ellipse([10,15,22,25],fill=(20,24,34),outline=(140,150,170)); d.ellipse([14,18,18,22],fill=(80,140,230))
    d.rectangle([14,26,20,31],fill=(60,60,72),outline=O); d.rectangle([9,31,25,33],fill=(60,60,72),outline=O); d.ellipse([24,13,27,16],fill=(255,60,60))
    return s
def scales():
    s=_new();d=ImageDraw.Draw(s)
    d.rectangle([19,6,21,32],fill=(230,190,70),outline=O); d.rectangle([13,32,27,35],fill=(210,170,60),outline=O); d.line([7,10,33,10],fill=(230,190,70),width=2); d.ellipse([18,4,22,8],fill=(255,225,110),outline=O)
    for x in (8,32):
        d.line([x,10,x-4,22],fill=(180,140,50)); d.line([x,10,x+4,22],fill=(180,140,50)); d.pieslice([x-6,19,x+6,29],0,180,fill=(240,205,90),outline=O)
    return s
def plank():
    s=_new();d=ImageDraw.Draw(s)
    d.polygon([(4,26),(30,10),(36,16),(10,32)],fill=(150,100,50),outline=O); d.line([8,26,30,13],fill=(190,140,80)); d.line([10,30,32,17],fill=(110,70,35))
    d.ellipse([27,12,31,16],fill=(80,50,25)); d.arc([2,28,14,38],200,340,fill=(80,160,220)); d.arc([26,30,38,40],200,340,fill=(80,160,220))
    return s
def coin():
    s=_new();d=ImageDraw.Draw(s)
    d.ellipse([7,7,33,33],fill=(255,204,40),outline=(120,70,0)); d.ellipse([11,11,29,29],outline=(255,236,140)); d.line([20,13,20,27],fill=(150,90,0))
    d.arc([16,13,24,20],20,270,fill=(150,90,0),width=2); d.arc([16,20,24,27],200,90,fill=(150,90,0),width=2); d.rectangle([11,10,13,12],fill=(255,255,255))
    return s
def gem():
    s=_new();d=ImageDraw.Draw(s)
    d.polygon([(11,10),(29,10),(35,19),(20,35),(5,19)],fill=(70,200,230),outline=O); d.polygon([(11,10),(20,19),(5,19)],fill=(150,235,250)); d.polygon([(29,10),(20,19),(35,19)],fill=(40,150,200)); d.line([5,19,35,19],fill=O)
    d.rectangle([13,12,15,14],fill=(255,255,255)); d.point([(31,8),(33,6)],fill=(255,255,255))
    return s
def hook():
    s=_new();d=ImageDraw.Draw(s)
    d.rectangle([6,28,12,34],fill=(130,130,140),outline=O); d.line([9,28,9,16],fill=(235,235,240),width=3)
    d.arc([9,4,27,22],180,90,fill=(235,235,240),width=3); d.arc([9,4,27,22],180,90,fill=(210,210,220)); d.polygon([(26,18),(30,22),(23,23)],fill=(235,235,240),outline=O)
    return s
def balloons():
    s=_new();d=ImageDraw.Draw(s)
    for cx,cy,col in ((13,12,(90,140,255)),(26,10,(255,90,110)),(20,17,(255,214,64))):
        d.line([cx,cy+7,20,35],fill=(230,230,230)); d.ellipse([cx-6,cy-7,cx+6,cy+7],fill=col,outline=O); d.rectangle([cx-3,cy-5,cx-2,cy-3],fill=(255,255,255))
    return s
ICONS={'cherry':cherry,'tape':tape,'camera':camera,'scales':scales,'plank':plank,'coin':coin,'gem':gem,'hook':hook,'balloons':balloons}
SER='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
CAPF=ImageFont.truetype(SER,44); TAGF=ImageFont.truetype(SER,24)
GOLD=(214,170,70); CREAM=(246,238,222); HI=(255,214,96)
