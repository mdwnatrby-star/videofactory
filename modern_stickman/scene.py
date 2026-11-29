import os
import sys, math, io, subprocess, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cairo
from stick import *
import voice, places
import tempfile
TMP=tempfile.mkdtemp(prefix='msrender')
FPS=24; DUR=13.0; N=int(DUR*FPS)+1; W,H=1280,720; GY=630; K=1.25
def kf(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<b: return va+(vb-va)*sstep((t-a)/(b-a))
    return keys[-1][1]
class Actor:
    def __init__(a,cid,xk,fk,eyek,gazek,gest,lines,f0,seed,wav=None,smilek=None):
        a.cid=cid;a.p=resolve(REG[cid]);a.fk=fk;a.eyek=eyek;a.gazek=gazek;a.gest=gest;a.seed=seed;a.smilek=smilek or [(0,0)]
        a.X=[kf(i/FPS,xk) for i in range(N)]
        a.PH=[0.0]
        for i in range(1,N):
            f=kf(i/FPS,fk); d=1 if f>=0 else -1
            a.PH.append(a.PH[-1]+math.pi*(a.X[i]-a.X[i-1])*d/(2*a.p['stride']*K))
        a.sp=[0]+[(a.X[i]-a.X[i-1])*FPS for i in range(1,N)]
        if wav:
            y,sr=voice.read_wav(wav); a.wave=np.zeros(int(DUR*voice.SR)); a.wave[:min(len(y),len(a.wave))]=y[:len(a.wave)]
        else:
            a.wave=np.zeros(int(DUR*voice.SR))
            for (t0,t1,n,laugh) in lines:
                y=voice.synth_line(n,t1-t0,f0,seed+n,laugh); i0=int(t0*voice.SR); a.wave[i0:i0+len(y)]+=y[:len(a.wave)-i0]
        a.mo,a.mw=voice.mouth_track(a.wave,voice.SR,FPS,N)
        # ponytail spring (lag behind body motion)
        a.tail=[0.0]; v=0.0; ang=0.0
        for i in range(1,N):
            acc=-60*ang-9*v-0.02*a.sp[i]*(1 if kf(i/FPS,fk)>=0 else -1)*(-1)
            v+=acc/FPS; ang+=v/FPS; a.tail.append(max(-0.6,min(1.2,0.5+ang)))
        a.cache={}
    def state(a,t):
        i=min(max(int(round(t*FPS)),0),N-1)
        if i in a.cache: return a.cache[i]
        p=a.p; f=kf(t,a.fk); d=1 if f>=0 else -1
        w=min(1,abs(a.sp[i])/60); ph=a.PH[i]
        st=dict(t=t,f=f,X=a.X[i],ph=ph,walk=w)
        st['bob']=abs(math.sin(ph))*6*w+1.2*math.sin(t*1.9+a.seed)*(1-w)
        st['lean']=0.03*w*d+0.015*math.sin(t*1.3+a.seed)
        st['htilt']=0.03*math.sin(t*1.7+a.seed*2); st['hdx']=0; st['hdy']=0
        st['eye']=eye_at(t,a.eyek)
        gx=kf(t,[(k[0],k[1]) for k in a.gazek]); gy=kf(t,[(k[0],k[2]) for k in a.gazek]); st['gaze']=(gx,gy)
        bl=0.0
        if st['eye']['blink']:
            ph_=(t+a.seed*0.37)%3.4
            if ph_<0.14: bl=math.sin(math.pi*ph_/0.14)
        st['blink']=bl
        m=float(a.mo[i]); st['mouth']=m; st['mwide']=float(a.mw[i]); st['smile']=kf(t,a.smilek)
        st['emph']=m*0.7
        st['tail']=a.tail[i]
        # head nod follows speech
        st['hdy']=-2.5*m
        arms={}
        for sd in ('n','f'):
            sg=1 if sd=='n' else -1
            swing=math.sin(ph+(math.pi if sd=='n' else 0))*34*w
            tx,ty,hn=POSES['rest']; curl,spread=HANDS['relax']; curl=list(curl); trem=0.0
            tx=tx+swing; ty=ty-abs(swing)*0.08
            for (g0,g1,pose,which,tr) in a.gest:
                if which!=sd: continue
                e=sstep((t-g0)/0.35)*(1-sstep((t-g1)/0.35))
                if e>0:
                    gx_,gy_,hn=POSES[pose]; c2,s2=HANDS[hn]
                    tx=lerp(tx,gx_,e); ty=lerp(ty,gy_,e); curl=[lerp(x,y,e) for x,y in zip(curl,c2)]; spread=lerp(spread,s2,e); trem=lerp(trem,tr,e)
            if trem>0: tx+=trem*2.2*math.sin(t*90+sg); ty+=trem*2.2*math.sin(t*77)
            arms[sd]=dict(dx=tx,dy=ty,curl=curl,spread=spread,trem=trem)
        st['arms']=arms
        a.cache[i]=st; return st
PLACE=None
def bg(place=None):
    if place is not None: return places.render(place,0.0,W,H,GY)
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*rgb('#20243a')); g.add_color_stop_rgb(1,*rgb('#4a3f5c')); c.set_source(g); c.paint()
    import random; r=random.Random(4)
    for x0,wd,h in ((0,200,360),(190,170,300),(350,240,420),(580,150,320),(720,230,390),(940,180,300),(1110,200,430)):
        c.set_source_rgb(*rgb('#2b2d46')); c.rectangle(x0,GY-h,wd,h); c.fill()
        for yy in range(GY-h+24,GY-30,46):
            for xx in range(x0+16,x0+wd-24,34):
                if r.random()<0.4: c.set_source_rgb(*rgb('#F6C96B')); c.rectangle(xx,yy,16,24); c.fill()
    c.set_source_rgb(*rgb('#35384f')); c.rectangle(0,GY-2,W,H); c.fill()
    c.set_source_rgb(*rgb('#4b4f6b')); c.rectangle(0,GY-2,W,5); c.fill()
    for x in (330,960):
        c.set_source_rgb(*rgb('#14141b')); c.rectangle(x-5,GY-300,10,300); c.fill(); c.rectangle(x-5,GY-300,60,9); c.fill()
        g2=cairo.RadialGradient(x+50,GY-285,4,x+50,GY-285,170); g2.add_color_stop_rgba(0,1,0.85,0.5,0.55); g2.add_color_stop_rgba(1,1,0.85,0.5,0); c.set_source(g2); c.arc(x+50,GY-285,170,0,6.2832); c.fill()
    return s
SHOT=[(0,1.0,None,None,None),(5.3,1.0,None,None,None),(5.9,2.1,'sam','hand_n',0),(7.1,2.1,'sam','hand_n',0),(7.7,1.0,None,None,None),
      (8.1,1.0,None,None,None),(8.8,1.5,'abs',(650,405),0),(10.4,1.5,'abs',(650,405),0),(11.0,1.0,None,None,None)]
def cam(t,A):
    z0=1;cx,cy=W/2,H/2; res=[]
    for (tt,z,who,key,_) in SHOT:
        if who=='abs': tx,ty=key
        elif who:
            ac=A[who]; st=ac.state(tt)
            if 'pts' not in st or not st['pts']:
                dc=cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,10,10)); draw_char(dc,ac.cid,st,GY,K)
            def wp(q): return (st['X']+(q[0]-st['X'])*K, GY+(q[1]-GY)*K)
            h=wp(st['pts'][key]); hd=wp(st['pts']['head']); tx,ty=(h[0]+hd[0])/2,(h[1]+hd[1])/2
        else: tx,ty=W/2,H/2
        res.append((tt,z,tx,ty))
    for (a,za,xa,ya),(b,zb,xb,yb) in zip(res,res[1:]):
        if a<=t<b:
            e=sstep((t-a)/(b-a)); return lerp(za,zb,e),lerp(xa,xb,e),lerp(ya,yb,e)
    return res[-1][1:]
def frame(t,B,A):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    z,cx,cy=cam(t,A); c.translate(W/2,H/2); c.scale(z,z); c.translate(-cx,-cy)
    if z>1.001: c.translate(0,0)
    c.set_source_surface(B,0,0); c.paint()
    for k in ('lin','sam'):
        a=A[k]; st=a.state(t)
        c.save(); c.translate(st['X'],GY+6); c.scale(1,0.1); c.arc(0,0,60*K,0,6.2832); c.restore(); c.set_source_rgba(0,0,0,0.3); c.fill()
        draw_char(c,a.cid,st,GY,K)
    return s
def cast(wavs={}):
    lin=Actor('lina',xk=[(0,-160),(2.6,440),(9.0,440),(9.7,380),(30,380)],
      fk=[(0,1),(30,1)],
      eyek=[(0,'steady'),(8.8,'wide'),(10.6,'narrow'),(11.8,'steady')],
      gazek=[(0,0.9,0),(30,0.9,0)],
      gest=[(3.9,4.8,'plead','n',0),(4.5,5.5,'point','n',0),(5.6,7.2,'cross','n',0),(8.9,10.6,'chest','n',0.8),(8.9,10.4,'raise','f',0.9)],
      lines=[(3.0,4.9,6,False),(6.9,7.6,3,False)],f0=235,seed=3,wav=wavs.get('lina'),smilek=[(0,0)])
    sam=Actor('samir',xk=[(0,1500),(2.4,840),(5.5,840),(6.2,900),(7.5,900),(8.2,820),(30,820)],
      fk=[(0,-1),(30,-1)],
      eyek=[(0,'steady'),(2.8,'narrow'),(5.2,'worried'),(7.3,'steady'),(7.9,'narrow'),(10.9,'steady'),(12.0,'soft')],
      gazek=[(0,-0.9,0),(5.2,-0.9,0),(5.6,-0.2,0.9),(7.0,-0.2,0.9),(7.5,-0.9,0),(30,-0.9,0)],
      gest=[(3.0,5.4,'guard','n',0),(5.6,7.0,'half','n',1.0),(6.3,7.2,'neck','f',0),(7.4,8.2,'guard','n',0),(8.4,10.7,'point','n',0)],
      lines=[(6.4,7.1,3,False),(8.5,10.4,5,False)],f0=118,seed=7,wav=wavs.get('samir'),smilek=[(0,0),(11.5,0.4)])
    return {'lin':lin,'sam':sam}
def A_USED(A): return {a.cid for a in A.values()}
def run(out,wavs={},project=None):
    A=cast(wavs); B=bg()
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',TMP+'/silent.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(bytes(frame(i/FPS,B,A).get_data()))
    p.stdin.close(); p.wait()
    if project:
        import json; os.makedirs(project+'/artifacts',exist_ok=True)
        json.dump({'format':'vf-style-stamp/1','style':SPEC['style'],'rig_spec':spec_hash(),'chars':{cid:char_hash(cid) for cid in sorted(A_USED(A))},'video':os.path.basename(out)},open(project+'/artifacts/style_stamp.json','w'),indent=1)
    voice.write_wav(TMP+'/voice.wav',A['lin'].wave*0.9+A['sam'].wave*0.9)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',TMP+'/silent.mp4','-i',TMP+'/voice.wav','-c:v','copy','-c:a','aac','-shortest',out])
if __name__=='__main__':
    from PIL import Image
    A=cast(); B=bg()
    if sys.argv[1]=='still':
        ims=[]
        for t in [float(x) for x in sys.argv[3:]]:
            b=io.BytesIO(); frame(t,B,A).write_to_png(b); b.seek(0); ims.append(Image.open(b).convert('RGB').resize((640,360)))
        Wd=Image.new('RGB',(1280,360*((len(ims)+1)//2)))
        for i,im in enumerate(ims): Wd.paste(im,((i%2)*640,(i//2)*360))
        Wd.save(sys.argv[2])
    else:
        pj=sys.argv[sys.argv.index('--project')+1] if '--project' in sys.argv else None
        wv={k:sys.argv[sys.argv.index('--'+k)+1] for k in ('samir','lina') if '--'+k in sys.argv}
        run(sys.argv[2],wv,pj)
