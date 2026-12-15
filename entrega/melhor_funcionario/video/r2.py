from s3 import *
from r1d import cam4s
FPS=30; TEND=52.5
CZ=[(0,(1.0,135,250)),(1.5,(1.05,135,255)),(2.0,(1.3,135,290)),(2.6,(1.6,135,330)),(3.1,(1.7,135,335)),(3.4,(3.4,185,308)),(4.3,(3.4,185,308)),(4.7,(1.2,135,285)),(5.5,(1.2,135,285)),(5.6,(1.6,135,330)),(6.6,(1.4,110,330)),(7.2,(3.2,60,345)),(7.9,(3.2,60,345)),(8.3,(1.4,135,335)),(10.0,(1.5,120,335)),(11.7,(1.4,150,335)),(12.0,(3.2,230,330)),(13.4,(3.0,230,330)),
(13.5,(1.5,150,285)),(23.9,(1.5,150,285)),(24.3,(1.9,185,275)),(25.8,(1.9,185,275)),(26.3,(1.5,150,285)),(29.0,(2.0,175,275)),(32.5,(2.0,175,275)),(33.0,(1.6,160,280)),(34.4,(1.6,160,280)),
(34.5,(1.3,190,350)),(36.0,(1.3,190,350)),(38.0,(1.0,135,240)),(43.4,(1.0,135,240)),(43.5,(1.3,150,290)),(44.0,(1.3,150,290)),(44.35,(1.25,135,120)),(45.0,(1.25,135,120)),(45.1,(1.2,135,300)),(47.0,(1.2,135,300)),(47.1,(1.5,150,300)),(50.4,(1.5,150,300)),(50.5,(1.0,135,240)),(52.5,(1.0,135,240))]
def note2(out,t,t0,txt,col=(70,170,255),glow=(8,20,50),dur=.65,x=830,y=500):
    if not (t0<=t<t0+dur): return
    k=cl((t-t0)/.1); s=1+.5*(1-k)**2; a=1 if t<t0+dur-.12 else (t0+dur-t)/.12
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(190*s))
    d.text((x,y),txt,font=f,fill=(*col,int(255*a)),anchor='mm',stroke_width=9,stroke_fill=(*glow,int(255*a))); out.alpha_composite(L)
def flash2(out,t,t0,dur,col,amax):
    if t0<=t<t0+dur: out.alpha_composite(Image.new('RGBA',(1080,1920),(*col,int(amax*(1-(t-t0)/dur)))))
def counter_scene(t):
    im=counter(t,lit=t>=44.1); d=ImageDraw.Draw(im)
    if t<45.0:
        sp=gold(arm=1); tx,ty=tip(sp,1); s2=.86*1.12; pr=1.5 if 44.0<=t<44.3 else 0
        x=135+(70-tx)*s2-6; fy=266+pr-ty*s2+188*s2*(188/188) 
        gdraw(im,x,fy,.86,sit=False,arm=1)
    else:
        gdraw(im,88,330,.86,sit=False,arm=0)
    return im
def counter2(t):
    im=counter(t,lit=True); gdraw(im,88,330,.86,sit=False,arm=0,tilt=1 if t>=47.5 else 0)
    fx,fy=172,330; draw(im,'freddy',fx,fy,.72,arm=2,tilt=3 if t<49.5 else 0,jaw=3 if t>=49.5 else 0)
    ox,oy,sp=pos('freddy',fx,fy,.72,arm=2); hx,hy=Hp('freddy',ox,oy,.72,(70,95))
    d=ImageDraw.Draw(im); d.rectangle([hx-10,hy-20,hx+10,hy+4],fill=(244,240,226),outline=(150,120,40)); pxtext(im,"10",hx,hy-8,1,(120,20,20))   # papel na mão, na altura do peito (erro 44)
    hand_paste(im,sp,ox,oy,.72,[(58,84,84,106)])
    im.alpha_composite(cam2_base().crop((0,262,W,342)),(0,262)) if False else None
    rows=[384,396,408,388,400,410]; tx=[225,195,160,130,105,210]
    for i in range(6):                                          # entram correndo pela lateral (erro 45)
        t0=47.6+i*.38; u=cl((t-t0)/.9)
        if t<t0: continue
        x=lerp(330,tx[i],ease(u)); step=(2 if int(t*14+i)%2 else -2) if u<1 else 0
        kidd(im,x,rows[i],1.0,v=i%5 if i else 0,mouth=3,arms=1,eyes=1,step=step,cap=(i not in (2,)),flip=True)
    return im
def frame(t):
    cam=1; shake=(0,0)
    if t<13.5: im=salao(t)
    elif t<22.5: im=mesa(t)
    elif t<23.3: im=cam4s(t); cam=4; mesa(t)
    elif t<34.5: im=mesa(t)
    elif t<36.6: im=solo(t)
    elif t<38.0: im=clipboard(t)
    elif t<39.3: im=tiptoe(t)
    elif t<40.4: im=shhh(t)
    elif t<41.0: im=hat_black(t)
    elif t<43.5: im=golden_face(t)
    elif t<45.0: cam=2; im=counter_scene(t)
    elif t<47.0: cam=3; im=door(t); shake=(random.Random(int(t*30)).randint(-6,6),random.Random(int(t*30)+9).randint(-6,6)) if t<46.2 else (0,0)
    elif t<50.5: cam=2; im=counter2(t)
    else: cam=2; im=final_scene(t)
    lab={1:'CAM 1 - SALAO',2:'CAM 2 - BALCAO',3:'CAM 3 - PORTA',4:'CAM 4 - CORREDOR'}[cam]
    seg_starts=[0,13.5,22.5,23.3,34.5,43.5,45.0,47.0,50.5]
    show=any(0<=t-s<.5 for s in seg_starts) or t<.5
    im=cam_filter(im,t,lab if show else '',rec=True)
    z,cx,cy=K(t,CZ)
    if 44.0<=t<44.35 : z,cx,cy=CZ[34][1]
    sh=(random.Random(int(t*30)).uniform(-5,5),random.Random(int(t*30)+3).uniform(-5,5)) if 45.0<=t<46.2 else (0,0)
    out=vw(im,z,cx,cy,sh).convert('RGBA')
    for t0 in (1.5,13.5,22.5,23.3,34.5,45.0): stat(out,t,t0,.2,int(t0*3))
    flash2(out,t,1.4,.14,(255,255,255),90); flash(out,t,24.7,.12,(255,180,90)); flash(out,t,33.6,.2,(255,230,120)); flash(out,t,45.0,.15)
    if 14.5<=t<34.5: hudmeter(out,MS.get('n',0),MS.get('blink',0),t)
    note2(out,t,18.0,"3"); note2(out,t,22.0,"2"); note2(out,t,25.2,"1"); note2(out,t,33.6,"10",(70,170,255),(255,210,80))
    caption(out,t)
    if 51.4<=t:
        k=cl((t-51.4)/.3); L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f1=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',118); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',104)
        d.rounded_rectangle([40,1170,1040,1680],30,fill=(10,6,16,int(232*k)),outline=(255,215,80,int(255*k)),width=7)
        d.text((540,1290),"PARTE 2:",font=f1,fill=(255,215,80,int(255*k)),anchor='mm'); d.text((540,1430),"QUEM CHORA",font=f2,fill=(255,255,255,int(255*k)),anchor='mm'); d.text((540,1560),"PRIMEIRO?",font=f2,fill=(255,255,255,int(255*k)),anchor='mm'); out.alpha_composite(L)
    d=ImageDraw.Draw(out); d.text((1060,1900),"heitorzinxp",font=TAGF,fill=(255,255,255,120),anchor='rd')
    return out
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='frames':
        for a in sys.argv[2:]: frame(float(a)).convert('RGB').save(f'g_{a}.png')
    else:
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','v2.mp4']
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(int(TEND*FPS)): p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('ok')
