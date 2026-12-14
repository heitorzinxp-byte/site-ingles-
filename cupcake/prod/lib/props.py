"""Objetos de cena reutilizáveis: cupcake, babador, arcade principal (com jogo e relógio), Chica com/sem babador, Bonnie de costas."""
from cupgfx import *
from pxfont import pxtext
def cupcake_k(d,x,y,k=1.0):
    """cupcake escalável (base em x,y)"""
    P=lambda dx,dy:(x+dx*k,y+dy*k); E=lambda x0,y0,x1,y1:[x+x0*k,y+y0*k,x+x1*k,y+y1*k]
    d.polygon([P(-7,0),P(7,0),P(5,-8),P(-5,-8)],fill=hx("#a8642a")); [d.line([P(o,0),P(o*.7,-8)],fill=hx("#7a4418")) for o in (-3,0,3)]
    d.ellipse(E(-8,-15,8,-6),fill=hx("#e8408a"),outline=hx("#a01a5a")); d.ellipse(E(-5.5,-21,5.5,-11),fill=hx("#f070a8"),outline=hx("#a01a5a")); d.ellipse(E(-3,-25,3,-19),fill=hx("#f58ab8"),outline=hx("#a01a5a"))
    for ox,oy in ((-3,-13),(3,-10),(-5,-9),(1,-19)): d.point(P(ox,oy),fill=hx("#fff"))
    d.line([P(0,-29),P(0,-24)],fill=hx("#f0e0a0"),width=max(1,int(k))); d.ellipse(E(-1,-33,1.2,-29),fill=hx("#ffb030"))
def bib(d,tl,tr,h=46,stain=1.0,sag=0,wet=0.0,txt=True):
    """babador branco 'LET'S EAT!!!' preso pelas pontas superiores tl/tr; stain=sujeira (0 limpo..1 muito suja); wet=umidade"""
    W_=max(10,tr[0]-tl[0]); mx=(tl[0]+tr[0])/2; top=(tl[1]+tr[1])/2; w2=W_/2
    pts=[tl,tr,(tr[0]-1,top+h*.64+sag),(mx+w2*.55,top+h*.9+sag*1.3),(mx,top+h+sag*1.5),(mx-w2*.55,top+h*.9+sag*1.3),(tl[0]+1,top+h*.64+sag)]
    sh=[(x+1,y+2) for x,y in pts]; d.polygon(sh,fill=hx("#6a6a76")); d.polygon(pts,fill=hx("#f2f2ee")); d.line(pts+[pts[0]],fill=hx("#9a9aa6"),width=1)
    d.line([(tl[0]+1,top+1),(tl[0]+W_*.12,top+h*.1)],fill=hx("#c8c8c4")); d.line([(tr[0]-1,top+1),(tr[0]-W_*.12,top+h*.1)],fill=hx("#ffffff"))
    import random; r=random.Random(7)
    if stain>.5:
        for (ax,ay,bx,by,col) in ((-.7,.7,-.1,.92,"#f070a8"),(.15,.74,.62,.94,"#e8408a"),(-.5,.72,-.2,.84,"#f58ab8"),(.3,.78,.5,.88,"#f58ab8")):
            d.ellipse([mx+w2*ax,top+h*ay*stain**.3,mx+w2*bx,top+h*by],fill=hx(col)); 
        d.ellipse([mx-w2*.12,top+h*.7,mx+w2*.1,top+h*.8],fill=hx("#38a8e8"))
    for i in range(int(18*stain)):   # cobertura e farelos (fora da faixa do texto)
        x=mx+(r.random()-.5)*W_*.86; y=top+h*(.68+r.random()*.22) if r.random()<.8 else top+h*(.03+r.random()*.05); col=r.choice(("#e8408a","#f070a8","#38a8e8","#e8c040","#a8642a","#a8642a")); sz=r.choice((1,1,2,3))
        d.rectangle([x,y,x+sz,y+(1 if sz<3 else 2)],fill=hx(col))
    if txt:
        base=(int(mx),int(top+h*.14)); tmp=Image.new("RGBA",(60,30),(0,0,0,0)); pxtext(tmp,"LET'S",30,8,1,(150,30,120),None,False); pxtext(tmp,"EAT!!!",30,19,1,(150,30,120),None,False)
        d._image.alpha_composite(tmp,(base[0]-30,base[1]-4))
    if wet>0: d.ellipse([mx-w2*.5*wet,top+h*.3,mx+w2*.4*wet,top+h*.8],fill=(120,150,190,70))
def chica_nobib(**k): return spr('chica',nobib=True,**k)
def chica_hold_bib(hl=(42,100),hr=(98,100),stain=1.0,wet=0.0,**k):
    """Chica segurando o babador pelas duas pontas (mãos hl/hr em coords do sprite)"""
    base=spr('chica',nobib=True,hands=(hl,hr),**k).copy(); d=ImageDraw.Draw(base)
    bib(d,(hl[0]+2,hl[1]-3),(hr[0]-2,hr[1]-3),h=46,stain=stain,sag=3,wet=wet)
    # mãos por cima do babador (segurando as pontas)
    for hh in (hl,hr): d.ellipse([hh[0]-6,hh[1]-6,hh[0]+6,hh[1]+5],fill=hx("#f4e070"),outline=hx("#8a7a10")); d.line([hh[0]-3,hh[1]-1,hh[0]+3,hh[1]-1],fill=hx("#8a7a10"))
    return base
def seg7(d,x,y,ch,k=1,col="#ff3030",off="#2a0808"):
    S={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg'}
    seg={'a':(1,0,5,1),'b':(5,1,6,5),'c':(5,6,6,10),'d':(1,10,5,11),'e':(0,6,1,10),'f':(0,1,1,5),'g':(1,5,5,6)}
    for s,(x0,y0,x1,y1) in seg.items(): d.rectangle([x+x0*k,y+y0*k,x+x1*k-(1 if k==1 else 0),y+y1*k-(1 if k==1 else 0)],fill=hx(col) if s in S[ch] else hx(off))
def seg7s(d,x,y,ch):
    """dígito 7 segmentos minúsculo (4x7)"""
    S={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg'}[ch]
    P={'a':[(1,0),(2,0)],'b':[(3,1),(3,2)],'c':[(3,4),(3,5)],'d':[(1,6),(2,6)],'e':[(0,4),(0,5)],'f':[(0,1),(0,2)],'g':[(1,3),(2,3)]}
    for k,pts in P.items():
        for px,py in pts: d.point((x+px,y+py),fill=hx("#d0301e") if k in S else hx("#2a0a0a"))
def arcade_main(clock="16:20",t=0,state="play",jx=0,press=0):
    """arcade grande (96x196): relógio digital no topo, marquee, tela com jogo, painel com manche e botões. Âncoras em ARC_A."""
    im=Image.new("RGBA",(96,196),(0,0,0,0)); d=ImageDraw.Draw(im); c=[hx("#14102c"),hx("#2e2260"),hx("#5a48a8")]
    d.polygon([(6,36),(90,36),(94,196),(2,196)],fill=c[1]); d.polygon([(2,36),(6,36),(2,196)],fill=c[2]); d.polygon([(90,36),(94,196),(88,196)],fill=c[0])   # corpo
    d.rectangle([8,34,88,40],fill=c[2]); d.polygon([(6,36),(12,10),(84,10),(90,36)],fill=c[1]); d.line([12,10,84,10],fill=c[2]); d.polygon([(12,10),(6,36),(10,36),(15,10)],fill=c[2])   # cabeçalho do gabinete
    box(d,34,16,62,26,[hx("#06060a"),hx("#0c0a10"),hx("#1e1c28")]); d.rectangle([36,18,60,24],fill=hx("#0e0406"))   # relógio discreto, integrado ao cabeçalho
    for ch,x in zip(clock.replace(":",""),(37,43,50,56)): seg7(d,x,18,ch,k=1,col="#c8281c",off="#220808") if False else None
    for ch,x in zip(clock.replace(":",""),(37,42,50,55)): seg7s(d,x,18,ch)
    d.point([(47,19),(47,22)],fill=hx("#c8281c"))
    # marquee luminosa
    box(d,12,42,84,54,[hx("#2a0a38"),hx("#7a1a8a"),hx("#c040d0")]); pxtext(im,"STAR RUN",48,48,1,(255,240,120),(60,10,70),False)
    [d.point((14+i*6,43),fill=hx("#fff6a0") if (i+t//6)%2 else hx("#a07830")) for i in range(12)]
    # moldura e tela
    box(d,12,58,84,128,[hx("#08060e"),hx("#1a1430"),hx("#3a2c64")]); sc=Image.new("RGBA",(68,62),(8,10,40,255)); s=ImageDraw.Draw(sc)
    if state=="lose":
        sc.paste((70,8,12,255),[0,0,68,62]); pxtext(sc,"GAME",34,22,2,(255,230,230),(120,0,0),False); pxtext(sc,"OVER",34,40,2,(255,230,230),(120,0,0),False)
        [s.point((x,y),fill=(110,20,24)) for x in range(0,68,2) for y in range(1,62,3)]
    else:
        [s.point(((i*29+t//2*0)%68,(i*17)%34),fill=(200,210,255)) for i in range(14)]
        s.rectangle([0,50,68,62],fill=(30,110,50)); s.rectangle([0,50,68,52],fill=(70,200,90))
        px=int(14+ 18*(1+math.sin(t*.09))/1 ); s.rectangle([px,38,px+6,48],fill=(240,240,250)); s.rectangle([px+1,34,px+2,38],fill=(240,240,250)); s.rectangle([px+4,34,px+5,38],fill=(240,240,250)); s.point([(px+1,41),(px+5,41)],fill=(220,30,40))
        for q in range(3):
            ox=(8+q*24+int(7*math.sin(t*.07+q)))%62; oy=(t*2+q*21)%46; s.rectangle([ox,oy,ox+5,oy+5],fill=((255,70,70),(255,200,60),(90,160,255))[q]); s.rectangle([ox+1,oy+1,ox+2,oy+2],fill=(255,255,255))
        pxtext(sc,"%04d"%(120+t//3*10),20,6,1,(255,255,120),None,False); [s.rectangle([50+i*6,3,53+i*6,6],fill=(240,40,70)) for i in range(3)]
    im.alpha_composite(sc,(14,60))
    d.rectangle([14,60,82,121],outline=hx("#000000")); d.line([15,61,81,61],fill=(255,255,255,40)); 
    # painel de comando inclinado: manche + botões
    d.polygon([(8,132),(88,132),(92,160),(4,160)],fill=hx("#3a2e78")); d.polygon([(8,132),(88,132),(86,136),(10,136)],fill=hx("#6c5ac0")); d.line([4,160,92,160],fill=hx("#14102c"),width=2)
    jxp=int(24+jx*5); d.line([(24,150),(jxp,142+ (0 if abs(jx)<.1 else 1))],fill=hx("#c0c0cc"),width=3); d.ellipse([jxp-5,134,jxp+5,144],fill=hx("#e83040"),outline=hx("#601018")); d.point((jxp-2,137),fill=hx("#fff"))
    d.ellipse([18,148,30,154],fill=hx("#14102c"))
    for i,(bx,col) in enumerate(((48,"#e83040"),(62,"#40c8f0"),(76,"#f0d040"))):
        dy=2 if (press>>i)&1 else 0; d.ellipse([bx-5,146+dy,bx+5,154+dy],fill=hx("#14102c")); d.ellipse([bx-5,143+dy,bx+5,151+dy],fill=hx(col),outline=hx("#000")); d.point((bx-2,145+dy),fill=hx("#fff"))
    # parte inferior: moedeira, alto-falante, faixas laterais e rodapé
    box(d,34,166,62,184,[hx("#08060e"),hx("#1a1430"),hx("#2e2260")]); d.rectangle([44,170,52,176],fill=hx("#e8c040")); d.line([46,172,50,172],fill=hx("#6a4a08")); [d.line([14,170+i*4,26,170+i*4],fill=hx("#14102c")) for i in range(4)]; [d.line([70,170+i*4,82,170+i*4],fill=hx("#14102c")) for i in range(4)]
    d.rectangle([2,186,94,196],fill=hx("#0a0818")); d.line([2,186,94,186],fill=hx("#3a2c64"))
    for y in range(66,184,12): d.line([4,y,4,y+5],fill=hx("#e04870")); d.line([92,y,92,y+5],fill=hx("#38a8e8"))
    return im
ARC_A={"stick":(24,142),"btn":((48,148),(62,148),(76,148)),"screen":(14,60,82,121),"clock":(10,6,86,34)}

def chica(stain=0.0,**k):
    """Chica com o babador novo (design final): peito liso + babador 'LET'S EAT!!!' preso ao pescoço. k = pose (step, lean, arm, eyes, jaw...)"""
    base=spr('chica',nobib=True,**k).copy(); d=ImageDraw.Draw(base); cx=70+k.get('lean',0); y0=k.get('crouch',0)
    d.line([cx-9,74+y0,cx-20,76+y0],fill=hx("#c8c8c4"),width=1); d.line([cx+9,74+y0,cx+20,76+y0],fill=hx("#c8c8c4"),width=1)   # alças no pescoço
    bib(d,(cx-21,76+y0),(cx+21,76+y0),h=44,stain=stain,sag=0); return base
