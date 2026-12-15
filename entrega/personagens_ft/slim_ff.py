import pickle,numpy as np
from PIL import Image
import enhance as EN
c=pickle.load(open('cuts.pkl','rb')); im=c['ff']
nat=im.resize((im.width//2,im.height//2),Image.NEAREST)            # grade nativa (blocos de 2 px)
a=np.array(nat); H,W=a.shape[:2]; cx=W/2.0
pts=[(0,.96),(60,.96),(88,.90),(95,.78),(118,.74),(145,.70),(168,.76),(176,.82),(H,.86)]
ys=np.arange(H); prof=np.interp(ys,[p[0] for p in pts],[p[1] for p in pts])
# alonga as pernas (a partir de y>=176) em 14% para um corpo mais esguio
out=np.zeros_like(a)
for y in range(H):
    s=prof[y]; xs=np.clip((np.arange(W)-cx)/s+cx,0,W-1).round().astype(int); row=a[y,xs]
    # fora do intervalo original, transparente
    inside=(np.abs((np.arange(W)-cx)/s)<=cx); row[~inside]=0; out[y]=row
img=Image.fromarray(out,'RGBA')
leg0=176; top=img.crop((0,0,W,leg0)); leg=img.crop((0,leg0,W,H)); leg=leg.resize((W,int(leg.height*1.16)),Image.NEAREST)
full=Image.new('RGBA',(W,top.height+leg.height),(0,0,0,0)); full.alpha_composite(top,(0,0)); full.alpha_composite(leg,(0,leg0))
full=full.crop(full.getbbox()); big=full.resize((full.width*2,full.height*2),Image.NEAREST)
pickle.dump(big,open('ff_slim.pkl','wb'))
e=EN.enhance(EN.pad(big),'ff'); e.save('ff_slim_enh.png')
cmp=Image.new('RGBA',(im.width+e.width+60,max(im.height,e.height)+16),(26,20,40,255)); cmp.alpha_composite(EN.pad(im),(0,0)); cmp.alpha_composite(e,(im.width+60,0)); cmp.convert('RGB').save('ff_cmp.png'); print(big.size,im.size)
