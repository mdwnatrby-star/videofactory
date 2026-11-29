import math, cairo
from toonrig import OL
def sky(ctx,W,H,gy,S,cam=0):
    g=cairo.LinearGradient(0,0,0,gy); g.add_color_stop_rgb(0,0.55,0.80,0.95); g.add_color_stop_rgb(1,0.93,0.96,0.88)
    ctx.set_source(g); ctx.rectangle(0,0,W,H); ctx.fill()
    ctx.set_source_rgba(1,1,1,0.9)
    for cx,cy,r in((200,110,1),(900,80,1.3),(1130,170,0.8)):
        for dx,dy,rr in((0,0,34),(30,8,26),(-32,10,24),(60,14,18)):
            ctx.arc(cx+dx*r,cy+dy*r,rr*r,0,6.3); ctx.fill()
    # hills
    for col,pts in(((0.62,0.80,0.55),[(0,gy-120),(250,gy-190),(520,gy-130),(800,gy-200),(1100,gy-140),(1280,gy-180),(1280,gy),(0,gy)]),((0.50,0.72,0.46),[(0,gy-60),(300,gy-110),(640,gy-70),(980,gy-120),(1280,gy-70),(1280,gy),(0,gy)])):
        ctx.set_source_rgb(*col); ctx.move_to(*pts[0])
        for i in range(1,len(pts)-2):
            ctx.curve_to(pts[i][0]-60,pts[i][1],pts[i][0]-30,pts[i][1],pts[i][0],pts[i][1]) if False else ctx.line_to(*pts[i])
        ctx.line_to(*pts[-2]); ctx.line_to(*pts[-1]); ctx.close_path(); ctx.fill()
    # ground
    ctx.set_source_rgb(0.42,0.67,0.38); ctx.rectangle(0,gy-6,W,H); ctx.fill()
    ctx.set_source_rgb(0.86,0.76,0.58); ctx.move_to(0,gy+20); ctx.line_to(W,gy+12); ctx.line_to(W,gy+70); ctx.line_to(0,gy+80); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*OL); ctx.set_line_width(3); ctx.move_to(0,gy-6); ctx.line_to(W,gy-6); ctx.stroke()
def tree(ctx,x,gy,S):
    ctx.set_source_rgb(0.52,0.34,0.22); ctx.rectangle(x-14,gy-170,28,175); ctx.fill(); ctx.set_source_rgb(*OL); ctx.set_line_width(3.2); ctx.rectangle(x-14,gy-170,28,175); ctx.stroke()
    for dx,dy,r in((0,-260,95),(-70,-215,70),(72,-220,72),(0,-190,70)):
        ctx.set_source_rgb(0.30,0.60,0.34); ctx.arc(x+dx,gy+dy,r,0,6.3); ctx.fill_preserve(); ctx.set_source_rgb(*OL); ctx.stroke()
    for dx,dy,r in((-20,-285,55),(60,-240,40)):
        ctx.set_source_rgb(0.38,0.70,0.40); ctx.arc(x+dx,gy+dy,r,0,6.3); ctx.fill()
def bench(ctx,cx,gy,S,w=78):
    L=cx-w*S/2; R=cx+w*S/2; y=gy-SEATH*S
    def box(x0,y0,x1,y1,c):
        ctx.set_source_rgb(*c); ctx.rectangle(x0,y0,x1-x0,y1-y0); ctx.fill(); ctx.set_source_rgb(*OL); ctx.set_line_width(3.2); ctx.rectangle(x0,y0,x1-x0,y1-y0); ctx.stroke()
    box(L+8,y,L+22,gy,(0.35,0.24,0.18)); box(R-22,y,R-8,gy,(0.35,0.24,0.18))
    box(L,y-52*S/3.6*0.8-0,R,y-30*S/3.6*0.8+0,(0.72,0.50,0.30)); 
    box(L,y-24*S/3.6*0.8,R,y-6*S/3.6*0.8,(0.80,0.56,0.33))
    box(L-4,y-4,R+4,y+16,(0.86,0.62,0.36))
SEATH=28.0
def lamp(ctx,x,gy,S):
    ctx.set_source_rgb(0.26,0.28,0.34); ctx.rectangle(x-5,gy-300,10,305); ctx.fill(); ctx.set_source_rgb(*OL); ctx.set_line_width(3); ctx.rectangle(x-5,gy-300,10,305); ctx.stroke()
    ctx.set_source_rgb(1.0,0.90,0.45); ctx.arc(x,gy-318,22,0,6.3); ctx.fill_preserve(); ctx.set_source_rgb(*OL); ctx.stroke()
