import sys,os,math,random,zipfile; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work'); sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/juiz')
from lib import *
import juiz
from juiz import robe
from pxfont import pxtext
A='/tmp/claude-0/s/519464560504/scratchpad/juiz/expr/'; os.makedirs(A,exist_ok=True)
up=lambda im,k=4: im.resize((im.width*k,im.height*k),Image.NEAREST)
LM={'freddy':dict(eyes=((60,41),(80,41)),fur=(112,72,38),mouth=(70,64),ch=((51,53),(89,53)),top=30,r=6),
    'foxy':dict(eyes=((60,49),(80,49)),fur=(176,52,40),mouth=(70,66),ch=((52,58),(88,58)),top=30,r=6),
    'bb':dict(eyes=((55,62),(82,62)),fur=(236,196,160),mouth=(69,76),ch=((47,73),(91,73)),top=34,r=8)}
BK=(20,10,12)
def brow(d,x,y,ang,w=13,th=3,col=BK):                 # sobrancelha inclinada (ang: + = lado interno desce)
    dx=w/2; dy=ang
    for t in range(th): d.line([x-dx,y-dy+t,x+dx,y+dy+t],fill=col)
def lid(d,L,who,amount,side=(0,1)):
    if who=='bb': return                    # pálpebra superior cobrindo 'amount' px do olho
    r=LM[who]['r']; fur=LM[who]['fur']
    for i in side:
        x,y=L['eyes'][i]; d.rectangle([x-r,y-r-3,x+r,y-r-3+amount+0],fill=fur); d.line([x-r,y-r-3+amount,x+r,y-r-3+amount],fill=BK)
def sweat(d,x,y,big=1):
    c=(120,200,255); o=(40,100,170); d.polygon([(x,y-4*big),(x+3*big,y+1*big),(x-3*big,y+1*big)],fill=c,outline=o); d.ellipse([x-3*big,y,x+3*big,y+6*big],fill=c,outline=o)
def anger(d,x,y,s=1):                                   # símbolo de raiva
    r=(235,40,40)
    for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)):
        for a in range(3): d.line([x+dx*(1+a*s),y+dy*(4*s)-a, x+dx*(4*s),y+dy*(1+a*s)-a],fill=r)
    d.rectangle([x-1,y-1,x+1,y+1],fill=r)
def steam(d,x,y,flip=1):
    for i in range(3): d.ellipse([x+flip*i*5-4,y-i*7-3,x+flip*i*5+4,y-i*7+3],fill=(235,235,240),outline=(150,150,165))
def blush(d,L,col=(255,120,150)):
    for (x,y) in L['ch']:
        for dy in (0,2,4): d.line([x-6+dy//2,y+dy,x+6-dy//2,y+dy],fill=col)
def lines(d,x,y,n,L=7,spread=24,col=(255,255,255),ang0=-90):
    for i in range(n):
        a=math.radians(ang0-spread+2*spread*i/max(1,n-1)); d.line([x+math.cos(a)*10,y+math.sin(a)*10,x+math.cos(a)*(10+L),y+math.sin(a)*(10+L)],fill=col)
def spark(d,x,y,c=(255,240,120)):
    d.line([x-3,y,x+3,y],fill=c); d.line([x,y-3,x,y+3],fill=c); d.point((x,y),fill=(255,255,255))
def eyes_red(d,L,who):                                  # brilho vermelho/íris vermelha
    for (x,y) in L['eyes']:
        d.rectangle([x-2,y-2,x+2,y+2],fill=(230,20,30)); d.point((x,y),fill=(255,200,200))
def pupils_shift(d,L,dx,dy):
    for (x,y) in L['eyes']: d.rectangle([x-2+dx,y-2+dy,x+2+dx,y+2+dy],fill=(30,30,40))

def base(who,**kw):
    if who=='freddy': return robe(0,**kw) if False else None
def make(who,name,f=0):
    """devolve sprite 140x200 com a expressão 'name' (f = quadro para animações: boca abrir/fechar, tremer)"""
    L=LM[who]
    jaw=0;tilt=0;lean=0;cr=0;mouth='smile';dx=0;dy=0
    prm={}
    if name=='raiva':        jaw=3; lean=3
    if name=='medo':         jaw=4; tilt=-3; cr=2
    if name=='gritando':     jaw=7 if who=='freddy' else 9; tilt=-3; lean=-2
    if name=='boca_fechada': jaw=0
    if name=='boca_aberta':  jaw=7 if who=='freddy' else 9
    if name=='alterado':     jaw=6; tilt=3; lean=2
    if name=='tremendo':     jaw=2; dx=[-2,2,-1][f%3]
    if name=='revoltado':    jaw=4; tilt=3; lean=3
    if name=='se_contendo':  jaw=0; lean=1
    if name=='vergonha':     jaw=0; tilt=-4; cr=3
    if name=='disposicao':   jaw=3; lean=3
    if name=='malevolente':  jaw=5; tilt=2; lean=1
    if who=='freddy': s=robe(0,jaw=jaw,tilt=tilt) if True else None
    elif who=='foxy': s=spr('foxy',hook=0,jaw=max(1,jaw),tilt=tilt,lean=lean,crouch=cr,eye='on')
    else:
        m={'smile':'smile'}; mo='open' if jaw>=6 else 'smile' if name in('disposicao','malevolente') else 'o' if name in('medo',) else 'frown'
        if name in ('boca_fechada',): mo='frown'
        s=spr('bb',arms='none',mouth=mo,lean=lean)
    s=s.copy(); d=ImageDraw.Draw(s); (ex0,ey0),(ex1,ey1)=L['eyes']; mx,my=L['mouth']
    if name=='raiva':
        brow(d,ex0,ey0-9,3); brow(d,ex1,ey1-9,-3); lid(d,L,who,3); anger(d,L['ch'][1][0]+8,L['top']+4,2); steam(d,L['ch'][0][0]-10,L['top']+10,-1); steam(d,L['ch'][1][0]+10,L['top']+10)
    elif name=='medo':
        brow(d,ex0,ey0-10,-3); brow(d,ex1,ey1-10,3); sweat(d,L['ch'][1][0]+5,L['top']+8,1); sweat(d,L['ch'][0][0]-6,L['top']+16,1)
        for i in (0,1): x,y=L['eyes'][i]; d.rectangle([x-1,y-1,x+1,y+1],fill=(20,20,30))      # pupilas pequenas
        for k in (-1,1): d.line([mx+k*20,my-30,mx+k*24,my-24],fill=(180,200,255)); d.line([mx+k*22,my-20,mx+k*26,my-14],fill=(180,200,255))
    elif name=='gritando':
        brow(d,ex0,ey0-9,3); brow(d,ex1,ey1-9,-3)
        for k in (-1,1):
            for j in range(3): d.line([mx+k*(14+j*3),my+4+j*5,mx+k*(24+j*5),my+2+j*8],fill=(255,255,255))
        anger(d,L['ch'][1][0]+8,L['top']+4)
    elif name=='alterado':
        brow(d,ex0,ey0-11,4); brow(d,ex1,ey1-8,-1); anger(d,L['ch'][0][0]-4,L['top']+4); blush(d,L,(255,90,90)); steam(d,L['ch'][1][0]+10,L['top']+12)
        pxtext(s,'!',L['ch'][1][0]+14,L['top']-4,1,(255,70,70))
    elif name=='tremendo':
        brow(d,ex0,ey0-9,-1); brow(d,ex1,ey1-9,1); sweat(d,L['ch'][1][0]+6,L['top']+10,1)
        for k in (-1,1):
            for j in range(3): d.line([mx+k*30,my-22+j*7,mx+k*34,my-20+j*7],fill=(200,200,215)); d.line([mx+k*33,my-24+j*7,mx+k*37,my-22+j*7],fill=(200,200,215))
        s2=Image.new('RGBA',s.size); s2.alpha_composite(s,(dx,0)); s=s2
    elif name=='revoltado':
        brow(d,ex0,ey0-9,4); brow(d,ex1,ey1-11,-1); lid(d,L,who,4,side=(0,)); anger(d,L['ch'][1][0]+6,L['top']+6); pxtext(s,'#!',L['ch'][0][0]-10,L['top']-2,1,(255,200,60))
        d.line([mx-8,my+2,mx+8,my-2],fill=BK)                                                    # boca torta
    elif name=='se_contendo':
        brow(d,ex0,ey0-8,2); brow(d,ex1,ey1-8,-2); lid(d,L,who,4); sweat(d,L['ch'][1][0]+6,L['top']+12,1)
        d.line([mx-10,my,mx+10,my],fill=BK,width=2); anger(d,L['ch'][0][0]-6,L['top']+8,1)      # lábios apertados + veia
        for k in (-1,1): d.line([mx+k*22,my-2,mx+k*26,my+2],fill=(230,120,120)); d.line([mx+k*22,my+3,mx+k*26,my+7],fill=(230,120,120))
    elif name=='vergonha':
        brow(d,ex0,ey0-10,-2); brow(d,ex1,ey1-10,2); blush(d,L); pupils_shift(d,L,-2,2); sweat(d,L['ch'][1][0]+6,L['top']+10,1)
        pxtext(s,'...',mx+24,my+2,1,(220,220,230))
    elif name=='disposicao':
        brow(d,ex0,ey0-10,1); brow(d,ex1,ey1-10,-1); spark(d,ex0-6,ey0-6); spark(d,ex1+6,ey1-6,(255,255,255)); lines(d,mx,my-30,5,6,30,(255,230,100))
        pxtext(s,'!',L['ch'][1][0]+14,L['top']+2,1,(255,214,64))
    elif name=='malevolente':
        brow(d,ex0,ey0-9,4,13,3); brow(d,ex1,ey1-9,-4,13,3); lid(d,L,who,4); eyes_red(d,L,who)
        for k,(x0,x1) in enumerate(((mx-14,mx+14),)):
            d.line([x0,my-1,x1,my-1],fill=(150,20,40)); 
        for x in range(mx-12,mx+13,6): d.polygon([(x,my-1),(x+3,my-1),(x+1,my+3)],fill=(255,255,255))
        aura=Image.new('RGBA',s.size,(0,0,0,0)); ad=ImageDraw.Draw(aura); ad.ellipse([14,10,126,130],fill=(110,20,150,60)); out=Image.new('RGBA',s.size,(0,0,0,0)); out.alpha_composite(aura); out.alpha_composite(s); s=out
    return s
NAMES=['raiva','medo','gritando','boca_fechada','boca_aberta','alterado','tremendo','revoltado','se_contendo','vergonha','disposicao','malevolente']
sheet_w=6; 
for who in ('freddy','foxy','bb'):
    frames=[]
    for n in NAMES:
        if n=='tremendo':
            for f in range(3): im=make(who,n,f); im.save(A+f'{who}_tremendo_{f}.png'); 
            frames.append(make(who,n,0))
        else:
            im=make(who,n); im.save(A+f'{who}_{n}.png'); frames.append(im)
    sh=Image.new('RGBA',(sheet_w*300,2*340),(60,60,72,255))
    for i,im in enumerate(frames):
        sh.alpha_composite(im.crop((20,0,120,100)).resize((300,300),Image.NEAREST),(300*(i%6),340*(i//6)))
        pxtext(sh,NAMES[i].upper().replace('_',' '),300*(i%6)+150,340*(i//6)+322,2,(255,255,255))
    sh.save(A+f'folha_{who}.png')
print('ok')
