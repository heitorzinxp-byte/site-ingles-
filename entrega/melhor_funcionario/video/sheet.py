import sys
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib, r2
from PIL import Image
import warp
ts=[float(a) for a in sys.argv[1:] if not a.startswith('-')]
if '-o' in sys.argv: ts=[warp.new_of_old(t) for t in ts]
sc=float([a for a in sys.argv if a.startswith('-s')][0][2:]) if any(a.startswith('-s') for a in sys.argv) else .4
n=len(ts); cols=min(n,6); rows=(n+cols-1)//cols
w,h=int(1080*sc),int(1920*sc)
S=Image.new('RGB',(cols*w,rows*h))
for i,t in enumerate(ts):
    f=r2.frame_new(t).convert('RGB').resize((w,h)); S.paste(f,((i%cols)*w,(i//cols)*h))
S.save('/tmp/claude-0/s/519464560504/scratchpad/fn7/sheetX.png')
