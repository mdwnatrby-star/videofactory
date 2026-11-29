import os, sys, io; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import stick, sheet
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17); Fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
def make(out,ids=None,seeds=(11,23,37,41,58,64)):
    ids=list(ids or ['samir','lina','abu_salem','noor','omar','sara'])
    items=[(i,i,stick.REG[i]) for i in ids]
    for sd in seeds:
        cid=f'seed{sd}'; stick.register(cid,stick.seeded(sd)); items.append((cid,f'seeded({sd})',stick.REG[cid]))
    cols=6; cw,ch=240,380; rows=(len(items)+cols-1)//cols
    im=Image.new('RGB',(cols*cw,rows*ch+44),(20,20,30)); d=ImageDraw.Draw(im)
    d.text((14,10),'Modern Stickman character generator: starter library (row 1) and 6 characters made from a number',font=F,fill=(255,255,255))
    for k,(cid,lab,sp) in enumerate(items):
        st=sheet.base(f=0.55,eye='steady',gaze=(0.4,0)); c=sheet.cell(cid,st,w=cw,h=ch,K=0.82)
        x,y=(k%cols)*cw,44+(k//cols)*ch; im.paste(c,(x,y)); d.text((x+8,y+6),f"{lab}  {sp.get('role','')}"[:34],font=Fs,fill=(255,255,255)); d.text((x+8,y+22),f"hash {stick.char_hash(cid)}",font=Fs,fill=(200,200,220))
    im.save(out)
if __name__=='__main__': make(sys.argv[1])
