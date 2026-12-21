"""Boca V10 — desenhada DENTRO do rosto, medida pixel a pixel em cada sprite.
Freddy/Bonnie/Golden: cavidade dentro do focinho (dentes de cima ficam). Chica/Foxy: a mandíbula real desce.
Visemas: a e i o u m (+ nível 0-4 pela voz)."""
from PIL import Image,ImageDraw
DARK=(30,9,14,255); TONG=(190,72,88,255); WHITE=(244,240,226,255); LINE=(70,40,24,255)
# ---- cavidade no focinho: (x_esq,x_dir,y_topo,y_max, cor_do_focinho, cor_contorno)
CAV={'freddy':(56,82,60,72,(216,166,118,255),(88,52,28,255)),
     'bonnie':(57,83,51,62,(156,146,204,255),(60,44,104,255)),
     'gold':(56,82,60,72,(198,166,48,255),(60,46,6,255))}
H_A=[0,3,5,8,10]; H_E=[0,2,3,4,4]; H_I=[0,1,2,3,3]; H_O=[0,3,5,7,8]; H_U=[0,2,4,5,6]
def _cav(sp,who,sh,lv):
    xa,xb,yt,ym,fill,ol=CAV[who]; cx=(xa+xb)//2; maxh=ym-yt
    d=ImageDraw.Draw(sp)
    if sh=='m':                                  # lábios fechados: apaga os dentes e marca a boca
        d.rectangle([xa-1,yt-1,xb,yt+3],fill=fill); d.line([cx-9,yt+1,cx+9,yt+1],fill=ol,width=1)
        d.point((cx-10,yt),fill=ol); d.point((cx+10,yt),fill=ol); return
    hw,H={'a':(11,H_A),'e':(13,H_E),'i':(12,H_I),'o':(5,H_O),'u':(4,H_U)}[sh]
    h=min(maxh,H[min(4,lv)])
    if h<=0: return
    d.rectangle([xa-1,yt-1,xb,yt+maxh],fill=fill)               # apaga os dentes originais
    box=[cx-hw,yt,cx+hw,yt+h]
    if sh in 'ou':
        d.ellipse([box[0]-1,box[1]-1,box[2]+1,box[3]+1],fill=ol); d.ellipse(box,fill=DARK)
    else:
        d.rounded_rectangle([box[0]-1,box[1]-1,box[2]+1,box[3]+1],3,fill=ol); d.rounded_rectangle(box,2,fill=DARK)
        if h>=2:                                                # dentes de cima, com os vãos de sempre
            d.rectangle([box[0]+1,box[1],box[2]-1,box[1]+min(2,h-1)],fill=WHITE)
            for gx in range(box[0]+5,box[2]-2,5): d.line([gx,box[1],gx,box[1]+min(2,h-1)],fill=(150,140,120,255))
    if h>=6 and sh in 'aoe': d.ellipse([cx-hw+3,yt+h-3,cx+hw-3,yt+h+1],fill=TONG)
# ---- mandíbula real: (x_esq,x_dir,y_inicio_da_tira,y_fim_da_tira,dmax)
JAW={'chica':(59,82,59,65,5),'foxy':(57,83,67,74,6)}
BEAK_D=(150,70,16,255); BEAK_L=(236,150,50,255)
def _jaw(sp,who,sh,lv):
    xa,xb,ys,ye,dm=JAW[who]; cx=(xa+xb)//2
    d=ImageDraw.Draw(sp)
    if sh=='m':
        d.line([xa+3,ys,xb-3,ys],fill=DARK,width=1); return
    k={'a':1.0,'e':.55,'i':.4,'o':.8,'u':.6}[sh]; d_=max(0,min(dm,int(round([0,2,3.5,5,6][min(4,lv)]*k))))
    if d_<=0: return
    if who=='chica':                                   # bico: abre no lugar (sem peca solta) - interior escuro, dentes finos em cima, lingua embaixo
        yt=58; h=min(5,d_); x0=xa+3; x1=xb-3
        d.rectangle([x0,yt,x1,yt+h],fill=DARK)
        d.line([x0+1,yt-1,x1-1,yt-1],fill=BEAK_D)                       # labio de cima
        d.line([x0+1,yt+h+1,x1-1,yt+h+1],fill=BEAK_D)                   # labio de baixo
        d.line([x0,yt+h+2,x1,yt+h+2],fill=BEAK_L) if h>=3 else None
        d.point((x0-1,yt),fill=BEAK_D); d.point((x1+1,yt),fill=BEAK_D); d.point((x0-1,yt+h),fill=BEAK_D); d.point((x1+1,yt+h),fill=BEAK_D)
        for gx in range(x0+2,x1-1,4): d.rectangle([gx,yt,gx+1,yt],fill=WHITE)    # dentinhos de cima
        if h>=3: d.ellipse([cx-5,yt+h-2,cx+5,yt+h],fill=TONG)
        return
    strip=sp.crop((xa,ys,xb+1,ye+1)); d.rectangle([xa+2,ys,xb-2,ys+d_-1],fill=DARK)
    sp.alpha_composite(strip,(xa,ys+d_))
    d.line([xa+2,ys+d_+(ye-ys)+1,xb-2,ys+d_+(ye-ys)+1],fill=(60,12,10,255))                                  # contorno do queixo fecha embaixo
    if d_>=3: d.ellipse([cx-6,ys+d_-2,cx+5,ys+d_+1],fill=TONG)

def open_mouth(sp,who,lv):
    sh='a'
    if isinstance(lv,tuple): sh,lv=lv
    if who in CAV: need=(sh=='m') or lv>0
    elif who in JAW: need=(sh=='m') or lv>0
    else: return sp
    if not need: return sp
    sp=sp.copy()
    if who in CAV: _cav(sp,who,sh,lv)
    else: _jaw(sp,who,sh,lv)
    return sp
