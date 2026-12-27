const fs=require('node:fs'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs'),{playerFixture}=require('./player-fixture.cjs'),{workshopFixture}=require('./workshop-fixture.cjs');
const {instrumentAvatar}=require('./arm-layer-fixture.cjs');
(async()=>{const runtime=await createRuntime(),errors=[],passed=[];try{
 const html=fs.readFileSync('index.html','utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+workshopFixture.toString()+')();('+playerFixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');const p=await runtime.browser.newPage({viewport:{width:1440,height:1000}});p.on('pageerror',e=>errors.push(e.message));runtime.serveHTML(html);await p.goto(runtime.baseURL,{timeout:120000});await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));await p.evaluate(()=>__playerTest.ready());
 const fixtures=await p.evaluate(()=>__playerTest.fixtures());assert.equal(fixtures.keys.length,68);assert.equal(fixtures.metrics.style,'illustrated-2d');assert.equal(fixtures.rasterImages,8);assert.deepEqual(fixtures.metrics.physicalSlots,['head','shoulders','chest','legs','boots','gloves']);for(const id of fixtures.armor)for(const part of fixtures.metrics.physicalSlots)assert.ok(fixtures.keys.includes('armor-'+id+'-'+part));assert.equal(new Set(fixtures.tools.map(t=>t.key)).size,8);
 passed.push('All 60 illustrated body/clothing parts and eight tools are available; all nine armor sets have separate head, shoulder, chest, leg, boot and glove parts');
 const parts=fs.readdirSync('assets/player/parts').sort();assert.deepEqual(parts.map(file=>file.replace(/\.(svg|webp)$/,'')).sort(),[...fixtures.keys].sort());
 const vectors=parts.filter(file=>file.endsWith('.svg')).map(file=>({file,src:'data:image/svg+xml;base64,'+fs.readFileSync('assets/player/parts/'+file).toString('base64')}));
 const exported=await p.evaluate(async parts=>Promise.all(parts.map(async part=>{
  const image=new Image();image.src=part.src;await image.decode();const canvas=document.createElement('canvas');canvas.width=canvas.height=256;const c=canvas.getContext('2d');c.drawImage(image,8,8,240,240);const pixels=c.getImageData(0,0,256,256).data;let visible=0;for(let i=3;i<pixels.length;i+=4)if(pixels[i]>28)visible++;return {file:part.file,visible,corner:pixels[3]};
 })),vectors);assert.equal(exported.length,60);assert.ok(exported.every(part=>part.visible>500&&part.corner===0),JSON.stringify(exported));
 passed.push('All 60 standalone SVG parts decode with visible art and transparent backgrounds; the exported catalog exactly matches the live renderer');
 const joints=await p.evaluate(()=>__playerTest.joints());assert.ok(joints.samples>5000);assert.ok(joints.maxArmError<1e-7,JSON.stringify(joints));assert.ok(joints.maxLegError<1e-7,JSON.stringify(joints));assert.ok(joints.maxGripError<1e-7,JSON.stringify(joints));assert.deepEqual(joints.failures,[]);
 const string=await p.evaluate(()=>__playerTest.bowString());assert.equal(string.bakedStringAlpha,0);assert.ok(string.woodAlpha>0);
 const rest=await p.evaluate(()=>__playerTest.resting());assert.ok(rest.every(r=>r.back.y>=r.hip+8&&r.main.y>r.hip+4));
 passed.push('More than 5,000 moving poses keep fixed arm/leg lengths, connected joints and exact two-handed grips; free hands rest below the waist');
 const clips=await p.evaluate(()=>__playerTest.continuity());assert.equal(clips.length,8);assert.ok(clips.every(c=>c.travel>5&&c.largestStep<3),JSON.stringify(clips));
 const blending=await p.evaluate(()=>{
  let mismatch=0,endStep=0;for(const pose of ['mine','smith','wood','fletch','ward','rune','polish','scavenge'])for(let i=0;i<=10;i++){const base={pose,workPhase:.65,workBlend:i/10},a=DeepwellAvatar.poseRig({...base,working:true}),b=DeepwellAvatar.poseRig({...base,working:false});mismatch=Math.max(mismatch,Math.hypot(a.main.x-b.main.x,a.main.y-b.main.y),Math.hypot(a.back.x-b.back.x,a.back.y-b.back.y));}
  for(const weapon of ['sword','shield','polearm','greatsword','bow','staff']){const a=DeepwellAvatar.poseRig({pose:'combat',attack:0,data:{weaponType:weapon}}),b=DeepwellAvatar.poseRig({pose:'combat',attack:.0001,data:{weaponType:weapon}});endStep=Math.max(endStep,Math.hypot(a.main.x-b.main.x,a.main.y-b.main.y),Math.hypot(a.back.x-b.back.x,a.back.y-b.back.y));}return {mismatch,endStep};
 });assert.ok(blending.mismatch<1e-6,JSON.stringify(blending));assert.ok(blending.endStep<.02,JSON.stringify(blending));
 passed.push('Eight continuous work cycles have smooth hand paths; entry/release blends agree in both directions and all six weapon attacks return smoothly to rest');
 const seams=await p.evaluate(()=>__playerTest.attackSeams());assert.equal(seams.length,72);assert.deepEqual(seams.filter(r=>r.startGap>.02||r.endGap>.02||r.startAngle>.01||r.endAngle>.01||r.maxStep>8.5),[]);
 passed.push('All six weapon clips enter and leave without hand, elbow or weapon jumps in 72 movement/dash/facing combinations; the drawn bow releases continuously');
 const detailLanes=await p.evaluate(()=>__playerTest.detailWorkLanes());assert.equal(detailLanes.length,2);assert.ok(detailLanes.every(r=>r.samples===25200&&r.crossings===0&&r.minSeparation>=14&&r.minWristGap>=16),JSON.stringify(detailLanes));
 passed.push('50,400 rune-engraving and gem-cutting poses keep both arms and wrists apart through full loops, five cycle variations, both flourishes, entry/release blends and reduced motion');
 const contacts=await p.evaluate(()=>__playerTest.workContacts());assert.equal(contacts.length,4);assert.ok(contacts.every(r=>r.contacts>=12&&r.maxMiss<.1&&r.supportGap<6),JSON.stringify(contacts));
 const bounds=await p.evaluate(()=>__playerTest.toolBounds());assert.ok(bounds.every(r=>r.left>=r.bound.left&&r.right<=r.bound.right),JSON.stringify(bounds));
 const lifted=await p.evaluate(()=>['mine','smith','wood'].map(pose=>{const r=DeepwellAvatar.poseRig({pose,working:true,workPhase:.24,data:__deepwell.getState().data});return {pose,elbow:r.frontArm.elbow.y,wrist:r.main.y};}));assert.ok(lifted.every(r=>r.elbow>r.wrist+8),JSON.stringify(lifted));
 assert.ok(clips.filter(r=>['fletch','rune','polish'].includes(r.pose)).every(r=>r.travel>=9));assert.ok(clips.find(r=>r.pose==='ward').travel<9,'Weaving keeps a short shuttle pass within separate wrist lanes');
 passed.push('Raised tools keep the working elbow below the hand; carving/engraving/gem tools meet their workpiece, scavenging reaches the ground, and whole tool sprites remain within phone scene bounds');
 const layers=await p.evaluate(()=>__playerTest.layers());assert.equal(layers.length,540);assert.deepEqual(layers.filter(r=>!r.neckConnected||r.detached.length||r.visiblePixels<=1000),[]);
 const mix=await p.evaluate(()=>__playerTest.mix());assert.deepEqual(mix.pieces,{head:'magic_2',shoulders:'melee_2',chest:'ranged_1',legs:'ranged_2',boots:'base',gloves:'melee_1'});
 passed.push('Head, neck and torso stay visibly connected in 540 outfit, activity and facing combinations; the renderer can resolve each physical armor slot independently');
 const avatarSource=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1];assert.equal(avatarSource,fs.readFileSync('src/avatar-rig.js','utf8'));await p.addScriptTag({content:instrumentAvatar(avatarSource)});
 await p.evaluate(async()=>{__armLayerGlobal.DeepwellAvatar.setAssets(__playerTest.toolAssets());await Promise.all(__armLayerGlobal.DeepwellAvatar.images().map(image=>image.decode()));});
 const occlusion=await p.evaluate(()=>{
  const totals={cases:0,armCrossings:0,armErrors:0,farGrips:0,farGripErrors:0,nearGrips:0,nearGripErrors:0},failures=[],data=__deepwell.getState().data;
  for(const pose of ['mine','smith','wood','fletch','ward','rune','polish','scavenge'])for(const facing of [-1,1])for(const armor of ['','melee_2','ranged_2','magic_2'])for(const state of [...[.12,.31,.65,.87].map(workPhase=>({workPhase})),...[0,1].flatMap(variant=>[.25,.5,.75].map(progress=>({workPhase:.65,bonusReaction:{variant,progress}})))]){
   const options={pose,time:1.5,working:true,workBlend:1,facing,...state,data:{...data,equippedArmor:armor,enchant:0}},rig=DeepwellAvatar.poseRig(options),sample=__armLayerGlobal.armLayerProbe.capture(options);totals.cases++;for(const [key,value]of Object.entries(sample))totals[key]+=value;
   if(sample.armErrors||sample.farGripErrors||sample.nearGripErrors)failures.push({pose,facing,armor,...state,...sample});
   if(rig.tool&&rig.gripOffset&&Math.hypot(rig.gripOffset.x,rig.gripOffset.y)>rig.tool.height*(1-rig.tool.grip[1]))failures.push({pose,facing,reason:'Supporting grip beyond handle'});
  }return {...totals,failures};
 });assert.equal(occlusion.cases,640);assert.ok(occlusion.armCrossings>1000&&occlusion.farGrips>0&&occlusion.nearGrips>1000,JSON.stringify(occlusion));assert.deepEqual(occlusion.failures,[]);
 passed.push('640 work and bonus poses across both facings and four material families keep the far palm behind the near forearm, both grips above their shaft, and the supporting grip within the handle');
 const coverage=await p.evaluate(()=>__playerTest.workArmCoverage());assert.equal(coverage.length,32);
 // Cuffs and the near hand can cover a few samples. A missing upper arm cannot
 // hide in that allowance, even if the torso joins its alpha mask to the wrist.
 assert.deepEqual(coverage.filter(row=>row.covered/row.total<.8),[]);
 for(const pose of new Set(coverage.map(row=>row.pose))){const rows=coverage.filter(row=>row.pose===pose),covered=rows.reduce((n,row)=>n+row.covered,0),total=rows.reduce((n,row)=>n+row.total,0);assert.ok(covered/total>.9,JSON.stringify({pose,covered,total}));}
 passed.push('Travel-clothes upper arms stay visibly connected below their sleeves in 4,608 pixel probes across eight work loops, 48 phases, both facings and two display scales');
 await p.setViewportSize({width:390,height:844});await p.evaluate(()=>__workshopTest.motion('mine','melee_1'));await p.waitForTimeout(250);const start=await p.evaluate(()=>__workshopTest.pose('mine',.1));assert.ok(start.main.x>0);await p.locator('#skillHold').dispatchEvent('pointerup');
 await p.evaluate(()=>__playerTest.openCreator());
 await p.waitForSelector('#wardrobe:not([data-room="loading"])',{state:'visible',timeout:90000});
 if(await p.locator('#wardrobe[data-room="sculpture"]').count())await p.click('#fittingClassic');
 await p.waitForSelector('#wardrobe[data-room="classic"]');assert.equal(await p.locator('[data-pose]').count(),8);for(const pose of ['idle','walk','attack','mine','smith','wood','ward','scavenge'])await p.locator('[data-pose="'+pose+'"]').click();
 await p.locator('[data-pose="attack"]').click();await p.evaluate(()=>{
  const original=CanvasRenderingContext2D.prototype.drawImage,canvas=document.getElementById('wardrobeCanvas'),angles=[];
  CanvasRenderingContext2D.prototype.drawImage=function(...args){if(this.canvas===canvas){const matrix=this.getTransform();angles.push(Math.atan2(matrix.b,matrix.a));}return original.apply(this,args);};
  window.__creatorMotionCapture={stop(){CanvasRenderingContext2D.prototype.drawImage=original;return angles;}};
 });await p.waitForTimeout(1250);const previewAngles=await p.evaluate(()=>__creatorMotionCapture.stop());assert.ok(previewAngles.length>15&&Math.max(...previewAngles)-Math.min(...previewAngles)>1,'Appearance must animate a full weapon cycle, not a frozen attack pose');
 await p.locator('[data-pose="idle"]').click();await p.check('#wardrobeBase');await p.waitForTimeout(100);const baseGreen=await p.evaluate(()=>__playerTest.creatorPixels());await p.uncheck('#wardrobeBase');await p.waitForTimeout(100);const armorGreen=await p.evaluate(()=>__playerTest.creatorPixels());assert.ok(baseGreen-armorGreen>8,JSON.stringify({baseGreen,armorGreen}));assert.equal(await p.evaluate(()=>__deepwell.getState().data.equippedArmor),'melee_1');await p.locator('[data-category="hair"]').click();await p.locator('#wardrobeStyles button').nth(2).click();
 const layout=await p.locator('.wardrobe-pose-group button').evaluateAll(buttons=>buttons.map(button=>{const box=button.getBoundingClientRect();return {x:box.x,right:box.right,width:box.width,height:box.height};}));assert.ok(layout.every(b=>b.x>=0&&b.right<=391&&b.height>=44));await p.evaluate(()=>__playerTest.closeCreator());await p.reload();assert.equal(await p.evaluate(()=>__deepwell.getState().data.custom.hair),2);
 passed.push('Appearance previews expose eight motions with phone-sized touch controls; base-outfit previews clear the worn set and retain the saved appearance choices');
 assert.deepEqual(errors,[]);console.log(JSON.stringify({passed,jointSamples:joints.samples,errors},null,2));
 }finally{await runtime.close();}})().catch(e=>{console.error(e);process.exit(1)});
