/* The world is made of deliberately composed encounter sites, not just
   uniform random landmarks. Each site is anchored in world coordinates,
   preserves a broad combat approach, and uses the same collision definitions
   as all existing objects. No new collidable visual-only geometry. */
const ENV_COMPOSITION_PERIOD=880;
// Existing physical landmarks are brought into the Cinematic mobile frame.
// Each district retains a wide center and a staggered near/far approach.
const ENV_COMPOSITION_MOTIFS = [
 [
  [[-116,-193,1,1.02,0.12],[123,-181,0,1,0.75],[-131,110,6,0.79,1.21],[123,205,4,0.93,0.64],[-91,-255,8,0.83,-0.24]],
  [[-110,-189,7,1.04,0.24],[124,-207,1,0.94,-0.18],[-135,163,11,0.91,0.45],[120,141,0,1.04,1.8],[86,-251,9,0.73,0.61]],
  [[-125,-207,0,1.07,0.35],[114,-181,4,1.08,0.95],[-129,137,11,0.98,0.28],[124,230,7,0.98,-0.25],[-72,-267,8,0.82,0.2]]
 ],
 [
  [[-117,-197,0,1.02,0],[120,-183,9,1,0.3],[-129,163,5,0.97,0.2],[114,181,4,1.05,0],[-88,-272,8,0.85,0.8]],
  [[-112,-193,1,1.04,0.12],[118,-180,4,1.06,0],[-134,176,6,1,0.34],[115,187,0,1.08,0.04],[86,-260,5,0.77,0.4]],
  [[-122,-209,0,1.05,0],[119,-188,11,1.02,0.16],[-130,171,9,0.99,0.18],[114,192,4,1.05,0],[-83,-281,8,0.82,0.5]]
 ],
 [
  [[-110,-186,2,1.06,0.15],[112,-186,2,1.06,-0.1],[-126,173,5,0.96,0.12],[120,151,11,0.96,0],[-100,-272,7,0.8,0]],
  [[-118,-195,1,0.99,0],[114,-181,5,0.96,0],[-130,153,4,0.99,0.45],[120,177,11,1.06,0],[95,-264,9,0.84,0]],
  [[-112,-197,2,1.17,0],[112,-197,2,1.17,0],[-133,154,5,1.06,-0.06],[120,176,11,1.09,0],[-90,-282,10,0.88,0.55]]
 ],
 [
  [[-118,-201,1,1.03,0],[121,-188,8,0.94,0.16],[-130,163,5,1.06,0.1],[120,188,10,0.97,0.3],[-98,-273,7,0.81,0.5]],
  [[-113,-188,4,1,0],[119,-207,5,1.08,0.2],[-131,161,9,0.94,0.6],[119,184,6,1.08,0.1],[86,-278,11,0.84,0.42]],
  [[-121,-204,1,1.08,0],[116,-185,11,1.08,0],[-132,175,6,1.06,0.1],[119,185,10,1.06,0.15],[-91,-277,8,0.8,0.2]]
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
