<p align="center"><img src="media/banner.png" alt="Clip Scacchi: da un link chess.com a un video" width="100%"></p>

<p align="center"><b>Incolli il link della partita. Esce un video verticale con il finale animato.</b></p>

<p align="center">
  <a href="https://ciarlett.github.io/clip-scacchi/"><b>Apri il sito</b></a> ·
  <a href="clip-scacchi.skill"><b>Scarica la skill</b></a> ·
  <a href="esempi/video.mp4"><b>Guarda il video in HD</b></a> ·
  <a href="#uso"><b>Come si usa</b></a>
</p>

<p align="center"><img src="media/anteprima.webp" alt="Anteprima animata: matto in 6 mosse con Dxf2" width="432"></p>

<p align="center"><i>SN3K3E contro pisello-ermetico, 0-1. Matto in 6 mosse con <b>Dxf2#</b>.<br>
<a href="https://www.chess.com/game/live/191457952424">La partita su chess.com</a></i></p>

## I momenti

| La mossa | La cattura | L'attesa | Il matto |
|:---:|:---:|:---:|:---:|
| <img src="media/momento-1.jpg" alt="Il Cavallo arriva con un'onda di luce blu"> | <img src="media/momento-2.jpg" alt="Una Torre si frantuma su sfondo rosso"> | <img src="media/momento-3.jpg" alt="La scena si scurisce e una freccia indica la casella del matto"> | <img src="media/momento-4.jpg" alt="La Donna dà matto e la diagonale si illumina"> |

## Cosa fa

- **Trova la partita** con l'API pubblica di chess.com, oppure legge un file PGN.
- **Valuta le mosse** con Stockfish e mostra i simboli: ★ 👍 ! !! ?! ? ?? #
- **Anima tutto**: camera in movimento, pezzi che si frantumano, raggi, frecce, onde d'urto.
- **Chiude con un titolo a caselle**: scacco matto, resa, tempo scaduto, patta o stallo.
- **Esce sempre muto**, in 1080×1350 a 30 fps: il suono lo scegli tu quando pubblichi.

Tu sei in basso, in blu. L'avversario è in alto, in rosso.

## Uso

### Come skill di Claude

1. Scarica [`clip-scacchi.skill`](clip-scacchi.skill).
2. Aggiungila alle tue skill.
3. Manda a Claude il link di una partita e il tuo nome utente chess.com.

### Da terminale

Servono Python 3, `ffmpeg` e `stockfish`.

```bash
pip install python-chess cairosvg opencv-python-headless numpy fonttools
cd skill/clip-scacchi/scripts
python3 make.py "https://www.chess.com/game/live/191457952424" --user pisello-ermetico --out clip
```

| Opzione | Cosa fa |
|---|---|
| `--user NOME` | Il giocatore da mettere in basso. Serve anche a trovare la partita. |
| `--plies 20` | Quante mosse animare, contando Bianco e Nero. Di base 12. |
| `--stills 3,9,15` | Salva solo i fotogrammi a quei secondi. |
| `partita.pgn` | Al posto del link puoi passare un file PGN. |

### Solo con GitHub

1. Fai un fork del progetto e attiva le Actions.
2. In `.github/workflows/crea-video.yml` scrivi il tuo nome in `GIOCATORE`.
3. Cambia `esempi/partita.pgn` con la tua partita.

GitHub rigenera video, anteprima, banner e skill.
Se usi il sito con GitHub Actions, alla fine apri **Actions → Deploy static content to Pages → Run workflow** per pubblicare la nuova clip.

## Com'è fatto

| File | Compito |
|---|---|
| `fetch.py` | Dal link alle mosse |
| `analyze.py` | Valutazione con Stockfish |
| `pieces.py` | Pezzi, simboli e lettere in vettoriale |
| `render.py` | Camera, luci, frantumazioni, finale |
| `make.py` | Mette insieme il video |

Non usa modelli video né crediti: ogni fotogramma è calcolato dal codice.

## Note

- I simboli vengono da Stockfish e possono essere diversi da quelli di chess.com.
- Stile ispirato alle clip di [@fischermated](https://www.tiktok.com/@fischermated) su TikTok. Codice e pezzi sono fatti da zero.
- Font Unbounded, Syne e Montserrat con licenza SIL OFL, inclusa nella cartella `fonts`.
- Progetto indipendente, non affiliato a chess.com.
