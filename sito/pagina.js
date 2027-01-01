const $ = s => document.querySelector(s), calmo = matchMedia('(prefers-reduced-motion:reduce)').matches;

// titolo a caselle
let n = 0; for (const p of document.querySelectorAll('.parola')) p.innerHTML = [...p.textContent].map(c => `<span class="lett" style="--i:${n++}">${c}</span>`).join('');

// la partita in 3D: lo scorrimento muove i pezzi
const capitoli = [...document.querySelectorAll('.cap')], palco = $('.palco'), tela = $('#scena');
function punto() {
  const vh = innerHeight, m = vh / 2; let p = 0;
  capitoli.forEach((c, i) => { const r = c.getBoundingClientRect(); if (r.top <= m) p = i === 0 ? Math.min(1, -r.top / (vh / 2)) : i + Math.min(.999, (m - r.top) / r.height); });
  return p;
}
async function scena() {
  const { crea } = await import('./scena.js'), piccolo = innerWidth < 800, S = await crea(tela, { qualita: piccolo ? .6 : 1 });
  const misura = () => { const w = palco.clientWidth, h = palco.clientHeight, stretto = w < 800; S.misura(w, h, stretto ? 0 : -.15, stretto ? .15 : 0); };
  let larg = 0; const ridim = () => { if (palco.clientWidth !== larg || Math.abs(palco.clientHeight - tela.clientHeight) > 1) { larg = palco.clientWidth; misura(); } }; ridim(); addEventListener('resize', ridim);
  let p = punto(), prima = 0, lenti = 0, conta = 0, dens = S.R.getPixelRatio();
  const fermi = [0, 1.75, 2.8, 3.75, 4.66, 5.6];
  const giro = ora => {
    requestAnimationFrame(giro); const r = $('#partita').getBoundingClientRect(); if (r.bottom < 0 || document.hidden) { prima = ora; return; }
    const dt = Math.min(100, ora - prima); prima = ora; const q = punto();
    if (calmo) { const f = fermi[Math.min(5, Math.floor(q))]; if (f !== p || !conta) { p = f; S.disegna(p, 0); conta = 1; } return; }
    p += (q - p) * (1 - Math.exp(-dt / 110)); S.disegna(p, ora / 1000);
    // se il telefono fatica, abbassa la definizione
    if (++conta > 20) { lenti += dt > 36 ? 1 : 0; if (conta === 60) { if (lenti > 20 && dens > .8) { dens = Math.max(.8, dens * .75); S.R.setPixelRatio(dens); S.R.setSize(palco.clientWidth, palco.clientHeight, false); } conta = 0; lenti = 0; } }
  };
  S.disegna(p, 0); tela.classList.add('pronta'); requestAnimationFrame(giro); window.__scena = S;
}
scena().catch(e => { console.warn('3D non disponibile', e); });

// il video
const v = $('#v'), icona = { via: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 2l14 8-14 8z"/></svg>', stop: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 2h5v16H3zM12 2h5v16h-5z"/></svg>' };
const stato = () => { $('#pausa').innerHTML = v.paused ? icona.via : icona.stop; $('#pausa').setAttribute('aria-label', v.paused ? 'Avvia il video' : 'Metti in pausa il video'); };
v.onplay = v.onpause = stato; stato(); let fermato = calmo; $('#pausa').onclick = () => { fermato = !v.paused; v.paused ? v.play() : v.pause(); };
const cassa = { no: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 7h4l5-5v16l-5-5H2z"/></svg>Attiva l\'audio', si: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 7h4l5-5v16l-5-5H2zM13 6c3 2 3 6 0 8zM14 2c6 3 6 13 0 16v-2c4-3 4-9 0-12z"/></svg>Togli l\'audio' };
const suono = () => { $('#suono').innerHTML = v.muted ? cassa.no : cassa.si; }; suono();
$('#suono').onclick = () => { v.muted = !v.muted; if (!v.muted) { v.currentTime = 0; fermato = false; v.play().catch(() => { }); } suono(); };
v.onerror = () => { $('#attesa').hidden = false; };
new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!fermato) v.play().catch(() => { }); } else v.pause(); }, { threshold: .25 }).observe(v);

const it = { N: 'C', B: 'A', R: 'T', Q: 'D', K: 'R' };
fetch('esempi/mosse.json').then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
  const ol = $('#mosse');
  d.mosse.forEach((m, i) => {
    const li = document.createElement('li'), b = document.createElement('button'), s = document.createElement('span');
    if (m.lato !== d.basso) li.classList.add('avv'); if ((i + (i >> 2)) % 2) li.classList.add('scura');
    s.className = 'san'; s.textContent = m.san.replace(/[NBRQK]/g, c => it[c]); b.append(s); b.onclick = () => { fermato = false; v.currentTime = Math.max(0, m.t - .45); v.play().catch(() => { }); }; li.append(b); ol.append(li);
  });
  const tu = document.createElement('b'), lui = document.createElement('i'); tu.textContent = d[d.basso]; lui.textContent = d[d.basso === 'nero' ? 'bianco' : 'nero'];
  $('#chi').replaceChildren(tu, ' contro ', lui, ', ' + d.risultato + '. La partita che hai appena giocato, pronta da pubblicare.');
  const segui = () => { let k = -1; d.mosse.forEach((m, i) => { if (v.currentTime >= m.t - .1) k = i; });[...ol.children].forEach((li, i) => li.classList.toggle('ora', i === k)); requestAnimationFrame(segui); }; segui();
}).catch(() => { });

$('#copia').onclick = async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText($('#cmd').textContent); b.textContent = 'Copiato'; } catch { getSelection().selectAllChildren($('#cmd')); b.textContent = 'Selezionato: copialo'; } setTimeout(() => b.textContent = 'Copia il comando', 2000); };
