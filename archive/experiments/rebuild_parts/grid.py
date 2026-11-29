import sys
from PIL import Image, ImageDraw
src,x0,y0,x1,y1,s,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS)
d=ImageDraw.Draw(im)
step=20
for x in range((x0//step+1)*step,x1,step):
    d.line([( (x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,0,0) if x%100==0 else (255,160,160),width=1)
    d.text(((x-x0)*s+2,2),str(x),fill=(200,0,0))
for y in range((y0//step+1)*step,y1,step):
    d.line([(0,(y-y0)*s),(im.width,(y-y0)*s)],fill=(0,0,255) if y%100==0 else (160,160,255),width=1)
    d.text((2,(y-y0)*s+2),str(y),fill=(0,0,200))
im.save(out)
