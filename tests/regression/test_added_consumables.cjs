const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..');
const S=require('../../analyzer/shared-data.js'),C=require('../../analyzer/chronicle.js'),M=require('../../analyzer/model.js');
const data=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8'))),context={catalog:data.items,recipes:data.recipes,manual:{19858:2},scan:{prices:{7912:{copper:2000},20031:{copper:999999}}},policy:'minimum'};
assert.equal(data.items[20031].auction,false);assert.equal(data.items[20031].bop,true);assert.equal(data.recipes[20031].yield,10);
assert.equal(M.quote(20031,context).value,.2);assert.equal(M.quote(7964,context).value,.2);
context.scan.prices[7964]={copper:4000};assert.equal(M.quote(7964,context).value,.4);
const instance={players:{p:{name:'Player',class:'WARRIOR'}},encounters:[]};
const event=(extra={})=>({encounter:'',consume:'use',evidence:'evidence',player:'p',item:0,candidates:[],spell:'Sharpen Blade IV',spell_id:9900,name:'',kind:2,confidence:2,consumed:1000,observed:1000,...extra});
let raid=C.summarize(instance,[event(),event({consume:'second',evidence:'second',consumed:2000}),event({consume:'pull',evidence:'pull',kind:7,consumed:0})],data.items,data.itemNames);
assert.equal(raid.ledger.length,3);assert.equal(raid.ledger[0].item,7964);assert.equal(raid.ledger[0].status,'inferred');assert.equal(raid.ledger[0].eligible,true);assert.equal(raid.ledger[2].status,'active');
let result=M.calculate(raid,context,{includeEstimates:true});assert.equal(result.estimated,.8);assert.equal(result.costs.length,2);
for(const supplied of [{item:12404},{candidates:[12404]},{candidates:[7964,12404]}]){const r=C.summarize(instance,[event(supplied)],data.items,data.itemNames).ledger[0];assert.equal(r.item,supplied.item||supplied.candidates.length===1&&12404||0);}
assert.equal(C.summarize(instance,[event({spell_id:0})],data.items,data.itemNames).ledger[0].item,0);
const conflict={...data.items,999999:{name:'Another item',useSpell:9900}};assert.equal(C.summarize(instance,[event()],conflict,data.itemNames).ledger[0].item,0);
raid=C.summarize(instance,[event({item:20031,spell:'Essence Mango',spell_id:24384,kind:1,confidence:1})],data.items,data.itemNames);result=M.calculate(raid,context,{includeEstimates:true});assert.equal(result.observed,.2);assert.equal(raid.ledger[0].category,'Food and drink');
console.log('Mango quest yield, BoP pricing, sharpening-stone AH/fallback, repeated uses, verified spell mapping and candidate conflict rules passed');
