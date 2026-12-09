"""Motor de rig 2D (cinemática direta) para os recortes do canal. Ângulos em graus, horário positivo.
pose = {parte: ângulo_local, 'root': (x,y), 'rootang': graus, 'var': {parte: variante}, 'ground': y_do_chão}"""
import json, math, os
from PIL import Image
NE=Image.NEAREST; HERE=os.path.dirname(os.path.abspath(__file__))
rot=lambda v,a:(v[0]*math.cos(math.radians(a))-v[1]*math.sin(math.radians(a)),v[0]*math.sin(math.radians(a))+v[1]*math.cos(math.radians(a)))
class Rig:
    def __init__(s,name):
        s.J=json.load(open(f"{HERE}/{name}.rig.json")); s.P=s.J["parts"]; s.img={}
        for k,p in s.P.items(): s.img[k]={v:Image.open(f"{HERE}/{f}").convert("RGBA") for v,f in p["files"].items()}
        s.order=sorted(s.P,key=lambda k:s.P[k]["z"])
    def world(s,pose):
        W={}; root=pose.get("root",(0,0)); 
        def go(k):
            if k in W: return W[k]
            p=s.P[k]; a=pose.get(k,0)+p["rest"]
            if p["parent"] is None: pos=root; ang=a+pose.get("rootang",0)
            else:
                pp,pa=go(p["parent"]); o=rot(p["offset"],pa); pos=(pp[0]+o[0],pp[1]+o[1]); ang=pa+a
            W[k]=(pos,ang); return W[k]
        for k in s.P: go(k)
        return W
    def render(s,pose,size=(360,360),origin=None,foot_keys=("shinL","shinR")):
        """origin: ponto da tela onde fica o pivô raiz; se 'ground' no pose, ajusta a altura para os pés tocarem o chão."""
        pose=dict(pose); W=s.world(pose)
        if "ground" in pose:
            low=max(s._bottom(k,W,pose) for k in foot_keys); r=pose.get("root",(0,0)); pose["root"]=(r[0],r[1]+pose["ground"]-low); W=s.world(pose)
        canvas=Image.new("RGBA",size)
        s.last=W
        for k in s.order:
            if k in pose.get('hide',()): continue
            var=pose.get("var",{}).get(k) or ("base" if "base" in s.img[k] else list(s.img[k])[0]); im=s.img[k][var]
            pv=s.P[k]["pivots"].get(var) if s.P[k].get("pivots") else None; pv=pv or s.P[k]["pivot"]
            (x,y),ang=W[k]; r=im.rotate(-ang,expand=True,resample=NE,fillcolor=(0,0,0,0)) if abs(ang)>.01 else im
            v=rot((pv[0]-im.width/2,pv[1]-im.height/2),ang); np_=(r.width/2+v[0],r.height/2+v[1])
            canvas.alpha_composite(r,(int(round(x-np_[0])),int(round(y-np_[1])))) if x-np_[0]>-r.width and y-np_[1]>-r.height else None
        return canvas
    def _bottom(s,k,W,pose):
        var=pose.get("var",{}).get(k) or "base"; im=s.img[k].get(var) or list(s.img[k].values())[0]; (x,y),ang=W[k]
        pv=s.P[k]["pivot"]; r=im.rotate(-ang,expand=True,resample=NE) if abs(ang)>.01 else im
        v=rot((pv[0]-im.width/2,pv[1]-im.height/2),ang); return y-(r.height/2+v[1])+r.height
