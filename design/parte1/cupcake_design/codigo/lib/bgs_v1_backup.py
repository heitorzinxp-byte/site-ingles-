"""Seis cenários do vídeo (FNAF 1). Tudo procedural, 270x480."""
from cupgfx import *
import functools
def _base(): return Image.new("RGBA",(W,H),(8,6,12,255))
@functools.lru_cache(maxsize=None)
def dining():
    im=_base(); d=ImageDraw.Draw(im)
    bricks(d,0,196,[hx("#1a1424"),hx("#2a2038"),hx("#382c4a")],seed=5,w=20,h=10)
    # palco ao fundo (esquerda) com cortina e estrela, e faixa de festa
    box(d,6,70,118,196,[hx("#14101c"),hx("#241a30"),hx("#34284a")]); box(d,10,76,114,150,[hx("#0a0810"),hx("#0e0a16"),hx("#161020")])
    for x in range(10,114,14): d.polygon([(x,76),(x+14,76),(x+12,150),(x+2,150)],fill=hx("#5a1424") if (x//14)%2==0 else hx("#7a1c30"))
    d.polygon([(57,100),(61,108),(70,108),(63,114),(66,123),(57,117),(48,123),(51,114),(44,108),(53,108)],fill=hx("#d8b020"))
    box(d,6,150,118,164,[hx("#2a1c0c"),hx("#4a3018"),hx("#6a4828")]); pennants(d,60,[hx("#c02848"),hx("#2858c0"),hx("#d8b020"),hx("#28a058")])
    # porta/corredor à direita e cartaz
    box(d,196,86,262,196,[hx("#08060c"),hx("#100c18"),hx("#1c1428")]); d.rectangle([202,92,256,196],fill=hx("#030204")); d.rectangle([140,96,184,132],fill=hx("#e0d0a0")); d.rectangle([142,98,182,130],fill=hx("#a8244a")); d.polygon([(150,108),(162,102),(174,108),(168,122),(156,122)],fill=hx("#f0d070"))
    checker(im,196,24,hx("#0c0a10"),hx("#1e1a26")); d=ImageDraw.Draw(im)
    # mesas e cadeiras de festa (fundo)
    for tx in (14,176): tabledraw(d,tx,200,60,("#2a1a40","#42305e","#5e4880"),h=30); d.polygon([(tx+8,200),(tx+14,188),(tx+20,200)],fill=hx("#e04870")); d.polygon([(tx+40,200),(tx+46,190),(tx+52,200)],fill=hx("#4890e0"))
    for cx in (4,80,168,240): chair(d,cx,220)
    # mesa central (a do cupcake)
    tabledraw(d,66,246,138,("#3a1a1e","#7a2a34","#a8505a"),h=44)
    for x in range(86,190,26): d.polygon([(x,246),(x+6,232),(x+12,246)],fill=hx("#e8c040") if (x//26)%2 else hx("#40a8e8")); d.line([x+6,232,x+6,230],fill=hx("#fff"))
    d.rectangle([92,236,108,246],fill=hx("#e8e0d0")); d.rectangle([160,236,176,246],fill=hx("#e8e0d0")); d.ellipse([94,234,106,239],fill=hx("#c0382c"))
    chair(d,60,286); chair(d,196,286)
    vign(im,120); return im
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
    lamp(im,135,150,150,(220,40,50),55); vign(im,125); return im
@functools.lru_cache(maxsize=None)
def game():
    im=_base(); d=ImageDraw.Draw(im); bricks(d,0,224,[hx("#150f26"),hx("#221846"),hx("#30266a")],seed=14)
    for x in range(0,W,26): d.rectangle([x,6,x+3,14],fill=hx("#e04870") if (x//26)%2 else hx("#38a8e8"))
    d.rectangle([0,20,W,26],fill=hx("#0a0816")); [d.rectangle([x,21,x+6,25],fill=[hx("#e04870"),hx("#e8c040"),hx("#40d880"),hx("#38a8e8")][(x//10)%4]) for x in range(2,W,10)]
    for y in range(224,H,26):
        for q in range(0,W,26): d.rectangle([q,y,q+25,y+25],fill=hx("#1c1034") if ((q//26+y//26)%2==0) else hx("#2a1c4a"))
    for q in range(0,W,26): 
        for y in range(224,H,26):
            if (q//26+y//26)%3==0: d.point((q+13,y+13),fill=hx("#e8c040"))
    # arcades de fundo (desfocados/escuros)
    for x,c in ((8,"#2a4a30"),(70,"#4a2a30"),(200,"#2a3a58")): box(d,x,96,x+44,220,[hx("#0a0814"),hx(c),hx(c)]); d.rectangle([x+4,106,x+40,142],fill=hx("#0a1020")); 
    # mesa da direita com comida
    tabledraw(d,170,248,98,("#1c2a4a","#2e4a80","#4a70b0"),h=40)
    # arcade principal: gabinete + relógio
    box(d,84,130,140,300,[hx("#14102c"),hx("#2e2260"),hx("#4c3c90")]); d.polygon([(84,130),(140,130),(136,122),(88,122)],fill=hx("#5a4aa0"))
    box(d,92,132,132,150,[hx("#02020a"),hx("#08080e"),hx("#18182a")]); d.rectangle([94,134,130,148],fill=hx("#0a0408"))
    box(d,92,156,132,200,[hx("#02020a"),hx("#061018"),hx("#10202c")]); box(d,86,206,138,222,[hx("#14102c"),hx("#20184a"),hx("#34288a")])
    d.rectangle([92,226,132,300],fill=hx("#1a143a")); d.ellipse([96,232,108,244],fill=hx("#e83040")); d.ellipse([112,232,124,244],fill=hx("#40a8e8"))
    lamp(im,112,176,70,(80,160,255),40); vign(im,120); return im
@functools.lru_cache(maxsize=None)
def kitchen():
    im=_base(); d=ImageDraw.Draw(im)
    for y in range(0,236,14):
        for x in range(0,W,14): d.rectangle([x,y,x+13,y+13],fill=hx("#aab0b4") if ((x//14+y//14)%2==0) else hx("#c2c8cc")); d.rectangle([x,y,x+13,y+13],outline=hx("#80888c"))
    d.rectangle([0,0,W,236],fill=None) if False else None
    a=np.array(im).astype(float); a[:236,:,:3]*=.55; im=Image.fromarray(a.astype(np.uint8),"RGBA"); d=ImageDraw.Draw(im)
    for y in range(236,H,26):
        for q in range(0,W,26): d.rectangle([q,y,q+25,y+25],fill=hx("#2a2a30") if ((q//26+y//26)%2==0) else hx("#3a3a42"))
    # bancada de aço e pia
    box(d,0,226,270,246,[hx("#5a6068"),hx("#9aa2aa"),hx("#d0d8e0")]); box(d,0,246,270,330,[hx("#3a3e44"),hx("#6a7078"),hx("#8a9098")]); [d.line([x,248,x,330],fill=hx("#3a3e44")) for x in (68,134,200)]
    box(d,78,206,134,230,[hx("#4a5058"),hx("#7a828a"),hx("#a8b0b8")]); d.rectangle([84,212,128,226],fill=hx("#1c2024")); d.line([106,160,106,196],fill=hx("#c0c8d0"),width=4); d.line([106,160,128,160],fill=hx("#c0c8d0"),width=4); d.rectangle([124,160,130,172],fill=hx("#c0c8d0"))
    # prateleira com pratos, utensílios pendurados, panos e restos de cobertura no balcão
    box(d,150,130,262,138,[hx("#3a2410"),hx("#6a4420"),hx("#8e6030")]); [d.ellipse([156+i*14,116,168+i*14,132],fill=hx("#e8e8f0"),outline=hx("#8a8a98")) for i in range(7)]
    d.line([14,90,14,150],fill=hx("#202020")); [d.line([22+i*18,96,22+i*18,130],fill=hx("#c0c8d0"),width=2) for i in range(5)]; d.ellipse([20,128,30,140],fill=hx("#c0c8d0")); d.rectangle([60,126,64,150],fill=hx("#c0c8d0"))
    for (x,y) in ((150,230),(176,234),(220,228),(18,230)): d.ellipse([x,y,x+12,y+5],fill=hx("#f070a8")); d.point((x+3,y+1),fill=hx("#fff"))
    d.ellipse([200,216,224,232],fill=hx("#e8e8f0"),outline=hx("#8a8a98")); d.rectangle([236,208,258,230],fill=hx("#a8aab4"),outline=hx("#5a5a64"))
    lamp(im,135,20,150,(255,255,220),60); vign(im,110); return im
