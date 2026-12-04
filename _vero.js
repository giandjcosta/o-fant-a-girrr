const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const B='https://giandjcosta.github.io/o-fant-a-girrr/';const out=process.argv[2];
for(const [pg,gv] of [['girrr/index.html','a'],['stadio/girrr/index.html','n'],['girrr/tabellone.html','a'],['stadio/girrr/tabellone.html','n'],['girrr/campo.html','a']])for(const [w,h] of [[320,640],[1280,800]]){
 const c=await b.newContext({viewport:{width:w,height:h}});await c.addInitScript(gv=>{try{if(!sessionStorage.getItem('_i')){localStorage.setItem('orr_gv',gv);localStorage.setItem('nt_entrata_vista_2','1');sessionStorage.setItem('_i','1')}}catch(e){}},gv);
 const p=await c.newPage();const err=[];p.on('pageerror',e=>err.push(e.message.slice(0,120)));p.on('console',m=>{if(m.type()==='error')err.push('console: '+m.text().slice(0,120))});
 await p.goto(B+pg+'?x='+Date.now(),{waitUntil:'load',timeout:45000});await p.waitForTimeout(4000);
 const ent=p.getByRole('button',{name:/^(Entra|Continua)/}).first();if(await ent.isVisible().catch(()=>false)){await ent.click();await p.waitForTimeout(3000)}
 const st=await p.evaluate(()=>({lat:document.documentElement.scrollWidth>document.documentElement.clientWidth,skin:(window.OGirrrEvento||{}).attivo,avviso:(document.querySelector('.vv-avviso')||{}).textContent?.trim().slice(0,40)||'',ui:[...document.scripts].map(s=>s.src).find(s=>/v55\/ui\.js/.test(s))?.split('?')[1]||'',sq:document.querySelectorAll('.sqlink').length}));
 if(w===1280)await p.screenshot({path:`${out}/vero-${pg.replace(/\//g,'-')}.png`});
 console.log(pg,w,JSON.stringify(st),'errori:',err.length,err.slice(0,3).join(' | '));await c.close()}
await b.close()})();
