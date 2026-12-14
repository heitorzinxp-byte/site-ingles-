import sys,subprocess; sys.path.insert(0,'/tmp/claude-0/s/519464560504/scratchpad/foxy/work')
import build
from build import *
from tmap import DELTA
N=int((TEND+DELTA)*FPS)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',WK+'/v.mp4'],stdin=subprocess.PIPE)
for n in range(N):
    p.stdin.write(frame(n).tobytes())
    if n%240==0: print(n,N,flush=True)
p.stdin.close(); p.wait(); print('done')
