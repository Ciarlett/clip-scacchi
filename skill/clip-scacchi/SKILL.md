---
name: clip-scacchi
description: Crea il video animato delle ultime mosse di una partita a scacchi, con effetti sonori accesi o spenti e, se l'utente la allega, la sua musica con colpi di basso e mosse a ritmo. Usala quando l'utente scrive /clip-scacchi, chiede una clip o un video di scacchi, manda un link di una partita chess.com o un PGN, oppure un messaggio che inizia con "Genera la clip di scacchi".
---

# Clip scacchi

Da un link chess.com (o PGN) a un video verticale 1080x1350, 30 fps, con le ultime mosse animate: camera in movimento, pezzi in frantumi, raggi, voti, titolo finale a caselle.

Lo stile visivo è **uno solo**. L'utente sceglie due cose: effetti sonori on/off e la sua musica. Non proporre altri effetti visivi.

## Primo passo: il pannello

Apri il pannello quando l'utente richiama la skill, chiede una clip senza dettagli o manda solo un link. Saltalo se il messaggio inizia con "Genera la clip di scacchi" o se l'utente dice "fai subito".

1. Se non l'hai già fatto in questa conversazione, chiama `read_me` del Visualizer con il modulo `interactive`.
2. Leggi `pannello.html` in questa cartella e passalo **così com'è** a `show_widget` (titolo `clip_scacchi`). Cambia solo la riga `const INIZIO={...}`: in `link` il link già mandato, in `utente` il nome utente se lo conosci.
3. Chiudi con una riga. Non descrivere le opzioni, sono già nel pannello.

- Se l'utente ti ha già detto il suo nome utente chess.com, usa quello senza richiederlo.
- Se `show_widget` non c'è, chiedi solo suoni e musica, poi vai avanti.

## Secondo passo: generare

Premendo Genera arriva un messaggio come questo:

`Genera la clip di scacchi: LINK | utente NOME | suoni on | musica no`

È la conferma: di' in una riga che costa 0 € e parti.

Preparazione, una volta per conversazione:

```bash
pip install --break-system-packages -q python-chess cairosvg opencv-python-headless numpy scipy fonttools
which stockfish || ls /usr/games/stockfish || (apt-get update -q && apt-get install -y -q stockfish)
```

Serve anche ffmpeg. Poi:

```bash
cd <cartella della skill>/scripts
python3 make.py "LINK" --user NOME --suoni on --out /home/claude/clip
python3 make.py "LINK" --user NOME --suoni on --musica /percorso/brano.mp3 --plies 20 --out /home/claude/clip
```

- `--user` è uno dei due giocatori: sta in basso, in blu. Serve anche a trovare la partita.
- `--plies N`: mosse singole, contando Bianco e Nero. Di base 12; con la musica usa 20.
- Al posto del link va bene un file `.pgn`. `--stills 3,9,15` salva solo i fotogrammi a quei secondi.
- Servono circa 3-5 minuti: usa un timeout di 600000. Oltre 24 mosse esegui in sottofondo.

| Suoni | Musica | Risultato |
|---|---|---|
| on | no | effetti sonori: legno, frantumi, colpi |
| on | allegata | la musica, con colpi di basso 808 sulle mosse |
| off | allegata | solo la musica, con le mosse a ritmo |
| off | no | video muto |

## La musica dell'utente

Con `musica allegata` cerca l'audio tra i file allegati (va bene anche un video). Se manca, chiedi di allegarlo e aspetta: non cercare brani altrove e non scaricarli dal web.

Il motore trova i battiti, mette **una mossa per battito** e fa cadere **la mossa finale sullo stacco** (il drop o l'attacco del ritornello), dopo 4 battiti di attesa. Gli 808 sono intonati sulla nota di basso del brano, più forti sulle catture e con una lunga discesa sul matto; la musica si abbassa per un attimo sotto ogni colpo.

`make.py` stampa BPM, minuto dello stacco e mosse usate. Riportali in una riga, così l'utente può correggere:

- stacco sbagliato: `--stacco 1:02`
- ritmo sbagliato: `--bpm 128`
- mosse troppo veloci: `--passo 2`, una ogni due battiti
- `mosse_usate` minore di `mosse_chieste`: lo stacco arriva troppo presto per tutte le mosse. Dillo.

Senza un brano allegato non aggiungere mai musica.

## Trovare la partita

I dati arrivano dall'API pubblica ufficiale `api.chess.com`, che cerca per giocatore e non per numero di partita.

- Se esce `SERVE_USERNAME`, chiedi il nome utente di uno dei due giocatori.
- Se la partita non si trova, chiedi il PGN (su chess.com: Condividi, poi PGN). Le partite finite da pochi minuti possono comparire in ritardo.
- Le pagine di www.chess.com bloccano l'accesso automatico: non aggirare il blocco.

## Controllo e consegna

1. Estrai 6-8 fotogrammi dal video finito e guardali: pezzi al posto giusto, titolo leggibile, nomi corretti.
2. Controlla l'audio con `ffprobe`: deve esserci con suoni o musica, e mancare se è tutto spento.
3. Invia il file con una riga di contesto.
4. La prima volta di' che i voti vengono da Stockfish e possono differire da quelli di chess.com.

## Modificare la skill

- `scripts/audio.py`: suoni e bassi. `scripts/canzone.py`: battiti e stacco.
- `scripts/render.py`: colori, camera, finale. `scripts/pieces.py`: pezzi e simboli. `scripts/analyze.py`: soglie dei voti.

I font in `scripts/fonts/` (Unbounded, Syne, Montserrat) hanno licenza SIL OFL.
