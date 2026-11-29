import sys, math
sys.path.insert(0,'/tmp/toon'); sys.path.insert(0,'/tmp/ink')
import numpy as np, cairo
from toonrig import *
import voice
FPS=24; DUR=19.5; N=int(DUR*FPS)+1; SEAT=28.0
EMO={'neutral':dict(eyeopen=1.0,pupil=1.0,lid=0.0,browup=0.0,browtilt=0.0,smile=0.2),
 'happy':dict(eyeopen=0.80,pupil=1.1,lid=0.0,browup=0.7,browtilt=-0.15,smile=1.0),
 'surprised':dict(eyeopen=1.35,pupil=0.75,lid=0.0,browup=1.4,browtilt=0.0,smile=0.0),
 'sad':dict(eyeopen=0.95,pupil=1.1,lid=0.30,browup=0.2,browtilt=-1.0,smile=-0.9),
 'angry':dict(eyeopen=0.85,pupil=0.9,lid=0.30,browup=-0.6,browtilt=1.0,smile=-0.5),
 'laugh':dict(eyeopen=0.45,pupil=1.0,lid=0.0,browup=0.8,browtilt=-0.2,smile=1.0)}
def kf(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<b: return va+(vb-va)*sstep((t-a)/(b-a))
    return keys[-1][1]
def emo_at(t,keys):
    # keys: [(t,name)] blend 0.25s
    cur=EMO[keys[0][1]]
    out=dict(EMO[keys[0][1]])
    for (a,nm) in keys[1:]:
        w=sstep((t-a)/0.3)
        out={k:out[k]+(EMO[nm][k]-out[k])*w for k in out}
    return out
class Actor:
    def __init__(a,name,xk,yk,emok,gest,sitk,lines,f0,seed,Zk=None):
        a.name=name;a.p=SPECS[name];a.xk=xk;a.yk=yk;a.emok=emok;a.gest=gest;a.sitk=sitk;a.lines=lines;a.f0=f0;a.seed=seed
        a.X=[];a.PH=[]
        x=kf(0,xk);ph=0
        for i in range(N):
            t=i/FPS; xn=kf(t,xk); v=(xn-x)*FPS; a.X.append(xn); a.v=None
            ph+=2*math.pi*abs(xn-x)/(4*a.p['stride']); a.PH.append(ph); x=xn
        a.speed=[0]+[ (a.X[i]-a.X[i-1])*FPS for i in range(1,N)]
        # voice
        a.wave=np.zeros(int(DUR*voice.SR))
        for (t0,t1,txt,laugh) in lines:
            n=max(3,int(len(txt)*0.42)); y=voice.synth_line(n,t1-t0,f0,seed+n,laugh); i0=int(t0*voice.SR); a.wave[i0:i0+len(y)]+=y[:len(a.wave)-i0]
        a.mo,a.mw=voice.mouth_track(a.wave,voice.SR,FPS,N)
    def state(a,t):
        p=a.p; i=min(int(round(t*FPS)),N-1); st={'t':t}
        sit=kf(t,a.sitk); st['sit']=sit; psi=math.radians(kf(t,a.yk)); st['yaw']=psi
        w=min(1,abs(a.speed[i])/18); ph=a.PH[i]
        A=p['stride']; stand=p['UP']+p['LO']+p['ank']-1.0
        bob=(0.9*math.cos(2*ph)-0.9)*w
        st['X']=a.X[i]; st['Z']=-9*sit
        st['pelY']=lerp(stand+bob+0.25*math.sin(t*2.3+a.seed),SEAT+3.5,sit)
        st['lean']=0.03+0.05*w; st['twist']=math.radians(7)*math.sin(ph)*w
        dirn=1 if True else -1
        # feet
        for side,sx in(('L',1),('R',-1)):
            pp=ph+(0 if side=='L' else math.pi); u=pp%(2*math.pi)
            if u<math.pi: f=A*(1-2*u/math.pi); lift=0
            else:
                q=sstep((u-math.pi)/math.pi); f=-A+2*A*q; lift=5.5*math.sin(math.pi*q)
            hx=p['hipx']*1.2
            walk=V(sx*hx,0,f); idle=V(sx*(hx+1),0,0.0)
            seat=V(sx*(hx+2),0,19 if a.name=='samir' else 23)
            loc=lerp(lerp(idle,walk,w),seat,sit)
            fw=V(st['X'],0,0)+V(0,0,st['Z']*0)+rotY(loc,psi)
            fw=V(fw[0],p['ank']+lift*w,fw[2]+ (0 if sit<0.01 else 0))
            if sit>0.01: fw=V(fw[0],fw[1],fw[2]+st['Z'])
            st['foot'+side]=(fw,psi+math.radians(sx*5))
        # hands
        sw=14*math.sin(ph)*w
        for side,sx in(('L',1),('R',-1)):
            hang=V(sx*(p['shx']+2.5),0,sx*sw*0.8)
            y_h=st['pelY']+p['shh']-0.93*(p['UA']+p['FA'])
            tgt=V(hang[0],y_h,hang[2]); gk=None
            for (g0,g1,kind,arms) in a.gest:
                if side in arms or arms=='LR':
                    e=sstep((t-g0)/0.3)*(1-sstep((t-g1)/0.3))
                    if e>0:
                        sh_y=st['pelY']+p['shh']
                        if kind=='wave': T=V(sx*(p['shx']+9),sh_y+13+2*math.sin(t*13),9)
                        elif kind=='open': T=V(sx*(p['shx']+8),sh_y-9+2*math.sin(t*4+sx),15)
                        elif kind=='point': T=V(sx*3,sh_y+1,(p['UA']+p['FA'])*0.97)
                        elif kind=='cheer': T=V(sx*(p['shx']+7),sh_y+(p['UA']+p['FA'])*0.8,2)
                        elif kind=='hips': T=V(sx*(p['shx']+9),sh_y-(p['UA']+p['FA'])*0.45,-2)
                        elif kind=='belly': T=V(sx*(p['shx']-3),sh_y-(p['UA']+p['FA'])*0.5,12)
                        tgt=lerp(tgt,T,e)
                        if kind=='point' and side=='L': st['pointL']=max(st.get('pointL',0),e)
            st['hand'+side]=V(st['X'],0,st['Z'])+rotY(tgt,psi+st['twist']+st.get('spine_turn',0))
        # head/face
        st['headpitch']=0.04*math.sin(t*1.3+a.seed)
        st['headturn']=0.0
        st['emo']=emo_at(t,a.emok)
        st['blink']=1.0 if ((t+a.seed*0.37)%3.4)<0.13 else 0.0
        st['gazex']=0.0; st['gazey']=0.0
        st['mouth']=float(a.mo[i]); st['mwide']=float(a.mw[i])
        em=st['emo']
        if em['smile']>0.7 and st['mouth']<0.1: st['mouth']=0.18   # happy open smile
        if em['eyeopen']>1.2 and st['mouth']<0.3 : st['mouth']=0.45; st['mwide']=-1
        return st
