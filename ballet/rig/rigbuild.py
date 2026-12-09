"""Corta Funtime Foxy e Ballora em peças de rig (recorte articulado) a partir do desenho do canal.
Cada peça recebe contorno próprio, pivô na junta e pai. Saída: partes/<char>/*.png + <char>.rig.json"""
import sys, json, os, math
sys.path.insert(0,'/home/user/site-ingles-/ballet/rascunhos/etapa3_vistas')
import numpy as np
from PIL import Image, ImageDraw
import estilo as E
FS=0.4; E.FS=FS
OUT=os.path.dirname(os.path.abspath(__file__)); 
def cut(L,maskfn,gp,pad=10,box=None):
    if maskfn:
        m=Image.new("L",L.size,0); maskfn(ImageDraw.Draw(m)); a=np.array(L); a[...,3]=np.where(np.array(m)>0,a[...,3],0); L=Image.fromarray(a,"RGBA")
    x0,y0,x1,y1=box if box else L.getbbox()
    if not box: x0-=pad;y0-=pad;x1+=pad;y1+=pad
    spr=E.finish(L.crop((x0,y0,x1,y1)),FS); return dict(img=spr,pivot=((gp[0]-x0)*FS,(gp[1]-y0)*FS),gp=gp)
R=lambda x0,y0,x1,y1:(lambda d:d.rectangle([x0,y0,x1,y1],fill=255))
def save(name,parts,tree):
    os.makedirs(f"{OUT}/partes/{name}",exist_ok=True); J=dict(name=name,fs=FS,parts={})
    for k,(parent,z,rest) in tree.items():
        p=parts[k]; variants=p["img"] if isinstance(p["img"],dict) else {"base":p["img"]}
        fn={}
        for v,im in variants.items(): f=f"partes/{name}/{k}__{v}.png" if len(variants)>1 else f"partes/{name}/{k}.png"; im.save(f"{OUT}/{f}"); fn[v]=f
        off=[0,0] if parent is None else [(p["gp"][0]-parts[parent]["gp"][0])*FS,(p["gp"][1]-parts[parent]["gp"][1])*FS]
        J["parts"][k]=dict(files=fn,pivot=[round(p["pivot"][0],2),round(p["pivot"][1],2)],parent=parent,offset=[round(off[0],2),round(off[1],2)],z=z,rest=rest,pivots={v:[round(q[0],2),round(q[1],2)] for v,q in p.get('pivots',{}).items()})
    json.dump(J,open(f"{OUT}/{name}.rig.json","w"),indent=1)
FOXY_EXPR={'wide':('wide',8,{}),'effort':('closed',16,dict(brow=(-2,8))),'happy':('happy',10,{}),'mad':('narrow',0,dict(brow=(-6,8),frown=1)),'dizzy':('spiral',4,{}),'cry':('closed',6,dict(sweat=1)),'proud':('happy',10,dict(brow=(-3,-5)))}
def foxy_rig():
    cx=250; hx,hy=250,150; P={}
    E.EX.clear(); E.EX.update(onlytail=1); Lt=E.foxy(); E.EX.clear()
    P["tail"]=cut(Lt,None,(cx-50,404))
    # corpo sem cauda, sem cabeça, sem mãos, braços pendentes
    orig=E.foxy_head; E.foxy_head=lambda *a,**k:None
    E.EX.update(notail=1,nohand=2,raw=1); Lb=E.foxy(arm_l="down",arm_r="down"); E.EX.clear(); E.foxy_head=orig
    P["torso"]=cut(Lb,lambda d:(d.rectangle([0,0,480,426],fill=255),d.rectangle([0,276,cx-70,426],fill=0),d.rectangle([cx+70,276,480,426],fill=0)),(cx,400))
    for n,s in(("L",-1),("R",1)):
        xa,xb=(cx+s*70,cx+s*125); xa,xb=min(xa,xb),max(xa,xb)
        P["uarm"+n]=cut(Lb,R(xa,276,xb,350),(cx+s*80,246))
        P["farm"+n]=cut(Lb,R(xa,346,xb,420),(cx+s*100,330))
        hx0,hx1=(0,cx-1) if s<0 else (cx,480)
        P["thigh"+n]=cut(Lb,R(hx0,414,hx1,500),(cx+s*34,412))
        P["shin"+n]=cut(Lb,R(hx0,496,hx1,600),(cx+s*36,484))
    # mãos separadas (punho giratório): punho fechado e mão aberta
    for kind,pv in(("fist",79),("open",118)):
        L=Image.new("RGBA",(120,140)); d=ImageDraw.Draw(L); E.hand_fn(d,(60,92),kind)
        for n,s in(("L",-1),("R",1)):
            P["hand"+n+"_"+kind]=cut(L,None,(60,pv),pad=6); P["hand"+n+"_"+kind]["gp"]=(cx+s*104,396-13)
    # cabeças (expressões = variantes da mesma peça)
    heads={}; Ls={}
    for ex,(eye,mo,kw) in FOXY_EXPR.items():
        L=Image.new("RGBA",(480,600)); d=ImageDraw.Draw(L); E.EX.clear(); E.EX.update(eye=eye,mouth=mo,**kw); E.foxy_head(d,hx,hy,eye,mo); E.EX.clear(); Ls[ex]=L
    bb=[L.getbbox() for L in Ls.values()]; box=(min(b[0] for b in bb)-10,min(b[1] for b in bb)-10,max(b[2] for b in bb)+10,max(b[3] for b in bb)+10)
    for ex,L in Ls.items(): heads[ex]=cut(L,None,(cx,hy+78),box=box)
    P["head"]=dict(img={k:v["img"] for k,v in heads.items()},pivot=heads["wide"]["pivot"],gp=(cx,hy+78))
    # a mão ativa é escolhida em runtime: guardamos fist e open como peças alternativas
    for n in("L","R"):
        P["hand"+n]=dict(img={"fist":P["hand"+n+"_fist"]["img"],"open":P["hand"+n+"_open"]["img"]},pivot=None,gp=P["hand"+n+"_fist"]["gp"])
        P["hand"+n]["pivot"]=P["hand"+n+"_fist"]["pivot"]; P["hand"+n]["pivots"]={"fist":P["hand"+n+"_fist"]["pivot"],"open":P["hand"+n+"_open"]["pivot"]}
    tree={"tail":("torso",0,0),"shinL":("thighL",1,0),"shinR":("thighR",1,0),"thighL":("torso",2,0),"thighR":("torso",2,0),"torso":(None,3,0),
          "uarmL":("torso",4,0),"uarmR":("torso",4,0),"farmL":("uarmL",5,0),"farmR":("uarmR",5,0),"handL":("farmL",6,0),"handR":("farmR",6,0),"head":("torso",7,0)}
    save("foxy",P,tree); return P
def ballora_rig():
    cx=240; hx,hy=240,232; P={}
    E.BE.clear(); E.BE.update(noarcs=1,raw=1)
    Lb=E.ballora(eyes="closed"); 
    P["torso"]=cut(Lb,R(0,296,480,446),(cx,440))
    P["skirt"]=cut(Lb,R(0,440,480,574),(cx,444))
    for n,s in(("L",-1),("R",1)):
        lx=cx+s*30; hx0,hx1=(0,cx-1) if s<0 else (cx,480)
        P["thigh"+n]=cut(Lb,R(hx0,566,hx1,636),(lx,560))
        P["shin"+n]=cut(Lb,R(hx0,628,hx1,780),(lx,624))
    # cabeças/expressões
    HE={"serene":dict(eye='closed',mouth='serene'),"smile":dict(eye='closed',mouth='smile'),"open":dict(eye='open',mouth='open',brow=(-5,-6)),"flat":dict(eye='open',mouth='flat',brow=(8,6)),"gasp":dict(eye='open',mouth='open',brow=(-8,-10)),"dizzy":dict(eye='closed',mouth='flat',brow=(6,4))}
    heads={}; Ls={}
    for k,kw in HE.items():
        E.BE.clear(); E.BE.update(noarcs=1,raw=1,**kw); Lh=E.ballora(); m=Image.new("L",Lh.size,0); ImageDraw.Draw(m).rectangle([0,0,480,304],fill=255)
        a=np.array(Lh); a[...,3]=np.where(np.array(m)>0,a[...,3],0); Ls[k]=Image.fromarray(a,"RGBA")
    E.BE.clear(); bb=[L.getbbox() for L in Ls.values()]; box=(min(b[0] for b in bb)-10,min(b[1] for b in bb)-10,max(b[2] for b in bb)+10,max(b[3] for b in bb)+10)
    for k,L in Ls.items(): heads[k]=cut(L,None,(cx,300),box=box)
    P["head"]=dict(img={k:v["img"] for k,v in heads.items()},pivot=heads["serene"]["pivot"],gp=(cx,300))
    # braços novos, articulados (ombro, cotovelo, mão), no estilo da Ballora
    SKp,LVp,B=E.SK,E.LV,E.BKP
    for n,s in(("L",-1),("R",1)):
        u=Image.new("RGBA",(120,170)); d=ImageDraw.Draw(u); E.limb(d,(60,30),(60,118),34,SKp); d.ellipse([40,12,80,48],fill=B[1],outline=E.INK); d.rounded_rectangle([40,70,80,96],5,fill=LVp[1],outline=LVp[0])
        d.ellipse([42,102,78,134],fill=B[1],outline=E.INK)
        P["uarm"+n]=cut(u,None,(60,30),pad=6); P["uarm"+n]["gp"]=(cx+s*76,352)
        f=Image.new("RGBA",(120,160)); d=ImageDraw.Draw(f); E.limb(d,(60,24),(60,104),30,SKp); d.rounded_rectangle([42,60,78,100],6,fill=LVp[1],outline=LVp[0]); d.rounded_rectangle([42,44,78,56],4,fill=B[1],outline=E.INK)
        P["farm"+n]=cut(f,None,(60,24),pad=6); P["farm"+n]["gp"]=(cx+s*76,352+88)
        h=Image.new("RGBA",(120,120)); d=ImageDraw.Draw(h); d.ellipse([34,14,86,62],fill=SKp[1],outline=SKp[0],width=2)
        for k,a in enumerate((-18,-6,6,18)):
            p0=(48+k*8,50); p1=(p0[0]+math.sin(math.radians(a))*36,p0[1]+math.cos(math.radians(a))*36); E.limb(d,p0,p1,10,SKp); d.ellipse([p1[0]-4,p1[1]-3,p1[0]+4,p1[1]+4],fill="#4a7ae0")
        P["hand"+n]=cut(h,None,(60,20),pad=6); P["hand"+n]["gp"]=(cx+s*76,352+88+80)
    tree={"shinL":("thighL",1,0),"shinR":("thighR",1,0),"thighL":("torso",2,0),"thighR":("torso",2,0),"torso":(None,3,0),"skirt":("torso",4,0),
          "uarmL":("torso",5,0),"uarmR":("torso",5,0),"farmL":("uarmL",6,0),"farmR":("uarmR",6,0),"handL":("farmL",7,0),"handR":("farmR",7,0),"head":("torso",8,0)}
    save("ballora",P,tree); return P
if __name__=="__main__":
    foxy_rig(); ballora_rig(); print("ok")
