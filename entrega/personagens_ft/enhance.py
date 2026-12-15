import pickle,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
OUT=(34,14,30)
RIM={'ball':(120,150,255),'foxy':(255,130,190),'ff':(220,120,255),'enn':(255,170,80)}
def shift(m,dy,dx): return np.roll(np.roll(m,dy,0),dx,1)
def enhance(im,key,blk=2):
    a=np.array(im).astype(float); al=a[...,3]>0; h,w=al.shape
    rgb=a[...,:3]
    # 1) cor: saturação e contraste leves (pixel art mais vivo, sem borrar)
    pil=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)); pil=ImageEnhance.Color(pil).enhance(1.10); pil=ImageEnhance.Contrast(pil).enhance(1.07); rgb=np.array(pil).astype(float)
    # 2) luz de cima-esquerda: realce nas bordas iluminadas, sombra nas bordas opostas (blocos de 'blk' px para respeitar a grade)
    up=shift(al,blk,0)==0; lf=shift(al,0,blk)==0; dn=shift(al,-blk,0)==0; rt=shift(al,0,-blk)==0
    # (np.roll traz de fora; 'up' = pixel sem vizinho acima)
    hi=al&(up|lf); sh=al&(dn|rt)
    rgb[hi]=rgb[hi]+(255-rgb[hi])*.22; rgb[sh]*=.78
    # 3) oclusão: pixels que tem vizinho transparente em 2 lados já cobertos; escurecimento vertical suave (pés mais escuros)
    yy=np.linspace(0,1,h)[:,None]; rgb*= (1.04-.14*yy)[...,None]
    # 4) rim light colorido no lado direito (cor do personagem)
    rim=al&rt; col=np.array(RIM[key],float); rgb[rim]=rgb[rim]*.55+col*.45
    # 5) contorno escuro externo (2px = 1 bloco)
    m=al.copy(); dil=m.copy()
    for d in range(1,blk+1):
        for dy,dx in ((d,0),(-d,0),(0,d),(0,-d),(d,d),(-d,-d),(d,-d),(-d,d)): dil|=shift(m,dy,dx)
    out=np.zeros((h,w,4),np.uint8); out[dil&~m]=(*OUT,255); out[m,:3]=np.clip(rgb[m],0,255).astype(np.uint8); out[m,3]=255
    return Image.fromarray(out,'RGBA')
def pad(im,n=8):
    o=Image.new('RGBA',(im.width+2*n,im.height+2*n),(0,0,0,0)); o.alpha_composite(im,(n,n)); return o
if __name__=='__main__':
    c=pickle.load(open('cuts.pkl','rb'))
    E={k:enhance(pad(c[k]),k) for k in ('ball','foxy','ff','enn')}
    pickle.dump(E,open('enh.pkl','wb'))
    S=Image.new('RGBA',(sum(E[k].width for k in E)+200,max(E[k].height for k in E)+40),(26,20,40,255)); x=40
    for k in ('ball','foxy','ff','enn'):
        S.alpha_composite(E[k],(x,S.height-E[k].height-20)); x+=E[k].width+40
    S.convert('RGB').save('enh_prev_full.png')
    # comparação antes/depois de cada um (cabeça ampliada)
    for k in ('ball','foxy','ff','enn'):
        b=pad(c[k]); a=E[k]; both=Image.new('RGBA',(b.width+a.width+30,max(b.height,a.height)),(26,20,40,255)); both.alpha_composite(b,(0,0)); both.alpha_composite(a,(b.width+30,0)); both.convert('RGB').crop((0,0,both.width,min(both.height,520))).save(f'cmp_{k}.png')
