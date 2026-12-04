/* O Girrr · Il Riavvolto nella Home (Claude, 4 dicembre 2026, richiesta di Gianluca: in cima alla Home, come su Spotify).
   Sotto il titolo e sotto l'avviso della versione (che resta sempre il primo blocco): «Il tuo Riavvolto 2026» e una fila
   di tre copertine che scorre solo di lato: Le tue storie, la tua squadra, In breve. Si aprono nel Riavvolto a storie,
   già sulla squadra di chi è entrato con il codice (si usa solo il nome della squadra, mai il codice).
   «Nuovo» sulla prima copertina finché non lo apri. Lega dritta e rossa, Stadio arrotondato e oro. */
(function () {
  if (window.__girrrRiavvolto) return; window.__girrrRiavvolto = 1;
  if (Date.now() >= Date.parse('2027-01-07T00:00:00+01:00')) return;   // nella Home fino al 6 gennaio compreso, ora italiana (Gianluca, 4 dicembre 2026); poi va via
  var io = document.currentScript, base = io && io.src ? io.src : location.href;
  var DOVE = new URL('../../riavvolto/', base).href;   // sul sito la storia sta in riavvolto/, alla radice
  var stadio = /\/stadio\//.test(location.pathname);
  var visto = false, squadra = '';
  var fg = {};
  try { visto = localStorage.getItem('girrr-riavvolto-visto') === '1'; fg = JSON.parse(localStorage.getItem('fg') || '{}') || {}; } catch (e) {}
  squadra = fg.team && fg.code ? fg.team : '';   // solo chi è entrato con il codice; sotto si controlla che sia quello giusto
  var acc = stadio ? 'var(--girrr-oro,#ffd166)' : 'var(--girrr-rosso,#d62839)';
  var ang = stadio ? '12px' : '4px 14px 14px 4px';
  var css = 'body[data-v53="home"] .wrap>.rv-sezione{order:1!important}' + /* le skin mettono in fondo i blocchi che non conoscono (order:20): il Riavvolto resta sotto l’avviso */
    '.rv-sezione{margin:0 0 16px;opacity:0;transform:translateY(6px);transition:opacity var(--girrr-cambio,.32s),transform var(--girrr-cambio,.32s)}.rv-sezione.su{opacity:1;transform:none}' +
    '.rv-testa{display:flex;align-items:center;gap:12px;margin-bottom:10px;text-decoration:none;color:inherit}' +
    '.rv-icona{flex:none;display:grid;place-items:center;width:52px;height:52px;border-radius:' + ang + ';background:#121016;overflow:hidden;' +
    'background-image:repeating-radial-gradient(circle at 50% 50%,rgba(205,245,100,.0) 0 7px,rgba(205,245,100,.55) 8px 9px,rgba(61,139,255,0) 10px 15px)}' +
    '.rv-icona b{font:900 15px/1 Inter,system-ui,sans-serif;letter-spacing:-.04em;color:#cdf564;text-shadow:0 0 10px rgba(205,245,100,.7)}' +
    '.rv-testa small{display:block;font-size:13px;opacity:.75}' +
    '.rv-testa strong{display:block;font-weight:900;font-size:20px;line-height:1.15;letter-spacing:-.01em}' +
    '.rv-fila{display:flex;gap:12px;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:2px;overscroll-behavior-x:contain}' +
    '.rv-fila::-webkit-scrollbar{display:none}' +
    '.rv-carta{flex:none;width:min(42vw,180px);scroll-snap-align:start;text-decoration:none;color:inherit}' +
    '.rv-cop{position:relative;display:flex;align-items:center;justify-content:center;aspect-ratio:1;border-radius:' + ang + ';overflow:hidden;padding:12px;text-align:center;' +
    'box-shadow:0 8px 20px rgba(0,0,0,.35);transition:transform var(--girrr-tocco,.15s)}' +
    '.rv-carta:hover .rv-cop,.rv-carta:focus-visible .rv-cop{transform:scale(1.03)}' +
    '.rv-cop b{position:relative;font:900 clamp(19px,6vw,26px)/1 Inter,system-ui,sans-serif;letter-spacing:-.04em}' +
    '.rv-c1{background:#2a1361;background-image:radial-gradient(ellipse 48% 34% at 50% 50%,#2a1361 0 97%,transparent 100%),repeating-radial-gradient(ellipse 120% 70% at 50% 50%,#7b2ff7 0 10px,#cdf564 11px 14px,#3d8bff 15px 20px,#2a1361 21px 30px)}' +
    '.rv-c1 b{color:#b9a4ff;text-shadow:0 2px 0 #2a1361}' +
    '.rv-c2{background:#121016;background-image:radial-gradient(circle at 20% 110%,#f573a0,transparent 55%),radial-gradient(circle at 90% 0%,#ff8a1f,transparent 50%)}' +
    '.rv-c2 b{color:#fff}' +
    '.rv-c3{background:#121016;background-image:linear-gradient(160deg,transparent 40%,#1ed760 62%,#4cd7f6 74%,#cdf564 86%)}' +
    '.rv-c3 b{color:#f573a0;align-self:flex-start;margin-top:6px}' +
    '.rv-c3 i{position:absolute;left:0;right:0;bottom:-6px;font:900 clamp(40px,13vw,58px)/1 Inter,system-ui,sans-serif;font-style:italic;letter-spacing:-.06em;color:#121016}' +
    '.rv-nuovo{position:absolute;top:8px;left:8px;background:#cdf564;color:#121016;border-radius:999px;padding:2px 8px;font:800 11px Inter,system-ui,sans-serif}' +
    '.rv-carta>small{display:block;margin-top:6px;font-size:13px;line-height:1.3;opacity:.8}' +
    '@media (prefers-reduced-motion:reduce){.rv-sezione,.rv-cop{transition:none;transform:none}}';
  function E(t) { return String(t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function link(parte) {
    var q = [];
    if (parte) q.push('parte=' + parte);
    return DOVE + (q.length ? '?' + q.join('&') : '');
  }
  function carta2(t) { return (t ? 'Il Girrr di ' + E(t) : 'La tua squadra') + '</b></span><small>' + (t ? 'La tua stagione, in sette storie.' : 'Entra con il tuo codice e guarda la tua stagione.'); }
  // Il codice si controlla come nel resto della Home (hshF e lock di data.json); nel Lab vale il codice di prova.
  function hshF(t) { var h = 2166136261, i; for (i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
  function controlla(sez) {
    if (!squadra || (/\/lab\//.test(location.pathname) && fg.code === 'codice-solo-del-test')) return;
    fetch(new URL('../../data.json', base).href).then(function (r) { return r.json(); }).then(function (d) {
      if (d.lock && hshF(squadra + '|' + String(fg.code).toUpperCase()) === d.lock[squadra]) return;
      squadra = ''; var c = sez.querySelectorAll('.rv-carta')[1]; if (c) c.innerHTML = '<span class="rv-cop rv-c2"><b>' + carta2('') + '</small>';
    }).catch(function () {});
  }
  function metti() {
    var hero = document.querySelector('.hero');
    if (!hero || !hero.parentNode || document.querySelector('.rv-sezione')) return;
    var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
    var sez = document.createElement('section');
    sez.className = 'rv-sezione'; sez.setAttribute('aria-label', 'Il tuo Riavvolto 2026');
    sez.innerHTML =
      '<a class="rv-testa" href="' + link('') + '"><span class="rv-icona" aria-hidden="true"><b>2026</b></span>' +
      '<span><small style="color:' + acc + '">Scopri di più</small><strong>Il tuo Riavvolto 2026</strong></span></a>' +
      '<div class="rv-fila">' +
      '<a class="rv-carta" href="' + link('') + '"><span class="rv-cop rv-c1">' + (visto ? '' : '<span class="rv-nuovo">Nuovo</span>') + '<b>Le tue<br>storie</b></span><small>Rivivi la stagione fin qui.</small></a>' +
      '<a class="rv-carta" href="' + link('tua') + '"><span class="rv-cop rv-c2"><b>' + carta2(squadra) + '</small></a>' +
      '<a class="rv-carta" href="' + link('breve') + '"><span class="rv-cop rv-c3"><b>In breve</b><i aria-hidden="true">2026</i></span><small>Il riepilogo da mandare nel gruppo.</small></a>' +
      '</div>';
    [].forEach.call(sez.querySelectorAll('a'), function (a) { a.addEventListener('click', function () { try { localStorage.setItem('girrr-riavvolto-visto', '1'); } catch (e) {} }); });
    // Sotto il titolo e sotto l'avviso della versione: se l'avviso arriva dopo, versioni.js lo mette subito sotto il titolo, sopra a questo.
    var dopo = hero.nextElementSibling && hero.nextElementSibling.classList.contains('vv-avviso') ? hero.nextElementSibling : hero;
    dopo.parentNode.insertBefore(sez, dopo.nextSibling);
    requestAnimationFrame(function () { requestAnimationFrame(function () { sez.classList.add('su'); }); });
    controlla(sez);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', metti); else metti();
})();
