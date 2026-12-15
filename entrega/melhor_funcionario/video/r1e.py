from r1d import *
CZ=[(0,(1.2,150,340)),(1.5,(1.25,140,335)),(2.0,(1.6,135,335)),(3.1,(1.7,135,335)),(3.4,(3.4,185,308)),(4.3,(3.4,185,308)),(4.7,(1.2,135,285)),(5.5,(1.2,135,285)),(5.6,(1.6,135,330)),(6.6,(1.4,110,330)),(7.2,(3.2,105,345)),(7.9,(3.2,105,345)),(8.3,(1.4,135,335)),(10.0,(1.5,100,335)),(11.7,(1.4,150,335)),(12.0,(3.2,200,330)),(13.4,(3.0,200,330)),
(13.5,(1.8,135,300)),(16.0,(2.2,135,320)),(18.5,(1.8,135,310)),(23.9,(1.8,135,310)),(24.3,(2.8,135,300)),(25.8,(2.8,135,300)),(26.3,(1.8,135,310)),(29.0,(2.0,160,350)),(32.5,(2.2,160,350)),(33.0,(2.2,150,320)),(34.4,(2.2,150,320)),
(34.5,(1.3,190,350)),(36.0,(1.3,190,350)),(38.0,(1.0,135,240)),(43.4,(1.0,135,240)),(43.5,(1.3,150,290)),(45.0,(1.3,150,290)),(45.1,(1.2,135,300)),(47.0,(1.2,135,300)),(47.1,(1.4,170,300)),(50.4,(1.5,170,300)),(50.5,(1.2,135,320)),(52.5,(1.2,135,320))]
def solo(t):
    im=cam1_base().copy(); board(im,0); A=(FY,)
    chair_high(im,135,FY); chair_front(im,135,FY)
    d=ImageDraw.Draw(im); d.rectangle([120,FY-60,150,FY-50],fill=(110,70,36),outline=(50,30,14))      # prancheta na cadeira
    tl=0 if t<35.4 else (-3 if int(t*2)%2==0 else 3)
    draw(im,'freddy',190,FY,S0,tilt=tl,arm=2 if 36.0<=t<36.6 else 0,flip=(t>=35.4 and int(t*2)%2==1))
    return im
def fcount(t): return int(t*FPS)
def frame(t):
    cam=1; shake=(0,0)
    if t<13.5: im=salao(t)
    elif t<22.5: im=mesa(t)
    elif t<23.3: im=cam4s(t); cam=4
    elif t<34.5: im=mesa(t)
    elif t<36.6: im=solo(t)
    elif t<38.0: im=clipboard(t); cam=1
    elif t<39.5: im=tiptoe(t)
    elif t<41.0: im=hat_black(t)
    elif t<43.5: im=golden_face(t)
    elif t<45.0: cam=2; im=counter(t); sp_=gold(arm=1 if t<44.1 else 0); im.alpha_composite(sc(sp_,.86),(100,int(300-sc(sp_,.86).height*188/200))); im.alpha_composite(cam2_base().crop((0,262,W,342)),(0,262))
    elif t<47.0: cam=3; im=door(t); shake=(random.Random(int(t*30)).randint(-6,6),random.Random(int(t*30)+9).randint(-6,6)) if t<46.2 else (0,0)
    elif t<50.5:
        cam=2; im=counter(t); u=cl((t-47.0)/3.5)
        sp_=sc(gold(arm=0,tilt=1 if t>=47.5 else 0),.86); im.alpha_composite(sp_,(70,int(300-sp_.height*188/200)))
        draw(im,'freddy',205,300,.7,jaw=(0 if t<48.5 else 2) if False else (3 if t>=49.5 else 0),tilt=-3 if 47.6<=t<48.7 else 0)
        d=ImageDraw.Draw(im); d.rectangle([186,198,200,216],fill=(255,240,160),outline=(150,120,40)); pxtext(im,"10",193,207,1,(120,20,20))
        im.alpha_composite(cam2_base().crop((0,262,W,342)),(0,262))
        for i in range(int(u*12)):                           # multidão chegando
            bx=(i*47)%270; by=470-(i*13)%40; drawkid(im,bx,by,.9,mouth=3,arms=1,eyes=1,cap=(i%2==0))
    else:
        cam=2; tt=min(t,52.0); im=counter(tt); u=cl((tt-50.5)/1.5)
        for k,(w,x0) in enumerate((('freddy',150),('bonnie',190),('chica',230),('foxy',110))): draw(im,w,x0+int(math.sin(tt*25+k)*2),300,.62,jaw=8,arm=1)
        im.alpha_composite(cam2_base().crop((0,262,W,342)),(0,262))
        for i in range(10): drawkid(im,lerp(-60+i*30,260+i*10,u),lerp(330,280,math.sin(u*3))+(i%3)*10-30*math.sin(u*math.pi),1.1,mouth=3,arms=1,eyes=1,cap=(i%2==0))
    lab={1:'CAM 1 - SALAO',2:'CAM 2 - BALCAO',3:'CAM 3 - PORTA',4:'CAM 4 - CORREDOR'}[cam]
    # etiqueta da câmera só 0.5s depois de cada troca
    seg_starts=[0,13.5,22.5,23.3,34.5,43.5,45.0,47.0]
    show=any(0<=t-s<.5 for s in seg_starts) or t<.5
    im=cam_filter(im,t,lab if show else '',rec=True)
    z,cx,cy=K(t,CZ)
    sh=(random.Random(fcount(t)).uniform(-5,5),random.Random(fcount(t)+3).uniform(-5,5)) if 44.0<=t<45.0 or 45.0<=t<46.2 else (0,0)
    out=vw(im,z,cx,cy,sh).convert('RGBA')
    # overlays de tela
    for t0 in (1.5,13.5,22.5,23.3,34.5,35.0,45.0): stat(out,t,t0,.2,int(t0))
    flash(out,t,1.3,.18); flash(out,t,1.35,.12,(255,60,50)); flash(out,t,24.7,.12,(255,180,90)); flash(out,t,33.6,.2,(255,230,120)); flash(out,t,45.0,.15)
    if 14.5<=t<18.5: pass
    # sombra do medidor/placa: notas azuis e dourada
    note(out,t,18.0,"3"); note(out,t,22.0,"2"); note(out,t,25.2,"1"); note(out,t,33.6,"10",(255,215,80),.9)
    caption(out,t)
    if 51.4<=t:
        k=cl((t-51.4)/.3); L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f1=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',92)
        d.rounded_rectangle([40,780,1040,1130],26,fill=(10,6,16,int(220*k)),outline=(255,215,80,int(255*k)),width=6)
        d.text((540,870),"PARTE 2:",font=f1,fill=(255,215,80,int(255*k)),anchor='mm'); d.text((540,990),"QUEM CHORA",font=f1,fill=(255,255,255,int(255*k)),anchor='mm'); d.text((540,1085),"PRIMEIRO?",font=f1,fill=(255,255,255,int(255*k)),anchor='mm'); out.alpha_composite(L)
    # marca d'água
    d=ImageDraw.Draw(out); d.text((1060,1900),"heitorzinxp",font=TAGF,fill=(255,255,255,120),anchor='rd')
    return out
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='frames':
        ts=[float(a) for a in sys.argv[2:]]
        for t in ts: frame(t).convert('RGB').save(f'f_{t}.png')
    else:
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','v1.mp4']
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(int(TEND*FPS)): p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('ok')
