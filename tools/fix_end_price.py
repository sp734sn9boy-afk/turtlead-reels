import sys,subprocess,numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
W,H,FPS=1080,1920,30
def probe(f):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
dur=probe(src)
raw=subprocess.check_output(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'])
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
n=len(fr); L=fr[-1].astype(np.float32)
INT=np.array([13,23,59],np.float32); BOR=np.array([54,203,237],np.float32)
# --- build patched final frame P ---
P=L.copy()
x0,x1,y0,y1=109,966,840,1030
crop=L[y0:y1,x0:x1].copy()
# remove border pixels (left 5 cols) that are not yellow
for x in range(0,5):
    col=crop[:,x]
    yel=(col[:,0]>120)&(col[:,2]<col[:,0]-40)
    col[~yel]=INT
    crop[:,x]=col
cy_=(crop[:,:,2]>120)&(crop[:,:,1]>100)&(crop[:,:,0]<120)
crop[cy_]=INT
img=Image.fromarray(crop.astype(np.uint8))
# bbox of non-background content
d=np.abs(crop-INT).sum(2)>40
ys,xs=np.nonzero(d); bx0,bx1,by0,by1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
content=img.crop((bx0,by0,bx1,by1))
s=0.84
cw,ch=int(content.width*s),int(content.height*s)
content=content.resize((cw,ch),Image.LANCZOS)
P[y0:y1,114:966]=INT
P[y0:y1,110:114]=BOR
P[860:1000,100:110]=L[860:1000,88:98]
cy=(y0+by0+y0+by1)/2
px=int(540-cw/2); py=int(cy-ch/2)
P[py:py+ch,px:px+cw]=np.asarray(content,np.float32)
P[990:1016,185:210]=INT
# --- apply with fade alpha ---
start=max(0,n-int(4*FPS)); F0=fr[start].astype(np.float32)
D=L-F0; den=(D*D).sum()
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',src,
  '-map','0:v','-map','1:a','-c:v','libx264','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-preset','medium','-crf','18',
  '-g','60','-c:a','copy','-movflags','+faststart','-shortest',dst],stdin=subprocess.PIPE)
for i in range(n):
    f=fr[i]
    if i>=start:
        F=f.astype(np.float32)
        a=float(np.clip(((F-F0)*D).sum()/den,0,1))
        if a>0.02:
            f=np.clip(F+a*(P-L),0,255).astype(np.uint8)
    proc.stdin.write(np.ascontiguousarray(f).tobytes())
proc.stdin.close(); proc.wait()
Image.fromarray(P.astype(np.uint8)).save(dst+'.end.png')
print('ok',dst,proc.returncode,(px,py,cw,ch))
