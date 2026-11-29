"""toonrig: original cartoon characters on a 3D skeleton (IK legs/arms), pycairo, no art assets, no AI."""
import sys, math, random
sys.path.insert(0,'/tmp/ink')
import numpy as np, cairo
from inkrig import Ink, ribbon, hull, ik, rotY, V, nrm, lerp, sstep, ellipse_pts

OL=(0.16,0.10,0.12)
def lc(c,k): return tuple(max(0,min(1,x*k)) for x in c)

SPECS={
 'samir':dict(kind='trousers',skin=(0.80,0.56,0.40),hair=(0.12,0.09,0.09),shirt=(0.27,0.62,0.66),vest=(0.93,0.66,0.20),pants=(0.35,0.30,0.52),shoe=(0.55,0.25,0.15),beanie=(0.86,0.30,0.25),
   hd=(17.5,17.5,16.5),UP=17.0,LO=17.0,ank=5.0,hipx=7.5,legr=(7.2,6.2,5.6),torso=[(-3,13.5,11),(8,16,13.5),(20,18,14.5),(30,16.5,12.5),(36,11,9),(40,6,5.5)],
   shx=15.0,shh=30,UA=15.0,FA=14.0,armr=(5.0,4.4,3.6),neckh=40,headh=40+19,eye=(6.4,1.8,3.6,4.6,2.2),mouth_y=-8.5,brow_y=8.5,
   stride=11.0,shoe_l=(10,24),shoe_w=7.0),
 'lina':dict(kind='dress',skin=(0.62,0.40,0.28),hair=(0.20,0.11,0.08),shirt=(0.58,0.35,0.78),vest=(0.95,0.80,0.25),pants=(0.28,0.20,0.40),shoe=(0.85,0.22,0.35),beanie=None,
   hd=(15.5,17.0,14.5),UP=23.0,LO=23.0,ank=5.0,hipx=5.2,legr=(3.7,3.2,2.9),torso=[(-2,9,7),(8,9.5,7.5),(18,10,8),(26,10.5,8),(31,6,5),(34,3.5,3.5)],
   shx=10.0,shh=26.5,UA=15.5,FA=14.5,armr=(3.5,3.0,2.7),neckh=34,headh=34+17.5,eye=(5.4,1.8,3.9,5.5,2.7),mouth_y=-8.0,brow_y=9.6,
   stride=15.0,shoe_l=(7,17),shoe_w=4.6),
}

def cel(ctx,pts,fill,lw=3.2,shade=None,sdx=-2.2,sdy=2.4,closed=True,ink=None):
    ink=ink or Ink(ctx)
    ink.path(pts); ctx.set_source_rgb(*fill); ctx.fill()
    if shade is not None:
        ctx.save(); ink.path(pts); ctx.clip()
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        ctx.rectangle(min(xs)-50,min(ys)-50,max(xs)-min(xs)+100,max(ys)-min(ys)+100)
        ink.path([(x+sdx*3,y+sdy*3) for x,y in pts]); ctx.set_source_rgb(*shade); ctx.fill(); ctx.restore()
    ctx.set_source_rgb(*OL); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ink.path(pts); ctx.stroke()

class Toon:
    def __init__(s,name,S=3.6):
        s.n=name; s.p=SPECS[name]; s.S=S; s.gy=640; s.cx=640
    def P(s,v): return (s.cx+v[0]*s.S, s.gy-v[1]*s.S)
    def pose(s,st):
        p=s.p; J={}; psi=st['yaw']; pel=V(st['X'],st['pelY'],st.get('Z',0.0)); J['pel']=pel; J['psi']=psi
        J['psit']=psi+st.get('twist',0)+st.get('spine_turn',0); lean=st.get('lean',0.03)
        def T(x,h,z=0.0):
            q=V(x,h*math.cos(lean),z+h*math.sin(lean)); return pel+rotY(q,J['psit'])
        J['T']=T; sit=st.get('sit',0)
        for side,sx in(('L',1),('R',-1)):
            hip=pel+rotY(V(sx*p['hipx'],-2,0),psi)
            pole=nrm(rotY(V(sx*.1,0.6*sit+0.05,1.0),psi))
            knee,ank=ik(hip,st['foot'+side][0],p['UP'],p['LO'],pole)
            J['hip'+side]=hip;J['knee'+side]=knee;J['ank'+side]=ank;J['fd'+side]=st['foot'+side][1]
            sh=T(sx*p['shx'],p['shh'])
            pole=nrm(rotY(V(sx*0.9,-0.4,-0.9),J['psit']))
            el,hd=ik(sh,st['hand'+side],p['UA'],p['FA'],pole)
            J['sh'+side]=sh;J['el'+side]=el;J['hd'+side]=hd
        J['headc']=T(0,p['headh'],1.0)
        return J
    def draw(s,ctx,st):
        p=s.p; S=s.S; P=s.P; ink=Ink(ctx); J=s.pose(st); items=[]
        psi=J['psi']; psit=J['psit']
        def add(z,f): items.append((z,len(items),f))
        sk,sh_=p['skin'],lc(p['skin'],0.82)
        # shadow
        ctx.save(); ctx.translate(*P(V(J['pel'][0],0,0))); ctx.scale(1,0.16)
        g=cairo.RadialGradient(0,0,0,0,0,22*S); g.add_color_stop_rgba(0,0.2,0.15,0.2,0.30); g.add_color_stop_rgba(1,0.2,0.15,0.2,0)
        ctx.set_source(g); ctx.arc(0,0,22*S,0,6.3); ctx.fill(); ctx.restore()
        # legs
        for side,sx in(('L',1),('R',-1)):
            hip,knee,ank=J['hip'+side],J['knee'+side],J['ank'+side]; z=(hip[2]+knee[2]+ank[2])/3
            def leg(hip=hip,knee=knee,ank=ank,side=side):
                col=p['pants'] if p['kind']=='trousers' else p['skin']
                cel(ctx,ribbon([P(hip),P(knee),P(ank)],[p['legr'][0]*S,p['legr'][1]*S,p['legr'][2]*S]),col,shade=lc(col,.8),ink=ink)
                fd=J['fd'+side]; f=rotY(V(0,0,1),fd); l=rotY(V(1,0,0),fd); bp=[]
                L0,L1=p['shoe_l']; w=p['shoe_w']
                for lat in(-w*.55,w*.55):
                    for ff,uu in((-3.5,6.5),(-4.2,1.5),(-2.5,0),(L1*0.55,0),(L1*0.7,2.4),(L1*0.6,5),(2,7)):
                        q=V(ank[0],0,ank[2])+f*ff+l*lat; bp.append(P(q+V(0,uu+ank[1]-p['ank'],0)))
                cel(ctx,hull(bp),p['shoe'],shade=lc(p['shoe'],.75),ink=ink)
            add(-1.0+0.01*z,leg)
        # lower garment
        if p['kind']=='dress':
            def skirt():
                cen=[];rad=[]
                e=lerp(0.55,0.78,st.get('sit',0))
                for u in (0,0.3,0.6,0.85,1.0):
                    uu=u*e
                    def lp(side):
                        h_,k_=J['hip'+side],J['knee'+side]; return h_+(k_-h_)*(uu*2)
                    m=(lp('L')+lp('R'))/2; cen.append(P(m)); sp=abs(P(lp('L'))[0]-P(lp('R'))[0])/2
                    base=lerp(10.5,19.0,u**0.8)*S*(abs(math.cos(psit))*0.75+0.25)
                    rad.append(max(base,sp+4*S*u))
                cel(ctx,ribbon(cen,rad,cap=3),p['shirt'],shade=lc(p['shirt'],.78),ink=ink)
                # hem trim
                ctx.set_source_rgb(*p['vest']); ctx.set_line_width(3.0); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                c=cen[-1]; r=rad[-1]*0.82; ctx.move_to(c[0]-r,c[1]-3); ctx.line_to(c[0]+r,c[1]-3); ctx.stroke()
            add(J['pel'][2]+0.02,skirt)
        # torso
        def torso():
            Lp=[];Rp=[]
            for h,a,b in p['torso']:
                c=P(J['T'](0,h)); w=math.sqrt((a*math.cos(psit))**2+(b*math.sin(psit))**2)*S
                Lp.append((c[0]-w,c[1]));Rp.append((c[0]+w,c[1]))
            cel(ctx,Lp+Rp[::-1],p['shirt'],shade=lc(p['shirt'],.78),ink=ink)
            fr=math.cos(psit)
            if p['kind']=='trousers':
                # vest
                if fr>0.15:
                    def fp(x,h,z): return P(J['T'](x,h,z))
                    hz=lambda h:[b for hh,a,b in p['torso'] if hh>=h][0]*0.96
                    vest=[fp(-8,36,8),fp(-12.5,22,13.5),fp(-12,4,12),fp(12,4,12),fp(12.5,22,13.5),fp(8,36,8),fp(0,28,12)]
                    cel(ctx,vest,p['vest'],shade=lc(p['vest'],.8),ink=ink,lw=2.8)
                    for h in(22,13,5): c=fp(0,h,14); ctx.set_source_rgb(*OL); ctx.arc(c[0],c[1],1.7*S/3.6*1.4,0,6.3); ctx.fill()
                    cel(ctx,[fp(-5,41,6),fp(5,41,6),fp(0,29,11.5)],(0.97,0.95,0.9),ink=ink,lw=2.2)
                else: pass
            else:
                if fr>0.15:
                    fp=lambda x,h,z: P(J['T'](x,h,z))
                    # collar + belt
                    cel(ctx,[fp(-5,33,6),fp(5,33,6),fp(0,26,8.5)],(0.97,0.95,0.9),ink=ink,lw=2.2)
                belt=[P(J['T'](-1,0,0)),P(J['T'](1,0,0))]
                Lb=P(J['T'](0,3)); w=math.sqrt((9*math.cos(psit))**2+(7.5*math.sin(psit))**2)*S
                ctx.set_source_rgb(*p['vest']); ctx.set_line_width(5); ctx.move_to(Lb[0]-w,Lb[1]); ctx.line_to(Lb[0]+w,Lb[1]); ctx.stroke()
        add(J['pel'][2]+0.05,torso)
        # arms
        for side,sx in(('L',1),('R',-1)):
            sh,el,hd=J['sh'+side],J['el'+side],J['hd'+side]; z=(sh[2]+el[2]+hd[2])/3
            def arm(sh=sh,el=el,hd=hd,side=side):
                r=p['armr']; d=nrm(hd-el)
                cel(ctx,ribbon([P(el),P(hd-d*2)],[r[1]*S*0.8,r[2]*S*0.85]),sk,shade=sh_,ink=ink)
                sleeve=p['shirt'] if p['kind']=='trousers' else p['shirt']
                cel(ctx,ribbon([P(sh),P(el+(sh-el)*0.0)],[r[0]*S,r[1]*S*1.05]),sleeve,shade=lc(sleeve,.78),ink=ink)
                hp=P(hd+d*2.4); hr=(r[2]+1.3)*S
                cel(ctx,ellipse_pts(hp,hr,hr*0.95,14),sk,shade=sh_,ink=ink,lw=2.8)
                if st.get('pointL',0)>0.5 and side=='L':
                    cel(ctx,ribbon([P(hd+d*3),P(hd+d*8.5)],[1.3*S,1.1*S]),sk,ink=ink,lw=2.4)
            add(z-0.15,arm)
        add(J['pel'][2]+0.2,lambda: cel(ctx,ribbon([P(J['T'](0,p['neckh']-2)),P(J['headc']-V(0,p['hd'][1]*0.6,0))],[4.3*S,4.3*S]),sk,shade=sh_,ink=ink))
        add(J['headc'][2]+0.3,lambda: s.head(ctx,ink,st,J))
        items.sort(key=lambda t:(round(t[0],2),t[1]))
        for z,i,f in items: f()

    def head(s,ctx,ink,st,J):
        p=s.p; S=s.S; rx,ry,rz=p['hd']; C=s.P(J['headc'])
        psih=J['psit']+st.get('headturn',0); pit=st.get('headpitch',0)
        def hp(x,y,z):
            y2=y*math.cos(pit)-z*math.sin(pit); z2=z*math.cos(pit)+y*math.sin(pit)
            return (C[0]+(x*math.cos(psih)+z2*math.sin(psih))*S, C[1]-y2*S),(-x*math.sin(psih)+z2*math.cos(psih))
        def surf(x,y,off=0.0):
            v=1-(x/rx)**2-(y/ry)**2; return hp(x,y,rz*math.sqrt(max(v,0.0))+off)
        face=math.cos(psih); sk=p['skin']; hair=p['hair']; sw=math.sqrt((rx*math.cos(psih))**2+(rz*math.sin(psih))**2)*S
        em=st['emo']
        # back hair (puff) for lina
        if s.n=='lina':
            for dx in(-1,):
                pc,Z=hp(0,8.5,-8.5); rr=15.5*S
                cel(ctx,ellipse_pts(pc,rr*(0.9+0.1*abs(math.cos(psih))),rr*0.95,26),hair,shade=lc(hair,.7),ink=ink)
        # ears
        for sx in(-1,1):
            pe,Z=hp(sx*rx*0.97,-1.0,-0.5)
            if Z<0: cel(ctx,ellipse_pts(pe,2.2*S,3.4*S,14),sk,ink=ink,lw=2.6)
        cel(ctx,ellipse_pts(C,sw,ry*S,32),sk,shade=lc(sk,.84),sdx=-1.4 if face>0 else 1.4,ink=ink)
        for sx in(-1,1):
            pe,Z=hp(sx*rx*0.97,-1.0,-0.5)
            if Z>=0: cel(ctx,ellipse_pts(pe,max(1.0,1.5*S*abs(math.sin(psih))+0.7*S),3.2*S,14),sk,ink=ink,lw=2.4)
        # face
        mood=em
        if face>-0.1:
            # cheeks
            for sx in(-1,1):
                pc,Z=surf(sx*rx*0.56,-4.0)
                if Z>1.5:
                    ctx.save(); ctx.translate(*pc); ctx.scale(max(0.3,Z/rz),1); ctx.set_source_rgba(0.95,0.35,0.35,0.30); ctx.arc(0,0,2.6*S,0,6.3); ctx.fill(); ctx.restore()
            ex,ey,ew,eh,pr=p['eye']
            for sx in(-1,1):
                pe,Z=surf(sx*ex,ey)
                if Z>1.2:
                    k=max(0.5,Z/rz); w_=ew*S*k; h_=eh*S*mood['eyeopen']
                    h_=max(h_,0.5*S)
                    ctx.save(); ink.path(ellipse_pts(pe,w_,h_,22)); ctx.clip()
                    ctx.set_source_rgb(0.99,0.99,0.97); ctx.paint()
                    gx=st.get('gazex',0)*0.5; gy=st.get('gazey',0)*0.4
                    pp=(pe[0]+gx*w_*k*1.0+ math.copysign(w_*0.45*(1-k),math.sin(psih)), pe[1]-gy*h_)
                    ctx.set_source_rgb(0.18,0.10,0.07); ctx.save(); ctx.translate(*pp); ctx.scale(max(0.3,k),1); ctx.arc(0,0,min(pr*S*mood['pupil'],h_*0.92),0,6.3); ctx.restore(); ctx.fill()
                    ctx.set_source_rgb(1,1,1); ctx.arc(pp[0]+0.8*S*k,pp[1]-0.9*S,0.75*S*mood['pupil'],0,6.3); ctx.fill()
                    lid=min(1,max(0,mood['lid']+st.get('blink',0)))
                    ctx.set_source_rgb(*sk); ctx.rectangle(pe[0]-w_-2,pe[1]-h_-2,2*w_+4,(2*h_+4)*lid*0.5+2*0+ (0)); ctx.fill()
                    if lid>0.02:
                        ctx.set_source_rgb(*OL); ctx.set_line_width(2.8); ctx.move_to(pe[0]-w_,pe[1]-h_+(2*h_)*lid*0.5+1); ctx.line_to(pe[0]+w_,pe[1]-h_+(2*h_)*lid*0.5+1); ctx.stroke()
                    ctx.restore()
                    ctx.set_source_rgb(*OL); ctx.set_line_width(2.6); ink.path(ellipse_pts(pe,w_,h_,22)); ctx.stroke()
                    if s.n=='lina':
                        ctx.set_line_width(2.6); ctx.move_to(pe[0]+sx*w_*0.9,pe[1]-h_*0.6); ctx.line_to(pe[0]+sx*(w_+1.6*S),pe[1]-h_*1.05); ctx.stroke()
                    # brow
                    by=p['brow_y']+mood['browup']*2.2; t=mood['browtilt']
                    a,_=surf(sx*(ex-3.2),by-t*2.2); m,_=surf(sx*ex,by+0.7+0.4*abs(t)); b,_=surf(sx*(ex+3.6),by+t*1.4)
                    ctx.set_source_rgb(*(hair if s.n=='samir' else lc(hair,1.1))); ctx.set_line_width(4.6 if s.n=='samir' else 3.4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                    ink.path([a,m,b],closed=False); ctx.stroke()
            # nose
            pn,Zn=surf(0,-2.8,2.6)
            if Zn>-3:
                r_=2.6*S*(1.15 if s.n=='samir' else 0.8)
                cel(ctx,ellipse_pts(pn,r_*max(0.7,abs(math.cos(psih))*0.4+0.6),r_*0.85,14),lc(sk,0.97),ink=ink,lw=2.6)
            # mouth
            mo=st['mouth']; wide=st['mwide']; sm=mood['smile']
            my=p['mouth_y']; pm,Zm=surf(0,my,1.0)
            if Zm>0.5:
                wk=abs(math.cos(psih))*0.9+0.1
                w_=(3.4+2.6*max(0,wide)+1.8*max(0,sm)-1.2*max(0,-wide))*S*wk*(1.0 if s.n=='samir' else 0.85)
                h_=(0.2+mo*4.2*(1-0.4*max(0,wide)))*S
                cl=sm*1.7*S   # corner lift
                top=[(pm[0]+(-w_+2*w_*k/10),pm[1]-cl*((abs(2*k/10-1))**2)+cl*0.0 - h_*0.0) for k in range(11)]
                top=[(x,y-0.0) for x,y in top]
                bot=[(pm[0]+(w_-2*w_*k/10),pm[1]+h_*math.sin(math.pi*k/10)-cl*(abs(2*k/10-1))**2+0.0) for k in range(11)]
                if h_<0.9*S:
                    ctx.set_source_rgb(*OL); ctx.set_line_width(3.0); ink.path([(pm[0]+(-w_+2*w_*k/10),pm[1]-cl*(abs(2*k/10-1))**2+0.9*S*sm*0) for k in range(11)],closed=False); ctx.stroke()
                else:
                    cel(ctx,top[:-1]+bot[:-1],(0.40,0.10,0.14),ink=ink,lw=2.6)
                    ctx.save(); ink.path(top[:-1]+bot[:-1]); ctx.clip()
                    ctx.set_source_rgb(0.99,0.99,0.96); ctx.rectangle(pm[0]-w_,pm[1]-3*S,2*w_,3*S+h_*0.28+ (0.2*S)); ctx.fill()
                    if h_>1.8*S:
                        ctx.set_source_rgb(0.93,0.45,0.50); ctx.save(); ctx.translate(pm[0],pm[1]+h_*0.95); ctx.scale(1,0.55); ctx.arc(0,0,w_*0.5,0,6.3); ctx.fill(); ctx.restore()
                    ctx.restore()
                    ctx.set_source_rgb(*OL); ctx.set_line_width(2.6); ink.path(top[:-1]+bot[:-1]); ctx.stroke()
            if s.n=='samir':
                # mustache
                pts=[]
                for k in range(-6,7):
                    x=k*1.35; y=-5.4-0.06*x*x+(0.8 if abs(k)>=5 else 0)
                    pt,Z=surf(x,y,1.6); pts.append((pt,Z))
                if pts[6][1]>0.5:
                    up=[q[0] for q in pts]; dn=[(q[0][0],q[0][1]+ (3.4-0.35*abs(i-6))*S*0.62) for i,q in enumerate(pts)]
                    cel(ctx,up+dn[::-1],hair,shade=lc(hair,2.0),ink=ink,lw=2.6)
            else:
                for dx,dy in((-3,-2.2),(-1.5,-3.2),(1.6,-3.1),(3.2,-2.0),(0,-1.4)):
                    pt,Z=surf(dx*1.4+ (0), dy-0.5-1.0, 0.4)
                    if Z>1: ctx.set_source_rgba(0.35,0.18,0.10,0.8); ctx.arc(pt[0],pt[1],0.5*S,0,6.3); ctx.fill()
        # hair / hat cap (hairline ring)
        def cap(col,lat0,lat_side,lat_back,front_bulge=0.0,pad=1.04):
            ring=[]
            for k in range(0,73):
                lon=-math.pi+2*math.pi*k/72
                a=abs(lon)
                if a<1.2: lat=lat0+0.0
                elif a<2.0: lat=lerp(lat0,lat_side,(a-1.2)/0.8)
                else: lat=lerp(lat_side,lat_back,min(1,(a-2.0)/1.0))
                x=rx*pad*math.cos(lat)*math.sin(lon); y=ry*pad*math.sin(lat); z=rz*pad*math.cos(lat)*math.cos(lon)
                pt,Z=hp(x,y,z); ring.append((pt,Z,lon))
            vis=[r for r in ring if r[1]>=-0.2]
            vis.sort(key=lambda r:r[0][0])
            if len(vis)<2: return None
            a0=vis[0][0]; a1=vis[-1][0]
            cx_,cy_=C; ex_,ey_=sw*pad,ry*S*pad
            ang=lambda q: math.atan2((q[1]-cy_)/ey_,(q[0]-cx_)/ex_)
            t0=ang(a1); t1=ang(a0)  # right end -> over the top -> left end
            if t0<t1: t0+=0 
            # sweep through -pi/2 (top)
            arc=[]
            tr=t0; tl=t1
            # make tl < tr going over top: angles measured with y down, top = -pi/2
            if tr>0: tr-=2*math.pi
            if tl>0: tl-=2*math.pi
            if tl>tr: tl,tr=tr,tl
            # want from right end (angle near 0 or -2pi.. ) to left end over top
            n=20; 
            a_r=ang(a1); a_l=ang(a0)
            # go from a_r decreasing to a_l through -pi/2
            if a_r>-math.pi/2: pass
            a_l2=a_l if a_l<-math.pi/2 else a_l-2*math.pi
            a_r2=a_r
            if a_r2>0.8: a_r2-=2*math.pi
            seq=[a_r2+(a_l2-a_r2)*k/n for k in range(n+1)]
            if abs(a_l2-a_r2)>2*math.pi: seq=[a_r2+(a_l2+2*math.pi-a_r2)*k/n for k in range(n+1)]
            arc=[(cx_+math.cos(a)*ex_,cy_+math.sin(a)*ey_) for a in seq]
            poly=[v[0] for v in vis]+arc
            return poly
        if s.n=='samir':
            # side hair tufts
            for sx in(-1,1):
                pe,Z=hp(sx*(rx-0.8),0.0,-1.5)
                cel(ctx,ellipse_pts(pe,2.4*S,4.2*S,12),hair,ink=ink,lw=2.4)
            poly=cap(p['beanie'],0.62,0.50,0.30,pad=1.045)
            if poly:
                cel(ctx,poly,p['beanie'],shade=lc(p['beanie'],.78),sdx=-1.0,ink=ink,lw=3.2)
                # folded brim band
                poly2=cap(lc(p['beanie'],1.12),0.62,0.50,0.30,pad=1.05)
            # pom-pom
            pc,Z=hp(0,ry*1.04+2.2,0); cel(ctx,ellipse_pts(pc,4.2*S,4.2*S,14),(0.97,0.93,0.85),shade=(0.85,0.80,0.72),ink=ink,lw=2.8)
        else:
            poly=cap(hair,0.78,0.20,-0.35,pad=1.045)
            if poly: cel(ctx,poly,hair,shade=lc(hair,.7),sdx=-1.0,ink=ink,lw=3.2)
            # bangs: swoop on front
            if face>0.1:
                bpts=[]
                for k in range(0,13):
                    u=-1+2*k/12; x=u*rx*0.99; y=ry*(0.60+0.10*math.cos(u*2.2))-2.2*abs(u)**1.7
                    pt,Z=surf(x,y,0.5); bpts.append(pt)
                topp=[]
                for k in range(12,-1,-1):
                    u=-1+2*k/12; x=u*rx*0.99; y=ry*0.99*math.sqrt(max(0,1-u*u))*0.99+ (0.8)
                    pt,Z=hp(x,y,rz*0.2); topp.append(pt)
                cel(ctx,bpts+topp,hair,shade=lc(hair,.7),sdx=-0.8,ink=ink,lw=3.0)
            # headband
            ring=[]
            for k in range(0,37):
                lon=-math.pi/2*1.15+ math.pi*1.15*k/36
                pt,Z=hp(rx*1.04*math.cos(0.62)*math.sin(lon),ry*1.04*math.sin(0.62),rz*1.04*math.cos(0.62)*math.cos(lon))
                if Z>-0.5: ring.append(pt)
            if len(ring)>3:
                ctx.set_source_rgb(*p['vest']); ctx.set_line_width(5.0); ink.path(ring,closed=False); ctx.stroke()
            # hair bow/ponytail? small side puff accents handled by puff
