import math,random
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
import sys; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/cup/cupcake/prod/lib')
from pxfont import pxtext
def grad(d,box,c1,c2,vert=True):
    x0,y0,x1,y1=box; n=(y1-y0) if vert else (x1-x0)
    for i in range(max(1,n)):
        k=i/max(1,n-1); c=tuple(int(c1[j]+(c2[j]-c1[j])*k) for j in range(3))
        if vert: d.line([(x0,y0+i),(x1,y0+i)],fill=c)
        else: d.line([(x0+i,y0),(x0+i,y1)],fill=c)
SEG={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg'}
def seg7(d,x,y,ch,on,off=None,w=8,h=14):
    r={'a':[x+1,y,x+w-1,y],'b':[x+w,y+1,x+w,y+h//2-1],'c':[x+w,y+h//2+1,x+w,y+h-1],'d':[x+1,y+h,x+w-1,y+h],'e':[x,y+h//2+1,x,y+h-1],'f':[x,y+1,x,y+h//2-1],'g':[x+1,y+h//2,x+w-1,y+h//2]}
    for k,v in r.items():
        if k in SEG[ch] and (off is None or k not in off): d.line(v,fill=on,width=1)
        elif off is not None and k in SEG[ch]: d.line(v,fill=(70,20,20),width=1)   # segmento queimado
BTN=[(74,168),(92,168),(110,168)]; JOY=(36,164); SIZE=(144,300)
def arcade(t=0.,jx=0.,pressed=-1,fire=False):
    W,H=SIZE; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    # corpo
    d.polygon([(10,22),(134,22),(140,296),(4,296)],fill=(40,28,92)); grad(d,(14,24,130,290),(66,46,150),(30,22,70))
    for x in (4,134): d.rectangle([x,26,x+6,292],fill=(24,16,58))
    d.line([(10,22),(4,296)],fill=(120,90,220),width=1); d.line([(134,22),(140,296)],fill=(18,12,44),width=1)
    # estrelas laterais
    for i,(x,y) in enumerate(((8,60),(9,120),(8,180),(137,90),(136,150),(137,210))): d.polygon([(x,y-4),(x+2,y),(x+5,y+1),(x+2,y+3),(x+3,y+7),(x,y+4),(x-3,y+7),(x-2,y+3),(x-5,y+1),(x-2,y)],fill=(255,210,70) if i%2 else (90,220,255))
    # RELÓGIO quebrado (topo)
    d.rectangle([38,2,106,20],fill=(10,6,16),outline=(150,150,170)); d.rectangle([40,4,104,18],fill=(6,4,10))
    rr=random.Random(int(t*7)); digs=[('1',{'a','f'}),('6',{'b','g'}),('2',set()),('0',{'c','d','e'})]
    xs=[44,58,78,92]
    for (ch,off),x in zip(digs,xs):
        if rr.random()<.18: continue    # pisca/apaga
        seg7(d,x,5,ch,(255,60,40),off,w=7,h=11)
    if int(t*2)%2==0: d.point([(73,8),(73,13)],fill=(255,60,40))
    for ln in (((50,3),(66,19)),((66,3),(60,12)),((90,5),(100,19)),((76,19),(86,9))): d.line(ln,fill=(220,225,240),width=1)  # vidro trincado
    d.rectangle([38,2,106,20],outline=(150,150,170))
    # marquee
    d.rectangle([14,24,130,46],fill=(20,10,50),outline=(255,120,220)); grad(d,(16,26,128,44),(70,20,110),(30,10,70))
    pxtext(im,'STAR RUN',72,35,2,(255,230,90),(120,30,160)); 
    for x in range(18,128,8): d.point((x,25),fill=(255,255,255) if int(t*4+x)%3 else (255,120,220))
    # moldura da tela
    d.rectangle([16,50,128,144],fill=(14,10,30),outline=(10,6,20),width=2); d.rectangle([20,54,124,140],fill=(2,4,18))
    scr=Image.new('RGBA',(104,86),(2,4,18,255)); sd=ImageDraw.Draw(scr); rr=random.Random(3)
    for i in range(26):
        sx=rr.randint(0,103); sy=(rr.randint(0,85)+int(t*30*(.4+rr.random())))%86; sd.point((sx,sy),fill=(150+rr.randint(0,90),)*3)
    for r_ in range(3):
        for c_ in range(6):
            ex=14+c_*14+int(5*math.sin(t*2+r_)); ey=8+r_*11+int(t*3)%4; col=((255,90,90),(255,200,60),(90,230,120))[r_]
            sd.rectangle([ex,ey,ex+7,ey+4],fill=col); sd.point([(ex+1,ey+5),(ex+6,ey+5)],fill=col)
    px=52+int(40*jx); sd.polygon([(px,70),(px+5,78),(px-5,78)],fill=(120,220,255)); sd.rectangle([px-1,78,px+1,81],fill=(255,150,60))
    if fire:
        sd.line([(px,69),(px,max(0,69-int((t*220)%62)))],fill=(255,255,180),width=1)
    pxtext(scr,'0120',20,4,1,(255,255,255)); [sd.rectangle([84+i*6,3,87+i*6,7],fill=(255,70,70)) for i in range(3)]
    im.alpha_composite(scr,(20,54)); gl=Image.new('RGBA',(104,86),(120,200,255,0)); gd=ImageDraw.Draw(gl); gd.polygon([(0,0),(48,0),(0,40)],fill=(255,255,255,26)); im.alpha_composite(gl,(20,54))
    # painel de controle
    d.polygon([(8,148),(136,148),(140,194),(4,194)],fill=(86,62,170)); d.line([(8,148),(136,148)],fill=(170,140,255)); d.line([(4,194),(140,194)],fill=(24,16,56),width=2); grad(d,(9,150,135,192),(90,66,176),(60,42,126))
    # joystick
    jxp=JOY[0]+int(5*jx); d.ellipse([JOY[0]-9,JOY[1]-4,JOY[0]+9,JOY[1]+8],fill=(20,14,40)); d.line([(JOY[0],JOY[1]+2),(jxp,JOY[1]-12)],fill=(190,190,205),width=3); d.ellipse([jxp-6,JOY[1]-20,jxp+6,JOY[1]-8],fill=(235,40,60),outline=(110,10,25)); d.point((jxp-2,JOY[1]-17),fill=(255,170,170))
    for i,(bx,by) in enumerate(BTN):
        c=((235,40,60),(250,210,50),(70,150,250))[i]; on=(pressed==i)
        d.ellipse([bx-8,by-5+(2 if on else 0),bx+8,by+7],fill=(20,14,40)); d.ellipse([bx-7,by-5+(3 if on else 0),bx+7,by+5+(1 if on else 0)],fill=tuple(min(255,int(v*(1.25 if on else .85))) for v in c),outline=tuple(int(v*.5) for v in c))
        if on: gl=Image.new('RGBA',(40,40),(0,0,0,0)); ImageDraw.Draw(gl).ellipse([6,6,34,34],fill=c+(90,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(4)),(bx-20,by-20))
    # porta de moedas, base
    d.rectangle([40,214,104,262],fill=(26,18,56),outline=(130,100,220)); d.rectangle([48,222,60,244],fill=(14,10,26)); d.rectangle([84,222,96,244],fill=(14,10,26)); d.rectangle([50,226,58,232],fill=(255,210,70) if int(t*3)%2 else (120,90,20)); d.rectangle([86,226,94,232],fill=(255,210,70) if int(t*3+1)%2 else (120,90,20))
    d.rectangle([62,246,82,256],fill=(10,8,20)); d.rectangle([4,284,140,296],fill=(16,10,40))
    return im
def hand_of(sp,side='right'):
    a=np.array(sp)[...,3]>0; ys,xs=np.where(a); 
    if side=='right': x=xs.max(); m=xs>x-10; return int(x-3),int(ys[m].mean())
    x=xs.min(); m=xs<x+10; return int(x+3),int(ys[m].mean())
if __name__=='__main__':
    ar=arcade(1.0,.3,1,True).resize((288,600),Image.NEAREST); b=Image.new('RGBA',ar.size,(30,30,50,255)); b.alpha_composite(ar); b.save('arcade_test.png')
