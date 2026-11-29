"""modern_stickman rig: a stickman WITH a head, eyes, fingers, clothes and shoes. Line body (ink strokes), 2-bone IK limbs, grounded walk.
pycairo + numpy only. No AI, no art files. SPEC below is hashed by the style gate."""
import math, hashlib, json
import cairo
def lerp(a,b,t): return a+(b-a)*t
def sstep(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
INK=rgb('#16161d')
SPEC={
 'style':'modern_stickman','version':1,'ink':'#16161d','line':9,
 'samir':dict(role='worker, tense and proud',skin='#D9A074',hair='#16161d',top='#2E4A7D',trim='#F28C28',pants='#5C6370',shoe='#6B3B24',coat=False,cap='#F28C28',
   R=40,thigh=74,shin=74,spine=100,hw=24,arm1=58,arm2=54,stride=44,beard=True),
 'lina':dict(role='investigator, composed',skin='#B87A52',hair='#1d120e',top='#C23B4A',trim='#F3E6D0',pants='#25252e',shoe='#F3F3F3',coat=True,cap=None,
   R=38,thigh=76,shin=76,spine=98,hw=22,arm1=56,arm2=52,stride=46,beard=False)}
def spec_hash(): return hashlib.sha256(json.dumps(SPEC,sort_keys=True).encode()).hexdigest()[:16]
def char_hash(cid): return hashlib.sha256(json.dumps([SPEC['style'],SPEC['version'],SPEC['ink'],SPEC['line'],SPEC[cid]],sort_keys=True).encode()).hexdigest()[:16]
# ---- eyes: the inner state
EYES={'steady':dict(open=0.9,lid=0.0,brow=0.1,tilt=0.0,pupil=1.0,blink=False),
      'narrow':dict(open=0.9,lid=0.52,brow=-0.35,tilt=0.7,pupil=1.0,blink=False),
      'wide':dict(open=1.4,lid=0.0,brow=1.0,tilt=-0.15,pupil=0.72,blink=True),
      'worried':dict(open=1.0,lid=0.18,brow=0.5,tilt=-0.8,pupil=1.0,blink=True),
      'soft':dict(open=0.95,lid=0.12,brow=0.15,tilt=-0.2,pupil=1.05,blink=True)}
def eye_at(t,keys):
    out=dict(EYES[keys[0][1]])
    for a,nm in keys[1:]:
        w=sstep((t-a)/0.22); tg=EYES[nm]; out={k:(out[k]+(tg[k]-out[k])*w if k!='blink' else (tg[k] if w>0.5 else out[k])) for k in out}
    return out
# ---- hands: curl per finger [thumb,index,middle,ring,pinky], spread
HANDS={'fist':([0.9,1,1,1,1],0.0),'open':([0.1,0.05,0.05,0.08,0.12],0.55),'point':([0.45,0.0,1,1,1],0.0),'relax':([0.55,0.62,0.7,0.76,0.8],0.05),
       'tremble':([0.3,0.3,0.35,0.35,0.4],0.4)}
POSES={'rest':(6,100,'relax'),'fist':(16,94,'fist'),'plead':(80,38,'open'),'point':(118,-6,'point'),'neck':(16,-34,'relax'),'chest':(30,26,'open'),
       'guard':(58,30,'fist'),'half':(50,56,'tremble'),'cross':(30,42,'fist'),'lowpoint':(86,52,'point'),'raise':(66,4,'open')}
def ik2(a,b,l1,l2,pole):
    dx,dy=b[0]-a[0],b[1]-a[1]; L0=math.hypot(dx,dy) or 1e-6; L=min(max(L0,abs(l1-l2)+1e-3),(l1+l2)*0.999)
    ux,uy=dx/L0,dy/L0; aa=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-aa*aa,0)); mx,my=a[0]+ux*aa,a[1]+uy*aa
    c1=(mx-uy*h,my+ux*h); c2=(mx+uy*h,my-ux*h)
    d1=(c1[0]-a[0])*pole[0]+(c1[1]-a[1])*pole[1]; d2=(c2[0]-a[0])*pole[0]+(c2[1]-a[1])*pole[1]
    return (c1 if d1>=d2 else c2),(a[0]+ux*L,a[1]+uy*L)
def stroke(ctx,pts,w,col,cap=cairo.LINE_CAP_ROUND):
    ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.set_line_cap(cap); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
def limb(ctx,pts,w,col,ol=3.2):
    stroke(ctx,pts,w+2*ol,INK); stroke(ctx,pts,w,col)
def blob(ctx,x,y,rx,ry,col,rot=0,ol=3):
    for r,c in ((0,INK),(-ol,col)):
        ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(max(rx+r*-1*-1,1),max(ry+r,1)) if False else ctx.scale(max(rx-r*-0+0,1),max(ry,1)); ctx.restore()
    for k,c in ((ol,INK),(0,col)):
        ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(rx+k,ry+k); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgb(*c); ctx.fill()
def draw_hand(ctx,W,elbow,curl,spread,d,skin,jit,t):
    a=math.atan2(W[1]-elbow[1],W[0]-elbow[0]); dx,dy=math.cos(a),math.sin(a); P=(W[0]+dx*6,W[1]+dy*6)
    HS=1.25; fl=[(13*HS,11*HS),(14*HS,12*HS),(12*HS,10*HS),(9*HS,8*HS)]; base=[-6.5*HS,-2.2*HS,2.2*HS,6.5*HS]
    nx,ny=-dy,dx; fins=[]
    for i in range(4):
        c=curl[i+1]; sp=(i-1.5)*spread*0.22
        j=jit*(0.22*math.sin(t*95+i*1.7)+0.1*math.sin(t*61+i))
        a1=a+d*(c*1.25)+sp*d+j; a2=a1+d*c*1.5+j*0.5
        b=(P[0]+nx*base[i]*d+dx*5,P[1]+ny*base[i]*d+dy*5)
        k=(b[0]+math.cos(a1)*fl[i][0],b[1]+math.sin(a1)*fl[i][0]); e=(k[0]+math.cos(a2)*fl[i][1],k[1]+math.sin(a2)*fl[i][1]); fins.append([b,k,e])
    ta=a-d*(0.9-curl[0]*0.35)+jit*0.2*math.sin(t*80); tb=(P[0]-nx*7*d,P[1]-ny*7*d); tk=(tb[0]+math.cos(ta)*10,tb[1]+math.sin(ta)*10)
    tc=ta+d*curl[0]*1.3; te=(tk[0]+math.cos(tc)*9,tk[1]+math.sin(tc)*9); fins.append([tb,tk,te])
    fistw=min(curl[1:])
    if fistw>0.85:
        cxp,cyp=P[0]+dx*7+0.0,P[1]+dy*7
        for k,c in ((3.2,INK),(0,skin)):
            ctx.save(); ctx.translate(cxp,cyp); ctx.rotate(a); ctx.new_path(); 
            r=5; x0,y0,w_,h_=-10-k,-13-k,26+2*k,26+2*k
            ctx.arc(x0+w_-r,y0+r,r,-1.5708,0); ctx.arc(x0+w_-r,y0+h_-r,r,0,1.5708); ctx.arc(x0+r,y0+h_-r,r,1.5708,3.1416); ctx.arc(x0+r,y0+r,r,3.1416,4.7124); ctx.close_path(); ctx.restore()
            ctx.set_source_rgb(*c); ctx.fill()
        for off in (-5.5,0,5.5): stroke(ctx,[(cxp+dx*9+nx*off*d-dx*0,cyp+dy*9+ny*off*d),(cxp+dx*3+nx*off*d,cyp+dy*3+ny*off*d)],1.8,(0.45,0.3,0.24))
        tt=(P[0]-nx*d*8+dx*9,P[1]-ny*d*8+dy*9); tu=(P[0]+dx*10,P[1]+dy*10+0)
        stroke(ctx,[(P[0]+nx*d*(-9)+dx*2,P[1]+ny*d*(-9)+dy*2),(P[0]+nx*d*(-4)+dx*14,P[1]+ny*d*(-4)+dy*14)],8.4,INK); stroke(ctx,[(P[0]+nx*d*(-9)+dx*2,P[1]+ny*d*(-9)+dy*2),(P[0]+nx*d*(-4)+dx*14,P[1]+ny*d*(-4)+dy*14)],5,skin)
        return
    for f in fins: stroke(ctx,f,7.6,INK)
    ctx.arc(P[0],P[1],8.6,0,6.2832); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.arc(P[0],P[1],5.6,0,6.2832); ctx.set_source_rgb(*skin); ctx.fill()
    for f in fins: stroke(ctx,f,4.4,skin)
    if curl[1]>0.8 and curl[2]>0.8:   # fist: knuckle shading line
        stroke(ctx,[(P[0]+dx*4+nx*5,P[1]+dy*4+ny*5),(P[0]+dx*4-nx*5,P[1]+dy*4-ny*5)],1.6,(0.5,0.35,0.28))
def shoe(ctx,A,d,ang,col,fl):
    ctx.save(); ctx.translate(*A); ctx.rotate(ang*d); ctx.scale(d if d else 1,1)
    L=26*fl
    ctx.new_path(); ctx.move_to(-11,-7); ctx.line_to(4,-9); ctx.curve_to(L-4,-9,L+2,-4,L,5); ctx.line_to(-12,7); ctx.close_path()
    ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*col); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(3.2); ctx.move_to(-12,5.5); ctx.line_to(L,4.5); ctx.stroke(); ctx.restore()
def draw_char(ctx,cid,st,GY,K=1.25):
    ctx.save(); ctx.translate(st['X'],GY); ctx.scale(K,K); ctx.translate(-st['X'],-GY); _draw(ctx,cid,st,GY); ctx.restore()
def _draw(ctx,cid,st,GY):
    p=SPEC[cid]; X=st['X']; f=st['f']; af=abs(f); d=1 if f>=0 else -1; R=p['R']
    skin=rgb(p['skin']); top=rgb(p['top']); trim=rgb(p['trim']); pants=rgb(p['pants']); shc=rgb(p['shoe']); hair=rgb(p['hair'])
    legL=p['thigh']+p['shin']; hipY=GY-9-legL*0.975-st['bob']; ph=st['ph']; w=st['walk']; t=st['t']
    # ---------- legs
    feet=[]
    for side in (-1,1):
        u=(ph+(0 if side==1 else math.pi))%(2*math.pi)
        if u<math.pi: fx=p['stride']*(1-2*u/math.pi); lift=0; ta=0.0
        else:
            q=sstep((u-math.pi)/math.pi); fx=-p['stride']+2*p['stride']*q; lift=17*math.sin(math.pi*q); ta=-0.35*math.sin(math.pi*q)*(1 if q<0.6 else 0.2)
        neutral=side*(7+10*(1-af))*d*0+ (side*(9+12*(1-af)))
        hx=X+side*(5+9*(1-af))
        fxw=lerp(neutral*0+side*(4+10*(1-af)),fx*d,w); 
        if w<0.999: fxw=lerp(side*(10+16*(1-af)),fx*d,w)
        tx=hx+fxw; ty=GY-9-lift*w
        knee,ank=ik2((hx,hipY),(tx,ty),p['thigh'],p['shin'],(d,0))
        feet.append((side,(hx,hipY),knee,ank,ta*w,u))
    feet.sort(key=lambda z:-z[0]*d)   # far leg first
    for side,h,kn,an,ta,u in feet:
        limb(ctx,[h,kn,an],15,pants)
        shoe(ctx,(an[0]+d*2,an[1]+2),d,ta,shc,0.62+0.38*af)
    # ---------- torso
    lean=st['lean']; sx,sy=math.sin(lean),-math.cos(lean)
    H=(X,hipY-4); N=(H[0]+sx*p['spine'],H[1]+sy*p['spine'])
    hw=p['hw']*(1-0.4*af); hwb=(14+6*(1-af))
    pf=(N[0]+d*hw,N[1]+7); pn=(N[0]-d*hw,N[1]+7)   # far / near shoulder
    def torso():
        ctx.new_path(); 
        lo=24 if p['coat'] else 0
        pts=[(H[0]-hwb-lo*0.5,H[1]+8+lo*1.2),(pn[0]-d*0,pn[1]-2),(N[0]-d*2,N[1]-9),(pf[0],pf[1]-2),(H[0]+hwb+lo*0.5,H[1]+8+lo*1.2)]
        ctx.move_to(*pts[0]); [ctx.line_to(*q) for q in pts[1:]]; ctx.close_path()
        ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*top); ctx.fill()
        zx=(H[0]+N[0])/2+d*af*hw*0.9
        if af<0.75: stroke(ctx,[(zx+d*af*3,N[1]-6),(zx,H[1]+6+(lo*1.0))],3.0,trim)
        if cid=='samir': stroke(ctx,[(H[0]-hwb,H[1]+4),(H[0]+hwb,H[1]+4)],6,trim)       # work-vest hem
        else: stroke(ctx,[(N[0]-hw*0.8,N[1]+1),(N[0]+hw*0.8,N[1]+1)],5,trim)         # scarf line
    # ---------- arms
    def arm(S,sd):
        g=st['arms'][sd]; T=(S[0]+g['dx']*d,S[1]+g['dy']); 
        el,wr=ik2(S,T,p['arm1'],p['arm2'],(-d*0.35,1))
        return el,wr,g
    far=arm(pf,'f'); near=arm(pn,'n')
    def draw_arm(S,a):
        el,wr,g=a; limb(ctx,[S,el,wr],13,top,3.0); stroke(ctx,[(el[0]+(wr[0]-el[0])*0.78,el[1]+(wr[1]-el[1])*0.78),wr],4,skin) if False else None
        stroke(ctx,[el,wr],7,skin) if cid=='samir' and False else None
        draw_hand(ctx,wr,el,g['curl'],g['spread'],d,skin,g['trem'],t)
    draw_arm(pf,far); torso(); st['pts']={}
    # ---------- head
    hr=R; hc=(N[0]+sx*(10+hr*0.95)+st['hdx']*d,N[1]+sy*(10+hr*0.95)+st['hdy'])
    stroke(ctx,[N,(N[0]+(hc[0]-N[0])*0.6,N[1]+(hc[1]-N[1])*0.6)],8,INK)
    ctx.save(); ctx.translate(*hc); ctx.rotate(st['htilt'])
    if cid=='lina':   # ponytail with lag
        pa=st['tail']; bx=-d*hr*0.78; by=-hr*0.1
        pts=[(bx,by),(bx-d*math.cos(pa)*20,by+math.sin(pa)*16+8),(bx-d*math.cos(pa*1.4)*30,by+math.sin(pa*1.4)*30+30),(bx-d*math.cos(pa*1.8)*30,by+math.sin(pa*1.8)*40+58)]
        stroke(ctx,pts,15,INK); stroke(ctx,pts,9,hair)
    ctx.arc(0,0,hr+3,0,6.2832); ctx.set_source_rgb(*INK); ctx.fill(); ctx.arc(0,0,hr,0,6.2832); ctx.set_source_rgb(*skin); ctx.fill()
    ctx.arc(-d*hr*0.98*(1-0.2*af),hr*0.1,hr*0.15,0,6.2832); ctx.set_source_rgb(*dark(skin)) if False else ctx.set_source_rgb(*[x*0.86 for x in skin]); ctx.fill()
    ctx.save(); ctx.arc(0,0,hr+1,0,6.2832); ctx.clip()
    if cid=='samir':   # cap
        ctx.new_path(); ctx.rectangle(-hr-4,-hr-4,2*hr+8,hr*0.78+4); ctx.set_source_rgb(*rgb(p['cap'])); ctx.fill()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3.4); ctx.move_to(-hr-4,-hr*0.22); ctx.line_to(hr+4,-hr*0.22); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(-d*hr*0.1,-hr*0.12,hr*1.06,3.1416,6.2832); ctx.line_to(hr+4,-hr*0.12); ctx.line_to(-hr-4,-hr*0.12); ctx.close_path(); ctx.set_source_rgb(*hair); ctx.fill()
        ctx.arc(d*hr*0.2,-hr*0.62,hr*0.62,0,6.2832); ctx.fill()
        ctx.new_path(); ctx.move_to(-hr-4,-hr*0.1); ctx.line_to(-d*hr*0.2+d*hr*0.2,-hr*0.35); ctx.line_to(hr+4,-hr*0.1); 
    ctx.restore()
    if cid=='samir':
        vx=d*(hr*0.55+hr*0.5*af); ctx.new_path(); ctx.move_to(vx-d*hr*0.35,-hr*0.22); ctx.curve_to(vx+d*hr*0.4,-hr*0.3,vx+d*hr*0.8,-hr*0.18,vx+d*hr*0.9,-hr*0.12)
        ctx.line_to(vx+d*hr*0.8,-hr*0.02); ctx.line_to(vx-d*hr*0.35,-hr*0.05); ctx.close_path(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke_preserve(); ctx.set_source_rgb(*rgb(p['cap'])); ctx.fill()
    em=st['eye']; fx=d*af*0.40*hr; sep=0.37*hr*(1-0.42*af)
    for s in (-1,1):
        near_eye=(s*d<0) if af>0.3 else True
        cx=fx+s*sep; cy=hr*0.04; ew=hr*0.235*(1 if near_eye else 0.78)*(1-0.15*af); eh=hr*0.265*em['open']
        ctx.new_path(); ctx.save(); ctx.translate(cx,cy); ctx.scale(ew,eh); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgb(*INK); ctx.set_line_width(3.2); ctx.stroke_preserve(); ctx.set_source_rgb(1,1,1); ctx.fill()
        pr=hr*0.115*em['pupil']; gx=st['gaze'][0]*d; gy=st['gaze'][1]
        px=cx+max(-1,min(1,gx))*(ew-pr)*0.85; py=cy+max(-1,min(1,gy))*(eh-pr)*0.8+0.0
        ctx.arc(px,py,pr,0,6.2832); ctx.set_source_rgb(*INK); ctx.fill(); ctx.arc(px+pr*0.3,py-pr*0.3,pr*0.28,0,6.2832); ctx.set_source_rgb(1,1,1); ctx.fill()
        lid=min(1,max(0,em['lid']+st['blink']))
        if lid>0.03:
            ly=cy-eh+2*eh*lid; tl=em['tilt']*(0.5*eh)*(-s*d if af<0.3 else -d)*0+em['tilt']*0.45*eh*(s*(1 if af<0.3 else d)*-1)
            ctx.save(); ctx.translate(cx,cy); ctx.scale(ew,eh); ctx.arc(0,0,1.02,0,6.2832); ctx.restore(); ctx.save(); ctx.clip()
            ctx.new_path(); ctx.move_to(cx-ew-3,cy-eh-4); ctx.line_to(cx+ew+3,cy-eh-4); ctx.line_to(cx+ew+3,ly+tl*s*0+tl); ctx.line_to(cx-ew-3,ly-tl); ctx.close_path(); ctx.set_source_rgb(*skin); ctx.fill()
            stroke(ctx,[(cx-ew-3,ly-tl),(cx+ew+3,ly+tl)],3.4,INK); ctx.restore()
        by=cy-eh-hr*0.1-em['brow']*hr*0.1-st['emph']*hr*0.06; tl2=em['tilt']*hr*0.1
        stroke(ctx,[(cx-ew*1.05,by-s*tl2*-1*1),(cx+ew*1.05,by+s*tl2*-1*1)] if af<0.3 else [(cx-ew*1.05,by+tl2*d*(-1 if s*d<0 else 1)*0-s*tl2*d*0+tl2*(-s)*d*-1),(cx+ew*1.05,by-tl2*(-s)*d*-1)],4.6,hair if cid=='samir' else INK)
    mo=st['mouth']; wd=st['mwide']; sm=st['smile']; mx=fx*1.05; my=hr*0.52; mw=hr*(0.2+0.1*max(0,wd))*(1-0.3*af)
    if mo<0.12: stroke(ctx,[(mx-mw,my-sm*hr*0.06),(mx,my+sm*hr*0.07),(mx+mw,my-sm*hr*0.06)],3.4,INK)
    else:
        h=hr*(0.06+0.2*mo); ctx.new_path(); ctx.move_to(mx-mw,my); ctx.curve_to(mx-mw*0.6,my+h*1.5,mx+mw*0.6,my+h*1.5,mx+mw,my); ctx.close_path()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke_preserve(); ctx.set_source_rgb(0.45,0.12,0.14); ctx.fill()
    if p['beard']:
        ctx.new_path(); ctx.arc(fx*0.9,hr*0.2,hr*0.86,0.5,2.64); ctx.arc_negative(fx*0.9,hr*0.02,hr*0.64,2.4,0.7); ctx.close_path(); ctx.set_source_rgba(*hair,0.5); ctx.fill()
    ctx.restore()
    draw_arm(pn,near)
    # world points for camera (pre-K)
    st['pts']={'head':hc,'hand_n':near[1],'hand_f':far[1],'chest':N}
def dark(c): return tuple(x*0.86 for x in c)
