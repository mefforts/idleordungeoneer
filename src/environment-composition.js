/* The world is made of deliberately composed encounter sites, not just
   uniform random landmarks. Each site is anchored in world coordinates,
   preserves a broad combat approach, and uses the same collision definitions
   as all existing objects. No new collidable visual-only geometry. */
const ENV_COMPOSITION_PERIOD=880;
// Existing physical landmarks are brought into the Cinematic mobile frame.
// Each district retains a wide center and a staggered near/far approach.
const ENV_COMPOSITION_MOTIFS = [
 [
  [[-4,-166,1,0.61,0.11],[132,-144,0,0.9,0.75],[-91,-146,6,0.81,0.21],[-134,310,4,0.95,0.46],[91,188,8,1.17,-0.12]],
  [[-110,-189,7,1.04,0.24],[124,-207,1,0.94,-0.18],[-135,163,11,0.91,0.45],[120,141,0,1.04,1.8],[86,-251,9,0.73,0.61]],
  [[-125,-207,0,1.07,0.35],[114,-181,4,1.08,0.95],[-129,137,11,0.98,0.28],[124,230,7,0.98,-0.25],[-72,-267,8,0.82,0.2]]
 ],
 [
  [[40,-161,1,0.65,0.12],[-75,-151,0,0.78,0.16],[131,-156,9,0.86,-0.31],[-81,162,5,0.97,0.43],[122,297,4,0.83,-0.07]],
  [[38,-163,0,0.78,-0.16],[-80,-147,6,0.91,0.46],[128,-173,1,0.83,-0.24],[74,165,5,0.92,-0.42],[-128,307,4,0.88,0.12]],
  [[-34,-163,11,0.64,0.11],[-123,-146,4,0.84,0.17],[93,-140,0,0.81,-0.22],[-82,164,8,0.98,-0.24],[118,282,9,0.87,-0.14]]
 ],
 [
  [[-38,-161,0,0.8,-0.11],[74,-150,11,0.76,0.19],[-125,-143,6,0.77,0.67],[72,171,7,0.91,0.32],[-116,289,5,0.9,0.12]],
  [[38,-161,1,0.61,0.04],[-69,-152,11,0.72,-0.08],[125,-157,5,0.79,0.19],[-81,156,9,1.05,0.4],[113,283,4,0.81,0.26]],
  [[41,-160,5,0.66,-0.08],[-62,-159,11,0.83,0.1],[121,-143,11,0.78,-0.09],[84,172,10,0.91,-0.34],[-117,298,2,1.07,0.13]]
 ],
 [
  [[38,-161,5,0.65,0.21],[-85,-149,0,0.74,-0.14],[130,-170,9,0.84,-0.17],[76,177,8,0.94,0.42],[-119,287,10,0.86,-0.22]],
  [[37,-161,4,0.53,-0.18],[-77,-151,11,0.72,0.28],[124,-142,6,0.76,-0.3],[-64,173,7,0.82,0.61],[87,263,9,0.83,0.82]],
  [[40,-161,1,0.61,0],[-66,-152,11,0.76,-0.16],[127,-146,0,0.83,0.07],[75,171,7,0.91,-0.52],[-110,282,5,0.97,0.03]]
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
