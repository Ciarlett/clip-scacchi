"""Pezzi, simboli e lettere: tutto disegnato qui, in vettoriale."""
import cairosvg, numpy as np, cv2, functools, os
HERE=os.path.dirname(os.path.abspath(__file__))
BASE='M15 88 L15 82 C16 75 20 73 26 73 L74 73 C80 73 84 75 85 82 L85 88 Z'
P={
'p':['M43 41 L57 41 C58 58 65 66 72 71 C77 75 78 80 78 87 L22 87 C22 80 23 75 28 71 C35 66 42 58 43 41Z','M34 35 L42 31.5 L58 31.5 L66 35 L66 42.5 L34 42.5Z','M50 8 A13.5 13.5 0 1 0 50.01 8Z'],
'r':['M33 39 L67 39 L73 74 L27 74Z','M21 15 L32 12 L34 26 L41 26 L42 12 L58 12 L59 26 L66 26 L68 12 L79 15 L77.5 33 C77 38 73 41 68 41 L32 41 C27 41 23 38 22.5 33Z',BASE],
'b':['M43 20 C30 32 24 47 27 60 C28 66 30 70 33 74 L67 74 C74 64 75 50 66 37 C64 33.5 61 30 58 27 C50 35 45.5 44 45.5 56 A4.2 4.2 0 0 0 53.9 56 C53.9 47 56 41 60.5 35.5 L63 32 L57 26 C54 24 52 22 51 20Z','M47 5.5 A8.3 8.3 0 1 0 47.01 5.5Z',BASE],
'q':['M26 74 L16 35 L32 53 L37 23 L50 51 L63 23 L68 53 L84 35 L74 74Z','M14.5 24.5 A6.8 6.8 0 1 0 14.51 24.5Z','M37 12 A6.8 6.8 0 1 0 37.01 12Z','M63 12 A6.8 6.8 0 1 0 63.01 12Z','M85.5 24.5 A6.8 6.8 0 1 0 85.51 24.5Z',BASE],
'k':['M46.5 30 L46.5 18 L39 18 L39 11.5 L46.5 11.5 L46.5 4 L53.5 4 L53.5 11.5 L61 11.5 L61 18 L53.5 18 L53.5 30Z','M50 37 C55 25 84 22 88 41 C90 54 77 62 73 74 L27 74 C23 62 10 54 12 41 C16 22 45 25 50 37Z M45 64 C45 52 40 40 30 39.5 C20 39.5 20 51 33 64Z M55 64 C55 52 60 40 70 39.5 C80 39.5 80 51 67 64Z',BASE],
'n':['M43 7 L51 17 C70 19 84 36 82 58 C81.5 65 80 70 78 74 L30 74 C31 63 45 57 52 48 C55 44 55 40 52 36.5 C49 43 42 45 34 47 C28 49 29 55 25 57.5 C21 60 13 55 12 48 C11 42 17 39 20 32 C24 24 31 19 38 17Z',BASE]}
SP=448; PAD=.28      # lato sprite, margine attorno alla casella
def rast(svg,px):
    a=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=svg.encode(),output_width=px,output_height=px),np.uint8),-1).astype(np.float32)/255
    if a.shape[2]==3: a=np.dstack([a,np.ones(a.shape[:2],np.float32)])
    a[...,:3]*=a[...,3:]; return a
VB=f'{-100*PAD} {-100*PAD} {100*(1+2*PAD)} {100*(1+2*PAD)}'
def _svg(t,c,mode):
    paths=P[t]; u=' '.join(f'<path d="{d}" fill-rule="evenodd"/>' for d in paths)
    if mode=='mask': return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB}"><g fill="#fff">{u}</g></svg>'
    if mode=='eye': return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB}"/>'
    w=c=='w'
    side,line='#585b62' if w else '#0d0d10','#17181c' if w else '#0f0f12'
    ex=''.join(f'<g transform="translate({3.4*i/12},{-2.9*i/12})" fill="{side}" stroke="{side}" stroke-width="1.2">{u}</g>' for i in range(12,-1,-1))
    fc=('#ffffff','#f1f1f0') if w else ('#3a3b41','#26272c')
    sh='#cfd0d2' if w else '#1d1e22'
    face='';shade=''
    for i,d in enumerate(paths):
        face+=f'<clipPath id="c{i}"><path d="{d}" clip-rule="evenodd"/></clipPath><path d="{d}" fill-rule="evenodd" fill="url(#g)" stroke="{line}" stroke-width="1.5" stroke-linejoin="round"/>'
        head=d.startswith(('M50 8','M47 5.5','M14.5','M37 12','M63 12','M85.5','M34 35','M46.5'))
        if not head: 
            sd='M46 40 C60 48 64 62 66 90 L100 90 L100 30 Z' if d!=BASE else 'M74 70 L79 90 L100 90 L100 70Z'
            if t=='n' and d!=BASE: sd='M84 30 C80 44 68 52 64 76 L100 76 L100 30Z'
            shade+=f'<path d="{sd}" clip-path="url(#c{i})" fill="{sh}" opacity="{.62 if w else .8}"/>'
        if d==BASE: face+=f'<path d="M20 77 C24 75 30 75 45 75" stroke="{"#fff" if w else "#5b5d66"}" stroke-width="1" fill="none" opacity=".7"/>'
    if t=='n': face+=f'<ellipse cx="35" cy="31" rx="4" ry="2.7" transform="rotate(-14 35 31)" fill="{"#2a2b30" if w else "#0b0b0d"}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB}"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2=".7"><stop offset="0" stop-color="{fc[0]}"/><stop offset="1" stop-color="{fc[1]}"/></linearGradient></defs>{dict(full=ex+face,shade=''.join(f'<clipPath id="c{i}"><path d="{d}"/></clipPath>' for i,d in enumerate(paths))+shade)[mode]}</svg>'
def over(a,b): return b+a*(1-b[...,3:])
@functools.lru_cache(None)
def mask(t): return rast(_svg(t,'w','mask'),SP)[...,3]
@functools.lru_cache(None)
def piece(t,c):
    return over(rast(_svg(t,c,'shade'),SP)*mask(t)[...,None]*(1-rast(_svg(t,'w','eye'),SP)[...,3:]),rast(_svg(t,c,'full'),SP))
def shadow_of(t,blur,dx=0,dy=0,a=.5):
    m=mask(t); M=np.float32([[1,0,dx*SP/(1+2*PAD)],[0,1,dy*SP/(1+2*PAD)]])
    m=cv2.warpAffine(m,M,(SP,SP)); m=cv2.GaussianBlur(m,(0,0),blur*SP/(1+2*PAD))*a
    o=np.zeros((SP,SP,4),np.float32); o[...,3]=m; return o
@functools.lru_cache(None)
def resting(t,c): return over(shadow_of(t,.028,.075,-.045,.42),piece(t,c))
@functools.lru_cache(None)
def soft(t,lvl): return shadow_of(t,(.015,.03,.05,.08)[lvl],0,0,1)
@functools.lru_cache(None)
def rim(t,rgb):
    m=(mask(t)>.3).astype(np.uint8); k=cv2.getStructuringElement(2,(9,9)); r=(cv2.dilate(m,k)-cv2.erode(m,k)).astype(np.float32)
    r=cv2.GaussianBlur(r,(0,0),2.2)
    o=np.zeros((SP,SP,4),np.float32); o[...,:3]=np.array(rgb[::-1],np.float32)*r[...,None]; o[...,3]=0; return o
@functools.lru_cache(None)
def shards(t,c,seed,n=22):
    """frammenti del pezzo: lista (sprite, centro, direzione)"""
    r=np.random.default_rng(seed); S=piece(t,c); m=mask(t)>.5; ys,xs=np.where(m)
    i=r.choice(len(xs),n,replace=False); pts=np.stack([xs[i],ys[i]],1).astype(np.float32)
    yy,xx=np.mgrid[0:SP,0:SP]; d=np.stack([np.abs(xx-p[0])*(.7+.6*r.random())+np.abs(yy-p[1])*(.7+.6*r.random()) for p in pts]); lab=d.argmin(0)
    out=[]
    for k in range(n):
        q=(lab==k)&(S[...,3]>.02); Y,X=np.where(q)
        if len(X)<60: continue
        x0,x1,y0,y1=X.min(),X.max()+1,Y.min(),Y.max()+1
        s=S[y0:y1,x0:x1]*q[y0:y1,x0:x1,None]; s=cv2.copyMakeBorder(s,3,3,3,3,cv2.BORDER_CONSTANT)
        u=(1+2*PAD)/SP; out.append((s,((x0+x1)/2*u-PAD-.5,(y0+y1)/2*u-PAD-.5),u))
    return out
def text_path_svg(txt,font,size,x,y,fill,anchor='middle',ls=0):
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen
    f=_font(font); gs=f.getGlyphSet(); cm=f.getBestCmap(); k=size/f['head'].unitsPerEm
    ad=[(cm.get(ord(ch)) or cm.get(ord('?')) ) for ch in txt]; w=sum(gs[g].width*k+ls for g in ad)-ls
    X=x-(w/2 if anchor=='middle' else 0); o=''
    for g in ad:
        pen=SVGPathPen(gs); gs[g].draw(pen); o+=f'<path transform="translate({X},{y}) scale({k},{-k})" d="{pen.getCommands()}" fill="{fill}"/>'; X+=gs[g].width*k+ls
    return o,w
@functools.lru_cache(None)
def _font(n):
    from fontTools.ttLib import TTFont
    return TTFont(f'{HERE}/fonts/{n}.ttf')
STAR='M50 27 L56.5 42.5 L73 43.8 L60.4 54.6 L64.4 71 L50 62 L35.6 71 L39.6 54.6 L27 43.8 L43.5 42.5Z'
THUMB='M29 49 L37 49 L37 70 L29 70Z M40 50 L50 29 C55 28 58 31 57 36 L55 44 L68 44 C72 44 73.5 47 73 50 L69.5 66 C69 69 67 70 64 70 L46 70 L40 67Z'
@functools.lru_cache(None)
def badge(q,hero):
    bg=('#cfe6fb','#9fcdf5') if hero else ('#f6f6f2','#dcdcd6')
    if q in('mistake','blunder'): bg=('#ffae45','#f08a1d')
    if q=='inacc': bg=('#ffe27a','#f2c53a')
    if q in('best','good'): ic=f'<path d="{STAR if q=="best" else THUMB}" fill="#15161b"/>'
    else: ic=text_path_svg({'mate':'#','great':'!','brilliant':'!!','mistake':'?','blunder':'??','inacc':'?!'}[q],'unbounded' if q!='mate' else 'montserrat',{'mate':56}.get(q,44 if q in('great','mistake') else 34),50,{'mate':70,'great':66,'mistake':66}.get(q,62),'#15161b')[0]
    sv=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></linearGradient></defs><rect x="10" y="12" width="80" height="80" rx="7" fill="#000" opacity=".25"/><rect x="10" y="10" width="80" height="78" rx="6" fill="{bg[1]}"/><rect x="11" y="10" width="78" height="76" rx="5" fill="url(#g)" stroke="#fff" stroke-opacity=".7" stroke-width="1.5"/>{ic}</svg>'
    return rast(sv,160)
@functools.lru_cache(None)
def tile(ch,bg,fg):
    return rast(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="{bg}"/>{text_path_svg(ch,"unbounded",62,50,72,fg)[0]}</svg>',220)
@functools.lru_cache(None)
def glass(hero,i):
    r=np.random.default_rng(i+3); n=200; y,x=np.mgrid[0:n,0:n]/n; d=(x+y)/2; v=np.zeros((n,n))
    for _ in range(7): v+=r.uniform(.25,.9)*np.exp(-((d-r.uniform(.1,.9))/r.uniform(.008,.05))**2)
    e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); v=np.clip(v*.75+1.1*np.exp(-(e/.022)**2)+.35*np.exp(-e/.09),0,1)
    a=np.clip(.35+.65*v,0,1); hi=np.array([1,1,1.]); lo=np.array([1.,.62,.30] if hero else [.45,.35,1.])
    return np.dstack([(lo+(hi-lo)*v[...,None])*a[...,None],a]).astype(np.float32)
@functools.lru_cache(None)
def label(name,disc,col):
    """intestazione giocatore: disco con iniziale + nome"""
    dig=any(ch.isdigit() for ch in name); t,w=text_path_svg(name,('unbounded' if dig else 'syne') if disc else 'montserrat',(50 if dig else 60) if disc else 48,120 if disc else 10,82 if disc else 76,'#f4f4f6','left')
    W=int(w+(140 if disc else 20)); d=''
    if disc: d=f'<circle cx="55" cy="60" r="44" fill="{col}"/><circle cx="55" cy="60" r="44" fill="none" stroke="#fff" stroke-width="4"/>'+text_path_svg(name[0].upper(),'unbounded',46,55,77,'#fff')[0]
    png=cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 120">{d}{t}</svg>'.encode(),output_width=W*2,output_height=240)
    a=cv2.imdecode(np.frombuffer(png,np.uint8),-1).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a
if __name__=='__main__':
    rows=[]
    for c,b in(('w',(.6,.55,.5)),('b',(.93,.93,.93))):
        r=[]
        for t in 'rnbqkp':
            s=resting(t,c); r.append(s[...,:3]+np.array(b,np.float32)*(1-s[...,3:]))
        rows.append(np.hstack(r))
    r=[]
    for q,h in(('best',1),('good',0),('great',1),('brilliant',1),('mistake',0),('mate',1)):
        s=cv2.resize(badge(q,h),(SP,SP)); r.append(s[...,:3]+.5*(1-s[...,3:]))
    rows.append(np.hstack(r)); cv2.imwrite('/home/claude/probe/pieces.jpg',np.clip(cv2.resize(np.vstack(rows),None,fx=.6,fy=.6)*255,0,255))
