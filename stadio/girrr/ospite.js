/* Modalità ospite: si entra con ?ospite=1, resta attiva per la scheda. Sola lettura: dello Spogliatoio solo le schede pubbliche; niente scambi né Totogirrr. */
(function(){
 var on=false;
 try{if(/[?&]ospite\b/.test(location.search))sessionStorage.setItem('ospite','1');on=sessionStorage.getItem('ospite')==='1'}catch(e){on=/[?&]ospite\b/.test(location.search)}
 if(!on)return;
 if(/\/girrr\/(index\.html)?$/.test(location.pathname))document.documentElement.classList.add('osp-home');
 if(window.OSPITE)return;window.OSPITE=true;
 if(/totogirrr\.html$/.test(location.pathname)){location.replace('index.html');return}
 var st=document.createElement('style');
 st.textContent='a[href^="totogirrr"],.lg-leghe,#mst,.c.bet{display:none!important}.osp-gm{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);transform:translateX(-50%);z-index:60;box-shadow:0 2px 10px rgba(0,0,0,.3);pointer-events:none;animation:ospin var(--girrr-cambio,.32s) var(--girrr-curva,ease) both;transition:opacity var(--girrr-lento,.6s) var(--girrr-curva,ease);display:block;width:max-content;max-width:calc(100% - 32px);margin:0;}.osp-gm.via{opacity:0}@keyframes ospin{from{opacity:0;transform:translate(-50%,8px)}to{opacity:1;transform:translate(-50%,0)}}@media(prefers-reduced-motion:reduce){.osp-gm{animation:none;transition:none}}.osp-gm{background:#ffd166;color:#1d2a52;font:800 11px/1 Inter,system-ui,sans-serif;letter-spacing:.12em;padding:6px 12px;border-radius:999px;text-transform:uppercase}/* Ospite · Stadio: riquadri compatti, tutti e quattro in una riga da tablet in su, 2+2 sul telefono */@media(min-width:821px){html.osp-home .cards{grid-template-columns:repeat(4,minmax(0,1fr))!important}}@media(max-width:820px){html.osp-home .cards{grid-template-columns:repeat(2,minmax(0,1fr))!important}}';
 document.head.appendChild(st);
 document.addEventListener('DOMContentLoaded',function(){
  if(!document.documentElement.classList.contains('osp-home')||document.querySelector('.osp-gm'))return;try{if(sessionStorage.getItem('ospite-visto')==='1')return;sessionStorage.setItem('ospite-visto','1')}catch(e){}var b=document.createElement('div');b.className='osp-gm';b.setAttribute('role','status');b.textContent='Guest Mode';document.body.appendChild(b);setTimeout(function(){b.classList.add('via');setTimeout(function(){b.remove()},700)},3000);/* 6.9: solo nella Home, 3 secondi, una volta per visita */
 });
})();
