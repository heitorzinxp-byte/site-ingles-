from s3 import *
import warp,json
from r1d import cam4s
FPS=30; TEND=warp.TEND
CZ=[(0,(1.0,135,250)),(1.5,(1.0,135,250)),(3.0,(1.0,135,250)),(4.7,(1.12,128,258)),(5.5,(1.12,128,258)),(5.6,(1.6,135,330)),(6.6,(1.4,98,330)),(7.2,(3.2,46,352)),(7.9,(3.2,46,352)),(8.3,(1.4,135,335)),(10.0,(1.5,120,335)),(11.7,(1.4,150,335)),(12.0,(3.2,230,330)),(13.4,(3.0,230,330)),
(13.5,(1.5,150,285)),(18.8,(1.5,150,285)),(19.2,(1.5,150,250)),(23.4,(1.5,150,250)),(23.9,(1.5,150,285)),(24.3,(1.9,185,275)),(25.8,(1.9,185,275)),(26.3,(1.5,150,285)),(29.0,(2.0,175,275)),(31.5,(2.0,175,275)),(31.55,(3.2,205,258)),(31.95,(3.2,205,258)),(32.0,(2.0,175,275)),(32.5,(2.0,175,275)),(33.0,(1.6,160,280)),(34.4,(1.6,160,280)),
(34.5,(1.3,190,350)),(36.0,(1.3,190,350)),(36.55,(1.3,190,350)),(36.6,(1.0,135,240)),(43.4,(1.0,135,240)),(43.5,(1.3,150,290)),(44.0,(1.3,150,290)),(44.35,(1.25,135,120)),(45.0,(1.25,135,120)),(45.1,(1.2,135,300)),(47.0,(1.2,135,300)),(47.1,(1.5,150,300)),(50.4,(1.5,150,300)),(50.5,(1.0,135,240)),(52.5,(1.0,135,240))]
def note2(out,t,t0,txt,col=(70,170,255),glow=(8,20,50),dur=.65,x=905,y=250,size=130):
    if not (t0<=t<t0+dur): return
    k=cl((t-t0)/.1); s=1+.5*(1-k)**2; a=1 if t<t0+dur-.12 else (t0+dur-t)/.12
    L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(size*s))
    d.text((x,y),txt,font=f,fill=(*col,int(255*a)),anchor='mm',stroke_width=9,stroke_fill=(*glow,int(255*a))); out.alpha_composite(L)
def flash2(out,t,t0,dur,col,amax):
    if t0<=t<t0+dur: out.alpha_composite(Image.new('RGBA',(1080,1920),(*col,int(amax*(1-(t-t0)/dur)))))
def counter_scene(t):
    """43.5–45: Golden aperta o botão com o corpo parado (pés no piso xadrez); só o braço sobe e desce (guia 23)"""
    pr=43.65<=t<43.95
    im=counter(t,lit=t>=44.1,press=pr)
    gdraw(im,88,356,.86,sit=False,arm=(1 if pr else 4))
    return im
def counter2(t):
    """47–50.4: Freddy segura o papel 10 (inteiro, na altura do peito); crianças chegam em fila e param de costas (guias 20,34,35)"""
    im=counter(t,lit=True); gdraw(im,88,356,.86,sit=False,arm=0,tilt=1 if t>=47.5 else 0)
    fx,fy=172,350; draw(im,'freddy',fx,fy,.72,arm=2,tilt=3 if t<49.5 else 0,jaw=3 if t>=49.5 else 0)
    ox,oy,sp=pos('freddy',fx,fy,.72,arm=2); hx,hy=Hp('freddy',ox,oy,.72,(70,95))
    d=ImageDraw.Draw(im); pw,ph=26,30; px0,py0=hx-pw/2,hy-24
    d.rectangle([px0,py0,px0+pw,py0+ph],fill=(244,240,226),outline=(150,120,40)); pxtext(im,"10",int(hx),int(py0+ph/2),2,(120,20,20))
    hand_paste(im,sp,ox,oy,.72,[(60,95,82,106)])                                   # só os dedos seguram a borda de baixo
    spots=[(70,404,4),(100,392,3),(135,404,2),(170,392,1),(205,404,0)]
    for i,(sx,sy,v) in enumerate(spots):
        t0=47.6+i*.42; u=cl((t-t0)/.9)
        if t<t0: continue
        x=lerp(330,sx,ease(u))
        kidb(im,x,sy-(abs(math.sin(t*14+i))*3 if u<1 else 0),1.0,v=v)            # já entram de costas; o primeiro vai ao fundo, os outros param antes (guia 26)
    return im

_SEGB=None
def _seg_bounds():
    """limites naturais de plano (tempo novo): troca de cena + inicio/fim dos planos manuais"""
    global _SEGB
    if _SEGB is None:
        olds=[0,13.5,22.5,23.3,34.5,36.6,38.0,39.3,40.4,41.0,43.5,45.0,47.0,50.5]
        b=sorted(set([0.0]+[round(warp.new_of_old(o),3) for o in olds]+[s_['a'] for s_ in SHOTS]+[s_['b'] for s_ in SHOTS]+[warp.TEND]))
        _SEGB=b
    return _SEGB
_CUTS=None
def _cuts():
    global _CUTS
    if _CUTS is None:
        starts=sorted([c[0] for c in CAP])
        cuts=[]; b=_seg_bounds()
        for a,e in zip(b[:-1],b[1:]):
            mid=(a+e)/2; k,s_=_shot_at(mid)
            if s_ is not None: continue                     # plano manual já tem duração controlada
            lim=1.15 if a>=FINAL0 else 1.9
            n=int(math.ceil((e-a)/lim-1e-6))
            for q in range(1,n):
                ideal=a+(e-a)*q/n
                cand=[c for c in starts if abs(c-ideal)<=.35 and a+.5<c<e-.5]
                cuts.append(round(min(cand,key=lambda c:abs(c-ideal)) if cand else ideal,3))
        _CUTS=sorted(cuts)
    return _CUTS
FINAL0=999.0
def auto_cut(tn):
    """(índice do plano automático, variante 0=normal 1=fechado 2=aberto); segmentos naturais zeram a variante"""
    cs=_cuts(); b=_seg_bounds()
    n=sum(1 for c in cs if c<=tn)
    seg=max([x for x in b if x<=tn]+[0.0])
    k0=sum(1 for c in cs if seg<c<=tn)
    return (n,k0%3 if k0 else 0) if False else ((n,[0,1,2,1,2][k0%5] if k0 else 0))
def dolly(tn):
    for a_,b_,amt in ((5.4,8.2,.12),(12.8,15.1,.07),(17.3,19.3,.06),(26.8,29.0,.06),(61.5,66.3,.05)):
        a_,b_=warp.O13(a_),warp.O13(b_)
        if a_<=tn<b_: return 1+amt*ease((tn-a_)/(b_-a_))
    return 1.0
def _sh(a,b,cam,old=None,name=''): return dict(a=a,b=b,cam=cam,old=old,name=name)
T0=warp.M13(61.6,'G'); TF0=round(T0-.1,3)
SHOTS=[_sh(0,1.1,(1.0,135,250),name='gancho: placa 3, menino cruza, porta bate'),
 _sh(1.1,2.0,(1.35,135,290),name='gancho: o 3 cai e vira 0; os quatro olham'),
 _sh(2.0,2.95,(1.12,128,262),name='quatro funcionarios'),
 _sh(2.95,3.75,(2.4,168,322),name='um trofeu'),
 _sh(3.75,4.6,(2.4,135,296),name='uma regra: rosto dele'),
 _sh(4.6,6.32,('S','G',1.9,28),name='nao assustem o cliente ate a morte'),
 _sh(6.32,7.2,(1.0,135,250),name='quem merece?'),
 _sh(7.2,9.13,('S','F',1.7,28),name='Freddy: postura de gerente'),
 _sh(9.13,10.85,('S','F',2.5,22),name='Freddy: na Fazbear voce e familia'),
 _sh(10.85,12.45,('S','X',1.9,28),name='Foxy: postura nao entrega pedido'),
 _sh(12.45,13.89,('S','X',2.7,22),name='Foxy: velocidade entrega'),
 _sh(13.89,15.2,('S','B',2.1,28),name='Bonnie: trilha sonora'),
 _sh(15.2,16.3,('S','C',1.9,28),name='Chica: so quero que a crianca saia viva'),
 _sh(16.3,17.43,('S','C',2.8,20),name='Chica: pausa, rosto'),
 _sh(17.43,19.15,('S','C',2.2,24),name='Chica: e de barriga cheia')]
FIN=[(TF0,TF0+.7,(2.0,86,262),(47.0,47.7),'final: Golden de frente (Teste final)'),
 (TF0+.7,TF0+1.35,(1.5,185,330),(50.6,50.9),'final: os quatro com medo (todos juntos)'),
 (TF0+1.35,TF0+2.4,(1.6,110,372),(48.9,49.7),'final: os bones chegando (Se um sair chorando)'),
 (TF0+2.4,TF0+3.2,(3.1,86,228),(49.7,50.2),'final: close nos olhos (todos perdem)')]
_t=TF0+3.2
for i,(z_,x_,y_) in enumerate([(1.0,135,250),(1.8,190,330),(1.5,100,420),(2.2,200,350),(1.4,140,400),(1.0,135,250)]):
    SHOTS.append(_sh(round(_t,3),round(_t+1.15,3),(z_,x_,y_),(50.5+1.5*(i/6),50.5+1.5*((i+1)/6)),'multidao avanca %d'%(i+1))); _t+=1.15
for a_,b_,c_,o_,n_ in FIN: SHOTS.append(_sh(round(a_,3),round(b_,3),c_,o_,n_))
TFRZ=round(_t,3)
SHOTS.append(_sh(TFRZ,TFRZ+1.2,(1.0,135,250),(51.6,52.0),'congela no grito'))
SHOTS.append(_sh(TFRZ+1.2,TFRZ+2.4,(1.12,135,262),(52.0,52.5),'cartela da Parte 2'))
SHOTS.sort(key=lambda s_:s_['a'])
TEND_NEW=round(TFRZ+2.4,2); FINAL0=TF0
SHOTLOG={}        # tn(quadro) -> (id do plano, z, cx, cy, cena)
def _shot_at(tn):
    for k,s_ in enumerate(SHOTS):
        if s_['a']<=tn<s_['b']: return k,s_
    return None,None
def _old_for(tn):
    k,s_=_shot_at(tn)
    if s_ and s_.get('old'):
        o0,o1=s_['old']; u=(tn-s_['a'])/max(1e-6,s_['b']-s_['a']); return o0+(o1-o0)*u
    return warp.old_of_new(tn)
def frame_new(tn):
    warp.CUR['t']=tn; return frame(_old_for(tn),tn)
def frame(t,tn=None):
    tn=t if tn is None else tn
    cam=1; shake=(0,0); warp.POS.clear(); warp.CUR['t']=tn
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
    lab2=lab if show else ''
    PADX=100; _bases={1:sal,2:cam2_base,3:cam3_base,4:cam4_base}; _b=_bases[cam]()
    _w=Image.new('RGBA',(W+2*PADX,H)); _w.paste(_b.crop((0,0,PADX,H)).transpose(Image.FLIP_LEFT_RIGHT),(0,0)); _w.paste(_b.crop((W-PADX,0,W,H)).transpose(Image.FLIP_LEFT_RIGHT),(W+PADX,0)); _w.paste(im,(PADX,0))
    im=cam_filter(_w,tn,lab2,rec=True,ox=PADX)
    if lab2:                                                   # SALÃO / BALCÃO com til (guia 37)
        from pxfont import _mask
        w=_mask(lab2,1).shape[1]; st=70-w/2
        for i,ch in enumerate(lab2):
            if ch=='A' and lab2.endswith(('SALAO','BALCAO')) and i==len(lab2)-2:
                cx=int(st+(_mask(lab2[:i],1).shape[1]+1)+1.5)+PADX; dd=ImageDraw.Draw(im)
                for p in ((cx-2,4),(cx-1,3),(cx,4),(cx+1,5),(cx+2,4)): dd.point(p,fill=(235,235,235))
    if 38.0<=t<38.5:                                           # luz REC piscando maior (no lugar da bola do teto)
        dd=ImageDraw.Draw(im); r_=9 if int(t*10)%2==0 else 5; dd.ellipse([W-18-r_+PADX,12-r_,W-18+r_+PADX,12+r_],fill=(235,30,30))
    z,cx,cy=K(t,CZ); z*=dolly(tn)
    _sk,_ss=_shot_at(tn)
    _p=[tn-c[0] for c in CAP if 0<=tn-c[0]<.3]
    if _p: z*=1+.055*math.exp(-_p[0]/.09)*(1-_p[0]/.3)                 # soco de zoom no início de cada fala (ritmo)
    if cam in (1,2) and not (44.0<=t<44.35) and not (t<5.5):
        wa,wb,mx,sk=speaker(tn)
        if sk>0 and wa in warp.POS and wb in warp.POS:
            pa,pb=warp.POS[wa],warp.POS[wb]; px=pa[0]+(pb[0]-pa[0])*mx; py=pa[1]+(pb[1]-pa[1])*mx
            zt=max(1.85,z); z=z+(zt-z)*sk; cx=cx+(px-cx)*sk; cy=cy+((py+30)-cy)*sk
    sid=None
    if _ss is not None and _ss.get('cam'):
        _c=_ss['cam']
        if _c[0]=='S':
            z=_c[2]
            if _c[1] in warp.POS: cx,cy=warp.POS[_c[1]][0],warp.POS[_c[1]][1]+_c[3]
        else: z,cx,cy=_c
        sid=('M',_sk)
    else:
        cutk,var=auto_cut(tn)
        sid=('A',cutk)
        if var:
            sp_=None
            wa_,wb_,mx_,sk_=speaker(tn)
            if wa_ in warp.POS: sp_=warp.POS[wa_]
            if var==1:
                z=min(3.4,max(z,1.0)*1.38)
                if sp_: cx,cy=sp_[0],sp_[1]+30
            else: z=max(1.0,z*.78)
    SHOTLOG[round(tn*FPS)]=(sid,round(z,3),round(cx,1),round(cy,1),int(cam))
    if 14.5<=t<34.5 and warp.POS and False:                                    # faixa do alto livre para o medidor: nenhuma cabeça entra nela (guia 10)
        top=min(py-26 for px,py in warp.POS.values()); sy=(top-cy)*z*4+960
        if sy<340: cy-=(340-sy)/(z*4)
    sh=(random.Random(int(t*30)).uniform(-5,5),random.Random(int(t*30)+3).uniform(-5,5)) if 45.0<=t<46.2 else ((random.Random(int(t*30)).uniform(-6,6),random.Random(int(t*30)+3).uniform(-6,6)) if (.7<=t<.83 or 1.1<=t<1.17) else (0,0))
    out=vw(im,z,cx,cy,sh,ox=PADX).convert('RGBA')
    out=out.point(lambda v:min(255,int(255*((v/255)**.72)*1.06)) ) if False else out
    _lut=[min(255,int(255*((v/255)**.74)*1.07)) for v in range(256)]; out=Image.merge('RGBA',[c.point(_lut) for c in out.split()[:3]]+[out.split()[3]])    # clareia o vídeo (estava escuro demais)
    for t0 in (1.1,13.5,22.5,23.3,34.5,45.0): stat(out,t,t0,.2,int(t0*3))
    flash(out,t,33.6,.2,(255,230,120)); flash(out,t,45.0,.15); flash(out,t,.7,.1)
    if 14.5<=t<34.5: hudmeter(out,MS.get('n',0),MS.get('blink',0),t)
    note2(out,t,18.0,"3"); note2(out,t,22.0,"2"); note2(out,t,25.2,"1"); note2(out,t,33.6,"10",(70,170,255),(255,210,80),dur=.3,size=130)
    caption(out,tn); chapter(out,tn)
    if tn>=TFRZ:
        k=cl((tn-TFRZ)/.3); L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); f1=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',118); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',104)
        d.rounded_rectangle([40,1170,1040,1680],30,fill=(10,6,16,int(232*k)),outline=(255,215,80,int(255*k)),width=7)
        d.text((540,1290),"PARTE 2:",font=f1,fill=(255,215,80,int(255*k)),anchor='mm'); d.text((540,1430),"QUEM CHORA",font=f2,fill=(255,255,255,int(255*k)),anchor='mm'); d.text((540,1560),"PRIMEIRO?",font=f2,fill=(255,255,255,int(255*k)),anchor='mm'); out.alpha_composite(L)
    d=ImageDraw.Draw(out); d.text((1060,1900),"heitorzinxp",font=TAGF,fill=(255,255,255,120),anchor='rd')
    return out
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='frames':
        for a in sys.argv[2:]: frame_new(float(a)).convert('RGB').save(f'g_{a}.png')
    else:
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','v15.mp4']
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(int(TEND_NEW*FPS)): p.stdin.write(frame_new(i/FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); json.dump({str(k):[list(v[0]) if isinstance(v[0],tuple) else v[0]]+list(v[1:]) for k,v in SHOTLOG.items()},open('shotlog14.json','w')); print('ok')
