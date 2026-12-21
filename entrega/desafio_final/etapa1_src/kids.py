import math
from PIL import Image,ImageDraw
VARS=[dict(cap=((200,50,50),(130,28,30)),shirt=((60,150,200),(36,100,150)),skin=((240,196,156),(214,160,120))),
      dict(cap=((60,160,80),(34,104,50)),shirt=((250,150,50),(190,100,30)),skin=((236,190,150),(206,150,110))),
      dict(cap=((240,200,50),(180,140,20)),shirt=((170,90,200),(116,56,146)),skin=((200,150,110),(160,110,76))),
      dict(cap=((70,120,220),(40,76,150)),shirt=((220,70,90),(150,40,60)),skin=((242,200,164),(216,166,126))),
      dict(hat=((230,80,140),(150,40,90)),shirt=((90,190,120),(50,130,76)),skin=((236,190,150),(206,150,110))),
      dict(hat=((70,150,230),(40,96,160)),shirt=((240,200,70),(190,150,30)),skin=((190,140,100),(150,100,70)))]
_C={}
def sprite(v,mood='smile',blink=False,arms='down'):
    key=(v,mood,blink,arms)
    if key in _C: return _C[key]
    V=VARS[v%len(VARS)]; W,H=22,44; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    sk,sh=V['skin']; s1,s2=V['shirt']; OL=(40,24,24,255); R=lambda a,b,c,e,col: d.rectangle([a,b,c,e],fill=col+(255,) if len(col)==3 else col)
    ox=1; y0=8                                                     # tudo desenhado com margem; cabeca topo em y0
    R(ox+4,y0+20,ox+15,y0+35,s1); R(ox+3,y0+19,ox+16,y0+22,s1); R(ox+4,y0+30,ox+15,y0+35,s2)      # tronco + ombros
    R(ox+8,y0+17,ox+11,y0+20,sh)                                                                    # pescoco
    if arms=='down':
        R(ox+0,y0+20,ox+3,y0+33,s1); R(ox+16,y0+20,ox+19,y0+33,s1); R(ox+0,y0+33,ox+3,y0+35,sk); R(ox+16,y0+33,ox+19,y0+35,sk)
    elif arms=='cheer':
        R(ox+0,y0+4,ox+2,y0+21,s1); R(ox+17,y0+4,ox+19,y0+21,s1); R(ox-1,y0+1,ox+3,y0+5,sk); R(ox+16,y0+1,ox+20,y0+5,sk)
    elif arms=='up1':
        R(ox+0,y0+20,ox+3,y0+33,s1); R(ox+16,y0+4,ox+18,y0+21,s1); R(ox+15,y0+0,ox+19,y0+4,sk); R(ox+0,y0+33,ox+3,y0+35,sk)
    elif arms=='ears':
        R(ox+0,y0+13,ox+2,y0+21,s1); R(ox+17,y0+13,ox+19,y0+21,s1); R(ox+1,y0+8,ox+4,y0+14,sk); R(ox+15,y0+8,ox+18,y0+14,sk)
    R(ox+4,y0+3,ox+15,y0+17,sk); R(ox+3,y0+5,ox+16,y0+15,sk); R(ox+4,y0+15,ox+15,y0+17,sh) if False else None         # cabeca
    R(ox+3,y0+8,ox+3,y0+11,sh); R(ox+16,y0+8,ox+16,y0+11,sh)                                                         # orelhas
    if 'cap' in V:
        c1,c2=V['cap']; R(ox+4,y0+0,ox+15,y0+5,c1); R(ox+3,y0+2,ox+16,y0+5,c1); R(ox+12,y0+4,ox+20,y0+6,c2); R(ox+9,y0-1,ox+10,y0,c2)
    else:
        c1,c2=V['hat']; d.polygon([(ox+5,y0+3),(ox+14,y0+3),(ox+10,y0-9),(ox+9,y0-9)],fill=c1); R(ox+5,y0+2,ox+14,y0+3,c1); R(ox+8,y0-7,ox+9,y0-5,(255,255,255)); R(ox+9,y0-11,ox+10,y0-10,(255,255,255))
        d.line([ox+4,y0+3,ox+3,y0+15],fill=(120,120,135,255)); d.line([ox+15,y0+3,ox+16,y0+15],fill=(120,120,135,255)); d.line([ox+5,y0+17,ox+14,y0+17],fill=(120,120,135,255))     # elastico preso no queixo
    ex=ox+5; ey=y0+8                                                                                   # olhos
    for k in (0,1):
        x=ox+5+k*6
        if mood=='scare': R(x-1,ey-1,x+2,ey+3,(255,255,255)); R(x,ey,x+1,ey+2,(0,0,0))
        elif blink: R(x,ey+1,x+1,ey+1,(30,20,20))
        else: R(x,ey,x+1,ey+1,(20,14,16)); R(x,ey,x,ey,(255,255,255))
    R(ox+4,y0+11,ox+5,y0+11,(246,150,150)); R(ox+14,y0+11,ox+15,y0+11,(246,150,150))
    mx,my=ox+9,y0+13                                                                                   # boca: ponto fixo
    if mood=='smile': R(mx-1,my,mx+2,my,(120,40,40)); R(mx-2,my-1,mx-2,my-1,(120,40,40)); R(mx+3,my-1,mx+3,my-1,(120,40,40))
    elif mood=='happy': R(mx-1,my-1,mx+2,my+1,(60,16,20)); R(mx,my+1,mx+1,my+1,(230,100,110))
    elif mood=='shout': R(mx-1,my-1,mx+1,my+1,(60,16,20)); R(mx-1,my+1,mx+1,my+1,(60,16,20)); R(mx,my+1,mx,my+1,(230,100,110)); R(mx-2,my-1,mx-2,my+1,(120,40,40)); R(mx+2,my-1,mx+2,my+1,(120,40,40))
    elif mood=='scare': R(mx,my-1,mx+1,my+1,(60,16,20)); R(mx-1,my,mx-1,my,(120,40,40)); R(mx+2,my,mx+2,my,(120,40,40))
    _C[key]=im; return im
