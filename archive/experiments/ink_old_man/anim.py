import math, sys, subprocess, random
import numpy as np, cairo
from inkrig import *
FPS=24; DUR=19.0
def lerp_(a,b,t): return a+(b-a)*t
def seg(t,a,b): return sstep((t-a)/(b-a))
# ---- precompute walking distance / phase / X
N=int(DUR*FPS)+1; dt=1/FPS
def speed(t):  # cm/s, signed
    v=0
    v+= 62*(seg(t,2.0,2.6)-seg(t,4.7,5.3))
    v-= 62*(seg(t,11.0,11.5)-seg(t,12.3,12.8))
    return v
X=[-110.0]; PH=[0.0]
for i in range(1,N):
    v=speed(i*dt); X.append(X[-1]+v*dt); PH.append(PH[-1]+2*math.pi*abs(v)*dt/80.0)
def yaw_of(t):
    y=0.0
    y+=math.radians(90)*seg(t,1.3,2.0)
    y-=math.radians(90)*seg(t,5.4,6.2)          # back to front
    y+=math.radians(40)*seg(t,6.3,7.0)         # 3/4 right to point
    y-=math.radians(30)*seg(t,9.6,10.4)
    y-=math.radians(100)*seg(t,10.6,11.0)       # turn left to walk to stool
    y+=math.radians(0)
    y+=math.radians(50)*seg(t,14.3,15.2)        # seated: turn toward camera
    return y
def sit_of(t): return seg(t,12.9,13.9)
STOOL=None
def feet(st,t,i,sit):
    ph=PH[i]; w=min(1,abs(speed(t))/25)
    psi=st['yaw']; Xp=st['X']
    out={}
    for side,sx in(('L',1),('R',-1)):
        pp=ph+(0 if side=='L' else math.pi)
        c=math.cos(pp)%(2*math.pi)
        u=pp%(2*math.pi)
        A=20.0
        if u<math.pi: f=A*(1-2*u/math.pi); lift=0
        else:
            q=sstep((u-math.pi)/math.pi); f=-A+2*A*q; lift=7*math.sin(math.pi*q)
        walk=V(sx*8.5,0,f)
        direction=1 if speed(t)>=0 or True else -1
        idle=V(sx*11,0,0)
        loc=lerp_(idle,walk,w); ly=lift*w
        # seated
        seat_loc=V(sx*11,0,36)
        p=lerp_(loc,seat_loc,sit)
        pw=V(Xp,0,0)+rotY(p,psi)+V(0,ly+10,0)
        out['foot'+side]=(pw,psi+math.radians(sx*6)*(1-w))
    return out
def state(t):
    i=min(int(round(t*FPS)),N-1)
    st={'t':t}
    sit=sit_of(t); psi=yaw_of(t)
    # facing: walking left uses -90 yaw
    walking=abs(speed(t))/25
    st['yaw']=psi; st['sit']=sit
    st['X']=X[i]+8*sit
    ph=PH[i]; w=min(1,walking)
    bob=(1.1*math.cos(2*ph)-1.1)*w
    breathe=0.35*math.sin(t*2.1)
    st['pelY']=lerp_(95+bob+breathe,50.5+breathe*0.5,sit)
    st['lean']=0.015+0.035*w
    st['twist']=math.radians(5)*math.sin(ph)*w
    # head
    st['headturn']=math.radians(-12)*seg(t,6.3,7.0)*(1-seg(t,9.6,10.4))+math.radians(-10)*seg(t,14.3,15.2)
    st['headpitch']=0.05+0.06*math.sin(t*0.9)+0.08*sit*0
    st['blink']=1.0 if (t*1.0)%3.7<0.12 else 0.0
    # talk envelope
    talk=0
    for a,b in((6.4,9.6),(9.8,12.9),(14.4,18.4)):
        if a<t<b: talk=1
    ph_=t*14
    st['mouth']=talk*max(0,0.5+0.5*math.sin(ph_)*math.sin(ph_*0.37+1)) if talk else 0
    st['mood']=-0.6*(1-seg(t,9.6,10.2))*seg(t,8.0,8.6)+(-0.2 if t<8 else 0)+0.9*seg(t,15.0,15.6)
    if t>=9.6: st['mood']= -0.5*(1-seg(t,9.6,10.2))+0.95*seg(t,15.0,15.7)
    st['heavy']=0.7*(1-seg(t,14.6,15.3))
    st['gaze']=0
    st['beardsway']=0.25*math.sin(t*1.7)+0.9*(math.sin(ph)*w)*0.3
    # feet
    st.update(feet(st,t,i,sit))
    # cane
    pel=V(st['X'],0,0)
    sx=-1
    walk_f=20*(0)  # computed from left foot f
    # cane tip follows left foot
    lf=(st['footL'][0]-V(st['X'],0,0)); fz=np.dot(lf,rotY(V(0,0,1),psi))
    lift=max(0,lf[1]-10)*0.6
    tip_loc=V(-30,0,fz+(12 if w<0.5 else 14)) if True else None
    tip_loc=lerp_(V(-30,0,14),V(-30,0,fz+10),w)
    tip_loc=lerp_(tip_loc,V(-30,0,24),sit)
    if getattr(state,'cane_world',None) is None: pass
    tipW=V(st['X'],lift,0)+rotY(tip_loc,psi) if sit<0.01 else None
    if sit>=0.01:
        # fixed world position once sitting starts (use sit-time yaw)
        ys=math.radians(-90)
        tipW=V(st['X'],0,0)+rotY(V(-30,0,24),ys)*sit+rotY(tip_loc,psi)*0
        tipW=V(st['X'],0,0)+lerp_(rotY(V(-30,0,14),yaw_of(12.8)),rotY(V(-30,0,24),yaw_of(12.8)),sit)
        tipW=V(tipW[0],0,tipW[2])
    st['caneTip']=tipW
    dirv=nrm(V(0.0,1.0,0.0)+rotY(V(0,0,0.04+0.06*w),psi))
    st['caneTop']=tipW+dirv*104
    grip=tipW+dirv*(92 if sit<0.5 else 88)
    st['handR']=grip
    # left arm
    shL=V(st['X'],0,0)+rotY(V(21.5,pel_h(st),0),psi)
    # swing / gesture targets in char-local relative to pelvis
    swing=18*math.sin(ph)*w
    hl=V(24,pel_h(st)-8+0,swing*0.9)  # world rel pelvis (local)
    hl=V(25,50-14+ (8*w), 0)
    hl_idle=V(25,-12+95-0,4)  # fallback
    # local (torso-ish) target relative to pelvis position & yaw
    base=V(24,86,swing)        # hanging near hip
    base=V(25,pel_hang(st),swing)
    # pointing
    pnt=seg(t,7.0,7.6)*(1-seg(t,9.0,9.5))
    # open-palm gesture while talking
    gest=seg(t,9.6,10.2)*(1-seg(t,12.0,12.5))+seg(t,15.8,16.3)*(1-seg(t,18,18.5))
    pointT=V(10,pel_h(st)+46+10,50)
    gestT=V(30,pel_h(st)+46-24,26+6*math.sin(t*3))
    tgt=lerp_(base,pointT,pnt); tgt=lerp_(tgt,gestT,gest)
    st['pointL']=pnt
    st['handL']=V(st['X'],0,0)+rotY(V(tgt[0],tgt[1],tgt[2]),psi+ st['twist'])
    # right hand: cane (already). fix spine turn for pointing
    st['spine_turn']=math.radians(-14)*pnt
    return st
def pel_h(st): return st['pelY']
def pel_hang(st): return st['pelY']-3   # hand about hip height (local rel world y)
