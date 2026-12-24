const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),root=path.resolve(__dirname,'../..'),S=require('../../analyzer/shared-data.js'),M=require('../../analyzer/model.js'),C=require('../../analyzer/chronicle.js');
const d=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8'))),icons=vm.runInNewContext(fs.readFileSync(root+'/analyzer/icons.js','utf8')+';ORCIcons;');
const context={catalog:d.items,recipes:d.recipes,scan:{realm:'Test',prices:{4387:{copper:1000},4382:{copper:2000},4389:{copper:3000},4234:{copper:4000},4625:{copper:10000},7068:{copper:20000},20424:{copper:30000}}},raid:{realm:'Different realm'},manual:{}};
for(const [id,copper]of [[4391,26000],[56113,30040],[20452,30160],[47408,1100],[47409,1100]]){
 assert.equal(d.recipes[id].yield,1);assert(Math.abs(M.quote(id,context).value-copper/10000)<1e-10,id+' recipe cost');
 const ready={...context,scan:{...context.scan,prices:{...context.scan.prices,[id]:{copper:777}}}};
 assert.equal(M.quote(id,ready).value,[47408,47409].includes(id)?copper/10000:.0777,id+' market/NPC precedence');
}
for(const id of [8008,51935]){assert(d.items[id].free);assert.equal(d.items[id].auction,false);assert(!d.recipes[id]);assert.equal(M.quote(id,context).value,0);}
for(const id of [4391,47408,47409,56113,20452,51935,20424])assert(icons.textures[icons.items[id]],'Missing artwork '+id);
const instance={players:{p:{name:'Test'}},encounters:[]};
for(const [spell,item]of [[4078,4391],[51923,47408],[52575,47409],[46102,56113],[24800,20452],[10058,8008],[51700,51935]]){
 const raid=C.summarize(instance,[{player:'p',consume:'one',evidence:'cast',encounter:'',item:0,candidates:[],kind:2,confidence:2,spell_id:spell,spell:'Effect',consumed:1000,observed:1000}],d.items,d.itemNames);
 assert.equal(raid.ledger[0].item,item);assert.equal(raid.ledger[0].quantity,1);assert(!M.needsReview(raid.ledger[0]));
 const result=M.calculate(raid,context,{includeEstimates:true});
 if([8008,51935].includes(item)){assert.equal(result.costs.length,0);assert.equal(result.usage.length,1);}else assert.equal(result.costs.length,1);
}
console.log('New item recipes/yields, finished-price precedence, NPC poisons, cross-realm ingredients, exact spell mappings, conjured tracking and artwork passed');
