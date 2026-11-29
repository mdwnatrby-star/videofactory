import sys, io, math
sys.path.insert(0,'/tmp/toon'); sys.path.insert(0,'/tmp/ink')
import numpy as np, cairo
from scene import *
import scene
from PIL import Image, ImageDraw, ImageFont
def static(name,yaw=0,emo='neutral',mouth=0,mwide=0,sit=0,lean=0.03):
    a=Actor(name,[(0,0),(1,0)],[(0,yaw),(1,yaw)],[(0,emo)],[],[(0,sit),(1,sit)],[],120,1)
    st=a.state(0.5); st['mouth']=mouth; st['mwide']=mwide; st['blink']=0; st['headpitch']=0; st['t']=0.5
    return st
def render(name,st,S,gy,cx,crop,size,bgc=(0.97,0.94,0.86)):
    ch=Toon(name,S); ch.gy=gy; ch.cx=cx
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1400,1100); c=cairo.Context(s); c.set_source_rgb(*bgc); c.paint(); ch.draw(c,st)
    b=io.BytesIO(); s.write_to_png(b); b.seek(0); return Image.open(b).convert('RGB').crop(crop).resize(size,Image.LANCZOS)
def sheet(path):
    F=ImageFont.load_default()
    Wd=Image.new('RGB',(1800,1220),(250,246,236)); d=ImageDraw.Draw(Wd)
    for r,(name,H) in enumerate((('lina',150),('samir',120))):
        y0=r*610
        d.text((12,y0+8),f"MODEL SHEET v1: {name.upper()}  (original character, drawn in code)",fill=(30,30,30),font=F)
        # turnaround
        S=2.9; 
        for k,yaw in enumerate((0,40,90,180)):
            st=static(name,yaw,'neutral')
            im=render(name,st,S,520,300,(150,30,450,540),(150*1+80,255) ) if False else render(name,st,S,520,300,(170,20,430,545),(212,430))
            Wd.paste(im,(20+k*215,y0+30))
        # emotions
        S2=6.0
        for k,e in enumerate(('neutral','happy','surprised','sad','angry','laugh')):
            st=static(name,0,e)
            gyv=520+ (0)
            hc=SPECS[name]['headh']
            im=render(name,st,S2,gyv+hc*S2-300+0,700,(535,150,865,450),(198,180)) if False else None
            # crop around head
            cy=gyv - hc*S2 + 0
            st['mouth']=0.0
            ch=Toon(name,S2); ch.cx=700; ch.gy=800
            s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1400,1100); c=cairo.Context(s); c.set_source_rgb(0.97,0.94,0.86); c.paint(); ch.draw(c,st)
            b=io.BytesIO(); s.write_to_png(b); b.seek(0)
            cyc=ch.gy-(st['pelY']+hc)*S2
            im=Image.open(b).convert('RGB').crop((700-135,int(cyc-125),700+135,int(cyc+125))).resize((216,200),Image.LANCZOS)
            Wd.paste(im,(880+(k%3)*224,y0+30+(k//3)*210)); d.text((880+(k%3)*224+4,y0+32+(k//3)*210),e,fill=(30,30,30),font=F)
        # visemes
        for k,(nm,mo,mw) in enumerate((('closed',0,0),('ah',0.9,0),('oo',0.5,-1),('ee',0.35,1),('mid',0.55,0.3),('big',1.0,0.6))):
            st=static(name,0,'neutral',mo,mw)
            ch=Toon(name,S2); ch.cx=700; hc=SPECS[name]['headh']; ch.gy=800
            s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1400,1100); c=cairo.Context(s); c.set_source_rgb(0.97,0.94,0.86); c.paint(); ch.draw(c,st)
            b=io.BytesIO(); s.write_to_png(b); b.seek(0); cyc=ch.gy-(st['pelY']+hc)*S2
            im=Image.open(b).convert('RGB').crop((700-80,int(cyc-10),700+80,int(cyc+110))).resize((144,108),Image.LANCZOS)
            Wd.paste(im,(20+k*150,y0+480)); d.text((24+k*150,y0+482),nm,fill=(30,30,30),font=F)
        # palette
        p=SPECS[name]
        for k,key in enumerate(('skin','hair','shirt','vest','pants','shoe')):
            d.rectangle((960+k*70,y0+495,1020+k*70,y0+535),fill=tuple(int(x*255) for x in p[key]),outline=(20,20,20)); d.text((962+k*70,y0+540),key,fill=(30,30,30),font=F)
    Wd.save(path)
if __name__=='__main__': sheet(sys.argv[1])
