from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
P='/tmp/claude-0/s/519464560504/scratchpad/pack/cupcake_design/imagens/'
F=lambda n,s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%n,s)
def sp(f,k): im=Image.open(P+f).convert('RGBA'); return im.resize((im.width*k,im.height*k),Image.NEAREST)
def cupcake(k):
    g=["....rr....","...rRRr...","..pppppp..",".pPPppPPp.","pPPppppPPp","pppppppppp",".wwwwwwww.","..wWwwWw..","..wwwwww..","...wwww..."]
    pal={'r':(200,30,50),'R':(255,90,100),'p':(255,150,200),'P':(255,220,235),'w':(200,130,70),'W':(160,95,50)}
    im=Image.new('RGBA',(10,10))
    for y,row in enumerate(g):
        for x,c in enumerate(row):
            if c in pal: im.putpixel((x,y),pal[c]+(255,))
    return im.resize((10*k,10*k),Image.NEAREST)
def glow(base,xy,r,col):
    l=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(l); d.ellipse([xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r],fill=col); l=l.filter(ImageFilter.GaussianBlur(r/2)); base.alpha_composite(l)
def stroke(d,xy,t,f,fill,sw=10,anchor='mm'):
    d.text(xy,t,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
def bg(W,H,scene,dark=.45):
    s=Image.open(P+'cenarios/'+scene).convert('RGB'); sc=max(W/s.width,H/s.height); s=s.resize((int(s.width*sc)+1,int(s.height*sc)+1),Image.NEAREST)
    x=(s.width-W)//2; y=(s.height-H)//2; s=s.crop((x,y,x+W,y+H)); s=ImageEnhance.Brightness(s).enhance(dark)
    a=np.array(s).astype(float); a[...,0]*=1.25; a[...,2]*=.9; s=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
    v=np.zeros((H,W)); yy,xx=np.mgrid[0:H,0:W]; v=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2; ov=Image.fromarray((np.clip(v-.2,0,1)*200).astype('uint8')); blk=Image.new('RGBA',(W,H),(0,0,0,255)); blk.putalpha(ov); s.alpha_composite(blk); return s
def vert():
    W,H=1080,1920; im=bg(W,H,'refeitorio_camera3.png')
    glow(im,(W//2,1000),520,(255,40,70,90))
    d=ImageDraw.Draw(im)
    th=sp('personagens/thief.png',8); im.alpha_composite(th,(W//2-th.width//2-170,700))
    ch=sp('personagens/chica_sem_babador.png',4); im.alpha_composite(ch,(20,1130))
    fx=sp('personagens/foxy.png',4); im.alpha_composite(fx,(W-fx.width-20,1130))
    cc=cupcake(22); glow(im,(W//2+250,900),240,(255,150,200,130)); im.alpha_composite(cc,(W//2+250-cc.width//2,900-cc.height//2-40))
    stroke(d,(W//2,330),'QUEM',F('ExtraBold',200),(255,255,255),14); stroke(d,(W//2,520),'ROUBOU?',F('ExtraBold',200),(255,60,80),16)
    stroke(d,(W//2,1600),'O CUPCAKE DA CHICA',F('ExtraBold',86),(255,225,80),10)
    stroke(d,(W//2,1715),'FNAF  •  MISTÉRIO',F('Bold',54),(255,255,255),7)
    d.rounded_rectangle([60,60,380,150],12,fill=(200,20,40,255)); d.text((220,105),'● REC  CAM 03',font=F('ExtraBold',44),fill=(255,255,255),anchor='mm')
    return im.convert('RGB')
def wide():
    W,H=1280,720; im=bg(W,H,'refeitorio_camera3.png',.4); d=ImageDraw.Draw(im)
    glow(im,(900,380),330,(255,40,70,90))
    th=sp('personagens/thief.png',3); 
    th=th.resize((th.width*2//1*1,th.height*2),Image.NEAREST) if False else sp('personagens/thief.png',4)
    th=sp('personagens/thief.png',3); im.alpha_composite(th,(880,H-th.height+20))
    fx=sp('personagens/foxy.png',3); im.alpha_composite(fx,(700,H-fx.height-5))
    ch=sp('personagens/chica_sem_babador.png',3); im.alpha_composite(ch,(500,H-ch.height-5))
    cc=cupcake(16); glow(im,(1050,180),170,(255,150,200,130)); im.alpha_composite(cc,(1050-cc.width//2,180-cc.height//2))
    stroke(d,(40,170),'QUEM',F('ExtraBold',150),(255,255,255),12,'lm'); stroke(d,(40,330),'ROUBOU',F('ExtraBold',150),(255,60,80),12,'lm'); stroke(d,(40,470),'O CUPCAKE?',F('ExtraBold',100),(255,225,80),10,'lm')
    d.rounded_rectangle([30,610,330,690],10,fill=(200,20,40,255)); d.text((180,650),'● REC  CAM 03',font=F('ExtraBold',38),fill=(255,255,255),anchor='mm')
    return im.convert('RGB')
vert().save('thumb_vertical_1080x1920.png'); wide().save('thumb_1280x720.png')
