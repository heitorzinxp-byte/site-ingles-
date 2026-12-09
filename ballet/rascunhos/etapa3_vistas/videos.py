import math, subprocess, sys
from PIL import Image
import estilo as E, vistas as V, props2 as P
from props import caixa, palco
from vistas_sheet import vistas_foxy, vistas_ballora, mirror
def pipe(frames_fn,n,out,fps=30):
    cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(fps),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium","-movflags","+faststart",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(n):
        fr=frames_fn(i/fps,i).convert("RGB"); fr=fr.resize((1080,1920),Image.NEAREST); p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
E.FS=0.3
Bg=palco(); W,H=Bg.size
# ---------------- vídeo 1: giro (turnaround) ----------------
F=vistas_foxy(); B=vistas_ballora()
def pick(vs,theta):
    k=int(((theta%360)+22.5)//45)%8
    seq=[("frente",0),("tres_quartos",0),("perfil",0),("costas",0),("costas",0),("costas",1),("perfil",1),("tres_quartos",1)]
    # 3/4 de costas: costas levemente espremidas
    name,m=seq[k]; im=vs[name]
    if k in(3,5): im=im.resize((int(im.width*.88),im.height),Image.NEAREST)
    return mirror(im) if m else im
def giro(t,i):
    fr=Bg.copy(); 
    for vs,cx,spd,ph,sm in((F,190,360/2.0,0,0),(B,350,360/1.1,45,1)):
        th=ph+spd*t; im=pick(vs,th); bob=int(1.5*math.sin(t*6)) if vs is B else 0
        fr.alpha_composite(im,(int(cx-im.width/2),708-im.height+bob))
        if vs is B:   # rastro de giro rápido
            g=pick(vs,th-spd/30); g=g.copy(); g.putalpha(g.getchannel("A").point(lambda v:int(v*.35))); fr.alpha_composite(g,(int(cx-g.width/2),708-g.height+bob))
    return fr.crop((90,150,450,790))
pipe(giro,150,"video_giro_vistas.mp4")
# ---------------- vídeo 2: abertura com pulso girando ----------------
E.EX.clear(); E.EX.update(nohand=1,eye='wide',mouth=8); Fx=E.foxy(arm_l='down',arm_r='down'); E.EX.clear()
hand,piv=E.hand_sprite(); Ba=E.ballora(); C=caixa(); Mi1=P.com_placas(0,None); Mi2=P.com_placas(0,0)
cxp=W//2-C.width//2+10; cyp=300
big0=P.placa(0); big0=big0.resize((big0.width*4,big0.height*4),Image.NEAREST)
fxr=Fx.rotate(180,expand=True); fy=708-fxr.height; fxp=cxp-30
def abertura(t,i):
    if t<0.35:
        f0=Bg.copy(); k=1+int(2*max(0,0.12-t)/0.12); f0.alpha_composite(big0,(W//2-big0.width//2+(k%2)*3,200)); 
        if t<0.07: f0=Image.blend(f0.convert("RGB"),Image.new("RGB",f0.size,(255,255,255)),.55).convert("RGBA")
        return f0
    u=t-0.35; z=max(0.0,1-u/0.5)                    # recuo de câmera
    fr=Bg.copy(); dd=__import__("PIL.ImageDraw",fromlist=["ImageDraw"]).ImageDraw(fr)
    px0,px1=cxp+22,cxp+C.width-22
    dd.rectangle([px0,cyp+C.height-6,px1,690],fill=(46,24,42)); dd.rectangle([px0,cyp+C.height-6,px1-8,690],fill=(78,40,66))
    dd.rectangle([px0-14,676,px1+14,694],fill=(34,18,32)); dd.rectangle([px0-14,676,px1+10,690],fill=(94,50,78))
    for yy in range(cyp+C.height+14,676,26): dd.line([px0+4,yy,px1-12,yy],fill=(60,32,54),width=2)
    fr.alpha_composite(C,(cxp,cyp))
    Mi=Mi1 if t<3.0 else Mi2; bob=int(round(math.sin(t*5)))
    fr.alpha_composite(Mi,(W//2+10-Mi.width//2,cyp-Mi.height+36+bob))
    fr.alpha_composite(Ba,(W-Ba.width-50,708-Ba.height+(1 if int(t*3)%2 else 0)))
    shake=(int(math.sin(t*40)*1),0)
    fr.alpha_composite(fxr,(fxp+shake[0],fy))
    x,y=354*E.FS,396*E.FS; hx,hy=fxr.width-x,fxr.height-y; a=-(t*900)%360
    P.girar_mao(fr,hand,piv,(fxp+hx,fy+hy),angles=(a-80,a-40,a),alpha=(60,120,255))
    if z>0: 
        s=1+0.35*z; w,h=fr.size; c=fr.crop((int(w/2-w/2/s),int(h*0.45-h*0.45/s),int(w/2+w/2/s),int(h*0.45+h*0.55/s))).resize((w,h),Image.NEAREST); return c
    return fr
pipe(abertura,150,"video_abertura_pulso.mp4")
print("ok")
