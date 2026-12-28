// One byte-identical image per payload. Preserve all original lookup keys,
// iteration order and independent overrides after startup.
const assert=require('node:assert/strict');
function expandIcons(dictionary){
 const icons={...dictionary};
 for(const [name,value]of Object.entries(dictionary)){
  assert(typeof value==='string',name);
  if(value.startsWith('@')){
   const ref=value.slice(1);
   assert(Object.hasOwn(dictionary,ref)&&dictionary[ref].startsWith('data:image/'),'Missing or chained icon '+name);
   icons[name]=dictionary[ref];
  }
  assert(icons[name].startsWith('data:image/'),'Unknown image '+name);
 }
 return icons;
}
function uniqueIcons(icons){
 const first=new Map(),result={};
 for(const [name,value]of Object.entries(icons)){
  if(!first.has(value))first.set(value,name);
  result[name]=first.get(value)===name?value:'@'+first.get(value);
 }
 assert.deepEqual(expandIcons(result),icons);
 return result;
}
const expandAtStartup="for(const [name,ref] of Object.entries(SVG_FILES))if(ref.startsWith('@'))SVG_FILES[name]=SVG_FILES[ref.slice(1)];";
function insertIconExpansion(source){
 const code='/* Shared icon bytes */'+expandAtStartup;
 source=source.replace(code+'\n','');
 const at=source.indexOf('const SVG_FILES='),end=source.indexOf(';\n',at);
 assert(at>=0&&end>at,'Missing icon dictionary');
 return source.slice(0,end+2)+code+'\n'+source.slice(end+2);
}
module.exports={expandIcons,uniqueIcons,insertIconExpansion};
