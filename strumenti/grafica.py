"""Immagini animate per la pagina GitHub: copertina 3D, partita, testate, percorso e simboli."""
import functools, http.server, io, math, os, re, subprocess, sys, threading
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import pieces as A
QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI); p = lambda *a: os.path.join(BASE, *a)
FONT = p('skill', 'clip-scacchi', 'scripts', 'fonts'); IT = str.maketrans('NBRQK', 'CATDR')
NOTTE, NERO, AVORIO, ARDESIA, CIELO, BLU, ROSSO = '#10121f', '#0c0d14', '#edebe8', '#3d4558', '#6fa8f5', '#1f55d6', '#d10f2a'
testo = lambda t, x, y, s, c, f='unbounded', a='middle': A.text_path_svg(t, f, s, x, y, c, a)[0]

def webp(dest, w, h, fps, q):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libwebp_anim', '-q:v', str(q), '-compression_level', '4', '-loop', '0', dest], stdin=subprocess.PIPE)

# ---------- copertina 3D ----------
def copertina():
    """Fotografa la scena del sito. Torna False se il browser non ha il 3D."""
    from playwright.sync_api import sync_playwright
    class M(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a): super().__init__(*a, directory=BASE)
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), M); threading.Thread(target=srv.serve_forever, daemon=True).start()
    loc = os.environ.get('THREE_LOCALE')
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(); g = b.new_page(viewport=dict(width=1200, height=600))
            if loc: g.route('**/cdn.jsdelivr.net/**', lambda r: r.fulfill(path=os.path.join(loc, r.request.url.split('three@0.170.0/')[1]), content_type='text/javascript'))
            g.goto(f'http://127.0.0.1:{srv.server_port}/strumenti/copertina.html'); g.wait_for_function('window.pronta||window.errore', timeout=120000)
            if g.evaluate('window.errore||null'): print('3D non disponibile:', g.evaluate('window.errore')); return False
            def scatta(pp, t, titolo=True, sx=-.2):
                g.evaluate('([p,t,k,s])=>new Promise(r=>{foto(p,t,k,s);requestAnimationFrame(()=>{foto(p,t,k,s);requestAnimationFrame(r)})})', [pp, t, titolo, sx]); return Image.open(io.BytesIO(g.screenshot(type='png'))).convert('RGB')
            # ritmo: attesa, colpo, tempo rallentato, il Re si rompe, scacco matto
            CH = [(0, 4.13), (1.5, 4.40), (1.75, 4.5), (3.3, 4.655), (3.6, 4.7), (4.9, 4.80), (5.6, 4.86), (6.9, 5.02), (8.6, 5.3)]; FPS = 18
            def punto(t):
                for (a, x), (c, y) in zip(CH, CH[1:]):
                    if t <= c: return x + (y - x) * (t - a) / (c - a)
                return CH[-1][1]
            n = int(CH[-1][0] * FPS); ff = webp(p('media', 'copertina.webp'), 1200, 600, FPS, 76); primo = None
            for i in range(n):
                f = scatta(punto(i / FPS), i / FPS); primo = primo or f; k = (i - (n - 7)) / 7
                if k > 0: f = Image.blend(f, primo, k)
                ff.stdin.write(f.tobytes())
            ff.stdin.close(); assert ff.wait() == 0
            g.set_viewport_size(dict(width=1200, height=630)); scatta(4.56, 1).save(p('media', 'anteprima-social.jpg'), quality=88)
            g.set_viewport_size(dict(width=1280, height=800)); scatta(0, 0, False, -.1).save(p('media', 'scena.jpg'), quality=82)
            b.close(); return True
    finally: srv.shutdown()

# ---------- partita: video e mosse insieme ----------
def partita(video, dati):
    W, H, VW, FPS = 1000, 600, 480, 14; mosse = dati['mosse'][:12]; f = lambda s, n='unbounded': ImageFont.truetype(f'{FONT}/{n}.ttf', s)
    F, FN, L, X0, Y0 = f(27), f(25, 'montserrat'), 160, VW + 20, 120
    def pannello(ora):
        im = Image.new('RGB', (W - VW, H), NOTTE); d = ImageDraw.Draw(im)
        for y, nome, c in ((16, dati['bianco' if dati['basso'] == 'nero' else 'nero'], ROSSO), (62, dati[dati['basso']], BLU)):
            d.rectangle((20, y + 4, 44, y + 28), fill=c); d.text((58, y), nome, font=FN, fill='#fff')
        for i, m in enumerate(mosse):
            r, c = divmod(i, 3); x, y = 20 + c * L, Y0 + r * 115; chiara = (r + c) % 2 == 0; mio = m['lato'] == dati['basso']
            sf, tx = (AVORIO, NERO) if chiara else ('#4b546a', '#fff')
            if i == ora: sf, tx = (BLU if mio else ROSSO), '#fff'
            d.rectangle((x, y, x + L - 1, y + 114), fill=sf); d.text((x + L / 2, y + 57), m['san'].translate(IT), font=F, fill=tx, anchor='mm')
            if i <= ora:
                q = A.badge(m['q'], mio); q = Image.fromarray((np.clip(q[..., [2, 1, 0, 3]], 0, 1) * 255).astype(np.uint8)).resize((44, 44)); im.paste(q, (x + L - 48, y + 3), q)
        return im
    pan = {k: pannello(k) for k in range(-1, len(mosse))}; n = int(dati['durata'] * FPS)
    vid = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-an', '-vf', f'fps={FPS},scale={VW}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); ff = webp(p('media', 'partita.webp'), W, H, FPS, 64)
    for i in range(n):
        b = vid.stdout.read(VW * H * 3)
        if len(b) < VW * H * 3: break
        t = i / FPS; k = max([j for j, m in enumerate(mosse) if t >= m['t'] - .04], default=-1); o = Image.new('RGB', (W, H)); o.paste(Image.frombytes('RGB', (VW, H), b)); o.paste(pan[k], (VW, 0)); ff.stdin.write(o.tobytes())
    ff.stdin.close(); assert ff.wait() == 0; vid.terminate()

# ---------- disegni SVG animati ----------
def salva(nome, w, h, corpo, stile='', alt=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}"><style>{stile}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{corpo}</svg>'
    open(p('media', nome), 'w').write(re.sub(r'(\d+\.\d{4})\d+', r'\1', s))

def testata(nome, righe):
    """Titolo a caselle: ogni tanto un'onda le fa girare."""
    L, o, k, w = 92, '', 0, max(len(r) for r in righe) * 92
    for r, parola in enumerate(righe):
        C = [('#262d4b', '#9cc4fb'), (CIELO, NERO)] if r % 2 == 0 else [('#ffffff', NERO), ('#262d4b', '#ffffff')]
        for i, ch in enumerate(parola):
            if ch != ' ': o += f'<g transform="translate({i*L+L/2},{r*L+L/2})"><g class="t" style="animation-delay:{k*.07:.2f}s"><rect x="{-L/2}" y="{-L/2}" width="{L+.5}" height="{L}" fill="{C[i%2][0]}"/>{testo(ch,0,19,52,C[i%2][1])}</g></g>'
            k += 1
    salva(nome, 1000, len(righe) * L, o, '.t{animation:g 7s ease-in-out infinite}@keyframes g{0%,86%,100%{transform:none}93%{transform:scaleX(0)}}', ' '.join(righe).capitalize())

def tasto(nome, t, pieno):
    sf, tx = (BLU, '#fff') if pieno else ('#262d4b', '#fff')
    salva(nome, 330, 96, f'<rect width="330" height="96" fill="{sf}"/><rect y="88" width="330" height="8" fill="{CIELO}"/>{testo(t,165,56,34,tx,"montserrat")}', alt=t)

def faccia(k, c, x, y, s):
    """pezzo in vettoriale, stesso disegno dei video"""
    v = A._svg(k, c, 'full'); corpo = v[v.index('>') + 1:v.rindex('</svg>')]; u = f'{k}{c}{int(x)}'; corpo = corpo.replace('id="g"', f'id="g{u}"').replace('url(#g)', f'url(#g{u})').replace('id="c', f'id="c{u}').replace('url(#c', f'url(#c{u}')
    return f'<g transform="translate({x},{y}) scale({s/100})">{corpo}</g>'

def percorso():
    """Un Pedone attraversa quattro case: link, mosse, voti, video."""
    L, H, o = 250, 330, ''
    ic = [f'<g fill="none" stroke="currentColor" stroke-width="11" stroke-linecap="round"><path d="M-6 14l28-28M-20 2l-14 14a21 21 0 0 0 30 30l14-14M20-2l14-14a21 21 0 0 0-30-30L-10-32"/></g>',
          testo('e4', 0, 18, 50, 'currentColor'), testo('!!', 0, 24, 66, 'currentColor'), '<path d="M-28-36L38 0-28 36z" fill="currentColor"/>']
    for i, (a, b) in enumerate((('Link', 'chess.com o PGN'), ('Mosse', 'le ultime dodici'), ('Voti', 'li dà Stockfish'), ('Video', 'con gli effetti'))):
        sf, tx = (AVORIO, NERO) if i % 2 == 0 else (ARDESIA, '#ffffff')
        o += f'<rect x="{i*L}" width="{L+.5}" height="{H}" fill="{sf}"/><rect class="l" x="{i*L}" width="{L+.5}" height="{H}" fill="{CIELO}" style="animation-delay:{i*2-8:.1f}s"/><g transform="translate({i*L+L/2},175)" color="{tx}">{ic[i].replace("currentColor",tx)}</g>{testo(a,i*L+L/2,274,36,tx)}{testo(b,i*L+L/2,310,23,tx,"montserrat")}'
    T = [0, .17, .25, .42, .5, .67, .75, .93, 1]; X = [0, 0, L, L, 2 * L, 2 * L, 3 * L, 3 * L, 4 * L]; kt = ';'.join(map(str, T))
    ped = faccia('p', 'b', 75, 8, 100)
    o += f'<g>{ped}<animateTransform attributeName="transform" type="translate" dur="8s" repeatCount="indefinite" keyTimes="{kt}" values="{";".join(f"{x} 0" for x in X)}" calcMode="spline" keySplines="{";".join([".5 0 .2 1"]*8)}"/></g>'
    salva('percorso.svg', 4 * L, H, o, '.l{opacity:0;animation:l 8s infinite}@keyframes l{0%{opacity:0}3%{opacity:.9}17%{opacity:.5}25%,100%{opacity:0}}', 'Dal link alle mosse, ai voti, al video')

def simboli():
    V = [('best', 'Mossa migliore'), ('great', "L'unica giusta"), ('brilliant', 'Sacrificio riuscito'), ('good', 'Buona mossa'), ('inacc', 'Imprecisione'), ('mistake', 'Errore'), ('blunder', 'Errore grave'), ('mate', 'Scacco matto')]
    L, H, o = 250, 210, ''; G = {'best': f'<path d="{A.STAR}"/>', 'good': f'<path d="{A.THUMB}"/>'}; C = {'great': ('!', 46, 66), 'brilliant': ('!!', 40, 64), 'inacc': ('?!', 32, 62), 'mistake': ('?', 46, 66), 'blunder': ('??', 32, 62), 'mate': ('#', 42, 65)}
    for i, (q, t) in enumerate(V):
        r, c = divmod(i, 4); ch = (r + c) % 2 == 0; sf, tx = ('#ffffff', NERO) if ch else (ARDESIA, '#ffffff'); bg = '#f6a03a' if q in ('mistake', 'blunder') else '#f7d153' if q == 'inacc' else '#b9daf7'
        d = G.get(q) or testo(C[q][0], 50, C[q][2], C[q][1], '#15161b'); pp = t.split(' ', 1) if len(t) > 12 else [t]
        o += f'<g transform="translate({c*L},{r*H})"><rect width="{L+.5}" height="{H+.5}" fill="{sf}"/><g transform="translate(66,62)"><g class="b" style="animation-delay:{i*.35:.2f}s"><rect x="-43" y="-38" width="86" height="86" rx="6" opacity=".25"/><rect x="-43" y="-43" width="86" height="86" rx="6" fill="{bg}"/><g fill="#15161b" transform="translate(-50,-50)">{d}</g></g></g>' + ''.join(testo(x, 24, (180 if len(pp) == 1 else 153) + j * 32, 28, tx, 'montserrat', 'left') for j, x in enumerate(pp)) + '</g>'
    salva('simboli.svg', 4 * L, 2 * H, o, '.b{animation:b 6s cubic-bezier(.3,1.4,.5,1) infinite}@keyframes b{0%,88%,100%{transform:none}94%{transform:scaleY(0)}}', 'I simboli accanto ai pezzi')

def svg():
    testata('t-momenti.svg', ['MOMENTI']); testata('t-percorso.svg', ['COME', 'FUNZIONA']); testata('t-simboli.svg', ['SIMBOLI']); testata('t-prova.svg', ['PROVALA'])
    tasto('b-sito.svg', 'Apri il sito 3D', True); tasto('b-skill.svg', 'Scarica la skill', False); tasto('b-video.svg', 'Video con audio', False)
    percorso(); simboli()
