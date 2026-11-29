import sys,io,math; sys.path.insert(0,'/tmp/flat'); sys.path.insert(0,'/tmp/toon')
from flat import *; import scene
from PIL import Image, ImageDraw
def st_(name,f=0,emo='neutral',mouth=0,mw=0,ph=0,walk=0,sit=0,X=200,arms=None):
    return dict(f=f,sit=sit,X=X,ph=ph,walk=walk,seat=96,bob=0,tilt=0,htilt=0,emo=EMO[emo],blink=0,gaze=0,gazey=0,mouth=mouth,mwide=mw,
        arms=arms or {-1:(-0.1,-0.14),1:(0.1,0.14)},headdy=0)
def shot(name,st,size,crop,K=1.3,gy=520,W=420,H=560):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.set_source_rgb(0.96,0.95,0.91); c.paint()
    st=dict(st); st['X']=W/2
    draw_char(c,name,st,gy,K); b=io.BytesIO(); s.write_to_png(b); b.seek(0)
    return Image.open(b).convert('RGB').crop(crop).resize(size,Image.LANCZOS)
out=Image.new('RGB',(1700,1240),(250,248,242)); d=ImageDraw.Draw(out)
for r,name in enumerate(('lina','samir')):
    y0=r*620; d.text((14,y0+8),f"MODEL SHEET v2 (flat cut-out style): {name.upper()}  - original, drawn in code",fill=(20,20,20))
    views=[('front',0),('3/4',0.55),('side',1.0),('side-left',-1.0)]
    for k,(nm,f) in enumerate(views):
        im=shot(name,st_(name,f),(190,254),(0,0,420,560)); out.paste(im,(14+k*196,y0+30)); d.text((18+k*196,y0+32),nm,fill=(20,20,20))
    # walk strip
    for k in range(4):
        ph=k*math.pi/2; sw=math.sin(ph)*0.5
        ar={-1:(-0.1+ -sw*0.0+sw,-0.1+sw+0.25),1:(0.1-sw,0.1-sw+0.25)}
        im=shot(name,st_(name,1.0,ph=ph,walk=1,arms=ar),(150,200),(0,0,420,560)); out.paste(im,(800+k*152,y0+30)); d.text((804+k*152,y0+32),f"walk {k+1}",fill=(20,20,20))
    for k,e in enumerate(('neutral','happy','surprised','sad','angry','laugh')):
        R=CH[name]['R']*1.3
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,420,560); c=cairo.Context(s); c.set_source_rgb(0.96,0.95,0.91); c.paint()
        stt=st_(name,0,e); stt['X']=210; draw_char(c,name,stt,520,1.3)
        b=io.BytesIO(); s.write_to_png(b); b.seek(0)
        hy=520-(CH[name]['leg']+4+CH[name]['bh']*0.8+CH[name]['R']*0.78)*1.3
        im=Image.open(b).convert('RGB').crop((int(210-R*1.35),int(hy-R*1.75),int(210+R*1.35),int(hy+R*1.15))).resize((190,int(190*2.9*R/(2.7*R))))
        out.paste(im,(14+k*196,y0+290)); d.text((18+k*196,y0+292),e,fill=(20,20,20))
    for k,(nm,mo,mw) in enumerate((('closed',0,0),('ah',0.9,0),('oo',0.5,-1),('ee',0.35,1),('mid',0.55,0.3),('big',1.0,0.6))):
        R=CH[name]['R']*1.3
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,420,560); c=cairo.Context(s); c.set_source_rgb(0.96,0.95,0.91); c.paint()
        stt=st_(name,0,'neutral',mo,mw); stt['X']=210; draw_char(c,name,stt,520,1.3)
        b=io.BytesIO(); s.write_to_png(b); b.seek(0)
        hy=520-(CH[name]['leg']+4+CH[name]['bh']*0.8+CH[name]['R']*0.78)*1.3
        im=Image.open(b).convert('RGB').crop((int(210-R*0.6),int(hy+R*0.1),int(210+R*0.6),int(hy+R*0.9))).resize((190,127))
        out.paste(im,(14+k*196,y0+500)); d.text((18+k*196,y0+502),nm,fill=(20,20,20))
    p=CH[name]
    for k,key in enumerate(('skin','hair','top','vest','pants','shoe')):
        d.rectangle((1250+k*70,y0+520,1310+k*70,y0+560),fill=tuple(int(x*255) for x in p[key]),outline=(20,20,20)); d.text((1252+k*70,y0+565),key,fill=(20,20,20))
out.save('/tmp/flat/model.png')
