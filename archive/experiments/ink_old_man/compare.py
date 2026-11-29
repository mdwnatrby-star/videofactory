import sys; sys.path.insert(0,'/tmp/ink')
import render, anim, io
from inkrig import *
from PIL import Image, ImageDraw
def shot(S,yaw,over,crop,out_size,gy=650):
    om=OldMan(S=S); bg=render.paper(); om.gy=gy
    st=dict(anim.state(0.5)); st.update(over); st['yaw']=math.radians(yaw); st['X']=0; st['blink']=0
    # standing feet at X=0
    for side,sx in(('L',1),('R',-1)): st['foot'+side]=(rotY(V(sx*11,0,0),st['yaw'])+V(0,10,0),st['yaw'])
    st['caneTip']=rotY(V(-30,0,14),st['yaw']); st['caneTop']=st['caneTip']+V(0,104,0.02); st['handR']=st['caneTip']+V(0,92,0)
    st['handL']=rotY(V(25,92,0),st['yaw'])
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720); c=cairo.Context(s); c.set_source_surface(bg,0,0); c.paint()
    om.draw(c,st,640); b=io.BytesIO(); s.write_to_png(b); b.seek(0)
    return Image.open(b).convert('RGB').crop(crop).resize(out_size)
ref=Image.open('/downloads/image-9cda2fe5.jpg').convert('RGB')
refS=ref.resize((960,640))
W=Image.new('RGB',(1920,640),(255,255,255)); W.paste(refS,(0,0))
fr=shot(2.9,0,{}, (440,100,840,670),(255,364)); 
pf=shot(2.9,90,{}, (440,100,840,670),(255,364))
fr=shot(2.9,0,{}, (440,100,840,670),(300,428)); pf=shot(2.9,90,{}, (440,100,840,670),(300,428))
# right panel: top = full figures, bottom = 4 heads
R=Image.new('RGB',(960,640),(236,226,200)); R.paste(fr,(120,0)); R.paste(pf,(540,0))
S7=7.0
heads=[({'mood':0,'heavy':0.2,'mouth':0},'neutral'),({'mood':-0.8,'heavy':0.3,'mouth':0},'sad'),({'mood':-0.3,'heavy':1.0,'mouth':0},'tired'),({'mood':1.0,'heavy':0,'mouth':0.2},'smile')]
for i,(ov,nm) in enumerate(heads):
    om=OldMan(S=S7); bg=render.paper()
    st=dict(anim.state(0.5)); st.update(ov); st['yaw']=0; st['X']=0; st['blink']=0
    for side,sx in(('L',1),('R',-1)): st['foot'+side]=(V(sx*11,10,0),0)
    st['caneTip']=V(-30,0,14); st['caneTop']=V(-30,104,14); st['handR']=V(-30,92,14); st['handL']=V(25,92,0)
    om.gy=1560
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720); c=cairo.Context(s); c.set_source_surface(bg,0,0); c.paint()
    om.draw(c,st,640); b=io.BytesIO(); s.write_to_png(b); b.seek(0)
    im=Image.open(b).convert('RGB').crop((490,275,790,555)).resize((235,220)); R.paste(im,(i*240,420))
W.paste(R,(960,0)); W.save('/tmp/ink/compare_ink.png'); print('ok')
