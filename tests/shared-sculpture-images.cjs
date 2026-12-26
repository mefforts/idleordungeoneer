const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib');
const html=fs.readFileSync('index.html','utf8'),manifest=JSON.parse(fs.readFileSync('assets/sculpture/manifest.json'));
const assets=Object.fromEntries([...html.matchAll(/<script id="sculptureAsset-([A-Za-z0-9-]+)" type="application\/octet-stream">([^<]+)<\/script>/g)].map(m=>[m[1],m[2]]));
const source=fs.readFileSync('src/combat-sculpture.js','utf8').split('const D3_SCULPTURE_FLOORS=')[0];
let dictionaryReads=0,releases=0;
const env={Uint8Array,DataView,ArrayBuffer,atob,document:{getElementById(id){
 if(id==='sculptureAsset-sharedImages'){dictionaryReads++;return {textContent:assets.sharedImages,remove(){releases++;}};}
 return {textContent:assets[id.replace('sculptureAsset-','')],remove(){}};
}}};
vm.createContext(env);vm.runInContext(source,env);
function decode(bytes){env.packed=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);return Buffer.from(vm.runInContext('d3SculptureRestore(packed)',env));}
const hash=v=>crypto.createHash('sha256').update(v).digest('hex');
assert.ok(assets.sharedImages,'Shared image dictionary missing');
assert.deepEqual(Buffer.from(assets.sharedImages,'base64'),fs.readFileSync('assets/sculpture/shared-images.bin'));
assert.equal(dictionaryReads,0,'No dictionary decoding during startup');
let shared=0,first;
for(const [name,record] of Object.entries(manifest)){
 const packed=zlib.gunzipSync(Buffer.from(assets[name],'base64')),raw=decode(packed);
 assert.equal(hash(raw),record.restoredSha256,name+' original GLB digest');
 if(record.sharedImageCount){assert.equal(packed.subarray(0,4).toString(),'BGL3');shared+=record.sharedImageCount;first??=packed;}
}
assert.ok(shared>1,'No actual reused image spans');assert.equal(dictionaryReads,2,'Read and release dictionary once');assert.equal(releases,1);
function reject(edit){const damaged=Buffer.from(first);edit(damaged);assert.throws(()=>decode(damaged));}
reject(b=>b.writeUInt32LE(0xffffffff,8));
reject(b=>b.writeUInt32LE(0xffffffff,12));
reject(b=>b.writeUInt32LE(0xffffffff,20));
reject(b=>b.writeUInt32LE(0,16));
reject(b=>{const head=12+12*b.readUInt32LE(8),firstOffset=b.readUInt32LE(12);b[head+firstOffset]=1;});
console.log('Restored every catalog byte for byte; '+shared+' shared-image spans, lazy decode verified, malformed wrappers rejected.');
