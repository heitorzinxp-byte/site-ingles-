from scenes import *
def mirror_cab_bg(t,fl=0):
    im=corr_view(560,dim=.65); d=ImageDraw.Draw(im)
    # espelho metálico
    d.rectangle([34,120,112,262],fill=(60,64,76),outline=(20,20,26),width=3); d.rectangle([40,126,106,256],fill=(110,130,150)); d.polygon([(46,130),(70,130),(46,170)],fill=(160,180,200))
    # armário
    return im
def draw_cab(im,open_=0,hook_in=False):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=198,150,264,330
    d.rectangle([x0,y0,x1,y1],fill=(60,40,26),outline=(24,14,8),width=3); d.rectangle([x0+5,y0+5,x1-5,y1-5],fill=(10,8,12))
    for sy in (y0+60,y0+120): d.rectangle([x0+5,sy,x1-5,sy+4],fill=(90,60,38))
    if hook_in: im.alpha_composite(hook_img().resize((36,48),NE),(x0+20,y0+68))
    # porta (abre em perspectiva)
    w=int((x1-x0-6)*(1-.75*open_)); 
    if w>2:
        d.rectangle([x0+3,y0+3,x0+3+w,y1-3],fill=(98,66,40),outline=(36,22,10),width=2); d.ellipse([x0+w-4,y0+90,x0+w+2,y0+96],fill=(210,180,70))
def sc17(t,lt):   # lugar reservado 97.1–102.4
    im=mirror_cab_bg(t); lt=t-97.1
    wx=seg(t,[(97.1,330),(98.8,95),(101.6,95),(102.4,180)]); st,bob=walk(t,3.0) if (t<98.9) else (0,0)
    clean=99.76<t<101.74; stain=t<101.74
    s=spr('wchica',arm=0,stain=stain,step=st,jaw=2,tilt=int(2*math.sin(t*14)) if clean else 0)
    cab_open=cl(seg(t,[(101.9,0),(102.1,1),(102.35,1)]))
    wx=seg(t,[(97.1,330),(98.8,140),(101.6,140),(102.2,150)])
    draw_cab(im,cab_open if t<102.4 else 0,hook_in=t>=102.2 and cab_open>=1)
    put(im,s,wx,402+int(bob),1.45,flip=(99<t<101.74))
    # gancho no bico
    bx=wx+4; by=402-(188-50)*1.45
    hook_in= t>=102.2
    if not hook_in:
        sw=int(5*math.sin((t-99.76)*14)) if clean else 0
        im.alpha_composite(hook_img().resize((48,64),NE),(int(bx-34+(-14 if clean else 0)),int(by-52)))
    # reflexo no espelho: rosto de Withered Chica espelhado
    head=spr('wchica',arm=0,stain=stain,jaw=2).crop((40,0,100,70)); rf=head.transpose(Image.FLIP_LEFT_RIGHT).resize((120,140),NE)
    mk=Image.new('L',(66,130),0); ImageDraw.Draw(mk).rectangle([0,0,65,129],fill=255)
    refl=Image.new('RGBA',(66,130),(0,0,0,0)); refl.alpha_composite(rf.crop((10,5,76,135)),(0,0)); refl=tint(refl,(.8,.9,1)); 
    if 98.9<t<101.9: im.alpha_composite(refl,(40,128))
    if clean and int(t*8)%2==0: ImageDraw.Draw(im).point((int(bx-6),int(by+6)),fill=(255,255,255))
    return vig(im,.6)
def sc18(t,lt):  # Foxy encontra o gancho 102.4–108
    im=mirror_cab_bg(t); d=ImageDraw.Draw(im)
    fx=seg(t,[(102.4,-40),(103.2,165)]); st,bob=walk(t,2.6) if t<103.2 else (0,0)
    opening=ease((t-103.3)/.4)*(1-ease((t-104.4)/.3)) if t<104.7 else 0
    hook_taken=t>=104.2
    # Foxy
    hv=t>=105.0
    foxy_at(im,int(seg(t,[(102.4,-40),(103.2,158)])),402+int(bob),1.45,flip=False,eye='on',step=st,lean=int(2*math.sin(t*1.5)),tilt=int(seg(t,[(103.2,0),(104.4,-4),(105.4,0),(106.4,4),(107.6,0)])),hook=1 if 104.4<t<105.4 else 0,hv=hv)
    # armário atrás de Foxy
    draw_cab(im,ease((t-103.6)/.4) if t>=103.6 else 0,hook_in=(t<104.4))
    # Withered Chica à direita, flagrada, sorriso sem graça (sem mancha)
    freeze=cl((t-103.4)/.3); wx=72
    s=spr('wchica',arm=0,stain=False,jaw=int(3+3*(1 if 104.7<t<106.4 else 0)),tilt=int(seg(t,[(102.4,0),(104.7,0),(105.2,-6),(106.6,-6),(107.6,-3)])))
    put(im,s,wx,402,1.2,rot=(1.2*math.sin(t*30) if 103.4<t<104.4 else 0))
    # cupcake flutua sobre a cabeça quando ela é nomeada (106.66)
    if t>=106.6: d=ImageDraw.Draw(im); y=130-int(6*math.sin(t*5)); cupcake(d,72,y,2)
    if 102.64<t<104.7: title('A CULPADA',80,130,(255,255,255),12,ease((t-102.64)/.2)); title('ERA WITHERED',150,100,(255,214,64),12,ease((t-102.9)/.2)); title('CHICA!',225,160,(255,80,120),12,ease((t-103.4)/.2))
    if 103.45<t<103.6: im=ImageChops.offset(im,3,2)
    return vig(im,.5)
