"""inkrig: a from-scratch 2.5D ink-drawn character rig (pycairo, no art assets, no AI).
Skeleton in 3D, IK legs/arms, volumetric coat/beard/head lofts, hand-inked rendering."""
import math, random
import numpy as np, cairo

INK=(0.13,0.115,0.10)
def V(*a): return np.array(a,float)
def nrm(v):
    n=np.linalg.norm(v); return v/n if n>1e-9 else v
def sstep(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def rotY(v,psi):
    c,s=math.cos(psi),math.sin(psi)
    return V(v[0]*c+v[2]*s, v[1], -v[0]*s+v[2]*c)

def ik(root,tgt,l1,l2,pole):
    d=tgt-root; L=np.linalg.norm(d); L=min(max(L,abs(l1-l2)+1e-3),(l1+l2)*0.998)
    dr=nrm(d); a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-a*a,0))
    p=pole-dr*np.dot(pole,dr); p=nrm(p)
    return root+dr*a+p*h, root+dr*L

class Ink:
    def __init__(s,ctx,seed=0): s.c=ctx; s.seed=seed
    def wob(s,pts,amp,key):
        r=random.Random(key); p1,p2,p3=[r.random()*6.28 for _ in range(3)]
        out=[];u=0
        for i,p in enumerate(pts):
            if i: u+=math.hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1])
            o=amp*(math.sin(u*.09+p1)+.5*math.sin(u*.23+p2)+.3*math.sin(u*.51+p3))
            q=pts[(i+1)%len(pts)]; pr=pts[i-1]
            tx,ty=q[0]-pr[0],q[1]-pr[1]; n=math.hypot(tx,ty) or 1
            out.append((p[0]-ty/n*o,p[1]+tx/n*o))
        return out
    def path(s,pts,closed=True):
        c=s.c; n=len(pts)
        c.move_to(*pts[0])
        rng=range(n) if closed else range(n-1)
        for i in rng:
            p0=pts[(i-1)%n] if (closed or i>0) else pts[i]
            p1=pts[i]; p2=pts[(i+1)%n]; p3=pts[(i+2)%n] if (closed or i+2<n) else p2
            c.curve_to(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,p2[0],p2[1])
        if closed: c.close_path()
    def shape(s,pts,fill,lw=2.2,hatch=0.0,hang=60,sp=5.0,strokes=None,key=1,amp=0.9,ink=INK,tone=None):
        c=s.c; pts=s.wob(pts,amp,key)
        s.path(pts); c.set_source_rgb(*fill); c.fill_preserve() if False else c.fill()
        if hatch>0:
            c.save(); s.path(pts); c.clip()
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
            x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
            a=math.radians(hang); dx,dy=math.cos(a),-math.sin(a)
            R=math.hypot(x1-x0,y1-y0); cx,cy=(x0+x1)/2,(y0+y1)/2
            r=random.Random(key*7+3); c.set_source_rgba(ink[0],ink[1],ink[2],hatch); c.set_line_width(1.0)
            k=-R
            while k<R:
                px,py=cx-dy*k,cy+dx*k
                c.move_to(px-dx*R+r.uniform(-1,1),py-dy*R); c.line_to(px+dx*R,py+dy*R+r.uniform(-1,1)); c.stroke()
                k+=sp*r.uniform(.8,1.25)
            c.restore()
        c.set_source_rgb(*ink); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for j,sk in enumerate(strokes if strokes else [pts]):
            sk2=s.wob(sk,amp*.6,key+17*j) if strokes else sk
            for lwj,off in ((lw,0),(lw*.45,1.1)):
                c.set_line_width(lwj); s.path([(p[0]+off*0.7,p[1]+off*.4) for p in sk2],closed=(not strokes)); c.stroke()
    def line(s,pts,col=INK,lw=1.6,alpha=1,key=5,amp=.5,closed=False):
        c=s.c; c.set_source_rgba(col[0],col[1],col[2],alpha); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
        s.path(s.wob(pts,amp,key) if len(pts)>2 else pts,closed=closed) if len(pts)>2 else (c.move_to(*pts[0]),c.line_to(*pts[1]))
        c.stroke()

def ribbon(P,R,cap=6):
    n=len(P); L=[];Rr=[]
    for i in range(n):
        a=P[max(i-1,0)];b=P[min(i+1,n-1)]
        t=(b[0]-a[0],b[1]-a[1]); m=math.hypot(*t) or 1; nx,ny=-t[1]/m,t[0]/m
        L.append((P[i][0]+nx*R[i],P[i][1]+ny*R[i])); Rr.append((P[i][0]-nx*R[i],P[i][1]-ny*R[i]))
    def arc(i,sgn):
        a=P[max(i-1,0)];b=P[min(i+1,n-1)]; t=math.atan2(b[1]-a[1],b[0]-a[0])
        out=[]
        for k in range(1,cap):
            th=t+sgn*(-math.pi/2+math.pi*k/cap) if sgn>0 else t+math.pi/2+math.pi*k/cap*(-1)
            out.append((P[i][0]+math.cos(th)*R[i]*1.0,P[i][1]+math.sin(th)*R[i]))
        return out
    # end cap (around last point, from left side to right side), start cap (right to left)
    t=math.atan2(P[-1][1]-P[-2][1],P[-1][0]-P[-2][0])
    endc=[(P[-1][0]+math.cos(t+math.pi/2-math.pi*k/cap)*R[-1],P[-1][1]+math.sin(t+math.pi/2-math.pi*k/cap)*R[-1]) for k in range(1,cap)]
    t0=math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0])
    stc=[(P[0][0]+math.cos(t0-math.pi/2-math.pi*k/cap)*R[0],P[0][1]+math.sin(t0-math.pi/2-math.pi*k/cap)*R[0]) for k in range(1,cap)]
    return L+endc+Rr[::-1]+stc

def hull(pts):
    pts=sorted(set((round(p[0],2),round(p[1],2)) for p in pts))
    if len(pts)<3: return pts
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]

COL=dict(coat=(0.60,0.60,0.585),coat_d=(0.50,0.50,0.49),vest=(0.72,0.71,0.68),trou=(0.47,0.45,0.43),
 skin=(0.93,0.80,0.66),hair=(0.97,0.965,0.94),cap=(0.46,0.46,0.47),boot=(0.50,0.31,0.20),cane=(0.52,0.37,0.24),
 shirt=(0.80,0.76,0.68))

class OldMan:
    HIP=(10.5,-4); UP=41.5; LO=41.5; UA=30.0; FA=29.0
    def __init__(s,S=3.3,gy=640):
        s.S=S; s.gy=gy
    # ---- projection helpers
    def W2S(s,p): return (s.cx+(p[0])*s.S, s.gy-p[1]*s.S)
    def pose(s,st):
        """st: dict of controls -> joint world positions"""
        J={}; psi=st['yaw']; pel=V(st['X'],st['pelY'],0)
        J['pel']=pel; J['psi']=psi
        twist=st.get('twist',0)+st.get('spine_turn',0); J['psit']=psi+twist
        lean=st.get('lean',0.05)
        def T(x,h,z=0.0):   # torso-local -> world
            p=V(x,h*math.cos(lean),z+h*math.sin(lean)); return pel+rotY(p,J['psit'])
        J['T']=T
        # legs
        for side,sx in (('L',1),('R',-1)):
            hip=pel+rotY(V(sx*s.HIP[0],s.HIP[1],0),psi)
            ft=st['foot'+side]; ank=ft[0]
            pole=nrm(rotY(V(sx*0.15,0.12*st.get('sit',0)*6,1),psi)) if st.get('sit',0)<0.5 else nrm(rotY(V(sx*.15,1.4,0.7),psi))
            knee,ank2=ik(hip,ank,s.UP,s.LO,pole)
            J['hip'+side]=hip;J['knee'+side]=knee;J['ank'+side]=ank2;J['ftdir'+side]=ft[1]
        # arms
        for side,sx in (('L',1),('R',-1)):
            sh=T(sx*20.5,46.5); J['sh'+side]=sh
            tgt=st['hand'+side]
            pole=nrm(rotY(V(sx*0.8,-0.3,-1.0),J['psit']))
            el,hd=ik(sh,tgt,s.UA,s.FA,pole)
            J['el'+side]=el;J['hd'+side]=hd
        J['neck']=T(0,56); J['headc']=T(0,70,2.0)
        return J
    def draw(s,ctx,st,cx):
        s.cx=cx; ink=Ink(ctx); J=s.pose(st); items=[]
        S=s.S; P=s.W2S
        psi=J['psi']; psit=J['psit']; fr=math.cos(psit)
        key=int(st['t']*8)%3   # slow boil
        def add(z,f): items.append((z,len(items),f))
        # --- legs
        for side,sx in (('L',1),('R',-1)):
            hip,knee,ank=J['hip'+side],J['knee'+side],J['ank'+side]
            z=(hip[2]+knee[2]+ank[2])/3
            def leg(hip=hip,knee=knee,ank=ank,sx=sx,side=side):
                shin_t=knee+(ank-knee)*0.62
                pts=[P(hip),P(knee),P(ank)]
                ink.shape(ribbon(pts,[7.0*S,5.8*S,4.2*S]),COL['trou'],lw=2,hatch=.25,hang=70,key=3+sx)
                # boot
                fd=J['ftdir'+side]; f=rotY(V(0,0,1),fd); l=rotY(V(1,0,0),fd)
                bp=[]
                for lat in(-5.2,5.2):
                    for (ff,uu) in ((-6.5,10.5),(-8,3),(-6.5,0),(14,0),(18,3.2),(13.5,8),(7,12),(3,13)):
                        q=V(ank[0],0,ank[2])+f*ff+l*lat+V(0,uu,0)
                        q=q+V(0,(ank[1]-10),0)*(uu/13.0) if False else q
                        bp.append(P(q))
                # lift: boots follow ankle height
                dy=(ank[1]-10)*S
                bp=[(x,y-dy) for x,y in bp]
                ink.shape(hull(bp),COL['boot'],lw=2.2,hatch=.3,hang=30,key=11+sx)
            add(-1.0+0.01*z,leg)
        # --- cane (behind or in front, by hand R)
        tip=st['caneTip']; top=st['caneTop']
        zc=tip[2]
        def cane():
            ink.line([P(tip),P(top)],col=(0.25,0.17,0.10),lw=4.4,alpha=1,key=2)
            ink.line([P(tip)[:2],P(top)[:2]],col=COL['cane'],lw=2.6,alpha=1)
            fwd=rotY(V(0,0,1),psi)
            h=[P(top),P(top+V(0,3.5,0)+fwd*3.0),P(top+V(0,3.8,0)+fwd*8),P(top+V(0,-0.5,0)+fwd*10.5)]
            ink.line(h,col=(0.25,0.17,0.10),lw=4.4); ink.line(h,col=COL['cane'],lw=2.6)
            # ground scribble
            ink.line([(P(tip)[0]-9,P(tip)[1]+1),(P(tip)[0]+9,P(tip)[1]+1)],lw=1.2,alpha=.5)
        add(zc+0.5,cane)
        # --- lower coat (ribbon along the mean of both legs, hem on the shin)
        def legpt(side,u):
            hip,knee,ank=J['hip'+side],J['knee'+side],J['ank'+side]; sh_=knee+(ank-knee)*0.62
            return hip+(knee-hip)*(2*u) if u<=0.5 else knee+(sh_-knee)*((u-0.5)*2)
        def lowercoat():
            e=lerp(0.86,0.52,st.get('sit',0)); us=[0,0.2*e,0.45*e,0.7*e,0.9*e,e]; cen=[];rad=[]
            for u in us:
                pl=legpt('L',u);pr=legpt('R',u); m=(pl+pr)/2; cen.append(P(m))
                spread=abs(P(pl)[0]-P(pr)[0])/2
                a=lerp(19.5,23.0,u);b=lerp(11.8,13.5,u)
                base=math.sqrt((a*math.cos(psit))**2+(b*math.sin(psit))**2)*S
                r_=max(base,spread+7.5*S*(0.7+0.5*u)); rad.append(lerp(r_,12.5*S,0.85*st.get('sit',0)*min(1,u*3)))
            ink.shape(ribbon(cen,rad,cap=3),COL['coat'],lw=2.4,hatch=.3,hang=75,key=41)
            for k in (-0.55,-0.15,0.3,0.65):
                pts=[(c[0]+k*r_*0.9,c[1]) for c,r_ in zip(cen[1:],rad[1:])]
                ink.line(pts,lw=1.1,alpha=.45,key=45+int(k*10))
        add(min(J['hipL'][2],J['hipR'][2])-0.001+1.2 if False else pelz(J)+0.02,lowercoat)
        # --- torso loft (coat)
        secs=[(-8,20.5,12.5),(0,19.5,11.8),(14,19,11.3),(30,21,11.8),(44,23,10.8),(51,19.5,9.2),(56.5,8,7)]
        pel=J['pel']
        def torso():
            Lp=[];Rp=[];cs=[]
            for h,a,b in secs:
                c=P(J['T'](0,h)); w=math.sqrt((a*math.cos(psit))**2+(b*math.sin(psit))**2)*S
                Lp.append((c[0]-w,c[1]));Rp.append((c[0]+w,c[1]));cs.append(c)
            poly=Lp[::-1]+Rp   # hem-left ... up ... top ... right down
            # draw order: left side bottom->top gives reversed
            poly=Rp[::-1]+Lp   # right top->bottom? build as closed loop
            loop=Lp+Rp[::-1]
            ink.shape(loop,COL['coat'],lw=2.4,hatch=.3,hang=72,key=31,strokes=[Lp,Rp])
            # center seam / front details
            if fr>0.08:
                def fp(x,h): return P(J['T'](x,h,secs_b(h)))
                # vest panel
                vest=[fp(-7,48),fp(7,48),fp(8.5,6),fp(-8.5,6)]
                ink.shape(vest,COL['vest'],lw=1.6,hatch=.3,hang=80,key=33)
                for h in (38,28,18,9): 
                    p=fp(0,h); ctx.set_source_rgb(*INK); ctx.arc(p[0],p[1],1.5,0,6.3); ctx.fill()
                # shirt collar V
                ink.shape([fp(-4,56),fp(4,56),fp(0,44)],COL['shirt'],lw=1.4,key=34)
                # lapels
                for sx in(-1,1):
                    lap=[fp(sx*4.5,56),fp(sx*14,49),fp(sx*10,36),fp(sx*8,12),fp(sx*5.5,34)]
                    ink.shape(lap,COL['coat_d'],lw=1.8,hatch=.35,hang=50,key=35+sx)
                # pocket flaps
                for sx in(-1,1):
                    ink.line([fp(sx*17,12),fp(sx*10.5,10)],lw=1.6)
                    ink.line([fp(sx*17,12),fp(sx*17.5,3)],lw=1.2,alpha=.6)
            else:
                ink.line([P(J['T'](0,52,-9)),P(J['T'](0,-6,-12))],lw=1.4,alpha=.6)
                ink.shape([P(J['T'](-8,56,-7)),P(J['T'](8,56,-7)),P(J['T'](9,49,-9)),P(J['T'](-9,49,-9))],COL['coat_d'],lw=1.4,key=36)
        def secs_b(h):
            for i in range(len(secs)-1):
                if secs[i][0]<=h<=secs[i+1][0]:
                    t=(h-secs[i][0])/(secs[i+1][0]-secs[i][0]); return lerp(secs[i][2],secs[i+1][2],t)*1.0
            return 10
        add(pel[2]+0.05,torso)
        # --- arms
        for side,sx in (('L',1),('R',-1)):
            sh,el,hd=J['sh'+side],J['el'+side],J['hd'+side]
            z=(sh[2]+el[2]+hd[2])/3
            def arm(sh=sh,el=el,hd=hd,sx=sx,side=side):
                d=nrm(hd-el); wrist=hd
                ink.shape(ribbon([P(sh),P(el),P(wrist)],[6.3*S,5.6*S,4.4*S]),COL['coat'],lw=2.2,hatch=.3,hang=80,key=50+sx)
                # cuff
                c0=P(wrist-d*3.5); ink.line([(c0[0]-0,c0[1]),(c0[0]+0.01,c0[1])],lw=1)
                pw=st.get('pointL',0) if side=='L' else 0
                hp=P(hd+d*3.2)
                pts=[P(hd+d*1.0+V(0,0,0)),P(hd+d*5.8)]
                ink.shape(ribbon(pts,[4.0*S,3.6*S]),COL['skin'],lw=1.8,key=60+sx)
                if pw>0.5:
                    ink.shape(ribbon([P(hd+d*5),P(hd+d*11.5)],[1.5*S,1.2*S]),COL['skin'],lw=1.5,key=64)
            add(z-0.15,arm)
        # --- neck + head
        def neck():
            ink.shape(ribbon([P(J['T'](0,54)),P(J['headc']-V(0,8,0))],[4.8*S,4.5*S]),COL['skin'],lw=1.8,key=70)
        add(pel[2]+0.2,neck)
        def head(): s.draw_head(ink,ctx,st,J)
        add(J['headc'][2]+0.3,head)
        # --- shadow first
        ctx.save(); ctx.translate(*P(V(J['pel'][0],0,0))); ctx.scale(1,0.13)
        g=cairo.RadialGradient(0,0,0,0,0,26*S); g.add_color_stop_rgba(0,0.25,0.2,0.15,0.32); g.add_color_stop_rgba(1,0.25,0.2,0.15,0)
        ctx.set_source(g); ctx.arc(0,0,26*S,0,6.3); ctx.fill(); ctx.restore()
        items.sort(key=lambda t:(round(t[0],2),t[1]))
        for z,i,f in items: f()

    def draw_head(s,ink,ctx,st,J):
        S=s.S; Cw=J['headc']; C=s.W2S(Cw)
        psih=J['psit']+st.get('headturn',0); pit=st.get('headpitch',0)
        rx,ry,rz=10.5,13.0,12.0
        def hp(x,y,z):
            y2=y*math.cos(pit)-z*math.sin(pit); z2=z*math.cos(pit)+y*math.sin(pit)
            X=x*math.cos(psih)+z2*math.sin(psih); Z=-x*math.sin(psih)+z2*math.cos(psih)
            return (C[0]+X*S,C[1]-y2*S),Z
        def surf(x,y,off=0.0):
            v=1-(x/rx)**2-(y/ry)**2; z=rz*math.sqrt(max(v,0.0))+off; return hp(x,y,z)
        face=math.cos(psih)
        skin=COL['skin'] if face>-0.15 else COL['hair']
        sw=math.sqrt((rx*math.cos(psih))**2+(rz*math.sin(psih))**2)*S
        # ears and side hair (behind head if far side)
        def ear(sx):
            (p,Z)=hp(sx*rx*0.98,-1.2,-1.0)
            return p,Z
        for sx in(-1,1):
            p,Z=ear(sx)
            if Z<0:
                ink.shape(ellipse_pts(p,1.9*S,3.4*S),COL['skin'],lw=1.6,key=80+sx)
        # skull
        ink.shape(ellipse_pts((C[0],C[1]),sw,ry*S),skin,lw=2.4,hatch=.12,hang=60,key=90)
        for sx in(-1,1):
            p,Z=ear(sx)
            if Z>=0:
                ink.shape(ellipse_pts(p,max(1.0,1.3*S*abs(math.sin(psih))+0.8*S),3.2*S),COL['skin'],lw=1.5,key=84+sx)
        # white hair tufts at the sides
        for sx in(-1,1):
            p,Z=hp(sx*(rx-0.4),2.0,-2.5)
            ink.shape(ellipse_pts(p,3.0*S,6.8*S),COL['hair'],lw=1.6,hatch=.25,hang=95,key=94+sx)
        if face>-0.15:
            m=st.get('mood',0.0)   # -1 sad .. +1 smile
            blink=st.get('blink',0); heavy=max(0.45,st.get('heavy',0.0))
            # brows + eyes
            for sx in(-1,1):
                p,Z=surf(sx*4.4,2.0)
                if Z>1.5:
                    ew=2.6*S*max(0.25,min(1,Z/rz)); eh=(1.5*(1-blink)*(1-0.45*heavy))*S
                    ink.shape(ellipse_pts(p,ew,max(eh,1.0)),(0.96,0.94,0.9),lw=1.4,key=100+sx)
                    pp,_=surf(sx*4.4+st.get('gaze',0)*0.8,1.9)
                    ctx.set_source_rgb(*INK); ctx.save(); ctx.translate(*pp); ctx.scale(1,max(eh/(1.5*S),0.2)); ctx.arc(0,0,0.95*S*max(.4,Z/rz),0,6.3); ctx.restore(); ctx.fill()
                    # lid lines + bags
                    a,_=surf(sx*4.4-2.8,2.9-heavy*0.8); b,_=surf(sx*4.4+2.8,2.9-heavy*0.8)
                    ink.line([a,((a[0]+b[0])/2,a[1]-0.6*S),b],lw=1.5)
                    a,_=surf(sx*4.4-2.2,-0.5); b,_=surf(sx*4.4+2.2,-0.5)
                    ink.line([a,((a[0]+b[0])/2,a[1]+0.5*S),b],lw=1.0,alpha=.6)
                    # brow
                    tilt=-m*0.0+max(0,-m)*1.8
                    q0,_=surf(sx*1.8,4.6+tilt*0.9); q1,_=surf(sx*7.2,4.4-tilt*0.5+max(0,m)*0.5)
                    qm,_=surf(sx*4.6,5.6+max(0,m)*.4)
                    ink.line([q0,qm,q1],col=(0.42,0.40,0.38),lw=3.0,key=110+sx)
            # forehead lines
            for k,yy in enumerate((7.3,)):
                a,Za=surf(-6,yy); b,Zb=surf(6,yy)
                if Za>2 and Zb>2 and abs(m)<2: ink.line([a,((a[0]+b[0])/2,a[1]+0.8*S),b],lw=1.0,alpha=.45)
            # nose
            bt,Z1=surf(0,2.0); tipP,Z2=surf(0,-3.2,3.6); aL,Z3=surf(-2.4,-3.4,1.6); aR,Z4=surf(2.4,-3.4,1.6)
            if Z2>-3.5:
                nose=[bt,aL,tipP,aR]
                ink.shape(nose,(0.90,0.74,0.60),lw=1.7,key=120)
            # moustache + beard drawn after
        # peak (visor) behind dome if facing away handled by hiding
        # beard
        if face>-0.35:
            bs=[(-4,10.2,8.8,5.0),(-9,11.0,9.8,5.4),(-16,9.8,8.2,5.4),(-24,7.0,5.8,5.8),(-31,3.8,3.2,6.2),(-37,0.5,0.5,6.8)]
            sway=st.get('beardsway',0)
            Lp=[];Rp=[];mid=[]
            for y,a,b,zc in bs:
                bw=math.sqrt((a*math.cos(psih))**2+(b*math.sin(psih))**2)*S
                (cp,_)=hp(0,y*0.98,zc+(0 if y>-10 else 0))
                # hang vertically (ignore pitch tilt below chin)
                cpx=C[0]+ (zc*math.sin(psih))*S + sway*((-y-4)/33.0)**2*S*4
                cpy=C[1]-y*S+ (0)
                Lp.append((cpx-bw,cpy));Rp.append((cpx+bw,cpy));mid.append((cpx,cpy,a,b,y))
            c0=mid[0]; bw0=Rp[0][0]-c0[0]; y0=C[1]
            Lp[0]=(c0[0]-bw0,C[1]+0.8*S); Rp[0]=(c0[0]+bw0,C[1]+0.8*S)
            arch=[(c0[0]-bw0*.55,C[1]+3.4*S),(c0[0],C[1]+4.6*S),(c0[0]+bw0*.55,C[1]+3.4*S)]
            loop=Lp+Rp[::-1]+arch[::-1]
            ink.shape(loop,COL['hair'],lw=2.1,hatch=.28,hang=96,sp=4.2,key=130,strokes=[Lp+[mid[-1][:2]],Rp+[mid[-1][:2]],[Lp[0]]+arch+[Rp[0]]],amp=.8)
            # strands
            r=random.Random(5)
            for k in range(-4,5):
                fr_=k/4.5; pts=[]
                for (cx_,cy_,a,b,y) in mid[:-1]:
                    bw=math.sqrt((a*math.cos(psih))**2+(b*math.sin(psih))**2)*S
                    pts.append((cx_+fr_*bw*0.85+r.uniform(-.5,.5),cy_))
                pts.append((mid[-1][0]+fr_*2,mid[-1][1]-3))
                ink.line(pts,lw=0.9,alpha=.5,key=140+k,amp=.8)
            # mouth
            mo=st.get('mouth',0.0); sm=max(0,st.get('mood',0))
            mp,Zm=hp(0,-8.5,rz*0.62+4.2)
            if Zm>1:
                wv=(3.6+1.6*sm)*S*abs(math.cos(psih))+0.8*S
                hh=(0.5+mo*2.6+sm*1.2)*S
                if wv>2:
                    ink.shape(mouth_pts(mp,wv,hh,sm),(0.30,0.12,0.12),lw=1.4,key=150,amp=.3)
                    if sm>0.4 and mo<0.3:
                        ctx.set_source_rgb(0.97,0.96,0.92); ctx.save(); ctx.translate(mp[0],mp[1]-0.15*S); ctx.scale(1,0.4); ctx.arc(0,0,wv*0.7,math.pi,0 ); ctx.fill(); ctx.restore()
            # moustache ridge lines
            for sx in(-1,1):
                a,Za=hp(sx*1.2,-4.8,rz*0.75+3.4); b,Zb=hp(sx*8.0,-7.4,rz*0.35+2.0)
                if Za>0: ink.line([a,((a[0]+b[0])/2,(a[1]+b[1])/2+1.3*S),b],lw=1.6,key=160+sx)
        # cap
        def cp(x,y,z): return hp(x,y,z)
        pk=[cp(-9.5,7.2,10.5)[0],cp(9.5,7.2,10.5)[0],cp(8.5,5.7,20.0)[0],cp(8.0,4.5,19.5)[0],cp(-8.0,4.5,19.5)[0],cp(-8.5,5.7,20.0)[0]]
        if face>-0.2 and Z_of(pk)>0:
            ink.shape(pk,(0.34,0.34,0.35),lw=2.2,hatch=.3,hang=20,key=170)
        capw=math.sqrt((14.8*math.cos(psih))**2+(15.2*math.sin(psih))**2)*S
        cc=cp(0,7.4,0)[0]
        top=[];N=18
        for k in range(N+1):
            th=math.pi-math.pi*k/N
            top.append((cc[0]+math.cos(th)*capw,cc[1]-math.sin(th)*9.8*S))
        bot=[(cc[0]+capw*(1-2*k/6.0)*0.98, cc[1]+ (0.5+0.7*math.sin(math.pi*k/6.0))*S) for k in range(1,6)]
        ink.shape(top+bot,COL['cap'],lw=2.5,hatch=.4,hang=50,sp=4.0,key=180,strokes=None)
        # seams
        for lon in range(-60,61,30):
            la=math.radians(lon)
            rim,Zr=cp(14.0*math.sin(la),7.0,14.8*math.cos(la)); topp,_=cp(0,17.0,0)
            if Zr>-1:
                mid_=((rim[0]+topp[0])/2+(rim[0]-cc[0])*0.12,(rim[1]+topp[1])/2-1.2*S)
                ink.line([rim,mid_,topp],lw=1.1,alpha=.7,key=190+lon)
        bx,by=cp(0,17.2,0)[0]; ctx.set_source_rgb(*INK); ctx.arc(bx,by,1.4*S*0.6,0,6.3); ctx.fill()
        ink.line([(cc[0]-capw*0.97,cc[1]+0.3*S),(cc[0]+capw*0.97,cc[1]+0.3*S)],lw=1.6,alpha=.8)

def Z_of(pts): return 1
def pelz(J): return J['pel'][2]
def ellipse_pts(c,rx,ry,n=20):
    return [(c[0]+math.cos(2*math.pi*k/n)*rx,c[1]+math.sin(2*math.pi*k/n)*ry) for k in range(n)]
def mouth_pts(c,w,h,sm):
    pts=[]
    for k in range(9):
        t=k/8; x=-w+2*w*t
        pts.append((c[0]+x,c[1]-sm*0.35*h*0 -(sm*h*0.9)*(1-(2*t-1)**2)*0 + 0.0))
    top=[(c[0]+(-w+2*w*k/8),c[1]-h*0.35*math.sin(math.pi*k/8)+ (1-math.sin(math.pi*k/8))*0.0) for k in range(9)]
    bot=[(c[0]+(w-2*w*k/8),c[1]+h*math.sin(math.pi*k/8)*(1.0)) for k in range(9)]
    # smile curves corners up
    top=[(x,y-sm*h*0.3*(abs(x-c[0])/w)**2*2) for x,y in top]
    bot=[(x,y-sm*h*0.3*(abs(x-c[0])/w)**2*2) for x,y in bot]
    return top[:-1]+bot[:-1]
