const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),online=fs.readFileSync(path.join(root,'online.html'),'utf8'),standalone=fs.readFileSync(path.join(root,'index.html'));
assert(online.length<standalone.length*.72);fs.mkdirSync(path.join(root,'test-results'),{recursive:true});
function fixture(){window.__onlineTest={
 async setup(){data.combatView3D=true;data.sculptureDetail=true;data.reducedMotion=true;closeDrawer();hideOverlay();game.scene='combat';game.status='running';game.manualPaused=true;game.menuPaused=true;data.floor=1;data.cleared=0;normalizeZone();resetRun();setScene('combat',false);render();
 await Promise.all(['heroCombat','grove','forest','understory'].map(k=>d3SculptureRequest(k)));
 await new Promise((resolve,reject)=>{const start=performance.now();function check(){if(D3_SCULPTURE_FLOORS.groveState==='ready')return resolve();if(performance.now()-start>30000)return reject(Error('Grove textures failed'));setTimeout(check,25)}check()});render();
 return {ready:['heroCombat','grove','forest','understory'].map(k=>D3_SCULPTURE_ASSETS[k].state),floor:D3_SCULPTURE_FLOORS.groveState,renderer:!!delve3D?.renderer,sculpt:delve3D?.player?.userData.sculpture,failed:!!delve3D?.sculptureFailed};},
 async crypt(){await Promise.all(['cryptCreatures','landmarks'].map(k=>d3SculptureRequest(k)));return ['cryptCreatures','landmarks'].map(k=>D3_SCULPTURE_ASSETS[k].state);},
 async ember(){await d3SculptureRequest('emberCreatures');return D3_SCULPTURE_ASSETS.emberCreatures.state;},
 async rift(){await d3SculptureRequest('riftCreatures');return D3_SCULPTURE_ASSETS.riftCreatures.state;},
 async regent(){await d3SculptureRequest('regent');return {state:D3_SCULPTURE_ASSETS.regent.state,error:D3_SCULPTURE_ASSETS.regent.error};},
 save(){data.gold=246813;data.savedAt=Date.now();__deepwell.save();return JSON.parse(localStorage.getItem('deepwell-prototype-v1')).gold;}
};}
const fixtureHTML=online.replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
assert.notEqual(fixtureHTML,online);
const hits=[],faults=new Set();
const server=http.createServer((req,res)=>{
 const u=new URL(req.url,'http://localhost'),f=u.pathname;
 if(f==='/online.html'){res.setHeader('Content-Type','text/html; charset=utf-8');res.end(fixtureHTML);return;}
 if(f==='/index.html'||f==='/'){res.setHeader('Content-Type','text/html; charset=utf-8');res.end(standalone);return;}
 if(!f.startsWith('/assets/')){res.writeHead(404);res.end();return;}
 const p=path.resolve(root,decodeURIComponent(f).slice(1)),assetRoot=path.join(root,'assets')+path.sep;
 if(!p.startsWith(assetRoot)||!fs.existsSync(p)||!fs.statSync(p).isFile()||!/\.(?:glb\.gz|bin|png|jpe?g|webp|gif|svg)$/i.test(p)){res.writeHead(404);res.end();return;}
 let b=fs.readFileSync(p);hits.push({name:path.basename(p),kind:f.startsWith('/assets/sculpture/')?'sculpture':'artwork',bytes:b.length,sha:u.searchParams.get('sha')});
 if(faults.has(path.basename(p))){b=Buffer.from(b);b[Math.floor(b.length/2)]^=1;}
 const mime={'.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp','.gif':'image/gif','.svg':'image/svg+xml'}[path.extname(p).toLowerCase()];
 res.setHeader('Content-Type',mime||'application/octet-stream');res.setHeader('Cache-Control','no-store');res.end(b);
});
(async()=>{await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const host='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--no-sandbox']});
 const errors=[];try{
  const p=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
  await p.goto(host+'/online.html',{timeout:120000});await p.click('#introDelve');
  const initial=await p.evaluate(()=>__onlineTest.setup());assert.deepEqual(initial.ready,['ready','ready','ready','ready']);assert.equal(initial.floor,'ready');assert.ok(initial.renderer&&initial.sculpt==='hero'&&!initial.failed,JSON.stringify(initial));
  const first=hits.slice();assert.ok(first.some(x=>x.name==='heroCombat.glb.gz'));assert.ok(first.some(x=>x.name==='shared-images.bin'));assert.ok(!first.some(x=>x.kind==='sculpture'&&/^(crypt|ember|foundry|rift|regent|landmarks|guardians)/.test(x.name)),JSON.stringify(first.filter(x=>x.kind==='sculpture')));
  assert.ok(first.every(x=>/^[a-f0-9]{64}$/.test(x.sha)));
  await p.screenshot({path:path.join(root,'test-results/online-combat.png')});
  await p.evaluate(()=>__deepwell.enterActivity('mine'));await p.waitForFunction(()=>[...document.querySelectorAll('#app img')].filter(im=>im.getClientRects().length).every(im=>im.complete&&im.naturalWidth>0),null,{timeout:30000});
  await p.evaluate(()=>__deepwell.showCodex());await p.waitForFunction(()=>[...document.querySelectorAll('.codex-item img')].every(im=>im.complete&&im.naturalWidth>0),null,{timeout:30000});
  await p.click('#codexClose');
  assert.deepEqual(await p.evaluate(()=>__onlineTest.crypt()),['ready','ready']);
  assert.ok(hits.some(x=>x.name==='cryptCreatures.glb.gz'));assert.ok(hits.filter(x=>x.name==='shared-images.bin').length===1);
  assert.ok(!hits.some(x=>x.name==='emberCreatures.glb.gz'));assert.equal(await p.evaluate(()=>__onlineTest.ember()),'ready');assert.equal(hits.filter(x=>x.name==='emberCreatures.glb.gz').length,1);assert.equal(hits.filter(x=>x.name==='shared-images.bin').length,1);
  assert.ok(!hits.some(x=>x.name==='riftCreatures.glb.gz'));assert.equal(await p.evaluate(()=>__onlineTest.rift()),'ready');assert.equal(hits.filter(x=>x.name==='riftCreatures.glb.gz').length,1);assert.equal(hits.filter(x=>x.name==='shared-images.bin').length,1);
  faults.add('regent.glb.gz');const corrupted=await p.evaluate(()=>__onlineTest.regent());assert.equal(corrupted.state,'failed');assert.match(corrupted.error,/content mismatch/);
  assert.equal(hits.filter(x=>x.name==='regent.glb.gz').length,2);
  assert.equal(await p.evaluate(()=>__onlineTest.save()),246813);
  await p.goto(host+'/index.html',{timeout:120000});await p.waitForFunction(()=>window.__deepwell);assert.equal(await p.evaluate(()=>__deepwell.getState().data.gold),246813);
  assert.deepEqual(errors,[]);console.log('Fast online edition actual phone viewport: only active catalogs loaded; shared dictionary once; invalid bytes rejected; original save shared',JSON.stringify({initial,initialBytes:first.reduce((n,v)=>n+v.bytes,0),initialSculptureBytes:first.filter(x=>x.kind==='sculpture').reduce((n,v)=>n+v.bytes,0),artworkRequests:hits.filter(x=>x.kind==='artwork').length,hits:hits.filter(x=>x.kind==='sculpture'),standaloneBytes:standalone.length,onlineBytes:Buffer.byteLength(online)}));
 }finally{await browser.close();await new Promise(resolve=>server.close(resolve));}
})().catch(e=>{console.error(e);server.close();process.exit(1)});
