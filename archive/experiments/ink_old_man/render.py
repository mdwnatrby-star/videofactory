import sys,math,subprocess,numpy as np,cairo
sys.path.insert(0,'/tmp/ink')
from inkrig import *
import anim
W,H=1280,720
def paper():
    rng=np.random.default_rng(3)
    base=np.zeros((H,W,3)); base[:]=(0.93,0.88,0.77)
    yy,xx=np.mgrid[0:H,0:W]; vig=1-0.20*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    n=rng.normal(0,0.012,(H,W,1)); 
    from scipy.ndimage import gaussian_filter
    blot=gaussian_filter(rng.normal(0,1,(H,W)),60)[...,None]*0.05
    img=np.clip(base*vig[...,None]+n+blot,0,1)
    a=np.dstack([img[...,2],img[...,1],img[...,0],np.ones((H,W))])
    a=(a*255).astype(np.uint8)
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); s.flush(); buf=s.get_data(); buf[:]=a.tobytes(); s.mark_dirty(); return s
def make(t,bg,om,camx):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    c.set_source_surface(bg,0,0); c.paint()
    st=anim.state(t)
    om.gy=650
    cx=W/2-camx*om.S
    # ground scribbles
    ink=Ink(c); import random
    r=random.Random(9)
    for k in range(16):
        y=om.gy+4+k*5.5; x0=cx+(-300+r.uniform(-80,80))*om.S*0.3-120+camx*om.S*0
        ink.line([(r.uniform(-40,300),y),(r.uniform(700,1320),y+r.uniform(-1,1))],lw=0.8,alpha=0.10+0.05*(k<3),amp=0.5)
    ink.line([(0,om.gy),(W,om.gy+1)],lw=1.4,alpha=.35,amp=1.0)
    # stool
    if t>11.5:
        sx=anim.X[min(int(round(11.5*24)),len(anim.X)-1)]
        sx=anim.X[int(12.8*24)]+8
        p=lambda x,y: (cx+x*om.S,om.gy-y*om.S)
        # legs
        for dx in(-9,9):
            for dz,col in((-6,0),(6,1)):
                ink.shape(ribbon([p(sx+dx,48),p(sx+dx*1.25,0)],[1.7*om.S,1.4*om.S]),(0.55,0.4,0.27),lw=1.8,key=300+dx)
        ink.shape([p(sx-14,50),p(sx+14,50),p(sx+13,46),p(sx-13,46)],(0.62,0.46,0.31),lw=2.1,hatch=.3,key=310)
    om.draw(c,st,cx); return s
if __name__=='__main__':
    om=OldMan(S=2.9); bg=paper()
    mode=sys.argv[1]
    if mode=='still':
        t=float(sys.argv[2]); cam=float(sys.argv[4]) if len(sys.argv)>4 else anim.state(t)['X']
        make(t,bg,om,cam).write_to_png(sys.argv[3])
    else:
        out=sys.argv[2]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out],stdin=subprocess.PIPE)
        cam=anim.X[0]
        for i in range(anim.N):
            t=i/24; target=anim.state(t)['X']; cam+=(target-cam)*0.12
            s=make(t,bg,om,cam); p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); p.wait()
