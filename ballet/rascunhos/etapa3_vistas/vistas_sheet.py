import estilo as E, vistas as V
from PIL import Image, ImageDraw, ImageFont
def mirror(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
def squash(im,k): return im.resize((max(1,int(im.width*k)),im.height),Image.NEAREST)
def vistas_foxy(arm_l="wave",arm_r="hip"):
    E.EX.clear(); fr=E.foxy(arm_l=arm_l,arm_r=arm_r)
    E.EX.update(yaw=16); t34=squash(E.foxy(arm_l=arm_l,arm_r=arm_r),.88); E.EX.clear()
    lado=V.foxy_lado()
    E.EX.update(back=1); bk=E.foxy(arm_l="down",arm_r="down"); E.EX.clear()
    return dict(frente=fr,tres_quartos=t34,perfil=lado,costas=bk)
def vistas_ballora():
    E.BE.clear(); fr=E.ballora()
    E.BE.update(yaw=14); t34=squash(E.ballora(),.88); E.BE.clear()
    lado=V.ballora_lado()
    E.BE.update(back=1); bk=E.ballora(); E.BE.clear()
    return dict(frente=fr,tres_quartos=t34,perfil=lado,costas=bk)
def folha(vs,nome,out,sc=3):
    pad=18; items=list(vs.items()); w=sum(i.width*sc for _,i in items)+pad*(len(items)+1); h=max(i.height for _,i in items)*sc+pad*2+30
    S=Image.new("RGB",(w,h),(26,20,40)); d=ImageDraw.Draw(S); x=pad
    for k,im in items:
        b=im.resize((im.width*sc,im.height*sc),Image.NEAREST); S.paste(b,(x,pad+26),b); d.text((x,pad),f"{nome} · {k.replace('_',' ')}",fill=(230,220,240)); x+=b.width+pad
    S.save(out)
if __name__=="__main__":
    E.FS=0.5
    f=vistas_foxy(); b=vistas_ballora()
    folha(f,"Funtime Foxy","vistas_foxy.png",2); folha(b,"Ballora","vistas_ballora.png",2)
    print({k:v.size for k,v in f.items()},{k:v.size for k,v in b.items()})
