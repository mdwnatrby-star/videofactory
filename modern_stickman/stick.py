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
REG={k:v for k,v in SPEC.items() if isinstance(v,dict)}   # library: samir, lina + registered/generated characters
ENUMS={'hair_style':('none','buzz','short','bun','ponytail','long','curly','bald'),'headwear':('none','cap','beanie','hat','hijab','turban'),
 'beard':('none','stubble','full','goatee','mustache'),'garment':('jacket','shirt','coat','robe','dress'),'eyes':('round','big','small','sleepy','sharp'),
 'accessories':('glasses','scarf','tie','bag','backpack')}
COLORS=('skin','hair','top','trim','pants','shoe','hat')
RANGES={'height':(0.6,1.25),'width':(0.7,1.45),'head':(0.8,1.3)}
def validate_spec(sp):
    """returns a list of problems (empty = ok)"""
    P=[]
    if not isinstance(sp,dict): return ['spec must be an object']
    for c in COLORS:
        v=sp.get(c)
        if v is not None and not (isinstance(v,str) and len(v)==7 and v[0]=='#' and all(ch in '0123456789abcdefABCDEF' for ch in v[1:])): P.append(f"{c}: '{v}' is not a #RRGGBB colour")
    for k in ('skin','top','pants','shoe'):
        if k not in sp: P.append(f'{k} is required')
    for k,opts in ENUMS.items():
        v=sp.get(k)
        if k=='accessories':
            for a in (v or []):
                if a not in opts: P.append(f"accessories: '{a}' not in {list(opts)}")
        elif v is not None and v not in opts and not (k=='beard' and isinstance(v,bool)): P.append(f"{k}: '{v}' not in {list(opts)}")
    for k,(lo,hi) in RANGES.items():
        v=sp.get(k)
        if v is not None and not (isinstance(v,(int,float)) and lo<=v<=hi): P.append(f'{k}: {v} outside {lo}-{hi}')
    return P
def register(cid,spec):
    p=validate_spec(spec)
    if p: raise ValueError(f"character '{cid}': "+'; '.join(p))
    REG[cid]=spec; return cid
def load_library(path):
    import os
    if os.path.exists(path):
        for cid,sp in json.load(open(path,encoding='utf-8')).items():
            if not cid.startswith('_'): register(cid,sp)
def resolve(sp):
    p=dict(sp); h=sp.get('height',1.0); wd=sp.get('width',1.0); hs=sp.get('head',1.0)
    base=dict(R=39,thigh=75,shin=75,spine=99,hw=23,arm1=57,arm2=53,stride=45)
    for k,v in base.items(): p.setdefault(k,v)
    for k in ('thigh','shin','spine','arm1','arm2','stride'): p[k]*=h
    p['hw']*=wd; p['R']*=hs; p['wd']=wd
    p.setdefault('hair','#16161d'); p.setdefault('trim','#F3E6D0')
    p['hair_style']=sp.get('hair_style','ponytail' if sp.get('coat') else 'none')
    p['headwear']=sp.get('headwear','cap' if sp.get('cap') else 'none'); p['hat']=sp.get('hat') or sp.get('cap') or '#8a6d3b'
    b=sp.get('beard',False); p['beard']={True:'full',False:'none'}.get(b,b)
    p['garment']=sp.get('garment','coat' if sp.get('coat') else 'jacket'); p['eyes']=sp.get('eyes','round'); p['accessories']=list(sp.get('accessories') or [])
    return p
def seeded(seed,role='',female=None):
    """a varied valid character from a number (no art, no AI): same seed, same character"""
    import random; r=random.Random(seed); pick=r.choice
    pal=['#2E4A7D','#C23B4A','#2F8F83','#7A5BB5','#D98E04','#4F6D7A','#8A3B3B','#3C6E47','#E8E1D3','#333845']
    f=r.random()<0.5 if female is None else female
    sp=dict(role=role or 'passer-by',skin=pick(['#F1C9A5','#D9A074','#B87A52','#8A5A3B','#5E3B26']),hair=pick(['#16161d','#1d120e','#3b2417','#6b6b6b','#d8d2c4']),
      top=pick(pal),trim=pick(['#F28C28','#F3E6D0','#FFD166','#9AD1D4']),pants=pick(['#25252e','#5C6370','#4B4F6B','#6b5a3e']),shoe=pick(['#6B3B24','#F3F3F3','#222222','#9b2d2d']),
      height=round(r.uniform(0.85,1.12),2),width=round(r.uniform(0.85,1.25),2),head=round(r.uniform(0.92,1.1),2),
      hair_style=pick(['short','bun','ponytail','long','curly','buzz','bald'] if f else ['short','buzz','curly','bald','short']),
      headwear=pick(['none','none','cap','beanie','hat','hijab'] if f else ['none','none','cap','beanie','hat','turban']),
      beard='none' if f else pick(['none','stubble','full','goatee','mustache']),garment=pick(['shirt','jacket','coat','dress'] if f else ['shirt','jacket','coat','robe']),
      eyes=pick(['round','round','big','small','sleepy','sharp']),accessories=r.sample(['glasses','scarf','tie','bag','backpack'],r.randint(0,2)))
    if sp['garment']=='dress': sp['pants']=sp['skin']
    if sp['headwear']=='hijab': sp['hair_style']='none'
    return sp
def spec_hash(): return hashlib.sha256(json.dumps(SPEC,sort_keys=True).encode()).hexdigest()[:16]
def char_hash(cid,spec=None): return hashlib.sha256(json.dumps([SPEC['style'],SPEC['version'],SPEC['ink'],SPEC['line'],spec if spec is not None else REG[cid]],sort_keys=True).encode()).hexdigest()[:16]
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
def rrect2(ctx,x,y,w,h,r):
    ctx.new_path(); ctx.arc(x+w-r,y+r,r,-1.5708,0); ctx.arc(x+w-r,y+h-r,r,0,1.5708); ctx.arc(x+r,y+h-r,r,1.5708,3.1416); ctx.arc(x+r,y+r,r,3.1416,4.7124); ctx.close_path()
def draw_char(ctx,cid,st,GY,K=1.25):
    st.setdefault('t',0)
    ctx.save(); ctx.translate(st['X'],GY); ctx.scale(K,K); ctx.translate(-st['X'],-GY); _draw(ctx,cid,st,GY); ctx.restore()
def _draw(ctx,cid,st,GY):
    p=resolve(REG[cid]); X=st['X']; f=st['f']; af=abs(f); d=1 if f>=0 else -1; R=p['R']
    skin=rgb(p['skin']); top=rgb(p['top']); trim=rgb(p['trim']); pants=rgb(p['pants']); shc=rgb(p['shoe']); hair=rgb(p['hair'])
    legL=p['thigh']+p['shin']; wdf=p['wd']; hipY=GY-9-legL*0.975-st['bob']; ph=st['ph']; w=st['walk']; t=st['t']
    # ---------- legs
    feet=[]
    for side in (-1,1):
        u=(ph+(0 if side==1 else math.pi))%(2*math.pi)
        if u<math.pi: fx=p['stride']*(1-2*u/math.pi); lift=0; ta=0.0
        else:
            q=sstep((u-math.pi)/math.pi); fx=-p['stride']+2*p['stride']*q; lift=17*math.sin(math.pi*q); ta=-0.35*math.sin(math.pi*q)*(1 if q<0.6 else 0.2)
        neutral=side*(7+10*(1-af))*d*0+ (side*(9+12*(1-af)))
        hx=X+side*(5+9*(1-af))*wdf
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
    hw=p['hw']*(1-0.4*af); hwb=(14+6*(1-af))*wdf
    pf=(N[0]+d*hw,N[1]+7); pn=(N[0]-d*hw,N[1]+7)   # far / near shoulder
    def torso():
        g=p['garment']; ctx.new_path()
        lo=24 if g=='coat' else 0
        if 'backpack' in p['accessories']:
            bp=(N[0]*0.5+H[0]*0.5-d*(hwb+8),(N[1]+H[1])/2); ctx.new_path(); rrect2(ctx,bp[0]-11,bp[1]-24,22,50,8); ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.stroke_preserve(); ctx.set_source_rgb(*rgb(p['trim'])); ctx.fill(); ctx.new_path()
        if g in ('robe','dress'):
            hemY=GY-24 if g=='robe' else hipY+legL*0.55; sw_=math.sin(ph)*4*w; fl=hwb+8+ (10 if g=='robe' else 14)
            ctx.new_path(); ctx.move_to(H[0]-hwb,H[1]+4); ctx.line_to(H[0]+hwb,H[1]+4); ctx.line_to(H[0]+fl+sw_,hemY); ctx.curve_to(H[0]+fl*0.4+sw_,hemY+7,H[0]-fl*0.4+sw_,hemY+7,H[0]-fl+sw_,hemY); ctx.close_path()
            ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*top); ctx.fill()
            stroke(ctx,[(H[0]-fl+sw_+3,hemY-6),(H[0]+fl+sw_-3,hemY-6)],5,trim); ctx.new_path()
        pts=[(H[0]-hwb-lo*0.5,H[1]+8+lo*1.2),(pn[0]-d*0,pn[1]-2),(N[0]-d*2,N[1]-9),(pf[0],pf[1]-2),(H[0]+hwb+lo*0.5,H[1]+8+lo*1.2)]
        ctx.move_to(*pts[0]); [ctx.line_to(*q) for q in pts[1:]]; ctx.close_path()
        ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*top); ctx.fill()
        zx=(H[0]+N[0])/2+d*af*hw*0.9
        if af<0.75: stroke(ctx,[(zx+d*af*3,N[1]-6),(zx,H[1]+6+(lo*1.0))],3.0,trim)
        if g=='jacket': stroke(ctx,[(H[0]-hwb,H[1]+4),(H[0]+hwb,H[1]+4)],6,trim)       # hem trim
        elif g in ('coat','robe','dress'): stroke(ctx,[(N[0]-hw*0.8,N[1]+1),(N[0]+hw*0.8,N[1]+1)],5,trim)         # collar line
        else: stroke(ctx,[(N[0]-hw*0.5,N[1]-4),(zx,N[1]+10),(N[0]+hw*0.5,N[1]-4)],3.2,trim)                    # shirt collar
        if 'scarf' in p['accessories']: stroke(ctx,[(pn[0],pn[1]-1),(N[0],N[1]+5),(pf[0],pf[1]-1)],9,INK); stroke(ctx,[(pn[0],pn[1]-1),(N[0],N[1]+5),(pf[0],pf[1]-1)],5,trim)
        if 'tie' in p['accessories']: ctx.new_path(); ctx.move_to(zx-4,N[1]-2); ctx.line_to(zx+4,N[1]-2); ctx.line_to(zx+3,H[1]-26); ctx.line_to(zx,H[1]-32); ctx.line_to(zx-3,H[1]-26); ctx.close_path(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke_preserve(); ctx.set_source_rgb(*rgb(p['trim'])); ctx.fill()
        if 'bag' in p['accessories']:
            stroke(ctx,[(pn[0],pn[1]),(H[0]+d*hwb*0.5,H[1]+6)],5,INK); ctx.new_path(); rrect2(ctx,H[0]+d*hwb*0.5-13,H[1]+2,26,22,5); ctx.set_source_rgb(*INK); ctx.set_line_width(6.4); ctx.stroke_preserve(); ctx.set_source_rgb(*rgb(p['trim'])); ctx.fill(); ctx.new_path()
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
    if p['hair_style']=='long' and p['headwear']!='hijab':
        for sd in (-1,1):
            q=[(sd*hr*0.8,-hr*0.2),(sd*hr*0.95,hr*0.6),(sd*hr*0.8+st['tail']*sd*2,hr*1.7)]; stroke(ctx,q,17,INK); stroke(ctx,q,11,hair)
    if p['hair_style']=='ponytail' and p['headwear']!='hijab':   # ponytail with lag
        pa=st['tail']; bx=-d*hr*0.78; by=-hr*0.1
        pts=[(bx,by),(bx-d*math.cos(pa)*20,by+math.sin(pa)*16+8),(bx-d*math.cos(pa*1.4)*30,by+math.sin(pa*1.4)*30+30),(bx-d*math.cos(pa*1.8)*30,by+math.sin(pa*1.8)*40+58)]
        stroke(ctx,pts,15,INK); stroke(ctx,pts,9,hair)
    ctx.arc(0,0,hr+3,0,6.2832); ctx.set_source_rgb(*INK); ctx.fill(); ctx.arc(0,0,hr,0,6.2832); ctx.set_source_rgb(*skin); ctx.fill()
    ctx.arc(-d*hr*0.98*(1-0.2*af),hr*0.1,hr*0.15,0,6.2832); ctx.set_source_rgb(*dark(skin)) if False else ctx.set_source_rgb(*[x*0.86 for x in skin]); ctx.fill()
    hs=p['hair_style']; hwr=p['headwear']; hatc=rgb(p['hat'])
    if hwr=='hijab':
        ctx.arc(0,0,hr+7,0,6.2832); ctx.set_source_rgb(*INK); ctx.fill(); ctx.arc(0,0,hr+4,0,6.2832); ctx.set_source_rgb(*hatc); ctx.fill()
        ctx.save(); ctx.translate(d*af*hr*0.18,hr*0.06); ctx.scale(hr*0.8,hr*0.9); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgb(*INK); ctx.set_line_width(3.4); ctx.stroke_preserve(); ctx.set_source_rgb(*skin); ctx.fill()
        ctx.new_path(); ctx.move_to(-hr-4,hr*0.4); ctx.line_to(hr+4,hr*0.4); ctx.line_to(hr*0.9,hr*1.25); ctx.line_to(-hr*0.9,hr*1.25); ctx.close_path(); ctx.new_path()
        dr=[(-hr*0.95,hr*0.45),(-hr*0.7,hr*1.3),(hr*0.7,hr*1.3),(hr*0.95,hr*0.45)]; ctx.new_path(); ctx.move_to(*dr[0]); ctx.curve_to(dr[0][0],dr[1][1],dr[3][0],dr[2][1],dr[3][0],dr[3][1]); ctx.line_to(hr*0.8,hr*0.25); ctx.line_to(-hr*0.8,hr*0.25); ctx.close_path(); ctx.set_source_rgb(*hatc); ctx.fill()
    else:
        ctx.save(); ctx.arc(0,0,hr+1,0,6.2832); ctx.clip()
        if hs not in ('none','bald'):
            ctx.new_path(); ctx.arc(-d*hr*0.1,-hr*0.12,hr*1.06,3.1416,6.2832); ctx.line_to(hr+4,-hr*0.12); ctx.line_to(-hr-4,-hr*0.12); ctx.close_path(); ctx.set_source_rgb(*hair); ctx.fill()
            if hs in ('ponytail','bun'): ctx.arc(d*hr*0.2,-hr*0.62,hr*0.62,0,6.2832); ctx.fill()
            if hs=='curly':
                for k in range(7): ctx.new_path(); ctx.arc(-hr*0.9+k*hr*0.3,-hr*(0.78-0.18*abs(k-3)/3*-1)+hr*0.0,hr*0.34,0,6.2832); ctx.fill()
            if hs=='buzz': ctx.new_path(); ctx.arc(0,0,hr+1,0,6.2832); ctx.set_source_rgba(*hair,0.35); ctx.fill()
        if hwr=='cap':
            ctx.new_path(); ctx.rectangle(-hr-4,-hr-4,2*hr+8,hr*0.78+4); ctx.set_source_rgb(*hatc); ctx.fill()
            ctx.set_source_rgb(*INK); ctx.set_line_width(3.4); ctx.move_to(-hr-4,-hr*0.22); ctx.line_to(hr+4,-hr*0.22); ctx.stroke()
        elif hwr=='beanie':
            ctx.new_path(); ctx.rectangle(-hr-4,-hr-4,2*hr+8,hr*0.82+4); ctx.set_source_rgb(*hatc); ctx.fill()
            ctx.new_path(); ctx.rectangle(-hr-4,-hr*0.34,2*hr+8,hr*0.2); ctx.set_source_rgb(*[x*0.8 for x in hatc]); ctx.fill(); stroke(ctx,[(-hr-4,-hr*0.34),(hr+4,-hr*0.34)],3,INK); stroke(ctx,[(-hr-4,-hr*0.14),(hr+4,-hr*0.14)],3,INK)
        elif hwr=='hat':
            ctx.new_path(); ctx.rectangle(-hr*0.8,-hr-4,hr*1.6,hr*0.8); ctx.set_source_rgb(*hatc); ctx.fill(); stroke(ctx,[(-hr*0.8,-hr*0.45),(hr*0.8,-hr*0.45)],4,[x*0.6 for x in hatc])
        elif hwr=='turban':
            ctx.new_path(); ctx.rectangle(-hr-4,-hr-4,2*hr+8,hr*0.85+4); ctx.set_source_rgb(*hatc); ctx.fill()
            for k in range(4): stroke(ctx,[(-hr-4,-hr*0.7+k*hr*0.2),(hr+4,-hr*0.95+k*hr*0.22)],3,[x*0.72 for x in hatc])
            stroke(ctx,[(-hr-4,-hr*0.12),(hr+4,-hr*0.12)],3.4,INK)
        ctx.restore()
        if hwr=='cap':
            vx=d*(hr*0.55+hr*0.5*af); ctx.new_path(); ctx.move_to(vx-d*hr*0.35,-hr*0.22); ctx.curve_to(vx+d*hr*0.4,-hr*0.3,vx+d*hr*0.8,-hr*0.18,vx+d*hr*0.9,-hr*0.12)
            ctx.line_to(vx+d*hr*0.8,-hr*0.02); ctx.line_to(vx-d*hr*0.35,-hr*0.05); ctx.close_path(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke_preserve(); ctx.set_source_rgb(*hatc); ctx.fill()
        if hwr=='hat':
            ctx.new_path(); ctx.save(); ctx.translate(d*af*hr*0.1,-hr*0.42); ctx.scale(hr*1.45,hr*0.2); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgb(*INK); ctx.set_line_width(3.4); ctx.stroke_preserve(); ctx.set_source_rgb(*hatc); ctx.fill()
    em=dict(st['eye']); es=p['eyes']; ewm={'big':1.22,'small':0.8}.get(es,1.0); em['lid']=min(0.9,em['lid']+(0.25 if es=='sleepy' else 0.08 if es=='sharp' else 0)); em['tilt']+=0.35 if es=='sharp' else 0
    fx=d*af*0.40*hr; sep=0.37*hr*(1-0.42*af)
    for s in (-1,1):
        near_eye=(s*d<0) if af>0.3 else True
        cx=fx+s*sep; cy=hr*0.04; ew=hr*0.235*ewm*(1 if near_eye else 0.78)*(1-0.15*af); eh=hr*0.265*ewm*em['open']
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
        stroke(ctx,[(cx-ew*1.05,by-s*tl2*-1*1),(cx+ew*1.05,by+s*tl2*-1*1)] if af<0.3 else [(cx-ew*1.05,by+tl2*d*(-1 if s*d<0 else 1)*0-s*tl2*d*0+tl2*(-s)*d*-1),(cx+ew*1.05,by-tl2*(-s)*d*-1)],4.6,hair if p['headwear']=='cap' else INK)
    mo=st['mouth']; wd=st['mwide']; sm=st['smile']; mx=fx*1.05; my=hr*0.52; mw=hr*(0.2+0.1*max(0,wd))*(1-0.3*af)
    if mo<0.12: stroke(ctx,[(mx-mw,my-sm*hr*0.06),(mx,my+sm*hr*0.07),(mx+mw,my-sm*hr*0.06)],3.4,INK)
    else:
        h=hr*(0.06+0.2*mo); ctx.new_path(); ctx.move_to(mx-mw,my); ctx.curve_to(mx-mw*0.6,my+h*1.5,mx+mw*0.6,my+h*1.5,mx+mw,my); ctx.close_path()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke_preserve(); ctx.set_source_rgb(0.45,0.12,0.14); ctx.fill()
    bd=p['beard']
    if bd in ('full','stubble'):
        ctx.new_path(); ctx.arc(fx*0.9,hr*0.2,hr*0.86,0.5,2.64); ctx.arc_negative(fx*0.9,hr*0.02,hr*0.64,2.4,0.7); ctx.close_path(); ctx.set_source_rgba(*hair,0.5 if bd=='full' else 0.22); ctx.fill()
    elif bd=='goatee':
        ctx.new_path(); ctx.save(); ctx.translate(fx*1.0,hr*0.78); ctx.scale(hr*0.2,hr*0.17); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgba(*hair,0.85); ctx.fill()
    elif bd=='mustache':
        stroke(ctx,[(mx-mw*1.1,my-hr*0.12),(mx,my-hr*0.2),(mx+mw*1.1,my-hr*0.12)],4.6,hair)
    if 'glasses' in p['accessories']:
        for s_ in (-1,1):
            gx_=fx+s_*sep; ctx.new_path(); ctx.save(); ctx.translate(gx_,hr*0.04); ctx.scale(hr*0.3,hr*0.29); ctx.arc(0,0,1,0,6.2832); ctx.restore(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke()
        stroke(ctx,[(fx-sep+hr*0.3,hr*0.04),(fx+sep-hr*0.3,hr*0.04)],3,INK)
    ctx.restore()
    draw_arm(pn,near)
    # world points for camera (pre-K)
    st['pts']={'head':hc,'hand_n':near[1],'hand_f':far[1],'chest':N}
def dark(c): return tuple(x*0.86 for x in c)
import os as _os
load_library(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'..','stories','cast','modern_stickman_cast.json'))
