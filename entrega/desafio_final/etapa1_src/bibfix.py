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
def fix(sp,ref=None):
    sp0=sp; sp=ref if ref is not None else sp
    a=np.array(sp.convert('RGBA')); h,w=a.shape[:2]
    r,g,b,al=[a[...,i].astype(int) for i in range(4)]
    wh=(al>0)&(r>185)&(g>185)&(b>170)&(abs(r-b)<45)
    wh[:60]=False; wh[135:]=False
    _ys,_xs=np.where(wh); _c=int(np.median(_xs)); wh[:, :_c-23]=False; wh[:, _c+24:]=False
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
    # caimento: recorta o babador em formato de babador (alcas no pescoco, laterais e base arredondada) e devolve o corpo amarelo fora dele
    F=np.zeros((h,w),bool)
    for y in range(y0,y1+1):
        for x in range(w):
            if a[y,x,3]>0 and tuple(a[y,x,:3])[0]>=200 and abs(int(a[y,x,0])-int(a[y,x,2]))<20: F[y,x]=True
    xs_=np.where(F.any(0))[0]; xl,xr=xs_.min(),xs_.max(); cxb=(xl+xr)/2; hw=(xr-xl)/2; Hb=y1-y0+4; hw+=3
    S=np.zeros((h,w),bool)
    for y in range(y0,y1+5):
        t=(y-y0)/max(Hb,1)
        if t<.22:
            half=hw*(0.80+.2*t/.22)                      # alcas
            for x in range(w):
                d=abs(x-cxb)
                if d<=half and d>=hw*.30*(1-t/.22)+1: S[y,x]=True   # recorte do pescoco
        else:
            u=max(0.0,(t-.55)/.45)
            half=hw*(1.0-.03*(t-.22))*np.sqrt(max(0.0,1-u*u))*(1.0 if u<1 else 0)
            half=max(half,hw*.0)
            for x in range(w):
                if abs(x-cxb)<=half: S[y,x]=True
    rr_,gg_,bb_,aa_=[a[...,i].astype(int) for i in range(4)]
    Yb=(aa_>0)&(rr_>150)&(gg_>110)&(bb_<130)
    Yb[:y0]=False; Yb[y1+5:]=False
    F=F|(S&Yb)
    for y_,x_ in zip(*np.where(S&Yb&~(wh_old:=F&False))): a[y_,x_,:3]=(246,244,238)
    yl=[(x,y) for y in range(y0,y1+1) for x in list(range(max(0,xl-8),xl-1))+list(range(xr+2,min(w,xr+9))) if a[y,x,3]>0 and a[y,x,0]>170 and a[y,x,1]>140 and a[y,x,2]<110]
    import random as _q; rq=_q.Random(3)
    for y,x in zip(*np.where(F&~S)):
        if yl: px,py=rq.choice(yl); a[y,x,:3]=a[py,px,:3]; a[y,x,3]=255
        else: a[y,x,:3]=(226,196,40)
    # contorno suave + dobra na base
    Fn=S&F
    for y,x in zip(*np.where(Fn)):
        edge=False
        for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
            yy,xx=y+dy,x+dx
            if not(0<=yy<h and 0<=xx<w) or not Fn[yy,xx]: edge=True
        if edge and y>y0+2: a[y,x,:3]=(168,160,170)
    for y,x in zip(*np.where(Fn)):
        if y>=y1 and a[y,x,0]>200 and a[y,x,2]>200: a[y,x,:3]=(226,222,224) if y<y1+3 else (206,202,208)
    wh=np.zeros((h,w),bool); wh[Fn&(a[...,0]>=200)&(abs(a[...,0].astype(int)-a[...,2].astype(int))<20)]=True
    # confete + texto (estilo bib oficial: fundo branco, confete colorido, letras amarelas com contorno roxo)
    def rows4(txt):
        rr=[""]*5
        for ch in txt:
            for j in range(5): rr[j]+=G4[ch][j]+"00"
        return [r_[:-2] for r_ in rr]
    L1=rows4("LET'S"); L2=rows4("EAT!!!")
    th_=5+1+5; tw_=max(len(L1[0]),len(L2[0]))
    cx=int(np.mean(np.where(wh[(y0+y1)//2])[0]))
    sy=y0+(y1-y0-th_)//2+9
    def okbox(sy):
        for j in range(-1,th_+1):
            for i in range(-1,tw_+1):
                xx=cx-tw_//2+i; yy=sy+j
                if not(0<=yy<h and W(yy,xx)): return False
        return True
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
    if ref is None: return Image.fromarray(a)
    o=np.array(sp0.convert('RGBA')); r0=np.array(ref.convert('RGBA'))
    D=(np.abs(o.astype(int)-r0.astype(int)).max(2)>10)
    o[~D]=a[~D]
    return Image.fromarray(o)
