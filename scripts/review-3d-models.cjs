/* Render the actual game mesh catalogue, rather than an unrelated concept image. */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined,headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try{const page=await browser.newPage({viewport:{width:1680,height:1380},deviceScaleFactor:1}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 const html=`<!doctype html><html><head><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;background:#18232b;color:#f3e7ce;font-family:system-ui,sans-serif;padding:26px 32px;}h1{font-weight:650;font-size:36px;letter-spacing:-1px;margin:0 0 3px}header p{color:#afb9bc;margin:0 0 18px;font-size:16px}section{margin:0 0 12px;}h2{font-size:18px;font-weight:650;letter-spacing:1.4px;text-transform:uppercase;margin:0 0 6px;color:var(--accent)}.grid{display:grid;grid-template-columns:repeat(6,1fr) repeat(3,1.12fr);gap:6px}.card{min-width:0;border:1px solid #ffffff14;background:linear-gradient(145deg,var(--back),#202a32);border-radius:6px;overflow:hidden}.card.boss{border-color:var(--accent)}.card img{display:block;width:100%;height:181px;object-fit:contain}.name{font-size:14px;font-weight:600;min-height:37px;display:flex;align-items:center;justify-content:center;text-align:center;padding:3px 6px;color:#f5eacb}.footer{display:flex;align-items:center;gap:12px;margin-top:16px}.footer img{width:128px;height:128px;background:#33454a;border:1px solid #ffffff22;border-radius:6px}.footer div{max-width:190px;color:#adbdc1;font-size:14px}.footer b{display:block;color:#f3e7ce;font-size:17px}
 </style></head><body><header><h1>Idle or Dungeoneer — Bestiary</h1><p>3D art direction / v12.3 · actual in-game meshes · six species and three guardians per biome</p></header><main></main><footer class="footer"><div><b>The Dungeoneer</b>Equipment silhouettes</div></footer></body></html>`;
 await page.setContent(html);
 await page.addScriptTag({path:path.resolve('node_modules/three/build/three.min.js')});
 await page.addScriptTag({content:fs.readFileSync('src/combat-3d.js','utf8')+'\n'+fs.readFileSync('src/combat-models.js','utf8')+'\n'+fs.readFileSync('src/combat-environment-3d.js','utf8')});
 const metrics=await page.evaluate(()=>{
 const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});renderer.setSize(320,320);renderer.setClearColor(0,0);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;
 const hemi=new THREE.HemisphereLight(0xd1e3ff,0x59445c,1.35),sun=new THREE.DirectionalLight(0xffe1bc,1.65),rim=new THREE.DirectionalLight(0x85c5d9,.7);sun.position.set(-360,600,-250);rim.position.set(180,150,500);
 const scene=new THREE.Scene();scene.add(hemi,sun,rim);const camera=new THREE.OrthographicCamera(-1,1,1,-1,.5,3000);delve3D={geo:d3Geometries(),mats:new Map(),models:new Map(),shadowMat:new THREE.MeshBasicMaterial({transparent:true,opacity:0})};
 function snap(model){
  model.updateMatrixWorld(true);const bound=new THREE.Box3().setFromObject(model),c=bound.getCenter(new THREE.Vector3()),size=bound.getSize(new THREE.Vector3()),scale=Math.max(size.x,size.y,size.z)*.67;
  camera.left=-scale;camera.right=scale;camera.top=scale;camera.bottom=-scale;camera.position.set(c.x+105,c.y+100,c.z+290);camera.lookAt(c);camera.updateProjectionMatrix();
  scene.add(model);renderer.render(scene,camera);const result=renderer.domElement.toDataURL();scene.remove(model);return result;
 }
 const labels=['Overgrowth','Embervault','Crypt','Rift'],acc=['#c2d58e','#ffb576','#d5c3e3','#a7e5df'],back=['#34483c','#4a353a','#423b51','#314c62'];let pieces=0,peak=0;
 for(let k=0;k<4;k++){const section=document.createElement('section');section.style.setProperty('--accent',acc[k]);section.style.setProperty('--back',back[k]);section.innerHTML='<h2>'+labels[k]+'</h2><div class="grid"></div>';document.querySelector('main').append(section);const grid=section.querySelector('.grid');
  for(let i=0;i<9;i++){const rank=i<6?0:i-5,model=d3Creature(k,i%6,rank,false),name=rank?D3_BOSSES[k][rank-1]:D3_SPECIES[k][i];const card=document.createElement('div');card.className='card'+(rank?' boss':'');const im=document.createElement('img');im.src=snap(model);card.append(im);const cap=document.createElement('div');cap.className='name';cap.textContent=name;card.append(cap);grid.append(card);
   const cached=d3CachedCreature(k,i%6,rank,false);let count=0;cached.traverse(o=>{if(o.isMesh)count++;});pieces+=count;peak=Math.max(peak,count);
  }
 }
 for(const [w,kit] of [['sword','melee_1'],['greatsword','melee_3'],['polearm','melee_2'],['shield','ranged_1'],['bow','ranged_3'],['staff','magic_3']]){const h=d3Hero({equippedArmor:kit});d3EquipHero(h,w,3);const im=document.createElement('img');im.src=snap(h);im.alt=w;document.querySelector('footer').append(im);}
 return {models:36,meanDrawCalls:Math.round(pieces/36),peakDrawCalls:peak};});
 await page.waitForTimeout(250);await page.screenshot({path:process.argv[2]||'test-results/bestiary.png',fullPage:true});if(errors.length)throw Error(errors.join('\n'));console.log(metrics);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
