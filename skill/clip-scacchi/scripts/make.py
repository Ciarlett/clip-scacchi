"""python3 make.py LINK_O_PGN --user NOME [--suoni on|off] [--musica FILE_AUDIO] [--plies 12] [--out cartella] [--stills 3,9]
   Per correggere la musica: [--stacco 1:02] [--bpm 128] [--passo auto|1|2]"""
import argparse,json,os,subprocess,sys,multiprocessing as mp,re
import fetch,analyze,render,audio
def work(a):
    C,ids,path=a; ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{render.W}x{render.H}','-r',str(render.FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',path],stdin=subprocess.PIPE)
    for i in ids: ff.stdin.write(C.frame(i).tobytes())
    ff.stdin.close(); return ff.wait()
def main():
    p=argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('--user'); p.add_argument('--plies',type=int,default=12); p.add_argument('--out',default='out'); p.add_argument('--stills')
    p.add_argument('--suoni',default='on',choices=('on','off')); p.add_argument('--musica'); p.add_argument('--stacco'); p.add_argument('--bpm',type=float); p.add_argument('--passo',default='auto',choices=('auto','1','2','4')); a=p.parse_args()
    g=fetch.from_pgn(open(a.src).read(),a.user) if os.path.exists(a.src) else fetch.from_link(a.src,a.user)
    if not g['moves']: raise SystemExit('Partita senza mosse')
    ritmo=None
    if a.musica:
        import canzone; q=None if not a.stacco else sum(float(v)*60**k for k,v in enumerate(reversed(a.stacco.replace(',','.').split(':'))))
        ritmo=canzone.analizza(a.musica,min(a.plies,len(g['moves'])),q,a.passo,a.bpm); a.plies=ritmo['mosse']
        print(json.dumps(dict(musica=dict(bpm=ritmo['bpm'],stacco=f"{int(ritmo['stacco']//60)}:{ritmo['stacco']%60:05.2f}",battiti_per_mossa=ritmo['passo'],mosse_chieste=ritmo['chieste'],mosse_usate=ritmo['mosse'])),ensure_ascii=False))
    st,an=analyze.analyze(g,a.plies); C=render.Clip(g,st,an,ritmo); os.makedirs(a.out,exist_ok=True)
    print(json.dumps(dict(bianco=g['white'],nero=g['black'],risultato=g['result'],fine=C.reason,durata=round(C.end,1),mosse=[(x['san'],x['q']) for x in an]),ensure_ascii=False))
    if a.stills:
        import cv2
        for x in a.stills.split(','): cv2.imwrite(f'{a.out}/still_{x}.png',C.frame(int(float(x)*render.FPS)))
        return
    n=int(C.end*render.FPS); k=mp.cpu_count(); J=k*4; cut=[n*i//J for i in range(J+1)]
    parts=[f'{a.out}/_p{i}.mp4' for i in range(J)]
    with mp.Pool(k) as P: r=P.map(work,[(C,range(cut[i],cut[i+1]),parts[i]) for i in range(J)],chunksize=1)
    assert not any(r),'errore codifica'
    open(f'{a.out}/_l.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    base='scacchi_'+re.sub(r'[^\w-]','',g['white'])+'_vs_'+re.sub(r'[^\w-]','',g['black'])
    o=f'{a.out}/{base}.mp4'; cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{a.out}/_l.txt']; w=f'{a.out}/_a.wav'
    if a.suoni=='on' or ritmo: cmd+=['-i',audio.build(C,w,a.suoni=='on'),'-c:v','copy','-c:a','aac','-b:a','256k','-shortest']
    else: cmd+=['-an','-c:v','copy']
    subprocess.run(cmd+['-movflags','+faststart',o],check=True); print(o)
    for x in parts+[f'{a.out}/_l.txt',w]: os.path.exists(x) and os.remove(x)
if __name__=='__main__': main()
