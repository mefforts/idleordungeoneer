// Exercise the real title, appearance editor and persistent save. The
// fixture provides a worn armor set and measures native poses and pixels.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__room={
  equip(){data.ownedArmor=['melee_1'];data.equippedArmor='melee_1';refreshUI();},
  ready(){
   const base=$('wardrobeBase').checked,gear=base?{...data,equippedArmor:''}:data;
   return !!d3Fitting?.actor&&d3Fitting.actor.userData.lookKey===d3HeroSpec(gear).key&&!d3Fitting.failed;
  },
  measure(){
   const q=d3Fitting,c=$('wardrobeCanvas'),u=q.actor.userData;
   const ctx=c.getContext('2d'),pix=ctx.getImageData(0,0,c.width,c.height).data;
   let mark=0,visible=0;
   for(let i=0;i<pix.length;i+=4){
    if(pix[i+3]>80){visible++;mark=(Math.imul(16777619,mark)^(pix[i]<<16|pix[i+1]<<8|pix[i+2]))>>>0;}
   }
   const dyed={};for(const slot of u.slots)if(slot.visible)slot.traverseVisible(m=>{
    const d=m.material?.userData?.dye;if(d)dyed[slot.userData.equip_slot]=d.hue;
   });
   return {mark,visible,dyed,clip:u.animation,look:data.custom,eye:u.eyeStyle,kit:u.kit,
    head:u.slots.some(s=>s.visible&&s.userData.equip_slot==='headgear'),saved:data.equippedArmor,
    pose:c.dataset.fittingPose,focus:c.dataset.focus,angle:+c.dataset.angle,tool:u.labor?.items.size||0};
  },
  closed(){return !game.customizing&&!d3Fitting&&delve3D?.renderer.domElement.style.visibility!=='hidden';}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),entry='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(entry).length,2);
  rt.serveHTML(raw.replace(entry,()=>'('+fixture.toString()+')();'+entry));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.setDefaultTimeout(90000);
  p.on('pageerror',e=>{if(errors.length<10)errors.push(e.message);});
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID|Appearance preview fell/.test(m.text()))errors.push(m.text().slice(0,300));});
  const out=path.join(rt.resultsDir,'fitting-room');fs.mkdirSync(out,{recursive:true});
  const shot=async name=>{
   if(!process.env.ROOM_REVIEW)return;
   await p.screenshot({path:path.join(out,'new-'+name+'.jpg'),type:'jpeg',quality:96});
  };
  const tap=sel=>p.tap(sel),ready=()=>p.waitForFunction(()=>__room.ready());
  const state=async()=>{await ready();return p.evaluate(()=>__room.measure());};
  await p.goto(rt.baseURL,{timeout:120000});await tap('#introCustomize');await ready();
  await p.waitForFunction(()=>document.querySelectorAll('#wardrobePresets canvas[data-render-mode="sculpture"]').length===4);
  assert.ok((await state()).visible>1500);
  for(const [width,height] of [[390,844],[320,568],[568,320],[844,390],[1280,800]]){
   await p.setViewportSize({width,height});
   await p.waitForFunction(()=>{const c=document.getElementById('wardrobeCanvas');return Math.abs(c.width/c.height-c.clientWidth/c.clientHeight)<.025;});
   const layout=await p.evaluate(()=>{
    const r=s=>document.querySelector(s).getBoundingClientRect();
    const buttons=[...document.querySelectorAll('#wardrobe :is(button,label)')].filter(b=>b.offsetHeight);
    return {stage:r('#wardrobeCanvas').height,controls:buttons.length,
     cramped:buttons.filter(b=>b.offsetHeight<44||b.offsetWidth<44).map(b=>b.id||b.className),
     overflow:[...document.querySelectorAll('.wardrobe-dialog,.wardrobe-options,.wardrobe-display')].map(e=>e.scrollWidth-e.clientWidth),
     overlap:r('.wardrobe-options').top<r('.wardrobe-display').bottom-1&&r('.wardrobe-options').left<r('.wardrobe-display').right-1};
   });
   console.log(width,layout);
   assert.ok(layout.stage>130);assert.ok(layout.controls>=26);assert.deepEqual(layout.cramped,[]);
   assert.ok(layout.overflow.every(n=>n<2));assert.equal(layout.overlap,false);
   await shot(width);
  }
  await p.setViewportSize({width:390,height:844});await p.waitForTimeout(400);
  await tap('#fittingFace');await p.waitForFunction(()=>document.getElementById('wardrobeCanvas').dataset.focus==='face');
  let marks=new Set();
  for(let i=0;i<4;i++){
   await tap('[data-preset="'+i+'"]');const a=await state();marks.add(a.mark);assert.equal(a.look.hair,[0,3,4,1][i]);
   await shot('preset-'+i);
  }
  assert.equal(marks.size,4);
  await tap('[data-preset="0"]');
  for(const [category,count] of [['hair',6],['eyes',4]]){
   await tap('[data-category="'+category+'"]');assert.equal(await p.locator('#wardrobeStyles button:visible').count(),count);marks.clear();
   for(let i=0;i<count;i++){
    await p.locator('#wardrobeStyles button').nth(i).tap();const a=await state();
    assert.equal(a.look[category],i);marks.add(a.mark);assert.ok(a.visible>12000);await shot(category+'-'+i);
   }
   assert.equal(marks.size,count,'every style changes the rendered portrait');
  }
  await tap('#fittingLeft');assert.ok((await state()).angle<0);
  await tap('#fittingRight');assert.equal((await state()).angle,.2);
  await p.locator('#wardrobeCanvas').press('ArrowRight');assert.ok((await state()).angle>.4);
  await tap('#fittingFace');await p.waitForFunction(()=>document.getElementById('wardrobeCanvas').dataset.focus==='full');
  for(const key of ['chest','legs','boots']){
   await tap('#fittingFace');await p.waitForFunction(()=>document.getElementById('wardrobeCanvas').dataset.focus==='face');
   await tap('[data-category="'+key+'"]');
   await p.waitForFunction(()=>document.getElementById('wardrobeCanvas').dataset.focus==='full');
   assert.equal(await p.getAttribute('#fittingFace','aria-pressed'),'false');
  }
  for(const [i,key] of ['hair','eyes','chest','legs','boots','skin'].entries()){
   await tap('[data-category="'+key+'"]');const prev=await state();
   await p.locator('#wardrobeSwatches button').nth(i+2).tap();const a=await state();
   assert.notEqual(prev.mark,a.mark,key+' color changes pixels');const field=key==='eyes'?'eyeColor':key+'Color';assert.notEqual(a.look[field],prev.look[field]);
   if(['chest','legs','boots'].includes(key)){
    const changed=Object.keys(a.dyed).filter(k=>prev.dyed[k]!==a.dyed[k]);
    assert.ok(changed.some(k=>k.startsWith(key)),key);
    if(key==='legs')assert.equal(a.dyed.waist,a.look.legsColor,'thigh plates follow the leg dye');
    assert.ok(changed.every(k=>k.startsWith(key)||key==='chest'&&k.startsWith('shoulders')||key==='legs'&&k==='waist'),JSON.stringify(changed));
   }
  }
  await shot('custom');
  await p.evaluate(()=>__room.equip());await p.uncheck('#wardrobeBase');
  const worn=await state();assert.equal(worn.kit,'melee_1');assert.ok(worn.head);await shot('armor');
  await p.check('#wardrobeBase');const base=await state();assert.equal(base.kit,'');assert.equal(base.saved,'melee_1');assert.ok(!base.head);
  for(const pose of ['walk','attack','mine','smith','idle']){
   await tap('[data-pose="'+pose+'"]');
   await p.waitForFunction(v=>document.getElementById('wardrobeCanvas').dataset.fittingPose===v,pose);
   const a=await state();console.log(pose,a.clip,a.visible);assert.ok(a.visible>1500);assert.equal(a.tool>0,['mine','smith'].includes(pose));await shot(pose);
  }
  await tap('#fittingClassic');await p.waitForSelector('#wardrobe[data-room=classic]');
  assert.equal(await p.locator('#wardrobe [data-pose]:visible').count(),8);
  await tap('[data-pose="wood"]');await tap('#fittingClassic');await ready();
  assert.equal((await state()).pose,'idle');
  const custom=(await state()).look;await tap('#wardrobeDone');assert.equal(await p.evaluate(()=>__room.closed()),true);
  await p.reload({timeout:120000});await tap('#introCustomize');await ready();
  assert.deepEqual((await state()).look,custom);
  await p.keyboard.press('Escape');assert.equal(await p.evaluate(()=>__room.closed()),true);
  assert.deepEqual(errors,[]);console.log('Wardrobe passed on five layouts, six dyes, ten styles, classic mode, armor, labor and reload.');
 }finally{if(errors.length)console.log(errors.slice(0,3));await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
