import sys, math, io, subprocess
sys.path.insert(0,'/tmp/flat'); sys.path.insert(0,'/tmp/toon')
import numpy as np, cairo
from flat import *
import voice
FPS=24; DUR=11.8; N=int(DUR*FPS)+1; W,H=1280,720; GY=620
SEAT=96; K=1.3
class Actor:
    def __init__(a,name,xk,fk,emok,gest,sitk,lines,f0,seed):
        a.n=name;a.p=CH[name];a.xk=xk;a.fk=fk;a.emok=emok;a.gest=gest;a.sitk=sitk;a.seed=seed
        a.X=[kf(i/FPS,xk) for i in range(N)]
        a.PH=[0.0]
        for i in range(1,N): a.PH.append(a.PH[-1]+math.pi*abs(a.X[i]-a.X[i-1])/(a.p['stride']*1.3)/2.0)
        a.sp=[0]+[(a.X[i]-a.X[i-1])*FPS for i in range(1,N)]
        a.wave=np.zeros(int(DUR*voice.SR))
        for (t0,t1,txt,laugh) in lines:
            n=max(3,int(len(txt)*0.42)); y=voice.synth_line(n,t1-t0,f0,seed+n,laugh); i0=int(t0*voice.SR); a.wave[i0:i0+len(y)]+=y[:len(a.wave)-i0]
        a.mo,a.mw=voice.mouth_track(a.wave,voice.SR,FPS,N)
    def state(a,t):
        i=min(int(round(t*FPS)),N-1); p=a.p
        f=kf(t,a.fk); sit=kf(t,a.sitk); w=min(1,abs(a.sp[i])/70)*(1-sit)
        ph=a.PH[i]
        st=dict(f=f,sit=sit,X=a.X[i],ph=ph,walk=w,seat=SEAT)
        st['bob']=abs(math.sin(ph))*7*w+ 2*math.sin(t*2.2+a.seed)*(1-w)
        st['tilt']=math.sin(ph)*0.03*w*(1 if f>=0 else -1)+0.02*math.sin(t*1.6+a.seed)
        st['htilt']=0.04*math.sin(t*1.9+a.seed*2)
        st['emo']=emo_at(t,a.emok); em=st['emo']
        st['blink']=1.0 if ((t+a.seed*0.41)%3.3)<0.12 else 0.0
        st['gaze']=0; st['gazey']=0
        st['mouth']=float(a.mo[i]); st['mwide']=float(a.mw[i])
        if em['smile']>0.7 and st['mouth']<0.12: st['mouth']=0.2
        if em['open']>1.2 and st['mouth']<0.3: st['mouth']=0.5; st['mwide']=-1
        # arms: screen sides a(-1) / b(+1)
        sg=1 if f>=0 else -1
        arms={}
        for side in (-1,1):
            sw=math.sin(ph+(0 if side==1 else math.pi))*0.5*w*f
            a1=side*0.10+sw; a2=a1+0.25*sg*w+side*0.04
            for (g0,g1,kind,which) in a.gest:
                if (which==side or which==0):
                    e=sstep((t-g0)/0.3)*(1-sstep((t-g1)/0.3))
                    if e>0:
                        if kind=='wave': T=(side*2.3+0.25*math.sin(t*13), side*2.3+0.45*math.sin(t*13+1))
                        elif kind=='open': T=(side*0.9,side*1.15+0.15*math.sin(t*4))
                        elif kind=='point': T=(side*1.35,side*1.45); st['pointer']=side
                        elif kind=='cheer': T=(side*2.5,side*2.8)
                        elif kind=='hips': T=(side*0.7,-side*0.1)
                        a1=lerp(a1,T[0],e); a2=lerp(a2,T[1],e)
            arms[side]=(a1,a2)
        st['arms']={-1:arms[-1],1:arms[1]}
        # emotion squash
        st['headdy']=-4*abs(math.sin(t*9))*(1 if em['smile']>0.9 and st['mouth']>0.3 else 0)
        return st
def bench(ctx):
    cx=1005; w=430; SE=SEAT*K
    c=(0.74,0.50,0.30); d=(0.58,0.38,0.24)
    ctx.set_source_rgb(*d)
    for x in (cx-w/2+20,cx+w/2-52): ctx.rectangle(x,GY-SE,36,SE); ctx.fill()
    ctx.new_path(); rrect(ctx,cx-w/2,GY-SE-170,w,38,14); ctx.set_source_rgb(*c); ctx.fill()
    ctx.new_path(); rrect(ctx,cx-w/2,GY-SE-108,w,38,14); ctx.fill()
    ctx.new_path(); rrect(ctx,cx-w/2-14,GY-SE-4,w+28,34,14); ctx.set_source_rgb(*d); ctx.fill()
def background():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    c.set_source_rgb(*rgb('#BFE6F2')); c.paint()
    circ(c,1090,110,52,rgb('#FFE08A'))
    for x,y,r in((120,150,40),(180,140,52),(250,152,38)): circ(c,x,y,r,(1,1,1))
    for x,y,r,col in((220,GY-40,230,'#8CCB8B'),(760,GY-30,300,'#9AD39A'),(1180,GY-30,240,'#8CCB8B')): circ(c,x,y,r,rgb(col))
    c.set_source_rgb(*rgb('#6DB36F')); c.rectangle(0,GY-6,W,H); c.fill()
    c.set_source_rgb(*rgb('#E9D6A8')); c.new_path(); c.move_to(0,GY+24); c.line_to(W,GY+16); c.line_to(W,GY+80); c.line_to(0,GY+92); c.close_path(); c.fill()
    for x in (90,):
        c.set_source_rgb(*rgb('#8B5E3C')); c.rectangle(x-14,GY-210,28,214); c.fill()
        for dx,dy,r in((0,-250,90),(-60,-215,62),(62,-215,62)): circ(c,x+dx,GY+dy,r,rgb('#58B368'))
    return s
def cast():
    lina=Actor('lina',xk=[(0,-120),(2.4,300),(5.5,300),(8.0,890),(20,890)],
      fk=[(0,1),(2.2,1),(2.9,0.5),(5.4,0.5),(5.9,1),(7.8,1),(8.4,0),(20,0)],
      emok=[(0,'neutral'),(2.6,'happy'),(4.4,'laugh'),(5.2,'happy'),(8.6,'neutral'),(10.2,'laugh')],
      gest=[(2.7,3.7,'wave',1),(4.5,5.3,'cheer',0)],sitk=[(0,0),(8.5,0),(9.2,1),(20,1)],
      lines=[(2.9,4.1,'مرحبا سمير كيف حالك',False),(4.5,5.3,'هاهاها',True),(10.2,11.0,'اتفقنا هيا',True)],f0=235,seed=3)
    sam=Actor('samir',xk=[(0,1400),(2.4,700),(5.6,700),(8.0,1100),(20,1100)],
      fk=[(0,-1),(2.2,-1),(2.9,-0.5),(5.5,-0.5),(6.0,1),(7.8,1),(8.4,0),(20,0)],
      emok=[(0,'neutral'),(2.4,'surprised'),(3.7,'surprised'),(4.2,'happy'),(8.6,'neutral'),(9.0,'sad'),(10.0,'happy')],
      gest=[(4.3,5.3,'open',0),(9.2,10.2,'hips',1)],sitk=[(0,0),(8.5,0),(9.2,1),(20,1)],
      lines=[(4.3,5.3,'يا الله ليلى ما اجمل المفاجاة',False),(9.3,10.2,'بشرط انت تحكين القصة',False)],f0=118,seed=7)
    return lina,sam
def frame(t,bg,acts):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.set_source_surface(bg,0,0); c.paint(); bench(c)
    for a in acts:
        # shadow
        st=a.state(t); circ(c,st['X'],GY+6,70*0+a.p['bw']*0.62,(0.2,0.3,0.2),sx=1,alpha=0.0)
        c.save(); c.translate(st['X'],GY+8); c.scale(1,0.12); c.arc(0,0,a.p['bw']*0.7*K,0,6.2832); c.restore(); c.set_source_rgba(0.1,0.25,0.15,0.22); c.fill()
        draw_char(c,a.n,st,GY)
    return s
if __name__=='__main__':
    acts=cast(); bg=background()
    mode=sys.argv[1]
    if mode=='still':
        from PIL import Image
        ims=[]
        for t in [float(x) for x in sys.argv[3:]]:
            b=io.BytesIO(); frame(t,bg,acts).write_to_png(b); b.seek(0); ims.append(Image.open(b).convert('RGB').resize((640,360)))
        Wd=Image.new('RGB',(1280,360*((len(ims)+1)//2)))
        for i,im in enumerate(ims): Wd.paste(im,((i%2)*640,(i//2)*360))
        Wd.save(sys.argv[2])
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','/tmp/flat/silent.mp4'],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(bytes(frame(i/FPS,bg,acts).get_data()))
        p.stdin.close(); p.wait()
        voice.write_wav('/tmp/flat/voice.wav',acts[0].wave*0.9+acts[1].wave*0.9)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/flat/silent.mp4','-i','/tmp/flat/voice.wav','-c:v','copy','-c:a','aac','-shortest',sys.argv[2]])
