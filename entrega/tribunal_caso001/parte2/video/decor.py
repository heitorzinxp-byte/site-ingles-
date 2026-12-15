"""Tribunal 'evoluído' da Parte 2: mais luz, mais props de história (provas, respingos de creme), tochas de parede e brilho no piso."""
import math,random,numpy as np
from PIL import Image,ImageDraw
W,H=270,480
def back(im,t,R,FX):
    d=ImageDraw.Draw(im)
    # respingos de creme do bolo nas paredes (a prova do que aconteceu na parte 1)
    for (x,y,k,fl) in ((46,142,.50,False),(222,166,.46,True),(30,214,.34,False),(238,120,.38,True),(70,92,.28,False)):
        c=R.sc_(R.CRM,k); c=c.transpose(Image.FLIP_LEFT_RIGHT) if fl else c; im.alpha_composite(c,(x-c.width//2,y))
        for dx in (-4,0,5):                                   # escorridos
            ln=int(8+((x*7+dx*13)%14)); d.line([x+dx,y+c.height-2,x+dx,y+c.height-2+ln],fill=(246,190,218),width=1); d.point([x+dx,y+c.height-2+ln+1],fill=(255,222,238))
    # arandelas (tochas) com chama bruxuleante e halo
    for x in (22,248):
        d.rectangle([x-3,214,x+3,218],fill=(150,110,40),outline=(70,44,10)); d.rectangle([x-1,206,x+1,214],fill=(170,126,48)); d.line([x,204,x,206],fill=(90,60,20))
        fl=int(2*math.sin(t*13+x))+3; d.polygon([(x,196-fl),(x-3,204),(x+3,204)],fill=(255,170,40)); d.polygon([(x,199-fl//2),(x-1,204),(x+1,204)],fill=(255,236,150))
        im.alpha_composite(FX.stip(FX.radial(x,200,36)*(.85+.15*math.sin(t*11+x)),(255,176,70),64))
    return im
def front(im,t,R,FX):
    d=ImageDraw.Draw(im); cx=135
    # mesa de provas: o que sobrou do crime
    d.rectangle([cx-42,366,cx+42,372],fill=(120,74,34),outline=(54,30,12)); d.line([cx-42,366,cx+42,366],fill=(214,164,70))
    d.rectangle([cx-38,372,cx+38,392],fill=(86,50,24),outline=(44,24,10)); d.rectangle([cx-12,376,cx+12,384],fill=(190,148,56),outline=(90,60,16))
    from pxfont import pxtext
    pxtext(im,'PROVAS',cx,380,1,(60,36,10))
    d.ellipse([cx-39,361,cx-17,367],fill=(224,176,60),outline=(120,80,16)); d.ellipse([cx-35,362,cx-21,365],fill=(244,206,96))          # pedestal dourado vazio
    for k in range(4): d.point([cx-33+k*3,363+(k%2)],fill=(246,190,218))                                                         # migalhas de creme
    for r_ in (6,4,2): d.ellipse([cx-6-r_,360-r_//2+2,cx-6+r_,366],outline=(90,210,230))                                         # rolo da fita
    d.line([cx-14,364,cx-24,362],fill=(90,210,230))
    d.polygon([(cx+12,366),(cx+22,366),(cx+19,358),(cx+16,357)],fill=(220,50,60),outline=(110,16,24)); d.line([cx+16,366,cx+14,371],fill=(230,230,230))   # balão murcho
    d.ellipse([cx+27,356,cx+36,365],outline=(230,230,240)); d.line([cx+35,364,cx+40,369],fill=(150,100,40),width=2)            # lupa
    im.alpha_composite(FX.stip(FX.radial(cx,364,50)*.45,(255,224,150),40))
    return im
def floor_shine(im,t,FX):
    yy,xx=np.mgrid[0:H,0:W]; m=np.zeros((H,W))
    m+=np.exp(-((xx-135)/26.0)**2)*np.clip((yy-330)/110.0,0,1)*np.clip((470-yy)/60.0,0,1)*.55          # brilho do tapete
    m+=np.exp(-((xx-62)/20.0)**2)*np.clip((yy-300)/80.0,0,1)*np.clip((420-yy)/50.0,0,1)*.2
    im.alpha_composite(FX.stip(m*(.85+.15*math.sin(t*1.7)),(255,214,160),44)); return im
