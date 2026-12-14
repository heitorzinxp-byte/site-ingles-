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
    W,H=1080,1920; im=bg(W,H,'escritorio_freddy.png',.5); d=ImageDraw.Draw(im)
    glow(im,(W//2,1100),560,(255,40,70,80))
    stroke(d,(W//2,250),'QUEM',F('ExtraBold',190),(255,255,255),14); stroke(d,(W//2,440),'ROUBOU?',F('ExtraBold',200),(255,60,80),16)
    fr=sp('personagens/freddy.png',6); im.alpha_composite(fr,(W//2-fr.width//2,640))
    cc=cupcake(14); glow(im,(W//2,560),150,(255,150,200,140)); im.alpha_composite(cc,(W//2-cc.width//2,560-cc.height//2))
    for i,(f,n,c) in enumerate([('foxy.png','FOXY',(255,120,60)),('bonnie.png','BONNIE',(150,110,255)),('chica_sem_babador.png','CHICA',(255,225,80))]):
        x=45+i*345; d.rounded_rectangle([x,1290,x+320,1790],18,fill=(10,5,20,215),outline=c,width=8)
        sp_=sp('personagens/'+f,2); im.alpha_composite(sp_,(x+160-sp_.width//2,1300))
        stroke(d,(x+160,1735),n,F('ExtraBold',58),c,8)
        stroke(d,(x+160,1560),'?',F('ExtraBold',1),c,0) if False else None
    stroke(d,(W//2,1855),'QUEM É O CULPADO?',F('ExtraBold',64),(255,255,255),8)
    d.rounded_rectangle([60,60,380,150],12,fill=(200,20,40,255)); d.text((220,105),'● REC  CAM 03',font=F('ExtraBold',44),fill=(255,255,255),anchor='mm')
    return im.convert('RGB')
def wide():
    W,H=1280,720; im=bg(W,H,'escritorio_freddy.png',.45); d=ImageDraw.Draw(im)
    glow(im,(900,380),380,(255,40,70,80))
    stroke(d,(40,130),'QUEM',F('ExtraBold',140),(255,255,255),12,'lm'); stroke(d,(40,290),'ROUBOU?',F('ExtraBold',140),(255,60,80),12,'lm')
    cc=cupcake(8); glow(im,(560,60),110,(255,150,200,140)); pass
    fr=sp('personagens/freddy.png',3); im.alpha_composite(fr,(110,H-fr.height+10)) if False else None
    for i,(f,n,c) in enumerate([('foxy.png','FOXY',(255,120,60)),('bonnie.png','BONNIE',(150,110,255)),('chica_sem_babador.png','CHICA',(255,225,80))]):
        x=640+i*205; d.rounded_rectangle([x,420,x+190,700],14,fill=(10,5,20,215),outline=c,width=6)
        s_=sp('personagens/'+f,1); im.alpha_composite(s_,(x+95-s_.width//2,425))
        stroke(d,(x+95,670),n,F('ExtraBold',34),c,6)
    fr=sp('personagens/freddy.png',2); im.alpha_composite(fr,(870-fr.width//2,20)) if False else None
    fr=sp('personagens/freddy.png',2); fr=fr.resize((fr.width*5//4,fr.height*5//4),Image.NEAREST); im.alpha_composite(fr,(950-fr.width//2,0))
    stroke(d,(40,470),'O CUPCAKE',F('ExtraBold',80),(255,225,80),9,'lm'); stroke(d,(40,560),'DA CHICA?',F('ExtraBold',80),(255,225,80),9,'lm')
    d.rounded_rectangle([30,640,330,700],10,fill=(200,20,40,255)); d.text((180,670),'● REC  CAM 03',font=F('ExtraBold',32),fill=(255,255,255),anchor='mm')
    return im.convert('RGB')
vert().save('thumb_vertical_1080x1920.png'); wide().save('thumb_1280x720.png')
