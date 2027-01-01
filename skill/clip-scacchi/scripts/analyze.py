"""Valuta con Stockfish le ultime mosse e assegna i simboli."""
import chess, chess.engine, math, shutil
VAL={1:1,2:3,3:3,4:5,5:9,6:99}
def win(s,pov):
    s=s.pov(pov)
    if s.is_mate(): return 100. if s.mate()>0 else 0.
    return 50+50*(2/(1+math.exp(-.00368208*s.score()))-1)
def hangs(b,sq,val_taken):
    """il pezzo appena mosso in sq e' stato sacrificato?"""
    p=b.piece_at(sq)
    if not p or p.piece_type==1: return False
    att=[b.piece_at(m.from_square).piece_type for m in b.legal_moves if m.to_square==sq]
    if not att: return False
    v=VAL[p.piece_type]
    low=min(VAL[a] for a in att)
    defended=b.is_attacked_by(p.color,sq)
    return v-val_taken>=2 and (not defended or low<=v-2)
def analyze(game,n,depth=17):
    b=chess.Board(game['fen']); mv=[chess.Move.from_uci(u) for u in game['moves']]
    k=max(0,len(mv)-n)
    for m in mv[:k]: b.push(m)
    start=b.fen(); out=[]
    exe=shutil.which('stockfish') or '/usr/games/stockfish'
    with chess.engine.SimpleEngine.popen_uci(exe) as E:
        for m in mv[k:]:
            me=b.turn; I=E.analyse(b,chess.engine.Limit(depth=depth),multipv=2)
            best=win(I[0]['score'],me); sec=win(I[1]['score'],me) if len(I)>1 else None
            isbest=I[0]['pv'][0]==m; cap=b.is_capture(m)
            vt=VAL[b.piece_at(m.to_square).piece_type] if b.piece_at(m.to_square) else (1 if cap else 0)
            san=b.san(m); recapt=cap and b.move_stack and b.peek().to_square==m.to_square
            b.push(m)
            if b.is_checkmate(): after=100.
            else: after=win(E.analyse(b,chess.engine.Limit(depth=depth))['score'],me) if not isbest else best
            loss=max(0,best-after)
            if b.is_checkmate(): q='mate'
            elif (isbest or loss<1.5) and after>=45 and hangs(b,m.to_square,vt) and len(b.piece_map())>8: q='brilliant'
            elif isbest and sec is not None and best-sec>12 and not recapt: q='great'
            elif isbest: q='best'
            elif loss<5: q='good'
            elif loss<10: q='inacc'
            elif loss<20: q='mistake'
            else: q='blunder'
            out.append(dict(uci=m.uci(),san=san,q=q,loss=round(loss,1),win=round(after,1),cap=cap,check=b.is_check(),mate=b.is_checkmate()))
    return start,out
