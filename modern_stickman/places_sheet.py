import os, sys, io; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import places
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
def img(s,t=0.0,sz=(480,270)):
    b=io.BytesIO(); places.render(s,t).write_to_png(b); b.seek(0); return Image.open(b).convert('RGB').resize(sz)
def make(out):
    names=list(places.PRESETS); cols=4; tw,th=480,270; rows=len(names)//2
    im=Image.new('RGB',(cols*tw,rows*th+44),(20,20,30)); d=ImageDraw.Draw(im); d.text((12,10),'Modern Stickman places: 8 presets, day (left of each pair) and night (right)',font=F,fill=(255,255,255))
    for k,n in enumerate(names):
        for j,tm in enumerate(('day','night')):
            x=((k%2)*2+j)*tw; y=44+(k//2)*th; im.paste(img(places.spec(n,time=tm),1.0),(x,y)); d.rectangle((x+6,y+6,x+120,y+28),fill=(0,0,0)); d.text((x+10,y+8),f'{n} {tm}',font=F,fill=(255,255,255))
    im.save(out)
if __name__=='__main__': make(sys.argv[1])

def with_chars(out):
    """the same two Modern Stickman characters (and a starter one) standing in 2 different places"""
    import stick, sheet, cairo
    rows=[(places.spec('cafe',time='day'),['noor','omar']),(places.spec('street',time='night',weather='rain'),['samir','lina'])]
    im=Image.new('RGB',(1280,720*2//1),(0,0,0)); 
    for k,(sp,ids) in enumerate(rows):
        s=places.render(sp,0.8,1280,720,630); c=cairo.Context(s)
        for j,cid in enumerate(ids):
            st=sheet.base(f=0.55 if j==0 else -0.55,eye='steady',gaze=(0.4 if j==0 else -0.4,0)); st['X']=430+j*420
            c.save(); c.translate(st['X'],636); c.scale(1,0.1); c.arc(0,0,70,0,6.2832); c.restore(); c.set_source_rgba(0,0,0,0.3); c.fill()
            stick.draw_char(c,cid,st,630,1.25)
        b=io.BytesIO(); s.write_to_png(b); b.seek(0); im.paste(Image.open(b).convert('RGB'),(0,k*720))
    im.resize((960,1080)).save(out)
