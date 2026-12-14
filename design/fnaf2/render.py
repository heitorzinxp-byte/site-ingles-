import json,math,random,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=270,480,30
BASE='/home/user/site-ingles-/design/'
NARR=BASE+'fnaf2/in/narr.mp3'
SF=BASE+'parte1/cupcake_design/audio_efeitos/'
words=json.load(open('/tmp/claude-0/s/246211619187/scratchpad/words.json'))
DUR=89.5
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fs=ImageFont.truetype(FB,7); fm=ImageFont.truetype(FB,10); fb=ImageFont.truetype(FB,40)
cap_f=ImageFont.truetype(FB,78)
def rect(d,x0,y0,x1,y1,c):d.rectangle([int(x0),int(y0),int(x1),int(y1)],fill=c)
def ell(d,x0,y0,x1,y1,c):d.ellipse([int(x0),int(y0),int(x1),int(y1)],fill=c)
def ln(d,p,q,c,w=2):d.line([int(p[0]),int(p[1]),int(q[0]),int(q[1])],fill=c,width=w)
def text(d,xy,s,f,c,anchor='mm'):d.text(xy,s,font=f,fill=c,anchor=anchor)
# ---------- characters (original designs) ----------
def limb(d,a,b,c,w=3):ln(d,a,b,c,w)
def walkphase(t,s=8):return math.sin(t*s)
def balloon_boy(d,x,y,t,walk=False,sil=None,arm=0,holdballoon=True):
    p=walkphase(t) if walk else 0; bob=abs(p)*2 if walk else math.sin(t*3)
    C=lambda c:sil or c
    for s in(-1,1):rect(d,x+s*4-2,y-12,x+s*4+2,y+(p*s*2 if walk else 0)*0,C((60,60,150)))
    rect(d,x-8,y-26-bob,x+8,y-10-bob,C((70,160,190)));
    for i in range(0,16,4):rect(d,x-8,y-26-bob+i,x+8,y-25-bob+i,C((230,230,240)))
    ell(d,x-11,y-48-bob,x+11,y-26-bob,C((245,215,180)))
    rect(d,x-11,y-45-bob,x+11,y-40-bob,C((200,40,50)));rect(d,x-11,y-44-bob,x+11,y-43-bob,C((240,240,240)));rect(d,x-4,y-51-bob,x+4,y-45-bob,C((200,40,50)))
    for s in(-4,4):ell(d,x+s-2,y-37-bob,x+s+2,y-32-bob,C((20,20,40)));ell(d,x+s-5*(s>0 or -1)-1,y-33-bob,x+s-5*(s>0 or -1)+1,y-31-bob,C((240,140,150)))
    ln(d,(x+8,y-22-bob),(x+14,y-20-bob-arm*4),C((245,215,180)),3)
    ln(d,(x-8,y-22-bob),(x-13,y-16-bob),C((245,215,180)),3)
    if holdballoon:
        bx,by=x+17,y-60-bob;ln(d,(x+14,y-20-bob-arm*4),(bx,by+9),C((200,200,200)),1);ell(d,bx-6,by-7,bx+6,by+9,C((230,60,70)))
def bunny(d,x,y,t,col,bow=(210,40,50),walk=False,face=True,worn=False,sil=None,arm=0,armr=0,lean=0):
    p=walkphase(t) if walk else 0;bob=abs(p)*2 if walk else math.sin(t*3)*.7
    C=lambda c:sil or c
    for s in(-1,1):rect(d,x+s*5-2,y-16,x+s*5+2,y,C(tuple(int(v*.8) for v in col)))
    rect(d,x-9+lean,y-34-bob,x+9+lean,y-14-bob,C(col))
    if worn:
        for i in range(3):ln(d,(x-6+lean,y-30-bob+i*5),(x+6+lean,y-30-bob+i*5),C((70,60,60)),1)
    else:rect(d,x-3+lean,y-34-bob,x+3+lean,y-31-bob,C(bow))
    ell(d,x-10+lean,y-54-bob,x+10+lean,y-32-bob,C(col))
    for s in(-6,4):rect(d,x+s+lean,y-76-bob,x+s+4+lean,y-52-bob,C(col))
    if worn:rect(d,x-6+lean,y-82-bob,x-2+lean,y-76-bob,C(col))
    if face:
        for s in(-5,3):ell(d,x+s+lean,y-46-bob,x+s+4+lean,y-41-bob,C((250,250,250)));ell(d,x+s+1+lean,y-45-bob,x+s+3+lean,y-42-bob,C((20,120,60)))
        ell(d,x-3+lean,y-40-bob,x+3+lean,y-36-bob,C((240,150,160)))
    else:ell(d,x-8+lean,y-52-bob,x+8+lean,y-34-bob,C((25,22,25)))
    ln(d,(x+9+lean,y-30-bob),(x+14+lean,y-22-bob-armr*8),C(col),3);ln(d,(x-9+lean,y-30-bob),(x-14+lean,y-22-bob-arm*8),C(col),3)
def chica(d,x,y,t,walk=False,arm=0):
    bob=math.sin(t*3)*.7;C=lambda c:c
    for s in(-1,1):rect(d,x+s*5-2,y-10,x+s*5+2,y,(240,150,30))
    ell(d,x-11,y-36-bob,x+11,y-9-bob,(250,215,40));rect(d,x-6,y-30-bob,x+6,y-14-bob,(250,250,250))
    ell(d,x-11,y-58-bob,x+11,y-34-bob,(250,215,40));rect(d,x-2,y-64-bob,x+2,y-58-bob,(250,215,40))
    for s in(-5,3):ell(d,x+s,y-50-bob,x+s+4,y-45-bob,(250,250,250));ell(d,x+s+1,y-49-bob,x+s+3,y-46-bob,(200,60,160))
    rect(d,x-4,y-44-bob,x+4,y-41-bob,(240,140,30))
    rect(d,x-9,y-67-bob,x+9,y-60-bob,(245,245,245));rect(d,x-6,y-72-bob,x+6,y-66-bob,(245,245,245))
    ln(d,(x+10,y-28-bob),(x+16,y-20-bob-arm*10),(250,215,40),3);ln(d,(x-10,y-28-bob),(x-15,y-18-bob),(250,215,40),3)
def bear(d,x,y,t,arm=0):
    bob=math.sin(t*3)*.7
    for s in(-1,1):rect(d,x+s*6-3,y-12,x+s*6+3,y,(110,70,40))
    ell(d,x-12,y-38-bob,x+12,y-10-bob,(140,90,50));ell(d,x-6,y-30-bob,x+6,y-14-bob,(215,170,120))
    ell(d,x-11,y-60-bob,x+11,y-36-bob,(140,90,50));ell(d,x-14,y-62-bob,x-8,y-56-bob,(140,90,50));ell(d,x+8,y-62-bob,x+14,y-56-bob,(140,90,50))
    for s in(-5,3):ell(d,x+s,y-52-bob,x+s+4,y-47-bob,(250,250,250));ell(d,x+s+1,y-51-bob,x+s+3,y-48-bob,(30,60,150))
    ell(d,x-4,y-46-bob,x+4,y-41-bob,(215,170,120));rect(d,x-2,y-45-bob,x+2,y-43-bob,(30,20,20))
    rect(d,x-10,y-63-bob,x+10,y-60-bob,(15,15,15));rect(d,x-6,y-74-bob,x+6,y-63-bob,(15,15,15));rect(d,x-3,y-38-bob,x+3,y-35-bob,(20,20,20))
    ln(d,(x+12,y-32-bob),(x+20,y-26-bob-arm*10),(140,90,50),4);ln(d,(x-12,y-32-bob),(x-18,y-22-bob),(140,90,50),4)
def mangle(d,x,y,t,sil=None,glow=False,sway=1.0,arms=None):
    C=lambda c:sil or c
    s=math.sin(t*2)*2*sway
    W_,P=(240,240,245),(240,130,170)
    ln(d,(x-4,y-14),(x-7,y),C((120,120,130)),2);ln(d,(x+4,y-14),(x+8,y-2),C((120,120,130)),2)
    rect(d,x-8,y-34,x+8,y-12,C(W_));rect(d,x-8,y-26,x+8,y-21,C(P));rect(d,x-3,y-34,x+3,y-12,C((130,130,140)))
    ln(d,(x+4,y-34),(x+16+s,y-52),C(W_),4)   # neck
    ell(d,x+8+s,y-62,x+28+s,y-46,C(W_));rect(d,x+22+s,y-56,x+34+s,y-50,C(W_));ell(d,x+10+s,y-50,x+20+s,y-45,C(P))
    ell(d,x+14+s,y-60,x+19+s,y-55,C((255,235,90) if glow else (30,30,40)))
    rect(d,x+10+s,y-68,x+14+s,y-62,C(W_));rect(d,x+18+s,y-68,x+22+s,y-62,C(P))
    ln(d,(x-4,y-34),(x-14,y-26),C(W_),3);ell(d,x-24,y-30,x-12,y-18,C(W_));ell(d,x-21,y-27,x-17,y-22,C((255,235,90) if glow else (30,30,40)))
    a=arms or [(x+8,y-28),(x+18,y-16)];ln(d,a[0],a[1],C(W_),3)
# ---------- backgrounds ----------
def cam_overlay(img,t,label,ts=None,noise=18):
    a=np.asarray(img).astype(np.float32);yy=np.arange(H)[:,None,None]
    a*=1-0.12*((yy%3)==0);a+=np.random.randint(-noise,noise,(H,W,1))
    xx=(np.arange(W)[None,:,None]-W/2)/W;yv=(np.arange(H)[:,None,None]-H/2)/H
    a*=1-0.9*(xx**2+yv**2);img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    d=ImageDraw.Draw(img);text(d,(6,8),label,fs,(230,230,230),'lm')
    if ts:text(d,(W-6,8),ts,fs,(230,230,230),'rm')
    if int(t*2)%2==0:ell(d,W-34,16,W-29,21,(220,30,30));text(d,(W-6,19),'REC',fs,(230,230,230),'rm')
    return img
def vgrad(d,y0,y1,c0,c1):
    for y in range(y0,y1):
        k=(y-y0)/max(1,y1-y0);rect(d,0,y,W,y,tuple(int(c0[i]+(c1[i]-c0[i])*k) for i in range(3)))
def room(d,wall,floor,gy=320):
    vgrad(d,0,gy,wall,tuple(int(v*.6) for v in wall));rect(d,0,gy,W,H,floor)
    for x in range(0,W,30):ln(d,(x,gy),(x-30+int(x*.3),H),tuple(int(v*.8) for v in floor),1)
def hall(d,t,pull=0,state='before',vent_lit=0.0,mangle_sil=None,mangle_show=False,glow=False):
    vgrad(d,0,320,(30,45,55),(18,28,34));rect(d,0,320,W,H,(22,26,30))
    rect(d,110,222,158,258,(10,12,16));
    for x in range(114,158,6):rect(d,x,224,x+1,256,(60,70,75))
    rect(d,106,218,162,222,(90,95,100));rect(d,106,258,162,262,(90,95,100))
    if mangle_show:
        mangle(d,128,265,t,sil=mangle_sil,glow=glow,sway=.4,arms=[(120,240),(112,244)])
        for x in range(114,158,6):rect(d,x,224,x+1,256,(60,70,75))
    rect(d,125,262,265,268,(110,80,50));rect(d,130,268,134,330,(70,50,35));rect(d,255,268,259,330,(70,50,35))
    bx=215-pull*60;pill=state!='taken'
    # string
    ln(d,(bx,252),(128,246),(210,200,170),1)
    rect(d,bx,240,bx+34,262,(220,180,40));rect(d,bx,240,bx+34,244,(190,150,30));text(d,(bx+17,254),'PILHAS',fs,(60,40,10))
    return bx
def balloon_room(d,t,fallen=True,hl=0):
    room(d,(120,70,130),(60,50,70),300)
    cols=[(230,60,70),(60,160,230),(250,210,50),(80,200,100),(240,130,200),(250,150,40)]
    for i,(bx,by) in enumerate([(30,70),(75,110),(120,60),(165,100),(210,65),(245,115),(100,150),(190,160)]):
        c=cols[i%6];ell(d,bx-12,by-15,bx+12,by+15,c);
        if not(i==6 and fallen):ln(d,(bx,by+15),(bx+(i%3-1)*4,250),(220,220,210),1)
    if fallen:ell(d,76,296,102,312,cols[0]);ell(d,80,299,86,303,(255,170,170))
    rect(d,0,300,W,H,(60,50,70))
def kitchen(d,t):
    room(d,(150,165,170),(60,60,65),300);
    for x in range(0,W,22):
        for y in range(0,200,22):
            if (x//22+y//22)%2:rect(d,x,y,x+21,y+21,(140,155,160))
    rect(d,0,215,W,230,(190,190,195));rect(d,0,230,W,330,(105,80,60));rect(d,10,20,100,50,(90,70,55));rect(d,170,20,260,50,(90,70,55))
    rect(d,200,195,240,215,(220,220,225))
def arcade_room(d,t,broken=True):
    room(d,(35,25,60),(30,25,40),320)
    rect(d,70,110,200,280,(40,50,120));rect(d,78,120,192,200,(10,12,20));rect(d,70,110,200,118,(90,60,160))
    text(d,(135,128),'STAR RUN',fs,(255,230,120))
    for i in range(6):
        px=88+(i*37+int(t*40))%95;ell(d,px,140+(i*13)%40,px+5,145+(i*13)%40,(120,230,255))
    rect(d,115,172,125,180,(255,100,100)) if int(t*3)%2 else None
    rect(d,70,200,200,235,(30,35,90))
    if broken:
        # broken 7-seg clock: segments missing/flicker
        rect(d,150,111,194,117,(5,5,8))
        for i in range(4):
            x=154+i*10
            if random.random()<.5:rect(d,x,112,x+5,112,(255,60,40))
            if random.random()<.4:rect(d,x,116,x+5,116,(255,60,40))
            rect(d,x,111,x,117,(255,60,40)) if random.random()<.3 else None
def secroom(d,t,hl=False):
    room(d,(30,40,45),(25,25,30),330);rect(d,10,240,260,260,(70,50,35))
    vids=[(15,40),(100,40),(185,40),(15,140),(100,140),(185,140)]
    for i,(x,y) in enumerate(vids):
        rect(d,x-2,y-2,x+77,y+82,(15,15,18));
        if i==2:  # party-room cam, balloon clue in plain sight
            rect(d,x,y,x+75,y+80,(90,55,100));
            for k,(bx,by) in enumerate([(14,18),(34,26),(54,14),(64,36),(24,42)]):
                ell(d,x+bx-5,y+by-6,x+bx+5,y+by+6,[(230,60,70),(60,160,230),(250,210,50),(80,200,100),(240,130,200)][k]);ln(d,(x+bx,y+by+6),(x+bx,y+60),(200,200,200),1)
            ell(d,x+46,y+66,x+58,y+76,(230,60,70)); 
        elif i==5:rect(d,x,y,x+75,y+80,(25,25,30));rect(d,x+25,y+30,x+50,y+60,(60,60,70))
        else:
            c=[(40,70,60),(55,60,50),(60,45,50),(45,50,70)][i%4];rect(d,x,y,x+75,y+80,c)
        text(d,(x+8,y+6),'CAM %02d'%(i+1),fs,(210,210,210),'lm')
def vent_room(d,t,glow=False):
    vgrad(d,0,H,(25,28,32),(15,16,20))
    rect(d,0,150,W,300,(70,75,82));rect(d,0,160,W,290,(35,38,44))
    for x in range(0,W,32):rect(d,x,150,x+3,300,(90,95,100))
    mangle(d,135,285,t,glow=glow,sway=.5)
# ---------- timeline ----------
S=[(0,5.0,'theft'),(5.0,12.6,'invest'),(12.6,13.9,'suspects'),(13.9,26.7,'kitchen'),(26.7,33.7,'arcade'),(33.7,37.7,'sec'),(37.7,42.3,'vent'),(42.3,52.3,'ask'),(52.3,60.6,'clue'),(60.6,67.3,'flash'),(67.3,72.8,'prep'),(72.8,80.2,'exec'),(80.2,DUR+1,'end')]
def scene(t):
    for a,b,n in S:
        if a<=t<b:return a,b,n
    return S[-1]
def frame(t):
    a,b,n=scene(t);lt=t-a;img=Image.new('RGB',(W,H));d=ImageDraw.Draw(img);cam=None
    if n in('theft','exec'):
        k=lt/(b-a)
        if n=='theft':
            pull=min(1,max(0,(k-.3)/.45));bx=hall(d,t,pull)
            sil=(25,45,110)
            rd=ImageDraw.Draw(img);mangle(rd,128,265,t,sil=sil,sway=.3,arms=[(122,240+ (1-pull)*0),(112,246)])
            hall(d,t,pull) if False else None
        else:
            pull=min(1,max(0,lt/2.0));grab=min(1,max(0,(lt-2.4)/1.2))
            glow=lt>0.3;bx=hall(d,t,min(pull*.75,.75),'taken' if grab>.9 else 'before',mangle_show=True,glow=glow)
            if lt>2.4:
                ex=bx-grab*0; ln(d,(128,246),(bx+4,248-grab*6),(240,240,245),3)
                for i in range(3):rect(d,bx+8+i*7,236-grab*10,bx+12+i*7,242-grab*10,(250,170,50))
        # box clipped into vent on theft
        cam=('CAM 04 CORREDOR','06:00:%02d'%(int(lt*3)%60))
        if n=='theft' and int(t*12)%23==0:img=img.transpose(Image.FLIP_LEFT_RIGHT) if random.random()<.1 else img
    elif n=='invest':
        room(d,(40,40,70),(25,25,40),320);rect(d,40,80,230,230,(10,12,16));rect(d,44,84,226,226,(30,45,55))
        k=(lt*.6)%1;rect(d,200-k*70,150,214-k*70,226,(25,45,110)) if 0 else None
        mini=Image.new('RGB',(W,H));md=ImageDraw.Draw(mini);hall(md,t,min(1,max(0,(lt%5-1)/2.5)))
        mi=mini.crop((100,200,270,330)).resize((180,138));img.paste(mi,(45,88))
        balloon_boy(d,135,320,t,arm=math.sin(t*4)>0)
    elif n=='suspects':
        room(d,(40,40,70),(25,25,40),320);i=int(lt/(b-a)*4)
        [lambda:bunny(d,135,300,t,(130,200,240),walk=0),lambda:bunny(d,135,300,t,(130,115,100),face=False,worn=True),lambda:bear(d,135,300,t),lambda:mangle(d,120,300,t)][min(3,i)]()
    elif n=='kitchen':
        kitchen(d,t);ph=lt/(b-a)
        flour=(lt%3)/3 if 3<lt<9 else 0
        chica(d,205,320,t,arm=math.sin(t*3)>0 if lt<6 else 1)
        bunny(d,95,320,t,(130,200,240),arm=math.sin(t*5)*.5+.5,armr=math.sin(t*5+1)*.5+.5)
        rect(d,60,252,125,262,(170,170,175));ell(d,70,238,115,260,(220,220,225))   # bowl
        if lt>3:
            for i in range(12):
                fx=75+(i*9+lt*13)%40;fy=240+((lt*50+i*17)%50);rect(d,fx,fy,fx+1,fy+1,(250,250,245))
        if lt>9:rect(d,50,245,130,262,(240,240,230))
        text(d,(135,150),'',fs,(0,0,0))
    elif n=='arcade':
        arcade_room(d,t);bunny(d,95,320,t,(150,140,125),face=False,worn=True,arm=math.sin(t*9)*.5+.5,armr=math.sin(t*7)*.5+.5,lean=0)
        bunny(d,185,320,t,(60,70,150),arm=math.sin(t*8)*.5+.5,armr=math.sin(t*6)*.5+.5)
        cam=('CAM 02 SALA DE JOGOS','')
    elif n=='sec':
        secroom(d,t);bear(d,135,330+0,t,arm=math.sin(t*4)>0)
        cam=('CAM 07 SEGURANÇA','')
    elif n=='vent':
        vent_room(d,t);cam=('CAM 05 VENTILAÇÃO','04:%02d'%(20+int(lt)))
    elif n=='ask':
        room(d,(40,40,70),(25,25,40),320)
        for i,c in enumerate([(130,200,240),(130,115,100),(140,90,50),(240,240,245)]):
            ell(d,20+i*60,70,60+i*60,110,c);rect(d,20+i*60,60,60+i*60,64,(15,15,15))
        balloon_boy(d,135,320,t,arm=math.sin(t*4)>0)
    elif n=='clue':
        k=min(1,lt/6.5);balloon_room(d,t,True);z=1+.35*k
        img=img.resize((int(W*z),int(H*z)),Image.NEAREST);ox=int((img.width-W)*.3);oy=int((img.height-H)*.62)
        img=img.crop((ox,oy,ox+W,oy+H));d=ImageDraw.Draw(img);cam=('CAM 07 SALA DE FESTAS','')
    elif n=='flash':
        room(d,(110,70,60),(70,50,45),320);tt=lt%2.2
        bx=-30+tt/2.2*330;balloon_boy(d,bx,320,t,walk=True)
        irr=min(1,lt/6);mangle(d,205,320,t,sway=1+irr*3)
        if tt>.9 and tt<1.6:text(d,(max(30,min(240,bx)),210),'HI! HELLO!',fm,(250,220,60))
        if lt>5.4:text(d,(205,175),'!',fb,(250,220,60))
    elif n=='prep':
        k=lt/(b-a)
        if k<.4:
            balloon_room(d,t,False);x=240-k/.4*140;mangle(d,x,320,t,sway=1.5)
            ell(d,72,296,98,312,(230,60,70)) if k>.3 else None
        else:
            hall(d,t,0);x=225-(k-.4)/.6*110;mangle(d,x,330,t,sway=1)
            ln(d,(215,252),(x,300),(210,200,170),1)
    elif n=='end':
        room(d,(40,40,70),(25,25,40),320)
        if lt<3.0:vent_room(d,t,True);cam=('CAM 05 VENTILAÇÃO','06:00:%02d'%(int(lt*5)));img=img
        else:
            balloon_boy(d,80,320,t,arm=math.sin(t*10)>0,holdballoon=True)
            mangle(d,195,320,t,sway=.6,arms=[(205,290),(190,282)]) ; 
            for i in range(3):rect(d,160+i*7,282,164+i*7,288,(250,170,50))
    img=img if cam is None else cam_overlay(img,t,*cam)
    if cam is None:img=cam_overlay(img,t,'',None,8)
    return img
# ---------- captions ----------
HL={'06:00','PILHAS','RESERVAS','MANGLE','TOY','BONNIE','FREDDY','CHICA','BARBANTE','CULPADA','WITHERED','HI,','HELLO,','LIKE,','SEM','CAIXA,'}
toks=[]
for w,s,e in words:
    w=w.upper()
    if w=='6':w='06:00'
    if w=='SEIS,':w='06:00'
    if w.startswith('-') and toks:toks[-1][0]+=w;toks[-1][2]=e;continue
    toks.append([w,s,e])
for tk in toks:
    if tk[0] in('3,','2,','1.'):tk[0]=tk[0]
chunks=[];cur=[]
for tk in toks:
    cur.append(tk)
    if len(cur)>=3 or tk[0][-1] in '.,?!' and len(cur)>=2 or tk[0][-1] in '.?!':chunks.append(cur);cur=[]
if cur:chunks.append(cur)
def draw_caps(big,t):
    d=ImageDraw.Draw(big)
    if 49.7<=t<52.4:
        n='3' if t<50.7 else '2' if t<51.8 else '1';k=(t-49.9)%1.0;sz=int(260-k*50)
        f=ImageFont.truetype(FB,max(150,sz));d.text((540,700),n,font=f,fill=(250,220,60),anchor='mm',stroke_width=10,stroke_fill=(20,10,10));return
    for i,c in enumerate(chunks):
        st=c[0][1];en=chunks[i+1][0][1]-0.02 if i+1<len(chunks) else c[-1][2]+.5
        if c[-1][2]+.35<en:en=c[-1][2]+.35
        if st<=t<en:
            if c[0][0].strip('.,?!') in('3','2','1'):return
            ws=[w[0] for w in c];full=' '.join(ws);tw=d.textlength(full,font=cap_f)
            sc=min(1,960/tw);f=ImageFont.truetype(FB,int(78*sc));tw=d.textlength(full,font=f)
            pop=min(1,(t-st)/.08);y=1420-int((1-pop)*18);x=540-tw/2
            for w,s0,e0 in c:
                col=(250,215,50) if w.strip('.,?!') in {h.strip('.,?!') for h in HL} else (255,255,255)
                d.text((x,y),w+' ',font=f,fill=col,anchor='lm',stroke_width=8,stroke_fill=(15,10,10));x+=d.textlength(w+' ',font=f)
            return
def post(img,t):
    big=img.resize((1080,1920),Image.NEAREST);d=ImageDraw.Draw(big)
    f=ImageFont.truetype(FB,30);d.text((1060,1890),'heitorzinxp',font=f,fill=(255,255,255,),anchor='rd') if False else None
    ov=Image.new('RGBA',big.size,(0,0,0,0));od=ImageDraw.Draw(ov);od.text((1050,1880),'heitorzinxp',font=f,fill=(255,255,255,110),anchor='rd')
    big=Image.alpha_composite(big.convert('RGBA'),ov).convert('RGB');draw_caps(big,t)
    if t>87.3:
        d=ImageDraw.Draw(big);d.text((540,520),'VOCÊ DESCOBRIU',font=ImageFont.truetype(FB,96),fill=(250,215,50),anchor='mm',stroke_width=8,stroke_fill=(15,10,10));d.text((640 if 0 else 540,630),'ANTES?',font=ImageFont.truetype(FB,150),fill=(255,255,255),anchor='mm',stroke_width=10,stroke_fill=(15,10,10))
    return big
if __name__=='__main__':
    out=sys.argv[1];T=float(sys.argv[2]) if len(sys.argv)>2 else DUR
    if out.endswith('.png'):post(frame(T),T).save(out);sys.exit()
    random.seed(1);np.random.seed(1)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)):p.stdin.write(post(frame(i/FPS),i/FPS).tobytes())
    p.stdin.close();p.wait()
