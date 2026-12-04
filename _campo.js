const { chromium } = require('playwright');const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.ttf':'font/ttf','.jpg':'image/jpeg'};
const root=path.resolve(process.argv[2]);const out=process.argv[3];
const s=http.createServer((q,res)=>{let n=decodeURIComponent(new URL(q.url,'http://x').pathname);if(n.endsWith('/'))n+='index.html';const f=path.join(root,n);if(!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404).end();return}res.writeHead(200,{'content-type':T[path.extname(f)]||''});res.end(fs.readFileSync(f))}).listen(0,async()=>{
const b=await chromium.launch();
for(const sk of ['off','inverno','notte-tropicale'])for(const comp of ['&giornata=9&partita=2']){
const c=await b.newContext({viewport:{width:1280,height:900}});
await c.route('**/*',r=>{const u=new URL(r.request().url()),h=u.hostname;if(h==='localhost')return r.continue();if(h==='fonts.googleapis.com')return r.fulfill({status:200,contentType:'text/css',body:''});if(h==='giandjcosta.github.io'){const f=path.join(root,u.pathname.slice(16));if(fs.existsSync(f))return r.fulfill({status:200,contentType:T[path.extname(f)]||'',headers:{'access-control-allow-origin':'*'},body:fs.readFileSync(f)})}return r.abort()});
await c.addInitScript(()=>{localStorage.setItem('fg',JSON.stringify({team:'Grodah',code:'x'}));localStorage.setItem('orr_gv','a');localStorage.setItem('nt_entrata_vista_2','1')});
const p=await c.newPage();await p.goto(`http://localhost:${s.address().port}/girrr/campo.html?evento=${sk}&evento-data=2026-12-03T12:00${comp}`,{waitUntil:'load'});await p.waitForTimeout(3500);
const r=await p.evaluate(()=>{const m=document.querySelector('.gamebtn.mia');if(!m)return {mia:false,n:document.querySelectorAll('.gamebtn').length,comp:document.body.dataset.comp||document.body.dataset.mode};const cs=getComputedStyle(m,'::before'),t=m.querySelector('.tua');return {mia:true,testo:m.textContent.slice(0,60),border:cs.borderColor,shadow:cs.boxShadow.slice(0,80),tua:t?getComputedStyle(t).display+' '+getComputedStyle(t).color:'-',comp:document.body.dataset.comp||document.body.dataset.mode}});
console.log(sk,comp||'campionato',JSON.stringify(r));
await p.screenshot({path:`${out}/campo-${sk}-p2.png`,clip:{x:0,y:0,width:1280,height:520}});await c.close()}
await b.close();s.close()});
