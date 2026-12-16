from a2 import *
def board2(im,t,num=0):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=14,88,126,166
    d.rectangle([x0-2,y0-2,x1+2,y1+2],fill=(60,36,18)); d.rectangle([x0,y0,x1,y1],fill=(20,60,40),outline=(120,160,130))
    pxtext(im,"DIAS SEM CLIENTE",(x0+x1)//2,y0+8,1,(235,235,215)); pxtext(im,"CHORAR",(x0+x1)//2,y0+19,1,(235,235,215))
    sub=Image.new('RGBA',(x1-x0-4,y1-y0-30),(0,0,0,0)); cy=(y1-y0-30)//2+2; cx=sub.width//2
    shk=(2 if int((t-1.1)*30)%2 else -2) if 1.1<=t<1.17 else 0                 # tremor de 2 quadros quando o 0 bate
    def put(s,dy,col,dx=0):
        if -40<dy<60: pxtext(sub,s,cx+dx,cy+dy,5,col,out=(40,10,10))
    if t<.8: put("3",0,(255,235,120))
    elif t<.95: put("3",int((t-.8)/.15*70),(255,200,100),int(math.sin((t-.8)*60)*3))        # o 3 gira e cai
    if t>=.95:
        u=min(1,(t-.95)/.15); put("0",int(-(1-u)*70),(255,80,70) if t<1.3 else (255,235,120),shk)   # o 0 despenca e bate
    im.alpha_composite(sub,(x0+2,y0+26))
def badge(im,x,y):
    d=ImageDraw.Draw(im); d.rectangle([x-19,y-7,x+19,y+7],fill=(244,240,226),outline=(120,100,80)); pxtext(im,"JERENTE",x,y+1,1,(200,30,30))
def eye_refl(im,cx,cy,s,t):
    sw=math.sin(t*3)*1.2
    for ex in (59,81):
        x=cx+(ex-70)*s-2*s+sw; y=cy+(37-100)*s*0+0
_GT={}
def gtip():
    if 'v' not in _GT:
        _GT['v']=gdraw(Image.new('RGBA',(W,H)),135,FY,S0,sit=True,arm=4,jaw=0)
    return _GT['v']
def salao(t):
    im=sal().copy(); board2(im,t)
    gx=135; ops=[]; A=lambda fy,fn: ops.append((fy,fn))
    GTX,GTY=gtip(); TRX,TRY=GTX-3,GTY-8
    XH=TRX+32*S0+3                                              # x do Foxy com a ponta do gancho sobre o troféu
    def P():
        if t<1.0: return dict(F=(44,0),B=(100,0),C=(158,0),X=(214,0))
        if t<1.6:
            u=ease((t-1.0)/.55); j=-math.sin(u*math.pi)*26
            return dict(F=(lerp(44,34,u),j),B=(lerp(100,80,u),j),C=(lerp(158,200,u),j),X=(lerp(214,250,u),j))
        p=dict(F=(34,0),B=(80,0),C=(200,0),X=(250,0))
        if t>=6.6:
            u=ease((t-6.6)/.25); p['B']=(lerp(80,64,u),0); p['F']=(lerp(34,30,u),0)    # Bonnie recua para a esquerda, longe do Golden (guia 05)
        if 8.0<=t<10.55:
            u1=ease((t-8.0)/.3); p['C']=(lerp(200,345,u1),0)                        # Chica sai do quadro ANTES de a câmera chegar no Foxy (guia 05)
        if t>=10.55:
            u1=ease((t-10.55)/.35); p['C']=(lerp(345,200,u1),0)
        if t>=8.5:
            u=ease((t-8.5)/.45); p['X']=(lerp(250,XH,u),0)
        if 9.3<=t<9.9:
            u=math.sin((t-9.3)/.6*math.pi); p['X']=(XH+7*u,0)                  # puxão no troféu
        if t>=10.2:
            u=cl((t-10.2)/.55); p['X']=(lerp(XH,345,u),-math.sin(u*math.pi)*60)
        return p
    p=P()
    if t<.72:
        kx=lerp(-30,300,min(1,t/.65)); A(FY+8,lambda:kidd(im,kx,FY+22,.8,v=1,tclip=False,mouth=3,arms=1,step=(3 if int(t*12)%2 else -3),eyes=1,tears=2,cap=True))
    if t>=1.5:
        A(FY-3,lambda:chair_high(im,gx,FY,S0)); A(FY-2,lambda:chair_front(im,gx,FY,S0))
        pose=1 if 5.5<=t<6.6 else 4
        def fG():
            tx,ty=gdraw(im,gx,FY,S0,sit=True,arm=pose,jaw=0)
            if 1.5<=t<13.5: G['tip']=(tx,ty)
        A(FY-1,fG)
    G={}
    point=4.95<=t<5.55
    for w,k in (('F','freddy'),('B','bonnie'),('C','chica'),('X','foxy')):
        x,dy=p[w]; args={}; yy=FY+dy
        if t<1.1: args=dict(tilt=-3,crouch=2)
        elif t<1.6 and False: pass
        elif 1.1<=t<1.5: args=dict(tilt=-5)                                   # olham para a placa (esquerda)
        elif 1.5<=t<2.0: args=dict(tilt={'F':5,'B':-5,'C':5,'X':-5}[w])      # depois um para o outro (Freddy-Bonnie, Chica-Foxy)
        elif point:
            args={'F':dict(tilt=4),'B':dict(tilt=-4),'C':dict(tilt=4),'X':dict(hook=1,lean=3)}[w]
        if w=='F' and 6.5<=t<8.4: args=dict(arm=2)                    # mão esquerda no próprio peito; braço esticado fica fora do quadro (espelhado)
        if w=='X' and 8.6<=t<10.2: args=dict(hook=0,lean=2)
        if w=='B' and 10.0<=t<11.3: args=dict(arm=1,lean=4)
        if w=='C' and t>=11.5: args=dict(arm=0,tilt=3)
        sq=1.0
        if w=='C' and 12.4<=t<13.4: sq=1+.04*math.sin((t-12.4)*22)
        flip=((w=='X') and not (8.45<=t<10.25)) or (w=='F' and 6.5<=t<8.4)
        def f(w=w,k=k,x=x,yy=yy,args=args,sq=sq,flip=flip):
            draw(im,k,x,yy,S0,sq=sq,flip=flip,**args)
            if w=='B' and 10.0<=t<11.3:                                    # guitarra nas mãos (mãos por cima)
                ox,oy,sp=pos('bonnie',x,yy,S0,arm=1,lean=4)
                guitar(im,ox+72*S0,oy+108*S0,14+math.sin(t*45)*5,1.15)
                hand_paste(im,sp,ox,oy,S0,[(38,80,62,104),(84,80,108,104)])
            if w=='C' and 11.9<=t<13.5:                                    # reflexo do troféu: fatia triangular dentro da pupila
                sqc=sq; sh=200*S0*sqc; oy2=yy-sh*(188/200); wf=1/sqc**.5; ox2=x-140*S0*wf/2; d=ImageDraw.Draw(im)
                for ex in (60,82):
                    px=ox2+ex*S0*wf; py=oy2+36*S0*sqc
                    d.polygon([(px-2,py-2),(px+2,py-2),(px,py+2.2)],fill=(255,205,60)); d.rectangle([px-.5,py-1,px+.5,py],fill=(210,40,30)); d.point((int(px-1),int(py-3)),fill=(255,255,255))
        A(yy+(2 if w=='X' else (1 if w=='F' else 0)),f)
        if w=='B':                                                         # guitarra: nas costas (pescoço acima do ombro) fora do solo
            def fgb(x=x,yy=yy):
                if 10.0<=t<11.3: return
                ox,oy,sp=pos('bonnie',x,yy,S0,arm=0); k=1.15
                if 9.8<=t<10.0: u=ease((t-9.8)/.2); guitar(im,lerp(ox+86*S0,ox+72*S0,u),lerp(oy+100*S0,oy+108*S0,u),lerp(58,14,u),k)
                elif 11.3<=t<11.5: u=ease((t-11.3)/.2); guitar(im,lerp(ox+72*S0,ox+86*S0,u),lerp(oy+108*S0,oy+100*S0,u),lerp(14,58,u),k)
                else: guitar_back(im,ox+86*S0,oy+100*S0,k)
            A(yy-.5,fgb)
    def fT():
        if t<1.5 or t>=13.5 or 'tip' not in G: return
        tx,ty=G['tip']; px,py=tx-3,ty-8
        if 8.9<=t<10.2:                                                    # gancho toca o troféu (brilho); a pegada fica na mão do Golden
            if 8.95<=t<9.3 or 9.3<=t<9.9:
                d=ImageDraw.Draw(im); gl=int(5*math.sin((t-8.95)*14)) ; d.polygon([(px+6,py-8-gl),(px+8,py-4),(px+12,py-4),(px+9,py-1),(px+10,py+3),(px+6,py+1),(px+2,py+3),(px+3,py-1),(px,py-4),(px+4,py-4)],fill=(255,255,200))
        trophy(im,px,py,1.0,glow=1 if 5.5<=t<8 else 0)
    A(FY+3,fT)
    for fy,fn in sorted(ops,key=lambda o:o[0]): fn()
    if 10.0<=t<10.4:                                                       # onda da guitarra até o Foxy
        r=max(24,(t-10.0)*520); d=ImageDraw.Draw(im); gx0,gy0=84+16,FY-52
        for k in (0,1,2): d.arc([gx0-r+k*10-8,gy0-r*.6,gx0+r-k*10+8,gy0+r*.6],-35,35,fill=(255,255,255),width=2)
    return im
