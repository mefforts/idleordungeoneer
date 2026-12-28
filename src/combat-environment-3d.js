/* The Living Delve. Browser-authored illustrated terrain and geometry.
   The gameplay scenery layout and collision contract remain shared by 2D and 3D;
   low ground cover, light and atmosphere never participate in collision. */
const D3_GROUND_PERIOD=640;
const D3_ENV_NAMES=[
 ['Ancient Oak','Weathered Shrine','Standing Stone','Moss Boulder','Twisted Oak','Hollow Stump','Fallen Log','Rooted Menhir','Woodland Ferns','Toadstool Colony','Root Tangle','Moss Plinth'],
 ['Iron Furnace','Foundry Arch','Obsidian Pillar','Coal Boulder','Smelting Furnace','Coal Cart','Iron Pipework','Basalt Columns','Slag Heap','Chimney','Foundry Wall','Ember Monolith'],
 ['Grave Marker','Burial Arch','Tomb Obelisk','Broken Tomb','Sarcophagus','Mausoleum','Dead Tree','Grave Cluster','Bone Heap','Votive Candles','Fallen Effigy','Soul Urn'],
 ['Crystal Pinnacle','Astral Gateway','Split Spire','Shard Boulder','Crystal Arch','Armillary','Astral Obelisk','Shard Cluster','Star Dais','Broken Bridge','Split Column','Moon Marker']
];
const D3_ENV_PALETTES=[
 [{floor:'#51684d',dark:'#344739',trim:'#879269',stone:'#7c866b',sky:0xe4f0d0,shade:0x53604c,light:0xffe4b3,rim:0x9acbbd},
  {floor:'#4b604d',dark:'#35483e',trim:'#8e9272',stone:'#7d8876',sky:0xd0e5ce,shade:0x485747,light:0xffdbad,rim:0x9bc9b8},
  {floor:'#3c5445',dark:'#283c35',trim:'#809a71',stone:'#7c957e',sky:0xd0e8ce,shade:0x455747,light:0xf4e2b5,rim:0xadd8c5}],
 [{floor:'#51403a',dark:'#302c32',trim:'#927661',stone:'#766058',sky:0xeacaba,shade:0x54404a,light:0xffca8b,rim:0xce9e9b},
  {floor:'#4a423e',dark:'#302e35',trim:'#9e806a',stone:'#786b64',sky:0xe4cbbb,shade:0x4b4147,light:0xffba7d,rim:0xa9b9c1},
  {floor:'#46373a',dark:'#32262c',trim:'#986b50',stone:'#76534b',sky:0xffd4b3,shade:0x60413f,light:0xffa85d,rim:0xdf8279}],
 [{floor:'#444650',dark:'#2c303d',trim:'#9290a0',stone:'#747585',sky:0xdbddeb,shade:0x46435d,light:0xd7daf4,rim:0xadd5df},
  {floor:'#454051',dark:'#2c293b',trim:'#8c859e',stone:'#736b84',sky:0xd7ceeb,shade:0x49415b,light:0xddd1f6,rim:0xa7cbd7},
  {floor:'#3d3b50',dark:'#29263a',trim:'#9b8ea9',stone:'#7d758e',sky:0xe5d5ed,shade:0x4b3d59,light:0xece0ff,rim:0x9ed8d4}],
 [{floor:'#344a60',dark:'#26364c',trim:'#7e9cb3',stone:'#5d7291',sky:0xc6d9ff,shade:0x484772,light:0xc9e9ff,rim:0xb1a6ea},
  {floor:'#3d4b68',dark:'#2b334f',trim:'#889cb1',stone:'#65779a',sky:0xd6dbff,shade:0x494374,light:0xc6e8ff,rim:0xd1b5f0},
  {floor:'#343b5a',dark:'#22273f',trim:'#8993b7',stone:'#616d94',sky:0xd4d5ff,shade:0x413b6b,light:0xd6d4ff,rim:0x9ef2ed}]
];
function d3Hash(x,y=0,z=0){const n=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453123;return n-Math.floor(n);}
/* Overgrowth path art is a presentation field, not a navigation mesh. Keep the
   same low-frequency layout in JS and GLSL so planted banks follow the visible
   trail even when the camera moves. Material blends use actual painted maps. */
function d3GroveTerrain(x,y,stage){
 const smooth=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t);};
 const wrap=(a,p)=>Math.abs(((a+p*.5)%p+p)%p-p*.5);
 const lane=wrap(x-92*Math.sin(y*.0053)-26*(Math.sin(y*.013+1.2)-Math.sin(1.2)),610);
 const crossing=wrap(y-63*Math.sin(x*.007)-19*Math.sin(x*.018),780);
 const edge=Math.min(lane,crossing*1.25)-(13*Math.sin(x*.038+y*.026)+7*Math.sin(y*.072-x*.022));
 const width=65+12*Math.sin(y*.009-x*.003)+stage*5;
 const clearing=1-smooth(105,183,Math.hypot(x*.93,y*1.08));
 const trail=Math.max(1-smooth(width-14,width+20,edge),clearing);
 const leaves=smooth(-.46,.64,Math.sin(x*.012+y*.005)+.72*Math.sin(y*.015-x*.008));
 const paved=stage===1?.08*smooth(.28,1,Math.sin(x*.016-y*.007)):stage===2?.65*smooth(-.65,.7,Math.sin(y*.009+x*.006)+.5*Math.sin(x*.021)): .88;
 return {trail,leaf:(1-trail)*leaves,moss:(1-trail)*(1-leaves),stone:trail*paved,earth:trail*(1-paved)};
}
/* Old cathedral nave bands are visual geography rather than obstacles.
   Long floor aisles, recessed side courts and original inlaid stone borders
   remain locked to the same world positions at every zoom and camera move. */
function d3CryptTerrain(x,y,stage){
 const smooth=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t);};
 const cell=((x+240)%480+480)%480-240,lane=Math.abs(cell);
 const center=1-smooth(94,127,lane);
 const side=1-center;
 const age=smooth(-.7,.75,Math.sin(x*.017+y*.007)+.67*Math.sin(y*.018-x*.003));
 const rubble=side*age*[.42,.27,.15][stage-1];
 const alternate=stage===1?center*.22*(1-age):stage===2?center*.97:side*.94;
 const trim=(1-smooth(9,13,Math.abs(lane-111)))*[.35,.82,.96][stage-1]*(1-age*.24);
 return {center,trim,rubble:(1-trim)*rubble,alternate:(1-trim)*(1-rubble)*alternate,base:(1-trim)*(1-rubble)*(1-alternate)};
}
/* The Foundry's open working lanes are an authored visual field: aged
   basalt, side-bay firebricks, cooled slag, and reinforced iron walkways. */
function d3FoundryTerrain(x,y,stage){
 const smooth=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t);};
 const wrap=(a,p)=>Math.abs(((a+p*.5)%p+p)%p-p*.5);
 const lane=wrap(x-18*Math.sin(y*.009),540),cross=wrap(y-12*Math.sin(x*.014),660);
 const aisle=Math.max(1-smooth(72,122,lane),1-smooth(51,87,cross),1-smooth(100,175,Math.hypot(x,y)));
 const age=smooth(-.78,.94,Math.sin(x*.019+y*.009)+.54*Math.sin(y*.022-x*.006));
 const iron=aisle*[.12,.63,.89][stage-1]*smooth(-.85,.63,Math.sin(y*.005+x*.003)+.46);
 const slag=(1-aisle)*age*[.64,.49,.72][stage-1];
 const brick=(1-aisle)*(1-age*.48)*[.48,.78,.39][stage-1];
 return {aisle,iron,slag:(1-iron)*slag,brick:(1-iron)*(1-slag)*brick,basalt:(1-iron)*(1-slag)*(1-brick)};
}
/* Fractured observatory: intersecting celestial galleries and the
   crossed grain of ancient broken platework. This field is render-only. */
function d3RiftTerrain(x,y,stage){
 const smooth=(a,b,t)=>{t=Math.max(0,Math.min(1,(t-a)/(b-a)));return t*t*(3-2*t);};
 const wrap=(a,p)=>Math.abs(((a+p*.5)%p+p)%p-p*.5);
 const lane=wrap(x+y*.32-52*Math.sin(y*.006),550),cross=wrap(y-x*.24-28*Math.sin(x*.009),698);
 const border=Math.min(lane,cross*1.2),gallery=Math.max(1-smooth(76,118,border),1-smooth(100,177,Math.hypot(x,y)));
 const age=smooth(-.74,.87,Math.sin(x*.017+y*.011)+.65*Math.sin(y*.021-x*.008));
 const inlay=(1-smooth(6,16,Math.abs(border-94)))*[.21,.58,.84][stage-1]*(1-age*.39);
 const shards=(1-gallery)*age*[.64,.47,.70][stage-1];
 const paved=gallery*[.31,.82,.95][stage-1]*(1-age*.19);
 return {gallery,inlay,shards:(1-inlay)*shards,paved:(1-inlay)*(1-shards)*paved,slate:(1-inlay)*(1-shards)*(1-paved)};
}
function d3GroveGroundUniforms(){
 return {groundViewport:{value:new THREE.Vector2(1,1)},groveStage:{value:0},cryptStage:{value:0},foundryStage:{value:0},riftStage:{value:0},
  groundCast:{value:1},siteCount:{value:0},siteFrames:{value:Array.from({length:4},()=>new THREE.Vector4())},
  fixtureCount:{value:0},fixtureLamps:{value:Array.from({length:3},()=>new THREE.Vector4())},fixtureTints:{value:Array.from({length:3},()=>new THREE.Vector3())},
  groveStone:{value:null},groveMoss:{value:null},groveLeaf:{value:null},
  groveStoneNormal:{value:null},groveMossNormal:{value:null},groveLeafNormal:{value:null}};
}
function d3UpdateGroundSites(d,kind,stage,w,h,enabled){
 const u=d.groundUniforms;
 // Lower tiers reuse one shadow map for two or three frames. Restrain
 // stale casts during a dash without shifting the grade as the hero moves.
 u.groundCast.value=d.gpuQuality===0?.22:d.gpuQuality===1?.56:1.;
 if(!enabled){u.siteCount.value=0;d.groundSiteTag='';return;}
 const x=game.camX,y=game.camY,zone=zoneNumber(),seed=zone*17+zoneStage()*41;
 const tag=[kind,stage,seed,Math.floor(x/100),Math.floor(y/100),Math.ceil(w/100),Math.ceil(h/100)].join(':');
 if(tag===d.groundSiteTag)return;d.groundSiteTag=tag;
 const frames=environmentGroundFrames(kind,stage,seed,x,y,w,h);
 if(kind===3)d.riftCourtFrames=frames;
 u.siteCount.value=frames.length;
 for(let i=0;i<frames.length;i++){
  const f=frames[i];u.siteFrames.value[i].set(f.cx,f.cy,Math.cos(f.rot),Math.sin(f.rot));
 }
}
// One world-locked light field shared by floor, native scenery and actors.
 // The grade is local to authored art, not the 2D mechanic overlay.
function d3CoherentLightGLSL(){return `
uniform int fixtureCount;
uniform vec4 fixtureLamps[3];
uniform vec3 fixtureTints[3];
// Soft reflected pigment from the existing native luminous surfaces. A
// finite physical source height and broad inverse-distance attenuation
// keep the spill continuous, not a screen-space circle or a mechanic cue.
vec3 bgFixtureBounce(vec2 wp){
 vec3 reflected=vec3(0.);
 for(int i=0;i<3;i++){
  if(i>=fixtureCount)break;
  vec4 source=fixtureLamps[i];vec2 horizontal=wp-source.xy;
  float radius=max(1.,source.w),h=max(4.,source.z);
  float d2=(dot(horizontal,horizontal)+h*h*.55)/(radius*radius);
  float cutoff=1.-smoothstep(.24,1.0,sqrt(d2));
  float response=cutoff/(1.+4.4*d2);
  reflected+=fixtureTints[i]*response;
 }
 return min(reflected,vec3(1.65));
}
float bgSoftBand(float a,float b,float x){return smoothstep(a,b,x);}
vec3 bgWorldLight(vec2 wp,float g,float f,float c,float r){
 vec2 p=wp*vec2(1.,${1/DELVE_3D_Z});
 if(g>0.){
  // Broad angled shafts filtered by irregular overlapping canopy. The fine
  // holes are deliberately low contrast, not flickering combat particles.
  vec2 q=vec2(dot(p,vec2(.81,.59)),dot(p,vec2(-.59,.81)));
  float cloud=sin(q.x*.010+sin(q.y*.0047))*0.57+sin(q.y*.013+q.x*.0027)*.43;
  float window=smoothstep(-.30,.48,cloud+.12*sin(q.x*.038+q.y*.029));
  float leaves=smoothstep(-.42,.55,sin(q.x*.067+sin(q.y*.045))*sin(q.y*.066-q.x*.023));
  float shaft=window*(.78+.22*leaves);
  return mix(vec3(.064,.211,.54),vec3(1.49,1.17,.74),shaft);
 }
 if(f>0.){
  float wash=smoothstep(-.65,.78,sin(p.x*.009-p.y*.0035)+.44*sin(p.y*.016));
  return mix(vec3(.28,.44,.84),vec3(1.26,.99,.84),wash);
 }
 if(c>0.){
  // Cool nave shade with long pale light between imagined upper bays.
  float slant=p.y*.014+p.x*.0055+.13*sin(p.x*.022);
  float bay=smoothstep(.0,.86,cos(slant));
  float nave=1.-smoothstep(42.,150.,abs(mod(p.x+240.,480.)-240.));
  return mix(vec3(.28,.41,.70),vec3(1.36,1.32,1.15),bay*(.52+.48*nave));
 }
 if(r>0.){
  float arc=smoothstep(-.44,.83,sin(p.x*.008+p.y*.011+.45*sin(p.x*.024-p.y*.010)));
  return mix(vec3(.32,.40,.74),vec3(1.11,1.27,1.38),arc);
 }
 return vec3(1.);
}
// Every combat surface uses the same shadow pigment and lit planes.
// Inputs are linear RGB. The actual key, normal maps and physical shadows
// remain in the lighting calculation, including during scenery fades.
float bgLuma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 bgShadeTint(float g,float f,float c,float r){
 if(g>0.)return vec3(.245,.66,1.16);
 if(f>0.)return vec3(.65,.61,1.12);
 if(c>0.)return vec3(.45,.67,1.14);
 if(r>0.)return vec3(.51,.68,1.19);
 return vec3(1.);
}
vec3 bgPaintSurface(vec3 base,vec3 direct,vec3 n,vec3 sun,vec3 field,vec3 spill,
                    vec3 shade,float metal,float actor,float hero,float heat){
 float y=bgLuma(base);
 // All lines of sight in the orthographic arena are parallel.
 float face=clamp(n.z,0.,1.);
 float cosine=dot(n,sun);
 // Average transitions narrower than a fragment on distant hair,
 // bark and armor. Keep the larger planes crisp at inspection scale.
 float grain=min(.22,fwidth(cosine)*.24);
 float penumbra=smoothstep(.005-grain,.104+grain,cosine);
 float lit=smoothstep(.47-grain,.53+grain,cosine);
 float glow=clamp(bgLuma(field)*1.32-.38,0.,1.);
 vec3 pigment=mix(base,y*shade,.29-.15*glow);
 vec3 dark=pigment*vec3(.163,.216,.397)+shade*y*.061;
 vec3 halfTone=base*vec3(.89,.93,1.18);
 vec3 key=base*vec3(2.72,2.16,1.48);
 vec3 planes=mix(dark,mix(halfTone,key,lit),penumbra);
 vec3 reflected=mix(vec3(1.),field,.76-.24*actor);
 // Two broad values keep faces and small hands in the same family as
 // the brushwork on foliage. Retain the local metal response for mail.
 vec3 color=mix(direct,planes,.52+.24*actor-.16*metal)*reflected;
 color+=spill*(base+.075*shade*y)*(.74-.16*actor);
 // A narrow cut of silver along enamel and steel. Rough cloth, skin
 // and bark keep their own painted planes instead of a plastic gloss.
 vec3 halfVector=normalize(sun+vec3(0.,0.,1.));
 float footprint=smoothstep(.08,.6,fwidth(face));
 float glint=smoothstep(.952,.981,dot(n,halfVector))*(1.-.69*footprint);
 color+=metal*glint*vec3(.39,.39,.42)*(.55+.45*glow);
 // From the arch, a warm contour catches upturned leaves, armor and hair.
 // A cooler reflected edge faces the floor. Both follow the normal so a
 // turn changes the painted planes without a second mesh or a screen pass.
 float edge=smoothstep(.085,.205,face)*(1.-smoothstep(.245,.43,face))*(1.-.70*footprint);
 float warmth=smoothstep(-.03,.39,cosine);
 vec3 cut=mix(vec3(.029,.085,.152),vec3(.72,.351,.134),warmth);
 // Avoid stacking two bright contours on the same upturned surface.
 color+=edge*cut*(.11+.44*actor+.54*metal+.24*hero)*(1.-hero*(.23+.31*warmth));
 float ink=(1.-smoothstep(.085,.238,face))*(.71+.24*actor-.12*hero);
 ink*=1.-min(.40,grain*1.65);
 color=mix(color,vec3(.0012,.0026,.0075),ink);
 // Keep the silhouette bright enough to track at thumb scale. Local
 // light-emitting organs retain the artist's painted hue, even in shadow.
 // A cool fill rises from the open glade, while raised planes carry
 // the low sun. Keep dark handles legible against a shadowed tunic.
 color*=.82+.52*actor+.45*hero;
 color+=actor*(1.-penumbra)*vec3(.032,.091,.175)*(base+.09)*face;
 color=max(vec3(0.),mix(vec3(bgLuma(color)),color,1.07+.10*actor));
 // A cool sky reflects across the scarf and shoulders while the feet
 // remain grounded in the color of the local floor.
 vec3 sky=vec3(.023,.035,.067);
 float tilt=smoothstep(-.46,.51,n.y);
 color+=hero*(.26+.74*tilt)*(sky*(.62+.68*face)+base*.35);
 float rim=smoothstep(.14,.25,face)*(1.-smoothstep(.30,.60,face));
 color+=hero*rim*(.62-.14*warmth)*(1.-edge)*mix(vec3(.033,.09,.16),vec3(.36,.145,.036),warmth);
 color+=base*heat;
 // Keep broad light planes warm and the joints in cool ink. Compress
 // shoulder highlights before a saturated channel loses its variation.
 float light=bgLuma(color);
 vec3 toned=color/(1.+.26*light);
 vec3 dusk=mix(vec3(.54,.60,.78),vec3(1.04,1.,1.02),smoothstep(.018,.24,light));
 vec3 peak=max(vec3(0.),toned-.73);
 vec3 litTone=toned-peak+peak/(1.+3.6*peak);
 // A shared blue-violet penumbra unifies the cast and scenery.
 vec3 grade=mix(toned,litTone*dusk,.68+.32*actor);
 return grade+vec3(.0018,.0022,.0065)*(1.-smoothstep(.002,.15,light));
}
`;}
function d3AttachStageField(shader,u){
 if(!u)return false;
 for(const k of ['groveStage','foundryStage','cryptStage','riftStage','fixtureCount','fixtureLamps','fixtureTints'])shader.uniforms[k]=u[k];
 shader.vertexShader='varying vec2 vCinematicWorld;\n'+shader.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
 vec4 styledWorld=vec4(transformed,1.);
 #ifdef USE_BATCHING
 styledWorld=batchingMatrix*styledWorld;
 #endif
 #ifdef USE_INSTANCING
 styledWorld=instanceMatrix*styledWorld;
 #endif
 vCinematicWorld=(modelMatrix*styledWorld).xz;`);
 shader.fragmentShader='varying vec2 vCinematicWorld;\nuniform float groveStage,foundryStage,cryptStage,riftStage;\n'+d3CoherentLightGLSL()+shader.fragmentShader;
 return true;
}

// Combat materials all share this call site. Directional light zero is
// the shadow-casting sun. Keep the PBR result when the field is unavailable.
function d3PaintStageMaterial(shader,actor=false,hero=false,heat=0,response=null){
 if(!d3AttachStageField(shader,delve3D?.groundUniforms))return;
 if(hero){
  shader.uniforms.heroResponse=response||{value:new THREE.Vector2()};
  shader.fragmentShader='uniform vec2 heroResponse;\n'+shader.fragmentShader;
 }
 shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`#include <opaque_fragment>
 vec3 bgKey=normalize(vec3(-.59,.32,.74));
 #if NUM_DIR_LIGHTS > 0
 bgKey=directionalLights[0].direction;
 #endif
 vec3 bgLit=bgWorldLight(vCinematicWorld,groveStage,foundryStage,cryptStage,riftStage);
 vec3 bgShade=bgShadeTint(groveStage,foundryStage,cryptStage,riftStage);
 gl_FragColor.rgb=bgPaintSurface(max(vec3(0.),diffuseColor.rgb),max(vec3(0.),gl_FragColor.rgb),
  normalize(normal),bgKey,bgLit,bgFixtureBounce(vCinematicWorld),bgShade,
  clamp(metalnessFactor,0.,1.),${actor?'1.':'0.'},${hero?'1.':'0.'},${heat.toFixed(3)});
 ${hero?`
 float edgeInk=1.-smoothstep(.16,.64,abs(normal.z));
 float wound=heroResponse.x*heroResponse.x;
 float evade=heroResponse.y*(2.-heroResponse.y);
 gl_FragColor.rgb+=wound*(.10+.40*edgeInk)*vec3(1.,.195,.095)
                  +evade*edgeInk*vec3(.046,.36,.30);
 `:''}
`);
}

// Tint the existing PCF cast on terrain and the actual raised limestone.
// Capture the only shadow-casting directional light's transmission in r160
// before it is applied to directLight. No second shadow lookup. Without
// shadows, or with an unknown lighting chunk, transmission stays at one.
function d3GroundCast(shader,u){
 shader.uniforms.groundCast=u.groundCast;
 const light=THREE.ShaderChunk.lights_fragment_begin.replace(
  /directLight\.color \*= ([^;]*?getShadow\( directionalShadowMap[^;]+);/,
  'bgSun=$1; directLight.color *= bgSun;');
 shader.fragmentShader=`
uniform float groundCast;
vec3 bgCastColor(vec3 shade,float transmission){
 vec3 umbra=mix(vec3(.59),shade*.67,.71);
 return mix(vec3(1.),umbra,groundCast*(1.-transmission));
}
`+shader.fragmentShader.replace('#include <lights_fragment_begin>','float bgSun=1.;\n'+light);
}

function d3PaintGroveFloor(material,u){
 // Plane moves with camera, but the materials and the path masks never do.
 // Do not use shadow/dimming passes on the overlaid mechanic footprints.
 material.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,u);
  d3GroundCast(shader,u);
  // Fine but real world-space vertex displacement. In the open arena the
  // walkable surface never rises above the old plane, and neither collision
  // geometry nor the overlaid 2D mechanic positions are altered.
  shader.vertexShader=`varying vec2 vTerrainWorld;
uniform float groveStage,cryptStage,foundryStage,riftStage;
float groundElevation(vec2 world){
 vec2 p=world*vec2(1.,${1/DELVE_3D_Z});
 float x=p.x,y=p.y;
 float broad=.5+.5*sin(x*.009+.65*sin(y*.007))*cos(y*.012-.40*sin(x*.011));
 float fracture=.5+.5*sin((x+y)*.037+.47*cos(y*.019))*cos((x-y)*.024);
 if(groveStage>0.){
  float lane=min(abs(mod(x-92.*sin(y*.0053)+305.,610.)-305.),abs(mod(y-63.*sin(x*.007)+390.,780.)-390.));
  float hollow=1.-smoothstep(37.,112.,lane);
  return -(.29+1.18*hollow+.52*broad+.23*fracture);
 }
 if(foundryStage>0.)return -(.22+.52*broad+.23*fracture);
 if(cryptStage>0.){
  float aisle=1.-smoothstep(81.,143.,abs(mod(x+240.,480.)-240.));
  return -(.32+.46*broad+.44*(1.-aisle)*fracture);
 }
 if(riftStage>0.)return -(.32+.68*broad+.42*fracture);
 return 0.;
}
`+shader.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
vec2 groundSample=(modelMatrix*vec4(position,1.)).xz;
float reliefDX=(groundElevation(groundSample+vec2(2.,0.))-groundElevation(groundSample-vec2(2.,0.)))*.25;
float reliefDZ=(groundElevation(groundSample+vec2(0.,2.))-groundElevation(groundSample-vec2(0.,2.)))*.25;
// Inverse-scale normal transformation maps these local slopes back to the
// physical world plane, whose local Y is negative world Z.
objectNormal=normalize(vec3(-reliefDX*length(modelMatrix[0].xyz),reliefDZ*length(modelMatrix[1].xyz),1.));`).replace('#include <begin_vertex>',`#include <begin_vertex>
vTerrainWorld=(modelMatrix*vec4(transformed,1.0)).xz;
transformed.z+=groundElevation(vTerrainWorld);`);
  shader.fragmentShader=`varying vec2 vTerrainWorld;
uniform vec2 groundViewport;
uniform float groveStage,cryptStage,foundryStage,riftStage;
uniform float siteCount;
uniform vec4 siteFrames[4];
uniform sampler2D groveStone,groveMoss,groveLeaf,groveStoneNormal,groveMossNormal,groveLeafNormal;
float grooveDist(float x,float period){return abs(mod(x+period*.5,period)-period*.5);}
// Work bays face the adjoining forge. Only the outer channels look through
// the iron grilles to the fire below. The travel surface remains continuous.
// Pigment occlusion, worn copper and recessed hot cut, local to this fragment.
vec3 kilnTrim=vec3(0.);
float seam(float distance,float width){
 return 1.-smoothstep(width,width+1.15,abs(distance));
}
vec4 kilnFloor(vec2 q,float stage,float weather,float area){
 float x=q.x,y=q.y;
 float wear=weather-.5;
 if(stage<1.5){
  // Blue oilstone with an oblique mason's bond at the loading threshold.
  float lintel=y+.39*x+7.*wear;
  float track=abs(x+63.-.22*y);
  float apron=1.-smoothstep(-123.,-84.,lintel);
  float stepIn=smoothstep(124.,165.,lintel-32.*weather);
  float brick=max(apron,stepIn*.58);
  float shoe=1.-smoothstep(4.,6.5,abs(track-10.));
  float sill=1.-smoothstep(2.,6.,abs(lintel+100.));
  float rust=abs(track-10.);
  float tie=abs(mod(y+23.,46.)-23.);
  float cut=max(seam(rust-3.5,.38),seam(lintel+99.,.65));
  float rivet=seam(length(vec2(tie,rust)),1.03);
  float iron=max(shoe,.95*sill);
  kilnTrim=area*vec3(iron*.48+shoe*.19,cut*(.42+.35*weather)+rivet*.7,0.);
  return vec4((1.-brick)*(1.-iron),brick*(1.-iron),0.,iron);
 }
 // The second chamber cuts one curved hearth into firebrick. The deepest
 // floor has two banks, staggered along a broad sloping iron causeway.
 bool deep=stage>2.5;
 float shift=deep?x+.315*y+7.*sin(y*.022):x-.18*y;
 float edge=deep?abs(shift)-89.:shift-88.+.0016*y*y;
 float bevel=deep?.34*abs(mod(y+67.,134.)-67.):.14*abs(mod(y+34.,68.)-34.);
 edge+=bevel-4.;
 float slab=1.-smoothstep(-6.,-2.,edge);
 float mouth=smoothstep(1.,4.,edge);
 float opening=mouth*(1.-smoothstep(deep?59.:29.,deep?94.:42.,edge));
 // Recessed metal overhang, segmented beams and closely spaced safety bars.
 float along=y+(shift<0.?-.23:.23)*x;
 float tooth=abs(mod(along+18.,36.)-18.);
 float lug=length(vec2(edge+4.7,tooth));
 float rib=1.-smoothstep(2.2,3.4,tooth);
 float fins=seam(mod(edge+8.,16.)-8.,.8)*smoothstep(3.,7.,edge);
 float bars=(1.-rib)*(1.-.78*fins);
 float bevelInk=max(seam(edge+11.4,.85),seam(edge+1.,1.3));
 float gilding=max(seam(edge+8.6,.36),seam(lug,.94));
 float sunken=max(seam(edge+2.,.73),opening*seam(tooth-2.1,.21));
 float ironShade=max(bevelInk*.89,max(.49*seam(edge+4.6,5.7),rib*.68*opening));
 kilnTrim=area*vec3(ironShade,gilding*(.76+.24*weather),sunken*.66);
 float coals=opening*bars;
 float rail=(1.-smoothstep(8.,10.,abs(edge)))*(1.-coals);
 float brick=(deep?.12:.90)*(1.-smoothstep(-23.,-8.,-edge));
 if(!deep)brick=max(brick,.80*(1.-smoothstep(-47.,-14.,shift+14.*wear)));
 float plate=deep?.92:.27+.10*weather;
 float iron=mix(plate*slab,1.,max(rail,(1.-bars)*opening));
 float solid=1.-coals;
 return vec4((1.-brick)*(1.-iron)*solid,brick*(1.-iron)*solid,coals,iron*solid);
}
vec3 kilnPaint(vec3 stone,vec2 uv,vec4 w,out vec3 spill){
 vec3 ground=stone*w.x*vec3(.99,1.15,1.13);
 if(w.y>.001)ground+=texture2D(groveStone,uv*.91+vec2(.27,.11)).rgb*vec3(.67,.69,.70)*w.y;
 if(w.w>.001)ground+=texture2D(groveLeaf,uv*1.13+vec2(.49,.20)).rgb*vec3(.77,.84,.88)*w.w;
 spill=vec3(0.);
 if(w.z>.001){
  vec3 cooled=texture2D(groveMoss,uv*.86+vec2(.13,.52)).rgb;
  ground+=cooled*vec3(.27,.18,.14)*w.z;
  spill=cooled*vec3(.39,.22,.095)*(w.z*w.z);
 }
 spill+=kilnTrim.z*vec3(.24,.057,.009);
 ground*=1.-kilnTrim.x;
 return mix(ground,vec3(.42,.21,.074),kilnTrim.y);
}

// Broken outer paving, inlaid chancel and the deep tomb beneath the oculus.
// The nave tapers with the chapel, even in an off-axis district.
vec4 naveFrame=vec4(0.,.5,1.,0.);
float naveEdge(vec2 q,float stage){
 float narrow=stage<1.5?87.:stage<2.5?74.:67.;
 float returnWall=smoothstep(76.,105.,abs(q.y+13.));
 float offset=stage<1.5?-.22*q.y:stage<2.5?.065*q.y:0.;
 return abs(q.x-offset)-narrow-19.*returnWall;
}
vec4 naveFloor(vec2 q,float stage,float weather){
 float edge=naveEdge(q,stage);
 if(stage<1.5){
  float fallen=smoothstep(-27.,18.,edge+38.*(weather-.5));
  float trim=seam(edge,8.)*smoothstep(.30,.84,weather)*.74;
  float marble=.11*(1.-weather);
  return vec4((1.-trim)*(1.-fallen)*(1.-marble),marble*(1.-trim)*(1.-fallen),fallen*(1.-trim),trim);
 }
 float outside=smoothstep(-3.,2.,edge);
 float fillet=seam(edge,stage<2.5?9.:12.)*(.96-.18*weather);
 float marble=stage<2.5?.88*(1.-outside):outside*.81;
 float debris=stage<2.5?.57*outside:.72*(1.-outside);
 // The final chamber binds the pale floor as substrate, the dark one as alternate.
 float other=stage<2.5?marble:1.-marble;
 return vec4((1.-fillet)*(1.-debris)*(1.-other),other*(1.-fillet)*(1.-debris),debris*(1.-fillet),fillet);
}
// Moonlit stone shows the weathering of repeated leaded window bays.
vec3 chapelTint(vec2 p){
 float slant=p.y*${1/DELVE_3D_Z}+p.x*.57;
 float bay=abs(mod(slant+102.,204.)-102.);
 float cut=smoothstep(35.,48.,bay);
 float tracery=1.-seam(bay-69.,3.)*.70;
 float pool=mix(.72,1.59,cut*tracery);
 return mix(vec3(.73,.86,1.13),vec3(1.05,1.11,1.17),cut*tracery)*pool;
}

// Align the worn astrolabe scale with one broken surveying line. Each bay
// has its own pitch. The inlay never closes into a ring around an actor.
vec4 meridian=vec4(0.,.5,1.,0.);
vec4 orreryFloor(vec2 q,float stage,float weather,vec2 facing,out vec4 frame){
 bool outer=stage<1.5,deep=stage>2.5;
 float x=q.x,y=q.y;
 float scale=outer?.29:deep?-.30:.18;
 float drift=outer?0.:deep?.00092:-.00095;
 float offset=x+y*scale+drift*y*y;
 float seat=outer?offset+78.:abs(offset)-(deep?94.:77.);
 float slope=scale+2.*drift*y;
 vec2 axis=normalize(vec2(1.,slope));
 axis=vec2(dot(facing,vec2(axis.x,-axis.y)),dot(facing,axis.yx));
 if(!outer&&offset<0.)axis=-axis;
 float band=seam(seat,deep?9.:8.);
 float factor=(outer?.68:deep?.93:1.)*(.75+.25*weather);
 frame=vec4(y*.011,clamp(.54+seat*.023,.28,.82),axis);
 float strip=band*factor;
 float glass,slate;
 if(outer){
  float fissure=abs(y-1.13*x+93.+29.*weather);
  glass=.76*(1.-smoothstep(12.,26.,fissure));
  slate=.035+.10*smoothstep(-50.,120.,x+y*.4);
 }else if(!deep){
  glass=.54*smoothstep(-5.,16.,seat);
  slate=.80*(1.-smoothstep(-9.,6.,seat));
 }else{
  // Two long fractures below the tilted observatory. Chipped sheets on
  // either side reveal the opal substrate, leaving the solid center dark.
  float split=abs(offset-.38*y+14.*weather);
  float facets=abs(mod(y*.64+offset*.72+49.,98.)-49.);
  float gap=split+facets*.43+weather*11.;
  glass=.86*smoothstep(73.,94.,gap);
  slate=.30*(1.-smoothstep(32.,99.,gap));
 }
 return vec4((1.-strip)*(1.-glass)*(1.-slate),slate*(1.-glass)*(1.-strip),glass*(1.-strip),strip);
}
vec3 orreryPaint(vec3 ground,vec2 uv,vec4 w){
 vec3 c=ground*w.x*vec3(1.23,1.23,1.07);
 if(w.y>.001)c+=texture2D(groveStone,uv*.91+vec2(.27,.11)).rgb*w.y*vec3(.36,.47,.44);
 if(w.z>.001)c+=texture2D(groveMoss,uv*.86+vec2(.13,.52)).rgb*w.z*vec3(.70,.64,.59);
 if(w.w>.001){
  vec3 plate=texture2D(groveLeaf,meridian.xy).rgb;
  // A narrow worn edge of gilt survives against the ink in the cut.
  float leaf=smoothstep(.31,.83,plate.r);
  c+=plate*w.w*(vec3(1.14,.97,.77)+leaf*vec3(.88,.46,.15));
 }
 return c;
}
vec3 orreryRelief(vec3 base,vec2 uv,vec4 w){
 vec3 n=base*w.x;
 if(w.y>.001)n+=(texture2D(groveStoneNormal,uv*.91+vec2(.27,.11)).xyz*2.-1.)*w.y;
 if(w.z>.001)n+=(texture2D(groveMossNormal,uv*.86+vec2(.13,.52)).xyz*2.-1.)*w.z;
 if(w.w>.001){
  vec3 cuts=texture2D(groveLeafNormal,meridian.xy).xyz*2.-1.;
  vec2 side=normalize(meridian.zw*vec2(1.,${DELVE_3D_Z}));
  vec2 tangent=vec2(-side.y,side.x);
  n+=vec3(cuts.y*side-cuts.x*tangent,cuts.z)*w.w;
 }
 return normalize(n);
}

// Site paving is material weathering, never a bright decal or combat cue.
// Use exactly the same world-space frame as the surrounding landmark group.
vec4 siteSurface(vec2 p,float kind,float stage,vec4 prior){
 vec4 result=prior;
 for(int i=0;i<4;i++){
  if(float(i)>=siteCount)break;
  vec4 f=siteFrames[i];vec2 d=p-f.xy;
  if(abs(d.x)>340.0||abs(d.y)>340.0)continue;
  vec2 q=vec2(dot(d,f.zw),dot(d,vec2(-f.w,f.z)));
  float x=q.x,y=q.y;
  float weather=smoothstep(-.7,.7,sin(x*.028+y*.011)+.43*sin(y*.068-x*.023));
  float edge=max(abs(x)/225.0,abs(y)/274.0);
  float area=1.0-smoothstep(.70,1.0,edge);
  if(area<=.001)continue;
  float a=0.0,b=0.0,c=0.0,blend=0.0;
  if(kind<.5){
   // Curving packed-earth processional approach and irregular old stone
   // shoulders nearer the standing stones. Preserve natural side cover.
   float lane=abs(x-14.0*sin(y*.025));
   float path=1.0-smoothstep(52.0,89.0,lane+8.0*weather);
   float clearing=1.0-smoothstep(59.0,108.0,length(q*vec2(.98,1.24)));
   blend=area*max(path,clearing)*.96;
   a=(stage<1.5?.15:stage<2.5?.56:.82)*(.52+.48*weather);
   b=.045*(1.0-weather);
  }else if(kind<1.5){
   result=mix(result,kilnFloor(q,stage,weather,area),area);
   continue;
  }else if(kind<2.5){
   vec4 inlay=naveFloor(q,stage,weather);
   if(area*inlay.w>result.w*(1.-area)){
    float edgeUV=naveEdge(q,stage)/(stage<2.5?20.:26.)+.5;
    float column=stage<1.5?-.22:stage<2.5?.065:0.;
    float direction=q.x-column*q.y<0.?-1.:1.;
    // Follow the side that was inlaid, including the reflected normal.
    naveFrame=vec4(q.y*.024,clamp(edgeUV,.002,.998),direction*f.zw);
   }
   result=mix(result,inlay,area);
   continue;
  }else{
   // Two scales can overlap at a district boundary. Give the stronger
   // inlay its own UV frame. Sampling its neighbor's clamped edge would
   // stretch a line of brass across the floor during camera travel.
   vec4 localFrame;
   vec4 gallery=orreryFloor(q,stage,weather,f.zw,localFrame);
   float oldTrim=result.w*(1.-area),newTrim=gallery.w*area;
   if(newTrim>oldTrim)meridian=localFrame;
   result=mix(result,gallery,area);
   float crossing=2.*min(oldTrim,newTrim);
   result.w-=crossing;
   result.x+=crossing;
   continue;
  }
  vec4 target=vec4(max(0.0,1.0-a-b-c),a,b,c);
  result=mix(result,target,clamp(blend,0.0,1.0));
 }
 return result;
}
vec4 woodlandWeights(){
 vec2 p=vTerrainWorld*vec2(1.0,${1/DELVE_3D_Z});float x=p.x,y=p.y;
 float lane=grooveDist(x-92.0*sin(y*.0053)-26.0*(sin(y*.013+1.2)-sin(1.2)),610.0);
 float crossing=grooveDist(y-63.0*sin(x*.007)-19.0*sin(x*.018),780.0);
 float edge=min(lane,crossing*1.25)-(13.0*sin(x*.038+y*.026)+7.0*sin(y*.072-x*.022));
 float width=65.0+12.0*sin(y*.009-x*.003)+groveStage*5.0;
 float clearing=1.0-smoothstep(105.0,183.0,length(p*vec2(.93,1.08)));
 float trail=max(1.0-smoothstep(width-14.0,width+20.0,edge),clearing);
 float leaves=smoothstep(-.46,.64,sin(x*.012+y*.005)+.72*sin(y*.015-x*.008));
 float paved=groveStage<1.5?.08*smoothstep(.28,1.0,sin(x*.016-y*.007)):groveStage<2.5?.65*smoothstep(-.65,.7,sin(y*.009+x*.006)+.5*sin(x*.021)):.88;
 return siteSurface(p,0.0,groveStage,vec4(trail*(1.0-paved),trail*paved,(1.0-trail)*(1.0-leaves),(1.0-trail)*leaves));
}
// A gentle continuous bend breaks the regular tile cadence. The same
// warped coordinates drive base color and surface relief.
vec2 groveUV(vec2 uv){
 // Work at the size of a five-metre stretch of worn forest floor.
 vec2 p=vTerrainWorld;
 return uv*.57+vec2(.036*sin(p.y*.017)+.021*sin(p.x*.021+p.y*.009),.029*sin(p.x*.014)+.025*sin(p.y*.019-p.x*.004));
}
vec3 terrainPaint(vec3 earth,vec2 q,vec4 weights){
 // Moss reflects the cold sky. The worn clay and exposed stone pick
 // up the angled sun. These multipliers act on linear albedo only.
 vec3 tint=earth*vec3(1.43,1.63,1.80)*weights.x;
 if(weights.y>.001)tint+=texture2D(groveStone,q*.91+vec2(.27,.11)).rgb*vec3(1.44,1.73,1.97)*weights.y;
 if(weights.z>.001)tint+=texture2D(groveMoss,q*.86+vec2(.13,.52)).rgb*vec3(1.56,1.96,2.43)*weights.z;
 if(weights.w>.001)tint+=texture2D(groveLeaf,q*1.13+vec2(.49,.20)).rgb*vec3(1.49,1.72,1.91)*weights.w;
 return tint;
}
vec3 terrainRelief(vec3 earth,vec2 q,vec4 weights){
 vec3 n=earth*weights.x;
 if(weights.y>.001)n+=(texture2D(groveStoneNormal,q*.91+vec2(.27,.11)).xyz*2.0-1.0)*weights.y;
 if(weights.z>.001)n+=(texture2D(groveMossNormal,q*.86+vec2(.13,.52)).xyz*2.0-1.0)*weights.z;
 if(weights.w>.001)n+=(texture2D(groveLeafNormal,q*1.13+vec2(.49,.20)).xyz*2.0-1.0)*weights.w;
 return normalize(n);
}
// A continuous nave and side-aisle layout avoids the huge mirrored magic-circle
// patterns of the previous floor. The bronze trim is physically flat inlay,
// subdued brown/green, and never is used as a threat or target indicator.
vec4 cryptWeights(){
 vec2 p=vTerrainWorld*vec2(1.0,${1/DELVE_3D_Z});
 float lane=abs(mod(p.x+240.0,480.0)-240.0),center=1.0-smoothstep(94.0,127.0,lane);
 float side=1.0-center,age=smoothstep(-.7,.75,sin(p.x*.017+p.y*.007)+.67*sin(p.y*.018-p.x*.003));
 float rubble=side*age*(cryptStage<1.5?.42:cryptStage<2.5?.27:.15);
 float alternate=cryptStage<1.5?center*.22*(1.0-age):cryptStage<2.5?center*.97:side*.94;
 float trim=(1.0-smoothstep(9.0,13.0,abs(lane-111.0)))*(cryptStage<1.5?.35:cryptStage<2.5?.82:.96)*(1.0-age*.24);
 naveFrame=vec4(p.y*.024,clamp((lane-111.)/26.+.5,.002,.998),1.,0.);
 return siteSurface(p,2.0,cryptStage,vec4((1.0-trim)*(1.0-rubble)*(1.0-alternate),(1.0-trim)*(1.0-rubble)*alternate,(1.0-trim)*rubble,trim));
}
vec3 cryptPaint(vec3 base,vec2 q,vec4 w){
 vec3 c=base*w.x*(cryptStage>2.5?.39:1.);
 if(w.y>.001)c+=texture2D(groveStone,q*.98+vec2(.17,.22)).rgb*w.y*(cryptStage>2.5?1.:.39);
 if(w.z>.001)c+=texture2D(groveMoss,q*1.48+vec2(.28,.4)).rgb*w.z;
 if(w.w>.001)c+=texture2D(groveLeaf,naveFrame.xy).rgb*w.w*vec3(1.55,1.12,.74);
 return c*chapelTint(vTerrainWorld);
}
vec3 cryptRelief(vec3 base,vec2 q,vec4 w){
 vec3 n=base*w.x;
 if(w.y>.001)n+=(texture2D(groveStoneNormal,q*.98+vec2(.17,.22)).xyz*2.0-1.0)*w.y;
 if(w.z>.001)n+=(texture2D(groveMossNormal,q*1.48+vec2(.28,.4)).xyz*2.0-1.0)*w.z;
 if(w.w>.001){vec4 f=naveFrame;vec3 trim=texture2D(groveLeafNormal,f.xy).xyz*2.0-1.0;
  vec2 tangent=normalize(vec2(-f.w,f.z*${DELVE_3D_Z})),side=normalize(vec2(f.z,f.w*${DELVE_3D_Z}));
  n+=vec3(trim.y*side-trim.x*tangent,trim.z)*w.w;}
 return normalize(n);
}
vec4 foundryWeights(){
 vec2 p=vTerrainWorld*vec2(1.0,${1/DELVE_3D_Z});
 float lane=grooveDist(p.x-18.0*sin(p.y*.009),540.0),cross=grooveDist(p.y-12.0*sin(p.x*.014),660.0);
 float aisle=max(max(1.0-smoothstep(72.0,122.0,lane),1.0-smoothstep(51.0,87.0,cross)),1.0-smoothstep(100.0,175.0,length(p)));
 float age=smoothstep(-.78,.94,sin(p.x*.019+p.y*.009)+.54*sin(p.y*.022-p.x*.006));
 float iron=aisle*(foundryStage<1.5?.12:foundryStage<2.5?.63:.89)*smoothstep(-.85,.63,sin(p.y*.005+p.x*.003)+.46);
 float slag=(1.0-aisle)*age*(foundryStage<1.5?.015:foundryStage<2.5?.08:.18);
 float brick=(1.0-aisle)*(1.0-age*.48)*(foundryStage<1.5?.48:foundryStage<2.5?.78:.39);
 return siteSurface(p,1.0,foundryStage,vec4((1.0-iron)*(1.0-slag)*(1.0-brick),(1.0-iron)*(1.0-slag)*brick,(1.0-iron)*slag,iron));
}
vec4 riftWeights(){
 vec2 p=vTerrainWorld*vec2(1.,${1/DELVE_3D_Z});
 float north=p.x+p.y*.32-52.*sin(p.y*.006),east=p.y-p.x*.24-28.*sin(p.x*.009);
 float lane=grooveDist(north,550.),cross=grooveDist(east,698.);
 float border=min(lane,cross*1.2),gallery=max(1.-smoothstep(76.,118.,border),1.-smoothstep(100.,177.,length(p)));
 float age=smoothstep(-.74,.87,sin(p.x*.017+p.y*.011)+.65*sin(p.y*.021-p.x*.008));
 float inlay=(1.-smoothstep(6.,16.,abs(border-94.)))*(riftStage<1.5?.21:riftStage<2.5?.58:.84)*(1.-age*.39);
 float shards=(1.-gallery)*age*(riftStage<1.5?.64:riftStage<2.5?.47:.70);
 float paved=gallery*(riftStage<1.5?.31:riftStage<2.5?.82:.95)*(1.-age*.19);
 // Outside a court the brass crosses both axes. Follow the actual
 // tangent of each lane so east-facing strips never stretch to a seam.
 bool vertical=lane<cross*1.2;
 float across=vertical?mod(north+275.,550.)-275.:mod(east+349.,698.)-349.;
 vec2 bank=vertical?vec2(1.,.32-.312*cos(p.y*.006)):vec2(-.24-.252*cos(p.x*.009),1.);
 inlay*=smoothstep(1.5,11.,abs(lane-cross*1.2));
 meridian=vec4((vertical?p.y:p.x)*.011,clamp(.54+(border-94.)*.020,.24,.82),bank*(across<0.?-1.:1.));
 return siteSurface(p,3.0,riftStage,vec4((1.-inlay)*(1.-shards)*(1.-paved),(1.-inlay)*(1.-shards)*paved,(1.-inlay)*shards,inlay));
}
// Broad hand-painted age is world-locked, never a screen overlay.
// Two warped irregular scales break the repeated native material without
// new textures, geometry, draw calls or bright mechanic-shaped marks.
float bgPigmentHash(vec2 p){p=fract(p*vec2(.1031,.11369));p+=dot(p,p.yx+19.19);return fract((p.x+p.y)*p.x);}
float bgPigmentNoise(vec2 p){
 vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);
 return mix(mix(bgPigmentHash(i),bgPigmentHash(i+vec2(1.,0.)),u.x),mix(bgPigmentHash(i+vec2(0.,1.)),bgPigmentHash(i+vec2(1.,1.)),u.x),u.y);
}
vec3 bgTerrainPatina(vec2 w){
 vec2 p=w*vec2(1.,${1/DELVE_3D_Z});
 vec2 q=vec2(dot(p,vec2(.84,.54)),dot(p,vec2(-.54,.84)));
 float a=bgPigmentNoise(q*.0039+vec2(2.4,8.1));
 float b=bgPigmentNoise(q*.0107+vec2(a*2.1,a*.9));
 float pith=bgPigmentNoise(q*.027+vec2(b*1.5,-a*2.));
 float wear=smoothstep(.19,.78,.56*a+.34*b+.10*pith);
 float mineral=smoothstep(.22,.76,.65*b+.35*pith);
 vec3 cool,old;
 if(groveStage>0.){cool=vec3(.69,.84,.85);old=vec3(1.20,1.12,.86);}
 else if(foundryStage>0.){cool=vec3(.75,.78,.94);old=vec3(1.22,1.07,.83);}
 else if(cryptStage>0.){cool=vec3(.70,.82,.96);old=vec3(1.15,1.07,.86);}
 else{cool=vec3(.66,.82,.98);old=vec3(1.12,1.07,1.04);}
 vec3 pigment=mix(cool,old,wear);
 return pigment*mix(.91,1.06,mineral);
}
${d3CoherentLightGLSL()}
`+shader.fragmentShader;
  // Sample the material layout once. The paint and relief then use the
  // same local axes, not independent site searches on a mobile fragment.
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`vec3 coalSpill=vec3(0.);
vec4 groundMix=vec4(1.,0.,0.,0.);
vec2 groundUV=vec2(0.);
#ifdef USE_MAP
groundUV=vMapUv;
if(groveStage>0.){
 groundUV=groveUV(vMapUv);
 groundMix=woodlandWeights();
}else if(foundryStage>0.){
 groundUV=vTerrainWorld*vec2(.00369,-.00291);
 groundMix=foundryWeights();
}else if(cryptStage>0.){
 groundUV=vTerrainWorld*vec2(.00365,-.00287)+vec2(cryptStage>2.5?.568:.406,0.);
 groundMix=cryptWeights();
}else if(riftStage>0.){
 groundUV=vTerrainWorld*vec2(.0033,-.00252)+vec2(.33,.34);
 groundMix=riftWeights();
}
vec4 albedo=texture2D(map,groundUV);
if(groveStage+foundryStage+cryptStage+riftStage>0.){
 if(groveStage>0.)albedo.rgb=terrainPaint(albedo.rgb,groundUV,groundMix);
 else if(foundryStage>0.)albedo.rgb=kilnPaint(albedo.rgb,groundUV,groundMix,coalSpill);
 else if(cryptStage>0.)albedo.rgb=cryptPaint(albedo.rgb,groundUV,groundMix);
 else albedo.rgb=orreryPaint(albedo.rgb,groundUV,groundMix);
 albedo.rgb*=bgWorldLight(vTerrainWorld,groveStage,foundryStage,cryptStage,riftStage);
 albedo.rgb*=bgTerrainPatina(vTerrainWorld);
}
diffuseColor*=albedo;
#endif`);
  const normals=THREE.ShaderChunk.normal_fragment_maps
   .replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;',`
#ifndef USE_MAP
groundUV=vNormalMapUv;
#endif
vec3 mapN=texture2D(normalMap,groundUV).xyz*2.-1.;`)
   .replace('mapN.xy *= normalScale;',`
if(groveStage>0.||foundryStage>0.)mapN=terrainRelief(mapN,groundUV,groundMix);
else if(cryptStage>0.)mapN=cryptRelief(mapN,groundUV,groundMix);
else if(riftStage>0.)mapN=orreryRelief(mapN,groundUV,groundMix);
mapN.xy*=normalScale;`);
  shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',normals);
  shader.fragmentShader=shader.fragmentShader.replace('#include <tonemapping_fragment>',`vec3 floorLinear=max(vec3(0.),gl_FragColor.rgb);
 if(groveStage+foundryStage+cryptStage+riftStage>0.){
  // Cooler halftones recede behind the cast. Carry the same bounced
  // pigment through the earth and the small objects resting on it.
  vec3 groundShade=bgShadeTint(groveStage,foundryStage,cryptStage,riftStage);
  float groundY=bgLuma(floorLinear);
  float sunPatch=smoothstep(.036,.245,groundY);
  vec3 soil=mix(floorLinear,groundY*groundShade,.47-.28*sunPatch);
  float exposure=groveStage>0.?.86:foundryStage>0.?1.03:.92;
  // Furnace seams and nearby light sources shine through the cast.
  soil*=bgCastColor(groundShade,bgSun);
  floorLinear=soil*exposure+diffuseColor.rgb*bgFixtureBounce(vTerrainWorld)*.94+coalSpill;
 }
 vec2 groundPosition=gl_FragCoord.xy/groundViewport;
 float edgeShade=smoothstep(.20,.74,length((groundPosition-vec2(.5,.52))*vec2(.92,1.0)));
 floorLinear*=1.0-edgeShade*.33;
 gl_FragColor.rgb=floorLinear/(1.+.16*bgLuma(floorLinear));
 #include <tonemapping_fragment>`);
 };
}
// Time belongs to the simulation. All active and distant flames share one
// uniform. Only materials marked in the native gallery compile this branch.
const D3_VIGIL_CLOCK={value:-1};
function d3VigilFlame(shader){
 shader.uniforms.vigilTime=D3_VIGIL_CLOCK;
 shader.vertexShader='uniform float vigilTime;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 if(vigilTime>=0.){
  float lift=smoothstep(1.34,2.01,position.y);
  float phase=dot(modelMatrix[3].xz,vec2(.019,.013));
  vec2 sway=sin(vigilTime*vec2(3.2,5.3)+phase-position.y*vec2(5.8,7.4)+position.x*2.);
  transformed.xz+=lift*vec2(.063*sway.x+.024*sway.y,.039*sway.y);
  transformed.y+=lift*.037*(sway.x-sway.y);
 }`);
}
function d3SculptureEnvironmentLight(material){
 if(!material?.isMeshStandardMaterial||material.userData.environmentLight)return;
 material.userData.environmentLight=true;material.envMapIntensity=.82;
 const flame=material.userData.vigilFire===true;
 material.onBeforeCompile=shader=>{d3PaintStageMaterial(shader);if(flame)d3VigilFlame(shader);};
 material.customProgramCacheKey=()=>flame?'blackglass-vigil-fire-v1':'blackglass-painted-stage-v1';
 material.needsUpdate=true;
}
function d3EnvGeo(){
 const d=delve3D;if(d.geo.masonry)return;
 // Bevelled rectangular blocks, flat stone shards, and a pointed crystal prism.
 const shape=new THREE.Shape();shape.moveTo(-.43,-.5);shape.lineTo(.43,-.5);shape.lineTo(.5,-.43);shape.lineTo(.5,.43);shape.lineTo(.43,.5);shape.lineTo(-.43,.5);shape.lineTo(-.5,.43);shape.lineTo(-.5,-.43);shape.closePath();
 const box=new THREE.ExtrudeGeometry(shape,{depth:.86,bevelEnabled:true,bevelThickness:.07,bevelSize:.055,bevelSegments:1,steps:1});box.center();d.geo.masonry=box;
 const points=[[0,-.6],[.7,-.68],[.9,-.48],[.85,.55],[0,1]].map(([r,y])=>new THREE.Vector2(r,y));d.geo.prism=new THREE.LatheGeometry(points,6);
 d.geo.envOrb=new THREE.SphereGeometry(1,10,6);d.geo.column=new THREE.CylinderGeometry(.91,1,1,8);d.geo.disc=new THREE.CylinderGeometry(1,1,1,12);
 // Five-sided angular brush blade, no separate leaf texture needed.
 const blade=new THREE.BufferGeometry();blade.setAttribute('position',new THREE.Float32BufferAttribute([-.23,0,0,.23,0,0,.4,.48,.07,0,1,.22,-.39,.57,.09,0,.5,.22],3));blade.setIndex([0,1,5,1,2,5,2,3,5,3,4,5,4,0,5]);blade.computeVertexNormals();d.geo.blade=blade;
}
function d3EnvOrb(g,c,x,y,z,a,b,d,r=0,glow=false){d3EnvGeo();return d3P(g,'envOrb',c,x,y,z,a,b,d,r,glow);}
function d3EnvMushroom(g,x,y,z,s,cap='#a75c57',stem='#e4c49b'){
 const a=d3Body(g);a.position.set(x,y,z);a.scale.setScalar(s);d3P(a,'taper',stem,0,8,0,5,16,5);d3EnvOrb(a,'#ac9274',0,14,0,11,2.3,11);d3P(a,'cap',cap,0,17,0,14,9,14);
 for(let i=0;i<6;i++){const t=i*2.399,r=5+i%2*4;d3EnvOrb(a,'#e7c9a6',Math.cos(t)*r,23-i%2*2,Math.sin(t)*r,2.0,1.1,2.2);}
 return a;
}
function d3Block(g,c,x,y,z,w,h,d,a=0){d3EnvGeo();return d3P(g,'masonry',c,x,y,z,w,h,d,a);}
function d3Prism(g,c,x,y,z,w,h,d,a=0,glow=false){d3EnvGeo();const m=d3P(g,'prism',c,x,y,z,w,h,d,a,glow);m.rotation.y=d3Hash(x,z,4)*6.28;return m;}
function d3Blade(g,c,x,y,z,w,h,a,lean=.25){d3EnvGeo();const m=d3P(g,'blade',c,x,y,z,w,h,w);m.rotation.set(lean,a,0);return m;}
function d3Axis(g,c,a,b,r,type='cyl'){const v=new THREE.Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]),m=d3P(g,type,c,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,v.length(),r);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());return m;}
function d3Branch(g,c,points,r,accent){
 for(let j=1;j<points.length;j++){const s=r*(1-(j-1)/points.length*.69);d3Axis(g,c,points[j-1],points[j],s,'taper');if(accent){const a=points[j-1],b=points[j];d3Axis(g,accent,[a[0]-s*.42,a[1],a[2]+s*.7],[b[0]-s*.26,b[1],b[2]+s*.43],Math.max(.55,s*.19),'taper');}}
}
function d3Arch(g,stone,edge,x,z,w,h,depth,open=false){
 const r=w/2-8,y=h-r,cols=[stone,edge,stone,stone];
 for(const s of [-1,1]){
  for(let j=0;j<4;j++){const height=y/4;d3Block(g,cols[j],x+s*r,(j+.5)*height,z,16+(j===0?7:0),height-1,depth);}
  d3Block(g,edge,x+s*r,y-3,z,21,7,depth+5);
 }
 for(let i=0;i<8;i++){if(open&&(i===2||i===3))continue;const a=i*Math.PI/7;d3Block(g,i===3||i===4?edge:stone,x+Math.cos(a)*r,y+Math.sin(a)*r,z,16,Math.PI*r/7+2,depth,-a);}
}
function d3MossPatch(g,x,y,z,s=1){for(let j=0;j<4;j++){const a=j*2.399,r=(j%3)*6*s;d3EnvOrb(g,['#466748','#63834e','#819953'][j%3],x+Math.cos(a)*r,y+d3Hash(j,2)*2*s,z+Math.sin(a)*r,8*s,2.2*s,6*s);}}
function d3Fern(g,x,z,s=1,hue=0){
 const colors=hue?['#77975e','#9db376','#516f4e']:['#3c754f','#78a654','#9eb963'];
 for(let j=0;j<5;j++){const a=j*2.399,dx=Math.cos(a),dz=Math.sin(a),len=(13+j%3*4)*s;d3Axis(g,colors[0],[x,1,z],[x+dx*len,8*s,z+dz*len],.6*s,'taper');
 for(let i=1;i<5;i++){const k=i/5,yy=(Math.sin(k*Math.PI)*8+4)*s;for(const side of [-1,1]){const m=d3L(g,colors[(i+j)%3],x+dx*len*k+dz*side*2.5*s,yy,z+dz*len*k-dx*side*2.5*s,2.4*s*(1-k*.35),5.5*s*(1-k*.35),side*.95,-.64);m.rotation.y=a;}}}
}
function d3Grass(g,x,z,s=1,kind=0){const cs=kind===0?['#5e824d','#809b56','#a0ab6b']:kind===2?['#6c6579','#8b8497','#565a68']:['#726050','#8b755d','#927a5b'];for(let j=0;j<7;j++){let a=j*2.399;d3Blade(g,cs[j%3],x+Math.cos(a)*3*s,0.3,z+Math.sin(a)*3*s,3.6*s,(7+j%3*4)*s,a,.35+j%2*.2);}}
function d3Flower(g,x,z,s=1,color='#e7c778'){
 d3Axis(g,'#628648',[x,0,z],[x+1*s,9*s,z],.65*s,'taper');for(let i=0;i<5;i++){const a=i*1.257;d3EnvOrb(g,color,x+1*s+Math.cos(a)*2*s,9*s,z+Math.sin(a)*2*s,1.7*s,.9*s,1.7*s);}d3EnvOrb(g,'#bd804c',x+s,9.7*s,z,1.4*s,1.1*s,1.4*s);
}
function d3Oak(g,twist=0){
 const bark='#72513c',dark='#523e36',hl='#b28b66',green=['#426b4b','#5f894d','#7b9f56','#a4b66c'];
 // Tapered tilted trunk, individual root spurs and bark ridges.
 const curve=twist?[[0,0,0],[-8,22,2],[-14,49,-4],[5,81,0],[32,108,-4]]:[[0,0,0],[-3,24,2],[3,52,-4],[-4,83,0],[-12,113,0]];
 d3Branch(g,bark,curve,twist?12:18,hl);
 for(let j=0;j<6;j++){let a=j*1.047;d3Branch(g,dark,[[0,15,0],[Math.cos(a)*15,4,Math.sin(a)*12],[Math.cos(a)*32,1,Math.sin(a)*24]],5.8,hl);}
 for(let i=0;i<6;i++){const a=i*2.399,y=twist?48+i%3*17:57+i%3*9,x=Math.cos(a)*(twist?25:34)+(twist?15:0),z=Math.sin(a)*(twist?20:25);d3Branch(g,bark,[[twist?-8:2,y-8,0],[x*.7,y+15,z*.7],[x,y+33,z]],twist?5:7,hl);for(let j=0;j<4;j++){const b=j*2.399,px=x+Math.cos(b)*(twist?10:15),pz=z+Math.sin(b)*10;d3P(g,'rock',green[(i+j)%3],px,y+36+j%2*9,pz,(twist?17:25)+j%2*5,17,19,b*.1);d3EnvOrb(g,green[2+j%2],px-5,y+48+j%2*7,pz-6,14,6,13);}}
 d3EnvOrb(g,dark,2,25,10,5,9,2,.23);d3EnvOrb(g,hl,2,24,12,2.2,5,1,.23);
 for(let j=0;j<4;j++)d3MossPatch(g,-19+j*11,3,11, .7);
 if(twist){for(let j=0;j<4;j++){const x=17+j*9,h=93+j%2*10;d3Branch(g,'#3d6749',[[x,h,6],[x+2,h-13,11],[x-3,h-27,14],[x+1,h-38,13]],.9);for(let t=0;t<3;t++)d3L(g,'#80a461',x-2+t%2*3,h-15-t*8,14,2.6,4.3,(t%2?1:-1)*.65);}}else{d3Branch(g,bark,[[-8,5,8],[-11,34,8],[-4,62,1]],8,hl);d3EnvOrb(g,dark,1,24,15,5,9,2);d3MossPatch(g,0,2,-10,1.35);}d3Fern(g,23,4,.64);d3Grass(g,-20,18,.85);
}
function d3Stump(g){
 const bark='#74523d',wood='#d2a77c',core='#997352';
 d3P(g,'column',bark,0,19,0,17,38,15).rotation.z=.13;
 d3EnvOrb(g,wood,2,36,0,15,3.4,13,.13);d3EnvOrb(g,core,2,37,0,10,1.3,8);d3EnvOrb(g,'#4a382f',2,38,0,6,1,5);
 for(let i=0;i<6;i++){const a=i*1.047;d3Branch(g,bark,[[Math.cos(a)*12,24,Math.sin(a)*10],[Math.cos(a)*16,7,Math.sin(a)*13],[Math.cos(a)*28,1,Math.sin(a)*19]],3.5,'#ac7c58');const r=d3P(g,'torus',i%2?wood:core,2,38.4,0,4+i*1.6,4+i*1.6,4+i*1.6);r.rotation.x=Math.PI/2;}
 for(let i=0;i<3;i++)d3EnvMushroom(g,-20+i*7,0,13,.3+i*.12,'#c66b4f');d3Fern(g,16,-11,.62);
}
function d3Log(g){const bark='#76563c',inside='#d7a675';
 d3Axis(g,bark,[-39,12,-4],[34,14,4],11,'cyl');d3Axis(g,inside,[34,14,4],[36,14,4],10,'cyl');
 for(let i=0;i<4;i++){const r=d3P(g,'torus',i%2?'#ac7854':'#8a5b44',36.2,14,4,3+i*1.9,3+i*1.9,3+i*1.9);r.rotation.y=Math.PI/2;}
 for(let j=0;j<4;j++){const x=-26+j*18;d3MossPatch(g,x,23,-2,.8);d3Branch(g,bark,[[x,17,4],[x+6,29,7]],2.2,'#9c7151');}
 for(let j=0;j<3;j++)d3EnvMushroom(g,-21+j*16,0,13,.33+j*.1,j%2?'#b56852':'#cb985b');
}
function d3Overgrowth(g,i){
 const stone='#777f6f',edge='#a6ad91',dark='#485b52';
 if(i===0||i===4)d3Oak(g,i===4?1:0);
 else if(i===1){d3Arch(g,stone,edge,0,0,71,100,19,true);d3Block(g,dark,0,5,0,78,8,29);d3Block(g,edge,-26,18,2,22,10,22);for(let j=0;j<4;j++)d3MossPatch(g,-28+j*17,8,10,.86);d3Branch(g,'#65513f',[[-31,1,7],[-24,27,12],[-30,51,9],[-24,68,8]],3,'#9b835d');}
 else if(i===2||i===7){const large=i===7;d3Block(g,dark,0,7,0,49,13,39);const m=d3Block(g,stone,0,large?55:42,0,large?32:27,large?95:69,23,large?-.13:.08);d3P(g,'rock',edge,-4,large?105:79,0,16,13,11,.3);
  for(let j=0;j<4;j++)d3Block(g,edge,-5+j%2*10,28+j*12,13,3,8,2,.4-j*.2);
  d3P(g,'gem','#9eae78',0,large?74:59,14,6,10,2,.14);
  for(const s of [-1,1])d3Branch(g,'#795f43',[[s*25,1,11],[s*15,9,8],[s*18,32,10],[s*9,49,12]],4,'#ae9265');if(large){d3Branch(g,'#7c6142',[[26,0,16],[5,11,20],[-9,39,16],[2,67,13],[1,89,7]],3.6,'#b09063');for(let j=0;j<5;j++)d3L(g,'#76985d',-9+j*3,61+j*6,14,3,6,j%2?.7:-.6);d3P(g,'gem','#c3d4a2',0,75,16,4,7,2,0,true);}d3MossPatch(g,0,14,15,1.1);d3Fern(g,19,10,.65);}
 else if(i===3){for(let j=0;j<6;j++){let a=j*2.399;d3P(g,'rock',j%2?stone:dark,Math.cos(a)*17,8+j%3*5,Math.sin(a)*11,14,10+j%3*3,10,a*.1);}d3MossPatch(g,3,23,0,1.25);d3Fern(g,-20,6,.6);}
 else if(i===5)d3Stump(g);
 else if(i===6)d3Log(g);
 else if(i===8){d3Fern(g,0,0,1.5);d3Fern(g,-24,7,1);d3Fern(g,21,11,1.15,1);for(let j=0;j<3;j++)d3Grass(g,-9+j*12,18,.75);}
 else if(i===9){for(let j=0;j<7;j++){let a=j*2.399,r=7+j%3*12;d3EnvMushroom(g,Math.cos(a)*r,0,Math.sin(a)*r,.54+j%3*.58,['#b45c65','#c77d65','#d6a16c'][j%3]);}d3Fern(g,-20,-12,.65);}
 else if(i===10){for(let j=0;j<5;j++){const a=j*1.257;d3Branch(g,'#70533d',[[Math.cos(a)*31,1,Math.sin(a)*21],[Math.cos(a)*22,14,Math.sin(a)*17],[Math.cos(a)*13,33+j%2*13,Math.sin(a)*7],[0,11,0]],5.5,'#a17b50');}d3MossPatch(g,0,7,0,1.3);d3Fern(g,18,12,.75);}
 else{d3Block(g,dark,0,7,0,55,13,39);d3Block(g,stone,0,26,0,42,26,30);d3Block(g,edge,0,42,0,50,9,37);d3Block(g,dark,0,26,16,27,14,2);d3P(g,'gem','#aeb98a',0,26,18,4,7,1.5);for(let j=0;j<5;j++){d3MossPatch(g,-18+j*9,48,0,.8);d3L(g,'#73975a',-20+j*9,38+j%2*3,18,3.5,8,(j-2)*.23);}d3EnvMushroom(g,22,0,13,.6,'#bd7857');}
}
function d3Pipe(g,points,r,c='#765149'){
 for(let i=1;i<points.length;i++){const a=points[i-1],b=points[i];d3Axis(g,c,a,b,r);d3EnvOrb(g,c,...a,r,r,r);if(i===1||i===points.length-1){const v=new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).normalize();d3Axis(g,'#aa7d5c',a,[a[0]+v.x*4,a[1]+v.y*4,a[2]+v.z*4],r*1.22);}}
}
function d3LavaRock(g,x,y,z,s=1,lit=true){d3P(g,'rock','#41373e',x,y,z,10*s,7*s,9*s,.14);d3P(g,'rock','#78574a',x-3*s,y+4*s,z-2*s,7*s,4*s,7*s,.3);if(lit)d3P(g,'gem','#d17941',x+2*s,y+2*s,z+6*s,2.8*s,3.5*s,1.8*s,.5,true);}
function d3Furnace(g,large){
 const iron='#614a46',dark='#372f35',edge='#9e775e',rust='#875c46',hot='#ffb55e',s=large?1.12:.92;
 const a=d3Body(g);a.scale.setScalar(s);
 d3Block(a,dark,0,6,0,64,12,48);d3Block(a,iron,0,33,0,52,49,40);d3Block(a,rust,0,62,0,57,16,45);
 d3Block(a,dark,0,34,20,38,39,5);d3EnvOrb(a,dark,0,45,21,19,18,4);d3EnvOrb(a,hot,0,36,24,14,13,2,0,true);
 for(let i=0;i<4;i++)d3Block(a,'#4c3634',0,23+i*8,27,31,2.5,2.7);
 d3Arch(a,edge,edge,0,25,53,63,5,false);
 for(const sign of [-1,1]){d3Pipe(a,[[sign*21,53,0],[sign*30,63,0],[sign*30,78,0]],4.8);d3Block(a,edge,sign*22,12,21,6,6,3);}
 d3Pipe(a,[[0,67,-8],[0,94,-8],[0,106,-8]],10,rust);d3P(a,'bevel',dark,0,108,-8,12,6,12);d3EnvOrb(a,'#73514a',0,111,-8,9,1.4,8);d3EnvOrb(a,'#e49558',0,112,-8,5,1.3,5,0,true);
 if(large){d3Block(a,rust,0,77,0,51,10,41);for(const t of [-1,1]){d3Pipe(a,[[t*20,74,-4],[t*27,89,-4],[t*27,108,-4]],5.4,rust);d3P(a,'bevel',edge,t*27,109,-4,7,5,7);d3Pipe(a,[[t*23,39,7],[t*31,44,7],[t*31,12,11]],4.0,edge);}d3Block(a,dark,0,14,27,22,6,8);d3Block(a,hot,0,15,30,14,2,3);}else{d3P(a,'bevel',edge,0,65,0,22,5,19);for(let j=0;j<3;j++)d3EnvOrb(a,edge,-15+j*15,55,23,1.5,1.5,1.5);}
 for(let i=0;i<4;i++)d3LavaRock(a,-21+i*14,3,26,.43,i%2===0);
}
function d3Embervault(g,i){
 const dark='#3f353a',iron='#6e5150',edge='#aa805e',rust='#986846',hot='#e69a55',stone='#54484d';
 if(i===0||i===4)d3Furnace(g,i===4);
 else if(i===1){d3Block(g,dark,0,4,0,87,8,31);for(const s of [-1,1]){d3Block(g,iron,s*33,46,0,15,82,18);d3Block(g,edge,s*33,76,0,21,7,24);d3Block(g,edge,s*33,11,0,25,9,24);d3Pipe(g,[[s*31,11,10],[s*31,63,10],[s*18,76,10]],3.3);d3Block(g,edge,s*30,45,13,8,14,3);for(let j=0;j<4;j++)d3EnvOrb(g,dark,s*33,23+j*15,10.3,2,2,1.4);}d3Block(g,rust,-12,87,0,54,13,21,.06);d3Block(g,dark,32,91,0,18,11,20,-.34);const gear=d3P(g,'torus',edge,-9,88,14,13,13,13);for(let j=0;j<8;j++){let a=j*.785;d3Block(g,edge,-9+Math.cos(a)*14,88+Math.sin(a)*14,14,4,5,3,a);}}
 else if(i===2||i===7){let n=i===2?3:6;for(let j=0;j<n;j++){const t=j*2.399,x=Math.cos(t)*18,z=Math.sin(t)*13,h=i===2?75+j%3*12:39+j%3*24;if(i===2){d3Prism(g,j%2?'#474457':'#33313d',x,h*.55,z,10+j%2*3,h*.7,9,.12*(j-1));d3Prism(g,'#8f6d6a',x-2,h*.72,z+4,2,h*.24,2,.12);}else{d3P(g,'column',j%2?stone:dark,x,h*.5,z,8+j%2*3,h,8+j%2*2,.09*(j%3-1));d3P(g,'rock',iron,x,h,z,8,7,8,.2);}d3P(g,'gem',hot,x+3,8+j%2*12,z+7,2,5,2,.1,true);}}
 else if(i===3||i===8){if(i===3){d3P(g,'rock','#39333a',0,14,0,26,17,18,.14);d3P(g,'rock','#57505a',-8,22,-6,17,9,12,.21);}for(let j=0;j<(i===3?5:10);j++){let a=j*2.399,r=5+j%3*10;d3LavaRock(g,Math.cos(a)*r,5+j%3*4,Math.sin(a)*r,.85+j%2*.48,j%3===0);}if(i===8){d3Block(g,iron,-9,3,19,24,5,7,.16);d3Pipe(g,[[-14,5,-5],[3,7,1],[15,4,9]],2.4,edge);}}
 else if(i===5){d3Block(g,dark,0,12,0,56,9,31);d3Block(g,iron,0,28,0,51,22,32);
 for(const s of [-1,1]){d3Block(g,edge,s*23,27,0,5,23,36);d3Block(g,edge,0,39,s*16,53,4,4);for(let j=0;j<2;j++){const x=s*19,z=(j-.5)*34;const t=d3P(g,'torus',rust,x,10,z,9,9,9);t.rotation.y=Math.PI/2;d3Axis(g,dark,[x-3,10,z],[x+3,10,z],7);for(let a=0;a<4;a++)d3Axis(g,edge,[x,10-Math.cos(a*1.57)*6,z-Math.sin(a*1.57)*6],[x,10+Math.cos(a*1.57)*6,z+Math.sin(a*1.57)*6],.9);}}for(let j=0;j<6;j++){const t=j*2.399;d3LavaRock(g,Math.cos(t)*17,40+j%2*5,Math.sin(t)*10,.8,j%3===0);}d3Pipe(g,[[-26,18,0],[-39,12,0],[-43,8,0]],2.8,edge);}
 else if(i===6){d3Block(g,dark,0,5,0,55,10,40);d3Pipe(g,[[-22,10,0],[-22,58,0],[-12,70,0],[20,70,0],[20,16,0]],9,iron);d3Pipe(g,[[-14,12,15],[-14,43,15],[16,43,15],[16,12,15]],4.8,rust);d3P(g,'bevel',edge,-22,28,0,11,8,11);const v=d3P(g,'torus',edge,18,43,23,12,12,12);for(let j=0;j<4;j++){let a=j*Math.PI/2;d3Axis(g,edge,[18,43,23],[18+Math.cos(a)*12,43+Math.sin(a)*12,23],1.6);}d3EnvOrb(g,dark,18,43,24,3,3,2);}
 else if(i===9){d3Block(g,stone,0,7,0,54,14,43);d3P(g,'column',iron,0,57,0,15,100,15,.06);for(let j=0;j<4;j++)d3P(g,'bevel',edge,0,19+j*22,0,17,5,17);d3P(g,'bevel',dark,0,107,0,20,9,20);d3EnvOrb(g,hot,0,113,0,9,2,9,0,true);d3Pipe(g,[[0,40,0],[23,40,0],[30,26,0],[30,10,0]],5,rust);}
 else if(i===10){for(let y=0;y<3;y++)for(let j=0;j<4;j++){if(y===2&&j>=2)continue;d3Block(g,(y+j)%2?stone:iron,(j-1.5)*19+(y%2)*5,8+y*15,0,18,14,14);}d3Block(g,edge,-5,52,0,45,6,21);d3Pipe(g,[[-29,17,12],[-1,17,12],[12,28,12],[30,28,12]],4,rust);for(let j=0;j<3;j++)d3LavaRock(g,-18+j*18,3,15,.55,false);}
 else{d3Block(g,dark,0,7,0,47,14,37);d3Prism(g,stone,0,55,0,19,56,15,-.05);d3Prism(g,iron,-4,86,0,12,30,10,.13);for(const s of [-1,1]){d3P(g,'gem',hot,s*12,52,12,3.2,11,2,.1,true);d3Block(g,edge,s*10,24,11,8,7,3,.5);}d3P(g,'gem',hot,0,78,14,5,12,3,0,true);for(let j=0;j<3;j++)d3LavaRock(g,-20+j*18,5,16,.63,true);}
}
function d3Candle(g,x,z,h,color='#e3d3ad',fire='#c2bee9'){
 d3P(g,'cyl',color,x,h/2,z,2.1,h,2.1);d3EnvOrb(g,color,x+.4,h-2,z+1,2.1,2.4,2);d3P(g,'drop',fire,x,h+3,z,1.8,3.8,1.7,0,true);
}
function d3Grave(g,x,z,h,tilt=0){const stone='#777788',edge='#a09ba9',dark='#454453';
 const a=d3Body(g);a.position.set(x,0,z);a.rotation.z=tilt;d3Block(a,dark,0,4,0,25,8,17);d3Block(a,stone,0,h*.49,0,22,h*.8,9);d3EnvOrb(a,stone,0,h*.89,0,11,9,4.7);d3EnvOrb(a,dark,0,h*.78,4.6,7,8,1.2);d3Block(a,edge,0,h*.77,6,2,9,1.4);d3Block(a,edge,0,h*.82,6,7,2,1.4);for(let j=0;j<3;j++)d3Block(a,dark,0,h*.37+j*4,5,9-j*2,1,1);
}
function d3CryptScenery(g,i){
 const stone='#777687',edge='#a39dad',dark='#444354',bone='#c5bca8',spirit='#99c5c6';
 if(i===0){d3Grave(g,0,0,67,.04);d3Candle(g,-19,13,9);d3Candle(g,15,11,14);}
 else if(i===1||i===5){const large=i===5;d3Block(g,dark,0,6,0,85,12,47);d3Arch(g,stone,edge,0,8,78,116,19,!large);if(large){d3Block(g,stone,0,38,-12,58,65,14);d3Block(g,dark,0,34,9,32,50,2);for(let j=0;j<6;j++)d3Block(g,'#565064',-13+j*5,34,11,1.4,45,2);d3Block(g,edge,0,79,-6,63,9,29);d3Block(g,edge,0,115,-3,68,9,25);d3P(g,'gem','#b9a6c6',0,127,0,6,10,5);}for(const s of [-1,1]){d3Block(g,edge,s*32,7,14,23,6,19);d3Candle(g,s*28,24,15,'#d0c3ac','#b7c4ed');}}
 else if(i===2){d3Block(g,dark,0,8,0,43,16,35);d3Block(g,edge,0,22,0,36,12,30);d3Prism(g,stone,0,61,0,17,55,14);d3P(g,'gem','#bfc0be',0,99,0,8,15,8);for(let j=0;j<4;j++)d3Block(g,edge,0,36+j*10,13,11-j,1.5,1.5,.04);}
 else if(i===3||i===4){const large=i===4;d3Block(g,dark,0,5,0,large?78:60,10,38);d3Block(g,stone,0,17,0,large?71:53,16,34);d3Block(g,edge,0,31,0,large?72:53,10,36,i===3?.14:0);d3Block(g,stone,0,38,0,large?61:46,8,28,i===3?.14:0);if(large){d3EnvOrb(g,edge,-20,46,0,9,6,9);d3EnvOrb(g,stone,4,45,0,17,4,9);d3Block(g,dark,10,33,18,40,8,1.9);}else{d3Block(g,dark,20,23,10,15,10,18,.35);d3P(g,'rock',edge,29,8,15,10,6,8,.45);}for(let j=0;j<3;j++)d3Block(g,dark,-17+j*15,17,18,8,3,1,.1);}
 else if(i===6){const wood='#56505b',hl='#928281';d3Branch(g,wood,[[0,0,0],[-6,27,0],[4,59,-2],[-9,97,0],[0,135,-5]],10,hl);for(let j=0;j<5;j++){const a=j*2.399,x=Math.cos(a)*26,z=Math.sin(a)*17,y=67+j%3*17;d3Branch(g,wood,[[0,y-16,0],[x*.5,y+7,z*.5],[x,y+30,z]],4,hl);d3Branch(g,wood,[[x*.5,y+8,z*.5],[x*1.25,y+12,z*.7],[x*1.5,y+16,z]],2,hl);}for(let j=0;j<5;j++){const a=j*1.26;d3Branch(g,wood,[[0,14,0],[Math.cos(a)*16,4,Math.sin(a)*12],[Math.cos(a)*26,0,Math.sin(a)*19]],4,hl);}d3Grass(g,15,9,.8,2);}
 else if(i===7){d3Grave(g,-25,-5,47,.11);d3Grave(g,5,1,64,-.07);d3Grave(g,23,15,36,-.18);d3Candle(g,-12,21,8);d3Grass(g,18,-14,.7,2);}
 else if(i===8){for(let j=0;j<8;j++){const a=j*2.399,x=Math.cos(a)*22,z=Math.sin(a)*14;d3Axis(g,bone,[x-5,2,z-2],[x+5,4,z+3],1.9);d3EnvOrb(g,bone,x-5,2,z-2,2.5,2.5,2.6);d3EnvOrb(g,bone,x+5,4,z+3,2.5,2.5,2.6);}d3Skull(g,-10,8,2,.72,bone,'#535160',.14);d3Skull(g,15,5,1,.58,bone,'#535160',-.4);}
 else if(i===9){d3Block(g,dark,0,5,0,34,10,34);d3P(g,'bevel',stone,0,20,0,10,25,10);d3Block(g,edge,0,35,0,29,5,24);for(let j=0;j<7;j++){const a=j*2.399;d3Candle(g,Math.cos(a)*11,Math.sin(a)*8,17+j%3*9,'#e0d3b6','#c1bdeb');}d3P(g,'gem',spirit,0,64,0,5,8,5,0,true);}
 else if(i===10){d3Block(g,dark,0,5,0,65,10,37);const a=d3Body(g);a.position.set(-10,13,0);a.rotation.z=-1.15;d3Block(a,stone,0,20,0,23,39,15);d3EnvOrb(a,edge,0,46,0,12,13,9);d3Block(a,dark,0,45,8,13,4,2);d3Block(a,edge,0,31,7,19,6,5);d3P(g,'rock',stone,22,9,11,13,8,10);d3Candle(g,-17,15,7);}
 else{d3Block(g,dark,0,6,0,42,12,35);d3P(g,'bevel',stone,0,19,0,17,14,16);d3P(g,'bell','#796f86',0,46,0,21,27,19,Math.PI);d3P(g,'bevel',edge,0,66,0,19,6,17);d3P(g,'cap',stone,0,73,0,18,13,16);d3P(g,'gem',spirit,0,88,0,5,10,5,0,true);d3P(g,'gem',spirit,0,47,16,5,8,2,0,true);for(const s of [-1,1])d3Candle(g,s*19,13,9,'#cfc4b1','#96c8d1');}
}
function d3CrystalCluster(g,x,z,s=1,n=5){const c=['#536f9c','#719cb6','#95c5cc','#ae9bcc'];
 d3P(g,'rock','#3f4964',x,5*s,z,22*s,6*s,17*s,.1);
 for(let j=0;j<n;j++){const a=j*2.399,r=(j===0?0:8+j%3*3)*s,h=(j===0?49:15+j%3*11)*s;d3Prism(g,c[j%4],x+Math.cos(a)*r,h*.56,z+Math.sin(a)*r,(j===0?9:5+j%2)*s,h*.6,(j===0?9:5)*s,(j-2)*.15);if(j%2===0)d3Prism(g,'#c6dfe0',x+Math.cos(a)*r-2*s,h*.76,z+Math.sin(a)*r+3*s,2.1*s,h*.32,2.1*s,(j-2)*.15,true);}
}
function d3RiftScenery(g,i){
 const stone='#5f708d',dark='#394661',edge='#99a8c1',aqua='#91d3d5',pink='#b6a1d8',gold='#bdb7a5';
 if(i===0||i===7){d3CrystalCluster(g,0,0,i===0?1.75:1.2,i===0?6:7);if(i===0)d3Prism(g,'#7b9fc0',-10,64,-8,10,54,8,.23);}
 else if(i===1||i===4){d3Block(g,dark,0,5,0,89,10,42);d3Arch(g,stone,edge,0,0,82,116,16,i===1);for(const s of [-1,1]){d3Block(g,dark,s*35,7,0,30,11,32);d3Prism(g,aqua,s*35,46,10,5,22,5,s*.15,true);d3Prism(g,pink,s*34,99,0,6,20,6,s*-.32);d3Prism(g,stone,s*44,21,4,7,23,6,s*-.20);}if(i===4){d3Prism(g,aqua,0,119,0,8,18,7,0,true);}}
 else if(i===2||i===6){d3Block(g,dark,0,6,0,40,12,32);d3Block(g,edge,0,15,0,31,7,26);if(i===2){d3Prism(g,stone,-5,41,0,13,36,12,-.2);d3Prism(g,edge,6,77,0,10,25,10,.32);d3Prism(g,aqua,-2,113,0,5,16,5,-.35,true);d3Prism(g,pink,18,55,2,3,10,3,.51);}else{d3Prism(g,stone,0,57,0,15,55,13,.06);d3Prism(g,pink,0,102,0,7,23,7,.12,true);}for(let j=0;j<3;j++){d3Block(g,edge,0,36+j*16,12,12-j*2,2,2,.4);d3P(g,'gem',aqua,0,42+j*16,13,2.6,5,1.4,0,true);}}
 else if(i===3){d3CrystalCluster(g,0,0,.72,5);d3P(g,'rock',stone,12,7,3,15,9,12,.22);}
 else if(i===5){d3Block(g,dark,0,6,0,44,12,37);d3P(g,'column',stone,0,26,0,12,31,12);d3P(g,'bevel',edge,0,43,0,18,7,18);d3EnvOrb(g,dark,0,74,0,16,16,16);d3EnvOrb(g,'#a3c9dc',0,74,0,10,10,10,0,true);
 for(let j=0;j<3;j++){const r=d3P(g,'torus',j===1?gold:edge,0,74,0,25+j*6,25+j*6,25+j*6);r.rotation.set(.46+j*.67,.32+j*.80,.5+j*.68);for(let t=0;t<4;t++){let a=t*1.57+j*.2;d3P(g,'gem',j%2?pink:aqua,Math.cos(a)*(22+j*5),74+Math.sin(a)*(22+j*5),0,2.3,4,2.3,0,false);}}}
 else if(i===8){d3P(g,'column',dark,0,5,0,35,10,30);d3P(g,'column',stone,0,12,0,30,6,27);const ring=d3P(g,'torus',edge,0,16,0,23,23,23);ring.rotation.x=Math.PI/2;for(let j=0;j<6;j++){let a=j*Math.PI/3;d3Prism(g,stone,Math.cos(a)*24,25,Math.sin(a)*20,4,15,4,.1);d3P(g,'gem',aqua,Math.cos(a)*24,37,Math.sin(a)*20,3,5,3,0,true);}d3Prism(g,pink,0,26,0,9,17,9,0,true);}
 else if(i===9){for(let j=0;j<4;j++){const x=-25+j*17;d3Block(g,j%2?stone:dark,x,7+j*6,0,17,9,44,-.05);}for(const s of [-1,1]){d3Block(g,edge,-30,23,s*20,36,5,5);d3Prism(g,stone,-42,23,s*20,5,16,5);d3P(g,'rock',dark,31,8,s*10,13,7,11,.3);}d3CrystalCluster(g,26,3,.48,3);}
 else if(i===10){for(const s of [-1,1]){d3Block(g,dark,s*17,6,0,29,12,29);d3P(g,'column',stone,s*17,33,0,11,47,11,s*.05);d3P(g,'bevel',edge,s*17,59,0,14,8,14);d3Prism(g,stone,s*17,80,0,11,18,11,s*.16);}d3Prism(g,aqua,0,74,0,5,18,5,.08,true);d3Prism(g,pink,-12,113,0,5,12,5,.44);}
 else{d3Block(g,dark,0,6,0,45,12,40);d3Block(g,stone,0,25,0,24,29,20);d3P(g,'bevel',edge,0,44,0,17,8,15);for(let j=0;j<9;j++){const a=(-1.25+j*.28)*Math.PI;d3Prism(g,j%3?stone:edge,Math.cos(a)*25,79+Math.sin(a)*25,0,7,13,7,-a+Math.PI/2);}d3Prism(g,aqua,0,82,4,7,17,7,0,true);d3P(g,'gem',pink,0,55,10,3,7,3,0,true);}
}
/* Static model grouping: flatten every immobile part to its root and merge
   by material. Preserve shadow as its own transparent draw. */
function d3FlattenScenery(root){
 root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),buckets=new Map(),p=new THREE.Vector3(),n=new THREE.Vector3(),normal=new THREE.Matrix3(),matrix=new THREE.Matrix4();
 root.traverse(o=>{if(!o.isMesh||o.material===delve3D.shadowMat)return;let bucket=buckets.get(o.material);if(!bucket){bucket={pos:[],norm:[]};buckets.set(o.material,bucket);}
 matrix.multiplyMatrices(inv,o.matrixWorld);normal.getNormalMatrix(matrix);const geo=o.geometry,v=geo.attributes.position,ns=geo.attributes.normal,idx=geo.index,count=idx?idx.count:v.count;
 for(let j=0;j<count;j++){const i=idx?idx.getX(j):j;p.fromBufferAttribute(v,i).applyMatrix4(matrix);n.fromBufferAttribute(ns,i).applyMatrix3(normal).normalize();bucket.pos.push(p.x,p.y,p.z);bucket.norm.push(n.x,n.y,n.z);}
 });
 for(const child of [...root.children])if(!(child.isMesh&&child.material===delve3D.shadowMat))root.remove(child);
 for(const [mat,b] of buckets){const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(b.pos,3));geo.setAttribute('normal',new THREE.Float32BufferAttribute(b.norm,3));geo.computeBoundingSphere();root.add(new THREE.Mesh(geo,mat));}
 return root;
}
function d3Scenery(k,o){
 d3EnvGeo();const root=new THREE.Group(),i=Math.max(0,Math.min(11,o.index|0));d3Shadow(root,91,63);const g=d3Body(root);
 [d3Overgrowth,d3Embervault,d3CryptScenery,d3RiftScenery][k](g,i);
 // The landmark's immediate context connects it to the terrain. Keep all
 // auxiliary geometry low so the existing obstacle silhouette remains clear.
 for(let j=0;j<4;j++){const a=j*2.399+i*.64,r=24+j%2*7,x=Math.cos(a)*r,z=Math.sin(a)*r*.73;
  if(k===0){d3MossPatch(g,x,.4,z,.52);if(j%2===0)d3Grass(g,x,z,.72);else d3Flower(g,x,z,.62,'#d4b778');}
  else if(k===1)d3LavaRock(g,x,2,z,.33,j===0&&[0,4,8,11].includes(i));
  else if(k===2){if(j%2===0)d3P(g,'rock','#666574',x,2,z,6,3,5,.2);else d3Block(g,'#8c8797',x,1.5,z,8,2.5,6,.3);}
  else d3Prism(g,j%2?'#8497b9':'#8dafc1',x,3+j%2*2,z,3,5+j%2*3,3,.17*(j-1));
 }
 const b=new THREE.Box3().setFromObject(g,true),size=b.getSize(new THREE.Vector3());const tall=b.max.y>65,hFactor=tall?1.20:1.0;
 g.scale.y=hFactor;root.userData={name:D3_ENV_NAMES[k][i],height:b.max.y*hFactor,width:size.x,depth:size.z,kind:k,index:i};

 root.scale.setScalar(o.s||1);root.rotation.y=(i*1.7+(o.x||0)*.003)%6.28;return root;
}
function d3CachedScenery(k,o){const i=Math.max(0,Math.min(11,o.index|0)),key='landmark:'+k+':'+i,d=delve3D;
 if(!d.models.has(key)){const m=d3Scenery(k,{index:i,s:1,x:0});m.rotation.y=0;d3FlattenScenery(m);d.models.set(key,m);}
 const model=d3CloneModel(d.models.get(key));model.scale.setScalar(o.s||1);model.rotation.y=o.composition?o.angle:(i*1.7+(o.x||0)*.003)%6.28;d3LandmarkPool(model,k,i);return model;
}
function d3LandmarkPool(model,k,i){
 const d=delve3D;if(!d.renderer||typeof document==='undefined')return;
 const luminous=[[],[0,4,9,11],[5,9,11],[0,4,5,6,7,8,11]][k];if(!luminous.includes(i))return;
 if(!d.lightTexture){const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,1,32,32,32);r.addColorStop(0,'rgba(255,255,255,.8)');r.addColorStop(.35,'rgba(255,255,255,.3)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);d.lightTexture=new THREE.CanvasTexture(c);d.lightMats=new Map();}
 if(!d.lightMats.has(k))d.lightMats.set(k,new THREE.MeshBasicMaterial({map:d.lightTexture,color:[0xc8df9b,0xff994d,0x9bc6e4,0x93c6dc][k],transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:k===1?.26:.17}));
 const m=new THREE.Mesh(d.geo.plane,d.lightMats.get(k));m.rotation.x=-Math.PI/2;m.position.y=.07;m.scale.set(111,84,1);model.add(m);
}
function d3Decal(k,o){
 d3EnvGeo();const g=new THREE.Group(),i=o.index%3;
 if(k===0){if(i===0){for(let j=0;j<5;j++){let a=j*2.399;d3Branch(g,'#725b43',[[0,1,0],[Math.cos(a)*12,3,Math.sin(a)*10],[Math.cos(a)*24,0.9,Math.sin(a)*17]],2,'#a28c62');}}else if(i===1){for(let j=0;j<5;j++){let a=j*2.399;d3Grass(g,Math.cos(a)*15,Math.sin(a)*12,.6+j%2*.3);if(j%2===0)d3Flower(g,Math.cos(a)*17,Math.sin(a)*13,.62,'#d4bd79');}}else{d3MossPatch(g,0,1,0,1.1);d3Fern(g,-12,3,.7);d3Fern(g,14,1,.6,1);}}
 else if(k===1){for(let j=0;j<7;j++){let a=j*2.399,r=8+j%3*6;if(i===2)d3Block(g,j%2?'#7f6455':'#615353',Math.cos(a)*r,1.6,Math.sin(a)*r,9,3,7,a*.12);else d3LavaRock(g,Math.cos(a)*r,2.6,Math.sin(a)*r,.3+j%2*.13,i===1&&j%4===0);}}
 else if(k===2){for(let j=0;j<5;j++){const a=j*2.399,x=Math.cos(a)*17,z=Math.sin(a)*13;if(i===0){d3Axis(g,'#c0b29e',[x-3,1.5,z-3],[x+4,2,z+3],1.15);d3EnvOrb(g,'#c0b29e',x-3,1.5,z-3,1.8,1.5,1.8);}else if(i===1)d3Block(g,'#7c7787',x,1.2,z,9,2,6,.1);else d3Grass(g,x,z,.5,2);}}
 else{for(let j=0;j<6;j++){const a=j*2.4,r=9+j%3*6;if(i===1)d3Block(g,j%2?'#7686a3':'#596d8c',Math.cos(a)*r,1.3,Math.sin(a)*r,9,2,7,a*.2);else d3Prism(g,['#768eb3','#a198bf','#82a9be'][j%3],Math.cos(a)*r,3+j%2*2,Math.sin(a)*r,2.5,4+j%2*2,2.5,a*.3);}}
 return g;
}
function d3CachedDecal(k,o){const d=delve3D,key='decal:'+k+':'+o.index;if(!d.models.has(key)){let m=d3Decal(k,o);d3FlattenScenery(m);d.models.set(key,m);}const m=d3CloneModel(d.models.get(key));m.rotation.y=o.angle||0;m.scale.setScalar(o.s||1);return m;}
/* Project the far sculpture of a native arch or oak into a tiny depth grid.
   Constructed once per visible placement; no raycast per creature, GPU
   readback, or artificial rectangular opening. Coordinates exactly match
   the tilted orthographic camera's screen axes and depth. */
function d3NativeArchMask(model){
 const u=model.userData;if(u.opticalMask!==undefined)return u.opticalMask;
 if(!u.opticalArch&&!(u.nativeTree&&u.far?.length))return u.opticalMask=null;
 model.updateMatrixWorld(true);const candidates=u.far?.length?u.far:u.near||[],meshes=[];
 for(const node of candidates)node.traverse(q=>{
  if(!q.isMesh||!q.geometry?.attributes.position)return;
  // Crown sprays have their own translucent material. Include only the
  // opaque trunk and its boughs in a tree's cached sightline test.
  if(u.nativeTree)for(let k=q;k&&k!==model;k=k.parent)if(/canopy/i.test(k.name))return;
  meshes.push(q);
 });
 const count=meshes.reduce((n,q)=>n+Math.floor((q.geometry.index?.count||q.geometry.attributes.position.count)/3),0);
 if(!count||count>12500)return u.opticalMask=null;
 const sin=Math.sin(DELVE_3D_ELEVATION),cos=Math.cos(DELVE_3D_ELEVATION),origin=model.getWorldPosition(new THREE.Vector3()),parts=[],point=new THREE.Vector3();
 let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
 for(const mesh of meshes){
  const attr=mesh.geometry.attributes.position,v=new Float32Array(attr.count*3);
  for(let i=0;i<attr.count;i++){
   point.fromBufferAttribute(attr,i).applyMatrix4(mesh.matrixWorld).sub(origin);
   const x=point.x,y=point.z*sin-point.y*cos,depth=point.y*sin+point.z*cos;
   v[i*3]=x;v[i*3+1]=y;v[i*3+2]=depth;left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
  }
  parts.push({v,index:mesh.geometry.index});
 }
 if(!(right-left>4&&bottom-top>4))return u.opticalMask=null;
 const cols=Math.min(44,Math.max(18,Math.ceil((right-left)/4))),rows=Math.min(56,Math.max(20,Math.ceil((bottom-top)/4))),
  dx=(right-left)/cols,dy=(bottom-top)/rows,depth=new Float32Array(cols*rows);depth.fill(-Infinity);
 if(u.nativeTree){
  // The oak's dense contour points cover a body-sized footprint. Bin
  // them directly so a newly encountered tree needs no triangle scan.
  for(const {v} of parts)for(let i=0;i<v.length;i+=3){
   const x=Math.min(cols-1,Math.max(0,Math.floor((v[i]-left)/dx)));
   const y=Math.min(rows-1,Math.max(0,Math.floor((v[i+1]-top)/dy))),q=x+y*cols;
   depth[q]=Math.max(depth[q],v[i+2]);
  }
 }else for(const {v,index} of parts){
  // Rasterize actual low-detail triangles into the tiny CPU depth grid.
  for(let j=0,n=index?.count||v.length/3;j+2<n;j+=3){
   const ia=(index?index.getX(j):j)*3,ib=(index?index.getX(j+1):j+1)*3,ic=(index?index.getX(j+2):j+2)*3;
   const ax=v[ia],ay=v[ia+1],bx=v[ib],by=v[ib+1],cx=v[ic],cy=v[ic+1],den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
   if(Math.abs(den)<.00001)continue;
   const a0=Math.max(0,Math.floor((Math.min(ax,bx,cx)-left)/dx)),a1=Math.min(cols-1,Math.floor((Math.max(ax,bx,cx)-left)/dx)),
    b0=Math.max(0,Math.floor((Math.min(ay,by,cy)-top)/dy)),b1=Math.min(rows-1,Math.floor((Math.max(ay,by,cy)-top)/dy));
   for(let y=b0;y<=b1;y++)for(let x=a0;x<=a1;x++){
    const px=left+(x+.5)*dx,py=top+(y+.5)*dy,a=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/den,b=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/den,c=1-a-b;
    if(a<-.018||b<-.018||c<-.018)continue;
    const i=y*cols+x,d=a*v[ia+2]+b*v[ib+2]+c*v[ic+2];depth[i]=Math.max(depth[i],d);
   }
  }
 }
 if(!depth.some(Number.isFinite))return u.opticalMask=null;
 return u.opticalMask={cols,rows,left,right,top,bottom,dx,dy,depth,triangles:count};
}
function d3NativeArchOccludes(model,o,p,actors){
 const mask=d3NativeArchMask(model);if(!mask)return null;
 const sin=Math.sin(DELVE_3D_ELEVATION),cos=Math.cos(DELVE_3D_ELEVATION);
 for(const a of actors){
  const player=a===p,foot=a.y+(player?13:(a.rad||12)*.65),dx=a.x-o.x,dz=(foot-o.y)*DELVE_3D_Z,actor=player?delve3D?.player:delve3D?.actorMap.get(a),
   height=Math.max(20,Math.min(170,actor?.userData?.height*(actor?.scale.y||1)||(player?92:a.boss?110:(a.rad||13)*3.1))),
   width=player?7:Math.max(5,(a.rad||12)*.55);
  const samples=[[0,.43],[-width,.52],[width,.52],[0,.72],[0,.23]];
  for(const [offset,f] of samples){
   const h=height*f,px=dx+offset,py=dz*sin-h*cos,az=h*sin+dz*cos,
    ix=Math.floor((px-mask.left)/mask.dx),iy=Math.floor((py-mask.top)/mask.dy);
   if(ix<0||ix>=mask.cols||iy<0||iy>=mask.rows)continue;
   if(mask.depth[iy*mask.cols+ix]>az+.8)return true;
  }
 }
 return false;
}
// Reuse the projected wood mask while the tree stays in view. A side
// branch can cover an eye or a shoulder without crossing the actor's
// centre. Scan only cells inside the body; a small release margin keeps
// a moving edge from switching opacity back and forth at a cell boundary.
function d3BranchBlocks(mask,o,a,hero,holding){
 const dx=a.x-o.x,radius=hero?10:Math.max(6,Math.min(36,(a.rad||12)*.94));
 const pad=holding ? .60 : 0;
 const x0=Math.max(0,Math.floor((dx-radius-mask.left)/mask.dx-pad)),
       x1=Math.min(mask.cols-1,Math.floor((dx+radius-mask.left)/mask.dx+pad));
 if(x0>x1)return false;
 const foot=a.y+(hero?13:(a.rad||12)*.65)-o.y;
 const actor=hero?delve3D?.player:delve3D?.actorMap?.get(a);
 const height=Math.max(20,Math.min(170,actor?.userData?.height*(actor?.scale.y||1)||(hero?92:a.boss?110:(a.rad||13)*3.1)));
 const sin=Math.sin(DELVE_3D_ELEVATION),cos=Math.cos(DELVE_3D_ELEVATION);
 const y0=Math.max(0,Math.floor((foot-height*.90*cos-mask.top)/mask.dy-pad)),
       y1=Math.min(mask.rows-1,Math.floor((foot-height*.21*cos-mask.top)/mask.dy+pad));
 const base=foot*DELVE_3D_Z*cos+.8;
 for(let y=y0;y<=y1;y++){
  const h=(foot-mask.top-(y+.5)*mask.dy)/cos,depth=base+h*sin;
  for(let i=y*mask.cols+x0,end=y*mask.cols+x1;i<=end;i++)if(mask.depth[i]>depth)return true;
 }
 return false;
}
function d3SceneryOccludes(model,o,p,enemies){
 if(!model.userData.height)return false;
 const height=(model.userData.visualHeight||model.userData.height)*model.scale.y*Math.cos(DELVE_3D_ELEVATION),width=Math.max(model.userData.visualWidth||model.userData.width,model.userData.visualDepth||model.userData.depth)*model.scale.x;
 const holding=model.userData.occlusionTrunk;
 model.userData.occlusionTrunk=false;
 if(height<28)return false;
 // Let a faded crown clear a whole shoulder before returning. The hero
 // can change direction twice near its upper corner during one sword cut.
 // Keep the wood and arch tests independent of this leaf-only margin.
 const margin=model.userData.nativeTree&&model.userData.occluding?18:0;
 const covers=a=>{
  const foot=a===p?a.y+13:a.y+(a.rad||12)*.65;
  return foot<o.y+8+margin&&foot>o.y-height-16-margin&&Math.abs(a.x-o.x)<width*.44+8+margin;
 };
 const covered=covers(p)||enemies.some(covers);
 if(covered&&model.userData.opticalArch){const possible=[p,...enemies].filter(covers),optical=d3NativeArchOccludes(model,o,p,possible);if(optical!==null)return optical;}
 if(model.userData.nativeTree){
  // A branch reaching toward the camera can still obscure actors just
  // past the trunk. Confirm real depth before extending a fade there.
  const nearby=a=>{
   const foot=a.y+(a===p?13:(a.rad||12)*.65)-o.y;
   return foot>-height-16&&foot<width*.24&&Math.abs(a.x-o.x)<width*.49+12;
  };
  if(!covered&&!nearby(p)&&!enemies.some(nearby))return false;
  const mask=d3NativeArchMask(model);
  if(mask){
   const blocks=a=>nearby(a)&&d3BranchBlocks(mask,o,a,a===p,holding);
   model.userData.occlusionTrunk=blocks(p)||enemies.some(blocks);
   return covered||model.userData.occlusionTrunk;
  }
  if(!covered)return false;
  // Broad overhead foliage can obscure a hero without the lower trunk
  // doing so. The physical trunk retains its opacity unless it overlaps
  // an actor's projected body; only the crown is then translucent.
  const trunkWidth=Math.min(width*.40,Math.max(model.userData.width*model.scale.x*.76,width*.21)),
   trunk=a=>{const foot=a===p?a.y+13:a.y+(a.rad||12)*.65;return foot<o.y+8&&foot>o.y-height*.57-13&&Math.abs(a.x-o.x)<trunkWidth*.50+8;};
  model.userData.occlusionTrunk=trunk(p)||enemies.some(trunk);
 }
 return covered;
}
/* Low visual-only clusters fill the positive space between landmarks. A sparse
   grid has a finite active window and never participates in collision queries. */
function d3DressingModel(k,variant,stage){
 const g=new THREE.Group(),s=.87+variant%3*.20;d3EnvGeo();
 if(k===0){
  if(variant===0){for(let j=0;j<4;j++)d3Grass(g,-12+j*8,Math.sin(j*1.5)*7,s*.92);for(let j=0;j<4;j++)d3Flower(g,-10+j*7,7*Math.cos(j),s*.82,j%2?'#e8d6a2':'#d1ab69');}
  else if(variant===1){d3Fern(g,-6,0,s*.8,stage===3?1:0);d3Fern(g,8,7,s*.67);d3MossPatch(g,0,1,2,s*.85);}
  else if(variant===2){for(let j=0;j<3;j++)d3P(g,'rock','#72806a',-9+j*8,4-j%2,2+j%2*6,6*s,4*s,5*s,.2);d3Grass(g,6,4,s*.8);d3EnvMushroom(g,-6,0,-4,s*.45,stage===3?'#b98c6e':'#c27d62');}
  else if(variant===3){for(let j=0;j<6;j++){const a=j*2.399,r=6+j%2*8;d3P(g,'rock',['#4e754d','#759751','#8da961'][j%3],Math.cos(a)*r,5+j%2*4,Math.sin(a)*r,7*s,5*s,6*s,.2);}d3Grass(g,12,4,.8);}
  else if(variant===4){for(let j=0;j<4;j++){const a=j*2.399,r=5+j%2*6;d3EnvMushroom(g,Math.cos(a)*r,0,Math.sin(a)*r,.45+j%3*.16,['#b85f5a','#c68d65','#d0aa70'][j%3]);}d3Grass(g,-12,8,.8);}
  else{d3Fern(g,0,0,.9,1);for(let j=0;j<3;j++)d3Flower(g,Math.cos(j*2.4)*8,Math.sin(j*2.4)*9,.9,'#c9c9ab');}
 }else if(k===1){
  if(variant===0){for(let i=0;i<6;i++){let a=i*2.4;d3LavaRock(g,Math.cos(a)*13,2,Math.sin(a)*9,s*.38+i%2*.2,false);}}
  else if(variant===1){for(let i=0;i<4;i++)d3Block(g,i%2?'#8c6b58':'#635152',-12+i*8,1.8,2-i*3,10*s,3.4*s,8*s,.17);d3Grass(g,4,6,s*.55,1);}
  else if(variant===2){d3LavaRock(g,-6,4,0,s*.59,stage===3);d3P(g,'rock','#7a5d57',8,3,-4,8,3,6,.2);d3LavaRock(g,3,3,9,.45,false);}
  else if(variant===3){d3Block(g,'#4c4040',0,3,0,26,6,18);for(let j=0;j<5;j++)d3Block(g,'#9a745d',-10+j*5,6,0,2,2,17);d3LavaRock(g,14,4,-3,.38,false);}
  else if(variant===4){for(let j=0;j<4;j++){const x=-12+j*8;d3P(g,'column','#4c4148',x,4+j%3*3,0,4,8+j%3*6,4,.08);d3P(g,'rock','#a17d61',x,8+j%3*6,0,4,2,4);}}
  else{d3Pipe(g,[[-12,4,-4],[2,4,-4],[8,7,4],[15,7,4]],2.5,'#96705a');d3LavaRock(g,-4,3,7,.48,false);}
 }else if(k===2){
  if(variant===0){d3Grass(g,-6,0,s*.85,2);d3Grass(g,7,6,s*.58,2);d3P(g,'rock','#686778',7,3,4,7*s,3*s,5*s);}
  else if(variant===1){for(let j=0;j<3;j++){const x=-8+j*8,z=j%2*6;d3Axis(g,'#aa9f91',[x-5,1.5,z-3],[x+5,2,z+5],1.5*s);d3EnvOrb(g,'#bbae9c',x-5,2,z-3,2,2,2);}}
  else if(variant===2){for(let j=0;j<4;j++)d3Block(g,j%2?'#847c91':'#5d5c70',-12+j*9,2.8,j%2*5,10*s,4*s,8*s,.1*j);}
  else if(variant===3){d3Block(g,'#535263',0,2,0,23,4,18);for(let j=0;j<4;j++)d3Candle(g,-8+j*5,j%2*4,5+j%3*3,'#c7bda8','#b7c7da');}
  else if(variant===4){d3Block(g,'#565668',0,3,0,21,6,17);const b=d3Block(g,'#828092',0,10,0,13,16,8,-.35);d3Block(g,'#a19bac',-2,15,5,8,2,1,-.35);d3Grass(g,10,4,.7,2);}
  else{d3Skull(g,-4,4,0,.38,'#c1b59f','#514b64',.3);d3Grass(g,8,1,s*.66,2);}
 }else{
  if(variant===0){for(let j=0;j<3;j++)d3Prism(g,['#799ab9','#8791b0','#b0a4c6'][j],-9+j*9,5+j%2*3,3-j%2*5,3*s,8*s+j%2*4,3*s,.11*(j-1));}
  else if(variant===1){for(let j=0;j<4;j++)d3Block(g,j%2?'#7b91ac':'#5c7395',-12+j*8,2.5,2-j*3,10*s,4,8*s,.12*j);}
  else if(variant===2){d3P(g,'rock','#566c88',-4,3,0,8,4,6,.2);d3Prism(g,'#94b9ce',8,5,-2,3.8*s,8*s,3.8*s,.24);d3Prism(g,'#8e88b5',-8,4,7,3,6,3,-.2);}
  else if(variant===3){d3CrystalCluster(g,0,0,.46,4);}
  else if(variant===4){d3Block(g,'#465871',0,2,0,25,4,20);d3Block(g,'#8494ad',0,6,0,19,4,15);d3Prism(g,'#9ea7cd',0,11,0,4,8,4,.14);}
  else{for(let j=0;j<4;j++){const a=j*2.399;d3Prism(g,j%2?'#9ca9c9':'#7a94b5',Math.cos(a)*9,5+j%2*4,Math.sin(a)*7,3.1,7+j%2*4,3.1,.25);}}
 }
 d3FlattenScenery(g);return g;
}
/* Instanced world detail. Each variant/material is submitted once for the active
   viewport, rather than once per tuft. Rebuild only when the visible grid changes. */
function d3RebuildDressingInstances(d){
 for(const m of [...d.dressing.children]){d.dressing.remove(m);if(m.isInstancedMesh)m.dispose();}
 const buckets=new Map();
 for(const model of d.dressingMap.values()){model.updateMatrixWorld(true);model.traverse(o=>{if(!o.isMesh)return;const key=o.geometry.uuid+':'+o.material.uuid;let b=buckets.get(key);if(!b){b={geo:o.geometry,mat:o.material,matrices:[]};buckets.set(key,b);}b.matrices.push(o.matrixWorld.clone());});}
 for(const b of buckets.values()){const m=new THREE.InstancedMesh(b.geo,b.mat,b.matrices.length);b.matrices.forEach((matrix,i)=>m.setMatrixAt(i,matrix));m.instanceMatrix.needsUpdate=true;m.computeBoundingSphere();m.receiveShadow=b.mat!==d.shadowMat&&(d.dressingStyle?.endsWith(':grove')||d.dressingStyle?.endsWith(':crypt')||d.dressingStyle?.endsWith(':foundry')||d.dressingStyle?.endsWith(':rift'));if(m.receiveShadow)d3SculptureEnvironmentLight(b.mat);d.dressing.add(m);}
}
// Cover patches are persistent deterministic world locations. Clusters follow
// the painted banks: mostly open paths, dense ferns/fungi in moss, warm leaves
// and occasional fallen wood beyond. All new detail remains traversable.
function d3UnderstoryPatch(x,y,stage){
 const step=64,rx=d3Hash(x,y,37+stage),ry=d3Hash(y,x,63+stage),wx=(x+.14+rx*.72)*step,wy=(y+.12+ry*.76)*step;
 const f=d3GroveTerrain(wx,wy,stage),r=d3Hash(x,y,91+stage),variation=d3Hash(y,x,113+stage),bank=f.moss+f.leaf;
 // Keep the opening and all main trails readable. A sparse, flat shard can
 // cross a trail; ferns and mushrooms remain at its edge (not on it).
 if(Math.hypot(wx*.93,wy*1.08)<112||r>(bank>.70?.90:bank>.35?.66:.09))return null;
 let variant;
 if(bank<.35)variant=f.stone>.25?5:2;
 else if(f.moss>f.leaf)variant=variation<.64?0:variation<.81?1:variation<.92?2:3;
 else variant=variation<.32?0:variation<.56?1:variation<.72?4:variation<.84?3:stage>1?5:2;
 const scale=.72+.51*d3Hash(x,y,142+stage);
 return {wx,wy,variant,scale,bank};
}
function d3CryptCoverPatch(x,y,stage){
 const step=79,wx=(x+.16+d3Hash(x,y,137+stage)*.68)*step,wy=(y+.14+d3Hash(y,x,163+stage)*.72)*step;
 const f=d3CryptTerrain(wx,wy,stage),r=d3Hash(x,y,191+stage),q=d3Hash(y,x,213+stage);
 // Keep the central nave and its precious brass edge readable. Flat debris
 // occasionally sits in the aisle; taller relics cluster in the side bays.
 const side=1-f.center;
 if(Math.hypot(wx,wy)<110||f.trim>.28||r>(side>.75?.76:side>.3?.45:.09))return null;
 const variant=side<.35?(q<.52?1:2):q<.20?0:q<.39?1:q<.64?2:q<.75?3:q<.90?4:5;
 return {wx,wy,variant,scale:.75+.43*d3Hash(x,y,242+stage),side};
}
function d3FoundryCoverPatch(x,y,stage){
 const step=76,wx=(x+.16+d3Hash(x,y,337+stage)*.68)*step,wy=(y+.14+d3Hash(y,x,363+stage)*.72)*step;
 const f=d3FoundryTerrain(wx,wy,stage),r=d3Hash(x,y,391+stage),q=d3Hash(y,x,413+stage),bay=1-f.aisle;
 if(Math.hypot(wx,wy)<111||r>(bay>.72?.83:bay>.30?.43:.08))return null;
 const variant=bay<.35?(q<.49?0:1):q<.21?0:q<.40?1:q<.58?2:q<.75?3:q<.88?4:5;
 return {wx,wy,variant,scale:.72+.49*d3Hash(x,y,442+stage),bay};
}
function d3RiftCoverPatch(x,y,stage){
 const step=77,wx=(x+.16+d3Hash(x,y,557+stage)*.68)*step,wy=(y+.14+d3Hash(y,x,581+stage)*.72)*step;
 const f=d3RiftTerrain(wx,wy,stage),r=d3Hash(x,y,613+stage),q=d3Hash(y,x,647+stage),edge=1-f.gallery;
 if(Math.hypot(wx,wy)<111||f.inlay>.25||r>(edge>.72?.82:edge>.30?.41:.07))return null;
 const variant=edge<.35?(q<.56?0:4):q<.20?0:q<.44?1:q<.60?2:q<.76?3:q<.87?4:5;
 return {wx,wy,variant,scale:.70+.48*d3Hash(x,y,673+stage),edge};
}
// A patch has a dominant silhouette and, on the material banks only, smaller
// companions. Avoid even visual obstructions on the spawn and the main path.
function d3DressingSatellites(x,y,p,k,stage){
 const density=p.bank??p.side??p.bay??p.edge??0;
 if(density<.53)return [];
 const spots=[],count=density>.80&&d3Hash(x,y,739+stage)>.52?2:1;
 const base=d3Hash(x,y,743+stage)*Math.PI*2;
 for(let i=0;i<count;i++){
  const angle=base+i*2.39996,dist=13+d3Hash(x+i,y,747+stage)*13,wx=p.wx+Math.cos(angle)*dist,wy=p.wy+Math.sin(angle)*dist;
  if(Math.hypot(wx,wy)<119)continue;
  let v;
  if(k===0){const f=d3GroveTerrain(wx,wy,stage);if(f.leaf+f.moss<.49||f.trail>.42)continue;v=p.variant===0?1:p.variant===1?0:2;}
  else if(k===2){const f=d3CryptTerrain(wx,wy,stage);if(f.center>.44||f.trim>.26)continue;v=p.variant===1?2:1;}
  else if(k===1){const f=d3FoundryTerrain(wx,wy,stage);if(f.aisle>.44)continue;v=p.variant===0?1:0;}
  else {const f=d3RiftTerrain(wx,wy,stage);if(f.gallery>.44||f.inlay>.24)continue;v=p.variant===0?4:0;}
  spots.push({wx,wy,variant:v,scale:.48+d3Hash(x,y+i,751+stage)*.30,angle});
 }
 return spots;
}
// A processional path connects the first courtyard to the shrine steps.
// Shape the individual flags, broken edges and short plants together
// once, in world units. No additional textures, colliders or light sources.
function d3GroveApproach(map){
 const vertices=[],colors=[],indices=[],uv=[],paint=new THREE.Color();
 let stoneSeed=0;
 function point(x,y,h,tint,value=1){
  const id=vertices.length/3;
  vertices.push(x,h,y*DELVE_3D_Z);
  if(stoneSeed>0)uv.push(8+x*.011+hash(stoneSeed,2),y*.013+hash(stoneSeed,5));
  else uv.push(-1,-1);
  paint.setHex(tint);colors.push(paint.r*value,paint.g*value,paint.b*value);
  return id;
 }
 const triangle=(a,b,c)=>indices.push(a,b,c);
 const quad=(a,b,c,d)=>indices.push(a,b,c,a,c,d);
 const hash=(a,b)=>d3Hash(a,b,732);
 // The road deliberately thins at the player's feet. A staggered seam
 // and widening gaps describe the missing courses at the far end.
 const courses=[
  [0,-153,20],[1,-142,22],[4,-128,23],[9,-116,23],[12,-99,25],
  [11,-84,24],[5,-68,25],[-4,-53,29],[-11,-37,32],[-12,-21,31],
  [-8,-6,36],[0,12,34],[11,28,33],[24,42,28],[33,56,24],[39,72,24],
  [41,90,25],[37,107,26],[29,122,24],[16,136,22],[2,153,22],[-5,169,23],
  [-6,184,24],[-2,197,24],[9,214,26],[24,230,27],[39,244,26],[54,258,24],
  [70,273,21],[79,288,21],[83,302,19]
 ];
 const stone=[0x8b887f,0x898c90,0xa39a91,0x97988d,0x788287,0x929485];
 function corner(row,u,dy){
  const [x,y,w]=courses[row],a=courses[Math.max(0,row-1)],b=courses[Math.min(courses.length-1,row+1)];
  const lean=(b[0]-a[0])/(b[1]-a[1]);
  return [x+u*w,y-u*w*lean*.33+dy];
 }
 function flag(row,u,v,seed){
  stoneSeed=seed;
  const rand=k=>hash(seed,k);
  const wear=rand(4),gap=.012+.017*wear+(row>23?.08:0),crack=.28+rand(2)*.42;
  const at=(r,x)=>corner(r,x,(rand(r+8)-.5)*1.58);
  const corners=[at(row,u+gap),at(row,v-gap),at(row+1,v-gap),at(row+1,u+gap)];
  const cx=corners.reduce((s,p)=>s+p[0],0)/4,cy=corners.reduce((s,p)=>s+p[1],0)/4;
  const outline=[];
  for(let i=0;i<4;i++){
   const a=corners[i],b=corners[(i+1)%4],c=corners[(i+3)%4];
   const cut=.048+.176*rand(45+i);
   for(const q of [c,b]){
    const x=a[0]+(q[0]-a[0])*cut,y=a[1]+(q[1]-a[1])*cut;
    outline.push([x,y+(i<=1?.45:-.45)]);
   }
   if(i===1&&wear>.44){
    const x=a[0]+(b[0]-a[0])*crack,y=a[1]+(b[1]-a[1])*crack;
    outline.push([x*.74+cx*.26,y]);
   }
  }
  const tint=stone[Math.floor(stone.length*rand(3))],height=-.29+.143*rand(5);
  const age=1.1-.32*wear-.27*Math.max(0,(row-23)/7);
  const center=point(cx,cy,height+.064,tint,age);
  const edge=[],rim=[];
  for(const [x,y] of outline){
   const light=.95+.11*Math.sin(x*.27+y*.21)-.17*wear;
   edge.push(point(x,y,-.467,tint,.33*age));
   rim.push(point(x*.883+cx*.117,y*.886+cy*.114,height,tint,age*light));
  }
  for(let i=0;i<rim.length;i++){
   const k=(i+1)%rim.length;
   triangle(center,rim[k],rim[i]);quad(rim[i],rim[k],edge[k],edge[i]);
  }
  stoneSeed=0;
 }
 function tuft(x,y,r,seed){
  for(let j=0;j<6;j++){
   const t=seed*2.17+j*2.4,h=r*(.55+.51*hash(j,seed));
   const dx=h*Math.cos(t)*.78,dy=h*Math.sin(t)*.48;
   const bx=x+dx*.29,by=y+dy*.26,breadth=(j%2?.221:.174)*h;
   const c=[0x49806b,0x66884a,0x93a350,0x4d8068,0x426752][j%5];
   const a=point(bx-breadth,by,-.44,c,.32),b=point(bx+breadth,by,-.44,c,.44);
   const p=point(bx+dx*.32,by+dy*.32,h*.63,c,.94);
   const q=point(bx+dx*.32+breadth*.94,by+dy*.32,h*.61,c,.83);
   const tip=point(bx+dx,by+dy,h,c,1.29);
   quad(a,b,q,p);triangle(p,q,tip);
  }
 }
 function blossom(x,y,s,t){
  const r=s*1.86,h=s*4.6;
  triangle(point(x-.38,y,-.28,0x41563e),point(x+.38,y,-.28,0x5a7544),point(x+.32,y,h,0x708b4e));
  const mid=point(x+.32,y,h,0xd5a852);
  for(let j=0;j<5;j++){
   const a=t+1.257*j,u=r*Math.cos(a),v=r*Math.sin(a);
   const a1=point(x+.32+.75*u-.37*v,y+.63*v+.27*u,h+.48,0xdcdabd);
   const a2=point(x+.32+u,y+.78*v,h+.73,0xffe9b6);
   const a3=point(x+.32+.75*u+.37*v,y+.63*v-.27*u,h+.59,0xb1b995);
   quad(mid,a1,a2,a3);
  }
 }
 function leaf(x,y,s,t,c){
  const r=2.74*s,dx=Math.cos(t)*r,dy=Math.sin(t)*r*.65;
  const blade=(u,v,h,shade)=>point(x+u*dx-v*dy,y+u*dy+v*dx*.7,h,c,shade);
  const mid=blade(.62,.0,.32,1.08),base=blade(-.28,0,-.04,.56);
  const edge=[[-.26,-.55],[.35,-.39],[.57,-.71],[.69,-.27],[1.58,0],[.65,.29],[.58,.72],[.31,.43],[-.28,.49]];
  let prev=base;
  for(const [u,v] of edge){
   const p=blade(u,v,-.028,v>0?.64:.86);
   triangle(mid,prev,p);prev=p;
  }
  triangle(mid,prev,base);
 }
 for(let row=0;row<courses.length-1;row++){
  const split=(hash(row,1)-.5)*.61;
  const cuts=row%3===1||row===10?[-1,-.43+split*.46,.33+split*.52,1]:[-1,split,1];
  for(let k=0;k<cuts.length-1;k++){
   const absent=row<5?.02:row<8?.13:row<13?.42:row>24?.41:.165;
   if(hash(row,k+34)>absent)flag(row,cuts[k],cuts[k+1],row*5+k+1);
  }
  for(const side of [-1,1]){
   const seed=row*3+side,[x,y,w]=courses[row];
   if(hash(seed,9)<.34)continue;
   const tx=x+side*(w+1+hash(seed,20)*8),ty=y+hash(seed,8)*9;
   for(let i=0;i<4;i++){
    const u=tx+side*(hash(seed,i+71)*16-5),v=ty+hash(seed,i+61)*14-7;
    tuft(u,v,(5.4+hash(seed,i+42)*6.6)*(Math.abs(v)<68?.69:1),seed+i*31);
    if(i<3&&hash(seed,80)>.67)blossom(u+1,v+2,.78+hash(seed,i+5)*.63,i);
   }
   for(let i=0;i<5;i++){
    const u=tx+side*(hash(seed,i+70)*36-18),v=ty+hash(seed,i+101)*22-10;
    leaf(u,v,.64+hash(seed,i+33)*.86,hash(seed,i+19)*6.28,[0xb33724,0x812528,0xe8732f,0xc53722,0xd85328][i]);
   }
  }
 }
 const g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
 g.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
 g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
 g.setIndex(indices);g.computeVertexNormals();g.computeBoundingSphere();
 const material=new THREE.MeshStandardMaterial({map,vertexColors:true,roughness:.92,metalness:.014,side:THREE.DoubleSide});
 d3SculptureEnvironmentLight(material);
 const paintStage=material.onBeforeCompile;
 material.customProgramCacheKey=()=> 'overgrowth-courtyard-v2';
 material.onBeforeCompile=shader=>{
  paintStage(shader);
  if(shader.uniforms.groveStage){
   d3GroundCast(shader,delve3D.groundUniforms);
   shader.fragmentShader=shader.fragmentShader.replace('#include <tonemapping_fragment>',`
    gl_FragColor.rgb*=bgCastColor(bgShade,bgSun);
    #include <tonemapping_fragment>`);
  }
  // Only the flagstones have positive U coordinates. Reuse the native
  // limestone's brush marks while retaining the foliage's own pigments.
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
   if(vMapUv.x>0.){
    vec3 patina=texture2D(map,vMapUv).rgb;
    diffuseColor.rgb*=mix(vec3(1.),patina*vec3(4.6,3.5,3.2),.34);
   }`);
 };
 const model=new THREE.Mesh(g,material);model.name='Overgrowth approach';model.receiveShadow=true;
 return model;
}
// The broken hours. A walkable celestial instrument set into the Rift's
// observatory. All dimensions here are horizontal gameplay units. The
// assembly sits between the lowered floor and the native contact patches.
function d3RiftInstrument(stage,map){
 const pos=[],ink=[],uv=[],idx=[],colors=new Map(),C=Math.cos,S=Math.sin;
 const early=stage===1,late=stage===3;
 const lead=0x211e3b,gold=0xc49259,edge=0xeeb979,oxide=0x607d78,dusk=0x5d5061;
 const blue=0x345487,night=0x1b254f,jade=0x2b888d,plum=0x7d3c68;
 let piece=1;
 const point=(p,z,t,k)=>{
  // The instrument broke through the pupil. Its southern half pitched
  // toward the armillary. The other half still follows the gate.
  const [a,b]=p;
  if(stage===2&&piece===1)p=[a*1.15-8-(b-113)*.12,b*1.084+21+.037*a];
  else if(stage===2&&piece===2)p=[a*1.16+32-(b+118)*.086,b-12-a*.061];
  else if(piece===1)p=[a*1.22-39+(b-113)*.19,b*1.085+28-.165*a];
  else if(piece===2)p=[a*1.14+47-(b+118)*.19,b-12+a*.09];
  k*=.81+.14*C(p[0]*.137+S(p[1]*.096))+.09*S(p[0]*.095-p[1]*.132);
  const i=pos.length/3;
  let paint=colors.get(t);
  if(!paint){paint=new THREE.Color(t);colors.set(t,paint);}
  pos.push(p[0],z,p[1]);
  ink.push(paint.r*k,paint.g*k,paint.b*k);
  uv.push(p[0]*.0083+.37,p[1]*.0127+.16);
  return i;
 };
 function face(a,b,c){
  const area=(pos[b*3+2]-pos[a*3+2])*(pos[c*3]-pos[a*3])-(pos[c*3+2]-pos[a*3+2])*(pos[b*3]-pos[a*3]);
  if(Math.abs(area)<1e-6)return;
  if(area>0)idx.push(a,b,c);else idx.push(c,b,a);
 }
 const line=(a,b)=>t=>[a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t];
 const bend=(a,b,c,d)=>t=>{
  const q=1-t;return [
   q*q*q*a[0]+3*t*q*q*b[0]+3*q*t*t*c[0]+t*t*t*d[0],
   q*q*q*a[1]+3*t*q*q*b[1]+3*q*t*t*c[1]+t*t*t*d[1]];
 };
 // A folded ridge, soft on one flank and chipped silver on the other.
 function rib(path,w,z,base=gold,n=10,value=1){
  let last;
  for(let j=0;j<=n;j++){
   const t=j/n,p=path(t),a=path(t-.001),b=path(t+.001),r=(typeof w==='number'?w:w(t))*.5;
   const dx=b[0]-a[0],dy=b[1]-a[1],s=r/Math.max(1e-5,Math.hypot(dx,dy));
   const wear=(.73+.30*d3Hash(Math.round(p[0]),Math.round(p[1]),stage))*value;
   const row=[point([p[0]+dy*s,p[1]-dx*s],z,base,.41*wear),
    point(p,z+.032,base,1.15*wear),point([p[0]-dy*s,p[1]+dx*s],z,base,.71*wear)];
   if(last)for(let k=0;k<2;k++){face(last[k],last[k+1],row[k]);face(last[k+1],row[k+1],row[k]);}
   last=row;
  }
 }
 // Adjacent pane edges and their centers carry separate glass pigments.
 function pane(a,b,z,tone,lit,n=8){
  let last;
  for(let j=0;j<=n;j++){
   const t=j/n,u=a(t),v=b(t),l=.61+.39*Math.sin(Math.PI*t);
   const row=[point(u,z,tone,.52*l),point(line(u,v)(.34+.18*t),z+.029,lit,l),point(v,z,tone,.94*l)];
   if(last)for(let k=0;k<2;k++){face(last[k],last[k+1],row[k]);face(last[k+1],row[k+1],row[k]);}
   last=row;
  }
 }
 function stone(p,w,h,z,tint,bright,tilt=0){
  const rhombus=[[0,-h],[w,0],[0,h],[-w,0]],v=[],s=S(tilt),c=C(tilt);
  for(const [x,y] of rhombus)v.push(point([p[0]+x*c-y*s,p[1]+y*c+x*s],z,tint,1));
  const apex=point([p[0]-.29*w,p[1]-.23*h],z+.051,bright,1);
  for(let i=0;i<4;i++)face(v[i],v[(i+1)%4],apex);
 }
 // Split glaze curls up along a fresh chip, exposing the lead below.
 function chip(p,w,h,z,tilt,tint,bright){
  const c=C(tilt),s=S(tilt),v=[];
  for(const [x,y] of [[-.67,-.74],[.27,-1],[1,.18],[-.22,1.],[-1,.52]])
   v.push(point([p[0]+x*w*c-y*h*s,p[1]+x*w*s+y*h*c],z,tint,.77));
  const q=point([p[0]+w*.23,p[1]-h*.13],z+.042,bright,.94);
  for(let i=0;i<5;i++)face(v[i],v[(i+1)%5],q);
 }
 function star(p,w,h,z,tint){
  const i=point(p,z+.048,tint,1.23),ring=[];
  for(const [x,y] of [[0,-1],[.21,-.18],[1,0],[.21,.18],[0,1],[-.21,.18],[-1,0],[-.21,-.18]])
   ring.push(point([p[0]+w*x,p[1]+h*y],z,tint,y<0?1:.61));
  for(let k=0;k<8;k++)face(i,ring[k],ring[(k+1)%8]);
 }
 // A low broken ellipse spans the nave. The two rails share a bearing
 // with the gate, but the diagonal fracture removes a different hour on
 // each approach. A missing interval always leaves the chart open.
 function arc(a,b,r){
  return t=>{
   const v=a+(b-a)*t;
   return [(r+6)*S(v),5+r*1.10*C(v)];
  };
 }
 const arcs=early?[[-.14,.16],[.27,.69],[.808,.987]]:
  late?[[-1.85,-1.22],[-1.19,-.94],[-.82,-.37],[-.355,-.22],[.013,.25],[.28,.73],[.77,1.44]]:
  [[-1.73,-1.21],[-1.19,-.11],[-.10,.14],[.19,.78],[.80,1.76]];
 // Alternating blue-grey courses are cut to follow the broken rail.
 for(const [a,b] of arcs){
  if(early)continue;
  const count=Math.ceil((b-a)*4);
  for(let i=0;i<count;i++){
   const lo=a+(b-a)*i/count+.005,hi=a+(b-a)*(i+1)/count-.006;
   const r=141+3.7*C(i*37+a*56),inner=late?98:104;
   const base=arc(lo,hi,inner),outer=arc(lo-.03,hi+.019,r);
   const cut=t=>{
    const q=outer(t),bevel=t<.08?4.9:t>.91?2.8:t>.58&&t<.68?4.7:0;
    return line(q,base(t))(bevel/(r-inner));
   };
   pane(base,cut,-.775,0x435584,(i%2===0)?0x5b69a2:0x506095,5);
   rib(cut,1.14,-.704,oxide,5);
   if(late&&Math.abs(lo)<.82){
    stone(arc(lo+.043,0,120)(0),.93,1.79,-.241,oxide,edge,-lo);
    stone(arc(hi-.039,0,120)(0),1.11,1.63,-.241,oxide,gold,-hi);
   }
  }
 }
 for(const [a,b] of arcs){
  const n=Math.ceil((b-a)*13),h=arc(a,b,123);
  rib(h,13,-.67,lead,n);
  rib(h,8.6,-.57,oxide,n,.68);
  rib(arc(a,b,127.7),1.63,-.46,edge,n);
  rib(arc(a,b,118.3),1.35,-.46,gold,n);
  const divisions=Math.ceil((b-a)*20);
  for(let j=0;j<divisions;j++){
   const v=a+(b-a)*(j+.5)/divisions;
   rib(line(arc(v,v,j%4===0?119.7:122.2)(0),arc(v,v,126.3)(0)),j%4===0?1.60:.84,-.34,j%4===0?edge:gold,1);
  }
 }
 // The first platform still has its brass counterweight and sockets.
 if(early){
  const base=[28,141],inner=[28,131],crown=[32,94];
  const L=bend(crown,[34,117],[13,117],base);
  const R=bend(crown,[49,120],[34,128],base);
  pane(L,R,-.26,night,jade);
  for(const path of [L,R])rib(path,1.89,-.13,gold,9);
  stone(inner,3.7,6.3,-.051,oxide,edge,.079);
  for(const v of [-.121,.142,.289,.67,.841,.956]){
   stone(arc(v,v,123)(0),2.4,3.3,-.204,dusk,edge,-v);
   chip(arc(v,v,132)(0),2.6,1.8,-.32,.32,lead,oxide);
  }
 }
 // The broken stained lancets form a crown. Their hand-set facets end
 // in a small copper setting or in an exposed lead joint.
 function window(a,b,u,h,tone,lit,scar){
  const left=arc(a,a,115)(0),right=arc(b,b,115)(0),peak=arc(u,u,h)(0);
  const A=bend(peak,arc(u-.04,u-.04,h+19)(0),arc(a,a,99)(0),left);
  const B=bend(peak,arc(u+.065,u+.065,h+16)(0),arc(b,b,92)(0),right);
  const spine=bend(peak,arc(u,u,h+22)(0),arc((a+b)*.5,(a+b)*.5,93)(0),arc((a+b)*.5,(a+b)*.5,115)(0));
  pane(A,B,-.66,night,blue);
  if(!scar){
   pane(A,spine,-.54,tone,lit);pane(spine,B,-.54,blue,tone);
   rib(spine,t=>.5+1.2*t,-.43,lead,8);
   const arm=bend(A(.58),A(.41),spine(.49),B(.82));
   rib(arm,.91,-.329,oxide,6);
  }
  for(const path of [A,B]){
   rib(path,4.8,-.227,lead,8);
   rib(path,1.82,-.14,scar?oxide:gold,8,.90);
  }
  if(!scar)stone(peak,2.4,3.9,-.06,dusk,edge,-u);
 }
 if(!early){
  window(-1.34,-.94,-1.18,72,blue,0x426a9d,late);
  window(-.90,-.62,-.83,69,0x245185,jade,false);
  window(-.57,-.33,-.48,80,plum,0x875794,false);
  if(!late)window(-.32,-.151,-.23,97,oxide,blue,false);
  window(.18,.386,.32,84,jade,0x58abb4,false);
  window(.428,.719,.78,67,blue,0x866ca3,false);
  window(.792,1.12,1.09,79,0x28496c,0x4277a0,false);
  window(1.146,1.46,1.35,94,oxide,blue,true);
 }
 // The cracked plate has a polar pointer. It remains low in value and
 // never closes around a character like a circular attack warning.
 if(!early){
  const n=late?[4,79]:[1,86],s=late?[-13,175]:[0,170];
  const L=bend(n,[-11,107],[-34,107],s),R=bend(n,[11,102],[31,107],s);
  pane(L,R,-.24,0x23224b,0x47406f,12);
  for(const path of [L,R])rib(path,t=>1.4+2.3*S(t*Math.PI),-.14,gold,11);
  if(stage===2){
   // This dial still has its castings. Farther in, the socket survives
   // but the complete counterweight has been torn away.
   for(const d of [-1,1]){
    const arm=bend([d*13,118],[d*21,127],[d*27,142],[d*16,150]);
    rib(arm,t=>4.2-t*2.8,-.117,lead,8);
    rib(arm,t=>2.3-t*1.4,-.05,gold,8);
    stone(arm(.88),2.83,6.51,.013,night,0x997aaa,d*-.38);
    star(arm(.88),1.22,2.79,.079,edge);
   }
  }
  const lens=[0,119];
  stone(lens,12,27,-.08,lead,gold,.06);stone(lens,9,20,.002,jade,0x84cee0,.06);
  star(lens,6.25,12,.071,0xc2bf9d);
  for(const v of [.22,.42,.63]){
   const p=L(v),q=R(v);
   stone(p,.96,1.87,-.064,lead,edge,-.11);
   stone(q,1.03,1.66,-.064,lead,edge,.29);
  }
  if(late){
   for(const [x,y,w,h,k,metal] of [[-24,147,3,4,.17,1],[-19,150,1.7,2.4,.68,0],[-12,158,2.9,3.6,.38,1],[29,148,4.3,2.3,-.14,0],[33,143,1,1,-.84,1],[37,145,2.2,1.3,-.09,0],[94,93,3.7,5,.68,0],[96,84,1.9,3,.91,1]])
    chip([x,y],w,h,-.27,k,metal?dusk:night,metal?gold:blue);
   rib(line([20,94],[27,84]),1.23,-.024,gold,1);
   rib(line([27,84],[28,91]),1.09,-.027,oxide,1);
  }
  if(late)stone([-25,142],3.2,6.6,-.12,plum,edge,-.84);
 }
 // The upper instrument forks around a broken meridian. The central
 // walk stays clear. Socket positions trace the Watcher's two pinions.
 piece=2;
 for(const side of [-1,1]){
  const p=(x,y)=>[x*side+2,y],bias=side<0?1:-1;
  const A=bend(p(0,-129),p(16,-95),p(94,-124),p(99,-39));
  const B=bend(p(0,-129),p(34,-64),p(66,-109),p(99,-39));
  if(!early){
   pane(A,B,-.60,0x263f6d,side===1?jade:0x664980,17);
   for(const [path,w,v] of [[A,2.6,1],[B,1.9,.82]]){
    rib(path,w+3,-.50,lead,17);
    rib(path,w,-.39,side===1&&late?oxide:gold,17,v);
   }
   for(const i of [.29,.51,.73]){
    const q=bend(A(i),A(i+.21),B(i-.1),B(i+.08));rib(q,1.24,-.29,dusk,5);
   }
   const strut=bend(p(10,-117),p(33,-66),p(72,-99),p(79,-51));
   rib(strut,3.4,-.21,lead,11);rib(strut,1.28,-.115,oxide,11);
   stone(A(.71),1.07,2.55,-.194,dusk,edge,-.22*bias);
   stone(A(.74),.78,1.73,-.191,dusk,edge,.09*bias);
   stone(p(79,-51),3.9,7.1,-.02,dusk,edge,.21*bias);
  }
  const wing=bend(p(99,-39),p(78,-47),p(72,-17),p(100,25));
  if(stage===2&&side===-1){
   rib(wing,t=>8.3-t*3.1,-.56,lead,13);
   rib(wing,t=>4.3-t*1.3,-.44,oxide,13);
   rib(wing,1.03,-.33,gold,13);
   const seat=wing(.991);
   stone(seat,6.79,13.2,-.284,lead,gold,.41);
   stone(seat,4.5,9.3,-.205,blue,jade,.41);
   star(seat,2.9,5.4,-.134,edge);
   for(const t of [.23,.36,.46]){
    const p=wing(t);
    stone(p,1.71,2.42,-.231,dusk,edge,.13);
   }
  }
 }
 if(!early){
  stone([2,-116],15,36,-.08,lead,oxide);
  stone([2,-116],10,24,-.016,dusk,gold);
  star([2,-115],13.5,21,.049,gold);
  stone([2,-115],3.6,5.6,.113,plum,0xd2759d);
  for(const k of [-1,1]){
   stone([2+9*k,-116],1.13,1.41,.044,oxide,edge,.15);
   stone([2,-115+13*k],.98,1.36,.046,oxide,edge,.12);
  }
  if(late){
   chip([-102,-52],2.9,4.6,-.044,.63,dusk,gold);
   chip([-98,-43],2.1,2.5,-.061,.12,night,blue);
   chip([-95,-40],1.1,1.7,-.062,-.22,lead,oxide);
  }
 }
 // The short pole of the original gnomon lines up with the quartz
 // aloft in the hand. A folded metal feather remains on the western side.
 if(early){
  piece=0;
  const A=bend([39,-152],[24,-101],[-17,-132],[-61,-71]);
  const B=bend([39,-152],[7,-130],[-40,-135],[-61,-71]);
  pane(A,B,-.46,blue,jade,14);
  for(const path of [A,B]){
   rib(path,4.5,-.347,lead,13);
   rib(path,t=>1.11+t*1.36,-.23,gold,13);
  }
  const wire=bend([39,-152],[11,-115],[-30,-138],[-61,-71]);
  rib(wire,1.42,-.132,oxide,14);
  for(const f of [.13,.31,.56,.72,.89])rib(line(A(f),B(f)),1.36,-.064,dusk,1);
  const tip=[4,-122];
  stone(tip,8.6,15,-.065,lead,oxide,.33);
  star(tip,7.8,14,.012,gold);
  stone(tip,2.15,4.53,.097,jade,0xb8eed1,.33);
  chip([-60,-64],1.6,3.6,-.31,-.21,lead,edge);
  chip([-65,-61],1.3,1.6,-.23,.15,dusk,oxide);
 }
 // Parts thrown south from the impact. Their matching cast edges
 // point back to the missing hour. The straight lane stays walkable.
 piece=0;
 if(!early){
  const A=bend([-67,188],[-62,208],[-11,228],[52,277]);
  const B=bend([-67,188],[-27,214],[31,226],[52,277]);
  const trim=bend([-67,188],[-32,212],[6,228],[52,277]);
  pane(A,B,-.66,night,0x475495,10);
  rib(A,5.31,-.49,lead,10);rib(A,1.65,-.37,gold,10);
  rib(B,4.84,-.48,lead,10);rib(B,1.47,-.36,oxide,10);
  rib(trim,1.21,-.29,gold,8,.74);
  for(const i of [.19,.38,.53,.63,.79]){
   const end=i-.06;
   rib(line(A(i),B(end)),2.65,-.28,lead,1);
   rib(line(A(i),B(end)),.84,-.16,dusk,1);
   stone(A(i),1.36,1.53,-.068,oxide,gold,.55);
  }
  for(const [x,y,w,h,k] of [[23,265,4,3,.74],[34,282,1.34,3.37,.37],[39,276,3.04,2.6,.3],[7,234,3,4,-.11],[5,227,1.6,2.5,.55],[-45,215,4.3,1.34,.74],[-51,216,2.9,1.38,.32],[-34,223,1.46,2.35,.27]])
   chip([x,y],w,h,-.31,k,lead,k>.5?oxide:blue);
  stone([44,252],1.78,3.6,-.04,dusk,gold,.68);
  star([15,244],3.6,6.8,-.043,oxide);
 }
 const g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 g.setAttribute('color',new THREE.Float32BufferAttribute(ink,3));
 g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
 // Landmark sites can reflect about X. Reflect the relief locally
 // so the instancing matrices always retain a positive determinant.
 g.setAttribute('riftFlip',new THREE.InstancedBufferAttribute(new Float32Array(4),1));
 g.setIndex(idx);g.computeVertexNormals();g.computeBoundingSphere();
 g.boundingSphere.radius+=Math.abs(g.boundingSphere.center.x);
 g.boundingSphere.center.x=0;
 const material=new THREE.MeshStandardMaterial({map,vertexColors:true,roughness:.73,metalness:.13,side:THREE.DoubleSide});
 d3SculptureEnvironmentLight(material);
 const paintStage=material.onBeforeCompile;
 material.customProgramCacheKey=()=> 'rift-instrument-v1';
 material.onBeforeCompile=shader=>{
  paintStage(shader);
  shader.vertexShader='attribute float riftFlip;\n'+shader.vertexShader
   .replace('#include <begin_vertex>','#include <begin_vertex>\n transformed.x*=riftFlip;')
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n objectNormal.x*=riftFlip;');
  // The geometric normal still points up on a mirrored site.
  shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_begin>',
   '#include <normal_fragment_begin>\n normal*=faceDirection;');
  if(shader.uniforms.riftStage){
   d3GroundCast(shader,delve3D.groundUniforms);
   shader.fragmentShader=shader.fragmentShader.replace('#include <tonemapping_fragment>',`
    float wear=smoothstep(.02,.49,grain.g);
    vec3 tarnish=vec3(.56,.74,.96)*bgLuma(gl_FragColor.rgb);
    gl_FragColor.rgb=mix(gl_FragColor.rgb,tarnish,.21-.14*wear)*(.68+.14*wear)*bgCastColor(bgShade,bgSun);
    #include <tonemapping_fragment>`);
  }
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
   vec3 grain=texture2D(map,vMapUv).rgb;
   diffuseColor.rgb*=vec3(.74,.69,.65)+grain*vec3(1.56,1.12,.72);
  `);
 };
 const model=new THREE.InstancedMesh(g,material,4);model.name='The broken hours';model.receiveShadow=true;
 return model;
}
function d3RiftCourt(d,active,stage){
 if(d.riftCourt)for(const m of d.riftCourt)if(m)m.visible=false;
 if(!active)return;
 const u=d.groundUniforms;
 if(!u.siteCount.value)return;
 const list=(d.riftCourt??=[]),model=(list[stage]??=d3RiftInstrument(stage,u.groveMoss.value));
 if(model.userData.siteTag!==d.groundSiteTag){
  model.userData.siteTag=d.groundSiteTag;
  if(!model.parent)d.scene.add(model);
  const M=new THREE.Matrix4(),flip=model.geometry.attributes.riftFlip;
  model.count=u.siteCount.value;
  for(let i=0;i<model.count;i++){
   const f=u.siteFrames.value[i],c=f.z,s=f.w,z=DELVE_3D_Z;
   M.set(c,0,-s,f.x,0,1,0,0,s*z,0,c*z,f.y*z,0,0,0,1);
   model.setMatrixAt(i,M);
   flip.setX(i,d.riftCourtFrames[i].flip);
  }
  flip.needsUpdate=true;
  model.instanceMatrix.needsUpdate=true;
  model.computeBoundingSphere();
 }
 model.visible=model.count>0;
}

// The hot dies of the Magma Heart. The full casting line is mounted flush
// with the deep foundry floor, between the chimney and the crucibles.
// The blue return rack ends in a broken tool. No moving or flashing lights.
function d3CastingLine(map){
 const pos=[],ink=[],heat=[],uv=[],idx=[],colors=new Map();
 const iron=0x4e5262,steel=0x91a6b1,soot=0x262434,black=0x181b2a;
 const brass=0xba8862,bronze=0x80604f,gold=0xe5b571,blue=0x51627a,red=0x843d2f;
 function v(x,y,z,t,k=1,h=0){
  let color=colors.get(t);
  if(!color){color=new THREE.Color(t);colors.set(t,color);}
  const i=heat.length;
  k*=.87+.15*Math.cos(x*.15+y*.065)+.09*Math.sin(y*.118-x*.06);
  pos.push(x,z,y*DELVE_3D_Z);
  ink.push(k*color.r,k*color.g,k*color.b);
  heat.push(h);uv.push(.0082*x+.0011*y+.17,.0087*y-.0014*x+.52);
  return i;
 }
 function face(a,b,c){
  const u=(pos[b*3+2]-pos[a*3+2])*(pos[c*3]-pos[a*3])-(pos[c*3+2]-pos[a*3+2])*(pos[b*3]-pos[a*3]);
  if(Math.abs(u)<.00001)return;
  if(u>0)idx.push(a,b,c);else idx.push(c,b,a);
 }
 function join(a,b,wrap=false){
  for(let j=0;j<a.length-(wrap?0:1);j++){
   const k=(j+1)%a.length;
   face(a[j],a[k],b[k]);face(a[j],b[k],b[j]);
  }
 }
 const flat=(x,y,tilt=0)=>{
  const c=Math.cos(tilt),s=Math.sin(tilt);
  return (u,w)=>[x+c*u-s*w,y+s*u+c*w];
 };
 const plate=[[-.95,-.68],[-.62,-1],[.66,-1],[1,-.82],[.97,.66],[.72,.91],[-.78,1],[-1,.68]];
 const pin=[[-.92,-.36],[.02,-1],[.92,-.37],[.77,.79],[-.69,.76]];
 const lozenge=[[0,-1],[1,0],[-.06,1],[-1,0]];
 function die(frame,x,y,w,h,z,shape,base,tint,k=1,hot=0,ratio=.77){
  const outside=[],inside=[];
  for(const [u,p] of shape){
   const f=.85-.26*u-.18*p+.13*Math.sin(.19*x+.17*y+u*4.7-p*3.9);
   outside.push(v(...frame(x+w*u,y+h*p),z,base,.27*k,hot*.03));
   inside.push(v(...frame(x+w*u*ratio,y+h*p*ratio),z+.037,tint,k*f,hot*.47));
  }
  join(outside,inside,true);
  const top=v(...frame(x-.17*w,y-.22*h),z+.054,tint,k*1.08,hot);
  for(let j=0;j<inside.length;j++)face(inside[j],top,inside[(j+1)%inside.length]);
 }
 function bar(frame,start,end,profile,n=1){
  let last;
  for(let j=0;j<=n;j++){
   const t=j/n,y=start+(end-start)*t;
   const section=typeof profile==='function'?profile(t,y):profile;
   const row=section.map(([x,z,tone,k,h])=>v(...frame(x,y),z,tone,k,h));
   if(last)join(last,row);
   last=row;
  }
 }
 function stud(frame,x,y,r,z=-.014,tint=brass){
  die(frame,x,y,r,r*.93,z,pin,soot,tint,1.08,0,.61);
 }
 // Each section is normal to the track centerline.
 function bank(x){
  return (w,y)=>{
   const slope=(x(y+.25)-x(y-.25))*2,r=w/Math.hypot(1,slope);
   return [x(y)+r,y-r*slope];
  };
 }
 function rail(side,deck,start,end,w,tone=bronze,n=10){
  const r=side*w,edge=tone===bronze?brass:steel;
  bar(deck,start,end,[[-4.35,-.502,soot,.86],[-2.6,-.375,soot,.89],[-1.7,-.319,edge,.97],
   [-1,-.307,tone,.95],[1.77,-.309,tone,.49],[3.27,-.47,soot,.78]]
   .map(([x,...a])=>[r+x,...a]),n);
 }

 function footing(frame,a,b,s,w,n){
  for(let i=0;i<n;i++){
   const t=i/n,y=a+(b-a)*(t+.5/n),j=1+d3Hash(i,s)*2;
   const x=w*s,dy=(b-a)/n*.55,blueShade=i%4===2;
   const edge=blueShade?blue:iron;
   nib(frame,x,y,j+5.3,dy,-.638,soot);
   nib(frame,x-s,y-.5,5.5,dy*.94,-.551,edge);
   if(i%2===0)stud(frame,x-s,y-1,1.59,-.441,bronze);
  }
 }
 function nib(frame,x,y,w,h,z,theme){
  const broken=[[-1,-.27],[-.21,-1],[1,-.44],[.64,.23],[-.44,1],[-.95,.31]];
  const ring=broken.map(([u,t])=>v(...frame(x+w*u,y+h*t),z,theme,.37-.16*u));
  const core=v(...frame(x-.15*w,y-.25*h),z+.057,theme,.87);
  for(let i=0;i<ring.length;i++)face(ring[i],core,ring[(i+1)%ring.length]);
 }
 function scrape(frame,x,y,u,w,z,metal=steel,width=1){
  const a=v(...frame(x,y),z,metal,.65),b=v(...frame(u,w),z,metal,.34);
  const d=Math.max(.1,Math.hypot(x-u,y-w));
  const c=v(...frame((x+u)*.5+(w-y)*width/d,(y+w)*.5+(x-u)*width/d),z+.009,metal,1.09);
  face(a,b,c);
 }
 // This cutout echoes the octagonal striking shoe under the guardian's
 // fist. The first cast is still in its jaws. The next one is halfway
 // out, exposing the lower rail. The last tool broke against the stop.
 const shoe=[[-.88,-.52],[-.45,-1],[.57,-.88],[1,-.21],[.83,.69],[.32,.94],[-.42,.93],[-.93,.53]];
 const run=bank(y=>-94-.00014*(y-379)*(y-379)+11*Math.cos(.021*(y-383))-24*Math.exp(-.00052*(y-197)*(y-197)));
 for(const side of [-1,1])footing(run,208,516,side,20,11);
 bar(run,204,520,[[-20,-.584,iron,.67],[0,-.558,black,.86],[20,-.584,iron,.59]],20);
 // Exposed track between the shoes. A thin hot seam descends into the
 // slot and dies away behind the empty mould. The flanks are cool steel.
 bar(run,209,517,(t,y)=>{
  const h=.88*Math.max(0,1-1.67*t)**1.67,p=Math.sin(y*.133)*1.5;
  return [[-17,-.49,soot,.92],[-13,-.46,iron,.71],[-8,-.47,blue,.54],
    [-5+p,-.44,soot,.82,h*.16],[-2+p,-.42,bronze,.62,h],
    [2+p,-.46,soot,.88,h*.15],[6,-.47,black,.98],[13,-.44,blue,.77],[17,-.49,soot,.76]];
 },24);
 for(const side of [-1,1]){
  rail(side,run,202,332,19,iron,11);
  rail(side,run,side>0?348:336,side>0?505:519,19,blue,12);
 }
 for(const [y,tilt,left,right] of [[210,.11,-24,24],[251,-.12,-23,24],[270,.02,-21,23],
    [318,.09,-25,24],[337,.08,-23,8],[379,-.15,-21,24],[403,.15,-21,23],
    [461,-.045,-20,21],[478,.11,-23,21],[517,-.14,-22,11]]){
  const cross=(u,m)=>run(m,y+u+m*tilt);
  bar(cross,left,right,[[-4,-.392,black,.89],[-2.7,-.327,steel,.56],
   [-1.9,-.309,iron,1],[2.4,-.336,blue,.49],[4,-.389,soot,.67]],2);
  if(y===337||y===251||y===461)stud(cross,0,left+4,2.32,-.24);
 }
 const jaw=[[-1,-.8],[.47,-1],[1,-.19],[.52,.69],[-.41,1],[-.86,.28]];
 function clampAt(x,y,r,glint){
  const side=x>0?1:-1,frame=(u,t)=>run(x+side*u,y+t);
  die(frame,0,0,r,r*1.6,-.264,jaw,black,blue,.76,0,.75);
  die(frame,-1,-1,r*.69,r*.89,-.167,plate,soot,glint?bronze:iron,.77);
  if(glint)stud(frame,-1.5,-1,r*.31,-.083,brass);
  scrape(frame,-2,-r*.96,r*.52,-r*.63,-.076,glint?brass:steel);
 }
 clampAt(-20,224,7,true);clampAt(20,231,6.5,true);
 clampAt(-20,302,6.8,true);clampAt(19,347,5,false);
 clampAt(-18,371,8,false);clampAt(18,397,5,false);
 clampAt(19,435,6.5,true);clampAt(-19,476,6,false);
 const slots=(f,h,count)=>{
  for(let i=-1;i<count-1;i++){
   const x=i*9.7;
   die(f,x,0,4.17,10.1-1.65*Math.abs(i),-.079,lozenge,black,h>.4?bronze:blue,.76,h*.24,.70);
   die(f,x,0,2.63,7.6-1.6*Math.abs(i),.009,lozenge,soot,h>.4?gold:steel,.47,h*(1-.28*Math.abs(i)));
  }
 };
 const first=(x,t)=>run(x,229+t);
 die(first,0,0,21.7,19.2,-.271,shoe,black,brass,.81,.10,.84);
 die(first,0,0,18.8,16.6,-.18,shoe,black,iron,.69,.036,.89);
 slots(first,.93,3);
 scrape(first,-17,-9,-10,-18,-.095,gold,1.27);
 scrape(first,19,1,17,10,-.094,steel,1.13);
 const loose=(x,t)=>run(-2.9+x*.95+t*.22,300+t*.89-x*.22);
 die(loose,0,0,21.5,17.8,-.252,shoe,black,steel,.71,0,.82);
 die(loose,0,0,18.5,15.4,-.158,shoe,soot,blue,.59,0,.9);
 slots(loose,.69,3);
 scrape(loose,-10,15,7,15,-.093,brass,1.14);
 scrape(loose,-18,1,-16,-7,-.079);
 // Empty fireclay mould, tilted packer and two dark clinker fragments.
 const pit=(x,t)=>run(x,371+t);
 die(pit,1,0,15,19,-.28,shoe,black,bronze,.58,.055,.76);
 die(pit,1,0,12.3,15,-.19,shoe,iron,soot,.53,0,.84);
 die(pit,-2,-3,3.4,10,-.109,lozenge,black,red,.45,.207);
 nib(pit,4,5,6,8,-.104,iron);nib(pit,-6,9,6,4,-.089,blue);
 scrape(pit,10,-11,12.5,-4,-.084,brass);
 const cold=(x,t)=>run(3+x*.79-t*.084,440+t*1.15+x*.088);
 die(cold,0,0,19,17,-.237,shoe,black,blue,.86,0,.78);
 die(cold,0,0,15,14,-.153,plate,soot,iron,.74,0,.83);
 slots(cold,.078,2);
 scrape(cold,6,-12,11,-4,-.057,steel,1.25);
 scrape(cold,11,-5,7,11,-.051,steel,.69);
 const broken=flat(-100,502,-.26);
 const shard=[[-.88,-.52],[-.45,-1],[.33,-.88],[.21,-.12],[.57,.27],[.26,.94],[-.42,.93],[-.93,.53]];
 die(broken,0,0,21.8,15.4,-.25,shard,black,blue,.83,0,.82);
 die(broken,-3,-1,13.8,12.4,-.15,shard,black,iron,.67);
 slots(broken,0,2);
 nib(broken,12,-13,6,8,-.19,blue);
 scrape(broken,4,-17,1,0,-.084,steel,1.13);
 scrape(broken,2,0,10,6,-.084,steel);
 for(const [x,y,w,h] of [[-104,487,3.7,9.9],[-78,527,5.7,8.4],[-117,517,3.8,5.61],[-115,509,1.8,3],
    [-107,538,12,8],[-102,529,4,5],[-123,540,1.7,4.6],[-85,550,4,2.5],[-72,544,15,6],
    [-59,538,5,6],[-62,552,3.1,3.7],[-68,562,1.75,2.2],[-76,567,4.67,2.6],[-126,551,3.3,2.6]])
  nib(flat(x,y,.42),0,0,w,h,-.29,iron);
 // Under the eastern brick stack, close the edges with cold, irregular
 // firebrick. Two narrow veins of iron show through broken blue scale.
 const tongue=bank(y=>106+.00187*(y-417)*(y-417)-8*Math.cos(.022*(y-363)));
 bar(tongue,261,525,(t,y)=>{
  const h=Math.max(.018,1.08-2.05*Math.abs(t-.26))**1.48;
  const fissure=2.4*Math.sin(y*.173)+1.7*Math.cos(y*.084);
  return [[-23,-.556,iron,.61],[-17,-.465,soot,1],[-11,-.45,blue,.54,h*.049],
    [-7+fissure*.51,-.41,bronze,.42,h*.16],[-4+fissure*.55,-.39,bronze,.73,h*.74],
    [fissure*.35,-.41,soot,.83,h*.12],[5,-.426,iron,.75,h*.06],
    [9+fissure*.5,-.439,red,.53,h*.43],[17,-.46,soot,.8,h*.02],[22,-.52,iron,.59]];
 },31);
 for(const side of [-1,1]){
  footing(tongue,273,524,side,21,8);
  rail(side,tongue,268,side>0?522:505,20,blue,20);
 }
 for(const [y,w,tilt] of [[282,9,.17],[304,7,-.14],[328,5,-.06],[357,6,-.28],[386,7,-.2],
    [427,11,.15],[458,8,.1],[486,7,.33],[509,9,.29]]){
  const cross=(u,m)=>tongue(m,y+u+m*tilt);
  const a=y===386?1:-22,b=y===509?4:22;
  bar(cross,a,b,[[-w,-.289,black,.85],[-w+1.13,-.23,steel,.58],[-w*.57,-.215,iron,.68],
    [w*.65,-.23,blue,.45],[w,-.30,soot,.89]],2);
  for(const side of [-1,1])if(side*19>=a&&side*19<=b)stud(cross,-.93,side*19,2.32,-.152,bronze);
  if(y===304||y===357||y===458)scrape(cross,-w+1.17,-19,-w+1.55,1,-.136,brass,.86);
 }
 for(const [x,y,w,h] of [[-12,341,9,5.4],[12,350,8,5.6],[-7,372,3,3.6],[-11,396,7,13],
   [12,404,8,9],[9,414,11,7],[-4,408,5,5],[13,445,12,13],[5,467,8,3.1],[-13,471,12,7],
   [2,500,12,16],[-13,517,11,5],[-1,531,9,7],[10,523,9,11],[20,528,6,4]]){
  nib(tongue,x,y,w,h,-.376,iron);
 }
 for(const [x,y,w,h] of [[-4,311,2.7,5.2],[-7,321,2.8,6],[-3,341,2.7,5],[3,344,1.5,2.8],[1,399,1.6,5.8]]){
  die(tongue,x,y,w,h,-.346,lozenge,bronze,brass,.58,y<350?.73:.25);
 }
 const g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 g.setAttribute('color',new THREE.Float32BufferAttribute(ink,3));
 g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
 g.setAttribute('kilnHeat',new THREE.Float32BufferAttribute(heat,1));
 // Put the upper layers first so the submerged surfaces benefit from
 // early depth testing. This order is fixed when the mesh is built.
 const levels=Array.from({length:8},()=>[]);
 for(let i=0;i<idx.length;i+=3){
  const a=idx[i],b=idx[i+1],c=idx[i+2],y=(pos[3*a+1]+pos[3*b+1]+pos[3*c+1])/3;
  levels[Math.max(0,Math.min(7,Math.floor(.79-y*10)))].push(a,b,c);
 }
 g.setIndex(levels.flat());g.computeVertexNormals();g.computeBoundingSphere();
 const material=new THREE.MeshStandardMaterial({map,vertexColors:true,roughness:.65,metalness:.28});
 d3SculptureEnvironmentLight(material);
 const stagePaint=material.onBeforeCompile;
 material.customProgramCacheKey=()=> 'foundry-casting-line-2';
 material.onBeforeCompile=shader=>{
  stagePaint(shader);
  shader.vertexShader='attribute float kilnHeat;\nvarying float vHeat;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vHeat=kilnHeat;');
  shader.fragmentShader='varying float vHeat;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
   vec3 plateGrain=texture2D(map,vMapUv).rgb;
   float abrasion=smoothstep(.021,.127,plateGrain.g);
   float bruise=smoothstep(.004,.053,plateGrain.r-plateGrain.b);
   diffuseColor.rgb*=mix(vec3(.48,.57,.67),vec3(1.39,1.31,1.17),abrasion);
   diffuseColor.rgb+=bruise*vec3(.057,.027,.011);`);
  if(shader.uniforms.foundryStage){
   d3GroundCast(shader,delve3D.groundUniforms);
   shader.fragmentShader=shader.fragmentShader.replace('#include <tonemapping_fragment>',`
    float fire=vHeat*(.76+.23*abrasion);
    gl_FragColor.rgb*=.72*bgCastColor(bgShade,bgSun);
    gl_FragColor.rgb+=vec3(.76,.108+.28*fire,.014+fire*.036)*fire;
    #include <tonemapping_fragment>`);
  }
 };
 const model=new THREE.Mesh(g,material);
 model.name='The Magma Heart casting line';model.receiveShadow=true;
 return model;
}
function d3FoundryRun(d,active,stage,w,h){
 const visible=active&&stage===3&&Math.abs(game.camX)<w*.5+185&&game.camY>-h*.5+164&&game.camY<h*.5+585;
 if(visible&&!d.foundryLine){
  d.foundryLine=d3CastingLine(d.groundUniforms.groveLeaf.value);
  d.scene.add(d.foundryLine);
 }
 if(d.foundryLine)d.foundryLine.visible=visible;
}

function d3WorldDressing(d,k,stage,w,h,understory=false,cryptCover=false,foundryCover=false,riftCover=false){
 d3RiftCourt(d,k===3&&riftCover,stage);
 d3FoundryRun(d,k===1&&foundryCover,stage,w,h);
 const approach=understory&&k===0&&stage===1&&Math.abs(game.camX)<w*.5+151&&game.camY>-h*.5-185&&game.camY<h*.5+338;
 if(approach&&!d.grovePath){d.grovePath=d3GroveApproach(d.groundUniforms.groveStone.value);d.scene.add(d.grovePath);}
 if(d.grovePath)d.grovePath.visible=approach;
 const style=k+':'+stage+':'+(understory?'grove':cryptCover?'crypt':foundryCover?'foundry':riftCover?'rift':'classic');
 let dirty=false;if(d.dressingStyle!==style){d.dressingStyle=style;d.dressingMap.clear();dirty=true;}
 const step=understory?64:cryptCover?79:foundryCover?76:riftCover?77:111,west=Math.floor((game.camX-w/2-62)/step),east=Math.floor((game.camX+w/2+62)/step),north=Math.floor((game.camY-h/2-64)/step),south=Math.floor((game.camY+h/2+64)/step),active=new Set();
 function place(id,wx,wy,v,scale,angle){
  active.add(id);let model=d.dressingMap.get(id);
  if(!model){
   const key=understory?'understory:'+v:cryptCover?'crypt-cover:'+v:foundryCover?'foundry-cover:'+v:riftCover?'rift-cover:'+v:'dressing:'+k+':'+stage+':'+v;
   if(!d.models.has(key))d.models.set(key,understory?d3SculptureUnderstory(v):cryptCover?d3SculptureCryptCover(v):foundryCover?d3SculptureFoundryCover(v):riftCover?d3SculptureRiftCover(v):d3DressingModel(k,v,stage));
   model=d3CloneModel(d.models.get(key));d3SetPosition(model,wx,wy);model.rotation.y=angle;model.scale.setScalar(scale);d.dressingMap.set(id,model);dirty=true;
  }
 }
 for(let x=west;x<=east;x++)for(let y=north;y<=south;y++){
  const id=x+':'+y;
  if(understory||cryptCover||foundryCover||riftCover){
   const p=understory?d3UnderstoryPatch(x,y,stage):cryptCover?d3CryptCoverPatch(x,y,stage):foundryCover?d3FoundryCoverPatch(x,y,stage):d3RiftCoverPatch(x,y,stage);
   // At low quality, keep the near composition, but thin the most distant
   // visual-only cover. Deterministic thresholds prevent positional popping.
   if(!p||d.gpuQuality===0&&Math.hypot(p.wx-game.player.x,p.wy-game.player.y)>220&&d3Hash(x,y,19)<.42)continue;
   place(id,p.wx,p.wy,p.variant,p.scale,d3Hash(x,y,13)*6.28);
   if(d.gpuQuality!==0||Math.hypot(p.wx-game.player.x,p.wy-game.player.y)<160)d3DressingSatellites(x,y,p,k,stage).forEach((v,i)=>place(id+':'+i,v.wx,v.wy,v.variant,v.scale,v.angle));
  }else{
   const rx=d3Hash(x,y,k*11+stage),ry=d3Hash(y,x,k*31+stage),wx=(x+.22+rx*.56)*step,wy=(y+.18+ry*.64)*step;
   if(d3Hash(x,y,k*13+stage)<.29||Math.hypot(wx,wy)<77)continue;
   place(id,wx,wy,Math.floor(d3Hash(x,y,stage*11+k)*6),1,d3Hash(x,y,13)*6.28);
  }
 }
 for(const [id,m] of d.dressingMap)if(!active.has(id)){d.dressingMap.delete(id);dirty=true;}
 if(dirty)d3RebuildDressingInstances(d);
}
/* World-locked painterly floor. The cellular stone shapes are periodic so no
   seams flash as the camera moves. Hand-authored material treatments differ
   across all twelve depth bands; all highlights stay beneath mechanic contrast. */
function d3GroundTexture(kind,stage){
 const d=delve3D,key='ground:'+kind+':'+stage;if(d.textures.has(key))return d.textures.get(key);
 const p=D3_ENV_PALETTES[kind][stage-1],S=768,c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),seed=(x,y,z=0)=>d3Hash(x,y,z+kind*87+stage*31);
 const color=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),rgb=a=>'rgb('+a.map(x=>Math.round(x)).join(',')+')',mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),low=color(p.dark),mid=color(p.floor),high=color(p.stone),N=8;
 const periodic=(x,y,n)=>{let a=Math.floor(x),b=Math.floor(y),u=x-a,v=y-b;u=u*u*(3-2*u);v=v*v*(3-2*v);let f=(i,j)=>seed((i%n+n)%n,(j%n+n)%n,n);return (1-v)*(f(a,b)*(1-u)+f(a+1,b)*u)+v*(f(a,b+1)*(1-u)+f(a+1,b+1)*u);};
 const img=g.createImageData(S,S);
 for(let y=0;y<S;y++)for(let x=0;x<S;x++){
  let n=periodic(x/S*8,y/S*8,8)*.58+periodic(x/S*32,y/S*32,32)*.25+periodic(x/S*128,y/S*128,128)*.10+seed(x,y,3)*.07;
  let f=Math.max(0,Math.min(1,(n-.18)/.67)),k=(y*S+x)*4,t=f<.48?mix(low,mid,f/.48):mix(mid,high,(f-.48)/.52*.68);
  if(kind===0&&stage===1){const path=.5+.5*Math.sin(x/S*Math.PI*2+Math.sin(y/S*6.283)*1.6);t=mix(t,[129,117,88],Math.max(0,(path-.77)*2.4));}
  for(let i=0;i<3;i++)img.data[k+i]=t[i];img.data[k+3]=255;
 }
 g.putImageData(img,0,0);
 // Native tile vertices, with periodic Voronoi cells: no repetitive ruler grid.
 function clip(poly,nx,ny,b){const out=[];for(let j=0;j<poly.length;j++){const a=poly[j],z=poly[(j+1)%poly.length],da=nx*a[0]+ny*a[1]-b,dz=nx*z[0]+ny*z[1]-b;if(da<=0)out.push(a);if((da<=0)!==(dz<=0)){const t=da/(da-dz);out.push([a[0]+(z[0]-a[0])*t,a[1]+(z[1]-a[1])*t]);}}return out;}
 function cell(x,y,n){const a=(x%n+n)%n,b=(y%n+n)%n,q=S/n;return [(x+.12+seed(a,b,22)*.76)*q,(y+.12+seed(a,b,23)*.76)*q];}
 function polyPath(poly){g.beginPath();poly.forEach((a,j)=>j?g.lineTo(...a):g.moveTo(...a));g.closePath();}
 function strokeEdge(poly,stroke,alpha,width){g.strokeStyle=stroke;g.globalAlpha=alpha;g.lineWidth=width;polyPath(poly);g.stroke();}
 function stone(poly,cx,cy,r,key){
  if(poly.length<3)return;
  const shrink=poly.map(v=>[cx+(v[0]-cx)*.94,cy+(v[1]-cy)*.94]);g.globalAlpha=.70;g.fillStyle=p.dark;polyPath(poly);g.fill();
  const base=mix(mid,high,.24+r*.39);g.fillStyle=rgb(base);g.globalAlpha=.91;polyPath(shrink);g.fill();
  // Sparse interior gradient, darker lower edge, hand-painted planes.
  const grad=g.createLinearGradient(cx-40,cy-40,cx+40,cy+45);grad.addColorStop(0,'rgba(255,242,217,.10)');grad.addColorStop(.52,'rgba(255,255,255,0)');grad.addColorStop(1,'rgba(20,20,36,.24)');g.fillStyle=grad;polyPath(shrink);g.fill();
  g.save();polyPath(shrink);g.clip();g.globalAlpha=.13;g.lineWidth=1.2;g.strokeStyle=p.trim;
  for(let i=0;i<9;i++){const xx=cx+(seed(key,i,90)-.5)*80,yy=cy+(seed(i,key,91)-.5)*70;g.beginPath();g.moveTo(xx,yy);g.lineTo(xx+3+seed(i,key,93)*11,yy+seed(key,i,94)*3);g.stroke();}
  g.restore();
  strokeEdge(shrink,p.trim,.29,1.6);if(r<.58){const a=shrink[Math.floor(r*shrink.length)],b=shrink[(Math.floor(r*shrink.length)+2)%shrink.length];g.lineWidth=1.4;g.strokeStyle=p.dark;g.globalAlpha=.62;g.beginPath();g.moveTo(...a);g.lineTo(cx*.65+a[0]*.35,cy*.6+a[1]*.4);g.lineTo(cx+(b[0]-cx)*.18,cy+(b[1]-cy)*.19);g.stroke();}
 }
 if(kind===1&&stage!==2||kind===3||kind===0&&stage>1){
  const n=kind===3?(stage===3?4:5):kind===0?8:stage===3?7:8,q=S/n;
  for(let y=-1;y<=n;y++)for(let x=-1;x<=n;x++){const [cx,cy]=cell(x,y,n),key=((x%n+n)%n)+n*((y%n+n)%n),r=seed(key,2,31);if(kind===0&&r<(stage===2?.49:.31))continue;let poly=[[cx-2*q,cy-2*q],[cx+2*q,cy-2*q],[cx+2*q,cy+2*q],[cx-2*q,cy+2*q]];
   for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){if(!dx&&!dy)continue;const [px,py]=cell(x+dx,y+dy,n),nx=px-cx,ny=py-cy;poly=clip(poly,nx,ny,(px*px+py*py-cx*cx-cy*cy)/2);}
   stone(poly,cx,cy,r,key);
   if(kind===1&&stage===3&&r>.69&&poly.length>2){const a=poly[0],b=poly[1],m=[(a[0]+b[0])*.5,(a[1]+b[1])*.5];g.globalAlpha=.45;g.strokeStyle='#a46648';g.lineWidth=2.8;g.beginPath();g.moveTo(...a);g.lineTo(...m);g.lineTo(m[0]+(cx-m[0])*.18,m[1]+(cy-m[1])*.18);g.stroke();}
   if(kind===3&&r>.36){g.globalAlpha=.22;g.strokeStyle='#b7b6d0';g.lineWidth=1.4;g.beginPath();g.moveTo(cx-17,cy);g.lineTo(cx,cy-20);g.lineTo(cx+17,cy);g.lineTo(cx,cy+20);g.closePath();g.stroke();g.globalAlpha=.16;g.beginPath();g.moveTo(cx-8,cy);g.lineTo(cx+8,cy);g.moveTo(cx,cy-10);g.lineTo(cx,cy+10);g.stroke();}
  }
 }else if(kind===2||kind===1&&stage===2){
  const rows=kind===2&&stage===3?8:12,cols=kind===2&&stage===3?6:8,cw=S/cols,ch=S/rows;
  for(let y=-1;y<=rows;y++)for(let x=-1;x<=cols;x++){const idx=((y%rows+rows)%rows)*cols+(x%cols+cols)%cols,r=seed(idx,5),px=x*cw+(y%2)*cw/2,py=y*ch;if(kind===2&&stage===1&&r<.26)continue;
   const poly=[[px+3,py+8],[px+cw-8,py+3],[px+cw-2,py+12],[px+cw-4,py+ch-5],[px+5,py+ch-3],[px+2,py+ch-12]];
   stone(poly,px+cw/2,py+ch/2,r,idx);if(kind===1&&r>.73){for(let j=0;j<6;j++){g.globalAlpha=.45;g.fillStyle=p.dark;g.fillRect(px+19+j*9,py+17,4,30);}g.globalAlpha=.34;g.strokeStyle=p.trim;g.strokeRect(px+14,py+12,66,41);}
   if(kind===2&&stage===3&&r>.66){g.strokeStyle='#a398b0';g.globalAlpha=.24;g.lineWidth=2;g.strokeRect(px+13,py+12,cw-27,ch-24);g.beginPath();g.moveTo(px+cw/2,py+12);g.lineTo(px+cw-14,py+ch/2);g.lineTo(px+cw/2,py+ch-12);g.lineTo(px+13,py+ch/2);g.closePath();g.stroke();}
  }
 }
 if(kind===0){
  // Painted moss groups, leaves and little fern strokes: not photo-noise.
  for(let i=0;i<320;i++){const x=seed(i,8)*S,y=seed(i,9)*S,n=periodic(x/S*N,y/S*N,N);if(n<.47)continue;const r=4+seed(i,12)*14;g.globalAlpha=.28;g.fillStyle=['#4f7248','#6c8c50','#8b9a5f','#3c593d'][i%4];g.beginPath();for(let j=0;j<8;j++){let a=j*Math.PI/4,t=r*(.65+seed(i,j,37)*.5);const xx=x+Math.cos(a)*t,yy=y+Math.sin(a)*t*.61;j?g.lineTo(xx,yy):g.moveTo(xx,yy);}g.closePath();g.fill();}
  for(let i=0;i<380;i++){const x=seed(i,41)*S,y=seed(i,42)*S,a=seed(i,43)*6.28;g.save();g.translate(x,y);g.rotate(a);g.globalAlpha=.46;g.fillStyle=['#7c9157','#b8a16d','#526b43','#96965c'][i%4];g.beginPath();g.moveTo(-3,0);g.quadraticCurveTo(1,-3.8,7,0);g.quadraticCurveTo(2,3.8,-3,0);g.fill();g.globalAlpha=.26;g.strokeStyle='#3c4a35';g.lineWidth=.7;g.beginPath();g.moveTo(-2,0);g.lineTo(6,0);g.stroke();g.restore();}
 }else{
  for(let i=0;i<740;i++){const x=seed(i,51)*S,y=seed(i,52)*S;g.globalAlpha=.13+seed(i,54)*.15;g.fillStyle=i%4?p.trim:p.dark;const r=1+seed(i,55)*2.3;g.beginPath();g.moveTo(x-r,y);g.lineTo(x,y-r*.75);g.lineTo(x+r,y+.5);g.lineTo(x+.4,y+r*.7);g.closePath();g.fill();}
 }
 if(kind===3){for(let i=0;i<190;i++){const x=seed(i,73)*S,y=seed(i,74)*S;g.globalAlpha=.16;g.fillStyle=i%3?'#b2c5da':'#a9a2cd';g.fillRect(x,y,1.5,1.5);}}
 g.globalAlpha=1;const tex=new THREE.CanvasTexture(c);tex.wrapS=tex.wrapT=THREE.RepeatWrapping;tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=2;d.textures.set(key,tex);return tex;
}
/* World-locked drifting atmosphere. The authored landscape gets a distinct
   material language in each biome, but effects never alter combat, pathing,
   shaders used for mechanic cues or the projection of the game canvas. */
const D3_AIR_CAP=96,D3_AIR_TILE=144;
function d3AirCells(x,z,w,h,quality){
 const s=D3_AIR_TILE,centerX=Math.floor(x/s),centerZ=Math.floor(z/s);
 const maxX=Math.ceil(w/2/s)+1,maxZ=Math.ceil(h/2/s)+2,cells=[];
 for(let j=-maxZ;j<=maxZ;j++)for(let i=-maxX;i<=maxX;i++)for(let n=0;n<2;n++){
  const cx=centerX+i,cz=centerZ+j,seed=d3Hash(cx,cz,n+13);
  cells.push({id:cx+':'+cz+':'+n,seed:seed,
   x:(cx+.15+.70*d3Hash(cx,cz,n+31))*s,z:(cz+.15+.70*d3Hash(cx,cz,n+79))*s,
   variation:d3Hash(cx,cz,n+101),type:d3Hash(cx,cz,n+151),rank:i*i+j*j+n*.12});
 }
 cells.sort((a,b)=>a.rank-b.rank||a.seed-b.seed);
 return cells.slice(0,[36,64,D3_AIR_CAP][quality]||D3_AIR_CAP);
}
function d3AirParticle(p,k,stage,t){
 const lifetime=[13,5.8,18,12][k]*(.72+p.seed*.55);
 const phase=((t/lifetime+p.variation)%1+1)%1,
  envelope=Math.min(1,phase*6,(1-phase)*6),a=p.seed*6.283185,
  travel=(phase-.5)*[75,29,34,54][k]*(.75+p.type*.50),
  wobble=Math.sin(phase*6.283185+a),large=p.type>.80;
 const y=[9+37*(1-phase),7+54*phase,6+25*p.type+4*wobble,10+38*phase][k];
 return {x:p.x+Math.cos(a)*travel+8*wobble,z:p.z+Math.sin(a)*travel+3*Math.cos(phase*6.283185+a),
  y,size:Math.min(9,(large?[8,5.5,7,6][k]:[3.6,3.5,4,3.8][k])*(.74+p.variation*.43)),
  opacity:envelope*(large?.22:.33)*(.90+stage*.035),
  angle:a+phase*(k===0?2.2:k===1?.7:1.1),shape:large?1:0,tint:p.type};
}
function d3SetupAtmosphere(d,k,stage){
 if(d.air){d.scene.remove(d.air);d.air.geometry.dispose();d.air.material.dispose();}
 const q=new THREE.BufferGeometry();
 q.setAttribute('position',new THREE.BufferAttribute(new Float32Array(D3_AIR_CAP*3),3).setUsage(THREE.DynamicDrawUsage));
 q.setAttribute('look',new THREE.BufferAttribute(new Float32Array(D3_AIR_CAP*4),4).setUsage(THREE.DynamicDrawUsage));
 q.setAttribute('tint',new THREE.BufferAttribute(new Float32Array(D3_AIR_CAP),1).setUsage(THREE.DynamicDrawUsage));q.setDrawRange(0,0);
 const colors=[[0xcad7a5,0xbbaa7b],[0xd29877,0x9c837b],[0xc6c3d5,0x8f9bb5],[0xb2c7dd,0xb5a3d0]][k];
 const mat=new THREE.ShaderMaterial({
  uniforms:{mainColor:{value:new THREE.Color(colors[0])},mutedColor:{value:new THREE.Color(colors[1])},kind:{value:k},pixelRatioWorld:{value:1}},
  vertexShader:`
attribute vec4 look;
attribute float tint;
uniform float pixelRatioWorld;
varying vec4 vLook;
varying float vTint;
void main(){
 vLook=look;vTint=tint;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
 gl_PointSize=clamp(look.x*pixelRatioWorld,2.0,12.0);
}`,
  fragmentShader:`
uniform vec3 mainColor;
uniform vec3 mutedColor;
uniform float kind;
varying vec4 vLook;
varying float vTint;
void main(){
 vec2 p=(gl_PointCoord-.5)*2.;float c=cos(vLook.z),s=sin(vLook.z);
 p=mat2(c,-s,s,c)*p;
 float r=length(p),coverage=exp(-r*r*4.8)*(1.-smoothstep(.68,1.,r));
 if(vLook.w>.5){
  if(kind<.5){ // Small folded autumn leaves, not circular sprites.
   float leaf=abs(p.y)*2.8+abs(p.x)*.83;
   coverage=(1.-smoothstep(.75,1.,leaf))*(.76+.24*smoothstep(-.12,.11,p.y));
  }else if(kind<1.5){ // Brief tapered sparks and quiet soot.
   float ember=abs(p.x)*2.15+abs(p.y)*.86;
   coverage=(1.-smoothstep(.45,1.,ember))*(.8+.2*p.y);
  }else if(kind<2.5){ // Fine ash motes with uneven density.
   coverage=exp(-dot(p,p)*3.5)*(1.-smoothstep(.7,1.,r))*.8;
  }else{ // Tiny light-scattering fragments, never a telegraph symbol.
   float facet=max(abs(p.x)*1.35+abs(p.y)*.8,abs(p.y)*1.2);
   coverage=(1.-smoothstep(.66,1.,facet))*(.68+.32*smoothstep(-.2,.2,p.x+p.y*.45));
  }
 }
 float alpha=clamp(coverage*vLook.y,0.,.34);
 if(alpha<.004)discard;
 gl_FragColor=vec4(mix(mainColor,mutedColor,vTint*.77),alpha);
 #include <colorspace_fragment>
}`,
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.NormalBlending,toneMapped:false
 });
 d.air=new THREE.Points(q,mat);d.air.frustumCulled=false;d.air.userData={kind:k,stage,cellTag:'',cells:[]};d.scene.add(d.air);
}
function d3UpdateAtmosphere(d,w,h){
 const still=reducedMotion();
 D3_VIGIL_CLOCK.value=still?-1:(game.runSeconds||0);
 if(!d.air)return;
 const u=d.air.userData,t=still?0:game.frame,x=game.camX,z=game.camY*DELVE_3D_Z,
  depth=h*DELVE_3D_Z,quality=d.gpuQuality??2,
  tag=[Math.floor(x/D3_AIR_TILE),Math.floor(z/D3_AIR_TILE),Math.ceil(w/2/D3_AIR_TILE),Math.ceil(depth/2/D3_AIR_TILE),quality].join(':');
 if(tag!==u.cellTag){u.cellTag=tag;u.cells=d3AirCells(x,z,w,depth,quality);}
 const q=d.air.geometry,a=q.attributes.position,b=q.attributes.look,c=q.attributes.tint,player=game.player;
 let n=0;
 for(const seed of u.cells){
  const p=d3AirParticle(seed,u.kind,u.stage,t);
  // Calm the air directly around the player and avoid crowding combat cues.
  const dist=Math.hypot(p.x-player.x,(p.z-player.y*DELVE_3D_Z)/DELVE_3D_Z),
   clear=Math.max(.24,Math.min(1,(dist-42)/92)),
   edge=Math.max(Math.abs(p.x-x)/(w/2+70),Math.abs(p.z-z)/(depth/2+100)),
   fade=1-Math.max(0,Math.min(1,(edge-.86)/.14));
  a.setXYZ(n,p.x,p.y,p.z);b.setXYZW(n,p.size,p.opacity*clear*fade,p.angle,p.shape);c.setX(n,p.tint);n++;
 }
 q.setDrawRange(0,n);a.needsUpdate=true;b.needsUpdate=true;c.needsUpdate=true;
 d.air.material.uniforms.pixelRatioWorld.value=Math.max(.45,d.renderer.domElement.width/Math.max(1,w));
}
