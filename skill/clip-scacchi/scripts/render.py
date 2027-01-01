import numpy as np, cv2, math, sys, json, chess, functools
import pieces as A
from pieces import SP,PAD
cv2.setNumThreads(1)
W,H,FPS=1080,1350,30
BEAT=60/129.2; T0=.25+2*BEAT          # griglia ritmica del video di riferimento
def c(h): return np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)/255
LIGHT,DARK=c('#edebe8'),c('#838b9b')
PAL={'h':dict(light=c('#86a4f8'),dark=c('#4350b4'),soft=c('#a9d2f5'),strong=c('#2f6af0'),glow=c('#4d86ff'),rgb=(.35,.6,1.)),
     'o':dict(light=c('#fb9a9c'),dark=c('#7a3a4c'),soft=c('#f0a0a2'),strong=c('#e8132f'),glow=c('#ff2b45'),rgb=(1.,.2,.28))}
BG=c('#10121f')
ss=lambda x:(lambda y:y*y*(3-2*y))(min(1,max(0,x)))
cl=lambda x,a=0,b=1:min(b,max(a,x))
def ease_out(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2
TITLES={'checkmated':('SCACCO','MATTO'),'resigned':('VITTORIA','PER RESA'),'timeout':('TEMPO','SCADUTO'),'abandoned':('VITTORIA',''),
 'stalemate':('STALLO',''),'agreed':('PATTA',''),'repetition':('PATTA',''),'insufficient':('PATTA',''),'50move':('PATTA',''),'timevsinsufficient':('PATTA','')}
class Clip:
    def __init__(s,game,start,an,ritmo=None):
        s.ritmo=ritmo; BEAT=s.beat=ritmo['battito'] if ritmo else globals()['BEAT']   # ritmo: tempi presi dalla canzone dell'utente
        s.g=game; b=chess.Board(start); s.an=an
        u=(game.get('user') or '').lower(); res=game['result']
        last=not b.turn if len(an)%2==0 else b.turn
        s.hero=chess.BLACK if u==game['black'].lower() else chess.WHITE if u==game['white'].lower() else (chess.BLACK if res=='0-1' else chess.WHITE)
        s.names=(game['white'],game['black']) if s.hero else (game['black'],game['white'])
        s.winner={'1-0':True,'0-1':False}.get(res)
        reason=[r for r in game.get('reason',[]) if r!='win']; r=reason[0] if reason else ('checkmated' if an and an[-1]['mate'] else 'agreed' if res=='1/2-1/2' else 'resigned')
        if an and an[-1]['mate']: r='checkmated'
        s.reason=r; s.title=TITLES.get(r,('FINE',''))
        if r in('resigned','abandoned') and s.winner is not None and s.winner!=s.hero: s.title=('PARTITA','PERSA')
        # stati
        s.types={}; st={}
        for sq,p in b.piece_map().items(): s.types[sq]=(p.symbol().lower(),'w' if p.color else 'b'); st[sq]=sq
        s.states=[dict(st)]; s.ev=[]; s.promo={}; t=T0; nid=100
        for i,a in enumerate(an):
            m=chess.Move.from_uci(a['uci']); side=b.turn; lastm=i==len(an)-1
            big=a['q'] in('brilliant','great','blunder') or a['mate']
            gap=2 if i==0 else (7 if a['mate'] else 4 if (a['q'] in('brilliant','great') or (lastm and len(an)>1)) else 2)
            if i and s.ev[-1]['big'] and not a['mate'] and gap==2: gap=3
            if i: t+=gap*BEAT
            if ritmo: gap=(ritmo['tempi'][i]-ritmo['tempi'][i-1])/BEAT if i else 2; t=ritmo['tempi'][i]   # una mossa a battito
            pid=st[m.from_square]; vs=None
            if b.is_en_passant(m): vs=chess.square(chess.square_file(m.to_square),chess.square_rank(m.from_square))
            elif b.is_capture(m): vs=m.to_square
            beams0=None
            e=dict(t=t,pick=t-(min(gap,6)*BEAT*(.52 if not ritmo or gap<3 else .8) if i else min(.9,t*.8)),m=m,side=side,k='h' if side==s.hero else 'o',pid=pid,victim=st.get(vs) if vs is not None else None,vs=vs,big=big,gap=gap,**{k:a[k] for k in('q','check','mate','san')})
            vt=s.types[st[vs]][0] if vs is not None else None
            e['pow']=1. if a['mate'] else .85 if big else {'q':.75,'r':.6,'n':.45,'b':.45,'p':.32}.get(vt,.0) if vt else (.2 if a['check'] else 0)
            if vs is not None: del st[vs]
            del st[m.from_square]; st[m.to_square]=pid
            if b.is_castling(m):
                r0,r1={chess.G1:(7,5),chess.C1:(0,3),chess.G8:(63,61),chess.C8:(56,59)}[m.to_square]
                e['rook']=(st[r0],r0,r1); st[r1]=st.pop(r0)
            if m.promotion: e['promo']=chess.piece_symbol(m.promotion); s.promo[pid]=(t,e['promo'])
            b.push(m); e['king']=b.king(not side)
            e['beams']=s._beams(b,side)
            s.ev.append(e); s.states.append(dict(st))
        s.b=b; L=s.ev[-1]; s.tl=L['t']
        # finale
        s.loser_king=None
        if s.winner is not None:
            q=b.king(not s.winner); s.loser_king=(q,st[q])
        s.t_sh=s.tl+(4 if L['mate'] else 3)*BEAT if s.loser_king else None
        s.t_title=(s.t_sh or s.tl)+2*BEAT
        s.end=s.t_title+6*BEAT
        if ritmo: s.t_sh=ritmo['rottura'] if s.loser_king else None; s.t_title=ritmo['titolo']; s.end=ritmo['fine']
        s.polso=np.array([b for b in ritmo['battiti'] if b<s.end]) if ritmo else None; s.fk='h' if s.winner in(None,s.hero) else 'o'
        s._camera()
        s.labels=(A.label(s.names[1],True,'#c43c52'),A.label('@'+s.names[0],False,''))
        s.noise=s._noise()
    def _noise(s):
        r=np.random.default_rng(5); n=1024; yy,xx=np.mgrid[0:n,0:n]-n/2; a=np.arctan2(yy,xx); d=np.hypot(yy,xx)/(n/2)
        v=np.zeros((n,n),np.float32)
        for _ in range(26):
            p,w,k=r.uniform(-np.pi,np.pi),r.uniform(.012,.07),r.uniform(.25,1); dd=np.angle(np.exp(1j*(a-p))); v+=k*np.exp(-(dd/w)**2)
        v*=np.clip(1-d,0,1)**1.3*np.clip(d*8,0,1); return v.astype(np.float32)
    def _beams(s,b,side):
        """linee dei pezzi a lungo raggio di `side` che puntano alla zona del re avversario"""
        k=b.king(not side); z=set(chess.SquareSet(chess.BB_KING_ATTACKS[k]))|{k}; o=[]
        for sq,p in b.piece_map().items():
            if p.color!=side or p.piece_type not in(3,4,5): continue
            dirs=([(1,1),(1,-1),(-1,1),(-1,-1)] if p.piece_type!=4 else [])+([(1,0),(-1,0),(0,1),(0,-1)] if p.piece_type!=3 else [])
            f,r=chess.square_file(sq),chess.square_rank(sq)
            for dx,dy in dirs:
                x,y=f,r;n=0;hit=None
                while 0<=x+dx<8 and 0<=y+dy<8:
                    x+=dx;y+=dy;n+=1; q=chess.square(x,y)
                    if q in z: hit=q
                    if b.piece_at(q): break
                if hit is not None and n>=2: o.append((sq,hit))
        return o[:3]
    def xy(s,sq):
        f,r=chess.square_file(sq),chess.square_rank(sq)
        return np.array((f+.5,7.5-r) if s.hero else (7.5-f,r+.5),float)
    def _camera(s):
        n=int((s.end+.5)*240); tg=np.zeros((n,4)); T=np.arange(n)/240; rs=np.random.default_rng(len(s.ev)*7+3)
        keys=[(-9,s._tg(s.ev[0],0,1.))]
        for i,e in enumerate(s.ev):
            sg=1 if i%2 else -1
            if e['mate'] or (e is s.ev[-1]): keys.append((e['pick']-.1,s._tg(e,sg,1.02,pre=True)))
            elif e['big']: keys.append((e['pick'],s._tg(e,sg,1.,pre=True)))
            keys.append((e['t']-.13,s._tg(e,sg,1.2 if e['pow']>=.3 else 1.)))
            keys.append((e['t']+.3,s._tg(e,sg*.6,1.02 if not e['big'] else 1.08)))
        if s.t_sh:
            k=s.xy(s.loser_king[0]); keys+=[(s.t_sh-.12,np.array([k[0]*.75+1,k[1]*.75+1,262,-5])),(s.t_sh+.5,np.array([(k[0]+4)/2,(k[1]+4)/2,170,2.]))]
        keys.append((s.t_title-.2,np.array([4,4.05,121,-1.2])))
        for a,k in keys: tg[T>=a]=k
        p=tg[0].copy(); v=np.zeros(4); out=np.zeros((n,4)); w=np.array([13,13,11,9.]); dt=1/240; kick=np.zeros(4)
        imp={int(e['t']*240):e for e in s.ev}
        for i in range(n):
            e=imp.get(i)
            if e: v+=np.array([rs.normal()*3,2.5,150,rs.choice([-1,1])*42])*(.25+e['pow'])
            if s.t_sh and i==int(s.t_sh*240): v+=np.array([2,-3,260,70])
            a=w*w*(tg[i]-p)-2*.78*w*v; v+=a*dt; p=p+v*dt; out[i]=p
        drift=np.zeros(n)
        for j,e in enumerate(s.ev):
            nx=s.ev[j+1]['t'] if j+1<len(s.ev) else s.end
            q=(T>=e['t'])&(T<nx); drift[q]=(T[q]-e['t'])
        out[:,2]*=1+.02*np.minimum(drift,3); out[:,3]+=.8*np.sin(T*1.3); out[:,0]+=.05*np.sin(T*1.7); out[:,1]+=.05*np.cos(T*1.4)
        s.cam=out
    def _tg(s,e,sg,z,pre=False):
        a,b=s.xy(e['m'].from_square),s.xy(e['m'].to_square); d=np.abs(a-b).max()
        m=(a+b)/2 if pre else a*.3+b*.7
        if pre and e['mate']:
            k=s.xy(e['king']); Q=np.stack([a+(0,.55),a,b,k]); lo,hi=Q.min(0),Q.max(0); zoom=cl(min(W/(hi[0]-lo[0]+2.3),H/(hi[1]-lo[1]+2.6)),118,215); m=(lo+hi)/2; return np.array([m[0],m[1],zoom,sg*3.2])
        if e['check']: k=s.xy(e['king']); m=(b+k)/2; d=max(d,np.abs(b-k).max()+.6)
        zoom=min(212-16*max(0,d-2),W/(d+2.2)) if d>2 else 205
        zoom=max(zoom,138)*z; hw,hh=W/2/zoom,H/2/zoom
        cx=cl(m[0],min(4,hw-.7),max(4,8.7-hw)); cy=cl(m[1],min(4,hh-1.1),max(4,9.-hh))
        return np.array([cx,cy,zoom,sg*3.2])
    def hom(s,t):
        x=cl(t*240,0,len(s.cam)-1.001); i=int(x); cx,cy,z,r=s.cam[i]*(1-x+i)+s.cam[i+1]*(x-i); r=math.radians(r)
        if s.polso is not None:   # la camera pulsa a tempo, piu' forte dopo lo stacco
            j=np.searchsorted(s.polso,t,'right')-1
            if j>=0: z*=1+(.040 if t>=s.tl-.01 else .016)*math.exp(-(t-s.polso[j])*8)
        q,w=math.cos(r)*z,math.sin(r)*z
        R=np.array([[q,-w,-q*cx+w*cy],[w,q,-w*cx-q*cy],[0,0,1.]])
        per=np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]])@np.array([[1,0,0],[0,1,0],[.00006*math.sin(t*.9),-.00007+.00005*math.cos(t*.7),1.]])
        return per@R,z
    # ---- disegno ----
    def spr(s,im,sp,Hm,x,y,sc=1,rot=0,sy=1,sx=1,size=1+2*PAD,br=1.,al=1.,add=False):
        h,w=sp.shape[:2]; k=size/w*sc; ca,sa=math.cos(rot),math.sin(rot)
        T=np.array([[ca*k*sx,-sa*k*sy,x-ca*k*sx*w/2+sa*k*sy*h/2],[sa*k*sx,ca*k*sy,y-sa*k*sx*w/2-ca*k*sy*h/2],[0,0,1.]])
        M=Hm@T; P=M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]); X,Y=P[0]/P[2],P[1]/P[2]
        x0,x1,y0,y1=max(0,int(X.min())),min(W,int(X.max())+2),max(0,int(Y.min())),min(H,int(Y.max())+2)
        if x1-x0<2 or y1-y0<2: return
        o=cv2.warpPerspective(sp,np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if k*w*150<w*.5 else cv2.INTER_LINEAR)
        R=im[y0:y1,x0:x1]; a=o[...,3:]*al
        if add: R+=o[...,:3]*al
        else: R*=1-a; R+=o[...,:3]*(al*br)
    def sub(s,t):
        E=s.ev; Hm,z=s.hom(t); n=sum(e['t']<=t for e in E); act=E[n] if n<len(E) and t>=E[n]['pick'] else None
        prev=E[n-1] if n else None; st=s.states[n]
        # tensione: scurisce la scena
        ten=0.
        for e in E:
            if e['pick']<=t<e['t'] and (e['mate'] or e['big'] or e is E[-1]): ten=max(ten,ss((t-e['pick'])/.5)*((.62 if s.types[e['pid']][1]=='w' else .42) if e['mate'] else .35))
        # due texture: neutra e tinta
        Q=128; col=np.empty((8,8,3),np.float32); par=np.add.outer(np.arange(8),np.arange(8))%2
        col[par==0]=LIGHT; col[par==1]=DARK
        # tinta evento
        tk=None;tm=0;tr=0;tc=None
        for e in E[:n]:
            a=t-e['t']; pw=e['pow']; dur=(.55+1.5*pw) if not e['mate'] else 99
            if pw>0 and a<dur:
                tk=e['k']; tc=s.xy(e['m'].to_square); tr=1.2+a*26*(.3+pw); tm=(1 if e['victim'] is not None or e['big'] else .22)*cl(.25+pw*1.3)*(1-ss((a-dur*.45)/(dur*.55)))
        if s.t_title and t>s.t_title-.3 and tk: tm*=1-.75*ss((t-s.t_title+.3)/.6)
        col2=col.copy()
        if tk:
            l=(col.mean(-1)-DARK.mean())/(LIGHT.mean()-DARK.mean()); col2=PAL[tk]['dark']+(PAL[tk]['light']-PAL[tk]['dark'])*l[...,None]
        def hl(sq,k,strong,a):
            x,y=(s.xy(sq)-.5).astype(int); c1=PAL[k]['strong' if strong else 'soft']
            for C in(col,col2): C[y,x]=C[y,x]*(1-a)+c1*a
        for j,e in enumerate(E[:n]):
            age=n-1-j; f=1. if age==0 else .0
            if age==1: f=1-ss((t-prev['t'])/.35)
            key=e['k']=='h' and e['q'] in('great','brilliant','mate') or e['vs'] is not None
            if f>0: hl(e['m'].from_square,e['k'],False,.6*f); hl(e['m'].to_square,e['k'],key,(.92 if key else .8)*f)
        if prev and n-1<len(E):
            kq=prev['king']
            if prev['check'] and not(s.t_sh and t>=s.t_sh): hl(kq,'o' if prev['k']=='o' else 'o',True,.9*ss((t-prev['t'])/.15))
        if act:
            a=ss((t-act['pick'])/.25); hl(act['m'].from_square,act['k'],False,.75*a)
            if act['vs'] is not None: hl(act['vs'],act['k'],True,(.35+.55*ss((t-act['pick'])/max(.2,act['t']-act['pick'])))*a)
            if act['mate']: hl(act['king'],'o',True,.85*a)
        if s.t_sh and t>=s.t_sh: hl(s.loser_king[0],s.fk,False,1.)
        elif s.loser_king and t>s.tl and not E[-1]['mate']: hl(s.loser_king[0],'o' if s.fk=='h' else 'o',True,.85*ss((t-s.tl-.4)/.4))
        # linea luminosa del matto
        fin=E[-1]; glass=[]
        if fin['mate'] and t>=fin['t']:
            p,q=s.xy(fin['m'].from_square),s.xy(fin['m'].to_square); d=q-p; m=np.abs(d).max()
            if d[0]==0 or d[1]==0 or abs(d[0])==abs(d[1]):
                glass=[(p+d/m*i,i) for i in range(int(m)+1)]
                ug=ss((t-fin['t'])/.12)
                for g,i in glass: 
                    x,y=(g-.5).astype(int)
                    for C in(col,col2): C[y,x]=C[y,x]*(1-.75*ug)+(c('#a8d4ff') if s.fk=='h' else c('#ffc0c4'))*.75*ug
        Mt=Hm@np.array([[1/Q,0,0],[0,1/Q,0],[0,0,1.]])
        up=lambda C:cv2.warpPerspective(cv2.resize(C,(8*Q,8*Q),interpolation=cv2.INTER_NEAREST),Mt,(W,H),flags=cv2.INTER_LINEAR)
        mk=cv2.warpPerspective(s._ones(Q),Mt,(W,H),flags=cv2.INTER_LINEAR)[...,None]
        im=up(col)
        # mappe coordinate scacchiera a bassa risoluzione
        lw,lh=W//8,H//8; Hi=np.linalg.inv(Hm); gx,gy=s._grid(lw,lh); D=Hi@np.stack([gx,gy,np.ones_like(gx)]); U,V=D[0]/D[2],D[1]/D[2]
        big=lambda m:cv2.resize(m.reshape(lh,lw).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
        if tk and tm>.01:
            r=np.hypot(U-tc[0],V-tc[1]); m=big(np.clip((tr-r)/1.6,0,1)*tm); im=im*(1-m)+up(col2)*m
        lit=1-ten*1.0
        # sfondo
        bgm=BG*(1-.35*ten)*(1+.5*np.clip(1-np.hypot(gx-W/2,gy-H*.3)/900,0,1))[:,None]
        bgim=cv2.resize(bgm.reshape(lh,lw,3).astype(np.float32),(W,H))
        if tk and tm>.01: bgim=bgim+PAL[tk]['glow']*.30*tm*big(np.exp(-np.hypot(U-tc[0],V-tc[1])/3.2))
        light=big(1.02-.10*np.clip(np.hypot(gx-W*.42,gy-H*.4)/850,0,1)**1.6)
        im=im*(light*lit+(1-lit)*.0)*mk+bgim*(1-mk)
        if tk and tm>.01:   # bagliore sulla casella d'arrivo
            a=t-(prev['t'] if prev else 0); im+=PAL[tk]['glow']*mk*big(np.exp(-(np.hypot(U-tc[0],V-tc[1])/1.1)**2)*.55*tm*math.exp(-a*2.2))
        # intestazioni
        L=s.labels
        for lb,y in((L[0],-.62),(L[1],8.52)):
            hh=.72 if y<0 else .5; s.spr(im,lb,Hm,4,y,size=hh*lb.shape[1]/240,br=1-.3*ten)
        fx=np.zeros((H//2,W//2,3),np.float32); fu=np.zeros_like(fx); S2=np.diag([.5,.5,1.])@Hm
        def pt(p): q=S2@np.array([p[0],p[1],1.]); return (q[0]/q[2],q[1]/q[2])
        def line(p,q,w,colr,a):
            p,q=np.array(pt(p)),np.array(pt(q)); cv2.line(fu,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),tuple(float(v) for v in np.array(colr)*a),max(1,int(round(w*z/2))),cv2.LINE_AA,4)
        # vetro
        for g,i in glass:
            al=ss((t-fin['t']-i*.012)/.1)*(1-.45*ss((t-s.t_title)/.5)); s.spr(im,A.glass(s.fk=='h',i),Hm,g[0],g[1],size=1,al=al); s.spr(im,A.glass(s.fk=='h',i),Hm,g[0],g[1],size=1,al=.25*al,add=True)
        # fasci
        src=[]
        if prev and n>=2:
            crit=(n>=len(E)-3) or prev['big'] or (prev['k']=='h' and prev['q']=='best')
            if crit: src=[(o,1.) for o in prev['beams']]
            if n>=2 and prev['k']!=s.fk and n>=len(E)-3: src=[(o,1.) for o in E[n-2]['beams']]
        col_of=lambda sq:'h' if (st.get(sq) is not None and (s.types[st[sq]][1]=='w')==s.hero) else 'o'
        if not(fin['mate'] and t>=fin['t']):
            for (a,b),al in src[:3]:
                if st.get(a) is None or (act and act['m'].from_square==a): continue
                k=col_of(a); p,q=s.xy(a),s.xy(b); g=ease_out((t-prev['t']-.1)/.35); q=p+(q-p)*g; u=(q-p)/max(1e-6,np.hypot(*(q-p))); p=p+u*.45; 
                G=PAL[k]['glow']; fl=.85+.15*math.sin(t*37+a)
                line(p,q,.20,G,.30*fl); line(p,q,.11,G,.55*fl); line(p,q,.035,G*.35+.65,.8*fl)
                m=p+(q-p)*((t*1.6+a*.37)%1); line(m-u*.35,m+u*.35,.06,G*.4+.6,.5)
                cv2.circle(fu,tuple(int(v) for v in pt(q)),int(.07*z/2),tuple(float(v) for v in G*.4+.5),-1,cv2.LINE_AA)
        def bloom(im,fx,a,b,cc):
            g1=cv2.GaussianBlur(cv2.resize(fx,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5); g2=cv2.GaussianBlur(cv2.resize(fx,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),1.8)
            F=np.clip(cv2.resize(fx,(W,H))*a+cv2.resize(g1,(W,H))*b+cv2.resize(g2,(W,H))*cc,0,1); return 1-(1-np.clip(im,0,1))*(1-F)
        if fu.any(): im=bloom(im,fu,.6,2.2,.7)
        # raggi di luce
        ray=0
        if prev and prev['pow']>=.3:
            a=t-prev['t']; ray=prev['pow']*(math.exp(-a*1.7) if not prev['mate'] else .45+.55*math.exp(-a*1.5)); rc=s.xy(prev['m'].to_square); rk=prev['k']
        if s.t_sh and t>s.t_sh: ray=max(ray,.9*math.exp(-(t-s.t_sh)*1.5)); rc=s.xy(s.loser_king[0]); rk=s.fk
        if ray>.02:
            p=pt(rc); R=min(7.,3.+6*ray)*z/2; k=2*R/1024; th=t*.12; M=np.float32([[k*math.cos(th),-k*math.sin(th),0],[k*math.sin(th),k*math.cos(th),0]]); M[:,2]=np.array(p)-M[:,:2]@np.array([512,512])
            fx+=cv2.warpAffine(s.noise,M,(W//2,H//2))[...,None]*(PAL[rk]['glow']*.75+.15)*ray*.62
        # pezzi
        lifted=[]; fade_mode=ten
        imp={act['pid']} if act else set()
        if act and act['victim']: imp.add(act['victim'])
        for (a,b),_ in src: imp.add(st.get(a))
        if act and act['mate']: imp.add(st[act['king']])
        order=sorted(st.items(),key=lambda q:s.xy(q[0])[1])
        for sq,pid in order:
            ty,co=s.types[pid]; x,y=s.xy(sq)
            if pid in s.promo and t>=s.promo[pid][0]: ty=s.promo[pid][1]
            if act and pid==act['pid']: lifted.append((pid,ty,co)); continue
            if s.t_sh and s.loser_king[1]==pid:
                if t>=s.t_sh: continue
                w=s.t_sh-t
                if w<.9: x+=.018*math.sin(t*95)*(1-w/.9); 
                if w<.3: 
                    s.spr(im,A.resting(ty,co),Hm,x,y); fl=(math.sin(t*60)>0)*.8+.2*(1-w/.3); m=A.mask(ty); sp=np.dstack([m,m,m,m*0]); s.spr(im,sp,Hm,x,y,al=.65*fl,add=True); continue
            sc=1.; rot=0
            if prev and pid==prev['pid']:
                a=t-prev['t']; sc=1+.16*math.exp(-a*11)*math.cos(a*26); rot=.10*math.exp(-a*8)*math.sin(a*30)
            elif prev and prev['pow']>.3:     # contraccolpo sui pezzi vicini
                a=t-prev['t']; d=np.hypot(*(s.xy(prev['m'].to_square)-(x,y))); q=prev['pow']*math.exp(-a*6)*math.exp(-d*.45); rot=.16*q*math.sin(a*28-d*1.5)
            if act and act.get('rook') and pid==act['rook'][0]:
                u=ss((t-act['t']+.2)/.2); x,y=s.xy(act['rook'][1])*(1-u)+s.xy(act['rook'][2])*u
            s.spr(im,A.resting(ty,co),Hm,x,y,sc,rot,br=1 if pid in imp else 1-.55*fade_mode)
        # badge
        if prev and not(s.t_title and t>s.t_title-.25 and not prev['mate']):
            a=t-prev['t']-.06; f=back(a/.26); f*=1 if not act or act['t']-t>.12 else max(.02,(act['t']-t)/.12)
            if a>0 and f>.02:
                p=s.xy(prev['m'].to_square)+(.47,-.47); 
                if p[0]>7.9: p[0]-=.94
                hero=prev['k']=='h'; bd=A.badge(prev['q'],hero); gl=PAL['h']['glow'] if hero else np.array([.9,.95,1.]); 
                if prev['q'] in('mistake','blunder'): gl=c('#ff9a2e')
                zz=.46 if prev['big'] else .42
                cv2.circle(fx,tuple(int(v) for v in pt(p)),int(.19*z/2),tuple(float(v) for v in gl*(.40+.9*math.exp(-a*5))*min(1,f)),-1,cv2.LINE_AA)
                s._badge=(bd,p,zz,f)
            else: s._badge=None
        else: s._badge=None
        im=bloom(im,fx,.75,1.5,.6)
        if s._badge: bd,p,zz,f=s._badge; s.spr(im,bd,Hm,p[0],p[1],size=zz,sy=max(.03,min(f,1.12)),rot=.05+.25*(1-min(1,f)))
        # frecce
        def arrow(p,q,k,g,al=1.):
            d=q-p; L=np.hypot(*d); u=d/L; nn=np.array([-u[1],u[0]]); p=p+u*.35; L=(L-.35-.42)*g
            if L<.5: return
            tip=p+u*L; hb=tip-u*.62; pts=[p+nn*.05,hb+nn*.15,hb-u*.08+nn*.36,tip,hb-u*.08-nn*.36,hb-nn*.15,p-nn*.05]
            P=np.array([(Hm@np.array([v[0],v[1],1.])) for v in pts]); P=(P[:,:2]/P[:,2:]); I=(P*16).astype(np.int32)
            x0,y0=np.maximum(P.min(0)-30,0).astype(int); x1,y1=np.minimum(P.max(0)+30,(W,H)).astype(int)
            if x1<=x0 or y1<=y0: return
            m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[I],1.,cv2.LINE_AA,4); e=np.zeros((H,W),np.float32); cv2.polylines(e,[I],True,1.,3,cv2.LINE_AA,4)
            R=im[y0:y1,x0:x1]; m=m[y0:y1,x0:x1,None]; e=e[y0:y1,x0:x1]; ge=cv2.GaussianBlur(e,(0,0),9)[...,None]*3.5; cc=PAL[k]['strong']
            R*=1-m*.78*al; R+=cc*m*.78*al; R+=PAL[k]['glow']*ge*.8*al; R+=(np.array([1,.97,.95],np.float32)*e[...,None]*.85*al)
        if prev and prev['check'] and not prev['mate']:
            a=t-prev['t']; g=ease_out((a-.12)/.28); al=1-ss((a-s.beat*2)/.3) 
            if al>0: arrow(s.xy(prev['m'].to_square),s.xy(prev['king']),prev['k'],g,al)
        if act and act['mate']:
            u=(act['t']-t)/(act['t']-act['pick']); g=ease_out((.95-u)/.25); arrow(s.xy(act['m'].from_square),s.xy(act['m'].to_square),act['k'],g,.85*ss((u-.06)/.08))
        if fin['mate'] and t>fin['t']+.15:
            arrow(s.xy(fin['m'].from_square),s.xy(fin['m'].to_square),fin['k'],ease_out((t-fin['t']-.15)/.3),1-ss((t-(s.t_sh or 1e9)-.3)/.3))
        # pezzo in volo
        for pid,ty,co in lifted:
            e=act; fly=.13 if not e['mate'] else .17; a,b=s.xy(e['m'].from_square),s.xy(e['m'].to_square); tt=t-e['pick']; h=back(tt/.3)*.8 if tt<.3 else .8
            d=b-a; L=np.hypot(*d); f=cl((t-e['t']+fly)/fly); f=f*f*(3-2*f)*.4+f**2*.6; w0=cl((t-e['t']+fly+.16)/.16)
            if e['mate']: h*=1.25
            pre=-.16*ss(w0)*(1-f); pos=a+d*f+d/L*pre; h=h*(1-f**3)
            rot=.07*math.sin(tt*5)*h+.35*np.sign(d[0] if d[0] else 1)*math.sin(f*math.pi)*(1.5 if e['mate'] else 1)+.10*w0*(1-f)*-np.sign(d[0] if d[0] else 1)
            sh=pos+np.array([.20,-.62])*h; lp=pos+np.array([-.05,.34])*h
            s.spr(im,A.soft(ty,min(3,int(h*3.2))),Hm,sh[0],sh[1],1+.1*h,rot,al=.42*(1-.25*h))
            s.spr(im,A.piece(ty,co),Hm,lp[0],lp[1],1+.34*h,rot)
            if e['k']=='h' or e['vs'] is not None or e['big']: s.spr(im,A.rim(ty,PAL[e['k']]['rgb']),Hm,lp[0],lp[1],1+.34*h,rot,al=.9*h,add=True)
        # frammenti
        def burst(t0,ty,co,p,dirv,seed,pw,life=1.25):
            a=t-t0
            if not 0<=a<life: return
            r=np.random.default_rng(seed); tau=(1-math.exp(-a*3.4))/3.4
            for i,(sp,ce,u) in enumerate(A.shards(ty,co,seed,15)):
                ce=np.array(ce); v=ce*r.uniform(4,8)*(1+pw)+r.normal(0,1.7,2)+dirv*r.uniform(1.,5.)*(.7+pw); q=p+ce+v*tau+np.array([0,1.2])*a*a*.9
                w1,w2=r.uniform(-13,13),r.uniform(4,15); sc=r.uniform(1.,1.6)*(1+1.0*tau)*(1-ss((a-life*.55)/(life*.45)))
                if sc<.05: continue
                s.spr(im,sp,Hm,q[0]+.1,q[1]-.12,sc,w1*tau*1.6,size=u*sp.shape[1],sy=max(.15,abs(math.cos(w2*tau))),br=0,al=.22)
                s.spr(im,sp,Hm,q[0],q[1],sc,w1*tau*1.6,size=u*sp.shape[1],sy=max(.15,abs(math.cos(w2*tau))),br=.82+.3*abs(math.sin(w2*tau)))
            for i in range(34):
                an,sp0=r.uniform(0,6.28),r.uniform(1,7)*(1+pw); q=p+np.array([math.cos(an),math.sin(an)])*sp0*tau+dirv*.6*tau; f=Hm@np.array([q[0],q[1],1.]); al=(1-a/life)**2
                X,Y=f[0]/f[2],f[1]/f[2]
                if 2<X<W-3 and 2<Y<H-3: cv2.circle(im,(int(X),int(Y)),int(r.integers(1,4)),tuple(float(v) for v in im[int(Y),int(X)]*(1-al)+al),-1,cv2.LINE_AA)
        for j,e in enumerate(E[:n]):
            if e['victim'] is not None and t-e['t']<1.3:
                d=s.xy(e['m'].to_square)-s.xy(e['m'].from_square); ty,co=s.types[e['victim']]
                if e['victim'] in s.promo: ty=s.promo[e['victim']][1]
                burst(e['t'],ty,co,s.xy(e['vs']),d/np.hypot(*d),j+11,e['pow'])
        if s.t_sh and t>=s.t_sh:
            ty,co=s.types[s.loser_king[1]]; burst(s.t_sh,ty,co,s.xy(s.loser_king[0]),np.array([0,.6]),77,1.,2.2)
        # titolo a caselle
        if t>=s.t_title:
            occ=lambda r:sum(1 for q in st if int(s.xy(q)[1])==r)+(0 if 2<=r<=5 else .6); two=bool(s.title[1]); rows=min(range(1,6),key=lambda r:(occ(r)+(occ(r+1) if two else 0),abs(r-3)))
            T=[('#0c0d14','#6fa8f5') if s.fk=='h' else ('#0c0d14','#f0606c'),('#ffffff','#0c0d14')]; k=0
            for ri,w in enumerate(s.title):
                x0=(8-len(w))//2
                for i,ch in enumerate(w):
                    a=(t-s.t_title-k*.062)/.2; k+=1
                    if ch==' ' or a<=0: continue
                    bg=T[ri][i%2]; fg=T[ri][1-i%2]; s.spr(im,A.tile(ch,bg,fg),Hm,x0+i+.5,rows+ri+.5,size=1,sx=max(.03,back(a)),br=1+.5*(1-cl(a/2.2)))
        return im
    @functools.lru_cache(None)
    def _ones(s,Q): return np.ones((8*Q,8*Q),np.float32)
    @functools.lru_cache(None)
    def _grid(s,lw,lh):
        y,x=np.mgrid[0:lh,0:lw]; return ((x+.5)*W/lw).ravel(),((y+.5)*H/lh).ravel()
    def post(s,im,t):
        # onda d'urto + aberrazione cromatica
        hit=[(e['t'],s.xy(e['m'].to_square),e['pow']) for e in s.ev if e['pow']>=.3 and 0<=t-e['t']<.6]
        if s.t_sh and 0<=t-s.t_sh<.6: hit.append((s.t_sh,s.xy(s.loser_king[0]),1.))
        for t0,p,pw in hit:
            a=t-t0; Hm,z=s.hom(t); q=Hm@np.array([p[0],p[1],1.]); cx,cy=q[0]/q[2],q[1]/q[2]; lw,lh=W//8,H//8; gx,gy=s._grid(lw,lh); r=np.hypot(gx-cx,gy-cy)+1e-3
            amp=34*pw*math.exp(-a*7.5); w=np.sin(r/120-a*26)*np.exp(-r/650)*np.clip(r/80,0,1)*amp
            mx=cv2.resize((gx+(gx-cx)/r*w).reshape(lh,lw).astype(np.float32),(W,H)); my=cv2.resize((gy+(gy-cy)/r*w).reshape(lh,lw).astype(np.float32),(W,H))
            ca=5*pw*math.exp(-a*9); ch=[cv2.remap(im[...,k],mx+o*ca,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for k,o in((0,-1),(1,0),(2,1))]; im=np.dstack(ch)
            fl=.42*pw*math.exp(-a*16); im=im*(1-fl)+fl
        return im
    def frame(s,i):
        t=i/FPS
        def motion(t):
            a,b=s.cam[int(cl(t*240,0,len(s.cam)-1))],s.cam[int(cl(t*240+4,0,len(s.cam)-1))]; return max(np.hypot(*(a-b)[:2])*a[2],abs(a[2]-b[2])*3,abs(a[3]-b[3])*12)
        m=motion(t); fl=any(-.15<t-e['t']<.03 for e in s.ev); sh=any(0<=t-e['t']<.35 for e in s.ev if e['victim'] is not None) or (s.t_sh and 0<=t-s.t_sh<.4)
        px=max([0]+[np.hypot(*(s.xy(e['m'].to_square)-s.xy(e['m'].from_square)))*200/(.13*FPS)*.62*1.5 for e in s.ev if -.16<t-e['t']<.03])
        n=int(cl(max(px/13,m*.62*(240/4)/FPS/9 if m>2 else 1,6 if sh else 1),1,18))
        acc=0
        land=[e['t'] for e in s.ev]
        for k in range(n):
            tt=t+(k/n)*.62/FPS; acc=acc+s.sub(tt)
        im=np.clip(acc/n,0,1); step=m*.62*(240/4)/FPS/n
        if step>5: im=cv2.GaussianBlur(im,(0,0),min(7,step/3.2))
        im=s.post(im,t)
        y,x=s._vig(); im=im*y
        f=ss((t-(s.end-.35))/.35)
        if f>0: im=im*(1-f)+np.array([1,1,1],np.float32)*f
        f0=ss(t/.25); 
        if f0<1: im=im*f0+(1-f0)
        return (np.clip(im,0,1)*255+.5).astype(np.uint8)
    @functools.lru_cache(None)
    def _vig(s):
        y,x=np.mgrid[0:H,0:W]; r=np.hypot((x-W/2)/(W*.75),(y-H/2)/(H*.72)); return (1-.22*np.clip(r-.35,0,1)**1.5)[...,None].astype(np.float32),None
