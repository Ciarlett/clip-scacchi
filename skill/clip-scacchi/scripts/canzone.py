"""La canzone dell'utente: trova i battiti, riconosce lo stacco (drop o inizio del ritornello) e prepara il ritmo della clip."""
import subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
SR=22050; HOP=128
def leggi(path,sr=SR,ch=1,da=0.,dur=None):
    c=['ffmpeg','-v','error']+(['-ss',str(max(0,da))] if da>0 else [])+['-i',path]+(['-t',str(dur)] if dur else [])+['-vn','-ac',str(ch),'-ar',str(sr),'-f','f32le','-']
    b=subprocess.run(c,capture_output=True); x=np.frombuffer(b.stdout,np.float32)
    if len(x)<sr*ch//2: raise SystemExit('Non riesco a leggere il file audio: '+b.stderr.decode()[-200:])
    return x.reshape(-1,ch).T if ch>1 else x
def _banda(x,lo,hi):
    f=butter(4,[lo,hi],'band',fs=SR,output='sos') if lo else butter(4,hi,fs=SR,output='sos'); return sosfiltfilt(f,x)
def _attacchi(x):
    """forza degli attacchi, a passi di 5,8 ms; i bassi contano di piu'"""
    n=len(x)//HOP; o=np.zeros(n)
    for lo,hi,w in((None,130,1.6),(130,500,.6),(500,3000,.7),(3000,9000,.9)):
        y=_banda(x,lo,hi)[:n*HOP].reshape(n,HOP); e=np.sqrt((y**2).mean(1)); e=np.convolve(e,np.ones(3)/3,'same'); e=np.log1p(200*e/(np.percentile(e,98)+1e-9)*.05); d=np.maximum(0,np.diff(e,prepend=e[0])); d=d/(d.std()+1e-9); o+=w*np.minimum(d,6)
    return o
def battiti(x,bpm=None):
    """griglia dei battiti (secondi) e BPM fra 80 e 160"""
    o=_attacchi(x); fps=SR/HOP; o=o-np.convolve(o,np.ones(int(fps))/int(fps),'same'); o=np.maximum(o,0); n=len(o)
    f=np.fft.rfft(o,2*n); ac=np.fft.irfft(np.abs(f)**2)[:n]; best=None
    for b in ([bpm] if bpm else np.arange(80,160,.25)):
        L=60/b*fps; s=sum(w*np.interp(L*k,np.arange(n),ac) for k,w in((1,1.),(2,.8),(3,.4),(4,.9),(8,.5))); s*=np.exp(-.5*(np.log2(b/122)/.75)**2)
        if best is None or s>best[0]: best=(s,b)
    sm=np.convolve(o,np.hanning(9)/4.5,'same'); idx=np.arange(n)
    def voto(P,t0): k=np.arange(t0,n/fps,P)*fps; return np.interp(k,idx,sm).mean()
    b0=best[1]; cand=[]
    for b in np.arange(b0*.985,b0*1.015,.02 if n/fps>60 else .05):   # affina tempo e fase insieme
        P=60/b; k=np.arange(0,n/fps-P,P)[:,None]+np.arange(0,P,.012)[None]; v=np.interp(k*fps,idx,sm).mean(0); j=v.argmax(); cand.append((v[j],b,j*.012))
    v,b,t0=max(cand); P=60/b; t0=max(np.arange(t0-.014,t0+.015,.002),key=lambda q:voto(P,q)); G=np.arange(t0%P,n/fps,P)
    # se il brano non e' a tempo fisso la griglia segue gli attacchi vicini
    drift=[]; 
    for i in range(0,len(G),16):
        seg=G[i:i+16]; sh=np.arange(-.09,.091,.006); drift.append(sh[np.argmax([np.interp((seg+d)*fps,idx,sm).mean()-abs(d)*.6 for d in sh])])
    drift=np.array(drift); liscio=np.convolve(np.pad(drift,1,mode='edge'),np.ones(3)/3,'valid')
    if len(drift)>2 and np.abs(liscio).max()>.02: G=G+np.interp(np.arange(len(G)),np.arange(len(drift))*16+8,liscio)
    return G,float(b),sm,fps
def _energia(x,G):
    F=[]
    for lo,hi in((None,140),(140,2500),(3500,10000)):
        y=_banda(x,lo,hi); c=np.concatenate([[0],np.cumsum(y**2)]); i=np.clip((G*SR).astype(int),0,len(x)); j=np.append(i[1:],min(len(x),i[-1]+int((G[-1]-G[-2])*SR))); F.append(np.sqrt((c[j]-c[i])/np.maximum(1,j-i)))
    F=np.array(F); F=20*np.log10(F/(np.percentile(F,95,axis=1,keepdims=True)+1e-9)+.02); return F
def stacco(x,G,sm,fps,prima,dopo):
    """battito in cui la canzone 'parte': salto di energia e di bassi dopo una parte piu' vuota"""
    E=_energia(x,G); S=1.1*E[0]+.8*E[1]+.6*E[2]; n=len(G); a=np.interp(G*fps,np.arange(len(sm)),sm); val=[]
    forte=(S-np.percentile(S,10))/(np.percentile(S,95)-np.percentile(S,10)+1e-9)
    bat=max(range(4),key=lambda m:np.diff(E,axis=1,prepend=E[:,:1])[:, m::4].clip(0).sum()+.15*a[m::4].sum())   # primo battito della misura
    for i in range(n):
        if i<prima or n-i<dopo: val.append(-9); continue
        d8=S[i:i+8].mean()-S[max(0,i-8):i].mean(); d2=S[i:i+2].mean()-S[max(0,i-2):i].mean(); dopo16=forte[i:i+16].mean(); tenuta=forte[i:i+16].min()
        val.append(d8/14+.55*d2/14+1.5*dopo16+.35*tenuta+(.35 if i%4==bat else 0)+.12*min(a[i]/(a.mean()+1e-9),3)-.25*i/n)
    val=np.array(val); return (int(val.argmax()),val) if val.max()>-9 else (None,val)
def analizza(path,mosse,quando=None,passo='auto',bpm=None):
    """ritmo della clip: una mossa a battito, l'ultima sullo stacco"""
    x=leggi(path); dur=len(x)/SR; G,b,sm,fps=battiti(x,bpm); P=60/b
    k=int(passo) if passo!='auto' else (2 if b>150 else 1); ATT,CODA=4,13
    serve=lambda m:(m-2)*k+ATT+2
    m0=mosse
    if quando is not None:
        D=int(np.abs(G-quando).argmin())
        while mosse>4 and D<serve(mosse): mosse-=1
    else:
        D,v=stacco(x,G,sm,fps,8,min(CODA,max(6,len(G)//5)))   # lo stacco migliore in assoluto
        if D is None: raise SystemExit('La canzone e\' troppo corta: servono almeno 12 secondi')
        if D<serve(mosse) and len(G)>serve(mosse):   # troppo presto per tutte le mosse: ce n'e' un altro quasi uguale piu' avanti?
            w=np.where(np.arange(len(v))>=serve(mosse),v,-9); j=int(w.argmax()); D=j if w[j]>=v[D]-.35 else D
        while mosse>4 and D<serve(mosse): mosse-=1
    idx=[D] if mosse==1 else [D-ATT-k*j for j in range(mosse-2,-1,-1)]+[D]
    g=lambda i:float(G[i]) if 0<=i<len(G) else float(G[0]+i*P) if i<0 else float(G[-1]+(i-len(G)+1)*P)
    via=max(0.,g(idx[0])-2*P); fine=max(6*P,2.7)+6*P
    return dict(file=path,via=via,battito=P,bpm=round(b,1),stacco=round(g(D),2),tempi=[g(i)-via for i in idx],rottura=g(D+4)-via,titolo=g(D+6)-via,fine=min(g(D+6)-via+max(6*P,2.7),dur-via),battiti=[float(t-via) for t in G if t>=via and t<g(D)+fine],passo=k,mosse=mosse,chieste=m0,durata=round(dur,1))
