/* O Girrr · Caricatore dei temi evento (Claude, 17 novembre 2026). Proposta per il lavoro di ChatGPT sul tema evento.
   Va incluso UNA volta per pagina, il prima possibile (per esempio da tv.js, che è già in tutte le pagine di Lega, Stadio e
   Spogliatoio): accende il tema solo dentro la sua finestra di date, in ora italiana, e lo decide il browser all'apertura.
   Dopo la fine il tema si spegne da solo, senza rilasci e anche nella copia offline (il service worker conserva i file, ma
   la data la legge la pagina). Lega e Stadio non cambiano: il tema è solo l'attributo data-event-theme e il suo CSS.
   Per provarlo prima o dopo: ?evento=on | off | auto oppure ?evento=<nome del tema> (ricordato per la sessione) e
   ?evento-data=2026-11-19T12:00 per simulare il giorno (vale solo per quella pagina). Con l'attributo data-solo-manuale sul
   <script> (anteprima del Lab) il tema si accende solo a mano, mai per data. Se qualcosa va storto resta la grafica di sempre. */
(function () {
  'use strict';
  var EVENTI = [
    /* id, inizio e fine (fine esclusa) in ora italiana, foglio di stile accanto a questo file */
    /* 18 novembre: tolta la voce «vice-city» (prova di ChatGPT, non scelta): era prima nell'elenco, avrebbe vinto per data e senza il suo
       file la skin non si sarebbe accesa. Resta una sola skin: dal 18 novembre (uscita del gioco) alla fine della giornata 8 (Monza–Fiorentina, 23 novembre 20:45), decisione di Gianluca. */
    { id: 'notte-tropicale', inizio: '2026-11-19T00:00:00+01:00', fine: '2026-11-28T00:00:00+01:00', css: 'notte-tropicale/notte-tropicale.css', js: 'notte-tropicale/notte-tropicale.js',
      /* copertina del primo ingresso nella Home (Gianluca, 18 novembre: resta finché non si tocca «Continua») */
      copertina: 'notte-tropicale/gta6-lucia-jason-cover.webp',
      /* la Curva ha la sua grafica chiara/scura da app (iPhone e Android): il tema non la tocca, lì il testo diventava illeggibile */
      escludi: /\/curva\.html$/,
      /* grafica unica (Gianluca, 17 novembre: «non ci sarà Lega o Stadio, sarà una grafica unica») */
      unica: true },
    /* Skin «Inverno» (Gianluca, 28 novembre 2026): dal 1° dicembre a tutta l'Epifania (6 gennaio compreso), grafica unica per tutti.
       Tre edizioni che cambiano da sole con la data (ora italiana): Winter Edition dal 1° al 24 dicembre (premium), Christmas Edition
       dal 25 al 30 (natale), New Year 2027 dal 31 dicembre al 6 gennaio (capodanno). A mano: ?evento-sfondo=premium|natale|capodanno. */
    { id: 'inverno', inizio: '2026-12-01T00:00:00+01:00', fine: '2027-01-07T00:00:00+01:00', css: 'inverno/inverno.css', js: 'inverno/inverno.js',
      colore: '#111b38', escludi: /\/curva\.html$/, unica: true,
      edizioni: [['2026-12-25T00:00:00+01:00', 'natale'], ['2026-12-31T00:00:00+01:00', 'capodanno']] }
  ];
  /* Regola fissa di Gianluca (29 novembre 2026), per la grafica normale e per TUTTE le skin, presenti e future: le file di schede che
     scorrono di lato (Campo, Tabellone, Totogirrr, Albo, Carriera…) scorrono SOLO a destra e a sinistra, mai in alto e in basso.
     overflow-y:clip toglie lo scorrimento verticale senza cambiare quello orizzontale; un tocco in verticale fa scorrere la pagina. */
  try {
    var fila = document.createElement('style'); fila.setAttribute('data-evento-regola', 'schede-solo-in-orizzontale movimento-unico');
    fila.textContent = ':is(.chips,.seg,.v55-schede,.giornata-nav,[role=tablist],.nt-schede,.oro-scroll,.v53-pills,#tabs,.vv-seg,.fidg-tab,.frs,nav>.nvi,.matches,' +
      'body[data-v53=campo] nav,.v55-striscia,.lab62-bar){overflow-y:hidden!important;overflow-y:clip!important;overscroll-behavior-y:auto}' +
      /* Regola fissa di Gianluca (29 novembre 2026): una sola velocità per tutte le tendine del sito (riepilogo della Home, partite, Albo,
         Derby, Totogirrr, Versioni…). Si cambia QUI e vale ovunque: --girrr-tendina (durata) e --girrr-curva (andamento). */
      /* 6.9 (Gianluca, 30/11): tutti i valori del movimento di STANDARD.md § 1, gli stessi di assets/base.css */
      ':root{--girrr-tendina:.48s;--girrr-tendina-ms:480;--girrr-cambio:.32s;--girrr-cambio-ms:320;--girrr-pagina:.32s;--girrr-pagina-ms:320;' +
      '--girrr-tocco:.15s;--girrr-tocco-ms:150;--girrr-lento:.6s;--girrr-lento-ms:600;--girrr-curva:cubic-bezier(.22,.61,.36,1)}';
    /* Le animazioni in JavaScript leggono la stessa durata: girrrMs('cambio') → 320 (o il valore cambiato in un posto solo) */
    window.girrrMs = function (nome) { try { var v = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--girrr-' + nome + '-ms')); if (v >= 0) return v; } catch (e) {}
      return { tendina: 480, cambio: 320, pagina: 320, tocco: 150, lento: 600 }[nome] || 320; };
    (document.head || document.documentElement).appendChild(fila);
  } catch (e) {}
  try {
    var me = document.currentScript, base = me && me.src ? me.src : location.href;
    var q = new URLSearchParams(location.search), K = 'girrr-evento';
    var modo = q.get('evento'), manuale = !!(me && me.hasAttribute('data-solo-manuale'));
    var nomi = EVENTI.map(function (x) { return x.id; });
    if (modo === 'on' || modo === 'off' || nomi.indexOf(modo) >= 0) { try { sessionStorage.setItem(K, modo); } catch (e) {} }
    else if (modo === 'auto') { try { sessionStorage.removeItem(K); } catch (e) {} modo = null; }
    if (!modo) { try { modo = sessionStorage.getItem(K); } catch (e) {} }
    var ora = new Date(), sim = q.get('evento-data');
    if (sim) { var d = new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(sim) ? sim : sim + '+01:00'); if (!isNaN(d)) ora = d; }
    var ev = null;
    /* Skin che tornano ogni anno (negozio delle skin, Gianluca 17 novembre): con ogniAnno inizio e fine sono «MM-GGTHH:MM» e la
       finestra si calcola sull'anno in corso (anche a cavallo di Capodanno). Le skin archiviate restano qui con le loro date passate:
       non si accendono più da sole, ma si provano sempre a mano con ?evento=<nome>. */
    var finestra = function (e) {
      if (!e.ogniAnno) return [new Date(e.inizio), new Date(e.fine)];
      var y = ora.getFullYear(), a = new Date(y + '-' + e.inizio + ':00+01:00'), b = new Date(y + '-' + e.fine + ':00+01:00');
      if (b <= a) { if (ora < b) a = new Date((y - 1) + '-' + e.inizio + ':00+01:00'); else b = new Date((y + 1) + '-' + e.fine + ':00+01:00'); }
      return [a, b];
    };
    for (var i = 0; i < EVENTI.length; i++) {
      var e = EVENTI[i];
      if (modo === e.id) { ev = e; break; }
      if (nomi.indexOf(modo) >= 0) continue;   /* scelto un altro tema per nome */
      var fw = finestra(e);
      if (modo === 'on' || (!manuale && modo !== 'off' && ora >= fw[0] && ora < fw[1])) { ev = e; break; }
    }
    window.OGirrrEvento = Object.freeze({ attivo: ev ? ev.id : null, modo: modo || 'auto', ora: ora.toISOString() });
    /* Grafica unica: durante l'evento tutti vedono le pagine della Lega con il tema sopra, e l'interruttore Lega/Stadio sparisce.
       Chi aveva scelto Stadio (orr_gv = n) se lo ritrova da solo quando l'evento finisce: la scelta è messa da parte, non persa. */
    var GV = 'orr_gv', GVP = 'orr_gv_prima_evento', path = location.pathname;
    /* Mentre si passa da una pagina all'altra (Stadio → Lega) non si deve vedere la grafica di prima */
    function nascondi() { try { document.documentElement.style.visibility = 'hidden'; } catch (e) {} }
    function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} return null; }
    if (!ev || modo === 'off') {
      var prima = ls(GVP);
      if (prima) { ls(GV, prima); ls(GVP, null); if (prima === 'n' && /\/girrr\//.test(path) && !/\/stadio\/girrr\//.test(path)) { nascondi(); location.replace(path.replace('/girrr/', '/stadio/girrr/') + location.search + location.hash); } }
      return;
    }
    if (ev.unica) {
      if (ls(GV) === 'n') { ls(GVP, 'n'); ls(GV, 'a'); }
      if (/\/stadio\/girrr\//.test(path)) { nascondi(); location.replace(path.replace('/stadio/girrr/', '/girrr/') + location.search + location.hash); return; }
    }
    if (ev.escludi && ev.escludi.test(location.pathname)) { window.OGirrrEvento = Object.freeze({ attivo: null, modo: modo || 'auto', ora: ora.toISOString(), escluso: ev.id }); return; }
    /* Regola fissa di Gianluca (4 dicembre 2026), per tutte le skin presenti e future: nello Spogliatoio la skin del momento
       si vede solo con la grafica base (Lega, Stadio o nessuna scelta). Chi ha scelto un'altra grafica (FantaLab, Leghe, Serie A,
       Figurine, Notte Tropicale e le prossime) la tiene sempre, anche durante una skin; il menu «Grafica» resta sempre visibile. */
    if (!/\/girrr\//.test(path) && /\/(?:index\.html)?$/.test(path)) {
      var scelta = '';
      try { scelta = (JSON.parse(ls('fg') || '{}') || {}).skin || ''; } catch (e) {}
      if (!scelta) { var ck = document.cookie.match(/(?:^|; )gskin=([a-z]+)/); if (ck) scelta = ck[1]; }
      if (scelta && scelta !== 'girrr' && scelta !== 'stadio') { window.OGirrrEvento = Object.freeze({ attivo: null, modo: modo || 'auto', ora: ora.toISOString(), escluso: ev.id }); return; }
    }
    var h = document.documentElement;
    /* 6.5: solamente la Home della Lega entra con la Nuvola. Le altre pagine non cambiano. */
    var homeB = ev.id === 'notte-tropicale' && /\/girrr\/(?:index\.html)?$/.test(path);
    /* 6.5.1: la transizione e la copertina si mostrano UNA sola volta per dispositivo.
       Al ritorno in Home la skin è già attiva nel <head>, senza flash della grafica classica. */
    var primaVisitaHome = false;
    if (homeB) {
      try { primaVisitaHome = localStorage.getItem('nt_entrata_vista_2') !== '1'; }
      catch (err) { primaVisitaHome = true; }
    }
    var introHome = homeB && primaVisitaHome;
    if (introHome) h.classList.add('girrr-b-senza-barra');
    else h.setAttribute('data-event-theme', ev.id);
    /* variante dello sfondo (Notte Tropicale): ?evento-sfondo=notte|tramonto|scena; senza, la foto predefinita del tema, ricordata per la sessione */
    var sf = q.get('evento-sfondo');
    if (sf) { try { sessionStorage.setItem(K + '-sfondo', sf); } catch (e) {} } else { try { sf = sessionStorage.getItem(K + '-sfondo'); } catch (e) {} }
    /* edizioni per data (Inverno): l'ultima già iniziata vince; senza, resta la predefinita del tema */
    if (!sf && ev.edizioni) { for (var k = 0; k < ev.edizioni.length; k++) if (ora >= new Date(ev.edizioni[k][0])) sf = ev.edizioni[k][1]; }
    if (sf && /^[a-z-]{1,20}$/.test(sf)) h.setAttribute('data-event-sfondo', sf);
    /* parti messe da parte, solo a mano per provarle: ?evento-extra=barra,menu (ricordate per la sessione), ?evento-extra=no per toglierle */
    var ex = q.get('evento-extra');
    if (ex) { try { sessionStorage.setItem(K + '-extra', ex); } catch (e) {} } else { try { ex = sessionStorage.getItem(K + '-extra'); } catch (e) {} }
    if (ex && ex !== 'no') h.setAttribute('data-event-extra', ex.split(',').filter(function (v) { return /^[a-z-]{1,20}$/.test(v); }).join(' '));
    /* Niente grafica vecchia mentre arriva la skin (Gianluca, 18 novembre 2026): finché il suo CSS non è caricato la pagina
       resta coperta dal colore della skin, poi compare con una dissolvenza breve. Al massimo 3 s, poi si mostra comunque. */
    var cop = document.createElement('style'); cop.setAttribute('data-evento-regola', 'copri-mentre-carica');
    cop.textContent = 'html[data-event-theme]:not(.evento-pronto){background:' + (ev.colore || '#120626') + '!important}' +
      'html[data-event-theme]:not(.evento-pronto) body{opacity:0!important}' +
      'html.evento-pronto body{transition:opacity .22s ease}' +
      '@media (prefers-reduced-motion: reduce){html.evento-pronto body{transition:none}}';
    (document.head || h).appendChild(cop);
    var pronto = function () { if (!h.classList.contains('evento-pronto')) requestAnimationFrame(function () { h.classList.add('evento-pronto'); }); };
    setTimeout(pronto, 3000);
    /* Primo ingresso nella Home con questa skin: la pagina resta coperta dal viola della copertina finché la copertina
       (temi/<skin>/entrata.js) non è pronta, così non si vedono schermi neri o bianchi. Sicurezza: al massimo 8 s. */
    if (ev.copertina && /\/girrr\/(index\.html)?$/.test(location.pathname)) {
      var prova = /(?:localhost|127\.0\.0\.1)$/.test(location.hostname) && q.get('entrata-prova') === '1', vista = false;
      try { vista = localStorage.getItem('nt_entrata_vista_2') === '1'; } catch (e) {}
      if (!vista || prova) {
        h.setAttribute('data-evento-primo', ev.id);
        var pre = document.createElement('link'); pre.rel = 'preload'; pre.as = 'image'; pre.href = new URL(ev.copertina, base).href;
        (document.head || h).appendChild(pre);
        var vel = document.createElement('style'); vel.setAttribute('data-evento-regola', 'velo-copertina');
        vel.textContent = 'html[data-evento-primo]{background:#140a2e!important}html[data-evento-primo] body{visibility:hidden!important}' +
          'html[data-evento-primo] body>.nt-ingresso{visibility:visible!important}';
        (document.head || h).appendChild(vel);
        setTimeout(function () { if (!document.querySelector('.nt-ingresso')) h.removeAttribute('data-evento-primo'); }, 8000);
      }
    }
    var l = document.createElement('link');
    l.rel = 'stylesheet'; l.href = new URL(ev.css, base).href; l.setAttribute('data-evento', ev.id);
    var cssTemaOK = false, cssTemaFallito = false;
    l.onerror = function () { cssTemaFallito = true; h.removeAttribute('data-event-theme'); h.removeAttribute('data-evento-primo'); h.classList.remove('girrr-b-senza-barra'); pronto(); };
    l.addEventListener('load', function () { cssTemaOK = true; pronto(); });   /* senza CSS niente tema a metà */
    (document.head || h).appendChild(l);
    /* Regola fissa di Gianluca (18 novembre 2026), per TUTTE le skin: l'avviso della nuova versione
       («È uscita la …») sta sempre in cima alla Home, subito sotto il titolo e sopra ogni altro blocco. */
    var r = document.createElement('style'); r.setAttribute('data-evento-regola', 'avviso-versione-in-cima');
    r.textContent = 'html[data-event-theme] body[data-v53="home"] .wrap>header.hero{order:-2!important}' +
      'html[data-event-theme] body[data-v53="home"] .wrap>.vv-avviso{order:-1!important;margin-top:0!important}';
    (document.head || h).appendChild(r);
    /* script facoltativo del tema (per esempio la barra in basso di Notte Tropicale): parte dopo il CSS, se il CSS non arriva no */
    function caricaScriptTema(fine) {
      if (!ev.js) { if (fine) fine(); return; }
      var s = document.createElement('script'); s.src = new URL(ev.js, base).href;
      s.async = true; s.setAttribute('data-evento', ev.id);
      if (fine) { s.onload = fine; s.onerror = fine; }
      (document.head || h).appendChild(s);
    }
    if (!introHome) {
      if (ev.js) l.addEventListener('load', function () { caricaScriptTema(); });
    } else {
      var bPronto = false, bFunziona = true, domPronto = document.readyState !== 'loading';
      var haCopertina = false, copertinaChiusa = true, partito = false;
      try { haCopertina = localStorage.getItem('nt_entrata_vista_2') !== '1'; } catch (e) { haCopertina = true; }
      copertinaChiusa = !haCopertina;
      document.addEventListener('nt-copertina-chiusa', function () {
        copertinaChiusa = true; verifica();
      }, { once: true });
      function verifica() {
        if (partito || !cssTemaOK || cssTemaFallito || !bPronto || !domPronto || !copertinaChiusa) return;
        partito = true;
        h.setAttribute('data-intro-state', 'grafica-originale');
        var ridotto = false;
        try { ridotto = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) {}
        function accendi(prontoB) {
          h.setAttribute('data-event-theme', ev.id);
          caricaScriptTema(prontoB);
        }
        function completo() { h.setAttribute('data-intro-state', 'completo'); }
        if (ridotto || !bFunziona || !window.OGirrrEntrataB) {
          accendi(); h.classList.remove('girrr-b-senza-barra'); completo(); return;
        }
        setTimeout(function () {
          if (!window.OGirrrEntrataB) { accendi(); h.classList.remove('girrr-b-senza-barra'); completo(); return; }
          h.setAttribute('data-intro-state', 'transizione');
          try {
            window.OGirrrEntrataB.avvia('nuvola', function (prontoB) {
              accendi(prontoB);
            }, completo);
          } catch (err) { accendi(); h.classList.remove('girrr-b-senza-barra'); completo(); }
        }, 1000);
      }
      if (!domPronto) document.addEventListener('DOMContentLoaded', function () { domPronto = true; verifica(); }, { once: true });
      l.addEventListener('load', verifica);
      var bCss = document.createElement('link'); bCss.rel = 'stylesheet';
      bCss.href = new URL('notte-tropicale/entrata-b/entrata-b.css', base).href;
      bCss.onerror = function () { bFunziona = false; };
      (document.head || h).appendChild(bCss);
      var bJs = document.createElement('script'); bJs.src = new URL('notte-tropicale/entrata-b/entrata-b.js', base).href;
      bJs.async = true;
      bJs.onload = function () { bPronto = true; verifica(); };
      bJs.onerror = function () { bFunziona = false; bPronto = true; verifica(); };
      (document.head || h).appendChild(bJs);
      if (haCopertina) {
        var ingresso = document.createElement('script');
        ingresso.src = new URL('notte-tropicale/entrata.js', base).href;
        ingresso.async = true; ingresso.setAttribute('data-nt-entrata', '');
        ingresso.onerror = function () { copertinaChiusa = true; h.removeAttribute('data-evento-primo'); verifica(); };
        (document.head || h).appendChild(ingresso);
      }
    }
  } catch (err) { try { document.documentElement.removeAttribute('data-event-theme'); } catch (e2) {} }
})();
