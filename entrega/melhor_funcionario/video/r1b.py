from r1 import *
import random
def vw(im,z,cx,cy,shake=(0,0)):
    """câmera: a TELA vai até o falante (pode passar da borda do cenário; o excedente repete a borda, mais escuro)"""
    cw,ch=W/z,H/z; x0=cx-cw/2+shake[0]/z; y0=cl(cy-ch/2,0,H-ch)+shake[1]/z
    pad=int(cw)+4
    if x0<0 or x0+cw>W:
        a=np.array(im.convert('RGBA')); a=np.pad(a,((0,0),(pad,pad),(0,0)),mode='edge').astype(float)
        k=np.ones(a.shape[1]); ramp=np.linspace(.78,.42,pad); k[:pad]=ramp[::-1]; k[-pad:]=ramp
        a[...,:3]*=k[None,:,None]; im=Image.fromarray(a.astype(np.uint8),'RGBA'); x0+=pad
    return im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((1080,1920),Image.NEAREST)
def stat(out,t,t0,dur,seed=0):
    if not (t0<=t<t0+dur): return
    rs=random.Random(int(t*30)+seed); a=np.array(out.convert('RGB')).astype(float)
    n=np.repeat(np.repeat(np.array([[rs.random() for _ in range(135)] for _ in range(240)])*255,8,0),8,1)[:1920,:1080,None]
    k=1-abs((t-t0)/dur*2-1)*.35; a=a*(1-k)+n*k
    for _ in range(4):
        y=rs.randrange(0,1880); h=rs.randrange(10,40); a[y:y+h]=a[y:y+h]*.5+120
    out.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'))
def note(out,t,t0,txt,col=(70,170,255),dur=.55,y=560):
    if not (t0<=t<t0+dur): return
    k=cl((t-t0)/.1); s=1+.6*(1-k)**2; a=1 if t<t0+dur-.12 else (t0+dur-t)/.12
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(250*s))
    d.text((540,y),txt,font=f,fill=(*col,int(255*a)),anchor='mm',stroke_width=10,stroke_fill=(8,20,50,int(255*a)))
    out.alpha_composite(L)
def flash(out,t,t0,dur=.12,col=(255,255,255)):
    if t0<=t<t0+dur: out.alpha_composite(Image.new('RGBA',(1080,1920),(*col,int(200*(1-(t-t0)/dur)))))
# ---------------------------------------------------------------- CAM 1
def salao(t):
    im=cam1_base().copy()
    # placa
    num=3 if t<1.35 else 0
    board(im,num,flash=(1.35<=t<1.6))
    gx=135+(14 if t>=10.5 else 0)*cl((t-10.4)/.4)
    inchair = (1.5<=t<5.6) or (5.6<=t<13.5) or (13.5<=t<34.5)
    ops=[]  # (fy, fn)
    A=lambda fy,fn: ops.append((fy,fn))
    trophy_in = 2.0<=t<13.5
    # ---------- posições dos quatro
    def pos():
        P={}
        sq=1.0
        if t<1.5: P['F']=(100,0);P['B']=(125,0);P['C']=(150,0);P['X']=(175,0)
        elif t<2.0:
            u=ease((t-1.5)/.45); jump=-math.sin(u*math.pi)*26
            P['F']=(lerp(100,40,u),jump);P['B']=(lerp(125,88,u),jump);P['C']=(lerp(150,182,u),jump);P['X']=(lerp(175,232,u),jump)
        else: P['F']=(40,0);P['B']=(88,0);P['C']=(182,0);P['X']=(232,0)
        if 6.6<=t<13.5:
            u=ease((t-6.6)/.6); P['F']=(lerp(40,105,u),0);P['B']=(lerp(88,62,u),0);P['C']=(lerp(182,200,u),0);P['X']=(lerp(232,245,u),0)
        if 8.5<=t<13.5:
            u=ease((t-8.5)/.5); P['X']=(lerp(245,150,u),0)
        if 10.2<=t: u=cl((t-10.2)/.55); P['X']=(lerp(150,340,u),-math.sin(u*math.pi)*60)
        return P
    P=pos()
    # ---------- cena 1 e 2: o grupo
    if t<13.5:
        if inchair and t>=1.5:
            A(FY-.5,lambda:(chair_high(im,gx,FY,S0),))
            A(FY,lambda:draw(im,'golden',gx,FY,S0,arm=(1 if 5.5<=t<6.6 or t>=2.0 and False else 0),jaw=0,crouch=0))
            if 2.0<=t<13.5: 
                lift=-6 if 5.5<=t<6.6 else 0; A(FY+1,lambda:trophy(im,gx+26,FY-98+lift,1.0,glow=1 if 5.5<=t<8 else 0))
        if t>=1.5: A(FY-2,lambda:chair_front(im,gx,FY,S0))
        kw={}
        for w,k in (('F','freddy'),('B','bonnie'),('C','chica'),('X','foxy')):
            x,dy=P[w]; fl=(w in 'CX')
            args={}
            if 2.0<=t<5.2: args=dict(arm=0)
            if 5.2<=t<5.7: args=dict(arm=1)             # aponta para o colega
            if w=='F' and 6.6<=t<7.3: args=dict(arm=2)
            if w=='B' and 10.0<=t<11.4: args=dict(arm=1,lean=4)
            if w=='X' and 8.5<=t<10.2: args=dict(arm=1)
            if w=='X' and t>=10.2: args=dict(arm=2)
            if w=='C' and 11.5<=t: args=dict(arm=0,tilt=3)
            rot=0;sq=1.0
            if w=='F' and 8.5<=t<10.0: rot=((t-8.5)*900)%360; 
            if w=='C' and 12.4<=t<13.4: sq=1+.04*math.sin((t-12.4)*22)
            if t<1.5: args=dict(tilt=-3,crouch=2)
            if t<2.0 and w in 'FB': fl=False
            yy=FY+dy-(0 if t>=1.5 else 0)
            def f(w=w,k=k,x=x,yy=yy,fl=fl,args=args,rot=rot,sq=sq):
                draw(im,k,x,yy,S0,flip=fl,rot=0 if rot==0 else 0,sq=sq,**args)
            A(yy,f)
        # rastro vermelho do Freddy girando
        # criança cruzando (0-1.3)
        if t<1.4:
            kx=lerp(-30,310,t/1.3); A(FY+8,lambda:drawkid(im,kx,FY+22,.8,mouth=3,arms=1,step=(3 if int(t*12)%2 else -3),eyes=1))
        # Chica olho: reflexo do troféu
        for fy,fn in sorted(ops,key=lambda o:o[0]): fn()
        if 12.0<=t<13.5:
            cx=P['C'][0]; trophy(im,cx-9,FY-.72*188+30*.72+2,.28,glow=0)
        return im
    return None
