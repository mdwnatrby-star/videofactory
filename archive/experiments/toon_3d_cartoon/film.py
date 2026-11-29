import sys, math, subprocess, io
sys.path.insert(0,'/tmp/toon'); sys.path.insert(0,'/tmp/ink')
import numpy as np, cairo
import scene, bg, voice
from scene import *
W,H=1280,720; S=3.6; GY=640
def cast():
    lina=Actor('lina',
      xk=[(0,-150),(3.4,-48),(9.6,-48),(12.6,76),(20,76)],
      yk=[(0,90),(3.0,90),(3.7,42),(9.5,42),(10.2,90),(12.2,90),(13.0,12),(20,12)],
      emok=[(0,'neutral'),(3.3,'happy'),(5.5,'neutral'),(6.9,'happy'),(7.3,'laugh'),(8.2,'happy'),(9.8,'neutral'),(13.2,'happy'),(16.0,'laugh'),(17.5,'happy')],
      gest=[(3.7,4.9,'wave','L'),(7.6,9.1,'point','L'),(8.0,8.9,'hips','R'),(15.8,17.2,'cheer','LR')],
      sitk=[(0,0),(13.3,0),(14.3,1),(20,1)],
      lines=[(3.8,5.3,'مرحبا سمير كيف حالك اليوم',False),(7.6,9.1,'هيا نجلس قليلا تحت الشجرة',False),(15.9,17.2,'هاهاها اتفقنا',True)],f0=235,seed=3)
    sam=Actor('samir',
      xk=[(0,150),(3.4,48),(9.8,48),(12.9,118),(20,118)],
      yk=[(0,-90),(3.0,-90),(3.7,-42),(9.8,-42),(10.5,90),(12.7,90),(13.4,-12),(20,-12)],
      emok=[(0,'neutral'),(3.3,'surprised'),(4.9,'surprised'),(5.5,'happy'),(7.4,'happy'),(9.8,'neutral'),(13.4,'neutral'),(13.9,'sad'),(15.0,'happy'),(16.0,'laugh'),(17.6,'happy')],
      gest=[(5.6,7.2,'open','LR'),(13.9,15.4,'open','LR'),(3.4,5.0,'belly','R')],
      sitk=[(0,0),(13.5,0),(14.5,1),(20,1)],
      lines=[(5.6,7.3,'يا الله ليلى ما اجمل هذه المفاجاة',False),(14.0,15.5,'بشرط انت تحكين القصة',False)],f0=118,seed=7)
    return lina,sam
def frame(t,bgS,actors,chars,order=None):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    c.set_source_surface(bgS,0,0); c.paint()
    bg.bench(c,640+100*S,GY,S)
    sts=[(a,a.state(t)) for a in actors]
    sts.sort(key=lambda p:p[1]['Z'])
    for a,st in sts:
        ch=chars[a.name]; ch.gy=GY; ch.cx=640; ch.draw(c,st)
    return s
def background():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    bg.sky(c,W,H,GY,S); bg.tree(c,640-560,GY,S); bg.lamp(c,640-120*S,GY,S); bg.tree(c,640+560,GY,S)
    return s
if __name__=='__main__':
    actors=cast(); chars={'lina':Toon('lina',S),'samir':Toon('samir',S)}; B=background()
    if sys.argv[1]=='still':
        for t in sys.argv[3:]:
            pass
        ts=[float(x) for x in sys.argv[3:]]
        from PIL import Image
        ims=[]
        for t in ts:
            sf=frame(t,B,actors,chars); b=io.BytesIO(); sf.write_to_png(b); b.seek(0); ims.append(Image.open(b).convert('RGB').resize((640,360)))
        Wd=Image.new('RGB',(640*2,360*((len(ims)+1)//2)))
        for i,im in enumerate(ims): Wd.paste(im,((i%2)*640,(i//2)*360))
        Wd.save(sys.argv[2])
    else:
        tmp='/tmp/toon/silent.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',tmp],stdin=subprocess.PIPE)
        for i in range(scene.N):
            sf=frame(i/24,B,actors,chars); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); p.wait()
        mix=actors[0].wave*0.9+actors[1].wave*0.9
        voice.write_wav('/tmp/toon/voice.wav',mix)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-i','/tmp/toon/voice.wav','-c:v','copy','-c:a','aac','-shortest',sys.argv[2]])
