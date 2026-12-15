import sys,os,math,random,zipfile; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work'); sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/juiz')
from lib import *
import juiz
from juiz import robe
from pxfont import pxtext
A='/tmp/claude-0/s/519464560504/scratchpad/juiz/expr/'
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

SK=(236,196,160)
def _circ_mask(size,c,r):
    m=Image.new('L',size,0); ImageDraw.Draw(m).ellipse([c[0]-r+1,c[1]-r+1,c[0]+r-1,c[1]+r-1],fill=255); return m
def bb_lid(s,c,r,p0,p1):                      # pálpebra: tudo acima da reta p0->p1 dentro do olho vira pele + linha preta
    m=_circ_mask(s.size,c,r); h=Image.new('L',s.size,0); ImageDraw.Draw(h).polygon([p0,p1,(p1[0],0),(p0[0],0)],fill=255)
    from PIL import ImageChops
    mm=ImageChops.multiply(m,h); s.paste(Image.new('RGBA',s.size,SK+(255,)),(0,0),mm)
    ln=Image.new('L',s.size,0); ImageDraw.Draw(ln).line([p0,p1],fill=255,width=2); ln=ImageChops.multiply(ln,_circ_mask(s.size,c,r+1)); s.paste(Image.new('RGBA',s.size,BK+(255,)),(0,0),ln)
def bb_pupils(s,dx,dy,small=False):
    d=ImageDraw.Draw(s)
    for c in ((59,60),(81,60)):
        d.ellipse([c[0]-6,c[1]-6,c[0]+6,c[1]+6],fill=(255,255,255))
        x,y=c[0]+dx,c[1]+dy; r=2 if small else 4
        d.ellipse([x-r,y-r,x+r,y+r],fill=(60,140,230)); d.rectangle([x-1,y-1,x+1,y+1],fill=(0,0,0))
def bb_mouth_clear(s):
    d=ImageDraw.Draw(s)
    for y in range(76,93):
        w=int(18*math.sqrt(max(0,1-((y-70)/24)**2))) if y<94 else 0
        d.line([71-w,y,71+w,y],fill=SK)
NOMOUTH=False
def bb_mouth(s,kind):
    if NOMOUTH: return
    bb_mouth_clear(s); d=ImageDraw.Draw(s)
    if kind=='grit':                                   # dentes cerrados, cantos para baixo
        d.rectangle([58,79,84,86],fill=(255,255,255),outline=BK); 
        for x in range(62,84,5): d.line([x,79,x,86],fill=(160,160,170))
        d.line([58,82,84,82],fill=(160,160,170)); d.line([56,86,58,88],fill=BK); d.line([84,86,86,88],fill=BK)
    elif kind=='press':                                # lábios apertados
        d.line([60,83,82,83],fill=BK,width=2)
        for k,x in enumerate((60,66,72,78,82)): d.point((x,81+(k%2)*4),fill=(200,110,110))
    elif kind=='wobble':
        pts=[(58,84),(63,82),(68,85),(74,82),(79,85),(84,83)]; d.line(pts,fill=BK,width=2)
    elif kind=='sneer':
        d.line([58,86,70,84,84,79],fill=BK,width=2); d.polygon([(76,80),(80,79),(78,83)],fill=(255,255,255),outline=BK)
    elif kind=='flat':
        d.line([62,83,80,83],fill=BK,width=2)
    elif kind=='evil':                                 # sorriso largo com presas
        d.chord([54,70,88,92],0,180,fill=(60,6,18),outline=BK)
        for x in range(58,86,6): d.polygon([(x,81),(x+4,81),(x+2,86)],fill=(255,255,255),outline=(180,180,190))
        d.line([54,81,54,78],fill=BK); d.line([88,81,88,78],fill=BK)
def bbx(name,s,f=0):
    d=ImageDraw.Draw(s); L=LM['bb']
    if name=='raiva':
        bb_lid(s,(59,60),10,(47,52),(69,62)); bb_lid(s,(81,60),10,(93,52),(71,62)); bb_mouth(s,'grit'); anger(d,98,50,2); steam(d,40,48,-1); steam(d,102,50)
    elif name=='medo':
        bb_pupils(s,0,0,True); sweat(d,100,52); sweat(d,40,60)
        for k in (-1,1): d.line([71+k*33,38,71+k*37,44],fill=(190,210,255)); d.line([71+k*35,50,71+k*39,56],fill=(190,210,255))
    elif name=='gritando':
        bb_lid(s,(59,60),10,(47,54),(69,61)); bb_lid(s,(81,60),10,(93,54),(71,61))
        for k in (-1,1):
            for j in range(3): d.line([71+k*(20+j*3),80+j*5,71+k*(32+j*5),78+j*8],fill=(255,255,255))
        anger(d,98,50,2)
    elif name=='alterado':
        bb_lid(s,(59,60),10,(47,50),(69,63)); bb_lid(s,(81,60),10,(93,55),(71,58)); anger(d,43,50,2); steam(d,102,50); pxtext(s,'!',104,40,1,(255,70,70))
        for (x,y) in ((47,72),(94,74)):
            for dy in (0,2,4): d.line([x-6,y+dy-4,x+6,y+dy-4],fill=(255,150,150))
    elif name=='tremendo':
        sweat(d,100,54)
        for k in (-1,1):
            for j in range(3): d.line([71+k*40,52+j*7,71+k*44,54+j*7],fill=(200,200,215)); d.line([71+k*43,50+j*7,71+k*47,52+j*7],fill=(200,200,215))
        bb_mouth(s,'wobble'); s2=Image.new('RGBA',s.size); s2.alpha_composite(s,([-2,2,-1][f%3],0)); return s2
    elif name=='coitado':
        bb_pupils(s,0,2); 
        for c in ((59,60),(81,60)): d.ellipse([c[0]-3,c[1]-2,c[0]-1,c[1]],fill=(255,255,255)); d.rectangle([c[0]+1,c[1]+3,c[0]+2,c[1]+4],fill=(255,255,255))
        bb_lid(s,(59,60),10,(47,60),(69,51)); bb_lid(s,(81,60),10,(93,60),(71,51)); bb_mouth(s,'wobble')
        for (x,y) in ((52,72),(88,72)): d.polygon([(x,y),(x+2,y+5),(x-2,y+5)],fill=(120,200,255),outline=(40,100,170)); d.ellipse([x-2,y+4,x+2,y+9],fill=(120,200,255),outline=(40,100,170))
    elif name=='revoltado':
        bb_lid(s,(59,60),10,(47,51),(69,63)); bb_lid(s,(81,60),10,(93,58),(71,57)); bb_mouth(s,'sneer'); anger(d,98,50,2); pxtext(s,'#!',36,40,1,(255,200,60))
    elif name=='arrogante':     # malandro: olhar de lado, pálpebras pesadas, sobrancelha direita 'levantada', sorriso de canto com dente de ouro
        bb_pupils(s,3,2); bb_lid(s,(59,60),10,(47,59),(69,59)); bb_lid(s,(81,60),10,(93,59),(71,54))
        if not NOMOUTH:
            bb_mouth_clear(s); d.line([60,83,70,86],fill=BK); d.line([70,86,84,80],fill=BK); d.line([84,80,86,78],fill=BK); d.line([60,83,58,82],fill=BK)
            d.rectangle([72,81,76,85],fill=(255,255,255),outline=BK); d.rectangle([73,82,75,84],fill=(255,205,40)); d.point([(73,82)],fill=(255,250,200))
        else: d.line([88,76,90,74],fill=BK)
        spark(d,98,46,(255,255,255)); d.line([44,52,52,56],fill=BK)
    elif name=='se_contendo':
        bb_lid(s,(59,60),10,(47,55),(69,60)); bb_lid(s,(81,60),10,(93,55),(71,60)); bb_mouth(s,'press'); sweat(d,100,54); anger(d,42,50,2)
    elif name=='vergonha':
        bb_pupils(s,-3,4); sweat(d,100,54); bb_mouth(s,'wobble'); pxtext(s,'...',100,86,1,(220,220,230))
        for (x,y) in ((47,74),(94,76)):
            d.ellipse([x-9,y-5,x+9,y+7],fill=(255,110,140)); 
    elif name=='disposicao':
        spark(d,45,50); spark(d,97,48,(255,255,255)); lines(d,71,34,5,6,30,(255,230,100)); pxtext(s,'!',104,42,1,(255,214,64))
    elif name=='malevolente':
        bb_lid(s,(59,60),10,(47,51),(69,62)); bb_lid(s,(81,60),10,(93,51),(71,62))
        for c in ((59,62),(81,62)): d.rectangle([c[0]-2,c[1]-2,c[0]+2,c[1]+2],fill=(230,20,30))
        bb_mouth(s,'evil')
        aura=Image.new('RGBA',s.size,(0,0,0,0)); ImageDraw.Draw(aura).ellipse([14,14,126,134],fill=(110,20,150,60)); out=Image.new('RGBA',s.size,(0,0,0,0)); out.alpha_composite(aura); out.alpha_composite(s); s=out
    elif name=='boca_fechada': bb_mouth(s,'flat')
    return s

def make(who,name,f=0,speak=None,arm=0,gz=(0,0)):
    """devolve sprite 140x200 com a expressão 'name' (f = quadro para animações: boca abrir/fechar, tremer)"""
    vis=None
    if isinstance(speak,tuple): vis=speak[1]; speak=1 if vis else 0     # viseme: 0 fechada,1 pequena,2 média,3 aberta
    normal=(who=='freddyn'); who='freddy' if normal else who
    L=LM[who]
    jaw=0;tilt=0;lean=0;cr=0;mouth='smile';dx=0;dy=0
    prm={}
    if name=='raiva':        jaw=3; lean=3
    if name=='defensivo':    jaw=3; tilt=-3; cr=2; lean=-1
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
    if name=='serio':        jaw=0; tilt=0; lean=1
    if speak is not None: jaw=(7 if who=='freddy' else 9) if speak else (0 if who=='freddy' else 2)
    if vis is not None and who in('freddy','foxy'): jaw=((0,2,4,7) if who=='freddy' else (2,4,6,9))[vis]
    if who=='freddy' and normal: s=spr('freddy',arm=arm,mic=False,jaw=jaw,tilt=tilt)
    elif who=='freddy': s=robe(arm,jaw=jaw,tilt=tilt)
    elif who=='foxy': s=spr('foxy',hook=arm,jaw=max(1,jaw),tilt=tilt,lean=lean,crouch=cr,eye='on')
    else:
        m={'smile':'smile'}; mo='open' if speak else 'smile' if speak is not None else 'open' if jaw>=6 else 'smile' if name in('disposicao','malevolente','arrogante') else 'o' if name in('medo',) else 'frown'
        if name in ('boca_fechada',): mo='frown'
        if name=='coitado': mo='o' if speak else 'frown'
        if vis is not None: mo=('frown' if name in('coitado','vergonha','medo') else 'smile','o','open','open')[vis]
        s=spr('bb',arms=('none','hold','up','point')[arm],mouth=mo,lean=lean)
    s=s.copy()
    if who=='bb':
        if gz!=(0,0): bb_pupils(s,gz[0],gz[1])
        global NOMOUTH; NOMOUTH=speak is not None
        try: return bbx(name,s,f)
        finally: NOMOUTH=False
    d=ImageDraw.Draw(s); (ex0,ey0),(ex1,ey1)=L['eyes']; mx,my=L['mouth']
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
    elif name=='serio':
        brow(d,ex0,ey0-9,2,13,3); brow(d,ex1,ey1-9,-2,13,3); lid(d,L,who,3)
    elif name=='malevolente':
        brow(d,ex0,ey0-9,4,13,3); brow(d,ex1,ey1-9,-4,13,3); lid(d,L,who,4); eyes_red(d,L,who)
        for k,(x0,x1) in enumerate(((mx-14,mx+14),)):
            d.line([x0,my-1,x1,my-1],fill=(150,20,40)); 
        for x in range(mx-12,mx+13,6): d.polygon([(x,my-1),(x+3,my-1),(x+1,my+3)],fill=(255,255,255))
        aura=Image.new('RGBA',s.size,(0,0,0,0)); ad=ImageDraw.Draw(aura); ad.ellipse([14,10,126,130],fill=(110,20,150,60)); out=Image.new('RGBA',s.size,(0,0,0,0)); out.alpha_composite(aura); out.alpha_composite(s); s=out
    return s
NAMES=['raiva','medo','gritando','boca_fechada','boca_aberta','alterado','tremendo','revoltado','se_contendo','vergonha','disposicao','malevolente']
