const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..'),S=require('../../analyzer/shared-data.js'),M=require('../../analyzer/model.js');
const d=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8'))),accepted=JSON.parse(fs.readFileSync(__dirname+'/fixtures/remaining-recipes.json','utf8'));
assert.equal(accepted.length,136);assert.equal(Object.keys(d.recipes).length,211);assert.equal(Object.keys(d.items).length,532);
for(const r of accepted){
 assert(!/scroll|fervor/i.test(r.name));const recipe=d.recipes[r.item];assert.equal(recipe.yield,r.yield);assert.deepEqual(recipe.ingredients.map(p=>[p.item,p.quantity]),r.ingredients.map(p=>[p.item,p.quantity]));
 const prices={};let copper=0;
 for(const p of r.ingredients){const m=d.items[p.item];assert(m);const quote=m.fixedCopper??m.vendorCopper??(p.item%100+100);if(m.fixedCopper===undefined&&m.vendorCopper===undefined)prices[p.item]={copper:quote};copper+=quote*p.quantity;}
 const ctx={catalog:d.items,recipes:d.recipes,scan:{prices},manual:{},policy:'minimum'};
 const q=M.quote(r.item,ctx);assert.equal(q.kind,'recipe',r.name);assert(Math.abs(q.value-copper/r.yield/10000)<1e-9,r.name+' ingredient cost/yield');
 prices[r.item]={copper:777};assert.equal(M.quote(r.item,ctx).value,.0777,r.name+' AH precedence');
}
for(const [id,item]of Object.entries(d.items))if(/scroll|fervor/i.test(item.name))assert(!d.recipes[id],item.name+' excluded');
assert(!d.items[23567]);assert(!d.items[23684]);assert(!d.recipes[23684]);
for(const id of [1179,2678,2692,4595,17035,17194,17196]){assert.equal(d.items[id].auction,false);assert(d.items[id].vendorCopper>0);}
assert.equal(d.items[2678].vendorCopper,2);assert.equal(d.items[1179].vendorCopper,25);
assert.equal(d.items[42006].vendorCopper,85);assert.equal(d.items[42006].vendorBuyCount,1);assert.equal(d.items[42006].auction,false);
assert.equal(d.items[61173].vendorCopper,700);assert.equal(d.items[61173].vendorBuyCount,1);assert.equal(d.items[61173].auction,false);
assert.equal(d.recipes[4390].yield,2);assert.equal(d.recipes[6714].yield,1);assert(d.recipes[4390].label.includes('minimum'));assert(d.recipes[6714].label.includes('minimum'));
assert.equal(d.recipes[10562].yield,4);assert.equal(d.recipes[42229].yield,20);assert.equal(d.items[42229].charges,1);
const ctx={catalog:d.items,recipes:d.recipes,scan:{prices:{10561:{copper:20000},10560:{copper:30000},10505:{copper:5000}}},manual:{},policy:'minimum'};assert.equal(M.quote(10562,ctx).value,2);
console.log('136 additional recipes: costs/yields, AH priority, exclusions, missing reagent protection, seven NPC inputs and conservative variable yields passed');

const oldRaid={players:{p:{name:'Player'}},ledger:[{id:'unobtainable',player:'p',item:23684,name:'Crystal Infused Bandage',status:'observed',quantity:3}]};
const ignored=M.calculate(oldRaid,{catalog:d.items,recipes:d.recipes,scan:{prices:{23684:{copper:999999}}},manual:{23684:100}},{includeEstimates:true});assert.equal(ignored.costs.length,0);assert.equal(ignored.usage.length,0);assert.equal(ignored.observed,0);assert(!M.needsReview({...oldRaid.ledger[0],status:'ambiguous'}));
assert.equal(M.quote(42006,{catalog:d.items,scan:{prices:{42006:{copper:99999}}},manual:{}}).value,.0085);

assert.equal(M.quote(61173,{catalog:d.items,scan:{prices:{61173:{copper:99999}}},manual:{}}).value,.07);
