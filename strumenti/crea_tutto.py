"""Da esempi/partita.pgn a tutto il resto: video, mosse.json, grafica della pagina, skill."""
import glob, importlib.util, json, os, subprocess, sys, tempfile, zipfile
QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI)
SK = os.path.join(BASE, 'skill', 'clip-scacchi'); MOT = os.path.join(SK, 'scripts')
sys.path[:0] = [MOT, QUI]; sys.dont_write_bytecode = True
# librerie in piu' rispetto al file dell'automazione
for mod in ('scipy', 'playwright'):
    if importlib.util.find_spec(mod) is None:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', mod], check=True)
        if mod == 'playwright': subprocess.run([sys.executable, '-m', 'playwright', 'install', '--with-deps', 'chromium'], check=False)
import cv2, numpy as np
import fetch, analyze, render, pieces as A, grafica
GIOCATORE = os.environ.get('GIOCATORE') or None
p = lambda *a: os.path.join(BASE, *a)
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)

def main():
    os.makedirs(p('media'), exist_ok=True); tmp = tempfile.mkdtemp(); pgn = p('esempi', 'partita.pgn')
    subprocess.run([sys.executable, 'make.py', pgn, '--out', tmp] + (['--user', GIOCATORE] if GIOCATORE else []), cwd=MOT, check=True)
    V = glob.glob(f'{tmp}/scacchi_*.mp4')[0]
    ff('-i', V, '-c:v', 'libx264', '-preset', 'slow', '-crf', 22, '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', p('esempi', 'video.mp4'))
    # tempi di ogni mossa: il sito li usa per seguire il video
    g = fetch.from_pgn(open(pgn).read(), GIOCATORE); st, an = analyze.analyze(g, 12); C = render.Clip(g, st, an); E = C.ev
    dati = dict(bianco=g['white'], nero=g['black'], risultato=g['result'], basso='nero' if C.hero is False else 'bianco', durata=round(C.end, 2),
                   mosse=[dict(san=e['san'], q=e['q'], t=round(e['t'], 2), lato='bianco' if e['side'] else 'nero') for e in E])
    json.dump(dati, open(p('esempi', 'mosse.json'), 'w'), ensure_ascii=False, indent=1)
    forte = max(E[:-1] or E, key=lambda e: (e['k'] == C.fk, e['pow'])); cattura = max(E[:-1] or E, key=lambda e: (e['victim'] is not None, e['pow'], e['t']))
    tempi = [forte['t'] + .13, cattura['t'] + .15, max(.3, C.tl - .6), C.tl + .7, min(C.end - .6, C.t_title + 1.6)]
    for i, t in enumerate(tempi, 1): ff('-ss', round(t, 2), '-i', V, '-frames:v', 1, '-vf', 'scale=720:-1', '-q:v', 3, p('media', f'momento-{i}.jpg'))
    grafica.svg(); grafica.partita(V, dati); momenti(C)
    try: tre = grafica.copertina()
    except Exception as e: print('copertina 3D non riuscita:', e); tre = False
    if not tre: banner(C)
    for f in ('anteprima.webp', 'banner.png'):   # versioni precedenti, non piu' usate
        if os.path.exists(p('media', f)): os.remove(p('media', f))
    with zipfile.ZipFile(p('clip-scacchi.skill'), 'w', zipfile.ZIP_DEFLATED) as z:
        for d, ds, fs in os.walk(SK):
            ds[:] = sorted(x for x in ds if x != '__pycache__')
            for f in sorted(fs): z.write(os.path.join(d, f), os.path.join('clip-scacchi', os.path.relpath(os.path.join(d, f), SK)))
    print('fatto')

def momenti(C):
    W, H = 1400, 640; render.W, render.H = W, H; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); blu, ros = render.PAL['h']['glow'], render.PAL['o']['glow']
    im = np.ones((H, W, 3), np.float32) * render.BG + blu * (.5 * np.exp(-(np.hypot(xx - 1000, yy - 300) / 430) ** 2))[..., None] + ros * (.34 * np.exp(-(np.hypot(xx - 420, yy - 380) / 380) ** 2))[..., None]
    im += (blu * .6 + .1) * cv2.warpAffine(C.noise, np.float32([[2.1, 0, 1020 - 512 * 2.1], [0, 2.1, 320 - 512 * 2.1]]), (W, H))[..., None] * .5
    for n, cx, cy, h, rot in ((1, 205, 335, 440, -.10), (2, 530, 310, 470, -.03), (3, 860, 325, 470, .03), (4, 1185, 315, 500, .07)): carta(im, n, cx, cy, h, rot)
    cv2.imwrite(p('media', 'momenti.jpg'), (np.clip(im, 0, 1) * 255).astype(np.uint8), [1, 90])

def carta(im, n, cx, cy, h, rot):
    S = render.Clip.spr; I = np.eye(3); x = cv2.imread(p('media', f'momento-{n}.jpg')).astype(np.float32) / 255; x = np.dstack([x, np.ones(x.shape[:2], np.float32)]); k = h / x.shape[0]
    o = np.zeros((x.shape[0] + 140, x.shape[1] + 140, 4), np.float32); o[70:-70, 70:-70, 3] = .75; o = cv2.GaussianBlur(o, (0, 0), 20)
    b = cv2.copyMakeBorder(x, 7, 7, 7, 7, cv2.BORDER_CONSTANT, value=(1, 1, 1, 1))
    S(None, im, o, I, cx + 10, cy + 18, rot=rot, size=o.shape[1] * k); S(None, im, b, I, cx, cy, rot=rot, size=b.shape[1] * k)

def banner(C):   # riserva: copertina ferma, se il 3D non parte
    W, H = 1600, 640; render.W, render.H = W, H; S = render.Clip.spr; I = np.eye(3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); blu, ros = render.PAL['h']['glow'], render.PAL['o']['glow']
    im = np.ones((H, W, 3), np.float32) * render.BG
    im += blu * (.55 * np.exp(-(np.hypot(xx - 1180, yy - 320) / 430) ** 2))[..., None] + ros * (.20 * np.exp(-(np.hypot(xx - 120, yy - 640) / 420) ** 2))[..., None]
    im += (blu * .6 + .1) * cv2.warpAffine(C.noise, np.float32([[2.1, 0, 1180 - 512 * 2.1], [0, 2.1, 320 - 512 * 2.1]]), (W, H))[..., None] * .55
    carta(im, 2, 905, 345, 430, -.13); carta(im, 5, 1445, 345, 430, .13); carta(im, 4, 1175, 320, 560, -.01)
    q = 92
    for r, (w, T) in enumerate((('CLIP', ('#0c0d14', '#6fa8f5')), ('SCACCHI', ('#ffffff', '#0c0d14')))):
        for i, ch in enumerate(w): S(None, im, A.tile(ch, T[i % 2], T[1 - i % 2]), I, 62 + q * (i + .5), 150 + q * (r + .5), size=q)
    t, _ = A.text_path_svg('Da un link chess.com a un video', 'montserrat', 33, 0, 40, '#dfe6ff', 'left')
    S(None, im, A.rast(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 644 644">{t}</svg>', 1288), I, 384, 684, size=644)
    for i, (k, c) in enumerate((('p', 'w'), ('n', 'b'), ('b', 'w'), ('r', 'b'), ('q', 'w'), ('k', 'b'))): S(None, im, A.resting(k, c), I, 110 + i * 104, 498, size=104 * (1 + 2 * A.PAD) * 1.02)
    f = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    for n, w, h in (('copertina.webp', W, H), ('anteprima-social.jpg', W, H), ('scena.jpg', W, H)): cv2.imwrite(p('media', n), f)

if __name__ == '__main__': main()
