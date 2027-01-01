"""Solo effetti sonori, sincronizzati con le mosse e sintetizzati qui. Niente musica."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100; R=np.random.default_rng(4)
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: f=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: f=butter(o,lo,'high',fs=SR,output='sos')
    else: f=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(f,x)
T=lambda d:np.arange(int(d*SR))/SR
def whoosh(d,peak=.8,lo=300,hi=5000):
    t=T(d); x=R.normal(0,1,len(t)); u=t/d; e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.5); a,b=bp(x,lo,hi/3),bp(x,hi/3,hi); return (a*(1-u)+b*u)*e*.35
def wood(p=1.):
    t=T(.16); x=sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t*k) for f,a,k in((310,1,45),(742,.6,70),(1480,.35,110),(2630,.18,150))); n=bp(R.normal(0,1,len(t)),1200,7000)*np.exp(-t*260); return (x*.55+n*.9)*.75
def glass(d=.9,n=46):
    t=T(d); o=bp(R.normal(0,1,len(t)),3500,15000)*np.exp(-t*26)*.7
    for _ in range(n):
        s=int(R.exponential(.09)*SR); 
        if s>=len(t)-900: continue
        k=t[:len(t)-s]; f=R.uniform(2300,9800); o[s:]+=R.uniform(.03,.16)*np.sin(2*np.pi*f*k+R.uniform(0,6))*np.exp(-k*R.uniform(16,60))
    return o*.55
def boom(d=.9,f0=150,f1=42):
    t=T(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*22))/SR; return np.tanh(1.8*np.sin(ph)*np.exp(-t*4.2))*.85+bp(R.normal(0,1,len(t)),None,900)*np.exp(-t*30)*.8
def tick():
    t=T(.07); return (np.sin(2*np.pi*2450*t)*np.exp(-t*85)+.5*np.sin(2*np.pi*3900*t)*np.exp(-t*120))*.35
def chime(fs=(880,1318.5,1760),d=1.1):
    t=T(d); return sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-i*.05)*5)*(t>=i*.05) for i,f in enumerate(fs))*.16
def laser(d=.55):
    t=T(d); ph=2*np.pi*np.cumsum(220+900*np.exp(-t*7))/SR; return bp(np.sign(np.sin(ph))*.4+np.sin(ph*2.01)*.4,250,6500)*np.exp(-t*5.5)*.4
def wrong():
    t=T(.35); return bp(np.sign(np.sin(2*np.pi*(196-60*t)*t)),None,1400)*np.exp(-t*9)*.3
def riser(d):
    t=T(d); u=t/d; n=bp(R.normal(0,1,len(t)),700,9000)*u**2.5*.35; ph=2*np.pi*np.cumsum(90*2**(2.2*u))/SR; return n+np.sin(ph)*u**2*.28
def rev(d=1.6,k=3.4):
    t=T(d); return np.stack([bp(R.normal(0,1,len(t)),250,7500)*np.exp(-t*k) for _ in(0,1)])*.03
def build(C,path):
    N=int((C.end+.05)*SR); dry=np.zeros((2,N)); wet=np.zeros((2,N))
    def put(x,t,g=1.,pan=0.,w=.25):
        i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        x=x[:max(0,N-i)]; 
        if len(x)==0: return
        for c,p in((0,1-max(0,pan)),(1,1+min(0,pan))): dry[c,i:i+len(x)]+=x*g*p; wet[c,i:i+len(x)]+=x*g*p*w
    for e in C.ev:
        t=e['t']; pan=(C.xy(e['m'].to_square)[0]-4)/4*.35; pw=e['pow']; d=min(.55,t-e['pick'])
        put(tick(),e['pick']+.02,.7,pan); put(whoosh(d,.86),t-d*.9,.55+.5*pw,pan); put(wood(R.uniform(.94,1.08)*(1.06 if e['k']=='h' else .92)),t,1.75 if pw<.3 else 1.1,pan,.35)
        if e.get('rook'): put(wood(.85),t+.09,.7,pan)
        if e['victim'] is not None: put(glass(.7+.7*pw,int(28+50*pw)),t,.55+.6*pw,pan,.4); put(boom(.7),t,.3+.55*pw,0,.2)
        elif pw>.6: put(boom(1.1),t,.8,0,.3)
        put(tick(),t+.13,1.,pan,.3)
        if e['check'] and not e['mate']: put(laser(),t+.1,.8,pan,.5)
        if e['q'] in('great','brilliant'): put(chime(),t+.1,1.,pan,.8)
        if e['q'] in('mistake','blunder'): put(wrong(),t+.14,.7,pan,.3)
        if e['beams'] and e['k']==C.fk and e['t']>C.tl-9 and not e['mate']: put(laser(.4),t+.12,.45,pan,.5)
        if e['mate']: put(riser(t-e['pick']),e['pick'],1.,0,.5); put(boom(1.8,190,36),t,1.2,0,.5); put(laser(.8),t+.15,.8,0,.6); put(chime((659.3,987.8,1318.5,1976),1.8),t+.1,1.1,0,1.)
    if C.t_sh: put(riser(.8),C.t_sh-.8,.7,0,.4); put(glass(1.6,90),C.t_sh,1.3,0,.6); put(boom(1.6,170,34),C.t_sh,1.1,0,.5); 
    k=0
    for w in C.title:
        for ch in w:
            if ch!=' ': put(tick(),C.t_title+k*.062+.05,1.5,(k%7-3)/8,.35); put(wood(1.5),C.t_title+k*.062+.08,.95)
            k+=1
    fx=dry+np.stack([fftconvolve(wet[c],rev()[c])[:N] for c in(0,1)])
    mix=bp(np.tanh(fx*1.25),None,12500); mix*=.66/max(1e-6,np.abs(mix).max())
    f=int(.3*SR); mix[:,-f:]*=np.linspace(1,0,f); wavfile.write(path,SR,(mix.T*32767).astype(np.int16)); return path
