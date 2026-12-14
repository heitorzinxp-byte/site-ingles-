"""Seis cenários do vídeo (FNAF 1). Tudo procedural, 270x480."""
from cupgfx import *
import functools
def _base(): return Image.new("RGBA",(W,H),(8,6,12,255))
from dining_room import dining
@functools.lru_cache(maxsize=None)
def office():
    im=_base(); d=ImageDraw.Draw(im); bricks(d,0,250,[hx("#0e1620"),hx("#1a2634"),hx("#26364a")],seed=8)
    # quadro de cortiça com os suspeitos (preenchido dinamicamente) e luminária
    box(d,18,100,148,196,[hx("#3a2410"),hx("#8a6030"),hx("#b88848")]); d.rectangle([22,104,144,192],fill=hx("#a07038"))
    for i in range(40): d.point((24+(i*37)%118,106+(i*53)%84),fill=hx("#7a5424"))
    d.rectangle([154,110,196,150],fill=hx("#d8d0b0")); d.line([158,120,190,120],fill=hx("#6a6450")); d.line([158,130,184,130],fill=hx("#6a6450")); d.line([158,140,190,140],fill=hx("#6a6450"))
    checker(im,250,26,hx("#101822"),hx("#1a2434")); d=ImageDraw.Draw(im)
    lamp(im,135,40,70,(255,220,150),70); d=ImageDraw.Draw(im); d.line([135,0,135,26],fill=hx("#202020")); d.polygon([(118,26),(152,26),(144,38),(126,38)],fill=hx("#3a3a40"))
    # mesa de investigação à direita com monitor CRT, prancheta e papéis
    box(d,146,232,266,246,[hx("#2a1608"),hx("#4e2e14"),hx("#6e4624")]); d.rectangle([152,246,162,330],fill=hx("#2a1608")); d.rectangle([250,246,260,330],fill=hx("#2a1608"))
    box(d,160,168,246,230,[hx("#16161a"),hx("#34343c"),hx("#5a5a66")]); d.rectangle([140,160,140,160],fill=hx("#000")); box(d,200,226,206,234,[hx("#16161a"),hx("#2a2a30"),hx("#44444c")])
    vign(im,110); return im
@functools.lru_cache(maxsize=None)
def cove():
    im=_base(); d=ImageDraw.Draw(im); bricks(d,0,226,[hx("#14101a"),hx("#22182a"),hx("#30243a")],seed=11)
    # palco da Pirate Cove com cortinas vermelhas, estrela e plataforma de madeira
    box(d,10,70,260,226,[hx("#1c1008"),hx("#2c1a0c"),hx("#44280e")]); d.rectangle([20,80,250,226],fill=hx("#0c0608"))
    for x in range(20,76,11): d.polygon([(x,80),(x+11,80),(x+9,226),(x+1,226)],fill=hx("#7a1020") if (x//11)%2==0 else hx("#a01a30"))
    for x in range(194,250,11): d.polygon([(x,80),(x+11,80),(x+10,226),(x+2,226)],fill=hx("#7a1020") if (x//11)%2==0 else hx("#a01a30"))
    d.polygon([(135,96),(141,108),(154,108),(144,116),(148,130),(135,122),(122,130),(126,116),(116,108),(129,108)],fill=hx("#d8b020"),outline=hx("#6a4a08"))
    d.rectangle([14,64,256,76],fill=hx("#5a1424")); pennants(d,52,[hx("#a01a30"),hx("#d8b020"),hx("#7a1020")])
    for y in range(226,300,9): d.rectangle([0,y,W,y+8],fill=hx("#4a2c14") if (y//9)%2 else hx("#5a381c")); d.line([0,y,W,y],fill=hx("#2a1608")); 
    for x in range(0,W,38): d.line([x+(y//9%2)*19,226,x+(y//9%2)*19,300],fill=hx("#2a1608")) if False else None
    # rádio sobre caixote e pedra de amolar com suporte
    box(d,24,258,74,300,[hx("#2a1608"),hx("#5a3418"),hx("#7e4e26")]); d.line([24,274,74,274],fill=hx("#2a1608")); d.line([49,258,49,300],fill=hx("#2a1608"))
    box(d,30,236,68,258,[hx("#2a2a30"),hx("#5a5a66"),hx("#8a8a98")]); d.ellipse([34,240,48,254],fill=hx("#14141a"),outline=hx("#c0c0cc")); d.ellipse([54,240,64,250],fill=hx("#14141a"),outline=hx("#c0c0cc")); d.line([60,236,76,214],fill=hx("#c0c0cc")); d.rectangle([52,252,64,255],fill=hx("#50e070"))
    box(d,198,250,254,300,[hx("#2a1608"),hx("#5a3418"),hx("#7e4e26")]); d.line([198,266,254,266],fill=hx("#2a1608"))
    d.ellipse([206,226,246,264],fill=hx("#6a6a74"),outline=hx("#2a2a30")); d.ellipse([214,234,238,256],fill=hx("#9a9aa6")); d.ellipse([222,242,230,250],fill=hx("#3a3a42")); d.rectangle([220,258,232,266],fill=hx("#2a2a30"))
    # baú e roda de leme
    box(d,150,274,196,300,[hx("#3a1c08"),hx("#6a3c14"),hx("#8e5420")]); d.rectangle([150,274,196,280],fill=hx("#7a4818")); d.rectangle([170,278,176,286],fill=hx("#d8b020"))
    for y in range(300,H,12): d.rectangle([0,y,W,y+11],fill=hx("#3a2210") if (y//12)%2 else hx("#46280f")); d.line([0,y,W,y],fill=hx("#20120a"))
    d.ellipse([20,292,80,308],fill=(4,3,8,110)); d.ellipse([190,292,262,308],fill=(4,3,8,110)); d.ellipse([146,292,200,306],fill=(4,3,8,110))
    lamp(im,135,150,150,(220,40,50),55); vign(im,125); return im
@functools.lru_cache(maxsize=None)
def game():
    im=_base(); d=ImageDraw.Draw(im); bricks(d,0,224,[hx("#150f26"),hx("#221846"),hx("#30266a")],seed=14)
    for x in range(0,W,26): d.rectangle([x,6,x+3,14],fill=hx("#e04870") if (x//26)%2 else hx("#38a8e8"))
    d.rectangle([0,20,W,26],fill=hx("#0a0816")); [d.rectangle([x,21,x+6,25],fill=[hx("#e04870"),hx("#e8c040"),hx("#40d880"),hx("#38a8e8")][(x//10)%4]) for x in range(2,W,10)]
    checker(im,224,26,hx('#2a1c58'),hx('#160c34')); d=ImageDraw.Draw(im)
    # arcades de fundo (desfocados/escuros)
    for x,c in ((8,"#2a4a30"),(70,"#4a2a30"),(200,"#2a3a58")): box(d,x,96,x+44,220,[hx("#0a0814"),hx(c),hx(c)]); d.rectangle([x+4,106,x+40,142],fill=hx("#0a1020")); 
    # mesa da direita com comida
    tabledraw(d,176,262,92,("#1c2a4a","#2e4a80","#4a70b0"),h=44); d.ellipse([172,300,270,312],fill=(4,3,8,110))
    for x,c in ((6,'#2a4a30'),(212,'#2a3a58')): d.ellipse([x-4,300,x+52,312],fill=(4,3,8,120))
    lamp(im,140,180,110,(80,160,255),34); vign(im,120); return im
@functools.lru_cache(maxsize=None)
def kitchen():
    im=_base(); d=ImageDraw.Draw(im)
    for y in range(0,236,14):
        for x in range(0,W,14): d.rectangle([x,y,x+13,y+13],fill=hx("#aab0b4") if ((x//14+y//14)%2==0) else hx("#c2c8cc")); d.rectangle([x,y,x+13,y+13],outline=hx("#80888c"))
    d.rectangle([0,0,W,236],fill=None) if False else None
    a=np.array(im).astype(float); a[:236,:,:3]*=.55; im=Image.fromarray(a.astype(np.uint8),"RGBA"); d=ImageDraw.Draw(im)
    checker(im,236,26,hx('#4a4a54'),hx('#26262e')); d=ImageDraw.Draw(im)
    # bancada de aço e pia
    box(d,0,226,270,246,[hx("#5a6068"),hx("#9aa2aa"),hx("#d0d8e0")]); box(d,0,246,270,330,[hx("#3a3e44"),hx("#6a7078"),hx("#8a9098")]); [d.line([x,248,x,330],fill=hx("#3a3e44")) for x in (68,134,200)]
    box(d,78,206,134,230,[hx("#4a5058"),hx("#7a828a"),hx("#a8b0b8")]); d.rectangle([84,212,128,226],fill=hx("#1c2024")); d.line([106,160,106,196],fill=hx("#c0c8d0"),width=4); d.line([106,160,128,160],fill=hx("#c0c8d0"),width=4); d.rectangle([124,160,130,172],fill=hx("#c0c8d0"))
    # prateleira com pratos, utensílios pendurados, panos e restos de cobertura no balcão
    box(d,150,130,262,138,[hx("#3a2410"),hx("#6a4420"),hx("#8e6030")]); [d.ellipse([156+i*14,116,168+i*14,132],fill=hx("#e8e8f0"),outline=hx("#8a8a98")) for i in range(7)]
    d.line([14,90,14,150],fill=hx("#202020")); [d.line([22+i*18,96,22+i*18,130],fill=hx("#c0c8d0"),width=2) for i in range(5)]; d.ellipse([20,128,30,140],fill=hx("#c0c8d0")); d.rectangle([60,126,64,150],fill=hx("#c0c8d0"))
    for (x,y) in ((150,230),(176,234),(220,228),(18,230)): d.ellipse([x,y,x+12,y+5],fill=hx("#f070a8")); d.point((x+3,y+1),fill=hx("#fff"))
    d.ellipse([200,216,224,232],fill=hx("#e8e8f0"),outline=hx("#8a8a98")); d.rectangle([236,208,258,230],fill=hx("#a8aab4"),outline=hx("#5a5a64"))
    lamp(im,135,20,150,(255,255,220),60); vign(im,110); return im
