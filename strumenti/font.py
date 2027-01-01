"""Scarica Unbounded, Syne e Montserrat (licenza SIL OFL) da npm e li converte in TTF."""
import io, os, tarfile, urllib.request
from fontTools.ttLib import TTFont
QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(QUI, '..', 'skill', 'clip-scacchi', 'scripts', 'fonts')   # per i video
WEB = os.path.join(QUI, '..', 'media', 'font')                                  # per il sito
SITO = {'unbounded': [800], 'syne': [], 'montserrat': [500, 700]}
VERSIONI = {'unbounded': '6.0.2', 'syne': '6.0.1', 'montserrat': '6.0.2'}
PESI = {'unbounded': 800, 'syne': 800, 'montserrat': 700}
os.makedirs(DEST, exist_ok=True); os.makedirs(WEB, exist_ok=True)
for nome, peso in PESI.items():
    url = f'https://registry.npmjs.org/@fontsource/{nome}/-/{nome}-{VERSIONI[nome]}.tgz'
    with tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url, timeout=60).read())) as t:
        f = TTFont(io.BytesIO(t.extractfile(f'package/files/{nome}-latin-{peso}-normal.woff2').read()))
        f.flavor = None
        f.save(os.path.join(DEST, f'{nome}.ttf'))
        for w in SITO[nome]: open(os.path.join(WEB, f'{nome}-{w}.woff2'), 'wb').write(t.extractfile(f'package/files/{nome}-latin-{w}-normal.woff2').read())
        open(os.path.join(DEST, f'LICENSE-{nome}.txt'), 'wb').write(t.extractfile('package/LICENSE').read())
    print('font', nome)
