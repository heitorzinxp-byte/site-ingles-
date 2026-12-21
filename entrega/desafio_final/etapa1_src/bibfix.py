import numpy as np
from PIL import Image
G4={'L':["1000","1000","1000","1000","1111"],'E':["1111","1000","1110","1000","1111"],'T':["1111","0110","0110","0110","0110"],
"'":["1","1","0","0","0"],'S':["0111","1000","0110","0001","1110"],'A':["0110","1001","1111","1001","1001"],'!':["11","11","11","00","11"]}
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
    # confete + texto (estilo bib oficial: fundo branco, confete colorido, letras amarelas com contorno roxo)
    def rows4(txt):
        rr=[""]*5
        for ch in txt:
            for j in range(5): rr[j]+=G4[ch][j]+"00"
        return [r_[:-2] for r_ in rr]
    L1=rows4("LET'S"); L2=rows4("EAT!!!")
    th_=5+1+5; tw_=max(len(L1[0]),len(L2[0]))
    cx=int(np.mean(np.where(wh[(y0+y1)//2])[0]))
    sy=y0+(y1-y0-th_)//2
    def okbox(sy):
        for j in range(-1,th_+1):
            for i in range(-1,tw_+1):
                xx=cx-tw_//2+i; yy=sy+j
                if not(0<=yy<h and W(yy,xx)): return False
        return True
    for _s in range(sy,y1-th_):
        if okbox(_s): sy=_s; break
    box=(cx-tw_//2-2,sy-2,cx-tw_//2+tw_+2,sy+th_+2)
    CC=[(214,40,40),(60,170,50),(50,90,200),(240,190,30),(130,40,170)]
    import random as _r; rg=_r.Random(7)
    pts=[]
    for _ in range(120):
        xx=rg.randint(cx-22,cx+22); yy=rg.randint(y0+2,y1-2)
        if box[0]<=xx<=box[2] and box[1]<=yy<=box[3]: continue
        if all(abs(xx-px)+abs(yy-py)>=8 for px,py in pts): pts.append((xx,yy))
    for n_,(xx,yy) in enumerate(pts):
        c=CC[n_%5]
        shape=((0,0),(0,1),(0,2),(1,0),(1,1),(2,0)) if n_%2 else ((0,1),(1,0),(1,1),(1,2),(0,0))
        if all(0<=yy+dy<h and 0<=xx+dx<w and W(yy+dy,xx+dx) for dy,dx in shape):
            for dy,dx in shape: a[yy+dy,xx+dx]=(*c,255)
    mask=np.zeros((h,w),bool)
    for rows,oy in ((L1,sy),(L2,sy+6)):
        ox=cx-len(rows[0])//2
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=='1' and 0<=oy+j<h and 0<=ox+i<w: mask[oy+j,ox+i]=True
    ol=mask.copy()
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)): ol|=np.roll(np.roll(mask,dy,0),dx,1)
    for y_,x_ in zip(*np.where(ol&~mask)):
        if a[y_,x_,3]>0 and (W(y_,x_) or tuple(a[y_,x_,:3]) in [tuple(c_) for c_ in CC]): a[y_,x_]=(70,24,110,255)
    for y_,x_ in zip(*np.where(mask)): a[y_,x_]=(252,196,24,255)
    return Image.fromarray(a)
