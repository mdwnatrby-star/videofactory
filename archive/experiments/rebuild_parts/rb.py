import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
SHEET=Image.open('/downloads/image-9cda2fe5.jpg').convert('RGB')
PAPER=(248,233,204)

def poly_mask(size,poly,feather=0.8,ss=4):
    w,h=size
    m=Image.new('L',(w*ss,h*ss),0)
    ImageDraw.Draw(m).polygon([(x*ss,y*ss) for x,y in poly],fill=255)
    m=m.resize((w,h),Image.LANCZOS)
    if feather: m=m.filter(ImageFilter.GaussianBlur(feather))
    return m

class Part:
    def __init__(s,name,poly,pivot,src=None,parent=None,dx=0,dy=0,tint=1.0,fill=None):
        src=src or SHEET
        xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
        x0,y0,x1,y1=int(min(xs))-2,int(min(ys))-2,int(max(xs))+3,int(max(ys))+3
        crop=src.crop((x0+dx,y0+dy,x1+dx,y1+dy)).convert('RGB')
        if fill is not None: crop=fill(crop,(x0,y0))
        if tint!=1.0:
            a=np.array(crop).astype(float)*tint; crop=Image.fromarray(a.clip(0,255).astype('uint8'))
        m=poly_mask((x1-x0,y1-y0),[(x-x0,y-y0) for x,y in poly])
        crop=crop.convert('RGBA'); crop.putalpha(m)
        up=2
        s.img=crop.resize((crop.width*up,crop.height*up),Image.LANCZOS); s.up=up
        s.name=name; s.origin=(x0,y0); s.pivot=pivot; s.parent=parent
        s.rot=0; s.tx=0; s.ty=0; s.sx=1; s.sy=1; s.vis=True; s.alpha=1.0
    def local(s):
        px,py=s.pivot; c,sn=math.cos(math.radians(s.rot)),math.sin(math.radians(s.rot))
        T1=np.array([[1,0,px+s.tx],[0,1,py+s.ty],[0,0,1]])
        R=np.array([[c,-sn,0],[sn,c,0],[0,0,1]])
        S=np.array([[s.sx,0,0],[0,s.sy,0],[0,0,1]])
        T0=np.array([[1,0,-px],[0,1,-py],[0,0,1]])
        return T1@R@S@T0
    def world(s):
        m=s.local()
        return (s.parent.world()@m) if s.parent else m

def render(parts,V,size,bg):
    can=bg.copy().convert('RGBA')
    for p in parts:
        if not p.vis: continue
        M=V@p.world()@np.array([[1,0,p.origin[0]],[0,1,p.origin[1]],[0,0,1]])@np.array([[1/p.up,0,0],[0,1/p.up,0],[0,0,1]])
        inv=np.linalg.inv(M)
        im=p.img.transform(size,Image.AFFINE,(inv[0,0],inv[0,1],inv[0,2],inv[1,0],inv[1,1],inv[1,2]),Image.BICUBIC)
        if p.alpha<1:
            a=im.split()[3].point(lambda v:int(v*p.alpha)); im.putalpha(a)
        can.alpha_composite(im)
    return can.convert('RGB')

def make_bg(size,floor_y=None,seed=1):
    w,h=size; rng=np.random.default_rng(seed)
    base=np.ones((h,w,3))*np.array(PAPER)
    n=rng.normal(0,1,(h//8+1,w//8+1)); n=np.array(Image.fromarray(((n*20)+128).clip(0,255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)-128
    base+= (n/20*1.2)[...,None]
    yy,xx=np.mgrid[0:h,0:w]; vig=1-0.025*(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    base*=vig[...,None]
    return Image.fromarray(base.clip(0,255).astype('uint8'))
