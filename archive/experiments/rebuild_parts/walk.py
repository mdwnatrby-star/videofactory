from side import *
import math,subprocess,os,sys
W,H=720,1280
S=1.9
def view(cx=0,ox=360,oy=1010):
    # sheet (800,505)->canvas (ox,oy)
    return np.array([[S,0,ox-S*805],[0,S,oy-S*505],[0,0,1]])
def floor_marks(bg,t):
    d=ImageDraw.Draw(bg); rng=np.random.default_rng(3)
    for i in range(40):
        x=(rng.integers(0,W*2)-t*9)%(W*1.5)-100; y=1010+rng.integers(-6,22)
        L=rng.integers(30,90); d.line([(x,y),(x+L,y+rng.integers(-2,3))],fill=(70,60,50),width=2)
    return bg
def pose(P,ph):
    s=math.sin(ph); c=math.cos(ph)
    P['legN'].tx=22*s; P['legF'].tx=14-22*s
    P['legN'].ty=-9*max(0,c); P['legF'].ty=-9*max(0,-c)
    P['legN'].rot=-7*c if c>0 else 0; P['legF'].rot=7*c if c<0 else 0
    P['body'].ty=-2.0*abs(s); P['body'].rot=0.8*s
    P['arm'].rot=9*s; P['head'].rot=-1.6*s-0.5*math.sin(2*ph)
    P['cane'].vis=False
if __name__=='__main__':
    P,order=build_side(); bg0=make_bg((W,H))
    frames=[]; N=48
    os.makedirs('wf',exist_ok=True)
    for i in range(N):
        ph=2*math.pi*i/(N/2)  # 2 steps cycles
        pose(P,ph); bg=floor_marks(bg0.copy(),i)
        im=render([P[k] for k in order],view(),(W,H),bg); im.save(f'wf/f{i:03d}.png')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i','wf/f%03d.png','-pix_fmt','yuv420p','walk_oldman.mp4'])
    sel=[0,6,12,18]; c=Image.new('RGB',(W*4//2,H//2))
    for k,i in enumerate(sel): c.paste(Image.open(f'wf/f{i:03d}.png').resize((W//2,H//2)),(k*W//2,0))
    c.save('walk_sheet.png')
