import math, sys
from PIL import Image, ImageDraw, ImageFont
import estilo as E
from estilo import *
FONT=None
for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
    try: FONT=ImageFont.truetype(p,150); break
    except: pass
WOOD=("#3a1a30","#7a3a58","#b0607e"); BRASS=("#8a5a10","#e0a030","#ffe090")
def gancho():
    L=Image.new("RGBA",(120,200)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([34,6,86,56],8,fill=MT[0]); d.rounded_rectangle([34,6,82,52],8,fill=MT[1]); d.line([42,12,42,46],fill=MT[2],width=4)
    for y in(18,34): d.line([34,y,86,y],fill=MT[0],width=3)
    d.rounded_rectangle([46,54,74,96],6,fill=MT[0]); d.rounded_rectangle([46,54,70,92],6,fill=MT[1])
    pts=[(60,92),(60,130),(66,158),(84,176),(100,168),(102,148),(96,140)]
    for w,c in((16,MT[0]),(11,MT[1])):
        d.line(pts,fill=c,width=w,joint="curve")
        for p in pts: d.ellipse([p[0]-w//2,p[1]-w//2,p[0]+w//2,p[1]+w//2],fill=c)
    d.line([(58,100),(58,128),(62,150)],fill=MT[2],width=3)
    d.polygon([(92,142),(106,146),(100,124)],fill=MT[2],outline=MT[0])
    return finish(L)
def placa(n):
    L=Image.new("RGBA",(200,300)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([88,170,112,296],6,fill=WOOD[0]); d.rounded_rectangle([88,170,108,292],6,fill=WOOD[1])
    d.rounded_rectangle([4,4,196,190],14,fill="#2a2030"); d.rounded_rectangle([8,8,192,184],12,fill="#f6eede"); d.rounded_rectangle([8,8,184,176],12,fill="#fffaf0")
    d.rounded_rectangle([18,18,182,166],8,outline=("#c8a050"),width=4)
    t=str(n); f=ImageFont.truetype(FONT.path,150 if len(t)==1 else 110)
    bb=d.textbbox((0,0),t,font=f); tx=100-(bb[2]-bb[0])/2-bb[0]; ty=92-(bb[3]-bb[1])/2-bb[1]
    col="#d02828" if n in(0,) else ("#2a8a3a" if n==10 else "#1a1a2a")
    d.text((tx+4,ty+4),t,font=f,fill="#c8b890"); d.text((tx,ty),t,font=f,fill=col)
    return finish(L)
def caixa():
    L=Image.new("RGBA",(560,340)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([20,120,520,330],14,fill=WOOD[0]); d.rounded_rectangle([20,120,512,322],14,fill=WOOD[1]); d.rounded_rectangle([34,136,500,200],8,fill=WOOD[2])
    d.rounded_rectangle([20,100,520,140],10,fill=BRASS[0]); d.rounded_rectangle([20,100,514,134],10,fill=BRASS[1]); d.line([30,108,500,108],fill=BRASS[2],width=4)
    for x in range(60,500,60): d.ellipse([x-8,150,x+8,166],fill=BRASS[1],outline=BRASS[0],width=2)
    d.rounded_rectangle([60,220,480,300],10,fill=WOOD[0]); d.rounded_rectangle([64,224,472,294],10,fill="#4a2038")
    for x in range(80,460,26): d.rectangle([x,236,x+8,282],fill="#a89868")
    d.rounded_rectangle([14,318,526,338],6,fill=BRASS[0]); d.rounded_rectangle([14,318,520,334],6,fill=BRASS[1])
    for x in(40,500): d.rounded_rectangle([x-10,326,x+16,340],4,fill=BRASS[0])
    # manivela no lado direito
    d.rounded_rectangle([508,198,552,214],6,fill=MT[0]); d.rounded_rectangle([508,198,548,210],6,fill=MT[1])
    d.rounded_rectangle([536,150,552,214],6,fill=MT[0]); d.rounded_rectangle([536,150,548,210],6,fill=MT[1])
    d.ellipse([524,134,560,170],fill=RD[0]); d.ellipse([524,134,556,166],fill=RD[1]); d.ellipse([530,140,540,150],fill=RD[2])
    return finish(L)
def minireena():
    L=Image.new("RGBA",(260,320)); d=ImageDraw.Draw(L); cx=130
    part(d,[cx-34,200,cx+34,250],NV,ell=True,o=4)
    for s in(-1,1):
        part(d,[cx+s*14-12,244,cx+s*14+12,296],SK,10); d.polygon([(cx+s*14-14,290),(cx+s*14+14,290),(cx+s*14+10,314),(cx+s*14-12,314)],fill=NV[1],outline=NV[0])
    part(d,[cx-40,150,cx+40,214],SK,14); part(d,[cx-30,160,cx+30,196],NV,ell=True,o=4)
    pts=[(cx-96,214),(cx-62,238),(cx-30,214),(cx,242),(cx+30,214),(cx+62,238),(cx+96,214)]
    d.polygon([(cx-30,196),(cx+30,196)]+pts[::-1],fill=MG[0]); d.polygon([(cx-30,196),(cx+26,196)]+[(x-2,y-3) for x,y in pts[::-1]],fill=MG[1]); d.line(pts,fill="#f4e8f6",width=3)
    for x in(-62,0,62): d.ellipse([cx+x-6,236,cx+x+6,250],fill=GD[1],outline=GD[0],width=2)
    for s in(-1,1):
        limb(d,(cx+s*38,170),(cx+s*74,146),18,SK); limb(d,(cx+s*74,146),(cx+s*84,104),16,SK); d.ellipse([cx+s*84-12,92,cx+s*84+12,116],fill=SK[1],outline=SK[0])
    part(d,[cx-56,36,cx+56,150],SK,ell=True,o=5)
    d.pieslice([cx-58,24,cx+58,120],180,360,fill=NV[0]); d.pieslice([cx-56,24,cx+54,116],180,360,fill=NV[1]); part(d,[cx-18,4,cx+18,40],NV,ell=True,o=3)
    for i in range(7): t=i/6; d.ellipse([cx-40+t*80-3,64-18*(1-(2*t-1)**2)-3,cx-40+t*80+3,64-18*(1-(2*t-1)**2)+3],fill="#f0e4f4")
    for s in(-1,1):
        d.line([(cx+s*8,86),(cx+s*24,82),(cx+s*40,88)],fill=NV[1],width=5)
        d.arc([cx+s*24-16,92,cx+s*24+16,114],10,170,fill=INK,width=3)
        d.ellipse([cx+s*32-9,112,cx+s*32+9,128],fill="#d0409a")
        d.ellipse([cx+s*56-6,96,cx+s*56+6,112],fill=SK[1],outline=SK[0]); d.ellipse([cx+s*58-5,114,cx+s*58+5,124],fill=GD[1],outline=GD[0])
    d.ellipse([cx-12,126,cx+12,140],fill="#c8307a",outline="#6a0c40",width=2)
    return finish(L)
def palco(w=540,h=960):
    B=Image.new("RGB",(w,h)); d=ImageDraw.Draw(B)
    for y in range(h): t=y/h; d.line([(0,y),(w,y)],fill=(int(14+10*t),int(10+6*t),int(26+10*t)))
    for x in range(0,w,54): d.line([(x,0),(x,h*0.62)],fill=(22,16,40))
    d.rectangle([0,int(h*0.62),w,h],fill=(34,22,48)); d.line([(0,int(h*0.62)),(w,int(h*0.62))],fill=(70,50,90),width=2)
    for y in range(int(h*0.62)+14,h,22): d.line([(0,y),(w,y)],fill=(40,28,56))
    cone=Image.new("RGBA",(w,h)); c=ImageDraw.Draw(cone)
    c.polygon([(w//2-14,0),(w//2+14,0),(w//2+230,int(h*0.80)),(w//2-230,int(h*0.80))],fill=(255,236,170,52))
    c.polygon([(w//2-8,0),(w//2+8,0),(w//2+140,int(h*0.80)),(w//2-140,int(h*0.80))],fill=(255,244,200,34))
    c.ellipse([w//2-250,int(h*0.76),w//2+250,int(h*0.86)],fill=(255,236,170,60)); c.ellipse([w//2-160,int(h*0.775),w//2+160,int(h*0.845)],fill=(255,244,200,50))
    B=B.convert("RGBA"); B.alpha_composite(cone); return B
if __name__=="__main__":
    E.FS=0.4
    E.EX.clear(); E.EX.update(hook=1,eye='wide',mouth=8); F=foxy(arm_r='wave',arm_l='down'); E.EX.clear(); Ba=ballora(); G=gancho(); M=minireena(); C=caixa(); P=[placa(n) for n in(0,1,3,6,9,10)]
    print(F.size,Ba.size,G.size,M.size,C.size,P[0].size)
    S=Image.new("RGBA",(1500,520),(26,20,40,255)); x=20
    for im in [G]+P+[M]:
        b=im.resize((im.width*3,im.height*3),Image.NEAREST); S.alpha_composite(b,(x,20)); x+=b.width+14
    S.alpha_composite(C.resize((C.width*2,C.height*2),Image.NEAREST),(x,300)) if x<1000 else None
    S.convert("RGB").save("props1.png")
    # composição do gancho (quadro 0:02) em 540x960 lógico, x2
    Bg=palco(); fr=Bg.copy()
    fr.alpha_composite(C,(Bg.width//2-C.width//2+20,250)); fr.alpha_composite(M,(Bg.width//2-M.width//2-30,164))
    fr.alpha_composite(P[0],(Bg.width//2-M.width//2+34,96))
    fr.alpha_composite(Ba,(Bg.width//2+20,400)); 
    fx=F.rotate(180,expand=True); fr.alpha_composite(fx,(10,330))
    fr=fr.resize((1080,1920),Image.NEAREST); fr.convert("RGB").save("quadro_gancho.png")
