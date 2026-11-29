"""flatrig: geometric flat-colour cut-out characters (circle head, rounded body, capsule limbs). pycairo only. No AI, no art files."""
import math, sys
sys.path.insert(0,'/tmp/toon')
import cairo, numpy as np
import voice
def lerp(a,b,t): return a+(b-a)*t
def sstep(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def dark(c,k=0.82): return tuple(x*k for x in c)
CH={
 'samir':dict(skin=rgb('#E0A070'),hair=rgb('#2B2230'),top=rgb('#2FA8A0'),vest=rgb('#F5B63A'),pants=rgb('#5B4F9A'),shoe=rgb('#7A3E2B'),cap=rgb('#EF5B4E'),
   R=64,bw=126,bh=118,leg=112,arm=54,legw=30,armw=24,hip=30,stride=46,hand=15,eye=(0.30,0.24),nose=0.11),
 'lina':dict(skin=rgb('#B7794F'),hair=rgb('#2E1B16'),top=rgb('#9B5CD6'),vest=rgb('#F7CB3F'),pants=rgb('#9B5CD6'),shoe=rgb('#E23D63'),cap=None,
   R=56,bw=96,bh=104,leg=168,arm=60,legw=20,armw=17,hip=20,stride=58,hand=12,eye=(0.30,0.28),nose=0.07)}
EMO={'neutral':dict(open=1.0,lid=0.0,browup=0.0,tilt=0.0,smile=0.25),'happy':dict(open=0.85,lid=0.0,browup=0.6,tilt=-0.1,smile=1.0),
 'surprised':dict(open=1.3,lid=0.0,browup=1.4,tilt=0.0,smile=0.0),'sad':dict(open=0.95,lid=0.35,browup=0.2,tilt=-1.0,smile=-0.9),
 'angry':dict(open=0.85,lid=0.3,browup=-0.5,tilt=1.0,smile=-0.5),'laugh':dict(open=0.4,lid=0.0,browup=0.8,tilt=-0.2,smile=1.0)}
def emo_at(t,keys):
    out=dict(EMO[keys[0][1]])
    for a,nm in keys[1:]:
        w=sstep((t-a)/0.3); out={k:out[k]+(EMO[nm][k]-out[k])*w for k in out}
    return out
def kf(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<b: return va+(vb-va)*sstep((t-a)/(b-a))
    return keys[-1][1]
def cap_(ctx,a,b,w,col):
    ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
def circ(ctx,x,y,r,col,sx=1.0,alpha=1):
    ctx.save(); ctx.translate(x,y); ctx.scale(sx,1); ctx.arc(0,0,r,0,6.2832); ctx.restore(); ctx.set_source_rgba(*col,alpha); ctx.fill()
def rrect(ctx,x,y,w,h,r):
    r=min(r,w/2,h/2); ctx.new_sub_path(); ctx.arc(x+w-r,y+r,r,-1.5708,0); ctx.arc(x+w-r,y+h-r,r,0,1.5708); ctx.arc(x+r,y+h-r,r,1.5708,3.1416); ctx.arc(x+r,y+r,r,3.1416,4.7124); ctx.close_path()
def ik2(ax,ay,bx,by,l1,l2,pole):
    dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy); L=min(max(L,abs(l1-l2)+1e-3),(l1+l2)*0.999)
    a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-a*a,0)); ux,uy=dx/(math.hypot(dx,dy) or 1),dy/(math.hypot(dx,dy) or 1)
    mx,my=ax+ux*a,ay+uy*a; px,py=-uy,ux
    if px*pole<0: px,py=-px,-py
    return (mx+px*h,my+py*h),(ax+ux*L,ay+uy*L)
def draw_char(ctx,name,st,gy,K=1.3):
    ctx.save(); ctx.translate(st['X'],gy); ctx.scale(K,K); ctx.translate(-st['X'],-gy)
    _draw(ctx,name,st,gy); ctx.restore()
def _draw(ctx,name,st,gy):
    p=CH[name]; R=p['R']; f=st['f']; af=abs(f); sit=st['sit']; X=st['X']
    sw=0.72+0.28*(1-af)
    seat=st.get('seat',100)
    legL=p['leg']; hipY=gy-lerp(legL+4,seat+6,sit)-st.get('bob',0)
    sgn=1 if f>=0 else -1
    # --- legs (drawn first)
    for side in (-1,1):
        hx=X+side*p['hip']*(1-0.75*af)
        ph=st['ph']+(0 if side==1 else math.pi)
        # foot target
        u=ph%(2*math.pi)
        if u<math.pi: fx=p['stride']*(1-2*u/math.pi); lift=0
        else:
            q=sstep((u-math.pi)/math.pi); fx=-p['stride']+2*p['stride']*q; lift=14*math.sin(math.pi*q)
        w=st['walk']
        fx=fx*f*w; lift*=w
        tx=hx+fx+side*6*(1-af)*sit*0
        ty=gy-8-lift
        if sit>0.01:
            tx=lerp(tx,X+side*(p['hip']+14)*(1-0.0*af)+f*20,sit); ty=lerp(ty,gy-8,sit)
        l1=l2=legL*0.5
        (kx,ky),(ax_,ay_)=ik2(hx,hipY,tx,ty,l1,l2,sgn*1.0)
        if sit>0.5:  # seated: thigh is foreshortened toward the viewer, only the shin shows
            kx,ky=hx+f*10,hipY+p['legw']*0.4
            cap_(ctx,(hx,hipY),(kx,ky),p['legw'],p['pants'] if name=='samir' else p['skin'])
            cap_(ctx,(kx,ky),(tx,ty),p['legw']*0.92,p['pants'] if name=='samir' else p['skin'])
        else:
            col=p['pants'] if name=='samir' else p['skin']
            cap_(ctx,(hx,hipY),(kx,ky),p['legw'],col); cap_(ctx,(kx,ky),(ax_,ay_),p['legw']*0.92,col)
        # shoe
        sx_=ax_+f*10*(1 if sit<0.5 else 0.3); 
        circ(ctx,sx_,ay_+4,p['legw']*0.78,p['shoe'],sx=1.35-0.25*(1-af)*0)
    # --- upper body group
    ctx.save(); ctx.translate(X,hipY); ctx.rotate(st['tilt'])
    bw=p['bw']*sw; bh=p['bh']
    shy=-bh+bh*0.2
    arms=st['arms']   # {'a':(a1,a2),'b':(a1,a2)} screen-side arms
    def arm(side):
        a1,a2=arms[side]; sxp=side*(bw/2-p['armw']*0.45)*(1.0); sh=(sxp,shy)
        L=p['arm']; e=(sh[0]+math.sin(a1)*L,sh[1]+math.cos(a1)*L); h=(e[0]+math.sin(a2)*L,e[1]+math.cos(a2)*L)
        cap_(ctx,sh,e,p['armw'],p['top']); cap_(ctx,e,h,p['armw']*0.9,p['top'])
        circ(ctx,h[0],h[1],p['hand'],p['skin'])
        if st.get('pointer')==side:
            cap_(ctx,h,(h[0]+math.sin(a2)*p['hand']*1.8,h[1]+math.cos(a2)*p['hand']*1.8),p['hand']*0.55,p['skin'])
    far=-1 if f>=0 else 1   # arm on the far side of the body drawn behind
    arm(far)
    # body
    if name=='samir':
        ctx.new_path(); rrect(ctx,-bw/2,-bh,bw,bh,52); ctx.set_source_rgb(*p['top']); ctx.fill()
        ctx.new_path(); rrect(ctx,-bw*0.30,-bh*0.92,bw*0.60,bh*0.86,34); ctx.set_source_rgb(*p['vest']); ctx.fill()
        for k in (0.30,0.52,0.74): circ(ctx,sgn*af*bw*0.10,-bh*(1-k)-4,5,dark(p['vest'],.6))
    else:
        ctx.new_path(); rrect(ctx,-bw/2,-bh,bw,bh*0.62,34); ctx.set_source_rgb(*p['top']); ctx.fill()
        # skirt (trapezoid, rounded)
        sk=lerp(1.0,1.15,sit); top=-bh*0.45; bot=lerp(p['leg']*0.42,34,sit)+0 
        ctx.new_path(); ctx.move_to(-bw*0.42,top); ctx.line_to(bw*0.42,top); ctx.line_to(bw*0.82*sk*sw+bw*0.1,bot); ctx.curve_to(bw*0.4,bot+16,-bw*0.4,bot+16,-bw*0.82*sk*sw-bw*0.1,bot); ctx.close_path()
        ctx.set_source_rgb(*p['top']); ctx.fill()
        ctx.set_source_rgb(*p['vest']); ctx.set_line_width(9); ctx.move_to(-bw*0.46,-bh*0.42); ctx.line_to(bw*0.46,-bh*0.42); ctx.stroke()
    arm(-far)
    # --- head
    hr=R; hy=shy-hr*0.78+st.get('headdy',0); hxx=sgn*af*6+st.get('hdx',0)
    ctx.save(); ctx.translate(hxx,hy); ctx.rotate(st['htilt'])
    skin=p['skin']; fx=f*0.34*hr
    if name=='lina':
        circ(ctx,-f*0.22*hr,-hr*0.78,hr*0.78,p['hair'])         # puff
        circ(ctx,-0.0,0,hr+1,p['hair'])
    for s_ in (-1,1):
        circ(ctx,s_*hr*0.96*(1-0.35*af*(1 if s_*f>0 else 0)),hr*0.08,hr*0.17,dark(skin,.9))
    if name=='samir': circ(ctx,0,0,hr,skin)
    else: circ(ctx,0,0,hr,p['hair'])
    if name=='lina':
        ctx.save(); ctx.translate(fx*0.35,hr*0.18); ctx.scale(0.84,0.82); ctx.arc(0,0,hr,0,6.2832); ctx.restore(); ctx.set_source_rgb(*skin); ctx.fill()
        # fringe wave
        ctx.save(); ctx.arc(0,0,hr+1,0,6.2832); ctx.clip()
        circ(ctx,fx*0.35-hr*0.45,-hr*0.35,hr*0.5,p['hair']); circ(ctx,fx*0.35+hr*0.2,-hr*0.45,hr*0.45,p['hair'])
        ctx.restore()
        ctx.set_source_rgb(*p['vest']); ctx.set_line_width(hr*0.12); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.arc(fx*0.2,hr*0.06,hr*0.92,math.radians(215),math.radians(325)); ctx.stroke()
    em=st['emo']
    # cheeks
    for s_ in(-1,1): circ(ctx,fx*1.1+s_*hr*0.5*(1-0.25*af),hr*0.33,hr*0.13,(0.95,0.35,0.35),alpha=0.28)
    ex,ey=p['eye']; sep=ex*hr*(1-0.35*af)
    for s_ in(-1,1):
        cx=fx+s_*sep; cy=hr*0.0
        rw=ey*hr*0.82*(1-0.18*af); rh=ey*hr*0.98*em['open']; rh=max(rh,hr*0.05)
        ctx.save(); ctx.translate(cx,cy); ctx.scale(rw/max(rh,1e-3),1); ctx.arc(0,0,rh,0,6.2832); ctx.restore(); ctx.set_source_rgb(1,1,1); ctx.fill()
        pr=hr*0.12*(1.1 if em['open']<1 else 0.9)*min(1.2,em['open']+0.2)
        px=cx+f*rw*0.28+st['gaze']*rw*0.3; py=cy+st['gazey']*rh*0.3
        circ(ctx,px,py,pr,(0.14,0.09,0.10)); circ(ctx,px+pr*0.35,py-pr*0.35,pr*0.3,(1,1,1))
        lid=min(1,max(0,em['lid']+st['blink']))
        if lid>0.02:
            ctx.save(); ctx.translate(cx,cy); ctx.scale(rw/max(rh,1e-3),1); ctx.arc(0,0,rh+1.5,0,6.2832); ctx.restore(); ctx.save(); ctx.clip()
            ctx.set_source_rgb(*skin); ctx.rectangle(cx-rw-3,cy-rh-3,2*rw+6,(2*rh+6)*lid*0.5+2); ctx.fill()
            ctx.set_source_rgb(0.15,0.09,0.10); ctx.set_line_width(3); ctx.move_to(cx-rw,cy-rh+(2*rh)*lid*0.5+1); ctx.line_to(cx+rw,cy-rh+(2*rh)*lid*0.5+1); ctx.stroke(); ctx.restore()
        # brow
        by=-hr*0.34-em['browup']*hr*0.09-rh*0.35; t=em['tilt']*s_*(-1)*0.0
        ang=em['tilt']*0.45
        inner=( cx-s_*rw*0.9, by+ang*rw*0.9*1.0 ); outer=( cx+s_*rw*1.0, by-ang*rw*0.9 )
        cap_(ctx,inner,outer,hr*0.075 if name=='samir' else hr*0.06,p['hair'] if name=='samir' else (0.20,0.11,0.08))
    # nose
    circ(ctx,fx*1.25,hr*0.17,hr*p['nose'],dark(skin,.86))
    # mouth
    mo=st['mouth']; wd=st['mwide']; sm=em['smile']; mxc=fx*1.15; myc=hr*0.52
    w=hr*(0.20+0.10*max(0,wd)+0.07*max(0,sm)-0.07*max(0,-wd))*(1-0.3*af)
    h=hr*(0.03+0.20*mo*(1-0.35*max(0,wd)))
    dk=(0.38,0.10,0.13)
    if h<hr*0.07:
        ctx.set_source_rgb(0.2,0.1,0.12); ctx.set_line_width(hr*0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(mxc-w,myc-sm*hr*0.06); ctx.curve_to(mxc-w*0.4,myc+sm*hr*0.10+hr*0.02,mxc+w*0.4,myc+sm*hr*0.10+hr*0.02,mxc+w,myc-sm*hr*0.06); ctx.stroke()
    else:
        ctx.new_path(); ctx.move_to(mxc-w,myc-sm*hr*0.05); ctx.curve_to(mxc-w*0.5,myc-hr*0.03,mxc+w*0.5,myc-hr*0.03,mxc+w,myc-sm*hr*0.05)
        ctx.curve_to(mxc+w*0.8,myc+h*1.6,mxc-w*0.8,myc+h*1.6,mxc-w,myc-sm*hr*0.05); ctx.close_path()
        ctx.set_source_rgb(*dk); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ctx.set_source_rgb(0.99,0.99,0.96); ctx.rectangle(mxc-w,myc-hr*0.1,2*w,hr*0.1+h*0.38); ctx.fill()
        if h>hr*0.13: circ(ctx,mxc,myc+h*1.25,w*0.5,(0.93,0.45,0.5))
        ctx.restore()
    if name=='samir':
        for s_ in(-1,1):
            ctx.save(); ctx.translate(mxc*0.9+s_*hr*0.20*(1-0.3*af)+ (0), hr*0.37); ctx.rotate(s_*0.28); ctx.scale(1,0.42); ctx.arc(0,0,hr*0.24,0,6.2832); ctx.restore(); ctx.set_source_rgb(*p['hair']); ctx.fill()
        # beanie
        ctx.save(); ctx.arc(0,0,hr+2,0,6.2832); ctx.clip(); ctx.rectangle(-hr-5,-hr-5,2*hr+10,hr*0.62+5-0.0); ctx.set_source_rgb(*p['cap']); ctx.fill(); ctx.restore()
        ctx.new_path(); rrect(ctx,-hr*1.02,-hr*0.44,hr*2.04,hr*0.2,hr*0.1); ctx.set_source_rgb(*dark(p['cap'],.82)); ctx.fill()
        circ(ctx,0,-hr-hr*0.04,hr*0.2,(0.98,0.94,0.86))
    ctx.restore()   # head
    ctx.restore()   # body group
    return
