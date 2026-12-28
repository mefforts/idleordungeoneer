const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const {uniqueIcons,expandIcons,insertIconExpansion}=require('../scripts/standalone-icons.cjs');
const dict={a:'data:image/svg+xml;base64,QQ==',b:'data:image/svg+xml;base64,Qg==',c:'data:image/svg+xml;base64,QQ=='};
const small=uniqueIcons(dict);
assert.deepEqual(expandIcons(small),dict);
assert.equal(small.c,'@a');
assert.throws(()=>expandIcons({...small,a:'@c'}),/chained/);
assert.throws(()=>expandIcons({...small,c:'@missing'}),/Missing/);
const statement='const SVG_FILES='+JSON.stringify(small)+';\n';
const run=insertIconExpansion(statement);
assert.equal(insertIconExpansion(run),run);
assert.equal(vm.runInNewContext(run+'SVG_FILES.a="override";SVG_FILES.c'),dict.c);
let offline;
for(const name of ['index.html','online.html']){
 const html=fs.readFileSync(name,'utf8'),start=html.indexOf('const SVG_FILES='),end=html.indexOf(';\n',start);
 assert(start>=0&&end>start);
 const encoded=JSON.parse(html.slice(start+16,end)),load=html.slice(start,html.indexOf('\n',end+2));
 assert.equal(load.split('/* Shared icon bytes */').length,2);
 const values=JSON.parse(vm.runInNewContext(load+'\nJSON.stringify(SVG_FILES)',{},{timeout:5000}));
 assert.deepEqual(Object.keys(values),Object.keys(encoded));
 const refs=Object.keys(encoded).filter(k=>encoded[k].startsWith('@'));
 assert(refs.length>=100);
 for(const k of refs)assert.equal(values[k],values[encoded[k].slice(1)]);
 if(name==='index.html'){
  offline=values;
  assert.deepEqual(values,expandIcons(encoded));
  assert.deepEqual(encoded,uniqueIcons(values));
  const saved=JSON.stringify(values).length-JSON.stringify(encoded).length;
  assert(saved>2400000);console.log('Standalone icon bytes saved',saved);
 }else{
  assert.deepEqual(Object.keys(offline),Object.keys(values));
  for(const [k,value]of Object.entries(values)){
   if(value.startsWith('data:'))assert.equal(value,offline[k],k);
   else{
    const asset=decodeURIComponent(value.split('?')[0]);
    assert(/^assets\/[^?]+$/.test(asset)&&!asset.includes('..'),k);
    assert.equal(fs.readFileSync(asset).toString('base64'),offline[k].split(',')[1],k);
   }
  }
 }
 console.log(name,Object.keys(values).length,'icon names,',refs.length,'references');
}
