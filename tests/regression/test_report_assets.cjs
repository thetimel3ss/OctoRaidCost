const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),icons=vm.runInNewContext(fs.readFileSync(root+'/analyzer/icons.js','utf8')+';ORCIcons;');
const S=require('../../analyzer/shared-data.js'),catalog=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8')));
for(const id of Object.keys(catalog.items))assert(icons.textures[icons.items[id]],'Missing icon '+id);
for(const src of Object.values(icons.textures)){assert(src.startsWith('data:image/png;base64,'));const b=Buffer.from(src.split(',')[1],'base64');assert.equal(b.subarray(1,4).toString(),'PNG');assert.equal(b.readUInt32BE(16),64);assert.equal(b.readUInt32BE(20),64);}
assert.equal(Object.keys(icons.classes).length,9);for(const src of Object.values(icons.classes))assert(Buffer.from(src.split(',')[1],'base64').subarray(0,2).equals(Buffer.from([255,216])));
console.log('Embedded artwork:',Object.keys(icons.items).length,'catalog IDs,',Object.keys(icons.textures).length,'PNG textures, nine classes; no remote image dependencies');
