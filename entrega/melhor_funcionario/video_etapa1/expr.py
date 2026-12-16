"""10 expressões por personagem (sobre o sprite 140x200): sobrancelhas, pálpebras, boca e extras."""
from PIL import Image,ImageDraw
import mouth
NAMES=['neutro','feliz','raiva','medo','surpresa','triste','malicioso','desconfiado','vergonha','gritando']
# olhos E/D (x,y,r), cor da pele/pelo para pálpebra, cor da sobrancelha, boca (cx,y,meia largura)
G={'freddy':dict(e=((60,41,5),(80,41,5)),fur=(138,82,38),br=(40,22,10),m=(70,64,10)),
   'bonnie':dict(e=((57,37,5),(80,37,5)),fur=(104,84,170),br=(30,20,60),m=(69,63,9)),
   'chica':dict(e=((57,38,6),(83,38,6)),fur=(236,208,40),br=(70,50,10),m=(70,61,9)),
   'foxy':dict(e=((58,41,6),(80,43,5)),fur=(150,40,32),br=(40,8,8),m=(68,67,10)),
   'gold':dict(e=((60,41,6),(80,41,6)),fur=(166,138,18),br=(20,15,2),m=(70,64,10)),
   'kid':dict(e=((21,24,3),(35,24,3)),fur=(240,194,150),br=(70,40,25),m=(28,34,4))}
def _brow(d,e,col,dy_out,dy_in,side,th=2,lift=4):
    x,y,r=e; xo=x-side*(r+1); xi=x+side*(r-1); yb=y-r-lift
    d.line([xo,yb+dy_out,xi,yb+dy_in],fill=col,width=th)
def _lid(d,e,fur,col,frac,tilt=0,side=1):
    x,y,r=e; h=int(2*r*frac)
    if h<=0: return
    for yy in range(y-r-1,y-r-1+h):
        off=int(tilt*side*((yy-(y-r-1))/max(1,h)))
        d.line([x-r-1,yy+off if False else yy,x+r,yy],fill=fur)
    d.line([x-r-1,y-r-1+h,x+r,y-r-1+h+(tilt and int(tilt*side))],fill=col)
def _tear(d,x,y,n=4):
    for i in range(n): d.rectangle([x,y+i*2,x,y+i*2+1],fill=(120,190,255,255))
    d.ellipse([x-1,y+n*2,x+1,y+n*2+2],fill=(150,210,255,255))
def _sweat(d,x,y): d.ellipse([x,y,x+3,y+5],fill=(150,215,255,255)); d.rectangle([x+1,y-2,x+2,y],fill=(150,215,255,255))
def _blush(d,e,col=(235,100,120,170)): x,y,r=e; d.ellipse([x-r,y+r+1,x+r,y+r+5],fill=col)
def _vein(d,x,y):
    x-=2; y+=3
    c=(210,30,30,255); d.line([x-3,y-3,x+3,y+3],fill=c,width=1); d.line([x+3,y-3,x-3,y+3],fill=c,width=1); d.point((x,y),fill=c)
def apply(sp,who,name):
    if name in (None,'neutro') or who not in G: return sp
    g=G[who]; sp=sp.copy(); d=ImageDraw.Draw(sp); L,R=g['e']; fur=g['fur']+(255,); br=g['br']+(255,); cx,my,hw=g['m']; DK=mouth.DARK
    big=who!='kid'; th=3 if big else 2; lf={'freddy':0,'bonnie':2,'chica':2,'foxy':2,'gold':1,'kid':-2}[who]
    def mouth_line(curve,w=hw,thick=2):
        nonlocal sp,d
        if who!='kid':
            sp=mouth.open_mouth(sp,who,('e',3) if curve>0 else ('m',0)); d=ImageDraw.Draw(sp); return
        if curve>0: d.arc([cx-w,my-curve-2,cx+w,my+curve+2],25,155,fill=DK,width=thick)
        elif curve<0: d.arc([cx-w,my+curve,cx+w,my-curve+6],205,335,fill=DK,width=thick)
        else: d.rectangle([cx-w,my,cx+w,my+thick-1],fill=DK)
    if name=='feliz':
        for e in (L,R): _lid(d,e,fur,br,.28)
        _brow(d,L,br,-1,-2,1,th,lf+2); _brow(d,R,br,-1,-2,-1,th,lf+2); mouth_line(3)
    elif name=='raiva':
        for e,s in ((L,1),(R,-1)): _lid(d,e,fur,br,.42)
        _brow(d,L,br,-2,3,1,th,lf); _brow(d,R,br,-2,3,-1,th,lf); mouth_line(-3); _vein(d,R[0]+R[2],R[1]-R[2]-2)
    elif name=='medo':
        _brow(d,L,br,2,-3,1,th,lf+2); _brow(d,R,br,2,-3,-1,th,lf+2); sp=mouth.open_mouth(sp,who,('o',2)) if who!='kid' else sp
        d=ImageDraw.Draw(sp)
        if who=='kid': d.ellipse([cx-3,my-1,cx+3,my+4],fill=DK)
        _sweat(d,R[0]+R[2]+2,R[1]-R[2]-6)
    elif name=='surpresa':
        _brow(d,L,br,-3,-3,1,th,lf+4); _brow(d,R,br,-3,-3,-1,th,lf+4)
        if who!='kid': sp=mouth.open_mouth(sp,who,('o',3))
        else: d.ellipse([cx-3,my-2,cx+3,my+5],fill=DK)
    elif name=='triste':
        for e in (L,R): _lid(d,e,fur,br,.30)
        _brow(d,L,br,3,-2,1,th,lf); _brow(d,R,br,3,-2,-1,th,lf); mouth_line(-3,hw-2); _tear(d,L[0]-1,L[1]+L[2]+1); 
    elif name=='malicioso':
        for e in (L,R): _lid(d,e,fur,br,.46)
        _brow(d,L,br,-2,2,1,th,lf); _brow(d,R,br,-2,2,-1,th,lf)
        if who!='kid': sp=mouth.open_mouth(sp,who,('e',2)); d=ImageDraw.Draw(sp)
        else: d.arc([cx-hw-1,my-5,cx+hw+1,my+7],15,165,fill=DK,width=2); d.rectangle([cx+hw-2,my-1,cx+hw,my+1],fill=DK)
    elif name=='desconfiado':
        _lid(d,L,fur,br,.5); _lid(d,R,fur,br,.4); _brow(d,L,br,0,0,1,th,lf); _brow(d,R,br,-3,-4,-1,th,lf+2)
        if who!='kid': sp=mouth.open_mouth(sp,who,('m',0)); d=ImageDraw.Draw(sp)
        else: d.line([cx-hw+2,my+1,cx+hw-4,my],fill=DK,width=2)
    elif name=='vergonha':
        for e in (L,R): _lid(d,e,fur,br,.22); _blush(d,e)
        _brow(d,L,br,2,-2,1,th,lf+2); _brow(d,R,br,2,-2,-1,th,lf+2); d.arc([cx-hw+3,my-1,cx+hw-3,my+5],200,340,fill=DK,width=1) if False else mouth_line(-1,hw-4,1)
        _sweat(d,L[0]-L[2]-5,L[1]-L[2]-2)
    elif name=='gritando':
        for e in (L,R): _lid(d,e,fur,br,.38)
        _brow(d,L,br,-2,3,1,th,lf); _brow(d,R,br,-2,3,-1,th,lf)
        if who!='kid': sp=mouth.open_mouth(sp,who,('a',4))
        else: d.rectangle([cx-4,my-1,cx+4,my+5],fill=DK); d.rectangle([cx-2,my+3,cx+2,my+5],fill=(168,52,66,255))
        d=ImageDraw.Draw(sp); _vein(d,R[0]+R[2],R[1]-R[2]-2)
    return sp
