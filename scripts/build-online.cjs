/* Derive a same-origin, on-demand browser edition from the exact standalone
   build. The canonical index.html and offline ZIP remain fully self-contained.
   Only inert 3D payloads are removed; gameplay, art and save keys are identical. */
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),source=fs.readFileSync(path.join(root,'index.html'),'utf8');
const meta=JSON.parse(fs.readFileSync(path.join(root,'assets/sculpture/manifest.json'),'utf8'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
let html=source,assets={},removed=0;
html=html.replace(/<script id="sculptureAsset-([A-Za-z0-9-]+)" type="application\/octet-stream">([^<]+)<\/script>\n?/g,(markup,key,encoded)=>{
 const f='assets/sculpture/'+(key==='sharedImages'?'shared-images.bin':Object.hasOwn(meta,key)?key+'.glb.gz':key+'.jpg');
 const bytes=fs.readFileSync(path.join(root,f)),data=Buffer.from(encoded,'base64');
 assert.deepEqual(bytes,data,'online asset differs from standalone '+key);
 if(Object.hasOwn(meta,key))assert.equal(sha(bytes),meta[key].sha256);
 assert(!assets[key]);assets[key]={url:f,sha256:sha(bytes),bytes:bytes.length};
 removed+=Buffer.byteLength(markup);return '';
});
assert(Object.keys(assets).length>=43&&assets.hero&&assets.forest&&assets.sharedImages,'incomplete asset split');
const loader=`/* The online edition is generated from the verified standalone build.
   Asset URLs are fixed at build time, same-origin only, and SHA-bound. */
const D3_ONLINE_ASSETS=${JSON.stringify(assets)};
let d3OnlineDictionaryPromise;
async function d3OnlineAssetBytes(key){
 const entry=D3_ONLINE_ASSETS[key];if(!entry)throw Error('Unknown online asset: '+key);
 const url=new URL(entry.url,document.baseURI);if(url.origin!==location.origin)throw Error('Cross-origin asset rejected');
 url.searchParams.set('sha',entry.sha256);
 const fetchBytes=async reload=>{
  const response=await fetch(url,{credentials:'same-origin',cache:reload?'reload':'default'});
  if(!response.ok)throw Error('Online asset response '+response.status);
  const bytes=new Uint8Array(await response.arrayBuffer());
  if(bytes.length!==entry.bytes)throw Error('Online asset length mismatch: '+key);
  if(!crypto?.subtle)throw Error('Secure browser context required for online assets');
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
  if(hash!==entry.sha256)throw Error('Online asset content mismatch: '+key);
  return bytes;
 };
 // A stale cache entry may be replaced once. Invalid assets are never passed
 // into the decoder or GLTFLoader. Existing Lite fallback remains available.
 try{return await fetchBytes(false);}catch(first){return await fetchBytes(true);}
}
async function d3OnlinePrepareDictionary(buffer){
 if(new DataView(buffer).getUint32(0,true)!==0x334c4742||d3SculptureSharedImageBytes)return;
 if(!d3OnlineDictionaryPromise)d3OnlineDictionaryPromise=d3OnlineAssetBytes('sharedImages').then(bytes=>{d3SculptureSharedImageBytes=bytes;}).catch(error=>{d3OnlineDictionaryPromise=null;throw error;});
 await d3OnlineDictionaryPromise;
}
async function d3OnlineFloorTexture(key){
 const bytes=await d3OnlineAssetBytes(key),url=URL.createObjectURL(new Blob([bytes],{type:'image/jpeg'}));
 try{return await new THREE.TextureLoader().loadAsync(url);}finally{URL.revokeObjectURL(url);}
}
`;
function replaceOnce(a,b){assert.equal(html.split(a).length,2,'online adapter anchor changed: '+a.slice(0,80));html=html.replace(a,b);}
replaceOnce('function d3SculptureRequest(key){',loader+'\nfunction d3SculptureRequest(key){');
replaceOnce('  const bytes=d3SculptureDecode(key);','  const bytes=await d3OnlineAssetBytes(key);');
replaceOnce("  const gltf=await new THREE.SculptureLoader().parseAsync(d3SculptureRestore(await new Response(stream).arrayBuffer()),'');",`  const packed=await new Response(stream).arrayBuffer();
  await d3OnlinePrepareDictionary(packed);
  const gltf=await new THREE.SculptureLoader().parseAsync(d3SculptureRestore(packed),'');`);
replaceOnce("  const tex=await new THREE.TextureLoader().loadAsync('data:image/jpeg;base64,'+d3SculptureEncoded(key));","  const tex=await d3OnlineFloorTexture(key);");
replaceOnce('</head>','<meta name="idle-dungeoneer-edition" content="online-on-demand">\n</head>');
// Many classic icons, portraits and station backgrounds have an exact
// corresponding authoring image in assets/. Reuse that file rather than
// embedding a second copy in the hosted HTML. Keep all unmatched data URLs
// embedded so the two editions cannot diverge or lose original artwork.
const fileBySha=new Map();
function scan(dir){
 for(const name of fs.readdirSync(dir)){
  const f=path.join(dir,name),stat=fs.statSync(f);
  if(stat.isDirectory()){scan(f);continue;}
  if(!/\.(png|jpe?g|webp|gif|svg)$/i.test(name)||stat.size<8192)continue;
  const b=fs.readFileSync(f),h=sha(b),url=path.relative(root,f).split(path.sep).map(encodeURIComponent).join('/');
  if(!fileBySha.has(h)||url.length<fileBySha.get(h).length)fileBySha.set(h,url);
 }
}
scan(path.join(root,'assets'));
const artwork=new Set();let embeddedImages=0,externalizedImages=0,imageBytesRemoved=0;
html=html.replace(/data:image\/(?:png|jpeg|webp|gif|svg\+xml);base64,([A-Za-z0-9+/=]{10924,})/g,(uri,encoded)=>{
 embeddedImages++;
 const b=Buffer.from(encoded,'base64'),h=sha(b),p=fileBySha.get(h);
 if(!p)return uri;
 const url=p+'?sha='+h;artwork.add(h);externalizedImages++;imageBytesRemoved+=Buffer.byteLength(uri)-Buffer.byteLength(url);
 return url;
});
console.log('Exact hosted artwork reuse',JSON.stringify({embeddedImages,externalizedImages,distinct:artwork.size,bytesRemoved:imageBytesRemoved}));
const online=Buffer.from(html,'utf8');
assert(online.length<Buffer.byteLength(source)*.72,'online edition did not achieve meaningful reduction');
assert(!html.includes('type="application/octet-stream"'),'Unexpected large embedded 3D asset');
fs.writeFileSync(path.join(root,'online.html'),online);
console.log('Online edition',JSON.stringify({standalone:Buffer.byteLength(source),online:online.length,removed,assets:Object.keys(assets).length,initialBytesSaved:Buffer.byteLength(source)-online.length,originalRootUnchanged:true,artworkFiles:artwork.size,sha256:sha(online)}));
