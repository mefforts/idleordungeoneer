/**
 * Build native albedo and normal maps from the untouched quartered plates.
 * Uses the same edge paths and wrapped derivatives as the Overgrowth.
 * From repo root: node art/terrain/pack-depths.cjs [output directory]
 * Requires Node 22 and ImageMagick 6. The game loads the JPEG pairs only.
 */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto'),{execFileSync}=require('node:child_process');
const digest=b=>createHash('sha256').update(b).digest('hex');
const out=path.resolve(process.argv[2]||'assets/sculpture');
fs.mkdirSync(out,{recursive:true});
const N=640,overlap=112,M=N+overlap;
const byte=v=>Math.min(255,Math.max(0,Math.round(v)));
function convert(args,input){
 return execFileSync('convert',args,{input,maxBuffer:8*1024*1024,env:{...process.env,MAGICK_THREAD_LIMIT:'1'}});
}
function swatch(atlas,col,row,height=M){
 const rect='619x619+'+(4+627*col)+'+'+(4+627*row);
 const rgb=convert([atlas,'-crop',rect,'+repage','-resize',M+'x'+height+'!','-depth','8','rgb:-']);
 assert.equal(rgb.length,3*M*height);
 return rgb;
}
// Match opposing bands of the painting. Find a connected seam through similar
// pigments with a slight preference for following the existing brush direction.
// The second pass starts and ends at the same offset, so its corners wrap too.
function quilt(input,rows,loop){
 const width=overlap,cost=new Float64Array(rows*width);
 const lo=8,hi=width-9;
 for(let y=0;y<rows;y++)for(let x=lo;x<=hi;x++){
  const a=(y*M+x)*3,b=a+3*N;
  let delta=0;
  for(let j=0;j<3;j++){
   delta+=Math.abs(input[a+j]-input[b+j]);
   const da=input[a+j+3]-input[a+j-3],db=input[b+j+3]-input[b+j-3];
   delta+=Math.abs(da-db)*.45;
  }
  cost[y*width+x]=delta+5*Math.abs(2*x/width-1);
 }
 let best=Infinity,profile;
 for(let start=lo;start<=hi;start+=loop?4:width){
  const back=new Int8Array(cost.length),acc=new Float64Array(cost.length);
  acc.fill(Infinity);
  for(let x=lo;x<=hi;x++)if(!loop||x===start)acc[x]=cost[x];
  for(let y=1;y<rows;y++)for(let x=lo;x<=hi;x++){
   const i=y*width+x,k=i-width;
   let price=acc[k],shift=0;
   if(acc[k-1]+1.5<price){price=acc[k-1]+1.5;shift=-1;}
   if(acc[k+1]+1.5<price){price=acc[k+1]+1.5;shift=1;}
   acc[i]=cost[i]+price;back[i]=shift;
  }
  let x=start;
  if(!loop)for(let i=lo;i<=hi;i++)if(acc[(rows-1)*width+i]<acc[(rows-1)*width+x])x=i;
  if(acc[(rows-1)*width+x]>=best)continue;
  best=acc[(rows-1)*width+x];profile=new Int16Array(rows);
  for(let y=rows-1;y>=0;y--){profile[y]=x;x+=back[y*width+x];}
 }
 assert(profile&&(!loop||profile[0]===profile[rows-1]));
 // Transpose while writing so the next pass follows the other axis.
 const result=Buffer.alloc(rows*N*3);
 for(let y=0;y<rows;y++)for(let x=0;x<N;x++){
  const a=(y*M+x)*3,b=a+3*N,k=(x*rows+y)*3,d=x-profile[y];
  let f=Math.min(1,Math.max(0,.5+d/14));f=f*f*(3-2*f);
  for(let c=0;c<3;c++)result[k+c]=f===1?input[a+c]:byte(input[b+c]*(1-f)+input[a+c]*f);
 }
 return result;
}
// Wrapped relief from the same painting, with individual contact depth by
// substrate. Average coarse slopes over an actual bevel instead of turning
// every one-pixel fleck of gouache into a bright point of specular response.
function relief(rgb,gain,ribbon=false){
 const h=new Float32Array(N*N),v=Buffer.alloc(rgb.length);
 for(let i=0;i<h.length;i++)h[i]=(.25*rgb[3*i]+.65*rgb[3*i+1]+.10*rgb[3*i+2])/255;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const i=y*N+x,x0=(x+N-1)%N,x1=(x+1)%N,y0=ribbon?Math.max(0,y-1):(y+N-1)%N,y1=ribbon?Math.min(N-1,y+1):(y+1)%N;
  const u=h[y0*N+x1]-h[y1*N+x0],w=h[y1*N+x1]-h[y0*N+x0];
  const dx=(4*(h[y*N+x1]-h[y*N+x0])+u+w)*gain/6;
  const dy=(4*(h[y1*N+x]-h[y0*N+x])+w-u)*gain/6;
  const inv=127.5/Math.sqrt(dx*dx+dy*dy+1);
  v[i*3]=byte(127.5-dx*inv);v[i*3+1]=byte(127.5+dy*inv);v[i*3+2]=byte(127.5+inv);
 }
 return v;
}
// The brass ribbon uses ClampToEdge on Y. Retain both outer fillets and
// wrap its long axis only, then undo the packing pass's transpose.
function ribbon(atlas){
 const q=quilt(swatch(atlas,1,1,N),N,false),rgb=Buffer.alloc(q.length);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++)for(let c=0;c<3;c++)rgb[3*(y*N+x)+c]=q[3*(x*N+y)+c];
 return rgb;
}
function emit(label,rgb,quality){
 const file=path.join(out,label+'.jpg');
 convert(['-size',N+'x'+N,'-depth','8','rgb:-','-sampling-factor','4:4:4','-quality',String(quality),'-strip',file],rgb);
 const bytes=fs.readFileSync(file);
 console.log(path.basename(file),bytes.length,digest(bytes));
 return bytes.length;
}
// The Overgrowth plate uses its Git blob ID to keep the source and
// in-game floor paired when this tool is run outside a checkout.
const plates=[
 ['briar','1e70480bdcec69e80bfd911c81c1bd30958738e4','grove',
  [['earth',1.86],['stone',2.04],['moss',1.62],['autumn',1.71]]],
 ['kiln','dcf168fcc934b7c35962b676fd911c11462b617518688734523b8442894753a0','foundry',
  [['basalt',1.50],['brick',1.97],['slag',.93],['iron',1.86]]],
 ['nave','42922d249c77dd528762ac2a628c1d121a7a08ac4fdd0a3b280ea81fc988cf54','crypt',
  [['stone',1.46],['court',1.44],['debris',1.93],['trim',1.59]]],
 ['astrolabe','af093053aa4c3e55f37e8c9b2f89b799d27b2a6f167615797ffff138f594c1e5','rift',
  [['slate',1.49],['observatory',1.42],['shards',1.86],['inlay',1.49]]],
];
for(const [name,sha,biome,panels] of plates){
 if(process.argv[3]&&process.argv[3]!==biome)continue;
 const atlas=path.join(__dirname,'reference',name+'.png');
 const source=fs.readFileSync(atlas);
 if(biome==='grove')assert.equal(createHash('sha1').update('blob '+source.length+'\0').update(source).digest('hex'),sha);
 else assert.equal(digest(source),sha);
 let total=0;
 for(const [i,[label,gain]] of panels.entries()){
  const rgb=label==='trim'?ribbon(atlas):quilt(quilt(swatch(atlas,i%2,i>>1),M,false),N,true);
  assert.equal(rgb.length,N*N*3);
  const id=biome+'-'+label;
  total+=emit(id,rgb,90)+emit(id+'-normal',relief(rgb,gain,label==='trim'),89);
 }
 console.log(biome+' terrain paired bytes',total);
}
