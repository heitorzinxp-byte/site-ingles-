import numpy as np
from PIL import Image
G={'L':["100","100","100","100","111"],'E':["111","100","110","100","111"],'T':["111","010","010","010","010"],
"'":["010","010","000","000","000"],'S':["111","100","111","001","111"],'A':["010","101","111","101","101"],'!':["1","1","1","0","1"],' ':["00","00","00","00","00"]}
def glyph_rows(txt):
    rows=[""]*5
    for ch in txt:
        g=G[ch]
        for i in range(5): rows[i]+=g[i]+"0"
    return rows
def fix(sp):
    a=np.array(sp.convert('RGBA')); h,w=a.shape[:2]
    r,g,b,al=[a[...,i].astype(int) for i in range(4)]
    wh=(al>0)&(r>185)&(g>185)&(b>170)&(abs(r-b)<45)
    wh[:60]=False; wh[135:]=False
    ys=np.where(wh.sum(1)>12)[0]
    if len(ys)<10: return sp
    y0,y1=ys.min(),ys.max()
    pur=(al>0)&(b>r-10)&(b>g+30)&(r>90)
    olv=(al>0)&(r>130)&(g>110)&(b<100)
    near=np.zeros_like(pur)
    for dy in (-1,0,1): near|=np.roll(pur,dy,0)
    stripe=pur|(olv&near)
    conf=(al>0)&((np.maximum.reduce([r,g,b])-np.minimum.reduce([r,g,b]))>70)&~olv&~pur
    for y in range(y0,y1+1):
        xs=np.where(wh[y])[0]
        if len(xs)<3: xs=np.where(wh[y-1])[0] if y>0 else xs
        if len(xs)==0: continue
        x0,x1=xs.min(),xs.max()
        if x1-x0<8: continue
        for x in range(x0,x1+1):
            if al[y,x]>0 and (wh[y,x] or stripe[y,x] or (conf[y,x] and not olv[y,x])):
                sh=0
                if y>y1-3: sh=(y-(y1-3)+1)*10
                a[y,x,:3]=np.array([246,244,238])-sh; a[y,x,3]=255
    W=lambda y,x: 0<=y<h and tuple(a[y,x,:3])[0]>=200 and a[y,x,3]>0 and abs(int(a[y,x,0])-int(a[y,x,2]))<20
    for _ in range(2):
        for y in range(y0,y1+1):
            xs=np.where(wh[y])[0]
            if len(xs)==0: continue
            for x in range(xs.min(),xs.max()+1):
                if W(y,x): continue
                if (W(y-1,x) or W(y-2,x)) and (W(y+1,x) or W(y+2,x)): a[y,x,:3]=(246,244,238); a[y,x,3]=255
    for y in range(y0,y1+1):
        xs=np.where(wh[y])[0]
        if len(xs)==0: continue
        for x in range(xs.min(),xs.max()+1):
            if a[y,x,3]>0 and not W(y,x) and max(a[y,x,:3])-min(a[y,x,:3])<28 and max(a[y,x,:3])<200: a[y,x,:3]=(238,236,230)
    # bordas laterais/inferior suaves
    cx=int(np.mean(np.where(wh[(y0+y1)//2])[0]))
    ys_,xs_=np.where(pur)
    for yy,xx in zip(ys_,xs_):
        if y0<=yy<=y1: a[yy,xx,:3]=(246,244,238)
    # texto
    th=[glyph_rows("LET'S"),glyph_rows("EAT!")]
    sy=y0+ (y1-y0-13)//2+1
    wt=len(th[0][0])-1
    def okbox(sy):
        for j in range(13):
            for i in range(wt+2):
                xx=cx-wt//2-1+i; yy=sy+j
                if not(0<=yy<h and W(yy,xx)): return False
        return True
    for _s in range(sy,y1-12):
        if okbox(_s): sy=_s; break
    for k,rows in enumerate(th):
        wtxt=len(rows[0])-1; ox=cx-wtxt//2; oy=sy+k*7
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='1' and 0<=oy+j<h and 0<=ox+i<w: a[oy+j,ox+i]=(112,52,160,255)
    return Image.fromarray(a)
