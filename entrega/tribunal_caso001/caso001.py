import sys,os,math,random,zipfile; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work'); sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/juiz')
from lib import *
from pxfont import pxtext
from juiz import *
A='/tmp/claude-0/s/519464560504/scratchpad/juiz/caso001/'; os.makedirs(A,exist_ok=True)
up=lambda im,k=4: im.resize((im.width*k,im.height*k),Image.NEAREST)
T=lambda w,h: Image.new('RGBA',(w,h),(0,0,0,0))
def faixa(glace=False):          # faixa de aniversário no alto (camada frontal)
    f=T(270,56); d=ImageDraw.Draw(f)
    d.polygon([(0,0),(270,0),(270,38)]+[(270-i*9,38+(6 if i%2 else 0)) for i in range(1,31)]+[(0,38)],fill=(214,60,96),outline=(110,20,48))
    d.rectangle([0,0,270,6],fill=(240,214,90),outline=(150,120,30))
    d.rectangle([0,6,270,10],fill=(170,36,70))
    for i in range(0,270,18): d.polygon([(i,10),(i+9,10),(i+4,17)],fill=(255,240,160))              # bandeirolas
    pxtext(f,'FELIZ ANIVERSARIO',135,24,1,(255,246,200),out=(110,20,48))
    if glace:
        d.rectangle([196,36,202,44],fill=(252,200,224),outline=(200,120,160)); d.ellipse([194,42,204,50],fill=(252,200,224),outline=(200,120,160))
    return f
def gota(n=4):                   # gota de glacê em n quadros: forma, estica, cai, mancha
    f=Image.new('RGBA',(16*n,24),(0,0,0,0)); d=ImageDraw.Draw(f); P=(252,200,224); O=(200,120,160)
    d.rectangle([5,0,10,3],fill=P,outline=O)
    d.ellipse([16+5,2,16+10,9],fill=P,outline=O); d.rectangle([16+7,0,16+8,3],fill=P)
    d.ellipse([32+5,12,32+10,19],fill=P,outline=O); d.line([32+7,2,32+7,12],fill=P)
    d.ellipse([48+2,18,48+13,23],fill=P,outline=O)
    return f
def bolo():                      # bolo (3 andares com cereja) + suporte com fita
    b=T(70,76); d=ImageDraw.Draw(b)
    d.rectangle([8,64,62,72],fill=(190,150,70),outline=(90,60,20)); d.rectangle([4,70,66,75],fill=(150,110,40),outline=(90,60,20))   # suporte
    d.rectangle([14,46,56,64],fill=(250,214,230),outline=(150,80,110)); d.rectangle([14,46,56,52],fill=(255,240,248)); 
    d.rectangle([20,28,50,46],fill=(236,160,196),outline=(150,60,100)); d.rectangle([20,28,50,34],fill=(252,214,232))
    d.rectangle([26,12,44,28],fill=(252,200,224),outline=(150,60,100)); d.rectangle([26,12,44,18],fill=(255,240,248))
    for x in (18,30,42,54): d.ellipse([x-3,60,x+3,66],fill=(255,240,248),outline=(150,80,110))                                # gotas de cobertura
    d.ellipse([32,3,40,11],fill=(206,24,48),outline=(90,6,20)); d.point((34,5),fill=(255,170,170)); d.line([36,3,38,0],fill=(60,100,40))   # cereja
    return b
def fita(taut=False):            # fita decorativa em volta do suporte (com laço)
    f=T(70,30); d=ImageDraw.Draw(f)
    d.rectangle([4,6,66,12],fill=(60,120,220),outline=(20,50,130)); d.rectangle([4,6,66,8],fill=(120,170,250))
    d.polygon([(28,12),(40,12),(46,26),(34,20),(24,26)],fill=(60,120,220),outline=(20,50,130))
    if taut: d.line([66,9,69,9],fill=(20,50,130))
    return f
def baloes():                    # conjunto único de balões com cordões que se juntam num nó
    b=T(64,110); d=ImageDraw.Draw(b); cols=[(230,50,60),(60,110,230),(250,200,50),(80,190,90),(190,90,220)]
    pos=[(14,14),(32,8),(50,16),(22,32),(42,30)]
    for (x,y),c in zip(pos,cols):
        d.line([x,y+12,32,92],fill=(220,220,230)); d.ellipse([x-9,y-11,x+9,y+11],fill=c,outline=(30,20,40)); d.rectangle([x-4,y-7,x-2,y-4],fill=(255,255,255))
        d.polygon([(x-2,y+11),(x+2,y+11),(x,y+14)],fill=c)
    d.ellipse([29,90,35,96],fill=(180,180,190),outline=(60,60,70)); d.line([32,96,32,108],fill=(220,220,230))
    return b
def cordao(estado):              # 0 frouxo, 1 tensionado (desfiando), 2 arrebentado
    c=T(40,60); d=ImageDraw.Draw(c); C=(230,230,240)
    if estado==0: d.line([20,0,16,20,24,40,20,59],fill=C)
    if estado==1:
        d.line([20,0,20,59],fill=C)
        for y in (24,28,32,36): d.line([20,y,17+(y%3),y+3],fill=(250,250,255)); d.line([20,y,23-(y%3),y+3],fill=(250,250,255))
    if estado==2:
        d.line([20,0,18,22],fill=C); d.line([20,59,22,38],fill=C)
        for a in (-1,1): d.line([18,22,18+a*4,26],fill=C); d.line([22,38,22-a*4,34],fill=C)
        for p in ((8,28),(30,30),(14,34),(26,26)): d.point(p,fill=(255,255,255))
    return c
def creme():                     # blocos grandes de creme para o impacto
    c=T(120,60); d=ImageDraw.Draw(c); P=(252,200,224); O=(200,120,160); W=(255,240,248)
    d.ellipse([10,10,70,50],fill=P,outline=O); d.ellipse([20,14,50,30],fill=W)
    d.ellipse([60,4,110,44],fill=(236,160,196),outline=(150,60,100)); d.ellipse([70,10,96,24],fill=P)
    d.rectangle([26,40,34,58],fill=P,outline=O); d.rectangle([88,36,94,56],fill=P,outline=O)
    d.ellipse([46,2,58,12],fill=(206,24,48),outline=(90,6,20))                                       # cereja amassada
    return c
def txt(s,k,col,w,h=None):
    t=T(w,h or (7*k+8)); pxtext(t,s,w//2,(h or (7*k+8))//2+k,k,col,out=(20,6,6),shadow=(110,10,20)); return t
assets={'faixa_aniversario':faixa(),'faixa_com_glace':faixa(True),'gota_glace_4quadros':gota(),'bolo_com_cereja':bolo(),'fita_decorativa':fita(),'fita_tensionada':fita(True),
 'baloes_conjunto':baloes(),'cordao_frouxo':cordao(0),'cordao_tensionado':cordao(1),'cordao_arrebentado':cordao(2),'creme_impacto':creme(),
 'texto_caso001':txt('CASO 001',3,(255,255,255),150),'texto_bolo_sumiu':txt('O BOLO SUMIU',2,(255,214,64),150),'texto_onde_foi_parar':txt('ONDE FOI PARAR O BOLO?',2,(255,255,255),270),
 'texto_culpados':txt('CULPADOS!',4,(255,64,64),200),'texto_gravacao':txt('GRAVACAO',2,(255,70,70),100),'texto_quem_merece':txt('QUEM MERECE A MAIOR CULPA?',1,(255,255,255),270,24),
 'texto_foxy':txt('FOXY',4,(255,140,40),120),'texto_balloon_boy':txt('BALLOON BOY',2,(90,160,255),170),'texto_vote':txt('VOTE NOS COMENTARIOS',1,(255,214,64),200,22)}
for n,im in assets.items(): im.save(A+n+'.png'); up(im,4 if im.width<150 else 3).save(A+n+'_x4.png')
# poses dos réus (mesma escala do Freddy juiz)
fox=[spr('foxy',hook=h,jaw=6) for h in (0,1,2)]+[spr('foxy',hook=1,lean=-6,jaw=9,step=1)]
bbp=[spr('bb',arms=a,balloon=True) for a in ('hold','up','point','none')]
sheet=Image.new('RGBA',(8*150,210),(60,60,72,255))
for i,s in enumerate(fox+bbp): sheet.alpha_composite(s,(150*i+5,5))
up(sheet,2).save(A+'poses_foxy_bb.png')
for i,s in enumerate(fox): s.save(A+f'foxy_pose{i}.png')
for i,s in enumerate(bbp): s.save(A+f'bb_pose{i}.png')
# cena de prévia: tribunal + faixa + réus nas tribunas
def reu(im,x,s,k=.78):
    s=s.resize((int(140*k*NORM.get('foxy',1)),int(200*k*NORM.get('foxy',1))),Image.NEAREST); im.alpha_composite(s,(x-s.width//2,352-s.height))
def prev(show_bolo=False,glace=True):
    im=scene_juiz(martelo if False else neutro)
    reu(im,35,fox[0].transpose(Image.FLIP_LEFT_RIGHT)); reu(im,230,bbp[0])
    d=ImageDraw.Draw(im); draw=ImageDraw.Draw(im)
    # tribunas por cima dos corpos dos réus (cintura para baixo)
    im2=scene(bench=False); box=(0,288,270,380); 
    for x in (8,208): im.alpha_composite(im2.crop((x-4,288,x+62,380)),(x-4,288))
    im.alpha_composite(faixa(glace)); return im
prev().save(A+'previa_tribunal.png'); up(prev()).resize((540,960),Image.NEAREST).save(A+'prev_small.png')
print('ok')
