"""Da link chess.com (o PGN) a partita. Usa solo l'API pubblica ufficiale api.chess.com."""
import re, json, io, time, urllib.request, urllib.error, datetime, subprocess
import chess, chess.pgn
UA={'User-Agent':'chess-clip-maker/1.0 (personal use)'}
def get(url):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==404: raise SystemExit(f'Nome utente non trovato su chess.com ({url})')
            if k==2: raise
        except Exception:
            if k==2: raise
        time.sleep(2+3*k)
def from_link(link,user=None,months=24):
    m=re.search(r'username=([\w-]+)',link)
    if m and not user: user=m.group(1)
    g=re.search(r'chess\.com/(?:[a-z]{2}/)?(?:game/(?:live|daily)|live/game|daily/game|game|analysis/game/(?:live|daily)|live#g=)/?([0-9a-f-]{6,40})',link) or re.search(r'(\d{8,})',link)
    if not g: raise SystemExit('Non trovo il numero della partita nel link')
    gid=g.group(1)
    if not user: raise SystemExit('SERVE_USERNAME: il link non contiene il nome utente di uno dei due giocatori')
    arch=get(f'https://api.chess.com/pub/player/{user.lower()}/games/archives')['archives']
    for a in list(reversed(arch))[:months]:
        for G in get(a).get('games',[]):
            if G['url'].rstrip('/').split('/')[-1]==gid or G.get('uuid')==gid:
                if G.get('rules','chess')!='chess': raise SystemExit('Variante non supportata: '+G['rules'])
                return from_pgn(G['pgn'],user,G)
    raise SystemExit(f'Partita {gid} non trovata tra quelle di {user} (ultimi {months} mesi)')
def from_pgn(pgn,user=None,G=None):
    g=chess.pgn.read_game(io.StringIO(pgn)); h=g.headers
    w,b=h.get('White','Bianco'),h.get('Black','Nero')
    d=dict(white=w,black=b,result=h.get('Result','*'),moves=[m.uci() for m in g.mainline_moves()],
           fen=g.board().fen(),user=user,termination=h.get('Termination',''),eco=h.get('ECOUrl',''))
    if G:
        d['reason']=[G['white']['result'],G['black']['result']]
        d['elo']=[G['white']['rating'],G['black']['rating']]
    return d
