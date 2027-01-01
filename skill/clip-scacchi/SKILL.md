---
name: clip-scacchi
description: Crea il video verticale animato delle ultime mosse di una partita a scacchi. Usala quando l'utente manda un link di una partita chess.com o un PGN e vuole la clip, il video o le ultime mosse. Il video ha gli effetti sonori, mai la musica.
---

# Clip scacchi

Da un link chess.com (o PGN) a un video 1080x1350, 30 fps, con le ultime mosse animate: telecamera in movimento, pezzi che si frantumano, raggi, frecce, simboli di valutazione, finale con titolo a caselle.

**Il video ha sempre gli effetti sonori e mai la musica.** Colpi sul legno, fruscii, vetro che si rompe, bassi sulle catture, tensione prima del matto: li crea `audio.py`, a tempo con le mosse. Non aggiungere canzoni o voce e non proporle: se l'utente vuole un brano, lo mette da sé, per esempio dall'app di TikTok.

## Costo

Il video si genera qui, senza crediti: costa 0. Dillo in una riga prima di partire. Se l'utente ha mandato il link per avere la clip, quella è già la conferma.

## Preparazione (una volta per conversazione)

```bash
pip install --break-system-packages -q python-chess cairosvg opencv-python-headless numpy scipy fonttools
which stockfish || ls /usr/games/stockfish || (apt-get update -q && apt-get install -y -q stockfish)
```

Serve anche ffmpeg.

## Creare la clip

```bash
cd <cartella della skill>/scripts
python3 make.py "<link>" --user <nome utente chess.com> --out /home/claude/clip
```

- `--plies N`: numero di mosse singole (bianco e nero contano una ciascuna). Predefinito 12, circa 17-23 secondi di video. Se l'utente dice "ultime 10 mosse" senza precisare, usa 20.
- Se l'utente ti ha già detto il suo nome utente chess.com, usa quello senza richiederlo.
- `--user`: uno dei due giocatori. Sta in basso e ha il colore blu; l'avversario è rosso. Se il link contiene `?username=...` non serve.
- Al posto del link si può passare un file `.pgn`.
- `--stills 3.2,9,15`: salva solo i fotogrammi a quei secondi, per un controllo veloce.
- Servono circa 2-4 minuti per 12 mosse: usa un timeout di 600000. Oltre 24 mosse esegui in sottofondo.

Il comando scrive un solo file MP4 con gli effetti sonori.

## Trovare la partita

I dati arrivano dall'API pubblica ufficiale `api.chess.com`, che cerca per giocatore e non per numero di partita.

- Se esce `SERVE_USERNAME`, chiedi il nome utente di uno dei due giocatori.
- Se la partita non si trova, chiedi il PGN (su chess.com: Condividi, poi PGN). Le partite finite da pochi minuti possono comparire in ritardo.
- Le pagine di www.chess.com bloccano l'accesso automatico: non aggirare il blocco.

## Controllo e consegna

1. Estrai 6-8 fotogrammi dal video finito e guardali: pezzi al posto giusto, titolo leggibile, nomi corretti.
2. Controlla che l'audio ci sia: `ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 <file>` deve stampare `audio`.
3. Invia il file con una riga di contesto.
4. I simboli sono calcolati con Stockfish, quindi possono differire da quelli di chess.com. Dillo la prima volta.

## Modificare lo stile

- `render.py`: colori in `PAL`, `LIGHT`, `DARK`; ritmo in `BEAT` e `T0` (129,2 BPM, una mossa ogni 2 battiti); titoli finali in `TITLES`.
- `pieces.py`: pezzi, simboli e caselle con le lettere, disegnati in vettoriale.
- `audio.py`: effetti sonori.
- `analyze.py`: soglie dei simboli.

I font in `fonts/` (Unbounded, Syne, Montserrat) hanno licenza SIL OFL.
