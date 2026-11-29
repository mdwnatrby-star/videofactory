"""Placeholder voice: syllable-timed vowel synth (tone, NOT speech) + wav->mouth envelope (works with any real wav)."""
import numpy as np, wave
from scipy.signal import lfilter
SR=24000
VOW=[(800,1200),(300,2300),(350,800),(500,1800),(600,1000)]
def reso(x,f,bw):
    r=np.exp(-np.pi*bw/SR); th=2*np.pi*f/SR
    return lfilter([1-r],[1,-2*r*np.cos(th),r*r],x)
def synth_line(n_syl,dur,f0,seed=0,laugh=False):
    rng=np.random.default_rng(seed); n=int(dur*SR); out=np.zeros(n)
    sd=dur/n_syl
    for i in range(n_syl):
        a=int(i*sd*SR); b=min(n,a+int(sd*0.82*SR)); L=b-a
        if L<10: continue
        t=np.arange(L)/SR; f=f0*(1+0.12*np.sin(2*np.pi*0.7*(i/n_syl))+rng.uniform(-.05,.05)) if not laugh else f0*(1.1-0.2*(i%2))
        ph=np.cumsum(np.full(L,f)/SR); src=(ph%1.0)*2-1; src=src-np.mean(src)
        f1,f2=VOW[rng.integers(len(VOW))] if not laugh else VOW[0]
        y=reso(src,f1,90)+0.7*reso(src,f2,130)
        env=np.sin(np.pi*np.arange(L)/L)**0.7
        out[a:b]+=y*env
    m=np.max(np.abs(out)) or 1
    return out/m*0.6
def write_wav(path,x):
    x=np.clip(x,-1,1); w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def read_wav(path):
    w=wave.open(path); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
    if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
    return x,w.getframerate()
def mouth_track(x,sr,fps=24,total=None):
    """per-frame (open 0..1, wide -1..1) from a wav: RMS -> open, spectral centroid -> wide/round"""
    hop=sr//fps; N=total or len(x)//hop; op=np.zeros(N); wd=np.zeros(N)
    for i in range(N):
        seg=x[i*hop:i*hop+int(sr*0.04)]
        if len(seg)<50: continue
        rms=np.sqrt(np.mean(seg**2)); op[i]=rms
        sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)))); fr=np.fft.rfftfreq(len(seg),1/sr)
        c=(sp*fr).sum()/(sp.sum()+1e-9); wd[i]=(c-1300)/700
    op=np.clip(op/0.28,0,1)**0.8
    op=np.convolve(op,[0.25,0.5,0.25],'same'); wd=np.clip(np.convolve(wd,[0.25,0.5,0.25],'same'),-1,1)
    return op,wd
