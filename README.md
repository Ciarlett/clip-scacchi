<a href="https://ciarlett.github.io/clip-scacchi/"><img src="media/copertina.webp" alt="Clip Scacchi: la Donna nera cattura in f2, il Re bianco va in frantumi e compare SCACCO MATTO" width="100%"></a>

<p align="center">
  <a href="https://ciarlett.github.io/clip-scacchi/"><img src="media/b-sito.svg" alt="Apri il sito 3D" width="32%"></a>
  <a href="clip-scacchi.skill"><img src="media/b-skill.svg" alt="Scarica la skill" width="32%"></a>
  <a href="esempi/video.mp4"><img src="media/b-video.svg" alt="Video con audio" width="32%"></a>
</p>

Mandi il link di una partita chess.com. Ricevi un video verticale con le ultime mosse animate, con gli effetti sonori o con la tua musica.

<img src="media/partita.webp" alt="La partita animata, con l'elenco delle mosse che si illumina a tempo" width="100%">

**[SN3K3E contro pisello-ermetico](https://www.chess.com/game/live/191457952424)**, 0-1. Matto in 6 mosse con Dxf2#.

<br>

<h2><img src="media/t-momenti.svg" alt="Momenti" height="64"></h2>

<img src="media/momenti.jpg" alt="Quattro momenti del video: la mossa, la cattura, l'attesa e il matto" width="100%">

La camera segue ogni mossa, i pezzi presi si frantumano, la scena si spegne prima del matto. Alla fine le lettere si girano sulle case: scacco matto, resa, tempo scaduto, patta o stallo.

<br>

<h2><img src="media/t-percorso.svg" alt="Come funziona" height="128"></h2>

<img src="media/percorso.svg" alt="Link, mosse, voti, video" width="100%">

Ogni immagine e ogni suono nascono dal codice. Non usa modelli video e non consuma crediti.

<br>

<h2><img src="media/t-simboli.svg" alt="Simboli" height="64"></h2>

<img src="media/simboli.svg" alt="Stella: mossa migliore. Punto esclamativo: l'unica giusta. Doppio esclamativo: sacrificio riuscito. Pollice: buona mossa. ?!: imprecisione. ?: errore. ??: errore grave. Cancelletto: scacco matto." width="100%">

Li calcola Stockfish, quindi possono essere diversi da quelli di chess.com.

<br>

<h2 id="provala"><img src="media/t-prova.svg" alt="Provala" height="64"></h2>

1. Scarica [`clip-scacchi.skill`](clip-scacchi.skill) e aggiungila alle tue skill di Claude.
2. Scrivi a Claude "clip scacchi": si apre un pannello. Incolla il link e il tuo nome utente chess.com, scegli suoni e musica, premi **Genera la clip**.
3. Ricevi l'MP4 in 1080×1350.

| Effetti sonori | La tua musica | Cosa senti |
|---|---|---|
| Accesi | No | Legno, frantumi e colpi a ogni mossa |
| Accesi | Sì | Il brano, con colpi di basso 808 sulle mosse |
| Spenti | Sì | Solo il brano, con le mosse a ritmo |
| Spenti | No | Niente: il video è muto |

Con la musica ogni mossa cade su un battito e quella finale sullo stacco, cioè il drop o l'inizio del ritornello. Lo trova il codice. Usa solo brani che puoi pubblicare.

<details>
<summary><b>Da terminale</b></summary>

Servono Python 3, `ffmpeg` e `stockfish`.

```bash
pip install python-chess cairosvg opencv-python-headless numpy scipy fonttools
cd skill/clip-scacchi/scripts
python3 make.py "https://www.chess.com/game/live/191457952424" --user pisello-ermetico --out clip
```

| Opzione | Cosa fa |
|---|---|
| `--user NOME` | Il giocatore da mettere in basso. Serve anche a trovare la partita. |
| `--suoni off` | Spegne gli effetti sonori. |
| `--musica brano.mp3` | Aggiunge un tuo brano, con le mosse a ritmo. |
| `--stacco 1:02` | Sceglie a mano il punto della mossa finale. |
| `--bpm 128` | Corregge il ritmo, se il codice lo sbaglia. |
| `--plies 20` | Quante mosse animare, contando Bianco e Nero. Di base 12. |
| `--stills 3,9,15` | Salva solo i fotogrammi a quei secondi. |
| `partita.pgn` | Al posto del link puoi passare un file PGN. |

</details>

<details>
<summary><b>Solo con GitHub</b></summary>

1. Fai un fork del progetto e attiva le Actions.
2. In `.github/workflows/crea-video.yml` scrivi il tuo nome in `GIOCATORE`.
3. Cambia `esempi/partita.pgn` con la tua partita: GitHub rifà video, grafica e skill.
4. Alla fine apri **Actions → Deploy static content to Pages → Run workflow** per aggiornare il sito.

La scena 3D del sito e della copertina resta quella del matto in f2.

</details>

<details>
<summary><b>Com'è fatto</b></summary>

| File | Compito |
|---|---|
| `skill/clip-scacchi/scripts/fetch.py` | Dal link alle mosse |
| `skill/clip-scacchi/scripts/analyze.py` | Voti con Stockfish |
| `skill/clip-scacchi/scripts/pieces.py` | Pezzi, simboli e lettere in vettoriale |
| `skill/clip-scacchi/scripts/render.py` | Camera, luci, frantumi, finale |
| `skill/clip-scacchi/scripts/audio.py` | Effetti sonori e bassi 808 |
| `skill/clip-scacchi/scripts/canzone.py` | Battiti e stacco del brano |
| `skill/clip-scacchi/pannello.html` | Il pannello che si apre in chat |
| `sito/scena.js` | Il finale in 3D, con three.js |
| `strumenti/grafica.py` | Le immagini di questa pagina |

</details>

<br>

Stile delle clip ispirato a [@fischermated](https://www.tiktok.com/@fischermated). Codice e pezzi sono fatti da zero. Font Unbounded, Syne e Montserrat con licenza SIL OFL. Progetto indipendente, non affiliato a chess.com.
