/* 6.10.1 · Claude, 4 dicembre 2026 (segnalazione di Gianluca, video da iPhone): nella Curva la pagina saltava in alto dopo un like
   e, scorrendo, «a caso». Safari non tiene ferma la pagina quando cambia l'altezza di quello che sta sopra (post nuovi in cima,
   lista ridisegnata dopo un like, immagini che arrivano dopo): Chrome lo fa da solo, Safari no. Qui si fa a mano per tutti i
   browser: si ricorda il primo coro visibile sotto la barra e, se la lista cambia altezza, si riporta quel coro dov'era. */
(function () {
  var vista = document.getElementById('vista');
  if (!vista || !window.ResizeObserver) return;
  document.documentElement.style.overflowAnchor = 'none';   // un solo meccanismo, uguale in tutti i browser
  var anc = null, mio = false;
  function sotto() { var t = document.getElementById('top'); return t ? t.getBoundingClientRect().bottom : 0; }
  function prendi() {
    anc = null;
    if (window.scrollY < 1) return;
    var y0 = sotto(), els = vista.querySelectorAll('article.post[data-k]');
    for (var i = 0; i < els.length; i++) {
      var r = els[i].getBoundingClientRect();
      if (r.bottom > y0) { anc = { k: els[i].getAttribute('data-k'), top: r.top, url: location.href }; return; }
    }
  }
  function rimetti() {
    if (!anc || window.scrollY < 1 || anc.url !== location.href) return prendi();
    var el = null;
    try { el = vista.querySelector('article.post[data-k="' + (window.CSS && CSS.escape ? CSS.escape(anc.k) : anc.k) + '"]'); } catch (e) {}
    if (!el) return prendi();
    var d = el.getBoundingClientRect().top - anc.top;
    if (Math.abs(d) >= 1) { mio = true; window.scrollBy(0, d); }
    prendi();
  }
  addEventListener('scroll', function () { if (mio) { mio = false; return; } prendi(); }, { passive: true });
  new ResizeObserver(rimetti).observe(vista);
  prendi();
})();
