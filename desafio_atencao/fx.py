"""Acabamento 'pixel art de elite': iluminação com dithering ordenado (Bayer 4x4), brilho da lâmpada tramado, mariposas, chama da vela, gota d'água."""
import math, numpy as np
from PIL import Image, ImageDraw
NW,NH=270,480
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],dtype=np.float32); BAY=(np.tile(B4,(NH//4+1,NW//4+1))[:NH,:NW]+.5)/16.0
y,x=np.mgrid[0:NH,0:NW]; _r=np.sqrt(((x-135)/150.0)**2+((y-250)/260.0)**2); VIGN=np.clip(1.08-0.38*_r**1.6,0.62,1.0)
def grade(arr,on,pulse=0.0):
    lm=VIGN*(1.0 if on else 0.5)*(1+pulse); K=9.0
    q=np.floor(lm*K+BAY)/K; return np.clip(arr*q[...,None],0,255)
def glow_layer(cx,cy,R=72,col=(255,214,140),steps=6,amax=9):
    I=np.clip(1-np.sqrt((x-cx)**2+(y-cy)**2)/R,0,1)**1.5
    lv=np.floor(I*steps+BAY*0.999); a=(np.clip(lv,0,steps)*amax).astype(np.uint8)
    out=np.zeros((NH,NW,4),np.uint8); out[...,0],out[...,1],out[...,2]=col; out[...,3]=a; return Image.fromarray(out,'RGBA')
GLOW=glow_layer(142,94)
def draw(im,d,n,on):
    # mariposas em volta da lâmpada (se a luz apaga, elas se dispersam)
    for i in range(3):
        a=n*(.07+.02*i)+i*2.1; r=(11+4*i)*(1 if on else 2.4)+2*math.sin(n*.2+i); mx=142+int(r*math.cos(a)); my=94+int(.55*r*math.sin(a))+int(2*math.sin(n*.31+i))
        c=(214,212,200) if on else (80,78,92); d.point((mx,my),fill=c)
        if (n//2+i)%2==0: d.point((mx-1,my-1),fill=c); d.point((mx+1,my-1),fill=c)
    # chama da vela do bolo
    f=(n//2)%3; d.point((151,231),fill=(255,236,150)); d.point((151,230-(1 if f==1 else 0)),fill=(255,190,70)); 
    if f==2: d.point((152,231),fill=(255,150,50))
    # gota d'água do respiro do teto que cai e espirra na mesa de festa
    p=n%82
    if 0<=p<26: yy=int(79+(p**2)*0.28); d.rectangle([160,yy,161,yy+2],fill=(150,190,255))
    if 26<=p<31:
        s=p-26; d.point((160-s,258-int(2.5*math.sin(s*.8))),fill=(150,190,255)); d.point((162+s,258-int(2.5*math.sin(s*.8))),fill=(150,190,255))
