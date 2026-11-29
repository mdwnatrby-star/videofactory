import math,subprocess,os,random,shutil
from front import *
import walk
from walk import pose, floor_marks
W,H=720,1280
PF=build_front(); PS,ORD_S=build_side()
bg=make_bg((W,H))
def vf(sx=1.0,s=1.9): return np.array([[s*sx,0,360-s*sx*470],[0,s,1010-s*508],[0,0,1]])
def vs(sx=1.0,s=1.9): return np.array([[s*sx,0,360-s*sx*805],[0,s,1010-s*505],[0,0,1]])
random.seed(4); mshape=[random.choice([0,0.35,0.7,1.0,0.5]) for _ in range(40)]
frames=[]
def front_frame(i,head,talk,sleeve=0,fore=0,sx=1.0):
    set_head(PF,head); PF['sleeve'].rot=sleeve; PF['fore'].rot=fore
    PF['body'].ty=-1.2*math.sin(i/12.0)
    m=PF['mouth']
    if talk:
        v=mshape[(i//3)%40]; m.vis=v>0 and head==0; m.sy=max(v,0.05); m.sx=0.7
    else: m.vis=False
    order=[k for k in ORDER if not k.startswith('head') or PF[k].vis]
    return render([PF[k] for k in order],vf(sx),(W,H),bg)
def ease(t): return t*t*(3-2*t)
i=0
for k in range(36): frames.append(front_frame(i,0,True)); i+=1
for k in range(24): frames.append(front_frame(i,1,True)); i+=1   # sad (mouth hidden on sad head: only expression)
for k in range(48):
    t=k/47; a=ease(min(1,k/12))*(1 if k<36 else 1-ease((k-36)/11))
    frames.append(front_frame(i,3 if 12<k<36 else 0,k<12 or k>36,sleeve=-38*a,fore=-48*a)); i+=1
for k in range(8): frames.append(front_frame(i,0,False,sx=1-0.92*ease((k+1)/8))); i+=1
nside=72
for k in range(nside):
    ph=2*math.pi*k/24
    pose(PS,ph)
    sx=0.08+0.92*ease(min(1,(k+1)/8))
    im=render([PS[o] for o in ORD_S],vs(sx),(W,H),floor_marks(bg.copy(),k))
    frames.append(im)
shutil.rmtree('df',ignore_errors=True); os.makedirs('df')
for n,f in enumerate(frames): f.save(f'df/f{n:04d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i','df/f%04d.png','-pix_fmt','yuv420p','-crf','18','rebuild_oldman_demo.mp4'])
print(len(frames))
sel=[10,20,40,60,86,100,118,125,140,170]
sel=[s for s in sel if s<len(frames)]
c=Image.new('RGB',(240*len(sel),427))
for k,s in enumerate(sel): c.paste(frames[s].resize((240,427)),(k*240,0))
c.save('demo_sheet.png'); print(sel)
