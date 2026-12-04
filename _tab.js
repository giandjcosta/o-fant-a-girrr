const { chromium } = require('playwright');const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.ttf':'font/ttf','.jpg':'image/jpeg'};
const root=path.resolve(process.argv[2]);const out=process.argv[3];
const s=http.createServer((q,res)=>{let n=decodeURIComponent(new URL(q.url,'http://x').pathname);if(n.endsWith('/'))n+='index.html';const f=path.join(root,n);if(!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404).end();return}res.writeHead(200,{'content-type':T[path.extname(f)]||''});res.end(fs.readFileSync(f))}).listen(0,async()=>{
const b=await chromium.launch();
for(const sk of ['off','inverno'])for(const [gr,pg,gv] of [['lega','girrr/tabellone.html','a'],['stadio','stadio/girrr/tabellone.html','n']]){
const c=await b.newContext({viewport:{width:1280,height:900},deviceScaleFactor:2});const err=[];
await c.route('**/*',r=>{const u=new URL(r.request().url()),h=u.hostname;if(h==='localhost')return r.continue();if(h==='fonts.googleapis.com')return r.fulfill({status:200,contentType:'text/css',body:''});if(h==='giandjcosta.github.io'){const f=path.join(root,u.pathname.slice(16));if(fs.existsSync(f))return r.fulfill({status:200,contentType:T[path.extname(f)]||'',headers:{'access-control-allow-origin':'*'},body:fs.readFileSync(f)})}return r.abort()});
await c.addInitScript(gv=>{localStorage.setItem('orr_gv',gv)},gv);
const p=await c.newPage();p.on('pageerror',e=>err.push(e.message));
await p.goto(`http://localhost:${s.address().port}/${pg}?evento=${sk}&evento-data=2026-12-03T12:00`,{waitUntil:'load'});await p.waitForTimeout(3000);
const a=p.locator('.sqlink').nth(1);await a.scrollIntoViewIfNeeded();const bb=await a.boundingBox();
const prima=await a.evaluate(e=>getComputedStyle(e).backgroundSize);
await p.mouse.move(bb.x+5,bb.y+bb.height/2);await p.waitForTimeout(140);
const meta=await a.evaluate(e=>getComputedStyle(e).backgroundSize);
await p.screenshot({path:`${out}/tab-${sk}-${gr}-meta.png`,clip:{x:bb.x-40,y:bb.y-14,width:bb.width+120,height:bb.height+28}});
await p.waitForTimeout(500);const fine=await a.evaluate(e=>[getComputedStyle(e).backgroundSize,getComputedStyle(e).color]);
await p.screenshot({path:`${out}/tab-${sk}-${gr}-fine.png`,clip:{x:bb.x-40,y:bb.y-14,width:bb.width+120,height:bb.height+28}});
console.log(sk,gr,'prima',prima,'meta',meta,'fine',fine.join(' '),'errori',err.length);await c.close()}
await b.close();s.close()});
