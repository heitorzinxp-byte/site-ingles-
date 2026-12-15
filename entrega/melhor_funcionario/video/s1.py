from a2 import *
def board2(im,t,num=0):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=14,88,126,166
    d.rectangle([x0-2,y0-2,x1+2,y1+2],fill=(60,36,18)); d.rectangle([x0,y0,x1,y1],fill=(20,60,40),outline=(120,160,130))
    pxtext(im,"DIAS SEM CLIENTE",(x0+x1)//2,y0+8,1,(235,235,215)); pxtext(im,"CHORAR",(x0+x1)//2,y0+19,1,(235,235,215))
    sub=Image.new('RGBA',(x1-x0-4,y1-y0-30),(0,0,0,0)); cy=(y1-y0-30)//2+2; cx=sub.width//2
    def put(s,dy,col):
        if -40<dy<60: pxtext(sub,s,cx,cy+dy,5,col,out=(40,10,10))
    if t<1.0: put("3",0,(255,235,120))
    elif t<1.25: put("3",int((t-1.0)/.25*60),(255,200,100))
    if t>=1.2:
        u=min(1,(t-1.2)/.2); put("0",int(-(1-u)*60),(255,80,70) if t<1.6 else (255,235,120))
    im.alpha_composite(sub,(x0+2,y0+26))
def badge(im,x,y):
    d=ImageDraw.Draw(im); d.rectangle([x-19,y-7,x+19,y+7],fill=(244,240,226),outline=(120,100,80)); pxtext(im,"JERENTE",x,y+1,1,(200,30,30))
def eye_refl(im,cx,cy,s,t):
    sw=math.sin(t*3)*1.2
    for ex in (59,81):
        x=cx+(ex-70)*s-2*s+sw; y=cy+(37-100)*s*0+0
def salao(t):
    im=sal().copy(); board2(im,t)
    gx=135; ops=[]; A=lambda fy,fn: ops.append((fy,fn))
    # ---- posições (F,B,C,X)
    def P():
        if t<1.5: return dict(F=(100,0),B=(125,0),C=(150,0),X=(175,0))
        if t<2.0:
            u=ease((t-1.5)/.45); j=-math.sin(u*math.pi)*26
            return dict(F=(lerp(100,34,u),j),B=(lerp(125,84,u),j),C=(lerp(150,232,u),j),X=(lerp(175,250,u),j))
        p=dict(F=(34,0),B=(84,0),C=(232,0),X=(250,0))
        if t>=6.6:
            u=ease((t-6.6)/.6); p['F']=(lerp(34,56,u),lerp(0,10,u))
        if t>=8.5:
            u=ease((t-8.5)/.5); p['X']=(lerp(250,190,u),0)
        if t>=10.2:
            u=cl((t-10.2)/.55); p['X']=(lerp(190,340,u),-math.sin(u*math.pi)*60)
        return p
    p=P()
    # criança que foge chorando (0-1.4)  — variante própria, com lágrimas (erro 03)
    if t<1.4:
        kx=lerp(-30,310,t/1.3); A(FY+8,lambda:kidd(im,kx,FY+22,.8,v=1,mouth=3,arms=1,step=(3 if int(t*12)%2 else -3),eyes=1,tears=2,cap=True))
    if t>=1.5:
        A(FY-3,lambda:chair_high(im,gx,FY,S0)); A(FY-2,lambda:chair_front(im,gx,FY,S0))
        pose=1 if 5.5<=t<6.6 else 4
        def fG():
            tx,ty=gdraw(im,gx,FY,S0,sit=True,arm=pose,jaw=0)
            if 2.0<=t<13.5: G['tip']=(tx,ty)
        A(FY-1,fG)
    G={}
    # ---- os quatro
    for w,k in (('F','freddy'),('B','bonnie'),('C','chica'),('X','foxy')):
        x,dy=p[w]; args={}; yy=FY+dy; rot=0
        if t<1.5: args=dict(tilt=-3,crouch=2)
        elif 5.2<=t<5.7:
            args={'F':dict(arm=2),'B':dict(arm=1,tilt=3),'C':dict(arm=2,tilt=-3),'X':dict(hook=1,lean=3)}[w]
        if w=='F' and 6.6<=t<8.4: args=dict(arm=2)
        if w=='B' and 10.0<=t<11.5: args=dict(arm=1,lean=4)
        if w=='C' and t>=11.5: args=dict(arm=0,tilt=3)
        sq=1.0
        if w=='C' and 12.4<=t<13.4: sq=1+.04*math.sin((t-12.4)*22)
        def f(w=w,k=k,x=x,yy=yy,args=args,sq=sq):
            draw(im,k,x,yy,S0,sq=sq,**args)
            if w=='B' and 10.0<=t<11.5:                                   # guitarra nas mãos + mãos por cima (erro 11)
                ox,oy,sp=pos('bonnie',x,yy,S0,arm=1,lean=4)
                guitar(im,ox+72*S0,oy+108*S0,14+math.sin(t*45)*5,1.15)
                hand_paste(im,sp,ox,oy,S0,[(38,80,62,104),(84,80,108,104)])
            if w=='F' and 7.0<=t<8.4:
                ox,oy,sp=pos('freddy',x,yy,S0,arm=2); badge(im,ox+70*S0,oy+112*S0)      # crachá do JERENTE (erro 08)
            if w=='C' and 11.9<=t<13.5 and 'tip' in G:                     # reflexo do troféu só dentro dos olhos (erro 12)
                ox,oy,sp=pos('chica',x,yy,S0,arm=0,tilt=3); sw=math.sin(t*3)*1.0; d=ImageDraw.Draw(im)
                for ex in (60,82): 
                    px=ox+(ex-2)*S0+sw; py=oy+34*S0; d.rectangle([px,py,px+2.2*S0*1.5,py+2.4*S0*1.5],fill=(255,205,60)); d.point((px,py),fill=(255,250,200))
        A(yy+(2 if w=='X' else (1 if w=='F' else 0)),f)
    # troféu
    def fT():
        if t<2.0 or t>=13.5 or 'tip' not in G: return
        tx,ty=G['tip']; px,py=tx-3,ty-8
        if 8.9<=t<10.1:
            ox,oy,_=pos('foxy',p['X'][0],FY+p['X'][1],S0,hook=1); hx,hy=Hp('foxy',ox,oy,S0,(28,50))
            if t<9.3: u=ease((t-8.9)/.4); px,py=lerp(px,hx,u),lerp(py,hy,u)-math.sin(u*3.14)*12
            elif t<9.8: px,py=hx,hy+8
            else: u=ease((t-9.8)/.3); px,py=lerp(hx,px,u),lerp(hy+8,py,u)
        trophy(im,px,py,1.0,glow=1 if 5.5<=t<8 else 0)
    A(FY+3,fT)
    for fy,fn in sorted(ops,key=lambda o:o[0]): fn()
    # onda sonora da guitarra: sai da Bonnie e bate no Foxy (erro 11)
    if 10.0<=t<10.4:
        r=max(24,(t-10.0)*520); d=ImageDraw.Draw(im); gx0,gy0=84+16,FY-52
        for k in (0,1,2): d.arc([gx0-r+k*10-8,gy0-r*.6,gx0+r-k*10+8,gy0+r*.6],-35,35,fill=(255,255,255),width=2)
    return im
