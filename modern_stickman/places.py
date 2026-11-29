"""Parametric places for the Modern Stickman look: flat colours, bold ink outlines, drawn by code (pycairo). A place is a short dict
(preset name + overrides, or fully composed from blocks). Same spec + seed = same picture. No art files, no AI."""
import math, random, json, hashlib
import cairo
INK=(0.086,0.086,0.114)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def lite(c,t=0.25): return mix(c,(1,1,1),t)
def dk(c,t=0.25): return mix(c,(0,0,0),t)
TIMES={ # sky top, sky bottom, ambient tint rgb, ambient alpha, lamps on, sun/moon (x,y,kind)
 'day':('#6FB7E8','#CDEBFA','#FFFFFF',0.0,False,(0.82,0.16,'sun')),
 'dawn':('#6B6FA8','#F6B98A','#FFB38A',0.14,False,(0.15,0.42,'sun')),
 'dusk':('#3E3A73','#F08A5D','#FF8A5C',0.18,True,(0.8,0.5,'sun')),
 'night':('#10132B','#2A2D55','#1B2A6B',0.38,True,(0.78,0.16,'moon'))}
WEATHER=('clear','cloudy','rain','snow','fog')
FLOORS=('wood','tile','carpet','stone','asphalt','grass','sand','roof')
FURN=('sofa','table','chair','counter','desk','shelf','lamp','plant','bed','stall','bench','crates','fridge')
BACKS=('wall','buildings','trees','stalls','skyline','dunes')
PROPS=('lamppost','car','cactus','rocks','antenna','tank','rail','awning','bush','clock','picture')
PRESETS={
 'room':dict(indoor=True,wall='#D8C3A0',floor='wood',windows=1,door=True,rug=True,furniture=['shelf','sofa','lamp','plant','table'],props=['picture','clock']),
 'cafe':dict(indoor=True,wall='#B98A5E',floor='tile',windows=2,furniture=['counter','table','chair','table','lamp'],props=['clock','picture']),
 'office':dict(indoor=True,wall='#CFD8DC',floor='carpet',windows=3,furniture=['desk','chair','shelf','plant','desk'],props=['clock']),
 'market':dict(indoor=False,back='stalls',floor='stone',furniture=['stall','crates','stall'],props=['awning','lamppost']),
 'street':dict(indoor=False,back='buildings',floor='asphalt',furniture=[],props=['lamppost','car','lamppost']),
 'park':dict(indoor=False,back='trees',floor='grass',furniture=['bench'],props=['lamppost','bush']),
 'rooftop':dict(indoor=False,back='skyline',floor='roof',furniture=[],props=['rail','tank','antenna']),
 'desert':dict(indoor=False,back='dunes',floor='sand',furniture=[],props=['cactus','rocks'])}
def spec(place='street',**kw):
    """place: a preset name, or 'custom'. Any key overrides (time, weather, wall, floor, back, windows, furniture, props, seed, indoor...)"""
    s=dict(PRESETS.get(place,{})) if place!='custom' else {}
    s.update(place=place,time='day',weather='clear',seed=1); s.update(kw); return s
def validate(s):
    P=[]
    if s.get('time','day') not in TIMES: P.append(f"time '{s.get('time')}' not in {list(TIMES)}")
    if s.get('weather','clear') not in WEATHER: P.append(f"weather not in {list(WEATHER)}")
    if s.get('floor') and s['floor'] not in FLOORS: P.append(f"floor not in {list(FLOORS)}")
    if s.get('back') and s['back'] not in BACKS: P.append(f"back not in {list(BACKS)}")
    for f in s.get('furniture',[]):
        if f not in FURN: P.append(f"furniture '{f}' not in {list(FURN)}")
    for f in s.get('props',[]):
        if f not in PROPS: P.append(f"prop '{f}' not in {list(PROPS)}")
    for k in ('wall','sky_top','sky_bottom','accent'):
        v=s.get(k)
        if v and not (isinstance(v,str) and len(v)==7 and v[0]=='#'): P.append(f'{k} must be #RRGGBB')
    if not s.get('place') or (s['place']!='custom' and s['place'] not in PRESETS): P.append(f"place must be 'custom' or one of {list(PRESETS)}")
    return P
def key(s): return hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest()[:12]
# ---------------- drawing primitives
def box(c,x,y,w,h,col,r=0,ol=4):
    c.new_path()
    if r: c.arc(x+w-r,y+r,r,-1.5708,0); c.arc(x+w-r,y+h-r,r,0,1.5708); c.arc(x+r,y+h-r,r,1.5708,3.1416); c.arc(x+r,y+r,r,3.1416,4.7124); c.close_path()
    else: c.rectangle(x,y,w,h)
    c.set_source_rgb(*col); 
    if ol: c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(ol); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()
def circ(c,x,y,r,col,ol=4,sx=1):
    c.new_path(); c.save(); c.translate(x,y); c.scale(sx,1); c.arc(0,0,r,0,6.2832); c.restore(); c.set_source_rgb(*col)
    if ol: c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(ol); c.stroke()
    else: c.fill()
def poly(c,pts,col,ol=4):
    c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.set_source_rgb(*col)
    if ol: c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(ol); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()
def glow(c,x,y,r,col,a=0.5):
    g=cairo.RadialGradient(x,y,2,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.arc(x,y,r,0,6.2832); c.fill()
# ---------------- furniture and props: (x center, base y, scale)
def f_table(c,x,y,s,col,lit):
    box(c,x-60*s,y-70*s,120*s,12*s,col,3,3.5); box(c,x-50*s,y-58*s,10*s,58*s,dk(col),0,3.5); box(c,x+40*s,y-58*s,10*s,58*s,dk(col),0,3.5)
    circ(c,x-22*s,y-80*s,9*s,(1,1,1),3); box(c,x+8*s,y-86*s,16*s,16*s,lite(col,.5),3,3)
def f_chair(c,x,y,s,col,lit):
    box(c,x-18*s,y-46*s,36*s,8*s,col,3,3.5); box(c,x-18*s,y-92*s,8*s,48*s,col,3,3.5); box(c,x-16*s,y-38*s,6*s,38*s,dk(col),0,3); box(c,x+10*s,y-38*s,6*s,38*s,dk(col),0,3)
def f_sofa(c,x,y,s,col,lit):
    box(c,x-85*s,y-80*s,170*s,52*s,col,16*s,4); box(c,x-95*s,y-62*s,30*s,50*s,dk(col,.12),12*s,4); box(c,x+65*s,y-62*s,30*s,50*s,dk(col,.12),12*s,4); box(c,x-70*s,y-40*s,140*s,28*s,lite(col,.12),10*s,4)
def f_counter(c,x,y,s,col,lit):
    box(c,x-120*s,y-90*s,240*s,90*s,col,4,4); box(c,x-126*s,y-100*s,252*s,14*s,lite(col,.3),4,4)
    circ(c,x-60*s,y-116*s,13*s,(0.95,0.95,0.95),3.5); box(c,x-12*s,y-132*s,36*s,32*s,(0.7,0.72,0.78),5,3.5); box(c,x+60*s,y-114*s,24*s,14*s,lite(col,.6),3,3)
def f_desk(c,x,y,s,col,lit):
    box(c,x-75*s,y-72*s,150*s,10*s,col,3,3.5); box(c,x-68*s,y-62*s,12*s,62*s,dk(col),0,3.5); box(c,x+56*s,y-62*s,12*s,62*s,dk(col),0,3.5)
    box(c,x-24*s,y-110*s,48*s,34*s,(0.25,0.28,0.35),4,3.5); box(c,x-20*s,y-106*s,40*s,24*s,(0.55,0.8,0.95) if not lit else (0.9,0.85,0.6),2,0); box(c,x-30*s,y-76*s,60*s,5*s,(0.3,0.3,0.35),2,3)
def f_shelf(c,x,y,s,col,lit):
    box(c,x-45*s,y-170*s,90*s,170*s,col,3,4)
    for k in range(4):
        yy=y-160*s+k*40*s; box(c,x-45*s,yy+34*s,90*s,6*s,dk(col),0,3)
        for j,bc in enumerate(('#C23B4A','#2E4A7D','#F28C28','#2F8F83','#7A5BB5')): 
            if (j+k)%3!=2: box(c,x-38*s+j*15*s,yy+4*s,12*s,30*s,rgb(bc),1,2.5)
def f_lamp(c,x,y,s,col,lit):
    box(c,x-3*s,y-130*s,6*s,130*s,(0.3,0.3,0.35),0,3); box(c,x-20*s,y-4*s,40*s,6*s,(0.3,0.3,0.35),2,3)
    poly(c,[(x-24*s,y-122*s),(x+24*s,y-122*s),(x+14*s,y-160*s),(x-14*s,y-160*s)],(1,0.9,0.6) if lit else (0.9,0.85,0.75),3.5)
    if lit: glow(c,x,y-136*s,150*s,(1,0.85,0.5),0.45)
def f_plant(c,x,y,s,col,lit):
    for a,l in ((-0.5,60),(-0.15,80),(0.2,76),(0.55,56)): 
        c.new_path(); c.move_to(x,y-34*s); c.line_to(x+math.sin(a)*l*s,y-34*s-math.cos(a)*l*s); c.set_source_rgb(*INK); c.set_line_width(14*s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.new_path(); c.move_to(x,y-34*s); c.line_to(x+math.sin(a)*l*s,y-34*s-math.cos(a)*l*s); c.set_source_rgb(0.25,0.62,0.35); c.set_line_width(8*s); c.stroke()
    poly(c,[(x-22*s,y-36*s),(x+22*s,y-36*s),(x+16*s,y),(x-16*s,y)],rgb('#B5653A'),3.5)
def f_bed(c,x,y,s,col,lit):
    box(c,x-100*s,y-60*s,200*s,40*s,col,8,4); box(c,x-100*s,y-100*s,16*s,100*s,dk(col),4,4); box(c,x-84*s,y-76*s,50*s,20*s,(1,1,1),8*s,3.5)
def f_stall(c,x,y,s,col,lit):
    box(c,x-80*s,y-64*s,160*s,64*s,col,3,4)
    for k in range(6): poly(c,[(x-90*s+k*30*s,y-170*s),(x-60*s+k*30*s,y-170*s),(x-60*s+k*30*s,y-130*s),(x-90*s+k*30*s,y-130*s)],(0.85,0.2,0.25) if k%2 else (1,1,1),3.5)
    box(c,x-84*s,y-132*s,6*s,70*s,(0.4,0.3,0.25),0,3)
    for k,cc in enumerate(('#E8452C','#F2B134','#6BBF59','#E8452C')): circ(c,x-52*s+k*30*s,y-76*s,11*s,rgb(cc),3)
def f_bench(c,x,y,s,col,lit):
    box(c,x-70*s,y-52*s,140*s,10*s,col,3,3.5); box(c,x-70*s,y-86*s,140*s,24*s,col,3,3.5); box(c,x-60*s,y-42*s,8*s,42*s,dk(col),0,3); box(c,x+52*s,y-42*s,8*s,42*s,dk(col),0,3)
def f_crates(c,x,y,s,col,lit):
    box(c,x-34*s,y-48*s,48*s,48*s,col,2,4); box(c,x+14*s,y-38*s,40*s,38*s,lite(col,.15),2,4); box(c,x-20*s,y-92*s,40*s,44*s,dk(col,.1),2,4)
def f_fridge(c,x,y,s,col,lit):
    box(c,x-34*s,y-150*s,68*s,150*s,(0.88,0.9,0.92),8,4); stroke_line(c,x-34*s,y-96*s,x+34*s,y-96*s); box(c,x+20*s,y-130*s,5*s,22*s,(0.5,0.5,0.55),2,2)
def stroke_line(c,x1,y1,x2,y2,w=3.5):
    c.new_path(); c.move_to(x1,y1); c.line_to(x2,y2); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()
FURN_F={'table':f_table,'chair':f_chair,'sofa':f_sofa,'counter':f_counter,'desk':f_desk,'shelf':f_shelf,'lamp':f_lamp,'plant':f_plant,'bed':f_bed,'stall':f_stall,'bench':f_bench,'crates':f_crates,'fridge':f_fridge}
FCOL={'table':'#C79A62','chair':'#A9743F','sofa':'#8A5BA6','counter':'#8A5A3B','desk':'#B88B58','shelf':'#8A6A44','bed':'#5B7DB8','stall':'#B8854E','bench':'#9A6B3F','crates':'#B8854E','fridge':'#FFFFFF','lamp':'#FFFFFF','plant':'#FFFFFF'}
def render_base(s,W=1280,H=720,GY=630):
    r=random.Random(s.get('seed',1)); T=TIMES[s.get('time','day')]; lit=T[4]; ind=s.get('indoor',False)
    sur=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(sur); fl=s.get('floor','wood'); fy=GY-52
    top=rgb(s.get('sky_top',T[0])); bot=rgb(s.get('sky_bottom',T[1]))
    def sky(x0,y0,w,h):
        c.save(); c.rectangle(x0,y0,w,h); c.clip(); g=cairo.LinearGradient(0,y0,0,y0+h); g.add_color_stop_rgb(0,*top); g.add_color_stop_rgb(1,*bot); c.set_source(g); c.paint()
        sx,sy,kind=T[5]; X=x0+sx*w; Y=y0+sy*h
        if kind=='sun': glow(c,X,Y,h*0.35,(1,0.95,0.7),0.6); circ(c,X,Y,34 if w>600 else 16,(1,0.93,0.6),0)
        else:
            circ(c,X,Y,30 if w>600 else 14,(0.95,0.95,0.85),0); circ(c,X+10,Y-6,26 if w>600 else 12,mix(top,bot,.2),0)
            for k in range(40 if w>600 else 8): c.arc(x0+r.random()*w,y0+r.random()*h*0.6,1.6,0,6.2832); c.set_source_rgba(1,1,0.9,0.8); c.fill()
        if s.get('weather') in ('cloudy','rain','snow'):
            for k in range(5 if w>600 else 2):
                cx_=x0+(k*0.23+r.random()*0.1)*w; cy_=y0+h*(0.1+0.2*r.random()); cc=lite(bot,.5) if lit==False else mix(bot,(0,0,0),.2)
                for dx,dr in ((-34,26),(0,36),(36,28)): c.arc(cx_+dx*(w/1280+0.2),cy_,dr*(w/1280+0.3),0,6.2832); c.set_source_rgb(*cc); c.fill()
        c.restore()
    if ind:
        wall=rgb(s.get('wall','#D8C3A0')); c.set_source_rgb(*wall); c.paint()
        c.set_source_rgb(*dk(wall,.12)); c.rectangle(0,fy-70,W,70); c.fill(); stroke_line(c,0,fy-70,W,fy-70,3)
        n=s.get('windows',1); span=W-240
        for k in range(n):
            x=120+span*(k+0.5)/n-70; y=fy-370; box(c,x-8,y-8,156,236,(0.35,0.28,0.22),3,4); 
            sur2=c; c.save(); c.rectangle(x,y,140,220); c.clip(); sky(x,y,140,220); c.restore(); stroke_line(c,x+70,y,x+70,y+220,4); stroke_line(c,x,y+110,x+140,y+110,4); c.new_path(); c.rectangle(x,y,140,220); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            if lit: glow(c,x+70,y+110,170,(1,0.8,0.4),0.0)
        if s.get('door'): box(c,W-210,fy-330,120,330,(0.55,0.37,0.24),4,4); circ(c,W-122,fy-170,6,(0.95,0.8,0.3),2.5)
    else:
        sky(0,0,W,fy); bk=s.get('back','buildings')
        if bk=='buildings':
            x=-40
            while x<W:
                w=r.randint(120,220); h=r.randint(260,470); col=mix(mix(top,bot,.5),rgb(r.choice(['#6B7A99','#8A7F8F','#7A8F8C','#9A8870'])),.65 if not lit else .5); col=dk(col,.35 if lit else 0)
                box(c,x,fy-h,w,h,col,0,4)
                for yy in range(int(fy-h+24),int(fy-30),44):
                    for xx in range(int(x+16),int(x+w-30),36):
                        on=(r.random()<0.45) if lit else False
                        box(c,xx,yy,18,26,(1,0.83,0.45) if on else mix(col,(1,1,1),.18),1,2)
                x+=w+r.randint(0,14)
        elif bk=='skyline':
            for layer,(ca,ofs) in enumerate(((.25,0),(.45,60))):
                x=-30
                while x<W:
                    w=r.randint(70,150); h=r.randint(120,330)-layer*60; col=dk(mix(top,bot,.5),.15+layer*.15+(0.3 if lit else 0)); box(c,x,fy-h-ofs*0,w,h+ofs,col,0,0)
                    if lit and r.random()<.7:
                        for yy in range(int(fy-h+14),int(fy-20),30):
                            if r.random()<.5: box(c,x+12,yy,10,14,(1,.85,.5),0,0)
                    x+=w+r.randint(-10,10)
        elif bk=='trees':
            for k in range(9):
                x=40+k*150+r.randint(-30,30); h=r.randint(120,210); box(c,x-14,fy-h,28,h,rgb('#7A5230'),2,4)
                gc=rgb(r.choice(['#4FA356','#5DB665','#3F9250'])); gc=dk(gc,.35) if lit else gc
                for dx,dy,rr in ((0,-h-30,70),(-48,-h+6,52),(48,-h+6,52)): circ(c,x+dx,fy+dy,rr,gc,4)
        elif bk=='stalls':
            x=-20
            while x<W: w=r.randint(160,230); h=r.randint(210,300); col=rgb(r.choice(['#D9A066','#C98B5C','#E3C07A','#B07A52'])); col=dk(col,.3) if lit else col; box(c,x,fy-h,w,h,col,0,4); box(c,x+w*0.3,fy-110,w*0.4,110,dk(col,.3),2,4); x+=w
        elif bk=='dunes':
            for k,(dy,cc) in enumerate(((120,'#E0B36B'),(60,'#D9A55A'),(0,'#CE964A'))):
                c.new_path(); c.move_to(0,fy)
                for i in range(0,W+81,80): c.line_to(i,fy-dy-90-40*math.sin(i/190.0+k*1.7+r.random()*0.2))
                c.line_to(W,fy); c.close_path(); col=rgb(cc); c.set_source_rgb(*(dk(col,.35) if lit else col)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # floor
    fcol={'wood':'#B9834F','tile':'#D8CBB6','carpet':'#5B6C86','stone':'#A89F93','asphalt':'#4A4D5C','grass':'#58A85F','sand':'#E6C27E','roof':'#6D6F7F'}[fl]
    fc=rgb(s.get('accent_floor',fcol)); fc=dk(fc,.25) if lit and not ind else fc
    box(c,-10,fy,W+20,H-fy+10,fc,0,4)
    if fl in ('wood',):
        for xx in range(-20,W,110): stroke_line(c,xx,fy,xx-30,H,2.5)
    elif fl=='tile':
        for xx in range(0,W,96): stroke_line(c,xx,fy,xx-40,H,2)
        for yy in (fy+40,fy+100): stroke_line(c,0,yy,W,yy,2)
    elif fl=='stone':
        for xx in range(0,W,130):
            for yy,of in ((fy+30,0),(fy+80,65)): box(c,xx+of-60,yy,120,40,lite(fc,.06*((xx//130)%2)),4,2.5)
    elif fl=='asphalt':
        for xx in range(40,W,200): box(c,xx,fy+60,100,10,(0.95,0.85,0.4),2,0)
    elif fl=='grass':
        for k in range(60): xx=r.randint(0,W); yy=r.randint(fy+10,H); stroke_line(c,xx,yy,xx+4,yy-12,2.5)
    if s.get('rug'): c.save(); c.translate(W/2,fy+66); c.scale(1,0.22); circ(c,0,0,330,rgb('#B04E4E'),4); circ(c,0,0,260,rgb('#E0B15A'),0); c.restore()
    # furniture (back row, base on the back edge of the floor)
    fu=s.get('furniture',[]); n=len(fu)
    for k,f in enumerate(fu):
        x=120+(W-240)*(k+0.5)/max(n,1)+r.randint(-18,18); col=rgb(FCOL.get(f,'#B8854E')); FURN_F[f](c,x,fy+34,1.0,col,lit)
    # props
    P=s.get('props',[]); 
    for k,pr in enumerate(P):
        x=100+(W-200)*(k+0.35)/max(len(P),1)+r.randint(-20,20)
        if pr=='lamppost': box(c,x-5,fy-250,10,260,(0.2,0.2,0.26),1,3.5); box(c,x-5,fy-256,56,9,(0.2,0.2,0.26),2,3.5); circ(c,x+44,fy-240,11,(1,0.9,0.55) if lit else (0.9,0.9,0.8),3); glow(c,x+44,fy-236,200,(1,0.85,0.5),0.55) if lit else None
        elif pr=='car':
            col=rgb(r.choice(['#C23B4A','#2E7DC2','#E0A22A'])); box(c,x-120,fy-70,240,56,col,16,4); box(c,x-72,fy-112,140,48,lite(col,.15),16,4); box(c,x-60,fy-104,52,32,(0.7,0.88,0.96),4,3); box(c,x+2,fy-104,52,32,(0.7,0.88,0.96),4,3); circ(c,x-70,fy-12,22,(0.15,0.15,0.18),4); circ(c,x+70,fy-12,22,(0.15,0.15,0.18),4); circ(c,x-70,fy-12,9,(0.7,0.7,0.75),2); circ(c,x+70,fy-12,9,(0.7,0.7,0.75),2)
            if lit: glow(c,x+118,fy-44,90,(1,0.9,0.6),0.5)
        elif pr=='cactus': box(c,x-14,fy-120,28,128,rgb('#4F9C59'),12,4); box(c,x-48,fy-96,36,16,rgb('#4F9C59'),8,4); box(c,x-48,fy-128,16,44,rgb('#4F9C59'),8,4); box(c,x+12,fy-76,34,16,rgb('#4F9C59'),8,4); box(c,x+30,fy-110,16,50,rgb('#4F9C59'),8,4)
        elif pr=='rocks': circ(c,x,fy+4,40,rgb('#9A8F85'),4,1.3); circ(c,x+50,fy+10,26,rgb('#867C73'),4,1.2)
        elif pr=='antenna': stroke_line(c,x,fy,x,fy-230,6); [stroke_line(c,x-34+0,fy-230+k2*30,x+34,fy-230+k2*30,4) for k2 in range(1,4)]
        elif pr=='tank': box(c,x-50,fy-110,100,90,rgb('#8D6B4B'),10,4); [stroke_line(c,x+d_,fy-110,x+d_,fy-20,3) for d_ in (-25,0,25)]; box(c,x-40,fy-20,8,24,(0.3,0.3,0.35),0,3); box(c,x+32,fy-20,8,24,(0.3,0.3,0.35),0,3)
        elif pr=='rail': stroke_line(c,0,fy-70,W,fy-70,8); [stroke_line(c,xx,fy-70,xx,fy+4,6) for xx in range(10,W,70)]
        elif pr=='bush': circ(c,x,fy+2,44,rgb('#3E9150'),4,1.4); circ(c,x+34,fy-4,32,rgb('#4FA356'),4,1.2)
        elif pr=='awning': [poly(c,[(x-90+k2*30,fy-260),(x-60+k2*30,fy-260),(x-52+k2*30,fy-232),(x-98+k2*30,fy-232)],(0.85,0.2,0.25) if k2%2 else (1,1,1),3.5) for k2 in range(6)]
        elif pr=='clock' and ind: circ(c,x,fy-250,26,(1,1,1),4); stroke_line(c,x,fy-250,x,fy-270,3); stroke_line(c,x,fy-250,x+12,fy-244,3)
        elif pr=='picture' and ind: box(c,x-44,fy-310,88,64,(0.45,0.32,0.24),2,4); box(c,x-36,fy-302,72,48,rgb(r.choice(['#7FB8D9','#E6B36A','#9CC48A'])),0,0)
    return sur
def render(s,t=0.0,W=1280,H=720,GY=630,_cache={}):
    """full background for time t (seconds): cached base + animated weather"""
    P=validate(s)
    if P: raise ValueError('place: '+'; '.join(P))
    k=(key(s),W,H,GY)
    if k not in _cache: _cache[k]=render_base(s,W,H,GY)
    sur=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(sur); c.set_source_surface(_cache[k],0,0); c.paint()
    wx=s.get('weather','clear'); r=random.Random(7)
    if wx=='rain':
        c.set_source_rgba(0.75,0.85,1,0.55); c.set_line_width(2)
        for i in range(160):
            x=(r.random()*W+t*120)%W; y=(r.random()*H+t*900*(0.7+r.random()*0.6))%H; c.move_to(x,y); c.line_to(x-8,y+26); c.stroke()
    elif wx=='snow':
        c.set_source_rgba(1,1,1,0.9)
        for i in range(120):
            x=(r.random()*W+math.sin(t*1.5+i)*14+t*20)%W; y=(r.random()*H+t*70*(0.5+r.random()))%H; c.arc(x,y,2+r.random()*2.4,0,6.2832); c.fill()
    elif wx=='fog': c.set_source_rgba(0.88,0.9,0.93,0.42); c.paint()
    T=TIMES[s.get('time','day')]
    if T[3]>0: c.set_source_rgba(*rgb(T[2]),T[3]); c.paint()
    return sur
def ambient(s):
    T=TIMES[s.get('time','day')]; return rgb(T[2]),T[3]*0.55
def blend(sa,sb,e,mode='fade',W=1280,H=720):
    """transition between two backgrounds (e 0..1): fade or slide"""
    out=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(out)
    if mode=='slide': c.set_source_surface(sa,-W*e,0); c.paint(); c.set_source_surface(sb,W*(1-e),0); c.paint()
    else: c.set_source_surface(sa,0,0); c.paint(); c.set_source_surface(sb,0,0); c.paint_with_alpha(e)
    return out
