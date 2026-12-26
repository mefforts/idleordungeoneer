/* The world is made of deliberately composed encounter sites, not just
   uniform random landmarks. Each site is anchored in world coordinates,
   preserves a broad combat approach, and uses the same collision definitions
   as all existing objects. No new collidable visual-only geometry. */
const ENV_COMPOSITION_PERIOD=880;
const ENV_COMPOSITION_MOTIFS=[
 // Pair larger setpieces with asymmetric low companions. The chosen indices
 // are the existing original landmark catalog entries for each biome.
 [
  [[-152,-186,1,1.02,.12],[166,-168,0,1.00,.75],[-184,89,6,.79,1.21],[170,184,4,.93,.64],[-125,-245,8,.83,-.24]],
  [[-158,-175,7,1.04,.24],[160,-198,1,.94,-.18],[-182,158,11,.91,.45],[176,128,0,1.04,1.8],[109,-236,9,.73,.61]],
  [[-169,-198,0,1.07,.35],[149,-174,4,1.08,.95],[-173,132,11,.98,.28],[166,221,7,.98,-.25],[-88,-259,8,.82,.2]]
 ],
 [
  [[-159,-189,0,1.02,0],[168,-167,9,1.00,.3],[-167,154,5,.97,.2],[164,170,4,1.05,0],[-98,-257,8,.85,.8]],
  [[-158,-173,1,1.04,.12],[164,-176,4,1.06,0],[-184,168,6,1.00,.34],[159,176,0,1.08,.04],[95,-249,5,.77,.4]],
  [[-163,-196,0,1.05,0],[167,-178,11,1.02,.16],[-169,166,9,.99,.18],[165,185,4,1.05,0],[-103,-263,8,.82,.5]]
 ],
 [
  [[-146,-175,2,1.06,.15],[150,-175,2,1.06,-.1],[-171,165,5,.96,.12],[160,139,11,.96,0],[-132,-252,7,.80,0]],
  [[-162,-180,1,.99,0],[159,-179,5,.96,0],[-180,145,4,.99,.45],[168,169,11,1.06,0],[103,-245,9,.84,0]],
  [[-157,-186,2,1.17,0],[157,-186,2,1.17,0],[-178,151,5,1.06,-.06],[171,171,11,1.09,0],[-100,-255,10,.88,.55]]
 ],
 [
  [[-161,-188,1,1.03,0],[165,-183,8,.94,.16],[-175,154,5,1.06,.1],[171,176,10,.97,.30],[-116,-257,7,.81,.5]],
  [[-158,-175,4,1.0,0],[165,-191,5,1.08,.2],[-173,152,9,.94,.6],[166,174,6,1.08,.1],[99,-258,11,.84,.42]],
  [[-169,-188,1,1.08,0],[164,-171,11,1.08,0],[-174,168,6,1.06,.1],[169,176,10,1.06,.15],[-107,-260,8,.80,.2]]
 ]
];
// Site geometry stays stable across camera position, zoom, refresh or device.
// Districts are sparse rather than a grid of repeated clutter; the initial
// approach is always composed, even in a newly created game.
const environmentSiteCache=new Map();
function environmentCompositionFrame(kind,band,gx,gy,seed){
 const origin=gx===0&&gy===0;
 if(!origin&&rng(gx,gy,seed+309)<.40)return null;
 const cx=gx*ENV_COMPOSITION_PERIOD+(origin?0:(rng(gx,gy,seed+311)-.5)*136),cy=gy*ENV_COMPOSITION_PERIOD+(origin?0:(rng(gx,gy,seed+313)-.5)*132);
 const rot=origin?0:Math.floor(rng(gx,gy,seed+315)*4)*Math.PI/2;
 return {cx,cy,rot,flip:origin?1:rng(gx,gy,seed+319)<.5?-1:1,origin};
}
// Visible material-composition frames share the exact same origin and
// rotation as the collidable landmarks. Texture treatment alone uses these
// bounded frames; it cannot add geometry or mutate a scenery site.
function environmentGroundFrames(kind,band,seed,x,y,w,h,maximum=4){
 const P=ENV_COMPOSITION_PERIOD,pad=300,frames=[];
 for(let gy=Math.floor((y-h/2-pad)/P);gy<=Math.ceil((y+h/2+pad)/P);gy++)
  for(let gx=Math.floor((x-w/2-pad)/P);gx<=Math.ceil((x+w/2+pad)/P);gx++){
   const site=environmentCompositionFrame(kind,band,gx,gy,seed);
   if(!site||Math.abs(site.cx-x)>w/2+pad+80||Math.abs(site.cy-y)>h/2+pad+80)continue;
   frames.push({...site,gx,gy,distance:Math.hypot(site.cx-x,site.cy-y)});
  }
 return frames.sort((a,b)=>a.distance-b.distance||a.gy-b.gy||a.gx-b.gx).slice(0,maximum);
}
function environmentCompositionSite(kind,band,gx,gy,seed){
 const key=[kind,band,gx,gy,seed].join(':');
 if(environmentSiteCache.has(key))return environmentSiteCache.get(key);
 const remember=site=>{environmentSiteCache.set(key,site);if(environmentSiteCache.size>768)environmentSiteCache.delete(environmentSiteCache.keys().next().value);return site;};
 const frame=environmentCompositionFrame(kind,band,gx,gy,seed);
 if(!frame)return remember([]);
 const {origin,cx,cy,rot,flip}=frame,motif=ENV_COMPOSITION_MOTIFS[kind][band-1],cos=Math.cos(rot),sin=Math.sin(rot);
 return remember(motif.map(([x,y,index,s,angle],i)=>{
  x*=flip;const wx=Math.round(cx+x*cos-y*sin),wy=Math.round(cy+x*sin+y*cos);
  return {x:wx,y:wy,index,kind,type:'detail',s:s*(origin?1:.94+rng(gx*13+i,gy,seed+320)*.13),angle:angle*flip+rot,composition:true,site:gx+':'+gy};
 }));
}
function environmentComposition(kind,camX,camY,w,h){
 const band=zoneVisualBand(),seed=zoneNumber()*17+zoneStage()*41,P=ENV_COMPOSITION_PERIOD,pad=425,
 left=Math.floor((camX-w/2-pad)/P),right=Math.ceil((camX+w/2+pad)/P),top=Math.floor((camY-h/2-pad)/P),bottom=Math.ceil((camY+h/2+pad)/P),out=[];
 for(let gx=left;gx<=right;gx++)for(let gy=top;gy<=bottom;gy++)for(const o of environmentCompositionSite(kind,band,gx,gy,seed)){
  if(Math.abs(o.x-camX)<=w/2+245&&Math.abs(o.y-camY)<=h/2+245)out.push(o);
 }
 return out;
}
function environmentCompositionOverlaps(o,site){
 if(o.decal)return false;
 const a=environmentProp(o.kind,o.index),b=environmentProp(site.kind,site.index);
 // Give both objects physical breathing space. Low decor also stays out of
 // the central body of a large sculpture even if it has no collision radius.
 const rx=Math.max(20,a.rx)*o.s+Math.max(23,b.rx)*site.s+44,ry=Math.max(11,a.ry)*o.s+Math.max(13,b.ry)*site.s+39;
 return ((o.x-site.x)/rx)**2+((o.y-site.y)/ry)**2<1;
}
