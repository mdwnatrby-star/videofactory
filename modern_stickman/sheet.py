import os
import sys,io; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cairo, math
from PIL import Image, ImageDraw, ImageFont
from stick import *
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); Fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def base(f=0.0,ph=0.0,walk=0.0,eye='steady',hand='relax',pose='rest',gaze=(0,0),mouth=0.0,smile=0.0,tail=0.4,trem=0.0,pt=(0,0)):
    tx,ty,_=POSES[pose]; curl,sp=HANDS[hand]
    arm=dict(dx=tx,dy=ty,curl=list(curl),spread=sp,trem=trem); arm2=dict(dx=6,dy=100,curl=list(HANDS['relax'][0]),spread=0.05,trem=0)
    return dict(t=1.0,f=f,X=0,ph=ph,walk=walk,bob=0,lean=0,htilt=0,hdx=0,hdy=0,eye=dict(EYES[eye]),gaze=gaze,blink=0,mouth=mouth,mwide=0,smile=smile,emph=0,tail=tail,arms={'n':arm,'f':arm2})
def cell(cid,st,w=300,h=520,K=1.15,zoom=None,target=None):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.set_source_rgb(*rgb('#2b2d46')); c.paint()
    GY=h-40; st=dict(st); st['X']=w/2
    c.set_source_rgb(*rgb('#4b4f6b')); c.rectangle(0,GY-1,w,5); c.fill()
    if target:
        dc=cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,4,4)); draw_char(dc,cid,st,GY,K); q=st['pts'][target]; X=st['X']; cx=X+(q[0]-X)*K; cy=GY+(q[1]-GY)*K
    if zoom: c.translate(w/2,h/2); c.scale(zoom,zoom); c.translate(-cx,-cy)
    draw_char(c,cid,st,GY,K); b=io.BytesIO(); s.write_to_png(b); b.seek(0); return Image.open(b).convert('RGB')
def row(cid,items,**kw): return [(lab,cell(cid,st,**kw)) for lab,st in items]
CELLS={}
def make(out):
    rows=[]
    for cid in ('samir','lina'):
        p=SPEC[cid]
        views=[('front',base(f=0.0)),('3/4',base(f=0.55)),('side',base(f=1.0)),('walk 1',base(f=1,ph=0.4,walk=1)),('walk 2',base(f=1,ph=1.9,walk=1)),('walk 3',base(f=1,ph=3.6,walk=1))]
        hands=[('fist',base(f=1,pose='guard',hand='fist')),('point',base(f=1,pose='point',hand='point')),('open',base(f=1,pose='plead',hand='open')),('tremble',base(f=1,pose='half',hand='tremble',trem=1.0)),('relaxed',base(f=1,pose='chest',hand='relax')),('neck',base(f=1,pose='neck',hand='relax'))]
        eyes=[(n,base(f=0.55,eye=e,gaze=g)) for n,e,g in (('steady','steady',(0.5,0)),('narrowed','narrow',(0.7,0)),('wide','wide',(0.5,0)),('worried','worried',(0.5,0)),('gaze down','worried',(0,0.9)),('soft','soft',(0.5,0)))]
        rows.append((cid,views,hands,eyes))
    Wd=300*6+40; Hd=70+ (520+40)*1 *2 + 2*(290+34) + 2*(300+34)+200
    im=Image.new('RGB',(Wd,3000),(20,20,30)); d=ImageDraw.Draw(im); y=14
    d.text((20,y),"MODERN STICKMAN model sheet v1  (style: modern_stickman, rig spec %s)"%spec_hash(),font=F,fill=(255,255,255)); y+=44
    for cid,views,hands,eyes in rows:
        p=SPEC[cid]; d.text((20,y),f"{cid.upper()}  role: {p['role']}   skin {p['skin']}  top {p['top']}  trim {p['trim']}  pants {p['pants']}  shoes {p['shoe']}   char hash {char_hash(cid)}",font=Fs,fill=(220,220,230)); y+=28
        CELLS[cid]={'front':[20,y,300,520]}
        for i,(lab,img) in enumerate(row(cid,views)): im.paste(img,(20+i*300,y)); d.text((30+i*300,y+6),lab,font=Fs,fill=(255,255,255))
        y+=530
        d.text((20,y),"HANDS (fingers articulated)",font=Fs,fill=(255,220,120)); y+=22
        for i,(lab,st) in enumerate(hands):
            hs=st['arms']['n']; 
            img=cell(cid,st,w=300,h=300,K=1.15,zoom=2.6,target='hand_n')
            im.paste(img,(20+i*300,y)); d.text((30+i*300,y+6),lab,font=Fs,fill=(255,255,255))
        y+=310
        d.text((20,y),"EYES (inner state)",font=Fs,fill=(255,220,120)); y+=22
        for i,(lab,st) in enumerate(eyes):
            img=cell(cid,st,w=300,h=240,K=1.15,zoom=3.0,target='head')
            im.paste(img,(20+i*300,y)); d.text((30+i*300,y+6),lab,font=Fs,fill=(255,255,255))
        y+=250
    im.crop((0,0,Wd,y+10)).save(out)
if __name__=='__main__':
    import json, hashlib
    out=sys.argv[1]; make(out)
    rec={'format':'vf-style-sheet/1','style':SPEC['style'],'sheet':os.path.basename(out),'sheet_sha':hashlib.sha256(open(out,'rb').read()).hexdigest()[:16],
         'rig_spec':spec_hash(),'chars':{c:char_hash(c) for c in ('samir','lina')},'cells':CELLS,
         'identity_sha':hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','stories','cast','modern_stickman_identity_ar.txt'),'rb').read()).hexdigest()[:16],'approved_by_user':False,'user_quote':'','approved_at':'',
         'note':'A new sheet is NOT approved. Only the user approves a model sheet: vf.py org style --quote "<the user words>" --by NAME'}
    json.dump(rec,open(sys.argv[2],'w'),indent=1); print(json.dumps(rec,indent=1))
